"""LVL-RPT-019: sinh Word bao cao tong du an tu README (QD 61 — sinh lai moi lan so cai cap nhat).
  Phan I   = README RPT-019 (tong quan hien tai)
  Phan II  = NGUYEN VAN cac bao cao tong cu (README moi nhat, kem hinh): RPT-004 / 011 / 012 / 014 / 015 / 016 / 017
  Phan III = moi thi nghiem EXP-001 … (tieu de + trang thai + bang §0 + toi da MAX_FIG hinh trong README)
Anh thu nho (canh dai <= 1600 px, JPEG) vao runs/rpt019_img/ (ngoai git) de tep Word gon.
(Chua co: doc comment Andy tu ban Word cu -> chen lai — viec mo, QD 61 a.)
  python docs/records/reports/LVL-RPT-019_20261019_BAO_CAO_TONG_DU_AN/make_report.py --ver v0.2"""
import argparse
import hashlib
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.shared import Cm, Pt
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CACHE = ROOT / "runs" / "rpt019_img"
OLD = ("004", "011", "012", "014", "015", "016", "017")
MAX_FIG = 3
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
IMG = re.compile(r"!\[(.*?)\]\(<?([^)>]+)>?\)")


def clean(s):
    return re.sub(r"[*`]", "", LINK.sub(r"\1", s))


def small(p: Path) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / (hashlib.sha1(str(p).encode()).hexdigest()[:16] + ".jpg")
    if not out.exists():
        im = Image.open(p).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(out, "JPEG", quality=82)
    return out


def table(doc, rows):
    t = doc.add_table(rows=len(rows), cols=max(len(r) for r in rows))
    t.style = "Table Grid"
    for a, row in enumerate(rows):
        for b, cell in enumerate(row):
            t.cell(a, b).text = cell
            for p in t.cell(a, b).paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    r.font.bold = a == 0


def md(doc, path: Path, shift=0, only_fig=None):
    """Chuyen mot README -> doc. shift: ha cap tieu de. only_fig: gioi han so hinh (None = tat ca)."""
    base = path.parent
    lines = path.read_text(encoding="utf-8").splitlines()
    i, nfig = 0, 0
    while i < len(lines):
        ln = lines[i]
        h = re.match(r"^(#{1,4}) (.*)", ln)
        if h:
            doc.add_heading(clean(h.group(2)), min(len(h.group(1)) - 1 + shift, 4) if len(h.group(1)) > 1 or shift else 0)
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s\-:|]+\|$", lines[i]):
                    rows.append([clean(c.strip()) for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if rows:
                table(doc, rows)
            continue
        elif IMG.search(ln):
            for m in IMG.finditer(ln):
                p = (base / m.group(2)).resolve()
                if p.exists() and p.suffix.lower() in (".png", ".jpg", ".jpeg") and (only_fig is None or nfig < only_fig):
                    doc.add_picture(str(small(p)), width=Cm(16.5))
                    cap = doc.add_paragraph(clean(m.group(1)) or p.name)
                    cap.runs[0].italic = True
                    nfig += 1
        elif ln.strip() and not ln.startswith("<!--"):
            txt = clean(ln.lstrip("> ").lstrip())
            if re.match(r"^\d+\. ", ln.strip()):
                doc.add_paragraph(re.sub(r"^\d+\. ", "", txt), style="List Number")
            elif ln.lstrip().startswith("- "):
                doc.add_paragraph(txt[2:] if txt.startswith("- ") else txt, style="List Bullet")
            else:
                doc.add_paragraph(txt)
        i += 1


def exp_section(doc, d: Path):
    """Phan III: tieu de + dong ID + bang §0 + toi da MAX_FIG hinh cua README."""
    t = (d / "README.md").read_text(encoding="utf-8")
    lines = t.splitlines()
    doc.add_heading(clean(lines[0].lstrip("# ")), 2)
    doc.add_paragraph(clean(lines[1]))
    m = re.search(r"^## 0\.[^\n]*\n(.*?)(?=^## )", t, flags=re.S | re.M)
    if m:
        rows = [[clean(c.strip()) for c in ln.strip().strip("|").split("|")] for ln in m.group(1).splitlines()
                if ln.startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", ln)]
        if rows:
            table(doc, rows)
    k = 0
    for mm in IMG.finditer(t):
        p = (d / mm.group(2)).resolve()
        if k >= MAX_FIG:
            break
        if p.exists() and p.suffix.lower() in (".png", ".jpg", ".jpeg"):
            doc.add_picture(str(small(p)), width=Cm(16.5))
            doc.add_paragraph(clean(mm.group(1)) or p.name).runs[0].italic = True
            k += 1
    if not k:
        figs = sorted((d / "figs").glob("*.png")) if (d / "figs").exists() else []
        for p in figs[:MAX_FIG]:
            doc.add_picture(str(small(p)), width=Cm(16.5))
            doc.add_paragraph(p.name).runs[0].italic = True


def build(ver):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)
    md(doc, HERE / "README.md")
    doc.add_section(WD_SECTION.NEW_PAGE)
    doc.add_heading("PHẦN II — Nguyên văn các báo cáo tổng đã có (bản README mới nhất, kèm hình)", 0)
    doc.add_paragraph("Giữ nguyên nội dung từng báo cáo tại thời điểm viết (số liệu có thể đã được cập nhật ở Phần I / Phần III). "
                      "RPT-015: nội dung mới nhất là README v0.14 (tệp Word cũ dừng ở v0.9–v0.14).")
    for r in OLD:
        d = next((ROOT / "docs/records/reports").glob(f"LVL-RPT-{r}_*"))
        doc.add_section(WD_SECTION.NEW_PAGE)
        md(doc, d / "README.md", shift=1)
    doc.add_section(WD_SECTION.NEW_PAGE)
    doc.add_heading("PHẦN III — Từng thí nghiệm (EXP-001 → mới nhất): tóm tắt §0 + hình chính", 0)
    for d in sorted((ROOT / "experiments").glob("LVL-EXP-*")):
        if (d / "README.md").exists():
            exp_section(doc, d)
    out = HERE / f"LVL-RPT-019_BAO_CAO_TONG_DU_AN_{ver}.docx"
    doc.save(out)
    return out


def build_en(ver):
    """Ban tieng Anh day du (Andy #1034): Phan I README_EN.md · Phan II README_EN.md cua tung bao cao cu · Phan III PART3_EN.md."""
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)
    md(doc, HERE / "README_EN.md")
    doc.add_section(WD_SECTION.NEW_PAGE)
    doc.add_heading("PART II — Earlier summary reports in full (latest README, English translation, with figures)", 0)
    doc.add_paragraph("Each report is kept as it was when written (numbers may have been updated later in Part I / Part III). "
                      "RPT-015: the latest content is README v0.14 (the old Word files stopped at v0.9–v0.14).")
    for r in OLD:
        d = next((ROOT / "docs/records/reports").glob(f"LVL-RPT-{r}_*"))
        doc.add_section(WD_SECTION.NEW_PAGE)
        md(doc, d / "README_EN.md", shift=1)
    doc.add_section(WD_SECTION.NEW_PAGE)
    md(doc, HERE / "PART3_EN.md")
    out = HERE / f"LVL-RPT-019_BAO_CAO_TONG_DU_AN_{ver}_EN.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    ap.add_argument("--lang", default="vi", choices=["vi", "en"])
    a = ap.parse_args()
    print("ghi", build_en(a.ver) if a.lang == "en" else build(a.ver))
