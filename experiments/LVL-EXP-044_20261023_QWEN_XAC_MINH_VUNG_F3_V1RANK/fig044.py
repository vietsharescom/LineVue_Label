"""LVL-EXP-044 hinh (CPU) tu results/f81.json + runs/LVL-EXP-044/qwen.jsonl. python experiments/LVL-EXP-044_.../fig044.py
  figs/ranking.png   AUROC xep hang tren 89 de xuat: map · map + Qwen (V1) · chi Qwen [KTC] + P / R / F1 top 3
  figs/examples.png  de xuat F3 tren dai cap: trung gold (luc) / truot (cam), nhan "map rank · s Qwen"; * = giu boi V1-rank top 3"""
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
sys.path[:0] = [str(ROOT / "src"), str(HERE), str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO")]
F = json.loads((HERE / "results" / "f81.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def ranking():
    R = F["ranking_auroc_on_proposals"]
    rows = [("map score", R["map_score"], C1), ("map + Qwen (V1)", R["map_plus_qwen_v1"], C3),
            ("chỉ Qwen s", F["auroc_s_on_proposals"], C2)]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), dpi=150)
    ax = axes[0]
    for k, (lab, r, c) in enumerate(rows):
        ax.bar(k, r["auroc"], 0.55, color=c)
        ax.plot([k, k], r["ci95"], color=INK2, lw=1.5)
        ax.text(k, r["ci95"][1] + 0.02, f"{r['auroc']:.3f}", ha="center", fontsize=8, color=INK)
    ax.axhline(0.5, color=INK2, lw=0.8, ls=":")
    ax.set_xticks(range(3), [r[0] for r in rows], fontsize=8)
    ax.set_ylim(0, 1)
    ax.set_ylabel("AUROC (trúng / trượt gold)", color=INK2, fontsize=8)
    d0 = R["delta_v1_minus_map"]
    ax.set_title(f"AUROC trên {F['n_proposals']} đề xuất\nΔ(map+Qwen − map) {d0['obs']:+.3f} "
                 f"[{d0['ci95'][0]:+.2f}; {d0['ci95'][1]:+.2f}]", fontsize=8, color=INK, loc="left")
    _style(ax)
    ax = axes[1]
    a, b = F["configs"]["map_top3"], F["configs"]["v1rank_top3"]
    x = np.arange(3)
    ax.bar(x - 0.18, [a["p"], a["r"], a["f1"]], 0.34, color=C1, label="map top 3")
    ax.bar(x + 0.18, [b["p"], b["r"], b["f1"]], 0.34, color=C3, label="map + Qwen top 3")
    for k, (u, v) in enumerate(zip([a["p"], a["r"], a["f1"]], [b["p"], b["r"], b["f1"]])):
        ax.text(k - 0.18, u + 0.01, f"{u:.2f}", ha="center", fontsize=7, color=INK2)
        ax.text(k + 0.18, v + 0.01, f"{v:.2f}", ha="center", fontsize=7, color=INK2)
    ax.set_xticks(x, ["P", "R", "F1"], fontsize=8)
    ax.set_ylim(0, 0.6)
    d = F["pairs"]["K3 (CHINH)"]
    ax.set_title(f"Nháp top 3 / ảnh\nΔF1 {d['dF1']['obs']:+.3f} [{d['dF1']['ci95'][0]:+.2f}; {d['dF1']['ci95'][1]:+.2f}] → "
                 f"{d['decision']} (dev)", fontsize=8, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=7)
    _style(ax)
    fig.suptitle("F8.1 (dev gold v1, bản đồ F3 S4 hai tầng): Qwen không thêm thông tin xếp hạng ngoài map score", fontsize=9,
                 color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIGS / "ranking.png")


def examples(n=4):
    from PIL import Image

    import exp041 as e41
    import exp044 as X
    from lvl import region_score as rs
    ims, _, _, gold = e41._ladder_ctx()
    mf = e41.manifest()
    _, P = X._props()
    rows = {r["key"]: r for r in e41._jl(X.OUT)}
    srt = sorted(r["s"] for r in rows.values())
    crop = {r["image_id"]: json.loads(r["crop_xyxy"]) for r in csv.DictReader(
        (ROOT / "data/clean/LineVue_v1_cable/cable_map_full.csv").open(encoding="utf-8")) if r["crop_xyxy"]}
    pick = sorted([i for i in ims if len(P.get(i, [])) >= 4], key=lambda i: -len(P[i]))[:n]
    fig, axes = plt.subplots(1, len(pick), figsize=(2.6 * len(pick), 5.4), dpi=130)
    for ax, i in zip(np.atleast_1d(axes), pick):
        L = P[i]
        G = [{"bbox": g["bbox"]} for g in gold.get(i, [])]
        hit = {a for a, _, _ in rs._match(L, G, rs.IOU_MAIN)}
        v1 = [(p["rank_pct"] + float(np.searchsorted(srt, rows[f"{i}:{k}"]["s"], side="right")) / len(srt)) / 2
              for k, p in enumerate(L)]
        keep = set(sorted(range(len(L)), key=lambda k: -v1[k])[:3])
        x0, y0, x1, y1 = crop.get(i, [0, 0, mf[i]["width"], mf[i]["height"]])
        ax.imshow(np.asarray(Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB"))[y0:y1, x0:x1])
        for g in G:
            b = g["bbox"]
            ax.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=INK2, lw=0.8, ls=":"))
        for k, p in enumerate(L):
            b = p["box"]
            c = C3 if k in hit else C2
            ax.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=c, lw=1.6))
            ax.text(b[0] - x0, b[1] - y0 - 4, f"{'*' if k in keep else ''}m{p['rank_pct']:.2f} q{rows[f'{i}:{k}']['s']:.2f}",
                    fontsize=5.5, color=c, backgroundcolor=(1, 1, 1, 0.6))
        ax.set_title(f"{len(L)} đề xuất · trúng {len(hit)} · gold {len(G)}", fontsize=7, color=INK)
        ax.axis("off")
    fig.suptitle("Lục = trúng gold · cam = trượt · chấm = gold · m = hạng map · q = điểm Qwen · * = V1-rank giữ (top 3)",
                 fontsize=7.5, color=INK2)
    fig.tight_layout()
    fig.savefig(FIGS / "examples.png")


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    ranking()
    examples()
    print("figs ->", FIGS)
