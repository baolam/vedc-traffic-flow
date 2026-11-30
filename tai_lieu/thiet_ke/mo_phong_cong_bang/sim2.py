"""Single-node starvation probe: real controllers + ESP32 timing rules (min 5, max 60, Y3, AR2)."""
import json
import random
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import controllers as C  # noqa: E402

TOPO = json.loads((HERE / "tabletop_j1_j2_v1.json").read_text())
NODE = "J1"
NS, EW = "J1_PHASE_NS", "J1_PHASE_EW"
APPS = {NS: ["J1_N_IN", "J1_S_IN"], EW: ["J1_E_IN", "J1_W_IN"]}
SAT = 0.5          # veh/s discharged per approach while green
MIN_G, MAX_G, Y, AR = 5, 60, 3, 2


def run(ctrl, rates, horizon=1800, phantom=None, stalled=(), seed=1, extra_guard=None):
    rnd = random.Random(seed)
    phantom = phantom or {}
    queues = {a: deque() for ps in APPS.values() for a in ps}
    phase, state, t_state = NS, "G", 0.0
    pending = None
    green_since = 0.0
    red_start = {EW: 0.0, NS: None}
    max_red = {NS: 0.0, EW: 0.0}
    greens = {NS: [], EW: []}
    waits = {NS: [], EW: []}
    credit = {a: 0.0 for a in queues}
    for t in range(horizon):
        # arrivals (Poisson approx: Bernoulli per 0.1 s)
        for a, lam in rates.items():
            for _ in range(10):
                if rnd.random() < lam / 10:
                    queues[a].append(t)
        # discharge
        if state == "G":
            for a in APPS[phase]:
                if a in stalled:
                    continue
                credit[a] += SAT
                while credit[a] >= 1 and queues[a]:
                    credit[a] -= 1
                    waits[phase].append(t - queues[a].popleft())
                if not queues[a]:
                    credit[a] = 0.0
        # telemetry -> controller
        tel = {"node_id": NODE, "current_phase_id": phase, "timestamp": float(t),
               "signal_state": {"G": "GREEN", "Y": "YELLOW", "AR": "ALL_RED"}[state],
               "elapsed_green_s": float(t - green_since) if state == "G" else 0.0,
               "approaches": [{"approach_id": a, "queue_vehicles": max(0, len(q) + phantom.get(a, 0)),
                               "mean_speed_mps": 0.1 if (state == "G" and a in APPS[phase] and a not in stalled and q) else 0.0,
                               "occupancy_ratio": min(1.0, (len(q) + phantom.get(a, 0)) / 10),
                               "confidence": 0.0 if phantom.get(a, 0) < 0 else 0.9} for a, q in queues.items()]}
        cmd = ctrl.compute_command(NODE, tel, TOPO, {NODE: tel}, current_time_s=float(t))
        target = cmd["target_phase_id"] if cmd else phase
        if extra_guard:
            target = extra_guard(tel, target, t)
        # device FSM
        if state == "G":
            el = t - green_since
            if (target != phase and el >= MIN_G) or el >= MAX_G:
                greens[phase].append(el)
                pending = EW if phase == NS else NS
                state, t_state = "Y", t
                red_start[phase] = t
        elif state == "Y" and t - t_state >= Y:
            state, t_state = "AR", t
        elif state == "AR" and t - t_state >= AR:
            if red_start[pending] is not None:
                max_red[pending] = max(max_red[pending], t - red_start[pending])
            phase, state, green_since = pending, "G", t
    # phases still red at the end count too
    for p in (NS, EW):
        if p != phase and red_start[p] is not None:
            max_red[p] = max(max_red[p], horizon - red_start[p])
    left = {p: sum(len(queues[a]) for a in APPS[p]) for p in APPS}
    avg = lambda xs: sum(xs) / len(xs) if xs else 0
    p95 = lambda xs: sorted(xs)[int(0.95 * (len(xs) - 1))] if xs else 0
    return {"maxred_NS": max_red[NS], "maxred_EW": max_red[EW],
            "avg_green_NS": round(avg(greens[NS]), 1), "avg_green_EW": round(avg(greens[EW]), 1),
            "n_EW_green": len(greens[EW]), "p95_wait_EW": p95(waits[EW]), "p95_wait_NS": p95(waits[NS]),
            "left_NS": left[NS], "left_EW": left[EW]}


SCENARIOS = {
    "A_lech (NS 0.30, EW 0.05)": dict(rates={"J1_N_IN": .30, "J1_S_IN": .30, "J1_E_IN": .05, "J1_W_IN": .05}),
    "B_NS_qua_tai (NS 0.6 > bao hoa)": dict(rates={"J1_N_IN": .6, "J1_S_IN": .6, "J1_E_IN": .05, "J1_W_IN": .05}),
    "C_xe_ma (+4 xe gia o N)": dict(rates={"J1_N_IN": .1, "J1_S_IN": .1, "J1_E_IN": .1, "J1_W_IN": .1},
                                    phantom={"J1_N_IN": 4}),
    "D_lan_ket (N khong thoat)": dict(rates={"J1_N_IN": .1, "J1_S_IN": .1, "J1_E_IN": .1, "J1_W_IN": .1},
                                      stalled=("J1_N_IN",)),
    "E_1_xe_le_EW (EW 0.01)": dict(rates={"J1_N_IN": .3, "J1_S_IN": .3, "J1_E_IN": .01, "J1_W_IN": 0}),
}

if __name__ == "__main__":
    ctrls = {"edgeflow": lambda: C.EdgeFlowController(), "max_pressure": lambda: C.MaxPressureController(min_green_s=5),
             "fixed_time": lambda: C.FixedTimeController()}
    for name, sc in SCENARIOS.items():
        print("==", name)
        for cn, mk in ctrls.items():
            try:
                print(f"   {cn:13s}", run(mk(), **sc))
            except Exception as e:  # noqa: BLE001
                print(f"   {cn:13s} ERROR {e!r}")
