import asyncio
import inspect
import os
import sys
import time
import unittest
from datetime import datetime
from unittest.mock import patch

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import app.agents.safety_agent as safety_module
from app.agents.safety_agent import TrafficSafetyAgent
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
from app.data_providers.sumo_provider import SumoTrafficProvider, _resolve_config_catalog
from app.models.safety_data import SafetyStatus


def _build_live_state(
    *,
    source: str = "sumo_simulation",
    confidence: str = "exact",
    curr_phase: str = "NS GREEN",
    rem_time: int = 3,
    junction_occupancy=0.0,
    ns_internal_count: int = 0,
    ew_internal_count: int = 0,
    ns_internal_occ: float = 0.0,
    ew_internal_occ: float = 0.0,
    ns_vehicles=None,
    ew_vehicles=None,
    safety_mode: str = "shadow",
) -> TrafficState:
    ns_vehicles = ns_vehicles or []
    ew_vehicles = ew_vehicles or []
    is_ns_green = "NS" in curr_phase and "GREEN" in curr_phase
    is_ew_green = ("WE" in curr_phase or "EW" in curr_phase) and "GREEN" in curr_phase
    n_state = "GREEN" if is_ns_green else "RED"
    s_state = "GREEN" if is_ns_green else "RED"
    e_state = "GREEN" if is_ew_green else "RED"
    w_state = "GREEN" if is_ew_green else "RED"

    return TrafficState(
        source_name="Test Telemetry",
        source=source,
        confidence=confidence,
        timestamp=datetime.now().isoformat(),
        overview=OverviewState(
            source=source,
            confidence=confidence,
            total_vehicle_count=len(ns_vehicles) + len(ew_vehicles),
            avg_speed_kmh=40.0 if (ns_vehicles or ew_vehicles) else 0.0,
            total_queue_length_m=15.0,
            avg_density_veh_km=12.0,
            throughput_vph=360,
            level_of_service="B",
            active_signals=4,
            ai_control_mode="Autonomous Adaptive",
            emergency_vehicle_count=0,
            current_congestion="Moderate",
            current_signal_phase=curr_phase,
            junction_occupancy=junction_occupancy,
            junction_vehicle_count=ns_internal_count + ew_internal_count,
            ns_internal_count=ns_internal_count,
            ew_internal_count=ew_internal_count,
            ns_internal_occupancy=ns_internal_occ,
            ew_internal_occupancy=ew_internal_occ,
            safety_mode=safety_mode,
        ),
        approaches=[
            ApproachState(approach="North (N-Bound)", vehicle_count=len(ns_vehicles), avg_speed=45.0, queue_len=5.0, density=10.0, status="Optimal", vehicles=ns_vehicles),
            ApproachState(approach="South (S-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal", vehicles=[]),
            ApproachState(approach="East (E-Bound)", vehicle_count=len(ew_vehicles), avg_speed=0.0, queue_len=20.0, density=20.0, status="Moderate", vehicles=ew_vehicles),
            ApproachState(approach="West (W-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal", vehicles=[]),
        ],
        signals=[
            SignalHeadState(signal_id="SIG-N1", direction="North", state=n_state, remaining_time=rem_time),
            SignalHeadState(signal_id="SIG-S1", direction="South", state=s_state, remaining_time=rem_time),
            SignalHeadState(signal_id="SIG-E1", direction="East", state=e_state, remaining_time=rem_time),
            SignalHeadState(signal_id="SIG-W1", direction="West", state=w_state, remaining_time=rem_time),
        ],
        trends=TrendData(source=source, confidence=confidence, window="15m", volume_over_time=[], speed_over_time=[]),
        hardware_status=[],
    )


class _FakeProvider:
    def __init__(self, state: TrafficState, mode: str = "shadow"):
        self._state = state
        self._mode = mode
        self.recorded = []
        self.applied_green_calls = []

    async def get_current_state(self) -> TrafficState:
        return self._state

    def get_safety_mode(self) -> str:
        return self._mode

    def set_safety_mode(self, mode: str) -> str:
        self._mode = mode
        return mode

    def record_safety_evaluation(self, safety_res, decision_id=""):
        self.recorded.append((decision_id, safety_res))

    def set_approved_green_durations(self, ns_green: int, ew_green: int, decision_id: str = ""):
        self.applied_green_calls.append((ns_green, ew_green, decision_id))


class TestSafetyStageA(unittest.TestCase):
    def setUp(self):
        self.agent = TrafficSafetyAgent()
        self.base_sup = {
            "decision": "APPROVED",
            "executed_on_hardware": True,
            "approved_green_ns": 35,
            "approved_green_ew": 30,
            "target_direction": "East-West Corridor",
            "reason": "Policy compliant",
        }
        self.base_opt = {"target_approach": "East-West Corridor"}
        self.base_ana = {"congestion_level": "Moderate"}

    def test_01_architecture_isolation_no_mqtt_traci_gpio(self):
        src = inspect.getsource(safety_module)
        self.assertNotIn("import paho", src)
        self.assertNotIn("import traci", src)
        self.assertNotIn("mqtt_client", src)
        self.assertNotIn("RPi.GPIO", src)
        self.assertNotIn("machine", src)

    def test_02_kmh_to_mps_and_stopping_distance_formula(self):
        self.assertAlmostEqual(self.agent.kmh_to_mps(45.0), 12.5, places=3)
        self.assertAlmostEqual(self.agent.kmh_to_mps(60.0), 16.667, places=2)
        self.assertAlmostEqual(self.agent.kmh_to_mps(65.0), 18.056, places=2)

        # At 45 km/h (12.5 m/s), d = 12.5*1.0 + 12.5^2/(2*3.5) = 12.5 + 22.32 = 34.82m
        self.assertAlmostEqual(self.agent.compute_stopping_distance(45.0), 34.82, delta=0.1)
        # At 60 km/h (16.667 m/s), d = 16.67 + 277.78/7.0 = 56.35m
        self.assertAlmostEqual(self.agent.compute_stopping_distance(60.0), 56.35, delta=0.15)
        self.assertIn("Model assumption", type(self.agent.config).model_fields["reaction_time_s"].description)
        self.assertIn("Model assumption", type(self.agent.config).model_fields["braking_deceleration_mps2"].description)

    def test_03_measured_dilemma_zone_triggers_hold_on_switch(self):
        # Car moving 54 km/h (15 m/s) at 25m from stop line (< stop_dist 47.14m + 5m)
        fast_car = VehicleState(
            id="veh_fast_1",
            speed_kmh=54.0,
            edge_id="N_in",
            lane_id="N_in_1",
            direction="North",
            lane_position_m=175.0,
            distance_to_stop_m=25.0,
        )
        state = _build_live_state(curr_phase="NS GREEN", rem_time=2, ns_vehicles=[fast_car])
        res = self.agent.evaluate_live_step(state, self.base_ana, self.base_opt, self.base_sup)
        self.assertEqual(res["status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertFalse(res["is_safe"])
        self.assertTrue(res["would_block"])
        dilemma_chk = [c for c in res["safety_checks"] if c["check_name"] == "DILEMMA_ZONE_AND_STOPPING_SAFETY"][0]
        self.assertFalse(dilemma_chk["passed"])

    def test_04_safe_distance_permits_switch_with_yellow_and_all_red(self):
        # Slow queued or distant car: 54 km/h at 120m from stop line -> safely stoppable
        far_car = VehicleState(
            id="veh_far_1",
            speed_kmh=54.0,
            edge_id="N_in",
            lane_id="N_in_1",
            direction="North",
            lane_position_m=80.0,
            distance_to_stop_m=120.0,
        )
        state = _build_live_state(curr_phase="NS GREEN", rem_time=6, ns_vehicles=[far_car])
        res = self.agent.evaluate_live_step(state, self.base_ana, self.base_opt, self.base_sup)
        self.assertEqual(res["status"], SafetyStatus.SAFE_TO_EXECUTE.value)
        self.assertTrue(res["is_safe"])
        self.assertFalse(res["would_block"])
        phases = [s["phase"] for s in res["execution_sequence"]]
        self.assertEqual(phases, ["NS_YELLOW", "ALL_RED", "EW_GREEN"])
        self.assertEqual(res["execution_sequence"][0]["duration_s"], 3.0)
        self.assertEqual(res["execution_sequence"][1]["duration_s"], 2.0)

    def test_05_conflicting_corridor_single_vehicle_caught_below_015_box_avg(self):
        # Even if aggregate box occupancy is 0.12 (< 0.15), a single conflicting NS vehicle inside box blocks EW switch
        state = _build_live_state(
            curr_phase="NS GREEN",
            rem_time=1,
            junction_occupancy=0.12,
            ns_internal_count=1,
            ns_internal_occ=0.273,
        )
        res = self.agent.evaluate_live_step(state, self.base_ana, self.base_opt, self.base_sup)
        self.assertEqual(res["status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertFalse(res["is_safe"])
        self.assertTrue(res["would_block"])

    def test_06_camera_standby_and_missing_telemetry_return_not_verifiable(self):
        cam = CameraTrafficProvider()
        cam_state = asyncio.run(cam.get_current_state())
        res_cam = self.agent.evaluate_live_step(cam_state, self.base_ana, self.base_opt, self.base_sup)
        self.assertEqual(res_cam["status"], SafetyStatus.NOT_VERIFIABLE.value)
        self.assertFalse(res_cam["is_safe"])
        self.assertTrue(all(not c["verifiable"] for c in res_cam["safety_checks"] if c["check_name"] in ("CONFLICTING_MOVEMENT_OCCUPANCY", "DILEMMA_ZONE_AND_STOPPING_SAFETY")))

        # Also test missing lane distance on incoming vehicles with None occupancy
        uncalibrated_veh = VehicleState(id="u1", speed_kmh=50.0, direction="North", distance_to_stop_m=None)
        missing_state = _build_live_state(junction_occupancy=None, ns_vehicles=[uncalibrated_veh])
        res_missing = self.agent.evaluate_live_step(missing_state, self.base_ana, self.base_opt, self.base_sup)
        self.assertEqual(res_missing["status"], SafetyStatus.NOT_VERIFIABLE.value)
        self.assertFalse(res_missing["is_safe"])

    def test_07_shadow_mode_records_without_blocking_supervisor(self):
        pipeline = DataFlowPipeline()
        fast_car = VehicleState(
            id="veh_fast_shadow",
            speed_kmh=54.0,
            edge_id="N_in",
            lane_id="N_in_1",
            direction="North",
            distance_to_stop_m=22.0,
        )
        ew_waiters = [
            VehicleState(id=f"ew_{i}", speed_kmh=0.0, waiting_time_s=25.0, edge_id="E_in", lane_id="E_in_1", direction="East", distance_to_stop_m=15.0 + i * 6.0)
            for i in range(6)
        ]
        state = _build_live_state(curr_phase="NS GREEN", rem_time=2, ns_vehicles=[fast_car], ew_vehicles=ew_waiters, safety_mode="shadow")
        fake_provider = _FakeProvider(state, mode="shadow")

        with patch("app.core.pipeline.get_provider", return_value=fake_provider), patch("app.core.pipeline.mqtt_client") as mock_mqtt:
            mock_mqtt.connected = True
            mock_mqtt.is_esp32_online.return_value = False
            mock_mqtt.last_command_id = None
            mock_mqtt.latest_rtt_ms = 0
            mock_mqtt.latest_ack = None
            decision = asyncio.run(pipeline.run_step())

        self.assertEqual(decision["safety_mode"], "shadow")
        self.assertEqual(decision["safety_status"], SafetyStatus.HOLD_CURRENT_PHASE.value)
        self.assertTrue(decision["shadow_audit"]["would_block"])
        # Stage A critical invariant: Shadow Mode records would_block WITHOUT blocking Supervisor actuation
        self.assertTrue(decision["executed_on_hardware"])
        self.assertTrue(len(fake_provider.applied_green_calls) == 1)
        mock_mqtt.publish_decision_plan.assert_called_once()
        self.assertEqual(len(pipeline.get_agent_status()["agents"]), 5)

    def test_08_sumo_topology_discovery_across_all_three_networks(self):
        import traci
        catalog = _resolve_config_catalog()
        for cfg_id in ("four_lane_normal_urban", "six_lane_normal_urban", "sem5_baseline"):
            self.assertIn(cfg_id, catalog)
            try:
                traci.close()
            except Exception:
                pass
            cfg_path = catalog[cfg_id]["path"]
            provider = SumoTrafficProvider(config_path=cfg_path, start_loop=True)
            try:
                deadline = time.time() + 12.0
                diag = {}
                state = None
                while time.time() < deadline:
                    diag = provider.get_topology_diagnostics()
                    state = asyncio.run(provider.get_current_state())
                    if (
                        diag["internal_lane_corridor"]
                        and diag["incoming_lane_lengths_m"]
                        and state.overview.junction_occupancy is not None
                    ):
                        break
                    time.sleep(0.2)
                self.assertTrue(diag["incoming_lane_lengths_m"], f"{cfg_id} failed to discover incoming lane lengths")
                self.assertTrue(diag["internal_lane_corridor"], f"{cfg_id} failed to discover internal lanes")
                self.assertIn("NS", diag["internal_lane_corridor"].values())
                self.assertIn("EW", diag["internal_lane_corridor"].values())
                self.assertIsNotNone(state.overview.junction_occupancy)
                for internal_lid in diag["internal_lane_corridor"]:
                    self.assertNotIn(":J_CENTER_w", internal_lid)
                    self.assertGreater(diag["internal_lane_lengths_m"][internal_lid], 1.0)
                if state.active_vehicles:
                    incoming_seen = [v for v in state.active_vehicles if not v.in_junction_box and v.distance_to_stop_m is not None]
                    if any(v.edge_id in ("N_in", "S_in", "E_in", "W_in", "E0", "E2") for v in state.active_vehicles):
                        self.assertTrue(len(incoming_seen) > 0, f"{cfg_id} missing stop-line measurements")
            finally:
                provider.close()
                time.sleep(0.4)


if __name__ == "__main__":
    unittest.main()
