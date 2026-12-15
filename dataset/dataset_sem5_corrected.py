"""Corrected Semester 5 baseline traffic dataset collector (remediation Stage 1).

Runs the non-destructive 4-way SUMO validation scenario
(`config/junction_4way_sem5.sumocfg`) via headless TraCI and exports a
25-column CSV with explicit physical units, real waiting times, real vehicle
counts, actual arrival throughput, and scenario/seed/run provenance.

Preserves original Semester 5 datasets (`traffic_dataset.csv`,
`traffic_dataset_v2.csv`) and collection scripts (`datasetv1.py`,
`datasetv2.py`) completely unmodified.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path
from typing import Dict, List


def _ensure_sumo_tools_on_path() -> None:
    sumo_home = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
    tools_dir = os.path.join(sumo_home, "tools")
    if os.path.isdir(tools_dir) and tools_dir not in sys.path:
        sys.path.append(tools_dir)


_ensure_sumo_tools_on_path()
import traci  # noqa: E402
import traci.constants as tc  # noqa: E402


DEFAULT_CONFIG = r"C:\Traffic Project\config\junction_4way_sem5.sumocfg"
DEFAULT_OUTPUT = r"C:\Traffic Project\dataset\traffic_dataset_sem5_baseline.csv"
DEFAULT_SUMO_BIN = r"C:\Program Files (x86)\Eclipse\Sumo\bin\sumo.exe"

INCOMING_DIRECTION_EDGES: Dict[str, str] = {
    "north": "N_in",
    "south": "S_in",
    "east": "E_in",
    "west": "W_in",
}

COLUMNS: List[str] = [
    "run_id",
    "scenario_id",
    "seed",
    "control_mode",
    "sim_time_s",
    "step_id",
    "active_vehicle_count",
    "incoming_north_count",
    "incoming_south_count",
    "incoming_east_count",
    "incoming_west_count",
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
    "tls_ryg_state",
    "phase_remaining_s",
    "decision_id",
]


def resolve_sumo_binary() -> str:
    if os.path.isfile(DEFAULT_SUMO_BIN):
        return DEFAULT_SUMO_BIN
    return "sumo"


def validate_rows(
    rows: List[Dict[str, object]],
    expected_final_departed: int,
    expected_final_active: int,
) -> List[str]:
    """Run built-in completeness, unit consistency, and conservation checks."""
    errors: List[str] = []
    if not rows:
        return ["No rows collected."]

    prev_step = 0
    prev_time = -1.0
    prev_throughput = -1

    for idx, row in enumerate(rows):
        for col in COLUMNS:
            val = row.get(col)
            if val is None or val == "":
                errors.append(f"Row {idx}: missing value for '{col}'")

        step_id = int(row["step_id"])
        sim_time = float(row["sim_time_s"])
        if step_id != prev_step + 1:
            errors.append(f"Row {idx}: non-monotonic step_id {step_id} after {prev_step}")
        if sim_time <= prev_time:
            errors.append(f"Row {idx}: non-increasing sim_time_s {sim_time} after {prev_time}")
        prev_step = step_id
        prev_time = sim_time

        active = int(row["active_vehicle_count"])
        incoming_sum = (
            int(row["incoming_north_count"])
            + int(row["incoming_south_count"])
            + int(row["incoming_east_count"])
            + int(row["incoming_west_count"])
        )
        if incoming_sum > active:
            errors.append(
                f"Row {idx}: incoming sum ({incoming_sum}) exceeds active_vehicle_count ({active})"
            )

        if active == 0 and float(row["avg_speed_kmh"]) != 0.0:
            errors.append(
                f"Row {idx}: avg_speed_kmh ({row['avg_speed_kmh']}) != 0.0 when active_vehicle_count == 0"
            )

        halting = int(row["halting_vehicle_count"])
        est_q = float(row["estimated_queue_length_m"])
        if halting == 0 and est_q != 0.0:
            errors.append(f"Row {idx}: estimated_queue_length_m ({est_q}) != 0.0 when halting == 0")

        occ = float(row["avg_lane_occupancy_pct"])
        if occ < 0.0 or occ > 100.0:
            errors.append(f"Row {idx}: avg_lane_occupancy_pct out of range [0, 100]: {occ}")

        tp = int(row["cumulative_throughput"])
        if tp < prev_throughput:
            errors.append(f"Row {idx}: cumulative_throughput decreased ({tp} < {prev_throughput})")
        prev_throughput = tp

    final_tp = int(rows[-1]["cumulative_throughput"])
    if expected_final_departed - expected_final_active != final_tp:
        errors.append(
            "Vehicle conservation mismatch: "
            f"departed({expected_final_departed}) - active({expected_final_active}) "
            f"!= cumulative_throughput({final_tp})"
        )

    return errors


def collect_dataset(
    config_path: str,
    output_path: str,
    seed: int,
    scenario_id: str,
    run_id: str,
    max_steps: int | None,
) -> int:
    sumo_bin = resolve_sumo_binary()
    cmd = [
        sumo_bin,
        "-c",
        config_path,
        "--seed",
        str(seed),
        "--no-step-log",
        "true",
        "--duration-log.disable",
        "true",
        "--no-warnings",
        "true",
    ]

    rows: List[Dict[str, object]] = []
    cumulative_throughput = 0
    cumulative_departed = 0
    last_active_count = 0
    incoming_edge_set = set(INCOMING_DIRECTION_EDGES.values())
    veh_sub_vars = [
        tc.VAR_SPEED,
        tc.VAR_WAITING_TIME,
        tc.VAR_TIMELOSS,
        tc.VAR_LENGTH,
        tc.VAR_MINGAP,
        tc.VAR_ROAD_ID,
    ]
    edge_sub_vars = [
        tc.LAST_STEP_VEHICLE_NUMBER,
        tc.LAST_STEP_OCCUPANCY,
    ]

    traci.start(cmd)
    try:
        loaded_edges = set(traci.edge.getIDList())
        missing_edges = [e for e in INCOMING_DIRECTION_EDGES.values() if e not in loaded_edges]
        if missing_edges:
            raise RuntimeError(f"Expected incoming edges not present in network: {missing_edges}")

        tls_ids = traci.trafficlight.getIDList()
        if not tls_ids:
            raise RuntimeError("No traffic light controller found in network.")
        tls_id = tls_ids[0]

        edge_lengths_m: Dict[str, float] = {}
        for edge_id in INCOMING_DIRECTION_EDGES.values():
            lane_id = f"{edge_id}_0"
            edge_lengths_m[edge_id] = float(traci.lane.getLength(lane_id))
            traci.edge.subscribe(edge_id, edge_sub_vars)
        total_incoming_km = sum(edge_lengths_m.values()) / 1000.0
        if total_incoming_km <= 0.0:
            raise RuntimeError("Invalid non-positive incoming corridor length.")

        step_id = 0
        while traci.simulation.getMinExpectedNumber() > 0:
            if max_steps is not None and step_id >= max_steps:
                break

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
                    f"Step {step_id} conservation check failed: "
                    f"departed={cumulative_departed}, active={active_count}, "
                    f"arrived={cumulative_throughput}"
                )

            n_cnt = int(edge_subs[INCOMING_DIRECTION_EDGES["north"]][tc.LAST_STEP_VEHICLE_NUMBER])
            s_cnt = int(edge_subs[INCOMING_DIRECTION_EDGES["south"]][tc.LAST_STEP_VEHICLE_NUMBER])
            e_cnt = int(edge_subs[INCOMING_DIRECTION_EDGES["east"]][tc.LAST_STEP_VEHICLE_NUMBER])
            w_cnt = int(edge_subs[INCOMING_DIRECTION_EDGES["west"]][tc.LAST_STEP_VEHICLE_NUMBER])
            incoming_total = n_cnt + s_cnt + e_cnt + w_cnt

            halting_count = 0
            est_queue_m = 0.0
            speed_sum_mps = 0.0
            wait_sum_s = 0.0
            max_wait_s = 0.0
            loss_sum_s = 0.0

            for vdata in veh_subs.values():
                spd = float(vdata[tc.VAR_SPEED])
                wt = float(vdata[tc.VAR_WAITING_TIME])
                tl = float(vdata[tc.VAR_TIMELOSS])
                speed_sum_mps += spd
                wait_sum_s += wt
                if wt > max_wait_s:
                    max_wait_s = wt
                loss_sum_s += tl

                if spd < 0.1 and str(vdata[tc.VAR_ROAD_ID]) in incoming_edge_set:
                    halting_count += 1
                    est_queue_m += float(vdata[tc.VAR_LENGTH]) + float(vdata[tc.VAR_MINGAP])

            if active_count > 0:
                avg_speed_kmh = (speed_sum_mps / active_count) * 3.6
                avg_wait_s = wait_sum_s / active_count
                avg_loss_s = loss_sum_s / active_count
            else:
                avg_speed_kmh = 0.0
                avg_wait_s = 0.0
                avg_loss_s = 0.0

            density_veh_km = incoming_total / total_incoming_km
            occ_pct = (
                sum(
                    float(edge_subs[edge_id][tc.LAST_STEP_OCCUPANCY]) * 100.0
                    for edge_id in INCOMING_DIRECTION_EDGES.values()
                )
                / len(INCOMING_DIRECTION_EDGES)
            )

            tls_phase_id = int(traci.trafficlight.getPhase(tls_id))
            tls_ryg_state = str(traci.trafficlight.getRedYellowGreenState(tls_id))
            next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))
            phase_remaining_s = max(0.0, next_switch_s - sim_time_s)

            rows.append(
                {
                    "run_id": run_id,
                    "scenario_id": scenario_id,
                    "seed": seed,
                    "control_mode": "fixed_time_sumo",
                    "sim_time_s": round(sim_time_s, 3),
                    "step_id": step_id,
                    "active_vehicle_count": active_count,
                    "incoming_north_count": n_cnt,
                    "incoming_south_count": s_cnt,
                    "incoming_east_count": e_cnt,
                    "incoming_west_count": w_cnt,
                    "halting_vehicle_count": halting_count,
                    "estimated_queue_length_m": round(est_queue_m, 3),
                    "avg_speed_kmh": round(avg_speed_kmh, 3),
                    "avg_waiting_time_s": round(avg_wait_s, 3),
                    "max_waiting_time_s": round(max_wait_s, 3),
                    "avg_time_loss_s": round(avg_loss_s, 3),
                    "density_veh_km": round(density_veh_km, 3),
                    "avg_lane_occupancy_pct": round(occ_pct, 3),
                    "step_arrived_vehicles": step_arrived,
                    "cumulative_throughput": cumulative_throughput,
                    "tls_phase_id": tls_phase_id,
                    "tls_ryg_state": tls_ryg_state,
                    "phase_remaining_s": round(phase_remaining_s, 3),
                    "decision_id": "fixed_time",
                }
            )
            if step_id % 900 == 0:
                print(
                    f"Progress: step={step_id}, sim_time_s={sim_time_s:.1f}, "
                    f"active={active_count}, arrived={cumulative_throughput}",
                    flush=True,
                )
    finally:
        traci.close()

    errors = validate_rows(rows, cumulative_departed, last_active_count)
    if errors:
        preview = "\n".join(errors[:10])
        raise RuntimeError(f"Dataset validation failed ({len(errors)} errors):\n{preview}")

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(
        f"Collected {len(rows)} rows -> {out_file} | "
        f"departed={cumulative_departed}, arrived={cumulative_throughput}, "
        f"final_active={last_active_count}, validation=PASS"
    )
    return len(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Collect corrected Semester 5 baseline dataset from SUMO via TraCI."
    )
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="Path to .sumocfg file")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="Output CSV path")
    parser.add_argument("--seed", type=int, default=42, help="SUMO random seed")
    parser.add_argument(
        "--scenario-id", default="baseline_balanced", help="Scenario identifier"
    )
    parser.add_argument("--run-id", default=None, help="Run identifier")
    parser.add_argument(
        "--max-steps",
        type=int,
        default=None,
        help="Optional cap on simulation steps (default: full run until network clears)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    resolved_run_id = args.run_id or f"{args.scenario_id}_seed{args.seed}"
    collect_dataset(
        config_path=args.config,
        output_path=args.output,
        seed=args.seed,
        scenario_id=args.scenario_id,
        run_id=resolved_run_id,
        max_steps=args.max_steps,
    )
