"""Video trình diễn có chú thích cho sa bàn 5 nút (bản 5 nút của hud_video.py).

Khung ra 1920 × 1080: video render 1280 × 720 giữ nguyên ở góc trên trái (không vẽ đè lên sa bàn ngoài ROI và
hộp xe), cột phải là khung DASHBOARD 5 nút (pha, số giây, số xe từng hướng), dải dưới là chuỗi xử lý, nhật ký sự
kiện và chú thích giới hạn.

  uv run -q --with opencv-python-headless --with numpy --with pillow --with onnxruntime python hud_video_5nut.py \\
      --video ../video_demo_5nut/video_demo_5nut_150s.mp4 --scenario ../video_demo_5nut/kich_ban_train.json \\
      --rois ../video_demo_5nut/rois_video_5nut.json --out ../video_demo_5nut/video_trinh_dien_5nut_150s.mp4 \\
      [--repo ../../../vedc-traffic-flow --model <repo>/models/yolo11n_sa_ban.onnx] [--title "..."]

- Có --model: hộp xe và số xe trong ROI là kết quả YOLO THẬT chạy trên từng khung (VehicleDetector của repo,
  1 lớp, ngưỡng 0,4). Không có --model: số xe lấy từ mô phỏng (ghi rõ ở chân video).
- Đèn và số giây lấy từ bộ điều khiển rút gọn trong mô phỏng Blender, KHÔNG phải log graph-control. Sa bàn thật chỉ
  có đèn R/Y/G; số giây chỉ nằm trong khung dashboard.
- Cảnh tình huống (khóa "su_co" trong kịch bản): khung ROI bị che có viền nét đứt và hiện "thật n · AI m"; xe hỏng có
  nhãn "XE HỎNG".
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
OUT_W, OUT_H = 1920, 1080
VID_X, VID_Y = 0, 64
PANEL_X = 1296
COLORS = {"G": (47, 158, 68), "Y": (242, 193, 78), "R": (214, 59, 59), "-": (70, 74, 82)}   # "-": đèn tắt (nháy vàng)
BG, CARD, INK, WHITE, DIM, SOFT = (13, 16, 21), (30, 36, 45), (30, 35, 41), (255, 255, 255), (140, 147, 156), (205, 211, 218)
ACCENT, WARN = (64, 140, 230), (242, 150, 40)
AXIS_VN = {"NS": "Bắc–Nam", "EW": "Đông–Tây"}
PIPELINE = ["Video sa bàn", "YOLO đếm xe", "Telemetry MQTT", "Graph-Control", "Lệnh pha", "5 × ESP32 → đèn"]
APPRS = ("N", "S", "E", "W")
LOG_AGE_S, FLASH_S = 14.0, 3.0
_FONTS: dict = {}
ANCHORS_DEFAULT = Path(__file__).resolve().parent.parent / "renders_5nut" / "anchors.json"
# Chỉnh màu CHỈ cho ảnh hiển thị (YOLO vẫn chạy trên khung gốc): render AgX + nền phòng sáng ra màu bạc, tương phản thấp
GRADE_PIVOT, GRADE_CONTRAST, GRADE_GAMMA, GRADE_SAT = 0.62, 1.45, 1.15, 1.6
# Hộp đèn minh họa phóng to, đặt ngay trên vị trí chiếu của module LED thật (module nằm phẳng, chỉ ~4 px trong khung)
HEAD_W, HEAD_H, HEAD_LIFT, LAMP_R, LAMP_STEP, GLOW_R = 16, 44, 6, 5, 14, 13
LAMP_LIT = {"R": (255, 50, 40), "Y": (255, 200, 30), "G": (40, 235, 90)}
LAMP_OFF = {"R": (70, 25, 25), "Y": (70, 60, 20), "G": (20, 60, 30)}


def grade(bgr: np.ndarray) -> np.ndarray:
    x = bgr.astype(np.float32) / 255.0
    x = np.clip(GRADE_PIVOT + (x - GRADE_PIVOT) * GRADE_CONTRAST, 0.0, 1.0) ** GRADE_GAMMA
    hsv = cv2.cvtColor((x * 255.0).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * GRADE_SAT, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def load_light_anchors(path: Path) -> list[tuple[str, str, float, float]]:
    """(nút, trục, x, y) của 20 module đèn trên khung video 1280 × 720 (camera 'video' của dung_canh_5nut.py)."""
    anchors = json.loads(path.read_text())["video"]["anchors"]
    out = []
    for key, (x, y, _depth) in anchors.items():
        parts = key.split("_")
        if len(parts) == 3 and parts[0] == "den":
            out.append((parts[1], "NS" if parts[2] in ("N", "S") else "EW", x, y))
    return out


def draw_signal_heads(img: Image.Image, lights: list, nodes: dict) -> Image.Image:
    base = img.convert("RGBA")
    glow, top = Image.new("RGBA", img.size, (0, 0, 0, 0)), Image.new("RGBA", img.size, (0, 0, 0, 0))
    g, d = ImageDraw.Draw(glow), ImageDraw.Draw(top)
    for node, axis, x, y in lights:
        state = nodes.get(node, {}).get(axis, "R")
        x0, y0 = x - HEAD_W / 2, y - HEAD_H - HEAD_LIFT
        d.line((x, y0 + HEAD_H, x, y), fill=(40, 40, 40, 255), width=3)
        d.rounded_rectangle((x0, y0, x0 + HEAD_W, y0 + HEAD_H), radius=4, fill=(25, 25, 28, 255),
                            outline=(255, 255, 255, 255), width=1)
        for i, c in enumerate("RYG"):
            cy = y0 + 8 + i * LAMP_STEP
            lit = c == state
            if lit:
                g.ellipse((x - GLOW_R, cy - GLOW_R, x + GLOW_R, cy + GLOW_R), fill=(*LAMP_LIT[c], 170))
            d.ellipse((x - LAMP_R, cy - LAMP_R, x + LAMP_R, cy + LAMP_R), fill=(*(LAMP_LIT if lit else LAMP_OFF)[c], 255))
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    return Image.alpha_composite(Image.alpha_composite(base, glow), top)


def f(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(FONT_B if bold else FONT, size)
    return _FONTS[key]


def secs_text(st: dict) -> str:
    s = st["secs"]
    if st["dir"] == "up":
        return f"{int(s)}"
    return f"{math.ceil(s)}" if s > 0 else "0"


def phase_title(st: dict) -> tuple[str, tuple[int, int, int]]:
    ns, ew = st["NS"], st["EW"]
    if st.get("safe_stop") == "nhay_vang" or (ns, ew) == ("-", "-"):
        return "Nháy vàng", COLORS["Y"]
    if "G" in (ns, ew):
        return f"{AXIS_VN['NS' if ns == 'G' else 'EW']} xanh", COLORS["G"]
    if "Y" in (ns, ew):
        return "Vàng", COLORS["Y"]
    return "All-red", COLORS["R"]


def active_su_co(sc: dict, t: float) -> list[dict]:
    return [ev for ev in sc.get("su_co", []) if ev["t0"] <= t < ev["t1"]]


def dashed_poly(d: ImageDraw.ImageDraw, pts: list, color, dash: float = 8.0) -> None:
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / dash))
        for k in range(0, n, 2):
            a, b = k / n, min(1.0, (k + 1) / n)
            d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=color, width=3)


# ---- model 2 lớp (16/11): 0 = ô tô, 1 = xe máy; số trong ROI là XE CON QUY ĐỔI như VISION_CLASS_PCU của vision
PCU = (1.0, 0.3)
BOX_COL = {0: (80, 230, 255, 235), 1: (255, 214, 90, 235)}     # ô tô xanh lơ, xe máy vàng


def make_detector(repo: str, model: str, input_size: int = 640, num_classes: int = 1):
    """VehicleDetector của repo (đường dẫn mới services/vision/vision/ sau refactor 16/11, đường cũ dự phòng)."""
    sys.path.insert(0, repo)
    try:
        from services.vision.vision.detector import VehicleDetector
    except ImportError:
        from services.vision.detector import VehicleDetector
    return VehicleDetector(model_path=model, conf_threshold=0.4, input_size=input_size, num_classes=num_classes,
                           vehicle_classes=tuple(range(num_classes)))


def fmt_q(q: float) -> str:
    """'2', '1,3' (xe con quy đổi, dấu phẩy thập phân)."""
    q = round(float(q), 1)
    return str(int(q)) if q == int(q) else f"{q:.1f}".replace(".", ",")


def draw_video_layer(d, rois: dict, counts: dict, truth: dict, boxes: list, broken_xy: list, covered: set,
                     use_ai: bool, classes: list | None = None) -> None:
    """ROI + số xe + hộp YOLO, tọa độ video cộng (VID_X, VID_Y)."""
    for k, (x, y, w, h) in enumerate(boxes):
        col = BOX_COL.get(classes[k], BOX_COL[0]) if classes and k < len(classes) else BOX_COL[0]
        d.rectangle((VID_X + x, VID_Y + y, VID_X + x + w, VID_Y + y + h), outline=col, width=2)
    for node, polys in rois["nodes"].items():
        for name, pts in polys.items():
            q = counts.get(name, 0)
            pp = [(VID_X + p[0], VID_Y + p[1]) for p in pts]
            col = (120, 190, 255) if q == 0 else ((242, 170, 40) if q <= 1.0 else (230, 70, 60))
            cx = sum(p[0] for p in pp) / len(pp)
            cy = sum(p[1] for p in pp) / len(pp)
            if name in covered:
                dashed_poly(d, pp, (255, 90, 90, 255))
                label = f"thật {truth.get(name, 0)} · AI {fmt_q(q)}" if use_ai else f"thật {truth.get(name, 0)}"
                tw = d.textlength(label, font=f(14, True)) + 16
                d.rounded_rectangle((cx - tw / 2, cy - 30, cx + tw / 2, cy - 8), radius=6, fill=(200, 40, 40, 235))
                d.text((cx, cy - 19), label, font=f(14, True), fill=WHITE, anchor="mm")
                continue
            d.polygon(pp, fill=(*col, 50 if q else 22), outline=(*col, 220))
            hw = 11 if fmt_q(q).isdigit() else 16
            d.rounded_rectangle((cx - hw, cy - 10, cx + hw, cy + 10), radius=6, fill=(20, 24, 30, 210))
            d.text((cx, cy), fmt_q(q), font=f(14, True), fill=WHITE, anchor="mm")
    for bx, by in broken_xy:
        d.rounded_rectangle((VID_X + bx - 44, VID_Y + by + 18, VID_X + bx + 44, VID_Y + by + 40), radius=6,
                            fill=(242, 120, 20, 240))
        d.text((VID_X + bx, VID_Y + by + 29), "XE HỎNG", font=f(13, True), fill=WHITE, anchor="mm")


def draw_node_card(d, box, node: str, st: dict, counts: dict, starve: float) -> None:
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=10, fill=CARD)
    title, col = phase_title(st)
    d.rectangle((x0, y0 + 10, x0 + 4, y1 - 10), fill=col)
    d.text((x0 + 18, y0 + 24), node, font=f(26, True), fill=WHITE, anchor="lm")
    d.text((x0 + 66, y0 + 24), title, font=f(18, True), fill=col, anchor="lm")
    d.text((x1 - 16, y0 + 26), f"{secs_text(st)} s", font=f(34, True), fill=WHITE, anchor="rm")
    up_label = "đang nháy" if st.get("safe_stop") == "nhay_vang" else "đã xanh"
    d.text((x1 - 16, y0 + 52), up_label if st["dir"] == "up" else "còn lại", font=f(12), fill=DIM, anchor="rm")
    cell = (x1 - x0 - 36) / len(APPRS)
    for i, appr in enumerate(APPRS):
        axis = "NS" if appr in "NS" else "EW"
        cx, cy = x0 + 30 + i * cell, y1 - 26
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=COLORS[st[axis]])
        d.text((cx, cy), appr, font=f(13, True), fill=INK if st[axis] == "Y" else WHITE, anchor="mm")
        d.text((cx + 19, cy), f"{fmt_q(counts.get(f'{node}_{appr}_IN', 0))} xe", font=f(15), fill=SOFT, anchor="lm")
    if starve > 0:
        d.text((x0 + 66, y0 + 50), f"hướng chờ lâu nhất: {starve:.0f} s đỏ", font=f(12), fill=DIM, anchor="lm")


def red_wait(sc: dict, fi: int) -> dict:
    """Giây đỏ liên tục lâu nhất của mỗi nút tính tới khung fi (để thấy có hướng nào bị bỏ đói)."""
    out = {}
    fps = sc["fps"]
    hud = sc["hud"]
    for node in hud[0]["nodes"]:
        best = 0
        for axis in ("NS", "EW"):
            k = fi
            while k >= 0 and hud[k]["nodes"][node][axis] != "G":
                k -= 1
            best = max(best, (fi - k) / fps)
        out[node] = best
    return out


def draw_panel(d, hud: dict, counts: dict, waits: dict, use_ai: bool) -> None:
    x0, y0, x1, y1 = PANEL_X, VID_Y, OUT_W - 16, VID_Y + 720
    d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=(19, 23, 30), outline=(60, 68, 80), width=2)
    for k, c in enumerate(((236, 106, 94), (244, 191, 79), (97, 197, 84))):
        d.ellipse((x0 + 16 + k * 20, y0 + 14, x0 + 28 + k * 20, y0 + 26), fill=c)
    d.text((x0 + 86, y0 + 20), "Dashboard EdgeFlow AI (minh họa)", font=f(16, True), fill=SOFT, anchor="lm")
    d.text((x1 - 16, y0 + 20), "số xe: YOLO" if use_ai else "số xe: mô phỏng", font=f(13, True),
           fill=ACCENT if use_ai else DIM, anchor="rm")
    top, pad = y0 + 44, 12
    ch = (y1 - top - pad * 6) / 5
    for k, (node, st) in enumerate(hud["nodes"].items()):
        cy0 = top + pad + k * (ch + pad)
        draw_node_card(d, (x0 + pad, cy0, x1 - pad, cy0 + ch), node, st, counts, waits.get(node, 0))


def draw_bottom(d, sc: dict, t: float, on: bool, footnote: str) -> None:
    y0 = VID_Y + 720 + 16
    n = len(PIPELINE)
    bw, gap = 268, 46
    x0 = (OUT_W - (n * bw + (n - 1) * gap)) / 2
    pulse = any(0 <= t - e["t"] < 1.6 for e in sc["events"] if "chuyển sang" in e["text"])
    for i, name in enumerate(PIPELINE):
        lit = i == 0 or on
        hot = on and pulse and i >= 3
        fill = (38, 44, 54) if not lit else ((242, 170, 40) if hot else (47, 110, 190))
        bx = x0 + i * (bw + gap)
        d.rounded_rectangle((bx, y0, bx + bw, y0 + 40), radius=10, fill=fill)
        d.text((bx + bw / 2, y0 + 20), name, font=f(17, True), fill=WHITE if lit else DIM, anchor="mm")
        if i < n - 1:
            d.text((bx + bw + gap / 2, y0 + 20), "›", font=f(30, True), fill=WHITE if lit else DIM, anchor="mm")
    ly0 = y0 + 56
    d.rounded_rectangle((16, ly0, OUT_W - 16, OUT_H - 46), radius=12, fill=(19, 23, 30))
    d.text((32, ly0 + 18), "Nhật ký sự kiện", font=f(14, True), fill=DIM, anchor="lm")
    shown = [e for e in sc["events"] if 0 <= t - e["t"] <= LOG_AGE_S][-5:]
    for i, e in enumerate(shown):
        age = t - e["t"]
        a = int(255 * (1.0 if age < 8 else max(0.35, 1 - (age - 8) / 6)))
        warn = any(w in e["text"] for w in ("hỏng", "che"))
        col = (*((255, 170, 90) if warn else (255, 255, 255)), a)
        d.text((32, ly0 + 44 + 24 * i), f"{e['t']:5.1f} s   {e['text']}", font=f(16, bold=age < 3), fill=col,
               anchor="lm")
    d.rectangle((0, OUT_H - 36, OUT_W, OUT_H), fill=(8, 10, 13))
    d.text((16, OUT_H - 18), footnote, font=f(13), fill=SOFT, anchor="lm")


def draw(frame: np.ndarray, fi: int, sc: dict, rois: dict, det, title: str, lights: list | None = None) -> np.ndarray:
    fps = sc["fps"]
    t = fi / fps
    hud = sc["hud"][min(fi, len(sc["hud"]) - 1)]
    truth = sc["roi_truth"][min(fi, len(sc["roi_truth"]) - 1)]
    on = hud["on"]
    boxes, counts, classes = [], dict(truth), None
    if det is not None:
        boxes, _ = det.detect(frame)
        classes = list(getattr(det, "last_class_ids", []))
        two = det.num_classes >= 2 and len(classes) == len(boxes)
        ws = [PCU[c] if two and c < len(PCU) else 1.0 for c in (classes if two else [0] * len(boxes))]
        cs = [(x + w / 2, y + h / 2) for x, y, w, h in boxes]
        counts = {}
        for polys in rois["nodes"].values():
            for name, pts in polys.items():
                poly = np.array(pts, np.int32)
                counts[name] = round(sum(w for c, w in zip(cs, ws)
                                         if cv2.pointPolygonTest(poly, (float(c[0]), float(c[1])), False) >= 0), 1)
    evs = active_su_co(sc, t)
    covered = {f"{e['node']}_{e['appr']}_IN" for e in evs if e["loai"] == "che"}
    broken_xy = []
    if any(e["loai"] == "xe_hong" for e in evs):
        for tr in sc["tracks"]:
            k = fi - tr["f0"]
            if tr.get("broken") and 0 <= k < len(tr["x"]) and tr["vis"][k]:
                broken_xy.append(tr["px"][k] if "px" in tr else None)
        broken_xy = [p for p in broken_xy if p]

    canvas = Image.new("RGBA", (OUT_W, OUT_H), (*BG, 255))
    shown = Image.fromarray(cv2.cvtColor(grade(frame) if lights is not None else frame, cv2.COLOR_BGR2RGB))
    if lights:
        shown = draw_signal_heads(shown, lights, hud["nodes"])
    canvas.paste(shown, (VID_X, VID_Y))
    over = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    if on:
        draw_video_layer(d, rois, counts, truth, boxes, broken_xy, covered, det is not None, classes)
    d.text((24, 32), title, font=f(26, True), fill=WHITE, anchor="lm")
    d.text((OUT_W - 24, 32), f"t = {t:5.1f} s", font=f(24, True), fill=SOFT, anchor="rm")
    mode = "EDGEFLOW AI ĐANG ĐIỀU KHIỂN" if on else "ĐÈN CHU KỲ CỐ ĐỊNH"
    d.rounded_rectangle((OUT_W - 520, 14, OUT_W - 170, 50), radius=18, fill=COLORS["G"] if on else (95, 102, 112))
    d.text((OUT_W - 345, 32), mode, font=f(15, True), fill=WHITE, anchor="mm")
    for k, ev in enumerate(evs):
        txt = (f"SỰ CỐ: xe hỏng chắn {ev['node']}_{ev['appr']}_IN" if ev["loai"] == "xe_hong"
               else f"SỰ CỐ: vật che camera ở {ev['node']}_{ev['appr']}_IN")
        d.rounded_rectangle((16, VID_Y + 12 + k * 40, 16 + 26 + d.textlength(txt, font=f(17, True)),
                             VID_Y + 46 + k * 40), radius=8, fill=(200, 60, 30, 235))
        d.text((29, VID_Y + 29 + k * 40), txt, font=f(17, True), fill=WHITE, anchor="lm")
    if on and 0 <= t - sc["t_on"] <= FLASH_S and sc["t_on"] > 0:
        a = int(235 * min(1.0, (FLASH_S - (t - sc["t_on"])) / 1.2))
        d.rounded_rectangle((640 - 330, VID_Y + 320, 640 + 330, VID_Y + 392), radius=14, fill=(47, 158, 68, a))
        d.text((640, VID_Y + 356), "EDGEFLOW AI KÍCH HOẠT", font=f(34, True), fill=(255, 255, 255, a), anchor="mm")
    draw_panel(d, hud, counts, red_wait(sc, min(fi, len(sc["hud"]) - 1)), det is not None)
    src = "hộp xanh và số xe là kết quả YOLO thật trên từng khung" if det is not None else "số xe lấy từ mô phỏng"
    lamp = ("hộp đèn trên hình vẽ phóng to (thật: module LED R/Y/G nằm phẳng), theo bộ điều khiển rút gọn của mô phỏng"
            if lights else "đèn theo bộ điều khiển rút gọn của mô phỏng")
    draw_bottom(d, sc, t, on, f"Video render 3D (Blender), không phải ảnh camera · {src} · {lamp} · xe không dừng "
                              "theo đèn LED thật (vòng hở) · số giây chỉ trên dashboard")
    out = Image.alpha_composite(canvas, over).convert("RGB")
    return cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2BGR)


def add_pixel_tracks(sc: dict, labels_path: str) -> None:
    """Gắn tâm hộp nhãn (px) cho xe hỏng để đặt chữ "XE HỎNG"."""
    if not labels_path:
        return
    labels = json.loads(Path(labels_path).read_text())["labels"]
    for tr in sc["tracks"]:
        if not tr.get("broken"):
            continue
        tr["px"] = []
        for k in range(len(tr["x"])):
            hit = [b for b in labels.get(str(tr["f0"] + k), []) if b[4] == tr["id"]]
            tr["px"].append(((hit[0][0] + hit[0][2]) / 2, (hit[0][1] + hit[0][3]) / 2) if hit else None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--rois", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--labels", default="", help="nhãn từ dung_video_5nut.py, để đặt chữ XE HỎNG")
    ap.add_argument("--repo", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--title", default="EdgeFlow AI · sa bàn 5 nút · mô phỏng luồng hệ thống")
    ap.add_argument("--anchors", default=str(ANCHORS_DEFAULT), help="anchors.json của dung_canh_5nut.py (camera 'video')")
    ap.add_argument("--goc", action="store_true", help="giữ màu render gốc, không vẽ hộp đèn minh họa")
    ap.add_argument("--imgsz", type=int, default=640, help="cỡ đầu vào ONNX (model xuất tĩnh)")
    ap.add_argument("--num-classes", type=int, default=1, help="2 cho model ô tô + xe máy (16/11)")
    args = ap.parse_args()
    lights = None if args.goc else load_light_anchors(Path(args.anchors))
    sc = json.loads(Path(args.scenario).read_text())
    rois = json.loads(Path(args.rois).read_text())
    add_pixel_tracks(sc, args.labels)
    det = None
    if args.model:
        det = make_detector(args.repo, args.model, args.imgsz, args.num_classes)
    cap = cv2.VideoCapture(args.video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    writer = cv2.VideoWriter(args.out, cv2.VideoWriter_fourcc(*"mp4v"), fps, (OUT_W, OUT_H))
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        writer.write(draw(fr, i, sc, rois, det, args.title, lights))
        i += 1
        if i % 300 == 0:
            print(f"{i} khung", flush=True)
    writer.release()
    print(f"{i} khung -> {args.out}")
    return 0 if i else 1


if __name__ == "__main__":
    sys.exit(main())
