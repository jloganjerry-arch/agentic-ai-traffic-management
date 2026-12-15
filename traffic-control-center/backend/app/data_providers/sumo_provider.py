import os
import sys
import time
import logging
import threading
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional

from app.data_providers.base_provider import TrafficStateProvider
from app.data_providers.schemas import (
    TrafficState,
    OverviewState,
    ApproachState,
    VehicleState,
    SignalHeadState,
    HardwareNodeState,
    TrendData
)
from app.core.config import settings

logger = logging.getLogger(__name__)

# Ensure SUMO_HOME is set and tools directory is added to sys.path
SUMO_HOME = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
if SUMO_HOME and os.path.exists(SUMO_HOME):
    tools_path = os.path.join(SUMO_HOME, "tools")
    if tools_path not in sys.path:
        sys.path.append(tools_path)

try:
    import traci
except ImportError:
    traci = None
    logger.warning("traci module could not be imported. Ensure SUMO is installed.")

SUMO_CONFIG = settings.SUMO_CONFIG_PATH

# Corrected Incoming Approach Edge Map (excludes outgoing exit edges N_out/S_out/E_out/W_out/E1/E3)
INCOMING_EDGE_DIRECTION_MAP: Dict[str, str] = {
    "N_in": "North (N-Bound)",
    "S_in": "South (S-Bound)",
    "E_in": "East (E-Bound)",
    "W_in": "West (W-Bound)",
    # Legacy 2-approach Semester 5 network (junction2.net.xml) incoming edges only:
    "E2": "North (N-Bound)",
    "E0": "West (W-Bound)",
}
OUTGOING_EDGES = {"N_out", "S_out", "E_out", "W_out", "E1", "E3"}
EDGE_DIRECTION_MAP: Dict[str, str] = INCOMING_EDGE_DIRECTION_MAP

EDGE_FLOW_VEC: Dict[str, tuple] = {
    "N_in": (0, -1), "S_in": (0, 1), "E_in": (-1, 0), "W_in": (1, 0),
    "N_out": (0, 1), "S_out": (0, -1), "E_out": (1, 0), "W_out": (-1, 0),
    "E2": (0, -1), "E0": (1, 0), "E1": (-1, 0), "E3": (0, 1),
}

EMERGENCY_TYPES = {"emergency", "police", "ambulance", "fire", "fire_engine", "firebrigade"}

# Exact physical dimensions matching indian_vehicles.add.xml
VEHICLE_DIMENSIONS: Dict[str, tuple] = {
    "motorcycle": (2.00, 0.75),
    "scooter": (1.85, 0.70),
    "auto_rickshaw": (2.65, 1.35),
    "hatchback": (3.95, 1.72),
    "sedan": (4.50, 1.78),
    "suv": (4.75, 1.88),
    "bus": (10.80, 2.50),
    "truck": (7.80, 2.45),
    "ambulance": (5.60, 2.00),
    "fire_engine": (8.40, 2.48),
    "police": (4.55, 1.80),
}


def _normalize_vehicle_type(raw_vtype: str) -> str:
    vt = (raw_vtype or "").strip().lower()
    if vt in VEHICLE_DIMENSIONS:
        return vt
    if "motorcycle" in vt or "bike" in vt or "2w" in vt:
        return "motorcycle"
    if "scooter" in vt or "moped" in vt:
        return "scooter"
    if "auto" in vt or "rickshaw" in vt or "taxi" in vt:
        return "auto_rickshaw"
    if "hatchback" in vt:
        return "hatchback"
    if "suv" in vt or "wagon" in vt:
        return "suv"
    if "bus" in vt:
        return "bus"
    if "truck" in vt or "lorry" in vt:
        return "truck"
    if "fire" in vt:
        return "fire_engine"
    if "ambulance" in vt or "emergency" in vt:
        return "ambulance"
    if "police" in vt:
        return "police"
    return "sedan"


def _resolve_config_catalog() -> Dict[str, Dict[str, Any]]:
    sim_dir = os.path.normpath(
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "indian_traffic_simulation", "configs")
    )
    sem5_cfg = r"C:\Traffic Project\config\junction_4way_sem5.sumocfg"
    candidates = [
        ("four_lane_normal_urban", os.path.join(sim_dir, "four_lane_normal_urban.sumocfg"), "Indian 4-Lane Urban (LHD) • Normal", "four_lane", "normal_urban", True, 2),
        ("four_lane_morning_peak", os.path.join(sim_dir, "four_lane_morning_peak.sumocfg"), "Indian 4-Lane Urban (LHD) • Morning Peak", "four_lane", "morning_peak", True, 2),
        ("four_lane_evening_peak", os.path.join(sim_dir, "four_lane_evening_peak.sumocfg"), "Indian 4-Lane Urban (LHD) • Evening Peak", "four_lane", "evening_peak", True, 2),
        ("six_lane_normal_urban", os.path.join(sim_dir, "six_lane_normal_urban.sumocfg"), "Indian 6-Lane Arterial (LHD) • Normal", "six_lane", "normal_urban", True, 3),
        ("six_lane_morning_peak", os.path.join(sim_dir, "six_lane_morning_peak.sumocfg"), "Indian 6-Lane Arterial (LHD) • Morning Peak", "six_lane", "morning_peak", True, 3),
        ("six_lane_evening_peak", os.path.join(sim_dir, "six_lane_evening_peak.sumocfg"), "Indian 6-Lane Arterial (LHD) • Evening Peak", "six_lane", "evening_peak", True, 3),
        ("sem5_baseline", sem5_cfg, "Sem 5 Baseline 4-Way (RHD)", "sem5_baseline", "baseline", False, 2),
    ]
    catalog: Dict[str, Dict[str, Any]] = {}
    for cid, path, label, layout, profile, is_lhd, lanes in candidates:
        if os.path.exists(path):
            catalog[cid] = {
                "config_id": cid,
                "path": path,
                "label": label,
                "layout": layout,
                "scenario_profile": profile,
                "is_lefthand": is_lhd,
                "lanes_per_direction": lanes,
            }
    return catalog

class SumoTrafficProvider(TrafficStateProvider):
    """
    Real-Time SUMO TraCI Data Provider.
    Continuously advances the SUMO simulation in a background thread and keeps
    the latest TrafficState telemetry object, time-series history, and live dataset rows in memory.
    """

    def __init__(self, config_path: str = SUMO_CONFIG, start_loop: bool = True):
        self._source = "sumo_simulation"
        self._source_name = "SUMO Simulation Engine (TraCI Live Telemetry)"
        self._confidence = "exact"
        self.config_path = config_path
        self._latest_state: Optional[TrafficState] = None
        self._is_running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()
        self._traci_lock = threading.RLock()
        self._step_counter = 0

        # Experiment & Run Tracking (Stage 1 Data Provenance)
        self._seed: int = settings.SUMO_SEED
        self._scenario_id: str = settings.SUMO_SCENARIO_ID
        self._run_id: str = f"RUN-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        self._cumulative_throughput: int = 0
        self._monitored_incoming_lanes: List[str] = []
        self._sidewalk_lanes: set = set()
        self._incoming_edge_lengths_m: Dict[str, float] = {}
        self._incoming_lane_lengths_m: Dict[str, float] = {}
        self._internal_lane_corridor: Dict[str, str] = {}
        self._internal_lane_lengths_m: Dict[str, float] = {}
        self._config_catalog: Dict[str, Dict[str, Any]] = _resolve_config_catalog()
        self._active_config_id: str = self._infer_config_id(config_path)
        self._is_indian_net: bool = ("indian" in os.path.basename(config_path).lower()) or ("four_lane" in config_path.lower()) or ("six_lane" in config_path.lower())
        self._center_x: float = 250.0 if self._is_indian_net else 200.0
        self._center_y: float = 250.0 if self._is_indian_net else 200.0
        self._is_lefthand: bool = True if self._is_indian_net else False
        self._lanes_per_direction: int = 3 if "six_lane" in config_path.lower() else 2
        self._lane_width_m: float = 3.5 if self._is_indian_net else 3.2
        self._sidewalk_width_m: float = (2.5 if "six_lane" in config_path.lower() else 2.2) if self._is_indian_net else 0.0
        self._junction_half_extent_m: float = (14.5 if "six_lane" in config_path.lower() else 11.0) if self._is_indian_net else 10.4
        self._sim_speed: float = max(0.25, min(8.0, float(getattr(settings, "SUMO_SIMULATION_SPEED", 1.0))))
        self._is_paused: bool = False
        self._restart_requested: bool = False
        # Dynamic TLS phase index mapping {ns_green, ns_yellow, ns_all_red, ew_green, ew_yellow, ew_all_red}
        # Defaults match runtime 6-phase TLS program with genuine 2s ALL-RED clearances
        self._all_red_duration_s: float = 2.0
        self._tls_phase_map: Dict[str, int] = {
            "ns_green": 0,
            "ns_yellow": 1,
            "ns_all_red": 2,
            "ew_green": 3,
            "ew_yellow": 4,
            "ew_all_red": 5,
        }

        # SUMO TraCI Phase Tracking State
        self._last_phase_id: Optional[int] = None
        self._duration_applied_for_phase: Optional[int] = None
        self._phase_start_time: float = 0.0
        self._phase_end_time: float = 0.0
        self._current_decision_id: str = "DEC-INITIAL"
        self._pending_ns_green: Optional[int] = None
        self._pending_ew_green: Optional[int] = None
        self._pending_emergency_target_phase: Optional[int] = None
        self._manual_override_target_phase: Optional[int] = None
        self._manual_hold_duration_s: float = 60.0
        self._manual_all_red_hold_s: Optional[float] = None
        self._last_completed_green_duration_s: Optional[float] = None
        self._executed_phase_history: List[Dict[str, Any]] = []

        # Rolling time-series history buffer (max 100 points)
        self._time_series_buffer: List[Dict[str, Any]] = []

        # Rolling live dataset rows (max 20 rows newest-first)
        self._dataset_rows: List[List[Any]] = []

        # Emergency Corridor & Control Mode State
        self._emergency_corridor_active: bool = False
        self._emergency_corridor_direction: str = "North-South"
        self._emergency_vehicle_type: str = "ambulance"
        self._adaptive_mode_enabled: bool = True

        # Scenario Injector State
        self._active_scenario: str = "normal"
        self._scenario_approach: str = "North"
        self._scenario_intensity: float = 1.0
        self._scenario_impact: str = "Nominal baseline conditions across junction"

        # Signal Sequencing Mode: 'paired_corridor' (2-phase) or 'one_by_one' (4-phase)
        self._signal_mode: str = "paired_corridor"
        self._one_by_one_index: int = 0
        self._one_by_one_remaining: int = 35
        self._one_by_one_is_yellow: bool = False
        self._one_by_one_last_tick: float = time.time()
        self._one_by_one_per_approach_durations: Dict[str, int] = {
            "North": 35,
            "East": 25,
            "South": 30,
            "West": 25
        }

        # Fallback Paired Corridor Phase Tracking (when TraCI is offline/standalone)
        self._fallback_phase_index: int = 0  # 0: NS_GREEN, 1: NS_YELLOW, 2: WE_GREEN, 3: WE_YELLOW
        self._fallback_remaining: int = 35
        self._fallback_last_tick: float = time.time()
        self._fallback_all_red_remaining: int = 0
        self._fallback_all_red_next_phase: Optional[int] = None

        # GLIDE (Green Light Intelligent Dynamic Extension) Dynamic Timing Setup
        self._glide_enabled: bool = True
        self._manual_override_active: bool = False
        self._manual_override_action: str = ""
        self._glide_platoon_extension: int = 4
        self._glide_gap_out_threshold: float = 2.5
        self._glide_min_green: int = 15
        self._glide_max_green: int = 65
        self._glide_ns_green: int = 45
        self._glide_ew_green: int = 30
        self._glide_extension_active: bool = False
        self._glide_extension_applied: int = 0
        self._glide_status: str = "DYNAMIC_GLIDE_OPTIMIZED"
        self._active_remaining_green: Optional[int] = None
        self._last_sim_time: Optional[float] = None

        # Safety Agent (Agent 5) Stage A/B Integration State
        self._safety_mode: str = str(getattr(settings, "SAFETY_ENFORCEMENT_MODE", "shadow") or "shadow").lower()
        if self._safety_mode not in ("shadow", "enforced"):
            self._safety_mode = "shadow"
        self._latest_safety_status: str = "NOT_VERIFIABLE"
        self._safety_consecutive_holds: int = 0
        self._safety_hold_active: bool = False
        self._safety_hold_reason: str = ""
        self._shadow_audit_history: List[Dict[str, Any]] = []

        # Initial fallback state until simulation thread starts
        self._latest_state = self._create_default_state()

        # Start the continuous background simulation loop
        if start_loop:
            self._start_simulation_loop()

    def get_source_name(self) -> str:
        return self._source_name

    def _ensure_all_red_tls_program(self, tls_id: str):
        """
        Upgrades active static SUMO TLS logic in runtime memory to insert explicit
        ALL-RED ('r' * N) clearance intervals after every YELLOW phase so that SUMO
        and Python share an identical, race-free Green -> Yellow -> All-Red -> Green cycle.
        """
        if traci is None:
            return
        try:
            logics = traci.trafficlight.getAllProgramLogics(tls_id)
            if not logics or not logics[0].phases:
                return
            base_phases = list(logics[0].phases)
            if any(all(ch in ("r", "R") for ch in p.state) for p in base_phases):
                return

            new_phases = []
            for ph in base_phases:
                new_phases.append(
                    traci.trafficlight.Phase(float(ph.duration), str(ph.state), float(ph.minDur), float(ph.maxDur))
                )
                if "y" in ph.state or "Y" in ph.state:
                    all_red_state = "r" * len(ph.state)
                    new_phases.append(
                        traci.trafficlight.Phase(
                            float(self._all_red_duration_s),
                            all_red_state,
                            float(self._all_red_duration_s),
                            float(self._all_red_duration_s),
                        )
                    )

            if len(new_phases) > len(base_phases):
                prog_id = "sem5_allred"
                new_logic = traci.trafficlight.Logic(prog_id, 0, 0, new_phases)
                traci.trafficlight.setProgramLogic(tls_id, new_logic)
                traci.trafficlight.setProgram(tls_id, prog_id)
                logger.info(
                    f"[SUMO TLS] Activated {prog_id} ({len(new_phases)} phases with {self._all_red_duration_s}s ALL-RED clearances)"
                )
        except Exception as e:
            logger.warning(f"Could not configure runtime ALL-RED TLS program: {e}")

    def _refresh_network_topology(self):
        """
        Inspects active SUMO network geometry and TLS controlled links via TraCI
        to discover incoming lane lengths and resolve NS/EW Green, Yellow, and All-Red phase indices dynamically.
        """
        if traci is None:
            return
        try:
            raw_all_lanes = list(traci.lane.getIDList())
            all_lanes = [l for l in raw_all_lanes if not l.startswith(":")]
            incoming_lanes = []
            sidewalk_lanes = set()
            edge_lengths: Dict[str, float] = {}
            incoming_lane_lengths: Dict[str, float] = {}
            n_in_motorized = []
            n_in_ped = []
            stop_extents = []

            try:
                jids = traci.junction.getIDList()
                if "J_CENTER" in jids:
                    cx, cy = traci.junction.getPosition("J_CENTER")
                    self._center_x = float(cx)
                    self._center_y = float(cy)
            except Exception:
                pass

            for lid in all_lanes:
                edge_id = traci.lane.getEdgeID(lid)
                allowed = set()
                try:
                    allowed = set(traci.lane.getAllowed(lid))
                except Exception:
                    allowed = set()
                is_ped_only = (allowed == {"pedestrian"}) or ("indian" in self.config_path.lower() and lid.endswith("_0") and not allowed)
                if is_ped_only:
                    sidewalk_lanes.add(lid)
                    if edge_id == "N_in":
                        n_in_ped.append(lid)
                    continue

                if edge_id in INCOMING_EDGE_DIRECTION_MAP:
                    incoming_lanes.append(lid)
                    lane_len_m = float(traci.lane.getLength(lid))
                    incoming_lane_lengths[lid] = lane_len_m
                    if edge_id not in edge_lengths:
                        edge_lengths[edge_id] = lane_len_m
                    if edge_id == "N_in":
                        n_in_motorized.append(lid)
                    try:
                        shape = traci.lane.getShape(lid)
                        if shape:
                            ex, ey = shape[-1]
                            stop_extents.append(max(abs(ex - self._center_x), abs(ey - self._center_y)))
                    except Exception:
                        pass

            self._sidewalk_lanes = sidewalk_lanes
            self._monitored_incoming_lanes = incoming_lanes
            self._incoming_edge_lengths_m = edge_lengths
            self._incoming_lane_lengths_m = incoming_lane_lengths

            if n_in_motorized:
                self._lanes_per_direction = len(n_in_motorized)
                try:
                    self._lane_width_m = round(float(traci.lane.getWidth(n_in_motorized[0])), 2)
                    shp = traci.lane.getShape(n_in_motorized[0])
                    if shp:
                        self._is_lefthand = bool(shp[-1][0] > self._center_x)
                except Exception:
                    pass
            if n_in_ped:
                try:
                    self._sidewalk_width_m = round(float(traci.lane.getWidth(n_in_ped[0])), 2)
                except Exception:
                    pass
            else:
                self._sidewalk_width_m = 0.0
            if stop_extents:
                self._junction_half_extent_m = round(float(max(stop_extents)), 2)

            tls_ids = traci.trafficlight.getIDList()
            if tls_ids:
                tls_id = tls_ids[0]
                self._ensure_all_red_tls_program(tls_id)
                links = traci.trafficlight.getControlledLinks(tls_id)
                logics = traci.trafficlight.getAllProgramLogics(tls_id)
                curr_prog = traci.trafficlight.getProgram(tls_id)
                active_logic = next((lg for lg in logics if lg.programID == curr_prog), logics[0] if logics else None)

                ns_edges = {"N_in", "S_in", "E2"}
                ew_edges = {"E_in", "W_in", "E0"}
                ns_link_indices = set()
                ew_link_indices = set()
                internal_lane_corridor: Dict[str, str] = {}
                internal_lane_lengths: Dict[str, float] = {}
                for idx, grp in enumerate(links):
                    for conn in grp:
                        if conn[0].startswith(":") or conn[0] in self._sidewalk_lanes:
                            continue
                        in_edge = traci.lane.getEdgeID(conn[0])
                        corridor_lbl: Optional[str] = None
                        if in_edge in ns_edges:
                            ns_link_indices.add(idx)
                            corridor_lbl = "NS"
                        elif in_edge in ew_edges:
                            ew_link_indices.add(idx)
                            corridor_lbl = "EW"
                        if corridor_lbl and len(conn) >= 3 and conn[2]:
                            via_lane = conn[2]
                            if ":J_CENTER_w" in via_lane or via_lane in sidewalk_lanes:
                                continue
                            try:
                                via_allowed = set(traci.lane.getAllowed(via_lane))
                            except Exception:
                                via_allowed = set()
                            if via_allowed == {"pedestrian"}:
                                continue
                            internal_lane_corridor[via_lane] = corridor_lbl
                            try:
                                internal_lane_lengths[via_lane] = float(traci.lane.getLength(via_lane))
                            except Exception:
                                pass

                # Include any remaining non-pedestrian internal vehicular sub-lanes
                for lid in raw_all_lanes:
                    if lid.startswith(":") and ":J_CENTER_w" not in lid and lid not in sidewalk_lanes:
                        if lid not in internal_lane_lengths:
                            try:
                                l_allow = set(traci.lane.getAllowed(lid))
                            except Exception:
                                l_allow = set()
                            if l_allow == {"pedestrian"}:
                                continue
                            try:
                                internal_lane_lengths[lid] = float(traci.lane.getLength(lid))
                            except Exception:
                                pass

                self._internal_lane_corridor = internal_lane_corridor
                self._internal_lane_lengths_m = internal_lane_lengths

                if active_logic and active_logic.phases:
                    phase_map: Dict[str, int] = {}
                    last_axis = None
                    for p_idx, ph in enumerate(active_logic.phases):
                        st = ph.state
                        ns_green = any(st[i] in ("G", "g") for i in ns_link_indices if i < len(st))
                        ew_green = any(st[i] in ("G", "g") for i in ew_link_indices if i < len(st))
                        ns_yellow = any(st[i] in ("y", "Y") for i in ns_link_indices if i < len(st))
                        ew_yellow = any(st[i] in ("y", "Y") for i in ew_link_indices if i < len(st))
                        is_all_red = bool(st) and all(c in ("r", "R") for c in st)
                        if ns_green and not ew_green and "ns_green" not in phase_map:
                            phase_map["ns_green"] = p_idx
                            last_axis = "ns"
                        elif ns_yellow and not ew_yellow and "ns_yellow" not in phase_map:
                            phase_map["ns_yellow"] = p_idx
                            last_axis = "ns"
                        elif ew_green and not ns_green and "ew_green" not in phase_map:
                            phase_map["ew_green"] = p_idx
                            last_axis = "ew"
                        elif ew_yellow and not ns_yellow and "ew_yellow" not in phase_map:
                            phase_map["ew_yellow"] = p_idx
                            last_axis = "ew"
                        elif is_all_red:
                            if last_axis == "ns" and "ns_all_red" not in phase_map:
                                phase_map["ns_all_red"] = p_idx
                            elif last_axis == "ew" and "ew_all_red" not in phase_map:
                                phase_map["ew_all_red"] = p_idx
                    if {"ns_green", "ns_yellow", "ew_green", "ew_yellow"}.issubset(phase_map.keys()):
                        self._tls_phase_map = phase_map
                        logger.info(
                            f"[SUMO Topology] Discovered incoming edges={list(edge_lengths.keys())}, "
                            f"TLS phase map={self._tls_phase_map}"
                        )
        except Exception as e:
            logger.warning(f"Error inspecting SUMO network topology: {e}")

    def _phase_label_for_id(self, phase_id: int) -> str:
        if phase_id == self._tls_phase_map.get("ns_green"):
            return "NS GREEN"
        if phase_id == self._tls_phase_map.get("ns_yellow"):
            return "NS YELLOW"
        if phase_id == self._tls_phase_map.get("ew_green"):
            return "WE GREEN"
        if phase_id == self._tls_phase_map.get("ew_yellow"):
            return "WE YELLOW"
        if phase_id in (self._tls_phase_map.get("ns_all_red"), self._tls_phase_map.get("ew_all_red")):
            return "ALL RED"
        return f"PHASE_{phase_id}"

    def _record_completed_phase(self, prev_phase_id: int, sim_time: float, reason: str):
        duration_s = round(max(0.0, sim_time - self._phase_start_time), 2)
        label = self._phase_label_for_id(prev_phase_id)
        entry = {
            "phase_id": prev_phase_id,
            "phase_label": label,
            "start_sim_time_s": round(self._phase_start_time, 2),
            "end_sim_time_s": round(sim_time, 2),
            "actual_executed_duration_s": duration_s,
            "decision_id": self._current_decision_id,
            "reason": reason,
        }
        self._executed_phase_history.append(entry)
        if len(self._executed_phase_history) > 100:
            self._executed_phase_history.pop(0)
        if label in ("NS GREEN", "WE GREEN"):
            self._last_completed_green_duration_s = duration_s

    def get_executed_phase_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._executed_phase_history[-limit:])

    def set_approved_green_durations(self, ns_green: int, ew_green: int, decision_id: str = ""):
        """
        Applies supervisor-approved AI green durations to SUMO via TraCI setPhaseDuration.
        Applied only once per green phase instance and never overrides active emergency/manual holds.
        """
        with self._lock:
            self._pending_ns_green = ns_green
            self._pending_ew_green = ew_green
            self._current_decision_id = decision_id
            if self._adaptive_mode_enabled:
                self._glide_ns_green = ns_green
                self._glide_ew_green = ew_green
            else:
                self._glide_ns_green = 30
                self._glide_ew_green = 30
            blocked_by_override = self._emergency_corridor_active or self._manual_override_active

        if not blocked_by_override and traci is not None and self._is_running:
            with self._traci_lock:
                try:
                    tls_ids = traci.trafficlight.getIDList()
                    if tls_ids:
                        tls_id = tls_ids[0]
                        curr_phase = int(traci.trafficlight.getPhase(tls_id))
                        active_ns = ns_green if self._adaptive_mode_enabled else 30
                        active_ew = ew_green if self._adaptive_mode_enabled else 30
                        ew_idx = self._tls_phase_map["ew_green"]
                        ns_idx = self._tls_phase_map["ns_green"]
                        if curr_phase == ew_idx and self._duration_applied_for_phase != ew_idx:
                            traci.trafficlight.setPhaseDuration(tls_id, float(active_ew))
                            self._duration_applied_for_phase = ew_idx
                            logger.info(f"[SUMO TraCI] Set initial WE GREEN duration {active_ew}s for Phase {ew_idx} (Decision: {decision_id})")
                        elif curr_phase == ns_idx and self._duration_applied_for_phase != ns_idx:
                            traci.trafficlight.setPhaseDuration(tls_id, float(active_ns))
                            self._duration_applied_for_phase = ns_idx
                            logger.info(f"[SUMO TraCI] Set initial NS GREEN duration {active_ns}s for Phase {ns_idx} (Decision: {decision_id})")
                except Exception as e:
                    logger.warning(f"Note setting SUMO phase duration via TraCI: {e}")

    def trigger_emergency_corridor(self, direction: str = "North-South", active: bool = True, vehicle_type: str = "ambulance"):
        """
        Triggers safe green corridor preemption for emergency vehicles.
        Never produces a direct opposing GREEN->GREEN jump or skips mandatory YELLOW/ALL-RED clearance.
        """
        is_ns = ("North" in direction or "South" in direction or "NS" in direction)
        with self._lock:
            self._emergency_corridor_active = active
            self._emergency_corridor_direction = direction
            self._emergency_vehicle_type = vehicle_type
            ns_green_idx = self._tls_phase_map["ns_green"]
            ns_yellow_idx = self._tls_phase_map["ns_yellow"]
            ew_green_idx = self._tls_phase_map["ew_green"]
            ew_yellow_idx = self._tls_phase_map["ew_yellow"]
            ns_all_red_idx = self._tls_phase_map.get("ns_all_red")
            ew_all_red_idx = self._tls_phase_map.get("ew_all_red")
            target_green = ns_green_idx if is_ns else ew_green_idx
            yellow_dur = 5.0 if self._active_scenario == "weather_hazard" else 3.0

            if not active:
                self._pending_emergency_target_phase = None
            else:
                self._pending_emergency_target_phase = target_green

            if not self._is_running:
                if not active:
                    self._fallback_all_red_remaining = 0
                    self._fallback_all_red_next_phase = None
                    return
                fb_target = 0 if is_ns else 2
                opp_green = 2 if is_ns else 0
                opp_yellow = 3 if is_ns else 1
                if self._fallback_phase_index == fb_target and self._fallback_all_red_remaining == 0:
                    self._fallback_remaining = max(self._fallback_remaining, 90)
                    self._pending_emergency_target_phase = None
                elif self._fallback_phase_index == opp_green and self._fallback_all_red_remaining == 0:
                    self._fallback_phase_index = opp_yellow
                    self._fallback_remaining = int(yellow_dur)
                    self._fallback_all_red_next_phase = fb_target
                    self._pending_emergency_target_phase = fb_target
                elif self._fallback_all_red_remaining > 0:
                    self._fallback_all_red_next_phase = fb_target
                else:
                    self._fallback_all_red_next_phase = fb_target
                return

        if traci is not None and self._is_running:
            with self._traci_lock:
                try:
                    tls_ids = traci.trafficlight.getIDList()
                    if not tls_ids:
                        return
                    tls_id = tls_ids[0]
                    curr_phase = int(traci.trafficlight.getPhase(tls_id))
                    sim_time = float(traci.simulation.getTime())
                    next_sw = float(traci.trafficlight.getNextSwitch(tls_id))
                    curr_rem = max(0.5, next_sw - sim_time)

                    if not active:
                        normal_dur = float(
                            (self._pending_ns_green if curr_phase == ns_green_idx else self._pending_ew_green)
                            or (self._glide_ns_green if curr_phase == ns_green_idx else self._glide_ew_green)
                        )
                        if curr_phase in (ns_green_idx, ew_green_idx) and curr_rem > normal_dur:
                            traci.trafficlight.setPhaseDuration(tls_id, normal_dur)
                        logger.info("[SUMO TraCI] Emergency corridor deactivated; restored normal phase bounds.")
                        return

                    if curr_phase == target_green:
                        traci.trafficlight.setPhaseDuration(tls_id, 90.0)
                        with self._lock:
                            self._pending_emergency_target_phase = None
                            self._phase_end_time = sim_time + 90.0
                        logger.info(
                            f"[SUMO TraCI] Emergency corridor active on current green Phase {target_green} ({direction}); holding 90s."
                        )
                    elif curr_phase in (ns_green_idx, ew_green_idx):
                        # Opposing GREEN is active -> MUST execute YELLOW clearance before target GREEN
                        clearance_yellow = ns_yellow_idx if curr_phase == ns_green_idx else ew_yellow_idx
                        traci.trafficlight.setPhase(tls_id, clearance_yellow)
                        traci.trafficlight.setPhaseDuration(tls_id, float(yellow_dur))
                        logger.info(
                            f"[SUMO TraCI] Emergency corridor requested ({direction}): initiating safe {yellow_dur:.0f}s YELLOW "
                            f"clearance (Phase {clearance_yellow}) prior to ALL-RED and Phase {target_green}."
                        )
                    elif curr_phase in (ns_yellow_idx, ew_yellow_idx):
                        # Preserve ongoing YELLOW interval without skipping
                        logger.info(
                            f"[SUMO TraCI] Emergency corridor queued behind active YELLOW Phase {curr_phase}; "
                            f"target Phase {target_green} will follow clearance."
                        )
                    elif curr_phase in (ns_all_red_idx, ew_all_red_idx):
                        # Both ALL-RED phases hold identical 'r'*N state; route seamlessly into target_green after remaining ALL-RED
                        desired_all_red = ew_all_red_idx if target_green == ns_green_idx else ns_all_red_idx
                        if desired_all_red is not None and curr_phase != desired_all_red:
                            traci.trafficlight.setPhase(tls_id, desired_all_red)
                            traci.trafficlight.setPhaseDuration(tls_id, curr_rem)
                        logger.info(
                            f"[SUMO TraCI] Emergency corridor queued cleanly through ALL-RED ({curr_rem:.1f}s remaining) -> Phase {target_green}."
                        )
                except Exception as e:
                    logger.warning(f"Error executing safe TraCI emergency corridor transition: {e}")

    def manual_signal_override(self, action: str, duration: int = 60) -> Dict[str, Any]:
        """
        Police officer manual signal intervention:
        - HOLD_NS: Hold North-South green (via yellow + all-red clearance if coming from EW green)
        - HOLD_EW: Hold East-West green (via yellow + all-red clearance if coming from NS green)
        - ALL_RED: Genuine ALL-RED ('r'*N) hold (via yellow clearance if coming from active green)
        - RESUME_AUTO: Resume autonomous adaptive cycle
        """
        with self._lock:
            if action == "RESUME_AUTO":
                self._manual_override_active = False
                self._manual_override_action = ""
                self._manual_override_target_phase = None
                self._manual_all_red_hold_s = None
                self._emergency_corridor_active = False
                self._pending_emergency_target_phase = None
                self._adaptive_mode_enabled = True
                self._glide_status = "DYNAMIC_GLIDE_OPTIMIZED"
                if self._latest_state and self._latest_state.overview:
                    self._latest_state.overview.ai_control_mode = "Autonomous Adaptive"
                logger.info("[SUMO Provider] Police Override: Resumed Autonomous AI Mode")
                return {"status": "SUCCESS", "action": action, "message": "Autonomous adaptive signal timing resumed."}

            self._manual_override_active = True
            self._manual_override_action = action
            self._emergency_corridor_active = False
            self._pending_emergency_target_phase = None
            self._adaptive_mode_enabled = False
            self._glide_status = f"MANUAL_POLICE_OVERRIDE_{action}"
            self._manual_hold_duration_s = float(duration)

            ns_green_idx = self._tls_phase_map["ns_green"]
            ns_yellow_idx = self._tls_phase_map["ns_yellow"]
            ew_green_idx = self._tls_phase_map["ew_green"]
            ew_yellow_idx = self._tls_phase_map["ew_yellow"]
            ns_all_red_idx = self._tls_phase_map.get("ns_all_red")
            ew_all_red_idx = self._tls_phase_map.get("ew_all_red")

            if action == "HOLD_NS":
                target_phase = ns_green_idx
                phase_label = "NS GREEN"
                self._manual_all_red_hold_s = None
            elif action == "HOLD_EW":
                target_phase = ew_green_idx
                phase_label = "WE GREEN"
                self._manual_all_red_hold_s = None
            else:
                target_phase = ns_all_red_idx if ns_all_red_idx is not None else ns_yellow_idx
                phase_label = "ALL RED"
                self._manual_all_red_hold_s = float(duration)

            self._manual_override_target_phase = target_phase

            if not self._is_running:
                if action == "ALL_RED":
                    self._fallback_all_red_remaining = duration
                    self._fallback_all_red_next_phase = self._fallback_phase_index
                else:
                    self._fallback_all_red_remaining = 0
                    self._fallback_phase_index = 0 if action == "HOLD_NS" else 2
                    self._fallback_remaining = duration

            if self._latest_state and self._latest_state.overview:
                self._latest_state.overview.ai_control_mode = f"POLICE_OVERRIDE_{action}"
                if not self._is_running:
                    self._latest_state.overview.current_signal_phase = phase_label

        if traci is not None and self._is_running:
            with self._traci_lock:
                try:
                    tls_ids = traci.trafficlight.getIDList()
                    if tls_ids:
                        tls_id = tls_ids[0]
                        curr_phase = int(traci.trafficlight.getPhase(tls_id))
                        yellow_dur = 5.0 if self._active_scenario == "weather_hazard" else 3.0
                        if action == "ALL_RED":
                            if curr_phase in (ns_green_idx, ew_green_idx):
                                clear_yellow = ns_yellow_idx if curr_phase == ns_green_idx else ew_yellow_idx
                                traci.trafficlight.setPhase(tls_id, clear_yellow)
                                traci.trafficlight.setPhaseDuration(tls_id, float(yellow_dur))
                            elif curr_phase in (ns_all_red_idx, ew_all_red_idx):
                                traci.trafficlight.setPhaseDuration(tls_id, float(duration))
                                self._manual_override_target_phase = None
                            elif ns_all_red_idx is None:
                                ryg = traci.trafficlight.getRedYellowGreenState(tls_id)
                                traci.trafficlight.setRedYellowGreenState(tls_id, "r" * len(ryg))
                                traci.trafficlight.setPhaseDuration(tls_id, float(duration))
                                self._manual_override_target_phase = None
                        elif curr_phase == target_phase:
                            traci.trafficlight.setPhaseDuration(tls_id, float(duration))
                            self._manual_override_target_phase = None
                        elif curr_phase in (ns_green_idx, ew_green_idx):
                            clear_yellow = ns_yellow_idx if curr_phase == ns_green_idx else ew_yellow_idx
                            traci.trafficlight.setPhase(tls_id, clear_yellow)
                            traci.trafficlight.setPhaseDuration(tls_id, float(yellow_dur))
                except Exception as e:
                    logger.warning(f"Error applying TraCI manual override: {e}")

        logger.info(f"[SUMO Provider] Police Manual Signal Override applied: {action} ({duration}s)")
        return {"status": "SUCCESS", "action": action, "duration": duration, "message": f"Manual override {action} active for {duration}s."}

    def set_adaptive_mode(self, enabled: bool):
        """Toggles between AI Adaptive Signal Timing and Fixed Signal Timing mode."""
        with self._lock:
            self._adaptive_mode_enabled = enabled
            self._glide_enabled = enabled
            if not enabled:
                self._glide_ns_green = 30
                self._glide_ew_green = 30
                self._one_by_one_per_approach_durations = {"North": 30, "East": 30, "South": 30, "West": 30}
                self._glide_status = "FIXED_CYCLE_SCHEDULE"
            else:
                self._glide_status = "DYNAMIC_GLIDE_OPTIMIZED"

            if self._latest_state is not None:
                if self._latest_state.overview:
                    self._latest_state.overview.ai_control_mode = "Autonomous Adaptive" if enabled else "Fixed Cycle"
                if self._latest_state.signals:
                    for sig in self._latest_state.signals:
                        sig.mode = "Autonomous Adaptive" if enabled else "Fixed Cycle"
        logger.info(f"[SUMO TraCI] Adaptive Signal Timing Mode set to: {enabled}")

    def set_signal_mode(self, mode: str) -> str:
        """
        Sets signal sequencing mode.
        Excludes desynchronized 'one_by_one' mode when live SUMO TraCI simulation is active,
        enforcing synchronized 'paired_corridor' operation.
        """
        with self._lock:
            if mode == "one_by_one" and self._is_running:
                logger.warning(
                    "[SUMO Provider] Excluded desynchronized 'one_by_one' mode while live SUMO TraCI is active; "
                    "retaining synchronized 'paired_corridor' mode."
                )
                self._signal_mode = "paired_corridor"
                return self._signal_mode

            if mode in ["one_by_one", "paired_corridor"]:
                self._signal_mode = mode
                if mode == "one_by_one":
                    self._one_by_one_index = 0
                    self._one_by_one_remaining = self._one_by_one_per_approach_durations.get("North", 35)
                    self._one_by_one_is_yellow = False
                    self._one_by_one_last_tick = time.time()
        logger.info(f"[SUMO Provider] Signal Sequencing Mode set to: {self._signal_mode}")
        return self._signal_mode

    def get_signal_mode(self) -> str:
        """Gets active signal sequencing mode."""
        with self._lock:
            return self._signal_mode

    def set_approved_individual_durations(self, durations: Dict[str, int], decision_id: str = ""):
        """Applies per-approach green times for One-by-One 4-phase mode."""
        with self._lock:
            if self._adaptive_mode_enabled and durations:
                self._one_by_one_per_approach_durations.update(durations)
            elif not self._adaptive_mode_enabled:
                self._one_by_one_per_approach_durations = {"North": 30, "East": 30, "South": 30, "West": 30}
            self._current_decision_id = decision_id
        logger.info(f"[SUMO Provider] Set One-by-One individual approach green allocations: {self._one_by_one_per_approach_durations} (Decision: {decision_id})")

    def get_glide_setup(self) -> Dict[str, Any]:
        """Gets current GLIDE (Green Light Intelligent Dynamic Extension) dynamic timing parameters."""
        with self._lock:
            return {
                "glide_enabled": self._glide_enabled,
                "adaptive_mode_enabled": self._adaptive_mode_enabled,
                "signal_mode": self._signal_mode,
                "platoon_extension_s": self._glide_platoon_extension,
                "gap_out_threshold_s": self._glide_gap_out_threshold,
                "min_green_s": self._glide_min_green,
                "max_green_s": self._glide_max_green,
                "ns_green_s": self._glide_ns_green,
                "ew_green_s": self._glide_ew_green,
                "extension_active": self._glide_extension_active,
                "extension_applied_s": self._glide_extension_applied,
                "status": self._glide_status,
                "active_approach_durations": dict(self._one_by_one_per_approach_durations),
                "active_phase_index": self._one_by_one_index,
                "active_approach": ["North", "East", "South", "West"][self._one_by_one_index],
                "remaining_seconds": self._one_by_one_remaining
            }

    def set_glide_setup(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Updates GLIDE dynamic timing setup parameters for both paired corridors and 4-phase mode."""
        with self._lock:
            if "enabled" in params or "glide_enabled" in params:
                val = bool(params.get("enabled", params.get("glide_enabled", True)))
                self._glide_enabled = val
                self._adaptive_mode_enabled = val
                self._glide_status = "DYNAMIC_GLIDE_OPTIMIZED" if val else "FIXED_CYCLE_SCHEDULE"
            if "platoon_extension_s" in params:
                self._glide_platoon_extension = max(1, min(15, int(params["platoon_extension_s"])))
            if "gap_out_threshold_s" in params:
                self._glide_gap_out_threshold = max(1.0, min(8.0, float(params["gap_out_threshold_s"])))
            if "min_green_s" in params:
                self._glide_min_green = max(5, min(30, int(params["min_green_s"])))
            if "max_green_s" in params:
                self._glide_max_green = max(30, min(120, int(params["max_green_s"])))
            if "ns_green_s" in params or "ns_green" in params:
                self._glide_ns_green = max(15, min(90, int(params.get("ns_green_s", params.get("ns_green", 45)))))
                self.set_approved_green_durations(self._glide_ns_green, self._glide_ew_green, "DEC-GLIDE-SETUP")
            if "ew_green_s" in params or "ew_green" in params:
                self._glide_ew_green = max(15, min(90, int(params.get("ew_green_s", params.get("ew_green", 30)))))
                self.set_approved_green_durations(self._glide_ns_green, self._glide_ew_green, "DEC-GLIDE-SETUP")
            if "durations" in params and isinstance(params["durations"], dict):
                self._one_by_one_per_approach_durations.update(params["durations"])
        logger.info(f"[SUMO Provider] Updated GLIDE Dynamic Timing Setup: {self.get_glide_setup()}")
        return self.get_glide_setup()

    def inject_scenario(self, scenario: str, approach: str = "North", intensity: float = 1.0, details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Dynamically injects a stress-test traffic scenario into the SUMO / AI pipeline."""
        with self._lock:
            self._active_scenario = scenario
            self._scenario_approach = approach or "North"
            self._scenario_intensity = max(0.5, min(3.0, float(intensity)))

            if scenario == "rush_hour":
                self._scenario_impact = f"Rush Hour Surge active on {self._scenario_approach} corridor ({self._scenario_intensity:.1f}x volume). AI dynamically expanding green phase allocation."
            elif scenario == "emergency_corridor":
                self._scenario_impact = f"Emergency Priority Corridor triggered for {self._scenario_approach}. Instant green preemption wave granted."
                self.trigger_emergency_corridor(direction=self._scenario_approach, active=True)
            elif scenario == "accident_blockage":
                self._scenario_impact = f"Accident / Lane Blockage detected on {self._scenario_approach} corridor. AI rerouting & throttling incoming flow."
            elif scenario == "weather_hazard":
                self._scenario_impact = "Adverse Weather Hazard (Heavy Rain/Fog). Reduced road friction, -40% speed limit, +4s clearance."
            else:
                self._active_scenario = "normal"
                self._scenario_impact = "Nominal baseline traffic conditions across junction"
                self.trigger_emergency_corridor(active=False)

        logger.info(f"[SUMO Provider] Scenario injected: {scenario} (Approach: {approach}, Intensity: {intensity})")
        return {
            "status": "SUCCESS",
            "active_scenario": self._active_scenario,
            "scenario_label": self._active_scenario.replace("_", " ").title(),
            "description": self._scenario_impact,
            "ai_response_plan": "AI Supervisor dynamically updated signal timing matrices and corridor clearance parameters.",
            "affected_approaches": [approach] if approach else ["North", "South", "East", "West"]
        }

    def get_active_scenario(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "active_scenario": self._active_scenario,
                "scenario_label": self._active_scenario.replace("_", " ").title(),
                "description": self._scenario_impact,
                "approach": self._scenario_approach,
                "intensity": self._scenario_intensity
            }

    def _infer_config_id(self, path: str) -> str:
        norm = os.path.normcase(os.path.normpath(path or ""))
        for cid, entry in self._config_catalog.items():
            if os.path.normcase(os.path.normpath(entry["path"])) == norm:
                return cid
        base = os.path.basename(path or "").lower()
        for cid in self._config_catalog:
            if cid in base:
                return cid
        return "custom"

    def _get_network_meta(self) -> Dict[str, Any]:
        entry = self._config_catalog.get(self._active_config_id, {})
        road_half_w = (self._lanes_per_direction * self._lane_width_m) + self._sidewalk_width_m
        return {
            "config_id": self._active_config_id,
            "layout": entry.get("layout", "six_lane" if self._lanes_per_direction >= 3 else ("four_lane" if self._is_lefthand else "sem5_baseline")),
            "scenario_profile": entry.get("scenario_profile", "normal_urban"),
            "label": entry.get("label", os.path.basename(self.config_path)),
            "center_x": round(self._center_x, 2),
            "center_y": round(self._center_y, 2),
            "is_lefthand": self._is_lefthand,
            "lanes_per_direction": self._lanes_per_direction,
            "lane_width_m": self._lane_width_m,
            "sidewalk_width_m": self._sidewalk_width_m,
            "road_half_width_m": round(road_half_w, 2),
            "junction_half_extent_m": self._junction_half_extent_m,
            "incoming_edge_lengths_m": dict(self._incoming_edge_lengths_m),
            "sim_speed": self._sim_speed,
            "is_paused": self._is_paused,
        }

    def get_simulation_control_state(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "active_config_id": self._active_config_id,
                "sim_speed": self._sim_speed,
                "is_paused": self._is_paused,
                "available_configs": [
                    {
                        "config_id": c["config_id"],
                        "label": c["label"],
                        "layout": c["layout"],
                        "scenario_profile": c["scenario_profile"],
                        "is_lefthand": c["is_lefthand"],
                        "lanes_per_direction": c["lanes_per_direction"],
                    }
                    for c in self._config_catalog.values()
                ],
            }

    def set_simulation_speed(self, speed: Optional[float] = None, paused: Optional[bool] = None) -> Dict[str, Any]:
        with self._lock:
            if speed is not None:
                self._sim_speed = max(0.25, min(8.0, float(speed)))
            if paused is not None:
                self._is_paused = bool(paused)
            return {"sim_speed": self._sim_speed, "is_paused": self._is_paused}

    def switch_simulation_config(self, config_id: str) -> Dict[str, Any]:
        entry = self._config_catalog.get(config_id)
        if not entry:
            return {
                "status": "ERROR",
                "message": f"Unknown simulation config '{config_id}'.",
                "available_configs": list(self._config_catalog.keys()),
            }
        with self._lock:
            self.config_path = entry["path"]
            self._active_config_id = config_id
            self._is_indian_net = entry["is_lefthand"]
            self._center_x = 250.0 if entry["is_lefthand"] else 200.0
            self._center_y = 250.0 if entry["is_lefthand"] else 200.0
            self._is_lefthand = entry["is_lefthand"]
            self._lanes_per_direction = entry["lanes_per_direction"]
            self._lane_width_m = 3.5 if entry["is_lefthand"] else 3.2
            self._sidewalk_width_m = (2.5 if entry["lanes_per_direction"] >= 3 else 2.2) if entry["is_lefthand"] else 0.0
            self._junction_half_extent_m = (14.5 if entry["lanes_per_direction"] >= 3 else 11.0) if entry["is_lefthand"] else 10.4
            self._scenario_id = entry["scenario_profile"]
            self._restart_requested = True
            self._is_paused = False
        logger.info(f"[SUMO Provider] Switched configuration to {config_id} ({entry['path']})")
        return {"status": "SUCCESS", "active_config_id": config_id, "network_meta": self._get_network_meta()}

    def _start_simulation_loop(self):
        if traci is None:
            logger.error("TraCI module missing. Live SUMO telemetry disabled.")
            return

        self._is_running = True
        self._thread = threading.Thread(target=self._run_simulation_thread, daemon=True)
        self._thread.start()

    def close(self):
        """Cleanly terminates the simulation loop and closes TraCI/sumo child processes."""
        if not self._is_running:
            return
        self._is_running = False
        if traci is not None and self._thread is not None:
            with self._traci_lock:
                try:
                    traci.close()
                except Exception:
                    pass

    def _run_simulation_thread(self):
        logger.info(f"Starting continuous SUMO TraCI background loop using config: {self.config_path}")

        while self._is_running:
            try:
                # Start SUMO via TraCI with deterministic seed tracking
                self._run_id = f"RUN-{datetime.now().strftime('%Y%m%d-%H%M%S')}-S{self._seed}"
                self._cumulative_throughput = 0
                self._last_phase_id = None
                self._duration_applied_for_phase = None
                self._active_remaining_green = None
                self._last_sim_time = None
                self._pending_emergency_target_phase = None
                self._manual_override_target_phase = None
                self._manual_all_red_hold_s = None
                self._last_completed_green_duration_s = None
                if self._signal_mode == "one_by_one":
                    self._signal_mode = "paired_corridor"

                sumo_cmd = ["sumo", "-c", self.config_path, "--seed", str(self._seed), "--no-step-log", "true"]
                with self._traci_lock:
                    traci.start(sumo_cmd)
                    self._refresh_network_topology()
                logger.info(f"SUMO TraCI simulation instance started ({self._run_id}).")

                while self._is_running:
                    if self._restart_requested:
                        self._restart_requested = False
                        logger.info(f"[SUMO Provider] Reloading TraCI for config {self._active_config_id}...")
                        break

                    if self._is_paused:
                        time.sleep(0.15)
                        continue

                    with self._traci_lock:
                        traci.simulationStep()
                        self._step_counter += 1
                        state = self._extract_telemetry_state()
                        with self._lock:
                            self._latest_state = state
                        min_expected = traci.simulation.getMinExpectedNumber()

                    # Control simulation step pace dynamically outside TraCI lock
                    time.sleep(1.0 / max(0.25, float(self._sim_speed)))

                    if min_expected <= 0:
                        logger.info("SUMO simulation completed step limit. Restarting loop...")
                        break

                with self._traci_lock:
                    try:
                        traci.close()
                    except Exception:
                        pass

            except Exception as e:
                logger.warning(f"SUMO TraCI simulation step note: {e}")
                with self._traci_lock:
                    try:
                        traci.close()
                    except Exception:
                        pass
                time.sleep(1.0)  # Wait before attempting restart

    def _build_hardware_nodes(
        self,
        n_state: str,
        s_state: str,
        e_state: str,
        w_state: str,
        duration_sec: int,
    ) -> List[HardwareNodeState]:
        """Builds honest HardwareNodeState entries using real MQTT/ESP32 status and verified 12-pin GPIO assignments."""
        from app.mqtt.mqtt_client import ESP32_GPIO_PIN_MAP, TOPIC_CONTROL, mqtt_client

        metrics = mqtt_client.get_comm_metrics()
        esp32_online = bool(metrics["esp32_online"])
        broker_ok = bool(metrics["broker_connected"])
        hw_status = "ONLINE" if esp32_online else "OFFLINE"
        broker_label = "CONNECTED" if broker_ok else "DISCONNECTED"
        rtt_ms = (
            int(round(metrics["latest_rtt_ms"]))
            if (esp32_online and metrics.get("latest_rtt_ms") is not None)
            else 0
        )

        if esp32_online and mqtt_client.last_ack_epoch is not None and mqtt_client.latest_ack:
            ack_age_s = max(0, int(round(time.time() - mqtt_client.last_ack_epoch)))
            ack_cmd = mqtt_client.latest_ack.get("command_id", "")
            last_ack_label = f"{ack_age_s}s ago ({ack_cmd})"
        else:
            last_ack_label = "UNVERIFIED (ESP32 OFFLINE)"

        gpio_ver = mqtt_client.latest_gpio_verification or {}
        reported_map = gpio_ver.get("reported_gpio") if isinstance(gpio_ver, dict) else None
        cmd_id = metrics.get("last_command_id") or ""

        nodes: List[HardwareNodeState] = []
        state_pairs = [
            ("ESP32-J1-N", "Signal Controller North", "north", n_state),
            ("ESP32-J1-S", "Signal Controller South", "south", s_state),
            ("ESP32-J1-E", "Signal Controller East", "east", e_state),
            ("ESP32-J1-W", "Signal Controller West", "west", w_state),
        ]

        for node_id, role, dir_key, sig_state in state_pairs:
            pins = ESP32_GPIO_PIN_MAP[dir_key]
            g_pin, y_pin, r_pin = pins["green"], pins["yellow"], pins["red"]

            if isinstance(reported_map, dict) and dir_key in reported_map:
                rep = reported_map[dir_key]
                gpio_desc = (
                    f"GPIO {g_pin}(G)={'HIGH' if rep.get('green') else 'LOW'}, "
                    f"GPIO {y_pin}(Y)={'HIGH' if rep.get('yellow') else 'LOW'}, "
                    f"GPIO {r_pin}(R)={'HIGH' if rep.get('red') else 'LOW'} [ACK Verified]"
                )
            else:
                g_lvl = "HIGH" if sig_state == "GREEN" else "LOW"
                y_lvl = "HIGH" if sig_state == "YELLOW" else "LOW"
                r_lvl = "HIGH" if sig_state == "RED" else "LOW"
                gpio_desc = (
                    f"GPIO {g_pin}(G)={g_lvl}, GPIO {y_pin}(Y)={y_lvl}, GPIO {r_pin}(R)={r_lvl} "
                    f"[Expected; {'Online' if esp32_online else 'ESP32 Offline'}]"
                )

            payload_str = (
                f'{{"command_id": "{cmd_id}", "approach": "{dir_key}", '
                f'"state": "{sig_state}", "duration_sec": {duration_sec}}}'
            )
            nodes.append(
                HardwareNodeState(
                    node_id=node_id,
                    role=role,
                    status=hw_status,
                    latency_ms=rtt_ms,
                    firmware="v3.0-stage3",
                    mqtt_status=broker_label,
                    publish_topic=TOPIC_CONTROL,
                    latest_payload=payload_str,
                    gpio_states=gpio_desc,
                    last_ack_time=last_ack_label,
                )
            )
        return nodes

    def _extract_telemetry_state(self) -> TrafficState:
        now_dt = datetime.now()
        now_str = now_dt.isoformat()
        time_hhmmss = now_dt.strftime("%H:%M:%S")

        # Vehicle IDs and arrival counts (measured directly via TraCI)
        veh_ids = []
        step_arrived = 0
        sim_time = 0.0
        if traci is not None and self._is_running:
            try:
                veh_ids = traci.vehicle.getIDList()
                step_arrived = int(traci.simulation.getArrivedNumber())
                self._cumulative_throughput += step_arrived
                sim_time = float(traci.simulation.getTime())
            except Exception:
                veh_ids = []
                step_arrived = 0

        speeds_kmh = []
        waiting_times = []
        emergency_count = 0
        active_vehicles_list: List[VehicleState] = []
        ns_internal_count = 0
        ew_internal_count = 0
        ns_occ_by_lane: Dict[str, float] = {}
        ew_occ_by_lane: Dict[str, float] = {}

        # Approach buckets strictly for INCOMING motorized edges (excluding outgoing exit edges & sidewalks)
        approach_metrics: Dict[str, Dict[str, Any]] = {
            "North (N-Bound)": {"count": 0, "speed_sum": 0.0, "wait_sum": 0.0, "halting": 0, "edge_id": "N_in", "vehicles": []},
            "South (S-Bound)": {"count": 0, "speed_sum": 0.0, "wait_sum": 0.0, "halting": 0, "edge_id": "S_in", "vehicles": []},
            "East (E-Bound)": {"count": 0, "speed_sum": 0.0, "wait_sum": 0.0, "halting": 0, "edge_id": "E_in", "vehicles": []},
            "West (W-Bound)": {"count": 0, "speed_sum": 0.0, "wait_sum": 0.0, "halting": 0, "edge_id": "W_in", "vehicles": []},
        }

        for vid in veh_ids:
            try:
                edge_id = traci.vehicle.getRoadID(vid)
                lane_id = traci.vehicle.getLaneID(vid)
                if lane_id in self._sidewalk_lanes:
                    continue

                pos_x, pos_y = traci.vehicle.getPosition(vid)
                angle = float(traci.vehicle.getAngle(vid))
                spd_m_s = float(traci.vehicle.getSpeed(vid))
                spd_kmh = max(0.0, spd_m_s * 3.6)
                wait_s = float(traci.vehicle.getWaitingTime(vid))
                raw_vtype = traci.vehicle.getTypeID(vid)
                vtype = _normalize_vehicle_type(raw_vtype)
                is_emerg = vtype in EMERGENCY_TYPES or any(et in raw_vtype.lower() for et in EMERGENCY_TYPES)
                v_len, v_wid = VEHICLE_DIMENSIONS.get(vtype, (4.5, 1.8))

                lane_pos: Optional[float] = None
                dist_to_stop: Optional[float] = None
                in_junc_box = False
                try:
                    lane_pos = float(traci.vehicle.getLanePosition(vid))
                except Exception:
                    lane_pos = None

                sigs = 0
                try:
                    sigs = int(traci.vehicle.getSignals(vid))
                except Exception:
                    sigs = 0
                is_braking = bool(sigs & 8) or spd_kmh < 2.0
                turn_sig = "hazard" if (sigs & 4) else ("left" if (sigs & 2) else ("right" if (sigs & 1) else "none"))
                if turn_sig == "none" and max(abs(pos_x - self._center_x), abs(pos_y - self._center_y)) <= 45.0:
                    try:
                        rte = traci.vehicle.getRoute(vid)
                        if len(rte) >= 2 and rte[0] in EDGE_FLOW_VEC and rte[-1] in EDGE_FLOW_VEC:
                            u = EDGE_FLOW_VEC[rte[0]]
                            v = EDGE_FLOW_VEC[rte[-1]]
                            cross = u[0] * v[1] - u[1] * v[0]
                            if cross > 0:
                                turn_sig = "left"
                            elif cross < 0:
                                turn_sig = "right"
                    except Exception:
                        pass

                short_dir = "North"
                direction = INCOMING_EDGE_DIRECTION_MAP.get(edge_id)
                if direction:
                    short_dir = direction.split(" ")[0]
                    lane_len = self._incoming_lane_lengths_m.get(lane_id) or self._incoming_edge_lengths_m.get(edge_id)
                    if lane_len is not None and lane_pos is not None:
                        dist_to_stop = round(max(0.0, lane_len - lane_pos), 2)
                elif edge_id in OUTGOING_EDGES:
                    short_dir = {"N_out": "North", "S_out": "South", "E_out": "East", "W_out": "West", "E1": "West", "E3": "North"}.get(edge_id, "North")
                elif lane_id.startswith(":") and ":J_CENTER_w" not in lane_id:
                    in_junc_box = True
                    corr_tag = self._internal_lane_corridor.get(lane_id)
                    if corr_tag is None:
                        corr_tag = "NS" if short_dir in ("North", "South") else "EW"
                    footprint_m = float(v_len) + 1.5
                    if corr_tag == "NS":
                        ns_internal_count += 1
                        ns_occ_by_lane[lane_id] = ns_occ_by_lane.get(lane_id, 0.0) + footprint_m
                    else:
                        ew_internal_count += 1
                        ew_occ_by_lane[lane_id] = ew_occ_by_lane.get(lane_id, 0.0) + footprint_m

                veh_obj = VehicleState(
                    id=vid,
                    speed_kmh=round(spd_kmh, 1),
                    waiting_time_s=round(wait_s, 1),
                    vehicle_type=vtype,
                    edge_id=edge_id,
                    lane_id=lane_id,
                    x=round(float(pos_x), 2),
                    y=round(float(pos_y), 2),
                    angle=round(angle, 1),
                    direction=short_dir,
                    status="Queued" if spd_m_s < 0.25 else "Moving",
                    is_braking=is_braking,
                    turn_signal=turn_sig,
                    is_emergency=is_emerg,
                    length_m=v_len,
                    width_m=v_wid,
                    lane_position_m=round(lane_pos, 2) if lane_pos is not None else None,
                    distance_to_stop_m=dist_to_stop,
                    in_junction_box=in_junc_box,
                )

                # Stream incoming, internal junction (:J_CENTER_*), and nearby outgoing vehicles to 3D viewport
                if max(abs(pos_x - self._center_x), abs(pos_y - self._center_y)) <= 160.0:
                    active_vehicles_list.append(veh_obj)

                if not direction or direction not in approach_metrics:
                    # Exclude exit edges and internal junction connectors from approach demand & KPIs
                    continue

                speeds_kmh.append(spd_kmh)
                waiting_times.append(wait_s)
                if is_emerg:
                    emergency_count += 1

                approach_metrics[direction]["edge_id"] = edge_id
                approach_metrics[direction]["count"] += 1
                approach_metrics[direction]["speed_sum"] += spd_kmh
                approach_metrics[direction]["wait_sum"] += wait_s
                if spd_m_s < 0.1:
                    approach_metrics[direction]["halting"] += 1
                approach_metrics[direction]["vehicles"].append(veh_obj)
            except Exception:
                continue

        total_veh_count = sum(d["count"] for d in approach_metrics.values())

        # True aggregations (0.0 when empty — never synthetic 40.0 km/h)
        avg_speed = round(float(sum(speeds_kmh) / total_veh_count), 1) if total_veh_count > 0 else 0.0
        avg_wait = round(float(sum(waiting_times) / total_veh_count), 2) if total_veh_count > 0 else 0.0

        # Halting vehicles across verified incoming non-internal lanes only
        halting_vehicles = 0
        if traci is not None and self._is_running:
            try:
                lane_ids = self._monitored_incoming_lanes or [
                    l for l in traci.lane.getIDList()
                    if not l.startswith(":") and traci.lane.getEdgeID(l) in INCOMING_EDGE_DIRECTION_MAP
                ]
                halting_vehicles = int(sum(traci.lane.getLastStepHaltingNumber(l) for l in lane_ids))
            except Exception:
                halting_vehicles = 0
        estimated_queue_length_m = round(halting_vehicles * 5.0, 1)  # Estimated 5.0 m/halted veh

        # Density: incoming vehicles per actual total incoming approach centerline km
        total_incoming_km = (
            sum(self._incoming_edge_lengths_m.values()) / 1000.0
            if self._incoming_edge_lengths_m
            else 0.7584
        )
        avg_density = round(total_veh_count / total_incoming_km, 1) if (total_veh_count > 0 and total_incoming_km > 0) else 0.0
        throughput = int(round((self._cumulative_throughput / sim_time) * 3600.0)) if sim_time > 0.0 else 0

        # Level of Service (LOS A to F)
        if avg_speed >= 35.0:
            los = "A"
        elif avg_speed >= 28.0:
            los = "B"
        elif avg_speed >= 20.0:
            los = "C"
        elif avg_speed >= 14.0:
            los = "D"
        elif avg_speed >= 8.0:
            los = "E"
        elif total_veh_count > 0:
            los = "F"
        else:
            los = "A"

        # Current Congestion status
        if estimated_queue_length_m < 15:
            current_congestion = "Optimal"
        elif estimated_queue_length_m < 40:
            current_congestion = "Moderate"
        else:
            current_congestion = "Congested"

        # Determine signal phase and timings based on selected signal sequencing mode
        current_signal_phase = "NS GREEN"
        phase_id = 0
        remaining_time = 15
        allocated_green = 35
        adaptive_action = "NOMINAL"
        adaptive_reason = "Nominal timing cycle"

        n_cnt = approach_metrics["North (N-Bound)"]["count"]
        s_cnt = approach_metrics["South (S-Bound)"]["count"]
        e_cnt = approach_metrics["East (E-Bound)"]["count"]
        w_cnt = approach_metrics["West (W-Bound)"]["count"]
        ns_veh_count = n_cnt + s_cnt
        ew_veh_count = e_cnt + w_cnt
        ns_halting = approach_metrics["North (N-Bound)"]["halting"] + approach_metrics["South (S-Bound)"]["halting"]
        ew_halting = approach_metrics["East (E-Bound)"]["halting"] + approach_metrics["West (W-Bound)"]["halting"]

        if self._signal_mode == "one_by_one" and not self._is_running:
            # Offline fallback-only 4-phase mode (excluded during live SUMO experiments)
            now_time = time.time()
            dt = max(0.1, min(2.0, now_time - self._one_by_one_last_tick))
            self._one_by_one_last_tick = now_time
            decrement = int(round(dt))

            curr_approach_name = ["North", "East", "South", "West"][self._one_by_one_index]
            app_full_name = f"{curr_approach_name} ({curr_approach_name[0]}-Bound)"
            app_metric = approach_metrics.get(app_full_name, {"count": 0, "halting": 0})
            active_veh_count = app_metric.get("count", 0)
            active_halt_count = app_metric.get("halting", 0)
            active_appr_count = max(0, active_veh_count - active_halt_count)

            if not self._one_by_one_is_yellow:
                # Active Green Countdown with Dynamic Environmental Adaptation
                # A. Platoon Dynamic Extension Check
                if self._glide_enabled and self._one_by_one_remaining <= 5 and not self._glide_extension_active and active_veh_count >= 2:
                    ext_sec = self._glide_platoon_extension
                    self._one_by_one_remaining += ext_sec
                    self._glide_extension_active = True
                    self._glide_extension_applied = ext_sec
                    self._glide_status = f"GLIDE_EXTENSION_+{ext_sec}s_PLATOON"
                    adaptive_action = f"EXTENDING (+{ext_sec}s)"
                    adaptive_reason = f"Platoon detected on {curr_approach_name} ({active_veh_count} veh); dynamic extension granted"
                    logger.info(f"[GLIDE Dynamic Timing] Platoon detected on {curr_approach_name}! Applied +{ext_sec}s dynamic extension.")

                # B. Early Gap-Out Check (Zero-queue empty approach clearance)
                elif self._adaptive_mode_enabled and self._one_by_one_remaining > 3 and active_veh_count == 0 and (
                    sum(approach_metrics[k]["halting"] for k in approach_metrics if curr_approach_name not in k) > 0 or (total_veh_count - active_veh_count) > 0
                ):
                    self._one_by_one_remaining = 2
                    self._glide_status = f"GAP_OUT_{curr_approach_name.upper()}_CLEARED"
                    adaptive_action = "GAP-OUT"
                    adaptive_reason = f"{curr_approach_name} queue cleared; early handover to waiting approaches"
                    logger.info(f"[GLIDE Dynamic Timing] Gap-out on {curr_approach_name}: 0 vehicles detected, early transition to YELLOW.")

                # C. Dynamic Demand Recalculation (Demand drop / queue discharged)
                elif self._adaptive_mode_enabled and self._one_by_one_remaining > 6:
                    needed_rem = int(round(active_halt_count * 2.0 + active_appr_count * 1.5 + 3))
                    if needed_rem < self._one_by_one_remaining - 2:
                        step_down = min(self._one_by_one_remaining - 1, max(needed_rem, self._one_by_one_remaining - 4))
                        self._one_by_one_remaining = step_down
                        adaptive_action = "ADAPTIVE_RECALCULATION"
                        adaptive_reason = f"Demand reduced on {curr_approach_name} ({active_veh_count} veh); recalculated green to {step_down}s"
                        self._glide_status = "DYNAMIC_RECALCULATION_OPTIMIZED"
                    else:
                        self._one_by_one_remaining = max(0, self._one_by_one_remaining - decrement)
                else:
                    self._one_by_one_remaining = max(0, self._one_by_one_remaining - decrement)

                if self._one_by_one_remaining <= 0:
                    # Green duration ended -> initiate mandatory 3-second YELLOW clearance
                    self._one_by_one_is_yellow = True
                    self._one_by_one_remaining = 5 if self._active_scenario == "weather_hazard" else 3
                    logger.info(f"[One-by-One] {curr_approach_name} GREEN expired -> Entered {self._one_by_one_remaining}s YELLOW clearance")
            else:
                # Active Yellow Clearance Countdown
                adaptive_action = "CLEARANCE (YELLOW)"
                adaptive_reason = f"Yellow clearance interval for {curr_approach_name}"
                self._one_by_one_remaining = max(0, self._one_by_one_remaining - decrement)
                if self._one_by_one_remaining <= 0:
                    # Yellow clearance ended -> advance to next approach in GREEN
                    self._one_by_one_index = (self._one_by_one_index + 1) % 4
                    curr_approach_name = ["North", "East", "South", "West"][self._one_by_one_index]
                    base_dur = self._one_by_one_per_approach_durations.get(curr_approach_name, 30)
                    if self._active_scenario == "rush_hour" and curr_approach_name.lower() in self._scenario_approach.lower():
                        base_dur = min(65, int(base_dur * 1.5))
                    self._one_by_one_remaining = base_dur
                    self._one_by_one_is_yellow = False
                    self._glide_extension_active = False
                    self._glide_extension_applied = 0
                    self._glide_status = "DYNAMIC_GLIDE_OPTIMIZED"
                    adaptive_action = "ADAPTIVE GREEN"
                    adaptive_reason = f"Commenced green allocation ({base_dur}s) for {curr_approach_name}"
                    logger.info(f"[One-by-One] Clearance complete -> Advanced to {curr_approach_name} GREEN ({self._one_by_one_remaining}s)")

            curr_approach_name = ["North", "East", "South", "West"][self._one_by_one_index]
            current_signal_phase = f"{curr_approach_name.upper()} {'YELLOW' if self._one_by_one_is_yellow else 'GREEN'}"
            remaining_time = self._one_by_one_remaining
            allocated_green = 3 if self._one_by_one_is_yellow else self._one_by_one_per_approach_durations.get(curr_approach_name, 30)
            phase_id = self._one_by_one_index

            tls_ids = []
            if traci is not None and self._is_running:
                try:
                    tls_ids = traci.trafficlight.getIDList()
                except Exception:
                    tls_ids = []
            if tls_ids:
                try:
                    sim_time = float(traci.simulation.getTime())
                except Exception:
                    sim_time = 0.0
        else:
            # Paired Corridors (2-Phase) Mode: [North + South] <-> [East + West]
            tls_ids = []
            if traci is not None and self._is_running:
                try:
                    tls_ids = traci.trafficlight.getIDList()
                except Exception:
                    tls_ids = []
            if tls_ids:
                tls_id = tls_ids[0]
                sim_time = float(traci.simulation.getTime())
                phase_id = int(traci.trafficlight.getPhase(tls_id))
                phase_state = str(traci.trafficlight.getRedYellowGreenState(tls_id))
                next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))

                ns_green_idx = self._tls_phase_map["ns_green"]
                ns_yellow_idx = self._tls_phase_map["ns_yellow"]
                ns_all_red_idx = self._tls_phase_map.get("ns_all_red")
                ew_green_idx = self._tls_phase_map["ew_green"]
                ew_yellow_idx = self._tls_phase_map["ew_yellow"]
                ew_all_red_idx = self._tls_phase_map.get("ew_all_red")

                # Phase transition detection, realized phase duration logging, and once-per-phase setup
                if self._last_phase_id is None or phase_id != self._last_phase_id:
                    prev_phase = self._last_phase_id
                    if prev_phase is not None:
                        self._record_completed_phase(prev_phase, sim_time, "SUMO phase transition")

                    self._phase_start_time = sim_time
                    self._last_phase_id = phase_id
                    self._duration_applied_for_phase = None
                    self._glide_extension_active = False
                    self._glide_extension_applied = 0

                    desired_dur: Optional[float] = None
                    if self._emergency_corridor_active and self._pending_emergency_target_phase is not None:
                        if phase_id == self._pending_emergency_target_phase:
                            desired_dur = 90.0
                            self._pending_emergency_target_phase = None
                        elif phase_id in (ns_all_red_idx, ew_all_red_idx):
                            target_g = self._pending_emergency_target_phase
                            desired_all_red = ew_all_red_idx if target_g == ns_green_idx else ns_all_red_idx
                            if desired_all_red is not None and phase_id != desired_all_red:
                                try:
                                    traci.trafficlight.setPhase(tls_id, desired_all_red)
                                    phase_id = desired_all_red
                                    self._last_phase_id = phase_id
                                except Exception:
                                    pass
                            desired_dur = float(self._all_red_duration_s)
                    elif self._manual_override_active and self._manual_override_target_phase is not None:
                        if phase_id == self._manual_override_target_phase:
                            desired_dur = float(self._manual_hold_duration_s)
                            self._manual_override_target_phase = None
                        elif phase_id in (ns_all_red_idx, ew_all_red_idx) and self._manual_override_action != "ALL_RED":
                            target_g = self._manual_override_target_phase
                            desired_all_red = ew_all_red_idx if target_g == ns_green_idx else ns_all_red_idx
                            if desired_all_red is not None and phase_id != desired_all_red:
                                try:
                                    traci.trafficlight.setPhase(tls_id, desired_all_red)
                                    phase_id = desired_all_red
                                    self._last_phase_id = phase_id
                                except Exception:
                                    pass
                            desired_dur = float(self._all_red_duration_s)

                    if desired_dur is None:
                        if phase_id == ew_green_idx:
                            desired_dur = float(
                                (self._pending_ew_green if self._pending_ew_green is not None else self._glide_ew_green)
                                if self._adaptive_mode_enabled else 30
                            )
                            self._duration_applied_for_phase = ew_green_idx
                        elif phase_id == ns_green_idx:
                            desired_dur = float(
                                (self._pending_ns_green if self._pending_ns_green is not None else self._glide_ns_green)
                                if self._adaptive_mode_enabled else 30
                            )
                            self._duration_applied_for_phase = ns_green_idx
                        elif phase_id in (ew_yellow_idx, ns_yellow_idx):
                            desired_dur = float(5 if self._active_scenario == "weather_hazard" else 3)
                        elif phase_id in (ns_all_red_idx, ew_all_red_idx):
                            desired_dur = float(
                                self._manual_all_red_hold_s
                                if (self._manual_override_active and self._manual_override_action == "ALL_RED" and self._manual_all_red_hold_s)
                                else self._all_red_duration_s
                            )

                    if desired_dur is not None:
                        try:
                            traci.trafficlight.setPhaseDuration(tls_id, float(desired_dur))
                            next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))
                        except Exception:
                            next_switch_s = sim_time + desired_dur

                    rem_after_entry = max(0, int(round(next_switch_s - sim_time)))
                    self._phase_end_time = next_switch_s
                    logger.info(
                        f"[SUMO_SIGNAL_PHASE_EVENT] sim_time={sim_time:.1f}s | signal_id=TLS-{tls_id} | "
                        f"prev_phase={prev_phase} -> new_phase={phase_id} ({self._phase_label_for_id(phase_id)}) | "
                        f"next_switch={next_switch_s:.1f}s | remaining_time={rem_after_entry}s | "
                        f"decision_id={self._current_decision_id} | source='sumo_simulation'"
                    )

                # Authoritative remaining time comes directly from SUMO getNextSwitch()
                authoritative_rem = max(0, int(round(next_switch_s - sim_time)))
                elapsed_green = max(0.0, sim_time - self._phase_start_time)

                is_all_red = (phase_id in (ns_all_red_idx, ew_all_red_idx)) or (
                    bool(phase_state) and all(ch in ("r", "R") for ch in phase_state)
                )

                if is_all_red:
                    remaining_time = authoritative_rem
                    self._phase_end_time = next_switch_s
                    adaptive_action = "ALL_RED_CLEARANCE"
                    adaptive_reason = f"Synchronized SUMO ALL-RED clearance interval ({remaining_time}s remaining)"
                elif phase_id in (ew_yellow_idx, ns_yellow_idx):
                    # YELLOW CLEARANCE INTERVAL: Authoritative SUMO getNextSwitch() countdown; never overridden.
                    remaining_time = authoritative_rem
                    self._phase_end_time = next_switch_s
                    adaptive_action = "CLEARANCE (YELLOW)"
                    corridor_lbl = "East-West" if phase_id == ew_yellow_idx else "North-South"
                    adaptive_reason = f"Mandatory yellow clearance interval for {corridor_lbl} ({remaining_time}s remaining)"
                elif phase_id in (ns_green_idx, ew_green_idx):
                    # ACTIVE GREEN PHASE: Adaptive GLIDE adjustments applied cleanly via setPhaseDuration() ONLY on changes
                    if phase_id == ns_green_idx:
                        active_corridor = "North-South"
                        active_veh = ns_veh_count
                        active_halt = ns_halting
                        opp_veh = ew_veh_count
                        opp_halt = ew_halting
                        opp_corridor = "East-West"
                    else:
                        active_corridor = "East-West"
                        active_veh = ew_veh_count
                        active_halt = ew_halting
                        opp_veh = ns_veh_count
                        opp_halt = ns_halting
                        opp_corridor = "North-South"

                    active_approaching = max(0, active_veh - active_halt)
                    current_rem = authoritative_rem
                    updated_rem: Optional[int] = None

                    if self._emergency_corridor_active and self._pending_emergency_target_phase is None:
                        adaptive_action = "HOLD_EMERGENCY"
                        adaptive_reason = f"Emergency Priority Corridor active on {self._emergency_corridor_direction}"
                        self._glide_status = "EMERGENCY_CORRIDOR_PREEMPTION"
                    elif self._manual_override_active:
                        adaptive_action = f"MANUAL_{self._manual_override_action}"
                        adaptive_reason = f"Manual police override active ({self._manual_override_action})"
                    elif self._safety_mode == "enforced" and self._safety_hold_active:
                        adaptive_action = "SAFETY_HOLD"
                        adaptive_reason = self._safety_hold_reason or "Stage B Safety Agent hold preserving clearance"
                        self._glide_status = "SAFETY_AGENT_HOLD_ACTIVE"
                        if current_rem <= 2 and elapsed_green < float(self._glide_max_green):
                            hold_ext = min(3, max(1, int(float(self._glide_max_green) - elapsed_green)))
                            updated_rem = max(current_rem, hold_ext)
                            logger.info(f"[Stage B Safety Hold] Preserving {active_corridor} green (+{hold_ext}s within max_green) due to safety hold")
                    elif self._adaptive_mode_enabled:
                        needed_remaining = int(round(active_halt * 2.0 + active_approaching * 1.5 + 4))
                        min_rem = max(0, int(self._glide_min_green - elapsed_green))
                        needed_remaining = max(needed_remaining, min_rem)
                        max_rem = max(0, int(self._glide_max_green - elapsed_green))
                        needed_remaining = min(needed_remaining, max_rem)

                        if (active_approaching >= 2 or active_veh >= 3) and current_rem <= 8 and not self._glide_extension_active:
                            if (elapsed_green + self._glide_platoon_extension) <= self._glide_max_green and opp_halt < 8:
                                ext_sec = self._glide_platoon_extension
                                updated_rem = current_rem + ext_sec
                                self._glide_extension_active = True
                                self._glide_extension_applied = ext_sec
                                self._glide_status = f"GLIDE_EXTENSION_+{ext_sec}s_PLATOON"
                                adaptive_action = f"EXTENDING (+{ext_sec}s)"
                                adaptive_reason = f"Platoon detected on {active_corridor} ({active_veh} veh, {active_approaching} approaching); +{ext_sec}s extension granted"
                                logger.info(f"[GLIDE TraCI] Platoon extended {active_corridor} green: {current_rem}s -> {updated_rem}s")
                        elif active_veh == 0 and elapsed_green >= self._glide_min_green and (opp_veh > 0 or opp_halt > 0) and current_rem > 2:
                            updated_rem = 2
                            self._glide_status = "GAP-OUT_EARLY_CLEARANCE"
                            adaptive_action = "GAP-OUT"
                            adaptive_reason = f"{active_corridor} queue cleared (0 veh); early handover to {opp_corridor} ({opp_veh} waiting)"
                            logger.info(f"[GLIDE TraCI] Gap-out on {active_corridor}: cleared -> remaining set to 2s")
                        elif opp_halt >= 5 and elapsed_green >= self._glide_min_green and current_rem > 6:
                            target_cap = max(3, min(current_rem - 4, int(max(4, 16 - opp_halt * 2))))
                            if target_cap < current_rem:
                                updated_rem = target_cap
                                adaptive_action = "QUEUE_PRESSURE_TRUNCATE"
                                adaptive_reason = f"Opposing queue pressure ({opp_halt} halting vehicles on {opp_corridor}); shortening active green to {target_cap}s"
                                self._glide_status = "OPPOSING_QUEUE_PRESSURE_CAPPED"
                                logger.info(f"[GLIDE TraCI] Opposing queue pressure on {opp_corridor}: truncated {active_corridor} green {current_rem}s -> {updated_rem}s")
                        elif needed_remaining < current_rem - 2 and elapsed_green >= self._glide_min_green:
                            step_down = min(current_rem - 1, max(needed_remaining, current_rem - 5))
                            updated_rem = step_down
                            adaptive_action = "ADAPTIVE_RECALCULATION"
                            adaptive_reason = f"Traffic demand reduced ({active_veh} veh, {active_halt} queued); recalculated remaining green to {step_down}s"
                            self._glide_status = "DYNAMIC_RECALCULATION_OPTIMIZED"
                            logger.info(f"[GLIDE TraCI] Dynamic recalculation for {active_corridor}: {current_rem}s -> {updated_rem}s")
                        else:
                            adaptive_action = "DYNAMIC_COUNTDOWN"
                            adaptive_reason = f"Active corridor {active_corridor}: {active_veh} veh in transit ({needed_remaining}s demand needed)"
                    else:
                        adaptive_action = "FIXED_COUNTDOWN"
                        adaptive_reason = "Fixed cycle schedule active"

                    if updated_rem is not None:
                        try:
                            traci.trafficlight.setPhaseDuration(tls_id, float(updated_rem))
                            next_switch_s = float(traci.trafficlight.getNextSwitch(tls_id))
                        except Exception:
                            next_switch_s = sim_time + updated_rem

                    remaining_time = max(0, int(round(next_switch_s - sim_time)))
                    self._phase_end_time = next_switch_s
                else:
                    remaining_time = authoritative_rem
                    self._phase_end_time = next_switch_s

                if is_all_red:
                    current_signal_phase = "ALL RED"
                elif phase_id == ew_yellow_idx:
                    current_signal_phase = "WE YELLOW"
                    if adaptive_action in ("NOMINAL", "DYNAMIC_COUNTDOWN"):
                        adaptive_action = "CLEARANCE (YELLOW)"
                elif phase_id == ns_yellow_idx:
                    current_signal_phase = "NS YELLOW"
                    if adaptive_action in ("NOMINAL", "DYNAMIC_COUNTDOWN"):
                        adaptive_action = "CLEARANCE (YELLOW)"
                elif phase_id == ew_green_idx:
                    current_signal_phase = "WE GREEN"
                elif phase_id == ns_green_idx:
                    current_signal_phase = "NS GREEN"
                else:
                    current_signal_phase = "ALL RED"
            else:
                # Fallback internal cycle when TraCI is offline
                now_time = time.time()
                dt = max(0.1, min(2.0, now_time - self._fallback_last_tick))
                self._fallback_last_tick = now_time
                decrement = int(round(dt))

                if self._fallback_all_red_remaining > 0:
                    self._fallback_all_red_remaining = max(0, self._fallback_all_red_remaining - decrement)
                    if self._fallback_all_red_remaining == 0 and self._fallback_all_red_next_phase is not None:
                        self._fallback_phase_index = self._fallback_all_red_next_phase
                        self._fallback_all_red_next_phase = None
                        self._fallback_remaining = 90 if self._emergency_corridor_active else (self._glide_ns_green if self._fallback_phase_index == 0 else self._glide_ew_green)
                        if self._emergency_corridor_active:
                            self._pending_emergency_target_phase = None
                        phase_id = self._fallback_phase_index
                        remaining_time = self._fallback_remaining
                        current_signal_phase = "NS GREEN" if phase_id == 0 else "WE GREEN"
                    else:
                        phase_id = 5
                        remaining_time = self._fallback_all_red_remaining
                        current_signal_phase = "ALL RED"
                        adaptive_action = "ALL_RED_CLEARANCE"
                elif self._fallback_phase_index in (0, 2) and self._safety_mode == "enforced" and self._safety_hold_active:
                    self._fallback_remaining = max(2, self._fallback_remaining)
                    self._glide_status = "SAFETY_AGENT_HOLD_ACTIVE"
                    adaptive_action = "SAFETY_HOLD"
                    adaptive_reason = self._safety_hold_reason or "Stage B Safety Agent hold preserving clearance"
                elif self._fallback_phase_index in (0, 2) and self._adaptive_mode_enabled:
                    # Environmental Actuated Check for Fallback simulation
                    active_veh = ns_veh_count if self._fallback_phase_index == 0 else ew_veh_count
                    active_halt = ns_halting if self._fallback_phase_index == 0 else ew_halting
                    active_approaching = max(0, active_veh - active_halt)
                    opp_veh = ew_veh_count if self._fallback_phase_index == 0 else ns_veh_count
                    opp_halt = ew_halting if self._fallback_phase_index == 0 else ns_halting
                    corridor_name = "North-South" if self._fallback_phase_index == 0 else "East-West"
                    opp_corridor = "East-West" if self._fallback_phase_index == 0 else "North-South"

                    # Demand Needed Green in fallback
                    needed_remaining = int(round(active_halt * 2.0 + active_approaching * 1.5 + 4))

                    # Platoon Extension in fallback
                    if (active_approaching >= 2 or active_veh >= 3) and self._fallback_remaining <= 8 and not self._glide_extension_active:
                        ext_sec = self._glide_platoon_extension
                        self._fallback_remaining += ext_sec
                        self._glide_extension_active = True
                        self._glide_extension_applied = ext_sec
                        self._glide_status = f"GLIDE_EXTENSION_+{ext_sec}s_PLATOON"
                        adaptive_action = f"EXTENDING (+{ext_sec}s)"
                        adaptive_reason = f"Platoon detected on {corridor_name} ({active_veh} veh); +{ext_sec}s extension granted"
                    # Early Gap-Out in fallback
                    elif self._fallback_remaining > 3 and active_veh == 0 and (opp_veh > 0 or opp_halt > 0):
                        self._fallback_remaining = 2
                        self._glide_status = "GAP-OUT_EARLY_CLEARANCE"
                        adaptive_action = "GAP-OUT"
                        adaptive_reason = f"{corridor_name} cleared; early gap-out transition"
                    # Opposing Queue Pressure Truncation in fallback
                    elif opp_halt >= 5 and self._fallback_remaining > 6:
                        target_cap = max(3, min(self._fallback_remaining - 4, int(max(4, 16 - opp_halt * 2))))
                        if target_cap < self._fallback_remaining:
                            self._fallback_remaining = target_cap
                            adaptive_action = "QUEUE_PRESSURE_TRUNCATE"
                            adaptive_reason = f"Opposing queue pressure ({opp_halt} veh on {opp_corridor}); shortening active green"
                            self._glide_status = "OPPOSING_QUEUE_PRESSURE_CAPPED"
                    # Dynamic Demand Recalculation in fallback
                    elif needed_remaining < self._fallback_remaining - 2:
                        step_down = min(self._fallback_remaining - 1, max(needed_remaining, self._fallback_remaining - 5))
                        self._fallback_remaining = step_down
                        adaptive_action = "ADAPTIVE_RECALCULATION"
                        adaptive_reason = f"Traffic demand reduced ({active_veh} veh); recalculated remaining green to {step_down}s"
                        self._glide_status = "DYNAMIC_RECALCULATION_OPTIMIZED"
                    else:
                        self._fallback_remaining = max(0, self._fallback_remaining - decrement)
                else:
                    self._fallback_remaining = max(0, self._fallback_remaining - decrement)

                # Fallback cycle: 0: NS GREEN (35s) -> 1: NS YELLOW (3s) -> 2: WE GREEN (30s) -> 3: WE YELLOW (3s)
                if self._fallback_all_red_remaining == 0 and current_signal_phase != "ALL RED":
                    if self._fallback_remaining <= 0:
                        if self._emergency_corridor_active and self._fallback_phase_index in (1, 3):
                            self._fallback_all_red_remaining = int(self._all_red_duration_s)
                            self._fallback_all_red_next_phase = (
                                0 if ("North" in self._emergency_corridor_direction or "South" in self._emergency_corridor_direction or "NS" in self._emergency_corridor_direction) else 2
                            )
                            phase_id = 5
                            remaining_time = self._fallback_all_red_remaining
                            current_signal_phase = "ALL RED"
                            adaptive_action = "ALL_RED_CLEARANCE"
                        else:
                            self._fallback_phase_index = (self._fallback_phase_index + 1) % 4
                            self._glide_extension_active = False
                            self._glide_extension_applied = 0
                            if self._fallback_phase_index == 0:
                                base_ns = getattr(self, "_glide_ns_green", 35)
                                if self._active_scenario == "rush_hour" and ("North" in self._scenario_approach or "South" in self._scenario_approach):
                                    base_ns = 55
                                self._fallback_remaining = base_ns
                            elif self._fallback_phase_index == 1:
                                self._fallback_remaining = 5 if self._active_scenario == "weather_hazard" else 3
                            elif self._fallback_phase_index == 2:
                                base_ew = getattr(self, "_glide_ew_green", 30)
                                if self._active_scenario == "rush_hour" and ("East" in self._scenario_approach or "West" in self._scenario_approach):
                                    base_ew = 50
                                self._fallback_remaining = base_ew
                            elif self._fallback_phase_index == 3:
                                self._fallback_remaining = 5 if self._active_scenario == "weather_hazard" else 3

                    if current_signal_phase != "ALL RED":
                        phase_id = self._fallback_phase_index
                        remaining_time = self._fallback_remaining
                        if self._fallback_phase_index == 0:
                            current_signal_phase = "NS GREEN"
                        elif self._fallback_phase_index == 1:
                            current_signal_phase = "NS YELLOW"
                            adaptive_action = "CLEARANCE (YELLOW)"
                        elif self._fallback_phase_index == 2:
                            current_signal_phase = "WE GREEN"
                        elif self._fallback_phase_index == 3:
                            current_signal_phase = "WE YELLOW"
                            adaptive_action = "CLEARANCE (YELLOW)"

            allocated_green = 45 if "NS GREEN" in current_signal_phase else 30

        # Actual executed signal duration: last completed green duration when available, else elapsed active phase
        realized_green = (
            int(round(self._last_completed_green_duration_s))
            if self._last_completed_green_duration_s is not None
            else (int(round(max(0.0, sim_time - self._phase_start_time))) if sim_time > self._phase_start_time else (self._glide_ns_green if "NS GREEN" in current_signal_phase else self._glide_ew_green))
        )

        # Documented Junction Conflict-Box & Internal Corridor Occupancy Calculation:
        #   - Only verified non-pedestrian SUMO internal lanes from getControlledLinks (conn[2])
        #   - Peak lane ratio: max occupied (vehicle_length + 1.5m headway) / internal_lane_length
        #   - Aggregate box ratio: sum(occupied lengths) / conflict_box_capacity_m (~2 * mean internal lane length)
        if traci is not None and self._is_running:
            ns_internal_occ = round(
                min(
                    1.0,
                    max(
                        (occ_m / max(1.0, self._internal_lane_lengths_m.get(lid, 22.0)) for lid, occ_m in ns_occ_by_lane.items()),
                        default=0.0,
                    ),
                ),
                3,
            )
            ew_internal_occ = round(
                min(
                    1.0,
                    max(
                        (occ_m / max(1.0, self._internal_lane_lengths_m.get(lid, 22.0)) for lid, occ_m in ew_occ_by_lane.items()),
                        default=0.0,
                    ),
                ),
                3,
            )
            mean_int_len = (
                sum(self._internal_lane_lengths_m.values()) / len(self._internal_lane_lengths_m)
                if self._internal_lane_lengths_m
                else (2.0 * self._junction_half_extent_m)
            )
            conflict_box_capacity_m = max(20.0, 2.0 * mean_int_len)
            total_internal_occupied_m = sum(ns_occ_by_lane.values()) + sum(ew_occ_by_lane.values())
            junc_occ_val: Optional[float] = round(min(1.0, total_internal_occupied_m / conflict_box_capacity_m), 3)
            junc_veh_count = ns_internal_count + ew_internal_count
        else:
            ns_internal_occ = 0.0
            ew_internal_occ = 0.0
            junc_occ_val = None
            junc_veh_count = 0

        overview_data = OverviewState(
            timestamp=now_str,
            source=self._source,
            confidence=self._confidence,
            run_id=self._run_id,
            step_id=self._step_counter,
            sim_time_s=round(sim_time, 2),
            scenario_id=self._scenario_id,
            seed=self._seed,
            total_vehicle_count=total_veh_count,
            avg_speed_kmh=avg_speed,
            avg_waiting_time_s=avg_wait,
            halting_vehicle_count=halting_vehicles,
            total_queue_length_m=estimated_queue_length_m,
            estimated_queue_length_m=estimated_queue_length_m,
            avg_density_veh_km=avg_density,
            throughput_vph=throughput,
            step_arrived_vehicles=step_arrived,
            cumulative_throughput=self._cumulative_throughput,
            level_of_service=los,
            active_signals=4,
            ai_control_mode=("EMERGENCY_GREEN_CORRIDOR" if self._emergency_corridor_active else ("Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle")),
            emergency_vehicle_count=emergency_count,
            current_congestion=current_congestion,
            current_signal_phase=current_signal_phase,
            signal_mode=self._signal_mode,
            active_scenario=self._active_scenario,
            scenario_impact=self._scenario_impact,
            adaptive_status=self._glide_status,
            adaptive_event=f"{adaptive_action}: {adaptive_reason}",
            junction_occupancy=junc_occ_val,
            junction_vehicle_count=junc_veh_count,
            ns_internal_count=ns_internal_count,
            ew_internal_count=ew_internal_count,
            ns_internal_occupancy=ns_internal_occ,
            ew_internal_occupancy=ew_internal_occ,
            safety_mode=self._safety_mode,
            safety_status=self._latest_safety_status,
        )

        # Build ApproachState list from incoming approaches only
        approaches_data = []
        n_cnt = approach_metrics["North (N-Bound)"]["count"]
        s_cnt = approach_metrics["South (S-Bound)"]["count"]
        e_cnt = approach_metrics["East (E-Bound)"]["count"]
        w_cnt = approach_metrics["West (W-Bound)"]["count"]

        for app_name, data in approach_metrics.items():
            cnt = data["count"]
            edge_id = data.get("edge_id", "")
            edge_len_m = self._incoming_edge_lengths_m.get(edge_id, 189.6)
            edge_len_km = edge_len_m / 1000.0
            app_avg_spd = round(data["speed_sum"] / cnt, 1) if cnt > 0 else 0.0
            app_avg_wait = round(data["wait_sum"] / cnt, 2) if cnt > 0 else 0.0
            app_halting = int(data["halting"])
            app_est_queue = round(app_halting * 5.0, 1)
            app_density = round(cnt / edge_len_km, 1) if (cnt > 0 and edge_len_km > 0) else 0.0
            status = "Optimal" if app_est_queue < 10 else ("Moderate" if app_est_queue < 25 else "Congested")

            approaches_data.append(ApproachState(
                approach=app_name,
                vehicle_count=cnt,
                avg_speed=app_avg_spd,
                avg_wait_s=app_avg_wait,
                halting_count=app_halting,
                queue_len=app_est_queue,
                estimated_queue_len_m=app_est_queue,
                lane_length_m=round(edge_len_m, 1),
                density=app_density,
                status=status,
                vehicles=data["vehicles"],
            ))

        # Update time series history buffer
        time_series_entry = {
            "time": time_hhmmss,
            "volume": total_veh_count,
            "speed": avg_speed,
            "queue": estimated_queue_length_m,
            "density": avg_density,
            "waiting": avg_wait,
            "green_duration": realized_green
        }
        self._time_series_buffer.append(time_series_entry)
        if len(self._time_series_buffer) > 100:
            self._time_series_buffer.pop(0)

        # Update dataset rows (20 newest rows)
        decision_id = self._current_decision_id or f"DEC-{now_dt.strftime('%Y%m%d')}-{self._step_counter:04d}"
        dataset_row = [
            time_hhmmss,
            n_cnt,
            s_cnt,
            e_cnt,
            w_cnt,
            estimated_queue_length_m,
            avg_density,
            avg_speed,
            avg_wait,
            decision_id,
            realized_green
        ]
        self._dataset_rows.insert(0, dataset_row)
        if len(self._dataset_rows) > 20:
            self._dataset_rows.pop()

        # Signal state representation strictly matches active SUMO/controller phase (never overwrites YELLOW/ALL-RED with GREEN)
        if self._signal_mode == "one_by_one" and not self._is_running:
            curr_dir = ["North", "East", "South", "West"][self._one_by_one_index]
            n_state = ("YELLOW" if self._one_by_one_is_yellow else "GREEN") if curr_dir == "North" else "RED"
            s_state = ("YELLOW" if self._one_by_one_is_yellow else "GREEN") if curr_dir == "South" else "RED"
            e_state = ("YELLOW" if self._one_by_one_is_yellow else "GREEN") if curr_dir == "East" else "RED"
            w_state = ("YELLOW" if self._one_by_one_is_yellow else "GREEN") if curr_dir == "West" else "RED"
        elif current_signal_phase == "ALL RED":
            n_state = s_state = e_state = w_state = "RED"
        else:
            ns_state = "GREEN" if "NS GREEN" in current_signal_phase else ("YELLOW" if "NS YELLOW" in current_signal_phase else "RED")
            we_state = "GREEN" if "WE GREEN" in current_signal_phase else ("YELLOW" if "WE YELLOW" in current_signal_phase else "RED")
            n_state = ns_state
            s_state = ns_state
            e_state = we_state
            w_state = we_state

        signals_data = [
            SignalHeadState(
                signal_id="SIG-N1",
                direction="North",
                state=n_state,
                phase_id=phase_id,
                phase_start_time=self._phase_start_time,
                phase_end_time=self._phase_end_time,
                remaining_time=remaining_time,
                simulation_time=sim_time,
                decision_id=self._current_decision_id,
                timestamp=now_str,
                timer_remaining=remaining_time,
                mode="Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle",
                adaptive_action=adaptive_action,
                adaptive_reason=adaptive_reason
            ),
            SignalHeadState(
                signal_id="SIG-S1",
                direction="South",
                state=s_state,
                phase_id=phase_id,
                phase_start_time=self._phase_start_time,
                phase_end_time=self._phase_end_time,
                remaining_time=remaining_time,
                simulation_time=sim_time,
                decision_id=self._current_decision_id,
                timestamp=now_str,
                timer_remaining=remaining_time,
                mode="Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle",
                adaptive_action=adaptive_action,
                adaptive_reason=adaptive_reason
            ),
            SignalHeadState(
                signal_id="SIG-E1",
                direction="East",
                state=e_state,
                phase_id=phase_id,
                phase_start_time=self._phase_start_time,
                phase_end_time=self._phase_end_time,
                remaining_time=remaining_time,
                simulation_time=sim_time,
                decision_id=self._current_decision_id,
                timestamp=now_str,
                timer_remaining=remaining_time,
                mode="Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle",
                adaptive_action=adaptive_action,
                adaptive_reason=adaptive_reason
            ),
            SignalHeadState(
                signal_id="SIG-W1",
                direction="West",
                state=w_state,
                phase_id=phase_id,
                phase_start_time=self._phase_start_time,
                phase_end_time=self._phase_end_time,
                remaining_time=remaining_time,
                simulation_time=sim_time,
                decision_id=self._current_decision_id,
                timestamp=now_str,
                timer_remaining=remaining_time,
                mode="Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle",
                adaptive_action=adaptive_action,
                adaptive_reason=adaptive_reason
            ),
        ]

        # Extract volume & speed series for Recharts
        volume_series = [{"time": p["time"], "volume": p["volume"]} for p in self._time_series_buffer[-20:]]
        speed_series = [{"time": p["time"], "speed": p["speed"]} for p in self._time_series_buffer[-20:]]

        trends_data = TrendData(
            timestamp=now_str,
            source=self._source,
            confidence=self._confidence,
            window="15m",
            volume_over_time=volume_series,
            speed_over_time=speed_series
        )

        hardware_data = self._build_hardware_nodes(n_state, s_state, e_state, w_state, allocated_green)

        return TrafficState(
            source_name=self._source_name,
            source=self._source,
            confidence=self._confidence,
            timestamp=now_str,
            overview=overview_data,
            approaches=approaches_data,
            signals=signals_data,
            trends=trends_data,
            hardware_status=hardware_data,
            active_vehicles=active_vehicles_list,
            network_meta=self._get_network_meta(),
        )

    def get_time_series_buffer(self, window: str = "15m") -> List[Dict[str, Any]]:
        limit_map = {"15m": 20, "1h": 50, "24h": 100}
        limit = limit_map.get(window, 20)
        with self._lock:
            return list(self._time_series_buffer[-limit:])

    def get_dataset_rows(self, limit: int = 20) -> List[List[Any]]:
        with self._lock:
            return list(self._dataset_rows[:limit])

    def set_safety_mode(self, mode: str) -> str:
        """Sets Safety Agent rollout mode ('shadow' audit-only or 'enforced' hard gate)."""
        normalized = str(mode or "").strip().lower()
        if normalized not in ("shadow", "enforced"):
            raise ValueError(f"Unsupported safety mode: {mode}")
        with self._lock:
            self._safety_mode = normalized
            if normalized == "shadow":
                self._safety_hold_active = False
                self._safety_hold_reason = ""
                self._safety_consecutive_holds = 0
            return self._safety_mode

    def get_safety_mode(self) -> str:
        with self._lock:
            return self._safety_mode

    def get_shadow_audit_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._shadow_audit_history[-limit:])

    def get_topology_diagnostics(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "incoming_lane_lengths_m": dict(self._incoming_lane_lengths_m),
                "internal_lane_corridor": dict(self._internal_lane_corridor),
                "internal_lane_lengths_m": dict(self._internal_lane_lengths_m),
                "sidewalk_lanes": sorted(self._sidewalk_lanes),
                "tls_phase_map": dict(self._tls_phase_map),
            }

    def record_safety_evaluation(self, safety_res: Dict[str, Any], decision_id: str = ""):
        """Records Agent 5 audit telemetry cleanly in Stage A Shadow Mode (non-blocking)."""
        with self._lock:
            status_val = str(safety_res.get("status", "NOT_VERIFIABLE"))
            self._latest_safety_status = status_val
            audit_entry = {
                "timestamp": datetime.now().isoformat(),
                "decision_id": decision_id,
                "mode": self._safety_mode,
                "status": status_val,
                "is_safe": bool(safety_res.get("is_safe", False)),
                "would_block": bool(safety_res.get("would_block", False)),
                "is_phase_switch": bool(safety_res.get("is_phase_switch", False)),
                "current_corridor": safety_res.get("current_corridor"),
                "target_corridor": safety_res.get("target_corridor"),
                "rationale": safety_res.get("safety_rationale", ""),
            }
            self._shadow_audit_history.append(audit_entry)
            if len(self._shadow_audit_history) > 100:
                self._shadow_audit_history = self._shadow_audit_history[-100:]
            if self._safety_mode == "shadow":
                self._safety_hold_active = False
                self._safety_hold_reason = ""

    def apply_safety_gate(self, safety_res: Dict[str, Any], decision_id: str = ""):
        """
        Stage B Hard Gate enforcement hook called by DataFlowPipeline after Stage 5.
        Honors Safety verdicts cleanly, enforces EMERGENCY ALL_RED on critical conflicts,
        bounds consecutive holds so controller never freezes, and preserves Yellow/All-Red rules.
        """
        self.record_safety_evaluation(safety_res, decision_id)
        with self._lock:
            if self._safety_mode != "enforced":
                return

            status_val = str(safety_res.get("status", "NOT_VERIFIABLE"))
            is_safe = bool(safety_res.get("is_safe", False))
            is_switch = bool(safety_res.get("is_phase_switch", False))
            reason = str(safety_res.get("safety_rationale", ""))

            if is_safe:
                self._safety_hold_active = False
                self._safety_hold_reason = ""
                self._safety_consecutive_holds = 0
                return

            if status_val == "EMERGENCY_CLEARANCE_REQUIRED":
                self._safety_hold_active = True
                self._safety_hold_reason = reason
                need_all_red = True
            elif status_val == "HOLD_CURRENT_PHASE" and is_switch:
                self._safety_consecutive_holds += 1
                if self._safety_consecutive_holds <= 3:
                    self._safety_hold_active = True
                    self._safety_hold_reason = reason
                else:
                    # Bounded recovery threshold reached; allow safe Yellow -> All-Red clearance
                    self._safety_hold_active = False
                    self._safety_hold_reason = ""
                need_all_red = False
            else:
                # NOT_VERIFIABLE or non-switch upstream hold: never bypass hold counter; pipeline skips actuation dispatch
                self._safety_hold_active = False
                self._safety_hold_reason = reason
                need_all_red = False

        if need_all_red:
            try:
                self.manual_signal_override("ALL_RED", duration=3)
            except Exception as exc:
                logger.warning(f"[Stage B Safety] Failed applying emergency ALL_RED override: {exc}")

    def _create_default_state(self) -> TrafficState:
        now_str = datetime.now().isoformat()
        return TrafficState(
            source_name=self._source_name,
            source=self._source,
            confidence=self._confidence,
            timestamp=now_str,
            overview=OverviewState(
                timestamp=now_str,
                source=self._source,
                confidence=self._confidence,
                total_vehicle_count=0,
                avg_speed_kmh=0.0,
                total_queue_length_m=0.0,
                avg_density_veh_km=0.0,
                throughput_vph=0,
                level_of_service="A",
                active_signals=4,
                ai_control_mode="Autonomous Adaptive" if getattr(self, "_adaptive_mode_enabled", True) else "Fixed Cycle",
                emergency_vehicle_count=0,
                current_congestion="Optimal",
                current_signal_phase="NS GREEN",
                signal_mode=getattr(self, "_signal_mode", "paired_corridor"),
                active_scenario=self._active_scenario,
                scenario_impact=self._scenario_impact,
                adaptive_status=getattr(self, "_glide_status", "DYNAMIC_GLIDE_OPTIMIZED"),
                adaptive_event="Nominal timing cycle",
                junction_occupancy=None,
                junction_vehicle_count=0,
                ns_internal_count=0,
                ew_internal_count=0,
                ns_internal_occupancy=0.0,
                ew_internal_occupancy=0.0,
                safety_mode=getattr(self, "_safety_mode", "shadow"),
                safety_status=getattr(self, "_latest_safety_status", "NOT_VERIFIABLE"),
            ),
            approaches=[
                ApproachState(approach="North (N-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal"),
                ApproachState(approach="South (S-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal"),
                ApproachState(approach="East (E-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal"),
                ApproachState(approach="West (W-Bound)", vehicle_count=0, avg_speed=0.0, queue_len=0.0, density=0.0, status="Optimal"),
            ],
            signals=[
                SignalHeadState(signal_id="SIG-N1", direction="North", state="GREEN", timer_remaining=15, mode="Autonomous Adaptive" if getattr(self, "_adaptive_mode_enabled", True) else "Fixed Cycle", adaptive_action="NOMINAL", adaptive_reason="Nominal baseline timing"),
                SignalHeadState(signal_id="SIG-S1", direction="South", state="GREEN", timer_remaining=15, mode="Autonomous Adaptive" if getattr(self, "_adaptive_mode_enabled", True) else "Fixed Cycle", adaptive_action="NOMINAL", adaptive_reason="Nominal baseline timing"),
                SignalHeadState(signal_id="SIG-E1", direction="East", state="RED", timer_remaining=15, mode="Autonomous Adaptive" if getattr(self, "_adaptive_mode_enabled", True) else "Fixed Cycle", adaptive_action="NOMINAL", adaptive_reason="Nominal baseline timing"),
                SignalHeadState(signal_id="SIG-W1", direction="West", state="RED", timer_remaining=15, mode="Autonomous Adaptive" if getattr(self, "_adaptive_mode_enabled", True) else "Fixed Cycle", adaptive_action="NOMINAL", adaptive_reason="Nominal baseline timing"),
            ],
            trends=TrendData(timestamp=now_str, source=self._source, confidence=self._confidence, window="15m", volume_over_time=[], speed_over_time=[]),
            hardware_status=self._build_hardware_nodes("GREEN", "GREEN", "RED", "RED", 15),
            active_vehicles=[],
            network_meta=self._get_network_meta(),
        )

    async def get_current_state(self) -> TrafficState:
        with self._lock:
            if self._is_running and self._latest_state is not None:
                if self._latest_state.overview:
                    self._latest_state.overview.ai_control_mode = "EMERGENCY_GREEN_CORRIDOR" if self._emergency_corridor_active else ("Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle")
                if self._latest_state.signals:
                    for sig in self._latest_state.signals:
                        sig.mode = "Autonomous Adaptive" if self._adaptive_mode_enabled else "Fixed Cycle"
                return self._latest_state
            return self._extract_telemetry_state()
