"""Báo cáo sự cố từ SQLite của API: gom từng sự cố (lỗi → phục hồi) và viết markdown.

Chỉ dùng thư viện chuẩn. Bản dùng được cả với mqtt.log của lượt diễn tập nằm ngoài repo
(`VEDC/cong_cu_bao_cao/`); hai bản dùng chung logic gom sự cố.
"""
from __future__ import annotations

import io
import sqlite3
import zipfile
from pathlib import Path
from typing import Dict, Optional

from .gom_su_co import gom_su_co
from .nguon_du_lieu import DuLieu, doc_sqlite
from .viet_bao_cao import bao_cao_tong, gio, ten_file, trang_su_co

__all__ = ["tao_bao_cao", "tao_zip", "dem_loi", "nhan_gio_file"]


def tao_bao_cao(du_lieu: DuLieu, ten_nguon: str) -> Dict[str, str]:
    """{tên file: nội dung markdown}. Không có dữ liệu thì vẫn trả 1 file nói rõ là trống."""
    ev = du_lieu.su_kien
    if not ev:
        return {"BAO_CAO_SU_CO.md": "# Báo cáo sự cố EdgeFlow AI\n\n"
                f"- Nguồn: `{ten_nguon}` ({du_lieu.nguon})\n\n"
                "Không có tin nào trong khoảng thời gian đã chọn: không có dữ liệu để báo cáo.\n"}
    t0, t_cuoi = ev[0].t, ev[-1].t
    tat_ca = gom_su_co(ev)
    trang = {"BAO_CAO_SU_CO.md": bao_cao_tong(tat_ca, du_lieu, ten_nguon, t0, t_cuoi)}
    for i, sc in enumerate(tat_ca, 1):
        trang[ten_file(i, sc)] = trang_su_co(i, sc, tat_ca, du_lieu, t0, t_cuoi)
    return trang


def tao_zip(db_path: Path, tu_ms: Optional[int] = None, den_ms: Optional[int] = None) -> bytes:
    """Đọc DB (chỉ đọc), gom sự cố trong [tu_ms, den_ms] và đóng gói các trang markdown thành zip."""
    du_lieu = doc_sqlite(db_path,
                         tu_ms / 1000.0 if tu_ms is not None else None,
                         den_ms / 1000.0 if den_ms is not None else None)
    trang = tao_bao_cao(du_lieu, db_path.name)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for ten, noi_dung in trang.items():
            z.writestr(f"bao_cao_su_co/{ten}", noi_dung)
    return buf.getvalue()


def dem_loi(db_path: Path, tu_ms: int) -> Dict[str, object]:
    """Đếm tin lỗi (signal_fault_events) từ tu_ms, theo mức và theo mã. DB chưa có thì trả số 0."""
    ket_qua: Dict[str, object] = {"CRITICAL": 0, "WARNING": 0, "INFO": 0, "by_code": {}}
    if not Path(db_path).is_file():
        return ket_qua
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT severity, fault_code, COUNT(*) FROM signal_fault_events "
            "WHERE timestamp_ms >= ? GROUP BY severity, fault_code", (int(tu_ms),)).fetchall()
    except sqlite3.OperationalError:  # bảng chưa được tạo
        rows = []
    finally:
        conn.close()
    by_code: Dict[str, int] = {}
    for sev, code, n in rows:
        sev = str(sev or "").upper()
        ket_qua[sev] = int(ket_qua.get(sev, 0)) + n
        by_code[str(code)] = by_code.get(str(code), 0) + n
    ket_qua["by_code"] = by_code
    return ket_qua


def nhan_gio_file(t_s: float) -> str:
    """'2026-11-20 09:05:..' -> '20261120_0905', dùng trong tên file zip."""
    return gio(t_s)[:16].replace("-", "").replace(" ", "_").replace(":", "")
