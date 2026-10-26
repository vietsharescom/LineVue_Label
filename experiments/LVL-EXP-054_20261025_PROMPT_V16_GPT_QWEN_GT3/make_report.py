"""LVL-EXP-054: bao cao Word tu README (tieng Viet) — co hinh, bang (AIMS §13.1 E7 / E8).
  python experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/make_report.py --ver v0.4
Dung lai bo chuyen Markdown -> Word cua LVL-RPT-019 (ham md), nhu EXP-053."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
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
    out = HERE / f"report_{ver}.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    print("ghi", build(ap.parse_args().ver))
