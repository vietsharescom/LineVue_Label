"""LVL-EXP-012 — bao cao Word (so doc tu results/summary.json do fig_exp012.py sinh, V0, khong go tay).
  python experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/make_report.py   -> report_v<VERSION>.docx"""
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
STATUS = re.search(r"Status: (\w+)", README).group(1)
S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
LEVELS = ["10", "20", "50", "100", "200"]
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
VERDICT = {"k100": "~100 images", "k200": "~200 images", "chua dat": "not reached (unstable)",
           "khong du bang chung (< 5 don vi)": "not enough evidence (< 5 defects)",
           "khong hoc duoc (F1 = 0 o moi muc)": "not learned (F1 = 0 at every level)"}


def f2(v):
    return f"{v:.2f}"


def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def runs(par, text, size=10):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bool(k % 2), Pt(size)


def table(doc, head, rows, widths, size=9):
    t = doc.add_table(rows=1, cols=len(head))
    t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(size), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], v, size)
            if k % 2:
                shade(cells[i], "EEF3F8")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


def fig(doc, name, caption, width=16.5):
    doc.add_picture(str(HERE / "figs" / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10)


def main():
    agg, e10, tgt = S["aggregate_f1"], S["exp010_trainval_f1"], S["target_aggregate"]
    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10)
    for s in ("Heading 1", "Heading 2"):
        doc.styles[s].font.color.rgb = NAVY
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-012 · Stage 2 learning curve · README {VERSION} · {STATUS}"
    sec.header.paragraphs[0].runs[0].font.size = Pt(8)

    p = doc.add_paragraph()
    r = p.add_run("How many verified labels before the project model is good enough?")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(16), NAVY
    runs(doc.add_paragraph(), "LVL-EXP-012 · hydro_sim (stand-in dataset) · box model RF-DETR Small, 7 classes · flowchart box 11 "
                              "“Enough labels to train?” and box 15 “Retrain due?”", size=10)

    doc.add_heading("Summary", 1)
    table(doc, ["Question", "Answer"], [
        ["What was done", "Train the same box model as EXP-010 on growing subsets of the training labels: 10 → 20 → 50 → 100 → 200 "
                          "images per class, 2 repeats each (nested, sampled by defect). Score box F1 per class on the same train-val set."],
        ["All classes together", f"F1 rises from **{f2(min(agg['10']))}** (10 images) to **{f2(min(agg['200']))}–{f2(max(agg['200']))}** "
                                 f"(200 images). Training on all labels (EXP-010) gives {f2(min(e10))}–{f2(max(e10))}; 90 % of it "
                                 f"({f2(tgt)}) is first reached at **200 images per class**."],
        ["Per class", "spaced strand is enough at **~100 images**; broken, welded, deposit need **~200**; crushed is unstable; "
                      "long scratch and bent strand cannot be concluded (too few labels to score)."],
        ["Retrain every N labels?", "F1 still rises at 200 images for every class that learns — no plateau yet, so **no N is proposed**."],
        ["Limits", "Expert labels (best case) · thresholds chosen on the same train-val (optimistic, but equal for every level) · "
                   "10–20 images are only 1–3 independent defects (see EXP-013)."],
    ], [4.0, 13.0], size=9)

    doc.add_heading("1. All classes together", 1)
    fig(doc, "fig1_curve_aggregate.png", "Figure 1 — Box F1 (class-aware, train-val) vs images per class; green band = all training labels (EXP-010).")
    table(doc, ["Images per class", *LEVELS], [
        ["Total frames (repeat 1 / 2)", *[f"{S['frames_total'][k][0]:,} / {S['frames_total'][k][1]:,}" for k in LEVELS]],
        ["Box F1 (repeat 1 / 2)", *[f"**{f2(agg[k][0])} / {f2(agg[k][1])}**" for k in LEVELS]],
    ], [4.2, 2.6, 2.6, 2.6, 2.6, 2.6], size=8.5)

    doc.add_heading("2. Per class", 1)
    fig(doc, "fig2_curve_per_class.png", "Figure 2 — Box F1 per class; grey numbers = independent defects in the training subset.", width=17)
    rows = []
    for c, p in S["per_class"].items():
        rows.append([c.replace("_", " "), str(p["n_gold_trainval"]),
                     *[f"{f2(p['f1'][k][0])} / {f2(p['f1'][k][1])}" for k in LEVELS], VERDICT.get(p["verdict"], p["verdict"])])
    table(doc, ["Class", "labels scored", *LEVELS, "Enough at"], rows, [2.6, 1.6, 1.8, 1.8, 1.8, 1.8, 1.8, 3.8], size=8)
    bullets(doc, [
        "“Enough at” = smallest level where both repeats reach 90 % of the class’s own F1 at 200 images (descriptive rule).",
        "Classes with very few labels to score (long scratch 14, bent strand 5) give unreliable per-class numbers.",
    ])

    doc.add_heading("3. Conclusion", 1)
    bullets(doc, [
        "**Box 11 (enough labels to train):** about **200 images per class (9–16 independent defects)** for most classes; "
        "spaced strand already at ~100.",
        "**Box 15 (retrain every N):** not decidable yet — the curve has not flattened by 200 images.",
        "Next: EXP-013 (the same question counted in independent defects) and the first LineVue data.",
    ])
    out = HERE / f"report_{VERSION}.docx"
    doc.save(out)
    print("->", out)


if __name__ == "__main__":
    main()
