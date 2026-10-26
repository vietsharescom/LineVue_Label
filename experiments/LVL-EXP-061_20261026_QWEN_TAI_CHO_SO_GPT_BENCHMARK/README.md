# LVL-EXP-061 — Qwen tại chỗ (slide 3 ô 2): đo hiệu năng chạy local + so độ chính xác box Qwen với model độc quyền (GPT) và RF-DETR trên cùng VALID
ID: LVL-EXP-061 | Version: v0.1 | Status: DRAFT | Date: 2026-10-26
Truy vết: slide James 3 ô 2 (*"Evaluating local open-source VLM alternatives · Focus on Qwen model family · Benchmark local execution performance · Compare bounding box accuracy against proprietary models"*) → **SRS-P1-002 / 003 / 004** (Must) · BO-06 · ADD-08 (Windows 11 + RTX 2060 6 GB) · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) (truy vết slide 3 mục 2; N0 Qwen A11_vote2 — K13, hoãn QĐ 131) · [FID-017](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) F8 (nhánh Qwen) · [FID-008 v1.5](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) §3.11d so sánh **B** "model local tốt hơn GPT S2" (trên `gold_final`) · **QĐ 146** (D8, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · mốc [EXP-041](../LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) (thang Qwen A0–A11) · [EXP-054](../LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/README.md) §4.1 (GPT P1 trên VALID) · [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) · [RPT-032](../../docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §8
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-061 -- python experiments/LVL-EXP-061_20261026_QWEN_TAI_CHO_SO_GPT_BENCHMARK/exp061.py <bước>` | Phần nặng: `runs/LVL-EXP-061/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Trả lời ba yêu cầu Must còn "chưa làm" trong SRS bằng **một bảng công bằng trên cùng VALID**: (1) Qwen họ mới nhất chạy tại chỗ được không, (2) nhanh / tốn bao nhiêu trên máy hiện có, (3) box Qwen so với GPT (độc quyền) và RF-DETR (local không chữ, nguồn chính theo RPT-032) |
| Chỉ số | **Chính (box):** R@10 / P / F1@10 **ghép tâm 1–1**, một lớp `defect`, VALID 15 ảnh / 172 vết, KTC bootstrap theo video (FID-018 §3.4.2) · báo kèm F1 @ IoU 0,3 / 0,5 (E10) · **hiệu năng (SRS-P1-003):** giây / ảnh (trung vị, p90), VRAM đỉnh, thời gian nạp model, theo cấu hình lượng tử |
| Đầu vào | VALID khoá (sha `52f1a1e1…`, chưa dùng cho Qwen tìm vùng) · khung cắt cáp S2 có sẵn · Qwen3-VL 2B / 4B (NF4 — như EXP-041) · GPT P1 cả dải = `runs/LVL-EXP-054/B1_P1.json` (0 USD thêm) · RF-DETR = cấu hình khoá D1 |
| Đầu ra | `results/score_valid.json` · `results/benchmark.json` · hình so ba nguồn |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | GPT P1 (độc quyền) · RF-DETR ô dải cáp (local) — cùng ảnh, cùng thước |
| Cải thiện | Qwen thua rõ → ghi kết luận cho SRS-P1-002 / 004, giữ Qwen ở vai kiểm lần hai (QĐ 109 / 136); thắng → xét vào N4 |

## 1. Mục tiêu
Slide 3 ô 2. Qwen đã thử nhiều lần (EXP-017 / 018 / 036 / 041 / 044 / 049) nhưng **chưa có bảng nào so box Qwen với GPT trên cùng ảnh, cùng thước hiện hành** và chưa có số hiệu năng chuẩn hoá → SRS-P1-002…004 vẫn ghi "chưa làm". FID-018 §3.4.7 **không** mở lại hướng Qwen tự tìm vùng để **chọn nguồn** — EXP này chỉ **đo và báo** (yêu cầu slide), không dò thêm cấu hình.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Nhánh (khoá, không dò):**

| Nhánh | Mô tả | Nguồn cấu hình |
|---|---|---|
| Q-A11 | Qwen3-VL-4B NF4, cấu hình tốt nhất thang EXP-041 **A11_vote2** (A3 + A8 + A10 + A9, ≥ 2 nguồn) trên dải cáp | EXP-041 (tham số hoá nhận danh sách ảnh + khung cáp VALID — K13) |
| Q-P1 | Qwen3-VL-4B NF4 hỏi **cùng prompt P1 vòng 2** như GPT (box JSON 0–1000) trên dải cáp | EXP-054 `base_cfgs` P1 — so thẳng "cùng câu hỏi, khác model" |
| Q-P1-2B | như Q-P1, Qwen3-VL-2B NF4 | đo hiệu năng / độ chính xác theo cỡ |
| GPT P1 (mốc độc quyền) | box đã có (EXP-054 B1) | 0 lượt mới |
| RF-DETR (mốc local) | cấu hình khoá D1 | EXP-056 |

**2.2 Tiêu chí (mô tả + luật 2b để đọc, không chọn nguồn):**

| Tiêu chí | Chỉ số | Luật | Đơn vị |
|---|---|---|---|
| P1-004 so box | ΔR@10 / ΔF1@10 ghép cặp Qwen − GPT P1 | luật 2b (FID-018 §3.4.2) chỉ để **đọc** "không thua rõ / thua rõ"; KTC theo video báo kèm | vết |
| P1-003 hiệu năng | giây / ảnh, VRAM đỉnh mỗi nhánh | báo; ghi "chạy được trên RTX 2060 6 GB" khi VRAM < 6 GB, không OOM | ảnh |
| P1-002 đánh giá | tổng hợp hai dòng trên + lỗi định dạng / ảnh 0 box | báo | ảnh |

Không tuyên bố "Qwen tốt hơn GPT" trên VALID (đã dùng chọn cấu hình vòng 2) — so sánh **B** chính thức nằm trên `gold_final` (FID-008 §3.11d, một lần, khi gold có).
**2.3 Giới hạn:** VALID 15 ảnh / 3 video · Qwen-P1 dùng prompt viết cho GPT (có thể bất lợi cho Qwen — ghi) · EXP-041 A11 chọn trên gold v1 dev (lạc quan) · GPU 6 GB: chỉ NF4.

## 3. Cách chạy (code viết sau khi duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `prep` | CPU | manifest VALID + khung cáp + prompt P1 (hash) + cấu hình A11 | `results/prep.json` |
| `qwen --arm …` | GPU | chạy từng nhánh tuần tự, ghi giây / ảnh + VRAM | `runs/LVL-EXP-061/preds_*.json` · `results/benchmark.json` |
| `score` | CPU | ba nguồn cùng thước | `results/score_valid.json` + hình |

Chi phí (V3): GPU ~30–60 phút (3 nhánh × 15 ảnh; A11 nhiều lượt / ảnh) · 0 USD · Andy 0 công.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
- Không QLoRA / không dò prompt Qwen (FID-018 §3.4.7; RPT-032 "không đề xuất") · không gọi GPT thêm (dùng lại B1).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D8; SRS-P1-002…004) — chờ Andy duyệt (mở lại K13 / QĐ 131 hoãn) |
