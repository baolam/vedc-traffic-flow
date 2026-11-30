"""Viết báo cáo markdown: mỗi sự cố một trang + file tổng BAO_CAO_SU_CO.md."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import os
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple

from .gom_su_co import (NUT_KHONG_NHAN_LENH, SuCo, chuan_hoa_ly_do, hoat_dong_nut, la_applied,
                       la_bat_thuong, lenh_khong_phan_hoi)
from .nguon_du_lieu import DuLieu, SuKien

CUNG_LUC_S = 2.0          # các sự cố bắt đầu cách nhau không quá ngần này được coi là "cùng lúc"
LECH_GIO_THIET_BI_S = 2.0


def so(x: float, chu_so: int = 1) -> str:
    return f"{x:.{chu_so}f}".replace(".", ",")


def _mui_gio() -> timezone:
    """Container Docker chạy UTC, nên giờ trong báo cáo theo EDGEFLOW_REPORT_UTC_OFFSET_H (mặc định 7 = giờ VN)."""
    try:
        return timezone(timedelta(hours=float(os.getenv("EDGEFLOW_REPORT_UTC_OFFSET_H", "7"))))
    except ValueError:
        return timezone(timedelta(hours=7))


def ten_mui_gio() -> str:
    off = _mui_gio().utcoffset(None).total_seconds() / 3600
    return f"UTC{off:+g}"


def gio(t: float) -> str:
    d = datetime.fromtimestamp(t, _mui_gio())
    return d.strftime("%Y-%m-%d %H:%M:%S") + f",{int(d.microsecond / 100000)}"


def ten_file(stt: int, sc: SuCo) -> str:
    return f"su_co_{stt:02d}_{sc.node}.md"


def _md(s: object) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


# ---------------------------------------------------------------- tóm tắt 1 câu

def tom_tat(sc: SuCo, t0: float) -> str:
    bd = so(sc.bat_dau - t0)
    ma = set(sc.ma_loi())
    tt = sc.trang_thai_bat_thuong()
    if "ERR_SAFE_STOP_ENGAGED" in ma or "SAFE_STOP" in tt:
        nha = _dau_tien(sc, lambda e: e.loai == "fault" and e.du_lieu.get("fault_code") == "ERR_SAFE_STOP_RELEASED")
        het = nha if nha is not None else sc.ket_thuc
        tu_choi = sum(1 for e in sc.su_kien if e.loai == "ack" and e.t <= het
                      and str(e.du_lieu.get("status", "")).upper() == "REJECTED")
        cau = f"Nút dừng khẩn ở {sc.node} được ấn ở giây {bd}: đèn chuyển sang nháy vàng"
        cau += f" và {tu_choi} lệnh điều khiển bị từ chối trong lúc nút đang ấn" if tu_choi else ""
        if nha is not None:
            cau += f"; nút được nhả ở giây {so(nha - t0)}"
    elif "OFFLINE" in tt:
        cau = f"{sc.node} mất kết nối với hệ thống (OFFLINE) ở giây {bd}"
        ve = _dau_tien(sc, lambda e: e.loai == "health" and e.t > sc.bat_dau
                       and str(e.du_lieu.get("status")) != "OFFLINE")
        if ve is not None:
            st = next(e for e in sc.su_kien if e.t == ve and e.loai == "health").du_lieu.get("status")
            cau += f"; có kết nối lại ở giây {so(ve - t0)}"
            if st == "FALLBACK_AUTONOMOUS":
                cau += ", lúc đó board báo đang tự chạy lịch đèn dự phòng"
    elif "FALLBACK_AUTONOMOUS" in tt:
        cau = f"{sc.node} tự chuyển sang lịch đèn dự phòng ở giây {bd} (mã {sc.nguyen_nhan})"
    elif sc.node in NUT_KHONG_NHAN_LENH:
        cau = f"Dịch vụ {sc.node} báo trạng thái {sc.nguyen_nhan} ở giây {bd}"
    else:
        cau = f"{sc.node} báo lỗi {sc.nguyen_nhan} ở giây {bd}"
    xanh = sc.xanh_lai_luc()
    if xanh is not None:
        cau += f"; đèn xanh lại ở giây {so(xanh - t0)}"
    if sc.phuc_hoi_luc is not None:
        cau += f". Hoạt động bình thường trở lại ở giây {so(sc.phuc_hoi_luc - t0)}, sau {so(sc.phuc_hoi_luc - sc.bat_dau)} s."
    else:
        cau += ". Tới cuối dữ liệu chưa thấy phục hồi."
    return cau


def _dau_tien(sc: SuCo, dk) -> Optional[float]:
    return next((e.t for e in sc.su_kien if dk(e)), None)


# ---------------------------------------------------------------- dòng thời gian

@dataclass
class _Dong:
    t: float
    t_cuoi: float
    khoa: Optional[str]       # dòng cùng khóa liền nhau được gộp
    so_luong: int
    noi_dung: str


def _mo_ta_fault(e: SuKien) -> str:
    d = e.du_lieu
    s = f"Lỗi `{d.get('fault_code')}` ({d.get('severity')})"
    if d.get("category"):
        s += f", nhóm `{d.get('category')}`"
    if d.get("current_phase") or d.get("clearance_state"):
        s += f", pha `{d.get('current_phase')}`, đèn `{d.get('clearance_state')}`"
    if d.get("reason"):
        s += f": {d.get('reason')}"
    if e.t_thiet_bi is not None and abs(e.t - e.t_thiet_bi) > LECH_GIO_THIET_BI_S:
        s += f" (thiết bị ghi lỗi lúc {gio(e.t_thiet_bi)}, sớm hơn lúc nhận {so(e.t - e.t_thiet_bi)} s)"
    return s


def _dong_thoi_gian(sc: SuCo, khong_phan_hoi: List[float]) -> List[_Dong]:
    dong: List[_Dong] = []
    health_truoc: Optional[Tuple] = None
    for e in sc.su_kien:
        d = e.du_lieu
        if e.loai == "fault":
            dong.append(_Dong(e.t, e.t, None, 1, _mo_ta_fault(e)))
        elif e.loai == "health":
            khoa = (d.get("status"), d.get("current_phase"), d.get("clearance"))
            if khoa == health_truoc:
                continue
            health_truoc = khoa
            nd = f"Health `{d.get('status')}`"
            if d.get("clearance") or d.get("current_phase"):
                nd += f", đèn `{d.get('clearance')}`, pha `{d.get('current_phase')}`"
            if e.t == sc.healthy_luc:
                nd += " ← **báo bình thường lại**"
            dong.append(_Dong(e.t, e.t, None, 1, nd))
        elif e.loai == "ack":
            st = str(d.get("status", "")).upper()
            if st == "REJECTED":
                ly_do = chuan_hoa_ly_do(d.get("reason"))
                dong.append(_Dong(e.t, e.t, f"rej:{ly_do}", 1, f"lệnh bị từ chối (REJECTED): \"{ly_do}\""))
            elif la_applied(e):
                if e.t == sc.lenh_lai_luc:
                    dong.append(_Dong(e.t, e.t, None, 1,
                                      f"Lệnh được áp dụng (APPLIED, pha `{d.get('target_phase_id')}`) ← **nhận lệnh lại**"))
                else:
                    dong.append(_Dong(e.t, e.t, "applied", 1, "lệnh được áp dụng (APPLIED)"))
            elif st not in ("ACCEPTED", ""):
                dong.append(_Dong(e.t, e.t, f"ack:{st}", 1, f"ACK `{st}`: {d.get('reason') or ''}"))
    for t in khong_phan_hoi:
        dong.append(_Dong(t, t, "noack", 1, "lệnh gửi tới nút không có ACK nào"))
    dong.sort(key=lambda x: x.t)
    gop: List[_Dong] = []
    for x in dong:
        if gop and x.khoa is not None and gop[-1].khoa == x.khoa:
            gop[-1].t_cuoi, gop[-1].so_luong = x.t, gop[-1].so_luong + 1
        else:
            gop.append(x)
    return gop


def _bang_dong_thoi_gian(sc: SuCo, khong_phan_hoi: List[float], t0: float) -> List[str]:
    out = ["| Giây (từ đầu dữ liệu) | Sau lúc lỗi (s) | Giờ | Sự kiện |", "|---|---|---|---|"]
    for x in _dong_thoi_gian(sc, khong_phan_hoi):
        giay = so(x.t - t0) if x.t_cuoi == x.t else f"{so(x.t - t0)}–{so(x.t_cuoi - t0)}"
        nd = f"{x.so_luong} {x.noi_dung}" if x.khoa is not None else x.noi_dung
        out.append(f"| {giay} | +{so(x.t - sc.bat_dau)} | {gio(x.t)} | {_md(nd)} |")
    return out


# ---------------------------------------------------------------- trang một sự cố

def trang_su_co(stt: int, sc: SuCo, tat_ca: List[SuCo], du_lieu: DuLieu, t0: float, t_cuoi: float) -> str:
    ev = du_lieu.su_kien
    khong_ph = lenh_khong_phan_hoi(ev, sc.node, sc.bat_dau, sc.ket_thuc)
    L = [f"# Sự cố {stt:02d}: {sc.node}, {sc.nguyen_nhan}", "", f"**Tóm tắt:** {tom_tat(sc, t0)}", ""]
    L += ["## Mốc thời gian", "", "| Mốc | Giây | Giờ | Sau lúc lỗi |", "|---|---|---|---|"]

    def moc(ten: str, t: Optional[float], thieu: str) -> None:
        if t is None:
            L.append(f"| {ten} | {thieu} | | |")
        else:
            L.append(f"| {ten} | {so(t - t0)} | {gio(t)} | {so(t - sc.bat_dau)} s |")

    moc("Bắt đầu sự cố", sc.bat_dau, "")
    moc("Báo HEALTHY lại", sc.healthy_luc, "không thấy trong dữ liệu")
    moc("Đèn xanh lại (HEALTHY + GREEN)", sc.xanh_lai_luc(), "không thấy trong dữ liệu")
    if sc.node not in NUT_KHONG_NHAN_LENH:
        moc("Nhận lệnh lại (ACK APPLIED)", sc.lenh_lai_luc, "không thấy trong dữ liệu")
    if sc.phuc_hoi_luc is not None:
        moc("**Phục hồi**", sc.phuc_hoi_luc, "")
        L += ["", f"Thời gian từ lúc lỗi tới lúc phục hồi: **{so(sc.phuc_hoi_luc - sc.bat_dau)} s**."]
    else:
        L += ["", f"**Chưa phục hồi** tới tin cuối của dữ liệu (giây {so(t_cuoi - t0)}, "
                  f"{so(t_cuoi - sc.bat_dau)} s sau lúc lỗi)."]

    tc = sc.lenh_bi_tu_choi()
    L += ["", "## Lệnh điều khiển trong sự cố", ""]
    if sc.node in NUT_KHONG_NHAN_LENH:
        L.append(f"{sc.node} không nhận lệnh điều khiển.")
    elif not any(e.loai in ("ack", "command") for e in ev):
        L.append("Dữ liệu không có lệnh hay ACK nào: thiếu dữ liệu.")
    else:
        if tc:
            L += ["| Lý do từ chối | Số lệnh |", "|---|---|"] + [f"| {_md(k)} | {v} |" for k, v in tc.most_common()]
        else:
            L.append("Không có lệnh nào bị từ chối.")
        if khong_ph:
            L += ["", f"{len(khong_ph)} lệnh gửi tới {sc.node} không có ACK nào "
                      f"(giây {so(khong_ph[0] - t0)}–{so(khong_ph[-1] - t0)})."]

    L += ["", "## Dòng thời gian", ""] + _bang_dong_thoi_gian(sc, khong_ph, t0)
    L += ["", "Health định kỳ lặp lại (cùng status, pha, đèn) được bỏ bớt. ACCEPTED không ghi."]

    L += ["", "## Các nút khác trong cùng khoảng", ""] + _nut_khac(sc, tat_ca, ev, t0)
    L += ["", "## Giới hạn của dữ liệu", ""] + [f"- {g}" for g in du_lieu.ghi_chu]
    return "\n".join(L) + "\n"


def _nut_khac(sc: SuCo, tat_ca: List[SuCo], ev: List[SuKien], t0: float) -> List[str]:
    nodes = sorted({e.node for e in ev} - {sc.node})
    if not nodes:
        return ["Dữ liệu không có nút nào khác."]
    L = [f"Khoảng giây {so(sc.bat_dau - t0)}–{so(sc.ket_thuc - t0)}.", "",
         "| Nút | Lệnh áp dụng | Lệnh bị từ chối | Lần đổi pha | Sự cố trùng thời gian |", "|---|---|---|---|---|"]
    binh_thuong: List[str] = []
    for n in nodes:
        trung = [i + 1 for i, k in enumerate(tat_ca)
                 if k.node == n and k.bat_dau <= sc.ket_thuc and k.ket_thuc >= sc.bat_dau]
        trung_s = ", ".join(f"[{i:02d}]({ten_file(i, tat_ca[i - 1])})" for i in trung) or "không"
        if n in NUT_KHONG_NHAN_LENH:
            L.append(f"| {n} | – | – | – | {trung_s} |")
            continue
        h = hoat_dong_nut(ev, n, sc.bat_dau, sc.ket_thuc)
        L.append(f"| {n} | {h.ap_dung} | {h.tu_choi} | {h.doi_pha} | {trung_s} |")
        if not trung and h.ap_dung > 0 and h.tu_choi == 0:
            binh_thuong.append(n)
    if binh_thuong:
        L += ["", f"{', '.join(binh_thuong)}: không có sự cố, mọi lệnh trong khoảng này đều được áp dụng."]
    cung = [k for k in tat_ca if k is not sc and abs(k.bat_dau - sc.bat_dau) <= CUNG_LUC_S]
    if cung:
        L += ["", f"Sự cố bắt đầu cùng lúc (cách nhau ≤ {so(CUNG_LUC_S)} s) ở: "
                  + ", ".join(f"{k.node} ({k.nguyen_nhan})" for k in cung) + "."]
    return L


# ---------------------------------------------------------------- file tổng

def bao_cao_tong(tat_ca: List[SuCo], du_lieu: DuLieu, nguon_tuong_doi: str, t0: float, t_cuoi: float) -> str:
    ev = du_lieu.su_kien
    L = ["# Báo cáo sự cố EdgeFlow AI", "",
         f"- Nguồn: `{nguon_tuong_doi}` ({du_lieu.nguon})",
         f"- Khoảng dữ liệu: {gio(t0)} → {gio(t_cuoi)} ({ten_mui_gio()}; {so(t_cuoi - t0)} s, {len(ev)} tin)",
         f"- Số sự cố: **{len(tat_ca)}** ({sum(1 for k in tat_ca if k.phuc_hoi_luc is None)} chưa phục hồi)", "",
         "Một sự cố bắt đầu ở lỗi mức WARNING/CRITICAL hoặc health khác HEALTHY "
         "(OFFLINE, SAFE_STOP, FALLBACK_AUTONOMOUS...), và kết thúc khi nút báo HEALTHY lại và nhận lệnh lại "
         "(dịch vụ vision: chỉ cần HEALTHY). Báo cáo chỉ ghi điều có trong dữ liệu.", ""]
    L += ["## Danh sách sự cố", ""]
    if not tat_ca:
        L.append("Không có sự cố nào trong khoảng dữ liệu này.")
    else:
        L += ["| # | Nút | Bắt đầu (giây) | Giờ | Nguyên nhân | Mã lỗi trong sự cố | Phục hồi sau | Lệnh bị từ chối |",
              "|---|---|---|---|---|---|---|---|"]
        for i, k in enumerate(tat_ca, 1):
            ph = f"{so(k.phuc_hoi_luc - k.bat_dau)} s" if k.phuc_hoi_luc is not None else "**chưa phục hồi**"
            L.append(f"| [{i:02d}]({ten_file(i, k)}) | {k.node} | {so(k.bat_dau - t0)} | {gio(k.bat_dau)} | "
                     f"{_md(k.nguyen_nhan)} | {_md(', '.join(k.ma_loi()) or '–')} | {ph} | "
                     f"{sum(k.lenh_bi_tu_choi().values())} |")
        cum = _cum_cung_luc(tat_ca)
        if cum:
            L += ["", "Sự cố bắt đầu cùng lúc ở nhiều nút (cách nhau ≤ "
                      f"{so(CUNG_LUC_S)} s); nên xem có nguyên nhân chung không:"]
            L += [f"- giây {so(c[0].bat_dau - t0)}: " + ", ".join(f"{k.node} ({k.nguyen_nhan})" for k in c) for c in cum]

    loi = [e for e in ev if e.loai == "fault"]
    L += ["", "## Số lỗi theo mã", "", "Đếm mọi tin lỗi (`signal_fault`), kể cả mức INFO không mở sự cố.", ""]
    if loi:
        dem = Counter((str(e.du_lieu.get("fault_code")), str(e.du_lieu.get("severity"))) for e in loi)
        L += ["| Mã lỗi | Mức | Số lần | Nút |", "|---|---|---|---|"]
        for (ma, muc), n in sorted(dem.items(), key=lambda x: (-x[1], x[0])):
            nut = sorted({e.node for e in loi if e.du_lieu.get("fault_code") == ma})
            L.append(f"| `{_md(ma)}` | {muc} | {n} | {', '.join(nut)} |")
    else:
        L.append("Dữ liệu không có tin lỗi nào.")

    L += ["", "## Theo nút", "", "| Nút | Sự cố | Chưa phục hồi | Tin lỗi | Lệnh bị từ chối (cả dữ liệu) |",
          "|---|---|---|---|---|"]
    for n in sorted({e.node for e in ev}):
        sc_n = [k for k in tat_ca if k.node == n]
        tu_choi = sum(1 for e in ev if e.node == n and e.loai == "ack"
                      and str(e.du_lieu.get("status", "")).upper() == "REJECTED")
        L.append(f"| {n} | {len(sc_n)} | {sum(1 for k in sc_n if k.phuc_hoi_luc is None)} | "
                 f"{sum(1 for e in loi if e.node == n)} | {tu_choi} |")
    L += ["", "## Giới hạn của dữ liệu", ""] + [f"- {g}" for g in du_lieu.ghi_chu]
    return "\n".join(L) + "\n"


def _cum_cung_luc(tat_ca: List[SuCo]) -> List[List[SuCo]]:
    cum: List[List[SuCo]] = []
    for k in tat_ca:
        if cum and k.bat_dau - cum[-1][0].bat_dau <= CUNG_LUC_S:
            cum[-1].append(k)
        else:
            cum.append([k])
    return [c for c in cum if len({k.node for k in c}) > 1]


__all__ = ["bao_cao_tong", "trang_su_co", "ten_file", "tom_tat", "la_bat_thuong"]
