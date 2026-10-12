"""LVL-RPT-004 v0.3 — lưu đồ GỌN: luồng 3 slide James (số ô Andy 0–16) + dữ liệu vào ô 0 + gold chỉ chấm + auto-label.
Chi tiết model / FID ở hình riêng (fig_model_song_song.py). Chạy: python fig_luu_do_gon.py figs/luu_do_gon.png"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]
C = {"vlm": ("#FFF4C2", "#C9A400"), "seg": ("#DCEBFA", "#3B78C2"), "ppl": ("#FCE3D3", "#D9752B"),
     "trn": ("#DDF1D9", "#3E9A3A"), "dec": ("#FFFFFF", "#555555"), "neu": ("#EFEFEF", "#777777"),
     "dat": ("#EEE5F8", "#7B4BB0")}
DATA, GOLD, RED, NAVY = "#7B4BB0", "#B8860B", "#C0392B", "#1F3A5F"
W, H = 18, 10

fig, ax = plt.subplots(figsize=(15, 12.6))
ax.set_xlim(0, 141)
ax.set_ylim(0, 120)
ax.axis("off")


def lane(y0, y1, title, color, ec="#BBBBBB"):
    ax.add_patch(FancyBboxPatch((0.5, y0), 140, y1 - y0, boxstyle="round,pad=0,rounding_size=1.2", fc=color, ec=ec, lw=1, zorder=0))
    ax.text(1.8, y1 - 1.5, title, fontsize=10.5, fontweight="bold", va="top", ha="left", color="#333333")


def box(x, y, title, sub, kind, w=W, h=H, dashed=False, rounded=False):
    fc, ec = C[kind]
    style = "round,pad=0,rounding_size=2.5" if rounded else "round,pad=0,rounding_size=0.8"
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=style, fc=fc, ec=ec, lw=1.6, ls="--" if dashed else "-", zorder=2))
    ax.text(x, y + h / 2 - 1.5, title, fontsize=8.4, fontweight="bold", ha="center", va="top", zorder=3)
    ax.text(x, y - 1.0, sub, fontsize=7.2, ha="center", va="center", zorder=3, linespacing=1.15)


def arrow(p, q, label=None, lpos=None, color="#444444", dashed=False, lw=1.3):
    ax.annotate("", xy=q, xytext=p, zorder=1.5, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls="--" if dashed else "-",
                                                                shrinkA=0, shrinkB=0))
    if label:
        x, y = lpos if lpos else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.2)
        ax.text(x, y, label, fontsize=7.2, ha="center", va="center", color=color, zorder=4, bbox=dict(fc="white", ec="none", pad=0.3))


def path(points, label=None, lpos=None, color="#444444", dashed=False, lw=1.3):
    xs, ys = zip(*points)
    ax.plot(xs, ys, color=color, lw=lw, ls="--" if dashed else "-", zorder=1.5)
    arrow(points[-2], points[-1], color=color, dashed=dashed, lw=lw)
    if label:
        ax.text(lpos[0], lpos[1], label, fontsize=7.2, ha="center", va="center", color=color, zorder=4, bbox=dict(fc="white", ec="none", pad=0.3))


# ---------- làn dữ liệu vào ----------
lane(102, 119.5, "DỮ LIỆU VÀO — mọi dataset vào ở ô 0", "#F8F4FC", ec=DATA)
box(16, 109.5, "Dữ liệu khách LineVue", "chỉ biết công ty, ngành\nchưa biết lớp", "dat", w=24, h=10)
box(16 + 27, 109.5, "hydro_sim (khách giả)", "Hydro có nhãn sẵn — để chạy\nthử + đo, không dạy model khách", "dat", w=26, h=10)
box(100, 109.5, "Ô 0 chia NGAY: bể TRAIN ~70 % / bể ĐÁNH GIÁ ~30 %", "theo đơn vị độc lập (không theo ảnh) · không trộn · VAL / TEST tách sau, ở ô 2\n"
    "≥ 2 miền → giữ một miền làm TEST miền mới", "dat", w=62, h=10)
arrow((16, 104.5), (9, 90.8), color=DATA)
arrow((43, 104.5), (14, 90.8), color=DATA)

# ---------- A cold start ----------
lane(69, 100.5, "A · COLD START — mỗi lớp, mỗi dự án, chạy một lần (slide 1)", "#FAFAFA")
yA = 85
box(11, yA, "0 · Dự án mới", "1 khách = 1 dự án\nhồ sơ dữ liệu →\nkế hoạch thử", "neu", w=16, h=11, rounded=True)
box(31, yA, "1 · Define class", "type · anchors · prompts\n(do người khai)", "ppl")
box(51, yA, "2 · Build gold set", "người gán tập nhỏ\nKHÔNG BAO GIỜ train", "ppl")
box(71, yA, "3 · VLM finds items", "box hoặc điểm\nQwen tại chỗ · GPT chỉ\nkhi dữ liệu công khai", "vlm", h=11)
box(91, yA, "4 · SAM 3 makes masks", "box / điểm → mask\n→ OBB", "seg")
box(110.5, yA, "5 · Good enough?", "chấm nháp (3+4)\ntrên GOLD", "dec", w=16, dashed=True)
box(130.5, 91, "6.1 · YES", "nháp VLM + SAM 3\nngười kiểm + sửa", "ppl", w=18, h=8)
box(130.5, 78, "6.2 · NO", "người gán từ đầu\ntrong CVAT", "ppl", w=18, h=8)
for a, b in [(19, 22), (40, 42), (60, 62), (80, 82), (100, 102.5)]:
    arrow((a, yA), (b, yA))
arrow((118.5, 87), (121.4, 90), "YES", (120, 91.2))
arrow((118.5, 83), (121.4, 79), "NO", (120, 79))
ax.plot([51, 51, 110.5], [79.8, 74.6, 74.6], color=GOLD, lw=1.6, ls="--", zorder=1.6)
arrow((110.5, 74.6), (110.5, 79.8), color=GOLD, lw=1.6, dashed=True)
ax.text(80, 74.6, "GOLD (= VALIDATION) chỉ để CHẤM ở ô 5 và ô 16 — không train, không chọn prompt · đề xuất: không có gold thì không được YES",
        fontsize=7.0, ha="center", va="center", color=GOLD, fontweight="bold", zorder=4, bbox=dict(fc="#FAFAFA", ec="none", pad=0.3))
path([(131, 74), (131, 70.6), (12, 70.6), (12, 60.2)])
ax.plot([139.5, 140.3, 140.3, 131], [91, 91, 70.6, 70.6], color="#444444", lw=1.3, zorder=1.5)

# ---------- B stage 1 ----------
lane(37, 68.2, "B · STAGE 1 — chưa có model pre-label (slide 2, trên)", "#FFFBEF")
yB = 52
box(12, yB, "7 · Next batch", "lô ảnh mới\n(chỉ từ bể TRAIN)", "neu", w=15, rounded=True)
box(34, yB, "8 · VLM finds items", "Qwen tại chỗ\nGPT nếu công khai", "vlm")
box(56, yB, "9 · SAM 3 masks", "box → mask → OBB", "seg")
box(79, yB, "10 · People verify", "sửa nháp trong CVAT\nnhãn được lưu", "ppl")
box(103, yB, "11 · Enough labels?", "\nngưỡng linh động / lớp\nđạt → tự train", "dec", w=18, h=11, dashed=True)
box(127, yB, "Kho nhãn đã duyệt", "= TRAIN của dự án\n(gold để riêng)", "neu", w=19, h=10)
for a, b in [(19.5, 25.5), (42.5, 47.5), (64.5, 70.5), (87.5, 94)]:
    arrow((a, yB), (b, yB))
path([(103, 46.5), (103, 40.6), (12, 40.6), (12, 47)], "NO — lô tiếp, lặp Stage 1", (57, 40.6))
ax.annotate("", xy=(117.5, 56.5), xytext=(79, 57), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=-0.25"))
ax.text(45, 61.6, "AUTO-LABEL Stage 1: máy vẽ nháp ở ô 8 + 9 → ô 10 người xác nhận", fontsize=7.4, ha="center", color=NAVY,
        fontweight="bold", bbox=dict(fc="#FFFBEF", ec="none", pad=0.2))

# ---------- C stage 2 ----------
lane(1, 35.5, "C · STAGE 2 — model pre-label riêng của dự án (slide 2, dưới)", "#F3F8FD")
yC = 18
path([(112, yB), (115, yB), (115, 30), (110, 30), (110, 23.5)], "YES", (117.3, 39))
box(110, yC, "12 · Train model v1", "trên mọi nhãn đã duyệt\npretrain chỉ trọng số công khai", "trn", w=20)
box(86, yC, "13 · Model drafts", "pre-label model:\nbox + mask", "seg")
box(62, yC, "14 · People verify", "sửa nháp trong CVAT\nnhãn được lưu", "ppl")
box(38, yC, "15 · Retrain due?", "N nhãn mới từ\nlần train trước", "dec", w=16, dashed=True)
box(14, yC, "16 · YES · Retrain", "chỉ GIỮ nếu tốt hơn\ntrên GOLD", "trn", w=18)
for a, b in [(100, 95), (77, 71), (53, 46), (30, 23)]:
    arrow((a, yC), (b, yC))
path([(38, 13), (38, 6.5), (86, 6.5), (86, 13)], "NO — lô tiếp, lặp Stage 2", (62, 6.5))
path([(14, 23), (14, 29), (86, 29), (86, 23)])
ax.text(62, 25.6, "AUTO-LABEL Stage 2: ô 13 model riêng vẽ nháp → ô 14 người", fontsize=7.4, ha="center", color=NAVY,
        fontweight="bold", bbox=dict(fc="#F3F8FD", ec="none", pad=0.2))
ax.text(70.5, 2.6, "✗ Không dùng Hydro / dữ liệu khách khác làm pretrain cho model giao khách (slide 1 \"never pooled\" + Hydro không cho thương mại)",
        fontsize=7.0, ha="center", color=RED, fontweight="bold")

plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
