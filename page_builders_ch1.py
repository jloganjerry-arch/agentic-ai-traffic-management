"""
Chapter 1 Page Builders: INTRODUCTION (Pages 9 to 14 - Exactly 6 Pages)
PSG Polytechnic College - Diploma in Computer Networking
"""

import os
from reportlab.lib import colors
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image

ASSETS_DIR = r"c:\Traffic Project\report_assets"

def build_page_9(styles):
    """Page 9: Chapter 1 Heading, Intro, Section 1.1 (Part 1)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("CHAPTER 1", styles['ChapterNum']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("INTRODUCTION", styles['ChapterTitle']))
    elements.append(Spacer(1, 10))
    
    # Rule 13: Every chapter begins with introductory outline text
    intro_p = (
        "This chapter introduces the fundamental challenges of modern urban traffic management, establishes the "
        "technological motivation for transitioning from legacy fixed-time signal controllers to decentralized agentic "
        "multi-agent architectures, highlights the pivotal role of computer networking and edge IoT communication in "
        "intelligent transportation systems, and formally defines the problem statement, objectives, and scope of this dissertation."
    )
    elements.append(Paragraph(intro_p, styles['ChapterIntro']))
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("1.1 BACKGROUND AND MOTIVATION", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p1 = (
        "Urban transportation networks represent the foundational circulatory infrastructure of modern economic civilizations. "
        "Over the past three decades, exponential population migration toward metropolitan epicenters—coupled with rising household "
        "incomes and rapid vehicular motorization—has outpaced the physical capacity expansion of civil roadway networks. "
        "According to global transportation studies, urban commuters in metropolitan corridors lose between 50 and 120 hours "
        "annually in gridlock, generating billions of dollars in lost productivity, inflated freight logistical costs, and millions "
        "of metric tons of excess greenhouse gas emissions and particulate pollutants."
    )
    elements.append(Paragraph(p1, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p2 = (
        "Within an urban street grid, signalized intersections represent the acute physical bottlenecks governing aggregate network "
        "throughput. Intersections are complex spatial conflict zones where competing traffic streams—passenger sedans, public transit "
        "buses, heavy commercial trucks, two-wheelers, and vulnerable pedestrians—must share limited roadway surface area in alternating "
        "temporal windows. The efficiency, safety, and operational stability of the entire urban transportation ecosystem are therefore "
        "almost entirely determined by the intelligence, responsiveness, and reliability of the traffic signal control mechanism."
    )
    elements.append(Paragraph(p2, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p3 = (
        "Historically, municipal traffic signal installations have operated as isolated, electro-mechanical or simple digital timing units. "
        "These legacy controllers execute pre-calculated, fixed-time signal schedules derived from periodic manual traffic counts. "
        "However, modern urban vehicular demand is intensely stochastic, characterized by asymmetric arterial surges, seasonal demand "
        "shifts, sudden incident-induced bottlenecks, and rapid platoon formations. When a fixed-time signal controller faces such dynamic "
        "traffic distributions, systemic failure inevitably occurs: vehicles on heavily congested approaches sit idle facing long red phases "
        "while empty opposing approaches display unutilized green lights."
    )
    elements.append(Paragraph(p3, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_10(styles):
    """Page 10: Section 1.1 (Contd), Fig 1.1, Section 1.2 (Part 1)"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p4 = (
        "This pervasive mismatch between static signal supply and dynamic vehicular demand creates compounding queue spillbacks that "
        "propagate backward through upstream intersections, triggering catastrophic city-wide gridlock. The economic and environmental "
        "imperative to replace static signal timing with adaptive, real-time closed-loop automation is illustrated in Fig. 1.1 below."
    )
    elements.append(Paragraph(p4, styles['Body']))
    elements.append(Spacer(1, 6))
    
    # Fig 1.1
    fig_path = os.path.join(ASSETS_DIR, "fig_1_1_urban_congestion.png")
    if os.path.exists(fig_path):
        elements.append(Image(fig_path, width=420, height=180))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("Fig. 1.1: Urban Motorization Growth vs. Commuter Delay in Metropolitan Corridors", styles['FigCap']))
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("1.2 URBAN CONGESTION CHALLENGES & LEGACY TRAFFIC CONTROL SYSTEMS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p5 = (
        "To comprehend the necessity for architectural innovation, one must examine the operational limitations governing "
        "existing traffic control infrastructure. Contemporary traffic control systems broadly fall into three generations:<br/>"
        "<b>1. Pre-Timed Fixed-Cycle Controllers:</b> These electro-mechanical or microprocessor-driven timers execute hardcoded "
        "Time-of-Day (TOD) plan tables. Cycle lengths, phase splits, and offset relationships are statically calibrated using historical "
        "averages (e.g., morning peak, evening peak, off-peak). Their complete absence of sensor feedback makes them blind to actual "
        "queue accumulations, weather anomalies, road closures, or special events.<br/>"
        "<b>2. Actuated Inductive Loop Controllers:</b> Developed to provide basic responsiveness, actuated systems embed inductive wire "
        "loops into pavement surfaces near the stop line. When a vehicle passes over the loop, the inductance shift registers a presence "
        "pulse, extending the green phase by a preset gap-out interval. While superior to fixed timers, actuated systems suffer severe "
        "limitations: inductive loops are prone to physical shearing during road repaving, exhibit high lifetime maintenance costs, and "
        "operate purely reactively on an isolated, local level without any predictive horizon or holistic corridor awareness."
    )
    elements.append(Paragraph(p5, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_11(styles):
    """Page 11: Section 1.2 (Contd), Section 1.3"""
    elements = []
    elements.append(Spacer(1, 5))
    
    p6 = (
        "<b>3. Centralized Adaptive Traffic Systems (SCATS / SCOOT):</b> Pioneered in the 1980s, systems such as the Split Cycle Offset "
        "Optimization Technique (SCOOT) and the Sydney Coordinated Adaptive Traffic System (SCATS) introduced centralized computerized "
        "optimization across urban networks. While commercially successful in high-income municipalities, their widespread deployment "
        "is heavily constrained by proprietary vendor lock-in, extreme capital expenditure (often exceeding $50,000 to $100,000 per intersection), "
        "fragile reliance on high-bandwidth central mainframe polling, and single-point-of-failure vulnerabilities. If the central control "
        "link drops, local controllers revert to degraded fixed-time operation."
    )
    elements.append(Paragraph(p6, styles['Body']))
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("1.3 EMERGENCE OF AGENTIC AI AND MULTI-AGENT SYSTEMS", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p7 = (
        "In recent years, Artificial Intelligence (AI) and Machine Learning (ML) have emerged as powerful candidates to revolutionize "
        "traffic signal automation. Early research focused heavily on monolithic Deep Reinforcement Learning (DRL), where a single deep "
        "neural network (e.g., Deep Q-Networks or Proximal Policy Optimization) observes the entire intersection state and directly "
        "predicts phase changes. However, monolithic deep RL models exhibit profound operational flaws that prevent real-world municipal adoption:<br/>"
        "• <b>Black-Box Opacity:</b> Neural networks cannot explain why a specific phase transition was executed, violating municipal "
        "transparency and safety audit requirements.<br/>"
        "• <b>Catastrophic Forgetting & Reward Exploitation:</b> Deep RL agents trained on simulated traffic frequently exploit reward "
        "loopholes, discovering unnatural signal oscillations or completely starving minor approaches to artificially maximize aggregate throughput.<br/>"
        "• <b>Absence of Formal Safety Guarantees:</b> Neural network weights cannot mathematically guarantee that two conflicting green "
        "signals will never fire simultaneously, nor can they deterministically enforce yellow clearance intervals during abnormal edge cases."
    )
    elements.append(Paragraph(p7, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p8 = (
        "To overcome these critical barriers, this research embraces the paradigm of <b>Agentic Artificial Intelligence and Multi-Agent "
        "Systems (MAS)</b>. Unlike monolithic neural nets, an Agentic Multi-Agent System is composed of specialized, decentralized, "
        "autonomous software agents that possess distinct cognitive roles, explicit domain knowledge, verifiable goal functions, and formal "
        "inter-agent communication contracts. By decomposing the complex traffic problem into distinct perception, analysis, optimization, "
        "supervisory, and safety clearance responsibilities, the agentic architecture achieves unprecedented adaptability while strictly "
        "preserving deterministic safety invariants."
    )
    elements.append(Paragraph(p8, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_12(styles):
    """Page 12: Section 1.4 - Role of Computer Networking & IoT"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("1.4 ROLE OF COMPUTER NETWORKING AND IOT IN INTELLIGENT TRANSPORTATION", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p9 = (
        "As students of the <b>Diploma in Computer Networking</b>, a core imperative of this dissertation is establishing a rigorous, "
        "high-speed, fault-tolerant computer networking architecture that bridges simulation environments, backend intelligence servers, "
        "web-based tactical cockpits, and physical edge microcontroller hardware. Intelligent Transportation Systems (ITS) are intrinsically "
        "distributed cyber-physical systems whose operational success relies directly on robust networking topologies and protocol engineering."
    )
    elements.append(Paragraph(p9, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p10 = (
        "The computer networking infrastructure of this project encompasses three critical communication layers:<br/>"
        "<b>1. Message Queuing Telemetry Transport (MQTT) Protocol:</b> Operating over TCP/IP port 1883, MQTT is selected as the edge IoT "
        "communication backbone. MQTT's publish/subscribe model decouples producers from consumers, drastically reducing network overhead. "
        "Unlike verbose HTTP requests which carry hundreds of bytes of header overhead per transaction, MQTT features a minimal 2-byte fixed "
        "header, making it exceptionally suited for constrained edge microcontrollers. By configuring <b>Quality of Service Level 1 (QoS 1)</b>, "
        "the network guarantees that signal control packets (<code>traffic/signals/control</code>) and physical execution acknowledgments "
        "(<code>traffic/esp32/ack</code>) are delivered reliably across local Wi-Fi networks.<br/>"
        "<b>2. Full-Duplex WebSocket Streaming (RFC 6455):</b> For human-in-the-loop oversight, conventional HTTP polling creates unacceptable "
        "network latency and CPU overhead. This platform implements persistent, bi-directional WebSocket connections operating over port 8000, "
        "streaming 50 ms telemetry frames directly to the React-based Cyber-Command 2.0 dashboard.<br/>"
        "<b>3. Wireless Local Area Networking (IEEE 802.11 b/g/n):</b> The physical traffic signal controller prototype is built upon an "
        "<b>ESP32 Dev Module</b> equipped with an integrated 2.4 GHz Wi-Fi radio and embedded lwIP TCP/IP stack. The microcontroller operates "
        "as a station node on the local subnet, executing non-blocking network polling loops, handling Wi-Fi reconnect state machines, and "
        "transmitting 1-second system heartbeat telemetry."
    )
    elements.append(Paragraph(p10, styles['Body']))
    elements.append(Spacer(1, 8))
    
    p11 = (
        "Furthermore, the network design incorporates a hardware watchdog mechanism. If network packets cease or socket latency exceeds "
        "a strict 200 ms timeout window, the edge hardware autonomously disconnects from the AI pipeline and triggers a localized "
        "fail-safe flashing-amber mode, guaranteeing that network partitions never compromise physical intersection safety."
    )
    elements.append(Paragraph(p11, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_13(styles):
    """Page 13: Section 1.5 Problem Statement & Section 1.6 Objectives"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("1.5 PROBLEM STATEMENT", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p12 = (
        "Contemporary urban traffic signal control infrastructure suffers from five critical engineering vulnerabilities:<br/>"
        "1. <b>Rigid Pre-Timed Phase Splits:</b> Inability to dynamically adjust green phase durations in response to instantaneous "
        "queue accumulations, causing severe green time waste on vacant approaches and compounding arterial congestion.<br/>"
        "2. <b>Approach Starvation Under Asymmetric Demand:</b> Conventional opportunistic split adjustments often neglect minor "
        "cross-streets, causing minor approach vehicles to wait indefinitely during heavy arterial surges.<br/>"
        "3. <b>Unverifiable Safety in Monolithic AI:</b> Deep reinforcement learning and monolithic neural network models lack transparent "
        "reasoning chains and cannot formally guarantee collision-free phase transitions or mandatory yellow/all-red clearance intervals.<br/>"
        "4. <b>Disconnect Between Simulation and Physical Edge Actuation:</b> Academic traffic AI research overwhelmingly remains confined "
        "to pure software simulation, lacking real-time hardware-in-the-loop validation with low-latency IoT protocols and microcontrollers.<br/>"
        "5. <b>Inflexible Emergency Preemption:</b> Lack of rapid, deterministic override mechanisms to grant uninterrupted green waves to "
        "first responders (ambulances, fire engines) while ensuring smooth, safe post-preemption recovery."
    )
    elements.append(Paragraph(p12, styles['Body']))
    elements.append(Spacer(1, 8))
    
    elements.append(Paragraph("1.6 OBJECTIVES OF THE DISSERTATION", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p13 = (
        "To decisively resolve these vulnerabilities, the primary objective of this project dissertation is to design, develop, simulate, "
        "and physically demonstrate an <b>Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management</b> integrated with an "
        "ESP32 hardware prototype via MQTT and WebSockets. The specific measurable engineering objectives include:<br/>"
        "1. <b>Develop a Microscopic Traffic Simulation Bench:</b> Construct a realistic 4-way multi-lane intersection in Eclipse SUMO "
        "and interface it with Python via the TraCI socket protocol at a 1.0 Hz telemetry rate.<br/>"
        "2. <b>Implement an Autonomous 5-Agent Cognitive Pipeline:</b> Architect specialized agents for Monitoring, Congestion Analysis, "
        "GLIDE Optimization, Supervisory Fairness Arbitration, and Deterministic Safety Gating.<br/>"
        "3. <b>Enforce Formal Safety Clearance Guarantees:</b> Mathematically guarantee 100% mutual exclusion between conflicting "
        "phases, mandatory 3.0s Yellow and 2.0s All-Red clearance intervals, and dilemma zone protection.<br/>"
        "4. <b>Engineer an Ultra-Low-Latency IoT Networking Pipeline:</b> Deploy an Eclipse Mosquitto MQTT broker on port 1883 and a "
        "FastAPI WebSocket broadcaster achieving sub-30 ms end-to-end publish-to-actuation latency.<br/>"
        "5. <b>Construct a Physical Edge Hardware Prototype:</b> Fabricate a working 12-LED junction model controlled by an ESP32 "
        "microcontroller communicating over Wi-Fi with non-blocking firmware and watchdog fail-safe routines.<br/>"
        "6. <b>Validate Traffic Delay Reductions:</b> Demonstrate a minimum 40% reduction in average vehicle waiting time compared to "
        "fixed-time baselines across diverse urban demand profiles."
    )
    elements.append(Paragraph(p13, styles['Body']))
    
    elements.append(PageBreak())
    return elements

def build_page_14(styles):
    """Page 14: Section 1.7 Scope & Section 1.8 Organization"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("1.7 SCOPE AND BOUNDARIES OF THE WORK", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p14 = (
        "The scope of this dissertation encompasses the full vertical stack of modern intelligent transportation systems:<br/>"
        "• <b>Traffic Modeling Scope:</b> An isolated, high-density 4-way dual-lane urban intersection comprising North, South, East, "
        "and West approaches, modeled within Eclipse SUMO with stochastic passenger car, bus, truck, and emergency vehicle arrivals.<br/>"
        "• <b>Software & AI Scope:</b> A modular 5-agent pipeline implemented in Python 3.10+ utilizing FastAPI, Pydantic v2 data models, "
        "and the custom GLIDE optimization heuristic. Video computer vision ingestion is architected via mock RTSP camera feeds.<br/>"
        "• <b>Networking Scope:</b> Local Area Network (LAN) deployment featuring Eclipse Mosquitto MQTT broker (QoS 1), RFC 6455 "
        "WebSockets, and IEEE 802.11 b/g/n wireless connectivity operating on the 10.55.105.x subnet.<br/>"
        "• <b>Hardware Scope:</b> ESP32 Dev Module (NodeMCU-32S) driving 12 discrete 5mm LEDs (Red, Yellow, Green for each of the 4 "
        "approaches) through 220Ω current-limiting resistors, mounted on a tabletop acrylic junction layout.<br/>"
        "• <b>Boundaries & Exclusions:</b> This work focuses on isolated signalized intersection dynamics. Coordinated arterial green "
        "waves across multiple adjacent intersections and direct cellular V2X onboard vehicle hardware are identified as future research."
    )
    elements.append(Paragraph(p14, styles['Body']))
    elements.append(Spacer(1, 8))
    
    elements.append(Paragraph("1.8 ORGANIZATION OF THE DISSERTATION", styles['SectionHead']))
    elements.append(Spacer(1, 6))
    
    p15 = (
        "The remainder of this dissertation is organized as follows:<br/>"
        "• <b>Chapter 2 (Literature Review and Theoretical Foundations):</b> Reviews the chronological evolution of traffic control "
        "paradigms, evaluates AI and reinforcement learning methods, investigates IoT networking protocols (MQTT vs. CoAP vs. HTTP), "
        "explores WebSocket mechanics, and examines micro-simulation principles and kinematic clearance standards.<br/>"
        "• <b>Chapter 3 (System Architecture and Design Methodology):</b> Presents the comprehensive three-tier system blueprint, "
        "details the 5-agent pipeline input/output contracts, establishes the safety state machine, outlines emergency preemption logic, "
        "and defines the computer networking topology, MQTT schemas, WebSocket feeds, and hardware GPIO schematics.<br/>"
        "• <b>Chapter 4 (Implementation and Hardware-Software Integration):</b> Documents the technical implementation across SUMO/TraCI, "
        "FastAPI backend services, Pydantic data schemas, cognitive agent algorithms, ESP32 Arduino C++ firmware, and the React Cyber-Command dashboard.<br/>"
        "• <b>Chapter 5 (Experimental Results, Performance Analysis, and Discussion):</b> Evaluates empirical benchmarks across balanced, "
        "asymmetric surge, and emergency preemption scenarios; assesses delay, throughput, queue dissipation, network latency, and safety proofs.<br/>"
        "• <b>Chapter 6 (Conclusion and Future Scope):</b> Summarizes research contributions, discusses limitations, and outlines future "
        "research trajectories including edge computer vision, cellular V2X, and multi-intersection arterial synchronization."
    )
    elements.append(Paragraph(p15, styles['Body']))
    
    elements.append(PageBreak())
    return elements
