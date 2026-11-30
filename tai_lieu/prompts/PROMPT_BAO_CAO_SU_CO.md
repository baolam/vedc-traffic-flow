Trả lời bằng tiếng Việt. Mục tiêu phiên này: viết **script báo cáo sự cố tự động** cho EdgeFlow AI, dùng cho chung kết VEDC 2026 (25/11). Hiển đồng ý làm ngày 16/11.

## Bối cảnh (đã kiểm 16/11, không cần dò lại)

- **Sự cố đã được ghi, nhưng chỉ ở dạng dữ liệu thô.** Chưa có bản báo cáo nào người đọc được.
- **ESP32 tự phát lỗi** lên `edgeflow/v1/signal_fault/{node}/{category}`. Mỗi lỗi gồm `event_id`, `fault_code`, `severity`, `current_phase`, `clearance_state`, `reason`, `timestamp_ms`.
- **Các mã lỗi đã gặp:**
  - `ERR_SAFE_STOP_ENGAGED` (CRITICAL), `ERR_SAFE_STOP_RELEASED` (INFO);
  - `ERR_COORDINATOR_TIMEOUT`, `ERR_BROKER_DISCONNECT`, `ERR_MIN_GREEN_VIOLATION`;
  - chân đèn chập, khiến board nháy vàng 10 s.
- **Tin bổ sung để dựng dòng thời gian:**
  - LWT `OFFLINE` trên `edgeflow/v1/health/{node}`; health có `status` (`SAFE_STOP`, `FALLBACK_AUTONOMOUS`, `HEALTHY`…) và `clearance`;
  - ACK trên `edgeflow/v1/control/{node}/ack` (`REJECTED` kèm `reason`).
- **Hai nguồn dữ liệu, script phải đọc được cả hai:**
  1. **SQLite của API** (`services/api/db.py`): mặc định `<repo>/data/edgeflow.db`, đổi được bằng `EDGEFLOW_DB_PATH`. Các bảng: `signal_fault_events`, `device_health_history`, `control_acks_history`, `control_commands_history`, `telemetry_history`. Đọc schema trong `db.py`, không đoán.
  2. **`mqtt.log` của lượt diễn tập vòng kín** (`closed_loop_rehearsal.sh` không chạy API nên không có SQLite). Mỗi dòng có dạng `<epoch giây> <topic> <JSON>`.
- **Dữ liệu thử có sẵn:**
  - `thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_tinh_huong_5nut/bang_chung_vong_kin/nut_khan_J2/` (nút khẩn J2, kết quả đúng ghi trong `KET_QUA.md` ở đó, dùng để đối chiếu);
  - `nut_hong_J3_clip45/` (J3 mất WiFi, OFFLINE, FALLBACK_AUTONOMOUS).
- Có thể dùng lại cách phân tích log trong `src/hardware/demo/flow_report.py`, nhưng **không sửa file đó**.

## Việc cần làm

**A. Script `bao_cao_su_co.py`.** Đặt ở `VEDC/cong_cu_bao_cao/` (ngoài git) để không đụng code của đội. Python 3.11, chỉ dùng thư viện chuẩn.

```bash
python3 bao_cao_su_co.py --mqtt-log <mqtt.log> --out <thư mục>
python3 bao_cao_su_co.py --db <edgeflow.db> [--tu "2026-11-20 09:00"] [--den ...] --out <thư mục>
```

- **Gom sự cố.** Mỗi sự cố là một chuỗi bắt đầu bằng lỗi WARNING/CRITICAL hoặc OFFLINE / SAFE_STOP / FALLBACK, và kết thúc khi nút về `HEALTHY` và nhận lệnh lại. Không thấy phục hồi thì ghi "chưa phục hồi".
- **Mỗi sự cố là một trang markdown**, gồm:
  - tóm tắt 1 câu bằng tiếng Việt cho người không chuyên;
  - bảng dòng thời gian (giây tương đối và giờ thật), gồm lỗi, health, đèn, số lệnh bị từ chối kèm lý do, mốc phục hồi;
  - thời gian từ lúc lỗi tới lúc phục hồi;
  - trạng thái các nút khác trong cùng khoảng, ví dụ "J1, J3–J5 vẫn đổi pha bình thường".
- **Thêm 1 file tổng `BAO_CAO_SU_CO.md`:** bảng mọi sự cố, kèm số lượng theo mã lỗi và theo nút.
- **Chỉ ghi điều có trong dữ liệu.** Thiếu dữ liệu thì ghi rõ là thiếu, không suy đoán, không điền số "trông hợp lý".
- Đường dẫn trong báo cáo phải là đường dẫn tương đối. Báo cáo không được chứa thông tin cá nhân.

**B. Kiểm.**
- Chạy trên `nut_khan_J2/mqtt.log`. Kết quả phải khớp `KET_QUA.md` ở đó:
  - ấn nút ở giây 12,0;
  - 14 lệnh bị REJECTED;
  - nhả nút ở giây 26,0;
  - xanh lại Bắc–Nam ở giây 31,0.
- Chạy trên `nut_hong_J3_clip45/mqtt.log`:
  - OFFLINE ở giây 12,4;
  - nối lại khoảng giây 42 và chạy FALLBACK_AUTONOMOUS.
- Viết vài test pytest nhỏ cho bước gom sự cố (venv `~/.cache/edgeflow-venv`).
- Thử đường SQLite: tạo DB tạm bằng chính `services/api/db.py` (gọi hàm `record_fault_event`…), không cần chạy Docker.

**C. Ghi lại.**
- Viết README ngắn trong `cong_cu_bao_cao/`.
- Thêm 1 dòng vào `KE_HOACH_DEPLOY.md`: sau mỗi lần thử sự cố trên sa bàn thật, chạy script để lấy bằng chứng.
- Cập nhật ghi nhớ.
- **Không commit, không push.**

## Không làm trong phiên này

- Không sửa `services/api`, `services/dashboard` hay code nào khác của đội. Nút "Xuất báo cáo" trên dashboard để sau, khi đội đồng ý.
- Không gửi thông báo qua email hay Telegram.

## Việc Hiển tự làm (để nhắc, không sửa code)

`/api/v1/system/reports` trong `services/api/main.py` (khoảng dòng 918–990, code của baolam) có số liệu không đo thật. Hiển cần báo đội sửa trước chung kết:
- `mean_wait_s = max(2.5, …)`;
- `throughput_per_min = max(45, …)`;
- log viết cứng "100% safety compliance verified (0 green conflicts)".

## Giới hạn

- Làm gọn, không quét rộng.
- Đọc phần cần của `db.py`, `flow_report.py`, không đọc hết file lớn.
- Kiểm đĩa trước: `df -h /System/Volumes/Data`.
