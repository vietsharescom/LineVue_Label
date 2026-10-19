"""Hinh bao cao EXP-013 (Andy #910 "lam ngay"; QD 41 + #906 co hinh).
  python experiments/LVL-EXP-013_20261013_STAGE2_LEARNING_CURVE_UNITS/fig_exp013.py
Doc results/curve_full.json (+ EXP-012 curve_full.json de so cung so khung) -> figs/fig1_axes_compare.png, figs/fig2_per_class.png."""
import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INK, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#e6e5e1", "#fcfcfb"
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]   # palette tham chieu, thu tu co dinh
EXP010_090 = 0.9 * 0.72                                                                 # 0,9 x trung vi EXP-010 (0,72 / 0,69 / 0,72)


def _ax(figsize):
    fig, ax = plt.subplots(figsize=figsize, dpi=150)
    fig.patch.set_facecolor(SURF)
    ax.set_facecolor(SURF)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.grid(color=GRID, lw=0.8)
    return fig, ax


def _save(fig, name):
    fig.tight_layout()
    out = HERE / "figs" / name
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(out)


def main():
    u = json.loads((HERE / "results/curve_full.json").read_text(encoding="utf-8"))["levels"]
    k = json.loads(Path(glob.glob(str(ROOT / "experiments/LVL-EXP-012_*/results/curve_full.json"))[0]).read_text(encoding="utf-8"))["levels"]
    fig, ax = _ax((7, 3.8))
    for lv, col, lab, mk in ((k, "#52514e", "EXP-012 trục ẢNH (10–200 ảnh / lớp; ít lỗi, nhiều khung)", "s"),
                             (u, "#2a78d6", "EXP-013 trục LỖI (1–10 lỗi / lớp; cả video của lỗi)", "o")):
        for seed, ls in ((0, "-"), (1, "--")):
            pts = sorted((v["n_frames"], v["trainval"]["aggregate"]["f1"]) for v in lv.values() if v["seed"] == seed)
            ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, color=col, lw=2, marker=mk, ms=6, mec=SURF, mew=1.5,
                    label=f"{lab} · seed {seed}" if True else None)
    ax.axhline(EXP010_090, color="#eb6834", lw=1.2, ls=":")
    ax.text(130, EXP010_090 + 0.012, "0,9 × EXP-010 (toàn bộ 2.162 khung) = 0,65", fontsize=7, color=INK)
    ax.set_xscale("log")
    ax.set_xlabel("tổng số khung train (gồm ~36 % khung sạch, thang log)", fontsize=8, color=MUTED)
    ax.set_ylabel("F1 gộp 7 lớp @ IoU 0,3 (train-val 538 khung)", fontsize=8, color=MUTED)
    ax.set_ylim(0.2, 0.75)
    ax.legend(frameon=False, fontsize=6.5, loc="lower right", labelcolor=INK)
    ax.set_title("EXP-013 vs EXP-012 — cùng số khung, hai trục gần trùng: chưa thấy lợi rõ từ đa dạng lỗi", fontsize=9, color=INK, loc="left")
    _save(fig, "fig1_axes_compare.png")

    classes = list(next(iter(u.values()))["trainval"]["per_class"])
    fig, ax = _ax((7, 3.8))
    for c, col in zip(classes, CAT):
        xs, ys = [], []
        for uu in (1, 2, 5, 10):
            vals = [v["trainval"]["per_class"][c].get("f1", 0) for v in u.values() if v["u"] == uu]
            xs.append(uu)
            ys.append(sum(vals) / len(vals))
        ax.plot(xs, ys, color=col, lw=2, marker="o", ms=6, mec=SURF, mew=1.5)
        nudge = {"broken_strand": 0.022, "spaced_strand": -0.022}.get(c, 0)
        ax.text(10.4, ys[-1] + nudge, c.replace("_strand", "").replace("_", " "), fontsize=7, color=INK, va="center")
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10], ["1", "2", "5", "10"])
    ax.set_xlim(0.9, 16)
    ax.set_ylim(-0.02, 1.0)
    ax.set_xlabel("số lỗi vật lý / lớp (danh nghĩa; TB 2 seed)", fontsize=8, color=MUTED)
    ax.set_ylabel("F1 lớp (train-val)", fontsize=8, color=MUTED)
    ax.set_title("Theo lớp — bent = 0 mọi mức (train-val chỉ 5 nhãn bent); long scratch train-val lạc quan", fontsize=9, color=INK, loc="left")
    _save(fig, "fig2_per_class.png")


if __name__ == "__main__":
    main()
