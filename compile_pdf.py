"""
Master PDF Compiler for PSG Polytechnic College Dissertation
Project: AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT
Exact Target: 55 Pages
"""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, PageBreak, Spacer, Table, TableStyle, Image
)
from reportlab.pdfgen import canvas

import dissertation_content as dc
import page_builders_prelims as pb_pre
import page_builders_ch1 as pb_c1
import page_builders_ch2 as pb_c2
import page_builders_ch3 as pb_c3
import page_builders_ch4 as pb_c4
import page_builders_ch5 as pb_c5
import page_builders_ch6_ref_app as pb_c6

PROJECT_DIR = r"c:\Traffic Project"
ASSETS_DIR = os.path.join(PROJECT_DIR, "report_assets")
PDF_OUTPUT = os.path.join(PROJECT_DIR, "PSG_Project_Dissertation_Agentic_AI_Traffic_Management.pdf")
LOGO_PATH = os.path.join(ASSETS_DIR, "psg_logo.png")

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 54  # 0.75 in / 54 pt margins
USABLE_WIDTH = PAGE_WIDTH - 2 * MARGIN
USABLE_HEIGHT = PAGE_HEIGHT - 2 * MARGIN

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        print(f"Total Pages Processed by Canvas: {num_pages}")
        for state in self._saved_page_states:
            self.__dict__.update(state)
            # Cover page (Page 1) has no footer page number
            if self._pageNumber > 1:
                self.setFont("Helvetica", 10)
                page_str = str(self._pageNumber)
                self.drawCentredString(PAGE_WIDTH / 2.0, 30, page_str)
                # Running header on Chapter pages 9 through 53
                if 9 <= self._pageNumber <= 53:
                    self.setStrokeColor(colors.HexColor("#94A3B8"))
                    self.setLineWidth(0.5)
                    self.line(MARGIN, PAGE_HEIGHT - 38, PAGE_WIDTH - MARGIN, PAGE_HEIGHT - 38)
                    self.setFont("Helvetica", 8)
                    self.setFillColor(colors.HexColor("#475569"))
                    self.drawString(MARGIN, PAGE_HEIGHT - 34, "PSG Polytechnic College | Diploma in Computer Networking")
                    self.drawRightString(PAGE_WIDTH - MARGIN, PAGE_HEIGHT - 34, "Agentic AI Traffic Management")
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

def get_styles():
    base = getSampleStyleSheet()
    styles = {
        'CoverTitle': ParagraphStyle('CoverTitle', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=14, leading=18, alignment=1, textColor=colors.HexColor('#0F172A')),
        'CoverSub': ParagraphStyle('CoverSub', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=13.5, alignment=1, textColor=colors.HexColor('#1E40AF')),
        'CoverBody': ParagraphStyle('CoverBody', parent=base['Normal'], fontName='Helvetica', fontSize=9, leading=12.5, alignment=1, textColor=colors.HexColor('#1E293B')),
        'CoverBold': ParagraphStyle('CoverBold', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=9.5, leading=13, alignment=1, textColor=colors.HexColor('#0F172A')),
        
        'CertHeader': ParagraphStyle('CertHeader', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=11.5, leading=15, alignment=1, textColor=colors.HexColor('#0F172A')),
        'CertSub': ParagraphStyle('CertSub', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=13.5, alignment=1, textColor=colors.HexColor('#1E3A8A')),
        'CertTitle': ParagraphStyle('CertTitle', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=11.5, leading=15, alignment=1, textColor=colors.HexColor('#B91C1C')),
        'CertBody': ParagraphStyle('CertBody', parent=base['Normal'], fontName='Times-Roman', fontSize=10, leading=15.5, alignment=4, textColor=colors.HexColor('#1E293B')),
        
        'AckHeader': ParagraphStyle('AckHeader', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=12.5, leading=16, alignment=1, textColor=colors.HexColor('#0F172A')),
        'AckBody': ParagraphStyle('AckBody', parent=base['Normal'], fontName='Times-Roman', fontSize=9.5, leading=14, alignment=4, textColor=colors.HexColor('#1E293B')),
        
        'SynHeader': ParagraphStyle('SynHeader', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=12.5, leading=16, alignment=1, textColor=colors.HexColor('#0F172A')),
        'SynBody': ParagraphStyle('SynBody', parent=base['Normal'], fontName='Times-Roman', fontSize=9.2, leading=13.5, alignment=4, textColor=colors.HexColor('#1E293B')),
        
        'TOCHeader': ParagraphStyle('TOCHeader', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=12.5, leading=16, alignment=1, textColor=colors.HexColor('#0F172A')),
        'TOCRow': ParagraphStyle('TOCRow', parent=base['Normal'], fontName='Helvetica', fontSize=8.5, leading=11.5, textColor=colors.HexColor('#1E293B')),
        'TOCRowBold': ParagraphStyle('TOCRowBold', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=8.8, leading=12, textColor=colors.HexColor('#0F172A')),
        
        'ChapterNum': ParagraphStyle('ChapterNum', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=12, leading=15, alignment=1, textColor=colors.HexColor('#1E40AF')),
        'ChapterTitle': ParagraphStyle('ChapterTitle', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=12, leading=15, alignment=1, textColor=colors.HexColor('#0F172A')),
        'ChapterIntro': ParagraphStyle('ChapterIntro', parent=base['Normal'], fontName='Times-Italic', fontSize=9, leading=13.5, alignment=4, textColor=colors.HexColor('#334155')),
        
        'SectionHead': ParagraphStyle('SectionHead', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=13, alignment=0, textColor=colors.HexColor('#0F172A')),
        'SubSectionHead': ParagraphStyle('SubSectionHead', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=9, leading=12, alignment=0, textColor=colors.HexColor('#1E293B')),
        'Body': ParagraphStyle('Body', parent=base['Normal'], fontName='Times-Roman', fontSize=9, leading=13.5, alignment=4, textColor=colors.HexColor('#0F172A')),
        'BodyBold': ParagraphStyle('BodyBold', parent=base['Normal'], fontName='Times-Bold', fontSize=9, leading=13.5, alignment=4, textColor=colors.HexColor('#0F172A')),
        
        'FigCap': ParagraphStyle('FigCap', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=8, leading=10.5, alignment=1, textColor=colors.HexColor('#1E293B')),
        'TableCap': ParagraphStyle('TableCap', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=8, leading=10.5, alignment=1, textColor=colors.HexColor('#1E293B')),
        
        'TableHead': ParagraphStyle('TableHead', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=7.5, leading=9.5, alignment=1, textColor=colors.HexColor('#FFFFFF')),
        'TableCell': ParagraphStyle('TableCell', parent=base['Normal'], fontName='Helvetica', fontSize=7.5, leading=9.5, alignment=0, textColor=colors.HexColor('#1E293B')),
        'TableCellCenter': ParagraphStyle('TableCellCenter', parent=base['Normal'], fontName='Helvetica', fontSize=7.5, leading=9.5, alignment=1, textColor=colors.HexColor('#1E293B')),
        'TableCellBold': ParagraphStyle('TableCellBold', parent=base['Normal'], fontName='Helvetica-Bold', fontSize=7.5, leading=9.5, alignment=0, textColor=colors.HexColor('#0F172A')),
        
        'RefRow': ParagraphStyle('RefRow', parent=base['Normal'], fontName='Times-Roman', fontSize=8, leading=11.2, alignment=4, textColor=colors.HexColor('#1E293B')),
        'CodeBlock': ParagraphStyle('CodeBlock', parent=base['Normal'], fontName='Courier', fontSize=6.8, leading=8.5, alignment=0, textColor=colors.HexColor('#0F172A'))
    }
    return styles

def compile_full_pdf():
    print("Compiling 55-Page Dissertation PDF...")
    doc = SimpleDocTemplate(
        PDF_OUTPUT,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN
    )
    
    styles = get_styles()
    story = []
    
    # -------------------------------------------------------------
    # PRELIMINARY PAGES (Pages 1 to 8)
    # -------------------------------------------------------------
    story.extend(pb_pre.build_page_1(styles))
    story.extend(pb_pre.build_page_2(styles))
    story.extend(pb_pre.build_page_3(styles))
    story.extend(pb_pre.build_page_4(styles))
    story.extend(pb_pre.build_page_5(styles))
    story.extend(pb_pre.build_page_6(styles))
    story.extend(pb_pre.build_page_7(styles))
    story.extend(pb_pre.build_page_8(styles))
    
    # -------------------------------------------------------------
    # CHAPTER 1: INTRODUCTION (Pages 9 to 14 - 6 Pages)
    # -------------------------------------------------------------
    story.extend(pb_c1.build_page_9(styles))
    story.extend(pb_c1.build_page_10(styles))
    story.extend(pb_c1.build_page_11(styles))
    story.extend(pb_c1.build_page_12(styles))
    story.extend(pb_c1.build_page_13(styles))
    story.extend(pb_c1.build_page_14(styles))
    
    # -------------------------------------------------------------
    # CHAPTER 2: LITERATURE REVIEW (Pages 15 to 22 - 8 Pages)
    # -------------------------------------------------------------
    story.extend(pb_c2.build_page_15(styles))
    story.extend(pb_c2.build_page_16(styles))
    story.extend(pb_c2.build_page_17(styles))
    story.extend(pb_c2.build_page_18(styles))
    story.extend(pb_c2.build_page_19(styles))
    story.extend(pb_c2.build_page_20(styles))
    story.extend(pb_c2.build_page_21(styles))
    story.extend(pb_c2.build_page_22(styles))
    
    # -------------------------------------------------------------
    # CHAPTER 3: SYSTEM ARCHITECTURE (Pages 23 to 33 - 11 Pages)
    # -------------------------------------------------------------
    story.extend(pb_c3.build_page_23(styles))
    story.extend(pb_c3.build_page_24(styles))
    story.extend(pb_c3.build_page_25(styles))
    story.extend(pb_c3.build_page_26(styles))
    story.extend(pb_c3.build_page_27(styles))
    story.extend(pb_c3.build_page_28(styles))
    story.extend(pb_c3.build_page_29(styles))
    story.extend(pb_c3.build_page_30(styles))
    story.extend(pb_c3.build_page_31(styles))
    story.extend(pb_c3.build_page_32(styles))
    story.extend(pb_c3.build_page_33(styles))
    
    # -------------------------------------------------------------
    # CHAPTER 4: IMPLEMENTATION (Pages 34 to 44 - 11 Pages)
    # -------------------------------------------------------------
    story.extend(pb_c4.build_page_34(styles))
    story.extend(pb_c4.build_page_35(styles))
    story.extend(pb_c4.build_page_36(styles))
    story.extend(pb_c4.build_page_37(styles))
    story.extend(pb_c4.build_page_38(styles))
    story.extend(pb_c4.build_page_39(styles))
    story.extend(pb_c4.build_page_40(styles))
    story.extend(pb_c4.build_page_41(styles))
    story.extend(pb_c4.build_page_42(styles))
    story.extend(pb_c4.build_page_43(styles))
    story.extend(pb_c4.build_page_44(styles))
    
    # -------------------------------------------------------------
    # CHAPTER 5: EXPERIMENTAL RESULTS (Pages 45 to 51 - 7 Pages)
    # -------------------------------------------------------------
    story.extend(pb_c5.build_page_45(styles))
    story.extend(pb_c5.build_page_46(styles))
    story.extend(pb_c5.build_page_47(styles))
    story.extend(pb_c5.build_page_48(styles))
    story.extend(pb_c5.build_page_49(styles))
    story.extend(pb_c5.build_page_50(styles))
    story.extend(pb_c5.build_page_51(styles))
    
    # -------------------------------------------------------------
    # CHAPTER 6: CONCLUSION AND FUTURE SCOPE (Pages 52 to 53 - 2 Pages)
    # -------------------------------------------------------------
    story.extend(pb_c6.build_page_52(styles))
    story.extend(pb_c6.build_page_53(styles))
    
    # -------------------------------------------------------------
    # REFERENCES / BIBLIOGRAPHY (Page 54 - 1 Page)
    # -------------------------------------------------------------
    story.extend(pb_c6.build_page_54(styles))
    
    # -------------------------------------------------------------
    # APPENDIX (Page 55 - 1 Page)
    # -------------------------------------------------------------
    story.extend(pb_c6.build_page_55(styles))
    
    # Build Document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {PDF_OUTPUT}")

if __name__ == '__main__':
    compile_full_pdf()
