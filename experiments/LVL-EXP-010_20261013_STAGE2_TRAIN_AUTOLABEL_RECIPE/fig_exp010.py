"""Hinh cho bao cao Word EXP-010 — so doc tu results/eval_full.json + keep_o16.json + train_full.json + nhap da luu
runs/LVL-EXP-010/full/drafts_gold_s0.jsonl (khong GPU, khong chay lai model). Anh vi du can nhan gold -> doc qua score_mask.load_gold
(duong FID-005, ghi so usage.jsonl), CHI minh hoa: khong chon nguong, khong doi ket qua.
  fig1_per_class.png  — box F1 theo lop: moc Stage 1 tot nhat (o 16) vs EXP-010 (trung vi + khoang 3 seed)
  fig2_outputs.png    — Precision / Recall / F1: box co xet lop · box khong xet lop · point (trung vi 3 seed)
  fig3_mask.png       — mask F1 theo lop o IoU 0,3 / 0,5 (trung vi 3 seed) — khung du mask
  fig4_examples.png   — 3 khung gold: nhap EXP-010 seed 0 (box + mask + point) vs gold
Chay tu goc repo: python experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/fig_exp010.py
Mau: dataviz reference palette slot 1-3 (nhu EXP-003 / 005)."""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402
from lvl import geometry, score_mask  # noqa: E402

RES, FIG = HERE / "results", HERE / "figs"
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
EV = json.loads((RES / "eval_full.json").read_text(encoding="utf-8"))
K16 = json.loads((RES / "keep_o16.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
GOLD = "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}
SEEDS = sorted(EV["seeds"])
PURPOSE = "LVL-EXP-010 hinh bao cao Word (chi minh hoa; khong chon nguong, khong doi ket qua)"


def G(s):
    return EV["seeds"][s]["gold289"]


def _axes(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig1_per_class():
    cls = sorted(NAME, key=lambda c: -np.median([G(s)["per_class"][c]["box"]["f1"] for s in SEEDS]))
    base = [K16["baseline_pick"][c]["f1"] for c in cls]
    vals = [[G(s)["per_class"][c]["box"]["f1"] for s in SEEDS] for c in cls]
    med = [float(np.median(v)) for v in vals]
    x = np.arange(len(cls))
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.bar(x - 0.2, base, width=0.38, color=MUTED, edgecolor="white", linewidth=1.5, label="Stage 1 best box per class (zero-shot, frozen)")
    ax.bar(x + 0.2, med, width=0.38, color=C3, edgecolor="white", linewidth=1.5, label="EXP-010 trained (median of 3 seeds)")
    for i, v in enumerate(vals):
        ax.plot([x[i] + 0.2] * 2, [min(v), max(v)], color=INK, lw=1.5)
        ax.text(x[i] + 0.2, max(v) + 0.02, f"{med[i]:.2f}", ha="center", fontsize=8.5, color=INK)
        ax.text(x[i] - 0.2, base[i] + 0.02, f"{base[i]:.2f}", ha="center", fontsize=8.5, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{NAME[c]}\n({G(SEEDS[0])['per_class'][c]['n_gold']} gold · {K16['class_unit_groups'][c]} groups)" for c in cls],
                       fontsize=8.5, color=INK)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("box F1 @ IoU 0.3, class-aware", color=MUTED)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    _axes(ax)
    ax.set_title("Per class on gold v1 / v2 (289 frames): trained model vs zero-shot — black line = range of 3 seeds", loc="left",
                 fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_per_class.png", dpi=170)
    plt.close(fig)


def fig2_outputs():
    kinds = [("box_class_aware", "Box, class-aware"), ("box_class_agnostic", "Box, class-agnostic"), ("point_class_aware", "Point, class-aware")]
    mets = [("precision", "Precision", C1), ("recall", "Recall", C2), ("f1", "F1", C3)]
    fig, ax = plt.subplots(figsize=(10, 3.9))
    x = np.arange(len(kinds))
    for j, (m, lab, col) in enumerate(mets):
        v = [[G(s)[k][m] for s in SEEDS] for k, _ in kinds]
        md = [float(np.median(a)) for a in v]
        xs = x + (j - 1) * 0.27
        ax.bar(xs, md, width=0.25, color=col, edgecolor="white", linewidth=1.5, label=lab)
        for xi, a, mm in zip(xs, v, md):
            ax.plot([xi, xi], [min(a), max(a)], color=INK, lw=1.2)
            ax.text(xi, max(a) + 0.02, f"{mm:.2f}", ha="center", fontsize=8.5, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels([lab for _, lab in kinds], color=INK)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("score (median of 3 seeds)", color=MUTED)
    ax.legend(frameon=False, fontsize=9, ncol=3, loc="upper right")
    _axes(ax)
    ax.set_title("EXP-010 on 289 gold frames, IoU 0.3 (point: inside the gold box)", loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_outputs.png", dpi=170)
    plt.close(fig)


def fig3_mask():
    cls = [c for c in NAME if G(SEEDS[0])["per_class"][c]["mask_obb"]["mask"]["tp"] + G(SEEDS[0])["per_class"][c]["mask_obb"]["mask"]["fn"] > 0]
    cls = sorted(cls, key=lambda c: -np.median([G(s)["per_class"][c]["mask_obb"]["mask"]["f1"] for s in SEEDS]))
    x = np.arange(len(cls))
    fig, ax = plt.subplots(figsize=(10, 3.9))
    for j, (k, lab, col) in enumerate((("f1", "IoU ≥ 0.3", C1), ("f1_iou0.5", "IoU ≥ 0.5", C2))):
        md = [float(np.median([G(s)["per_class"][c]["mask_obb"]["mask"][k] for s in SEEDS])) for c in cls]
        xs = x + (j - 0.5) * 0.38
        ax.bar(xs, md, width=0.36, color=col, edgecolor="white", linewidth=1.5, label=f"mask F1, {lab}")
        for xi, v in zip(xs, md):
            ax.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=8.5, color=INK)
    cnt = G(SEEDS[0])["per_class"]
    ax.set_xticks(x)
    ax.set_xticklabels([f"{NAME[c]}\n({cnt[c]['mask_obb']['counts']['n_gold']} masks · {cnt[c]['mask_obb']['counts']['n_units_with_gold']} def.)"
                        for c in cls], fontsize=8.5, color=INK)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("mask F1 (median of 3 seeds)", color=MUTED)
    ax.legend(frameon=False, fontsize=9)
    _axes(ax)
    ax.set_title("Mask (Mask2Former, G1) on gold frames where every label has a mask — few defects per class: descriptive", loc="left",
                 fontsize=10, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_mask.png", dpi=170)
    plt.close(fig)


def fig4_examples():
    ctx = exp003.Ctx(exp003.cfg_load())
    golds = []
    for cid, ver in sorted(C["gold_versions"].items()):
        g, _ = score_mask.load_gold(ctx.store, cid, ver, PURPOSE, "fig_exp010")
        golds += g
    D = [json.loads(x) for x in (ROOT / "runs" / C["exp"] / "full" / "drafts_gold_s0.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    picks = []
    for c, why in (("spaced_strand", "spaced: zero-shot ≈ 0 → trained 0.8"), ("welded_strand", "welded: box + mask good"),
                   ("long_scratch", "long scratch: still weak")):
        fr = sorted({g.frame_id for g in golds if g.label == c})
        best = max(fr, key=lambda f: (sum(1 for d in D if d["frame_id"] == f and d["class_id"] == c), f))
        picks.append((best, why, c))
    fig, axes = plt.subplots(len(picks), 2, figsize=(13, 3.4 * len(picks)))
    for r, (f, why, c) in enumerate(picks):
        img = Image.open(ctx.path(f)).convert("RGB")
        W, H = img.size
        for k in range(2):
            ax = axes[r][k]
            ax.imshow(img)
            ov = np.zeros((H, W, 4))
            if k == 0:
                for g in golds:
                    if g.frame_id == f and g.mask is not None:
                        ov[g.mask.astype(bool)] = (*matplotlib.colors.to_rgb(GOLD), 0.45)
                for g in golds:
                    if g.frame_id == f:
                        x, y, w, h = g.box
                        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=GOLD, lw=2))
                        ax.text(x, y - 10, NAME[g.label], fontsize=7.5, color="white", bbox={"fc": "#2e7d32", "ec": "none", "pad": 1})
            else:
                for d in D:
                    if d["frame_id"] == f and d.get("mask_rle"):
                        ov[geometry.decode_rle(d["mask_rle"]).astype(bool)] = (*matplotlib.colors.to_rgb(C1), 0.4)
                for d in D:
                    if d["frame_id"] == f:
                        x, y, w, h = d["box"]
                        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=C2, lw=1.8, ls="--"))
                        ax.text(x, y - 10, NAME.get(d["class_id"], d["class_id"]), fontsize=7.5, color="white", bbox={"fc": C2, "ec": "none", "pad": 1})
                        if d.get("point"):
                            ax.plot(*d["point"], "*", color="#ffd400", markersize=11, markeredgecolor=INK)
            ax.imshow(ov)
            ax.axis("off")
            ax.set_title((f"① Gold (green) — {why}" if k == 0 else "② EXP-010 draft, seed 0"),
                         fontsize=9, loc="left", color=INK)
        axes[r][0].text(0, -0.03, f, transform=axes[r][0].transAxes, va="top", fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.savefig(FIG / "fig4_examples.png", dpi=120)
    plt.close(fig)
    (RES / "fig_info.json").write_text(json.dumps({"fig4_frames": {c: f for f, _, c in picks}, "gold_read_purpose": PURPOSE},
                                                  indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig1_per_class()
    fig2_outputs()
    fig3_mask()
    fig4_examples()
    print("->", FIG)
