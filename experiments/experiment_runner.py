"""Reproducible Stage 4 Experiment Recorder & Runner (Semester 5 Scope Only).

Compares strictly two Semester 5 controllers on identical paired (network, route, seed):
  1. fixed_time:      Fixed 6-phase TLS program (NS_GREEN 35s -> NS_YELLOW 3s -> ALL_RED 2s
                      -> EW_GREEN 35s -> EW_YELLOW 3s -> ALL_RED 2s).
  2. adaptive_4agent: Exact Semester 5 4-agent pipeline (Monitoring -> Analysis -> Optimization
                      -> Supervisor) + GLIDE dynamic phase timing on the identical 6-phase TLS sequence.

Outputs per run directory `C:\\Traffic Project\\experiments\\runs\\<run_id>\\`:
  1. traffic_eval_step.csv
  2. agent_decisions.csv
  3. signal_phase_log.csv
  4. tripinfo.xml  (SUMO --tripinfo-output)
  5. summary.xml   (SUMO --summary-output)
  6. run_metadata.json (hashes, provenance, validation checks, aggregated KPIs)

Preserves all Stage 1-3 files and datasets untouched. Does NOT implement Semester 6 features.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import hashlib
import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BACKEND_DIR = Path(r"C:\Traffic Project\traffic-control-center\backend")
EXPERIMENTS_DIR = Path(r"C:\Traffic Project\experiments")
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(EXPERIMENTS_DIR) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS_DIR))

SUMO_HOME = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
TOOLS_DIR = os.path.join(SUMO_HOME, "tools")
if os.path.isdir(TOOLS_DIR) and TOOLS_DIR not in sys.path:
    sys.path.append(TOOLS_DIR)

import traci  # noqa: E402
import traci.constants as tc  # noqa: E402

from app.agents.signal_optimization_agent import SignalOptimizationAgent  # noqa: E402
from app.agents.supervisor_agent import SupervisorAgent  # noqa: E402
from app.agents.traffic_analysis_agent import TrafficAnalysisAgent  # noqa: E402
from app.agents.traffic_monitoring_agent import TrafficMonitoringAgent  # noqa: E402
from app.data_providers.schemas import (  # noqa: E402
    ApproachState,
    OverviewState,
    SignalHeadState,
    TrafficState,
    TrendData,
)
from scenario_generator import generate_scenario_route, sha256_file  # noqa: E402


NET_FILE = Path(r"C:\Traffic Project\config\junction_4way_sem5.net.xml")
SUMO_BIN = Path(r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe")
RUNS_DIR = EXPERIMENTS_DIR / "runs"

INCOMING_EDGES: Dict[str, str] = {
    "North (N-Bound)": "N_in",
    "South (S-Bound)": "S_in",
    "East (E-Bound)": "E_in",
    "West (W-Bound)": "W_in",
}
INCOMING_EDGE_SET = set(INCOMING_EDGES.values())

# Synchronized 6-Phase TLS Sequence (shared identically by fixed_time and adaptive_4agent)
BASE_NS_GREEN_S = 35.0
BASE_EW_GREEN_S = 35.0
YELLOW_DURATION_S = 3.0
ALL_RED_DURATION_S = 2.0

GLIDE_MIN_GREEN_S = 15
GLIDE_MAX_GREEN_S = 65
GLIDE_PLATOON_EXT_S = 4

# Scenario-calibrated fixed-time splits via constrained Webster (1958) minimization:
#   - 2 lanes/approach; unopposed SUMO steady-state discharge S_base = 2,940 veh/h (49 veh/60s)
#   - Permissive left-turn shared-lane impedance factor f_LT = 0.85 => S_eff = 2,500 veh/h
#   - Intergreen clearance = 3s Yellow + 2s All-Red per phase => L = 10s; g in [15, 65]s; C_min = 40s
#   - Constrained integer minimization of Webster delay over complete 3600s demand profiles:
#       * balanced   (q_crit = 600/600 veh/h, Y=0.480, C0=38.46s): 15s NS / 15s EW (C=40s)
#       * unequal    (q_crit = 900/300 veh/h, Y=0.480, C0=38.46s): 35s NS / 15s EW (C=60s)
#       * peak_surge (q_crit = 800/575 veh/h, Y=0.550, C0=44.44s): 20s NS / 15s EW (C=45s)
WEBSTER_FIXED_SPLITS: Dict[str, tuple[float, float]] = {
    "balanced": (15.0, 15.0),
    "unequal": (35.0, 15.0),
    "peak_surge": (20.0, 15.0),
}

NS_LINK_INDICES = {0, 1, 2, 3, 8, 9, 10, 11}
EW_LINK_INDICES = {4, 5, 6, 7, 12, 13, 14, 15}

STEP_COLUMNS = [
    "run_id",
    "scenario_id",
    "seed",
    "controller",
    "sim_time_s",
    "step_id",
    "active_vehicle_count",
    "incoming_north_count",
    "incoming_south_count",
    "incoming_east_count",
    "incoming_west_count",
    "north_avg_wait_s",
    "south_avg_wait_s",
    "east_avg_wait_s",
    "west_avg_wait_s",
    "halting_vehicle_count",
    "estimated_queue_length_m",
    "avg_speed_kmh",
    "avg_waiting_time_s",
    "max_waiting_time_s",
    "avg_time_loss_s",
    "density_veh_km",
    "avg_lane_occupancy_pct",
    "step_arrived_vehicles",
    "cumulative_throughput",
    "tls_phase_id",
    "tls_phase_label",
    "tls_ryg_state",
    "phase_remaining_s",
    "realized_green_s",
    "active_decision_id",
]

DECISION_COLUMNS = [
    "run_id",
    "scenario_id",
    "seed",
    "controller",
    "step_id",
    "sim_time_s",
    "decision_id",
    "mon_total_vehicles",
    "mon_avg_wait_s",
    "mon_exec_ms",
    "ana_busiest_direction",
    "ana_congestion_level",
    "ana_overall_avg_wait_s",
    "ana_exec_ms",
    "opt_target_approach",
    "opt_highest_score",
    "opt_ns_green_s",
    "opt_ew_green_s",
    "opt_exec_ms",
    "sup_decision",
    "sup_policy_bounds_ok",
    "sup_approved_ns_green_s",
    "sup_approved_ew_green_s",
    "executed_on_signal",
    "sup_exec_ms",
    "pipeline_total_exec_ms",
]

PHASE_LOG_COLUMNS = [
    "phase_seq",
    "run_id",
    "scenario_id",
    "seed",
    "controller",
    "tls_phase_id",
    "phase_label",
    "start_sim_time_s",
    "end_sim_time_s",
    "realized_duration_s",
    "adaptive_events_in_phase",
    "decision_id",
]


def _install_synchronized_6phase_program(
    tls_id: str,
    ns_green_s: float = BASE_NS_GREEN_S,
    ew_green_s: float = BASE_EW_GREEN_S,
    program_id: str = "sem5_eval_6phase",
) -> Dict[str, int]:
    """Installs identical 6-phase Green->Yellow->All-Red cycle in SUMO runtime memory."""
    logics = traci.trafficlight.getAllProgramLogics(tls_id)
    base_phases = list(logics[0].phases)
    phases_6 = [
        traci.trafficlight.Phase(float(ns_green_s), str(base_phases[0].state)),
        traci.trafficlight.Phase(YELLOW_DURATION_S, str(base_phases[1].state)),
        traci.trafficlight.Phase(ALL_RED_DURATION_S, "r" * len(base_phases[0].state)),
        traci.trafficlight.Phase(float(ew_green_s), str(base_phases[2].state)),
        traci.trafficlight.Phase(YELLOW_DURATION_S, str(base_phases[3].state)),
        traci.trafficlight.Phase(ALL_RED_DURATION_S, "r" * len(base_phases[2].state)),
    ]
    logic = traci.trafficlight.Logic(program_id, 0, 0, phases_6)
    traci.trafficlight.setProgramLogic(tls_id, logic)
    traci.trafficlight.setProgram(tls_id, program_id)
    return {
        "ns_green": 0,
        "ns_yellow": 1,
        "ns_all_red": 2,
        "ew_green": 3,
        "ew_yellow": 4,
        "ew_all_red": 5,
    }


def _phase_label(phase_id: int, phase_map: Dict[str, int]) -> str:
    if phase_id == phase_map["ns_green"]:
        return "NS_GREEN"
    if phase_id == phase_map["ns_yellow"]:
        return "NS_YELLOW"
    if phase_id == phase_map["ew_green"]:
        return "EW_GREEN"
    if phase_id == phase_map["ew_yellow"]:
        return "EW_YELLOW"
    if phase_id in (phase_map["ns_all_red"], phase_map["ew_all_red"]):
        return "ALL_RED"
    return f"PHASE_{phase_id}"


def _has_conflicting_green(ryg_state: str) -> bool:
    ns_g = any(ryg_state[i] in ("G", "g") for i in NS_LINK_INDICES if i < len(ryg_state))
    ew_g = any(ryg_state[i] in ("G", "g") for i in EW_LINK_INDICES if i < len(ryg_state))
    return ns_g and ew_g


def _parse_tripinfo(path: Path) -> Dict[str, Any]:
    root = ET.parse(path).getroot()
    durations: List[float] = []
    waits: List[float] = []
    losses: List[float] = []
    lengths: List[float] = []
    for elem in root.findall("tripinfo"):
        durations.append(float(elem.attrib["duration"]))
        waits.append(float(elem.attrib["waitingTime"]))
        losses.append(float(elem.attrib["timeLoss"]))
        lengths.append(float(elem.attrib["routeLength"]))
    n = len(durations)
    return {
        "completed_trips": n,
        "tripinfo_avg_travel_time_s": round(sum(durations) / n, 3) if n else 0.0,
        "tripinfo_avg_waiting_time_s": round(sum(waits) / n, 3) if n else 0.0,
        "tripinfo_avg_time_loss_s": round(sum(losses) / n, 3) if n else 0.0,
        "tripinfo_avg_route_length_m": round(sum(lengths) / n, 3) if n else 0.0,
    }


def _parse_summary(path: Path) -> Dict[str, Any]:
    root = ET.parse(path).getroot()
    steps = root.findall("step")
    if not steps:
        return {"summary_steps": 0, "teleports": 0}
    last = steps[-1]
    return {
        "summary_steps": len(steps),
        "final_sim_time_s": float(last.attrib.get("time", 0.0)),
        "total_loaded": int(last.attrib.get("loaded", 0)),
        "total_inserted": int(last.attrib.get("inserted", 0)),
        "final_running": int(last.attrib.get("running", 0)),
        "total_ended": int(last.attrib.get("ended", 0)),
        "teleports": int(last.attrib.get("teleports", 0)),
        "collisions": int(last.attrib.get("collisions", 0)),
    }


def _build_traffic_state_snapshot(
    sim_time_s: float,
    step_id: int,
    run_id: str,
    scenario_id: str,
    seed: int,
    total_incoming_km: float,
    edge_lengths_m: Dict[str, float],
    app_buckets: Dict[str, Dict[str, float]],
    halting_total: int,
    est_queue_m: float,
    avg_speed_kmh: float,
    avg_wait_s: float,
    cum_throughput: int,
    step_arrived: int,
    phase_id: int,
    phase_lbl: str,
    phase_start_s: float,
    phase_end_s: float,
    rem_s: int,
    decision_id: str,
) -> TrafficState:
    incoming_total = int(sum(b["count"] for b in app_buckets.values()))
    avg_density = round(incoming_total / total_incoming_km, 1) if (incoming_total > 0 and total_incoming_km > 0) else 0.0
    tp_vph = int(round((cum_throughput / sim_time_s) * 3600.0)) if sim_time_s > 0.0 else 0

    if avg_speed_kmh >= 35.0:
        los = "A"
    elif avg_speed_kmh >= 28.0:
        los = "B"
    elif avg_speed_kmh >= 20.0:
        los = "C"
    elif avg_speed_kmh >= 14.0:
        los = "D"
    elif avg_speed_kmh >= 8.0:
        los = "E"
    elif incoming_total > 0:
        los = "F"
    else:
        los = "A"

    cong = "Optimal" if est_queue_m < 15 else ("Moderate" if est_queue_m < 40 else "Congested")
    now_str = datetime.now().isoformat()

    approaches: List[ApproachState] = []
    for app_name, edge_id in INCOMING_EDGES.items():
        b = app_buckets[app_name]
        cnt = int(b["count"])
        elen = edge_lengths_m[edge_id]
        app_spd = round(b["speed_sum_kmh"] / cnt, 1) if cnt > 0 else 0.0
        app_wait = round(b["wait_sum_s"] / cnt, 2) if cnt > 0 else 0.0
        app_halt = int(b["halting"])
        # Keep exact Stage 2 SumoTrafficProvider queue_len scaling (halting * 5.0m) so agent thresholds are unchanged
        app_q_agent = round(app_halt * 5.0, 1)
        app_dens = round(cnt / (elen / 1000.0), 1) if cnt > 0 else 0.0
        app_stat = "Optimal" if app_q_agent < 10 else ("Moderate" if app_q_agent < 25 else "Congested")
        approaches.append(
            ApproachState(
                approach=app_name,
                vehicle_count=cnt,
                avg_speed=app_spd,
                avg_wait_s=app_wait,
                halting_count=app_halt,
                queue_len=app_q_agent,
                estimated_queue_len_m=app_q_agent,
                lane_length_m=round(elen, 1),
                density=app_dens,
                status=app_stat,
            )
        )

    ns_st = "GREEN" if phase_lbl == "NS_GREEN" else ("YELLOW" if phase_lbl == "NS_YELLOW" else "RED")
    ew_st = "GREEN" if phase_lbl == "EW_GREEN" else ("YELLOW" if phase_lbl == "EW_YELLOW" else "RED")
    signals = [
        SignalHeadState(signal_id="SIG-N1", direction="North", state=ns_st, phase_id=phase_id, phase_start_time=phase_start_s, phase_end_time=phase_end_s, remaining_time=rem_s, simulation_time=sim_time_s, decision_id=decision_id, timer_remaining=rem_s),
        SignalHeadState(signal_id="SIG-S1", direction="South", state=ns_st, phase_id=phase_id, phase_start_time=phase_start_s, phase_end_time=phase_end_s, remaining_time=rem_s, simulation_time=sim_time_s, decision_id=decision_id, timer_remaining=rem_s),
        SignalHeadState(signal_id="SIG-E1", direction="East", state=ew_st, phase_id=phase_id, phase_start_time=phase_start_s, phase_end_time=phase_end_s, remaining_time=rem_s, simulation_time=sim_time_s, decision_id=decision_id, timer_remaining=rem_s),
        SignalHeadState(signal_id="SIG-W1", direction="West", state=ew_st, phase_id=phase_id, phase_start_time=phase_start_s, phase_end_time=phase_end_s, remaining_time=rem_s, simulation_time=sim_time_s, decision_id=decision_id, timer_remaining=rem_s),
    ]

    overview = OverviewState(
        timestamp=now_str,
        source="sumo_simulation",
        confidence="exact",
        run_id=run_id,
        step_id=step_id,
        sim_time_s=round(sim_time_s, 2),
        scenario_id=scenario_id,
        seed=seed,
        total_vehicle_count=incoming_total,
        avg_speed_kmh=round(avg_speed_kmh, 1),
        avg_waiting_time_s=round(avg_wait_s, 2),
        halting_vehicle_count=halting_total,
        total_queue_length_m=round(halting_total * 5.0, 1),
        estimated_queue_length_m=round(est_queue_m, 1),
        avg_density_veh_km=avg_density,
        throughput_vph=tp_vph,
        step_arrived_vehicles=step_arrived,
        cumulative_throughput=cum_throughput,
        level_of_service=los,
        active_signals=4,
        ai_control_mode="Autonomous Adaptive",
        emergency_vehicle_count=0,
        current_congestion=cong,
        current_signal_phase=phase_lbl,
        signal_mode="paired_corridor",
    )

    return TrafficState(
        source_name="SUMO Simulation Engine (Stage 4 Evaluation)",
        source="sumo_simulation",
        confidence="exact",
        timestamp=now_str,
        overview=overview,
        approaches=approaches,
        signals=signals,
        trends=TrendData(timestamp=now_str, source="sumo_simulation", confidence="exact", window="15m"),
        hardware_status=[],
    )


def run_single_experiment(
    scenario_id: str,
    seed: int,
    controller: str,
    batch_tag: str = "pilot",
) -> Dict[str, Any]:
    """Executes one deterministic SUMO run for (scenario_id, seed, controller) and validates outputs."""
    if controller not in ("fixed_time", "webster_fixed", "adaptive_4agent"):
        raise ValueError(f"Invalid controller: {controller}")

    init_ns_s = BASE_NS_GREEN_S
    init_ew_s = BASE_EW_GREEN_S
    if controller == "webster_fixed":
        init_ns_s, init_ew_s = WEBSTER_FIXED_SPLITS[scenario_id]

    route_file = generate_scenario_route(scenario_id, seed)
    run_id = f"{batch_tag}__{scenario_id}__seed{seed}__{controller}"
    run_dir = RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    tripinfo_path = run_dir / "tripinfo.xml"
    summary_path = run_dir / "summary.xml"
    step_csv_path = run_dir / "traffic_eval_step.csv"
    decisions_csv_path = run_dir / "agent_decisions.csv"
    phase_csv_path = run_dir / "signal_phase_log.csv"
    metadata_path = run_dir / "run_metadata.json"

    net_hash = sha256_file(NET_FILE)
    route_hash = sha256_file(route_file)
    config_hash = hashlib.sha256(
        json.dumps(
            {
                "net_sha256": net_hash,
                "route_sha256": route_hash,
                "seed": seed,
                "scenario_id": scenario_id,
                "controller": controller,
                "init_ns_green_s": init_ns_s,
                "init_ew_green_s": init_ew_s,
                "step_length": 1.0,
                "yellow_s": YELLOW_DURATION_S,
                "all_red_s": ALL_RED_DURATION_S,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()

    # Instantiate unmodified Semester 5 four-agent pipeline when controller == adaptive_4agent
    mon_agent = TrafficMonitoringAgent() if controller == "adaptive_4agent" else None
    ana_agent = TrafficAnalysisAgent() if controller == "adaptive_4agent" else None
    opt_agent = SignalOptimizationAgent() if controller == "adaptive_4agent" else None
    sup_agent = SupervisorAgent() if controller == "adaptive_4agent" else None

    sumo_cmd = [
        str(SUMO_BIN),
        "--net-file",
        str(NET_FILE),
        "--route-files",
        str(route_file),
        "--seed",
        str(seed),
        "--step-length",
        "1.0",
        "--tripinfo-output",
        str(tripinfo_path),
        "--summary-output",
        str(summary_path),
        "--no-step-log",
        "true",
        "--duration-log.disable",
        "true",
        "--no-warnings",
        "true",
    ]

    veh_sub_vars = [
        tc.VAR_SPEED,
        tc.VAR_WAITING_TIME,
        tc.VAR_TIMELOSS,
        tc.VAR_LENGTH,
        tc.VAR_MINGAP,
        tc.VAR_ROAD_ID,
    ]
    edge_sub_vars = [tc.LAST_STEP_VEHICLE_NUMBER, tc.LAST_STEP_OCCUPANCY]

    step_rows: List[Dict[str, Any]] = []
    decision_rows: List[Dict[str, Any]] = []
    phase_rows: List[Dict[str, Any]] = []

    cumulative_departed = 0
    cumulative_throughput = 0
    last_active_count = 0
    conflict_green_steps = 0
    yellow_durations_observed: List[float] = []
    allred_durations_observed: List[float] = []

    wall_start = time.perf_counter()
    traci.start(sumo_cmd)
    try:
        tls_id = traci.trafficlight.getIDList()[0]
        phase_map = _install_synchronized_6phase_program(tls_id, ns_green_s=init_ns_s, ew_green_s=init_ew_s)

        edge_lengths_m: Dict[str, float] = {}
        for edge_id in INCOMING_EDGE_SET:
            edge_lengths_m[edge_id] = float(traci.lane.getLength(f"{edge_id}_0"))
            traci.edge.subscribe(edge_id, edge_sub_vars)
        total_incoming_km = sum(edge_lengths_m.values()) / 1000.0

        step_id = 0
        decision_seq = 0
        phase_seq = 0
        last_phase_id: Optional[int] = None
        phase_start_s = 0.0
        phase_events: List[str] = []
        last_completed_green_s: float = init_ns_s

        pending_ns_green = int(init_ns_s)
        pending_ew_green = int(init_ew_s)
        glide_ext_applied = False
        active_decision_id = controller if controller != "adaptive_4agent" else "DEC-INIT"

        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
            step_id += 1

            veh_subs = traci.vehicle.getAllSubscriptionResults() or {}
            for new_vid in traci.simulation.getDepartedIDList():
                traci.vehicle.subscribe(new_vid, veh_sub_vars)
                if new_vid not in veh_subs:
                    veh_subs[new_vid] = {
                        tc.VAR_SPEED: float(traci.vehicle.getSpeed(new_vid)),
                        tc.VAR_WAITING_TIME: float(traci.vehicle.getWaitingTime(new_vid)),
                        tc.VAR_TIMELOSS: float(traci.vehicle.getTimeLoss(new_vid)),
                        tc.VAR_LENGTH: float(traci.vehicle.getLength(new_vid)),
                        tc.VAR_MINGAP: float(traci.vehicle.getMinGap(new_vid)),
                        tc.VAR_ROAD_ID: str(traci.vehicle.getRoadID(new_vid)),
                    }
            edge_subs = traci.edge.getAllSubscriptionResults()

            sim_time_s = float(traci.simulation.getTime())
            active_count = len(veh_subs)
            last_active_count = active_count
            cumulative_departed += int(traci.simulation.getDepartedNumber())
            step_arrived = int(traci.simulation.getArrivedNumber())
            cumulative_throughput += step_arrived

            if cumulative_departed - active_count != cumulative_throughput:
                raise RuntimeError(
                    f"[{run_id}] Step {step_id} conservation failed: "
                    f"departed={cumulative_departed}, active={active_count}, arrived={cumulative_throughput}"
                )

            app_buckets: Dict[str, Dict[str, float]] = {
                name: {"count": 0, "speed_sum_kmh": 0.0, "wait_sum_s": 0.0, "halting": 0}
                for name in INCOMING_EDGES
            }
            edge_to_name = {v: k for k, v in INCOMING_EDGES.items()}

            halting_total = 0
            est_queue_m = 0.0
            speed_sum_mps = 0.0
            wait_sum_s = 0.0
            max_wait_s = 0.0
            loss_sum_s = 0.0

            for vdata in veh_subs.values():
                spd = float(vdata[tc.VAR_SPEED])
                wt = float(vdata[tc.VAR_WAITING_TIME])
                tl = float(vdata[tc.VAR_TIMELOSS])
                rd = str(vdata[tc.VAR_ROAD_ID])
                speed_sum_mps += spd
                wait_sum_s += wt
                if wt > max_wait_s:
                    max_wait_s = wt
                loss_sum_s += tl

                if rd in edge_to_name:
                    aname = edge_to_name[rd]
                    app_buckets[aname]["count"] += 1
                    app_buckets[aname]["speed_sum_kmh"] += max(0.0, spd * 3.6)
                    app_buckets[aname]["wait_sum_s"] += wt
                    if spd < 0.1:
                        app_buckets[aname]["halting"] += 1
                        halting_total += 1
                        est_queue_m += float(vdata[tc.VAR_LENGTH]) + float(vdata[tc.VAR_MINGAP])

            n_cnt = int(edge_subs["N_in"][tc.LAST_STEP_VEHICLE_NUMBER])
            s_cnt = int(edge_subs["S_in"][tc.LAST_STEP_VEHICLE_NUMBER])
            e_cnt = int(edge_subs["E_in"][tc.LAST_STEP_VEHICLE_NUMBER])
            w_cnt = int(edge_subs["W_in"][tc.LAST_STEP_VEHICLE_NUMBER])
            incoming_total = n_cnt + s_cnt + e_cnt + w_cnt

            def _app_wait(aname: str) -> float:
                c = app_buckets[aname]["count"]
                return round(app_buckets[aname]["wait_sum_s"] / c, 3) if c > 0 else 0.0

            n_wait = _app_wait("North (N-Bound)")
            s_wait = _app_wait("South (S-Bound)")
            e_wait = _app_wait("East (E-Bound)")
            w_wait = _app_wait("West (W-Bound)")

            avg_speed_kmh = (speed_sum_mps / active_count) * 3.6 if active_count > 0 else 0.0
            avg_wait_s = (wait_sum_s / active_count) if active_count > 0 else 0.0
            avg_loss_s = (loss_sum_s / active_count) if active_count > 0 else 0.0
            density_veh_km = (incoming_total / total_incoming_km) if total_incoming_km > 0 else 0.0
            occ_pct = (
                sum(float(edge_subs[eid][tc.LAST_STEP_OCCUPANCY]) * 100.0 for eid in INCOMING_EDGE_SET)
                / len(INCOMING_EDGE_SET)
            )

            phase_id = int(traci.trafficlight.getPhase(tls_id))
            ryg_state = str(traci.trafficlight.getRedYellowGreenState(tls_id))
            next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))
            if _has_conflicting_green(ryg_state):
                conflict_green_steps += 1

            phase_lbl = _phase_label(phase_id, phase_map)

            # Detect phase transition & record realized duration of completed phase
            if last_phase_id is None or phase_id != last_phase_id:
                if last_phase_id is not None:
                    prev_lbl = _phase_label(last_phase_id, phase_map)
                    realized_dur = round(max(0.0, sim_time_s - phase_start_s), 3)
                    phase_seq += 1
                    phase_rows.append(
                        {
                            "phase_seq": phase_seq,
                            "run_id": run_id,
                            "scenario_id": scenario_id,
                            "seed": seed,
                            "controller": controller,
                            "tls_phase_id": last_phase_id,
                            "phase_label": prev_lbl,
                            "start_sim_time_s": round(phase_start_s, 3),
                            "end_sim_time_s": round(sim_time_s, 3),
                            "realized_duration_s": realized_dur,
                            "adaptive_events_in_phase": ";".join(phase_events) if phase_events else "NONE",
                            "decision_id": active_decision_id,
                        }
                    )
                    if prev_lbl in ("NS_GREEN", "EW_GREEN"):
                        last_completed_green_s = realized_dur
                    elif prev_lbl in ("NS_YELLOW", "EW_YELLOW"):
                        yellow_durations_observed.append(realized_dur)
                    elif prev_lbl == "ALL_RED":
                        allred_durations_observed.append(realized_dur)

                phase_start_s = sim_time_s
                last_phase_id = phase_id
                phase_events = []
                glide_ext_applied = False

                if controller == "adaptive_4agent":
                    if phase_id == phase_map["ns_green"]:
                        init_ns = float(max(GLIDE_MIN_GREEN_S, min(GLIDE_MAX_GREEN_S, pending_ns_green)))
                        traci.trafficlight.setPhaseDuration(tls_id, init_ns)
                        next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))
                    elif phase_id == phase_map["ew_green"]:
                        init_ew = float(max(GLIDE_MIN_GREEN_S, min(GLIDE_MAX_GREEN_S, pending_ew_green)))
                        traci.trafficlight.setPhaseDuration(tls_id, init_ew)
                        next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))

            phase_rem_s = max(0.0, next_switch_s - sim_time_s)

            # Adaptive 4-agent decision evaluation every 3 simulation steps + GLIDE phase actuation
            if controller == "adaptive_4agent":
                if step_id % 3 == 1:
                    decision_seq += 1
                    active_decision_id = f"DEC-{scenario_id.upper()}-S{seed}-{decision_seq:04d}"
                    t_state = _build_traffic_state_snapshot(
                        sim_time_s=sim_time_s,
                        step_id=step_id,
                        run_id=run_id,
                        scenario_id=scenario_id,
                        seed=seed,
                        total_incoming_km=total_incoming_km,
                        edge_lengths_m=edge_lengths_m,
                        app_buckets=app_buckets,
                        halting_total=halting_total,
                        est_queue_m=est_queue_m,
                        avg_speed_kmh=avg_speed_kmh,
                        avg_wait_s=avg_wait_s,
                        cum_throughput=cumulative_throughput,
                        step_arrived=step_arrived,
                        phase_id=phase_id,
                        phase_lbl=phase_lbl,
                        phase_start_s=phase_start_s,
                        phase_end_s=next_switch_s,
                        rem_s=int(round(phase_rem_s)),
                        decision_id=active_decision_id,
                    )
                    pipe_t0 = time.perf_counter()
                    mon_res = mon_agent.process_state(t_state, active_decision_id)
                    ana_res = ana_agent.analyze_patterns(t_state, mon_res, active_decision_id)
                    opt_res = opt_agent.compute_timing_plan(ana_res, t_state, active_decision_id)
                    sup_res = sup_agent.evaluate_and_dispatch(opt_res, t_state, active_decision_id)
                    pipe_ms = round((time.perf_counter() - pipe_t0) * 1000.0, 3)

                    if sup_res["executed_on_hardware"]:
                        pending_ns_green = int(sup_res["approved_green_ns"])
                        pending_ew_green = int(sup_res["approved_green_ew"])

                    decision_rows.append(
                        {
                            "run_id": run_id,
                            "scenario_id": scenario_id,
                            "seed": seed,
                            "controller": controller,
                            "step_id": step_id,
                            "sim_time_s": round(sim_time_s, 3),
                            "decision_id": active_decision_id,
                            "mon_total_vehicles": mon_res["total_vehicles"],
                            "mon_avg_wait_s": mon_res["avg_waiting_time_s"],
                            "mon_exec_ms": mon_res["execution_time_ms"],
                            "ana_busiest_direction": ana_res["busiest_direction"],
                            "ana_congestion_level": ana_res["congestion_level"],
                            "ana_overall_avg_wait_s": ana_res["overall_avg_wait_s"],
                            "ana_exec_ms": ana_res["execution_time_ms"],
                            "opt_target_approach": opt_res["target_approach"],
                            "opt_highest_score": opt_res["highest_score"],
                            "opt_ns_green_s": opt_res["phase_durations"]["north_south_green"],
                            "opt_ew_green_s": opt_res["phase_durations"]["east_west_green"],
                            "opt_exec_ms": opt_res["execution_time_ms"],
                            "sup_decision": sup_res["decision"],
                            "sup_policy_bounds_ok": sup_res["policy_bounds_ok"],
                            "sup_approved_ns_green_s": sup_res["approved_green_ns"],
                            "sup_approved_ew_green_s": sup_res["approved_green_ew"],
                            "executed_on_signal": sup_res["executed_on_hardware"],
                            "sup_exec_ms": sup_res["execution_time_ms"],
                            "pipeline_total_exec_ms": pipe_ms,
                        }
                    )

                # GLIDE dynamic green adjustment (mirrors Stage 2 sumo_provider.py rules exactly)
                if phase_id in (phase_map["ns_green"], phase_map["ew_green"]):
                    elapsed_green = max(0.0, sim_time_s - phase_start_s)
                    current_rem = max(0, int(round(next_switch_s - sim_time_s)))
                    if phase_id == phase_map["ns_green"]:
                        active_veh = int(app_buckets["North (N-Bound)"]["count"] + app_buckets["South (S-Bound)"]["count"])
                        active_halt = int(app_buckets["North (N-Bound)"]["halting"] + app_buckets["South (S-Bound)"]["halting"])
                        opp_veh = int(app_buckets["East (E-Bound)"]["count"] + app_buckets["West (W-Bound)"]["count"])
                        opp_halt = int(app_buckets["East (E-Bound)"]["halting"] + app_buckets["West (W-Bound)"]["halting"])
                    else:
                        active_veh = int(app_buckets["East (E-Bound)"]["count"] + app_buckets["West (W-Bound)"]["count"])
                        active_halt = int(app_buckets["East (E-Bound)"]["halting"] + app_buckets["West (W-Bound)"]["halting"])
                        opp_veh = int(app_buckets["North (N-Bound)"]["count"] + app_buckets["South (S-Bound)"]["count"])
                        opp_halt = int(app_buckets["North (N-Bound)"]["halting"] + app_buckets["South (S-Bound)"]["halting"])

                    active_approaching = max(0, active_veh - active_halt)
                    needed_remaining = int(round(active_halt * 2.0 + active_approaching * 1.5 + 4))
                    min_rem = max(0, int(GLIDE_MIN_GREEN_S - elapsed_green))
                    max_rem = max(0, int(GLIDE_MAX_GREEN_S - elapsed_green))
                    needed_remaining = max(min_rem, min(max_rem, needed_remaining))

                    updated_rem: Optional[int] = None
                    if (active_approaching >= 2 or active_veh >= 3) and current_rem <= 8 and not glide_ext_applied:
                        if (elapsed_green + GLIDE_PLATOON_EXT_S) <= GLIDE_MAX_GREEN_S and opp_halt < 8:
                            updated_rem = current_rem + GLIDE_PLATOON_EXT_S
                            glide_ext_applied = True
                            phase_events.append(f"EXTEND+{GLIDE_PLATOON_EXT_S}@{int(sim_time_s)}")
                    elif active_veh == 0 and elapsed_green >= GLIDE_MIN_GREEN_S and (opp_veh > 0 or opp_halt > 0) and current_rem > 2:
                        updated_rem = 2
                        phase_events.append(f"GAP_OUT@{int(sim_time_s)}")
                    elif opp_halt >= 5 and elapsed_green >= GLIDE_MIN_GREEN_S and current_rem > 6:
                        target_cap = max(3, min(current_rem - 4, int(max(4, 16 - opp_halt * 2))))
                        if target_cap < current_rem:
                            updated_rem = target_cap
                            phase_events.append(f"OPP_TRUNC({target_cap})@{int(sim_time_s)}")
                    elif needed_remaining < current_rem - 2 and elapsed_green >= GLIDE_MIN_GREEN_S:
                        updated_rem = min(current_rem - 1, max(needed_remaining, current_rem - 5))
                        phase_events.append(f"RECALC({updated_rem})@{int(sim_time_s)}")

                    if updated_rem is not None:
                        traci.trafficlight.setPhaseDuration(tls_id, float(updated_rem))
                        next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))
                        phase_rem_s = max(0.0, next_switch_s - sim_time_s)

            step_rows.append(
                {
                    "run_id": run_id,
                    "scenario_id": scenario_id,
                    "seed": seed,
                    "controller": controller,
                    "sim_time_s": round(sim_time_s, 3),
                    "step_id": step_id,
                    "active_vehicle_count": active_count,
                    "incoming_north_count": n_cnt,
                    "incoming_south_count": s_cnt,
                    "incoming_east_count": e_cnt,
                    "incoming_west_count": w_cnt,
                    "north_avg_wait_s": n_wait,
                    "south_avg_wait_s": s_wait,
                    "east_avg_wait_s": e_wait,
                    "west_avg_wait_s": w_wait,
                    "halting_vehicle_count": halting_total,
                    "estimated_queue_length_m": round(est_queue_m, 3),
                    "avg_speed_kmh": round(avg_speed_kmh, 3),
                    "avg_waiting_time_s": round(avg_wait_s, 3),
                    "max_waiting_time_s": round(max_wait_s, 3),
                    "avg_time_loss_s": round(avg_loss_s, 3),
                    "density_veh_km": round(density_veh_km, 3),
                    "avg_lane_occupancy_pct": round(occ_pct, 3),
                    "step_arrived_vehicles": step_arrived,
                    "cumulative_throughput": cumulative_throughput,
                    "tls_phase_id": phase_id,
                    "tls_phase_label": phase_lbl,
                    "tls_ryg_state": ryg_state,
                    "phase_remaining_s": round(phase_rem_s, 3),
                    "realized_green_s": round(last_completed_green_s, 3),
                    "active_decision_id": active_decision_id,
                }
            )
    finally:
        traci.close()

    wall_elapsed_s = round(time.perf_counter() - wall_start, 3)

    # Write CSV artifacts
    with step_csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=STEP_COLUMNS)
        w.writeheader()
        w.writerows(step_rows)

    with decisions_csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=DECISION_COLUMNS)
        w.writeheader()
        w.writerows(decision_rows)

    with phase_csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PHASE_LOG_COLUMNS)
        w.writeheader()
        w.writerows(phase_rows)

    trip_stats = _parse_tripinfo(tripinfo_path)
    sum_stats = _parse_summary(summary_path)

    # Validation checks
    null_count = sum(
        1 for r in step_rows for k in STEP_COLUMNS if r.get(k) is None or r.get(k) == ""
    )
    step_ids = [r["step_id"] for r in step_rows]
    dup_steps = len(step_ids) - len(set(step_ids))
    conservation_ok = (cumulative_departed - last_active_count == cumulative_throughput) and (last_active_count == 0)
    yellow_ok = bool(yellow_durations_observed) and all(abs(d - YELLOW_DURATION_S) < 0.01 for d in yellow_durations_observed)
    allred_ok = bool(allred_durations_observed) and all(abs(d - ALL_RED_DURATION_S) < 0.01 for d in allred_durations_observed)
    mutual_excl_ok = (conflict_green_steps == 0)

    ns_greens = [r["realized_duration_s"] for r in phase_rows if r["phase_label"] == "NS_GREEN"]
    ew_greens = [r["realized_duration_s"] for r in phase_rows if r["phase_label"] == "EW_GREEN"]
    n_steps = len(step_rows)

    kpis = {
        "total_steps": n_steps,
        "final_sim_time_s": step_rows[-1]["sim_time_s"] if step_rows else 0.0,
        "total_departed_veh": cumulative_departed,
        "total_throughput_veh": cumulative_throughput,
        "tripinfo_completed_trips": trip_stats["completed_trips"],
        "tripinfo_avg_travel_time_s": trip_stats["tripinfo_avg_travel_time_s"],
        "tripinfo_avg_waiting_time_s": trip_stats["tripinfo_avg_waiting_time_s"],
        "tripinfo_avg_time_loss_s": trip_stats["tripinfo_avg_time_loss_s"],
        "step_mean_waiting_time_s": round(sum(r["avg_waiting_time_s"] for r in step_rows) / n_steps, 3),
        "step_mean_time_loss_s": round(sum(r["avg_time_loss_s"] for r in step_rows) / n_steps, 3),
        "step_mean_speed_kmh": round(sum(r["avg_speed_kmh"] for r in step_rows) / n_steps, 3),
        "step_mean_halting_count": round(sum(r["halting_vehicle_count"] for r in step_rows) / n_steps, 3),
        "step_mean_est_queue_length_m": round(sum(r["estimated_queue_length_m"] for r in step_rows) / n_steps, 3),
        "per_approach_mean_wait_s": {
            "north": round(sum(r["north_avg_wait_s"] for r in step_rows) / n_steps, 3),
            "south": round(sum(r["south_avg_wait_s"] for r in step_rows) / n_steps, 3),
            "east": round(sum(r["east_avg_wait_s"] for r in step_rows) / n_steps, 3),
            "west": round(sum(r["west_avg_wait_s"] for r in step_rows) / n_steps, 3),
        },
        "mean_realized_green_ns_s": round(sum(ns_greens) / len(ns_greens), 3) if ns_greens else 0.0,
        "mean_realized_green_ew_s": round(sum(ew_greens) / len(ew_greens), 3) if ew_greens else 0.0,
        "completed_phase_count": len(phase_rows),
        "agent_decision_count": len(decision_rows),
    }

    metadata = {
        "run_id": run_id,
        "batch_tag": batch_tag,
        "scenario_id": scenario_id,
        "seed": seed,
        "controller": controller,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "wall_elapsed_s": wall_elapsed_s,
        "fairness_config": {
            "network_file": str(NET_FILE),
            "network_sha256": net_hash,
            "route_file": str(route_file),
            "route_sha256": route_hash,
            "config_hash": config_hash,
            "step_length_s": 1.0,
            "tls_program": "sem5_eval_6phase (NS_GREEN -> NS_YELLOW 3s -> ALL_RED 2s -> EW_GREEN -> EW_YELLOW 3s -> ALL_RED 2s)",
            "stopping_policy": "getMinExpectedNumber() > 0 (all trips completed)",
            "vehicle_class": "DEFAULT_PASSENGER_ONLY",
        },
        "queue_metric_definition": (
            "estimated_queue_length_m is the aggregate spacing sum (length + minGap) of halted "
            "incoming vehicles (speed < 0.1 m/s); it is an estimate, NOT a physical inductive-loop length."
        ),
        "validation": {
            "null_values": null_count,
            "duplicate_steps": dup_steps,
            "conservation_passed": conservation_ok,
            "mutual_exclusion_passed": mutual_excl_ok,
            "conflict_green_steps": conflict_green_steps,
            "yellow_3s_verified": yellow_ok,
            "allred_2s_verified": allred_ok,
            "teleports": sum_stats["teleports"],
            "collisions": sum_stats["collisions"],
        },
        "summary_output_stats": sum_stats,
        "tripinfo_output_stats": trip_stats,
        "kpis": kpis,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    if null_count > 0 or dup_steps > 0 or not conservation_ok or not mutual_excl_ok or not yellow_ok or not allred_ok:
        raise RuntimeError(f"Validation failed for {run_id}: {metadata['validation']}")

    print(
        f"[RUN PASS] {run_id} | trips={trip_stats['completed_trips']} | "
        f"trip_wait={trip_stats['tripinfo_avg_waiting_time_s']:.2f}s | "
        f"travel={trip_stats['tripinfo_avg_travel_time_s']:.2f}s | "
        f"loss={trip_stats['tripinfo_avg_time_loss_s']:.2f}s | "
        f"teleports={sum_stats['teleports']} | wall={wall_elapsed_s:.2f}s"
    )
    return metadata


def run_batch(
    scenarios: List[str],
    seeds: List[int],
    batch_tag: str,
    controllers: Optional[List[str]] = None,
    workers: int = 1,
) -> Path:
    ctrl_list = controllers or ["fixed_time", "adaptive_4agent"]
    # Pre-generate all paired routes deterministically before parallel SUMO execution
    for sc in scenarios:
        for sd in seeds:
            generate_scenario_route(sc, sd)

    tasks = [(sc, sd, ctrl) for sc in scenarios for sd in seeds for ctrl in ctrl_list]
    results_map: Dict[tuple, Dict[str, Any]] = {}

    if workers <= 1:
        for sc, sd, ctrl in tasks:
            results_map[(sc, sd, ctrl)] = run_single_experiment(sc, sd, ctrl, batch_tag=batch_tag)
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            fut_map = {
                pool.submit(run_single_experiment, sc, sd, ctrl, batch_tag): (sc, sd, ctrl)
                for sc, sd, ctrl in tasks
            }
            for fut in as_completed(fut_map):
                key = fut_map[fut]
                results_map[key] = fut.result()

    ordered_results = [results_map[k] for k in tasks]
    manifest_path = EXPERIMENTS_DIR / f"{batch_tag}_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "batch_tag": batch_tag,
                "scenarios": scenarios,
                "seeds": seeds,
                "controllers": ctrl_list,
                "run_ids": [r["run_id"] for r in ordered_results],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Batch '{batch_tag}' complete ({len(ordered_results)} runs). Manifest: {manifest_path}")
    return manifest_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stage 4 Paired SUMO Experiment Runner")
    parser.add_argument("--scenarios", nargs="+", default=["balanced"])
    parser.add_argument("--seeds", nargs="+", type=int, default=[42, 43])
    parser.add_argument(
        "--controllers",
        nargs="+",
        default=["fixed_time", "adaptive_4agent"],
        choices=["fixed_time", "webster_fixed", "adaptive_4agent"],
    )
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--batch-tag", default="pilot")
    args = parser.parse_args()
    run_batch(args.scenarios, args.seeds, args.batch_tag, controllers=args.controllers, workers=args.workers)
