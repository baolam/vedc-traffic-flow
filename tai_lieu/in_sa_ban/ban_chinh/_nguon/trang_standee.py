"""STANDEE cuốn 80 × 180 cm (chung kết), bản 4: trình bày kiểu poster khoa học.

Chạy riêng: python3 in_sa_ban/_nguon/trang_standee.py  (bình thường tao_5nut.py sinh cùng cả bộ)
Ra:         in_sa_ban/STANDEE_80x180.pdf + ảnh xem trước STANDEE_80x180_xem.jpg

Khổ in 800 × 1800 mm tỉ lệ 1:1. 150 mm dưới cùng bị cuốn vào hộp đế nên chỉ để nền, không đặt chữ.
Bản 4 (16/11, Hiển: bản 3 "chưa ưng tí nào", "trình bày hơi giống paper cũng được"): tiêu đề + tóm tắt,
Hình 1 là render 3D sa bàn (anh/hinh1_sa_ban_3d.jpg, Blender dung_canh_5nut.py --views hero --percent 200),
mục 1–5 đánh số, Hình/Bảng có chú thích, tài liệu tham khảo. Chữ serif STIX Two Text (đủ dấu tiếng Việt),
công thức STIX Two Math. Chữ nhỏ nhất 26 pt (chú thích, tham khảo), chữ nội dung 30–34 pt.
Bản 3 lưu ở in_sa_ban/_khong_dung/ (trang_standee_ban3.py, STANDEE_80x180_ban3.pdf).
"""
from __future__ import annotations

import re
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
ANH = Path(__file__).resolve().parent / "anh"
NAME = "STANDEE_80x180"

SERIF = "'STIX Two Text', 'STIX Two Math', serif"   # Math vá mũi tên, ≤ ≥ ≈ ① ✓
MATH = "'STIX Two Math', 'STIX Two Text', serif"
SANS = "'Avenir Next', sans-serif"
COND = "'Avenir Next Condensed', 'Avenir Next', sans-serif"
INK, MUTED, RULE, TINT = "#15181C", "#4F5761", "#C9CED4", "#F3F5F7"
ACCENT = "#0F6B3F"        # xanh đèn giao thông, dùng cho số mục và EdgeFlow trong biểu đồ
MP_GREY = "#A3ABB4"       # Max-Pressure trong biểu đồ

# Vị trí số chú thích trên Hình 1, % theo khung ảnh đã cắt (đo trên anh/hinh1_sa_ban_3d.jpg).
DASH_IMGS = ("hinh5_dashboard.png",)
FIG1_MARKS = [("1", 64.5, 46.9), ("2", 55.0, 68.3), ("3", 19.6, 28.9), ("4", 49.5, 93.0)]

CSS = f"""
* {{ box-sizing: border-box }}
html, body {{ margin: 0 }}
body {{ font-family: {SERIF}; color: {INK}; background: #fff; -webkit-print-color-adjust: exact;
        print-color-adjust: exact; font-variant-numeric: lining-nums }}
@page {{ size: {W_MM}mm {H_MM}mm; margin: 0 }}
p, h1, h2, h3, figure, ul, ol {{ margin: 0; padding: 0 }}
b, strong {{ font-weight: 700 }}
.ic {{ display: block }}
.page {{ position: relative; width: {W_MM}mm; height: {H_MM}mm; overflow: hidden; background: #fff;
         padding: 42mm 45mm 0 }}

/* ---------- tiêu đề kiểu bài báo ---------- */
.mast {{ display: grid; grid-template-columns: 1fr auto; align-items: end; gap: 10mm }}
.venue {{ font-family: {COND}; font-weight: 600; font-size: 30pt; letter-spacing: 3pt; text-transform: uppercase;
          color: {ACCENT}; line-height: 1.1 }}
.title {{ font-weight: 700; font-size: 152pt; line-height: .92; letter-spacing: -3pt; margin-top: 6mm }}
.ptitle {{ font-size: 52pt; line-height: 1.12; font-weight: 400; margin-top: 7mm; max-width: 640mm }}
.authors {{ font-size: 32pt; line-height: 1.3; margin-top: 8mm; color: {INK} }}
.authors i {{ color: {MUTED} }}
.lamp {{ width: 50mm; height: 128mm; border-radius: 12mm; background: #17191C; display: flex; flex-direction: column;
         justify-content: space-around; align-items: center; padding: 6mm 0; margin-bottom: 6mm }}
.lamp i {{ display: block; width: 32mm; height: 32mm; border-radius: 50% }}
.rule2 {{ border-top: 1.6mm solid {INK}; border-bottom: .4mm solid {INK}; height: 3.2mm; margin: 9mm 0 8mm }}

/* ---------- tóm tắt ---------- */
.abs {{ display: grid; grid-template-columns: 105mm 1fr; gap: 8mm }}
.abs h3 {{ font-size: 34pt; font-weight: 700; font-variant: small-caps; letter-spacing: 1pt; line-height: 1.3 }}
.abs p {{ font-size: 30pt; line-height: 1.3; text-align: justify }}
.abs .kw {{ font-size: 29pt; margin-top: 3mm; text-align: left; color: {MUTED} }}
.abs .kw b {{ font-style: normal; color: {INK} }}

/* ---------- hình ---------- */
figure {{ position: relative }}
figure img {{ display: block; width: 100% }}
figcaption {{ font-size: 27pt; line-height: 1.22; color: {MUTED}; margin-top: 3.5mm }}
figcaption b {{ color: {INK} }}
.fig1 {{ margin-top: 10mm }}
.fig1 .shot {{ position: relative }}
.mark {{ position: absolute; width: 19mm; height: 19mm; margin: -9.5mm 0 0 -9.5mm; border-radius: 50%;
         background: {INK}; color: #fff; border: 1.6mm solid #fff; box-shadow: 0 .8mm 2mm rgba(0,0,0,.35);
         font-family: {SANS}; font-weight: 700; font-size: 30pt; display: flex; align-items: center;
         justify-content: center; line-height: 1 }}
.shade {{ box-shadow: 0 0 0 .3mm {RULE} }}

/* ---------- mục ---------- */
.cols {{ column-count: 2; column-gap: 20mm; column-rule: .35mm solid {RULE}; margin-top: 8mm }}
.cols figure, .cols .eqs, .cols .eq, .cols ul, .cols .tier, .cols p {{ break-inside: avoid }}
.cols h2 {{ break-after: avoid }}
.cols section:first-child h2 {{ margin-top: 0 }}
.half {{ width: 80% }}
section + section {{ margin-top: 8mm }}
.nw {{ white-space: nowrap }}
h2 {{ font-size: 48pt; font-weight: 700; line-height: 1.1; display: flex; align-items: baseline; gap: 5mm;
      padding-bottom: 2.5mm; border-bottom: .5mm solid {INK}; margin-bottom: 5mm }}
h2 .n {{ color: {ACCENT}; font-size: 48pt }}
.txt {{ font-size: 28pt; line-height: 1.27; text-align: justify }}
.txt + .txt, .txt + figure, figure + .txt, .eqs + figure, figure + table, .txt + table {{ margin-top: 5mm }}
.needs {{ list-style: none; margin-top: 3mm }}
.needs li {{ font-size: 28pt; line-height: 1.2; padding-left: 15mm; position: relative; margin-top: 2.5mm }}
.needs li::before {{ content: attr(data-k); position: absolute; left: 0; top: 0; font-weight: 700; color: {ACCENT} }}

/* sơ đồ kiến trúc (Hình 2) */
.arch {{ margin-top: 6mm }}
.tier {{ display: grid; grid-template-columns: 24mm 1fr; gap: 5mm; align-items: center; background: {TINT};
         border-radius: 2.5mm; padding: 4mm 5mm }}
.tier .disc {{ width: 24mm; height: 24mm; border-radius: 50%; display: flex; align-items: center; justify-content: center }}
.tier .h {{ font-family: {SANS}; font-size: 28pt; line-height: 1.15 }}
.tier .h b {{ font-family: {COND}; font-size: 34pt; text-transform: uppercase; letter-spacing: 1pt; margin-right: 3mm }}
.tier .d {{ font-size: 29pt; line-height: 1.2; color: {INK}; margin-top: .6mm }}
.link {{ display: flex; align-items: center; gap: 4mm; height: 14mm; padding-left: 15.5mm; font-family: {SANS};
         font-size: 26pt; font-weight: 600; color: {MUTED} }}
.link i {{ display: block; width: 1mm; height: 100%; background: {INK} }}

/* công thức */
.eqs {{ margin-top: 4mm }}
.eq {{ display: grid; grid-template-columns: 1fr 18mm; align-items: baseline; padding: 2.4mm 0 }}
.eq + .eq {{ border-top: .3mm dashed {RULE} }}
.eq .f {{ font-family: {MATH}; font-size: 34pt; line-height: 1.2 }}
.eq .no {{ font-size: 30pt; text-align: right }}
.eq .g {{ grid-column: 1 / -1; font-size: 28pt; line-height: 1.2; color: {MUTED}; margin-top: .6mm }}
.net {{ display: block; width: 100%; font-family: {SANS} }}

/* bảng kiểu booktabs */
table {{ width: 100%; border-collapse: collapse; border-top: .9mm solid {INK}; border-bottom: .9mm solid {INK} }}
caption {{ caption-side: top; text-align: left; font-size: 28pt; line-height: 1.25; color: {MUTED}; padding-bottom: 2.5mm }}
caption b {{ color: {INK} }}
th {{ font-family: {SANS}; font-size: 26pt; font-weight: 700; text-align: left; color: {MUTED}; padding: 2mm 3mm;
      border-bottom: .4mm solid {INK} }}
td {{ font-size: 27pt; line-height: 1.12; padding: 1mm 3mm; vertical-align: middle }}
tbody tr + tr td {{ border-top: .25mm solid #E3E6EA }}
td.v {{ font-weight: 700; text-align: right; white-space: nowrap }}
.flt td:first-child {{ width: 15mm; padding-right: 0 }}
.flt td.s {{ font-weight: 700; white-space: nowrap }}
.flt td.ok {{ font-family: {SANS}; font-size: 26pt; font-weight: 600; color: {ACCENT}; white-space: nowrap }}
.wide {{ margin-top: 7mm }}
.dimgs {{ display: grid; gap: 4mm }}
.chip {{ margin-top: 2.5mm; border-radius: 1.5mm }}
.dimgs img {{ border-radius: 2mm }}

/* kết quả */
.stats {{ display: grid; grid-template-columns: 1fr 1fr 1fr 1.25fr; gap: 0; border-top: .9mm solid {INK};
          border-bottom: .4mm solid {INK}; margin-top: 2mm }}
.stat {{ padding: 4mm 5mm 4mm 0 }}
.stat + .stat {{ padding-left: 5mm; border-left: .3mm solid {RULE} }}
.stat b {{ display: block; white-space: nowrap; font-size: 68pt; line-height: 1; letter-spacing: -2pt; color: {ACCENT} }}
.stat > span {{ display: block; font-size: 28pt; line-height: 1.2; margin-top: 2mm }}
.stat small {{ font-size: 26pt; color: {MUTED} }}
.res {{ display: grid; grid-template-columns: .92fr 1.08fr; gap: 14mm; margin-top: 7mm; align-items: start }}
.chart {{ display: block; width: 100% }}
.side h3 {{ font-size: 34pt; font-weight: 700; margin: 0 0 2mm }}
.side h3 + .txt {{ margin-top: 0 }}
.side .txt {{ font-size: 29pt; text-align: left }}
.side ul {{ list-style: none }}
.side li {{ font-size: 28pt; line-height: 1.25; padding-left: 8mm; position: relative; margin-top: 2mm }}
.side li::before {{ content: '–'; position: absolute; left: 0 }}
.side li b {{ font-weight: 700 }}
.side h3:not(:first-child) {{ margin-top: 6mm }}

/* tham khảo + chân trang */
.refs {{ margin-top: 7mm; padding-top: 4mm; border-top: .4mm solid {INK}; font-size: 26pt; line-height: 1.25; color: {MUTED} }}
.refs b {{ color: {INK} }}
.foot {{ position: absolute; left: 45mm; right: 45mm; bottom: {BASE_ZONE_MM + 12}mm; display: flex;
         justify-content: space-between; align-items: baseline; font-size: 30pt; border-top: 1.6mm solid {INK};
         padding-top: 4mm }}
.foot span:last-child {{ color: {MUTED}; font-style: italic }}
.base {{ position: absolute; left: 0; right: 0; bottom: 0; height: {BASE_ZONE_MM}mm; background: #fff }}
"""


def masthead() -> str:
    lamp = ('<div class="lamp"><i style="background:#FF6B6B"></i><i style="background:#34373C"></i>'
            '<i style="background:#51CF66;box-shadow:0 0 7mm #51CF66"></i></div>')
    schools = " · ".join(e(s) for s in C.SCHOOLS)
    return (f'<header class="mast"><div><div class="venue">{e(C.P_VENUE)}</div>'
            f'<h1 class="title">{e(C.TITLE)}</h1><p class="ptitle">{e(C.P_TITLE)}</p>'
            f'<p class="authors"><b>Đội 31µF</b> · <i>{schools}</i></p></div>{lamp}</header>'
            f'<div class="rule2"></div>')


def abstract() -> str:
    return (f'<div class="abs"><h3>Tóm tắt</h3><div><p>{e(C.P_ABSTRACT)}</p>'
            f'</div></div>')


def fig1() -> str:
    marks = "".join(f'<span class="mark" style="left:{x}%;top:{y}%">{n}</span>' for n, x, y in FIG1_MARKS)
    return (f'<figure class="fig1"><div class="shot"><img src="{(ANH / "hinh1_sa_ban_3d.jpg").as_uri()}" '
            f'alt="Sa bàn 3D">{marks}</div><figcaption><b>Hình 1.</b> {e(C.P_FIG1)}</figcaption></figure>')


def arch() -> str:
    rows = []
    for ic, col, tier, dev, what, link in C.P_ARCH:
        rows.append(f'<div class="tier"><div class="disc" style="background:{col}">{GT.icon(ic, "#fff", 16, col)}</div>'
                    f'<div><div class="h"><b>{e(tier)}</b>{e(dev)}</div><div class="d">{e(what)}</div></div></div>')
        if link:
            rows.append(f'<div class="link"><i></i>{e(link)}</div>')
    return (f'<figure class="arch">{"".join(rows)}<figcaption><b>Hình 2.</b> Ba tầng của hệ thống; '
            f'chỉ số đếm đi qua mạng, không có video.</figcaption></figure>')


def sec1_2() -> str:
    needs = "".join(f'<li data-k="({k})"><b>{e(a)}:</b> {e(b)}</li>' for k, (a, b) in zip("abc", C.P_NEEDS))
    fig3 = (f'<figure><img class="shade" src="{(ANH / "hinh3_ai_view.png").as_uri()}" alt="Khung hình AI">'
            f'<img class="chip" src="{(ANH / "hinh3b_vision_status.png").as_uri()}" alt="Trạng thái vision">'
            f'<figcaption><b>Hình 3.</b> {e(C.P_FIG3)}</figcaption></figure>')
    return (f'<section><h2><span class="n">1</span>Đặt vấn đề</h2><p class="txt">{e(C.P_INTRO)}</p>'
            f'<ul class="needs">{needs}</ul></section>'
            f'<section><h2><span class="n">2</span>Kiến trúc hệ thống</h2>{arch()}{fig3}</section>')


def sec3_4() -> str:
    eqs = "".join(f'<div class="eq"><span class="f">{f}</span><span class="no">({k})</span>'
                  f'<span class="g">{e(g)}</span></div>' for k, (f, g) in enumerate(C.P_EQS, 1))
    return (f'<section><h2><span class="n">3</span>Thuật toán EdgeFlow</h2><p class="txt">{e(C.P_ALGO)}</p>'
            f'<div class="eqs">{eqs}</div>'
            f'<figure>{GT.pressure_figure()}<figcaption><b>Hình 4.</b> {e(C.P_FIG4)}</figcaption></figure></section>'
            f'<section><h2><span class="n">4</span>An toàn tại đèn</h2><p class="txt">{e(C.P_SAFETY)}</p>'
            f'<figure><img class="shade" src="{(ANH / "hinh6_ban_do_hcm.jpg").as_uri()}" alt="Đồ thị đường TP.HCM">'
            f'<figcaption><b>Hình 6.</b> {e(C.P_FIG6)}</figcaption></figure></section>')


def dashboard() -> str:
    imgs = "".join(f'<img class="shade" src="{(ANH / f).as_uri()}" alt="Dashboard">' for f in DASH_IMGS)
    return (f'<figure class="dash wide"><div class="dimgs">{imgs}</div>'
            f'<figcaption><b>Hình 5.</b> {e(C.P_FIG5)}</figcaption></figure>')


def faults() -> str:
    rows = "".join(f'<tr><td>{GT.mini_light(st, 12)}</td><td class="s">{e(t)}</td><td>{e(d)}</td>'
                   f'<td class="ok">✓ {e(ok)}</td></tr>' for st, t, d, ok in C.P_FAULTS)
    return (f'<table class="flt wide"><caption><b>Bảng 1.</b> Đèn làm gì khi có sự cố, và đã kiểm ở đâu.</caption>'
            f'<thead><tr><th></th><th>Sự cố</th><th>Đèn phản ứng</th><th>Đã kiểm</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')


def sumo_chart() -> str:
    """Biểu đồ chấm–gạch: % giảm thời gian chờ, EdgeFlow (xanh) và Max-Pressure (xám), 9 ca. viewBox = mm."""
    net_w, scen_w, plot_w, row_h, group_gap = 62, 90, 156, 9.6, 3.0
    fs, fs2 = 10.6, 9.6                       # ≈ 29 pt và 26 pt ở bề rộng cột hiện tại (đã đo)
    x0, top = net_w + scen_w, 16.0
    rows, y, last = [], top, None
    for net, scen, ef, mp in C.P_SUMO:
        if last is not None and net != last:
            y += group_gap
        rows.append((net if net != last else "", scen, ef, mp, y))
        last = net
        y += row_h
    bottom = y
    p = []
    for k in range(0, 101, 25):
        x = x0 + plot_w * k / 100
        p.append(f'<line x1="{x}" y1="{top - 2}" x2="{x}" y2="{bottom}" stroke="#E3E6EA" stroke-width=".35"/>'
                 f'<text x="{x}" y="{top - 5}" font-size="{fs2}" fill="{MUTED}" text-anchor="middle">{k}</text>')
    p.append(f'<text x="{x0 - 14}" y="{top - 5}" font-size="{fs2}" fill="{MUTED}" text-anchor="end">% giảm</text>')
    for net, scen, ef, mp, yy in rows:
        cy = yy + row_h / 2
        if net:
            p.append(f'<text x="0" y="{cy + 3.4}" font-size="{fs}" font-weight="700" fill="{INK}">{e(net)}</text>')
        p.append(f'<text x="{x0 - 4}" y="{cy + 3.2}" font-size="{fs2}" fill="{MUTED}" text-anchor="end">{e(scen)}</text>')
        xe, xm = x0 + plot_w * ef / 100, x0 + plot_w * mp / 100
        p.append(f'<line x1="{min(xe, xm):.1f}" y1="{cy}" x2="{max(xe, xm):.1f}" y2="{cy}" stroke="{MP_GREY}" '
                 f'stroke-width="1.2"/><circle cx="{xm:.1f}" cy="{cy}" r="2.6" fill="#fff" stroke="{MP_GREY}" '
                 f'stroke-width="1.3"/><circle cx="{xe:.1f}" cy="{cy}" r="2.8" fill="{ACCENT}"/>')
        lx = xe - 4 if ef < mp else xe + 4
        anchor = "end" if ef < mp else "start"
        p.append(f'<text x="{lx:.1f}" y="{cy + 3.2}" font-size="{fs2}" font-weight="700" fill="{ACCENT}" '
                 f'text-anchor="{anchor}">{ef:.0f}</text>')
    ly = bottom + 7
    p.append(f'<circle cx="{x0 + 3}" cy="{ly}" r="2.8" fill="{ACCENT}"/>'
             f'<text x="{x0 + 8}" y="{ly + 3.2}" font-size="{fs2}" fill="{INK}">EdgeFlow</text>'
             f'<circle cx="{x0 + 62}" cy="{ly}" r="2.6" fill="#fff" stroke="{MP_GREY}" stroke-width="1.3"/>'
             f'<text x="{x0 + 67}" y="{ly + 3.2}" font-size="{fs2}" fill="{INK}">Max-Pressure thuần</text>')
    return (f'<svg class="chart" viewBox="0 0 {x0 + plot_w + 12} {ly + 6}" font-family="Avenir Next, sans-serif">'
            f'{"".join(p)}</svg>')


def results() -> str:
    stats = "".join(f'<div class="stat"><b>{e(v)}</b><span>{e(t)} <small>· {e(d)}</small></span></div>'
                    for v, t, d in C.P_STATS)
    lims = "".join(f"<li>{e(t)}</li>" for t in C.P_LIMITS)
    dep = "".join(f"<li><b>{e(a)}:</b> {e(b)}</li>" for a, b in C.P_DEPLOY)
    return (f'<section class="wide"><h2><span class="n">5</span>Kết quả và giới hạn</h2>'
            f'<div class="stats">{stats}</div>'
            f'<div class="res"><figure>{sumo_chart()}<figcaption><b>Hình 7.</b> {e(C.P_FIG7)}</figcaption></figure>'
            f'<div class="side"><h3>Giới hạn</h3><ul>{lims}</ul><h3>Đưa ra đường thật</h3><ul>{dep}</ul></div></div></section>')


def refs() -> str:
    return '<p class="refs">' + " ".join(f"<b>[{k}]</b> {e(r)}" for k, r in enumerate(C.P_REFS, 1)) + "</p>"


def _keep_ranges(text: str) -> str:
    """e() nối dải số bằng U+2060; STIX không có glyph này nên Chrome mượn Times. Đổi sang span không ngắt dòng."""
    return re.sub("([\\w.,%]*)\u2060–\u2060([\\w.,%]*)", r'<span class="nw">\1–\2</span>', text)


def html() -> str:
    body = (f'{masthead()}{abstract()}{fig1()}'
            f'<div class="cols">{sec1_2()}{sec3_4()}</div>'
            f'{dashboard()}{faults()}{results()}{refs()}')
    return _keep_ranges(
        f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Standee EdgeFlow AI</title>'
        f'<style>{CSS}</style></head><body>'
        f'<section class="page" data-safe="{SAFE_MM}" data-floor="{BASE_ZONE_MM + 10}" data-minpt="{MIN_PT}">'
        f'{body}<div class="base"></div></section></body></html>')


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
