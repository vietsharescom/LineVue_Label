"""LVL-RPT-004 v0.3 — hình chi tiết: model thử song song ở ô 3 / 4 / 12–13 và trạng thái hiện nay.
Chạy: python fig_model_song_song.py figs/model_song_song.png"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]
fig, ax = plt.subplots(figsize=(15, 5.2))
ax.set_xlim(0, 141)
ax.set_ylim(0, 50)
ax.axis("off")


def col(x, w, title, fc, ec, rows):
    ax.add_patch(FancyBboxPatch((x, 6), w, 40, boxstyle="round,pad=0,rounding_size=1", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, 43.8, title, ha="center", va="top", fontsize=9.2, fontweight="bold")
    y = 36.5
    for mark, text in rows:
        ax.text(x + 1.5, y, mark, fontsize=9, va="top", fontweight="bold")
        ax.text(x + 4.2, y, text, fontsize=7.6, va="top", linespacing=1.2)
        y -= 6.2


col(1, 45, "Ô 3 / 8 · TÌM VẬT", "#FFF4C2", "#C9A400", [
    ("▶", "Qwen3-VL 2B / 4B tại chỗ (đang thử, EXP-001)"),
    ("■", "GPT-6 · RF-DETR · YOLO — dự đoán Auto_Label\nđã lưu, làm mốc so"),
    ("○", "GPT (chỉ khi dữ liệu công khai)"),
    ("○", "Grounding DINO · OWLv2 (từ vựng mở)"),
    ("○", "Theo ảnh mẫu (anchors)"),
])
col(48, 45, "Ô 4 / 9 · MASK (+ OBB suy từ mask)", "#DCEBFA", "#3B78C2", [
    ("▶", "SAM 3 (bước tiếp theo, sau duyệt FID-004 + licence)"),
    ("○", "SAM 2 / 2.1 · HQ-SAM (so sánh)"),
    ("○", "RF-DETR-Seg · Mask2Former (khi có nhãn mask)"),
    ("", "Các model lệch nhau → gắn cờ cho người duyệt"),
    ("", "Không gộp mask (Auto_Label: +0,015, tốn 5×)"),
])
col(95, 45, "Ô 12–13 · MODEL RIÊNG DỰ ÁN (Stage 2)", "#DDF1D9", "#3E9A3A", [
    ("○", "Box: RF-DETR / YOLO"),
    ("○", "Mask: RF-DETR-Seg / Mask2Former"),
    ("", "Hợp lỗi mảnh, nhỏ; cần nhãn TRAIN"),
    ("", "Pretrain: chỉ trọng số công khai\n(khai ở ô 0, kiểm licence)"),
    ("", "Tự train khi đủ nhãn; chỉ giữ nếu tốt hơn trên gold"),
])
ax.text(70.5, 2.2, "▶ đang thử    ■ mốc đã có    ○ dự kiến thử song song — mọi model ghi cùng tệp nháp, chấm cùng gold, chọn theo lớp / miền",
        ha="center", fontsize=8, color="#333333")
plt.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
