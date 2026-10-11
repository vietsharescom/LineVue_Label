#!/usr/bin/env python3
"""LVL-EXP-001 fig0: luu do quy trinh do B0-B8 (README §2.1).
  python experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/figs/make_fig0.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "fig0_quy_trinh_do.png"
C_PREP, C_STORED, C_NEW, C_EVAL, C_GATE = "#e8eef7", "#efe7f6", "#fff3d6", "#e3f2e6", "#fde2e2"

# (x, y, text, mau)
BOX = {
    "B0": (0.50, 0.93, "B0 Chuẩn bị · B1 ô 1 Define class: 7 lớp mới\nB2 ô 2 Gold: G-cân (≤60 khung/lớp) + G-579\nđã lưu: GPT · Qwen2.5 · InternVL · RF-DETR · YOLO", C_PREP),
    "B1": (0.22, 0.75, "B3  Hiệu chuẩn thang (gộp, G-579)\nchấm lại đã lưu bằng ĐÁP ÁN CŨ\n= số Auto_Label ± 0,2 ?", C_GATE),
    "B2": (0.22, 0.55, "Chấm lại đã lưu bằng ĐÁP ÁN ĐÚNG\nGPT / Qwen2.5 / InternVL: gộp\nRF-DETR / YOLO: theo lớp + gộp (0 GPU)", C_STORED),
    "B3": (0.78, 0.75, "B4  Kiểm thang toạ độ\nQwen3-VL 2B / 4B\ntrên 20 khung DEV (train)", C_NEW),
    "B4": (0.78, 0.55, "Prompt = câu người dùng khai\nmỗi lớp 1 câu, không tinh chỉnh\n(gold never trained on)", C_NEW),
    "B5": (0.78, 0.35, "B5  ô 3 VLM finds items — zero-shot\nTỪNG LỚP × 784 khung · RTX 2060 6 GB\nlưu thô + s/lượt + VRAM mỗi lượt", C_NEW),
    "B6": (0.50, 0.20, "B6  ô 5 Score on gold — THEO LỚP (chính)\n+ gộp (so số cũ, GPT) · Hungarian IoU 0,3\nKTC 95% theo đơn vị độc lập", C_EVAL),
    "B7": (0.22, 0.06, "B7  Biểu đồ fig1–fig7\nlớp × model · F1 gộp + KTC · P-R theo lớp\nđộ sát box · hiệu năng · ảnh mẫu", C_EVAL),
    "B8": (0.78, 0.06, "B8  Kết luận theo C0–C4\nYES/NO good enough: chưa (OPN-04)\n→ README §4–6 · SRS P1-002…004", C_EVAL),
}
ARROWS = [("B0", "B1"), ("B0", "B3"), ("B1", "B2"), ("B3", "B4"), ("B4", "B5"), ("B2", "B6"), ("B5", "B6"), ("B6", "B7"), ("B7", "B8")]
W, H = 0.36, 0.115

fig, ax = plt.subplots(figsize=(11, 9.5), dpi=150)
ax.set_xlim(0, 1)
ax.set_ylim(-0.03, 1.05)
ax.axis("off")
for k, (x, y, t, c) in BOX.items():
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.008", fc=c, ec="#555", lw=1))
    ax.text(x, y, t, ha="center", va="center", fontsize=8.6)
for a, b in ARROWS:
    (xa, ya), (xb, yb) = BOX[a][:2], BOX[b][:2]
    if abs(xa - xb) < 1e-6:
        s, e = (xa, ya - H / 2 - 0.01), (xb, yb + H / 2 + 0.01)
    elif abs(ya - yb) < 1e-6:
        s, e = (xa + W / 2 + 0.01, ya), (xb - W / 2 - 0.01, yb)
    else:
        s, e = (xa + (0.05 if xb > xa else -0.05), ya - H / 2 - 0.01), (xb + (-0.12 if xb > xa else 0.12), yb + H / 2 + 0.01)
    ax.annotate("", xy=e, xytext=s, arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.2))
ax.text(0.235, 0.65, "lệch > 0,2 → DỪNG, sửa bộ chấm", fontsize=8, color="#b00020", ha="left", va="center")
ax.text(0.04, 1.04, "Cold start slide 1 theo TỪNG LỚP · trái: model đã đo ở Auto_Label (chỉ chấm lại) · phải: Qwen3-VL mới (tại chỗ)",
        fontsize=9, ha="left", va="top")
ax.text(0.04, -0.025, "Hydro CableInspect-AD (CC BY-NC-SA 4.0) = dự án MÔ PHỎNG, không phải LineVue · LineVue không có taxonomy cố định · LVL-EXP-001 v0.2 / LVL-FID-001 v0.2",
        fontsize=8, ha="left", color="#555")
fig.savefig(OUT, bbox_inches="tight")
print(OUT)
