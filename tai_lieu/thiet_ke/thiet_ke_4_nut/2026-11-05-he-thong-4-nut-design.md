# Nâng cấp EdgeFlow AI lên 4 nút (chung kết VEDC 2026)

Ngày 05/11/2026. Chung kết dự kiến 25/11 tại VKU. File ngoài git.

## 0. Quyết định đã chốt (Hiển, 05/11)

| Chủ đề | Quyết định |
|---|---|
| Bố trí | Lưới 2×2: J1 J2 (hàng trên) / J3 J4 (hàng dưới), khớp `four_intersection_v1` |
| Thiết bị mỗi nút | 1 ESP32 / nút, 4 nút |
| ESP32 | Board **ESP32-WROOM-32U** (có cổng IPEX) + ăng-ten 2,4 GHz ngoài, mua 5 (4 + 1 dự phòng). 2 NodeMCU-32S cũ làm dự phòng |
| Gắn ESP32 | **Đế ra chân ESP32 38 chân**, mua cùng bộ với board, không cắm breadboard |
| Sa bàn | In mới **1 tấm bạt 1200 × 1200**. Bạt 1200 × 600 bán kết giữ làm dự phòng / tập |
| Vision 4 ngã tư | **Để sau**. Chưa thuộc spec này |
| Thứ tự làm | (1) file in → (2) danh sách mua → (3) code |

## 1. Sa bàn in 2×2

### 1.1 Hình học

- Khổ thành phẩm 1200 × 1200 mm. File in 1240 × 1240 mm (tràn lề 20 mm để gấp viền).
- Tâm các ngã tư: J1 (−300, +300), J2 (+300, +300), J3 (−300, −300), J4 (+300, −300). Gốc tọa độ ở tâm bạt, mép Nam (y âm) là phía khán giả.
- Mặt đường, vạch, trụ, cần và cụm đèn giữ nguyên số đo của `bo_tri.py`, nên cơ khí mỗi nút không đổi.
- Bố trí cục bộ dùng hai trục: `u = x × INWARD_X[nút]` và `v = y × INWARD_Y[nút]`, cả hai dương khi hướng vào tâm bạt.
  - Hàng dưới (J3, J4) có `INWARD_Y = +1`, bố trí y như bạt hiện tại.
  - Hàng trên (J1, J2) là ảnh gương qua trục ngang.
  - `hinh_hoc.py` hiện dùng `y` trực tiếp. Phải chuyển mọi chỗ dùng `y` sang `v` thì phép kiểm mới áp dụng được cho cả 4 nút.
- Vạch tim Đông–Tây có trên 2 đường (y = ±300), vạch tim Bắc–Nam trên 2 đường (x = ±300). Cả hai bỏ trống vùng ngã tư (`ZONE`) quanh cả 4 tâm.

### 1.2 Vị trí thiết bị (theo trục cục bộ u, v)

| Thiết bị | Ô cỏ | Ghi chú |
|---|---|---|
| Trụ + đế MDF 200 × 200 | trong–trong (`u > 0, v > 0`), như hiện tại | 4 trụ quây quanh ô giữa bạt (448 × 448) |
| Đế ra chân + ESP32-32U | trong–ngoài (`u > 0, v < 0`) | J3/J4 ở mép trước, J1/J2 ở mép sau. Cổng USB quay ra mép bạt |
| Ô ăng-ten (ke góc 20×20 khoan Ø6,5 giữ đầu SMA, ăng-ten đứng thẳng) | cạnh đế ra chân, phía xa đường | cách dây nguồn/cáp W ≥ 30 mm. Dây IPEX→SMA 15 cm phải với tới |
| Mạch nguồn (diode 1N5819, cầu chì RXEF075, tụ 1000 µF, domino) | breadboard nhỏ hoặc domino cạnh đế ra chân | nút khẩn S nằm đây như cũ |
| Jack X1 | J3, giữa vỉa hè và đế ra chân | như X1 của J1 trên bạt cũ |
| Pi 5 + hub USB có nguồn | ngoài–ngoài của J4 (góc trước–phải) | |
| Nhãn J1–J4 | ngoài–trong (`u < 0, v > 0`) | |

**Kích thước đế ra chân là biến `EXPANSION_BOARD`, ghi rõ "ƯỚC TÍNH, ĐO HÀNG THẬT".** Chỉ xuất bản in cuối sau khi đã đo đế thật. Bản trước khi có hàng in watermark "BẢN NHÁP".

### 1.3 Dây

- **Cáp W1–W4** (trụ → ESP32): giống bản cũ, vắt qua đường Đông–Tây của nút đó.
- **Nguồn 5 V từ X1:**
  - P-ngắn J3↔J4 và J1↔J2, chạy trong cùng ô cỏ, không vắt qua đường.
  - **Trục nguồn P-dọc** từ cặp dưới lên cặp trên, chạy dọc trục x = 0 qua ô giữa và vắt qua 2 đường Đông–Tây.
- ESP32 lấy nguồn qua **chân 5V/VIN** của đế ra chân, sau diode và cầu chì. **Không** cấp qua jack DC của đế: thường đi qua AMS1117, cần 6,5–16 V.
- USB chỉ để nạp firmware và xem log, qua hub có nguồn riêng. Không dùng Pi cấp nguồn cho 4 board.
- Script tính chiều dài mọi dây (cộng 30 % độ chùng) và kiểm tổng với số dây đã có.

### 1.4 Phép kiểm tự động (mở rộng `checks()`)

- Giữ mọi phép kiểm hiện có. Chạy cho cả 4 nút sau khi đổi trục, và đối xứng bảo đảm kết quả giống nhau.
- Thêm các phép kiểm:
  - Đế ra chân + ESP32 nằm trong ô cỏ, cách vỉa hè và mép bạt ≥ 10 mm.
  - Hai hàng chân của ESP32 ăn khớp với hàng cái trên đế ra chân: đế mua cùng bộ thì đạt; khác bộ thì cảnh báo.
  - Ô ăng-ten cách cáp W và dây nguồn ≥ 30 mm, nằm trong tầm dây IPEX 15 cm.
  - Pi + hub vừa ô ngoài–ngoài của J4.
  - Chiều dài P-dọc không vượt số dây còn lại.
- `tao_tat_ca.py` kiểm khổ 1240 × 1240, số trang và font nhúng như cũ.

### 1.5 File ra (trong `VEDC/in_sa_ban/`)

- `SA_BAN_BAT_1200x1200.pdf` và ảnh xem trước 60 dpi.
- `PHIEU_DAT_IN.pdf`: bạt 1,44 m². Bản vẽ đế MDF ghi đủ 4 đế, nhưng chỉ đặt cắt thêm 2 vì 2 đế bán kết vẫn dùng được.
- `NHAN_DECAL_A4.pdf`: W1–W4, ESP32 J1–J4, ANT J1–J4, P-dọc, nhãn trụ/đế ×4.
- `BANG_GIOI_THIEU_A3.pdf`: sơ đồ 4 nút.
- Bản 1200 × 600 chuyển vào `in_sa_ban/ban_ket_1200x600/`, không ghi đè.
- Bản sao trong repo (`vedc-traffic-flow/docs/in_sa_ban/`) chỉ đồng bộ khi Hiển bảo commit.

## 2. Danh sách mua đợt 3

Ghi vào `VEDC/muasam_dot3_vedc.md`. Số lượng tính từ mục 1 trừ đồ đã có ở đợt 2 (`muasam_dot2_vedc.md`).

| Món | Đã có | Cần cho 4 nút | Mua (gồm dự phòng) |
|---|---|---|---|
| ESP32-WROOM-32U DevKitC | 0 | 4 | 5 |
| Đế ra chân ESP32 38P (cùng bộ) | 0 | 4 | 5 |
| Ăng-ten 2,4 GHz SMA + dây IPEX(U.FL)→SMA cái bắt vách 15 cm | 0 | 4 | 5 bộ |
| Mạch LED giao thông 5 V | 10 | 16 | 8 |
| Nhôm 20×20 dài 20 cm (trụ + cần) | 4 | 8 | 5 |
| Nhôm 20×20 dài 10 cm (lõi cụm đèn) | 2 | 4 | 2 |
| Ke góc 20×20 (chân trụ + giữ ăng-ten) | 10 | ≥ 12 | 6 |
| Ốc T, ốc M5, tán, long đền | 1 bộ | 2 bộ | 1 bộ |
| Nút dừng khẩn LA38-11ZS | 2 | 4 | 2 |
| Domino KF301, tụ 1000 µF | 2 / 3 | 4+ / 4 | 4 / 2 |
| Cáp CAT5e (W3, W4, P-dọc) | phần dư ~2,7 m | ~3,5 m | 5 m |
| Dây Dupont cái–cái 30 cm | 40 | ~80 | 1 bẹ |
| Băng keo vải dán bạt | 2 cuộn | 3 | 1 |
| Hub USB có nguồn riêng ≥ 4 cổng | 0 | 1 | 1 |
| Adapter 5 V ≥ 3 A cho X1 | 1 (chưa rõ dòng) | 1 | 1 nếu adapter cũ < 3 A |
| Cáp USB của board 32U (micro hoặc C, theo hàng) | 3 micro | 4 | 2 |
| **Router 2,4 GHz mini** | 0 | 1 | 1 (xem dưới) |
| In bạt Hiflex 1240 × 1240 + 2 đế MDF 200 × 200 | | | tiệm |

- **Router:** mạng hiện tại là hotspot điện thoại. Với 4 ESP32 + Pi + laptop là 6 thiết bị, iPhone thường giới hạn khoảng 5 kết nối hotspot. Đề xuất mua 1 router mini 2,4 GHz. Trước khi mua phải kiểm bằng cách nối thử 6 thiết bị vào hotspot.
- Dòng tiêu thụ ước tính: 4 ESP32 × ~250 mA khi phát WiFi + đèn LED, nên adapter 5 V cần ≥ 3 A. Đo adapter X1 cũ trước khi mua.
- Đơn giá: tra lúc soạn file (icdayroi / Shopee). Không bịa giá.

## 3. Code 4 nút (repo `vedc-traffic-flow`)

| Thành phần | Thay đổi |
|---|---|
| `contracts/topology/tabletop_j1_j4_v1.json` (**mới**) | Từ `four_intersection_v1`, viết lại theo bố trí sa bàn: J1–J2 và J3–J4 nối ngang, J1–J3 và J2–J4 nối dọc, cả hai chiều, các lối ra mép bạt. **Đụng `contracts/`, cần đội đồng ý trước khi commit** |
| `src/hardware/platformio.ini` | Thêm `[env:J3]`, `[env:J4]`. Board 32U dùng `board = esp32dev` (định nghĩa chung cho các board WROOM-32 trong PlatformIO); J1/J2 cũ giữ `nodemcu-32s` qua env riêng. GPIO không đổi. J3/J4 nối chân an toàn đúng GPIO 4, không dùng cờ GPIO 16 của J1 |
| `src/hardware/set_network.sh`, `flash_retry.sh` | Build/nạp vòng J1..J4 |
| `src/hardware/demo/` (`esp32_simulator.py`, `pi_fake_telemetry.py`, `closed_loop_rehearsal.sh`, `flow_report.py`) | Danh sách nút lấy từ topology / biến môi trường, không ghi cứng J1/J2. Rehearsal chạy 4 ESP32 ảo, PASS cần mọi nút |
| graph-control, API, dashboard | `EDGEFLOW_TOPOLOGY=tabletop_j1_j4_v1`. Kiểm không còn chỗ ghi cứng 2 nút; dashboard vẽ 4 nút. Đây là service của người khác: sửa khi Hiển đồng ý đợt này |
| `.env.rpi.example`, `.env` | Topology mới. `VISION_NODE_IDS` để nguyên J1,J2 cho tới khi làm vision |
| Test | Test topology mới hợp lệ, test simulator/rehearsal 4 nút, `make contracts`, toàn bộ `tests/unit tests/integration` |

**Trong khi chưa có vision cho J3/J4:** J3/J4 không có telemetry, nên theo G1 (đã sửa) graph-control sẽ không ra lệnh và ESP32 vào fallback. Demo 4 nút trước khi có vision dùng `pi_fake_telemetry.py` cho cả 4 nút. Báo cáo phải ghi rõ nút nào chạy dữ liệu giả.

## 4. Ngoài phạm vi

- Vision 4 ngã tư (video, ROI, huấn luyện lại).
- Cảnh Blender và hình báo cáo H4.x / Phụ lục A cho 4 nút.
- Commit / push: chỉ khi Hiển yêu cầu.

## 5. Rủi ro

- Kích thước đế ra chân và board 32U chưa đo: chặn bản in cuối (mục 1.2).
- Hotspot không đủ chỗ cho 6 thiết bị: có router dự phòng (mục 2).
- `contracts/` là phần chung: topology mới cần đội đồng ý.
- Trục nguồn dài hơn, nên sụt áp trên dây CCA. Đo áp ở ESP32 xa nhất khi cả 4 bật WiFi, phải ≥ 4,75 V.
