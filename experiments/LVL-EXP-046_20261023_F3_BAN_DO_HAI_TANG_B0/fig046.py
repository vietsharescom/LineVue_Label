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


def c5():
    """figs/c5_fine.png — C5 (Andy #1527): F1 GT2 top 3, ban do min S3f 54 x 96 vs luoi 23 x 42 (S3 / S4), cu / hai tang."""
    d = json.loads((HERE / "results" / "fine_score.json").read_text(encoding="utf-8"))["configs"]
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=150)
    labs = [("S3|old", "S3 DINOv2 23×42\ncũ"), ("S3f|old", "S3f DINOv2 54×96\ncũ"), ("S3|two_tier", "S3 23×42\nhai tầng"),
            ("S3f|two_tier", "S3f 54×96\nhai tầng"), ("S4|old", "S4 PatchCore\ncũ"), ("S4|two_tier", "S4\nhai tầng")]
    for k, (key, lab) in enumerate(labs):
        v = d[key]["A"]["f1"]
        c = "#eb6834" if "S3f" in key else ("#6250d6" if key.startswith("S4") else "#c3c2b7")
        ax.bar(k, v, 0.6, color=c)
        ax.text(k, v + 0.006, f"{v:.3f}\n({d[key]['images_with_props']} ảnh)", ha="center", fontsize=7, color="#52514e")
    ax.set_xticks(range(len(labs)), [x[1] for x in labs], fontsize=7.5)
    ax.set_ylabel("F1 @ 0,3 trên GT2 (top 3)", fontsize=8, color="#52514e")
    ax.set_ylim(0, 0.36)
    ax.set_title("C5: lưới DINOv2 mịn 54×96 (cam) KÉM hơn lưới 23×42 — vết bị tách mảnh, box lệch IoU", fontsize=8.5, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "c5_fine.png")


def t10():
    """figs/t10.png — T10 (Andy #1529): F1 GT2 + recall spaced strand (GT1) theo bien the ban do, S3 / S4, che do cu / hai tang."""
    d = json.loads((HERE / "results" / "t10.json").read_text(encoding="utf-8"))["configs"]
    vs = [("base", "lưới gốc 23×42"), ("half", "bước ½ ô"), ("ms_mean", "đa tỉ lệ mean"), ("ms_max", "đa tỉ lệ max")]
    cols = ["#c3c2b7", "#eb6834", "#2a78d6", "#6250d6"]
    groups = [("S3", "old"), ("S3", "two_tier"), ("S4", "old"), ("S4", "two_tier")]
    gl = {"old": "cũ", "two_tier": "hai tầng"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), dpi=150)
    for ax, key, ttl in ((axes[0], "f1", "F1 GT2 (top 3)"), (axes[1], "spaced", "Recall spaced strand (GT1, 36 vết)")):
        w = 0.2
        for j, ((v, lab), c) in enumerate(zip(vs, cols)):
            for k, (s, m) in enumerate(groups):
                r = d[f"{s}|{v}|{m}"]
                val = r["A"]["f1"] if key == "f1" else next(x for n, x in r["recall_by_class_GT1"].items() if "spaced" in n)[0]
                ax.bar(k + (j - 1.5) * w, val, w - 0.02, color=c, label=lab if k == 0 else None)
                ax.text(k + (j - 1.5) * w, val + 0.005, f"{val:.2f}", ha="center", fontsize=6, color=INK2)
        ax.set_xticks(range(len(groups)), [f"{s} {'DINOv2' if s == 'S3' else 'PatchCore'}\n{gl[m]}" for s, m in groups], fontsize=7.5)
        ax.set_title(ttl, fontsize=8.5, color=INK, loc="left")
        _style(ax)
        ax.grid(axis="x", visible=False)
    axes[0].legend(frameon=False, fontsize=7)
    fig.suptitle("T10 (FID §3.3): bước ½ ô / đa tỉ lệ KHÔNG hơn lưới gốc ở cả DINOv2 và PatchCore; hai tầng cắt mất spaced strand",
                 fontsize=8.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "t10.png")


def s5():
    """figs/s5.png — Andy #1534: S5 AnomalyCLIP + hop nguon: F1 GT2 va recall spaced strand (GT1), che do cu."""
    d = json.loads((HERE / "results" / "s5.json").read_text(encoding="utf-8"))["configs"]
    rows = [("S5|old|top3", "S5 AnomalyCLIP\ntop 3"), ("S5|two_tier|top3", "S5\nhai tầng"), ("S3+S4|old|top3", "S3 + S4\ntop 3"),
            ("S3+S4+S5|old|top3", "S3 + S4 + S5\ntop 3"), ("S3+S4|old|top5", "S3 + S4\ntop 5"), ("S3+S4+S5|old|top5", "S3 + S4 + S5\ntop 5")]
    fig, ax = plt.subplots(figsize=(9, 3.5), dpi=150)
    w = 0.38
    for k, (key, lab) in enumerate(rows):
        f1 = d[key]["A"]["f1"]
        sp = next(v for c, v in d[key]["recall_by_class_GT1"].items() if "spaced" in c)[0]
        ax.bar(k - w / 2, f1, w - 0.03, color="#2a78d6", label="F1 GT2" if k == 0 else None)
        ax.bar(k + w / 2, sp, w - 0.03, color="#eb6834", label="recall spaced strand (GT1)" if k == 0 else None)
        ax.text(k - w / 2, f1 + 0.008, f"{f1:.3f}", ha="center", fontsize=6.5, color=INK2)
        ax.text(k + w / 2, sp + 0.008, f"{sp:.3f}", ha="center", fontsize=6.5, color=INK2)
    ax.set_xticks(range(len(rows)), [r[1] for r in rows], fontsize=7.5)
    ax.set_ylim(0, 0.62)
    ax.legend(frameon=False, fontsize=7, loc="upper left")
    ax.set_title("S5 AnomalyCLIP (đối chứng FID): nguồn đơn tốt nhất F1 GT2 0,305; thêm S5 vào S3 + S4 → 0,358", fontsize=8.5,
                 color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "s5.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] in ("c5", "t10", "s5"):
        {"c5": c5, "t10": t10, "s5": s5}[sys.argv[1]]()
        raise SystemExit
    tradeoff()
    examples()
    if (HERE / "results" / "f3_sweep.json").exists():
        sweep()
    if (HERE / "results" / "fine_score.json").exists():
        c5()
    print("figs ->", FIGS)
