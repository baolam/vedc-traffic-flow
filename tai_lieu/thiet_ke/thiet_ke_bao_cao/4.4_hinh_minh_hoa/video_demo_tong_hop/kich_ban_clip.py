"""Kịch bản clip demo tổng hợp sa bàn 5 nút: NGUỒN DUY NHẤT cho lời thoại, đoạn cắt video và chú thích trên hình.

Sửa chữ ở đây rồi chạy lại dung_clip.py. Mỗi cảnh gồm:
  kind      "the" (thẻ đồ họa vẽ bằng code) hoặc "sa_ban" (video sa bàn 3D + HUD + YOLO thật). Clip chung kết chỉ
            dùng hình 3D: không đưa video quay thật hay video cũ nào vào (Hiển, 15/11)
  segs      [(nguồn, giây đầu, giây cuối, tốc độ)] nối liền; nếu lời đọc dài hơn, đoạn cuối được kéo dài thêm
  lines     [(mã, phụ đề, câu đọc)]: phụ đề hiện trên màn hình (chữ giữa *...* tô vàng), câu đọc đưa vào giọng máy (am_thanh_clip.TTS_NAME)
  notes     chú thích trên hình: (từ giây, tới giây, đích, chữ). Đích: "roi:J1_N_IN", "node:J3", "panel:J3",
            "card:<tên>" (thẻ thông tin vẽ sẵn trong do_hoa_clip.py)
  zoom      (từ giây, tới giây, đích, hệ số) phóng nhẹ vào đích
Thời gian trong notes/zoom tính theo giây của CẢNH (0 = đầu cảnh), không phải giây của video nguồn.
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                  # thiet_ke_bao_cao/4.4_hinh_minh_hoa
# 16/11 (Hiển): sa bàn 3D có thêm xe máy, mọi cảnh render lại ở video_xe_may_5nut/ (bộ cũ không xe máy giữ ở
# video_demo_5nut/ và video_tinh_huong_5nut/; muốn quay lại thì đổi TH về "video_tinh_huong_5nut" và nguồn "chinh").
TH = ROOT / "video_xe_may_5nut"
VI = TH / "_dau_vao_vision"

# Model YOLO chạy trên từng khung của clip (trong <repo>/models/). Model 2 lớp ô tô + xe máy huấn luyện 16/11;
# số trên ROI là xe con quy đổi (hud_video_5nut.PCU). Quay lại model cũ: "yolo11n_sa_ban.onnx", 1 lớp, 640.
MODEL, MODEL_CLASSES, MODEL_IMGSZ = "yolo11n_sa_ban_xm.onnx", 2, 960

SOURCES = {
    "chinh": (VI / "video_train.mp4", TH / "kich_ban_train.json", TH / "nhan_train.json"),
    "xe_hong": (VI / "video_xe_hong.mp4", TH / "kich_ban_xe_hong.json", TH / "nhan_xe_hong.json"),
    "vuot": (VI / "video_xe_hong_vuot.mp4", TH / "kich_ban_xe_hong_vuot.json", TH / "nhan_xe_hong_vuot.json"),
    "che": (VI / "video_che_camera.mp4", TH / "kich_ban_che_camera.json", TH / "nhan_che_camera.json"),
    "nut": (VI / "video_nut_hong.mp4", TH / "kich_ban_nut_hong.json", TH / "nhan_nut_hong.json"),
    "nut_khan": (VI / "video_nut_khan.mp4", TH / "kich_ban_nut_khan.json", TH / "nhan_nut_khan.json"),
}

SCENES = [
    {"id": "S0", "kind": "the", "card": "mo_dau", "min_s": 13.0, "music": "mo",
     "lines": [
         ("S0_1", "Chờ đèn đỏ thật lâu, trong khi *hướng kia không có xe nào*?",
          "Bạn đã bao giờ phải chờ đèn đỏ thật lâu, trong khi hướng bên kia chẳng có chiếc xe nào?"),
         ("S0_2", "*EdgeFlow AI*: hệ thống đèn giao thông ước lượng lưu lượng xe để quyết định hướng và thời gian xe được đi",
          "Đây là EdgeFlow AI của đội 31 micro Fara: hệ thống đèn giao thông ước lượng lưu lượng xe, "
          "để quyết định hướng và thời gian xe được đi."),
     ]},
    {"id": "S1", "kind": "the", "card": "so_do", "min_s": 15.0,
     "lines": [
         ("S1_1", "Camera nhìn *toàn bộ sa bàn 5 ngã tư* (bản demo: video mô phỏng 3D)",
          "Một camera nhìn toàn bộ sa bàn năm ngã tư. Bản demo dùng video mô phỏng ba chiều."),
         ("S1_2", "Raspberry Pi 5 chạy *YOLO* nhận ra *ô tô và xe máy* đang chờ ở từng hướng",
          "Raspberry Pi năm chạy mô hình YOLO, nhận ra ô tô và xe máy đang chờ ở từng hướng."),
         ("S1_3", "Bộ điều khiển *EdgeFlow* chọn pha, gửi lệnh qua WiFi tới *5 ESP32*",
          "Bộ điều khiển EdgeFlow nhận số liệu qua MQTT, chọn pha, rồi gửi lệnh xuống năm ESP32."),
     ]},
    {"id": "S1b", "kind": "sa_ban", "segs": [("chinh", 60.0, 72.0, 1.0)], "title": "Vùng đếm xe (ROI)",
     "lines": [
         ("S1_4", "AI chỉ đếm xe trong *vùng đếm (ROI)*: đoạn đường ngay trước vạch dừng",
          "AI chỉ đếm xe trong các vùng đếm, gọi là ROI: đoạn đường ngay trước vạch dừng của mỗi hướng."),
         ("S1_5", "Mỗi ngã tư *4 vùng*, cả sa bàn *20 vùng*. Con số = lượng xe AI đang thấy",
          "Mỗi ngã tư bốn vùng, cả sa bàn hai mươi vùng. Con số trên vùng là lượng xe AI đang thấy."),
         ("S1_6", "Xe máy tính *0,3 xe con*: hàng chờ là *lưu lượng quy đổi*, không chỉ đếm đầu xe",
          "Một xe máy được tính bằng không phẩy ba xe con, nên hàng chờ là lưu lượng quy đổi, "
          "không chỉ đếm đầu xe."),
     ],
     "zoom": [(0.5, 7.5, "node:J2", 1.9)],
     "notes": [(1.0, 7.5, "roi:J2_N_IN", "ROI hướng Bắc"), (1.0, 7.5, "roi:J2_W_IN", "ROI hướng Tây"),
               (8.0, 12.0, "card:roi_tong", "")]},
    {"id": "S2", "kind": "sa_ban", "segs": [("chinh", 33.0, 58.0, 1.0)], "title": "Bình thường: trước và sau khi bật AI",
     "music": "len",
     "lines": [
         ("S2_1", "Lúc đầu: *chu kỳ cố định* 20 giây mỗi hướng, có xe hay không cũng vậy",
          "Lúc đầu, đèn chạy chu kỳ cố định: hai mươi giây mỗi hướng, dù hướng đó không có xe."),
         ("S2_2", "*Bật EdgeFlow AI*: hướng nào nhiều xe chờ hơn được xanh trước",
          "Bật EdgeFlow AI. Giờ hướng nào có nhiều xe chờ hơn sẽ được đèn xanh trước."),
         ("S2_3", "Mỗi ngã tư tự quyết theo số xe của chính nó, cập nhật *mỗi giây*",
          "Mỗi ngã tư quyết định theo số xe của chính nó, cập nhật mỗi giây."),
     ],
     "line_at": {"S2_2": 7.2},
     "notes": [(1.0, 6.5, "panel:J1", "đếm ngược 20 s"), (10.0, 19.0, "panel:J2", "xanh theo số xe")]},
    {"id": "S3", "kind": "sa_ban", "title": "Tình huống: xe hỏng chắn làn",
     "segs": [("xe_hong", 24.0, 34.0, 1.0), ("xe_hong", 66.0, 77.0, 1.0), ("vuot", 32.8, 41.3, 1.0)],
     "lines": [
         ("S3_1", "Sự cố: *xe hỏng* đứng yên ngay trong vùng đếm hướng Bắc của J1",
          "Sự cố: một xe hỏng đứng yên ngay trong vùng đếm hướng Bắc của ngã tư J1."),
         ("S3_2", "Chỉ đếm xe thì đèn *xanh mãi cho làn kẹt*, tới mức tối đa 60 giây",
          "Nếu chỉ đếm xe, đèn sẽ xanh mãi cho làn bị kẹt, tới mức tối đa sáu mươi giây."),
         ("S3_3", "EdgeFlow: *15 giây xanh mà không xe nào qua* › đánh dấu KẸT, nhường xanh",
          "EdgeFlow thì khác: mười lăm giây xanh mà không xe nào đi qua, làn đó bị đánh dấu là kẹt, "
          "và đèn xanh được nhường cho hướng có xe thật."),
         ("S3_4", "Xe phía sau *vượt được*: vùng đếm vẫn có chuyển động, không đánh dấu nhầm",
          "Còn khi xe phía sau vượt được xe hỏng, vùng đếm vẫn có chuyển động, nên hệ thống không đánh dấu nhầm."),
     ],
     "line_at": {"S3_2": 10.2, "S3_4": 21.4},
     "notes": [(0.5, 9.5, "roi:J1_N_IN", "xe hỏng"), (10.5, 21.0, "panel:J1", "xanh 50–60 s cho làn kẹt"),
               (14.0, 21.0, "card:ket", ""), (21.4, 29.5, "roi:J1_N_IN", "xe sau vượt")],
     "zoom": [(0.3, 9.6, "node:J1", 1.6), (21.2, 29.5, "node:J1", 1.7)]},
    {"id": "S4", "kind": "sa_ban", "title": "Tình huống: camera bị che một phần",
     "segs": [("che", 27.0, 45.0, 1.0)],
     "lines": [
         ("S4_1", "Vật che camera ở *hướng Đông của J2*: AI không nhìn thấy xe ở đó",
          "Nếu có vật che camera ở hướng Đông của ngã tư J2, AI không nhìn thấy xe ở đó."),
         ("S4_2", "Không tin là \"0 xe\": báo *không quan sát được*, vẫn chia xanh mỗi chu kỳ",
          "Hệ thống không tin là không có xe. Nó báo vùng này không quan sát được, "
          "và vẫn chia đèn xanh cho hướng đó mỗi chu kỳ."),
     ],
     "line_at": {"S4_1": 3.2},
     "notes": [(3.2, 17.5, "roi:J2_E_IN", "bị che"), (9.0, 17.5, "card:che", "")],
     "zoom": [(3.0, 10.0, "node:J2", 1.6)]},
    {"id": "S5", "kind": "sa_ban", "title": "Tình huống: một nút đèn mất kết nối",
     "segs": [("nut", 6.5, 25.5, 1.0), ("nut", 36.5, 44.0, 1.0)],
     "lines": [
         ("S5_1", "ESP32 của *J3 mất WiFi*: không nhận lệnh, không trả lời",
          "Bây giờ, ESP32 của ngã tư J3 bị mất WiFi: không nhận lệnh, không trả lời."),
         ("S5_2", "4 ngã tư khác *vẫn chạy bình thường*. J3 sau 5 giây tự chạy *dự phòng 15 giây/pha*",
          "Bốn ngã tư còn lại vẫn chạy bình thường. Sau năm giây không có lệnh, "
          "J3 tự chạy chu kỳ dự phòng, mười lăm giây mỗi pha."),
         ("S5_3", "Có mạng lại: J3 *nhận lệnh và đồng bộ* với EdgeFlow",
          "Khi có mạng lại, J3 nhận lệnh và đồng bộ pha với EdgeFlow."),
     ],
     "line_at": {"S5_1": 1.3, "S5_2": 7.0, "S5_3": 20.2},
     "notes": [(1.5, 19.0, "panel:J3", ""), (1.5, 19.0, "node:J3", "J3 mất WiFi"), (19.5, 26.5, "panel:J3", "")]},
    {"id": "S6", "kind": "sa_ban", "title": "Tình huống: ấn nút khẩn ở J2",
     "segs": [("nut_khan", 5.0, 15.0, 1.0), ("nut_khan", 19.5, 31.0, 1.0)],
     "lines": [
         ("S6_1", "Ấn *nút khẩn ở J2* › vàng nhấp nháy cả 2 hướng, *mọi lệnh bị từ chối*",
          "Ấn nút khẩn ở J2: đèn chuyển ngay sang vàng nhấp nháy, mọi lệnh bị từ chối."),
         ("S6_2", "Nhả nút › *vàng 3 s*, *đỏ toàn phần 2 s*, rồi mới xanh",
          "Nhả nút, đèn đi đúng trình tự: vàng ba giây, đỏ toàn phần hai giây, rồi mới xanh."),
     ],
     "line_at": {"S6_1": 3.0, "S6_2": 12.4},
     "notes": [(3.0, 12.3, "node:J2", "đang ấn nút khẩn"), (12.4, 21.5, "node:J2", "đã nhả nút"),
               (3.0, 21.5, "panel:J2", "")],
     "zoom": [(2.6, 9.0, "node:J2", 1.6)]},
    {"id": "S6b", "kind": "the", "card": "an_toan", "min_s": 9.0,
     "lines": [
         ("S6_3", "Luật an toàn do *chính ESP32 giữ*: lệnh sai luật bị từ chối",
          "Mọi thời gian an toàn do chính ESP32 giữ: xanh ít nhất năm giây, nhiều nhất sáu mươi giây. "
          "Lệnh sai luật bị từ chối."),
     ]},
    {"id": "S7", "kind": "the", "card": "ket", "min_s": 13.0, "music": "ket",
     "lines": [
         ("S7_1", "*Đếm xe tại biên* · *chọn pha theo nhu cầu thật* · *an toàn khi có sự cố*",
          "EdgeFlow AI: đếm xe bằng AI ngay tại biên, chọn pha theo nhu cầu thật, và luôn an toàn khi có sự cố."),
         ("S7_2", "Cảm ơn ban giám khảo. *Đội 31µF*",
          "Cảm ơn ban giám khảo đã theo dõi. Đội 31 micro Fara."),
     ]},
]

LIMITS = [
    "Video sa bàn là render 3D mô phỏng (Blender), không phải ảnh camera; YOLO chạy thật trên từng khung.",
    "Ô tô và xe máy là mô hình 3D tự dựng; YOLO 2 lớp huấn luyện trên chính cảnh render (chưa thử xe thật).",
    "Vòng hở: xe trong video không dừng theo đèn LED thật. Demo bằng video đặt FAIRNESS_STUCK_AFTER_S=0;",
    "  số liệu luật KẸT (giây ~50 / ~60) lấy từ lượt chạy vòng kín bật luật 15 s (16/11, có xe máy).",
    "Hộp đèn trên video là hình vẽ minh họa; sa bàn thật là module LED nằm phẳng. Tốc độ xe là ước lượng.",
    "Cảnh sự cố (mất kết nối, nút khẩn) kiểm vòng kín bằng ESP32 ảo, cùng logic firmware.",
    "Cảnh nút khẩn: xe trong mô phỏng coi vàng nhấp nháy như đèn đỏ (giả định của mô phỏng).",
]
