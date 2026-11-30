# Báo cáo sự cố tự động (EdgeFlow AI)

Đọc dữ liệu thô của một lượt chạy và viết báo cáo sự cố bằng markdown, người không chuyên đọc được. Thư mục này nằm **ngoài git** và không sửa code nào của đội. Chạy bằng Python 3.11, chỉ dùng thư viện chuẩn.

## Chạy

```bash
# Lượt diễn tập vòng kín, hoặc log ghi trên sa bàn thật bằng:
#   mosquitto_sub -h <broker> -v -F '%U %t %p' -t 'edgeflow/v1/#' | tee run.log
python3 cong_cu_bao_cao/bao_cao_su_co.py --mqtt-log <mqtt.log> --out <thư mục>

# SQLite của API: mặc định vedc-traffic-flow/data/edgeflow.db, hoặc file mà EDGEFLOW_DB_PATH trỏ tới
python3 cong_cu_bao_cao/bao_cao_su_co.py --db <edgeflow.db> --tu "2026-11-20 09:00" --den "2026-11-20 09:30" --out <thư mục>
```

`--tu` và `--den` tính theo giờ của máy chạy script, áp dụng được cho cả 2 nguồn. DB được mở ở chế độ chỉ đọc, nên chạy được khi API vẫn đang chạy.

Kết quả gồm:
- `BAO_CAO_SU_CO.md`: bảng mọi sự cố, số lỗi theo mã, số sự cố theo nút, và cảnh báo khi nhiều nút gặp sự cố cùng lúc.
- `su_co_NN_<nút>.md`: mỗi sự cố một trang, gồm:
  - tóm tắt 1 câu;
  - các mốc: bắt đầu, báo HEALTHY lại, đèn xanh lại, nhận lệnh lại, phục hồi;
  - lệnh bị từ chối theo lý do, và lệnh không có ACK;
  - dòng thời gian;
  - trạng thái các nút khác trong cùng khoảng.

Mỗi lần chạy, các trang `su_co_*.md` cũ trong thư mục `--out` bị xóa để không lẫn với lần trước.

## Quy tắc gom sự cố

- **Bắt đầu:** gặp lỗi `signal_fault` mức WARNING, CRITICAL hoặc ERROR, hoặc health có status khác `HEALTHY` / `STARTING` (`OFFLINE`, `SAFE_STOP`, `FALLBACK_AUTONOMOUS`…).
- **Kết thúc (phục hồi):** sau tin bất thường cuối cùng, nút đã báo `HEALTHY` **và** đã có một ACK `APPLIED`. Mốc phục hồi là lúc điều kiện thứ hai được thỏa. Dịch vụ `vision` không nhận lệnh nên chỉ cần `HEALTHY`.
- **Chưa phục hồi:** tới cuối dữ liệu vẫn chưa thỏa hai điều trên.
- Lỗi mức INFO (`ERR_MIN_GREEN_VIOLATION`, `ERR_SAFE_STOP_RELEASED`) không mở sự cố mới. Chúng vẫn hiện trong dòng thời gian và được đếm trong bảng mã lỗi.
- Báo cáo chỉ ghi điều có trong dữ liệu. Thiếu dữ liệu thì ghi "không thấy trong dữ liệu".

## Lưu ý khi đọc báo cáo

- **Cuối mỗi lượt diễn tập**, cả 5 nút đều báo `ERR_COORDINATOR_TIMEOUT` và vision báo `OFFLINE`. Đó là lúc script dừng graph-control và vision, không phải lỗi. Báo cáo vẫn liệt kê các mục này là "chưa phục hồi" và gắn cờ "cùng lúc ở nhiều nút". Muốn bỏ thì cắt bằng `--den`.
- **Giờ trong `mqtt.log`** là giờ máy ghi log nhận tin. Lỗi được gửi trễ (ví dụ ESP32 xếp hàng lỗi trong lúc mất WiFi) có ghi thêm giờ thiết bị.
- **Giờ trong SQLite** là `timestamp_ms` của từng tin:
  - lỗi, health và ACK theo giờ thiết bị;
  - lệnh theo giờ graph-control;
  - LWT `OFFLINE` theo giờ API nhận.

  Các đồng hồ này có thể lệch nhau.
- Đường dẫn nguồn in trong báo cáo là đường dẫn tương đối. Nếu phải lùi quá 3 cấp thư mục, báo cáo chỉ ghi `<thư mục>/<file>` để không lộ đường dẫn tuyệt đối.

## Kiểm

```bash
~/.cache/edgeflow-venv/bin/python -m pytest cong_cu_bao_cao/tests -q
```

Có 10 test (16/11: 10 pass):
- gom sự cố trên dữ liệu tự dựng;
- đối chiếu 2 lượt vòng kín trong `thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_tinh_huong_5nut/bang_chung_vong_kin/`:
  - nút khẩn J2: ấn ở giây 12,0, 14 lệnh bị từ chối "Safe-stop is engaged", nhả ở giây 26,0, xanh lại ở giây 31,0;
  - J3 mất WiFi: OFFLINE ở giây 12,4, có kết nối lại ở giây 42,0 với `FALLBACK_AUTONOMOUS`, phục hồi sau 32,7 s;
- đường SQLite: nạp log J2 qua chính `services/api/db.py` (các hàm `record_*`) rồi đọc lại, ra cùng kết quả.

## Tệp

| Tệp | Việc |
|---|---|
| `bao_cao_su_co.py` | CLI |
| `nguon_du_lieu.py` | Đọc `mqtt.log` và SQLite, đưa về cùng dạng `SuKien` |
| `gom_su_co.py` | Gom sự kiện thành sự cố, đếm lệnh bị từ chối và lệnh không có ACK, hoạt động của nút khác |
| `viet_bao_cao.py` | Viết markdown |
| `tests/` | pytest |

## Bản trong API (16/11, đội đã đồng ý)

Logic này đã được chép vào repo ở `vedc-traffic-flow/services/api/incident_report/` (chưa commit):
- endpoint `GET /api/v1/system/incident-report?from_ms=&to_ms=` trả về file zip;
- nút "Xuất báo cáo sự cố" ở đầu trang Network Overview của dashboard.

Hai bản khác nhau một điểm: trong API, giờ hiển thị theo `EDGEFLOW_REPORT_UTC_OFFSET_H` (mặc định 7) vì container chạy UTC. **Sửa quy tắc gom sự cố thì sửa cả hai bản** (`gom_su_co.py`, `viet_bao_cao.py`, `nguon_du_lieu.py`).
