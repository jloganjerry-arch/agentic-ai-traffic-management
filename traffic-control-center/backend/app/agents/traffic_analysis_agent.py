import time
from datetime import datetime
from typing import Dict, Any, List
from app.data_providers.schemas import TrafficState

class TrafficAnalysisAgent:
    """Agent 2: Analyzes congestion patterns, density rankings, and queue severity per approach."""

    def __init__(self):
        self.id = "agent-2"
        self.name = "Traffic Analysis Agent"
        self.role = "Congestion & Pattern Analytics"

    def analyze_patterns(self, state: TrafficState, monitoring_res: Dict[str, Any] = None, decision_id: str = "DEC-LIVE-001") -> Dict[str, Any]:
        start_t = time.perf_counter()
        mon_approaches = (monitoring_res or {}).get("approach_stats", {})

        approach_list = []
        for app in state.approaches:
            mon_entry = mon_approaches.get(app.approach, {})
            measured_wait_s = round(
                float(getattr(app, "avg_wait_s", mon_entry.get("avg_wait_s", 0.0))),
                2,
            )

            if app.queue_len >= 30.0 or app.density >= 40.0:
                severity = "HIGH"
            elif app.queue_len >= 12.0 or app.density >= 20.0:
                severity = "MEDIUM"
            else:
                severity = "LOW"

            approach_list.append({
                "approach": app.approach,
                "vehicle_count": app.vehicle_count,
                "queue_m": app.queue_len,
                "density": app.density,
                "waiting_s": measured_wait_s,
                "avg_wait_s": measured_wait_s,
                "speed_kmh": app.avg_speed,
                "severity": severity
            })

        sorted_ranking = sorted(approach_list, key=lambda x: (x["density"], x["avg_wait_s"], x["queue_m"]), reverse=True)
        busiest = sorted_ranking[0] if sorted_ranking else {
            "approach": "North (N-Bound)",
            "severity": "LOW",
            "vehicle_count": 0,
            "queue_m": 0.0,
            "density": 0.0,
            "avg_wait_s": 0.0,
        }

        overall_congestion = state.overview.current_congestion
        overall_avg_wait_s = round(float(getattr(state.overview, "avg_waiting_time_s", 0.0)), 2)
        exec_ms = round((time.perf_counter() - start_t) * 1000.0, 3)

        reasoning = (
            f"Approach {busiest['approach']} identified as primary bottleneck with "
            f"{busiest['vehicle_count']} vehicles, {busiest.get('avg_wait_s', 0.0)}s mean wait, "
            f"{busiest['queue_m']}m est. queue, and {busiest['density']} v/km density."
        )

        return {
            "agent_id": self.id,
            "status": "ACTIVE",
            "current_task": "Analyzing Approach Congestion, Density & Wait Time",
            "execution_time_ms": exec_ms,
            "latency_ms": exec_ms,
            "last_execution": datetime.now().strftime("%H:%M:%S"),
            "decision_id": decision_id,
            "processing_stage": "Analysis",
            "congestion_level": overall_congestion,
            "overall_avg_wait_s": overall_avg_wait_s,
            "busiest_direction": busiest["approach"],
            "ranking": sorted_ranking,
            "reasoning": reasoning
        }
