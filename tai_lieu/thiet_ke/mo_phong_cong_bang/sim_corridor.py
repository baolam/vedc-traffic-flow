"""Two-node corridor J1 <-> J2 with a 20-vehicle link: spillback / gridlock probe.

Per node: device FSM (min 5, max 60, Y3, AR2, optional 15 s forced service), real controller,
optional FairnessGuard. Movements: J1_W_IN --EW green--> link EB -> J2_W_IN (80 %, 20 % exit);
J2_E_IN --EW green--> link WB -> J1_E_IN. A vehicle can only leave onto a full link if there is room.
"""
import json
import logging
import random
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import controllers as C  # noqa: E402
import repo_guard as fg  # noqa: E402

logging.disable(logging.WARNING)
TOPO = json.loads((HERE / "tabletop_j1_j2_v1.json").read_text())
SAT, LINK_CAP, TRAVEL = 0.5, 20, 6     # veh/s per approach, link capacity, link travel time (s)
NODES = ("J1", "J2")
APPS = {n: {f"{n}_PHASE_NS": [f"{n}_N_IN", f"{n}_S_IN"], f"{n}_PHASE_EW": [f"{n}_E_IN", f"{n}_W_IN"]} for n in NODES}
# approach -> (link name, downstream approach) for movements into the corridor
INTO_LINK = {"J1_W_IN": ("EB", "J2_W_IN"), "J2_E_IN": ("WB", "J1_E_IN")}


def run(make, rates, guard=False, forced=False, horizon=1800, seed=1):
    rnd = random.Random(seed)
    q = {a: deque() for n in NODES for ps in APPS[n].values() for a in ps}
    link = {"EB": deque(), "WB": deque()}            # (arrival time at downstream queue, birth time)
    credit = {a: 0.0 for a in q}
    ctrl = {n: make() for n in NODES}
    clock = {"t": 0.0}
    g = fg.FairnessGuard(TOPO, clock=lambda: clock["t"]) if guard else None
    dev = {n: {"phase": f"{n}_PHASE_NS", "state": "G", "ts": 0, "gs": 0, "pend": None,
               "forced_next": False, "forced": False} for n in NODES}
    done, waits, blocked_s = 0, [], 0
    for t in range(horizon):
        clock["t"] = float(t)
        for a, lam in rates.items():
            for _ in range(10):
                if rnd.random() < lam / 10:
                    q[a].append(t)
        for name, dst in (("EB", "J2_W_IN"), ("WB", "J1_E_IN")):
            while link[name] and link[name][0][0] <= t:
                q[dst].append(link[name].popleft()[1])
        for n in NODES:
            d = dev[n]
            if d["state"] == "G":
                for a in APPS[n][d["phase"]]:
                    credit[a] += SAT
                    while credit[a] >= 1 and q[a]:
                        if a in INTO_LINK and rnd.random() < 0.8:
                            name, dst = INTO_LINK[a]
                            if len(link[name]) + len(q[dst]) >= LINK_CAP:
                                blocked_s += 1
                                credit[a] = 0.0
                                break
                            credit[a] -= 1
                            link[name].append((t + TRAVEL, q[a].popleft()))
                        else:
                            credit[a] -= 1
                            waits.append(t - q[a].popleft())
                            done += 1
                    if not q[a]:
                        credit[a] = 0.0
        states = {}
        for n in NODES:
            d = dev[n]
            apps = []
            for ps in APPS[n].values():
                for a in ps:
                    moving = d["state"] == "G" and a in APPS[n][d["phase"]] and q[a]
                    occ = min(1.0, len(q[a]) / LINK_CAP) if a in ("J2_W_IN", "J1_E_IN") else min(1.0, len(q[a]) / 10)
                    apps.append({"approach_id": a, "queue_vehicles": float(len(q[a])), "flow_veh_per_s": 0.0,
                                 "mean_speed_mps": 0.1 if moving else 0.0, "occupancy_ratio": occ, "confidence": 0.9})
            states[n] = {"node_id": n, "current_phase_id": d["phase"], "signal_state":
                         {"G": "GREEN", "Y": "YELLOW", "AR": "ALL_RED"}[d["state"]], "approaches": apps,
                         "elapsed_green_s": float(t - d["gs"]) if d["state"] == "G" else 0.0}
            if g:
                states[n] = g.filter(n, states[n])
        for n in NODES:
            d = dev[n]
            cmd = ctrl[n].compute_command(n, states[n], TOPO, states, current_time_s=float(t))
            target = cmd["target_phase_id"] if cmd else d["phase"]
            if g:
                target = g.decide(n, states[n], target)
            other = [p for p in APPS[n] if p != d["phase"]][0]
            if d["state"] == "G":
                el = t - d["gs"]
                need = 15 if (forced and d["forced"]) else 5
                if el >= 60:
                    d.update(state="Y", ts=t, pend=other, forced_next=True)
                elif target != d["phase"] and el >= need:
                    d.update(state="Y", ts=t, pend=other, forced_next=False)
            elif d["state"] == "Y" and t - d["ts"] >= 3:
                d.update(state="AR", ts=t)
            elif d["state"] == "AR" and t - d["ts"] >= 2:
                d.update(state="G", phase=d["pend"], gs=t, forced=d["forced_next"])
    left = sum(len(x) for x in q.values()) + sum(len(x) for x in link.values())
    waits.sort()
    return {"done": done, "left": left, "p95_wait": waits[int(.95 * (len(waits) - 1))] if waits else 0,
            "blocked_s": blocked_s}


SCEN = {
    "can_bang": {a: .12 for n in NODES for ps in APPS[n].values() for a in ps},
    "hanh_lang_dong (W,E 0.3; NS 0.1)": {**{a: .1 for n in NODES for ps in APPS[n].values() for a in ps},
                                       "J1_W_IN": .3, "J2_E_IN": .3},
    "J2_NS_dong (J2 N,S 0.35)": {**{a: .1 for n in NODES for ps in APPS[n].values() for a in ps},
                               "J2_N_IN": .35, "J2_S_IN": .35, "J1_W_IN": .25},
}
if __name__ == "__main__":
    for name, rates in SCEN.items():
        print("==", name)
        for cn, mk in (("edgeflow", C.EdgeFlowController), ("max_pressure", lambda: C.MaxPressureController(min_green_s=5))):
            for label, kw in (("goc", {}), ("fw+guard", {"guard": True, "forced": True})):
                rs = [run(mk, rates, seed=s, **kw) for s in (1, 2, 3)]
                avg = {k: round(sum(r[k] for r in rs) / 3) for k in rs[0]}
                print(f"   {cn:12s} {label:9s}", avg)
