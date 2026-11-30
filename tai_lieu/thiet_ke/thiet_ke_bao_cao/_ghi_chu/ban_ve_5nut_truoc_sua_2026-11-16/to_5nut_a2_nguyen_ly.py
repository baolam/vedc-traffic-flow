"""Tờ A.2 (bộ 5 nút): sơ đồ nguyên lý một nút chấp hành (J1–J5 đấu giống hệt).

Trái: bảng tín hiệu, ghi chú, nguồn 5 V vào. Giữa (khung PCB 5 × 7): U1 DevKitC-32U đủ 38 chân, các trục rẽ nhánh
song song nằm TRÊN PCB. Phải: 4 dải cáp dẹt 4 lõi tới 4 module H1–H4 dán trên bạt. Dưới: nút khẩn NC, tính dòng LED.
Thứ tự trục dây giữ như bộ cũ (EW bên trái NS) để dây từ U1 không cắt trục nào.
"""
from __future__ import annotations

import ban_ve_5nut_chung as K
from ban_ve_5nut_chung import CHAN, DEVKITC_PHAI, DEVKITC_TRAI, MAU, PHA
from ban_ve_mach_chung import (AN_TOAN, CAP, CAP_NEN, DAY, INK, INK2, LED_FILL, MO, NGUON, NGUON_NEN, NUT, NUT_NEN,
                               RULE, TIN_HIEU, TY, W, H, bang, chu, chu_giai, dot, duong, ghi_chu, gnd, hop,
                               khung_to, net_ngan, nhan, sym_ngang, wire)
from to_5nut_a4_pcb import ve_esp32
from drawio_lib import Page

UX, UW = 520, 250
ROW0, PITCH, STUB = 190, 31, 44
X_NET = UX + UW + STUB
XBUS = {"EW": {"G": 850, "Y": 875, "R": 900}, "NS": {"G": 925, "Y": 950, "R": 975}}
X_GND = 1000
PCB_X0, PCB_X1, PCB_Y0, PCB_Y1 = 440, 1020, 96, 880
BAND_X, BAND_W = 1045, 34
MX, MW, MH = 1130, 250, 150
MOD_TOP = {"N": 150, "S": 322, "E": 494, "W": 666}
ROW_OFF = {"GND": 52, "R": 78, "Y": 104, "G": 130}
MOD_PHA = {"NS": ("N", "S"), "EW": ("E", "W")}
NUT_X, NUT_Y1, NUT_Y2 = 832, 906, 946


def row_y(i: int) -> int:
    return ROW0 + i * PITCH


def y_gpio(g: int) -> int:
    return row_y(DEVKITC_PHAI.index(f"IO{g}"))


def ve_u1(p: Page) -> None:
    dung = {f"IO{g}" for g in CHAN.values() if g != CHAN["STATUS_LED"]} | {f"IO{K.SAFE_STOP_GPIO}"}
    top, bot = row_y(0) - 34, row_y(18) + 34
    chu(p, "u1_ten", UX - 30, 112, UW + 60, 20, "<b>U1</b> · ESP32-DevKitC-32U", size=14, align="center")
    chu(p, "u1_phu", UX - 40, 132, UW + 80, 16, "module ESP-32U · USB CP2102 · ổn áp AMS1117-3.3", size=10,
        color=INK2, align="center")
    hop(p, "u1", UX, top, UW, bot - top, fill="#FAFBFC", stroke=INK, sw=1.8, r=3)
    hop(p, "u1_anten", UX + 40, top + 4, UW - 80, 16, '<span style="letter-spacing:0.1em">ĐẦU IPEX · ĂNG-TEN 3 dBi</span>',
        fill="none", stroke=RULE, sw=1, dashed=True, size=8, color=INK2)
    chu(p, "u1_giua", UX + 66, row_y(7) - 6, UW - 132, 110,
        "38 chân, cắm trên<br>2 rào cái<br>Wi-Fi 2,4 GHz<br>mức logic 3,3 V", size=10.5, color=INK2, align="center")
    chu(p, "u1_j2", UX + 6, top + 6, 40, 12, "J2", size=9, color=INK2, bold=True)
    chu(p, "u1_j3", UX + UW - 46, top + 6, 40, 12, "J3", size=9, color=INK2, bold=True, align="right")
    for side, names in (("t", DEVKITC_TRAI), ("p", DEVKITC_PHAI)):
        for i, name in enumerate(names):
            y = row_y(i)
            used = (name in dung or i == 0) if side == "p" else name in ("5V", "GND")
            color = DAY if used else MO
            x0, x1 = (UX - STUB, UX) if side == "t" else (UX + UW, UX + UW + STUB)
            wire(p, f"u1_{side}{i}", [(x0, y), (x1, y)], color, width=1.6 if used else 1.1)
            chu(p, f"u1_{side}{i}_so", x0, y - 14, STUB, 12, str(i + 1), size=9.5, color=INK2 if used else MO,
                align="center")
            nx, align = (UX + 8, "left") if side == "t" else (UX + UW - 98, "right")
            chu(p, f"u1_{side}{i}_ten", nx, y - 9, 90, 18, name, size=11, color=color, align=align, bold=used)
    hop(p, "u1_usb", UX + UW / 2 - 70, bot, 140, 22, "micro-USB · chỉ khi nạp", fill="#FFFFFF", stroke=INK2,
        sw=1.2, size=9.5, color=INK2)


def ve_module(p: Page, a: str) -> None:
    ma, ten, viet = K.MODULE[a]
    top = MOD_TOP[a]
    hop(p, f"{ma}_box", MX, top, MW, MH, fill="#FFFFFF", stroke=NUT, sw=1.5, r=5)
    hop(p, f"{ma}_hdr", MX + 1.5, top + 1.5, MW - 3, 28, f"<b>{ma}</b> · Module đèn hướng {ten}",
        fill=NUT_NEN, stroke="none", sw=0, r=4, size=11, align="left", pad=10)
    wire(p, f"{ma}_hdr_vach", [(MX, top + 30), (MX + MW, top + 30)], NUT, width=1)
    xc = MX + 186
    for c in MAU:
        y = top + ROW_OFF[c]
        chu(p, f"{ma}_{c}_pin", MX + 4, y - 15, 16, 12, c, size=9.5, color=TIN_HIEU[c], align="center", bold=True)
        wire(p, f"{ma}_{c}_a", [(MX, y), (MX + 26, y)], TIN_HIEU[c], width=1.8)
        sym_ngang(p, f"{ma}_{c}_r", "resistors.resistor_1", MX + 26, y, 40, 12)
        wire(p, f"{ma}_{c}_b", [(MX + 66, y), (MX + 88, y)])
        sym_ngang(p, f"{ma}_{c}_led", "opto_electronics.led_2", MX + 88, y, 40, 24, ty=TY["led"], fill=LED_FILL[c])
        wire(p, f"{ma}_{c}_c", [(MX + 128, y), (xc, y)])
    yg = top + ROW_OFF["GND"]
    wire(p, f"{ma}_k", [(xc, top + ROW_OFF["R"]), (xc, top + ROW_OFF["G"])])
    dot(p, f"{ma}_k_dot", xc, top + ROW_OFF["Y"])
    dot(p, f"{ma}_k_dot2", xc, top + ROW_OFF["R"])
    wire(p, f"{ma}_gnd", [(xc, top + ROW_OFF["R"]), (xc, yg), (MX, yg)])
    chu(p, f"{ma}_gnd_pin", MX + 4, yg - 15, 30, 12, "GND", size=9.5, color=INK2, bold=True)
    chu(p, f"{ma}_r_t", MX + 200, top + 64, 46, 60, "trở có<br>sẵn trên<br>module", size=9, color=INK2)
    # dải cáp dẹt
    hop(p, f"{ma}_band", BAND_X, top + 40, BAND_W, MH - 48, fill=CAP_NEN, stroke=CAP, sw=1.4, r=4)
    chu(p, f"{ma}_band_t", BAND_X - 18, top + 6, BAND_W + 40, 26, f"<b>W·{viet}</b><br>4 lõi", size=9.5, color=CAP,
        align="center")


def ve_day(p: Page) -> None:
    for pha, keys in PHA.items():
        for c, key in zip(MAU, keys):
            y_pin = y_gpio(CHAN[key])
            ys = [MOD_TOP[a] + ROW_OFF[c] for a in MOD_PHA[pha]]
            lo, hi = min(y_pin, *ys), max(y_pin, *ys)
            x = XBUS[pha][c]
            wire(p, f"bus_{pha}{c}", [(x, lo), (x, hi)], TIN_HIEU[c], width=1.8)
            wire(p, f"h_{pha}{c}", [(X_NET, y_pin), (x, y_pin)], TIN_HIEU[c], width=1.8)
            chu(p, f"net_{pha}{c}", X_NET + 4, y_pin - 15, 34, 12, net_ngan(key), size=9.5, color=TIN_HIEU[c],
                bold=True)
            for y in (y_pin, *ys):
                if lo < y < hi:
                    dot(p, f"dot_{pha}{c}_{y}", x, y, TIN_HIEU[c])
    y_g = [MOD_TOP[a] + ROW_OFF["GND"] for a in "NSEW"]
    wire(p, "gnd_bus", [(X_NET, row_y(0)), (X_GND, row_y(0)), (X_GND, max(y_g))], DAY, width=1.8)
    for a, y in zip("NSEW", y_g):
        wire(p, f"gnd_{a}", [(X_GND, y), (MX, y)], DAY, width=1.8)
        if y != max(y_g):
            dot(p, f"gnd_dot{a}", X_GND, y)
    for pha in PHA:
        for c in MAU:
            for a in MOD_PHA[pha]:
                y = MOD_TOP[a] + ROW_OFF[c]
                duong(p, f"h_{a}{c}", [(XBUS[pha][c], y), (MX, y)], TIN_HIEU[c], width=1.8, jump=True)


def nut_nc_doc(p: Page, cid: str, x: float, y1: float, y2: float) -> None:
    """Tiếp điểm thường đóng (NC) của nút ấn, đặt dọc; lưỡi tiếp điểm chạm vấu cố định ở cực dưới."""
    for i, y in enumerate((y1, y2)):
        dot(p, f"{cid}_c{i}", x, y, DAY, r=3.2, fill="#FFFFFF", sw=1.4)
    wire(p, f"{cid}_tab", [(x, y2), (x + 14, y2)], width=1.8)
    wire(p, f"{cid}_luoi", [(x, y1), (x + 16, y2 + 4)], width=2)
    ym = (y1 + y2) / 2 + 2
    wire(p, f"{cid}_can", [(x + 8, ym), (x + 34, ym)], width=1.4, dashed=True)
    wire(p, f"{cid}_nap", [(x + 34, ym - 9), (x + 34, ym + 9)], width=2.2)
    wire(p, f"{cid}_nap2", [(x + 34, ym - 9), (x + 40, ym - 9)], width=2.2)
    wire(p, f"{cid}_nap3", [(x + 34, ym + 9), (x + 40, ym + 9)], width=2.2)


def ve_nut_khan(p: Page) -> None:
    y4 = y_gpio(K.SAFE_STOP_GPIO)
    wire(p, "s1_a", [(X_NET, y4), (NUT_X, y4), (NUT_X, NUT_Y1)], AN_TOAN, width=1.8)
    chu(p, "net_s1", NUT_X + 6, 806, 70, 12, "SAFE_STOP", size=9.5, color=AN_TOAN, bold=True)
    nut_nc_doc(p, "s1", NUT_X, NUT_Y1, NUT_Y2)
    wire(p, "s1_b", [(NUT_X, NUT_Y2), (NUT_X, NUT_Y2 + 10)])
    gnd(p, "s1_g", NUT_X, NUT_Y2 + 10, chan=6)
    chu(p, "s1_ten", NUT_X + 48, NUT_Y1 - 12, 76, 66,
        "<b>S1</b> LA38-11ZS<br>tiếp điểm <b>NC</b><br>(1–2), tự giữ,<br>xoay để nhả", size=9.5)
    chu(p, "s1_pu", NUT_X + 6, PCB_Y1 - 50, 92, 40, "kéo lên nội<br>INPUT_PULLUP", size=9.5, color=AN_TOAN)
    chu(p, "s1_ra", NUT_X + 6, PCB_Y1 + 2, 90, 14, "2 lõi, ~0,2 m", size=9, color=INK2)


def ve_nguon(p: Page) -> None:
    y5, yg = row_y(DEVKITC_TRAI.index("5V")), row_y(DEVKITC_TRAI.index("GND"))
    hop(p, "wago", 60, yg - 24, 120, y5 - yg + 48,
        '<b style="font-size:11.5px">Cút WAGO<br>221-415</b><br>nguồn A (J4 J5)<br>hoặc B (J1–J3)<br>'
        '<span style="color:#5B6470">xem A.3</span>', fill=NGUON_NEN, stroke=NGUON, sw=1.5, r=6, size=10)
    for cid, y, color, ten in (("v5", y5, NGUON, "+5V"), ("vg", yg, DAY, "GND")):
        wire(p, f"{cid}_a", [(180, y), (PCB_X0 - 6, y)], color, width=2.2)
        hop(p, f"{cid}_o", PCB_X0 - 6, y - 6, 12, 12, fill="#FFFFFF", stroke=color, sw=1.6)
        wire(p, f"{cid}_b", [(PCB_X0 + 6, y), (UX - STUB, y)], color, width=2.2)
        chu(p, f"{cid}_t", 300, y - 17, 50, 14, ten, size=10.5, color=color, bold=True)
    chu(p, "v_ma", 196, (y5 + yg) / 2 - 18, 110, 36, '<b>V1–V5</b><br>2 + 2 lõi 24 AWG', size=9.5, color=NGUON)
    chu(p, "v_khong", 196, y5 + 10, 230, 30, "vào thẳng chân 5V: không diode,<br>cầu chì hay tụ (mạch thật)",
        size=9, color=INK2)
    gnd(p, "vg_g", 400, yg)


def ve_bang(p: Page) -> None:
    nhan(p, "bth_h", 50, 46, 372, "1", "BẢNG TÍN HIỆU", "khớp firmware")
    rows = [["NET", "GPIO", "CHÂN U1", "Ô PCB (A.4)", "TỚI"]]
    mau = {}
    for i, key in enumerate(PHA["NS"] + PHA["EW"], start=1):
        g, pha = CHAN[key], key[:2]
        hang = K.HANG_RA[pha][1 + MAU.index(key[3])]
        rows.append([net_ngan(key), str(g), f"J3·{K.chan_phai(g)}", f"c16 c17 · h{hang}",
                     f"{'H1 + H2' if pha == 'NS' else 'H3 + H4'} · {key[3]}"])
        mau[(i, 0)] = TIN_HIEU[key[3]]
    g4 = K.SAFE_STOP_GPIO
    rows += [["SAFE_STOP", str(g4), f"J3·{K.chan_phai(g4)}", "c17 · h18", "S1 (NC) → GND"],
             ["IO2", "2", f"J3·{K.chan_phai(2)}", "—", "không nối"],
             ["GND", "—", "J3·1, 7 · J2·14", "h6 h12 · c18 · c1 h19", "H1–H4, S1, V"],
             ["5V", "—", "J2·19", "c1 · h24", "V từ cút WAGO"]]
    mau[(7, 0)] = AN_TOAN
    mau[(10, 0)] = NGUON
    bang(p, "bth", 50, 90, [70, 36, 86, 96, 82], rows, row_h=21, size=9.5, mau=mau,
         dam={(r, 0) for r in range(1, 11)})


GHI_CHU = [
    "Module có sẵn trở hạn dòng, mức HIGH là sáng: không thêm trở hay ULN2803.",
    "LED cạnh nút EN có thể chỉ là LED nguồn, không phải IO2 (chưa kiểm). Không nối TX, RX, IO0, IO2.",
    "Chỉ một nguồn mỗi lúc: rút dây V trước khi cắm micro-USB để nạp.",
]


def tinh_dong(p: Page) -> None:
    g = K.GIA_DINH
    r_min = K.r_module_toi_thieu()
    nhan(p, "dong_h", 1030, 822, 540, "4", "TÍNH DÒNG LED", "ước tính, chưa đo")
    hop(p, "dong", 1030, 864, 540, 120,
        f'<div>I<sub>LED</sub> = (V<sub>OH</sub> − V<sub>f</sub>) / R<sub>module</sub>; '
        f'V<sub>OH</sub> ≈ {K.vn(g["v_oh"], 1)} V, V<sub>f</sub> đỏ/vàng ≈ {K.vn(g["vf_do"], 1)} V '
        f'(xanh thường cao hơn nên dòng nhỏ hơn).</div>'
        f'<div>Mỗi chân nuôi 2 module song song: I<sub>chân</sub> = 2 × I<sub>LED</sub>. '
        f'Giữ ≤ {g["dong_chan_max_mA"]:.0f} mA/chân (mức drive mặc định) ⇒ cần '
        f'<b>R<sub>module</sub> ≥ {r_min:.0f} Ω</b>. Ví dụ 220 Ω ⇒ {K.vn(K.dong_chan_mA(220), 0)} mA/chân.</div>'
        f'<div>Mỗi lúc chỉ 2 chân sáng/nút (1 màu mỗi trục) ⇒ ≤ 4 LED, &lt; 25 mA từ ổn áp 3,3 V.</div>'
        f'<div style="color:{AN_TOAN}"><b>Chưa đọc mã trở trên module.</b> Đo dòng 1 chân bằng đồng hồ trước chung kết.'
        f'</div>',
        fill="#FFFFFF", stroke=INK2, sw=1.2, r=4, size=10, align="left", valign="top", pad=10)


def page() -> Page:
    p = Page("A.2 Nguyên lý nút chấp hành", W, H)
    khung_to(p)
    hop(p, "vung_pcb", PCB_X0, PCB_Y0, PCB_X1 - PCB_X0, PCB_Y1 - PCB_Y0, fill="none", stroke=NUT, sw=1.4, r=8,
        dashed=True)
    nhan(p, "ng_h", PCB_X0, 46, 1130, "2", "SƠ ĐỒ NGUYÊN LÝ",
         "khung xanh nét đứt: trên PCB 5 × 7 (A.4) · bên phải: 4 module dán trên bạt (A.1)")
    ve_bang(p)
    nhan(p, "nk_h", 50, 352, 372, "3", "NÚT KHẨN NC", "3 trạng thái")
    bang(p, "nk", 50, 396, [116, 64, 48, 144], [
        ["TRẠNG THÁI", "TIẾP ĐIỂM", "IO4", "ĐÈN"], ["Nhả (thường)", "đóng", "LOW", "chạy theo lệnh"],
        ["Ấn", "hở", "HIGH", "vàng nhấp nháy, từ chối lệnh"], ["Đứt dây, chưa gắn", "hở", "HIGH", "như ấn (fail-safe)"]],
        row_h=24, head_h=22, size=9.5, mau={(1, 2): NUT, (2, 2): AN_TOAN, (3, 2): AN_TOAN},
        dam={(1, 0), (2, 0), (3, 0), (1, 2), (2, 2), (3, 2)})
    ghi_chu(p, "gc", 50, 800, 380, GHI_CHU, size=9.5, gap=2)
    chu(p, "bt_t", 1394, 96, 176, 16, '<span style="letter-spacing:0.06em">BOARD THẬT</span> · ảnh 16/11', size=10,
        bold=True, color=INK2)
    ve_esp32(p, "bt", 1482, 240, 3.4)
    chu(p, "bt_l", 1396, 330, 174, 90, "module ESP-32U + đầu IPEX<br>ổn áp AMS1117-3.3<br>USB CP2102 · nút EN, Boot"
        "<br>~28 × 48 mm (ước)", size=9, color=INK2, align="center")
    ve_u1(p)
    for a in "NSEW":
        ve_module(p, a)
    ve_day(p)
    ve_nguon(p)
    ve_nut_khan(p)
    tinh_dong(p)
    chu_giai(p, "cg", 440, 900, 370, [
        ("line", NGUON, "+5V"), ("line", INK, "GND"),
        ("line", TIN_HIEU["R"], "Tín hiệu đèn"), ("line", MO, "Chân không dùng"),
        ("band", CAP, "Dải cáp dẹt 4 lõi"), ("jump", INK, "Cung vượt: không nối")], cols=2, row_h=20)
    K.khung_ten(p, 2, "Sơ đồ nguyên lý nút chấp hành (J1–J5 giống hệt)",
                "esp32_signal_controller.ino, platformio.ini")
    return p
