"""Exports Final_Project_Review_Presentation.pptx to PDF and 17 slide PNG previews via PowerPoint COM."""

import os
import sys
from pathlib import Path
import win32com.client

BASE_DIR = Path(r"C:\Traffic Project\research_paper\project_review_presentation")
PPTX_PATH = sys.argv[1] if len(sys.argv) > 1 else str(BASE_DIR / "Final_Project_Review_Presentation.pptx")
PDF_PATH = sys.argv[2] if len(sys.argv) > 2 else str(BASE_DIR / "Final_Project_Review_Presentation.pdf")
PREVIEW_DIR = BASE_DIR / "slide_previews"
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def export_all():
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    pre_open = int(ppt.Presentations.Count)
    ppt.Visible = 1
    try:
        pres = ppt.Presentations.Open(PPTX_PATH, True, False, False)
        # 32 = ppSaveAsPDF
        try:
            pres.SaveAs(PDF_PATH, 32)
        except Exception:
            alt_pdf = str(Path(PDF_PATH).with_name(Path(PDF_PATH).stem + "_Updated.pdf"))
            pres.SaveAs(alt_pdf, 32)
            print(f"Target PDF locked; exported -> {alt_pdf}")
        for idx in range(1, pres.Slides.Count + 1):
            out_png = str(PREVIEW_DIR / f"slide_{idx:02d}.png")
            pres.Slides(idx).Export(out_png, "PNG", 1600, 900)
        count = pres.Slides.Count
        pres.Close()
        print(f"Exported PDF and {count} PNG previews successfully.")
    finally:
        if pre_open == 0:
            ppt.Quit()


if __name__ == "__main__":
    export_all()
