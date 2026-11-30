"""Đồ họa cho clip tổng hợp: phụ đề, khung nhấn trên sa bàn, phóng nhẹ, và các thẻ vẽ bằng code (1920 × 1080).

Tọa độ "canvas" là tọa độ khung HUD của hud_video_5nut.py: video 1280 × 720 đặt ở (0, 64), dashboard bên phải.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from am_thanh_clip import TTS_NAME
from kich_ban_clip import LIMITS, ROOT

W, H = 1920, 1080
FONT_DIR = Path(__file__).resolve().parent / "fonts"
BG = (13, 16, 21)
INK, SOFT, DIM = (255, 255, 255), (205, 211, 218), (140, 147, 156)
YELLOW, GREEN, RED, AMBER, BLUE = (255, 205, 60), (47, 190, 90), (225, 70, 60), (242, 150, 40), (70, 150, 240)
VID_Y, PANEL_X = 64, 1296
CAP_TOP = 858
PUNCT = ".,:;?!)"
_F: dict = {}
ROIS = json.loads((ROOT / "video_demo_5nut/rois_video_5nut.json").read_text())["nodes"]
NODES = ["J1", "J2", "J3", "J4", "J5"]


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key not in _F:
        _F[key] = ImageFont.truetype(str(FONT_DIR / f"BeVietnamPro-{weight}.ttf"), size)
    return _F[key]


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def fade(t: float, t0: float, t1: float, ramp: float = 0.35) -> float:
    """Độ hiện 0..1 của một phần tử sống trong [t0, t1)."""
    if t < t0 or t >= t1:
        return 0.0
    return ease(min((t - t0) / ramp, (t1 - t) / ramp, 1.0))


# ---------------------------------------------------------------- đích trên canvas
def target_rect(target: str) -> tuple[float, float, float, float]:
    kind, name = target.split(":", 1)
    if kind == "roi":
        node = name.split("_")[0]
        pts = ROIS[node][name]
    elif kind == "node":
        pts = [p for poly in ROIS[name].values() for p in poly]
    elif kind == "panel":
        k = NODES.index(name)
        top, pad = VID_Y + 44, 12
        ch = (720 - 44 - pad * 6) / 5
        y0 = top + pad + k * (ch + pad)
        return (PANEL_X + pad, y0, W - 16 - pad, y0 + ch)
    else:
        raise ValueError(target)
    xs, ys = [p[0] for p in pts], [p[1] + VID_Y for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


class Zoom:
    """Phép phóng: canvas › khung ra. s = 1 là không phóng."""

    def __init__(self, cx: float = W / 2, cy: float = H / 2, s: float = 1.0):
        self.s = s
        w, h = W / s, H / s
        self.x0 = min(max(cx - w / 2, 0), W - w)
        self.y0 = min(max(cy - h / 2, 0), H - h)

    def apply(self, img: Image.Image) -> Image.Image:
        if self.s <= 1.001:
            return img
        box = (self.x0, self.y0, self.x0 + W / self.s, self.y0 + H / self.s)
        return img.resize((W, H), Image.LANCZOS, box=box)

    def pt(self, x: float, y: float) -> tuple[float, float]:
        return ((x - self.x0) * self.s, (y - self.y0) * self.s)


def zoom_at(t: float, zooms: list) -> Zoom:
    for z0, z1, target, s in zooms:
        a = fade(t, z0, z1, ramp=0.8)
        if a > 0:
            x0, y0, x1, y1 = target_rect(target)
            # điểm nhìn trượt dần từ tâm khung về tâm đích
            cx, cy = W / 2 + ((x0 + x1) / 2 - W / 2) * a, H / 2 + ((y0 + y1) / 2 - H / 2) * a
            return Zoom(cx, cy, 1 + (s - 1) * a)
    return Zoom()


# ---------------------------------------------------------------- phụ đề
def _tokens(text: str) -> list[tuple[str, bool]]:
    out, hot = [], False
    for k, part in enumerate(text.split("*")):
        hot = k % 2 == 1
        out += [(w, hot) for w in part.split()]
    return out


def _wrap(tokens, f, width: float) -> list[list[tuple[str, bool]]]:
    lines, cur = [], []
    for tok in tokens:
        trial = " ".join(w for w, _ in cur + [tok])
        if cur and f.getlength(trial) > width:
            lines.append(cur)
            cur = []
        cur.append(tok)
    return lines + ([cur] if cur else [])


def caption(img: Image.Image, text: str, alpha: float) -> None:
    if alpha <= 0 or not text:
        return
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    size = 46
    f = font("Bold", size)
    lines = _wrap(_tokens(text), f, 1760)
    while len(lines) > 2:
        size -= 3
        f = font("Bold", size)
        lines = _wrap(_tokens(text), f, 1760)
    a = int(255 * alpha)
    d.rounded_rectangle((16, CAP_TOP, W - 16, H - 14), radius=18, fill=(8, 10, 14, int(232 * alpha)))
    lh = size * 1.32
    y = (CAP_TOP + H - 14) / 2 - lh * len(lines) / 2 + lh / 2
    for line in lines:
        widths = [f.getlength(w + " ") for w, _ in line]
        glued = sum(1 for k, (w, _) in enumerate(line) if k and w[0] in PUNCT)
        x = W / 2 - (sum(widths) - f.getlength(" ") * (1 + glued)) / 2
        for k, ((w, hot), wd) in enumerate(zip(line, widths)):
            if k and w[0] in PUNCT:                   # dấu câu dính vào chữ trước, không có dấu cách
                x -= f.getlength(" ")
            d.text((x, y), w, font=f, fill=(*(YELLOW if hot else INK), a), anchor="lm")
            x += wd
        y += lh
    img.alpha_composite(over)


# ---------------------------------------------------------------- khung nhấn trên sa bàn
def note(img: Image.Image, z: Zoom, target: str, text: str, alpha: float, t: float) -> None:
    if alpha <= 0:
        return
    if target.startswith("card:"):
        CARDS[target[5:]](img, alpha)
        return
    x0, y0, x1, y1 = target_rect(target)
    (ax, ay), (bx, by) = z.pt(x0, y0), z.pt(x1, y1)
    pad = 6 + 3 * math.sin(t * 5)                     # nhịp nhẹ để mắt bắt vào
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    a = int(255 * alpha)
    d.rounded_rectangle((ax - pad, ay - pad, bx + pad, by + pad), radius=12, outline=(*YELLOW, a), width=5)
    if text:
        f = font("ExtraBold", 30)
        tw = f.getlength(text) + 34
        lx = min(max((ax + bx) / 2 - tw / 2, 12), W - tw - 12)
        ly = ay - pad - 54 if ay - pad - 54 > VID_Y else by + pad + 10
        d.rounded_rectangle((lx, ly, lx + tw, ly + 46), radius=12, fill=(*YELLOW, a))
        d.text((lx + tw / 2, ly + 23), text, font=f, fill=(20, 20, 20, a), anchor="mm")
    img.alpha_composite(over)


def _panel_card(img: Image.Image, alpha: float, title: str, rows: list[tuple[tuple, str]], foot: str) -> None:
    """Thẻ thông tin đè lên dashboard bên phải."""
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    a = int(255 * alpha)
    x0, y0, x1, y1 = PANEL_X - 6, VID_Y + 30, W - 10, VID_Y + 700
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=(16, 20, 27, int(246 * alpha)),
                        outline=(*YELLOW, a), width=3)
    d.text((x0 + 28, y0 + 40), title, font=font("ExtraBold", 32), fill=(*YELLOW, a), anchor="lm")
    y = y0 + 100
    for col, text in rows:
        lines = _wrap([(w, False) for w in text.split()], font("SemiBold", 28), x1 - x0 - 100)
        d.ellipse((x0 + 30, y + 6, x0 + 52, y + 28), fill=(*col, a))
        for ln in lines:
            d.text((x0 + 70, y + 17), " ".join(w for w, _ in ln), font=font("SemiBold", 28), fill=(*INK, a),
                   anchor="lm")
            y += 40
        y += 22
    d.text((x0 + 28, y1 - 30), foot, font=font("Medium", 20), fill=(*DIM, a), anchor="lm")
    img.alpha_composite(over)


def card_roi(img: Image.Image, alpha: float) -> None:
    _panel_card(img, alpha, "Vùng đếm xe = ROI", [
        (BLUE, "Đoạn đường ngay trước vạch dừng của mỗi hướng"),
        (BLUE, "5 ngã tư × 4 hướng = 20 vùng"),
        (YELLOW, "Camera nhìn cả sa bàn; AI chỉ đếm xe có tâm nằm trong vùng"),
        (GREEN, "Số trên vùng (xe con quy đổi): 0 xanh dương, ≤ 1 cam, > 1 đỏ"),
    ], "Không phải vùng camera nhìn: camera thấy toàn bộ sa bàn")


def card_ket(img: Image.Image, alpha: float) -> None:
    _panel_card(img, alpha, "Bộ điều khiển thật · luật KẸT", [
        (GREEN, "Giây ~34: J1 Bắc–Nam xanh"),
        (RED, "Giây ~50: 15 s xanh, hàng đợi J1_N không vơi, không xe nào chạy › đánh dấu KẸT"),
        (GREEN, "Giây ~60: nhường xanh cho Đông–Tây đang có xe chờ"),
        (DIM, "Lớp an toàn thứ hai: hướng nào đỏ quá lâu cũng bị ép xanh (đỏ tối đa)"),
    ], "Vòng kín 16/11: graph-control thật + 5 ESP32 ảo")


def card_che(img: Image.Image, alpha: float) -> None:
    _panel_card(img, alpha, "Camera bị che: biết mình không thấy", [
        (RED, "Vision: ROI J2_E gần như không còn đường nét › độ tin cậy 0"),
        (AMBER, "Graph-Control: J2_E \"không quan sát được\" › giả định có 1 xe"),
        (GREEN, "Hướng Đông vẫn được xanh mỗi chu kỳ, không bị bỏ đói"),
        (DIM, "Bỏ vật che: vision báo \"thấy lại\", trở về đếm bình thường"),
    ], "Log vòng kín 15/11 (che_camera_stuck0_che_roi)")


CARDS = {"roi_tong": card_roi, "ket": card_ket, "che": card_che}


# ---------------------------------------------------------------- thẻ toàn màn hình
def backdrop(still: Image.Image, t: float, dark: float = 0.72) -> Image.Image:
    """Ảnh sa bàn mờ, tối, phóng chậm (nền cho các thẻ)."""
    s = 1.06 + 0.02 * t
    bg = still.resize((int(W * s), int(H * s)), Image.BILINEAR)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(9)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (*BG, int(255 * dark))))
    return bg


def card_mo_dau(still: Image.Image, t: float, reveal: list[float]) -> Image.Image:
    img = backdrop(still, t, 0.62)
    d = ImageDraw.Draw(img)
    a1 = int(255 * ease((t - reveal[1] + 0.2) / 0.6))
    a0 = int(255 * ease(t / 0.8))
    d.text((W / 2, 300), "Đèn đỏ chu kỳ cố định · hướng kia không có xe", font=font("ExtraBold", 64), fill=(*RED, a0), anchor="mm")
    d.text((W / 2, 470), "EdgeFlow AI", font=font("ExtraBold", 150), fill=(*INK, a1), anchor="mm")
    d.text((W / 2, 590), "Đèn giao thông thích ứng · AI chạy tại biên · sa bàn 5 ngã tư",
           font=font("SemiBold", 40), fill=(*SOFT, a1), anchor="mm")
    chip = "Đội 31µF · VEDC 2026"
    f = font("Bold", 34)
    tw = f.getlength(chip) + 60
    d.rounded_rectangle((W / 2 - tw / 2, 660, W / 2 + tw / 2, 724), radius=32, fill=(*GREEN, a1))
    d.text((W / 2, 692), chip, font=f, fill=(*INK, a1), anchor="mm")
    return img


SO_DO = [("Camera", "nhìn cả sa bàn", BLUE), ("Raspberry Pi 5", "YOLO đếm xe", BLUE),
         ("MQTT · WiFi", "số xe mỗi giây", DIM), ("EdgeFlow AI", "chọn pha", GREEN),
         ("5 × ESP32", "giữ luật an toàn", AMBER), ("Đèn R/Y/G", "J1 … J5", RED)]


def card_so_do(still: Image.Image, t: float, reveal: list[float]) -> Image.Image:
    img = backdrop(still, t, 0.8)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 150), "Hệ thống hoạt động thế nào", font=font("ExtraBold", 60), fill=INK, anchor="mm")
    bw, bh, gap = 250, 170, 52
    x = (W - (6 * bw + 5 * gap)) / 2
    y = 360
    times = [reveal[0], reveal[1], reveal[2], reveal[2] + 1.2, reveal[2] + 3.6, reveal[2] + 4.6]
    for k, (name, sub, col) in enumerate(SO_DO):
        a = ease((t - times[k]) / 0.5)
        if a <= 0:
            continue
        ai = int(255 * a)
        bx = x + k * (bw + gap)
        lift = 18 * (1 - a)
        d.rounded_rectangle((bx, y + lift, bx + bw, y + bh + lift), radius=20, fill=(28, 34, 44, ai),
                            outline=(*col, ai), width=4)
        d.text((bx + bw / 2, y + 62 + lift), name, font=font("ExtraBold", 31), fill=(*INK, ai), anchor="mm")
        d.text((bx + bw / 2, y + 112 + lift), sub, font=font("Medium", 26), fill=(*SOFT, ai), anchor="mm")
        if k:
            d.text((bx - gap / 2, y + bh / 2), "›", font=font("ExtraBold", 64), fill=(*INK, ai), anchor="mm")
    a = int(255 * ease((t - times[2]) / 0.6))
    d.text((W / 2, 640), "Pi chỉ gửi đi số xe, không gửi hình ảnh · thời gian an toàn do ESP32 tự giữ",
           font=font("SemiBold", 32), fill=(*YELLOW, a), anchor="mm")
    return img


AN_TOAN = [(YELLOW, "Vàng 3 s › đỏ toàn phần 2 s trước mỗi lần đổi pha"),
           (GREEN, "Xanh tối thiểu 5 s: lệnh đổi sớm hơn bị từ chối"),
           (GREEN, "Xanh tối đa 60 s: tự đổi pha dù vẫn được yêu cầu"),
           (AMBER, "Mất camera hoặc mất lệnh quá 5 s › dự phòng 15 s/pha"),
           (RED, "Phát hiện chân đèn chập › vàng nhấp nháy")]


def card_an_toan(still: Image.Image, t: float, reveal: list[float]) -> Image.Image:
    img = backdrop(still, t, 0.84)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 130), "Luật an toàn do ESP32 tự giữ (firmware)", font=font("ExtraBold", 58), fill=INK, anchor="mm")
    for k, (col, text) in enumerate(AN_TOAN):
        a = int(255 * ease((t - 0.4 - 0.55 * k) / 0.4))
        y = 250 + k * 110
        d.rounded_rectangle((360, y, W - 360, y + 88), radius=20, fill=(28, 34, 44, a))
        d.ellipse((392, y + 26, 428, y + 62), fill=(*col, a))
        d.text((462, y + 44), text, font=font("SemiBold", 38), fill=(*INK, a), anchor="lm")
    return img


def card_ket_thuc(still: Image.Image, t: float, reveal: list[float]) -> Image.Image:
    img = backdrop(still, t, 0.86)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 110), "EdgeFlow AI", font=font("ExtraBold", 96), fill=INK, anchor="mm")
    pts = [("Đếm xe bằng AI tại biên", BLUE), ("Chọn pha theo nhu cầu thật", GREEN), ("An toàn khi có sự cố", AMBER)]
    for k, (text, col) in enumerate(pts):
        a = int(255 * ease((t - 0.3 - 0.5 * k) / 0.4))
        bx = 170 + k * 540
        d.rounded_rectangle((bx, 210, bx + 500, 300), radius=22, fill=(*col, a))
        d.text((bx + 250, 255), text, font=font("ExtraBold", 34), fill=(*INK, a), anchor="mm")
    a = int(255 * ease((t - 2.0) / 0.6))
    d.text((170, 370), "Giới hạn của bản demo", font=font("Bold", 30), fill=(*YELLOW, a), anchor="lm")
    for k, line in enumerate(LIMITS):
        d.text((170, 420 + k * 46), line, font=font("Medium", 27), fill=(*SOFT, a), anchor="lm")
    a = int(255 * ease((t - 1.0) / 0.6))
    d.text((W / 2, 725), "Đội 31µF · VEDC 2026", font=font("Bold", 38),
           fill=(*GREEN, a), anchor="mm")
    d.text((W / 2, 782), f"Nhạc nền: tự tổng hợp bằng numpy (không bản quyền) · giọng đọc: giọng máy {TTS_NAME}",
           font=font("Medium", 22), fill=(*DIM, a), anchor="mm")
    return img


FULL_CARDS = {"mo_dau": card_mo_dau, "so_do": card_so_do, "an_toan": card_an_toan, "ket": card_ket_thuc}
