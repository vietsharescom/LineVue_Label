"""LVL-RPT-012 — xuat README.md thanh Word (noi dung y nguyen README, khong go lai so).
  python docs/records/reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/make_report.py  -> LVL-RPT-012_..._v<VERSION>.docx
Ho tro: tieu de #, ##, ###; bang | … |; danh sach - / 1.; trich dan >; **dam**; `ma`; [chu](link) -> chu; ![chu thich](anh) -> chen anh.
Dung chung cho tai lieu md khac: python make_report.py <tep.md> <tep.docx> "<dong dau trang>" (vd LVL-CONS-024)."""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "README.md"
MD = SRC.read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", MD).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def clean(s):
    return LINK.sub(r"\1", s).replace("<br>", " ")


def runs(par, text, size=9.5):
    """**dam** va `ma` trong mot dong."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", clean(text)):
        if not part:
            continue
        if part.startswith("**"):
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = "Consolas"
        else:
            r = par.add_run(part)
        r.font.size = Pt(size)


def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows if not re.match(r"^\|\s*-", r)]
    n = max(len(r) for r in cells)
    t = doc.add_table(rows=0, cols=n)
    t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
    for k, r in enumerate(cells):
        row = t.add_row().cells
        for i in range(n):
            row[i].text = ""
            runs(row[i].paragraphs[0], r[i] if i < len(r) else "", size=8.5)
            if k == 0:
                for run in row[i].paragraphs[0].runs:
                    run.bold, run.font.color.rgb = True, RGBColor(0xFF, 0xFF, 0xFF)
                shade(row[i], "1F3A5F")
            elif k % 2 == 0:
                shade(row[i], "EEF3F8")
    doc.add_paragraph()


def main():
    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10)
    for s in ("Heading 1", "Heading 2", "Heading 3", "Title"):
        doc.styles[s].font.color.rgb = NAVY
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE                      # bang nhieu cot -> trang ngang
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(1.5))
    sec.header.paragraphs[0].text = sys.argv[3] if len(sys.argv) > 3 else f"LineVue_Label · LVL-RPT-012 · {VERSION} · nội bộ — dữ liệu LineVue là dữ liệu khách"
    sec.header.paragraphs[0].runs[0].font.size = Pt(8)

    # ghi chu HTML <!-- … --> -> doan trich dan "Ghi chú:" (khong de lo ky hieu trong Word)
    md = re.sub(r"<!--(.*?)-->", lambda m: "> Ghi chú: " + " ".join(m.group(1).split()), MD, flags=re.S)
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i]); i += 1
            table(doc, block)
            continue
        img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", ln.strip())
        if img:                                                  # ![chu thich](duong/dan) -> anh, tuong doi theo tep md
            p_img = (SRC.parent / img.group(2).strip("<>")).resolve()   # <duong dan co dau cach> (Markdown)
            if p_img.exists():
                doc.add_picture(str(p_img), width=Cm(24))
                if img.group(1):
                    cap = doc.add_paragraph(); runs(cap, img.group(1), size=8.5)
            else:
                runs(doc.add_paragraph(), f"[thiếu ảnh: {img.group(2)}]")
        elif ln.startswith("# "):
            doc.add_heading(clean(ln[2:]), 0)
        elif ln.startswith("## "):
            doc.add_heading(clean(ln[3:]), 1)
        elif ln.startswith("### "):
            doc.add_heading(clean(ln[4:]), 2)
        elif ln.startswith("> "):
            p = doc.add_paragraph(); runs(p, ln[2:], size=9); p.paragraph_format.left_indent = Cm(0.8)
            for r in p.runs:
                r.italic = True
        elif re.match(r"^\s*- ", ln):
            p = doc.add_paragraph(style="List Bullet"); runs(p, re.sub(r"^\s*- ", "", ln))
        elif re.match(r"^\s*\d+\. ", ln):
            p = doc.add_paragraph(style="List Number"); runs(p, re.sub(r"^\s*\d+\. ", "", ln))
        elif ln.strip():
            runs(doc.add_paragraph(), ln)
        i += 1
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / f"LVL-RPT-012_LINEVUE_DATASET_PIPELINE_DE_XUAT_{VERSION}.docx"
    doc.save(out)
    print("->", out)


if __name__ == "__main__":
    main()
