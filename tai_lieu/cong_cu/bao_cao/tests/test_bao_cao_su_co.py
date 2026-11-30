"""Test bước gom sự cố + chạy thử trên 2 lượt vòng kín và trên SQLite tạo bằng services/api/db.py.

    ~/.cache/edgeflow-venv/bin/python -m pytest cong_cu_bao_cao/tests -q
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
VEDC = GOC.parent
sys.path.insert(0, str(GOC))

from bao_cao_su_co import main  # noqa: E402
from gom_su_co import gom_su_co, lenh_khong_phan_hoi  # noqa: E402
from nguon_du_lieu import SuKien, doc_mqtt_log, doc_sqlite  # noqa: E402
from viet_bao_cao import tom_tat  # noqa: E402

VONG_KIN = VEDC / "thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_tinh_huong_5nut/bang_chung_vong_kin"
LOG_J2 = VONG_KIN / "nut_khan_J2/mqtt.log"
LOG_J3 = VONG_KIN / "nut_hong_J3_clip45/mqtt.log"
DB_PY = VEDC / "vedc-traffic-flow/services/api/db.py"


def h(t, status, clearance="GREEN", node="J1"):
    return SuKien(t, node, "health", {"status": status, "clearance": clearance, "current_phase": "P1"})


def f(t, code, sev, node="J1"):
    return SuKien(t, node, "fault", {"fault_code": code, "severity": sev})


def ack(t, status, node="J1", reason=None, cid=None):
    return SuKien(t, node, "ack", {"status": status, "reason": reason, "command_id": cid, "target_phase_id": "P1"})


# ------------------------------------------------------------------ gom sự cố (dữ liệu tự dựng)

def test_su_co_ket_thuc_khi_healthy_va_nhan_lenh_lai():
    ev = [h(0, "HEALTHY"), f(10, "ERR_SAFE_STOP_ENGAGED", "CRITICAL"), h(10, "SAFE_STOP", "FLASHING_YELLOW"),
          ack(11, "REJECTED", reason="Safe-stop is engaged"), h(20, "HEALTHY", "YELLOW"),
          ack(22, "APPLIED"), ack(30, "APPLIED")]
    [sc] = gom_su_co(ev)
    assert (sc.bat_dau, sc.healthy_luc, sc.lenh_lai_luc, sc.phuc_hoi_luc) == (10, 20, 22, 22)
    assert sc.lenh_bi_tu_choi() == {"Safe-stop is engaged": 1}
    assert sc.su_kien[-1].t == 22  # không kéo theo tin sau lúc phục hồi


def test_loi_info_khong_mo_su_co():
    assert gom_su_co([h(0, "HEALTHY"), f(5, "ERR_MIN_GREEN_VIOLATION", "INFO"), ack(6, "REJECTED")]) == []


def test_khong_thay_phuc_hoi_thi_chua_phuc_hoi():
    [sc] = gom_su_co([h(0, "HEALTHY"), h(5, "OFFLINE"), h(9, "FALLBACK_AUTONOMOUS")])
    assert sc.phuc_hoi_luc is None and sc.ket_thuc == 9
    assert "chưa thấy phục hồi" in tom_tat(sc, 0)


def test_loi_lai_truoc_khi_nhan_lenh_van_la_mot_su_co():
    ev = [h(1, "OFFLINE"), h(5, "HEALTHY"), f(6, "ERR_BROKER_DISCONNECT", "WARNING"), ack(7, "APPLIED"),
          h(8, "HEALTHY"), ack(9, "APPLIED")]
    [sc] = gom_su_co(ev)
    assert sc.phuc_hoi_luc == 8  # HEALTHY 5 bị xóa bởi lỗi lúc 6; cần HEALTHY 8 + APPLIED 7


def test_hai_nut_tach_rieng_va_vision_chi_can_healthy():
    ev = [h(1, "OFFLINE", node="vision"), h(3, "HEALTHY", node="vision"),
          h(2, "SAFE_STOP", node="J2"), h(4, "HEALTHY", node="J2")]
    vis, j2 = sorted(gom_su_co(ev), key=lambda s: s.node, reverse=True)
    assert (vis.node, vis.phuc_hoi_luc) == ("vision", 3)
    assert (j2.node, j2.phuc_hoi_luc) == ("J2", None)  # J2 chưa nhận lệnh lại


def test_lenh_khong_co_ack():
    ev = [SuKien(1, "J3", "command", {"command_id": "a"}), SuKien(2, "J3", "command", {"command_id": "b"}),
          ack(2.1, "APPLIED", node="J3", cid="b")]
    assert lenh_khong_phan_hoi(ev, "J3", 0, 10) == [1]


# ------------------------------------------------------------------ đối chiếu với lượt vòng kín thật

def _rel(du_lieu, t):
    return round(t - du_lieu.su_kien[0].t, 1)


@pytest.mark.skipif(not LOG_J2.exists(), reason="thiếu log nút khẩn J2")
def test_nut_khan_j2_khop_ket_qua():
    du = doc_mqtt_log(LOG_J2.open())
    sc = next(s for s in gom_su_co(du.su_kien) if s.node == "J2")
    nha = next(e.t for e in sc.su_kien if e.du_lieu.get("fault_code") == "ERR_SAFE_STOP_RELEASED")
    assert _rel(du, sc.bat_dau) == 12.0
    assert sc.lenh_bi_tu_choi()["Safe-stop is engaged"] == 14
    assert _rel(du, nha) == 26.0
    assert _rel(du, sc.xanh_lai_luc()) == 31.0
    assert sc.phuc_hoi_luc is not None


@pytest.mark.skipif(not LOG_J3.exists(), reason="thiếu log J3 mất WiFi")
def test_j3_mat_wifi_khop_ket_qua():
    du = doc_mqtt_log(LOG_J3.open())
    sc = next(s for s in gom_su_co(du.su_kien) if s.node == "J3")
    assert sc.nguyen_nhan == "OFFLINE" and _rel(du, sc.bat_dau) == 12.4
    ve = next(e for e in sc.su_kien if e.loai == "health" and e.du_lieu.get("status") != "OFFLINE")
    assert ve.du_lieu["status"] == "FALLBACK_AUTONOMOUS" and 41.5 <= _rel(du, ve.t) <= 42.5
    assert "ERR_BROKER_DISCONNECT" in sc.ma_loi()


@pytest.mark.skipif(not LOG_J2.exists(), reason="thiếu log nút khẩn J2")
def test_cli_viet_file_khong_lo_duong_dan_tuyet_doi(tmp_path):
    assert main(["--mqtt-log", str(LOG_J2), "--out", str(tmp_path)]) == 0
    tong = (tmp_path / "BAO_CAO_SU_CO.md").read_text()
    assert "su_co_01_J2.md" in tong and (tmp_path / "su_co_01_J2.md").exists()
    for p in tmp_path.glob("*.md"):
        assert str(Path.home()) not in p.read_text()


# ------------------------------------------------------------------ đường SQLite, DB tạo bằng chính db.py của API

def _nap_db_py():
    spec = importlib.util.spec_from_file_location("edgeflow_api_db", DB_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.skipif(not (LOG_J2.exists() and DB_PY.exists()), reason="thiếu log J2 hoặc db.py")
def test_duong_sqlite_ra_cung_ket_qua(tmp_path):
    db = _nap_db_py().DatabaseManager(str(tmp_path / "edgeflow.db"))
    try:
        for line in LOG_J2.open():
            t, topic, payload = line.split(" ", 2)
            d, p = json.loads(payload), topic.split("/")
            d.setdefault("timestamp_ms", int(float(t) * 1000))  # LWT không có giờ: API ghi giờ lúc nhận
            if p[2] == "signal_fault":  # như services/api/main.py
                d.update(node_id=p[3], category=p[4])
                db.record_fault_event(d, sync=True)
            elif p[2] == "health":
                db.record_health(d, sync=True)
            elif p[2] == "control" and p[4] == "ack":
                db.record_ack(d, sync=True)
            elif p[2] == "control" and p[4] == "command":
                db.record_command(d, sync=True)
    finally:
        db.stop_worker()
    du = doc_sqlite(tmp_path / "edgeflow.db")
    sc = next(s for s in gom_su_co(du.su_kien) if s.node == "J2")
    assert sc.nguyen_nhan == "ERR_SAFE_STOP_ENGAGED"
    assert sc.lenh_bi_tu_choi()["Safe-stop is engaged"] == 14
    assert sc.phuc_hoi_luc is not None and 25 <= sc.phuc_hoi_luc - sc.bat_dau <= 35
    assert main(["--db", str(tmp_path / "edgeflow.db"), "--out", str(tmp_path / "out")]) == 0
