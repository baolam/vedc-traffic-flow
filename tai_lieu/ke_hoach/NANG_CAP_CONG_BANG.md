# Chống "bỏ đói" một hướng đường: tình huống, cách xử lý, số liệu

Ngày 14/11/2026. Mọi thay đổi **chưa commit**, chưa nạp ESP32, chưa chạy trên Pi (đội chưa có board).

## Trạng thái kiểm thử (14/11 tối, xong)

- Firmware build **thành công cả J1 và J2**. Chưa nạp board.
- Bộ test nhắm vào phần đã sửa (guard, đo tốc độ, ESP32 ảo, firmware, graph-control, vision): **114/114 pass**.
- **Toàn bộ `tests/unit` + `tests/integration`** (cài đủ thư viện như CI):
  - Tổng 479 test: **477 pass, 2 fail, 5 skip**. 5 ca skip vì máy chưa cài SUMO và gymnasium, giống mốc cũ.
  - `test_demo_mqtt_roundtrip::test_suite_also_covers_the_watchdog_when_asked`: fail khi chạy cả bộ vì máy quá tải; **chạy riêng thì PASS**. Ca này đo thời gian thực, nên dễ trượt khi máy chậm.
  - `test_api_endpoints::test_get_benchmarks_list`: fail vì các thư mục `artifacts/sumo_benchmark_*` trên máy đều rỗng (thiếu `benchmark_comparison_report.json`). Lỗi do thiếu dữ liệu, không liên quan tới thay đổi 14/11; chưa sửa.
- Chưa làm: vòng kín `closed_loop_rehearsal.sh` (2 nút và 5 nút) sau thay đổi, và mọi phần trên phần cứng thật (checklist mục 6).

File đã sửa hoặc thêm trong repo:
- `src/hardware/firmware/esp32_signal_controller.ino`
- `src/hardware/demo/esp32_simulator.py`, `src/hardware/demo/mqtt_common.py`
- `services/graph-control/fairness_guard.py` (mới), `services/graph-control/main.py`, `services/graph-control/config.py`
- `services/vision/motion_estimator.py` (mới), `services/vision/perception_engine.py`, `services/vision/config.py`, `services/vision/main.py`
- `docker-compose.yml`, `.env.example`
- `tests/unit/test_fairness_guard.py` (mới), `tests/unit/test_motion_estimator.py` (mới), `tests/unit/test_demo_esp32_logic.py`, `tests/unit/test_hardware_firmware_spec.py`

graph-control là code của baolam; Hiển đồng ý sửa trong đợt này ("triển hết").

## 1. Vấn đề

Thuật toán thích ứng (EdgeFlow, Max-Pressure) luôn ưu tiên hướng đông xe. Câu hỏi: hướng vắng có bị đỏ mãi không?

- **Đỏ mãi mãi: không.** ESP32 tự ép đổi pha khi xanh đủ 60 s, nên một hướng chờ tối đa khoảng 70 s.
- **"Đói mềm": có.** Sau khi ESP32 ép đổi pha, bộ điều khiển giành lại đèn ngay khi hết 5 s xanh tối thiểu. Hướng vắng chỉ được 5–6 s xanh mỗi khoảng 75 s, nên nếu có nhiều xe thì hàng chờ dài mãi.
- **Lỗi dữ liệu làm tệ hơn:**
  - Làn bị kẹt (xe hỏng, xe đậu trong ROI): bộ điều khiển cứ cho xanh một làn không đi được.
  - Camera bị che một hướng: hướng đó báo 0 xe, nên gần như không bao giờ được xanh.

## 2. Cách xử lý (hai lớp)

| Lớp | Ở đâu | Làm gì |
|---|---|---|
| Thiết bị | `src/hardware/firmware/esp32_signal_controller.ino` | Pha vừa được ép đổi vì quá 60 s được giữ xanh **ít nhất 15 s** (`FORCED_SERVICE_GREEN_MS`). Lệnh tay từ dashboard không bị chặn. |
| Điều phối | `services/graph-control/fairness_guard.py` | Đứng giữa telemetry và mọi thuật toán (xem bốn luật bên dưới). |
| Thị giác | `services/vision/motion_estimator.py` | Đo tốc độ thật bằng độ dịch của khung xe giữa hai frame, thay cho công thức suy từ độ chiếm chỗ. Đây là tín hiệu để phân biệt "làn kẹt" với "làn quá tải". |

Bốn luật của lớp bảo vệ ở graph-control:
- **Giới hạn thời gian chờ:** hướng có xe đã đỏ ≥ 60 s thì được xanh tiếp theo.
- **Bảo đảm thời gian phục vụ:** hướng đã chờ ≥ 30 s thì được giữ xanh 10–30 s, tùy số xe đang chờ.
- **Làn kẹt:** đang xanh mà 15 s liền hàng chờ không giảm **và** không xe nào chuyển động thì giảm trọng số làn đó xuống 1 xe và ghi cảnh báo vào log. Khi làn chạy lại thì tự gỡ.
- **Hướng không quan sát được** (độ tin cậy < 0,2): giả định có xe, và khi tới lượt thì cho xanh cố định 20 s (giống đèn cố định khi mất cảm biến).

ESP32 vẫn giữ quyền cuối về thời gian an toàn: vàng 3 s, đỏ toàn phần 2 s, xanh tối thiểu 5 s, xanh tối đa 60 s.

## 3. Số liệu mô phỏng

Thiết lập:
- Một ngã tư, 30 phút, xe đến ngẫu nhiên, trung bình 3 lần chạy.
- Luật thời gian như ESP32. Bộ điều khiển là code thật của repo.
- Mỗi làn thoát 0,5 xe/s.
- "p95 chờ EW" là thời gian chờ mà 95% xe hướng EW không vượt quá.

| Tình huống | Bộ điều khiển | p95 chờ EW (gốc → nâng cấp) | Xe EW còn tồn cuối giờ |
|---|---|---|---|
| A. NS đông, EW vắng | EdgeFlow | 88 s → 46 s | 3 → 3 |
| A. NS đông, EW vắng | Max-Pressure | 132 s → 55 s | 6 → 2 |
| B. NS quá tải (đến > thoát) | EdgeFlow | 548 s → 67 s | 56 → 6 |
| B. NS quá tải (đến > thoát) | Max-Pressure | 751 s → 69 s | 78 → 3 |
| D. Làn N bị kẹt | EdgeFlow | 847 s → 24 s | 181 → 3 |
| D. Làn N bị kẹt | Max-Pressure | 913 s → 28 s | 187 → 3 |
| F. Camera bị che hướng E | EdgeFlow | 1114 s → 67 s | 127 → 3 |
| F. Camera bị che hướng E | Max-Pressure | 1238 s → 89 s | 136 → 8 |
| C. Xe ma (+4 xe giả ở N) | cả hai | gần như không đổi (~46–57 s) | — |

Cái giá phải trả:
- Ở B, hướng NS quá tải chờ lâu hơn một chút: p95 khoảng 600 s → 710 s. NS vượt khả năng thoát của nút nên không thuật toán nào phục vụ hết được; nâng cấp chỉ chia lại cho công bằng.
- Ở A và E, p95 chờ của NS tăng khoảng 5–10 s.

Script mô phỏng (ngoài repo): `VEDC/mo_phong_cong_bang/`. `sim2.py` mô phỏng một nút, `sim_corridor.py` mô phỏng hai nút J1↔J2. `controllers.py` và `repo_guard.py` là bản chép từ repo ngày 14/11; sửa repo thì phải chép lại.

### Hai nút J1↔J2 (đoạn nối chứa tối đa 20 xe, xe chạy hết đoạn mất 6 s)

Kiểm tra xem lớp bảo vệ có gây kẹt dây chuyền giữa hai nút không. Trung bình 3 lần chạy, 30 phút. "Thông xe" là số xe đã đi khỏi nút; "Tồn" là số xe còn trong mạng lúc kết thúc.

| Tình huống | Bộ điều khiển | Thông xe (gốc → nâng cấp) | Tồn | p95 chờ |
|---|---|---|---|---|
| Lưu lượng cân bằng | EdgeFlow | 1573 → 1616 | 204 → 163 | 475 → 370 s |
| Lưu lượng cân bằng | Max-Pressure | 1542 → 1683 | 237 → 96 | 362 → 301 s |
| Hành lang Đông–Tây đông | EdgeFlow | 1728 → 1936 | 457 → 247 | 547 → 392 s |
| Hành lang Đông–Tây đông | Max-Pressure | 1681 → 2020 | 505 → 172 | 573 → 277 s |
| Hướng NS ở J2 đông | EdgeFlow | 1963 → 2135 | 687 → 492 | 560 → 479 s |
| Hướng NS ở J2 đông | Max-Pressure | 1787 → 2163 | 847 → 462 | 811 → 465 s |

Không thấy kẹt dây chuyền, và thời gian xe bị chặn vì đoạn nối đầy cũng giảm. Đây là mô hình hàng chờ đơn giản tự viết (`sim_corridor.py`), không phải SUMO; chỉ dùng để so sánh tương đối.

## 4. Cấu hình

Biến môi trường của graph-control, đã thêm vào `docker-compose.yml` và `.env.example`:

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `FAIRNESS_GUARD` | `true` | `false` = chỉ thuật toán quyết định, như trước đây |
| `FAIRNESS_MAX_RED_S` | 60 | Thời gian chờ tối đa của hướng có xe |
| `FAIRNESS_OWED_AFTER_S` | 30 | Chờ quá mức này thì được giữ xanh đủ cho hàng chờ |
| `FAIRNESS_STUCK_AFTER_S` | 15 | Dò làn kẹt; `0` = tắt |

Biến môi trường của vision: `VISION_PX_PER_M` (mặc định 1000), số pixel ứng với 1 m ở vạch dừng. Video sa bàn 1280 px phủ khoảng 1,2 m nên xấp xỉ 1000. Đổi camera hoặc khổ sa bàn thì phải đo lại.

## 5. Lưu ý khi demo

- **Demo bằng video:** đặt `FAIRNESS_STUCK_AFTER_S=0`. Video là vòng hở: xe trong video không dừng theo đèn thật, nên khi đèn thật xanh mà xe trong video đang đứng chờ, bộ dò sẽ báo nhầm "kẹt". Hai luật giới hạn chờ và bảo đảm phục vụ vẫn dùng được.
- Pi đang chạy vision bản cũ (tốc độ giả, luôn ≥ 0,5 m/s) thì bộ dò kẹt không bao giờ kích hoạt. Hành vi đó an toàn, nhưng muốn dùng tính năng thì phải `sync_to_pi.sh` bản mới.
- Firmware mới phải nạp lại cả 2 (hoặc 5) board. Build J1 đã thành công; mọi board khác chưa kiểm.

## 6. Checklist khi có phần cứng

Cách truy cập và nạp board xem `HUONG_DAN_TRUY_CAP_PHAN_CUNG.md`.

1. **Nạp firmware mới** cho từng board: `cd src/hardware && uvx --from platformio pio run -e J1 -t upload` (dùng `flash_retry.sh` nếu USB rớt).
2. **Kiểm luật 15 s trên ESP32 thật.**
   - Gửi lệnh giữ NS liên tục (`laptop_command_test.py`) cho tới khi ESP32 tự ép sang EW lúc 60 s.
   - Gửi NS ở giây thứ 6–14 của EW: phải nhận `REJECTED` "Forced-service green not met".
   - Gửi NS sau giây thứ 15: phải nhận `ACCEPTED`.
   - Lệnh override từ dashboard thì được nhận ngay sau 5 s.
3. **Kiểm logic cũ không hỏng:** chạy lại bộ "PASS 10/10 mỗi board" như ngày 22/10.
4. **Đồng bộ code lên Pi** (`bash infra/rpi/sync_to_pi.sh pi@raspberrypi.local`), thêm `VISION_PX_PER_M` vào `.env.rpi`, rồi `sudo systemctl restart edgeflow-vision`.
5. **Kiểm tốc độ đo được.** Đọc telemetry (`mosquitto_sub -t 'edgeflow/v1/telemetry/#'`):
   - Xe đứng yên: `mean_speed_mps` phải < 0,02.
   - Xe chạy: phải rõ ràng > 0,02.
   - Nếu xe đứng yên vẫn đọc > 0,02 thì tăng `VISION_PX_PER_M` hoặc ngưỡng `stuck_speed_mps`.
6. **Vòng kín bằng video 180 s** với `FAIRNESS_STUCK_AFTER_S=0`, chấm bằng `flow_report.py`: kỳ vọng vẫn PASS 16/16.
7. **Thử tình huống (nếu có xe thật trên sa bàn).**
   - Đặt 1 xe đứng yên trong ROI hướng N, bật `FAIRNESS_STUCK_AFTER_S=15`. Log graph-control phải có `marked STUCK`, và hướng EW vẫn được xanh đều.
   - Che camera một hướng: log phải có `unobserved`, và hướng đó vẫn được xanh khoảng 20 s mỗi lượt.

## 7. Còn mở

- Kiểm trên phần cứng thật (checklist mục 6).
- Đo `VISION_PX_PER_M` thật, và kiểm ngưỡng 0,02 m/s với nhiễu khung hình trên Pi (khoảng 4 fps).
- Dashboard chưa hiển thị các sự kiện của lớp bảo vệ; hiện chỉ có trong log graph-control.
- Xe ưu tiên (cứu thương), người đi bộ: chưa có, chỉ nêu là hướng phát triển.

## 8. Điểm có thể dùng khi thuyết trình

- "Bị hỏi: nếu một hướng luôn được ưu tiên thì sao?" → hệ thống có hai lớp: thiết bị (giới hạn 60 s, giữ 15 s) và điều phối (giới hạn chờ, bảo đảm phục vụ).
- Ví dụ dễ hiểu nhất: xe hỏng chắn làn N. Bộ điều khiển gốc làm hướng EW tồn 181 xe; có lớp bảo vệ thì còn 3 xe.
- Nhấn mạnh: không bịa dữ liệu. Hướng không nhìn thấy được thì đối xử như đèn cố định, không coi là "không có xe".
