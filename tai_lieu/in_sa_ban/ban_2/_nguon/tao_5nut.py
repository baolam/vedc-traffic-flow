"""Sinh trọn bộ in chung kết (bạt 5 nút) vào VEDC/in_sa_ban/ rồi tự kiểm.

Chạy:  python3 in_sa_ban/_nguon/tao_5nut.py
Ra:    SA_BAN_BAT_1800x1200_5nut.pdf (+ ảnh xem trước 40 dpi), STANDEE_80x180.pdf (+ ảnh xem trước),
       TO_ROI_A4.pdf (2 mặt). HTML trung gian vào _nguon/html/.
Kiểm:  hình học bạt (V5.checks), khổ trang, số trang, font nhúng, và bố cục standee/tờ rơi đo trong Chrome
       (chữ đè nhau, tràn khung, sát mép lề an toàn, xuống vùng hộp đế, standee chữ ≥ 30 pt), và PDF không
       mượn Helvetica/Times để vá chữ có dấu. Lỗi → exit 1.
"""
from __future__ import annotations

import sys
from pathlib import Path

import hinh_hoc as G
import trang_gioi_thieu_5nut as GT
import trang_standee as ST
import ve_tam_5nut as V5
from xuat_pdf import bad_fallback_fonts, fonts_embedded, html_to_pdf, layout_issues, page_size_mm, pdf_to_jpg

OUT = Path(__file__).resolve().parents[1]
HTML_DIR = Path(__file__).resolve().parent / "html"
SHEET = "SA_BAN_BAT_1800x1200_5nut"
SIZE_TOL = 0.5


def _sheet_html() -> str:
    w, h = V5.SHEET_W + 2 * G.BLEED, V5.SHEET_H + 2 * G.BLEED
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Sa bàn bạt 5 nút</title>'
            f"<style>@page{{size:{w:.0f}mm {h:.0f}mm;margin:0}}html,body{{margin:0}}svg{{display:block}}"
            f"</style></head><body>{V5.sheet_svg()}</body></html>")


def jobs() -> list[tuple[str, str, tuple[float, float], int, bool, int]]:
    """(tên file, HTML, khổ mm, số trang, có đo bố cục, dpi ảnh xem trước; 0 = không xuất ảnh)."""
    return [(SHEET, _sheet_html(), (V5.SHEET_W + 2 * G.BLEED, V5.SHEET_H + 2 * G.BLEED), 1, False, 40),
            (ST.NAME, ST.html(), (ST.W_MM, ST.H_MM), 1, True, 20),
            ("TO_ROI_A4", GT.html_to_roi_a4(), (210, 297), 2, True, 0)]


def main() -> int:
    HTML_DIR.mkdir(exist_ok=True)
    ok = True
    for item, good, val in V5.checks():
        ok &= good
        print(f"{'ĐẠT' if good else 'LỖI'}  {item}: {val}")
    for name, text, (pw, ph), pages, check_layout, dpi in jobs():
        src = HTML_DIR / f"{name}.html"
        src.write_text(text, encoding="utf-8")
        pdf = OUT / f"{name}.pdf"
        html_to_pdf(src, pdf)
        sizes = page_size_mm(pdf)
        good = (len(sizes) == pages and fonts_embedded(pdf)
                and all(abs(a - pw) <= SIZE_TOL and abs(b - ph) <= SIZE_TOL for a, b in sizes))
        ok &= good
        bad = bad_fallback_fonts(pdf)
        ok &= not bad
        print(f"{'LỖI' if bad else 'ĐẠT'}  {pdf.name}: font dự phòng lạ (chữ có dấu bị vá) = {bad or 'không'}")
        print(f"{'ĐẠT' if good else 'LỖI'}  {pdf.name}: {len(sizes)} trang (cần {pages}), "
              f"{sizes[0][0]:.1f} × {sizes[0][1]:.1f} mm (cần {pw:.0f} × {ph:.0f}), font nhúng")
        if check_layout:
            issues = layout_issues(text)
            ok &= not issues
            for i in issues:
                print(f"LỖI  {pdf.name}: {i}")
            print(f"{'LỖI' if issues else 'ĐẠT'}  {pdf.name}: bố cục ({len(issues)} lỗi)")
        if dpi:
            suffix = "_40dpi" if name == SHEET else "_xem"
            pdf_to_jpg(pdf, OUT / f"{name}{suffix}.jpg", dpi)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
