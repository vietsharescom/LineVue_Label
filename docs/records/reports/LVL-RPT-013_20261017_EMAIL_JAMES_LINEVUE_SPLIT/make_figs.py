"""Hinh dinh kem email James (LVL-RPT-013): phep chia LineVue (v4 tu v0.2) theo vai tro (anh loi / anh tot) + chep hinh tu RPT-012 / RPT-014.
Chay: python docs/records/reports/LVL-RPT-013_20261017_EMAIL_JAMES_LINEVUE_SPLIT/make_figs.py
Nguon so: projects/linevue/split/v4/manifest.json (FID-011 v3.1, LVL-DS-002, bo sach v1). v0.1 dung v3 (fig1_split_v3.png giu ho so)."""
import json
import shutil
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FIGS = HERE / "figs"
RPT12 = ROOT / "docs/records/reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/figs"
RPT14 = ROOT / "docs/records/reports/LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/figs"
COPY = {
    "andy_markup_good_suspects_3_clear_anomaly.png": "fig2_clear_defects_marked.png",
    "andy_markup_insp05_f670_light_scratch.png": "fig3_light_scratch_labelled_anomaly.png",
    "linevue_old_defect_39_1.jpg": "fig4_old_defect_folder_39.jpg",

}
COPY14 = {
    "andy_markup_blurriest_24_defects.png": "fig5_andy_marked_defects_only_some_frames.png",
    "andy_markup_lowcontrast_24_discoloration.png": "fig6_andy_marked_discoloration_good_images.png",
}
SURFACE, INK, INK2 = "#fcfcfb", "#0b0b0b", "#52514e"
C_DEF, C_GOOD = "#2a78d6", "#eb6834"          # palette.md slot 1 / 2, validate_palette.js PASS (light)
VERSION = "v4"


def split_chart():
    rows = json.loads((ROOT / f"projects/linevue/split/{VERSION}/manifest.json").read_text(encoding="utf-8"))
    img = Counter((r["role"], r["label"]) for r in rows)
    grp = {}
    for r in rows:
        grp.setdefault((r["role"], r["label"]), set()).add(r["physical_unit_id"])
    order = [("train_fit", "Train – fit"), ("train_dev", "Train – dev (thresholds)"),
             ("hold", "Hold → Validation (gold) + Metric test"), ("test", "Exam = whole run inspection_14")]
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    for y, (role, name) in enumerate(reversed(order)):
        d, g = img[(role, "anomaly")], img[(role, "good")]
        ax.barh(y, d, color=C_DEF, height=0.55, edgecolor=SURFACE, linewidth=2)
        ax.barh(y, g, left=d, color=C_GOOD, height=0.55, edgecolor=SURFACE, linewidth=2)
        nd, ng = len(grp.get((role, "anomaly"), ())), len(grp.get((role, "good"), ()))
        ax.text(d + g + 15, y, f"{d} defect ({nd} groups) · {g} good ({ng} groups)", va="center", fontsize=8, color=INK2)
    ax.set_yticks(range(len(order)), [n for _, n in reversed(order)], fontsize=9, color=INK)
    ax.set_xlabel("images", fontsize=8, color=INK2)
    ax.set_xlim(0, 2450)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#d0d0cc")
    ax.tick_params(axis="x", colors=INK2, labelsize=8)
    ax.tick_params(axis="y", length=0)
    ax.set_title(f"LineVue split {VERSION} — {len(rows):,} images after cleaning (defect = blue, good = orange)", fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    fig.savefig(FIGS / f"fig1_split_{VERSION}.png", facecolor=SURFACE)
    shutil.copyfile(FIGS / f"fig1_split_{VERSION}.png", RPT14 / f"fig1_split_{VERSION}.png")
    print({k: v for k, v in sorted(img.items(), key=str)})


def copy_figs():
    for src, dst in COPY.items():
        shutil.copyfile(RPT12 / src, FIGS / dst)
    for src, dst in COPY14.items():
        shutil.copyfile(RPT14 / src, FIGS / dst)


if __name__ == "__main__":
    split_chart()
    copy_figs()
