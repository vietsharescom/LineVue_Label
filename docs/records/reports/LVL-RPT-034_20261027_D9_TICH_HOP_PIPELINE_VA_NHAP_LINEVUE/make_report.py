"""LVL-RPT-034: bao cao Word tu README (tieng Viet) — dung lai bo chuyen Markdown -> Word cua LVL-RPT-019 (ham md).
  python docs/records/reports/LVL-RPT-034_20261027_D9_TICH_HOP_PIPELINE_VA_NHAP_LINEVUE/make_figs.py
  python docs/records/reports/LVL-RPT-034_20261027_D9_TICH_HOP_PIPELINE_VA_NHAP_LINEVUE/make_report.py --ver v0.1"""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_p = next(HERE.parent.glob("LVL-RPT-019_*")) / "make_report.py"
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
    out = HERE / f"LVL-RPT-034_D9_TICH_HOP_PIPELINE_VA_NHAP_{ver}.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    print("ghi", build(ap.parse_args().ver))
