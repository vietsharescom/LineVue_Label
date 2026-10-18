# LVL-EXP-030 — P0a audit AUROC 0,71 (baseline chỉ lượt / chỉ nền / chỉ mask) + P0s audit tách cáp + kiểm nhiễm `hold`
ID: LVL-EXP-030 | Version: v1.2 | Status: DONE | Date: 2026-10-18
Truy vết: [LVL-FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.0 APPROVED §3.5 (P0a, P0s), §3.1 (lịch sử `hold`, ngưỡng từ 10 % good để riêng), §3.4 (chỉ số) · QĐ 38 · **QĐ 39** (kết quả của EXP này) · SRS-P1-002 · SRS-CS-005 · D-09 · LVL-DS-002 · so EXP-022 (B2b 0,71)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-030 -- python experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/exp030.py` (thử khô `--limit 6`; phần CPU `--part p0s` / `--part exposure`) · mốc trong lượt `within_run.py` · hình `make_figs.py` | Phần nặng: `runs/LVL-EXP-030/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Kiểm AUROC 0,71 (EXP-022 B2b) có phải do **lượt / nền / hình mask cáp** chứ không phải do vết lỗi; kiểm tách cáp; kiểm ảnh `hold` đã lộ chưa — **trước** khi tối ưu P1 |
| Chỉ số | Cấp ảnh (bảng E10): **AUROC** + KTC 95 % bootstrap theo nhóm; Δ AUROC ghép cặp; AUROC trong từng lượt; FP vị trí trên good (phụ) |
| Đầu vào | `train_dev` 296 ảnh (157 lỗi · 139 good, 14 lượt); bộ nhớ 526 good `train_fit`; bộ cáp `data/clean/LineVue_v1_cable/` (EXP-022); Qwen3-VL 2B "mắt" |
| Đầu ra | điểm từng ảnh mỗi biến thể; `results/metrics.json`, `auroc_within.json`, `hold_exposure.json`; ảnh P0s để Andy chấm |
| Độ chính xác | A 0,604 (0,52–0,69) · **chỉ biết lượt 0,843** (0,74–0,93) · chỉ nền 0,411 · chỉ mask 0,383 · A_legacy 0,708 · **A trong lượt 0,612** (0,51–0,74) |
| Ổn chưa | **ĐẠT** tiêu chí hợp lệ C0 (296 / 296 ảnh chấm được, VRAM ≤ 6 GB). Phát hiện chính: **AUROC gộp đo "ảnh thuộc lượt nào" nhiều hơn đo lỗi** |
| So với | EXP-022 B2b 0,71 — tái lập 0,708 (`A_legacy`) |
| Cải thiện | Đổi chỉ số chính sang **AUROC trong lượt** (đã chốt QĐ 39) · Andy chấm P0s · thử encoder khác (FID-013) |

## 1. Mục tiêu
1. Đo 3 baseline "lười" của FID-012 §3.5 — **chỉ biết lượt**, **chỉ nền**, **chỉ hình mask** — so với detector **A**. Nếu baseline lười đạt gần A thì AUROC của A không chứng minh được A thấy lỗi.
2. P0s: ảnh ghép để Andy chấm tách cáp (mask SAM 3 có đúng cáp không).
3. Kiểm ảnh `hold` (tập validation) đã bị nhìn thấy trong báo cáo cũ chưa.

## 2. Kế hoạch + tiêu chí đạt (chốt trước khi chạy)
**Các biến thể** (ảnh minh hoạ: Hình 1, §4.1):
| Biến thể | Ảnh đưa vào Qwen | Điểm ảnh tính trên | Ý nghĩa |
|---|---|---|---|
| **A** (detector FID-012) | **bgfill**: giữ cáp, ngoài mask cáp nới 12 px tô xám 128 | top 1 % token **trong** mask cáp | detector thật |
| A_legacy | bgfill | top 1 % **mọi** token (cách EXP-022) | tái lập 0,71 cũ |
| bg_only | ảnh gốc, **cáp tô xám**, giữ nền | token **ngoài** mask | nếu cao → điểm đến từ nền |
| mask_only | chỉ hình mask (cáp xám 160 trên nền 128) | mọi token | nếu cao → điểm đến từ hình / vị trí cáp |
| **run_rate** (chỉ biết lượt) | **không dùng ảnh** | điểm = **tỉ lệ ảnh lỗi của lượt đó trong `train_fit`** | nếu cao → nhãn gắn với lượt |
Bộ nhớ kNN (A / A_legacy / bg_only / mask_only): 526 good `train_fit` (đã trừ **58 good để riêng**), 10 % token / ảnh, seed 0; điểm token = 1 − cos tới token gần nhất.

| Tiêu chí | Chỉ số (E10) | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 hợp lệ | số ảnh có `status`; VRAM; sha256 danh sách 58 good | 296 / 296; ≤ 6 GB; có ghi | ảnh |
| P0a (không cổng cứng — FID-012 §4) | AUROC + KTC; Δ A − baseline ghép cặp | **không có ngưỡng "đạt"** — kết quả để Andy quyết | ảnh; bootstrap theo nhóm `physical_unit_id` |
| Vị trí (phụ) | FP vị trí trên good | báo số | ảnh good |

## 3. Cách chạy
`exp030.py` dùng `lvl.stage0` + `lvl.vlm_run.load` (Qwen/Qwen3-VL-2B-Instruct fp16, max_pixels 1.016.064 → lưới 42 × 23 token); "mắt" = `model.model.visual`, `pooler_output` sau gộp 2 × 2. Dữ liệu: phép chia v4 (LVL-DS-002). Chạy 2026-10-18T02:28Z, mã 0 (`RUN_INFO.json`, log `runs/LVL-EXP-030/stdout_20261018T022833Z.log`).

## 4. Kết quả (V0 — `results/metrics.json`, `results/auroc_within.json`, `results/hold_exposure.json`, `results/drafts_A_train_dev.jsonl`)
### 4.1 Ảnh đầu vào từng biến thể
![Hình 1 — ảnh đưa vào Qwen của từng biến thể](figs/p0a_inputs.png)
Cùng một ảnh lỗi và một ảnh good (lượt `inspection_19`). **run_rate không nhìn ảnh nào.**

### 4.2 Vì sao "chỉ biết lượt" đạt AUROC 0,843
![Hình 2 — thành phần nhãn từng lượt dev và điểm run_rate](figs/p0a_run_rate.png)
- Trái: mỗi lượt (video) có bao nhiêu ảnh lỗi (cam) / good (xanh) trong `train_dev`. **9 / 14 lượt chỉ có một nhãn**: 3 lượt toàn lỗi, 6 lượt toàn good. Tổng 55 / 157 ảnh lỗi và 65 / 139 ảnh good dev nằm trong lượt một nhãn.
- Phải: điểm run_rate = tỉ lệ lỗi của lượt **trong `train_fit`**. Cả 3 lượt toàn lỗi ở dev đều có tỉ lệ lỗi 1,00 ở `train_fit`; 5 / 6 lượt toàn good có 0,00 (riêng `inspection_09` 0,65).
- → Chỉ cần biết "ảnh thuộc lượt nào" là xếp hạng đúng phần lớn ảnh: **AUROC gộp 0,843 mà không nhìn ảnh**. Detector nào học được "đặc điểm của lượt" (ánh sáng, nền, camera) cũng được điểm cao mà không cần thấy vết lỗi.

### 4.3 AUROC các biến thể và AUROC trong lượt
![Hình 3 — AUROC gộp các biến thể và AUROC trong từng lượt](figs/p0a_auroc.png)
| Biến thể | AUROC gộp | KTC 95 % (nhóm) | Δ = A − biến thể (KTC ghép cặp) | Spearman với A |
|---|---|---|---|---|
| **A** | **0,604** | 0,52–0,69 | — | — |
| A_legacy | 0,708 | 0,58–0,83 | −0,104 (−0,175 – −0,024) | 0,63 |
| bg_only | 0,411 | 0,33–0,50 | +0,194 (0,065 – 0,317) | −0,02 |
| mask_only | 0,383 | 0,29–0,49 | +0,221 (0,115 – 0,325) | 0,03 |
| **run_rate (chỉ biết lượt)** | **0,843** | 0,74–0,93 | **−0,239** (−0,337 – −0,123) | 0,15 |
- **AUROC trong lượt** (chỉ so ảnh lỗi với ảnh good **cùng lượt** — loại hẳn lợi thế "biết lượt"): A = **0,612** (KTC 0,514–0,736), tính trên 5 / 14 lượt có đủ 2 nhãn, trọng số theo số nhóm (`results/auroc_within.json`, sinh bằng `within_run.py`). Từng lượt: insp_19 0,69 (n 65) · insp_04 0,61 (27) · insp_05 0,52 (35) · insp_29 0,52 (43) · insp_40 1,00 (n 6 — quá ít).
- A_legacy tái lập 0,71 của EXP-022 (0,708) → code đúng.
- Vùng (A): ngưỡng từ 58 good để riêng = 0,1025; **FP vị trí trên good = 34 / 139 (24,5 %)**.

### 4.4 P0s — ảnh ghép để Andy chấm tách cáp (`results/p0s_review.csv`: cột "đạt 1 / 0", "lỗi")
![P0s-random — 40 ảnh ngẫu nhiên phân tầng theo lượt (xanh lá = viền mask cáp, đỏ = box Qwen)](figs/p0s_random.png)

![P0s-challenge — ca khó (cờ SAM 3, mask nhỏ / lớn nhất, old_defect_folder)](figs/p0s_challenge.png)

### 4.5 Nhiễm `hold` (`results/hold_exposure.json`)
122 nhóm `hold`: **111 `unseen`**, **11 `seen_image`** (16 ảnh `hold` có tên trong tệp chữ `docs/` / `experiments/` — báo cáo cũ), 0 `used_for_decision` (chưa EXP nào chấm `hold`).

## 5. Kết luận: ĐẠT (C0 hợp lệ). P0 không cổng cứng
1. **AUROC gộp trên LineVue chủ yếu đo "ảnh thuộc lượt nào"**: chỉ biết lượt đạt 0,843, cao hơn mọi detector → **AUROC gộp không dùng để chọn cấu hình**.
2. **Detector A không đơn thuần "đoán lượt"** (Spearman với run_rate 0,15) và **không dựa vào nền / hình mask** (chỉ nền 0,41, chỉ mask 0,38 — đều < 0,5). Tín hiệu A có thật nhưng **yếu**: trong lượt 0,612.
3. **Một phần 0,71 cũ đến từ token ngoài mask cáp** (viền xám / sát mép): chỉ tính trong mask → 0,60.
4. `hold`: 111 / 122 nhóm sạch → pha V báo riêng 111 nhóm này.
→ Andy quyết **QĐ 39** (#754): chỉ số chính cấp ảnh = **AUROC trong lượt**; AUROC gộp chỉ tham khảo, luôn kèm mốc "chỉ biết lượt" 0,843.

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Nếu không đo baseline "chỉ biết lượt" thì 0,71 đã bị hiểu là tín hiệu lỗi. Bài học: **mọi bảng AUROC LineVue kèm mốc chỉ lượt + AUROC trong lượt**.
- **Vì sao không dùng AUROC gộp có hiệu chỉnh** (vd. trừ điểm trung bình theo lượt): cần biết lượt lúc suy luận và vẫn lẫn với nhãn; AUROC trong lượt đơn giản, không tham số, đúng câu hỏi "trong cùng điều kiện quay, ảnh lỗi có điểm cao hơn ảnh good không".
- **Vì sao không bỏ lượt một nhãn khỏi dữ liệu**: chúng vẫn dùng được cho bộ nhớ / vị trí; chỉ không dùng cho AUROC trong lượt.
- Giới hạn: chỉ 5 lượt có đủ 2 nhãn → KTC rộng; nhãn khách nhiễu (V3).
- AUROC chỉ nền / chỉ mask < 0,5: lượt chỉ có good (old_video, insp_15) có nền đa dạng hơn → "lạ" hơn bộ nhớ → điểm cao trên ảnh good (V3).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-18 | Andy #771 "báo cáo viết không theo mẫu chuẩn, khg có hình ảnh minh hoạ khó hiểu": viết lại theo EXP_TEMPLATE (§0 đủ dòng, §2 bảng tiêu chí, §4 thứ tự 4.1–4.5, §6 "vì sao không chọn phương án khác") + **3 hình** (`make_figs.py`: ảnh đầu vào từng biến thể, thành phần nhãn từng lượt + điểm run_rate, AUROC gộp + trong lượt); thêm AUROC trong lượt vào §0 / §4; Word `report_v1.2.docx`. Không đổi kết quả |
| v1.1 (bổ sung) | 2026-10-17 | #761: ghi mốc AUROC trong lượt vào `results/auroc_within.json` bằng `within_run.py` |
| v1.1 | 2026-10-17 | **DONE** — chạy mã 0; bảng P0a, nhiễm hold, kết luận; Word `report_v1.1.docx` |
| v1.0 | 2026-10-17 | **APPROVED** — Andy #746 (duyệt chạy); thử khô 8 ảnh |
| v0.1 | 2026-10-17 | Kế hoạch theo FID-012 v1.0 §3.5 |
