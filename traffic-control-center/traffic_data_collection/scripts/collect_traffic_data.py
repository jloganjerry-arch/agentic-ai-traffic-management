"""Module 2 Automated TraCI Traffic Data Collection CLI & Pipeline.

Reuses Module 1 networks, vehicle types, scenarios, route generator, and
FixedTime6PhaseController without modifying Module 1 or Semester 5 files.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_COLLECTION_DIR = Path(__file__).resolve().parent.parent
PROJECT_CENTER_DIR = DATA_COLLECTION_DIR.parent
MODULE1_SCRIPTS_DIR = PROJECT_CENTER_DIR / "indian_traffic_simulation" / "scripts"

for p in (str(DATA_COLLECTION_DIR), str(MODULE1_SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

SUMO_HOME = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
TOOLS_DIR = os.path.join(SUMO_HOME, "tools")
if os.path.isdir(TOOLS_DIR) and TOOLS_DIR not in sys.path:
    sys.path.append(TOOLS_DIR)

import traci  # noqa: E402

from route_generator import generate_routes_for_config, write_sumocfg  # noqa: E402
from scenario_loader import (  # noqa: E402
    list_available_networks,
    load_network_config,
    load_scenario_config,
)
from signal_controller import FixedTime6PhaseController, load_network_metadata  # noqa: E402

from processors.aggregation import INTERSECTION_COLUMNS, aggregate_intersection_step  # noqa: E402
from processors.data_processor import APPROACH_ORDER, COMMON_COLUMNS, StepDataProcessor  # noqa: E402
from processors.data_validation import validate_dataset_df  # noqa: E402
from storage.csv_writer import compute_sha256, write_dataframe_csv  # noqa: E402
from storage.metadata_writer import write_run_metadata  # noqa: E402


SCENARIO_ALIASES = {
    "normal": "normal_urban",
    "morning": "morning_peak",
    "evening": "evening_peak",
}


def normalize_scenario_name(name: str) -> str:
    return SCENARIO_ALIASES.get(name, name)


def _setup_run_logger(simulation_id: str, logs_dir: Path) -> logging.Logger:
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / f"{simulation_id}.log"
    lgr = logging.getLogger(f"traffic_data.{simulation_id}")
    lgr.setLevel(logging.INFO)
    lgr.propagate = False
    if not lgr.handlers:
        fh = logging.FileHandler(log_path, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        lgr.addHandler(fh)
        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        lgr.addHandler(sh)
    return lgr


def _discover_motorized_incoming_lanes(
    traci_conn: Any,
    expected_lanes_per_dir: int,
) -> tuple[Dict[str, List[str]], Dict[str, float]]:
    edge_map = {"North": "N_in", "South": "S_in", "East": "E_in", "West": "W_in"}
    approach_lanes: Dict[str, List[str]] = {}
    lane_lengths: Dict[str, float] = {}

    for app, edge_id in edge_map.items():
        # Lane index 0 is the pedestrian sidewalk; motorized lanes are 1..N
        lids = [f"{edge_id}_{idx}" for idx in range(1, expected_lanes_per_dir + 1)]
        for lid in lids:
            disallowed = set(traci_conn.lane.getDisallowed(lid))
            if "pedestrian" not in disallowed and "passenger" in disallowed:
                raise RuntimeError(f"Expected motorized vehicle lane for {lid}, got disallowed={disallowed}")
            lane_lengths[lid] = float(traci_conn.lane.getLength(lid))
        approach_lanes[app] = lids
    return approach_lanes, lane_lengths


def collect_simulation_data(
    road: str = "four_lane",
    scenario: str = "morning_peak",
    seed: int = 42,
    duration_s: Optional[int] = None,
    sampling_interval_s: int = 1,
    output_dir: Optional[Path] = None,
    simulation_id: Optional[str] = None,
    gui: bool = False,
) -> Dict[str, Any]:
    if sampling_interval_s < 1:
        raise ValueError("sampling_interval_s must be >= 1")

    scenario_id = normalize_scenario_name(scenario)
    net_cfg = load_network_config(road)
    sc_cfg = load_scenario_config(scenario_id)
    net_meta = load_network_metadata(net_cfg.metadata_file)

    effective_duration = int(duration_s if duration_s is not None else sc_cfg.duration_s)
    sim_id = simulation_id or f"{road}__{scenario_id}__seed{seed}"

    datasets_root = Path(output_dir) if output_dir else (DATA_COLLECTION_DIR / "datasets")
    run_dir = datasets_root / "runs" / sim_id
    run_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = DATA_COLLECTION_DIR / "logs"
    logger = _setup_run_logger(sim_id, logs_dir)

    rou_path = generate_routes_for_config(
        net_cfg,
        sc_cfg,
        seed=seed,
        duration_override_s=effective_duration,
        force=True,
    )
    sumocfg_path = write_sumocfg(
        net_cfg,
        sc_cfg,
        rou_path,
        cfg_out_path=run_dir / "collection.sumocfg",
        duration_s=effective_duration,
    )
    error_log_path = run_dir / "sumo_errors.log"

    vehicle_insertion_count = sum(
        1 for _ in ET.parse(rou_path).getroot().findall("vehicle")
    )

    st = sc_cfg.signal_timing
    sig_controller = FixedTime6PhaseController(
        ns_green_s=int(st["ns_green_s"]),
        ew_green_s=int(st["ew_green_s"]),
        yellow_s=int(st["ns_yellow_s"]),
        all_red_s=int(st["all_red_s"]),
    )

    sumo_bin = "sumo-gui" if gui else "sumo"
    sumo_cmd = [
        sumo_bin,
        "-c", str(sumocfg_path),
        "--seed", str(seed),
        "--error-log", str(error_log_path),
        "--no-step-log", "true",
    ]
    if gui:
        sumo_cmd.extend(["--start", "--quit-on-end"])

    start_wall_iso = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    logger.info(
        "Starting data collection: id=%s road=%s scenario=%s seed=%d dur=%ds interval=%ds",
        sim_id, road, scenario_id, seed, effective_duration, sampling_interval_s,
    )

    approach_rows: List[Dict[str, Any]] = []
    lane_rows: List[Dict[str, Any]] = []
    intersection_rows: List[Dict[str, Any]] = []

    total_departed = 0
    total_arrived = 0
    total_teleports = 0
    sumo_version_str = "unknown"
    traci_active = False

    try:
        traci.start(sumo_cmd)
        traci_active = True
        ver_tuple = traci.getVersion()
        sumo_version_str = f"{ver_tuple[1]} (TraCI API {ver_tuple[0]})"

        sig_controller.initialize(traci, "J_CENTER", net_meta)
        approach_lanes, lane_lengths_m = _discover_motorized_incoming_lanes(
            traci, net_cfg.vehicle_lanes_per_direction
        )

        processor = StepDataProcessor(
            simulation_id=sim_id,
            seed=seed,
            road_configuration=road,
            traffic_scenario=scenario_id,
            approach_lanes=approach_lanes,
            lane_lengths_m=lane_lengths_m,
        )

        step_idx = 0
        while traci.simulation.getTime() < float(effective_duration):
            traci.simulationStep()
            step_idx += 1
            sim_t = float(traci.simulation.getTime())

            total_departed += int(traci.simulation.getDepartedNumber())
            total_arrived += int(traci.simulation.getArrivedNumber())
            total_teleports += int(traci.simulation.getStartingTeleportNumber())
            sig_controller.step(sim_t, step_idx, traci)

            if step_idx % sampling_interval_s == 0:
                step_bundle = processor.collect_step(traci, sim_t)
                approach_rows.extend(step_bundle["approach_rows"])
                lane_rows.extend(step_bundle["lane_rows"])
                inter_row = aggregate_intersection_step(
                    approach_rows=step_bundle["approach_rows"],
                    network_partition=step_bundle["network_partition"],
                    incoming_speeds_ms=step_bundle["incoming_vehicle_speeds_ms"],
                    incoming_waits_s=step_bundle["incoming_vehicle_waits_s"],
                    incoming_acc_waits_s=step_bundle["incoming_vehicle_acc_waits_s"],
                    approach_lanes=approach_lanes,
                    lane_lengths_m=lane_lengths_m,
                )
                intersection_rows.append(inter_row)

        signal_transitions = processor.signal_collector.transition_events
    finally:
        if traci_active:
            try:
                traci.close()
            except Exception as exc:
                logger.warning("Error closing TraCI connection: %s", exc)

    end_wall_iso = datetime.now(timezone.utc).isoformat()
    elapsed_s = round(time.perf_counter() - t0, 3)

    approach_csv = run_dir / f"{sim_id}_approach.csv"
    intersection_csv = run_dir / f"{sim_id}_intersection.csv"
    lanes_csv = run_dir / f"{sim_id}_lanes.csv"
    transitions_csv = run_dir / f"{sim_id}_signal_transitions.csv"
    metadata_json = run_dir / f"{sim_id}_metadata.json"

    app_df = write_dataframe_csv(approach_rows, COMMON_COLUMNS, approach_csv)
    inter_df = write_dataframe_csv(intersection_rows, INTERSECTION_COLUMNS, intersection_csv)
    write_dataframe_csv(lane_rows, COMMON_COLUMNS, lanes_csv)

    with transitions_csv.open("w", newline="", encoding="utf-8") as f:
        if signal_transitions:
            w = csv.DictWriter(f, fieldnames=list(signal_transitions[0].keys()))
            w.writeheader()
            w.writerows(signal_transitions)

    validation_result = validate_dataset_df(app_df, inter_df)
    sumo_err = error_log_path.read_text(encoding="utf-8").strip() if error_log_path.exists() else ""

    metadata = {
        "simulation_id": sim_id,
        "start_timestamp": start_wall_iso,
        "end_timestamp": end_wall_iso,
        "wall_runtime_s": elapsed_s,
        "sumo_version": sumo_version_str,
        "network_configuration": road,
        "traffic_scenario": scenario_id,
        "random_seed": seed,
        "simulation_duration_s": effective_duration,
        "sampling_interval_s": sampling_interval_s,
        "vehicle_insertion_count": vehicle_insertion_count,
        "vehicle_departure_count": total_departed,
        "vehicle_arrival_count": total_arrived,
        "vehicles_remaining_at_end": max(0, total_departed - total_arrived),
        "total_teleports": total_teleports,
        "conflict_green_violations": sig_controller.conflict_violations,
        "sumo_errors_warnings": sumo_err,
        "records_generated": {
            "approach_records": int(len(app_df)),
            "intersection_records": int(len(inter_df)),
            "lane_records": int(len(lane_rows)),
            "signal_transitions": int(len(signal_transitions)),
        },
        "datasets": {
            "approach_csv": str(approach_csv),
            "approach_sha256": compute_sha256(approach_csv),
            "intersection_csv": str(intersection_csv),
            "intersection_sha256": compute_sha256(intersection_csv),
            "lanes_csv": str(lanes_csv),
            "lanes_sha256": compute_sha256(lanes_csv),
            "signal_transitions_csv": str(transitions_csv),
        },
        "validation": validation_result,
    }
    write_run_metadata(metadata, metadata_json)
    logger.info(
        "Completed %s in %.2fs | approach_rows=%d | inter_rows=%d | arrived=%d/%d | valid=%s",
        sim_id, elapsed_s, len(app_df), len(inter_df), total_arrived, total_departed, validation_result["valid"],
    )
    return metadata


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect real-time TraCI traffic datasets from Module 1.")
    parser.add_argument("--road", choices=list_available_networks(), default="four_lane")
    parser.add_argument(
        "--scenario",
        choices=["morning_peak", "normal_urban", "normal", "evening_peak", "morning", "evening"],
        default="morning_peak",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--duration", type=int, default=None)
    parser.add_argument("--interval", type=int, default=1, help="Sampling interval in simulation seconds.")
    parser.add_argument("--output-dir", type=str, default=None)
    parser.add_argument("--sim-id", type=str, default=None)
    parser.add_argument("--gui", action="store_true")
    args = parser.parse_args()

    meta = collect_simulation_data(
        road=args.road,
        scenario=args.scenario,
        seed=args.seed,
        duration_s=args.duration,
        sampling_interval_s=args.interval,
        output_dir=Path(args.output_dir) if args.output_dir else None,
        simulation_id=args.sim_id,
        gui=args.gui,
    )
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
