"""Đọc sự kiện từ 2 nguồn: mqtt.log của lượt diễn tập và SQLite của API.

Cả hai đều ra cùng một dạng `SuKien`, để bước gom sự cố không cần biết nguồn.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

# timestamp_ms nhỏ hơn mốc này không phải giờ thật (thiết bị chưa đồng bộ giờ, chỉ có uptime)
MOC_EPOCH_MS = 1_000_000_000_000


@dataclass(frozen=True)
class SuKien:
    t: float                      # giây epoch dùng để sắp xếp
    node: str
    loai: str                     # fault | health | ack | command
    du_lieu: Dict[str, Any] = field(default_factory=dict)
    t_thiet_bi: Optional[float] = None   # giờ thiết bị ghi (timestamp_ms), nếu có


@dataclass(frozen=True)
class DuLieu:
    su_kien: List[SuKien]
    nguon: str                    # "mqtt.log" | "sqlite"
    ghi_chu: List[str]            # các giới hạn của nguồn, đưa nguyên vào báo cáo


def _ts_thiet_bi(payload: Dict[str, Any]) -> Optional[float]:
    ts = payload.get("timestamp_ms")
    if isinstance(ts, (int, float)) and ts >= MOC_EPOCH_MS:
        return ts / 1000.0
    return None


def _phan_loai_topic(topic: str) -> Optional[tuple]:
    """edgeflow/v1/<nhóm>/<node>[/...] -> (loại, node, category)."""
    p = topic.split("/")
    if len(p) < 4 or p[0] != "edgeflow":
        return None
    nhom, node = p[2], p[3]
    if nhom == "signal_fault":
        return ("fault", node, p[4] if len(p) > 4 else None)
    if nhom == "health":
        return ("health", node, None)
    if nhom == "control" and len(p) > 4 and p[4] in ("ack", "command"):
        return (p[4], node, None)
    return None


def doc_mqtt_log(dong: Iterable[str]) -> DuLieu:
    """Mỗi dòng `<epoch giây> <topic> <JSON>`; dòng hỏng bị bỏ qua và được đếm."""
    su_kien: List[SuKien] = []
    hong = 0
    for line in dong:
        parts = line.strip().split(" ", 2)
        if len(parts) < 3:
            hong += 1 if line.strip() else 0
            continue
        try:
            t, payload = float(parts[0]), json.loads(parts[2])
        except ValueError:
            hong += 1
            continue
        kieu = _phan_loai_topic(parts[1])
        if kieu is None or not isinstance(payload, dict):
            continue
        loai, node, category = kieu
        du_lieu = dict(payload)
        if category and "category" not in du_lieu:
            du_lieu["category"] = category
        su_kien.append(SuKien(t, node, loai, du_lieu, _ts_thiet_bi(payload)))
    ghi_chu = [
        "Thời điểm là lúc broker chuyển tin tới máy ghi log (giờ máy ghi), "
        "không phải lúc thiết bị phát hiện lỗi. Nếu hai mốc lệch nhau quá 2 s, báo cáo ghi thêm giờ thiết bị.",
    ]
    if hong:
        ghi_chu.append(f"Bỏ qua {hong} dòng log không đọc được.")
    return DuLieu(sorted(su_kien, key=lambda e: e.t), "mqtt.log", ghi_chu)


def _created_at(s: Optional[str]) -> Optional[float]:
    if not s:
        return None
    try:
        return datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None


# (bảng, loại, các cột đưa vào du_lieu)
_BANG = (
    ("signal_fault_events", "fault",
     ("event_id", "category", "fault_code", "severity", "current_phase", "target_phase", "clearance_state", "reason")),
    ("device_health_history", "health",
     ("service", "status", "current_phase", "clearance", "safe_stop", "uptime_s", "wifi_rssi_dbm")),
    ("control_acks_history", "ack", ("command_id", "target_phase_id", "status", "reason")),
    ("control_commands_history", "command", ("command_id", "target_phase_id", "controller")),
)


def doc_sqlite(duong_dan: Path, tu: Optional[float] = None, den: Optional[float] = None) -> DuLieu:
    """Đọc DB của API (services/api/db.py) ở chế độ chỉ đọc."""
    if not duong_dan.is_file():
        raise FileNotFoundError(f"Không thấy file DB: {duong_dan}")
    conn = sqlite3.connect(f"file:{duong_dan}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    su_kien: List[SuKien] = []
    thieu_bang: List[str] = []
    dung_created_at = 0
    try:
        co = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for bang, loai, cot in _BANG:
            if bang not in co:
                thieu_bang.append(bang)
                continue
            for r in conn.execute(f"SELECT * FROM {bang}"):  # tên bảng lấy từ hằng số ở trên
                ts = r["timestamp_ms"]
                t = ts / 1000.0 if ts and ts >= MOC_EPOCH_MS else None
                if t is None:
                    t = _created_at(r["created_at"])
                    dung_created_at += 1
                if t is None or (tu is not None and t < tu) or (den is not None and t > den):
                    continue
                du_lieu = {c: r[c] for c in cot if c in r.keys()}
                if loai == "health" and du_lieu.get("safe_stop") is not None:
                    du_lieu["safe_stop"] = bool(du_lieu["safe_stop"])
                su_kien.append(SuKien(t, r["node_id"], loai, du_lieu, t))
    finally:
        conn.close()
    ghi_chu = [
        "Thời điểm lấy theo cột timestamp_ms: lỗi, health và ACK là giờ thiết bị; lệnh là giờ graph-control; "
        "tin OFFLINE (LWT) không có giờ nên API ghi giờ lúc nhận. Các đồng hồ này có thể lệch nhau.",
    ]
    if dung_created_at:
        ghi_chu.append(f"{dung_created_at} dòng không có giờ thật (thiết bị chưa đồng bộ giờ), "
                       "dùng cột created_at (độ phân giải 1 s).")
    for b in thieu_bang:
        ghi_chu.append(f"DB không có bảng {b}: phần dữ liệu đó bị thiếu.")
    return DuLieu(sorted(su_kien, key=lambda e: e.t), "sqlite", ghi_chu)
