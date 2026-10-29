"""Xuat Word LVL-CONS-051 (bo chuyen md cua RPT-036 make_report.py). Word KHONG dat trong consultations/ (check_docs: sai mau ten)
-> runs/LVL-CONS-051/ (ngoai git).  python .../scripts/cons051_word.py v0.1"""
import importlib.util
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[3]
s = importlib.util.spec_from_file_location("rpt036_make", HERE / "make_report.py")
M = importlib.util.module_from_spec(s)
s.loader.exec_module(M)
ver = sys.argv[1]
doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Arial", Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
for name in ("Heading 1", "Heading 2", "Heading 3", "Title"):
    doc.styles[name].font.name = "Arial"
    doc.styles[name].font.color.rgb = RGBColor.from_string("1F4E79")
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Cm(1.6)
src = next((ROOT / "docs/records/consultations").glob("LVL-CONS-051_*.md"))
M.md(doc, src)
out = ROOT / "runs" / "LVL-CONS-051" / f"LVL-CONS-051_LINEVUE_NEW_REQUEST_{ver}.docx"
out.parent.mkdir(parents=True, exist_ok=True)
doc.save(out)
print("ghi", out)
