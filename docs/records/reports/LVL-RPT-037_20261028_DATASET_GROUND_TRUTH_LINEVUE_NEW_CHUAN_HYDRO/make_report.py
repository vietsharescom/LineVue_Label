"""LVL-RPT-037: xuat Word tu README (dung bo chuyen md cua RPT-036 make_report.py).  python make_report.py v0.1"""
import importlib.util
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location(
    "rpt036_make", HERE.parent / "LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN" / "make_report.py")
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
M.md(doc, HERE / "README.md")
out = HERE / f"LVL-RPT-037_DATASET_GROUND_TRUTH_LINEVUE_NEW_{ver}.docx"
doc.save(out)
print("ghi", out)
