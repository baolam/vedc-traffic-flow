"""NHAN_DECAL_A4: cờ nhãn cáp (mã như PHIEU_DAT_IN trang 3) và nhãn thiết bị, in decal nhựa trắng, tự cắt theo viền xám."""
from __future__ import annotations

from html import escape

CAP, NGUON, NUT, PI, AN_TOAN, INK = "#AE3EC9", "#D9480F", "#2B8A3E", "#1C7ED6", "#C92A2A", "#1E2329"

# (mã, mô tả, màu); mỗi cáp dán 2 đầu
CABLES = [
    ("W1", "CAT5e · ESP32 J1 ↔ cụm đèn J1", CAP),
    ("W2", "CAT5e · ESP32 J2 ↔ cụm đèn J2", CAP),
    ("W3", "CAT5e · ESP32 J3 ↔ cụm đèn J3", CAP),
    ("W4", "CAT5e · ESP32 J4 ↔ cụm đèn J4", CAP),
    ("U1", "USB 2 m · hub → ESP32 J1", NGUON),
    ("U2", "USB 2 m · hub → ESP32 J2", NGUON),
    ("U3", "USB 1 m · hub → ESP32 J3", NGUON),
    ("U4", "USB 1 m · hub → ESP32 J4", NGUON),
    ("U5", "USB · hub → Pi 5 (log, nạp)", NGUON),
    ("P1", "USB-C · bộ nguồn → Pi 5", NGUON),
    ("P2", "DC · adapter → hub USB", NGUON),
]

# (chữ lớn, chữ nhỏ, màu, rộng mm, cao mm, số lượng)
DEVICES = (
    [(f"ESP32 · NÚT {n}", "DevKitC-32U · đế 38P", NUT, 44, 13, 2) for n in ("J1", "J2", "J3", "J4")]
    + [("Raspberry Pi 5", "AI biên · đọc video", PI, 44, 13, 2),
       ("HUB USB", "nguồn + log 4 ESP32", PI, 36, 11, 1)]
)
POLE_TAGS = ["J1", "J1", "J2", "J2", "J3", "J3", "J4", "J4"]
POLARITY: list[str] = []
TRAY_TAGS: list[tuple[str, str]] = []   # bỏ đế trụ MDF (05/11)

CSS = """
@page { size: A4; margin: 0 }
html, body { margin: 0 }
body { font-family: 'Avenir Next', Arial, sans-serif; color: #1E2329 }
.page { width: 210mm; height: 297mm; padding: 11mm 12mm; box-sizing: border-box }
h1 { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 15pt; margin: 0 0 1mm }
.note { font-size: 8pt; color: #5B6470; margin-bottom: 3mm }
h2 { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 10pt; margin: 3.5mm 0 1.6mm;
     text-transform: uppercase; letter-spacing: .6pt; color: #5B6470 }
.wrap { display: flex; flex-wrap: wrap; gap: 2.4mm }
.cut { outline: .25mm dashed #B8BEC6; outline-offset: 0 }
.flag { width: 60mm; height: 13mm; display: flex }
.flag .half { width: 30mm; height: 13mm; display: flex; align-items: center; gap: 1.6mm; padding: 0 1.8mm;
              box-sizing: border-box }
.flag .half + .half { border-left: .25mm dashed #5B6470 }
.code { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 15pt; color: #fff;
        border-radius: 1mm; padding: 0 1.3mm; line-height: 1.25 }
.desc { font-size: 5.4pt; line-height: 1.2; color: #1E2329 }
.dev { display: flex; flex-direction: column; justify-content: center; padding: 0 2.2mm; box-sizing: border-box;
       border-left: 2.2mm solid }
.dev b { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 10.5pt; line-height: 1.1 }
.dev span { font-size: 6.4pt; color: #5B6470 }
.pole { width: 17mm; height: 17mm; display: flex; align-items: center; justify-content: center; background: #1E2329;
        color: #fff; font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 17pt }
.pol { width: 15mm; height: 7mm; display: flex; align-items: center; justify-content: center;
       font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 9pt; color: #fff }
.tray { width: 44mm; height: 12mm; display: flex; align-items: center; justify-content: space-between;
        padding: 0 2mm; box-sizing: border-box; background: #3E4044; color: #fff }
.tray b { font-family: 'Avenir Next Condensed', sans-serif; font-size: 12pt }
.tray span { font-size: 8pt }
"""


def _flag(code: str, desc: str, color: str) -> str:
    half = (f'<div class="half"><span class="code" style="background:{color}">{code}</span>'
            f'<span class="desc">{escape(desc)}</span></div>')
    return f'<div class="flag cut">{half}{half}</div>'


def html() -> str:
    flags = "".join(_flag(c, d, col) for c, d, col in CABLES for _ in range(2))
    devs = "".join(f'<div class="dev cut" style="width:{w}mm;height:{h}mm;border-color:{col}"><b>{escape(big)}</b>'
                   f'<span>{escape(small)}</span></div>'
                   for big, small, col, w, h, k in DEVICES for _ in range(k))
    poles = "".join(f'<div class="pole cut">{t}</div>' for t in POLE_TAGS)
    pols = "".join(f'<div class="pol cut" style="background:{NGUON if p.startswith("+") else INK}">{p}</div>'
                   for p in POLARITY)
    trays = "".join(f'<div class="tray cut"><b>{a}</b><span>{escape(b)}</span></div>' for a, b in TRAY_TAGS)
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Nhãn decal</title>
<style>{CSS}</style></head><body><section class="page">
<h1>Nhãn decal · sa bàn EdgeFlow AI</h1>
<div class="note">In decal nhựa trắng, đúng tỉ lệ 100 %. Cắt theo viền xám nét đứt. Mã cáp khớp hướng dẫn lắp đặt (PHIEU_DAT_IN trang 3).</div>
<h2>Cờ nhãn cáp · gấp đôi theo nét đứt giữa, kẹp dây vào nếp gấp · mỗi cáp dán 2 đầu</h2>
<div class="wrap">{flags}</div>
<h2>Nhãn thiết bị</h2>
<div class="wrap">{devs}</div>
<h2>Nhãn trụ (mặt trụ 20 mm)</h2>
<div class="wrap">{poles}{pols}</div>
<div class="wrap" style="margin-top:2.4mm">{trays}</div>
</section></body></html>"""
