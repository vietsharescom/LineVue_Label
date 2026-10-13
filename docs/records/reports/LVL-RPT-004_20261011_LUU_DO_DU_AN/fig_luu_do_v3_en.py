"""LVL-RPT-004 — project flowchart v3, ENGLISH version (Andy #295, for James). Same layout and numbers as fig_luu_do_v3.py
(Vietnamese); status updated 2026-10-12: EXP-003 run 2 approved (#277), EXP-004 (points) running.
Run: python fig_luu_do_v3_en.py figs/luu_do_v3_en.png"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]

C = {
    "vlm": ("#FFF4C2", "#C9A400"),
    "seg": ("#DCEBFA", "#3B78C2"),
    "ppl": ("#FCE3D3", "#D9752B"),
    "trn": ("#DDF1D9", "#3E9A3A"),
    "dec": ("#FFFFFF", "#555555"),
    "neu": ("#EFEFEF", "#777777"),
    "v3": ("#FFFFFF", "#999999"),
    "dat": ("#EEE5F8", "#7B4BB0"),
}
DATA = "#7B4BB0"
TAG = "#0B6E6E"
RED = "#C0392B"
W, H = 18, 10

fig, ax = plt.subplots(figsize=(15, 17.4))
ax.set_xlim(0, 141)
ax.set_ylim(-23, 143)
ax.axis("off")


def lane(y0, y1, title, color, ec="#BBBBBB"):
    ax.add_patch(FancyBboxPatch((0.5, y0), 140, y1 - y0, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=color, ec=ec, lw=1, zorder=0))
    ax.text(1.8, y1 - 1.4, title, fontsize=10, fontweight="bold", va="top", ha="left", color="#333333")


def box(x, y, title, sub, kind, w=W, h=H, dashed=False, rounded=False, tsize=8.0, ssize=6.9):
    fc, ec = C[kind]
    style = "round,pad=0,rounding_size=2.5" if rounded else "round,pad=0,rounding_size=0.8"
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=style, fc=fc, ec=ec,
                                lw=1.6, ls="--" if dashed else "-", zorder=2))
    ax.text(x, y + h / 2 - 1.3, title, fontsize=tsize, fontweight="bold", ha="center", va="top", zorder=3)
    ax.text(x, y - 1.0, sub, fontsize=ssize, ha="center", va="center", zorder=3, linespacing=1.12)


def tag(x, y, text, color=TAG):
    ax.text(x, y, text, fontsize=6.6, ha="center", va="top", color=color, zorder=4, fontweight="bold",
            bbox=dict(fc="white", ec=color, lw=0.6, pad=0.25, boxstyle="round,pad=0.25"))


def arrow(p, q, label=None, lpos=None, color="#444444", dashed=False, rad=0.0, lw=1.3, size=7.0, dotted=False):
    ax.annotate("", xy=q, xytext=p, zorder=1.5,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=":" if dotted else ("--" if dashed else "-"),
                                shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))
    if label:
        x, y = lpos if lpos else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.2)
        ax.text(x, y, label, fontsize=size, ha="center", va="center", color=color, zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.3))


def path(points, label=None, lpos=None, color="#444444", dashed=False, lw=1.3, dotted=False):
    xs, ys = zip(*points)
    ax.plot(xs, ys, color=color, lw=lw, ls=":" if dotted else ("--" if dashed else "-"), zorder=1.5)
    arrow(points[-2], points[-1], color=color, dashed=dashed, lw=lw, dotted=dotted)
    if label:
        ax.text(lpos[0], lpos[1], label, fontsize=7.0, ha="center", va="center", color=color, zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.3))


# ---------- lanes ----------
lane(117, 142.5, "D · INPUT DATA — LVL design (not on the slides)", "#F8F4FC", ec=DATA)
lane(84, 115.5, "A · COLD START — per class, per project, runs once (slide 1)", "#FAFAFA")
lane(50, 82.5, "B · STAGE 1 — no pre-label model yet (slide 2, top)", "#FFFBEF")
lane(15.5, 48.5, "C · STAGE 2 — project's own pre-label model (slide 2, bottom)", "#F3F8FD")
lane(-19.5, 14, "E · PHASE 1 (slide 3) + MODELS TESTED IN PARALLEL at boxes 3 / 4 / 12–13", "#FFFFFF")

# ---------- D data ----------
yD = 127
box(9, yD, "Real LineVue", "NO data yet\n(OPN-01)\nPhase 1 ~50 images\n→ own project", "dat", w=16, h=14)
box(29, yD, "Hydro · LVL-DS-001", "ORIGINAL CableInspect-AD\nCC BY-NC-SA · 4,798 frames\n7 original classes · 193 defects\nexpert labels available\n(Auto_Label trained on 7 cls)\nINDEPENDENT — only into box 0",
    "dat", w=19.5, h=14, ssize=6.1)
box(51, yD, "② GOLD = VALIDATION", "15 % · OFFICIAL → scores box 5 / 16\nhydro_sim: VAL v3 496 frames\n→ gold v1 289 frames · 494 boxes\n(locked) · EXP-002 / 004 + tier (b)\n(old G-579: calibration)\nSCORING only, NEVER trained on",
    "dat", w=20, h=14, ssize=5.8)
box(91, yD, "① TRAIN", "70 % · OFFICIAL → Stage 1 / 2 (boxes 7–12)\nhydro_sim: TRAIN v3 3,296 frames\nexperiments: dev 20 → box 3 / box 4\n454 frames with mask → 379 masks\n→ box 4 tier (a) · Stage 2 sim (CT-009)", "dat", w=23, h=14, ssize=5.8)
box(115, yD, "③ TEST (holdout)", "15 % · hydro_sim: TEST v3\n657 frames (32 defects)\nLOCKED, unopened\nINDEPENDENT EXAM: not in box 5\nonly when WHOLE pipeline runs\nofficially → P1-3 · once / release",
    "dat", w=19, h=14, ssize=5.8)
ax.plot([17, 17, 39.9, 39.9, 115], [105.2, 107.2, 107.2, 136.2, 136.2], color=DATA, lw=1.6, zorder=1.5)
for _x in (51, 91, 115):
    arrow((_x, 136.2), (_x, 134), color=DATA, lw=1.6)
ax.text(73, 137.7, "3 PROJECT SETS, NEVER MIXED · box 0 splits TRAIN / VAL / TEST = 70 / 15 / 15 (by physical defect of each class defined in box 1) · FID-009 · "
        "hydro_sim v3 = 3,296 / 496 / 657 frames (buffer 349)", fontsize=7.0, color=RED, ha="center", fontweight="bold")
box(133, yD, "Rules", "• 1 client = 1 project\n• 3 sets never mixed\n• gold / test read\n  only by FID-005\n• GPT only on\n  public data", "v3",
    w=14, h=14, ssize=6.0, tsize=7.2)

ax.text(15, 118.2, "EVERY DATASET ENTERS AT BOX 0", fontsize=7.0, color=RED, fontweight="bold", ha="center", zorder=4,
        bbox=dict(fc="white", ec=RED, lw=0.7, pad=0.25, boxstyle="round,pad=0.25"))
arrow((9, 120), (9, 105.2), "project\nlinevue_<client>", (9, 109.6), color=DATA)
arrow((25, 120), (14, 105.2), "hydro_sim project\n(separate)", (23.5, 109.4), color=DATA)
arrow((48, 120), (50, 105.2), "gold labels (EXP)", (44.5, 111.5), color=DATA, dotted=True)
arrow((57, 120), (67, 105.8), "images (EXP)", (64.5, 113.5), color=DATA, dotted=True)
arrow((84, 120), (75, 105.8), "① dev 20 (EXP)", (77.0, 112.4), color=DATA, dotted=True)
arrow((93, 120), (91, 105.2), "① 379 masks (EXP)", (97.5, 112.5), color=DATA, dotted=True)

# ---------- A cold start ----------
yA = 100
box(11, yA, "0 · New project", "1 client = 1 project\nsplit TRAIN / VAL / TEST\n70 / 15 / 15 by class\n→ test plan", "neu",
    w=16, rounded=True, ssize=6.3)
box(31, yA, "1 · Define class", "type · anchors · prompts\n(defined by a person)", "ppl")
box(51, yA, "2 · Build gold set", "people label a small set\nNEVER trained on", "ppl")
box(71, yA, "3 · VLM finds items", "boxes or points\nQwen locally · GPT only\nif data is public", "vlm", h=11)
box(91, yA, "4 · SAM 3 makes masks", "box / point → mask\n→ OBB (required)", "seg")
box(110.5, yA, "5 · Good enough?", "score drafts (3+4)\non the GOLD SET", "dec", w=16, dashed=True)
box(130.5, 106, "6.1 · YES · drafts", "Stage 1: VLM+SAM 3 drafts\npeople check + fix", "ppl", w=18.5, h=8, tsize=7.0, ssize=6.3)
box(130.5, 93, "6.2 · NO · people label", "Stage 1 labels from scratch\nin CVAT", "ppl", w=18.5, h=8, tsize=7.0)
for a, b in [(19, 22), (40, 42), (60, 62), (80, 82), (100, 102.5)]:
    arrow((a, yA), (b, yA))
arrow((118.5, 102), (121.2, 105), "YES", (119.6, 106.2))
arrow((118.5, 98), (121.2, 94), "NO", (119.6, 94))
tag(11, 94.2, "FID-002 ✓ · FID-009 ✓ (v3)")
tag(31, 94.2, "FID-002 v1.1 ✓")
tag(51, 94.6, "FID-003 ✓ · gold v1")
tag(71, 93.7, "FID-001 ✓ · EXP-001/002/004\nbox F1 2B 33.3 · 4B 30.5")
tag(91, 94.2, "FID-004 ✓ · EXP-003 R1 ✓")
tag(91, 91.4, "run 2 approved, queued", color="#7B4BB0")
tag(110.5, 94.2, "FID-005 ✓ · awaits EXP-003")
ax.text(132, 113.0, "hydro_sim mainly in\nboxes 0 → 5 (cold start)", fontsize=6.8, ha="center", va="center",
        color=DATA, fontweight="bold", zorder=4, bbox=dict(fc="#F8F4FC", ec=DATA, lw=0.8, pad=0.4, boxstyle="round,pad=0.4"))
ax.text(24.0, 90.6, "⚠ NO gold (not GOLD_READY) → boxes 5 / 16 cannot be scored\n→ no YES; the class takes the NO branch (people label from scratch)",
        fontsize=6.2, ha="center", va="center", color=RED, fontweight="bold", zorder=4,
        bbox=dict(fc="white", ec=RED, lw=0.7, pad=0.3, boxstyle="round,pad=0.3"))
GOLD = "#B8860B"
ax.plot([51, 51, 110.5], [92.6, 88.9, 88.9], color=GOLD, lw=1.6, ls="--", zorder=1.6)
arrow((110.5, 88.9), (110.5, 92.6), color=GOLD, lw=1.6, dashed=True)
ax.text(86, 87.6, "GOLD for SCORING only: box 2 → box 5 (and 16) · read only by FID-005 · no training / prompt selection", fontsize=6.6,
        ha="center", va="center", color=GOLD, fontweight="bold", zorder=4, bbox=dict(fc="#FAFAFA", ec="none", pad=0.3))
ax.text(60, 86.0, "The gold set scores EVERY model, now and later — used at box 5 and box 16.   Classes join the loop at different times.",
        fontsize=7.0, ha="center", style="italic", color="#555555")
path([(131, 89), (131, 85.6), (12, 85.6), (12, 74.5)])
ax.plot([139.75, 140.3, 140.3, 131], [106, 106, 85.6, 85.6], color="#444444", lw=1.3, zorder=1.5)
ax.text(75, 84.6, "enter the labeling loop — Stage 1", fontsize=7.0, ha="center", color="#444444",
        bbox=dict(fc="#FFFBEF", ec="none", pad=0.3))

# ---------- B stage 1 ----------
yB = 68
box(12, yB, "7 · Next batch", "new batch of\nclient images", "neu", w=15, rounded=True)
box(34, yB, "8 · VLM finds items", "Qwen locally\nGPT if public", "vlm")
box(56, yB, "9 · SAM 3 masks", "box → mask → OBB", "seg")
box(79, yB, "10 · People verify", "fix drafts in CVAT\nlabels are saved", "ppl")
box(103, yB, "11 · Enough labels\nto train?", "\nflexible threshold / class\ne.g. ≥ 50 images + ≥ N units\nmet → auto-train (box 12)", "dec", w=18, h=11, dashed=True)
for a, b in [(19.5, 25.5), (42.5, 47.5), (64.5, 70.5), (87.5, 94)]:
    arrow((a, yB), (b, yB))
path([(103, 62.5), (103, 55.5), (12, 55.5), (12, 63)], "NO — next batch, repeat Stage 1", (57, 55.5))
path([(12, 73), (12, 77.6), (79, 77.6), (79, 73)], "if cold start = NO: skip VLM + SAM 3, people label from scratch",
     (45.5, 77.6), color="#D9752B", dashed=True)
box(127, yB, "Approved label store", "every human-corrected label\n(gold set kept separate)", "neu", w=19, h=10)
ax.annotate("", xy=(117.5, 72.5), xytext=(79, 73), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=-0.25"))
ax.text(98.5, 77.8, "save labels", fontsize=6.6, color="#888888", ha="center")
tag(34, 62.2, "model bank of box 3")
tag(56, 62.2, "reuses FID-004")
tag(79, 62.2, "FID-006 not written")
tag(79, 59.4, "automation before people: MAIN / SUGGEST ·\ndisagreement flag · priority queue · quick confirm", color="#7B4BB0")
ax.text(45, 74.8, "◀ AUTO-LABEL Stage 1: automatic drafts box 8 (find items) + box 9 (mask) → box 10 people confirm ▶", fontsize=7.0,
        ha="center", color="#1F3A5F", fontweight="bold", zorder=4, bbox=dict(fc="#FFFBEF", ec="none", pad=0.2))

# ---------- C stage 2 ----------
yC = 32
path([(112, yB), (115, yB), (115, 43), (110, 43), (110, 37.5)], "YES", (117.3, 54))
box(110, yC, "12 · Train model v1", "on ALL approved labels\n(gold set not used)", "trn", w=19)
box(86, yC, "13 · Model drafts", "pre-label model:\nbox + mask", "seg")
box(62, yC, "14 · People verify", "fix drafts in CVAT\nlabels are saved", "ppl")
box(38, yC, "15 · Retrain due?", "N new labels since\nlast training (OPN-03)", "dec", w=16, dashed=True)
box(14, yC, "16 · YES · Retrain", "KEEP only if better\non the GOLD SET", "trn", w=18)
for a, b in [(100.5, 94.5), (77.5, 70.5), (53.5, 46), (30, 23)]:
    arrow((a, yC), (b, yC))
ax.text(26.5, yC + 1.6, "YES", fontsize=7.0, ha="center", color="#444444")
path([(38, 27), (38, 20.5), (86, 20.5), (86, 27)], "NO — next batch, repeat Stage 2", (62, 20.5))
path([(14, 37), (14, 44), (86, 44), (86, 37)], "current model (new if better, old otherwise) drafts the next batch",
     (50, 44))
ax.annotate("", xy=(110, 37), xytext=(122, 63), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=0.2"))
ax.text(124.5, 50.5, "training data", fontsize=6.6, color="#888888", ha="center")
tag(110, 26.2, "FID-007 not written · pretrain: only\npublic weights (declared at box 0)")
tag(14, 26.2, "scored on GOLD box 2 · FID-005", color="#B8860B")
ax.text(62, 39.6, "◀ AUTO-LABEL Stage 2: box 13 own model drafts → box 14 people", fontsize=7.0, ha="center",
        color="#1F3A5F", fontweight="bold", zorder=4, bbox=dict(fc="#F3F8FD", ec="none", pad=0.2))
box(131, 32, "① Stage 2 simulation", "Hydro TRAIN v3 (lane D)\n→ 'how many labels\nare enough?' · CT-009\nnot done · internal only", "dat",
    w=17, h=12, dashed=True, ssize=6.2, tsize=7.4)
arrow((122.5, 32), (119.5, 32), color=DATA, dashed=True)
ax.text(70, 17.6, "✗ Hydro / weights trained on Hydro are NOT used to pretrain LineVue models at boxes 12 / 16 "
        "(slide 1 'Client data is never pooled' + licence CC BY-NC-SA) — pretrain only on public weights",
        fontsize=6.9, ha="center", color=RED, fontweight="bold")

# ---------- E phase 1 (slide 3) + model bank ----------
yE = 5
box(16, yE, "P1-1 · GPT test", "~50 LineVue images, eyeball check\n(SRS-P1-001) · waits for LineVue\ndata + only if public",
    "vlm", w=29, h=9, ssize=6.3)
box(70.5, yE, "CURRENT TEST ORDER (hydro_sim)", "✓ box 0: split v3 · ✓ box 2: gold v1 (289 frames) · ✓ box 3: EXP-001 (2B 30.6 vs GPT-6 74.4 on G-579) · EXP-002 (2B 33.3 / 4B 30.5)\n"
    "▶ box 3: EXP-004 points (running) · ✓ box 4: EXP-003 run 1 (SAM 3 1.1 GB · 0.38 s/img · T5 PASS) → ▶ run 2: (a) expert box · (b) Qwen box → mask\n"
    "→ box 5: score mask / box / OBB → E6 Andy decides 'good enough?' · later: SAM 2 / 2.1 · CT-009 · GPT ~50 images once LineVue data exists",
    "v3", w=72, h=9, ssize=5.8, tsize=7.6)
box(125, yE, "P1-3 · Single-user pipeline", "connect boxes 0–16 via ProjectStore\n(FID-008 not written) · OFFICIAL RUN\n→ ③ TEST holdout · once / release, logged",
    "ppl", w=29, h=9, ssize=6.0)
yM = -10
box(24, yM, "Box 3 / 8 · item finders (parallel)", "✓ Qwen3-VL 2B / 4B (merged F1 33.3 / 30.5 — many extra boxes)\n▶ Qwen3-VL points (EXP-004)\n■ GPT-6 74.4 · RF-DETR 80.5 · YOLO 78.3 (G-579, reference)\n"
    "○ GPT (public data only) · GDINO · OWLv2\n○ anchors (example images) · RF-DETR / YOLO K-shot", "vlm", w=45, h=12, ssize=5.9, tsize=7.6)
box(70.5, yM, "Box 4 / 9 · mask models (parallel)", "▶ SAM 3 (run 1 ✓ · run 2 queued)\n○ SAM 2 / 2.1 · HQ-SAM (comparison, decision 22)\n"
    "○ RF-DETR-Seg · Mask2Former (once mask labels exist)\ndisagreement between models → flag for reviewer", "seg", w=45, h=12, ssize=6.3, tsize=7.6)
box(117, yM, "Box 12–13 · pre-label model (AUTO-LABEL Stage 2)", "○ box: RF-DETR / YOLO · mask: RF-DETR-Seg / Mask2Former\n"
    "(as in Auto_Label: RF-DETR → mask) · public pretrain\nauto-train when threshold met · keep if better on gold",
    "trn", w=45, h=12, ssize=6.2, tsize=7.2)
ax.text(70.5, -18.2, "▶ being tested    ■ existing reference (stored Auto_Label predictions, rescored with the same scorer)    ○ planned in parallel — every model writes "
        "the same draft file, scored on the same gold, chosen per class / domain", fontsize=6.8, ha="center", color="#333333")
ax.text(70.5, -21.6, "Slide colours: yellow = VLM · blue = segmentation / model drafts · orange = people · green = training · "
        "dashed = decision · grey = outside slides · PURPLE = data (LVL design): solid line = official · DOTTED (EXP) = used for experiments · "
        "teal frame = FID / status", fontsize=6.9, ha="center", color="#444444")
path([(124.6, 120), (124.6, 118.4), (140.9, 118.4), (140.9, 12.0), (134.0, 12.0), (134.0, 9.5)], color=DATA, lw=1.4)
ax.text(119.5, 12.0, "③ TEST — only when the WHOLE pipeline runs officially", fontsize=6.4, color=DATA, ha="center", va="center",
        fontweight="bold", zorder=4, bbox=dict(fc="white", ec=DATA, lw=0.6, pad=0.3, boxstyle="round,pad=0.3"))
# new client batch: through box 0 (FID-009 step A, old images keep their set) -> TRAIN part into box 7 (Andy #301)
path([(3.0, 100), (1.6, 100), (1.6, 68), (4.5, 68)], color=DATA, lw=1.4, dashed=True)
ax.text(2.6, 90.5, "new batch → box 0 split\n(FID-009 A) → TRAIN → box 7", fontsize=5.4, color=DATA, rotation=90, ha="center", va="center",
        fontweight="bold", zorder=4, bbox=dict(fc="white", ec="none", pad=0.2))
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
