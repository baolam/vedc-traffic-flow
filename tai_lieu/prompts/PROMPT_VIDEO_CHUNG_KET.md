Trả lời bằng tiếng Việt. Mục tiêu phiên này: sửa clip demo tổng hợp sa bàn 5 nút EdgeFlow AI thành **bản dùng cho CHUNG KẾT VEDC 2026** (rất quan trọng). Bản hiện có (dựng 15/11, 3:21, độ dài này Hiển đã chấp nhận, **không cần rút ngắn**):
`thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo_tong_hop/video_demo_edgeflow_5nut.mp4`.

Đọc trước, chỉ đọc mục cần:
- Ghi nhớ `final-video-preferences.md`, `blender-5nut-scene.md` (mục "15/11 night").
- `thiet_ke_bao_cao/4.4_hinh_minh_hoa/blender/README_5nut.md`: các mục "Cảnh một nút mất kết nối", "Clip demo tổng hợp".
- Nguồn dựng trong `video_demo_tong_hop/`:
  - `kich_ban_clip.py`: nguồn duy nhất cho lời, đoạn cắt, chú thích.
  - `do_hoa_clip.py`: thẻ, phụ đề, khung nhấn.
  - `am_thanh_clip.py`: giọng TTS Linh, nhạc numpy.
  - `dung_clip.py`: dựng, có các cờ `--preview` và `--chi-am-thanh`.

## Hiển đã chốt (15/11, sau khi xem bản đầu)

1. **Demo hoàn toàn bằng 3D.**
   - Bỏ cảnh S6 "mạch thật" (dùng `demo_guiBTC/5.mp4`), bỏ `FOOTAGE_NUT_KHAN`, `Footage`, `footage_frame`.
   - Bỏ mọi dòng "mạch thật / đo 22/10" trong `LIMITS`, các thẻ và README.
   - Không đưa video thật hay video cũ nào vào clip.
2. **Bỏ "Trường Đại học FPT TP.HCM" ở mọi chỗ:**
   - câu đọc S0_2;
   - chip ở thẻ mở đầu;
   - dòng đội ở thẻ kết.

   Chỉ còn "Đội 31µF · VEDC 2026". Grep lại "FPT" trong cả thư mục sau khi sửa.
3. **Giọng:** giọng macOS "Linh" nghe không rõ và chậm. Dùng giọng thay thế như Hiển đã dùng trong dự án Bosch (`~/Documents/AI/Bosch`).
   - Dò có giới hạn: đọc `~/Documents/AI/Bosch/README.md` trước, rồi grep `edge-tts|edge_tts|Neural|piper|VieNeu|F5|tts` chỉ trong file `.py`, `.md`, `.json`, `.toml`. Bỏ qua `models/`, `node_modules`, `.git`, log.
   - Hiển đã ngắt một lần quét toàn thư mục vì quá rộng, nên không quét mù.
   - Tìm ra công cụ và tên giọng nào thì ghi lại.
   - Nếu là dịch vụ online (vd edge-tts): lời thoại là nội dung dự án công khai nên được gửi, nhưng không gửi thông tin cá nhân.
   - Nghe thử 2–3 giọng: tạo 1 câu mẫu cho mỗi giọng, đặt trong scratchpad, đưa đường dẫn cho Hiển chọn trước khi dựng. Có thể nhanh hơn ~10–15 % so với Linh 195 từ/phút.
   - Vẫn **không** giả giọng người thật.
4. **Dựng cảnh nút khẩn SAFE_STOP bằng 3D** (thay cảnh mạch thật), như các cảnh tình huống khác.

## Việc cần làm

**A. Cảnh nút khẩn 3D.** Thêm sự cố `--su-co nut_khan:J2:-:T+D` vào `blender/video_mo_phong_5nut.py`, theo mẫu `mat_mang` (`offline_state` / `fallback_step`, đã làm 15/11). Hành vi lấy đúng từ `vedc-traffic-flow/src/hardware/firmware/esp32_signal_controller.ino` (`enterFlash` / `serviceFlash` / `exitFlash`, ~dòng 496–545); **đọc code, không đoán**:
- Lúc ấn: cả 2 trục nháy vàng (500 ms sáng / 500 ms tắt), lệnh bị từ chối.
- Lúc nhả: vàng đứng cả 2 trục 3 s, rồi đỏ toàn phần 2 s, rồi xanh pha cuối cùng đã phục vụ.

Những điểm cần kiểm khi làm cảnh này:
- **Xe trong mô phỏng lúc nháy vàng:** cho xe coi như đỏ, giảm tốc và dừng trước vạch, để tránh 2 trục cùng vào ngã tư rồi đè nhau. Ghi rõ giả định này trong README.
- **Trạng thái tắt `-`:** kiểm `dung_canh_5nut.py` (`D.set_signal`), `hud_video_5nut.py` (`draw_signal_heads`, `phase_title`, `draw_node_card`) có nhận trạng thái `-` không; thiếu thì bổ sung, không phá các cảnh cũ.
- **Hồi quy:** không có cờ mới thì kịch bản cũ phải ra giống hệt (so JSON như đã làm 15/11).
- **Render:** clip ~40 s (400 khung × 0,73 s ≈ 5 phút), không cần hỏi lại.
- **Vòng kín:** `closed_loop_rehearsal.sh --fault J2:safe_stop@<T+4>+<D>`, khớp mốc video vì video bắt đầu ~4 s sau mốc log. Kiểm:
  - `ERR_SAFE_STOP_ENGAGED` / `RELEASED`;
  - health báo `SAFE_STOP`;
  - lệnh bị REJECTED trong lúc ấn;
  - 4 nút khác bình thường.

  Ghi kết quả vào `video_tinh_huong_5nut/bang_chung_vong_kin/nut_khan_J2`.
- **HUD:** hiện chip "NÚT KHẨN · nháy vàng" trên thẻ J2 của dashboard (giống chip offline của J3 trong `dung_clip.py`).

**B. Sửa kịch bản clip** (`kich_ban_clip.py`):
- Thay S6 bằng cảnh `sa_ban` nguồn `nut_khan`. Lời gợi ý: "Ấn nút khẩn ở J2: đèn chuyển ngay sang vàng nhấp nháy, mọi lệnh bị từ chối. Nhả nút, đèn đi đúng trình tự vàng ba giây, đỏ toàn phần hai giây, rồi mới xanh."
- Câu "mất camera hoàn toàn ... sau 6 giây" chuyển vào thẻ luật an toàn S6b dưới dạng chữ: "mất camera hoặc mất lệnh quá 5 s → dự phòng".
- Thêm nguồn `nut_khan` vào `SOURCES`.
- Bỏ "mạch thật" trong `LIMITS`; các cảnh sự cố ghi là "ESP32 ảo, cùng logic firmware".
- Font Be Vietnam Pro **không có "→"**, dùng "›".

**C. Giọng mới** trong `am_thanh_clip.py`: hàm `tts()` dùng công cụ tìm được; giữ cache theo nội dung câu; cập nhật dòng nguồn giọng ở thẻ kết và trong README.

**D. Dựng lại:**
- Chạy `--preview` trước; xem tấm ghép 2 ảnh/cảnh.
- Sau đó dựng đầy đủ, chạy nền vì mất khoảng 10–12 phút. Khung HUD cũ có cache trong scratchpad, có thể đã bị dọn; dựng lại mất ~2,5 phút.
- Lệnh dựng: xem đầu `dung_clip.py`. ffmpeg lấy qua `uv run -q --with imageio-ffmpeg`. Venv dùng `~/.cache/edgeflow-venv`, không dùng `/tmp`.
- Kiểm cuối:
  - trích 12 khung từ file mp4 ra tấm ghép và xem;
  - đo `ebur128` (tổng ≈ −16 LUFS);
  - grep "FPT" và "mạch thật" phải ra 0 kết quả trong `video_demo_tong_hop/` và `kich_ban_loi_thoai.md`.

**E. Cập nhật** README_5nut.md (cảnh nút khẩn, giọng mới, bỏ mạch thật) và các ghi nhớ. **Không commit, không push.**

## Chuẩn bị và giới hạn

- **Dọn tiến trình sót:** `lsof -nP -iTCP:18830`; `pgrep -fl "esp32_simulator|graph-control|services/vision/main.py|mosquitto -c"`.
- **Đĩa:** kiểm `df -h /System/Volumes/Data`; dưới 8 GB trống thì dừng, báo Hiển.
- **Chạy:** vòng kín chạy tuần tự, foreground, stdout vào `<out>/run.log`.
- **Chi phí:** Hiển cho phép bỏ qua giới hạn chi phí (15/11), nhưng vẫn làm gọn: không quét rộng, không đọc lại file lớn.
- **Giới hạn phải giữ ở thẻ cuối và README:**
  - video là render 3D mô phỏng;
  - vòng hở: xe không dừng theo đèn LED thật;
  - demo bằng video đặt `FAIRNESS_STUCK_AFTER_S=0` (số liệu luật KẸT 52/58/65 lấy từ lượt bật 15 s);
  - hộp đèn là hình vẽ minh họa, sa bàn thật là module LED nằm phẳng;
  - tốc độ xe là ước lượng;
  - các cảnh sự cố dùng ESP32 ảo, cùng logic firmware.
