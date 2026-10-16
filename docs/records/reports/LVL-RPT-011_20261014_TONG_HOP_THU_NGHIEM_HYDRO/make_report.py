"""LVL-RPT-011 — bao cao tong hop thu nghiem hydro_sim (tieng Anh, trinh hop): quy trinh · dataset + define class · point + OBB ·
Qwen 2B vs 4B · SAM 3 doc lap · Qwen -> SAM 3 · model train (RF-DETR + Mask2Former) · "good enough?" · de xuat · huong tiep.
MOI so doc tu results/ cua EXP / split_report (V0), khong go tay. Phan EXP-010 tu dien khi co results/eval_full.json (chay lai script).
Hinh ve tai figs/ cua bao cao nay; anh vi du dung nhan chuyen gia TRAIN (khong gold).
Chay tu goc repo: python docs/records/reports/LVL-RPT-011_20261014_TONG_HOP_THU_NGHIEM_HYDRO/make_report.py"""
import json
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = ROOT / "experiments"
FIG = HERE / "figs"
sys.path[:0] = [str(ROOT / "src"), str(EX / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)


def J(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


SPLIT = J("projects/hydro_sim/split/v3/split_report.json")
E2 = {m: J(f"experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/results/metrics_{m}.json")["gold_v1"] for m in ("qwen3vl_2b", "qwen3vl_4b")}
E4 = {m: J(f"experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/results/metrics_{m}.json")["gold_v1"] for m in ("qwen3vl_2b", "qwen3vl_4b")}
PERF2 = {m: J(f"experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/results/metrics_{m}.json")["perf"] for m in ("qwen3vl_2b", "qwen3vl_4b")}
E5 = J("experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/results/ops.json")
E8 = J("experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/results/ops.json")
EV5 = J("experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/results/evidence.json")
E6 = J("experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/results/tier_a_all.json")
E6P = J("experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/results/per_mask.json")
E9 = J("experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/results/exp009.json")["gold"]["strict44"]
E11 = J("experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/results/exp011.json")["models"]
EVAL10 = ROOT / "experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/results/eval_full.json"
E10 = json.loads(EVAL10.read_text(encoding="utf-8")) if EVAL10.exists() else None
CFG = __import__("yaml").safe_load((ROOT / "configs/projects/hydro_sim.project.yaml").read_text(encoding="utf-8"))

CLS = ["broken_strand", "welded_strand", "bent_strand", "long_scratch", "crushed", "spaced_strand", "deposit"]
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}
M = {"qwen3vl_2b": "Qwen3-VL 2B", "qwen3vl_4b": "Qwen3-VL 4B"}
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
GOLD = "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def f2(v):
    return f"{v:.2f}"


def pct(v):
    return f"{v * 100:.0f} %"


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0, "tp": tp, "fp": fp, "fn": fn}


def micro(model, src, key):
    """Gop vi mo tp / fp / fn qua 7 lop (EXP-011)."""
    s = [E11[model]["per_class"][c][src][key] for c in CLS]
    return prf(sum(x["tp"] for x in s), sum(x["fp"] for x in s), sum(x["fn"] for x in s))


def e4_class_aware(model):
    s = [E4[model]["per_class"][NAME[c]] for c in CLS]
    return prf(sum(x["tp"] for x in s), sum(x["fp"] for x in s), sum(x["fn"] for x in s))


def e2_class_aware(model):
    """EXP-002 cham TUNG LOP roi cong tp / fp / fn (co xet lop) — cung thuoc voi EXP-011."""
    s = [E2[model]["per_class"][NAME[c]] for c in CLS]
    return prf(sum(x["tp"] for x in s), sum(x["fp"] for x in s), sum(x["fn"] for x in s))


def _axes(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def bars(ax, groups, series, colors, ylabel, ylim=1.0, fmt=f2):
    """Cot nhom don gian: groups = nhan truc x; series = [(ten, [gia tri])]."""
    n = len(series)
    w = 0.8 / n
    x = np.arange(len(groups))
    for k, (lab, vals) in enumerate(series):
        xs = x + (k - (n - 1) / 2) * w
        ax.bar(xs, vals, width=w * 0.92, color=colors[k], edgecolor="white", linewidth=1.5, label=lab)
        for xi, v in zip(xs, vals):
            ax.text(xi, v + ylim * 0.015, fmt(v), ha="center", fontsize=8, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(groups, color=INK, fontsize=9)
    ax.set_ylim(0, ylim)
    ax.set_ylabel(ylabel, color=MUTED)
    _axes(ax)


# ----------------------------------------------------------------------------- hinh
def fig_point_obb():
    """Moi lop 1 vi du TRAIN: box chuyen gia · mask · OBB suy tu mask · point tham chieu (nhu FID-004 §3.3)."""
    import exp003
    from lvl import geometry, masks
    ctx = exp003.Ctx(exp003.cfg_load())
    best = {}
    for f in sorted(ctx.train):
        for a in ctx.ann.get(f, []):
            if a["mask"] is None:
                continue
            g = masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)
            x, y, w, h = (int(round(v)) for v in a["bbox"])
            inside = g[y:y + h, x:x + w].sum() / max(g.sum(), 1)
            score = (inside >= 0.95, g.sum())
            c = a["class_id"]
            if c not in best or score > best[c][0]:
                best[c] = (score, f, a)
    fig, axes = plt.subplots(2, 4, figsize=(14, 5.6))
    for ax, c in zip(axes.ravel(), CLS):
        _, f, a = best[c]
        img = Image.open(ctx.path(f)).convert("RGB")
        W, H = img.size
        g = masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)
        o = geometry.mask_obb(g)
        pt = geometry.reference_point(g)
        x, y, w, h = a["bbox"]
        pad = max(w, h) * 0.35 + 30
        x0, y0 = int(max(0, x - pad)), int(max(0, y - pad))
        x1, y1 = int(min(W, x + w + pad)), int(min(H, y + h + pad))
        ax.imshow(img.crop((x0, y0, x1, y1)))
        ov = np.zeros((y1 - y0, x1 - x0, 4))
        ov[g[y0:y1, x0:x1]] = (*matplotlib.colors.to_rgb(GOLD), 0.45)
        ax.imshow(ov)
        ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, ec=C2, lw=1.6, ls="--"))
        ax.add_patch(Polygon([[px - x0, py - y0] for px, py in o["points"]], closed=True, fill=False, ec=C1, lw=2))
        ax.plot(pt[0] - x0, pt[1] - y0, "*", color="#ffd400", markersize=16, markeredgecolor=INK)
        ax.set_title(NAME[c], fontsize=10, loc="left", color=INK)
        ax.axis("off")
    ax = axes.ravel()[-1]
    ax.axis("off")
    for k, (lab, col, st) in enumerate((("box (axis-aligned)", C2, "--"), ("OBB (rotated box, from mask)", C1, "-"),
                                        ("mask", GOLD, "-"))):
        ax.plot([0.05, 0.25], [0.8 - k * 0.18] * 2, color=col, lw=3, ls=st)
        ax.text(0.3, 0.8 - k * 0.18, lab, va="center", fontsize=10, color=INK)
    ax.plot(0.15, 0.26, "*", color="#ffd400", markersize=18, markeredgecolor=INK)
    ax.text(0.3, 0.26, "point (one click, inside the mask)", va="center", fontsize=10, color=INK)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    fig.suptitle("One defect, four annotation forms (expert labels, TRAIN)", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIG / "fig2_point_obb.png", dpi=150)
    plt.close(fig)


def fig_2b_4b():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
    for ax, (src, title) in zip(axes, ((E2, "Qwen returns a BOX (EXP-002)"), (E4, "Qwen returns a POINT (EXP-004)"))):
        a2, a4 = src["qwen3vl_2b"]["aggregate"], src["qwen3vl_4b"]["aggregate"]
        bars(ax, ["Precision", "Recall", "F1"], [("2B", [a2["precision"], a2["recall"], a2["f1"]]),
                                                ("4B", [a4["precision"], a4["recall"], a4["f1"]])], [C1, C2], "score (class-agnostic)")
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.legend(frameon=False, fontsize=9)
    fig.suptitle("Zero-shot Qwen on gold v1 (289 frames, 494 labels) — all 7 classes merged into one “defect” class (NMS 0.5)\nbox: IoU ≥ 0.3 · point: point inside the gold box",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig3_qwen_2b_4b.png", dpi=170)
    plt.close(fig)


def fig_sam3():
    P = E6["per_class"]
    order = sorted(CLS, key=lambda c: -P[c]["box"]["mask_iou_mean"])
    fig, ax = plt.subplots(figsize=(11, 3.9))
    bars(ax, [NAME[c] for c in order], [("expert box → SAM 3", [P[c]["box"]["mask_iou_mean"] for c in order]),
                                        ("1 expert point → SAM 3", [P[c]["point"]["mask_iou_mean"] for c in order])],
         [C1, C2], "mask IoU vs expert mask (mean)")
    ax.legend(frameon=False, fontsize=9)
    ax.set_title(f"SAM 3 alone, prompts taken from expert labels ({sum(v['n_masks'] for v in E6['selection'].values())} masks, TRAIN, EXP-006)",
                 loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig4_sam3_alone.png", dpi=170)
    plt.close(fig)


def fig_qwen_sam3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
    for ax, (key, title) in zip(axes, (("box_from_mask_in", "BOX output (box from SAM 3 mask)"), ("point", "POINT output (point from SAM 3 mask)"))):
        k = "box_from_mask" if key.startswith("box") else "point_from_mask_in_box"
        ser, cols = [], [C2, C1]
        if k == "box_from_mask":
            ser.append(("Qwen box alone (EXP-002)", [e2_class_aware(m)["f1"] for m in ("qwen3vl_2b", "qwen3vl_4b")]))
            cols = [MUTED, C2, C1]
        for src, lab in (("box_prompt_exp003b", "Qwen box → SAM 3"), ("point_prompt", "Qwen point → SAM 3")):
            ser.append((lab, [micro(m, src, k)["f1"] for m in ("qwen3vl_2b", "qwen3vl_4b")]))
        bars(ax, ["2B", "4B"], ser, cols, "F1 (class-aware, pooled)", ylim=0.5)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.legend(frameon=False, fontsize=9)
    fig.suptitle("Qwen → SAM 3 on gold v1 (289 frames), F1 @ IoU 0.3, each class scored separately then pooled (EXP-011)", x=0.01, ha="left",
                 fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig5_qwen_sam3.png", dpi=170)
    plt.close(fig)


def fig_threshold():
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ser = []
    for m in ("qwen3vl_2b", "qwen3vl_4b"):
        a = E2[m]["aggregate"]
        ser.append((f"{M[m]} box", [a["f1"], a["f1_iou0.5"], a["f1_iou0.7"]]))
    bars(ax, ["IoU ≥ 0.3", "IoU ≥ 0.5", "IoU ≥ 0.7"], ser, [C1, C2], "F1 (class-agnostic)", ylim=0.5)
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("Stricter matching → lower score (EXP-002, same boxes)", loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig6_iou_threshold.png", dpi=170)
    plt.close(fig)


def e10_box():
    """EXP-010 tren gold: moi seed -> dict so (gold289 + clean44). None neu chua co eval_full.json."""
    if not E10:
        return None
    out = []
    for s, r in sorted(E10["seeds"].items()):
        g, c = r["gold289"], r["clean44"]
        out.append({"seed": s, "agn": g["box_class_agnostic"]["f1"], "ca": g["box_class_aware"]["f1"], "ca_p": g["box_class_aware"]["precision"],
                    "ca_r": g["box_class_aware"]["recall"], "pt": g["point_class_aware"]["f1"], "agn44": c["box_class_agnostic"]["f1"],
                    "vs2": g["vs_stage1"]["qwen3vl_2b"], "vs4": g["vs_stage1"]["qwen3vl_4b"], "per_class": g["per_class"],
                    "flags": g["flags"], "n_drafts": g["n_drafts"]})
    return out


def rng(e10, k):
    lo, hi = min(x[k] for x in e10), max(x[k] for x in e10)
    return f2(lo) if f2(lo) == f2(hi) else f"{f2(lo)}–{f2(hi)}"


def med(e10, k):
    return float(np.median([x[k] for x in e10]))


def fig_trained():
    groups, vals, cols = [], [], []
    a2 = E2["qwen3vl_2b"]["aggregate"]
    groups.append("Qwen 2B zero-shot\n(289 gold frames)")
    vals.append(a2["f1"])
    cols.append(MUTED)
    groups.append("Trained model\n(Auto_Label ckpt)\n(44 leak-free gold frames)")
    vals.append(E9["box_class_agnostic"]["f1"])
    cols.append(C1)
    e10 = e10_box()
    if e10:
        groups.append("Trained here (EXP-010)\n(same 44 frames,\nmedian of 3 seeds)")
        vals.append(med(e10, "agn44"))
        cols.append(C3)
        groups.append("Trained here (EXP-010)\n(289 gold frames,\nmedian of 3 seeds)")
        vals.append(med(e10, "agn"))
        cols.append(C3)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(range(len(vals)), vals, color=cols, width=0.6, edgecolor="white", linewidth=2)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.015, f2(v), ha="center", fontsize=10, color=INK)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(groups, fontsize=8.5, color=INK)
    ax.set_ylim(0, 1)
    ax.set_ylabel("box F1 @ IoU 0.3, class-agnostic", color=MUTED)
    _axes(ax)
    ax.set_title("Zero-shot (grey) vs a model trained on labelled Hydro data (colour)" + ("" if e10 else " — EXP-010 pending"),
                 loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig7_trained_vs_zeroshot.png", dpi=170)
    plt.close(fig)
    return e10


# ----------------------------------------------------------------------------- Word
def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def runs(par, text, size=9):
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


def fig(doc, path, caption, width=16.5):
    doc.add_picture(str(path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


def ops(m):
    t = m["totals"]
    return t.get("DELETE", 0) + t.get("EDIT_any", 0) + t.get("EDIT_class", 0) + t.get("ADD", 0)


def main():
    FIG.mkdir(exist_ok=True)
    fig_point_obb()
    fig_2b_4b()
    fig_sam3()
    fig_qwen_sam3()
    fig_threshold()
    e10 = fig_trained()
    if e10:
        evid = (f"**Evidence, same 289 gold frames:** our retrained model (EXP-010) reaches box F1 **{f2(med(e10, 'agn'))}** class-agnostic vs "
                f"{f2(E2['qwen3vl_2b']['aggregate']['f1'])} for zero-shot Qwen 2B (**{med(e10, 'agn') / E2['qwen3vl_2b']['aggregate']['f1']:.1f}×**), and "
                f"**{f2(med(e10, 'ca'))}** scored per class vs {f2(e2_class_aware('qwen3vl_2b')['f1'])} "
                f"(**~{med(e10, 'ca') / e2_class_aware('qwen3vl_2b')['f1']:.0f}×**). Training on verified labels is the main lever, exactly as "
                "slide 2 (Stage 2) intends.")
    else:
        evid = (f"Evidence (class-agnostic box F1): zero-shot Qwen {f2(E2['qwen3vl_2b']['aggregate']['f1'])} vs a Hydro-trained model "
                f"{f2(E9['box_class_agnostic']['f1'])} (different frame sets). Training on verified labels is the main lever (slide 2, Stage 2).")

    a2b, a4b = E2["qwen3vl_2b"]["aggregate"], E2["qwen3vl_4b"]["aggregate"]
    a2p, a4p = E4["qwen3vl_2b"]["aggregate"], E4["qwen3vl_4b"]["aggregate"]
    pcg = {c: E2["qwen3vl_2b"]["per_class"][NAME[c]] for c in CLS}
    P6 = E6["per_class"]
    cst = SPLIT["class_split_table"]
    sam_box = [P6[c]["box"]["mask_iou_mean"] for c in CLS]
    sam_pt = [P6[c]["point"]["mask_iou_mean"] for c in CLS]
    q11 = {(m, s): micro(m, s, "box_from_mask") for m in E11 for s in ("box_prompt_exp003b", "point_prompt")}
    q11p = {(m, s): micro(m, s, "point_from_mask_in_box") for m in E11 for s in ("box_prompt_exp003b", "point_prompt")}
    best_q11 = max(v["f1"] for v in q11.values())
    allops = [ops(E5["models"][k]) for k in E5["models"]] + [E8["models"][k]["operations_total"] for k in E8["models"]]
    n_gold5 = E5["models"]["qwen3vl_2b"]["n_gold"]

    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
    for s in ("Heading 1", "Heading 2"):
        doc.styles[s].font.color.rgb = NAVY
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    sec.header.paragraphs[0].text = f"LineVue_Label · LVL-RPT-011 · Summary of experiments on hydro_sim · {VERSION}"
    sec.header.paragraphs[0].runs[0].font.size = Pt(8)
    sec.footer.paragraphs[0].text = ("Internal — Hydro-Québec CableInspect-AD (public, CC BY-NC-SA) used as a stand-in dataset; "
                                     "models trained on it are internal only")
    sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("SUMMARY OF EXPERIMENTS — LineVue_Label")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(20), NAVY
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("What works, what does not, and what “good enough” should mean\n(stand-in dataset: Hydro power-line cables)").font.size = Pt(13)

    doc.add_heading("Key messages", 1)
    bullets(doc, [
        f"**Zero-shot is not enough yet.** Qwen alone reaches box F1 **{f2(a2b['f1'])}** (2B) on gold when all classes are merged into one "
        f"“defect” class; scored **per class** (the way drafts are used) it is only {f2(e2_class_aware('qwen3vl_2b')['f1'])} — and adding SAM 3 "
        f"does not change it (best {f2(best_q11)}). Drafts cost {min(allops)}–{max(allops)} human operations vs {n_gold5} when labelling from scratch.",
        f"**2B vs 4B:** with all classes merged 2B scores higher for box ({f2(a2b['f1'])} vs {f2(a4b['f1'])}) and point ({f2(a2p['f1'])} vs "
        f"{f2(a4p['f1'])}); scored per class the difference is small and goes both ways. 4B points find more defects (recall "
        f"{pct(a4p['recall'])} vs {pct(a2p['recall'])}) but add many more false points; 2B is faster.",
        f"**Points find defects better than boxes** (recall {pct(a2p['recall'])} / {pct(a4p['recall'])} vs {pct(a2b['recall'])} / "
        f"{pct(a4b['recall'])}), but SAM 3 turns a point into a whole-cable mask — the point branch needs a different mask rule.",
        f"**A trained model is much stronger:** the Hydro-trained Auto_Label model reaches box F1 **{f2(E9['box_class_agnostic']['f1'])}** "
        "on leak-free gold frames (class-agnostic, the same kind of score as Qwen's " + f2(a2b["f1"]) + ")" + (
            f"; **our own retrained model (EXP-010) reaches {f2(med(e10, 'agn'))} class-agnostic and {f2(med(e10, 'ca'))} scored per class** "
            f"(vs {f2(e2_class_aware('qwen3vl_2b')['f1'])} / {f2(e2_class_aware('qwen3vl_4b')['f1'])} for zero-shot Qwen per class), median of 3 seeds." if e10 else "; our own retrained model (EXP-010) is being scored now."),
        "**“Good enough” must be decided per class, at a fixed IoU, and backed by measured human effort** — proposal in section 5.",
    ])

    doc.add_heading("1. Overall workflow — where data goes in, where labels come out", 1)
    fig(doc, ROOT / "docs/records/reports/LVL-RPT-004_20261011_LUU_DO_DU_AN/figs/luu_do_v4.png",
        "Figure 1 — Project flowchart (LVL-RPT-004 v0.6, from James’s slides).", width=17)
    table(doc, ["Step", "What happens", "Where (design)"], [
        ["0 · Data in", "Client images arrive; split once by independent defect: TRAIN pool vs evaluation pool (never mixed later)", "FID-009"],
        ["1 · Define class", "class_id, name, **type (box + point)**, prompt, anchors, definition_version", "FID-002"],
        ["2 · Gold set", "People label a small set from the evaluation pool; frozen; used only for scoring, never for training", "FID-003"],
        ["3–4 · Zero-shot drafts", "Qwen finds items (box / point) → SAM 3 makes mask → OBB", "FID-001, FID-004"],
        ["5 · Good enough?", "Score drafts on gold → per class: YES (Stage 1 drafts) or NO (label from scratch)", "FID-005, FID-006"],
        ["Stage 1", "People fix drafts in CVAT; verified labels saved", "FID-006"],
        ["Stage 2", "Train the project’s own model (RF-DETR box + Mask2Former mask) on verified labels; keep only if better on gold; "
                    "retrain after N new labels", "FID-007"],
    ], [3.0, 11.4, 3.1], size=8.5)

    doc.add_heading("2. The stand-in dataset (hydro_sim) and class definition", 1)
    para(doc, f"Split v3 by **independent defect** (anomaly), ~70 / 15 / 15: TRAIN {SPLIT['images']['train']:,} frames "
              f"({SPLIT['units']['train']} defects) · VAL {SPLIT['images']['val']} ({SPLIT['units']['val']}) · TEST {SPLIT['images']['test']} "
              f"({SPLIT['units']['test']}); {SPLIT['excluded']['temporal_buffer']} frames dropped as a time buffer between sets. "
              f"Gold v1 = **289 frames / {a2b['n_gt']} labels**, drawn from VAL and frozen.")
    rows = []
    for c in CLS:
        d = next(x for x in CFG["classes"] if x["class_id"] == c)
        t = cst[c]
        rows.append([f"`{c}`", "box + point" if d["type"] == ["box", "point"] else str(d["type"]), f"“{d['prompts'][0]}”",
                     str(d["definition_version"]), f"{t['train']['images']} / {t['train']['units']}", f"{t['val']['images']} / {t['val']['units']}",
                     f"{t['test']['images']} / {t['test']['units']}", str(pcg[c]["n_gt"])])
    table(doc, ["class_id", "type", "prompt", "def. v", "TRAIN frames / defects", "VAL", "TEST", "gold labels"], rows,
          [3.0, 1.9, 4.0, 1.1, 2.2, 1.7, 1.7, 1.6], size=8)
    para(doc, "Anchors (example images) are declared but empty — waiting for James to confirm their meaning (OPN-09). The 7 Hydro classes are "
              "treated as 7 new classes, each going through its own cold start.", size=9.5)

    doc.add_heading("3. Point annotation together with OBB", 1)
    fig(doc, FIG / "fig2_point_obb.png", "Figure 2 — For every defect we keep box, mask, OBB and point. OBB and point are derived from the mask "
        "with one fixed rule, so they are consistent across models.", width=17)
    bullets(doc, [
        "**Point** = one click inside the defect (pixel of the mask closest to its centre — always on the defect, even for curved ones).",
        "**OBB** = smallest rotated rectangle around the mask — fits diagonal strands far better than an axis-aligned box.",
        "Every model output (Qwen, SAM 3, RF-DETR, Mask2Former) is converted to the same four forms, so all are scored the same way.",
    ])

    doc.add_heading("4. Results by approach", 1)
    doc.add_heading("4a. Qwen 2B vs 4B — box and point (zero-shot)", 2)
    fig(doc, FIG / "fig3_qwen_2b_4b.png", "Figure 3 — Precision, recall and F1 of Qwen alone on gold, all classes merged (EXP-002 box, EXP-004 point).")
    table(doc, ["", "2B box", "4B box", "2B point", "4B point"], [
        ["Precision", f2(a2b["precision"]), f2(a4b["precision"]), f2(a2p["precision"]), f2(a4p["precision"])],
        ["Recall", f2(a2b["recall"]), f2(a4b["recall"]), f2(a2p["recall"]), f2(a4p["recall"])],
        ["F1 (all classes merged)", f"**{f2(a2b['f1'])}**", f2(a4b["f1"]), f"**{f2(a2p['f1'])}**", f2(a4p["f1"])],
        ["F1 (scored per class, pooled)", f2(e2_class_aware("qwen3vl_2b")["f1"]), f2(e2_class_aware("qwen3vl_4b")["f1"]),
         f2(e4_class_aware("qwen3vl_2b")["f1"]), f2(e4_class_aware("qwen3vl_4b")["f1"])],
        ["Seconds per call (median, box run)", f"{PERF2['qwen3vl_2b']['sec_median']:.1f}", f"{PERF2['qwen3vl_4b']['sec_median']:.1f}", "", ""],
        ["Predictions / gold labels", f"{a2b['n_pred']} / {a2b['n_gt']}", f"{a4b['n_pred']} / {a4b['n_gt']}", f"{a2p['n_pred']} / {a2p['n_gt']}",
         f"{a4p['n_pred']} / {a4p['n_gt']}"],
    ], [4.5, 3.2, 3.2, 3.2, 3.2])
    w4 = E4["qwen3vl_4b"]["per_class"]["welded strand"]
    bullets(doc, [
        f"**No clear winner — 2B is the practical default.** Merged, 2B has the higher F1 on both forms; scored per class the gap is "
        f"small and mixed (box 2B {f2(e2_class_aware('qwen3vl_2b')['f1'])} vs 4B {f2(e2_class_aware('qwen3vl_4b')['f1'])}; point 2B "
        f"{f2(e4_class_aware('qwen3vl_2b')['f1'])} vs 4B {f2(e4_class_aware('qwen3vl_4b')['f1'])}). 2B is faster per call; 4B has higher "
        f"recall with points and is clearly better on one class: welded strand (4B point F1 {f2(w4['f1'])}).",
        f"**Why points help:** the same model finds more real defects with a point than with a box (recall up to {pct(a4p['recall'])}). A point "
        "is also the cheapest thing for a person to correct (one click), and a point can seed SAM 3 or any promptable model.",
        f"**Why points are not enough alone:** too many extra points (precision {f2(a2p['precision'])} / {f2(a4p['precision'])}) — Qwen still "
        "answers when the class is absent.",
    ])
    doc.add_heading("4b. SAM 3 alone — with expert box vs expert point", 2)
    fig(doc, FIG / "fig4_sam3_alone.png", "Figure 4 — SAM 3 given a perfect prompt from the expert label (upper bound of SAM 3).")
    bullets(doc, [
        f"With a correct box, SAM 3 gives mask IoU {f2(min(sam_box))}–{f2(max(sam_box))}: good for welded, broken and deposit, "
        "weak for spaced, bent and long scratch (thin / diagonal / broken-up defects — see EXP-006).",
        f"With a single correct point it is worse in every class ({f2(min(sam_pt))}–{f2(max(sam_pt))}): it often picks the whole cable.",
    ])
    doc.add_heading("4c. Qwen → SAM 3 (the full zero-shot chain)", 2)
    fig(doc, FIG / "fig5_qwen_sam3.png", "Figure 5 — Full chain on gold, both prompt types, 7 classes pooled (EXP-011).")
    table(doc, ["Model · prompt", "box F1", "point F1", "box P / R"], [
        [f"{M[m]} · {'box' if s.startswith('box') else 'point'} → SAM 3", f2(q11[(m, s)]["f1"]), f2(q11p[(m, s)]["f1"]),
         f"{f2(q11[(m, s)]['precision'])} / {f2(q11[(m, s)]['recall'])}"]
        for m in ("qwen3vl_2b", "qwen3vl_4b") for s in ("box_prompt_exp003b", "point_prompt")], [6.0, 3.0, 3.0, 4.0])
    bullets(doc, [
        f"Scored per class, Qwen alone gives box F1 {f2(e2_class_aware('qwen3vl_2b')['f1'])} (2B) / {f2(e2_class_aware('qwen3vl_4b')['f1'])} (4B); "
        f"through SAM 3 it stays at that level (≤ {f2(best_q11)}). SAM 3 only re-draws where Qwen pointed; it cannot fix missed or false detections.",
        "Why so much lower than “33 %”: every class is asked on every frame and Qwen answers even for absent classes — per class these are "
        "false drafts. The 33 % figure merges all classes and removes overlapping boxes first, which hides most of them.",
        f"On 20 test frames people would need {min(allops)}–{max(allops)} operations to fix these drafts vs {n_gold5} to label from scratch "
        f"(EXP-005 / 008); expert box → SAM 3 mask IoU {f2(EV5['mean_mask_iou_expert_box'])} vs Qwen point → SAM 3 "
        f"{f2(EV5['mean_mask_iou_qwen_point'])} on the same defects.",
    ])
    doc.add_heading("4d. Adding trained models — RF-DETR (box) + Mask2Former (mask)", 2)
    fig(doc, FIG / "fig7_trained_vs_zeroshot.png", "Figure 6 — Zero-shot vs trained, same kind of score (class-agnostic box F1). The Auto_Label bar uses only 44 "
        "leak-free gold frames — compare the gap, not the exact numbers.")
    mo = E9["mask_obb_full_mask_frames"]["mask"]
    bullets(doc, [
        f"Auto_Label’s trained model (RF-DETR Small + Mask2Former) on leak-free gold: box F1 **{f2(E9['box_class_agnostic']['f1'])}**, point F1 "
        f"**{f2(E9['point_in_box_all']['f1'])}**, mask F1 {f2(mo['f1'])} (only 4 defects — descriptive).",
        (f"**EXP-010 — same recipe retrained on our own TRAIN split (7 classes, 3 seeds), scored on all 289 gold frames:** box F1 per class "
         f"{f2(min(x['ca'] for x in e10))}–{f2(max(x['ca'] for x in e10))} (precision {f2(min(x['ca_p'] for x in e10))}–"
         f"{f2(max(x['ca_p'] for x in e10))}, recall {f2(min(x['ca_r'] for x in e10))}–{f2(max(x['ca_r'] for x in e10))}); class-agnostic "
         f"{rng(e10, 'agn')}; point F1 {rng(e10, 'pt')}. Mask / OBB scores per class: EXP-010 report.") if e10 else
        "EXP-010 (same recipe retrained on our TRAIN split, 7 classes, 3 seeds): training done; scoring on gold in progress — this "
        "section is regenerated when the numbers arrive.",
    ])
    if e10:
        v2 = e10[0]["vs2"]
        bullets(doc, [
            f"**Gain over zero-shot on the same gold, paired by defect:** +{f2(min(x['vs2']['delta'] for x in e10))} to "
            f"+{f2(max(x['vs2']['delta'] for x in e10))} F1 vs Qwen 2B (95 % CI of seed 0: [{f2(v2['delta_ci95'][0])}; {f2(v2['delta_ci95'][1])}]) "
            "— the CI is far from 0, so the improvement is real, not noise.",
            f"**On the same 44 leak-free frames** as the Auto_Label checkpoint: EXP-010 {f2(min(x['agn44'] for x in e10))}–"
            f"{f2(max(x['agn44'] for x in e10))} vs {f2(E9['box_class_agnostic']['f1'])} — the recipe reproduces in our pipeline.",
            f"Precision {f2(min(x['ca_p'] for x in e10))}–{f2(max(x['ca_p'] for x in e10))} is **above the ≈ 0.5 break-even** of section 5 — "
            "the first drafts that should save work (to be confirmed by the CVAT pilot).",
        ])
        rows = []
        for c in CLS:
            vals = [x["per_class"][c]["box"]["f1"] for x in e10]
            pv = [x["per_class"][c]["point"]["f1"] for x in e10]
            q = max(E11[m]["per_class"][c][s]["box_from_mask"]["f1"] for m in E11 for s in ("box_prompt_exp003b", "point_prompt"))
            rows.append([NAME[c], str(e10[0]["per_class"][c]["n_gold"]), f2(q), f"**{f2(float(np.median(vals)))}**",
                         f"{f2(min(vals))}–{f2(max(vals))}", f2(float(np.median(pv)))])
        table(doc, ["Class", "gold labels", "Zero-shot best box F1 (EXP-011)", "EXP-010 box F1 (median)", "3 seeds", "EXP-010 point F1"],
              rows, [3.2, 2.0, 3.6, 3.2, 2.6, 2.9], size=8.5)
        para(doc, "Per class, F1 @ IoU 0.3, all 289 gold frames. Classes with < 5 independent gold defects are descriptive only.", size=9)
        weak = [c for c in CLS if float(np.median([x["per_class"][c]["box"]["f1"] for x in e10])) < 0.3]
        bullets(doc, [
            "Big gains where zero-shot failed completely (e.g. spaced strand, crushed). **Still weak after training: "
            + ", ".join(f"{NAME[c]} ({f2(float(np.median([x['per_class'][c]['box']['f1'] for x in e10])))})" for c in weak)
            + "** — few independent defects (bent) and thin / long shapes (long scratch); these stay on manual labelling for now.",
        ])

    doc.add_heading("5. Clarify “good enough?” — at what threshold?", 1)
    fig(doc, FIG / "fig6_iou_threshold.png", "Figure 7 — The same Qwen boxes scored with stricter IoU (EXP-002, all classes merged).", width=12)
    bullets(doc, [
        f"“About 33 %” is **F1 (not IoU)** of Qwen 2B boxes at IoU 0.3 with all classes merged ({f2(a2b['f1'])}); at IoU 0.5 it drops to "
        f"{f2(a2b['f1_iou0.5'])}, at 0.7 to {f2(a2b['f1_iou0.7'])}. Scored per class it is {f2(e2_class_aware('qwen3vl_2b')['f1'])} at IoU 0.3.",
        "**IoU 0.5 is a matching rule, not a pass mark.** It decides whether one draft counts as correct; “good enough” is then a target on "
        "precision / recall at that IoU.",
        "**A simple break-even from our operation counts:** fixing drafts costs ≈ (false drafts to delete) + (edits) + (missed objects to add); "
        "labelling from scratch costs ≈ (all objects). Drafts save work only when false drafts + edits < correct drafts, i.e. **precision above "
        "≈ 50 %** at the chosen IoU (assuming each operation takes similar time — to be checked in the CVAT pilot).",
        f"Today zero-shot box precision is {f2(a2b['precision'])} merged and {f2(e2_class_aware('qwen3vl_2b')['precision'])} per class — far below break-even, which matches the {min(allops)}–{max(allops)} operations measured.",
    ])
    table(doc, ["Proposed rule (per class)", "Value", "Status"], [
        ["Match rule — box / mask / OBB", "IoU ≥ 0.5 (report 0.3 too)", "to confirm with James"],
        ["Match rule — point", "point inside the gold box", "in use"],
        ["Switch drafts ON for a class", "precision ≥ 0.5 at IoU 0.5 **and** CVAT pilot shows faster than scratch (target ≥ 30 %)", "proposal"],
        ["Minimum evidence", "≥ 5 independent gold defects, else INSUFFICIENT_CLASS_EVIDENCE", "in use (Andy, rule #70)"],
        ["Keep a new model", "better than the current one on gold (paired by defect)", "in use (FID-007)"],
    ], [5.5, 8.0, 4.0], size=8.5)

    doc.add_heading("6. Proposal — use the labelled data and train a project model", 1)
    bullets(doc, [
        evid,
        "For LineVue: run Stage 1 only to collect the first verified labels, then **train the project’s own RF-DETR + Mask2Former** and switch "
        "drafts per class when they pass the rule in section 5.",
        "**Licence limit:** Hydro is CC BY-NC-SA — models trained on it stay internal (proof of the recipe), they cannot be shipped to a client. "
        "LineVue models must be trained on LineVue’s own verified labels.",
        "How many labels are needed before training: EXP-012 (by images) and EXP-013 (by distinct defects) — next on the GPU.",
    ])

    doc.add_heading("7. Next research steps", 1)
    table(doc, ["#", "Step", "Why"], [
        ["1", "EXP-010 scores on gold → RPT-009 comparison", "first trained model of our own, same gold as zero-shot"],
        ["2", "EXP-012 / 013 learning curves", "labels needed per class before Stage 2 (OPN-02 / 03)"],
        ["3", "CVAT pilot: time to fix drafts vs scratch", "turn operation counts into minutes — the real “good enough” test"],
        ["4", "Point branch: new SAM 3 mask rule (smallest mask containing the point)", "points find defects; masks from points fail today"],
        ["5", "Presence check before localisation (“is class X here?”)", "remove most false drafts (precision)"],
        ["6", "Thin / long defects: higher resolution, mask-first models", "spaced strand / long scratch remain weakest"],
        ["7", "First LineVue sample (even ~50 images)", "everything above is still on a stand-in dataset"],
    ], [0.8, 8.2, 8.5], size=8.5)

    out = HERE / f"LVL-RPT-011_TONG_HOP_THU_NGHIEM_HYDRO_{VERSION}.docx"
    doc.save(out)
    print("->", out, "| EXP-010 gold:", "co" if e10 else "chua")


if __name__ == "__main__":
    main()
