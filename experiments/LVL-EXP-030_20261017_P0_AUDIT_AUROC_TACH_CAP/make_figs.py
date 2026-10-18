"""EXP-030 v1.2 — hinh minh hoa P0a cho README / Word (Andy #771 "khg co hinh anh minh hoa kho hieu"). CPU, chi doc results/ + anh.
  python experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/make_figs.py"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import stage0 as s0  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
CABLE = ROOT / C["data"]["cable_root"]
FIGS = HERE / "figs"
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white"})


def fig_inputs(rows, cmap):
    """Hinh 1: anh dua vao 'mat' Qwen cua tung bien the — 1 anh loi + 1 anh good cung luot inspection_19."""
    pick = []
    for lab in ("anomaly", "good"):
        r = next(r for r in rows if r["role"] == "train_dev" and r["run"] == "inspection_19" and r["label"] == lab and r["image_id"] in cmap)
        pick.append(r)
    fig, ax = plt.subplots(2, 4, figsize=(13, 4.6))
    titles = ["Ảnh gốc", "A: cáp giữ, ngoài mask nới\ntô xám (bgfill)", "bg_only: cáp tô xám,\ngiữ nền", "mask_only: chỉ hình mask\n(xám trên xám)"]
    for i, r in enumerate(pick):
        cm = cmap[r["image_id"]]
        png = str(Path(r["path"]).with_suffix(".png"))
        src = np.asarray(Image.open(ROOT / cm["source_path"]).convert("RGB"))
        mask = np.asarray(Image.open(CABLE / "mask" / png)) > 0
        ims = [src, np.asarray(Image.open(CABLE / "bgfill" / png).convert("RGB")), s0.background_only(src, mask), s0.mask_only(mask)]
        for j, im in enumerate(ims):
            ax[i, j].imshow(im)
            ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
            if i == 0:
                ax[i, j].set_title(titles[j], fontsize=10, color=INK)
        ax[i, 0].set_ylabel("ảnh LỖI" if r["label"] == "anomaly" else "ảnh GOOD", color=INK)
    fig.suptitle("Hình 1 — Ảnh đưa vào Qwen của từng biến thể (lượt inspection_19, train_dev). run_rate KHÔNG dùng ảnh.", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIGS / "p0a_inputs.png", dpi=110)
    plt.close(fig)


def fig_run_rate(rows):
    """Hinh 2: moi luot dev — so anh loi / good (dev) + diem run_rate = ti le loi cua luot trong train_fit."""
    fit = [r for r in rows if r["role"] == "train_fit"]
    dev = [r for r in rows if r["role"] == "train_dev"]
    rate = {k: v for k, v in zip([r["run"] for r in dev], s0.run_rate_scores(fit, dev))}
    ca, cg = Counter(r["run"] for r in dev if r["label"] == "anomaly"), Counter(r["run"] for r in dev if r["label"] == "good")
    runs = sorted(rate, key=lambda k: (-rate[k], k))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [1.6, 1]}, sharey=True)
    y = np.arange(len(runs))
    a1.barh(y, [ca[k] for k in runs], color=ORANGE, height=0.7, label="ảnh lỗi (dev)", edgecolor="white", linewidth=1)
    a1.barh(y, [cg[k] for k in runs], left=[ca[k] for k in runs], color=BLUE, height=0.7, label="ảnh good (dev)", edgecolor="white", linewidth=1)
    a1.set_yticks(y, runs); a1.invert_yaxis()
    a1.set_xlabel("số ảnh train_dev"); a1.legend(loc="lower right", frameon=False)
    a1.set_title("Thành phần nhãn của từng lượt (dev)", color=INK, fontsize=10)
    a1.grid(axis="x", color=GRID); a1.set_axisbelow(True)
    a2.barh(y, [rate[k] for k in runs], color=MUTED, height=0.7)
    for yi, k in zip(y, runs):
        a2.text(rate[k] + 0.02, yi, f"{rate[k]:.2f}", va="center", fontsize=8, color=INK)
    a2.set_xlim(0, 1.15); a2.set_xlabel("điểm run_rate = tỉ lệ ảnh lỗi của lượt trong train_fit")
    a2.set_title("Điểm 'chỉ biết lượt' (không nhìn ảnh)", color=INK, fontsize=10)
    a2.grid(axis="x", color=GRID); a2.set_axisbelow(True)
    fig.suptitle("Hình 2 — Nhãn gắn với lượt: lượt nhiều lỗi ở train_fit cũng nhiều lỗi ở dev → chấm điểm theo lượt đã cho AUROC gộp 0,843",
                 fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIGS / "p0a_run_rate.png", dpi=110)
    plt.close(fig)


def fig_auroc():
    """Hinh 3: trai — AUROC gop 5 bien the + KTC; phai — AUROC trong tung luot (A), co n."""
    m = json.loads((HERE / "results" / "metrics.json").read_text(encoding="utf-8"))
    w = json.loads((HERE / "results" / "auroc_within.json").read_text(encoding="utf-8"))
    names = {"A": "A (cáp, top 1 % trong mask)", "A_legacy": "A_legacy (mọi token, cách cũ)", "bg_only": "bg_only (chỉ nền)",
             "mask_only": "mask_only (chỉ hình mask)", "run_rate": "run_rate (chỉ biết lượt)"}
    ks = list(names)
    v = [m["variants"][k]["auroc"] for k in ks]
    lo = [v[i] - m["variants"][k]["ci95_group"][0] for i, k in enumerate(ks)]
    hi = [m["variants"][k]["ci95_group"][1] - v[i] for i, k in enumerate(ks)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1.3, 1]})
    y = np.arange(len(ks))
    cols = [ORANGE if k == "run_rate" else BLUE for k in ks]
    a1.barh(y, v, xerr=[lo, hi], color=cols, height=0.6, error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
    for yi, x in zip(y, v):
        a1.text(0.02, yi, f"{x:.3f}", va="center", fontsize=9, color="white", fontweight="bold")
    a1.axvline(0.5, color=MUTED, ls="--", lw=1); a1.text(0.51, 4.45, "0,5 = đoán ngẫu nhiên", fontsize=8, color=MUTED, va="center")
    a1.set_yticks(y, [names[k] for k in ks]); a1.invert_yaxis(); a1.set_xlim(0, 1)
    a1.set_xlabel("AUROC gộp 296 ảnh (KTC 95 % bootstrap theo nhóm)")
    a1.set_title("AUROC gộp — 'chỉ biết lượt' cao nhất", color=INK, fontsize=10)
    a1.grid(axis="x", color=GRID); a1.set_axisbelow(True)
    pr = {k: x for k, x in w["per_run"].items() if x != "undefined"}
    n = {k: sum(1 for d in map(json.loads, (HERE / "results" / "drafts_A_train_dev.jsonl").read_text(encoding="utf-8").splitlines())
                if d["run"] == k) for k in pr}
    rk = sorted(pr, key=lambda k: -n[k])
    yy = np.arange(len(rk))
    a2.barh(yy, [pr[k] for k in rk], color=BLUE, height=0.6)
    for yi, k in zip(yy, rk):
        a2.text(pr[k] + 0.01, yi, f"{pr[k]:.2f} (n {n[k]})", va="center", fontsize=8, color=INK)
    a2.axvline(0.5, color=MUTED, ls="--", lw=1)
    a2.axvline(w["auroc_within"], color=INK, lw=1.5)
    a2.set_yticks(yy, rk); a2.invert_yaxis(); a2.set_xlim(0, 1.25)
    a2.set_xlabel(f"AUROC của A trong từng lượt có đủ 2 nhãn\n(vạch đen = AUROC trong lượt, trọng số nhóm = {w['auroc_within']:.3f})")
    a2.set_title("Trong từng lượt: tín hiệu A có nhưng yếu (QĐ 39)", color=INK, fontsize=10)
    a2.grid(axis="x", color=GRID); a2.set_axisbelow(True)
    fig.suptitle("Hình 3 — AUROC gộp bị lượt chi phối → chỉ số chính đổi sang AUROC trong lượt (A = 0,612)", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIGS / "p0a_auroc.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    rows = json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
    cmap = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}
    fig_inputs(rows, cmap)
    fig_run_rate(rows)
    fig_auroc()
    print("xong: figs/p0a_inputs.png, p0a_run_rate.png, p0a_auroc.png")
