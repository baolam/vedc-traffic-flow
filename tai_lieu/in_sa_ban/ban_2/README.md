# In chung kết EdgeFlow AI: bạt 5 nút, standee, tờ rơi (đội 31µF)

**Trạng thái 16/11: bộ in chung kết gồm đúng 3 thứ, chờ đội duyệt nội dung trước khi mang ra tiệm.**

## File trong thư mục này

| File | Đưa tiệm? | Nội dung |
|---|---|---|
| `SA_BAN_BAT_1800x1200_5nut.pdf` | Có | Mặt bạt vector tỉ lệ 1:1, khổ 1840 × 1240 mm (gồm 20 mm tràn lề mỗi cạnh để gấp viền). Hình đã chốt, không sửa |
| `SA_BAN_BAT_1800x1200_5nut_40dpi.jpg` | Chỉ để xem | Ảnh xem trước bạt |
| `STANDEE_80x180.pdf` | Có | Standee cuốn 800 × 1800 mm tỉ lệ 1:1. 150 mm dưới cùng cuốn vào hộp đế: chỉ có nền trắng, không có chữ. Bản 4 (16/11, kiểu poster khoa học theo ý Hiển): tiêu đề + tóm tắt, Hình 1 render 3D sa bàn (`_nguon/anh/hinh1_sa_ban_3d.jpg`, Blender `--percent 200`), mục 1–5 (vấn đề, kiến trúc + khung hình YOLO, thuật toán + 3 công thức, an toàn), Hình 5 dashboard thật (`_nguon/anh/hinh5_dashboard.png`, chụp 17/11 khi chạy vòng kín 5 nút trên Mac, lúc J3 bị cắt Wi-Fi), Hình 6 trang chẩn đoán J1 (`hinh6_ap_luc_j1.png`) và thanh trạng thái vision dưới Hình 3 (`hinh3b_vision_status.png`, fps đo trên Mac); hai cột tự cân bằng bằng CSS columns, Bảng 1 sự cố, kết quả + biểu đồ SUMO có cả Max-Pressure, tài liệu tham khảo. Chữ STIX Two Text, nội dung 28–31 pt, chữ phụ ≥ 26 pt |
| `STANDEE_80x180_xem.jpg` | Chỉ để xem | Ảnh xem trước standee |
| `TO_ROI_A4.pdf` | Có | Tờ rơi A4 **in 2 mặt**, lề an toàn 8 mm. Mặt trước: vấn đề → giải pháp → kiến trúc → thế mạnh. Mặt sau: thuật toán, an toàn và chịu lỗi, đánh giá, triển khai thực tế, giới hạn |

`_khong_dung/` giữ bản cũ không còn dùng (không xoá): `NHAN_DECAL_A4.pdf`, `PHIEU_DAT_IN.pdf`, `POSTER_GIOI_THIEU_A1.pdf` (standee thay), `PHIEU_GIOI_THIEU_A4.pdf` (tờ rơi thay), `STANDEE_80x180_NHAP*`, bản 3 `STANDEE_80x180_ban3.pdf` + `trang_standee_ban3.py`, và HTML trung gian của chúng ở `_khong_dung/html_cu/`. Code sinh decal và phiếu đặt in (`trang_nhan_5nut.py`, `trang_phieu_5nut.py`) vẫn nằm trong `_nguon/` nhưng `tao_5nut.py` không gọi nữa.

## Nội dung (sửa 16/11)

- Chữ nằm ở `_nguon/noi_dung_5nut.py`; mỗi số có ghi nguồn trong chú thích (firmware, code graph-control/vision, biên bản vòng kín, `artifacts/benchmark_summary.md`).
- Ghi 2 trường (Trường Đại học FPT TP.HCM, Trường Đại học Công nghệ Kỹ thuật TP.HCM) và "Đội 31µF · VEDC 2026" (Hiển, 16/11).
- **Cả 5 nút J1–J5 do AI điều khiển** (Hiển, 16/11). Bằng chứng: video render 5 nút + 20 ROI (`rois_video_5nut_1280x720.json`), vòng kín 5 nút PASS 50/50 ngày 14/11, lặp lại 16/11 với model 2 lớp. Vòng kín đó dùng **ESP32 ảo**; trên phần cứng thật mới kiểm J1, J2 (22/10). Hai file in ghi rõ điều này.
- Mạng chung kết: **router Wi-Fi 2,4 GHz**, không ghi model.
- Chi phí ≈ 220.000 đ mỗi nút theo giá mua thực tế 11/2026 (ESP32 đã mua tại cửa hàng, Hiển 16/11).
- Thuật toán in theo đúng `EdgeFlowController` (`src/control/controllers.py`): áp lực `c·(q_vào − r·q_ra)`, nhìn trước 2 nút `max(Occ1, 0,7·Occ2) ≥ 0,82` thì chặn, cộng điểm chờ `0,06·t^1,1`; chống bỏ đói theo `fairness_guard.py` (đỏ ≤ 60 s khi có xe).
- Đánh giá SUMO lấy từ `artifacts/benchmark_summary.md` (12/10, 1 lần chạy mỗi ca). Tờ rơi ghi kèm: mạng HCM corridor không tính vì EdgeFlow chỉ cho 42–46 % số xe đi hết, và Max-Pressure cùng bộ chạy giảm 57–93 %.

## Còn cần đội quyết

- **Số SUMO:** bản 12/10 cũ hơn code EdgeFlow hiện tại, và Max-Pressure tốt hơn EdgeFlow ở 7/9 ca. Chạy lại benchmark với code mới (cần SUMO, máy khác) thì sửa `EVIDENCE`, `SUMO_ROWS`, `SUMO_NOTE`.
- **Độ chính xác model 2 lớp:** chưa có biên bản precision/recall, nên tờ rơi không in số này.
- **Xe máy quy đổi 0,3 xe con (`VISION_CLASS_PCU`):** code có trong working tree nhưng **chưa commit**, và `.env.rpi.example` để trống (mặc định mỗi xe tính 1). Demo phải đặt `VISION_CLASS_PCU=1.0,0.3` thì câu "Đếm đúng xe máy" mới đúng.
- **Mã QR hoặc liên hệ:** chưa đưa vào. Đội gửi link thật (repo, video demo) hoặc email nhóm thì thêm vào chân mặt sau tờ rơi.

## Bố trí bạt (đã chốt 08/11, không đổi)

- Không trụ: 4 module đèn mỗi nút dán thẳng lên bạt ở 4 góc cỏ sát ngã tư.
- ESP32-DevKitC-32U ở ô "ESP32 · Jn". Pi 5 ở ô "AI BIÊN · PI 5". Không hub USB: nạp firmware từng board ở nhà, chạy qua Wi-Fi.
- Nguồn: 2 adapter 5 V (NGUỒN A cấp J4, J5; NGUỒN B cấp J1, J2, J3), chia hình sao. Không nối 2 nguồn với nhau.
- Nối chân và kiểm từng nút: `vedc-traffic-flow/src/hardware/HUONG_DAN_LAP_RAP.md`. Danh sách mua: `../muasam_dot3_5nut_vedc.xlsx`.

## Sinh lại và tự kiểm

```bash
PATH=/opt/homebrew/bin:$PATH python3 in_sa_ban/_nguon/tao_5nut.py
```

- Dùng Python hệ thống, không cần thư viện ngoài. Cần Google Chrome và poppler (`pdftoppm`, `pdfinfo`, `pdffonts`).
- Script tự kiểm rồi exit 1 nếu có lỗi:
  - hình học bạt: ô thiết bị không chồng nhau, chữ cách mép bạt, sụt áp dây nguồn;
  - khổ trang, số trang, font nhúng;
  - PDF không mượn Helvetica/Times để vá chữ có dấu (xem lưu ý font bên dưới);
  - bố cục standee và tờ rơi, đo trong Chrome: chữ đè nhau, tràn khung, sát lề an toàn, xuống vùng hộp đế, standee chữ ≥ 26 pt.
- Muốn đổi chữ hay số thì sửa trong `_nguon/`, không sửa PDF. HTML trung gian nằm ở `_nguon/html/`.
- **Lưu ý font:** Avenir Next / Avenir Next Condensed ở weight Heavy (800–900) thiếu glyph cho ơ, ư có thanh. Khi in PDF, Chrome mượn dấu móc từ Helvetica nên chữ bị hở ("tớ i", "trự c"). Chữ có dấu chỉ dùng weight ≤ 700; riêng chữ "EdgeFlow AI" giữ 800.
- Bộ kiểm tự động không thay việc soát bằng mắt: xuất ảnh 200 dpi, cắt từng vùng và đọc lại trước khi gửi tiệm.
