"""LVL-EXP-046 hinh (CPU) tu results/f3.json + ban do EXP-031. python experiments/LVL-EXP-046_.../fig046.py
  figs/tradeoff.png  FP / anh Good (114 anh) vs R@3 — gold v1 va vet khong do ban do de xuat; cu vs hai tang
  figs/examples.png  S4: de xuat cach cu (cam) vs hai tang (xanh) + vien gold (luc) tren dai cap — 2 anh Good + 3 anh loi"""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO")]
F = json.loads((HERE / "results" / "f3.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
COL = {"S3": "#2a78d6", "S4": "#eb6834", "S3+S4": "#1baf7a"}
GOLD, OLD, NEW = "#1baf7a", "#eb6834", "#2a78d6"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def tradeoff():
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), dpi=150)
    for ax, key, ttl in ((axes[0], "r_at3", "R@3 trên gold v1 (188 vết — nghiêng về cách cũ, CA-044)"),
                         (axes[1], "recall_at3_nonmap_gold", "R@3 trên 58 vết không do bản đồ đề xuất")):
        for src in ("S3", "S4", "S3+S4"):
            pts = []
            for mode in ("old", "two_tier"):
                r = F["configs"][f"{src}|{mode}|nolf"]
                pts.append((r["test_good_114"]["fp_per_good_image"], r["dev_gold_v1"][key], mode))
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=COL[src], lw=1.5, alpha=0.6)
            for x, y, mode in pts:
                ax.plot(x, y, "o" if mode == "two_tier" else "s", ms=8, color=COL[src], mec="white", mew=1.5)
            ax.annotate(src, (pts[1][0], pts[1][1]), xytext=(6, 4), textcoords="offset points", fontsize=7, color=INK2)
        ax.set_xlabel("FP / ảnh Good (114 ảnh good, nhãn khách)", color=INK2, fontsize=8)
        ax.set_title(ttl, fontsize=8, color=INK, loc="left")
        _style(ax)
    axes[0].set_ylabel("recall @ 3", color=INK2, fontsize=8)
    axes[1].plot([], [], "s", color=INK2, label="cách cũ (phân vị / ảnh)")
    axes[1].plot([], [], "o", color=INK2, label="hai tầng (F3)")
    axes[1].legend(frameon=False, fontsize=7, loc="upper right")
    fig.suptitle("F3 kho B0: hai tầng cắt FP trên ảnh lành ~85–94 %; recall gold v1 giảm, recall vết độc lập không giảm",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "tradeoff.png")


def examples():
    from PIL import Image

    import exp041 as e41
    from lvl import anomaly_region as ar
    ims, images, _, gold = e41._ladder_ctx()
    mf = e41.manifest()
    z = np.load(ROOT / "runs/LVL-EXP-031/maps_patchcore.npz", allow_pickle=True)
    mp = dict(zip(list(z["ids"]), z["maps"]))
    crop = {r["image_id"]: json.loads(r["crop_xyxy"]) for r in csv.DictReader(
        (ROOT / "data/clean/LineVue_v1_cable/cable_map_full.csv").open(encoding="utf-8")) if r["crop_xyxy"]}
    cal = F["calibration"]["per_source"]["S4"]
    good = [i for i in ims if str(images[i]).lower() == "good"][:2]
    bad = sorted([i for i in ims if gold.get(i)], key=lambda i: -len(gold[i]))[:3]
    pick = good + bad
    fig, axes = plt.subplots(1, len(pick), figsize=(2.2 * len(pick), 5.2), dpi=130)
    for ax, i in zip(axes, pick):
        W, H = mf[i]["width"], mf[i]["height"]
        cab = e41._cable_mask(i)
        old = ar.legacy_boxes(mp[i], cab, W, H)
        new = ar.propose(mp[i], cab, W, H, cal)["boxes"]
        x0, y0, x1, y1 = crop.get(i, [0, 0, W, H])
        im = np.asarray(Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB"))[y0:y1, x0:x1]
        ax.imshow(im)
        for g in gold.get(i, []):
            b = g["bbox"]
            ax.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=GOLD, lw=1.6))
        for L, c, ls in ((old, OLD, "--"), (new, NEW, "-")):
            for p in L:
                b = p["box"]
                ax.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=c, lw=1.4, ls=ls))
        ax.set_title(f"{'Good' if i in good else 'Lỗi'} · gold {len(gold.get(i, []))}\ncũ {len(old)} · hai tầng {len(new)}",
                     fontsize=7, color=INK)
        ax.axis("off")
    fig.suptitle("S4 PatchCore — lục = gold v1 · cam đứt = cách cũ · xanh = hai tầng (F3)", fontsize=8, color=INK2)
    fig.tight_layout()
    fig.savefig(FIGS / "examples.png")


def sweep():
    """figs/sweep.png — C2: R@3 · FP / anh Good · F1 S2 + ban do (K_add 1) theo q o, moi muc tieu FPR anh (S4, K = 3)."""
    S = json.loads((HERE / "results" / "f3_sweep.json").read_text(encoding="utf-8"))
    rows = [r for r in S["rows"] if r["K"] == 3]
    qs = sorted({r["q_cell"] for r in rows})
    cols = {0.2: "#2a78d6", 0.3: "#eb6834", 0.4: "#1baf7a"}
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), dpi=150)
    for fpr, c in cols.items():
        R = {r["q_cell"]: r for r in rows if r["target_fpr"] == fpr}
        for ax, f in zip(axes, (lambda r: r["r"], lambda r: r["fp_per_good_114"], lambda r: r["s2_plus_k1"]["f1"])):
            ax.plot(qs, [f(R[q]) for q in qs], "o-", color=c, ms=5, lw=1.5, label=f"mục tiêu FPR ảnh {fpr}")
    axes[2].axhline(0.4411, color=INK2, lw=0.8, ls=":")
    axes[2].text(qs[0], 0.4415, "GPT S2 đơn lẻ 0,441", fontsize=6.5, color=INK2, va="bottom")
    for ax, ttl in zip(axes, ("R@3 bản đồ (gold v1)", "FP / ảnh Good (114 ảnh)", "F1 của S2 + bản đồ (K_add = 1)")):
        ax.set_title(ttl, fontsize=8, color=INK, loc="left")
        ax.set_xlabel("ngưỡng ô q (phân vị ô ảnh lành)", color=INK2, fontsize=8)
        _style(ax)
    axes[0].legend(frameon=False, fontsize=6.5)
    fig.suptitle("C2 quét ngưỡng (S4, K = 3): hạ ngưỡng không tăng recall, chỉ tăng FP — giới hạn là độ thô của lưới bản đồ",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "sweep.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    tradeoff()
    examples()
    if (HERE / "results" / "f3_sweep.json").exists():
        sweep()
    print("figs ->", FIGS)
