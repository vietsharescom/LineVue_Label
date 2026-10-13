# LVL-EXP-006 — SAM 3 tầng (a) trên đủ 644 mask chuyên gia TRAIN v3 (mở rộng EXP-003, cùng luật)
ID: LVL-EXP-006 | Version: v1.0 | Status: APPROVED | Date: 2026-10-13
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
| Độ chính xác | (điền sau khi chạy) |
| Ổn chưa | (điền sau khi chạy) — EXP **ĐẠT** khi C0 đạt |
| So với model nào | So với chính EXP-003 tầng (a) (mẫu ≤ 60 / lớp) |
| Cải thiện | (điền sau khi chạy) |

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
(điền sau khi chạy)

## 5. Kết luận
(điền sau khi chạy)

## 6. Đánh giá, bài học, giới hạn
- Vẫn là TRAIN (không phải gold); gợi ý lấy từ nhãn chuyên gia (oracle) — như EXP-003 §2.4.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-13 | Kế hoạch + **APPROVED** — Andy #340 "A rồi B"; thử khô `--fake` OK (644 mask, số lỗi độc lập không tăng) |
