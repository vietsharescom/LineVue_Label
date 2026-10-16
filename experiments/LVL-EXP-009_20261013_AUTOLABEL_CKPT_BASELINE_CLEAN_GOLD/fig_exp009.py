"""Hinh cho bao cao Word EXP-009 — so doc tu results/exp009.json + nhap da luu runs/LVL-EXP-009/drafts_gold_clean.jsonl
(khong GPU, khong chay lai model). Hinh vi du can nhan gold -> doc qua score_mask.load_gold (duong FID-005, ghi so usage.jsonl),
CHI minh hoa: khong chon nguong, khong doi ket qua.
Chay tu goc repo: python experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/fig_exp009.py
Mau: dataviz reference palette slot 1-3 (nhu EXP-003 / 005, validate_palette.js light PASS)."""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import yaml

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
CFG = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C3 = ["#2a78d6", "#eb6834", "#1baf7a"]
C_DRAFT, GOLD = "#2a78d6", "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
R = json.loads((RES / "exp009.json").read_text(encoding="utf-8"))
S44 = R["gold"]["strict44"]
PURPOSE = "LVL-EXP-009 hinh bao cao Word (chi minh hoa; khong chon nguong, khong doi ket qua)"


def _axes(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig1_metrics():
    m = S44["mask_obb_full_mask_frames"]
    rows = [("Box (không xét lớp)", S44["box_class_agnostic"], f"{S44['n_gold']} box gold"),
            ("Point — mọi nháp", S44["point_in_box_all"], f"{S44['n_drafts']} nháp"),
            ("  · point suy từ mask", S44["point_in_box_mask_ref"], f"{S44['draft_contract']['point_source']['mask_ref']} nháp"),
            ("  · point = tâm box", S44["point_in_box_box_center"], f"{S44['draft_contract']['point_source']['box_center']} nháp"),
            ("Mask (17 khung đủ mask)", m["mask"], f"{m['counts']['n_gold']} mask gold · {m['counts']['n_units_with_gold']} đơn vị"),
            ("OBB (cùng 17 khung)", m["obb"], f"{m['counts']['n_gold']} gold · {m['counts']['n_units_with_gold']} đơn vị")]
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    keys = [("precision", "Precision", "s"), ("recall", "Recall", "D"), ("f1", "F1", "o")]
    for i, (lab, d, _) in enumerate(rows):
        vals = [d[k] for k, _, _ in keys]
        ax.plot([min(vals), max(vals)], [i, i], color=GRID, linewidth=3, solid_capstyle="round", zorder=1)
        for j, (k, kl, mk) in enumerate(keys):
            ax.plot(d[k], i, mk, color=C3[j], markersize=9 if k == "f1" else 7.5, markeredgecolor="white", markeredgewidth=1.5,
                    zorder=3 if k == "f1" else 2, label=kl if i == 0 else None)
        ax.text(1.02, i, f"F1 {d['f1']:.2f}".replace(".", ","), va="center", fontsize=9, color=INK, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{lab}\n{n}" for lab, _, n in rows], color=INK, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("Precision / Recall / F1 @ IoU 0,3 (point: điểm nằm trong box gold)", color=MUTED)
    _axes(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.32), ncol=3, frameon=False, fontsize=9)
    ax.set_title("Checkpoint Auto_Label trên 44 khung gold sạch (không rò) — 7 lỗi vật lý", loc="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_metrics.png", dpi=170)
    plt.close(fig)


def _box_iou(a, b):
    ax0, ay0, aw, ah = a
    bx0, by0, bw, bh = b
    iw = max(0.0, min(ax0 + aw, bx0 + bw) - max(ax0, bx0))
    ih = max(0.0, min(ay0 + ah, by0 + bh) - max(ay0, by0))
    u = aw * ah + bw * bh - iw * ih
    return iw * ih / u if u else 0.0


def fig2_examples():
    ctx = exp003.Ctx(exp003.cfg_load())
    frames = set(R["clean"]["strict"])
    golds = []
    for cid, ver in sorted(CFG["gold_versions"].items()):
        g, _ = score_mask.load_gold(ctx.store, cid, ver, PURPOSE, "fig_exp009")
        golds += [x for x in g if x.frame_id in frames]
    drafts = [json.loads(x) for x in (ROOT / "runs" / "LVL-EXP-009" / "drafts_gold_clean.jsonl").read_text(encoding="utf-8").splitlines()]
    stat = {}
    for f in frames:
        G = [g for g in golds if g.frame_id == f]
        D = [d for d in drafts if d["frame_id"] == f]
        if not G:
            continue
        hit = sum(any(_box_iou(g.box, d["box"]) >= 0.3 for d in D) for g in G)
        stat[f] = {"n_gold": len(G), "found": hit, "fp": sum(not any(_box_iou(g.box, d["box"]) >= 0.3 for g in G) for d in D),
                   "disagree": sum("MASK_DISAGREE" in d["flags"] for d in D), "has_mask": any(g.mask is not None for g in G)}
    good = max((f for f in stat if stat[f]["has_mask"]), key=lambda f: (stat[f]["found"] == stat[f]["n_gold"], stat[f]["found"], -stat[f]["fp"], f))
    miss = max(stat, key=lambda f: (stat[f]["n_gold"] - stat[f]["found"], f))
    flag = max((f for f in stat if f not in (good, miss)), key=lambda f: (stat[f]["disagree"], f))
    pick = [(good, "tìm đủ"), (miss, "bỏ sót nhiều nhất"), (flag, "nhiều cờ MASK_DISAGREE nhất")]
    imgs, crops = [], []
    for f, _ in pick:
        img = Image.open(ctx.path(f)).convert("RGB")
        W, H = img.size
        bx = [g.box for g in golds if g.frame_id == f] + [d["box"] for d in drafts if d["frame_id"] == f]
        xs = [b[0] for b in bx] + [b[0] + b[2] for b in bx]
        ys = [b[1] for b in bx] + [b[1] + b[3] for b in bx]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        hw = max(320, (max(xs) - min(xs)) / 2 + 100)
        hh = max(hw * 0.5, (max(ys) - min(ys)) / 2 + 80)
        imgs.append(img)
        crops.append((int(max(0, cx - hw)), int(max(0, cy - hh)), int(min(W, cx + hw)), int(min(H, cy + hh))))
    ratios = [(c[3] - c[1]) / (c[2] - c[0]) for c in crops]
    fig, axes = plt.subplots(len(pick), 2, figsize=(12, sum(6 * r for r in ratios) + 0.9 * len(pick)),
                             gridspec_kw={"height_ratios": ratios}, squeeze=False)
    for r, ((f, why), img, (x0, y0, x1, y1)) in enumerate(zip(pick, imgs, crops)):
        for c in range(2):
            ax = axes[r][c]
            ax.imshow(img.crop((x0, y0, x1, y1)))
            ov = np.zeros((y1 - y0, x1 - x0, 4))
            if c == 0:
                for g in golds:
                    if g.frame_id == f and g.mask is not None:
                        ov[g.mask[y0:y1, x0:x1].astype(bool)] = (*matplotlib.colors.to_rgb(GOLD), 0.45)
            else:
                for d in drafts:
                    if d["frame_id"] == f and d.get("mask_rle"):
                        ov[geometry.decode_rle(d["mask_rle"]).astype(bool)[y0:y1, x0:x1]] = (*matplotlib.colors.to_rgb(C_DRAFT), 0.45)
            ax.imshow(ov)
            for g in golds:
                if g.frame_id == f:
                    x, y, w, h = g.box
                    ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, ec=GOLD, lw=2.2))
            if c == 1:
                for d in drafts:
                    if d["frame_id"] != f:
                        continue
                    x, y, w, h = d["box"]
                    bad = "MASK_DISAGREE" in d["flags"]
                    ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, ec="#d62728" if bad else C_DRAFT, lw=1.8, ls="--"))
                    if d.get("point"):
                        ax.plot(d["point"][0] - x0, d["point"][1] - y0, "*", color="#ffd400", markersize=13, markeredgecolor=INK)
            ax.axis("off")
            s = stat[f]
            ax.set_title(f"① Đáp án gold ({s['n_gold']} nhãn, xanh lá) — {why}" if c == 0 else
                         f"② Nháp — tìm {s['found']} / {s['n_gold']}, thừa {s['fp']}", fontsize=8.8, loc="left", color=INK)
        axes[r][0].text(0, -0.02, f, transform=axes[r][0].transAxes, va="top", fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_examples.png", dpi=140)
    plt.close(fig)
    (RES / "fig_info.json").write_text(json.dumps({"fig2_frames": {w: f for f, w in pick}, "fig2_stat": {f: stat[f] for f, _ in pick},
                                                   "gold_read_purpose": PURPOSE}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig1_metrics()
    fig2_examples()
    print("->", FIG)
