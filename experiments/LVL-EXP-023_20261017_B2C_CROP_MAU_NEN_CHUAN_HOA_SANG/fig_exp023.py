"""Hinh LVL-EXP-023: (1) ROC 5 nhanh B2a / B2b / B2c-1 / 2 / 3; (2) anh ghep top-1 / top-3 o (CUNG 32 anh nhu EXP-022 Hinh 4)
cho B2c-1 (xam) va B2c-3 (xanh + CLAHE). Chay: python experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/fig_exp023.py"""
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from sklearn.metrics import roc_curve  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CABLE = ROOT / "data/clean/LineVue_v1_cable"
E22 = ROOT / "experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/results"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
ARMS = [("B2a crop", E22 / "crop", "#eb6834", 1.4), ("B2b thay nền", E22 / "bgfill", "#2a78d6", 2.2),
        ("B2c-1 crop + xám", HERE / "results/crop_gray", "#1f9e6b", 1.8), ("B2c-2 crop + xanh lá", HERE / "results/crop_green", "#8a5cd1", 1.4),
        ("B2c-3 crop + xanh lá + CLAHE", HERE / "results/crop_green_clahe", "#c9a227", 1.4)]


def drafts(p):
    return [json.loads(l) for l in (p / "drafts_train_dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def fig_roc():
    cmp_ = json.loads((HERE / "results/compare_bootstrap.json").read_text(encoding="utf-8"))["auroc"]
    keys = ["B2a crop", "B2b bgfill", "B2c-1 crop_gray", "B2c-2 crop_green", "B2c-3 crop_green_clahe"]
    fig, ax = plt.subplots(figsize=(6.8, 5.6), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    for (name, p, col, lw), k in zip(ARMS, keys):
        d = drafts(p)
        fpr, tpr, _ = roc_curve([r["label"] == "anomaly" for r in d], [r["score_knn"] for r in d])
        ax.plot(fpr, tpr, color=col, lw=lw, label=f"{name} — AUROC {cmp_[k]:.2f}")
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2); ax.set_ylabel("Bắt được ảnh lỗi (TPR)", fontsize=9, color=INK2)
    ax.set_title("EXP-023 — crop + màu nền / chuẩn hoá sáng (B2c) so với B2a / B2b, train_dev 296 ảnh", fontsize=8.8, color=INK, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK2, labelsize=7.5)
    fig.tight_layout(); fig.savefig(HERE / "figs/fig1_roc_5_nhanh.png", facecolor=SURFACE); plt.close(fig)


def fig_review(variant, title):
    """Cung 32 anh cua EXP-022 Hinh 4 (chon theo diem B2a + seed 0) de so truc tiep."""
    d22 = drafts(E22 / "crop")
    an = sorted([r for r in d22 if r["label"] == "anomaly"], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d22 if r["label"] == "good"], key=lambda r: -r["score_knn"])
    rng = random.Random(0)
    ids = [r["image_id"] for r in an[:12]] + [r["image_id"] for r in rng.sample(an[12:], 12)] + [r["image_id"] for r in gd[:4]] \
        + [r["image_id"] for r in rng.sample(gd[4:], 4)]
    d = {r["image_id"]: r for r in drafts(HERE / f"results/{variant}")}
    H = np.load(ROOT / f"runs/LVL-EXP-023/{variant}/heat_train_dev.npz")
    fig, axs = plt.subplots(8, 4, figsize=(18, 15), dpi=130)
    for ax, i in zip(axs.flat, ids):
        r = d[i]
        im = Image.open(CABLE / variant / r["path"]).convert("RGB")
        h = H[i]
        gh, gw = h.shape
        cw, ch = im.width / gw, im.height / gh
        dr = ImageDraw.Draw(im)
        for k, idx in enumerate(np.argsort(h.ravel())[::-1][:3]):
            y, x = divmod(int(idx), gw)
            dr.rectangle([x * cw, y * ch, (x + 1) * cw, (y + 1) * ch], outline=(255, 40, 40) if k == 0 else (255, 210, 0), width=6 if k == 0 else 4)
        ax.imshow(im); ax.axis("off")
        ax.set_title(f"{r['label']} · điểm {r['score_knn']:.3f} · {r['run'].replace('inspection_', 'insp ')} f{r['frame']}\n{Path(r['path']).stem}", fontsize=6, loc="left")
    fig.suptitle(f"{title} — ô ĐỎ = top-1, VÀNG = top-2 / 3 (cùng 32 ảnh như EXP-022 Hình 4; hàng 1–3 = 12 ảnh lỗi điểm B2a cao nhất)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(HERE / f"figs/fig2_review_{variant}.png"); plt.close(fig)


if __name__ == "__main__":
    (HERE / "figs").mkdir(exist_ok=True)
    fig_roc(); fig_review("crop_gray", "B2c-1 crop + xám"); fig_review("crop_green_clahe", "B2c-3 crop + xanh lá + CLAHE")
    print(sorted(p.name for p in (HERE / "figs").iterdir()))
