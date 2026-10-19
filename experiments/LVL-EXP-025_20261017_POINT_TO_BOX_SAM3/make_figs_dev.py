"""Hinh bao cao EXP-025 phan dev (Andy #906 "xong la bao cao ngay co hinh"; QD 41).
  python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/make_figs_dev.py
Doc results/dev.json -> figs/fig_dev_miou.png (mIoU + KTC 95 % theo goi y x cach doi point). Chi CPU, khong doc anh."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
BOX, POINT = "#2a78d6", "#eb6834"          # palette tham chieu dataviz, da kiem validate_palette (PASS)
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
LABEL = {"B0": "Box chuyen gia (B0)", "B-n": "Box nhieu (B-n)", "P0": "Diem giua chuyen gia (P0)",
         "Pb": "Diem nhieu quanh box (Pb)", "Pt": "Diem nhieu theo be day (Pt)", "Pu": "Diem nhieu deu (Pu)"}


def main():
    s = json.loads((HERE / "results/dev.json").read_text(encoding="utf-8"))["summary"]
    rows = []
    for key, v in s.items():
        hint, cfg = key.split("|")
        if hint in ("B0", "B-n", "P0") or cfg == "G0":       # hinh chinh: goi y goc + G0 (cach da chon)
            rows.append((LABEL[hint] + ("" if hint in ("B0", "B-n", "P0") else " · G0"), v["miou"], *v["miou_ci95"],
                         BOX if hint.startswith("B") else POINT, v["n_prompts"]))
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    fig.patch.set_facecolor("#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    for i, (name, m, lo, hi, col, n) in enumerate(rows):
        ax.plot([lo, hi], [i, i], color=col, lw=2, solid_capstyle="round")
        ax.plot(m, i, "o", ms=8, color=col, mec="#fcfcfb", mew=2)
        ax.text(hi + 0.01, i, f"{m:.3f}".replace(".", ","), va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8, color=INK)
    ax.set_xlim(0, 0.6)
    ax.set_xlabel("mIoU mask SAM 3 vs mask chuyen gia (KTC 95 % bootstrap theo loi vat ly)", fontsize=8, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.plot([], [], "o", color=BOX, label="goi y box")
    ax.plot([], [], "o", color=POINT, label="goi y diem")
    ax.legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
    ax.set_title("EXP-025 dev — Hydro TRAIN 454 khung / 644 loi co mask: box tot hon han diem", fontsize=9, color=INK, loc="left")
    fig.tight_layout()
    out = HERE / "figs/fig_dev_miou.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(out)
    fig_c1(s)


def fig_c1(s):
    """C1: cach doi point -> prompt (G0 / G1 / G2) tren 2 nhanh Pb, Pt — G nao co KTC chenh so G0 > 0 o CA HAI nhanh?"""
    cfgs = ["G0", "G1_5", "G1_10", "G1_20", "G2_5", "G2_10", "G2_20"]
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=150)
    fig.patch.set_facecolor("#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    for j, (hint, col, dx) in enumerate((("Pb", BOX, -0.12), ("Pt", POINT, 0.12))):
        for i, c in enumerate(cfgs):
            v = s[f"{hint}|{c}"]
            lo, hi = v["miou_ci95"]
            ax.plot([i + dx, i + dx], [lo, hi], color=col, lw=2, solid_capstyle="round")
            ax.plot(i + dx, v["miou"], "o", ms=7, color=col, mec="#fcfcfb", mew=2, label=hint if i == 0 else None)
    ax.set_xticks(range(len(cfgs)), cfgs, fontsize=8, color=INK)
    ax.set_ylim(0, 0.32)
    ax.set_ylabel("mIoU (KTC 95 %)", fontsize=8, color=MUTED)
    ax.grid(axis="y", color=GRID, lw=0.8)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.legend(frameon=False, fontsize=8, loc="upper right", labelcolor=INK, title="nhanh diem nhieu", title_fontsize=8)
    ax.set_title("C1 — khong cach G1 / G2 nao hon G0 o ca 2 nhanh → giu G0", fontsize=9, color=INK, loc="left")
    fig.tight_layout()
    out = HERE / "figs/fig_dev_c1.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(out)


def fig_gold():
    """Gold (mot lan, G0 chon tu dev) so voi dev: cung thu tu goi y? + Q-hit (diem Qwen trung loi -> SAM 3)."""
    p = HERE / "results/gold.json"
    if not p.exists():
        return
    g = json.loads(p.read_text(encoding="utf-8"))["summary"]
    d = json.loads((HERE / "results/dev.json").read_text(encoding="utf-8"))["summary"]
    keys = [("B0|B0", "Box chuyen gia (B0)"), ("B-n|B-n", "Box nhieu (B-n)"), ("P0|P0", "Diem giua (P0)"),
            ("Pu|G0", "Diem nhieu deu (Pu) · G0"), ("Pb|G0", "Diem nhieu quanh box (Pb) · G0"),
            ("Pt|G0", "Diem nhieu be day (Pt) · G0"), ("Q-hit_qwen3vl_4b|G0", "Diem Qwen 4B trung loi · G0"),
            ("Q-hit_qwen3vl_2b|G0", "Diem Qwen 2B trung loi · G0")]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=150)
    fig.patch.set_facecolor("#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    for i, (k, name) in enumerate(keys[::-1]):
        for src, col, dy, lab in ((d, MUTED, 0.17, "dev"), (g, BOX, -0.17, "gold")):
            if k not in src:
                continue
            v = src[k]
            lo, hi = v["miou_ci95"]
            ax.plot([lo, hi], [i + dy, i + dy], color=col, lw=2, solid_capstyle="round")
            ax.plot(v["miou"], i + dy, "o", ms=7, color=col, mec="#fcfcfb", mew=2)
            if src is g:
                ax.text(hi + 0.01, i + dy, f"{v['miou']:.3f}".replace(".", ",") + f"  (n {v['n_prompts']})", va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(keys)), [n for _, n in keys[::-1]], fontsize=8, color=INK)
    ax.set_xlim(0, 0.75)
    ax.set_xlabel("mIoU (KTC 95 % bootstrap theo loi vat ly) — gold: 58 khung / 105 loi co mask / 9 unit", fontsize=8, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.plot([], [], "o", color=MUTED, label="dev (454 khung TRAIN)")
    ax.plot([], [], "o", color=BOX, label="gold (mot lan)")
    ax.legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
    ax.set_title("EXP-025 gold (mot lan) vs dev — cung thu tu: box > diem; KTC gold rong (9 unit)", fontsize=9, color=INK, loc="left")
    fig.tight_layout()
    out = HERE / "figs/fig_gold_vs_dev.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(out)


if __name__ == "__main__":
    main()
    fig_gold()
