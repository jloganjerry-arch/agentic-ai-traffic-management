"""Vehicle waiting time collector (seconds) using live TraCI measurements."""

from __future__ import annotations

from typing import Any, Dict, List


def _summarize_waits(
    veh_ids: List[str],
    curr_waits: Dict[str, float],
    acc_waits: Dict[str, float],
) -> Dict[str, float]:
    if not veh_ids:
        return {
            "average_waiting_time_s": 0.0,
            "total_waiting_time_s": 0.0,
            "total_accumulated_waiting_time_s": 0.0,
        }
    tot_curr = sum(curr_waits[vid] for vid in veh_ids)
    tot_acc = sum(acc_waits[vid] for vid in veh_ids)
    return {
        "average_waiting_time_s": round(tot_curr / len(veh_ids), 3),
        "total_waiting_time_s": round(tot_curr, 3),
        "total_accumulated_waiting_time_s": round(tot_acc, 3),
    }


class WaitingTimeCollector:
    """Extracts individual waiting time (s) and accumulated waiting time (s) via TraCI."""

    def collect(
        self,
        traci_conn: Any,
        approach_vehicles: Dict[str, List[str]],
        lane_vehicles: Dict[str, List[str]],
        all_incoming_ids: List[str],
    ) -> Dict[str, Any]:
        curr_waits: Dict[str, float] = {}
        acc_waits: Dict[str, float] = {}
        for vid in all_incoming_ids:
            curr_waits[vid] = float(traci_conn.vehicle.getWaitingTime(vid))
            acc_waits[vid] = float(traci_conn.vehicle.getAccumulatedWaitingTime(vid))

        return {
            "vehicle_waiting_s": curr_waits,
            "vehicle_accumulated_waiting_s": acc_waits,
            "lanes": {
                lid: _summarize_waits(vids, curr_waits, acc_waits)
                for lid, vids in lane_vehicles.items()
            },
            "approaches": {
                app: _summarize_waits(vids, curr_waits, acc_waits)
                for app, vids in approach_vehicles.items()
            },
        }
