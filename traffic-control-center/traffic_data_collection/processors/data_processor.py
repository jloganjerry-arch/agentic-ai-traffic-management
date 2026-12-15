"""Combines all 6 TraCI collectors into typed approach-wise and lane-wise step records."""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

DATA_COLLECTION_DIR = Path(__file__).resolve().parent.parent
if str(DATA_COLLECTION_DIR) not in sys.path:
    sys.path.insert(0, str(DATA_COLLECTION_DIR))

from collectors.density_collector import DensityCollector  # noqa: E402
from collectors.queue_collector import QueueCollector  # noqa: E402
from collectors.signal_collector import SignalCollector  # noqa: E402
from collectors.speed_collector import SpeedCollector  # noqa: E402
from collectors.vehicle_collector import BUCKET_COLUMNS, VehicleCollector  # noqa: E402
from collectors.waiting_time_collector import WaitingTimeCollector  # noqa: E402


APPROACH_ORDER = ("North", "South", "East", "West")

COMMON_COLUMNS: List[str] = [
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


class StepDataProcessor:
    """Queries all six TraCI collectors at each sampled step and emits structured records."""

    def __init__(
        self,
        simulation_id: str,
        seed: int,
        road_configuration: str,
        traffic_scenario: str,
        approach_lanes: Dict[str, List[str]],
        lane_lengths_m: Dict[str, float],
        base_timestamp_utc: datetime | None = None,
        tls_id: str = "J_CENTER",
    ) -> None:
        self.simulation_id = simulation_id
        self.seed = int(seed)
        self.road_configuration = road_configuration
        self.traffic_scenario = traffic_scenario
        self.approach_lanes = approach_lanes
        self.lane_lengths_m = lane_lengths_m
        self.base_timestamp_utc = base_timestamp_utc or datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        self.vehicle_collector = VehicleCollector(approach_lanes)
        self.speed_collector = SpeedCollector()
        self.wait_collector = WaitingTimeCollector()
        self.queue_collector = QueueCollector(approach_lanes)
        self.density_collector = DensityCollector(approach_lanes, lane_lengths_m)
        self.signal_collector = SignalCollector(tls_id=tls_id)

    def _step_timestamp(self, sim_time_s: float) -> str:
        ts = self.base_timestamp_utc + timedelta(seconds=float(sim_time_s))
        return ts.strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def _approach_lane_span(lane_ids: List[str]) -> str:
        # e.g., N_in_1..2 or N_in_1..3
        prefix = lane_ids[0].rsplit("_", 1)[0]
        return f"{prefix}[1..{len(lane_ids)}]"

    def collect_step(self, traci_conn: Any, sim_time_s: float) -> Dict[str, Any]:
        veh_snap = self.vehicle_collector.collect(traci_conn)
        all_incoming_ids = [
            vid for app in APPROACH_ORDER for vid in veh_snap.approach_vehicles[app]
        ]

        # Enforce exact conservation on incoming approaches & network partition
        assert len(all_incoming_ids) == veh_snap.incoming_total_vehicle_count, (
            "Double-counted or missed incoming vehicle across approaches"
        )
        assert (
            veh_snap.incoming_total_vehicle_count
            + veh_snap.in_junction_vehicle_count
            + veh_snap.outgoing_vehicle_count
            == veh_snap.total_network_active_vehicles
        ), "Active vehicle partition mismatch across incoming/junction/outgoing edges"

        speed_stats = self.speed_collector.collect(
            veh_snap.approach_vehicles,
            veh_snap.lane_vehicles,
            veh_snap.vehicle_speeds_ms,
        )
        wait_stats = self.wait_collector.collect(
            traci_conn,
            veh_snap.approach_vehicles,
            veh_snap.lane_vehicles,
            all_incoming_ids,
        )
        queue_stats = self.queue_collector.collect(
            traci_conn,
            veh_snap.approach_vehicles,
            veh_snap.lane_vehicles,
            veh_snap.vehicle_speeds_ms,
            veh_snap.vehicle_types,
        )
        density_stats = self.density_collector.collect(
            veh_snap.approach_counts,
            veh_snap.lane_counts,
        )
        sig_stats = self.signal_collector.collect(traci_conn, sim_time_s)
        iso_ts = self._step_timestamp(sim_time_s)

        approach_rows: List[Dict[str, Any]] = []
        lane_rows: List[Dict[str, Any]] = []

        for app in APPROACH_ORDER:
            lids = self.approach_lanes[app]
            row = {
                "simulation_id": self.simulation_id,
                "timestamp": iso_ts,
                "simulation_time_s": float(sim_time_s),
                "random_seed": self.seed,
                "road_configuration": self.road_configuration,
                "traffic_scenario": self.traffic_scenario,
                "approach": app,
                "lane_id": self._approach_lane_span(lids),
                **veh_snap.approach_counts[app],
                **speed_stats["approaches"][app],
                **wait_stats["approaches"][app],
                **queue_stats["approaches"][app],
                **density_stats["approaches"][app],
                **sig_stats,
            }
            approach_rows.append(row)

            for lid in lids:
                lrow = {
                    "simulation_id": self.simulation_id,
                    "timestamp": iso_ts,
                    "simulation_time_s": float(sim_time_s),
                    "random_seed": self.seed,
                    "road_configuration": self.road_configuration,
                    "traffic_scenario": self.traffic_scenario,
                    "approach": app,
                    "lane_id": lid,
                    **veh_snap.lane_counts[lid],
                    **speed_stats["lanes"][lid],
                    **wait_stats["lanes"][lid],
                    **queue_stats["lanes"][lid],
                    **density_stats["lanes"][lid],
                    **sig_stats,
                }
                lane_rows.append(lrow)

        return {
            "approach_rows": approach_rows,
            "lane_rows": lane_rows,
            "network_partition": {
                "total_network_active_vehicles": veh_snap.total_network_active_vehicles,
                "incoming_total_vehicle_count": veh_snap.incoming_total_vehicle_count,
                "in_junction_vehicle_count": veh_snap.in_junction_vehicle_count,
                "outgoing_vehicle_count": veh_snap.outgoing_vehicle_count,
            },
            "incoming_vehicle_speeds_ms": [veh_snap.vehicle_speeds_ms[v] for v in all_incoming_ids],
            "incoming_vehicle_waits_s": [wait_stats["vehicle_waiting_s"][v] for v in all_incoming_ids],
            "incoming_vehicle_acc_waits_s": [
                wait_stats["vehicle_accumulated_waiting_s"][v] for v in all_incoming_ids
            ],
        }
