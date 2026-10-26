"""LVL-EXP-054 — hinh bao cao (AIMS §13.1 E7). Doc results/ (khong chay lai model).
  python experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/make_figs.py
  -> figs/b1_recall_fp_theo_k.png (B1: R@k va FP / anh theo so nhap / anh, P1 ca dai vs T4-P1 4 doan)"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES, FIGS = HERE / "results", HERE / "figs"
COL = {"P1": "#2a78d6", "T4-P1": "#eb6834"}          # bang mau chuan (dataviz palette.md) — slot 1, 2, thu tu co dinh
NAME = {"P1": "P1 cả dải (mốc)", "T4-P1": "T4-P1 chia 4 đoạn"}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def _ax(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def b1():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = json.loads((RES / "selection_B1.json").read_text(encoding="utf-8"))
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150)
    for a, r in d["score"].items():
        ks = sorted(int(k) for k in r["curve"])
        for ax, key in zip(axs, ("r", "fp_per_image")):
            ys = [r["curve"][str(k)][key] for k in ks]
            ax.plot(ks, ys, color=COL[a], lw=2, marker="o", ms=5, label=NAME[a])
            ax.annotate(f"{ys[-1]:.2f}", (ks[-1], ys[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    fp_cap = 1.5 * d["score"]["P1"]["main"]["fp_per_image"]
    axs[1].axhline(fp_cap, color=INK2, lw=1, ls="--")
    axs[1].annotate(f"ngân sách FP = 1,5 × mốc = {fp_cap:.2f}", (5.3, fp_cap), xytext=(0, -13), textcoords="offset points", fontsize=8, color=INK2)
    axs[0].set_title("Recall (ghép tâm 1–1) theo số nháp / ảnh", fontsize=10, color=INK, loc="left")
    axs[1].set_title("FP / ảnh theo số nháp / ảnh", fontsize=10, color=INK, loc="left")
    for ax in axs:
        _ax(ax)
        ax.set_xlabel("K (số nháp / ảnh)", fontsize=9, color=INK2)
        ax.set_xticks(range(1, 11))
    axs[0].legend(frameon=False, fontsize=9, loc="upper left")
    r2 = d["rule_2b_T4P1_vs_P1"]
    fig.suptitle(f"EXP-054 B1 — VALID 15 ảnh / 172 vết · luật 2b: {r2['label']} (ΔR@10 {r2['d_recall']:+.3f}, "
                 f"{r2['units_better']} video; trượt ngân sách FP)", fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    FIGS.mkdir(exist_ok=True)
    out = FIGS / "b1_recall_fp_theo_k.png"
    fig.savefig(out, facecolor="#fcfcfb")
    print("ghi", out)


def nguon_valid():
    """Cong A tren VALID: R@k cac nguon (RF-DETR R1-tile · N3 · GPT P1 · N2 Qwen M) + F1@10 truoc / sau loc Qwen tren box RF-DETR."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = json.loads((RES / "score_qwen_valid.json").read_text(encoding="utf-8"))
    b1 = json.loads((RES / "selection_B1.json").read_text(encoding="utf-8"))["score"]["P1"]
    src = [("RF-DETR R1-tile (bản thử)", d["rfdetr"]["khong_qwen"], "#2a78d6"), ("N3 = GPT P1 ∪ N2 (mốc cổng A)", d["n3_valid"], "#eb6834"),
           ("GPT P1 cả dải", b1, "#1baf7a"), ("N2 bản đồ + Qwen M (top 5)", d["n2"]["M"], "#eda100")]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150)
    for name, r, c in src:
        ks = sorted(int(k) for k in r["curve"])
        ys = [r["curve"][str(k)]["r"] for k in ks]
        axs[0].plot(ks, ys, color=c, lw=2, marker="o", ms=4, label=name)
        axs[0].annotate(f"{ys[-1]:.2f}", (ks[-1], ys[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8, color=INK)
    axs[0].set_title("Recall (ghép tâm 1–1) theo số nháp / ảnh", fontsize=10, color=INK, loc="left")
    axs[0].set_xlabel("K (số nháp / ảnh)", fontsize=9, color=INK2)
    axs[0].set_xticks(range(1, 11))
    axs[0].legend(frameon=False, fontsize=8, loc="upper left")
    lab = ["không Qwen", "lọc Qwen M", "lọc Qwen M2", "lọc Qwen N2"]
    vals = [d["rfdetr"]["khong_qwen"]["main"]["f1"]] + [d["rfdetr"][v]["sau_loc"]["main"]["f1"] for v in ("M", "M2", "N2")]
    bars = axs[1].bar(range(4), vals, color=["#2a78d6"] + ["#c3c2b7"] * 3, width=0.6)
    for b, v in zip(bars, vals):
        axs[1].annotate(f"{v:.2f}", (b.get_x() + b.get_width() / 2, v), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9, color=INK)
    axs[1].set_xticks(range(4), lab)
    axs[1].set_title("F1@10 box RF-DETR trước / sau Qwen loại box (t = trung vị)", fontsize=10, color=INK, loc="left")
    for ax in axs:
        _ax(ax)
    r2 = d["rule_2b_rfdetr_vs_n3"]
    fig.suptitle(f"EXP-054 — VALID 15 ảnh / 172 vết · cổng A RF-DETR vs N3: {r2['label']} (ΔR@10 {r2['d_recall']:+.2f}, {r2['units_better']} video) · Qwen kiểm lần hai: dừng",
                 fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    out = FIGS / "nguon_valid_cong_a_qwen.png"
    fig.savefig(out, facecolor="#fcfcfb")
    print("ghi", out)


if __name__ == "__main__":
    b1()
    if (RES / "score_qwen_valid.json").exists():
        nguon_valid()
