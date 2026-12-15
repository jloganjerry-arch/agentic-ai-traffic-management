"""
Chapter 4 Page Builders: IMPLEMENTATION AND HARDWARE-SOFTWARE INTEGRATION (Pages 34 to 44 - Exactly 11 Pages)
PSG Polytechnic College - Diploma in Computer Networking
"""

import os
from reportlab.lib import colors
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image

ASSETS_DIR = r"c:\Traffic Project\report_assets"

def build_page_34(styles):
    """Page 34: Chapter 4 Heading, Intro, Section 4.1, Table 4.1"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("CHAPTER 4", styles['ChapterNum']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("IMPLEMENTATION AND HARDWARE-SOFTWARE INTEGRATION", styles['ChapterTitle']))
    elements.append(Spacer(1, 10))
    
    intro_p = (
        "This chapter documents the step-by-step engineering implementation of the intelligent traffic management platform. "
        "It details the software development environment, the microscopic simulation network generation, the asynchronous FastAPI "
        "backend architecture, the algorithmic implementation of the five cognitive agents, the MQTT and WebSocket network pipelines, "
        "the physical ESP32 microcontroller firmware and circuit construction, and the React Cyber-Command 2.0 dashboard."
    )
    elements.append(Paragraph(intro_p, styles['ChapterIntro']))
    elements.append(Spacer(1, 8))
    
    elements.append(Paragraph("4.1 DEVELOPMENT ENVIRONMENT AND TECHNOLOGY STACK", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p1 = (
        "The project integrates an industrial-grade open-source technology stack bridging backend services, micro-simulation engines, "
        "embedded firmware, and modern web applications. Table 4.1 outlines the primary hardware and software specifications."
    )
    elements.append(Paragraph(p1, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 4.1
    elements.append(Paragraph("Table 4.1: Hardware and Software Technology Stack Specifications", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Component Layer</b>", styles['TableHead']), Paragraph("<b>Technology / Framework</b>", styles['TableHead']), Paragraph("<b>Version</b>", styles['TableHead']), Paragraph("<b>Operational Role in System</b>", styles['TableHead'])],
        [Paragraph("<b>Backend Server</b>", styles['TableCellBold']), Paragraph("Python / FastAPI / Uvicorn", styles['TableCell']), Paragraph("3.10+ / 0.110+", styles['TableCell']), Paragraph("Asynchronous REST API, WebSocket server, MAS pipeline", styles['TableCell'])],
        [Paragraph("<b>Data Validation</b>", styles['TableCellBold']), Paragraph("Pydantic v2", styles['TableCell']), Paragraph("2.6+", styles['TableCell']), Paragraph("Strongly-typed data contracts and schema validation", styles['TableCell'])],
        [Paragraph("<b>Traffic Simulation</b>", styles['TableCellBold']), Paragraph("Eclipse SUMO / TraCI", styles['TableCell']), Paragraph("1.18.0", styles['TableCell']), Paragraph("Microscopic multi-lane traffic simulation bench", styles['TableCell'])],
        [Paragraph("<b>IoT Message Broker</b>", styles['TableCellBold']), Paragraph("Eclipse Mosquitto", styles['TableCell']), Paragraph("2.0.18", styles['TableCell']), Paragraph("Local LAN MQTT broker (QoS 1, TCP Port 1883)", styles['TableCell'])],
        [Paragraph("<b>Edge Microcontroller</b>", styles['TableCellBold']), Paragraph("ESP32 Dev Module (NodeMCU)", styles['TableCell']), Paragraph("ESP-WROOM-32", styles['TableCell']), Paragraph("Hardware 12-LED signal driving, Wi-Fi MQTT client", styles['TableCell'])],
        [Paragraph("<b>Microcontroller C++</b>", styles['TableCellBold']), Paragraph("Arduino IDE / PubSubClient", styles['TableCell']), Paragraph("2.3+ / 2.8+", styles['TableCell']), Paragraph("Non-blocking firmware state machine with watchdog", styles['TableCell'])],
        [Paragraph("<b>Tactical Dashboard</b>", styles['TableCellBold']), Paragraph("React 18 / Vite / TailwindCSS", styles['TableCell']), Paragraph("18.2 / 5.1", styles['TableCell']), Paragraph("Cyber-Command 2.0 telemetry cockpit, HTML5 Canvas", styles['TableCell'])]
    ]
    t41 = Table(t_data, colWidths=[95, 120, 75, 140], hAlign='CENTER')
    t41.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t41)
    
    elements.append(PageBreak())
    return elements

def build_page_35(styles):
    """Page 35: Section 4.2 Simulation Layer Setup (SUMO & TraCI)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("4.2 SIMULATION LAYER SETUP (SUMO & TRACI INTEGRATION)", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p2 = (
        "The simulation environment was developed using Eclipse SUMO toolchains, constructing a fully calibrated 4-way signalized "
        "intersection with dual-lane approaches representing a critical urban arterial intersection:<br/>"
        "<b>1. Road Network Geometry (<code>network.net.xml</code>):</b><br/>"
        "The network topology defines four incoming and outgoing roadway edges (North, South, East, West). Each approach extends "
        "300 meters from the intersection node, featuring two 3.5-meter standard lanes: Lane 0 (Right-turn and Through movement) and "
        "Lane 1 (Left-turn and Through movement). Junction internal conflict connections and pedestrian crosswalks were compiled using "
        "SUMO's <code>netconvert</code> tool with dedicated right-of-way priorities.<br/>"
        "<b>2. Induction Loop Sensor Layout (E1 Detectors):</b><br/>"
        "To mimic real-world municipal sensor infrastructure, multi-point inductive loop detectors (E1 format) were placed across "
        "every lane at three strategic distances from the stop line:<br/>"
        "• <i>Stop-Line Presence Loops (d = 0 to 10m):</i> Detects waiting vehicle presence and queue head discharge rates.<br/>"
        "• <i>Mid-Block Queue Loops (d = 50m):</i> Samples intermediate queue spillbacks and decelerating vehicle platoons.<br/>"
        "• <i>Advance Arrival Loops (d = 150m):</i> Measures upstream approach speeds, vehicle classification, and inflow demand bursts.<br/>"
        "<b>3. Demand Routing & Trip Generation (<code>routes.rou.xml</code>):</b><br/>"
        "Traffic demand was synthesized using <code>randomTrips.py</code> with calibrated departure frequencies. The vehicular fleet "
        "comprises 75% passenger cars (length = 4.5m, max speed = 50 km/h), 15% two-wheelers/motorcycles, 7% transit buses, 3% heavy "
        "commercial trucks, and stochastic emergency vehicles equipped with priority transponder flags."
    )
    elements.append(Paragraph(p2, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p3 = (
        "<b>4. TraCI Socket Connection Loop:</b><br/>"
        "The Python backend initializes SUMO via subprocess execution: <code>sumo -c config/intersection.sumocfg --remote-port 8813</code>. "
        "The backend establishes a persistent TCP socket via <code>traci.init(port=8813)</code>, stepping the simulation forward once every "
        "second (<code>traci.simulationStep()</code>) while extracting real-time detector outputs."
    )
    elements.append(Paragraph(p3, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_36(styles):
    """Page 36: Section 4.3 Backend System Implementation (FastAPI & Pydantic)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("4.3 BACKEND SYSTEM IMPLEMENTATION (FASTAPI & PYDANTIC)", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p4 = (
        "The backend application is implemented in Python 3.10+ utilizing the <b>FastAPI</b> asynchronous web framework. FastAPI was "
        "selected over traditional synchronous frameworks (such as Flask or Django) due to its native support for Python's <code>asyncio</code> "
        "event loop, high concurrency performance on the Uvicorn ASGI server, and seamless integration with Pydantic v2 data validation."
    )
    elements.append(Paragraph(p4, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p5 = (
        "<b>1. Asynchronous Event Pipeline Executor:</b><br/>"
        "The backend runtime centers upon <code>run_live_pipeline.py</code>, an asynchronous execution engine running a continuous 1-second "
        "control loop. Within each loop cycle, the executor executes three sequential operations:<br/>"
        "• <i>Step A (Telemetry Harvesting):</i> Interrogates the active data provider (SUMO/TraCI or simulated video feed) to acquire "
        "instantaneous vehicle telemetry.<br/>"
        "• <i>Step B (Multi-Agent Pipeline Invocation):</i> Chains Agents 1 through 5, passing validated Pydantic model instances through "
        "the reasoning pipeline.<br/>"
        "• <i>Step C (Actuation & Broadcast Dispatch):</i> Instructs the Signal Controller to update SUMO signal states, dispatches MQTT "
        "control packets to Mosquitto, and broadcasts WebSocket frames to connected tactical dashboards.<br/>"
        "<b>2. Strongly Typed Pydantic Domain Modeling:</b><br/>"
        "All data crossing microservice or agent boundaries is encapsulated inside immutable Pydantic models. Pydantic enforces strict "
        "type checking, numeric boundary constraints, and automated JSON serialization at runtime, eliminating subtle type errors that "
        "frequently plague distributed control software.<br/>"
        "<b>3. Modular Architecture:</b><br/>"
        "The codebase is cleanly partitioned into dedicated modules: <code>/agents</code> (cognitive agents), <code>/core</code> (pipeline "
        "executor, controller state machine), <code>/mqtt</code> (Mosquitto client bridge), <code>/websocket</code> (telemetry broadcaster), "
        "and <code>/api</code> (RESTful route handlers)."
    )
    elements.append(Paragraph(p5, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_37(styles):
    """Page 37: Section 4.4 Cognitive Agents (Part 1) & Table 4.2"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("4.4 COGNITIVE AGENTS IMPLEMENTATION DETAILS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p6 = (
        "Each of the five agents in the cognitive pipeline is implemented as an encapsulated Python class exposing a standardized "
        "<code>process()</code> method. Table 4.2 summarizes the primary Pydantic domain models governing inter-agent communication."
    )
    elements.append(Paragraph(p6, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 4.2
    elements.append(Paragraph("Table 4.2: Pydantic Domain Telemetry Data Models and Field Types", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Model Name</b>", styles['TableHead']), Paragraph("<b>Source Agent</b>", styles['TableHead']), Paragraph("<b>Key Attributes & Data Types</b>", styles['TableHead']), Paragraph("<b>Validation Constraints</b>", styles['TableHead'])],
        [Paragraph("<code>JunctionTrafficState</code>", styles['TableCellBold']), Paragraph("1. Monitoring", styles['TableCell']), Paragraph("approach_data: Dict[str, ApproachState]<br/>total_vehicles: int, avg_speed: float", styles['TableCell']), Paragraph("total_vehicles >= 0<br/>avg_speed >= 0.0 m/s", styles['TableCell'])],
        [Paragraph("<code>JunctionAnalysisState</code>", styles['TableCellBold']), Paragraph("2. Analysis", styles['TableCell']), Paragraph("densities: Dict[str, float]<br/>los_ratings: Dict[str, str], cri: float", styles['TableCell']), Paragraph("0.0 <= cri <= 1.0<br/>los in ['A', 'B', 'C', 'D', 'E', 'F']", styles['TableCell'])],
        [Paragraph("<code>OptimizationProposal</code>", styles['TableCellBold']), Paragraph("3. Optimization", styles['TableCell']), Paragraph("target_phase: SignalPhase<br/>proposed_green_s: float, reason: str", styles['TableCell']), Paragraph("min_green (10s) <= proposed_green <= max_green (60s)", styles['TableCell'])],
        [Paragraph("<code>SupervisorDecision</code>", styles['TableCellBold']), Paragraph("4. Supervisor", styles['TableCell']), Paragraph("approved_phase: SignalPhase<br/>allocated_green_s: float, override: bool", styles['TableCell']), Paragraph("Starvation counter check verified", styles['TableCell'])],
        [Paragraph("<code>SafetyVerdict</code>", styles['TableCellBold']), Paragraph("5. Safety Guardian", styles['TableCell']), Paragraph("verdict: SafetyStatus (CLEAR / HOLD)<br/>clearance_plan: List[PhaseStep]", styles['TableCell']), Paragraph("3.0s Yellow and 2.0s All-Red strictly appended", styles['TableCell'])]
    ]
    t42 = Table(t_data, colWidths=[110, 85, 125, 110], hAlign='CENTER')
    t42.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t42)
    elements.append(Spacer(1, 8))
    
    p7 = (
        "<b>Approach Density & Level of Service Calculation:</b><br/>"
        "The Analysis Agent computes approach density <i>k<sub>i</sub></i> (veh/km) normalized against the maximum jam density "
        "<i>k<sub>jam</sub></i> (nominally 135 veh/km/lane). The Congestion Risk Index (CRI) is formulated as a weighted sum:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>CRI = 0.50 · (Q / Q<sub>max</sub>) + 0.35 · (k / k<sub>jam</sub>) + 0.15 · (1 - v̄ / v<sub>free</sub>)</b> &nbsp;&nbsp;&nbsp;&nbsp;(4.1)<br/>"
        "Approaches exhibiting CRI ≥ 0.75 are flagged as high-risk congestion bottlenecks, prompting the optimization agent to prioritize green splits."
    )
    elements.append(Paragraph(p7, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_38(styles):
    """Page 38: Section 4.4 Cognitive Agents (Part 2) & Table 4.3"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p8 = (
        "<b>GLIDE Optimization Algorithm Implementation:</b><br/>"
        "The Signal Optimization Agent executes the GLIDE (Greedy Local Intersection Dynamic Extension) heuristic. Rather than adopting "
        "fixed cycle boundaries, GLIDE dynamically decides whether to extend the active phase or initiate a transition to the opposing "
        "approach based on instantaneous queue saturation and platoon continuity. Table 4.3 outlines the decision rules."
    )
    elements.append(Paragraph(p8, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 4.3
    elements.append(Paragraph("Table 4.3: GLIDE Optimization Agent Decision Rules and Allocation Boundaries", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Condition / Telemetry Trigger</b>", styles['TableHead']), Paragraph("<b>Heuristic Evaluation</b>", styles['TableHead']), Paragraph("<b>Action Executed by Agent 3</b>", styles['TableHead']), Paragraph("<b>Timing Boundary Enforced</b>", styles['TableHead'])],
        [Paragraph("Active approach queue Q > 5 veh and elapsed green < G<sub>max</sub>", styles['TableCellBold']), Paragraph("Platoon actively discharging at saturation flow", styles['TableCell']), Paragraph("Extend active green by Δt = +5.0s", styles['TableCell']), Paragraph("Subject to G<sub>max</sub> = 60.0s upper bound", styles['TableCell'])],
        [Paragraph("Active headway h > 3.0s (Gap-out trigger)", styles['TableCellBold']), Paragraph("Vehicle platoon dissipated; green time being wasted", styles['TableCell']), Paragraph("Terminate green; propose transition to opposing approach", styles['TableCell']), Paragraph("Subject to G<sub>min</sub> = 10.0s minimum floor", styles['TableCell'])],
        [Paragraph("Opposing starvation counter S<sub>opp</sub> ≥ 3 cycles", styles['TableCellBold']), Paragraph("Cross-street experiencing severe delay", styles['TableCell']), Paragraph("Force phase transition regardless of active flow", styles['TableCell']), Paragraph("Anti-starvation override policy", styles['TableCell'])],
        [Paragraph("Emergency preemption interrupt asserted", styles['TableCellBold']), Paragraph("First responder approaching junction", styles['TableCell']), Paragraph("Lock target approach green until cleared", styles['TableCell']), Paragraph("Standard 3s Y + 2s AR clearance guaranteed", styles['TableCell'])]
    ]
    t43 = Table(t_data, colWidths=[120, 100, 110, 100], hAlign='CENTER')
    t43.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t43)
    elements.append(Spacer(1, 8))
    
    p9 = (
        "<b>Safety Guardian Invariant Enforcement:</b><br/>"
        "The Safety Agent evaluates vehicle speeds on the approach undergoing green termination. If any vehicle is detected traveling "
        "above 45 km/h within the dilemma zone window (stopping distance <i>d<sub>stop</sub> = v · t<sub>r</sub> + v² / 2a</i> exceeds distance "
        "to stop line), the Safety Agent issues a temporary <code>HOLD_PHASE</code> command, extending green for 1.5s to allow the fast "
        "vehicle to cross cleanly before tripping the yellow clearance interval."
    )
    elements.append(Paragraph(p9, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_39(styles):
    """Page 39: Section 4.5 Networking & Protocol Implementation (Part 1: MQTT)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("4.5 NETWORKING AND PROTOCOL IMPLEMENTATION", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p10 = (
        "A central contribution of this dissertation is the practical computer networking implementation connecting the Python backend "
        "to the physical ESP32 microcontroller and the React dashboard across the campus Local Area Network (10.55.105.0/24)."
    )
    elements.append(Paragraph(p10, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p11 = (
        "<b>1. MQTT Protocol Client Implementation:</b><br/>"
        "The backend integrates the <code>paho-mqtt</code> client library, executing an asynchronous network loop in a background thread. "
        "The client configuration adheres to production IoT standards:<br/>"
        "• <i>Broker Connection:</i> Connects to Mosquitto on <code>10.55.105.115:1883</code> with a 60-second keep-alive interval.<br/>"
        "• <i>Connection Callbacks (<code>on_connect</code>):</i> Upon establishing the TCP handshake, the client automatically subscribes "
        "to feedback topics <code>traffic/esp32/ack</code> and <code>traffic/system/heartbeat</code>.<br/>"
        "• <i>Automatic Reconnection State Machine:</i> Implements exponential backoff to recover gracefully from intermittent Wi-Fi router reboots.<br/>"
        "• <i>Payload Serialization:</i> All signal control instructions published to <code>traffic/signals/control</code> are serialized "
        "into compact JSON strings containing the target phase, allocated green duration, yellow clearance, all-red clearance, and a Unix "
        "timestamp for latency tracking.<br/>"
        "• <i>QoS Level 1 Delivery Enforcement:</i> Control packets require an MQTT <code>PUBACK</code> confirmation from the ESP32. "
        "If an acknowledgment packet is not received within 150 ms, the packet is automatically retransmitted."
    )
    elements.append(Paragraph(p11, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p12 = (
        "<b>2. Execution Acknowledgment & Latency Calculation:</b><br/>"
        "When the ESP32 updates its physical GPIO pins, it immediately publishes a return acknowledgment to <code>traffic/esp32/ack</code> "
        "containing the timestamp of actuation. The backend subtracts the original dispatch timestamp from the return acknowledgment, "
        "yielding continuous real-time measurements of round-trip network latency."
    )
    elements.append(Paragraph(p12, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_40(styles):
    """Page 40: Section 4.5 Networking & Protocol Implementation (Part 2: WebSockets & Watchdog)"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p13 = (
        "<b>3. WebSocket Streaming Engine (RFC 6455):</b><br/>"
        "The WebSocket server is implemented using FastAPI's native <code>WebSocketEndpoint</code> abstraction. Key networking design "
        "features include:<br/>"
        "• <i>Non-Blocking Broadcast Queue:</i> Outgoing telemetry frames are pushed into an <code>asyncio.Queue</code>. If a connected "
        "client suffers from a slow network interface, frames are dropped gracefully to prevent server memory bloat and backpressure.<br/>"
        "• <i>Payload Compression:</i> Telemetry JSON frames are stripped of extraneous whitespace, delivering complete intersection "
        "snapshots (signal states, queue lengths, speeds, agent reasoning logs) in under 380 bytes per frame.<br/>"
        "• <i>Connection Teardown Handling:</i> When a browser tab closes, the WebSocket manager intercepts the TCP <code>CLOSE</code> "
        "frame, purging the socket from the broadcast list with zero resource leaks."
    )
    elements.append(Paragraph(p13, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p14 = (
        "<b>4. Network Watchdog and Fail-Safe Tripwire:</b><br/>"
        "In mission-critical infrastructure, network partitions must never lead to hazardous states. The platform implements a dual "
        "software-hardware watchdog mechanism:<br/>"
        "• <i>Backend Heartbeat Monitor:</i> The backend monitors the <code>traffic/system/heartbeat</code> topic. If no heartbeat is "
        "received from the ESP32 for 3.0 consecutive seconds, an alarm is posted to the tactical dashboard.<br/>"
        "• <i>ESP32 Edge Watchdog Timer:</i> The ESP32 maintains an internal timer tracking the time elapsed since the last valid MQTT "
        "packet was parsed. If this interval exceeds <b>200 ms</b> during normal operation or if the Wi-Fi connection drops entirely, "
        "the microcontroller immediately halts normal execution and trips into a <b>Fail-Safe Emergency Mode</b>: driving all four yellow "
        "LEDs in a synchronous 1 Hz flashing pattern. This physical safeguard guarantees that even complete server collapse leaves "
        "the physical intersection in a safe, caution-alerting state."
    )
    elements.append(Paragraph(p14, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_41(styles):
    """Page 41: Section 4.6 Physical Hardware Prototype (Part 1) & Fig 4.1"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("4.6 PHYSICAL HARDWARE PROTOTYPE CONSTRUCTION (ESP32)", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p15 = (
        "To validate the theoretical multi-agent pipeline against real physical hardware, a functional desktop traffic light intersection "
        "prototype was designed and constructed. The physical model represents a standard 4-way intersection layout mounted on a 40cm x 40cm "
        "acrylic mounting plate with clearly marked directional corridors."
    )
    elements.append(Paragraph(p15, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 4.1
    fig_path = os.path.join(ASSETS_DIR, "fig_4_1_esp32_circuit_schematic.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=185))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 4.1: Hardware Pinout Schematic: ESP32 GPIO Actuation to 12-LED Physical Junction Model", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p16 = (
        "As detailed in Fig. 4.1, the prototype utilizes an <b>ESP32 Dev Module</b> powered via a 5V USB interface. Twelve discrete 5mm "
        "diffused LEDs (4 Red, 4 Yellow, 4 Green) are arranged into four vertical 3-aspect traffic light signal heads. Each LED anode "
        "connects to a dedicated ESP32 GPIO pin through a 220 Ω carbon-film resistor, while all cathodes terminate on a common ground rail."
    )
    elements.append(Paragraph(p16, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_42(styles):
    """Page 42: Section 4.6 Physical Hardware Prototype (Part 2: Firmware)"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p17 = (
        "<b>ESP32 Firmware Architecture (Arduino C++):</b><br/>"
        "The firmware is developed in Arduino C++ utilizing the <code>WiFi.h</code> and <code>PubSubClient.h</code> libraries. In embedded "
        "network engineering, utilizing blocking functions like <code>delay()</code> is strictly prohibited because pausing CPU execution "
        "starves the network stack, causing TCP buffer overruns and dropped MQTT packets. The firmware implements a completely non-blocking "
        "finite state machine based on the hardware timer function <code>millis()</code>:<br/>"
        "• <b>Non-Blocking Polling Loop:</b> The primary <code>loop()</code> function continuously invokes <code>mqttClient.loop()</code> "
        "to service incoming network packets in sub-millisecond intervals.<br/>"
        "• <b>MQTT Inbound Dispatcher (<code>mqttCallback</code>):</b> When a message arrives on <code>traffic/signals/control</code>, "
        "the payload is parsed using a compact JSON parser. The target phase is verified against conflict rules before GPIO registers "
        "are updated via direct <code>digitalWrite()</code> instructions.<br/>"
        "• <b>Clearance Interval State Sequencing:</b> When transitioning from North-South Green to East-West Green, the firmware does not "
        "rely on the server for timing. It autonomously latches into <b>Yellow State</b> (illuminating GPIO 26 & 33) for exactly 3,000 ms, "
        "transitions to <b>All-Red State</b> (illuminating GPIO 25, 32, 13, 21) for exactly 2,000 ms, and only then illuminates East-West "
        "Green (GPIO 22 & 18).<br/>"
        "• <b>Heartbeat Broadcaster:</b> Every 1,000 ms, the firmware compiles and publishes an MQTT heartbeat telemetry packet on "
        "<code>traffic/system/heartbeat</code> containing chip uptime, free heap memory, and Wi-Fi signal strength (RSSI in dBm)."
    )
    elements.append(Paragraph(p17, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p18 = (
        "<b>Wi-Fi Reconnection Logic:</b> If Wi-Fi link drops, an asynchronous reconnection routine attempts reconnection every 500 ms "
        "without freezing LED display cycling."
    )
    elements.append(Paragraph(p18, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_43(styles):
    """Page 43: Section 4.7 Tactical Operator Dashboard (Part 1) & Fig 4.2"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("4.7 CYBER-COMMAND 2.0 TACTICAL OPERATOR DASHBOARD", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p19 = (
        "To provide human transportation operators with state-of-the-art situational awareness, the project features a web-based "
        "monitoring and control interface designated <b>Cyber-Command 2.0</b>. Built using React 18, Vite, and Tailwind CSS, the dashboard "
        "renders live telemetry streamed over WebSockets without requiring page refreshes."
    )
    elements.append(Paragraph(p19, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 4.2
    fig_path = os.path.join(ASSETS_DIR, "fig_4_2_sumo_canvas.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=185))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 4.2: Eclipse SUMO Microscopic Simulation Network and Real-Time TraCI Vehicle Telemetry", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p20 = (
        "As shown in Fig. 4.2, the dashboard incorporates an interactive <b>HTML5 Canvas 2D</b> rendering engine that mirrors vehicle "
        "positions, queue accumulations, and active signal phases extracted directly from Eclipse SUMO via TraCI at 20 frames per second. "
        "Vehicles are color-coded by velocity, allowing operators to spot impending queue spillbacks instantly."
    )
    elements.append(Paragraph(p20, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_44(styles):
    """Page 44: Section 4.7 Tactical Operator Dashboard (Part 2) & Fig 4.3"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p21 = (
        "In addition to real-time spatial visualization, the Cyber-Command 2.0 interface provides deep transparency into the cognitive "
        "reasoning of the multi-agent pipeline and edge hardware status. Fig. 4.3 illustrates the tactical cockpit layout."
    )
    elements.append(Paragraph(p21, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 4.3
    fig_path = os.path.join(ASSETS_DIR, "fig_4_3_agent_brain.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=185))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 4.3: Cyber-Command 2.0 Tactical Operator Cockpit: Agent Reasoning Stream and HUD Analytics", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p22 = (
        "<b>Key Tactical Cockpit Subsystems:</b><br/>"
        "• <b>Live Multi-Agent Reasoning Feed:</b> A terminal-style scrolling window displaying natural-language reasoning output from "
        "Agents 1 through 5, explaining exact algorithmic split decisions, queue clearing progress, and safety clearance audits.<br/>"
        "• <b>Key Performance Indicator (KPI) Banners:</b> Live metrics displaying cumulative throughput (veh/hr), average intersection "
        "delay (seconds/vehicle), current Level of Service (LOS A–F), and network round-trip MQTT latency (ms).<br/>"
        "• <b>Emergency Preemption Controls:</b> A prominent 1-Click emergency override module allowing operators to lock green wave "
        "corridors for incoming ambulances with automated clearance gating."
    )
    elements.append(Paragraph(p22, styles['Body']))
    
    elements.append(PageBreak())
    return elements
