"""Bố trí sa bàn 5 nút (bạt Hiflex 1800 × 1200, nằm ngang) cho cảnh Blender. Đơn vị mm, gốc ở tâm bạt.

Trục x: Tây → Đông (cạnh dài). Trục y: Nam → Bắc; mép Nam (y = -600) là phía khán giả. Xe chạy bên phải.

    J1 ── J2 ── J3          hàng sau   (y = +300)
    │      │      │
    J4 ── J5   [khu dân cư] hàng trước (y = -300); nhánh Đông J5 và nhánh Nam J3 vào bãi đỗ xe

NGUỒN SỐ ĐO: in_sa_ban/_nguon/ve_tam_5nut.py (V5) và hinh_hoc.py (G), bản in ngày 10/11. Hằng số được CHÉP
sang đây (không import) để Blender chạy được độc lập; `kiem_bo_tri_5nut.py` import code bản in và so từng số.
Muốn đổi kích thước thì sửa code bản in trước, rồi sửa ở đây cho tới khi phép kiểm ĐẠT.

Module này chỉ dùng thư viện chuẩn: Blender và Python hệ thống đều import được.

Những chỗ là GIẢ ĐỊNH của cảnh 3D (bản in không ghi):
  - Module đèn nằm phẳng trên bạt, mặt LED ngửa lên, ở góc cỏ phía tay phải của luồng xe tới, sát vỉa hè
    (`light_pose`). Bản in chỉ nói "4 góc cỏ sát ngã tư", không chốt góc nào cho hướng nào.
  - Nút dừng khẩn đặt cạnh đế ESP32, phía trong ô (`button_xy`).
  - Kích thước xe 75 × 31 mm lấy từ linh_kien_3d.build_car (xe 1:64), chưa đo xe thật của đội.
"""
from __future__ import annotations

import math

# ------------------------------------------------------------------ khổ bạt (V5.SHEET_W/H, G.BLEED)
TILE = 600.0                       # G.TILE
HALF = TILE / 2                    # G.HALF
SHEET_W, SHEET_H = 3 * TILE, 2 * TILE   # V5.SHEET_W, V5.SHEET_H = 1800 × 1200
XL, XR, YB, YT = -SHEET_W / 2, SHEET_W / 2, -SHEET_H / 2, SHEET_H / 2
BOARD_T = 1.0                      # bạt Hiflex ~1 mm (G.FOAM_T)

# ------------------------------------------------------------------ nút (V5.WORLD, V5.INWARD_X/Y, V5.PI_NODE)
NODES = ("J1", "J2", "J3", "J4", "J5")
JUNCTIONS = {"J1": (-TILE, HALF), "J2": (0.0, HALF), "J3": (TILE, HALF),
             "J4": (-TILE, -HALF), "J5": (0.0, -HALF)}
INWARD_X = {"J1": 1, "J4": 1, "J2": -1, "J5": -1, "J3": -1}
INWARD_Y = {"J1": -1, "J2": -1, "J3": -1, "J4": 1, "J5": 1}
PI_NODE = "J5"
# topology tabletop_5nut_v1 đặt gốc ở góc Tây-Nam của bạt: (x, y)_topo = (x, y)_bạt + TOPO_OFFSET
TOPO_OFFSET = (SHEET_W / 2, SHEET_H / 2)

# ------------------------------------------------------------------ mặt đường (G, lấy từ bo_tri.py bản 2 nút)
ROAD_W = 120.0                     # 2 × G.ROAD_HALF
ROAD_HALF = ROAD_W / 2
LANE_W = ROAD_W / 2                # G.LANE_W
SIDEWALK_W = 16.0                  # G.WALK
EDGE = ROAD_HALF + SIDEWALK_W      # G.EDGE = 76
CROSSWALK_D = 30.0                 # G.CROSSWALK_D
STOP_GAP = 8.0
STOP_DIST = ROAD_HALF + CROSSWALK_D + STOP_GAP   # G.STOP_DIST = 98

# ------------------------------------------------------------------ khu dân cư (V5.RES, V5.LOT_WORLD, V5.ROADS)
RES = (340.0, -600.0, 900.0, -40.0)            # x0, y0, x1, y1 (ô trước-phải)
LOT = (500.0, -420.0, 720.0, -240.0)           # bãi đỗ xe (thế giới)
STALL_W, STALL_D = 44.0, 85.0                  # V5.STALL_W/D
STALL_X0 = LOT[0] + 6.0                        # vạch ô đỗ đầu tiên (V5._lot)
STALL_Y0 = LOT[1] + 6.0                        # hàng ô đỗ ở mép Nam bãi
# Đường chính: (trục, tọa độ tim, đầu a, đầu b). Trục "x" = đường chạy theo x ở y = tọa độ tim.
ROADS = [("x", HALF, XL, XR), ("x", -HALF, XL, RES[0]),
         ("y", -TILE, YB, YT), ("y", 0.0, YB, YT), ("y", TILE, RES[3], YT)]
# Đường nội bộ khu dân cư (rộng như đường chính, V5.LANE_HALF): nối cổng tới mép bãi đỗ
RES_LANES = [("x", -HALF, RES[0], LOT[0]),     # nhánh Đông J5 → bãi đỗ
             ("y", TILE, LOT[3], RES[3])]      # nhánh Nam J3 → bãi đỗ

# ------------------------------------------------------------------ thiết bị (G, hệ cục bộ u, v của mỗi nút)
EB_W, EB_D = 60.0, 68.0                        # G.EXPANSION_BOARD
ESP_W, ESP_D = 27.9, 54.4                      # G.ESP32 (DevKitC V4)
PI_W, PI_D = 95.0, 65.0                        # G.PI_CASE
BB_U = (EDGE + HALF) / 2                       # G.BB_U = 188
EB_V0 = -HALF + 45.0                           # G.EB_V0 = -255
PI_UV = (-(EDGE + HALF) / 2, -(EDGE + HALF) / 2)   # G.PI_U, G.PI_V
LABEL_UV = (-(EDGE + 52.0), EDGE + 40.0)       # G.LABEL_U, G.LABEL_V (nhãn "Jn" in trên bạt)
LABEL_HALF = (32.0, 20.0)                      # V5._labels: khung 64 × 40
PAD_MARGIN = 6.0                               # G.PAD_MARGIN
POWER_W, POWER_D, POWER_X, POWER_Y = 72.0, 36.0, -300.0, 528.0   # V5.POWER_*
POWER_PADS = {"A": ((POWER_X - POWER_W / 2, -POWER_Y - POWER_D / 2, POWER_X + POWER_W / 2, -POWER_Y + POWER_D / 2),
                    ("J4", "J5")),
              "B": ((POWER_X - POWER_W / 2, POWER_Y - POWER_D / 2, POWER_X + POWER_W / 2, POWER_Y + POWER_D / 2),
                    ("J1", "J2", "J3"))}

# ------------------------------------------------------------------ đèn, nút, xe (giả định cảnh 3D, xem đầu file)
SIGNAL_W, SIGNAL_L, SIGNAL_T = 21.0, 56.0, 11.0     # G.SIGNAL: module 56 × 21 × 11 mm
LIGHT_SIDE = EDGE + 0.5 + SIGNAL_W / 2              # tâm module cách tim đường (sát vỉa hè)
LIGHT_UP = EDGE + 4.0 + SIGNAL_L / 2                # tâm module cách tâm ngã tư về phía xe tới
BUTTON = 28.0                                       # linh_kien_3d.build_button: hộp 28 × 28
BUTTON_V = EB_V0 + EB_D + PAD_MARGIN + 6.0 + BUTTON / 2
CAR_L, CAR_W = 75.0, 31.0
ROI_LEN = 200.0                                     # như bo_tri.py: ~2 xe tính từ vạch dừng

Rect = tuple[float, float, float, float]

# Hướng tiếp cận như bo_tri.py: tên = phía xe đến; (dx, dy) = hướng xe chạy
APPROACHES = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0)}
FACE_AXIS = {"N": "NS", "S": "NS", "E": "EW", "W": "EW"}


def approach_id(node: str, appr: str) -> str:
    return f"{node}_{appr}_IN"


def to_world(node: str, u: float, v: float) -> tuple[float, float]:
    jx, jy = JUNCTIONS[node]
    return u * INWARD_X[node] + jx, v * INWARD_Y[node] + jy


def rect_world(node: str, r: Rect) -> Rect:
    (a, b), (c, d) = to_world(node, r[0], r[1]), to_world(node, r[2], r[3])
    return min(a, c), min(b, d), max(a, c), max(b, d)


def eb_rect_world(node: str) -> Rect:
    return rect_world(node, (BB_U - EB_W / 2, EB_V0, BB_U + EB_W / 2, EB_V0 + EB_D))


def esp_rect_world(node: str) -> Rect:
    v0 = EB_V0 + (EB_D - ESP_D) / 2
    return rect_world(node, (BB_U - ESP_W / 2, v0, BB_U + ESP_W / 2, v0 + ESP_D))


def esp_usb_dir(node: str) -> tuple[float, float]:
    """Cổng USB của ESP32 quay ra mép bạt gần nhất (v âm trong hệ cục bộ)."""
    return 0.0, -INWARD_Y[node]


def pi_rect_world() -> Rect:
    u, v = PI_UV
    return rect_world(PI_NODE, (u - PI_W / 2, v - PI_D / 2, u + PI_W / 2, v + PI_D / 2))


def label_rect_world(node: str) -> Rect:
    cx, cy = to_world(node, *LABEL_UV)
    return cx - LABEL_HALF[0], cy - LABEL_HALF[1], cx + LABEL_HALF[0], cy + LABEL_HALF[1]


def button_xy(node: str) -> tuple[float, float]:
    return to_world(node, BB_U, BUTTON_V)


def stop_dist() -> float:
    return STOP_DIST


def lane_center(node: str, appr: str) -> tuple[float, float]:
    """Tim làn vào (giao thông bên phải): xe từ Bắc đi làn phía Tây của đường, v.v."""
    jx, jy = JUNCTIONS[node]
    dx, dy = APPROACHES[appr]
    rx, ry = dy, -dx                                  # bên phải của hướng chạy
    return jx + rx * LANE_W / 2, jy + ry * LANE_W / 2


def arm_length(node: str, appr: str) -> float:
    """Chiều dài nhánh phía xe tới, từ tâm ngã tư: tới nút kề (lấy nửa), mép bạt hoặc mép bãi đỗ."""
    jx, jy = JUNCTIONS[node]
    dx, dy = APPROACHES[appr]
    ux, uy = -dx, -dy                                 # hướng ra xa ngã tư, ngược chiều xe chạy
    for other, (ox, oy) in JUNCTIONS.items():
        if other != node and (ox - jx) * ux + (oy - jy) * uy > 0 and (ox - jx) * uy - (oy - jy) * ux == 0:
            return math.hypot(ox - jx, oy - jy) / 2
    if (node, appr) == ("J5", "E"):
        return LOT[0] - jx
    if (node, appr) == ("J3", "S"):
        return jy - LOT[3]
    if ux:
        return (XR - jx) if ux > 0 else (jx - XL)
    return (YT - jy) if uy > 0 else (jy - YB)


def neighbour(node: str, appr: str) -> str | None:
    """Nút kề phía xe tới (xe trong ROI này đến từ nút đó), None nếu nhánh ra mép bạt hoặc khu dân cư."""
    jx, jy = JUNCTIONS[node]
    dx, dy = APPROACHES[appr]
    for other, (ox, oy) in JUNCTIONS.items():
        if other == node:
            continue
        if (ox - jx) * -dx + (oy - jy) * -dy > 0 and (ox - jx) * dy - (oy - jy) * dx == 0 \
                and math.hypot(ox - jx, oy - jy) == TILE:
            return other
    return None


def roi_rect(node: str, appr: str) -> list[tuple[float, float]]:
    """ROI (thế giới) của một hướng: làn vào, từ vạch dừng ra xa ROI_LEN, không quá nửa đoạn nối."""
    far = min(STOP_DIST + ROI_LEN, arm_length(node, appr))
    jx, jy = JUNCTIONS[node]
    a, b = {"N": ((jx - LANE_W, jy + STOP_DIST), (jx, jy + far)),
            "S": ((jx, jy - far), (jx + LANE_W, jy - STOP_DIST)),
            "E": ((jx + STOP_DIST, jy), (jx + far, jy + LANE_W)),
            "W": ((jx - far, jy - LANE_W), (jx - STOP_DIST, jy))}[appr]
    (x0, y0), (x1, y1) = a, b
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def car_pose(node: str, appr: str, dist: float) -> tuple[float, float, float]:
    """Tâm xe (x, y) và góc quay (độ) cho xe ở hướng appr, đầu xe cách vạch dừng `dist` (âm = đã vào ngã tư)."""
    dx, dy = APPROACHES[appr]
    cx, cy = lane_center(node, appr)
    back = STOP_DIST + dist + CAR_L / 2
    return cx - dx * back, cy - dy * back, math.degrees(math.atan2(dy, dx))


def light_pose(node: str, appr: str) -> tuple[float, float, float]:
    """Tâm module đèn cho luồng xe từ `appr` và hướng trục dài (độ, chiều xe chạy; đầu đỏ về phía ngã tư)."""
    jx, jy = JUNCTIONS[node]
    dx, dy = APPROACHES[appr]
    rx, ry = dy, -dx
    return (jx - dx * LIGHT_UP + rx * LIGHT_SIDE, jy - dy * LIGHT_UP + ry * LIGHT_SIDE,
            math.degrees(math.atan2(dy, dx)))


def light_rect(node: str, appr: str) -> Rect:
    x, y, yaw = light_pose(node, appr)
    lx, ly = (SIGNAL_L / 2, SIGNAL_W / 2) if APPROACHES[appr][1] == 0 else (SIGNAL_W / 2, SIGNAL_L / 2)
    return x - lx, y - ly, x + lx, y + ly


def road_rects() -> list[Rect]:
    """Mặt đường + vỉa hè (bao ngoài) của đường chính và đường nội bộ."""
    out = []
    for ax, c, a, b in ROADS + RES_LANES:
        out.append((a, c - EDGE, b, c + EDGE) if ax == "x" else (c - EDGE, a, c + EDGE, b))
    return out


def stall_centres() -> list[tuple[float, float]]:
    """Tâm các ô đỗ (hàng ở mép Nam bãi), xe đỗ đầu quay lên Bắc."""
    n = int((LOT[2] - LOT[0] - 12) // STALL_W)
    return [(STALL_X0 + (i + 0.5) * STALL_W, STALL_Y0 + STALL_D / 2) for i in range(n)]


# Kịch bản ảnh tĩnh: pha xanh mỗi nút (minh họa) và xe đứng chờ (nút, hướng, khoảng cách tới vạch dừng)
PHASE_GREEN = {"J1": "NS", "J2": "EW", "J3": "NS", "J4": "EW", "J5": "NS"}
CARS = [
    ("J1", "N", 6), ("J1", "N", 94), ("J1", "W", -40), ("J1", "E", 6), ("J1", "E", 94), ("J1", "S", -60),
    ("J2", "W", 6), ("J2", "W", 94), ("J2", "W", 182), ("J2", "N", 6), ("J2", "S", 6), ("J2", "S", 94),
    ("J2", "E", -70),
    ("J3", "W", 6), ("J3", "W", 94), ("J3", "E", 6), ("J3", "N", -50), ("J3", "S", 60),
    ("J4", "N", 6), ("J4", "N", 94), ("J4", "W", -50), ("J4", "S", 40), ("J4", "E", 6),
    ("J5", "W", 6), ("J5", "W", 94), ("J5", "S", -55), ("J5", "E", 6), ("J5", "N", 30),
]
PARKED = (0, 2, 3)                                   # xe đỗ ở các ô số này trong bãi


def light_state(node: str, appr: str, green: dict | None = None) -> str:
    return "G" if FACE_AXIS[appr] == (green or PHASE_GREEN)[node] else "R"


def world_to_topo(x: float, y: float) -> tuple[float, float]:
    return x + TOPO_OFFSET[0], y + TOPO_OFFSET[1]
