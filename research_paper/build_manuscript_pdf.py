"""Build 6-page IEEE two-column PDF manuscript matching reference format (2025385132.pdf)."""

from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate,
    PageTemplate,
    Frame,
    Paragraph,
    Spacer,
    Image,
    Table,
    TableStyle,
    NextPageTemplate,
    FrameBreak,
    KeepTogether,
)

BASE_DIR = Path(r"C:\Traffic Project\research_paper")
FIG_DIR = BASE_DIR / "figures"
OUT_PDF = BASE_DIR / "journal_manuscript_draft.pdf"

PAGE_W, PAGE_H = letter  # 8.5 x 11 in = 612 x 792 pt
MARGIN_L = 0.56 * inch
MARGIN_R = 0.56 * inch
MARGIN_T = 0.52 * inch
MARGIN_B = 0.52 * inch
COL_GAP = 0.22 * inch
FULL_W = PAGE_W - MARGIN_L - MARGIN_R
COL_W = (FULL_W - COL_GAP) / 2.0
BODY_H = PAGE_H - MARGIN_T - MARGIN_B


def make_styles():
    s = {}
    s["Title"] = ParagraphStyle(
        "Title", fontName="Times-Roman", fontSize=19.5, leading=22.5,
        alignment=TA_CENTER, spaceAfter=6,
    )
    s["AuthName"] = ParagraphStyle(
        "AuthName", fontName="Times-Bold", fontSize=9.5, leading=11.0, alignment=TA_CENTER,
    )
    s["AuthDept"] = ParagraphStyle(
        "AuthDept", fontName="Times-Italic", fontSize=8.5, leading=10.0, alignment=TA_CENTER,
    )
    s["AuthOrg"] = ParagraphStyle(
        "AuthOrg", fontName="Times-Roman", fontSize=8.5, leading=10.0, alignment=TA_CENTER,
    )
    s["AuthEmail"] = ParagraphStyle(
        "AuthEmail", fontName="Times-Roman", fontSize=7.8, leading=9.5, alignment=TA_CENTER,
    )
    s["Abstract"] = ParagraphStyle(
        "Abstract", fontName="Times-Bold", fontSize=8.7, leading=10.2,
        alignment=TA_JUSTIFY, spaceAfter=3.5,
    )
    s["Keywords"] = ParagraphStyle(
        "Keywords", fontName="Times-Bold", fontSize=8.7, leading=10.2,
        alignment=TA_JUSTIFY, spaceAfter=4.5,
    )
    s["Sec"] = ParagraphStyle(
        "Sec", fontName="Times-Roman", fontSize=9.6, leading=11.2,
        alignment=TA_CENTER, spaceBefore=5.5, spaceAfter=2.5, keepWithNext=True,
    )
    s["SubSec"] = ParagraphStyle(
        "SubSec", fontName="Times-Italic", fontSize=9.3, leading=10.8,
        alignment=TA_LEFT, spaceBefore=4.0, spaceAfter=1.8, keepWithNext=True,
    )
    s["Body"] = ParagraphStyle(
        "Body", fontName="Times-Roman", fontSize=9.1, leading=10.5,
        alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=2.6,
    )
    s["Bullet"] = ParagraphStyle(
        "Bullet", fontName="Times-Roman", fontSize=9.0, leading=10.3,
        alignment=TA_JUSTIFY, leftIndent=8, firstLineIndent=0, spaceAfter=2.0,
    )
    s["FigCap"] = ParagraphStyle(
        "FigCap", fontName="Times-Roman", fontSize=7.9, leading=9.2,
        alignment=TA_CENTER, spaceBefore=1.5, spaceAfter=4.0,
    )
    s["EqText"] = ParagraphStyle(
        "EqText", fontName="Times-Italic", fontSize=8.5, leading=10.0, alignment=TA_CENTER,
    )
    s["EqNum"] = ParagraphStyle(
        "EqNum", fontName="Times-Roman", fontSize=8.5, leading=10.0, alignment=TA_RIGHT,
    )
    s["AlgHdr"] = ParagraphStyle(
        "AlgHdr", fontName="Times-Bold", fontSize=8.2, leading=9.5, alignment=TA_LEFT,
    )
    s["AlgBody"] = ParagraphStyle(
        "AlgBody", fontName="Times-Roman", fontSize=7.7, leading=8.9, alignment=TA_LEFT, spaceAfter=0.8,
    )
    s["TblTitle"] = ParagraphStyle(
        "TblTitle", fontName="Times-Roman", fontSize=8.2, leading=9.5,
        alignment=TA_CENTER, spaceBefore=2, spaceAfter=1, keepWithNext=True,
    )
    s["TblSub"] = ParagraphStyle(
        "TblSub", fontName="Times-Roman", fontSize=7.8, leading=9.0,
        alignment=TA_CENTER, spaceAfter=2.5, keepWithNext=True,
    )
    s["TblHdr"] = ParagraphStyle(
        "TblHdr", fontName="Times-Bold", fontSize=6.9, leading=8.0, alignment=TA_CENTER,
    )
    s["TblHdrL"] = ParagraphStyle(
        "TblHdrL", fontName="Times-Bold", fontSize=6.9, leading=8.0, alignment=TA_LEFT,
    )
    s["TblCell"] = ParagraphStyle(
        "TblCell", fontName="Times-Roman", fontSize=6.8, leading=7.8, alignment=TA_CENTER,
    )
    s["TblCellL"] = ParagraphStyle(
        "TblCellL", fontName="Times-Roman", fontSize=6.8, leading=7.8, alignment=TA_LEFT,
    )
    s["Ref"] = ParagraphStyle(
        "Ref", fontName="Times-Roman", fontSize=7.7, leading=8.8,
        alignment=TA_JUSTIFY, leftIndent=16, firstLineIndent=-16, spaceAfter=1.6,
    )
    return s


def eq_block(st, eq_html, num):
    t = Table(
        [[Paragraph(eq_html, st["EqText"]), Paragraph(f"({num})", st["EqNum"])]],
        colWidths=[COL_W - 0.34 * inch, 0.34 * inch],
    )
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 1),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1),
    ]))
    return KeepTogether([t, Spacer(1, 2)])


def fig_block(st, img_name, cap_text, w_in=3.36, h_in=None):
    p_path = FIG_DIR / img_name
    from PIL import Image as PILImage
    with PILImage.open(p_path) as im:
        iw, ih = im.size
    w_pt = w_in * inch
    h_pt = (h_in * inch) if h_in else w_pt * (ih / iw)
    img = Image(str(p_path), width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return KeepTogether([Spacer(1, 2), img, Paragraph(cap_text, st["FigCap"])])


def alg_block(st, title, lines):
    rows = [[Paragraph(title, st["AlgHdr"])]]
    body_flow = [Paragraph(ln, st["AlgBody"]) for ln in lines]
    rows.append([body_flow])
    t = Table(rows, colWidths=[COL_W - 0.04 * inch])
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, 1), (-1, 1), 1.0, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    return KeepTogether([Spacer(1, 2), t, Spacer(1, 3.5)])


def author_cell(st, name):
    return [
        Paragraph(name, st["AuthName"]),
        Paragraph("Department of Computer Networking", st["AuthDept"]),
        Paragraph("PSG Polytechnic College", st["AuthOrg"]),
        Paragraph("Coimbatore, Tamil Nadu, India", st["AuthOrg"]),
        Paragraph("[Institutional Email – To Be Confirmed]", st["AuthEmail"]),
    ]


def build_pdf():
    st = make_styles()

    # Measure top header height dynamically using a dummy wrap? Fixed calibrated height:
    # Title (2 lines ~48pt) + row1 (~58pt) + row2 (~58pt) + padding = ~172pt = 2.39 in
    HDR_H = 2.34 * inch
    P1_BODY_H = BODY_H - HDR_H - 0.08 * inch

    # Page 5 top band for Table I + Table II cleanly without overlap
    T_BAND_H = 5.34 * inch
    P5_BOT_H = BODY_H - T_BAND_H - 0.12 * inch

    doc = BaseDocTemplate(
        str(OUT_PDF),
        pagesize=letter,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title="Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management",
    )

    f_p1_hdr = Frame(MARGIN_L, PAGE_H - MARGIN_T - HDR_H, FULL_W, HDR_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1_hdr")
    f_p1_l = Frame(MARGIN_L, MARGIN_B, COL_W, P1_BODY_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1_l")
    f_p1_r = Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_B, COL_W, P1_BODY_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1_r")

    f_2c_l = Frame(MARGIN_L, MARGIN_B, COL_W, BODY_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="c2_l")
    f_2c_r = Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_B, COL_W, BODY_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="c2_r")

    f_p5_top = Frame(MARGIN_L, PAGE_H - MARGIN_T - T_BAND_H, FULL_W, T_BAND_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p5_top")
    f_p5_l = Frame(MARGIN_L, MARGIN_B, COL_W, P5_BOT_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p5_l")
    f_p5_r = Frame(MARGIN_L + COL_W + COL_GAP, MARGIN_B, COL_W, P5_BOT_H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p5_r")

    doc.addPageTemplates([
        PageTemplate(id="FirstPage", frames=[f_p1_hdr, f_p1_l, f_p1_r]),
        PageTemplate(id="TwoCol", frames=[f_2c_l, f_2c_r]),
        PageTemplate(id="TableTop", frames=[f_p5_top, f_p5_l, f_p5_r]),
    ])

    story = []
    # Switch from FirstPage to TwoCol once page 1 overflows
    story.append(NextPageTemplate("TwoCol"))

    # --- PAGE 1 HEADER FRAME ---
    story.append(Paragraph("Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management", st["Title"]))
    t_a1 = Table(
        [[author_cell(st, "Jeevaharan K"), author_cell(st, "Manikandan D"), author_cell(st, "Yogeshwaran P")]],
        colWidths=[FULL_W / 3.0] * 3,
    )
    t_a1.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t_a1)

    t_a2 = Table(
        [[author_cell(st, "Krishnaa Subramani"), author_cell(st, "Logan Jerry J")]],
        colWidths=[FULL_W * 0.36, FULL_W * 0.36],
        hAlign="CENTER",
    )
    t_a2.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(t_a2)
    story.append(FrameBreak())  # Move cleanly into p1_l!

    # --- ABSTRACT & KEYWORDS ---
    story.append(Paragraph(
        "<i><b>Abstract—</b></i>Conventional fixed-time traffic signal controllers struggle with directional demand asymmetry and non-stationary peak surges, resulting in avoidable vehicular waiting times, fuel-wasting speed fluctuations, and intersection queue spillback. This study presents an end-to-end Agentic AI-driven four-agent traffic signal control architecture that couples microscopic traffic simulation (Eclipse SUMO 1.27.1 via TraCI) with a structured Monitoring–Analysis–Optimization–Supervisor decision pipeline, Green Link Determining (GLIDE)-inspired dynamic phase timing, and synchronized MQTT-based edge communication targeting ESP32 controllers. A unified six-phase signal sequence with deterministic 3 s yellow and 2 s all-red clearance intervals eliminates phase-skipping conflicts across simulation and control layers. In software-level MQTT and Mosquitto verification, command deduplication, unique command_id correlation, actual round-trip latency measurement, heartbeat tracking, and a 15 s communication-loss failsafe watchdog were implemented, while physical ESP32 hardware actuation and junction-internal collision checking (collision.check-junctions = false) remain unverified. Across 90 paired SUMO runs (3 scenarios × 3 controllers × 10 random seeds) with strict vehicle conservation and zero teleports, the four-agent adaptive controller reduced complete-trip waiting time by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak surge) relative to an uncalibrated 35 s/35 s fixed-time baseline (p &lt; 0.000001). Against a scenario-calibrated Webster fixed-time baseline, the adaptive controller significantly outperformed during non-stationary peak surges (-6.68% trip wait, p = 0.001883; -10.80% time loss, p = 0.000021), whereas calibrated Webster timing retained superiority under stationary unequal demand (+45.39% adaptive wait penalty, p = 0.000001).",
        st["Abstract"],
    ))
    story.append(Paragraph(
        "<i><b>Keywords—</b></i>Adaptive Traffic Signal Control, Multi-Agent Systems, SUMO, TraCI, GLIDE Timing, Webster's Method, MQTT Protocol, ESP32 Failsafe.",
        st["Keywords"],
    ))

    # --- I. INTRODUCTION ---
    story.append(Paragraph("I. INTRODUCTION", st["Sec"]))
    story.append(Paragraph(
        "Rapid urban motorization places severe strain on isolated signalized intersections, where static pre-timed phase schedules cannot accommodate shifting directional splits or sudden rush-hour demand waves [1]. Under conventional fixed-time operation, unused green intervals are wasted on empty approaches while opposing queues grow unchecked, inflating stopped delay, intersection time loss, and corridor emissions [1], [2]. Responsive signalization addresses these losses by adjusting green durations continuously to observed vehicle arrivals and queue accumulation [3]–[5].",
        st["Body"],
    ))
    story.append(Paragraph(
        "Deploying intelligent signal control reliably raises three engineering challenges beyond timing optimization itself. First, monolithic control scripts mix raw sensor polling, heuristic timing arithmetic, and phase-actuation logic, obscuring policy bounds and complicating safety verification [6], [7]. Second, research prototypes frequently compare adaptive algorithms only against uncalibrated fixed timers rather than mathematically tuned static splits such as Webster's minimum-delay formulation [2], [16], leaving unclear whether gains stem from dynamic responsiveness or merely correcting poor static cycle splits. Third, bridging software simulation to low-cost microcontroller hardware via Internet of Things (IoT) messaging requires strict state synchronization, command correlation, and failsafe recovery under broker or wireless disconnection [14], [15].",
        st["Body"],
    ))
    story.append(Paragraph(
        "To address these challenges, this paper designs, integrates, and rigorously evaluates an Agentic AI-driven multi-agent traffic signal control system implemented for a four-way signalized intersection. Using Eclipse SUMO 1.27.1 [9] and the Traffic Control Interface (TraCI) [8] as a deterministic closed-loop plant, four specialized software agents—Monitoring, Analysis, Optimization, and Supervisor—execute every three simulation steps to compute demand-weighted corridor splits bounded by explicit policy guardrails. Second-by-second green progression is refined through GLIDE-style [5] platoon extension, gap-out termination, and opposing-queue truncation across a uniform six-phase signal program (NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED). In parallel, an event-deduplicated Mosquitto MQTT bridge and a 12-GPIO ESP32 firmware target implement correlated round-trip latency tracking and communication-loss watchdog recovery.",
        st["Body"],
    ))
    story.append(Paragraph(
        "Our key contributions are threefold: (1) a modular four-agent decision pipeline coupled with GLIDE dynamic phase actuation and a unified six-phase clearance sequence enforcing zero conflicting green states; (2) a synchronized backend-to-ESP32 MQTT communication contract featuring unique command_id correlation, genuine round-trip latency logging, heartbeat monitoring, and a 15 s watchdog transitioning safely to ALL_RED (software-side verified via Mosquitto; physical hardware pending); and (3) a paired 90-run SUMO experimental evaluation spanning balanced, stationary asymmetric, and non-stationary peak-surge demands across 10 independent seeds against both uncalibrated fixed-time and scenario-calibrated Webster baselines [2], validated under Holm-Bonferroni [18], exact Wilcoxon signed-rank [19], and [0, 3600) s common-window robustness checks.",
        st["Body"],
    ))

    # --- II. RELATED WORKS ---
    story.append(Paragraph("II. RELATED WORKS", st["Sec"]))
    story.append(Paragraph(
        "Research relevant to deployable intelligent signal control spans classical traffic-responsive systems, distributed multi-agent architectures, and IoT hardware synchronization protocols.",
        st["Body"],
    ))
    story.append(Paragraph("A. Classical and Adaptive Traffic Signal Control", st["SubSec"]))
    story.append(Paragraph(
        "Foundational fixed-time signal design relies on Webster's delay-minimization model [2] and Highway Capacity / Signal Timing guidelines [16], which derive optimal cycle lengths and phase splits from stationary lane-group saturation flows and arrival ratios. While near-optimal under steady demands, fixed plans degrade rapidly when directional ratios shift [1]. Deployed adaptive systems overcome static limits through real-time detection: SCATS selects and adjusts splits across coordinated hierarchies using degree-of-saturation estimates [3]; SCOOT performs frequent incremental updates to splits, offsets, and cycle times from cyclic flow profiles [4]; and Singapore's GLIDE system adapts green intervals dynamically using loop occupancy, gap-out detection, and platoon extensions [5]. In analytical queue control, Varaiya's Max-Pressure policy [13] achieves throughput optimality in general networks using local queue-pressure differentials.",
        st["Body"],
    ))
    story.append(Paragraph("B. Multi-Agent Systems in Traffic Management", st["SubSec"]))
    story.append(Paragraph(
        "Viewing intersections and functional control stages as autonomous software agents enables separation of sensing, interpretation, decision, and constraint enforcement [6], [7]. Extensive surveys review reinforcement learning and multi-agent coordination for traffic signal control (MARL) [10]–[12], [17], where decentralized deep Q-networks and actor-critic agents learn timing policies directly in SUMO/TraCI environments [8], [9], [11]. However, systematic reviews note that learning-based controllers often suffer from non-stationarity, sparse safety guarantees, and inconsistent comparison against well-calibrated classical baselines [12], [17].",
        st["Body"],
    ))
    story.append(Paragraph("C. IoT Middleware and Hardware Synchronization", st["SubSec"]))
    story.append(Paragraph(
        "Bridging supervisory traffic logic to roadside signal controllers requires lightweight, deterministic telemetry. MQTT [15] is widely adopted for urban IoT traffic prototypes due to low framing overhead, Quality of Service (QoS 1) delivery assurance, and Last Will and Testament (LWT) disconnect notification [14]. Zitouni et al. [14] modeled and evaluated MQTT-based urban traffic-light control, highlighting latency sensitivity and broker reliability as prerequisites for hardware-in-the-loop operation.",
        st["Body"],
    ))
    story.append(Paragraph("D. Synthesis and Research Gap", st["SubSec"]))
    story.append(Paragraph(
        "Although multi-agent SUMO controllers [11], [17] and MQTT signal prototypes [14] are well studied independently, student and prototype deployments frequently omit three methodological safeguards: (1) strict parity against scenario-calibrated Webster static splits [2] alongside naive fixed-time baselines, (2) paired multi-seed evaluation with family-wise error control [18] and common-window isolation against tail-drainage bias, and (3) explicit audit separation between verified software protocol behavior and unverified physical hardware or internal-junction collision checks. This study closes those gaps transparently.",
        st["Body"],
    ))

    # --- III. SYSTEM ARCHITECTURE ---
    story.append(Paragraph("III. SYSTEM ARCHITECTURE", st["Sec"]))
    story.append(Paragraph("A. Overview", st["SubSec"]))
    story.append(Paragraph(
        "The proposed platform organizes traffic sensing, multi-agent reasoning, and signal actuation into a three-layer architecture, illustrated in Fig. 1. Layer 1 runs the microscopic SUMO 1.27.1 simulation and exposes second-by-second vehicle telemetry via TraCI subscriptions. Layer 2 executes the four-agent pipeline (Monitoring → Analysis → Optimization → Supervisor) paired with second-level GLIDE phase refinement. Layer 3 enforces the synchronized six-phase signal program in SUMO while publishing deduplicated JSON commands across a Mosquitto MQTT broker (:1883) to an ESP32 edge controller target and a FastAPI/React Cyber-Command operator dashboard.",
        st["Body"],
    ))
    story.append(fig_block(
        st, "fig1_system_architecture.png",
        "Fig. 1. Three-layer system architecture integrating SUMO/TraCI simulation, the four-agent adaptive pipeline with GLIDE timing, and the MQTT/ESP32 control layer.",
        w_in=3.34,
    ))
    story.append(Paragraph("B. Multi-Agent Pipeline Components", st["SubSec"]))
    story.append(Paragraph(
        "Fig. 2 details the four sequential software agents and their binding to the six-phase signal state machine:",
        st["Body"],
    ))
    story.append(fig_block(
        st, "fig2_four_agent_pipeline.png",
        "Fig. 2. Four-agent sequential decision pipeline coupled to the synchronized six-phase signal sequence.",
        w_in=3.34,
    ))
    for pfx, bdy in [
        ("1) Agent 1 — Traffic Monitoring Agent (agent-1): ", "Ingests raw TrafficState snapshots at each evaluation step and aggregates per-approach (North, South, East, West) vehicle counts, halting counts (speed &lt; 0.1 m/s), spatial queue proxies, average speeds, measured vehicle waiting times, and edge densities (veh/km)."),
        ("2) Agent 2 — Traffic Analysis Agent (agent-2): ", "Assigns approach congestion severity (LOW, MEDIUM, HIGH), ranks all four arms by (density, avg_wait_s, queue_m), identifies the primary bottleneck direction, and emits structured reasoning summaries."),
        ("3) Agent 3 — Signal Optimization Agent (agent-3): ", "Evaluates a normalized four-factor congestion score per approach using genuine SUMO waiting times and computes corridor green allocations (north_south_green, east_west_green) with congested-lane priority boosting."),
        ("4) Agent 4 — Supervisor Agent (agent-4): ", "Validates proposed durations against explicit policy bounds (10 s ≤ green ≤ 90 s), checks emergency-preemption flags (none injected in Stage 4 passenger-car runs), and emits an authorization verdict (APPROVED or REJECTED_OUT_OF_BOUNDS) with executed_on_hardware gating before updating pending cycle targets."),
    ]:
        story.append(Paragraph(f"<i>{pfx}</i>{bdy}", st["Bullet"]))

    story.append(Paragraph("C. Closed-Loop Data Flow", st["SubSec"]))
    story.append(Paragraph(
        "Every 1.0 s simulation step, TraCI vehicle and edge subscriptions gather kinematic telemetry across incoming edges (N_in, S_in, E_in, W_in). At every third simulation step (step_id mod 3 = 1), a TrafficState snapshot with unique decision_id traverses Agents 1–4. Approved corridor durations update pending_ns_green and pending_ew_green without abruptly aborting active yellow or all-red intervals; they take effect at the next NS_GREEN or EW_GREEN entry and are continuously refined at 1 Hz by GLIDE rules via traci.trafficlight.setPhaseDuration.",
        st["Body"],
    ))
    story.append(Paragraph("D. Safety and Scope Constraints", st["SubSec"]))
    story.append(Paragraph(
        "To guarantee operational fairness and transparent safety reporting across all controllers, both baselines and the adaptive controller share an identical six-phase Traffic Light System (TLS) state machine incorporating deterministic 3.0 s yellow (NS_YELLOW, EW_YELLOW) and 2.0 s all-red (ALL_RED) clearance phases (sem5_eval_6phase). Mutual exclusion is checked on every step via NS_LINK_INDICES ({0..3, 8..11}) and EW_LINK_INDICES ({4..7, 12..15}), verifying conflict_green_steps = 0. Crucially, in the audited Semester 5 system, no separate Agent 5 physical collision-prediction layer or live weather sensor feed is active; adaptive yellow extension based on live weather inputs is explicitly excluded from claims.",
        st["Body"],
    ))

    # --- IV. METHODOLOGY AND ALGORITHMS ---
    story.append(Paragraph("IV. METHODOLOGY AND ALGORITHMS", st["Sec"]))
    story.append(Paragraph(
        "The control methodology targets four engineering objectives: (1) responsive adaptation to directional asymmetry and non-stationary traffic surges, (2) strict intergreen safety preservation without phase-skipping artifacts, (3) bounded cycle governance preventing opposing-corridor starvation, and (4) mathematically consistent static benchmarking via constrained Webster timing.",
        st["Body"],
    ))
    story.append(Paragraph("A. Multi-Factor Congestion Scoring and Corridor Split", st["SubSec"]))
    story.append(Paragraph(
        "For each incoming approach <i>a</i> ∈ {N, S, E, W} at pipeline evaluation step <i>k</i>, Agent 3 normalizes four SUMO-derived telemetry terms—density <i>D<sub>a</sub></i> (veh/km), stage-2 approach queue proxy <i>Q<sub>a</sub></i> = 5.0·<i>H<sub>a</sub></i> (m), genuine mean waiting time <i>W<sub>a</sub></i> (s), and active approach vehicle count <i>N<sub>a</sub></i>—according to (1):",
        st["Body"],
    ))
    story.append(eq_block(st, "D<sub>a</sub>* = min(1, D<sub>a</sub>/60),  Q<sub>a</sub>* = min(1, Q<sub>a</sub>/50),  W<sub>a</sub>* = min(1, W<sub>a</sub>/60),  N<sub>a</sub>* = min(1, N<sub>a</sub>/40)", 1))
    story.append(Paragraph("A convex combination weights spatial density and queue accumulation most heavily while incorporating delay and volume in (2):", st["Body"]))
    story.append(eq_block(st, "S<sub>a</sub> = 0.35·D<sub>a</sub>* + 0.30·Q<sub>a</sub>* + 0.20·W<sub>a</sub>* + 0.15·N<sub>a</sub>*", 2))
    story.append(Paragraph("Approaches experiencing severe queue formation (<i>Q<sub>a</sub></i> ≥ 25.0 m) or elevated density (<i>D<sub>a</sub></i> ≥ 35.0 veh/km) receive an explicit priority boost <i>I</i><sub>cong</sub>(<i>a</i>) clamped to unit range in (3):", st["Body"]))
    story.append(eq_block(st, "S'<sub>a</sub> = round<sub>2</sub>( min(1.0, S<sub>a</sub> + 0.25 · I[Q<sub>a</sub> ≥ 25.0 ∨ D<sub>a</sub> ≥ 35.0]) )", 3))
    story.append(Paragraph("Approach target green durations <i>g<sub>a</sub></i> and paired corridor allocations are then derived in (4):", st["Body"]))
    story.append(eq_block(st, "g<sub>a</sub> = max(15, min(75, int(15 + 50·S'<sub>a</sub>))),  g<sub>NS</sub> = max(g<sub>N</sub>, g<sub>S</sub>),  g<sub>EW</sub> = max(g<sub>E</sub>, g<sub>W</sub>)", 4))
    story.append(Paragraph(
        "Supervisor Agent 4 validates 10 ≤ <i>g</i><sub>NS</sub>, <i>g</i><sub>EW</sub> ≤ 90 s before authorizing pending_ns_green and pending_ew_green, which are clamped to [15, 65] s when instantiated at green-phase onset.",
        st["Body"],
    ))

    story.append(Paragraph("B. GLIDE Dynamic Phase Control and Queue Metric", st["SubSec"]))
    story.append(Paragraph(
        "During every 1.0 s step within NS_GREEN or EW_GREEN, the controller counts active-corridor vehicles (<i>V</i><sub>act</sub>), active halted vehicles (<i>H</i><sub>act</sub>), approaching vehicles (<i>A</i><sub>act</sub> = max(0, <i>V</i><sub>act</sub> − <i>H</i><sub>act</sub>)), opposing vehicles (<i>V</i><sub>opp</sub>), and opposing halted vehicles (<i>H</i><sub>opp</sub>). Given elapsed green <i>t</i><sub>el</sub> and remaining scheduled green <i>t</i><sub>rem</sub>, the dynamic demand requirement is computed in (5):",
        st["Body"],
    ))
    story.append(eq_block(st, "r<sub>need</sub> = clip( round(2.0·H<sub>act</sub> + 1.5·A<sub>act</sub> + 4), max(0, 15 − t<sub>el</sub>), max(0, 65 − t<sub>el</sub>) )", 5))
    story.append(Paragraph(
        "When approaching platoons near phase expiry (<i>t</i><sub>rem</sub> ≤ 8 s) and opposing queues remain bounded, a single 4 s extension fires per green phase under (6):",
        st["Body"],
    ))
    story.append(eq_block(st, "(A<sub>act</sub> ≥ 2 ∨ V<sub>act</sub> ≥ 3) ∧ (t<sub>el</sub> + 4 ≤ 65) ∧ (H<sub>opp</sub> &lt; 8)  ⇒  t<sub>rem</sub> ← t<sub>rem</sub> + 4", 6))
    story.append(Paragraph(
        "Otherwise, once minimum green (15 s) elapses, the controller executes early gap-out (<i>t</i><sub>rem</sub> ← 2 s if <i>V</i><sub>act</sub> = 0 and <i>V</i><sub>opp</sub> + <i>H</i><sub>opp</sub> &gt; 0), opposing-queue truncation (if <i>H</i><sub>opp</sub> ≥ 5 and <i>t</i><sub>rem</sub> &gt; 6 s), or smooth demand recalculation (if <i>r</i><sub>need</sub> &lt; <i>t</i><sub>rem</sub> − 2). For step-level evaluation in traffic_eval_step.csv, aggregate intersection queue length is defined in (7) as the spatial spacing sum of halted incoming vehicles (speed &lt; 0.1 m/s):",
        st["Body"],
    ))
    story.append(eq_block(st, "Q<sub>agg</sub>(t) = Σ<sub>v ∈ V_in(t), v_spd &lt; 0.1</sub> (L<sub>v</sub> + g<sub>min,v</sub>)", 7))
    story.append(Paragraph(
        "Because SUMO's default passenger car uses length <i>L<sub>v</sub></i> = 5.0 m and minimum gap <i>g</i><sub>min,v</sub> = 2.5 m, <i>Q</i><sub>agg</sub>(<i>t</i>) equals 7.5 m per halted vehicle and is explicitly defined as an estimated halted-vehicle spacing aggregate rather than a physical inductive-loop length measurement.",
        st["Body"],
    ))

    story.append(Paragraph("C. Constrained Webster Baseline Calibration", st["SubSec"]))
    story.append(Paragraph(
        "To benchmark against a principled traffic-engineering baseline rather than only an arbitrary timer, scenario-calibrated static plans (webster_fixed) were computed using Webster's optimal cycle formulation [2] in (8):",
        st["Body"],
    ))
    story.append(eq_block(st, "C<sub>0</sub> = (1.5·L + 5) / (1 − Y),     Y = Σ<sub>i ∈ {NS, EW}</sub> (q<sub>crit,i</sub> / S<sub>eff</sub>)", 8))
    story.append(Paragraph(
        "On the two-lane approaches of junction_4way_sem5.net.xml, unopposed SUMO steady-state discharge is 2940 veh/h, yielding an effective shared-lane permissive left-turn saturation flow <i>S</i><sub>eff</sub> = 2940 × 0.85 = 2500 veh/h. With <i>L</i> = 10 s total lost intergreen time per cycle (2 × (3 s + 2 s)) and minimum green bounds <i>g<sub>i</sub></i> ∈ [15, 65] s (<i>C</i><sub>min</sub> = 40 s), constrained integer delay minimization over the 3600 s demand profiles resolved earlier cycle inconsistencies and produced: balanced (<i>q</i><sub>crit</sub> = 600/600 veh/h, <i>Y</i> = 0.480, unconstrained <i>C</i><sub>0</sub> = 38.46 s) → 15 s/15 s (<i>C</i> = 40 s); unequal (<i>q</i><sub>crit</sub> = 900/300 veh/h, <i>Y</i> = 0.480) → 35 s/15 s (<i>C</i> = 60 s); and peak_surge (<i>q</i><sub>crit</sub> = 800/575 veh/h, <i>Y</i> = 0.550, <i>C</i><sub>0</sub> = 44.44 s) → 20 s/15 s (<i>C</i> = 45 s).",
        st["Body"],
    ))

    story.append(Paragraph("D. Control Algorithms", st["SubSec"]))
    story.append(Paragraph(
        "Algorithms 1 and 2 summarize the four-agent evaluation cadence and GLIDE phase refinement loop executed during every adaptive_4agent simulation run.",
        st["Body"],
    ))
    story.append(alg_block(
        st,
        "Algorithm 1: Four-Agent Adaptive Pipeline & Phase Staging",
        [
            "<i>Input:</i> TraCI step telemetry; active phase <i>p</i>; step index <i>k</i>",
            "<i>Output:</i> Updated pending corridor greens (g<sub>NS</sub>*, g<sub>EW</sub>*), MQTT flag",
            "1. <b>if</b> <i>k</i> mod 3 == 1 <b>then</b>",
            "2. &nbsp;&nbsp;Build TrafficState snapshot with unique decision_id",
            "3. &nbsp;&nbsp;mon_res ← Agent 1 (process_state) across N, S, E, W",
            "4. &nbsp;&nbsp;ana_res ← Agent 2 (analyze_patterns) ranking density, wait, queue",
            "5. &nbsp;&nbsp;opt_res ← Agent 3 (compute_timing_plan) via Eqs. (1)–(4)",
            "6. &nbsp;&nbsp;sup_res ← Agent 4 (evaluate_and_dispatch) checking [10, 90] s",
            "7. &nbsp;&nbsp;<b>if</b> sup_res.executed_on_hardware == True <b>then</b>",
            "8. &nbsp;&nbsp;&nbsp;&nbsp;pending_ns_green ← sup_res.approved_green_ns",
            "9. &nbsp;&nbsp;&nbsp;&nbsp;pending_ew_green ← sup_res.approved_green_ew",
            "10. <b>upon</b> entry to NS_GREEN (or EW_GREEN) <b>do</b>",
            "11. &nbsp;&nbsp;Clamp pending_green to [15, 65] s; call setPhaseDuration",
        ],
    ))
    story.append(alg_block(
        st,
        "Algorithm 2: GLIDE-Inspired Dynamic Phase Control Loop",
        [
            "<i>Input:</i> Active green phase, <i>t</i><sub>el</sub>, <i>t</i><sub>rem</sub>, glide_ext_applied",
            "<i>Output:</i> Adjusted remaining green <i>t'</i><sub>rem</sub> via TraCI",
            "1. Compute V<sub>act</sub>, H<sub>act</sub>, A<sub>act</sub>, V<sub>opp</sub>, H<sub>opp</sub> from TraCI step",
            "2. Compute bounded demand <i>r</i><sub>need</sub> via Eq. (5)",
            "3. <b>if</b> (A<sub>act</sub> ≥ 2 ∨ V<sub>act</sub> ≥ 3) ∧ t<sub>rem</sub> ≤ 8 ∧ ¬glide_ext_applied <b>then</b>",
            "4. &nbsp;&nbsp;<b>if</b> t<sub>el</sub> + 4 ≤ 65 ∧ H<sub>opp</sub> &lt; 8 <b>then</b> t'<sub>rem</sub> ← t<sub>rem</sub> + 4; flag ← True",
            "5. <b>else if</b> V<sub>act</sub> == 0 ∧ t<sub>el</sub> ≥ 15 ∧ (V<sub>opp</sub> &gt; 0 ∨ H<sub>opp</sub> &gt; 0) ∧ t<sub>rem</sub> &gt; 2 <b>then</b>",
            "6. &nbsp;&nbsp;Set t'<sub>rem</sub> ← 2 (gap-out termination)",
            "7. <b>else if</b> H<sub>opp</sub> ≥ 5 ∧ t<sub>el</sub> ≥ 15 ∧ t<sub>rem</sub> &gt; 6 <b>then</b>",
            "8. &nbsp;&nbsp;Set t'<sub>rem</sub> ← max(3, min(t<sub>rem</sub> − 4, max(4, 16 − 2·H<sub>opp</sub>)))",
            "9. <b>else if</b> r<sub>need</sub> &lt; t<sub>rem</sub> − 2 ∧ t<sub>el</sub> ≥ 15 <b>then</b>",
            "10. &nbsp;&nbsp;Set t'<sub>rem</sub> ← min(t<sub>rem</sub> − 1, max(r<sub>need</sub>, t<sub>rem</sub> − 5))",
            "11. <b>if</b> t'<sub>rem</sub> updated <b>then</b> call traci.trafficlight.setPhaseDuration",
        ],
    ))

    # --- V. IMPLEMENTATION AND HARDWARE INTEGRATION ---
    story.append(Paragraph("V. IMPLEMENTATION AND HARDWARE INTEGRATION", st["Sec"]))
    story.append(Paragraph(
        "The software stack comprises a Python 3 / FastAPI backend (main.py) streaming 1 Hz authoritative signal telemetry (/ws/signals) and 3 s pipeline decisions to a React 18 / Tailwind CSS / Recharts / React-Three-Fiber operator dashboard (\"Cyber-Command 2.0\"). For physical edge deployment readiness, Stage 3 unified all MQTT communication between HardwareMQTTClient (mqtt_client.py) and the ESP32 Dev Module firmware (esp32_traffic_controller.ino) through a local Mosquitto broker on port 1883, as shown in Fig. 3.",
        st["Body"],
    ))
    story.append(fig_block(
        st, "fig3_mqtt_esp32_bridge.png",
        "Fig. 3. Synchronized MQTT messaging and ESP32 failsafe bridge across Mosquitto (:1883) with software-verified topics and 12-pin GPIO mapping.",
        w_in=3.34,
    ))
    story.append(Paragraph("Key protocol remediations verified at the software and Mosquitto protocol level include:", st["Body"]))
    for lbl, txt in [
        ("• Single Authoritative Topic &amp; Deduplication: ", "Phase commands publish once per transition (or every 4.0 s keepalive) under QoS 1 to traffic/signals/control with normalized identifiers (WE_GREEN mapped to EW_GREEN) and sequential command_id (CMD-YYYYMMDD-HHMMSS-NNNNN). The firmware rejects duplicate command_id execution while still returning a clean ACK."),
        ("• Correlated ACK &amp; Genuine RTT: ", "Pending commands are indexed in a thread-safe correlation map with time.perf_counter() dispatch timestamps. Upon receiving a genuine ESP32 response on traffic/esp32/ack, actual round-trip latency RTT = (t<sub>ack</sub> − t<sub>tx</sub>) × 1000 ms is computed, replacing earlier hardcoded delays; unacknowledged commands expire after 5.0 s (ack_timeout_count)."),
        ("• 12-Pin GPIO Verification &amp; Watchdog Failsafe: ", "Firmware drives 12 output pins—North (25, 26, 27), South (32, 33, 14), East (13, 23, 22), and West (21, 19, 18) for R/Y/G—and executes digitalRead() consistency checks (g + y + r = 1 per approach and ¬(NS_G ∧ EW_G)). Heartbeats publish every 2.0 s on traffic/system/heartbeat with an MQTT Last Will and Testament (LWT) OFFLINE payload. If communication silence exceeds 15000 ms, the non-blocking watchdog transitions any active green phase through a mandatory 3000 ms yellow clearance before latching ALL_RED."),
    ]:
        story.append(Paragraph(f"<i>{lbl}</i>{txt}", st["Bullet"]))

    story.append(Paragraph(
        "<i>Limitation on Hardware Evidence:</i> While backend test suites (backend/app/tests/, comprising 13 test modules) and Stage 3 Mosquitto broker protocol verification checks executed in software, <b>physical ESP32 hardware bench execution was not performed</b> and is reported strictly as <b>NOT VERIFIED</b>.",
        st["Body"],
    ))

    # --- VI. RESULT AND EVALUATION ---
    story.append(Paragraph("VI. RESULT AND EVALUATION", st["Sec"]))
    story.append(Paragraph("A. Experimental Setup and Integrity Audit", st["SubSec"]))
    story.append(Paragraph(
        "All experiments executed deterministically on Eclipse SUMO 1.27.1 over the remediated four-way passenger-car network (junction_4way_sem5.net.xml, two 189.60 m lanes per approach, 13.89 m/s speed limit, step-length = 1.0 s). Three scenarios were generated via scenario_generator.py:",
        st["Body"],
    ))
    for sb, stxt in [
        ("• balanced: ", "2,400 trips over 0–3600 s (uniform 25% per arm, 1.5 s period)."),
        ("• unequal: ", "2,400 trips over 0–3600 s (75% NS major arterial: 37.5% N / 37.5% S; 25% EW cross street: 12.5% E / 12.5% W)."),
        ("• peak_surge: ", "2,600 trips over 0–3600 s comprising warm-up (0–900 s, 0.5 veh/s uniform), surge (900–2100 s, 1.25 veh/s weighted 35% N, 30% S, 20% E, 15% W), and recovery (2100–3600 s, ~0.433 veh/s uniform)."),
    ]:
        story.append(Paragraph(f"<b>{sb}</b>{stxt}", st["Bullet"]))

    story.append(Paragraph(
        "To preserve strict separation from pilot development (seeds 42 and 43), final evaluation used 10 new paired random seeds (101, 202, 303, 404, 505, 606, 707, 808, 909, 1010) across all three controllers (fixed_time 35 s/35 s, webster_fixed, and adaptive_4agent), yielding 90 completed runs (540 verified output artifacts; 2,684.6 s total wall execution time). All 30 paired (scenario, seed) triplets shared identical network SHA-256 hashes, route SHA-256 hashes, six-phase TLS structure, and completion-until-empty stopping (final_running = 0). Zero null values, zero duplicate steps, 100% vehicle conservation (2,400 or 2,600 completed trips), conflict_green_steps = 0, exact 3.0 s yellow / 2.0 s all-red durations, 0 teleports, and 0 SUMO summary.xml collisions were recorded.",
        st["Body"],
    ))
    story.append(Paragraph(
        "<i>Collision-Detection Methodological Caveat:</i> Inspection of experiment_runner.py and echoed &lt;sumoConfiguration&gt; blocks across all 90 runs confirms SUMO ran with default collision.action = \"teleport\", ignore-accidents = false, collision.mingap-factor = -1, and <b>collision.check-junctions = false</b>. Thus, zero longitudinal edge rear-end collisions were verified, whereas <b>internal intersection-box collisions were NOT VERIFIED</b> by SUMO's detector.",
        st["Body"],
    ))

    story.append(Paragraph("B. Complete-Trip Performance and Paired Statistical Audit", st["SubSec"]))
    story.append(Paragraph(
        "Fig. 4 and Table I present the primary complete-trip (tripinfo.xml) and full-run step metrics across the 90 runs, accompanied by paired two-tailed t-tests (df = 9), Cohen's d<sub>z</sub>, post-hoc Holm-Bonferroni [18] family-wise corrections (p<sub>Holm18</sub> across 18 tripinfo tests; p<sub>Holm60</sub> across all 60 audited comparisons), and exact two-sided Wilcoxon signed-rank tests [19] (2<sup>10</sup> = 1024 sign permutations, minimum p = 0.001953). Note that final_eval_paired_statistics.csv stores unadjusted parametric p-values; Holm and Wilcoxon adjustments were verified separately in task3_full_60test_correction_verification.csv with 100% concordance (15/18 primary tripinfo tests and 53/60 overall tests significant across all criteria).",
        st["Body"],
    ))
    story.append(fig_block(
        st, "fig4_tripinfo_comparison.png",
        "Fig. 4. Complete-trip waiting time (left) and travel time (right) means ± 1 SD across all scenarios and controllers (n = 10 paired seeds per bar).",
        w_in=3.36,
    ))

    # Schedule TableTop template for next page containing Table I & Table II top band
    story.append(NextPageTemplate("TableTop"))
    story.append(Paragraph(
        "Relative to the uncalibrated fixed_time baseline, adaptive_4agent yields large, statistically consistent reductions across all three scenarios in trip waiting time (-19.46% balanced, -71.23% unequal, -13.31% peak surge, winning 10/10 seeds each) and full-run step queue proxy (-19.83%, -67.17%, and -8.12%, p ≤ 0.000004). Notably, in peak_surge vs. fixed_time, trip time loss (-1.71%, p = 0.1263) and travel time (-1.30%, p = 0.1256) are not statistically significant (8/10 adaptive wins).",
        st["Body"],
    ))

    # --- TABLE I in Top Band ---
    # We'll insert a FrameBreak to land cleanly into TableTop's p5_top if needed, or let flow handle it
    # Wait: NextPageTemplate applies at the NEXT page break! Let's check exact page flow after running.
    t1_headers = ["Scenario", "Baseline (B)", "Metric", "Mean: B → Adapt", "Diff (% Chg)", "95% CI of Diff", "t (dz)", "Raw p [Wilcoxon p]"]
    t1_raw = [
        ["balanced", "fixed_time", "Trip Wait (s)", "15.186 → <b>12.231</b>", "-2.955 (-19.46%)", "[-3.230, -2.680]", "-24.31 (-7.69)", "&lt;1e-6 [0.00195]"],
        ["balanced", "fixed_time", "Trip Loss (s)", "25.149 → <b>21.972</b>", "-3.177 (-12.63%)", "[-3.587, -2.767]", "-17.53 (-5.54)", "&lt;1e-6 [0.00195]"],
        ["balanced", "fixed_time", "Trip Travel (s)", "54.476 → <b>51.300</b>", "-3.176 (-5.83%)", "[-3.584, -2.768]", "-17.62 (-5.57)", "&lt;1e-6 [0.00195]"],
        ["balanced", "webster", "Trip Wait (s)", "12.719 → 12.231", "-0.489 (-3.84%)", "[-1.041, +0.063]", "-2.00 (-0.63)", "<b>0.0762 NS</b> [0.1309]"],
        ["balanced", "webster", "Trip Loss (s)", "23.520 → <b>21.972</b>", "-1.548 (-6.58%)", "[-2.460, -0.635]", "-3.84 (-1.21)", "0.00398 [0.00195]"],
        ["balanced", "webster", "Trip Travel (s)", "52.846 → <b>51.300</b>", "-1.546 (-2.93%)", "[-2.458, -0.633]", "-3.83 (-1.21)", "0.00401 [0.00195]"],
        ["unequal", "fixed_time", "Trip Wait (s)", "59.333 → <b>17.070</b>", "-42.263 (-71.23%)", "[-44.271, -40.255]", "-47.61 (-15.06)", "&lt;1e-6 [0.00195]"],
        ["unequal", "fixed_time", "Trip Loss (s)", "91.162 → <b>30.833</b>", "-60.329 (-66.18%)", "[-63.699, -56.958]", "-40.49 (-12.80)", "&lt;1e-6 [0.00195]"],
        ["unequal", "fixed_time", "Trip Travel (s)", "120.497 → <b>60.169</b>", "-60.328 (-50.07%)", "[-63.703, -56.953]", "-40.43 (-12.79)", "&lt;1e-6 [0.00195]"],
        ["unequal", "webster", "Trip Wait (s)", "<b>11.741</b> → 17.070", "+5.329 (+45.39%)", "[+4.320, +6.338]", "+11.95 (+3.78)", "1e-6 [0.00195]"],
        ["unequal", "webster", "Trip Loss (s)", "<b>21.702</b> → 30.833", "+9.131 (+42.08%)", "[+7.240, +11.023]", "+10.92 (+3.45)", "2e-6 [0.00195]"],
        ["unequal", "webster", "Trip Travel (s)", "<b>51.035</b> → 60.169", "+9.133 (+17.90%)", "[+7.240, +11.027]", "+10.91 (+3.45)", "2e-6 [0.00195]"],
        ["peak_surge", "fixed_time", "Trip Wait (s)", "60.737 → <b>52.654</b>", "-8.083 (-13.31%)", "[-9.522, -6.644]", "-12.71 (-4.02)", "&lt;1e-6 [0.00195]"],
        ["peak_surge", "fixed_time", "Trip Loss (s)", "92.629 → 91.048", "-1.581 (-1.71%)", "[-3.703, +0.541]", "-1.69 (-0.53)", "<b>0.1263 NS</b> [0.1055]"],
        ["peak_surge", "fixed_time", "Trip Travel (s)", "121.957 → 120.372", "-1.584 (-1.30%)", "[-3.707, +0.538]", "-1.69 (-0.53)", "<b>0.1256 NS</b> [0.1055]"],
        ["peak_surge", "webster", "Trip Wait (s)", "56.426 → <b>52.654</b>", "-3.772 (-6.68%)", "[-5.738, -1.805]", "-4.34 (-1.37)", "0.00188 [0.00195]"],
        ["peak_surge", "webster", "Trip Loss (s)", "102.077 → <b>91.048</b>", "-11.029 (-10.80%)", "[-14.120, -7.938]", "-8.07 (-2.55)", "2.1e-5 [0.00195]"],
        ["peak_surge", "webster", "Trip Travel (s)", "131.401 → <b>120.372</b>", "-11.029 (-8.39%)", "[-14.119, -7.939]", "-8.07 (-2.55)", "2.1e-5 [0.00195]"],
    ]
    t1_table_rows = [[Paragraph(h, st["TblHdrL"] if j < 3 else st["TblHdr"]) for j, h in enumerate(t1_headers)]]
    for r in t1_raw:
        t1_table_rows.append([Paragraph(c, st["TblCellL"] if j < 3 else st["TblCell"]) for j, c in enumerate(r)])

    t1 = Table(t1_table_rows, colWidths=[0.66*inch, 0.70*inch, 0.80*inch, 1.12*inch, 1.04*inch, 1.12*inch, 0.84*inch, 1.06*inch])
    t1.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEABOVE", (0, 7), (-1, 7), 0.4, colors.grey),
        ("LINEABOVE", (0, 13), (-1, 13), 0.4, colors.grey),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 1.3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    t2_headers = ["Scenario", "Controller", "Queue Proxy (m)", "Speed (km/h)", "N / S Wait (s)", "E / W Wait (s)", "Adapt vs fixed Q", "Adapt vs webster Q"]
    t2_raw = [
        ["balanced", "fixed_time", "72.816 ± 1.990", "25.965 ± 0.264", "4.11 / 4.03", "4.15 / 4.03", "—", "—"],
        ["balanced", "webster", "60.764 ± 4.590", "26.969 ± 0.679", "2.34 / 2.31", "2.30 / 2.34", "—", "—"],
        ["balanced", "adaptive", "<b>58.300 ± 2.772</b>", "<b>27.640 ± 0.463</b>", "2.84 / 2.73", "2.83 / 2.76", "-19.94% (p&lt;1e-6)", "-4.06% (<b>0.072 NS</b>)"],
        ["unequal", "fixed_time", "265.478 ± 11.718", "12.654 ± 0.472", "8.56 / 8.68", "3.32 / 3.47", "—", "—"],
        ["unequal", "webster", "<b>55.002 ± 3.911</b>", "<b>28.299 ± 0.752</b>", "1.77 / 1.78", "5.01 / 4.82", "—", "—"],
        ["unequal", "adaptive", "80.867 ± 9.540", "24.417 ± 1.322", "3.09 / 2.99", "3.81 / 4.00", "-69.54% (p&lt;1e-6)", "+47.03% (p=1e-6)"],
        ["peak_surge", "fixed_time", "310.902 ± 6.839", "15.393 ± 0.158", "7.99 / 8.12", "4.74 / 4.62", "—", "—"],
        ["peak_surge", "webster", "296.897 ± 14.625", "15.872 ± 0.295", "3.21 / 3.24", "4.15 / 3.82", "—", "—"],
        ["peak_surge", "adaptive", "<b>278.210 ± 10.693</b>", "<b>16.243 ± 0.170</b>", "4.48 / 4.59", "3.60 / 3.46", "-10.52% (p=2e-6)", "<b>-6.29%</b> (p=0.00295)"],
    ]
    t2_table_rows = [[Paragraph(h, st["TblHdrL"] if j < 2 else st["TblHdr"]) for j, h in enumerate(t2_headers)]]
    for r in t2_raw:
        t2_table_rows.append([Paragraph(c, st["TblCellL"] if j < 2 else st["TblCell"]) for j, c in enumerate(r)])

    t2 = Table(t2_table_rows, colWidths=[0.66*inch, 0.70*inch, 1.05*inch, 0.96*inch, 0.85*inch, 0.85*inch, 1.08*inch, 1.19*inch])
    t2.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEABOVE", (0, 4), (-1, 4), 0.4, colors.grey),
        ("LINEABOVE", (0, 7), (-1, 7), 0.4, colors.grey),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 1.3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    # Note: let's place Table I on top of Page 5 and Table II on top of Page 5 or inline!
    # We'll test how FrameBreak flows cleanly. Let's put Table I in top band first, then body continues in 2 cols, and switch back to TwoCol for Page 6!
    story.append(Paragraph("Against the scenario-calibrated webster_fixed baseline, a clear regime-dependent trade-off emerges:", st["Body"]))
    for b, t in [
        ("• Non-stationary peak_surge: ", "adaptive_4agent outperforms webster_fixed on all primary metrics across 10/10 seeds, cutting trip wait by 6.68% (p = 0.00188), time loss by 10.80% (p = 0.000021), travel time by 8.39% (p = 0.000021), and step queue proxy by 5.53% (p = 0.00458)."),
        ("• Stationary balanced: ", "adaptive_4agent reduces trip time loss (-6.58%, p = 0.00398) and travel time (-2.93%, p = 0.00401, 10/10 seeds), whereas trip waiting time (-3.84%, p = 0.0762, 6/10 wins) and step queue proxy (-3.87%, p = 0.0840, 6/10 wins) are not statistically significant."),
        ("• Stationary unequal: ", "Calibrated webster_fixed (35 s NS / 15 s EW) significantly outperforms adaptive_4agent in 10/10 seeds (0/10 adaptive wins), where adaptive incurs +45.39% higher trip wait (+5.329 s, p = 0.000001) and +17.90% higher travel time (+9.133 s, p = 0.000002)."),
    ]:
        story.append(Paragraph(f"<i>{b}</i>{t}", st["Bullet"]))

    # Move onto TableTop page cleanly
    story.append(Paragraph("TABLE I", st["TblTitle"]))
    story.append(Paragraph("PAIRED STATISTICAL COMPARISON OF ADAPTIVE_4AGENT VS. STATIC BASELINES (n = 10 SEEDS, df = 9)", st["TblSub"]))
    story.append(t1)
    story.append(Spacer(1, 5))
    story.append(Paragraph("TABLE II", st["TblTitle"]))
    story.append(Paragraph("SUPPLEMENTARY COMMON-WINDOW [0, 3600) S SUMMARY &amp; PAIRED QUEUE COMPARISONS (n = 10 SEEDS)", st["TblSub"]))
    story.append(t2)
    story.append(NextPageTemplate("TwoCol"))
    story.append(FrameBreak())  # move to p5_l after top table band

    story.append(Paragraph("C. Supplementary Common-Window [0, 3600) s Robustness Analysis", st["SubSec"]))
    story.append(Paragraph(
        "Because fixed_time required up to 4,447 s in unequal and 4,193 s in peak_surge to drain lingering queues after the 3600 s demand horizon, full-run step averages mix active demand with post-3600 s empty-tail periods. Filtering traffic_eval_step.csv strictly to 0 ≤ sim_time_s &lt; 3600 (3,599 exact steps across all 90 runs) confirms all primary directional findings (Table II and Fig. 5). During the common active horizon, adaptive_4agent improves peak_surge queue proxy over webster_fixed by -6.29% (-18.687 m, 10/10 wins, p<sub>Holm36</sub> = 0.018508, Wilcoxon p = 0.001953) while raising mean speed by +2.34% (p = 0.002644). Fig. 5 (right) exposes the per-approach waiting mechanism in unequal: relative to webster_fixed, adaptive_4agent lowers East/West waiting (-24.00% / -16.97%, p ≤ 0.000119) at the cost of +74.48% North and +68.01% South waiting (p &lt; 0.000001).",
        st["Body"],
    ))
    story.append(fig_block(
        st, "fig5_common_window_metrics.png",
        "Fig. 5. Supplementary common-window [0, 3600) s halted-vehicle queue proxy (left) and unequal per-approach active waiting times (right).",
        w_in=3.36,
    ))

    story.append(Paragraph("D. Phase Allocation Dynamics and Time-Series Behavior", st["SubSec"]))
    story.append(Paragraph(
        "Fig. 6 explains both the non-stationary strength and stationary limitation of the heuristic controller through realized green durations (top) and the peak_surge seed-101 queue profile (bottom). In balanced, adaptive_4agent averages 22.21 s NS / 21.97 s EW (404.0 phase transitions per run), avoiding the excessive braking/acceleration penalties of Webster's rapid 40 s cycle (15 s / 15 s, 549.5 phase transitions) and lowering tripinfo time loss (-6.58%) without sacrificing queue length. Conversely, in unequal, adaptive_4agent responds cycle-by-cycle to modest minor-street queues and allocates 19.90 s average EW green (34.58 s / 19.90 s, 1.74:1 ratio) versus Webster's optimal 35.00 s / 15.00 s (2.33:1 ratio), under-serving the 75% NS major arterial. During peak_surge (900–2100 s), adaptive_4agent expands NS and EW greens dynamically (25.13 s / 21.08 s), absorbing the 1.25 veh/s wave faster (3,808.9 s mean clearance vs. 3,861.7 s Webster and 4,041.9 s fixed-time) and maintaining lower queue trajectories throughout recovery.",
        st["Body"],
    ))
    story.append(fig_block(
        st, "fig6_phase_greens_and_timeseries.png",
        "Fig. 6. Realized adaptive green phase distributions across scenarios (top) and 30 s rolling queue proxy trajectory for peak_surge seed 101 (bottom).",
        w_in=3.36,
    ))

    # --- VII. CONCLUSION AND FUTURE WORKS ---
    story.append(Paragraph("VII. CONCLUSION AND FUTURE WORKS", st["Sec"]))
    story.append(Paragraph(
        "This work presented and audited an Agentic AI-driven four-agent traffic signal control architecture combining SUMO/TraCI closed-loop simulation, GLIDE dynamic phase timing, and Mosquitto MQTT synchronization for ESP32 controllers. Across 90 paired simulation runs covering 30 (scenario, seed) triplets with strict vehicle conservation and zero teleports, the controller delivered highly significant reductions in trip waiting time (-19.46% balanced, -71.23% unequal, -13.31% peak surge) against uncalibrated 35 s/35 s fixed-time signals. Crucially, benchmarking against scenario-calibrated Webster static splits established an essential engineering distinction: adaptive four-agent control clearly outperforms calibrated static timing during non-stationary peak_surge demand (-6.68% wait, -10.80% time loss, -8.39% travel time, 10/10 seeds) and lowers balanced time loss (-6.58%), whereas pre-calibrated Webster splits remain superior under stationary directional asymmetry (unequal, 0/10 adaptive wins) because cycle-by-cycle minor-street responsiveness dilutes the major arterial split.",
        st["Body"],
    ))
    story.append(Paragraph(
        "The verified contributions of this study are threefold: (1) an auditable, policy-bounded four-agent pipeline sharing an invariant six-phase clearance sequence; (2) a deduplicated MQTT control/ACK/watchdog software stack validated at the Mosquitto protocol level; and (3) a reproducible paired experimental methodology combining Holm-Bonferroni, exact Wilcoxon, and [0, 3600) s common-window checks with full transparency regarding unverified internal-junction collisions (collision.check-junctions = false), unverified physical ESP32 hardware actuation, and halted-vehicle queue-proxy estimation.",
        st["Body"],
    ))
    story.append(Paragraph(
        "Future work will proceed in four concrete directions: (1) bench validation on physical ESP32 hardware wired to 12-LED signal heads to measure empirical Wi-Fi/MQTT RTT and watchdog switching; (2) explicit activation of --collision.check-junctions true alongside a dedicated Agent 5 safety verification layer; (3) demand-asymmetry retention or arterial-priority memory inside Agent 3 so adaptive splits match or exceed calibrated Webster ratios under stationary imbalance; and (4) extension to heterogeneous mixed-traffic PCU modeling, multi-intersection corridor offsets, and emergency-vehicle preemption validation.",
        st["Body"],
    ))

    story.append(Paragraph("ACKNOWLEDGMENT", st["Sec"]))
    story.append(Paragraph(
        "The authors gratefully acknowledge Ms. P. Abirami, Lecturer, Department of Computer Networking, PSG Polytechnic College, Coimbatore, for her continuous guidance, technical supervision, and methodological review throughout this diploma project.",
        st["Body"],
    ))

    story.append(Paragraph("REFERENCES", st["Sec"]))
    refs = [
        "[1] M. Papageorgiou, C. Diakaki, V. Dinopoulou, A. Kotsialos, and Y. Wang, \"Review of road traffic control strategies,\" <i>Proc. IEEE</i>, vol. 91, no. 12, pp. 2043–2067, Dec. 2003.",
        "[2] F. V. Webster, \"Traffic signal settings,\" Road Research Laboratory, London, U.K., Road Research Tech. Paper No. 39, 1958.",
        "[3] A. G. Sims and K. W. Dobinson, \"The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits,\" <i>IEEE Trans. Veh. Technol.</i>, vol. 29, no. 2, pp. 130–137, May 1980.",
        "[4] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, \"SCOOT — a traffic responsive method of coordinating signals,\" Transport and Road Research Laboratory, Crowthorne, U.K., TRRL Lab. Report LR 1014, 1981.",
        "[5] C. K. Keong, \"The GLIDE system — Singapore's urban traffic control system,\" <i>Transport Reviews</i>, vol. 13, pp. 295–305, 1993.",
        "[6] A. L. C. Bazzan, \"Opportunities for multiagent systems and multiagent reinforcement learning in traffic control,\" <i>Autonomous Agents and Multi-Agent Systems</i>, 2009.",
        "[7] M. Wooldridge, <i>An Introduction to MultiAgent Systems</i>, 2nd ed. Chichester, U.K.: Wiley, 2009.",
        "[8] A. Wegener, M. Piórkowski, M. Raya, H. Hellbrück, S. Fischer, and J.-P. Hubaux, \"TraCI: An interface for coupling road traffic and network simulators,\" in <i>Proc. 11th Communications and Networking Simulation Symp. (CNS '08)</i>, pp. 155–163, 2008.",
        "[9] P. A. López et al., \"Microscopic traffic simulation using SUMO,\" in <i>Proc. 21st IEEE Int. Conf. Intelligent Transportation Systems (ITSC)</i>, pp. 2575–2582, 2018.",
        "[10] K.-L. A. Yau, J. Qadir, H. L. Khoo, M. H. Ling, and P. Komisarczuk, \"A survey on reinforcement learning models and algorithms for traffic signal control,\" <i>ACM Computing Surveys</i>, vol. 50, no. 3, art. 34, pp. 1–38, Jun. 2017.",
        "[11] T. Chu, J. Wang, L. Codecà, and Z. Li, \"Multi-agent deep reinforcement learning for large-scale traffic signal control,\" <i>IEEE Trans. Intell. Transp. Syst.</i>, vol. 21, no. 3, pp. 1086–1095, Mar. 2020.",
        "[12] H. Wei, G. Zheng, V. Gayah, and Z. Li, \"Recent advances in reinforcement learning for traffic signal control: A survey of models and evaluation,\" <i>ACM SIGKDD Explorations Newsletter</i>, 2021.",
        "[13] P. Varaiya, \"Max pressure control of a network of signalized intersections,\" <i>Transportation Research Part C: Emerging Technologies</i>, vol. 36, pp. 177–195, Nov. 2013.",
        "[14] R. Zitouni, J. Petit, A. Djoudi, and L. George, \"IoT-based urban traffic-light control: Modelling, prototyping and evaluation of MQTT protocol,\" in <i>Proc. IEEE Int. Conf. Internet of Things (iThings)</i>, 2019.",
        "[15] A. Banks and R. Gupta, Eds., <i>MQTT Version 3.1.1</i>, OASIS Standard, 2014.",
        "[16] P. Koonce et al., <i>Traffic Signal Timing Manual</i>, Federal Highway Administration, Washington, DC, Rep. FHWA-HOP-08-024, 2008.",
        "[17] M. Noaeen et al., \"Reinforcement learning in urban network traffic signal control: A systematic literature review,\" <i>Expert Systems with Applications</i>, vol. 199, art. 116830, 2022.",
        "[18] S. Holm, \"A simple sequentially rejective multiple test procedure,\" <i>Scandinavian Journal of Statistics</i>, 1979.",
        "[19] F. Wilcoxon, \"Individual comparisons by ranking methods,\" <i>Biometrics Bulletin</i>, 1945.",
    ]
    for r in refs:
        story.append(Paragraph(r, st["Ref"]))

    doc.build(story)
    print(f"Saved {OUT_PDF} ({OUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
