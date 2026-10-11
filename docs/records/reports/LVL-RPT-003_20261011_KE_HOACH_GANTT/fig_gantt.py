#!/usr/bin/env python3
"""LVL-RPT-003: Gantt hom nay (11/10, 13:30-19:00) + lo trinh S1-S4 (quyet dinh 12, 18). Du lieu lich o day = ke hoach (V3);
trang thai lay tu Jira LVL ngay 2026-10-11 13:30.
  python docs/records/reports/LVL-RPT-003_20261011_KE_HOACH_GANTT/fig_gantt.py"""
from datetime import datetime as D
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as md  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parent / "figs"
COL = {"done": "#3a8d3a", "run": "#d08a00", "plan": "#3a6fb0", "gpu": "#9a5bb5", "blocked": "#b0b0b0", "andy": "#c0504d"}


def t(h, m=0):
    return D(2026, 10, 11, h, m)


TODAY = [  # (nhan, bat dau, ket thuc, loai) — thu tu uu tien chat luong (1 = truoc)
    ("GPU · Qwen3-VL-2B theo lớp, 5.488 lượt (LVL-48)", t(13, 0), t(16, 50), "gpu"),
    ("1 · FID-002 Dự án + lớp & FID-005 Chấm gold (dùng lại FID-001) — LVL-35, 38", t(13, 30), t(14, 30), "plan"),
    ("2 · FID-004 SAM 3 mask + OBB (+ licence) — LVL-37", t(14, 30), t(15, 45), "plan"),
    ("3 · Kiến trúc v0.2 §5 cho FID-001/002/004/005 — LVL-29", t(15, 45), t(16, 45), "plan"),
    ("GPU · chấm 2B (FID v2.0) + lượt (A) prompt GPT 579 khung", t(16, 50), t(17, 15), "gpu"),
    ("4 · EXP-001: 8 hình + kết luận 2B — LVL-48", t(17, 0), t(17, 40), "run"),
    ("5 · Báo cáo Phase 1 bản nháp EN gửi James — LVL-57", t(17, 40), t(18, 30), "plan"),
    ("Andy duyệt → commit / push → Jira → end", t(18, 30), t(19, 0), "andy"),
    ("GPU qua đêm · Qwen3-VL-4B theo lớp + (A)", t(17, 15), t(19, 0), "gpu"),
]
ROAD = [
    ("A Tài liệu nền: SRS, kiến trúc, AIMS, DS, CT-009 (LVL-28…33)", D(2026, 10, 11), D(2026, 10, 25), "run"),
    ("B Đo Qwen tại chỗ SL3-2 (LVL-34, 43, 46, 48)", D(2026, 10, 11), D(2026, 10, 12), "done"),
    ("B GPT test ~50 ảnh LineVue SL3-1 (LVL-42, 47) — CHẶN: chưa có dữ liệu", D(2026, 10, 26), D(2026, 11, 8), "blocked"),
    ("C FID-002…008 bản nháp → duyệt (LVL-35…41)", D(2026, 10, 11), D(2026, 10, 25), "plan"),
    ("Cổng BASELINE — Andy duyệt toàn bộ (LVL-45)", D(2026, 10, 24), D(2026, 10, 25), "andy"),
    ("C Code FID-002…005 cold start (LVL-49…52)", D(2026, 10, 26), D(2026, 11, 8), "plan"),
    ("C Code Stage 1 / Stage 2 (LVL-53, 54) — cần trả lời James OPN-02/03", D(2026, 11, 9), D(2026, 11, 21), "plan"),
    ("C Pipeline 1 người dùng + chạy E2E (LVL-55, 56)", D(2026, 11, 22), D(2026, 12, 6), "plan"),
    ("D Báo cáo Phase 1 + đánh giá Jira (LVL-57, 58)", D(2026, 11, 29), D(2026, 12, 6), "plan"),
]


def draw(ax, rows, fmt, title, now=None):
    for i, (lab, a, b, k) in enumerate(rows):
        ax.barh(i, md.date2num(b) - md.date2num(a), left=md.date2num(a), color=COL[k], height=0.6)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.xaxis_date()
    ax.xaxis.set_major_formatter(md.DateFormatter(fmt))
    ax.set_title(title, fontsize=10, loc="left")
    ax.grid(axis="x", alpha=0.3)
    if now:
        ax.axvline(md.date2num(now), color="red", lw=1)
        ax.text(md.date2num(now), -0.8, " bây giờ", color="red", fontsize=7)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(15, 9.5), gridspec_kw={"height_ratios": [len(TODAY), len(ROAD)]})
draw(a1, TODAY, "%H:%M", "Hôm nay 11/10/2026 — hạn 19:00 (quyết định 18). Số = thứ tự ưu tiên chất lượng", t(13, 30))
a1.set_xlim(md.date2num(t(12, 50)), md.date2num(t(19, 10)))
draw(a2, ROAD, "%d/%m", "Lộ trình end-to-end S1–S4 (quyết định 12; sprint S1 11/10–25/10 · S2 · S3 · S4 đến 06/12)", D(2026, 10, 11, 13, 30))
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COL.values()]
fig.legend(handles, ["xong", "đang làm", "kế hoạch", "GPU chạy", "bị chặn", "Andy / cổng"], loc="upper right", ncol=6, fontsize=8)
fig.text(0.01, 0.005, "LVL-RPT-003 · trạng thái từ Jira LVL 2026-10-11 13:30 · lịch là kế hoạch (V3)", fontsize=7, color="#666")
OUT.mkdir(exist_ok=True)
fig.savefig(OUT / "gantt.png", dpi=150, bbox_inches="tight")
print(OUT / "gantt.png")
