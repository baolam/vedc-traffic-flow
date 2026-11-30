Trả lời bằng tiếng Việt. Mục tiêu phiên này: làm **bộ sơ đồ mạch (Phụ lục A) cho sa bàn 5 nút** của EdgeFlow AI, dùng cho **chung kết VEDC 2026**.

Bộ cũ (11/10) vẽ cho sa bàn A0 / 2 nút, có trụ đèn, breadboard, camera trên trụ. Thiết kế đã đổi nhiều lần, nên bộ cũ không còn đúng phần cứng.

Tiêu chí chung kết liên quan:
- Mục "Đánh giá bổ sung": **"Có tài liệu kỹ thuật đầy đủ: sơ đồ mạch, mã nguồn, bản vẽ 3D"**.
- Tiêu chí 2, "Tính hoàn thiện kỹ thuật" (25 %): "phần cứng lắp ráp chắc chắn, đẹp, mạch chạy ổn định".

Bản vẽ phải **đúng với mạch thật đội đang hàn**, đọc được khi in và khi chiếu.

## Đọc trước (chỉ đọc mục cần)

- **Ghi nhớ:** `report-figures-folder.md` (cách bộ cũ được dựng, stencil draw.io dùng được, bẫy style), `tabletop-print-tiles.md` (mục 10/11 về nguồn, 08/11 về DevKitC-32U), `procurement-status.md` (mục 13–14/11: linh kiện đợt 3).
- **Bộ bản vẽ cũ** (nguồn gốc, đừng ghi đè):
  - `thiet_ke_bao_cao/3.3_kien_truc/EdgeFlow_ban_ve_mach.drawio`, 4 trang HA.1–HA.4, PNG cùng thư mục.
  - Script sinh: `thiet_ke_bao_cao/_scripts/tao_drawio_ban_ve_mach.py`, `ban_ve_mach_chung.py` (khung A3, ô lưới, khung tên, bảng màu), `to_a1_tong_the.py` … `to_a4_tru.py`, `drawio_lib.py`, `xuat_hinh_ban_ve_mach.sh`.
  - Thiết kế và kế hoạch cũ: `thiet_ke_bao_cao/_ghi_chu/2026-10-11-ban-ve-mach-*.md`.
- **Nguồn đúng về chân và logic** (khi tài liệu lệch code thì tin code, rồi báo Hiển):
  - `vedc-traffic-flow/src/hardware/firmware/esp32_signal_controller.ino`: hằng `PIN_*`, `SAFE_STOP_GPIO`, `SAFE_STOP_PRESSED_LEVEL`.
  - `vedc-traffic-flow/src/hardware/platformio.ini`: các env J1–J5 và cờ `-D`.
- **Lắp ráp 5 nút:** `vedc-traffic-flow/src/hardware/HUONG_DAN_LAP_RAP.md`. Thứ tự chân DevKitC lấy theo tài liệu Espressif V4, **chưa đối chiếu board thật**.
- **Bố trí vật lý trên bạt 1800 × 1200:** `in_sa_ban/_nguon/hinh_hoc.py`, `ve_tam_5nut.py`, `trang_nhan_5nut.py` (mã dây W1–W5, U1–U6, P1–P2). `in_sa_ban/SA_BAN_BAT_1800x1200_5nut.pdf` là mặt in thật.
- **Topology:** `vedc-traffic-flow/contracts/topology/tabletop_5nut_v1.json` (J1 J2 J3 hàng sau, J4 J5 hàng trước, khu dân cư góc trước phải).

## Phần cứng hiện hành (theo ghi nhớ đến 16/11; hỏi Hiển xác nhận những chỗ đánh dấu ❓)

- **5 nút J1–J5, mỗi nút một ESP32-DevKitC-32U** (WROOM-32U, anten IPEX 3 dBi dạng dây, micro-USB).
  - ESP32 hàn trên **PCB đục lỗ 5 × 7 cm 2 mặt** (bước 2,54) qua 2 hàng rào cái 1 × 20; không còn đế 38P hay breadboard.
- **Đèn:** module LED R/Y/G **dán phẳng trên bạt** bằng băng keo 2 mặt. Không trụ, không cần đèn, không ốc.
  - Bắc + Nam mắc song song: GPIO 23/22/21. Đông + Tây song song: 19/18/5.
  - ❓ Mỗi nút 4 module? Có điện trở trên module chưa? Dòng mỗi chân khi 2 module song song có vượt giới hạn GPIO không? **Tính và ghi lên bản vẽ.**
- **Nút khẩn LA38-11ZS**, nối tiếp điểm **NC**, GPIO 4, `INPUT_PULLUP`, firmware đọc HIGH = đang ấn (`SAFE_STOP_PRESSED_LEVEL=HIGH`). Đứt dây cũng đọc như ấn (fail-safe): ghi rõ điều này.
  - ❓ Nút khẩn ở mấy nút? Đọc decal và firmware.
  - LED trạng thái: GPIO 2 (LED trên board).
- **Dây:** cáp dẹt UL2468 24AWG 12P từ PCB ra các module (thay Dupont).
- **Nguồn: 2 adapter 5 V**, không nối chung 2 nguồn:
  - Nguồn A: BA-8 5 V 4 A ở pad trước giữa J4–J5, cấp J4, J5.
  - Nguồn B: SPOW503 5 V 3 A ở pad sau giữa J1–J2, cấp J1, J2, J3.
  - Mỗi nguồn: jack DC cái → cút WAGO 221-415 → đi sao (V1–V5) tới 5 V/GND của từng PCB.
  - **Không cấp USB và adapter cùng lúc cho 1 board.** USB chỉ dùng lúc nạp firmware.
  - ❓ 5 V vào chân 5V hay VIN của DevKitC? Có diode, cầu chì, tụ lọc không? Ghi theo mạch thật, đừng tự thêm linh kiện mà không hỏi.
- **Raspberry Pi 5** chỉ chạy YOLO đọc **file video** (demo không lắp camera thật), nối WiFi.
  - Laptop chạy broker MQTT, graph-control, API, dashboard. Mạng là hotspot điện thoại.
  - ❓ Pi dùng nguồn nào?

## Sản phẩm cần làm

Bộ mới, tên gợi ý `EdgeFlow_ban_ve_mach_5nut.drawio` cùng thư mục cũ, khổ A3 ngang, khung tên "Đội 31µF · VEDC 2026", **không ghi tên trường**. Đề xuất 4–5 tờ, chốt với Hiển trước khi vẽ:

| Tờ | Nội dung |
|---|---|
| **A.1 Tổng thể** | Mặt bạt 1800 × 1200 theo tỉ lệ (lấy từ `hinh_hoc.py`): vị trí 5 PCB, 20 module đèn, nút khẩn, 2 nguồn, Pi. Đường dây kèm mã W/U/P/V khớp decal, bảng cáp (mã, từ, tới, loại dây, chiều dài ước tính) |
| **A.2 Nguyên lý 1 nút** | ESP32 → 6 đường đèn (song song N/S và E/W), nút khẩn NC + pull-up, LED trạng thái, nguồn 5 V. Bảng chân GPIO đối chiếu firmware; tính dòng LED |
| **A.3 Phân phối nguồn** | 2 adapter, jack, WAGO, đi sao V1–V5, công suất mỗi nhánh so với định mức adapter, quy tắc "không chung 2 nguồn / không USB + adapter" |
| **A.4 Layout PCB 5 × 7** | Vị trí rào cái ESP32, đầu cáp dẹt, đầu nguồn, đường hàn mặt dưới. Hướng nhìn mặt trên / mặt dưới ghi rõ |
| (tùy chọn) **A.5 Hệ thống** | Pi 5 + laptop + 5 ESP32 qua WiFi/MQTT, topic chính. Có thể đã đủ ở hình 3.3, hỏi Hiển |

Cách làm:
- Dùng lại `ban_ve_mach_chung.py` và `drawio_lib.py`; viết module mới `to_5nut_*.py`, không sửa module tờ cũ.
- Script phải **thoát lỗi nếu số chân khác `PIN_*` của firmware**, như bộ cũ đã làm.
- Không ghi đè file `.drawio` cũ: đội có thể đã sửa tay. Bộ cũ giữ nguyên làm lịch sử.
- Xuất PNG/PDF bằng `drawio -x`. Xem từng tờ ở độ phân giải in, rồi xem lại bản thu nhỏ như khi chiếu.

## Kiểm trước khi báo xong

1. Bảng chân trên mọi tờ khớp firmware và `platformio.ini` (kể cả cờ `-D` của từng env).
2. Mã dây và chiều dài khớp `trang_nhan_5nut.py` / `hinh_hoc.py`. Vị trí linh kiện khớp mặt in.
3. Tính dòng LED, dòng tổng mỗi nguồn, sụt áp trên dây dài nhất (B → J3 khoảng 1,05 m). Ghi giả định, đừng bịa số đo.
4. Chữ đọc được ở A3, không chồng nhau. Dùng dấu phẩy thập phân. Arial không có "∥" (viết "song song"), Be Vietnam Pro không có "→" (dùng "›").
5. Liệt kê rõ chỗ nào là **ước tính / chưa kiểm trên board thật**.

Ràng buộc chung:
- Repo `vedc-traffic-flow` là của cả đội: chỉ commit/push khi Hiển yêu cầu. Thư mục `thiet_ke_bao_cao/` nằm ngoài git.
- Kiểm `df -h /` trước khi xuất ảnh lớn (ghi nhớ `mac-disk-ram-guard.md`).
- Phiên khác (16/11) đang render video xe máy và train YOLO trên máy này: đừng chạy Blender hay train song song, đừng xóa `video_xe_may_5nut/` hay khung tạm trong scratchpad của phiên đó.
