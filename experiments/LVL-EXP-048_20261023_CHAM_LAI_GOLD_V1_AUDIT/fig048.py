"""LVL-EXP-048 hinh (CPU) tu results/c7.json. python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/fig048.py
  figs/f1_rulers.png  F1 cac nguon chinh tren gold v1 / A_sens / A (+ moc muc tieu FID F1 0,35)
  figs/pr_shift.png   P–R: mui ten gold v1 -> A cho tung nguon chinh"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "results" / "c7.json").read_text(encoding="utf-8"))
FIGS = HERE / "figs"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
KEYS = [("GPT S2", "#2a78d6"), ("S2 + F3 K_add1", "#1baf7a"), ("Qwen A11_vote2", "#eb6834"), ("Qwen A3", "#eda100"),
        ("Ban do cu top3", "#6250d6"), ("Ban do F3 top3", "#e87ba4"), ("Qwen QS2R_nf4", "#52514e")]


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def f1_rulers():
    T = F["table"]
    keys = [k for k, _ in KEYS if k in T]
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    w = 0.2
    for j, (r, col, lab) in enumerate((("gold_v1", "#c3c2b7", "gold v1 (188 vết)"), ("A_strict", "#eb6834", "A_strict (bỏ vết thêm < 1.500 px²)"),
                                       ("A_sens", "#6fa8e8", "A_sens (+40)"), ("A", "#2a78d6", "A (+59 vết Andy xác nhận)"))):
        xs = [k + (j - 1.5) * w for k in range(len(keys))]
        vals = [T[s][r]["f1"] for s in keys]
        ax.bar(xs, vals, w - 0.02, color=col, label=lab)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.008, f"{v:.2f}", ha="center", fontsize=6.5, color=INK2)
    ax.axhline(0.35, color=INK2, lw=0.8, ls=":")
    ax.text(len(keys) - 0.5, 0.355, "mục tiêu nghiên cứu Qwen F1 ≥ 0,35 (FID §3.9)", fontsize=6.5, color=INK2, ha="right")
    ax.set_xticks(range(len(keys)), keys, fontsize=7.5)
    ax.set_ylabel("F1 tìm vùng @ 0,3", color=INK2, fontsize=8)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.set_title("C7: Qwen A11_vote2 chỉ ≈ GPT S2 khi tính cả vết rất nhỏ (thước A); bỏ vết < 1.500 px² (A_strict) → lại kém "
                 "rõ (CA-046)", fontsize=8.5, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "f1_rulers.png")


def pr_shift():
    T = F["table"]
    fig, ax = plt.subplots(figsize=(6.2, 4.6), dpi=150)
    for s, c in KEYS:
        if s not in T:
            continue
        a, b = T[s]["gold_v1"], T[s]["A"]
        ax.annotate("", xy=(b["r"], b["p"]), xytext=(a["r"], a["p"]), arrowprops=dict(arrowstyle="->", color=c, lw=1.4))
        ax.plot(a["r"], a["p"], "o", color=c, ms=6, mfc="white", mew=1.5)
        ax.plot(b["r"], b["p"], "o", color=c, ms=7, mec="white", mew=1.5)
        ax.annotate(s, (b["r"], b["p"]), xytext=(5, 3), textcoords="offset points", fontsize=6.5, color=INK2)
    ax.set_xlabel("recall @ 0,3", color=INK2, fontsize=8)
    ax.set_ylabel("precision @ 0,3", color=INK2, fontsize=8)
    ax.set_xlim(0, 0.45)
    ax.set_ylim(0, 1)
    ax.set_title("P–R: vòng rỗng = gold v1 → vòng đặc = thước A", fontsize=8.5, color=INK, loc="left")
    _style(ax)
    fig.tight_layout()
    fig.savefig(FIGS / "pr_shift.png")


def qwen_gt2():
    """figs/qwen_gt2.png (§4c, Andy #1526): (a) F1 GT2 chi de xuat vs + Qwen theo nguon de xuat · (b) AUROC xep hang."""
    Q = json.loads((HERE / "results" / "qwen_gt2.json").read_text(encoding="utf-8"))
    T, A = Q["table"], Q["auroc"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 3.9), dpi=150, gridspec_kw={"width_ratios": [1.5, 1]})
    groups = [("Bản đồ cũ\ntop 3", "Q3 ban do cu top3", "Q3 V1-rank top3"), ("Bản đồ cũ\ntop 5", "Q3 ban do cu top5", "Q3 V1-rank top5"),
              ("Bản đồ F3 B0\ntop 3", "F8.1 ban do F3 top3", "F8.1 V1-rank top3"), ("GPT S2", "GPT S2", "GPT S2 loc Qwen s>=t")]
    w = 0.36
    for k, (lab, a, b) in enumerate(groups):
        for j, (key, col, l2) in enumerate(((a, "#c3c2b7", "chỉ đề xuất"), (b, "#eb6834", "+ Qwen (V1-rank / lọc)"))):
            v = T[key]["A"]["f1"]
            ax.bar(k + (j - 0.5) * w, v, w - 0.03, color=col, label=l2 if k == 0 else None)
            ax.text(k + (j - 0.5) * w, v + 0.008, f"{v:.3f}", ha="center", fontsize=7, color=INK2)
    g = T["GPT S2"]["A"]["f1"]
    ax.axhline(g, color="#2a78d6", lw=0.9, ls="--")
    ax.text(-0.45, g + 0.01, f"GPT S2 {g:.3f}", fontsize=7, color="#2a78d6")
    ax.set_xticks(range(len(groups)), [x[0] for x in groups], fontsize=7.5)
    ax.set_ylabel("F1 @ 0,3 trên GT2", color=INK2, fontsize=8)
    ax.set_ylim(0, 0.5)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.set_title("(a) Qwen giúp khi đề xuất nhiều (bản đồ cũ), không giúp trên F3 B0 / GPT S2", fontsize=8.5, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    rows = [("Bản đồ cũ (404 đề xuất)", A["Q3 ban do cu"]["A"]), ("F3 B0 (89 đề xuất)", A["F8.1 ban do F3"]["A"])]
    for k, (lab, a) in enumerate(rows):
        for j, (key, col, l2) in enumerate((("map", "#c3c2b7", "điểm bản đồ"), ("qwen_s", "#eda100", "chỉ Qwen s"),
                                            ("map_plus_qwen_v1", "#eb6834", "bản đồ + Qwen"))):
            y = k + (j - 1) * 0.25
            v = a[key]["auroc"]
            ci = a[key].get("ci95")
            bx.plot([v], [y], "o", color=col, ms=6, label=l2 if k == 0 else None)
            if ci:
                bx.plot(ci, [y, y], color=col, lw=1.5)
            bx.text(v, y + 0.09, f"{v:.3f}", fontsize=6.5, color=INK2, ha="center")
        d = a["delta_v1_minus_map"]
        bx.text(0.36, k - 0.45, f"Δ(bản đồ + Qwen − bản đồ) {d['obs']:+.3f} [{d['ci95'][0]:+.3f}; {d['ci95'][1]:+.3f}]",
                fontsize=6.5, color=INK)
    bx.axvline(0.5, color=INK2, lw=0.7, ls=":")
    bx.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.5)
    bx.set_xlim(0.35, 0.85)
    bx.set_ylim(-0.6, 2.0)
    bx.set_xlabel("AUROC xếp hạng đề xuất (trúng / trượt GT2), KTC 95 %", color=INK2, fontsize=8)
    bx.legend(frameon=False, fontsize=6.5, loc="upper left", ncol=3)
    bx.set_title("(b) Qwen thêm thông tin xếp hạng trên bản đồ cũ", fontsize=8.5, color=INK, loc="left")
    _style(bx)
    fig.tight_layout()
    fig.savefig(FIGS / "qwen_gt2.png")


def spaced():
    """figs/spaced.png (Andy #1530 / #1531): recall spaced strand (GT1) — ban do vs GPT vs Qwen, va Qwen xep hang lai ban do cu."""
    B = json.loads((HERE / "results" / "by_class.json").read_text(encoding="utf-8"))["recall_by_class"]
    Q = json.loads((HERE / "results" / "spaced_q3.json").read_text(encoding="utf-8"))["recall_by_class_GT1"]
    sp = next(c for c in next(iter(B.values())) if "spaced" in c)
    rows = [("Bản đồ cũ top 5 + Qwen V1-rank", Q["ban do cu + Qwen V1-rank top5"][sp], "#eb6834"),
            ("Bản đồ cũ top 5", Q["ban do cu top5"][sp], "#6250d6"),
            ("Bản đồ cũ top 3", B["Ban do cu top3"][sp], "#6250d6"),
            ("Bản đồ cũ top 3 + Qwen V1-rank", Q["ban do cu + Qwen V1-rank top3"][sp], "#eb6834"),
            ("Bản đồ F3 hai tầng top 3", B["Ban do F3 top3"][sp], "#c3c2b7"),
            ("S2 + F3 K_add 1", B["S2 + F3 K_add1"][sp], "#1baf7a"),
            ("GPT G3", B["Qwen G3"][sp], "#2a78d6"), ("GPT S2", B["GPT S2"][sp], "#2a78d6"),
            ("Qwen A11_vote2 (tốt nhất tự tìm)", B["Qwen A11_vote2"][sp], "#eda100"),
            ("Mọi bậc Qwen A0–A11 / Q-S2", max(v[sp] for k, v in B.items() if k.startswith("Qwen A") or k.startswith("Qwen QS2")), "#eda100")]
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=150)
    for k, (lab, v, c) in enumerate(rows):
        ax.barh(k, v, 0.65, color=c)
        ax.text(v + 0.01, k, f"{v:.3f}", va="center", fontsize=7, color=INK2)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.8)
    ax.set_xlabel("recall spaced strand @ IoU 0,3 (GT1, 36 vết — 34 / 36 do bản đồ đề xuất)", color=INK2, fontsize=8)
    ax.set_title("Lỗi cấu trúc spaced strand: chỉ bản đồ bất thường bắt được; Qwen xếp hạng lại (top 5) còn tăng", fontsize=8.5,
                 color=INK, loc="left")
    _style(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "spaced.png")


def f81b_sources():
    """figs/f81b_sources.png — §4e: F8.1b dAUROC (V1 - ban do) + KTC 95 % theo nguon de xuat (GT2); 0 = Qwen khong them gi."""
    d = json.loads((HERE / "results" / "qwen_gt2.json").read_text(encoding="utf-8"))["f81_split"]
    rows = [("ban do cu (Q3)|A", "Bản đồ cũ Q3 (S3+S4+S5, 3 vùng)"), ("ban do S4+S5 3 vung (Q3-style)|A", "S4+S5, 3 vùng (QĐ 112)"),
            ("ban do S4+S5 (QD 112)|A", "S4+S5, 10 vùng"), ("ban do F3 B0|A", "F3 B0 (S4 hai tầng)")]
    fig, ax = plt.subplots(figsize=(8, 2.8), dpi=150)
    for k, (key, lab) in enumerate(rows):
        r = d[key]["F8.1b_ranking"]
        o, (lo, hi) = r["dAUROC"]["obs"], r["dAUROC"]["ci95"]
        c = "#1baf7a" if r["decision"] == "PASS" else "#2a78d6"
        y = len(rows) - 1 - k
        ax.plot([lo, hi], [y, y], color=c, lw=2)
        ax.plot(o, y, "o", ms=8, color=c, mec="white", mew=1.5)
        ax.text(hi + 0.006, y, f"{o:+.3f} [{lo:+.3f}; {hi:+.3f}] · {r['decision']}", va="center", fontsize=7, color=INK2)
    ax.axvline(0, color=INK2, lw=0.9, ls=":")
    ax.set_yticks(range(len(rows)), [r[1] for r in rows][::-1], fontsize=7.5)
    ax.set_xlim(-0.14, 0.33)
    ax.set_xlabel("ΔAUROC xếp hạng đề xuất: (bản đồ + Qwen V1-rank) − bản đồ  (GT2, dev 50 ảnh)", fontsize=7.5, color=INK2)
    fig.suptitle("F8.1b: Qwen thêm +0,03–0,04 AUROC, lặp lại trên 3 nguồn; chỉ bản đồ cũ Q3 có KTC không chạm 0 (PASS)",
                 fontsize=8.5, color=INK, x=0.01, ha="left")
    _style(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / "f81b_sources.png")


if __name__ == "__main__":
    import sys
    FIGS.mkdir(exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "f81b_sources":
        f81b_sources()
    elif len(sys.argv) > 1 and sys.argv[1] == "spaced":
        spaced()
    elif len(sys.argv) > 1 and sys.argv[1] == "qwen_gt2":
        qwen_gt2()
    else:
        f1_rulers()
        pr_shift()
        qwen_gt2()
    print("figs ->", FIGS)
