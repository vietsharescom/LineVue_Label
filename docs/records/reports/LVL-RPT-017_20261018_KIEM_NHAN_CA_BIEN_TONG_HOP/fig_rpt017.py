"""RPT-017 — hinh tong hop (doc results/ EXP-031 / EXP-032, khong chay model).
  python docs/records/reports/LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/fig_rpt017.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FIGS = HERE / "figs"
BLUE, ORANGE, AQUA, INK, MUTED, GRID, SURF = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e", "#e4e3df", "#f0efec"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white"})
E31 = ROOT / "experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/results/metrics.json"
E32 = ROOT / "experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/results/metrics.json"


def rows():
    m31, m32 = json.loads(E31.read_text(encoding="utf-8")), json.loads(E32.read_text(encoding="utf-8"))
    out = [("Qwen-kNN A — cả khung (mốc)", "Qwen", m32["A"]["auroc_within"], m32["A"]["ci95"], m32["A"]["fp_good"]["fp_rate"])]
    for k, lab in [("B1", "Qwen-kNN B1 — dải cáp"), ("B1_sat", "Qwen-kNN B1-sát"), ("C1", "Qwen-kNN C1 — ô cáp"), ("C2", "Qwen-kNN C2 — ô cáp ×2")]:
        v = m32["variants"][k]
        out.append((lab, "Qwen", v["auroc_within"], v["ci95"], v["fp_good"]["fp_rate"]))
    for k, lab, fam in [("dinov2_tile", "DINOv2-small — ô cáp", "DINOv2"), ("dinov2_full", "DINOv2-small — cả khung (phụ)", "DINOv2"),
                        ("patchcore", "PatchCore WRN50 — ô cáp", "PatchCore"), ("anomalyclip", "AnomalyCLIP — ô cáp (zero-shot)", "AnomalyCLIP")]:
        v = m31["branches"].get(k, {})
        if "auroc_within" in v:
            out.append((lab, fam, v["auroc_within"], v["ci95"], v["fp_good"]["fp_rate"]))
    return out


def fig_detectors():
    r = rows()
    col = {"Qwen": MUTED, "DINOv2": BLUE, "PatchCore": AQUA, "AnomalyCLIP": ORANGE}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.5, 1]}, sharey=True)
    y = np.arange(len(r))
    v = [x[2] for x in r]
    a1.barh(y, v, xerr=[[x[2] - x[3][0] for x in r], [x[3][1] - x[2] for x in r]], color=[col[x[1]] for x in r], height=0.62,
            error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
    for yi, x in zip(y, v):
        a1.text(0.02, yi, f"{x:.3f}", va="center", color="white", fontsize=9, fontweight="bold")
    a1.axvline(0.5, color=MUTED, ls="--", lw=1)
    a1.axvline(r[0][2], color=INK, lw=1)
    a1.set_yticks(y, [x[0] for x in r]); a1.invert_yaxis(); a1.set_xlim(0, 1)
    a1.set_xlabel("AUROC trong lượt, train_dev 296 ảnh (KTC 95 %) — vạch đen = mốc Qwen-kNN A")
    a1.grid(axis="x", color=GRID); a1.set_axisbelow(True)
    f = [x[4] * 100 for x in r]
    a2.barh(y, f, color=[col[x[1]] for x in r], height=0.62)
    for yi, x in zip(y, f):
        a2.text(x + 0.4, yi, f"{x:.1f} %", va="center", fontsize=9, color=INK)
    a2.set_xlim(0, 30); a2.set_xlabel("FP vị trí: % ảnh good có ≥ 1 vùng")
    a2.grid(axis="x", color=GRID); a2.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=col[k]) for k in col]
    a2.legend(handles, list(col), loc="lower right", frameon=False)
    fig.suptitle("Hình 1 — Mọi detector đã thử trên cùng tập (EXP-030 / 031 / 032). Chỉ 5 / 14 lượt có đủ 2 nhãn → KTC rộng", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(FIGS / "rpt017_detectors.png", dpi=110); plt.close(fig)


def box(ax, x, y, w, h, text, fc, ec=MUTED, fs=8.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 1.3})


def fig_flow():
    fig, ax = plt.subplots(figsize=(13, 6.4))
    ax.set_xlim(0, 13); ax.set_ylim(0, 6.6); ax.axis("off")
    box(ax, 0.2, 5.4, 2.4, 0.9, "Dữ liệu khách\n2 thư mục good / anomaly\n+ mô tả bằng lời", SURF)
    box(ax, 3.0, 5.4, 2.6, 0.9, "Chia theo nhóm vật lý\n(phép chia v4)", SURF)
    box(ax, 6.1, 5.4, 3.0, 0.9, "hold 424 + inspection_14 226\nKHOÁ — không quét / xem / sửa", "#fde8de", ec=ORANGE, bold=True)
    box(ax, 3.0, 3.9, 2.6, 0.9, "train_fit 1.283 + train_dev 296\n→ quét 3 model, out-of-fold", "#e3eefb", ec=BLUE)
    arrow(ax, 2.6, 5.85, 3.0, 5.85); arrow(ax, 5.6, 5.85, 6.1, 5.85); arrow(ax, 4.3, 5.4, 4.3, 4.8)
    groups = [("1 Đồng thuận với nhãn", "kiểm ngẫu nhiên 5–10 %"), ("2 Đồng thuận ngược nhãn", "xem ưu tiên 1"),
              ("3 Model bất đồng / vùng chồng", "xem ưu tiên 2"), ("4 Không chắc", "xem ưu tiên 3")]
    for i, (g, n) in enumerate(groups):
        x = 0.2 + i * 3.2
        box(ax, x, 2.4, 2.9, 0.9, f"{g}\n({n})", "white", ec=BLUE)
        arrow(ax, 4.3, 3.9, x + 1.45, 3.3)
    box(ax, 2.2, 1.0, 8.6, 0.9, "Người xem (theo đợt, xen ~10 % ảnh ngẫu nhiên mù): Keep Original · Move → Good / Anomaly · Uncertain\n"
        "+ thẻ 'ca biên / lỗi tinh vi', 'biến thể hợp lệ Good' + khoanh vị trí lỗi (gộp P0b)", "#e7f6ef", ec=AQUA)
    for i in range(4):
        arrow(ax, 0.2 + i * 3.2 + 1.45, 2.4, 6.5, 1.9)
    outs = [("Tập đã kiểm\n(train / bộ nhớ good)", BLUE), ("Gold — tách riêng\nKHÔNG train (SRS-CS-003)", ORANGE),
            ("Tập ca biên\nchấm riêng — thử thách khách", AQUA), ("Tỉ lệ Move / Uncertain\n= nhiễu nhãn / mơ hồ", MUTED)]
    for i, (t, c) in enumerate(outs):
        x = 0.2 + i * 3.2
        box(ax, x, 0.0, 2.9, 0.75, t, "white", ec=c)
        arrow(ax, 6.5, 1.0, x + 1.45, 0.75)
    ax.text(9.4, 4.3, "Số khách quan cuối cùng:\nchấm MỘT LẦN trên hold\n(nhãn khách) khi cấu hình đã khoá", fontsize=8.5, color=ORANGE)
    fig.suptitle("Hình 2 — Quy trình đề xuất: quét kiểm nhãn + tập ca biên + Gold (trao đổi #772–#790, chờ CONS-030 / FID-014)", fontsize=11, color=INK)
    fig.savefig(FIGS / "rpt017_flow.png", dpi=110, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    fig_detectors()
    fig_flow()
    print("xong: figs/rpt017_detectors.png, rpt017_flow.png ·", [x[0] for x in rows()])
