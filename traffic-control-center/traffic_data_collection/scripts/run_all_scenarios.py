"""Batch runner executing all 6 (road x scenario) combinations and assembling master datasets."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

DATA_COLLECTION_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = DATA_COLLECTION_DIR / "scripts"
for p in (str(DATA_COLLECTION_DIR), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from collect_traffic_data import collect_simulation_data  # noqa: E402
from processors.aggregation import INTERSECTION_COLUMNS  # noqa: E402
from processors.data_processor import COMMON_COLUMNS  # noqa: E402
from processors.data_validation import validate_dataset_df  # noqa: E402
from storage.csv_writer import build_combined_master_csv, compute_sha256  # noqa: E402
from storage.metadata_writer import write_run_metadata  # noqa: E402


ROADS = ("four_lane", "six_lane")
SCENARIOS = ("morning_peak", "normal_urban", "evening_peak")


def run_all_scenarios(
    seed: int = 42,
    duration_s: int | None = None,
    sampling_interval_s: int = 1,
    output_dir: Path | None = None,
) -> Dict[str, Any]:
    datasets_root = Path(output_dir) if output_dir else (DATA_COLLECTION_DIR / "datasets")
    reports_dir = DATA_COLLECTION_DIR / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    run_metas: List[Dict[str, Any]] = []
    failed_runs: List[Dict[str, str]] = []
    approach_csv_paths: List[Path] = []
    intersection_csv_paths: List[Path] = []
    lane_csv_paths: List[Path] = []

    for road in ROADS:
        for scenario in SCENARIOS:
            try:
                meta = collect_simulation_data(
                    road=road,
                    scenario=scenario,
                    seed=seed,
                    duration_s=duration_s,
                    sampling_interval_s=sampling_interval_s,
                    output_dir=datasets_root,
                )
                run_metas.append(meta)
                approach_csv_paths.append(Path(meta["datasets"]["approach_csv"]))
                intersection_csv_paths.append(Path(meta["datasets"]["intersection_csv"]))
                lane_csv_paths.append(Path(meta["datasets"]["lanes_csv"]))
            except Exception as exc:
                failed_runs.append({"road": road, "scenario": scenario, "error": str(exc)})

    if failed_runs:
        raise RuntimeError(f"Batch had failed runs: {failed_runs}")

    master_approach_path = datasets_root / "indian_traffic_dataset.csv"
    master_intersection_path = datasets_root / "indian_traffic_intersection_dataset.csv"
    master_lanes_path = datasets_root / "indian_traffic_lanes_dataset.csv"

    master_app_df = build_combined_master_csv(approach_csv_paths, COMMON_COLUMNS, master_approach_path)
    master_inter_df = build_combined_master_csv(
        intersection_csv_paths, INTERSECTION_COLUMNS, master_intersection_path
    )
    build_combined_master_csv(lane_csv_paths, COMMON_COLUMNS, master_lanes_path)

    master_validation = validate_dataset_df(master_app_df, master_inter_df)

    report = {
        "total_simulations_executed": len(run_metas) + len(failed_runs),
        "successful_simulations": len(run_metas),
        "failed_simulations": len(failed_runs),
        "total_approach_records": int(len(master_app_df)),
        "total_intersection_records": int(len(master_inter_df)),
        "master_validation": master_validation,
        "master_datasets": {
            "indian_traffic_dataset_csv": str(master_approach_path),
            "indian_traffic_dataset_sha256": compute_sha256(master_approach_path),
            "indian_traffic_intersection_dataset_csv": str(master_intersection_path),
            "indian_traffic_intersection_dataset_sha256": compute_sha256(master_intersection_path),
            "indian_traffic_lanes_dataset_csv": str(master_lanes_path),
            "indian_traffic_lanes_dataset_sha256": compute_sha256(master_lanes_path),
        },
        "runs": [
            {
                "simulation_id": m["simulation_id"],
                "road": m["network_configuration"],
                "scenario": m["traffic_scenario"],
                "seed": m["random_seed"],
                "duration_s": m["simulation_duration_s"],
                "inserted": m["vehicle_insertion_count"],
                "departed": m["vehicle_departure_count"],
                "arrived": m["vehicle_arrival_count"],
                "remaining": m["vehicles_remaining_at_end"],
                "teleports": m["total_teleports"],
                "approach_records": m["records_generated"]["approach_records"],
                "intersection_records": m["records_generated"]["intersection_records"],
                "errors_warnings": m["sumo_errors_warnings"],
            }
            for m in run_metas
        ],
    }
    write_run_metadata(report, reports_dir / "dataset_validation_report.json")
    print(
        f"[OK] Master datasets built: {master_approach_path.name} ({len(master_app_df)} rows), "
        f"{master_intersection_path.name} ({len(master_inter_df)} rows)"
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute all 6 Module 1 scenarios and build master CSVs.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--duration", type=int, default=None)
    parser.add_argument("--interval", type=int, default=1)
    parser.add_argument("--output-dir", type=str, default=None)
    args = parser.parse_args()

    run_all_scenarios(
        seed=args.seed,
        duration_s=args.duration,
        sampling_interval_s=args.interval,
        output_dir=Path(args.output_dir) if args.output_dir else None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
