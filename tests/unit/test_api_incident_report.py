"""Incident report export (/api/v1/system/incident-report) and the measured-only /api/v1/system/reports."""
import io
import time
import zipfile

import pytest

try:
    from fastapi.testclient import TestClient
    import services.api.main as api_main
    from services.api.db import DatabaseManager
    client = TestClient(api_main.app)
    API_AVAILABLE = True
except Exception:  # noqa: BLE001 - optional dependencies
    API_AVAILABLE = False
    client = None

pytestmark = pytest.mark.skipif(not API_AVAILABLE, reason="FastAPI or TestClient dependencies unavailable")

T0_MS = int(time.time() * 1000) - 60_000  # within the 24 h fault window of /system/reports


@pytest.fixture
def tmp_db(tmp_path, monkeypatch):
    """Point the API at a throw-away DB so tests never touch data/edgeflow.db."""
    db = DatabaseManager(str(tmp_path / "edgeflow.db"))
    monkeypatch.setattr(api_main, "db", db)
    yield db
    db.stop_worker()


@pytest.fixture
def no_live_nodes():
    saved = dict(api_main.LIVE_STATE["nodes"])
    api_main.LIVE_STATE["nodes"].clear()
    yield api_main.LIVE_STATE["nodes"]
    api_main.LIVE_STATE["nodes"].clear()
    api_main.LIVE_STATE["nodes"].update(saved)


def _health(db, t_s, status, clearance="GREEN", node="J2"):
    db.record_health({"node_id": node, "service": "esp32_actuator", "status": status, "clearance": clearance,
                      "current_phase": f"{node}_PHASE_NS", "timestamp_ms": T0_MS + int(t_s * 1000)}, sync=True)


def _ack(db, t_s, status, reason="", node="J2"):
    db.record_ack({"command_id": f"c{t_s}", "node_id": node, "target_phase_id": f"{node}_PHASE_EW",
                   "status": status, "reason": reason, "timestamp_ms": T0_MS + int(t_s * 1000)}, sync=True)


def _seed_safe_stop(db):
    _health(db, 0, "HEALTHY")
    _ack(db, 1, "APPLIED")
    db.record_fault_event({"event_id": "e1", "node_id": "J2", "category": "emergency",
                           "fault_code": "ERR_SAFE_STOP_ENGAGED", "severity": "CRITICAL",
                           "reason": "Safe-stop emergency switch engaged by user",
                           "timestamp_ms": T0_MS + 10_000}, sync=True)
    _health(db, 10, "SAFE_STOP", "FLASHING_YELLOW")
    for t in (11, 12, 13):
        _ack(db, t, "REJECTED", "Safe-stop is engaged")
    _health(db, 20, "HEALTHY", "YELLOW")
    _health(db, 25, "HEALTHY", "GREEN")
    _ack(db, 31, "APPLIED")


def _unzip(resp):
    with zipfile.ZipFile(io.BytesIO(resp.content)) as z:
        return {name.split("/")[-1]: z.read(name).decode("utf-8") for name in z.namelist()}


def test_export_returns_one_page_per_incident(tmp_db):
    _seed_safe_stop(tmp_db)
    resp = client.get("/api/v1/system/incident-report")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/zip"
    assert 'filename="bao_cao_su_co_' in resp.headers["content-disposition"]
    pages = _unzip(resp)
    assert set(pages) == {"BAO_CAO_SU_CO.md", "su_co_01_J2.md"}
    page = pages["su_co_01_J2.md"]
    assert "ERR_SAFE_STOP_ENGAGED" in page
    assert "| Safe-stop is engaged | 3 |" in page
    assert "Thời gian từ lúc lỗi tới lúc phục hồi: **21,0 s**" in page  # fault at 10 s, command applied at 31 s


def test_export_time_window_without_data_says_so(tmp_db):
    _seed_safe_stop(tmp_db)
    resp = client.get("/api/v1/system/incident-report", params={"from_ms": T0_MS + 100_000, "to_ms": T0_MS + 200_000})
    assert resp.status_code == 200
    assert "không có dữ liệu" in _unzip(resp)["BAO_CAO_SU_CO.md"]


def test_export_rejects_inverted_window(tmp_db):
    resp = client.get("/api/v1/system/incident-report", params={"from_ms": 2, "to_ms": 1})
    assert resp.status_code == 400


def test_reports_without_telemetry_are_null_not_floor_values(tmp_db, no_live_nodes):
    body = client.get("/api/v1/system/reports").json()
    assert body["mean_network_wait_time_s"] is None
    assert body["total_throughput_veh_per_min"] is None
    assert body["total_throughput_veh_per_h"] is None
    assert "safety_compliance_rate_pct" not in body
    assert not any("100% safety" in log.get("message", "") for log in body["recent_system_logs"])


def test_reports_use_measured_values_and_real_fault_counts(tmp_db, no_live_nodes):
    _seed_safe_stop(tmp_db)
    no_live_nodes["J1"] = {"node_id": "J1", "status": "ONLINE",
                           "approaches": [{"queue_vehicles": 0.0, "flow_veh_per_s": 0.1}]}
    body = client.get("/api/v1/system/reports").json()
    assert body["mean_network_wait_time_s"] == 0.0          # was floored to 2.5
    assert body["total_throughput_veh_per_min"] == 6.0      # was floored to 45
    assert body["mean_network_wait_time_is_estimate"] is True
    assert body["signal_faults_24h"]["CRITICAL"] == 1
    assert body["signal_faults_24h"]["by_code"] == {"ERR_SAFE_STOP_ENGAGED": 1}
