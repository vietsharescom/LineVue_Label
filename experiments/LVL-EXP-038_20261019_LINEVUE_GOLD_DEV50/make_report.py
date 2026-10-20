"""LVL-EXP-038: bao cao Word tu README (tieng Viet) va README_EN.md (tieng Anh, cho James) — co hinh, bang.
  python experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/make_report.py --ver v1.1 [--lang vi|en]
Dung lai bo chuyen Markdown -> Word cua LVL-RPT-019 (ham md)."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_p = next((ROOT / "docs/records/reports").glob("LVL-RPT-019_*")) / "make_report.py"
_s = importlib.util.spec_from_file_location("rpt019_make", _p)
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)


def build(ver, lang):
    from docx import Document
    from docx.shared import Cm, Pt
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)
    src = HERE / ("README.md" if lang == "vi" else "README_EN.md")
    R.md(doc, src)
    out = HERE / (f"report_{ver}.docx" if lang == "vi" else f"report_{ver}_EN.docx")
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    ap.add_argument("--lang", default="vi", choices=["vi", "en"])
    a = ap.parse_args()
    print("ghi", build(a.ver, a.lang))
