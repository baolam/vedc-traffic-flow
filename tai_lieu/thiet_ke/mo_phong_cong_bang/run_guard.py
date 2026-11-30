import sim, controllers as C
from fairness_guard import FairnessGuard

def guarded(mk):
    g = FairnessGuard(sim.APPS)
    inner = mk()
    class W:
        def compute_command(self, node, tel, topo, ns, current_time_s=None):
            f = g.filter(tel, current_time_s)
            cmd = inner.compute_command(node, f, topo, {node: f}, current_time_s=current_time_s)
            if cmd: cmd = dict(cmd, target_phase_id=g.decide(f, cmd["target_phase_id"], current_time_s))
            return cmd
    return W(), g

for name, sc in sim.SCENARIOS.items():
    print("==", name)
    for cn, mk in {"edgeflow": C.EdgeFlowController, "max_pressure": lambda: C.MaxPressureController(min_green_s=5)}.items():
        base = sim.run(mk(), **sc)
        w, g = guarded(mk)
        r = sim.run(w, **sc)
        keys = ["maxred_EW","avg_green_EW","p95_wait_EW","p95_wait_NS","left_NS","left_EW"]
        print(f"   {cn:12s} goc   ", {k: base[k] for k in keys})
        print(f"   {cn:12s} +guard", {k: r[k] for k in keys}, "| su kien:", len(g.events), (g.events[:2] if g.events else ""))
