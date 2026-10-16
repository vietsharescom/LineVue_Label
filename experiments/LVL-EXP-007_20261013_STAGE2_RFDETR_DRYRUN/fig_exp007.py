"""Hinh cho bao cao Word EXP-007 — so doc tu results/dryrun.json + runs/LVL-EXP-007/<nhanh>/metrics.csv + nhan chuyen gia TRAIN
(khong GPU, khong gold, khong chay lai model).
  fig1_resources.png — giay / epoch + VRAM dinh (3 cach do) moi nhanh, so voi tran 5,5 GB (C1)
  fig2_data.png      — thanh phan tap thu kho: khung du mask / chi-box / sach, va so nhan theo lop o nhanh box vs mask (C2)
  fig3_examples.png  — 3 khung TRAIN: du mask (vao ca 2 nhanh) · chi-box (CHI nhanh box) · sach
Chay tu goc repo: python experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/fig_exp007.py
Mau: dataviz reference palette slot 1-3 (nhu EXP-003 / 005)."""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402
from lvl import masks  # noqa: E402

RES, FIG = HERE / "results", HERE / "figs"
D = json.loads((RES / "dryrun.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
GOLD = "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}
BR = (("box", "Box — RFDETRNano"), ("mask", "Mask — RFDETRSegNano"))


def _axes(ax, grid="x"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig1_resources():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.3), gridspec_kw={"width_ratios": [1, 1.6]})
    sec = [D["branches"][k]["seconds_per_epoch"] for k, _ in BR]
    ax.barh(range(2), sec, color=C1, height=0.5, edgecolor="white", linewidth=2)
    for i, v in enumerate(sec):
        ax.text(v + 0.4, i, f"{v:.1f} s".replace(".", ","), va="center", fontsize=9, color=INK)
    ax.set_yticks(range(2))
    ax.set_yticklabels([lab for _, lab in BR], color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, max(sec) * 1.35)
    ax.set_xlabel("giây / epoch (40 / 30 ảnh train, batch 2)", color=MUTED, fontsize=9)
    ax.set_title("Thời gian", loc="left", fontsize=10.5, color=INK)
    _axes(ax)
    keys = (("torch_allocated", "torch allocated", C1), ("torch_reserved", "torch reserved", C2), ("nvidia_smi_gpu", "nvidia-smi cả GPU*", C3))
    for j, (k, lab, col) in enumerate(keys):
        vals = [D["branches"][b]["vram_peak_mb"][k] / 1024 for b, _ in BR]
        y = np.arange(2) + (j - 1) * 0.25
        bx.barh(y, vals, height=0.23, color=col, edgecolor="white", linewidth=1.5, label=lab)
        for yi, v in zip(y, vals):
            bx.text(v + 0.05, yi, f"{v:.2f}".replace(".", ","), va="center", fontsize=8.5, color=INK)
    bx.axvline(5.5, color=INK, linestyle="--", linewidth=1.2)
    bx.text(5.47, -0.55, "trần C1 5,5 GB", ha="right", fontsize=8.5, color=INK)
    bx.axvline(6.0, color=MUTED, linewidth=1)
    bx.text(6.03, -0.55, "RTX 2060 6 GB", fontsize=8.5, color=MUTED)
    bx.set_yticks(range(2))
    bx.set_yticklabels(["" for _ in BR])
    bx.invert_yaxis()
    bx.set_xlim(0, 7)
    bx.set_xlabel("VRAM đỉnh (GB)", color=MUTED, fontsize=9)
    bx.set_title("VRAM đỉnh — 3 cách đo", loc="left", fontsize=10.5, color=INK)
    bx.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=3, frameon=False, fontsize=8.5)
    _axes(bx)
    fig.suptitle("C1: cả hai nhánh chạy hết 2 epoch, 0 OOM, dưới trần 5,5 GB  (* gồm ~1,1 GB tiến trình khác lúc chạy)",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIG / "fig1_resources.png", dpi=170)
    plt.close(fig)


def fig2_data():
    s = D["selection"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1, 1.3]})
    rows = [("Box — train", len(s["train_full_mask"]), len(s["train_box_only"]), len(s["train_clean"])),
            ("Box — valid", len(s["valid_full_mask"]), 0, 0),
            ("Mask — train", len(s["train_full_mask"]), 0, len(s["train_clean"])),
            ("Mask — valid", len(s["valid_full_mask"]), 0, 0)]
    for i, (lab, a, b, c) in enumerate(rows):
        left = 0
        for v, col, name in ((a, C1, "đủ mask"), (b, C2, "chỉ có box"), (c, C3, "sạch (không lỗi)")):
            ax.barh(i, v, left=left, color=col, height=0.55, edgecolor="white", linewidth=2, label=name if i == 0 else None)
            if v:
                ax.text(left + v / 2, i, str(v), ha="center", va="center", fontsize=8.5, color="white")
            left += v
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], color=INK)
    ax.invert_yaxis()
    ax.set_xlabel("số khung", color=MUTED, fontsize=9)
    ax.set_title("Khung vào từng nhánh — 0 khung chỉ-box ở nhánh mask", loc="left", fontsize=10, color=INK)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    _axes(ax)
    tc = D["train_class_counts"]
    cls = sorted(tc["box"], key=lambda c: -tc["box"][c])
    y = np.arange(len(cls))
    bx.barh(y - 0.18, [tc["box"][c] for c in cls], height=0.34, color=C1, edgecolor="white", linewidth=1.5, label="nhãn nhánh box")
    bx.barh(y + 0.18, [tc["mask"][c] for c in cls], height=0.34, color=C2, edgecolor="white", linewidth=1.5, label="nhãn nhánh mask")
    bx.set_yticks(y)
    bx.set_yticklabels([NAME[c] for c in cls], color=INK)
    bx.invert_yaxis()
    bx.set_xlabel("số nhãn train", color=MUTED, fontsize=9)
    bx.set_title("Nhãn theo lớp (train) — đủ 7 lớp ở cả hai nhánh", loc="left", fontsize=10, color=INK)
    bx.legend(loc="lower right", frameon=False, fontsize=8.5)
    _axes(bx)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_data.png", dpi=170)
    plt.close(fig)


def fig3_examples():
    ctx = exp003.Ctx(exp003.cfg_load())
    s = D["selection"]
    def inside(f):
        """Dien tich mask NAM TRONG box cua no; mask tran box > 10 % -> loai (chon vi du ro, khong phai ca lech nhan)."""
        tot = 0
        for a in ctx.ann[f]:
            g = masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)
            x, y, w, h = (int(round(v)) for v in a["bbox"])
            ins = int(g[y:y + h, x:x + w].sum())
            if g.sum() and ins / g.sum() < 0.9:
                return -1
            tot += ins
        return tot
    area = {f: inside(f) for f in s["train_full_mask"]}
    picks = [(max(area, key=area.get), "Đủ mask → vào nhánh box VÀ nhánh mask"),
             (s["train_box_only"][0], "Chỉ có box (thiếu mask) → CHỈ nhánh box"),
             (s["train_clean"][0], "Sạch (không lỗi) → cả hai nhánh, làm mẫu âm")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 2.9))
    for ax, (f, title) in zip(axes, picks):
        img = Image.open(ctx.path(f)).convert("RGB")
        W, H = img.size
        ann = ctx.ann.get(f, [])
        ov = np.zeros((H, W, 4))
        for a in ann:
            if a["mask"] is not None:
                ov[masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)] = (*matplotlib.colors.to_rgb(GOLD), 0.5)
        ax.imshow(img)
        ax.imshow(ov)
        for k, a in enumerate(ann):
            x, y, w, h = a["bbox"]
            ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=C2, lw=1.8))
            ax.text(x, y - 8 - 60 * k, NAME[a["class_id"]], fontsize=7.5, color="white", bbox={"fc": C2, "ec": "none", "pad": 1})
        ax.set_title(f"{title}\n{f} · {len(ann)} nhãn", fontsize=8.8, loc="left", color=INK)
        ax.axis("off")
    fig.suptitle("Box cam = nhãn box · tô xanh lá = mask chuyên gia (TRAIN v3, không gold)", x=0.01, ha="left", fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIG / "fig3_examples.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig1_resources()
    fig2_data()
    fig3_examples()
    print("->", FIG)
