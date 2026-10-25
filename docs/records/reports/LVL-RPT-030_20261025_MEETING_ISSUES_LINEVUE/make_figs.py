"""LVL-RPT-030 — figures, generated ONLY from repo result / label files (Andy #1364: charts must come from running code).
  python docs/records/reports/LVL-RPT-030_20261025_MEETING_ISSUES_LINEVUE/make_figs.py  -> figs/*.png + figs/fig_data.json
Palette: dataviz reference categorical slots 1-3 (#2a78d6 · #eb6834 · #1baf7a), validated light: ALL PASS (aqua contrast WARN -> values printed on bars)."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
FIG = HERE / "figs"
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
LAB = ROOT / "projects" / "linevue" / "data" / "labels"
PROJ = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
ORDER = [c["class_id"] for c in PROJ["classes"]] + ["shadow"]
GROUP = {"mold": "environment", "discoloration": "environment", "shadow": "environment (not a defect)",
         "crushed": "service damage", "long_scratch": "service damage", "welded_strand": "service damage",
         "other": "service damage", "deposit": "foreign material"}
ORDER3 = ["mold", "discoloration", "shadow", "crushed", "long_scratch", "welded_strand", "other", "deposit"]
DATA = {}


def style(ax, title, sub=None):
    ax.set_facecolor(SURF)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontsize=12, color=INK, fontweight="bold", pad=22 if sub else 8)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=INK2)


def norm(c):
    """nhan cu (Hydro / v1.0) -> ontology v1.4"""
    c = {"long scratch": "long_scratch", "spaced strand": "spaced_strand", "welded strand": "welded_strand",
         "broken strand": "broken_strand", "bent strand": "bent_strand"}.get(c, c)
    c = PROJ["class_card"].get("label_renames", {}).get(c, c)
    return {"spaced_strand": "other", "broken_strand": "other", "bent_strand": "other"}.get(c, c)


def fig1():
    """GT3 blind: centre-hit precision / recall per source (EXP-044 results/f85_loose.md, EXP-051 RF-DETR L50 same table)."""
    rows = {}
    for line in (ROOT / "experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/results/f85_loose.md").read_text(encoding="utf-8").splitlines()[2:]:
        c = [x.strip() for x in line.strip("|").split("|")]
        rows[c[0]] = (float(c[2]), float(c[3]))
    pick = [("Anomaly maps S4+S5, top 3", "P1 ban do top3"), ("Anomaly maps S4+S5, top 5", "P1 ban do top5"),
            ("Maps + Qwen gate, top 3", "P1 cong s>=t top3"), ("RF-DETR, 41 train images", "RF-DETR L50 (thr 0.15)")]
    names = [a for a, _ in pick]; P = [rows[b][0] for _, b in pick]; R = [rows[b][1] for _, b in pick]
    DATA["fig1"] = {a: {"precision": p, "recall": r} for a, p, r in zip(names, P, R)}
    fig, ax = plt.subplots(figsize=(8, 3.6), facecolor=SURF)
    y = range(len(names)); h = 0.36
    b1 = ax.barh([i - h / 2 - 0.01 for i in y], P, h, color=C1, label="Precision (boxes that hit a defect)")
    b2 = ax.barh([i + h / 2 + 0.01 for i in y], R, h, color=C2, label="Recall (defects found)")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_width() + 0.01, b.get_y() + b.get_height() / 2, f"{b.get_width():.2f}", va="center", fontsize=8, color=INK)
    ax.set_yticks(list(y)); ax.set_yticklabels(names); ax.invert_yaxis(); ax.set_xlim(0, 1)
    style(ax, "Blind check (GT3): drafts find only about 1 in 4 defects",
          "first blind key GT3 v1.0 (24 images, 122 boxes) · centre-hit · GPT not yet scored")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=8, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "fig1_gt3_precision_recall.png", dpi=200); plt.close(fig)


def fig2():
    """Customer folder vs person verdict on reviewed images (image_purpose.json + manifest folder)."""
    mf = e41.manifest()
    items = json.loads((LAB / "image_purpose.json").read_text(encoding="utf-8"))["items"]
    cnt = Counter()
    for x in items:
        if x["loai"] not in ("co_vet", "lanh") or x["image_id"] not in mf:
            continue
        cnt[(mf[x["image_id"]]["folder"], "defect" if x["loai"] == "co_vet" else "clean")] += 1
    folders = ["good", "anomaly"]
    D = [cnt[(f, "defect")] for f in folders]; Cl = [cnt[(f, "clean")] for f in folders]
    DATA["fig2"] = {f: {"has_defect": d, "clean": c} for f, d, c in zip(folders, D, Cl)}
    fig, ax = plt.subplots(figsize=(8, 2.6), facecolor=SURF)
    lab = [f"Customer folder “{f}”" for f in folders]
    ax.barh(lab, D, 0.5, color=C2, label="Person found a defect", edgecolor=SURF, linewidth=2)
    ax.barh(lab, Cl, 0.5, left=D, color=C1, label="Person: clean", edgecolor=SURF, linewidth=2)
    for i, (d, c) in enumerate(zip(D, Cl)):
        ax.text(d / 2, i, str(d), va="center", ha="center", fontsize=9, color="white", fontweight="bold")
        ax.text(d + c + 1, i, f"clean {c}", va="center", fontsize=8, color=INK)
    ax.invert_yaxis()
    style(ax, "Customer “good” folder is mostly defective",
          "images reviewed by a person (all sets), by the customer's folder")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "fig2_customer_folders.png", dpi=200); plt.close(fig)


def fig3():
    """Class mix: GT3 v1.2 (answer key) · earlier train labels (task 39 + s1b002) · rare-class batch (24 images) — ontology v1.4."""
    v11 = json.loads((LAB / "gt3_v1_1.json").read_text(encoding="utf-8"))["gt3"]
    order = json.loads((ROOT / "runs/LVL-EXP-053/gt3_v1_2_cvat_task.json").read_text(encoding="utf-8"))["frame_images"]
    orig, k = {}, 0
    for img in order:
        for b in v11[img]:
            orig[f"v11_{k:03d}"] = b["lop"]; k += 1
    gt = Counter()
    for v in json.loads((LAB / "gt3_v1_3.json").read_text(encoding="utf-8"))["gt3"].values():
        for b in v:
            c = norm(b["lop"])
            if c == "other" and b.get("box_id") and orig.get(b["box_id"]) == "welded strand":
                c = "welded_strand"                                  # QD 124: truy box_id -> lop goc v1.1
            gt[c] += 1
    old = Counter(norm(json.loads(l)["lop"]) for l in open(LAB / "human_labels_all.jsonl", encoding="utf-8")
                  if json.loads(l)["set"] in ("B1_task39", "s1b002"))
    new = Counter(norm(b["lop"]) for v in json.loads((LAB / "m0_rare_labels.json").read_text(encoding="utf-8"))["labels"].values() for b in v)
    n_new = len(json.loads((LAB / "m0_rare_labels.json").read_text(encoding="utf-8"))["labels"])
    sets = [("Answer key GT3 v1.3 (24 images, relabelled 25 Oct)", gt, C1), ("Train labels before (task 39 + s1b002)", old, C2),
            (f"Rare-class batch 25 Oct ({n_new} images)", new, C3)]
    DATA["fig3"] = {n: {c: s.get(c, 0) for c in ORDER3} for n, s, _ in sets}
    DATA["fig3_group"] = GROUP
    fig, ax = plt.subplots(figsize=(8, 5.2), facecolor=SURF)
    h = 0.26
    for j, (n, s, col) in enumerate(sets):
        ys = [i + (j - 1) * (h + 0.02) for i in range(len(ORDER3))]
        bars = ax.barh(ys, [s.get(c, 0) for c in ORDER3], h, color=col, label=n)
        for b in bars:
            if b.get_width():
                ax.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, str(int(b.get_width())), va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(ORDER3))); ax.set_yticklabels([f"{c}\n({GROUP[c]})" for c in ORDER3], fontsize=8); ax.invert_yaxis()
    style(ax, "LineVue defects are outdoor aging: mold is a top-2 class",
          "boxes per class · class list v1.5 (old labels mapped) · shadow = not a defect")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "fig3_class_mix.png", dpi=200); plt.close(fig)


def fig4():
    """Human label coverage by purpose (image_purpose.json) vs all clean images."""
    d = json.loads((LAB / "image_purpose.json").read_text(encoding="utf-8"))
    total = len(e41.manifest())
    name = {"nhan_train+anh_mau": "Train labels + example images", "thuoc_dev": "Dev answer key (gold_dev)",
            "thuoc_doc_lap": "Blind answer key (GT3)", "kho_binh_thuong+anh_am": "Clean: normal bank + negatives",
            "anh_am": "Clean: negatives", "do_bao_nham_gold": "Clean: false-alarm check", "hieu_chinh": "Clean: calibration",
            "loai_tam": "Unsure (excluded)"}
    items = sorted(((name.get(k, k), v) for k, v in d["dem"].items() if v), key=lambda x: -x[1])
    DATA["fig4"] = {"total_images": total, "reviewed": d["n"], "by_purpose": dict(items)}
    fig, ax = plt.subplots(figsize=(8, 3.2), facecolor=SURF)
    bars = ax.barh([a for a, _ in items], [b for _, b in items], 0.55, color=C1)
    for b in bars:
        ax.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, str(int(b.get_width())), va="center", fontsize=8, color=INK)
    ax.invert_yaxis()
    style(ax, f"Only {d['n']} of {total:,} images ({d['n'] / total:.0%}) reviewed by a person",
          "reviewed images by purpose (each image has exactly one purpose)")
    fig.tight_layout(); fig.savefig(FIG / "fig4_label_coverage.png", dpi=200); plt.close(fig)


def fig5():
    """Example crops of the new / changed classes from the rare-class batch (largest box per class)."""
    mf = e41.manifest()
    lab = json.loads((LAB / "m0_rare_labels.json").read_text(encoding="utf-8"))["labels"]
    from PIL import ImageFont
    want = ["mold", "deposit", "discoloration", "welded_strand", "shadow"]
    allb = {c: [] for c in want}
    for img, boxes in lab.items():
        for b in boxes:
            c = norm(b["lop"])
            if c in want:
                allb[c].append((b["bbox"][2] * b["bbox"][3], img, b["bbox"]))
    fit = lambda b: b[2][2] <= 380 and b[2][3] <= 540                      # noqa: E731 — vua cua so 420 x 588 px goc
    best = {c: max([b for b in v if fit(b)] or v) for c, v in allb.items() if v}   # box lon nhat vua cua so — chon tu dong theo luat, khong chon tay
    W, H, pad = 300, 420, 44
    sheet = Image.new("RGB", (W * len(want), H + pad), SURF)
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        font = ImageFont.load_default()
    for k, c in enumerate(want):
        if c not in best:
            continue
        _, img, (x, y, w, h) = best[c]
        im = Image.open(ROOT / e41.C["data"]["root"] / mf[img]["path"]).convert("RGB")
        cx, cy = x + w / 2, y + h / 2
        ww = max(W * 1.4, w * 1.3); hh = ww * H / W                   # cua so co dinh quanh box (~1:1,4 do phan giai goc), khong phong qua to
        cx = min(max(cx, ww / 2), im.width - ww / 2); cy = min(max(cy, hh / 2), im.height - hh / 2)
        box = (cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)
        crop = im.crop(box)
        sc = (W / crop.width, H / crop.height)
        crop = crop.resize((W, H))
        d2 = ImageDraw.Draw(crop)
        d2.rectangle([(x - box[0]) * sc[0], (y - box[1]) * sc[1], (x + w - box[0]) * sc[0], (y + h - box[1]) * sc[1]], outline=C2, width=3)
        sheet.paste(crop, (k * W, pad))
        dr.text((k * W + 10, 8), c, fill=INK, font=font)
    sheet.save(FIG / "fig5_class_examples.png")
    DATA["fig5"] = {c: best[c][1] for c in best}


def _font(n):
    from PIL import ImageFont
    try:
        return ImageFont.truetype("arial.ttf", n)
    except OSError:
        return ImageFont.load_default()


def _panel(crops, labels, title, out, h=420):
    """ghep cac vung cat tu hinh EXP co san (da sinh bang code) + nhan tieng Anh."""
    ims = [c.resize((int(c.width * h / c.height), h)) for c in crops]
    W = sum(i.width for i in ims) + 12 * (len(ims) - 1)
    sheet = Image.new("RGB", (W, h + 90), SURF)
    d = ImageDraw.Draw(sheet)
    d.text((6, 6), title, fill=INK, font=_font(26))
    x = 0
    for im, lb in zip(ims, labels):
        d.text((x + 4, 48), lb, fill=INK2, font=_font(20))
        sheet.paste(im, (x, 86)); x += im.width + 12
    sheet.save(FIG / out)


def fig6():
    """Earlier good result 1 — GPT input: full frame vs cable strip x2 (EXP-038 figs/l1_vs_l2_input.jpg, cat bo chu tieng Viet)."""
    im = Image.open(ROOT / "experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/figs/l1_vs_l2_input.jpg").convert("RGB")
    _panel([im.crop((0, 92, 1600, 990)), im.crop((1640, 92, 1929, 990))],
           ["Before: full frame (red = cable strip)", "After: strip x2"],
           "Cable strip x2: GPT finds 2x more defects", "fig6_gpt_strip.png")


def fig7():
    """Earlier good result 2 — box beats point; GPT box beats Qwen (EXP-037 figs/l50_gpt_vs_qwen.jpg, hang 3, cat bo chu)."""
    im = Image.open(ROOT / "experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/figs/l50_gpt_vs_qwen.jpg").convert("RGB")
    y0, y1 = 684, 950
    _panel([im.crop((0, y0, 480, y1)), im.crop((480, y0, 960, y1)), im.crop((960, y0, 1440, y1))],
           ["Local Qwen 4B: box = whole cable", "GPT box -> SAM 3: mask on the marks", "GPT point -> SAM 3: whole cable"],
           "Ask for boxes, not points: a box keeps SAM 3 on the defect (purple = mask)", "fig7_box_vs_point.png", h=380)


def fig8():
    """Earlier good result 3 — local region proposal (anomaly maps) vs blind human boxes (EXP-046 figs/t39_maps.png, cot 1-2)."""
    im = Image.open(ROOT / "experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/figs/t39_maps.png").convert("RGB")
    rows = {"Human boxes (blind)": (79, 282), "S4 PatchCore map": (549, 751), "S5 AnomalyCLIP map": (784, 986)}
    cols = [(58, 685), (783, 1401)]
    tiles = []
    for (x0, x1) in cols:
        col = Image.new("RGB", (x1 - x0, sum(b - a for a, b in rows.values()) + 2 * 30), SURF)
        d = ImageDraw.Draw(col); y = 0
        for lb, (a, b) in rows.items():
            col.paste(im.crop((x0, a, x1, b)), (0, y + 28)); d.text((4, y + 2), lb, fill=INK2, font=_font(20)); y += b - a + 30
        tiles.append(col)
    _panel(tiles, ["Image 1", "Image 2"],
           "Local region proposal (no API cost): red = top-scoring cable cells, green = human boxes", "fig8_region_proposal.png", h=700)


def fig9():
    """Journey -> plan: what each component achieved alone, and why we now test the whole chain (so lieu V0 tu RPT-028 §2-§4)."""
    steps = [("Find region", "GPT strip x2:\nF1 0.44 (dev)\nLocal maps S4+S5:\nF1 0.40-0.42 (dev)\nfree of API cost", C1),
             ("Mask (SAM 3)", "From a GPT box:\nmIoU 0.425\nvs 0.483 from\nan expert box\n(Hydro)", C1),
             ("OBB", "Derived from\nthe mask\nnot yet measured\non LineVue", GRID),
             ("Class name", "GPT / Qwen:\ncannot name\nExample images\n(Hydro): top-3 0.82", C3),
             ("Own detector", "RF-DETR, Hydro\nexpert labels:\nF1 0.64-0.66\n(GPT 0.69)\nLineVue 41 img: R 0.09", C3)]
    fig, ax = plt.subplots(figsize=(10, 3.4), facecolor=SURF); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 3.4)
    for k, (h, t, col) in enumerate(steps):
        x = 0.1 + k * 2
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x, 1.0), 1.75, 1.6, boxstyle="round,pad=0.04", fc=SURF, ec=col, lw=2.2))
        ax.text(x + 0.875, 2.38, h, ha="center", fontsize=10, fontweight="bold", color=INK)
        ax.text(x + 0.875, 1.55, t, ha="center", va="center", fontsize=7.4, color=INK2, linespacing=1.3)
        if k < len(steps) - 1:
            ax.annotate("", xy=(x + 1.95, 1.8), xytext=(x + 1.8, 1.8), arrowprops=dict(arrowstyle="->", color=INK2))
    ax.text(0.1, 3.15, "Each step worked on its own — but never chained on one independent LineVue answer key", fontsize=11, fontweight="bold", color=INK)
    ax.text(0.1, 0.45, "Today's plan (FID-018 / EXP-053): run ONE full Stage 0 round — region -> SAM 3 -> OBB -> name -> score — on the frozen "
                       "blind key GT3,\nthen a timed pilot (30 images) to decide box 5 'good enough' by annotator time saved.", fontsize=8.5, color=INK)
    fig.tight_layout(); fig.savefig(FIG / "fig9_journey_to_plan.png", dpi=200); plt.close(fig)
    DATA["fig9"] = {h: t.replace("\n", " ") for h, t, _ in steps}


# Ke hoach Stage 0 -> Stage 2 theo FID-018 v1.1 §3.0 / §3.3 — trang thai doc tu ho so (PROJECT_STATUS #1704–#1754); "estimate" = V3
PLAN = [
    ("done", "Class card + class list locked", "v1.0 → v1.5 (decisions 121–127)", "Claude + Andy", "24–25 Oct"),
    ("done", "Blind answer key GT3 fixed for new classes", "v1.2 (138 boxes) → v1.3 (262 boxes), frozen, all changes logged", "Andy", "24–25 Oct"),
    ("done", "Rare-class training labels", "60 images / 459 boxes; register 200 images (112 train)", "Andy", "25 Oct"),
    ("next", "Naming test: example images old vs old + 60", "on GT3 v1.3 boxes, kNN + logistic, no API cost", "Claude", "minutes GPU (estimate)"),
    ("next", "EXP-053: one full Stage 0 round on GT3 v1.3", "Qwen baseline · GPT P0 / P1 · local maps · union → SAM 3 → OBB → name → score", "Claude (Andy approves)", "~0.6 USD, <1 h GPU (estimate)"),
    ("next", "Andy marks masks / OBBs ok / not ok", "from EXP-053 drafts", "Andy", "20–30 min (estimate)"),
    ("later", "Box 5 early signal", "PILOT_WITH_DRAFTS / PILOT_MANUAL / TECH_INCONCLUSIVE", "Claude", "after EXP-053"),
    ("later", "Timed pilot M0 (30 images, 6 tasks)", "minutes per finished image, drafts vs manual", "Andy", "1–1.5 h (estimate)"),
    ("later", "More Stage 1 batches → label audit → RF-DETR Stage 2", "until a detector stops improving; own evaluation plan", "Andy + Claude", "weeks (estimate)"),
    ("open", "Questions to James / customer", "classes (mold, shadow, discoloration, loosened strands) · box rule · folders", "Andy", "this meeting"),
]


def fig10():
    """Plan status — xong / tiep / sau / cho tra loi (status palette + nhan chu, khong chi mau)."""
    col = {"done": "#0ca30c", "next": "#fab219", "later": "#b9b8b2", "open": "#ec835a"}
    lab = {"done": "✓ done", "next": "▶ next", "later": "… later", "open": "? open"}
    fig, ax = plt.subplots(figsize=(8, 4.2), facecolor=SURF)
    for i, (st, step, *_r) in enumerate(PLAN):
        ax.barh(i, 1, color=col[st], height=0.62)
        ax.text(0.03, i, lab[st], va="center", fontsize=8, color=INK, fontweight="bold")
        ax.text(1.06, i, step, va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0, 5.2); ax.set_ylim(len(PLAN) - 0.5, -0.5); ax.axis("off")
    ax.set_title("Plan: 3 steps done this week — next is one full Stage 0 round (EXP-053)", loc="left", fontsize=11, color=INK, fontweight="bold")
    fig.tight_layout(); fig.savefig(FIG / "fig10_plan_status.png", dpi=200); plt.close(fig)
    DATA["plan"] = [dict(zip(("status", "step", "detail", "who", "effort"), p)) for p in PLAN]


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9, fig10):
        f()
    (FIG / "fig_data.json").write_text(json.dumps(DATA, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(DATA, ensure_ascii=False))
