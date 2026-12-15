"""Traffic density collector (veh/km and veh/km/lane) using true TraCI lane lengths."""

from __future__ import annotations

from typing import Dict, List


class DensityCollector:
    """Calculates spatial traffic density along incoming road approaches and lanes.

    - Lane density (`veh/km`): vehicle_count_on_lane / (lane_length_m / 1000)
    - Approach corridor density (`traffic_density_veh_per_km`):
        total_approach_vehicles / (mean_approach_edge_length_m / 1000)
    - Per-lane normalized approach density (`lane_density_veh_per_km_per_lane`):
        total_approach_vehicles / (sum_of_vehicle_lane_lengths_m / 1000)
    """

    def __init__(
        self,
        approach_lanes: Dict[str, List[str]],
        lane_lengths_m: Dict[str, float],
    ) -> None:
        self.approach_lanes = approach_lanes
        self.lane_lengths_m = lane_lengths_m

    def collect(
        self,
        approach_counts: Dict[str, Dict[str, int]],
        lane_counts: Dict[str, Dict[str, int]],
    ) -> Dict[str, Dict[str, Dict[str, float]]]:
        lane_density: Dict[str, Dict[str, float]] = {}
        for lid, cdict in lane_counts.items():
            length_km = max(self.lane_lengths_m[lid] / 1000.0, 1e-6)
            dens = float(cdict["total_vehicle_count"]) / length_km
            lane_density[lid] = {
                "traffic_density_veh_per_km": round(dens, 3),
                "lane_density_veh_per_km_per_lane": round(dens, 3),
            }

        approach_density: Dict[str, Dict[str, float]] = {}
        for app, lane_ids in self.approach_lanes.items():
            edge_length_km = max(
                (sum(self.lane_lengths_m[lid] for lid in lane_ids) / len(lane_ids)) / 1000.0,
                1e-6,
            )
            total_lane_km = max(sum(self.lane_lengths_m[lid] for lid in lane_ids) / 1000.0, 1e-6)
            veh_n = float(approach_counts[app]["total_vehicle_count"])
            approach_density[app] = {
                "traffic_density_veh_per_km": round(veh_n / edge_length_km, 3),
                "lane_density_veh_per_km_per_lane": round(veh_n / total_lane_km, 3),
            }

        return {"lanes": lane_density, "approaches": approach_density}
