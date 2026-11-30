"""Đồ họa phủ (PNG trong suốt 1080x1920): phụ đề, chip tiêu đề, nhãn, thẻ tiêu đề, sơ đồ luồng."""
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONT_DIR = Path(__file__).resolve().parent / "fonts"

COLORS = {
    "green": (34, 197, 94),
    "red": (239, 68, 68),
    "yellow": (250, 204, 21),
    "blue": (56, 189, 248),
    "hl": (255, 214, 10),
    "white": (255, 255, 255),
    "ink": (10, 14, 20),
}


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"BeVietnamPro-{weight}.ttf"), size)


def blank() -> Image.Image:
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _tokens(text: str) -> list[tuple[str, bool]]:
    """'a *b c* d' -> [('a',F),('b',T),('c',T),('d',F)]"""
    out: list[tuple[str, bool]] = []
    for i, part in enumerate(re.split(r"\*", text)):
        for w in part.split():
            if out and all(c in ",.:;!?…)" for c in w):
                prev, hl = out[-1]
                out[-1] = (prev + w, hl)  # dấu câu dính vào chữ trước
            else:
                out.append((w, i % 2 == 1))
    return out


def subtitle(text: str, path: Path, y_center: int = 1500, size: int = 60) -> None:
    img = blank()
    d = ImageDraw.Draw(img)
    f = font("ExtraBold", size)
    space = d.textlength(" ", font=f)
    maxw = 940
    lines: list[list[tuple[str, bool]]] = [[]]
    width = 0.0
    for w, hl in _tokens(text):
        lw = d.textlength(w, font=f)
        if lines[-1] and width + space + lw > maxw:
            lines.append([])
            width = 0.0
        width += (space if lines[-1] else 0) + lw
        lines[-1].append((w, hl))
    lh = int(size * 1.32)
    y = y_center - lh * len(lines) // 2
    for ln in lines:
        total = sum(d.textlength(w, font=f) for w, _ in ln) + space * (len(ln) - 1)
        x = (W - total) / 2
        for w, hl in ln:
            col = COLORS["hl"] if hl else COLORS["white"]
            d.text((x, y), w, font=f, fill=col + (255,), stroke_width=8, stroke_fill=(0, 0, 0, 235))
            x += d.textlength(w, font=f) + space
        y += lh
    img.save(path)


def bottom_shade(path: Path) -> None:
    """Dải tối mờ dần phía dưới và trên cùng để chữ dễ đọc."""
    img = blank()
    px = img.load()
    for y in range(H):
        a = 0
        if y > 1150:
            a = int(170 * ((y - 1150) / (H - 1150)) ** 1.3)
        elif y < 330:
            a = int(120 * (1 - y / 330) ** 1.5)
        if a:
            for x in range(W):
                px[x, y] = (0, 0, 0, a)
    img.save(path)


def _pill(d: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, f: ImageFont.FreeTypeFont,
          bg: tuple, fg: tuple, pad: tuple[int, int] = (28, 14), dot: tuple | None = None) -> tuple[int, int]:
    x, y = xy
    tw = d.textlength(text, font=f)
    asc, desc = f.getmetrics()
    th = asc + desc
    extra = 34 if dot else 0
    w = int(tw + 2 * pad[0] + extra)
    h = int(th + 2 * pad[1])
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    if dot:
        cy = y + h // 2
        d.ellipse([x + pad[0] - 4, cy - 9, x + pad[0] + 14, cy + 9], fill=dot)
    d.text((x + pad[0] + extra, y + pad[1] - 2), text, font=f, fill=fg)
    return w, h


def chip(text: str, color: str, path: Path) -> None:
    img = blank()
    d = ImageDraw.Draw(img)
    c = COLORS[color]
    fg = COLORS["ink"] if color in ("yellow", "green", "blue") else COLORS["white"]
    _pill(d, (60, 150), text.upper(), font("Black", 40), c + (255,), fg + (255,))
    # nhãn thương hiệu góc phải
    f = font("Bold", 30)
    t = "EdgeFlow AI · 31µF"
    tw = d.textlength(t, font=f)
    _pill(d, (int(W - 60 - tw - 56), 158), t, f, (0, 0, 0, 140), (255, 255, 255, 230), pad=(28, 10))
    img.save(path)


def label(text: str, x: int, y: int, path: Path, color: str = "yellow") -> None:
    img = blank()
    d = ImageDraw.Draw(img)
    _pill(d, (x, y), text, font("Bold", 36), (0, 0, 0, 175), (255, 255, 255, 255), pad=(22, 10),
          dot=COLORS[color] + (255,))
    img.save(path)


def wide_caption(text: str, path: Path, y: int = 560) -> None:
    """Nhãn nhỏ phía trên khung video 16:9."""
    img = blank()
    d = ImageDraw.Draw(img)
    f = font("SemiBold", 30)
    tw = d.textlength(text, font=f)
    _pill(d, (int((W - tw - 44) / 2), y), text, f, (255, 255, 255, 40), (255, 255, 255, 235), pad=(22, 8))
    img.save(path)


def title_card(big: str, small: str, path: Path, y: int = 820) -> None:
    img = blank()
    glow = blank()
    gd = ImageDraw.Draw(glow)
    fb = font("Black", 150)
    fs = font("SemiBold", 40)
    bw = gd.textlength(big, font=fb)
    gd.text(((W - bw) / 2, y), big, font=fb, fill=COLORS["green"] + (200,))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    d.text(((W - bw) / 2, y), big, font=fb, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 160))
    sw = d.textlength(small, font=fs)
    d.rounded_rectangle([(W - sw) / 2 - 26, y + 205, (W + sw) / 2 + 26, y + 275], radius=35,
                        fill=COLORS["green"] + (255,))
    d.text(((W - sw) / 2, y + 214), small, font=fs, fill=COLORS["ink"] + (255,))
    img.save(path)


def flow_step(steps: list[str], upto: int, path: Path, y: int = 380) -> None:
    """Sơ đồ luồng ngang; hiện `upto` ô đầu."""
    img = blank()
    d = ImageDraw.Draw(img)
    f = font("ExtraBold", 31)
    bw, bh, gap = 214, 84, 40
    x0 = (W - (len(steps) * bw + (len(steps) - 1) * gap)) // 2
    for i, s in enumerate(steps[:upto]):
        x = x0 + i * (bw + gap)
        col = COLORS["green"] if i == upto - 1 else (255, 255, 255)
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=22, fill=(0, 0, 0, 190), outline=col + (255,), width=4)
        tw = d.textlength(s, font=f)
        d.text((x + (bw - tw) / 2, y + 22), s, font=f, fill=col + (255,))
        if i > 0:
            ax = x - gap + 6
            d.polygon([(ax, y + bh / 2 - 12), (ax + gap - 14, y + bh / 2), (ax, y + bh / 2 + 12)],
                      fill=(255, 255, 255, 230))
    img.save(path)
