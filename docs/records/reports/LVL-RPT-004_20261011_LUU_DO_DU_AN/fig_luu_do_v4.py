"""LVL-RPT-004 — lưu đồ dự án v4 (2026-10-13, Andy #375 "vẽ ngay vào sơ đồ các model mới rf mask lắp vào đâu ô mấy"):
như v3 + model Stage 2 theo LVL-FID-007 v1.2 (áp dụng Auto_Label CAL-RPT-018, quyết định 33–35): ô 12 RF-DETR Small 7 lớp +
Mask2Former · ô 13 ghép G1 → point + OBB · cờ RF-DETR-Seg · checkpoint Auto_Label = MỐC (EXP-009) · box + point ở mọi model.
Trạng thái EXP-001..011 (V0 README). Chạy: python fig_luu_do_v4.py figs/luu_do_v4.png"""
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
lane(117, 142.5, "D · DỮ LIỆU VÀO — thiết kế LVL (không có trên slide)", "#F8F4FC", ec=DATA)
lane(84, 115.5, "A · COLD START — mỗi lớp, mỗi dự án, chạy một lần (slide 1)", "#FAFAFA")
lane(50, 82.5, "B · STAGE 1 — chưa có model pre-label (slide 2, trên)", "#FFFBEF")
lane(15.5, 48.5, "C · STAGE 2 — model pre-label riêng của dự án (slide 2, dưới)", "#F3F8FD")
lane(-19.5, 14, "E · PHASE 1 (slide 3) + MODEL THỬ SONG SONG ở ô 3 / 4 / 12–13", "#FFFFFF")

# ---------- D data ----------
yD = 127
box(9, yD, "LineVue thật", "CHƯA CÓ dữ liệu\n(OPN-01)\nPhase 1 ~50 ảnh\n→ dự án riêng", "dat", w=16, h=14)
box(29, yD, "Hydro · LVL-DS-001", "CableInspect-AD GỐC\nCC BY-NC-SA · 4.798 khung\n7 lớp gốc · 193 lỗi\nnhãn chuyên gia sẵn\n(Auto_Label đã train 7 lớp)\nĐỘC LẬP — chỉ vào ô 0", "dat",
    w=19.5, h=14, ssize=6.1)
box(51, yD, "② GOLD = VALIDATION", "15 % · CHÍNH THỨC → chấm ô 5 / 16\nhydro_sim: VAL v3 496 khung →\ngold v1 289 khung · 494 box (khoá)\nthí nghiệm: EXP-002 + tầng (b)\n(G-579 cũ: hiệu chuẩn)\nchỉ CHẤM, KHÔNG train", "dat",
    w=20, h=14, ssize=6.2)
box(91, yD, "① TRAIN", "70 % · CHÍNH THỨC → Stage 1 / 2 (ô 7–12)\nhydro_sim: TRAIN v3 3.296 khung\nthí nghiệm: dev 20 → ô 3 / ô 4\n  454 khung có mask → 379 mask → ô 4 (a)\n"
    "mô phỏng Stage 2 → EXP-010 (ô 12)", "dat", w=23, h=14, ssize=6.1)
box(115, yD, "③ TEST (holdout)", "15 % · hydro_sim: TEST v3\n657 khung (32 lỗi) · KHOÁ, chưa mở\nĐỀ THI ĐỘC LẬP: KHÔNG vào ô 5\nchỉ khi CẢ pipeline chạy chính thức\n→ làn E · P1-3 · 1 lần / bản", "dat",
    w=19, h=14, ssize=6.2)
# o 0 chia 3 tap TRAIN / VAL / TEST 70 / 15 / 15 theo lop khai o 1 (net lien) — khong be DANH GIA (Andy #257)
ax.plot([17, 17, 39.9, 39.9, 115], [105.2, 107.2, 107.2, 136.2, 136.2], color=DATA, lw=1.6, zorder=1.5)
for _x in (51, 91, 115):
    arrow((_x, 136.2), (_x, 134), color=DATA, lw=1.6)
ax.text(73, 137.7, "3 TẬP CỦA DỰ ÁN, KHÔNG TRỘN · ô 0 chia TRAIN / VAL / TEST = 70 / 15 / 15 (theo lỗi vật lý của từng lớp khai ô 1) · FID-009 · hydro_sim v3 = 3.296 / 496 / 657 khung (đệm 349)", fontsize=7.2,
        color=RED, ha="center", fontweight="bold")
# quy tắc dữ liệu
box(133, yD, "Quy tắc", "• 1 khách = 1 dự án\n• 3 tập không trộn\n• gold / test chỉ\n  FID-005 đọc\n• GPT chỉ dữ liệu\n  công khai", "v3",
    w=14, h=14, ssize=6.0, tsize=7.2)

ax.text(15, 118.2, "MỌI DATASET VÀO Ở Ô 0", fontsize=7.4, color=RED, fontweight="bold", ha="center", zorder=4,
        bbox=dict(fc="white", ec=RED, lw=0.7, pad=0.25, boxstyle="round,pad=0.25"))
# D -> A
arrow((9, 120), (9, 105.2), "dự án\nlinevue_<khách>", (9, 109.6), color=DATA)
arrow((25, 120), (14, 105.2), "dự án hydro_sim\n(riêng)", (23.5, 109.4), color=DATA)
arrow((48, 120), (50, 105.2), "nhãn gold (TN)", (44.5, 111.5), color=DATA, dotted=True)
arrow((57, 120), (67, 105.8), "ảnh (TN)", (64.5, 113.5), color=DATA, dotted=True)
arrow((84, 120), (75, 105.8), "① dev 20 (TN)", (77.0, 112.4), color=DATA, dotted=True)
arrow((93, 120), (91, 105.2), "① 379 mask (TN)", (97.5, 112.5), color=DATA, dotted=True)
# TEST KHONG vao o 5 (o 5 = "Score the drafts on the gold set"); TEST chi chay khi CA pipeline chinh thuc -> o P1-3 lan E
# ---------- A cold start ----------
yA = 100
box(11, yA, "0 · Dự án mới", "1 khách = 1 dự án\nchia TRAIN / VAL / TEST\n70 / 15 / 15 theo lớp\n→ kế hoạch thử", "neu",
    w=16, rounded=True, ssize=6.3)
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
tag(11, 94.2, "FID-002 ✓ · FID-009 ✓ (v3)")
tag(31, 94.2, "FID-002 v1.0 ✓")
tag(51, 94.6, "FID-003 ✓ · gold v1")
tag(71, 93.7, "Qwen: box EXP-002 ✓\npoint EXP-004 ✓")
tag(91, 94.2, "FID-004 ✓ · EXP-003 / 006 ✓ (box)")
tag(93, 91.0, "point Qwen → SAM 3 gold: EXP-011", color="#7B4BB0")
tag(110.5, 94.2, "FID-005 ✓ · E6 YES 7 lớp")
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
tag(34, 62.2, "DEV20: box EXP-005 · point EXP-008")
tag(56, 62.2, "dùng lại FID-004")
tag(79, 62.2, "FID-006 ✓ · CVAT linevue")
tag(79, 59.4, "tự động trước người: MAIN / SUGGEST ·\ncờ bất đồng · hàng ưu tiên · xác nhận nhanh", color="#7B4BB0")

ax.text(45, 74.8, "◀ AUTO-LABEL Stage 1: nháp tự động ô 8 (tìm vật) + ô 9 (mask) → ô 10 người xác nhận ▶", fontsize=7.0,
        ha="center", color="#1F3A5F", fontweight="bold", zorder=4, bbox=dict(fc="#FFFBEF", ec="none", pad=0.2))

# ---------- C stage 2 ----------
yC = 32
path([(112, yB), (115, yB), (115, 43), (110, 43), (110, 37.5)], "YES", (117.3, 54))
box(110, yC, "12 · Train model v1", "trên MỌI nhãn đã duyệt (không gold)\nbox: RF-DETR Small 7 lớp\nmask: Mask2Former (khung đủ mask)\npretrain COCO công khai", "trn", w=21, h=12, ssize=6.2)
box(86, yC, "13 · Model drafts", "box RF-DETR → mask M2F\nghép G1 (điểm ảnh) →\npoint + OBB từ mask\ncờ: RF-DETR-Seg lệch", "seg", w=19, h=12, ssize=6.2)
box(62, yC, "14 · People verify", "sửa nháp trong CVAT\nnhãn được lưu", "ppl")
box(38, yC, "15 · Retrain due?", "N nhãn mới từ lần\ntrain trước (OPN-03)", "dec", w=16, dashed=True)
box(14, yC, "16 · YES · Retrain", "chỉ GIỮ nếu tốt hơn\ntrên GOLD SET", "trn", w=18)
for a, b in [(99.5, 95.5), (76.5, 70.5), (53.5, 46), (30, 23)]:
    arrow((a, yC), (b, yC))
ax.text(26.5, yC + 1.6, "YES", fontsize=7.0, ha="center", color="#444444")
path([(38, 27), (38, 20.5), (86, 20.5), (86, 27)], "NO — lô tiếp, lặp Stage 2", (62, 20.5))
path([(14, 37), (14, 44), (86, 44), (86, 37)], "model đang dùng (mới nếu tốt hơn, cũ nếu không) nháp lô tiếp",
     (50, 44))
ax.annotate("", xy=(110, 37), xytext=(122, 63), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1, ls=":", connectionstyle="arc3,rad=0.2"))
ax.text(124.5, 50.5, "dữ liệu train", fontsize=6.6, color="#888888", ha="center")
tag(110, 25.3, "FID-007 v1.2 ✓ · EXP-007 thử khô ✓\nEXP-010: train TRAIN v3, 3 seed")
tag(14, 26.2, "chấm GOLD ô 2 · FID-005: box F1 có xét lớp\n+ point · mask · OBB", color="#B8860B")
ax.text(62, 39.6, "◀ AUTO-LABEL Stage 2: ô 13 model riêng nháp → ô 14 người", fontsize=7.0, ha="center",
        color="#1F3A5F", fontweight="bold", zorder=4, bbox=dict(fc="#F3F8FD", ec="none", pad=0.2))
# hydro train -> mô phỏng stage 2 (tuỳ chọn) + cấm pretrain
box(131, 27.5, "③ Mô phỏng Stage 2", "TRAIN v3 Hydro (làn D)\n→ EXP-010 · đường học\nCT-009 · chỉ nội bộ", "dat",
    w=17, h=10, dashed=True, ssize=6.2, tsize=7.4)
arrow((122.5, 28), (120.5, 29), color=DATA, dashed=True)
box(131, 40.5, "Checkpoint Auto_Label", "chỉ đọc · 1 lớp · nội bộ\nbox EXP-081 M2 · M2F\n→ MỐC so ô 13 (EXP-009)\n44 khung gold sạch", "v3",
    w=17, h=11, dashed=True, ssize=5.9, tsize=7.0)
ax.annotate("", xy=(95.5, 36.5), xytext=(122.5, 40.5), zorder=1.4,
            arrowprops=dict(arrowstyle="-|>", color="#777777", lw=1.1, ls=":", connectionstyle="arc3,rad=0.15"))
ax.text(107, 41.6, "mốc (không khởi tạo)", fontsize=6.2, color="#777777", ha="center", zorder=4,
        bbox=dict(fc="#F3F8FD", ec="none", pad=0.2))
ax.text(70, 17.6, "✗ Hydro / trọng số train trên Hydro KHÔNG làm pretrain cho model LineVue ở ô 12 / 16 "
        "(slide 1 'Client data is never pooled' + licence CC BY-NC-SA) — pretrain chỉ dùng trọng số công khai",
        fontsize=7.0, ha="center", color=RED, fontweight="bold")

# ---------- E phase 1 (slide 3) + ngân hàng model ----------
yE = 5
box(16, yE, "P1-1 · GPT test", "~50 ảnh LineVue, xem bằng mắt\n(SRS-P1-001) · chờ dữ liệu\nLineVue + chỉ khi công khai",
    "vlm", w=29, h=9, ssize=6.3)
box(70.5, yE, "THỨ TỰ THỬ HIỆN NAY (hydro_sim) — box + point ở MỌI model (quyết định 35)", "✓ ô 0–2: chia v3 · gold v1 289 · ✓ ô 3: EXP-002 box / EXP-004 point · ✓ ô 4: EXP-003 / 006 · ✓ ô 5: E6 YES 7 lớp\n"
    "✓ ô 8–9 (DEV20): EXP-005 box → SAM 3 · EXP-008 point → SAM 3 · RPT-008 · ▶ EXP-011 point Qwen → SAM 3 trên gold (+ point / OBB từ mask)\n"
    "✓ ô 12 EXP-007 thử khô · ▶ ô 13 EXP-009 mốc checkpoint Auto_Label (44 khung sạch) · ▶ ô 12→13→16 EXP-010 train TRAIN v3 (~12 h)",
    "v3", w=72, h=9, ssize=6.0, tsize=7.6)
box(125, yE, "P1-3 · Pipeline 1 người dùng", "nối ô 0–16 qua ProjectStore (FID-008 chưa viết)\nCHẠY CHÍNH THỨC → ③ TEST holdout\n1 lần / bản phát hành, ghi sổ",
    "ppl", w=29, h=9, ssize=6.3)
yM = -10
box(24, yM, "Ô 3 / 8 · model tìm vật (song song)", "✓ Qwen3-VL 2B / 4B: box (EXP-002) + point (EXP-004)\n■ GPT-6 74,4 · RF-DETR 80,5 · YOLO 78,3 (G-579, mốc)\n"
    "○ GPT (chỉ dữ liệu công khai) · GDINO · OWLv2\n○ anchors (ảnh mẫu) · RF-DETR / YOLO K-shot", "vlm", w=45, h=12, ssize=6.3, tsize=7.6)
box(70.5, yM, "Ô 4 / 9 · model mask (song song)", "✓ SAM 3: gợi ý box (EXP-003/005) · point (EXP-008, ▶ EXP-011)\nmask → box + point + OBB suy từ mask\n"
    "○ SAM 2 / 2.1 · HQ-SAM: Auto_Label đã loại làm mịn (CAL-RPT-018)\nchênh lệch giữa model → cờ cho người duyệt", "seg", w=45, h=12, ssize=6.3, tsize=7.6)
box(117, yM, "Ô 12–13 · pre-label model (FID-007 v1.2)", "▶ ô 12 box: RF-DETR Small 7 lớp (A1) · mask: Mask2Former (A2, nội bộ)\n"
    "▶ ô 13 ghép G1 (A3) → point (A9) + OBB (A10) · cờ RF-DETR-Seg (A4)\n■ mốc: checkpoint Auto_Label (A8, EXP-009) · ✗ không gộp / SAM làm mịn",
    "trn", w=45, h=12, ssize=6.0, tsize=7.4)
ax.text(70.5, -18.2, "▶ đang thử    ■ mốc đã có (dự đoán Auto_Label đã lưu, chấm lại trên cùng thước)    ○ dự kiến thử song song — mọi model ghi cùng "
        "tệp nháp, chấm cùng gold, chọn theo lớp / miền", fontsize=7.0, ha="center", color="#333333")
# legend
ax.text(70.5, -21.6, "Màu theo slide: vàng = VLM · xanh dương = segmentation / nháp model · cam = người · xanh lá = training · "
        "nét đứt = quyết định · xám = ngoài slide · TÍM = dữ liệu (thiết kế LVL): nét liền = chính thức · nét CHẤM (TN) = dùng cho thí nghiệm · "
        "khung xanh ngọc = FID / trạng thái",
        fontsize=7.2, ha="center", color="#444444")
path([(124.6, 120), (124.6, 118.4), (140.9, 118.4), (140.9, 12.0), (134.0, 12.0), (134.0, 9.5)], color=DATA, lw=1.4)
ax.text(121.5, 12.0, "③ TEST — chỉ khi chạy CẢ pipeline chính thức", fontsize=6.6, color=DATA, ha="center", va="center",
        fontweight="bold", zorder=4, bbox=dict(fc="white", ec=DATA, lw=0.6, pad=0.3, boxstyle="round,pad=0.3"))
# lo moi cua khach: qua o 0 (FID-009 buoc A, anh cu khong doi tap) -> phan TRAIN vao o 7 (Andy #301)
path([(3.0, 100), (1.6, 100), (1.6, 68), (4.5, 68)], color=DATA, lw=1.4, dashed=True)
ax.text(2.6, 90.5, "lô mới → ô 0 chia\n(FID-009 A) → TRAIN → ô 7", fontsize=5.4, color=DATA, rotation=90, ha="center", va="center",
        fontweight="bold", zorder=4, bbox=dict(fc="white", ec="none", pad=0.2))
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
