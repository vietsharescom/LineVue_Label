# LVL-EXP-006 — SAM 3 tầng (a) trên đủ 644 mask chuyên gia TRAIN v3 (mở rộng EXP-003, cùng luật)
ID: LVL-EXP-006 | Version: v1.2 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-CS-007 (SL1-4 *"SAM 3 makes masks — Box prompt → mask → OBB"*) · LVL-FID-004 v1.0 · LVL-EXP-003 v1.3 (tầng a ≤ 60 mask / lớp, 379 mask) · Andy #330–#331 hỏi "tại sao không chạy cho dứt điểm" · **Andy #340 duyệt chạy GPU đêm nay ("A rồi B")** · config EXP-003 *"Sửa sau APPROVED = mã EXP mới (AIMS §13.1 E4)"* → mã mới
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): `python scripts/run_exp.py LVL-EXP-006 -- python experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/exp006.py` · thử khô `… exp006.py --fake` | Phần nặng: nháp `projects/hydro_sim/preds/<lớp>/sam3_exp006_a_*.jsonl` (ngoài git)

> **Suy luận, không train.** Không gold, không TEST. Cùng segmenter, cùng cổng licence, cùng luật chấm EXP-003; `run_id` riêng `exp006_a_*` (không đọc lại nháp 60 / lớp của EXP-003).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chạy tầng (a) EXP-003 trên **mọi** mask chuyên gia TRAIN (644 thay 379) để có số trên toàn bộ, không còn câu hỏi "sao chỉ lấy mẫu" |
| Chỉ số | Như EXP-003 C1: IoU mask TB + KTC 95 % (bootstrap cụm theo lỗi vật lý), IoU OBB, hiệu ghép cặp SAM 3 − lấp đầy box · box bao sát − box · 1 điểm − box |
| Đầu vào | 644 mask / 454 khung TRAIN v3 · 3 điều kiện gợi ý từ nhãn chuyên gia |
| Đầu ra | Mask → OBB |
| Độ chính xác | Như EXP-003 (lệch tối đa 0,05 — 1 điểm, deposit): IoU TB box chuyên gia welded 0,70 · broken 0,62 · deposit 0,60 · crushed 0,48 · long scratch 0,36 · bent 0,36 · spaced 0,29 |
| Ổn chưa | **ĐẠT** (C0: 644 × 3 dòng, 0 invalid, mã 0). Kết luận EXP-003 **giữ nguyên**, trừ spaced: SAM 3 − lấp đầy nay +0,04 [−0,06; 0,14] (KTC chứa 0) |
| So với model nào | So với chính EXP-003 tầng (a) (mẫu ≤ 60 / lớp) |
| Cải thiện | Không cần chạy thêm mẫu TRAIN — số lỗi độc lập là giới hạn, không phải số khung. Lỗi dài / mảnh: hướng CONS-022 / FID-007 |

## 1. Mục tiêu
Xác nhận kết luận C1 của EXP-003 trên đủ mask. **Biết trước (thử khô, V0):** số lỗi vật lý độc lập **không tăng** so với EXP-003 (bent 7 · broken 15 · crushed 16 · deposit 25 · long scratch 15 · spaced 37 · welded 9) — phần thêm là nhiều khung hơn của **cùng** lỗi → KTC bootstrap theo lỗi khó hẹp lại; dự kiến **không đổi kết luận**.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Hợp lệ | Cổng licence qua; đủ 644 mask × 3 điều kiện có đúng 1 dòng (`valid` / `invalid`); mã thoát 0 |
| C1 | Theo lớp — **chỉ báo** | Như EXP-003 §2.3 C1; báo cạnh số EXP-003 (379 mask) |

## 3. Cách chạy
`exp003.select_reference(cap = 10⁶)` (mọi mask TRAIN, xếp vòng theo lỗi vật lý, seed 0) → `sam3_run.run` → chấm như `exp003.tier_a`. Thử khô 2026-10-13 (`--fake`, SAM giả — **không phải kết quả**, `results/tier_a_fake.json`): 644 mask, 7 lớp, chạy hết.

## 4. Kết quả
**Báo cáo Word:** [report_v1.2.docx](report_v1.2.docx) — tóm tắt 8 câu + mục **Bằng chứng** ([fig_exp006.py](fig_exp006.py), [fig_evidence_exp006.py](fig_evidence_exp006.py), Word [make_report.py](make_report.py), số đọc từ `results/`). Bản trước: `report_v1.1.docx` (đã xoá 2026-10-16 Andy #445 — git `c809e5a`).

![IoU mask theo lớp: EXP-003 (379 mask) vs EXP-006 (644 mask)](figs/fig1_compare.png)

Chạy 2026-10-13 00:32 → 00:48 (log `runs/LVL-EXP-006/stdout_20261013T043217Z.log`, **mã thoát 0**); `results/tier_a_all.json` (V0). 644 mask, **0 invalid** ở cả 3 điều kiện. IoU mask TB [KTC 95 %] (trong ngoặc: EXP-003, 379 mask):

| Lớp (mask · lỗi) | box chuyên gia | box bao sát (oracle) | 1 điểm (oracle) | SAM 3 − lấp đầy box | 1 điểm − box |
|---|---|---|---|---|---|
| welded (49 · 9) | 0,70 [0,60–0,77] (0,70) | 0,77 (0,77) | 0,43 (0,43) | +0,13 [0,05; 0,22] | −0,26 [−0,44; −0,12] |
| broken (116 · 15) | 0,62 [0,52–0,68] (0,61) | 0,77 (0,76) | 0,54 (0,55) | +0,33 [0,22; 0,40] | −0,08 [−0,13; 0,01] |
| deposit (111 · 25) | 0,60 [0,49–0,71] (0,62) | 0,67 (0,71) | 0,44 (0,49) | +0,18 [0,11; 0,27] | −0,16 [−0,25; −0,06] |
| crushed (70 · 16) | 0,48 [0,39–0,59] (0,49) | 0,55 (0,55) | 0,21 (0,23) | +0,20 [0,12; 0,30] | −0,27 [−0,36; −0,18] |
| long scratch (89 · 15) | 0,36 [0,22–0,53] (0,40) | 0,39 (0,43) | 0,10 (0,11) | +0,23 [0,11; 0,39] | −0,26 [−0,40; −0,15] |
| bent (30 · 7) | 0,36 [0,27–0,43] (0,36) | 0,57 (0,57) | 0,18 (0,18) | +0,02 [−0,05; 0,09] | −0,18 [−0,32; 0,06] |
| spaced (179 · 37) | 0,29 [0,23–0,34] (0,28) | 0,39 (0,38) | 0,22 (0,18) | **+0,04 [−0,06; 0,14]** | −0,07 [−0,17; 0,03] |

- Số lỗi vật lý độc lập **không đổi** (7 · 15 · 16 · 25 · 15 · 37 · 9) → KTC không hẹp hơn đáng kể.

**Bằng chứng theo từng mask (v1.2, Andy #410 — V0 [results/per_mask.json](results/per_mask.json), tính lại từ nháp SAM 3 đã lưu + mask chuyên gia TRAIN, không chạy lại SAM 3, không gold; trung bình tính lại khớp `tier_a_all.json`, lệch 3e-16):**
- [figs/fig2_paired_diff.png](figs/fig2_paired_diff.png) — hiệu ghép cặp + KTC: SAM 3 > tô kín box rõ ở 5 / 7 lớp; 1 điểm < box rõ ở 4 / 7.
- [figs/fig3_distribution.png](figs/fig3_distribution.png) — phân bố từng mask: mọi lớp có mask ≥ 0,85; 6 / 7 lớp có mask < 0,1 (spaced 29, long scratch 25).
- [figs/fig4_shape.png](figs/fig4_shape.png) — **độ phủ mask / box** giải thích tốt hơn độ dài: IoU trung vị 0,21 (< 0,2, n 182) → 0,50 → 0,69 → 0,73 (0,6–1, n 94); tỉ lệ cạnh OBB **không** giải thích (Spearman −0,17). 61 mask tràn ra ngoài box chuyên gia: trung vị 0,22.
- **207 / 644 mask (32 %) box chuyên gia không khớp box bao sát mask (IoU < 0,5)**: SAM 3 trung vị 0,32 (nhóm khớp 0,57); dùng box bao sát → 0,53 → một phần điểm thấp do **gợi ý**, không phải SAM 3.
- [figs/fig5_examples.png](figs/fig5_examples.png) — tốt nhất / trung vị / tệ nhất ở welded, broken, long scratch, spaced: ca tệ welded / broken do box lệch mask (box bao sát → 0,83 / 0,76); long scratch / spaced hỏng cả với box đúng (giới hạn thật với vật mảnh / đứt đoạn).

## 5. Kết luận
| Kết luận | Kết quả |
|---|---|
| C0 | **ĐẠT** |
| C1 | Xác nhận EXP-003: lỗi gọn IoU 0,48–0,70, lỗi dài / mảnh 0,29–0,36. **Sửa một chi tiết:** SAM 3 hơn mốc lấp đầy box rõ ở **5 / 7** lớp (bent, spaced KTC chứa 0), không phải 6 / 7; 1 điểm kém box rõ ở **4 / 7** (crushed, deposit, long scratch, welded) |

## 6. Đánh giá, bài học, giới hạn
- Vẫn là TRAIN (không phải gold); gợi ý lấy từ nhãn chuyên gia (oracle) — như EXP-003 §2.4.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-14 | Sửa nhỏ sau DONE (Andy #410 "thêm hình và chứng minh"): ``fig_evidence_exp006.py`` → ``results/per_mask.json`` + 4 hình (hiệu ghép cặp, phân bố, độ phủ mask / box, ví dụ); phát hiện thêm: 32 % mask box chuyên gia không khớp mask; báo cáo Word v1.2. Không đổi số / kết luận C0–C1 |
| v1.1 | 2026-10-13 | **DONE** — chạy 00:32–00:48, mã 0; §0 / §4 / §5 điền; spaced SAM 3 − lấp đầy KTC chứa 0 (EXP-003 trước: > 0) |
| v1.0 | 2026-10-13 | Kế hoạch + **APPROVED** — Andy #340 "A rồi B"; thử khô `--fake` OK (644 mask, số lỗi độc lập không tăng) |
