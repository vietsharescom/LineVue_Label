"""LVL-EXP-055 — hinh bao cao (AIMS §13.1 E7). Doc results/selection.json (khong chay lai model).
  python experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/make_figs.py
  -> figs/n2_kho_recall_fp_theo_k.png (N2 top 5: kho B0′ moc vs B1-vung du / khac video — R@k va FP / anh)"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES, FIGS = HERE / "results", HERE / "figs"
ORDER = ["N2 B0′ (moc)", "N2″ B1-du", "N2″ B1-khacvideo"]
COL = dict(zip(ORDER, ("#2a78d6", "#eb6834", "#1baf7a")))     # bang mau chuan (dataviz palette.md) slot 1-3, thu tu co dinh
NAME = dict(zip(ORDER, ("Kho B0′ (mốc, 390 ảnh)", "Kho B1-vùng đủ (45 ảnh)", "Kho B1-vùng khác video GT3 (13 ảnh)")))
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def _ax(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = json.loads((RES / "selection.json").read_text(encoding="utf-8"))
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150)
    for a in ORDER:
        r = d["score"][a]
        ks = sorted(int(k) for k in r["curve"])
        for ax, key in zip(axs, ("r", "fp_per_image")):
            ys = [r["curve"][str(k)][key] for k in ks]
            ax.plot(ks, ys, color=COL[a], lw=2, marker="o", ms=5, label=NAME[a])
    for ax, t in zip(axs, ("Recall (ghép tâm 1–1) theo số nháp / ảnh", "FP / ảnh theo số nháp / ảnh")):
        _ax(ax)
        ax.set_title(t, fontsize=10, color=INK, loc="left")
        ax.set_xlabel("K (số nháp / ảnh; N2 tối đa 5)", fontsize=9, color=INK2)
        ax.set_xticks(range(1, 11))
    axs[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle(f"EXP-055 — N2 (bản đồ S4 + S5, Qwen M, top 5) trên VALID 15 ảnh / 172 vết · luật 2b: cả hai kho INCONCLUSIVE",
                 fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    FIGS.mkdir(exist_ok=True)
    out = FIGS / "n2_kho_recall_fp_theo_k.png"
    fig.savefig(out, facecolor="#fcfcfb")
    print("ghi", out)


if __name__ == "__main__":
    main()
