"""Bang chung cho ket luan EXP-006 (Andy #410): tinh lai IoU THEO TUNG MASK tu nhap SAM 3 da luu + mask chuyen gia TRAIN
(khong GPU, khong gold, khong chay lai SAM 3) -> results/per_mask.json + 4 hinh:
  fig2_paired_diff.png  — hieu ghep cap (SAM 3 − lap day box · 1 diem − box) + KTC 95 % theo loi (so tu tier_a_all.json)
  fig3_distribution.png — phan bo IoU tung mask theo lop (goi y box chuyen gia) + moc lap day box
  fig4_shape.png        — IoU vs do phu mask / box cua mask chuyen gia (manh, cheo, dut doan -> thap); ti le canh OBB bao kem
  fig5_examples.png     — anh: tot nhat / trung vi / te nhat o 2 lop gon + 2 lop dai / manh
Kiem cheo: trung binh IoU tinh lai phai trung tier_a_all.json (lech > 1e-6 -> dung).
Chay tu goc repo: python experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/fig_evidence_exp006.py
Mau: dataviz reference palette slot 1-3 (nhu EXP-003 / 005)."""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402
from lvl import geometry, masks  # noqa: E402
from lvl.score import iou as box_iou  # noqa: E402

RES, FIG = HERE / "results", HERE / "figs"
A = json.loads((RES / "tier_a_all.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
GOLD = "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}
PT = ("box", "tight_box", "point")


def _axes(ax, grid="x"):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def per_mask(ctx):
    """Moi mask chuyen gia: IoU SAM 3 o 3 dieu kien, moc lap day box, hinh dang mask chuyen gia."""
    rows = {}
    for c in A["per_class"]:
        for ptype in PT:
            p = ctx.store.path("preds", f"{c}/sam3_exp006_a_{ptype}.jsonl")
            for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
                f, k = r["source_prediction_id"].split("#")
                key = r["source_prediction_id"]
                a = ctx.ann[f][int(k)]
                if key not in rows:
                    g = masks.decode(a["mask"], *a["mask"]["size"])
                    x, y, w, h = (int(round(v)) for v in a["bbox"])
                    rect = np.zeros_like(g)
                    rect[y:y + h, x:x + w] = 1
                    o = geometry.mask_obb(g)
                    rows[key] = {"class": c, "frame": f, "k": int(k), "unit": a["unit"], "area_px": int(g.sum()),
                                 "obb_aspect": float(o["w"] / max(o["h"], 1.0)), "fill_in_box": float(g.sum() / max(w * h, 1)),
                                 "box_fill_iou": float(masks.mask_iou(rect, g)),
                                 "box_vs_maskbox_iou": float(box_iou(tuple(a["bbox"]), tuple(masks.bbox_from_mask(g))))}
                    g_cache = g
                else:
                    g_cache = masks.decode(a["mask"], *a["mask"]["size"])
                m = geometry.decode_rle(r["mask_rle"]) if r["mask_status"] == "valid" else None
                rows[key][f"iou_{ptype}"] = float(masks.mask_iou(m, g_cache)) if m is not None else 0.0
    return rows


def check(rows):
    """Kiem cheo voi tier_a_all.json: trung binh IoU moi lop x dieu kien phai trung."""
    worst = 0.0
    for c, d in A["per_class"].items():
        for ptype in PT:
            v = [r[f"iou_{ptype}"] for r in rows.values() if r["class"] == c]
            worst = max(worst, abs(np.mean(v) - d[ptype]["mask_iou_mean"]))
    if worst > 1e-6:
        raise SystemExit(f"IoU tinh lai lech tier_a_all.json {worst:.2e} — dung")
    return worst


def order():
    return sorted(A["per_class"], key=lambda c: A["per_class"][c]["box"]["mask_iou_mean"])


def fig2_paired():
    cls = order()
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4), sharey=True)
    for ax, (key, title, col) in zip(axes, (("sam", "SAM 3 (box chuyên gia) − lấp đầy box (không SAM)", C1),
                                            ("pt", "1 điểm (oracle) − box chuyên gia", C2))):
        ax.axvline(0, color=MUTED, linewidth=1)
        for i, c in enumerate(cls):
            d = A["per_class"][c]["box"]["sam_minus_box_fill"] if key == "sam" else A["per_class"][c]["point_minus_box"]
            lo, hi = d["ci95"]
            clear = lo > 0 if key == "sam" else hi < 0
            ax.plot([lo, hi], [i, i], color=col if clear else MUTED, linewidth=2.2, solid_capstyle="round")
            ax.plot(d["mean"], i, "o", color=col if clear else "white", markersize=8, markeredgecolor=col if clear else MUTED,
                    markeredgewidth=2)
            ax.text(0.98, i, f"{d['mean']:+.2f}".replace(".", ","), transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=8.5, color=INK)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_xlim(-0.55, 0.55)
        ax.set_xlabel("hiệu IoU mask (TB theo lỗi), KTC 95 % bootstrap theo lỗi vật lý", color=MUTED, fontsize=9)
        _axes(ax)
    axes[0].set_yticks(range(len(cls)))
    axes[0].set_yticklabels([f"{NAME[c]} ({A['selection'][c]['n_units']} lỗi)" for c in cls], color=INK)
    fig.suptitle("Chấm tròn đặc = KTC không chứa 0 (khác biệt rõ) · chấm rỗng xám = chưa đủ bằng chứng", x=0.01, ha="left",
                 fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "fig2_paired_diff.png", dpi=170)
    plt.close(fig)


def fig3_dist(rows):
    cls = order()
    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    for i, c in enumerate(cls):
        v = np.array([r["iou_box"] for r in rows.values() if r["class"] == c])
        b = np.array([r["box_fill_iou"] for r in rows.values() if r["class"] == c])
        ax.scatter(v, i + rng.uniform(-0.18, 0.18, len(v)), s=12, color=C1, alpha=0.55, linewidths=0,
                   label="1 mask: IoU SAM 3 (gợi ý box chuyên gia)" if i == 0 else None)
        ax.plot(np.median(v), i, "|", color=INK, markersize=22, markeredgewidth=2.5, label="trung vị SAM 3" if i == 0 else None)
        ax.plot(np.median(b), i, "|", color=C2, markersize=22, markeredgewidth=2.5,
                label="trung vị mốc lấp đầy box (không SAM)" if i == 0 else None)
        ax.text(1.01, i, f"≥ 0,5: {np.mean(v >= 0.5) * 100:.0f} %", transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(len(cls)))
    ax.set_yticklabels([f"{NAME[c]} (n={A['selection'][c]['n_masks']})" for c in cls], color=INK)
    ax.set_xlim(0, 1)
    ax.set_xlabel("IoU mask SAM 3 vs mask chuyên gia — từng mask (644 mask TRAIN)", color=MUTED)
    _axes(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=3, frameon=False, fontsize=8.5)
    ax.set_title("Phân bố từng mask: lỗi gọn phần lớn ≥ 0,5; lỗi dài / mảnh dồn về thấp", loc="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_distribution.png", dpi=170)
    plt.close(fig)


def _spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def fig4_shape(rows):
    """Do 'manh' = ti le dien tich mask chuyen gia / dien tich box cua no (vet cheo, dut doan, soi manh -> thap).
    Ti le canh OBB (dai / ngan) cung tinh, de bao that: no KHONG giai thich duoc IoU (broken dai nhung tot)."""
    R = list(rows.values())
    y = np.array([r["iou_box"] for r in R])
    fill = np.array([r["fill_in_box"] for r in R])
    asp = np.array([r["obb_aspect"] for r in R])
    fb = [(0, 0.2, "< 0,2"), (0.2, 0.4, "0,2–0,4"), (0.4, 0.6, "0,4–0,6"), (0.6, 1.0, "0,6–1"), (1.0, 1e9, "> 1 (mask\ntràn box)")]
    stats = []
    for lo, hi, lab in fb:
        sel = (fill >= lo) & (fill < hi)
        stats.append({"bin": lab, "n": int(sel.sum()), "median_iou": float(np.median(y[sel])), "share_ge_0_5": float(np.mean(y[sel] >= 0.5))})
    per_class = {}
    for c in A["per_class"]:
        s = np.array([r["class"] == c for r in R])
        per_class[c] = {"median_fill": float(np.median(fill[s])), "median_aspect": float(np.median(asp[s])),
                        "spearman_fill_iou": _spearman(fill[s], y[s]), "spearman_aspect_iou": _spearman(asp[s], y[s])}
    rho_f, rho_a = _spearman(fill, y), _spearman(asp, y)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1.5, 1]})
    ax.scatter(fill, y, s=11, color=C1, alpha=0.45, linewidths=0)
    for c in A["per_class"]:
        pc = per_class[c]
        ax.annotate(NAME[c], (pc["median_fill"], A["per_class"][c]["box"]["mask_iou_median"]), fontsize=8.5, color=INK,
                    xytext=(4, 4), textcoords="offset points")
        ax.plot(pc["median_fill"], A["per_class"][c]["box"]["mask_iou_median"], "D", color=C2, markersize=7, markeredgecolor="white")
    ax.set_xlim(0, 1.2)
    ax.set_ylim(0, 1)
    ax.set_xlabel("độ phủ của mask chuyên gia trong box của nó (diện tích mask / diện tích box)", color=MUTED, fontsize=9)
    ax.set_ylabel("IoU mask SAM 3 (gợi ý box)", color=MUTED)
    ax.set_title(f"644 mask (chấm) · trung vị lớp (thoi cam) — Spearman ρ = {rho_f:+.2f}".replace(".", ","), loc="left",
                 fontsize=10, color=INK)
    _axes(ax, "both")
    bx.bar(range(len(stats)), [s["median_iou"] for s in stats], color=[C1] * 4 + [MUTED], width=0.6, edgecolor="white", linewidth=2)
    for i, s in enumerate(stats):
        bx.text(i, s["median_iou"] + 0.02, f"{s['median_iou']:.2f}\nn={s['n']}".replace(".", ","), ha="center", fontsize=8.5, color=INK)
    bx.set_xticks(range(len(stats)))
    bx.set_xticklabels([s["bin"] for s in stats], color=INK, fontsize=8.5)
    bx.set_xlabel("nhóm độ phủ mask / box", color=MUTED)
    bx.set_ylim(0, 1)
    bx.set_title("IoU trung vị theo nhóm", loc="left", fontsize=10, color=INK)
    _axes(bx, "y")
    fig.suptitle("Lỗi chiếm ít diện tích trong box (vết chéo, mảnh, đứt đoạn) → SAM 3 kém, kể cả khi box đúng", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig4_shape.png", dpi=170)
    plt.close(fig)
    assert sum(s["n"] for s in stats) == len(R), "nhom do phu khong du mask"
    return {"n_fill_gt_1": int((fill > 1).sum()), "spearman_fill_vs_iou_box": rho_f, "spearman_obb_aspect_vs_iou_box": rho_a, "by_fill_bin": stats, "per_class": per_class}

def fig5_examples(ctx, rows):
    picks = []
    for c in ("welded_strand", "broken_strand", "long_scratch", "spaced_strand"):
        rs = sorted((r for r in rows.values() if r["class"] == c), key=lambda r: r["iou_box"])
        picks.append((c, [("tốt nhất", rs[-1]), ("trung vị", rs[len(rs) // 2]), ("tệ nhất", rs[0])]))
    sam = {}
    for c, _ in picks:
        p = ctx.store.path("preds", f"{c}/sam3_exp006_a_box.jsonl")
        for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
            sam[r["source_prediction_id"]] = r
    fig, axes = plt.subplots(len(picks), 3, figsize=(13, 2.75 * len(picks)))
    for i, (c, items) in enumerate(picks):
        for j, (lab, r) in enumerate(items):
            ax = axes[i][j]
            a = ctx.ann[r["frame"]][r["k"]]
            g = masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)
            s = sam[f"{r['frame']}#{r['k']}"]
            m = geometry.decode_rle(s["mask_rle"]).astype(bool) if s["mask_status"] == "valid" else np.zeros_like(g)
            img = Image.open(ctx.path(r["frame"])).convert("RGB")
            W, H = img.size
            x, y, w, h = a["bbox"]
            ys, xs = np.nonzero(g | m)
            x0, x1 = max(0, min(x, xs.min()) - 60), min(W, max(x + w, xs.max()) + 60)
            y0, y1 = max(0, min(y, ys.min()) - 60), min(H, max(y + h, ys.max()) + 60)
            cw, ch = x1 - x0, y1 - y0
            if cw < 2 * ch:                                       # khung ~2:1 cho deu hang
                d = (2 * ch - cw) / 2
                x0, x1 = max(0, x0 - d), min(W, x1 + d)
            else:
                d = (cw / 2 - ch) / 2
                y0, y1 = max(0, y0 - d), min(H, y1 + d)
            x0, x1, y0, y1 = int(x0), int(x1), int(y0), int(y1)
            ax.imshow(img.crop((x0, y0, x1, y1)))
            ov = np.zeros((y1 - y0, x1 - x0, 4))
            ov[m[y0:y1, x0:x1]] = (*matplotlib.colors.to_rgb(C1), 0.5)
            ax.imshow(ov)
            ax.contour(g[y0:y1, x0:x1], levels=[0.5], colors=[GOLD], linewidths=1.6)
            ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, ec=C2, lw=1.4, ls="--"))
            ax.set_title(f"{NAME[c]} — {lab}: IoU {r['iou_box']:.2f}".replace(".", ","), fontsize=9, loc="left", color=INK)
            ax.axis("off")
    fig.suptitle("Viền xanh lá = mask chuyên gia · tô xanh dương = mask SAM 3 · nét đứt cam = box gợi ý (box chuyên gia)",
                 x=0.01, ha="left", fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(FIG / "fig5_examples.png", dpi=130)
    plt.close(fig)
    return {c: {lab: f"{r['frame']}#{r['k']}" for lab, r in items} for c, items in picks}


def main():
    FIG.mkdir(exist_ok=True)
    ctx = exp003.Ctx(exp003.cfg_load())
    rows = per_mask(ctx)
    worst = check(rows)
    fig2_paired()
    fig3_dist(rows)
    shape = fig4_shape(rows)
    ex = fig5_examples(ctx, rows)
    R = list(rows.values())
    mis = [r for r in R if r["box_vs_maskbox_iou"] < 0.5]
    ok = [r for r in R if r["box_vs_maskbox_iou"] >= 0.5]
    label_mismatch = {"rule": "box chuyen gia vs box bao sat mask chuyen gia IoU < 0,5 (hai nhan cua cung loi lech nhau)",
                      "n": len(mis), "by_class": {c: sum(r["class"] == c for r in mis) for c in A["per_class"]},
                      "median_iou_box_mismatch": float(np.median([r["iou_box"] for r in mis])) if mis else None,
                      "median_iou_tight_mismatch": float(np.median([r["iou_tight_box"] for r in mis])) if mis else None,
                      "median_iou_box_ok": float(np.median([r["iou_box"] for r in ok]))}
    out = {"source": "nhap SAM 3 da luu projects/hydro_sim/preds/<lop>/sam3_exp006_a_*.jsonl + mask chuyen gia TRAIN v3",
           "check_vs_tier_a_all_max_abs_diff": worst, "n_masks": len(rows), "shape": shape, "label_mismatch": label_mismatch, "fig5_examples": ex,
           "per_mask": rows}
    (RES / "per_mask.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / "per_mask.json", "| kiem cheo lech", worst, "| shape", json.dumps(shape, ensure_ascii=False))


if __name__ == "__main__":
    main()
