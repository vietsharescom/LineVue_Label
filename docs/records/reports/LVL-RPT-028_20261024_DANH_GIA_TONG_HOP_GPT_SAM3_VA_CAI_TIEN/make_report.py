"""LVL-RPT-028: bao cao Word tu README (tieng Viet) — co bang, hinh (AIMS §13.1 E7 / E8).
  python docs/records/reports/LVL-RPT-028_20261024_DANH_GIA_TONG_HOP_GPT_SAM3_VA_CAI_TIEN/make_report.py --ver v0.1
Dung lai bo chuyen Markdown -> Word cua LVL-RPT-019 (ham md), nhu EXP-046 / EXP-048."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
_p = next((ROOT / "docs/records/reports").glob("LVL-RPT-019_*")) / "make_report.py"
_s = importlib.util.spec_from_file_location("rpt019_make", _p)
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)


def build(ver):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    for s in doc.sections:                                      # ngang: bang nhieu cot de doc
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = s.page_height, s.page_width
        s.left_margin = s.right_margin = Cm(1.5)
    R.md(doc, HERE / "README.md")
    _style_tables(doc)
    out = HERE / f"LVL-RPT-028_DANH_GIA_TONG_HOP_{ver}.docx"
    doc.save(out)
    return out


def _style_tables(doc):
    """Bang de theo doi (Andy #1602): to nen + dam dong tieu de; bang 2 cot -> cot dau hep (25 %)."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm
    usable = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
    for t in doc.tables:
        for c in t.rows[0].cells:
            pr = c._tc.get_or_add_tcPr()
            sh = OxmlElement("w:shd")
            sh.set(qn("w:val"), "clear")
            sh.set(qn("w:color"), "auto")
            sh.set(qn("w:fill"), "D9E2F3")
            pr.append(sh)
            for p in c.paragraphs:
                for r in p.runs:
                    r.bold = True
        if len(t.columns) == 2:
            t.autofit = False
            for row in t.rows:
                row.cells[0].width = int(usable * 0.25)
                row.cells[1].width = int(usable * 0.75)
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.space_after = Cm(0.05)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    print("ghi", build(ap.parse_args().ver))
