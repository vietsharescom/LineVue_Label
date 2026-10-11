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
}
W, H = 18, 10

fig, ax = plt.subplots(figsize=(15, 10.6))
ax.set_xlim(0, 141)
ax.set_ylim(0, 100)
ax.axis("off")


def lane(y0, y1, title, color):
    ax.add_patch(FancyBboxPatch((0.5, y0), 140, y1 - y0, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=color, ec="#BBBBBB", lw=1, zorder=0))
    ax.text(1.8, y1 - 1.6, title, fontsize=10.5, fontweight="bold", va="top", ha="left", color="#333333")


def box(x, y, title, sub, kind, w=W, h=H, dashed=False, rounded=False):
    fc, ec = C[kind]
    style = "round,pad=0,rounding_size=2.5" if rounded else "round,pad=0,rounding_size=0.8"
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=style, fc=fc, ec=ec,
                                lw=1.6, ls="--" if dashed else "-", zorder=2))
    ax.text(x, y + h / 2 - 1.6, title, fontsize=8.2, fontweight="bold", ha="center", va="top", zorder=3)
    ax.text(x, y - 0.9, sub, fontsize=7.2, ha="center", va="center", zorder=3, linespacing=1.15)


def arrow(p, q, label=None, lpos=None, color="#444444", dashed=False, rad=0.0):
    ax.annotate("", xy=q, xytext=p, zorder=1.5,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3, ls="--" if dashed else "-",
                                shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))
    if label:
        x, y = lpos if lpos else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.2)
        ax.text(x, y, label, fontsize=7.2, ha="center", va="center", color=color, zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.4))


def path(points, label=None, lpos=None, color="#444444", dashed=False):
    xs, ys = zip(*points[:-1])
    ax.plot(xs + (points[-1][0],), ys + (points[-1][1],), color=color, lw=1.3,
            ls="--" if dashed else "-", zorder=1.5)
    arrow(points[-2], points[-1], color=color, dashed=dashed)
    if label:
        ax.text(lpos[0], lpos[1], label, fontsize=7.2, ha="center", va="center", color=color, zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.4))


# ---------- lanes ----------
lane(69, 99, "A · COLD START — once per class, per project (slide 1)", "#FAFAFA")
lane(37, 67.5, "B · STAGE 1 — no pre-label model yet (slide 2, top)", "#FFFBEF")
lane(1, 35.5, "C · STAGE 2 — project's own pre-label model (slide 2, bottom)", "#F3F8FD")

# ---------- A cold start ----------
yA = 84
box(11, yA, "0 · New project", "1 client = 1 project\ndata never pooled", "neu", w=16, rounded=True)
box(31, yA, "1 · Define class", "type · anchors · prompts\n(declared by people)", "ppl")
box(51, yA, "2 · Build gold set", "people label a small set\nNEVER trained on", "ppl")
box(71, yA, "3 · VLM finds items", "boxes or points\nQwen locally · GPT only\nif data is public", "vlm", h=11)
box(91, yA, "4 · SAM 3 makes masks", "box prompt → mask\n→ OBB", "seg")
box(110.5, yA, "5 · Good enough?", "score drafts (3+4)\non the GOLD SET", "dec", w=16, dashed=True)
box(130.5, 90, "YES · VLM+SAM 3 draft", "people check + adjust", "ppl", w=18, h=8)
box(130.5, 77, "NO · People label", "Stage 1 from scratch\nin CVAT", "ppl", w=18, h=8)
for a, b in [(19, 22), (40, 42), (60, 62), (80, 82), (100, 102.5)]:
    arrow((a, yA), (b, yA))
arrow((118.5, 86), (121.4, 89), "YES", (120, 90.2))
arrow((118.5, 82), (121.4, 78), "NO", (120, 78))
ax.text(51, 72.2, "Gold set scores EVERY model, now and later — used at ⑤ and at Retrain (C).   "
        "Classes join the loop at different times.", fontsize=7.4, ha="center", style="italic", color="#555555")

# A -> B : both branches enter Stage 1
path([(131, 73), (131, 69.8), (12, 69.8), (12, 59.5)])
ax.plot([139.5, 140.3, 140.3, 131], [90, 90, 69.8, 69.8], color="#444444", lw=1.3, zorder=1.5)

ax.text(75, 68.7, "go to labeling loop — Stage 1", fontsize=7.2, ha="center", color="#444444",
        bbox=dict(fc="#FFFBEF", ec="none", pad=0.3))

# ---------- B stage 1 ----------
yB = 53
box(12, yB, "Next batch", "new batch of\nclient images", "neu", w=15, rounded=True)
box(34, yB, "VLM finds items", "Qwen local\nGPT if public", "vlm")
box(56, yB, "SAM 3 masks", "box → mask → OBB", "seg")
box(79, yB, "People verify", "fix drafts in CVAT\nlabels saved", "ppl")
box(103, yB, "Enough labels\nto train?", "\ne.g. [ ] images — not set\n(open question OPN-02)", "dec", w=18, h=11, dashed=True)
for a, b in [(19.5, 25.5), (42.5, 47.5), (64.5, 70.5), (87.5, 94)]:
    arrow((a, yB), (b, yB))
path([(103, 47.5), (103, 41), (12, 41), (12, 48)], "NO — next batch, repeat Stage 1", (57, 41))
path([(12, 58), (12, 62.3), (79, 62.3), (79, 58)], "if cold start = NO: skip VLM + SAM 3, people label from scratch",
     (45.5, 62.3), color="#D9752B", dashed=True)
# verified label store
box(127, yB, "Verified label store", "all human-verified labels\n(gold set kept apart)", "neu", w=19, h=10)
ax.annotate("", xy=(117.5, 57.5), xytext=(79, 58), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=-0.25"))
ax.text(98.5, 62.5, "labels saved", fontsize=6.8, color="#888888", ha="center")

# ---------- C stage 2 ----------
yC = 20
arrow((103, 41), (103, 25.5)) if False else None
path([(112, yB), (115, yB), (115, 30), (110, 30), (110, 25.5)], "YES", (117.3, 40))
box(110, yC, "Train model v1", "on ALL verified labels\n(gold set excluded)", "trn", w=19)
box(86, yC, "Model drafts", "pre-label model:\nboxes + masks", "seg")
box(62, yC, "People verify", "fix drafts in CVAT\nlabels saved", "ppl")
box(38, yC, "Retrain due?", "N new labels since\nlast train (OPN-03)", "dec", w=16, dashed=True)
box(14, yC, "YES · Retrain", "KEPT only if better\non the GOLD SET", "trn", w=18)
for a, b in [(100.5, 94.5), (77.5, 70.5), (53.5, 46), (30, 23)]:
    arrow((a, yC), (b, yC))
ax.text(26.5, yC + 1.6, "YES", fontsize=7.2, ha="center", color="#444444")
path([(38, 15), (38, 7.5), (86, 7.5), (86, 15)], "NO — next batch, repeat Stage 2", (62, 7.5))
path([(14, 25), (14, 31), (86, 31), (86, 25)], "current model (new if better, else old) drafts the next batch",
     (50, 31))
ax.annotate("", xy=(110, 25), xytext=(122, 48), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=0.2"))
ax.text(124.5, 37, "training data", fontsize=6.8, color="#888888", ha="center")

# end (V3)
box(130.5, 12, "END (V3 proposal)", "no stop point on slides:\nimages done → hand over\nlabels + project model", "v3",
    w=19, h=11, dashed=True)

# legend
ax.text(70.5, -1.6, "Colours as on the slides: yellow = VLM · blue = segmentation / model drafts · orange = people · "
        "green = training · dashed = decision · grey = data / not on slides",
        fontsize=7.6, ha="center", color="#444444")

plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
