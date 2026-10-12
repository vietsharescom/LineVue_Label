"""LVL-RPT-004 — lưu đồ dự án v2: luồng 3 slide James (giữ số ô Andy 0–16) + lớp thiết kế LVL
(dữ liệu vào ở đâu, FID nào làm ô nào, trạng thái). Chạy: python fig_luu_do_v2.py figs/luu_do_v2.png"""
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


def arrow(p, q, label=None, lpos=None, color="#444444", dashed=False, rad=0.0, lw=1.3, size=7.0):
    ax.annotate("", xy=q, xytext=p, zorder=1.5,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls="--" if dashed else "-",
                                shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))
    if label:
        x, y = lpos if lpos else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.2)
        ax.text(x, y, label, fontsize=size, ha="center", va="center", color=color, zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.3))


def path(points, label=None, lpos=None, color="#444444", dashed=False, lw=1.3):
    xs, ys = zip(*points)
    ax.plot(xs, ys, color=color, lw=lw, ls="--" if dashed else "-", zorder=1.5)
    arrow(points[-2], points[-1], color=color, dashed=dashed, lw=lw)
    if label:
        ax.text(lpos[0], lpos[1], label, fontsize=7.0, ha="center", va="center", color=color, zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.3))


# ---------- lanes ----------
lane(117, 142.5, "D · DỮ LIỆU VÀO — thiết kế LVL (không có trên slide)", "#F8F4FC", ec=DATA)
lane(84, 115.5, "A · COLD START — mỗi lớp, mỗi dự án, chạy một lần (slide 1)", "#FAFAFA")
lane(50, 82.5, "B · STAGE 1 — chưa có model pre-label (slide 2, trên)", "#FFFBEF")
lane(15.5, 48.5, "C · STAGE 2 — model pre-label riêng của dự án (slide 2, dưới)", "#F3F8FD")
lane(-19.5, 14, "E · PHASE 1 (slide 3) + MODEL THỬ SONG SONG ở ô 3 / 4 / 12–13", "#FFFFFF")

# ---------- D data ----------
yD = 127
box(9, yD, "LineVue thật", "CHƯA CÓ dữ liệu\n(OPN-01)\nPhase 1 ~50 ảnh\n→ dự án riêng", "dat", w=16, h=14)
box(29, yD, "Hydro · LVL-DS-001", "CableInspect-AD · CC BY-NC-SA\n4.798 khung · 7 lớp · 193 lỗi\ntrain 2.514 · val 579\ntest 790 · bỏ 915\n→ dự án hydro_sim", "dat",
    w=19.5, h=14, ssize=6.1)
box(51, yD, "② GOLD = VALIDATION", "Hydro: val 579 khung (G-579)\nkhách: tách ở ô 2 từ bể ĐÁNH GIÁ\nảnh → ô 3 · nhãn → ô 5\nchỉ CHẤM, KHÔNG train", "dat",
    w=20, h=14, ssize=6.2)
box(91, yD, "① TRAIN", "Hydro: train 2.514 khung\n• dev 20 khung → ô 3 (thang toạ độ)\n• 433 khung đủ mask → ô 4 tầng (a)\n"
    "• K10/25/40 → mô phỏng Stage 2\nLineVue: kho nhãn Stage 1 → ô 12", "dat", w=23, h=14, ssize=6.1)
box(115, yD, "③ TEST (holdout)", "Hydro: test 790 (nhãn sẵn)\nkhách: tách ở ô 2 từ bể\nĐÁNH GIÁ, hoặc cả 1 miền ở ô 0\nkhoá · mở 1 lần", "dat",
    w=19, h=14, ssize=6.2)
# bus Hydro -> 3 tập
ax.plot([29, 29, 115], [134, 136.2, 136.2], color=DATA, lw=1.2, zorder=1.5)
for x in (51, 91, 115):
    arrow((x, 136.2), (x, 134), color=DATA, lw=1.2)
ax.text(73, 137.7, "3 TẬP KHÔNG TRỘN · ô 0: khoá bể TRAIN / bể ĐÁNH GIÁ theo đơn vị · ô 2: tách VAL / TEST theo lớp khi gán gold · FID-009", fontsize=7.2,
        color=RED, ha="center", fontweight="bold")
# quy tắc dữ liệu
box(133, yD, "Quy tắc", "• 1 khách = 1 dự án\n• 3 tập không trộn\n• gold / test chỉ\n  FID-005 đọc\n• GPT chỉ dữ liệu\n  công khai", "v3",
    w=14, h=14, ssize=6.0, tsize=7.2)

ax.text(15, 118.2, "MỌI DATASET VÀO Ở Ô 0", fontsize=7.4, color=RED, fontweight="bold", ha="center", zorder=4,
        bbox=dict(fc="white", ec=RED, lw=0.7, pad=0.25, boxstyle="round,pad=0.25"))
# D -> A
arrow((9, 120), (9, 105.2), "dự án\nlinevue_<khách>", (9, 109.6), color=DATA)
arrow((25, 120), (14, 105.2), "dự án hydro_sim\n(riêng)", (23.5, 109.4), color=DATA)
arrow((48, 120), (50, 105.2), "nhãn gold", (44.5, 111.5), color=DATA)
arrow((57, 120), (67, 105.8), "ảnh", (64.5, 113.5), color=DATA)
arrow((84, 120), (75, 105.8), "① dev 20", (77.0, 112.4), color=DATA)
arrow((93, 120), (91, 105.2), "① 433 + mask", (97.5, 112.5), color=DATA)
arrow((115, 120), (112, 105.2), "③ xác nhận cuối", (117.5, 109.6), color=DATA, dashed=True)
# ---------- A cold start ----------
yA = 100
box(11, yA, "0 · Dự án mới", "1 khách = 1 dự án\nkhông gộp · hồ sơ dữ\nliệu → kế hoạch thử", "neu", w=16, rounded=True)
box(31, yA, "1 · Define class", "type · anchors · prompts\n(do người khai)", "ppl")
box(51, yA, "2 · Build gold set", "người gán tập nhỏ\nKHÔNG BAO GIỜ train", "ppl")
box(71, yA, "3 · VLM finds items", "box hoặc điểm\nQwen tại chỗ · GPT chỉ\nkhi dữ liệu công khai", "vlm", h=11)
box(91, yA, "4 · SAM 3 makes masks", "box / điểm → mask\n→ OBB (bắt buộc)", "seg")
box(110.5, yA, "5 · Good enough?", "chấm nháp (3+4)\ntrên GOLD SET", "dec", w=16, dashed=True)
box(130.5, 106, "6.1 · YES · nháp VLM+SAM3", "Stage 1: người kiểm + sửa", "ppl", w=18.5, h=8, tsize=7.0)
box(130.5, 93, "6.2 · NO · người gán", "Stage 1 gán từ đầu\ntrong CVAT", "ppl", w=18.5, h=8, tsize=7.0)
for a, b in [(19, 22), (40, 42), (60, 62), (80, 82), (100, 102.5)]:
    arrow((a, yA), (b, yA))
arrow((118.5, 102), (121.2, 105), "YES", (119.6, 106.2))
arrow((118.5, 98), (121.2, 94), "NO", (119.6, 94))
tag(11, 94.2, "FID-002 ✓ · FID-009")
tag(31, 94.2, "FID-002 v1.0 ✓")
tag(51, 94.6, "FID-003 v1.0 ✓ · v1.1 gold ⊂ val")
tag(71, 93.7, "FID-001 v2.0 ✓ · EXP-001\n+ model song song → làn E")
tag(91, 94.2, "FID-004 v0.5 nháp · box + điểm")
tag(91, 91.4, "+ model mask song song → làn E", color="#7B4BB0")
tag(110.5, 94.2, "FID-005 v1.0 ✓ · v1.1 OBB")
ax.text(132, 113.0, "hydro_sim chủ yếu ở\nô 0 → 5 (cold start)", fontsize=6.8, ha="center", va="center",
        color=DATA, fontweight="bold", zorder=4, bbox=dict(fc="#F8F4FC", ec=DATA, lw=0.8, pad=0.4, boxstyle="round,pad=0.4"))
ax.text(24.0, 90.6, "⚠ KHÔNG có gold (chưa GOLD_READY) → không chấm được ô 5 / 16\n→ không được YES; lớp đi nhánh NO (người gán từ đầu)",
        fontsize=6.4, ha="center", va="center", color=RED, fontweight="bold", zorder=4,
        bbox=dict(fc="white", ec=RED, lw=0.7, pad=0.3, boxstyle="round,pad=0.3"))
# đường GOLD chỉ để chấm: ô 2 -> ô 5 (và ô 16)
GOLD = "#B8860B"
ax.plot([51, 51, 110.5], [92.6, 88.9, 88.9], color=GOLD, lw=1.6, ls="--", zorder=1.6)
arrow((110.5, 88.9), (110.5, 92.6), color=GOLD, lw=1.6, dashed=True)
ax.text(79.5, 88.9, "GOLD chỉ để CHẤM: ô 2 → ô 5 (và ô 16) · chỉ FID-005 đọc · không train / chọn prompt", fontsize=6.8,
        ha="center", va="center", color=GOLD, fontweight="bold", zorder=4, bbox=dict(fc="#FAFAFA", ec="none", pad=0.3))
ax.text(60, 86.3, "Gold set chấm MỌI model, bây giờ và sau này — dùng ở ô 5 và ô 16.   Lớp vào vòng ở thời điểm khác nhau.",
        fontsize=7.2, ha="center", style="italic", color="#555555")
# A -> B
path([(131, 89), (131, 85.6), (12, 85.6), (12, 74.5)])
ax.plot([139.75, 140.3, 140.3, 131], [106, 106, 85.6, 85.6], color="#444444", lw=1.3, zorder=1.5)
ax.text(75, 84.6, "vào vòng gán nhãn — Stage 1", fontsize=7.0, ha="center", color="#444444",
        bbox=dict(fc="#FFFBEF", ec="none", pad=0.3))

# ---------- B stage 1 ----------
yB = 68
box(12, yB, "7 · Next batch", "lô ảnh mới\ncủa khách", "neu", w=15, rounded=True)
box(34, yB, "8 · VLM finds items", "Qwen tại chỗ\nGPT nếu công khai", "vlm")
box(56, yB, "9 · SAM 3 masks", "box → mask → OBB", "seg")
box(79, yB, "10 · People verify", "sửa nháp trong CVAT\nnhãn được lưu", "ppl")
box(103, yB, "11 · Enough labels\nto train?", "\nngưỡng linh động / lớp\nvd ≥ 50 ảnh + ≥ N đơn vị\nđạt → tự train (ô 12)", "dec", w=18, h=11, dashed=True)
for a, b in [(19.5, 25.5), (42.5, 47.5), (64.5, 70.5), (87.5, 94)]:
    arrow((a, yB), (b, yB))
path([(103, 62.5), (103, 55.5), (12, 55.5), (12, 63)], "NO — lô tiếp, lặp Stage 1", (57, 55.5))
path([(12, 73), (12, 77.6), (79, 77.6), (79, 73)], "nếu cold start = NO: bỏ qua VLM + SAM 3, người gán từ đầu",
     (45.5, 77.6), color="#D9752B", dashed=True)
box(127, yB, "Kho nhãn đã duyệt", "mọi nhãn người đã sửa\n(gold set để riêng)", "neu", w=19, h=10)
ax.annotate("", xy=(117.5, 72.5), xytext=(79, 73), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=-0.25"))
ax.text(98.5, 77.8, "lưu nhãn", fontsize=6.6, color="#888888", ha="center")
tag(34, 62.2, "ngân hàng model ô 3")
tag(56, 62.2, "dùng lại FID-004")
tag(79, 62.2, "FID-006 chưa viết")
tag(79, 59.4, "tự động trước người: MAIN / SUGGEST ·\ncờ bất đồng · hàng ưu tiên · xác nhận nhanh", color="#7B4BB0")

ax.text(45, 74.8, "◀ AUTO-LABEL Stage 1: nháp tự động ô 8 (tìm vật) + ô 9 (mask) → ô 10 người xác nhận ▶", fontsize=7.0,
        ha="center", color="#1F3A5F", fontweight="bold", zorder=4, bbox=dict(fc="#FFFBEF", ec="none", pad=0.2))

# ---------- C stage 2 ----------
yC = 32
path([(112, yB), (115, yB), (115, 43), (110, 43), (110, 37.5)], "YES", (117.3, 54))
box(110, yC, "12 · Train model v1", "trên MỌI nhãn đã duyệt\n(không dùng gold set)", "trn", w=19)
box(86, yC, "13 · Model drafts", "pre-label model:\nbox + mask", "seg")
box(62, yC, "14 · People verify", "sửa nháp trong CVAT\nnhãn được lưu", "ppl")
box(38, yC, "15 · Retrain due?", "N nhãn mới từ lần\ntrain trước (OPN-03)", "dec", w=16, dashed=True)
box(14, yC, "16 · YES · Retrain", "chỉ GIỮ nếu tốt hơn\ntrên GOLD SET", "trn", w=18)
for a, b in [(100.5, 94.5), (77.5, 70.5), (53.5, 46), (30, 23)]:
    arrow((a, yC), (b, yC))
ax.text(26.5, yC + 1.6, "YES", fontsize=7.0, ha="center", color="#444444")
path([(38, 27), (38, 20.5), (86, 20.5), (86, 27)], "NO — lô tiếp, lặp Stage 2", (62, 20.5))
path([(14, 37), (14, 44), (86, 44), (86, 37)], "model đang dùng (mới nếu tốt hơn, cũ nếu không) nháp lô tiếp",
     (50, 44))
ax.annotate("", xy=(110, 37), xytext=(122, 63), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=0.2"))
ax.text(124.5, 50.5, "dữ liệu train", fontsize=6.6, color="#888888", ha="center")
tag(110, 26.2, "FID-007 chưa viết · pretrain: chỉ\ntrọng số công khai (khai ở ô 0)")
tag(14, 26.2, "chấm trên GOLD ô 2 · FID-005", color="#B8860B")
ax.text(62, 39.6, "◀ AUTO-LABEL Stage 2: ô 13 model riêng nháp → ô 14 người", fontsize=7.0, ha="center",
        color="#1F3A5F", fontweight="bold", zorder=4, bbox=dict(fc="#F3F8FD", ec="none", pad=0.2))
# hydro train -> mô phỏng stage 2 (tuỳ chọn) + cấm pretrain
box(131, 32, "③ Mô phỏng Stage 2", "TRAIN Hydro K10/25/40\n(làn D) → 'bao nhiêu\nnhãn là đủ?' · CT-009\ntuỳ chọn · chỉ nội bộ", "dat",
    w=17, h=12, dashed=True, ssize=6.2, tsize=7.4)
arrow((122.5, 32), (119.5, 32), color=DATA, dashed=True)
ax.text(70, 17.6, "✗ Hydro / trọng số train trên Hydro KHÔNG làm pretrain cho model LineVue ở ô 12 / 16 "
        "(slide 1 'Client data is never pooled' + licence CC BY-NC-SA) — pretrain chỉ dùng trọng số công khai",
        fontsize=7.0, ha="center", color=RED, fontweight="bold")

# ---------- E phase 1 (slide 3) + ngân hàng model ----------
yE = 5
box(16, yE, "P1-1 · GPT test", "~50 ảnh LineVue, xem bằng mắt\n(SRS-P1-001) · chờ dữ liệu\nLineVue + chỉ khi công khai",
    "vlm", w=29, h=9, ssize=6.3)
box(70.5, yE, "THỨ TỰ THỬ HIỆN NAY (hydro_sim)", "① ô 3: Qwen3-VL-2B xong (số tạm) → chấm lại v2.0 → 4B · mốc = dự đoán đã lưu GPT-6 / RF-DETR / YOLO\n"
    "② ô 0: chia 3 tập FID-009 (bỏ G-cân) · ③ ô 4: SAM 3 (sau FID-004 + licence) → so SAM 2 / 2.1\n"
    "④ ô 5: chấm mask + box + OBB trên gold · ⑤ CT-009 mô phỏng 'đủ nhãn' · ⑥ GPT ~50 ảnh khi có LineVue",
    "v3", w=72, h=9, ssize=6.0, tsize=7.6)
box(125, yE, "P1-3 · Pipeline 1 người dùng", "nối ô 0–16 qua ProjectStore\n(SRS-P1-005…007)\nFID-008 chưa viết",
    "ppl", w=29, h=9, ssize=6.3)
yM = -10
box(24, yM, "Ô 3 / 8 · model tìm vật (song song)", "▶ Qwen3-VL 2B / 4B (đang thử)\n■ GPT-6 · RF-DETR · YOLO (mốc đã lưu)\n"
    "○ GPT (chỉ dữ liệu công khai) · GDINO · OWLv2\n○ anchors (ảnh mẫu) · RF-DETR / YOLO K-shot", "vlm", w=45, h=12, ssize=6.3, tsize=7.6)
box(70.5, yM, "Ô 4 / 9 · model mask (song song)", "▶ SAM 3 (tiếp theo)\n○ SAM 2 / 2.1 · HQ-SAM (so sánh, quyết định 22)\n"
    "○ RF-DETR-Seg · Mask2Former (khi có nhãn mask)\nchênh lệch giữa model → cờ cho người duyệt", "seg", w=45, h=12, ssize=6.3, tsize=7.6)
box(117, yM, "Ô 12–13 · pre-label model (AUTO-LABEL Stage 2)", "○ box: RF-DETR / YOLO · mask: RF-DETR-Seg / Mask2Former\n"
    "(như Auto_Label: RF-DETR → mask) · pretrain công khai\ntự train khi đạt ngưỡng · giữ nếu tốt hơn trên gold",
    "trn", w=45, h=12, ssize=6.2, tsize=7.4)
ax.text(70.5, -18.2, "▶ đang thử    ■ mốc đã có (dự đoán Auto_Label đã lưu, chấm lại trên cùng thước)    ○ dự kiến thử song song — mọi model ghi cùng "
        "tệp nháp, chấm cùng gold, chọn theo lớp / miền", fontsize=7.0, ha="center", color="#333333")
# legend
ax.text(70.5, -21.6, "Màu theo slide: vàng = VLM · xanh dương = segmentation / nháp model · cam = người · xanh lá = training · "
        "nét đứt = quyết định · xám = ngoài slide · TÍM = dữ liệu (thiết kế LVL) · khung xanh ngọc = FID / trạng thái",
        fontsize=7.2, ha="center", color="#444444")
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
