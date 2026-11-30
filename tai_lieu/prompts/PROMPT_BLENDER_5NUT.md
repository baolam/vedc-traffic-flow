# Prompt: dựng lại cảnh Blender theo hệ thống 5 nút

Dán nguyên phần dưới đường kẻ vào một phiên Claude Code mới, mở ở thư mục `~/Documents/AI/VEDC`.

---

Trả lời bằng tiếng Việt. Nhiệm vụ: dựng lại cảnh Blender của sa bàn EdgeFlow AI theo **hệ thống 5 nút hiện hành**. Cảnh cũ là bạt 1200 × 600 mm, 2 nút, có trụ đèn; cảnh mới dùng để render hình minh họa và video đầu vào cho vision.

## Đọc trước khi làm (theo thứ tự)

1. `CLAUDE.md` ở thư mục này. Một số mục trong đó đã cũ (bạt 1200×600, trụ đèn, đế MDF); khi mâu thuẫn, tin các ghi nhớ mới hơn trong `~/.claude/projects/-Users-dominhhien-Documents-AI-VEDC/memory/`, nhất là:
   - `tabletop-print-tiles.md`
   - `two-pole-camera-design.md`
   - `no-seconds-display-hardware.md`
   - `mac-disk-ram-guard.md`
   - `todo-after-2026-11-09.md`
   - `fairness-guard-2026-11-14.md`
2. Hình học bản in 5 nút, là **nguồn đúng về kích thước**: `in_sa_ban/_nguon/` (`ve_tam_5nut.py`, `tao_5nut.py`, `noi_dung_5nut.py`) và `in_sa_ban/SA_BAN_BAT_1800x1200_5nut.pdf`. Lấy số đo từ code nguồn, không đo trên PDF.
3. Topology: `vedc-traffic-flow/contracts/topology/tabletop_5nut_v1.json`. Tên nút, hướng và approach ID phải khớp file này.
4. Cảnh Blender hiện có ở `thiet_ke_bao_cao/4.4_hinh_minh_hoa/blender/`: `bo_tri.py`, `dung_canh.py`, `tao_texture.py`, `dung_video.py`, `video_mo_phong.py`, `linh_kien_3d.py`. Đọc thêm `thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo/README.md` và `video_demo/video_ml.py` (sinh nhãn YOLO, ROI và huấn luyện).

## Hệ thống mới (đã chốt, không tự đổi)

- **Bạt Hiflex 1800 × 1200 mm, nằm ngang.** 3 cột × 2 hàng, đánh số theo hàng: J1 J2 J3 ở trên, J4 J5 ở dưới. Ô trước bên phải là **khu dân cư có bãi đỗ xe**, không phải nút thứ 6. Nhánh đông của J5 và nhánh nam của J3 đi vào khu dân cư.
- **Không có trụ đèn, tay đèn hay giá nhôm.** Module LED R/Y/G dán thẳng lên bạt bằng băng keo hai mặt ở cả 5 nút. **Không** có bảng đếm giây trên đèn.
- Thiết bị trên bạt:
  - 5 ESP32-DevKitC-32U, mỗi con cắm trên đế breakout 38P;
  - Raspberry Pi 5 (đặt gần J5);
  - 5 nút safe-stop;
  - 2 ô nguồn (adapter 5 V): NGUỒN A ở mép trước giữa J4–J5, NGUỒN B ở mép sau giữa J1–J2.
  - Không có hub USB.

  Vị trí từng thiết bị lấy từ `in_sa_ban/_nguon/`.
- **Sa bàn thật không lắp camera.** Vision đọc **file video**. Camera trong Blender chính là "camera ảo" quay video đó, nên phải nhìn bao quát cả 5 nút.
- Nút nào chạy AI, nút nào chạy chu kỳ cố định vẫn **chưa chốt**. Bản giới thiệu đang ghi J1/J2 dùng AI, J3–J5 dùng chu kỳ cố định (phương án A). Cảnh và video vẫn phải có xe ở cả 5 nút, ROI cho cả 5 nút.

## Việc cần làm

1. **Hỏi Hiển trước khi dựng** những điểm chưa rõ. Tối đa 4 câu, có kèm đề xuất mặc định:
   - Độ phân giải video: mặc định 1280×720 để Pi giữ được khoảng 4 fps. Bạt tỉ lệ 3:2 nên có thể cần 1280×854 hoặc letterbox.
   - Một camera nhìn cả 5 nút, hay 2 video riêng?
   - Có cần cảnh minh họa tình huống không (xem bước 6)?
2. **Bố trí:** tạo `bo_tri_5nut.py`, lấy số đo từ `in_sa_ban/_nguon/` (import hoặc chép hằng số, có ghi nguồn). Viết thêm một phép kiểm tự động so tọa độ 5 nút và độ rộng đường với code bản in.
3. **Texture mặt bạt:** dùng chính SVG/PNG sinh ra từ code bản in, để hình 3D giống hệt bạt sẽ in.
4. **Dựng cảnh:** tạo `dung_canh_5nut.py`, dùng lại `linh_kien_3d.py` (xe, ESP32, Pi, module LED).
   - Đèn ở mỗi nút đổi màu theo pha.
   - Ánh sáng giống ảnh chụp thật trong phòng.
   - Ghi ra **file mới** (`sa_ban_5nut.blend`, `renders_5nut/`). **Không ghi đè** `sa_ban_2tam*.blend`, `renders_2tam/` hay hình H4.x.
5. **Video demo:** tạo `dung_video_5nut.py`.
   - Xe chạy qua cả 5 nút, mật độ khác nhau theo hướng, có xe đi vào và ra khu dân cư.
   - Render EEVEE, dài 150 s, kèm một video kiểm tra riêng 60 s.
   - Sinh nhãn YOLO từ vị trí xe trong Blender (chiếu box 3D xuống khung hình).
   - Sinh ROI JSON đúng định dạng `vedc-traffic-flow/services/vision/rois/` cho `VISION_NODE_IDS=J1,J2,J3,J4,J5`.
6. **Cảnh tình huống (nếu Hiển đồng ý ở bước 1).** Mục đích là minh họa nâng cấp chống bỏ đói (`NANG_CAP_CONG_BANG.md`):
   - (a) Một xe hỏng đứng yên chắn làn N của J1 suốt 60 s.
   - (b) Một vật che camera trên một nhánh.

   Ghi rõ trong README: video là **vòng hở**, xe không dừng theo đèn thật. Khi chạy demo bằng video nên đặt `FAIRNESS_STUCK_AFTER_S=0`.
7. **Kiểm model.**
   - Chạy `vedc-traffic-flow/models/yolo11n_sa_ban.onnx` (huấn luyện ngày 18/10 trên cảnh 2 nút) lên video kiểm tra mới, đo precision/recall bằng nhãn Blender.
   - Recall ≥ 0,95 thì giữ model cũ.
   - Nếu thấp hơn: huấn luyện lại YOLO11n 1 lớp trên M1 (MPS), xuất ONNX `opset=12` ra **tên file mới**, ghi sha256 vào `models/SHA256SUMS`, và đặt `DETECTOR_NUM_CLASSES=1`, `DETECTOR_VEHICLE_CLASSES=0`.
8. **Chạy thử vòng kín trên Mac.**
   - Lệnh: `bash src/hardware/demo/closed_loop_rehearsal.sh --topology tabletop_5nut_v1 --source vision` với `VIDEO_SOURCE` là video mới, `ROI_CONFIG_PATH` là ROI mới.
   - Chấm bằng `flow_report.py`.
   - Báo đúng kết quả thật, kể cả FAIL.
9. Viết `README_5nut.md` cạnh các script. Nội dung: cách chạy lại từng bước, thông số video, kết quả đo model, giới hạn (vòng hở, ảnh render 3D chứ không phải ảnh camera, tốc độ chỉ là ước lượng).

## Ràng buộc

- Blender 5.2.1 ở `/Applications/Blender.app/Contents/MacOS/Blender`, không có trong PATH. Chạy nền: `Blender -b -P <script> -- <tham số>`. Cần Pillow thì dùng `uv run -q --with pillow python …`.
- **Máy hay đầy đĩa và hết RAM.** Trước mỗi lần render dài hoặc huấn luyện, kiểm `df -h /` và `sysctl vm.swapusage`. Còn dưới 8 GB trống thì dừng và báo Hiển.
- iCloud Drive đang đồng bộ `~/Documents`, nên đọc file có thể rất chậm. Lệnh nặng thì cho chạy nền, đừng chạy lại lệnh đang treo.
- Python hệ thống là 3.14. Dùng venv 3.11 (`uv venv -p 3.11 /tmp/edgeflow-venv`) cho code trong repo.
- Repo `vedc-traffic-flow` là của chung cả đội: **không commit, không push** nếu Hiển không yêu cầu. Không sửa `contracts/` hay service của người khác khi chưa hỏi.
- Không bịa số liệu. Chỗ nào là ước lượng thì ghi rõ là ước lượng.
- Phiên trước tốn nhiều chi phí vì chờ máy chậm. Làm theo từng bước, báo ngắn sau mỗi bước, và hỏi trước khi render dài hơn 10 phút.
