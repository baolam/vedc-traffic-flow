# Prompt: việc còn lại của video 5 nút

Dán phần dưới đường kẻ vào một phiên Claude Code mới, mở ở thư mục `~/Documents/AI/VEDC`.

---

Trả lời bằng tiếng Việt.

## Đọc trước

- `thiet_ke_bao_cao/4.4_hinh_minh_hoa/blender/README_5nut.md`: những gì đã xong ngày 14/11.
  - Đã có cảnh 5 nút, video demo 150 s, model cũ đạt recall 0,971.
  - Vòng kín trên Mac PASS 50/50.
- Ghi nhớ `blender-5nut-scene.md` và `fairness-guard-2026-11-14.md`.
- `NANG_CAP_CONG_BANG.md`.

## Việc cần làm

Làm theo thứ tự, báo ngắn sau mỗi bước.

1. **Cảnh tình huống**, mỗi cảnh một video ngắn 60–90 s, 1280×720, 10 fps, cùng camera và ROI với video chính.
   - (a) Một xe hỏng đứng yên chắn làn N của J1 suốt 60 s, các xe phía sau phải dừng sau nó.
     - Thêm sự kiện vào `video_mo_phong_5nut.py`, ví dụ cờ `--su-co xe_hong:J1:N:20+60`.
   - (b) Một vật che camera trên một nhánh, ví dụ tấm bìa che ROI `J2_E_IN` trong 30 s.
     - Nhãn và `roi_truth` vẫn tính xe thật bên dưới vật che, để chứng minh model đếm thiếu.
   - Chạy vòng kín cho từng cảnh bằng `closed_loop_rehearsal.sh --topology tabletop_5nut_v1 --source vision`.
     - Lần 1 với `FAIRNESS_STUCK_AFTER_S=0`, lần 2 để mặc định.
     - Báo đúng kết quả `flow_report`, kể cả FAIL.
     - So sánh: FairnessGuard có cho làn bị chặn hoặc bị che được phục vụ không.
2. **Video trình diễn** có chú thích cho bản 5 nút.
   - Sửa từ `video_demo/hud_video.py` (hiện chỉ cho 2 nút) thành bản mới `hud_video_5nut.py`.
   - Không vẽ số giây lên đèn trên sa bàn; số giây chỉ nằm trong khung dashboard (ghi nhớ `no-seconds-display-hardware`).
3. Tự xem lại mỗi video:
   - ghép tấm ảnh nhiều khung có vẽ nhãn;
   - kiểm khung đen, khung nhảy, xe đè nhau.

   Xem xong thì xóa khung tạm, chỉ giữ mp4 cuối và bằng chứng `flow_report`.

## Ràng buộc

- Máy yếu: trước mỗi lần render hay huấn luyện, kiểm `df -h /System/Volumes/Data` và `sysctl vm.swapusage`; còn dưới 8 GB trống thì dừng.
- Render khoảng 0,73 s/khung. Nếu cần huấn luyện lại model thì hỏi Hiển xem có dùng Kaggle không.
- Không commit, không push nếu Hiển không yêu cầu. Graph-control là code của baolam: không sửa khi chưa hỏi.
- Ghi rõ trong README: video là render 3D, vòng hở (xe không dừng theo đèn thật).
