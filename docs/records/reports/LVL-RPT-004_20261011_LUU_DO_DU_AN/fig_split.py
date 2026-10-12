"""LVL-RPT-004 v0.2 — 2 hình cho mục chia dữ liệu.
(1) figs/hydro_split_imbalance.png: số lỗi vật lý mỗi lớp ở train / val / test — phép chia Hydro hiện tại vs cân theo lớp
    (số V1: CAL-RPT-022 v1.1 Annex A, lớp trội).
(2) figs/quy_trinh_chia_khach_moi.png: quy trình chia dữ liệu khách LineVue mới (LVL-FID-009 v0.4).
Chạy: python fig_split.py figs"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
SER = {"train": "#2a78d6", "val": "#eb6834", "test": "#1baf7a"}   # đã chạy validate_palette.js (light): PASS, WARN tương phản aqua -> có nhãn số

# ---------- (1) imbalance ----------
classes = ["spaced strand", "deposit", "broken strand", "long scratch", "crushed", "welded strand", "bent strand"]
cur = [(44, 7, 7), (27, 6, 6), (17, 4, 5), (16, 4, 3), (14, 4, 7), (5, 3, 1), (5, 1, 6)]
bal = [(41, 9, 9), (27, 6, 6), (18, 4, 4), (17, 3, 3), (17, 4, 4), (7, 1, 1), (8, 2, 2)]

fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True, facecolor=SURF)
titles = ["Phép chia Hydro đang dùng (v0.2)\n70 / 15 / 15 theo SỐ KHUNG, không cân lớp",
          "Cân theo lớp (CAL-RPT-022 Annex A)\n70 / 15 / 15 theo SỐ LỖI VẬT LÝ trong TỪNG LỚP"]
for ax, data, title in zip(axes, (cur, bal), titles):
    ax.set_facecolor(SURF)
    for i, (tr, va, te) in enumerate(data):
        tot = tr + va + te
        left = 0
        for key, v in (("train", tr), ("val", va), ("test", te)):
            w = v / tot * 100
            ax.barh(i, w - 0.6, left=left + 0.3, height=0.62, color=SER[key], edgecolor="none")
            if v:
                ax.text(left + w / 2, i, str(v), ha="center", va="center", fontsize=8.5,
                        color="white" if key != "test" else INK, fontweight="bold")
            left += w
        ax.text(101.5, i, f"{tot}", va="center", fontsize=8, color=INK2)
    for x in (70, 85):
        ax.axvline(x, color=INK2, lw=0.8, ls=":", zorder=0)
    ax.set_xlim(0, 106)
    ax.set_xticks([0, 70, 85, 100])
    ax.set_xticklabels(["0 %", "70 %", "85 %", "100 %"], fontsize=8, color=INK2)
    ax.set_title(title, fontsize=10, color=INK, loc="left")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0)
axes[0].set_yticks(range(len(classes)))
axes[0].set_yticklabels(classes, fontsize=9, color=INK)
axes[0].invert_yaxis()
axes[0].annotate("bent strand 5 / 1 / 6 —\nmột nửa số lỗi dồn vào test", xy=(55, 6), xytext=(8, 7.25),
                 fontsize=8, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8), annotation_clip=False)
handles = [plt.Rectangle((0, 0), 1, 1, color=SER[k]) for k in ("train", "val", "test")]
fig.legend(handles, ["train", "validation (gold)", "test"], loc="lower center", ncol=3, frameon=False, fontsize=9,
           bbox_to_anchor=(0.5, -0.02))
fig.text(0.995, 0.045, "Ô số = số lỗi vật lý (lớp trội); cột phải = tổng lỗi của lớp. Nguồn: CAL-RPT-022 v1.1 Annex A (V1).",
         ha="right", fontsize=7, color=INK2)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(f"{OUT}/hydro_split_imbalance.png", dpi=200, facecolor=SURF)
plt.close(fig)

# ---------- (2) quy trình chia khách mới ----------
C = {"in": ("#EFEFEF", "#777777"), "a": ("#DCEBFA", "#3B78C2"), "b": ("#FCE3D3", "#D9752B"),
     "tr": ("#DCEBFA", "#2a78d6"), "va": ("#FDE7DC", "#eb6834"), "te": ("#DDF3EA", "#1baf7a"), "dm": ("#EEE5F8", "#7B4BB0")}
fig, ax = plt.subplots(figsize=(13, 6.2), facecolor="white")
ax.set_xlim(0, 130)
ax.set_ylim(0, 62)
ax.axis("off")


def box(x, y, w, h, title, sub, k, dashed=False):
    fc, ec = C[k]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec=ec, lw=1.6,
                                ls="--" if dashed else "-"))
    ax.text(x + w / 2, y + h - 1.3, title, ha="center", va="top", fontsize=8.6, fontweight="bold")
    ax.text(x + w / 2, y + h / 2 - 1.6, sub, ha="center", va="center", fontsize=7.2, linespacing=1.15)


def arr(p, q, lab=None, color="#444444", dashed=False):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3, ls="--" if dashed else "-"))
    if lab:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.3, lab, ha="center", fontsize=7, color=color,
                bbox=dict(fc="white", ec="none", pad=0.2))


box(1, 22, 21, 22, "0 · Khách giao dữ liệu", "chỉ biết: công ty, ngành,\nloại thiết bị\nCHƯA biết lớp nào\n\nxin kèm mỗi ảnh:\n"
    "unit_key · domain_key\nvideo / lượt · thứ tự khung\nngày chụp", "in")
box(27, 37, 25, 18, "A1 · Giữ miền mới?", "≥ 4 miền → giữ nguyên MỘT\nmiền làm TEST miền-mới\n2–3 miền → chỉ khảo sát\nleave-one-domain-out (S6)",
    "dm", dashed=True)
box(27, 10, 25, 22, "A2 · Chia theo ĐƠN VỊ", "không theo ảnh lẻ / video\nnhóm liên thông đi cùng nhau\nhash(salt + unit) → bể\nlô sau không đổi bể cũ\n"
    "đệm 5 khung giữa 2 bể", "a")
box(58, 37, 20, 13, "Bể TRAIN ~70 %", "lô Stage 1 · dev\nnhãn train (ô 12)", "tr")
box(58, 14, 20, 15, "Bể ĐÁNH GIÁ ~30 %", "người gán gold\nCHỈ làm ở đây\n(chưa chia VAL / TEST)", "b")
box(84, 14, 24, 22, "B · Khi có nhãn từng lớp", "phân tầng đa mục tiêu\n½ VAL / ½ TEST theo đơn vị\nMỖI LỚP · lớp hiếm trước\n"
    "TEST ≥ 1 · không tách nhóm\n→ MỤC TIÊU 70 / 15 / 15 theo\n   đơn vị của từng lớp", "b")
box(113, 31, 16, 10, "② VAL = GOLD", "chấm ô 5 / 16\nKHÔNG chọn ngưỡng", "va")
box(113, 14, 16, 12, "③ TEST", "mở kết quả 1 lần\n/ bản model\nđệm độ giống", "te")
box(84, 47, 45, 11, "TEST miền-mới (từ A1)", "mọi ảnh của miền giữ lại · không vào TRAIN / VAL\n"
    "→ trả lời 'dùng được trên thiết bị / tuyến mới không' · báo RIÊNG", "dm", dashed=True)
arr((22, 38), (27, 45))
arr((22, 30), (27, 22))
arr((52, 25), (58, 42), "~70 %")
arr((52, 18), (58, 21), "~30 %")
arr((78, 21), (84, 24))
arr((108, 30), (113, 35))
arr((108, 20), (113, 20))
arr((52, 52.5), (84, 52.5), "miền giữ lại", color="#7B4BB0", dashed=True)
ax.text(65, 4.5, "Lớp hiếm thiếu đơn vị: chỉ chuyển TRAIN → ĐÁNH GIÁ đơn vị CHƯA từng vào lô Stage 1 và trước lượt train đầu; không có → "
        "REPORTABLE_LOW_N, kiểm định chéo theo nhóm CHỈ trên TRAIN.\nKiểm rò bằng code trước mọi lần chấm / train: 1 đơn vị một tập · 1 nội dung ảnh "
        "một tập · gold ⊂ VAL · holdout ⊂ TEST · nhãn train ⊂ TRAIN.", ha="center", fontsize=7.4, color="#333333")
fig.savefig(f"{OUT}/quy_trinh_chia_khach_moi.png", dpi=200, bbox_inches="tight", facecolor="white")
print("saved 2 figs")
