# Kịch bản thu âm: video demo EdgeFlow AI (đội 31µF)

Video dọc 9:16, dài khoảng **1:45**. Bản nháp hiện dùng giọng máy đọc tạm; có file thu âm của Hiển thì chỉ cần chạy lại script, hình và phụ đề tự khớp theo độ dài từng câu.

## Cách thu

- **Mỗi câu một file**, đặt tên đúng mã câu: `S1_1.m4a`, `S1_2.m4a`, … rồi bỏ vào `video_demo_BTC/thu_am/`. Ghi âm bằng điện thoại (Voice Memos) là đủ; đuôi `.m4a`, `.wav` hay `.mp3` đều được.
- Thu ở phòng kín, tắt quạt và điều hoà, cầm điện thoại cách miệng khoảng một gang tay, hơi chếch sang một bên để khỏi bị bật hơi.
- Đọc **nhanh hơn nói chuyện bình thường một chút, giọng tươi**, như đang khoe sản phẩm. Câu nào vấp thì thu lại cả câu, đừng nối.
- Không cần cắt khoảng lặng ở đầu và cuối file, script tự cắt.
- Nếu Hiển quay được **một đoạn selfie dọc** lúc nói câu S1_2 ("Xin chào, mình là Hiển…"), gửi kèm: tôi sẽ thay cảnh mở đầu bằng mặt Hiển, video sẽ "người thật" hơn hẳn.

## Lời thoại

### Cảnh 1: Hiển giới thiệu (~22 s)
| Mã | Câu đọc |
|---|---|
| S1_1 | Bạn đã bao giờ phải chờ đèn đỏ thật lâu, trong khi hướng bên kia chẳng có chiếc xe nào? |
| S1_2 | Xin chào, mình là Hiển, đội 31µF, Đại học FPT thành phố Hồ Chí Minh liên minh đại học Công Nghệ Kỹ Thuật thành phố Hồ Chí Minh. |
| S1_3 | Đây là EdgeFlow AI: đèn giao thông biết nhìn đường, chạy trí tuệ nhân tạo ngay tại biên. |
| S1_4 | Không còn chu kỳ cố định nữa: đèn tự chọn hướng được đi, dựa trên số xe đang chờ. |

### Cảnh 2: Demo hệ thống (~25 s)
| Mã | Câu đọc |
|---|---|
| S2_1 | Đây là sa bàn hai ngã tư J1 và J2 của tụi mình. |
| S2_2 | Video giao thông được đưa vào Raspberry Pi 5, mô hình YOLO do đội tự huấn luyện đếm số xe chờ ở từng hướng. |
| S2_3 | Số liệu đi qua MQTT tới bộ điều khiển EdgeFlow. Hướng nào đông xe hơn sẽ được ưu tiên đèn xanh. |
| S2_4 | Lệnh đi qua WiFi xuống hai ESP32, và đèn trên sa bàn đổi pha theo. |

### Cảnh 3: Dừng khẩn cấp (~18 s)
| Mã | Câu đọc |
|---|---|
| S3_1 | Nhưng nếu có sự cố trên đường thì sao? |
| S3_2 | Chỉ cần ấn nút dừng khẩn cấp: cả ngã tư chuyển ngay sang vàng nhấp nháy, báo mọi hướng đi chậm lại. |
| S3_3 | Nhả nút, đèn không nhảy thẳng sang xanh, mà đi đúng trình tự an toàn: vàng ba giây, đỏ toàn phần hai giây, rồi mới chạy lại. |

### Cảnh 4: ESP32 (~16 s)
| Mã | Câu đọc |
|---|---|
| S4_1 | Mỗi ngã tư có một vi điều khiển ESP32 riêng. |
| S4_2 | Nó nhận lệnh qua MQTT, điều khiển đèn, đọc nút khẩn cấp, và tự giữ mọi thời gian an toàn. |
| S4_3 | Mất lệnh quá năm giây, ESP32 tự chạy chu kỳ dự phòng. Đèn không bao giờ bị bỏ mặc. |

### Cảnh 5: Raspberry Pi (~12kết
| Mã | Câu đọc |
|---|---|
| S5_1 | Còn bộ não thị giác là Raspberry Pi 5. |
| S5_2 | YOLO chạy ngay trên thiết bị, chỉ gửi đi số xe đếm được, không gửi hình ảnh lên đám mây: nhanh hơn, và riêng tư hơn. |

### Kết (~12 s)
| Mã | Câu đọc |
|---|---|
| S6_1 | EdgeFlow AI: đèn giao thông biết nhìn, biết nghĩ, và luôn an toàn. |
| S6_2 | Chúng mình là đội 31µF. Hẹn gặp lại ở vòng chung kết VEDC 2026! |

## Sửa gì so với kịch bản nhóm gợi ý, và tại sao

1. **Mở bằng một câu hỏi** (S1_1) thay vì "Xin chào": video TikTok giữ người xem bằng 2–3 giây đầu, nên mở bằng nỗi khó chịu ai cũng gặp, sau đó mới tới lời chào.
2. **Không nói "thông qua camera"**: bản demo đưa *video* vào hệ thống, không lắp camera thật. Nói "video giao thông được đưa vào", và trên hình có ghi chú "mô phỏng 3D", để BTC không bắt lỗi.
3. **Raspberry Pi không làm "xử lý trung tâm"**: Pi chạy YOLO đếm xe; quyết định pha do bộ điều khiển EdgeFlow làm; thời gian an toàn do ESP32 tự giữ. Kịch bản cũ gộp cả ba vào Pi.
4. **Cảnh dừng khẩn cấp nói đúng điều hình đang chiếu**: firmware cho vàng nhấp nháy khi ấn nút, rồi vàng 3 s → đỏ toàn phần 2 s → xanh khi nhả. Clip 5 quay đúng trình tự này, nên lời và hình khớp nhau.
5. Bỏ câu "giảm ùn tắc": demo này chưa có số liệu đo, giám khảo hỏi lại sẽ khó trả lời. Thay bằng mô tả điều hệ thống làm được thật.

Nhóm muốn đổi câu nào thì sửa chữ trong `kich_ban.py` (trường `text` là phụ đề hiện trên màn hình, `say` là câu đọc). Chữ đặt giữa `*…*` được tô vàng.

## Dựng lại sau khi có file thu âm

```bash
cd video_demo_BTC
<venv>/bin/python build_video.py --ff <ffmpeg>     # ~6 phút trên Mac, ra EdgeFlowAI_demo_31uF.mp4
```
