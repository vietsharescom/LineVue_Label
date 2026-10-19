"""Hinh bao cao EXP-034 A1 (Andy #906 "xong la bao cao ngay co hinh"; QD 41).
  python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/make_figs.py
Doc results/a1.json + coverage_accuracy.json -> figs/fig_a1_{select,k_curve,confusion,coverage}.png. Chi CPU, khong doc anh."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
BLUE, ORANGE = "#2a78d6", "#eb6834"          # palette tham chieu dataviz (validate_palette PASS)
INK, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#e6e5e1", "#fcfcfb"
SHORT = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
         "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}


def _ax(figsize):
    fig, ax = plt.subplots(figsize=figsize, dpi=150)
    fig.patch.set_facecolor(SURF)
    ax.set_facecolor(SURF)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    return fig, ax


def _save(fig, name):
    fig.tight_layout()
    out = HERE / "figs" / name
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(out)


def fig_select(a):
    s = a["selection"]
    rows = sorted(s["point"].items(), key=lambda kv: kv[1])
    fig, ax = _ax((8, 4.4))
    for i, (cfg, m) in enumerate(rows):
        lo, hi = s["boot_ci95"][cfg]
        col = BLUE if cfg in s["equivalent"] else MUTED
        ax.plot([lo, hi], [i, i], color=col, lw=2, solid_capstyle="round")
        ax.plot(m, i, "o", ms=7, color=col, mec=SURF, mew=2)
        tag = "  ← chọn" if cfg == s["chosen"] else ("  (tốt nhất)" if cfg == s["best"] else "")
        ax.text(hi + 0.005, i, f"{m:.3f}".replace(".", ",") + tag, va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7, color=INK)
    ax.axvline(a["baselines"]["majority_top1"]["score_mean_modes"], color=ORANGE, lw=1.2, ls="--")
    ax.text(a["baselines"]["majority_top1"]["score_mean_modes"] + 0.005, -0.8, "mốc đoán lớp đông nhất 0,143", fontsize=7, color=INK)
    ax.set_xlim(0.1, 0.7)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_xlabel("Điểm chọn = top-1 macro 7 lớp cấp lỗi vật lý, TB K ∈ {3, 5, tất cả} × {mask, box} (KTC 95 % bootstrap ghép cặp)", fontsize=7, color=MUTED)
    ax.plot([], [], "o", color=BLUE, label="tương đương cái tốt nhất (KTC chênh chứa 0)")
    ax.plot([], [], "o", color=MUTED, label="kém hơn rõ")
    ax.legend(frameon=False, fontsize=7, loc="center left", bbox_to_anchor=(0.12, 0.5), labelcolor=INK)
    ax.set_title("EXP-034 A1 — 15 cấu hình, 5-fold theo lỗi vật lý (164 lỗi): chọn E-crop0 | S-knn", fontsize=9, color=INK, loc="left")
    _save(fig, "fig_a1_select.png")


def fig_k(a):
    pc = a["per_config"][a["selection"]["chosen"]]
    ks = ["1", "3", "5", "all"]
    fig, ax = _ax((6.5, 3.4))
    for mode, col, dx in (("mask", BLUE, -0.06), ("box", ORANGE, 0.06)):
        m = [pc[f"{k}|{mode}"]["top1_defect_macro7"] for k in ks]
        lo = [pc[f"{k}|{mode}"]["top1_defect_macro7_ci95"][0] for k in ks]
        hi = [pc[f"{k}|{mode}"]["top1_defect_macro7_ci95"][1] for k in ks]
        x = np.arange(len(ks)) + dx
        ax.plot(x, m, color=col, lw=2)
        ax.vlines(x, lo, hi, color=col, lw=2)
        ax.plot(x, m, "o", ms=7, color=col, mec=SURF, mew=2, label=f"Q-oracle-{mode}")
        ax.text(x[-1] + 0.1, m[-1] + (0.03 if mode == "mask" else -0.03), f"{m[-1]:.3f}".replace(".", ","), va="center", fontsize=7, color=INK)
    ax.set_xticks(range(len(ks)), ["K = 1", "K = 3", "K = 5", "K = tất cả"], fontsize=8, color=INK)
    ax.set_ylim(0, 0.85)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_ylabel("top-1 macro 7 lớp (cấp lỗi vật lý)", fontsize=8, color=MUTED)
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK)
    ax.set_title("Đường cong K — E-crop0 | S-knn (K nhỏ: TB 5 lần rút)", fontsize=9, color=INK, loc="left")
    _save(fig, "fig_a1_k_curve.png")


def fig_conf(a):
    cm = np.array(a["chosen_detail_k_all"]["mask"]["confusion_true_x_pred"], dtype=float)
    rn = cm / cm.sum(1, keepdims=True)
    names = [SHORT[c] for c in a["classes"]]
    fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=150)
    fig.patch.set_facecolor(SURF)
    ax.imshow(rn, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(names)):
        for j in range(len(names)):
            ax.text(j, i, int(cm[i, j]), ha="center", va="center", fontsize=7, color="#ffffff" if rn[i, j] > 0.5 else INK)
    ax.set_xticks(range(len(names)), names, rotation=35, ha="right", fontsize=7, color=INK)
    ax.set_yticks(range(len(names)), names, fontsize=7, color=INK)
    ax.set_xlabel("lớp gợi ý top-1", fontsize=8, color=MUTED)
    ax.set_ylabel("lớp chuyên gia", fontsize=8, color=MUTED)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Ma trận nhầm (số vùng) — K = tất cả, Q-oracle-mask", fontsize=9, color=INK, loc="left")
    _save(fig, "fig_a1_confusion.png")


def fig_cov(c):
    t = c["table"]
    fig, ax = _ax((6.5, 3.6))
    for d, col in zip(c["deltas"], ("#9ec5f2", "#6aa6ea", BLUE, "#1d5aa6", "#0e3768")):
        pts = sorted((r["coverage"], r["accuracy"]) for r in t if r["delta"] == d and r["accuracy"] is not None)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=2, label=f"δ = {d:g}".replace(".", ","))
    for w in c["working_points"]:
        ax.plot(w["coverage"], w["accuracy"], "o", ms=8, color=ORANGE, mec=SURF, mew=2)
        ax.annotate(w["rule"].replace(">=", "≥ ").replace("coverage", "cov").replace("accuracy", "acc"),
                    (w["coverage"], w["accuracy"]), textcoords="offset points", xytext=(6, 4), fontsize=6.5, color=INK)
    ax.set_xlim(0.4, 1.02)
    ax.set_ylim(0.7, 1.0)
    ax.grid(color=GRID, lw=0.8)
    ax.set_xlabel("coverage = tỉ lệ vùng được gợi ý chắc (suggest)", fontsize=8, color=MUTED)
    ax.set_ylabel("độ đúng top-1 trên phần suggest", fontsize=8, color=MUTED)
    ax.legend(frameon=False, fontsize=7, loc="lower left", labelcolor=INK)
    ax.set_title("Coverage–accuracy (K = tất cả, E-crop0 | S-knn) · cam = điểm làm việc", fontsize=9, color=INK, loc="left")
    _save(fig, "fig_a1_coverage.png")


def main():
    a = json.loads((HERE / "results/a1.json").read_text(encoding="utf-8"))
    c = json.loads((HERE / "results/coverage_accuracy.json").read_text(encoding="utf-8"))
    fig_select(a)
    fig_k(a)
    fig_conf(a)
    fig_cov(c)


if __name__ == "__main__":
    main()
