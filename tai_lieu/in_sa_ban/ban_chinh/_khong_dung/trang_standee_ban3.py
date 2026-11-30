"""STANDEE cuốn 80 × 180 cm (chung kết). Chữ lấy từ noi_dung_5nut.py, khối hình lấy từ trang_gioi_thieu_5nut.py.

Chạy riêng: python3 in_sa_ban/_nguon/trang_standee.py  (bình thường tao_5nut.py sinh cùng cả bộ)
Ra:         in_sa_ban/STANDEE_80x180.pdf + ảnh xem trước STANDEE_80x180_xem.jpg

Khổ in 800 × 1800 mm tỉ lệ 1:1. 150 mm dưới cùng bị cuốn vào hộp đế nên chỉ để nền, không đặt chữ.
Bản 2 (16/11, Hiển: bản 1 "quá ít thông tin"; "chữ nhỏ hơn xíu cũng được"): 6 mục gồm luồng, thuật toán,
kiến trúc, an toàn + 6 sự cố, đánh giá có SUMO, triển khai thực tế và giới hạn. Chữ nội dung 30–34 pt, chữ phụ
(nhãn kỹ thuật, dòng bằng chứng, ghi chú) ≥ 26 pt; tự kiểm bằng data-minpt.
"""
from __future__ import annotations

import sys
from pathlib import Path

import noi_dung_5nut as C
import trang_gioi_thieu_5nut as GT
from trang_gioi_thieu_5nut import e
from xuat_pdf import bad_fallback_fonts, fonts_embedded, html_to_pdf, layout_issues, page_size_mm, pdf_to_jpg

W_MM, H_MM = 800, 1800
BASE_ZONE_MM = 150   # phần cuốn vào hộp đế: chỉ nền
SAFE_MM = 40         # lề chữ hai bên / trên
MIN_PT = 26
OUT = Path(__file__).resolve().parents[1]
NAME = "STANDEE_80x180"
COND = "'Avenir Next Condensed', 'Avenir Next', sans-serif"

CSS = f"""
@page {{ size: {W_MM}mm {H_MM}mm; margin: 0 }}
.page {{ width: {W_MM}mm; height: {H_MM}mm }}
.hero {{ height: 228mm; padding: 42mm 50mm 0 }}
.kicker {{ font-size: 30pt; letter-spacing: 4pt; line-height: 1.2; max-width: 560mm }}
.title {{ font-size: 190pt; margin: 9mm 0 7mm; letter-spacing: -3pt }}
.lead {{ font-size: 42pt; line-height: 1.18; max-width: 590mm }}
.schools {{ font-size: 30pt; gap: 1mm 5mm; margin-top: 6mm; max-width: 600mm }}
.schools span + span::before {{ margin-right: 5mm }}
.hero .dash {{ bottom: 9mm; height: 3.5mm }}
.hl {{ right: 50mm; top: 42mm; width: 46mm; height: 118mm; border-radius: 11mm }}
.hl i {{ width: 30mm; height: 30mm }}
.body {{ padding: 14mm 50mm 0 }}
.sec {{ font-size: 28pt; letter-spacing: 3pt; gap: 5mm; margin: 0 0 6mm }}
.sec b {{ font-size: 50pt }}
.blk {{ margin-bottom: 12mm }}
.two {{ display: grid; gap: 10mm; align-items: start }}
/* 01 vì sao cần */
.whys {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6mm 8mm }}
.why {{ background: #fff; border: .5mm solid #D8D2C4; border-left: 3mm solid; border-radius: 3mm; padding: 4mm 6mm }}
.why h4 {{ font-size: 42pt; line-height: 1.04; margin-bottom: 1.5mm }}
.why p {{ font-size: 32pt; line-height: 1.12; color: #3D4550 }}
.why p.fix {{ font-weight: 700; margin-top: 2mm }}
/* 02 luồng */
.steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 7mm 8mm }}
.st {{ display: flex; gap: 4mm; align-items: flex-start }}
.st .disc {{ flex: none; width: 40mm; height: 40mm }}
.st .sn {{ font-size: 28pt; line-height: 1 }}
.st h4 {{ font-size: 42pt; line-height: 1.02 }}
.st p {{ font-size: 32pt; line-height: 1.12; color: #3D4550; margin-top: 1mm }}
.st code {{ display: inline-block; font-size: 28pt; background: #E7E2D7; color: #4A4741; border-radius: 2mm;
            padding: .6mm 2.4mm; margin-top: 1.8mm; letter-spacing: -1pt }}
/* 02 thuật toán */
.algo {{ grid-template-columns: 330mm 1fr }}
.fm {{ background: #fff; border: .5mm solid #D8D2C4; border-radius: 3mm; padding: 2mm 6mm }}
.fm div {{ padding: 2.6mm 0 }}
.fm div + div {{ border-top: .4mm dashed #D8D2C4 }}
.fm b {{ display: block; font-family: 'STIX Two Math', 'Times New Roman', serif; font-weight: 400; font-size: 34pt;
         color: {GT.VIOLET}; line-height: 1.15; margin-top: 1.5mm }}
.fm span {{ display: block; font-size: 33pt; line-height: 1.12; color: {GT.INK}; font-weight: 600 }}
/* 03 sa bàn + kiến trúc */
.arch {{ grid-template-columns: 350mm 1fr; align-items: center }}
.legend {{ gap: 6mm; font-size: 33pt; margin-top: 4mm; font-weight: 600 }}
.legend span {{ gap: 3mm }}
.ring {{ width: 10mm; height: 10mm; border-width: 2.2mm }}
.tiers {{ display: grid; gap: 2.4mm }}
.tier {{ display: grid; grid-template-columns: 26mm 1fr; gap: 4mm; align-items: center; background: #fff;
         border: .5mm solid #D8D2C4; border-radius: 3mm; padding: 3.4mm 4mm }}
.tier .disc {{ width: 26mm; height: 26mm }}
.tier b {{ display: block; font-family: {COND}; font-size: 40pt; line-height: 1.05 }}
.tier span {{ display: block; font-size: 33pt; line-height: 1.1; color: #3D4550 }}
.wire {{ font-size: 28pt; color: #5B6470; font-weight: 600; text-align: center; line-height: 1 }}
/* 04 an toàn + sự cố */
.sub {{ font-size: 34pt; font-weight: 600; color: #4A4741; margin: -2mm 0 5mm }}
.safety {{ padding: 5mm 8mm; gap: 6mm; align-items: start; grid-template-columns: repeat(4, 1fr) }}
.sf b {{ font-size: 80pt }}
.sf span {{ font-size: 33pt; line-height: 1.1; display: block; margin-top: 1.5mm }}
.faults {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm; margin-top: 6mm }}
.fc {{ gap: 3mm; padding: 4.5mm 5mm 4.5mm 3mm; align-items: flex-start }}
.fc .ic {{ flex: none }}
.fc h4 {{ font-size: 40pt; line-height: 1.04; margin-bottom: 1.4mm }}
.fc p {{ font-size: 31pt; line-height: 1.1 }}
.fc small {{ font-size: 30pt; line-height: 1.1; margin-top: 1.6mm }}
/* 05 đánh giá */
.evrow {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 7mm }}
.ev {{ padding-left: 4.5mm; border-left-width: 2.4mm }}
.ev b {{ font-size: 88pt }}
.ev span {{ font-size: 33pt; line-height: 1.1; margin-top: 2mm }}
.sumo {{ display: grid; grid-template-columns: auto repeat(3, 1fr); gap: 5mm; align-items: center; margin-top: 7mm;
         background: #fff; border: .5mm solid #D8D2C4; border-radius: 3mm; padding: 4mm 6mm }}
.sumo .h {{ font-family: {COND}; font-weight: 700; font-size: 38pt; line-height: 1.05 }}
.sumo .c {{ font-size: 33pt; line-height: 1.1; color: #3D4550 }}
.sumo .c b {{ display: block; font-family: {COND}; font-size: 60pt; color: {GT.GREEN}; line-height: 1 }}
.snote {{ font-size: 30pt; line-height: 1.12; color: #5B6470; margin-top: 3mm }}
/* 06 triển khai + giới hạn */
.real {{ grid-template-columns: 1fr 1fr; gap: 12mm }}
.real ul {{ list-style: none; margin: 0; padding: 0 }}
.real li {{ font-size: 31pt; line-height: 1.12; margin-bottom: 3mm; padding-left: 7mm; position: relative }}
.real li::before {{ content: ''; position: absolute; left: 0; top: 4.4mm; width: 3.4mm; height: 3.4mm; border-radius: 50% }}
.real .ok li::before {{ background: {GT.GREEN} }}
.real .lim li::before {{ background: {GT.AMBER} }}
.real li b {{ font-family: {COND}; font-size: 36pt }}
.real h5 {{ font-family: {COND}; font-size: 42pt; margin: 0 0 3mm }}
.team {{ position: absolute; left: 50mm; right: 50mm; bottom: {BASE_ZONE_MM + 14}mm; display: flex;
         justify-content: space-between; align-items: baseline; font-size: 34pt; font-weight: 700; color: {GT.INK};
         border-top: .8mm solid #CFC8B8; padding-top: 4mm }}
.team small {{ font-size: 30pt; font-weight: 600; color: #5B6470 }}
.base {{ position: absolute; left: 0; right: 0; bottom: 0; height: {BASE_ZONE_MM}mm; background: {GT.ROAD} }}
.base .dash {{ top: 30mm; height: 4mm }}
"""


def why() -> str:
    cards = "".join(f'<div class="why" style="border-color:{c}"><h4>{e(t)}</h4><p>{e(pb)}</p>'
                    f'<p class="fix" style="color:{c}">→ {e(fx)}</p></div>' for c, t, pb, fx in C.WHY)
    return f'<div class="whys">{cards}</div>'


def steps() -> str:
    out = []
    for k, ((ic, title, *_), desc, col) in enumerate(zip(C.PIPELINE, C.STEPS_DAN, GT.STEP_COLORS), 1):
        out.append(f'<div class="st"><div class="disc" style="background:{col}">{GT.icon(ic, "#fff", 25, col)}</div>'
                   f'<div><div class="sn" style="color:{col}">{k:02d}</div><h4>{e(title)}</h4>'
                   f'<p>{e(desc)}</p></div></div>')
    return f'<div class="steps">{"".join(out)}</div>'


def algo() -> str:
    fm = "".join(f"<div><span>{e(t)}</span><b>{f}</b></div>" for t, f in C.RULES_DAN)
    return f'<div class="two algo"><div class="fm">{fm}</div><div>{GT.pressure_figure()}</div></div>'


def arch() -> str:
    tiers = []
    for k, (ic, col, a, b) in enumerate(C.TIERS_DAN):
        tiers.append(f'<div class="tier"><div class="disc" style="background:{col}">{GT.icon(ic, "#fff", 17, col)}</div>'
                     f'<div><b>{e(a)}</b><span>{e(b)}</span></div></div>')
    return (f'<div class="two arch"><div>{GT.map_figure()}{GT.map_legend()}</div>'
            f'<div class="tiers">{"".join(tiers)}</div></div>')


def safety() -> str:
    cells = "".join(f'<div class="sf"><b style="color:{c}">{e(v)}</b><span>{e(t)}</span></div>'
                    for v, t, c in C.SAFETY_DAN)
    cards = "".join(f'<div class="fc">{GT.mini_light(st, 25)}<div><h4>{e(t)}</h4><p>{e(d)}</p>'
                    f'<small>✓ {e(ev)}</small></div></div>' for st, t, d, ev in C.FAULTS_DAN)
    return (f'<p class="sub">Luật an toàn nằm ngay trong cột đèn, máy chủ ra lệnh sai cũng không vượt được</p>'
            f'<div class="safety">{cells}</div><div class="faults">{cards}</div>')


def evaluation() -> str:
    ev = "".join(f'<div class="ev"><b>{e(v)}</b><span>{e(t)}</span></div>' for v, t in C.EVIDENCE_DAN)
    sumo = "".join(f'<div class="c"><b>−{e(p)}</b>{e(n)}</div>' for n, p in C.SUMO_RANGES)
    return (f'<div class="evrow">{ev}</div><div class="sumo"><div class="h">Thời gian chờ<br>so với đèn cố định</div>'
            f'{sumo}</div><p class="snote">{e(C.SUMO_NOTE_NGAN)}</p>')


def real() -> str:
    ok = "".join(f"<li><b>{e(a)}:</b> {e(b)}</li>" for a, b in C.REAL_DAN)
    lim = "".join(f"<li>{e(t)}</li>" for t in C.LIMITS_DAN)
    return (f'<div class="two real"><div class="ok"><h5>Đưa ra đường thật</h5><ul>{ok}</ul></div>'
            f'<div class="lim"><h5>Nói thật về giới hạn</h5><ul>{lim}</ul></div></div>')


def html() -> str:
    body = (f'<div class="body">'
            f'<div class="blk"><div class="sec">01 <b>Vì sao cần EdgeFlow?</b></div>{why()}</div>'
            f'<div class="blk"><div class="sec">02 <b>Hệ thống làm gì</b></div>{steps()}</div>'
            f'<div class="blk"><div class="sec">03 <b>Cách chia đèn xanh</b></div>{algo()}</div>'
            f'<div class="blk"><div class="sec">04 <b>Sa bàn 5 ngã tư và các thiết bị</b></div>{arch()}</div>'
            f'<div class="blk"><div class="sec">05 <b>Khi có sự cố</b></div>{safety()}</div>'
            f'<div class="blk"><div class="sec">06 <b>Kết quả đã kiểm</b></div>{evaluation()}</div>'
            f'<div class="sec">07 <b>Ngoài thực tế</b></div>{real()}'
            f'</div>')
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Standee EdgeFlow AI</title>'
            f'<style>{GT.BASE_CSS}{CSS}</style></head><body>'
            f'<section class="page" data-safe="{SAFE_MM}" data-floor="{BASE_ZONE_MM + 10}" data-minpt="{MIN_PT}">'
            f'<header class="hero">{GT.hero_light()}<div class="kicker">{e(C.KICKER)}</div>'
            f'<h1 class="title">{e(C.TITLE)}</h1><p class="lead">{e(C.VALUE)}</p>'
            f'<div class="schools">{GT.schools_line()}<span>{e(C.TEAM)} · Chung kết</span></div><div class="dash"></div></header>'
            f'{body}'
            f'<div class="base"><div class="dash"></div></div></section></body></html>')


def main() -> int:
    src = Path(__file__).resolve().parent / "html" / f"{NAME}.html"
    src.parent.mkdir(exist_ok=True)
    text = html()
    src.write_text(text, encoding="utf-8")
    pdf = OUT / f"{NAME}.pdf"
    html_to_pdf(src, pdf)
    sizes = page_size_mm(pdf)
    issues = layout_issues(text) + [f"font dự phòng lạ: {f}" for f in bad_fallback_fonts(pdf)]
    ok = (len(sizes) == 1 and fonts_embedded(pdf) and not issues
          and abs(sizes[0][0] - W_MM) <= 0.5 and abs(sizes[0][1] - H_MM) <= 0.5)
    for i in issues:
        print(f"LỖI  {i}")
    print(f"{'ĐẠT' if ok else 'LỖI'}  {pdf.name}: {len(sizes)} trang, {sizes[0][0]:.1f} × {sizes[0][1]:.1f} mm")
    pdf_to_jpg(pdf, OUT / f"{NAME}_xem.jpg", 20)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
