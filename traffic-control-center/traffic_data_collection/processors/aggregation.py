"""Intersection-wide aggregation from non-overlapping approach-wise records."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

DATA_COLLECTION_DIR = Path(__file__).resolve().parent.parent
if str(DATA_COLLECTION_DIR) not in sys.path:
    sys.path.insert(0, str(DATA_COLLECTION_DIR))

from collectors.speed_collector import MS_TO_KMH  # noqa: E402
from collectors.vehicle_collector import BUCKET_COLUMNS  # noqa: E402


INTERSECTION_COLUMNS: List[str] = [
    "simulation_id",
    "timestamp",
    "simulation_time_s",
    "random_seed",
    "road_configuration",
    "traffic_scenario",
    "approach",
    "lane_id",
    "total_vehicle_count",
    *BUCKET_COLUMNS,
    "north_vehicle_count",
    "south_vehicle_count",
    "east_vehicle_count",
    "west_vehicle_count",
    "total_network_active_vehicles",
    "in_junction_vehicle_count",
    "outgoing_vehicle_count",
    "average_speed_kmh",
    "min_speed_kmh",
    "max_speed_kmh",
    "average_waiting_time_s",
    "total_waiting_time_s",
    "total_accumulated_waiting_time_s",
    "halted_vehicle_count",
    "estimated_queue_length_m",
    "traffic_density_veh_per_km",
    "lane_density_veh_per_km_per_lane",
    "traffic_signal_phase",
    "traffic_signal_state",
    "active_green_direction",
    "remaining_phase_duration_s",
]


def aggregate_intersection_step(
    approach_rows: List[Dict[str, Any]],
    network_partition: Dict[str, int],
    incoming_speeds_ms: List[float],
    incoming_waits_s: List[float],
    incoming_acc_waits_s: List[float],
    approach_lanes: Dict[str, List[str]],
    lane_lengths_m: Dict[str, float],
) -> Dict[str, Any]:
    """Build one exact intersection-wide row strictly from the 4 approach records without double-counting."""
    if len(approach_rows) != 4:
        raise ValueError(f"Expected 4 approach rows to aggregate, got {len(approach_rows)}")

    first = approach_rows[0]
    by_app = {r["approach"]: r for r in approach_rows}

    total_veh = sum(int(r["total_vehicle_count"]) for r in approach_rows)
    if total_veh != network_partition["incoming_total_vehicle_count"]:
        raise AssertionError("Intersection incoming total != sum of approach vehicle counts")

    bucket_totals = {col: sum(int(r[col]) for r in approach_rows) for col in BUCKET_COLUMNS}

    if incoming_speeds_ms:
        spds_kmh = [max(0.0, s * MS_TO_KMH) for s in incoming_speeds_ms]
        avg_spd = round(sum(spds_kmh) / len(spds_kmh), 3)
        min_spd = round(min(spds_kmh), 3)
        max_spd = round(max(spds_kmh), 3)
    else:
        avg_spd = min_spd = max_spd = 0.0

    if incoming_waits_s:
        tot_wait = round(sum(incoming_waits_s), 3)
        avg_wait = round(tot_wait / len(incoming_waits_s), 3)
        tot_acc_wait = round(sum(incoming_acc_waits_s), 3)
    else:
        tot_wait = avg_wait = tot_acc_wait = 0.0

    halted_tot = sum(int(r["halted_vehicle_count"]) for r in approach_rows)
    queue_tot_m = round(sum(float(r["estimated_queue_length_m"]) for r in approach_rows), 3)

    # Combined incoming corridor road length (km) and total lane-km across N, S, E, W
    total_corridor_km = sum(
        (sum(lane_lengths_m[lid] for lid in lids) / len(lids)) / 1000.0
        for lids in approach_lanes.values()
    )
    total_lane_km = sum(lane_lengths_m[lid] for lids in approach_lanes.values() for lid in lids) / 1000.0

    return {
        "simulation_id": first["simulation_id"],
        "timestamp": first["timestamp"],
        "simulation_time_s": first["simulation_time_s"],
        "random_seed": first["random_seed"],
        "road_configuration": first["road_configuration"],
        "traffic_scenario": first["traffic_scenario"],
        "approach": "INTERSECTION",
        "lane_id": "N_S_E_W_INCOMING",
        "total_vehicle_count": total_veh,
        **bucket_totals,
        "north_vehicle_count": int(by_app["North"]["total_vehicle_count"]),
        "south_vehicle_count": int(by_app["South"]["total_vehicle_count"]),
        "east_vehicle_count": int(by_app["East"]["total_vehicle_count"]),
        "west_vehicle_count": int(by_app["West"]["total_vehicle_count"]),
        "total_network_active_vehicles": int(network_partition["total_network_active_vehicles"]),
        "in_junction_vehicle_count": int(network_partition["in_junction_vehicle_count"]),
        "outgoing_vehicle_count": int(network_partition["outgoing_vehicle_count"]),
        "average_speed_kmh": avg_spd,
        "min_speed_kmh": min_spd,
        "max_speed_kmh": max_spd,
        "average_waiting_time_s": avg_wait,
        "total_waiting_time_s": tot_wait,
        "total_accumulated_waiting_time_s": tot_acc_wait,
        "halted_vehicle_count": halted_tot,
        "estimated_queue_length_m": queue_tot_m,
        "traffic_density_veh_per_km": round(total_veh / max(total_corridor_km, 1e-6), 3),
        "lane_density_veh_per_km_per_lane": round(total_veh / max(total_lane_km, 1e-6), 3),
        "traffic_signal_phase": first["traffic_signal_phase"],
        "traffic_signal_state": first["traffic_signal_state"],
        "active_green_direction": first["active_green_direction"],
        "remaining_phase_duration_s": first["remaining_phase_duration_s"],
    }
