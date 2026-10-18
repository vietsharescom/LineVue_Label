"""EXP-031 — hinh minh hoa cho README / Word (QĐ 41, CA-025). CPU.
  python experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/make_figs.py"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp031 as X  # noqa: E402

FIGS = HERE / "figs"
BLUE, ORANGE, AQUA, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white"})
NAMES = {"dinov2_tile": "E1-B DINOv2 — ô cáp", "dinov2_full": "DINOv2 — cả khung (phụ)", "patchcore": "E1-C1 PatchCore — ô cáp",
         "anomalyclip": "E1-ZS1 AnomalyCLIP — ô cáp"}
COL = {"qwen": MUTED, "dinov2_tile": BLUE, "dinov2_full": BLUE, "patchcore": AQUA, "anomalyclip": ORANGE}


def pick(rows, cmap):
    return next(r for r in rows if r["role"] == "train_dev" and r["run"] == "inspection_04" and r["label"] == "anomaly" and r["image_id"] in cmap)


def fig_inputs(r, cm):
    ims, tiles, _ = X.tiles_of(r, cm)
    fig = plt.figure(figsize=(13, 4.6))
    gs = fig.add_gridspec(1, 5, width_ratios=[1.1, 1, 1, 1, 1])
    a = fig.add_subplot(gs[0]); a.imshow(X.load_img(r)); a.set_title("DINOv2 cả khung (phụ)\nbgfill → 1344 × 756", fontsize=9); a.axis("off")
    for j, (sz, lab) in enumerate([(448, "DINOv2 ô cáp → 448\n(32 × 32 patch)"), (256, "PatchCore ô cáp → 256\n(lưới 32 × 32)"),
                                   (518, "AnomalyCLIP ô cáp → 518\n(zero-shot)")]):
        a = fig.add_subplot(gs[j + 1]); a.imshow(np.asarray(Image.fromarray(ims[0]).resize((sz, sz), Image.BICUBIC))); a.set_title(lab, fontsize=9); a.axis("off")
    a = fig.add_subplot(gs[4]); a.imshow(np.hstack([np.pad(t, ((0, 0), (0, 6), (0, 0)), constant_values=255) for t in ims]))
    a.set_title(f"{len(ims)} ô vuông cạnh = bề rộng dải\nchồng 25 % (chung mọi nhánh ô)", fontsize=9); a.axis("off")
    fig.suptitle(f"Hình 1 — Đầu vào từng nhánh (một ảnh lỗi, {r['run']}); ô 1 phóng theo cỡ vào model", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(FIGS / "e31_inputs.png", dpi=110); plt.close(fig)


def fig_maps(r, cm):
    src = np.asarray(Image.open(X.ROOT / cm["source_path"]).convert("RGB"))
    mask = X.load_mask(r)
    x1, y1, x2, y2 = json.loads(cm["crop_xyxy"])
    fig, ax = plt.subplots(1, 4, figsize=(13, 4.4))
    for a, k in zip(ax, NAMES):
        z = np.load(X.RUNS / f"maps_{k}.npz")
        m = dict(zip(list(z["ids"]), z["maps"]))[r["image_id"]]
        sub = m[mask[::max(1, mask.shape[0] // m.shape[0]), ::max(1, mask.shape[1] // m.shape[1])][:m.shape[0], :m.shape[1]]] if False else m
        lo, hi = np.percentile(sub, 5), np.percentile(sub, 99.5)
        up = np.asarray(Image.fromarray(((np.clip(m, lo, hi) - lo) / max(hi - lo, 1e-9)).astype(np.float32)).resize((src.shape[1], src.shape[0]), Image.NEAREST))
        up = np.where(mask, up, np.nan)
        a.imshow(src[y1:y2, x1:x2]); a.imshow(up[y1:y2, x1:x2], cmap="magma", alpha=0.55, vmin=0, vmax=1)
        a.set_title(NAMES[k], fontsize=9); a.axis("off")
    fig.suptitle("Hình 2 — Bản đồ điểm (lưới 23 × 42, chuẩn hoá trong ảnh, chỉ trong mask cáp) — cùng ảnh lỗi; chưa có vết khoanh để đối chiếu",
                 fontsize=10.5, color=INK)
    fig.savefig(FIGS / "e31_maps.png", dpi=110, bbox_inches="tight"); plt.close(fig)


def fig_results():
    m = json.loads((X.RES / "metrics.json").read_text(encoding="utf-8"))
    b = dict(m["baseline_qwen_knn"])
    b["fp_good"] = json.loads((X.B030 / "results" / "metrics.json").read_text(encoding="utf-8"))["regions_A"]["fp_good"]   # FP A — EXP-030
    ks = ["qwen"] + list(NAMES)
    lab = {"qwen": "Qwen-kNN A (mốc EXP-030)", **NAMES}
    get = lambda k: b if k == "qwen" else m["branches"][k]   # noqa: E731
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(14, 4.4))
    y = np.arange(len(ks))
    v = [get(k)["auroc_within"] for k in ks]
    a1.barh(y, v, xerr=[[v[i] - get(k)["ci95"][0] for i, k in enumerate(ks)], [get(k)["ci95"][1] - v[i] for i, k in enumerate(ks)]],
            color=[COL[k] for k in ks], height=0.6, error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
    for yi, x in zip(y, v):
        a1.text(0.02, yi, f"{x:.3f}", va="center", color="white", fontsize=9, fontweight="bold")
    a1.axvline(0.5, color=MUTED, ls="--", lw=1)
    a1.set_yticks(y, [lab[k] for k in ks]); a1.invert_yaxis(); a1.set_xlim(0, 1)
    a1.set_xlabel("AUROC trong lượt (KTC 95 %)"); a1.set_title("Chỉ số chính (QĐ 39)", fontsize=10)
    a1.grid(axis="x", color=GRID); a1.set_axisbelow(True)
    k2 = list(NAMES); y2 = np.arange(len(k2))
    d = [m["branches"][k]["delta_vs_qwen_knn"] for k in k2]
    a2.errorbar(d, y2, xerr=[[d[i] - m["branches"][k]["delta_ci95"][0] for i, k in enumerate(k2)],
                             [m["branches"][k]["delta_ci95"][1] - d[i] for i, k in enumerate(k2)]],
                fmt="o", color=INK, ecolor=INK, capsize=3, markersize=7)
    a2.axvline(0, color=MUTED, lw=1)
    a2.set_yticks(y2, [lab[k] for k in k2]); a2.invert_yaxis()
    a2.set_xlabel("Δ AUROC trong lượt so Qwen-kNN (KTC ghép cặp)"); a2.set_title("KTC không chứa 0 = hơn mốc rõ", fontsize=10)
    a2.grid(axis="x", color=GRID); a2.set_axisbelow(True)
    f = [get(k)["fp_good"]["fp_rate"] * 100 for k in ks]
    a3.barh(y, f, color=[COL[k] for k in ks], height=0.6)
    for yi, x in zip(y, f):
        a3.text(x + 0.4, yi, f"{x:.1f} %", va="center", fontsize=9, color=INK)
    a3.set_yticks(y, [lab[k] for k in ks]); a3.invert_yaxis(); a3.set_xlim(0, 30)
    a3.set_xlabel("% ảnh good có ≥ 1 vùng (FP vị trí)"); a3.set_title("FP trên good", fontsize=10)
    a3.grid(axis="x", color=GRID); a3.set_axisbelow(True)
    fig.suptitle("Hình 3 — FID-013 vòng 1 trên train_dev 296 ảnh (5 / 14 lượt có đủ 2 nhãn)", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(FIGS / "e31_results.png", dpi=110); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    rows, cmap, *_ = X.load_sets()
    r = pick(rows, cmap)
    fig_inputs(r, cmap[r["image_id"]])
    fig_maps(r, cmap[r["image_id"]])
    fig_results()
    print("xong: figs/e31_inputs.png, e31_maps.png, e31_results.png ·", r["image_id"])
