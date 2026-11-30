# Mua sắm đợt 3: VEDC 2026, EdgeFlow AI (đội 31µF): 4 nút, bản đơn giản

Lập ngày 05/11/2026 cho chung kết (dự kiến 25/11, VKU Đà Nẵng). File nằm ngoài git.

**Phạm vi (Hiển, 05/11 chiều):**
- Trên bạt chỉ có ESP32 (trên đế ra chân 38P), Raspberry Pi 5, cụm đèn và xe mô hình. Video đưa vào Pi.
- Giữ đế ra chân ESP32. **Không dùng đế trụ MDF**: trụ dán thẳng xuống bạt như bán kết (Hiển 05/11).
- **Không mua** đồ cho mạch nguồn mini, jack X1, dây P-dọc, ke giữ ăng-ten.
- Nguồn: mỗi ESP32 cắm 1 cáp USB vào hub có nguồn riêng, đặt giữa mép trước bạt.

Số lượng lấy từ:
- tồn kho đợt 2 (`muasam_dot2_vedc.md`);
- chiều dài dây theo `python3 in_sa_ban/_nguon/hinh_hoc.py` (05/11): W = 819 mm, USB J1/J2 = 1621 mm, USB J3/J4 = 256 mm.

**Ngân sách:** Hiển 05/11: không lo ngân sách (không cần giữ trong 2 triệu của BTC).

**Đơn giá:**
- Không tra được giá trên web lúc soạn file: tìm kiếm không ra trang icdayroi hay Shopee nào.
- Món đã mua ở đợt 2 thì ghi **giá icdayroi đợt 2 (17/10)**, để tham khảo; phải kiểm lại khi đặt.
- Món mới để trống. **Không bịa giá:** khi đặt hàng thì điền vào cột "Đơn giá".

---

## 1. Danh sách mua

| # | Món | Tồn kho đợt 2 | Cần cho 4 nút | **Mua** | Đơn giá (đ) | Thành tiền | Mua ở |
|---|---|---|---|---|---|---|---|
| 1 | ESP32-DevKitC-32U (module WROOM-32U, ăng-ten ngoài): **thay cả 4 nút**, NodeMCU-32S cũ của J1, J2 bỏ (Hiển 05/11) | 0 | 4 | **5** (1 dự phòng) | | | icdayroi / Shopee |
| 2 | Đế ra chân ESP32 38P, **cùng shop, cùng bộ với board** | 0 | 4 | **5** | | | cùng shop món 1 |
| 3 | Ăng-ten dán FPC 2,4 GHz, có sẵn dây + đầu IPEX (U.FL) | 0 | 4 | **5** | | | Shopee |
| 4 | Mạch LED giao thông 5 V | 10 | 16 | **8** (2 dự phòng) | 10.000 (đợt 2) | 80.000 | icdayroi |
| 5 | Nhôm định hình 20 × 20 dài 20 cm (trụ + cần) | 4 (đã dùng cho J1, J2) | 8 | **5** (1 dự phòng) | 26.000 (đợt 2) | 130.000 | icdayroi |
| 6 | Nhôm định hình 20 × 20 dài 10 cm (lõi cụm đèn) | 2 (đã dùng) | 4 | **2** | 13.000 (đợt 2) | 26.000 | icdayroi |
| 7 | Ke góc vuông nhôm 20 × 20 | 10 | ~8 (2 ke chân trụ + nối cần mỗi nút) | **6** (bù cho 2 nút mới) | 5.000 (đợt 2) | 30.000 | icdayroi |
| 8 | Ốc chữ T M5 | 15 | | **10** | 1.000 (đợt 2) | 10.000 | icdayroi |
| 9 | Ốc M5 dài 10 mm (gói 10) | 2 gói | | **1 gói** | 4.000 (đợt 2) | 4.000 | icdayroi |
| 10 | Tán M5 + long đền M5 (gói 10) | 1 + 1 gói | | **1 + 1 gói** | 5.000 + 3.000 (đợt 2) | 8.000 | icdayroi |
| 11 | ~~Cắt 2 đế MDF~~: **BỎ**, trụ dán thẳng xuống bạt như bán kết (Hiển 05/11) | | | **0** | | | |
| 12 | Hub USB **có nguồn riêng** (adapter kèm), ≥ 4 cổng, adapter ≥ 5 V 2 A | 0 | 1 | **1** | | | Shopee |
| 13 | Cáp USB 2 m (U1, U2 → J1, J2), **đúng loại cổng của board 32U mua về** | 0 | 2 | **2** | | | cùng shop món 1 hoặc Shopee |
| 14 | Cáp USB 1 m (U3, U4 → J3, J4), đúng loại cổng của board | 3 micro-USB 1 m (đợt 2, đang dùng cho J1/J2 và Pi) | 2 | **2** | 20.000 (micro, đợt 2) | 40.000 | icdayroi |
| 15 | Router WiFi 2,4 GHz mini (**HỎI SAU:** thử hotspot 6 thiết bị trước, xem mục 2) | 0 | 0–1 | **0 hoặc 1** | | | Shopee |
| 16 | In bạt Hiflex mờ ≥ 440 g/m², 1240 × 1240 mm (thành phẩm 1200 × 1200, gấp viền) | | 1 | **1** | | | tiệm quảng cáo, mang `in_sa_ban/PHIEU_DAT_IN.pdf` trang 1 |
| 17 | Nút dừng khẩn LA38-11ZS Ø22 nấm đỏ (có NO + NC) cho J3, J4 (Hiển 05/11: mua thêm) | 2 (J1, J2) | 4 | **2** | 111.200 / 2 cái (Shopee đợt 2, chưa voucher) | 111.200 | Shopee |
| 18 | In decal nhãn A4 (`NHAN_DECAL_A4.pdf`) + bảng A1 dọc 594 × 841 bồi fomex 5 ly (`BANG_GIOI_THIEU_A1.pdf`) | | | 2 tờ + 1 bảng | | | cùng tiệm món 16 |
| | **Cộng phần đã có giá tham khảo (món 4–10, 14, 17)** | | | | | **439.200** | chưa gồm ship |

- **Ví dụ, không phải báo giá:** 439.200đ chỉ cộng các món có giá đợt 2. Món 1–3, 11–13, 15, 16, 18 chưa có giá.
- **Nút khẩn J3, J4 bắt buộc có** nếu giữ firmware hiện tại: cờ `SAFE_STOP_PRESSED_LEVEL=HIGH` (nút nối NC) làm board không cắm nút đọc HIGH = "đang ấn" và kẹt safe-stop. Nối J3, J4 cũng theo tiếp điểm NC như J1, J2.

**Không mua (đã có đủ hoặc bỏ theo bản đơn giản):**
- **CAT5e cho W3, W4:** cần 4 × 1,0 m. W1, W2 đã cắt; cuộn 5 m còn dư khoảng 2,7 m, đủ cho W3 + W4 (2 m). **Đo phần dư trước**: nếu dưới 2,1 m thì mua thêm 1 cuộn 5 m (đợt 2: 30.000đ trên Shopee).
- Breadboard, diode, cầu chì, domino, tụ 1000 µF, jack DC, adapter 5 V cho X1: bỏ theo bản đơn giản.
- **Dây Dupont cái–cái, băng keo vải:** còn 1 bẹ 40 sợi và 2 cuộn. Mua thêm 1 cuộn băng keo vải nếu 2 cuộn không đủ dán 2 cáp USB 2 m dọc bạt.

---

## 2. Lưu ý khi mua

1. **Board 32U có 2 kiểu khoảng cách hàng chân**: 0,9" (22,86 mm, kiểu DevKitC V4) và 1,0" (25,4 mm, nhiều bản clone).
   - Đế ra chân chỉ vừa một kiểu.
   - Nên **mua đế ra chân cùng shop, cùng bộ với board** (nhiều shop bán "ESP32-32U + đế 38P" theo combo), hoặc hỏi shop khoảng cách hàng chân trước khi đặt.
2. **Loại cổng USB của board 32U** (micro-USB hay USB-C) quyết định món 13–14.
   - Hỏi shop trước khi đặt cáp.
   - Nếu là micro-USB: 3 cáp micro 1 m đợt 2 có thể dùng thêm. Đếm lại xem cáp nào đang cắm J1, J2, Pi.
   - Cáp 2 m phải là **cáp có dây dữ liệu** (để nạp firmware), không phải cáp chỉ sạc.
3. **Hub USB:**
   - Phải có **adapter nguồn riêng**; hub lấy nguồn từ laptop không cấp đủ cho 4 ESP32 phát WiFi cùng đèn.
   - Ước tính 4 × ~250 mA ≈ 1 A, nên adapter ≥ 5 V 2 A là có dư.
   - Hub đặt ở ô in giữa mép trước, kích thước đang ước 100 × 30 mm. Hub to hơn nhiều thì phải sửa `USB_HUB` trong `hinh_hoc.py`.
4. **Router 2,4 GHz mini:**
   - Mạng thi là hotspot điện thoại. Bản 4 nút cần 6 thiết bị: 4 ESP32 + Pi + laptop.
   - iPhone thường giới hạn khoảng 5 kết nối hotspot.
   - **Thử trước khi mua:** nối cùng lúc 6 thiết bị vào hotspot "Công Thịnh", rồi xem cả 4 ESP32 có lên MQTT không. Đủ 6 thì không mua; thiếu thì mua 1 router mini 2,4 GHz.
5. **Ăng-ten FPC:** chọn loại 2,4 GHz đầu **IPEX-1 / U.FL** (đúng đầu của module WROOM-32U), dây khoảng 10–15 cm, có keo dán sẵn. Không chọn IPEX-4 / MHF4.

---

## 3. Kiểm khi hàng về

Bản in không cần đo (Hiển 05/11: bố trí như bán kết, ô xám chỉ là dấu đặt; bạt đã tắt chữ nháp). Chỉ còn:

- Phần CAT5e còn dư (đang ước 2,7 m, cần 2 m).
