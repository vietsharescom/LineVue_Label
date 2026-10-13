"""Hinh cho bao cao Word EXP-003 luot 2 (tang a + b). KHONG can GPU — so doc tu results/tier_a.json, tier_b.json.
Chay tu goc repo: python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/fig_exp003_run2.py
Bang mau: dataviz reference palette slot 1-3 (validate_palette.js light: PASS, contrast WARN -> chu giai + bang so trong bao cao)."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
RES, FIG = HERE / "results", HERE / "figs"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C = ["#2a78d6", "#eb6834", "#1baf7a"]
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}


def _axes(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig6_tier_a():
    a = json.loads((RES / "tier_a.json").read_text(encoding="utf-8"))["per_class"]
    cls = sorted(a, key=lambda c: a[c]["box"]["mask_iou_mean"])
    conds = [("tight_box", "box bao sát mask (oracle)"), ("box", "box chuyên gia"), ("point", "1 điểm (oracle)")]
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    for k, (cond, lab) in enumerate(conds):
        for i, c in enumerate(cls):
            s = a[c][cond]
            y = i + (k - 1) * 0.24
            lo, hi = s["mask_iou_mean_ci95"]
            ax.plot([lo, hi], [y, y], color=C[k], linewidth=2, solid_capstyle="round")
            ax.plot(s["mask_iou_mean"], y, "o", color=C[k], markersize=8, markeredgecolor="white", markeredgewidth=2,
                    label=lab if i == 0 else None)
        # moc "lap day box" (khong SAM) cho dieu kien box chuyen gia
    for i, c in enumerate(cls):
        ax.plot(a[c]["box"]["baseline_box_fill"]["mask_iou_mean"], i, "|", color=MUTED, markersize=12, markeredgewidth=2,
                label="mốc: lấp đầy box chuyên gia (không SAM)" if i == 0 else None)
    ax.set_yticks(range(len(cls)))
    ax.set_yticklabels([f"{NAME[c]}  (n={a[c]['box']['n']} · {a[c]['box']['n_units']} lỗi)" for c in cls], color=INK)
    ax.set_xlim(0, 1)
    ax.set_xlabel("IoU mask SAM 3 vs mask chuyên gia — trung bình, KTC 95 %", color=MUTED)
    _axes(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.42, -0.14), ncol=2, frameon=False, fontsize=8.5)
    ax.set_title("Tầng (a) — SAM 3 khi gợi ý lấy từ nhãn chuyên gia (TRAIN v3, 379 mask)", loc="left", color=INK, fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "fig6_tier_a.png", dpi=170)
    plt.close(fig)


def fig7_tier_b(thr="iou0.5"):
    b = json.loads((RES / "tier_b.json").read_text(encoding="utf-8"))
    cls = list(b["qwen3vl_2b"]["per_class"])
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    ax.axvline(0, color=MUTED, linewidth=1)
    for k, (m, lab) in enumerate([("qwen3vl_2b", "Qwen3-VL 2B → SAM 3"), ("qwen3vl_4b", "Qwen3-VL 4B → SAM 3")]):
        for i, c in enumerate(cls):
            h = b[m]["per_class"][c]["sam_helps_box"][thr]
            y = i + (k - 0.5) * 0.3
            lo, hi = h["delta_ci95"]
            ax.plot([lo * 100, hi * 100], [y, y], color=C[k], linewidth=2, solid_capstyle="round")
            ax.plot(h["delta"] * 100, y, "o" if k == 0 else "s", color=C[k], markersize=8, markeredgecolor="white",
                    markeredgewidth=2, label=lab if i == 0 else None)
    ax.set_yticks(range(len(cls)))
    ax.set_yticklabels([NAME[c] for c in cls], color=INK)
    ax.set_xlim(-10, 10)
    ax.set_xlabel(f"F1 box-từ-mask SAM 3 − F1 box Qwen (điểm %, IoU {thr[3:]}), KTC 95 % ghép cặp theo đơn vị", color=MUTED)
    _axes(ax)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_title("Tầng (b) — SAM 3 trên box Qwen (gold v1): gần như không đổi F1 box", loc="left", color=INK, fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "fig7_tier_b.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig6_tier_a()
    fig7_tier_b()
    print("->", FIG / "fig6_tier_a.png", FIG / "fig7_tier_b.png")
