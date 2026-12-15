"""Queue collector separating halted vehicle count (vehicles) from physical queue length (metres).

Halted vehicle definition: vehicle speed < 0.1 m/s on monitored incoming lanes.
Estimated physical queue length (metres):
    sum_{v in halted} (traci.vehicle.getLength(v) + traci.vehicle.getMinGap(v))
This uses each halted vehicle's true SUMO length + standstill gap so heavy buses/trucks
and narrow two-wheelers contribute proportionally without confusing vehicle counts with metres.
"""

from __future__ import annotations

from typing import Any, Dict, List


HALTING_SPEED_THRESHOLD_MS = 0.1


class QueueCollector:
    """Computes halted vehicle counts and physical queue lengths (m) per lane and approach."""

    def __init__(self, approach_lanes: Dict[str, List[str]]) -> None:
        self.approach_lanes = approach_lanes
        self._length_cache: Dict[str, float] = {}
        self._mingap_cache: Dict[str, float] = {}

    def _space_footprint_m(self, traci_conn: Any, vid: str, vtype: str) -> float:
        if vtype not in self._length_cache:
            self._length_cache[vtype] = float(traci_conn.vehicle.getLength(vid))
            self._mingap_cache[vtype] = float(traci_conn.vehicle.getMinGap(vid))
        return self._length_cache[vtype] + self._mingap_cache[vtype]

    def collect(
        self,
        traci_conn: Any,
        approach_vehicles: Dict[str, List[str]],
        lane_vehicles: Dict[str, List[str]],
        veh_speeds_ms: Dict[str, float],
        veh_types: Dict[str, str],
    ) -> Dict[str, Dict[str, Dict[str, float]]]:
        lane_stats: Dict[str, Dict[str, float]] = {}
        for lid, vids in lane_vehicles.items():
            halted = [v for v in vids if veh_speeds_ms.get(v, 0.0) < HALTING_SPEED_THRESHOLD_MS]
            q_len_m = sum(
                self._space_footprint_m(traci_conn, v, veh_types[v]) for v in halted
            )
            lane_stats[lid] = {
                "halted_vehicle_count": len(halted),
                "estimated_queue_length_m": round(q_len_m, 3),
            }

        approach_stats: Dict[str, Dict[str, float]] = {}
        for app, lane_ids in self.approach_lanes.items():
            app_halted = sum(int(lane_stats[lid]["halted_vehicle_count"]) for lid in lane_ids)
            app_q_m = sum(float(lane_stats[lid]["estimated_queue_length_m"]) for lid in lane_ids)
            approach_stats[app] = {
                "halted_vehicle_count": app_halted,
                "estimated_queue_length_m": round(app_q_m, 3),
            }

        return {"lanes": lane_stats, "approaches": approach_stats}
