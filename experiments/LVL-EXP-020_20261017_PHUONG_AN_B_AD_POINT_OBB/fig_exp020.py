"""Hinh bao cao LVL-EXP-020: (1) duong ROC B2 kNN / B3 probe + diem Qwen (EXP-017 / 018); (2) AUROC theo luot;
(3) anh vi du heatmap + point + OBB, ghi ten tep goc (TP / FN / FP / TN theo B2).
Chay: python experiments/LVL-EXP-020_20261017_PHUONG_AN_B_AD_POINT_OBB/fig_exp020.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from sklearn.metrics import roc_curve  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES, FIGS, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-020"
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
C_KNN, C_PROBE, C_QWEN = "#2a78d6", "#eb6834", "#8a8984"


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5)


def drafts():
    return [json.loads(l) for l in (RES / "drafts_train_dev_knn.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def qwen_points():
    out = []
    p17 = ROOT / "experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/results/summary_train_dev.json"
    for s in json.loads(p17.read_text(encoding="utf-8")):
        if s["form"] == "point":
            il = s["image_level"]
            out.append((f"Qwen {s['model'][-2:].upper()} EXP-017", il["false_alarm_rate_good"], il["recall"]))
    p18 = ROOT / "experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/results/summary_train_dev.json"
    if p18.exists():
        for s in json.loads(p18.read_text(encoding="utf-8")):
            if s["prompt"] != "P0_exp017":
                il = s["image_level"]
                out.append((f"Qwen {s['model'][-2:].upper()} {s['prompt'][:2]}", il["fpr"], il["tpr"]))
    return out


def fig_roc(m, d):
    fig, ax = plt.subplots(figsize=(6.4, 5.4), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    y = [r["label"] == "anomaly" for r in d]
    for key, col, name in (("score_knn", C_KNN, "B2 kNN"), ("score_probe", C_PROBE, "B3 probe")):
        fpr, tpr, _ = roc_curve(y, [r[key] for r in d])
        res = m["B2_knn" if key == "score_knn" else "B3_probe"]
        ax.plot(fpr, tpr, color=col, lw=2, label=f"{name} — AUROC {res['auroc']:.2f} (KTC {res['auroc_ci95_group'][0]:.2f}–{res['auroc_ci95_group'][1]:.2f})")
    for name, x, yv in qwen_points():
        ax.scatter([x], [yv], s=40, color=C_QWEN, zorder=3)
        ax.annotate(name, (x, yv), xytext=(5, -9), textcoords="offset points", fontsize=6.3, color=INK2)
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.04)
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2)
    ax.set_ylabel("Bắt được ảnh lỗi (TPR)", fontsize=9, color=INK2)
    ax.set_title("Phương án B trên LineVue train_dev (296 ảnh)\nđường = model học từ ảnh khách · chấm xám = Qwen zero-shot (một điểm, không có điểm số)",
                 fontsize=8.8, color=INK, loc="left")
    ax.legend(fontsize=7.2, frameon=False, loc="lower right")
    _clean(ax)
    fig.tight_layout(); fig.savefig(FIGS / "fig1_roc.png", facecolor=SURFACE); plt.close(fig)


def fig_runs(m):
    runs = [r for r in m["B2_knn"]["by_run"] if m["B2_knn"]["by_run"][r]["auroc"] is not None]
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    xs = np.arange(len(runs))
    for off, key, col, name in ((-0.2, "B2_knn", C_KNN, "B2 kNN"), (0.2, "B3_probe", C_PROBE, "B3 probe")):
        v = [m[key]["by_run"][r]["auroc"] for r in runs]
        ax.bar(xs + off, v, width=0.38, color=col, label=name)
        for x, val, r in zip(xs, v, runs):
            b = m[key]["by_run"][r]
            ax.text(x + off, val + 0.02, f"{val:.2f}\n{b['tp'] + b['fn']}/{b['fp'] + b['tn']}", ha="center", fontsize=5.5, color=INK2)
    ax.axhline(0.5, color=GRID, ls="--", lw=1)
    ax.set_xticks(xs, [r.replace("inspection_", "insp ") for r in runs], fontsize=7, color=INK2)
    ax.set_ylim(0, 1.2)
    ax.set_title("AUROC theo lượt (chỉ lượt có cả ảnh lỗi và ảnh tốt) — số dưới = ảnh lỗi / ảnh tốt; vạch đứt = đoán mò",
                 fontsize=8.5, color=INK, loc="left")
    ax.legend(fontsize=7.5, frameon=False)
    _clean(ax)
    fig.tight_layout(); fig.savefig(FIGS / "fig2_auroc_by_run.png", facecolor=SURFACE); plt.close(fig)


def fig_examples(m, d):
    ps = np.load(RUNS / "patch_scores_train_dev.npy")
    idx = {r["image_id"]: i for i, r in enumerate(d)}
    an = sorted([r for r in d if r["label"] == "anomaly"], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d if r["label"] == "good"], key=lambda r: -r["score_knn"])
    pick = [("TP — ảnh lỗi điểm cao nhất", an[0]), ("TP — ảnh lỗi điểm cao thứ 2", an[1]), ("FN — ảnh lỗi điểm thấp nhất", an[-1]),
            ("ảnh lỗi điểm trung vị", an[len(an) // 2]), ("FP — ảnh tốt điểm cao nhất", gd[0]), ("FP — ảnh tốt điểm cao thứ 2", gd[1]),
            ("TN — ảnh tốt điểm thấp nhất", gd[-1]), ("ảnh tốt điểm trung vị", gd[len(gd) // 2])]
    lo, hi = float(np.percentile(ps, 50)), float(np.percentile(ps, 99.9))
    cmap = plt.get_cmap("inferno")
    fig, axs = plt.subplots(2, 4, figsize=(16, 6.8), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    for ax, (title, r) in zip(axs.flat, pick):
        im = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
        h = ps[idx[r["image_id"]]].reshape(36, 64)
        hm = Image.fromarray((cmap(np.clip((h - lo) / (hi - lo), 0, 1))[:, :, :3] * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR)
        im = Image.blend(im, hm, 0.4)
        dr = ImageDraw.Draw(im)
        for k, g in enumerate(r["regions"]):
            if g["obb"]:
                dr.polygon([tuple(p) for p in g["obb"]], outline=(0, 255, 120), width=6)
            x, y = g["point"]
            dr.ellipse([x - 18, y - 18, x + 18, y + 18], outline=(255, 255, 255), width=6)
        im.thumbnail((640, 360))
        ax.imshow(im); ax.axis("off")
        flag = "báo lỗi" if r["flag_knn"] else "không báo"
        ax.set_title(f"{title} · {flag}\nnhãn khách: {r['label']} · {r['run']} f{r['frame']} · điểm {r['score_knn']:.3f}\n{Path(r['path']).name}",
                     fontsize=6.3, color=INK)
    fig.suptitle("Ví dụ B2 kNN — màu nóng = ô khác ảnh tốt nhiều; vòng trắng = point, khung xanh = OBB (tối đa 3 vùng / ảnh)",
                 fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.02, wspace=0.05, hspace=0.5)
    fig.savefig(FIGS / "fig3_examples_point_obb.png", facecolor=SURFACE); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    m = json.loads((RES / "metrics_train_dev.json").read_text(encoding="utf-8"))
    d = drafts()
    fig_roc(m, d); fig_runs(m); fig_examples(m, d)
    print(sorted(p.name for p in FIGS.iterdir()))
