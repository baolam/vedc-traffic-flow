"""Tờ A.3 (bộ 5 nút): phân phối nguồn. 2 adapter 5 V không nối chung, mỗi cái qua jack DC → 2 cút WAGO 221-415
(1 cái +5V, 1 cái GND) → đi sao V1–V5 tới chân 5V/GND của PCB từng nút. Pi 5 adapter riêng.
Bảng công suất + sụt áp là ƯỚC TÍNH (ban_ve_5nut_chung.GIA_DINH).
"""
from __future__ import annotations

import ban_ve_5nut_chung as K
from ban_ve_mach_chung import (AN_TOAN, CSI, CSI_NEN, DAY, INK, INK2, INK3, MANG, MANG_NEN, NGUON, NGUON_NEN, NUT,
                               NUT_NEN, W, H, bang, chu, duong, ghi_chu, hop, khung_to, nhan, the, wire)
from drawio_lib import Page

CAM = "#F08C00"

X_O, X_AD, X_JACK, X_WAGO, X_PCB, X_TONG = 60, 170, 360, 500, 860, 1150
LANE = {"B": 120, "A": 440}          # mép trên mỗi làn
BLOCK_H, BLOCK_GAP = 62, 14


def ve_jack(p: Page, cid: str, x: float, yc: float) -> None:
    """Jack DC cái vặn ốc nhìn ngang: đai ốc lục giác, thân ren, 2 chân hàn (+ tâm, − vỏ)."""
    hop(p, f"{cid}_oc", x, yc - 30, 18, 60, "", fill="#B9BEC4", stroke=INK2, sw=1.2, r=2)
    hop(p, f"{cid}_than", x + 18, yc - 20, 34, 40, "", fill="#2B2F35", stroke="#000", sw=1.2, r=3)
    hop(p, f"{cid}_lo", x - 6, yc - 7, 10, 14, "", fill="#1B1E22", stroke="#000", sw=1, r=2)
    for i, (dy, t) in enumerate(((-12, "+"), (12, "−"))):
        hop(p, f"{cid}_ch{i}", x + 52, yc + dy - 3, 28, 6, "", fill="#D4AF37", stroke="#8A6A2A", sw=0.8)
        chu(p, f"{cid}_cht{i}", x + 56, yc + dy - 16, 16, 12, t, size=10, bold=True,
            color=NGUON if t == "+" else INK, align="center")
    chu(p, f"{cid}_t", x - 10, yc + 34, 100, 28, "<b>Jack DC cái</b><br>vặn ốc · tâm +", size=9, align="center")


def ve_wago(p: Page, cid: str, x: float, y: float, h: float, dung: int) -> None:
    """2 cút WAGO 221-415 (thân trong, 5 cần gạt cam): khối trên nối +5V, khối dưới nối GND.
    +5V: cổng 1 nhận dây từ jack, cổng 2.. ra dây V. GND: cổng trên ra dây V, cổng cuối nhận dây từ jack."""
    lit = (set(range(dung)), set(range(dung - 1)) | {4})
    bh = (h - 24) / 2
    for k, (ten, mau) in enumerate((("+5V", NGUON), ("GND", INK))):
        yy = y + k * (bh + 24)
        hop(p, f"{cid}_{k}", x, yy, 120, bh, "", fill="#EEF1F3", stroke="#9AA1A9", sw=1.4, r=4, opacity=95)
        ph = (bh - 12) / 5
        for j in range(5):
            py = yy + 6 + j * ph
            hop(p, f"{cid}_{k}_cg{j}", x + 8, py + 2, 34, ph - 4, "", fill=CAM, stroke="#B86400", sw=1, r=2)
            hop(p, f"{cid}_{k}_lo{j}", x + 100, py + ph / 2 - 3, 14, 6, "", fill=mau if j in lit[k] else "#C9CED5",
                stroke="none", sw=0, r=2)
        chu(p, f"{cid}_{k}_t", x + 46, yy + bh / 2 - 15, 54, 30, f"<b>{ten}</b><br>221-415", size=9, color=mau,
            align="center")
    chu(p, f"{cid}_ghi", x - 10, y + h + 14, 140, 14, f"{dung}/5 cổng mỗi cút", size=9, color=INK2, align="center")


def o_cam(p: Page, cid: str, y: float) -> None:
    hop(p, cid, X_O, y - 26, 80, 52, "<b>Ổ cắm</b><br>220 V", fill="#FFFFFF", stroke=INK2, sw=1.4, r=4, size=10)
    wire(p, f"{cid}_d", [(X_O + 80, y), (X_AD, y)], INK2, width=1.6)


def lan_nguon(p: Page, key: str) -> None:
    ten, amp, nodes = K.NGUON[key]
    top = LANE[key]
    ys = [top + 20 + i * (BLOCK_H + BLOCK_GAP) + BLOCK_H / 2 for i in range(len(nodes))]
    yc = (ys[0] + ys[-1]) / 2
    o_cam(p, f"o{key}", yc)
    hop(p, f"ad{key}", X_AD, yc - 44, 130, 88,
        f'<b style="font-size:12px">Adapter {key}</b><br>{ten}<br><b>5 V · {K.vn(amp, 0)} A</b>'
        f'<br><span style="color:#5B6470">đầu DC 5,5 × 2,1</span>',
        fill=NGUON_NEN, stroke=NGUON, sw=1.6, r=6, size=10)
    wire(p, f"p{key}", [(X_AD + 130, yc), (X_JACK, yc)], NGUON, width=2.2)
    the(p, f"p{key}_t", (X_AD + 130 + X_JACK) / 2, yc - 16, f"P{key}", NGUON, size=9.5)
    ve_jack(p, f"jack{key}", X_JACK, yc)
    h = ys[-1] - ys[0] + 70
    ve_wago(p, f"wago{key}", X_WAGO, yc - h / 2, h, len(nodes) + 1)
    wy = yc - h / 2
    bh = (h - 24) / 2
    ph = (bh - 12) / 5
    cong = lambda k, j: wy + k * (bh + 24) + 6 + j * ph + ph / 2  # noqa: E731
    xr = X_WAGO + 114                     # miệng cổng
    # dây từ jack vòng qua đầu/cuối cút, vào cổng 1 (+5V) và cổng 5 (GND)
    wire(p, f"jw{key}p", [(X_JACK + 80, yc - 12), (X_WAGO - 14, yc - 12), (X_WAGO - 14, wy - 10),
                          (xr + 14, wy - 10), (xr + 14, cong(0, 0)), (xr, cong(0, 0))], NGUON, width=2.2)
    wire(p, f"jw{key}n", [(X_JACK + 80, yc + 12), (X_WAGO - 14, yc + 12), (X_WAGO - 14, wy + h + 10),
                          (xr + 14, wy + h + 10), (xr + 14, cong(1, 4)), (xr, cong(1, 4))], DAY, width=2.2)
    m = len(nodes)
    for i, (n, y) in enumerate(zip(nodes, ys)):
        # GND đứng bên trái, tăng dần; +5V đứng bên phải, giảm dần: chỉ còn các chỗ vượt bắt buộc (dây cách điện)
        xg, xo = X_WAGO + 140 + i * 16, X_WAGO + 220 + (m - 1 - i) * 16
        yv = cong(0, i + 1)
        pv = [(xr, yv), (X_PCB, yv)] if abs(yv - (y - 6)) < 10 else [(xr, yv), (xo, yv), (xo, y - 6), (X_PCB, y - 6)]
        duong(p, f"v{n}p", pv, NGUON, width=2.2, jump=True)
        duong(p, f"v{n}n", [(xr, cong(1, i)), (xg, cong(1, i)), (xg, y + 6), (X_PCB, y + 6)], DAY, width=2.2,
              jump=True)
        dai = K.lam_tron_cat(K.dai_v(n)) / 1000
        the(p, f"v{n}_t", X_PCB - 46, y - 22, f"V{n[1]} · {K.vn(dai)} m", NGUON, size=9)
        y0 = y - BLOCK_H / 2
        hop(p, f"pcb{n}", X_PCB, y0, 180, BLOCK_H,
            f'<b>PCB {n}</b> · DevKitC-32U<br><span style="color:#5B6470">chân 5V / GND (J2·19 / J2·14)</span>',
            fill=NUT_NEN, stroke=NUT, sw=1.5, r=4, size=10, align="left", pad=10)
        hop(p, f"usb{n}", X_PCB + 180, y - 11, 64, 22, "micro-USB", fill="#FFFFFF", stroke=INK3, sw=1.2, size=9,
            color=INK2, pad=0)
        duong(p, f"usb{n}_x", [(X_PCB + 244, y), (X_PCB + 262, y)], INK3, width=1.4, dashed=True)
        chu(p, f"usb{n}_t", X_PCB + 266, y - 8, 70, 16, "chỉ khi nạp", size=9, color=INK2)
    tai = len(nodes) * K.GIA_DINH["board_dinh_A"]
    hop(p, f"tong{key}", X_TONG + 50, yc - 50, 350, 100,
        f'<div style="font-size:10px;letter-spacing:0.08em;color:{INK2};font-weight:bold">NGUỒN {key} · '
        f'{" ".join(nodes)}</div>'
        f'<div style="font-size:20px;font-weight:bold;color:{NGUON};margin-top:4px">{K.vn(tai, 1)} A / '
        f'{K.vn(amp, 0)} A = {tai / amp * 100:.0f} %</div>'
        f'<div style="color:{INK2};margin-top:2px">{len(nodes)} board × {K.vn(K.GIA_DINH["board_dinh_A"], 1)} A '
        f'đỉnh (ước, chưa đo) · {K.vn(5 * tai, 1)} W</div>',
        fill="#FFFFFF", stroke=NGUON, sw=1.4, r=6, size=10.5, align="left", valign="top", pad=12)


def lan_pi(p: Page) -> None:
    y = 690
    o_cam(p, "oPi", y)
    hop(p, "adPi", X_AD, y - 34, 130, 68, '<b>Adapter USB-C</b><br>riêng cho Pi 5<br>(chính hãng 5,1 V 5 A '
        'khuyên dùng)', fill=CSI_NEN, stroke=CSI, sw=1.6, r=6, size=9.5)
    wire(p, "p1", [(X_AD + 130, y), (X_PCB, y)], CSI, width=2.2)
    the(p, "p1_t", 560, y - 16, "P1 · USB-C", CSI, size=9.5)
    hop(p, "pi", X_PCB, y - 31, 180, 62, "<b>Raspberry Pi 5</b><br>YOLO đọc file video · Wi-Fi", fill=CSI_NEN,
        stroke=CSI, sw=1.5, r=4, size=10)
    hop(p, "laptop", X_TONG + 50, y - 46, 165, 92,
        "<b>Laptop</b><br>sạc riêng<br>broker MQTT, graph-control,<br>API, dashboard", fill=MANG_NEN, stroke=MANG,
        sw=1.4, r=6, size=9.5)
    hop(p, "router", X_TONG + 235, y - 46, 165, 92, "<b>Router Wi-Fi</b><br>2,4 GHz, LAN riêng<br>adapter riêng",
        fill=MANG_NEN, stroke=MANG, sw=1.4, r=6, size=9.5)
    chu(p, "wifi_t", 560, y + 10, 300, 16,
        "Không nối dây nguồn hay dây tín hiệu nào với sa bàn: chỉ Wi-Fi", size=9.5, color=INK2)


def bang_sut_ap(p: Page) -> float:
    y = 790
    nhan(p, "sa_h", 50, y - 46, 860, "3", "SỤT ÁP TRÊN DÂY V",
         f'dòng đỉnh {K.vn(K.GIA_DINH["board_dinh_A"], 1)} A/board · đồng 24 AWG '
         f'{K.vn(K.GIA_DINH["ohm_m_24awg"], 3)} Ω/m')
    rows = [["NHÁNH", "TỚI", "NGUỒN", "DÀI 1 CHIỀU", "2 + 2 LÕI", "1 + 1 LÕI", "ÁP TẠI BOARD (2 + 2)"]]
    mau = {}
    for i, n in enumerate(K.NODES, start=1):
        d2, d1 = K.sut_ap(n, 2), K.sut_ap(n, 1)
        rows.append([f"V{n[1]}", f"PCB {n}", K.nguon_cua(n), f"{K.vn(K.dai_v(n) / 1000)} m",
                     f"{K.vn(d2 * 1000, 0)} mV", f"{K.vn(d1 * 1000, 0)} mV", f"{K.vn(5 - d2)} V"])
        mau[(i, 0)] = NGUON
    day = bang(p, "sa", 50, y, [62, 100, 66, 110, 110, 110, 172], rows, row_h=22, size=10, mau=mau,
               dam={(i, 0) for i in range(1, 6)} | {(3, 4)})
    return ghi_chu(p, "sa_gc", 50, day + 10, 730, [
        f"Mục tiêu ≥ {K.vn(K.GIA_DINH['v_toi_thieu'])} V tại board (ve_tam_5nut.MAX_DROP_V). Nhánh dài nhất "
        f"V3 (B → J3, {K.vn(K.dai_v('J3') / 1000)} m) vẫn sụt &lt; 0,1 V kể cả 1 + 1 lõi.",
        "Nếu dùng dây CCA (nhôm mạ đồng), điện trở cao hơn ~1,6 lần: vẫn đạt. "
        "Chưa tính điện trở tiếp xúc của WAGO, mối hàn và jack.",
    ], tieu_de="GIẢ ĐỊNH", size=9.5, gap=3)


def quy_tac(p: Page) -> None:
    nhan(p, "qt_h", 940, 744, 610, "4", "QUY TẮC AN TOÀN NGUỒN", "")
    ghi_chu(p, "qt", 940, 786, 610, [
        "<b>Không nối chung hai nguồn</b>, cả 5 V lẫn GND. Mỗi nút thuộc đúng một nguồn; các ESP32 không có "
        "dây tín hiệu nào với nhau, chỉ nói chuyện qua Wi-Fi/MQTT.",
        "<b>Mỗi board một nguồn tại một lúc</b> (Espressif DevKitC: chỉ dùng một trong micro-USB, chân 5V, chân "
        "3V3). Nạp firmware: rút dây V của nút đó, cắm micro-USB, nạp xong rút USB rồi mới nối lại V.",
        "Không có cầu chì hay diode: chập 5 V–GND trên một nhánh làm sập cả nguồn đó (các nút cùng nguồn reset). "
        "Adapter có tự ngắt quá dòng hay không: <b>chưa kiểm</b>.",
        "Thứ tự bật: nối jack, WAGO, dây V xong mới cắm adapter vào ổ. Đo cực tính đầu ra jack bằng đồng hồ "
        "trước khi nối vào PCB lần đầu.",
    ], tieu_de="TRƯỚC KHI CẮM ĐIỆN", size=9.5, gap=3)


def page() -> Page:
    p = Page("A.3 Phân phối nguồn", W, H)
    khung_to(p)
    nhan(p, "td", 50, 46, 1110, "1", "SƠ ĐỒ PHÂN PHỐI NGUỒN 5 V",
         "2 adapter độc lập, đi sao tới từng nút · 5 V vào thẳng chân 5V")
    nhan(p, "tai", 1200, 46, 350, "2", "TẢI MỖI NGUỒN", "ước tính")
    lan_nguon(p, "B")
    yv = 405
    duong(p, "ranh", [(50, yv), (1550, yv)], AN_TOAN, width=1.8, dashed=True, dash="10 6")
    hop(p, "ranh_t", 560, yv - 12, 480, 24, "KHÔNG nối 5 V hay GND giữa nguồn B và nguồn A", fill="#FFFFFF",
        stroke=AN_TOAN, sw=1.4, r=12, size=10.5, color=AN_TOAN, bold=True)
    lan_nguon(p, "A")
    duong(p, "ranh2", [(50, 632), (1550, 632)], INK3, width=1.2, dashed=True, dash="6 5")
    chu(p, "ranh2_t", 60, 640, 400, 16, "Thiết bị ngoài mạch đèn (nguồn riêng)", size=10, color=INK2, bold=True)
    lan_pi(p)
    bang_sut_ap(p)
    quy_tac(p)
    K.khung_ten(p, 3, "Phân phối nguồn 5 V và công suất", "ve_tam_5nut.py (dài dây), nhãn adapter (dòng)")
    return p
