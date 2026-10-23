"""LVL-EXP-047 hinh (CPU). python experiments/LVL-EXP-047_.../fig047.py
  figs/kadd.png      ΔF1 so S2 [KTC] va nhap / anh Good theo K_add — ban do F3 vs ban do cu
  figs/examples.png  anh F3 K_add = 1 them vet trung: box S2 (xanh) · box ban do them (cam) · gold (cham)"""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO")]
F = json.loads((HERE / "results" / "f4.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
C_F3, C_OLD, C_S2 = "#2a78d6", "#eb6834", "#2a78d6"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def kadd():
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), dpi=150)
    K = [0, 1, 2, 3]
    for name, col, lab in (("F3", C_F3, "bản đồ F3 hai tầng"), ("old_map", C_OLD, "bản đồ cũ (gold sinh từ nó — vòng tròn)")):
        d = [F["pairs_vs_S2"][f"S2+{name}_K{k}"]["dF1"] for k in K]
        off = -0.06 if name == "F3" else 0.06
        axes[0].plot([k + off for k in K], [x["obs"] for x in d], "o-", color=col, ms=6, lw=1.5, label=lab)
        for k, x in zip(K, d):
            axes[0].plot([k + off, k + off], x["ci95"], color=col, lw=1.2, alpha=0.7)
        axes[1].plot(K, [F["configs"][f"S2+{name}_K{k}"]["fp_on_5_good"] / 5 for k in K], "o-", color=col, ms=6, lw=1.5,
                     label=lab + " (5 ảnh Good dev)")
    axes[1].plot(K, [F["map_added_fp_per_good_image_114"][f"K{k}"] for k in K], "s--", color=C_F3, ms=5, lw=1.2,
                 label="bản đồ F3 (114 ảnh Good kiểm riêng)")
    axes[0].axhline(0, color=INK2, lw=0.8)
    axes[0].set_title("ΔF1 (S2 + bản đồ − S2) [KTC 95 %]", fontsize=8, color=INK, loc="left")
    axes[1].set_title("Nháp thêm / ảnh Good", fontsize=8, color=INK, loc="left")
    for ax in axes:
        ax.set_xticks(K)
        ax.set_xlabel("K_add (box bản đồ thêm tối đa / ảnh)", color=INK2, fontsize=8)
        _style(ax)
        ax.legend(frameon=False, fontsize=6.5)
    fig.suptitle("F4 dev gold v1: bản đồ F3 thêm vết cho S2 (K = 1: +8 TP, ΔF1 +0,019, KTC chứa 0) với ít FP trên ảnh lành",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "kadd.png")


def examples(n=4):
    from PIL import Image

    import exp041 as e41
    from lvl import fuse
    from lvl import region_score as rs
    ims, _, _, gold = e41._ladder_ctx()
    mf = e41.manifest()
    s2 = e41._s2_preds(ims)
    f3 = json.loads((ROOT / "runs/LVL-EXP-046/proposals_S4_two_tier_nolf.json").read_text(encoding="utf-8"))["proposals"]
    crop = {r["image_id"]: json.loads(r["crop_xyxy"]) for r in csv.DictReader(
        (ROOT / "data/clean/LineVue_v1_cable/cable_map_full.csv").open(encoding="utf-8")) if r["crop_xyxy"]}
    pick = []
    for i in ims:
        G = [{"bbox": g["bbox"]} for g in gold.get(i, [])]
        fused, _ = fuse.add_map([{"box": b["box"]} for b in s2.get(i, [])], f3.get(i, []), 1)
        added = [p for p in fused if p["sources"] == ["map"]]
        if added and rs._match(added, G, rs.IOU_MAIN):
            pick.append((i, fused))
    pick = pick[:n] or [(ims[0], [])]
    fig, axes = plt.subplots(1, len(pick), figsize=(2.6 * len(pick), 5.4), dpi=130)
    for ax, (i, fused) in zip(np.atleast_1d(axes), pick):
        x0, y0, x1, y1 = crop.get(i, [0, 0, mf[i]["width"], mf[i]["height"]])
        ax.imshow(np.asarray(Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB"))[y0:y1, x0:x1])
        for g in gold.get(i, []):
            b = g["bbox"]
            ax.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=INK2, lw=0.9, ls=":"))
        for p in fused:
            b = p["box"]
            c = C_S2 if p["sources"] == ["S2"] else C_OLD
            ax.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=c, lw=1.8))
        ax.set_title(f"S2 {sum(p['sources'] == ['S2'] for p in fused)} · bản đồ thêm "
                     f"{sum(p['sources'] == ['map'] for p in fused)} · gold {len(gold.get(i, []))}", fontsize=7, color=INK)
        ax.axis("off")
    fig.suptitle("Xanh = GPT S2 · cam = box bản đồ F3 thêm (K_add = 1) trúng vết S2 bỏ sót · chấm = gold v1", fontsize=7.5,
                 color=INK2)
    fig.tight_layout()
    fig.savefig(FIGS / "examples.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    kadd()
    examples()
    print("figs ->", FIGS)
