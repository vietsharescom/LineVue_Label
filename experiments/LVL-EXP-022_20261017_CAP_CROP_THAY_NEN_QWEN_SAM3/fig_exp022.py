"""Hinh bao cao LVL-EXP-022: (1) ROC B1 (EXP-021, ca anh) / B2a (crop) / B2b (thay nen) + diem Qwen hoi bang chu;
(2) heatmap tung bien the: anh bo cap | heatmap | phu + vung (anh loi / tot diem cao nhat + trung vi), ghi ten tep goc.
Chay: python experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/fig_exp022.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from sklearn.metrics import roc_curve  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIGS = HERE / "figs"
CABLE = ROOT / "data/clean/LineVue_v1_cable"
E21 = ROOT / "experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/results"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
COL = {"B1": "#8a8984", "B2a": "#eb6834", "B2b": "#2a78d6"}


def drafts(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5)


def fig_roc():
    fig, ax = plt.subplots(figsize=(6.6, 5.6), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    sets = [("B1", "cả ảnh (EXP-021)", E21 / "drafts_train_dev.jsonl", E21 / "metrics_train_dev.json", "S1_qwen_knn"),
            ("B2a", "dải cáp crop", HERE / "results/crop/drafts_train_dev.jsonl", HERE / "results/crop/metrics_train_dev.json", "S1_all"),
            ("B2b", "thay nền xám", HERE / "results/bgfill/drafts_train_dev.jsonl", HERE / "results/bgfill/metrics_train_dev.json", "S1_all")]
    for code, name, dp, mp, key in sets:
        d = drafts(dp)
        m = json.loads(mp.read_text(encoding="utf-8"))[key]
        fpr, tpr, _ = roc_curve([r["label"] == "anomaly" for r in d], [r["score_knn"] for r in d])
        ax.plot(fpr, tpr, color=COL[code], lw=2.2 if code == "B2b" else 1.6,
                label=f"{code} {name} — AUROC {m['auroc']:.2f} ({m['auroc_ci95_group'][0]:.2f}–{m['auroc_ci95_group'][1]:.2f})")
    for s in json.loads((ROOT / "experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/results/summary_train_dev.json").read_text(encoding="utf-8")):
        if s["form"] == "point" and s["model"].endswith("2b"):
            il = s["image_level"]
            ax.scatter([il["false_alarm_rate_good"]], [il["recall"]], s=45, color=INK2, zorder=3)
            ax.annotate("A1 Qwen hỏi bằng chữ (EXP-017, 2B point)", (il["false_alarm_rate_good"], il["recall"]), xytext=(6, -10),
                        textcoords="offset points", fontsize=6.6, color=INK2)
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.04)
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2)
    ax.set_ylabel("Bắt được ảnh lỗi (TPR)", fontsize=9, color=INK2)
    ax.set_title("Phương án B trên LineVue train_dev (296 ảnh): tách cáp (S0) trước khi so với ảnh tốt", fontsize=8.8, color=INK, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    _clean(ax)
    fig.tight_layout(); fig.savefig(FIGS / "fig1_roc_b1_b2a_b2b.png", facecolor=SURFACE); plt.close(fig)


def fig_heat(variant, code):
    d = drafts(HERE / f"results/{variant}/drafts_train_dev.jsonl")
    H = np.load(ROOT / f"runs/LVL-EXP-022/{variant}/heat_train_dev.npz")
    insp = lambda r: r["run"].startswith("inspection")                       # noqa: E731
    an = sorted([r for r in d if r["label"] == "anomaly" and insp(r)], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d if r["label"] == "good" and insp(r)], key=lambda r: -r["score_knn"])
    rows = [("ảnh LỖI điểm cao nhất", an[0]), ("ảnh LỖI điểm cao thứ 2", an[1]), ("ảnh LỖI điểm trung vị", an[len(an) // 2]),
            ("ảnh TỐT điểm cao nhất", gd[0]), ("ảnh TỐT điểm trung vị", gd[len(gd) // 2])]
    vmin = float(min(H[r["image_id"]].min() for _, r in rows)); vmax = float(max(H[r["image_id"]].max() for _, r in rows))
    wide = variant == "crop"
    fig, axs = plt.subplots(len(rows), 3, figsize=(15, (2.0 if wide else 3.0) * len(rows)), dpi=150,
                            gridspec_kw={"width_ratios": [1, 1.08, 1]})
    fig.patch.set_facecolor(SURFACE)
    for (title, r), (a0, a1, a2) in zip(rows, axs):
        im = Image.open(CABLE / variant / r["path"]).convert("RGB")
        h = H[r["image_id"]]
        a0.imshow(im); a0.axis("off")
        a0.set_title(f"{title} · điểm {r['score_knn']:.3f}{' · cờ ' + r['flags'] if r['flags'] else ''}\n{r['run']} f{r['frame']} · {Path(r['path']).stem}.jpg",
                     fontsize=6.4, color=INK, loc="left")
        hm = a1.imshow(h, cmap="inferno", vmin=vmin, vmax=vmax, interpolation="nearest", aspect="auto")
        a1.set_xticks([]); a1.set_yticks([])
        a1.set_title(f"heatmap {h.shape[1]} × {h.shape[0]} ô", fontsize=6.4, color=INK, loc="left")
        fig.colorbar(hm, ax=a1, fraction=0.035, pad=0.02).ax.tick_params(labelsize=6)
        hmap = Image.fromarray((plt.get_cmap("inferno")(np.clip((h - vmin) / (vmax - vmin), 0, 1))[:, :, :3] * 255).astype(np.uint8)).resize(im.size, Image.NEAREST)
        ov = Image.blend(im, hmap, 0.5)
        dr = ImageDraw.Draw(ov)
        for g in r["regions"]:
            ob = g.get("obb_cable_img") or (g["obb"] if variant == "bgfill" else None)
            pt = g.get("point_cable_img") or g["point"]
            if ob:
                dr.polygon([tuple(p) for p in ob], outline=(0, 255, 120), width=5)
            dr.ellipse([pt[0] - 16, pt[1] - 16, pt[0] + 16, pt[1] + 16], outline=(255, 255, 255), width=5)
        a2.imshow(ov); a2.axis("off")
        names = ", ".join(g.get("qwen_name") for g in r["regions"] if g.get("qwen_name"))
        a2.set_title(f"phủ + vùng ({len(r['regions'])}){' · Qwen: ' + names if names else ''}", fontsize=6.4, color=INK, loc="left")
    fig.suptitle(f"EXP-022 {code} ({'dải cáp crop, xoay ngang' if wide else 'thay nền xám'}) — heatmap \"mắt\" Qwen 2B so với ô cáp của 584 ảnh tốt (cùng thang màu)",
                 fontsize=9.3, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(FIGS / f"fig2_heat_{variant}.png", facecolor=SURFACE); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    fig_roc(); fig_heat("bgfill", "B2b"); fig_heat("crop", "B2a")
    print(sorted(p.name for p in FIGS.iterdir()))
