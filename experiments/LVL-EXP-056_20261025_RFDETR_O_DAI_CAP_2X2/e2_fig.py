"""Hinh 11 — E2 kiem cheo 5 phan theo luot (doc results/cv_e2/cham.json; khong tinh lai).
  python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/e2_fig.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "results" / "cv_e2" / "cham.json").read_text(encoding="utf-8"))["ket_qua"]
names = ["R1-tile", "R0-full", "gop", "R1-tile_han_muc_o"]
lab = {"R1-tile": "R1-tile\n(mốc)", "R0-full": "R0-full", "gop": "gộp\nR0 + R1", "R1-tile_han_muc_o": "R1-tile\nhạn mức ô"}
ser = [("R luật chạm", lambda r: r["main"]["r"], "#2a78d6"), ("P luật chạm", lambda r: r["main"]["p"], "#86b6ef"),
       ("F1", lambda r: r["main"]["f1"], "#1baf7a"), ("R IoU ≥ 0,3", lambda r: r["R_iou03"], "#eb6834")]
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.dpi": 160})
fig, ax = plt.subplots(figsize=(11, 4))
w = 0.2
for j, (s, f, c) in enumerate(ser):
    xs = [i + (j - 1.5) * w for i in range(len(names))]
    ys = [f(d[n]) for n in names]
    bars = ax.bar(xs, ys, w * 0.92, color=c, label=s, zorder=2)
    for b, y in zip(bars, ys):
        ax.text(b.get_x() + b.get_width() / 2, y + 0.01, f"{y:.2f}", ha="center", va="bottom", fontsize=7)
ax.set_xticks(range(len(names)))
ax.set_xticklabels([f"{lab[n]}\n(× {d[n]['dien_tich_trung_vi']:.1f} diện tích)" for n in names], fontsize=8)
ax.set_ylim(0, 0.8)
ax.grid(axis="y", color="#e4e3df", lw=0.6)
ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper left")
ax.set_title("Hình 11. E2 — kiểm chéo 5 phần theo lượt quay (100 ảnh / 738 vết / 15 lượt, ngoài-phần, K = 10): không nhánh nào thắng R1-tile theo luật ghi trước",
             loc="left", fontsize=9.5)
fig.tight_layout()
fig.savefig(HERE / "figs" / "fig11_e2_kiem_cheo.png")
print("ghi figs/fig11_e2_kiem_cheo.png")
