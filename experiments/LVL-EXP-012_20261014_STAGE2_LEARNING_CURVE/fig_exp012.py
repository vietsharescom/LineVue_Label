"""LVL-EXP-012 — hinh duong hoc + bang tom tat (so doc tu results/curve_full.json + EXP-010 eval_full.json, V0, khong go tay).
  python experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/fig_exp012.py   -> figs/*.png + results/summary.json"""
import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES, FIG = HERE / "results", HERE / "figs"
CURVE = json.loads((RES / "curve_full.json").read_text(encoding="utf-8"))["levels"]
E10 = json.loads((ROOT / "experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/results/eval_full.json").read_text(encoding="utf-8"))
CLS = ["broken_strand", "welded_strand", "deposit", "spaced_strand", "crushed", "long_scratch", "bent_strand"]
NAME = {c: c.replace("_", " ") for c in CLS}
LEVELS, SEEDS = [10, 20, 50, 100, 200], [0, 1]
PLATEAU = 0.9                                   # README §2 — chi mo ta
MIN_UNITS = 5                                   # luat Andy #70: lop < 5 don vi -> khong du bang chung
C1, C2, C3, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def lv(k, s):
    return CURVE[f"k{k}_s{s}"]


def e10_trainval():
    """F1 gop train-val cua EXP-010 (toan bo train) tai nguong da chon, moi seed."""
    out = []
    for s, v in sorted(E10["seeds"].items()):
        r = next(x for x in v["threshold_sweep_trainval"] if abs(x["t"] - v["threshold"]) < 1e-9)
        out.append(r["f1"])
    return out


def summary():
    e10 = e10_trainval()
    agg = {k: [lv(k, s)["trainval"]["aggregate"]["f1"] for s in SEEDS] for k in LEVELS}
    target = PLATEAU * float(np.median(e10))
    agg_enough = next((k for k in LEVELS if min(agg[k]) >= target), None)
    per = {}
    for c in CLS:
        f = {k: [lv(k, s)["trainval"]["per_class"][c]["f1"] for s in SEEDS] for k in LEVELS}
        units = {k: [lv(k, s)["per_class_sample"][c]["units"] for s in SEEDS] for k in LEVELS}
        frames = {k: [lv(k, s)["per_class_sample"][c]["frames"] for s in SEEDS] for k in LEVELS}
        end = float(np.median(f[200]))
        n_tv = lv(10, 0)["trainval"]["per_class"][c]["n_gold_trainval"]
        k_ok = next((k for k in LEVELS if end > 0 and min(f[k]) >= PLATEAU * end), None)
        if end == 0:
            verdict = "khong hoc duoc (F1 = 0 o moi muc)"
        elif k_ok and min(units[k_ok]) < MIN_UNITS:
            verdict = "khong du bang chung (< 5 don vi)"
        else:
            verdict = f"k{k_ok}" if k_ok else "chua dat"
        per[c] = {"f1": f, "units": units, "frames": frames, "k200_median": end, "n_gold_trainval": n_tv, "k_plateau": k_ok,
                  "verdict": verdict, "seed_spread_k200": abs(f[200][0] - f[200][1])}
    out = {"exp010_trainval_f1": e10, "target_aggregate": target, "aggregate_f1": agg, "aggregate_enough_level": agg_enough,
           "frames_total": {k: [lv(k, s)["n_frames"] for s in SEEDS] for k in LEVELS},
           "checkpoint": {k: [lv(k, s)["trainval"]["checkpoint_choice"]["chosen"] for s in SEEDS] for k in LEVELS},
           "per_class": per, "rule": f"muc nho nhat ma ca 2 seed >= {PLATEAU} x (gop: F1 EXP-010 train-val; theo lop: trung vi k200) — chi mo ta"}
    (RES / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return out


def _axes(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED)


def fig_aggregate(sm):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    x = np.array(LEVELS)
    for s, col in zip(SEEDS, (C1, C2)):
        ax.plot(x, [sm["aggregate_f1"][k][s] for k in LEVELS], "o-", color=col, lw=2, label=f"seed {s}")
    lo, hi = min(sm["exp010_trainval_f1"]), max(sm["exp010_trainval_f1"])
    ax.axhspan(lo, hi, color=C3, alpha=0.2, label=f"EXP-010, all train (3 seeds {lo:.2f}–{hi:.2f})")
    ax.axhline(sm["target_aggregate"], color=MUTED, ls="--", lw=1, label=f"0.9 × EXP-010 = {sm['target_aggregate']:.2f}")
    ax.set_xscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{k}\n({sm['frames_total'][k][0]:,} / {sm['frames_total'][k][1]:,})" for k in LEVELS], fontsize=8.5)
    ax.set_xlabel("images per class (total frames seed 0 / 1, incl. clean frames)", color=MUTED)
    ax.set_ylabel("box F1, class-aware, train-val", color=MUTED)
    ax.set_ylim(0, 1)
    _axes(ax)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    ax.set_title("Learning curve — all 7 classes pooled (RF-DETR Small, same recipe as EXP-010)", loc="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_curve_aggregate.png", dpi=170)
    plt.close(fig)


def fig_per_class(sm):
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.2), sharey=True)
    x = np.array(LEVELS)
    for ax, c in zip(axes.ravel(), CLS):
        p = sm["per_class"][c]
        for s, col in zip(SEEDS, (C1, C2)):
            ax.plot(x, [p["f1"][k][s] for k in LEVELS], "o-", color=col, lw=1.8, ms=4)
        for k in LEVELS:
            ax.text(k, -0.12, f"{min(p['units'][k])}–{max(p['units'][k])}", ha="center", fontsize=7, color=MUTED)
        ax.set_xscale("log")
        ax.set_xticks(x)
        ax.set_xticklabels([str(k) for k in LEVELS], fontsize=8)
        ax.set_ylim(-0.18, 1.05)
        ax.set_title(f"{NAME[c]}  (train-val labels {p['n_gold_trainval']})", loc="left", fontsize=9.5, color=INK)
        _axes(ax)
    ax = axes.ravel()[-1]
    ax.axis("off")
    tr = ax.transAxes
    ax.plot([0.05, 0.25], [0.75, 0.75], "o-", color=C1, transform=tr)
    ax.text(0.3, 0.75, "seed 0", va="center", transform=tr)
    ax.plot([0.05, 0.25], [0.6, 0.6], "o-", color=C2, transform=tr)
    ax.text(0.3, 0.6, "seed 1", va="center", transform=tr)
    ax.text(0.05, 0.45, "x: images per class\ngrey under axis: independent\ndefects (units) in training", fontsize=9, color=MUTED,
            va="top", transform=tr)
    fig.suptitle("Learning curve per class — box F1 on train-val", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIG / "fig2_curve_per_class.png", dpi=150)
    plt.close(fig)


def main():
    FIG.mkdir(exist_ok=True)
    sm = summary()
    fig_aggregate(sm)
    fig_per_class(sm)
    print("gop: EXP-010", [round(v, 3) for v in sm["exp010_trainval_f1"]], "muc tieu", round(sm["target_aggregate"], 3),
          "-> muc du", sm["aggregate_enough_level"])
    for c in CLS:
        p = sm["per_class"][c]
        print(f"{c:14s} k200 {p['k200_median']:.2f} k_plateau {p['k_plateau']} units {p['units'].get(p['k_plateau'])} -> {p['verdict']}")


if __name__ == "__main__":
    main()
