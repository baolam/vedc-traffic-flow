# Prompt: làm tiếp phần chống bỏ đói (fairness guard)

Dán nguyên phần dưới đường kẻ vào một phiên Claude Code mới, mở ở thư mục `~/Documents/AI/VEDC`.

---

Trả lời bằng tiếng Việt. Làm tiếp việc nâng cấp chống "bỏ đói" một hướng đường (phiên 14/11). Đọc trước:
- `NANG_CAP_CONG_BANG.md`, đặc biệt mục "Trạng thái kiểm thử": danh sách file đã sửa, số liệu, checklist phần cứng.
- Ghi nhớ `fairness-guard-2026-11-14.md`.

Trạng thái lúc giao việc (14/11 tối):
- Firmware J1 và J2 build thành công. Chưa nạp board; đội chưa có ESP32 và Pi.
- Bộ test nhắm vào phần đã sửa: **114/114 pass**. Gồm `test_fairness_guard`, `test_motion_estimator`, `test_demo_esp32_logic`, `test_hardware_firmware_spec`, `test_graph_control_guards`, `test_esp32_fault_handling`, `test_vision_runtime`.
- **Toàn bộ bộ test đã chạy xong** (479 test): 477 pass, 2 fail, 5 skip. Hai ca fail không do thay đổi 14/11; chi tiết ở `NANG_CAP_CONG_BANG.md`. **Bỏ qua bước 2–3 bên dưới**, trừ khi code đã đổi thêm.
- Mọi thay đổi **chưa commit**.

Việc cần làm:
1. Kiểm `df -h /` và `sysctl vm.swapusage`. Đĩa còn dưới 8 GB trống thì báo Hiển trước.
2. Chạy toàn bộ bộ test dưới dạng lệnh nền (dùng `run_in_background`, không ngồi chờ):

   ```bash
   cd vedc-traffic-flow && uv run -q -p 3.11 --no-project --with pytest --with pydantic --with pydantic-settings \
     --with pyyaml --with jsonschema --with networkx --with paho-mqtt --with fastapi --with uvicorn --with websockets \
     --with requests --with scikit-learn --with scipy --with numpy --with opencv-python-headless --with httpx \
     --with torch --with traci --with sumolib --extra-index-url https://download.pytorch.org/whl/cpu \
     python -m pytest tests/unit tests/integration -q -p no:cacheprovider --junitxml=<scratchpad>/full.xml
   ```

   Đếm kết quả bằng thuộc tính `tests`/`failures`/`errors`/`skipped` trong `full.xml`, vì cấu hình pytest của repo không in dòng tóm tắt. Mốc so sánh cũ: 412 test, 0 fail, 5 skip.
3. Ca nào fail thì phân loại trước khi sửa:
   - lỗi do thay đổi 14/11 (`fairness_guard`, `motion_estimator`, `perception_engine`, `esp32_simulator`, firmware) thì sửa;
   - lỗi có sẵn trên `main`, hoặc `TimeoutError` khi đọc file do iCloud, thì chỉ báo lại, không sửa.

   Lưu ý: `mean_speed_mps` của vision giờ là tốc độ đo thật (0 khi xe đứng yên), không còn ≥ 0,5. Test hoặc dashboard nào giả định giá trị cũ thì báo Hiển trước khi sửa.
4. (Nếu còn thời gian) chạy vòng kín 2 nút trên Mac bằng ESP32 ảo:

   ```bash
   bash src/hardware/demo/closed_loop_rehearsal.sh
   ```

   Đặt `PY` là Python của venv có đủ thư viện. Kỳ vọng vẫn PASS. Chạy thêm `--topology tabletop_5nut_v1`.
5. Cập nhật mục "Trạng thái khi dừng" trong `NANG_CAP_CONG_BANG.md` và ghi nhớ `fairness-guard-2026-11-14.md` theo kết quả thật.
6. **Không commit, không push** nếu Hiển không yêu cầu. graph-control là code của baolam: Hiển chỉ đồng ý sửa trong đợt 14/11; sửa thêm thì hỏi trước.

Máy chậm vì iCloud Drive đồng bộ `~/Documents`: một lượt 114 test mất khoảng 10 phút, build firmware mất khoảng 22 phút. Nếu lệnh đọc file treo thì đừng chạy lại song song; chờ thông báo của lệnh nền.
