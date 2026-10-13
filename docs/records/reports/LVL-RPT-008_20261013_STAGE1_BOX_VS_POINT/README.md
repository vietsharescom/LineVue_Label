# LVL-RPT-008 — Báo cáo gộp EXP-005 + EXP-008: nháp Stage 1 bằng BOX và bằng ĐIỂM (Qwen3-VL → SAM 3) trên cùng 20 khung DEV
ID: LVL-RPT-008 | Version: v1.0 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-CS-006 (SL1-3 *"Boxes or points"*) · SRS-CS-007 · SRS-ST1-002 / 003 / 004 · FID-002 v1.1 · FID-006 v1.2 §3.4–3.5 · LVL-EXP-005 v1.3 · LVL-EXP-008 v1.1 · LVL-EXP-006 v1.1 (mốc chuyên gia) · **Andy #349** ("gộp thành báo cáo ngay")
Owner: Andy Phan | Author: Claude

**Báo cáo Word:** [LVL-RPT-008_STAGE1_BOX_VS_POINT_v1.0.docx](LVL-RPT-008_STAGE1_BOX_VS_POINT_v1.0.docx) — 5 trang, trình tự (Andy #350): **1. Đầu vào** (20 khung DEV ⊂ TRAIN v3 hydro_sim) → **2. Phần 1: Qwen trả box / điểm** (trúng · sót · thừa, Recall / Precision — [qwen_only.py](qwen_only.py), `results/qwen_only.json`) → **3. Phần 2: SAM 3 nhận box / điểm** (mask, nháp, thao tác) → **4. Kết luận**.

![Phần 1 — Qwen riêng: trúng · sót · thừa, box vs điểm](figs/fig0_qwen_only.png)

Hình phần 2: ![Thao tác theo lớp, box và điểm cạnh nhau](figs/fig1_box_vs_point_ops.png) ([fig_rpt008.py](fig_rpt008.py)); hình chứng minh dùng lại từ EXP-005 (`figs/fig3_same_object.png`, `figs/fig4_examples.png`). Word: [make_report.py](make_report.py) — số đọc từ `results/` của EXP-005 / 006 / 008 và `runs/` (V0).

## Kết luận ngắn
**Phần 1 — Qwen riêng** (ghép 1-1 trong lớp; box trúng IoU ≥ 0,3, điểm trúng khi nằm trong box chuyên gia; V0):

| Cách | Đã trả | Trúng | Sót | Thừa | Recall | Precision |
|---|---|---|---|---|---|---|
| 2B · box | 143 | 5 | 15 | 138 | 25 % | 3 % |
| 2B · điểm | 110 (+32 lượt hỏng) | 11 | 9 | 99 | 55 % | 10 % |
| 4B · box | 114 | 5 | 15 | 109 | 25 % | 4 % |
| 4B · điểm | 168 | 14 | 6 | 154 | 70 % | 8 % |

**Phần 2 — SAM 3:**

| | Nhánh BOX (EXP-005) | Nhánh ĐIỂM (EXP-008) |
|---|---|---|
| Qwen trả (2B / 4B) | 143 / 114 box | 110 (+32 lượt hỏng) / 168 điểm |
| Lỗi thật trỏ trúng (/ 20) | 5 / 5 | 11 / 14 |
| Thao tác (gán từ đầu = 20) | 153 / 126 | 124 / 177 |
| ACCEPT | 0 / 0 | 0 / 0 |
| Hỏng ở | **Qwen** (box sai chỗ / bao cả cáp, không nói “không có”) | **SAM 3** (điểm đúng chỗ → mask cả cáp) |

Cùng 8 lỗi có mask, cùng SAM 3: box chuyên gia 0,48 · box Qwen 0,31 · điểm Qwen 0,09 · điểm chuyên gia 0,08 (mask IoU TB). Giới hạn: 20 khung DEV, mô tả; chưa có thời gian người.

## Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-13 | Gộp EXP-005 + EXP-008 (+ mốc EXP-006) thành một báo cáo — Andy #349; viết lại theo trình tự đầu vào → Qwen → SAM 3 + thêm đánh giá Qwen riêng box vs điểm (Andy #350) |
