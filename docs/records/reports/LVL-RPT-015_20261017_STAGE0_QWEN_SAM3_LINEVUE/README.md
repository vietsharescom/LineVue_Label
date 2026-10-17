# LVL-RPT-015 — Stage 0 LineVue chỉ với Qwen + SAM 3: Phương án A (hỏi bằng chữ) và B (so với ảnh tốt)
ID: LVL-RPT-015 | Version: v0.8 | Status: DRAFT | Date: 2026-10-17
Truy vết: SRS-P1-002 / 003 · SRS-CS-005 / 007 · SRS §5b D-06 / D-08 / D-09 · [LVL-EXP-017](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) v1.7 · [LVL-EXP-018](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/README.md) v1.1 · [LVL-EXP-021](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/README.md) v1.4 · Andy tin #634 (Stage 0 = Qwen + SAM 3 — [nguồn](../../source/20261017_andy_phuong_an_b_qwen_sam3.md)) · [LVL-RPT-014 §5.1](../LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/README.md) (Phương án A / B) · Andy tin #512 · #646 · AIMS §13.1 E9 (RPT tổng hợp ≥ 2 EXP, trỏ bằng mã) / E10 (chỉ tiêu chuẩn)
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

## 8. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.8 | 2026-10-17 | Andy tin #694: kết quả **EXP-024** vào sơ đồ mã (làm sạch bộ nhớ không giúp; gom vùng cải thiện vị trí 3 / 5 + 1 phần) |
| v0.7 | 2026-10-17 | Andy tin #694: thêm **EXP-023** (B2c-1 / 2 / 3: 0,65 / 0,63 / 0,61 < B2b) vào sơ đồ mã + §5d; vị trí so vết Andy khoanh (top-1 chưa trúng, top-3 1 / 5); dòng EXP-024 (đang chạy) |
| v0.6 | 2026-10-17 | Andy tin #674 "đã có báo cáo chưa?": thêm **EXP-022** (S0 tách cáp 882 / 882; B2a AUROC 0,61; **B2b 0,71**, J chéo 0,36 > A1) — §0 kết quả chính + bảng 5 biến thể, §5c bảng + 2 hình, §7.3 việc tiếp (validation `hold`, vùng trong mask cáp, S3); ghi rõ số là **dev**, chưa validation |
| v0.5 | 2026-10-17 | Andy tin #665 / #666: **sơ đồ mã** (RPT / EXP / Phương án / Biến thể A1 · A2a · A2b · B1 · B2a · B2b / Bước S0–S4) + nguồn 882 ảnh; tiêu đề mới; **đổi tên thư mục** `LVL-RPT-015_20261017_QWEN_ZEROSHOT_LINEVUE_EXP017_018` → `LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE` (NAME_MAP); Word `LVL-RPT-015_STAGE0_QWEN_SAM3_LINEVUE_v0.5.docx` |
| v0.4 | 2026-10-17 | Andy tin #662: **§7 vì sao phải crop cáp** (Hình 7 rừng vs đất, bảng bằng chứng) + **phương án crop** C0–C6 (bộ mới `data/clean/LineVue_v1_cable/`, nguồn chất lượng cao nhất, PNG không nén mất, giữ độ phân giải gốc, xoay 90° không nội suy, sổ ánh xạ sha256, kiểm 20 ảnh) |
| v0.3 | 2026-10-17 | Andy tin #659: thêm **Hình 6 heatmap riêng** (EXP-021 v1.5) + nhận xét "mắt Qwen thấy băng đen trên cáp nhưng nền sáng ngang" |
| v0.2 | 2026-10-17 | Andy tin #652 "viết báo cáo": thêm **EXP-021 (Phương án B)** — §0 tóm tắt 3 cách A1 / A2 / B + kết luận chung, §5b kết quả + 2 hình (trỏ về EXP-021), §6 giới hạn, §7 đề xuất crop cáp; tên tệp thư mục giữ nguyên |
| v0.1 | 2026-10-17 | Bản đầu — Andy tin #646 "viết báo cáo cho cả 17 và 18 exp": bảng tổng E10, prompt nguyên văn, tên lỗi, 3 hình (1 hình tổng hợp mới + 2 hình trỏ về EXP), kết luận Phương án A; Word |
