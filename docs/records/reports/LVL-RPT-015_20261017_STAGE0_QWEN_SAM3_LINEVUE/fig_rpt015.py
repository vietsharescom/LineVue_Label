"""LVL-RPT-015 — hinh tong hop EXP-017 + EXP-018: TPR vs FPR moi cau hinh Qwen hoi bang chu tren LineVue train_dev.
So doc tu results/ cua tung EXP (khong go lai so). Chay: python docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/fig_rpt015.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E17 = ROOT / "experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/results"
E18 = ROOT / "experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/results"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
COL = {"P0 point": "#2a78d6", "P0 box": "#eb6834", "P1 khách": "#1f9e6b", "P2 mở": "#8a5cd1"}   # palette.md slot 1–4


def points():
    out = []
    for s in json.loads((E17 / "summary_train_dev.json").read_text(encoding="utf-8")):
        il = s["image_level"]
        out.append((f"P0 {s['form']}", s["model"][-2:].upper(), il["false_alarm_rate_good"], il["recall"], ""))
    for pk, name in (("P1_khach", "P1 khách"), ("P2_mo", "P2 mở")):
        for key in ("qwen3vl_2b", "qwen3vl_4b"):
            p = E18 / f"metrics_train_dev_{pk}_{key}.json"
            tag = ""
            if not p.exists():
                p, tag = E18 / f"metrics_sample50_{pk}_{key}.json", " (mẫu 50)"
            il = json.loads(p.read_text(encoding="utf-8"))["image_level"]
            out.append((name, key[-2:].upper(), il["fpr"], il["tpr"], tag))
    return out


def main():
    (HERE / "figs").mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 5.6), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    ax.text(0.6, 0.53, "đoán mò (TPR = FPR)", color=INK2, fontsize=8, rotation=37)
    seen = set()
    for cfg, model, x, y, tag in points():
        ax.scatter([x], [y], s=90, marker="o" if model == "2B" else "s", color=COL[cfg], edgecolor=SURFACE, linewidth=2, zorder=3,
                   label=cfg if cfg not in seen else None)
        seen.add(cfg)
        right = x > 0.9                                        # goc tren phai chat -> nhan sang trai, so le doc
        off = (-8, {"P0 box": 6, "P1 khách": -12, "P2 mở": 10}.get(cfg, 0)) if right else (7, -4)
        ax.annotate(f"{cfg} {model}{tag} J {y - x:.2f}" if right else f"{model}{tag} J {y - x:.2f}", (x, y), xytext=off,
                    textcoords="offset points", fontsize=6.8, color=INK, ha="right" if right else "left")
    ax.set_xlim(-0.03, 1.05); ax.set_ylim(-0.03, 1.08)
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2)
    ax.set_ylabel("Bắt được ảnh lỗi (TPR / recall)", fontsize=9, color=INK2)
    ax.set_title("Qwen hỏi bằng chữ trên LineVue train_dev (296 ảnh) — EXP-017 + EXP-018\ntròn = 2B · vuông = 4B · J = TPR − FPR (Youden)",
                 fontsize=9, color=INK, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    fig.tight_layout(); fig.savefig(HERE / "figs" / "fig1_all_configs_tpr_fpr.png", facecolor=SURFACE); plt.close(fig)
    print("figs/fig1_all_configs_tpr_fpr.png")


if __name__ == "__main__":
    main()
