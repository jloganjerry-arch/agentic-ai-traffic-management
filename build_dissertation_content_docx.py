"""
Master Dissertation Body Word (.docx) Generator
Project: AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT
Department of Computer Networking, PSG Polytechnic College

Target: Report Content (Chapters 1 to 6, References, Appendix)
Requirements:
  - Separate document from Preliminaries (First 8 pages are NOT included)
  - Font: Times New Roman throughout
  - Color: Black (RGB 0,0,0) throughout
  - Page Numbers starting at 9 (matching TOC and 55-page dissertation layout)
  - High-resolution embedded diagrams, charts, and academic tables
"""

import os
import re
import html
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

import compile_pdf
import page_builders_ch1 as pb_c1
import page_builders_ch2 as pb_c2
import page_builders_ch3 as pb_c3
import page_builders_ch4 as pb_c4
import page_builders_ch5 as pb_c5
import page_builders_ch6_ref_app as pb_c6

PROJECT_DIR = r"c:\Traffic Project"
DOCX_OUTPUT = os.path.join(PROJECT_DIR, "Agentic_AI_Traffic_Management_Report_Content_Pages_9_to_55.docx")

# Color: Black (RGB 0, 0, 0)
COLOR_BLACK = RGBColor(0, 0, 0)
FONT_NAME = "Times New Roman"

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=80, bottom=80, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_borders(cell, top="000000", bottom="000000", left=None, right=None, sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    
    borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
    for b_name, b_val in borders.items():
        if b_val:
            node = OxmlElement(f'w:{b_name}')
            node.set(qn('w:val'), 'single')
            node.set(qn('w:sz'), sz)
            node.set(qn('w:space'), '0')
            node.set(qn('w:color'), b_val)
            tcBorders.append(node)
        else:
            node = OxmlElement(f'w:{b_name}')
            node.set(qn('w:val'), 'nil')
            tcBorders.append(node)
    tcPr.append(tcBorders)

def add_footer_page_number(run):
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), FONT_NAME)
    rFonts.set(qn('w:hAnsi'), FONT_NAME)
    rPr.append(rFonts)
    
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def parse_html_tokens(text):
    """
    Parses a string with HTML tags (b, i, sub, code, font, br) into formatted runs.
    Returns list of tuples: (clean_text, is_bold, is_italic, is_sub, is_code)
    """
    token_re = re.compile(r'(</?[a-zA-Z0-9_-]+(?:\s+[^>]*)?>)')
    tokens = token_re.split(text)
    runs = []
    bold_stack = 0
    italic_stack = 0
    sub_stack = 0
    code_stack = 0

    for token in tokens:
        if not token:
            continue
        lower_token = token.lower()
        if lower_token.startswith('<b') and not lower_token.startswith('<br'):
            if lower_token.startswith('</'):
                bold_stack = max(0, bold_stack - 1)
            else:
                bold_stack += 1
        elif lower_token.startswith('<i'):
            if lower_token.startswith('</'):
                italic_stack = max(0, italic_stack - 1)
            else:
                italic_stack += 1
        elif lower_token.startswith('<sub'):
            if lower_token.startswith('</'):
                sub_stack = max(0, sub_stack - 1)
            else:
                sub_stack += 1
        elif lower_token.startswith('<code'):
            if lower_token.startswith('</'):
                code_stack = max(0, code_stack - 1)
            else:
                code_stack += 1
        elif lower_token in ['<br>', '<br/>', '<br />']:
            runs.append(('\n', bold_stack > 0, italic_stack > 0, sub_stack > 0, code_stack > 0))
        elif lower_token.startswith('<font') or lower_token == '</font>':
            continue
        elif lower_token.startswith('<'):
            continue
        else:
            unescaped = html.unescape(token)
            runs.append((unescaped, bold_stack > 0, italic_stack > 0, sub_stack > 0, code_stack > 0))
    return runs

def add_styled_runs(p, text, base_size=10.5, force_bold=False, force_italic=False):
    runs_data = parse_html_tokens(text)
    for txt, b, i, sub, code in runs_data:
        r = p.add_run(txt)
        r.font.name = FONT_NAME
        r.font.size = Pt(base_size)
        r.font.color.rgb = COLOR_BLACK
        r.bold = force_bold or b
        r.italic = force_italic or i
        if sub:
            r.font.subscript = True
        
        # Enforce Times New Roman XML font elements
        rPr = r._r.get_or_add_rPr()
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:ascii'), FONT_NAME)
        rFonts.set(qn('w:hAnsi'), FONT_NAME)
        rFonts.set(qn('w:cs'), FONT_NAME)
        rPr.append(rFonts)

def generate_report_content_docx():
    print("Initializing Word Document for Report Content (Pages 9 to 55)...")
    doc = docx.Document()

    # Set document default style to Times New Roman, Black
    normal_style = doc.styles['Normal']
    normal_style.font.name = FONT_NAME
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = COLOR_BLACK
    rFonts_norm = OxmlElement('w:rFonts')
    rFonts_norm.set(qn('w:ascii'), FONT_NAME)
    rFonts_norm.set(qn('w:hAnsi'), FONT_NAME)
    rFonts_norm.set(qn('w:cs'), FONT_NAME)
    normal_style._element.get_or_add_rPr().append(rFonts_norm)

    for s_name in ['Header', 'Footer']:
        if s_name in doc.styles:
            s = doc.styles[s_name]
            s.font.name = FONT_NAME
            s.font.color.rgb = COLOR_BLACK
            s_rFonts = OxmlElement('w:rFonts')
            s_rFonts.set(qn('w:ascii'), FONT_NAME)
            s_rFonts.set(qn('w:hAnsi'), FONT_NAME)
            s_rFonts.set(qn('w:cs'), FONT_NAME)
            s._element.get_or_add_rPr().append(s_rFonts)

    # Configure A4 Page Margins (0.75 in = 54 pt)
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.75)
    sec.left_margin = Inches(0.75)
    sec.right_margin = Inches(0.75)

    # Set start page number to 9 (matches 55-page dissertation layout)
    sectPr = sec._sectPr
    pgNumType = OxmlElement('w:pgNumType')
    pgNumType.set(qn('w:start'), '9')
    sectPr.append(pgNumType)

    # Configure Running Header (Times New Roman, 8.5 pt, Black)
    header = sec.header
    h_p = header.paragraphs[0]
    h_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    h_p.paragraph_format.space_after = Pt(4)
    r_hdr = h_p.add_run("PSG Polytechnic College | Diploma in Computer Networking    Agentic AI Traffic Management")
    r_hdr.font.name = FONT_NAME
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.color.rgb = COLOR_BLACK
    r_hdr.italic = True
    rPr_hdr = r_hdr._r.get_or_add_rPr()
    rFonts_hdr = OxmlElement('w:rFonts')
    rFonts_hdr.set(qn('w:ascii'), FONT_NAME)
    rFonts_hdr.set(qn('w:hAnsi'), FONT_NAME)
    rFonts_hdr.set(qn('w:cs'), FONT_NAME)
    rPr_hdr.append(rFonts_hdr)

    # Configure Centered Footer Page Number (Times New Roman, 10 pt, Bold, Black)
    footer = sec.footer
    f_p = footer.paragraphs[0]
    f_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f_run = f_p.add_run()
    f_run.font.name = FONT_NAME
    f_run.font.size = Pt(10)
    f_run.font.color.rgb = COLOR_BLACK
    f_run.bold = True
    add_footer_page_number(f_run)

    # Load ReportLab styles for building page definitions
    styles = compile_pdf.get_styles()

    pages = {}
    for p in range(9, 15): pages[p] = getattr(pb_c1, f'build_page_{p}')(styles)
    for p in range(15, 23): pages[p] = getattr(pb_c2, f'build_page_{p}')(styles)
    for p in range(23, 34): pages[p] = getattr(pb_c3, f'build_page_{p}')(styles)
    for p in range(34, 45): pages[p] = getattr(pb_c4, f'build_page_{p}')(styles)
    for p in range(45, 52): pages[p] = getattr(pb_c5, f'build_page_{p}')(styles)
    pages[52] = getattr(pb_c6, 'build_page_52')(styles)
    pages[53] = getattr(pb_c6, 'build_page_53')(styles)
    pages[54] = getattr(pb_c6, 'build_page_54')(styles)
    pages[55] = getattr(pb_c6, 'build_page_55')(styles)

    print(f"Loaded all {len(pages)} pages from builders. Assembling document...")

    for p_num in range(9, 56):
        elems = pages[p_num]
        print(f"Processing Page {p_num} ({len(elems)} elements)...")

        for elem in elems:
            elem_type = type(elem).__name__

            if elem_type == 'Spacer':
                # Controlled by paragraph spacing
                continue

            elif elem_type == 'PageBreak':
                # Explicit page breaks between pages handled at page boundaries
                continue

            elif elem_type == 'Paragraph':
                s_name = getattr(elem.style, 'name', 'Body')
                raw_text = elem.text.strip()
                if not raw_text:
                    continue

                p = doc.add_paragraph()
                p.paragraph_format.line_spacing = 1.25

                if s_name == 'ChapterNum':
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(8)
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.keep_with_next = True
                    add_styled_runs(p, raw_text, base_size=14, force_bold=True)

                elif s_name == 'ChapterTitle':
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(10)
                    p.paragraph_format.keep_with_next = True
                    add_styled_runs(p, raw_text, base_size=13, force_bold=True)

                elif s_name == 'ChapterIntro':
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    p.paragraph_format.space_before = Pt(4)
                    p.paragraph_format.space_after = Pt(8)
                    p.paragraph_format.line_spacing = 1.25
                    add_styled_runs(p, raw_text, base_size=10, force_italic=True)

                elif s_name == 'SectionHead':
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_before = Pt(9)
                    p.paragraph_format.space_after = Pt(3)
                    p.paragraph_format.keep_with_next = True
                    add_styled_runs(p, raw_text, base_size=11.5, force_bold=True)

                elif s_name == 'SubSectionHead':
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_before = Pt(7)
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.keep_with_next = True
                    add_styled_runs(p, raw_text, base_size=10.5, force_bold=True)

                elif s_name in ['FigCap', 'TableCap']:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(4)
                    p.paragraph_format.space_after = Pt(6)
                    p.paragraph_format.keep_with_next = True
                    add_styled_runs(p, raw_text, base_size=9, force_bold=True)

                elif s_name == 'RefRow':
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(3)
                    p.paragraph_format.left_indent = Inches(0.35)
                    p.paragraph_format.first_line_indent = Inches(-0.35)
                    p.paragraph_format.line_spacing = 1.15
                    add_styled_runs(p, raw_text, base_size=9)

                elif s_name == 'CodeBlock':
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_before = Pt(3)
                    p.paragraph_format.space_after = Pt(5)
                    p.paragraph_format.line_spacing = 1.05
                    p.paragraph_format.left_indent = Inches(0.2)
                    add_styled_runs(p, raw_text, base_size=8)

                elif s_name == 'AckHeader':
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(6)
                    p.paragraph_format.space_after = Pt(4)
                    p.paragraph_format.keep_with_next = True
                    add_styled_runs(p, raw_text, base_size=11, force_bold=True)

                else:
                    # Standard Body / BodyBold
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(5)
                    p.paragraph_format.line_spacing = 1.25
                    is_b = (s_name == 'BodyBold')
                    add_styled_runs(p, raw_text, base_size=10, force_bold=is_b)

            elif elem_type == 'Image':
                img_path = getattr(elem, 'filename', None)
                if img_path and os.path.exists(img_path):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.paragraph_format.space_before = Pt(4)
                    p_img.paragraph_format.space_after = Pt(4)
                    p_img.paragraph_format.keep_with_next = True
                    
                    # Target display width: 5.6 inches fits comfortably within 6.77 in printable area
                    target_width = Inches(5.6)
                    r_img = p_img.add_run()
                    r_img.add_picture(img_path, width=target_width)

            elif elem_type == 'Table':
                grid_data = elem._cellvalues
                n_rows = len(grid_data)
                n_cols = len(grid_data[0]) if n_rows > 0 else 0

                if n_rows > 0 and n_cols > 0:
                    tbl = doc.add_table(rows=n_rows, cols=n_cols)
                    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                    
                    # Set table border properties
                    tblPr = tbl._tbl.tblPr
                    tblBorders = parse_xml(
                        f'<w:tblBorders {nsdecls("w")}>\n'
                        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
                        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
                        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
                        f'  <w:insideV w:val="none"/>\n'
                        f'  <w:left w:val="none"/>\n'
                        f'  <w:right w:val="none"/>\n'
                        f'</w:tblBorders>'
                    )
                    tblPr.append(tblBorders)

                    for r_idx, row in enumerate(grid_data):
                        is_header = (r_idx == 0)
                        tr = tbl.rows[r_idx]._tr
                        trPr = tr.get_or_add_trPr()
                        
                        if is_header:
                            # Repeat header on new page if table splits
                            tblHeader = OxmlElement('w:tblHeader')
                            trPr.append(tblHeader)

                        for c_idx, cell_elem in enumerate(row):
                            cell = tbl.rows[r_idx].cells[c_idx]
                            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                            
                            # Header shading vs data row shading
                            if is_header:
                                set_cell_background(cell, "F2F2F2")
                                set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
                            else:
                                if r_idx % 2 == 1:
                                    set_cell_background(cell, "FAFAFA")
                                else:
                                    set_cell_background(cell, "FFFFFF")
                                set_cell_margins(cell, top=60, bottom=60, left=100, right=100)

                            c_p = cell.paragraphs[0]
                            c_p.paragraph_format.line_spacing = 1.15
                            c_p.paragraph_format.space_before = Pt(0)
                            c_p.paragraph_format.space_after = Pt(0)
                            
                            c_style_name = getattr(cell_elem.style, 'name', '') if hasattr(cell_elem, 'style') else ''
                            if is_header or 'Head' in c_style_name or 'Center' in c_style_name:
                                c_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            else:
                                c_p.alignment = WD_ALIGN_PARAGRAPH.LEFT

                            c_text = cell_elem.text if hasattr(cell_elem, 'text') else str(cell_elem)
                            add_styled_runs(c_p, c_text, base_size=8, force_bold=is_header)

                    # Spacing after table
                    p_post = doc.add_paragraph()
                    p_post.paragraph_format.space_before = Pt(0)
                    p_post.paragraph_format.space_after = Pt(4)

        # Add page break at the end of each page, EXCEPT the final page (Page 55)
        if p_num < 55:
            doc.add_page_break()

    # Save Word documents
    DOCX_OUTPUT_SHORT = os.path.join(PROJECT_DIR, "Report_Content_Pages_9_to_55.docx")
    doc.save(DOCX_OUTPUT)
    doc.save(DOCX_OUTPUT_SHORT)
    print(f"\n=======================================================")
    print(f"Word Document Successfully Generated at:")
    print(f"1. {DOCX_OUTPUT}")
    print(f"2. {DOCX_OUTPUT_SHORT}")
    print(f"=======================================================\n")

if __name__ == '__main__':
    generate_report_content_docx()
