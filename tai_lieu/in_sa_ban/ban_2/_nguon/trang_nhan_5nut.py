"""NHAN_DECAL_A4 bản 5 nút: cờ nhãn cáp (mã như PHIEU_DAT_IN trang 2) và nhãn thiết bị. Không còn nhãn trụ (08/11), không hub; 2 adapter A/B (10/11)."""
from __future__ import annotations

from html import escape

import trang_nhan as N


CABLES = (
    [(f"W{k}", f"CAT5e · ESP32 J{k} ↔ 4 module đèn J{k}", N.CAP) for k in range(1, 6)]
    + [(f"V{k}", f"5V + GND · nguồn {'A' if k > 3 else 'B'} → ESP32 J{k}", N.NGUON) for k in range(1, 6)]
    + [("PA", "DC · adapter A → cút nối (J4 J5)", N.NGUON),
       ("PB", "DC · adapter B → cút nối (J1 J2 J3)", N.NGUON),
       ("P1", "USB-C · bộ nguồn → Pi 5", N.NGUON)]
)

# (chữ lớn, chữ nhỏ, màu, rộng mm, cao mm, số lượng)
DEVICES = (
    [(f"ESP32 · NÚT J{k}", "DevKitC-32U · đế 38P", N.NUT, 44, 13, 2) for k in range(1, 6)]
    + [("Raspberry Pi 5", "AI biên · đọc video", N.PI, 44, 13, 2),
       ("NGUỒN A", "adapter 5 V · cấp J4 J5", N.NGUON, 44, 13, 2),
       ("NGUỒN B", "adapter 5 V · cấp J1 J2 J3", N.NGUON, 44, 13, 2)]
)
STOP_TAGS = [f"J{k}" for k in range(1, 6)]


def html() -> str:
    flags = "".join(N._flag(c, d, col) for c, d, col in CABLES for _ in range(2))
    devs = "".join(f'<div class="dev cut" style="width:{w}mm;height:{h}mm;border-color:{col}"><b>{escape(big)}</b>'
                   f'<span>{escape(small)}</span></div>'
                   for big, small, col, w, h, k in DEVICES for _ in range(k))
    stops = "".join(f'<div class="tray cut" style="background:{N.AN_TOAN}"><b>DỪNG KHẨN</b><span>nút {t}</span></div>'
                    for t in STOP_TAGS)
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Nhãn decal 5 nút</title>
<style>{N.CSS}</style></head><body><section class="page">
<h1>Nhãn decal · sa bàn EdgeFlow AI · 5 nút</h1>
<div class="note">In decal nhựa trắng, đúng tỉ lệ 100 %. Cắt theo viền xám nét đứt. Mã cáp khớp PHIEU_DAT_IN trang 2.</div>
<h2>Cờ nhãn cáp · gấp đôi theo nét đứt giữa, kẹp dây vào nếp gấp · mỗi cáp dán 2 đầu</h2>
<div class="wrap">{flags}</div>
<h2>Nhãn thiết bị</h2>
<div class="wrap">{devs}</div>
<h2>Nhãn nút dừng khẩn (dán cạnh nút)</h2>
<div class="wrap">{stops}</div>
</section></body></html>"""
