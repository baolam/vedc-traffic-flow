"""Hình học sa bàn in: 1 tấm bạt 1200 × 1200 mm (cuộn lại được), 4 ngã tư J1 J2 (hàng trên) / J3 J4 (hàng dưới).
Đơn vị mm.

Từ 05/11 (chung kết): lưới 2×2 khớp topology four_intersection_v1. Bạt trải lên mặt bàn cứng; trụ dán thẳng xuống bạt
bằng 2 ke góc + băng keo 2 mặt, không đế MDF (như bán kết, Hiển 05/11).
Bản đơn giản (Hiển, 05/11): trên bạt chỉ có ESP32 (trên đế ra chân), Pi 5, cụm đèn và xe mô hình; video đưa vào Pi.
Mỗi ESP32 lấy nguồn + log qua 1 cáp USB từ hub có nguồn riêng ở giữa mép trước; không còn mạch nguồn, X1, dây P. Mép Nam (y âm) là phía khán giả. Gốc tọa độ thế giới ở tâm bạt.

Bố trí cục bộ chung cho cả 4 nút theo hai trục (u, v): u = x × INWARD_X[nút], v = y × INWARD_Y[nút], với (x, y) là
tọa độ quanh tâm ngã tư; u, v dương là hướng vào tâm bạt. Hàng dưới (J3, J4) có bố trí y như bạt bán kết 1200 × 600;
hàng trên (J1, J2) là ảnh gương qua trục ngang. Một Rect là (u0, v0, u1, v1).

Mặt đường, vạch và trụ lấy từ bo_tri.py, nên trụ, cụm đèn và firmware không đổi.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

VEDC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VEDC / "thiet_ke_bao_cao" / "4.4_hinh_minh_hoa" / "blender"))
import bo_tri as L  # noqa: E402

# ------------------------------------------------------------------ khổ bạt
TILE = 600.0                    # cạnh phần bạt của mỗi ngã tư
HALF = TILE / 2
SHEET_W, SHEET_H = 2 * TILE, 2 * TILE
BLEED = 20.0                    # tràn lề mỗi cạnh trong file in; tiệm gấp viền 20 mm, đội có thể bấm khoen góc
FOAM_T = L.BOARD_T              # độ dày bạt (mm), dùng cho cảnh Blender

DRAFT = False                   # 05/11: Hiển chốt không đo; bố trí như bán kết, ô xám chỉ là dấu đặt (True = in chữ BẢN NHÁP)

NODES = ("J1", "J2", "J3", "J4")
WORLD = {"J1": (-HALF, HALF), "J2": (HALF, HALF), "J3": (-HALF, -HALF), "J4": (HALF, -HALF)}
INWARD_X = {n: (1 if WORLD[n][0] < 0 else -1) for n in NODES}
INWARD_Y = {n: (1 if WORLD[n][1] < 0 else -1) for n in NODES}
WORLD_X = {n: WORLD[n][0] for n in NODES}
WORLD_Y = {n: WORLD[n][1] for n in NODES}
INWARD = INWARD_X                # tên cũ
PI_NODE = "J4"

# ------------------------------------------------------------------ mặt đường (giữ như bo_tri.py)
ROAD_HALF = L.ROAD_W / 2                 # 60
LANE_W = L.LANE_W
WALK = L.SIDEWALK_W                      # 16
EDGE = ROAD_HALF + WALK                  # 76: mép ngoài vỉa hè
CROSSWALK_D = L.CROSSWALK_D
STOP_DIST = L.stop_dist()                # 98: tâm ngã tư tới vạch dừng
ZONE = ROAD_HALF + CROSSWALK_D + 4       # 94: vùng ngã tư không vẽ vạch tim
DASH, GAP = 30.0, 20.0
CENTER_LINE_W, STOP_LINE_W, ZEBRA_W = 3.0, 4.0, 7.0

# ------------------------------------------------------------------ thiết bị (ngang x, dọc y, cao), mm


@dataclass(frozen=True)
class Device:
    name: str
    w: float
    d: float
    h: float
    source: str


ESP32 = Device("ESP32-DevKitC-32U", 27.9, 54.4, 13.0, "Espressif DevKitC V4: 54,4 × 27,9 mm")
EXPANSION_BOARD = Device("Đế ra chân ESP32 38P", 60.0, 68.0, 20.0,
                         "ước tính; ô in chỉ là dấu đặt, lệch vài mm không sao")
USB_HUB = Device("Hub USB 4 cổng có nguồn riêng", 100.0, 30.0, 20.0, "ước tính; ô in chỉ là dấu đặt")
USB_SHORT, USB_LONG = 1000.0, 2000.0     # cáp USB cho J3/J4 và J1/J2
CAT5E_STOCK = 2 * 1000.0 + 2700.0          # W1, W2 đã cắt + phần dư cuộn 5 m (ƯỚC TÍNH ~2,7 m: đo lại)
USB_PLUG = 35.0                          # đầu micro-USB + đoạn cáp uốn, nhô khỏi mép ESP32
PI_CASE = Device("Raspberry Pi 5 trong vỏ ABS có quạt", 95.0, 65.0, 32.0,
                 "board 85 × 56 mm (RP-008347-DS-1); vỏ: số của bạt bán kết, đã lắp vừa")
POLE = Device("Trụ nhôm định hình 20 × 20", 20.0, 20.0, 200.0, "icdayroi: thanh 20 cm")
BRACKET = Device("Ke góc 20 × 20 (gang)", 17.0, 20.0, 20.0,
                 "thường gặp 20 × 20 × 17 mm; icdayroi không ghi, đặt ke thật để lấy dấu lỗ")
SIGNAL = Device("Mạch LED giao thông 5 V", 21.0, 11.0, 56.0, "icdayroi: 56 × 21 × 11 mm, LED 8 mm, 25 g")
CORE = 20.0                              # lõi cụm đèn: nhôm 20 × 20 dài 100 mm
TAPE_T = 1.0                             # băng keo 2 mặt
PAD_MARGIN = 6.0                         # ô in trên decal rộng hơn thiết bị mỗi bên

# ------------------------------------------------------------------ vị trí theo (u, y)
POLE_U, POLE_V = L.POLE_OFF, L.POLE_OFF                  # 100, 100 như bo_tri.py
BOLT_FROM_FACE = 12.0                                    # tâm lỗ ke cách mặt trụ (lấy dấu theo ke thật)
BB_U = (EDGE + HALF) / 2                                 # 188: tâm ô cỏ trong–ngoài theo u
EB_FRONT_GAP = 45.0                                      # mép ngoài đế ra chân tới mép bạt
EB_V0 = -HALF + EB_FRONT_GAP
HUB_U, HUB_V = HALF, -HALF + 75.0                        # hub nằm giữa mép trước, trên đường ranh J3 | J4
CABLE_U, CABLE_V = HALF - 30.0, -100.0                   # chỗ cáp W (lên trụ) rời đế ra chân
PI_U, PI_V = -(EDGE + HALF) / 2, -(EDGE + HALF) / 2      # J4: ô ngoài–ngoài (góc trước-phải)
LABEL_U, LABEL_V = -(EDGE + 52.0), EDGE + 40.0           # nhãn nút ở ô ngoài–trong
ARM_LEN = L.arm_len()                                    # 141: trục trụ tới tâm ngã tư
ARM_BAR = 200.0                                          # cần đèn là thanh 20 cm, phần thừa nằm sau trụ
CLUSTER_H = L.SIGNAL_H                                   # tâm cụm đèn 112 mm
ARM_H = L.SIGNAL_ARM_H                                   # tâm cần 160 mm


Rect = tuple[float, float, float, float]                 # u0, y0, u1, y1


def vn(v: float, nd: int | None = None) -> str:
    """Số kiểu Việt: dấu phẩy thập phân; nd=None thì bỏ số 0 thừa."""
    s = f"{v:.{nd}f}" if nd is not None else f"{v:g}"
    return s.replace(".", ",")


def eb_rect() -> Rect:
    w, d = EXPANSION_BOARD.w, EXPANSION_BOARD.d
    return BB_U - w / 2, EB_V0, BB_U + w / 2, EB_V0 + d


def esp32_rect() -> Rect:
    """ESP32 nằm giữa đế ra chân, cổng USB quay ra mép bạt (v âm)."""
    v0 = eb_rect()[1] + (EXPANSION_BOARD.d - ESP32.d) / 2
    return BB_U - ESP32.w / 2, v0, BB_U + ESP32.w / 2, v0 + ESP32.d


def pi_rect() -> Rect:
    return PI_U - PI_CASE.w / 2, PI_V - PI_CASE.d / 2, PI_U + PI_CASE.w / 2, PI_V + PI_CASE.d / 2


def hub_rect() -> Rect:
    """Theo (u, v) của J3: tâm u = HALF nên hub nằm giữa ranh J3 | J4."""
    return (HUB_U - USB_HUB.w / 2, HUB_V - USB_HUB.d / 2, HUB_U + USB_HUB.w / 2, HUB_V + USB_HUB.d / 2)


def pole_rect() -> Rect:
    return POLE_U - POLE.w / 2, POLE_V - POLE.d / 2, POLE_U + POLE.w / 2, POLE_V + POLE.d / 2


def bracket_rects() -> list[Rect]:
    """2 ke chân trụ ở mặt hướng ra ngoài (v lớn, u lớn): phía đối diện với cần đèn, chịu kéo khi trụ nghiêng."""
    pu0, py0, pu1, py1 = pole_rect()
    return [(POLE_U - BRACKET.w / 2, py1, POLE_U + BRACKET.w / 2, py1 + BRACKET.d),
            (pu1, POLE_V - BRACKET.w / 2, pu1 + BRACKET.d, POLE_V + BRACKET.w / 2)]


def bolt_points() -> list[tuple[float, float]]:
    _, _, pu1, py1 = pole_rect()
    return [(POLE_U, py1 + BOLT_FROM_FACE), (pu1 + BOLT_FROM_FACE, POLE_V)]


def foot_rect() -> Rect:
    """Chân trụ + 2 ke dán thẳng xuống bạt (bao ngoài)."""
    rs = [pole_rect(), *bracket_rects()]
    return min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs)


def _grow(r: Rect) -> Rect:
    return r[0] - PAD_MARGIN, r[1] - PAD_MARGIN, r[2] + PAD_MARGIN, r[3] + PAD_MARGIN


def pads(node: str) -> list[tuple[str, Rect]]:
    """Ô in trên bạt: thiết bị + PAD_MARGIN mỗi bên, theo (u, v)."""
    out = [(f"ESP32 · {node}", _grow(eb_rect()))]
    if node == "J3":
        out.append(("HUB USB", _grow(hub_rect())))
    if node == PI_NODE:
        out.append(("AI BIÊN · PI 5", _grow(pi_rect())))
    return out


def to_local(node: str, u: float, v: float) -> tuple[float, float]:
    return u * INWARD_X[node], v * INWARD_Y[node]


def to_x(node: str, u: float) -> float:
    return u * INWARD_X[node]


def to_y(node: str, v: float) -> float:
    return v * INWARD_Y[node]


def rect_local(node: str, r: Rect) -> Rect:
    (a, b), (c, d) = to_local(node, r[0], r[1]), to_local(node, r[2], r[3])
    return min(a, c), min(b, d), max(a, c), max(b, d)


def rect_world(node: str, r: Rect) -> Rect:
    x0, y0, x1, y1 = rect_local(node, r)
    wx, wy = WORLD[node]
    return x0 + wx, y0 + wy, x1 + wx, y1 + wy


# ------------------------------------------------------------------ vạch tim


def _dashes_world(centres) -> list[tuple[float, float]]:
    """Vạch tim dọc một đường dài cả bạt, bỏ vùng ngã tư quanh mọi tâm trong `centres`."""
    out, s = [], -TILE + 10.0
    while s + DASH <= TILE - 10.0:
        if all(abs(s - c) >= ZONE and abs(s + DASH - c) >= ZONE and not (s < c < s + DASH) for c in centres):
            out.append((s, s + DASH))
        s += DASH + GAP
    return out


def ew_dashes_world() -> list[tuple[float, float]]:
    return _dashes_world(sorted(set(WORLD_X.values())))


def ns_dashes_world() -> list[tuple[float, float]]:
    return _dashes_world(sorted(set(WORLD_Y.values())))


# ------------------------------------------------------------------ kiểm khớp


@dataclass(frozen=True)
class Check:
    item: str
    rule: str
    value: str
    ok: bool


def _inside(r: Rect, outer: Rect, margin: float) -> float:
    """Khoảng hở nhỏ nhất từ r tới mép trong của outer (âm là lấn ra ngoài)."""
    return min(r[0] - outer[0], r[1] - outer[1], outer[2] - r[2], outer[3] - r[3]) - margin


def _gap(a: Rect, b: Rect) -> float:
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    if dx == 0 and dy == 0:
        return -1.0
    return math.hypot(dx, dy) if dx and dy else max(dx, dy)


def _circle_rect(u: float, y: float, d: float) -> Rect:
    return u - d / 2, y - d / 2, u + d / 2, y + d / 2


BLOCK_IN_OUT: Rect = (EDGE, -HALF, HALF, -EDGE)         # ô cỏ trong–ngoài (u, v)
BLOCK_IN_IN: Rect = (EDGE, EDGE, HALF, HALF)
BLOCK_OUT_OUT: Rect = (-HALF, -HALF, -EDGE, -EDGE)
SLACK = 1.3


def _usb_port_world(node: str) -> tuple[float, float]:
    """Đầu cổng USB của ESP32 (mép hướng ra mép bạt), tọa độ thế giới."""
    e = esp32_rect()
    x, y = to_local(node, (e[0] + e[2]) / 2, e[1])
    return x + WORLD[node][0], y + WORLD[node][1]


def usb_path_world(node: str) -> list[tuple[float, float]]:
    """Cáp USB hub → ESP32: ra x = 0 (giữa 4 chân trụ), chạy dọc, rồi rẽ sang cổng USB của nút."""
    hx0, hy0, hx1, hy1 = rect_world("J3", hub_rect())
    px, py = _usb_port_world(node)
    start = (0.0, hy1 if py > 0 else hy0)
    return [start, (0.0, py), (px, py)]


def _path_len(p) -> float:
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))


def cable_lengths() -> dict[str, float]:
    """Chiều dài dây ước tính (mm), dán sát mặt bạt, đoạn trên mặt bạt cộng 30 % độ chùng."""
    ground = math.dist((POLE_U, POLE_V), (CABLE_U, CABLE_V)) * SLACK
    core_top = ARM_H - CORE / 2                               # đáy cần, nơi lõi cụm đèn treo
    w = (core_top - (CLUSTER_H + SIGNAL.h / 2) + 20.0)        # từ đầu module lên cần
    w += ARM_LEN + ARM_H + 20.0 + ground + 20.0 + 100.0
    usb = {f"USB_{n}": _path_len(usb_path_world(n)) * SLACK + 100.0 for n in NODES}
    return {"W": w, **usb}


def checks() -> list[Check]:
    """Kiểm theo bố trí cục bộ (u, v), đúng cho cả 4 nút vì cùng một bố trí; test_hinh_hoc kiểm cấp thế giới."""
    out: list[Check] = []

    def add(item: str, rule: str, value: float, need: float, unit: str = "mm") -> None:
        out.append(Check(item, rule, f"{vn(value, 1 if abs(value) < 10 else 0)} {unit}", value >= need))

    cable = _circle_rect(CABLE_U, CABLE_V, 12.0)
    add("Đế ra chân + ESP32-32U (ô trong–ngoài)", "cách vỉa hè, mép bạt ≥ 10 mm",
        _inside(eb_rect(), BLOCK_IN_OUT, 0), 10)
    add("Đầu cáp USB của ESP32", f"nhô {USB_PLUG:.0f} mm, còn trong mép bạt",
        esp32_rect()[1] - (-HALF) - USB_PLUG, 0)
    add("Pi 5 trong vỏ (J4, ô ngoài–ngoài)", "cách vỉa hè, mép bạt ≥ 10 mm", _inside(pi_rect(), BLOCK_OUT_OUT, 0), 10)
    hub = hub_rect()
    add("Hub USB giữa mép trước", "cách mép bạt và đế ra chân J3/J4 ≥ 10 mm",
        min(hub[1] - (-HALF), _gap(hub, (2 * HALF - eb_rect()[2], eb_rect()[1], 2 * HALF - eb_rect()[0], eb_rect()[3])),
            _gap(hub, eb_rect())), 10)
    add("Chân trụ + 2 ke dán thẳng xuống bạt", "nằm trên ô cỏ trong–trong, cách vỉa hè, mép ô ≥ 5 mm",
        _inside(foot_rect(), BLOCK_IN_IN, 0), 5)
    add("Cáp W rời đế ra chân", "cách ô ESP32 ≥ 10 mm, còn trong ô",
        min(_gap(cable, pads("J3")[0][1]), HALF - CABLE_U - 6.0), 10)
    arm_tail = (ARM_BAR - ARM_LEN) / math.sqrt(2)
    add("Đuôi cần đèn thừa sau trụ", f"thanh {ARM_BAR:.0f} mm, dài {ARM_LEN:.0f} mm tới tâm; còn trong ô",
        HALF - (POLE_U + arm_tail), 0)
    cluster = CORE + 2 * (TAPE_T + SIGNAL.d)
    add("Cụm đèn 4 mặt treo giữa ngã tư", f"rộng {cluster:.0f} mm ≤ lòng ngã tư {L.ROAD_W:.0f} mm",
        L.ROAD_W - cluster, 0)
    add("4 module 21 mm quanh lõi 20 mm", "dán băng keo 1 mm thì không chạm góc",
        (CORE / 2 + TAPE_T) - SIGNAL.w / 2, 0)
    core_bottom = ARM_H - CORE / 2 - 100.0
    add("Đáy lõi cụm đèn (thanh 10 cm)", "cao hơn mặt đường", core_bottom, 20)
    cab = cable_lengths()
    add("Cáp W1–W4 (cắt 1,0 m mỗi sợi)", f"ước tính {cab['W']:.0f} mm", 1000 - cab["W"], 50)
    add("CAT5e cần (W1–W4)", f"4000 mm ≤ tồn kho ({CAT5E_STOCK:.0f} mm, ước tính)", CAT5E_STOCK - 4000.0, 0)
    add("Cáp USB J3, J4 (mua 1 m)", f"ước tính {cab['USB_J3']:.0f} mm", USB_SHORT - cab["USB_J3"], 50)
    add("Cáp USB J1, J2 (mua 2 m)", f"ước tính {cab['USB_J1']:.0f} mm", USB_LONG - cab["USB_J1"], 50)
    return out


if __name__ == "__main__":
    for c in checks():
        print(("ĐẠT " if c.ok else "LỖI ") + f"{c.item}: {c.rule} → {c.value}")
    print("vạch EW:", ew_dashes_world())
    print("vạch NS:", ns_dashes_world())
    print("dây:", {k: round(v) for k, v in cable_lengths().items()})
