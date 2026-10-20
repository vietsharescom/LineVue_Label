"""LVL-RPT-020: bao cao Word tu README (tieng Viet).
  python docs/records/reports/LVL-RPT-020_20261019_FID008_PIPELINE_STAGE1_CVAT/make_report.py --ver v0.1
Dung lai bo chuyen Markdown -> Word cua LVL-RPT-019 (ham md)."""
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
    from docx.shared import Cm, Pt
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)
    R.md(doc, HERE / "README.md")
    out = HERE / f"LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_{ver}.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    a = ap.parse_args()
    print("ghi", build(a.ver))
