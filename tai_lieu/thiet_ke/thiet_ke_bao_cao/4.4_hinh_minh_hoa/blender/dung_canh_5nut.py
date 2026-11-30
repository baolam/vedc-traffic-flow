"""Dựng cảnh sa bàn 5 nút (bạt 1800 × 1200, nằm ngang) trong Blender và render ảnh minh họa.

Hệ thống chốt 08–10/11: không trụ, module LED R/Y/G dán thẳng lên bạt; 5 ESP32-DevKitC-32U trên đế 38P; Pi 5 cạnh J5;
5 nút dừng khẩn; 2 ô nguồn (A trước J4–J5, B sau J1–J2); không hub USB; KHÔNG camera trên sa bàn thật
(camera trong cảnh là camera ảo quay video đầu vào cho vision).

Chạy (từ thư mục này):
  uv run -q --with pillow python tao_texture_5nut.py           # texture mặt bạt từ SVG bản in
  /Applications/Blender.app/Contents/MacOS/Blender -b -P dung_canh_5nut.py -- \
      --views hero,top,closeup_J5,video --engine cycles --samples 96 [--percent 30] [--phase J1=EW,J3=EW]

Ra: ../renders_5nut/raw/<view>.png, ../renders_5nut/anchors.json (tọa độ ảnh của điểm neo + ROI của camera video),
sa_ban_5nut.blend. KHÔNG ghi đè sa_ban_2tam*.blend, renders_2tam/ hay H4.x.
Bố trí lấy từ bo_tri_5nut.py (kiểm bằng kiem_bo_tri_5nut.py). Ảnh là render 3D minh họa, không phải ảnh chụp.
dung_video_5nut.py import module này để dựng cùng cảnh rồi thêm xe chạy.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bo_tri_5nut as B  # noqa: E402
import linh_kien_3d as K  # noqa: E402
from linh_kien_3d import MM, box, cyl, empty, mat, plane, sphere, tube  # noqa: E402

TEX = os.path.join(HERE, "textures")
RENDERS = os.path.abspath(os.path.join(HERE, "..", "renders_5nut"))
Z_TOP = B.BOARD_T                                    # mặt bạt (bạt trải thẳng lên bàn)
CAR_COLORS = ["#C8102E", "#F4F4F2", "#1F4E99", "#9EA3A8", "#161616", "#E87722", "#F2C500", "#2E7D32",
              "#0FA3B1", "#7A2E8E"]
LED_ON_STRENGTH = 6.0                                # 30 thì cháy thành trắng, không đọc được màu
RING = 84.0                                          # cáp W đi vòng quanh ngã tư ở vùng vạch qua đường (60–90 mm)
WIRE_Z = Z_TOP + 2.2
VIDEO_RES = (1280, 720)
VIDEO_TILT_DEG = 20.0                                # nghiêng 20° từ phía khán giả: xe 42 px (hàng sau) / 48 px (hàng trước);
                                                     # 30° còn 38 / 46 px (đo 14/11 bằng anchors.json)
VIDEO_LENS, VIDEO_SENSOR = 24.0, 36.0
VIDEO_MARGIN_MM = 15.0                               # chừa quanh mép bạt trong khung hình


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    argv = argv if argv is not None else (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    ap = argparse.ArgumentParser()
    ap.add_argument("--views", default="hero,top,closeup_J5,video")
    ap.add_argument("--engine", choices=("cycles", "eevee"), default="cycles")
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--percent", type=int, default=100, help="tỉ lệ độ phân giải (xem thử: 30)")
    ap.add_argument("--phase", default="", help="ghi đè pha xanh, ví dụ J1=EW,J3=EW (mặc định bo_tri_5nut.PHASE_GREEN)")
    ap.add_argument("--no-cars", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--save", default=os.path.join(HERE, "sa_ban_5nut.blend"))
    return ap.parse_args(argv)


def parse_phase(s: str) -> dict[str, str]:
    out = dict(B.PHASE_GREEN)
    for item in filter(None, (p.strip() for p in s.split(","))):
        node, axis = item.split("=")
        if node not in B.NODES or axis not in ("NS", "EW"):
            raise SystemExit(f"--phase sai: {item}")
        out[node] = axis
    return out


# ------------------------------------------------------------------ render + ánh sáng phòng
def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K._MATS.clear()


def setup_render(engine: str, samples: int) -> None:
    sc = bpy.context.scene
    if engine == "cycles":
        sc.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = "METAL"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == "METAL"
            sc.cycles.device = "GPU"
        except Exception as exc:  # không có Metal thì chạy CPU
            print("GPU không dùng được, chạy CPU:", exc)
        sc.cycles.samples = samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
    else:
        for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                sc.render.engine = name
                break
            except TypeError:
                continue
        try:
            sc.eevee.taa_render_samples = max(8, samples)
        except AttributeError:
            pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Base Contrast"
    except TypeError:
        pass
    w = bpy.data.worlds.new("World")
    sc.world = w
    try:
        w.use_nodes = True
    except AttributeError:
        pass
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*K.hex_rgb("#D8D4CC"), 1.0)     # tường/trần sáng màu: ánh sáng tán xạ trong phòng
    bg.inputs[1].default_value = 0.25


def area_light(name: str, loc, target, size: tuple[float, float], energy: float, color=(1.0, 0.96, 0.9)) -> None:
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size
    ld.energy = energy
    ld.color = color
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc)
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def room_lights() -> None:
    """Phòng học/hội trường: 2 đèn panel trần 1,2 × 0,3 m cao 2,4 m (trắng ấm 4000 K) + cửa sổ bên trái hắt nhẹ.
    Bóng mềm, không đổ bóng gắt như đèn studio."""
    for i, x in enumerate((-0.7, 0.7)):
        area_light(f"tran_{i}", (x, 0.2, 2.4), (x, 0.2, 0.0), (1.2, 0.3), 110)
    area_light("cua_so", (-2.6, -0.4, 1.4), (0, 0, 0.1), (1.6, 1.2), 60, color=(0.9, 0.95, 1.0))


# ------------------------------------------------------------------ LED: vật liệu theo (nút, trục, màu) để đổi pha
def led_mat(node: str, axis: str, c: str) -> bpy.types.Material:
    name = f"led_{node}_{axis}_{c}"
    return mat(name, K.LED_OFF[c], 0.15, coat=1.0, emit=K.LED_LIT[c], strength=0.0)


def set_signal(node: str, axis: str, state: str, frame: int | None = None) -> None:
    """Bật đúng một màu (R/Y/G) cho nhóm module `axis` của nút; frame != None thì đặt keyframe (đổi tức thời)."""
    for c in "RYG":
        sock = led_mat(node, axis, c).node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
        sock.default_value = LED_ON_STRENGTH if c == state else 0.0
        if frame is not None:
            sock.keyframe_insert("default_value", frame=frame)
            fc = led_mat(node, axis, c).node_tree.animation_data.action
            _constant_interp(fc)


def _constant_interp(action) -> None:
    """Đặt nội suy CONSTANT cho mọi keyframe (Blender 5 dùng layered action: duyệt cả layers/strips/channelbags)."""
    curves = list(getattr(action, "fcurves", []) or [])
    for layer in getattr(action, "layers", []) or []:
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []) or []:
                curves += list(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


def apply_phase(green: dict[str, str], frame: int | None = None) -> None:
    for n in B.NODES:
        for axis in ("NS", "EW"):
            set_signal(n, axis, "G" if green[n] == axis else "R", frame)


def build_led_module(node: str, appr: str, m: dict) -> None:
    """Module 56 × 21 mm nằm phẳng, LED ngửa lên; +x cục bộ = chiều xe chạy, đầu đỏ về phía ngã tư."""
    x, y, yaw = B.light_pose(node, appr)
    root = empty(f"den_{node}_{appr}", loc=(x, y, Z_TOP), rot_z=yaw)
    axis = B.FACE_AXIS[appr]
    box(f"den_{node}_{appr}_tape", (52, 18, 1.0), (0, 0, 0.5), mat("foam_tape", "#EDEDE6", 0.8), root)
    box(f"den_{node}_{appr}_pcb", (B.SIGNAL_L, B.SIGNAL_W, 1.6), (0, 0, 1.8), m["pcb_black"], root, bevel=0.3)
    box(f"den_{node}_{appr}_pins", (2.5, 10.2, 2.5), (-B.SIGNAL_L / 2 + 3, 0, 3.8), m["plastic_black"], root)
    for i, c in enumerate("RYG"):
        lx = 17 - i * 17
        lm = led_mat(node, axis, c)
        cyl(f"den_{node}_{appr}_led{c}", 4.0, 5.0, (lx, 0, 5.1), lm, root, segments=20)
        sphere(f"den_{node}_{appr}_dome{c}", 4.0, (lx, 0, 7.6), lm, root, scale=(1, 1, 0.9), segs=16)


def module_tail(node: str, appr: str) -> tuple[float, float]:
    x, y, yaw = B.light_pose(node, appr)
    r = math.radians(yaw)
    return x - math.cos(r) * (B.SIGNAL_L / 2 - 3), y - math.sin(r) * (B.SIGNAL_L / 2 - 3)


# ------------------------------------------------------------------ cảnh
def build_base() -> None:
    plane("table", 6000, 6000, (0, 0, 0), mat("table", "#B9AE9E", 0.6))     # bàn gỗ sáng / sàn
    box("bat", (B.SHEET_W, B.SHEET_H, B.BOARD_T), (0, 0, B.BOARD_T / 2), mat("bat_mep", "#EDEDE8", 0.7))
    plane("bat_decal", B.SHEET_W, B.SHEET_H, (0, 0, Z_TOP + 0.05),
          K.img_mat("decal_bat_5nut", os.path.join(TEX, "decal_bat_5nut.png"), 0.62))


def build_node_devices(node: str, m: dict) -> None:
    """Đế ra chân 38P + ESP32-DevKitC-32U (cổng USB quay ra mép bạt), ăng-ten FPC dán phẳng, nút dừng khẩn."""
    x0, y0, x1, y1 = B.eb_rect_world(node)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box(f"{node}_de_pcb", (x1 - x0, y1 - y0, 1.6), (cx, cy, Z_TOP + 4.2), m["pcb_black"], bevel=0.4)
    for k in (-1, 1):                                   # 4 chân đồng + 2 dãy cầu đấu vít xanh dọc cạnh dài
        for j in (-1, 1):
            cyl(f"{node}_de_chan{k}{j}", 1.6, 3.4, (cx + k * 25, cy + j * 29, Z_TOP + 1.7), m["gold"], segments=10)
        box(f"{node}_de_vit{k}", (7.5, y1 - y0 - 6, 8.0), (cx + k * 25.5, cy, Z_TOP + 9.0),
            mat("terminal_blue", "#2D6FD0", 0.45), bevel=0.5)
        box(f"{node}_de_cai{k}", (2.6, 50, 8.5), (cx + k * 12.7, cy, Z_TOP + 9.3), m["plastic_black"])
    up = B.INWARD_Y[node]                               # USB về phía -v cục bộ = -INWARD_Y theo y
    esp = empty(f"{node}_esp_goc", loc=(cx, cy, Z_TOP + 13.5), rot_z=90 if up > 0 else -90)
    esp.scale = (B.ESP_D / 48.3, B.ESP_W / 25.4, 1.0)   # build_esp32 là NodeMCU 48,3 × 25,4: kéo về DevKitC 54,4 × 27,9
    K.build_esp32(f"{node}_esp32", esp)
    ant_x = x1 + 14 if B.INWARD_X[node] < 0 else x0 - 14   # FPC dán phẳng phía ngoài đế, cách ≥ 2 cm kim loại
    box(f"{node}_antenna", (10, 38, 0.3), (ant_x, cy, Z_TOP + 0.2), mat("fpc", "#C9A35A", 0.4))
    tube(f"{node}_antenna_cap", [(cx, cy + up * 15, Z_TOP + 16), ((cx + ant_x) / 2, cy + up * 18, Z_TOP + 9),
                                 (ant_x, cy + up * 12, Z_TOP + 1)], 0.6, m["plastic_black"])
    bx, by = B.button_xy(node)
    K.build_button(f"{node}_dung_khan", loc=(bx, by, Z_TOP))
    for i, c in enumerate("RK"):                        # 2 dây nút → IO4 + GND trên cầu đấu
        tube(f"{node}_nut_day{c}", [(bx - 6 + 12 * i, by - up * 14, Z_TOP + 6), (bx - 6 + 12 * i, by - up * 22, Z_TOP + 3),
                                    (cx - 25.5 * (1 if i else -1), cy + up * 30, Z_TOP + 13)], 0.7, K.wire_mat(c))


def build_signal_wiring(node: str, m: dict) -> None:
    """4 module + cáp W (CAT5e) dán sát mặt bạt: đế ESP32 → vòng quanh ngã tư ở vùng vạch qua đường → nhánh tới
    đuôi từng module. Hai module đối diện mắc song song (HUONG_DAN_LAP_RAP.md mục 3)."""
    for a in "NSEW":
        build_led_module(node, a, m)
    jx, jy = B.JUNCTIONS[node]
    cat5 = mat("cat5e", "#8E9AA6", 0.5)
    ix, iy = B.INWARD_X[node], B.INWARD_Y[node]
    # các góc vòng theo thứ tự: góc cùng ô với đế ESP32 (u+, v-), rồi đi vòng
    corners_uv = [(1, -1), (-1, -1), (-1, 1), (1, 1)]
    ring = [(jx + u * ix * RING, jy + v * iy * RING) for u, v in corners_uv]
    x0, y0, x1, y1 = B.eb_rect_world(node)
    start = ((x0 + x1) / 2, y0 if iy < 0 else y1)    # đầu đế phía ngã tư (v lớn)
    pts = [(start[0], start[1], Z_TOP + 6), (start[0], ring[0][1], WIRE_Z), (ring[0][0], ring[0][1], WIRE_Z)]
    pts += [(x, y, WIRE_Z) for x, y in ring[1:]]
    tube(f"W_{node}", pts, 2.4, cat5, order=2)
    for a in "NSEW":
        tx, ty = module_tail(node, a)
        rx, ry = min(ring, key=lambda p: math.dist(p, (tx, ty)))
        tube(f"W_{node}_{a}", [(rx, ry, WIRE_Z), (tx, ry, WIRE_Z), (tx, ty, Z_TOP + 4.5)], 1.4, cat5, order=2)


def build_power(m: dict) -> None:
    """2 ô nguồn: jack DC + 2 cầu nối WAGO 5 cổng; dây V1–V5 đấu hình sao tới cầu đấu 5V/GND của đế, dán sát bạt.
    Adapter 5 V đặt trên bàn ngoài mép bạt."""
    wago = mat("wago", "#E9E6DE", 0.45)
    lever = mat("wago_lever", "#F07D1A", 0.4)
    for key, ((x0, y0, x1, y1), nodes) in B.POWER_PADS.items():
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        side = 1 if cy > 0 else -1                       # phía mép bạt gần nhất
        box(f"nguon{key}_jack", (14, 20, 12), (x0 + 10, cy, Z_TOP + 6), m["plastic_black"], bevel=0.8)
        for k in range(2):
            wx = cx + 6 + k * 20
            box(f"nguon{key}_wago{k}", (14, 30, 9), (wx, cy, Z_TOP + 4.5), wago, bevel=0.8)
            for j in range(5):
                box(f"nguon{key}_lever{k}{j}", (10, 4, 2), (wx, cy - 12 + j * 6, Z_TOP + 9.6), lever)
        K.build_adapter(f"adapter_{key}", loc=(x0 - 60, side * (B.YT + 90), 0), rot_z=90)
        tube(f"adapter_{key}_cap", [(x0 - 60, side * (B.YT + 70), 14), (x0 - 40, side * (B.YT + 20), 3),
                                    (x0 + 4, side * (B.YT - 2), Z_TOP + 2), (x0 + 4, cy + side * 10, Z_TOP + 4),
                                    (x0 + 4, cy, Z_TOP + 6)], 1.6, m["plastic_black"])
        for node in nodes:                               # V: dọc dải trống sát mép bạt rồi vào đế
            ex0, ey0, ex1, ey1 = B.eb_rect_world(node)
            px = (ex0 + ex1) / 2
            py = ey1 if side > 0 else ey0
            lane = side * (B.YT - 33)
            for j, c in enumerate("RK"):
                off = j * 3.0
                tube(f"V_{node}_{c}", [(cx + 26, cy + side * (8 + off), Z_TOP + 8), (cx + 26, lane + side * off, WIRE_Z),
                                       (px + off, lane + side * off, WIRE_Z), (px + off, py, Z_TOP + 5)],
                     0.9, K.wire_mat(c), order=2)


def build_pi(m: dict) -> None:
    """Pi 5 trong vỏ ABS trên ô 'AI BIÊN · PI 5' cạnh J5; nguồn P1 qua cáp USB-C ra mép trước."""
    x0, y0, x1, y1 = B.pi_rect_world()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.build_pi_case("pi5", loc=(cx, cy, Z_TOP))
    K.build_adapter("pi_psu", loc=(cx + 160, B.YB - 90, 0), rot_z=90, white=True).scale = (0.62, 0.9, 0.95)
    tube("pi_psu_cap", [(cx + 160, B.YB - 70, 14), (cx + 120, B.YB - 10, 3), (cx - 46, cy - 20, Z_TOP + 3),
                        (cx - 46, cy - 18, Z_TOP + 10)], 1.6, m["plastic_white"])


def build_static_cars() -> list[bpy.types.Object]:
    out = []
    for i, (node, appr, dist) in enumerate(B.CARS):
        x, y, heading = B.car_pose(node, appr, dist)
        o = K.build_car(f"xe{i:02d}_{node}_{appr}", CAR_COLORS[(i * 7) % len(CAR_COLORS)])
        o.location = (x * MM, y * MM, Z_TOP * MM)
        o.rotation_euler = (0, 0, math.radians(heading + ((i * 37) % 5 - 2) * 0.6))
        out.append(o)
    stalls = B.stall_centres()
    for k in B.PARKED:
        x, y = stalls[k]
        o = K.build_car(f"xe_do{k}", CAR_COLORS[(k * 3 + 1) % len(CAR_COLORS)])
        o.location = (x * MM, y * MM, Z_TOP * MM)
        o.rotation_euler = (0, 0, math.radians(90))
        out.append(o)
    return out


def build_scene(green: dict[str, str], cars: bool = True) -> None:
    m = K.M()
    build_base()
    for n in B.NODES:
        build_node_devices(n, m)
        build_signal_wiring(n, m)
    build_power(m)
    build_pi(m)
    if cars:
        build_static_cars()
    apply_phase(green)
    room_lights()


# ------------------------------------------------------------------ máy quay
VIEWS = {
    "hero": dict(loc=(-700, -1450, 1050), target=(60, -20, 0), lens=30, res=(2400, 1500)),
    "top": dict(loc=(0, 0, 3000), rot=(0, 0, 0), ortho=1.9, res=(2400, 1600)),
    "closeup_J5": dict(loc=(-520, -1080, 420), target=(-120, -430, 20), lens=55, res=(2400, 1500),
                       focus=(-120, -430, 20), fstop=8),
    "video": dict(fit=True, res=VIDEO_RES),       # camera ảo quay video đầu vào cho vision
}


def make_camera(name: str, v: dict) -> bpy.types.Object:
    cd = bpy.data.cameras.new(name)
    cd.clip_start = 0.001
    cd.clip_end = 30
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    if v.get("fit"):
        cd.lens = VIDEO_LENS
        cd.sensor_fit = "HORIZONTAL"
        cd.sensor_width = VIDEO_SENSOR
        fit_video_camera(o, v["res"])
        return o
    o.location = Vector(v["loc"]) * MM
    if "ortho" in v:
        cd.type = "ORTHO"
        cd.ortho_scale = v["ortho"]
    else:
        cd.lens = v["lens"]
    if "rot" in v:
        o.rotation_euler = tuple(math.radians(a) for a in v["rot"])
    else:
        o.rotation_euler = (Vector(v["target"]) * MM - o.location).to_track_quat("-Z", "Y").to_euler()
    if "focus" in v:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(v["focus"]) * MM - o.location).length
        cd.dof.aperture_fstop = v["fstop"]
    return o


def _bat_corners(margin: float) -> list[Vector]:
    return [Vector((sx * (B.XR + margin), sy * (B.YT + margin), Z_TOP)) * MM for sx in (-1, 1) for sy in (-1, 1)]


def fit_video_camera(cam: bpy.types.Object, res: tuple[int, int]) -> None:
    """Camera nghiêng VIDEO_TILT_DEG từ phía khán giả (Nam), lùi tới khi cả bạt (+ lề) vừa khung, rồi canh giữa dọc."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    t = math.radians(VIDEO_TILT_DEG)
    view = Vector((0, math.sin(t), -math.cos(t)))
    cam.rotation_euler = view.to_track_quat("-Z", "Y").to_euler()
    corners = _bat_corners(VIDEO_MARGIN_MM)
    target = Vector((0, 0, Z_TOP * MM))

    def fits(d: float, tgt: Vector) -> tuple[bool, float, float]:
        cam.location = tgt - view * d
        bpy.context.view_layer.update()
        co = [world_to_camera_view(sc, cam, p) for p in corners]
        ok = all(0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0 for c in co)
        return ok, min(c.y for c in co), max(c.y for c in co)

    for _ in range(4):
        lo, hi = 0.5, 10.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if fits(mid, target)[0]:
                hi = mid
            else:
                lo = mid
        _, ymin, ymax = fits(hi, target)
        shift = (0.5 - (ymin + ymax) / 2)               # lệch dọc trong khung → dời điểm nhìn theo y bạt
        target = target + Vector((0, -shift * 1.2 * B.SHEET_H * MM, 0))
    fits(hi, target)
    cam["fit_dist_m"] = hi


def _collect(name: str, objs) -> None:
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)


def tidy_viewport() -> None:
    sc = bpy.context.scene
    _collect("May_quay_render", [o for o in sc.objects if o.type == "CAMERA"])
    _collect("Den_phong", [o for o in sc.objects if o.type == "LIGHT"])
    for name in ("May_quay_render", "Den_phong"):
        bpy.context.view_layer.layer_collection.children[name].hide_viewport = True
    bpy.data.objects["table"].hide_select = True
    rot = Euler((math.radians(55), 0, math.radians(-25))).to_quaternion()
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.clip_start, space.clip_end = 0.002, 200
                    space.shading.type = "MATERIAL"
                    space.region_3d.view_location = (0, -0.1, 0.05)
                    space.region_3d.view_distance = 2.8
                    space.region_3d.view_rotation = rot


def anchors_world() -> dict[str, tuple[float, float, float]]:
    a: dict[str, tuple[float, float, float]] = {}
    for n, (jx, jy) in B.JUNCTIONS.items():
        a[n] = (jx, jy, Z_TOP)
        x0, y0, x1, y1 = B.eb_rect_world(n)
        a[f"esp_{n}"] = ((x0 + x1) / 2, (y0 + y1) / 2, Z_TOP + 18)
        a[f"dung_khan_{n}"] = (*B.button_xy(n), Z_TOP + 26)
        for ap in "NSEW":
            a[f"den_{n}_{ap}"] = (*B.light_pose(n, ap)[:2], Z_TOP + 8)
    x0, y0, x1, y1 = B.pi_rect_world()
    a["pi"] = ((x0 + x1) / 2, (y0 + y1) / 2, Z_TOP + 35)
    for key, ((x0, y0, x1, y1), _) in B.POWER_PADS.items():
        a[f"nguon_{key}"] = ((x0 + x1) / 2, (y0 + y1) / 2, Z_TOP + 10)
    a["bai_do"] = ((B.LOT[0] + B.LOT[2]) / 2, (B.LOT[1] + B.LOT[3]) / 2, Z_TOP)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a[f"bat_{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"] = (sx * B.XR, sy * B.YT, Z_TOP)
    return a


def project(cam, pts: dict, res) -> dict:
    sc = bpy.context.scene
    out = {}
    for k, p in pts.items():
        co = world_to_camera_view(sc, cam, Vector(p) * MM)
        out[k] = [round(co.x * res[0], 1), round((1 - co.y) * res[1], 1), round(co.z, 4)]
    return out


def rois_px(cam, res) -> dict[str, list[list[float]]]:
    return {B.approach_id(n, a): [project(cam, {"p": (x, y, Z_TOP)}, res)["p"][:2] for x, y in B.roi_rect(n, a)]
            for n in B.NODES for a in "NSEW"}


def mm_per_px(cam, res, node: str) -> float:
    """Độ phân giải mặt đường ở tâm nút (mm/px, theo phương ngang ảnh) để báo cỡ xe trong video."""
    jx, jy = B.JUNCTIONS[node]
    p = project(cam, {"a": (jx - 50, jy, Z_TOP), "b": (jx + 50, jy, Z_TOP)}, res)
    return 100.0 / math.dist(p["a"][:2], p["b"][:2])


def render_views(views: list[str], cams: dict, percent: int, do_render: bool) -> None:
    sc = bpy.context.scene
    raw = K.ensure_dir(os.path.join(RENDERS, "raw"))
    path = os.path.join(RENDERS, "anchors.json")
    data = json.load(open(path)) if os.path.exists(path) else {}
    bpy.context.view_layer.update()
    for name in views:
        v, cam = VIEWS[name], cams[name]
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = v["res"]
        sc.render.resolution_percentage = percent
        res = (v["res"][0] * percent // 100, v["res"][1] * percent // 100)
        entry = {"res": res, "anchors": project(cam, anchors_world(), res)}
        if name == "video":
            full = v["res"]
            entry["rois_full_res"] = rois_px(cam, full)
            entry["mm_per_px"] = {n: round(mm_per_px(cam, full, n), 3) for n in B.NODES}
            entry["car_len_px"] = {n: round(B.CAR_L / mm_per_px(cam, full, n), 1) for n in B.NODES}
            entry["camera"] = {"loc_mm": [round(c / MM, 1) for c in cam.location], "tilt_deg": VIDEO_TILT_DEG,
                               "lens_mm": VIDEO_LENS, "sensor_mm": VIDEO_SENSOR}
        data[name] = entry
        if do_render:
            sc.render.filepath = os.path.join(raw, f"{name}.png")
            print(f"[render] {name} {res}")
            bpy.ops.render.render(write_still=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("anchors ->", path)


def main() -> None:
    args = parse_args()
    reset_scene()
    setup_render(args.engine, args.samples)
    build_scene(parse_phase(args.phase), cars=not args.no_cars)
    cams = {name: make_camera(f"cam_{name}", v) for name, v in VIEWS.items()}
    bpy.context.scene.camera = cams["hero"]
    tidy_viewport()
    bpy.ops.wm.save_as_mainfile(filepath=args.save)
    try:
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()
    except RuntimeError as exc:
        print("không đổi được sang đường dẫn tương đối:", exc)
    views = [v.strip() for v in args.views.split(",") if v.strip()]
    render_views(views, cams, args.percent, not args.no_render)


if __name__ == "__main__":
    main()
