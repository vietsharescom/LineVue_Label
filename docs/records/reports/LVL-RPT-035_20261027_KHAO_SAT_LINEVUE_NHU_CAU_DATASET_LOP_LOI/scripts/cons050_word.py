"""Xuat Word CONS-050 (ca tep) bang bo chuyen md cua RPT-035 make_report.py (chu dam, to tieu de bang, do rong cot)."""
import importlib.util, sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path('D:/LineVue_Label')
p = next((ROOT / 'docs/records/reports').glob('LVL-RPT-035_*')) / 'make_report.py'
s = importlib.util.spec_from_file_location('rpt035_make', p)
M = importlib.util.module_from_spec(s)
s.loader.exec_module(M)
ver = sys.argv[1]
doc = Document()
st = doc.styles['Normal']
st.font.name, st.font.size = 'Arial', Pt(10)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
for name in ('Heading 1', 'Heading 2', 'Heading 3', 'Title'):
    doc.styles[name].font.name = 'Arial'
    doc.styles[name].font.color.rgb = RGBColor.from_string('1F4E79')
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Cm(1.6)
src = next((ROOT / 'docs/records/consultations').glob('LVL-CONS-050_*.md'))
M.md(doc, src)
out = ROOT / 'docs/records/consultations' / f'LVL-CONS-050_GIAI_DOAN_MOI_LINEVUE_DATASET_LOP_{ver}.docx'
doc.save(out)
print('ghi', out)
