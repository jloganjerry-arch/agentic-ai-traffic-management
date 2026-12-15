"""Speed statistics collector (km/h) from live TraCI vehicle kinematics."""

from __future__ import annotations

from typing import Dict, List


MS_TO_KMH = 3.6


def compute_speed_stats(veh_ids: List[str], veh_speeds_ms: Dict[str, float]) -> Dict[str, float]:
    """Compute average, minimum, and maximum speeds in km/h for a vehicle subset."""
    if not veh_ids:
        return {
            "average_speed_kmh": 0.0,
            "min_speed_kmh": 0.0,
            "max_speed_kmh": 0.0,
        }
    speeds_kmh = [max(0.0, veh_speeds_ms[vid] * MS_TO_KMH) for vid in veh_ids]
    return {
        "average_speed_kmh": round(sum(speeds_kmh) / len(speeds_kmh), 3),
        "min_speed_kmh": round(min(speeds_kmh), 3),
        "max_speed_kmh": round(max(speeds_kmh), 3),
    }


class SpeedCollector:
    """Computes lane-level and approach-level speed summaries from TraCI vehicle speeds."""

    def collect(
        self,
        approach_vehicles: Dict[str, List[str]],
        lane_vehicles: Dict[str, List[str]],
        veh_speeds_ms: Dict[str, float],
    ) -> Dict[str, Dict[str, Dict[str, float]]]:
        return {
            "lanes": {
                lid: compute_speed_stats(vids, veh_speeds_ms)
                for lid, vids in lane_vehicles.items()
            },
            "approaches": {
                app: compute_speed_stats(vids, veh_speeds_ms)
                for app, vids in approach_vehicles.items()
            },
        }
