"""Khối hình dùng chung (icon, đèn mini, hình bạt, hình áp lực) và TỜ RƠI A4 hai mặt cho bạt 5 nút.

Chữ lấy từ noi_dung_5nut.py. Hình sa bàn là chính ve_tam_5nut.sheet_svg(), nên tờ rơi/standee luôn khớp bạt in.
Poster A1 cũ đã bỏ 16/11 (standee thay); bản PDF cũ nằm ở in_sa_ban/_khong_dung/.
"""
from __future__ import annotations

import re
from html import escape

# Không để số tách khỏi đơn vị ("5 / s") hay dải mã nút tách đôi ("J1– / J5") khi xuống dòng.
_UNIT = re.compile(r"(?<=\d) (?=(?:s|%|đ|mm|m|GHz|gói|xe|nút|ca|lớp|hướng|làn|module|ESP32|mạng|kịch|lần|vùng)(?!\w))")
_RANGE = re.compile(r"(?<=[\dJ])(\d?)–(?=[J\d])")


def e(text: str) -> str:
    """escape HTML + dấu cách không ngắt giữa số và đơn vị + ký tự nối quanh gạch nối dải."""
    out = _UNIT.sub("\u00a0", str(text))
    out = _RANGE.sub(lambda m: m.group(1) + "\u2060–\u2060", out)
    return escape(out)

import noi_dung_5nut as C
import ve_tam_5nut as V5

INK, PAPER, ROAD = "#1E2329", "#F4F1EA", "#2E3034"
BLUE, AMBER, VIOLET, GREEN, RED, GREY = "#1C7ED6", "#E09F00", "#6B46C1", "#2B8A3E", "#E03131", "#868E96"
STEP_COLORS = [BLUE, BLUE, AMBER, VIOLET, GREEN, GREEN]
STRENGTH_COLORS = [VIOLET, BLUE, GREEN, RED, AMBER, "#0B7285"]
SAFE_MM = 8  # lề an toàn tờ rơi (yêu cầu ≥ 5 mm), kiểm tự động trong tao_5nut.py

# ------------------------------------------------------------------ biểu tượng (viewBox 0 0 48 48)
ICONS = {
    "camera": '<rect x="6" y="15" width="30" height="20" rx="3" fill="{c}"/><path d="M36 21l8-5v18l-8-5z" fill="{c}"/>'
              '<circle cx="21" cy="25" r="5.5" fill="#fff"/><circle cx="21" cy="25" r="2.6" fill="{c}"/>',
    "chip": '<rect x="12" y="12" width="24" height="24" rx="3" fill="{c}"/>'
            + "".join(f'<rect x="{x}" y="6" width="3" height="6" fill="{{c}}"/><rect x="{x}" y="36" width="3" '
                      f'height="6" fill="{{c}}"/><rect x="6" y="{x}" width="6" height="3" fill="{{c}}"/>'
                      f'<rect x="36" y="{x}" width="6" height="3" fill="{{c}}"/>' for x in (16, 22.5, 29))
            + '<text x="24" y="28.5" font-size="10" font-weight="700" text-anchor="middle" fill="#fff" '
              'font-family="Avenir Next Condensed, Avenir Next, sans-serif">AI</text>',
    "wifi": '<path d="M6 19a26 26 0 0 1 36 0" stroke="{c}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
            '<path d="M12.5 26a17 17 0 0 1 23 0" stroke="{c}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
            '<path d="M19 33a8 8 0 0 1 10 0" stroke="{c}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
            '<circle cx="24" cy="39" r="3.2" fill="{c}"/>',
    "graph": '<path d="M10 12L24 24L38 12M10 36L24 24L38 36M10 12L10 36" stroke="{c}" stroke-width="3" fill="none"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{{c}}"/>'
                       for x, y in ((10, 12), (38, 12), (24, 24), (10, 36), (38, 36))),
    "esp": '<rect x="9" y="8" width="30" height="34" rx="2.5" fill="{c}"/><rect x="14" y="5" width="20" height="9" '
           'rx="1.5" fill="{c}" stroke="#fff" stroke-width="1.6"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#fff"/>' for x in (13, 35) for y in range(18, 40, 5))
           + '<path d="M18 27l4 4 8-9" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" '
             'stroke-linejoin="round"/>',
    "light": '<rect x="15" y="3" width="18" height="42" rx="5" fill="{c}"/>'
             '<circle cx="24" cy="12" r="4.6" fill="#FF6B6B"/><circle cx="24" cy="24" r="4.6" fill="#FFD43B"/>'
             '<circle cx="24" cy="36" r="4.6" fill="#69DB7C"/>',
}


def icon(name: str, color: str, size_mm: float, detail: str = "#fff") -> str:
    """detail: màu chi tiết bên trong icon (chữ AI, chân mạch, dấu kiểm). Icon trắng trên đĩa màu → truyền màu đĩa,
    nếu không chi tiết trắng nằm trên nền trắng và biến mất."""
    body = ICONS[name].replace('fill="#fff"', 'fill="{d}"').replace('stroke="#fff"', 'stroke="{d}"')
    return (f'<svg class="ic" viewBox="0 0 48 48" style="width:{size_mm}mm;height:{size_mm}mm">'
            f'{body.replace("{c}", color).replace("{d}", detail)}</svg>')


def mini_light(state: str, size_mm: float) -> str:
    """Cột đèn nhỏ minh họa đèn làm gì khi có sự cố."""
    on = {"flash": ("#3A3A3A", AMBER, "#3A3A3A"), "red": (RED, "#3A3A3A", "#3A3A3A"),
          "cycle": ("#FF8787", "#3A3A3A", "#51CF66"), "hold": ("#3A3A3A", "#3A3A3A", "#51CF66")}[state]
    extra = ""
    if state == "flash":
        extra = "".join(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{AMBER}" stroke-width="2.2" stroke-linecap="round"/>'
                        for x1, y1, x2, y2 in ((6, 24, 1, 24), (42, 24, 47, 24), (8, 16, 3, 13), (40, 16, 45, 13),
                                               (8, 32, 3, 35), (40, 32, 45, 35)))
    if state == "cycle":
        extra = (f'<path d="M37 9a16 16 0 0 1 0 30" stroke="{GREY}" stroke-width="2.4" fill="none"/>'
                 f'<path d="M33 38l4 2 1-4" stroke="{GREY}" stroke-width="2.4" fill="none"/>')
    return (f'<svg class="ic" viewBox="0 0 48 48" style="width:{size_mm}mm;height:{size_mm}mm">{extra}'
            f'<rect x="15" y="3" width="18" height="42" rx="5" fill="#17181B"/>'
            + "".join(f'<circle cx="24" cy="{y}" r="4.8" fill="{c}"/>' for y, c in zip((12, 24, 36), on)) + "</svg>")


# ------------------------------------------------------------------ hình sa bàn + lớp đánh dấu nút AI
def _halo(node: str, ai: bool) -> str:
    x, y = V5.WORLD[node]
    if ai:
        return (f'<circle cx="{x}" cy="{-y}" r="112" fill="none" stroke="{BLUE}" stroke-width="13" opacity="0.9"/>'
                f'<circle cx="{x}" cy="{-y}" r="112" fill="{BLUE}" opacity="0.10"/>')
    return (f'<circle cx="{x}" cy="{-y}" r="112" fill="none" stroke="#F8F9FA" stroke-width="11" '
            f'stroke-dasharray="26 18" opacity="0.95"/>')


def _node_tag(node: str) -> str:
    """Thẻ tên nút lớn ở góc trên-trái vòng sáng, đọc được khi hình bị thu nhỏ."""
    x, y = V5.WORLD[node]
    cx, cy = x - 112, -y - 112
    return (f'<rect x="{cx - 62}" y="{cy - 40}" width="124" height="80" rx="16" fill="{INK}" stroke="#fff" '
            f'stroke-width="6"/><text x="{cx}" y="{cy + 3}" font-size="58" font-weight="700" fill="#fff" '
            f'text-anchor="middle" dominant-baseline="central" font-family="Avenir Next Condensed, Avenir Next, sans-serif">'
            f'{node}</text>')


def map_figure(tags: bool = True) -> str:
    """Bạt (không tràn lề) + vòng đánh dấu nút do AI điều khiển + thẻ tên nút."""
    over = [_halo(n, n in C.AI_NODES) for n in V5.NODES]
    if tags:
        over += [_node_tag(n) for n in V5.NODES]
    lay = f'<svg class="over" viewBox="-900 -600 1800 1200" preserveAspectRatio="none">{"".join(over)}</svg>'
    return f'<div class="map">{V5.sheet_svg(bleed=False, css_width="100%")}{lay}</div>'


def map_legend() -> str:
    fixed = (f'<span><i class="ring fx"></i>Chu kỳ cố định: {e(", ".join(C.FIXED_NODES))}</span>'
             if C.FIXED_NODES else "")
    return (f'<div class="legend"><span><i class="ring ai"></i>AI điều khiển: '
            f'{e(", ".join(C.AI_NODES))}</span>{fixed}</div>')


# ------------------------------------------------------------------ hình áp lực: vì sao điều phối cả mạng
def pressure_figure() -> str:
    """J1 có 6 xe chờ, đoạn J1 → J2 đã đầy 9 xe. Đèn từng nút cho xanh; EdgeFlow tính áp lực 6 − 9 < 0, nhường."""
    def cars(x0: float, y: float, n: int, col: str, step: float = 16.4) -> str:
        return "".join(f'<rect x="{x0 + i * step:.1f}" y="{y}" width="12" height="8" rx="2" fill="{col}"/>'
                       for i in range(n))

    def row(y0: float, title: str, light: str, verdict: str, vcol: str, spill: bool) -> str:
        ry = y0 + 16                                   # mép trên làn đường
        p = [f'<text x="0" y="{y0 + 9}" font-size="11.5" font-weight="700" fill="{INK}">{e(title)}</text>',
             f'<rect x="0" y="{ry}" width="320" height="24" fill="{ROAD}" rx="3"/>',
             f'<line x1="0" y1="{ry + 12}" x2="320" y2="{ry + 12}" stroke="#fff" stroke-width="1.1" '
             f'stroke-dasharray="7 6" opacity=".7"/>']
        for jx in (124, 302):                          # 2 ngã tư: đường cắt ngang
            p.append(f'<rect x="{jx - 12}" y="{ry - 4}" width="24" height="32" fill="#43474D" rx="2"/>')
        p.append(cars(8, ry + 8, 6, "#FFC078"))
        p.append(cars(152, ry + 8, 9, "#FF8787", 15.0))   # 9 xe kín đoạn J1 → J2 (tới x ≈ 284)
        p.append(f'<circle cx="124" cy="{ry + 12}" r="7.5" fill="{light}" stroke="#fff" stroke-width="2"/>')
        if spill:                                      # mũi tên xe bị đẩy vào đoạn đã đầy, nằm trong làn
            p.append(f'<path d="M134 {ry + 12}h8" stroke="{RED}" stroke-width="3.2"/>'
                     f'<path d="M141 {ry + 6.5}l8 5.5-8 5.5z" fill="{RED}"/>')
        else:                                          # vạch dừng
            p.append(f'<rect x="136" y="{ry + 1}" width="3.2" height="22" fill="#fff"/>')
        ly = ry + 39
        p += [f'<text x="54" y="{ly}" font-size="9.5" font-weight="600" fill="#4A4741" text-anchor="middle">6 xe chờ</text>',
              f'<text x="124" y="{ly}" font-size="9.5" font-weight="700" fill="{INK}" text-anchor="middle">J1</text>',
              f'<text x="218" y="{ly}" font-size="9.5" font-weight="600" fill="#4A4741" text-anchor="middle">'
              f'9 xe: đoạn đã đầy</text>',
              f'<text x="302" y="{ly}" font-size="9.5" font-weight="700" fill="{INK}" text-anchor="middle">J2</text>',
              f'<text x="0" y="{ly + 15}" font-size="10.5" font-weight="700" fill="{vcol}">{e(verdict)}</text>']
        return "".join(p)

    body = (row(0, "Đèn thích ứng từng nút", "#51CF66", "J1 xanh → xe dồn vào đoạn đầy, tắc lan ngược", RED, True)
            + row(86, "EdgeFlow: xét cả mạng", "#FF6B6B", "Áp lực 6 − 9 < 0 → J1 nhường xanh hướng khác", GREEN, False))
    return f'<svg class="net" viewBox="0 -2 320 160">{body}</svg>'


# ------------------------------------------------------------------ khối dùng chung
def pipeline(size: str) -> str:
    out = []
    for k, ((ic, title, desc, tag, _), col) in enumerate(zip(C.PIPELINE, STEP_COLORS), 1):
        out.append(f'<div class="step"><div class="disc" style="background:{col}">{icon(ic, "#fff", 7.5, col)}</div>'
                   f'<div class="sn" style="color:{col}">{k:02d}</div><h4>{e(title)}</h4><p>{e(desc)}</p>'
                   f'<code>{e(tag)}</code></div>')
    return f'<div class="pipe {size}">{"".join(out)}</div>'


def safety_strip(rows: list[tuple[str, str, str]], head: str = "Do đèn tự quyết",
                 sub: str = "lệnh từ máy chủ không vượt được") -> str:
    cells = "".join(f'<div class="sf"><b style="color:{c}">{e(v)}</b><span>{e(t)}</span></div>' for v, t, c in rows)
    return f'<div class="safety"><div class="sf-h">{e(head)}<small>{e(sub)}</small></div>{cells}</div>'


def fault_cards(idx: tuple[int, ...] | None = None, size_mm: float = 10) -> str:
    pick = idx if idx is not None else range(len(C.FAULTS))
    out = []
    for i in pick:
        st, t, d, ev = C.FAULTS[i]
        out.append(f'<div class="fc">{mini_light(st, size_mm)}<div><h4>{e(t)}</h4><p>{e(d)}</p>'
                   f'<small>✓ {e(ev)}</small></div></div>')
    return "".join(out)


def evidence() -> str:
    return "".join(f'<div class="ev"><b>{e(v)}</b><span>{e(t)} <small>· {e(d)}/2026</small></span></div>'
                   for v, t, d in C.EVIDENCE)


def hero_light() -> str:
    return ('<div class="hl"><i style="background:#FF6B6B"></i><i style="background:#3A3A3A"></i>'
            '<i style="background:#69DB7C;box-shadow:0 0 6mm #69DB7C"></i></div>')


def schools_line() -> str:
    return "".join(f"<span>{e(s)}</span>" for s in C.SCHOOLS)


BASE_CSS = f"""
* {{ box-sizing: border-box }}
html, body {{ margin: 0 }}
body {{ font-family: 'Avenir Next', Arial, sans-serif; color: {INK}; background: {PAPER};
        -webkit-print-color-adjust: exact; print-color-adjust: exact }}
h1, h2, h3, h4 {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; margin: 0 }}
p {{ margin: 0 }}
code {{ font-family: 'Menlo', monospace }}
.ic {{ display: block }}
.page {{ position: relative; overflow: hidden; background: {PAPER}; page-break-after: always }}
.page:last-child {{ page-break-after: auto }}
.hero {{ background: {ROAD}; color: {PAPER}; position: relative }}
.kicker {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 600; text-transform: uppercase; color: #FCC419 }}
.title {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 800; line-height: .9 }}
/* Avenir Next (Condensed) Heavy thiếu glyph ơ/ư có thanh: in PDF bị hở chữ ("tớ i"). Chữ có dấu tối đa 700. */
b, strong {{ font-weight: 700 }}
.lead {{ color: #E9E5DC; font-weight: 500 }}
.schools {{ display: flex; flex-wrap: wrap; color: #CED4DA; font-weight: 600 }}
.schools span + span::before {{ content: '·'; color: #FCC419; font-weight: 700 }}
.dash {{ position: absolute; left: 0; right: 0; background: repeating-linear-gradient(90deg, {PAPER} 0 22mm, transparent 22mm 36mm) }}
.hl {{ position: absolute; background: #17181B; display: flex; flex-direction: column; justify-content: space-around;
       align-items: center; box-shadow: 0 1.5mm 0 #0E0F11 }}
.hl i {{ display: block; border-radius: 50% }}
.sec {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 700; text-transform: uppercase; color: #5B6470;
        display: flex; align-items: baseline }}
.sec b {{ color: {INK}; text-transform: none; letter-spacing: 0 }}
.disc {{ border-radius: 50%; display: flex; align-items: center; justify-content: center }}
.sn {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 700 }}
.map {{ position: relative; border-radius: 2mm; overflow: hidden; box-shadow: 0 1mm 3mm rgba(0,0,0,.18) }}
.map > svg {{ display: block }}
.map .over {{ position: absolute; inset: 0; width: 100%; height: 100% }}
.net {{ display: block; width: 100%; font-family: 'Avenir Next', sans-serif }}
.legend {{ display: flex; flex-wrap: wrap; align-items: center }}
.legend span {{ display: inline-flex; align-items: center }}
.ring {{ display: inline-block; border-radius: 50% }}
.ring.ai {{ border: solid {BLUE}; background: rgba(28,126,214,.12) }}
.ring.fx {{ border: dashed #9AA0A6 }}
.safety {{ display: grid; grid-template-columns: 1.15fr repeat(4, 1fr); background: #fff; border-radius: 2mm;
           border: .3mm solid #D8D2C4 }}
.sf b {{ display: block; font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 700; line-height: 1 }}
.sf span {{ color: #3D4550 }}
.sf-h {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 700; text-transform: uppercase; line-height: 1.1 }}
.sf-h small {{ display: block; font-family: 'Avenir Next', sans-serif; font-weight: 500; text-transform: none; color: #5B6470 }}
.fc {{ display: flex; background: #fff; border-radius: 2mm; border: .3mm solid #D8D2C4 }}
.fc h4 {{ font-weight: 700 }}
.fc p {{ color: #3D4550 }}
.fc small {{ display: block; color: {GREEN}; font-weight: 700 }}
.ev {{ border-left: solid {INK} }}
.ev b {{ display: block; font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-weight: 700; line-height: 1 }}
.ev span {{ display: block; color: #3D4550 }}
.ev small {{ color: #868E96 }}
"""


# ------------------------------------------------------------------ TỜ RƠI A4 (2 mặt)
A4_CSS = f"""
@page {{ size: A4; margin: 0 }}
.page {{ width: 210mm; height: 297mm }}
.hero {{ height: 55mm; padding: 8mm 12mm 0 }}
.kicker {{ font-size: 8pt; letter-spacing: 1.6pt }}
.title {{ font-size: 46pt; margin: 3.4mm 0 3.6mm }}
.lead {{ font-size: 9.6pt; line-height: 1.32; max-width: 150mm }}
.schools {{ font-size: 7.8pt; gap: 0 2mm; margin-top: 2.6mm }}
.schools span + span::before {{ margin-right: 2mm }}
.hero .dash {{ bottom: 4mm; height: 1mm }}
.hl {{ right: 13mm; top: 9mm; width: 12mm; height: 31mm; border-radius: 3mm }}
.hl i {{ width: 7.6mm; height: 7.6mm }}
.body {{ padding: 5mm 12mm 0 }}
.sec {{ font-size: 7.5pt; letter-spacing: 1.2pt; gap: 2mm; margin: 0 0 2.4mm }}
.sec b {{ font-size: 13pt }}
.gap {{ margin-top: 3.8mm }}
/* 01–02 vấn đề / giải pháp */
.ps {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6mm }}
.prob {{ display: grid; gap: 2mm }}
.prob div {{ background: #fff; border: .3mm solid #D8D2C4; border-left: 1mm solid {RED}; border-radius: 1.5mm;
             padding: 2mm 2.6mm; font-size: 7.8pt; line-height: 1.3; color: #2F363F }}
.prob b {{ display: block; font-size: 9pt; color: {INK} }}
.sol {{ background: {INK}; color: #F1EEE6; border-radius: 2mm; padding: 3mm 3.6mm; font-size: 8.3pt; line-height: 1.36 }}
.sol b {{ display: block; font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-size: 11pt; color: #FCC419; margin-bottom: 1mm }}
/* 03 kiến trúc */
.pipe {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 1.6mm; position: relative; text-align: center }}
.pipe::before {{ content: ''; position: absolute; left: 6%; right: 6%; top: 5.5mm; height: 1mm; background: {ROAD} }}
.step {{ position: relative }}
.pipe .disc {{ margin: 0 auto; width: 11mm; height: 11mm; border: 1mm solid {PAPER} }}
.pipe .sn {{ font-size: 7pt; margin-top: .8mm }}
.pipe h4 {{ font-size: 10pt; font-weight: 700 }}
.pipe p {{ font-size: 7.1pt; line-height: 1.24; margin-top: .5mm; color: #3D4550 }}
.pipe code {{ display: inline-block; background: #E7E2D7; border-radius: 1mm; color: #4A4741; font-size: 5.6pt;
              padding: .4mm .8mm; margin-top: .8mm }}
.arch {{ display: grid; grid-template-columns: 96mm 1fr; gap: 5mm; margin-top: 3.4mm; align-items: start }}
.legend {{ gap: 4mm; font-size: 7.6pt; margin-top: 1.6mm; font-weight: 600 }}
.legend span {{ gap: 1.4mm }}
.ring {{ width: 3.4mm; height: 3.4mm; border-width: .7mm }}
.note {{ font-size: 7.3pt; line-height: 1.3; color: #4A4741; margin-top: 1mm }}
.tiers {{ display: grid; gap: 1.6mm }}
.tier {{ display: grid; grid-template-columns: 9mm 1fr; gap: 2mm; align-items: center; background: #fff;
         border: .3mm solid #D8D2C4; border-radius: 1.5mm; padding: 1.6mm 2.2mm }}
.tier .disc {{ width: 9mm; height: 9mm }}
.tier b {{ display: block; font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-size: 9.6pt }}
.tier span {{ display: block; font-size: 7pt; line-height: 1.25; color: #3D4550 }}
.wire {{ font-size: 6.6pt; color: #5B6470; font-weight: 600; text-align: center; line-height: 1 }}
/* 04 thế mạnh */
.str {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.4mm }}
.str div {{ background: #fff; border: .3mm solid #D8D2C4; border-top: 1.2mm solid; border-radius: 1.5mm; padding: 2mm 2.4mm }}
.str b {{ display: block; font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-size: 10pt; margin-bottom: .6mm }}
.str span {{ display: block; font-size: 7.3pt; line-height: 1.28; color: #2F363F }}
.foot {{ position: absolute; left: 12mm; right: 12mm; bottom: 9mm; display: flex; justify-content: space-between;
         font-size: 7pt; color: #5B6470; font-weight: 600 }}
/* mặt sau */
.p2h {{ background: {ROAD}; color: {PAPER}; padding: 8mm 12mm 3.6mm; display: flex; justify-content: space-between;
        align-items: flex-end }}
.p2h h2 {{ font-size: 22pt; font-weight: 700 }}
.p2h span {{ font-size: 8pt; color: #FCC419; letter-spacing: .4pt; font-weight: 600 }}
.algo {{ display: grid; grid-template-columns: 92mm 1fr; gap: 5mm; align-items: start }}
.idea {{ font-size: 7.9pt; line-height: 1.34; color: #2F363F; margin-bottom: 2mm }}
.fm {{ background: #fff; border: .3mm solid #D8D2C4; border-radius: 2mm; padding: 1.4mm 3mm }}
.fm div {{ padding: 1mm 0 }}
.fm div + div {{ border-top: .25mm dashed #D8D2C4 }}
.fm b {{ display: block; font-family: 'Cambria Math', 'STIX Two Math', 'Times New Roman', serif; font-weight: 400;
         font-size: 10.5pt; color: {VIOLET} }}
.fm span {{ display: block; font-size: 6.8pt; line-height: 1.25; color: #5B6470 }}
.safety {{ padding: 2.6mm 3.4mm; gap: 3mm; align-items: center }}
.sf b {{ font-size: 16pt }}
.sf span {{ font-size: 7.1pt; line-height: 1.2 }}
.sf-h {{ font-size: 9pt }}
.sf-h small {{ font-size: 6.2pt }}
.gap2 {{ margin-top: 2.2mm }}
.faults {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 2.2mm }}
.fc {{ gap: 1.2mm; padding: 1.8mm 2.2mm 1.8mm .8mm; align-items: flex-start }}
.fc .ic {{ flex: none }}
.fc h4 {{ font-size: 9.2pt; margin-bottom: .5mm }}
.fc p {{ font-size: 6.9pt; line-height: 1.26 }}
.fc small {{ font-size: 6.5pt; margin-top: .7mm }}
.evalg {{ display: grid; grid-template-columns: 1fr 78mm; gap: 5mm; align-items: start }}
.evrow {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2.4mm 4mm }}
.ev {{ padding-left: 2.2mm; border-left-width: .8mm }}
.ev b {{ font-size: 16pt }}
.ev span {{ font-size: 7.1pt; line-height: 1.24; margin-top: .5mm }}
.ev small {{ font-size: 6.3pt }}
.method {{ font-size: 7pt; line-height: 1.32; color: #4A4741; margin-top: 2mm }}
table.sumo {{ width: 100%; border-collapse: collapse; font-size: 7pt; background: #fff }}
.sumo th {{ text-align: left; font-weight: 700; color: #5B6470; border-bottom: .3mm solid #CFC8B8; padding: .9mm 1mm }}
.sumo td {{ padding: .8mm 1mm; border-bottom: .2mm solid #ECE7DC }}
.sumo td.n, .sumo th.n {{ text-align: right; font-variant-numeric: tabular-nums }}
.sumo td.g {{ color: {GREEN}; font-weight: 700 }}
.sumo caption {{ caption-side: top; text-align: left; font-size: 7.2pt; font-weight: 700; padding-bottom: 1mm }}
.snote {{ font-size: 6.4pt; line-height: 1.3; color: #868E96; margin-top: 1mm }}
.real {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.8mm 5mm }}
.real div {{ font-size: 7.4pt; line-height: 1.3; color: #2F363F }}
.real b {{ font-family: 'Avenir Next Condensed', 'Avenir Next', sans-serif; font-size: 8.8pt; color: {INK}; margin-right: 1.2mm }}
.cost {{ font-size: 7.2pt; line-height: 1.3; margin-top: 1.8mm; padding: 2mm 2.6mm; background: #fff;
         border: .3mm solid #D8D2C4; border-left: 1mm solid {AMBER}; border-radius: 1.5mm }}
.limits {{ font-size: 7pt; line-height: 1.34; color: #4A4741; border-top: .3mm solid #CFC8B8; padding-top: 1.6mm; margin-top: 2.6mm }}
"""


def _front() -> str:
    prob = "".join(f"<div><b>{e(a)}</b>{e(b)}</div>" for a, b in C.PROBLEM)
    tiers = [("chip", BLUE, "Raspberry Pi 5 · AI biên", "YOLO11n đếm xe ở 20 vùng đếm của J1–J5 trên một khung hình"),
             ("wifi", AMBER, "Router Wi-Fi 2,4 GHz", "MQTT trong mạng LAN: số đếm đi lên, lệnh và ACK đi xuống"),
             ("graph", VIOLET, "Máy chủ điều phối", "MQTT broker · Graph-Control · API · dashboard web"),
             ("esp", GREEN, "5 × ESP32 + đèn", "Mỗi ngã tư 1 vi điều khiển giữ luật an toàn, đèn R/Y/G 4\u00a0hướng")]
    arrows = ["số đếm, 1 gói mỗi giây", "MQTT hai chiều", "lệnh pha xuống · ACK lên"]
    tier_html = []
    for k, (ic, col, a, b) in enumerate(tiers):
        tier_html.append(f'<div class="tier"><div class="disc" style="background:{col}">{icon(ic, "#fff", 6, col)}</div>'
                         f'<div><b>{e(a)}</b><span>{e(b)}</span></div></div>')
        if k < len(arrows):
            tier_html.append(f'<div class="wire">↕ {e(arrows[k])}</div>')
    strengths = "".join(f'<div style="border-top-color:{c}"><b>{e(a)}</b><span>{e(b)}</span></div>'
                        for (a, b), c in zip(C.STRENGTHS, STRENGTH_COLORS))
    return (f'<section class="page" data-safe="{SAFE_MM}"><header class="hero">{hero_light()}'
            f'<div class="kicker">{e(C.KICKER)}</div><h1 class="title">{e(C.TITLE)}</h1>'
            f'<p class="lead">{e(C.VALUE)}</p><div class="schools">{schools_line()}</div><div class="dash"></div></header>'
            f'<div class="body"><div class="ps"><div><div class="sec">01 <b>Vấn đề</b></div><div class="prob">{prob}</div></div>'
            f'<div><div class="sec">02 <b>Giải pháp</b></div><div class="sol"><b>Điều phối cả mạng, an toàn tại chỗ</b>'
            f'{e(C.SOLUTION)}</div></div></div>'
            f'<div class="sec gap">03 <b>Kiến trúc: từ hình ảnh tới đèn</b></div>{pipeline("a4")}'
            f'<div class="arch"><div>{map_figure()}{map_legend()}<p class="note">{e(C.NODE_STATUS_NOTE)}</p></div>'
            f'<div class="tiers">{"".join(tier_html)}</div></div>'
            f'<div class="sec gap">04 <b>Thế mạnh</b></div><div class="str">{strengths}</div></div>'
            f'<div class="foot"><span>{e(C.TEAM)}</span><span>Mặt sau: thuật toán, an toàn, đánh giá →</span></div>'
            f'</section>')


def _sumo_table() -> str:
    rows = "".join(f'<tr><td>{e(a)}</td><td>{e(b)}</td><td class="n">{e(f)}</td><td class="n">{e(g)}</td>'
                   f'<td class="n g">−{e(p)} %</td></tr>' for a, b, f, g, p in C.SUMO_ROWS)
    return (f'<table class="sumo"><caption>Thời gian chờ trung bình (s), SUMO 12/10</caption>'
            f'<tr><th>Mạng</th><th>Kịch bản</th><th class="n">Cố định</th><th class="n">EdgeFlow</th>'
            f'<th class="n">Giảm</th></tr>{rows}</table><p class="snote">{e(C.SUMO_NOTE)}</p>')


def _back() -> str:
    fm = "".join(f"<div><b>{f}</b><span>{e(n)}</span></div>" for f, n in C.FORMULA)
    real = "".join(f"<div><b>{e(a)}</b>{e(b)}</div>" for a, b in C.REAL_WORLD)
    return (f'<section class="page" data-safe="{SAFE_MM}"><div class="p2h"><h2>Bên trong EdgeFlow</h2>'
            f'<span>{e(C.TITLE)} · {e(C.TEAM)}</span></div><div class="body">'
            f'<div class="sec">05 <b>Thuật toán: áp lực trên đồ thị</b></div>'
            f'<div class="algo"><div><p class="idea">{e(C.NETWORK_IDEA)}</p><div class="fm">{fm}</div></div>'
            f'<div>{pressure_figure()}</div></div>'
            f'<div class="sec gap">06 <b>An toàn và chịu lỗi</b></div>{safety_strip(C.SAFETY)}'
            f'<div class="faults gap2">{fault_cards(size_mm=8)}</div>'
            f'<div class="sec gap">07 <b>Đánh giá</b></div>'
            f'<div class="evalg"><div><div class="evrow">{evidence()}</div><p class="method">{e(C.EVAL_METHOD)}</p></div>'
            f'<div>{_sumo_table()}</div></div>'
            f'<div class="sec gap">08 <b>Triển khai thực tế</b></div><div class="real">{real}</div>'
            f'<p class="cost">{e(C.COST_NOTE)}</p>'
            f'<p class="limits">{e(C.LIMITS)}</p></div>'
            f'<div class="foot"><span>{e(C.TEAM)}</span><span>Sa bàn 1,8 × 1,2 m · 5 nút J1–J5 · Raspberry Pi 5 · ESP32</span></div>'
            f'</section>')


def html_to_roi_a4() -> str:
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Tờ rơi EdgeFlow AI</title>'
            f'<style>{BASE_CSS}{A4_CSS}</style></head><body>{_front()}{_back()}</body></html>')
