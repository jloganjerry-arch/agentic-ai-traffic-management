"""
Generates Final_Project_Review_Presentation.pptx (17 slides, 16:9 widescreen)
Theme: Glacier Blue + Tropical Aqua
Project: Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.xmlchemy import OxmlElement

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(r"C:\Traffic Project\research_paper\project_review_presentation")
ASSETS_DIR = BASE_DIR / "Presentation_Assets"
OUTPUT_PPTX = BASE_DIR / "Final_Project_Review_Presentation.pptx"

# ---------------------------------------------------------------------------
# Color Palette: Glacier Blue (Primary) + Tropical Aqua (Secondary)
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x0A, 0x1F, 0x44)         # #0A1F44 Deep Navy
DARK_BLUE = RGBColor(0x0D, 0x3E, 0x7C)    # #0D3E7C Headings
PRIMARY_BLUE = RGBColor(0x15, 0x79, 0xE6) # #1579E6 Highlights
BRIGHT_BLUE = RGBColor(0x5B, 0xAF, 0xF9)  # #5BAFF9 Icons & accents
LIGHT_BLUE = RGBColor(0xB9, 0xDE, 0xFF)   # #B9DEFF Cards & borders
ICE_WHITE = RGBColor(0xEA, 0xF6, 0xFF)    # #EAF6FF Light background
SOFT_ICE = RGBColor(0xF5, 0xFA, 0xFF)     # Pale fill
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

DEEP_TEAL = RGBColor(0x00, 0x4D, 0x4D)    # #004D4D Secondary dark
TEAL = RGBColor(0x00, 0x7E, 0x7A)         # #007E7A Secondary highlights
AQUA = RGBColor(0x00, 0xB3, 0xA6)         # #00B3A6 AI & system indicators
BRIGHT_AQUA = RGBColor(0x34, 0xDC, 0xC7)  # #34DCC7 Small accents
PALE_AQUA = RGBColor(0xA6, 0xF4, 0xEA)    # #A6F4EA Diagram backgrounds
AQUA_WHITE = RGBColor(0xE8, 0xFF, 0xFB)   # #E8FFFB Occasional light bg

TEXT_DARK = RGBColor(0x10, 0x24, 0x42)    # High-contrast dark ink
TEXT_MUTED = RGBColor(0x47, 0x5D, 0x7A)   # Muted captions / metadata

# Minimal conventional traffic & validation semantics
SIG_RED = RGBColor(0xDC, 0x26, 0x26)
SIG_AMBER = RGBColor(0xD9, 0x77, 0x06)
SIG_AMBER_BG = RGBColor(0xFE, 0xF3, 0xC7)
SIG_AMBER_TEXT = RGBColor(0x92, 0x40, 0x0E)
SIG_GREEN = RGBColor(0x16, 0xA3, 0x4A)

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def add_fade_transition(slide, speed="med"):
    sld = slide._element
    existing = sld.find("{http://schemas.openxmlformats.org/presentationml/2006/main}transition")
    if existing is not None:
        sld.remove(existing)
    trans = OxmlElement("p:transition")
    trans.set("spd", speed)
    trans.append(OxmlElement("p:fade"))
    sld.append(trans)


def set_slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill=None, line=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        try:
            shp.adjustments[0] = 0.05
        except Exception:
            pass
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if line is not None:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_pill(slide, left, top, width, height, text, fill, text_color=WHITE, font_size=14, bold=True, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    try:
        shp.adjustments[0] = 0.45
    except Exception:
        pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is not None:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.0)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_BODY
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return shp


def add_textbox(slide, left, top, width, height, text="", font_name=FONT_BODY, font_size=20,
                bold=False, italic=False, color=TEXT_DARK, align=PP_ALIGN.LEFT,
                anchor=MSO_ANCHOR.TOP, line_spacing=1.15):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_rich_paragraphs(tf, items, font_size=19, color=TEXT_DARK, space_after=8, line_spacing=1.15, bullet_prefix="•  "):
    tf.word_wrap = True
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if bullet_prefix:
            rb = p.add_run()
            rb.text = bullet_prefix
            rb.font.name = FONT_BODY
            rb.font.size = Pt(font_size)
            rb.font.bold = True
            rb.font.color.rgb = PRIMARY_BLUE
        if isinstance(item, str):
            r = p.add_run()
            r.text = item
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
        else:
            for seg in item:
                txt = seg[0]
                is_b = seg[1] if len(seg) > 1 else False
                col = seg[2] if len(seg) > 2 else color
                r = p.add_run()
                r.text = txt
                r.font.name = FONT_BODY
                r.font.size = Pt(font_size)
                r.font.bold = is_b
                r.font.color.rgb = col


def add_image_fit(slide, img_path, left, top, max_w, max_h, border_color=None, border_pt=1.0):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    if border_color is not None:
        add_rect(slide, x - 0.03, y - 0.03, w + 0.06, h + 0.06, fill=WHITE, line=border_color, line_pt=border_pt)
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_arrow_connector(slide, x1, y1, x2, y2, color=DARK_BLUE, width_pt=2.0):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width_pt)
    ln = conn.line._get_or_add_ln()
    tail = OxmlElement("a:tailEnd")
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    ln.append(tail)
    return conn


def add_header(slide, slide_num, kicker, title, accent_color=PRIMARY_BLUE, bg_color=ICE_WHITE):
    set_slide_bg(slide, bg_color)
    add_rect(slide, 0.0, 0.0, 13.333, 0.07, fill=NAVY)
    add_rect(slide, 0.0, 0.0, 3.6, 0.07, fill=accent_color)
    add_textbox(slide, 0.65, 0.22, 9.5, 0.28, kicker.upper(), font_name=FONT_HEAD,
                font_size=13, bold=True, color=TEAL if accent_color == AQUA else PRIMARY_BLUE)
    add_textbox(slide, 0.65, 0.48, 11.4, 0.60, title, font_name=FONT_HEAD,
                font_size=30, bold=True, color=DARK_BLUE)
    add_rect(slide, 0.65, 1.12, 12.03, 0.025, fill=LIGHT_BLUE)
    add_textbox(slide, 0.65, 7.12, 9.5, 0.28,
                "PSG Polytechnic College  |  Dept. of Computer Networking  |  Final-Year Project Review",
                font_name=FONT_BODY, font_size=12, color=TEXT_MUTED)
    add_textbox(slide, 11.6, 7.12, 1.08, 0.28, f"{slide_num:02d} / 17",
                font_name=FONT_BODY, font_size=12, bold=True, color=DARK_BLUE, align=PP_ALIGN.RIGHT)


def draw_intersection_vector(slide, cx, cy, scale=1.0):
    road_w = 0.85 * scale
    arm_len = 2.1 * scale
    road_col = RGBColor(0x13, 0x33, 0x66)
    add_rect(slide, cx - arm_len, cy - road_w / 2, arm_len * 2, road_w, fill=road_col, line=BRIGHT_BLUE, line_pt=0.8)
    add_rect(slide, cx - road_w / 2, cy - arm_len, road_w, arm_len * 2, fill=road_col, line=BRIGHT_BLUE, line_pt=0.8)
    add_rect(slide, cx - road_w / 2, cy - road_w / 2, road_w, road_w, fill=RGBColor(0x0E, 0x2A, 0x55), line=AQUA, line_pt=1.0)
    div_col = BRIGHT_BLUE
    add_rect(slide, cx - arm_len + 0.1, cy - 0.012, arm_len - road_w / 2 - 0.25, 0.024, fill=div_col)
    add_rect(slide, cx + road_w / 2 + 0.15, cy - 0.012, arm_len - road_w / 2 - 0.25, 0.024, fill=div_col)
    add_rect(slide, cx - 0.012, cy - arm_len + 0.1, 0.024, arm_len - road_w / 2 - 0.25, fill=div_col)
    add_rect(slide, cx - 0.012, cy + road_w / 2 + 0.15, 0.024, arm_len - road_w / 2 - 0.25, fill=div_col)
    add_rect(slide, cx - road_w / 2 + 0.04, cy - road_w / 2 - 0.06, road_w / 2 - 0.06, 0.05, fill=BRIGHT_AQUA)
    add_rect(slide, cx + 0.02, cy + road_w / 2 + 0.01, road_w / 2 - 0.06, 0.05, fill=BRIGHT_AQUA)
    add_rect(slide, cx - road_w / 2 - 0.06, cy + 0.02, 0.05, road_w / 2 - 0.06, fill=SIG_RED)
    add_rect(slide, cx + road_w / 2 + 0.01, cy - road_w / 2 + 0.04, 0.05, road_w / 2 - 0.06, fill=SIG_RED)
    for dx, dy, scol in [(-0.62, -0.62, SIG_GREEN), (0.42, 0.42, SIG_GREEN), (-0.62, 0.42, SIG_RED), (0.42, -0.62, SIG_RED)]:
        c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx + dx * scale), Inches(cy + dy * scale),
                                   Inches(0.20 * scale), Inches(0.20 * scale))
        c.fill.solid()
        c.fill.fore_color.rgb = scol
        c.line.color.rgb = WHITE
        c.line.width = Pt(1.2)
        c.shadow.inherit = False


def style_table_cell(cell, text, font_size=16, bold=False, color=TEXT_DARK, fill=None,
                     align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE):
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    cell.vertical_anchor = anchor
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.05)
    cell.margin_bottom = Inches(0.05)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_BODY
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


# ---------------------------------------------------------------------------
# Slide Builders (1 through 17)
# ---------------------------------------------------------------------------
def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =======================================================================
    # SLIDE 1 — TITLE SLIDE
    # =======================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s1)
    set_slide_bg(s1, NAVY)
    add_rect(s1, 8.65, 0.0, 4.683, 7.5, fill=RGBColor(0x0D, 0x2B, 0x5B))
    add_rect(s1, 8.62, 0.0, 0.04, 7.5, fill=AQUA)
    add_rect(s1, 0.0, 0.0, 8.62, 0.10, fill=PRIMARY_BLUE)

    draw_intersection_vector(s1, cx=11.00, cy=3.55, scale=1.0)
    add_textbox(s1, 8.90, 5.88, 4.18, 0.85,
                "SUMO Microscopic Simulation\n+ Coordinated Multi-Agent Control",
                font_name=FONT_BODY, font_size=16, bold=True, color=PALE_AQUA, align=PP_ALIGN.CENTER)

    add_rect(s1, 0.72, 0.48, 0.78, 0.78, fill=WHITE, line=BRIGHT_BLUE, line_pt=1.5, rounded=True)
    add_image_fit(s1, ASSETS_DIR / "psg_logo.png", 0.77, 0.53, 0.68, 0.68)
    add_textbox(s1, 1.66, 0.50, 6.70, 0.36, "PSG POLYTECHNIC COLLEGE", font_name=FONT_HEAD,
                font_size=18, bold=True, color=WHITE)
    add_textbox(s1, 1.66, 0.88, 6.75, 0.34, "Department of Computer Networking  •  Diploma in Computer Networking",
                font_name=FONT_BODY, font_size=14, color=LIGHT_BLUE)

    add_pill(s1, 0.72, 1.50, 3.35, 0.38, "FINAL-YEAR PROJECT REVIEW", fill=TEAL, text_color=WHITE, font_size=14)

    # Exact 3-line Title fitting cleanly with breathing room above team strip
    add_textbox(s1, 0.72, 2.02, 7.82, 2.22,
                "AGENTIC AI-DRIVEN\nMULTI-AGENT SYSTEM FOR\nINTELLIGENT TRAFFIC MANAGEMENT",
                font_name=FONT_HEAD, font_size=30.5, bold=True, color=WHITE, line_spacing=1.18)
    add_rect(s1, 0.72, 4.46, 2.40, 0.06, fill=BRIGHT_AQUA)

    add_textbox(s1, 0.72, 4.74, 7.55, 0.32, "PROJECT TEAM", font_name=FONT_HEAD,
                font_size=14, bold=True, color=BRIGHT_AQUA)
    add_textbox(s1, 0.72, 5.06, 7.65, 0.58,
                "JEEVAHARAN   •   MANIKANDAN   •   YOGESHWARAN\nKRISHNAA S   •   LOGAN JERRY J",
                font_name=FONT_BODY, font_size=15.5, bold=True, color=LIGHT_BLUE, line_spacing=1.25)

    add_rect(s1, 0.72, 5.88, 7.55, 0.60, fill=RGBColor(0x0E, 0x33, 0x6A), line=BRIGHT_BLUE, line_pt=0.8, rounded=True)
    add_textbox(s1, 0.90, 5.93, 7.20, 0.50,
                "Project Guide: Ms. P. Abirami   |   Sem 5 Core + Sem 6 Extension",
                font_name=FONT_BODY, font_size=15, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    # =======================================================================
    # SLIDE 2 — TEAM MEMBERS AND GUIDE
    # =======================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s2)
    add_header(s2, 2, "Project Team & Academic Mentorship", "Team Members and Project Guide", bg_color=ICE_WHITE)

    members = [
        ("01", "JEEVAHARAN", NAVY),
        ("02", "MANIKANDAN", DARK_BLUE),
        ("03", "YOGESHWARAN", PRIMARY_BLUE),
        ("04", "KRISHNAA S", TEAL),
        ("05", "LOGAN JERRY J", AQUA),
    ]
    for idx, (num, name, badge_col) in enumerate(members):
        y = 1.46 + idx * 1.06
        add_rect(s2, 0.65, y, 7.15, 0.90, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_rect(s2, 0.65, y, 0.95, 0.90, fill=badge_col)
        add_textbox(s2, 0.65, y, 0.95, 0.90, num, font_name=FONT_HEAD, font_size=22,
                    bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s2, 1.82, y + 0.12, 5.7, 0.40, name, font_name=FONT_HEAD, font_size=23, bold=True, color=NAVY)
        add_textbox(s2, 1.82, y + 0.52, 5.7, 0.28, "Diploma in Computer Networking  •  Final-Year Project Team",
                    font_name=FONT_BODY, font_size=14, color=TEXT_MUTED)

    add_rect(s2, 8.20, 1.46, 4.48, 5.14, fill=NAVY, rounded=True)
    add_rect(s2, 8.20, 1.46, 4.48, 0.12, fill=BRIGHT_AQUA)
    add_pill(s2, 8.58, 1.82, 2.25, 0.38, "PROJECT GUIDE", fill=AQUA, text_color=NAVY, font_size=14)
    add_textbox(s2, 8.58, 2.38, 3.75, 0.62, "Ms. P. Abirami", font_name=FONT_HEAD,
                font_size=29, bold=True, color=WHITE)
    add_rect(s2, 8.58, 3.08, 1.50, 0.05, fill=BRIGHT_AQUA)
    add_textbox(s2, 8.58, 3.32, 3.75, 1.48,
                "Department of Computer Networking\nPSG Polytechnic College\nCoimbatore, Tamil Nadu",
                font_name=FONT_BODY, font_size=17.5, color=LIGHT_BLUE, line_spacing=1.28)
    add_rect(s2, 8.58, 5.12, 3.72, 1.12, fill=RGBColor(0x0E, 0x33, 0x6A), line=BRIGHT_BLUE, line_pt=0.8, rounded=True)
    add_textbox(s2, 8.76, 5.18, 3.36, 1.00,
                "Programme: Diploma in Computer Networking\nStage: Final-Year Project Review",
                font_name=FONT_BODY, font_size=14.5, color=PALE_AQUA, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24)

    # =======================================================================
    # SLIDE 3 — ABSTRACT
    # =======================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s3)
    add_header(s3, 3, "Executive Summary", "Abstract", accent_color=AQUA, bg_color=AQUA_WHITE)

    add_rect(s3, 0.72, 1.38, 11.89, 2.98, fill=WHITE, line=LIGHT_BLUE, line_pt=1.2, rounded=True)
    add_rect(s3, 0.72, 1.38, 0.14, 2.98, fill=TEAL)
    abs_tb = add_textbox(s3, 1.10, 1.54, 11.25, 2.66, anchor=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(abs_tb.text_frame, [[
        ("Fixed-time signals fail under shifting traffic flows. This project builds an ", False),
        ("Agentic AI five-agent system", True, DARK_BLUE),
        (" (Monitoring, Analysis, Optimization, Supervisor, Safety Gate) over ", False),
        ("SUMO and TraCI", True, TEAL),
        (" to adapt six-phase green splits (15–65 s). Validated across 90 Sem 5 runs and upgraded with Stage B Safety gating, ", False),
        ("Semester 6 executes a 20-week Batch 3 plan", True, DARK_BLUE),
        (": Indian 4/6-lane sims and 1 Hz datasets (W1–W8 built), ahead of ", False),
        ("OpenCV/YOLO vision, ML prediction, and ESP32 HW tests (W9–W20)", True, TEAL),
        (".", False),
    ]], font_size=21, space_after=0, line_spacing=1.24, bullet_prefix="")

    pillars = [
        ("LIVE CORE PIPELINE", "5-Agent Safety Gate", "Deterministic Monitoring, Analysis, Optimization, Supervisor & Stage B Gate over SUMO, FastAPI & MQTT.", DARK_BLUE),
        ("EVALUATION RIGOUR", "Paired & Unit Audit", "90 paired Sem 5 SUMO runs plus 87/87 Stage A/B unit & integration tests across 3 network topologies.", PRIMARY_BLUE),
        ("SEMESTER 6 ROADMAP", "Batch 3 (W1–W20 Plan)", "W1–W8 Indian SUMO + 86.4k CSVs & Stage B Gate built; W9–W20 cover Vision, ML & ESP32 HW.", TEAL),
    ]
    for idx, (tag, head, desc, col) in enumerate(pillars):
        x = 0.72 + idx * 4.05
        add_rect(s3, x, 4.64, 3.80, 2.18, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_rect(s3, x, 4.64, 3.80, 0.08, fill=col)
        add_textbox(s3, x + 0.20, 4.82, 3.40, 0.28, tag, font_name=FONT_HEAD, font_size=13, bold=True, color=col)
        add_textbox(s3, x + 0.20, 5.12, 3.40, 0.36, head, font_name=FONT_HEAD, font_size=18.5, bold=True, color=NAVY)
        add_textbox(s3, x + 0.20, 5.54, 3.40, 1.15, desc, font_name=FONT_BODY, font_size=15, color=TEXT_DARK, line_spacing=1.2)

    # =======================================================================
    # SLIDE 4 — INTRODUCTION
    # =======================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s4)
    add_header(s4, 4, "Background & Motivation", "Introduction", bg_color=ICE_WHITE)

    intro_points = [
        [("Urban Traffic Congestion: ", True, DARK_BLUE), ("Rising vehicle density creates severe intersection queues, fuel wastage, and avoidable commuter delays.", False)],
        [("Fixed-Time Signal Limits: ", True, DARK_BLUE), ("Pre-timed schedules waste green phases on empty lanes while congested corridors remain stopped.", False)],
        [("Multi-Agent Coordination: ", True, TEAL), ("Separating sensing, diagnosis, timing, policy checks, and safety gating keeps AI decisions inspectable.", False)],
        [("SUMO Simulation Testing: ", True, TEAL), ("Eclipse SUMO and Python TraCI enable safe, repeatable evaluation across varied traffic loads prior to hardware rollout.", False)],
    ]
    tb4 = add_textbox(s4, 0.65, 1.42, 6.45, 5.30)
    add_rich_paragraphs(tb4.text_frame, intro_points, font_size=18.5, space_after=14, line_spacing=1.18)

    add_rect(s4, 7.35, 1.38, 5.33, 3.74, fill=WHITE, line=LIGHT_BLUE, line_pt=1.2, rounded=True)
    add_image_fit(s4, ASSETS_DIR / "sem5_sumo_gui_ns_green.png", 7.48, 1.46, 5.07, 3.20)
    add_textbox(s4, 7.48, 4.74, 5.07, 0.30,
                "Live SUMO GUI: North-South Green Phase & Cross Queues",
                font_name=FONT_BODY, font_size=13, bold=True, color=DARK_BLUE, align=PP_ALIGN.CENTER)

    add_rect(s4, 7.35, 5.30, 2.58, 1.50, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
    add_textbox(s4, 7.48, 5.40, 2.32, 0.30, "TRADITIONAL FIXED", font_name=FONT_HEAD, font_size=14, bold=True, color=SIG_RED)
    add_textbox(s4, 7.48, 5.76, 2.32, 0.90, "Static timer ignores empty approaches & demand waves.", font_name=FONT_BODY, font_size=15, color=TEXT_DARK)

    add_rect(s4, 10.10, 5.30, 2.58, 1.50, fill=NAVY, rounded=True)
    add_textbox(s4, 10.23, 5.40, 2.32, 0.30, "ADAPTIVE 5-AGENT", font_name=FONT_HEAD, font_size=14, bold=True, color=BRIGHT_AQUA)
    add_textbox(s4, 10.23, 5.76, 2.32, 0.90, "Adjusts phase splits dynamically with Stage B safety gate.", font_name=FONT_BODY, font_size=15, color=WHITE)

    # =======================================================================
    # SLIDE 5 — PROBLEM STATEMENT
    # =======================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s5)
    add_header(s5, 5, "Research Challenges", "Problem Statement", bg_color=ICE_WHITE)

    add_rect(s5, 0.65, 1.34, 12.03, 0.98, fill=DARK_BLUE, rounded=True)
    add_textbox(s5, 0.88, 1.40, 11.58, 0.86,
                "Core Challenge: Static signals cannot handle shifting urban volumes, creating unnecessary waiting delays without coordinated multi-agent control or structured local traffic datasets.",
                font_name=FONT_HEAD, font_size=19, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    problems = [
        ("1", "Rigid Fixed-Time Cycles", "Static signal splits cannot adapt quickly to asymmetric or surging corridor flows."),
        ("2", "Excessive Waiting Delays", "Unused green intervals force busy corridors to accumulate avoidable stops and queues."),
        ("3", "Lack of Coordinated Logic", "Conventional controllers lack modular sensing, congestion analysis, and policy supervision."),
        ("4", "Dynamic Regime Variability", "Balanced, asymmetric, and rush-surge flows require continuous adaptive timing."),
        ("5", "Need for Reliable Datasets", "Structured approach and intersection datasets are vital to develop AI traffic models."),
    ]
    for idx, (num, head, desc) in enumerate(problems[:3]):
        y = 2.50 + idx * 1.44
        add_rect(s5, 0.65, y, 6.25, 1.28, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_pill(s5, 0.82, y + 0.36, 0.54, 0.54, num, fill=PRIMARY_BLUE, text_color=WHITE, font_size=18)
        add_textbox(s5, 1.52, y + 0.14, 5.20, 0.34, head, font_name=FONT_HEAD, font_size=19.5, bold=True, color=DARK_BLUE)
        add_textbox(s5, 1.52, y + 0.50, 5.20, 0.66, desc, font_name=FONT_BODY, font_size=15.5, color=TEXT_DARK, line_spacing=1.15)

    for idx, (num, head, desc) in enumerate(problems[3:]):
        y = 2.50 + idx * 1.44
        add_rect(s5, 7.18, y, 5.50, 1.28, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_pill(s5, 7.35, y + 0.36, 0.54, 0.54, num, fill=TEAL, text_color=WHITE, font_size=18)
        add_textbox(s5, 8.05, y + 0.14, 4.46, 0.34, head, font_name=FONT_HEAD, font_size=19.5, bold=True, color=DARK_BLUE)
        add_textbox(s5, 8.05, y + 0.50, 4.46, 0.66, desc, font_name=FONT_BODY, font_size=15.5, color=TEXT_DARK, line_spacing=1.15)

    add_rect(s5, 7.18, 5.38, 5.50, 1.28, fill=NAVY, rounded=True)
    add_textbox(s5, 7.38, 5.46, 1.85, 1.10, "59.3 s", font_name=FONT_HEAD, font_size=34, bold=True, color=BRIGHT_AQUA, anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(s5, 9.22, 5.46, 3.30, 1.10,
                "Measured Fixed-Time (35s/35s) Wait in Sem 5 Unequal 75/25 Flow vs. 17.1 s Adaptive (-71.23%)",
                font_name=FONT_BODY, font_size=14.5, color=LIGHT_BLUE, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.16)

    # =======================================================================
    # SLIDE 6 — OBJECTIVES
    # =======================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s6)
    add_header(s6, 6, "Project Scope & Goals", "Objectives", accent_color=AQUA, bg_color=ICE_WHITE)

    objectives = [
        ("01", "SUMO Traffic Simulation Environment", "Build configurable 4-way urban intersection networks and reproducible traffic profiles in Eclipse SUMO.", NAVY),
        ("02", "Multi-Agent Monitoring & Control", "Implement a five-agent architecture separating sensing, analysis, timing, supervision, and physical safety gating.", DARK_BLUE),
        ("03", "Simulation-Derived Traffic Analytics", "Extract real-time vehicle counts, queue length proxies, speeds, densities, and waits via Python TraCI.", PRIMARY_BLUE),
        ("04", "Adaptive Coordinated Signal Logic", "Adjust corridor green timings dynamically (15–65 s) with strict 3 s yellow and 2 s all-red clearances.", TEAL),
        ("05", "Indian Traffic, Vision, ML & HW", "Extend to Indian mixed fleets & 1 Hz CSV datasets (W1–W8) ahead of YOLO vision, ML & ESP32 (W9–W20).", AQUA),
    ]
    for idx, (num, title, desc, col) in enumerate(objectives):
        y = 1.36 + idx * 1.12
        bg_row = WHITE if idx % 2 == 0 else SOFT_ICE
        add_rect(s6, 0.65, y, 12.03, 0.96, fill=bg_row, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_pill(s6, 0.86, y + 0.22, 0.72, 0.52, num, fill=col, text_color=WHITE, font_size=18)
        add_textbox(s6, 1.78, y + 0.08, 4.10, 0.80, title, font_name=FONT_HEAD, font_size=19.5,
                    bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s6, 5.95, y + 0.18, 0.03, 0.60, fill=LIGHT_BLUE)
        add_textbox(s6, 6.18, y + 0.08, 6.28, 0.80, desc, font_name=FONT_BODY, font_size=16.5,
                    color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.14)

    # =======================================================================
    # SLIDE 7 — LITERATURE SURVEY / EXISTING SYSTEM
    # =======================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s7)
    add_header(s7, 7, "Related Works & Research Gap", "Literature Survey & Existing Systems", bg_color=ICE_WHITE)

    rows_lit = [
        ("Existing Approach", "Core Mechanism", "Observed Limitation"),
        ("Fixed-Time Signals\n(Papageorgiou [1], Webster [2])", "Pre-computed cycles from static historical critical flow ratios.", "Limited adaptability when traffic splits tilt or surge."),
        ("Conventional Adaptive\n(GLIDE [3])", "Detector-driven split adjustment via gap-out & occupancy checks.", "Hardware loop reliance & limited predictive scope."),
        ("Multi-Agent & MARL\n(Bazzan [4])", "Distributed agent or RL policies driven by traffic states.", "Training instability & opaque policy boundaries."),
        ("Simulation-Only Tools\n(SUMO [5], TraCI [6])", "Microscopic road simulation & programmatic control APIs.", "Default fleets lack Indian mix & IoT MQTT checks [7]."),
    ]
    tbl_shape = s7.shapes.add_table(len(rows_lit), 3, Inches(0.65), Inches(1.38), Inches(8.30), Inches(5.38))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.60)
    tbl.columns[1].width = Inches(2.80)
    tbl.columns[2].width = Inches(2.90)
    for r_idx, row_vals in enumerate(rows_lit):
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            if r_idx == 0:
                style_table_cell(cell, val, font_size=16.5, bold=True, color=WHITE, fill=NAVY)
            else:
                bg_c = WHITE if r_idx % 2 == 1 else SOFT_ICE
                style_table_cell(cell, val, font_size=15.5, bold=(c_idx == 0),
                                 color=DARK_BLUE if c_idx == 0 else TEXT_DARK, fill=bg_c)

    add_rect(s7, 9.15, 1.38, 3.53, 5.38, fill=DARK_BLUE, rounded=True)
    add_rect(s7, 9.15, 1.38, 3.53, 0.10, fill=BRIGHT_AQUA)
    add_textbox(s7, 9.38, 1.62, 3.08, 0.40, "RESEARCH MOTIVATION", font_name=FONT_HEAD,
                font_size=18, bold=True, color=BRIGHT_AQUA)
    mot_tb = add_textbox(s7, 9.38, 2.12, 3.08, 4.42)
    add_rich_paragraphs(mot_tb.text_frame, [
        [("Inspectable Bounds: ", True, WHITE), ("Deterministic five-agent rules enforce 15–65 s splits & physical safety checks vs. black-box RL.", False, LIGHT_BLUE)],
        [("Fair Webster Benchmark: ", True, WHITE), ("Evaluates timing against constrained Webster splits [2].", False, LIGHT_BLUE)],
        [("Indian Data -> Vision & ML: ", True, WHITE), ("Builds mixed-fleet datasets ahead of YOLO vision & ML (W9–W17).", False, LIGHT_BLUE)],
    ], font_size=16, color=LIGHT_BLUE, space_after=14, line_spacing=1.20, bullet_prefix="▸ ")

    # =======================================================================
    # SLIDE 8 — PROPOSED FIVE-AGENT SYSTEM
    # =======================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s8)
    add_header(s8, 8, "Deterministic Multi-Agent Design (Stage A -> Stage B Gate)", "Proposed Five-Agent System", accent_color=AQUA, bg_color=ICE_WHITE)

    agents_info = [
        ("AGENT 1", "Monitoring\nAgent", "Ingests TraCI stop-line distances, speeds, waits & internal lane counts.", NAVY),
        ("AGENT 2", "Analysis\nAgent", "Classifies congestion severity (LOW / MED / HIGH) & bottleneck arm.", DARK_BLUE),
        ("AGENT 3", "Signal Opt.\nAgent", "Computes urgency scores & 15–65 s GLIDE-inspired green splits.", PRIMARY_BLUE),
        ("AGENT 4", "Supervisor\nAgent", "Enforces 60 s max-green, starvation fairness & authorizes plan.", TEAL),
        ("AGENT 5", "Safety Gate\n(Stage B)", "Verifies box clearance, d_stop (km/h->m/s), 3s Y / 2s Red & MQTT gate.", DEEP_TEAL),
    ]
    for idx, (tag, name, desc, col) in enumerate(agents_info):
        x = 0.56 + idx * 2.50
        is_a5 = idx == 4
        add_rect(s8, x, 1.38, 2.22, 3.12, fill=AQUA_WHITE if is_a5 else WHITE,
                 line=AQUA if is_a5 else LIGHT_BLUE, line_pt=1.6 if is_a5 else 1.2, rounded=True)
        add_rect(s8, x, 1.38, 2.22, 0.44, fill=col)
        add_textbox(s8, x + 0.08, 1.40, 2.06, 0.40, tag, font_name=FONT_HEAD, font_size=14,
                    bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s8, x + 0.08, 1.88, 2.06, 0.56, name, font_name=FONT_HEAD, font_size=16.5,
                    bold=True, color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s8, x + 0.36, 2.50, 1.50, 0.03, fill=AQUA if is_a5 else LIGHT_BLUE)
        add_textbox(s8, x + 0.10, 2.60, 2.02, 1.80, desc, font_name=FONT_BODY, font_size=14.0,
                    color=TEXT_DARK, align=PP_ALIGN.CENTER, line_spacing=1.18)
        if idx < len(agents_info) - 1:
            add_arrow_connector(s8, x + 2.24, 2.94, x + 2.48, 2.94, color=AQUA, width_pt=2.3)

    add_rect(s8, 0.56, 4.70, 12.22, 1.18, fill=SOFT_ICE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
    stack_items = [
        ("SIMULATION", "Eclipse SUMO + TraCI\n(1 Hz Telemetry Stream)"),
        ("BACKEND & UI", "FastAPI + React\nFive-Agent Cockpit"),
        ("SAFETY ROLLOUT", "Stage A Shadow Audit\n-> Stage B Hard Gate"),
        ("IOT & HW TARGET", "Mosquitto (:1883) SW\nESP32 HW Pending"),
    ]
    for idx, (st, sv) in enumerate(stack_items):
        sx = 0.76 + idx * 3.00
        add_textbox(s8, sx, 4.80, 2.82, 0.28, st, font_name=FONT_HEAD, font_size=12.5, bold=True, color=TEAL)
        add_textbox(s8, sx, 5.10, 2.82, 0.66, sv, font_name=FONT_BODY, font_size=14.5, bold=True, color=NAVY)
        if idx < 3:
            add_rect(s8, sx + 2.88, 4.86, 0.02, 0.84, fill=LIGHT_BLUE)

    add_rect(s8, 0.56, 6.06, 12.22, 0.80, fill=AQUA_WHITE, line=AQUA, line_pt=1.0, rounded=True)
    add_textbox(s8, 0.74, 6.10, 11.86, 0.72,
                "Architecture & Scope: Safety Agent runs strictly as validator (no MQTT/SUMO/GPIO imports). Uses prototype model assumptions (t_r = 1.0 s, a = 3.5 m/s^2 — non-certified), returns NOT_VERIFIABLE on standby cameras & caps holds (max 3).",
                font_name=FONT_BODY, font_size=13.5, bold=True, color=DEEP_TEAL, anchor=MSO_ANCHOR.MIDDLE)

    # =======================================================================
    # SLIDE 9 — VERIFIED IMPLEMENTATION & SEM 5 BASELINE
    # =======================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s9)
    add_header(s9, 9, "Verified Software Stack & Pending HW Boundary", "Sem 5 Baseline & Five-Agent Safety Validation", bg_color=ICE_WHITE)

    # Top-Left: Genuine SUMO GUI
    add_rect(s9, 0.65, 1.32, 5.75, 2.76, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
    add_image_fit(s9, ASSETS_DIR / "sem5_sumo_gui_ns_green.png", 0.78, 1.40, 3.12, 2.15)
    add_textbox(s9, 4.02, 1.42, 2.26, 0.34, "SUMO + TraCI Core", font_name=FONT_HEAD, font_size=16.5, bold=True, color=DARK_BLUE)
    add_textbox(s9, 4.02, 1.80, 2.26, 1.78,
                "• 4/6-lane + Sem 5 nets\n• Locked 6-phase TLS\n• 3s yellow, 2s all-red\n• 90 Sem 5 runs verified\n• Internal box discovery",
                font_name=FONT_BODY, font_size=14.0, color=TEXT_DARK, line_spacing=1.18)
    add_textbox(s9, 0.78, 3.66, 5.48, 0.30, "Verified: Actual SUMO GUI view under TraCI phase control",
                font_name=FONT_BODY, font_size=13.5, color=TEAL, bold=True)

    # Top-Right: Clean React Canvas Screenshot
    add_rect(s9, 6.62, 1.32, 6.06, 2.76, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
    add_image_fit(s9, ASSETS_DIR / "react_2d_canvas_clean.png", 6.74, 1.40, 5.82, 2.14)
    add_textbox(s9, 6.74, 3.66, 5.82, 0.30, "Live React Intersection Canvas (FastAPI WebSocket UI)",
                font_name=FONT_BODY, font_size=13.5, color=DARK_BLUE, bold=True, align=PP_ALIGN.CENTER)

    # Bottom-Left: Sem 5 Real Evaluation Chart
    add_rect(s9, 0.65, 4.24, 6.45, 2.72, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
    add_image_fit(s9, ASSETS_DIR / "sem5_wait_comparison_glacier.png", 0.76, 4.30, 4.26, 2.58)
    add_textbox(s9, 5.10, 4.34, 1.90, 2.52,
                "Sem 5 Findings:\n-71.2% wait vs.\nFixed (Unequal)\n\n-6.68% wait &\n-10.8% loss vs.\nWebster (Surge)\n\n+45.4% static split\ntrade-off (Unequal)",
                font_name=FONT_BODY, font_size=13.5, color=TEXT_DARK, line_spacing=1.12)

    # Bottom-Right: Backend Execution + Hardware Pending Card
    add_rect(s9, 7.30, 4.24, 5.38, 2.72, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
    add_textbox(s9, 7.48, 4.32, 5.02, 0.34, "5-Agent Verification, MQTT & ESP32 Target",
                font_name=FONT_HEAD, font_size=16.5, bold=True, color=DARK_BLUE)
    be_tb = add_textbox(s9, 7.48, 4.66, 5.02, 1.24)
    add_rich_paragraphs(be_tb.text_frame, [
        [("Backend Tests: ", True, NAVY), ("87/87 pass (5.38 s); Stage B active.", False)],
        [("Frontend Build: ", True, NAVY), ("Vite clean; live Stage 5 safety UI.", False)],
        [("MQTT (SW): ", True, NAVY), ("Gated Cmd ID, timeouts & RTT logic.", False)],
    ], font_size=13.5, space_after=4, line_spacing=1.15, bullet_prefix="• ")
    add_rect(s9, 7.46, 6.06, 5.06, 0.78, fill=SIG_AMBER_BG, line=SIG_AMBER, line_pt=1.2, rounded=True)
    add_textbox(s9, 7.56, 6.10, 4.86, 0.70,
                "PHYSICAL HARDWARE STATUS: Wired ESP32 bench actuation, live hardware ACKs & physical RTT remain PENDING VALIDATION.",
                font_name=FONT_BODY, font_size=13, bold=True, color=SIG_AMBER_TEXT, anchor=MSO_ANCHOR.MIDDLE)

    # =======================================================================
    # SLIDE 10 — REVISED SYSTEM BLOCK DIAGRAM / ARCHITECTURE (5-AGENT)
    # =======================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s10)
    add_header(s10, 10, "End-to-End Five-Agent Control Architecture", "Revised System Block Diagram & Stage Progression", bg_color=ICE_WHITE)

    # TOP BAND: VERIFIED FIVE-AGENT LIVE ARCHITECTURE (STAGE B HARD GATE)
    add_rect(s10, 0.56, 1.30, 12.22, 3.22, fill=WHITE, line=PRIMARY_BLUE, line_pt=1.5, rounded=True)
    add_pill(s10, 0.74, 1.40, 6.40, 0.36, "LIVE FIVE-AGENT ARCHITECTURE (STAGE B HARD GATE ACTIVE)", fill=DARK_BLUE, text_color=WHITE, font_size=12.5)

    s5_blocks = [
        (0.74, "SUMO / TraCI\nTelemetry", "Stop-Line & Box\nCounts (1 Hz)", NAVY),
        (2.47, "Monitoring\nAgent (A1)", "Ingest & Internal\nLane Metrics", DARK_BLUE),
        (4.20, "Analysis\nAgent (A2)", "Severity &\nBottleneck", PRIMARY_BLUE),
        (5.93, "Opt. Agent\n(A3)", "Urgency Split &\nGLIDE Timing", PRIMARY_BLUE),
        (7.66, "Supervisor\nAgent (A4)", "Policy Bounds\n& Fairness", TEAL),
        (9.39, "Safety Gate\nAgent (A5)", "d_stop, Conf. Box\n& NOT_VERIF.", DEEP_TEAL),
        (11.12, "Signal Ctrl\nGating", "3s Y -> 2s Red\n& Anti-Freeze", RGBColor(0x0B, 0x4F, 0x6C)),
    ]
    for idx, (bx, btitle, bsub, bcol) in enumerate(s5_blocks):
        add_rect(s10, bx, 1.88, 1.50, 1.16, fill=bcol, rounded=True)
        add_textbox(s10, bx + 0.04, 1.92, 1.42, 0.50, btitle, font_name=FONT_HEAD, font_size=12.5,
                    bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s10, bx + 0.04, 2.46, 1.42, 0.52, bsub, font_name=FONT_BODY, font_size=11.5,
                    color=ICE_WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if idx < len(s5_blocks) - 1:
            add_arrow_connector(s10, bx + 1.51, 2.46, bx + 1.72, 2.46, color=DARK_BLUE, width_pt=1.8)

    add_rect(s10, 0.74, 3.44, 2.65, 0.88, fill=SOFT_ICE, line=PRIMARY_BLUE, line_pt=1.0, rounded=True)
    add_textbox(s10, 0.80, 3.48, 2.53, 0.80, "SUMO TraCI Actuation\nsetPhaseDuration [15–65 s]",
                font_name=FONT_BODY, font_size=12.8, bold=True, color=DARK_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(s10, 3.68, 3.44, 3.05, 0.88, fill=SOFT_ICE, line=PRIMARY_BLUE, line_pt=1.0, rounded=True)
    add_textbox(s10, 3.74, 3.48, 2.93, 0.80, "FastAPI + WebSockets\n& 5-Agent React Cockpit",
                font_name=FONT_BODY, font_size=12.8, bold=True, color=DARK_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(s10, 7.02, 3.44, 2.86, 0.88, fill=SOFT_ICE, line=PRIMARY_BLUE, line_pt=1.0, rounded=True)
    add_textbox(s10, 7.08, 3.48, 2.74, 0.80, "Gated Mosquitto MQTT\nCmd ID [Blocked if Unsafe]",
                font_name=FONT_BODY, font_size=12.8, bold=True, color=DARK_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(s10, 10.16, 3.44, 2.46, 0.88, fill=SIG_AMBER_BG, line=SIG_AMBER, line_pt=1.0, rounded=True)
    add_textbox(s10, 10.22, 3.48, 2.34, 0.80, "ESP32 HW Prototype\n[HW Pending • Week 18]",
                font_name=FONT_BODY, font_size=12.8, bold=True, color=SIG_AMBER_TEXT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Clean orthogonal bus line downward from Signal Ctrl (x=11.87) to FastAPI (x=5.20) & MQTT (x=8.45)
    add_rect(s10, 11.855, 3.05, 0.03, 0.21, fill=TEAL)
    add_rect(s10, 5.185, 3.24, 6.70, 0.03, fill=DARK_BLUE)
    add_arrow_connector(s10, 8.45, 3.25, 8.45, 3.43, color=DARK_BLUE, width_pt=1.8)
    add_arrow_connector(s10, 5.20, 3.25, 5.20, 3.43, color=DARK_BLUE, width_pt=1.8)
    add_arrow_connector(s10, 3.67, 3.88, 3.40, 3.88, color=PRIMARY_BLUE, width_pt=1.8)
    add_arrow_connector(s10, 1.49, 3.43, 1.49, 3.05, color=PRIMARY_BLUE, width_pt=1.8)
    add_arrow_connector(s10, 9.89, 3.88, 10.14, 3.88, color=SIG_AMBER, width_pt=1.8)

    # BOTTOM BAND: SEMESTER 6 EXTENSION FLOW
    add_rect(s10, 0.56, 4.68, 12.22, 2.26, fill=AQUA_WHITE, line=AQUA, line_pt=1.5, rounded=True)
    add_pill(s10, 0.74, 4.80, 7.10, 0.36, "SEMESTER 6 EXTENSION (MOD 1–2 BUILT • SAFETY STAGE A/B BUILT • W9–20 SCHED.)", fill=DEEP_TEAL, text_color=WHITE, font_size=12)

    s6_blocks = [
        (0.76, "Indian Traffic\n(Mod 1 | W1–W4)", "4-Lane & 6-Lane\n10 Vehicle Subtypes", DEEP_TEAL),
        (3.18, "TraCI Collector\n(1 Hz | W5–W6)", "6 Specialized\nMetric Collectors", TEAL),
        (5.60, "Data Audit &\nSafety Gate", "0 Missing/Dupes +\nStage B 87/87 Pass", TEAL),
        (8.02, "CSV Datasets\n(Mod 2 | Built)", "86,400 Approach +\n21,600 Intersection", AQUA),
        (10.44, "Vision, ML & HW\n(Sched. W9–W20)", "OpenCV/YOLO, ML\nQueue & ESP32 Eval", RGBColor(0x3B, 0x62, 0x89)),
    ]
    for idx, (bx, btitle, bsub, bcol) in enumerate(s6_blocks):
        add_rect(s10, bx, 5.32, 2.12, 1.38, fill=bcol, rounded=True)
        add_textbox(s10, bx + 0.08, 5.38, 1.96, 0.50, btitle, font_name=FONT_HEAD, font_size=13,
                    bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s10, bx + 0.08, 5.98, 1.96, 0.62, bsub, font_name=FONT_BODY, font_size=13,
                    color=AQUA_WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if idx < len(s6_blocks) - 1:
            add_arrow_connector(s10, bx + 2.13, 6.01, bx + 2.41, 6.01, color=DEEP_TEAL, width_pt=2.2)

    # =======================================================================
    # SLIDE 11 — HARDWARE AND SOFTWARE REQUIREMENTS
    # =======================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s11)
    add_header(s11, 11, "System Stack & Environment", "Hardware and Software Requirements", bg_color=ICE_WHITE)

    add_rect(s11, 0.65, 1.34, 5.35, 5.56, fill=WHITE, line=LIGHT_BLUE, line_pt=1.2, rounded=True)
    add_rect(s11, 0.65, 1.34, 5.35, 0.50, fill=NAVY)
    add_textbox(s11, 0.85, 1.39, 4.95, 0.40, "HARDWARE REQUIREMENTS", font_name=FONT_HEAD,
                font_size=18.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    hw_rows = [
        ("Computer / Laptop", "SUMO, Python, React UI & datasets", "Active Host", TEAL),
        ("Webcam (Optional W9)", "Live video test alongside footage", "Sched. W9", PRIMARY_BLUE),
        ("ESP32 Dev Board", "12-GPIO Wi-Fi microcontroller target", "Sched. W18", SIG_AMBER),
        ("12 Signal LEDs", "Red / Yellow / Green across 4 arms", "Sched. W18", SIG_AMBER),
        ("Jumper Wires & USB", "GPIO wiring & failsafe diagnostics", "Sched. W18", DARK_BLUE),
    ]
    for idx, (comp, role, st, scol) in enumerate(hw_rows):
        y = 1.96 + idx * 0.86
        add_rect(s11, 0.82, y, 5.01, 0.76, fill=SOFT_ICE, line=LIGHT_BLUE, line_pt=0.8, rounded=True)
        add_textbox(s11, 0.96, y + 0.06, 3.35, 0.30, comp, font_name=FONT_HEAD, font_size=16.5, bold=True, color=NAVY)
        add_textbox(s11, 0.96, y + 0.38, 3.35, 0.30, role, font_name=FONT_BODY, font_size=13.5, color=TEXT_DARK)
        add_pill(s11, 4.38, y + 0.19, 1.32, 0.38, st, fill=scol, text_color=WHITE, font_size=12.5)

    add_textbox(s11, 0.82, 6.28, 5.01, 0.50,
                "Note: Physical ESP32 LEDs, ACKs & failsafe tests are scheduled for Week 18 (Apr 2027).",
                font_name=FONT_BODY, font_size=13.5, italic=True, color=SIG_AMBER_TEXT, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(s11, 6.25, 1.34, 6.43, 5.56, fill=WHITE, line=LIGHT_BLUE, line_pt=1.2, rounded=True)
    add_rect(s11, 6.25, 1.34, 6.43, 0.50, fill=TEAL)
    add_textbox(s11, 6.45, 1.39, 6.03, 0.40, "SOFTWARE & LIBRARIES", font_name=FONT_HEAD,
                font_size=18.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    sw_groups = [
        ("OPERATING SYSTEM", "Windows 11", "Host workstation environment for simulation, APIs & UI."),
        ("TRAFFIC SIMULATION", "SUMO 1.27.1 + TraCI", "Microscopic road networks, netconvert, duarouter & TraCI."),
        ("BACKEND & UI", "Python, FastAPI,\nReact & JavaScript", "Multi-agent REST/WebSocket server & Camera/SUMO UI."),
        ("IOT MESSAGING", "MQTT / Mosquitto", "Local :1883 broker for QoS 1 commands, ACKs & heartbeats."),
        ("DATA, VISION & ML", "Pandas/NumPy (Built)\nYOLO/OpenCV (W9–17)", "CSVs ready; Vision & ML scheduled W9–W17."),
    ]
    for idx, (cat, stack, desc) in enumerate(sw_groups):
        y = 1.96 + idx * 0.96
        add_rect(s11, 6.42, y, 6.09, 0.86, fill=AQUA_WHITE if idx % 2 == 1 else SOFT_ICE, line=LIGHT_BLUE, line_pt=0.8, rounded=True)
        add_textbox(s11, 6.56, y + 0.05, 2.40, 0.24, cat, font_name=FONT_HEAD, font_size=12, bold=True, color=TEAL)
        add_textbox(s11, 6.56, y + 0.30, 2.48, 0.52, stack, font_name=FONT_HEAD, font_size=14, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s11, 9.08, y + 0.08, 3.30, 0.70, desc, font_name=FONT_BODY, font_size=14, color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE)

    # =======================================================================
    # SLIDE 12 — SEMESTER 6 EXTENSION: TWO MODULES
    # =======================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s12)
    add_header(s12, 12, "Semester 6 Core Expansion", "Semester 6 Extension: Modules 1 and 2", accent_color=AQUA, bg_color=ICE_WHITE)

    # Left: Module 1
    add_rect(s12, 0.65, 1.34, 5.88, 5.56, fill=WHITE, line=PRIMARY_BLUE, line_pt=1.5, rounded=True)
    add_rect(s12, 0.65, 1.34, 5.88, 0.60, fill=DARK_BLUE)
    add_textbox(s12, 0.84, 1.39, 3.60, 0.50, "MODULE 1: INDIAN TRAFFIC", font_name=FONT_HEAD,
                font_size=17.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_pill(s12, 4.54, 1.46, 1.82, 0.36, "SIM VALIDATED", fill=BRIGHT_AQUA, text_color=NAVY, font_size=12.5)

    m1_tb = add_textbox(s12, 0.86, 2.12, 5.46, 3.86)
    add_rich_paragraphs(m1_tb.text_frame, [
        [("Layouts: ", True, DARK_BLUE), ("4-lane (2+2) & 6-lane (3+3) left-hand drive with crosswalks.", False)],
        [("10 Vehicle Classes: ", True, DARK_BLUE), ("2W, Scooters, Autos, Cars, SUVs, Buses, Trucks & Emergency.", False)],
        [("3 Demand Peaks: ", True, DARK_BLUE), ("Morning, Normal Urban & Evening via SUMO + TraCI.", False)],
        [("Goal: ", True, TEAL), ("Realistic mixed-fleet testbed for Sem 6 AI control.", False)],
    ], font_size=18, space_after=12, line_spacing=1.18)
    add_rect(s12, 0.85, 6.14, 5.48, 0.60, fill=SOFT_ICE, line=LIGHT_BLUE, line_pt=0.8, rounded=True)
    add_textbox(s12, 0.98, 6.18, 5.22, 0.52,
                "Scope: 10/10 SUMO checks pass; field calibration not claimed.",
                font_name=FONT_BODY, font_size=15, italic=True, color=TEXT_MUTED, anchor=MSO_ANCHOR.MIDDLE)

    # Right: Module 2
    add_rect(s12, 6.80, 1.34, 5.88, 5.56, fill=WHITE, line=AQUA, line_pt=1.5, rounded=True)
    add_rect(s12, 6.80, 1.34, 5.88, 0.60, fill=DEEP_TEAL)
    add_textbox(s12, 7.00, 1.39, 3.60, 0.50, "MODULE 2: DATA & DATASETS", font_name=FONT_HEAD,
                font_size=17.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_pill(s12, 10.68, 1.46, 1.82, 0.36, "SIM VALIDATED", fill=BRIGHT_AQUA, text_color=NAVY, font_size=12.5)

    m2_tb = add_textbox(s12, 7.02, 2.12, 5.46, 3.86)
    add_rich_paragraphs(m2_tb.text_frame, [
        [("1 Hz Extraction: ", True, DEEP_TEAL), ("Logs counts, classes, speed, wait, halts, queue & phase.", False)],
        [("Granularity: ", True, DEEP_TEAL), ("Per-approach (N/S/E/W) & non-double-counted totals.", False)],
        [("CSV Output: ", True, DEEP_TEAL), ("86,400 approach + 21,600 intersection records + 9 plots.", False)],
        [("Integrity: ", True, TEAL), ("Real measured SUMO logs only (no synthetic fills).", False)],
    ], font_size=18, space_after=12, line_spacing=1.18)
    add_rect(s12, 7.00, 6.14, 5.48, 0.60, fill=AQUA_WHITE, line=AQUA, line_pt=0.8, rounded=True)
    add_textbox(s12, 7.12, 6.18, 5.24, 0.52,
                "Audit: 9/9 tests pass; 0 missing values or duplicates.",
                font_name=FONT_BODY, font_size=15, italic=True, color=DEEP_TEAL, anchor=MSO_ANCHOR.MIDDLE)

    # =======================================================================
    # SLIDE 13 — WORK YET TO BE DONE / ROADMAP (ALIGNED TO BATCH 3 W1–W20)
    # =======================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s13)
    add_header(s13, 13, "Batch 3 Scope Accounting (Weeks 1–20)", "Project Status & Work Yet To Be Done", bg_color=ICE_WHITE)

    roadmap_items = [
        ("01", "W1–W2: 4/6-lane LHD & 10 Indian classes", "Completed", TEAL),
        ("02", "W3–W4: Peak/Normal scenarios finalized", "Completed", TEAL),
        ("03", "W5–W6: 1 Hz TraCI data-collection pipeline", "Completed", TEAL),
        ("04", "W7–W8: 6-scenario CSVs, audit & plots", "Completed*", TEAL),
        ("05", "W9–W10: OpenCV video & YOLO detection", "Sched. Feb", PRIMARY_BLUE),
        ("06", "W11–W12: ByteTrack IDs & N/S/E/W ROIs", "Sched. Feb", PRIMARY_BLUE),
        ("07", "W13–W14: Camera/SUMO & React source UI", "Sched. Mar", DARK_BLUE),
        ("08", "W15–W16: ML prediction & Analysis link", "Sched. Mar", DARK_BLUE),
        ("09", "W17–W18: E2E test & ESP32/MQTT failsafe", "Pending HW", SIG_AMBER),
        ("10", "W19–W20: Final eval, report, PPT & viva", "Sched. Apr", NAVY),
    ]
    for idx, (num, label, status, scol) in enumerate(roadmap_items):
        col_i = 0 if idx < 5 else 1
        row_i = idx if idx < 5 else idx - 5
        x = 0.65 + col_i * 6.15
        y = 1.40 + row_i * 1.02
        add_rect(s13, x, y, 5.88, 0.88, fill=WHITE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_textbox(s13, x + 0.14, y + 0.20, 0.45, 0.48, num, font_name=FONT_HEAD, font_size=18, bold=True, color=DARK_BLUE)
        add_textbox(s13, x + 0.62, y + 0.08, 3.36, 0.72, label, font_name=FONT_BODY, font_size=16.5,
                    color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.12)
        add_pill(s13, x + 4.04, y + 0.23, 1.70, 0.42, status, fill=scol, text_color=WHITE, font_size=13.5)

    add_textbox(s13, 0.65, 6.60, 12.03, 0.36,
                "*Modules 1–2 (W1–W8) pass automated checks; W9–W20 cover Vision, Integration, ML & ESP32 HW.",
                font_name=FONT_BODY, font_size=14, italic=True, color=TEXT_MUTED)

    # =======================================================================
    # SLIDE 14 — MONTH & WEEK-BY-WEEK PROJECT TIMELINE (COMPACT + LARGE TEXT)
    # =======================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s14)
    add_header(s14, 14, "Batch 3 Schedule (20 Weeks: 7 Dec 2026 – 24 Apr 2027)",
               "Month & Week-by-Week Project Timeline", accent_color=AQUA, bg_color=ICE_WHITE)

    # Horizontal progress bar connecting node 1 (1.73") to node 5 (11.61")
    add_rect(s14, 1.73, 1.54, 9.88, 0.07, fill=LIGHT_BLUE)
    add_rect(s14, 1.73, 1.54, 3.35, 0.07, fill=AQUA)

    batch3_months = [
        (
            "DEC 2026",
            "W1–W4 • 7 Dec–2 Jan",
            "Mod 1: Indian Sim",
            [
                ("W1:", "4/6-lane LHD nets"),
                ("W2:", "10 class routes"),
                ("W3:", "3 demand peaks"),
                ("W4:", "Finalize Mod 1"),
            ],
            "Completed • W1–W4",
            TEAL,
            True,
        ),
        (
            "JAN 2027",
            "W5–W8 • 4 Jan–30 Jan",
            "Mod 2: CSV Data",
            [
                ("W5:", "Schema & TraCI pipe"),
                ("W6:", "Count, wait & speed"),
                ("W7:", "6-scenario CSVs"),
                ("W8:", "Validate & visualize"),
            ],
            "Completed • W5–W8",
            TEAL,
            True,
        ),
        (
            "FEB 2027",
            "W9–W12 • 1–27 Feb",
            "OpenCV + YOLO",
            [
                ("W9:", "OpenCV video & cam"),
                ("W10:", "YOLO detection"),
                ("W11:", "ByteTrack & ROIs"),
                ("W12:", "Queue & halt est."),
            ],
            "Sched. • W9–W12",
            PRIMARY_BLUE,
            False,
        ),
        (
            "MAR 2027",
            "W13–W17 • 1 Mar–3 Apr",
            "Sync & ML Model",
            [
                ("W13:", "Camera + SUMO schema"),
                ("W14:", "React UI & toggle"),
                ("W15:", "Train ML predictor"),
                ("W16:", "Link ML to Analysis"),
                ("W17:", "5-agent E2E test"),
            ],
            "Sched. • W13–W17",
            DARK_BLUE,
            False,
        ),
        (
            "APR 2027",
            "W18–W20 • 5–24 Apr",
            "HW, Eval & Viva",
            [
                ("W18:", "ESP32 LEDs & failsafe"),
                ("W19:", "Full eval & proof"),
                ("W20:", "Report, PPT & viva"),
            ],
            "Sched. • W18–W20",
            NAVY,
            False,
        ),
    ]

    col_start = 0.56
    col_w = 2.34
    col_gap = 0.13
    for idx, (m_str, w_span, theme_lbl, weeks_list, status_txt, col, done_early) in enumerate(batch3_months):
        x = col_start + idx * (col_w + col_gap)
        cx = x + col_w / 2.0

        circ = s14.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.19), Inches(1.38), Inches(0.38), Inches(0.38))
        circ.fill.solid()
        circ.fill.fore_color.rgb = col
        circ.line.color.rgb = WHITE
        circ.line.width = Pt(1.8)
        circ.shadow.inherit = False
        tf_c = circ.text_frame
        tf_c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_c = tf_c.paragraphs[0]
        p_c.alignment = PP_ALIGN.CENTER
        r_c = p_c.add_run()
        r_c.text = str(idx + 1)
        r_c.font.name = FONT_HEAD
        r_c.font.size = Pt(13)
        r_c.font.bold = True
        r_c.font.color.rgb = WHITE

        add_rect(s14, x, 1.84, col_w, 4.74, fill=WHITE,
                 line=col if done_early else LIGHT_BLUE, line_pt=1.5 if done_early else 1.0, rounded=True)
        add_rect(s14, x, 1.84, col_w, 0.66, fill=col)
        add_textbox(s14, x + 0.06, 1.86, col_w - 0.12, 0.34, m_str,
                    font_name=FONT_HEAD, font_size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s14, x + 0.06, 2.20, col_w - 0.12, 0.26, w_span,
                    font_name=FONT_BODY, font_size=11.5, bold=False, color=PALE_AQUA if done_early else LIGHT_BLUE, align=PP_ALIGN.CENTER)

        add_rect(s14, x + 0.10, 2.56, col_w - 0.20, 0.32, fill=AQUA_WHITE if done_early else SOFT_ICE, rounded=True)
        add_textbox(s14, x + 0.12, 2.57, col_w - 0.24, 0.30, theme_lbl,
                    font_name=FONT_HEAD, font_size=13.0, bold=True,
                    color=DEEP_TEAL if done_early else col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        n_weeks = len(weeks_list)
        avail_h = 3.10
        row_gap = 0.06 if n_weeks >= 5 else (0.10 if n_weeks == 4 else 0.18)
        row_h = (avail_h - (n_weeks - 1) * row_gap) / n_weeks
        w_font = 13.0 if n_weeks == 5 else (13.8 if n_weeks == 4 else 14.8)

        for w_idx, (wk_hdr, wk_desc) in enumerate(weeks_list):
            ry = 2.94 + w_idx * (row_h + row_gap)
            add_rect(s14, x + 0.10, ry, col_w - 0.20, row_h,
                     fill=SOFT_ICE if w_idx % 2 == 0 else WHITE, line=LIGHT_BLUE, line_pt=0.75, rounded=True)
            tb_w = add_textbox(s14, x + 0.14, ry + 0.02, col_w - 0.28, row_h - 0.04, anchor=MSO_ANCHOR.MIDDLE)
            add_rich_paragraphs(
                tb_w.text_frame,
                [[(wk_hdr + " ", True, col), (wk_desc, False, TEXT_DARK)]],
                font_size=w_font,
                space_after=0,
                line_spacing=1.10,
                bullet_prefix="",
            )

        add_pill(s14, x + 0.12, 6.12, col_w - 0.24, 0.38, status_txt,
                 fill=col, text_color=WHITE, font_size=12.5)

    add_textbox(s14, 0.56, 6.66, 12.22, 0.36,
                "Batch 3 Project Timeline (20 Weeks: 7 Dec 2026 – 24 Apr 2027). W1–W8 completed early; W9–W20 execute Feb–Apr 2027.",
                font_name=FONT_BODY, font_size=13.5, italic=True, color=TEXT_MUTED)

    # =======================================================================
    # SLIDE 15 — OUTPUT OF TWO MODULES (PRACTICAL EVIDENCE)
    # =======================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s15)
    add_header(s15, 15, "Practical Experimental Evidence", "Output of Modules 1 and 2", accent_color=AQUA, bg_color=ICE_WHITE)

    # LEFT HALF: MODULE 1 SUMO GUI OUTPUTS
    add_rect(s15, 0.65, 1.32, 5.88, 5.60, fill=WHITE, line=PRIMARY_BLUE, line_pt=1.3, rounded=True)
    add_rect(s15, 0.65, 1.32, 5.88, 0.46, fill=DARK_BLUE)
    add_textbox(s15, 0.82, 1.35, 5.54, 0.40, "MODULE 1: INDIAN SUMO SIMULATION",
                font_name=FONT_HEAD, font_size=16.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    add_image_fit(s15, ASSETS_DIR / "mod1_4lane_morning_t805s.png", 0.82, 1.88, 2.70, 1.96, border_color=LIGHT_BLUE)
    add_image_fit(s15, ASSETS_DIR / "mod1_6lane_evening_t1195s.png", 3.66, 1.88, 2.70, 1.96, border_color=LIGHT_BLUE)
    add_textbox(s15, 0.82, 3.92, 2.70, 0.34, "4-Lane Morning Peak (805 s)",
                font_name=FONT_BODY, font_size=13.5, bold=True, color=DARK_BLUE, align=PP_ALIGN.CENTER)
    add_textbox(s15, 3.66, 3.92, 2.70, 0.34, "6-Lane Evening Peak (1195 s)",
                font_name=FONT_BODY, font_size=13.5, bold=True, color=TEAL, align=PP_ALIGN.CENTER)

    m1_ev_tb = add_textbox(s15, 0.85, 4.38, 5.48, 2.38)
    add_rich_paragraphs(m1_ev_tb.text_frame, [
        [("Left-Hand Driving & Crosswalks: ", True, NAVY), ("Verified SUMO geometry with zebra crossings.", False)],
        [("10 Vehicle Classes Active: ", True, NAVY), ("Visible motorcycles, scooters, autos, cars, buses, trucks & ambulance.", False)],
        [("Zero Collisions & Teleports: ", True, TEAL), ("All 6 3600 s runs passed with --collision.check-junctions true.", False)],
    ], font_size=15, space_after=8, line_spacing=1.15)

    # RIGHT HALF: MODULE 2 SAMPLE CSV RECORDS + VISUALIZATION
    add_rect(s15, 6.76, 1.32, 5.92, 5.60, fill=WHITE, line=AQUA, line_pt=1.3, rounded=True)
    add_rect(s15, 6.76, 1.32, 5.92, 0.46, fill=DEEP_TEAL)
    add_textbox(s15, 6.94, 1.35, 5.56, 0.40, "MODULE 2: CSV DATA & QUEUE CHART",
                font_name=FONT_HEAD, font_size=16.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    add_textbox(s15, 6.90, 1.84, 5.64, 0.28,
                "Sample CSV (6-Lane Evening, t=1500s | Units: km/h, m, veh/km)",
                font_name=FONT_BODY, font_size=12.5, bold=True, color=DEEP_TEAL)

    csv_rows = [
        ("Arm", "Total", "2W/Auto", "Car/Bus", "Speed", "Queue", "Density"),
        ("North", "30", "15 / 3", "9 / 3", "8.19", "114.8", "127.4"),
        ("South", "19", "7 / 5", "6 / 0", "12.92", "53.3", "80.7"),
        ("East", "27", "10 / 6", "8 / 0", "2.26", "88.3", "114.7"),
        ("West", "31", "18 / 5", "5 / 1", "12.85", "29.3", "131.6"),
    ]
    t2_shape = s15.shapes.add_table(len(csv_rows), 7, Inches(6.90), Inches(2.16), Inches(5.64), Inches(1.80))
    t2 = t2_shape.table
    col_w = [0.80, 0.58, 1.00, 0.86, 0.78, 0.80, 0.82]
    for ci, cw in enumerate(col_w):
        t2.columns[ci].width = Inches(cw)
    for r_idx, rvals in enumerate(csv_rows):
        for c_idx, val in enumerate(rvals):
            cell = t2.cell(r_idx, c_idx)
            if r_idx == 0:
                style_table_cell(cell, val, font_size=12.5, bold=True, color=WHITE, fill=NAVY, align=PP_ALIGN.CENTER)
                cell.margin_left = Inches(0.03)
                cell.margin_right = Inches(0.03)
            else:
                bg_c = AQUA_WHITE if r_idx % 2 == 1 else WHITE
                style_table_cell(cell, val, font_size=13.5, bold=(c_idx == 0), color=TEXT_DARK, fill=bg_c,
                                 align=PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER)

    add_image_fit(s15, ASSETS_DIR / "mod2_queue_summary_glacier.png", 6.90, 4.06, 5.64, 2.74)

    # =======================================================================
    # SLIDE 16 — REFERENCES (MAIN 7 VERIFIED REFERENCES, LARGE READABLE TEXT)
    # =======================================================================
    s16 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s16)
    add_header(s16, 16, "Verified Key Sources & Standards", "References", bg_color=ICE_WHITE)

    main_refs = [
        ("[1]", "M. Papageorgiou et al., \"Review of road traffic control strategies,\" Proc. IEEE, vol. 91, no. 12, pp. 2043–2067, Dec. 2003.", NAVY),
        ("[2]", "F. V. Webster, \"Traffic signal settings,\" Road Research Lab., London, U.K., Tech. Paper No. 39, 1958.", DARK_BLUE),
        ("[3]", "C. K. Keong, \"The GLIDE system — Singapore's urban traffic control system,\" Transport Reviews, vol. 13, pp. 295–305, 1993.", PRIMARY_BLUE),
        ("[4]", "A. L. C. Bazzan, \"Opportunities for multiagent systems and MARL in traffic control,\" AAMAS, vol. 18, pp. 342–375, 2009.", TEAL),
        ("[5]", "P. A. López et al., \"Microscopic traffic simulation using SUMO,\" Proc. IEEE ITSC, pp. 2575–2582, 2018.", TEAL),
        ("[6]", "A. Wegener et al., \"TraCI: Interface for coupling road traffic and network simulators,\" Proc. CNS '08, pp. 155–163, 2008.", DARK_BLUE),
        ("[7]", "R. Zitouni et al., \"IoT-based urban traffic-light control: Modelling & evaluation of MQTT,\" IEEE iThings, pp. 182–189, 2019.", NAVY),
    ]
    for idx, (num_lbl, citation_txt, badge_col) in enumerate(main_refs):
        y = 1.36 + idx * 0.79
        add_rect(s16, 0.65, y, 12.03, 0.68, fill=WHITE if idx % 2 == 0 else SOFT_ICE, line=LIGHT_BLUE, line_pt=1.0, rounded=True)
        add_pill(s16, 0.84, y + 0.14, 0.68, 0.40, num_lbl, fill=badge_col, text_color=WHITE, font_size=15)
        add_textbox(s16, 1.70, y + 0.04, 10.78, 0.60, citation_txt,
                    font_name=FONT_BODY, font_size=17, color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE)

    # =======================================================================
    # SLIDE 17 — THANK YOU / QUESTIONS
    # =======================================================================
    s17 = prs.slides.add_slide(blank_layout)
    add_fade_transition(s17)
    set_slide_bg(s17, NAVY)
    add_rect(s17, 0.0, 0.0, 13.333, 0.12, fill=BRIGHT_AQUA)
    add_rect(s17, 0.0, 7.38, 13.333, 0.12, fill=PRIMARY_BLUE)

    add_rect(s17, 9.15, 0.12, 4.183, 7.26, fill=RGBColor(0x0D, 0x2B, 0x5B))
    add_rect(s17, 9.12, 0.12, 0.04, 7.26, fill=AQUA)
    draw_intersection_vector(s17, cx=11.24, cy=3.75, scale=0.92)

    add_textbox(s17, 0.85, 1.15, 7.80, 0.42, "FINAL-YEAR PROJECT REVIEW",
                font_name=FONT_HEAD, font_size=16, bold=True, color=BRIGHT_AQUA)
    add_textbox(s17, 0.85, 1.65, 7.80, 1.15, "THANK YOU",
                font_name=FONT_HEAD, font_size=52, bold=True, color=WHITE)
    add_textbox(s17, 0.85, 2.86, 7.80, 0.62, "Questions & Discussion",
                font_name=FONT_HEAD, font_size=28, bold=True, color=LIGHT_BLUE)
    add_rect(s17, 0.85, 3.64, 2.50, 0.06, fill=AQUA)

    add_textbox(s17, 0.85, 3.96, 7.80, 0.90,
                "AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR\nINTELLIGENT TRAFFIC MANAGEMENT",
                font_name=FONT_HEAD, font_size=21, bold=True, color=WHITE, line_spacing=1.22)

    add_rect(s17, 0.85, 5.15, 7.60, 1.55, fill=RGBColor(0x0E, 0x33, 0x6A), line=BRIGHT_BLUE, line_pt=0.8, rounded=True)
    add_textbox(s17, 1.05, 5.26, 7.20, 1.32,
                "PSG Polytechnic College  •  Department of Computer Networking\n"
                "Team: Jeevaharan  •  Manikandan  •  Yogeshwaran  •  Krishnaa S  •  Logan Jerry J\n"
                "Project Guide: Ms. P. Abirami",
                font_name=FONT_BODY, font_size=16.5, color=PALE_AQUA, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.32)

    import sys
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUTPUT_PPTX
    if not out_path.is_absolute():
        out_path = BASE_DIR / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        prs.save(str(out_path))
    except PermissionError:
        fallback_path = out_path.with_name(out_path.stem + "_Updated.pptx")
        prs.save(str(fallback_path))
        print(f"WARNING: Target locked ({out_path.name}); saved updated deck -> {fallback_path}")
        return fallback_path
    print(f"Saved {len(prs.slides)} slides -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_deck()
