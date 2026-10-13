"""Hinh LVL-RPT-008: thao tac nguoi phai lam theo lop — nhap BOX (EXP-005) vs nhap DIEM (EXP-008), 2B va 4B.
So doc tu experiments/LVL-EXP-005_*/results/ops.json + LVL-EXP-008_*/results/ops.json (khong GPU).
Chay tu goc repo: python docs/records/reports/LVL-RPT-008_20261013_STAGE1_BOX_VS_POINT/fig_rpt008.py"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E = ROOT / "experiments"
BOX = json.loads((E / "LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS" / "results" / "ops.json").read_text(encoding="utf-8"))
PT = json.loads((E / "LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3" / "results" / "ops.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5})
C_DEL, C_EDIT, C_ADD = "#eb6834", "#2a78d6", "#1baf7a"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}


def parts(d):
    return d.get("DELETE", 0), d.get("EDIT_any", 0) + d.get("EDIT_class", 0), d.get("ADD", 0)


def main():
    fig, axes = plt.subplots(1, 2, figsize=(11, 6.2), sharey=True, sharex=True)
    for ax, k, lab in zip(axes, ("qwen3vl_2b", "qwen3vl_4b"), ("Qwen3-VL 2B", "Qwen3-VL 4B")):
        cls = list(BOX["models"][k]["per_class"])
        ys, labels = [], []
        for i, c in enumerate(cls):
            for j, (src, tag) in enumerate(((BOX, "box"), (PT, "điểm"))):
                y = i * 2.6 + j * 1.05
                d, e, a = parts(src["models"][k]["per_class"].get(c, {}))
                ax.barh(y, d, color=C_DEL, height=0.9, edgecolor="white", linewidth=1.5, label="DELETE (xoá nháp thừa)" if i == j == 0 else None)
                ax.barh(y, e, left=d, color=C_EDIT, height=0.9, edgecolor="white", linewidth=1.5, label="EDIT (sửa box / mask / lớp)" if i == j == 0 else None)
                ax.barh(y, a, left=d + e, color=C_ADD, height=0.9, edgecolor="white", linewidth=1.5, label="ADD (vẽ thêm vật sót)" if i == j == 0 else None)
                ax.text(d + e + a + 0.8, y, str(d + e + a), va="center", fontsize=8.5, color=INK)
                ys.append(y)
                labels.append(f"{NAME[c]} · {tag}")
        ax.set_yticks(ys)
        ax.set_yticklabels(labels, fontsize=8.5, color=INK)
        tb = sum(parts(BOX["models"][k]["totals"]))
        tp = PT["models"][k]["operations_total"]
        ax.set_title(f"{lab}: box {tb} · điểm {tp} thao tác (ACCEPT 0 · 0)", loc="left", fontsize=10.5, color=INK)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="x", color=GRID)
        ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED)
        ax.set_xlabel("số thao tác người phải làm (20 khung DEV)", color=MUTED)
    axes[0].invert_yaxis()
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"Nháp box vs nháp điểm — gán từ đầu ≈ {BOX['models']['qwen3vl_2b']['n_gold']} thao tác cho cả 20 khung",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    (HERE / "figs").mkdir(exist_ok=True)
    fig.savefig(HERE / "figs" / "fig1_box_vs_point_ops.png", dpi=170)
    print("->", HERE / "figs" / "fig1_box_vs_point_ops.png")


def fig_qwen_only():
    """Phan 1: Qwen rieng (chua SAM 3) — trung / thua / sot, box vs diem, 2B / 4B (results/qwen_only.json)."""
    Q = json.loads((HERE / "results" / "qwen_only.json").read_text(encoding="utf-8"))
    rows = [("box_qwen3vl_2b", "2B · box"), ("point_qwen3vl_2b", "2B · điểm"), ("box_qwen3vl_4b", "4B · box"), ("point_qwen3vl_4b", "4B · điểm")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axes[0]
    for i, (k, lab) in enumerate(rows):
        m = Q["models"][k]
        y = i + (0.35 if i >= 2 else 0)
        ax.barh(y, m["tp"], color=C_ADD, height=0.7, edgecolor="white", linewidth=1.5, label="trúng (lỗi thật được tìm)" if i == 0 else None)
        ax.barh(y, m["fn"], left=m["tp"], color="#c3c2b7", height=0.7, edgecolor="white", linewidth=1.5, label="sót (lỗi thật bị bỏ)" if i == 0 else None)
        ax.barh(y, m["fp"], left=m["tp"] + m["fn"], color=C_DEL, height=0.7, edgecolor="white", linewidth=1.5, label="thừa (trả sai / lớp vắng)" if i == 0 else None)
        ax.text(m["tp"] + m["fn"] + m["fp"] + 2, y, f"{m['tp']} · {m['fn']} · {m['fp']}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks([i + (0.35 if i >= 2 else 0) for i in range(4)])
    ax.set_yticklabels([lab for _, lab in rows], color=INK)
    ax.invert_yaxis()
    ax.set_xlabel(f"số box / điểm (20 nhãn chuyên gia trên 20 khung)", color=MUTED)
    ax.set_title("Qwen trả gì: trúng · sót · thừa", loc="left", fontsize=10.5, color=INK)
    ax2 = axes[1]
    for i, (k, lab) in enumerate(rows):
        m = Q["models"][k]
        y = i + (0.35 if i >= 2 else 0)
        ax2.plot(m["recall"] * 100, y - 0.13, "o", color=C_ADD, ms=9, mec="white", mew=1.5, label="Recall (tìm được / 20)" if i == 0 else None)
        ax2.plot(m["precision"] * 100, y + 0.13, "s", color=C_DEL, ms=9, mec="white", mew=1.5, label="Precision (đúng / đã trả)" if i == 0 else None)
        ax2.text(m["recall"] * 100 + 3, y - 0.13, f"{m['recall'] * 100:.0f} %", va="center", fontsize=8.5, color=INK)
    ax2.set_yticks([i + (0.35 if i >= 2 else 0) for i in range(4)])
    ax2.set_yticklabels([])
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("%", color=MUTED)
    ax2.set_title("Recall vs Precision", loc="left", fontsize=10.5, color=INK)
    for a_ in axes:
        for s in ("top", "right", "left"):
            a_.spines[s].set_visible(False)
        a_.grid(axis="x", color=GRID)
        a_.set_axisbelow(True)
        a_.tick_params(colors=MUTED)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    fig.legend(h1 + h2, l1 + l2, loc="lower center", ncol=5, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(HERE / "figs" / "fig0_qwen_only.png", dpi=170)
    print("->", HERE / "figs" / "fig0_qwen_only.png")


if __name__ == "__main__":
    main()
    fig_qwen_only()
