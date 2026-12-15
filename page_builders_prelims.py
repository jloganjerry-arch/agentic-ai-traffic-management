"""
Preliminaries Page Builders (Pages 1 to 8)
PSG Polytechnic College - Diploma in Computer Networking
"""

import os
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    Paragraph, PageBreak, Spacer, Table, TableStyle, Image, HRFlowable
)
import dissertation_content as dc

LOGO_PATH = r"c:\Traffic Project\report_assets\psg_logo.png"

def build_page_1(styles):
    """Page 1: Official White Cover Page"""
    elements = []
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT", styles['CoverTitle']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("Autonomous Next-Gen Smart City Traffic Signal Control & Cyber-Command 2.0", styles['CoverSub']))
    elements.append(Spacer(1, 16))
    
    elements.append(Paragraph("A PROJECT DISSERTATION", styles['CoverBold']))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("<i>Submitted in partial fulfillment of the requirements for the award of the diploma in</i>", styles['CoverBody']))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("DIPLOMA IN COMPUTER NETWORKING", styles['CoverBold']))
    elements.append(Spacer(1, 18))
    
    elements.append(Paragraph("<i>Submitted by</i>", styles['CoverBody']))
    elements.append(Spacer(1, 6))
    
    # Students Table
    student_data = [
        [Paragraph(f"<b>{s['name']}</b>", styles['CoverBody']), Paragraph(f"<b>({s['roll']})</b>", styles['CoverBody'])]
        for s in dc.STUDENTS
    ]
    t_students = Table(student_data, colWidths=[200, 100], hAlign='CENTER')
    t_students.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    elements.append(t_students)
    elements.append(Spacer(1, 14))
    
    elements.append(Paragraph("<i>Under the Guidance of</i>", styles['CoverBody']))
    elements.append(Paragraph("<b>Ms. P. ABIRAMI</b>", styles['CoverBold']))
    elements.append(Paragraph("Lecturer, Department of Computer Networking", styles['CoverBody']))
    elements.append(Spacer(1, 16))
    
    # Logo
    if os.path.exists(LOGO_PATH):
        elements.append(Image(LOGO_PATH, width=72, height=72))
    elements.append(Spacer(1, 12))
    
    elements.append(Paragraph("<b>DEPARTMENT OF COMPUTER NETWORKING</b>", styles['CoverBold']))
    elements.append(Paragraph("<b>PSG POLYTECHNIC COLLEGE</b>", styles['CoverBold']))
    elements.append(Paragraph("(Autonomous and an ISO 9001:2015 certified Institution)", styles['CoverBody']))
    elements.append(Paragraph("COIMBATORE – 641 004", styles['CoverBody']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("<b>APRIL / MAY 2026</b>", styles['CoverBold']))
    
    elements.append(PageBreak())
    return elements

def build_page_2(styles):
    """Page 2: Inner Title Page"""
    elements = []
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT", styles['CoverTitle']))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("Autonomous Next-Gen Smart City Traffic Signal Control & Cyber-Command 2.0", styles['CoverSub']))
    elements.append(Spacer(1, 25))
    
    elements.append(Paragraph("A PROJECT DISSERTATION", styles['CoverBold']))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("<i>Submitted by</i>", styles['CoverBody']))
    elements.append(Spacer(1, 10))
    
    # Students Table
    student_data = [
        [Paragraph(f"<b>{s['name']}</b>", styles['CoverBody']), Paragraph(f"<b>{s['roll']}</b>", styles['CoverBody'])]
        for s in dc.STUDENTS
    ]
    t_students = Table(student_data, colWidths=[220, 100], hAlign='CENTER')
    t_students.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t_students)
    elements.append(Spacer(1, 20))
    
    elements.append(Paragraph("<i>in partial fulfillment for the award of the diploma in</i>", styles['CoverBody']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("<b>DIPLOMA IN COMPUTER NETWORKING</b>", styles['CoverBold']))
    elements.append(Spacer(1, 25))
    
    elements.append(Paragraph("<b>Under the Guidance of:</b>", styles['CoverBody']))
    elements.append(Paragraph("<b>Ms. P. ABIRAMI</b>, Lecturer", styles['CoverBold']))
    elements.append(Paragraph("Department of Computer Networking", styles['CoverBody']))
    elements.append(Paragraph("PSG Polytechnic College, Coimbatore – 641 004", styles['CoverBody']))
    elements.append(Spacer(1, 30))
    
    if os.path.exists(LOGO_PATH):
        elements.append(Image(LOGO_PATH, width=65, height=65))
    elements.append(Spacer(1, 15))
    
    elements.append(Paragraph("<b>PSG POLYTECHNIC COLLEGE</b>", styles['CoverBold']))
    elements.append(Paragraph("(Autonomous and an ISO 9001:2015 certified Institution)", styles['CoverBody']))
    elements.append(Paragraph("COIMBATORE – 641 004", styles['CoverBody']))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("<b>ACADEMIC YEAR 2025–2026</b>", styles['CoverBold']))
    
    elements.append(PageBreak())
    return elements

def build_page_3(styles):
    """Page 3: Bonafide Certificate (Rules 1, 20)"""
    elements = []
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("PSG POLYTECHNIC COLLEGE, COIMBATORE – 641 004", styles['CertHeader']))
    elements.append(Paragraph("DEPARTMENT OF COMPUTER NETWORKING", styles['CertSub']))
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("BONAFIDE CERTIFICATE", styles['CertTitle']))
    elements.append(Spacer(1, 15))
    
    cert_text = (
        "This is to certify that this project dissertation entitled <b>\"AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR "
        "INTELLIGENT TRAFFIC MANAGEMENT\"</b> is the bonafide work of <b>JEEVAHARAN K (24DC17), MANIKANDAN D (24DC27), "
        "YOGESHWARAN P (24DC52), KRISHNAA SUBRAMANI (25CH08),</b> and <b>LOGAN JERRY J (25CH09)</b> who carried out the "
        "project work under my supervision in partial fulfillment of the requirements for the award of the "
        "<b>Diploma in Computer Networking</b> from <b>PSG Polytechnic College (Autonomous)</b>, Coimbatore – 641 004 "
        "during the academic year 2025–2026."
    )
    elements.append(Paragraph(cert_text, styles['CertBody']))
    elements.append(Spacer(1, 45))
    
    # Signature row 1: Guide and HOD
    sig_data_1 = [
        [
            Paragraph("<b>Ms. P. ABIRAMI</b><br/>Project Faculty Guide<br/>Lecturer, Dept. of Computer Networking<br/>PSG Polytechnic College", styles['CoverBody']),
            Paragraph("<b>Mrs. S. BRINDHA</b><br/>Head of the Department<br/>Dept. of Computer Networking<br/>PSG Polytechnic College", styles['CoverBody'])
        ]
    ]
    t_sig_1 = Table(sig_data_1, colWidths=[240, 240], hAlign='CENTER')
    t_sig_1.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_sig_1)
    elements.append(Spacer(1, 35))
    
    # Signature row 2: Principal
    sig_data_2 = [
        [
            Paragraph("<b>Dr. B. GIRIRAJ</b><br/>Principal<br/>PSG Polytechnic College, Coimbatore – 641 004", styles['CoverBody'])
        ]
    ]
    t_sig_2 = Table(sig_data_2, colWidths=[480], hAlign='CENTER')
    t_sig_2.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_sig_2)
    elements.append(Spacer(1, 40))
    
    elements.append(Paragraph("Submitted for the Board Examination held on: ____________________", styles['CoverBody']))
    elements.append(Spacer(1, 35))
    
    # Signature row 3: Examiners
    exam_data = [
        [
            Paragraph("<b>INTERNAL EXAMINER</b>", styles['CoverBold']),
            Paragraph("<b>EXTERNAL EXAMINER</b>", styles['CoverBold'])
        ]
    ]
    t_exam = Table(exam_data, colWidths=[240, 240], hAlign='CENTER')
    t_exam.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    elements.append(t_exam)
    
    elements.append(PageBreak())
    return elements

def build_page_4(styles):
    """Page 4: Acknowledgements (Rule 6 - strict order maintained)"""
    elements = []
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("ACKNOWLEDGEMENTS", styles['AckHeader']))
    elements.append(Spacer(1, 12))
    
    ack_1 = (
        "We wish to express our profound gratitude and heartfelt respect to our esteemed Principal, "
        "<b>Dr. B. GIRIRAJ</b>, Principal, PSG Polytechnic College, for his visionary leadership, continuous "
        "encouragement, and for granting us access to the exceptional academic and computational infrastructure that made "
        "this project dissertation possible."
    )
    elements.append(Paragraph(ack_1, styles['AckBody']))
    elements.append(Spacer(1, 10))
    
    ack_2 = (
        "We convey our sincere and deep-seated gratitude to <b>Mrs. S. BRINDHA</b>, Head of the Department, "
        "Department of Computer Networking, for her inspiring guidance, invaluable suggestions, constant academic support, "
        "and administrative facilitation throughout our course of study and project implementation."
    )
    elements.append(Paragraph(ack_2, styles['AckBody']))
    elements.append(Spacer(1, 10))
    
    ack_3 = (
        "We are immeasurably indebted to our respected project guide, <b>Ms. P. ABIRAMI</b>, Lecturer, "
        "Department of Computer Networking, for her extraordinary technical mentorship, meticulous reviews, patient advice, "
        "and relentless encouragement from the conceptual formulation of the multi-agent architecture to final hardware validation."
    )
    elements.append(Paragraph(ack_3, styles['AckBody']))
    elements.append(Spacer(1, 10))
    
    ack_4 = (
        "We also extend our earnest appreciation to all the faculty members and technical staff of the Department of "
        "Computer Networking and the Network Engineering Laboratories for providing laboratory testing facilities, "
        "instrumentation support, and high-speed local network benches."
    )
    elements.append(Paragraph(ack_4, styles['AckBody']))
    elements.append(Spacer(1, 10))
    
    ack_5 = (
        "Finally, we express our heartfelt love and indebtedness to our beloved parents and friends whose unwavering moral "
        "encouragement, sacrifices, and perpetual faith served as the cornerstone of our academic aspirations."
    )
    elements.append(Paragraph(ack_5, styles['AckBody']))
    elements.append(Spacer(1, 20))
    
    # Team Sign-off
    team_sign = [
        [Paragraph(f"<b>{s['name']}</b> ({s['roll']})", styles['CoverBody'])]
        for s in dc.STUDENTS
    ]
    t_team = Table(team_sign, colWidths=[350], hAlign='RIGHT')
    t_team.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    elements.append(t_team)
    
    elements.append(PageBreak())
    return elements

def build_page_5(styles):
    """Page 5: Synopsis (Part 1 - Rule 7)"""
    elements = []
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("SYNOPSIS", styles['SynHeader']))
    elements.append(Spacer(1, 12))
    
    syn_1 = (
        "<b>1. Background and Problem Context:</b><br/>"
        "Rapid urbanization and exponential vehicular motorization across contemporary metropolitan centers have placed "
        "unsustainable burdens on road transportation infrastructures. Urban intersections represent the acute throughput "
        "bottlenecks of road networks, where converging flows conflict in time and space. Conventional traffic signal control "
        "infrastructure overwhelmingly relies upon fixed-time electromechanical or pre-timed electronic controllers operating on "
        "historical split-cycle tables. Such rigid controllers are structurally incapable of adapting to asymmetric demand surges, "
        "random platoon arrivals, unexpected corridor incidents, or emergency vehicle transits. Consequently, conventional signals "
        "waste valuable green time on vacant approaches while heavily saturated opposing corridors suffer severe queue spillbacks, "
        "unproductive idling, excessive fuel burn, and heightened tailpipe emissions. While modern adaptive systems such as "
        "SCOOT and SCATS exist, their extreme capital expenditure, closed proprietary architectures, and reliance on central "
        "mainframe polling render them prohibitive for widespread municipal scaling."
    )
    elements.append(Paragraph(syn_1, styles['SynBody']))
    elements.append(Spacer(1, 10))
    
    syn_2 = (
        "<b>2. Proposed Agentic Multi-Agent Architecture:</b><br/>"
        "To decisively overcome these fundamental deficiencies, this dissertation presents the design, mathematical formulation, "
        "and physical hardware-in-the-loop implementation of an <b>Agentic AI-Driven Multi-Agent System for Intelligent Traffic "
        "Management</b>. Rather than adopting an opaque, uninterpretable deep reinforcement learning 'black box'—which carries "
        "grave risks of catastrophic forgetting and unprovable safety violations—the proposed platform decomposes traffic control "
        "cognition into a modular, transparent, and provably safe pipeline of five collaborative autonomous agents:<br/>"
        "• <b>1. Traffic Monitoring Agent (Perception):</b> Ingests real-time vehicular telemetry (speeds, counts, queue lengths, "
        "headways) from induction loops and simulation APIs at 1 Hz.<br/>"
        "• <b>2. Traffic Analysis Agent (Congestion Diagnosis):</b> Quantifies instantaneous approach densities, volume-to-capacity "
        "ratios, and Highway Capacity Manual (HCM) Level of Service (LOS A through F).<br/>"
        "• <b>3. Signal Optimization Agent (GLIDE Engine):</b> Executes dynamic green split allocation based on saturation flow "
        "equations, platoon extension thresholds, and dynamic minimum/maximum green bounds (10s to 60s).<br/>"
        "• <b>4. Supervisor Agent (Arbitration & Policy):</b> Enforces corridor fairness, monitors starvation counters to guarantee "
        "minor approach access, and executes 1-Click emergency vehicle corridor preemption locks.<br/>"
        "• <b>5. Traffic Safety Agent (Deterministic Gatekeeper):</b> The final intelligence authority enforcing mandatory physical "
        "safety constraints: mutual exclusion of conflicting green movements, dilemma zone speed boundaries, and non-negotiable "
        "clearance intervals (3.0s Yellow and 2.0s All-Red)."
    )
    elements.append(Paragraph(syn_2, styles['SynBody']))
    
    elements.append(PageBreak())
    return elements

def build_page_6(styles):
    """Page 6: Synopsis (Part 2 - Networking, Simulation, Hardware, & Key Results)"""
    elements = []
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("SYNOPSIS (CONTD.)", styles['SynHeader']))
    elements.append(Spacer(1, 12))
    
    syn_3 = (
        "<b>3. Computer Networking and IoT Telemetry Architecture:</b><br/>"
        "Reflecting the core domain of the <b>Diploma in Computer Networking</b> curriculum, the platform establishes an ultra-low-latency, "
        "distributed, publish/subscribe and streaming networking fabric connecting simulation engines, backend microservices, tactical "
        "dashboards, and edge microcontrollers:<br/>"
        "• <b>MQTT Protocol over TCP/IP:</b> Utilizing Eclipse Mosquitto on port 1883 with QoS Level 1, the backend publishes signal state "
        "transitions to topic <code>traffic/signals/control</code> and receives telemetry acknowledgments on <code>traffic/esp32/ack</code>.<br/>"
        "• <b>WebSocket Full-Duplex Streaming:</b> An asynchronous FastAPI server broadcasts 50ms real-time telemetry frames over RFC 6455 "
        "WebSockets to the React-based 'Cyber-Command 2.0' tactical cockpit, delivering zero-polling live situational awareness.<br/>"
        "• <b>Edge Hardware Integration:</b> A physical <b>ESP32 Dev Module</b> microcontroller connects via IEEE 802.11 b/g/n Wi-Fi, "
        "executing non-blocking state loops to drive a physical 12-LED 4-way intersection model while transmitting 1-second system heartbeats."
    )
    elements.append(Paragraph(syn_3, styles['SynBody']))
    elements.append(Spacer(1, 10))
    
    syn_4 = (
        "<b>4. Micro-Simulation and Test Bench Configuration:</b><br/>"
        "The system is rigorously interfaced with <b>Eclipse SUMO (Simulation of Urban MObility)</b> via the <b>TraCI (Traffic Control "
        "Interface)</b> TCP socket protocol on port 8813. Realistic urban traffic demand curves—incorporating stochastic arrivals, "
        "multi-class vehicular dynamics (passenger cars, buses, heavy trucks, motorcycles), and emergency vehicles—are simulated over "
        "continuous 2-hour stress cycles."
    )
    elements.append(Paragraph(syn_4, styles['SynBody']))
    elements.append(Spacer(1, 10))
    
    syn_5 = (
        "<b>5. Experimental Validation and Key Quantitative Achievements:</b><br/>"
        "Empirical benchmarks across low, medium, peak, and emergency demand profiles demonstrate compelling performance gains:<br/>"
        "• <b>Average Commuter Delay Reduction:</b> Decreased vehicle delay from 94.2 seconds under fixed-time control to <b>43.1 seconds</b> "
        "under Agentic MAS, representing a dramatic <b>54.2% reduction</b> during peak congestion.<br/>"
        "• <b>Accelerated Queue Dissipation:</b> Heavy approach queues dissipated <b>52.6% faster</b> (45s vs. 95s) following arterial inflow bursts.<br/>"
        "• <b>Throughput Improvement:</b> Total intersection throughput expanded from 1,040 veh/hr to <b>1,336 veh/hr (+28.5%)</b>.<br/>"
        "• <b>Network Protocol Latency:</b> Measured round-trip MQTT publish-to-actuation latency averaged <b>24.5 ms</b>, while WebSocket "
        "streaming jitter remained under <b>3.2 ms</b>.<br/>"
        "• <b>Deterministic Safety Invariants:</b> Across 10,000 automated phase transitions, <b>zero mutual exclusion conflicts</b> occurred, "
        "and mandatory 3s Yellow and 2s All-Red clearances were maintained with 100% mathematical fidelity, even under operator overrides.<br/>"
        "• <b>Watchdog Fail-Safe:</b> When simulated network outages were triggered, the ESP32 hardware cleanly transitioned into a 4-way "
        "amber flashing fail-safe state within <b>185 ms</b>, fully within the 200 ms safety threshold."
    )
    elements.append(Paragraph(syn_5, styles['SynBody']))
    elements.append(Spacer(1, 10))
    
    syn_6 = (
        "<b>6. Conclusion:</b> The research proves that decentralized agentic AI combined with low-overhead IoT networking protocols offers "
        "a scalable, production-grade, and cost-effective paradigm for next-generation smart city traffic signal automation."
    )
    elements.append(Paragraph(syn_6, styles['SynBody']))
    
    elements.append(PageBreak())
    return elements

def build_page_7(styles):
    """Page 7: Contents / Table of Contents (Rules 2, 4, 5, 15)"""
    elements = []
    elements.append(Spacer(1, 5))
    elements.append(Paragraph("CONTENTS", styles['TOCHeader']))
    elements.append(Spacer(1, 6))
    
    # Table Header (Rule 4: "CHAPTER" left, "Page No." right)
    toc_data = [
        [Paragraph("<b>CHAPTER</b>", styles['TOCRowBold']), Paragraph("<b>Page No.</b>", styles['CoverBold'])]
    ]
    
    toc_style_reg = ParagraphStyle('TOCReg', parent=styles['TOCRow'], fontSize=7.8, leading=10.2)
    toc_style_bold = ParagraphStyle('TOCBold', parent=styles['TOCRowBold'], fontSize=8.0, leading=10.5)
    
    for title, pg in dc.TOC_ITEMS:
        is_chapter = title.startswith("CHAPTER") or title in ["BONAFIDE CERTIFICATE", "ACKNOWLEDGEMENTS", "SYNOPSIS", "LIST OF TABLES", "LIST OF FIGURES", "REFERENCES / BIBLIOGRAPHY", "APPENDIX: SAMPLE TELEMETRY DATA, PROTOCOL SCHEMAS, AND SYSTEM LOGS"]
        p_style = toc_style_bold if is_chapter else toc_style_reg
        
        # Leader dots calculation
        dots = ". " * int((420 - len(title)*5.2) / 9.5)
        display_title = f"{title} {dots}" if not is_chapter else f"<b>{title}</b>"
        
        toc_data.append([
            Paragraph(display_title, p_style),
            Paragraph(str(pg), toc_style_bold if is_chapter else toc_style_reg)
        ])
        
    t_toc = Table(toc_data, colWidths=[415, 65], hAlign='CENTER')
    t_toc.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 0.8, colors.HexColor('#0F172A')),
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0.8),
        ('TOPPADDING', (0,0), (-1,-1), 0.8),
    ]))
    elements.append(t_toc)
    
    elements.append(PageBreak())
    return elements

def build_page_8(styles):
    """Page 8: List of Tables & List of Figures (Academic Standard)"""
    elements = []
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("LIST OF TABLES", styles['TOCHeader']))
    elements.append(Spacer(1, 8))
    
    t_data = [[Paragraph("<b>Table No.</b>", styles['TOCRowBold']), Paragraph("<b>Table Title</b>", styles['TOCRowBold']), Paragraph("<b>Page</b>", styles['CoverBold'])]]
    for num, title, pg in dc.LIST_OF_TABLES:
        t_data.append([
            Paragraph(f"<b>{num}</b>", styles['TOCRowBold']),
            Paragraph(title, styles['TOCRow']),
            Paragraph(str(pg), styles['CoverBody'])
        ])
    table_list = Table(t_data, colWidths=[65, 360, 55], hAlign='CENTER')
    table_list.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 1.0, colors.HexColor('#0F172A')),
        ('ALIGN', (2,0), (2,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.8),
        ('TOPPADDING', (0,0), (-1,-1), 1.8),
    ]))
    elements.append(table_list)
    elements.append(Spacer(1, 18))
    
    elements.append(Paragraph("LIST OF FIGURES", styles['TOCHeader']))
    elements.append(Spacer(1, 8))
    
    f_data = [[Paragraph("<b>Figure No.</b>", styles['TOCRowBold']), Paragraph("<b>Figure Caption</b>", styles['TOCRowBold']), Paragraph("<b>Page</b>", styles['CoverBold'])]]
    for num, cap, pg in dc.LIST_OF_FIGURES:
        f_data.append([
            Paragraph(f"<b>{num}</b>", styles['TOCRowBold']),
            Paragraph(cap, styles['TOCRow']),
            Paragraph(str(pg), styles['CoverBody'])
        ])
    fig_list = Table(f_data, colWidths=[65, 360, 55], hAlign='CENTER')
    fig_list.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 1.0, colors.HexColor('#0F172A')),
        ('ALIGN', (2,0), (2,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.8),
        ('TOPPADDING', (0,0), (-1,-1), 1.8),
    ]))
    elements.append(fig_list)
    
    elements.append(PageBreak())
    return elements
