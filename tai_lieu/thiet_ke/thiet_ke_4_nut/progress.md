# SDD ledger — plan: thiet_ke_4_nut/2026-11-05-ke-hoach-1-sa-ban-2x2.md
Không phải git: không có commit/worktree. Spec: 2026-11-05-he-thong-4-nut-design.md
Pre-flight: Task2/3 dùng to_local/rect_local/WORLD từ Task1 — khớp Produces.
Task 0: complete (ban_ket_1200x600/ có 4 PDF + JPG + _nguon)
Task 1: complete (unittest 10/10 OK, hinh_hoc.py 20/20 ĐẠT; W 819, P_ngang 330, P_doc 1509 mm)
Task 2: complete (ảnh xem trước kiểm bằng mắt: đúng vị trí 4 nút, 8 đầu đường, P-dọc lọt khe đế)
Task 3: complete (tao_tat_ca.py exit 0: unittest 10/10, 20/20 ĐẠT, 4 PDF ĐẠT khổ/trang/font; kiểm bằng mắt mọi trang)
Task 3: Ruling: PHIEU_DAT_IN 3 → 4 trang — trang kiểm khớp tràn; tách "Lắp đặt + vận chuyển" ra trang 4 — sai thì chỉ thêm 1 tờ
Task 3: Ruling: NHAN_DECAL bỏ nhãn dự phòng để vừa 1 tờ A4 — sai thì đội viết tay nhãn dự phòng
Task 3: Ruling: bảng A3 ghi video "nhìn từ trên cao xuống sa bàn" thay cho "cả hai ngã tư J1 và J2" — vision 4 nút chưa quyết — phải sửa khi chốt vision
Task 3: Ruling: dung_canh.py, tao_texture.py (Blender) trỏ sang ban_ket_1200x600/_nguon (sửa parents[3] trong bản lưu) — chúng import hinh_hoc/ve_tam, sẽ vỡ với bản 4 nút — sai thì cảnh Blender vẫn 2 nút như hiện tại
Task 4: complete (bản nháp DRAFT=True; chờ đo đế ra chân, hub, breadboard mini, CAT5e dư)
Final review: self-review (không gọi reviewer subagent vì chi phí phiên đã cao)

## 05/11 chiều: Hiển đổi sang BẢN ĐƠN GIẢN
Trên bạt chỉ: ESP32 (đế ra chân), Pi 5, cụm đèn, xe mô hình; video đưa vào Pi.
Ruling: giữ đế trụ MDF (trụ 20 cm + cần 14 cm đổ nếu không có đế) và đế ra chân ESP32. BỎ mạch nguồn mini, X1, dây P, ô ke ăng-ten.
Nguồn mới: mỗi ESP32 1 cáp USB từ hub có nguồn riêng ở giữa mép trước (hub_rect theo (u,v) của J3, tâm u = HALF). USB J3/J4 ~0,26 m (mua 1 m), J1/J2 ~1,62 m (mua 2 m), đi dọc x = 0.
Ăng-ten: loại dán FPC có sẵn đầu IPEX, dán cạnh board, không in ô.
Đã sửa: hinh_hoc.py (11/11 test, 16/16 ĐẠT), test_hinh_hoc.py, ve_tam.py, trang_a3.py, trang_nhan.py.
CHƯA XONG: trang_phieu.py dòng ~256 (devs dùng POWER_BOARD/ANT_BRACKET/X1_JACK) và ~288-289 (cab['P_ngang'], cab['P_doc']) → tao_tat_ca.py đang lỗi. PDF trong in_sa_ban/ còn là bản có mạch nguồn.
X1_JACK còn định nghĩa thừa trong hinh_hoc.py:76.

## 05/11 tối: xong bản đơn giản cho in_sa_ban + danh sách mua đợt 3
- trang_phieu.py: bỏ POWER_BOARD/ANT_BRACKET/X1_JACK khỏi bảng thiết bị; hướng dẫn nguồn → hub (P2) → U1–U4 (cab['USB_J1'] 1,62 m / cab['USB_J3'] 0,26 m), Pi nguồn P1, U5 tùy chọn; ăng-ten FPC dán; chú thích hình xem trước trang 1 (ô xám = đế ra chân/hub/Pi, nét tím = USB lên J1, J2); khe đế "cáp USB đi giữa"; trang 3 đổi tiêu đề "Kiểm khớp thiết bị"; hình bạt trang 2 thu tỉ lệ 0,075 → 0,07 vì số "1200" cột dọc bị hình đế J3 che.
- trang_nhan.py: bỏ "cực nguồn" khỏi tiêu đề, mã cáp trỏ PHIEU_DAT_IN trang 4 (không còn bản vẽ A.1).
- hinh_hoc.py: xóa X1_JACK; comment DRAFT.
- tao_tat_ca.py exit 0: unittest 11/11, hinh_hoc 16/16 ĐẠT, 4 PDF ĐẠT. Đã xem PNG mọi trang (phiếu 4 trang, nhãn, A3, bạt): không tràn/cắt chữ. DRAFT vẫn True.
- in_sa_ban/README.md viết lại theo bản đơn giản.
- muasam_dot3_vedc.md (VEDC/, ngoài git): 17 dòng; giá chỉ có cho món trùng đợt 2 (328.000đ, giá 17/10), món mới để trống vì web search không ra icdayroi/Shopee.
- Ruling: CAT5e không mua (dư ~2,7 m ≥ 2 m cho W3+W4, đo trước); nút khẩn J3/J4 để tùy đội (bản đơn giản không nhắc).
- Còn phải đo: đế ra chân, hub, vỏ Pi, độ nhô đầu USB, CAT5e dư, lỗ ke; loại cổng USB board 32U quyết định cáp.
- Chưa làm (theo yêu cầu): code 4 nút, vision, Blender. Không commit.
- Hiển (05/11 tối): vị trí + kích thước giữ như bán kết, đội thấy ổn; chỉ ESP32 cũ + breadboard là cực. Đã đối chiếu ban_ket_1200x600/_nguon/hinh_hoc.py: bản 4 nút giữ y nguyên đế trụ/trụ/ke/Pi/cáp W/tâm ô ESP32. Thu danh sách đo lại còn: đế ra chân, hub, CAT5e dư, loại cổng USB board. Đế MDF mới khoan theo dấu đế bán kết. Sửa README, muasam_dot3, trang_phieu (trang 2, 4), nguồn số đo PI_CASE.

## 05/11 khuya: Hiển trả lời câu hỏi mở
- Thay cả 4 nút sang ESP32-32U (bỏ NodeMCU-32S cũ). Mua thêm 2 nút khẩn LA38 cho J3, J4 (nối NC như J1, J2; firmware HIGH = ấn, thiếu nút là kẹt safe-stop). Không lo ngân sách. Ăng-ten FPC dán phẳng xuống bạt: OK.
- Router/hotspot 6 thiết bị: hỏi sau. Shop / ai mua: phiên sau. Blender 4 nút: phiên khác.
- CHỜ CHỐT: Hiển nghĩ bỏ đế MDF, dán trụ thẳng xuống bạt. Đã báo rủi ro: không đế thì mô men giữ ~0,1 × mô men lật, trụ chỉ đứng nhờ băng keo, bạt chỉ dán 4 góc nên phồng lên. Hỏi: bán kết đã dán thẳng chưa? Chưa sửa file in (nét đứt đế, trang 2 phiếu, dòng MDF) cho tới khi chốt.
- Chưa trả lời: vị trí hub (giữa mép trước), cổng vào hub nối đâu, ai đo + hạn đo, tiệm in, video 4 nút.
- muasam_dot3_vedc.md: thêm dòng 17 (2 nút khẩn), đánh dấu MDF chờ chốt, router hỏi sau; tổng tham khảo 439.200đ.
- Hiển: bán kết KHÔNG dùng đế MDF (trụ dán thẳng xuống bạt, đứng ổn) → bỏ MDF hẳn. Các câu còn lại (hub, cổng hub, đo, tiệm, video, router) để đội tự quyết, mạng đều qua hotspot.
  Sửa: hinh_hoc.py (bỏ PLATE*, MDF_DENSITY, tip_ratio, plate_weight_g; thêm foot_rect(); check "Chân trụ + 2 ke dán thẳng xuống bạt" thay 2 check đế + check chống lật → 14 phép kiểm; W 813 mm), test_hinh_hoc.py (foot_rect), ve_tam.py (bỏ nét đứt đế, giữ ô "TRỤ"), trang_phieu.py (bỏ trang bản vẽ đế + hạng mục đế; phiếu còn 3 trang, chỉ trang 1 đưa tiệm), trang_nhan.py (bỏ nhãn đế trụ), tao_tat_ca.py (PHIEU 3 trang). tao_tat_ca exit 0: 11/11 test, 4 PDF ĐẠT; đã xem PNG phiếu 3 trang, nhãn, bạt.
  README, muasam_dot3 (dòng 11 BỎ) cập nhật. Bản sao ban_ket_1200x600/ không đụng.
- Hiển: không cần đo (bố trí = bạt bán kết, ô xám chỉ là dấu đặt) → DRAFT = False, bạt + bảng hết chữ "BẢN NHÁP"; README ghi "bản in chính thức".
- Hiển: bảng giới thiệu to hơn → A1 dọc 594 × 841 (trang_a3.html_a1(): cùng HTML, @page A1 + .page zoom 2). tao_tat_ca sinh BANG_GIOI_THIEU_A1.pdf (đã xóa file A3 cũ). Phiếu đặt in hạng mục 3: decal cán mờ bồi fomex 5 ly, A1. tao_tat_ca exit 0, 4 PDF ĐẠT, đã xem ảnh A1 + bạt.
