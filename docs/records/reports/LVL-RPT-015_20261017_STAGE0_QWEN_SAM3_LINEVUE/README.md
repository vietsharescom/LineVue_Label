# LVL-RPT-015 — Stage 0 LineVue chỉ với Qwen + SAM 3: Phương án A (hỏi bằng chữ) và B (so với ảnh tốt)
ID: LVL-RPT-015 | Version: v0.14 | Status: DRAFT | Date: 2026-10-17
Truy vết: Andy tin #696–#699 ([nguồn](../../source/20261017_andy_review_pipeline_ke_hoach.md) — review toàn pipeline + kế hoạch, §8–§9) · [3 slide James](../../source/20261009_james_slides/all.jpg) · SRS-P1-002 / 003 · SRS-CS-005 / 007 · SRS §5b D-06 / D-08 / D-09 · [LVL-EXP-017](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) v1.7 · [LVL-EXP-018](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/README.md) v1.1 · [LVL-EXP-021](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/README.md) v1.4 · Andy tin #634 (Stage 0 = Qwen + SAM 3 — [nguồn](../../source/20261017_andy_phuong_an_b_qwen_sam3.md)) · [LVL-RPT-014 §5.1](../LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/README.md) (Phương án A / B) · Andy tin #512 · #646 · AIMS §13.1 E9 (RPT tổng hợp ≥ 2 EXP, trỏ bằng mã) / E10 (chỉ tiêu chuẩn)
Người đọc: Andy (nội bộ). Mọi số V0 — đọc từ `results/` của từng EXP (`EXP-017/results/summary_train_dev.json`, `EXP-018/results/metrics_*.json`, `EXP-021/results/metrics_train_dev.json`); chi tiết theo lượt, ảnh ví dụ, lịch sử nằm ở README từng EXP. Hình tổng hợp: [fig_rpt015.py](fig_rpt015.py).

## Sơ đồ mã (v0.5 — Andy tin #665 / #666; dùng thống nhất trong RPT-014 §5.1, RPT-015, EXP-017 / 018 / 021 / 022)
**Câu hỏi:** Stage 0 LineVue (khách mới — chỉ có ảnh nhãn `anomaly` / `good` + một câu prompt), **chỉ Qwen + SAM 3** (Andy #634): có tìm được ảnh lỗi + vị trí (point + OBB) + tên lỗi không?
- **Loại mã:** **RPT** = báo cáo tổng hợp (RPT-015 là báo cáo này, **không** phải phương án) · **EXP** = một thí nghiệm (kế hoạch + số + Word) · **Phương án** = cách tiếp cận (A, B) · **Biến thể** = A1, A2a… · **Bước** = S0–S4.

| Phương án | Biến thể | Mô tả | Thí nghiệm | Chỉ số chính E10 (`train_dev` 296 ảnh) |
|---|---|---|---|---|
| **A — Hỏi Qwen bằng chữ** (Qwen là bên tìm) | **A1** | prompt chung *"defect on the cable"*, nhãn ép "defect" | EXP-017 | point 2B Youden **0,27** |
| | **A2a** | prompt kiểu khách có gợi ý loại lỗi (#512), Qwen tự đặt tên | EXP-018 (P1) | 2B Youden **0,05** |
| | **A2b** | prompt mở, Qwen tự đặt tên | EXP-018 (P2) | 2B Youden **0,12** |
| **B — So với ảnh tốt** ("mắt" Qwen + kNN là bên tìm; Qwen đặt tên; SAM 3) | **B1** | trên **cả ảnh** | EXP-021 | AUROC **0,48** |
| | **B2a** | trên **dải cáp crop** (xoay ngang) | EXP-022 | AUROC **0,61** |
| | **B2b** | trên ảnh **thay nền xám** (giữ khung) | EXP-022 | AUROC **0,71** · J chéo **0,36** |
| | **B2c-1** | crop + tô **xám** ngoài mask | EXP-023 | AUROC 0,65 |
| | **B2c-2** | crop + tô **xanh lá** tương phản (Andy #682) | EXP-023 | AUROC 0,63 |
| | **B2c-3** | crop + xanh lá + **chuẩn hoá sáng** (CLAHE) | EXP-023 | AUROC 0,61 |
| | (B2 + làm sạch bộ nhớ + gom vùng) | bỏ ô hiếm trong bộ nhớ ảnh tốt r 0–10 %; vùng làm mượt, bỏ viền mask | EXP-024 | làm sạch **không giúp** (r 0: 0,715 / 0,607); **gom vùng phủ đúng vết 3 / 5 + 1 phần** ảnh Andy khoanh (ô lẻ: 0 / 5) |
| — | (B1-DINOv2) | cùng B1 nhưng đặc trưng DINOv2 | EXP-020 | SUPERSEDED — không chạy (Andy #634) |

**Bước trong Phương án B:** **S0** tách cáp (Qwen box + SAM 3 mask; chỉ B2) → **S1** tìm (kNN → điểm ảnh + heatmap → point + OBB) → **S2** Qwen đặt tên vùng → **S3** SAM 3 mask vùng lỗi → **S4** người duyệt.
**Dữ liệu (phép chia v4 bộ sạch 2.230 ảnh):** bộ nhớ "bình thường" = **586 ảnh `good` `train_fit`**; chấm = **296 ảnh `train_dev`** (157 lỗi / 139 tốt) — cùng tập cho mọi biến thể; không dùng 697 ảnh lỗi `train_fit` (B không cần), `hold` 424, đề thi 226.

> **v0.9 — đọc §8 trước:** trạng thái **toàn pipeline** (slide James) trên LineVue + nhận xét; **§9** cái tốt nhất giữ lại từ các EXP lẻ + kế hoạch tiếp (EXP-025 point → box → SAM 3 · EXP-026 gold · EXP-027 tìm + đặt tên lỗi).

## 0. Tóm tắt toàn bộ (4 thí nghiệm đã xong, chỉ Qwen + SAM 3 — v0.6)
**Kết quả chính (v0.6):** **tách cáp (S0) rồi so với ảnh tốt trên ảnh thay nền (B2b, EXP-022): AUROC 0,71** (KTC 0,59–0,83), Youden chéo **0,36** — **lần đầu vượt Qwen hỏi bằng chữ (A1, 0,27)**; từ 0,48 khi so cả ảnh (B1). ⚠ Đây là số **dev** (`train_dev`, đã thử 6 cách trên cùng tập → lạc quan); **chưa chấm validation (`hold`)**. Vị trí (point / OBB) và tên lỗi **chưa dùng được**: vùng rơi vào nền xám, Qwen gọi "normal" 55 / 55.

| Biến thể | EXP | Chỉ số chính E10 | Ghi chú |
|---|---|---|---|
| A1 | 017 | Youden 0,27 | mốc Qwen hỏi bằng chữ |
| A2a / A2b | 018 | Youden 0,05 / 0,12 | prompt khách không giúp |
| B1 | 021 | AUROC 0,48 | so cả ảnh — đo cảnh, không đo lỗi |
| B2a | 022 | AUROC 0,61 (J chéo 0,15) | dải cáp crop |
| **B2b** | 022 | **AUROC 0,71 (J chéo 0,36)** | **thay nền xám — tốt nhất** |

### 0.0 Bảng chi tiết 3 thí nghiệm đầu (v0.2–v0.5)
| Biến thể | EXP | Qwen làm gì | Chỉ số chính E10 (`train_dev` 296 ảnh) | Kết luận |
|---|---|---|---|---|
| **A1** hỏi bằng chữ, prompt chung | 017 | tìm (point / box) | point 2B: P 0,67 / R 0,61 / F1 0,64, FPR 0,33, **Youden 0,27** | tốt nhất tới giờ — chỉ hơn đoán mò một ít |
| **A2a / A2b** hỏi bằng chữ, prompt kiểu khách | 018 | tìm + tự đặt tên | 2B A2a **Youden 0,05** · A2b **0,12** (FPR 0,05); 4B 0,00 | kém hơn A1; tên lặp gợi ý ("dirt") hoặc một từ ("crack") |
| **B1** "mắt" Qwen so với ảnh tốt (cả ảnh) → Qwen đặt tên → SAM 3 | 021 | tìm (vision encoder + kNN) · đặt tên · SAM 3 point + OBB | **AUROC 0,48** (KTC 0,39–0,58) | đoán mò — vùng nóng nằm **trên nền**, chưa tách cáp (S0) |
**Kết luận chung:** với Qwen 2B / 4B + SAM 3, **chưa cách nào tìm lỗi LineVue đủ dùng**. Điều làm được: Qwen **xác nhận** khá tốt (A2 P2 báo nhầm 5 %; B: Qwen gọi đúng 24 / 24 vùng nền là "normal"); SAM 3 → point + OBB chạy đúng kỹ thuật. **Việc phải làm tiếp: crop cáp** (vùng cáp trước mọi phép so), rồi lặp B trên ô cáp.

### 0.1 Tóm tắt Phương án A (EXP-017 + 018)
| Câu hỏi | Trả lời |
|---|---|
| Hỏi gì | Qwen3-VL 2B / 4B chạy tại máy, **chỉ hỏi bằng chữ** (zero-shot, không học từ dữ liệu khách), có nhận ra ảnh lỗi LineVue và **gọi tên lỗi** được không |
| Thử những gì | **EXP-017:** prompt chung *"defect on the cable"*, nhãn ép "defect", dạng point + box · **EXP-018:** prompt **kiểu khách** — P1 câu ví dụ Andy #512 (có gợi ý loại lỗi) và P2 mở (không gợi ý), Qwen **tự đặt tên** |
| Chỉ số (E10) | Cấp ảnh, chỉ có / không (Qwen không trả điểm tin cậy → **không có AUROC**): **P / R / F1** chính + TPR / FPR / **Youden J** + TP / FN / FP / TN + KTC 95 % bootstrap theo nhóm |
| Dữ liệu | Bộ sạch LineVue v1, phép chia v4, **`train_dev` 296 ảnh** (157 lỗi / 139 tốt); nhãn khách `anomaly` / `good` |
| Kết quả chính | Tốt nhất là **EXP-017 point**: 2B P 0,67 / R 0,61 / F1 0,64, báo nhầm 33 %, **Youden 0,27** — chỉ hơn đoán mò một ít. Prompt kiểu khách **kém hơn**: 2B P1 Youden **0,05**, P2 **0,12**; 4B P1 / P2 **0,00** (mẫu 50). Box gần như báo lỗi mọi ảnh |
| Tên lỗi | Không dùng được: P1 lặp từ gợi ý (**dirt** 87, rust 9 — ảnh tốt cũng "dirt" 55); P2 chỉ một từ (**crack** 41); 4B P2 "twisted strands" trên cả ảnh tốt |
| Kết luận | **Phương án A (Qwen vừa tìm vừa đặt tên trên cả ảnh) không đủ cho Stage 0 LineVue.** Một điểm giữ lại: **P2 mở rất ít báo nhầm** (FPR 0,05, P 0,79) → hợp làm bước **xác nhận** |
| Làm gì tiếp | **Phương án B** — [EXP-021](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/README.md) (đang chạy): "mắt" Qwen so với ảnh tốt của khách → điểm số + vị trí; Qwen chỉ đặt tên vùng crop; SAM 3 → point + OBB |

## 1. Câu hỏi và vì sao
Quy trình Stage 0 Andy mô tả (#512): khách mới chỉ đưa ảnh + một câu prompt mô tả lỗi; Qwen nhận dạng, **tự đặt tên**; thống kê tên → đề xuất lớp cho người duyệt. Hai EXP này đo phần **Qwen hỏi bằng chữ** của quy trình đó trên dữ liệu khách thật — gọi là **Phương án A** (RPT-014 §5.1: Qwen là bên tìm lỗi).

## 2. Cách làm (chung cho 2 EXP)
| Mục | EXP-017 | EXP-018 |
|---|---|---|
| Model | Qwen3-VL 2B fp16 · 4B nf4 (Apache-2.0); `max_pixels` 1.016.064 (ảnh 1920 × 1080 → 1344 × 736); `do_sample = false` | như EXP-017 |
| Dạng đầu ra | point + box | point |
| Ảnh "có lỗi" | ≥ 1 đề xuất đọc được | ≥ 1 điểm đọc được |
| Dữ liệu | mẫu 50 → `train_dev` 296 | mẫu 50 (cùng ảnh) → `train_dev`; **4B `train_dev` dừng sớm** (Andy tin #641) — 4B chỉ có mẫu 50 |

**Prompt nguyên văn**
| Mã | Prompt | Ghi chú |
|---|---|---|
| **P0 point** (EXP-017) | *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."* | Claude đặt; ép nhãn "defect" |
| **P0 box** (EXP-017) | *"Locate every defect on the cable in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "defect"}]. If there is none, output []."* | như trên |
| **P1 khách** (EXP-018) | *"This is an inspection image of a cable. The defects can be dirt on the cable, plastic stuck on the cable, or paint or rust. Point to every defect on the cable and name each one in 1-3 words. Output a JSON list only: [{"point_2d": [x, y], "label": "<defect name>"}]. If there is no defect, output []."* | dịch câu Andy #512 *"lỗi dây cáp bị dơ bẩn, bám plastic hay sơn gỉ sét"* |
| **P2 mở** (EXP-018) | *"Look carefully at the cable in this inspection image. If any part of the cable looks damaged or abnormal, point to each problem and describe it in 1-3 words of your own. Output a JSON list only: [{"point_2d": [x, y], "label": "<short name>"}]. If the cable looks normal, output []."* | không gợi ý loại lỗi |

## 3. Kết quả cấp ảnh — bảng tổng (E10)
**`train_dev` 296 ảnh (157 lỗi / 139 tốt)** — lớp dương = `anomaly`
| EXP · prompt · model | TP / FN / FP / TN | **P / R / F1** | FPR | **Youden J** | KTC 95 % (nhóm) | Trả lời hỏng |
|---|---|---|---|---|---|---|
| 017 · P0 point · 2B | 95 / 62 / 46 / 93 | **0,67 / 0,61 / 0,64** | 0,33 | **0,27** | F1 0,51–0,72 · J 0,13–0,43 | 0 |
| 017 · P0 point · 4B | 86 / 71 / 39 / 100 | 0,69 / 0,55 / 0,61 | 0,28 | **0,27** | F1 0,49–0,70 | 0 |
| 017 · P0 box · 2B | 155 / 2 / 137 / 2 | 0,53 / 0,99 / 0,69 | 0,99 | 0,00 | F1 0,50–0,80 | 2 |
| 017 · P0 box · 4B | 142 / 15 / 102 / 37 | 0,58 / 0,90 / 0,71 | 0,73 | 0,17 | F1 0,54–0,80 | 0 |
| 018 · P1 khách · 2B | 48 / 109 / 36 / 103 | 0,57 / 0,31 / 0,40 | 0,26 | **0,05** | J −0,08–0,17 | **131** |
| 018 · P2 mở · 2B | 26 / 131 / 7 / 132 | **0,79** / 0,17 / 0,27 | **0,05** | **0,12** | J 0,04–0,22 | 2 |
| Mốc "đoán mọi ảnh có lỗi" | 157 / 0 / 139 / 0 | 0,53 / 1,00 / 0,69 | 1,00 | 0,00 | — | — |

**Mẫu 50 (25 lỗi / 25 tốt) — 4B của EXP-018:** P1 khách P 0,50 / R 0,96, FPR 0,96, **J 0,00** · P2 mở P 0,50 / R 1,00, FPR 1,00, **J 0,00**.

**Đọc bảng:**
- Tập cân bằng → **F1 một mình đánh lừa**: box và mốc "đoán mọi ảnh có lỗi" có F1 0,69–0,71 nhưng J ≈ 0 → phải đọc **P / R cùng FPR / Youden**.
- **P1: 131 / 296 trả lời bị cắt cụt** (Qwen lặp `"dirt"` tới hết 512 token) → luật đã chốt tính "không thấy" → R / FPR của P1 méo xuống; phần đọc được đều là "dirt" → nếu cứu được, P1 gần "báo mọi ảnh" như 4B. Kết luận không đổi.

![Hình 1 — Mọi cấu hình Qwen hỏi bằng chữ (EXP-017 + 018) trên cùng mặt TPR / FPR; càng xa đường chéo càng tốt](figs/fig1_all_configs_tpr_fpr.png)

## 4. Tên lỗi Qwen đặt (EXP-018)
| Model · prompt (tập) | Số tên khác nhau (ảnh lỗi / tốt) | Trên ảnh lỗi | Trên ảnh tốt |
|---|---|---|---|
| 2B · P1 khách (`train_dev`) | 3 / 2 | dirt 87 · rust 9 · paint 1 | dirt 55 · rust 4 |
| 2B · P2 mở (`train_dev`) | 1 / 2 | crack 41 | crack 6 · rust 1 |
| 4B · P1 khách (mẫu 50) | — | dirt on cable 23 · black tape 1 | dirt on cable 24 |
| 4B · P2 mở (mẫu 50) | — | twisted strands 20 · surface scratch 2 | twisted strands 16 · **no damage 7** · normal cable 1 |
- Tên **không phản ánh ảnh**: P1 lặp đúng các từ có trong prompt; P2 / 4B dùng một tên cho gần mọi ảnh → bước "thống kê tên → đề xuất lớp" không có gì để gom.
- 4B P2 trả điểm kèm nhãn "no damage" / "normal cable" → luật "≥ 1 điểm = lỗi" tính là báo lỗi (méo FPR). Bài học cho luật chấm sau.

![Hình 2 — EXP-018: ví dụ điểm + tên lỗi, ghi tên tệp gốc — ảnh tốt cũng bị gọi "dirt" / "crack" / "twisted strands"](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/figs/fig3_examples_names.png)

![Hình 3 — EXP-017: ví dụ TP / FN / FP / TN của Qwen 2B (P0)](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/figs/fig3_examples_2b.png)

## 5. Kết luận
1. **Qwen 2B / 4B hỏi bằng chữ trên cả ảnh không phân biệt được ảnh lỗi / ảnh tốt LineVue đủ dùng** — tốt nhất Youden 0,27 (EXP-017 point); 4B không hơn 2B.
2. **Prompt kiểu khách (#512) không cải thiện mà còn kém hơn**: gợi ý loại lỗi làm Qwen nhỏ **chiều theo câu hỏi** (cùng hiện tượng Hydro: prompt theo loại lỗi precision 0,04–0,08, EXP-002 / 004).
3. **Tự đặt tên lỗi không dùng được** ở dạng này — tên lặp gợi ý hoặc chỉ một từ.
4. **Điểm giữ lại:** P2 mở (2B) báo nhầm rất ít — FPR 0,05, P 0,79 — nhưng bắt ít (R 0,17) → hợp làm bước **xác nhận** sau một bước tìm khác, không làm bước tìm.

## 5a. Vì sao hỏi Qwen bằng chữ (Phương án A) chưa đạt — cơ chế Qwen3-VL, so GPT (v0.10 — Andy tin #704–#707)
**Mức tin:** số cấu hình đọc từ `models/hf/models--Qwen--Qwen3-VL-2B-Instruct/…/config.json` (**V0**); cơ chế Qwen3-VL theo tài liệu công khai (**V2**, chưa đọc từng dòng code transformers); về GPT — kiến trúc **không công bố** → chỉ **V3**.

### 5a.1 "Thuật toán" của Phương án A
Không có thuật toán riêng — **hỏi thẳng Qwen 1 lần / ảnh** rồi đọc chữ trả về: ảnh 1920 × 1080 → thu nhỏ **1344 × 736** (`max_pixels` 1.016.064) → Qwen3-VL 2B fp16 / 4B nf4 sinh trả lời greedy (`do_sample = false`) → đọc JSON `point_2d` / `bbox_2d` (thang 0–1000) → ≥ 1 điểm đọc được = ảnh "có lỗi" → chấm theo nhãn khách.

### 5a.2 Qwen3-VL xử lý ảnh và prompt thế nào (2B)
```
ẢNH 1344×736 → patch 16×16 px → 84×46 = 3.864 patch
  → VISION ENCODER (ViT 24 lớp, 1024 chiều) — KHÔNG thấy prompt
  → gộp 2×2 patch (MLP) → 42×23 = 966 token ảnh, 2048 chiều (+ DeepStack lớp 5 / 11 / 17)
PROMPT → tokenizer BPE (151.936 từ) → mã số → bảng embedding → token chữ 2048 chiều
  → [token hệ thống][<vision_start> 966 token ảnh <vision_end>][token prompt]
  → LLM DECODER (28 lớp, 2048 chiều, MRoPE) — token chữ "nhìn" token ảnh qua self-attention
  → sinh từng token chữ: '[{"point_2d": [512, 340], "label": "defect"}]'
```
| Điểm | ViT thường (CLIP / DINO) | Qwen3-VL |
|---|---|---|
| Cỡ ảnh | ép cố định (224 / 518) | giữ tỉ lệ, độ phân giải động, chỉ giới hạn tổng pixel |
| Gộp token | không | 2 × 2 patch → 1 token: mỗi token ≈ 32 px ảnh vào ≈ **46 px ảnh gốc** |
| Vị trí | 1D học được | RoPE 2D trong ViT; MRoPE (thời gian / hàng / cột) trong LLM |
| Nhiều tầng | lớp cuối | DeepStack: lớp 5 / 11 / 17 bơm vào các lớp đầu LLM |
| Video | không | `temporal_patch_size` 2 — ảnh tĩnh nhân đôi thành 2 "khung" |

**Prompt:** tokenizer (thuật toán BPE, không phải mạng) cắt chữ → bảng embedding của LLM → **cùng một LLM** đọc chung token chữ + token ảnh; đầu ra là **chữ** (toạ độ cũng là chữ số), không có đầu ra hình học riêng. **Khác phần ảnh:** ảnh qua ViT (mã hoá hình), chữ chỉ tra bảng rồi vào thẳng LLM (đoán token tiếp theo).

### 5a.3 Vì sao chưa đạt (V3, khớp số V0 ở §3–§4)
1. **Vết nhỏ hơn 1 token** (~46 px gốc; cáp rộng ~1/6 khung → vài token) → bị trộn ngay lúc mã hoá; **vision encoder chạy trước, không thấy prompt** → đổi prompt ("dirt" / "crack") **không lấy lại được** chi tiết đã mất → A1 / A2a / A2b đều kém.
2. **Không có điểm tin cậy** — chỉ có / không → không chỉnh ngưỡng, không AUROC; độ nhạy và báo nhầm do câu chữ quyết định.
3. **LLM nhỏ chiều theo chữ trong prompt** hơn bằng chứng ảnh (P1: "dirt" cả ảnh tốt; 131 / 296 trả lời lặp tới cắt cụt).
4. **Zero-shot không thấy ảnh tốt của khách** → không biết "bình thường" trông thế nào, trong khi ảnh `good` cũng có ố / phản quang / xước nhẹ.

### 5a.4 GPT-6 Astra: nguyên lý có giống Qwen? vì sao làm được trên Hydro?
| Điểm | Qwen3-VL (LVL) | GPT-6 Astra (dự án trước) |
|---|---|---|
| Nguyên lý | ảnh → token + LLM sinh chữ (V0 / V2) | cùng họ VLM (V2) — chi tiết không công bố |
| Cách dùng | tại máy, zero-shot, 1 lần / ảnh (LineVue) hoặc 7 lần theo lớp (Hydro) | API, zero-shot, 1 lần, không lớp (RPT-002 / RPT-004, V0 đọc tệp) |
| Ảnh vào | **966 token ảnh** (V0) | **~2.600 token vào / khung** gồm prompt (RPT-002, V0 đọc tệp) → có thể nhiều token ảnh hơn (V3) |
| Cỡ model | 2B / 4B (GPU 6 GB) | không công bố, lớn hơn nhiều (V3) |
| Hydro | 2B F1 30,6 | F1 **72,1** (P 84,2 / R 63,0) — V2, tập / ngưỡng khác, chỉ tham khảo |
- Hơn ở **quy mô + cách nhìn ảnh**, không phải thuật toán khác bản chất (V3): model lớn, dữ liệu nhiều → ít chiều theo prompt; nhiều token ảnh → vết nhỏ ít mất; có thể có suy luận / chia ô (không biết chắc).
- **GPT chưa chạy trên LineVue** (bỏ theo Andy #586) → chưa biết GPT làm được ở đây; Hydro dễ hơn (phông xanh, cáp to). Muốn biết → chạy GPT trên `train_dev` (QĐ 36 cho phép; tốn tiền + ngược #586 → Andy quyết).

### 5a.5 Hướng mới bù đúng chỗ thiếu
| Chỗ thiếu của A | Bù bằng | Ở đâu |
|---|---|---|
| Không biết "bình thường" + không có điểm tin cậy | dùng chính 966 token ảnh, **bỏ LLM**, so kNN với ảnh tốt khách → điểm liên tục | Phương án B (B2b 0,71) |
| Nền lấn vết | tách cáp + thay nền | S0, EXP-022 |
| Vết < 1 token | **tăng token trên cáp**: ô cáp phóng to độ phân giải gốc / cắt dải cáp thành ô | EXP-027 N1, §7.3 điểm 5 |
| Qwen chiều theo prompt / tên lặp | prompt mở + **2 ảnh** (A bình thường, B khác chỗ nào); Qwen chỉ xác nhận / đặt tên | EXP-027 N1, EXP-018 P2 |
| Không có điểm tin cậy ở A + vết < 1 token + không biết "bình thường" | **A3**: ô cáp phóng to ×2, xác suất token "yes" (A3a), point + tên trên ô (A3b), so 2 ảnh với ô ảnh tốt gần nhất (A3c) | [EXP-028](../../../../experiments/LVL-EXP-028_20261017_A3_QWEN_O_CAP_PHONG_TO_YESNO/README.md) v0.1 DRAFT (Andy #708) |

### 5a.6 Tăng token trên cáp (v0.11 — Andy tin #709–#713; kế hoạch ở EXP-028 v0.3)
**Vì sao token cáp, không phải token khác** (số V3 tính từ cỡ ảnh × patch 16 × gộp 2 × 2, trừ chỗ ghi V0):
| Loại token | Thêm vào thì | Bằng chứng |
|---|---|---|
| **Token ảnh trên cáp** | mỗi token phủ diện tích nhỏ hơn → vết nhỏ chiếm phần lớn token → nổi lên | phạm vi kiểm tra chỉ cáp (D-09, Andy #536) |
| Token ảnh trên nền | **có hại** — thêm "lạ" không phải lỗi | B1 0,48 → bỏ nền 0,71 (V0) |
| Token chữ (prompt dài, nhiều gợi ý) | không thêm điểm ảnh — ViT không thấy prompt (§5a.2) | A2a có gợi ý J 0,05 (V0) |
| Token sinh ("suy nghĩ" dài) | không thêm điểm ảnh — LLM suy luận lại trên token đã trộn | chưa thử |
- **Ngân sách có hạn** (`max_pixels`, GPU 6 GB): cả khung 966 token, chỉ **~180 trên cáp (~19 %)**; phóng cả khung thì nền tăng theo. Crop / ô cáp dồn gần hết ngân sách vào cáp: B2a crop ~370 · **ô ×2 ~1.900** (~10× B2b).
- Ví dụ vết 20 × 20 px: cả ảnh 1 token ≈ 46 px → vết **~19 %** token (bị loãng); ô ×2 1 token ≈ 16 px → vết **phủ trọn 1–2 token**. Vết mảnh còn loãng hơn.
- **Giới hạn:** phóng to không tạo chi tiết mới, chỉ giữ chi tiết đã có khỏi bị trộn; vết vốn mờ (f670 "rất nhẹ") không cứu được. **Phản chứng:** B2a đã có ~2× token B2b mà AUROC thấp hơn (0,61 vs 0,71) → thêm token chưa chắc đủ → EXP-028 **B2d** (kNN trên ô ×2) đo riêng tác dụng thêm token.

**Token cáp của chính ảnh vs token cáp ngoài** (cả hai dùng được, vai trò khác):
| | Của chính ảnh | Từ ảnh khác |
|---|---|---|
| Vai trò | **nơi chứa vết** | **mẫu "bình thường"** để so |
| "Tăng" là | tăng độ phân giải (ô phóng to) | tăng số / độ đa dạng mẫu so |
| Đang dùng | B2b, EXP-028 | bộ nhớ B (586 ảnh tốt `train_fit`), A3c (ô ảnh tốt gần nhất) |
- ViT mã hoá **từng ảnh riêng** → token ngoài đi vào bằng **kNN** (so với kho) hoặc **nhiều ảnh trong một lượt hỏi** (A3c).
- Nguồn token ngoài: ảnh `good` khách ✅ đang dùng (có lẫn ố / xước nhẹ) · **khung kề cùng lượt** 💡 chưa thử (cùng cáp / ánh sáng / nền; lấy cách > 30 khung để không trùng vết; có thể thành biến thể B2e) · ảnh lỗi `train_fit` ⚠️ không biết token nào là lỗi · cáp Hydro ❌ khác miền.

**Cắt sát biên (Andy #712):** crop hiện tại để 2 dải lề **nền thật** = mask nới 12 px + lề 16 px + phần nghiêng (V0 đọc `scripts/linevue_cable_mask.py`); ví dụ crop 357 px / cáp ~289 px → lề **~34 px mỗi bên (~19 %)**. EXP-028 v0.3 dùng **S1 sát biên** (mask SAM 3 gốc không nới, lề 0, nêm nền tô xám; chạy lại SAM 3 từ `boxes_qwen.json` vì mask gốc không lưu) làm nguồn chính, **S0 có lề** làm đối chứng — rủi ro cắt mất lỗi ở mép (sợi bung / tách) và mép mask lệch vài px; EXP-022: chỉ ô trên cáp 0,67 < 0,71 → vùng sát mép có mang thông tin.

## 5b. Phương án B — EXP-021: "mắt" Qwen so với ảnh tốt → Qwen đặt tên → SAM 3 point + OBB (Andy tin #631 / #634)
**Cách làm:** S1 — vision encoder Qwen3-VL 2B (ảnh 1344 × 736 → lưới 42 × 23 ô, mỗi ô ~46 px ảnh gốc); bộ nhớ = 10 % ô của **586 ảnh `good` `train_fit`** (56.842 ô); điểm ô = 1 − cos tới ô gần nhất; điểm ảnh = trung bình 1 % ô cao nhất → heatmap → ≤ 3 vùng / ảnh (point + OBB). S2 — Qwen 2B đặt tên vùng mạnh nhất trên ảnh crop (*"…name it in 1-3 words of your own. If the cable looks normal, answer "normal"…"*). S3 — SAM 3 nhận box vùng → mask → point + OBB. **Chưa crop cáp.** Chấm trên `train_dev` (không trùng `train_fit`).

| Chỉ số (E10 — cấp ảnh có điểm) | Giá trị |
|---|---|
| **AUROC** (chính) | **0,48** (KTC 0,39–0,58) · lượt có cả hai nhãn 0,51 |
| AP | 0,51 (≈ tỉ lệ ảnh lỗi 0,53) |
| Tại ngưỡng Youden (lạc quan) | TP / FN / FP / TN 149 / 8 / 119 / 20 → P 0,56 / R 0,95 / F1 0,70, FPR 0,86, J 0,09 · số chéo J 0,07 |
| Vùng | 24 / 296 ảnh có vùng (10 ảnh lỗi · **14 ảnh tốt**) — **tất cả trên nền** (đất, bộ phận robot, ô tô) |
| Qwen đặt tên | **"normal"** 24 / 24 — đúng, vì vùng không có lỗi |
| SAM 3 | 34 mask, trung vị 0,12 % ảnh, 0 mask ≥ 5 % ảnh |

![Hình 4 — EXP-021: ROC "mắt" Qwen + kNN (AUROC 0,48) cạnh các điểm Qwen hỏi bằng chữ](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig1_roc.png)

![Hình 5 — EXP-021: heatmap + point + OBB — vùng nóng trên đất / robot / ô tô, không trên cáp; Qwen gọi "normal"](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig2_examples_heat_point_obb.png)

![Hình 6 — EXP-021: heatmap riêng có thang màu (ảnh gốc | heatmap 42 × 23 ô | phủ + vùng) — ảnh lỗi insp_40 f9106: vòng sáng quanh băng đen trên cáp; ảnh tốt insp_29 f534: sáng ở tay người + robot](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig3_heatmap_panels.png)

**Đọc:** "mắt" Qwen **có phản ứng** với lỗi lớn rõ trên cáp (băng đen, Hình 6 hàng 1) nhưng nền (người, robot, đất) sáng ngang hoặc hơn. So **cả ảnh** với ảnh tốt thì cái "khác" lớn nhất là **nền** (mỗi khung / lượt nền khác nhau), không phải vết lỗi nhỏ trên cáp → AUROC đoán mò. Chuỗi Qwen đặt tên + SAM 3 hoạt động đúng nhưng nhận vùng sai. Heatmap khớp vật thể thật → thứ tự ô Qwen đúng, vị trí tin được.

## 5c. Phương án B2 — EXP-022: tách cáp (S0) rồi so với ảnh tốt (v0.6)
**S0 (bộ chỉ dây cáp, dữ liệu gốc giữ nguyên — Andy #658):** Qwen 2B box "the cable" → SAM 3 mask nới 12 px → crop xoay ngang (B2a) / thay nền xám (B2b); PNG không nén mất; **882 / 882** ảnh có mask (586 tốt `train_fit` + 296 `train_dev`); 3 cờ (`old_video_1`, iou < 0,9); kiểm 20 ảnh 19 / 20 đúng (sai: ống thép f81744 — thuộc đề thi, CA-021). Thẻ [LVL-DS-002 v0.4](../../datasets/LVL-DS-002_20261017_LINEVUE.md).

| Biến thể | **AUROC** (KTC nhóm) | AP | Lượt có 2 nhãn | Tại ngưỡng Youden (lạc quan) P / R / F1, FPR | J chéo | Ảnh có vùng lỗi / tốt | Qwen đặt tên |
|---|---|---|---|---|---|---|---|
| B1 cả ảnh (EXP-021) | 0,48 (0,39–0,58) | 0,51 | 0,51 | 0,56 / 0,95 / 0,70, 0,86 | 0,07 | 10 / 14 | normal 24 / 24 |
| B2a crop | 0,61 (0,52–0,69) | 0,62 | 0,61 | 0,68 / 0,45 / 0,54, 0,24 | 0,15 | 7 / 4 | normal 11 / 11 |
| **B2b thay nền** | **0,71 (0,59–0,83)** | **0,73** | **0,72** | **0,72 / 0,69 / 0,70, 0,30** | **0,36** | 41 / 14 | normal 55 / 55 |

![Hình 8 — EXP-022: ROC B1 / B2a / B2b + điểm A1](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/fig1_roc_b1_b2a_b2b.png)

![Hình 9 — EXP-022 B2b: dải sáng trên vết lỗi cáp (insp_19 f65227) nhưng vùng point / OBB rơi vào nền xám](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/fig2_heat_bgfill.png)

**Đọc:** bỏ nền là thay đổi tạo khác biệt lớn nhất (+0,23 AUROC). Thay nền (giữ khung 1920 × 1080, lưới 42 × 23) tốt hơn crop (lưới ~34 × 11) — giả thuyết: crop mất bối cảnh hai bên và ít ô hơn. Phân tích thăm dò (không chốt trước): chỉ tính ô trên cáp → AUROC 0,67 (thấp hơn) — ô xám cạnh cáp cũng mang thông tin cáp do "mắt" Qwen chú ý toàn ảnh.

## 5d. EXP-023 (B2c) — màu nền + chuẩn hoá sáng trên crop, và vị trí so vết Andy khoanh (v0.7)
| Nhánh | AUROC (KTC) | Chênh so B2b (bootstrap ghép cặp) |
|---|---|---|
| B2c-1 crop + xám | 0,65 (0,55–0,73) | −0,07 (−0,20 – 0,06) |
| B2c-2 crop + xanh lá | 0,63 (0,55–0,71) | −0,09 (−0,19 – 0,01) |
| B2c-3 crop + xanh lá + CLAHE | 0,61 (0,53–0,67) | −0,11 (−0,23 – 0,01) |
- **Màu nền tương phản không hơn xám; chuẩn hoá sáng không giúp điểm ảnh** (bớt ô rơi vào bóng robot nhưng thêm nhiễu viền). B2b vẫn tốt nhất.
- **Vị trí** (EXP-022 §4.5 Hình 5 — Andy khoanh vết thật trên 5 ảnh): ô top-1 B2a **chưa ảnh nào nằm hẳn trong vết**; top-3 trong vết 1 / 5, sát mép 2 / 5, trượt 2 / 5 (V0 nhìn ảnh). Vệt sáng dài / mảng tối ít "lạ" vì bộ nhớ ảnh tốt có phản quang, bóng, ố, xước → EXP-024 (làm sạch bộ nhớ + gom vùng).

![Hình 10 — EXP-023: ROC 5 nhánh B2a / B2b / B2c-1..3](../../../../experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/figs/fig1_roc_5_nhanh.png)

![Hình 11 — Andy khoanh vết thật (xanh) trên ảnh ghép B2a top-1 / top-3](<../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/Screenshot 2026-10-17 192329.png>)

## 6. Giới hạn
- Chấm theo **nhãn khách**, chưa diễn giải nghiệp vụ: nhãn `anomaly` có thể gắn theo đoạn khung; ảnh `good` có ố màu kim loại (RPT-014 §1.4) → một phần "báo nhầm" có thể là Qwen thấy đúng vết nhẹ.
- 4B EXP-018 chỉ có mẫu 50 (dừng sớm theo Andy #641).
- Chỉ `train_dev`; chưa mở `hold` / đề thi.

- EXP-021 chưa crop cáp; chỉ một cấu hình (10 % ô, top 1 %, ngưỡng vùng phân vị 99,5) — chưa dò tham số.

## 7. Vì sao phải crop cáp + phương án crop (v0.4 — Andy tin #656–#662)
### 7.1 Vì sao (bằng chứng V0 — EXP-021 §4.3)
![Hình 7 — Vì sao phải crop: ảnh lỗi điểm cao nhất là cáp đi trên RỪNG — 3 vùng phóng to đều là tán cây; ảnh lỗi điểm thấp nhất là cáp trên NỀN ĐẤT — heatmap tím đều](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig4_why_crop_forest_vs_soil.png)

| Bằng chứng | Đọc |
|---|---|
| Ảnh lỗi điểm cao nhất (idx001134, 0,333): 3 vùng R1 / R2 / R3 = **tán cây**; cột cáp 0,08–0,09 ngang nền | "mắt" Qwen + kNN đo **độ lạ của cảnh** (rừng không có trong ảnh tốt), không đo lỗi cáp |
| Ảnh lỗi điểm thấp nhất (insp_04 f12331, 0,198 — FN): nền đất quen, heatmap tím đều | lỗi nhỏ trên cáp không chiếm được "1 % ô lạ nhất" |
| Ảnh tốt có tay người + robot (insp_29 f534, 0,296) | cảnh lạ → báo nhầm |
| Băng đen trên cáp (insp_40 f9106) sáng thành vòng | "mắt" Qwen **thấy được** lỗi lớn trên cáp — khi không bị nền lấn |
| 5 lượt + `old_defect_folder` chỉ có ảnh lỗi; nền đổi theo khung / lượt (đất, cỏ, rừng, xe, robot); Hydro chụp phông xanh trơn, cáp to — LineVue hiện trường, cáp dọc ~1/6 bề ngang | nền là nguồn "khác" lớn nhất; phạm vi kiểm tra = chỉ cáp (D-09, Andy #536) |

### 7.2 Phương án crop — bộ dữ liệu MỚI, dữ liệu gốc giữ nguyên (Andy tin #658)
| Bước | Làm gì | Vì sao |
|---|---|---|
| C0 Nguồn | Đọc ảnh **chất lượng cao nhất có**: `new_inspection` / `old_video` = JPEG gốc khách (bộ sạch là hardlink, giống từng byte); 36 ảnh `old_defect_folder` = **PNG gốc trong `data/raw`** (bộ sạch đã đổi JPEG q95 — không dùng bản đó) | không cộng thêm mất mát nén |
| C1 Tìm cáp | Qwen 2B box *"the cable"* (vật lớn — Qwen khoanh vật lớn tốt hơn vết lỗi) | chỉ Qwen + SAM 3 (Andy #634) |
| C2 Mask cáp | SAM 3 nhận box → mask cáp; nới mask **12 px** (giữ mép cáp) | lỗi ở mép không bị cắt mất |
| C3a **Crop** | cắt hình chữ nhật bao mask + lề 16 px; **xoay đúng 90°** (cáp dọc → ngang như Hydro) bằng xoay mảng — **không nội suy**; **giữ nguyên độ phân giải gốc** (không thu nhỏ khi lưu) | cáp chiếm phần lớn ảnh → nhiều ô Qwen trên cáp, ô nhỏ hơn so với cáp |
| C3b **Thay nền** | giữ nguyên ảnh, tô mọi pixel ngoài mask nới bằng **một màu xám cố định (128, 128, 128)** | so cùng khung hình EXP-021, chỉ bỏ nền |
| C4 **Lưu** | **PNG không nén mất** (cả crop, thay nền, mask 1 bit); tên tệp giữ đường dẫn gốc (`anomaly/…`, `good/…`) đổi đuôi `.png`; thu nhỏ chỉ xảy ra **khi đưa vào model**, không ghi xuống đĩa | chất lượng tốt nhất, chạy lại không mất thêm |
| C5 Sổ ánh xạ | `cable_map.csv`: ảnh gốc + sha256 gốc · sha256 tệp mới · box Qwen · điểm SAM 3 · diện tích mask · khung crop · cờ (`no_box` / mask < 1 % / mask > 40 % / `no_cable` như ống thép f81744) | truy vết + lọc ảnh crop hỏng |
| C6 Kiểm | ảnh ghép **20 ảnh** (mask + crop + thay nền) Andy xem trước khi chạy đủ | bắt lỗi khoanh nhầm thanh kẹp / ống thép |
| Nơi lưu | `data/clean/LineVue_v1_cable/{crop, bgfill, mask}/` + `cable_map.csv` (ngoài git) — thêm mục vào thẻ LVL-DS-002; **không sửa** `data/raw` / `data/clean/LineVue_v1` | Andy #658 |
- Phạm vi lần đầu: 586 ảnh tốt `train_fit` + 296 ảnh `train_dev` (đủ cho S1); phần còn lại làm sau.
- Dung lượng ước (V3): crop PNG ~0,3–0,8 MB, thay nền ~0,5–1 MB / ảnh → < 2 GB cho 882 ảnh; ổ D còn 147 GB (V0).

### 7.3 Đã làm (EXP-022 — §5c) và việc tiếp (đề xuất, chờ Andy "ok")
1. ✅ Lặp Phương án B trên bộ crop (B2a 0,61) và thay nền (**B2b 0,71**).
2. **Chấm validation một lần trên `hold` 424 ảnh** với B2b, **cùng tham số + ngưỡng đã chọn trên `train_dev`** → số không lạc quan (cần mở `hold`; đề thi vẫn kín).
3. **Vùng chỉ lấy trong mask cáp** (point / OBB đang rơi vào nền xám) — sửa bước vùng, không đổi điểm ảnh; rồi S2 đặt tên lại trên vùng cáp.
4. S3 SAM 3 mask vùng lỗi sau bước 3.
5. Nếu cần thêm độ nhạy: cắt dải cáp thành ô độ phân giải cao hơn trước khi vào "mắt" Qwen.

## 8. Toàn pipeline LineVue — đã tới đâu, nhận xét (v0.9 — Andy tin #696 / #698 / #699 ý 1)
> **ĐÃ CŨ (2026-10-18, CA-033):** bảng này dừng ở 17-10, thiếu EXP-025 / 030–035 + FID-012–016. **Bản đồ hiện hành: [LVL-RPT-018](../LVL-RPT-018_20261018_BAN_DO_PIPELINE/README.md)** (cập nhật mỗi EXP DONE). Giữ bảng dưới để truy vết.
Pipeline theo 3 slide James (cold start → Stage 1 → Stage 2). Số V0 từ README / `results/` các EXP; nhận xét ghi V3 khi là suy luận. **Mọi số LineVue là dev (`train_dev`)**.

| Bước (slide James) | LineVue đã làm | Kết quả tốt nhất | Nhận xét |
|---|---|---|---|
| Dữ liệu + phép chia | ✅ bộ sạch 2.230 ảnh, phép chia v4 theo nhóm khung, `check_leaks` 0 (LVL-DS-002) | dev 157 / 139 ảnh (20 nhóm lỗi) · `hold` 265 / 159 (22) · đề thi `inspection_14` 120 / 106 (**8**) | Đúng cách; **mỏng** (KTC rộng); `hold` / dev cùng lượt với train → chỉ đo "lượt đã thấy"; chỉ đề thi đo lượt mới. Giữ v4, không chia lại |
| Định nghĩa lớp | ❌ | **0 lớp** | Qwen đặt tên chưa dùng được (§4); câu James về nghĩa `anomaly` (RPT-013) chưa trả lời |
| Gold set | ❌ | cấp ảnh = **nhãn khách** (nhiễu: f670, ố lượt 14); vị trí = **5 ảnh** Andy khoanh | FID-011 v3.1 §6 "không gold người gán" → muốn có gold phải đổi QĐ (§9, EXP-026) |
| S0 tách cáp (Qwen box → SAM 3) | ✅ EXP-022 | **882 / 882** mask, kiểm mắt 19 / 20 | **Việc Qwen + SAM 3 làm tốt nhất** (vật lớn). Mới làm cho `train_fit` tốt + `train_dev`; `hold` / đề thi chưa |
| S1 tìm lỗi — cấp ảnh | ✅ A1 / A2 / B1 / B2 (EXP-017 → 024) | **B2b AUROC 0,71** (KTC 0,59–0,83), J chéo 0,36 · A1 Youden 0,27 | Lần đầu có tín hiệu; số dev, đã thử ~10 cấu hình → lạc quan. **Rủi ro (V3):** điểm có thể một phần do **hình mask cáp / viền xám** (chỉ ô trên cáp → 0,67) → cần kiểm "chỉ mask" (EXP-025 bước A0) |
| S1 tìm lỗi — vị trí (point / OBB) | ⚠️ EXP-022 / 024 | gom vùng phủ đúng vết **3 / 5 + 1 phần** (V3, nhìn ảnh); **72 / 139 ảnh tốt** cũng có vùng | Chưa có số đo vị trí (cần ~30 ảnh khoanh, PA-025). Point / OBB đến từ heatmap kNN, **không** từ Qwen chỉ điểm |
| S2 đặt tên vùng | ⚠️ EXP-021 / 022 | Qwen gọi **"normal"** 55 / 55 vùng | Đúng một phần (nhiều vùng trên nền); nhưng **chưa ra được tên lỗi nào** |
| S3 SAM 3 vẽ mask lỗi | ⚠️ EXP-021 (vùng sai, trên nền) | — | Chưa chạy trên vùng gom. Hydro (EXP-011): Qwen point → SAM 3 chỉ tốt lớp gọn (welded 4B mask 0,54), lớp dài / mảnh ≤ 0,07 |
| Score "good enough?" | ❌ | — | Cần gold |
| Stage 1 (VLM + SAM 3 nháp → người sửa CVAT) | ❌ trên LineVue | Hydro (EXP-005): sửa nháp ~6–8× thao tác so gán từ đầu | Nháp chưa đủ tốt để người sửa nhanh hơn gán |
| Stage 2 (model pre-label riêng, train lại) | ❌ trên LineVue | Hydro (EXP-010): box F1 có lớp 0,64–0,66 vs zero-shot 0,07 / 0,09 | Cần nhãn đã duyệt (Stage 1) trước |
| Validation `hold` / đề thi | ❌ | — | Chưa mở; PA-026 |

**Nhận xét toàn pipeline:**
1. **Nút thắt là bước tìm vết nhỏ trên cáp** (S1 vị trí + S2 tên). Qwen 2B / 4B làm tốt với **vật lớn** (tìm dây cáp) và **xác nhận** (P2 mở FPR 0,05), kém với vết nhỏ; 4B không hơn 2B.
2. **Cách tốt nhất hiện có là "so với ảnh tốt" trên ảnh đã bỏ nền** (B2b) — dùng được ảnh `good` của khách mà không cần khai lớp; đúng hướng zero-shot (FID-011).
3. **Chưa đi hết Stage 0:** S3 / S4 chưa chạy trên vùng đúng; chưa có lớp, chưa có gold → chưa trả lời được "good enough?" của slide 1.
4. **Mọi kết luận dựa trên nhãn khách cấp ảnh** — nhãn có vết "rất nhẹ, đạt" (f670) và ảnh tốt có ố → trần chỉ số thấp hơn 1; cần James trả lời nghĩa `anomaly`.
5. Bài học Hydro dùng được: **point để tìm, box để vẽ** (RPT-011) — áp vào EXP-025.

## 9. Cái tốt nhất từ các EXP lẻ + kế hoạch tiếp (v0.9 — Andy tin #699 ý 2–5; **đề xuất, chờ Andy duyệt**)
### 9.1 Giữ lại / bỏ
| Giữ lại | Bằng chứng (V0) | Dùng ở |
|---|---|---|
| **S0 tách cáp** Qwen 2B box "the power cable…" → SAM 3 mask nới 12 px | 882 / 882, 19 / 20 (EXP-022) | mọi bước sau |
| **B2b thay nền xám + "mắt" Qwen 2B + kNN 586 ảnh tốt**, bộ nhớ không lọc (r = 0) | AUROC 0,71 (EXP-022); r 0 tốt nhất (EXP-024) | chấm ảnh |
| **Gom vùng** (Gauss σ 1 ô, bỏ viền mask, xếp theo tổng điểm) | 3 / 5 + 1 phần vs ô lẻ 0 / 5 (EXP-024, V3) | vị trí |
| **Qwen point > Qwen box khi TÌM** | LineVue 2B Youden 0,27 vs 0,00 (EXP-017); Hydro không lớp 2B F1 0,49 vs 0,33 (EXP-014); Hydro theo lớp Recall 61,5 / 69,4 vs 42,7 / 36,2 (EXP-004) | nguồn point |
| **SAM 3 box > point khi VẼ**; SAM 3 **không làm lệch vị trí điểm**, chỉ làm hỏng hình | RPT-011 Key finding; EXP-011 (point gốc vs point suy từ mask gần bằng) | S3 |
| **Qwen prompt mở làm bước xác nhận** | P2 2B FPR 0,05, P 0,79 (EXP-018) | lọc báo nhầm |

**Bỏ:** prompt kiểu khách có gợi ý loại lỗi (A2a, J 0,05) · Qwen box để tìm lỗi (báo mọi ảnh) · so cả ảnh (B1 0,48) · làm sạch bộ nhớ (EXP-024) · đổi màu nền / CLAHE (EXP-023) · 4B (không hơn 2B, chậm hơn).

> **Andy #714:** ghi tranh luận + hỏi tư vấn trước — **[LVL-CONS-025](../../consultations/LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md)** (7 ý tranh luận, Q1–Q9: đo trước / thử sau, nhiễu B2b, token cáp, bộ nhớ, A3, point → box, đặt tên, gold, GPT làm trần). **Không chạy K1–K7 tới khi chốt phương án cuối.**

### 9.2 Kế hoạch (thứ tự đề xuất)
| # | Việc | Câu Andy | Cần gì trước | GPU |
|---|---|---|---|---|
| K1 | **EXP-025 bước A0** — kiểm "chỉ mask": chấm B2b với ảnh chỉ có mask cáp (cáp tô xám đều) → nếu AUROC cao thì 0,71 có phần do hình mask | #696 | Andy "ok" README EXP-025 | ~15 phút |
| K2 | **EXP-025 phần H (Hydro gold)** — point Qwen → **box** → SAM 3: dùng lại điểm Qwen **đã lưu** (EXP-014 không lớp, `runs/LVL-EXP-014/point/`), không gọi lại Qwen; so 5 cách đưa vào SAM 3 (§9.3) | #699 ý 4 | như K1 | ~1–2 h (V3) |
| K3 | **PA-025** Andy khoanh ~30 ảnh `train_dev` (vết + mức rõ + tên tự gọi) → thước đo vị trí CT-025 | #696 | Andy | — |
| K4 | **EXP-025 phần L (LineVue)** — pipeline tới SAM 3: S0 → S1 (B2b + gom vùng; và Qwen point trên **ảnh crop cáp**) → cách point → box thắng ở K2 → SAM 3 → mask → point + OBB; chấm trên ảnh Andy khoanh | #699 ý 4 | K2 + K3 | ~1 h |
| K4b | **EXP-028 (A3)** — Qwen hỏi bằng chữ trên ô cáp phóng to: yes / no có điểm (A3a), point + tên (A3b), so 2 ảnh (A3c); so B2b 0,71 | #704–#708 | Andy duyệt README; thêm hàm logit + 2 ảnh vào `vlm_run` | ~1–2 h |
| K5 | **EXP-027** — tìm + đặt tên lỗi (§9.5); phần Hydro chạy được ngay (box gold, giấu 7 lớp) | #699 ý 5 | Andy duyệt README | ~1–2 h |
| K6 | **EXP-026** — gold LineVue theo kế hoạch ban đầu (§9.4) | #699 ý 3 | **Andy đổi QĐ FID-011 §6** + danh sách lớp nháp (K5) | — (người gán) |
| K7 | Validation một lần trên `hold` (PA-026) / gold EXP-026 với cấu hình chốt | — | K1–K6 | ~1 h |

### 9.3 EXP-025 — point Qwen → box → SAM 3 (trả lời #699 ý 4)
**Có — nên đổi point sang box trước SAM 3**, nhưng box **không lấy từ Qwen box** (kém nhất) mà **dựng quanh point**. So trên cùng gold Hydro, cùng SAM 3, cùng bộ chấm như EXP-011:
| Mã | Đưa vào SAM 3 | Ý |
|---|---|---|
| G0 | 1 point (như EXP-011) | mốc |
| G1 | box vuông cố định tâm point, cạnh = {5, 10, 20} % cạnh ngắn ảnh | point → box đơn giản nhất |
| G2 | point + box G1 cùng lúc | giữ vị trí point, box giới hạn mask |
| G3 | point dương + 2 point âm trên cáp, cách point ± d dọc cáp | chặn mask "cả sợi cáp" (EXP-006) |
| G4 | point → SAM 3 nhiều mask → chọn mask nhỏ nhất trong mask cáp, rồi box mask đó → SAM 3 lần 2 | box do SAM 3 tự đề xuất |
Chọn cách + cỡ trên **DEV20 Hydro**, báo trên gold v1 289 khung: mask IoU / Dice, box suy từ mask F1 @ 0,3 / 0,5, point trong mask gold, OBB IoU, theo lớp + KTC. Rồi áp cách thắng cho LineVue (K4), box quanh point gom vùng **cắt theo mask cáp**.

### 9.4 EXP-026 — gold LineVue theo kế hoạch ban đầu (trả lời #699 ý 3)
Kế hoạch ban đầu = slide 1 James ô 2 *"People label a small set; it is never trained on"* + RPT-014 P3 (người gán mù `hold` nửa val + test chỉ số trong CVAT). **Vướng:** FID-011 v3.1 §6 "không gold người gán" và Andy #579 (Andy không phải chuyên gia; James: tự đề xuất, không verify) → **cần Andy quyết định đổi** trước khi làm. Thiết kế đề xuất (V3):
- ~**50 ảnh lỗi** từ `hold` (rải theo 22 nhóm, ≥ 1 ảnh / nhóm), chọn ngẫu nhiên có seed, **không nháp máy** (gán mù); ảnh tốt `hold` không gán (chỉ đo báo nhầm cấp ảnh).
- Mỗi vết: **box + point** (bắt buộc, QĐ 35), mask tuỳ chọn; **tên tự gọi**; **mức rõ** rõ / nhẹ / rất nhẹ; ảnh không thấy vết → cờ "không thấy" (đo nhiễu nhãn khách).
- Đóng băng sha256 (`GOLD_READY`), ghi sổ đọc; ghi rõ **"gold người gán không chuyên gia"**.
- Từ lúc có gold: `hold` chỉ để chấm, không chỉnh tham số.

### 9.5 EXP-027 — tìm + đặt tên lỗi (trả lời #699 ý 5)
Vì sao chưa có tên: Qwen nhìn **cả ảnh thu nhỏ** (1344 × 736) nên vết nhỏ mất; vùng đưa cho Qwen lại thường rơi trên nền. Đề xuất 3 nhánh:
| Nhánh | Làm gì | Chấm |
|---|---|---|
| N1 đặt tên trên **ô phóng to** | crop độ phân giải gốc quanh vùng / mask (không thu nhỏ) → Qwen prompt mở; thêm dạng **2 ảnh**: "ảnh A bình thường (ô cùng chỗ ở ảnh tốt gần nhất), ảnh B khác chỗ nào, gọi tên 1–3 từ" | Hydro: box gold → tên trùng nghĩa lớp gold (7 lớp giấu) · LineVue: Andy duyệt |
| N2 **gom tên → đề xuất lớp** (Andy #512) | chuẩn hoá tên (gộp đồng nghĩa "dirty / deposit…"), thống kê tần suất → top-k lớp đề xuất cho người duyệt | số tên khác nhau, độ ổn định khi đổi mẫu |
| N3 **gom hình** (không cần tên) | đặc trưng "mắt" Qwen của từng vùng → gom cụm → Qwen đặt tên 5 ô đại diện mỗi cụm | Hydro: độ tinh khiết / NMI so 7 lớp gold · LineVue: Andy duyệt cụm |
Chạy Hydro trước (box gold → tách bài toán **đặt tên** khỏi bài toán **tìm**); LineVue sau K4 (cần vùng đúng).

### 9.6 Phương án dự phòng (v0.12 — Andy tin #717 / #718)
**Phương án chính giữ nguyên: Stage 0 = Qwen + SAM 3** (Andy #634). Dự phòng chỉ **ghi sẵn**, không chạy; muốn chạy phải Andy đổi quyết định.

Phân biệt trước: **Grounding DINO** = phát hiện theo prompt chữ (Hydro P 9,4 % / R 8,6 %, RPT-002 — V0 đọc tệp) ≠ **DINOv2** = "mắt" chỉ nhìn ảnh. B2b thực chất là **PatchCore với "mắt" Qwen** → dự phòng chủ yếu là **đổi "mắt" của bước tìm**, Qwen giữ vai đặt tên.

| Mã | Dự phòng | Thay bước | Sẵn có (V0) | Lý do (V3) |
|---|---|---|---|---|
| **D1** | **DINOv2-small + kNN** (kiểu AnomalyDINO) trên ảnh S0 thay nền | S1 tìm (thay "mắt" Qwen) | EXP-020 đã viết code, thử khô `--limit 5` mã 0, SUPERSEDED (#634); DINOv2 Apache-2.0 (V2) | huấn luyện tự giám sát giữ chi tiết cục bộ ô — hợp vết bề mặt hơn "mắt" Qwen (thiên về nghĩa) |
| **D2** | **PatchCore** (anomalib, đặc trưng CNN ImageNet + coreset) | S1 tìm | `.venv-ad` anomalib 2.7.0, licence chấp nhận cho thử nội bộ (#571) | chuẩn công nghiệp cho "chỉ có ảnh tốt"; so trực tiếp với B2b |
| **D3** | **EfficientAD / PaDiM** (học "bình thường" vài phút trên ảnh tốt) | S1 tìm | như D2 | thêm một họ khác kNN, heatmap mượt hơn |
| **D4** | **CLIP zero-shot có chữ** (WinCLIP / AnomalyCLIP) | S1 tìm + S2 tên | chưa cài; licence chưa kiểm | dùng corpus chữ (#715) trực tiếp; CLIP căn ảnh–chữ sẵn |
- **Ghép chia vai (khi kích hoạt):** D1 / D2 / D3 **tìm** → **SAM 3 vẽ** (box từ vùng, EXP-025) → **Qwen đặt tên** (chấm khả năng corpus, cách ii — CONS-025 v0.7 N2). SAM 3 và Qwen vẫn trong pipeline.
- **Bắt buộc như nhánh chính:** chạy **sau S0** (bỏ nền — B1 0,48 cho thấy kNN nào cũng bị nền lấn), cùng bộ nhớ 586 ảnh tốt `train_fit`, cùng 296 ảnh `train_dev`, cùng chỉ số E10 + bootstrap ghép cặp với B2b.
- **Điều kiện kích hoạt (đề xuất, Andy quyết):** (a) sau EXP-028 (tăng token cáp) Qwen + kNN vẫn không vượt B2b có ý nghĩa; hoặc (b) kiểm "chỉ mask" (EXP-025 A0) cho thấy 0,71 có phần ảo; hoặc (c) CONS-025 v0.7 Q6 đa số khuyên đổi "mắt".
- **Đảo thứ tự (Andy #719) — vẫn chỉ Qwen + SAM 3:**
  | Mã | Thứ tự | Cách | Ưu / nhược (V3, trừ chỗ ghi V0) |
  |---|---|---|---|
  | (chính) | **tìm trước → vẽ sau** | heatmap kNN → vùng → box → SAM 3 | vùng theo điểm "lạ"; mép mask phụ thuộc box |
  | **D5** | **mask trước → chấm sau** | SAM 3 nhận **lưới điểm** trong mask cáp (S0) → nhiều mảnh → bỏ trùng → chấm **từng mảnh**: điểm kNN trung bình trong mảnh / Qwen yes-no trên ô mảnh / Qwen đặt tên | ✅ vùng theo **biên thật** của vật, chấm theo mảnh ít nhiễu hơn ô lẻ; ❌ SAM 3 tách **vật / phần vật** (sợi, kẹp), vết bề mặt mờ có thể **không thành mảnh nào**; Hydro (V0): 1 point → thường ra **cả sợi cáp**, lỗi dài / mảnh IoU 0,29–0,36 kể cả box chuyên gia; nhiều mảnh → tốn lượt Qwen |
  | **D6** | **kết hợp** | heatmap chọn **điểm hạt** (đỉnh vùng) → SAM 3 nhiều mask / điểm → giữ mảnh có điểm kNN trung bình cao + nằm trong mask cáp | lấy biên của SAM 3 và vị trí của heatmap; = G4 của EXP-025 mở rộng |
  - **Đo rẻ trước (đề xuất, chưa chạy):** trên **gold Hydro** (có mask chuyên gia), SAM 3 lưới điểm → **tỉ lệ lỗi gold có ít nhất 1 mảnh phủ IoU ≥ 0,3** ("độ phủ đề xuất"). Thấp → D5 không khả thi, giữ thứ tự chính / D6.
  - SAM 3 còn chế độ **prompt chữ** ("concept", V2) — cùng điểm yếu hỏi bằng chữ với lỗi không tên; adapter hiện chỉ có box / point (V0, `src/lvl/sam3_run.py`).
- **D7 — mask có tên lớp (Andy #720 / #721):** Mask2Former có lớp nhưng **chỉ lớp đã train** → Stage 2 (Hydro E5 mask F1 0,16–0,45 trên nhãn chuyên gia vs Qwen → SAM 3 0,02–0,04 — khác điều kiện; SAM 3 nhận box chuyên gia IoU 0,47 → lỗi chính là **tìm**, không phải vẽ — V0 CONS-024). Không cần train: **phân đoạn từ vựng mở** — SAM 3 prompt chữ ("concept"; adapter hiện chưa có — V0), Grounded-SAM, X-Decoder / SEEM, ODISE, Florence-2, LISA (V2; licence chưa kiểm) — **đều cần tên lỗi trước** → chỉ thử sau khi có lớp nháp / corpus mô tả (CONS-025 v0.7 N2), trước trên Hydro. CONS-025 v0.7 N5 / Q10.
- **Không dự phòng bằng:** Grounding DINO / OWL-ViT (cùng điểm yếu "hỏi bằng chữ" với A); train detector có giám sát (cần box — Stage 2).

## 10. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.14 | 2026-10-17 | Andy tin #720 / #721: §9.6 thêm **D7 mask có tên lớp** (Mask2Former chỉ lớp đã train → Stage 2; phân đoạn từ vựng mở cần tên lỗi trước) |
| v0.13 | 2026-10-17 | Andy tin #719: §9.6 thêm **đảo thứ tự** — D5 mask trước (SAM 3 lưới điểm → chấm mảnh), D6 kết hợp; phản chứng Hydro; đo độ phủ đề xuất trên gold Hydro |
| v0.12 | 2026-10-17 | Andy tin #717 / #718: **§9.6 phương án dự phòng** D1 DINOv2 kNN · D2 PatchCore · D3 EfficientAD / PaDiM · D4 CLIP có chữ; chia vai tìm / vẽ / đặt tên; điều kiện kích hoạt; chính vẫn Qwen + SAM 3 (#634) |
| v0.11 | 2026-10-17 | Andy tin #709–#713: **§5a.6 tăng token trên cáp** — vì sao token cáp (bảng 4 loại token, ngân sách ~180 / 966, ví dụ vết 20 px, phản chứng B2a), token của chính ảnh vs token ngoài (khung kề cùng lượt — ý mới), cắt sát biên S1 / đối chứng S0 (EXP-028 v0.3) |
| v0.10 | 2026-10-17 | Andy tin #704–#707: **§5a** vì sao Phương án A chưa đạt — "thuật toán" A, cơ chế Qwen3-VL (patch 16, gộp 2 × 2 → 966 token, ViT không thấy prompt, LLM 28 lớp sinh chữ; số từ `config.json` V0), so ViT thường, 4 lý do, so GPT-6 Astra (cùng họ, khác quy mô / token ảnh; GPT chưa chạy LineVue), hướng mới bù chỗ thiếu; Andy #708 → kế hoạch mới **EXP-028 (A3)** (§5a.5, §9.2 K4b) |
| v0.9 | 2026-10-17 | Andy tin #696–#699: **§8 toàn pipeline LineVue** (bảng 12 bước theo slide James: đã làm / kết quả / nhận xét) + **§9** giữ lại / bỏ từ các EXP lẻ, kế hoạch K1–K7, thiết kế **EXP-025** (point → box → SAM 3, G0–G4), **EXP-026** (gold — cần Andy đổi FID-011 §6), **EXP-027** (đặt tên lỗi N1–N3); Lịch sử đổi số §10 |
| v0.8 | 2026-10-17 | Andy tin #694: kết quả **EXP-024** vào sơ đồ mã (làm sạch bộ nhớ không giúp; gom vùng cải thiện vị trí 3 / 5 + 1 phần) |
| v0.7 | 2026-10-17 | Andy tin #694: thêm **EXP-023** (B2c-1 / 2 / 3: 0,65 / 0,63 / 0,61 < B2b) vào sơ đồ mã + §5d; vị trí so vết Andy khoanh (top-1 chưa trúng, top-3 1 / 5); dòng EXP-024 (đang chạy) |
| v0.6 | 2026-10-17 | Andy tin #674 "đã có báo cáo chưa?": thêm **EXP-022** (S0 tách cáp 882 / 882; B2a AUROC 0,61; **B2b 0,71**, J chéo 0,36 > A1) — §0 kết quả chính + bảng 5 biến thể, §5c bảng + 2 hình, §7.3 việc tiếp (validation `hold`, vùng trong mask cáp, S3); ghi rõ số là **dev**, chưa validation |
| v0.5 | 2026-10-17 | Andy tin #665 / #666: **sơ đồ mã** (RPT / EXP / Phương án / Biến thể A1 · A2a · A2b · B1 · B2a · B2b / Bước S0–S4) + nguồn 882 ảnh; tiêu đề mới; **đổi tên thư mục** `LVL-RPT-015_20261017_QWEN_ZEROSHOT_LINEVUE_EXP017_018` → `LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE` (NAME_MAP); Word `LVL-RPT-015_STAGE0_QWEN_SAM3_LINEVUE_v0.5.docx` |
| v0.4 | 2026-10-17 | Andy tin #662: **§7 vì sao phải crop cáp** (Hình 7 rừng vs đất, bảng bằng chứng) + **phương án crop** C0–C6 (bộ mới `data/clean/LineVue_v1_cable/`, nguồn chất lượng cao nhất, PNG không nén mất, giữ độ phân giải gốc, xoay 90° không nội suy, sổ ánh xạ sha256, kiểm 20 ảnh) |
| v0.3 | 2026-10-17 | Andy tin #659: thêm **Hình 6 heatmap riêng** (EXP-021 v1.5) + nhận xét "mắt Qwen thấy băng đen trên cáp nhưng nền sáng ngang" |
| v0.2 | 2026-10-17 | Andy tin #652 "viết báo cáo": thêm **EXP-021 (Phương án B)** — §0 tóm tắt 3 cách A1 / A2 / B + kết luận chung, §5b kết quả + 2 hình (trỏ về EXP-021), §6 giới hạn, §7 đề xuất crop cáp; tên tệp thư mục giữ nguyên |
| v0.1 | 2026-10-17 | Bản đầu — Andy tin #646 "viết báo cáo cho cả 17 và 18 exp": bảng tổng E10, prompt nguyên văn, tên lỗi, 3 hình (1 hình tổng hợp mới + 2 hình trỏ về EXP), kết luận Phương án A; Word |
