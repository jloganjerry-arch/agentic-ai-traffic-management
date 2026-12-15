# Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management

**P Abirami\***  
Computer Networking  
PSG Polytechnic College  
pab.dcn@psgpolytech.ac.in  
\*Corresponding Author

**Logan Jerry J**  
Department of Computer Networking  
PSG Polytechnic College  
Coimbatore, Tamil Nadu, India  
[Institutional Email – To Be Confirmed]

**Jeevaharan K**  
Department of Computer Networking  
PSG Polytechnic College  
Coimbatore, Tamil Nadu, India  
[Institutional Email – To Be Confirmed]

**Manikandan D**  
Department of Computer Networking  
PSG Polytechnic College  
Coimbatore, Tamil Nadu, India  
[Institutional Email – To Be Confirmed]

**Yogeshwaran P**  
Department of Computer Networking  
PSG Polytechnic College  
Coimbatore, Tamil Nadu, India  
[Institutional Email – To Be Confirmed]

**Krishnaa Subramani**  
Department of Computer Networking  
PSG Polytechnic College  
Coimbatore, Tamil Nadu, India  
[Institutional Email – To Be Confirmed]

***Abstract*—Fixed-time traffic signals struggle when approach volumes become uneven or spike suddenly during rush hours, causing queues and intersection wait times to grow rapidly. In this paper, we implement and evaluate a four-agent adaptive signal controller that connects Eclipse SUMO 1.27.1 (via TraCI) to a deterministic rule-based Monitoring–Analysis–Optimization–Supervisor pipeline, GLIDE-inspired dynamic phase timing, and an MQTT hardware bridge aimed at ESP32 controllers. The Semester 5 control loop uses explicit scoring heuristics and threshold rules rather than neural networks, reinforcement learning, large language models, or generative AI. All controllers operate on the same six-phase signal cycle with 3 s yellow and 2 s all-red clearance intervals. Software and local Mosquitto broker checks confirmed command deduplication, unique `command_id` tracking, backend round-trip time (RTT) calculation logic for matched acknowledgements, heartbeat timeout detection, and a 15 s firmware watchdog. However, physical ESP32 bench execution, live hardware acknowledgements, empirical physical RTT measurements, and internal-junction collision checking (`collision.check-junctions = false`) remain NOT VERIFIED. Across 90 paired SUMO runs (3 scenarios × 3 controllers × 10 random seeds, df = 9) with full vehicle conservation and zero teleports, the four-agent controller cut complete-trip waiting time by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak surge) compared with an uncalibrated 35 s/35 s fixed-time plan (Holm-18 $p < 10^{-5}$). Against a Webster-based constrained static baseline, adaptive timing improved non-stationary peak-surge flow (-6.68% wait, Holm-18 $p = 0.011299$; -10.80% time loss, Holm-18 $p = 0.000165$), whereas the Webster-based constrained static baseline performed better under stationary unequal demand (+45.39% adaptive wait penalty, Holm-18 $p = 0.000009$).**

***Keywords*—Adaptive Traffic Signal Control, Multi-Agent Systems, Rule-Based Control, SUMO, TraCI, GLIDE Timing, Webster-Based Constrained Baseline, MQTT Protocol.**

---

## I. INTRODUCTION

Pre-timed traffic signals run on fixed schedules and cannot respond when traffic tilts heavily toward one corridor or surges during peak travel periods [1]. Under uneven or shifting demand, fixed splits leave saturated approaches waiting while giving spare green time to light movements [1], [2]. Responsive controllers avoid this waste by adjusting green durations continuously from live detector and queue measurements [3]–[5].

Building an adaptive signal controller that is dependable and easy to verify raises three practical issues. First, many prototypes pack sensing, congestion estimation, and phase-switching code into one tightly coupled script, making timing limits hard to audit [6], [7]. Second, new controllers are often tested only against symmetric timers rather than well-tuned static plans built from Webster's minimum-delay equations and standard timing manuals [2], [8], which hides whether gains come from real-time adaptation or merely fixing a poor fixed split. Third, sending signal commands to roadside microcontrollers over Message Queuing Telemetry Transport (MQTT) links requires clean command tracking, state synchronization, and safe timeouts if messages stop [9], [10].

To examine these problems in practice, we developed a modular four-agent adaptive traffic controller—provisionally titled an *Agentic AI-Driven* system because sensing, diagnosis, timing calculation, and policy supervision are divided across four autonomous agents—while relying exclusively on deterministic rules and explicit arithmetic instead of reinforcement learning, neural networks, or large language models. Coupled to Eclipse SUMO 1.27.1 [11] over TraCI [12], the four-agent chain updates every three simulation steps alongside a 1 Hz GLIDE-inspired [5] phase adjuster across a fixed six-phase cycle (`NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED`). A Python-to-Mosquitto MQTT client also handles deduplicated command dispatch, unique `command_id` acknowledgement correlation, software RTT computation logic, and an ESP32 firmware target with a 15 s watchdog.

This paper makes three main contributions:
1. A transparent four-agent rule pipeline paired with GLIDE green timing (`15 <= green <= 65 s`) inside a locked six-phase clearance sequence with zero conflicting greens.
2. A Mosquitto-tested MQTT messaging protocol with `command_id` tracking, software RTT calculation logic for matched ACKs, heartbeat timeout checks, and a 15 s firmware watchdog target (software protocol verified; physical ESP32 hardware tests and live physical RTT NOT VERIFIED).
3. A 90-run paired SUMO evaluation across 10 random seeds comparing adaptive control against both an uncalibrated 35 s/35 s timer and a Webster-based constrained static baseline [2], checked with Holm-Bonferroni [13], exact Wilcoxon [14], and `[0, 3600) s` common-window tests.

---

## II. RELATED WORKS

### A. Classical Fixed-Time and Adaptive Traffic Signal Control
Classical isolated signal design rests on Webster's cycle and delay equations [2] and highway capacity timing procedures [8], which set green splits from critical arrival-to-saturation ratios. Fixed plans work well when flows match steady design assumptions, but delays rise quickly once volumes shift [1]. Responsive field systems handle demand swings using live measurements: SCATS updates splits, offsets, and cycle times from degree-of-saturation indicators [3]; SCOOT adjusts cyclic flow profiles from upstream loop detectors [4]; and Singapore's GLIDE system extends or terminates greens dynamically via gap-out checks and opposing-queue limits [5]. From a queueing theory perspective, Varaiya's Max-Pressure rule [15] balances network queues using upstream-downstream pressure differences.

### B. Multi-Agent Architectures in Signal Control
Splitting signal control across cooperating agents cleanly separates data collection, congestion diagnosis, timing math, and safety checks [6], [7]. Recent surveys highlight widespread work on multi-agent reinforcement learning (MARL) inside SUMO/TraCI simulations [11], [12], [16]–[19]. At the same time, systematic reviews note that learning-based controllers often struggle with unstable training, opaque safety limits, and weak comparisons against properly tuned fixed-time traffic engineering baselines [18], [19]. Deterministic rule-based multi-agent pipelines avoid training drift and let engineers verify exact operating bounds before field deployment.

### C. IoT Middleware and Hardware Synchronization
Connecting traffic control software to roadside hardware often relies on MQTT [10] for compact publish/subscribe messages, QoS 1 delivery, and Last Will and Testament (LWT) disconnect notices. Zitouni et al. [9] modeled and tested MQTT signal control, noting that command correlation and bounded latency should be checked before connecting live hardware.

### D. Synthesis and Research Gap
Few prototype signal studies combine all three safeguards together: (1) direct testing against a Webster-based constrained static baseline [2], (2) paired multi-seed experiments using Holm-Bonferroni family-wise correction [13], exact Wilcoxon tests [14], and matched common-window filtering, and (3) a clear boundary between software broker checks and unverified physical hardware or junction-internal collision checks. Version 2 of our study puts all three practices in place.

---

## III. SYSTEM ARCHITECTURE

### A. Overview
The testbed connects microscopic traffic simulation, deterministic multi-agent timing logic, and MQTT hardware messaging across three layers (Fig. 1). Layer 1 runs Eclipse SUMO 1.27.1 and reads live vehicle states over TraCI. Layer 2 executes the four rule-based agents (`Monitoring → Analysis → Optimization → Supervisor`) every three simulation steps alongside 1 Hz GLIDE green adjustment. Layer 3 runs the six-phase signal plan in SUMO and publishes deduplicated JSON commands through a local Mosquitto broker (`:1883`) for the FastAPI/React dashboard and ESP32 target.

![Fig. 1. Three-layer system architecture integrating SUMO/TraCI simulation, the four-agent rule-based pipeline with GLIDE timing, and the MQTT/ESP32 target layer.](figures/fig1_system_architecture.png)  
*Fig. 1. Three-layer system architecture integrating SUMO/TraCI simulation, the four-agent rule-based pipeline with GLIDE timing, and the MQTT/ESP32 target layer.*

### B. Multi-Agent Pipeline Components
Fig. 2 illustrates the four sequential agents and their linkage to the six-phase signal cycle:

![Fig. 2. Four-agent heuristic decision pipeline coupled to the synchronized six-phase signal sequence (`15 <= green <= 65 s`).](figures/fig2_four_agent_pipeline.png)  
*Fig. 2. Four-agent heuristic decision pipeline coupled to the synchronized six-phase signal sequence (`15 <= green <= 65 s`).*

1. *Agent 1 — Traffic Monitoring Agent (`agent-1`):* Rule-based telemetry preprocessor aggregating per-approach (`North`, `South`, `East`, `West`) active vehicle counts, halting counts (`speed < 0.1 m/s`), stage-2 spacing queue estimates, mean speeds, measured vehicle waiting times, and edge densities (veh/km).
2. *Agent 2 — Traffic Analysis Agent (`agent-2`):* Rule-based severity classifier (`LOW`, `MEDIUM`, `HIGH`) sorting approaches by `(density, avg_wait_s, queue_m)` to identify the primary bottleneck direction.
3. *Agent 3 — Signal Optimization Agent (`agent-3`):* Heuristic multi-factor scorer computing normalized approach urgency and paired corridor splits (`north_south_green`, `east_west_green`) within effective `15 <= green <= 65 s` operational bounds.
4. *Agent 4 — Supervisor Agent (`agent-4`):* Governance policy checker verifying `10 <= green <= 90 s` authorization bounds and emergency-preemption status before setting `executed_on_hardware` (`APPROVED` vs. `REJECTED_OUT_OF_BOUNDS`). While Supervisor allows `[10, 90] s` at the policy layer, the runtime signal orchestrator strictly clamps instantiated corridor greens to `[15, 65] s` to enforce GLIDE minimum/maximum green limits.

### C. Closed-Loop Data Flow and Safety Constraints
At every 1.0 s TraCI step, subscriptions extract kinematics on `N_in`, `S_in`, `E_in`, and `W_in`. Every third step (`step_id mod 3 = 1`), a `TrafficState` snapshot traverses Agents 1–4; approved durations update `pending_ns_green` and `pending_ew_green` without truncating active yellow or all-red intervals, taking effect upon entering `NS_GREEN` or `EW_GREEN`. All three controllers execute the exact six-phase sequence (`sem5_eval_6phase`) with 3.0 s yellow and 2.0 s all-red clearances. Stepwise link checks (`NS_LINK_INDICES`, `EW_LINK_INDICES`) confirm `conflict_green_steps == 0`. No Agent 5 collision-prediction module or live weather sensor feed exists in Semester 5.

---

## IV. METHODOLOGY AND ALGORITHMS

All Semester 5 decisions are computed analytically via explicit equations and heuristic rules; no learned weights, neural inference, RL training, or LLM prompts are involved.

### A. Heuristic Congestion Scoring and Corridor Split
For approach $a \in \{\text{N, S, E, W}\}$, Agent 3 normalizes edge density $D_a$ (veh/km), stage-2 approach halting proxy $Q_a = 5.0\,H_a$ (m), mean vehicle waiting time $W_a$ (s), and active count $N_a$ in (1):

$$D^*_a = \min\!\left(1, \frac{D_a}{60}\right),\;\; Q^*_a = \min\!\left(1, \frac{Q_a}{50}\right),\;\; W^*_a = \min\!\left(1, \frac{W_a}{60}\right),\;\; N^*_a = \min\!\left(1, \frac{N_a}{40}\right) \qquad (1)$$

Base urgency score $S_a$ combines these four factors in (2), followed by a deterministic $+0.25$ congested-lane priority boost clamped to $[0, 1]$ in (3):

$$S_a = 0.35\,D^*_a + 0.30\,Q^*_a + 0.20\,W^*_a + 0.15\,N^*_a \qquad (2)$$

$$S'_a = \text{round}_2\!\left(\min\!\left(1.0,\; S_a + 0.25 \cdot \mathbb{I}\!\left[Q_a \ge 25.0 \lor D_a \ge 35.0\right]\right)\right) \qquad (3)$$

Effective approach and paired corridor green allocations (`15 <= green <= 65 s`) are computed in (4):

$$g_a = \max\!\left(15,\; \min\!\left(65,\; \text{int}(15 + 50\,S'_a)\right)\right),\quad g_{\text{NS}} = \max(g_{\text{N}}, g_{\text{S}}),\quad g_{\text{EW}} = \max(g_{\text{E}}, g_{\text{W}}) \qquad (4)$$

*(Implementation note: `signal_optimization_agent.py` contains a defensive protective guard of 75 s on `calculated_green`, which cannot be reached because $S'_a \le 1.0 \implies 15 + 50\,S'_a \le 65$, and `experiment_runner.py` explicitly clamps instantiated green phases to `GLIDE_MIN_GREEN_S = 15` and `GLIDE_MAX_GREEN_S = 65` after Supervisor `[10, 90] s` policy validation.)*

### B. GLIDE Dynamic Phase Rules and Queue Proxy Metric
At each 1.0 s step during `NS_GREEN` or `EW_GREEN`, active vehicles $V_{\text{act}}$, active halted vehicles $H_{\text{act}}$, approaching vehicles $A_{\text{act}} = \max(0, V_{\text{act}} - H_{\text{act}})$, opposing vehicles $V_{\text{opp}}$, and opposing halted vehicles $H_{\text{opp}}$ determine required remaining green $r_{\text{need}}$ in (5):

$$r_{\text{need}} = \text{clip}\!\left(\text{round}(2.0\,H_{\text{act}} + 1.5\,A_{\text{act}} + 4),\; \max(0, 15 - t_{\text{el}}),\; \max(0, 65 - t_{\text{el}})\right) \qquad (5)$$

At most once per green phase when remaining time $t_{\text{rem}} \le 8\text{ s}$, a 4 s platoon extension fires under (6):

$$\left(A_{\text{act}} \ge 2 \lor V_{\text{act}} \ge 3\right) \land \left(t_{\text{el}} + 4 \le 65\right) \land \left(H_{\text{opp}} < 8\right) \implies t_{\text{rem}} \leftarrow t_{\text{rem}} + 4 \qquad (6)$$

Once $t_{\text{el}} \ge 15\text{ s}$, early gap-out ($t_{\text{rem}} \leftarrow 2\text{ s}$ when $V_{\text{act}} = 0$ and opposing demand exists), opposing-queue truncation (when $H_{\text{opp}} \ge 5$ and $t_{\text{rem}} > 6\text{ s}$), or smooth demand reduction (when $r_{\text{need}} < t_{\text{rem}} - 2$) may trigger. Step evaluation logs aggregate queue proxy $\hat{Q}_{\text{agg}}(t)$ in (7) as the sum of vehicle length plus minimum gap across halted incoming vehicles (`speed < 0.1 m/s`):

$$Q_{\text{agg}}(t) = \sum_{v \in \mathcal{V}_{\text{in}}(t),\; v_{\text{spd}} < 0.1} \left(L_v + g^{\min}_v\right) \qquad (7)$$

With SUMO defaults $L_v = 5.0\text{ m}$ and $g^{\min}_v = 2.5\text{ m}$, $Q_{\text{agg}}(t)$ equals $7.5\text{ m}$ per stopped car. This metric is a spatial spacing estimate over halted vehicles rather than a physical loop-detector reading.

### C. Webster-Based Constrained Static Baseline Methodology
Rather than comparing adaptive timing only against an uncalibrated 35 s/35 s timer, we also calibrated a **Webster-based constrained static baseline** (`webster_fixed`) offline using `calibrate_webster.py` and `solve_webster_constrained.py`. Equation (8) gives Webster's classical optimal cycle $C_0$ and critical flow ratio sum $Y$ [2]:

$$C_0 = \frac{1.5\,L + 5}{1 - Y},\qquad Y = \sum_{i \in \{\text{NS},\text{EW}\}} y_i = \sum_{i \in \{\text{NS},\text{EW}\}} \frac{q_{\text{crit},i}}{S_{\text{eff}}} \qquad (8)$$

In `calibrate_webster.py`, unopposed two-lane SUMO saturation flow was measured on `junction_4way_sem5.net.xml` (`N_in` continuous discharge across steps 21–80 under 1/3 left, 1/3 straight, 1/3 right turning proportions), yielding `49 veh / 60 s = 2,940 veh/h` (`1,470 veh/h/lane`). Applying an assumed permissive shared-lane left-turn impedance factor $f_{\text{LT}} = 0.85$ gives effective saturation flow $S_{\text{eff}} = 2,940 \times 0.85 \approx 2,500\text{ veh/h}$. Using two phases with 3 s yellow + 2 s all-red clearance per phase gives total lost time $L = 10\text{ s}$. Operational signal constraints match the adaptive controller (`g_min = 15 s`, `g_max = 65 s`, minimum feasible cycle $C_{\min} = 2g_{\min} + L = 40\text{ s}$).

Why final splits differ from unconstrained Webster (8): evaluating critical 3600 s hourly demands $q_{\text{crit}} = (\max(q_{\text{N}}, q_{\text{S}}), \max(q_{\text{E}}, q_{\text{W}}))$ yields unconstrained $C_0 = 38.46\text{ s}$ ($Y = 0.480$, raw greens $14.23\text{ s}/14.23\text{ s}$) for `balanced` (`600/600 veh/h`), $C_0 = 38.46\text{ s}$ ($Y = 0.480$, raw $21.35\text{ s}/7.12\text{ s}$) for `unequal` (`900/300 veh/h`), and $C_0 = 44.44\text{ s}$ ($Y = 0.550$, raw $20.04\text{ s}/14.40\text{ s}$) for `peak_surge` (`800/575 veh/h` 1 h average: $450\times0.25 + 1500\times0.35 + 650\times0.25 = 800\text{ N}$; $575\text{ E}$). In every scenario, at least one unconstrained green falls below $g_{\min} = 15\text{ s}$ (`14.23 s`, `7.12 s`, and `14.40 s`). Therefore, `solve_webster_constrained.py` performs an exhaustive constrained integer grid search over $(g_{\text{NS}}, g_{\text{EW}}) \in [15, 65]^2$ subject to degree of saturation $X_i = y_i C / g_i < 0.99$, minimizing the demand-weighted two-term Webster delay $(q_{\text{NS}} D_{\text{NS}} + q_{\text{EW}} D_{\text{EW}}) / (q_{\text{NS}} + q_{\text{EW}})$ where $D_i = 0.9[\frac{C(1-\lambda_i)^2}{2(1-\lambda_i X_i)} + \frac{X_i^2}{2 q_i (1-X_i)}]$ and $\lambda_i = g_i/C$. This exact constrained optimization produces: `balanced` $\to$ `15 s / 15 s` ($C = 40\text{ s}$, $D = 12.32\text{ s}$, $X = 0.640/0.640$); `unequal` $\to$ `35 s / 15 s` ($C = 60\text{ s}$, $D = 11.75\text{ s}$, $X = 0.617/0.480$, outperforming proportional $45\text{ s}/15\text{ s}$ at $C = 70\text{ s}, D = 12.16\text{ s}$); and `peak_surge` $\to$ `20 s / 15 s` ($C = 45\text{ s}$, $D = 14.23\text{ s}$, $X = 0.720/0.690$).

*Webster Calibration Methodological Limitations:* (1) $f_{\text{LT}} = 0.85$ is an engineering modeling assumption rather than an empirically measured permissive opposing-conflict reduction; (2) `peak_surge` calibration optimizes over the full 3600 s average critical flows (`800/575 veh/h`) rather than the transient 900–2100 s rush surge intensity (`1,575/900 veh/h`); and (3) calibration was performed in a standalone script whose resulting `WEBSTER_FIXED_SPLITS` tuple table is embedded in `experiment_runner.py`.

### D. Control Algorithms
Algorithms 1 and 2 define the 3-step heuristic pipeline cadence and 1 Hz GLIDE refinement loop.

---
**Algorithm 1: Four-Agent Rule Pipeline & Phase Staging**  
*Input:* TraCI step telemetry; active phase $p$; step index $k$  
*Output:* Updated pending corridor greens `(g_ns*, g_ew*)`, dispatch status  
1. **if** $k \bmod 3 == 1$ **then**  
2. $\quad$ Build `TrafficState` snapshot with unique `decision_id`  
3. $\quad$ `mon_res` $\leftarrow$ Agent 1 (`process_state`) across N, S, E, W  
4. $\quad$ `ana_res` $\leftarrow$ Agent 2 (`analyze_patterns`) severity & ranking  
5. $\quad$ `opt_res` $\leftarrow$ Agent 3 (`compute_timing_plan`) via Eqs. (1)–(4), $[15, 65]\text{ s}$  
6. $\quad$ `sup_res` $\leftarrow$ Agent 4 (`evaluate_and_dispatch`) policy bounds $[10, 90]\text{ s}$  
7. $\quad$ **if** `sup_res.executed_on_hardware == True` **then**  
8. $\quad\quad$ `pending_ns_green` $\leftarrow$ `sup_res.approved_green_ns`  
9. $\quad\quad$ `pending_ew_green` $\leftarrow$ `sup_res.approved_green_ew`  
10. **upon** entry to `NS_GREEN` (or `EW_GREEN`) **do**  
11. $\quad$ Clamp `pending_green` to $[15, 65]\text{ s}$; call `setPhaseDuration`  

---
**Algorithm 2: GLIDE-Inspired Dynamic Phase Control Loop**  
*Input:* Active green phase (`NS_GREEN` or `EW_GREEN`), $t_{\text{el}}$, $t_{\text{rem}}$, `glide_ext_applied`  
*Output:* Adjusted remaining green $t'_{\text{rem}}$ via TraCI (`15 <= t_el + t'_rem <= 65 s`)  
1. Compute $V_{\text{act}}, H_{\text{act}}, A_{\text{act}}, V_{\text{opp}}, H_{\text{opp}}$ from TraCI step  
2. Compute bounded demand $r_{\text{need}}$ via Eq. (5)  
3. **if** $(A_{\text{act}} \ge 2 \lor V_{\text{act}} \ge 3) \land t_{\text{rem}} \le 8 \land \neg\text{glide\_ext\_applied}$ **then**  
4. $\quad$ **if** $(t_{\text{el}} + 4 \le 65) \land (H_{\text{opp}} < 8)$ **then** $t'_{\text{rem}} \leftarrow t_{\text{rem}} + 4$; flag $\leftarrow$ True  
5. **else if** $V_{\text{act}} == 0 \land t_{\text{el}} \ge 15 \land (V_{\text{opp}} > 0 \lor H_{\text{opp}} > 0) \land t_{\text{rem}} > 2$ **then**  
6. $\quad$ Set $t'_{\text{rem}} \leftarrow 2$ (gap-out termination)  
7. **else if** $H_{\text{opp}} \ge 5 \land t_{\text{el}} \ge 15 \land t_{\text{rem}} > 6$ **then**  
8. $\quad$ Set $t'_{\text{rem}} \leftarrow \max(3, \min(t_{\text{rem}} - 4, \max(4, 16 - 2 H_{\text{opp}})))$ (truncation)  
9. **else if** $r_{\text{need}} < t_{\text{rem}} - 2 \land t_{\text{el}} \ge 15$ **then**  
10. $\quad$ Set $t'_{\text{rem}} \leftarrow \min(t_{\text{rem}} - 1, \max(r_{\text{need}}, t_{\text{rem}} - 5))$ (recalculation)  
11. **if** $t'_{\text{rem}}$ updated **then** call `traci.trafficlight.setPhaseDuration(tls_id, t'_rem)`  

---

## V. IMPLEMENTATION AND HARDWARE INTEGRATION

The software implementation pairs a Python 3 / FastAPI backend (`main.py`) streaming 1 Hz telemetry (`/ws/signals`) with a React 18 / Tailwind CSS / Recharts / React-Three-Fiber operator dashboard ("Cyber-Command 2.0"). Stage 3 synchronized MQTT topics between `HardwareMQTTClient` (`mqtt_client.py`) and ESP32 Dev Module firmware (`esp32_traffic_controller.ino`) via Mosquitto (`:1883`), as depicted in Fig. 3.

![Fig. 3. Synchronized MQTT messaging and ESP32 failsafe target architecture across Mosquitto (`:1883`) showing software RTT computation logic and unverified physical hardware boundary.](figures/fig3_mqtt_esp32_bridge.png)  
*Fig. 3. Synchronized MQTT messaging and ESP32 failsafe target architecture across Mosquitto (`:1883`) showing software RTT computation logic and unverified physical hardware boundary.*

Key protocol behavior and hardware verification status:
- *Single Authoritative Topic & Deduplication:* Phase changes and 4.0 s keepalives publish at QoS 1 on `traffic/signals/control` (normalizing `WE_GREEN` to `EW_GREEN`) with a sequential `command_id` (`CMD-YYYYMMDD-HHMMSS-NNNNN`). The ESP32 sketch ignores duplicate executions of the same `command_id` while still replying with an acknowledgement.
- *Command Correlation & Software RTT Computation Logic:* `HardwareMQTTClient` stores dispatch timestamps via `time.perf_counter()` in a thread-safe pending dictionary keyed by `command_id`. When a matching reply arrives on `traffic/esp32/ack`, the backend computes $\text{RTT} = (t_{\text{ack}} - t_{\text{tx}}) \times 1000\text{ ms}$ (replacing earlier hardcoded latency values), while unacknowledged messages time out cleanly via `ack_timeout_count` instead of faking replies.
- *Firmware GPIO Target & 15 s Watchdog Implementation:* `esp32_traffic_controller.ino` maps 12 pins—North `(25, 26, 27)`, South `(32, 33, 14)`, East `(13, 23, 22)`, West `(21, 19, 18)` for R/Y/G—and checks `digitalRead()` interlocks (`g+y+r == 1` per arm; `¬(NS_G ∧ EW_G)`). Heartbeats every 2.0 s and an LWT `OFFLINE` status use `traffic/system/heartbeat`. After `15000 ms` without a command, a non-blocking watchdog clears any active green through a `3000 ms` yellow phase before holding `ALL_RED`.

*Hardware Validation Scope:* Unit tests (`backend/app/tests/`, 13 modules) and live Mosquitto broker checks (`verify_stage3_mosquitto.py`) verified single-topic deduplication, unique `command_id` sequencing across six phases, clean timeout tracking (`ack_timeouts >= 6` with `acks_received == 0` and `latest_rtt_ms == None`), and the removal of mock Wi-Fi RSSI fields. **Physical ESP32 actuation, live acknowledgement reception from wired microcontroller hardware, bench watchdog switching, and empirical physical hardware RTT measurements remain NOT VERIFIED until physical bench testing is carried out.**

---

## VI. RESULT AND EVALUATION

### A. Experimental Setup and Integrity Audit
All simulations ran deterministically in Eclipse SUMO 1.27.1 on `junction_4way_sem5.net.xml` (two 189.60 m lanes per approach, 13.89 m/s speed limit, 1.0 s steps) using three passenger-car demand profiles (`scenario_generator.py`): `balanced` (2,400 trips, 0–3600 s, uniform 25%), `unequal` (2,400 trips, 75% NS arterial [37.5% N / 37.5% S] and 25% EW cross street [12.5% E / 12.5% W]), and `peak_surge` (2,600 trips: 0–900 s warm-up at 0.5 veh/s uniform; 900–2100 s surge at 1.25 veh/s weighted 35% N, 30% S, 20% E, 15% W; 2100–3600 s recovery at ~0.433 veh/s uniform).

Pilot seeds `[42, 43]` were kept outside the evaluation dataset. Ten new paired seeds (`101, 202, 303, 404, 505, 606, 707, 808, 909, 1010`) were run across all three controllers (`fixed_time` 35 s/35 s, the Webster-based constrained static baseline `webster_fixed`, and `adaptive_4agent`), totaling 90 runs (540 output files; 2,684.6 s runtime). Each of the 30 `(scenario, seed)` triplets shared identical network and route SHA-256 hashes and finished with 100% completed trips (`final_running == 0`), `conflict_green_steps == 0`, exact 3.0 s yellow and 2.0 s all-red transitions, zero teleports, and zero SUMO `summary.xml` collisions.

*Collision-Check Scope:* Saved `<sumoConfiguration>` logs from all 90 runs show SUMO used `collision.action = "teleport"`, `ignore-accidents = false`, `collision.mingap-factor = -1`, and **`collision.check-junctions = false`**. As a result, edge/lane longitudinal collisions were checked and measured at zero, whereas **internal intersection-box collisions remain NOT VERIFIED**.

### B. Complete-Trip Performance and Statistical Audit
Figure 4 and Table I report the 18 primary complete-trip (`tripinfo.xml`) comparisons across 10 seeds (`df = 9`), listing mean differences, 95% confidence intervals, `t`-statistics, Cohen's `d_z`, raw two-sided `t`-test `p`-values, **Holm-18** adjusted `p`-values [13] copied directly from `task3_full_60test_correction_verification.csv`, and exact two-sided Wilcoxon signed-rank `p`-values [14] ($2^{10} = 1024$ permutations; floor `p = 0.001953`). Because `final_eval_paired_statistics.csv` stores unadjusted `p_value`s only, both the 18-test primary tripinfo family (`15/18` significant) and the full 60-test audit family (`53/60` significant across trip, step, and approach metrics) were cross-checked in `task3_full_60test_correction_verification.csv` within `0.0005` rounding.

![Fig. 4. Complete-trip waiting time (left) and travel time (right) means ± 1 SD across scenarios and controllers (`n = 10` paired seeds).](figures/fig4_tripinfo_comparison.png)  
*Fig. 4. Complete-trip waiting time (left) and travel time (right) means ± 1 SD across scenarios and controllers (`n = 10` paired seeds).*

**TABLE I**  
**PAIRED STATISTICAL COMPARISON OF `adaptive_4agent` VS. STATIC BASELINES (`n = 10`, `df = 9`; `Holm-18` FROM SUPPLEMENTARY AUDIT RECORD)**

| Scenario | Baseline (`B`) | Metric | Mean: `B` → `Adapt` | Diff (% Chg) | 95% CI of Diff | $t$ ($d_z$) | Raw $p$ | `Holm-18` $p$ | Wilcoxon $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `balanced` | `fixed_time` | Wait (s) | 15.186 → **12.231** | -2.955 (-19.46%) | [-3.230, -2.680] | -24.31 (-7.69) | <1e-6 | <1e-6 | 0.00195 |
| `balanced` | `fixed_time` | Loss (s) | 25.149 → **21.972** | -3.177 (-12.63%) | [-3.587, -2.767] | -17.53 (-5.54) | <1e-6 | <1e-6 | 0.00195 |
| `balanced` | `fixed_time` | Travel (s) | 54.476 → **51.300** | -3.176 (-5.83%) | [-3.584, -2.768] | -17.62 (-5.57) | <1e-6 | <1e-6 | 0.00195 |
| `balanced` | `webster` | Wait (s) | 12.719 → 12.231 | -0.489 (-3.84%) | [-1.041, +0.063] | -2.00 (-0.63) | **0.0762 NS** | **0.2287 NS** | **0.1309 NS** |
| `balanced` | `webster` | Loss (s) | 23.520 → **21.972** | -1.548 (-6.58%) | [-2.460, -0.635] | -3.84 (-1.21) | 0.00398 | 0.01992 | 0.00195 |
| `balanced` | `webster` | Travel (s) | 52.846 → **51.300** | -1.546 (-2.93%) | [-2.458, -0.633] | -3.83 (-1.21) | 0.00401 | 0.01992 | 0.00195 |
| `unequal` | `fixed_time` | Wait (s) | 59.333 → **17.070** | -42.263 (-71.23%) | [-44.271, -40.255] | -47.61 (-15.06) | <1e-6 | <1e-6 | 0.00195 |
| `unequal` | `fixed_time` | Loss (s) | 91.162 → **30.833** | -60.329 (-66.18%) | [-63.699, -56.958] | -40.49 (-12.80) | <1e-6 | <1e-6 | 0.00195 |
| `unequal` | `fixed_time` | Travel (s) | 120.497 → **60.169** | -60.328 (-50.07%) | [-63.703, -56.953] | -40.43 (-12.79) | <1e-6 | <1e-6 | 0.00195 |
| `unequal` | `webster` | Wait (s) | **11.741** → 17.070 | +5.329 (+45.39%) | [+4.320, +6.338] | +11.95 (+3.78) | 1.0e-6 | 9.0e-6 | 0.00195 |
| `unequal` | `webster` | Loss (s) | **21.702** → 30.833 | +9.131 (+42.08%) | [+7.240, +11.023] | +10.92 (+3.45) | 2.0e-6 | 1.7e-5 | 0.00195 |
| `unequal` | `webster` | Travel (s) | **51.035** → 60.169 | +9.133 (+17.90%) | [+7.240, +11.027] | +10.91 (+3.45) | 2.0e-6 | 1.7e-5 | 0.00195 |
| `peak_surge` | `fixed_time` | Wait (s) | 60.737 → **52.654** | -8.083 (-13.31%) | [-9.522, -6.644] | -12.71 (-4.02) | <1e-6 | 6.0e-6 | 0.00195 |
| `peak_surge` | `fixed_time` | Loss (s) | 92.629 → 91.048 | -1.581 (-1.71%) | [-3.703, +0.541] | -1.69 (-0.53) | **0.1263 NS** | **0.2512 NS** | **0.1055 NS** |
| `peak_surge` | `fixed_time` | Travel (s) | 121.957 → 120.372 | -1.584 (-1.30%) | [-3.707, +0.538] | -1.69 (-0.53) | **0.1256 NS** | **0.2512 NS** | **0.1055 NS** |
| `peak_surge` | `webster` | Wait (s) | 56.426 → **52.654** | -3.772 (-6.68%) | [-5.738, -1.805] | -4.34 (-1.37) | 0.00188 | 0.01130 | 0.00195 |
| `peak_surge` | `webster` | Loss (s) | 102.077 → **91.048** | -11.029 (-10.80%) | [-14.120, -7.938] | -8.07 (-2.55) | 2.1e-5 | 0.00017 | 0.00195 |
| `peak_surge` | `webster` | Travel (s) | 131.401 → **120.372** | -11.029 (-8.39%) | [-14.119, -7.939] | -8.07 (-2.55) | 2.1e-5 | 0.00017 | 0.00195 |

Compared with the uncalibrated 35 s/35 s timer (`fixed_time`), `adaptive_4agent` cuts trip wait sharply (-19.46%, -71.23%, and -13.31%, winning `10/10` seeds) as well as full-run queue proxy (-19.83%, -67.17%, and -8.12%); only `peak_surge` time loss (-1.71%, Holm-18 $p = 0.2512$) and travel time (-1.30%, Holm-18 $p = 0.2512$) miss significance (`8/10` seeds). Against the Webster-based constrained static baseline, `adaptive_4agent` wins on every primary metric during non-stationary `peak_surge` flow (`10/10` seeds, Holm-18 $p \le 0.01130$), trims `balanced` time loss (-6.58%) and travel time (-2.93%, Holm-18 $p = 0.01992$) with nearly flat wait (-3.84%, Holm-18 $p = 0.2287$), and falls behind across all 10 seeds under stationary `unequal` traffic (+45.39% wait, Holm-18 $p = 0.000009$).

### C. Supplementary Common-Window `[0, 3600) s` Robustness Analysis
Restricting `traffic_eval_step.csv` to the shared active-demand window `0 <= sim_time_s < 3600` (`3,599` steps per run) avoids tail-drainage bias (`3,650–4,447 s`) and confirms the same ranking across 36 supplementary tests (`34/36` significant under Holm-36; `35/36` under exact Wilcoxon $p < 0.05$; Table II and Fig. 5). In `peak_surge`, `adaptive_4agent` lowers the `[0, 3600) s` queue proxy below `webster_fixed` by -6.29% (`-18.687 m`, `10/10` seeds, Holm-36 $p = 0.018508$, Wilcoxon $p = 0.001953$). Under `unequal` flow, Fig. 5 (right) shows adaptive control trims minor E/W waiting (-24.00% / -16.97%, Holm-36 $p \le 0.000952$) at the cost of higher N/S arterial wait (+74.48% / +68.01%, Holm-36 $p < 10^{-6}$).

![Fig. 5. Supplementary common-window `[0, 3600) s` halted-vehicle queue proxy (left) and `unequal` per-approach active waiting times (right).](figures/fig5_common_window_metrics.png)  
*Fig. 5. Supplementary common-window `[0, 3600) s` halted-vehicle queue proxy (left) and `unequal` per-approach active waiting times (right).*

**TABLE II**  
**SUPPLEMENTARY COMMON-WINDOW `[0, 3600) s` SUMMARY & PAIRED QUEUE COMPARISONS (`n = 10` SEEDS)**

| Scenario | Controller | Queue Proxy (m) | Speed (km/h) | N / S Wait (s) | E / W Wait (s) | Adapt vs `fixed_time` Q | Adapt vs `webster` Q |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `balanced` | `fixed_time` | 72.816 ± 1.990 | 25.965 ± 0.264 | 4.11 / 4.03 | 4.15 / 4.03 | — | — |
| `balanced` | `webster` | 60.764 ± 4.590 | 26.969 ± 0.679 | 2.34 / 2.31 | 2.30 / 2.34 | — | — |
| `balanced` | `adaptive` | **58.300 ± 2.772** | **27.640 ± 0.463** | 2.84 / 2.73 | 2.83 / 2.76 | -19.94% (Holm-36 $<10^{-6}$) | -4.06% (**0.0721 NS**) |
| `unequal` | `fixed_time` | 265.478 ± 11.718 | 12.654 ± 0.472 | 8.56 / 8.68 | 3.32 / 3.47 | — | — |
| `unequal` | `webster` | **55.002 ± 3.911** | **28.299 ± 0.752** | 1.77 / 1.78 | 5.01 / 4.82 | — | — |
| `unequal` | `adaptive` | 80.867 ± 9.540 | 24.417 ± 1.322 | 3.09 / 2.99 | 3.81 / 4.00 | -69.54% (Holm-36 $<10^{-6}$) | +47.03% (Holm-36 $1.4\cdot10^{-5}$) |
| `peak_surge` | `fixed_time` | 310.902 ± 6.839 | 15.393 ± 0.158 | 7.99 / 8.12 | 4.74 / 4.62 | — | — |
| `peak_surge` | `webster` | 296.897 ± 14.625 | 15.872 ± 0.295 | 3.21 / 3.24 | 4.15 / 3.82 | — | — |
| `peak_surge` | `adaptive` | **278.210 ± 10.693** | **16.243 ± 0.170** | 4.48 / 4.59 | 3.60 / 3.46 | -10.52% (Holm-36 $3.2\cdot10^{-5}$) | **-6.29%** (Holm-36 0.0185) |

### D. Phase Allocation Dynamics and Time-Series Behavior
Fig. 6 traces both behaviors through realized green durations (top) and the `peak_surge` seed-101 rolling queue curve (bottom). Under `balanced` traffic, `adaptive_4agent` averages `22.21 s NS` and `21.97 s EW` (`404.0` phase switches per run), sparing drivers the extra stop-start lost time of the constrained Webster 40 s cycle (`15 s / 15 s`, `549.5` switches). Under `unequal` demand, however, side-street queues trigger adaptive EW extensions to `19.90 s` (`34.58 s / 19.90 s`, `1.74:1`) compared with the Webster-based constrained static split of `35.00 s / 15.00 s` (`2.33:1`), holding back the 75% NS major flow. During the `peak_surge` rush wave (900–2100 s), adaptive control lengthens both greens dynamically (`25.13 s / 21.08 s`) and empties the 2,600-vehicle queue sooner (`3,808.9 s` mean clearance vs. `3,861.7 s` for Webster and `4,041.9 s` for `fixed_time`).

![Fig. 6. Realized adaptive green phase distributions (top) and 30 s rolling queue proxy trajectory for `peak_surge` seed 101 (bottom).](figures/fig6_phase_greens_and_timeseries.png)  
*Fig. 6. Realized adaptive green phase distributions (top) and 30 s rolling queue proxy trajectory for `peak_surge` seed 101 (bottom).*

---

## VII. CONCLUSION AND FUTURE WORKS

We evaluated a deterministic, rule-based four-agent traffic signal controller built on SUMO 1.27.1 / TraCI, GLIDE dynamic phase timing (`15 <= green <= 65 s`), and a Mosquitto MQTT software bridge targeting ESP32 hardware. Across 90 paired runs with zero teleports and complete vehicle conservation, adaptive control lowered complete-trip waiting times by 19.46% (`balanced`), 71.23% (`unequal`), and 13.31% (`peak_surge`) compared with an uncalibrated 35 s/35 s fixed-time plan (Holm-18 $p \le 0.000006$). Against the **Webster-based constrained static baseline**, adaptive timing yielded clear gains during non-stationary `peak_surge` demand (-6.68% wait, -10.80% time loss, -8.39% travel time across all 10 seeds) and cut `balanced` time loss (-6.58%). Under stationary `unequal` flow, however, the Webster-based constrained static baseline outperformed adaptive control across all 10 seeds (+45.39% adaptive wait) because reactive side-street green extensions pulled time away from the busy north–south arterial.

Several practical limitations remain open: (1) physical ESP32 output switching, live microcontroller ACKs, bench watchdog recovery, and empirical physical hardware RTT are **NOT VERIFIED**, as current tests covered only backend `command_id` tracking, software RTT computation logic, deduplication, and timeouts over Mosquitto; (2) internal intersection-box collisions are **NOT VERIFIED** because `collision.check-junctions` was `false`; (3) queue lengths reflect halted-car spatial spacing ($7.5\text{ m}$ per halted vehicle) rather than inductive loop detectors; and (4) Webster calibration assumed $f_{\text{LT}} = 0.85$ and 1 h average `peak_surge` demand.

Next steps will focus on four upgrades: (1) wiring a physical ESP32 bench rig with 12 LEDs to measure actual Wi-Fi/MQTT RTT and watchdog transitions; (2) turning on `--collision.check-junctions true` alongside an Agent 5 safety check; (3) adding arterial-ratio memory inside Agent 3 so heavy main-road flows retain priority under steady imbalance; and (4) modeling mixed Indian vehicle classes and multi-junction coordination.

*(Post-Study Semester 6 Software Extension Note: Subsequent software engineering work completed the mixed Indian 4/6-lane SUMO networks (`--collision.check-junctions true`), 1 Hz CSV datasets (`W1–W8`), and live integration of `TrafficSafetyAgent` (`agent-5`) into `DataFlowPipeline` via Stage A Shadow Audit and Stage B Hard Gate Enforcement (`87/87` unit/integration tests pass; stopping model assumes $t_r = 1.0\text{ s}$, $a = 3.5\text{ m/s}^2$, non-certified; standby camera feeds fail-safe to `NOT_VERIFIABLE`). All empirical tables in Sections V–VI above strictly report the paired 90-run Semester 5 four-agent study; physical ESP32 GPIO wiring, live hardware ACKs, and physical RTT validation remain **PENDING VALIDATION**.)*

---

## ACKNOWLEDGMENT

The authors thank the Department of Computer Networking, PSG Polytechnic College, Coimbatore, for laboratory access, computing resources, and support during this diploma project.

---

## REFERENCES

[1] M. Papageorgiou, C. Diakaki, V. Dinopoulou, A. Kotsialos, and Y. Wang, "Review of road traffic control strategies," *Proc. IEEE*, vol. 91, no. 12, pp. 2043–2067, Dec. 2003, doi: 10.1109/JPROC.2003.819610.

[2] F. V. Webster, "Traffic signal settings," Road Research Laboratory, London, U.K., Road Research Tech. Paper No. 39, 1958.

[3] A. G. Sims and K. W. Dobinson, "The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits," *IEEE Trans. Veh. Technol.*, vol. 29, no. 2, pp. 130–137, May 1980, doi: 10.1109/T-VT.1980.23833.

[4] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, "SCOOT — a traffic responsive method of coordinating signals," Transport and Road Research Laboratory, Crowthorne, U.K., TRRL Lab. Report LR 1014, 1981.

[5] C. K. Keong, "The GLIDE system — Singapore's urban traffic control system," *Transport Reviews*, vol. 13, no. 4, pp. 295–305, 1993, doi: 10.1080/01441649308716854.

[6] A. L. C. Bazzan, "Opportunities for multiagent systems and multiagent reinforcement learning in traffic control," *Autonomous Agents and Multi-Agent Systems*, vol. 18, no. 3, pp. 342–375, 2009, doi: 10.1007/s10458-008-9062-9.

[7] M. Wooldridge, *An Introduction to MultiAgent Systems*, 2nd ed. Chichester, U.K.: Wiley, 2009, ISBN: 978-0-470-51946-2.

[8] P. Koonce, L. Rodegerdts, K. Lee, S. Quayle, S. Beaird, C. Braud, J. Bonneson, P. Tarnoff, and T. Urbanik, *Traffic Signal Timing Manual*, Federal Highway Administration, Washington, DC, Rep. FHWA-HOP-08-024, Jun. 2008.

[9] R. Zitouni, J. Petit, A. Djoudi, and L. George, "IoT-based urban traffic-light control: Modelling, prototyping and evaluation of MQTT protocol," in *Proc. Int. Conf. Internet of Things (iThings) and IEEE GreenCom/CPSCom/SmartData*, pp. 182–189, 2019, doi: 10.1109/iThings/GreenCom/CPSCom/SmartData.2019.00051.

[10] A. Banks and R. Gupta, Eds., *MQTT Version 3.1.1*, OASIS Standard, Oct. 2014.

[11] P. A. López, M. Behrisch, L. Bieker-Walz, J. Erdmann, Y.-P. Flötteröd, R. Hilbrich, L. Lücken, J. Rummel, P. Wagner, and E. Wießner, "Microscopic traffic simulation using SUMO," in *Proc. 21st IEEE Int. Conf. Intelligent Transportation Systems (ITSC)*, pp. 2575–2582, 2018, doi: 10.1109/ITSC.2018.8569938.

[12] A. Wegener, M. Piórkowski, M. Raya, H. Hellbrück, S. Fischer, and J.-P. Hubaux, "TraCI: An interface for coupling road traffic and network simulators," in *Proc. 11th Communications and Networking Simulation Symp. (CNS '08)*, pp. 155–163, 2008, doi: 10.1145/1400713.1400740.

[13] S. Holm, "A simple sequentially rejective multiple test procedure," *Scandinavian Journal of Statistics*, vol. 6, no. 2, pp. 65–70, 1979, doi: 10.2307/4615733.

[14] F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bulletin*, vol. 1, no. 6, pp. 80–83, Dec. 1945, doi: 10.2307/3001968.

[15] P. Varaiya, "Max pressure control of a network of signalized intersections," *Transportation Research Part C: Emerging Technologies*, vol. 36, pp. 177–195, Nov. 2013, doi: 10.1016/j.trc.2013.08.014.

[16] K.-L. A. Yau, J. Qadir, H. L. Khoo, M. H. Ling, and P. Komisarczuk, "A survey on reinforcement learning models and algorithms for traffic signal control," *ACM Computing Surveys*, vol. 50, no. 3, art. 34, pp. 1–38, Jun. 2017, doi: 10.1145/3068287.

[17] T. Chu, J. Wang, L. Codecà, and Z. Li, "Multi-agent deep reinforcement learning for large-scale traffic signal control," *IEEE Trans. Intell. Transp. Syst.*, vol. 21, no. 3, pp. 1086–1095, Mar. 2020, doi: 10.1109/TITS.2019.2901791.

[18] H. Wei, G. Zheng, V. Gayah, and Z. Li, "Recent advances in reinforcement learning for traffic signal control: A survey of models and evaluation," *ACM SIGKDD Explorations Newsletter*, vol. 22, no. 2, pp. 12–18, Dec. 2020, doi: 10.1145/3447556.3447565.

[19] M. Noaeen, A. Naik, L. Goodman, J. Crebo, T. Abrar, Z. S. H. Abad, A. L. C. Bazzan, and B. Far, "Reinforcement learning in urban network traffic signal control: A systematic literature review," *Expert Systems with Applications*, vol. 199, art. 116830, Aug. 2022, doi: 10.1016/j.eswa.2022.116830.
