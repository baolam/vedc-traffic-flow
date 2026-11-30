# Lời thoại và phụ đề: clip demo tổng hợp EdgeFlow AI 5 nút

Tổng thời lượng **3:11.4**. File này do `dung_clip.py` sinh ra từ `kich_ban_clip.py`; muốn sửa lời thì sửa `kich_ban_clip.py` rồi dựng lại. Giọng: giọng máy edge-tts vi-VN-NamMinhNeural (+10%). Toàn bộ hình sa bàn là render 3D mô phỏng.

## S0 · 0:00.0–0:13.0 · mo_dau

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 0:00.6 | Chờ đèn đỏ thật lâu, trong khi **hướng kia không có xe nào**? | Bạn đã bao giờ phải chờ đèn đỏ thật lâu, trong khi hướng bên kia chẳng có chiếc xe nào? |
| 0:05.0 | **EdgeFlow AI**: hệ thống đèn giao thông ước lượng lưu lượng xe để quyết định hướng và thời gian xe được đi | Đây là EdgeFlow AI của đội 31 micro Fara: hệ thống đèn giao thông ước lượng lưu lượng xe, để quyết định hướng và thời gian xe được đi. |

## S1 · 0:13.0–0:31.0 · so_do

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 0:13.6 | Camera nhìn **toàn bộ sa bàn 5 ngã tư** (bản demo: video mô phỏng 3D) | Một camera nhìn toàn bộ sa bàn năm ngã tư. Bản demo dùng video mô phỏng ba chiều. |
| 0:19.5 | Raspberry Pi 5 chạy **YOLO** nhận ra **ô tô và xe máy** đang chờ ở từng hướng | Raspberry Pi năm chạy mô hình YOLO, nhận ra ô tô và xe máy đang chờ ở từng hướng. |
| 0:24.4 | Bộ điều khiển **EdgeFlow** chọn pha, gửi lệnh qua WiFi tới **5 ESP32** | Bộ điều khiển EdgeFlow nhận số liệu qua MQTT, chọn pha, rồi gửi lệnh xuống năm ESP32. |

## S1b · 0:31.0–0:48.9 · Vùng đếm xe (ROI)

Hình: chinh 60.0–77.9 s

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 0:31.6 | AI chỉ đếm xe trong **vùng đếm (ROI)**: đoạn đường ngay trước vạch dừng | AI chỉ đếm xe trong các vùng đếm, gọi là ROI: đoạn đường ngay trước vạch dừng của mỗi hướng. |
| 0:36.6 | Mỗi ngã tư **4 vùng**, cả sa bàn **20 vùng**. Con số = lượng xe AI đang thấy | Mỗi ngã tư bốn vùng, cả sa bàn hai mươi vùng. Con số trên vùng là lượng xe AI đang thấy. |
| 0:42.7 | Xe máy tính **0,3 xe con**: hàng chờ là **lưu lượng quy đổi**, không chỉ đếm đầu xe | Một xe máy được tính bằng không phẩy ba xe con, nên hàng chờ là lưu lượng quy đổi, không chỉ đếm đầu xe. |

## S2 · 0:48.9–1:13.9 · Bình thường: trước và sau khi bật AI

Hình: chinh 33.0–58.0 s

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 0:49.5 | Lúc đầu: **chu kỳ cố định** 20 giây mỗi hướng, có xe hay không cũng vậy | Lúc đầu, đèn chạy chu kỳ cố định: hai mươi giây mỗi hướng, dù hướng đó không có xe. |
| 0:56.1 | **Bật EdgeFlow AI**: hướng nào nhiều xe chờ hơn được xanh trước | Bật EdgeFlow AI. Giờ hướng nào có nhiều xe chờ hơn sẽ được đèn xanh trước. |
| 1:01.5 | Mỗi ngã tư tự quyết theo số xe của chính nó, cập nhật **mỗi giây** | Mỗi ngã tư quyết định theo số xe của chính nó, cập nhật mỗi giây. |

## S3 · 1:13.9–1:43.4 · Tình huống: xe hỏng chắn làn

Hình: xe_hong 24.0–34.0 s, xe_hong 66.0–77.0 s, vuot 32.8–41.3 s

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 1:14.5 | Sự cố: **xe hỏng** đứng yên ngay trong vùng đếm hướng Bắc của J1 | Sự cố: một xe hỏng đứng yên ngay trong vùng đếm hướng Bắc của ngã tư J1. |
| 1:24.1 | Chỉ đếm xe thì đèn **xanh mãi cho làn kẹt**, tới mức tối đa 60 giây | Nếu chỉ đếm xe, đèn sẽ xanh mãi cho làn bị kẹt, tới mức tối đa sáu mươi giây. |
| 1:28.8 | EdgeFlow: **15 giây xanh mà không xe nào qua** › đánh dấu KẸT, nhường xanh | EdgeFlow thì khác: mười lăm giây xanh mà không xe nào đi qua, làn đó bị đánh dấu là kẹt, và đèn xanh được nhường cho hướng có xe thật. |
| 1:35.9 | Xe phía sau **vượt được**: vùng đếm vẫn có chuyển động, không đánh dấu nhầm | Còn khi xe phía sau vượt được xe hỏng, vùng đếm vẫn có chuyển động, nên hệ thống không đánh dấu nhầm. |

## S4 · 1:43.4–2:01.4 · Tình huống: camera bị che một phần

Hình: che 27.0–45.0 s

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 1:46.6 | Vật che camera ở **hướng Đông của J2**: AI không nhìn thấy xe ở đó | Nếu có vật che camera ở hướng Đông của ngã tư J2, AI không nhìn thấy xe ở đó. |
| 1:51.5 | Không tin là "0 xe": báo **không quan sát được**, vẫn chia xanh mỗi chu kỳ | Hệ thống không tin là không có xe. Nó báo vùng này không quan sát được, và vẫn chia đèn xanh cho hướng đó mỗi chu kỳ. |

## S5 · 2:01.4–2:27.9 · Tình huống: một nút đèn mất kết nối

Hình: nut 6.5–25.5 s, nut 36.5–44.0 s

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 2:02.7 | ESP32 của **J3 mất WiFi**: không nhận lệnh, không trả lời | Bây giờ, ESP32 của ngã tư J3 bị mất WiFi: không nhận lệnh, không trả lời. |
| 2:08.4 | 4 ngã tư khác **vẫn chạy bình thường**. J3 sau 5 giây tự chạy **dự phòng 15 giây/pha** | Bốn ngã tư còn lại vẫn chạy bình thường. Sau năm giây không có lệnh, J3 tự chạy chu kỳ dự phòng, mười lăm giây mỗi pha. |
| 2:21.6 | Có mạng lại: J3 **nhận lệnh và đồng bộ** với EdgeFlow | Khi có mạng lại, J3 nhận lệnh và đồng bộ pha với EdgeFlow. |

## S6 · 2:27.9–2:49.4 · Tình huống: ấn nút khẩn ở J2

Hình: nut_khan 5.0–15.0 s, nut_khan 19.5–31.0 s

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 2:30.9 | Ấn **nút khẩn ở J2** › vàng nhấp nháy cả 2 hướng, **mọi lệnh bị từ chối** | Ấn nút khẩn ở J2: đèn chuyển ngay sang vàng nhấp nháy, mọi lệnh bị từ chối. |
| 2:40.3 | Nhả nút › **vàng 3 s**, **đỏ toàn phần 2 s**, rồi mới xanh | Nhả nút, đèn đi đúng trình tự: vàng ba giây, đỏ toàn phần hai giây, rồi mới xanh. |

## S6b · 2:49.4–2:58.4 · an_toan

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 2:50.0 | Luật an toàn do **chính ESP32 giữ**: lệnh sai luật bị từ chối | Mọi thời gian an toàn do chính ESP32 giữ: xanh ít nhất năm giây, nhiều nhất sáu mươi giây. Lệnh sai luật bị từ chối. |

## S7 · 2:58.4–3:11.4 · ket

| Mốc | Phụ đề (trên hình) | Câu đọc |
|---|---|---|
| 2:59.0 | **Đếm xe tại biên** · **chọn pha theo nhu cầu thật** · **an toàn khi có sự cố** | EdgeFlow AI: đếm xe bằng AI ngay tại biên, chọn pha theo nhu cầu thật, và luôn an toàn khi có sự cố. |
| 3:05.4 | Cảm ơn ban giám khảo. **Đội 31µF** | Cảm ơn ban giám khảo đã theo dõi. Đội 31 micro Fara. |
