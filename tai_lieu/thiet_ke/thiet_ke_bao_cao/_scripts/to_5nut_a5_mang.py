"""Tờ A.5 (bộ 5 nút): khối AI biên (Pi 5), máy chủ điều phối (laptop), mạng Wi-Fi và giao tiếp MQTT.

Topic đọc từ vedc-traffic-flow/contracts/topics.py, thời gian an toàn đọc từ firmware (ban_ve_5nut_chung).
"""
from __future__ import annotations

import ban_ve_5nut_chung as K
from ban_ve_mach_chung import (CSI, CSI_NEN, DIEU_PHOI, DIEU_PHOI_NEN, INK, INK2, INK3, MANG, MANG_NEN, NUT, NUT_NEN,
                               RULE, W, H, bang, chu, duong, ghi_chu, hop, khung_to, nhan, the)
from drawio_lib import FLOW, Page

QUAN_SAT, LENH, PHAN_HOI = FLOW["observe"], FLOW["command"], FLOW["feedback"]


def khoi(p: Page, cid: str, x: float, y: float, w: float, h: float, tieu_de: str, mau: str, nen: str) -> None:
    hop(p, cid, x, y, w, h, fill=nen, stroke=mau, sw=1.8, r=10)
    hop(p, f"{cid}_hdr", x, y, w, 30, tieu_de, fill=mau, stroke=mau, sw=1, r=10, size=11.5, bold=True,
        color="#FFFFFF", align="left", pad=12)


def o(p: Page, cid: str, x: float, y: float, w: float, h: float, txt: str, mau: str) -> None:
    hop(p, cid, x, y, w, h, txt, fill="#FFFFFF", stroke=mau, sw=1.3, r=5, size=10, pad=6)


def he_thong(p: Page) -> None:
    nhan(p, "ht", 50, 46, 950, "1", "SƠ ĐỒ HỆ THỐNG", "mọi thiết bị nói chuyện qua Wi-Fi, không có dây tín hiệu")
    hop(p, "wifi", 50, 96, 950, 520, fill="#FFFCF5", stroke=MANG, sw=1.6, r=14, dashed=True)
    chu(p, "wifi_t", 64, 592, 600, 18,
        '<b>Wi-Fi 2,4 GHz</b> · router riêng của đội · ESP32 không vào được 5 GHz',
        size=10.5, color=MANG)
    # Pi 5
    khoi(p, "pi", 70, 116, 250, 300, "Raspberry Pi 5 · AI biên", CSI, CSI_NEN)
    for i, txt in enumerate(["<b>File video demo</b><br>render 3D toàn sa bàn",
                             "<b>YOLO (ONNX)</b><br>phát hiện xe trên khung hình",
                             "<b>Đếm theo ROI</b><br>hàng đợi từng hướng, J1–J5",
                             "<b>MQTT client</b><br>gửi telemetry + health"]):
        o(p, f"pi_o{i}", 90, 158 + i * 62, 210, 48, txt, CSI)
        if i:
            duong(p, f"pi_a{i}", [(195, 158 + i * 62 - 14), (195, 158 + i * 62)], CSI, width=1.4, end="block", size=5)
    chu(p, "pi_khong", 70, 424, 250, 30, "Demo không lắp camera: đọc file video<br>(giới hạn ghi trong báo cáo)",
        size=9.5, color=INK2, align="center")
    hop(p, "router", 95, 478, 200, 46, "<b>Router Wi-Fi</b> · 2,4 GHz<br>mọi gói tin vật lý đi qua đây", fill=MANG_NEN,
        stroke=MANG, sw=1.6, r=6, size=9.5)
    chu(p, "f_note", 70, 532, 250, 40, "Mũi tên là luồng tin logic giữa các khối; laptop, Pi và 5 ESP32 đều "
        "vào router.", size=9, color=INK2, align="center")
    # Laptop
    khoi(p, "lt", 400, 116, 270, 400, "Laptop · máy chủ điều phối", DIEU_PHOI, DIEU_PHOI_NEN)
    chu(p, "lt_dk", 412, 148, 260, 16, "Docker compose · profile hardware", size=9.5, color=INK2)
    hop(p, "broker", 420, 172, 240, 70, "<b>Mosquitto · MQTT broker</b><br>cổng 1883", fill="#FFFFFF",
        stroke=MANG, sw=2, r=6, size=10.5)
    o(p, "gc", 420, 270, 240, 56, "<b>graph-control</b><br>EdgeFlow (mặc định) · Max-Pressure", DIEU_PHOI)
    o(p, "api", 420, 346, 112, 56, "<b>API</b><br>:8000", DIEU_PHOI)
    o(p, "dash", 548, 346, 112, 56, "<b>Dashboard</b><br>:3000", DIEU_PHOI)
    duong(p, "api_dash", [(532, 374), (548, 374)], DIEU_PHOI, width=1.4, end="block", size=5)
    chu(p, "lt_bg", 412, 420, 250, 80, "Ban giám khảo xem dashboard: pha đèn, hàng đợi, ACK của ESP32, sự cố.",
        size=9.5, color=INK2)
    # ESP32
    khoi(p, "esp", 760, 116, 220, 460, "5 nút chấp hành", NUT, NUT_NEN)
    for i, n in enumerate(K.NODES):
        y = 160 + i * 80
        hop(p, f"esp_{n}", 780, y, 180, 62, f"<b>ESP32 {n}</b><br>DevKitC-32U · 4 hướng đèn", fill="#FFFFFF",
            stroke=NUT, sw=1.4, r=6, size=10)
    # luồng tin
    duong(p, "f_tel", [(300, 345), (360, 345), (360, 196), (420, 196)], QUAN_SAT, width=2.2, end="block")
    the(p, "f_tel_t", 360, 270, "telemetry", QUAN_SAT, size=9)
    duong(p, "f_bg", [(540, 242), (540, 270)], QUAN_SAT, width=2, end="block", size=6)
    xa, xc = 708, 736                 # trục phản hồi, trục lệnh (giữa laptop và khối ESP32)
    duong(p, "f_ack", [(xa, 160 + 44), (xa, 160 + 4 * 80 + 44)], PHAN_HOI, width=1.6)
    duong(p, "f_ack2", [(xa, 230), (660, 230)], PHAN_HOI, width=2.2, end="block")
    duong(p, "f_cmd", [(660, 290), (xc, 290), (xc, 191), (780, 191)], LENH, width=2.2, end="block", jump=True)
    for i, n in enumerate(K.NODES[1:], start=1):
        duong(p, f"f_cmd{n}", [(xc, 191), (xc, 160 + i * 80 + 22), (780, 160 + i * 80 + 22)], LENH, width=1.6,
              end="block", size=5)
    for i, n in enumerate(K.NODES):    # vẽ sau trục lệnh để cung vượt nằm trên nhánh phản hồi
        duong(p, f"f_ack{n}", [(780, 160 + i * 80 + 44), (xa, 160 + i * 80 + 44)], PHAN_HOI, width=1.6, jump=True)
    # chú giải luồng thay cho thẻ đè lên dây
    for i, (mau, ten) in enumerate(((QUAN_SAT, "telemetry"), (LENH, "command"), (PHAN_HOI, "ack · health · fault"))):
        x = 412 + (0, 112, 226)[i]
        duong(p, f"f_cg{i}", [(x, 545), (x + 26, 545)], mau, width=2.4, end="block", size=5)
        chu(p, f"f_cg{i}_t", x + 32, 537, 120, 16, ten, size=9.5, color=mau, bold=True)


def bang_topic(p: Page) -> float:
    nhan(p, "tp", 1030, 46, 520, "2", "TOPIC MQTT", "contracts/topics.py")
    t = K.doc_topic()
    rows = [["LOẠI", "TOPIC", "GỬI › NHẬN"],
            ["Telemetry", t["TELEMETRY"], "Pi › graph-control, API"],
            ["Lệnh", t["COMMAND"], "graph-control › ESP32"],
            ["ACK", t["ACK"], "ESP32 › graph-control, API"],
            ["Health", t["HEALTH"], "ESP32, Pi › API"],
            ["Sự cố", t["SIGNAL_FAULT"], "ESP32 › API, dashboard"]]
    mau = {(1, 0): QUAN_SAT, (2, 0): LENH, (3, 0): PHAN_HOI, (4, 0): PHAN_HOI, (5, 0): PHAN_HOI}
    y = bang(p, "tp_b", 1030, 92, [72, 290, 158], rows, row_h=34, size=9.5, mau=mau, dam=set(mau))
    chu(p, "tp_g", 1030, y + 6, 520, 30,
        "ACK: ACCEPTED › APPLIED, hoặc REJECTED / EXPIRED / FAILED. Sự cố: disconnect, feedback_error, emergency, "
        "hardware.", size=9.5, color=INK2)
    return y + 40


def thoi_gian(p: Page, y0: float) -> float:
    nhan(p, "tg", 1030, y0, 520, "3", "THỜI GIAN AN TOÀN", "do ESP32 quyết, đọc từ firmware")
    t = K.doc_thoi_gian()
    s = lambda k: f"{K.vn(t[k], 0 if t[k] >= 1 else 2)} s"  # noqa: E731
    rows = [["TÌNH HUỐNG", "ĐÈN", "THỜI GIAN"],
            ["Đổi pha", "vàng rồi đỏ hết", f"{s('DURATION_YELLOW')} + {s('DURATION_ALL_RED')}"],
            ["Xanh mỗi pha", "giới hạn cứng", f"{s('DEFAULT_MIN_GREEN')} – {s('DEFAULT_MAX_GREEN')}"],
            ["Mất lệnh", f"sau {s('NETWORK_TIMEOUT')} tự chạy dự phòng", f"xanh {s('FALLBACK_GREEN')}/pha"],
            ["Khởi động", "vàng nhấp nháy", s("STARTUP_FLASH")],
            ["Xung đột / đọc ngược sai", "đỏ hết, vàng nhấp nháy", s("FAULT_FLASH_HOLD")],
            ["Nút khẩn", "vàng nhấp nháy, từ chối lệnh", f"chống dội {K.vn(t['SAFE_STOP_DEBOUNCE'] * 1000, 0)} ms"],
            ["Health", "ESP32 báo trạng thái", f"mỗi {s('HEALTH_PERIOD')}"]]
    return bang(p, "tg_b", 1030, y0 + 46, [150, 220, 150], rows, row_h=24, size=9.5,
                dam={(i, 0) for i in range(1, 8)})


def pi_board(p: Page) -> None:
    nhan(p, "pb", 50, 640, 420, "4", "RASPBERRY PI 5", "cổng dùng trong demo · minh họa")
    x0, y0, k = 80, 700, 2.9
    w, h = 85 * k, 56 * k
    hop(p, "pb_board", x0, y0, w, h, fill="#2F7D4F", stroke="#1E5534", sw=1.6, r=8)
    for i in range(20):
        for j in range(2):
            hop(p, f"pb_gpio{i}{j}", x0 + 22 + i * 9.6, y0 + 6 + j * 8, 6, 6, fill="#D4AF37", stroke="none", sw=0)
    hop(p, "pb_soc", x0 + 70, y0 + 52, 56, 56, "SoC", fill="#B9BEC4", stroke="#5B6470", sw=1, size=9, pad=0)
    hop(p, "pb_ram", x0 + 136, y0 + 58, 40, 44, "RAM<br>8 GB", fill="#1E2329", stroke="#000", sw=1, size=8,
        color="#FFFFFF", pad=0)
    hop(p, "pb_usb", x0 + w - 6, y0 + 22, 44, 54, "USB ×4", fill="#C9CED5", stroke=INK2, sw=1, size=8, pad=0)
    hop(p, "pb_eth", x0 + w - 6, y0 + 100, 44, 52, "LAN", fill="#C9CED5", stroke=INK2, sw=1, size=8, pad=0)
    hop(p, "pb_c", x0 + 18, y0 + h - 18, 30, 24, "", fill="#C9CED5", stroke=CSI, sw=2, r=4)
    hop(p, "pb_hdmi", x0 + 62, y0 + h - 16, 70, 20, "2 × micro-HDMI", fill="#C9CED5", stroke=INK2, sw=1, size=7.5,
        pad=0)
    for i, xx in enumerate((x0 + 150, x0 + 186)):
        hop(p, f"pb_cam{i}", xx, y0 + h - 30, 26, 12, "", fill="#EDEDED", stroke=INK2, sw=1)
    duong(p, "pb_c_l", [(x0 + 33, y0 + h + 6), (x0 + 33, y0 + h + 30)], CSI, width=1.6)
    chu(p, "pb_c_t", x0 + 38, y0 + h + 16, 200, 28, "<b>USB-C nguồn (P1)</b> · adapter riêng", size=9.5, color=CSI)
    chu(p, "pb_cam_t", x0 + 138, y0 + h - 52, 120, 16, "CAM/DISP: không dùng", size=8.5, color="#FFFFFF")
    chu(p, "pb_gpio_t", x0 + 22, y0 + 26, 200, 14, "GPIO 40 chân: không dùng", size=8.5, color="#FFFFFF")
    chu(p, "pb_wifi", x0 + w + 46, y0 + 50, 110, 44, "<b>Wi-Fi tích hợp</b><br>vào router", size=9.5, color=MANG)


def ghi(p: Page) -> None:
    nhan(p, "gc_h", 500, 640, 400, "5", "MẠNG VÀ VẬN HÀNH", "")
    ghi_chu(p, "gc", 500, 680, 400, [
        "ESP32 chỉ chạy 2,4 GHz: router phát băng 2,4 GHz (hoặc SSID 2,4 GHz riêng). SSID không được có dấu nháy.",
        "Đổi mạng: <b>set_network.sh</b> “SSID” “mật khẩu” (ghi secrets.ini, lấy IP laptop), nạp lại 5 board, "
        "sửa MQTT_HOST trong .env.rpi trên Pi.",
        "Đặt EDGEFLOW_TOPOLOGY=tabletop_5nut_v1 ở cả laptop lẫn Pi.",
        "Mất Wi-Fi hoặc laptop: sau 5 s mỗi ESP32 tự chạy chu kỳ dự phòng, đèn không bao giờ tắt hay cùng xanh.",
    ], tieu_de="ĐỔI MẠNG, MẤT MẠNG", size=9.5, gap=3)


def page() -> Page:
    p = Page("A.5 AI biên, mạng, MQTT", W, H)
    khung_to(p)
    he_thong(p)
    y = bang_topic(p)
    yv = thoi_gian(p, y + 4) + 30
    pi_board(p)
    ghi(p)
    nhan(p, "vk", 1030, yv, 520, "6", "MỘT VÒNG ĐIỀU KHIỂN", "")
    ghi_chu(p, "vk_gc", 1030, yv + 40, 520, [
        "Pi đếm xe trong ROI từng hướng, gửi <b>telemetry</b> cho mỗi nút.",
        "graph-control tính trên đồ thị 5 nút (EdgeFlow hoặc Max-Pressure), gửi <b>command</b>: pha xanh + thời lượng.",
        "ESP32 kiểm giới hạn an toàn (bảng 3): nhận thì trả <b>ACK ACCEPTED</b>, chuyển qua vàng, đỏ hết rồi "
        "<b>APPLIED</b>; vi phạm thì REJECTED.",
        "API ghi lại, dashboard vẽ pha đèn và hàng đợi. Thiếu lệnh quá 5 s: ESP32 tự chạy dự phòng.",
    ], tieu_de="TRÌNH TỰ", size=9.5, gap=3)
    K.khung_ten(p, 5, K.SHEETS[4][1], "contracts/topics.py, esp32_signal_controller.ino")
    return p
