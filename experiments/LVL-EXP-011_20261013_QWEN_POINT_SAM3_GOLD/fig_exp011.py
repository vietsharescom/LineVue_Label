"""Hinh cho bao cao Word EXP-011 — so doc tu results/exp011.json + nhap SAM 3 da luu (khong GPU, khong chay lai model).
Hinh vi du can nhan gold -> doc qua score_mask.load_gold (duong FID-005, ghi so usage.jsonl), CHI minh hoa: khong chon nguong,
khong doi ket qua. Chay tu goc repo: python experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/fig_exp011.py
Mau: dataviz reference palette slot 1-3 (nhu EXP-003 / 005, validate_palette.js light PASS)."""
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
from lvl import geometry, score_mask  # noqa: E402

RES, FIG = HERE / "results", HERE / "figs"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C_PT, C_BOX = "#2a78d6", "#eb6834"
GOLD = "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
R = json.loads((RES / "exp011.json").read_text(encoding="utf-8"))
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}
PURPOSE = "LVL-EXP-011 hinh bao cao Word (chi minh hoa; khong chon nguong, khong doi ket qua)"


def _axes(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig1_f1(model="qwen3vl_4b"):
    """3 o nho (box / point / mask): moi lop mot hang, goi y DIEM (tron) vs goi y BOX (vuong), noi bang doan xam."""
    pc = R["models"][model]["per_class"]
    cls = sorted(pc, key=lambda c: pc[c]["point_prompt"]["point_from_mask_in_box"]["f1"])
    outs = [("box_from_mask", "Box (suy từ mask)"), ("point_from_mask_in_box", "Point (suy từ mask, trong box gold)"),
            ("mask", "Mask (FID-005, IoU ≥ 0,3)")]

    def val(d, k):
        if k == "mask":
            m = d.get("mask_obb_fid005", {}).get("mask")
            return m["f1"] if m else 0.0
        return d[k]["f1"]

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.4), sharey=True)
    for ax, (k, lab) in zip(axes, outs):
        for i, c in enumerate(cls):
            p, b = val(pc[c]["point_prompt"], k), val(pc[c]["box_prompt_exp003b"], k)
            ax.plot([b, p], [i, i], color=GRID, linewidth=3, solid_capstyle="round", zorder=1)
            ax.plot(b, i, "s", color=C_BOX, markersize=8, markeredgecolor="white", markeredgewidth=1.5, zorder=2,
                    label="gợi ý BOX (EXP-003 tầng b)" if i == 0 else None)
            ax.plot(p, i, "o", color=C_PT, markersize=9, markeredgecolor="white", markeredgewidth=1.5, zorder=3,
                    label="gợi ý ĐIỂM (EXP-011)" if i == 0 else None)
            if c == "welded_strand":
                ax.text(max(p, b) + 0.03, i, f"{p:.2f} / {b:.2f}".replace(".", ","), va="center", fontsize=8.5, color=INK)
        ax.set_xlim(0, 1)
        ax.set_title(lab, loc="left", fontsize=10, color=INK)
        ax.set_xlabel("F1 @ IoU 0,3", color=MUTED)
        _axes(ax)
    axes[0].set_yticks(range(len(cls)))
    axes[0].set_yticklabels([f"{NAME[c]} ({pc[c]['point_prompt']['n_gold']})" for c in cls], color=INK)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Qwen3-VL 4B → SAM 3 trên gold v1 (289 khung): ĐIỂM vs BOX theo lớp — (số) = nhãn gold", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.savefig(FIG / "fig1_f1_by_class.png", dpi=170)
    plt.close(fig)


def _drafts(ctx, cid, prefix):
    p = ctx.store.path("preds", f"{cid}/{prefix}.jsonl")
    out = []
    for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
        if r["mask_status"] == "valid":
            out.append({"frame": r["image_id"], "mask": geometry.decode_rle(r["mask_rle"]).astype(bool),
                        "point": r.get("prompt_point"), "box": r.get("prompt_box_original")})
    return out


def _iou(a, b):
    u = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / u) if u else 0.0


def _pick(golds, dp, best):
    """Khung co mask gold; best=True -> mask diem khop tot nhat; False -> diem Qwen nam trong box gold nhung mask te nhat."""
    cand = []
    for g in golds:
        if g.mask is None:
            continue
        x, y, w, h = g.box
        for d in dp:
            if d["frame"] != g.frame_id or not d["point"]:
                continue
            inside = x <= d["point"][0] <= x + w and y <= d["point"][1] <= y + h
            cand.append((_iou(d["mask"], g.mask), inside, g.frame_id))
    cand = [c for c in cand if c[1]]
    return (max if best else min)(cand)[2] if cand else None


def _panel(ax, img, crop, golds, f, drafts, kind, title):
    x0, y0, x1, y1 = crop
    ax.imshow(img.crop(crop))
    ov = np.zeros((y1 - y0, x1 - x0, 4))
    col = matplotlib.colors.to_rgb(C_PT if kind == "point" else C_BOX)
    for d in drafts:
        if d["frame"] == f and kind != "none":
            m = d["mask"][y0:y1, x0:x1]
            ov[m] = (*col, 0.45)
    ax.imshow(ov)
    for g in golds:
        if g.frame_id == f:
            x, y, w, h = g.box
            ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, ec=GOLD, lw=2.2))
            if g.mask is not None and kind == "none":
                gm = np.zeros((y1 - y0, x1 - x0, 4))
                gm[g.mask[y0:y1, x0:x1].astype(bool)] = (*matplotlib.colors.to_rgb(GOLD), 0.45)
                ax.imshow(gm)
    for d in drafts:
        if d["frame"] != f:
            continue
        if kind == "point" and d["point"]:
            ax.plot(d["point"][0] - x0, d["point"][1] - y0, "*", color="#ffd400", markersize=15, markeredgecolor=INK)
        if kind == "box" and d["box"]:
            x, y, w, h = d["box"]
            ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, ec=C_BOX, lw=1.6, ls="--"))
    ax.set_title(title, fontsize=9, loc="left", color=INK)
    ax.axis("off")


def fig2_examples(model="qwen3vl_4b"):
    ctx = exp003.Ctx(exp003.cfg_load())
    gv = ctx.c["tier_b"]["gold_versions"]
    rows, info = [], {}
    for cid, best, why in (("welded_strand", True, "welded — lớp duy nhất nháp đáng dùng"),
                           ("long_scratch", False, "long scratch — điểm đúng chỗ, mask sai")):
        golds, _ = score_mask.load_gold(ctx.store, cid, gv[cid], PURPOSE, "fig_exp011")
        dp = _drafts(ctx, cid, f"sam3_exp011_p_{model}")
        db = _drafts(ctx, cid, f"sam3_exp003_b_{model}")
        f = _pick(golds, dp, best)
        rows.append((cid, f, golds, dp, db, why))
        info[cid] = f
    imgs, crops = [], []
    for cid, f, golds, *_ in rows:
        img = Image.open(ctx.path(f)).convert("RGB")
        W, H = img.size
        bx = [g.box for g in golds if g.frame_id == f]
        xs = [b[0] for b in bx] + [b[0] + b[2] for b in bx]
        ys = [b[1] for b in bx] + [b[1] + b[3] for b in bx]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        half_w = max(320, (max(xs) - min(xs)) / 2 + 120)
        half_h = max(half_w * 0.5, (max(ys) - min(ys)) / 2 + 80)            # khung ~2:1, du cao de thay soi cap
        imgs.append(img)
        crops.append((int(max(0, cx - half_w)), int(max(0, cy - half_h)), int(min(W, cx + half_w)), int(min(H, cy + half_h))))
    ratios = [(c[3] - c[1]) / (c[2] - c[0]) for c in crops]
    fig, axes = plt.subplots(len(rows), 3, figsize=(13, sum(4.3 * r for r in ratios) + 0.8 * len(rows)),
                             gridspec_kw={"height_ratios": ratios}, squeeze=False)
    for r, ((cid, f, golds, dp, db, why), img, crop) in enumerate(zip(rows, imgs, crops)):
        _panel(axes[r][0], img, crop, golds, f, [], "none", f"① Đáp án: box + mask gold (xanh lá)\n{why}")
        _panel(axes[r][1], img, crop, golds, f, dp, "point", "② Điểm Qwen (★) → mask SAM 3 (xanh dương)")
        _panel(axes[r][2], img, crop, golds, f, db, "box", "③ Box Qwen (nét đứt) → mask SAM 3 (cam)")
        axes[r][0].text(0, -0.02, f, transform=axes[r][0].transAxes, va="top", fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_examples.png", dpi=140)
    plt.close(fig)
    (RES / "fig_info.json").write_text(json.dumps({"fig2_frames": info, "gold_read_purpose": PURPOSE}, indent=1) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig1_f1()
    fig2_examples()
    print("->", FIG)
