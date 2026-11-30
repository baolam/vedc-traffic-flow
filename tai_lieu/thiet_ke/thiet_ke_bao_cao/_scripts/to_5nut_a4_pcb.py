"""Tờ A.4 (bộ 5 nút): PCB đục lỗ 5 × 7 cm cho một nút (ĐỀ XUẤT, đội chưa hàn), mặt cắt lắp trên bạt, cáp dẹt.

① mặt trên (ESP32 vẽ theo ảnh board thật 16/11) ② mặt dưới, đường hàn ③ bảng ô hàn ④ mặt cắt theo tỉ lệ
⑤ cáp dẹt 12P (lõi 1 sọc đỏ) tách 3 dải 4 lõi, hàn vào module ⑥ thứ tự lắp, kiểm, ghi chú.
Lưới lỗ, đường hàn: ban_ve_5nut_chung (có kiem_pcb).
"""
from __future__ import annotations

import ban_ve_5nut_chung as K
from ban_ve_5nut_chung import DEVKITC_PHAI, DEVKITC_TRAI, DUONG_HAN, PCB_COT, PCB_HANG
from ban_ve_mach_chung import (AN_TOAN, CAP, CAP_NEN, INK, INK2, INK3, LED_FILL, NGUON, NUT, TIN_HIEU, W, H, bang,
                               chu, chu_giai, duong, ghi_chu, hop, khung_to, kt_doc, kt_ngang, nhan)
from drawio_lib import Page

KPX = 6.0
BUOC = 2.54
LE_X = (K.PCB_W - (PCB_COT - 1) * BUOC) / 2
LE_Y = (K.PCB_D - (PCB_HANG - 1) * BUOC) / 2
TOP_X, DUOI_X, VIEW_Y = 140, 600, 112
MAU_NET = {"GND": INK, "NS_R": TIN_HIEU["R"], "EW_R": TIN_HIEU["R"], "NS_Y": TIN_HIEU["Y"], "EW_Y": TIN_HIEU["Y"],
           "NS_G": TIN_HIEU["G"], "EW_G": TIN_HIEU["G"], "SAFE_STOP": AN_TOAN, "5V": NGUON}
NET_O = ("GND", "R", "Y", "G")
DO_SOC = "#E03131"


def tron(extra: dict | None = None) -> dict:
    return {"shape": "ellipse", "perimeter": "ellipsePerimeter", **(extra or {})}


def lo(x0: float, cot: float, hang: float, guong: bool) -> tuple[float, float]:
    mm_x = LE_X + (cot - 1) * BUOC
    if guong:
        mm_x = K.PCB_W - mm_x
    return round(x0 + mm_x * KPX, 1), round(VIEW_Y + (LE_Y + (hang - 1) * BUOC) * KPX, 1)


def o_dau_ra() -> dict[tuple[int, int], str]:
    out = {}
    for a, cot in K.O_RA.items():
        pha = K.TRUC_CUA[a]
        for hang, c in zip(K.HANG_RA[pha], NET_O):
            out[(cot, hang)] = "GND" if c == "GND" else f"{pha}_{c}"
    out[K.O_NUT_IO4] = "SAFE_STOP"
    out[K.O_NUT_GND] = "GND"
    out[K.O_5V] = "5V"
    out[K.O_GND_VAO] = "GND"
    return out


def ve_esp32(p: Page, cid: str, cx: float, cy: float, k: float) -> None:
    """Board ESP32 DevKitC-32U (clone) nhìn từ trên, đầu ăng-ten ở trên, theo ảnh 16/11. k = px/mm."""
    bw, bd = K.ESP_THAT_W * k, K.ESP_THAT_D * k
    x0, y0 = cx - bw / 2, cy - bd / 2
    hop(p, cid, x0, y0, bw, bd, fill="#1B1E22", stroke="#000000", sw=1.2, r=2)
    hop(p, f"{cid}_mod", cx - 9 * k, y0 + 0.6 * k, 18 * k, 19 * k, "ESP-32U", fill="#C8CDD3", stroke="#8A9199",
        sw=1, r=2, size=max(7, 2.4 * k), color="#5B6470", pad=0)
    hop(p, f"{cid}_ipex", cx + 4.5 * k, y0 + 1.6 * k, 3 * k, 3 * k, "", fill="#D9B26A", stroke="#8A6A2A", sw=1,
        extra=tron())
    hop(p, f"{cid}_ldo", cx - 7 * k, y0 + 23 * k, 6 * k, 4 * k, "", fill="#2B2F35", stroke="#6B7178", sw=0.8)
    hop(p, f"{cid}_usbic", cx - 2.5 * k, y0 + 30 * k, 5 * k, 5 * k, "", fill="#2B2F35", stroke="#6B7178", sw=0.8)
    for i, xx in enumerate((x0 + 3.2 * k, x0 + bw - 7.2 * k)):
        hop(p, f"{cid}_btn{i}", xx, y0 + bd - 8 * k, 4 * k, 5 * k, "", fill="#9AA1A9", stroke="#4A5058", sw=0.8,
            r=1)
    hop(p, f"{cid}_usb", cx - 4 * k, y0 + bd - 3 * k, 8 * k, 4.8 * k, "", fill="#C9CED5", stroke="#5B6470", sw=1)
    for i in range(19):
        yy = y0 + (bd - 18 * BUOC * k) / 2 + i * BUOC * k
        for j, xx in enumerate((x0 + 1.3 * k, x0 + bw - 1.3 * k)):
            hop(p, f"{cid}_p{i}_{j}", xx - 0.8 * k, yy - 0.8 * k, 1.6 * k, 1.6 * k, "", fill="#D4AF37",
                stroke="none", sw=0, extra=tron())


def ve_khung(p: Page, tag: str, x0: float, guong: bool) -> None:
    hop(p, f"{tag}_pcb", x0, VIEW_Y, K.PCB_W * KPX, K.PCB_D * KPX, fill="#DCEBD7" if not guong else "#CFE3C9",
        stroke=NUT, sw=1.8, r=4)
    for c in range(1, PCB_COT + 1):
        x, _ = lo(x0, c, 1, guong)
        chu(p, f"{tag}_ct{c}", x - 8, VIEW_Y - 16, 16, 12, str(c), size=8, color=INK2, align="center",
            bold=c in (1, 4, 14, 16, 17, 18))
    for r in range(1, PCB_HANG + 1):
        _, y = lo(x0, 1, r, False)
        xr = x0 - 20 if not guong else x0 + K.PCB_W * KPX + 4
        chu(p, f"{tag}_hg{r}", xr, y - 6, 16, 12, str(r), size=8, color=INK2, align="center",
            bold=r in (6, 9, 12, 15, 18, 19, 24))
    for c in range(1, PCB_COT + 1):
        for r in range(1, PCB_HANG + 1):
            x, y = lo(x0, c, r, guong)
            hop(p, f"{tag}_l{c}_{r}", x - 3, y - 3, 6, 6, fill="#F3E3B8", stroke="#B4914E", sw=0.7, extra=tron())


def mat_tren(p: Page) -> None:
    x0 = TOP_X
    nhan(p, "mt", 50, 46, 420, "1", "MẶT TRÊN", "ESP32 cắm trên 2 rào cái")
    ve_khung(p, "mt", x0, False)
    xm, _ = lo(x0, (K.RAO_TRAI + K.RAO_PHAI) / 2, 1, False)
    _, ym = lo(x0, 1, K.RAO_HANG0 + 9, False)
    ve_esp32(p, "mt_esp", xm, ym, KPX)
    for (c, r), net in o_dau_ra().items():
        x, y = lo(x0, c, r, False)
        hop(p, f"mt_o{c}_{r}", x - 5, y - 5, 10, 10, fill=MAU_NET[net], stroke="#FFFFFF", sw=1)
    for a, cot in K.O_RA.items():
        x, y = lo(x0, cot, K.HANG_RA[K.TRUC_CUA[a]][0] - 1, False)
        chu(p, f"mt_ten{a}", x - 8, y - 7, 16, 14, K.MODULE[a][2], size=10, bold=True, color=CAP, align="center")
    xr = x0 + K.PCB_W * KPX + 8
    for cid, r0, r1, txt in (("ns", 6, 9, "<b>W·B</b> cột 16<br><b>W·N</b> cột 17"),
                             ("ew", 12, 15, "<b>W·Đ</b> cột 16<br><b>W·T</b> cột 17"),
                             ("s1", 18, 18, "<b>S1</b> nút khẩn<br>IO4 c17 · GND c18")):
        _, ya = lo(x0, 1, r0, False)
        _, yb = lo(x0, 1, r1, False)
        duong(p, f"mt_cc{cid}", [(xr, ya - 5), (xr + 5, ya - 5), (xr + 5, yb + 5), (xr, yb + 5)], CAP, width=1.2)
        chu(p, f"mt_cc{cid}_t", xr + 10, (ya + yb) / 2 - 16, 110, 32, txt, size=9.5, color=CAP)
    for cid, (c, r), txt, color in (("5v", K.O_5V, "+5V ← V", NGUON), ("gnd", K.O_GND_VAO, "GND ← V", INK)):
        x, y = lo(x0, c, r, False)
        chu(p, f"mt_v{cid}", 40, y - 8, 76, 16, txt, size=10, color=color, bold=True, align="right")
        duong(p, f"mt_v{cid}_d", [(x0, y), (x - 6, y)], color, width=1.6)
    chu(p, "mt_esp_t", xm - 90, VIEW_Y + K.PCB_D * KPX + 6, 180, 14, "đầu ăng-ten IPEX hướng vào ngã tư", size=9,
        color=INK2, align="center")


def mat_duoi(p: Page) -> None:
    x0 = DUOI_X
    nhan(p, "md", 500, 46, 420, "2", "MẶT DƯỚI", "lật quanh trục dọc · cột 1 bên phải")
    ve_khung(p, "md", x0, True)
    for cot in (K.RAO_TRAI, K.RAO_PHAI):
        for i in range(19):
            x, y = lo(x0, cot, K.RAO_HANG0 + i, True)
            hop(p, f"md_rao{cot}_{i}", x - 4, y - 4, 8, 8, fill="#8A8F96", stroke="#2B2F35", sw=1, extra=tron())
    for i, (net, pts) in enumerate(DUONG_HAN):
        duong(p, f"md_dh{i}", [lo(x0, c, r, True) for c, r in pts], MAU_NET[net], width=4.5, opacity=85)
    for (c, r), net in o_dau_ra().items():
        x, y = lo(x0, c, r, True)
        hop(p, f"md_o{c}_{r}", x - 4.5, y - 4.5, 9, 9, fill=MAU_NET[net], stroke="#FFFFFF", sw=1, extra=tron())
    can = {"J3": ("GND", "IO23", "IO22", "TX", "RX", "IO21", "IO19", "IO18", "IO5", "IO4"), "J2": ("5V", "GND")}
    for name, cot, side in (("J3", K.RAO_PHAI, 1), ("J2", K.RAO_TRAI, -1)):
        names = DEVKITC_PHAI if name == "J3" else DEVKITC_TRAI
        for i, n in enumerate(names):
            if n in can[name]:
                x, y = lo(x0, cot, K.RAO_HANG0 + i, True)
                color = AN_TOAN if n in ("TX", "RX") else INK2
                chu(p, f"md_ten{name}{i}", x + (11 if n in ("TX", "RX") else 7) if side > 0 else x - 41, y - 6, 34, 12, n, size=7.5, color=color,
                    bold=n in ("TX", "RX"), align="left" if side > 0 else "right")
    x, y = lo(x0, K.RAO_PHAI, 9, True)
    hop(p, "md_tx", x - 8, y - 8, 16, 16 + BUOC * KPX, fill="none", stroke=AN_TOAN, sw=1.8, r=8)
    chu(p, "md_tx_t", x0, VIEW_Y + K.PCB_D * KPX + 6, 320, 14,
        "<b>NS_G vòng cột 15</b> (hàng 11 › 9) để tránh TX, RX", size=9, color=AN_TOAN)


def bang_o(p: Page) -> float:
    nhan(p, "bo", 960, 46, 590, "3", "Ô HÀN DÂY RA", "tọa độ mặt trên (cột · hàng)")
    rows = [["Ô", "NET (TRÊN › DƯỚI)", "CHÂN U1", "DÂY"]]
    mau = {}
    for a in "NSEW":
        pha = K.TRUC_CUA[a]
        h = K.HANG_RA[pha]
        gp = [K.chan_phai(K.CHAN[f"{pha}_{x}"]) for x in ("RED", "YELLOW", "GREEN")]
        gnd = 1 if pha == "NS" else 7
        rows.append([f"c{K.O_RA[a]} · h{h[0]}–{h[-1]}", f"GND · {pha}_R · {pha}_Y · {pha}_G",
                     f"J3·{gnd} · {gp[0]} · {gp[1]} · {gp[2]}", f"<b>W·{K.MODULE[a][2]}</b> dải 4 lõi, lõi đỏ = GND"])
        mau[(len(rows) - 1, 3)] = CAP
    rows += [["c17 · h18", "SAFE_STOP", f"J3·{K.chan_phai(4)}", "S1 · tiếp điểm NC (1)"],
             ["c18 · h18", "GND", "qua cột 18", "S1 · tiếp điểm NC (2)"],
             ["c1 · h24", "+5V", "J2·19", "V · dây +5V"],
             ["c1 · h19", "GND", "J2·14", "V · dây GND"]]
    mau.update({(5, 1): AN_TOAN, (7, 1): NGUON})
    return bang(p, "bo_b", 960, 92, [96, 180, 116, 198], rows, row_h=24, size=9.5, mau=mau,
                dam={(i, 0) for i in range(1, 9)})


def mat_cat(p: Page) -> None:
    nhan(p, "mc", 50, 624, 520, "4", "MẶT CẮT LẮP TRÊN BẠT", "dọc PCB · theo tỉ lệ · độ cao là ước tính")
    k, x0, yb = 6.0, 70, 840
    hop(p, "mc_ban", 56, yb, 446, 12, fill="#CDBFA8", stroke="#A08E70", sw=1)
    hop(p, "mc_bat", 56, yb - 1.0 * k, 446, 1.0 * k, fill="#EEF3EA", stroke="#8FB07A", sw=1)
    y_bk = yb - 2.0 * k
    hop(p, "mc_bk", x0 + 6 * k, y_bk, 58 * k, 1.0 * k, fill="#F2F2F2", stroke=INK3, sw=1)
    y_pcb = y_bk - 1.6 * k
    hop(p, "mc_pcb", x0, y_pcb, K.PCB_D * k, 1.6 * k, fill="#5DA35D", stroke="#2F6B2F", sw=1)
    rao0 = LE_Y + (K.RAO_HANG0 - 1) * BUOC - 1.27
    xr = x0 + (LE_Y + 6 * BUOC) * k
    duong(p, "mc_cap", [(xr - 40, y_pcb - 18.6 * k), (xr, y_pcb - 16 * k), (xr, y_pcb + 1.6 * k + 3)], CAP, width=2.4)
    rao_l = 19 * BUOC
    y_rao = y_pcb - 8.5 * k
    hop(p, "mc_rao", x0 + rao0 * k, y_rao, rao_l * k, 8.5 * k, "rào cái 1 × 19", fill="#2B2F35", stroke="#000",
        sw=1, size=9, color="#FFFFFF", pad=0)
    y_duc = y_rao - 2.5 * k
    hop(p, "mc_duc", x0 + rao0 * k, y_duc, rao_l * k, 2.5 * k, fill="#3D434A", stroke="#000", sw=1)
    esp0 = LE_Y + (K.RAO_HANG0 - 1 + 9) * BUOC - K.ESP_THAT_D / 2
    y_esp = y_duc - 1.6 * k
    hop(p, "mc_esp", x0 + esp0 * k, y_esp, K.ESP_THAT_D * k, 1.6 * k, fill="#1B1E22", stroke="#000", sw=1)
    hop(p, "mc_mod", x0 + (esp0 + 0.6) * k, y_esp - 3.2 * k, 19 * k, 3.2 * k, "ESP-32U", fill="#C8CDD3",
        stroke="#8A9199", sw=1, size=8.5, pad=0)
    hop(p, "mc_usb", x0 + (esp0 + K.ESP_THAT_D - 3) * k, y_esp - 3 * k, 4.8 * k, 3 * k, "", fill="#C9CED5",
        stroke="#5B6470", sw=1)
    hop(p, "mc_moi", xr - 5, y_pcb + 1.6 * k, 10, 5, fill="#B9BEC4", stroke=INK2, sw=1, r=2)
    chu(p, "mc_cap_t", xr - 160, y_esp - 56, 116, 30, "cáp dẹt luồn từ trên,<br>hàn ở mặt dưới", size=9,
        color=CAP, align="right")
    chu(p, "mc_ant", x0 + 160, y_esp - 3.2 * k - 20, 170, 14, "‹ đầu ăng-ten (phía ngã tư)", size=9, color=INK2)
    chu(p, "mc_usb_t", x0 + 300, y_esp - 3 * k - 20, 170, 14, "micro-USB (mép bạt) ›", size=9, color=INK2,
        align="right")
    nhan_y = 1e9                      # xếp nhãn từ dưới lên, cách nhau ≥ 13 px, có đường dóng tới lớp
    for cid, y, txt in (("bk", y_bk + 3, "keo xốp ~1 mm"), ("pcb", y_pcb + 4, "PCB 1,6"),
                        ("rao", y_rao + 4.25 * k, "rào cái 8,5"), ("duc", y_duc + 1.25 * k, "đế đực 2,5"),
                        ("esp", y_esp + 0.8 * k, "ESP32 1,6")):
        nhan_y = min(y + 8, nhan_y - 13)
        xl = x0 + K.PCB_D * k
        mep = {"bk": x0 + 64 * k, "pcb": xl, "rao": x0 + (rao0 + rao_l) * k, "duc": x0 + (rao0 + rao_l) * k,
               "esp": x0 + (esp0 + K.ESP_THAT_D) * k}[cid]
        duong(p, f"mc_d{cid}", [(mep - 4, y), (xl + 10, nhan_y)], INK3, width=0.8)
        chu(p, f"mc_l{cid}", xl + 12, nhan_y - 6, 84, 12, txt, size=8.5, color=INK2)
    kt_doc(p, "mc_h", 62, y_esp - 3.2 * k, yb - 1.0 * k, f"~{K.vn(1 + 1.6 + 8.5 + 2.5 + 1.6 + 3.2, 0)} mm",
           side="right")
    kt_ngang(p, "mc_w", yb + 34, x0, x0 + K.PCB_D * k, "PCB 70 mm")


def cap_det(p: Page) -> None:
    x, y = 590, 624
    nhan(p, "cd", x, y, 500, "5", "CÁP DẸT 12P › 3 DẢI 4 LÕI", "UL2468 24 AWG · lõi 1 sọc đỏ")
    y0, hl = y + 46, 6.0
    for i in range(12):
        yy = y0 + i * hl
        hop(p, f"cd_l{i}", x + 10, yy, 120, hl, fill=DO_SOC if i == 0 else "#C3C8CE", stroke="#8A9199", sw=0.6)
        hop(p, f"cd_d{i}", x + 160, yy + (i // 4) * 10, 110, hl, fill=DO_SOC if i in (0, 4, 8) else "#C3C8CE",
            stroke="#8A9199", sw=0.6)
    for i in range(3):
        chu(p, f"cd_dt{i}", x + 278, y0 + i * (4 * hl + 10), 220, 22,
            f"<b>dải {'ABC'[i]}</b> · lõi {4 * i + 1}–{4 * i + 4}" +
            (" (sọc đỏ sẵn)" if i == 0 else f" · tô đỏ lõi {4 * i + 1}"), size=9)
    duong(p, "cd_tach", [(x + 134, y0 + 36), (x + 156, y0 + 36)], INK2, width=1.2, end="block", size=5)
    yt = y0 + 98
    rows = [["LÕI TRONG DẢI", "Ở PCB", "CHÂN MODULE"], ["1 (đỏ)", "hàng 6 / 12 · GND", "GND"],
            ["2", "hàng 7 / 13 · R", "R"], ["3", "hàng 8 / 14 · Y", "Y"], ["4", "hàng 9 / 15 · G", "G"]]
    yt2 = bang(p, "cd_b", x + 10, yt, [110, 170, 110], rows, row_h=18, head_h=20, size=9,
               mau={(1, 0): DO_SOC, (2, 2): TIN_HIEU["R"], (3, 2): TIN_HIEU["Y"], (4, 2): TIN_HIEU["G"]},
               dam={(1, 0)})
    km, mx, my = 2.9, x + 34, yt2 + 14
    hop(p, "cd_mod", mx, my, 56 * km, 21 * km, fill="#26292E", stroke=NUT, sw=1.4, r=3)
    for j, c in enumerate("GYR"):
        hop(p, f"cd_led{c}", mx + (16 + j * 13) * km, my + 5 * km, 11 * km, 11 * km, "", fill=LED_FILL[c],
            stroke="#000", sw=1, extra=tron())
    for j, n in enumerate(("GND", "R", "Y", "G")):
        yy = my + (3 + j * 4.5) * km
        hop(p, f"cd_pin{j}", mx + 1.5 * km, yy, 4 * km, 2 * km, "", fill="#D4AF37", stroke="none", sw=0)
        duong(p, f"cd_w{j}", [(mx + 1.5 * km, yy + km), (mx - 24, yy + km)], DO_SOC if j == 0 else "#9AA1A9",
              width=2.4)
        chu(p, f"cd_pt{j}", mx + 6 * km, yy - 3, 30, 12, n, size=8, color="#FFFFFF", bold=True)
    chu(p, "cd_mod_t", mx + 56 * km + 8, my - 2, 150, 66,
        "<b>Module đèn</b> dán phẳng bằng keo 2 mặt; đầu đỏ hướng vào ngã tư, hàng chân ở đầu xanh; hàn dải vào 4 chân (đề xuất)",
        size=9, color=INK2)


def ben_phai(p: Page, y: float) -> float:
    y = ghi_chu(p, "lap", 960, y + 14, 590, [
        "Cắm ESP32 vào 2 rào cái 1 × 19 (cắt từ 1 × 20), đặt cả cụm lên PCB, kiểm 2 hàng cách 10 lỗ rồi hàn rào "
        "cái ở cột 4, 14, hàng 6–24.",
        "Rút ESP32. Hàn đường mặt dưới bằng dây đồng trần hoặc cầu thiếc (hình 2).",
        "Luồn 4 dải cáp từ mặt trên vào cột 16, 17, lõi đỏ ở hàng 6 / 12; hàn mặt dưới; dán giữ dải cáp cách mép "
        "PCB ~1 cm.",
        "Hàn dây nút khẩn (hàng 18) và dây V (cột 1, hàng 24 / 19).",
    ], tieu_de="THỨ TỰ LẮP (ĐỀ XUẤT)", size=9.5, gap=3)
    return ghi_chu(p, "kiem", 960, y + 8, 590, [
        "Chưa cắm ESP32: đo thông từng ô với chân rào cái theo bảng ③; 2 ô kề nhau khác net phải hở (nhất là "
        "cột 14–15, hàng 9–10).",
        "Đo 5V–GND không chập rồi mới cấp nguồn; cắm ESP32, chạy firmware kiểm chân bật từng chân.",
    ], tieu_de="KIỂM SAU KHI HÀN", size=9.5, gap=3)


def page() -> Page:
    p = Page("A.4 PCB 5 × 7, mặt cắt, cáp dẹt", W, H)
    khung_to(p)
    mat_tren(p)
    mat_duoi(p)
    y = bang_o(p)
    y_phai = ben_phai(p, y)
    chu_giai(p, "cg", 50, 556, 880, [
        ("box", f"{INK},{INK}", "GND"), ("box", f"{TIN_HIEU['R']},{TIN_HIEU['R']}", "Đỏ"),
        ("box", f"{TIN_HIEU['Y']},{TIN_HIEU['Y']}", "Vàng"), ("box", f"{TIN_HIEU['G']},{TIN_HIEU['G']}", "Xanh"),
        ("box", f"{AN_TOAN},{AN_TOAN}", "SAFE_STOP"), ("box", f"{NGUON},{NGUON}", "+5V"),
        ("thick", INK2, "Đường hàn"), ("box", f"{CAP_NEN},{CAP}", "Cáp dẹt")], cols=8, row_h=20)
    mat_cat(p)
    cap_det(p)
    ghi_chu(p, "gc", 1120, max(y_phai + 8, 640), 430, [
        "<b>Bản đề xuất, đội chưa hàn.</b> Lưới 18 × 24 lỗ là loại 5 × 7 cm thường gặp: đếm lại board thật.",
        "Thứ tự chân và 2 hàng cách 10 lỗ <b>đã đối chiếu ảnh board 16/11</b>; board dài ~48 mm (ước từ ảnh).",
        "Độ cao trong mặt cắt là ước tính (rào cái, đế header, keo xốp): đo lại khi lắp.",
        "Hàng chân module vẽ ở đầu đèn xanh (như mô hình 3D và A.1). Nếu module thật có chân ở đầu đỏ, cáp vào "
        "từ phía ngã tư và mỗi nhánh ngắn hơn ~6 cm.",
    ], size=9.5, gap=3)
    K.khung_ten(p, 4, K.SHEETS[3][1], "ban_ve_5nut_chung.py (kiem_pcb), ảnh board 16/11",
                ty_le="theo hình", trang_thai="Đề xuất, chưa hàn")
    return p
