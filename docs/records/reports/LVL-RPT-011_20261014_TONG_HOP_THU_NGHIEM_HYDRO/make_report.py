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
from docx.enum.section import WD_ORIENT, WD_SECTION  # noqa: E402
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
        groups.append("Trained here (EXP-010)\n(same 44 frames,\nmedian of 3 runs)")
        vals.append(med(e10, "agn44"))
        cols.append(C3)
        groups.append("Trained here (EXP-010)\n(289 gold frames,\nmedian of 3 runs)")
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


PAIRS = [("qwen3vl_2b", "box_prompt_exp003b"), ("qwen3vl_4b", "box_prompt_exp003b"), ("qwen3vl_2b", "point_prompt"), ("qwen3vl_4b", "point_prompt")]
PERF4 = {m: J(f"experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/results/metrics_{m}.json")["perf"] for m in ("qwen3vl_2b", "qwen3vl_4b")}


def lab(m, s):
    return f"{M[m].replace('Qwen3-VL ', '')} {'box' if s.startswith('box') else 'point'} → SAM 3"


def pool(items):
    """Gop vi mo tp / fp / fn; them so nhan gold (tp + fn)."""
    r = prf(sum(x["tp"] for x in items), sum(x["fp"] for x in items), sum(x["fn"] for x in items))
    r["n_gt"] = r["tp"] + r["fn"]
    return r


def james(m, s, key):
    """Pipeline James (Qwen -> SAM 3, EXP-011) gop 7 lop: key = box / point / mask / obb."""
    pc = E11[m]["per_class"]
    if key == "box":
        return pool([pc[c][s]["box_from_mask"] for c in CLS])
    if key == "point":
        return pool([pc[c][s]["point_from_mask_in_box"] for c in CLS])
    return pool([pc[c][s]["mask_obb_fid005"][key] for c in CLS])


def andy(seed, key):
    """Pipeline Andy (+ RF-DETR + Mask2Former, EXP-010) gop 7 lop tren cung gold 289."""
    pc = E10["seeds"][seed]["gold289"]["per_class"]
    if key in ("box", "point"):
        return pool([pc[c][key] for c in CLS])
    return pool([pc[c]["mask_obb"][key] for c in CLS])


def andy_med(key, field="f1"):
    return float(np.median([andy(s, key)[field] for s in sorted(E10["seeds"])]))


def best_james(key):
    return max(PAIRS, key=lambda ms: james(*ms, key)["f1"])


def fig_chain():
    """So do chuoi James (Q3): anh -> Qwen -> SAM 3 -> luat chon -> dau ra -> cham voi gold. Gold chi o buoc cham."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12", fc=fc, ec=MUTED, lw=1.2))
        ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="top", fontsize=10, weight="bold", color=INK)
        ax.text(x + w / 2, y + h - 0.68, body, ha="center", va="top", fontsize=8.3, color=INK, linespacing=1.35)

    def arrow(x0, y0, x1, y1, ls="-"):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=14, color=MUTED, lw=1.4, ls=ls))

    y, h = 2.75, 2.2
    box(0.1, y, 1.9, h, "1 · Image", "hydro_sim gold frame\n(289 frames)", "#eeeeee")
    box(2.4, y, 2.2, h, "2 · Qwen finds", "asked once per class\nreturns a box\nor a point\n(no expert input)", "#fff2c2")
    box(5.0, y, 2.4, h, "3 · SAM 3 draws", "image + Qwen hint\nbox → 1 mask\npoint → 3 masks,\neach with SAM 3’s own\nconfidence score", "#dbe9f8")
    box(7.8, y, 2.2, h, "4 · Fixed rule", "keep the mask with\nthe highest SAM 3\nscore\n(gold NOT used)", "#dbe9f8")
    box(10.4, y, 2.5, h, "5 · Output", "mask\n→ OBB\n→ box around the mask\n→ point (mask pixel\nnearest its centre)", "#e6f4ea")
    for x0, x1 in ((2.0, 2.4), (4.6, 5.0), (7.4, 7.8), (10.0, 10.4)):
        arrow(x0, y + h / 2, x1, y + h / 2)
    box(5.0, 0.1, 7.9, 2.0, "6 · Scoring — the only step that uses the gold (expert) labels",
        "mask  vs  gold mask        → correct if IoU ≥ 0.3   → mask F1  (105 gold masks)\n"
        "box     vs  gold box          → correct if IoU ≥ 0.3   → box F1   (494 gold boxes)\n"
        "point  vs  gold box          → correct if inside it    → point F1 (494 gold boxes)\n"
        "each class scored separately, then pooled", "#fbe3d6")
    arrow(11.65, y, 11.65, 2.1)
    ax.text(0.1, 1.6, "Expert labels are never\ngiven to Qwen or SAM 3 —\nonly used in step 6.", fontsize=9, color=MUTED, va="top")
    fig.tight_layout()
    fig.savefig(FIG / "fig10_james_chain.png", dpi=170)
    plt.close(fig)


def fig_q1():
    """Q1: F1 theo lop (co xet lop), 2B / 4B x box / point, cung gold 289."""
    ser = [("2B box", [E2["qwen3vl_2b"]["per_class"][NAME[c]]["f1"] for c in CLS]),
           ("4B box", [E2["qwen3vl_4b"]["per_class"][NAME[c]]["f1"] for c in CLS]),
           ("2B point", [E4["qwen3vl_2b"]["per_class"][NAME[c]]["f1"] for c in CLS]),
           ("4B point", [E4["qwen3vl_4b"]["per_class"][NAME[c]]["f1"] for c in CLS])]
    fig, ax = plt.subplots(figsize=(12, 4.0))
    bars(ax, [NAME[c] for c in CLS], ser, [C1, "#8fb8ea", C2, "#f5b08f"], "F1 per class", ylim=1.0)
    ax.legend(frameon=False, fontsize=9, ncol=4)
    ax.set_title("Q1 — Qwen 2B vs 4B, box vs point, each class scored separately (gold v1, 289 frames, IoU 0.3 / point in box)",
                 loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig8_q1_per_class.png", dpi=170)
    plt.close(fig)


def fig_q4():
    """Q4: cung gold 289 — Qwen box rieng · pipeline James tot nhat · pipeline Andy (EXP-010), box / point / mask / OBB."""
    keys = ["box", "point", "mask", "obb"]
    q_alone = [max(e2_class_aware(m)["f1"] for m in M), max(e4_class_aware(m)["f1"] for m in M), -1e-9, -1e-9]   # Qwen khong tao mask / OBB -> 'n/a'
    jam = [james(*best_james(k), k)["f1"] for k in keys]
    an = [andy_med(k) for k in keys]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    bars(ax, ["box", "point", "mask", "OBB"], [("Qwen alone (best of 2B / 4B)", q_alone), ("James: Qwen → SAM 3 (best combination)", jam),
                                               ("Stage 2 trained on expert labels — ceiling (EXP-010, median of 3 runs)", an)],
         [MUTED, C2, C3], "F1 (class-aware, pooled)", ylim=1.0, fmt=lambda v: "n/a" if v < 0 else f2(v))
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.set_title("Q4 — same hydro_sim gold (289 frames): zero-shot vs a model trained on expert labels (ceiling, not chained)",
                 loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig9_q4_gain.png", dpi=170)
    plt.close(fig)


E14 = {(f, m): J(f"experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/results/metrics_{f}_{m}.json")["gold_v1"]["aggregate"]
       for f in ("box", "point") for m in ("qwen3vl_2b", "qwen3vl_4b")}


def rng_of(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return "—"
    lo, hi = min(vals), max(vals)
    return f2(lo) if f2(lo) == f2(hi) else f"{f2(lo)}–{f2(hi)}"


def _j_box():
    return max(james(m, s, "box")["f1"] for m in ("qwen3vl_2b", "qwen3vl_4b") for s in ("box_prompt_exp003b", "point_prompt"))


def master_table(doc):
    """Bang theo quy trinh (Andy #489): Qwen doc lap · SAM 3 doc lap · James (Qwen -> SAM 3) · Andy (+ RF-DETR + Mask2Former) + so sanh.
    Moi o doc tu results/ (V0). O trong = chua do (Andy quyet co lap ke hoach khong); n/a = khong tinh duoc."""
    M2 = ("qwen3vl_2b", "qwen3vl_4b")
    seeds = sorted(E10["seeds"])
    NA, BL = "n/a", ""
    J_BOX = _j_box()
    n6 = sum(v["n_masks"] for v in E6["selection"].values())
    W = [3.2, 2.0, 2.0, 2.0, 2.0, 6.3]

    def q7(m, f):
        return e2_class_aware(m) if f == "box" else e4_class_aware(m)

    def rf(key, field, agn=False):
        if agn:
            return rng_of([E10["seeds"][s]["gold289"]["box_class_agnostic"][field] for s in seeds])
        return rng_of([andy(s, key)[field] for s in seeds])

    def bold_best(vals):
        b = max(vals)
        return [f"**{f2(v)}**" if v == b else f2(v) for v in vals]

    doc.add_heading("Summary tables — one dataset (hydro_sim gold), one scorer, four test set-ups", 1)
    para(doc, "**7 classes** = find the defect **and** name its class (each class scored separately, then pooled). **1 class** = only find "
              "where a defect is (class ignored). Box / mask: correct if IoU ≥ 0.3; point: correct if inside the gold box. **Blank cell = "
              "not measured yet** (a test can be planned); n/a = cannot be computed. Bold = best in the row.", size=9)

    # ---- Bang 1: Qwen doc lap
    doc.add_heading("Table 1 · Qwen alone — 2B vs 4B, box vs point (flowchart box 3)", 2)
    rows = []
    labels = ["2B box", "2B point", "4B box", "4B point"]
    for mode, get, src in (("7 classes", q7, "asked once per class (7 questions)"),
                           ("1 class", lambda m, f: E14[(f, m)], "asked once: “defect on the cable”")):
        for field, name in (("f1", "F1"), ("precision", "Precision"), ("recall", "Recall")):
            vals = [get(m, f)[field] for m in M2 for f in ("box", "point")]
            if field == "f1":
                note = f"best = {labels[int(np.argmax(vals))]}; {src}"
            elif field == "precision":
                note = "below the 0.5 break-even → drafts cost more than they save" if max(vals) < 0.5 else "points pass the 0.5 break-even"
            else:
                note = "points find more defects than boxes" if vals[1] > vals[0] and vals[3] > vals[2] else ""
            rows.append([f"{mode} · **{name}**", *bold_best(vals), note])
    rows.append(["IoU · mAP / AP50", NA, NA, NA, NA, "Qwen returns no mask and no usable confidence score"])
    table(doc, ["Metric", "2B box", "2B point", "4B box", "4B point", "Comment"], rows, W, size=8)
    para(doc, "**Reading:** points beat boxes; 2B ≈ 4B. Asking once without classes is far more precise than asking class by class. "
              "Sources: EXP-002 (box, 7 classes), EXP-004 (point, 7 classes), EXP-014 (1 class).", size=9)

    # ---- Bang 2: SAM 3 doc lap
    doc.add_heading("Table 2 · SAM 3 alone — expert hint, box vs point (flowchart box 4)", 2)
    P6s = E6["per_class"]

    def wmean(form, key, sub=None):
        n = sum(P6s[c][form]["n"] for c in CLS)
        get = (lambda c: P6s[c][form][key][sub]) if sub else (lambda c: P6s[c][form][key])
        return sum(get(c) * P6s[c][form]["n"] for c in CLS) / n

    def rngc(form, key):
        return rng_of([P6s[c][form][key] for c in CLS])

    rows = [
        ["1 class · **mask IoU** (mean, all masks)", f"**{f2(wmean('box', 'mask_iou_mean'))}**", f2(wmean("point", "mask_iou_mean")),
         "a box hint gives clearly better masks than one point"],
        ["1 class · masks with IoU ≥ 0.5", pct(wmean("box", "mask_iou_ge_0.5")), pct(wmean("point", "mask_iou_ge_0.5")), ""],
        ["1 class · gain vs “fill the box”", f"{wmean('box', 'sam_minus_box_fill', 'mean'):+.2f}", NA, "on average SAM 3 is tighter than the box itself"],
        ["7 classes · **mask IoU** (range over classes)", rngc("box", "mask_iou_mean"), rngc("point", "mask_iou_mean"),
         "compact defects good, thin / long defects poor — the shape decides"],
        ["F1 · Precision · Recall · mAP", NA, NA, "one hint = one mask: no false or missed objects to count"],
    ]
    table(doc, ["Metric", "expert box → SAM 3", "expert point → SAM 3", "Comment"], rows, [5.0, 3.2, 3.2, 6.1], size=8)
    para(doc, f"**Reading:** SAM 3’s best case. Hints come from the expert labels (the point is computed from the expert mask), so all remaining "
              f"error is SAM 3’s own. Data: hydro_sim **TRAIN**, {n6} expert masks (EXP-006) — not the gold set. Classes do not change "
              "SAM 3’s input; the 7-class row only splits the same results by class.", size=9)

    # ---- Ket luan quan trong (Andy #500): SAM 3 nhan box tot hon point — 3 bang chung doc tu results/
    def jm_e2e(m, s):
        per = [(E11[m]["per_class"][c][s]["mask_obb_fid005"]["counts"]["n_gold"], E11[m]["per_class"][c][s]["mask_obb_fid005"]["mask"]["e2e_iou"])
               for c in CLS if E11[m]["per_class"][c][s]["mask_obb_fid005"]["counts"]["n_gold"]]
        return sum(a * b for a, b in per) / sum(a for a, _ in per)

    n_box_better = sum(P6s[c]["box"]["mask_iou_mean"] > P6s[c]["point"]["mask_iou_mean"] for c in CLS)
    doc.add_heading("Key finding · SAM 3 makes better masks from a box than from a point", 2)
    table(doc, ["Evidence", "Data", "box hint → SAM 3 mask", "point hint → SAM 3 mask"], [
        ["EXP-006 · SAM 3 alone, expert hint (Table 2)", f"{n6} masks, TRAIN",
         f"mean IoU **{f2(wmean('box', 'mask_iou_mean'))}** · {pct(wmean('box', 'mask_iou_ge_0.5'))} of masks ≥ 0.5",
         f"mean IoU {f2(wmean('point', 'mask_iou_mean'))} · {pct(wmean('point', 'mask_iou_ge_0.5'))} ≥ 0.5"],
        ["EXP-006 · per class", "7 classes", f"**box better in {n_box_better} / 7 classes**",
         ", ".join(f"{NAME[c]} {f2(P6s[c]['box']['mask_iou_mean'])} vs {f2(P6s[c]['point']['mask_iou_mean'])}" for c in ("welded_strand", "long_scratch"))],
        ["EXP-005 / 008 · same defects, same SAM 3", f"{EV5['n_objects_with_gold_mask']} defects, 20 DEV frames",
         f"expert box **{f2(EV5['mean_mask_iou_expert_box'])}** · Qwen box {f2(EV5['mean_mask_iou_qwen_box'])}",
         f"expert point {f2(EV5['mean_mask_iou_expert_point'])} · Qwen point {f2(EV5['mean_mask_iou_qwen_point'])}"],
        ["EXP-011 · James pipeline on gold (Table 3), Qwen 2B / 4B", "105 gold masks",
         f"mask F1 **{f2(james('qwen3vl_2b', 'box_prompt_exp003b', 'mask')['f1'])} / {f2(james('qwen3vl_4b', 'box_prompt_exp003b', 'mask')['f1'])}** · "
         f"end-to-end IoU **{f2(jm_e2e('qwen3vl_2b', 'box_prompt_exp003b'))} / {f2(jm_e2e('qwen3vl_4b', 'box_prompt_exp003b'))}**",
         f"mask F1 {f2(james('qwen3vl_2b', 'point_prompt', 'mask')['f1'])} / {f2(james('qwen3vl_4b', 'point_prompt', 'mask')['f1'])} · "
         f"end-to-end IoU {f2(jm_e2e('qwen3vl_2b', 'point_prompt'))} / {f2(jm_e2e('qwen3vl_4b', 'point_prompt'))}"],
    ], [4.6, 3.0, 5.0, 4.9], size=8)
    bullets(doc, [
        "**Why:** one point sits on the defect, a strand and the whole cable at once; SAM 3 returns 3 masks and the fixed rule (highest SAM 3 "
        "score) often keeps the whole cable (Figure 3a). A box also gives the size, so SAM 3 stays inside it.",
        "**Consequence for the pipeline:** use **points to find** defects (Qwen points are more accurate — Table 1) and **boxes to draw** "
        "masks with SAM 3.",
        "**Limit:** points were tested with one point and the current mask-selection rule only. The right mask is often among the 3 but not "
        "chosen — a different selection rule or extra positive / negative points might close the gap (**not yet measured**).",
    ])

    # ---- Andy #504: mask la goc — loi / hai (so doc tu results/)
    jb_pt = [james(m, "point_prompt", "box")["f1"] for m in M2]
    q_box = [e2_class_aware(m)["f1"] for m in M2]
    q1_pt_p = max(E14[("point", m)]["precision"] for m in M2)
    doc.add_heading("Design note · the mask is the single source; box, point and OBB are derived from it — benefits and risks", 2)
    para(doc, "**Purpose:** one source of truth for the defect’s shape. Every model (Qwen + SAM 3, Mask2Former, later models) outputs the "
              "same label set — mask, box (around the mask), point (mask pixel nearest its centre), OBB (smallest rotated box) — with the same "
              "geometry rule, so models are comparable and labels in CVAT are consistent. Required outputs: OBB (James slides 1–2 “mask → OBB”, "
              "decision 25), box + point (FID-002 v1.1).", size=9)
    table(doc, ["", "Point", "Evidence / example"], [
        ["**Benefit**", "Consistent across models", "same box / point / OBB rule for every model → fair comparison, uniform CVAT labels"],
        ["**Benefit**", "OBB only possible from a mask", "the defect’s angle is known only from its mask"],
        ["**Benefit**", "Tighter box", "box around the mask follows the defect; Qwen’s own boxes often cover the whole cable"],
        ["**Benefit**", "Point always on the defect", "“mask pixel nearest the centre” stays on curved / thin defects"],
        ["**Benefit**", "Fix once", "a person corrects the mask → box, point, OBB follow automatically"],
        ["**Risk**", "One bad mask breaks everything",
         f"point hint → SAM 3 often draws the whole cable: box from that mask F1 {f2(jb_pt[0])} / {f2(jb_pt[1])} is **worse** than Qwen’s own "
         f"box {f2(q_box[0])} / {f2(q_box[1])} (Table 3, 2B / 4B)"],
        ["**Risk**", "No mask → no label", "if SAM 3 fails (bad hint, very thin defect), box and point are lost too"],
        ["**Risk**", "Thin / long defects", f"mask IoU {f2(min(P6s[c]['box']['mask_iou_mean'] for c in ('long_scratch', 'spaced_strand', 'bent_strand')))}–"
                                         f"{f2(max(P6s[c]['box']['mask_iou_mean'] for c in ('long_scratch', 'spaced_strand', 'bent_strand')))} even with the expert box "
                                         "(Table 2) → OBB and box poor too"],
        ["**Risk**", "Multi-part masks", "OBB ambiguous → flagged `obb_multi_part`"],
        ["**Risk**", "Good information discarded", f"Qwen’s own point (1 class, precision {f2(q1_pt_p)}) can be better than the point "
                                                   "derived from a broken SAM 3 mask, but is replaced"],
    ], [2.2, 4.3, 11.0], size=8)
    bullets(doc, [
        "**Already mitigated:** in Stage 2 the box comes from RF-DETR, not from the mask (EXP-010); every label records its source "
        "(`point_source`), and masks carry flags (`outside_ratio`, `n_parts`, `MASK_DISAGREE`).",
        "**Proposed (not yet measured):** fallback when the mask is flagged (spills far outside the hint box, too large, several parts) → keep "
        "Qwen’s own box / point instead of deriving them from the mask — “mask is the source” only when the mask can be trusted. Can be "
        "measured on stored EXP-011 results, CPU only.",
    ])

    # ---- Bang 3: James
    doc.add_heading("Table 3 · James pipeline — Qwen → SAM 3 (flowchart boxes 3 → 4 → 5)", 2)
    rows = []
    for out, key in (("mask", "mask"), ("OBB", "obb"), ("box from mask", "box"), ("point from mask", "point")):
        for field, name in (("f1", "F1"), ("precision", "Precision"), ("recall", "Recall")):
            vals = [james(m, s, key)[field] for m in M2 for s in ("box_prompt_exp003b", "point_prompt")]
            note = ""
            if key == "mask" and field == "f1":
                note = "the mask is this pipeline’s product — far below usable"
            elif key == "mask" and field == "precision":
                note = "every false Qwen answer becomes a false mask"
            elif key == "box" and field == "f1":
                note = (f"same as Qwen alone ({f2(e2_class_aware('qwen3vl_2b')['f1'])} / {f2(e2_class_aware('qwen3vl_4b')['f1'])})"
                        " — SAM 3 adds nothing")
            rows.append([f"7 classes · SAM 3 {out} · **{name}**", *bold_best(vals), note])
    def j_mo(m, s, c):
        return E11[m]["per_class"][c][s]["mask_obb_fid005"]

    def e2e(get):
        """IoU mask dau-cuoi gop: trung binh theo so mask gold cua tung lop (sot = 0)."""
        per = [(get(c)["counts"]["n_gold"], get(c)["mask"]["e2e_iou"]) for c in CLS if get(c)["counts"]["n_gold"]]
        return sum(a * b for a, b in per) / sum(a for a, _ in per)

    js = [(m, s) for m in M2 for s in ("box_prompt_exp003b", "point_prompt")]
    rows.append(["7 classes · SAM 3 mask · **IoU, all 105 gold masks** (end-to-end: missed = 0)",
                 *[f2(e2e(lambda c, m=m, s=s: j_mo(m, s, c))) for m, s in js],
                 "the overall mask quality; does **not** penalise extra (false) masks — read with mask F1"])
    rows.append(["7 classes · SAM 3 mask · IoU of **matched masks only** (median per class, range) · n matched / 105",
                 *[f"{rng_of([j_mo(m, s, c)['mask'].get('median_iou_tp') for c in CLS])} (n {sum(j_mo(m, s, c)['mask']['tp'] for c in CLS)})"
                   for m, s in js],
                 "only masks already matched (IoU ≥ 0.3) are counted, few per class (some classes 1–2) → looks high; "
                 "means “when SAM 3 hits a defect, the shape is fair”, not overall quality"])
    rows.append(["7 classes · mAP / AP50", NA, NA, NA, NA, "no usable confidence score"])
    for name in ("mask F1 · P · R", "OBB F1", "box / point F1", "mask IoU"):
        rows.append([f"1 class · {name}", BL, BL, BL, BL, "**not measured** — Qwen asked once (EXP-014) → SAM 3"])
    table(doc, ["SAM 3 output · metric", "SAM 3 ← Qwen 2B box", "SAM 3 ← Qwen 2B point", "SAM 3 ← Qwen 4B box", "SAM 3 ← Qwen 4B point", "Comment"], rows, W, size=8)
    para(doc, "**Every number in this table is scored on SAM 3’s output** (its mask, and the OBB / box / point derived from that mask); the column says which Qwen hint SAM 3 received. **Reading:** with classes, the James pipeline is limited by Qwen’s detections; SAM 3 cannot fix them. The 1-class version is the "
              "open question (Qwen alone without classes reaches F1 0.46–0.49 with points — Table 1). Source: EXP-011 (105 gold masks).", size=9)

    # ---- Bang 4: Andy
    doc.add_heading("Table 4 · Stage 2 models alone — RF-DETR (box) + Mask2Former (mask), trained directly on expert labels — no Qwen / SAM 3 in front (ceiling) (flowchart boxes 12 → 13)", 2)
    rows = []
    for field, name in (("f1", "F1"), ("precision", "Precision"), ("recall", "Recall")):
        note = {"f1": f"7–10× the James pipeline on the same gold (James best box {f2(J_BOX)})",
                "precision": "box drafts above the 0.5 break-even", "recall": "about half the defects still missed"}[field]
        rows.append([f"7 classes · **{name}**", rf("box", field), rf("point", field), rf("mask", field), rf("obb", field), note])
    def a_mo(s, c):
        return E10["seeds"][s]["gold289"]["per_class"][c]["mask_obb"]

    def a_e2e(s):
        per = [(a_mo(s, c)["counts"]["n_gold"], a_mo(s, c)["mask"]["e2e_iou"]) for c in CLS if a_mo(s, c)["counts"]["n_gold"]]
        return sum(a * b for a, b in per) / sum(a for a, _ in per)

    rows.append(["7 classes · mask · **IoU, all 105 gold masks** (end-to-end: missed = 0)", NA, NA, rng_of([a_e2e(s) for s in seeds]), NA,
                 "overall mask quality; not penalising false masks — read with mask F1"])
    rows.append(["7 classes · mask · IoU of **matched masks only** (median per class, range) · n matched / 105", NA, NA,
                 f"{rng_of([a_mo(s, c)['mask'].get('median_iou_tp') for s in seeds for c in CLS])} (n "
                 f"{min(sum(a_mo(s, c)['mask']['tp'] for c in CLS) for s in seeds)}–{max(sum(a_mo(s, c)['mask']['tp'] for c in CLS) for s in seeds)})",
                 NA, "shape is good when a defect is found; few matches per class"])
    rows.append(["7 classes · mAP / AP50", BL, BL, BL, BL, "**not measured** — needs inference without score threshold"])
    for field, name in (("f1", "F1"), ("precision", "Precision"), ("recall", "Recall")):
        rows.append([f"1 class · **{name}**", rf("box", field, agn=True), BL, BL, BL,
                     "box = same 7-class model scored ignoring the class; point / mask / OBB **not measured** (re-score, no GPU)"
                     if field == "f1" else ""])
    rows.append(["1 class · mAP / AP50", BL, BL, BL, BL, "**not measured**"])
    table(doc, ["Metric", "box", "point", "mask", "OBB", "Comment"], rows, W, size=8)
    para(doc, "**Reading:** values = range of 3 training runs (Mask2Former run 3 is much weaker). Trained on the **expert** TRAIN labels "
              "(stand-in for verified labels) — the real loop (James drafts → people fix → retrain) has not been run. RF-DETR-Seg (second mask "
              "model) is not listed: its masks were not stored. Source: EXP-010.", size=9)

    # ---- Bang 5: so sanh
    doc.add_heading("Table 5 · Side by side — best measured F1 per set-up (box unless stated)", 2)
    best1 = max(E14[(f, m)]["f1"] for f in ("box", "point") for m in M2)
    rows = [
        ["7 classes", f2(max(q7(m, f)["f1"] for m in M2 for f in ("box", "point"))) + " (point)", f2(J_BOX), rf("box", "f1"),
         "with classes, only a trained model is usable — chained result not measured (Table 6)"],
        ["1 class", f2(best1) + " (point)", BL, rf("box", "f1", agn=True),
         "ceiling still best; James 1-class not measured; Qwen point alone already above break-even"],
    ]
    table(doc, ["Mode", "Qwen alone", "James (Qwen → SAM 3)", "Stage 2 on expert labels (ceiling)", "Comment"], rows, [2.2, 3.0, 3.6, 3.0, 5.7], size=8)
    para(doc, "SAM 3 alone is not in this table: expert hints on TRAIN images, scored by mask IoU (Table 2).", size=8)

    # ---- Bang 6: toan bo pipeline (chua chay)
    doc.add_heading("Table 6 · Full pipeline — James drafts → people fix → train RF-DETR + Mask2Former → score on gold", 2)
    rows = []
    for row, labels_used, status in (("Floor", "James drafts, **not corrected**", "not measured — no people needed (GPU, several hours)"),
                                     ("Real", "James drafts **corrected by people** in CVAT (pilot)", "not measured — needs the CVAT pilot (FID-006 step 2b)"),
                                     ("Ceiling", "expert labels", "measured = Table 4")):
        ceil = row == "Ceiling"
        rows.append([f"**{row}** · 7 classes", labels_used, rf("box", "f1") if ceil else BL, rf("mask", "f1") if ceil else BL, status])
        rows.append([f"**{row}** · 1 class", labels_used, rf("box", "f1", agn=True) if ceil else BL, BL, status if not ceil else "box measured; mask not yet"])
    table(doc, ["Row · mode", "Training labels", "box F1", "mask F1", "Comment"], rows, [3.0, 4.8, 2.0, 2.0, 5.7], size=8)
    para(doc, "**Reading:** this is the pipeline James and Andy describe together. Only the ceiling exists today; the real result will sit "
              "between floor and ceiling. Floor first (no people needed), then the CVAT pilot.", size=9)


def main():
    FIG.mkdir(exist_ok=True)
    fig_point_obb()
    fig_2b_4b()
    fig_sam3()
    fig_qwen_sam3()
    fig_threshold()
    e10 = fig_trained()
    if not e10:
        raise SystemExit("v0.2 can EXP-010 eval_full.json (cau hoi 4)")
    fig_q1()
    fig_q4()
    fig_chain()

    a2b, a4b = E2["qwen3vl_2b"]["aggregate"], E2["qwen3vl_4b"]["aggregate"]
    a2p, a4p = E4["qwen3vl_2b"]["aggregate"], E4["qwen3vl_4b"]["aggregate"]
    ca = {(m, f): (e2_class_aware(m) if f == "box" else e4_class_aware(m)) for m in M for f in ("box", "point")}
    P6 = E6["per_class"]
    cst = SPLIT["class_split_table"]
    pcg = {c: E2["qwen3vl_2b"]["per_class"][NAME[c]] for c in CLS}
    sam_box = {c: P6[c]["box"]["mask_iou_mean"] for c in CLS}
    sam_pt = {c: P6[c]["point"]["mask_iou_mean"] for c in CLS}
    n6 = sum(v["n_masks"] for v in E6["selection"].values())
    allops = [ops(E5["models"][k]) for k in E5["models"]] + [E8["models"][k]["operations_total"] for k in E8["models"]]
    n_gold5 = E5["models"]["qwen3vl_2b"]["n_gold"]
    jb = best_james("box")
    J_box, J_pt, J_mask, J_obb = (james(*best_james(k), k) for k in ("box", "point", "mask", "obb"))
    A = {k: andy_med(k) for k in ("box", "point", "mask", "obb")}
    Ap = {k: andy_med(k, "precision") for k in ("box", "mask")}
    n_mask_gt = andy("0", "mask")["n_gt"]
    seeds = sorted(E10["seeds"])
    vs2 = E10["seeds"]["0"]["gold289"]["vs_stage1"]["qwen3vl_2b"]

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
    p.add_run("Four questions, one dataset (hydro_sim), one scorer — what works and what problem each step shows").font.size = Pt(13)

    # ------------------------------------------------------------------ 0. cach doc
    doc.add_heading("How to read this report", 1)
    bullets(doc, [
        f"**One dataset for every question:** hydro_sim (Hydro power-line cables, public stand-in for LineVue). Scoring set = **gold v1: "
        f"{a2b['n_frames']} frames / {a2b['n_gt']} expert labels** from VAL, frozen, never trained on. Masks / OBB are scored on the gold "
        f"labels that have an expert mask ({n_mask_gt}).",
        "**One scorer — three numbers, all between 0 and 1 (1.00 = perfect):** a draft is **correct** when it matches a gold label "
        "(box: overlap IoU ≥ 0.3; point: inside the gold box). **Precision** = correct drafts ÷ all drafts (how much of the output is right). "
        "**Recall** = gold labels found ÷ all gold labels (how much is found). **F1** = one number combining both (high only when both are high).",
        "**Per class, then pooled:** each class is scored on its own (a “deposit” draft only counts if a gold label is “deposit”); the "
        "correct / false / missed counts of the 7 classes are then added up and one precision / recall / F1 is computed from the totals.",
        "**Break-even:** drafts save labelling work only when at least half of them are correct — **precision ≈ 0.50** (section 5).",
        "Every number is read by script from the experiment results (LVL-EXP folders) — none typed by hand.",
    ])
    ex_q, ex_a = e2_class_aware("qwen3vl_2b"), andy("0", "box")
    table(doc, ["Example — boxes on the 289 gold frames", "correct", "false", "missed", "Precision", "Recall", "F1"], [
        [name, str(r["tp"]), f"{r['fp']:,}", str(r["fn"]), f"{f2(r['precision'])} = {r['tp']} ÷ {r['tp'] + r['fp']:,}",
         f"{f2(r['recall'])} = {r['tp']} ÷ {r['tp'] + r['fn']}", f"**{f2(r['f1'])}**"]
        for name, r in (("Qwen 2B alone (zero-shot)", ex_q), ("Trained model (Andy pipeline, run 1)", ex_a))],
        [4.6, 1.5, 1.5, 1.5, 3.0, 2.9, 1.5], size=8.5)
    fig(doc, ROOT / "docs/records/reports/LVL-RPT-004_20261011_LUU_DO_DU_AN/figs/luu_do_v3_en.png",
        "Figure 1 — Project flowchart (LVL-RPT-004, from James’s slides). The four questions test boxes 3, 4, 3 → 4 → 5 and 12–13.", width=17)
    table(doc, ["Question", "Flowchart boxes", "Experiment", "Data"], [
        ["Q1 · Qwen 2B vs 4B, box vs point", "3 (VLM finds items)", "EXP-002 (box) · EXP-004 (point)", f"gold {a2b['n_frames']} frames"],
        ["Q2 · SAM 3 alone: what goes in, what comes out", "4 (SAM 3 makes masks)", "EXP-003 · EXP-006", f"TRAIN, {n6} expert masks"],
        ["Q3 · James pipeline: Qwen box / point → SAM 3", "3 → 4 → 5 (cold start)", "EXP-011 (+ EXP-005 / 008 effort)", f"gold {a2b['n_frames']} frames"],
        ["Q4 · Stage 2 models (RF-DETR + Mask2Former) on expert labels — ceiling; James → Stage 2 not yet run", "12 → 13 (Stage 2)", "EXP-010 (+ EXP-009 reference)", f"gold {a2b['n_frames']} frames"],
    ], [5.4, 3.6, 4.6, 3.9], size=8.5)

    # ------------------------------------------------------------------ tom tat
    doc.add_heading("Answers in one page", 1)
    table(doc, ["Question", "Answer (numbers)", "Problem it shows"], [
        ["Q1 · 2B vs 4B, box vs point",
         f"Per class: box 2B **{f2(ca[('qwen3vl_2b', 'box')]['f1'])}** / 4B **{f2(ca[('qwen3vl_4b', 'box')]['f1'])}** · point 2B "
         f"**{f2(ca[('qwen3vl_2b', 'point')]['f1'])}** / 4B **{f2(ca[('qwen3vl_4b', 'point')]['f1'])}**. Points find more defects "
         f"(recall {pct(a4p['recall'])} vs box {pct(a4b['recall'])}, 4B). No clear winner.",
         f"Qwen answers even when the class is absent → precision only {f2(min(v['precision'] for v in ca.values()))}–"
         f"{f2(max(v['precision'] for v in ca.values()))}."],
        ["Q2 · SAM 3 alone",
         f"In: image + 1 expert box (or 1 point). Out: mask → OBB. Mask IoU with a box {f2(min(sam_box.values()))}–{f2(max(sam_box.values()))} "
         f"per class; with a point {f2(min(sam_pt.values()))}–{f2(max(sam_pt.values()))}.",
         "Good on compact defects, weak on thin / long ones. From a single point it often returns the whole cable."],
        ["Q3 · James pipeline",
         f"Best combination ({lab(*jb)}): box F1 **{f2(J_box['f1'])}**, mask F1 **{f2(J_mask['f1'])}**; ~ the same as Qwen alone.",
         f"SAM 3 only redraws where Qwen pointed — it cannot remove false drafts. Fixing drafts = {min(allops)}–{max(allops)} operations "
         f"vs {n_gold5} from scratch (20 frames)."],
        ["Q4 · Stage 2 models (ceiling)",
         f"Trained on expert labels: box **{f2(A['box'])}**, point {f2(A['point'])}, mask {f2(A['mask'])}, OBB {f2(A['obb'])} "
         f"(median of 3 training runs) vs James {f2(J_box['f1'])} / {f2(J_pt['f1'])} / {f2(J_mask['f1'])} / {f2(J_obb['f1'])}. "
         "This is the ceiling — the chained pipeline (James → people fix → train) has **not been run**.",
         "Trained on expert labels (ceiling). Still weak: bent strand, long scratch. The loop (drafts → people fix → retrain) is not yet "
         "run end to end; label count needed = EXP-012 / 013 (running)."],
    ], [3.3, 7.4, 6.8], size=8.5)

    master_table(doc)

    # ------------------------------------------------------------------ Q1
    doc.add_heading("Q1. Qwen 2B vs 4B — box and point on the same gold", 1)
    para(doc, "**Tested:** box 3 of the flowchart. For every frame and every one of the 7 classes, Qwen is asked “find <class>” and returns "
              "boxes (EXP-002) or points (EXP-004). Same 289 frames, same prompts, same scorer.")
    fig(doc, FIG / "fig8_q1_per_class.png", "Figure 2 — F1 per class. Bars near 0 = drafts not usable for that class.")
    table(doc, ["", "2B box", "4B box", "2B point", "4B point"], [
        ["F1 per class, pooled", f"**{f2(ca[('qwen3vl_2b', 'box')]['f1'])}**", f"**{f2(ca[('qwen3vl_4b', 'box')]['f1'])}**",
         f"**{f2(ca[('qwen3vl_2b', 'point')]['f1'])}**", f"**{f2(ca[('qwen3vl_4b', 'point')]['f1'])}**"],
        ["Precision / recall (per class)", *[f"{f2(ca[(m, f)]['precision'])} / {f2(ca[(m, f)]['recall'])}"
                                             for f in ("box", "point") for m in ("qwen3vl_2b", "qwen3vl_4b")]],
        ["F1, all classes merged (old “33 %”)", f2(a2b["f1"]), f2(a4b["f1"]), f2(a2p["f1"]), f2(a4p["f1"])],
        ["Recall, all classes merged", pct(a2b["recall"]), pct(a4b["recall"]), pct(a2p["recall"]), pct(a4p["recall"])],
    ], [5.3, 3.0, 3.0, 3.0, 3.0], size=8.5)
    w4 = E4["qwen3vl_4b"]["per_class"]["welded strand"]
    para(doc, "**Problems seen:**")
    bullets(doc, [
        f"**False drafts dominate.** Qwen does not say “not here”: per class only {pct(min(v['precision'] for v in ca.values()))}–"
        f"{pct(max(v['precision'] for v in ca.values()))} of drafts are right (precision). Merging the classes (the old 33 %) hides most of them.",
        f"**Points find more, but also add more.** Recall rises to {pct(a4p['recall'])} (4B point) but false points rise too.",
        f"**Only one class is usable zero-shot:** welded strand, 4B point F1 {f2(w4['f1'])}. Every other class stays ≤ "
        f"{f2(max(src[m]['per_class'][NAME[c]]['f1'] for src in (E2, E4) for m in M for c in CLS if c != 'welded_strand'))}.",
    ])
    para(doc, f"**Answer:** on the same data, 2B and 4B are close — no model wins on every form (box 2B {f2(ca[('qwen3vl_2b', 'box')]['f1'])} "
              f"vs 4B {f2(ca[('qwen3vl_4b', 'box')]['f1'])}; point 2B {f2(ca[('qwen3vl_2b', 'point')]['f1'])} vs 4B "
              f"{f2(ca[('qwen3vl_4b', 'point')]['f1'])}). Points find more defects but carry no extent (they need SAM 3 or a box to become a "
              "label); neither form is good enough alone.")

    # ------------------------------------------------------------------ Q2
    S0 = J("experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/results/s0.json")["point_1"]["per_prompt"][0]["iou_scores"]
    S0PX = J("experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/results/fig_info.json")["s0"]["point_chosen_px"][0]
    order = sorted(CLS, key=lambda c: -sam_box[c])
    doc.add_heading("Q2. SAM 3 on its own — what goes in, what it does, what comes out", 1)
    para(doc, f"**Purpose:** measure SAM 3 alone (flowchart box 4), separated from Qwen’s errors (box 3). SAM 3 gets a hint that is "
              f"**certainly correct** (taken from the expert labels), so every remaining error is SAM 3’s own — its best case. "
              f"Data: **hydro_sim TRAIN split** (not the gold set), all {n6} defects that have an expert mask (EXP-006).")
    doc.add_heading("1 · Input", 2)
    table(doc, ["Input", "Where it comes from (hydro_sim TRAIN)"], [
        ["the **image**", "the hydro_sim photo itself"],
        ["hint A: **one box** (x1, y1, x2, y2)", "the expert box label — exists in Hydro"],
        ["hint B: **one point** (x, y)", "**not in Hydro** — computed from the expert mask: the mask pixel nearest the mask’s centre "
                                         "(always on the defect)"],
    ], [5.5, 12.0], size=8.5)
    doc.add_heading("2 · What SAM 3 does (same mechanism for box and point)", 2)
    table(doc, ["Step", "What happens"], [
        ["1. Read the image", "SAM 3 encodes the **whole image once** into features (colour, texture, edges of every region). "
                              "It does not search for defects by itself — finding is Qwen’s job."],
        ["2. Read the hint", "The box gives **position + size** (2 corners); the point gives **position only** (1 coordinate)."],
        ["3. Draw the mask", "SAM 3 combines the hint with the image features and decides, for every pixel at once, whether it belongs "
                             "to the hinted object. The **shape always comes from the image**; the hint only says where (and, for a box, how big)."],
        ["Box → 1 mask", "Box prompt is run with one output (`multimask_output = False`)."],
        ["Point → 3 masks", "One point is ambiguous (the defect? a strand? the whole cable? — the point lies on all of them). SAM 3 has "
                            "**3 fixed outputs** for this case (`multimask_output = True`); each mask comes with SAM 3’s **own confidence "
                            "score**. Our fixed rule keeps the mask with the **highest score** (FID-004). The 3 masks are not ordered by size."],
    ], [3.5, 14.0], size=8.5)
    doc.add_heading("3 · Output and scoring", 2)
    table(doc, ["", "What"], [
        ["Output", "the defect’s outline (**mask**) → rotated box (**OBB**), made by SAM 3"],
        ["Role of the expert mask", "used **only outside SAM 3**: (a) **before** — to compute the point hint; (b) **after** — as the answer "
                                    "key for **mask IoU** = overlapping pixels ÷ pixels of both masks together (1.00 = identical). "
                                    "It is never given to SAM 3."],
        ["Simple baseline", "“fill the box”: take the expert box itself as the mask, scored the same way — shows whether SAM 3 adds anything"],
    ], [4.0, 13.5], size=8.5)
    fig(doc, ROOT / "experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/figs/fig2_s0_point.png",
        f"Figure 3a — One expert point (yellow) → SAM 3 returns 3 masks with its own scores {', '.join(f2(s) for s in S0)}. "
        f"The rule keeps the highest score ({f2(max(S0))}) = the whole cable ({S0PX:,} px), not the defect (left).", width=17)
    doc.add_heading("4 · Results", 2)
    fig(doc, FIG / "fig4_sam3_alone.png", f"Figure 3b — Mask IoU between the SAM 3 mask and the expert mask, mean per class ({n6} masks, "
        "TRAIN, EXP-006). Blue: hint = expert box. Orange: hint = one point computed from the expert mask.")
    table(doc, ["Class", "masks tested", "SAM 3 mask IoU (box hint)", "box filled IoU", "SAM 3 gain", "SAM 3 mask IoU (point hint)"], [
        [NAME[c], str(P6[c]["box"]["n"]), f"**{f2(sam_box[c])}**", f2(P6[c]["box"]["baseline_box_fill"]["mask_iou_mean"]),
         f"{P6[c]['box']['sam_minus_box_fill']['mean']:+.2f}", f2(sam_pt[c])] for c in order], [3.0, 2.2, 3.4, 2.6, 2.3, 4.0], size=8.5)
    para(doc, "**How to read:** each number is the mean over the masks tested in that class. “SAM 3 gain” = SAM 3 mask IoU − box filled "
              "IoU (mask by mask, then averaged). **Point-hint IoU is computed on the one mask the rule kept** (highest SAM 3 score among "
              "the 3) — not on the smallest, middle or largest one; in Figure 3a that kept mask is the whole cable.", size=9)
    para(doc, "**Problems seen:**")
    bullets(doc, [
        f"**SAM 3 works on compact defects, fails on thin or long ones — even with the expert box:** {NAME[order[0]]} "
        f"{f2(sam_box[order[0]])} vs {NAME[order[-1]]} {f2(sam_box[order[-1]])}. For "
        + " and ".join(NAME[c] for c in CLS if P6[c]["box"]["sam_minus_box_fill"]["ci95"][0] <= 0)
        + " SAM 3 is not clearly better than filling the box.",
        "**One point gives worse masks than a box in every class** (e.g. " + ", ".join(
            f"{NAME[c]} {f2(sam_box[c])} → {f2(sam_pt[c])}" for c in ("welded_strand", "long_scratch")) + "): the kept mask is often the whole "
        "cable. The right mask is often among the 3 but not chosen — a different selection rule or extra points could fix it (not yet tested).",
    ])
    para(doc, "**Answer:** with a correct box, SAM 3 draws good masks only for the compact classes (" + ", ".join(
        f"{NAME[c]} {f2(sam_box[c])}" for c in order[:3]) + "); thin or long defects stay poor. With one point it is worse in every class, so "
        "for SAM 3 **use boxes, not points**. In the real pipeline the hint comes from Qwen, not from the expert → Q3.")

    # ------------------------------------------------------------------ Q3
    doc.add_heading("Q3. James’s cold-start pipeline — Qwen box / point straight into SAM 3", 1)
    para(doc, "**Tested:** boxes 3 → 4 → 5. Qwen’s own box or point (no human in between) is the prompt for SAM 3; every output is "
              "converted to box / point / mask / OBB and scored on the same gold (EXP-011). Human effort measured separately on 20 frames "
              "(EXP-005 box, EXP-008 point).")
    fig(doc, FIG / "fig10_james_chain.png", "Figure 4a — James’s chain and how it is scored. The expert labels are used only in step 6 (scoring).", width=17)
    fig(doc, FIG / "fig5_qwen_sam3.png", "Figure 4 — Full zero-shot chain on gold, both prompt types, 7 classes pooled (EXP-011).")
    table(doc, ["Combination", "box F1", "point F1", "mask F1", "OBB F1", "box precision / recall"], [
        [lab(m, s), f2(james(m, s, "box")["f1"]), f2(james(m, s, "point")["f1"]), f2(james(m, s, "mask")["f1"]),
         f2(james(m, s, "obb")["f1"]), f"{f2(james(m, s, 'box')['precision'])} / {f2(james(m, s, 'box')['recall'])}"] for m, s in PAIRS],
        [4.3, 2.2, 2.2, 2.2, 2.2, 4.4], size=8.5)
    para(doc, "**Problems seen:**")
    bullets(doc, [
        f"**No gain from adding SAM 3:** Qwen box alone {f2(ca[('qwen3vl_2b', 'box')]['f1'])} / {f2(ca[('qwen3vl_4b', 'box')]['f1'])} → "
        f"through SAM 3 at most {f2(J_box['f1'])}. The finder (Qwen) is the bottleneck, not the mask model.",
        f"**Errors pass straight through:** precision stays ≈ {f2(J_box['precision'])} — every false Qwen answer becomes a false mask.",
        f"**More work, not less:** fixing these drafts needs {min(allops)}–{max(allops)} operations vs {n_gold5} when labelling from scratch "
        f"(EXP-005 / 008); expert box → mask IoU {f2(EV5['mean_mask_iou_expert_box'])} vs Qwen point → mask {f2(EV5['mean_mask_iou_qwen_point'])} "
        "on the same defects.",
    ])
    para(doc, "**Answer:** on hydro_sim the cold-start chain works technically (every class gets box + point + mask + OBB) but the drafts are "
              "below break-even for 6 of 7 classes — the flowchart’s box 5 answers **NO** (label from scratch) except possibly welded strand.")

    # ------------------------------------------------------------------ Q4
    doc.add_heading("Q4. Stage 2 models (RF-DETR + Mask2Former) — ceiling of Andy’s pipeline, not yet chained after James", 1)
    para(doc, f"**Tested:** boxes 12 → 13. A project model is trained on labelled TRAIN frames — RF-DETR Small for boxes (7 classes), "
              f"Mask2Former for masks, RF-DETR-Seg as a second opinion (flag) — {len(seeds)} training runs (EXP-010). "
              "It then drafts on the **same 289 gold frames**, scored exactly like Q1–Q3. **The training labels are the expert labels** — there is no Qwen / SAM 3 in front, so this is the best case of the loop, not the James → Stage 2 chain.")
    fig(doc, FIG / "fig9_q4_gain.png", "Figure 5 — Same gold, same scorer: Qwen alone · James pipeline · Stage 2 models trained on expert labels (ceiling — not chained after James).")
    table(doc, ["Output", "Qwen alone (best)", "James: Qwen → SAM 3 (best)", "Stage 2 on expert labels (ceiling)", "Gap to ceiling"], [
        ["box F1", f2(max(ca[(m, 'box')]['f1'] for m in M)), f2(J_box["f1"]), f"**{f2(A['box'])}**", f"+{f2(A['box'] - J_box['f1'])}"],
        ["point F1", f2(max(ca[(m, 'point')]['f1'] for m in M)), f2(J_pt["f1"]), f"**{f2(A['point'])}**", f"+{f2(A['point'] - J_pt['f1'])}"],
        ["mask F1", "—", f2(J_mask["f1"]), f"**{f2(A['mask'])}**", f"+{f2(A['mask'] - J_mask['f1'])}"],
        ["OBB F1", "—", f2(J_obb["f1"]), f"**{f2(A['obb'])}**", f"+{f2(A['obb'] - J_obb['f1'])}"],
        ["box precision", f2(max(ca[(m, 'box')]['precision'] for m in M)), f2(J_box["precision"]), f"**{f2(Ap['box'])}**", ""],
    ], [2.6, 3.0, 4.0, 4.6, 2.3], size=8.5)
    rows = []
    for c in CLS:
        vals = [x["per_class"][c]["box"]["f1"] for x in e10]
        q = max(E11[m]["per_class"][c][s]["box_from_mask"]["f1"] for m, s in PAIRS)
        rows.append([NAME[c], str(e10[0]["per_class"][c]["n_gold"]), f2(q), f"**{f2(float(np.median(vals)))}**", f"{f2(min(vals))}–{f2(max(vals))}"])
    table(doc, ["Class", "gold labels", "James best box F1", "Andy box F1 (median)", "3 runs"], rows, [3.4, 2.4, 3.8, 4.0, 3.0], size=8.5)
    weak = [c for c in CLS if float(np.median([x["per_class"][c]["box"]["f1"] for x in e10])) < 0.3]
    para(doc, "**Problems seen:**")
    bullets(doc, [
        "**Ceiling, not yet the real loop.** The model was trained on the expert TRAIN labels — it stands for “labels people have already "
        "verified”. The full loop (James drafts → people fix in CVAT → train → model drafts the next batch) has not been run end to end.",
        "**Still weak after training: " + ", ".join(f"{NAME[c]} ({f2(float(np.median([x['per_class'][c]['box']['f1'] for x in e10])))})" for c in weak)
        + "** — very few independent defects (bent) and thin / long shapes (long scratch).",
        f"**Recall is the limit now, not precision:** box precision {f2(Ap['box'])} but about half the defects are still missed.",
        "**How many labels before training?** Measured by EXP-012 (10 → 200 images per class) and EXP-013 (1 → 10 defects per class) — "
        "still running; this report is updated when they finish.",
    ])
    para(doc, f"**Answer:** a project model trained on **verified (here: expert) labels** reaches box F1 **{f2(A['box'])}** vs "
              f"{f2(J_box['f1'])} for the James pipeline on the same gold — mask {f2(A['mask'])} vs {f2(J_mask['f1'])}, OBB {f2(A['obb'])} vs "
              f"{f2(J_obb['f1'])}. This shows **how far the loop can go**, not what the chained pipeline delivers: the result of "
              "James drafts → people fix → train has **not been measured** (Table 6).")

    # ------------------------------------------------------------------ 5. good enough
    doc.add_heading("5. “Good enough?” — at what threshold?", 1)
    fig(doc, FIG / "fig6_iou_threshold.png", "Figure 6 — The same Qwen boxes scored with stricter IoU (EXP-002, all classes merged).", width=12)
    bullets(doc, [
        f"“About 33 %” is **F1 (not IoU)** of Qwen 2B boxes at IoU 0.3 with all classes merged ({f2(a2b['f1'])}); at IoU 0.5 it drops to "
        f"{f2(a2b['f1_iou0.5'])}, at 0.7 to {f2(a2b['f1_iou0.7'])}. Scored per class it is {f2(ca[('qwen3vl_2b', 'box')]['f1'])}.",
        "**IoU is a matching rule, not a pass mark.** It decides whether one draft counts as correct; “good enough” is a target on "
        "precision / recall at that IoU.",
        "**Break-even from our operation counts:** drafts save work only when false drafts + edits < correct drafts, i.e. **precision above "
        "≈ 50 %** at the chosen IoU (assuming similar time per operation — to be checked in the CVAT pilot).",
    ])
    table(doc, ["Proposed rule (per class)", "Value", "Status"], [
        ["Match rule — box / mask / OBB", "IoU ≥ 0.5 (report 0.3 too)", "to confirm with James"],
        ["Match rule — point", "point inside the gold box", "in use"],
        ["Switch drafts ON for a class", "precision ≥ 0.5 at the match rule **and** CVAT pilot faster than scratch", "proposal"],
        ["Minimum evidence", "≥ 5 independent gold defects, else INSUFFICIENT_CLASS_EVIDENCE", "in use"],
        ["Keep a new model", "better than the current one on gold (paired by defect)", "in use (FID-007)"],
    ], [5.5, 8.0, 4.0], size=8.5)

    # ------------------------------------------------------------------ 6. dataset
    doc.add_heading("6. Appendix — the dataset and the class definitions", 1)
    para(doc, f"Split v3 by **independent defect**, ~70 / 15 / 15: TRAIN {SPLIT['images']['train']:,} frames ({SPLIT['units']['train']} defects) · "
              f"VAL {SPLIT['images']['val']} ({SPLIT['units']['val']}) · TEST {SPLIT['images']['test']} ({SPLIT['units']['test']}, locked); "
              f"{SPLIT['excluded']['temporal_buffer']} frames dropped as a time buffer.")
    rows = []
    for c in CLS:
        d = next(x for x in CFG["classes"] if x["class_id"] == c)
        t = cst[c]
        rows.append([f"`{c}`", "box + point" if d["type"] == ["box", "point"] else str(d["type"]), f"“{d['prompts'][0]}”",
                     f"{t['train']['images']} / {t['train']['units']}", f"{t['val']['images']} / {t['val']['units']}",
                     f"{t['test']['images']} / {t['test']['units']}", str(pcg[c]["n_gt"])])
    table(doc, ["class_id", "type", "prompt", "TRAIN frames / defects", "VAL", "TEST", "gold labels"], rows,
          [3.0, 1.9, 4.6, 2.4, 1.8, 1.8, 1.9], size=8)
    fig(doc, FIG / "fig2_point_obb.png", "Figure 7 — Every defect is kept as box, mask, OBB and point (derived from the mask with one rule).", width=16)

    # ------------------------------------------------------------------ 7. next
    doc.add_heading("7. Next steps", 1)
    table(doc, ["#", "Step", "Answers"], [
        ["1", "EXP-012 / 013 learning curves (running)", "Q4: how many verified labels per class before training"],
        ["2", "CVAT pilot: minutes to fix drafts vs scratch", "turns operation counts into time — the real “good enough” test"],
        ["3", "Run the loop end to end on hydro_sim (drafts → fix → retrain)", "Q4 with real, not expert, labels"],
        ["4", "Point branch: new SAM 3 mask rule", "Q2 / Q3: points find defects, masks from points fail"],
        ["5", "Presence check (“is class X here?”) before localisation", "Q1 / Q3: removes most false drafts"],
        ["6", "Thin / long defects: higher resolution, mask-first models", "Q2 / Q4: long scratch, spaced and bent strand"],
        ["7", "First LineVue sample (~50 images)", "everything above is still on a stand-in dataset"],
    ], [0.8, 8.2, 8.5], size=8.5)

    out = HERE / f"LVL-RPT-011_TONG_HOP_THU_NGHIEM_HYDRO_{VERSION}.docx"
    doc.save(out)
    print("->", out)
    print("Q1 ca", {k: round(v["f1"], 3) for k, v in ca.items()})
    print("Q3 best", jb, "box", round(J_box["f1"], 3), "mask", round(J_mask["f1"], 3), "obb", round(J_obb["f1"], 3), "pt", round(J_pt["f1"], 3))

    print("Q4 andy", {k: round(v, 3) for k, v in A.items()}, "n_mask_gt", n_mask_gt, "james mask n_gt", J_mask["n_gt"])


if __name__ == "__main__":
    main()
