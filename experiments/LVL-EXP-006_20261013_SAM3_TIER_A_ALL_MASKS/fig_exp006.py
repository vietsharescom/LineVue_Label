"""Hinh bao cao Word EXP-006: IoU mask theo lop, 379 mask (EXP-003) vs 644 mask (EXP-006), dieu kien box chuyen gia + 1 diem.
So doc tu results/tier_a_all.json + EXP-003 results/tier_a.json (khong GPU).
Chay tu goc repo: python experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/fig_exp006.py"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A = json.loads((HERE / "results" / "tier_a_all.json").read_text(encoding="utf-8"))
B = json.loads((ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO" / "results" / "tier_a.json")
               .read_text(encoding="utf-8"))["per_class"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C3, C6 = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}


def main():
    cls = sorted(A["per_class"], key=lambda c: A["per_class"][c]["box"]["mask_iou_mean"])
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), sharey=True)
    for ax, ptype, title in zip(axes, ("box", "point"), ("Gợi ý = box chuyên gia", "Gợi ý = 1 điểm (oracle)")):
        for k, (src, col, lab) in enumerate(((B, C3, "EXP-003: ≤ 60 mask / lớp (379)"),
                                              ({c: A["per_class"][c] for c in cls}, C6, "EXP-006: đủ 644 mask"))):
            for i, c in enumerate(cls):
                s = src[c][ptype]
                y = i + (k - 0.5) * 0.3
                lo, hi = s["mask_iou_mean_ci95"]
                ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
                ax.plot(s["mask_iou_mean"], y, "o" if k == 0 else "s", color=col, ms=8, mec="white", mew=2,
                        label=lab if i == 0 else None)
        ax.set_yticks(range(len(cls)))
        ax.set_yticklabels([f"{NAME[c]} ({A['selection'][c]['n_units']} lỗi)" for c in cls], color=INK)
        ax.set_xlim(0, 1)
        ax.set_title(title, loc="left", fontsize=10.5, color=INK)
        ax.set_xlabel("IoU mask SAM 3 vs mask chuyên gia — TB, KTC 95 %", color=MUTED)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="x", color=GRID)
        ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Chạy đủ mask không đổi kết quả: cùng số lỗi độc lập, chỉ thêm khung của cùng lỗi", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    (HERE / "figs").mkdir(exist_ok=True)
    fig.savefig(HERE / "figs" / "fig1_compare.png", dpi=170)
    print("->", HERE / "figs" / "fig1_compare.png")


if __name__ == "__main__":
    main()
