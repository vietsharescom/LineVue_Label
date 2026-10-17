"""LVL-EXP-014 — hinh + bao cao Word (so doc tu results/metrics_<box|point>_<model>.json va EXP-002 / 004, V0, khong go tay).
  python experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/make_report.py  -> figs/fig1_no_class.png + report_v<VERSION>.docx"""
import json
import re
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES, FIG = HERE / "results", HERE / "figs"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
STATUS = re.search(r"Status: (\w+)", README).group(1)
SRC = {"box": "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03", "point": "LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD"}
MODELS = {"qwen3vl_2b": "2B", "qwen3vl_4b": "4B"}
C_OLD, C_NEW, INK, MUTED, GRID = "#9aa7b4", "#2a78d6", "#0b0b0b", "#52514e", "#e4e3df"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def data():
    out = {}
    for form in ("box", "point"):
        for m in MODELS:
            new = J(RES / f"metrics_{form}_{m}.json")["gold_v1"]["aggregate"]
            old = J(ROOT / "experiments" / SRC[form] / "results" / f"metrics_{m}.json")["gold_v1"]["aggregate"]
            out[(form, m)] = {"new": new, "old": old}
    return out


def f2(v):
    return f"{v:.2f}"


def figure(D):
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9), sharey=True)
    groups = [f"{MODELS[m]} {form}" for form in ("box", "point") for m in MODELS]
    keys = [(form, m) for form in ("box", "point") for m in MODELS]
    x = np.arange(len(keys))
    for ax, met, title in zip(axes, ("precision", "recall", "f1"), ("Precision", "Recall", "F1")):
        for k, (lab, col, src) in enumerate((("asked per class (7 questions), merged", C_OLD, "old"),
                                             ("asked once, no class", C_NEW, "new"))):
            vals = [D[key][src][met] for key in keys]
            xs = x + (k - 0.5) * 0.38
            ax.bar(xs, vals, width=0.36, color=col, edgecolor="white", label=lab)
            for xi, v in zip(xs, vals):
                ax.text(xi, v + 0.015, f2(v), ha="center", fontsize=8, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(groups, fontsize=9)
        ax.set_ylim(0, 1)
        ax.set_title(title, loc="left", fontsize=10.5, color=INK)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color=GRID)
        ax.set_axisbelow(True)
    axes[0].legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.suptitle("Qwen zero-shot on hydro_sim gold (289 frames, 494 defects), scored WITHOUT classes — box IoU ≥ 0.3 / point inside the gold box",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / "fig1_no_class.png", dpi=170)
    plt.close(fig)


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


def main():
    D = data()
    figure(D)
    best = max(D, key=lambda k: D[k]["new"]["f1"])
    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10)
    for s in ("Heading 1", "Heading 2"):
        doc.styles[s].font.color.rgb = NAVY
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-014 · Qwen without classes · README {VERSION} · {STATUS}"
    sec.header.paragraphs[0].runs[0].font.size = Pt(8)
    p = doc.add_paragraph()
    r = p.add_run("Before any class is defined: how many defects does Qwen find?")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(16), NAVY
    runs(doc.add_paragraph(), "LVL-EXP-014 · hydro_sim gold v1 (289 frames, 494 expert defects) · Qwen3-VL 2B / 4B, zero-shot · one question "
                              "per image: “Locate every defect on the cable” (box) / “Point to every defect on the cable” (point) · scored "
                              "without classes (any gold defect counts).")
    doc.add_heading("Summary", 1)
    nb = D[best]["new"]
    table(doc, ["Question", "Answer"], [
        ["Best result", f"**{MODELS[best[1]]} {best[0]}**: precision **{f2(nb['precision'])}**, recall **{f2(nb['recall'])}**, "
                        f"F1 **{f2(nb['f1'])}**."],
        ["Point vs box", "Asked without classes, **points beat boxes on all 3 metrics** for both models."],
        ["Without vs with classes", "Same scoring (classes ignored): asking once without classes gives **far higher precision** "
                                    "(fewer false drafts); for points F1 almost doubles. Asking per class finds a bit more (higher recall) "
                                    "but adds many more false drafts."],
        ["2B vs 4B", "Close; 2B slightly ahead on F1 for both forms."],
        ["Limits", "Gold set from a stand-in dataset; no class is returned, so these drafts still need a person to name the class."],
    ], [4.0, 13.0])
    doc.add_heading("Results", 1)
    doc.add_picture(str(FIG / "fig1_no_class.png"), width=Cm(17))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    rows = []
    for (form, m), v in D.items():
        n, o = v["new"], v["old"]
        rows.append([f"{MODELS[m]} {form}", f"{f2(n['precision'])} / {f2(n['recall'])} / **{f2(n['f1'])}**",
                     f"{f2(o['precision'])} / {f2(o['recall'])} / {f2(o['f1'])}", f"{n['tp']} / {n['fp']} / {n['fn']}"])
    table(doc, ["Model · form", "No class: P / R / F1", "Per class, merged: P / R / F1", "No class: correct / false / missed"], rows,
          [3.0, 4.6, 5.0, 4.4])
    out = HERE / f"report_{VERSION}.docx"
    doc.save(out)
    print("->", out)
    for k, v in D.items():
        print(k, {s: (round(v[s]["precision"], 3), round(v[s]["recall"], 3), round(v[s]["f1"], 3)) for s in ("new", "old")})


if __name__ == "__main__":
    main()
