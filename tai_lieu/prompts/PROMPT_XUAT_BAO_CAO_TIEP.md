Trả lời bằng tiếng Việt. Phiên này **làm tiếp** phần "Xuất báo cáo sự cố" của EdgeFlow AI (chung kết VEDC 25/11). Phiên 16/11 đã viết xong code, còn thiếu bước kiểm trên trình duyệt.

## Trạng thái (16/11, khoảng 01:30)

**Repo `vedc-traffic-flow`:**
- HEAD là `61d1bed` (= `origin/main`), commit của Hiển nằm sau `036ebcb` của baolam.
- Thay đổi dưới đây đều **chưa `git add`, chưa commit**, và đội đã đồng ý cho sửa:
  - `services/api/incident_report/` (mới): `__init__.py` (`tao_zip`, `dem_loi`, `nhan_gio_file`), `nguon_du_lieu.py`, `gom_su_co.py`, `viet_bao_cao.py`. Đây là bản chép của `VEDC/cong_cu_bao_cao/`, khác một điểm: giờ hiển thị theo `EDGEFLOW_REPORT_UTC_OFFSET_H` (mặc định 7).
  - `services/api/main.py`, 2 thay đổi:
    - endpoint mới `GET /api/v1/system/incident-report?from_ms=&to_ms=`, trả về file zip (400 nếu `from > to`, 404 nếu chưa có DB);
    - `/api/v1/system/reports` bỏ mức sàn `max(2.5)` và `max(45)` (trả `null` khi chưa có telemetry), thêm `mean_network_wait_time_is_estimate` / `_method`, bỏ `safety_compliance_rate_pct: 100` và dòng log "100% safety compliance", thay bằng `signal_faults_24h` đếm từ DB.
  - `services/dashboard/src/components/IncidentReportButton.jsx` (mới): ô chọn khoảng thời gian (15 phút, 1 giờ, hôm nay, toàn bộ) và nút tải zip, báo lỗi ngay cạnh nút.
  - `services/dashboard/src/pages/NetworkOverview.jsx`:
    - gắn nút ở header;
    - 2 thẻ KPI không còn hiện sai khi nhận `null` (thêm `hasWait` / `hasThroughput`, thêm nhãn "Ước lượng từ hàng chờ");
    - phụ đề trang bỏ chữ "certified safety compliance".
  - `services/dashboard/src/App.css`: thêm class `.spin` cho icon đang tải, tắt khi người dùng bật giảm chuyển động.
  - `tests/unit/test_api_incident_report.py` (mới, 5 test, dùng DB tạm). Đã sửa `tests/unit/test_actuator_safety_controls.py::test_system_aggregated_reports_endpoint`, vì test này khẳng định đúng con số 100% viết cứng.

**Kết quả test (venv `~/.cache/edgeflow-venv`):** 512 test, còn 2 cái hỏng, không do phần trên:
- `test_api_endpoints::test_get_benchmarks_list` hỏng sẵn vì `artifacts/sumo_benchmark_*` rỗng.
- `test_demo_mqtt_roundtrip::test_suite_also_covers_the_watchdog_when_asked`: phiên `vedc-6f` chạy lại thì PASS. Test dùng timing thu nhỏ 0,1×, nên rất nhạy với tải CPU. Phiên 16/11 thấy nó hỏng cả khi chạy riêng, nhưng lúc đó phiên kia đang chạy cả bộ test song song. Chưa kết luận được. Nếu cần thì chạy lại riêng lúc máy rảnh, ghi các dòng `[FAIL]`.

`tests/integration/test_end_to_end_latency.py` ghi đè `artifacts/end_to_end_latency_report.json` mỗi lần chạy. Chạy xong thì `git checkout -- artifacts/end_to_end_latency_report.json`.

## Việc cần làm

1. **Kiểm dashboard trên trình duyệt.** JSX mới chỉ được soát tay, chưa build: Mac không có `node_modules` của dashboard, và lệnh `npx esbuild` bị chặn.
   - **Hỏi Hiển trước** cách build:
     - (a) `npm ci` trong `services/dashboard`, khoảng vài trăm MB;
     - (b) `docker compose --profile hardware up -d --build api dashboard`. Docker CLI ở `/Applications/Docker.app/Contents/Resources/bin/docker`, chạy `open -a Docker` trước.
   - **Kiểm đĩa trước:** `df -h /System/Volumes/Data`, đang còn khoảng 12 GB. Dưới 8 GB thì dừng, xem ghi nhớ mac-disk-ram-guard.
   - Mở trang Network Overview bằng Playwright. Kiểm:
     - nút hiện ở header và không vỡ bố cục ở bề ngang 375, 768 và 1440 px;
     - bấm nút tải được file zip;
     - thẻ KPI hiện "—" và "CHƯA CÓ TELEMETRY" khi chưa có telemetry;
     - khi API tắt thì nút báo lỗi.
   - Sau `compose up` phải `curl localhost:8000/health` (xem ghi nhớ api-docker-db-crash).
2. **Thử zip với dữ liệu thật.** Nạp lượt diễn tập `thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_tinh_huong_5nut/bang_chung_vong_kin/nut_khan_J2/mqtt.log` vào DB, đúng cách làm trong `cong_cu_bao_cao/tests/test_bao_cao_su_co.py::test_duong_sqlite_ra_cung_ket_qua`. Gọi endpoint, rồi mở trang J2 trong zip. Phải ra:
   - ấn nút khẩn ở giây 12,0;
   - 14 lệnh bị từ chối "Safe-stop is engaged";
   - nhả nút ở giây 26,0;
   - đèn xanh lại ở giây 31,0;
   - giờ hiển thị theo UTC+7.
3. Chạy lại `pytest tests/unit tests/integration`. Báo kết quả bằng `--junitxml`, vì cấu hình pytest của repo không in dòng tóm tắt.
4. **Chỉ commit hoặc push khi Hiển yêu cầu.** Nếu Hiển yêu cầu: dạng `feat: incident report export + remove fake report metrics`, và chỉ add đúng các file kể trên.

## Lưu ý

- Logic gom sự cố có **2 bản**: `VEDC/cong_cu_bao_cao/` (ngoài git, đọc `mqtt.log` và SQLite) và `services/api/incident_report/`. Sửa quy tắc thì sửa cả hai, và chạy cả hai bộ test (`cong_cu_bao_cao/tests` có 10 test).
- Một phiên Claude khác (`vedc-6f`) có thể đang làm trên cùng repo, ở phạm vi graph-control và vision. Trước khi ghi file, xem `ListAgents` và `git status`.
- Phiên 16/11 tốn khoảng 60 USD. Làm gọn: không đọc lại cả file lớn (`main.py` khoảng 71K, `NetworkOverview.jsx` khoảng 49K), chỉ đọc đoạn cần.
