"""LVL-RPT-036: bao cao Word tu README (tieng Viet, co hinh ![..](figs/..)) — giu chu dam, to mau dong tieu de bang, bang chu nho, le hep.
  python docs/records/reports/LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN/make_report.py --ver v0.1"""
import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
BOLD = re.compile(r"(\*\*[^*]+\*\*)")
IMG = re.compile(r"^!\[[^\]]*\]\(([^)]+)\)$")
HEAD_FILL = "1F4E79"
ZEBRA_FILL = "EAF1FB"


def clean(s):
    s = LINK.sub(r"\1", s).replace("`", "").replace("⚠️", "Lưu ý:")
    return s.replace("<br>", "\n")


def runs(par, text, size=None, color=None, bold_all=False):
    """Them chu vao doan, **...** thanh chu dam; dau * don le bo di."""
    for part in BOLD.split(clean(text)):
        if not part:
            continue
        b = part.startswith("**") and part.endswith("**")
        r = par.add_run(part[2:-2] if b else part.replace("*", ""))
        r.bold = b or bold_all
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)


def shade(cell, fill):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    tc.append(sh)


def repeat_header(row):
    tr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr.append(el)


def table(doc, rows):
    n = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=n)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    size = 8 if n >= 7 else 8.5
    for a, row in enumerate(rows):
        for b in range(n):
            cell = t.cell(a, b)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            runs(p, row[b] if b < len(row) else "", size=size,
                 color="FFFFFF" if a == 0 else None, bold_all=a == 0)
            if a == 0:
                shade(cell, HEAD_FILL)
            elif a % 2 == 0:
                shade(cell, ZEBRA_FILL)
    repeat_header(t.rows[0])
    # do rong cot theo do dai chu (can bac hai, chan duoi) — tranh cot hep chu doc
    w = [max(len(clean(r[b])) if b < len(r) else 0 for r in rows) for b in range(n)]
    w = [max(4.0, min(x, 160) ** 0.5) for x in w]
    tot = 17.8
    t.autofit = False
    for b in range(n):
        cm = Cm(tot * w[b] / sum(w))
        for row in t.rows:
            row.cells[b].width = cm
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def md(doc, path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        h = re.match(r"^(#{1,4}) (.*)", ln)
        if h:
            lvl = len(h.group(1))
            hd = doc.add_heading(level=0 if lvl == 1 else min(lvl - 1, 3))
            runs(hd, h.group(2))
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s\-:|]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if rows:
                table(doc, rows)
            continue
        elif IMG.match(ln.strip()):
            doc.add_picture(str(HERE / IMG.match(ln.strip()).group(1)), width=Cm(17.5))
        elif ln.strip() and not ln.startswith("<!--"):
            s = ln.strip()
            quote = s.startswith(">")
            s = s.lstrip("> ").strip()
            if re.match(r"^\d+\. ", s):
                # giu so goc cua README (List Number cua Word danh so noi tiep giua cac danh sach)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.6)
                p.paragraph_format.first_line_indent = Cm(-0.6)
                runs(p, s)
            elif s.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                runs(p, s[2:])
            elif s.startswith("→"):
                p = doc.add_paragraph()
                runs(p, s, color="1F4E79")
            else:
                p = doc.add_paragraph()
                runs(p, s, size=9 if quote or re.match(r"^(ID|Truy vết|Yêu cầu|Owner|Mức chắc chắn):", s) else None)
            p.paragraph_format.space_after = Pt(3)
        i += 1


def build(ver):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    for name in ("Heading 1", "Heading 2", "Heading 3", "Title"):
        doc.styles[name].font.name = "Arial"
        doc.styles[name].font.color.rgb = RGBColor.from_string("1F4E79")
    doc.styles["Title"].font.size = Pt(16)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.6)
        s.top_margin = s.bottom_margin = Cm(1.5)
        fp = s.footer.paragraphs[0]
        fp.text = f"LVL-RPT-036 {ver} — DRAFT — Maple Leaf Group / LineVue_Label"
        fp.runs[0].font.size = Pt(8)
    md(doc, HERE / "README.md")
    for extra in sorted(HERE.glob("PHU_LUC_*.md")):   # phu luc (vd. Class Card v1.6 DRAFT) — trang moi
        doc.add_page_break()
        md(doc, extra)
    out = HERE / f"LVL-RPT-036_SO_SANH_DATASET_HYDRO_LINEVUE_{ver}.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    print("ghi", build(ap.parse_args().ver))
