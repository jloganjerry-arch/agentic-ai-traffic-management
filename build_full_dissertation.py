"""
Master Dissertation Generator for PSG Polytechnic College
Department of Computer Networking

Project: AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT
Team:
  - JEEVAHARAN K (24DC17)
  - MANIKANDAN D (24DC27)
  - YOGESHWARAN P (24DC52)
  - KRISHNAA SUBRAMANI (25CH08)
  - LOGAN JERRY J (25CH09)
Guide: Ms. P. ABIRAMI, Lecturer
HOD: Mrs. S. BRINDHA
Principal: Dr. B. GIRIRAJ
Target Page Count: EXACTLY 55 PAGES
"""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, PageBreak, Spacer, Table, TableStyle, Image, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas
import docx
from docx.shared import Inches as DocxInches, Pt as DocxPt, RGBColor as DocxRGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

PROJECT_DIR = r"c:\Traffic Project"
ASSETS_DIR = os.path.join(PROJECT_DIR, "report_assets")
PDF_OUTPUT = os.path.join(PROJECT_DIR, "PSG_Project_Dissertation_Agentic_AI_Traffic_Management.pdf")
DOCX_OUTPUT = os.path.join(PROJECT_DIR, "PSG_Project_Dissertation_Agentic_AI_Traffic_Management.docx")

LOGO_PATH = os.path.join(ASSETS_DIR, "psg_logo.png")

# Page Dimensions (A4)
PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 54  # 0.75 in / 54 pt margins for academic dissertation
USABLE_WIDTH = PAGE_WIDTH - 2 * MARGIN
USABLE_HEIGHT = PAGE_HEIGHT - 2 * MARGIN

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to calculate total page count and draw
    centered bottom Arabic page numbers as mandated by PSGPTC guidelines.
    Cover page (page 1) has suppressed page numbers.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            # Cover page (Page 1) has no footer page number
            if self._pageNumber > 1:
                self.setFont("Helvetica", 10)
                page_str = str(self._pageNumber)
                self.drawCentredString(PAGE_WIDTH / 2.0, 32, page_str)
                # Running thin header line for chapters
                if self._pageNumber >= 9 and self._pageNumber <= 53:
                    self.setStrokeColor(colors.HexColor("#CBD5E1"))
                    self.setLineWidth(0.5)
                    self.line(MARGIN, PAGE_HEIGHT - 42, PAGE_WIDTH - MARGIN, PAGE_HEIGHT - 42)
                    self.setFont("Helvetica", 8)
                    self.setFillColor(colors.HexColor("#64748B"))
                    self.drawString(MARGIN, PAGE_HEIGHT - 38, "PSG Polytechnic College | Diploma in Computer Networking")
                    self.drawRightString(PAGE_WIDTH - MARGIN, PAGE_HEIGHT - 38, "Agentic AI Traffic Management")
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

print("NumberedCanvas initialized successfully.")
