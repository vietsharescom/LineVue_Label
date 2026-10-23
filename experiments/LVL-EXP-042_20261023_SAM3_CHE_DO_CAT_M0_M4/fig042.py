"""LVL-EXP-042 hinh tu results/f5.json (CPU). python experiments/LVL-EXP-042_20261023_SAM3_CHE_DO_CAT_M0_M4/fig042.py
  figs/miou_modes.png   mIoU [KTC 95 %] tren 188 box gold, moi che do, 2 bien the (single / multimask)
  figs/delta_vs_m0.png  Δ mIoU cap so M0 single [KTC] — tieu chi C1 (can duoi > 0)
  figs/by_size.png      mIoU theo co vet (nho / vua / lon), single — tieu chi C3
Mau: bang tham chieu dataviz (slot 1 xanh #2a78d6, slot 2 cam #eb6834), chu mau muc, luoi nhat."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "results" / "f5.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
MODES = ["M0", "M1", "M2", "M3", "M4"]
VAR = {"single": ("1 mask / box", "#2a78d6"), "multimask": ("multimask → iou_scores", "#eb6834")}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def miou_modes():
    fig, ax = plt.subplots(figsize=(7, 3.6), dpi=150)
    for k, (v, (lab, col)) in enumerate(VAR.items()):
        ys, xs, lo, hi = [], [], [], []
        for j, m in enumerate(MODES):
            r = F["conditional_gold_box"].get(f"{v}:{m}")
            if not r:
                continue
            ys.append(j + (k - 0.5) * 0.28)
            xs.append(r["miou"])
            lo.append(r["miou"] - r["miou_ci95"][0])
            hi.append(r["miou_ci95"][1] - r["miou"])
        ax.errorbar(xs, ys, xerr=[lo, hi], fmt="o", ms=7, color=col, ecolor=col, elinewidth=2, capsize=0, label=lab,
                    mec="white", mew=1.5)
        for x, y, h in zip(xs, ys, hi):
            ax.text(x + h + 0.004, y, f"{x:.3f}", ha="left", va="center", fontsize=7, color=INK2)
    ax.set_yticks(range(len(MODES)), MODES)
    ax.invert_yaxis()
    ax.set_xlim(right=0.86)
    ax.set_xlabel("mIoU so mask gold v1 (188 vết) — KTC 95 % theo đơn vị", color=INK2)
    ax.set_title("SAM 3 theo chế độ cắt — thước = mask SAM 3 cả khung (vòng tròn, nghiêng M0; §4.3)", color=INK,
                 loc="left", fontsize=9)
    _style(ax)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGS / "miou_modes.png")


def delta():
    fig, ax = plt.subplots(figsize=(7, 3.6), dpi=150)
    keys = [k for k in (f"{v}:{m}" for v in VAR for m in MODES) if k in F["paired_vs_M0"]]
    for j, k in enumerate(keys):
        d = F["paired_vs_M0"][k]
        col = VAR[k.split(":")[0]][1]
        ax.plot(d["ci95"], [j, j], color=col, lw=2)
        ax.plot([d["d_miou"]], [j], "o", ms=7, color=col, mec="white", mew=1.5)
        ax.text(d["ci95"][1], j, f"  {d['d_miou']:+.3f}", va="center", fontsize=7, color=INK2)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(range(len(keys)), [k.replace("single:", "1 mask · ").replace("multimask:", "multi · ") for k in keys])
    ax.invert_yaxis()
    ax.set_xlabel("Δ mIoU so M0 (1 mask) — cùng 188 box, bootstrap cặp theo đơn vị", color=INK2)
    ax.set_title("Tiêu chí C1 (cận dưới KTC > 0) — trên thước vòng tròn, không đánh giá được", color=INK, loc="left",
                 fontsize=9)
    _style(ax)
    fig.tight_layout()
    fig.savefig(FIGS / "delta_vs_m0.png")


def by_size():
    sizes = [("nho_<43", "nhỏ < 43 px"), ("vua_43-180", "vừa 43–180 px"), ("lon_>180", "lớn > 180 px")]
    cols = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]                   # slot 1–5 theo thu tu co dinh
    fig, ax = plt.subplots(figsize=(7, 3.4), dpi=150)
    w = 0.15
    for j, m in enumerate(MODES):
        r = F["conditional_gold_box"].get(f"single:{m}")
        if not r:
            continue
        vals = [r["by_size"].get(s, {}).get("miou", 0) for s, _ in sizes]
        ax.bar([i + (j - 2) * w for i in range(len(sizes))], vals, w - 0.02, color=cols[j], label=m)
    ax.set_xticks(range(len(sizes)),
                  [f"{lab}\n(n = {F['conditional_gold_box']['single:M0']['by_size'].get(s, {}).get('n', 0)})" for s, lab in sizes])
    ax.set_ylabel("mIoU (1 mask / box)", color=INK2)
    ax.set_ylim(0, 1)
    ax.set_title("Tiêu chí C3: mIoU theo cỡ vết (cạnh dài box gold)", color=INK, loc="left", fontsize=10)
    _style(ax)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.legend(frameon=False, fontsize=8, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    fig.tight_layout()
    fig.savefig(FIGS / "by_size.png")


def examples(n=6):
    """figs/examples_m0_m2.png — n vet co chenh IoU (M0 − M2) lon nhat + n vet M2 hon M0: o quanh box, vien gold (= mask
    SAM 3 ca khung EXP-038, xem README §4), mask M0 / M2. Doc runs/LVL-EXP-042/masks.jsonl."""
    import sys

    import numpy as np
    from PIL import Image
    sys.path[:0] = [str(HERE.parents[1] / "src"), str(HERE)]
    import exp042 as X
    from lvl.geometry import decode_rle
    ims, _, _, gold = X.e41._ladder_ctx()
    mf = X.e41.manifest()
    rows = {}
    for r in X.e41._jl(X.MASKS):
        if r["variant"] == "single" and r["src"] == "gold" and r["mode"] in ("M0", "M2"):
            rows.setdefault((r["image_id"], r["idx"]), {})[r["mode"]] = r

    def iou(a, b):
        u = (a | b).sum()
        return (a & b).sum() / u if u else 0.0
    sc = []
    for (i, k), d in rows.items():
        gm = np.asarray(gold[i][k]["mask"], bool)
        m0, m2 = (decode_rle(d[m]["mask_rle"]).astype(bool) if d[m]["mask_rle"] else np.zeros_like(gm) for m in ("M0", "M2"))
        sc.append((iou(m0, gm) - iou(m2, gm), i, k, gm, m0, m2))
    sc.sort(key=lambda t: -t[0])
    pick = sc[:n // 2] + sc[-(n - n // 2):]
    fig, axes = plt.subplots(len(pick), 3, figsize=(7, 2.3 * len(pick)), dpi=130)
    for row, (d, i, k, gm, m0, m2) in zip(axes, pick):
        x, y, w, h = gold[i][k]["bbox"]
        pad = max(w, h) * 0.6
        x0, y0 = int(max(0, x - pad)), int(max(0, y - pad))
        x1, y1 = int(min(gm.shape[1], x + w + pad)), int(min(gm.shape[0], y + h + pad))
        im = np.asarray(Image.open(HERE.parents[1] / X.C["data"]["root"] / mf[i]["path"]).convert("RGB"))[y0:y1, x0:x1]
        for ax, (m, title) in zip(row, ((gm, "gold v1 (= SAM 3 cả khung EXP-038)"), (m0, f"M0 IoU {iou(m0, gm):.2f}"),
                                       (m2, f"M2 IoU {iou(m2, gm):.2f}"))):
            ax.imshow(im)
            ax.contour(m[y0:y1, x0:x1], levels=[0.5], colors=["#eda100"], linewidths=1.2)
            ax.add_patch(plt.Rectangle((x - x0, y - y0), w, h, fill=False, ec="#2a78d6", lw=1))
            ax.set_title(title, fontsize=7, color=INK)
            ax.axis("off")
        row[0].text(0, -0.08, f"{gold[i][k]['class_id']} · cạnh dài {max(w, h):.0f} px", transform=row[0].transAxes,
                    fontsize=6, color=INK2, va="top")
    fig.suptitle("Vàng = viền mask · xanh = box gold. 3 hàng đầu: M0 hơn M2 nhiều nhất · 3 hàng cuối: M2 hơn M0",
                 fontsize=8, color=INK2)
    fig.tight_layout()
    fig.savefig(FIGS / "examples_m0_m2.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    miou_modes()
    delta()
    by_size()
    examples()
    print("figs ->", FIGS)
