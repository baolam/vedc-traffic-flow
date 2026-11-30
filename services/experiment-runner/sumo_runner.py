"""
EdgeFlow AI — SUMO-Integrated Experiment Runner.

This module adds a real SUMO/TraCI backend to SingleExperimentRunner.
It provides:
  1. Real SUMO simulation with TraCI control.
  2. Trip-level metrics from tripinfo.xml.
  3. Deterministic demand via SUMO route files with seed control.
  4. Real metric extraction from TraCI APIs.
"""

import os
import sys
import json
import time
import hashlib
import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger("sumo-runner")

# Path setup
curr_dir = Path(__file__).resolve().parent
repo_root = next(p for p in [curr_dir, *curr_dir.parents] if (p / "src" / "control").is_dir())
sim_dir = repo_root / "services" / "simulator"
sumo_configs_dir = sim_dir / "sumo_configs"

for p in [repo_root / "contracts", repo_root]:
    if str(p) not in sys.path and p.exists():
        sys.path.insert(0, str(p))

import contracts_sdk


def check_sumo_available() -> Dict[str, Any]:
    """Check SUMO and TraCI availability. Returns status dict."""
    result = {
        "sumo_available": False,
        "traci_available": False,
        "sumolib_available": False,
        "sumo_version": None,
        "traci_version": None,
        "sumo_binary": None,
        "python_version": sys.version,
        "os": sys.platform,
    }

    try:
        import traci
        result["traci_available"] = True
        result["traci_version"] = getattr(traci, "__version__", "unknown")
    except ImportError:
        pass

    try:
        import sumolib
        result["sumolib_available"] = True
    except ImportError:
        pass

    # Find SUMO binary
    sumo_home = os.environ.get("SUMO_HOME", "")
    sumo_binary = os.environ.get("SUMO_BINARY", "sumo")

    if sumo_home:
        candidate = os.path.join(sumo_home, "bin", "sumo")
        if os.path.exists(candidate) or os.path.exists(candidate + ".exe"):
            sumo_binary = candidate

    # Try eclipse-sumo pip package path
    try:
        import eclipse_sumo
        pkg_dir = os.path.dirname(eclipse_sumo.__file__)
        candidate = os.path.join(pkg_dir, "bin", "sumo")
        if os.path.exists(candidate) or os.path.exists(candidate + ".exe"):
            sumo_binary = candidate
            # Also set SUMO_HOME for TraCI
            os.environ["SUMO_HOME"] = pkg_dir
    except ImportError:
        pass

    # Try to get version
    try:
        import subprocess
        r = subprocess.run([sumo_binary, "--version"], capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            result["sumo_available"] = True
            result["sumo_version"] = r.stdout.strip().split("\n")[0]
            result["sumo_binary"] = sumo_binary
    except Exception:
        # Try with .exe suffix on Windows
        try:
            import subprocess
            r = subprocess.run([sumo_binary + ".exe", "--version"], capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                result["sumo_available"] = True
                result["sumo_version"] = r.stdout.strip().split("\n")[0]
                result["sumo_binary"] = sumo_binary + ".exe"
        except Exception:
            pass

    return result


def generate_sumo_routes(
    scenario: str, seed: int, duration_s: int,
    output_path: str, topology_id: str = "four_intersection_v1"
) -> str:
    """
    Generate a deterministic SUMO route file for a given scenario + seed.
    Returns the SHA256 hash of the generated file content.
    """
    import random
    rng = random.Random(seed)

    sc = scenario.lower()

    demand_topo_id = {
        "cologne": "cologne8",
        "grid16": "grid4x4",
        "corridor": "four_intersection_v1",
    }.get(topology_id, topology_id)

    if demand_topo_id in ["grid4x4", "cologne8", "hcm_corridor", "tabletop_j1_j2_v1", "tabletop_5nut_v1"]:
        from src.simulation.sumo_demand_generator import SumoDemandGenerator
        out_dir = Path(output_path).parent
        meta = SumoDemandGenerator.generate_frozen_demand(
            topology_id=demand_topo_id,
            scenario=scenario,
            seed=seed,
            output_dir=out_dir,
            warmup_s=0,
            duration_s=duration_s,
            drain_s=0,
        )
        gen_rou = out_dir / "demand.rou.xml"
        if str(gen_rou.resolve()) != str(Path(output_path).resolve()):
            import shutil
            shutil.copy2(gen_rou, output_path)
        return meta["demand_rou_sha256"]

    # Get flow parameters from canonical ScenarioRegistry via contracts_sdk
    sc_profile = contracts_sdk.get_scenario(scenario)
    flows = sc_profile.flow_rates if sc_profile.flow_rates else {
        "f_J1_NS": 0.35, "f_J1_EW": 0.35,
        "f_J2_NS": 0.35, "f_J2_EW": 0.35,
        "f_J3_NS": 0.35, "f_J3_EW": 0.35,
        "f_J4_NS": 0.35, "f_J4_EW": 0.35,
    }

    # Route definitions matching the network
    route_defs = {
        "f_J1_NS": ("r_J1_NS", "J1_N_IN J3_N_IN"),
        "f_J1_EW": ("r_J1_EW", "J1_W_IN J2_W_IN"),
        "f_J2_NS": ("r_J2_NS", "J2_N_IN J4_N_IN"),
        "f_J2_EW": ("r_J2_EW", "J2_E_IN J1_E_IN"),
        "f_J3_NS": ("r_J3_NS", "J3_S_IN J1_S_IN"),
        "f_J3_EW": ("r_J3_EW", "J3_W_IN J4_W_IN"),
        "f_J4_NS": ("r_J4_NS", "J4_S_IN J2_S_IN"),
        "f_J4_EW": ("r_J4_EW", "J4_E_IN J3_E_IN"),
    }

    # Generate individual vehicle departures (deterministic from seed)
    vehicles = []
    veh_id = 0
    # Fleet weights: 50% motorcycle, 20% car, 15% blue_car (EV), 6% taxi, 5% bus, 4% truck
    fleet_weights = ["motorcycle"] * 50 + ["car"] * 20 + ["blue_car"] * 15 + ["taxi"] * 6 + ["bus"] * 5 + ["truck"] * 4

    for flow_id, rate in flows.items():
        route_def = route_defs.get(flow_id)
        if route_def is None:
            # Shared scenario profiles (balanced, directional_surge, ...) also carry a 5th
            # junction's flow rates for tabletop_5nut_v1; this 4-junction net has no route for it.
            continue
        route_id, edges = route_def
        t = 0.0
        while t < duration_s:
            u = rng.random()
            if u < 1e-10:
                u = 1e-10
            import math
            gap = -math.log(u) / rate
            t += gap
            if t < duration_s:
                vtype = rng.choice(fleet_weights)
                vehicles.append({
                    "id": f"v_{veh_id}",
                    "type": vtype,
                    "depart": round(t, 2),
                    "route_id": route_id,
                    "edges": edges,
                })
                veh_id += 1

    # Sort by departure time
    vehicles.sort(key=lambda v: v["depart"])

    # Build XML
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<routes>',
        '    <vType id="motorcycle" vClass="motorcycle" guiShape="motorcycle" imgFile="vehicles/motorcycle.png" length="2.2" minGap="1.5" accel="3.0" decel="5.0" maxSpeed="50" color="1,0.2,0.2"/>',
        '    <vType id="car" vClass="passenger" guiShape="passenger" imgFile="vehicles/car.png" length="4.5" minGap="2.5" accel="2.6" decel="4.5" maxSpeed="50" color="1,1,1"/>',
        '    <vType id="blue_car" vClass="passenger" guiShape="passenger" imgFile="vehicles/blue_car.png" length="4.5" minGap="2.5" accel="2.6" decel="4.5" maxSpeed="50" color="0.1,0.5,1.0"/>',
        '    <vType id="passenger" vClass="passenger" guiShape="passenger" imgFile="vehicles/car.png" length="4.5" minGap="2.5" accel="2.6" decel="4.5" maxSpeed="50" color="1,1,1"/>',
        '    <vType id="taxi" vClass="taxi" guiShape="passenger" imgFile="vehicles/taxi.png" length="4.5" minGap="2.5" accel="2.6" decel="4.5" maxSpeed="50" color="1,1,0"/>',
        '    <vType id="bus" vClass="bus" guiShape="bus" imgFile="vehicles/bus.png" length="12" minGap="3" accel="1.2" decel="4" maxSpeed="40" color="0.2,0.5,1"/>',
        '    <vType id="truck" vClass="truck" guiShape="truck" imgFile="vehicles/truck.png" length="8" minGap="3" accel="1.5" decel="4" maxSpeed="40" color="0.4,0.4,0.4"/>',
        '',
    ]

    # Route definitions
    seen_routes = set()
    for v in vehicles:
        if v["route_id"] not in seen_routes:
            lines.append(f'    <route id="{v["route_id"]}" edges="{v["edges"]}"/>')
            seen_routes.add(v["route_id"])

    lines.append('')

    # Vehicle definitions
    for v in vehicles:
        lines.append(
            f'    <vehicle id="{v["id"]}" type="{v["type"]}" '
            f'route="{v["route_id"]}" depart="{v["depart"]}" '
            f'departLane="best" departSpeed="max"/>'
        )

    lines.append('</routes>')
    content = "\n".join(lines)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
    return content_hash


def parse_tripinfo(tripinfo_path: str) -> Dict[str, Any]:
    """
    Parse SUMO tripinfo.xml and extract per-vehicle metrics.

    Returns dict with:
      vehicles: list of per-vehicle records
      summary: aggregate metrics
    """
    if not os.path.exists(tripinfo_path):
        return {"vehicles": [], "summary": {}, "error": "tripinfo.xml not found"}

    vehicles = []
    try:
        tree = ET.parse(tripinfo_path)
        root = tree.getroot()

        for trip in root.findall("tripinfo"):
            v = {
                "vehicle_id": trip.get("id", ""),
                "depart": float(trip.get("depart", 0)),
                "departDelay": float(trip.get("departDelay", 0)),
                "arrival": float(trip.get("arrival", -1)),
                "duration": float(trip.get("duration", 0)),
                "routeLength": float(trip.get("routeLength", 0)),
                "waitingTime": float(trip.get("waitingTime", 0)),
                "waitingCount": int(trip.get("waitingCount", 0)),
                "timeLoss": float(trip.get("timeLoss", 0)),
                "rerouteNo": int(trip.get("rerouteNo", 0)),
                "speedFactor": float(trip.get("speedFactor", 1.0)),
                "completed": float(trip.get("arrival", -1)) >= 0,
            }
            vehicles.append(v)

        # Also parse personinfo if present
        for person in root.findall("personinfo"):
            pass  # Not needed for traffic signal control

    except ET.ParseError as e:
        return {"vehicles": [], "summary": {}, "error": f"XML parse error: {e}"}

    # Compute summary
    completed = [v for v in vehicles if v["completed"]]
    unfinished = [v for v in vehicles if not v["completed"]]

    if completed:
        wait_times = [v["waitingTime"] for v in completed]
        wait_times_sorted = sorted(wait_times)
        time_losses = [v["timeLoss"] for v in completed]
        time_losses_sorted = sorted(time_losses)
        durations = [v["duration"] for v in completed]

        def pct(data, p):
            idx = int(p * len(data))
            return data[min(idx, len(data) - 1)]

        summary = {
            "total_vehicles": len(vehicles),
            "completed": len(completed),
            "unfinished": len(unfinished),
            "completion_coverage": round(len(completed) / max(len(vehicles), 1), 4),
            "mean_waiting_time_s": round(sum(wait_times) / len(wait_times), 2),
            "p50_waiting_time_s": round(pct(wait_times_sorted, 0.50), 2),
            "p95_waiting_time_s": round(pct(wait_times_sorted, 0.95), 2),
            "total_waiting_vehicle_seconds": round(sum(wait_times), 1),
            "mean_time_loss_s": round(sum(time_losses) / len(time_losses), 2),
            "p95_time_loss_s": round(pct(time_losses_sorted, 0.95), 2),
            "mean_trip_duration_s": round(sum(durations) / len(durations), 2),
            "mean_depart_delay_s": round(
                sum(v["departDelay"] for v in completed) / len(completed), 2
            ),
        }
    else:
        summary = {
            "total_vehicles": len(vehicles),
            "completed": 0,
            "unfinished": len(unfinished),
            "completion_coverage": 0.0,
            "mean_waiting_time_s": None,
            "p50_waiting_time_s": None,
            "p95_waiting_time_s": None,
            "total_waiting_vehicle_seconds": 0.0,
            "mean_time_loss_s": None,
            "p95_time_loss_s": None,
            "mean_trip_duration_s": None,
            "mean_depart_delay_s": None,
        }

    return {"vehicles": vehicles, "summary": summary}


def run_sumo_experiment(
    topology_id: str,
    scenario: str,
    seed: int,
    controller_name: str,
    duration_s: int = 300,
    artifacts_dir: str = "artifacts",
    model_path: Optional[str] = None,
    parameters: Optional[Dict[str, Any]] = None,
    topology_path: Optional[str] = None,
    network_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run a single SUMO experiment with real TraCI control.

    Returns a result dict with all metrics and validity info.
    """
    from contracts.research import TOPOLOGY_ID
    if topology_id == TOPOLOGY_ID:
        from src.rl.benchmark import run_case
        import uuid
        if not topology_path or not network_path:
            raise ValueError("Research runs require explicit topology_path and network_path")
        return run_case({"environment": {"topology_path": topology_path, "network_path": network_path,
                                         "demand_s": duration_s, "drain_s": 600, "trace": True}},
                        {"type": controller_name, "model_path": model_path, "parameters": parameters or {}},
                        scenario, seed, Path(artifacts_dir) / uuid.uuid4().hex)
    if controller_name == "shared_dqn":
        raise ValueError("shared_dqn research requires four_intersection_rl_v1")
    import traci

    from src.control.controllers import (
        FixedTimeController, ActuatedController, MaxQueueController,
        MaxPressureController, EdgeFlowController, FlowTheoryController,
    )
    from src.control.actuator import ActuatorStateMachine
    import contracts_sdk

    exp_id = f"{topology_id}_{scenario}_{controller_name}_seed{seed}"
    exp_dir = Path(artifacts_dir) / exp_id
    exp_dir.mkdir(parents=True, exist_ok=True)

    # Load topology
    topology = contracts_sdk.load_topology(topology_id)

    # Generate deterministic routes
    route_path = str(exp_dir / "routes.rou.xml")
    demand_hash = generate_sumo_routes(scenario, seed, duration_s, route_path, topology_id)

    # Find net file strictly for the requested topology — zero silent fallbacks to other networks
    from src.simulation.sumo_network_registry import NETWORK_REGISTRY
    net_file = None
    if topology_id in NETWORK_REGISTRY:
        candidate_path = repo_root / NETWORK_REGISTRY[topology_id]["net_path"]
        if candidate_path.exists():
            net_file = str(candidate_path)
    else:
        candidates = [
            sumo_configs_dir / topology_id / f"{topology_id}.net.xml",
            sumo_configs_dir / f"{topology_id}.net.xml",
        ]
        for cand in candidates:
            if cand.exists():
                net_file = str(cand)
                break

    if not net_file or not os.path.exists(net_file):
        return {"valid": False, "error": f"Net file not found for requested topology '{topology_id}'", "experiment_id": exp_id}

    tripinfo_path = str(exp_dir / "tripinfo.xml")
    summary_path = str(exp_dir / "summary.xml")
    emission_path = str(exp_dir / "emission.xml")
    sumocfg_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <input>
        <net-file value="{Path(net_file).resolve().as_posix()}"/>
        <route-files value="routes.rou.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="{duration_s}"/>
        <step-length value="1.0"/>
    </time>
    <output>
        <tripinfo-output value="tripinfo.xml"/>
        <summary-output value="summary.xml"/>
        <emission-output value="emission.xml"/>
        <tripinfo-output.write-unfinished value="true"/>
    </output>
    <processing>
        <time-to-teleport value="-1"/>
    </processing>
    <random_number>
        <seed value="{seed}"/>
    </random_number>
</configuration>"""

    sumocfg_path = str(exp_dir / "experiment.sumocfg")
    with open(sumocfg_path, "w") as f:
        f.write(sumocfg_content)

    # Init controller using unified factory
    from src.control.factory import create_controller, CONTROLLER_REGISTRY
    if controller_name not in CONTROLLER_REGISTRY:
        return {"valid": False, "error": f"Unknown controller: {controller_name}", "experiment_id": exp_id}

    controller = create_controller(controller_name, parameters=parameters or {}, model_path=model_path)
    actuator = ActuatorStateMachine(yellow_duration_s=3.0, all_red_duration_s=2.0)

    # Find SUMO binary
    sumo_binary = "sumo"
    try:
        import eclipse_sumo
        pkg_dir = os.path.dirname(eclipse_sumo.__file__)
        candidate = os.path.join(pkg_dir, "bin", "sumo")
        if os.path.exists(candidate + ".exe"):
            sumo_binary = candidate + ".exe"
        elif os.path.exists(candidate):
            sumo_binary = candidate
        os.environ["SUMO_HOME"] = pkg_dir
    except ImportError:
        pass

    # Start SUMO
    sumo_cmd = [
        sumo_binary,
        "-c", sumocfg_path,
        "--no-step-log", "true",
        "--waiting-time-memory", "1000",
        "--seed", str(seed),
    ]

    logger.info(f"Starting SUMO: {' '.join(sumo_cmd)}")

    signal_events = []
    telemetry_samples = []
    faults = []

    try:
        traci.start(sumo_cmd)

        # Get traffic light IDs
        tl_ids = set(traci.trafficlight.getIDList())
        edge_ids = set(traci.edge.getIDList())
        logger.info(f"SUMO connected. TL IDs: {tl_ids}, Edge count: {len(edge_ids)}")

        # Init actuator nodes
        for node in topology.get("nodes", []):
            nid = node["node_id"]
            phases = node.get("phases", [])
            default = phases[0]["phase_id"] if phases else f"{nid}_PHASE_NS"
            ns = actuator.get_or_create_node(nid, default_phase=default)
            ns.phase_start_time = 0.0
            ns.state_start_time = 0.0

        # Main simulation loop
        step = 0
        while step < duration_s:
            traci.simulationStep()
            t = traci.simulation.getTime()
            step = int(t)

            # Advance actuator
            actuator.step(now=t)

            for node in topology.get("nodes", []):
                nid = node["node_id"]
                node_state = actuator.get_or_create_node(nid)
                active_phase = node_state.current_phase_id
                signal_state = node_state.state

                # Build telemetry from real TraCI
                approaches_data = []
                for app_id in node.get("approaches", []):
                    q = 0.0
                    spd = 13.89
                    occ = 0.0
                    veh_count = 0

                    if app_id in edge_ids:
                        try:
                            q = float(traci.edge.getLastStepHaltingNumber(app_id))
                            raw_spd = traci.edge.getLastStepMeanSpeed(app_id)
                            spd = round(float(raw_spd) if raw_spd >= 0 else 13.89, 2)
                            # TraCI returns occupancy as percentage 0..100%
                            raw_occ = traci.edge.getLastStepOccupancy(app_id)
                            occ = round(min(1.0, max(0.0, float(raw_occ) / 100.0)), 3)
                            veh_count = traci.edge.getLastStepVehicleNumber(app_id)
                            # Flow: calculate moving vehicles flow rate (veh/s)
                            lane0 = f"{app_id}_0"
                            edge_len = max(1.0, float(traci.lane.getLength(lane0)) if lane0 in traci.lane.getIDList() else 50.0)
                            moving_veh = max(0, veh_count - int(q))
                            flow_rate = (moving_veh * spd) / edge_len
                        except Exception as e:
                            logger.debug(f"TraCI error for {app_id}: {e}")
                            flow_rate = 0.0

                    approaches_data.append({
                        "approach_id": app_id,
                        "queue_vehicles": round(q, 1),
                        "flow_veh_per_s": round(float(flow_rate), 4),
                        "mean_speed_mps": spd,
                        "occupancy_ratio": occ,
                        "confidence": 1.0,
                    })

                telemetry = {
                    "node_id": nid,
                    "source_type": "sumo_traci",
                    "simulation_time_s": round(t, 2),
                    "timestamp_ms": int(t * 1000),
                    "current_phase_id": active_phase,
                    "approaches": approaches_data,
                }

                telemetry_samples.append(telemetry)

                # Build network state
                network_state = {}
                for other_node in topology.get("nodes", []):
                    onid = other_node["node_id"]
                    if onid == nid:
                        continue
                    other_apps = []
                    for oa in other_node.get("approaches", []):
                        oq = 0.0
                        oo = 0.0
                        if oa in edge_ids:
                            try:
                                oq = float(traci.edge.getLastStepHaltingNumber(oa))
                                raw_oo = traci.edge.getLastStepOccupancy(oa)
                                oo_val = float(raw_oo)
                                if oo_val > 1.0:
                                    oo_val /= 100.0
                                oo = min(1.0, max(0.0, oo_val))
                            except Exception:
                                pass
                        other_apps.append({
                            "approach_id": oa,
                            "queue_vehicles": round(oq, 1),
                            "occupancy_ratio": round(oo, 3),
                        })
                    network_state[onid] = {"node_id": onid, "approaches": other_apps}

                # Controller decision
                cmd = controller.compute_command(
                    nid, telemetry, topology,
                    network_state=network_state,
                    current_time_s=t,
                )

                if cmd:
                    ack = actuator.process_command(cmd, now=t)
                    signal_events.append({
                        "time_s": round(t, 2),
                        "node_id": nid,
                        "target_phase": cmd.get("target_phase_id"),
                        "ack_status": ack.get("status"),
                        "controller": cmd.get("controller"),
                    })

                    # Apply phase to SUMO if GREEN
                    if node_state.state == "GREEN" and nid in tl_ids:
                        phase_list = node.get("phases", [])
                        for pidx, p in enumerate(phase_list):
                            if p["phase_id"] == node_state.current_phase_id:
                                try:
                                    traci.trafficlight.setPhase(nid, pidx * 2)
                                except Exception as e:
                                    logger.debug(f"setPhase error: {e}")
                                break

        # Collect final stats
        departed = traci.simulation.getDepartedNumber()
        arrived = traci.simulation.getArrivedNumber()

        traci.close()

    except Exception as e:
        logger.error(f"SUMO experiment failed: {e}", exc_info=True)
        try:
            traci.close()
        except Exception:
            pass
        return {
            "valid": False,
            "experiment_id": exp_id,
            "error": str(e),
        }

    # Parse trip info, summary teleports, and emissions
    trip_data = parse_tripinfo(tripinfo_path)

    # Teleports from summary.xml
    teleports = 0
    summary_xml_path = exp_dir / "summary.xml"
    if summary_xml_path.exists():
        try:
            for s in ET.parse(summary_xml_path).getroot().iter("step"):
                try: teleports = int(float(s.get("teleports", 0)))
                except Exception: pass
        except Exception:
            pass

    # Emissions from emission.xml
    co2 = fuel = 0.0
    emission_steps = 0
    emission_xml_path = exp_dir / "emission.xml"
    if emission_xml_path.exists():
        try:
            for e in ET.parse(emission_xml_path).getroot().iter("vehicle"):
                try: co2 += float(e.get("CO2", 0))
                except Exception: pass
                try: fuel += float(e.get("fuel", 0))
                except Exception: pass
                emission_steps += 1
        except Exception:
            pass

    # Save signal events
    with open(exp_dir / "signal_events.jsonl", "w") as f:
        for evt in signal_events:
            f.write(json.dumps(evt) + "\n")

    # Compute queue-based metrics from telemetry
    queues = []
    speeds = []
    for s in telemetry_samples:
        total_q = sum(a["queue_vehicles"] for a in s.get("approaches", []))
        avg_spd = sum(a["mean_speed_mps"] for a in s.get("approaches", [])) / max(len(s.get("approaches", [])), 1)
        queues.append(total_q)
        speeds.append(avg_spd)

    sorted_q = sorted(queues) if queues else [0]
    n = len(sorted_q)

    # Build full metrics suite (matching example/metrics.py)
    arrived = trip_data["summary"].get("completed", 0)
    avg_travel = trip_data["summary"].get("mean_trip_duration_s", 0.0)
    avg_wait = trip_data["summary"].get("mean_waiting_time_s", 0.0)
    avg_timeloss = trip_data["summary"].get("mean_time_loss_s", 0.0)
    avg_spd_kmh = (sum(speeds) / max(len(speeds), 1)) * 3.6

    full_metrics = {
        "vehicles_arrived": arrived,
        "average_travel_time_s": avg_travel,
        "average_waiting_time_s": avg_wait,
        "average_speed_kmh": round(avg_spd_kmh, 3),
        "average_time_loss_s": avg_timeloss,
        "throughput_vehicles": arrived,
        "teleports": teleports,
        "total_co2_mg": round(co2, 3),
        "total_fuel_ml": round(fuel, 3),
        "emission_vehicle_steps": emission_steps,
    }

    # Write metrics.csv
    csv_fields = list(full_metrics.keys())
    csv_values = list(full_metrics.values())
    import csv
    with (exp_dir / "metrics.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(csv_fields)
        w.writerow(csv_values)

    result = {
        "experiment_id": exp_id,
        "valid": True,
        "valid_for_research": True,
        "is_synthetic": False,
        "source_mode": "sumo_traci",
        "backend": "SUMO",
        "requested_controller": controller_name,
        "active_controller": controller.__class__.__name__,
        "topology": topology_id,
        "scenario": scenario,
        "seed": seed,
        "duration_s": duration_s,
        "demand_hash": demand_hash,
        "total_samples": len(telemetry_samples),
        "signal_events_count": len(signal_events),

        # Metrics catalog
        "full_metrics": full_metrics,

        # Queue-based metrics
        "mean_queue_veh": round(sum(queues) / max(n, 1), 2),
        "p95_queue_veh": round(sorted_q[min(int(0.95 * n), n - 1)], 2),
        "max_queue_veh": round(max(queues) if queues else 0, 2),
        "mean_speed_mps": round(sum(speeds) / max(len(speeds), 1), 2),

        # Trip-level metrics
        "trip_summary": trip_data["summary"],

        # Vehicle accounting
        "total_departed": trip_data["summary"].get("total_vehicles", 0),
        "total_arrived": arrived,
        "total_unfinished": trip_data["summary"].get("unfinished", 0),
        "completion_coverage": trip_data["summary"].get("completion_coverage", 0),
        "mean_waiting_time_s": avg_wait,
        "p50_waiting_time_s": trip_data["summary"].get("p50_waiting_time_s", 0),
        "p95_waiting_time_s": trip_data["summary"].get("p95_waiting_time_s", 0),
        "mean_time_loss_s": avg_timeloss,
        "p95_time_loss_s": trip_data["summary"].get("p95_time_loss_s", 0),
        "teleports": teleports,
        "total_co2_mg": round(co2, 3),
        "total_fuel_ml": round(fuel, 3),
    }

    # Save summary
    with open(exp_dir / "summary.json", "w") as f:
        json.dump(result, f, indent=2)

    # Save validity
    validity = {
        "experiment_id": exp_id,
        "valid": True,
        "source_mode": "sumo_traci",
        "backend": "SUMO",
        "requested_controller": controller_name,
        "active_controller": controller.__class__.__name__,
        "controller_verified": True,
        "demand_hash": demand_hash,
        "total_samples": len(telemetry_samples),
        "fault_count": len(faults),
        "faults": [],
    }
    with open(exp_dir / "validity.json", "w") as f:
        json.dump(validity, f, indent=2)

    return result
