"""Kiểm bo_tri_5nut.py so với code bản in (in_sa_ban/_nguon) và topology tabletop_5nut_v1.

Chạy (từ thư mục này, Python hệ thống, không cần thư viện ngoài):
  python3 kiem_bo_tri_5nut.py          # exit 0 nếu mọi mục ĐẠT
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VEDC = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(VEDC / "in_sa_ban" / "_nguon"))
import bo_tri_5nut as B  # noqa: E402
import hinh_hoc as G  # noqa: E402
import ve_tam_5nut as V5  # noqa: E402

TOPOLOGY = VEDC / "vedc-traffic-flow" / "contracts" / "topology" / "tabletop_5nut_v1.json"
TOL = 1e-6
LABEL_OVERLAP_OK = 2.0     # module đèn được phép đè mép khung nhãn "Jn" in trên bạt tối đa 2 mm


def _close(a, b) -> bool:
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(_close(x, y) for x, y in zip(a, b))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(float(a) - float(b)) <= TOL


def _hit(a, b, slack: float = 0.0) -> bool:
    return a[0] < b[2] - slack and b[0] < a[2] - slack and a[1] < b[3] - slack and b[1] < a[3] - slack


def _overlap(a, b) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) and max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def checks() -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []

    def same(item: str, mine, theirs) -> None:
        out.append((item, _close(mine, theirs), f"Blender={mine} · bản in={theirs}"))

    # --- 1. số chép từ code bản in
    same("Khổ bạt (mm)", (B.SHEET_W, B.SHEET_H), (V5.SHEET_W, V5.SHEET_H))
    same("Mép bạt", (B.XL, B.XR, B.YB, B.YT), (V5.XL, V5.XR, V5.YB, V5.YT))
    out.append(("Danh sách nút", B.NODES == V5.NODES, f"{B.NODES}"))
    for n in B.NODES:
        same(f"Tâm {n}", B.JUNCTIONS[n], V5.WORLD[n])
        same(f"Hướng cục bộ {n}", (B.INWARD_X[n], B.INWARD_Y[n]), (V5.INWARD_X[n], V5.INWARD_Y[n]))
    same("Nửa bề rộng đường", B.ROAD_HALF, G.ROAD_HALF)
    same("Bề rộng làn", B.LANE_W, G.LANE_W)
    same("Mép ngoài vỉa hè", B.EDGE, G.EDGE)
    same("Vạch dừng cách tâm", B.STOP_DIST, G.STOP_DIST)
    same("Khu dân cư", B.RES, V5.RES)
    same("Bãi đỗ xe", B.LOT, V5.LOT_WORLD)
    same("Ô đỗ", (B.STALL_W, B.STALL_D), (V5.STALL_W, V5.STALL_D))
    same("Đường chính", [r[:4] for r in B.ROADS], [r[:4] for r in V5.ROADS])
    out.append(("Pi đặt ở nút", B.PI_NODE == V5.PI_NODE, B.PI_NODE))
    for n in B.NODES:
        same(f"Đế ESP32 {n}", B.eb_rect_world(n), V5.rect_world(n, G.eb_rect()))
        same(f"ESP32 {n}", B.esp_rect_world(n), V5.rect_world(n, G.esp32_rect()))
        cx, cy = V5.to_world(n, G.LABEL_U, G.LABEL_V)
        same(f"Nhãn {n}", B.label_rect_world(n), (cx - 32, cy - 20, cx + 32, cy + 20))
    same("Pi 5", B.pi_rect_world(), V5.rect_world(V5.PI_NODE, G.pi_rect()))
    for key, (rect, nodes) in B.POWER_PADS.items():
        name, r, nn = next(p for p in V5.POWER_PADS if p[2] == nodes)
        same(f"Ô {name}", rect, r)

    # --- 2. topology
    topo = json.loads(TOPOLOGY.read_text(encoding="utf-8"))
    tn = {n["node_id"]: n for n in topo["nodes"]}
    out.append(("Topology có đúng 5 nút", sorted(tn) == list(B.NODES), str(sorted(tn))))
    for n in B.NODES:
        same(f"Topology {n} = tâm + gốc lệch", B.world_to_topo(*B.JUNCTIONS[n]), (tn[n]["x"], tn[n]["y"]))
        ids = sorted(B.approach_id(n, a) for a in "NSEW")
        out.append((f"Approach ID {n}", ids == sorted(tn[n]["approaches"]), ", ".join(ids)))
        for ph in tn[n]["phases"]:
            axis = ph["phase_id"].rsplit("_", 1)[-1]
            ok = all(B.FACE_AXIS[a.split("_")[1]] == axis for a in ph["approaches"])
            out.append((f"Pha {ph['phase_id']}", ok, ", ".join(ph["approaches"])))
        for ph in tn[n]["phases"]:
            for mv in ph["movements"]:
                if mv.get("to_node"):  # xe rời n theo hướng ngược phía đến, sang đúng nút kề
                    appr = mv["to_approach"].split("_")[1]
                    out.append((f"{mv['from_approach']} → {mv['to_approach']}",
                                B.neighbour(mv["to_node"], appr) == n, f"neighbour={B.neighbour(mv['to_node'], appr)}"))

    # --- 3. hình học cảnh 3D
    roads = B.road_rects()
    pads = [r for _, r in V5.pads_world()]
    for n in B.NODES:
        for a in "NSEW":
            pts = B.roi_rect(n, a)
            r = (pts[0][0], pts[0][1], pts[2][0], pts[2][1])
            on_road = any(r[0] >= q[0] - TOL and r[2] <= q[2] + TOL and r[1] >= q[1] - TOL and r[3] <= q[3] + TOL
                          for q in roads)
            out.append((f"ROI {B.approach_id(n, a)} nằm trên đường, dài {max(r[2]-r[0], r[3]-r[1]):.0f} mm",
                        on_road and max(r[2] - r[0], r[3] - r[1]) >= 150, f"{tuple(round(v) for v in r)}"))
            lr = B.light_rect(n, a)
            clash = [i for i, p in enumerate(pads) if _hit(lr, p)]
            on_road = [q for q in roads if _hit(lr, q)]
            inside = B.XL + 20 <= lr[0] and lr[2] <= B.XR - 20 and B.YB + 20 <= lr[1] and lr[3] <= B.YT - 20
            lab = max(_overlap(lr, B.label_rect_world(m)) for m in B.NODES)
            lab_w = 0.0
            for m in B.NODES:
                lb = B.label_rect_world(m)
                if _hit(lr, lb):
                    lab_w = max(lab_w, min(min(lr[2], lb[2]) - max(lr[0], lb[0]), min(lr[3], lb[3]) - max(lr[1], lb[1])))
            ok = not clash and not on_road and inside and not _hit(lr, B.RES) and lab_w <= LABEL_OVERLAP_OK
            out.append((f"Module đèn {n}·{a} trên cỏ", ok,
                        f"chồng ô={clash or 'không'}, đè nhãn {lab_w:.1f} mm" if lab else "không chồng"))
        bx, by = B.button_xy(n)
        h = B.BUTTON / 2
        br = (bx - h, by - h, bx + h, by + h)
        out.append((f"Nút dừng khẩn {n}", not any(_hit(br, q) for q in roads) and not any(_hit(br, p) for p in pads),
                    f"({bx:.0f}, {by:.0f})"))
    for x, y in B.stall_centres():
        out.append((f"Ô đỗ ({x:.0f}, {y:.0f}) trong bãi", B.LOT[0] < x < B.LOT[2] and B.LOT[1] < y < B.LOT[3], ""))
    for node, appr, dist in B.CARS:
        x, y, yaw = B.car_pose(node, appr, dist)
        half = (B.CAR_L / 2, B.CAR_W / 2) if B.APPROACHES[appr][1] == 0 else (B.CAR_W / 2, B.CAR_L / 2)
        r = (x - half[0], y - half[1], x + half[0], y + half[1])
        ok = any(r[0] >= q[0] and r[2] <= q[2] and r[1] >= q[1] and r[3] <= q[3] for q in roads)
        out.append((f"Xe {node}·{appr}·{dist} trên đường", ok, f"({x:.0f}, {y:.0f})"))
    return out


def main() -> int:
    res = checks()
    bad = [c for c in res if not c[1]]
    for item, ok, val in res:
        if not ok or "-v" in sys.argv:
            print(f"{'ĐẠT' if ok else 'LỖI'}  {item}: {val}")
    print(f"{len(res) - len(bad)}/{len(res)} mục ĐẠT")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
