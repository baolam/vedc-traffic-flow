# Bộ in chung kết EdgeFlow AI (17/11/2026)

| File | Dùng để |
|---|---|
| `STANDEE_80x180.pdf` | In standee cuốn 80 × 180 cm (xem nhanh: `STANDEE_80x180_xem.jpg`) |
| `TO_ROI_A4.pdf` | Tờ rơi A4 in 2 mặt cho BGK |
| `SA_BAN_BAT_1800x1200_5nut.pdf` | Bạt sa bàn 5 nút (không đổi) |
| `_nguon/` | Code sinh lại cả bộ; sửa chữ ở `_nguon/noi_dung_5nut.py`, không sửa PDF |

Sinh lại: `python3 in_sa_ban/_nguon/tao_5nut.py` (chạy từ thư mục cha của `in_sa_ban/`, cần Chrome và poppler). Phải ra đủ 26 dòng ĐẠT. Standee còn phải kiểm chữ thấp nhất ≤ 1640 mm vì 16 cm dưới cùng nằm trong hộp đế (hiện 1634 mm, gần như hết chỗ: thêm chữ thì phải bớt chỗ khác).

## Đã sửa ngày 17/11
- Standee: Hình 6 đổi từ trang chẩn đoán J1 (chữ quá nhỏ khi xem từ xa) sang bản đồ đồ thị TP.HCM trên dashboard; mục "Đưa ra đường thật" dẫn tới Hình 6. Chú thích Hình 5 bỏ "giây đã xanh" vì ảnh chụp lúc không nút nào xanh.
- Tờ rơi: "20 làn" → "20 vùng đếm / hướng vào"; bỏ ô "Đếm đúng xe máy … 0,3 PCU" (tính năng chưa commit, mặc định tắt), thay bằng ô "Chạy trên đồ thị TP.HCM"; công thức bỏ "(quy đổi PCU)".

## Cần đội xác nhận
1. **Nguồn vị trí 793 nút trên bản đồ TP.HCM (topology `hcm_realworld_v1`) lấy từ đâu?** Hiện chú thích chỉ ghi "793 nút, 5487 cạnh", màu hàng đợi là mô phỏng SUMO, chưa nối camera thật. Nếu đúng là vị trí camera giao thông thật thì có thể ghi mạnh hơn, kèm nguồn.
2. Ảnh dashboard ở Hình 5 có dòng "xe máy 0,3" (chữ ghi cứng trong `JunctionBoard.jsx`, chưa commit), trong khi quy đổi xe máy mặc định đang tắt. BGK hỏi thì trả lời là đang thử nghiệm, hoặc sửa dòng chữ đó rồi chụp lại.
3. Tờ rơi vẫn là kiểu cũ (font Avenir, nền tối), khác kiểu "bài báo" của standee. Muốn hai thứ cùng một bộ thì phải làm lại tờ rơi.
4. Số SUMO là bản chạy 12/10, mỗi ca 1 lần; Max-Pressure thuần tốt hơn EdgeFlow ở 7/9 ca, đã ghi thật trên cả hai bản in.
5. Chưa có QR / liên hệ trên bản in.
