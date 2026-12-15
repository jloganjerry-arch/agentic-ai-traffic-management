"""Automated validation suite for Module 1: Indian Traffic Simulation Environment.

Executes real SUMO simulations across both road layouts (four_lane, six_lane)
and all three traffic scenarios (morning_peak, normal_urban, evening_peak), plus
a deterministic seed reproducibility check. Saves structured validation report to
results/module1_validation_results.json.
"""

from __future__ import annotations

import csv
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List

TESTS_DIR = Path(__file__).resolve().parent
MODULE_DIR = TESTS_DIR.parent
SCRIPTS_DIR = MODULE_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from scenario_loader import (  # noqa: E402
    VEHICLE_CATALOG_PATH,
    list_available_networks,
    list_available_scenarios,
    load_network_config,
)
from simulation_manager import RESULTS_DIR, SimulationManager, SimulationRunConfig  # noqa: E402
from signal_controller import PHASE_ORDER, load_network_metadata  # noqa: E402


EXPECTED_TURNS = {
    ("N_in", "E_out"): "left",
    ("N_in", "S_out"): "straight",
    ("N_in", "W_out"): "right",
    ("S_in", "W_out"): "left",
    ("S_in", "N_out"): "straight",
    ("S_in", "E_out"): "right",
    ("E_in", "S_out"): "left",
    ("E_in", "W_out"): "straight",
    ("E_in", "N_out"): "right",
    ("W_in", "N_out"): "left",
    ("W_in", "E_out"): "straight",
    ("W_in", "S_out"): "right",
}


def check_network_geometry(net_id: str) -> Dict[str, Any]:
    net_cfg = load_network_config(net_id)
    meta = load_network_metadata(net_cfg.metadata_file)
    expected_lanes = net_cfg.vehicle_lanes_per_direction

    lane_counts = meta["lane_counts"]
    for edge_id in ("N_in", "N_out", "S_in", "S_out", "E_in", "E_out", "W_in", "W_out"):
        assert edge_id in lane_counts, f"Missing edge {edge_id} in {net_id}"
        assert lane_counts[edge_id]["vehicle_lanes"] == expected_lanes, (
            f"{net_id} {edge_id}: expected {expected_lanes} vehicle lanes, got {lane_counts[edge_id]['vehicle_lanes']}"
        )
        assert lane_counts[edge_id]["sidewalks"] == 1, f"{net_id} {edge_id} missing pedestrian sidewalk"

    assert meta["crossings_count"] == 4, f"{net_id} expected 4 pedestrian crosswalks"
    assert meta["phase_count"] == 6, f"{net_id} expected 6 TLS phases"
    return {
        "network_id": net_id,
        "approaches_verified": True,
        "vehicle_lanes_per_direction": expected_lanes,
        "crossings_count": meta["crossings_count"],
        "tls_links": meta["tls_metadata"]["n_links"],
    }


def check_turns_in_tripinfo(tripinfo_path: Path, rou_path: Path) -> Dict[str, int]:
    """Cross-reference completed trips in tripinfo.xml against route edges to verify
    vehicles successfully executed left, straight, and right turns through the junction."""
    route_map: Dict[str, tuple[str, str]] = {}
    rou_root = ET.parse(rou_path).getroot()
    for veh in rou_root.findall("vehicle"):
        edges = veh.find("route").attrib["edges"].split()
        route_map[veh.attrib["id"]] = (edges[0], edges[-1])

    counts = {"left": 0, "straight": 0, "right": 0}
    ti_root = ET.parse(tripinfo_path).getroot()
    for ti in ti_root.findall("tripinfo"):
        pair = route_map.get(ti.attrib["id"])
        if pair and pair in EXPECTED_TURNS:
            counts[EXPECTED_TURNS[pair]] += 1

    for turn_type, c in counts.items():
        assert c > 0, f"Zero completed {turn_type} turns in {tripinfo_path}"
    return counts


def check_tls_sequence(tls_csv_path: Path) -> Dict[str, Any]:
    with tls_csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 6, f"Expected full TLS cycle transitions, found {len(rows)}"

    # Verify strict sequential modulo-6 phase progression
    for idx in range(len(rows) - 1):
        curr_p = int(rows[idx]["phase_index"])
        next_p = int(rows[idx + 1]["phase_index"])
        assert (curr_p + 1) % 6 == next_p, (
            f"Illegal TLS phase jump: {rows[idx]['phase_name']} ({curr_p}) -> "
            f"{rows[idx + 1]['phase_name']} ({next_p})"
        )
        assert rows[idx]["phase_name"] == PHASE_ORDER[curr_p]

    all_red_rows = [r for r in rows if "ALL_RED" in r["phase_name"]]
    assert all(set(r["ryg_state"]) == {"r"} for r in all_red_rows), "ALL_RED phase not strictly all 'r'"
    return {"transitions": len(rows), "all_red_phases_verified": len(all_red_rows)}


def run_validation_suite() -> Dict[str, Any]:
    catalog = json.loads(VEHICLE_CATALOG_PATH.read_text(encoding="utf-8"))
    expected_vtypes = set(catalog["vehicles"].keys())
    assert len(expected_vtypes) == 10, f"Expected 10 vehicle subtypes, got {len(expected_vtypes)}"

    geometry_checks = [check_network_geometry(net_id) for net_id in list_available_networks()]

    run_records: List[Dict[str, Any]] = []
    for net_id in list_available_networks():
        for sc_id in list_available_scenarios():
            label = f"val__{net_id}__{sc_id}__seed101"
            cfg = SimulationRunConfig(
                network_id=net_id,
                scenario_id=sc_id,
                seed=101,
                duration_s=3600,
                gui=False,
                regenerate_routes=True,
                run_label=label,
            )
            summary = SimulationManager(cfg).run()

            # Check 3: All 10 vehicle types present & loaded cleanly
            missing_vt = expected_vtypes - set(summary["vehicle_type_counts"].keys())
            assert not missing_vt, f"Missing vehicle types in {label}: {missing_vt}"

            # Check 5 & 9: Clean entry/exit, zero teleports, zero SUMO warnings/errors
            assert summary["vehicles_departed"] == summary["vehicles_planned_in_routes"]
            assert summary["vehicles_arrived"] > 1200
            assert summary["total_teleports"] == 0, f"Teleports > 0 in {label}"
            assert summary["sumo_errors_warnings"] == "", (
                f"SUMO errors/warnings in {label}: {summary['sumo_errors_warnings']}"
            )
            assert summary["conflict_green_violations"] == 0

            # Check 6: Turning movements
            rou_path = MODULE_DIR / "routes" / f"{net_id}_{sc_id}_seed101.rou.xml"
            turn_counts = check_turns_in_tripinfo(Path(summary["files"]["tripinfo_xml"]), rou_path)

            # Check 7 & 8: TLS transitions & no conflict
            tls_check = check_tls_sequence(Path(summary["files"]["tls_transitions_csv"]))

            summary["completed_turn_counts"] = turn_counts
            summary["tls_sequence_check"] = tls_check
            run_records.append(summary)

    # Check 10: Reproducibility with same random seed (seed=202)
    rep_a = SimulationManager(
        SimulationRunConfig(
            network_id="four_lane",
            scenario_id="normal_urban",
            seed=202,
            duration_s=1200,
            gui=False,
            run_label="val_repro_a_s202",
        )
    ).run()
    rep_b = SimulationManager(
        SimulationRunConfig(
            network_id="four_lane",
            scenario_id="normal_urban",
            seed=202,
            duration_s=1200,
            gui=False,
            run_label="val_repro_b_s202",
        )
    ).run()

    assert rep_a["vehicles_departed"] == rep_b["vehicles_departed"]
    assert rep_a["vehicles_arrived"] == rep_b["vehicles_arrived"]
    assert rep_a["tripinfo_summary"] == rep_b["tripinfo_summary"]
    assert rep_a["vehicle_type_counts"] == rep_b["vehicle_type_counts"]
    assert rep_a["tls_transitions_count"] == rep_b["tls_transitions_count"]

    csv_a = Path(rep_a["files"]["step_telemetry_csv"]).read_text(encoding="utf-8")
    csv_b = Path(rep_b["files"]["step_telemetry_csv"]).read_text(encoding="utf-8")
    assert csv_a == csv_b, "Step telemetry CSVs differ for identical seed runs!"

    report = {
        "status": "ALL_CHECKS_PASSED",
        "geometry_checks": geometry_checks,
        "matrix_runs_count": len(run_records),
        "matrix_results": [
            {
                "run_id": r["run_id"],
                "network_id": r["network_id"],
                "scenario_id": r["scenario_id"],
                "seed": r["seed"],
                "duration_s": r["duration_s"],
                "inserted_planned": r["vehicles_planned_in_routes"],
                "departed": r["vehicles_departed"],
                "arrived": r["vehicles_arrived"],
                "remaining": r["vehicles_remaining_in_net"],
                "teleports": r["total_teleports"],
                "conflict_green_violations": r["conflict_green_violations"],
                "errors_warnings": r["sumo_errors_warnings"],
                "turn_counts": r["completed_turn_counts"],
                "category_counts": r["vehicle_category_counts"],
                "tripinfo_summary": r["tripinfo_summary"],
            }
            for r in run_records
        ],
        "reproducibility_check": {
            "seed": 202,
            "duration_s": 1200,
            "departed": rep_a["vehicles_departed"],
            "arrived": rep_a["vehicles_arrived"],
            "exact_step_csv_match": True,
            "exact_tripinfo_match": True,
        },
    }

    out_path = RESULTS_DIR / "module1_validation_results.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[PASS] All 10 validation checks passed across 6 scenarios + reproducibility -> {out_path}")
    return report


if __name__ == "__main__":
    run_validation_suite()
