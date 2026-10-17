"""Hinh LVL-EXP-024: (1) AUROC theo muc bo o hiem r (bgfill / crop, KTC nhom); (2) anh ghep VUNG (gom vung, ban r tot nhat)
tren cung 32 anh EXP-022 Hinh 4 (bien the crop + bgfill). Chay: python experiments/LVL-EXP-024_20261017_LAM_SACH_BO_NHO_GOM_VUNG/fig_exp024.py"""
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CABLE = ROOT / "data/clean/LineVue_v1_cable"
E22 = ROOT / "experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/results"
COL = {"bgfill": "#2a78d6", "crop": "#eb6834"}


def drafts(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def fig_auroc():
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
    for k, (v, name) in enumerate((("bgfill", "B2b thay nền"), ("crop", "B2a crop"))):
        m = json.loads((HERE / f"results/{v}/metrics_train_dev.json").read_text(encoding="utf-8"))["by_removal"]
        rs = sorted(m, key=int)
        x = [int(r) + (k - 0.5) * 0.4 for r in rs]
        y = [m[r]["auroc"] for r in rs]
        lo = [m[r]["auroc"] - m[r]["auroc_ci95_group"][0] for r in rs]
        hi = [m[r]["auroc_ci95_group"][1] - m[r]["auroc"] for r in rs]
        ax.errorbar(x, y, yerr=[lo, hi], fmt="o-", color=COL[v], capsize=3, label=name)
        for xi, yi in zip(x, y):
            ax.annotate(f"{yi:.2f}", (xi, yi), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.axhline(0.5, color="#d0d0cc", ls="--")
    ax.set_xlabel("bỏ r % ô hiếm nhất khỏi bộ nhớ ảnh tốt", fontsize=9); ax.set_ylabel("AUROC train_dev (KTC nhóm)", fontsize=9)
    ax.set_title("EXP-024 — làm sạch bộ nhớ: AUROC theo r (r = 0 = EXP-022)", fontsize=9, loc="left")
    ax.legend(fontsize=8, frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(HERE / "figs/fig1_auroc_theo_r.png"); plt.close(fig)


def fig_regions(variant, title):
    d22 = drafts(E22 / "crop/drafts_train_dev.jsonl")
    an = sorted([r for r in d22 if r["label"] == "anomaly"], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d22 if r["label"] == "good"], key=lambda r: -r["score_knn"])
    rng = random.Random(0)
    ids = [r["image_id"] for r in an[:12]] + [r["image_id"] for r in rng.sample(an[12:], 12)] + [r["image_id"] for r in gd[:4]] \
        + [r["image_id"] for r in rng.sample(gd[4:], 4)]
    d = {r["image_id"]: r for r in drafts(HERE / f"results/{variant}/drafts_train_dev.jsonl")}
    fig, axs = plt.subplots(8, 4, figsize=(18, 15 if variant == "crop" else 22), dpi=120)
    for ax, i in zip(axs.flat, ids):
        r = d[i]
        im = Image.open(CABLE / variant / r["path"]).convert("RGB")
        dr = ImageDraw.Draw(im)
        for k, g in enumerate(r["regions"]):
            col = (255, 40, 40) if k == 0 else (255, 210, 0)
            if g["obb"]:
                dr.polygon([tuple(p) for p in g["obb"]], outline=col, width=6 if k == 0 else 4)
            x, y = g["point"]
            dr.ellipse([x - 14, y - 14, x + 14, y + 14], outline=(255, 255, 255), width=5)
        ax.imshow(im); ax.axis("off")
        ax.set_title(f"{r['label']} · điểm {r['score_knn']:.3f} · {len(r['regions'])} vùng · {r['run'].replace('inspection_', 'insp ')} f{r['frame']}\n{Path(r['path']).stem}",
                     fontsize=6, loc="left")
    fig.suptitle(f"{title} — VÙNG gom (làm mượt σ 1 ô, bỏ viền mask): đỏ = vùng tổng điểm lớn nhất, vàng = vùng 2 / 3, vòng trắng = point (cùng 32 ảnh EXP-022 Hình 4)",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(HERE / f"figs/fig2_vung_{variant}.png"); plt.close(fig)


if __name__ == "__main__":
    (HERE / "figs").mkdir(exist_ok=True)
    fig_auroc(); fig_regions("crop", "B2a crop + làm sạch bộ nhớ"); fig_regions("bgfill", "B2b thay nền + làm sạch bộ nhớ")
    print(sorted(p.name for p in (HERE / "figs").iterdir()))
