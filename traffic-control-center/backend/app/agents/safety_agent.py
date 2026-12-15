"""
Traffic Safety Agent (Agent 5 - Phase 8).
Responsibility: "IS IT SAFE TO PERFORM THIS TRANSITION RIGHT NOW?"

The Safety Agent is the FINAL INTELLIGENCE GATEKEEPER directly preceding
the Python Signal Controller.
Verifies physical clearance, vehicle stopping distances, dilemma zones,
platoon transit safety, intersection occupancy, and enforces mandatory
yellow/all-red clearance sequencing.

STRICT ARCHITECTURAL RULE:
Analytical prototype safety decision model. Does NOT claim real-world accident prevention.
The Safety Agent does NOT publish MQTT.
The Safety Agent does NOT control ESP32.
The Safety Agent does NOT directly execute a signal transition.
The Python Signal Controller remains the sole physical signal execution authority.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from app.models.traffic_data import (
    Direction,
    SignalPhase,
    ApproachingVehicle,
    JunctionTrafficState,
)
from app.models.analysis_data import JunctionAnalysisState
from app.models.supervisor_data import (
    SupervisorDecisionStatus,
    SupervisorDecision,
)
from app.models.safety_data import (
    SafetyStatus,
    PhaseTransitionStep,
    SafetyCheckResult,
    SafetyVerdict,
)


class SafetyConfig(BaseModel):
    """
    Configurable prototype safety parameters.
    NOTE: All safety calculations and thresholds are configurable prototype model
    assumptions for this academic project and do NOT constitute real-world road-safety
    certification or standards compliance.
    """
    reaction_time_s: float = Field(1.0, description="Model assumption: driver perception-reaction time (s)")
    braking_deceleration_mps2: float = Field(3.5, description="Model assumption: braking deceleration (m/s^2)")
    fast_vehicle_threshold_kmh: float = Field(45.0, description="Speed above which dilemma-zone checks are enforced (km/h)")
    max_junction_occupancy: float = Field(0.15, description="Maximum aggregate conflict-box occupied ratio before transition")
    max_conflicting_lane_occupancy: float = Field(0.15, description="Maximum peak single-lane occupied ratio on conflicting internal movement")
    max_consecutive_safety_holds: int = Field(3, description="Maximum consecutive phase-hold vetoes before bounded clearance recovery")
    default_yellow_duration_s: float = Field(3.0, description="Mandatory yellow clearance duration in seconds")
    default_all_red_duration_s: float = Field(2.0, description="Mandatory all-red clearance duration in seconds")


class TrafficSafetyAgent:
    """
    Agent 5: Physical clearance & transition safety gatekeeper.
    Answers: 'IS IT SAFE TO PERFORM THIS TRANSITION RIGHT NOW?'
    """

    def __init__(
        self,
        agent_id: str = "agent-5",
        safety_config: Optional[SafetyConfig] = None,
    ):
        self.id = agent_id
        self.name = "Traffic Safety Agent"
        self.role = "Physical Clearance & Transition Safety Gatekeeper"
        self.responsibility = "IS IT SAFE TO PERFORM THIS TRANSITION RIGHT NOW?"
        self.config = safety_config or SafetyConfig()

    # ========================================================================
    # 1. Physics Calculations: Unit Conversion & Stopping Distance
    # ========================================================================

    @staticmethod
    def kmh_to_mps(speed_kmh: float) -> float:
        """Converts speed cleanly from km/h to m/s (m/s = km/h / 3.6)."""
        return max(0.0, float(speed_kmh or 0.0)) / 3.6

    def compute_stopping_distance(self, speed_kmh: float) -> float:
        """
        Calculates deterministic prototype stopping distance after explicit km/h -> m/s conversion:
          speed_mps = speed_kmh / 3.6
          reaction_distance = speed_mps * reaction_time_s
          braking_distance = speed_mps^2 / (2 * braking_deceleration_mps2)
          stopping_distance = reaction_distance + braking_distance
        NOTE: Relies on documented model assumptions; does not certify physical road safety.
        """
        speed_mps = self.kmh_to_mps(speed_kmh)
        if speed_mps <= (0.5 / 3.6):
            return 0.0
        reaction_dist = speed_mps * self.config.reaction_time_s
        braking_dist = (speed_mps ** 2) / (2.0 * self.config.braking_deceleration_mps2)
        return round(reaction_dist + braking_dist, 2)

    # ========================================================================
    # 2. Corridor Mapping Helpers
    # ========================================================================

    @staticmethod
    def get_active_corridor_directions(phase: SignalPhase) -> List[Direction]:
        """Returns directions currently served by the active phase."""
        if phase in (SignalPhase.NS_GREEN, SignalPhase.NS_YELLOW):
            return [Direction.NORTH, Direction.SOUTH]
        elif phase in (SignalPhase.EW_GREEN, SignalPhase.EW_YELLOW):
            return [Direction.EAST, Direction.WEST]
        return []

    @staticmethod
    def get_corridor_yellow_phase(active_phase: SignalPhase) -> SignalPhase:
        """Returns the appropriate clearance yellow phase for the active green."""
        if active_phase in (SignalPhase.NS_GREEN, SignalPhase.NS_YELLOW):
            return SignalPhase.NS_YELLOW
        elif active_phase in (SignalPhase.EW_GREEN, SignalPhase.EW_YELLOW):
            return SignalPhase.EW_YELLOW
        return SignalPhase.ALL_RED

    # ========================================================================
    # 3. Master Transition Validation
    # ========================================================================

    def validate_transition(
        self,
        supervisor_decision: SupervisorDecision,
        monitoring_state: JunctionTrafficState,
        analysis_state: JunctionAnalysisState,
    ) -> SafetyVerdict:
        """
        Evaluates physical safety, vehicle stopping distances, dilemma zones,
        platoon safety, junction occupancy, and mutual exclusion.
        Outputs a SafetyVerdict with an approved execution sequence for the Signal Controller.
        """
        checks: List[SafetyCheckResult] = []
        curr_phase = monitoring_state.current_signal_phase
        target_phase = supervisor_decision.authorized_phase

        # --------------------------------------------------------------------
        # Rule 1: Upstream Supervisor Rejection Check
        # --------------------------------------------------------------------
        if supervisor_decision.status == SupervisorDecisionStatus.OVERRULED:
            checks.append(
                SafetyCheckResult(
                    check_name="UPSTREAM_SUPERVISOR_STATUS",
                    passed=False,
                    observed_value=0.0,
                    safe_threshold=1.0,
                    detail=f"Supervisor rejected recommendation: '{supervisor_decision.policy_rationale}'.",
                )
            )
            return SafetyVerdict(
                junction_id=monitoring_state.junction_id,
                timestamp=datetime.now(),
                data_source=monitoring_state.data_source,
                status=SafetyStatus.HOLD_CURRENT_PHASE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale="Recommendation rejected upstream by Supervisor Agent; no transition authorized by this recommendation.",
            )

        checks.append(
            SafetyCheckResult(
                check_name="UPSTREAM_SUPERVISOR_STATUS",
                passed=True,
                observed_value=1.0,
                safe_threshold=1.0,
                detail="Supervisor approved/modified recommendation.",
            )
        )

        # --------------------------------------------------------------------
        # Rule 2: Mutual Exclusion Safeguard
        # --------------------------------------------------------------------
        # Re-verify that NS_GREEN and EW_GREEN can NEVER be simultaneously active or authorized
        is_mutual_exclusion_violated = False
        if curr_phase == SignalPhase.NS_GREEN and target_phase == SignalPhase.EW_GREEN:
            # Normal phase transition (handled with sequence), not simultaneous assertion
            pass
        elif curr_phase == SignalPhase.EW_GREEN and target_phase == SignalPhase.NS_GREEN:
            # Normal phase transition
            pass
        elif "NS" in curr_phase.value and "EW" in curr_phase.value:
            is_mutual_exclusion_violated = True

        # Check if caller or raw state attempts illegal simultaneous green
        if curr_phase == SignalPhase.NS_GREEN and target_phase == SignalPhase.NS_GREEN and "EW_GREEN" in str(supervisor_decision.authorized_phase.value):
            is_mutual_exclusion_violated = True

        checks.append(
            SafetyCheckResult(
                check_name="MUTUAL_EXCLUSION",
                passed=not is_mutual_exclusion_violated,
                observed_value=1.0 if is_mutual_exclusion_violated else 0.0,
                safe_threshold=0.0,
                detail="Mutually exclusive green states verified." if not is_mutual_exclusion_violated else "CRITICAL: Conflicting greens asserted simultaneously!",
            )
        )

        if is_mutual_exclusion_violated:
            return SafetyVerdict(
                junction_id=monitoring_state.junction_id,
                timestamp=datetime.now(),
                data_source=monitoring_state.data_source,
                status=SafetyStatus.EMERGENCY_CLEARANCE_REQUIRED,
                is_safe=False,
                execution_sequence=[
                    PhaseTransitionStep(
                        phase=SignalPhase.ALL_RED,
                        duration_s=3.0,
                        purpose="EMERGENCY_ALL_RED_CLEARANCE",
                    )
                ],
                safety_checks=checks,
                safety_rationale="CRITICAL HAZARD: Mutual exclusion violation detected. Immediate trip to ALL_RED clearance required.",
            )

        # --------------------------------------------------------------------
        # Rule 3: Intersection Conflict Box Clearance Check
        # --------------------------------------------------------------------
        is_phase_switch = (curr_phase != target_phase)
        occupancy_passed = True
        occupancy_detail = "Conflict box occupancy within safe limits."

        if is_phase_switch:
            if monitoring_state.junction_occupancy > self.config.max_junction_occupancy:
                occupancy_passed = False
                occupancy_detail = (
                    f"Conflict box occupied (occupancy {monitoring_state.junction_occupancy:.2f} > "
                    f"safe limit {self.config.max_junction_occupancy:.2f}). Conflicting green delayed."
                )

        checks.append(
            SafetyCheckResult(
                check_name="INTERSECTION_OCCUPANCY",
                passed=occupancy_passed,
                observed_value=monitoring_state.junction_occupancy,
                safe_threshold=self.config.max_junction_occupancy,
                detail=occupancy_detail,
            )
        )

        if not occupancy_passed:
            return SafetyVerdict(
                junction_id=monitoring_state.junction_id,
                timestamp=datetime.now(),
                data_source=monitoring_state.data_source,
                status=SafetyStatus.HOLD_CURRENT_PHASE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale=f"Junction conflict box occupied ({monitoring_state.junction_occupancy:.2f} > {self.config.max_junction_occupancy:.2f}); transition delayed until conflict box clears.",
            )

        # --------------------------------------------------------------------
        # Rule 4: Dilemma-Zone & Platoon Safety Analysis
        # --------------------------------------------------------------------
        dilemma_passed = True
        dilemma_detail = "Approaching vehicles outside dilemma zone or safe to transition."
        hazard_reason = ""

        if is_phase_switch:
            active_dirs = self.get_active_corridor_directions(curr_phase)
            for d in active_dirs:
                d_data = monitoring_state.directions.get(d)
                d_analysis = analysis_state.directions.get(d)

                if not d_data:
                    continue

                # 4A. Platoon Safety Check (Consuming Analysis Agent's platoon output)
                if d_analysis and d_analysis.platoon.platoon_detected:
                    platoon = d_analysis.platoon
                    lead_eta = platoon.lead_vehicle_eta_s
                    lead_dist = platoon.lead_vehicle_distance_m
                    mean_spd = platoon.average_speed_kmh
                    stopping_dist = self.compute_stopping_distance(mean_spd)

                    # If fast approaching platoon (e.g. 60 km/h) is near or inside stopping/clearance window
                    # (ETA <= remaining_green + yellow_duration + 1.5s or distance <= stopping_dist + 25m)
                    clearance_time_window = monitoring_state.remaining_green_time + self.config.default_yellow_duration_s + 1.5
                    if lead_eta <= clearance_time_window or lead_dist <= (stopping_dist + 25.0):
                        dilemma_passed = False
                        hazard_reason = (
                            f"Fast approaching {d.value} platoon detected ({platoon.vehicle_count} vehicles at "
                            f"{mean_spd:.1f} km/h, Lead Distance: {lead_dist:.1f}m, Stopping Dist: {stopping_dist:.1f}m, "
                            f"ETA: {lead_eta:.1f}s, Remaining Green: {monitoring_state.remaining_green_time:.1f}s). "
                            "Immediate phase transition is currently unsafe; platoon may reach junction during transition."
                        )
                        dilemma_detail = hazard_reason
                        break

                # 4B. Individual Fast Vehicle Dilemma-Zone Check
                for veh in d_data.approaching_vehicle_details:
                    if veh.speed > self.config.fast_vehicle_threshold_kmh:
                        v_stop_dist = self.compute_stopping_distance(veh.speed)
                        # Vehicle is inside or near dilemma zone if distance is less than stopping distance
                        # while approaching at high speed, or ETA <= remaining green + yellow
                        clearance_cutoff = monitoring_state.remaining_green_time + self.config.default_yellow_duration_s
                        if veh.distance_to_junction < (v_stop_dist + 5.0) or veh.estimated_time_of_arrival <= clearance_cutoff:
                            dilemma_passed = False
                            hazard_reason = (
                                f"Fast vehicle {veh.vehicle_id} on {d.value} ({veh.speed:.1f} km/h, "
                                f"Dist: {veh.distance_to_junction:.1f}m, Stopping Dist: {v_stop_dist:.1f}m, "
                                f"ETA: {veh.estimated_time_of_arrival:.1f}s) in dilemma zone. "
                                "Immediate transition is unsafe."
                            )
                            dilemma_detail = hazard_reason
                            break

                if not dilemma_passed:
                    break

        checks.append(
            SafetyCheckResult(
                check_name="DILEMMA_ZONE_AND_PLATOON_SAFETY",
                passed=dilemma_passed,
                observed_value=0.0 if dilemma_passed else 1.0,
                safe_threshold=0.0,
                detail=dilemma_detail,
            )
        )

        if not dilemma_passed:
            return SafetyVerdict(
                junction_id=monitoring_state.junction_id,
                timestamp=datetime.now(),
                data_source=monitoring_state.data_source,
                status=SafetyStatus.HOLD_CURRENT_PHASE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale=hazard_reason,
            )

        # --------------------------------------------------------------------
        # Rule 5: Construct Mandatory Safe Execution Sequence
        # --------------------------------------------------------------------
        execution_sequence: List[PhaseTransitionStep] = []

        if is_phase_switch:
            # Mandatory sequence: Active Yellow -> ALL_RED -> Target Green
            yellow_phase = self.get_corridor_yellow_phase(curr_phase)
            execution_sequence = [
                PhaseTransitionStep(
                    phase=yellow_phase,
                    duration_s=self.config.default_yellow_duration_s,
                    purpose="YELLOW_CLEARANCE",
                ),
                PhaseTransitionStep(
                    phase=SignalPhase.ALL_RED,
                    duration_s=self.config.default_all_red_duration_s,
                    purpose="ALL_RED_CLEARANCE",
                ),
                PhaseTransitionStep(
                    phase=target_phase,
                    duration_s=supervisor_decision.authorized_duration_s,
                    purpose="TARGET_GREEN",
                ),
            ]
            checks.append(
                SafetyCheckResult(
                    check_name="MANDATORY_SEQUENCE_INTEGRITY",
                    passed=True,
                    observed_value=float(len(execution_sequence)),
                    safe_threshold=3.0,
                    detail=f"3-step sequence generated: {yellow_phase.value} ({self.config.default_yellow_duration_s}s) -> ALL_RED ({self.config.default_all_red_duration_s}s) -> {target_phase.value} ({supervisor_decision.authorized_duration_s}s).",
                )
            )
            rationale = "Safe to execute phase transition with mandatory yellow and all-red clearances."
        else:
            # Green Extension on active green: maintain current green without yellow/all-red
            execution_sequence = [
                PhaseTransitionStep(
                    phase=target_phase,
                    duration_s=supervisor_decision.authorized_duration_s,
                    purpose="EXTENDED_GREEN",
                )
            ]
            checks.append(
                SafetyCheckResult(
                    check_name="GREEN_EXTENSION_SAFETY",
                    passed=True,
                    observed_value=supervisor_decision.authorized_extension_s,
                    safe_threshold=0.0,
                    detail=f"Green extension of +{supervisor_decision.authorized_extension_s:.1f}s verified safe to continue.",
                )
            )
            rationale = "Safe to execute green extension on active corridor."

        return SafetyVerdict(
            junction_id=monitoring_state.junction_id,
            timestamp=datetime.now(),
            data_source=monitoring_state.data_source,
            status=SafetyStatus.SAFE_TO_EXECUTE,
            is_safe=True,
            execution_sequence=execution_sequence,
            safety_checks=checks,
            safety_rationale=rationale,
        )

    def get_summary(self, verdict: SafetyVerdict) -> Dict[str, Any]:
        """Serializes safety verdict for the Python Signal Controller and dashboard."""
        return {
            "agent_id": self.id,
            "agent_name": self.name,
            "stage": "Safety",
            "question_answered": self.responsibility,
            "junction_id": verdict.junction_id,
            "data_source": verdict.data_source,
            "timestamp": verdict.timestamp.isoformat(),
            "status": verdict.status.value,
            "is_safe": verdict.is_safe,
            "safety_rationale": verdict.safety_rationale,
            "prototype_disclaimer": verdict.prototype_disclaimer,
            "execution_sequence": [step.model_dump() for step in verdict.execution_sequence],
            "safety_checks": [check.model_dump() for check in verdict.safety_checks],
        }

    # ========================================================================
    # 4. Live Multi-Agent Pipeline Validation Bridge (TrafficState -> SafetyVerdict)
    # ========================================================================

    @staticmethod
    def _corridor_from_phase_str(phase_str: str) -> str:
        up = (phase_str or "").upper()
        if "NS" in up:
            return "NS"
        if "WE" in up or "EW" in up:
            return "EW"
        return "ALL_RED"

    @staticmethod
    def _parse_signal_phase(phase_str: str) -> SignalPhase:
        up = (phase_str or "").upper().replace("-", " ").strip()
        if "NS YELLOW" in up:
            return SignalPhase.NS_YELLOW
        if "WE YELLOW" in up or "EW YELLOW" in up:
            return SignalPhase.EW_YELLOW
        if "NS GREEN" in up:
            return SignalPhase.NS_GREEN
        if "WE GREEN" in up or "EW GREEN" in up:
            return SignalPhase.EW_GREEN
        if "ALL RED" in up:
            return SignalPhase.ALL_RED
        return SignalPhase.NS_GREEN

    def evaluate_live_step(
        self,
        state: Any,
        ana_res: Dict[str, Any],
        opt_res: Dict[str, Any],
        sup_res: Dict[str, Any],
        consecutive_holds: int = 0,
        elapsed_green_s: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Evaluates live SUMO / Camera TrafficState telemetry + Supervisor authorization
        and produces a deterministic SafetyVerdict summary without touching MQTT,
        SUMO actuation, or ESP32 GPIO pins directly.
        """
        import time
        t0 = time.perf_counter()

        overview = getattr(state, "overview", None)
        source_tag = getattr(state, "source", "sumo_simulation")
        curr_phase_str = getattr(overview, "current_signal_phase", "NS GREEN") if overview else "NS GREEN"
        curr_phase = self._parse_signal_phase(curr_phase_str)
        curr_corridor = self._corridor_from_phase_str(curr_phase_str)

        target_app = str(sup_res.get("target_direction") or opt_res.get("target_approach") or "North")
        target_is_ns = any(d in target_app.lower() for d in ("north", "south", "ns"))
        target_phase = SignalPhase.NS_GREEN if target_is_ns else SignalPhase.EW_GREEN
        target_corridor = "NS" if target_is_ns else "EW"

        sup_decision_str = str(sup_res.get("decision", "APPROVED")).upper()
        sup_approved = bool(sup_res.get("executed_on_hardware", False)) and sup_decision_str.startswith("APPROVED")
        is_emergency = "EMERGENCY" in sup_decision_str or (getattr(overview, "emergency_vehicle_count", 0) or 0) > 0

        ns_green_dur = float(sup_res.get("approved_green_ns", 30))
        ew_green_dur = float(sup_res.get("approved_green_ew", 30))
        target_dur = ns_green_dur if target_is_ns else ew_green_dur

        signals = getattr(state, "signals", []) or []
        rem_time = float(signals[0].remaining_time) if signals else 10.0

        checks: List[SafetyCheckResult] = []

        # --------------------------------------------------------------------
        # 1. Upstream Supervisor Authorization Check
        # --------------------------------------------------------------------
        checks.append(
            SafetyCheckResult(
                check_name="UPSTREAM_SUPERVISOR_STATUS",
                passed=sup_approved,
                verifiable=True,
                observed_value=1.0 if sup_approved else 0.0,
                safe_threshold=1.0,
                detail=(
                    f"Supervisor status {sup_decision_str} authorized timing bounds."
                    if sup_approved
                    else f"Supervisor rejected/withheld plan ({sup_decision_str}): {sup_res.get('reason', '')}"
                ),
            )
        )

        if not sup_approved:
            verdict = SafetyVerdict(
                junction_id="JUNCTION-01",
                data_source=source_tag,
                status=SafetyStatus.HOLD_CURRENT_PHASE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale=f"Upstream Supervisor withheld authorization ({sup_decision_str}); holding safe phase.",
            )
            res = self.get_summary(verdict)
            res["execution_time_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
            res["would_block"] = False
            res["target_corridor"] = target_corridor
            res["current_corridor"] = curr_corridor
            res["is_phase_switch"] = False
            return res

        # --------------------------------------------------------------------
        # 2. Signal-Head Mutual Exclusion Safeguard
        # --------------------------------------------------------------------
        sig_by_dir = {str(s.direction).lower(): str(s.state).upper() for s in signals}
        ns_live_green = sig_by_dir.get("north") == "GREEN" or sig_by_dir.get("south") == "GREEN"
        ew_live_green = sig_by_dir.get("east") == "GREEN" or sig_by_dir.get("west") == "GREEN"
        mutual_excl_violation = ns_live_green and ew_live_green

        checks.append(
            SafetyCheckResult(
                check_name="MUTUAL_EXCLUSION",
                passed=not mutual_excl_violation,
                verifiable=True,
                observed_value=1.0 if mutual_excl_violation else 0.0,
                safe_threshold=0.0,
                detail=(
                    "CRITICAL HAZARD: Conflicting NS and EW greens asserted simultaneously!"
                    if mutual_excl_violation
                    else f"Signal mutual exclusion verified ({curr_phase_str})."
                ),
            )
        )

        if mutual_excl_violation:
            verdict = SafetyVerdict(
                junction_id="JUNCTION-01",
                data_source=source_tag,
                status=SafetyStatus.EMERGENCY_CLEARANCE_REQUIRED,
                is_safe=False,
                execution_sequence=[
                    PhaseTransitionStep(
                        phase=SignalPhase.ALL_RED,
                        duration_s=3.0,
                        purpose="EMERGENCY_ALL_RED_CLEARANCE",
                    )
                ],
                safety_checks=checks,
                safety_rationale="CRITICAL HAZARD: Simultaneous opposing greens detected; immediate ALL_RED clearance required.",
            )
            res = self.get_summary(verdict)
            res["execution_time_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
            res["would_block"] = True
            res["target_corridor"] = target_corridor
            res["current_corridor"] = curr_corridor
            res["is_phase_switch"] = True
            return res

        # --------------------------------------------------------------------
        # 3. Telemetry Verifiability Check (Never certify SAFE on standby/uncalibrated feeds)
        # --------------------------------------------------------------------
        junc_occ = getattr(overview, "junction_occupancy", None) if overview else None
        approaches = getattr(state, "approaches", []) or []
        all_incoming_vehs = []
        for app in approaches:
            all_incoming_vehs.extend(getattr(app, "vehicles", []) or [])

        # Check whether active incoming vehicles have measured stop-line distances
        unmeasured_vehs = [
            v for v in all_incoming_vehs
            if getattr(v, "distance_to_stop_m", None) is None
        ]
        is_camera_standby = source_tag == "camera_yolo" or junc_occ is None
        telemetry_missing_distances = bool(all_incoming_vehs) and len(unmeasured_vehs) == len(all_incoming_vehs)

        if is_camera_standby or telemetry_missing_distances:
            reason_nv = (
                "Camera telemetry unavailable or uncalibrated (camera_yolo standby)."
                if is_camera_standby
                else "Incoming vehicles lack calibrated lane stop-line distance measurements."
            )
            checks.append(
                SafetyCheckResult(
                    check_name="CONFLICTING_MOVEMENT_OCCUPANCY",
                    passed=False,
                    verifiable=False,
                    observed_value=None,
                    safe_threshold=self.config.max_conflicting_lane_occupancy,
                    detail=f"NOT VERIFIABLE: {reason_nv}",
                )
            )
            checks.append(
                SafetyCheckResult(
                    check_name="DILEMMA_ZONE_AND_STOPPING_SAFETY",
                    passed=False,
                    verifiable=False,
                    observed_value=None,
                    safe_threshold=0.0,
                    detail=f"NOT VERIFIABLE: {reason_nv}",
                )
            )
            verdict = SafetyVerdict(
                junction_id="JUNCTION-01",
                data_source=source_tag,
                status=SafetyStatus.NOT_VERIFIABLE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale=f"NOT VERIFIABLE: {reason_nv} Transition NOT marked SAFE_TO_EXECUTE.",
            )
            res = self.get_summary(verdict)
            res["execution_time_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
            res["would_block"] = True
            res["target_corridor"] = target_corridor
            res["current_corridor"] = curr_corridor
            res["is_phase_switch"] = (curr_corridor != target_corridor and curr_corridor != "ALL_RED")
            return res

        # --------------------------------------------------------------------
        # 4. Conflicting Movement & Conflict-Box Occupancy Validation
        # --------------------------------------------------------------------
        is_phase_switch = curr_corridor in ("NS", "EW") and curr_corridor != target_corridor
        conflicting_corridor = "EW" if target_corridor == "NS" else "NS"

        if conflicting_corridor == "NS":
            conflicting_count = int(getattr(overview, "ns_internal_count", 0) or 0)
            conflicting_occ = float(getattr(overview, "ns_internal_occupancy", 0.0) or 0.0)
        else:
            conflicting_count = int(getattr(overview, "ew_internal_count", 0) or 0)
            conflicting_occ = float(getattr(overview, "ew_internal_occupancy", 0.0) or 0.0)

        box_occ = float(junc_occ)
        occupancy_unsafe = False
        if is_phase_switch:
            if conflicting_count > 0 or conflicting_occ > self.config.max_conflicting_lane_occupancy or box_occ > self.config.max_junction_occupancy:
                occupancy_unsafe = True

        occ_detail = (
            f"Conflicting {conflicting_corridor} internal movement occupied: {conflicting_count} veh "
            f"(peak lane ratio {conflicting_occ:.2f}, box ratio {box_occ:.2f})."
            if occupancy_unsafe
            else f"Conflicting {conflicting_corridor} internal lanes clear (count={conflicting_count}, "
                 f"peak_lane={conflicting_occ:.2f} <= {self.config.max_conflicting_lane_occupancy:.2f}, "
                 f"box={box_occ:.2f} <= {self.config.max_junction_occupancy:.2f})."
        )
        checks.append(
            SafetyCheckResult(
                check_name="CONFLICTING_MOVEMENT_OCCUPANCY",
                passed=not occupancy_unsafe,
                verifiable=True,
                observed_value=round(max(conflicting_occ, box_occ), 3),
                safe_threshold=self.config.max_conflicting_lane_occupancy,
                detail=occ_detail,
            )
        )

        # Anti-starvation / max-green recovery: never freeze controller indefinitely when box is physically empty
        recovery_cap_reached = (
            consecutive_holds >= self.config.max_consecutive_safety_holds
            or elapsed_green_s >= 60.0
        )

        if occupancy_unsafe:
            verdict = SafetyVerdict(
                junction_id="JUNCTION-01",
                data_source=source_tag,
                status=SafetyStatus.HOLD_CURRENT_PHASE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale=f"Hold transition: {occ_detail}",
            )
            res = self.get_summary(verdict)
            res["execution_time_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
            res["would_block"] = True
            res["target_corridor"] = target_corridor
            res["current_corridor"] = curr_corridor
            res["is_phase_switch"] = is_phase_switch
            return res

        # --------------------------------------------------------------------
        # 5. Stopping Distance & Dilemma-Zone Validation (Measured Lane Positions)
        # --------------------------------------------------------------------
        dilemma_hazard = False
        dilemma_detail = "No active-corridor fast vehicles inside dilemma zone."
        worst_stop_ratio = 0.0

        if is_phase_switch and curr_phase in (SignalPhase.NS_GREEN, SignalPhase.EW_GREEN) and not recovery_cap_reached:
            active_dirs = ("north", "south") if curr_corridor == "NS" else ("east", "west")
            clearance_window_s = rem_time + self.config.default_yellow_duration_s
            for v in all_incoming_vehs:
                v_dir = str(getattr(v, "direction", "")).lower()
                if not any(d in v_dir for d in active_dirs):
                    continue
                spd_kmh = float(getattr(v, "speed_kmh", 0.0) or 0.0)
                dist_m = getattr(v, "distance_to_stop_m", None)
                if dist_m is None or spd_kmh <= self.config.fast_vehicle_threshold_kmh or dist_m <= 1.0:
                    continue
                spd_mps = self.kmh_to_mps(spd_kmh)
                stop_dist_m = self.compute_stopping_distance(spd_kmh)
                eta_s = dist_m / spd_mps if spd_mps > 0.1 else 999.0
                worst_stop_ratio = max(worst_stop_ratio, round(stop_dist_m / max(0.5, dist_m), 2))
                if dist_m < (stop_dist_m + 5.0) or (rem_time <= 4.0 and eta_s <= clearance_window_s):
                    dilemma_hazard = True
                    dilemma_detail = (
                        f"Dilemma hazard: vehicle {v.id} on {v.direction} at {spd_kmh:.1f} km/h "
                        f"({spd_mps:.2f} m/s), {dist_m:.1f}m from stop line < {stop_dist_m + 5.0:.1f}m "
                        f"safe stopping clearance (ETA {eta_s:.1f}s)."
                    )
                    break

        if recovery_cap_reached and not is_phase_switch:
            dilemma_detail = "Active corridor maintained without conflicting dilemma hold."
        elif recovery_cap_reached and is_phase_switch and not dilemma_hazard:
            dilemma_detail = (
                f"Anti-freeze recovery: conflicting internal box clear after {consecutive_holds} holds / "
                f"{elapsed_green_s:.1f}s elapsed green; clearance transition permitted."
            )

        checks.append(
            SafetyCheckResult(
                check_name="DILEMMA_ZONE_AND_STOPPING_SAFETY",
                passed=not dilemma_hazard,
                verifiable=True,
                observed_value=worst_stop_ratio,
                safe_threshold=1.0,
                detail=dilemma_detail,
            )
        )

        if dilemma_hazard:
            verdict = SafetyVerdict(
                junction_id="JUNCTION-01",
                data_source=source_tag,
                status=SafetyStatus.HOLD_CURRENT_PHASE,
                is_safe=False,
                execution_sequence=[],
                safety_checks=checks,
                safety_rationale=dilemma_detail,
            )
            res = self.get_summary(verdict)
            res["execution_time_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
            res["would_block"] = True
            res["target_corridor"] = target_corridor
            res["current_corridor"] = curr_corridor
            res["is_phase_switch"] = is_phase_switch
            return res

        # --------------------------------------------------------------------
        # 6. Mandatory Yellow (3s) -> All-Red (2s) -> Target Green Sequence
        # --------------------------------------------------------------------
        exec_seq: List[PhaseTransitionStep] = []
        if is_phase_switch:
            yellow_p = self.get_corridor_yellow_phase(curr_phase)
            exec_seq = [
                PhaseTransitionStep(
                    phase=yellow_p,
                    duration_s=self.config.default_yellow_duration_s,
                    purpose="YELLOW_CLEARANCE",
                ),
                PhaseTransitionStep(
                    phase=SignalPhase.ALL_RED,
                    duration_s=self.config.default_all_red_duration_s,
                    purpose="ALL_RED_CLEARANCE",
                ),
                PhaseTransitionStep(
                    phase=target_phase,
                    duration_s=target_dur,
                    purpose="EMERGENCY_GREEN" if is_emergency else "TARGET_GREEN",
                ),
            ]
            checks.append(
                SafetyCheckResult(
                    check_name="MANDATORY_SEQUENCE_INTEGRITY",
                    passed=True,
                    verifiable=True,
                    observed_value=float(len(exec_seq)),
                    safe_threshold=3.0,
                    detail=(
                        f"Mandatory sequence verified: {yellow_p.value} ({self.config.default_yellow_duration_s}s) -> "
                        f"ALL_RED ({self.config.default_all_red_duration_s}s) -> {target_phase.value} ({target_dur:.0f}s)."
                    ),
                )
            )
            rationale = "Safe to execute transition via mandatory 3.0s Yellow and 2.0s All-Red clearances."
        else:
            exec_seq = [
                PhaseTransitionStep(
                    phase=target_phase,
                    duration_s=target_dur,
                    purpose="HOLD_OR_EXTEND_GREEN",
                )
            ]
            checks.append(
                SafetyCheckResult(
                    check_name="MANDATORY_SEQUENCE_INTEGRITY",
                    passed=True,
                    verifiable=True,
                    observed_value=1.0,
                    safe_threshold=1.0,
                    detail=f"Continuing/updating {target_phase.value} timing ({target_dur:.0f}s) without opposing conflict.",
                )
            )
            rationale = f"Safe to maintain/update {target_phase.value} ({target_dur:.0f}s) under verified clearance."

        verdict = SafetyVerdict(
            junction_id="JUNCTION-01",
            data_source=source_tag,
            status=SafetyStatus.SAFE_TO_EXECUTE,
            is_safe=True,
            execution_sequence=exec_seq,
            safety_checks=checks,
            safety_rationale=rationale,
        )
        res = self.get_summary(verdict)
        res["execution_time_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
        res["would_block"] = False
        res["target_corridor"] = target_corridor
        res["current_corridor"] = curr_corridor
        res["is_phase_switch"] = is_phase_switch
        return res
