"""Build Version 2 IEEE two-column PDF manuscript matching reference format (2025385132.pdf)."""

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
    PageBreak,
    KeepTogether,
)

V2_DIR = Path(r"C:\Traffic Project\research_paper\v2")
FIG_DIR = V2_DIR / "figures"
OUT_PDF = V2_DIR / "journal_manuscript_v2.pdf"

PAGE_W, PAGE_H = letter
MARGIN_L = 0.56 * inch
MARGIN_R = 0.56 * inch
MARGIN_T = 0.50 * inch
MARGIN_B = 0.50 * inch
COL_GAP = 0.22 * inch
FULL_W = PAGE_W - MARGIN_L - MARGIN_R  # 7.38 in
COL_W = (FULL_W - COL_GAP) / 2.0      # 3.58 in
BODY_H = PAGE_H - MARGIN_T - MARGIN_B  # 10.00 in


def make_styles():
    s = {}
    s["Title"] = ParagraphStyle("Title", fontName="Times-Roman", fontSize=19.2, leading=22.0, alignment=TA_CENTER, spaceAfter=5)
    s["AuthName"] = ParagraphStyle("AuthName", fontName="Times-Bold", fontSize=9.4, leading=10.8, alignment=TA_CENTER)
    s["AuthDept"] = ParagraphStyle("AuthDept", fontName="Times-Italic", fontSize=8.4, leading=9.8, alignment=TA_CENTER)
    s["AuthOrg"] = ParagraphStyle("AuthOrg", fontName="Times-Roman", fontSize=8.4, leading=9.8, alignment=TA_CENTER)
    s["AuthEmail"] = ParagraphStyle("AuthEmail", fontName="Times-Roman", fontSize=7.7, leading=9.2, alignment=TA_CENTER)
    s["Abstract"] = ParagraphStyle("Abstract", fontName="Times-Bold", fontSize=8.5, leading=9.9, alignment=TA_JUSTIFY, spaceAfter=3.0)
    s["Keywords"] = ParagraphStyle("Keywords", fontName="Times-Bold", fontSize=8.5, leading=9.9, alignment=TA_JUSTIFY, spaceAfter=4.0)
    s["Sec"] = ParagraphStyle("Sec", fontName="Times-Roman", fontSize=9.5, leading=11.0, alignment=TA_CENTER, spaceBefore=5.0, spaceAfter=2.2, keepWithNext=True)
    s["SubSec"] = ParagraphStyle("SubSec", fontName="Times-Italic", fontSize=9.1, leading=10.5, alignment=TA_LEFT, spaceBefore=3.5, spaceAfter=1.5, keepWithNext=True)
    s["Body"] = ParagraphStyle("Body", fontName="Times-Roman", fontSize=8.9, leading=10.1, alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=2.2)
    s["Bullet"] = ParagraphStyle("Bullet", fontName="Times-Roman", fontSize=8.8, leading=10.0, alignment=TA_JUSTIFY, leftIndent=8, firstLineIndent=0, spaceAfter=1.8)
    s["NoteIt"] = ParagraphStyle("NoteIt", fontName="Times-Italic", fontSize=8.6, leading=9.8, alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=2.2)
    s["FigCap"] = ParagraphStyle("FigCap", fontName="Times-Roman", fontSize=7.8, leading=9.0, alignment=TA_CENTER, spaceBefore=1.2, spaceAfter=3.5)
    s["EqText"] = ParagraphStyle("EqText", fontName="Times-Italic", fontSize=8.3, leading=9.6, alignment=TA_CENTER)
    s["EqNum"] = ParagraphStyle("EqNum", fontName="Times-Roman", fontSize=8.3, leading=9.6, alignment=TA_RIGHT)
    s["AlgHdr"] = ParagraphStyle("AlgHdr", fontName="Times-Bold", fontSize=8.0, leading=9.2, alignment=TA_LEFT)
    s["AlgBody"] = ParagraphStyle("AlgBody", fontName="Times-Roman", fontSize=7.5, leading=8.6, alignment=TA_LEFT, spaceAfter=0.7)
    s["TblTitle"] = ParagraphStyle("TblTitle", fontName="Times-Roman", fontSize=8.1, leading=9.3, alignment=TA_CENTER, spaceBefore=2, spaceAfter=0.8, keepWithNext=True)
    s["TblSub"] = ParagraphStyle("TblSub", fontName="Times-Roman", fontSize=7.5, leading=8.6, alignment=TA_CENTER, spaceAfter=2.0, keepWithNext=True)
    s["TblHdr"] = ParagraphStyle("TblHdr", fontName="Times-Bold", fontSize=6.6, leading=7.5, alignment=TA_CENTER)
    s["TblHdrL"] = ParagraphStyle("TblHdrL", fontName="Times-Bold", fontSize=6.6, leading=7.5, alignment=TA_LEFT)
    s["TblCell"] = ParagraphStyle("TblCell", fontName="Times-Roman", fontSize=6.5, leading=7.4, alignment=TA_CENTER)
    s["TblCellL"] = ParagraphStyle("TblCellL", fontName="Times-Roman", fontSize=6.5, leading=7.4, alignment=TA_LEFT)
    s["Ref"] = ParagraphStyle("Ref", fontName="Times-Roman", fontSize=7.5, leading=8.6, alignment=TA_JUSTIFY, leftIndent=16, firstLineIndent=-16, spaceAfter=1.4)
    return s


def eq_block(st, eq_html, num):
    t = Table([[Paragraph(eq_html, st["EqText"]), Paragraph(f"({num})", st["EqNum"])]], colWidths=[COL_W - 0.34 * inch, 0.34 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2), ("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1)]))
    return KeepTogether([t, Spacer(1, 1.5)])


def fig_block(st, img_name, cap_text, w_in=3.32):
    p_path = FIG_DIR / img_name
    from PIL import Image as PILImage
    with PILImage.open(p_path) as im:
        iw, ih = im.size
    w_pt = w_in * inch
    h_pt = w_pt * (ih / iw)
    img = Image(str(p_path), width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return KeepTogether([Spacer(1, 1.5), img, Paragraph(cap_text, st["FigCap"])])


def alg_block(st, title, lines):
    t = Table([[Paragraph(title, st["AlgHdr"])], [[Paragraph(ln, st["AlgBody"]) for ln in lines]]], colWidths=[COL_W - 0.04 * inch])
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black), ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black), ("LINEBELOW", (0, 1), (-1, 1), 1.0, colors.black), ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return KeepTogether([Spacer(1, 1.5), t, Spacer(1, 3.0)])


def author_cell(st, name, dept="Department of Computer Networking", org="PSG Polytechnic College", loc="Coimbatore, Tamil Nadu, India", email="[Institutional Email – To Be Confirmed]", note=None):
    rows = [
        Paragraph(name, st["AuthName"]),
        Paragraph(dept, st["AuthDept"]),
        Paragraph(org, st["AuthOrg"]),
    ]
    if loc:
        rows.append(Paragraph(loc, st["AuthOrg"]))
    rows.append(Paragraph(email, st["AuthEmail"]))
    if note:
        rows.append(Paragraph(note, st["AuthEmail"]))
    return rows


def build_pdf():
    st = make_styles()

    HDR_H = 2.30 * inch
    P1_BODY_H = BODY_H - HDR_H - 0.08 * inch

    T_BAND_H = 5.46 * inch
    P5_BOT_H = BODY_H - T_BAND_H - 0.10 * inch

    doc = BaseDocTemplate(
        str(OUT_PDF),
        pagesize=letter,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title="Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management (v2)",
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
    story.append(NextPageTemplate("TwoCol"))

    # Page 1 Header
    story.append(Paragraph("Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management", st["Title"]))
    t_a1 = Table(
        [[
            author_cell(st, "P Abirami*", dept="Computer Networking", loc=None, email="pab.dcn@psgpolytech.ac.in", note="*Corresponding Author"),
            author_cell(st, "Logan Jerry J"),
            author_cell(st, "Jeevaharan K"),
        ]],
        colWidths=[FULL_W / 3.0] * 3,
    )
    t_a1.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story.append(t_a1)
    t_a2 = Table(
        [[
            author_cell(st, "Manikandan D"),
            author_cell(st, "Yogeshwaran P"),
            author_cell(st, "Krishnaa Subramani"),
        ]],
        colWidths=[FULL_W / 3.0] * 3,
    )
    t_a2.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story.append(t_a2)
    story.append(FrameBreak())

    story.append(Paragraph(
        "<i><b>Abstract—</b></i>Fixed-time traffic signals struggle when approach volumes become uneven or spike suddenly during rush hours, causing queues and intersection wait times to grow rapidly. In this paper, we implement and evaluate a four-agent adaptive signal controller that connects Eclipse SUMO 1.27.1 (via TraCI) to a deterministic rule-based Monitoring–Analysis–Optimization–Supervisor pipeline, GLIDE-inspired dynamic phase timing, and an MQTT hardware bridge aimed at ESP32 controllers. The Semester 5 control loop uses explicit scoring heuristics and threshold rules rather than neural networks, reinforcement learning, large language models, or generative AI. All controllers operate on the same six-phase signal cycle with 3 s yellow and 2 s all-red clearance intervals. Software and local Mosquitto broker checks confirmed command deduplication, unique command_id tracking, backend round-trip time (RTT) calculation logic for matched acknowledgements, heartbeat timeout detection, and a 15 s firmware watchdog. However, physical ESP32 bench execution, live hardware acknowledgements, empirical physical RTT measurements, and internal-junction collision checking (collision.check-junctions = false) remain NOT VERIFIED. Across 90 paired SUMO runs (3 scenarios × 3 controllers × 10 random seeds, df = 9) with full vehicle conservation and zero teleports, the four-agent controller cut complete-trip waiting time by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak surge) compared with an uncalibrated 35 s/35 s fixed-time plan (Holm-18 p &lt; 10<sup>-5</sup>). Against a Webster-based constrained static baseline, adaptive timing improved non-stationary peak-surge flow (-6.68% wait, Holm-18 p = 0.011299; -10.80% time loss, Holm-18 p = 0.000165), whereas the Webster-based constrained static baseline performed better under stationary unequal demand (+45.39% adaptive wait penalty, Holm-18 p = 0.000009).",
        st["Abstract"],
    ))
    story.append(Paragraph(
        "<i><b>Keywords—</b></i>Adaptive Traffic Signal Control, Multi-Agent Systems, Rule-Based Control, SUMO, TraCI, GLIDE Timing, Webster-Based Constrained Baseline, MQTT Protocol.",
        st["Keywords"],
    ))

    # Section I
    story.append(Paragraph("I. INTRODUCTION", st["Sec"]))
    story.append(Paragraph(
        "Pre-timed traffic signals run on fixed schedules and cannot respond when traffic tilts heavily toward one corridor or surges during peak travel periods [1]. Under uneven or shifting demand, fixed splits leave saturated approaches waiting while giving spare green time to light movements [1], [2]. Responsive controllers avoid this waste by adjusting green durations continuously from live detector and queue measurements [3]–[5].",
        st["Body"],
    ))
    story.append(Paragraph(
        "Building an adaptive signal controller that is dependable and easy to verify raises three practical issues. First, many prototypes pack sensing, congestion estimation, and phase-switching code into one tightly coupled script, making timing limits hard to audit [6], [7]. Second, new controllers are often tested only against symmetric timers rather than well-tuned static plans built from Webster's minimum-delay equations and standard timing manuals [2], [8], which hides whether gains come from real-time adaptation or merely fixing a poor fixed split. Third, sending signal commands to roadside microcontrollers over Message Queuing Telemetry Transport (MQTT) links requires clean command tracking, state synchronization, and safe timeouts if messages stop [9], [10].",
        st["Body"],
    ))
    story.append(Paragraph(
        "To examine these problems in practice, we developed a modular four-agent adaptive traffic controller—provisionally titled an <i>Agentic AI-Driven</i> system because sensing, diagnosis, timing calculation, and policy supervision are divided across four autonomous agents—while relying exclusively on deterministic rules and explicit arithmetic instead of reinforcement learning, neural networks, or large language models. Coupled to Eclipse SUMO 1.27.1 [11] over TraCI [12], the four-agent chain updates every three simulation steps alongside a 1 Hz GLIDE-inspired [5] phase adjuster across a fixed six-phase cycle (NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED). A Python-to-Mosquitto MQTT client also handles deduplicated command dispatch, unique command_id acknowledgement correlation, software RTT computation logic, and an ESP32 firmware target with a 15 s watchdog.",
        st["Body"],
    ))
    story.append(Paragraph(
        "This paper makes three main contributions: (1) a transparent four-agent rule pipeline paired with GLIDE green timing (15 ≤ green ≤ 65 s) inside a locked six-phase clearance sequence with zero conflicting greens; (2) a Mosquitto-tested MQTT messaging protocol with command_id tracking, software RTT calculation logic for matched ACKs, heartbeat timeout checks, and a 15 s firmware watchdog target (software protocol verified; physical ESP32 hardware tests and live physical RTT NOT VERIFIED); and (3) a 90-run paired SUMO evaluation across 10 random seeds comparing adaptive control against both an uncalibrated 35 s/35 s timer and a Webster-based constrained static baseline [2], checked with Holm-Bonferroni [13], exact Wilcoxon [14], and [0, 3600) s common-window tests.",
        st["Body"],
    ))

    # Section II
    story.append(Paragraph("II. RELATED WORKS", st["Sec"]))
    story.append(Paragraph("A. Classical Fixed-Time and Adaptive Traffic Signal Control", st["SubSec"]))
    story.append(Paragraph(
        "Classical isolated signal design rests on Webster's cycle and delay equations [2] and highway capacity timing procedures [8], which set green splits from critical arrival-to-saturation ratios. Fixed plans work well when flows match steady design assumptions, but delays rise quickly once volumes shift [1]. Responsive field systems handle demand swings using live measurements: SCATS updates splits, offsets, and cycle times from degree-of-saturation indicators [3]; SCOOT adjusts cyclic flow profiles from upstream loop detectors [4]; and Singapore's GLIDE system extends or terminates greens dynamically via gap-out checks and opposing-queue limits [5]. From a queueing theory perspective, Varaiya's Max-Pressure rule [15] balances network queues using upstream-downstream pressure differences.",
        st["Body"],
    ))
    story.append(Paragraph("B. Multi-Agent Architectures in Signal Control", st["SubSec"]))
    story.append(Paragraph(
        "Splitting signal control across cooperating agents cleanly separates data collection, congestion diagnosis, timing math, and safety checks [6], [7]. Recent surveys highlight widespread work on multi-agent reinforcement learning (MARL) inside SUMO/TraCI simulations [11], [12], [16]–[19]. At the same time, systematic reviews note that learning-based controllers often struggle with unstable training, opaque safety limits, and weak comparisons against properly tuned fixed-time traffic engineering baselines [18], [19]. Deterministic rule-based multi-agent pipelines avoid training drift and let engineers verify exact operating bounds before field deployment.",
        st["Body"],
    ))
    story.append(Paragraph("C. IoT Middleware and Hardware Synchronization", st["SubSec"]))
    story.append(Paragraph(
        "Connecting traffic control software to roadside hardware often relies on MQTT [10] for compact publish/subscribe messages, QoS 1 delivery, and Last Will and Testament (LWT) disconnect notices. Zitouni et al. [9] modeled and tested MQTT signal control, noting that command correlation and bounded latency should be checked before connecting live hardware.",
        st["Body"],
    ))
    story.append(Paragraph("D. Synthesis and Research Gap", st["SubSec"]))
    story.append(Paragraph(
        "Few prototype signal studies combine all three safeguards together: (1) direct testing against a Webster-based constrained static baseline [2], (2) paired multi-seed experiments using Holm-Bonferroni family-wise correction [13], exact Wilcoxon tests [14], and matched common-window filtering, and (3) a clear boundary between software broker checks and unverified physical hardware or junction-internal collision checks. Version 2 of our study puts all three practices in place.",
        st["Body"],
    ))

    # Section III
    story.append(Paragraph("III. SYSTEM ARCHITECTURE", st["Sec"]))
    story.append(Paragraph("A. Overview", st["SubSec"]))
    story.append(Paragraph(
        "The testbed connects microscopic traffic simulation, deterministic multi-agent timing logic, and MQTT hardware messaging across three layers (Fig. 1). Layer 1 runs Eclipse SUMO 1.27.1 and reads live vehicle states over TraCI. Layer 2 executes the four rule-based agents (Monitoring → Analysis → Optimization → Supervisor) every three simulation steps alongside 1 Hz GLIDE green adjustment. Layer 3 runs the six-phase signal plan in SUMO and publishes deduplicated JSON commands through a local Mosquitto broker (:1883) for the FastAPI/React dashboard and ESP32 target.",
        st["Body"],
    ))
    story.append(fig_block(st, "fig1_system_architecture.png", "Fig. 1. Three-layer system architecture integrating SUMO/TraCI simulation, the four-agent rule-based pipeline with GLIDE timing, and the MQTT/ESP32 target layer.", w_in=3.30))

    story.append(Paragraph("B. Multi-Agent Pipeline Components", st["SubSec"]))
    story.append(Paragraph("Fig. 2 illustrates the four sequential agents and their linkage to the six-phase signal cycle:", st["Body"]))
    story.append(fig_block(st, "fig2_four_agent_pipeline.png", "Fig. 2. Four-agent heuristic decision pipeline coupled to the synchronized six-phase signal sequence (15 ≤ green ≤ 65 s).", w_in=3.30))
    for pfx, bdy in [
        ("1) Agent 1 — Traffic Monitoring Agent (agent-1): ", "Rule-based telemetry preprocessor aggregating per-approach (North, South, East, West) active vehicle counts, halting counts (speed &lt; 0.1 m/s), stage-2 spacing queue estimates, mean speeds, measured vehicle waiting times, and edge densities (veh/km)."),
        ("2) Agent 2 — Traffic Analysis Agent (agent-2): ", "Rule-based severity classifier (LOW, MEDIUM, HIGH) sorting approaches by (density, avg_wait_s, queue_m) to identify the primary bottleneck direction."),
        ("3) Agent 3 — Signal Optimization Agent (agent-3): ", "Heuristic multi-factor scorer computing normalized approach urgency and paired corridor splits (north_south_green, east_west_green) within effective 15 ≤ green ≤ 65 s operational bounds."),
        ("4) Agent 4 — Supervisor Agent (agent-4): ", "Governance policy checker verifying 10 ≤ green ≤ 90 s authorization bounds and emergency-preemption status before setting executed_on_hardware (APPROVED vs. REJECTED_OUT_OF_BOUNDS). While Supervisor allows [10, 90] s at the policy layer, the runtime signal orchestrator strictly clamps instantiated corridor greens to [15, 65] s to enforce GLIDE minimum/maximum green limits."),
    ]:
        story.append(Paragraph(f"<i>{pfx}</i>{bdy}", st["Bullet"]))

    story.append(Paragraph("C. Closed-Loop Data Flow and Safety Constraints", st["SubSec"]))
    story.append(Paragraph(
        "At every 1.0 s TraCI step, subscriptions extract kinematics on N_in, S_in, E_in, and W_in. Every third step (step_id mod 3 = 1), a TrafficState snapshot traverses Agents 1–4; approved durations update pending_ns_green and pending_ew_green without truncating active yellow or all-red intervals, taking effect upon entering NS_GREEN or EW_GREEN. All three controllers execute the exact six-phase sequence (sem5_eval_6phase) with 3.0 s yellow and 2.0 s all-red clearances. Stepwise link checks (NS_LINK_INDICES, EW_LINK_INDICES) confirm conflict_green_steps = 0. No Agent 5 collision-prediction module or live weather sensor feed exists in Semester 5.",
        st["Body"],
    ))

    # Section IV
    story.append(Paragraph("IV. METHODOLOGY AND ALGORITHMS", st["Sec"]))
    story.append(Paragraph("All Semester 5 decisions are computed analytically via explicit equations and heuristic rules; no learned weights, neural inference, RL training, or LLM prompts are involved.", st["Body"]))

    story.append(Paragraph("A. Heuristic Congestion Scoring and Corridor Split", st["SubSec"]))
    story.append(Paragraph("For approach <i>a</i> ∈ {N, S, E, W}, Agent 3 normalizes edge density <i>D<sub>a</sub></i> (veh/km), stage-2 approach halting proxy <i>Q<sub>a</sub></i> = 5.0·<i>H<sub>a</sub></i> (m), mean vehicle waiting time <i>W<sub>a</sub></i> (s), and active count <i>N<sub>a</sub></i> in (1):", st["Body"]))
    story.append(eq_block(st, "D<sub>a</sub>* = min(1, D<sub>a</sub>/60),  Q<sub>a</sub>* = min(1, Q<sub>a</sub>/50)<br/>W<sub>a</sub>* = min(1, W<sub>a</sub>/60),  N<sub>a</sub>* = min(1, N<sub>a</sub>/40)", 1))
    story.append(Paragraph("Base urgency score <i>S<sub>a</sub></i> combines these four factors in (2), followed by a deterministic +0.25 congested-lane priority boost clamped to [0, 1] in (3):", st["Body"]))
    story.append(eq_block(st, "S<sub>a</sub> = 0.35·D<sub>a</sub>* + 0.30·Q<sub>a</sub>* + 0.20·W<sub>a</sub>* + 0.15·N<sub>a</sub>*", 2))
    story.append(eq_block(st, "S'<sub>a</sub> = round<sub>2</sub>( min(1.0, S<sub>a</sub> + 0.25 · I[Q<sub>a</sub> ≥ 25.0 ∨ D<sub>a</sub> ≥ 35.0]) )", 3))
    story.append(Paragraph("Effective approach and paired corridor green allocations (15 ≤ green ≤ 65 s) are computed in (4):", st["Body"]))
    story.append(eq_block(st, "g<sub>a</sub> = max(15, min(65, int(15 + 50·S'<sub>a</sub>)))<br/>g<sub>NS</sub> = max(g<sub>N</sub>, g<sub>S</sub>),   g<sub>EW</sub> = max(g<sub>E</sub>, g<sub>W</sub>)", 4))
    story.append(Paragraph(
        "(Implementation note: signal_optimization_agent.py contains a defensive protective guard of 75 s on calculated_green, which cannot be reached because S'<sub>a</sub> ≤ 1.0 implies 15 + 50·S'<sub>a</sub> ≤ 65, and experiment_runner.py explicitly clamps instantiated green phases to GLIDE_MIN_GREEN_S = 15 and GLIDE_MAX_GREEN_S = 65 after Supervisor [10, 90] s policy validation.)",
        st["NoteIt"],
    ))

    story.append(Paragraph("B. GLIDE Dynamic Phase Rules and Queue Proxy Metric", st["SubSec"]))
    story.append(Paragraph("At each 1.0 s step during NS_GREEN or EW_GREEN, active vehicles <i>V</i><sub>act</sub>, active halted vehicles <i>H</i><sub>act</sub>, approaching vehicles <i>A</i><sub>act</sub> = max(0, <i>V</i><sub>act</sub> − <i>H</i><sub>act</sub>), opposing vehicles <i>V</i><sub>opp</sub>, and opposing halted vehicles <i>H</i><sub>opp</sub> determine required remaining green <i>r</i><sub>need</sub> in (5):", st["Body"]))
    story.append(eq_block(st, "r<sub>need</sub> = clip( round(2.0·H<sub>act</sub> + 1.5·A<sub>act</sub> + 4),<br/>max(0, 15 − t<sub>el</sub>), max(0, 65 − t<sub>el</sub>) )", 5))
    story.append(Paragraph("At most once per green phase when remaining time <i>t</i><sub>rem</sub> ≤ 8 s, a 4 s platoon extension fires under (6):", st["Body"]))
    story.append(eq_block(st, "(A<sub>act</sub> ≥ 2 ∨ V<sub>act</sub> ≥ 3) ∧ (t<sub>el</sub> + 4 ≤ 65) ∧ (H<sub>opp</sub> &lt; 8)  ⇒  t<sub>rem</sub> ← t<sub>rem</sub> + 4", 6))
    story.append(Paragraph("Once <i>t</i><sub>el</sub> ≥ 15 s, early gap-out (<i>t</i><sub>rem</sub> ← 2 s when <i>V</i><sub>act</sub> = 0 and opposing demand exists), opposing-queue truncation (when <i>H</i><sub>opp</sub> ≥ 5 and <i>t</i><sub>rem</sub> &gt; 6 s), or smooth demand reduction (when <i>r</i><sub>need</sub> &lt; <i>t</i><sub>rem</sub> − 2) may trigger. Step evaluation logs aggregate queue proxy <i>Q</i><sub>agg</sub>(<i>t</i>) in (7) as the sum of vehicle length plus minimum gap across halted incoming vehicles (speed &lt; 0.1 m/s):", st["Body"]))
    story.append(eq_block(st, "Q<sub>agg</sub>(t) = Σ<sub>v ∈ V_in(t), v_spd &lt; 0.1</sub> (L<sub>v</sub> + g<sub>min,v</sub>)", 7))
    story.append(Paragraph(
        "With SUMO defaults <i>L<sub>v</sub></i> = 5.0 m and <i>g</i><sub>min,v</sub> = 2.5 m, <i>Q</i><sub>agg</sub>(<i>t</i>) equals 7.5 m per stopped car. This metric is a spatial spacing estimate over halted vehicles rather than a physical loop-detector reading.",
        st["Body"],
    ))

    story.append(Paragraph("C. Webster-Based Constrained Static Baseline Methodology", st["SubSec"]))
    story.append(Paragraph("Rather than comparing adaptive timing only against an uncalibrated 35 s/35 s timer, we also calibrated a <b>Webster-based constrained static baseline</b> (webster_fixed) offline using calibrate_webster.py and solve_webster_constrained.py. Equation (8) gives Webster's classical optimal cycle <i>C</i><sub>0</sub> and critical flow ratio sum <i>Y</i> [2]:", st["Body"]))
    story.append(eq_block(st, "C<sub>0</sub> = (1.5·L + 5) / (1 − Y),   Y = Σ<sub>i ∈ {NS, EW}</sub> (q<sub>crit,i</sub> / S<sub>eff</sub>)", 8))
    story.append(Paragraph(
        "In calibrate_webster.py, unopposed two-lane SUMO saturation flow was measured on junction_4way_sem5.net.xml (N_in continuous discharge across steps 21–80 under 1/3 left, 1/3 straight, 1/3 right turning proportions), yielding 49 veh/60 s = 2,940 veh/h (1,470 veh/h/lane). Applying an assumed permissive shared-lane left-turn impedance factor <i>f</i><sub>LT</sub> = 0.85 gives effective saturation flow <i>S</i><sub>eff</sub> = 2,940 × 0.85 ≈ 2,500 veh/h. Using two phases with 3 s yellow + 2 s all-red clearance per phase gives total lost time <i>L</i> = 10 s. Operational signal constraints match the adaptive controller (<i>g</i><sub>min</sub> = 15 s, <i>g</i><sub>max</sub> = 65 s, minimum feasible cycle <i>C</i><sub>min</sub> = 2·<i>g</i><sub>min</sub> + <i>L</i> = 40 s).",
        st["Body"],
    ))
    story.append(Paragraph(
        "Why final splits differ from unconstrained Webster (8): evaluating critical 3600 s hourly demands <i>q</i><sub>crit</sub> = (max(<i>q</i><sub>N</sub>, <i>q</i><sub>S</sub>), max(<i>q</i><sub>E</sub>, <i>q</i><sub>W</sub>)) yields unconstrained <i>C</i><sub>0</sub> = 38.46 s (<i>Y</i> = 0.480, raw greens 14.23 s/14.23 s) for balanced (600/600 veh/h), <i>C</i><sub>0</sub> = 38.46 s (<i>Y</i> = 0.480, raw 21.35 s/7.12 s) for unequal (900/300 veh/h), and <i>C</i><sub>0</sub> = 44.44 s (<i>Y</i> = 0.550, raw 20.04 s/14.40 s) for peak_surge (800/575 veh/h 1 h average). In every scenario, at least one unconstrained green falls below <i>g</i><sub>min</sub> = 15 s (14.23 s, 7.12 s, and 14.40 s). Therefore, solve_webster_constrained.py performs an exhaustive constrained integer grid search over (<i>g</i><sub>NS</sub>, <i>g</i><sub>EW</sub>) ∈ [15, 65]<sup>2</sup> subject to <i>X<sub>i</sub></i> = <i>y<sub>i</sub>·C/g<sub>i</sub></i> &lt; 0.99, minimizing demand-weighted two-term Webster delay (<i>q</i><sub>NS</sub>·<i>D</i><sub>NS</sub> + <i>q</i><sub>EW</sub>·<i>D</i><sub>EW</sub>)/(<i>q</i><sub>NS</sub> + <i>q</i><sub>EW</sub>) where <i>D<sub>i</sub></i> = 0.9·[<i>C</i>(1 − λ<sub><i>i</i></sub>)<sup>2</sup>/(2(1 − λ<sub><i>i</i></sub>·<i>X<sub>i</sub></i>)) + <i>X<sub>i</sub></i><sup>2</sup>/(2·<i>q<sub>i</sub></i>·(1 − <i>X<sub>i</sub></i>))] and λ<sub><i>i</i></sub> = <i>g<sub>i</sub>/C</i>. This exact constrained optimization produces: balanced → 15 s / 15 s (<i>C</i> = 40 s, <i>D</i> = 12.32 s, <i>X</i> = 0.640/0.640); unequal → 35 s / 15 s (<i>C</i> = 60 s, <i>D</i> = 11.75 s, <i>X</i> = 0.617/0.480, outperforming proportional 45 s/15 s at <i>C</i> = 70 s, <i>D</i> = 12.16 s); and peak_surge → 20 s / 15 s (<i>C</i> = 45 s, <i>D</i> = 14.23 s, <i>X</i> = 0.720/0.690).",
        st["Body"],
    ))
    story.append(Paragraph(
        "<i>Webster Calibration Methodological Limitations:</i> (1) <i>f</i><sub>LT</sub> = 0.85 is an engineering modeling assumption rather than an empirically measured permissive opposing-conflict reduction; (2) peak_surge calibration optimizes over the full 3600 s average critical flows (800/575 veh/h) rather than the transient 900–2100 s surge intensity (1,575/900 veh/h); and (3) calibration was executed in a standalone script whose resulting WEBSTER_FIXED_SPLITS tuple table is embedded in experiment_runner.py.",
        st["Body"],
    ))

    story.append(Paragraph("D. Control Algorithms", st["SubSec"]))
    story.append(Paragraph("Algorithms 1 and 2 define the 3-step heuristic pipeline cadence and 1 Hz GLIDE refinement loop.", st["Body"]))
    story.append(alg_block(
        st, "Algorithm 1: Four-Agent Rule Pipeline & Phase Staging",
        [
            "<i>Input:</i> TraCI step telemetry; active phase <i>p</i>; step index <i>k</i>",
            "<i>Output:</i> Updated pending greens (g<sub>NS</sub>*, g<sub>EW</sub>*), dispatch status",
            "1. <b>if</b> <i>k</i> mod 3 == 1 <b>then</b>",
            "2. &nbsp;&nbsp;Build TrafficState snapshot with unique decision_id",
            "3. &nbsp;&nbsp;mon_res ← Agent 1 (process_state) across N, S, E, W",
            "4. &nbsp;&nbsp;ana_res ← Agent 2 (analyze_patterns) severity &amp; ranking",
            "5. &nbsp;&nbsp;opt_res ← Agent 3 (compute_timing_plan) Eqs. (1)–(4), [15,65] s",
            "6. &nbsp;&nbsp;sup_res ← Agent 4 (evaluate_and_dispatch) bounds [10, 90] s",
            "7. &nbsp;&nbsp;<b>if</b> sup_res.executed_on_hardware == True <b>then</b>",
            "8. &nbsp;&nbsp;&nbsp;&nbsp;pending_ns_green ← sup_res.approved_green_ns",
            "9. &nbsp;&nbsp;&nbsp;&nbsp;pending_ew_green ← sup_res.approved_green_ew",
            "10. <b>upon</b> entry to NS_GREEN (or EW_GREEN) <b>do</b>",
            "11. &nbsp;&nbsp;Clamp pending_green to [15, 65] s; call setPhaseDuration",
        ],
    ))
    story.append(alg_block(
        st, "Algorithm 2: GLIDE-Inspired Dynamic Phase Control Loop",
        [
            "<i>Input:</i> Active green phase, <i>t</i><sub>el</sub>, <i>t</i><sub>rem</sub>, glide_ext_applied",
            "<i>Output:</i> Adjusted remaining green <i>t'</i><sub>rem</sub> (15 ≤ <i>t</i><sub>el</sub> + <i>t'</i><sub>rem</sub> ≤ 65 s)",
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

    # Section V
    story.append(Paragraph("V. IMPLEMENTATION AND HARDWARE INTEGRATION", st["Sec"]))
    story.append(Paragraph(
        "The software implementation pairs a Python 3 / FastAPI backend (main.py) streaming 1 Hz telemetry (/ws/signals) with a React 18 / Tailwind CSS / Recharts / React-Three-Fiber operator dashboard (\"Cyber-Command 2.0\"). Stage 3 synchronized MQTT topics between HardwareMQTTClient (mqtt_client.py) and ESP32 Dev Module firmware (esp32_traffic_controller.ino) via Mosquitto (:1883), as depicted in Fig. 3.",
        st["Body"],
    ))
    story.append(fig_block(st, "fig3_mqtt_esp32_bridge.png", "Fig. 3. Synchronized MQTT messaging and ESP32 failsafe target architecture across Mosquitto (:1883) showing software RTT computation logic and unverified physical hardware boundary.", w_in=3.30))
    story.append(Paragraph("Key protocol behavior and hardware verification status:", st["Body"]))
    for lbl, txt in [
        ("• Single Authoritative Topic &amp; Deduplication: ", "Phase changes and 4.0 s keepalives publish at QoS 1 on traffic/signals/control (normalizing WE_GREEN to EW_GREEN) with a sequential command_id (CMD-YYYYMMDD-HHMMSS-NNNNN). The ESP32 sketch ignores duplicate executions of the same command_id while still replying with an acknowledgement."),
        ("• Command Correlation &amp; Software RTT Computation Logic: ", "HardwareMQTTClient stores dispatch timestamps via time.perf_counter() in a thread-safe pending dictionary keyed by command_id. When a matching reply arrives on traffic/esp32/ack, the backend computes RTT = (t<sub>ack</sub> − t<sub>tx</sub>) × 1000 ms (replacing earlier hardcoded latency values), while unacknowledged messages time out cleanly via ack_timeout_count instead of faking replies."),
        ("• Firmware GPIO Target &amp; 15 s Watchdog Implementation: ", "esp32_traffic_controller.ino maps 12 pins—North (25, 26, 27), South (32, 33, 14), East (13, 23, 22), West (21, 19, 18) for R/Y/G—and checks digitalRead() interlocks (g + y + r = 1 per arm; ¬(NS_G ∧ EW_G)). Heartbeats every 2.0 s and an LWT OFFLINE status use traffic/system/heartbeat. After 15000 ms without a command, a non-blocking watchdog clears any active green through a 3000 ms yellow phase before holding ALL_RED."),
    ]:
        story.append(Paragraph(f"<i>{lbl}</i>{txt}", st["Bullet"]))

    story.append(Paragraph(
        "<i>Hardware Validation Scope:</i> Unit tests (backend/app/tests/, 13 modules) and live Mosquitto broker checks (verify_stage3_mosquitto.py) verified single-topic deduplication, unique command_id sequencing across six phases, clean timeout tracking (ack_timeouts ≥ 6 with acks_received = 0 and latest_rtt_ms = None), and the removal of mock Wi-Fi RSSI fields. <b>Physical ESP32 actuation, live acknowledgement reception from wired microcontroller hardware, bench watchdog switching, and empirical physical hardware RTT measurements remain NOT VERIFIED until physical bench testing is carried out.</b>",
        st["Body"],
    ))

    # Section VI
    story.append(Paragraph("VI. RESULT AND EVALUATION", st["Sec"]))
    story.append(Paragraph("A. Experimental Setup and Integrity Audit", st["SubSec"]))
    story.append(Paragraph(
        "All simulations ran deterministically in Eclipse SUMO 1.27.1 on junction_4way_sem5.net.xml (two 189.60 m lanes per approach, 13.89 m/s speed limit, 1.0 s steps) using three passenger-car demand profiles (scenario_generator.py): balanced (2,400 trips, 0–3600 s, uniform 25%), unequal (2,400 trips, 75% NS arterial [37.5% N / 37.5% S] and 25% EW cross street [12.5% E / 12.5% W]), and peak_surge (2,600 trips: 0–900 s warm-up at 0.5 veh/s uniform; 900–2100 s surge at 1.25 veh/s weighted 35% N, 30% S, 20% E, 15% W; 2100–3600 s recovery at ~0.433 veh/s uniform).",
        st["Body"],
    ))
    story.append(Paragraph(
        "Pilot seeds [42, 43] were kept outside the evaluation dataset. Ten new paired seeds (101, 202, 303, 404, 505, 606, 707, 808, 909, 1010) were run across all three controllers (fixed_time 35 s/35 s, the Webster-based constrained static baseline webster_fixed, and adaptive_4agent), totaling 90 runs (540 output files; 2,684.6 s runtime). Each of the 30 (scenario, seed) triplets shared identical network and route SHA-256 hashes and finished with 100% completed trips (final_running = 0), conflict_green_steps = 0, exact 3.0 s yellow and 2.0 s all-red transitions, zero teleports, and zero SUMO summary.xml collisions.",
        st["Body"],
    ))
    story.append(Paragraph(
        "<i>Collision-Check Scope:</i> Saved &lt;sumoConfiguration&gt; logs from all 90 runs show SUMO used collision.action = \"teleport\", ignore-accidents = false, collision.mingap-factor = -1, and <b>collision.check-junctions = false</b>. As a result, edge/lane longitudinal collisions were checked and measured at zero, whereas <b>internal intersection-box collisions remain NOT VERIFIED</b>.",
        st["Body"],
    ))

    story.append(Paragraph("B. Complete-Trip Performance and Statistical Audit", st["SubSec"]))
    story.append(Paragraph(
        "Figure 4 and Table I report the 18 primary complete-trip (tripinfo.xml) paired comparisons across 10 seeds (df = 9), listing mean differences, 95% confidence intervals, <i>t</i>-statistics, Cohen's <i>d<sub>z</sub></i>, raw two-sided <i>t</i>-test <i>p</i>-values, <b>Holm-18</b> adjusted <i>p</i>-values [13] copied directly from task3_full_60test_correction_verification.csv, and exact two-sided Wilcoxon signed-rank <i>p</i>-values [14] (2<sup>10</sup> = 1024 permutations; floor <i>p</i> = 0.001953). Because final_eval_paired_statistics.csv stores unadjusted <i>p</i>-values only, both the 18-test primary tripinfo family (15/18 significant) and the full 60-test audit family (53/60 significant across trip, step, and approach metrics) were cross-checked in task3_full_60test_correction_verification.csv within 0.0005 rounding.",
        st["Body"],
    ))

    # Keep Fig 4 and summary paragraph on Page 4, then force Page 5 TableTop template cleanly!
    story.append(fig_block(st, "fig4_tripinfo_comparison.png", "Fig. 4. Complete-trip waiting time (left) and travel time (right) means ± 1 SD across scenarios and controllers (n = 10 paired seeds).", w_in=3.30))

    # Table I (10 cols across 7.38 in) & Table II (8 cols across 7.38 in) placed in TableTop band
    t1_headers = ["Scenario", "Baseline", "Metric", "Mean: B → Adapt", "Diff (% Chg)", "95% CI of Diff", "t (dz)", "Raw p", "Holm-18 p", "Wilcoxon p"]
    t1_raw = [
        ["balanced", "fixed_time", "Wait (s)", "15.186 → <b>12.231</b>", "-2.955 (-19.46%)", "[-3.230, -2.680]", "-24.31 (-7.69)", "&lt;1e-6", "&lt;1e-6", "0.00195"],
        ["balanced", "fixed_time", "Loss (s)", "25.149 → <b>21.972</b>", "-3.177 (-12.63%)", "[-3.587, -2.767]", "-17.53 (-5.54)", "&lt;1e-6", "&lt;1e-6", "0.00195"],
        ["balanced", "fixed_time", "Travel (s)", "54.476 → <b>51.300</b>", "-3.176 (-5.83%)", "[-3.584, -2.768]", "-17.62 (-5.57)", "&lt;1e-6", "&lt;1e-6", "0.00195"],
        ["balanced", "webster", "Wait (s)", "12.719 → 12.231", "-0.489 (-3.84%)", "[-1.041, +0.063]", "-2.00 (-0.63)", "<b>0.0762 NS</b>", "<b>0.2287 NS</b>", "<b>0.1309 NS</b>"],
        ["balanced", "webster", "Loss (s)", "23.520 → <b>21.972</b>", "-1.548 (-6.58%)", "[-2.460, -0.635]", "-3.84 (-1.21)", "0.00398", "0.01992", "0.00195"],
        ["balanced", "webster", "Travel (s)", "52.846 → <b>51.300</b>", "-1.546 (-2.93%)", "[-2.458, -0.633]", "-3.83 (-1.21)", "0.00401", "0.01992", "0.00195"],
        ["unequal", "fixed_time", "Wait (s)", "59.333 → <b>17.070</b>", "-42.263 (-71.23%)", "[-44.271, -40.255]", "-47.61 (-15.06)", "&lt;1e-6", "&lt;1e-6", "0.00195"],
        ["unequal", "fixed_time", "Loss (s)", "91.162 → <b>30.833</b>", "-60.329 (-66.18%)", "[-63.699, -56.958]", "-40.49 (-12.80)", "&lt;1e-6", "&lt;1e-6", "0.00195"],
        ["unequal", "fixed_time", "Travel (s)", "120.497 → <b>60.169</b>", "-60.328 (-50.07%)", "[-63.703, -56.953]", "-40.43 (-12.79)", "&lt;1e-6", "&lt;1e-6", "0.00195"],
        ["unequal", "webster", "Wait (s)", "<b>11.741</b> → 17.070", "+5.329 (+45.39%)", "[+4.320, +6.338]", "+11.95 (+3.78)", "1.0e-6", "9.0e-6", "0.00195"],
        ["unequal", "webster", "Loss (s)", "<b>21.702</b> → 30.833", "+9.131 (+42.08%)", "[+7.240, +11.023]", "+10.92 (+3.45)", "2.0e-6", "1.7e-5", "0.00195"],
        ["unequal", "webster", "Travel (s)", "<b>51.035</b> → 60.169", "+9.133 (+17.90%)", "[+7.240, +11.027]", "+10.91 (+3.45)", "2.0e-6", "1.7e-5", "0.00195"],
        ["peak_surge", "fixed_time", "Wait (s)", "60.737 → <b>52.654</b>", "-8.083 (-13.31%)", "[-9.522, -6.644]", "-12.71 (-4.02)", "&lt;1e-6", "6.0e-6", "0.00195"],
        ["peak_surge", "fixed_time", "Loss (s)", "92.629 → 91.048", "-1.581 (-1.71%)", "[-3.703, +0.541]", "-1.69 (-0.53)", "<b>0.1263 NS</b>", "<b>0.2512 NS</b>", "<b>0.1055 NS</b>"],
        ["peak_surge", "fixed_time", "Travel (s)", "121.957 → 120.372", "-1.584 (-1.30%)", "[-3.707, +0.538]", "-1.69 (-0.53)", "<b>0.1256 NS</b>", "<b>0.2512 NS</b>", "<b>0.1055 NS</b>"],
        ["peak_surge", "webster", "Wait (s)", "56.426 → <b>52.654</b>", "-3.772 (-6.68%)", "[-5.738, -1.805]", "-4.34 (-1.37)", "0.00188", "0.01130", "0.00195"],
        ["peak_surge", "webster", "Loss (s)", "102.077 → <b>91.048</b>", "-11.029 (-10.80%)", "[-14.120, -7.938]", "-8.07 (-2.55)", "2.1e-5", "0.00017", "0.00195"],
        ["peak_surge", "webster", "Travel (s)", "131.401 → <b>120.372</b>", "-11.029 (-8.39%)", "[-14.119, -7.939]", "-8.07 (-2.55)", "2.1e-5", "0.00017", "0.00195"],
    ]
    t1_rows = [[Paragraph(h, st["TblHdrL"] if j < 3 else st["TblHdr"]) for j, h in enumerate(t1_headers)]]
    for r in t1_raw:
        t1_rows.append([Paragraph(c, st["TblCellL"] if j < 3 else st["TblCell"]) for j, c in enumerate(r)])

    t1 = Table(t1_rows, colWidths=[0.60*inch, 0.62*inch, 0.54*inch, 1.00*inch, 0.96*inch, 1.02*inch, 0.80*inch, 0.60*inch, 0.62*inch, 0.62*inch])
    t1.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEABOVE", (0, 7), (-1, 7), 0.4, colors.grey),
        ("LINEABOVE", (0, 13), (-1, 13), 0.4, colors.grey),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 1.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    t2_headers = ["Scenario", "Controller", "Queue Proxy (m)", "Speed (km/h)", "N / S Wait (s)", "E / W Wait (s)", "Adapt vs fixed_time Q", "Adapt vs webster Q"]
    t2_raw = [
        ["balanced", "fixed_time", "72.816 ± 1.990", "25.965 ± 0.264", "4.11 / 4.03", "4.15 / 4.03", "—", "—"],
        ["balanced", "webster", "60.764 ± 4.590", "26.969 ± 0.679", "2.34 / 2.31", "2.30 / 2.34", "—", "—"],
        ["balanced", "adaptive", "<b>58.300 ± 2.772</b>", "<b>27.640 ± 0.463</b>", "2.84 / 2.73", "2.83 / 2.76", "-19.94% (Holm-36 &lt;1e-6)", "-4.06% (<b>0.0721 NS</b>)"],
        ["unequal", "fixed_time", "265.478 ± 11.718", "12.654 ± 0.472", "8.56 / 8.68", "3.32 / 3.47", "—", "—"],
        ["unequal", "webster", "<b>55.002 ± 3.911</b>", "<b>28.299 ± 0.752</b>", "1.77 / 1.78", "5.01 / 4.82", "—", "—"],
        ["unequal", "adaptive", "80.867 ± 9.540", "24.417 ± 1.322", "3.09 / 2.99", "3.81 / 4.00", "-69.54% (Holm-36 &lt;1e-6)", "+47.03% (Holm-36 1.4e-5)"],
        ["peak_surge", "fixed_time", "310.902 ± 6.839", "15.393 ± 0.158", "7.99 / 8.12", "4.74 / 4.62", "—", "—"],
        ["peak_surge", "webster", "296.897 ± 14.625", "15.872 ± 0.295", "3.21 / 3.24", "4.15 / 3.82", "—", "—"],
        ["peak_surge", "adaptive", "<b>278.210 ± 10.693</b>", "<b>16.243 ± 0.170</b>", "4.48 / 4.59", "3.60 / 3.46", "-10.52% (Holm-36 3.2e-5)", "<b>-6.29%</b> (Holm-36 0.0185)"],
    ]
    t2_rows = [[Paragraph(h, st["TblHdrL"] if j < 2 else st["TblHdr"]) for j, h in enumerate(t2_headers)]]
    for r in t2_raw:
        t2_rows.append([Paragraph(c, st["TblCellL"] if j < 2 else st["TblCell"]) for j, c in enumerate(r)])

    t2 = Table(t2_rows, colWidths=[0.62*inch, 0.66*inch, 0.98*inch, 0.92*inch, 0.78*inch, 0.78*inch, 1.30*inch, 1.34*inch])
    t2.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEABOVE", (0, 4), (-1, 4), 0.4, colors.grey),
        ("LINEABOVE", (0, 7), (-1, 7), 0.4, colors.grey),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 1.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    story.append(Paragraph(
        "Compared with the uncalibrated 35 s/35 s timer (fixed_time), adaptive_4agent cuts trip wait sharply (-19.46%, -71.23%, and -13.31%, winning 10/10 seeds) as well as full-run queue proxy (-19.83%, -67.17%, and -8.12%); only peak_surge time loss (-1.71%, Holm-18 p = 0.2512) and travel time (-1.30%, Holm-18 p = 0.2512) miss significance (8/10 seeds). Against the Webster-based constrained static baseline, adaptive_4agent wins on every primary metric during non-stationary peak_surge flow (10/10 seeds, Holm-18 p ≤ 0.01130), trims balanced time loss (-6.58%) and travel time (-2.93%, Holm-18 p = 0.01992) with nearly flat wait (-3.84%, Holm-18 p = 0.2287), and falls behind across all 10 seeds under stationary unequal traffic (+45.39% wait, Holm-18 p = 0.000009).",
        st["Body"],
    ))

    story.append(NextPageTemplate("TableTop"))
    story.append(PageBreak())  # Cleanly starts Page 5 with TableTop template!

    # Top of Page 5 TableTop band
    story.append(Paragraph("TABLE I", st["TblTitle"]))
    story.append(Paragraph("PAIRED STATISTICAL COMPARISON OF ADAPTIVE_4AGENT VS. STATIC BASELINES (n = 10, df = 9; HOLM-18 FROM SUPPLEMENTARY AUDIT RECORD)", st["TblSub"]))
    story.append(t1)
    story.append(Spacer(1, 4))
    story.append(Paragraph("TABLE II", st["TblTitle"]))
    story.append(Paragraph("SUPPLEMENTARY COMMON-WINDOW [0, 3600) S SUMMARY &amp; PAIRED QUEUE COMPARISONS (n = 10 SEEDS)", st["TblSub"]))
    story.append(t2)
    story.append(NextPageTemplate("TwoCol"))
    story.append(FrameBreak())

    story.append(Paragraph("C. Supplementary Common-Window [0, 3600) s Robustness Analysis", st["SubSec"]))
    story.append(Paragraph(
        "Restricting traffic_eval_step.csv to the shared active-demand window 0 ≤ sim_time_s &lt; 3600 (3,599 steps per run) avoids tail-drainage bias (3,650–4,447 s) and confirms the same ranking across 36 supplementary tests (34/36 significant under Holm-36; 35/36 under exact Wilcoxon p &lt; 0.05; Table II and Fig. 5). In peak_surge, adaptive_4agent lowers the [0, 3600) s queue proxy below webster_fixed by -6.29% (-18.687 m, 10/10 seeds, Holm-36 p = 0.018508, Wilcoxon p = 0.001953). Under unequal flow, Fig. 5 (right) shows adaptive control trims minor E/W waiting (-24.00% / -16.97%, Holm-36 p ≤ 0.000952) at the cost of higher N/S arterial wait (+74.48% / +68.01%, Holm-36 p &lt; 10<sup>-6</sup>).",
        st["Body"],
    ))
    story.append(fig_block(st, "fig5_common_window_metrics.png", "Fig. 5. Supplementary common-window [0, 3600) s halted-vehicle queue proxy (left) and unequal per-approach active waiting times (right).", w_in=3.30))

    story.append(Paragraph("D. Phase Allocation Dynamics and Time-Series Behavior", st["SubSec"]))
    story.append(Paragraph(
        "Fig. 6 traces both behaviors through realized green durations (top) and the peak_surge seed-101 rolling queue curve (bottom). Under balanced traffic, adaptive_4agent averages 22.21 s NS and 21.97 s EW (404.0 phase switches per run), sparing drivers the extra stop-start lost time of the constrained Webster 40 s cycle (15 s / 15 s, 549.5 switches). Under unequal demand, however, side-street queues trigger adaptive EW extensions to 19.90 s (34.58 s / 19.90 s, 1.74:1) compared with the Webster-based constrained static split of 35.00 s / 15.00 s (2.33:1), holding back the 75% NS major flow. During the peak_surge rush wave (900–2100 s), adaptive control lengthens both greens dynamically (25.13 s / 21.08 s) and empties the 2,600-vehicle queue sooner (3,808.9 s mean clearance vs. 3,861.7 s for Webster and 4,041.9 s for fixed_time).",
        st["Body"],
    ))
    story.append(fig_block(st, "fig6_phase_greens_and_timeseries.png", "Fig. 6. Realized adaptive green phase distributions (top) and 30 s rolling queue proxy trajectory for peak_surge seed 101 (bottom).", w_in=3.30))

    # Section VII
    story.append(Paragraph("VII. CONCLUSION AND FUTURE WORKS", st["Sec"]))
    story.append(Paragraph(
        "We evaluated a deterministic, rule-based four-agent traffic signal controller built on SUMO 1.27.1 / TraCI, GLIDE dynamic phase timing (15 ≤ green ≤ 65 s), and a Mosquitto MQTT software bridge targeting ESP32 hardware. Across 90 paired runs with zero teleports and complete vehicle conservation, adaptive control lowered complete-trip waiting times by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak_surge) compared with an uncalibrated 35 s/35 s fixed-time plan (Holm-18 p ≤ 0.000006). Against the <b>Webster-based constrained static baseline</b>, adaptive timing yielded clear gains during non-stationary peak_surge demand (-6.68% wait, -10.80% time loss, -8.39% travel time across all 10 seeds) and cut balanced time loss (-6.58%). Under stationary unequal flow, however, the Webster-based constrained static baseline outperformed adaptive control across all 10 seeds (+45.39% adaptive wait) because reactive side-street green extensions pulled time away from the busy north–south arterial.",
        st["Body"],
    ))
    story.append(Paragraph(
        "Several practical limitations remain open: (1) physical ESP32 output switching, live microcontroller ACKs, bench watchdog recovery, and empirical physical hardware RTT are <b>NOT VERIFIED</b>, as current tests covered only backend command_id tracking, software RTT computation logic, deduplication, and timeouts over Mosquitto; (2) internal intersection-box collisions are <b>NOT VERIFIED</b> because collision.check-junctions was false; (3) queue lengths reflect halted-car spatial spacing (7.5 m per halted vehicle) rather than inductive loop detectors; and (4) Webster calibration assumed <i>f</i><sub>LT</sub> = 0.85 and 1 h average peak_surge demand.",
        st["Body"],
    ))
    story.append(Paragraph(
        "Next steps will focus on four upgrades: (1) wiring a physical ESP32 bench rig with 12 LEDs to measure actual Wi-Fi/MQTT RTT and watchdog transitions; (2) turning on --collision.check-junctions true alongside an Agent 5 safety check; (3) adding arterial-ratio memory inside Agent 3 so heavy main-road flows retain priority under steady imbalance; and (4) modeling mixed Indian vehicle classes and multi-junction coordination.",
        st["Body"],
    ))

    story.append(Paragraph("ACKNOWLEDGMENT", st["Sec"]))
    story.append(Paragraph(
        "The authors thank the Department of Computer Networking, PSG Polytechnic College, Coimbatore, for laboratory access, computing resources, and support during this diploma project.",
        st["Body"],
    ))

    story.append(Paragraph("REFERENCES", st["Sec"]))
    refs = [
        '[1] M. Papageorgiou, C. Diakaki, V. Dinopoulou, A. Kotsialos, and Y. Wang, "Review of road traffic control strategies," <i>Proc. IEEE</i>, vol. 91, no. 12, pp. 2043–2067, Dec. 2003, doi: 10.1109/JPROC.2003.819610.',
        '[2] F. V. Webster, "Traffic signal settings," Road Research Laboratory, London, U.K., Road Research Tech. Paper No. 39, 1958.',
        '[3] A. G. Sims and K. W. Dobinson, "The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits," <i>IEEE Trans. Veh. Technol.</i>, vol. 29, no. 2, pp. 130–137, May 1980, doi: 10.1109/T-VT.1980.23833.',
        '[4] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, "SCOOT — a traffic responsive method of coordinating signals," Transport and Road Research Laboratory, Crowthorne, U.K., TRRL Lab. Report LR 1014, 1981.',
        '[5] C. K. Keong, "The GLIDE system — Singapore\'s urban traffic control system," <i>Transport Reviews</i>, vol. 13, no. 4, pp. 295–305, 1993, doi: 10.1080/01441649308716854.',
        '[6] A. L. C. Bazzan, "Opportunities for multiagent systems and multiagent reinforcement learning in traffic control," <i>Autonomous Agents and Multi-Agent Systems</i>, vol. 18, no. 3, pp. 342–375, 2009, doi: 10.1007/s10458-008-9062-9.',
        '[7] M. Wooldridge, <i>An Introduction to MultiAgent Systems</i>, 2nd ed. Chichester, U.K.: Wiley, 2009, ISBN: 978-0-470-51946-2.',
        '[8] P. Koonce, L. Rodegerdts, K. Lee, S. Quayle, S. Beaird, C. Braud, J. Bonneson, P. Tarnoff, and T. Urbanik, <i>Traffic Signal Timing Manual</i>, Federal Highway Administration, Washington, DC, Rep. FHWA-HOP-08-024, Jun. 2008.',
        '[9] R. Zitouni, J. Petit, A. Djoudi, and L. George, "IoT-based urban traffic-light control: Modelling, prototyping and evaluation of MQTT protocol," in <i>Proc. Int. Conf. Internet of Things (iThings) and IEEE GreenCom/CPSCom/SmartData</i>, pp. 182–189, 2019, doi: 10.1109/iThings/GreenCom/CPSCom/SmartData.2019.00051.',
        '[10] A. Banks and R. Gupta, Eds., <i>MQTT Version 3.1.1</i>, OASIS Standard, Oct. 2014.',
        '[11] P. A. López, M. Behrisch, L. Bieker-Walz, J. Erdmann, Y.-P. Flötteröd, R. Hilbrich, L. Lücken, J. Rummel, P. Wagner, and E. Wießner, "Microscopic traffic simulation using SUMO," in <i>Proc. 21st IEEE Int. Conf. Intelligent Transportation Systems (ITSC)</i>, pp. 2575–2582, 2018, doi: 10.1109/ITSC.2018.8569938.',
        '[12] A. Wegener, M. Piórkowski, M. Raya, H. Hellbrück, S. Fischer, and J.-P. Hubaux, "TraCI: An interface for coupling road traffic and network simulators," in <i>Proc. 11th Communications and Networking Simulation Symp. (CNS \'08)</i>, pp. 155–163, 2008, doi: 10.1145/1400713.1400740.',
        '[13] S. Holm, "A simple sequentially rejective multiple test procedure," <i>Scandinavian Journal of Statistics</i>, vol. 6, no. 2, pp. 65–70, 1979, doi: 10.2307/4615733.',
        '[14] F. Wilcoxon, "Individual comparisons by ranking methods," <i>Biometrics Bulletin</i>, vol. 1, no. 6, pp. 80–83, Dec. 1945, doi: 10.2307/3001968.',
        '[15] P. Varaiya, "Max pressure control of a network of signalized intersections," <i>Transportation Research Part C: Emerging Technologies</i>, vol. 36, pp. 177–195, Nov. 2013, doi: 10.1016/j.trc.2013.08.014.',
        '[16] K.-L. A. Yau, J. Qadir, H. L. Khoo, M. H. Ling, and P. Komisarczuk, "A survey on reinforcement learning models and algorithms for traffic signal control," <i>ACM Computing Surveys</i>, vol. 50, no. 3, art. 34, pp. 1–38, Jun. 2017, doi: 10.1145/3068287.',
        '[17] T. Chu, J. Wang, L. Codecà, and Z. Li, "Multi-agent deep reinforcement learning for large-scale traffic signal control," <i>IEEE Trans. Intell. Transp. Syst.</i>, vol. 21, no. 3, pp. 1086–1095, Mar. 2020, doi: 10.1109/TITS.2019.2901791.',
        '[18] H. Wei, G. Zheng, V. Gayah, and Z. Li, "Recent advances in reinforcement learning for traffic signal control: A survey of models and evaluation," <i>ACM SIGKDD Explorations Newsletter</i>, vol. 22, no. 2, pp. 12–18, Dec. 2020, doi: 10.1145/3447556.3447565.',
        '[19] M. Noaeen, A. Naik, L. Goodman, J. Crebo, T. Abrar, Z. S. H. Abad, A. L. C. Bazzan, and B. Far, "Reinforcement learning in urban network traffic signal control: A systematic literature review," <i>Expert Systems with Applications</i>, vol. 199, art. 116830, Aug. 2022, doi: 10.1016/j.eswa.2022.116830.',
    ]
    for r in refs:
        story.append(Paragraph(r, st["Ref"]))

    doc.build(story)
    print(f"Saved {OUT_PDF} ({OUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
