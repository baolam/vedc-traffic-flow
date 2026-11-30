"""Nội dung chữ dùng chung cho STANDEE 80 × 180 cm và TỜ RƠI A4 (chung kết, bạt 5 nút). Kiểm 16/11/2026.

Mọi số ở đây lấy từ code/firmware/contracts hoặc biên bản đã chạy; nguồn ghi ở chú thích từng mục.
Không thêm số "trông hợp lý" mà chưa đo. Sửa nội dung ở file này, không sửa PDF.
Standee dùng các hằng *_NGAN (ít chữ, đọc từ 2–3 m); tờ rơi dùng bản đầy đủ.
"""
from __future__ import annotations

TITLE = "EdgeFlow AI"
KICKER = "VEDC 2026 · AI nhúng cho hệ thống IoT thông minh"
# Hiển 16/11: ghi cả 2 trường + "Đội 31µF · VEDC 2026".
SCHOOLS = ("Trường Đại học FPT TP.HCM", "Trường Đại học Công nghệ Kỹ thuật TP.HCM")
TEAM = "Đội 31µF · VEDC 2026"
VALUE = ("Đèn giao thông biết nhìn đường: AI đếm xe tại từng ngã tư, máy chủ chia thời gian xanh cho "
         "cả mạng 5 ngã tư, còn mỗi cột đèn tự giữ an toàn kể cả khi mất kết nối.")
VALUE_NGAN = "AI đếm xe, cả mạng 5 ngã tư cùng chia đèn xanh, mỗi cột đèn tự giữ an toàn."

# Hiển 16/11: cả 5 nút do AI điều khiển. Bằng chứng: video render 5 nút + 20 ROI
# (services/vision/rois/rois_video_5nut_1280x720.json, VISION_NODE_IDS=J1..J5), vòng kín 5 nút
# PASS 50/50 (thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo_5nut/bang_chung_vong_kin_14-11/flow_report.txt;
# lặp lại 16/11 với model 2 lớp: video_xe_may_5nut/bang_chung_vong_kin/xe_hong_stuck{0,15}).
# Vòng kín đó dùng 5 ESP32 ẢO; trên phần cứng thật mới kiểm J1, J2 (bang_chung_2026-10-22).
AI_NODES = ("J1", "J2", "J3", "J4", "J5")
FIXED_NODES: tuple[str, ...] = ()
NODE_STATUS_NOTE = ("Cả 5 nút J1–J5 nhận hàng đợi từ AI đọc một video bao quát sa bàn (20 vùng đếm, 4 hướng "
                    "mỗi nút). Mất hình ở nút nào thì riêng nút đó tự chạy chu kỳ cố định.")

# ------------------------------------------------------------------ luồng 6 bước
# (icon, tiêu đề, mô tả tờ rơi, nhãn kỹ thuật, mô tả standee).
# Nguồn: services/vision (YOLO ONNX, ROI, trung vị mỗi kỳ), contracts/ (topic telemetry 1 s, đo 1,00 Hz
# trong flow_report), services/graph-control, firmware .ino (GPIO 23 22 21 · 19 18 5).
PIPELINE = [
    ("camera", "Nhìn", "Một khung hình bao quát cả 5 ngã tư (bản demo: video render 3D sa bàn)",
     "VIDEO_SOURCE", "Camera trên cao nhìn cả 5 ngã tư"),
    ("chip", "Đếm", "Raspberry Pi 5 chạy YOLO11n, đếm xe chờ trong từng vùng đếm (ROI) ngay tại chỗ",
     "YOLO11n · ONNX", "Pi 5 chạy YOLO11n đếm xe từng vùng đếm"),
    ("wifi", "Gửi", "Mỗi giây gửi một gói số đếm nhỏ qua MQTT, không truyền video",
     "MQTT · 1 gói/s", "Chỉ gửi số đếm, không gửi video"),
    ("graph", "Quyết định", "Máy chủ xét cả đồ thị 5 nút, chọn pha xanh có áp lực lớn nhất cho từng nút",
     "EdgeFlow · Max-Pressure", "Máy chủ xét cả mạng, chọn pha xanh"),
    ("esp", "Kiểm an toàn", "ESP32 ở mỗi ngã tư kiểm giới hạn rồi mới đổi đèn, báo lại ACK",
     "ACK · 5 trạng thái", "ESP32 kiểm luật trước khi đổi"),
    ("light", "Đổi đèn", "Đèn R/Y/G bốn hướng; dashboard web hiện hàng đợi, pha và sự cố trực tiếp",
     "GPIO 23 22 21 · 19 18 5", "Đèn đổi, dashboard hiện trực tiếp"),
]

# ------------------------------------------------------------------ an toàn do ESP32 quyết
# Firmware esp32_signal_controller.ino dòng 79–84 (YELLOW 3000, ALL_RED 2000, MIN 5000, MAX 60000,
# NETWORK_TIMEOUT 5000, FALLBACK_GREEN 15000).
SAFETY = [
    ("3 s", "vàng trước khi đỏ", "#E09F00"),
    ("2 s", "đỏ cả ngã tư giữa hai pha", "#E03131"),
    ("5–60 s", "xanh tối thiểu – tối đa", "#2F9E44"),
    ("5 s", "mất lệnh → 15 s mỗi pha", "#3E4044"),
]
SAFETY_NGAN = [("3 s", "vàng", "#E09F00"), ("2 s", "đỏ cả ngã tư", "#E03131"),
               ("5–60 s", "xanh tối thiểu – tối đa", "#2F9E44"), ("5 s", "mất lệnh → tự chạy dự phòng", "#3E4044")]
# platformio.ini [env]: SAFE_STOP_PRESSED_LEVEL=HIGH (nút nối tiếp điểm NC: đứt dây cũng = đang ấn).
SAFE_STOP_NOTE = ("Nút dừng khẩn nối tiếp điểm thường đóng (NC): đứt dây cũng tính là đang ấn, đèn chuyển "
                  "vàng nhấp nháy. Lệnh từ máy chủ không vượt được các giới hạn này.")

# ------------------------------------------------------------------ sự cố
# (đèn mini, sự cố, đèn làm gì, đã thử ở đâu). Nguồn: NANG_CAP_FIRMWARE_KICH_BAN_LOI.md mục 3,
# bang_chung_2026-10-22, services/vision/vision/roi_visibility.py (VISION_BLIND_EDGE_RATIO 0,01),
# video_tinh_huong_5nut/bang_chung_vong_kin (15–16/11: che camera, nút hỏng J3, nút khẩn J2: PASS).
FAULTS = [
    ("cycle", "Mất camera, camera bị che",
     "Vùng đếm mất hình hoặc bị che: độ tin cậy về 0, máy chủ ngừng ra lệnh cho nút đó (không đoán); "
     "5 s sau đèn tự chạy chu kỳ cố định.", "Phần cứng thật: dự phòng sau 6 s"),
    ("cycle", "Mất Wi-Fi một nút",
     "Đèn giữ pha đang chạy; 5 s không có lệnh thì tự chạy 15 s mỗi pha. Nối lại: tự về thích ứng.", "Vòng kín 5 nút, J3 mất mạng: ĐẠT"),
    ("cycle", "Máy chủ chết",
     "Cả 5 nút cùng về chu kỳ cố định 15 s mỗi pha; đèn không tắt, không kẹt đỏ. Máy chủ sống lại thì "
     "tự quay về thích ứng.", "5 ESP32 ảo + máy chủ thật: ĐẠT"),
    ("flash", "Ấn nút dừng khẩn",
     "Nối tiếp điểm NC (đứt dây = đang ấn). Vàng nháy, từ chối mọi lệnh, nút khác vẫn chạy. "
     "Nhả nút: vàng 3 s → đỏ 2 s → xanh.",
     "Phần cứng thật: J1, J2 đúng"),
    ("red", "Lệnh sai hoặc quá sớm",
     "ESP32 trả REJECTED kèm lý do; chưa đủ 5 s xanh thì không đổi pha.", "Kiểm bằng unit test + log ACK"),
    ("flash", "Mất điện, khởi động lại",
     "Bật lên: vàng nháy 4 s → vàng → đỏ → xanh, báo lý do khởi động lại lên dashboard.", "5 ESP32 ảo: ĐẠT"),
]
FAULT_PICK_STANDEE = (0, 2, 3)
FAULTS_NGAN = {0: "Đèn tự chạy chu kỳ cố định, không đoán bừa", 2: "Cả 5 nút tự chạy 15 s mỗi pha",
               3: "Vàng nháy, mọi lệnh bị từ chối"}

# ------------------------------------------------------------------ thuật toán
# src/control/controllers.py EdgeFlowController: pressure = q_in − turn_ratio·q_out, nhân độ tin cậy conf;
# hop2_attenuation 0,7, max_occupancy_threshold 0,82 (đoạn trước đầy → không xả vào);
# service_age_weight 0,06 · t^1,1. Chống bỏ đói: services/graph-control/fairness_guard.py
# (FAIRNESS_MAX_RED_S 60, FAIRNESS_OWED_AFTER_S 30, FAIRNESS_STUCK_AFTER_S 15).
# Xe máy: VISION_CLASS_PCU=1.0,0.3 (services/vision/config.py, model 2 lớp; chưa commit 16/11).
PROBLEM = [
    ("Đèn chu kỳ cố định", "chia xanh đều theo giờ, không biết hướng nào đang đông."),
    ("Đèn thích ứng từng nút", "chỉ xả hàng đợi của mình, có thể đẩy xe vào đoạn phía trước đã đầy, "
                               "gây tắc lan ngược sang ngã tư kế bên."),
]
SOLUTION = ("EdgeFlow coi 5 ngã tư là một đồ thị: mỗi nút được chọn pha xanh dựa trên hàng đợi của mình "
            "và của nút phía trước, AI đếm xe ngay tại biên, còn luật an toàn nằm cứng trong vi điều khiển.")
NETWORK_IDEA = ("Áp lực của một pha = xe chờ ở ngã tư mình − xe chờ ở ngã tư phía trước. Pha có áp lực lớn "
                "nhất được xanh; đoạn phía trước sắp đầy thì không xả thêm xe vào.")
NETWORK_IDEA_NGAN = "Xanh cho pha có áp lực lớn nhất. Đoạn phía trước đầy thì không xả thêm."
FORMULA = [  # (công thức, chú giải) — viết bằng HTML có sub/sup, chữ thường đã escape sẵn
    ("P<sub>pha</sub> = Σ c · (q<sub>vào</sub> − r · q<sub>ra</sub>)",
     "q: xe chờ · r: tỉ lệ rẽ · c: độ tin cậy camera (0–1)"),
    ("Occ = max(Occ<sub>1</sub>, 0,7 · Occ<sub>2</sub>) ≥ 0,82 → chặn",
     "nhìn trước 2 nút: đoạn phía trước sắp đầy thì không xả thêm xe vào"),
    ("+ 0,06 · t<sup>1,1</sup> ;  t<sub>đỏ</sub> ≤ 60 s",
     "chống bỏ đói: pha chờ càng lâu càng được cộng điểm; có xe thì không đỏ quá 60 s"),
]
STRENGTHS = [  # (tiêu đề, mô tả) — mặt trước tờ rơi
    ("Điều phối cả mạng", "Áp lực (Max-Pressure) xét cả nút phía trước, nhìn trước 2 nút, có lớp chống bỏ đói."),
    ("AI tại biên", "YOLO11n chạy trên Pi 5; chỉ gửi số đếm qua MQTT, không gửi video, không lộ hình ảnh."),
    ("An toàn trong đèn", "ESP32 giữ vàng, đỏ, xanh tối thiểu – tối đa; lệnh sai bị trả REJECTED."),
    ("Chịu lỗi", "Mất camera, mất mạng, máy chủ chết, mất điện: đèn tự về chu kỳ cố định, không tắt."),
    ("Đổi thuật toán trực tiếp", "Chọn EdgeFlow, Max-Pressure hay chu kỳ cố định ngay trên dashboard."),
    ("Chạy trên đồ thị TP.HCM", "Dashboard đã nạp đồ thị đường TP.HCM 793 nút, 5487 cạnh; hàng đợi trên đó là mô phỏng SUMO."),
]

# ------------------------------------------------------------------ bằng chứng (dùng chung standee + tờ rơi)
# 16/16: bang_chung_2026-10-22/vong_kin_AI_180s.json (Pi 5 + 2 ESP32 thật, 180 s).
# 50/50: video_demo_5nut/bang_chung_vong_kin_14-11/flow_report.txt (AI J1–J5, 5 ESP32 ảo).
# 6 s: bang_chung_2026-10-22 (mat_camera.log), CLAUDE.md mục 22–23/10.
# 26–93 %: vedc-traffic-flow/artifacts/benchmark_summary.md (SUMO/TraCI, commit 857e4f6, 12/10, 1 lần chạy
#   mỗi ca). EdgeFlow so với fixed_time, mạng four_intersection_v1, grid4x4, cologne8 × 3 kịch bản:
#   60,07 / 67,54 / 56,49 / 26,50 / 31,46 / 25,99 / 93,40 / 91,47 / 88,53 %. Không tính hcm_corridor vì ở đó
#   EdgeFlow chỉ cho 42–46 % số xe đi hết.
EVIDENCE = [
    ("16/16", "tiêu chí vòng kín AI → máy chủ → 2 ESP32 thật, 180 s", "22/10"),
    ("50/50", "tiêu chí vòng kín 5 nút, AI điều khiển J1–J5 (ESP32 ảo)", "14/11"),
    ("6 s", "từ lúc mất camera tới khi đèn vào chế độ dự phòng", "22/10"),
    ("26–93 %", "giảm thời gian chờ so với đèn cố định, 9 ca SUMO", "12/10"),
]
EVIDENCE_NGAN = [
    ("16/16", "vòng kín trên Pi 5 + 2 ESP32 thật"),
    ("50/50", "vòng kín 5 nút do AI điều khiển, ESP32 ảo"),
    ("6 s", "mất camera → đèn tự dự phòng"),
    ("26–93 %", "giảm thời gian chờ so với đèn cố định (SUMO)"),
]
# Từ benchmark_summary.md (giây chờ trung bình; fixed_time → edgeflow), dùng cho bảng nhỏ ở tờ rơi.
SUMO_ROWS = [  # (mạng, kịch bản, cố định, EdgeFlow, giảm %)
    ("4 nút", "cân bằng", "17,3", "6,9", "60,1"),
    ("4 nút", "dồn một hướng", "21,0", "6,8", "67,5"),
    ("Lưới 4×4", "cân bằng", "142,5", "104,7", "26,5"),
    ("Lưới 4×4", "tắc phía trước", "142,5", "105,4", "26,0"),
    ("Cologne 8", "cân bằng", "114,2", "7,5", "93,4"),
    ("Cologne 8", "dồn một hướng", "150,2", "12,8", "91,5"),
]
EVAL_METHOD = ("SUMO/TraCI: 4 mạng × 3 kịch bản tải, so thời gian chờ trung bình, P95 và tỉ lệ xe đi hết với "
               "đèn chu kỳ cố định (bản 12/10, 1 lần chạy mỗi ca). Trên sa bàn: mỗi lần đổi pha có log TRACE, "
               "kiểm tự động không vi phạm vàng / đỏ / xanh tối thiểu; chèn lỗi có chủ đích.")
# max_pressure so với fixed_time ở cùng 9 ca: 88,23 / 81,08 / 74,73 / 59,60 / 56,54 / 59,89 / 93,10 / 89,88 / 90,77 %.
SUMO_NOTE = ("Bảng trích 6 trong 9 ca. Mạng HCM corridor không tính: EdgeFlow chỉ cho 42–46 % số xe đi hết. "
             "Cùng bộ chạy, Max-Pressure giảm 57–93 % ở 9 ca này.")

# ------------------------------------------------------------------ triển khai thực tế
# Giá: muasam_dot3_5nut_vedc.xlsx (LED 10.000 đ/module, nút LA38 55.600 đ); ESP32-DevKitC-32U 125.244 đ
# (Hiển 16/11: đã thanh toán, mua trực tiếp tại cửa hàng đúng giá này). Giá linh kiện sa bàn, chưa gồm dây, nguồn, ship.
REAL_WORLD = [
    ("Mỗi ngã tư", "1 camera trên cao (1 camera góc rộng có thể phủ nhiều ngã tư gần nhau, như video demo)."),
    ("Tại tủ đèn", "1 máy biên đếm xe tại chỗ, chỉ gửi số đếm; 1 vi điều khiển giữ toàn bộ luật an toàn."),
    ("Trung tâm", "Máy chủ điều phối theo đồ thị đường. Trung tâm hỏng thì từng nút tự chạy chu kỳ cố định."),
    ("Mở rộng", "Thêm nút = thêm 1 ESP32 + khai báo nút trong topology; J1–J5 dùng chung một firmware."),
]
COST_NOTE = ("Phần điều khiển mỗi nút trên sa bàn ≈ 220.000 đ: ESP32-32U 125.244 đ + 4 module đèn 40.000 đ + "
             "nút khẩn 55.600 đ (giá mua thực tế 11/2026, chưa gồm dây, nguồn). Mạng chung kết: router Wi-Fi "
             "2,4 GHz, một Pi 5 cho cả sa bàn.")

LIMITS = ("Giới hạn: đầu vào thị giác của bản trình diễn là video render 3D, không phải camera thật; xe trong "
          "video không dừng theo đèn trên sa bàn (vòng hở). Tốc độ và lưu lượng là ước lượng. Vòng kín 5 nút mới "
          "chạy với ESP32 ảo; trên phần cứng thật đã kiểm J1, J2. Số SUMO là bản 12/10, 1 lần chạy mỗi ca. "
          "Ngoài đường thật chưa thử.")

DEMO_STEPS = [
    ("Xe dồn ở một hướng", "nút đó kéo dài xanh cho hướng đông, dashboard hiện hàng đợi tăng giảm."),
    ("Che hoặc tắt video", "nút mất hình tự chuyển chu kỳ cố định, dashboard báo mất camera."),
    ("Ấn nút khẩn ở một nút", "nút đó vàng nháy, các nút còn lại vẫn chạy bình thường."),
    ("Đổi thuật toán trên dashboard", "EdgeFlow ↔ Max-Pressure ngay khi đang chạy, không khởi động lại."),
]

# ------------------------------------------------------------------ bản ngắn cho STANDEE (16/11 bản 2: nhiều thông tin hơn)
# Sự cố: cùng nguồn với FAULTS ở trên; (đèn mini, tiêu đề, đèn làm gì, bằng chứng).
FAULTS_STANDEE = [
    ("cycle", "Mất / che camera", "Tin cậy về 0, ngừng ra lệnh; 5 s sau tự chạy cố định", "Phần cứng thật: 6 s"),
    ("cycle", "Mất Wi-Fi một nút", "Giữ pha, 5 s sau tự chạy 15 s mỗi pha", "Vòng kín 5 nút: ĐẠT"),
    ("cycle", "Máy chủ chết", "Cả 5 nút tự chạy 15 s mỗi pha, không tắt đèn", "ESP32 ảo: ĐẠT"),
    ("flash", "Nút dừng khẩn", "Vàng nháy, từ chối mọi lệnh; tiếp điểm NC", "Phần cứng thật: ĐẠT"),
    ("red", "Lệnh sai, quá sớm", "ESP32 trả REJECTED, chưa đủ 5 s xanh không đổi", "Unit test + log ACK"),
    ("flash", "Mất điện", "Bật lại: vàng nháy 4 s rồi vào chu kỳ an toàn", "ESP32 ảo: ĐẠT"),
]
# benchmark_summary.md: EdgeFlow so với fixed_time theo mạng (min–max của 3 kịch bản).
SUMO_RANGES = [("Mạng 4 nút", "56–68 %"), ("Lưới 4×4", "26–31 %"), ("Cologne 8", "89–93 %")]
SUMO_NOTE_NGAN = "SUMO 12/10, 1 lần chạy mỗi ca. Cùng bộ chạy, Max-Pressure giảm 57–93 %."
FORMULA_NGAN = [
    ("P<sub>pha</sub> = Σ c · (q<sub>vào</sub> − r · q<sub>ra</sub>)", "áp lực: xe chờ ở đây trừ xe chờ phía trước"),
    ("max(Occ<sub>1</sub>, 0,7 · Occ<sub>2</sub>) ≥ 0,82", "nhìn trước 2 nút: sắp đầy thì không xả"),
    ("+ 0,06 · t<sup>1,1</sup> ;  t<sub>đỏ</sub> ≤ 60 s", "chống bỏ đói: chờ lâu được cộng điểm"),
]
TIERS = [  # (icon, màu, tên, mô tả) — dùng chung standee
    ("chip", "#1C7ED6", "Raspberry Pi 5", "YOLO11n đếm xe ở 20 vùng đếm trên một khung hình"),
    ("wifi", "#E09F00", "Router Wi-Fi 2,4 GHz", "MQTT trong LAN, chỉ số đếm"),
    ("graph", "#6B46C1", "Máy chủ điều phối", "Graph-Control · API · dashboard"),
    ("esp", "#2B8A3E", "5 × ESP32 + đèn", "giữ luật an toàn tại từng ngã tư"),
]
REAL_NGAN = [
    ("Mỗi ngã tư", "1 camera trên cao + 1 ESP32 trong tủ đèn"),
    ("Chi phí", "≈ 220.000 đ phần điều khiển mỗi nút"),
    ("Trung tâm hỏng", "từng nút tự chạy chu kỳ cố định"),
    ("Mở rộng", "thêm nút = thêm 1 ESP32 + khai báo topology"),
]
LIMITS_NGAN = [
    "Đầu vào là video render 3D, chưa phải camera thật",
    "Vòng hở: xe trong video không dừng theo đèn",
    "Tốc độ, lưu lượng là ước lượng",
    "5 nút AI mới chạy với ESP32 ảo; phần cứng thật đã kiểm J1, J2",
]

# ------------------------------------------------------------------ STANDEE bản 3 (16/11, Hiển: "người thường coi nữa, hơi kĩ thuật quá")
# Viết cho người đi ngang qua: đời thường trước, thuật ngữ sau. Số liệu giữ nguyên nguồn như các mục trên.
WHY = [  # (màu, tình huống, vì sao khó, EdgeFlow làm gì)
    ("#E03131", "Đèn đỏ mà đường vắng", "Đèn chạy theo giờ cố định, không biết hướng nào đang đông.",
     "AI đếm xe, hướng đông được xanh lâu hơn."),
    ("#E09F00", "Tắc lan sang ngã tư bên", "Cho xe đi vào đoạn đường đã kín chỉ làm kẹt cả khu.",
     "Xét trước 2 ngã tư, đoạn đầy thì chờ."),
    ("#2B8A3E", "Mất mạng thì sao?", "Đèn thông minh không được kém an toàn hơn đèn thường.",
     "Mỗi cột đèn tự giữ vàng, đỏ, xanh an toàn."),
    ("#1C7ED6", "Có quay lén không?", "Gửi video về trung tâm vừa nặng vừa lộ hình người đi đường.",
     "Chỉ gửi con số đếm xe, không gửi hình."),
]
STEPS_DAN = [  # mô tả 6 bước cho người thường, cùng thứ tự PIPELINE
    "Camera trên cao nhìn cả 5 ngã tư",
    "Máy tính nhỏ Pi 5 dùng AI đếm xe từng hướng vào",
    "Chỉ gửi con số, không gửi hình ảnh",
    "Máy chủ xem cả khu, chọn hướng được xanh",
    "Bộ điều khiển ở cột đèn kiểm luật rồi mới đổi",
    "Đèn đổi màu, màn hình hiện số xe trực tiếp",
]
RULES_DAN = [  # (câu dễ hiểu, công thức HTML) — nguồn công thức như FORMULA ở trên
    ("Hướng nào dồn nhiều xe hơn đoạn phía trước thì được xanh",
     "P<sub>pha</sub> = Σ c · (q<sub>vào</sub> − r · q<sub>ra</sub>)"),
    ("Đoạn phía trước sắp đầy thì giữ đỏ, xét trước 2 ngã tư",
     "max(Occ<sub>1</sub>, 0,7 · Occ<sub>2</sub>) ≥ 0,82"),
    ("Có xe chờ thì không hướng nào bị đỏ quá 60 giây",
     "+ 0,06 · t<sup>1,1</sup> ;  t<sub>đỏ</sub> ≤ 60 s"),
]
TIERS_DAN = [  # (icon, màu, vai trò, mô tả)
    ("chip", "#1C7ED6", "Mắt: camera + Pi 5", "AI đếm xe ở 20 hướng vào của cả 5 ngã tư"),
    ("wifi", "#E09F00", "Đường truyền: router Wi-Fi", "chỉ chuyển con số, rất nhẹ"),
    ("graph", "#6B46C1", "Bộ não: máy chủ", "chia đèn xanh cho cả khu, hiện lên web"),
    ("esp", "#2B8A3E", "Người gác: 5 ESP32", "mỗi cột đèn tự giữ luật an toàn"),
]
SAFETY_DAN = [("3 s", "đèn vàng trước khi đỏ", "#E09F00"), ("2 s", "đỏ cả 4 hướng cho xe qua hết", "#E03131"),
              ("5–60 s", "xanh ít nhất – nhiều nhất", "#2F9E44"), ("5 s", "mất lệnh → tự chạy theo giờ", "#3E4044")]
FAULTS_DAN = [
    ("cycle", "Mất / che camera", "Không đoán bừa: đèn tự chạy theo giờ cố định", "Thiết bị thật: sau 6 s"),
    ("cycle", "Mất Wi-Fi một nút", "Giữ màu đang bật, 5 s sau tự chạy theo giờ", "Thử 5 nút: ĐẠT"),
    ("cycle", "Máy chủ hỏng", "Cả 5 đèn tự chạy theo giờ, không tắt, không kẹt đỏ", "Thử mô phỏng: ĐẠT"),
    ("flash", "Ấn nút khẩn cấp", "Vàng nhấp nháy, mọi lệnh bị từ chối; đứt dây cũng vậy", "Thiết bị thật: ĐẠT"),
    ("red", "Lệnh sai, quá sớm", "Cột đèn từ chối; xanh chưa đủ 5 s thì không đổi", "Kiểm tự động: ĐẠT"),
    ("flash", "Mất điện", "Bật lại: vàng nháy 4 s rồi vào chu kỳ an toàn", "Thử mô phỏng: ĐẠT"),
]
EVIDENCE_DAN = [
    ("16/16", "bài kiểm đạt trên thiết bị thật: Pi 5 + 2 cột đèn"),
    ("50/50", "bài kiểm đạt khi AI điều khiển cả 5 ngã tư (cột đèn mô phỏng)"),
    ("6 s", "mất camera, đèn tự chuyển chế độ an toàn"),
    ("26–93 %", "bớt thời gian chờ đèn so với đèn cố định (mô phỏng SUMO)"),
]
REAL_DAN = [
    ("Mỗi ngã tư", "1 camera trên cao + 1 bộ điều khiển trong tủ đèn"),
    ("Chi phí", "≈ 220.000 đ phần điều khiển mỗi nút"),
    ("Trung tâm hỏng", "từng ngã tư tự chạy theo giờ, đèn không tắt"),
    ("Mở rộng", "thêm ngã tư = thêm 1 bộ điều khiển"),
]
LIMITS_DAN = [
    "Video dựng 3D, chưa phải camera ngoài đường",
    "Xe trong video không dừng theo đèn trên sa bàn",
    "Tốc độ, lưu lượng xe là ước lượng",
    "5 nút AI mới thử với đèn mô phỏng; thiết bị thật: J1, J2",
]

# ------------------------------------------------------------------ STANDEE bản 4 (16/11, Hiển: "chưa ưng tí nào",
# "trình bày hơi giống paper cũng được"). Bố cục poster khoa học: tóm tắt, mục đánh số, Hình/Bảng có chú thích.
# Số liệu cùng nguồn với các mục trên; không thêm số mới.
P_TITLE = "Điều khiển đèn giao thông thích ứng trên đồ thị mạng lưới đường"
P_VENUE = "VEDC 2026 · Chung kết · AI nhúng cho hệ thống IoT thông minh"
P_ABSTRACT = (
    "Đèn thích ứng từng nút có thể xả xe vào đoạn phía trước đã kín, gây tắc lan sang ngã tư bên. "
    "EdgeFlow coi 5 ngã tư là một đồ thị. Raspberry Pi 5 "
    "chạy YOLO11n đếm xe chờ ở 20 hướng vào và chỉ gửi số đếm qua MQTT; máy chủ chọn pha xanh theo áp lực "
    "có xét đoạn phía trước; ESP32 ở mỗi ngã tư kiểm giới hạn an toàn trước khi đổi đèn và tự chạy chu kỳ "
    "cố định khi mất kết nối. Vòng kín đạt 16/16 tiêu chí với phần cứng thật, "
    "50/50 với 5 nút; mô phỏng SUMO giảm 26–93 % thời gian chờ so với đèn cố định.")
P_KEYWORDS = "Max-Pressure · AI tại biên · YOLO11n · MQTT · ESP32 · chịu lỗi"
P_FIG1 = ("Sa bàn 5 ngã tư J1–J5 (bạt 1,8 × 1,2 m), dựng 3D theo bản in. ① Raspberry Pi 5, AI tại biên "
          "② ESP32 + nút dừng khẩn ③ module đèn R/Y/G ④ nguồn 5 V.")
P_INTRO = ("Đèn chu kỳ cố định không biết hướng nào đang đông. Đèn thích ứng từng nút chỉ xả hàng đợi "
           "của mình, có thể đẩy xe vào đoạn phía trước đã kín và gây tắc lan ngược (Hình 4). Hệ thống cần:")
P_NEEDS = [
    ("Điều phối cả mạng", "quyết định ở một nút phải tính tới nút kế bên."),
    ("Không gửi video", "nhẹ đường truyền, không lộ hình người đi đường."),
    ("An toàn khi lỗi", "mất mạng, mất camera hay máy chủ hỏng thì đèn vẫn đúng luật."),
]
P_ARCH = [  # (icon, màu, tầng, thiết bị, việc làm, nhãn trên mũi tên đi xuống)
    ("chip", "#1C7ED6", "Thị giác", "Raspberry Pi 5", "YOLO11n đếm xe trong 20 vùng đếm trên một khung hình",
     "số đếm · MQTT · 1 gói/s"),
    ("graph", "#6B46C1", "Điều phối", "Máy chủ", "Graph-Control chọn pha cho cả 5 nút; API và dashboard web",
     "lệnh pha ↓   ACK ↑"),
    ("esp", "#2B8A3E", "Chấp hành", "5 × ESP32", "kiểm luật an toàn rồi mới đổi đèn R/Y/G bốn hướng", ""),
]
P_FIG3 = ("Kết quả YOLO thật trên video render 3D: hộp là xe nhận được, số là xe chờ trong từng vùng đếm "
          "(đèn vẽ phóng to). Dưới: thanh trạng thái vision trên dashboard, đo khi chạy trên Mac; trên Pi 5 "
          "đo được 4,4 fps (21/10).")
P_ALGO = ("Mỗi pha được chấm một áp lực theo Max-Pressure [1], có thêm hai luật. Pha có điểm cao nhất "
          "được xanh, trong giới hạn an toàn của ESP32 (mục 4).")
P_EQS = [  # (công thức HTML, chú giải)
    ("P<sub>pha</sub> = Σ c · (q<sub>vào</sub> − r · q<sub>ra</sub>)",
     "q: xe chờ · r: tỉ lệ rẽ · c: độ tin cậy camera (0–1)"),
    ("max(Occ<sub>1</sub>, 0,7 · Occ<sub>2</sub>) ≥ 0,82 ⇒ không xả",
     "nhìn trước 2 đoạn: đoạn phía trước sắp đầy thì giữ đỏ"),
    ("+ 0,06 · t<sup>1,1</sup> ;  t<sub>đỏ</sub> ≤ 60 s",
     "chống bỏ đói: chờ càng lâu càng được cộng điểm"),
]
P_FIG4 = "Cùng một tình huống: đèn thích ứng từng nút (trên) và EdgeFlow xét cả mạng (dưới)."
P_SAFETY = ("Luật an toàn nằm trong firmware ESP32, lệnh từ máy chủ đúng hay sai đều không vượt được: "
            "vàng 3 s, đỏ cả ngã tư 2 s giữa hai pha, xanh 5–60 s; mất lệnh 5 s thì tự chạy 15 s mỗi pha. "
            "Bảng 1 là các sự cố đã thử.")
P_LIMITS_TABLE = [("Vàng trước khi đỏ", "3 s"), ("Đỏ cả ngã tư giữa hai pha", "2 s"),
                  ("Xanh tối thiểu – tối đa", "5–60 s"), ("Mất lệnh → tự chạy 15 s mỗi pha", "sau 5 s")]
P_FAULTS = [  # (đèn mini, sự cố, đèn làm gì, đã kiểm)
    ("cycle", "Mất / che camera", "Độ tin cậy về 0, máy chủ ngừng ra lệnh cho nút đó; 5 s sau đèn tự chạy chu kỳ cố định",
     "Phần cứng thật: 6 s"),
    ("cycle", "Mất Wi-Fi một nút", "Giữ pha đang chạy; 5 s không có lệnh thì tự chạy 15 s mỗi pha",
     "5 nút, ESP32 ảo: đạt"),
    ("cycle", "Máy chủ hỏng", "Cả 5 nút về chu kỳ cố định 15 s mỗi pha, không tắt, không kẹt đỏ",
     "ESP32 ảo + máy chủ thật: đạt"),
    ("flash", "Ấn nút dừng khẩn", "Vàng nháy, từ chối mọi lệnh; tiếp điểm NC nên đứt dây cũng như đang ấn",
     "Phần cứng thật J1, J2: đạt"),
    ("red", "Lệnh sai, quá sớm", "ESP32 trả REJECTED kèm lý do; xanh chưa đủ 5 s thì không đổi pha",
     "Unit test + log ACK"),
    ("flash", "Mất điện", "Bật lại: vàng nháy 4 s → vàng → đỏ → xanh, báo lý do lên dashboard",
     "ESP32 ảo: đạt"),
]
P_STATS = [  # (số, ý nghĩa, ngày)
    ("16/16", "tiêu chí vòng kín AI → máy chủ → 2 ESP32 thật, 180 s", "22/10"),
    ("50/50", "tiêu chí vòng kín 5 nút, AI điều khiển J1–J5 (ESP32 ảo)", "14/11"),
    ("6 s", "từ lúc mất camera tới khi đèn vào chế độ dự phòng (phần cứng thật)", "22/10"),
    ("26–93 %", "giảm thời gian chờ so với đèn cố định, 9 ca SUMO [3]", "12/10"),
]
# benchmark_summary.md (12/10): % giảm thời gian chờ trung bình so với fixed_time; (mạng, kịch bản, EdgeFlow, Max-Pressure).
P_SUMO = [
    ("Mạng 4 nút", "cân bằng", 60.07, 88.23), ("Mạng 4 nút", "dồn một hướng", 67.54, 81.08),
    ("Mạng 4 nút", "tắc phía trước", 56.49, 74.73),
    ("Lưới 4×4", "cân bằng", 26.50, 59.60), ("Lưới 4×4", "dồn một hướng", 31.46, 56.54),
    ("Lưới 4×4", "tắc phía trước", 25.99, 59.89),
    ("Cologne 8", "cân bằng", 93.40, 93.10), ("Cologne 8", "dồn một hướng", 91.47, 89.88),
    ("Cologne 8", "tắc phía trước", 88.53, 90.77),
]
P_FIG7 = ("Giảm thời gian chờ so với đèn cố định (SUMO/TraCI [3], 1 lần chạy mỗi ca). Max-Pressure thuần "
          "tốt hơn ở 7/9 ca.")
P_METHOD = ("SUMO/TraCI [3]: 3 mạng × 3 kịch bản tải; bỏ mạng HCM corridor vì EdgeFlow chỉ cho 42–46 % xe "
            "đi hết. Sa bàn: log TRACE mỗi lần đổi pha, kiểm tự động vàng / đỏ / xanh tối thiểu.")
P_LIMITS = [
    "Đầu vào là video render 3D, chưa phải camera thật; xe trong đó không dừng theo đèn.",
    "Vòng kín 5 nút mới chạy với ESP32 ảo; phần cứng thật đã kiểm J1, J2.",
    "Tốc độ, lưu lượng là ước lượng; chưa thử ngoài đường thật.",
    "Lợi ích riêng của luật chặn đoạn đầy và chống bỏ đói chưa được đo.",
    "SUMO bỏ mạng HCM corridor vì ở đó EdgeFlow chỉ cho 42–46 % xe đi hết.",
]
P_DEPLOY = [
    ("Mỗi ngã tư", "1 camera, 1 máy biên, 1 ESP32 (≈ 220.000 đ phần điều khiển)."),
    ("Mở rộng", "thêm nút = thêm 1 ESP32 + khai báo topology; dashboard đã chạy trên đồ thị TP.HCM (Hình 6)."),
]
P_REFS = [
    "P. Varaiya, “Max pressure control of a network of signalized intersections,” Transp. Res. Part C, 36, 2013.",
    "Ultralytics, “YOLO11,” 2024.",
    "P. A. Lopez et al., “Microscopic traffic simulation using SUMO,” IEEE ITSC, 2018.",
]

# Dashboard thật (17/11): chụp bằng Chrome headless khi chạy vòng kín 5 nút trên Mac (vision đọc
# video_demo_5nut_150s.mp4 → graph-control edgeflow → 5 ESP32 ảo, API + dashboard native), có chèn lỗi
# J3 mất Wi-Fi và J2 nút khẩn. Ảnh ở _nguon/anh/hinh5_dashboard*.png.
P_FIG5 = ("Dashboard chạy thật, lúc J3 bị cắt Wi-Fi: J3 báo mất kết nối, các nút khác đang qua vàng / đỏ "
          "toàn phần để đổi pha; mỗi ô hiện pha và xe chờ từng hướng.")
# 17/11: Hình 6 đổi từ trang chẩn đoán J1 (anh/hinh6_ap_luc_j1.png, vẫn giữ) sang bản đồ HCM trên dashboard
# (anh/hcm_map.png cắt thành hinh6_ban_do_hcm.jpg). Nguồn vị trí 793 nút CHƯA kiểm: không viết "camera thật".
P_FIG6 = ("Đồ thị đường TP.HCM trên dashboard: 793 nút, 5487 cạnh (hcm_realworld_v1). Số trong vòng là số "
          "nút gộp khi thu nhỏ; màu hàng đợi là mô phỏng SUMO, chưa nối camera thật. Nền © OpenStreetMap.")
