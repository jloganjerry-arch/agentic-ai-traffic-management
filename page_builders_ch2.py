"""
Chapter 2 Page Builders: LITERATURE REVIEW AND THEORETICAL FOUNDATIONS (Pages 15 to 22 - Exactly 8 Pages)
PSG Polytechnic College - Diploma in Computer Networking
"""

import os
from reportlab.lib import colors
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image

ASSETS_DIR = r"c:\Traffic Project\report_assets"

def build_page_15(styles):
    """Page 15: Chapter 2 Heading, Intro, Section 2.1, Fig 2.1"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("CHAPTER 2", styles['ChapterNum']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("LITERATURE REVIEW AND THEORETICAL FOUNDATIONS", styles['ChapterTitle']))
    elements.append(Spacer(1, 10))
    
    intro_p = (
        "This chapter establishes the theoretical foundations of traffic signal automation and IoT computer networking. "
        "It examines seven decades of signal control evolution, critically reviews artificial intelligence and reinforcement learning "
        "methodologies, contrasts edge IoT networking protocols (MQTT, CoAP, HTTP), investigates WebSocket streaming mechanics, "
        "explores microscopic traffic simulation principles via Eclipse SUMO, and details physical clearance interval equations."
    )
    elements.append(Paragraph(intro_p, styles['ChapterIntro']))
    elements.append(Spacer(1, 8))
    
    elements.append(Paragraph("2.1 EVOLUTION OF TRAFFIC SIGNAL CONTROL SYSTEMS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p1 = (
        "The scientific study of traffic signal control originated in the 1950s with the seminal work of F.V. Webster (1958). Webster "
        "formulated the classic mathematical relationship between cycle length, effective green time, saturation flow, and average "
        "vehicle delay, establishing the theoretical minimum-delay cycle formula that remains a cornerstone of transportation engineering. "
        "During the 1960s and 1970s, offline optimization packages such as TRANSYT (Robertson, 1969) enabled municipal engineers to "
        "model arterial corridors and compute fixed signal offsets based on historical flow dispersion curves."
    )
    elements.append(Paragraph(p1, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 2.1
    fig_path = os.path.join(ASSETS_DIR, "fig_2_1_signal_evolution.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=170))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 2.1: Chronological Evolution of Traffic Signal Control Architectures", styles['FigCap']))
    elements.append(Spacer(1, 6))
    
    p2 = (
        "As depicted in Fig. 2.1, traffic signal architecture has progressed across four distinct generations: from rigid electromechanical "
        "fixed-time controllers, to actuated gap-out systems utilizing inductive loops, to centralized adaptive frameworks (SCATS/SCOOT), "
        "culminating in contemporary decentralized Agentic Multi-Agent Systems empowered by edge IoT networking."
    )
    elements.append(Paragraph(p2, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_16(styles):
    """Page 16: Section 2.2 Comparative Analysis & Table 2.1"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("2.2 COMPARATIVE ANALYSIS: FIXED-TIME, ACTUATED, AND ADAPTIVE SYSTEMS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p3 = (
        "To rigorously evaluate the trade-offs governing historical and modern traffic control paradigms, Table 2.1 summarizes the "
        "architectural characteristics, sensor dependencies, computational requirements, and failure vulnerabilities across legacy "
        "and emerging control methodologies."
    )
    elements.append(Paragraph(p3, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 2.1
    elements.append(Paragraph("Table 2.1: Comparative Evaluation Matrix of Traffic Control Paradigms", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Control Paradigm</b>", styles['TableHead']), Paragraph("<b>Adaptability</b>", styles['TableHead']), Paragraph("<b>Sensor Reliance</b>", styles['TableHead']), Paragraph("<b>CapEx / OpEx</b>", styles['TableHead']), Paragraph("<b>Failure Modes</b>", styles['TableHead'])],
        [Paragraph("<b>Pre-Timed Fixed-Time</b>", styles['TableCellBold']), Paragraph("Zero; fixed schedule", styles['TableCell']), Paragraph("None required", styles['TableCell']), Paragraph("Very Low", styles['TableCell']), Paragraph("Severe queue spillback during surges", styles['TableCell'])],
        [Paragraph("<b>Semi-Actuated</b>", styles['TableCellBold']), Paragraph("Minor street gap-out", styles['TableCell']), Paragraph("Inductive loops (minor)", styles['TableCell']), Paragraph("Moderate", styles['TableCell']), Paragraph("Loop failure causes permanent recall", styles['TableCell'])],
        [Paragraph("<b>Fully Actuated</b>", styles['TableCellBold']), Paragraph("Local green extension", styles['TableCell']), Paragraph("Loops on all approaches", styles['TableCell']), Paragraph("Moderate-High", styles['TableCell']), Paragraph("Uncoordinated local green waste", styles['TableCell'])],
        [Paragraph("<b>SCATS / SCOOT</b>", styles['TableCellBold']), Paragraph("Arterial cycle/split", styles['TableCell']), Paragraph("Stop-line & advance loops", styles['TableCell']), Paragraph("Extremely High", styles['TableCell']), Paragraph("Central server communication drop", styles['TableCell'])],
        [Paragraph("<b>Deep Reinforcement Learning</b>", styles['TableCellBold']), Paragraph("High local adaptability", styles['TableCell']), Paragraph("Full telemetry / CV", styles['TableCell']), Paragraph("High GPU cost", styles['TableCell']), Paragraph("Black-box opacity, unprovable safety", styles['TableCell'])],
        [Paragraph("<b>Proposed Agentic MAS</b>", styles['TableCellBold']), Paragraph("Autonomous, multi-tier", styles['TableCell']), Paragraph("TraCI / IoT Telemetry", styles['TableCell']), Paragraph("Low (Edge ESP32)", styles['TableCell']), Paragraph("Failsafe watchdog fallback to 4-way amber", styles['TableCell'])]
    ]
    t21 = Table(t_data, colWidths=[80, 85, 85, 75, 110], hAlign='CENTER')
    t21.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t21)
    elements.append(Spacer(1, 8))
    
    p4 = (
        "As revealed in Table 2.1, conventional adaptive systems (SCATS/SCOOT) achieve high coordination but at prohibitive infrastructure "
        "and maintenance costs. Conversely, standalone deep reinforcement learning models offer adaptability but introduce unacceptable "
        "safety risks. The proposed Agentic Multi-Agent System occupies the optimal frontier: delivering real-time cognitive adaptability "
        "at low edge-hardware cost while enforcing deterministic physical safety invariants."
    )
    elements.append(Paragraph(p4, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_17(styles):
    """Page 17: Section 2.3 AI & Reinforcement Learning in Traffic Control"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("2.3 ARTIFICIAL INTELLIGENCE & REINFORCEMENT LEARNING IN TRAFFIC CONTROL", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p5 = (
        "Over the past decade, researchers have extensively applied Artificial Intelligence and Reinforcement Learning (RL) to urban "
        "traffic signal automation. In a standard RL formulation (Zheng et al., 2019), the intersection is modeled as a Markov Decision "
        "Process (MDP) defined by the tuple (S, A, P, R, γ):<br/>"
        "• <b>State Space (S):</b> Vectors representing vehicle counts, lane queue lengths, waiting times, and current active phase.<br/>"
        "• <b>Action Space (A):</b> Discrete decisions to either maintain the current active phase or switch to the subsequent phase.<br/>"
        "• <b>Reward Function (R):</b> Negative scalar penalties formulated around cumulative queue length, vehicle delay, or pressure differentials.<br/>"
        "• <b>Transition Probability (P) and Discount Factor (γ):</b> Representing state evolution dynamics under vehicular motion."
    )
    elements.append(Paragraph(p5, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p6 = (
        "Early algorithms utilized tabular Q-learning, where state-action value pairs Q(s, a) are iteratively updated via the Bellman equation:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>Q(s, a) ← Q(s, a) + α [r + γ max<sub>a'</sub> Q(s', a') - Q(s, a)]</b> &nbsp;&nbsp;&nbsp;&nbsp;(2.1)<br/>"
        "However, tabular methods collapse when applied to complex multi-lane intersections due to the 'curse of dimensionality.' "
        "To overcome this, Deep Q-Networks (DQN) and actor-critic architectures (A2C, PPO) utilize deep convolutional or multi-layer "
        "perceptron networks to approximate Q-values or directly parameterize policy distributions π<sub>θ</sub>(a|s)."
    )
    elements.append(Paragraph(p6, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p7 = (
        "Despite impressive simulation benchmarks, deep reinforcement learning faces insurmountable barriers to practical municipal deployment:<br/>"
        "1. <b>Sample Inefficiency & Cold-Start Danger:</b> Deep RL agents require millions of interaction steps to converge. Deploying an "
        "untrained or exploratory policy on physical roadways would induce immediate real-world collisions or gridlock.<br/>"
        "2. <b>Reward Hacking & Instability:</b> RL agents frequently discover perverse policy shortcuts—such as rapidly alternating phases "
        "every 2 seconds or permanently starving a minor side-street to maximize main-arterial throughput metrics.<br/>"
        "3. <b>Absence of Interpretability & Safety Certification:</b> Municipal traffic authorities operate under stringent legal and "
        "civil safety mandates. A neural network's internal matrix weights cannot be audited to guarantee that conflicting greens will "
        "never display simultaneously or that mandatory yellow clearance times will be preserved under anomalous sensor inputs."
    )
    elements.append(Paragraph(p7, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_18(styles):
    """Page 18: Section 2.4 Multi-Agent Systems (MAS) Architectures & Reasoning"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("2.4 MULTI-AGENT SYSTEMS (MAS) ARCHITECTURES AND REASONING", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p8 = (
        "To resolve the fatal opacity and unreliability of monolithic deep neural networks, this dissertation adopts the principles of "
        "<b>Multi-Agent Systems (MAS)</b>. As formalized by Wooldridge (2009), an autonomous software agent is an encapsulated computer system "
        "situated in an environment, capable of flexible, autonomous action to meet its design objectives. A Multi-Agent System is composed "
        "of multiple interacting intelligent agents that cooperate, communicate, and negotiate to solve problems beyond the capability of "
        "any individual agent."
    )
    elements.append(Paragraph(p8, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p9 = (
        "In traffic control engineering, the MAS paradigm offers foundational architectural advantages:<br/>"
        "<b>1. Modular Cognitive Decomposition:</b> Instead of burdening a single algorithm with perception, state diagnosis, green split "
        "timing, fairness balancing, and safety enforcement, the cognitive pipeline is cleanly segregated into specialized autonomous agents. "
        "Each agent operates on well-defined mathematical models with explicit inputs and outputs.<br/>"
        "<b>2. Explainable Reasoning Chains:</b> Every decision made by an agentic pipeline produces an auditable, human-readable reasoning "
        "trace. When the Signal Optimization Agent proposes extending a green phase by 12 seconds, it provides explicit telemetry rationale "
        "(e.g., approach density = 78%, queue length = 18 vehicles, platoon headway = 1.4s). This transparency is vital for operator trust "
        "and supervisory compliance.<br/>"
        "<b>3. Deterministic Safety Isolation:</b> In an agentic architecture, optimization is strictly decoupled from physical actuation. "
        "The Optimization Agent is treated as an advisory policy proposer, while a dedicated <b>Traffic Safety Agent</b> serves as a "
        "deterministic gatekeeper. Even if the optimization logic encounters an unexpected software exception, the Safety Agent and "
        "underlying finite state machine guarantee that physical clearance constraints (Yellow and All-Red intervals) can never be violated."
    )
    elements.append(Paragraph(p9, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p10 = (
        "Furthermore, the MAS paradigm maps directly onto modern distributed microservice and edge computing topologies, enabling individual "
        "agents to execute across edge Roadside Units (RSUs), central servers, or embedded microcontroller nodes interconnected via standard "
        "computer networking protocols."
    )
    elements.append(Paragraph(p10, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_19(styles):
    """Page 19: Section 2.5 IoT Networking Protocols & Table 2.2"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("2.5 IOT NETWORKING PROTOCOLS: MQTT VS. COAP VS. HTTP/REST", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p11 = (
        "Selecting the appropriate communication protocol is vital for establishing robust edge-to-cloud connectivity in Intelligent "
        "Transportation Systems. Table 2.2 presents a comprehensive technical benchmark comparing the three leading application-layer "
        "protocols utilized in IoT and distributed computer networking: MQTT, CoAP, and HTTP/REST."
    )
    elements.append(Paragraph(p11, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Table 2.2
    elements.append(Paragraph("Table 2.2: Detailed Protocol Benchmark: MQTT vs. CoAP vs. HTTP/REST in IoT Networking", styles['TableCap']))
    elements.append(Spacer(1, 4))
    
    t_data = [
        [Paragraph("<b>Parameter</b>", styles['TableHead']), Paragraph("<b>MQTT (OASIS Standard)</b>", styles['TableHead']), Paragraph("<b>CoAP (RFC 7252)</b>", styles['TableHead']), Paragraph("<b>HTTP / REST (RFC 7230)</b>", styles['TableHead'])],
        [Paragraph("<b>Transport Layer</b>", styles['TableCellBold']), Paragraph("TCP / IP (Port 1883)", styles['TableCell']), Paragraph("UDP / IP (Port 5683)", styles['TableCell']), Paragraph("TCP / IP (Port 80 / 443)", styles['TableCell'])],
        [Paragraph("<b>Messaging Model</b>", styles['TableCellBold']), Paragraph("Publish / Subscribe (Broker)", styles['TableCell']), Paragraph("Request / Response (Client/Server)", styles['TableCell']), Paragraph("Request / Response (Client/Server)", styles['TableCell'])],
        [Paragraph("<b>Header Overhead</b>", styles['TableCellBold']), Paragraph("2 bytes minimum fixed header", styles['TableCell']), Paragraph("4 bytes minimum header", styles['TableCell']), Paragraph("200 - 800+ bytes per request", styles['TableCell'])],
        [Paragraph("<b>Quality of Service</b>", styles['TableCellBold']), Paragraph("QoS 0, QoS 1, QoS 2", styles['TableCell']), Paragraph("Confirmable / Non-confirmable", styles['TableCell']), Paragraph("TCP ACKs only (No app QoS)", styles['TableCell'])],
        [Paragraph("<b>Fault Detection</b>", styles['TableCellBold']), Paragraph("Keep-Alive & Last Will (LWT)", styles['TableCell']), Paragraph("Timeout / Retransmission", styles['TableCell']), Paragraph("Client-side timeout polling", styles['TableCell'])],
        [Paragraph("<b>Edge Resource Use</b>", styles['TableCellBold']), Paragraph("Extremely lightweight (ESP32)", styles['TableCell']), Paragraph("Extremely lightweight", styles['TableCell']), Paragraph("High RAM and parsing overhead", styles['TableCell'])],
        [Paragraph("<b>Suitability for ITS</b>", styles['TableCellBold']), Paragraph("Optimal for continuous telemetry", styles['TableCell']), Paragraph("Limited NAT traversal capability", styles['TableCell']), Paragraph("Excessive latency for 10Hz feeds", styles['TableCell'])]
    ]
    t22 = Table(t_data, colWidths=[90, 115, 115, 115], hAlign='CENTER')
    t22.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t22)
    elements.append(Spacer(1, 8))
    
    p12 = (
        "As established in Table 2.2, MQTT is undeniably superior for edge microcontroller actuation in intelligent traffic control. "
        "Its compact 2-byte header drastically conserves Wi-Fi bandwidth, while its broker-mediated publish/subscribe model enables one-to-many "
        "fan-out of signal commands without burdening the central backend. Furthermore, MQTT's native <b>Last Will and Testament (LWT)</b> "
        "mechanism allows the Mosquitto broker to instantly notify supervisory agents if an ESP32 hardware node experiences sudden power loss."
    )
    elements.append(Paragraph(p12, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_20(styles):
    """Page 20: Section 2.6 WebSocket Protocol & Real-Time Telemetry Streaming"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("2.6 WEBSOCKET PROTOCOL AND REAL-TIME TELEMETRY STREAMING", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p13 = (
        "While MQTT excels at machine-to-machine edge communication, human operators require continuous, zero-latency visual telemetry "
        "within web-based tactical monitoring cockpits. Standard web browsers natively support HTTP, but relying on traditional HTTP "
        "polling (e.g., issuing GET requests every 100 ms) introduces catastrophic networking overhead:<br/>"
        "• <b>Connection Setup & Tear-Down Latency:</b> Repeated TCP three-way handshakes (SYN, SYN-ACK, ACK) and TLS handshakes exhaust "
        "server socket handles and induce latency spikes.<br/>"
        "• <b>Header Bloat:</b> Each HTTP GET request carries cookies, user-agent strings, and accept headers (often 500+ bytes) to transmit "
        "a tiny 40-byte telemetry JSON payload, resulting in a signal-to-noise ratio where 90% of consumed bandwidth is wasted on metadata.<br/>"
        "• <b>Server Resource Starvation:</b> Maintaining hundreds of concurrent polling threads degrades backend ASGI server throughput."
    )
    elements.append(Paragraph(p13, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p14 = (
        "To eliminate these inefficiencies, this dissertation leverages the <b>WebSocket Protocol (RFC 6455)</b>. The WebSocket protocol "
        "provides full-duplex, bi-directional communication channels over a single, persistent TCP socket connection. The connection lifecycle "
        "unfolds in two distinct phases:<br/>"
        "<b>1. HTTP Handshake Upgrade:</b> The client initiates a standard HTTP GET request with specific upgrade headers:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<code>Connection: Upgrade</code><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<code>Upgrade: websocket</code><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<code>Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==</code><br/>"
        "Upon validating the key, the FastAPI server returns an <b>HTTP 101 Switching Protocols</b> status code. At this juncture, the HTTP "
        "framing is discarded, and the underlying TCP socket remains permanently open for raw, low-overhead binary or UTF-8 text framing.<br/>"
        "<b>2. Data Framing Mechanics:</b> WebSocket frames feature a minimal framing overhead of only 2 to 10 bytes (FIN bit, opcode, "
        "masking key, and payload length). This allows the backend to broadcast high-frequency telemetry updates (queue lengths, approach "
        "densities, active signal phases, countdown timers) at 20 Hz (every 50 ms) with negligible CPU and network footprint."
    )
    elements.append(Paragraph(p14, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_21(styles):
    """Page 21: Section 2.7 SUMO & TraCI + Section 2.8 Safety Clearance (Part 1)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("2.7 MICRO-SIMULATION METHODOLOGIES: ECLIPSE SUMO AND TRACI PROTOCOL", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p15 = (
        "Testing advanced traffic signal control algorithms on physical city streets is dangerous, expensive, and legally constrained. "
        "Consequently, transportation researchers rely upon high-fidelity microscopic traffic simulation. This dissertation employs "
        "<b>Eclipse SUMO (Simulation of Urban MObility)</b> (Krajzewicz et al., 2012), an open-source, space-continuous, discrete-time "
        "micro-simulation suite. SUMO explicitly models the longitudinal motion of every vehicle using the Krauss car-following model "
        "and lateral maneuvers using the LC2013 lane-changing model."
    )
    elements.append(Paragraph(p15, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p16 = (
        "To enable closed-loop AI control, SUMO exposes the <b>TraCI (Traffic Control Interface)</b> protocol. Operating over a dedicated "
        "TCP socket (default port 8813), TraCI follows a request-response client-server architecture where the Python backend acts as the "
        "master controller. At each simulation time-step (Δt = 0.1s or 1.0s), the Python backend queries vehicle telemetry (speeds, "
        "spatial coordinates, queue accumulations) and executes signal phase overrides via commands such as <code>traci.trafficlight.setPhase()</code>."
    )
    elements.append(Paragraph(p16, styles['Body']))
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("2.8 SAFETY CONSTRAINTS, CLEARANCE INTERVALS, AND DILEMMA ZONES", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p17 = (
        "In physical traffic engineering, switching a traffic signal phase is not an instantaneous event. Abruptly terminating a green "
        "phase without adequate clearance induces severe vehicular rear-end collisions or right-angle T-bone impacts. According to the "
        "<b>Institute of Transportation Engineers (ITE)</b> standards, every phase change requires two sequential clearance intervals:<br/>"
        "<b>1. Yellow Change Interval (Y):</b> Alerts approaching drivers that the green interval is terminating. The kinematic equation "
        "for calculating the minimum yellow interval is formulated as:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>Y = t<sub>r</sub> + [ v / (2a + 2gG) ]</b> &nbsp;&nbsp;&nbsp;&nbsp;(2.2)<br/>"
        "where <i>t<sub>r</sub></i> is perception-reaction time (nominally 1.0s), <i>v</i> is approach velocity (m/s), <i>a</i> is comfortable "
        "deceleration (3.0 - 3.5 m/s²), <i>g</i> is gravitational acceleration (9.81 m/s²), and <i>G</i> is roadway grade.<br/>"
        "<b>2. All-Red Clearance Interval (R):</b> Provides an all-red buffer clearing vehicles within the conflict box before opposing green:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>R = (w + L) / v</b> &nbsp;&nbsp;&nbsp;&nbsp;(2.3)<br/>"
        "where <i>w</i> is intersection width (meters), and <i>L</i> is vehicle length (nominally 5.0 meters)."
    )
    elements.append(Paragraph(p17, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_22(styles):
    """Page 22: Section 2.8 (Contd: Dilemma Zones) & Section 2.9 Summary of Gaps"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p18 = (
        "<b>Dilemma Zone Dynamics:</b> As a vehicle approaches an intersection at speed <i>v</i>, the onset of yellow creates two "
        "critical distances: the minimum stopping distance <i>x<sub>s</sub></i> and the maximum clearing distance <i>x<sub>c</sub></i>:<br/>"
        "• <b>Type I Dilemma Zone (x<sub>s</sub> > x<sub>c</sub>):</b> Occurs when yellow duration is mathematically insufficient. A driver "
        "caught in this zone can neither stop safely before the stop line nor clear the intersection before red onset, forcing a red-light violation.<br/>"
        "• <b>Type II Option Zone (x<sub>c</sub> > x<sub>s</sub>):</b> Occurs when clearance is generous; a driver can either stop or proceed, "
        "introducing hesitation and rear-end collision hazards.<br/>"
        "A primary responsibility of the <b>Traffic Safety Agent</b> in our proposed system is monitoring approaching vehicle trajectories "
        "to ensure that phase terminations never trap fast-moving vehicles inside an active dilemma zone."
    )
    elements.append(Paragraph(p18, styles['Body']))
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("2.9 SUMMARY OF RESEARCH GAPS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p19 = (
        "A critical synthesis of existing academic literature and industrial systems exposes four decisive research gaps that this "
        "dissertation directly targets:<br/>"
        "1. <b>Lack of Explainable AI Control:</b> Existing machine learning models operate as uninterpretable black boxes, precluding "
        "municipal adoption due to liability and safety auditing concerns.<br/>"
        "2. <b>Vulnerability to Safety Constraint Violations:</b> Deep RL algorithms lack formal mathematical wrappers to guarantee "
        "mutual exclusion and non-negotiable yellow/all-red clearance intervals under atypical inputs.<br/>"
        "3. <b>Absence of Lightweight IoT Edge Integration:</b> Prior work predominantly exists in theoretical simulation, failing to "
        "bridge micro-simulation with real-world edge microcontrollers (e.g., ESP32) using standardized IoT protocols (MQTT, WebSockets).<br/>"
        "4. <b>Ineffective First Responder Preemption:</b> Existing adaptive systems struggle to grant uninterrupted green waves to emergency "
        "vehicles without severely destabilizing downstream network queues for prolonged periods."
    )
    elements.append(Paragraph(p19, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p20 = (
        "By architecting a decentralized 5-agent pipeline coupled with an ESP32 hardware actuation bench via MQTT and WebSockets, this "
        "dissertation successfully bridges these critical theoretical and engineering voids."
    )
    elements.append(Paragraph(p20, styles['Body']))
    
    elements.append(PageBreak())
    return elements
