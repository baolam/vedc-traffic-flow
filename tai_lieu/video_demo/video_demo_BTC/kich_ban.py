"""Kịch bản video demo EdgeFlow AI (đội 31µF) - nguồn duy nhất cho lời thoại, phụ đề và cảnh quay.

Mỗi cảnh: lời thoại (từng câu), danh sách shot (nguồn, giây vào, giây ra tối đa, trọng số thời lượng),
chip tiêu đề và nhãn chú thích. `build_video.py` đọc file này.

Trong phụ đề, *từ* được tô vàng. `say` là cách đọc cho giọng máy tạm (TTS), không hiện ra màn hình.
"""

DEMO = "../demo_guiBTC"
YOLO = "../vedc-traffic-flow/artifacts/yolo_demo_annotated.mp4"  # YOLO thật chạy trên video render
HUD = "../thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo/video_trinh_dien_150s.mp4"  # dashboard minh họa

# shot: dict(src, t0, t1 (giây ra tối đa), w (trọng số), zoom=(z0, z1), cx/cy (tâm zoom 0..1),
#            stab (khử rung), wide (video 16:9 đặt trên nền mờ), speed (mặc định tự tính))
SCENES = [
    dict(
        id="S1", chip="EdgeFlow AI", chip_color="green", music="intro",
        lines=[
            dict(text="Bạn đã bao giờ chờ *đèn đỏ* thật lâu, trong khi hướng bên kia lại *chẳng có chiếc xe nào*?"),
            dict(text="Xin chào, mình là *Hiển*, đội *31µF*, đến từ *ĐH FPT TP.HCM*, liên minh *ĐH Công nghệ Kỹ thuật TP.HCM*.",
                 say="Xin chào, mình là Hiển, đội ba mốt micro Fara, Đại học FPT thành phố Hồ Chí Minh."),
            dict(text="Đây là *EdgeFlow AI*: đèn giao thông biết nhìn đường, chạy AI *ngay tại biên*.",
                 say="Đây là EdgeFlow AI: đèn giao thông biết nhìn đường, chạy trí tuệ nhân tạo ngay tại biên."),
            dict(text="Không có chu kỳ cố định: đèn tự chọn hướng được đi theo *số xe đang chờ*."),
        ],
        shots=[
            dict(src=f"{DEMO}/5.mp4", t0=0.0, t1=2.2, w=1.6, zoom=(1.25, 1.1), cy=0.75),
            dict(src=f"{DEMO}/1.mp4", t0=12.6, t1=15.0, w=1.4, zoom=(1.0, 1.15)),
            dict(src=YOLO, t0=4.0, t1=7.0, w=1.6, wide=True, zoom=(1.0, 1.25), cx=0.3),
            dict(src=f"{DEMO}/5.mp4", t0=14.0, t1=30.0, w=6.5, zoom=(1.0, 1.18)),
            dict(src=HUD, t0=35.0, t1=47.0, w=5.0, wide=True, fit=True, zoom=(1.0, 1.08), label="Mô phỏng 3D minh họa"),
        ],
        labels=[  # (giây trong cảnh, giây kết thúc, chữ, x, y) - toạ độ khung 1080x1920
        ],
        title_card=dict(at=8.5, dur=3.2, big="EdgeFlow AI", small="Điều khiển đèn giao thông thích ứng · AI tại biên"),
    ),
    dict(
        id="S2", chip="01 · Demo hệ thống", chip_color="green", music="groove",
        lines=[
            dict(text="Và đây là sa bàn hai ngã tư *J1* và *J2* của tụi mình.",
                 say="Đây là sa bàn hai ngã tư Giây Một và Giây Hai của tụi mình."),
            dict(text="Video giao thông được đưa vào *Raspberry Pi 5*, với mô hình *YOLO* đội tự huấn luyện để đếm xe chờ ở từng hướng.",
                 say="Video giao thông được đưa vào Raspberry Pi năm, mô hình YOLO do đội tự huấn luyện đếm số xe chờ ở từng hướng."),
            dict(text="Số liệu đi qua *MQTT* đến bộ điều khiển EdgeFlow: hướng *đông xe hơn* sẽ được ưu tiên đèn xanh.",
                 say="Số liệu đi qua MQTT tới bộ điều khiển EdgeFlow. Hướng nào đông xe hơn sẽ được ưu tiên đèn xanh."),
            dict(text="Lệnh đi qua WiFi xuống *hai ESP32*, và đèn trên sa bàn *đổi pha* theo.",
                 say="Lệnh đi qua WiFi xuống hai ESP32, và đèn trên sa bàn đổi pha theo."),
        ],
        shots=[
            dict(src=f"{DEMO}/1.mp4", t0=0.0, t1=5.5, w=3.0, zoom=(1.0, 1.12)),
            dict(src=YOLO, t0=10.0, t1=22.0, w=4.5, wide=True, zoom=(1.0, 1.35), cx=0.32, cy=0.45,
                 label="YOLO đếm xe trong từng làn (video render 3D)"),
            dict(src=HUD, t0=57.0, t1=70.0, w=4.5, wide=True, zoom=(1.0, 1.1), label="Mô phỏng 3D minh họa"),
            dict(src=f"{DEMO}/1.mp4", t0=11.5, t1=20.5, w=3.5, zoom=(1.05, 1.2), cy=0.45),
            dict(src=f"{DEMO}/2.mp4", t0=10.2, t1=16.0, w=2.5, zoom=(1.0, 1.1), stab=True),
        ],
        labels=[(0.4, 3.0, "J2", 560, 330), (0.4, 3.0, "J1", 360, 1250)],
        flow=True,  # hiện chuỗi Video → YOLO → MQTT → ESP32 ở câu 3
    ),
    dict(
        id="S3", chip="02 · Dừng khẩn cấp", chip_color="red", music="break",
        lines=[
            dict(text="Nhưng khi gặp *sự cố* trên đường thì sao?"),
            dict(text="Ấn ngay *nút khẩn cấp*: cả ngã tư chuyển ngay sang *vàng nhấp nháy*.",
                 say="Chỉ cần ấn nút dừng khẩn cấp: cả ngã tư chuyển ngay sang vàng nhấp nháy, báo mọi hướng đi chậm lại."),
            dict(text="Nhả nút: *vàng 3 giây*, *đỏ toàn phần 2 giây*, rồi mới chạy lại như đèn giao thông bình thường.",
                 say="Nhả nút, đèn không nhảy thẳng sang xanh, mà đi đúng trình tự an toàn: vàng ba giây, đỏ toàn phần hai giây, rồi mới chạy lại."),
        ],
        shots=[
            dict(src=f"{DEMO}/5.mp4", t0=4.5, t1=9.5, w=4.0, zoom=(1.0, 1.0)),
            dict(src=f"{DEMO}/4.mp4", t0=8.6, t1=11.8, w=2.2, zoom=(1.0, 1.15)),
            dict(src=f"{DEMO}/5.mp4", t0=9.5, t1=14.0, w=3.0, zoom=(1.2, 1.3), cy=0.35),
            dict(src=f"{DEMO}/5.mp4", t0=36.5, t1=46.5, w=6.5, zoom=(1.0, 1.08), fit=True),
        ],
        labels=[],
        impact_line=1,  # tiếng "bùm" khi câu 2 bắt đầu
    ),
    dict(
        id="S4", chip="03 · ESP32", chip_color="yellow", music="groove",
        lines=[
            dict(text="Mỗi ngã tư có một vi điều khiển *ESP32* riêng."),
            dict(text="Nhận lệnh qua MQTT, bật đèn, đọc nút khẩn cấp, và *tự giữ thời gian an toàn*.",
                 say="Nó nhận lệnh qua MQTT, điều khiển đèn, đọc nút khẩn cấp, và tự giữ mọi thời gian an toàn."),
            dict(text="Khi mất lệnh quá *5 giây*, yên tâm: ESP32 tự chạy *chu kỳ dự phòng*.",
                 say="Mất lệnh quá năm giây, ESP32 tự chạy chu kỳ dự phòng. Đèn không bao giờ bị bỏ mặc."),
        ],
        shots=[
            dict(src=f"{DEMO}/4.mp4", t0=4.4, t1=8.0, w=4.0, zoom=(1.0, 1.12), stab=True),
            dict(src=f"{DEMO}/2.mp4", t0=6.3, t1=9.0, w=3.0, zoom=(1.05, 1.15), stab=True),
            dict(src=f"{DEMO}/1.mp4", t0=6.6, t1=9.8, w=3.0, zoom=(1.0, 1.1), stab=True),
        ],
        labels=[],
    ),
    dict(
        id="S5", chip="04 · Raspberry Pi 5", chip_color="blue", music="groove",
        lines=[
            dict(text="Còn bộ não thị giác chính là *Raspberry Pi 5*.",
                 say="Còn bộ não thị giác là Raspberry Pi năm."),
            dict(text="YOLO chạy *ngay trên thiết bị*, chỉ gửi số xe và lưu lượng, hoàn toàn *không gửi hình ảnh* lên đám mây.",
                 say="YOLO chạy ngay trên thiết bị, chỉ gửi đi số xe đếm được, không gửi hình ảnh lên đám mây: nhanh hơn, và riêng tư hơn."),
        ],
        shots=[
            dict(src=f"{DEMO}/3.mp4", t0=4.6, t1=10.0, w=5.0, zoom=(1.0, 1.15), stab=True),
            dict(src=f"{DEMO}/3.mp4", t0=27.0, t1=30.4, w=3.5, zoom=(1.1, 1.2), stab=True),
        ],
        labels=[],
    ),
    dict(
        id="S6", chip="", chip_color="green", music="outro",
        lines=[
            dict(text="EdgeFlow AI: đèn giao thông *biết nhìn*, *biết nghĩ*, và *luôn an toàn*."),
            dict(text="Chúng mình là đội *31µF*. Hẹn gặp lại ở *chung kết VEDC 2026*!",
                 say="Chúng mình là đội ba mốt micro Fara. Hẹn gặp lại ở VEDC hai không hai sáu!"),
        ],
        shots=[
            dict(src=f"{DEMO}/5.mp4", t0=16.0, t1=30.0, w=1.0, zoom=(1.25, 1.0)),
        ],
        labels=[],
        end_card=dict(big="EdgeFlow AI", small="Đội 31µF · ĐH FPT TP.HCM · VEDC 2026", hold=2.5),
    ),
]
