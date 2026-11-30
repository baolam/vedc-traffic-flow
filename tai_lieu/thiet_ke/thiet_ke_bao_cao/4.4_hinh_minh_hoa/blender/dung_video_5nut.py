"""Render video demo 5 nút + nhãn YOLO + ROI tự sinh từ cảnh Blender (camera ảo bao quát cả 5 nút).

Chạy (đã có kịch bản từ video_mo_phong_5nut.py):
  /Applications/Blender.app/Contents/MacOS/Blender -b -P dung_video_5nut.py -- \\
      --scenario ../video_demo_5nut/kich_ban_train.json --frames-dir <thư mục khung> \\
      --labels ../video_demo_5nut/nhan_train.json --rois ../video_demo_5nut/rois_video_5nut.json \\
      [--first 0 --last 1499 --step 1] [--no-render]

Cảnh dựng bằng dung_canh_5nut.build_scene (cùng bạt, thiết bị, đèn trần), camera = góc "video" (1280 × 720, nghiêng
20° từ phía khán giả). Mỗi khung: đặt xe theo kịch bản, đổi màu module đèn theo pha của kịch bản, render EEVEE,
ghi hộp bao 2D từng xe (chiếu 8 đỉnh hộp 3D qua camera). Video là render 3D mô phỏng, vòng hở.
Nhãn mỗi khung: [x0, y0, x1, y1, id xe, lớp] với lớp 0 = ô tô, 1 = xe máy (kịch bản --xe-may).

Cảnh tình huống: kịch bản có khóa "su_co" (video_mo_phong_5nut.py --su-co ...).
  - "che": dựng một tấm bìa nằm giữa camera và ROI, che kín ROI trong khoảng [t0, t1). Nhãn vẫn ghi mọi xe thật
    (kể cả xe bị che) để chấm được việc model đếm thiếu.
  - "xe_hong": xe có "broken" trong tracks nháy đèn khẩn (cam, 1 Hz) trong khoảng [t0, t1).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bo_tri_5nut as B  # noqa: E402
import dung_canh_5nut as D  # noqa: E402
import linh_kien_3d as K  # noqa: E402
from linh_kien_3d import MM  # noqa: E402

RES = D.VIDEO_RES
CAR_BOX = (75.0, 31.0, 25.5)     # dài × rộng × cao xe (mm), khớp K.build_car
HIDDEN_Z = -50.0                 # m: xe chưa vào/đã ra khỏi kịch bản cất dưới bàn
MIN_VISIBLE = 0.6                # bỏ nhãn xe bị khung hình cắt quá 40 %
MIN_BOX_PX = 8
CLASS_ID = {"car": 0, "moto": 1}  # cột thứ 6 của nhãn: lớp YOLO (0 ô tô, 1 xe máy)


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--frames-dir", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--rois", default="")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--last", type=int, default=-1)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--no-render", action="store_true", help="chỉ sinh nhãn/ROI")
    ap.add_argument("--save", default="")
    return ap.parse_args(argv)


def make_cars(tracks: list[dict]) -> dict[int, bpy.types.Object]:
    cars = {}
    for tr in tracks:
        color = D.CAR_COLORS[tr["color"] % len(D.CAR_COLORS)]
        if tr.get("kind") == "moto":                       # --xe-may của video_mo_phong_5nut.py
            root = K.build_moto(f"xm{tr['id']:03d}", color, look=tr["id"] * 5 + tr["color"])
        else:
            root = K.build_car(f"xe{tr['id']:03d}", color)
        root.location = (0, 0, HIDDEN_Z)
        root.rotation_euler = (0, 0, math.radians(tr["heading"]))
        cars[tr["id"]] = root
    return cars


def place_cars(tracks: list[dict], cars: dict, frame: int) -> list[dict]:
    live = []
    for tr in tracks:
        k = frame - tr["f0"]
        root = cars[tr["id"]]
        if 0 <= k < len(tr["x"]) and tr["vis"][k]:
            x, y = tr["x"][k], tr["y"][k]
            hdg = tr["hdg"][k] if "hdg" in tr else tr["heading"]     # xe vượt (--vuot) đổi hướng từng khung
            root.location = (x * MM, y * MM, D.Z_TOP * MM)
            root.rotation_euler = (0, 0, math.radians(hdg))
            live.append({"id": tr["id"], "x": x, "y": y, "heading": hdg, "kind": tr.get("kind", "car")})
        else:
            root.location = (0, 0, HIDDEN_Z)
    return live


def bbox_px(cam, car: dict) -> tuple[float, float, float, float, float] | None:
    """Hộp bao 2D (x0, y0, x1, y1, tỉ lệ còn trong khung); None nếu ngoài khung."""
    sc = bpy.context.scene
    c, s = math.cos(math.radians(car["heading"])), math.sin(math.radians(car["heading"]))
    xs, ys = [], []
    dims = K.MOTO_BOX if car.get("kind") == "moto" else CAR_BOX
    for dx in (-dims[0] / 2, dims[0] / 2):
        for dy in (-dims[1] / 2, dims[1] / 2):
            for z in (0.0, dims[2]):
                p = Vector(((car["x"] + dx * c - dy * s) * MM, (car["y"] + dx * s + dy * c) * MM, (D.Z_TOP + z) * MM))
                co = world_to_camera_view(sc, cam, p)
                if co.z <= 0:
                    return None
                xs.append(co.x * RES[0])
                ys.append((1 - co.y) * RES[1])
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    full = max((x1 - x0) * (y1 - y0), 1e-6)
    cx0, cx1, cy0, cy1 = max(x0, 0), min(x1, RES[0]), max(y0, 0), min(y1, RES[1])
    if cx1 <= cx0 or cy1 <= cy0:
        return None
    return cx0, cy0, cx1, cy1, (cx1 - cx0) * (cy1 - cy0) / full


def project_rois(cam) -> dict:
    """ROI 20 approach theo định dạng services/vision/rois/ (đỉnh nguyên, kẹp trong khung)."""
    sc = bpy.context.scene
    nodes: dict[str, dict] = {}
    for node in B.NODES:
        polys = {}
        for appr in "NSEW":
            pts = []
            for x, y in B.roi_rect(node, appr):
                co = world_to_camera_view(sc, cam, Vector((x * MM, y * MM, D.Z_TOP * MM)))
                pts.append([int(round(min(max(co.x * RES[0], 0), RES[0]))),
                            int(round(min(max((1 - co.y) * RES[1], 0), RES[1])))])
            polys[B.approach_id(node, appr)] = pts
        nodes[node] = polys
    return {"camera": "blender_5nut_overview_tilt20_render", "frame_size": list(RES), "nodes": nodes}


COVER_FRAC = 0.45                # tấm che nằm ở 45 % quãng đường từ ROI tới camera
COVER_MARGIN = 1.2               # phóng to 20 % quanh tâm để che kín cả mép ROI


def build_cover(cam, ev: dict) -> bpy.types.Object:
    """Tấm bìa che ROI: giao 4 tia (góc ROI → camera) với mặt cắt ở COVER_FRAC, rồi phóng to quanh tâm."""
    cam_p = cam.matrix_world.translation
    pts = []
    for x, y in B.roi_rect(ev["node"], ev["appr"]):
        g = Vector((x * MM, y * MM, D.Z_TOP * MM))
        pts.append(g + (cam_p - g) * COVER_FRAC)
    c = sum(pts, Vector()) / len(pts)
    pts = [c + (q - c) * COVER_MARGIN for q in pts]
    me = bpy.data.meshes.new("tam_che")
    me.from_pydata([tuple(q - c) for q in pts], [], [(0, 1, 2, 3)])
    me.update()
    o = bpy.data.objects.new("tam_che", me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(K.mat("bia_carton", "#a8834f", rough=0.92))
    o.location = c
    o["visible_at"] = c[:]
    return o


def build_hazards(root: bpy.types.Object) -> list[bpy.types.Object]:
    m = K.mat("den_khan_cap", "#ff8a00", rough=0.3, emit=(1.0, 0.38, 0.0), strength=5.0)
    out = []
    for dx in (-CAR_BOX[0] / 2 + 3, CAR_BOX[0] / 2 - 3):
        for dy in (-CAR_BOX[1] / 2 + 3, CAR_BOX[1] / 2 - 3):
            out.append(K.sphere(f"{root.name}_khan", 3.2, (dx, dy, 14.0), m, parent=root))
    return out


def set_phase_from_hud(hud_frame: dict) -> None:
    for node, st in hud_frame["nodes"].items():
        for axis in ("NS", "EW"):
            D.set_signal(node, axis, st[axis])


def main() -> None:
    args = parse_args()
    scen = json.load(open(args.scenario, encoding="utf-8"))
    tracks = scen["tracks"]
    last = scen["frames"] - 1 if args.last < 0 else min(args.last, scen["frames"] - 1)
    D.reset_scene()
    D.setup_render("eevee", args.samples)
    sc = bpy.context.scene
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    D.build_scene(dict(B.PHASE_GREEN), cars=False)
    stalls = B.stall_centres()
    parked = []
    for k in B.PARKED:
        o = K.build_car(f"xe_do{k}", D.CAR_COLORS[(k * 3 + 1) % len(D.CAR_COLORS)])
        o.location = (stalls[k][0] * MM, stalls[k][1] * MM, D.Z_TOP * MM)
        o.rotation_euler = (0, 0, math.radians(90))
        parked.append({"id": -1 - k, "x": stalls[k][0], "y": stalls[k][1], "heading": 90.0})
    cam = D.make_camera("cam_video", D.VIEWS["video"])
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    cars = make_cars(tracks)
    hud = scen.get("hud", [])
    fps = scen["fps"]
    covers = [(build_cover(cam, ev), ev) for ev in scen.get("su_co", []) if ev["loai"] == "che"]
    breaks = [ev for ev in scen.get("su_co", []) if ev["loai"] == "xe_hong"]
    hazards = [l for tr in tracks if tr.get("broken") for l in build_hazards(cars[tr["id"]])]
    bpy.context.view_layer.update()
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=args.save)
    if args.rois:
        json.dump(project_rois(cam), open(args.rois, "w", encoding="utf-8"), indent=2)
    os.makedirs(args.frames_dir, exist_ok=True)
    labels: dict[str, list] = {}
    t0 = time.time()
    for f in range(args.first, last + 1, args.step):
        sc.frame_set(f)
        live = place_cars(tracks, cars, f)
        if hud:
            set_phase_from_hud(hud[min(f, len(hud) - 1)])
        t = f / fps
        for o, ev in covers:
            o.location = o["visible_at"] if ev["t0"] <= t < ev["t1"] else (0, 0, HIDDEN_Z)
        blink = any(ev["t0"] <= t < ev["t1"] for ev in breaks) and int(t * 2) % 2 == 0
        for o in hazards:
            o.hide_render = not blink
        bpy.context.view_layer.update()
        boxes = []
        for car in live + parked:                  # xe đỗ cũng là xe: gán nhãn để model không học bỏ qua chúng
            b = bbox_px(cam, car)
            if b and b[4] >= MIN_VISIBLE and (b[2] - b[0]) >= MIN_BOX_PX and (b[3] - b[1]) >= MIN_BOX_PX:
                boxes.append([round(v, 1) for v in b[:4]] + [car["id"], CLASS_ID[car.get("kind", "car")]])
        labels[str(f)] = boxes
        if not args.no_render:
            sc.render.filepath = os.path.join(args.frames_dir, f"f{f:05d}.jpg")
            bpy.ops.render.render(write_still=True)
        if (f - args.first) % (50 * args.step) == 0:
            print(f"[video] khung {f}/{last}  {time.time() - t0:.0f}s", flush=True)
    json.dump({"frame_size": list(RES), "labels": labels}, open(args.labels, "w", encoding="utf-8"),
              separators=(",", ":"))
    print(f"[video] xong {len(labels)} khung trong {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
