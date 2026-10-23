"""LVL-RPT-026 hinh (CPU) tu EXP-048 results (c7.json, inventory.json, gt_summary.json). Khong chay lai model.
  python docs/records/reports/LVL-RPT-026_20261023_THUOC_DO_GT1_GT2_GOLD_V2/fig026.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R48 = ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT" / "results"
C7 = json.loads((R48 / "c7.json").read_text(encoding="utf-8"))["table"]
INV = json.loads((R48 / "inventory.json").read_text(encoding="utf-8"))
GT = json.loads((R48 / "gt_summary.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
GPT, QW = "#2a78d6", "#eb6834"


def _style(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(axis=grid, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def dataset():
    sp = INV["split_v4"]
    order = ["train_fit", "train_dev", "gold_dev (⊂ train_dev)", "hold", "test"]
    lab = {"train_fit": "train_fit", "train_dev": "train_dev\n(ngoài gold_dev)", "gold_dev (⊂ train_dev)": "gold_dev\n= GT1 / GT2",
           "hold": "hold", "test": "test = gold_final\n(inspection_14)"}
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=150)
    a = [sp[k]["anomaly_khach"] for k in order]
    g = [sp[k]["good_khach"] for k in order]
    ax.barh(range(len(order)), a, color="#eb6834", height=0.6, label="anomaly (nhãn khách)")
    ax.barh(range(len(order)), g, left=a, color="#1baf7a", height=0.6, label="good (nhãn khách)")
    for k, key in enumerate(order):
        ax.text(a[k] + g[k] + 15, k, f"{sp[key]['images']} ảnh · {sp[key]['runs']} lượt quay", va="center", fontsize=7, color=INK2)
    ax.set_yticks(range(len(order)), [lab[k] for k in order], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1650)
    ax.set_xlabel("số ảnh", color=INK2, fontsize=8)
    ax.set_title("LineVue phép chia v4 (2.230 ảnh) — thước GT1 / GT2 nằm trên 50 ảnh gold_dev", fontsize=9, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    _style(ax, "x")
    fig.tight_layout()
    fig.savefig(FIGS / "dataset.png")


def gt_composition():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.3), dpi=150)
    sizes = ["rất nhỏ < 1.500 px² (< ~39 × 39)", "vừa 1.500–6.000", "lớn 6.000–30.000", "rất lớn ≥ 30.000"]
    short = ["rất nhỏ\n< 1.500 px²", "vừa\n1.500–6.000", "lớn\n6.000–30.000", "rất lớn\n≥ 30.000"]
    g1 = [GT["GT1_gold_andy"]["by_size"].get(s, 0) for s in sizes]
    ad = [GT["GT2_added"]["by_size"].get(s, 0) for s in sizes]
    ax = axes[0]
    ax.bar(range(4), g1, color="#c3c2b7", label="GT1 gold_andy v1 (188)")
    ax.bar(range(4), ad, bottom=g1, color=QW, label="+ 59 vết thêm → GT2 (247)")
    for k in range(4):
        ax.text(k, g1[k] + ad[k] + 2, f"{g1[k]} + {ad[k]}", ha="center", fontsize=7, color=INK2)
    ax.set_xticks(range(4), short, fontsize=7)
    ax.set_ylabel("số vết", color=INK2, fontsize=8)
    ax.set_title("Cỡ box GT: 75 % vết thêm là chấm rất nhỏ", fontsize=8.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=7)
    _style(ax)
    ax = axes[1]
    bs = GT["GT2_added"]["by_source"]
    keys = sorted(bs, key=lambda k: -bs[k])
    ax.barh(range(len(keys)), [bs[k] for k in keys], color=[QW if "Qwen" in k else (GPT if "GPT" in k else "#c3c2b7") for k in keys])
    for k, key in enumerate(keys):
        ax.text(bs[key] + 0.5, k, str(bs[key]), va="center", fontsize=7, color=INK2)
    ax.set_yticks(range(len(keys)), keys, fontsize=7)
    ax.invert_yaxis()
    ax.set_title("59 vết thêm theo nguồn đã khoanh (box của nguồn)", fontsize=8.5, color=INK, loc="left")
    _style(ax, "x")
    fig.tight_layout()
    fig.savefig(FIGS / "gt_composition.png")


def before_after():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), dpi=150)
    rulers = [("gold_v1", "GT1 (188)"), ("A", "GT2 (247)"), ("A_strict", "GT2 bỏ chấm nhỏ (196)")]
    ax = axes[0]
    w = 0.38
    for j, (src, col, lab) in enumerate((("GPT S2", GPT, "GPT S2"), ("Qwen A11_vote2", QW, "Qwen A11_vote2"))):
        xs = [k + (j - 0.5) * w for k in range(len(rulers))]
        vals = [C7[src][r]["f1"] for r, _ in rulers]
        ax.bar(xs, vals, w - 0.03, color=col, label=lab)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.01, f"{v:.3f}", ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(rulers)), [n for _, n in rulers], fontsize=8)
    ax.set_ylim(0, 0.55)
    ax.set_ylabel("F1 tìm vùng @ IoU 0,3", color=INK2, fontsize=8)
    ax.set_title("Cùng box dự đoán — chỉ đổi thước → F1 đổi", fontsize=8.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=7, loc="upper left")
    _style(ax)
    ax = axes[1]
    cats = (("tp", "#1baf7a", "TP"), ("fp", "#eb6834", "FP"), ("fn", "#c3c2b7", "FN"))
    rows = [("GPT S2", "gold_v1", "GPT · GT1"), ("GPT S2", "A", "GPT · GT2"), ("Qwen A11_vote2", "gold_v1", "Qwen · GT1"),
            ("Qwen A11_vote2", "A", "Qwen · GT2")]
    for k, (s, r, lab) in enumerate(rows):
        left = 0
        for c, col, cl in cats:
            v = C7[s][r][c]
            ax.barh(k, v, left=left, color=col, height=0.6, label=cl if k == 0 else None)
            ax.text(left + v / 2, k, str(v), ha="center", va="center", fontsize=7, color="white" if c != "fn" else INK)
            left += v
    ax.set_yticks(range(len(rows)), [r[2] for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("số box", color=INK2, fontsize=8)
    ax.set_title("TP / FP / FN — box FP được xác nhận chuyển thành TP", fontsize=8.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    _style(ax, "x")
    fig.tight_layout()
    fig.savefig(FIGS / "before_after.png")


if __name__ == "__main__":
    FIGS.mkdir(parents=True, exist_ok=True)
    dataset()
    gt_composition()
    before_after()
    print("figs ->", FIGS)
