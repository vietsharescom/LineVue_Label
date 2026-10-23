"""LVL-EXP-048 hinh (CPU) tu results/c7.json. python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/fig048.py
  figs/f1_rulers.png  F1 cac nguon chinh tren gold v1 / A_sens / A (+ moc muc tieu FID F1 0,35)
  figs/pr_shift.png   P–R: mui ten gold v1 -> A cho tung nguon chinh"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "results" / "c7.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
KEYS = [("GPT S2", "#2a78d6"), ("S2 + F3 K_add1", "#1baf7a"), ("Qwen A11_vote2", "#eb6834"), ("Qwen A3", "#eda100"),
        ("Ban do cu top3", "#6250d6"), ("Ban do F3 top3", "#e87ba4"), ("Qwen QS2R_nf4", "#52514e")]


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def f1_rulers():
    T = F["table"]
    keys = [k for k, _ in KEYS if k in T]
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    w = 0.2
    for j, (r, col, lab) in enumerate((("gold_v1", "#c3c2b7", "gold v1 (188 vết)"), ("A_strict", "#eb6834", "A_strict (bỏ vết thêm < 1.500 px²)"),
                                       ("A_sens", "#6fa8e8", "A_sens (+40)"), ("A", "#2a78d6", "A (+59 vết Andy xác nhận)"))):
        xs = [k + (j - 1.5) * w for k in range(len(keys))]
        vals = [T[s][r]["f1"] for s in keys]
        ax.bar(xs, vals, w - 0.02, color=col, label=lab)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.008, f"{v:.2f}", ha="center", fontsize=6.5, color=INK2)
    ax.axhline(0.35, color=INK2, lw=0.8, ls=":")
    ax.text(len(keys) - 0.5, 0.355, "mục tiêu nghiên cứu Qwen F1 ≥ 0,35 (FID §3.9)", fontsize=6.5, color=INK2, ha="right")
    ax.set_xticks(range(len(keys)), keys, fontsize=7.5)
    ax.set_ylabel("F1 tìm vùng @ 0,3", color=INK2, fontsize=8)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.set_title("C7: Qwen A11_vote2 chỉ ≈ GPT S2 khi tính cả vết rất nhỏ (thước A); bỏ vết < 1.500 px² (A_strict) → lại kém "
                 "rõ (CA-046)", fontsize=8.5, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "f1_rulers.png")


def pr_shift():
    T = F["table"]
    fig, ax = plt.subplots(figsize=(6.2, 4.6), dpi=150)
    for s, c in KEYS:
        if s not in T:
            continue
        a, b = T[s]["gold_v1"], T[s]["A"]
        ax.annotate("", xy=(b["r"], b["p"]), xytext=(a["r"], a["p"]), arrowprops=dict(arrowstyle="->", color=c, lw=1.4))
        ax.plot(a["r"], a["p"], "o", color=c, ms=6, mfc="white", mew=1.5)
        ax.plot(b["r"], b["p"], "o", color=c, ms=7, mec="white", mew=1.5)
        ax.annotate(s, (b["r"], b["p"]), xytext=(5, 3), textcoords="offset points", fontsize=6.5, color=INK2)
    ax.set_xlabel("recall @ 0,3", color=INK2, fontsize=8)
    ax.set_ylabel("precision @ 0,3", color=INK2, fontsize=8)
    ax.set_xlim(0, 0.45)
    ax.set_ylim(0, 1)
    ax.set_title("P–R: vòng rỗng = gold v1 → vòng đặc = thước A", fontsize=8.5, color=INK, loc="left")
    _style(ax)
    fig.tight_layout()
    fig.savefig(FIGS / "pr_shift.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    f1_rulers()
    pr_shift()
    print("figs ->", FIGS)
