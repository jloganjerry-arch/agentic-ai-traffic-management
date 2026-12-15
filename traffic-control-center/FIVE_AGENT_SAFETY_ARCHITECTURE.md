# Five-Agent Traffic Control System — Verified Safety Architecture (Stage A -> Stage B)

**Last Verified:** December 7, 2026  
**Codebase:** `C:\Traffic Project\traffic-control-center\backend` & `frontend`

---

## 1. End-to-End Pipeline Topology

The live autonomous controller (`DataFlowPipeline` in [pipeline.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/pipeline.py)) executes **five strictly separated deterministic agents** on every control tick:

1. **Agent 1 — Traffic Monitoring Agent (`agent-1`)**: Ingests live SUMO TraCI (`sumo_simulation`) or camera (`camera_yolo`) telemetry: incoming vehicle counts, queue proxies, speeds, waits, emergency vehicle flags, lane stop-line distances (`distance_to_stop_m`), and internal junction box occupancy (`junction_occupancy`, `ns_internal_occupancy`, `ew_internal_occupancy`).
2. **Agent 2 — Traffic Analysis Agent (`agent-2`)**: Computes normalized congestion severity (`LOW` / `MEDIUM` / `HIGH`), approach densities, and bottleneck identification.
3. **Agent 3 — Signal Optimization Agent (`agent-3`)**: Evaluates multi-factor urgency weights and computes bounded green allocations (`15–65 s`).
4. **Agent 4 — Supervisor Agent (`agent-4`)**: Validates regulatory bounds (`10–90 s` policy window, `60 s` runtime max-green cap, starvation fairness, emergency priority override) before authorizing `executed_on_hardware`.
5. **Agent 5 — Traffic Safety Agent (`agent-5`, [safety_agent.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/agents/safety_agent.py))**: Final pre-actuation safety validation gatekeeper answering *"Is it safe to perform this transition right now?"*

### Strict Architectural Separation
`TrafficSafetyAgent` **never** imports `mqtt_client`, `traci`, `SignalController`, or ESP32 GPIO libraries (verified by static AST/source check in `test_safety_stage_a.py`). It returns an inspectable `SafetyVerdict` dictionary; `DataFlowPipeline` and `SumoTrafficProvider` enforce actuation gating upstream of TraCI `setPhaseDuration`, Signal Controller overrides, and MQTT publishing.

---

## 2. Two-Stage Rollout & Fail-Safe Enforcement

Controlled via `SAFETY_ENFORCEMENT_MODE` in [config.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/config.py) and runtime endpoints `/api/agents/safety/mode` & `/api/agents/safety/audit`:

- **Stage A (`"shadow"`) — Audit-Only Shadow Validation:**
  - Executes `evaluate_live_step(...)` cleanly after `SupervisorAgent`.
  - Records checks, `would_block` flags, predicted clearance sequences, and comparison logs against SUMO/Supervisor actions without blocking dispatch.
- **Stage B (`"enforced"`) — Hard Gate Enforcement (Active Default):**
  - Blocks controller actuation (`executed_on_hardware = False`), TraCI GLIDE truncations (`GAP-OUT`, `QUEUE_PRESSURE_TRUNCATE`), and MQTT decision dispatch (`mqtt_status = "BLOCKED_BY_SAFETY"`) whenever `not safety_res["is_safe"]`.
  - Forces `ALL_RED` clearance on simultaneous conflicting greens (`EMERGENCY_CLEARANCE_REQUIRED`) and suppresses uncalibrated `camera_yolo` standby broadcasts to MQTT hardware topics.
  - Wraps live evaluation in a deterministic fail-safe handler: any evaluator exception or missing telemetry returns `NOT_VERIFIABLE` (`is_safe = False`), never failing open.

---

## 3. Verified Physical Calculations & Documented Model Assumptions

1. **Explicit Unit Conversion (`km/h -> m/s`) & Prototype Stopping Distance Model:**
   $$v_{ms} = \frac{v_{kmh}}{3.6}, \qquad d_{stop} = v_{ms} \cdot t_r + \frac{v_{ms}^2}{2 a}$$
   - **Documented Model Assumptions:** `reaction_time_s = 1.0 s`, `braking_deceleration_mps2 = 3.5 m/s^2`, `fast_vehicle_threshold_kmh = 45.0 km/h`. These parameters are documented academic prototype model assumptions and **do not claim real-world road safety certification**.
2. **Real SUMO Stop-Line Distance Measurements:**
   - [SumoTrafficProvider](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/sumo_provider.py) reads exact per-lane length (`traci.lane.getLength(lid)`) and live longitudinal position (`traci.vehicle.getLanePosition(vid)`) to compute exact distance to stop bar (`lane_len - lane_pos`) instead of Euclidean junction-center offsets.
3. **Dynamic Cross-Network Internal Edge Discovery:**
   - `_refresh_network_topology()` dynamically inspects `traci.trafficlight.getControlledLinks(tls_id)` at startup across all three network families (`four_lane_*`, `six_lane_*`, `sem5_baseline`), mapping vehicular `via` internal lanes (`conn[2]`) cleanly to `"NS"` or `"EW"` while excluding pedestrian walking areas (`:J_CENTER_w*`) and sidewalk lanes.
4. **Documented Conflict-Box & Conflicting Movement Occupancy:**
   - Per-corridor peak single-lane occupied ratio:
     $$\text{peak\_lane\_occ} = \max_{l \in \text{corridor}} \min\left(1.0, \frac{\sum_{v \in l} (L_v + 1.5\text{ m})}{L_{l}}\right)$$
   - Aggregate conflict-box ratio (`junction_occupancy`): total internal vehicular footprint divided by `max(20.0, 2 * mean_internal_lane_length)`.
   - Phase switches are held if opposing corridor vehicles remain inside the internal box (`conflicting_count > 0`) **or** peak conflicting lane occupancy `> 0.15` **or** `junction_occupancy > 0.15`.
5. **Uncalibrated / Standby `NOT_VERIFIABLE` Gate:**
   - When active provider is `camera_yolo` standby or `junction_occupancy is None` / stop-line distances are missing, Agent 5 sets check `verifiable = False` and status `NOT_VERIFIABLE` (`is_safe = False`). `NOT_VERIFIABLE` never bypasses via recovery counters.
6. **Mandatory Clearance Sequence & Anti-Freeze Recovery:**
   - Approved phase switches emit `[YELLOW (3.0 s) -> ALL_RED (2.0 s) -> TARGET_GREEN]`.
   - When the internal conflict box is physically clear (`occupancy_unsafe == False`), consecutive dilemma holds are bounded (`max_consecutive_safety_holds = 3`, alongside `max_green = 60 s`) so continuous upstream arrivals cannot freeze a signal phase indefinitely.

---

## 4. Verification Status Boundary

| Layer / Component | Verification Status | Evidence |
| :--- | :--- | :--- |
| Backend 5-Agent + Safety Stage A/B Suite | **VERIFIED** | `87/87` `unittest` cases pass (`test_safety_agent.py`, `test_safety_stage_a.py`, `test_safety_stage_b_hard_gate.py`, `test_end_to_end_pipeline.py`, `test_supervisor_agent.py`, `test_analysis_agent.py`, `test_yellow_transitions.py`, etc.) + `test_routes.py` + `test_pipeline.py` |
| SUMO Internal Lane Discovery (`4-lane`, `6-lane`, `sem5`) | **VERIFIED** | Live TraCI topology diagnostics across all 3 `.net.xml` files |
| Frontend Stage 5 Telemetry Build (`vite build`) | **VERIFIED** | `3385 modules` compiled cleanly with zero build errors |
| Local Mosquitto Software Protocol | **VERIFIED (SW)** | Gated `publish_decision_plan` & `publish_live_phase` mocks + software RTT logic |
| **Physical ESP32 Hardware Actuation / GPIO / Field ACKs** | **PENDING VALIDATION** | Physical LEDs, ESP32 bench wiring, live hardware ACKs & physical RTT scheduled for Week 18 |
| **Field Camera YOLO Spatial Calibration** | **PENDING VALIDATION** | Scheduled Weeks 9–14; standby intentionally gates with `NOT_VERIFIABLE` |
