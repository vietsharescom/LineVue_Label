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


SRC_COL = {"S3": "#2a78d6", "S4": "#eb6834", "S5": "#1baf7a"}          # validate_palette.js: PASS (light); so ghi truc tiep
SRC_LAB = {"S3": "S3 DINOv2", "S4": "S4 PatchCore", "S5": "S5 AnomalyCLIP"}


def t39_auroc():
    """figs/t39_auroc.png — §4j / §4j-b: AUROC o trong / ngoai box Andy ve (task 39) theo nguon; 21 anh / 70 box vs 36 / 151."""
    a = json.loads((HERE / "results" / "t39_score.json").read_text(encoding="utf-8"))["sources"]
    b = json.loads((HERE / "results" / "t39b_score.json").read_text(encoding="utf-8"))["sources"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), dpi=150, gridspec_kw={"width_ratios": [1, 1.6]})
    ax = axes[0]
    w = 0.36
    for k, s in enumerate(("S3", "S4", "S5")):
        for j, (d, lab, alpha) in enumerate(((a, "21 ảnh / 70 box", 0.45), (b, "36 ảnh / 151 box", 1.0))):
            v = d[s]["auroc_pooled"]
            ax.bar(k + (j - 0.5) * w, v, w - 0.04, color=SRC_COL[s], alpha=alpha)
            ax.text(k + (j - 0.5) * w, v + 0.006, f"{v:.3f}", ha="center", fontsize=7, color=INK2)
    ax.axhline(0.65, color=INK2, lw=0.9, ls=":")
    ax.text(-0.45, 0.652, "ngưỡng 0,65", fontsize=6.5, color=INK2, ha="left", va="bottom")
    ax.set_xticks(range(3), [SRC_LAB[s] for s in ("S3", "S4", "S5")], fontsize=7.5)
    ax.set_ylim(0.45, 0.8)
    ax.set_title("AUROC gộp — nhạt: 21 ảnh / 70 box · đậm: 36 ảnh / 151 box", fontsize=8, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    cls = ["crushed", "long scratch", "spaced strand", "deposit", "other"]
    w = 0.26
    for j, s in enumerate(("S3", "S4", "S5")):
        for k, c in enumerate(cls):
            v = b[s]["by_class"][c]["auroc"]
            ax.bar(k + (j - 1) * w, v, w - 0.03, color=SRC_COL[s], label=SRC_LAB[s] if k == 0 else None)
            ax.text(k + (j - 1) * w, v + 0.006, f"{v:.2f}", ha="center", fontsize=6, color=INK2)
    ax.axhline(0.65, color=INK2, lw=0.9, ls=":")
    ax.set_xticks(range(len(cls)), [f"{c}\n({b['S5']['by_class'][c]['n_box']} box)" for c in cls], fontsize=7)
    ax.set_ylim(0.4, 0.85)
    ax.legend(frameon=False, fontsize=7, loc="upper right", ncol=3)
    ax.set_title("Theo lớp (36 ảnh / 151 box) — spaced / deposit ít box: chỉ định hướng", fontsize=8, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.suptitle("Thước 70 → 151 box (Andy vẽ mù, task 39): S5 ≈ S4 thấy vết (≥ 0,65), S3 không — căn cứ QĐ 112",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "t39_auroc.png")


def t39_maps():
    """figs/t39_maps.png — ban do hinh anh: 3 anh task 39 (nhieu box nhat theo lop khac nhau) — anh + box Andy (luc) | S3 | S4 | S5
    (luoi 23 x 42 phong len anh, mot sac do, dai cap cat theo crop S0, xoay ngang neu cap doc)."""
    import cv2
    from PIL import Image

    import exp041 as e41
    from lvl import anomaly_region as ar
    mf = e41.manifest()
    r = json.loads((ROOT / "runs/LVL-EXP-046/b1_result.json").read_text(encoding="utf-8"))
    boxes = {i: v for i, v in r["boxes"].items() if v}
    maps = {}
    for s in ("S3", "S4", "S5"):
        z = np.load(ROOT / f"runs/LVL-EXP-046/maps_{s}_t39b.npz", allow_pickle=True)
        maps[s] = dict(zip(list(z["ids"]), z["maps"]))
    crop = {x["image_id"]: json.loads(x["crop_xyxy"]) for x in csv.DictReader(
        (ROOT / "data/clean/LineVue_v1_cable/cable_map_full.csv").open(encoding="utf-8")) if x["crop_xyxy"]}
    pick = []
    for c in ("crushed", "long scratch", "spaced strand"):
        cand = sorted([i for i in boxes if i in maps["S5"] and i not in pick and any(b.get("lop") == c for b in boxes[i])],
                      key=lambda i: -sum(b.get("lop") == c for b in boxes[i]))
        if cand:
            pick.append(cand[0])
    cmap = plt.get_cmap("Reds")
    rows = []
    for i in pick:
        W, H = mf[i]["width"], mf[i]["height"]
        im = np.asarray(Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB")).astype(np.float32) / 255
        x0, y0, x1, y1 = crop.get(i, [0, 0, W, H])
        panels = []
        for s in (None, "S3", "S4", "S5"):
            p = im.copy()
            if s:
                m = maps[s][i]
                cg = ar.cable_grid(e41._cable_mask(i), m.shape)
                lo, hi = np.percentile(m[cg], 80), np.percentile(m[cg], 99.5)   # 20 % o CAP cao nhat trong anh (so hinh dang)
                g = np.where(cg, np.clip((m - lo) / max(hi - lo, 1e-9), 0, 1), 0)
                mm = cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)
                a = (0.75 * mm)[..., None]                                 # diem thap -> trong suot
                p = (1 - a) * p + a * cmap(0.35 + 0.65 * mm)[..., :3]
            p = (p * 255).astype(np.uint8).copy()
            for b in boxes[i]:
                bx1, by1, bx2, by2 = [int(v) for v in b["xyxy"]]
                cv2.rectangle(p, (min(bx1, bx2), min(by1, by2)), (max(bx1, bx2), max(by1, by2)), (27, 175, 122), 5)
            p = p[y0:y1, x0:x1]
            if p.shape[0] > p.shape[1]:
                p = np.rot90(p)
            panels.append(p)
        rows.append((i, panels))
    fig, axes = plt.subplots(4, len(rows), figsize=(5.2 * len(rows), 7.2), dpi=140, squeeze=False)
    for r_, (i, panels) in enumerate(rows):
        lops = ", ".join(sorted({b.get("lop", "?") for b in boxes[i]}))
        for k, (p, s) in enumerate(zip(panels, (None, "S3", "S4", "S5"))):
            ax = axes[k][r_]
            ax.imshow(p)
            ax.axis("off")
            ttl = f"Ảnh {r_ + 1} · {len(boxes[i])} box Andy ({lops})" if s is None else SRC_LAB[s]
            ax.set_title(ttl, fontsize=7.5, color=INK if s is None else INK2, loc="left", pad=2)
    fig.suptitle("Bản đồ trên ảnh task 39 — lục = box Andy vẽ mù · đỏ = 20 % ô CÁP điểm bất thường cao nhất trong ảnh (đậm hơn = cao hơn)",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "t39_maps.png")


def bank_clean():
    """figs/bank_clean.png — §4h / §4i: lam sach kho B0 — B2 ti le bo patch trong / ngoai box + AUROC B2 / B3 vs nguong 0,65."""
    b2 = json.loads((HERE / "results" / "b2_audit.json").read_text(encoding="utf-8"))
    b3 = json.loads((HERE / "results" / "b3_gpu.json").read_text(encoding="utf-8"))
    bp = b2["bank_patches_of_defect_images"]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), dpi=150)
    ax = axes[0]
    vals = [("trong box `vet`", bp["rate_in"], bp["drop_in"], bp["n_in"]), ("ngoài box", bp["rate_out"], bp["drop_out"], bp["n_out"])]
    for k, (lab, v, d, n) in enumerate(vals):
        ax.bar(k, v * 100, 0.55, color="#6250d6" if k == 0 else "#c3c2b7")
        ax.text(k, v * 100 + 0.05, f"{v * 100:.1f} %\n({d} / {n})", ha="center", fontsize=7, color=INK2)
    ax.set_xticks(range(2), [v[0] for v in vals], fontsize=7.5)
    ax.set_ylabel("% patch kho bị B2 bỏ", fontsize=8, color=INK2)
    ax.set_ylim(0, 2.6)
    ax.set_title("B2 (phân vị 99,5) bỏ patch vết ÍT hơn patch lành", fontsize=8, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    av = [("B2 khoảng cách\ntới kho", b2["all_cable_patches"]["auroc_in_vs_out"]), ("B3 giống mẫu vết\n(LOO)", b3["gate_auroc_loo"])]
    for k, (lab, v) in enumerate(av):
        ax.bar(k, v, 0.55, color="#6250d6")
        ax.text(k, v + 0.005, f"{v:.3f}", ha="center", fontsize=7, color=INK2)
    ax.axhline(0.65, color=INK2, lw=0.9, ls=":")
    ax.axhline(0.5, color=GRID, lw=0.9)
    ax.text(-0.45, 0.652, "cổng 0,65", fontsize=6.5, color=INK2, ha="left", va="bottom")
    ax.text(0.5, 0.502, "ngẫu nhiên 0,5", fontsize=6.5, color=INK2, ha="center", va="bottom")
    ax.set_xticks(range(2), [v[0] for v in av], fontsize=7.5)
    ax.set_ylim(0.45, 0.7)
    ax.set_title("AUROC patch trong vs ngoài box — cả hai ≈ ngẫu nhiên", fontsize=8, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.suptitle("Làm sạch kho B0 bằng đặc trưng S3 KHÔNG ĐẠT (kho nhiễm vết ~82–88 %: vết không phải ngoại lai)",
                 fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "bank_clean.png")


def proposals():
    """figs/proposals.png — §4k / §4l + EXP-048 §4e: F1 GT2 top 5 + recall spaced theo cach dung de xuat; + Qwen V1-rank."""
    q = json.loads((HERE / "results" / "q3style.json").read_text(encoding="utf-8"))["configs"]
    g = json.loads((ROOT / "experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/results/qwen_gt2.json")
                   .read_text(encoding="utf-8"))["table"]
    rows = [("S3+S4+S5\n10 vùng", q["E legacy S3+S4+S5 khong loc (= b1_score)|top5"], None),
            ("S4+S5\n10 vùng", q["E' legacy S4+S5 khong loc (= b1_score)|top5"], g["S4+S5 V1-rank top5"]),
            ("S3+S4+S5\n3 vùng (= Q3)", q["F legacy S3+S4+S5 giu 3 vung / nguon (= EXP-038)|top5"], g["Q3 V1-rank top5"]),
            ("S4+S5\n3 vùng (QĐ 112)", q["F' legacy S4+S5 giu 3 vung / nguon|top5"], g["S4+S5 3vung V1-rank top5"])]
    fig, ax = plt.subplots(figsize=(9, 3.5), dpi=150)
    w = 0.26
    for k, (lab, m, v1) in enumerate(rows):
        bars = [(m["f1_GT2"], "#2a78d6", "F1 GT2 bản đồ"), (v1["A"]["f1"] if v1 else None, "#6250d6", "F1 GT2 + Qwen V1-rank"),
                (m["spaced_recall_GT1"], "#eb6834", "recall spaced (GT1)")]
        for j, (v, c, lb) in enumerate(bars):
            if v is None:
                continue
            ax.bar(k + (j - 1) * w, v, w - 0.03, color=c, label=lb if k == 1 else None)
            ax.text(k + (j - 1) * w, v + 0.008, f"{v:.3f}", ha="center", fontsize=6.5, color=INK2)
    ax.set_xticks(range(len(rows)), [r[0] for r in rows], fontsize=7.5)
    ax.set_ylim(0, 0.75)
    ax.legend(frameon=False, fontsize=7, loc="upper left", ncol=3)
    ax.set_title("Top 5, dev GT2: giữ 3 vùng / nguồn (không phải 10) là đòn bẩy; S4 + S5 3 vùng tốt nhất khi chỉ dùng bản đồ (0,402)",
                 fontsize=8, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "proposals.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    one = {"c5": c5, "t10": t10, "s5": s5, "t39_auroc": t39_auroc, "t39_maps": t39_maps, "bank_clean": bank_clean,
           "proposals": proposals}
    if len(sys.argv) > 1 and sys.argv[1] in one:
        for k in sys.argv[1:]:
            one[k]()
        raise SystemExit
    tradeoff()
    examples()
    if (HERE / "results" / "f3_sweep.json").exists():
        sweep()
    if (HERE / "results" / "fine_score.json").exists():
        c5()
    print("figs ->", FIGS)
