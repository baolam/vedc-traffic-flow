"""Mô phỏng giao thông cho video demo 5 nút (Python thuần, tất định theo seed). Đơn vị mm, giây.

Dùng lại mô hình bám xe (IDM) và bộ điều khiển đèn của video_mo_phong.py (bản 2 nút), chỉ thay mạng làn:
10 làn đi thẳng, giao thông bên phải.
  - Đường sau  (y = +300): Đông ↔ Tây qua J1, J2, J3.
  - Đường trước (y = -300): từ mép Tây qua J4, J5 rồi VÀO khu dân cư tới bãi đỗ; chiều ngược lại xe RA từ bãi đỗ.
  - Đường dọc x = -600 (J1, J4) và x = 0 (J2, J5): Bắc ↔ Nam, mép bạt tới mép bạt.
  - Đường dọc x = +600 (J3): từ mép Bắc qua J3 VÀO bãi đỗ; chiều ngược lại RA từ bãi đỗ.
Xe vào bãi đỗ biến mất khi đầu xe đi vào trong bãi ~20 mm (không mô phỏng rẽ vào ô đỗ); xe ra xuất hiện ở đó.

Giai đoạn đèn như bản 2 nút: trước T_ON đèn chạy chu kỳ cố định, từ T_ON mỗi nút chọn pha theo số xe trong ROI.
Đây là MÔ PHỎNG MINH HỌA, vòng hở: đèn trong video là đèn ảo, không phải đèn LED thật hay log graph-control.

  python3 video_mo_phong_5nut.py --seconds 150 --fps 10 --seed 1 --out ../video_demo_5nut/kich_ban_train.json

Cảnh tình huống (minh họa chống bỏ đói, NANG_CAP_CONG_BANG.md), cờ --su-co, lặp được:
  --su-co xe_hong:J1:N:20+60     xe chạy tới ROI J1_N thì đứng yên 60 s từ giây 20, xe sau phải dừng sau nó
  --su-co che:J2:E:30+30         vật che camera trên ROI J2_E từ giây 30 trong 30 s. Chỉ ghi vào kịch bản để
                                 dung_video_5nut.py dựng tấm che; xe, nhãn và roi_truth vẫn là xe thật bên dưới
  --su-co mat_mang:J3:-:10+30    ESP32 của J3 mất WiFi từ giây 10 trong 30 s: giữ pha 5 s rồi tự chạy chu kỳ dự phòng
                                 15 s/pha đúng như firmware; hud ghi "offline" cho nút đó; xe dừng theo đèn dự phòng
  --su-co nut_khan:J2:-:10+14    ấn nút khẩn (SAFE_STOP) ở J2 từ giây 10 trong 14 s: nháy vàng cả 2 trục, nhả thì vàng
                                 3 s › đỏ toàn phần 2 s › xanh lại pha cũ, đúng firmware; hud ghi "safe_stop" cho nút
                                 đó; xe coi nháy vàng là đỏ (giả định, xem _SafeStop)
  --t-on 0                       đèn điều khiển theo số xe ngay từ đầu (mặc định như video chính: 40 s)
  --thua-lan SAU_DONG,SAU_TAY:10+70:0.1
                                 nhân tần suất sinh xe của các làn đó với 0.1 (0–5; >1 là làm dày) từ giây 10 trong 70 s (cảnh xe hỏng:
                                 J1 Đông–Tây vắng để Bắc–Nam giữ xanh đủ lâu cho luật STUCK của graph-control)
  --vuot                         xe đứng sau xe hỏng quá VUOT_WAIT giây lấn sang làn ngược chiều để vượt, chỉ khi
                                 pha hướng đó đang xanh và làn ngược chiều trống; trong lúc vượt, xe ngược chiều chưa
                                 qua vạch dừng của nút đó phải nhường. Track của xe vượt có thêm "lat" (mm lệch sang
                                 trái) và "hdg" (hướng từng khung) để dung_video_5nut.py đặt xe và tính nhãn đúng
  --xe-may 1.5                   thêm XE MÁY (Hiển, 16/11): mỗi làn chia 2 làn con, xe hơi dạt về phía tim đường, xe máy
                                 chạy làn con sát lề với tần suất = hệ số × tần suất xe hơi của làn. Xe máy bám xe, dừng
                                 đèn, chống chặn ngã tư như xe hơi nhưng không tương tác ngang với xe hơi. Bộ điều khiển
                                 minh họa đếm hàng đợi theo xe con quy đổi (PCU: xe hơi 1, xe máy MOTO_PCU). Track có
                                 "kind" = "car"/"moto". Làn con xe máy tên "<làn>~M" (dùng được trong --thua-lan).
                                 Không bật cờ thì kịch bản ra giống hệt bản cũ.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bo_tri_5nut as B  # noqa: E402
import video_mo_phong as VM  # noqa: E402

CAR_L, CAR_W = B.CAR_L, B.CAR_W
LOT_IN = 20.0                      # xe vào bãi đi sâu thêm chừng này (mm) rồi biến mất

# ---- xe máy (--xe-may) ------------------------------------------------------------------------------------
# Tỉ lệ bạt: làn 60 mm ~ 3,5 m (17 mm/m). Xe hơi 75 × 31 mm ~ 4,4 × 1,8 m; xe máy 1,9-2,0 × 0,75 m (tay lái) ~ 34 × 13 mm.
MOTO_L, MOTO_W = 34.0, 13.0
MOTO_PCU = 0.3                     # hệ số quy đổi xe máy ra xe con (xấp xỉ TCVN 4054; đô thị VN thường 0,25-0,3)
CAR_C_MOTO = 21.0                  # mm: tâm xe hơi cách tim đường khi có xe máy (thân xe 5,5-36,5 mm)
MOTO_C = 49.5                      # mm: tâm làn con xe máy cách tim đường (thân xe máy 43-56 mm, mép làn ở 60)
XE_MAY = [0.0]                     # hệ số tần suất xe máy; 0 = tắt
VM.DIMS["moto"] = (MOTO_L, MOTO_W)


def is_moto(lane: VM.Lane) -> bool:
    return lane.name.endswith("~M")


def veh_len(lane: VM.Lane) -> float:
    return MOTO_L if is_moto(lane) else CAR_L


def car_centre() -> float:
    """Tâm xe hơi cách tim đường (mm): giữa làn khi không có xe máy."""
    return CAR_C_MOTO if XE_MAY[0] > 0 else B.LANE_W / 2

# (tên, trục chạy, tọa độ cố định của làn, điểm đầu, điểm cuối, xe/phút, pha sóng nhu cầu)
# Trục "x": xe chạy dọc x ở y cố định; "y": dọc y ở x cố định. Làn = tim đường ± LANE_W/2 theo luật bên phải.
_H, _T, _LW = B.HALF, B.TILE, B.LANE_W / 2
LANE_DEFS = [
    ("SAU_DONG", "x", _H - _LW, B.XL, B.XR, 13.0, 0.0),            # đường sau, chạy về Đông
    ("SAU_TAY", "x", _H + _LW, B.XR, B.XL, 9.0, 1.6),
    ("TRUOC_DONG_VAO_BAI", "x", -_H - _LW, B.XL, B.LOT[0] + LOT_IN, 8.0, 2.4),
    ("TRUOC_TAY_RA_BAI", "x", -_H + _LW, B.LOT[0] + LOT_IN, B.XL, 5.0, 4.0),
    ("DOC1_NAM", "y", -_T - _LW, B.YT, B.YB, 6.0, 3.0),            # x = -600: J1, J4
    ("DOC1_BAC", "y", -_T + _LW, B.YB, B.YT, 4.0, 4.4),
    ("DOC2_NAM", "y", -_LW, B.YT, B.YB, 5.0, 0.7),                 # x = 0: J2, J5
    ("DOC2_BAC", "y", _LW, B.YB, B.YT, 8.0, 5.2),
    ("DOC3_NAM_VAO_BAI", "y", _T - _LW, B.YT, B.LOT[3] - LOT_IN, 4.0, 1.1),   # x = 600: J3
    ("DOC3_BAC_RA_BAI", "y", _T + _LW, B.LOT[3] - LOT_IN, B.YT, 3.0, 2.0),
]
GEOM: dict[str, tuple[str, float, float, int]] = {}      # tên → (trục, tọa độ cố định, điểm đầu, chiều ±1)


def _left(axis: str, heading: float) -> float:
    """Thành phần của vector 'bên trái hướng chạy' trên tọa độ cố định của làn (y với trục x, x với trục y)."""
    h = math.radians(heading)
    return math.cos(h) if axis == "x" else -math.sin(h)


def _lane_defs() -> list[tuple]:
    """LANE_DEFS, cộng làn con xe máy khi bật --xe-may (tọa độ cố định đã dịch theo làn con)."""
    if XE_MAY[0] <= 0:
        return list(LANE_DEFS)
    out = []
    for name, axis, fixed, a, b, rate, ph in LANE_DEFS:
        d = 1 if b > a else -1
        heading = (0.0 if d > 0 else 180.0) if axis == "x" else (90.0 if d > 0 else -90.0)
        left = _left(axis, heading)                   # tim đường nằm bên trái làn (giao thông bên phải)
        mid = B.LANE_W / 2
        out.append((name, axis, fixed + left * (mid - CAR_C_MOTO), a, b, rate, ph))
        out.append((name + "~M", axis, fixed - left * (MOTO_C - mid), a, b, rate * XE_MAY[0], ph + 0.5))
    return out


def _lanes() -> list[VM.Lane]:
    out = []
    for name, axis, fixed, a, b, rate, ph in _lane_defs():
        d = 1 if b > a else -1
        GEOM[name] = (axis, fixed, a, d)
        stops = []
        for node, (jx, jy) in B.JUNCTIONS.items():
            jc, jo = (jx, jy) if axis == "x" else (jy, jx)   # tọa độ nút dọc làn, và vuông góc làn
            if abs(jo - fixed) > B.LANE_W + 1.0:            # làn không đi qua nút này
                continue
            stop = jc - d * B.STOP_DIST
            p = (stop - a) * d
            if 0 < p < abs(b - a):
                stops.append((p, node, "EW" if axis == "x" else "NS"))
        heading = (0.0 if d > 0 else 180.0) if axis == "x" else (90.0 if d > 0 else -90.0)
        out.append(VM.Lane(name, tuple(sorted(stops)), abs(b - a), rate, ph, heading))
    return out


def lane_xy(lane: VM.Lane, p: float) -> tuple[float, float]:
    """Tâm xe khi đầu xe ở p (mm dọc làn tính từ điểm đầu làn)."""
    axis, fixed, a, d = GEOM[lane.name]
    c = a + d * (p - veh_len(lane) / 2)
    return (c, fixed) if axis == "x" else (fixed, c)


VM.lane_xy = lane_xy        # build_output/_rect_counts của bản 2 nút tra lane_xy theo tên module

BOX = 2 * B.STOP_DIST       # từ vạch dừng tới vạch dừng phía bên kia ngã tư
SLOW = 0.6 * VM.V0          # mm/s: xe trước chạy chậm hơn mức này thì coi như sắp dừng


class _Red:
    """Đèn giả luôn đỏ, dùng khi chặn xe vào ngã tư."""

    @staticmethod
    def state(axis: str) -> str:
        return "R"


def accel(car: VM.Car, leader: VM.Car | None, sigs: dict) -> float:
    """IDM của bản 2 nút + luật KHÔNG CHẶN NGÃ TƯ: còn trước vạch dừng mà phía sau ngã tư không đủ chỗ cho cả xe
    (xe trước đứng gần lối ra) thì coi như đèn đỏ. Bản 2 nút không cần vì làn dọc chỉ qua 1 nút; ở 5 nút hàng đợi
    tràn ngược từ nút sau làm xe kẹt giữa ngã tư, xe hướng ngang đâm vào (39 cặp đè nhau ở seed 1)."""
    a = _broken_accel(car, leader, sigs)
    if a is not None:
        return a
    if XE_MAY[0] > 0:
        for p_stop, node, ax in car.lane.node_axes:
            if car.p <= p_stop + 1.0 and (node, "EW" if ax == "NS" else "NS") in BOX_BLOCKED:
                blocked = dict(sigs)
                blocked[node] = _Red
                return VM._accel(car, leader, blocked)
    if leader is not None and leader.v < SLOW:
        for p_stop, node, _ in car.lane.node_axes:
            if car.p <= p_stop + 1.0 and leader.p - CAR_L < p_stop + BOX + CAR_L + VM.MIN_GAP:
                blocked = dict(sigs)
                blocked[node] = _Red
                return VM._accel(car, leader, blocked)
    return VM._accel(car, leader, sigs)


BOX_BLOCKED: set[tuple[str, str]] = set()     # (nút, trục) có xe trục đó đứng/chậm trong lòng ngã tư (--xe-may)


def _box_blockers(cars: dict[str, list[VM.Car]]) -> set[tuple[str, str]]:
    """Luật 'không vào ngã tư đang tắc' (chỉ khi có xe máy): xe chậm hơn SLOW có thân chạm lòng ngã tư
    (hình vuông ±ROAD_HALF quanh tâm nút) chặn trục kia của nút đó. Bắt trường hợp hàng đợi từ nút sau tràn ngược làm
    đuôi xe kẹt lại trong ngã tư rồi xe hướng ngang (thường là xe máy) chạy vào."""
    out = set()
    for name, lane_cars in cars.items():
        axis = GEOM[name][0]
        for c in lane_cars:
            if c.v >= SLOW:
                continue
            x, y = lane_xy(c.lane, c.p)
            L, W = (MOTO_L, MOTO_W) if is_moto(c.lane) else (CAR_L, CAR_W)
            hx, hy = (L / 2, W / 2) if axis == "x" else (W / 2, L / 2)
            for node, (jx, jy) in B.JUNCTIONS.items():
                if abs(x - jx) < B.ROAD_HALF + hx and abs(y - jy) < B.ROAD_HALF + hy:
                    out.add((node, "EW" if axis == "x" else "NS"))
    return out


APPR_LANE = {          # (nút, hướng tới) → làn đi vào nút từ hướng đó
    ("J1", "N"): "DOC1_NAM", ("J4", "N"): "DOC1_NAM", ("J1", "S"): "DOC1_BAC", ("J4", "S"): "DOC1_BAC",
    ("J2", "N"): "DOC2_NAM", ("J5", "N"): "DOC2_NAM", ("J2", "S"): "DOC2_BAC", ("J5", "S"): "DOC2_BAC",
    ("J3", "N"): "DOC3_NAM_VAO_BAI", ("J3", "S"): "DOC3_BAC_RA_BAI",
    ("J1", "W"): "SAU_DONG", ("J2", "W"): "SAU_DONG", ("J3", "W"): "SAU_DONG",
    ("J1", "E"): "SAU_TAY", ("J2", "E"): "SAU_TAY", ("J3", "E"): "SAU_TAY",
    ("J4", "W"): "TRUOC_DONG_VAO_BAI", ("J5", "W"): "TRUOC_DONG_VAO_BAI",
    ("J4", "E"): "TRUOC_TAY_RA_BAI", ("J5", "E"): "TRUOC_TAY_RA_BAI",
}
BREAK_BEFORE_STOP = 40.0    # mm: xe hỏng đứng với đầu xe cách vạch dừng chừng này (nằm trong ROI)


THUA_LAN: list[dict] = []   # cửa sổ giảm tần suất sinh xe, từ --thua-lan


def parse_thua_lan(text: str) -> dict:
    """'SAU_DONG,SAU_TAY:10+70:0.1' → {'lanes', 't0', 't1', 'factor'}."""
    names, span, factor = text.split(":")
    t0, dur = (float(v) for v in span.split("+"))
    lanes = names.split(",")
    known = {d[0] for d in LANE_DEFS} | {d[0] + "~M" for d in LANE_DEFS}
    if not set(lanes) <= known or dur <= 0 or not 0.0 <= float(factor) <= 5.0:
        raise ValueError(f"--thua-lan không hợp lệ: {text} (làn có: {sorted(known)})")
    return {"lanes": lanes, "t0": t0, "t1": t0 + dur, "factor": float(factor)}


def _rate_factor(lane: str, t: float) -> float:
    f = 1.0
    for w in THUA_LAN:
        if lane in w["lanes"] and w["t0"] <= t < w["t1"]:
            f *= w["factor"]
    return f


def parse_su_co(text: str) -> dict:
    """'xe_hong:J1:N:20+60' → {'loai', 'node', 'appr', 't0', 't1'}."""
    kind, node, appr, span = text.split(":")
    t0, dur = (float(v) for v in span.split("+"))
    ok_appr = appr == "-" if kind in ("mat_mang", "nut_khan") else (len(appr) == 1 and appr in "NSEW")
    if kind not in ("xe_hong", "che", "mat_mang", "nut_khan") or node not in B.NODES or not ok_appr or dur <= 0:
        raise ValueError(f"sự cố không hợp lệ: {text}")
    return {"loai": kind, "node": node, "appr": appr, "t0": t0, "t1": t0 + dur}


# ---- nút mất kết nối (--su-co mat_mang:J3:-:10+30) -------------------------------------------------------
# Theo esp32_signal_controller.ino: không có lệnh > NETWORK_TIMEOUT_MS (5 s) thì vào chu kỳ dự phòng; trong dự phòng,
# pha xanh nào đã kéo dài >= FALLBACK_GREEN_MS (15 s) thì chuyển ngay qua vàng 3 s → đỏ toàn phần 2 s.
NET_TIMEOUT, FALLBACK_GREEN = 5.0, 15.0


def offline_state(node: str, t: float, su_co: list[dict]) -> str:
    """'' (bình thường), 'mat_lenh' (mất mạng, chưa tới 5 s) hoặc 'du_phong' (đang chạy chu kỳ dự phòng)."""
    for ev in su_co:
        if ev["loai"] == "mat_mang" and ev["node"] == node and ev["t0"] <= t < ev["t1"]:
            return "du_phong" if t >= ev["t0"] + NET_TIMEOUT else "mat_lenh"
    return ""


def fallback_step(sg: VM.Signal, dt: float, state: str, events: list, t: float) -> None:
    """Thay Signal.step khi nút mất lệnh: giữ pha (không có lệnh mới), hoặc tự chạy 15 s mỗi pha."""
    sg.t_in += dt
    ph = sg.phase
    if ph.endswith("_G"):
        if state == "du_phong" and sg.t_in >= FALLBACK_GREEN:
            other = "EW" if ph[:2] == "NS" else "NS"
            sg.pending = "chu kỳ dự phòng 15 s"
            events.append((t, f"{sg.node} (dự phòng): tự chuyển sang {VM.AXIS_VN[other]} sau 15 s xanh"))
            sg._advance()
    elif ph.endswith("_Y") and sg.t_in >= VM.YELLOW:
        sg._advance()
    elif ph.startswith("AR_") and sg.t_in >= VM.ALL_RED:
        sg._advance()


# ---- nút khẩn SAFE_STOP (--su-co nut_khan:J2:-:10+14) ---------------------------------------------------------
# Theo esp32_signal_controller.ino (serviceSafeStop / enterFlash / serviceFlash / exitFlash):
#   ấn  → nháy vàng CẢ 2 trục, nửa chu kỳ FLASH_HALF_PERIOD_MS = 500 ms (Y / tắt), mọi lệnh bị REJECTED;
#   nhả → vàng đứng cả 2 trục 3 s → đỏ toàn phần 2 s → xanh lại pha đã phục vụ cuối cùng (currentPhase).
# Firmware nháy theo đồng hồ tuyệt đối ((now/500) % 2); mô phỏng nháy tính từ lúc ấn để khung đầu là "sáng".
# GIẢ ĐỊNH CHO XE (không có trong firmware): lúc nháy vàng xe coi như ĐỎ, dừng trước vạch, để 2 trục không cùng vào
# ngã tư. Riêng trục đang xanh/vàng lúc ấn được xử lý như vàng thường trong 3 s đầu (xe quá gần vạch đi tiếp cho hết
# ngã tư, xe còn xa thì dừng); sau đó cả 2 trục coi như đỏ tới hết đỏ toàn phần.
FLASH_HALF = 0.5


class _SafeStop:
    """Thay Signal của một nút trong lúc ấn nút khẩn và lúc thoát nháy vàng; Signal gốc đứng yên, xong thì trả lại."""

    def __init__(self, sg: VM.Signal, ev: dict, t: float):
        self.sg, self.ev, self.node, self.t_press = sg, ev, sg.node, t
        ph = sg.phase
        if ph.startswith("AR_"):                     # đang đỏ toàn phần đi tới pha X: pha đã phục vụ là pha kia
            self.served = "NS" if ph[3:] == "EW" else "EW"
            self.clear_axis, self.clear_s = None, 0.0
        else:
            self.served = ph[:2]
            self.clear_axis = ph[:2]
            self.clear_s = VM.YELLOW - (sg.t_in if ph.endswith("_Y") else 0.0)
        self.phase, self.t_in = "FLASH", 0.0
        self.pending = "nút khẩn"
        self.adaptive = sg.adaptive

    def step(self, dt: float, t: float, events: list) -> bool:
        """Tiến một bước; trả về True khi đã xanh lại (Signal gốc nhận quyền điều khiển)."""
        self.t_in += dt
        if self.phase == "FLASH" and t >= self.ev["t1"]:
            self.phase, self.t_in = "FX_Y", 0.0
            events.append((t, f"{self.node}: nhả nút khẩn › vàng 3 s, đỏ toàn phần 2 s rồi xanh lại "
                              f"{VM.AXIS_VN[self.served]}"))
        elif self.phase == "FX_Y" and self.t_in >= VM.YELLOW:
            self.phase, self.t_in = "FX_AR", 0.0
        elif self.phase == "FX_AR" and self.t_in >= VM.ALL_RED:
            self.sg.phase, self.sg.t_in = f"{self.served}_G", 0.0
            self.sg.pending = "thoát nút khẩn"
            events.append((t, f"{self.node}: xanh lại {VM.AXIS_VN[self.served]}, nhận lệnh EdgeFlow trở lại"))
            return True
        return False

    def state(self, axis: str) -> str:
        """Trạng thái XE nhìn thấy (giả định ở trên), không phải trạng thái đèn hiển thị."""
        if self.phase == "FLASH" and axis == self.clear_axis and NOW[0] - self.t_press < self.clear_s:
            return "Y"
        return "R"

    def axis_states(self) -> tuple[str, str]:
        if self.phase == "FLASH":
            on = int((NOW[0] - self.t_press) / FLASH_HALF + 1e-6) % 2 == 0
            return ("Y", "Y") if on else ("-", "-")
        return ("Y", "Y") if self.phase == "FX_Y" else ("R", "R")

    def countdown(self) -> tuple[float, str]:
        if self.phase == "FLASH":
            return NOW[0] - self.t_press, "up"
        return max((VM.YELLOW if self.phase == "FX_Y" else VM.ALL_RED) - self.t_in, 0.0), "down"


SAFE_STOPS: dict[str, _SafeStop] = {}


class _Breakdown:
    """Một xe hỏng: chọn xe đang tới gần ROI lúc t0, cho nó dừng hẳn trong ROI tới t1 rồi chạy tiếp."""

    def __init__(self, ev: dict, lane: VM.Lane):
        self.ev, self.lane = ev, lane
        p_stop = next(p for p, node, _ in lane.node_axes if node == ev["node"])
        self.p_block = p_stop - BREAK_BEFORE_STOP
        self.car: VM.Car | None = None
        self.stopped_at: float | None = None

    def pick(self, cars: list[VM.Car], t: float) -> None:
        if self.car is not None or t < self.ev["t0"] - 4.0:
            return
        behind = [c for c in cars if c.p < self.p_block - 25.0]
        if behind:
            self.car = max(behind, key=lambda c: c.p)
            self.car.broken = True

    def active(self, t: float) -> bool:
        return self.car is not None and t < self.ev["t1"]


BREAKDOWNS: list[_Breakdown] = []
NOW = [0.0]

# ---- vượt xe hỏng (--vuot) ------------------------------------------------------------------------------
VUOT = [False]
VUOT_WAIT = 3.0             # s đứng sau xe hỏng trước khi vượt
LAT_V = 60.0                # mm/s: tốc độ lấn ngang (hết 1 làn trong 1 s)
LAT_CLEAR = CAR_W + 6.0     # lệch ngang đủ để thân xe không còn chồng lên xe hỏng


def lat_target() -> float:
    """Lệch ngang khi chạy ở làn ngược chiều: đối xứng qua tim đường (= LANE_W khi không có xe máy)."""
    return 2 * car_centre()
MERGE_GAP = 2 * VM.MIN_GAP  # đuôi xe vượt cách đầu xe hỏng chừng này mới nhập lại làn
LOOKAHEAD_S = 6.0           # s: xe ngược chiều đang chạy phải ở ngoài hành lang vượt trong chừng này thời gian
OPP: dict[str, str] = {}    # làn → làn ngược chiều cùng đường


class _Overtake:
    """Một lượt vượt: 'out' lấn sang trái, 'pass' chạy ở làn ngược chiều, 'back' nhập lại làn."""

    def __init__(self, car: VM.Car, bd: _Breakdown, t: float):
        self.car, self.bd, self.stage, self.t0 = car, bd, "out", t


OVERTAKES: list[_Overtake] = []


def _opp_lanes() -> None:
    for name, axis, fixed, *_ in LANE_DEFS:
        for other, axis2, fixed2, *_ in LANE_DEFS:
            if other != name and axis2 == axis and abs(abs(fixed2 - fixed) - B.LANE_W) < 1.0:   # LANE_DEFS gốc
                OPP[name] = other


def _p_in(lane: VM.Lane, car: VM.Car) -> float:
    """Vị trí 'đầu xe' của car (làn khác) quy về tọa độ p của làn `lane`."""
    axis, fixed, a, d = GEOM[car.lane.name]
    c = a + d * (car.p - CAR_L / 2)
    _, _, a2, d2 = GEOM[lane.name]
    return (c - a2) * d2 + CAR_L / 2


def _corridor_clear(car: VM.Car, bd: _Breakdown, opp_cars: list[VM.Car]) -> bool:
    lo = car.p - 2 * CAR_L - 30.0
    hi = bd.car.p + CAR_L + MERGE_GAP + 60.0
    for oc in opp_cars:
        q = _p_in(car.lane, oc)
        if lo <= q <= hi + oc.v * LOOKAHEAD_S + CAR_L + 30.0:
            return False
    return True


def _node_axis(bd: _Breakdown) -> tuple[str, str]:
    return bd.ev["node"], ("NS" if bd.ev["appr"] in "NS" else "EW")


def overtake_step(cars: dict[str, list[VM.Car]], sigs: dict, t: float, dt: float, events: list) -> None:
    """Bắt đầu lượt vượt mới khi đủ điều kiện, và cập nhật lệch ngang của các lượt đang chạy."""
    for ot in list(OVERTAKES):
        c, bd = ot.car, ot.bd
        if ot.stage == "out":
            c.lat = min(lat_target(), c.lat + LAT_V * dt)
            if c.lat >= lat_target():
                ot.stage = "pass"
        if ot.stage in ("out", "pass") and c.p - CAR_L > bd.car.p + MERGE_GAP:
            ot.stage = "back"
        if ot.stage == "back":
            c.lat = max(0.0, c.lat - LAT_V * dt)
            if c.lat <= 0.0:
                OVERTAKES.remove(ot)
                c.ot = None
    for bd in BREAKDOWNS:
        if not bd.active(t) or bd.stopped_at is None or any(o.bd is bd for o in OVERTAKES):
            continue
        lane_cars = cars[bd.lane.name]
        behind = [c for c in lane_cars if c.p < bd.car.p and c is not bd.car]
        if not behind:
            continue
        f = max(behind, key=lambda c: c.p)
        gap = bd.car.p - CAR_L - f.p
        if f.v < 5.0 and gap < 3 * VM.MIN_GAP:
            f.wait_since = getattr(f, "wait_since", None) or t
        else:
            f.wait_since = None
            continue
        node, axis = _node_axis(bd)
        if t - f.wait_since < VUOT_WAIT or sigs[node].state(axis) != "G":
            continue
        if not _corridor_clear(f, bd, cars[OPP[bd.lane.name]]):
            continue
        f.ot = _Overtake(f, bd, t)
        f.ot_ever, f.lat = True, 0.0
        OVERTAKES.append(f.ot)
        events.append((t, f"Xe sau vượt xe hỏng ở {node}_{bd.ev['appr']}_IN qua làn ngược chiều"))


def _held_by_overtake(car: VM.Car) -> str | None:
    """Nút mà xe ngược chiều phải nhường vì đang có xe vượt (coi như đèn đỏ ở nút đó)."""
    for ot in OVERTAKES:
        if OPP.get(ot.bd.lane.name) == car.lane.name:
            return ot.bd.ev["node"]
    return None


def _broken_accel(car: VM.Car, leader: VM.Car | None, sigs: dict) -> float | None:
    for bd in BREAKDOWNS:
        if bd.car is car and bd.active(NOW[0]):
            ghost = VM.Car(-1, car.lane, 0, p=bd.p_block + CAR_L + VM.MIN_GAP, v=0.0)
            if leader is None or ghost.p < leader.p:
                leader = ghost
            return VM._accel(car, leader, sigs)
    ot = getattr(car, "ot", None)
    if ot is not None:
        if ot.stage == "out" and car.lat < LAT_CLEAR:
            return VM._accel(car, ot.bd.car, sigs)        # chưa ra khỏi thân xe hỏng: chưa được tiến
        if leader is ot.bd.car:
            leader = None
        free = dict(sigs)
        free[ot.bd.ev["node"]] = _Green                   # đã cam kết vượt lúc đèn xanh: đi qua nút
        return VM._accel(car, leader, free)
    node = _held_by_overtake(car)
    if node is not None:
        held = dict(sigs)
        held[node] = _Red
        return VM._accel(car, leader, held)
    return None


class _Green:
    @staticmethod
    def state(axis: str) -> str:
        return "G"


def _leader(active: list[VM.Car], i: int) -> VM.Car | None:
    """Xe phía trước gần nhất; xe đang vượt bỏ qua xe hỏng nó đang vượt."""
    car = active[i]
    ot = getattr(car, "ot", None)
    for c in active[i + 1:]:
        if ot is not None and c is ot.bd.car and ot.stage != "out":
            continue
        return c
    return None


def apply_lateral(out: dict, cars: list[VM.Car], fps: int) -> int:
    """Cộng lệch ngang của xe vượt vào track, thêm 'lat'/'hdg', rồi tính lại roi_truth và số cặp đè nhau."""
    by_id = {c.cid: c for c in cars if getattr(c, "ot_ever", False)}
    for tr in out["tracks"]:
        c = by_id.get(tr["id"])
        if c is None:
            continue
        h = math.radians(tr["heading"])
        lx, ly = -math.sin(h), math.cos(h)                # bên trái hướng chạy = phía làn ngược chiều
        lat = c.lat_rows[:len(tr["x"])]
        tr["lat"] = [round(v, 2) for v in lat]
        tr["x"] = [round(x + v * lx, 2) for x, v in zip(tr["x"], lat)]
        tr["y"] = [round(y + v * ly, 2) for y, v in zip(tr["y"], lat)]
        hdg = []
        for k in range(len(lat)):
            k0, k1 = max(k - 1, 0), min(k + 1, len(lat) - 1)
            dl = (lat[k1] - lat[k0]) * fps / max(k1 - k0, 1)
            dp = (tr["p"][k1] - tr["p"][k0]) * fps / max(k1 - k0, 1)
            yaw = math.degrees(math.atan2(dl, max(dp, 40.0)))
            hdg.append(round(tr["heading"] + max(-30.0, min(30.0, yaw)), 2))
        tr["hdg"] = hdg
    n = out["frames"]
    rois = out["_rois"]
    counts = [dict.fromkeys(rois, 0) for _ in range(n)]
    for tr in out["tracks"]:
        for k, (x, y) in enumerate(zip(tr["x"], tr["y"])):
            f = tr["f0"] + k
            if 0 <= f < n and tr["vis"][k]:
                for name, rect in rois.items():
                    xs, ys = [r[0] for r in rect], [r[1] for r in rect]
                    if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys):
                        counts[f][name] += 1
    out["roi_truth"] = counts
    bad = VM._overlaps(out["tracks"], n)
    out["overlap_pairs"], out["overlap_frames"], out["overlap_sample"] = \
        len(bad), len({b[0] for b in bad}), bad[:5]
    return len(by_id)


def _pcu_counts(cars: dict[str, list[VM.Car]], rois: dict) -> dict[str, float]:
    """Hàng đợi theo xe con quy đổi trong từng ROI (xe hơi 1, xe máy MOTO_PCU); không có xe máy thì = số xe."""
    out = dict.fromkeys(rois, 0.0 if XE_MAY[0] > 0 else 0)
    for lane_cars in cars.values():
        for c in lane_cars:
            L = veh_len(c.lane)
            if not 0.0 <= c.p - L / 2 <= c.lane.length:
                continue
            x, y = lane_xy(c.lane, c.p)
            w = MOTO_PCU if is_moto(c.lane) else 1
            for name, rect in rois.items():
                xs, ys = [r[0] for r in rect], [r[1] for r in rect]
                if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys):
                    out[name] += w
    if XE_MAY[0] > 0:
        out = {k: round(v, 1) for k, v in out.items()}
    return out


def simulate(seconds: float, fps: int, seed: int, su_co: list[dict] | None = None) -> dict:
    """Như video_mo_phong.simulate nhưng cho 10 làn và 5 nút."""
    rng = random.Random(seed)
    rng_m = random.Random(seed * 7919 + 17)      # xe máy rút số riêng: không làm lệch dãy số của xe hơi
    lanes = _lanes()
    dt = 1.0 / fps
    rois = {B.approach_id(n, a): B.roi_rect(n, a) for n in B.NODES for a in "NSEW"}
    cars: dict[str, list[VM.Car]] = {ln.name: [] for ln in lanes}
    done: list[VM.Car] = []
    start = {"J1": "NS_G", "J2": "EW_G", "J3": "EW_G", "J4": "EW_G", "J5": "NS_G"}
    sigs = {n: VM.Signal(n, start[n]) for n in B.NODES}
    events: list[tuple[float, str]] = []
    hud: list[dict] = []
    lane_by = {ln.name: ln for ln in lanes}
    BREAKDOWNS.clear()
    OVERTAKES.clear()
    SAFE_STOPS.clear()
    pressed: set[int] = set()
    _opp_lanes()
    for ev in su_co or []:
        if ev["loai"] == "xe_hong":
            BREAKDOWNS.append(_Breakdown(ev, lane_by[APPR_LANE[(ev["node"], ev["appr"])]]))
    nid, t, on = 0, -VM.WARMUP, False
    while t < seconds:
        NOW[0] = t
        for bd in BREAKDOWNS:
            bd.pick(cars[bd.lane.name], t)
            if bd.car is not None and bd.stopped_at is None and bd.car.v < 1.0 and \
                    abs(bd.car.p - bd.p_block) < 30.0:
                bd.stopped_at = t
                events.append((t, f"Xe hỏng đứng yên trong ROI {bd.ev['node']}_{bd.ev['appr']}_IN"))
            if bd.car is not None and bd.ev["t1"] <= t < bd.ev["t1"] + 0.5 / fps:
                events.append((t, f"Xe hỏng ở {bd.ev['node']}_{bd.ev['appr']}_IN được kéo đi"))
        for ev in su_co or []:
            if ev["loai"] == "che" and ev["t0"] <= t < ev["t0"] + 0.5 / fps:
                events.append((t, f"Vật che camera trên ROI {ev['node']}_{ev['appr']}_IN"))
            if ev["loai"] == "che" and ev["t1"] <= t < ev["t1"] + 0.5 / fps:
                events.append((t, f"Bỏ vật che khỏi ROI {ev['node']}_{ev['appr']}_IN"))
        if not on and t >= VM.T_ON:
            on = True
            for s in sigs.values():
                s.adaptive = True
            events.append((t, "EdgeFlow AI kích hoạt: đèn chọn pha theo số xe trong ROI"))
        counts = _pcu_counts(cars, rois) if XE_MAY[0] > 0 else VM._rect_counts(cars, rois)
        for ev in su_co or []:
            if ev["loai"] != "mat_mang":
                continue
            for at, text in ((ev["t0"], f"{ev['node']} mất kết nối WiFi: không nhận lệnh, không gửi ACK"),
                             (ev["t0"] + NET_TIMEOUT, f"{ev['node']} không có lệnh quá 5 s: tự chạy chu kỳ dự phòng"
                                                      " 15 s mỗi pha"),
                             (ev["t1"], f"{ev['node']} kết nối lại: nhận lệnh EdgeFlow, đồng bộ pha")):
                if at <= t < at + 0.5 / fps:
                    events.append((t, text))
        for node, sg in sigs.items():
            for k, ev in enumerate(su_co or []):
                if ev["loai"] == "nut_khan" and ev["node"] == node and ev["t0"] <= t < ev["t1"] and k not in pressed:
                    pressed.add(k)
                    SAFE_STOPS[node] = _SafeStop(sg, ev, t)
                    if t >= 0:
                        events.append((t, f"{node}: ẤN NÚT KHẨN › nháy vàng cả 2 trục, mọi lệnh bị từ chối"))
            if node in SAFE_STOPS:
                if SAFE_STOPS[node].step(dt, t, events if t >= 0 else []):
                    del SAFE_STOPS[node]
                continue
            off = offline_state(node, t, su_co or [])
            if off:
                fallback_step(sg, dt, off, events if t >= 0 else [], t)
                continue
            sg.step(dt, {a: counts[B.approach_id(node, a)] for a in "NSEW"}, events if t >= 0 else [], t)
        eff = {**sigs, **SAFE_STOPS} if SAFE_STOPS else sigs      # đèn xe nhìn thấy (nút khẩn thay Signal)
        if XE_MAY[0] > 0:
            BOX_BLOCKED.clear()
            BOX_BLOCKED.update(_box_blockers(cars))
        if VUOT[0]:
            overtake_step(cars, eff, t, dt, events if t >= 0 else [])
        for ln in lanes:
            active = cars[ln.name]
            rate = ln.base_rate * (1.0 + 0.6 * math.sin(2 * math.pi * t / 90.0 + ln.phase)) / 60.0
            rate *= _rate_factor(ln.name, t)
            if is_moto(ln):
                rear_clear = (not active) or (active[0].p - MOTO_L > 30.0)
                if rear_clear and rng_m.random() < rate * dt:
                    m = VM.Car(nid, ln, rng_m.randrange(10), p=0.0, v=VM.V0 * 0.8)
                    m.L = MOTO_L
                    active.insert(0, m)
                    nid += 1
                continue
            rear_clear = (not active) or (active[0].p - CAR_L > 40.0)
            if rear_clear and rng.random() < rate * dt:
                active.insert(0, VM.Car(nid, ln, rng.randrange(10), p=0.0, v=VM.V0 * 0.8))
                nid += 1
        for ln in lanes:
            active = cars[ln.name]
            for i, car in enumerate(active):
                leader = _leader(active, i)
                car.v = max(0.0, car.v + accel(car, leader, eff) * dt)
                car.p += car.v * dt
                if t >= 0:
                    car.rows.append((t, car.p))
                    if VUOT[0]:
                        car.lat_rows = getattr(car, "lat_rows", [])
                        car.lat_rows.append(getattr(car, "lat", 0.0))
            if VUOT[0]:
                active.sort(key=lambda c: c.p)          # xe vượt đổi thứ tự trong làn
            gone = ln.length if (XE_MAY[0] > 0 and "VAO_BAI" in ln.name) else ln.length + veh_len(ln)
            for car in [c for c in active if c.p > gone]:      # --xe-may: xe vào bãi biến mất khi ĐẦU xe tới cuối làn
                active.remove(car)
                done.append(car)
        if t >= 0:
            frame = {"on": on, "nodes": {}, "queues": counts}
            for node, sg in eff.items():
                secs, direction = sg.countdown()
                ns, ew = sg.axis_states()
                frame["nodes"][node] = {"phase": sg.phase, "NS": ns, "EW": ew, "secs": round(secs, 1),
                                        "dir": direction}
                off = offline_state(node, t, su_co or [])
                if off:
                    frame["nodes"][node]["offline"] = off
                if node in SAFE_STOPS:
                    frame["nodes"][node]["safe_stop"] = "nhay_vang" if sg.phase == "FLASH" else "thoat"
            hud.append(frame)
        t += dt
    for ln in lanes:
        done.extend(cars[ln.name])
    return {"cars": done, "lanes": lanes, "hud": hud, "events": events, "rois": rois,
            "broken_ids": [bd.car.cid for bd in BREAKDOWNS if bd.car is not None]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=150.0)
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--su-co", action="append", default=[], help="xe_hong:J1:N:20+60 hoặc che:J2:E:30+30")
    ap.add_argument("--thua-lan", action="append", default=[], help="SAU_DONG,SAU_TAY:10+70:0.1")
    ap.add_argument("--t-on", type=float, default=VM.T_ON, help="giây hệ thống bắt đầu điều khiển theo số xe")
    ap.add_argument("--vuot", action="store_true", help="xe sau vượt xe hỏng qua làn ngược chiều")
    ap.add_argument("--xe-may", type=float, default=0.0, help="hệ số tần suất xe máy so với xe hơi (0 = tắt)")
    args = ap.parse_args()
    su_co = [parse_su_co(x) for x in args.su_co]
    THUA_LAN[:] = [parse_thua_lan(x) for x in args.thua_lan]
    VM.T_ON = args.t_on
    VUOT[0] = args.vuot
    XE_MAY[0] = args.xe_may
    sim = simulate(args.seconds, args.fps, args.seed, su_co)
    out = VM.build_output(sim, args.seconds, args.fps)
    out["vuot"] = args.vuot
    if XE_MAY[0] > 0:
        for tr in out["tracks"]:
            tr["kind"] = "moto" if tr["lane"].endswith("~M") else "car"
        bad = VM._overlaps(out["tracks"], out["frames"])          # đếm lại theo kích thước từng loại xe
        out["overlap_pairs"], out["overlap_frames"], out["overlap_sample"] = \
            len(bad), len({b[0] for b in bad}), bad[:5]
        out["xe_may"] = {"factor": XE_MAY[0], "pcu": MOTO_PCU, "moto_lw": [MOTO_L, MOTO_W],
                         "note": "hud.queues là xe con quy đổi; roi_truth đếm mọi xe (xe hơi + xe máy)"}
    if args.vuot:
        out["_rois"] = sim["rois"]
        n_ot = apply_lateral(out, sim["cars"], args.fps)
        del out["_rois"]
        print(f"vượt: {n_ot} xe đã vượt xe hỏng")
    out["layout"] = "tabletop_5nut_v1 (bạt 1800 × 1200)"
    out["su_co"] = su_co
    out["thua_lan"] = THUA_LAN
    for tr in out["tracks"]:
        if tr["id"] in sim["broken_ids"]:
            tr["broken"] = True
    for ev in su_co:
        if ev["loai"] == "xe_hong" and not sim["broken_ids"]:
            print("LỖI: không chọn được xe hỏng")
            return 1
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    peak = {k: max(c[k] for c in out["roi_truth"]) for k in out["roi_truth"][0]}
    lot = sum(1 for tr in out["tracks"] if "BAI" in tr["lane"])
    n_moto = sum(1 for tr in out["tracks"] if tr.get("kind") == "moto")
    print(f"{len(out['tracks'])} xe ({n_moto} xe máy, {lot} xe vào/ra bãi đỗ), {out['frames']} khung")
    print("đỉnh số xe trong ROI:", peak)
    print("ROI không bao giờ có xe:", [k for k, v in peak.items() if v == 0] or "không")
    print(f"xe đè nhau: {out['overlap_pairs']} cặp trong {out['overlap_frames']} khung {out['overlap_sample']}")
    print(f"{len(out['events'])} sự kiện, đầu tiên: {[e['text'] for e in out['events'][:3]]}")
    return 1 if out["overlap_pairs"] else 0


if __name__ == "__main__":
    sys.exit(main())
