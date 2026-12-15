from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class OverviewState(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source: str = Field("sumo_simulation", description="Data source identifier")
    confidence: str = Field("exact", description="Confidence tag: 'exact' or 'estimated'")
    run_id: str = Field("", description="Unique simulation run identifier")
    step_id: int = Field(0, description="Monotonic simulation step counter")
    sim_time_s: float = Field(0.0, description="SUMO simulation clock in seconds")
    scenario_id: str = Field("baseline_balanced", description="Evaluation scenario identifier")
    seed: int = Field(42, description="SUMO random seed")
    total_vehicle_count: int = Field(..., description="Total active incoming vehicles detected")
    avg_speed_kmh: float = Field(..., description="Average traffic speed in km/h (0.0 when no vehicles)")
    avg_waiting_time_s: float = Field(0.0, description="Mean waiting time across active incoming vehicles in seconds")
    halting_vehicle_count: int = Field(0, description="Count of halting vehicles (speed < 0.1 m/s) on incoming lanes")
    total_queue_length_m: float = Field(..., description="Estimated total queue length in meters across incoming approaches (halting * 5.0m)")
    estimated_queue_length_m: float = Field(0.0, description="Explicitly labeled estimated queue length in meters (halting * 5.0m)")
    avg_density_veh_km: float = Field(..., description="Incoming vehicles per monitored approach corridor km")
    throughput_vph: int = Field(..., description="Vehicle throughput rate in vehicles/hour derived from SUMO arrivals")
    step_arrived_vehicles: int = Field(0, description="Vehicles completing trips in current simulation step")
    cumulative_throughput: int = Field(0, description="Cumulative completed vehicle trips in current run")
    level_of_service: str = Field(..., description="Junction Level of Service (A to F)")
    active_signals: int = Field(..., description="Number of active physical signal controllers")
    ai_control_mode: str = Field(..., description="Current AI operating mode")
    emergency_vehicle_count: int = Field(0, description="Total active emergency vehicles")
    current_congestion: str = Field("Low", description="Overall junction congestion status")
    current_signal_phase: str = Field("NS GREEN", description="Active traffic signal phase")
    signal_mode: str = Field("paired_corridor", description="Active signal sequencing mode: 'paired_corridor' (2-phase) or 'one_by_one' (4-phase)")
    active_scenario: str = Field("normal", description="Active traffic scenario preset: normal, rush_hour, emergency_corridor, accident_blockage, weather_hazard")
    scenario_impact: str = Field("Nominal baseline conditions across junction", description="Live AI explanation of scenario impact")
    adaptive_status: str = Field("DYNAMIC_GLIDE_OPTIMIZED", description="Adaptive timing status")
    adaptive_event: str = Field("", description="Latest environmental adaptive decision")
    junction_occupancy: Optional[float] = Field(None, description="Measured internal conflict-box occupancy ratio (0.0-1.0); None when uncalibrated/standby")
    junction_vehicle_count: int = Field(0, description="Motorized vehicles traversing verified internal junction lanes")
    ns_internal_count: int = Field(0, description="NS-movement vehicles currently inside internal junction lanes")
    ew_internal_count: int = Field(0, description="EW-movement vehicles currently inside internal junction lanes")
    ns_internal_occupancy: float = Field(0.0, description="Peak single-lane occupancy ratio on NS internal conflict lanes")
    ew_internal_occupancy: float = Field(0.0, description="Peak single-lane occupancy ratio on EW internal conflict lanes")
    safety_mode: str = Field("shadow", description="Safety Agent rollout mode: shadow or enforced")
    safety_status: str = Field("NOT_VERIFIABLE", description="Latest Safety Agent verdict status")

class VehicleState(BaseModel):
    id: str = Field(..., description="Vehicle ID")
    speed_kmh: float = Field(0.0, description="Speed in km/h")
    waiting_time_s: float = Field(0.0, description="Waiting time in seconds")
    vehicle_type: str = Field("sedan", description="Normalized vehicle class (motorcycle, scooter, auto_rickshaw, hatchback, sedan, suv, bus, truck, ambulance, fire_engine)")
    edge_id: str = Field("", description="SUMO edge ID")
    lane_id: str = Field("", description="SUMO lane ID")
    x: float = Field(0.0, description="SUMO X coordinate")
    y: float = Field(0.0, description="SUMO Y coordinate")
    angle: float = Field(0.0, description="Vehicle heading angle in degrees")
    direction: str = Field("North", description="Approach direction (North, South, East, West)")
    status: str = Field("Moving", description="Moving or Queued")
    is_braking: bool = Field(False, description="True if braking or near-stop")
    turn_signal: str = Field("none", description="none, left, right, or hazard")
    is_emergency: bool = Field(False, description="True for ambulance, fire_engine, or police")
    length_m: float = Field(4.5, description="Physical vehicle length in meters")
    width_m: float = Field(1.8, description="Physical vehicle width in meters")
    lane_position_m: Optional[float] = Field(None, description="SUMO TraCI longitudinal position along current lane in meters")
    distance_to_stop_m: Optional[float] = Field(None, description="Measured distance from front bumper to approach stop line (m)")
    in_junction_box: bool = Field(False, description="True if traversing a verified vehicular internal junction lane")

class ApproachState(BaseModel):
    approach: str = Field(..., description="Approach identifier (North, South, East, West)")
    vehicle_count: int = Field(..., description="Incoming vehicle count on approach")
    avg_speed: float = Field(..., description="Average vehicle speed in km/h (0.0 when no vehicles)")
    avg_wait_s: float = Field(0.0, description="Measured mean waiting time on approach in seconds")
    halting_count: int = Field(0, description="Measured halting vehicle count on approach incoming lanes")
    queue_len: float = Field(..., description="Estimated queue length in meters (halting_count * 5.0m)")
    estimated_queue_len_m: float = Field(0.0, description="Explicitly labeled estimated queue length in meters")
    lane_length_m: float = Field(0.0, description="Measured incoming approach edge length in meters")
    density: float = Field(..., description="Incoming corridor density in veh/km")
    status: str = Field(..., description="Operational status (Optimal, Moderate, Congested)")
    vehicles: List[VehicleState] = Field(default_factory=list, description="List of active vehicles on approach")

class ApproachListResponse(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source: str = Field("sumo_simulation")
    confidence: str = Field("exact")
    approaches: List[ApproachState]
    vehicles: List[VehicleState] = Field(default_factory=list, description="All active vehicles across junction")
    network_meta: Dict[str, Any] = Field(default_factory=dict, description="Active SUMO geometry metadata")

class SignalHeadState(BaseModel):
    signal_id: str = Field(..., description="Signal head hardware ID")
    direction: str = Field(..., description="Direction served")
    state: str = Field(..., description="Signal state (GREEN, YELLOW, RED)")
    phase_id: int = Field(0, description="Active TLS phase index")
    phase_start_time: float = Field(0.0, description="Phase start simulation time")
    phase_end_time: float = Field(0.0, description="Phase end simulation time")
    remaining_time: int = Field(0, description="Remaining seconds in phase")
    simulation_time: float = Field(0.0, description="Current SUMO simulation time")
    decision_id: Optional[str] = Field(None, description="Associated decision ID")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    timer_remaining: int = Field(0, description="Remaining seconds in phase")
    mode: str = Field("AI-Adaptive", description="Control mode (AI-Optimized, Manual, Fixed)")
    adaptive_action: str = Field("NOMINAL", description="Current adaptive action: EXTENDING, GAP_OUT, HOLD, NOMINAL")
    adaptive_reason: str = Field("", description="Environmental reason for adaptive adjustment")

class SignalListResponse(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source: str = Field("sumo_simulation")
    confidence: str = Field("exact")
    signals: List[SignalHeadState]

class HardwareNodeState(BaseModel):
    node_id: str = Field(..., description="Hardware unit ID")
    role: str = Field(..., description="Node role/description")
    status: str = Field(..., description="Status (ONLINE, STANDBY, OFFLINE)")
    latency_ms: int = Field(..., description="Communication latency in milliseconds")
    firmware: str = Field(..., description="Firmware / software version")
    mqtt_status: str = Field("CONNECTED", description="MQTT Broker connection status")
    publish_topic: str = Field("traffic/signals", description="MQTT Publish Topic")
    latest_payload: str = Field('{"event": "SIGNAL_COMMAND"}', description="Latest MQTT Payload")
    gpio_states: str = Field("GPIO 18: HIGH, GPIO 19: LOW", description="ESP32 GPIO pin states")
    last_ack_time: str = Field("1s ago", description="Last ACK time")

class HardwareListResponse(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source: str = Field("sumo_simulation")
    confidence: str = Field("exact")
    hardware_status: List[HardwareNodeState]

class TrendData(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source: str = Field("sumo_simulation")
    confidence: str = Field("exact")
    window: str = Field("15m", description="Time window for trends (e.g. 15m, 1h)")
    volume_over_time: List[Dict[str, Any]] = Field(default_factory=list)
    speed_over_time: List[Dict[str, Any]] = Field(default_factory=list)

class TrafficState(BaseModel):
    source_name: str = Field(..., description="Identifies the data provider (e.g. sumo_simulation or camera_yolo)")
    source: str = Field("sumo_simulation")
    confidence: str = Field("exact")
    timestamp: str = Field(..., description="ISO timestamp of state snapshot")
    overview: OverviewState
    approaches: List[ApproachState]
    signals: List[SignalHeadState]
    trends: TrendData
    hardware_status: List[HardwareNodeState]
    active_vehicles: List[VehicleState] = Field(default_factory=list, description="All live vehicles across incoming, internal junction, and near-exit lanes")
    network_meta: Dict[str, Any] = Field(default_factory=dict, description="Active SUMO network geometry and simulation speed metadata")

class ScenarioInjectRequest(BaseModel):
    scenario: str = Field(..., description="Scenario type: normal, rush_hour, emergency_corridor, accident_blockage, weather_hazard")
    approach: Optional[str] = Field("North", description="Target approach if applicable (North, South, East, West)")
    intensity: Optional[float] = Field(1.0, description="Multiplier for traffic surge or weather severity (0.5 to 3.0)")
    details: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional scenario configuration")

class ScenarioResponse(BaseModel):
    status: str = "SUCCESS"
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    active_scenario: str
    scenario_label: str
    description: str
    ai_response_plan: str
    affected_approaches: List[str]

class SignalModeRequest(BaseModel):
    mode: str = Field(..., description="Signal mode: 'paired_corridor' (2-Phase) or 'one_by_one' (4-Phase)")

class SignalModeResponse(BaseModel):
    status: str = "SUCCESS"
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    signal_mode: str
    mode_label: str
    description: str
    active_phase: str

