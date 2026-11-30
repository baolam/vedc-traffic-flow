"""Dữ liệu và thành phần dùng chung cho bộ bản vẽ mạch sa bàn 5 nút (Phụ lục A, chung kết VEDC 2026).

Dùng lại ban_ve_mach_chung.py (khung tờ, bảng, ký hiệu) và drawio_lib.py; module này KHÔNG sửa chúng.
Nguồn số liệu (khi lệch thì tin code):
  - Chân GPIO, mức nút khẩn:  vedc-traffic-flow/src/hardware/firmware/esp32_signal_controller.ino
  - Env J1–J5 và cờ -D:       vedc-traffic-flow/src/hardware/platformio.ini
  - Bố trí trên bạt 1800 × 1200: in_sa_ban/_nguon/ve_tam_5nut.py (bản in) qua
    4.4_hinh_minh_hoa/blender/bo_tri_5nut.py (đã có phép kiểm khớp bản in: kiem_bo_tri_5nut.py)
  - Mã dây W/V/PA/PB/P1:      in_sa_ban/_nguon/trang_nhan_5nut.py (decal)
Mọi số điện (dòng, sụt áp) là ƯỚC TÍNH theo giả định ghi trong GIA_DINH, chưa đo trên board thật.
"""
from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import ban_ve_mach_chung as C
from ban_ve_mach_chung import INK, INK2, TB_H, TB_W, TB_X, TB_Y, hop
from drawio_lib import Page

ROOT = Path(__file__).resolve().parents[1]            # thiet_ke_bao_cao
VEDC = ROOT.parent
HW = VEDC / "vedc-traffic-flow" / "src" / "hardware"
FIRMWARE = HW / "firmware" / "esp32_signal_controller.ino"
PLATFORMIO = HW / "platformio.ini"
sys.path[:0] = [str(ROOT / "4.4_hinh_minh_hoa" / "blender"), str(VEDC / "in_sa_ban" / "_nguon")]
import bo_tri_5nut as B  # noqa: E402
import ve_tam_5nut as V5  # noqa: E402
import trang_nhan_5nut as NHAN  # noqa: E402

NGAY = "16/11/2026"
TONG_SO_TO = 5
NODES = B.NODES

# ---------------------------------------------------------------- chân (phải khớp firmware + platformio)
CHAN = {"NS_RED": 23, "NS_YELLOW": 22, "NS_GREEN": 21,
        "EW_RED": 19, "EW_YELLOW": 18, "EW_GREEN": 5, "STATUS_LED": 2}
SAFE_STOP_GPIO = 4
SAFE_STOP_LEVEL = "HIGH"          # NC: ấn = hở mạch = HIGH (kéo lên nội)
PHA = C.PHA
MAU = C.MAU

# ESP32 DevKitC-32U (bản clone đội mua: module ESP-32U + đầu IPEX, CP2102, AMS1117-3.3), nhìn từ mặt linh kiện,
# đầu module/ăng-ten ở trên. Hàng trái = J2 chân 1–19, hàng phải = J3 chân 1–19, đếm từ đầu module xuống.
# ĐÃ đối chiếu ảnh board thật 16/11: thứ tự chân khớp, 2 hàng cách 10 bước (đo trên ảnh 9,96 bước).
ESP_THAT_W, ESP_THAT_D = 27.9, 48.0   # mm, ước từ ảnh 16/11 (bước chân 2,54 làm thước), không phải 54,4 của V4
DEVKITC_TRAI = ["3V3", "EN", "VP", "VN", "IO34", "IO35", "IO32", "IO33", "IO25", "IO26", "IO27",
                "IO14", "IO12", "GND", "IO13", "SD2", "SD3", "CMD", "5V"]
DEVKITC_PHAI = list(C.NODEMCU_PHAI)   # GND IO23 IO22 TX RX IO21 GND IO19 IO18 IO5 IO17 IO16 IO4 IO0 IO2 IO15 SD1 SD0 CLK


def chan_phai(gpio: int) -> int:
    """Số chân (1–19) trên hàng phải J3 của DevKitC."""
    return DEVKITC_PHAI.index(f"IO{gpio}") + 1


# ---------------------------------------------------------------- module đèn
MODULE = {"N": ("H1", "Bắc", "B"), "S": ("H2", "Nam", "N"), "E": ("H3", "Đông", "Đ"), "W": ("H4", "Tây", "T")}
TRUC_CUA = {"N": "NS", "S": "NS", "E": "EW", "W": "EW"}
CHAN_MODULE = ("GND", "R", "Y", "G")     # thứ tự chân in trên module (HUONG_DAN_LAP_RAP.md mục 1)

# ---------------------------------------------------------------- PCB 5 × 7 (ĐỀ XUẤT, chưa hàn)
# Lưới lỗ (cột 1–18 trái → phải, hàng 1–24 trên → dưới) nhìn từ MẶT TRÊN, đầu ăng-ten ESP32 ở hàng 1,
# cổng micro-USB ở mép dưới (hàng 24). Rào cái J2 ở cột 4, J3 ở cột 14 (cách 10 bước = 25,4 mm), hàng 6–24.
PCB_COT, PCB_HANG = 18, 24
RAO_TRAI, RAO_PHAI, RAO_HANG0 = 4, 14, 6


def hang_rao(chan: int) -> int:
    return RAO_HANG0 + chan - 1


# Ô hàn đầu ra: (hướng) -> cột; nhóm Bắc–Nam ở hàng 6–9, Đông–Tây ở hàng 12–15 (GND, R, Y, G từ trên xuống)
O_RA = {"N": 16, "S": 17, "E": 16, "W": 17}
HANG_RA = {"NS": (6, 7, 8, 9), "EW": (12, 13, 14, 15)}
O_NUT_IO4, O_NUT_GND = (17, 18), (18, 18)       # (cột, hàng)
O_5V, O_GND_VAO = (1, 24), (1, 19)

# Đường hàn mặt dưới (dây đồng trần / cầu thiếc), theo tọa độ MẶT TRÊN: (net, [(cột, hàng), ...])
DUONG_HAN = [
    ("GND", [(14, 6), (18, 6)]),
    ("NS_R", [(14, 7), (17, 7)]),
    ("NS_Y", [(14, 8), (17, 8)]),
    ("NS_G", [(14, 11), (15, 11), (15, 9), (17, 9)]),
    ("GND", [(14, 12), (18, 12)]),
    ("EW_R", [(14, 13), (17, 13)]),
    ("EW_Y", [(14, 14), (17, 14)]),
    ("EW_G", [(14, 15), (17, 15)]),
    ("GND", [(18, 6), (18, 18)]),
    ("SAFE_STOP", [(14, 18), (17, 18)]),
    ("5V", [(1, 24), (4, 24)]),
    ("GND", [(1, 19), (4, 19)]),
]


def kiem_pcb() -> list[str]:
    """Đường hàn phải bắt đầu đúng chân rào cái mang net đó; không đi qua chân rào cái khác net."""
    loi = []
    chan_net = {f"IO{g}": k for k, g in CHAN.items()}
    chan_net["IO4"] = "SAFE_STOP"
    net_ten = {"NS_R": "NS_RED", "NS_Y": "NS_YELLOW", "NS_G": "NS_GREEN", "EW_R": "EW_RED", "EW_Y": "EW_YELLOW",
               "EW_G": "EW_GREEN", "SAFE_STOP": "SAFE_STOP"}

    def net_tai(cot: int, hang: int) -> str | None:
        if RAO_HANG0 <= hang < RAO_HANG0 + 19:
            names = DEVKITC_TRAI if cot == RAO_TRAI else DEVKITC_PHAI if cot == RAO_PHAI else None
            if names:
                n = names[hang - RAO_HANG0]
                return "GND" if n == "GND" else "5V" if n == "5V" else chan_net.get(n, n)
        return None

    lo = []
    for net, pts in DUONG_HAN:
        o = set()
        for (c0, r0), (c1, r1) in zip(pts, pts[1:]):
            for c in range(min(c0, c1), max(c0, c1) + 1):
                for r in range(min(r0, r1), max(r0, r1) + 1):
                    o.add((c, r))
        muon = net_ten.get(net, net)
        for c, r in sorted(o):
            co = net_tai(c, r)
            if co is not None and co != muon:
                loi.append(f"đường {net} đi qua lỗ cột {c} hàng {r} của chân {co}")
        lo.append((net, o, any(net_tai(c, r) == muon for c, r in o)))
    # đường không chạm chân rào cái phải nối (chung lỗ) với một đường cùng net đã chạm
    doi = True
    while doi:
        doi = False
        for i, (net, o, ok) in enumerate(lo):
            if not ok and any(n2 == net and ok2 and o & o2 for n2, o2, ok2 in lo):
                lo[i] = (net, o, True)
                doi = True
    loi += [f"đường {net} không nối tới chân rào cái mang net đó" for net, _, ok in lo if not ok]
    # hai đường khác net không được chung lỗ
    for i, (n1, o1, _) in enumerate(lo):
        for n2, o2, _ in lo[i + 1:]:
            if n1 != n2 and o1 & o2:
                loi.append(f"đường {n1} và {n2} chung lỗ {sorted(o1 & o2)}")
    return loi


# ---------------------------------------------------------------- kiểm firmware + platformio
def doc_firmware(path: Path = FIRMWARE) -> tuple[dict[str, int], int | None, str | None]:
    text = path.read_text(encoding="utf-8")
    pins = {m[1]: int(m[2]) for m in re.finditer(r"const\s+int\s+PIN_(\w+)\s*=\s*(\d+)\s*;", text)}
    g = re.search(r"#define\s+SAFE_STOP_GPIO\s+(\d+)", text)
    lv = re.search(r"#define\s+SAFE_STOP_PRESSED_LEVEL\s+(\w+)", text)
    return pins, int(g[1]) if g else None, lv[1] if lv else None


def doc_platformio(path: Path = PLATFORMIO) -> dict[str, dict[str, str]]:
    """{section: {"board": ..., "-D NAME": value}} (đọc tay vì giá trị build_flags nhiều dòng có chú thích ;)."""
    out: dict[str, dict[str, str]] = {}
    sec = None
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.split(";", 1)[0].strip()
        m = re.fullmatch(r"\[(.+)\]", s)
        if m:
            sec = m[1]
            out[sec] = {}
            continue
        if sec is None or not s:
            continue
        b = re.fullmatch(r"board\s*=\s*(\S+)", s)
        if b:
            out[sec]["board"] = b[1]
        for d in re.finditer(r"-D\s*(\w+)(?:=(\S+))?", s):
            out[sec][d[1]] = (d[2] or "").replace('\\"', "").strip('"')
    return out


def kiem_nguon_so_lieu() -> list[str]:
    loi = []
    pins, gpio_mac_dinh, muc_mac_dinh = doc_firmware()
    for ten, so in CHAN.items():
        if pins.get(ten) != so:
            loi.append(f"PIN_{ten}: bản vẽ GPIO {so}, firmware {pins.get(ten)}")
    loi += [f"firmware có PIN_{t} mà bản vẽ chưa có" for t in sorted(pins.keys() - CHAN.keys())]
    if gpio_mac_dinh != SAFE_STOP_GPIO:
        loi.append(f"SAFE_STOP_GPIO mặc định firmware = {gpio_mac_dinh}, bản vẽ {SAFE_STOP_GPIO}")
    pio = doc_platformio()
    env = pio.get("env", {})
    if env.get("board") != "esp32dev":
        loi.append(f"[env] board = {env.get('board')}, bản vẽ giả định esp32dev (DevKitC)")
    muc = env.get("SAFE_STOP_PRESSED_LEVEL", muc_mac_dinh)
    for n in NODES:
        e = pio.get(f"env:{n}")
        if e is None:
            loi.append(f"platformio.ini thiếu [env:{n}]")
            continue
        if e.get("NODE_ID") != n:
            loi.append(f"[env:{n}] NODE_ID = {e.get('NODE_ID')}")
        if "SAFE_STOP_GPIO" in e:
            loi.append(f"[env:{n}] đổi SAFE_STOP_GPIO = {e['SAFE_STOP_GPIO']}: bản vẽ đang ghi IO{SAFE_STOP_GPIO}")
        if e.get("SAFE_STOP_PRESSED_LEVEL", muc) != SAFE_STOP_LEVEL:
            loi.append(f"[env:{n}] mức nút khẩn {e.get('SAFE_STOP_PRESSED_LEVEL', muc)}: bản vẽ ghi NC/HIGH")
    loi += kiem_pcb()
    return loi


# ---------------------------------------------------------------- dây, chiều dài
SLACK = 1.3            # như hinh_hoc.SLACK: dây dán sát mặt bạt cộng 30 % độ chùng
DAU_HAN = 100.0        # mm cộng thêm cho 2 đầu hàn/bấm
RING = 68.0            # vòng cáp W chạy giữa dải vỉa hè (mép đường 60, mép vỉa 76): không đè module (từ 76,5)
TRUC_U = 168.0         # trục cáp W ra khỏi PCB lệch về phía ngã tư, cách nút khẩn (u 174–202) 6 mm
MOC = 145.0            # cáp vòng qua đầu module (đầu xa ngã tư ở 136) rồi quay vào hàng chân
PCB_W, PCB_D = 50.0, 70.0


def pcb_rect_world(node: str) -> tuple[float, float, float, float]:
    x0, y0, x1, y1 = B.eb_rect_world(node)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return cx - PCB_W / 2, cy - PCB_D / 2, cx + PCB_W / 2, cy + PCB_D / 2


def cuc_bo(node: str, x: float, y: float) -> tuple[float, float]:
    """Thế giới → hệ (u, v) của nút: PCB nằm ở góc (u+, v−)."""
    jx, jy = B.JUNCTIONS[node]
    return (x - jx) * B.INWARD_X[node], (y - jy) * B.INWARD_Y[node]


def pcb_dau_ra(node: str) -> tuple[float, float]:
    """Điểm cáp dẹt rời PCB: mép PCB phía ngã tư, ở cột u = TRUC_U (né nút khẩn)."""
    x0, y0, x1, y1 = pcb_rect_world(node)
    _, v0 = cuc_bo(node, 0, y0)
    _, v1 = cuc_bo(node, 0, y1)
    return B.to_world(node, TRUC_U, max(v0, v1))


def module_duoi(node: str, appr: str) -> tuple[float, float]:
    """Đầu chân của module (đầu xa ngã tư, cạnh LED xanh), như dung_canh_5nut.module_tail."""
    x, y, yaw = B.light_pose(node, appr)
    r = math.radians(yaw)
    return x - math.cos(r) * (B.SIGNAL_L / 2 - 3), y - math.sin(r) * (B.SIGNAL_L / 2 - 3)


GOC = [(1, -1), (-1, -1), (-1, 1), (1, 1)]       # góc vòng (dấu u, v); góc 0 cùng ô với PCB


def vong(node: str) -> list[tuple[float, float]]:
    return [B.to_world(node, su * RING, sv * RING) for su, sv in GOC]


def duong_w_cb(node: str, appr: str) -> list[tuple[float, float]]:
    """Cáp 4 lõi PCB → module, hệ (u, v): xuống tới góc vòng cùng ô PCB, đi theo vỉa hè (qua đường ở vùng vạch
    qua đường) tới góc ô của module, chạy dọc cạnh phía đường của module, vòng qua đầu module vào hàng chân."""
    su0, sv0 = GOC[0]
    _, v_ra = cuc_bo(node, *pcb_dau_ra(node))
    tu, tv = cuc_bo(node, *module_duoi(node, appr))
    su, sv = (1 if tu > 0 else -1), (1 if tv > 0 else -1)
    k = GOC.index((su, sv))
    dau = sv * (B.LIGHT_UP + B.SIGNAL_L / 2)
    if k == 0:                   # module cùng ô với PCB: rẽ thẳng từ trục, không vòng về góc
        if abs(tv) > abs(tu):
            return [(TRUC_U, v_ra), (TRUC_U, sv * MOC), (tu, sv * MOC), (tu, dau)]
        return [(TRUC_U, v_ra), (TRUC_U, tv), (su * (B.LIGHT_UP + B.SIGNAL_L / 2), tv)]
    di = {0: [0], 1: [0, 1], 3: [0, 3], 2: [0, 3, 2]}[k]
    pts = [(TRUC_U, v_ra), (TRUC_U, sv0 * RING)] + [(GOC[i][0] * RING, GOC[i][1] * RING) for i in di]
    if abs(tv) > abs(tu):        # module nằm dọc trục v: chạy theo v ở u = ±RING
        pts += [(su * RING, sv * MOC), (tu, sv * MOC), (tu, dau)]
    else:
        pts += [(su * MOC, sv * RING), (su * MOC, tv), (su * (B.LIGHT_UP + B.SIGNAL_L / 2), tv)]
    out = []
    for p in pts:                # bỏ điểm trùng / thẳng hàng
        if out and math.dist(out[-1], p) < 1e-6:
            continue
        if len(out) >= 2 and (out[-2][0] == out[-1][0] == p[0] or out[-2][1] == out[-1][1] == p[1]):
            out[-1] = p
            continue
        out.append(p)
    return out


def duong_w(node: str, appr: str) -> list[tuple[float, float]]:
    return [B.to_world(node, u, v) for u, v in duong_w_cb(node, appr)]


def dai(pts) -> float:
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def dai_w(node: str, appr: str) -> float:
    return dai(duong_w(node, appr)) * SLACK + DAU_HAN


def duong_v(node: str) -> list[tuple[float, float]]:
    """Dây nguồn V: ô nguồn → dọc mép bạt → tới đầu USB/nguồn của PCB (như ve_tam_5nut.power_wire_len)."""
    _, (x0, y0, x1, y1), _ = next(p for p in V5.POWER_PADS if node in p[2])
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    px, py = V5.usb_port(node)
    return [(cx, cy), (px, cy), (px, py)]


def dai_v(node: str) -> float:
    return V5.power_wire_len(node)


def dai_nut(node: str) -> float:
    bx, by = B.button_xy(node)
    sx, sy = pcb_dau_ra(node)
    return (abs(by - sy) + 40.0) * SLACK + DAU_HAN


def lam_tron_cat(mm: float, buoc: float = 50.0) -> float:
    return math.ceil(mm / buoc) * buoc


# ---------------------------------------------------------------- điện (ƯỚC TÍNH)
GIA_DINH = {
    "board_dinh_A": V5.BOARD_PEAK_A,       # 0,5 A đỉnh 1 ESP32 khi phát Wi-Fi (ước, chưa đo)
    "ohm_m_24awg": 0.084,                  # đồng 24 AWG; dây CCA (nhôm mạ đồng) cao hơn ~1,6 lần
    "loi_moi_cuc": 2,                      # đề xuất: 2 lõi 24 AWG song song cho mỗi cực 5V / GND
    "v_adapter": 5.0,
    "v_toi_thieu": 5.0 - V5.MAX_DROP_V,    # 4,75 V
    "v_oh": 3.2, "vf_do": 2.0, "dong_chan_max_mA": 20.0,
}
NGUON = {"A": ("BA-8", 4.0, ("J4", "J5")), "B": ("SPOW503", 3.0, ("J1", "J2", "J3"))}


def nguon_cua(node: str) -> str:
    return next(k for k, (_, _, ns) in NGUON.items() if node in ns)


def sut_ap(node: str, loi: int | None = None) -> float:
    loi = loi or GIA_DINH["loi_moi_cuc"]
    r = 2 * dai_v(node) / 1000 * GIA_DINH["ohm_m_24awg"] / loi
    return r * GIA_DINH["board_dinh_A"]


def r_module_toi_thieu() -> float:
    g = GIA_DINH
    return 2 * (g["v_oh"] - g["vf_do"]) / (g["dong_chan_max_mA"] / 1000)


def dong_chan_mA(r: float) -> float:
    g = GIA_DINH
    return 2 * (g["v_oh"] - g["vf_do"]) / r * 1000


def vn(v: float, nd: int = 2) -> str:
    return f"{v:.{nd}f}".replace(".", ",")


# ---------------------------------------------------------------- khung tên (bản 5 nút)
def khung_ten(p: Page, so_to: int, ten: str, nguon: str, ty_le: str = "không theo tỷ lệ",
              trang_thai: str = "Bản vẽ thể hiện") -> None:
    """Như ban_ve_mach_chung.khung_ten nhưng có ngày, tổng số tờ và ô trạng thái của bộ 5 nút."""
    x, y = TB_X, TB_Y
    o = dict(fill="#FFFFFF", stroke=INK, sw=1, align="left", valign="top", pad=8)
    hop(p, "tb_a", x, y, 180, 56,
        f'<div style="font-size:17px;font-weight:bold;letter-spacing:-0.01em">EdgeFlow AI</div>'
        f'<div style="font-size:10px;color:{INK2};margin-top:2px">Đội 31µF · VEDC 2026</div>',
        **{**o, "valign": "middle"})
    hop(p, "tb_b", x + 180, y, 320, 56, C._o("TÊN BẢN VẼ", ten, vsize=12.5), **o)
    hop(p, "tb_c", x + 500, y, 140, 56,
        f'<div style="font-size:8px;letter-spacing:0.08em;color:#868E96">TỜ</div>'
        f'<div style="margin-top:1px"><span style="font-size:22px;font-weight:bold">A.{so_to}</span>'
        f'<span style="font-size:11px;color:#868E96">&nbsp;&nbsp;{so_to} / {TONG_SO_TO}</span></div>', **o)
    cx = x
    for i, (w, cap, val) in enumerate([(110, "NGÀY", NGAY), (130, "TỶ LỆ", ty_le), (260, "NGUỒN SỐ LIỆU", nguon),
                                        (140, "TRẠNG THÁI", trang_thai)]):
        hop(p, f"tb_r2_{i}", cx, y + 56, w, TB_H - 56, C._o(cap, val, vsize=10, bold=False), **o)
        cx += w
    hop(p, "tb_vien", x, y, TB_W, TB_H, fill="none", stroke=INK, sw=2.2)


@dataclass(frozen=True)
class Cap:
    ma: str
    tu: str
    toi: str
    loai: str
    dai: str
    ghi_chu: str


def bang_cap() -> list[Cap]:
    """Bảng cáp theo mã decal (trang_nhan_5nut.CABLES) + dây nút khẩn (không có mã trên decal)."""
    ma_decal = {c[0] for c in NHAN.CABLES}
    out = []
    for n in NODES:
        ds = [dai_w(n, a) for a in "NSEW"]
        k = n[1]
        out.append(Cap(f"W{k}", f"PCB {n}", f"4 module {n} (B N Đ T)", "cáp dẹt 24 AWG, 4 lõi × 4 nhánh",
                       " · ".join(vn(lam_tron_cat(d) / 1000, 2) for d in ds) + " m",
                       "GND R Y G mỗi nhánh"))
    for n in NODES:
        k = n[1]
        out.append(Cap(f"V{k}", f"cút WAGO nguồn {nguon_cua(n)}", f"PCB {n} · 5V, GND", "2 + 2 lõi 24 AWG (đề xuất)",
                       f"{vn(lam_tron_cat(dai_v(n)) / 1000, 2)} m", "đi sao, mỗi nút 1 nhánh riêng"))
    out += [Cap("PB", "adapter B SPOW503 5 V 3 A", "jack DC → 2 cút WAGO (J1 J2 J3)", "dây adapter + jack DC cái",
                "dây adapter", "ô nguồn sau, giữa J1–J2"),
            Cap("PA", "adapter A BA-8 5 V 4 A", "jack DC → 2 cút WAGO (J4 J5)", "dây adapter + jack DC cái",
                "dây adapter", "ô nguồn trước, giữa J4–J5"),
            Cap("P1", "adapter USB-C riêng", "Raspberry Pi 5", "USB-C", "dây adapter", "không chung nguồn A/B"),
            Cap("—", "nút khẩn LA38-11ZS (NC 1–2)", "PCB · IO4, GND", "2 lõi tách từ cáp dẹt",
                f"{vn(lam_tron_cat(dai_nut('J1')) / 1000, 2)} m × 5", "không có mã trên decal")]
    thieu = {c.ma for c in out if c.ma != "—"} - ma_decal
    if thieu:
        raise SystemExit(f"Mã cáp không có trên decal: {sorted(thieu)}")
    return out


def tong_cap_det_m() -> float:
    """Tổng mét cáp dẹt 12P cần: mỗi 12P tách được 3 dải 4 lõi."""
    dai_4loi = sum(lam_tron_cat(dai_w(n, a)) for n in NODES for a in "NSEW")
    nut = 5 * lam_tron_cat(dai_nut("J1"))   # 2 lõi, ghép chung dải dư
    return (dai_4loi / 3 + nut / 6) / 1000


# ---------------------------------------------------------------- thời gian an toàn + topic (A.5)
TOPICS = VEDC / "vedc-traffic-flow" / "contracts" / "topics.py"


def doc_thoi_gian() -> dict[str, float]:
    """Hằng *_MS trong firmware, đổi ra giây."""
    text = FIRMWARE.read_text(encoding="utf-8")
    return {m[1]: int(m[2]) / 1000 for m in re.finditer(r"const\s+unsigned\s+long\s+(\w+)_MS\s*=\s*(\d+)", text)}


def doc_topic() -> dict[str, str]:
    """*_PUB_PATTERN trong contracts/topics.py, đã thay PREFIX_V1."""
    text = TOPICS.read_text(encoding="utf-8")
    prefix = re.search(r'PREFIX_V1\s*=\s*"([^"]+)"', text)[1]
    return {m[1]: m[2].replace("{PREFIX_V1}", prefix).replace("{{", "{").replace("}}", "}")
            for m in re.finditer(r'(\w+)_PUB_PATTERN\s*=\s*f"([^"]+)"', text)}


SHEETS = [("A.1", "Tổng thể bố trí và đấu nối sa bàn 5 nút"), ("A.2", "Nguyên lý nút chấp hành (J1–J5 giống hệt)"),
          ("A.3", "Phân phối nguồn 5 V và công suất"), ("A.4", "PCB 5 × 7, mặt cắt lắp ráp, cáp dẹt"),
          ("A.5", "Khối AI biên, mạng và giao tiếp MQTT")]


if __name__ == "__main__":
    print(doc_thoi_gian())
    print(doc_topic())
    for n in NODES:
        print(n, {a: round(dai_w(n, a)) for a in "NSEW"}, "V", round(dai_v(n)), "sut", vn(sut_ap(n), 3),
              "nut", round(dai_nut(n)))
    print("cáp dẹt 12P cần ≈", vn(tong_cap_det_m(), 2), "m; R module tối thiểu", round(r_module_toi_thieu()), "Ω")
    print("kiểm:", kiem_nguon_so_lieu() or "ĐẠT")
