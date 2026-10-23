"""LVL-EXP-045 hinh (CPU) tu results/f84.json. python experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/fig045.py
  figs/precision.png  P truoc / sau phan xu moi nguon (+ do nhay) · ti le verdict trong muc audit · moc nen vung ngau nhien"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "results" / "f84.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"qwen_a11_vote2": "Qwen A11_vote2", "gpt_s2": "GPT S2", "map_top3": "Bản đồ top 3"}


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def main():
    S = F["sources"]
    keys = list(NAME)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150)
    ax = axes[0]
    w = 0.26
    for k, (fld, col, lab) in enumerate((("p_before", "#c3c2b7", "trước (gold v1)"), ("p_after_sens", "#6fa8e8", "sau — độ nhạy"),
                                         ("p_after", "#2a78d6", "sau phân xử"))):
        xs = [j + (k - 1) * w for j in range(len(keys))]
        vals = [S[s][fld] for s in keys]
        ax.bar(xs, vals, w - 0.02, color=col, label=lab)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.015, f"{v:.2f}", ha="center", fontsize=7, color=INK2)
    ax.set_xticks(range(len(keys)), [NAME[s] for s in keys], fontsize=8)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("độ chính xác P (tìm vùng @ 0,3)", color=INK2, fontsize=8)
    ax.set_title("P trước / sau audit mù (dev gold v1)", fontsize=8.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=7, loc="upper left")
    _style(ax)
    ax = axes[1]
    cats = [("loi_chua_ghi", "#1baf7a", "vết thật gold bỏ sót"), ("gold_co_box_lech", "#6fa8e8", "vết có trong gold, box lệch"),
            ("not_defect", "#eb6834", "không phải lỗi"), ("uncertain", "#c3c2b7", "không chắc")]
    rows = keys + ["random"]
    for j, s in enumerate(rows):
        if s == "random":
            vals = {"loi_chua_ghi": F["random_baseline_real_defect"], "gold_co_box_lech": 0.0,
                    "not_defect": 1 - F["random_baseline_real_defect"], "uncertain": 0.0}
        else:
            r = S[s]
            vals = {"loi_chua_ghi": r["frac_loi_chua_ghi"], "gold_co_box_lech": r["frac_gold_co_box_lech"],
                    "not_defect": r["frac"]["not_defect"], "uncertain": r["frac"]["uncertain"]}
        left = 0.0
        for c, col, lab in cats:
            ax.barh(j, vals[c], left=left, color=col, height=0.6, label=lab if j == 0 else None)
            if vals[c] >= 0.08:
                ax.text(left + vals[c] / 2, j, f"{vals[c]:.0%}", ha="center", va="center", fontsize=7, color="white")
            left += vals[c]
    ax.set_yticks(range(len(rows)), [NAME.get(s, "20 vùng ngẫu nhiên (mốc nền)") for s in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_title("Box 'sai' theo gold v1 thực ra là gì? (Andy xét mù nguồn)", fontsize=8.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=6.5, loc="lower center", bbox_to_anchor=(0.5, -0.38), ncol=2)
    _style(ax)
    ax.grid(axis="y", visible=False)
    fig.suptitle("F8.4: gold v1 thiếu nhiều vết — 35 % vùng ngẫu nhiên trên cáp có lỗi; 'FP' của Qwen 90 % là vết thật",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "precision.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    main()
    print("figs ->", FIGS)
