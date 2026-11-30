#!/usr/bin/env python3
"""Báo cáo sự cố EdgeFlow AI từ mqtt.log của lượt diễn tập hoặc từ SQLite của API.

    python3 bao_cao_su_co.py --mqtt-log <mqtt.log> --out <thư mục>
    python3 bao_cao_su_co.py --db <edgeflow.db> [--tu "2026-11-20 09:00"] [--den ...] --out <thư mục>

Ra BAO_CAO_SU_CO.md (bảng tổng) và su_co_NN_<nút>.md (mỗi sự cố một trang).
Chỉ dùng thư viện chuẩn.
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gom_su_co import gom_su_co  # noqa: E402
from nguon_du_lieu import DuLieu, doc_mqtt_log, doc_sqlite  # noqa: E402
from viet_bao_cao import bao_cao_tong, ten_file, trang_su_co  # noqa: E402


def _gio_dia_phuong(s: Optional[str]) -> Optional[float]:
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).timestamp()
        except ValueError:
            continue
    raise SystemExit(f"Không hiểu mốc giờ '{s}'. Dùng dạng \"2026-11-20 09:00\" (giờ máy này).")


def _loc(du_lieu: DuLieu, tu: Optional[float], den: Optional[float]) -> DuLieu:
    ev = [e for e in du_lieu.su_kien if (tu is None or e.t >= tu) and (den is None or e.t <= den)]
    return DuLieu(ev, du_lieu.nguon, du_lieu.ghi_chu)


def duong_dan_nguon(nguon: Path, out: Path) -> str:
    """Đường dẫn tương đối tới nguồn; nếu phải đi ngược quá 3 cấp thì chỉ ghi <thư mục cha>/<tên file>
    để báo cáo không lộ đường dẫn tuyệt đối (tên người dùng trên máy)."""
    rel = os.path.relpath(nguon, out)
    if rel.count("..") > 3:
        return f"{nguon.parent.name}/{nguon.name}"
    return rel


def viet(du_lieu: DuLieu, nguon: Path, out: Path) -> List[Path]:
    out.mkdir(parents=True, exist_ok=True)
    for cu in out.glob("su_co_*.md"):  # bỏ trang của lần chạy trước để không lẫn
        cu.unlink()
    ev = du_lieu.su_kien
    t0, t_cuoi = ev[0].t, ev[-1].t
    tat_ca = gom_su_co(ev)
    files = []
    for i, sc in enumerate(tat_ca, 1):
        p = out / ten_file(i, sc)
        p.write_text(trang_su_co(i, sc, tat_ca, du_lieu, t0, t_cuoi), encoding="utf-8")
        files.append(p)
    tong = out / "BAO_CAO_SU_CO.md"
    tong.write_text(bao_cao_tong(tat_ca, du_lieu, duong_dan_nguon(nguon, out), t0, t_cuoi), encoding="utf-8")
    return [tong] + files


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    nguon = ap.add_mutually_exclusive_group(required=True)
    nguon.add_argument("--mqtt-log", type=Path, help="mqtt.log: mỗi dòng '<epoch giây> <topic> <JSON>'")
    nguon.add_argument("--db", type=Path, help="SQLite của API (mặc định của API: <repo>/data/edgeflow.db)")
    ap.add_argument("--tu", help="chỉ lấy dữ liệu từ mốc này (giờ máy này), ví dụ \"2026-11-20 09:00\"")
    ap.add_argument("--den", help="chỉ lấy dữ liệu tới mốc này")
    ap.add_argument("--out", type=Path, required=True, help="thư mục ghi báo cáo")
    a = ap.parse_args(argv)
    tu, den = _gio_dia_phuong(a.tu), _gio_dia_phuong(a.den)

    try:
        if a.mqtt_log:
            with open(a.mqtt_log, encoding="utf-8", errors="replace") as f:
                du_lieu = _loc(doc_mqtt_log(f), tu, den)
            src = a.mqtt_log
        else:
            du_lieu, src = doc_sqlite(a.db, tu, den), a.db
    except (OSError, ValueError) as ex:
        print(f"Lỗi đọc dữ liệu: {ex}", file=sys.stderr)
        return 2
    if not du_lieu.su_kien:
        print("Không có tin nào (sau khi lọc theo thời gian): không viết báo cáo.", file=sys.stderr)
        return 1
    files = viet(du_lieu, src.resolve(), a.out.resolve())
    print(f"{len(files) - 1} sự cố -> {files[0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
