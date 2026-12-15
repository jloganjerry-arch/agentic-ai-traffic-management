"""Traffic signal state collector tracking phase, RYG string, direction, remaining time & transitions."""

from __future__ import annotations

from typing import Any, Dict, List, Optional


PHASE_NAMES = (
    "NS_GREEN",
    "NS_YELLOW",
    "ALL_RED_NS_TO_EW",
    "EW_GREEN",
    "EW_YELLOW",
    "ALL_RED_EW_TO_NS",
)


def resolve_active_green_direction(phase_name: str) -> str:
    if phase_name == "NS_GREEN":
        return "NS"
    if phase_name == "EW_GREEN":
        return "EW"
    if "YELLOW" in phase_name:
        return "YELLOW_CLEARANCE"
    return "ALL_RED"


class SignalCollector:
    """Extracts live TLS phase metadata, remaining duration, and transition history."""

    def __init__(self, tls_id: str = "J_CENTER") -> None:
        self.tls_id = tls_id
        self._last_phase_idx: Optional[int] = None
        self.transition_events: List[Dict[str, Any]] = []

    def collect(self, traci_conn: Any, sim_time_s: float) -> Dict[str, Any]:
        phase_idx = int(traci_conn.trafficlight.getPhase(self.tls_id))
        ryg_state = str(traci_conn.trafficlight.getRedYellowGreenState(self.tls_id))
        phase_name = PHASE_NAMES[phase_idx] if 0 <= phase_idx < len(PHASE_NAMES) else f"PHASE_{phase_idx}"
        next_switch_s = float(traci_conn.trafficlight.getNextSwitch(self.tls_id))
        remaining_s = round(max(0.0, next_switch_s - sim_time_s), 3)
        active_dir = resolve_active_green_direction(phase_name)

        if self._last_phase_idx != phase_idx:
            self.transition_events.append(
                {
                    "sim_time_s": sim_time_s,
                    "phase_index": phase_idx,
                    "phase_name": phase_name,
                    "ryg_state": ryg_state,
                    "active_green_direction": active_dir,
                    "configured_duration_s": float(traci_conn.trafficlight.getPhaseDuration(self.tls_id)),
                }
            )
            self._last_phase_idx = phase_idx

        return {
            "traffic_signal_phase": phase_name,
            "traffic_signal_state": ryg_state,
            "active_green_direction": active_dir,
            "remaining_phase_duration_s": remaining_s,
        }
