# LVL-EXP-030 — P0a audit AUROC 0,71 (baseline chỉ lượt / chỉ nền / chỉ mask) + P0s audit tách cáp + kiểm nhiễm `hold`
ID: LVL-EXP-030 | Version: v1.1 | Status: DONE | Date: 2026-10-17
Truy vết: [LVL-FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.0 APPROVED §3.5 (P0a, P0s), §3.1 (lịch sử `hold`, ngưỡng từ 10 % good để riêng), §3.4 (chỉ số) · QĐ 38 · SRS-P1-002 · SRS-CS-005 · D-09 · LVL-DS-002 · so EXP-022 (B2b 0,71)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-030 -- python experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/exp030.py` (thử khô `--limit 6`; phần CPU `--part p0s` / `--part exposure`) | Phần nặng: `runs/LVL-EXP-030/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | AUROC 0,71 (B2b) có phải một phần do **lượt / nền / hình mask cáp** không; tách cáp có đáng tin không; ảnh `hold` đã lộ chưa — **trước** mọi tối ưu P1 |
| Chỉ số | E10 cấp ảnh: **AUROC** (KTC 95 % bootstrap theo nhóm) từng biến thể · **Δ AUROC** A − baseline (KTC ghép cặp theo nhóm) · Spearman điểm A vs baseline · AUROC trong từng lượt có 2 nhãn (lượt 1 nhãn = "undefined") · số ảnh / nhóm dev ở lượt 1 nhãn · FP vị trí trên good (A) · P0s: tỉ lệ đạt (Andy xem) · nhiễm `hold`: số nhóm theo loại |
| Đầu vào | bộ cáp `data/clean/LineVue_v1_cable/` (bgfill + mask nới, cache EXP-022) · ảnh nguồn theo `cable_map_full.csv` · phép chia v4 · Qwen3-VL 2B "mắt" |
| Đầu ra | `results/metrics.json`, `results/heldout_good.txt` (+ sha256), `results/hold_exposure.json`, `figs/p0s_*.png` |
| Độ chính xác | A 0,604 (0,52–0,69) · A_legacy 0,708 · chỉ nền 0,411 · chỉ mask 0,383 · **chỉ lượt 0,843** (0,74–0,93) · AUROC trong lượt (A) 0,52–0,69 · FP vị trí good 24,5 % · `hold` 111 / 122 nhóm sạch |
| Ổn chưa | **C0 đạt** (296 / 296 `scored`, mã 0). Kết quả: **AUROC gộp bị chi phối bởi lượt** (chỉ lượt 0,84 > mọi detector) → đề xuất đổi chỉ số chính sang AUROC trong lượt (Andy quyết) |
| So với | EXP-022 B2b 0,71 (biến thể `A_legacy` tái lập cách tính cũ) |
| Cải thiện | — |

## 1. Mục tiêu
1. Đo các baseline P0a đúng FID-012 §3.5: **chỉ lượt** (không GPU), **chỉ nền**, **chỉ mask**; so với **A** (định nghĩa mới: top 1 % token **trong mask cáp**) và **A_legacy** (cách EXP-022: mọi token).
2. P0s: ảnh ghép **P0s-random** (40 ảnh, phân tầng theo lượt, seed) + **P0s-challenge** (ca khó, chỉ vai trò được phép) để Andy chấm tách cáp.
3. Kiểm nhiễm `hold` theo nhóm (tìm tên ảnh / "insp_NN fNNN" trong tệp chữ của `docs/` + `experiments/`).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Biến thể | Ảnh vào "mắt" | Vùng tính điểm ảnh | Bộ nhớ kNN |
|---|---|---|---|
| A | bgfill (thay nền xám) | token trong mask cáp | token cùng biến thể của good `train_fit` **trừ 10 % để riêng**, lấy 10 % token / ảnh, seed 0 |
| A_legacy | bgfill | mọi token | như trên |
| bg_only | ảnh nguồn, **cáp (mask nới) tô xám 128**, giữ nền | token **ngoài** mask | như trên (ảnh bg_only của good) |
| mask_only | cáp xám 160 trên nền 128 (giữ toạ độ / hình / hướng mask) | mọi token | như trên |
| run_rate | — | — | tỉ lệ `anomaly` của lượt trong `train_fit` |
- Chấm trên **`train_dev` 296 ảnh** (nhãn khách); nhóm = `physical_unit_id`; bootstrap 1.000, seed 0.
- Ngưỡng vùng (A) = phân vị 99 token đã làm mượt trên **10 % good để riêng** (FID-012 §3.6), lưu vào `metrics.json`; FP vị trí trên good dev.
- **Không có ngưỡng "đạt"** (FID-012 §4: P0 không cổng cứng). Kết quả → Andy quyết có sửa tiền xử lý trước P1 không.
- C0 hợp lệ: mọi ảnh dev có `status`; ảnh không `scored` giữ trong mẫu số và báo riêng; VRAM ≤ 6 GB; ghi sha256 danh sách 10 % good.

## 3. Cách chạy
`exp030.py` dùng `lvl.stage0` (FID-012) + `lvl.vlm_run.load`; trích đặc trưng "mắt" Qwen như EXP-021 (`model.model.visual`, `pooler_output` sau gộp 2 × 2). Ước (V3): 4 biến thể GPU × (529 good bộ nhớ + 57 để riêng + 296 dev) ≈ 3.500 lượt encoder → ~20–40 phút.

## 4. Kết quả (V0 — `results/metrics.json`, `results/hold_exposure.json`, `results/drafts_A_train_dev.jsonl`; log `runs/LVL-EXP-030/stdout_20261018T022833Z.log`; `RUN_INFO.json` mã 0)
### 4.1 P0a — AUROC `train_dev` 296 ảnh (mọi ảnh `scored`; bộ nhớ 526 good, để riêng 58 good)
| Biến thể | AUROC | KTC 95 % (nhóm) | Δ = A − biến thể (KTC ghép cặp) | Spearman với A |
|---|---|---|---|---|
| **A** (FID-012: top 1 % token **trong mask cáp**) | **0,604** | 0,52–0,69 | — | — |
| A_legacy (cách EXP-022: mọi token) | 0,708 | 0,58–0,83 | **−0,104** (−0,175 – −0,024) | 0,63 |
| bg_only (chỉ nền, cáp tô xám) | 0,411 | 0,33–0,50 | +0,194 (0,065 – 0,317) | −0,02 |
| mask_only (chỉ hình mask) | 0,383 | 0,29–0,49 | +0,221 (0,115 – 0,325) | 0,03 |
| **run_rate (chỉ biết lượt)** | **0,843** | 0,74–0,93 | **−0,239** (−0,337 – −0,123) | 0,15 |
- **A_legacy tái lập 0,71** của EXP-022 (0,708) → code đúng.
- **Lượt một nhãn trong dev:** lỗi — insp_20 (17), insp_47 (31), old_defect_folder (7) · good — insp_09 (6, dev chỉ có good), insp_15 (18), old_video 1–4 (41).
- **AUROC trong từng lượt có cả 2 nhãn (A):** insp_04 0,61 (n 27) · insp_05 0,52 (35) · insp_19 0,69 (65) · insp_29 0,52 (43) · insp_40 1,00 (6 — quá ít); các lượt khác "undefined".
- **AUROC trong lượt (QĐ 39, tính sau khi chạy từ `results/drafts_A_train_dev.jsonl` bằng `stage0.auroc_within_runs`, V0):** A = **0,612** (KTC 0,51–0,74), 5 lượt có đủ 2 nhãn, trọng số theo nhóm — đây là **mốc chính** cho FID-012 P1 / FID-013 E1.
- **Vùng (A):** ngưỡng từ 58 good để riêng = 0,1025; **FP vị trí trên good = 34 / 139 (24,5 %)**.

### 4.3 Nhiễm `hold` (`results/hold_exposure.json`)
122 nhóm `hold`: **111 `unseen`**, **11 `seen_image`** (16 ảnh `hold` có tên trong tệp chữ `docs/` / `experiments/` — báo cáo cũ), 0 `used_for_decision` (chưa EXP nào chấm `hold`).
### 4.2 P0s — ảnh ghép để Andy chấm tách cáp (`results/p0s_review.csv`: cột "đạt 1 / 0", "lỗi")
![P0s-random — 40 ảnh ngẫu nhiên phân tầng theo lượt (xanh lá = viền mask cáp, đỏ = box Qwen)](figs/p0s_random.png)

![P0s-challenge — ca khó (cờ SAM 3, mask nhỏ / lớn nhất, old_defect_folder)](figs/p0s_challenge.png)
## 5. Kết luận: ĐẠT (tiêu chí C0 hợp lệ — 296 / 296 ảnh `scored`, VRAM ≤ 6 GB, sha256 danh sách 10 % good ghi). P0 không cổng cứng — nội dung dưới để Andy quyết
**ĐẠT** (C0). Nội dung:

1. **Chỉ biết lượt đã cho AUROC 0,84 — cao hơn mọi detector** (A 0,60; A_legacy 0,71). Trên `train_dev`, **AUROC gộp chủ yếu đo "ảnh thuộc lượt nào"**, vì 55 / 157 ảnh lỗi và 65 / 139 ảnh good dev nằm ở lượt chỉ một nhãn (V0). → **AUROC gộp không dùng được làm chỉ số chọn biến thể.**
2. **Detector A không phải đang "đoán lượt"**: Spearman A với run_rate chỉ 0,15; chỉ nền 0,41 và chỉ mask 0,38 (≤ 0,5) → nền và hình mask **không** mang tín hiệu nhãn theo chiều dương. Tín hiệu A có thật nhưng **yếu**: AUROC **trong lượt** 0,52–0,69 (4 lượt đủ cỡ).
3. **Một phần 0,71 cũ đến từ token ngoài mask cáp** (viền xám / sát mép): chỉ tính trong mask → 0,60 (Δ −0,10, KTC không chứa 0). Khớp EXP-022 (chỉ ô trên cáp 0,67).
4. `hold`: 111 / 122 nhóm sạch; 11 nhóm đã có ảnh xuất hiện trong báo cáo cũ → pha V báo riêng 111 nhóm sạch.
**Đề xuất cho Andy (V3, chưa phải quyết định):** đổi chỉ số cấp ảnh chính của FID-012 P1 / FID-013 E1 từ AUROC gộp sang **AUROC trong lượt** (trung bình các lượt có đủ 2 nhãn, trọng số theo số nhóm) + pointing hit; báo AUROC gộp chỉ để tham khảo cùng mốc run_rate 0,84.

## 6. Đánh giá, bài học
- P0 đáng giá: nếu không đo baseline "chỉ lượt" thì 0,71 đã bị coi là tín hiệu lỗi. Bài học: **mọi bảng AUROC LineVue phải kèm mốc "chỉ lượt" và AUROC trong lượt.**
- AUROC chỉ nền / chỉ mask < 0,5: lượt chỉ có good (old_video, insp_15) có nền đa dạng hơn (cây bụi, xe — RPT-012 §2.2) → "lạ" hơn bộ nhớ → điểm cao trên ảnh good (V3).
- P0s (ảnh ghép) chờ Andy chấm `results/p0s_review.csv`.
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-17 | **DONE** — chạy mã 0; bảng P0a, nhiễm hold, kết luận: chỉ lượt 0,84 > A 0,60 / A_legacy 0,71 → AUROC gộp không dùng chọn biến thể; Word `report_v1.1.docx` |
| v1.0 | 2026-10-17 | **APPROVED** — Andy #746 "tôi muốn chạy… rồi tôi đi ngủ" (= duyệt chạy); thử khô 8 ảnh trước đó chạy được (số không ý nghĩa) |
| v0.1 | 2026-10-17 | Kế hoạch theo FID-012 v1.0 §3.5 (Andy #744 duyệt FID cho code); chờ Andy "ok" chạy |
