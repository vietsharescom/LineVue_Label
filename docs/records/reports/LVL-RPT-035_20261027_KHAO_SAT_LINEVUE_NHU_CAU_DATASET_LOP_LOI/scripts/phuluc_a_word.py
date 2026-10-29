"""Xuat Word rieng Phu luc A (Class Card v1.6 DRAFT) bang bo chuyen md cua RPT-035 make_report.py."""
import importlib.util, sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

D = next(Path('D:/LineVue_Label/docs/records/reports').glob('LVL-RPT-035_*'))
s = importlib.util.spec_from_file_location('m', D / 'make_report.py')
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
    sec.top_margin = sec.bottom_margin = Cm(1.5)
    fp = sec.footer.paragraphs[0]
    fp.text = f'LVL-RPT-035 Phụ lục A — Class Card v1.6 DRAFT ({ver}) — chờ Andy duyệt'
    fp.runs[0].font.size = Pt(8)
M.md(doc, D / 'PHU_LUC_A_CLASS_CARD_v1.6_DRAFT.md')
out = D / f'PHU_LUC_A_CLASS_CARD_v1.6_DRAFT_{ver}.docx'
doc.save(out)
print('ghi', out)
