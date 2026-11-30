"""Gom sự kiện thành sự cố, mỗi nút một chuỗi riêng.

Một sự cố bắt đầu ở "tin bất thường" đầu tiên:
  - lỗi `signal_fault` mức WARNING / CRITICAL / ERROR, hoặc
  - health có status khác HEALTHY / STARTING (OFFLINE, SAFE_STOP, FALLBACK_AUTONOMOUS, ...).
Sự cố kết thúc khi, sau tin bất thường cuối cùng, nút đã báo lại HEALTHY **và** đã nhận
một lệnh được áp dụng (ACK APPLIED). Dịch vụ không nhận lệnh (vision) chỉ cần HEALTHY.
Không thấy đủ hai điều đó tới cuối dữ liệu thì sự cố "chưa phục hồi".
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .nguon_du_lieu import SuKien

MUC_NGHIEM_TRONG = frozenset({"WARNING", "CRITICAL", "ERROR"})
TRANG_THAI_BINH_THUONG = frozenset({"HEALTHY", "STARTING"})
NUT_KHONG_NHAN_LENH = frozenset({"vision"})


def la_bat_thuong(e: SuKien) -> bool:
    if e.loai == "fault":
        return str(e.du_lieu.get("severity", "")).upper() in MUC_NGHIEM_TRONG
    if e.loai == "health":
        return str(e.du_lieu.get("status", "")).upper() not in TRANG_THAI_BINH_THUONG
    return False


def la_healthy(e: SuKien) -> bool:
    return e.loai == "health" and str(e.du_lieu.get("status", "")).upper() == "HEALTHY"


def la_applied(e: SuKien) -> bool:
    return e.loai == "ack" and str(e.du_lieu.get("status", "")).upper() == "APPLIED"


def chuan_hoa_ly_do(ly_do: Optional[str]) -> str:
    """Bỏ phần số trong ngoặc để gom: 'Min green time not met (0.6s < 5.0s)' -> 'Min green time not met'."""
    s = re.sub(r"\s*\([^)]*\)", "", ly_do or "").strip().rstrip(".")
    return s or "(không ghi lý do)"


@dataclass(frozen=True)
class SuCo:
    node: str
    bat_dau: float
    su_kien: Tuple[SuKien, ...]          # từ tin bất thường đầu tiên tới lúc phục hồi (hoặc hết dữ liệu)
    healthy_luc: Optional[float]         # HEALTHY đầu tiên sau tin bất thường cuối cùng
    lenh_lai_luc: Optional[float]        # ACK APPLIED đầu tiên sau tin bất thường cuối cùng
    phuc_hoi_luc: Optional[float]        # None = chưa phục hồi

    @property
    def ket_thuc(self) -> float:
        return self.phuc_hoi_luc if self.phuc_hoi_luc is not None else self.su_kien[-1].t

    @property
    def nguyen_nhan(self) -> str:
        """Mã của tin bất thường đầu tiên: fault_code, hoặc status của health."""
        e = self.su_kien[0]
        if e.loai == "fault":
            return str(e.du_lieu.get("fault_code") or "(không có mã lỗi)")
        return str(e.du_lieu.get("status") or "(không có status)")

    def ma_loi(self) -> List[str]:
        return sorted({str(e.du_lieu.get("fault_code")) for e in self.su_kien
                       if e.loai == "fault" and e.du_lieu.get("fault_code")})

    def trang_thai_bat_thuong(self) -> List[str]:
        seen: List[str] = []
        for e in self.su_kien:
            if e.loai == "health" and la_bat_thuong(e):
                s = str(e.du_lieu.get("status"))
                if s not in seen:
                    seen.append(s)
        return seen

    def lenh_bi_tu_choi(self) -> Counter:
        return Counter(chuan_hoa_ly_do(e.du_lieu.get("reason")) for e in self.su_kien
                       if e.loai == "ack" and str(e.du_lieu.get("status", "")).upper() == "REJECTED")

    def xanh_lai_luc(self) -> Optional[float]:
        """Health HEALTHY + GREEN đầu tiên sau tin bất thường cuối cùng."""
        cuoi = max(e.t for e in self.su_kien if la_bat_thuong(e))
        for e in self.su_kien:
            if e.t >= cuoi and la_healthy(e) and str(e.du_lieu.get("clearance", "")).upper() == "GREEN":
                return e.t
        return None


@dataclass
class _DangMo:
    bat_dau: float
    su_kien: List[SuKien]
    healthy_luc: Optional[float] = None
    lenh_lai_luc: Optional[float] = None


def _dong(m: _DangMo, node: str, phuc_hoi: Optional[float]) -> SuCo:
    return SuCo(node, m.bat_dau, tuple(m.su_kien), m.healthy_luc, m.lenh_lai_luc, phuc_hoi)


def gom_theo_nut(su_kien: List[SuKien], node: str) -> List[SuCo]:
    """su_kien: mọi sự kiện của một nút, đã sắp theo thời gian."""
    can_lenh = node not in NUT_KHONG_NHAN_LENH
    ket_qua: List[SuCo] = []
    mo: Optional[_DangMo] = None
    for e in su_kien:
        if mo is None:
            if la_bat_thuong(e):
                mo = _DangMo(e.t, [e])
            continue
        mo.su_kien.append(e)
        if la_bat_thuong(e):
            mo.healthy_luc = mo.lenh_lai_luc = None
            continue
        if la_healthy(e) and mo.healthy_luc is None:
            mo.healthy_luc = e.t
        elif la_applied(e) and mo.lenh_lai_luc is None:
            mo.lenh_lai_luc = e.t
        if mo.healthy_luc is not None and (mo.lenh_lai_luc is not None or not can_lenh):
            ket_qua.append(_dong(mo, node, max(mo.healthy_luc, mo.lenh_lai_luc or 0.0)))
            mo = None
    if mo is not None:
        ket_qua.append(_dong(mo, node, None))
    return ket_qua


def gom_su_co(su_kien: List[SuKien]) -> List[SuCo]:
    theo_nut: Dict[str, List[SuKien]] = defaultdict(list)
    for e in sorted(su_kien, key=lambda x: x.t):
        theo_nut[e.node].append(e)
    tat_ca = [sc for node, ds in theo_nut.items() for sc in gom_theo_nut(ds, node)]
    return sorted(tat_ca, key=lambda sc: (sc.bat_dau, sc.node))


def lenh_khong_phan_hoi(su_kien: List[SuKien], node: str, tu: float, den: float) -> List[float]:
    """Thời điểm các lệnh gửi tới nút trong [tu, den] mà cả dữ liệu không có ACK nào cùng command_id."""
    co_ack = {e.du_lieu.get("command_id") for e in su_kien if e.loai == "ack" and e.node == node}
    return [e.t for e in su_kien
            if e.loai == "command" and e.node == node and tu <= e.t <= den
            and e.du_lieu.get("command_id") not in co_ack]


@dataclass(frozen=True)
class HoatDongNut:
    node: str
    ap_dung: int
    tu_choi: int
    doi_pha: int
    co_health: bool


def hoat_dong_nut(su_kien: List[SuKien], node: str, tu: float, den: float) -> HoatDongNut:
    """Lệnh được áp dụng / bị từ chối và số lần đổi pha (theo ACK APPLIED) của một nút trong [tu, den]."""
    pha_truoc: Optional[str] = None
    ap = tc = doi = 0
    co_health = False
    for e in su_kien:
        if e.node != node or e.t > den:
            continue
        if e.loai == "health" and e.t >= tu:
            co_health = True
        if not la_applied(e) and not (e.loai == "ack" and e.t >= tu):
            continue
        if la_applied(e):
            pha = e.du_lieu.get("target_phase_id")
            if e.t >= tu:
                ap += 1
                doi += 1 if pha_truoc is not None and pha != pha_truoc else 0
            pha_truoc = pha
        elif str(e.du_lieu.get("status", "")).upper() == "REJECTED":
            tc += 1
    return HoatDongNut(node, ap, tc, doi, co_health)
