"""
Chapter 3 Page Builders: SYSTEM ARCHITECTURE AND DESIGN METHODOLOGY (Pages 23 to 33 - Exactly 11 Pages)
PSG Polytechnic College - Diploma in Computer Networking
"""

import os
from reportlab.lib import colors
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image

ASSETS_DIR = r"c:\Traffic Project\report_assets"

def build_page_23(styles):
    """Page 23: Chapter 3 Heading, Intro, Section 3.1, Fig 3.1"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("CHAPTER 3", styles['ChapterNum']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("SYSTEM ARCHITECTURE AND DESIGN METHODOLOGY", styles['ChapterTitle']))
    elements.append(Spacer(1, 10))
    
    intro_p = (
        "This chapter articulates the comprehensive system architecture, multi-agent cognitive pipeline, and computer networking "
        "framework of the proposed intelligent traffic control platform. It details the modular design of the five collaborative "
        "agents, the deterministic safety state machine, the emergency vehicle preemption workflow, the campus IoT network topology, "
        "the MQTT publish/subscribe schema, the WebSocket telemetry streaming engine, and the ESP32 hardware GPIO actuation schematics."
    )
    elements.append(Paragraph(intro_p, styles['ChapterIntro']))
    elements.append(Spacer(1, 8))
    
    elements.append(Paragraph("3.1 OVERALL SYSTEM ARCHITECTURAL BLUEPRINT", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p1 = (
        "The system is engineered as a three-tiered distributed cyber-physical architecture, bridging high-fidelity traffic simulation, "
        "autonomous multi-agent cognition, edge IoT networking, and physical microcontroller actuation. As illustrated in Fig. 3.1, the "
        "platform decouples perception, decision-making, and physical actuation into three distinct operational layers."
    )
    elements.append(Paragraph(p1, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 3.1
    fig_path = os.path.join(ASSETS_DIR, "fig_3_1_overall_architecture.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=190))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 3.1: Three-Tiered Distributed System Architecture of the Agentic AI Traffic Platform", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p2 = (
        "Tier 1 (Perception & Simulation) continuously samples vehicle states from SUMO via TraCI. Tier 2 (Cognitive Pipeline) executes "
        "the 5-agent reasoning loop in Python. Tier 3 (Execution & Actuation) deterministically executes verified signal phases across "
        "the simulation, the Mosquitto MQTT broker, the ESP32 hardware prototype, and the React Cyber-Command dashboard."
    )
    elements.append(Paragraph(p2, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_24(styles):
    """Page 24: Section 3.2 Autonomous 5-Agent Pipeline (Overview, Agents 1 & 2)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.2 AUTONOMOUS 5-AGENT PIPELINE SPECIFICATION", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p3 = (
        "The cognitive core of the platform is decomposed into five specialized, collaborative autonomous agents, each fulfilling an "
        "explicit operational mandate within an asynchronous pipeline executing at a nominal frequency of 1.0 Hz (once per second). "
        "The sequential reasoning chain answers five fundamental operational questions: 'What is happening?', 'What does it mean?', "
        "'What should we do?', 'Is it permissible?', and 'Is it hazard-free?'"
    )
    elements.append(Paragraph(p3, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p4 = (
        "<b>1. Traffic Monitoring Agent (Perception):</b><br/>"
        "• <i>Mandate:</i> Answers <b>'What is happening?'</b><br/>"
        "• <i>Responsibilities:</i> The Monitoring Agent ingests raw telemetry vectors from induction loops (E1 detectors) and simulation "
        "APIs at 1 Hz. For each of the four approaches (North, South, East, West), it calculates the instantaneous vehicle count <i>N<sub>i</sub></i>, "
        "the accumulated queue length <i>Q<sub>i</sub></i> (defined as vehicles traveling below 0.1 m/s within 150 meters of the stop line), "
        "the space-mean speed <i>v̄<sub>i</sub></i>, and inter-vehicular time headways <i>h<sub>i</sub></i>. The agent cleanses noisy telemetry, "
        "normalizes data vectors, and packages them into standardized Pydantic domain models for downstream consumption."
    )
    elements.append(Paragraph(p4, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p5 = (
        "<b>2. Traffic Analysis Agent (Congestion Diagnosis):</b><br/>"
        "• <i>Mandate:</i> Answers <b>'What does it mean?'</b><br/>"
        "• <i>Responsibilities:</i> The Analysis Agent converts raw vehicular metrics into actionable traffic engineering indicators. "
        "It calculates the approach density <i>k<sub>i</sub></i> (veh/km) and the volume-to-capacity ratio <i>(v/c)<sub>i</sub></i> based on "
        "the roadway saturation flow rate. It classifies each approach according to the <b>Highway Capacity Manual (HCM) Level of Service "
        "(LOS A through F)</b>. Furthermore, the agent computes a composite Congestion Risk Index (CRI) ranging from 0.0 (free-flow) to 1.0 "
        "(gridlock saturation) and identifies impending bottleneck risks across downstream exit lanes."
    )
    elements.append(Paragraph(p5, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_25(styles):
    """Page 25: Section 3.2 (Contd: Agents 3, 4, 5) & Fig 3.2"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p6 = (
        "<b>3. Signal Optimization Agent (GLIDE Engine):</b> Answers <b>'What should we do?'</b> Implements the GLIDE heuristic algorithm, "
        "calculating optimal green split extensions based on queue discharge rates, saturation flow, and min/max green bounds (10s–60s).<br/>"
        "<b>4. Supervisor Agent (Policy & Fairness):</b> Answers <b>'Is it permissible?'</b> Arbitrates multi-corridor policies, increments "
        "starvation counters for minor approaches, prevents approach neglect, and coordinates emergency corridor locks.<br/>"
        "<b>5. Traffic Safety Agent (Deterministic Gatekeeper):</b> Answers <b>'Is it hazard-free?'</b> Enforces mandatory clearance rules: "
        "3.0s Yellow, 2.0s All-Red, zero conflicting green signals, and dilemma-zone vehicle stopping verification."
    )
    elements.append(Paragraph(p6, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 3.2
    fig_path = os.path.join(ASSETS_DIR, "fig_3_2_five_agent_pipeline.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=170))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 3.2: Sequential Autonomous 5-Agent Reasoning and Validation Pipeline", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p7 = (
        "As depicted in Fig. 3.2, information flows sequentially through the five agents. A critical safety design pattern is enforced: "
        "Agents 1, 2, 3, and 4 are strictly advisory. The Python Signal Controller executes a phase transition if and only if the "
        "<b>Traffic Safety Agent (Agent 5)</b> issues an unconstrained, affirmative safety clearance verdict."
    )
    elements.append(Paragraph(p7, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_26(styles):
    """Page 26: Section 3.2 (Contd) & Table 3.1 Input-Output Specifications"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("Table 3.1: Autonomous 5-Agent Cognitive Pipeline Input-Output Specification", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Agent</b>", styles['TableHead']), Paragraph("<b>Primary Inputs</b>", styles['TableHead']), Paragraph("<b>Core Processing Logic</b>", styles['TableHead']), Paragraph("<b>Outputs / Contracts</b>", styles['TableHead'])],
        [Paragraph("<b>1. Traffic Monitoring</b>", styles['TableCellBold']), Paragraph("TraCI detector loops, vehicle coordinates, speeds", styles['TableCell']), Paragraph("Telemetry ingestion, noise filtering, queue length aggregation", styles['TableCell']), Paragraph("JunctionTrafficState (N, Q, v̄, headway)", styles['TableCell'])],
        [Paragraph("<b>2. Traffic Analysis</b>", styles['TableCellBold']), Paragraph("JunctionTrafficState, approach road capacity", styles['TableCell']), Paragraph("Approach density, v/c ratio, HCM LOS A-F classification", styles['TableCell']), Paragraph("JunctionAnalysisState (LOS, CongestionIndex)", styles['TableCell'])],
        [Paragraph("<b>3. Signal Optimization</b>", styles['TableCellBold']), Paragraph("JunctionAnalysisState, active phase timer", styles['TableCell']), Paragraph("GLIDE green split allocation, platoon extension, gap-out math", styles['TableCell']), Paragraph("OptimizationProposal (target_phase, green_sec)", styles['TableCell'])],
        [Paragraph("<b>4. Supervisor Agent</b>", styles['TableCellBold']), Paragraph("OptimizationProposal, starvation counters", styles['TableCell']), Paragraph("Fairness arbitration, anti-starvation override, emergency lock", styles['TableCell']), Paragraph("SupervisorDecision (approved_action, priority)", styles['TableCell'])],
        [Paragraph("<b>5. Traffic Safety Agent</b>", styles['TableCellBold']), Paragraph("SupervisorDecision, fast vehicle telemetry, conflict box", styles['TableCell']), Paragraph("Mutual exclusion audit, dilemma zone check, clearance sequencing", styles['TableCell']), Paragraph("SafetyVerdict (CLEAR / HOLD, clearance_seq)", styles['TableCell'])]
    ]
    t31 = Table(t_data, colWidths=[80, 100, 115, 130], hAlign='CENTER')
    t31.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t31)
    elements.append(Spacer(1, 8))
    
    p8 = (
        "Table 3.1 details the formal input/output contracts connecting the 5-agent pipeline. By standardizing message exchanges through "
        "strongly typed Pydantic data schemas, the architecture guarantees loose coupling and robust error boundary isolation. If an "
        "upstream agent produces an invalid data structure, downstream validation traps the defect, falling back to safe defaults without "
        "interrupting traffic control continuity."
    )
    elements.append(Paragraph(p8, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_27(styles):
    """Page 27: Section 3.3 State Machine, Fig 3.3, Table 3.2"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.3 CLOSED-LOOP STATE MACHINE & CLEARANCE TIMING", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p9 = (
        "Physical traffic lights must operate under strict mathematical safety guarantees. Conflicting traffic streams (e.g., North-South "
        "and East-West) can never display simultaneous green indications. To enforce this, the execution layer implements a deterministic "
        "four-state Finite State Machine (FSM) governed by mandatory clearance intervals, as shown in Fig. 3.3 and Table 3.2."
    )
    elements.append(Paragraph(p9, styles['Body']))
    elements.append(Spacer(1, 4))
    
    # Fig 3.3
    fig_path = os.path.join(ASSETS_DIR, "fig_3_3_state_machine.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=400, height=155))
        elements.append(Spacer(1, 2))
        elements.append(Paragraph("Fig. 3.3: Deterministic Clearance State Machine Enforcing Physical Transition Invariants", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    # Table 3.2
    elements.append(Paragraph("Table 3.2: Formal Phase Conflict and Mutual Exclusion Matrix", styles['TableCap']))
    elements.append(Spacer(1, 3))
    
    t_data = [
        [Paragraph("<b>Approach Movement</b>", styles['TableHead']), Paragraph("<b>North (N)</b>", styles['TableHead']), Paragraph("<b>South (S)</b>", styles['TableHead']), Paragraph("<b>East (E)</b>", styles['TableHead']), Paragraph("<b>West (W)</b>", styles['TableHead'])],
        [Paragraph("<b>North Approach (N)</b>", styles['TableCellBold']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter'])],
        [Paragraph("<b>South Approach (S)</b>", styles['TableCellBold']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter'])],
        [Paragraph("<b>East Approach (E)</b>", styles['TableCellBold']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter'])],
        [Paragraph("<b>West Approach (W)</b>", styles['TableCellBold']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter']), Paragraph("<font color='#DC2626'><b>CONFLICT</b></font>", styles['TableCellCenter']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter']), Paragraph("<b>COMPATIBLE</b>", styles['TableCellCenter'])]
    ]
    t32 = Table(t_data, colWidths=[110, 75, 75, 75, 75], hAlign='CENTER')
    t32.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t32)
    elements.append(Spacer(1, 4))
    
    p10 = (
        "Under no operational condition can a direct transition occur from Green<sub>Phase A</sub> to Green<sub>Phase B</sub>. "
        "The state machine strictly mandates a <b>3.0s Yellow Change</b> interval followed by a <b>2.0s All-Red Clearance</b> interval."
    )
    elements.append(Paragraph(p10, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_28(styles):
    """Page 28: Section 3.4 Emergency Vehicle Preemption Corridor Design"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.4 EMERGENCY VEHICLE PREEMPTION CORRIDOR DESIGN", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p11 = (
        "Emergency first responders—ambulances, fire engines, and police convoys—encounter acute risks at signalized intersections. "
        "In traditional cities, emergency drivers are forced to either wait through long red cycles or execute dangerous red-light "
        "crossings against oncoming cross-traffic. Conversely, naive signal preemption systems abruptly drop active phases without clearance, "
        "causing severe panic braking, pedestrian hazards, and downstream queue lockups."
    )
    elements.append(Paragraph(p11, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p12 = (
        "To achieve optimal preemption without compromising safety, this dissertation engineers an <b>Autonomous 4-Phase Preemption "
        "Workflow</b> coordinated across the Supervisor Agent and the Safety Guardian Agent:<br/>"
        "<b>Phase 1: Preemption Detection & Arbitration:</b> When an emergency vehicle is detected (via simulated onboard transponder, "
        "TraCI priority tag, or manual 1-Click operator override on the Cyber-Command dashboard), the <b>Supervisor Agent</b> instantly "
        "asserts a high-priority interrupt, locking the target approach (e.g., North-South Arterial).<br/>"
        "<b>Phase 2: Orderly Conflicting Phase Termination:</b> The system does <i>not</i> instantly cut off cross-traffic green. Instead, "
        "the <b>Traffic Safety Agent</b> executes standard clearance intervals: active East-West green is terminated, initiating a mandatory "
        "<b>3.0s Yellow Change</b> interval, followed by a <b>2.0s All-Red Clearance</b> interval. This guarantees that all cross-traffic "
        "and pedestrians safely vacate the conflict box before the emergency transit commences.<br/>"
        "<b>Phase 3: Emergency Green Wave Locking:</b> The target emergency corridor is granted solid green. The state machine suppresses "
        "routine gap-out timers, locking the green signal until the emergency vehicle successfully clears the intersection exit detectors.<br/>"
        "<b>Phase 4: Smooth Post-Preemption Recovery:</b> Following emergency vehicle clearance, the Supervisor Agent evaluates starvation "
        "counters across the cross-approaches that were held at red. Rather than resuming the prior cycle blindly, the system allocates an "
        "accelerated green flush to the most starved approach, rapidly dissipating accumulated residual queues."
    )
    elements.append(Paragraph(p12, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_29(styles):
    """Page 29: Section 3.5 Network Architecture & Topology, Fig 3.4"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.5 NETWORK ARCHITECTURE AND COMMUNICATION TOPOLOGY", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p13 = (
        "In accordance with the <b>Diploma in Computer Networking</b> specialization, the platform implements a robust, distributed "
        "computer networking topology. Fig. 3.4 depicts the physical and logical communication fabric interconnecting the edge hardware, "
        "the MQTT message broker, the core ASGI backend, the simulation engine, and the client tactical dashboard."
    )
    elements.append(Paragraph(p13, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 3.4
    fig_path = os.path.join(ASSETS_DIR, "fig_3_4_network_topology.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=190))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 3.4: Campus IoT and Distributed Computer Networking Topology", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p14 = (
        "The network architecture operates on a dedicated IPv4 Class C subnet (10.55.105.0/24). The central server hosts the FastAPI "
        "application and Eclipse Mosquitto broker on <code>10.55.105.115</code>. The physical ESP32 connects via IEEE 802.11 b/g/n "
        "Wi-Fi to the local wireless access point ('LOGAN JERRY'), binding to dynamic DHCP IP <code>10.55.105.x</code>. Local TCP sockets "
        "interconnect Python with SUMO (Port 8813), while client web browsers establish persistent WebSocket connections over Port 8000."
    )
    elements.append(Paragraph(p14, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_30(styles):
    """Page 30: Section 3.6 MQTT Configuration, Schemas & Table 3.3"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.6 MQTT BROKER CONFIGURATION AND MESSAGE SCHEMAS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p15 = (
        "The edge messaging backbone is driven by <b>Eclipse Mosquitto v2.0</b>, an open-source message broker implementing MQTT v3.1.1 "
        "and v5.0. Mosquitto is configured on standard TCP port 1883 with local LAN bridging enabled. Table 3.3 outlines the standardized "
        "topic hierarchy, payload serialization formats, publisher/subscriber nodes, and Quality of Service (QoS) levels."
    )
    elements.append(Paragraph(p15, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 3.3
    elements.append(Paragraph("Table 3.3: MQTT Publish/Subscribe Topic Hierarchy and Quality of Service (QoS)", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>MQTT Topic</b>", styles['TableHead']), Paragraph("<b>Publisher</b>", styles['TableHead']), Paragraph("<b>Subscriber</b>", styles['TableHead']), Paragraph("<b>QoS</b>", styles['TableHead']), Paragraph("<b>Payload Description / Purpose</b>", styles['TableHead'])],
        [Paragraph("<code>traffic/signals/control</code>", styles['TableCellBold']), Paragraph("Python Backend", styles['TableCell']), Paragraph("ESP32 Edge Node", styles['TableCell']), Paragraph("1", styles['TableCellCenter']), Paragraph("JSON signal phase command (target_phase, duration, safe)", styles['TableCell'])],
        [Paragraph("<code>traffic/signal</code>", styles['TableCellBold']), Paragraph("Python Backend", styles['TableCell']), Paragraph("ESP32 Legacy", styles['TableCell']), Paragraph("0", styles['TableCellCenter']), Paragraph("Raw string phase token ('NS_GREEN', 'EW_GREEN')", styles['TableCell'])],
        [Paragraph("<code>traffic/esp32/ack</code>", styles['TableCellBold']), Paragraph("ESP32 Edge Node", styles['TableCell']), Paragraph("Python Backend", styles['TableCell']), Paragraph("1", styles['TableCellCenter']), Paragraph("Execution acknowledgment confirming physical GPIO state change", styles['TableCell'])],
        [Paragraph("<code>traffic/system/heartbeat</code>", styles['TableCellBold']), Paragraph("ESP32 Edge Node", styles['TableCell']), Paragraph("Supervisor Agent", styles['TableCell']), Paragraph("0", styles['TableCellCenter']), Paragraph("1-second heartbeat packet (heap, uptime, wifi_rssi)", styles['TableCell'])],
        [Paragraph("<code>traffic/signals/status</code>", styles['TableCellBold']), Paragraph("ESP32 Edge Node", styles['TableCell']), Paragraph("Tactical Dashboard", styles['TableCell']), Paragraph("0", styles['TableCellCenter']), Paragraph("Current 12-LED physical pin state bitmap for cockpit HUD", styles['TableCell'])]
    ]
    t33 = Table(t_data, colWidths=[120, 75, 75, 35, 120], hAlign='CENTER')
    t33.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t33)
    elements.append(Spacer(1, 8))
    
    p16 = (
        "<b>JSON Payload Schema for Signal Control:</b><br/>"
        "Signal commands published to <code>traffic/signals/control</code> utilize compact JSON payloads conforming to the schema:<br/>"
        "&nbsp;&nbsp;<code>{\"phase\": \"NS_GREEN\", \"duration\": 35.0, \"yellow\": 3.0, \"all_red\": 2.0, \"timestamp\": 1788934800}</code><br/>"
        "By enforcing <b>QoS Level 1</b>, the MQTT client guarantees that control commands are received at least once, resending packets "
        "if an MQTT <code>PUBACK</code> is not received within a 150 ms network window."
    )
    elements.append(Paragraph(p16, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_31(styles):
    """Page 31: Section 3.7 WebSocket Full-Duplex Telemetry Pipeline"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.7 WEBSOCKET FULL-DUPLEX TELEMETRY PIPELINE", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p17 = (
        "To deliver seamless, real-time observability to traffic control operators without overloading network resources, the backend "
        "exposes a dedicated WebSocket streaming endpoint at <code>ws://10.55.105.115:8000/ws/stream</code>. As formalized in RFC 6455, "
        "WebSockets provide full-duplex communication over a persistent TCP socket."
    )
    elements.append(Paragraph(p17, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p18 = (
        "<b>1. Asynchronous WebSocket Manager:</b><br/>"
        "Within the FastAPI backend, a singleton <code>ConnectionManager</code> maintains a pool of active client WebSocket connections. "
        "When an operator opens the React Cyber-Command dashboard, the browser executes the WebSocket handshake. The connection is "
        "registered in the active connection pool with automatic thread-safe mutex locking.<br/>"
        "<b>2. 50ms High-Frequency Broadcast Loop:</b><br/>"
        "An asynchronous background worker (<code>asyncio.create_task</code>) samples the latest intersection state every 50 ms (20 Hz) "
        "and broadcasts a synchronized JSON frame to all connected clients. The broadcast payload contains:<br/>"
        "• <b>Intersection Telemetry:</b> Cumulative vehicle count, current throughput, space-mean velocity, and active phase timer.<br/>"
        "• <b>Approach Specific Metrics:</b> Queue lengths (vehicles), approach densities (veh/km), and HCM Level of Service (A–F) for North, "
        "South, East, and West corridors.<br/>"
        "• <b>Live Agent Reasoning Stream:</b> Textual explanation strings generated by Agents 1 through 5 documenting exactly why the "
        "current phase is being sustained or cleared.<br/>"
        "• <b>Edge Hardware Telemetry:</b> Round-trip MQTT latency, ESP32 Wi-Fi signal strength (RSSI in dBm), and GPIO verification status."
    )
    elements.append(Paragraph(p18, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p19 = (
        "<b>3. Client-Side Heartbeat & Auto-Reconnect:</b><br/>"
        "The React frontend client implements an automatic exponential-backoff reconnection algorithm. If the network socket disconnects "
        "(e.g., during backend restarts or Wi-Fi channel hops), the client attempts instant reconnection at 1s, 2s, 4s, and 8s intervals, "
        "restoring live situational awareness within milliseconds of network recovery."
    )
    elements.append(Paragraph(p19, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_32(styles):
    """Page 32: Section 3.8 RESTful API Endpoint Specifications"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.8 RESTFUL API ENDPOINT SPECIFICATIONS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p20 = (
        "In addition to real-time WebSockets, the FastAPI backend exposes a comprehensive suite of RESTful API endpoints adhering to the "
        "<b>OpenAPI v3.1</b> specification. These HTTP endpoints provide external systems, municipal traffic management centers (TMCs), "
        "and emergency dispatch consoles with administrative control and programmatic querying capabilities."
    )
    elements.append(Paragraph(p20, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p21 = (
        "<b>Key REST API Route Specifications:</b><br/>"
        "<b>1. <code>GET /api/traffic/state</code></b><br/>"
        "• <i>Description:</i> Returns the complete instantaneous state of the intersection, including queue lengths, active phase, "
        "elapsed green time, and current Level of Service.<br/>"
        "• <i>Response Code:</i> <code>200 OK</code> | <i>Format:</i> JSON.<br/>"
        "<b>2. <code>POST /api/signals/override</code></b><br/>"
        "• <i>Description:</i> Enables authorized human operators to manually command a phase change. The payload specifies the target phase. "
        "Crucially, the request is not executed directly; it is routed to the <b>Traffic Safety Agent</b>, which verifies that minimum green "
        "has expired and executes mandatory yellow/all-red clearance intervals before switching.<br/>"
        "• <i>Payload:</i> <code>{\"target_phase\": \"EW_GREEN\", \"duration\": 45.0, \"operator_id\": \"TMC_ADMIN_01\"}</code><br/>"
        "<b>3. <code>POST /api/emergency/preemption</code></b><br/>"
        "• <i>Description:</i> Triggers the 1-Click emergency preemption sequence for first responders, locking the specified corridor green.<br/>"
        "• <i>Payload:</i> <code>{\"approach\": \"NORTH\", \"vehicle_type\": \"AMBULANCE\", \"priority\": \"HIGH\"}</code><br/>"
        "<b>4. <code>GET /api/system/health</code></b><br/>"
        "• <i>Description:</i> Verifies microservice operational health, TraCI socket connection status, Mosquitto MQTT broker connectivity, "
        "and ESP32 edge node heartbeat recency.<br/>"
        "• <i>Response:</i> <code>{\"status\": \"HEALTHY\", \"sumo\": true, \"mqtt\": true, \"esp32_online\": true}</code>"
    )
    elements.append(Paragraph(p21, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_33(styles):
    """Page 33: Section 3.9 Hardware Interface & GPIO Schematics, Table 3.4"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("3.9 HARDWARE INTERFACE AND GPIO ACTUATION SCHEMATICS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p22 = (
        "To provide rigorous hardware-in-the-loop validation, a physical 4-way signalized junction prototype is driven by an <b>ESP32 "
        "Dev Module (NodeMCU-32S)</b>. The hardware model comprises 12 high-brightness 5mm LEDs (3 LEDs per approach: Red, Yellow, Green) "
        "interfaced to discrete General-Purpose Input/Output (GPIO) pins through current-limiting resistors."
    )
    elements.append(Paragraph(p22, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 3.4
    elements.append(Paragraph("Table 3.4: ESP32 GPIO Pin Assignment and Signal Phase Mapping", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Approach Corridor</b>", styles['TableHead']), Paragraph("<b>Red Signal (Pin)</b>", styles['TableHead']), Paragraph("<b>Yellow Signal (Pin)</b>", styles['TableHead']), Paragraph("<b>Green Signal (Pin)</b>", styles['TableHead']), Paragraph("<b>Current Limiter</b>", styles['TableHead'])],
        [Paragraph("<b>North Approach</b>", styles['TableCellBold']), Paragraph("GPIO 25", styles['TableCellCenter']), Paragraph("GPIO 26", styles['TableCellCenter']), Paragraph("GPIO 27", styles['TableCellCenter']), Paragraph("220 Ω (1/4W)", styles['TableCellCenter'])],
        [Paragraph("<b>South Approach</b>", styles['TableCellBold']), Paragraph("GPIO 32", styles['TableCellCenter']), Paragraph("GPIO 33", styles['TableCellCenter']), Paragraph("GPIO 14", styles['TableCellCenter']), Paragraph("220 Ω (1/4W)", styles['TableCellCenter'])],
        [Paragraph("<b>East Approach</b>", styles['TableCellBold']), Paragraph("GPIO 13", styles['TableCellCenter']), Paragraph("GPIO 23", styles['TableCellCenter']), Paragraph("GPIO 22", styles['TableCellCenter']), Paragraph("220 Ω (1/4W)", styles['TableCellCenter'])],
        [Paragraph("<b>West Approach</b>", styles['TableCellBold']), Paragraph("GPIO 21", styles['TableCellCenter']), Paragraph("GPIO 19", styles['TableCellCenter']), Paragraph("GPIO 18", styles['TableCellCenter']), Paragraph("220 Ω (1/4W)", styles['TableCellCenter'])]
    ]
    t34 = Table(t_data, colWidths=[110, 80, 80, 80, 80], hAlign='CENTER')
    t34.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t34)
    elements.append(Spacer(1, 8))
    
    p23 = (
        "<b>Electrical & Resistor Calculations:</b><br/>"
        "The ESP32 operates on 3.3V CMOS logic. Standard 5mm LEDs feature forward voltages (V<sub>f</sub>) of approximately 2.0V for Red and "
        "Yellow, and 3.0V for Green, with nominal continuous forward currents of 6 to 10 mA. Applying Ohm's law:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>R = (V<sub>CC</sub> - V<sub>f</sub>) / I<sub>f</sub> = (3.3V - 2.0V) / 0.006A = 216.7 Ω</b> &nbsp;&nbsp;&nbsp;&nbsp;(3.1)<br/>"
        "Standard <b>220 Ω (1/4 Watt, 5% tolerance)</b> carbon film resistors were selected for all 12 channels. This guarantees safe, "
        "flicker-free illumination while maintaining total GPIO sourcing current well below the ESP32's maximum rating of 250 mA."
    )
    elements.append(Paragraph(p23, styles['Body']))
    
    elements.append(PageBreak())
    return elements
