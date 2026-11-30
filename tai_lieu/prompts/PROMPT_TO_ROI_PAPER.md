# Prompt cho phiên sau: làm lại TỜ RƠI A4 theo kiểu paper + bản đồ TP.HCM

> Dán nguyên phần dưới vào phiên mới (thư mục làm việc: `~/Documents/AI/VEDC`).

---

Làm lại **tờ rơi A4 hai mặt** (`in_sa_ban/TO_ROI_A4.pdf`) cho chung kết VEDC 2026, theo **đúng phong cách paper của standee bản 4** (đã làm xong 16–17/11). Đọc trước: `CLAUDE.md`, memory `tabletop-print-tiles.md`, `in_sa_ban/README.md`, `in_sa_ban/_nguon/trang_standee.py` (mẫu phong cách), `in_sa_ban/_nguon/trang_gioi_thieu_5nut.py` (tờ rơi hiện tại, hàm `html_to_roi_a4`), `in_sa_ban/_nguon/noi_dung_5nut.py` (mọi chữ; nhóm hằng `P_*` là của standee).

## Bối cảnh
- Tiêu chí chung kết: sáng tạo 20 %, hoàn thiện kỹ thuật (kể cả dashboard) 25 %, thực tế/ROI 20 %, demo + UX/UI 20 %, hỏi đáp 15 %. Tờ rơi là thứ BGK cầm về chấm, nên cần khoe dashboard và tính thực tế.
- Standee bản 4 dùng font STIX Two Text (+ STIX Two Math để vá mũi tên, ≤, ①, ✓), tiêu đề kiểu bài báo, tóm tắt, mục đánh số, Hình/Bảng có chú thích, tài liệu tham khảo [1]–[3], màu nhấn `#0F6B3F`. Tờ rơi phải trông cùng một bộ với standee.

## Việc cần làm
1. **Viết lại tờ rơi kiểu "bài tóm tắt mở rộng 2 trang"**, dùng lại hằng `P_*` và hình trong `in_sa_ban/_nguon/anh/`:
   - **Mặt trước:** tiêu đề, tóm tắt, Hình 1 (3D sa bàn), kiến trúc, thuật toán (3 công thức + hình áp lực).
   - **Mặt sau:** an toàn (bảng sự cố), kết quả (4 số + biểu đồ SUMO, có cả Max-Pressure; Max-Pressure tốt hơn ở 7/9 ca phải ghi thật), mục **Triển khai thực tế** có **bản đồ TP.HCM** và dải dashboard (`hinh5_dashboard.png`), giới hạn, tài liệu tham khảo.
   - Chi tiết hơn standee được (giữ bảng SUMO 6 ca của tờ rơi cũ). Chữ tối thiểu khoảng 7 pt, lề an toàn ≥ 5 mm (bộ kiểm hiện dùng 8 mm).
2. **Sửa 2 lỗi nội dung của tờ rơi cũ:**
   - Ô "Đếm đúng xe máy … 0,3 PCU": `VISION_CLASS_PCU` **chưa commit**, mặc định để trống. Bỏ đi, hoặc ghi là đang thử nghiệm.
   - "20 làn" → **"20 vùng đếm" / "20 hướng vào"** (`TIERS` trong `noi_dung_5nut.py`).
3. **Bản đồ TP.HCM:** đã chụp 2× (17/11), lưu ở `in_sa_ban/_nguon/anh/`:
   - `hcm_map.png`: bản đồ toàn màn hình, không có thanh header. **Ưu tiên dùng ảnh này.**
   - `hcm_page.png`: cả trang, có 4 thẻ số liệu, nhưng header ghi "four_intersection_v1 · Max-Pressure" vì lúc chụp không chạy hệ thống thật.
   - Hiển nhớ có **"ảnh biến thành các nút số"**. Có thể là các vòng tròn đánh số (cụm camera) khi thu nhỏ bản đồ Leaflet, `hcm_map.png` đã có. Cũng có thể là chế độ **"Bản đồ SUMO toàn màn hình"** ở trang Overview (nút "Chế độ hiển thị"), hoặc trang `Open Full Map` = `http://localhost:8000/api/v1/map/hcm-cameras`. **Chụp thêm các dạng này rồi hỏi Hiển chọn.**
   - **Chú thích phải đúng:** đồ thị 793 nút, 5487 cạnh (topology `hcm_realworld_v1`). Màu hàng đợi và "257 nút tắc" là **mô phỏng SUMO**, chưa nối camera thật. **Nguồn vị trí 793 camera chưa kiểm**: file topology chỉ có nodes/edges, cần hỏi đội (nhiều khả năng baolam). Trước khi hỏi, đừng viết "camera thật của TP.HCM".
4. **Hỏi Hiển:** có thay **Hình 6 của standee** (trang chẩn đoán J1, `hinh6_ap_luc_j1.png`) bằng bản đồ TP.HCM không. Standee **đã kín chỗ**: chữ thấp nhất 1633/1640 mm, nên chỉ được thay, không thêm.

## Cách chạy và kiểm
- Sinh cả bộ: `python3 in_sa_ban/_nguon/tao_5nut.py` (cần đủ **26 dòng ĐẠT**, exit 0). Sau đó chụp PDF bằng `pdftoppm` và xem từng vùng phóng to.
- **Bộ kiểm bố cục không bắt được chữ bị khối khác đè.** Phải đo thêm chữ thấp nhất bằng `pdftotext -bbox` (standee ≤ 1640 mm, tờ rơi ≤ 297 − lề). Kiểm font: `pdffonts` không được có Helvetica/Times. Ký tự U+2060 do `e()` sinh ra kéo Times vào; xem `_keep_ranges` trong `trang_standee.py`.
- **Chụp dashboard thật** (không cần Docker):
  - Bản build có `node_modules`: `/private/tmp/claude-501/-Users-dominhhien-Documents-AI-VEDC/13023f76-8e1e-4d03-bee8-3800ca4155bb/scratchpad/dash/`. Đồng bộ `src` từ `vedc-traffic-flow/services/dashboard/src` rồi chạy `npx react-scripts build` (khoảng 15 s). Scratchpad có thể đã bị dọn: khi đó phải `npm ci` lại, nhớ kiểm ổ đĩa trước.
  - Phục vụ SPA: `http.server` trả 404 cho `/intersections/...`, nên dùng server có fallback về `index.html`. Bản cũ ở scratchpad phiên 82638223 (`dash_run/spa.py`); nếu mất thì viết lại khoảng 10 dòng.
  - API: `cd vedc-traffic-flow/services/api && MQTT_HOST=127.0.0.1 MQTT_PORT=18850 EDGEFLOW_TOPOLOGY=tabletop_5nut_v1 EDGEFLOW_DB_PATH=<scratch>/ui.db /tmp/edgeflow-venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000`.
  - Dữ liệu sống: `closed_loop_rehearsal.sh --topology tabletop_5nut_v1 --controller edgeflow --source vision --model models/yolo11n_sa_ban.onnx --port 18850` với `VIDEO_SOURCE=thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo_5nut/video_demo_5nut_150s.mp4 VISION_NODE_IDS=J1,J2,J3,J4,J5 ROI_CONFIG_PATH=services/vision/rois/rois_video_5nut_1280x720.json DETECTOR_NUM_CLASSES=1 DETECTOR_VEHICLE_CLASSES=0 VISION_FPS=10 FAIRNESS_STUCK_AFTER_S=0 PY=/tmp/edgeflow-venv/bin/python`. Thêm `--fault J3:wifi_drop@45+60` để có cảnh sự cố.
  - Chụp: Chrome headless `--window-size=1920,1200 --force-device-scale-factor=2 --virtual-time-budget=8000 --screenshot=...`.
  - Lớp cảnh báo nút khẩn chụp ra bị mờ, không dùng. Trang Control & Tuning để mặc định "Max-Pressure" trong khi chạy EdgeFlow, đừng dùng nếu chưa chỉnh.
  - Fps của vision đo trên Mac (8,4 fps). Trên Pi 5 đo được 4,4 fps (21/10). Luôn ghi rõ máy đo.
- **Mac yếu:** kiểm `df -h /System/Volumes/Data` và `sysctl vm.swapusage` trước khi chạy nặng. Còn dưới 8 GB trống thì dừng. **Không** rebuild Docker. Tắt hết tiến trình nền khi xong (`pkill -f esp32_simulator.py; pkill -f uvicorn; pkill -f spa.py`).

## Quy tắc
- Mọi số phải có nguồn: code, biên bản, `artifacts/benchmark_summary.md`. Không bịa. Không chép CCCD, SĐT, email.
- Sửa chữ ở `noi_dung_5nut.py`, không sửa PDF. Bản cũ chuyển vào `in_sa_ban/_khong_dung/`, không xoá.
- Xong thì cập nhật `in_sa_ban/README.md` và memory `tabletop-print-tiles.md`. Báo Hiển những gì chưa kiểm được.
