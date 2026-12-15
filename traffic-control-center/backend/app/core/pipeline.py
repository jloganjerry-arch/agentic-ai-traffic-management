from app.data_providers import get_provider, TrafficState
from app.agents.traffic_monitoring_agent import TrafficMonitoringAgent
from app.agents.traffic_analysis_agent import TrafficAnalysisAgent
from app.agents.signal_optimization_agent import SignalOptimizationAgent
from app.agents.supervisor_agent import SupervisorAgent
from app.agents.safety_agent import TrafficSafetyAgent
from app.core.config import settings
from app.mqtt.mqtt_client import mqtt_client
from app.websocket.live_feed import signals_manager, logs_manager
from app.core.logger import logger
from datetime import datetime
from typing import Dict, Any, List, Optional
import asyncio
import json
import time

class DataFlowPipeline:
    """
    End-to-End 5-Agent Data Flow Pipeline:
    Provider -> Monitoring -> Analysis -> Optimization -> Supervisor -> Safety -> Hardware & UI
    """

    def __init__(self):
        self.monitoring_agent = TrafficMonitoringAgent()
        self.analysis_agent = TrafficAnalysisAgent()
        self.optimization_agent = SignalOptimizationAgent()
        self.supervisor_agent = SupervisorAgent()
        self.safety_agent = TrafficSafetyAgent()

        self.latest_decision: Optional[Dict[str, Any]] = None
        self.latest_state: Optional[TrafficState] = None
        self.latest_safety_verdict: Optional[Dict[str, Any]] = None
        self.current_stage: str = "Monitoring"
        self.step_counter = 0
        self.prev_green_time = 30
        self.logs_history: List[Dict[str, Any]] = []
        self.shadow_audit_log: List[Dict[str, Any]] = []
        self._safety_consecutive_holds: int = 0
        self._last_observed_phase: str = ""
        self._phase_entered_sim_or_wall: float = time.time()

        self.latest_agent_statuses: List[Dict[str, Any]] = [
            {"id": "agent-1", "name": "Traffic Monitoring Agent", "role": "Telemetry Ingestion", "status": "ACTIVE", "last_ping": "pending", "latency_ms": 0.0, "task": "Reading SUMO Telemetry", "stage": "Monitoring"},
            {"id": "agent-2", "name": "Traffic Analysis Agent", "role": "Congestion Analytics", "status": "ACTIVE", "last_ping": "pending", "latency_ms": 0.0, "task": "Calculating Density", "stage": "Analysis"},
            {"id": "agent-3", "name": "Signal Optimization Agent", "role": "Timing Plan Generator", "status": "ACTIVE", "last_ping": "pending", "latency_ms": 0.0, "task": "Computing Green Duration", "stage": "Optimization"},
            {"id": "agent-4", "name": "Supervisor Agent", "role": "Policy & Fairness", "status": "ACTIVE", "last_ping": "pending", "latency_ms": 0.0, "task": "Validating Policy Constraints", "stage": "Supervisor"},
            {"id": "agent-5", "name": "Safety Agent", "role": "Physical Safety & Clearance", "status": "ACTIVE", "last_ping": "pending", "latency_ms": 0.0, "task": "Validating Conflict Box & Stopping Clearance", "stage": "Safety"},
        ]

    def _add_log(self, level: str, source: str, message: str):
        log_item = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "level": level,
            "source": source,
            "message": message
        }
        self.logs_history.append(log_item)
        if len(self.logs_history) > 100:
            self.logs_history.pop(0)
        return log_item

    async def run_step(self) -> Dict[str, Any]:
        """
        Executes one full 5-agent iteration of the adaptive pipeline.
        """
        self.step_counter += 1
        decision_id = f"DEC-{datetime.now().strftime('%Y%m%d')}-{self.step_counter:04d}"

        # 1. Ingest Telemetry from active Provider
        provider = get_provider()
        state = await provider.get_current_state()
        self.latest_state = state

        # Stage 1: Monitoring
        self.current_stage = "Monitoring"
        mon_res = self.monitoring_agent.process_state(state, decision_id)
        log1 = self._add_log("INFO", "TrafficMonitoringAgent", f"Ingested telemetry: {mon_res['total_vehicles']} vehicles, {mon_res['queue_length']}m est. queue, avg wait {mon_res.get('avg_waiting_time_s', 0.0)}s, emergency: {mon_res['emergency_vehicle_status']}")
        await logs_manager.broadcast({"event": "pipeline_event", **log1})

        # Stage 2: Analysis
        self.current_stage = "Analysis"
        ana_res = self.analysis_agent.analyze_patterns(state, mon_res, decision_id)
        log2 = self._add_log("INFO", "TrafficAnalysisAgent", f"Analysis completed: Busiest approach is {ana_res['busiest_direction']} (Congestion: {ana_res['congestion_level']}, Avg Wait: {ana_res.get('overall_avg_wait_s', 0.0)}s)")
        await logs_manager.broadcast({"event": "pipeline_event", **log2})

        # Stage 3: Signal Optimization
        self.current_stage = "Optimization"
        opt_res = self.optimization_agent.compute_timing_plan(ana_res, state, decision_id)
        log3 = self._add_log("INFO", "SignalOptimizationAgent", f"Weighted optimization complete: Target {opt_res['target_approach']} (Score: {opt_res['highest_score']:.2f}, N-S Green: {opt_res['phase_durations']['north_south_green']}s, E-W Green: {opt_res['phase_durations']['east_west_green']}s)")
        await logs_manager.broadcast({"event": "pipeline_event", **log3})

        # Stage 4: Supervisor Validation & Dispatch
        self.current_stage = "Supervisor"
        sup_res = self.supervisor_agent.evaluate_and_dispatch(opt_res, state, decision_id)
        log4 = self._add_log("INFO", "SupervisorAgent", f"Decision {decision_id} {sup_res['decision']}: {sup_res['reason']}")
        await logs_manager.broadcast({"event": "pipeline_event", **log4})

        # Track active phase elapsed time for anti-freeze / max-green safeguards
        curr_phase_str = getattr(state.overview, "current_signal_phase", "NS GREEN") if state.overview else "NS GREEN"
        sim_clock = float(getattr(state.overview, "sim_time_s", 0.0) or 0.0)
        clock_now = sim_clock if sim_clock > 0 else time.time()
        if curr_phase_str != self._last_observed_phase:
            self._last_observed_phase = curr_phase_str
            self._phase_entered_sim_or_wall = clock_now
            self._safety_consecutive_holds = 0
        elapsed_green_s = max(0.0, clock_now - self._phase_entered_sim_or_wall)

        # Stage 5: Safety Validation & Clearance Verification
        self.current_stage = "Safety"
        active_safety_mode = (
            provider.get_safety_mode()
            if hasattr(provider, "get_safety_mode")
            else str(getattr(settings, "SAFETY_ENFORCEMENT_MODE", "enforced") or "enforced").lower()
        )
        try:
            safety_res = self.safety_agent.evaluate_live_step(
                state=state,
                ana_res=ana_res,
                opt_res=opt_res,
                sup_res=sup_res,
                consecutive_holds=self._safety_consecutive_holds,
                elapsed_green_s=elapsed_green_s,
            )
        except Exception as exc:
            # Deterministic fail-safe verdict if safety evaluator encounters unexpected error
            safety_res = {
                "agent_id": self.safety_agent.id,
                "agent_name": self.safety_agent.name,
                "stage": "Safety",
                "question_answered": self.safety_agent.responsibility,
                "junction_id": "JUNCTION-01",
                "data_source": getattr(state, "source", "unknown"),
                "timestamp": datetime.now().isoformat(),
                "status": "NOT_VERIFIABLE",
                "is_safe": False,
                "would_block": True,
                "target_corridor": "NS",
                "current_corridor": curr_phase_str,
                "is_phase_switch": False,
                "execution_time_ms": 0.0,
                "safety_rationale": f"Fail-safe block: safety validation error ({exc}). Transition NOT marked SAFE_TO_EXECUTE.",
                "prototype_disclaimer": "Analytical prototype safety decision model. Does NOT claim real-world accident prevention.",
                "execution_sequence": [],
                "safety_checks": [
                    {
                        "check_name": "SAFETY_EVALUATOR_HEALTH",
                        "passed": False,
                        "verifiable": False,
                        "observed_value": None,
                        "safe_threshold": 1.0,
                        "detail": f"NOT VERIFIABLE: Safety evaluation exception ({exc}).",
                    }
                ],
            }

        # Update bounded consecutive-hold tracking BEFORE gate enforcement
        # Note: NOT_VERIFIABLE NEVER increments recovery counter so uncalibrated feeds stay fail-safe locked.
        if safety_res.get("is_safe"):
            self._safety_consecutive_holds = 0
        elif safety_res.get("status") == "HOLD_CURRENT_PHASE" and safety_res.get("is_phase_switch"):
            self._safety_consecutive_holds += 1

        self.latest_safety_verdict = safety_res
        if hasattr(provider, "apply_safety_gate"):
            provider.apply_safety_gate(safety_res, decision_id)
        elif hasattr(provider, "record_safety_evaluation"):
            provider.record_safety_evaluation(safety_res, decision_id)

        if active_safety_mode == "shadow":
            # Stage A (Audit-Only / Shadow Mode): Record checks & comparison without blocking existing execution
            effective_executed = bool(sup_res["executed_on_hardware"])
            audit_level = "INFO" if safety_res["is_safe"] else "WARN"
            audit_msg = (
                f"[Stage A Shadow] {safety_res['status']} | would_block={safety_res.get('would_block', False)} "
                f"| sup={sup_res['decision']} | {safety_res['safety_rationale']}"
            )
            log_safety = self._add_log(audit_level, "TrafficSafetyAgent", audit_msg)
        else:
            # Stage B (Hard Gate): Reject unsafe/unverifiable transitions prior to SUMO/MQTT actuation
            effective_executed = bool(sup_res["executed_on_hardware"]) and bool(safety_res["is_safe"])
            audit_level = "INFO" if safety_res["is_safe"] else "WARN"
            gate_tag = "AUTHORIZED" if effective_executed else ("BLOCKED" if sup_res["executed_on_hardware"] else "UPSTREAM_HELD")
            audit_msg = (
                f"[Stage B Hard Gate:{gate_tag}] {safety_res['status']} | {safety_res['safety_rationale']}"
            )
            log_safety = self._add_log(audit_level, "TrafficSafetyAgent", audit_msg)
        await logs_manager.broadcast({"event": "pipeline_event", **log_safety})

        shadow_audit_record = {
            "decision_id": decision_id,
            "timestamp": safety_res["timestamp"],
            "mode": active_safety_mode,
            "supervisor_decision": sup_res["decision"],
            "supervisor_executed": bool(sup_res["executed_on_hardware"]),
            "safety_status": safety_res["status"],
            "is_safe": bool(safety_res["is_safe"]),
            "would_block": bool(safety_res.get("would_block", False)),
            "effective_executed": effective_executed,
            "current_corridor": safety_res.get("current_corridor"),
            "target_corridor": safety_res.get("target_corridor"),
            "is_phase_switch": bool(safety_res.get("is_phase_switch", False)),
            "junction_occupancy": getattr(state.overview, "junction_occupancy", None) if state.overview else None,
            "rationale": safety_res["safety_rationale"],
        }
        self.shadow_audit_log.append(shadow_audit_record)
        if len(self.shadow_audit_log) > 100:
            self.shadow_audit_log.pop(0)

        target_green = opt_res["green_durations"].get(opt_res["target_approach"].split()[0], 35)
        now_exec = datetime.now().strftime("%H:%M:%S")
        mqtt_status = (
            "PUBLISHED"
            if (effective_executed and mqtt_client.connected)
            else ("SIMULATION_ONLY" if effective_executed else "BLOCKED_BY_SAFETY" if (sup_res["executed_on_hardware"] and not effective_executed) else "NOT_DISPATCHED")
        )
        esp32_online = mqtt_client.is_esp32_online()
        esp32_status = (
            "ONLINE"
            if (esp32_online and effective_executed)
            else ("OFFLINE" if effective_executed else "NOT_DISPATCHED")
        )

        full_decision_payload = {
            "decision_id": decision_id,
            "timestamp": sup_res["timestamp"],
            "source": state.source,
            "confidence": state.confidence,
            "action": "DYNAMIC_AI_GREEN_ALLOCATION",
            "target_approach": opt_res["target_approach"],
            "duration_seconds": target_green,
            "prev_green_time": self.prev_green_time,
            "confidence_score": round(min(0.99, 0.85 + opt_res["highest_score"] * 0.14), 2),
            "traffic_score": opt_res["highest_score"],
            "congestion_level": ana_res["congestion_level"],
            "reasoning": sup_res["reason"],
            "supervisor_status": sup_res["decision"],
            "safety_mode": active_safety_mode,
            "safety_status": safety_res["status"],
            "safety_validation": safety_res,
            "shadow_audit": shadow_audit_record,
            "executed_on_hardware": effective_executed,
            "mqtt_status": mqtt_status,
            "esp32_status": esp32_status,
            "last_command_id": mqtt_client.last_command_id,
            "rtt_ms": mqtt_client.latest_rtt_ms,
            "latest_ack": mqtt_client.latest_ack,
            "plan": opt_res,
            "telemetry_summary": mon_res
        }

        self.prev_green_time = target_green
        self.latest_decision = full_decision_payload

        # Update Agent Status Metadata (Verified 5-Agent Architecture)
        self.latest_agent_statuses = [
            {
                "id": "agent-1",
                "name": "Traffic Monitoring Agent",
                "role": "Telemetry Ingestion",
                "status": "ACTIVE",
                "last_ping": now_exec,
                "latency_ms": mon_res["execution_time_ms"],
                "task": "Reading SUMO Telemetry",
                "stage": "Monitoring",
                "decision_id": decision_id
            },
            {
                "id": "agent-2",
                "name": "Traffic Analysis Agent",
                "role": "Congestion Analytics",
                "status": "ACTIVE",
                "last_ping": now_exec,
                "latency_ms": ana_res["execution_time_ms"],
                "task": "Calculating Approach Density & Wait Time",
                "stage": "Analysis",
                "decision_id": decision_id
            },
            {
                "id": "agent-3",
                "name": "Signal Optimization Agent",
                "role": "Timing Plan Generator",
                "status": "ACTIVE",
                "last_ping": now_exec,
                "latency_ms": opt_res["execution_time_ms"],
                "task": "Computing Green Duration",
                "stage": "Optimization",
                "decision_id": decision_id
            },
            {
                "id": "agent-4",
                "name": "Supervisor Agent",
                "role": "Policy & Fairness",
                "status": "ACTIVE",
                "last_ping": now_exec,
                "latency_ms": sup_res["execution_time_ms"],
                "task": "Validating Policy Constraints",
                "stage": "Supervisor",
                "decision_id": decision_id
            },
            {
                "id": "agent-5",
                "name": "Safety Agent",
                "role": "Physical Safety & Clearance",
                "status": "ACTIVE" if safety_res["is_safe"] else ("ADVISORY" if active_safety_mode == "shadow" else "HOLD"),
                "last_ping": now_exec,
                "latency_ms": safety_res["execution_time_ms"],
                "task": f"{safety_res['status']} ({active_safety_mode.upper()})",
                "stage": "Safety",
                "safety_status": safety_res["status"],
                "safety_mode": active_safety_mode,
                "decision_id": decision_id
            },
        ]

        # SUMO & MQTT Actuation Dispatch
        if effective_executed:
            signal_mode = sup_res.get("signal_mode", getattr(state.overview, "signal_mode", "paired_corridor"))
            if signal_mode == "one_by_one" and hasattr(provider, "set_approved_individual_durations"):
                provider.set_approved_individual_durations(
                    durations=sup_res.get("approved_individual_durations", {}),
                    decision_id=decision_id
                )
            elif hasattr(provider, "set_approved_green_durations"):
                provider.set_approved_green_durations(
                    ns_green=sup_res.get("approved_green_ns", 30),
                    ew_green=sup_res.get("approved_green_ew", 30),
                    decision_id=decision_id
                )

            # Publish AI decision record to dedicated decisions topic
            mqtt_client.publish_decision_plan(full_decision_payload)

            log5 = self._add_log(
                "INFO",
                "HardwareMQTTClient",
                f"Dispatched AI plan (Decision: {decision_id}) | mqtt_status={mqtt_status} | esp32_status={esp32_status}"
            )
            await logs_manager.broadcast({"event": "pipeline_event", **log5})

        # Broadcast authoritative signal state sync to UI (driven by SUMO TraCI single source of truth)
        await signals_manager.broadcast({
            "event": "signal_state_sync",
            "timestamp": datetime.now().isoformat(),
            "source": state.source,
            "confidence": state.confidence,
            "decision_id": decision_id,
            "signal_mode": state.overview.signal_mode,
            "simulation_time": state.signals[0].simulation_time if state.signals else 0.0,
            "phase_id": state.signals[0].phase_id if state.signals else 0,
            "remaining_time": state.signals[0].remaining_time if state.signals else 0,
            "target_approach": opt_res["target_approach"],
            "durations": opt_res["phase_durations"],
            "adaptive_status": getattr(state.overview, "adaptive_status", "DYNAMIC_GLIDE_OPTIMIZED"),
            "adaptive_event": getattr(state.overview, "adaptive_event", ""),
            "signals": [sig.model_dump() for sig in state.signals]
        })

        return full_decision_payload

    def get_latest_decision(self) -> Dict[str, Any]:
        return {
            "decision_id": self.latest_decision.get("decision_id", "DEC-INIT-001") if self.latest_decision else "DEC-INIT-001",
            "timestamp": self.latest_decision.get("timestamp", datetime.now().isoformat()) if self.latest_decision else datetime.now().isoformat(),
            "source": self.latest_decision.get("source", self.latest_state.source if self.latest_state else "sumo_simulation") if self.latest_decision else (self.latest_state.source if self.latest_state else "sumo_simulation"),
            "target_approach": self.latest_decision.get("target_approach", "North-South Corridor") if self.latest_decision else "North-South Corridor",
            "action": self.latest_decision.get("action", "CYCLE") if self.latest_decision else "CYCLE",
            "plan": self.latest_decision.get("plan", {"phase_durations": {"north_south_green": 35, "east_west_green": 25}}) if self.latest_decision else {"phase_durations": {"north_south_green": 35, "east_west_green": 25}},
            "supervisor_status": self.latest_decision.get("supervisor_status", "APPROVED") if self.latest_decision else "APPROVED",
            "safety_mode": self.latest_decision.get("safety_mode", getattr(settings, "SAFETY_ENFORCEMENT_MODE", "shadow")) if self.latest_decision else getattr(settings, "SAFETY_ENFORCEMENT_MODE", "shadow"),
            "safety_status": self.latest_decision.get("safety_status", "NOT_VERIFIABLE") if self.latest_decision else "NOT_VERIFIABLE",
            "safety_validation": self.latest_decision.get("safety_validation") if self.latest_decision else None,
            "shadow_audit": self.latest_decision.get("shadow_audit") if self.latest_decision else None,
            "mqtt_status": self.latest_decision.get("mqtt_status", "NOT_DISPATCHED") if self.latest_decision else "NOT_DISPATCHED",
            "esp32_status": self.latest_decision.get("esp32_status", "NOT_DISPATCHED") if self.latest_decision else "NOT_DISPATCHED",
            "executed_on_hardware": self.latest_decision.get("executed_on_hardware", False) if self.latest_decision else False
        }

    def get_shadow_audit_log(self, limit: int = 20) -> List[Dict[str, Any]]:
        return list(self.shadow_audit_log[-limit:])

    def get_agent_status(self) -> Dict[str, Any]:
        src = self.latest_state.source if self.latest_state else "sumo_simulation"
        conf = self.latest_state.confidence if self.latest_state else "exact"
        provider = get_provider()
        safety_mode = (
            provider.get_safety_mode()
            if hasattr(provider, "get_safety_mode")
            else str(getattr(settings, "SAFETY_ENFORCEMENT_MODE", "shadow"))
        )
        return {
            "timestamp": datetime.now().isoformat(),
            "source": src,
            "confidence": conf,
            "pipeline_stage": self.current_stage,
            "safety_mode": safety_mode,
            "safety_status": self.latest_safety_verdict.get("status", "NOT_VERIFIABLE") if self.latest_safety_verdict else "NOT_VERIFIABLE",
            "agents": self.latest_agent_statuses
        }

    def get_logs(self) -> List[Dict[str, Any]]:
        return self.logs_history

    async def broadcast_signal_telemetry(self):
        """
        Authoritative 1 Hz signal telemetry broadcaster.
        Publishes exact second-by-second signal transitions (including 3s YELLOW clearance)
        to the UI via WebSockets and updates MQTT with deduplicated smooth transitions.
        """
        provider = get_provider()
        state = await provider.get_current_state()
        self.latest_state = state

        if not state or not state.signals:
            return

        signal_mode = getattr(state.overview, "signal_mode", "paired_corridor")
        approach_map = {sig.direction.lower(): sig.state for sig in state.signals}

        # Compute authoritative instantaneous phase command from state
        if signal_mode == "one_by_one":
            if approach_map.get("north") == "YELLOW":
                phase_cmd = "NORTH_YELLOW"
            elif approach_map.get("north") == "GREEN":
                phase_cmd = "NORTH_GREEN"
            elif approach_map.get("east") == "YELLOW":
                phase_cmd = "EAST_YELLOW"
            elif approach_map.get("east") == "GREEN":
                phase_cmd = "EAST_GREEN"
            elif approach_map.get("south") == "YELLOW":
                phase_cmd = "SOUTH_YELLOW"
            elif approach_map.get("south") == "GREEN":
                phase_cmd = "SOUTH_GREEN"
            elif approach_map.get("west") == "YELLOW":
                phase_cmd = "WEST_YELLOW"
            elif approach_map.get("west") == "GREEN":
                phase_cmd = "WEST_GREEN"
            else:
                phase_cmd = "ALL_RED"
        else:
            if approach_map.get("north") == "YELLOW" or approach_map.get("south") == "YELLOW":
                phase_cmd = "NS_YELLOW"
            elif approach_map.get("north") == "GREEN" or approach_map.get("south") == "GREEN":
                phase_cmd = "NS_GREEN"
            elif approach_map.get("east") == "YELLOW" or approach_map.get("west") == "YELLOW":
                phase_cmd = "EW_YELLOW"
            elif approach_map.get("east") == "GREEN" or approach_map.get("west") == "GREEN":
                phase_cmd = "EW_GREEN"
            else:
                phase_cmd = "ALL_RED"

        rem_time = state.signals[0].remaining_time if state.signals else 0
        decision_id = self.latest_decision.get("decision_id", "DEC-LIVE") if self.latest_decision else "DEC-LIVE"

        mqtt_client.check_timeouts()

        active_safety_mode = (
            provider.get_safety_mode()
            if hasattr(provider, "get_safety_mode")
            else str(getattr(settings, "SAFETY_ENFORCEMENT_MODE", "enforced") or "enforced").lower()
        )
        ns_on_green = approach_map.get("north") == "GREEN" or approach_map.get("south") == "GREEN"
        ew_on_green = approach_map.get("east") == "GREEN" or approach_map.get("west") == "GREEN"
        if active_safety_mode == "enforced" and ns_on_green and ew_on_green:
            logger.error("[Stage B Fail-Safe] Conflicting simultaneous greens detected in telemetry; forcing ALL_RED on MQTT.")
            phase_cmd = "ALL_RED"
            approach_map = {"north": "RED", "south": "RED", "east": "RED", "west": "RED"}

        skip_standby_mqtt = (
            active_safety_mode == "enforced"
            and state.source == "camera_yolo"
            and getattr(state.overview, "junction_occupancy", None) is None
        )

        # Publish ONE deduplicated authoritative phase command on traffic/signals/control unless gated by uncalibrated standby
        if not skip_standby_mqtt:
            mqtt_client.publish_live_phase(
                phase_cmd=phase_cmd,
                signal_mode=signal_mode,
                approach_states={
                    "north": approach_map.get("north", "RED"),
                    "south": approach_map.get("south", "RED"),
                    "east": approach_map.get("east", "RED"),
                    "west": approach_map.get("west", "RED")
                },
                duration=rem_time,
                decision_id=decision_id
            )

        # Broadcast authoritative signal state sync to UI
        target_app = self.latest_decision.get("target_approach", "North-South Corridor") if self.latest_decision else "North-South Corridor"
        durations = self.latest_decision.get("plan", {}).get("phase_durations", {"north_south_green": 35, "east_west_green": 25}) if self.latest_decision else {"north_south_green": 35, "east_west_green": 25}

        await signals_manager.broadcast({
            "event": "signal_state_sync",
            "timestamp": datetime.now().isoformat(),
            "source": state.source,
            "confidence": state.confidence,
            "decision_id": decision_id,
            "signal_mode": state.overview.signal_mode,
            "simulation_time": state.signals[0].simulation_time if state.signals else 0.0,
            "phase_id": state.signals[0].phase_id if state.signals else 0,
            "remaining_time": state.signals[0].remaining_time if state.signals else 0,
            "target_approach": target_app,
            "durations": durations,
            "adaptive_status": getattr(state.overview, "adaptive_status", "DYNAMIC_GLIDE_OPTIMIZED"),
            "adaptive_event": getattr(state.overview, "adaptive_event", ""),
            "safety_mode": getattr(state.overview, "safety_mode", getattr(settings, "SAFETY_ENFORCEMENT_MODE", "shadow")),
            "safety_status": getattr(state.overview, "safety_status", "NOT_VERIFIABLE"),
            "signals": [sig.model_dump() for sig in state.signals]
        })

pipeline = DataFlowPipeline()
