import asyncio
import os
import sys
import unittest
from datetime import datetime
from unittest.mock import patch

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.core.config import settings
from app.core.pipeline import DataFlowPipeline
from app.data_providers.camera_provider import CameraTrafficProvider
from app.data_providers.schemas import (
    ApproachState,
    OverviewState,
    SignalHeadState,
    TrafficState,
    TrendData,
    VehicleState,
)
from app.data_providers.sumo_provider import SumoTrafficProvider
from app.models.safety_data import SafetyStatus


def _build_state(
    *,
    source: str = "sumo_simulation",
    confidence: str = "exact",
    curr_phase: str = "NS GREEN",
    rem_time: int = 2,
    sim_time_s: float = 20.0,
    junction_occupancy=0.0,
    ns_internal_count: int = 0,
    ew_internal_count: int = 0,
    ns_internal_occ: float = 0.0,
    ew_internal_occ: float = 0.0,
    emergency_count: int = 0,
    ns_vehicles=None,
    ew_vehicles=None,
    simultaneous_green_fault: bool = False,
) -> TrafficState:
    ns_vehicles = ns_vehicles or []
    ew_vehicles = ew_vehicles or []
    is_ns = "NS" in curr_phase and "GREEN" in curr_phase
    is_ew = ("WE" in curr_phase or "EW" in curr_phase) and "GREEN" in curr_phase
    n_st = "GREEN" if (is_ns or simultaneous_green_fault) else "RED"
    s_st = "GREEN" if (is_ns or simultaneous_green_fault) else "RED"
    e_st = "GREEN" if (is_ew or simultaneous_green_fault) else "RED"
    w_st = "GREEN" if (is_ew or simultaneous_green_fault) else "RED"

    return TrafficState(
        source_name="Stage B Harness",
        source=source,
        confidence=confidence,
        timestamp=datetime.now().isoformat(),
        overview=OverviewState(
            source=source,
            confidence=confidence,
            sim_time_s=sim_time_s,
            total_vehicle_count=len(ns_vehicles) + len(ew_vehicles),
            avg_speed_kmh=42.0 if (ns_vehicles or ew_vehicles) else 0.0,
            total_queue_length_m=float(len(ew_vehicles) * 5.0),
            avg_density_veh_km=18.0,
            throughput_vph=420,
            level_of_service="B",
            active_signals=4,
            ai_control_mode="EMERGENCY_GREEN_CORRIDOR" if emergency_count > 0 else "Autonomous Adaptive",
            emergency_vehicle_count=emergency_count,
            current_congestion="Moderate",
            current_signal_phase=curr_phase,
            junction_occupancy=junction_occupancy,
            junction_vehicle_count=ns_internal_count + ew_internal_count,
            ns_internal_count=ns_internal_count,
            ew_internal_count=ew_internal_count,
            ns_internal_occupancy=ns_internal_occ,
            ew_internal_occupancy=ew_internal_occ,
            safety_mode="enforced",
        ),
        approaches=[
            ApproachState(approach="North (N-Bound)", vehicle_count=len(ns_vehicles), avg_speed=54.0 if ns_vehicles else 0.0, queue_len=0.0, density=10.0, status="Optimal", vehicles=ns_vehicles),
            ApproachState(approach="South (S-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal", vehicles=[]),
            ApproachState(approach="East (E-Bound)", vehicle_count=len(ew_vehicles), avg_speed=0.0, queue_len=float(len(ew_vehicles) * 5.0), density=28.0 if ew_vehicles else 0.0, status="Congested" if ew_vehicles else "Optimal", vehicles=ew_vehicles),
            ApproachState(approach="West (W-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal", vehicles=[]),
        ],
        signals=[
            SignalHeadState(signal_id="SIG-N1", direction="North", state=n_st, remaining_time=rem_time),
            SignalHeadState(signal_id="SIG-S1", direction="South", state=s_st, remaining_time=rem_time),
            SignalHeadState(signal_id="SIG-E1", direction="East", state=e_st, remaining_time=rem_time),
            SignalHeadState(signal_id="SIG-W1", direction="West", state=w_st, remaining_time=rem_time),
        ],
        trends=TrendData(source=source, confidence=confidence, window="15m", volume_over_time=[], speed_over_time=[]),
        hardware_status=[],
    )


class _EnforcedProviderHarness:
    def __init__(self, state: TrafficState):
        self.state = state
        self.mode = "enforced"
        self.applied_green_calls = []
        self.applied_individual_calls = []
        self.gate_events = []

    async def get_current_state(self) -> TrafficState:
        return self.state

    def get_safety_mode(self) -> str:
        return self.mode

    def apply_safety_gate(self, safety_res, decision_id=""):
        self.gate_events.append((decision_id, safety_res))

    def set_approved_green_durations(self, ns_green: int, ew_green: int, decision_id: str = ""):
        self.applied_green_calls.append((ns_green, ew_green, decision_id))

    def set_approved_individual_durations(self, durations, decision_id: str = ""):
        self.applied_individual_calls.append((durations, decision_id))


class TestSafetyStageBHardGate(unittest.TestCase):
    def test_01_default_rollout_mode_is_enforced_stage_b(self):
        self.assertEqual(settings.SAFETY_ENFORCEMENT_MODE, "enforced")

    def test_02_dilemma_zone_blocks_sumo_and_mqtt_dispatch(self):
        pipeline = DataFlowPipeline()
        fast_ns_car = VehicleState(
            id="ns_dilemma_1",
            speed_kmh=55.0,
            edge_id="N_in",
            lane_id="N_in_1",
            direction="North",
            lane_position_m=178.0,
            distance_to_stop_m=22.0,
        )
        ew_waiters = [
            VehicleState(id=f"ew_{i}", speed_kmh=0.0, waiting_time_s=28.0, edge_id="E_in", lane_id="E_in_1", direction="East", distance_to_stop_m=15.0 + i * 6.0)
            for i in range(6)
        ]
        state = _build_state(curr_phase="NS GREEN", rem_time=2, ns_vehicles=[fast_ns_car], ew_vehicles=ew_waiters)
        provider = _EnforcedProviderHarness(state)

        with patch("app.core.pipeline.get_provider", return_value=provider), patch("app.core.pipeline.mqtt_client") as mock_mqtt:
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = True
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None
            decision = asyncio.run(pipeline.run_step())

        self.assertEqual(decision["safety_mode"], "enforced")
        self.assertEqual(decision["safety_status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertFalse(decision["executed_on_hardware"])
        self.assertEqual(decision["mqtt_status"], "BLOCKED_BY_SAFETY")
        self.assertEqual(decision["esp32_status"], "NOT_DISPATCHED")
        self.assertEqual(len(provider.applied_green_calls), 0)
        mock_mqtt.publish_decision_plan.assert_not_called()

    def test_03_controller_recovers_after_bounded_rejections_never_freezes(self):
        pipeline = DataFlowPipeline()
        fast_ns_car = VehicleState(
            id="ns_stream",
            speed_kmh=55.0,
            edge_id="N_in",
            lane_id="N_in_1",
            direction="North",
            distance_to_stop_m=22.0,
        )
        ew_waiters = [
            VehicleState(id=f"ew_{i}", speed_kmh=0.0, waiting_time_s=30.0, edge_id="E_in", lane_id="E_in_1", direction="East", distance_to_stop_m=10.0 + i * 6.0)
            for i in range(6)
        ]
        state = _build_state(curr_phase="NS GREEN", rem_time=2, sim_time_s=35.0, ns_vehicles=[fast_ns_car], ew_vehicles=ew_waiters)
        provider = _EnforcedProviderHarness(state)

        verdicts = []
        with patch("app.core.pipeline.get_provider", return_value=provider), patch("app.core.pipeline.mqtt_client") as mock_mqtt:
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = False
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None

            # Ticks 1..3 hold safely against continuous fast stream
            for step_i in range(4):
                provider.state.overview.sim_time_s = 35.0 + step_i * 3.0
                d = asyncio.run(pipeline.run_step())
                verdicts.append(d)

        self.assertEqual(verdicts[0]["safety_status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertEqual(verdicts[1]["safety_status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertEqual(verdicts[2]["safety_status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertFalse(verdicts[2]["executed_on_hardware"])

        # Step 4 crosses bounded consecutive hold limit (3) while conflict box is empty -> recovers cleanly!
        self.assertEqual(verdicts[3]["safety_status"], SafetyStatus.SAFE_TO_EXECUTE.value)
        self.assertTrue(verdicts[3]["executed_on_hardware"])
        seq_phases = [s["phase"] for s in verdicts[3]["safety_validation"]["execution_sequence"]]
        self.assertEqual(seq_phases, ["NS_YELLOW", "ALL_RED", "EW_GREEN"])

    def test_04_sumo_provider_safety_hold_recovers_after_three_vetoes(self):
        provider = SumoTrafficProvider(start_loop=False)
        self.assertEqual(provider.get_safety_mode(), "enforced")

        hold_res = {
            "status": SafetyStatus.HOLD_CURRENT_PHASE.value,
            "is_safe": False,
            "is_phase_switch": True,
            "safety_rationale": "Dilemma zone test hold",
        }
        provider.apply_safety_gate(hold_res, "DEC-1")
        self.assertTrue(provider._safety_hold_active)
        provider.apply_safety_gate(hold_res, "DEC-2")
        self.assertTrue(provider._safety_hold_active)
        provider.apply_safety_gate(hold_res, "DEC-3")
        self.assertTrue(provider._safety_hold_active)
        # 4th hold crosses max_consecutive_safety_holds=3 -> releases hold flag so controller cannot freeze
        provider.apply_safety_gate(hold_res, "DEC-4")
        self.assertFalse(provider._safety_hold_active)

    def test_05_emergency_corridor_sequence_preserves_yellow_and_all_red(self):
        pipeline = DataFlowPipeline()
        ew_amb = VehicleState(
            id="amb_1",
            vehicle_type="ambulance",
            is_emergency=True,
            speed_kmh=40.0,
            edge_id="E_in",
            lane_id="E_in_1",
            direction="East",
            distance_to_stop_m=45.0,
        )
        state = _build_state(
            curr_phase="NS GREEN",
            rem_time=10,
            emergency_count=1,
            ew_vehicles=[ew_amb],
            junction_occupancy=0.0,
        )
        provider = _EnforcedProviderHarness(state)

        with patch("app.core.pipeline.get_provider", return_value=provider), patch("app.core.pipeline.mqtt_client") as mock_mqtt:
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = True
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None
            decision = asyncio.run(pipeline.run_step())

        self.assertEqual(decision["supervisor_status"], "APPROVED_EMERGENCY_OVERRIDE")
        self.assertEqual(decision["safety_status"], SafetyStatus.SAFE_TO_EXECUTE.value)
        self.assertTrue(decision["executed_on_hardware"])
        seq = decision["safety_validation"]["execution_sequence"]
        self.assertEqual([s["phase"] for s in seq], ["NS_YELLOW", "ALL_RED", "EW_GREEN"])
        self.assertEqual(seq[0]["duration_s"], 3.0)
        self.assertEqual(seq[1]["duration_s"], 2.0)
        self.assertEqual(seq[2]["purpose"], "EMERGENCY_GREEN")

    def test_06_camera_standby_and_safety_exception_fail_safe_no_mqtt_dispatch(self):
        pipeline = DataFlowPipeline()
        cam_provider = CameraTrafficProvider()

        with patch("app.core.pipeline.get_provider", return_value=cam_provider), patch("app.core.pipeline.mqtt_client") as mock_mqtt:
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = True
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None

            # Run 5 times to confirm NOT_VERIFIABLE NEVER bypasses via consecutive-hold counter!
            for _ in range(5):
                cam_dec = asyncio.run(pipeline.run_step())
                self.assertEqual(cam_dec["safety_status"], SafetyStatus.NOT_VERIFIABLE.value)
                self.assertFalse(cam_dec["executed_on_hardware"])
                self.assertEqual(cam_dec["mqtt_status"], "BLOCKED_BY_SAFETY")

            # Also verify 1Hz broadcaster skips standby camera hardware emission
            asyncio.run(pipeline.broadcast_signal_telemetry())
            mock_mqtt.publish_decision_plan.assert_not_called()
            mock_mqtt.publish_live_phase.assert_not_called()

        # Verify exception fail-safe: unexpected error in Safety Agent still blocks hardware cleanly
        valid_state = _build_state()
        err_provider = _EnforcedProviderHarness(valid_state)
        with (
            patch("app.core.pipeline.get_provider", return_value=err_provider),
            patch("app.core.pipeline.mqtt_client") as mock_mqtt,
            patch.object(pipeline.safety_agent, "evaluate_live_step", side_effect=RuntimeError("Sensor NaN")),
        ):
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = True
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None
            err_dec = asyncio.run(pipeline.run_step())

        self.assertEqual(err_dec["safety_status"], SafetyStatus.NOT_VERIFIABLE.value)
        self.assertFalse(err_dec["executed_on_hardware"])
        self.assertEqual(err_dec["mqtt_status"], "BLOCKED_BY_SAFETY")
        self.assertEqual(len(err_provider.applied_green_calls), 0)
        mock_mqtt.publish_decision_plan.assert_not_called()

    def test_07_simultaneous_green_fault_forces_all_red_on_mqtt(self):
        pipeline = DataFlowPipeline()
        fault_state = _build_state(simultaneous_green_fault=True)
        fault_provider = _EnforcedProviderHarness(fault_state)

        with patch("app.core.pipeline.get_provider", return_value=fault_provider), patch("app.core.pipeline.mqtt_client") as mock_mqtt:
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = True
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None
            dec = asyncio.run(pipeline.run_step())
            self.assertEqual(dec["safety_status"], SafetyStatus.EMERGENCY_CLEARANCE_REQUIRED.value)
            self.assertFalse(dec["executed_on_hardware"])
            mock_mqtt.publish_decision_plan.assert_not_called()

            asyncio.run(pipeline.broadcast_signal_telemetry())
            mock_mqtt.publish_live_phase.assert_called_once()
            _, kwargs = mock_mqtt.publish_live_phase.call_args
            self.assertEqual(kwargs["phase_cmd"], "ALL_RED")


if __name__ == "__main__":
    unittest.main()
