Trả lời bằng tiếng Việt. Mục tiêu phiên này: **nâng cấp bộ bản vẽ mạch 5 nút (Phụ lục A, chung kết VEDC 2026)** để
đẹp và đầy đủ ít nhất bằng bộ bán kết. Hiển chê bộ 5 nút hiện tại "không đẹp, ít khung" so với bộ bán kết.

## Hiện trạng (16/11)

- Bộ 5 nút: `thiet_ke_bao_cao/3.3_kien_truc/EdgeFlow_ban_ve_mach_5nut.drawio` + `HA5.1–HA5.4*.png` + `.pdf`.
  Sinh bằng `_scripts/tao_drawio_ban_ve_mach_5nut.py --ghi-de` (file do Claude tạo 16/11, đội chưa sửa tay: vẫn so
  mtime trước khi ghi đè), xuất bằng `_scripts/xuat_hinh_ban_ve_mach_5nut.sh`. Dữ liệu + phép kiểm (chân firmware,
  cờ platformio, đường hàn PCB) ở `_scripts/ban_ve_5nut_chung.py`; mỗi tờ một module `to_5nut_a1…a4_*.py`.
  Xem trước 1 tờ không đụng file thật: `write_drawio(scratch, [m.page()])` rồi `drawio -x -f png -s 1.25`.
- Bộ bán kết (mẫu để so, **không ghi đè**): `EdgeFlow_ban_ve_mach.drawio`, PNG `HA.1`–`HA.4`. Mở cả 4 PNG cũ và 4 PNG
  mới, so từng tờ trước khi làm.
- Ghi nhớ liên quan: `report-figures-folder.md` (mục 16/11), `tabletop-print-tiles.md`, `procurement-status.md`.

## Vì sao bộ bán kết trông tốt hơn (đánh giá 16/11, kiểm lại bằng mắt)

1. **Mỗi tờ chia 3–5 khung đánh số ①②③** với tiêu đề rõ; bộ 5 nút chỉ A.1, A.4 có 2 khung, A.2/A.3 gần như 1 khối.
2. **Có hình minh họa giống thật**: breadboard + NodeMCU vẽ chi tiết, mặt đứng trụ theo tỉ lệ có đường kích thước,
   cụm đèn 4 mặt, bảng màu lõi cáp có ô màu, sơ đồ rẽ nhánh. Bộ 5 nút chủ yếu là hộp chữ nhật và lưới lỗ.
3. **A.1 cũ có bối cảnh hệ thống quanh mặt bằng** (router, máy chủ, nguồn, ổ cắm) và khung "danh mục tờ";
   mặt bằng gọn, ít chi tiết, chữ to. A.1 mới rối (20 module nhỏ, vòng nét đứt) và thiếu danh mục tờ.
4. **Bộ 5 nút còn nhiều khoảng trống chết** (A.4 dải y 840–930; A.3 hộp WAGO cao mà rỗng) và bảng nhỏ chữ.

## Việc cần làm (đề xuất, chốt với Hiển trước khi vẽ: giữ 4 tờ hay thêm A.5)

- **A.1**: mặt bằng gọn hơn (nét đậm, chữ ≥ 11 px, bỏ bớt chi tiết; chi tiết ngã tư để riêng) + hàng thiết bị ngoài
  bạt quanh mặt bằng (laptop, hotspot, adapter A/B/Pi, ổ cắm) như HA.1 + khung bảng cáp + khung **danh mục tờ** +
  khung ghi chú + ký hiệu. Giữ mã dây decal W1–W5, V1–V5, PA, PB, P1.
- **A.2**: chia khung ① bảng tín hiệu ② nguyên lý ③ nút khẩn NC (vẽ to, ghi trạng thái nhả/ấn/đứt dây) ④ tính dòng LED.
  Có thể thêm hình nhỏ board thật (theo ảnh 16/11: module ESP-32U + IPEX góc phải trên, CP2102, AMS1117-3.3, nút EN/Boot,
  micro-USB ở dưới, ~28 × 48 mm).
- **A.3**: vẽ minh họa adapter, jack DC cái vặn ốc, **WAGO 221-415 có 5 cần gạt cam**, dây V đi sao; khung bảng tải +
  sụt áp; khung quy tắc; bỏ hộp rỗng.
- **A.4**: ① mặt trên với ESP32 vẽ giống thật (không chỉ nét đứt) ② mặt dưới đường hàn ③ **mặt cắt lắp trên bạt theo
  tỉ lệ** (bạt, băng keo xốp, PCB 1,6 mm, rào cái ~8,5 mm, đế header đực, ESP32; có đường kích thước) ④ **bảng lõi cáp
  dẹt** (lõi 1–12, tách 3 dải 4 lõi GND R Y G; màu lõi cáp UL2468 thật: hỏi Hiển hoặc xem ảnh) ⑤ chi tiết đầu cáp
  hàn vào module đèn + cách dán module trên bạt. Lấp khoảng trống.
- Dùng lại thành phần `ban_ve_mach_chung.py` (nhan, bang, ghi_chu, chu_giai, kt_doc/kt_ngang, stencil điện tử đã render
  được). Xem `to_a4_tru.py`, `to_a1_tong_the.py` cũ để học cách vẽ minh họa (chỉ đọc; chúng không import được nữa vì
  `bo_tri.py` đã đổi).

## Giữ nguyên (đã kiểm, đừng làm sai)

- Chân: IO23/22/21 (NS R/Y/G), IO19/18/5 (EW), IO4 nút khẩn NC + INPUT_PULLUP, HIGH = ấn, đứt dây = dừng khẩn.
  Thứ tự chân + 2 hàng cách 10 lỗ **đã đối chiếu ảnh board thật 16/11**.
- 5 V vào thẳng chân 5V, không diode/cầu chì/tụ (Hiển chốt). Pi adapter USB-C riêng. PCB 5 × 7 là **đề xuất, chưa hàn**.
- Số còn là ước tính, phải ghi trên bản vẽ: trở trên module (chưa đọc; cần R ≥ 120 Ω), dòng 0,5 A/board, dây V
  2 + 2 lõi 24 AWG (đề xuất), vị trí module/nút khẩn trên bạt (đề xuất), chiều dài cáp (cáp dẹt 4 m sát nút:
  đủ nếu chùng ~10 %, thiếu nếu 30 %), LED cạnh nút EN chưa rõ là LED nguồn hay IO2, chiều dài board ~48 mm (ước từ ảnh).
- Arial không có "∥"; dùng dấu phẩy thập phân; khung tên "Đội 31µF · VEDC 2026", không ghi tên trường.

## Kiểm trước khi báo xong

Chạy generator (phải qua kiểm firmware/platformio/PCB), xuất PNG + PDF, xem từng tờ ở độ phân giải in **và** bản thu
nhỏ ~1000 px như khi chiếu, đặt cạnh tờ bán kết tương ứng để so. Không chồng chữ, không khoảng trống lớn. Kiểm
`df -h /` trước khi xuất. Không chạy Blender/train song song với phiên khác.
