# Indian Smart City Traffic Digital Twin — Visual, 3D Graphics, Animation & TraCI Sync Upgrade Report

**Project:** Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management (`C:\Traffic Project\traffic-control-center`)  
**Target Environment:** Indian Smart City 4-Way Urban Intersection Digital Twin (`SUMO 1.27.1 + TraCI + FastAPI + React + Three.js`)

---

## 1. Existing Implementation Issues Identified

1. **Disconnection Between Live SUMO TraCI Coordinates and 3D Rendering:**
   - [SumoTrafficProvider](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/sumo_provider.py) previously omitted individual `VehicleState` instances when assembling `ApproachState.vehicles` and had no live snapshot list for junction/exit vehicles, causing `/api/traffic/approach` to return empty vehicle arrays (`vehicles: []`).
   - As a result, [useIntersectionSimulation.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/useIntersectionSimulation.js) always fell back to client-generated IDM trajectories (`veh_north_1..N`) instead of rendering live SUMO TraCI vehicles.
2. **Dark Void Environment & Hardcoded Fixed-Geometry Scaling:**
   - Previous [RoadEnvironment3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/RoadEnvironment3D.jsx) rendered a `#0D1218` charcoal floor and narrow `6x6` intersection under a dark `#0B0F14` canvas, while [VehicleMesh3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/VehicleMesh3D.jsx) transformed SUMO coordinates assuming fixed center `(200, 200)` with a missing `Y`-axis inversion (`+y` instead of `-y`) and no front-bumper offset (`traci.vehicle.getPosition()` returns the front bumper center).
3. **Default Baseline vs. Heterogeneous Indian LHD Support:**
   - [config.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/config.py) defaulted strictly to `junction_4way_sem5.sumocfg` (RHD passenger cars) with no runtime selector to switch to the Module 1 Indian LHD `four_lane` / `six_lane` networks or scenarios, and `_refresh_network_topology()` included pedestrian sidewalk lanes (`*_0`) in monitored approach counts.
4. **404 Console Requests & Boxy Vehicle Meshes:**
   - `useAvailableBlenderModels()` in [VehicleMesh3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/VehicleMesh3D.jsx) executed `HEAD /models/*.glb` fetches against an absent `public/models/` directory, and fallback vehicles rendered as basic stacked rectangular boxes without scooter, hatchback, SUV, or fire engine specialization.

---

## 2. Backend & Telemetry Synchronization Upgrades

All core four-agent modules (`TrafficMonitoringAgent`, `TrafficAnalysisAgent`, `SignalOptimizationAgent`, `SupervisorAgent`), GLIDE timing rules, MQTT hardware bridge, and existing REST API contracts were preserved without alteration.

- **Real-Time Active Vehicle Extraction ([sumo_provider.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/sumo_provider.py), [schemas.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/schemas.py)):**
  - Extended `VehicleState` with optional backward-compatible fields (`is_braking`, `turn_signal`, `is_emergency`, `length_m`, `width_m`).
  - Added optional `active_vehicles` and `network_meta` fields to `TrafficState` and `ApproachListResponse`.
  - Updated `_extract_telemetry_state()` to capture all live incoming, internal junction (`:J_CENTER*`), and near-exit vehicles (`<= 160m` from intersection center) with exact TraCI position, heading angle, speed (`km/h`), waiting time, signal bitmask (`is_braking`, `turn_signal`), route turn fallback, and exact dimensions matching [indian_vehicles.add.xml](file:///C:/Traffic%20Project/traffic-control-center/indian_traffic_simulation/vehicle_types/indian_vehicles.add.xml), while preserving strict incoming-only aggregation for approach metrics and agent inputs.
- **Dynamic Network Topology & Sidewalk Exclusion ([sumo_provider.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/sumo_provider.py)):**
  - Updated `_refresh_network_topology()` to exclude pedestrian-only sidewalk lanes from `_monitored_incoming_lanes` and TLS link phase inference.
  - Dynamically measures `center_x`, `center_y`, `is_lefthand`, `lanes_per_direction`, `lane_width_m`, `sidewalk_width_m`, and exact stop-line `junction_half_extent_m` via TraCI (`11.0m` for Indian 4-Lane LHD, `14.5m` for Indian 6-Lane LHD, `10.4m` for Sem 5 RHD).
- **Default Indian LHD Startup & Runtime Config Switching ([config.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/config.py), [routes_signals.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/api/routes_signals.py)):**
  - Configured [config.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/config.py) to load `indian_traffic_simulation/configs/four_lane_normal_urban.sumocfg` by default when available (falling back cleanly to Sem 5 if overridden by `SUMO_CONFIG_PATH`).
  - Exposed `GET/POST /api/simulation/config` (switches among 7 presets: `four_lane_*`, `six_lane_*`, `sem5_baseline`) and `GET/POST /api/simulation/control` (controls live TraCI step speed `0.25x–8.0x` and pause state).
- **Dedicated Real-Time WebSocket Stream ([main.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/main.py), [live_feed.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/websocket/live_feed.py)):**
  - Added `/ws/vehicles` WebSocket channel and `run_vehicle_telemetry_loop()` broadcaster pushing `vehicle_frame` snapshots immediately upon SUMO `step_id` or phase changes.

---

## 3. Road & Urban Environment Design Changes

- **1:1 Metric Coordinate Alignment ([sumoCoordTransform.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/sumoCoordTransform.js)):**
  - Unified Three.js scene scale to **`1 unit = 1 metre`** (`worldX = sumoX - center_x`, `worldZ = -(sumoY - center_y)`, `rotY = -(angle * Math.PI) / 180`), offsetting half of vehicle length from SUMO's front bumper coordinate so queued vehicles stop behind white stop bars.
- **High-Detail Indian Urban Intersection ([RoadEnvironment3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/RoadEnvironment3D.jsx)):**
  - Dynamically renders LHD or RHD lane configurations (2 motorized lanes/dir for 4-lane, 3 motorized lanes/dir for 6-lane) computed from `networkMeta`.
  - Procedural canvas textures for weathered aggregate asphalt (dry matte vs. glossy wet monsoon rain) and concrete paver sidewalks with yellow-black painted kerbs.
  - Raised central amber divider medians, double yellow centerlines, white dashed lane dividers, incoming-side white stop bars, zebra crossings, corrected LHD/RHD directional lane arrows, overhead green corridor highway gantry sign, speed limit `50` signage, Indian polycarbonate bus shelter, 8 surrounding commercial/residential buildings with rooftop water tanks, 32 multi-canopy trees, and LED streetlight poles.
  - Preserved dynamic scenario overlays: pulsed Tropical Aqua emergency green-wave corridor, Rush Hour junction halo, and Accident Blockage reflective cones/barricades.

---

## 4. 3D Vehicle Models & Materials Created / Upgraded

Rebuilt [VehicleMesh3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/VehicleMesh3D.jsx) with distinct procedural multi-part Three.js meshes sized identically to `indian_vehicles.add.xml` across all heterogeneous Indian classes and removed `.glb` 404 network polling:

| Vehicle Class | Dimensions (L × W × H m) | Distinctive Visual Details Implemented |
| :--- | :--- | :--- |
| `motorcycle` | `2.00 × 0.75 × 1.15` | Sculpted fuel tank, twin forks, handlebars, exhaust muffler, spoked tires, helmeted rider, corner roll lean |
| `scooter` | `1.85 × 0.70 × 1.10` | Step-through floorboard, vertical front apron shield, teardrop rear body, 10" wheels, rider |
| `auto_rickshaw` | `2.65 × 1.35 × 1.75` | 3-wheel tricycle configuration, forest-green lower body, slanted windshield, golden-yellow ragtop canopy |
| `hatchback` / `sedan` / `suv` | `3.95–4.75 × 1.72–1.88` | Distinct proportions per class, sloped tinted windshields, chrome grille bars, side mirrors, SUV lower cladding |
| `bus` | `10.80 × 2.50 × 3.15` | Transit coach body, cream beltline, continuous glasshouse strip, amber LED marquee, twin rooftop AC pods |
| `truck` | `7.80 × 2.45 × 3.20` | Cab-over-engine saffron front cab, wind deflector, grille, painted container cargo box, yellow rear safety trim |
| `ambulance` | `5.60 × 2.00 × 2.45` | White Sprinter van, crimson stripe & red cross emblem, alternating red/blue strobe bar & dynamic point light |
| `fire_engine` / `police` | `8.40 / 4.55` | Crimson fire tender with silver roll-up equipment bays & chrome roof ladder; police patrol sedan with strobe bar |

All classes incorporate continuous speed-driven wheel rotation, dynamic brake-light glow (`is_braking` or `speed_kmh < 2.2`), blinking turn indicators, and subtle headlight cones in Night mode.

---

## 5. Animation & SUMO Synchronization Architecture

1. **WebSocket + REST Telemetry Merge ([useVehiclesWebSocket.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/hooks/useVehiclesWebSocket.js), [LiveSimulationPage.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/pages/LiveSimulationPage.jsx)):**
   - Subscribes to `/ws/vehicles` and cleanly prioritizes authoritative TraCI frames over REST `/api/traffic/approach` fallback without inventing fake vehicles whenever `source === 'sumo_simulation'`.
   - 2D SVG view ([IntersectionRenderer.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/IntersectionRenderer.jsx), [VehicleRenderer.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/VehicleRenderer.jsx)) also consumes live SUMO coordinates projected onto its `400×400` SVG viewport.
2. **Smooth Buffered Delta-Time Interpolation ([VehicleMesh3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/VehicleMesh3D.jsx)):**
   - `useLayoutEffect` initializes newly spawned SUMO vehicles directly on their true entry coordinate on Frame 0 (eliminating fly-in artifacts from world origin).
   - Trajectory ring buffers (`prevX/Z/Rot -> nextX/Z/Rot`) interpolate smoothly across exact step intervals (`1000 / simSpeed`), using shortest-angle yaw interpolation and automatic jump snapping when switching SUMO configs or restarting episodes.

---

## 6. Lighting, Weather, Signal Gantries & Camera Upgrades

- **Daylight Default & Atmospheric Presets ([WeatherEffects3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/WeatherEffects3D.jsx)):**
  - Replaced dark fog background with bright natural **Daylight** sky (`#B8DCF8`), sky/ground `hemisphereLight`, dual fill/warm sun `directionalLight` with crisp shadow frustums (`±68m`), plus **Evening Golden Hour**, **Monsoon Rain** (620 directional rain streaks on High), **Morning Fog**, and **Night** modes.
- **Steel Cantilevered Indian Signal Gantries ([SignalPole3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/SignalPole3D.jsx)):**
  - Positioned automatically by `computeRoadGeometry(networkMeta)` with concrete base plinths, cantilevered overhead arms, yellow hi-vis backplates, cowled primary/secondary Red-Yellow-Green lenses, and live backend-synced countdown pills.
- **5-Mode Smooth Camera System ([Intersection3DRenderer.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/Intersection3DRenderer.jsx)):**
  - Smooth ease-out preset interpolation across **`Isometric`**, **`Top-Down`**, **`Street-Level`**, **`Free Camera`**, and **`Follow Vehicle`**, with instant release when user drags `OrbitControls`, bounded zoom (`7m–135m`), and one-click `Reset View`.

---

## 7. Dashboard UI / UX Enhancements

- Styled [LiveSimulationPage.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/pages/LiveSimulationPage.jsx) and 3D floating HUD docks in Deep Navy (`#0A1F44`), Glacier Blue (`#1579E6` / `#5BAFF9`), and Tropical Aqua (`#00B3A6` / `#34DCC7`).
- Added live Indian road layout / traffic demand switcher dropdown backed by [useSimulationControl.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/api/queries/useSimulationControl.js), `Low / Med / High` 3D graphics quality preset toggle, live per-category Indian fleet pills (`2W`, `Auto`, `Car/SUV`, `Heavy`, `Emergency`), emergency priority badge, and N/S/E/W queue pressure bars.

---

## 8. Performance Optimization Steps

- **Shared GPU Pools:** Hoisted common tire, rim, window glass, chrome, trim materials ([VehicleMesh3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/VehicleMesh3D.jsx)) and tree, streetlight, and lane-arrow geometries/materials ([RoadEnvironment3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/RoadEnvironment3D.jsx)) to module scope.
- **Texture Cleanup:** Procedural `CanvasTexture` instances cleanly invoke `.dispose()` in `useEffect` teardown, and per-vehicle tinted `MeshStandardMaterial` instances dispose cleanly upon unmount.
- **Configurable Quality Tiers:** `Low`, `Med`, and `High` presets scale Canvas DPR (`[1,1]` to `[1,2]`), shadow resolution (`off`, `1024`, `2048`), roadside prop counts, and rain particle density.

---

## 9. Verification & Observed Test Results

All checks listed below were executed after final edits:

1. **Backend Unit Test Suite (`python -m unittest discover -s app/tests -v`):**
   - **Result:** `Ran 72 tests in 0.608s — OK` (zero failures or skipped assertions).
2. **Frontend Production Build (`npm run build` / Vite `5.4.21`):**
   - **Result:** `3385 modules transformed` -> `dist/` built cleanly in `44.04s` (exit code `0`).
3. **TraCI Indian LHD, Network Switching & WebSocket Integration Script (`verify_3d_traci_pipeline.py`):**
   - Verified 4-Lane Indian LHD active TraCI stream: `is_lefthand=True`, `lanes_per_direction=2`, `center=(250.0, 250.0)`, `junction_half_extent_m=11.0m`, `12` concurrent vehicles observed (`N_in` on `x > 250`, `S_in` on `x < 250`), classes observed `['auto_rickshaw', 'bus', 'hatchback', 'motorcycle', 'scooter', 'sedan', 'truck']`, and `11` red-signal halts recorded.
   - Verified runtime hot switching to `six_lane_morning_peak` (`lanes=3`, `half_extent=14.5m`) and `sem5_baseline` (`is_lefthand=False`, `center=(200.0, 200.0)`), plus `/api/simulation/config`, `/api/approach`, and `/ws/vehicles` `vehicle_frame` WebSocket delivery.
4. **Live Local Server Verification (`http://127.0.0.1:8000` & `http://localhost:3000/`):**
   - Confirmed live HTTP responses (`Frontend HTTP=200`, `Backend step=120`, `phase='NS GREEN'`, `total_in=16`, `active_3d=17` comprising `motorcycle=4, auto_rickshaw=3, bus=3, scooter=3, suv=2, hatchback=1, sedan=1`).
   - *Limitation:* Interactive visual pixel screenshot verification inside Chrome DevTools could not be automated because no Chrome remote-debugging browser session is attached in this environment; all shader/bundle compilation (`vite build`), live HTTP/WS feeds, and physical TraCI coordinate checks passed cleanly.

---

## 10. Key Upgraded Files

- Backend:
  - [config.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/config.py)
  - [schemas.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/schemas.py)
  - [sumo_provider.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/data_providers/sumo_provider.py)
  - [safety_agent.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/agents/safety_agent.py)
  - [safety_data.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/models/safety_data.py)
  - [pipeline.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/core/pipeline.py)
  - [routes_agents.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/api/routes_agents.py)
  - [routes_approach.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/api/routes_approach.py)
  - [routes_signals.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/api/routes_signals.py)
  - [live_feed.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/websocket/live_feed.py)
  - [main.py](file:///C:/Traffic%20Project/traffic-control-center/backend/app/main.py)
- Frontend:
  - [endpoints.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/api/endpoints.js)
  - [websocket.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/api/websocket.js)
  - [useVehiclesWebSocket.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/hooks/useVehiclesWebSocket.js)
  - [useSimulationControl.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/api/queries/useSimulationControl.js)
  - [useIntersectionSimulation.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/useIntersectionSimulation.js)
  - [sumoCoordTransform.js](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/sumoCoordTransform.js)
  - [WeatherEffects3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/WeatherEffects3D.jsx)
  - [RoadEnvironment3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/RoadEnvironment3D.jsx)
  - [VehicleMesh3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/VehicleMesh3D.jsx)
  - [SignalPole3D.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/SignalPole3D.jsx)
  - [Intersection3DRenderer.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/3d/Intersection3DRenderer.jsx)
  - [IntersectionRenderer.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/IntersectionRenderer.jsx)
  - [VehicleRenderer.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/simulation/VehicleRenderer.jsx)
  - [LiveSimulationPage.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/pages/LiveSimulationPage.jsx)
  - [AIDecisionPanel.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/decision/AIDecisionPanel.jsx)
  - [AgentIntelligencePage.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/pages/AgentIntelligencePage.jsx)
  - [AgentInspectorModal.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/components/agents/AgentInspectorModal.jsx)
  - [OverviewPage.jsx](file:///C:/Traffic%20Project/traffic-control-center/frontend/src/pages/OverviewPage.jsx)

---

## 11. Five-Agent Safety Gate Integration (Stage A -> Stage B)

Subsequent to the 3D upgrade baseline above, `TrafficSafetyAgent` (`agent-5`) was formally integrated into the live `DataFlowPipeline` ([FIVE_AGENT_SAFETY_ARCHITECTURE.md](file:///C:/Traffic%20Project/traffic-control-center/FIVE_AGENT_SAFETY_ARCHITECTURE.md)):

- **Stage A -> Stage B Controlled Rollout:** Implemented Stage A Audit-Only Shadow Mode (`test_safety_stage_a.py`, `80/80` pass), followed by Stage B Hard Gate Enforcement (`test_safety_stage_b_hard_gate.py`, **`87/87` full backend suite pass** in `5.383 s`, plus `test_routes.py` & `test_pipeline.py`), and `npm run build` (`vite build` clean in `34.13 s`).
- **Key Technical Additions:** Explicit `km/h -> m/s` stopping distance model (`t_r = 1.0 s`, `a = 3.5 m/s^2` prototype model assumption), TraCI `lane_len - lane_position_m` stop-line measurement, dynamic `getControlledLinks` vehicular internal-lane discovery across 4-lane, 6-lane & Sem 5 topologies, `NOT_VERIFIABLE` gating on uncalibrated/standby `camera_yolo`, bounded anti-freeze controller recovery (`max_consecutive_safety_holds = 3`), MQTT actuation gating, and dynamic React safety check UI (`AIDecisionPanel.jsx`, `AgentIntelligencePage.jsx`).
- **Pending Validation:** Physical ESP32 GPIO hardware bench wiring, hardware ACKs, physical RTT measurements, and live camera calibration remain explicitly **Pending Validation** prior to field deployment.
