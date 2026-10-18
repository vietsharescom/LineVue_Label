"""EXP-032 — hinh minh hoa cho README / Word (QĐ 41, CA-025: >= 1 hinh dau vao + >= 1 hinh ket qua). CPU.
  python experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/make_figs.py"""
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
import exp032 as X  # noqa: E402

FIGS = HERE / "figs"
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white"})
NAMES = {"B1": "B1 — dải cáp có lề", "B1_sat": "B1-sát — mask không nới, lề 0", "C1": "C1 — ô vuông", "C2": "C2 — ô vuông phóng ×2"}


def pick(rows, cmap):
    return next(r for r in rows if r["role"] == "train_dev" and r["run"] == "inspection_04" and r["label"] == "anomaly" and r["image_id"] in cmap)


def fig_inputs(r, cm):
    fig = plt.figure(figsize=(13, 5.2))
    gs = fig.add_gridspec(2, 5, height_ratios=[1, 1])
    bg = np.asarray(Image.open(X.CABLE / "bgfill" / X.png(r)).convert("RGB"))
    ax = fig.add_subplot(gs[:, 0]); ax.imshow(bg); ax.set_title("A — cả khung bgfill\n(EXP-030)", fontsize=9); ax.axis("off")
    for j, (k, row) in enumerate([("B1", 0), ("B1_sat", 1)]):
        ims, _, _ = X.inputs(r, cm, X.C["variants"][k])
        a = fig.add_subplot(gs[row, 1:3]); a.imshow(ims[0]); a.set_title(NAMES[k] + " (đã xoay 90°)", fontsize=9); a.axis("off")
    ims, tiles, _ = X.inputs(r, cm, X.C["variants"]["C1"])
    a = fig.add_subplot(gs[0, 3:5]); a.imshow(np.hstack([np.pad(t, ((0, 0), (0, 8), (0, 0)), constant_values=255) for t in ims]))
    a.set_title(f"C1 — {len(ims)} ô vuông cạnh = bề rộng dải, chồng 25 %", fontsize=9); a.axis("off")
    z, _, _ = X.inputs(r, cm, X.C["variants"]["C2"])
    a = fig.add_subplot(gs[1, 3]); a.imshow(z[0]); a.set_title(f"C2 — ô 1 phóng ×2\n({z[0].shape[1]} × {z[0].shape[0]} px)", fontsize=9); a.axis("off")
    a = fig.add_subplot(gs[1, 4]); a.imshow(ims[0]); a.set_title(f"C1 — ô 1 gốc\n({ims[0].shape[1]} × {ims[0].shape[0]} px)", fontsize=9); a.axis("off")
    fig.suptitle(f"Hình 1 — Ảnh đưa vào 'mắt' Qwen ở từng biến thể (một ảnh lỗi, {r['run']})", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(FIGS / "p1_inputs.png", dpi=110); plt.close(fig)


def fig_maps(r, cm):
    src = np.asarray(Image.open(X.ROOT / cm["source_path"]).convert("RGB"))
    mask = X.load_mask(r)
    x1, y1, x2, y2 = json.loads(cm["crop_xyxy"])
    fig, ax = plt.subplots(1, 4, figsize=(13, 4.4))
    for a, k in zip(ax, X.C["variants"]):
        z = np.load(X.RUNS / f"maps_{k}.npz")
        m = dict(zip(list(z["ids"]), z["maps"]))[r["image_id"]]
        up = np.asarray(Image.fromarray(m).resize((src.shape[1], src.shape[0]), Image.NEAREST))
        up = np.where(mask, up, np.nan)
        a.imshow(src[y1:y2, x1:x2])
        im = a.imshow(up[y1:y2, x1:x2], cmap="magma", alpha=0.55)
        a.set_title(NAMES[k], fontsize=9); a.axis("off")
    fig.colorbar(im, ax=ax, fraction=0.02, label="điểm token (1 − cos tới bộ nhớ good)")
    fig.suptitle("Hình 2 — Bản đồ điểm trên lưới 23 × 42 (khung gốc, chỉ trong mask cáp) — cùng ảnh lỗi Hình 1", fontsize=11, color=INK)
    fig.savefig(FIGS / "p1_maps.png", dpi=110, bbox_inches="tight"); plt.close(fig)


def fig_results():
    m = json.loads((X.RES / "metrics.json").read_text(encoding="utf-8"))
    ks = ["A"] + list(X.C["variants"])
    lab = {"A": "A (EXP-030)", **{k: NAMES[k].split(" — ")[0] for k in X.C["variants"]}}
    get = lambda k: m["A"] if k == "A" else m["variants"][k]   # noqa: E731
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(13.5, 4.2))
    y = np.arange(len(ks))
    v = [get(k)["auroc_within"] for k in ks]
    lo = [v[i] - get(k)["ci95"][0] for i, k in enumerate(ks)]
    hi = [get(k)["ci95"][1] - v[i] for i, k in enumerate(ks)]
    a1.barh(y, v, xerr=[lo, hi], color=[MUTED if k == "A" else BLUE for k in ks], height=0.6, error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
    for yi, x in zip(y, v):
        a1.text(0.02, yi, f"{x:.3f}", va="center", color="white", fontsize=9, fontweight="bold")
    a1.axvline(0.5, color=MUTED, ls="--", lw=1)
    a1.set_yticks(y, [lab[k] for k in ks]); a1.invert_yaxis(); a1.set_xlim(0, 1)
    a1.set_xlabel("AUROC trong lượt (KTC 95 %)"); a1.set_title("Chỉ số chính (QĐ 39)", fontsize=10)
    a1.grid(axis="x", color=GRID); a1.set_axisbelow(True)
    ks2 = list(X.C["variants"]); y2 = np.arange(len(ks2))
    d = [m["variants"][k]["delta_vs_A"] for k in ks2]
    dl = [d[i] - m["variants"][k]["delta_ci95"][0] for i, k in enumerate(ks2)]
    dh = [m["variants"][k]["delta_ci95"][1] - d[i] for i, k in enumerate(ks2)]
    a2.errorbar(d, y2, xerr=[dl, dh], fmt="o", color=BLUE, ecolor=INK, capsize=3, markersize=8)
    a2.axvline(0, color=MUTED, lw=1)
    a2.set_yticks(y2, [lab[k] for k in ks2]); a2.invert_yaxis()
    a2.set_xlabel("Δ AUROC trong lượt so A (KTC ghép cặp)"); a2.set_title("KTC đều chứa 0 → chưa khác A rõ", fontsize=10)
    a2.grid(axis="x", color=GRID); a2.set_axisbelow(True)
    f = [get(k)["fp_good"]["fp_rate"] * 100 for k in ks]
    a3.barh(y, f, color=[MUTED if k == "A" else BLUE for k in ks], height=0.6)
    for yi, x in zip(y, f):
        a3.text(x + 0.5, yi, f"{x:.1f} %", va="center", fontsize=9, color=INK)
    a3.axvline(get("A")["fp_good"]["fp_rate"] * 100 + 5, color=ORANGE, ls="--", lw=1)
    a3.text(get("A")["fp_good"]["fp_rate"] * 100 + 5.5, len(ks) - 0.6, "FP(A) + 5 điểm", color=ORANGE, fontsize=8)
    a3.set_yticks(y, [lab[k] for k in ks]); a3.invert_yaxis(); a3.set_xlim(0, 35)
    a3.set_xlabel("% ảnh good có ≥ 1 vùng (FP vị trí)"); a3.set_title("Quy tắc 1: FP ≤ FP(A) + 0,05", fontsize=10)
    a3.grid(axis="x", color=GRID); a3.set_axisbelow(True)
    fig.suptitle("Hình 3 — Kết quả P1 trên train_dev 296 ảnh (5 / 14 lượt có đủ 2 nhãn)", fontsize=11, color=INK)
    fig.tight_layout(); fig.savefig(FIGS / "p1_results.png", dpi=110); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    rows, cmap, *_ = X.load_sets()
    r = pick(rows, cmap)
    fig_inputs(r, cmap[r["image_id"]])
    fig_maps(r, cmap[r["image_id"]])
    fig_results()
    print("xong: figs/p1_inputs.png, p1_maps.png, p1_results.png ·", r["image_id"])
