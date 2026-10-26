"""LVL-RPT-032: bao cao Word tu README (tieng Viet) — dung lai bo chuyen Markdown -> Word cua LVL-RPT-019 (ham md).
  python docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/make_report.py --ver v0.1"""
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
    st.font.name, st.font.size = "Arial", Pt(9)
    for s in doc.sections:                      # bang 7 cot -> trang ngang
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = s.page_height, s.page_width
        s.left_margin = s.right_margin = Cm(1.5)
    R.md(doc, HERE / "README.md")
    out = HERE / f"LVL-RPT-032_BAO_CAO_THU_NGHIEM_VONG2_{ver}.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    print("ghi", build(ap.parse_args().ver))
