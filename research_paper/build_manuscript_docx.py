"""Build IEEE two-column DOCX manuscript matching reference format (2025385132.pdf)."""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = Path(r"C:\Traffic Project\research_paper")
FIG_DIR = BASE_DIR / "figures"
OUT_DOCX = BASE_DIR / "journal_manuscript_draft.docx"


def set_cell_margins(cell, top=40, bottom=40, left=60, right=60):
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
    spec = {
        "top": top,
        "bottom": bottom,
        "left": left,
        "right": right,
        "insideH": insideH,
        "insideV": insideV,
    }
    for edge, cfg in spec.items():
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
    section.left_margin = Inches(0.58)
    section.right_margin = Inches(0.58)


def add_run(p, text, size=9.5, bold=False, italic=False, font="Times New Roman", color=None):
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    return r


def add_body(doc, runs_spec, space_after=3.5, space_before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line_indent=0.0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.04
    if first_line_indent:
        pf.first_line_indent = Inches(first_line_indent)
    for item in runs_spec:
        if isinstance(item, str):
            add_run(p, item, size=9.5)
        else:
            txt, kw = item
            add_run(p, txt, **kw)
    return p


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6.5)
    pf.space_after = Pt(2.5)
    pf.keep_with_next = True
    add_run(p, text, size=10.0, bold=False)
    return p


def add_subsection_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(4.5)
    pf.space_after = Pt(1.8)
    pf.keep_with_next = True
    add_run(p, text, size=9.5, italic=True, bold=False)
    return p


def add_equation(doc, eq_parts, eq_num):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    c_eq = tbl.cell(0, 0)
    c_num = tbl.cell(0, 1)
    c_eq.width = Inches(3.12)
    c_num.width = Inches(0.42)
    c_eq.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c_eq, top=25, bottom=25, left=10, right=10)
    set_cell_margins(c_num, top=25, bottom=25, left=10, right=0)

    pe = c_eq.paragraphs[0]
    pe.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pe.paragraph_format.space_before = Pt(1)
    pe.paragraph_format.space_after = Pt(1)
    for item in eq_parts:
        if isinstance(item, str):
            add_run(pe, item, size=9.0, italic=True)
        else:
            txt, kw = item
            add_run(pe, txt, **kw)

    pn = c_num.paragraphs[0]
    pn.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pn.paragraph_format.space_before = Pt(1)
    pn.paragraph_format.space_after = Pt(1)
    add_run(pn, f"({eq_num})", size=9.0)


def add_figure(doc, img_name, caption, width_in=3.42):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(1.5)
    p_img.paragraph_format.keep_with_next = True
    r_img = p_img.add_run()
    r_img.add_picture(str(FIG_DIR / img_name), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(4)
    add_run(p_cap, caption, size=8.0)


def add_algorithm_box(doc, title, io_lines, steps):
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    c_hdr = tbl.cell(0, 0)
    c_body = tbl.cell(1, 0)
    c_hdr.width = Inches(3.52)
    c_body.width = Inches(3.52)
    set_cell_borders(c_hdr, top={"sz": 10}, bottom={"sz": 5})
    set_cell_borders(c_body, top=None, bottom={"sz": 10})
    set_cell_margins(c_hdr, top=35, bottom=35, left=40, right=40)
    set_cell_margins(c_body, top=35, bottom=40, left=40, right=40)

    ph = c_hdr.paragraphs[0]
    ph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ph.paragraph_format.space_before = Pt(0)
    ph.paragraph_format.space_after = Pt(0)
    add_run(ph, title, size=8.5, bold=True)

    pb = c_body.paragraphs[0]
    pb.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pb.paragraph_format.space_before = Pt(0)
    pb.paragraph_format.space_after = Pt(1.5)
    pb.paragraph_format.line_spacing = 1.02
    for idx, (lbl, val) in enumerate(io_lines):
        if idx > 0:
            pb = c_body.add_paragraph()
            pb.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pb.paragraph_format.space_before = Pt(0)
            pb.paragraph_format.space_after = Pt(1.5)
            pb.paragraph_format.line_spacing = 1.02
        add_run(pb, lbl + " ", size=8.0, italic=True)
        add_run(pb, val, size=8.0)

    for st in steps:
        ps = c_body.add_paragraph()
        ps.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ps.paragraph_format.space_before = Pt(0)
        ps.paragraph_format.space_after = Pt(1.0)
        ps.paragraph_format.line_spacing = 1.02
        for item in st:
            if isinstance(item, str):
                add_run(ps, item, size=8.0)
            else:
                txt, kw = item
                add_run(ps, txt, **kw)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)


def add_ieee_table(doc, title_top, subtitle, headers, rows, col_widths, bold_cells=None):
    p_t1 = doc.add_paragraph()
    p_t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1.paragraph_format.space_before = Pt(4)
    p_t1.paragraph_format.space_after = Pt(0.5)
    p_t1.paragraph_format.keep_with_next = True
    add_run(p_t1, title_top, size=8.5, bold=False)

    p_t2 = doc.add_paragraph()
    p_t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t2.paragraph_format.space_before = Pt(0)
    p_t2.paragraph_format.space_after = Pt(2)
    p_t2.paragraph_format.keep_with_next = True
    add_run(p_t2, subtitle.upper(), size=8.0, bold=False)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, top={"sz": 10}, bottom={"sz": 10})

    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.width = Inches(col_widths[j])
        set_cell_margins(cell, top=30, bottom=30, left=35, right=35)
        set_cell_borders(cell, top={"sz": 10}, bottom={"sz": 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j < 3 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_run(p, htxt, size=7.3, bold=True)

    bold_cells = bold_cells or set()
    for i, row in enumerate(rows):
        is_last = (i == len(rows) - 1)
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.width = Inches(col_widths[j])
            set_cell_margins(cell, top=20, bottom=20, left=35, right=35)
            # Subtle divider between scenario blocks
            top_b = {"sz": 4, "color": "AAAAAA"} if (i > 0 and row[0] != rows[i - 1][0]) else None
            bot_b = {"sz": 10} if is_last else None
            set_cell_borders(cell, top=top_b, bottom=bot_b)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j < 3 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            add_run(p, val, size=7.2, bold=((i, j) in bold_cells))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)


def build_docx():
    doc = Document()

    # Configure base Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.5)

    sec0 = doc.sections[0]
    configure_margins(sec0)
    set_section_columns(sec0, num_cols=1)

    # Full-width centered title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(2)
    p_title.paragraph_format.space_after = Pt(7)
    p_title.paragraph_format.line_spacing = 1.08
    add_run(p_title, "Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management", size=20.0, bold=False)

    # Full-width author block (Row 1: 3 authors, Row 2: 2 centered authors)
    authors_row1 = ["Jeevaharan K", "Manikandan D", "Yogeshwaran P"]
    authors_row2 = ["Krishnaa Subramani", "Logan Jerry J"]

    t_auth1 = doc.add_table(rows=1, cols=3)
    t_auth1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_auth1)
    for idx, name in enumerate(authors_row1):
        c = t_auth1.cell(0, idx)
        c.width = Inches(2.40)
        set_cell_margins(c, top=15, bottom=30, left=20, right=20)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0.5)
        add_run(p, name, size=10.0, bold=True)
        for line, it, sz in [
            ("Department of Computer Networking", True, 8.8),
            ("PSG Polytechnic College", False, 8.8),
            ("Coimbatore, Tamil Nadu, India", False, 8.8),
            ("[Institutional Email – To Be Confirmed]", False, 8.2),
        ]:
            pl = c.add_paragraph()
            pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pl.paragraph_format.space_before = Pt(0)
            pl.paragraph_format.space_after = Pt(0.5)
            pl.paragraph_format.line_spacing = 1.02
            add_run(pl, line, size=sz, italic=it)

    t_auth2 = doc.add_table(rows=1, cols=2)
    t_auth2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_auth2)
    for idx, name in enumerate(authors_row2):
        c = t_auth2.cell(0, idx)
        c.width = Inches(2.60)
        set_cell_margins(c, top=15, bottom=40, left=20, right=20)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0.5)
        add_run(p, name, size=10.0, bold=True)
        for line, it, sz in [
            ("Department of Computer Networking", True, 8.8),
            ("PSG Polytechnic College", False, 8.8),
            ("Coimbatore, Tamil Nadu, India", False, 8.8),
            ("[Institutional Email – To Be Confirmed]", False, 8.2),
        ]:
            pl = c.add_paragraph()
            pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pl.paragraph_format.space_before = Pt(0)
            pl.paragraph_format.space_after = Pt(0.5)
            pl.paragraph_format.line_spacing = 1.02
            add_run(pl, line, size=sz, italic=it)

    # Transition to Two-Column IEEE Body
    sec_body = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_body)
    set_section_columns(sec_body, num_cols=2, space_inches=0.22)

    # Abstract
    add_body(
        doc,
        [
            ("Abstract—", {"size": 9.0, "bold": True, "italic": True}),
            (
                "Conventional fixed-time traffic signal controllers struggle with directional demand asymmetry and non-stationary peak surges, resulting in avoidable vehicular waiting times, fuel-wasting speed fluctuations, and intersection queue spillback. This study presents an end-to-end Agentic AI-driven four-agent traffic signal control architecture that couples microscopic traffic simulation (Eclipse SUMO 1.27.1 via TraCI) with a structured Monitoring–Analysis–Optimization–Supervisor decision pipeline, Green Link Determining (GLIDE)-inspired dynamic phase timing, and synchronized MQTT-based edge communication targeting ESP32 controllers. A unified six-phase signal sequence with deterministic 3 s yellow and 2 s all-red clearance intervals eliminates phase-skipping conflicts across simulation and control layers. In software-level MQTT and Mosquitto verification, command deduplication, unique command_id correlation, actual round-trip latency measurement, heartbeat tracking, and a 15 s communication-loss failsafe watchdog were implemented, while physical ESP32 hardware actuation and junction-internal collision checking (collision.check-junctions = false) remain unverified. Across 90 paired SUMO runs (3 scenarios × 3 controllers × 10 random seeds) with strict vehicle conservation and zero teleports, the four-agent adaptive controller reduced complete-trip waiting time by 19.46% (balanced), 71.23% (unequal), and 13.31% (peak surge) relative to an uncalibrated 35 s/35 s fixed-time baseline (p < 0.000001). Against a scenario-calibrated Webster fixed-time baseline, the adaptive controller significantly outperformed during non-stationary peak surges (-6.68% trip wait, p = 0.001883; -10.80% time loss, p = 0.000021), whereas calibrated Webster timing retained superiority under stationary unequal demand (+45.39% adaptive wait penalty, p = 0.000001).",
                {"size": 8.8, "bold": True},
            ),
        ],
        space_after=3.5,
    )

    add_body(
        doc,
        [
            ("Keywords—", {"size": 9.0, "bold": True, "italic": True}),
            (
                "Adaptive Traffic Signal Control, Multi-Agent Systems, SUMO, TraCI, GLIDE Timing, Webster's Method, MQTT Protocol, ESP32 Failsafe.",
                {"size": 8.8, "bold": True},
            ),
        ],
        space_after=5.0,
    )

    # Section I
    add_section_heading(doc, "I. INTRODUCTION")
    add_body(
        doc,
        [
            "Rapid urban motorization places severe strain on isolated signalized intersections, where static pre-timed phase schedules cannot accommodate shifting directional splits or sudden rush-hour demand waves [1]. Under conventional fixed-time operation, unused green intervals are wasted on empty approaches while opposing queues grow unchecked, inflating stopped delay, intersection time loss, and corridor emissions [1], [2]. Responsive signalization addresses these losses by adjusting green durations continuously to observed vehicle arrivals and queue accumulation [3]–[5]."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            "Deploying intelligent signal control reliably raises three engineering challenges beyond timing optimization itself. First, monolithic control scripts mix raw sensor polling, heuristic timing arithmetic, and phase-actuation logic, obscuring policy bounds and complicating safety verification [6], [7]. Second, research prototypes frequently compare adaptive algorithms only against uncalibrated fixed timers rather than mathematically tuned static splits such as Webster's minimum-delay formulation [2], [16], leaving unclear whether gains stem from dynamic responsiveness or merely correcting poor static cycle splits. Third, bridging software simulation to low-cost microcontroller hardware via Internet of Things (IoT) messaging requires strict state synchronization, command correlation, and failsafe recovery under broker or wireless disconnection [14], [15]."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            "To address these challenges, this paper designs, integrates, and rigorously evaluates an Agentic AI-driven multi-agent traffic signal control system implemented for a four-way signalized intersection. Using Eclipse SUMO 1.27.1 [9] and the Traffic Control Interface (TraCI) [8] as a deterministic closed-loop plant, four specialized software agents—Monitoring, Analysis, Optimization, and Supervisor—execute every three simulation steps to compute demand-weighted corridor splits bounded by explicit policy guardrails. Second-by-second green progression is refined through GLIDE-style [5] platoon extension, gap-out termination, and opposing-queue truncation across a uniform six-phase signal program (NS_GREEN → NS_YELLOW → ALL_RED → EW_GREEN → EW_YELLOW → ALL_RED). In parallel, an event-deduplicated Mosquitto MQTT bridge and a 12-GPIO ESP32 firmware target implement correlated round-trip latency tracking and communication-loss watchdog recovery."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            "Our key contributions are threefold: (1) a modular four-agent decision pipeline coupled with GLIDE dynamic phase actuation and a unified six-phase clearance sequence enforcing zero conflicting green states; (2) a synchronized backend-to-ESP32 MQTT communication contract featuring unique command_id correlation, genuine round-trip latency logging, heartbeat monitoring, and a 15 s watchdog transitioning safely to ALL_RED (software-side verified via Mosquitto; physical hardware pending); and (3) a paired 90-run SUMO experimental evaluation spanning balanced, stationary asymmetric, and non-stationary peak-surge demands across 10 independent seeds against both uncalibrated fixed-time and scenario-calibrated Webster baselines [2], validated under Holm-Bonferroni [18], exact Wilcoxon signed-rank [19], and [0, 3600) s common-window robustness checks."
        ],
        first_line_indent=0.14,
    )

    # Section II
    add_section_heading(doc, "II. RELATED WORKS")
    add_body(
        doc,
        [
            "Research relevant to deployable intelligent signal control spans classical traffic-responsive systems, distributed multi-agent architectures, and IoT hardware synchronization protocols."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "A. Classical and Adaptive Traffic Signal Control")
    add_body(
        doc,
        [
            "Foundational fixed-time signal design relies on Webster's delay-minimization model [2] and Highway Capacity / Signal Timing guidelines [16], which derive optimal cycle lengths and phase splits from stationary lane-group saturation flows and arrival ratios. While near-optimal under steady demands, fixed plans degrade rapidly when directional ratios shift [1]. Deployed adaptive systems overcome static limits through real-time detection: SCATS selects and adjusts splits across coordinated hierarchies using degree-of-saturation estimates [3]; SCOOT performs frequent incremental updates to splits, offsets, and cycle times from cyclic flow profiles [4]; and Singapore's GLIDE system adapts green intervals dynamically using loop occupancy, gap-out detection, and platoon extensions [5]. In analytical queue control, Varaiya's Max-Pressure policy [13] achieves throughput optimality in general networks using local queue-pressure differentials."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "B. Multi-Agent Systems in Traffic Management")
    add_body(
        doc,
        [
            "Viewing intersections and functional control stages as autonomous software agents enables separation of sensing, interpretation, decision, and constraint enforcement [6], [7]. Extensive surveys review reinforcement learning and multi-agent coordination for traffic signal control (MARL) [10]–[12], [17], where decentralized deep Q-networks and actor-critic agents learn timing policies directly in SUMO/TraCI environments [8], [9], [11]. However, systematic reviews note that learning-based controllers often suffer from non-stationarity, sparse safety guarantees, and inconsistent comparison against well-calibrated classical baselines [12], [17]."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "C. IoT Middleware and Hardware Synchronization")
    add_body(
        doc,
        [
            "Bridging supervisory traffic logic to roadside signal controllers requires lightweight, deterministic telemetry. MQTT [15] is widely adopted for urban IoT traffic prototypes due to low framing overhead, Quality of Service (QoS 1) delivery assurance, and Last Will and Testament (LWT) disconnect notification [14]. Zitouni et al. [14] modeled and evaluated MQTT-based urban traffic-light control, highlighting latency sensitivity and broker reliability as prerequisites for hardware-in-the-loop operation."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "D. Synthesis and Research Gap")
    add_body(
        doc,
        [
            "Although multi-agent SUMO controllers [11], [17] and MQTT signal prototypes [14] are well studied independently, student and prototype deployments frequently omit three methodological safeguards: (1) strict parity against scenario-calibrated Webster static splits [2] alongside naive fixed-time baselines, (2) paired multi-seed evaluation with family-wise error control [18] and common-window isolation against tail-drainage bias, and (3) explicit audit separation between verified software protocol behavior and unverified physical hardware or internal-junction collision checks. This study closes those gaps transparently."
        ],
        first_line_indent=0.14,
    )

    # Section III
    add_section_heading(doc, "III. SYSTEM ARCHITECTURE")
    add_subsection_heading(doc, "A. Overview")
    add_body(
        doc,
        [
            "The proposed platform organizes traffic sensing, multi-agent reasoning, and signal actuation into a three-layer architecture, illustrated in Fig. 1. Layer 1 runs the microscopic SUMO 1.27.1 simulation and exposes second-by-second vehicle telemetry via TraCI subscriptions. Layer 2 executes the four-agent pipeline (Monitoring → Analysis → Optimization → Supervisor) paired with second-level GLIDE phase refinement. Layer 3 enforces the synchronized six-phase signal program in SUMO while publishing deduplicated JSON commands across a Mosquitto MQTT broker (:1883) to an ESP32 edge controller target and a FastAPI/React Cyber-Command operator dashboard."
        ],
        first_line_indent=0.14,
    )

    add_figure(
        doc,
        "fig1_system_architecture.png",
        "Fig. 1. Three-layer system architecture integrating SUMO/TraCI simulation, the four-agent adaptive pipeline with GLIDE timing, and the MQTT/ESP32 control layer.",
        width_in=3.36,
    )

    add_subsection_heading(doc, "B. Multi-Agent Pipeline Components")
    add_body(
        doc,
        [
            "Fig. 2 details the four sequential software agents and their binding to the six-phase signal state machine:"
        ],
        first_line_indent=0.14,
    )

    add_figure(
        doc,
        "fig2_four_agent_pipeline.png",
        "Fig. 2. Four-agent sequential decision pipeline coupled to the synchronized six-phase signal sequence.",
        width_in=3.36,
    )

    for prefix, rest in [
        ("1) Agent 1 — Traffic Monitoring Agent (agent-1): ", "Ingests raw TrafficState snapshots at each evaluation step and aggregates per-approach (North, South, East, West) vehicle counts, halting counts (speed < 0.1 m/s), spatial queue proxies, average speeds, measured vehicle waiting times, and edge densities (veh/km)."),
        ("2) Agent 2 — Traffic Analysis Agent (agent-2): ", "Assigns approach congestion severity (LOW, MEDIUM, HIGH), ranks all four arms by (density, avg_wait_s, queue_m), identifies the primary bottleneck direction, and emits structured reasoning summaries."),
        ("3) Agent 3 — Signal Optimization Agent (agent-3): ", "Evaluates a normalized four-factor congestion score per approach using genuine SUMO waiting times and computes corridor green allocations (north_south_green, east_west_green) with congested-lane priority boosting."),
        ("4) Agent 4 — Supervisor Agent (agent-4): ", "Validates proposed durations against explicit policy bounds (10 s ≤ green ≤ 90 s), checks emergency-preemption flags (none injected in Stage 4 passenger-car runs), and emits an authorization verdict (APPROVED or REJECTED_OUT_OF_BOUNDS) with executed_on_hardware gating before updating pending cycle targets."),
    ]:
        add_body(doc, [(prefix, {"size": 9.3, "italic": True}), (rest, {"size": 9.3})], first_line_indent=0.10, space_after=2.5)

    add_subsection_heading(doc, "C. Closed-Loop Data Flow")
    add_body(
        doc,
        [
            "Every 1.0 s simulation step, TraCI vehicle and edge subscriptions gather kinematic telemetry across incoming edges (N_in, S_in, E_in, W_in). At every third simulation step (step_id mod 3 = 1), a TrafficState snapshot with unique decision_id traverses Agents 1–4. Approved corridor durations update pending_ns_green and pending_ew_green without abruptly aborting active yellow or all-red intervals; they take effect at the next NS_GREEN or EW_GREEN entry and are continuously refined at 1 Hz by GLIDE rules via traci.trafficlight.setPhaseDuration."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "D. Safety and Scope Constraints")
    add_body(
        doc,
        [
            "To guarantee operational fairness and transparent safety reporting across all controllers, both baselines and the adaptive controller share an identical six-phase Traffic Light System (TLS) state machine incorporating deterministic 3.0 s yellow (NS_YELLOW, EW_YELLOW) and 2.0 s all-red (ALL_RED) clearance phases (sem5_eval_6phase). Mutual exclusion is checked on every step via NS_LINK_INDICES ({0..3, 8..11}) and EW_LINK_INDICES ({4..7, 12..15}), verifying conflict_green_steps = 0. Crucially, in the audited Semester 5 system, no separate Agent 5 physical collision-prediction layer or live weather sensor feed is active; adaptive yellow extension based on live weather inputs is explicitly excluded from claims."
        ],
        first_line_indent=0.14,
    )

    # Section IV
    add_section_heading(doc, "IV. METHODOLOGY AND ALGORITHMS")
    add_body(
        doc,
        [
            "The control methodology targets four engineering objectives: (1) responsive adaptation to directional asymmetry and non-stationary traffic surges, (2) strict intergreen safety preservation without phase-skipping artifacts, (3) bounded cycle governance preventing opposing-corridor starvation, and (4) mathematically consistent static benchmarking via constrained Webster timing."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "A. Multi-Factor Congestion Scoring and Corridor Split")
    add_body(
        doc,
        [
            "For each incoming approach a ∈ {N, S, E, W} at pipeline evaluation step k, Agent 3 normalizes four SUMO-derived telemetry terms—density D_a (veh/km), stage-2 approach queue proxy Q_a = 5.0·H_a (m), genuine mean waiting time W_a (s), and active approach vehicle count N_a—according to (1):"
        ],
        first_line_indent=0.14,
    )
    add_equation(doc, ["Dₐ* = min(1, Dₐ/60), Qₐ* = min(1, Qₐ/50), Wₐ* = min(1, Wₐ/60), Nₐ* = min(1, Nₐ/40)"], 1)

    add_body(doc, ["A convex combination weights spatial density and queue accumulation most heavily while incorporating delay and volume in (2):"], first_line_indent=0.14)
    add_equation(doc, ["Sₐ = 0.35·Dₐ* + 0.30·Qₐ* + 0.20·Wₐ* + 0.15·Nₐ*"], 2)

    add_body(doc, ["Approaches experiencing severe queue formation (Q_a ≥ 25.0 m) or elevated density (D_a ≥ 35.0 veh/km) receive an explicit priority boost I_cong(a) clamped to unit range in (3):"], first_line_indent=0.14)
    add_equation(doc, ["S'ₐ = round₂( min(1.0, Sₐ + 0.25 · I[Qₐ ≥ 25.0 ∨ Dₐ ≥ 35.0]) )"], 3)

    add_body(doc, ["Approach target green durations g_a and paired corridor allocations are then derived in (4):"], first_line_indent=0.14)
    add_equation(doc, ["gₐ = max(15, min(75, int(15 + 50·S'ₐ))),  g_NS = max(g_N, g_S),  g_EW = max(g_E, g_W)"], 4)

    add_body(
        doc,
        [
            "Supervisor Agent 4 validates 10 ≤ g_NS, g_EW ≤ 90 s before authorizing pending_ns_green and pending_ew_green, which are clamped to [15, 65] s when instantiated at green-phase onset."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "B. GLIDE Dynamic Phase Control and Queue Metric")
    add_body(
        doc,
        [
            "During every 1.0 s step within NS_GREEN or EW_GREEN, the controller counts active-corridor vehicles (V_act), active halted vehicles (H_act), approaching vehicles (A_act = max(0, V_act - H_act)), opposing vehicles (V_opp), and opposing halted vehicles (H_opp). Given elapsed green t_el and remaining scheduled green t_rem, the dynamic demand requirement is computed in (5):"
        ],
        first_line_indent=0.14,
    )
    add_equation(doc, ["r_need = clip( round(2.0·H_act + 1.5·A_act + 4),  max(0, 15 - t_el),  max(0, 65 - t_el) )"], 5)

    add_body(
        doc,
        [
            "When approaching platoons near phase expiry (t_rem ≤ 8 s) and opposing queues remain bounded, a single 4 s extension fires per green phase under (6):"
        ],
        first_line_indent=0.14,
    )
    add_equation(doc, ["(A_act ≥ 2 ∨ V_act ≥ 3) ∧ (t_el + 4 ≤ 65) ∧ (H_opp < 8)  ⇒  t_rem ← t_rem + 4"], 6)

    add_body(
        doc,
        [
            "Otherwise, once minimum green (15 s) elapses, the controller executes early gap-out (t_rem ← 2 s if V_act = 0 and V_opp + H_opp > 0), opposing-queue truncation (if H_opp ≥ 5 and t_rem > 6 s), or smooth demand recalculation (if r_need < t_rem - 2). For step-level evaluation in traffic_eval_step.csv, aggregate intersection queue length is defined in (7) as the spatial spacing sum of halted incoming vehicles (speed < 0.1 m/s):"
        ],
        first_line_indent=0.14,
    )
    add_equation(doc, ["Q_agg(t) = Σ_{v ∈ V_in(t), v_spd < 0.1} (L_v + g_min,v)"], 7)

    add_body(
        doc,
        [
            "Because SUMO's default passenger car uses length L_v = 5.0 m and minimum gap g_min,v = 2.5 m, Q_agg(t) equals 7.5 m per halted vehicle and is explicitly defined as an estimated halted-vehicle spacing aggregate rather than a physical inductive-loop length measurement."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "C. Constrained Webster Baseline Calibration")
    add_body(
        doc,
        [
            "To benchmark against a principled traffic-engineering baseline rather than only an arbitrary timer, scenario-calibrated static plans (webster_fixed) were computed using Webster's optimal cycle formulation [2] in (8):"
        ],
        first_line_indent=0.14,
    )
    add_equation(doc, ["C₀ = (1.5·L + 5) / (1 − Y),     Y = Σ_{i ∈ {NS, EW}} (q_crit,i / S_eff)"], 8)

    add_body(
        doc,
        [
            "On the two-lane approaches of junction_4way_sem5.net.xml, unopposed SUMO steady-state discharge is 2940 veh/h, yielding an effective shared-lane permissive left-turn saturation flow S_eff = 2940 × 0.85 = 2500 veh/h. With L = 10 s total lost intergreen time per cycle (2 × (3 s + 2 s)) and minimum green bounds g_i ∈ [15, 65] s (C_min = 40 s), constrained integer delay minimization over the 3600 s demand profiles resolved earlier cycle inconsistencies and produced: balanced (q_crit = 600/600 veh/h, Y = 0.480, unconstrained C₀ = 38.46 s) → 15 s/15 s (C = 40 s); unequal (q_crit = 900/300 veh/h, Y = 0.480) → 35 s/15 s (C = 60 s); and peak_surge (q_crit = 800/575 veh/h, Y = 0.550, C₀ = 44.44 s) → 20 s/15 s (C = 45 s)."
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "D. Control Algorithms")
    add_body(
        doc,
        [
            "Algorithms 1 and 2 summarize the four-agent evaluation cadence and GLIDE phase refinement loop executed during every adaptive_4agent simulation run."
        ],
        first_line_indent=0.14,
    )

    add_algorithm_box(
        doc,
        "Algorithm 1: Four-Agent Adaptive Pipeline & Phase Staging",
        [("Input:", "TraCI step telemetry; active phase p; step index k"), ("Output:", "Updated pending corridor greens (g_NS*, g_EW*), MQTT flag")],
        [
            [("1. "), ("if", {"size": 8.0, "bold": True}), (" k mod 3 == 1 "), ("then", {"size": 8.0, "bold": True})],
            ["2.   Build TrafficState snapshot with unique decision_id"],
            ["3.   mon_res ← Agent 1 (process_state) across N, S, E, W"],
            ["4.   ana_res ← Agent 2 (analyze_patterns) ranking density, wait, queue"],
            ["5.   opt_res ← Agent 3 (compute_timing_plan) via Eqs. (1)–(4)"],
            ["6.   sup_res ← Agent 4 (evaluate_and_dispatch) checking [10, 90] s"],
            [("7.   "), ("if", {"size": 8.0, "bold": True}), (" sup_res.executed_on_hardware == True "), ("then", {"size": 8.0, "bold": True})],
            ["8.     pending_ns_green ← sup_res.approved_green_ns"],
            ["9.     pending_ew_green ← sup_res.approved_green_ew"],
            [("10. "), ("upon", {"size": 8.0, "bold": True}), (" entry to NS_GREEN (or EW_GREEN) "), ("do", {"size": 8.0, "bold": True})],
            ["11.   Clamp pending_green to [15, 65] s; call setPhaseDuration"],
        ],
    )

    add_algorithm_box(
        doc,
        "Algorithm 2: GLIDE-Inspired Dynamic Phase Control Loop",
        [("Input:", "Active green phase, t_el, t_rem, glide_ext_applied"), ("Output:", "Adjusted remaining green t'_rem via TraCI")],
        [
            ["1. Compute V_act, H_act, A_act, V_opp, H_opp from TraCI step"],
            ["2. Compute bounded demand r_need via Eq. (5)"],
            [("3. "), ("if", {"size": 8.0, "bold": True}), (" (A_act ≥ 2 ∨ V_act ≥ 3) ∧ t_rem ≤ 8 ∧ ¬glide_ext_applied "), ("then", {"size": 8.0, "bold": True})],
            [("4.   "), ("if", {"size": 8.0, "bold": True}), (" t_el + 4 ≤ 65 ∧ H_opp < 8 "), ("then", {"size": 8.0, "bold": True}), (" t'_rem ← t_rem + 4; flag ← True")],
            [("5. "), ("else if", {"size": 8.0, "bold": True}), (" V_act == 0 ∧ t_el ≥ 15 ∧ (V_opp > 0 ∨ H_opp > 0) ∧ t_rem > 2 "), ("then", {"size": 8.0, "bold": True})],
            ["6.   Set t'_rem ← 2 (gap-out termination)"],
            [("7. "), ("else if", {"size": 8.0, "bold": True}), (" H_opp ≥ 5 ∧ t_el ≥ 15 ∧ t_rem > 6 "), ("then", {"size": 8.0, "bold": True})],
            ["8.   Set t'_rem ← max(3, min(t_rem - 4, max(4, 16 - 2·H_opp)))"],
            [("9. "), ("else if", {"size": 8.0, "bold": True}), (" r_need < t_rem - 2 ∧ t_el ≥ 15 "), ("then", {"size": 8.0, "bold": True})],
            ["10.  Set t'_rem ← min(t_rem - 1, max(r_need, t_rem - 5))"],
            ["11. ", ("if", {"size": 8.0, "bold": True}), " t'_rem updated ", ("then", {"size": 8.0, "bold": True}), " call traci.trafficlight.setPhaseDuration"],
        ],
    )

    # Section V
    add_section_heading(doc, "V. IMPLEMENTATION AND HARDWARE INTEGRATION")
    add_body(
        doc,
        [
            'The software stack comprises a Python 3 / FastAPI backend (main.py) streaming 1 Hz authoritative signal telemetry (/ws/signals) and 3 s pipeline decisions to a React 18 / Tailwind CSS / Recharts / React-Three-Fiber operator dashboard ("Cyber-Command 2.0"). For physical edge deployment readiness, Stage 3 unified all MQTT communication between HardwareMQTTClient (mqtt_client.py) and the ESP32 Dev Module firmware (esp32_traffic_controller.ino) through a local Mosquitto broker on port 1883, as shown in Fig. 3.'
        ],
        first_line_indent=0.14,
    )

    add_figure(
        doc,
        "fig3_mqtt_esp32_bridge.png",
        "Fig. 3. Synchronized MQTT messaging and ESP32 failsafe bridge across Mosquitto (:1883) with software-verified topics and 12-pin GPIO mapping.",
        width_in=3.36,
    )

    add_body(doc, ["Key protocol remediations verified at the software and Mosquitto protocol level include:"], first_line_indent=0.14)
    for b_lbl, b_txt in [
        ("• Single Authoritative Topic & Deduplication: ", "Phase commands publish once per transition (or every 4.0 s keepalive) under QoS 1 to traffic/signals/control with normalized identifiers (WE_GREEN mapped to EW_GREEN) and sequential command_id (CMD-YYYYMMDD-HHMMSS-NNNNN). The firmware rejects duplicate command_id execution while still returning a clean ACK."),
        ("• Correlated ACK & Genuine RTT: ", "Pending commands are indexed in a thread-safe correlation map with time.perf_counter() dispatch timestamps. Upon receiving a genuine ESP32 response on traffic/esp32/ack, actual round-trip latency RTT = (t_ack - t_tx) × 1000 ms is computed, replacing earlier hardcoded delays; unacknowledged commands expire after 5.0 s (ack_timeout_count)."),
        ("• 12-Pin GPIO Verification & Watchdog Failsafe: ", "Firmware drives 12 output pins—North (25, 26, 27), South (32, 33, 14), East (13, 23, 22), and West (21, 19, 18) for R/Y/G—and executes digitalRead() consistency checks (g + y + r = 1 per approach and ¬(NS_G ∧ EW_G)). Heartbeats publish every 2.0 s on traffic/system/heartbeat with an MQTT Last Will and Testament (LWT) OFFLINE payload. If communication silence exceeds 15000 ms, the non-blocking watchdog transitions any active green phase through a mandatory 3000 ms yellow clearance before latching ALL_RED."),
    ]:
        add_body(doc, [(b_lbl, {"size": 9.3, "italic": True}), (b_txt, {"size": 9.3})], first_line_indent=0.10, space_after=2.5)

    add_body(
        doc,
        [
            ("Limitation on Hardware Evidence: ", {"size": 9.3, "italic": True}),
            ("While backend test suites (backend/app/tests/, comprising 13 test modules) and Stage 3 Mosquitto broker protocol verification checks executed in software, ", {"size": 9.3}),
            ("physical ESP32 hardware bench execution was not performed", {"size": 9.3, "bold": True}),
            (" and is reported strictly as ", {"size": 9.3}),
            ("NOT VERIFIED", {"size": 9.3, "bold": True}),
            (".", {"size": 9.3}),
        ],
        first_line_indent=0.14,
    )

    # Section VI
    add_section_heading(doc, "VI. RESULT AND EVALUATION")
    add_subsection_heading(doc, "A. Experimental Setup and Integrity Audit")
    add_body(
        doc,
        [
            "All experiments executed deterministically on Eclipse SUMO 1.27.1 over the remediated four-way passenger-car network (junction_4way_sem5.net.xml, two 189.60 m lanes per approach, 13.89 m/s speed limit, step-length = 1.0 s). Three scenarios were generated via scenario_generator.py:"
        ],
        first_line_indent=0.14,
    )
    for sc_b, sc_t in [
        ("• balanced: ", "2,400 trips over 0–3600 s (uniform 25% per arm, 1.5 s period)."),
        ("• unequal: ", "2,400 trips over 0–3600 s (75% NS major arterial: 37.5% N / 37.5% S; 25% EW cross street: 12.5% E / 12.5% W)."),
        ("• peak_surge: ", "2,600 trips over 0–3600 s comprising warm-up (0–900 s, 0.5 veh/s uniform), surge (900–2100 s, 1.25 veh/s weighted 35% N, 30% S, 20% E, 15% W), and recovery (2100–3600 s, ~0.433 veh/s uniform)."),
    ]:
        add_body(doc, [(sc_b, {"size": 9.2, "bold": True}), (sc_t, {"size": 9.2})], first_line_indent=0.10, space_after=1.8)

    add_body(
        doc,
        [
            "To preserve strict separation from pilot development (seeds 42 and 43), final evaluation used 10 new paired random seeds (101, 202, 303, 404, 505, 606, 707, 808, 909, 1010) across all three controllers (fixed_time 35 s/35 s, webster_fixed, and adaptive_4agent), yielding 90 completed runs (540 verified output artifacts; 2,684.6 s total wall execution time). All 30 paired (scenario, seed) triplets shared identical network SHA-256 hashes, route SHA-256 hashes, six-phase TLS structure, and completion-until-empty stopping (final_running = 0). Zero null values, zero duplicate steps, 100% vehicle conservation (2,400 or 2,600 completed trips), conflict_green_steps = 0, exact 3.0 s yellow / 2.0 s all-red durations, 0 teleports, and 0 SUMO summary.xml collisions were recorded."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            ("Collision-Detection Methodological Caveat: ", {"size": 9.3, "italic": True}),
            ("Inspection of experiment_runner.py and echoed <sumoConfiguration> blocks across all 90 runs confirms SUMO ran with default collision.action = \"teleport\", ignore-accidents = false, collision.mingap-factor = -1, and ", {"size": 9.3}),
            ("collision.check-junctions = false", {"size": 9.3, "bold": True}),
            (". Thus, zero longitudinal edge rear-end collisions were verified, whereas ", {"size": 9.3}),
            ("internal intersection-box collisions were NOT VERIFIED", {"size": 9.3, "bold": True}),
            (" by SUMO's detector.", {"size": 9.3}),
        ],
        first_line_indent=0.14,
    )

    add_subsection_heading(doc, "B. Complete-Trip Performance and Paired Statistical Audit")
    add_body(
        doc,
        [
            "Fig. 4 and Table I present the primary complete-trip (tripinfo.xml) and full-run step metrics across the 90 runs, accompanied by paired two-tailed t-tests (df = 9), Cohen's dz, post-hoc Holm-Bonferroni [18] family-wise corrections (p_Holm18 across 18 tripinfo tests; p_Holm60 across all 60 audited comparisons), and exact two-sided Wilcoxon signed-rank tests [19] (2¹⁰ = 1024 sign permutations, minimum p = 0.001953). Note that final_eval_paired_statistics.csv stores unadjusted parametric p-values; Holm and Wilcoxon adjustments were verified separately in task3_full_60test_correction_verification.csv with 100% concordance (15/18 primary tripinfo tests and 53/60 overall tests significant across all criteria)."
        ],
        first_line_indent=0.14,
    )

    add_figure(
        doc,
        "fig4_tripinfo_comparison.png",
        "Fig. 4. Complete-trip waiting time (left) and travel time (right) means ± 1 SD across all scenarios and controllers (n = 10 paired seeds per bar).",
        width_in=3.40,
    )

    # Full-width Table I inside a continuous 1-col section? Or compact? Let's test 1-col continuous section for Tables I & II, or fit cleanly!
    sec_t1 = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_t1)
    set_section_columns(sec_t1, num_cols=1)

    t1_headers = ["Scenario", "Baseline (B)", "Metric", "Mean: B → Adapt", "Diff (% Chg)", "95% CI of Diff", "t (dz)", "Raw p [Wilcoxon p]"]
    t1_rows = [
        ["balanced", "fixed_time", "Trip Wait (s)", "15.186 → 12.231", "-2.955 (-19.46%)", "[-3.230, -2.680]", "-24.31 (-7.69)", "<1e-6 [0.00195]"],
        ["balanced", "fixed_time", "Trip Loss (s)", "25.149 → 21.972", "-3.177 (-12.63%)", "[-3.587, -2.767]", "-17.53 (-5.54)", "<1e-6 [0.00195]"],
        ["balanced", "fixed_time", "Trip Travel (s)", "54.476 → 51.300", "-3.176 (-5.83%)", "[-3.584, -2.768]", "-17.62 (-5.57)", "<1e-6 [0.00195]"],
        ["balanced", "webster", "Trip Wait (s)", "12.719 → 12.231", "-0.489 (-3.84%)", "[-1.041, +0.063]", "-2.00 (-0.63)", "0.0762 NS [0.1309]"],
        ["balanced", "webster", "Trip Loss (s)", "23.520 → 21.972", "-1.548 (-6.58%)", "[-2.460, -0.635]", "-3.84 (-1.21)", "0.00398 [0.00195]"],
        ["balanced", "webster", "Trip Travel (s)", "52.846 → 51.300", "-1.546 (-2.93%)", "[-2.458, -0.633]", "-3.83 (-1.21)", "0.00401 [0.00195]"],
        ["unequal", "fixed_time", "Trip Wait (s)", "59.333 → 17.070", "-42.263 (-71.23%)", "[-44.271, -40.255]", "-47.61 (-15.06)", "<1e-6 [0.00195]"],
        ["unequal", "fixed_time", "Trip Loss (s)", "91.162 → 30.833", "-60.329 (-66.18%)", "[-63.699, -56.958]", "-40.49 (-12.80)", "<1e-6 [0.00195]"],
        ["unequal", "fixed_time", "Trip Travel (s)", "120.497 → 60.169", "-60.328 (-50.07%)", "[-63.703, -56.953]", "-40.43 (-12.79)", "<1e-6 [0.00195]"],
        ["unequal", "webster", "Trip Wait (s)", "11.741 → 17.070", "+5.329 (+45.39%)", "[+4.320, +6.338]", "+11.95 (+3.78)", "1e-6 [0.00195]"],
        ["unequal", "webster", "Trip Loss (s)", "21.702 → 30.833", "+9.131 (+42.08%)", "[+7.240, +11.023]", "+10.92 (+3.45)", "2e-6 [0.00195]"],
        ["unequal", "webster", "Trip Travel (s)", "51.035 → 60.169", "+9.133 (+17.90%)", "[+7.240, +11.027]", "+10.91 (+3.45)", "2e-6 [0.00195]"],
        ["peak_surge", "fixed_time", "Trip Wait (s)", "60.737 → 52.654", "-8.083 (-13.31%)", "[-9.522, -6.644]", "-12.71 (-4.02)", "<1e-6 [0.00195]"],
        ["peak_surge", "fixed_time", "Trip Loss (s)", "92.629 → 91.048", "-1.581 (-1.71%)", "[-3.703, +0.541]", "-1.69 (-0.53)", "0.1263 NS [0.1055]"],
        ["peak_surge", "fixed_time", "Trip Travel (s)", "121.957 → 120.372", "-1.584 (-1.30%)", "[-3.707, +0.538]", "-1.69 (-0.53)", "0.1256 NS [0.1055]"],
        ["peak_surge", "webster", "Trip Wait (s)", "56.426 → 52.654", "-3.772 (-6.68%)", "[-5.738, -1.805]", "-4.34 (-1.37)", "0.00188 [0.00195]"],
        ["peak_surge", "webster", "Trip Loss (s)", "102.077 → 91.048", "-11.029 (-10.80%)", "[-14.120, -7.938]", "-8.07 (-2.55)", "2.1e-5 [0.00195]"],
        ["peak_surge", "webster", "Trip Travel (s)", "131.401 → 120.372", "-11.029 (-8.39%)", "[-14.119, -7.939]", "-8.07 (-2.55)", "2.1e-5 [0.00195]"],
    ]
    add_ieee_table(
        doc,
        "TABLE I",
        "Paired Statistical Comparison of adaptive_4agent vs. Static Baselines (n = 10 Seeds, df = 9)",
        t1_headers,
        t1_rows,
        [0.65, 0.72, 0.85, 1.15, 1.05, 1.08, 0.85, 0.99],
        bold_cells={(3, 7), (13, 7), (14, 7)},
    )

    sec_body2 = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_body2)
    set_section_columns(sec_body2, num_cols=2, space_inches=0.22)

    add_body(
        doc,
        [
            "Relative to the uncalibrated fixed_time baseline, adaptive_4agent yields large, statistically consistent reductions across all three scenarios in trip waiting time (-19.46% balanced, -71.23% unequal, -13.31% peak surge, winning 10/10 seeds each) and full-run step queue proxy (-19.83%, -67.17%, and -8.12%, p ≤ 0.000004). Notably, in peak_surge vs. fixed_time, trip time loss (-1.71%, p = 0.1263) and travel time (-1.30%, p = 0.1256) are not statistically significant (8/10 adaptive wins)."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            "Against the scenario-calibrated webster_fixed baseline, a clear regime-dependent trade-off emerges:"
        ],
        first_line_indent=0.14,
    )
    for item_b, item_t in [
        ("• Non-stationary peak_surge: ", "adaptive_4agent outperforms webster_fixed on all primary metrics across 10/10 seeds, cutting trip wait by 6.68% (p = 0.00188), time loss by 10.80% (p = 0.000021), travel time by 8.39% (p = 0.000021), and step queue proxy by 5.53% (p = 0.00458)."),
        ("• Stationary balanced: ", "adaptive_4agent reduces trip time loss (-6.58%, p = 0.00398) and travel time (-2.93%, p = 0.00401, 10/10 seeds), whereas trip waiting time (-3.84%, p = 0.0762, 6/10 wins) and step queue proxy (-3.87%, p = 0.0840, 6/10 wins) are not statistically significant."),
        ("• Stationary unequal: ", "Calibrated webster_fixed (35 s NS / 15 s EW) significantly outperforms adaptive_4agent in 10/10 seeds (0/10 adaptive wins), where adaptive incurs +45.39% higher trip wait (+5.329 s, p = 0.000001) and +17.90% higher travel time (+9.133 s, p = 0.000002)."),
    ]:
        add_body(doc, [(item_b, {"size": 9.3, "italic": True}), (item_t, {"size": 9.3})], first_line_indent=0.10, space_after=2.0)

    add_subsection_heading(doc, "C. Supplementary Common-Window [0, 3600) s Robustness Analysis")
    add_body(
        doc,
        [
            "Because fixed_time required up to 4,447 s in unequal and 4,193 s in peak_surge to drain lingering queues after the 3600 s demand horizon, full-run step averages mix active demand with post-3600 s empty-tail periods. Filtering traffic_eval_step.csv strictly to 0 ≤ sim_time_s < 3600 (3,599 exact steps across all 90 runs) confirms all primary directional findings (Table II and Fig. 5). During the common active horizon, adaptive_4agent improves peak_surge queue proxy over webster_fixed by -6.29% (-18.687 m, 10/10 wins, p_Holm36 = 0.018508, Wilcoxon p = 0.001953) while raising mean speed by +2.34% (p = 0.002644). Fig. 5 (right) exposes the per-approach waiting mechanism in unequal: relative to webster_fixed, adaptive_4agent lowers East/West waiting (-24.00% / -16.97%, p ≤ 0.000119) at the cost of +74.48% North and +68.01% South waiting (p < 0.000001)."
        ],
        first_line_indent=0.14,
    )

    add_figure(
        doc,
        "fig5_common_window_metrics.png",
        "Fig. 5. Supplementary common-window [0, 3600) s halted-vehicle queue proxy (left) and unequal per-approach active waiting times (right).",
        width_in=3.40,
    )

    sec_t2 = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_t2)
    set_section_columns(sec_t2, num_cols=1)

    t2_headers = ["Scenario", "Controller", "Queue Proxy (m)", "Speed (km/h)", "N / S Wait (s)", "E / W Wait (s)", "Adapt vs fixed Q", "Adapt vs webster Q"]
    t2_rows = [
        ["balanced", "fixed_time", "72.816 ± 1.990", "25.965 ± 0.264", "4.11 / 4.03", "4.15 / 4.03", "—", "—"],
        ["balanced", "webster", "60.764 ± 4.590", "26.969 ± 0.679", "2.34 / 2.31", "2.30 / 2.34", "—", "—"],
        ["balanced", "adaptive", "58.300 ± 2.772", "27.640 ± 0.463", "2.84 / 2.73", "2.83 / 2.76", "-19.94% (p<1e-6)", "-4.06% (0.072 NS)"],
        ["unequal", "fixed_time", "265.478 ± 11.718", "12.654 ± 0.472", "8.56 / 8.68", "3.32 / 3.47", "—", "—"],
        ["unequal", "webster", "55.002 ± 3.911", "28.299 ± 0.752", "1.77 / 1.78", "5.01 / 4.82", "—", "—"],
        ["unequal", "adaptive", "80.867 ± 9.540", "24.417 ± 1.322", "3.09 / 2.99", "3.81 / 4.00", "-69.54% (p<1e-6)", "+47.03% (p=1e-6)"],
        ["peak_surge", "fixed_time", "310.902 ± 6.839", "15.393 ± 0.158", "7.99 / 8.12", "4.74 / 4.62", "—", "—"],
        ["peak_surge", "webster", "296.897 ± 14.625", "15.872 ± 0.295", "3.21 / 3.24", "4.15 / 3.82", "—", "—"],
        ["peak_surge", "adaptive", "278.210 ± 10.693", "16.243 ± 0.170", "4.48 / 4.59", "3.60 / 3.46", "-10.52% (p=2e-6)", "-6.29% (p=0.00295)"],
    ]
    add_ieee_table(
        doc,
        "TABLE II",
        "Supplementary Common-Window [0, 3600) s Summary & Paired Queue Comparisons (n = 10 Seeds)",
        t2_headers,
        t2_rows,
        [0.66, 0.72, 1.05, 0.96, 0.85, 0.85, 1.08, 1.17],
        bold_cells={(2, 2), (2, 3), (4, 2), (4, 3), (8, 2), (8, 3), (8, 7)},
    )

    sec_body3 = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_body3)
    set_section_columns(sec_body3, num_cols=2, space_inches=0.22)

    add_subsection_heading(doc, "D. Phase Allocation Dynamics and Time-Series Behavior")
    add_body(
        doc,
        [
            "Fig. 6 explains both the non-stationary strength and stationary limitation of the heuristic controller through realized green durations (top) and the peak_surge seed-101 queue profile (bottom). In balanced, adaptive_4agent averages 22.21 s NS / 21.97 s EW (404.0 phase transitions per run), avoiding the excessive braking/acceleration penalties of Webster's rapid 40 s cycle (15 s / 15 s, 549.5 phase transitions) and lowering tripinfo time loss (-6.58%) without sacrificing queue length. Conversely, in unequal, adaptive_4agent responds cycle-by-cycle to modest minor-street queues and allocates 19.90 s average EW green (34.58 s / 19.90 s, 1.74:1 ratio) versus Webster's optimal 35.00 s / 15.00 s (2.33:1 ratio), under-serving the 75% NS major arterial. During peak_surge (900–2100 s), adaptive_4agent expands NS and EW greens dynamically (25.13 s / 21.08 s), absorbing the 1.25 veh/s wave faster (3,808.9 s mean clearance vs. 3,861.7 s Webster and 4,041.9 s fixed-time) and maintaining lower queue trajectories throughout recovery."
        ],
        first_line_indent=0.14,
    )

    add_figure(
        doc,
        "fig6_phase_greens_and_timeseries.png",
        "Fig. 6. Realized adaptive green phase distributions across scenarios (top) and 30 s rolling queue proxy trajectory for peak_surge seed 101 (bottom).",
        width_in=3.40,
    )

    # Section VII
    add_section_heading(doc, "VII. CONCLUSION AND FUTURE WORKS")
    add_body(
        doc,
        [
            "This work presented and audited an Agentic AI-driven four-agent traffic signal control architecture combining SUMO/TraCI closed-loop simulation, GLIDE dynamic phase timing, and Mosquitto MQTT synchronization for ESP32 controllers. Across 90 paired simulation runs covering 30 (scenario, seed) triplets with strict vehicle conservation and zero teleports, the controller delivered highly significant reductions in trip waiting time (-19.46% balanced, -71.23% unequal, -13.31% peak surge) against uncalibrated 35 s/35 s fixed-time signals. Crucially, benchmarking against scenario-calibrated Webster static splits established an essential engineering distinction: adaptive four-agent control clearly outperforms calibrated static timing during non-stationary peak_surge demand (-6.68% wait, -10.80% time loss, -8.39% travel time, 10/10 seeds) and lowers balanced time loss (-6.58%), whereas pre-calibrated Webster splits remain superior under stationary directional asymmetry (unequal, 0/10 adaptive wins) because cycle-by-cycle minor-street responsiveness dilutes the major arterial split."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            "The verified contributions of this study are threefold: (1) an auditable, policy-bounded four-agent pipeline sharing an invariant six-phase clearance sequence; (2) a deduplicated MQTT control/ACK/watchdog software stack validated at the Mosquitto protocol level; and (3) a reproducible paired experimental methodology combining Holm-Bonferroni, exact Wilcoxon, and [0, 3600) s common-window checks with full transparency regarding unverified internal-junction collisions (collision.check-junctions = false), unverified physical ESP32 hardware actuation, and halted-vehicle queue-proxy estimation."
        ],
        first_line_indent=0.14,
    )
    add_body(
        doc,
        [
            "Future work will proceed in four concrete directions: (1) bench validation on physical ESP32 hardware wired to 12-LED signal heads to measure empirical Wi-Fi/MQTT RTT and watchdog switching; (2) explicit activation of --collision.check-junctions true alongside a dedicated Agent 5 safety verification layer; (3) demand-asymmetry retention or arterial-priority memory inside Agent 3 so adaptive splits match or exceed calibrated Webster ratios under stationary imbalance; and (4) extension to heterogeneous mixed-traffic PCU modeling, multi-intersection corridor offsets, and emergency-vehicle preemption validation."
        ],
        first_line_indent=0.14,
    )

    add_section_heading(doc, "ACKNOWLEDGMENT")
    add_body(
        doc,
        [
            "The authors gratefully acknowledge Ms. P. Abirami, Lecturer, Department of Computer Networking, PSG Polytechnic College, Coimbatore, for her continuous guidance, technical supervision, and methodological review throughout this diploma project."
        ],
        first_line_indent=0.14,
    )

    add_section_heading(doc, "REFERENCES")
    refs = [
        '[1] M. Papageorgiou, C. Diakaki, V. Dinopoulou, A. Kotsialos, and Y. Wang, "Review of road traffic control strategies," Proc. IEEE, vol. 91, no. 12, pp. 2043–2067, Dec. 2003.',
        '[2] F. V. Webster, "Traffic signal settings," Road Research Laboratory, London, U.K., Road Research Tech. Paper No. 39, 1958.',
        '[3] A. G. Sims and K. W. Dobinson, "The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits," IEEE Trans. Veh. Technol., vol. 29, no. 2, pp. 130–137, May 1980.',
        '[4] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, "SCOOT — a traffic responsive method of coordinating signals," Transport and Road Research Laboratory, Crowthorne, U.K., TRRL Lab. Report LR 1014, 1981.',
        '[5] C. K. Keong, "The GLIDE system — Singapore\'s urban traffic control system," Transport Reviews, vol. 13, pp. 295–305, 1993.',
        '[6] A. L. C. Bazzan, "Opportunities for multiagent systems and multiagent reinforcement learning in traffic control," Autonomous Agents and Multi-Agent Systems, 2009.',
        '[7] M. Wooldridge, An Introduction to MultiAgent Systems, 2nd ed. Chichester, U.K.: Wiley, 2009.',
        '[8] A. Wegener, M. Piórkowski, M. Raya, H. Hellbrück, S. Fischer, and J.-P. Hubaux, "TraCI: An interface for coupling road traffic and network simulators," in Proc. 11th Communications and Networking Simulation Symp. (CNS \'08), pp. 155–163, 2008.',
        '[9] P. A. López et al., "Microscopic traffic simulation using SUMO," in Proc. 21st IEEE Int. Conf. Intelligent Transportation Systems (ITSC), pp. 2575–2582, 2018.',
        '[10] K.-L. A. Yau, J. Qadir, H. L. Khoo, M. H. Ling, and P. Komisarczuk, "A survey on reinforcement learning models and algorithms for traffic signal control," ACM Computing Surveys, vol. 50, no. 3, art. 34, pp. 1–38, Jun. 2017.',
        '[11] T. Chu, J. Wang, L. Codecà, and Z. Li, "Multi-agent deep reinforcement learning for large-scale traffic signal control," IEEE Trans. Intell. Transp. Syst., vol. 21, no. 3, pp. 1086–1095, Mar. 2020.',
        '[12] H. Wei, G. Zheng, V. Gayah, and Z. Li, "Recent advances in reinforcement learning for traffic signal control: A survey of models and evaluation," ACM SIGKDD Explorations Newsletter, 2021.',
        '[13] P. Varaiya, "Max pressure control of a network of signalized intersections," Transportation Research Part C: Emerging Technologies, vol. 36, pp. 177–195, Nov. 2013.',
        '[14] R. Zitouni, J. Petit, A. Djoudi, and L. George, "IoT-based urban traffic-light control: Modelling, prototyping and evaluation of MQTT protocol," in Proc. IEEE Int. Conf. Internet of Things (iThings), 2019.',
        '[15] A. Banks and R. Gupta, Eds., MQTT Version 3.1.1, OASIS Standard, 2014.',
        '[16] P. Koonce et al., Traffic Signal Timing Manual, Federal Highway Administration, Washington, DC, Rep. FHWA-HOP-08-024, 2008.',
        '[17] M. Noaeen et al., "Reinforcement learning in urban network traffic signal control: A systematic literature review," Expert Systems with Applications, vol. 199, art. 116830, 2022.',
        '[18] S. Holm, "A simple sequentially rejective multiple test procedure," Scandinavian Journal of Statistics, 1979.',
        '[19] F. Wilcoxon, "Individual comparisons by ranking methods," Biometrics Bulletin, 1945.',
    ]
    for rtxt in refs:
        pr = doc.add_paragraph()
        pr.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = pr.paragraph_format
        pf.left_indent = Inches(0.24)
        pf.first_line_indent = Inches(-0.24)
        pf.space_before = Pt(0)
        pf.space_after = Pt(1.8)
        pf.line_spacing = 1.02
        add_run(pr, rtxt, size=8.0)

    doc.save(OUT_DOCX)
    print(f"Saved {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)")


if __name__ == "__main__":
    build_docx()
