"""Mặt in bạt 5 nút 1800 × 1200 mm, khổ NGANG (phác thảo của Hiển 08/11, xoay ngang): lưới 3 cột × 2 hàng.

    J1 ── J2 ── J3          hàng sau   (y = +300)
    │      │      ╎
    J4 ── J5   [khu dân cư] hàng trước (y = -300), ô trước-phải không có nút

Đánh số theo hàng, trái sang phải (Hiển 08/11). Hai cột trái là nguyên bạt 4 nút (hinh_hoc.py) với tên mới:
J1 J2 / J4 J5 ở chỗ J1 J2 / J3 J4 cũ; Pi ở J5 (ô hub đã bỏ 10/11). J3 bố trí như J2 (đế ở mép sau).
Nhánh Đông của J5 và nhánh Nam của J3 đi vào khu dân cư qua cổng tới bãi đỗ xe, nên vẫn là ngã tư 4 nhánh như
firmware. Khu dân cư chỉ là hình in: không có thiết bị.
Đơn vị mm, gốc ở tâm bạt, y hướng Bắc (mép dưới, cạnh dài = phía khán giả).
"""
from __future__ import annotations

import math

import hinh_hoc as G
from ve_tam import ASPHALT, FONT, GRASS, MARK, PAD, PAD_EDGE, PAINT, SIDEWALK, _r, _t

T, H = G.TILE, G.HALF
SHEET_W, SHEET_H = 3 * T, 2 * T                     # 1800 × 1200, ngang
XL, XR, YB, YT = -1.5 * T, 1.5 * T, -T, T           # mép bạt

NODES = ("J1", "J2", "J3", "J4", "J5")
WORLD = {"J1": (-T, H), "J2": (0.0, H), "J3": (T, H), "J4": (-T, -H), "J5": (0.0, -H)}
INWARD_X = {"J1": 1, "J4": 1, "J2": -1, "J5": -1, "J3": -1}  # như bạt 4 nút; J3 như J2 (đế quay về phía J2)
INWARD_Y = {"J1": -1, "J2": -1, "J3": -1, "J4": 1, "J5": 1}
HUB_NODE, PI_NODE = "J4", "J5"                       # vị trí của J3, J4 trong bạt 4 nút

# ------------------------------------------------------------------ khu dân cư (ô trước-phải)
# Vẽ theo khung cục bộ (ô dưới-phải của bạt 1200 × 1800 cũ: cổng trái ở y = -T, cổng trên ở x = H, mép bạt
# x = T, y = -1,5 T) rồi dời RES_SHIFT sang vị trí thật, nên cổng trái nhận nhánh Đông của J4, cổng trên nhận
# nhánh Nam của J5.
RES_SHIFT = (H, H)
RES_X0, RES_Y1 = 40.0, -340.0                       # theo khung cục bộ
RES_XR, RES_YB = T, -1.5 * T
RES = (RES_X0 + H, RES_YB + H, RES_XR + H, RES_Y1 + H)   # thế giới: 340..900 × -600..-40
LANE_HALF = G.ROAD_HALF                             # 08/11 (Bảo Lâm): đường nội bộ rộng bằng đường chính
LOT = (200.0, -720.0, 420.0, -540.0)                # bãi đỗ xe (x0, y0, x1, y1)
STALL_W, STALL_D = 44.0, 85.0                       # ô đỗ vừa xe mô hình 75 × 31
HEDGE = 7.0

RES_GROUND = "#A6C48C"
LANE = ASPHALT                                       # cùng màu nhựa đường chính (trước là xám)
HEDGE_C = "#557E42"
TREE, TREE_HI = "#4C7A38", "#6E9C52"
ROOFS = {"do": ("#C2643F", "#A2502F"), "xam": ("#6F8796", "#56707F"), "cat": ("#CDAA6E", "#AE8D55"),
         "gach": ("#B5483A", "#93392D"), "kem": ("#D9CBB0", "#BBAA8B")}


# ------------------------------------------------------------------ đường chính
# (trục, tọa độ đường, đầu a, đầu b, a ra mép bạt?, b ra mép bạt?)
ROADS = [("x", H, XL, XR, True, True), ("x", -H, XL, RES[0], True, False),
         ("y", -T, YB, YT, True, True), ("y", 0.0, YB, YT, True, True), ("y", T, RES[3], YT, False, True)]


def _seg(axis: str, c: float, a: float, b: float, half: float, fill: str) -> str:
    return _r(a, c - half, b, c + half, fill) if axis == "x" else _r(c - half, a, c + half, b, fill)


def _roads(bleed: float) -> list[str]:
    out = []
    for half, fill in ((G.EDGE, SIDEWALK), (G.ROAD_HALF, ASPHALT)):
        for ax, c, a, b, ea, eb in ROADS:
            out.append(_seg(ax, c, a - (bleed if ea else 0), b + (bleed if eb else 0), half, fill))
    return out


def _dashes(ax: str, c: float, a: float, b: float) -> list[str]:
    centres = [WORLD[n][0] if ax == "x" else WORLD[n][1] for n in NODES
               if (WORLD[n][1] if ax == "x" else WORLD[n][0]) == c]
    out, s, lw = [], a + 10.0, G.CENTER_LINE_W
    while s + G.DASH <= b - 10.0:
        if all(abs(s - k) >= G.ZONE and abs(s + G.DASH - k) >= G.ZONE and not (s < k < s + G.DASH) for k in centres):
            out.append(_seg(ax, c, s, s + G.DASH, lw / 2, PAINT))
        s += G.DASH + G.GAP
    return out


def _junction(node: str) -> list[str]:
    """Vạch qua đường + vạch dừng quanh tâm ngã tư (như ve_tam._markings, giao thông bên phải)."""
    r, cw, sw = G.ROAD_HALF, G.CROSSWALK_D, G.ZEBRA_W
    out = []
    for side in (-1, 1):
        yy = -r + 4
        while yy + sw <= r - 2:
            out.append(_r(side * r, yy, side * (r + cw), yy + sw, PAINT))
            yy += 2 * sw
        xx = -r + 4
        while xx + sw <= r - 2:
            out.append(_r(xx, side * r, xx + sw, side * (r + cw), PAINT))
            xx += 2 * sw
    sd, t = G.STOP_DIST, G.STOP_LINE_W
    out += [_r(-r, sd - t / 2, 0, sd + t / 2, PAINT), _r(0, -sd - t / 2, r, -sd + t / 2, PAINT),
            _r(sd - t / 2, 0, sd + t / 2, r, PAINT), _r(-sd - t / 2, -r, -sd + t / 2, 0, PAINT)]
    return out


# ------------------------------------------------------------------ thiết bị theo bố trí cục bộ của hinh_hoc
def to_world(node: str, u: float, v: float) -> tuple[float, float]:
    return u * INWARD_X[node] + WORLD[node][0], v * INWARD_Y[node] + WORLD[node][1]


def rect_world(node: str, r: G.Rect) -> G.Rect:
    (a, b), (c, d) = to_world(node, r[0], r[1]), to_world(node, r[2], r[3])
    return min(a, c), min(b, d), max(a, c), max(b, d)


def pads_world() -> list[tuple[str, G.Rect]]:
    """Ô in: 5 đế ESP32 + Pi (gắn theo PI_NODE). Không còn ô hub (10/11)."""
    grow = G._grow
    out = [(f"ESP32 · {n}", rect_world(n, grow(G.eb_rect()))) for n in NODES]
    # 10/11 (Hiển): bỏ ô HUB USB; mỗi ESP32 nạp Wi-Fi riêng qua USB rồi chạy qua Wi-Fi. Nguồn chạy: 2 adapter 5 V,
    # mỗi cái qua jack DC → domino, đấu hình sao tới chân 5V/GND của đế (POWER_PADS).
    out += [(name, r) for name, r, _ in POWER_PADS]
    out.append(("AI BIÊN · PI 5", rect_world(PI_NODE, grow(G.pi_rect()))))
    return out


CAT5E_OHM_PER_M = 0.094    # lõi đồng 24 AWG (CAT5e thật; dây CCA cao hơn ~1,6 lần)
BOARD_PEAK_A = 0.5         # đỉnh 1 ESP32 khi phát Wi-Fi + đèn (ước, chưa đo)
MAX_DROP_V = 0.25          # 5,0 V → còn ≥ 4,75 V ở board
POWER_W, POWER_D, POWER_X, POWER_Y = 72.0, 36.0, -300.0, 528.0   # ô jack DC + domino; giữa 2 đế ESP32 cùng ô
POWER_PADS = [  # (chữ in, ô, các nút được cấp)
    ("NGUỒN A · J4 J5", (POWER_X - POWER_W / 2, -POWER_Y - POWER_D / 2, POWER_X + POWER_W / 2, -POWER_Y + POWER_D / 2),
     ("J4", "J5")),
    ("NGUỒN B · J1 J2 J3", (POWER_X - POWER_W / 2, POWER_Y - POWER_D / 2, POWER_X + POWER_W / 2, POWER_Y + POWER_D / 2),
     ("J1", "J2", "J3")),
]


def power_wire_len(node: str) -> float:
    """Dây 5V/GND từ ô nguồn tới cổng của đế (đi vuông góc), mm, cộng 10 % chùng + 100 mm hai đầu."""
    _, (x0, y0, x1, y1), _ = next(p for p in POWER_PADS if node in p[2])
    px, py = usb_port(node)
    return (abs(px - (x0 + x1) / 2) + abs(py - (y0 + y1) / 2)) * G.SLACK + 100.0


PAD_LABEL_SIZE = 7.0   # 10/11: chữ 4,2 mm cũ nằm trong viền 6 mm, bị thiết bị che và khó đọc trên bạt 1,8 m
PAD_LABEL_GAP = 9.0    # tâm chữ cách mép ô, đặt NGOÀI ô ở phía MÉP bạt (còn ~30 mm trống, ngoài viền gấp) để
                       # vẫn đọc được khi đã lắp thiết bị và không chiếm chỗ nhà ở phía trong


def pad_label_pos(r: G.Rect) -> tuple[float, float]:
    x0, y0, x1, y1 = r
    return (x0 + x1) / 2, (y1 + PAD_LABEL_GAP if y0 > 0 else y0 - PAD_LABEL_GAP)


def _pads() -> list[str]:
    out = []
    for name, r in pads_world():
        out.append(_r(*r, PAD, f'rx="4" stroke="{PAD_EDGE}" stroke-width="0.6"'))
        lx, ly = pad_label_pos(r)
        out.append(_t(lx, ly, name, PAD_LABEL_SIZE, "#2F2D29", 700, extra='letter-spacing="0.5"'))
    return out


def _poles() -> list[str]:
    out = []
    for n in NODES:
        x0, y0, x1, y1 = rect_world(n, G.pole_rect())
        out += [_r(x0, y0, x1, y1, "none", f'stroke="{MARK}" stroke-width="0.5"'),
                _t((x0 + x1) / 2, (y0 + y1) / 2, "TRỤ", 3.4, MARK, 600)]
    return out


def _labels() -> list[str]:
    out = []
    for n in NODES:
        cx, cy = to_world(n, G.LABEL_U, G.LABEL_V)
        out += [_r(cx - 32, cy - 20, cx + 32, cy + 20, "#FAFAF8", 'rx="8" stroke="#282828" stroke-width="1.2"'),
                _t(cx, cy - 0.5, n, 27, "#1E1E1E", 700)]
        ax = cx - INWARD_X[n] * 48
        out += [f'<path d="M{ax:.2f} {-(cy + 13):.2f}l5 11h-10z" fill="#F7F7F2"/>', _t(ax, cy - 6, "B", 8, "#F7F7F2", 700)]
    return out


def usb_port(node: str) -> tuple[float, float]:
    e = G.esp32_rect()
    return to_world(node, (e[0] + e[2]) / 2, e[1])


def usb_path(node: str) -> list[tuple[float, float]]:
    """Hub (giữa mép trước, ranh J3 | J4) → chạy dọc giữa 4 chân trụ → rẽ sang cổng USB của nút."""
    hx0, hy0, hx1, hy1 = rect_world(HUB_NODE, G.hub_rect())
    hx = (hx0 + hx1) / 2
    px, py = usb_port(node)
    return [(hx, hy1 if py > hy1 else hy0), (hx, py), (px, py)]


def usb_len(node: str) -> float:
    p = usb_path(node)
    return sum(math.dist(a, b) for a, b in zip(p, p[1:])) * G.SLACK + 100.0


def _trunk() -> str:
    out = []
    for n in ("J1", "J2", "J3"):
        pts = " ".join(f"{x:.1f},{-y:.1f}" for x, y in usb_path(n))
        out.append(f'<polyline points="{pts}" fill="none" stroke="#AE3EC9" stroke-width="1.2" '
                   f'stroke-dasharray="6 4" opacity="0.8"/>')
    return "".join(out)


def _team() -> list[str]:
    x, y = XL + 14, YB + 30
    out = [_t(x, y, "EdgeFlow AI · VEDC 2026 · đội 31µF", 9, "#F7F7F2", 700, "start")]
    y0 = YB + 14
    out.append(_r(x, y0 - 1, x + 100, y0 + 1, "#F7F7F2"))
    for k in range(0, 101, 10):
        h = 3.5 if k in (0, 50, 100) else 2
        out.append(_r(x + k - 0.25, y0, x + k + 0.25, y0 + h, "#F7F7F2"))
    out.append(_t(x + 104, y0 + 0.5, "100 mm", 5.5, "#F7F7F2", 600, "start"))
    return out


# ------------------------------------------------------------------ khu dân cư
def house(cx: float, cy: float, w: float, d: float, roof: str, ridge_x: bool = True) -> list[str]:
    """Nhà nhìn từ trên: mái 2 mặt (một mặt sáng, một mặt tối), bóng đổ, ống khói."""
    light, dark = ROOFS[roof]
    x0, y0, x1, y1 = cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2
    out = [_r(x0 + 4, y0 - 4, x1 + 4, y1 - 4, "#000", 'opacity="0.16" rx="2"')]
    if ridge_x:
        out += [_r(x0, cy, x1, y1, light), _r(x0, y0, x1, cy, dark),
                _r(x0, cy - 0.8, x1, cy + 0.8, "#F3EEE4", 'opacity="0.7"')]
    else:
        out += [_r(x0, y0, cx, y1, light), _r(cx, y0, x1, y1, dark),
                _r(cx - 0.8, y0, cx + 0.8, y1, "#F3EEE4", 'opacity="0.7"')]
    out.append(_r(x0, y0, x1, y1, "none", 'stroke="#3B3530" stroke-width="0.8" rx="1"'))
    out.append(_r(x1 - 15, y1 - 14, x1 - 7, y1 - 6, "#6A5E55", 'stroke="#3B3530" stroke-width="0.5"'))
    return out


def tree(cx: float, cy: float, r: float) -> list[str]:
    return [f'<circle cx="{cx + 3:.1f}" cy="{-(cy - 3):.1f}" r="{r:.1f}" fill="#000" opacity="0.15"/>',
            f'<circle cx="{cx:.1f}" cy="{-cy:.1f}" r="{r:.1f}" fill="{TREE}"/>',
            f'<circle cx="{cx - r * 0.25:.1f}" cy="{-(cy + r * 0.25):.1f}" r="{r * 0.55:.1f}" fill="{TREE_HI}"/>']


def _lot() -> list[str]:
    x0, y0, x1, y1 = LOT
    out = [_r(*LOT, LANE)]
    xs = [x0 + 6 + i * STALL_W for i in range(int((x1 - x0 - 12) // STALL_W) + 1)]
    for x in xs:                                              # vạch ô đỗ hàng dưới
        out.append(_r(x - 1, y0 + 6, x + 1, y0 + 6 + STALL_D, PAINT))
    out.append(_r(xs[0], y0 + 6 + STALL_D - 1, xs[-1], y0 + 6 + STALL_D + 1, PAINT))
    out.append(_t((x0 + x1) / 2, y1 - 22, "P", 30, PAINT, 700, extra='opacity="0.9"'))
    out.append(_t((x0 + x1) / 2, y1 - 48, "BÃI ĐỖ XE", 10, PAINT, 700, extra='letter-spacing="1"'))
    return out


def _sign(cx: float, cy: float) -> list[str]:
    """Biển khu dân cư: biểu tượng ngôi nhà + chữ."""
    out = [_r(cx - 74, cy - 70, cx + 74, cy + 70, "#FAFAF8", 'rx="10" stroke="#282828" stroke-width="1.5"')]
    hx, hy = cx, cy + 22                                      # ngôi nhà biểu tượng
    out.append(f'<path d="M{hx - 38:.1f} {-(hy + 4):.1f}L{hx:.1f} {-(hy + 38):.1f}L{hx + 38:.1f} {-(hy + 4):.1f}Z" '
               f'fill="#C2643F" stroke="#282828" stroke-width="1.5" stroke-linejoin="round"/>')
    out.append(_r(hx - 28, hy - 26, hx + 28, hy + 4, "#F2E6D0", 'stroke="#282828" stroke-width="1.5"'))
    out.append(_r(hx - 8, hy - 26, hx + 8, hy - 6, "#6A5E55"))
    out.append(_r(hx + 13, hy - 14, hx + 23, hy - 4, "#8FB8D8", 'stroke="#282828" stroke-width="0.8"'))
    out.append(_r(hx - 23, hy - 14, hx - 13, hy - 4, "#8FB8D8", 'stroke="#282828" stroke-width="0.8"'))
    out.append(_t(cx, cy - 26, "KHU DÂN CƯ", 21, "#1E1E1E", 700))
    out.append(_t(cx, cy - 47, "residential area", 9, "#5A5650", 600, extra='letter-spacing="0.6"'))
    return out


def _residential(bleed: float) -> str:
    dx, dy = RES_SHIFT
    return f'<g transform="translate({dx},{-dy})">{"".join(_residential_local(bleed))}</g>'


def _residential_local(bleed: float) -> list[str]:
    x0, y0, x1, y1 = RES_X0, RES_YB - bleed, RES_XR + bleed, RES_Y1
    out = [_r(x0, y0, x1, y1, RES_GROUND)]
    # hàng rào cây xanh ở mép trên và mép trái, chừa cổng cho 2 nhánh đường chính
    e = G.EDGE
    out += [_r(x0, y1 - HEDGE, H - e, y1, HEDGE_C), _r(H + e, y1 - HEDGE, x1, y1, HEDGE_C),
            _r(x0, y0, x0 + HEDGE, -T - e, HEDGE_C), _r(x0, -T + e, x0 + HEDGE, y1, HEDGE_C)]
    # 10/11: bỏ 4 cột cổng: vỉa hè vẽ sau che mất nửa, in ra thành vết chữ L trắng lạc ở 4 góc khu dân cư.
    # đường nội bộ: cổng J4 (trên) và cổng J5 (trái) dẫn vào bãi đỗ
    lx0, ly0, lx1, ly1 = LOT
    out += [_r(H - e, ly1, H + e, y1, SIDEWALK), _r(x0, -T - e, lx0, -T + e, SIDEWALK),
            _r(lx0 - G.WALK, ly0 - G.WALK, lx1 + G.WALK, ly1 + G.WALK, SIDEWALK)]
    out += [_r(H - LANE_HALF, ly1, H + LANE_HALF, y1, LANE), _r(x0, -T - LANE_HALF, lx0, -T + LANE_HALF, LANE)]
    out += _lot()
    # Vạch tim của 2 đường vào bãi đỗ vẽ trong sheet_svg() cùng một nhịp với đường chính (_through_dashes);
    # trước 10/11 vẽ riêng ở đây nên lệch nhịp, mất hẳn 1 vạch ở chỗ nối đường J5 → bãi đỗ.
    # nhà và cây
    homes = [(100, -405, 74, 60, "do", True), (180, -408, 58, 66, "xam", False),
             (412, -404, 60, 64, "cat", False), (487, -408, 70, 58, "gach", True), (560, -402, 50, 64, "kem", False),
             (98, -806, 80, 64, "xam", True), (192, -810, 66, 72, "do", False), (318, -804, 92, 62, "kem", True),
             (420, -810, 64, 72, "gach", False), (532, -804, 78, 62, "cat", True)]
    for cx, cy, w, d, roof, rx in homes:
        out += house(cx, cy, w, d, roof, rx)
    trees = [(86, -492, 15), (146, -500, 13), (205, -486, 14), (398, -496, 14), (466, -502, 16), (548, -490, 13),
             (82, -702, 16), (132, -706, 13), (178, -702, 15), (256, -760, 14), (472, -760, 12), (150, -878, 9),
             (372, -876, 10), (580, -876, 9)]
    for cx, cy, r in trees:
        out += tree(cx, cy, r)
    out += _sign(516, -630)
    return out


# ------------------------------------------------------------------ nhà ở các ô cỏ trống (Bảo Lâm 08/11)
BLOCKS = [(-900, 376, -676, 600), (-524, 376, -76, 600), (76, 376, 524, 600), (676, 376, 900, 600),
          (-900, -224, -676, 224), (-524, -224, -76, 224), (76, -224, 524, 224), (676, -40, 900, 224),
          (-900, -600, -676, -376), (-524, -600, -76, -376), (76, -600, 340, -376)]
CORNER = 62.0          # chừa góc ô (cạnh ngã tư) để dán module đèn
BLOCK_M = 14.0         # cách vỉa hè
EDGE_M = 24.0          # cách mép bạt (gấp viền 20 mm)
PITCH_X, PITCH_Y = 84.0, 78.0
ROOF_CYCLE = ("do", "xam", "kem", "gach", "cat", "xam", "do", "cat", "kem", "gach", "xam")


def _keep_out() -> list[G.Rect]:
    """Vùng không vẽ nhà: ô thiết bị, nhãn nút, lối dây nguồn sang J3, chữ tên đội, khu dân cư."""
    out = [(x0 - 8, y0 - 8, x1 + 8, y1 + 8) for _, (x0, y0, x1, y1) in pads_world()]
    for n in NODES:
        cx, cy = to_world(n, G.LABEL_U, G.LABEL_V)
        out.append((cx - 64, cy - 28, cx + 64, cy + 28))
    # lối dây nguồn B → J3 dọc mép sau (dán băng keo). Lối dọc hub → hàng sau cũ đã bỏ (10/11).
    py = usb_port("J1")[1]
    out.append((POWER_X - 22, py - 16, usb_port("J3")[0] + 20, py + 16))
    out += [(XL, YB, XL + 210, YB + 48), (RES[0] - 10, RES[1], RES[2], RES[3] + 10)]
    return out


def _hit(a: G.Rect, b: G.Rect) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _town() -> list[str]:
    keep = _keep_out()
    out, k = [], 0
    for bx0, by0, bx1, by1 in BLOCKS:
        mx0 = EDGE_M if bx0 <= XL else BLOCK_M
        mx1 = EDGE_M if bx1 >= XR else BLOCK_M
        my0 = EDGE_M if by0 <= YB else BLOCK_M
        my1 = EDGE_M if by1 >= YT else BLOCK_M
        ix0, iy0, ix1, iy1 = bx0 + mx0, by0 + my0, bx1 - mx1, by1 - my1
        corners = [(cx0, cy0, cx0 + CORNER, cy0 + CORNER) for (px, py), cx0, cy0 in
                   (((bx0, by0), bx0, by0), ((bx1, by0), bx1 - CORNER, by0),
                    ((bx0, by1), bx0, by1 - CORNER), ((bx1, by1), bx1 - CORNER, by1 - CORNER))
                   if any(math.dist((px, py), WORLD[n]) < 120 for n in NODES)]   # chỉ góc sát ngã tư
        nx = max(1, int((ix1 - ix0) // PITCH_X))
        ny = max(1, int((iy1 - iy0) // PITCH_Y))
        sx, sy = (ix1 - ix0) / nx, (iy1 - iy0) / ny
        for j in range(ny):
            for i in range(nx):
                cx, cy = ix0 + (i + 0.5) * sx, iy0 + (j + 0.5) * sy
                k += 1
                w, d = 54 + (k * 7) % 18, 48 + (k * 5) % 14
                rect = (cx - w / 2 - 5, cy - d / 2 - 5, cx + w / 2 + 5, cy + d / 2 + 5)
                if not any(_hit(rect, q) for q in keep + corners):
                    out += house(cx, cy, w, d, ROOF_CYCLE[k % len(ROOF_CYCLE)], k % 3 != 0)
                    continue
                r = 11 + k % 5                                   # không vừa nhà thì thử 1 cây
                tr = (cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4)
                if not any(_hit(tr, q) for q in keep + corners):
                    out += tree(cx, cy, r)
    return out


# ------------------------------------------------------------------ cả tấm
LOT_WORLD = (LOT[0] + RES_SHIFT[0], LOT[1] + RES_SHIFT[1], LOT[2] + RES_SHIFT[0], LOT[3] + RES_SHIFT[1])


def _through_dashes() -> list[str]:
    """Vạch tim cả tấm, vẽ SAU khu dân cư. Đường J5 → Đông và J3 → Nam chạy liền tới mép bãi đỗ (1 nhịp)."""
    out = []
    for ax, c, a, b, _, _ in ROADS:
        if ax == "x" and c == -H:
            b = LOT_WORLD[0]
        if ax == "y" and c == T:
            a = LOT_WORLD[3]
        out += _dashes(ax, c, a, b)
    return out


def sheet_svg(bleed: bool = True, css_width: str | None = None) -> str:
    b = G.BLEED if bleed else 0.0
    w, h = SHEET_W + 2 * b, SHEET_H + 2 * b
    parts = [_r(-w / 2, -h / 2, w / 2, h / 2, GRASS), *_roads(b), _residential(b)]
    parts += _through_dashes()
    for n in NODES:
        x, y = WORLD[n]
        parts.append(f'<g transform="translate({x},{-y})">{"".join(_junction(n))}</g>')
    # 08/11 (Hiển): không trụ (đèn dán thẳng lên bạt) nên bỏ dấu "TRỤ"; bỏ cả nét tím tuyến cáp USB.
    # _poles() và _trunk() giữ lại để vẽ hình hướng dẫn lắp nếu cần.
    parts += _town() + _pads() + _labels() + _team()
    size = (f'style="width:{css_width};height:auto;display:block"' if css_width
            else f'width="{w:.0f}mm" height="{h:.0f}mm"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" {size} viewBox="{-w / 2} {-h / 2} {w} {h}" '
            f'font-family="{FONT}">{"".join(parts)}</svg>')


def checks() -> list[tuple[str, bool, str]]:
    """Kiểm nhanh: ô thiết bị không chồng nhau, không lấn đường/khu dân cư, còn trong bạt; dài cáp USB J5."""
    out = []
    pads = pads_world()
    road_rects = []
    for ax, c, a, b, _, _ in ROADS:
        road_rects.append((a, c - G.EDGE, b, c + G.EDGE) if ax == "x" else (c - G.EDGE, a, c + G.EDGE, b))

    def hit(p: G.Rect, q: G.Rect) -> bool:
        return p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]

    for name, r in pads:
        inside = XL + 10 <= r[0] and r[2] <= XR - 10 and YB + 10 <= r[1] and r[3] <= YT - 10
        clash = [n for n, q in pads if n != name and hit(r, q)] + (["đường"] if any(hit(r, q) for q in road_rects) else [])
        clash += ["khu dân cư"] if hit(r, RES) else []
        out.append((f"{name}", inside and not clash, f"trong bạt={inside}, chồng={clash or 'không'}"))
    for name, _, nodes in POWER_PADS:
        longest = max(power_wire_len(n) for n in nodes)
        drop = 2 * longest / 1000 * CAT5E_OHM_PER_M / 2 * BOARD_PEAK_A     # đi + về, 2 sợi song song mỗi cực
        out.append((f"Dây {name} xa nhất (ước tính)", drop <= MAX_DROP_V,
                    f"{longest:.0f} mm, sụt ≈ {drop:.2f} V ở {BOARD_PEAK_A} A (cần ≤ {MAX_DROP_V} V)"))
    for name, r in pads:
        lx, ly = pad_label_pos(r)
        gap = YT - abs(ly) - PAD_LABEL_SIZE / 2
        out.append((f"Chữ {name} cách mép bạt", gap >= EDGE_M, f"{gap:.0f} mm (cần ≥ {EDGE_M:.0f})"))
    return out
