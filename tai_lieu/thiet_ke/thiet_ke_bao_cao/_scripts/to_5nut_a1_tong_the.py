"""Tờ A.1 (bộ 5 nút): mặt bằng bạt 1800 × 1200 theo tỉ lệ, chi tiết lắp quanh ngã tư J2, bảng cáp.

Tọa độ thế giới (mm, gốc tâm bạt, y hướng Bắc) lấy từ bo_tri_5nut.py / ve_tam_5nut.py; xem ban_ve_5nut_chung.
"""
from __future__ import annotations

import math

import ban_ve_5nut_chung as K
from ban_ve_5nut_chung import B
from ban_ve_mach_chung import (AN_TOAN, CAP, CSI, CSI_NEN, DIEU_PHOI, DIEU_PHOI_NEN, MANG, MANG_NEN, INK, INK2, INK3, LED_FILL, NGUON, NGUON_NEN, NUT,
                               NUT_NEN, RULE, TIN_HIEU, W, H, bang, chu, chu_giai, duong, ghi_chu, hop, khung_to, nhan, the)
from drawio_lib import Page

S, X0, Y0 = 0.46, 66, 182                 # mặt bằng: px/mm, góc trên trái của bạt
DS, DX0, DY0 = 0.72, 1004, 100             # chi tiết J2
D_XL, D_XR, D_YB, D_YT = -360.0, 190.0, 120.0, 600.0

DUONG_MAU, VIA_MAU = "#C9CED5", "#E4E7EB"
BAT_MAU, DAN_CU, BAI_DO = "#EEF3EA", "#DCE8CF", "#E9ECEF"


class Hq:
    """Phép chiếu thế giới → px cho một khung vẽ."""

    def __init__(self, s: float, x0: float, y0: float, xl: float, yt: float):
        self.s, self.x0, self.y0, self.xl, self.yt = s, x0, y0, xl, yt

    def p(self, x: float, y: float) -> tuple[float, float]:
        return round(self.x0 + (x - self.xl) * self.s, 1), round(self.y0 + (self.yt - y) * self.s, 1)

    def r(self, x0: float, y0: float, x1: float, y1: float) -> tuple[float, float, float, float]:
        (a, b), (c, d) = self.p(x0, y1), self.p(x1, y0)
        return a, b, c - a, d - b


def tron(p: Page, cid: str, cx: float, cy: float, r: float, fill: str, stroke: str, value: str = "",
         size: float = 8) -> None:
    hop(p, cid, cx - r, cy - r, 2 * r, 2 * r, value, fill=fill, stroke=stroke, sw=1.2, size=size, bold=True,
        color="#FFFFFF", pad=0, extra={"shape": "ellipse", "perimeter": "ellipsePerimeter"})


def ve_duong_xa(p: Page, q: Hq, tag: str, clip: tuple[float, float, float, float] | None = None) -> None:
    for k, (half, fill) in enumerate(((B.EDGE, VIA_MAU), (B.ROAD_HALF, DUONG_MAU))):
        for i, (ax, c, a, b) in enumerate(B.ROADS + B.RES_LANES):
            r = (a, c - half, b, c + half) if ax == "x" else (c - half, a, c + half, b)
            if clip:
                r = (max(r[0], clip[0]), max(r[1], clip[1]), min(r[2], clip[2]), min(r[3], clip[3]))
                if r[0] >= r[2] or r[1] >= r[3]:
                    continue
            hop(p, f"{tag}_rd{k}_{i}", *q.r(*r), fill=fill, stroke="none", sw=0)


def ve_module(p: Page, q: Hq, tag: str, node: str, appr: str, s: float) -> None:
    x0, y0, x1, y1 = B.light_rect(node, appr)
    hop(p, f"{tag}_m{node}{appr}", *q.r(x0, y0, x1, y1), fill="#26292E", stroke=NUT, sw=1.2 if s < 0.8 else 1.6)
    x, y, yaw = B.light_pose(node, appr)
    d = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
    for c, k in (("R", 15), ("Y", 0), ("G", -15)):
        cx, cy = q.p(x + d[0] * k, y + d[1] * k)
        tron(p, f"{tag}_m{node}{appr}_{c}", cx, cy, max(2.0, 4.2 * s), LED_FILL[c], "#26292E")


LANE_V, LANE_V3, RA_V = 566.0, 584.0, {"J1": -324.0, "J2": -268.0, "J3": -284.0, "J4": -324.0, "J5": -268.0}


def duong_v_ve(n: str) -> list[tuple[float, float]]:
    """Dây V để vẽ: ra từ mép ô nguồn phía mép bạt, chạy dọc mép bạt, xuống đầu nguồn của PCB.
    V3 chạy làn ngoài cùng nên không cắt dây V2; PA/PB vào ô nguồn ở giữa (x = −300) nên không cắt dây nào."""
    (x0, y0, x1, y1), _ = next(v for v in B.POWER_PADS.values() if n in v[1])
    sd = 1 if y0 > 0 else -1
    lane = sd * (LANE_V3 if n == "J3" else LANE_V)
    px, _ = K.V5.usb_port(n)
    r = K.pcb_rect_world(n)
    return [(RA_V[n], y1 if sd > 0 else y0), (RA_V[n], lane), (px, lane), (px, r[3] if sd > 0 else r[1])]


def mat_bang(p: Page) -> None:
    q = Hq(S, X0, Y0, B.XL, B.YT)
    nhan(p, "mb", 50, 46, 890, "1", "MẶT BẰNG BẠT 1800 × 1200 MM",
         "theo tỉ lệ · mép dưới là mép trước (phía khán giả)")
    for i, (txt, mau, nen) in enumerate([("<b>Laptop</b> · máy chủ điều phối<br>MQTT, graph-control, dashboard",
                                          DIEU_PHOI, DIEU_PHOI_NEN),
                                         ("<b>Router Wi-Fi</b><br>2,4 GHz, mạng LAN riêng của đội", MANG, MANG_NEN),
                                         ("<b>Ổ điện 220 V</b><br>adapter A, B, adapter Pi, router", INK2, "#F5F6F8")]):
        hop(p, f"mb_ng{i}", 66 + i * 300, 92, 240, 44, txt, fill=nen, stroke=mau, sw=1.4, r=6, size=9.5)
    duong(p, "mb_ngw0", [(306, 114), (366, 114)], MANG, width=1.6, dashed=True, start="block", end="block", size=5)
    chu(p, "mb_ngw0_t", 306, 96, 60, 14, "Wi-Fi", size=8.5, color=MANG, align="center")
    duong(p, "mb_ngw1", [(666, 114), (606, 114)], INK2, width=1.4, end="block", size=5)
    chu(p, "mb_ngw1_t", 606, 96, 60, 14, "nguồn", size=8.5, color=INK2, align="center")
    duong(p, "mb_wifi", [(486, 136), (486, 166)], MANG, width=1.6, dashed=True, end="block", size=5)
    chu(p, "mb_wifi_t", 494, 142, 330, 16, "Wi-Fi tới Pi và 5 ESP32 (không có dây tín hiệu, A.5)", size=9.5,
        color=MANG)
    hop(p, "mb_bat", *q.r(B.XL, B.YB, B.XR, B.YT), fill=BAT_MAU, stroke=INK, sw=1.6)
    hop(p, "mb_dancu", *q.r(*B.RES), fill=DAN_CU, stroke="#8FB07A", sw=1, dashed=True)
    hop(p, "mb_baido", *q.r(*B.LOT), "bãi đỗ", fill=BAI_DO, stroke=INK3, sw=1, size=9.5, color=INK2)
    ve_duong_xa(p, q, "mb")
    rx, ry = q.p(B.RES[0] + 20, B.RES[1] + 70)
    chu(p, "mb_dancu_t", rx, ry, 250, 30, "Khu dân cư (chỉ là hình in,<br>không có thiết bị)", size=9.5,
        color="#4F6B3E")
    for n in K.NODES:
        jx, jy = q.p(*B.JUNCTIONS[n])
        hop(p, f"mb_ten{n}", jx - 22, jy - 12, 44, 24, n, fill="#FFFFFF", stroke=INK, sw=1.4, r=12, size=12.5,
            bold=True, pad=0)
        for a in "NSEW":
            duong(p, f"mb_w{n}{a}", [q.p(*v) for v in K.duong_w(n, a)], CAP, width=1.2)
        tru = [B.to_world(n, *uv) for uv in ((K.TRUC_U, K.duong_w_cb(n, "N")[0][1]), (K.TRUC_U, -K.RING))]
        duong(p, f"mb_wv{n}", [q.p(*v) for v in tru], CAP, width=2.4)
        for a in "NSEW":
            ve_module(p, q, "mb", n, a, S)
        x0, y0, x1, y1 = K.pcb_rect_world(n)
        hop(p, f"mb_pcb{n}", *q.r(x0, y0, x1, y1), fill=NUT_NEN, stroke=NUT, sw=1.4)
        bx, by = q.p(*B.button_xy(n))
        tron(p, f"mb_nut{n}", bx, by, 14 * S, AN_TOAN, "#7A1717")
        cx, cy = q.p(*B.to_world(n, K.TRUC_U, -120))
        the(p, f"mb_wt{n}", cx, cy, f"W{n[1]}", CAP, size=8.5)
    # nguồn: ô jack + WAGO, adapter trên bàn ngoài mép bạt, dây V đi dọc mép bạt
    for key, ((x0, y0, x1, y1), nodes) in B.POWER_PADS.items():
        hop(p, f"mb_o{key}", *q.r(x0, y0, x1, y1), key, fill=NGUON_NEN, stroke=NGUON, sw=1.6, size=10, bold=True,
            color=NGUON, pad=0)
        side = 1 if y0 > 0 else -1
        cx = (x0 + x1) / 2
        ax, ay = q.p(cx, side * (B.YT + 50))
        hop(p, f"mb_ad{key}", ax - 46, ay - 12, 92, 24, f"adapter {key} · 5 V", fill="#FFFFFF", stroke=NGUON,
            sw=1.4, r=4, size=9.5, color=NGUON, bold=True, pad=0)
        duong(p, f"mb_p{key}", [(ax, ay + 12 * side), q.p(cx, y1 if side > 0 else y0)], NGUON, width=2.2)
        chu(p, f"mb_p{key}_t", ax + 50, ay - 8, 30, 16, f"P{key}", size=9.5, color=NGUON, bold=True)
        for n in nodes:
            pts = duong_v_ve(n)
            duong(p, f"mb_v{n}", [q.p(*v) for v in pts], NGUON, width=1.6, value=f"<b>V{n[1]}</b>", font=8.5)
    # Pi 5 + adapter riêng
    pr = B.pi_rect_world()
    hop(p, "mb_pi", *q.r(*pr), "Pi 5", fill=CSI_NEN, stroke=CSI, sw=1.4, size=9.5, bold=True, color=CSI, pad=0)
    pcx = (pr[0] + pr[2]) / 2
    ax, ay = q.p(pcx + 120, -(B.YT + 50))
    hop(p, "mb_adpi", ax - 50, ay - 12, 100, 24, "adapter Pi · USB-C", fill="#FFFFFF", stroke=CSI, sw=1.4, r=4,
        size=9.5, color=CSI, bold=True, pad=0)
    duong(p, "mb_p1", [(ax, ay - 12), q.p(pcx + 120, pr[1] - 25), q.p(pcx + 30, pr[1] - 25), q.p(pcx + 30, pr[1])],
          CSI, width=1.6)
    chu(p, "mb_p1_t", ax + 54, ay - 8, 30, 16, "P1", size=9.5, color=CSI, bold=True)
    # la bàn + thước
    nx, ny = q.p(B.XR - 40, B.YT - 50)
    duong(p, "mb_bac", [(nx, ny + 22), (nx, ny - 8)], INK, width=1.6, end="block", size=6)
    chu(p, "mb_bac_t", nx - 10, ny - 26, 20, 14, "B", size=10.5, bold=True, align="center")
    sx, sy = q.p(B.XL + 20, B.YB - 40)
    duong(p, "mb_thuoc", [(sx, sy), (sx + 200 * S, sy)], INK, width=2)
    for k in (0, 100, 200):
        duong(p, f"mb_thuoc{k}", [(sx + k * S, sy - 4), (sx + k * S, sy + 4)], INK, width=1.2)
    chu(p, "mb_thuoc_t", sx + 200 * S + 6, sy - 8, 60, 16, "200 mm", size=9.5, color=INK2)


THE_J2 = {"N": (-30.0, 470.0), "E": (110.0, 428.0), "W": (-108.0, 175.0), "S": (-10.0, 150.0)}


def chi_tiet(p: Page) -> None:
    q = Hq(DS, DX0, DY0, D_XL, D_YT)
    clip = (D_XL, D_YB, D_XR, D_YT)
    nhan(p, "ct", 1000, 46, 550, "2", "CHI TIẾT NGÃ TƯ J2", "các nút khác lắp như vậy")
    hop(p, "ct_nen", *q.r(*clip), fill=BAT_MAU, stroke=INK3, sw=1)
    ve_duong_xa(p, q, "ct", clip)
    _, ey = q.p(0, B.YT)
    duong(p, "ct_mep", [(DX0, ey), (DX0 + (D_XR - D_XL) * DS, ey)], INK, width=2)
    chu(p, "ct_mep_t", DX0 + 150, ey - 16, 160, 14, "mép sau bạt", size=9.5, color=INK2)
    n = "J2"
    for a in "NSEW":
        duong(p, f"ct_w{a}", [q.p(*v) for v in K.duong_w(n, a)], CAP, width=1.6)
    tru = [B.to_world(n, *uv) for uv in ((K.TRUC_U, K.duong_w_cb(n, "N")[0][1]), (K.TRUC_U, -K.RING),
                                         (K.RING, -K.RING))]
    duong(p, "ct_wtru", [q.p(*v) for v in tru], CAP, width=3.2)
    for a in "NSEW":
        ve_module(p, q, "ct", n, a, DS)
        _, ten, viet = K.MODULE[a]
        # thẻ đặt ở chỗ trống cạnh module (tọa độ thế giới, chỉ cho J2): không che module, cáp hay chữ khác
        lx, ly = q.p(*THE_J2[a])
        the(p, f"ct_wt{a}", lx, ly, f"W2·{viet} {K.vn(K.lam_tron_cat(K.dai_w(n, a)) / 1000)} m", CAP, size=8.5)
    x0, y0, x1, y1 = K.pcb_rect_world(n)
    hop(p, "ct_pcb", *q.r(x0, y0, x1, y1), fill=NUT_NEN, stroke=NUT, sw=1.6)
    ecx, ecy = (x0 + x1) / 2, (y0 + y1) / 2
    ex0, ey0, ex1, ey1 = ecx - K.ESP_THAT_W / 2, ecy - K.ESP_THAT_D / 2, ecx + K.ESP_THAT_W / 2, ecy + K.ESP_THAT_D / 2
    hop(p, "ct_esp", *q.r(ex0, ey0, ex1, ey1), "ESP32", fill="#FFFFFF", stroke=INK, sw=1.2, size=8.5, pad=0,
        extra={"horizontal": 0})
    px, py = q.p(x1, (y0 + y1) / 2)
    chu(p, "ct_pcb_t", px + 8, py - 18, 120, 36, "<b>PCB 5 × 7</b><br>+ DevKitC-32U (A.4)", size=9.5)
    bx, by = q.p(*B.button_xy(n))
    tron(p, "ct_nut", bx, by, 14 * DS, AN_TOAN, "#7A1717", "K", size=10)
    chu(p, "ct_nut_t", bx - 16 - 110, by - 8, 110, 16, "nút khẩn (NC)", size=9.5, color=AN_TOAN, bold=True,
        align="right")
    (ox0, oy0, ox1, oy1), _ = B.POWER_PADS["B"]
    hop(p, "ct_oB", *q.r(ox0, oy0, ox1, oy1), "NGUỒN B", fill=NGUON_NEN, stroke=NGUON, sw=1.6, size=9,
        bold=True, color=NGUON, pad=0)
    duong(p, "ct_v2", [q.p(*v) for v in duong_v_ve(n)], NGUON, width=2, value="<b>V2</b>", font=9)
    duong(p, "ct_v3", [q.p(*v) for v in duong_v_ve("J3")[:2]] + [q.p(D_XR, LANE_V3)], NGUON, width=2,
          end="block", size=6)
    v3x, v3y = q.p(D_XR, LANE_V3)
    chu(p, "ct_v3_t", v3x - 74, v3y + 4, 70, 14, "V3 → J3", size=9, color=NGUON, bold=True, align="right")
    v1 = duong_v_ve("J1")
    duong(p, "ct_v1", [q.p(*v1[0]), q.p(*v1[1]), q.p(D_XL, LANE_V)], NGUON, width=2, end="block", size=6)
    v1x, v1y = q.p(D_XL, LANE_V)
    chu(p, "ct_v1_t", v1x + 4, v1y - 18, 60, 14, "J1 ← V1", size=9, color=NGUON, bold=True)
    sx, sy = DX0 + 10, DY0 + (D_YT - D_YB) * DS - 14
    duong(p, "ct_thuoc", [(sx, sy), (sx + 100 * DS, sy)], INK, width=2)
    for k in (0, 50, 100):
        duong(p, f"ct_thuoc{k}", [(sx + k * DS, sy - 4), (sx + k * DS, sy + 4)], INK, width=1.2)
    chu(p, "ct_thuoc_t", sx + 100 * DS + 6, sy - 8, 60, 16, "100 mm", size=9.5, color=INK2)


def bang_cap(p: Page) -> None:
    y = 818
    nhan(p, "bc_h", 50, y - 46, 860, "3", "BẢNG CÁP", "mã khớp decal · dài là ước tính, làm tròn lên 5 cm")
    w = sorted(K.lam_tron_cat(K.dai_w("J1", a)) / 1000 for a in "NSEW")
    ngan = [n for n in K.NODES if n != "J3"]
    nut = K.vn(K.lam_tron_cat(K.dai_nut("J1")) / 1000)
    rows = [["MÃ", "TỪ", "TỚI", "LOẠI DÂY", "DÀI ƯỚC TÍNH", "GHI CHÚ"],
            ["W1–W5", "PCB mỗi nút", "4 module (B N Đ T)", "cáp dẹt 24 AWG, 4 dải 4 lõi",
             " · ".join(K.vn(x) for x in w) + " m", "mỗi nút như nhau"],
            ["V1 V2 V4 V5", "cút WAGO nguồn B / A", "PCB J1 J2 / J4 J5", "2 + 2 lõi 24 AWG (đề xuất)",
             f"{K.vn(K.lam_tron_cat(K.dai_v('J1')) / 1000)} m mỗi dây", "đi sao, 1 nhánh/nút"],
            ["V3", "cút WAGO nguồn B", "PCB J3", "2 + 2 lõi 24 AWG (đề xuất)",
             f"{K.vn(K.lam_tron_cat(K.dai_v('J3')) / 1000)} m", "nhánh dài nhất"],
            ["PB · PA", "adapter B 5 V 3 A · A 5 V 4 A", "jack DC › 2 cút WAGO", "dây adapter + jack DC cái",
             "dây adapter", "ô nguồn sau / trước"],
            ["P1", "adapter USB-C riêng", "Raspberry Pi 5", "USB-C", "dây adapter", "không chung A/B"],
            ["—", "nút khẩn LA38-11ZS", "PCB · IO4, GND", "2 lõi tách từ cáp dẹt", f"{nut} m × 5", "không có mã decal"]]
    del ngan
    mau = {(1, 0): CAP, (2, 0): NGUON, (3, 0): NGUON, (4, 0): NGUON, (5, 0): CSI, (6, 0): AN_TOAN}
    bang(p, "bc", 50, y, [96, 170, 140, 180, 150, 124], rows, row_h=22, head_h=22, size=9.5, mau=mau,
         dam={(i, 0) for i in range(1, 7)})


def den_tin_hieu(p: Page, y0: float) -> None:
    """Khung ⑤: 4 module quanh một ngã tư, pha NS xanh làm ví dụ, bảng trạng thái đèn."""
    nhan(p, "dn", 1000, y0, 550, "5", "ĐÈN TÍN HIỆU", "4 module mỗi nút, 20 module cả sa bàn")
    jx, jy = B.JUNCTIONS["J2"]
    q = Hq(0.5, 1010, y0 + 48, jx - 200, jy + 200)
    hop(p, "dn_nen", *q.r(jx - 200, jy - 200, jx + 200, jy + 200), fill=BAT_MAU, stroke=INK3, sw=1)
    for k, (half, fill) in enumerate(((B.EDGE, VIA_MAU), (B.ROAD_HALF, DUONG_MAU))):
        hop(p, f"dn_rx{k}", *q.r(jx - 200, jy - half, jx + 200, jy + half), fill=fill, stroke="none", sw=0)
        hop(p, f"dn_ry{k}", *q.r(jx - half, jy - 200, jx + half, jy + 200), fill=fill, stroke="none", sw=0)
    sang = {"N": "G", "S": "G", "E": "R", "W": "R"}
    for a in "NSEW":
        x0, y0m, x1, y1 = B.light_rect("J2", a)
        hop(p, f"dn_m{a}", *q.r(x0, y0m, x1, y1), fill="#26292E", stroke=NUT, sw=1.4, r=2)
        x, y, yaw = B.light_pose("J2", a)
        d = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
        for c, kk in (("R", 15), ("Y", 0), ("G", -15)):
            cx, cy = q.p(x + d[0] * kk, y + d[1] * kk)
            tron(p, f"dn_m{a}{c}", cx, cy, 3.6, LED_FILL[c] if sang[a] == c else "#4A4F55", "#111111")
        lx, ly = B.lane_center("J2", a)
        dx, dy = B.APPROACHES[a]
        duong(p, f"dn_xe{a}", [q.p(lx - dx * 195, ly - dy * 195), q.p(lx - dx * 120, ly - dy * 120)], INK2,
              width=1.6, end="block", size=5)
        ma, ten, viet = K.MODULE[a]
        tx, ty = q.p(x - d[1] * 34, y + d[0] * 34)
        chu(p, f"dn_t{a}", tx - 14, ty - 8, 28, 16, viet, size=11, bold=True,
            color=TIN_HIEU["G"] if sang[a] == "G" else TIN_HIEU["R"], align="center")
    chu(p, "dn_cap", 1010, y0 + 252, 200, 30, "Ví dụ pha <b>Bắc–Nam xanh</b>; mũi tên: xe tới", size=9,
        color=INK2, align="center")
    t = K.doc_thoi_gian()
    s = lambda k: K.vn(t[k], 0)  # noqa: E731
    xa, xg, xv, xr = (f'<b style="color:{c}">{n}</b>' for c, n in
                      ((TIN_HIEU["R"], "đỏ"), (TIN_HIEU["G"], "xanh"), (TIN_HIEU["Y"], "vàng"), (TIN_HIEU["R"], "đỏ")))
    rows = [["LÚC", "BẮC + NAM", "ĐÔNG + TÂY"],
            ["Pha NS", xg, xa], ["Đổi pha", f"{xv} {s('DURATION_YELLOW')} s › {xr}", xa],
            ["", f"{xr} hết {s('DURATION_ALL_RED')} s", f"{xr} hết {s('DURATION_ALL_RED')} s"],
            ["Pha EW", xa, xg],
            ["Khởi động, nút khẩn", f"{xv} nhấp nháy", f"{xv} nhấp nháy"],
            ["Mất lệnh &gt; 5 s", f"tự chạy, xanh {s('FALLBACK_GREEN')} s/pha", "như bên trái"]]
    yt = bang(p, "dn_b", 1216, y0 + 48, [118, 120, 98], rows, row_h=24, head_h=22, size=9.5,
              dam={(i, 0) for i in range(1, 7)})
    chu(p, "dn_g", 1216, yt + 6, 336, 64,
        f"Xanh mỗi pha {s('DEFAULT_MIN_GREEN')}–{s('DEFAULT_MAX_GREEN')} s do ESP32 giữ. Module 56 × 21 mm, "
        "LED 8 mm, dán phẳng, đầu đỏ hướng vào ngã tư. B + N chung chân, Đ + T chung chân (A.2).",
        size=9, color=INK2)


def page() -> Page:
    p = Page("A.1 Tổng thể bố trí và đấu nối", W, H)
    khung_to(p)
    mat_bang(p)
    chi_tiet(p)
    chu_giai(p, "cg", 1414, 100, 144, [
        ("box", f"{NUT_NEN},{NUT}", "PCB"), ("box", f"#26292E,{NUT}", "Module đèn"),
        ("box", f"{AN_TOAN},#7A1717", "Nút khẩn"), ("thick", CAP, "Cáp dẹt W"),
        ("line", NGUON, "Dây V, P"), ("box", f"{CSI_NEN},{CSI}", "Pi 5")], cols=1, row_h=22)
    bang_cap(p)
    nhan(p, "dm", 1000, 468, 550, "4", "DANH MỤC TỜ", "")
    rows = [["TỜ", "NỘI DUNG"]] + [[a, b] for a, b in K.SHEETS]
    yd = bang(p, "dm_b", 1000, 512, [56, 494], rows, row_h=19, head_h=19, size=9.5,
              dam={(i, 0) for i in range(1, 6)})
    den_tin_hieu(p, yd + 14)
    ghi_chu(p, "gc", 50, 990, 860, [
        "Ô PCB, ô nguồn, Pi lấy từ bản in; module đèn và nút khẩn chưa có dấu trên bạt: vị trí là <b>đề xuất</b>.",
        f"Cáp dẹt cả 5 nút ≈ {K.vn(K.tong_cap_det_m(), 1)} m loại 12P (đã cộng 30 % độ chùng): lắp và đo thật ở J1 "
        "trước rồi mới cắt cho 4 nút còn lại. Nguồn A và B không nối với nhau (A.3).",
    ], size=9.5, gap=2)
    K.khung_ten(p, 1, K.SHEETS[0][1], "ve_tam_5nut.py, bo_tri_5nut.py, decal 5 nút",
                ty_le="theo thước trên hình")
    return p
