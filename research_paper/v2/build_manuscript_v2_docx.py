"""Build Version 2 IEEE two-column DOCX manuscript matching reference format (2025385132.pdf)."""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

V2_DIR = Path(r"C:\Traffic Project\research_paper\v2")
FIG_DIR = V2_DIR / "figures"
OUT_DOCX = V2_DIR / "journal_manuscript_v2.docx"


def set_cell_margins(cell, top=35, bottom=35, left=45, right=45):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, top=None, bottom=None, insideH=None, insideV=None, left=None, right=None):
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    borders = OxmlElement("w:tblBorders")
    for edge, cfg in [("top", top), ("bottom", bottom), ("left", left), ("right", right), ("insideH", insideH), ("insideV", insideV)]:
        el = OxmlElement(f"w:{edge}")
        if cfg is None:
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(cfg.get("sz", 6)))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), cfg.get("color", "000000"))
        borders.append(el)
    tblPr.append(borders)


def set_cell_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is not None:
        tcPr.remove(tcBorders)
    tcBorders = OxmlElement("w:tcBorders")
    for edge, cfg in [("top", top), ("bottom", bottom), ("left", None), ("right", None)]:
        el = OxmlElement(f"w:{edge}")
        if cfg is None:
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(cfg.get("sz", 6)))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), cfg.get("color", "000000"))
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_section_columns(section, num_cols=2, space_inches=0.22):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(num_cols))
    cols.set(qn("w:space"), str(int(space_inches * 1440)))
    cols.set(qn("w:equalWidth"), "1")


def configure_margins(section):
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.56)
    section.right_margin = Inches(0.56)


def add_run(p, text, size=9.2, bold=False, italic=False, font="Times New Roman"):
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    return r


def add_body(doc, runs_spec, space_after=3.0, space_before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line_indent=0.0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.03
    if first_line_indent:
        pf.first_line_indent = Inches(first_line_indent)
    for item in runs_spec:
        if isinstance(item, str):
            add_run(p, item, size=9.2)
        else:
            txt, kw = item
            add_run(p, txt, **kw)
    return p


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6.0)
    pf.space_after = Pt(2.2)
    pf.keep_with_next = True
    add_run(p, text, size=9.8)
    return p


def add_subsection_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(4.0)
    pf.space_after = Pt(1.5)
    pf.keep_with_next = True
    add_run(p, text, size=9.2, italic=True)
    return p


def add_equation(doc, eq_text, eq_num):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    c_eq, c_num = tbl.cell(0, 0), tbl.cell(0, 1)
    c_eq.width = Inches(3.16)
    c_num.width = Inches(0.40)
    c_eq.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c_eq, top=20, bottom=20, left=8, right=8)
    set_cell_margins(c_num, top=20, bottom=20, left=8, right=0)

    pe = c_eq.paragraphs[0]
    pe.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pe.paragraph_format.space_before = Pt(0.5)
    pe.paragraph_format.space_after = Pt(0.5)
    add_run(pe, eq_text, size=8.6, italic=True)

    pn = c_num.paragraphs[0]
    pn.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pn.paragraph_format.space_before = Pt(0.5)
    pn.paragraph_format.space_after = Pt(0.5)
    add_run(pn, f"({eq_num})", size=8.6)


def add_figure(doc, img_name, caption, width_in=3.36):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(2.5)
    p_img.paragraph_format.space_after = Pt(1.2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(FIG_DIR / img_name), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(3.5)
    add_run(p_cap, caption, size=7.9)


def add_algorithm_box(doc, title, io_lines, steps):
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    c_hdr, c_body = tbl.cell(0, 0), tbl.cell(1, 0)
    c_hdr.width = Inches(3.54)
    c_body.width = Inches(3.54)
    set_cell_borders(c_hdr, top={"sz": 10}, bottom={"sz": 5})
    set_cell_borders(c_body, top=None, bottom={"sz": 10})
    set_cell_margins(c_hdr, top=30, bottom=30, left=35, right=35)
    set_cell_margins(c_body, top=30, bottom=35, left=35, right=35)

    ph = c_hdr.paragraphs[0]
    ph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ph.paragraph_format.space_before = Pt(0)
    ph.paragraph_format.space_after = Pt(0)
    add_run(ph, title, size=8.3, bold=True)

    pb = c_body.paragraphs[0]
    pb.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pb.paragraph_format.space_before = Pt(0)
    pb.paragraph_format.space_after = Pt(1.0)
    pb.paragraph_format.line_spacing = 1.02
    for idx, (lbl, val) in enumerate(io_lines):
        if idx > 0:
            pb = c_body.add_paragraph()
            pb.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pb.paragraph_format.space_before = Pt(0)
            pb.paragraph_format.space_after = Pt(1.0)
            pb.paragraph_format.line_spacing = 1.02
        add_run(pb, lbl + " ", size=7.8, italic=True)
        add_run(pb, val, size=7.8)

    for st in steps:
        ps = c_body.add_paragraph()
        ps.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ps.paragraph_format.space_before = Pt(0)
        ps.paragraph_format.space_after = Pt(0.8)
        ps.paragraph_format.line_spacing = 1.02
        for item in st:
            if isinstance(item, str):
                add_run(ps, item, size=7.8)
            else:
                txt, kw = item
                add_run(ps, txt, **kw)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2.5)


def add_ieee_table(doc, title_top, subtitle, headers, rows, col_widths, bold_cells=None, left_cols=3):
    p_t1 = doc.add_paragraph()
    p_t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1.paragraph_format.space_before = Pt(3.5)
    p_t1.paragraph_format.space_after = Pt(0.5)
    p_t1.paragraph_format.keep_with_next = True
    add_run(p_t1, title_top, size=8.3)

    p_t2 = doc.add_paragraph()
    p_t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t2.paragraph_format.space_before = Pt(0)
    p_t2.paragraph_format.space_after = Pt(2.0)
    p_t2.paragraph_format.keep_with_next = True
    add_run(p_t2, subtitle.upper(), size=7.8)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, top={"sz": 10}, bottom={"sz": 10})

    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.width = Inches(col_widths[j])
        set_cell_margins(cell, top=25, bottom=25, left=22, right=22)
        set_cell_borders(cell, top={"sz": 10}, bottom={"sz": 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j < left_cols else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_run(p, htxt, size=6.8, bold=True)

    bold_cells = bold_cells or set()
    for i, row in enumerate(rows):
        is_last = (i == len(rows) - 1)
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.width = Inches(col_widths[j])
            set_cell_margins(cell, top=18, bottom=18, left=22, right=22)
            top_b = {"sz": 4, "color": "AAAAAA"} if (i > 0 and row[0] != rows[i - 1][0]) else None
            bot_b = {"sz": 10} if is_last else None
            set_cell_borders(cell, top=top_b, bottom=bot_b)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j < left_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            add_run(p, val, size=6.7, bold=((i, j) in bold_cells))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2.5)


def build_docx():
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.2)

    sec0 = doc.sections[0]
    configure_margins(sec0)
    set_section_columns(sec0, num_cols=1)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(1)
    p_title.paragraph_format.space_after = Pt(6)
    p_title.paragraph_format.line_spacing = 1.08
    add_run(p_title, "Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management", size=19.5)

    authors_row1 = [
        ("P Abirami*", [("Computer Networking", True, 8.6), ("PSG Polytechnic College", False, 8.6), ("pab.dcn@psgpolytech.ac.in", False, 8.0), ("*Corresponding Author", False, 8.0)]),
        ("Logan Jerry J", [("Department of Computer Networking", True, 8.6), ("PSG Polytechnic College", False, 8.6), ("Coimbatore, Tamil Nadu, India", False, 8.6), ("[Institutional Email – To Be Confirmed]", False, 8.0)]),
        ("Jeevaharan K", [("Department of Computer Networking", True, 8.6), ("PSG Polytechnic College", False, 8.6), ("Coimbatore, Tamil Nadu, India", False, 8.6), ("[Institutional Email – To Be Confirmed]", False, 8.0)]),
    ]
    authors_row2 = [
        ("Manikandan D", [("Department of Computer Networking", True, 8.6), ("PSG Polytechnic College", False, 8.6), ("Coimbatore, Tamil Nadu, India", False, 8.6), ("[Institutional Email – To Be Confirmed]", False, 8.0)]),
        ("Yogeshwaran P", [("Department of Computer Networking", True, 8.6), ("PSG Polytechnic College", False, 8.6), ("Coimbatore, Tamil Nadu, India", False, 8.6), ("[Institutional Email – To Be Confirmed]", False, 8.0)]),
        ("Krishnaa Subramani", [("Department of Computer Networking", True, 8.6), ("PSG Polytechnic College", False, 8.6), ("Coimbatore, Tamil Nadu, India", False, 8.6), ("[Institutional Email – To Be Confirmed]", False, 8.0)]),
    ]
    for row_list, col_w in [(authors_row1, 2.44), (authors_row2, 2.44)]:
        ta = doc.add_table(rows=1, cols=len(row_list))
        ta.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(ta)
        for idx, (name, meta_lines) in enumerate(row_list):
            c = ta.cell(0, idx)
            c.width = Inches(col_w)
            set_cell_margins(c, top=12, bottom=28, left=16, right=16)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0.5)
            add_run(p, name, size=9.6, bold=True)
            for line, it, sz in meta_lines:
                pl = c.add_paragraph()
                pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pl.paragraph_format.space_before = Pt(0)
                pl.paragraph_format.space_after = Pt(0.5)
                pl.paragraph_format.line_spacing = 1.02
                add_run(pl, line, size=sz, italic=it)

    sec_body = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_body)
    set_section_columns(sec_body, num_cols=2, space_inches=0.22)

    add_body(
        doc,
        [
            ("Abstract—", {"size": 8.8, "bold": True, "italic": True}),
            (
                "Fixed-time traffic signals struggle when approach volumes become uneven or spike suddenly during rush hours, causing queues and intersection wait times to grow rapidly. In this paper, we implement and evaluate a four-agent adaptive signal controller that connects Eclipse SUMO 1.27.1 (via TraCI) to a deterministic rule-based Monitoring–Analysis–Optimization–Supervisor pipeline, GLIDE-inspired dynamic phase timing, and an MQTT hardware bridge aimed at ESP32 controllers. The Semester 5 control loop uses explicit scoring heuristics and threshold rules rather than neural networks, reinforcement learning, large language models, or generative AI. All controllers operate on the same six-phase signal cycle with 3 s yellow and 2 s all-red clearance intervals. Software and local Mosquitto broker checks confirmed command deduplication, unique command_id tracking, backend round-trip time (RTT) calculation logic for matched acknowledgements, heartbeat timeout detection, and a 15 s firmware watchdog. However, physical ESP32 bench execution, live hardware acknowledgements, empirical physical RTT measurements, and internal-junction collision checking (collision.check-junctions = false) remain NOT VERIFIED. Across 90 paired SUMO runs (3 scenarios × 3 controllers × 10 random seeds, df = 9) with full vehicle conservation and zero teleports, the four-agent controller cut complete-trip waiting time by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak surge) compared with an uncalibrated 35 s/35 s fixed-time plan (Holm-18 p < 10⁻⁵). Against a Webster-based constrained static baseline, adaptive timing improved non-stationary peak-surge flow (-6.68% wait, Holm-18 p = 0.011299; -10.80% time loss, Holm-18 p = 0.000165), whereas the Webster-based constrained static baseline performed better under stationary unequal demand (+45.39% adaptive wait penalty, Holm-18 p = 0.000009).",
                {"size": 8.6, "bold": True},
            ),
        ],
        space_after=3.0,
    )

    add_body(
        doc,
        [
            ("Keywords—", {"size": 8.8, "bold": True, "italic": True}),
            ("Adaptive Traffic Signal Control, Multi-Agent Systems, Rule-Based Control, SUMO, TraCI, GLIDE Timing, Webster-Based Constrained Baseline, MQTT Protocol.", {"size": 8.6, "bold": True}),
        ],
        space_after=4.5,
    )

    # Section I
    add_section_heading(doc, "I. INTRODUCTION")
    add_body(doc, ["Pre-timed traffic signals run on fixed schedules and cannot respond when traffic tilts heavily toward one corridor or surges during peak travel periods [1]. Under uneven or shifting demand, fixed splits leave saturated approaches waiting while giving spare green time to light movements [1], [2]. Responsive controllers avoid this waste by adjusting green durations continuously from live detector and queue measurements [3]–[5]."], first_line_indent=0.14)
    add_body(doc, ["Building an adaptive signal controller that is dependable and easy to verify raises three practical issues. First, many prototypes pack sensing, congestion estimation, and phase-switching code into one tightly coupled script, making timing limits hard to audit [6], [7]. Second, new controllers are often tested only against symmetric timers rather than well-tuned static plans built from Webster's minimum-delay equations and standard timing manuals [2], [8], which hides whether gains come from real-time adaptation or merely fixing a poor fixed split. Third, sending signal commands to roadside microcontrollers over Message Queuing Telemetry Transport (MQTT) links requires clean command tracking, state synchronization, and safe timeouts if messages stop [9], [10]."], first_line_indent=0.14)
    add_body(doc, ["To examine these problems in practice, we developed a modular four-agent adaptive traffic controller—provisionally titled an Agentic AI-Driven system because sensing, diagnosis, timing calculation, and policy supervision are divided across four autonomous agents—while relying exclusively on deterministic rules and explicit arithmetic instead of reinforcement learning, neural networks, or large language models. Coupled to Eclipse SUMO 1.27.1 [11] over TraCI [12], the four-agent chain updates every three simulation steps alongside a 1 Hz GLIDE-inspired [5] phase adjuster across a fixed six-phase cycle (NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED). A Python-to-Mosquitto MQTT client also handles deduplicated command dispatch, unique command_id acknowledgement correlation, software RTT computation logic, and an ESP32 firmware target with a 15 s watchdog."], first_line_indent=0.14)
    add_body(doc, ["This paper makes three main contributions: (1) a transparent four-agent rule pipeline paired with GLIDE green timing (15 ≤ green ≤ 65 s) inside a locked six-phase clearance sequence with zero conflicting greens; (2) a Mosquitto-tested MQTT messaging protocol with command_id tracking, software RTT calculation logic for matched ACKs, heartbeat timeout checks, and a 15 s firmware watchdog target (software protocol verified; physical ESP32 hardware tests and live physical RTT NOT VERIFIED); and (3) a 90-run paired SUMO evaluation across 10 random seeds comparing adaptive control against both an uncalibrated 35 s/35 s timer and a Webster-based constrained static baseline [2], checked with Holm-Bonferroni [13], exact Wilcoxon [14], and [0, 3600) s common-window tests."], first_line_indent=0.14)

    # Section II
    add_section_heading(doc, "II. RELATED WORKS")
    add_subsection_heading(doc, "A. Classical Fixed-Time and Adaptive Traffic Signal Control")
    add_body(doc, ["Classical isolated signal design rests on Webster's cycle and delay equations [2] and highway capacity timing procedures [8], which set green splits from critical arrival-to-saturation ratios. Fixed plans work well when flows match steady design assumptions, but delays rise quickly once volumes shift [1]. Responsive field systems handle demand swings using live measurements: SCATS updates splits, offsets, and cycle times from degree-of-saturation indicators [3]; SCOOT adjusts cyclic flow profiles from upstream loop detectors [4]; and Singapore's GLIDE system extends or terminates greens dynamically via gap-out checks and opposing-queue limits [5]. From a queueing theory perspective, Varaiya's Max-Pressure rule [15] balances network queues using upstream-downstream pressure differences."], first_line_indent=0.14)
    add_subsection_heading(doc, "B. Multi-Agent Architectures in Signal Control")
    add_body(doc, ["Splitting signal control across cooperating agents cleanly separates data collection, congestion diagnosis, timing math, and safety checks [6], [7]. Recent surveys highlight widespread work on multi-agent reinforcement learning (MARL) inside SUMO/TraCI simulations [11], [12], [16]–[19]. At the same time, systematic reviews note that learning-based controllers often struggle with unstable training, opaque safety limits, and weak comparisons against properly tuned fixed-time traffic engineering baselines [18], [19]. Deterministic rule-based multi-agent pipelines avoid training drift and let engineers verify exact operating bounds before field deployment."], first_line_indent=0.14)
    add_subsection_heading(doc, "C. IoT Middleware and Hardware Synchronization")
    add_body(doc, ["Connecting traffic control software to roadside hardware often relies on MQTT [10] for compact publish/subscribe messages, QoS 1 delivery, and Last Will and Testament (LWT) disconnect notices. Zitouni et al. [9] modeled and tested MQTT signal control, noting that command correlation and bounded latency should be checked before connecting live hardware."], first_line_indent=0.14)
    add_subsection_heading(doc, "D. Synthesis and Research Gap")
    add_body(doc, ["Few prototype signal studies combine all three safeguards together: (1) direct testing against a Webster-based constrained static baseline [2], (2) paired multi-seed experiments using Holm-Bonferroni family-wise correction [13], exact Wilcoxon tests [14], and matched common-window filtering, and (3) a clear boundary between software broker checks and unverified physical hardware or junction-internal collision checks. Version 2 of our study puts all three practices in place."], first_line_indent=0.14)

    # Section III
    add_section_heading(doc, "III. SYSTEM ARCHITECTURE")
    add_subsection_heading(doc, "A. Overview")
    add_body(doc, ["The testbed connects microscopic traffic simulation, deterministic multi-agent timing logic, and MQTT hardware messaging across three layers (Fig. 1). Layer 1 runs Eclipse SUMO 1.27.1 and reads live vehicle states over TraCI. Layer 2 executes the four rule-based agents (Monitoring → Analysis → Optimization → Supervisor) every three simulation steps alongside 1 Hz GLIDE green adjustment. Layer 3 runs the six-phase signal plan in SUMO and publishes deduplicated JSON commands through a local Mosquitto broker (:1883) for the FastAPI/React dashboard and ESP32 target."], first_line_indent=0.14)
    add_figure(doc, "fig1_system_architecture.png", "Fig. 1. Three-layer system architecture integrating SUMO/TraCI simulation, the four-agent rule-based pipeline with GLIDE timing, and the MQTT/ESP32 target layer.", width_in=3.34)

    add_subsection_heading(doc, "B. Multi-Agent Pipeline Components")
    add_body(doc, ["Fig. 2 illustrates the four sequential agents and their linkage to the six-phase signal cycle:"], first_line_indent=0.14)
    add_figure(doc, "fig2_four_agent_pipeline.png", "Fig. 2. Four-agent heuristic decision pipeline coupled to the synchronized six-phase signal sequence (15 ≤ green ≤ 65 s).", width_in=3.34)
    for prefix, rest in [
        ("1) Agent 1 — Traffic Monitoring Agent (agent-1): ", "Rule-based telemetry preprocessor aggregating per-approach (North, South, East, West) active vehicle counts, halting counts (speed < 0.1 m/s), stage-2 spacing queue estimates, mean speeds, measured vehicle waiting times, and edge densities (veh/km)."),
        ("2) Agent 2 — Traffic Analysis Agent (agent-2): ", "Rule-based severity classifier (LOW, MEDIUM, HIGH) sorting approaches by (density, avg_wait_s, queue_m) to identify the primary bottleneck direction."),
        ("3) Agent 3 — Signal Optimization Agent (agent-3): ", "Heuristic multi-factor scorer computing normalized approach urgency and paired corridor splits (north_south_green, east_west_green) within effective 15 ≤ green ≤ 65 s operational bounds."),
        ("4) Agent 4 — Supervisor Agent (agent-4): ", "Governance policy checker verifying 10 ≤ green ≤ 90 s authorization bounds and emergency-preemption status before setting executed_on_hardware (APPROVED vs. REJECTED_OUT_OF_BOUNDS). While Supervisor allows [10, 90] s at the policy layer, the runtime signal orchestrator strictly clamps instantiated corridor greens to [15, 65] s to enforce GLIDE minimum/maximum green limits."),
    ]:
        add_body(doc, [(prefix, {"size": 9.0, "italic": True}), (rest, {"size": 9.0})], first_line_indent=0.08, space_after=2.0)

    add_subsection_heading(doc, "C. Closed-Loop Data Flow and Safety Constraints")
    add_body(doc, ["At every 1.0 s TraCI step, subscriptions extract kinematics on N_in, S_in, E_in, and W_in. Every third step (step_id mod 3 = 1), a TrafficState snapshot traverses Agents 1–4; approved durations update pending_ns_green and pending_ew_green without truncating active yellow or all-red intervals, taking effect upon entering NS_GREEN or EW_GREEN. All three controllers execute the exact six-phase sequence (sem5_eval_6phase) with 3.0 s yellow and 2.0 s all-red clearances. Stepwise link checks (NS_LINK_INDICES, EW_LINK_INDICES) confirm conflict_green_steps = 0. No Agent 5 collision-prediction module or live weather sensor feed exists in Semester 5."], first_line_indent=0.14)

    # Section IV
    add_section_heading(doc, "IV. METHODOLOGY AND ALGORITHMS")
    add_body(doc, ["All Semester 5 decisions are computed analytically via explicit equations and heuristic rules; no learned weights, neural inference, RL training, or LLM prompts are involved."], first_line_indent=0.14)

    add_subsection_heading(doc, "A. Heuristic Congestion Scoring and Corridor Split")
    add_body(doc, ["For approach a ∈ {N, S, E, W}, Agent 3 normalizes edge density D_a (veh/km), stage-2 approach halting proxy Q_a = 5.0·H_a (m), mean vehicle waiting time W_a (s), and active count N_a in (1):"], first_line_indent=0.14)
    add_equation(doc, "Dₐ* = min(1, Dₐ/60), Qₐ* = min(1, Qₐ/50), Wₐ* = min(1, Wₐ/60), Nₐ* = min(1, Nₐ/40)", 1)
    add_body(doc, ["Base urgency score S_a combines these four factors in (2), followed by a deterministic +0.25 congested-lane priority boost clamped to [0, 1] in (3):"], first_line_indent=0.14)
    add_equation(doc, "Sₐ = 0.35·Dₐ* + 0.30·Qₐ* + 0.20·Wₐ* + 0.15·Nₐ*", 2)
    add_equation(doc, "S'ₐ = round₂( min(1.0, Sₐ + 0.25 · I[Qₐ ≥ 25.0 ∨ Dₐ ≥ 35.0]) )", 3)
    add_body(doc, ["Effective approach and paired corridor green allocations (15 ≤ green ≤ 65 s) are computed in (4):"], first_line_indent=0.14)
    add_equation(doc, "gₐ = max(15, min(65, int(15 + 50·S'ₐ))),  g_NS = max(g_N, g_S),  g_EW = max(g_E, g_W)", 4)
    add_body(doc, [("(Implementation note: signal_optimization_agent.py contains a defensive protective guard of 75 s on calculated_green, which cannot be reached because S'_a ≤ 1.0 implies 15 + 50·S'_a ≤ 65, and experiment_runner.py explicitly clamps instantiated green phases to GLIDE_MIN_GREEN_S = 15 and GLIDE_MAX_GREEN_S = 65 after Supervisor [10, 90] s policy validation.)", {"size": 8.8, "italic": True})], first_line_indent=0.14)

    add_subsection_heading(doc, "B. GLIDE Dynamic Phase Rules and Queue Proxy Metric")
    add_body(doc, ["At each 1.0 s step during NS_GREEN or EW_GREEN, active vehicles V_act, active halted vehicles H_act, approaching vehicles A_act = max(0, V_act - H_act), opposing vehicles V_opp, and opposing halted vehicles H_opp determine required remaining green r_need in (5):"], first_line_indent=0.14)
    add_equation(doc, "r_need = clip( round(2.0·H_act + 1.5·A_act + 4), max(0, 15 - t_el), max(0, 65 - t_el) )", 5)
    add_body(doc, ["At most once per green phase when remaining time t_rem ≤ 8 s, a 4 s platoon extension fires under (6):"], first_line_indent=0.14)
    add_equation(doc, "(A_act ≥ 2 ∨ V_act ≥ 3) ∧ (t_el + 4 ≤ 65) ∧ (H_opp < 8)  ⇒  t_rem ← t_rem + 4", 6)
    add_body(doc, ["Once t_el ≥ 15 s, early gap-out (t_rem ← 2 s when V_act = 0 and opposing demand exists), opposing-queue truncation (when H_opp ≥ 5 and t_rem > 6 s), or smooth demand reduction (when r_need < t_rem - 2) may trigger. Step evaluation logs aggregate queue proxy Q_agg(t) in (7) as the sum of vehicle length plus minimum gap across halted incoming vehicles (speed < 0.1 m/s):"], first_line_indent=0.14)
    add_equation(doc, "Q_agg(t) = Σ_{v ∈ V_in(t), v_spd < 0.1} (L_v + g_min,v)", 7)
    add_body(doc, ["With SUMO defaults L_v = 5.0 m and g_min,v = 2.5 m, Q_agg(t) equals 7.5 m per stopped car. This metric is a spatial spacing estimate over halted vehicles rather than a physical loop-detector reading."], first_line_indent=0.14)

    add_subsection_heading(doc, "C. Webster-Based Constrained Static Baseline Methodology")
    add_body(doc, ["Rather than comparing adaptive timing only against an uncalibrated 35 s/35 s timer, we also calibrated a Webster-based constrained static baseline (webster_fixed) offline using calibrate_webster.py and solve_webster_constrained.py. Equation (8) gives Webster's classical optimal cycle C₀ and critical flow ratio sum Y [2]:"], first_line_indent=0.14)
    add_equation(doc, "C₀ = (1.5·L + 5) / (1 - Y),     Y = Σ_{i ∈ {NS, EW}} y_i = Σ_{i ∈ {NS, EW}} (q_crit,i / S_eff)", 8)
    add_body(doc, ["In calibrate_webster.py, unopposed two-lane SUMO saturation flow was measured on junction_4way_sem5.net.xml (N_in continuous discharge across steps 21–80 under 1/3 left, 1/3 straight, 1/3 right turning proportions), yielding 49 veh/60 s = 2,940 veh/h (1,470 veh/h/lane). Applying an assumed permissive shared-lane left-turn impedance factor f_LT = 0.85 gives effective saturation flow S_eff = 2,940 × 0.85 ≈ 2,500 veh/h. Using two phases with 3 s yellow + 2 s all-red clearance per phase gives total lost time L = 10 s. Operational signal constraints match the adaptive controller (g_min = 15 s, g_max = 65 s, minimum feasible cycle C_min = 2·g_min + L = 40 s)."], first_line_indent=0.14)
    add_body(doc, ["Why final splits differ from unconstrained Webster (8): evaluating critical 3600 s hourly demands q_crit = (max(q_N, q_S), max(q_E, q_W)) yields unconstrained C₀ = 38.46 s (Y = 0.480, raw greens 14.23 s/14.23 s) for balanced (600/600 veh/h), C₀ = 38.46 s (Y = 0.480, raw 21.35 s/7.12 s) for unequal (900/300 veh/h), and C₀ = 44.44 s (Y = 0.550, raw 20.04 s/14.40 s) for peak_surge (800/575 veh/h 1 h average). In every scenario, at least one unconstrained green falls below g_min = 15 s (14.23 s, 7.12 s, and 14.40 s). Therefore, solve_webster_constrained.py performs an exhaustive constrained integer grid search over (g_NS, g_EW) ∈ [15, 65]² subject to X_i = y_i·C/g_i < 0.99, minimizing demand-weighted two-term Webster delay (q_NS·D_NS + q_EW·D_EW)/(q_NS + q_EW) where D_i = 0.9·[C(1 - λ_i)²/(2(1 - λ_i·X_i)) + X_i²/(2·q_i·(1 - X_i))] and λ_i = g_i/C. This exact constrained optimization produces: balanced → 15 s / 15 s (C = 40 s, D = 12.32 s, X = 0.640/0.640); unequal → 35 s / 15 s (C = 60 s, D = 11.75 s, X = 0.617/0.480, outperforming proportional 45 s/15 s at C = 70 s, D = 12.16 s); and peak_surge → 20 s / 15 s (C = 45 s, D = 14.23 s, X = 0.720/0.690)."], first_line_indent=0.14)
    add_body(doc, [("Webster Calibration Methodological Limitations: ", {"size": 8.9, "italic": True}), ("(1) f_LT = 0.85 is an engineering modeling assumption rather than an empirically measured permissive opposing-conflict reduction; (2) peak_surge calibration optimizes over the full 3600 s average critical flows (800/575 veh/h) rather than the transient 900–2100 s surge intensity (1,575/900 veh/h); and (3) calibration was executed in a standalone script whose resulting WEBSTER_FIXED_SPLITS tuple table is embedded in experiment_runner.py.", {"size": 8.9})], first_line_indent=0.14)

    add_subsection_heading(doc, "D. Control Algorithms")
    add_body(doc, ["Algorithms 1 and 2 define the 3-step heuristic pipeline cadence and 1 Hz GLIDE refinement loop."], first_line_indent=0.14)

    add_algorithm_box(
        doc,
        "Algorithm 1: Four-Agent Rule Pipeline & Phase Staging",
        [("Input:", "TraCI step telemetry; active phase p; step index k"), ("Output:", "Updated pending corridor greens (g_NS*, g_EW*), dispatch status")],
        [
            ["1. ", ("if", {"size": 7.8, "bold": True}), " k mod 3 == 1 ", ("then", {"size": 7.8, "bold": True})],
            ["2.   Build TrafficState snapshot with unique decision_id"],
            ["3.   mon_res ← Agent 1 (process_state) across N, S, E, W"],
            ["4.   ana_res ← Agent 2 (analyze_patterns) severity & ranking"],
            ["5.   opt_res ← Agent 3 (compute_timing_plan) via Eqs. (1)–(4), [15, 65] s"],
            ["6.   sup_res ← Agent 4 (evaluate_and_dispatch) bounds [10, 90] s"],
            ["7.   ", ("if", {"size": 7.8, "bold": True}), " sup_res.executed_on_hardware == True ", ("then", {"size": 7.8, "bold": True})],
            ["8.     pending_ns_green ← sup_res.approved_green_ns"],
            ["9.     pending_ew_green ← sup_res.approved_green_ew"],
            ["10. ", ("upon", {"size": 7.8, "bold": True}), " entry to NS_GREEN (or EW_GREEN) ", ("do", {"size": 7.8, "bold": True})],
            ["11.   Clamp pending_green to [15, 65] s; call setPhaseDuration"],
        ],
    )
    add_algorithm_box(
        doc,
        "Algorithm 2: GLIDE-Inspired Dynamic Phase Control Loop",
        [("Input:", "Active green phase, t_el, t_rem, glide_ext_applied"), ("Output:", "Adjusted remaining green t'_rem (15 ≤ t_el + t'_rem ≤ 65 s)")],
        [
            ["1. Compute V_act, H_act, A_act, V_opp, H_opp from TraCI step"],
            ["2. Compute bounded demand r_need via Eq. (5)"],
            ["3. ", ("if", {"size": 7.8, "bold": True}), " (A_act ≥ 2 ∨ V_act ≥ 3) ∧ t_rem ≤ 8 ∧ ¬glide_ext_applied ", ("then", {"size": 7.8, "bold": True})],
            ["4.   ", ("if", {"size": 7.8, "bold": True}), " t_el + 4 ≤ 65 ∧ H_opp < 8 ", ("then", {"size": 7.8, "bold": True}), " t'_rem ← t_rem + 4; flag ← True"],
            ["5. ", ("else if", {"size": 7.8, "bold": True}), " V_act == 0 ∧ t_el ≥ 15 ∧ (V_opp > 0 ∨ H_opp > 0) ∧ t_rem > 2 ", ("then", {"size": 7.8, "bold": True})],
            ["6.   Set t'_rem ← 2 (gap-out termination)"],
            ["7. ", ("else if", {"size": 7.8, "bold": True}), " H_opp ≥ 5 ∧ t_el ≥ 15 ∧ t_rem > 6 ", ("then", {"size": 7.8, "bold": True})],
            ["8.   Set t'_rem ← max(3, min(t_rem - 4, max(4, 16 - 2·H_opp)))"],
            ["9. ", ("else if", {"size": 7.8, "bold": True}), " r_need < t_rem - 2 ∧ t_el ≥ 15 ", ("then", {"size": 7.8, "bold": True})],
            ["10.  Set t'_rem ← min(t_rem - 1, max(r_need, t_rem - 5))"],
            ["11. ", ("if", {"size": 7.8, "bold": True}), " t'_rem updated ", ("then", {"size": 7.8, "bold": True}), " call traci.trafficlight.setPhaseDuration"],
        ],
    )

    # Section V
    add_section_heading(doc, "V. IMPLEMENTATION AND HARDWARE INTEGRATION")
    add_body(doc, ['The software implementation pairs a Python 3 / FastAPI backend (main.py) streaming 1 Hz telemetry (/ws/signals) with a React 18 / Tailwind CSS / Recharts / React-Three-Fiber operator dashboard ("Cyber-Command 2.0"). Stage 3 synchronized MQTT topics between HardwareMQTTClient (mqtt_client.py) and ESP32 Dev Module firmware (esp32_traffic_controller.ino) via Mosquitto (:1883), as depicted in Fig. 3.'], first_line_indent=0.14)
    add_figure(doc, "fig3_mqtt_esp32_bridge.png", "Fig. 3. Synchronized MQTT messaging and ESP32 failsafe target architecture across Mosquitto (:1883) showing software RTT computation logic and unverified physical hardware boundary.", width_in=3.34)
    add_body(doc, ["Key protocol behavior and hardware verification status:"], first_line_indent=0.14)
    for b_lbl, b_txt in [
        ("• Single Authoritative Topic & Deduplication: ", "Phase changes and 4.0 s keepalives publish at QoS 1 on traffic/signals/control (normalizing WE_GREEN to EW_GREEN) with a sequential command_id (CMD-YYYYMMDD-HHMMSS-NNNNN). The ESP32 sketch ignores duplicate executions of the same command_id while still replying with an acknowledgement."),
        ("• Command Correlation & Software RTT Computation Logic: ", "HardwareMQTTClient stores dispatch timestamps via time.perf_counter() in a thread-safe pending dictionary keyed by command_id. When a matching reply arrives on traffic/esp32/ack, the backend computes RTT = (t_ack - t_tx) × 1000 ms (replacing earlier hardcoded latency values), while unacknowledged messages time out cleanly via ack_timeout_count instead of faking replies."),
        ("• Firmware GPIO Target & 15 s Watchdog Implementation: ", "esp32_traffic_controller.ino maps 12 pins—North (25, 26, 27), South (32, 33, 14), East (13, 23, 22), West (21, 19, 18) for R/Y/G—and checks digitalRead() interlocks (g + y + r = 1 per arm; ¬(NS_G ∧ EW_G)). Heartbeats every 2.0 s and an LWT OFFLINE status use traffic/system/heartbeat. After 15000 ms without a command, a non-blocking watchdog clears any active green through a 3000 ms yellow phase before holding ALL_RED."),
    ]:
        add_body(doc, [(b_lbl, {"size": 9.0, "italic": True}), (b_txt, {"size": 9.0})], first_line_indent=0.08, space_after=2.0)

    add_body(
        doc,
        [
            ("Hardware Validation Scope: ", {"size": 9.0, "italic": True}),
            ("Unit tests (backend/app/tests/, 13 modules) and live Mosquitto broker checks (verify_stage3_mosquitto.py) verified single-topic deduplication, unique command_id sequencing across six phases, clean timeout tracking (ack_timeouts ≥ 6 with acks_received = 0 and latest_rtt_ms = None), and the removal of mock Wi-Fi RSSI fields. ", {"size": 9.0}),
            ("Physical ESP32 actuation, live acknowledgement reception from wired microcontroller hardware, bench watchdog switching, and empirical physical hardware RTT measurements remain NOT VERIFIED until physical bench testing is carried out.", {"size": 9.0, "bold": True}),
        ],
        first_line_indent=0.14,
    )

    # Section VI
    add_section_heading(doc, "VI. RESULT AND EVALUATION")
    add_subsection_heading(doc, "A. Experimental Setup and Integrity Audit")
    add_body(doc, ["All simulations ran deterministically in Eclipse SUMO 1.27.1 on junction_4way_sem5.net.xml (two 189.60 m lanes per approach, 13.89 m/s speed limit, 1.0 s steps) using three passenger-car demand profiles (scenario_generator.py): balanced (2,400 trips, 0–3600 s, uniform 25%), unequal (2,400 trips, 75% NS arterial [37.5% N / 37.5% S] and 25% EW cross street [12.5% E / 12.5% W]), and peak_surge (2,600 trips: 0–900 s warm-up at 0.5 veh/s uniform; 900–2100 s surge at 1.25 veh/s weighted 35% N, 30% S, 20% E, 15% W; 2100–3600 s recovery at ~0.433 veh/s uniform)."], first_line_indent=0.14)
    add_body(doc, ["Pilot seeds [42, 43] were kept outside the evaluation dataset. Ten new paired seeds (101, 202, 303, 404, 505, 606, 707, 808, 909, 1010) were run across all three controllers (fixed_time 35 s/35 s, the Webster-based constrained static baseline webster_fixed, and adaptive_4agent), totaling 90 runs (540 output files; 2,684.6 s runtime). Each of the 30 (scenario, seed) triplets shared identical network and route SHA-256 hashes and finished with 100% completed trips (final_running = 0), conflict_green_steps = 0, exact 3.0 s yellow and 2.0 s all-red transitions, zero teleports, and zero SUMO summary.xml collisions."], first_line_indent=0.14)
    add_body(
        doc,
        [
            ("Collision-Check Scope: ", {"size": 9.0, "italic": True}),
            ("Saved <sumoConfiguration> logs from all 90 runs show SUMO used collision.action = \"teleport\", ignore-accidents = false, collision.mingap-factor = -1, and ", {"size": 9.0}),
            ("collision.check-junctions = false", {"size": 9.0, "bold": True}),
            (". As a result, edge/lane longitudinal collisions were checked and measured at zero, whereas ", {"size": 9.0}),
            ("internal intersection-box collisions remain NOT VERIFIED", {"size": 9.0, "bold": True}),
            (".", {"size": 9.0}),
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "B. Complete-Trip Performance and Statistical Audit")
    add_body(doc, ["Figure 4 and Table I report the 18 primary complete-trip (tripinfo.xml) paired comparisons across 10 seeds (df = 9), listing mean differences, 95% confidence intervals, t-statistics, Cohen's d_z, raw two-sided t-test p-values, Holm-18 adjusted p-values [13] copied directly from task3_full_60test_correction_verification.csv, and exact two-sided Wilcoxon signed-rank p-values [14] (2¹⁰ = 1024 permutations; floor p = 0.001953). Because final_eval_paired_statistics.csv stores unadjusted p-values only, both the 18-test primary tripinfo family (15/18 significant) and the full 60-test audit family (53/60 significant across trip, step, and approach metrics) were cross-checked in task3_full_60test_correction_verification.csv within 0.0005 rounding."], first_line_indent=0.14)
    add_figure(doc, "fig4_tripinfo_comparison.png", "Fig. 4. Complete-trip waiting time (left) and travel time (right) means ± 1 SD across scenarios and controllers (n = 10 paired seeds).", width_in=3.34)

    sec_t = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_t)
    set_section_columns(sec_t, num_cols=1)

    t1_headers = ["Scenario", "Baseline", "Metric", "Mean: B → Adapt", "Diff (% Chg)", "95% CI of Diff", "t (dz)", "Raw p", "Holm-18 p", "Wilcoxon p"]
    t1_rows = [
        ["balanced", "fixed_time", "Wait (s)", "15.186 → 12.231", "-2.955 (-19.46%)", "[-3.230, -2.680]", "-24.31 (-7.69)", "<1e-6", "<1e-6", "0.00195"],
        ["balanced", "fixed_time", "Loss (s)", "25.149 → 21.972", "-3.177 (-12.63%)", "[-3.587, -2.767]", "-17.53 (-5.54)", "<1e-6", "<1e-6", "0.00195"],
        ["balanced", "fixed_time", "Travel (s)", "54.476 → 51.300", "-3.176 (-5.83%)", "[-3.584, -2.768]", "-17.62 (-5.57)", "<1e-6", "<1e-6", "0.00195"],
        ["balanced", "webster", "Wait (s)", "12.719 → 12.231", "-0.489 (-3.84%)", "[-1.041, +0.063]", "-2.00 (-0.63)", "0.0762 NS", "0.2287 NS", "0.1309 NS"],
        ["balanced", "webster", "Loss (s)", "23.520 → 21.972", "-1.548 (-6.58%)", "[-2.460, -0.635]", "-3.84 (-1.21)", "0.00398", "0.01992", "0.00195"],
        ["balanced", "webster", "Travel (s)", "52.846 → 51.300", "-1.546 (-2.93%)", "[-2.458, -0.633]", "-3.83 (-1.21)", "0.00401", "0.01992", "0.00195"],
        ["unequal", "fixed_time", "Wait (s)", "59.333 → 17.070", "-42.263 (-71.23%)", "[-44.271, -40.255]", "-47.61 (-15.06)", "<1e-6", "<1e-6", "0.00195"],
        ["unequal", "fixed_time", "Loss (s)", "91.162 → 30.833", "-60.329 (-66.18%)", "[-63.699, -56.958]", "-40.49 (-12.80)", "<1e-6", "<1e-6", "0.00195"],
        ["unequal", "fixed_time", "Travel (s)", "120.497 → 60.169", "-60.328 (-50.07%)", "[-63.703, -56.953]", "-40.43 (-12.79)", "<1e-6", "<1e-6", "0.00195"],
        ["unequal", "webster", "Wait (s)", "11.741 → 17.070", "+5.329 (+45.39%)", "[+4.320, +6.338]", "+11.95 (+3.78)", "1.0e-6", "9.0e-6", "0.00195"],
        ["unequal", "webster", "Loss (s)", "21.702 → 30.833", "+9.131 (+42.08%)", "[+7.240, +11.023]", "+10.92 (+3.45)", "2.0e-6", "1.7e-5", "0.00195"],
        ["unequal", "webster", "Travel (s)", "51.035 → 60.169", "+9.133 (+17.90%)", "[+7.240, +11.027]", "+10.91 (+3.45)", "2.0e-6", "1.7e-5", "0.00195"],
        ["peak_surge", "fixed_time", "Wait (s)", "60.737 → 52.654", "-8.083 (-13.31%)", "[-9.522, -6.644]", "-12.71 (-4.02)", "<1e-6", "6.0e-6", "0.00195"],
        ["peak_surge", "fixed_time", "Loss (s)", "92.629 → 91.048", "-1.581 (-1.71%)", "[-3.703, +0.541]", "-1.69 (-0.53)", "0.1263 NS", "0.2512 NS", "0.1055 NS"],
        ["peak_surge", "fixed_time", "Travel (s)", "121.957 → 120.372", "-1.584 (-1.30%)", "[-3.707, +0.538]", "-1.69 (-0.53)", "0.1256 NS", "0.2512 NS", "0.1055 NS"],
        ["peak_surge", "webster", "Wait (s)", "56.426 → 52.654", "-3.772 (-6.68%)", "[-5.738, -1.805]", "-4.34 (-1.37)", "0.00188", "0.01130", "0.00195"],
        ["peak_surge", "webster", "Loss (s)", "102.077 → 91.048", "-11.029 (-10.80%)", "[-14.120, -7.938]", "-8.07 (-2.55)", "2.1e-5", "0.00017", "0.00195"],
        ["peak_surge", "webster", "Travel (s)", "131.401 → 120.372", "-11.029 (-8.39%)", "[-14.119, -7.939]", "-8.07 (-2.55)", "2.1e-5", "0.00017", "0.00195"],
    ]
    add_ieee_table(
        doc,
        "TABLE I",
        "Paired Statistical Comparison of adaptive_4agent vs. Static Baselines (n = 10, df = 9; Holm-18 from Supplementary Audit Record)",
        t1_headers,
        t1_rows,
        [0.62, 0.64, 0.56, 1.04, 0.98, 1.02, 0.78, 0.58, 0.60, 0.56],
        bold_cells={(3, 7), (3, 8), (3, 9), (13, 7), (13, 8), (13, 9), (14, 7), (14, 8), (14, 9)},
        left_cols=3,
    )

    t2_headers = ["Scenario", "Controller", "Queue Proxy (m)", "Speed (km/h)", "N / S Wait (s)", "E / W Wait (s)", "Adapt vs fixed_time Q", "Adapt vs webster Q"]
    t2_rows = [
        ["balanced", "fixed_time", "72.816 ± 1.990", "25.965 ± 0.264", "4.11 / 4.03", "4.15 / 4.03", "—", "—"],
        ["balanced", "webster", "60.764 ± 4.590", "26.969 ± 0.679", "2.34 / 2.31", "2.30 / 2.34", "—", "—"],
        ["balanced", "adaptive", "58.300 ± 2.772", "27.640 ± 0.463", "2.84 / 2.73", "2.83 / 2.76", "-19.94% (Holm-36 <1e-6)", "-4.06% (0.0721 NS)"],
        ["unequal", "fixed_time", "265.478 ± 11.718", "12.654 ± 0.472", "8.56 / 8.68", "3.32 / 3.47", "—", "—"],
        ["unequal", "webster", "55.002 ± 3.911", "28.299 ± 0.752", "1.77 / 1.78", "5.01 / 4.82", "—", "—"],
        ["unequal", "adaptive", "80.867 ± 9.540", "24.417 ± 1.322", "3.09 / 2.99", "3.81 / 4.00", "-69.54% (Holm-36 <1e-6)", "+47.03% (Holm-36 1.4e-5)"],
        ["peak_surge", "fixed_time", "310.902 ± 6.839", "15.393 ± 0.158", "7.99 / 8.12", "4.74 / 4.62", "—", "—"],
        ["peak_surge", "webster", "296.897 ± 14.625", "15.872 ± 0.295", "3.21 / 3.24", "4.15 / 3.82", "—", "—"],
        ["peak_surge", "adaptive", "278.210 ± 10.693", "16.243 ± 0.170", "4.48 / 4.59", "3.60 / 3.46", "-10.52% (Holm-36 3.2e-5)", "-6.29% (Holm-36 0.0185)"],
    ]
    add_ieee_table(
        doc,
        "TABLE II",
        "Supplementary Common-Window [0, 3600) s Summary & Paired Queue Comparisons (n = 10 Seeds)",
        t2_headers,
        t2_rows,
        [0.64, 0.68, 1.00, 0.94, 0.80, 0.80, 1.24, 1.28],
        bold_cells={(2, 2), (2, 3), (4, 2), (4, 3), (8, 2), (8, 3), (8, 7)},
        left_cols=2,
    )

    sec_b2 = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_b2)
    set_section_columns(sec_b2, num_cols=2, space_inches=0.22)

    add_body(doc, ["Compared with the uncalibrated 35 s/35 s timer (fixed_time), adaptive_4agent cuts trip wait sharply (-19.46%, -71.23%, and -13.31%, winning 10/10 seeds) as well as full-run queue proxy (-19.83%, -67.17%, and -8.12%); only peak_surge time loss (-1.71%, Holm-18 p = 0.2512) and travel time (-1.30%, Holm-18 p = 0.2512) miss significance (8/10 seeds). Against the Webster-based constrained static baseline, adaptive_4agent wins on every primary metric during non-stationary peak_surge flow (10/10 seeds, Holm-18 p ≤ 0.01130), trims balanced time loss (-6.58%) and travel time (-2.93%, Holm-18 p = 0.01992) with nearly flat wait (-3.84%, Holm-18 p = 0.2287), and falls behind across all 10 seeds under stationary unequal traffic (+45.39% wait, Holm-18 p = 0.000009)."], first_line_indent=0.14)

    add_subsection_heading(doc, "C. Supplementary Common-Window [0, 3600) s Robustness Analysis")
    add_body(doc, ["Restricting traffic_eval_step.csv to the shared active-demand window 0 ≤ sim_time_s < 3600 (3,599 steps per run) avoids tail-drainage bias (3,650–4,447 s) and confirms the same ranking across 36 supplementary tests (34/36 significant under Holm-36; 35/36 under exact Wilcoxon p < 0.05; Table II and Fig. 5). In peak_surge, adaptive_4agent lowers the [0, 3600) s queue proxy below webster_fixed by -6.29% (-18.687 m, 10/10 seeds, Holm-36 p = 0.018508, Wilcoxon p = 0.001953). Under unequal flow, Fig. 5 (right) shows adaptive control trims minor E/W waiting (-24.00% / -16.97%, Holm-36 p ≤ 0.000952) at the cost of higher N/S arterial wait (+74.48% / +68.01%, Holm-36 p < 10⁻⁶)."], first_line_indent=0.14)
    add_figure(doc, "fig5_common_window_metrics.png", "Fig. 5. Supplementary common-window [0, 3600) s halted-vehicle queue proxy (left) and unequal per-approach active waiting times (right).", width_in=3.34)

    add_subsection_heading(doc, "D. Phase Allocation Dynamics and Time-Series Behavior")
    add_body(doc, ["Fig. 6 traces both behaviors through realized green durations (top) and the peak_surge seed-101 rolling queue curve (bottom). Under balanced traffic, adaptive_4agent averages 22.21 s NS and 21.97 s EW (404.0 phase switches per run), sparing drivers the extra stop-start lost time of the constrained Webster 40 s cycle (15 s / 15 s, 549.5 switches). Under unequal demand, however, side-street queues trigger adaptive EW extensions to 19.90 s (34.58 s / 19.90 s, 1.74:1) compared with the Webster-based constrained static split of 35.00 s / 15.00 s (2.33:1), holding back the 75% NS major flow. During the peak_surge rush wave (900–2100 s), adaptive control lengthens both greens dynamically (25.13 s / 21.08 s) and empties the 2,600-vehicle queue sooner (3,808.9 s mean clearance vs. 3,861.7 s for Webster and 4,041.9 s for fixed_time)."], first_line_indent=0.14)
    add_figure(doc, "fig6_phase_greens_and_timeseries.png", "Fig. 6. Realized adaptive green phase distributions (top) and 30 s rolling queue proxy trajectory for peak_surge seed 101 (bottom).", width_in=3.34)

    # Section VII
    add_section_heading(doc, "VII. CONCLUSION AND FUTURE WORKS")
    add_body(doc, ["We evaluated a deterministic, rule-based four-agent traffic signal controller built on SUMO 1.27.1 / TraCI, GLIDE dynamic phase timing (15 ≤ green ≤ 65 s), and a Mosquitto MQTT software bridge targeting ESP32 hardware. Across 90 paired runs with zero teleports and complete vehicle conservation, adaptive control lowered complete-trip waiting times by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak_surge) compared with an uncalibrated 35 s/35 s fixed-time plan (Holm-18 p ≤ 0.000006). Against the Webster-based constrained static baseline, adaptive timing yielded clear gains during non-stationary peak_surge demand (-6.68% wait, -10.80% time loss, -8.39% travel time across all 10 seeds) and cut balanced time loss (-6.58%). Under stationary unequal flow, however, the Webster-based constrained static baseline outperformed adaptive control across all 10 seeds (+45.39% adaptive wait) because reactive side-street green extensions pulled time away from the busy north–south arterial."], first_line_indent=0.14)
    add_body(doc, ["Several practical limitations remain open: (1) physical ESP32 output switching, live microcontroller ACKs, bench watchdog recovery, and empirical physical hardware RTT are NOT VERIFIED, as current tests covered only backend command_id tracking, software RTT computation logic, deduplication, and timeouts over Mosquitto; (2) internal intersection-box collisions are NOT VERIFIED because collision.check-junctions was false; (3) queue lengths reflect halted-car spatial spacing (7.5 m per halted vehicle) rather than inductive loop detectors; and (4) Webster calibration assumed f_LT = 0.85 and 1 h average peak_surge demand."], first_line_indent=0.14)
    add_body(doc, ["Next steps will focus on four upgrades: (1) wiring a physical ESP32 bench rig with 12 LEDs to measure actual Wi-Fi/MQTT RTT and watchdog transitions; (2) turning on --collision.check-junctions true alongside an Agent 5 safety check; (3) adding arterial-ratio memory inside Agent 3 so heavy main-road flows retain priority under steady imbalance; and (4) modeling mixed Indian vehicle classes and multi-junction coordination."], first_line_indent=0.14)

    add_section_heading(doc, "ACKNOWLEDGMENT")
    add_body(doc, ["The authors thank the Department of Computer Networking, PSG Polytechnic College, Coimbatore, for laboratory access, computing resources, and support during this diploma project."], first_line_indent=0.14)

    add_section_heading(doc, "REFERENCES")
    refs = [
        '[1] M. Papageorgiou, C. Diakaki, V. Dinopoulou, A. Kotsialos, and Y. Wang, "Review of road traffic control strategies," Proc. IEEE, vol. 91, no. 12, pp. 2043–2067, Dec. 2003, doi: 10.1109/JPROC.2003.819610.',
        '[2] F. V. Webster, "Traffic signal settings," Road Research Laboratory, London, U.K., Road Research Tech. Paper No. 39, 1958.',
        '[3] A. G. Sims and K. W. Dobinson, "The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits," IEEE Trans. Veh. Technol., vol. 29, no. 2, pp. 130–137, May 1980, doi: 10.1109/T-VT.1980.23833.',
        '[4] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, "SCOOT — a traffic responsive method of coordinating signals," Transport and Road Research Laboratory, Crowthorne, U.K., TRRL Lab. Report LR 1014, 1981.',
        '[5] C. K. Keong, "The GLIDE system — Singapore\'s urban traffic control system," Transport Reviews, vol. 13, no. 4, pp. 295–305, 1993, doi: 10.1080/01441649308716854.',
        '[6] A. L. C. Bazzan, "Opportunities for multiagent systems and multiagent reinforcement learning in traffic control," Autonomous Agents and Multi-Agent Systems, vol. 18, no. 3, pp. 342–375, 2009, doi: 10.1007/s10458-008-9062-9.',
        '[7] M. Wooldridge, An Introduction to MultiAgent Systems, 2nd ed. Chichester, U.K.: Wiley, 2009, ISBN: 978-0-470-51946-2.',
        '[8] P. Koonce, L. Rodegerdts, K. Lee, S. Quayle, S. Beaird, C. Braud, J. Bonneson, P. Tarnoff, and T. Urbanik, Traffic Signal Timing Manual, Federal Highway Administration, Washington, DC, Rep. FHWA-HOP-08-024, Jun. 2008.',
        '[9] R. Zitouni, J. Petit, A. Djoudi, and L. George, "IoT-based urban traffic-light control: Modelling, prototyping and evaluation of MQTT protocol," in Proc. Int. Conf. Internet of Things (iThings) and IEEE GreenCom/CPSCom/SmartData, pp. 182–189, 2019, doi: 10.1109/iThings/GreenCom/CPSCom/SmartData.2019.00051.',
        '[10] A. Banks and R. Gupta, Eds., MQTT Version 3.1.1, OASIS Standard, Oct. 2014.',
        '[11] P. A. López, M. Behrisch, L. Bieker-Walz, J. Erdmann, Y.-P. Flötteröd, R. Hilbrich, L. Lücken, J. Rummel, P. Wagner, and E. Wießner, "Microscopic traffic simulation using SUMO," in Proc. 21st IEEE Int. Conf. Intelligent Transportation Systems (ITSC), pp. 2575–2582, 2018, doi: 10.1109/ITSC.2018.8569938.',
        '[12] A. Wegener, M. Piórkowski, M. Raya, H. Hellbrück, S. Fischer, and J.-P. Hubaux, "TraCI: An interface for coupling road traffic and network simulators," in Proc. 11th Communications and Networking Simulation Symp. (CNS \'08), pp. 155–163, 2008, doi: 10.1145/1400713.1400740.',
        '[13] S. Holm, "A simple sequentially rejective multiple test procedure," Scandinavian Journal of Statistics, vol. 6, no. 2, pp. 65–70, 1979, doi: 10.2307/4615733.',
        '[14] F. Wilcoxon, "Individual comparisons by ranking methods," Biometrics Bulletin, vol. 1, no. 6, pp. 80–83, Dec. 1945, doi: 10.2307/3001968.',
        '[15] P. Varaiya, "Max pressure control of a network of signalized intersections," Transportation Research Part C: Emerging Technologies, vol. 36, pp. 177–195, Nov. 2013, doi: 10.1016/j.trc.2013.08.014.',
        '[16] K.-L. A. Yau, J. Qadir, H. L. Khoo, M. H. Ling, and P. Komisarczuk, "A survey on reinforcement learning models and algorithms for traffic signal control," ACM Computing Surveys, vol. 50, no. 3, art. 34, pp. 1–38, Jun. 2017, doi: 10.1145/3068287.',
        '[17] T. Chu, J. Wang, L. Codecà, and Z. Li, "Multi-agent deep reinforcement learning for large-scale traffic signal control," IEEE Trans. Intell. Transp. Syst., vol. 21, no. 3, pp. 1086–1095, Mar. 2020, doi: 10.1109/TITS.2019.2901791.',
        '[18] H. Wei, G. Zheng, V. Gayah, and Z. Li, "Recent advances in reinforcement learning for traffic signal control: A survey of models and evaluation," ACM SIGKDD Explorations Newsletter, vol. 22, no. 2, pp. 12–18, Dec. 2020, doi: 10.1145/3447556.3447565.',
        '[19] M. Noaeen, A. Naik, L. Goodman, J. Crebo, T. Abrar, Z. S. H. Abad, A. L. C. Bazzan, and B. Far, "Reinforcement learning in urban network traffic signal control: A systematic literature review," Expert Systems with Applications, vol. 199, art. 116830, Aug. 2022, doi: 10.1016/j.eswa.2022.116830.',
    ]
    for rtxt in refs:
        pr = doc.add_paragraph()
        pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = pr.paragraph_format
        pf.left_indent = Inches(0.24)
        pf.first_line_indent = Inches(-0.24)
        pf.space_before = Pt(0)
        pf.space_after = Pt(1.5)
        pf.line_spacing = 1.02
        add_run(pr, rtxt, size=7.8)

    try:
        doc.save(OUT_DOCX)
        print(f"Saved {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)")
    except PermissionError:
        alt_docx = V2_DIR / "journal_manuscript_v2_humanized.docx"
        doc.save(alt_docx)
        print(f"LOCKED_FALLBACK Saved {alt_docx} ({alt_docx.stat().st_size} bytes) because {OUT_DOCX} is open in another app")


if __name__ == "__main__":
    build_docx()
