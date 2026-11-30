# Sa bàn in 2×2 (4 nút): kế hoạch triển khai

> **Cho agent thực thi:** BẮT BUỘC dùng superpowers:executing-plans (hoặc subagent-driven-development). Các bước đánh dấu `- [ ]`.

**Mục tiêu:** sinh bộ file in cho 1 tấm bạt 1200 × 1200 gồm 4 ngã tư J1 J2 / J3 J4. Gồm: mặt bạt, phiếu đặt in, nhãn decal, bảng A3. Script phải tự kiểm khớp mọi thiết bị.

**Kiến trúc:**
- `hinh_hoc.py` giữ một bố trí cục bộ chung theo trục `(u, v)` (dương là hướng vào tâm bạt). Mỗi nút map ra thế giới bằng `INWARD_X`, `INWARD_Y` và `WORLD`.
- `ve_tam.py` vẽ từng ô 600 × 600 rồi đặt vào tâm nút.
- Phép kiểm cấp thế giới (4 nút cùng lúc) bắt chồng lấn và lấn mép bạt.

**Công nghệ:** Python hệ thống (không thư viện ngoài), `unittest`, Chrome headless, poppler. Xem `in_sa_ban/README.md`.

**Spec:** `VEDC/thiet_ke_4_nut/2026-11-05-he-thong-4-nut-design.md`, mục 1.

## Ràng buộc chung

- Thư mục làm việc: `VEDC/in_sa_ban/_nguon/` (ngoài git). **Không** sửa bản sao `vedc-traffic-flow/docs/in_sa_ban/` cho tới khi Hiển bảo commit.
- Khổ thành phẩm 1200 × 1200 mm. File in 1240 × 1240 mm (`BLEED = 20`).
- Tâm nút: J1 (−300, +300), J2 (+300, +300), J3 (−300, −300), J4 (+300, −300). Mép Nam (y âm) là phía khán giả.
- Mặt đường, vạch, trụ, cần đèn lấy từ `bo_tri.py`, không đổi số.
- ESP32 = ESP32-DevKitC-32U trên **đế ra chân 38P**. Cấp 5 V vào chân 5V/VIN, không qua jack DC của đế.
- Kích thước đế ra chân, hub USB, mạch nguồn mini là **ước tính**. Còn cờ `DRAFT = True` thì mặt bạt in watermark "BẢN NHÁP · CHƯA ĐO ĐẾ RA CHÂN".
- Bản 1200 × 600 bán kết chuyển vào `in_sa_ban/ban_ket_1200x600/`, không xóa.
- Nhắc tới chữ hiển thị trên bản in thì viết tiếng Việt có dấu, số kiểu Việt (`vn()`).

## Trọng tâm review

- **Lỗi dấu trục y khi lật hàng trên:** ô của J1/J2 phải là ảnh gương qua trục ngang. Ví dụ ESP32 của J1 phải nằm ở mép **sau** (y > +376), không được rơi vào ô giữa. Test: `test_esp32_rows_at_sheet_edges`.
- **Chồng lấn giữa các nút:** cặp J3/J4 và cặp J1/J2 dùng chung một ô cỏ, nên ô in của nút này có thể đè lên ô của nút kia qua đường x = 0. Test: `test_no_world_overlap`.
- **Trục nguồn P-dọc chạy qua đế trụ:** tuyến ở x = 0 phải lọt khe giữa các đế MDF (|x| < 36). Test: `test_trunk_clears_plates`.
- **Vạch tim vẽ vào giữa ngã tư hàng trên:** khi offset theo y, vạch Bắc–Nam phải tránh cả y = +300 lẫn y = −300. Test: `test_ns_dashes_avoid_all_junctions`.
- **SVG lật y:** `ve_tam` đặt ô bằng `translate(wx, -wy)`. Sai dấu thì J1 bị vẽ xuống dưới. Kiểm bằng ảnh xem trước ở Task 3, bước 4: đọc nhãn J1 ở góc trên-trái.

---

### Task 0: Lưu bản bán kết

**Files:** di chuyển `in_sa_ban/*.pdf`, `*.jpg` → `in_sa_ban/ban_ket_1200x600/`. Copy `_nguon/` → `ban_ket_1200x600/_nguon/`.

- [ ] **Bước 1:**

```bash
cd /Users/dominhhien/Documents/AI/VEDC/in_sa_ban
mkdir -p ban_ket_1200x600 && mv *.pdf *.jpg ban_ket_1200x600/ && cp -R _nguon ban_ket_1200x600/_nguon
rm -rf ban_ket_1200x600/_nguon/__pycache__ && ls ban_ket_1200x600
```

Cần thấy 4 PDF, 1 JPG và `_nguon/`.

---

### Task 1: Hình học 4 nút trong `hinh_hoc.py`

**Files:**
- Sửa: `in_sa_ban/_nguon/hinh_hoc.py`
- Tạo: `in_sa_ban/_nguon/test_hinh_hoc.py`

**Giao diện tạo ra (các task sau dùng):**
- `NODES = ("J1","J2","J3","J4")`
- `INWARD_X: dict[str,int]`, `INWARD_Y: dict[str,int]`, `WORLD: dict[str, tuple[float,float]]`
- `WORLD_X`, `WORLD_Y`: dict tách từ `WORLD`
- `to_local(node, u, v) -> (x, y)`: tọa độ quanh tâm nút
- `rect_local(node, r: Rect) -> Rect`: (u0, v0, u1, v1) → (x0, y0, x1, y1) đã sắp xếp
- `rect_world(node, r) -> Rect`: cộng `WORLD[node]`
- `pads(node) -> list[tuple[str, Rect]]`: theo (u, v)
- `ew_dashes_world()`, `ns_dashes_world() -> list[tuple[float,float]]`
- `cable_lengths() -> {"W", "P_ngang", "P_doc"}`
- `trunk_path_world() -> list[tuple[float,float]]`
- `checks() -> list[Check]`
- `DRAFT: bool`

- [ ] **Bước 1: viết test (fail)**: `test_hinh_hoc.py`

```python
"""Kiểm hình học sa bàn 2×2. Chạy: cd in_sa_ban/_nguon && python3 -m unittest -v test_hinh_hoc"""
import itertools
import unittest

import hinh_hoc as G


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class SheetLayout(unittest.TestCase):
    def test_sheet_is_square_1200(self):
        self.assertEqual((G.SHEET_W, G.SHEET_H), (1200.0, 1200.0))

    def test_node_centres(self):
        self.assertEqual(G.WORLD, {"J1": (-300.0, 300.0), "J2": (300.0, 300.0),
                                   "J3": (-300.0, -300.0), "J4": (300.0, -300.0)})

    def test_inward_points_to_sheet_centre(self):
        for n in G.NODES:
            x, y = G.WORLD[n]
            lx, ly = G.to_local(n, 100.0, 100.0)
            self.assertLess(abs(x + lx), abs(x), n)
            self.assertLess(abs(y + ly), abs(y), n)

    def test_esp32_rows_at_sheet_edges(self):
        for n in G.NODES:
            r = G.rect_world(n, G.eb_rect())
            if n in ("J3", "J4"):
                self.assertLess(r[3], -G.HALF - G.EDGE, n)      # mép trước
            else:
                self.assertGreater(r[1], G.HALF + G.EDGE, n)    # mép sau

    def test_no_world_overlap(self):
        items = [(n, name, G.rect_world(n, r)) for n in G.NODES for name, r in G.pads(n)]
        items += [(n, "đế trụ", G.rect_world(n, G.plate_rect())) for n in G.NODES]
        for (n1, a, r1), (n2, b, r2) in itertools.combinations(items, 2):
            self.assertFalse(_overlap(r1, r2), f"{n1}:{a} đè {n2}:{b}")

    def test_everything_inside_sheet(self):
        h = G.SHEET_W / 2
        for n in G.NODES:
            for name, r in G.pads(n):
                x0, y0, x1, y1 = G.rect_world(n, r)
                self.assertTrue(-h <= x0 and x1 <= h and -h <= y0 and y1 <= h, f"{n}:{name}")

    def test_only_j3_has_x1_and_only_j4_has_pi(self):
        names = {n: [p for p, _ in G.pads(n)] for n in G.NODES}
        self.assertEqual([n for n in G.NODES if any(p.startswith("X1") for p in names[n])], ["J3"])
        self.assertEqual([n for n in G.NODES if any("PI 5" in p for p in names[n])], ["J4"])
        for n in G.NODES:
            self.assertTrue(any(p.startswith("ANT") for p in names[n]), n)

    def test_ns_dashes_avoid_all_junctions(self):
        for a, b in G.ns_dashes_world():
            for jy in (-300.0, 300.0):
                self.assertTrue(abs(a - jy) >= G.ZONE and abs(b - jy) >= G.ZONE and not (a < jy < b))

    def test_trunk_clears_plates(self):
        path = G.trunk_path_world()
        plates = [G.rect_world(n, G.plate_rect()) for n in G.NODES]
        for (xa, ya), (xb, yb) in zip(path, path[1:]):
            seg = (min(xa, xb) - 3, min(ya, yb) - 3, max(xa, xb) + 3, max(ya, yb) + 3)  # dây Ø6
            for p in plates:
                self.assertFalse(_overlap(seg, p), (xa, ya, xb, yb))

    def test_all_checks_pass(self):
        bad = [f"{c.item}: {c.value}" for c in G.checks() if not c.ok]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Bước 2:** `cd in_sa_ban/_nguon && python3 -m unittest -v test_hinh_hoc`. Kết quả mong đợi: FAIL (`SHEET_H` = 600, không có `WORLD`).

- [ ] **Bước 3: sửa `hinh_hoc.py`**

Docstring đầu file: đổi thành mô tả bạt 1200 × 1200 và 4 nút, hai trục (u, v). Sau đó thay các khối sau.

Khổ bạt và nút (thay từ `TILE = 600.0` tới `WORLD_X = ...`):

```python
TILE = 600.0
HALF = TILE / 2
SHEET_W, SHEET_H = 2 * TILE, 2 * TILE
BLEED = 20.0
FOAM_T = L.BOARD_T
MDF_DENSITY = 0.75e-3
DRAFT = True                    # False sau khi đã đo đế ra chân, hub, mạch nguồn thật

NODES = ("J1", "J2", "J3", "J4")
WORLD = {"J1": (-HALF, HALF), "J2": (HALF, HALF), "J3": (-HALF, -HALF), "J4": (HALF, -HALF)}
INWARD_X = {n: (1 if WORLD[n][0] < 0 else -1) for n in NODES}
INWARD_Y = {n: (1 if WORLD[n][1] < 0 else -1) for n in NODES}
WORLD_X = {n: WORLD[n][0] for n in NODES}
WORLD_Y = {n: WORLD[n][1] for n in NODES}
INWARD = INWARD_X                # tên cũ, các trang khác còn dùng
X1_NODE, PI_NODE = "J3", "J4"
```

Thiết bị: thay `BREADBOARD` và `ESP32`, thêm thiết bị mới:

```python
ESP32 = Device("ESP32-DevKitC-32U", 27.9, 54.4, 13.0, "Espressif DevKitC V4: 54,4 × 27,9 mm")
EXPANSION_BOARD = Device("Đế ra chân ESP32 38P", 60.0, 68.0, 20.0,
                         "ƯỚC TÍNH: đo đế thật rồi sửa, sau đó DRAFT = False")
POWER_BOARD = Device("Mạch nguồn: breadboard mini 170 lỗ (diode, cầu chì, tụ)", 47.0, 35.0, 10.0,
                     "SYB-170 thường 47 × 35 mm; đo hàng thật")
USB_HUB = Device("Hub USB 4 cổng có nguồn", 100.0, 30.0, 20.0, "ƯỚC TÍNH: đo hub thật")
ANT_BRACKET = Device("Ke 20 × 20 giữ đầu SMA ăng-ten", 20.0, 17.0, 20.0, "khoan Ø6,5 trên ke có sẵn")
PIGTAIL = 150.0                 # dây IPEX → SMA
ANT_CLEAR = 30.0                # ăng-ten cách cáp W, dây nguồn
```

Vị trí: thay `BB_U … CABLE_U, CABLE_Y` và `PI_U, PI_Y`:

```python
BB_U = (EDGE + HALF) / 2                         # 188: tâm ô cỏ trong–ngoài theo u
EB_FRONT_GAP = 45.0                              # mép ngoài đế ra chân tới mép bạt
EB_V0 = -HALF + EB_FRONT_GAP
PWR_GAP = 16.0                   # 2 × PAD_MARGIN + 4: hai ô in không chạm nhau
ANT_U, ANT_V = 105.0, -140.0                     # tâm ke ăng-ten
CABLE_U, CABLE_V = HALF - 30.0, -100.0
PI_U, PI_V = -(EDGE + HALF) / 2, -(EDGE + HALF) / 2 + 30.0   # chừa chỗ hub phía ngoài
HUB_GAP = 15.0
LABEL_U, LABEL_V = -(EDGE + 52.0), EDGE + 40.0
```

Đổi tên mọi `POLE_Y` → `POLE_V`, `CABLE_Y` → `CABLE_V`, `LABEL_Y` → `LABEL_V`. Rect từ đây là (u0, v0, u1, v1).

Hàm vị trí: thay `bb_rect`, `esp32_rect`, `x1_rect`, `pi_rect`, `pads`, `to_x`, `rect_x`:

```python
def eb_rect() -> Rect:
    w, d = EXPANSION_BOARD.w, EXPANSION_BOARD.d
    return BB_U - w / 2, EB_V0, BB_U + w / 2, EB_V0 + d


def esp32_rect() -> Rect:
    """ESP32 nằm giữa đế ra chân, cổng USB quay ra mép bạt (v âm)."""
    eb = eb_rect()
    v0 = eb[1] + (EXPANSION_BOARD.d - ESP32.d) / 2
    return BB_U - ESP32.w / 2, v0, BB_U + ESP32.w / 2, v0 + ESP32.d


def power_rect() -> Rect:
    v0 = eb_rect()[3] + PWR_GAP
    return BB_U - POWER_BOARD.w / 2, v0, BB_U + POWER_BOARD.w / 2, v0 + POWER_BOARD.d


def ant_rect() -> Rect:
    return (ANT_U - ANT_BRACKET.w / 2, ANT_V - ANT_BRACKET.d / 2,
            ANT_U + ANT_BRACKET.w / 2, ANT_V + ANT_BRACKET.d / 2)


def x1_rect() -> Rect:
    u1 = eb_rect()[0] - 2 * PAD_MARGIN - 2.0
    return u1 - X1_JACK.w, EB_V0, u1, EB_V0 + X1_JACK.d


def pi_rect() -> Rect:
    return PI_U - PI_CASE.w / 2, PI_V - PI_CASE.d / 2, PI_U + PI_CASE.w / 2, PI_V + PI_CASE.d / 2


def hub_rect() -> Rect:
    v1 = pi_rect()[1] - HUB_GAP
    return PI_U - USB_HUB.w / 2, v1 - USB_HUB.d, PI_U + USB_HUB.w / 2, v1


def _grow(r: Rect) -> Rect:
    return r[0] - PAD_MARGIN, r[1] - PAD_MARGIN, r[2] + PAD_MARGIN, r[3] + PAD_MARGIN


def pads(node: str) -> list[tuple[str, Rect]]:
    out = [(f"ESP32 · {node}", _grow(eb_rect())), (f"NGUỒN · {node}", _grow(power_rect())),
           (f"ANT · {node}", _grow(ant_rect()))]
    if node == X1_NODE:
        out.append(("X1", _grow(x1_rect())))
    if node == PI_NODE:
        out += [("AI BIÊN · PI 5", _grow(pi_rect())), ("HUB USB", _grow(hub_rect()))]
    return out


def to_local(node: str, u: float, v: float) -> tuple[float, float]:
    return u * INWARD_X[node], v * INWARD_Y[node]


def to_x(node: str, u: float) -> float:          # giữ cho trang_phieu/trang_a3
    return u * INWARD_X[node]


def rect_local(node: str, r: Rect) -> Rect:
    (a, b), (c, d) = to_local(node, r[0], r[1]), to_local(node, r[2], r[3])
    return min(a, c), min(b, d), max(a, c), max(b, d)


def rect_world(node: str, r: Rect) -> Rect:
    x0, y0, x1, y1 = rect_local(node, r)
    wx, wy = WORLD[node]
    return x0 + wx, y0 + wy, x1 + wx, y1 + wy
```

Vạch tim: thay `ew_dashes_world` và `ns_dashes`:

```python
def _dashes_world(centres) -> list[tuple[float, float]]:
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
```

Khối ô cỏ và dây: `BLOCK_FRONT_IN` → `BLOCK_IN_OUT` (u ∈ [EDGE, HALF], v ∈ [−HALF, −EDGE]); `BLOCK_FRONT_OUT` → `BLOCK_OUT_OUT`. Thay `cable_lengths` và thêm `trunk_path_world`:

```python
BLOCK_IN_OUT: Rect = (EDGE, -HALF, HALF, -EDGE)
BLOCK_IN_IN: Rect = (EDGE, EDGE, HALF, HALF)
BLOCK_OUT_OUT: Rect = (-HALF, -HALF, -EDGE, -EDGE)
SLACK = 1.3


def _power_tap_world(node: str) -> tuple[float, float]:
    """Mép mạch nguồn hướng về nút cùng hàng (u lớn nhất), giữa chiều v."""
    r = power_rect()
    x, y = to_local(node, r[2], (r[1] + r[3]) / 2)
    return x + WORLD[node][0], y + WORLD[node][1]


def trunk_path_world() -> list[tuple[float, float]]:
    """P-dọc: từ mạch nguồn J3 sang x = 0, lên thẳng, rồi sang mạch nguồn J1 (lọt khe giữa 4 đế trụ)."""
    (xa, ya), (xb, yb) = _power_tap_world("J3"), _power_tap_world("J1")
    return [(xa, ya), (0.0, ya), (0.0, yb), (xb, yb)]


def _path_len(p) -> float:
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))


def cable_lengths() -> dict[str, float]:
    ground = math.dist((POLE_U, POLE_V), (CABLE_U, CABLE_V)) * SLACK
    core_top = ARM_H - CORE / 2
    w = (core_top - (CLUSTER_H + SIGNAL.h / 2) + 20.0)
    w += ARM_LEN + ARM_H + PLATE_T + 20.0 + ground + 20.0 + 100.0
    pa, pb = _power_tap_world("J3"), _power_tap_world("J4")
    p_ngang = math.dist(pa, pb) * SLACK + 2 * 50.0           # 50 mm mỗi đầu để bắt domino
    p_doc = _path_len(trunk_path_world()) * SLACK + 2 * 50.0
    return {"W": w, "P_ngang": p_ngang, "P_doc": p_doc}
```

Phép kiểm, thay phần thân `checks()`:
- Breadboard → `"Đế ra chân + ESP32-32U (ô trong–ngoài)"` với `_inside(eb_rect(), BLOCK_IN_OUT, 0) >= 10`.
- USB: `esp32_rect()[1] - (-HALF) - USB_PLUG >= 0`.
- Thêm `"Mạch nguồn mini"`: `_inside(power_rect(), BLOCK_IN_OUT, 0) >= 10`.
- Thêm `"Ke ăng-ten"`: `_inside(ant_rect(), BLOCK_IN_OUT, 0) >= 10`.
- Thêm `"Ăng-ten cách cáp W"`: `_gap(ant_rect(), _circle_rect(CABLE_U, CABLE_V, 12.0)) >= ANT_CLEAR`.
- Thêm `"Ăng-ten cách mạch nguồn"`: `_gap(ant_rect(), power_rect()) >= ANT_CLEAR`.
- Thêm `"Dây IPEX 15 cm với tới ESP32"`: `PIGTAIL - math.dist((ANT_U, ANT_V), ((esp32_rect()[0]+esp32_rect()[2])/2, esp32_rect()[3])) >= 20`. Đầu IPEX ước ở mép module, phía xa cổng USB.
- X1: `min(_inside(x1_rect(), BLOCK_IN_OUT, 0), _gap(x1_rect(), eb_rect())) >= 10`.
- Pi: `_inside(pi_rect(), BLOCK_OUT_OUT, 0) >= 10`.
- Hub: `min(_inside(hub_rect(), BLOCK_OUT_OUT, 0), _gap(hub_rect(), pi_rect())) >= 10`.
- Cáp W: `min(_gap(_circle_rect(CABLE_U, CABLE_V, 12.0), pads("J3")[0][1]), HALF - CABLE_U - 6.0) >= 10`.
- Giữ nguyên các phép kiểm đế trụ, chân trụ, đuôi cần, cụm đèn, module, lõi, chống lật.
- Dây CAT5e: thay hai dòng W/P3 bằng:

```python
    cab = cable_lengths()
    need = 4 * 1000.0 + cab["P_doc"]          # W1–W4 cắt 1,0 m mỗi sợi + P-dọc
    add("Cáp W1–W4 (cắt 1,0 m mỗi sợi)", f"ước tính {cab['W']:.0f} mm", 1000 - cab["W"], 50)
    add("CAT5e cần (W1–W4 + P-dọc)", f"{need:.0f} mm ≤ tồn kho sau đợt 3 ({CAT5E_STOCK:.0f} mm)",
        CAT5E_STOCK - need, 0)
```

Thêm hằng `CAT5E_STOCK = 2 * 1000.0 + 700.0 + 5000.0`, nghĩa là W1, W2 đã cắt + phần dư ~0,7 m (ƯỚC TÍNH) + 5 m mua đợt 3. **Hỏi đội đo phần dư thật.**

Trong `__main__`: đổi `dashes EW` thành in cả `ew_dashes_world()` và `ns_dashes_world()`.

- [ ] **Bước 4:** `python3 -m unittest -v test_hinh_hoc`. Mong đợi: PASS 10/10. Nếu `test_no_world_overlap` báo đè thì chỉnh hằng vị trí (`ANT_U/V`, `PWR_GAP`, `PI_V`), **không** nới phép kiểm. Ghi lại hằng đã chỉnh.
- [ ] **Bước 5:** `python3 hinh_hoc.py`. Mọi dòng phải là `ĐẠT`. Ghi lại chiều dài W, P_ngang, P_doc để dùng trong danh sách mua.

---

### Task 2: Vẽ mặt bạt 2×2 trong `ve_tam.py`

**Files:** sửa `in_sa_ban/_nguon/ve_tam.py`.

**Dùng từ Task 1:** `NODES, WORLD, WORLD_X, WORLD_Y, INWARD_X, INWARD_Y, rect_local, to_local, pads, plate_rect, pole_rect, ew_dashes_world, ns_dashes_world, LABEL_U, LABEL_V, DRAFT`.

- [ ] **Bước 1:** `_markings(node, lim)`.
  - Vạch Đông–Tây: `off = G.WORLD_X[node]`, giữ như cũ.
  - Vạch Bắc–Nam: thay vòng `G.ns_dashes()` bằng:

```python
    offy = G.WORLD_Y[node]
    for a, b in G.ns_dashes_world():
        a, b = max(a - offy, -lim), min(b - offy, lim)
        if b > a:
            out.append(_r(-lw / 2, a, lw / 2, b, PAINT))
```

- [ ] **Bước 2:** đổi mọi `G.rect_x(node, …)` thành `G.rect_local(node, …)` trong `_pads` và `_pole_marks`. Trong `_label`, dùng `cx, cy = G.to_local(node, G.LABEL_U, G.LABEL_V)` và `ax = cx + G.INWARD_X[node] * -48`.
- [ ] **Bước 3:** `_team`: đổi `if node != "J1"` thành `if node != "J3"`. Chữ đội và thước 100 mm nằm ở góc trước-trái, phía khán giả.
- [ ] **Bước 4:** viết lại `_bleed_strips` (8 đầu đường) và `sheet_svg`:

```python
def _bleed_strips(b: float) -> list[str]:
    e, r, h = G.EDGE, G.ROAD_HALF, G.TILE
    out = []
    for jy in sorted(set(G.WORLD_Y.values())):            # 2 đường Đông–Tây, mỗi đường 2 đầu
        for side in (-1, 1):
            out.append(_r(side * h, jy - e, side * (h + b), jy + e, SIDEWALK))
            out.append(_r(side * h, jy - r, side * (h + b), jy + r, ASPHALT))
    for jx in sorted(set(G.WORLD_X.values())):            # 2 đường Bắc–Nam
        for side in (-1, 1):
            out.append(_r(jx - e, side * h, jx + e, side * (h + b), SIDEWALK))
            out.append(_r(jx - r, side * h, jx + r, side * (h + b), ASPHALT))
    return out


def _draft(w: float) -> str:
    if not G.DRAFT:
        return ""
    return _t(0, 0, "BẢN NHÁP · CHƯA ĐO ĐẾ RA CHÂN", 48, "#C92A2A", 700,
              extra=f'opacity="0.55" transform="rotate(-30)" textLength="{w * 0.7:.0f}"')


def sheet_svg(bleed: bool = True, marks: bool = True, extra: str = "", css_width: str | None = None) -> str:
    """Cả tấm bạt 4 ngã tư, gốc ở giữa bạt. bleed=True: file in 1240 × 1240 mm."""
    b = G.BLEED if bleed else 0.0
    w, h = G.SHEET_W + 2 * b, G.SHEET_H + 2 * b
    tiles = "".join(f'<g transform="translate({G.WORLD_X[n]},{-G.WORLD_Y[n]})">{body(n, False, marks)}</g>'
                    for n in G.NODES)
    ground = _r(-w / 2, -h / 2, w / 2, h / 2, GRASS)
    size = (f'style="width:{css_width};height:auto;display:block"' if css_width
            else f'width="{w:.0f}mm" height="{h:.0f}mm"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" {size} viewBox="{-w / 2} {-h / 2} {w} {h}">'
            f'{ground}{"".join(_bleed_strips(b)) if bleed else ""}{tiles}{extra}{_draft(w)}</svg>')
```

Lưu ý: `_t` đã đổi dấu y, nên `rotate(-30)` quanh gốc (0, 0) là đúng tâm bạt.

- [ ] **Bước 5: vẽ thêm tuyến P-dọc** (nét đứt tím, để đội dán băng keo theo). Thêm vào `sheet_svg` sau `tiles`:

```python
def _trunk() -> str:
    pts = " ".join(f"{x:.1f},{-y:.1f}" for x, y in G.trunk_path_world())
    return (f'<polyline points="{pts}" fill="none" stroke="#AE3EC9" stroke-width="1.2" '
            f'stroke-dasharray="6 4" opacity="0.8"/>')
```

Gọi `_trunk() if marks else ""` trong chuỗi trả về.

- [ ] **Bước 6:** sinh thử ảnh xem trước:

```bash
cd /Users/dominhhien/Documents/AI/VEDC/in_sa_ban/_nguon
python3 -c "import ve_tam,pathlib;pathlib.Path('/tmp/sa_ban_test.html').write_text('<!doctype html><meta charset=utf-8><body style=margin:0>'+ve_tam.sheet_svg(css_width='1240px'),encoding='utf-8')"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --screenshot=/tmp/sa_ban_test.png --window-size=1240,1240 file:///tmp/sa_ban_test.html
```

Mở `/tmp/sa_ban_test.png` (công cụ Read) và kiểm bằng mắt:
- Nhãn J1 ở góc trên-trái, J4 ở góc dưới-phải.
- 4 trụ quây quanh tâm.
- Ô ESP32 của J3/J4 ở mép dưới, của J1/J2 ở mép trên.
- Có 8 đầu đường ra mép.
- Không có vạch tim cắt qua ngã tư.
- Watermark nằm giữa bạt.

Sai thì sửa trước khi sang Task 3.

---

### Task 3: Trang nhãn, phiếu, A3 và pipeline sinh file

**Files:** sửa `trang_nhan.py`, `trang_phieu.py`, `trang_a3.py`, `tao_tat_ca.py`, `in_sa_ban/README.md`.

- [ ] **Bước 1: `trang_nhan.py`.** Thay dữ liệu:

```python
CABLES = [
    ("W1", "CAT5e · ESP32 J1 ↔ cụm đèn J1", CAP),
    ("W2", "CAT5e · ESP32 J2 ↔ cụm đèn J2", CAP),
    ("W3", "CAT5e · ESP32 J3 ↔ cụm đèn J3", CAP),
    ("W4", "CAT5e · ESP32 J4 ↔ cụm đèn J4", CAP),
    ("P1", "DC · adapter 5 V → X1 (J3)", NGUON),
    ("P2", "5 V · X1 → nguồn J3", NGUON),
    ("P3", "5 V · nguồn J3 → nguồn J4", NGUON),
    ("P5", "5 V · P-dọc nguồn J3 → nguồn J1", NGUON),
    ("P6", "5 V · nguồn J1 → nguồn J2", NGUON),
    ("P4", "USB-C · bộ nguồn → Pi 5", NGUON),
]
DEVICES = (
    [(f"ESP32 · NÚT {n}", "DevKitC-32U · đế 38P", NUT, 44, 13, 2) for n in ("J1", "J2", "J3", "J4")]
    + [(f"ANT · {n}", "2,4 GHz · IPEX→SMA", NUT, 36, 11, 1) for n in ("J1", "J2", "J3", "J4")]
    + [("Raspberry Pi 5", "AI biên · đọc video", PI, 44, 13, 2),
       ("HUB USB", "nạp firmware + log", PI, 36, 11, 1),
       ("S · DỪNG AN TOÀN", "nhấn: vàng nhấp nháy", AN_TOAN, 44, 13, 4),
       ("X1 · 5 V VÀO", "jack DC 5,5 × 2,1", NGUON, 36, 11, 2)]
)
POLE_TAGS = ["J1", "J1", "J2", "J2", "J3", "J3", "J4", "J4"]
POLARITY = ["+5 V"] * 8 + ["GND"] * 8
TRAY_TAGS = [(f"ĐẾ TRỤ {n}", "MDF 200 × 200") for n in ("J1", "J2", "J3", "J4")]
```

Cờ dự phòng `CABLES[:3]` giữ nguyên. Phần `spare` đổi `CABLES[3:]` thành `CABLES[4:6]` để trang không tràn.

- [ ] **Bước 2: `trang_phieu.py`.** Đọc toàn file trước. Các điểm cần đổi:
  - Tên file `SA_BAN_BAT_1200x600.pdf` → `SA_BAN_BAT_1200x1200.pdf`.
  - Chú thích hình xem trước → "J1, J2 hàng trên; J3, J4 hàng dưới; mép trước ở dưới".
  - `_plate_svg`:
    - Vòng `for n in G.NODES` phải dùng `G.WORLD[n]` cho cả x lẫn y.
    - Thay `P(G.WORLD_X[n] + …, 0)` bằng `P(wx + …, wy)`.
    - Đường kẻ giữa (`mid`) vẽ thành chữ thập: cả dọc lẫn ngang.
    - Các nhánh `if n == "J1"` / `"J2"` (ghi kích thước định vị đế từ mép bạt) đổi sang điều kiện theo `G.INWARD_X[n]` và `G.INWARD_Y[n]`. Ghi khoảng cách từ mép trái/phải **và** mép trên/dưới gần nhất.
  - Số lượng đế MDF: ghi **4 đế** và thêm dòng "đã có 2 từ bán kết, chỉ cắt thêm 2".
  - Trang 3 (bảng kiểm đội) tự lấy từ `G.checks()`; chỉ kiểm lại tiêu đề cột.
  - Mọi chữ "hai ngã tư" / "2 nút" → "bốn ngã tư" / "4 nút".
  - Dùng `rtk proxy grep -n "J1\|J2\|600\|hai \|2 nút" trang_phieu.py` để không sót.
- [ ] **Bước 3: `trang_a3.py`.** Đọc toàn file. Làm cùng loại thay đổi: tọa độ nút lấy từ `G.WORLD`, sơ đồ hiện 4 nút, chữ "hai/2" → "bốn/4". Grep như bước 2.
- [ ] **Bước 4: `tao_tat_ca.py`.**
  - Đổi tên job `SA_BAN_BAT_1200x600` → `SA_BAN_BAT_1200x1200` ở cả 2 chỗ (job và `pdf_to_jpg`), cùng ảnh `…_60dpi.jpg`.
  - `<title>` → "Sa bàn bạt 4 nút".
  - Thêm chạy unittest vào đầu `verify`:

```python
    import unittest
    import test_hinh_hoc
    res = unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(test_hinh_hoc))
    ok = res.wasSuccessful()
```

  (bỏ dòng `ok = True` cũ).
- [ ] **Bước 5: chạy cả bộ.**

```bash
cd /Users/dominhhien/Documents/AI/VEDC && python3 in_sa_ban/_nguon/tao_tat_ca.py; echo "exit=$?"
```

Mong đợi:
- `exit=0`.
- `ĐẠT SA_BAN_BAT_1200x1200.pdf: 1 trang (cần 1), 1240.0×1240.0 mm`.
- 3 PDF còn lại `ĐẠT` với đúng số trang. Nếu `NHAN_DECAL_A4` thành 2 trang thì bớt cờ dự phòng, **không** đổi số trang mong đợi.
- [ ] **Bước 6: kiểm bằng mắt.** Đọc `SA_BAN_BAT_1200x1200_60dpi.jpg`, rồi chuyển trang 1–3 của phiếu, trang nhãn và trang A3 sang ảnh bằng `pdftoppm -r 50 -png`. Kiểm:
  - Không có chữ "J1 trái, J2 phải" cũ.
  - Đủ W1–W4, đủ 4 nhãn trụ/đế.
  - Bản vẽ đế ghi 4 đế.
- [ ] **Bước 7: README.** Sửa `in_sa_ban/README.md`:
  - Khổ 1200 × 1200, 4 nút.
  - Bảng file mới.
  - Mục "Những gì là ước tính": thêm đế ra chân, hub, mạch nguồn mini, phần dư CAT5e, và cờ `DRAFT`.
  - Thêm dòng trỏ tới `ban_ket_1200x600/`.

---

### Task 4: Đóng bản nháp, chờ đo hàng thật

- [ ] **Bước 1:** báo Hiển kết quả: đường dẫn PDF/ảnh, chiều dài W, P_ngang, P_doc và số CAT5e cần. Liệt kê 4 số phải đo khi hàng về: đế ra chân (rộng × dài), hub, breadboard mini, phần dư CAT5e.
- [ ] **Bước 2 (sau khi có số đo):** sửa các `Device` tương ứng, đặt `DRAFT = False`, chạy lại Task 3 bước 5–6. Đây mới là bản mang ra tiệm.
