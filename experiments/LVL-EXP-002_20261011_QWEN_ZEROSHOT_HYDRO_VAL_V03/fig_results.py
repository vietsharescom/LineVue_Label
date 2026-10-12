"""Hinh tong hop ket qua EXP-002 (Andy #278 "ve bieu do dep, truc quan"): 4 o — F1 / P / R gop · F1 theo lop · P vs R theo lop ·
F1 theo nguong IoU. So doc tu results/metrics_*.json (khong go tay). Chay: python experiments/LVL-EXP-002_.../fig_results.py"""
import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
RES, FIG = HERE / "results", HERE / "figs"
KEYS = {"qwen3vl_2b": ("Qwen3-VL 2B", "#2f6db5"), "qwen3vl_4b": ("Qwen3-VL 4B", "#d9661f")}
MIN_UNITS = 5                                   # FID-001: < 5 loi doc lap -> chi mo ta
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

M = {k: json.loads((RES / f"metrics_{k}.json").read_text(encoding="utf-8"))["gold_v1"] for k in KEYS}
CLS = sorted(M["qwen3vl_2b"]["per_class"], key=lambda c: max(100 * (M[k]["per_class"][c]["f1"] or 0) for k in KEYS))


def p(x):
    return 100 * (x or 0)


fig, ax = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("EXP-002 — Qwen3-VL 2B vs 4B tìm lỗi (box) trên hydro_sim gold v1 · 289 khung · 494 box · F1 @ IoU 0,3\nCột TRÁI = GỘP (7 lớp = 1 lớp “lỗi”)   ·   Cột PHẢI = TÁCH 7 LỚP (phải đúng tên lớp)",
             fontsize=13, fontweight="bold")

# A — gop
a = ax[0, 0]
w, x = 0.36, np.arange(3)
for i, (k, (lab, col)) in enumerate(KEYS.items()):
    g = M[k]["aggregate"]
    v = [p(g["f1"]), p(g["precision"]), p(g["recall"])]
    b = a.bar(x + (i - 0.5) * w, v, w, color=col, label=lab)
    lo, hi = p(g["f1_ci95"][0]), p(g["f1_ci95"][1])
    a.errorbar(x[0] + (i - 0.5) * w, v[0], yerr=[[v[0] - lo], [hi - v[0]]], color="black", capsize=4, lw=1)
    for r, val in zip(b, v):
        a.text(r.get_x() + r.get_width() / 2, val + 1, f"{val:.1f}", ha="center", fontsize=10, fontweight="bold")
a.set_xticks(x, ["F1", "Precision\n(box đúng / box vẽ)", "Recall\n(lỗi tìm được / lỗi thật)"])
a.set_ylim(0, 60)
a.set_ylabel("%")
a.set_title("A. GỘP (7 lớp = 1 lớp “lỗi”, không xét tên lớp) — 2B ≈ 4B", loc="left", fontweight="bold")
a.legend(frameon=False)

# B — F1 theo lop
b = ax[0, 1]
y = np.arange(len(CLS))
for i, (k, (lab, col)) in enumerate(KEYS.items()):
    v = [p(M[k]["per_class"][c]["f1"]) for c in CLS]
    bars = b.barh(y + (i - 0.5) * 0.38, v, 0.38, color=col, label=lab)
    for r, val in zip(bars, v):
        b.text(val + 0.8, r.get_y() + r.get_height() / 2, f"{val:.1f}", va="center", fontsize=8.5)
for j, c in enumerate(CLS):
    n = M["qwen3vl_2b"]["per_class"][c]["n_units"]
    if n < MIN_UNITS:
        b.axhspan(j - 0.5, j + 0.5, color="#eeeeee", zorder=0)
lab_y = [f"{c}\n{M['qwen3vl_2b']['per_class'][c]['n_gt']} box · {M['qwen3vl_2b']['per_class'][c]['n_units']} nhóm" for c in CLS]
b.set_yticks(y, lab_y, fontsize=8.5)
b.set_xlim(0, 60)
b.set_xlabel("F1 %")
b.set_title("B. TÁCH 7 LỚP — F1, phải đúng tên lớp\n(nền xám = < 5 nhóm độc lập → chỉ mô tả)", loc="left", fontweight="bold")
b.legend(frameon=False, loc="lower right")

# C — P vs R
c_ = ax[1, 1]
rr = np.linspace(0.5, 100, 200)
for f in (10, 20, 40, 60):
    pp = np.where(2 * rr > f, f * rr / np.maximum(2 * rr - f, 1e-9), -1)
    ok = (pp > 0) & (pp <= 100)
    c_.plot(rr[ok], pp[ok], color="#bbbbbb", lw=0.8, ls="--")
    c_.text(95, f * 95 / (2 * 95 - f), f"F1={f}", fontsize=7.5, color="#888888", va="bottom")
for k, (lab, col) in KEYS.items():
    for cl in CLS:
        d = M[k]["per_class"][cl]
        c_.scatter(p(d["recall"]), p(d["precision"]), s=d["n_gt"] * 3, color=col, alpha=0.65, edgecolor="white", label=lab)
        if k == "qwen3vl_4b" and p(d["recall"]) > 10:
            c_.annotate(cl, (p(d["recall"]), p(d["precision"])), fontsize=8, xytext=(8, 4), textcoords="offset points")
c_.annotate("bent · long scratch · spaced\n(cả 2 model ≈ 0)", (3, 2), xytext=(8, 14), textcoords="offset points", fontsize=8,
            arrowprops={"arrowstyle": "-", "color": "#888888"})
c_.annotate("2B (xanh) và 4B (cam)\ncùng lớp nằm sát nhau", (46, 11), xytext=(52, 22), fontsize=8, color="#555555",
            arrowprops={"arrowstyle": "->", "color": "#888888"})
h, l_ = c_.get_legend_handles_labels()
c_.legend(h[::len(CLS)], l_[::len(CLS)], frameon=False, loc="upper left")
c_.set_xlim(0, 100)
c_.set_ylim(0, 60)
c_.set_xlabel("Recall % (tìm được bao nhiêu lỗi thật)")
c_.set_ylabel("Precision % (box vẽ ra đúng bao nhiêu)")
c_.set_title("C. TÁCH 7 LỚP — Precision vs Recall: hầu hết P < 15 %, vẽ thừa", loc="left", fontweight="bold")

# D — nguong IoU
d_ = ax[1, 0]
thr = [0.3, 0.5, 0.7]
for k, (lab, col) in KEYS.items():
    g = M[k]["aggregate"]
    v = [p(g["f1"]), p(g["f1_iou0.5"]), p(g["f1_iou0.7"])]
    d_.plot(thr, v, marker="o", color=col, lw=2, label=lab)
    for t, val in zip(thr, v):
        d_.annotate(f"{val:.1f}", (t, val), xytext=(0, 8 if k == "qwen3vl_2b" else -15), textcoords="offset points",
                    ha="center", fontsize=9, color=col, fontweight="bold")
d_.set_xticks(thr, ["IoU ≥ 0,3\n(chấm chính)", "IoU ≥ 0,5", "IoU ≥ 0,7\n(box rất sát)"])
d_.set_ylim(0, 45)
d_.set_ylabel("F1 gộp %")
d_.set_title("D. GỘP — đòi box sát hơn → F1 giảm mạnh: box lệch vị trí", loc="left", fontweight="bold")
d_.legend(frameon=False)

plt.tight_layout(rect=(0, 0, 1, 0.95))
FIG.mkdir(exist_ok=True)
plt.savefig(FIG / "fig6_results_overview.png", dpi=150)
print("->", FIG / "fig6_results_overview.png")


# ============================================================================= Hinh 2: cach danh gia (giản đồ evaluation) + TP / FP / FN
from matplotlib.patches import FancyBboxPatch  # noqa: E402

fig, (top, bot) = plt.subplots(2, 1, figsize=(14, 7.5), gridspec_kw={"height_ratios": [0.75, 1]})
fig.suptitle("EXP-002 — Cách đánh giá detect và kết quả đếm (gold v1, gộp mọi lỗi, IoU ≥ 0,3)", fontsize=13, fontweight="bold")
top.set_xlim(0, 100)
top.set_ylim(0, 26)
top.axis("off")
steps = [(1, "Đầu vào\nẢnh hydro_sim\ngold v1 · 289 khung\n+ câu hỏi 1 lớp", "#e8eef7"),
         (21, "Model\nQwen3-VL 2B / 4B\nzero-shot", "#fbe6d5"),
         (41, "Đầu ra\nBox dự đoán, gộp 7 lớp\n(bỏ box trùng IoU ≥ 0,5)\n2B 772 · 4B {n4} box", "#e8eef7"),
         (61, "Ghép 1–1 với box gold\n(gộp: không xét tên lớp;\nHungarian) đúng khi IoU ≥ 0,3", "#eef5e9"),
         (81, "Đếm\nTP · FP · FN\n→ P · R · F1", "#f3e8f5")]
n4 = M["qwen3vl_4b"]["aggregate"]["n_pred"]
for x0, txt, col in steps:
    top.add_patch(FancyBboxPatch((x0, 9), 17, 15, boxstyle="round,pad=0.4", fc=col, ec="#1f3a5f", lw=1.3))
    top.text(x0 + 8.5, 16.5, txt.replace("{n4}", str(n4)), ha="center", va="center", fontsize=9.5)
for x0 in (18.6, 38.6, 58.6, 78.6):
    top.annotate("", (x0 + 2.2, 16.5), (x0, 16.5), arrowprops={"arrowstyle": "-|>", "color": "#1f3a5f", "lw": 1.6})
top.text(50, 3.5, "TP = box đúng (ghép được box gold)   ·   FP = box thừa (không ghép được)   ·   FN = lỗi bị sót (box gold không ai ghép)\n"
         "Precision = TP / (TP + FP)   ·   Recall = TP / (TP + FN)   ·   F1 = 2·P·R / (P + R)",
         ha="center", va="center", fontsize=9.5, color="#333333")

names = [KEYS[k][0] for k in KEYS]
g = {k: M[k]["aggregate"] for k in KEYS}
y = np.arange(len(KEYS))
parts = [("tp", "TP — box đúng", "#3a9d5d"), ("fp", "FP — box thừa", "#d9534f"), ("fn", "FN — lỗi bị sót", "#9e9e9e")]
left = np.zeros(len(KEYS))
for key, lab, col in parts:
    v = np.array([g[k][key] for k in KEYS])
    bars = bot.barh(y, v, left=left, color=col, label=lab, height=0.5)
    for r, val in zip(bars, v):
        bot.text(r.get_x() + r.get_width() / 2, r.get_y() + r.get_height() / 2, str(val), ha="center", va="center",
                 color="white", fontweight="bold")
    left += v
for i, k in enumerate(KEYS):
    tp, fp, fn = g[k]["tp"], g[k]["fp"], g[k]["fn"]
    bot.text(left[i] + 15, i,
             f"Precision = TP / (TP + FP) = {tp} / {tp + fp} = {p(g[k]['precision']):.1f} %\n"
             f"Recall     = TP / (TP + FN) = {tp} / {tp + fn} = {p(g[k]['recall']):.1f} %\n"
             f"F1         = 2·TP / (2·TP + FP + FN) = {2 * tp} / {2 * tp + fp + fn} = {p(g[k]['f1']):.1f} %",
             va="center", fontsize=9.5, family="DejaVu Sans Mono")
bot.set_yticks(y, names)
bot.invert_yaxis()
bot.set_xlim(0, left.max() + 820)
bot.set_xlabel("Số box")
bot.legend(frameon=False, loc="lower right", ncol=3)
bot.set_title("Từ số đếm ra chỉ số — box thừa (FP) gần gấp 3 box đúng (TP) → Precision thấp", loc="left", fontweight="bold")
plt.tight_layout(rect=(0, 0, 1, 0.95))
plt.savefig(FIG / "fig7_evaluation.png", dpi=150)
print("->", FIG / "fig7_evaluation.png")