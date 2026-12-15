"""Modular traffic signal controller interface for Module 1 (and future AI modules).

Module 1 uses FixedTime6PhaseController by default so future AI / optimization
controllers can plug into SimulationManager via BaseIntersectionSignalController
without modifying the SUMO environment or route pipeline.
"""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


logger = logging.getLogger(__name__)

PHASE_ORDER = [
    "NS_GREEN",
    "NS_YELLOW",
    "ALL_RED_NS_TO_EW",
    "EW_GREEN",
    "EW_YELLOW",
    "ALL_RED_EW_TO_NS",
]


@dataclass
class PhaseTransitionRecord:
    sim_time_s: float
    step_idx: int
    phase_index: int
    phase_name: str
    ryg_state: str
    duration_s: float


class BaseIntersectionSignalController(ABC):
    """Abstract signal controller contract for four-way SUMO intersections."""

    @abstractmethod
    def initialize(self, traci_conn: Any, tls_id: str, net_metadata: Dict[str, Any]) -> None:
        """Install signal logic on the live SUMO junction and reset internal tracking."""

    @abstractmethod
    def step(self, sim_time_s: float, step_idx: int, traci_conn: Any) -> Dict[str, Any]:
        """Observe current step, enforce safety invariants, and return status metadata."""

    @abstractmethod
    def set_phase_durations(self, ns_green_s: int, ew_green_s: int) -> None:
        """Hook for future AI controllers to update corridor green durations."""

    @abstractmethod
    def get_transition_history(self) -> List[PhaseTransitionRecord]:
        """Return ordered phase transition records observed during the run."""


class FixedTime6PhaseController(BaseIntersectionSignalController):
    """Configurable conflict-free 6-phase fixed-time controller for J_CENTER."""

    def __init__(
        self,
        ns_green_s: int = 35,
        ew_green_s: int = 35,
        yellow_s: int = 3,
        all_red_s: int = 2,
    ) -> None:
        if ns_green_s < 5 or ew_green_s < 5:
            raise ValueError("Green durations must be >= 5 s")
        if yellow_s < 1 or all_red_s < 1:
            raise ValueError("Yellow and all-red clearance durations must be >= 1 s")
        self.ns_green_s = int(ns_green_s)
        self.ew_green_s = int(ew_green_s)
        self.yellow_s = int(yellow_s)
        self.all_red_s = int(all_red_s)

        self._tls_id: str = "J_CENTER"
        self._ns_indices: List[int] = []
        self._ew_indices: List[int] = []
        self._phase_states: Dict[str, str] = {}
        self._last_phase_idx: Optional[int] = None
        self._transitions: List[PhaseTransitionRecord] = []
        self._conflict_violations: int = 0

    def set_phase_durations(self, ns_green_s: int, ew_green_s: int) -> None:
        self.ns_green_s = int(ns_green_s)
        self.ew_green_s = int(ew_green_s)

    def verify_no_conflicting_greens(self, ryg_state: str) -> bool:
        """Return True iff NS and EW vehicle links are not simultaneously green or yellow."""
        ns_active = any(ryg_state[i] in ("G", "g", "y") for i in self._ns_indices)
        ew_active = any(ryg_state[i] in ("G", "g", "y") for i in self._ew_indices)
        return not (ns_active and ew_active)

    def initialize(self, traci_conn: Any, tls_id: str, net_metadata: Dict[str, Any]) -> None:
        self._tls_id = tls_id
        self._ns_indices = list(net_metadata["ns_link_indices"])
        self._ew_indices = list(net_metadata["ew_link_indices"])
        self._phase_states = dict(net_metadata["tls_metadata"]["phases"])
        self._last_phase_idx = None
        self._transitions = []
        self._conflict_violations = 0

        durations = {
            "NS_GREEN": float(self.ns_green_s),
            "NS_YELLOW": float(self.yellow_s),
            "ALL_RED_NS_TO_EW": float(self.all_red_s),
            "EW_GREEN": float(self.ew_green_s),
            "EW_YELLOW": float(self.yellow_s),
            "ALL_RED_EW_TO_NS": float(self.all_red_s),
        }

        phases = []
        for pname in PHASE_ORDER:
            state_str = self._phase_states[pname]
            if not self.verify_no_conflicting_greens(state_str):
                raise ValueError(f"Conflicting green states in {pname}: {state_str}")
            dur = durations[pname]
            phases.append(
                traci_conn.trafficlight.Phase(
                    duration=dur,
                    state=state_str,
                    minDur=dur,
                    maxDur=dur,
                    name=pname,
                )
            )

        logic = traci_conn.trafficlight.Logic(
            programID="module1_fixed_6phase",
            type=0,
            currentPhaseIndex=0,
            phases=phases,
        )
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            traci_conn.trafficlight.setCompleteRedYellowGreenDefinition(self._tls_id, logic)
        traci_conn.trafficlight.setProgram(self._tls_id, "module1_fixed_6phase")
        traci_conn.trafficlight.setPhase(self._tls_id, 0)
        logger.info(
            "Initialized 6-phase TLS on %s (NS=%ds, EW=%ds, Y=%ds, AR=%ds)",
            self._tls_id,
            self.ns_green_s,
            self.ew_green_s,
            self.yellow_s,
            self.all_red_s,
        )

    def step(self, sim_time_s: float, step_idx: int, traci_conn: Any) -> Dict[str, Any]:
        phase_idx = int(traci_conn.trafficlight.getPhase(self._tls_id))
        ryg_state = str(traci_conn.trafficlight.getRedYellowGreenState(self._tls_id))
        phase_name = PHASE_ORDER[phase_idx] if 0 <= phase_idx < len(PHASE_ORDER) else f"PHASE_{phase_idx}"

        conflict_free = self.verify_no_conflicting_greens(ryg_state)
        if not conflict_free:
            self._conflict_violations += 1
            logger.error("CONFLICTING GREEN DETECTED at t=%.1fs: %s", sim_time_s, ryg_state)

        if self._last_phase_idx != phase_idx:
            dur = float(traci_conn.trafficlight.getPhaseDuration(self._tls_id))
            self._transitions.append(
                PhaseTransitionRecord(
                    sim_time_s=sim_time_s,
                    step_idx=step_idx,
                    phase_index=phase_idx,
                    phase_name=phase_name,
                    ryg_state=ryg_state,
                    duration_s=dur,
                )
            )
            self._last_phase_idx = phase_idx

        return {
            "phase_index": phase_idx,
            "phase_name": phase_name,
            "ryg_state": ryg_state,
            "conflict_free": conflict_free,
            "conflict_violations": self._conflict_violations,
        }

    def get_transition_history(self) -> List[PhaseTransitionRecord]:
        return list(self._transitions)

    @property
    def conflict_violations(self) -> int:
        return self._conflict_violations


def load_network_metadata(metadata_path: Path) -> Dict[str, Any]:
    return json.loads(metadata_path.read_text(encoding="utf-8"))
