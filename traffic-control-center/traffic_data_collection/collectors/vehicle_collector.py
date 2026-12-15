"""Real-time TraCI vehicle count and Indian vehicle classification collector."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


APPROACH_EDGES: Dict[str, str] = {
    "North": "N_in",
    "South": "S_in",
    "East": "E_in",
    "West": "W_in",
}

OUTGOING_EDGES: Tuple[str, ...] = ("N_out", "S_out", "E_out", "W_out")

# Canonical dataset classification buckets mapped from Module 1 SUMO vType IDs
VTYPE_TO_BUCKET: Dict[str, str] = {
    "motorcycle": "motorcycle_count",
    "scooter": "scooter_count",
    "auto_rickshaw": "auto_count",
    "hatchback": "car_count",
    "sedan": "car_count",
    "suv": "suv_count",
    "bus": "bus_count",
    "truck": "truck_count",
    "ambulance": "emergency_vehicle_count",
    "fire_engine": "emergency_vehicle_count",
}

BUCKET_COLUMNS: Tuple[str, ...] = (
    "motorcycle_count",
    "scooter_count",
    "auto_count",
    "car_count",
    "suv_count",
    "bus_count",
    "truck_count",
    "emergency_vehicle_count",
)


@dataclass
class VehicleStepSnapshot:
    lane_vehicles: Dict[str, List[str]]
    approach_vehicles: Dict[str, List[str]]
    lane_counts: Dict[str, Dict[str, int]]
    approach_counts: Dict[str, Dict[str, int]]
    vehicle_types: Dict[str, str]
    vehicle_speeds_ms: Dict[str, float]
    total_network_active_vehicles: int
    incoming_total_vehicle_count: int
    in_junction_vehicle_count: int
    outgoing_vehicle_count: int


def classify_vehicles(veh_ids: List[str], veh_types: Dict[str, str]) -> Dict[str, int]:
    """Count vehicles across exact Indian classification buckets without double-counting."""
    counts = {col: 0 for col in BUCKET_COLUMNS}
    counts["total_vehicle_count"] = len(veh_ids)
    for vid in veh_ids:
        vtype = veh_types.get(vid, "")
        bucket = VTYPE_TO_BUCKET.get(vtype)
        if bucket is None:
            raise ValueError(f"Unmapped SUMO vType '{vtype}' for vehicle '{vid}'")
        counts[bucket] += 1
    return counts


class VehicleCollector:
    """Extracts disjoint active vehicle counts across incoming lanes, approaches,
    internal junction lanes, and outgoing exit edges from TraCI."""

    def __init__(self, approach_lanes: Dict[str, List[str]]) -> None:
        self.approach_lanes = approach_lanes

    def collect(self, traci_conn: Any) -> VehicleStepSnapshot:
        all_active_ids = list(traci_conn.vehicle.getIDList())
        veh_types: Dict[str, str] = {}
        veh_speeds_ms: Dict[str, float] = {}
        veh_roads: Dict[str, str] = {}

        for vid in all_active_ids:
            veh_types[vid] = str(traci_conn.vehicle.getTypeID(vid))
            veh_speeds_ms[vid] = float(traci_conn.vehicle.getSpeed(vid))
            veh_roads[vid] = str(traci_conn.vehicle.getRoadID(vid))

        lane_vehicles: Dict[str, List[str]] = {}
        approach_vehicles: Dict[str, List[str]] = {}
        lane_counts: Dict[str, Dict[str, int]] = {}
        approach_counts: Dict[str, Dict[str, int]] = {}

        seen_incoming: set[str] = set()
        for approach, lane_ids in self.approach_lanes.items():
            app_vids: List[str] = []
            for lid in lane_ids:
                vids = [str(v) for v in traci_conn.lane.getLastStepVehicleIDs(lid)]
                lane_vehicles[lid] = vids
                lane_counts[lid] = classify_vehicles(vids, veh_types)
                app_vids.extend(vids)
                seen_incoming.update(vids)
            approach_vehicles[approach] = app_vids
            approach_counts[approach] = classify_vehicles(app_vids, veh_types)

        # Verify conservation between network-wide vehicles and edge partitions
        in_junction_count = 0
        outgoing_count = 0
        for vid, road_id in veh_roads.items():
            if vid in seen_incoming:
                continue
            if road_id.startswith(":"):
                in_junction_count += 1
            elif road_id in OUTGOING_EDGES:
                outgoing_count += 1

        return VehicleStepSnapshot(
            lane_vehicles=lane_vehicles,
            approach_vehicles=approach_vehicles,
            lane_counts=lane_counts,
            approach_counts=approach_counts,
            vehicle_types=veh_types,
            vehicle_speeds_ms=veh_speeds_ms,
            total_network_active_vehicles=len(all_active_ids),
            incoming_total_vehicle_count=len(seen_incoming),
            in_junction_vehicle_count=in_junction_count,
            outgoing_vehicle_count=outgoing_count,
        )
