# LVL-EXP-048 — Chấm lại mọi nguồn trên GT2 (gold v1 + vết Andy xác nhận): C7 · Qwen bộ xác minh (F8.1a / F8.1b) · spaced strand theo nguồn
ID: LVL-EXP-048 | Version: v0.11 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-CS-002 / 003 / 008 · SRS-P1-002 · [FID-017 v1.3](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.4 ("báo P trước / sau phân xử cho mọi nguồn") · [EXP-045](../LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md) (audit) · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §2c C7 · Andy #1493 "c7" · QĐ 86 (không sửa gold v1) · QĐ 103 (GT2 = gold_linevue v2) · QĐ 105 (GT2 = thước nhánh Qwen) · QĐ 106 (F8.1a / F8.1b)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-048 -- python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/exp048.py` (CPU, 0 USD)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | F8.4 cho thấy gold v1 thiếu nhiều vết → các kết luận dev (Q1 FAIL, F8.1 FAIL, "local thua GPT xa") có đổi khi chấm trên thước đầy đủ hơn (GT2) không? + Qwen làm bộ xác minh trên GT2 (§4c, F8.1a / F8.1b) + nguồn nào bắt lỗi cấu trúc spaced strand (§4d) |
| Chỉ số | P / R / F1 tìm vùng @ IoU 0,3 (ghép 1-1) trên GT1 / **GT2** / A_sens / A_strict · ΔF1 cặp + **ΔAUROC xếp hạng** (bootstrap đơn vị) · recall theo lớp (spaced strand) |
| Đầu vào | 50 ảnh gold_dev · **dự đoán đã lưu** (không chạy lại model, 0 USD): GPT S2 / G3, Qwen A0–A11 / Q-S2, bản đồ cũ / F3, S2 + F3, Qwen `s` trên đề xuất (Q3, F8.1) |
| Đầu ra | bảng chấm `results/c7.*`, `qwen_gt2.*`, `by_class.*`, `spaced_q3.*` + 5 hình (`f1_rulers`, `pr_shift`, `qwen_gt2`, `spaced`, `f81b_sources`) |
| Độ chính xác | GT2: GPT S2 **0,416** · Qwen A11_vote2 **0,419** (bỏ chấm nhỏ 0,202) · bản đồ cũ top 5 + Qwen xếp hạng **0,423** · Qwen xếp hạng trên bản đồ cũ ΔAUROC **+0,041 [+0,005; +0,077]** · recall spaced strand: bản đồ cũ top 5 + Qwen **0,694**, GPT S2 0,028, Qwen tự tìm 0 |
| **Cập nhật 24/10 chiều (§4e, V0)** | Qwen V1-rank trên đề xuất **S4 + S5** (QĐ 112): 10 vùng / nguồn ΔAUROC +0,034 [−0,005; +0,071] · **3 vùng / nguồn +0,038 [−0,006; +0,079]** → F8.1b **INCONCLUSIVE** (KTC chạm 0) · F1 top 5 bản đồ 0,402 → + Qwen 0,411 ≈ bản đồ cũ Q3 + Qwen 0,423 · Qwen làm cổng: ΔP +0,10 [+0,03; +0,17] |
| Ổn chưa | (đo độ nhạy — không có tiêu chí ĐẠT riêng; quyết theo luật F8.1a / F8.1b FID v1.3) · Thước đổi kết luận về Qwen (GT1 → GT2) nhưng chỉ nhờ chấm nhỏ (CA-046). **F8.1 tách đôi (QĐ 106):** bản đồ cũ F8.1a Gate **INCONCLUSIVE** · F8.1b Ranking **PASS (dev)** · F3 B0 a FAIL / b INCONCLUSIVE |
| So với model nào | GPT S2 (mốc) — cần xác nhận trên tập chưa dùng (task 38 / gold_final) |
| Cải thiện | → [RPT-025 v0.12](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §0 (kế hoạch hiện hành) |

## 1. Thước (V0 từ EXP-045)
| Thước | Nội dung |
|---|---|
| gold v1 | 188 vết gốc |
| **A** | gold v1 + mục `real_defect` / `loi_chua_ghi` (box của mục audit) |
| A_sens | A trừ 19 mục `loi_chua_ghi` nằm trong box gold (IoA ≥ 0,5) |
| B | A + mục `gold_co_box_lech` / `uncertain` = **vùng bỏ qua** (dự đoán chưa ghép chạm vùng IoA ≥ 0,5 → không TP, không FP) |
- **Lệch chọn mẫu (ghi trước):** chỉ box của Qwen A11_vote2 (82 / 82), GPT S2 (17 / 17), bản đồ cũ top 3 (30 / 80) được audit → các nguồn khác chỉ được lợi khi box trùng vết đã xác nhận; thước A / B **nghiêng về 3 nguồn đó**. Box vết thêm = box của nguồn (có thể lệch) → recall các nguồn khác bị chặt hơn thực tế.
- Độ nhạy dev — **không** sửa gold v1, **không** dùng cho cổng / so sánh chính; đổi quyết định QĐ 96 / 102 → Andy.

## 1b. Nguồn gốc dữ liệu (Andy #1496; V0 `inventory048.py` → [results/inventory.json](results/inventory.json))
**LineVue phép chia v4** (LVL-DS-002, `projects/linevue/split/v4/manifest.json`, 2.230 ảnh):
| Vai trò | Ảnh | anomaly / good (nhãn khách) | Lượt quay | Đơn vị vật lý | Dùng cho |
|---|---|---|---|---|---|
| `train_fit` | 1.283 | 697 / 586 | 17 | 486 | train Stage 2 · kho B0 = 526 ảnh good (586 − 58 để riêng − 2 không có dải cáp) · lô Stage 1 |
| `train_dev` (ngoài gold_dev) | 246 | 132 / 114 | 13 | 101 | dev rộng; 114 good = tập ảnh lành kiểm riêng F3 |
| **gold_dev** (⊂ train_dev) | **50** | 25 / 25 | 14 | 45 | **gold_andy v1** — dev, chung lượt quay với `train_fit` |
| `hold` | 424 | 265 / 159 | 15 | 122 | giữ cho FID-011 / 012; 63 % gần trùng `train_fit` (CT-058) |
| `test` = **gold_final** | 226 | 120 / 106 | **1** (`inspection_14`) | 83 | đề thi, 0 lộ (QĐ 101) |
| loại (vùng đệm thời gian) | 1 | 0 / 1 | 1 | 1 | — |
**gold_andy v1** (`projects/linevue/gold_linevue/v1`, EXP-038, 19–20/10): 50 ảnh (Andy gắn Good 5) · **188 box** trên 45 ảnh · theo lớp: crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded strand 3 · **theo nguồn ứng viên: chỉ bản đồ (S3–S5) 126 · chỉ GPT (S1 / S2) 56 · GPT + bản đồ 4 · Andy tự vẽ 2 · Qwen 0**.
**Nguồn của các box đem audit** (đều là **dự đoán đã lưu trên chính 50 ảnh gold_dev**, không có ảnh mới):
| Nguồn | Là gì | Lưu ở |
|---|---|---|
| Qwen A11_vote2 | Qwen3-VL-4B NF4 tự tìm box: dải cáp cắt theo mask → 3 ô × 2,5 → câu hỏi mở; **gộp 4 bậc A3 + A8 (ô con + lật) + A10 + A9 (che + hỏi lại) bằng NMS, giữ box ≥ 2 bậc đồng ý** (QĐ 92) | `runs/LVL-EXP-041/ladder_*` (EXP-041 §4c) |
| GPT S2 | `gpt-6.1-sol`, dải cáp cắt theo `crop_xyxy` → ×2 LANCZOS → câu A-box | `runs/LVL-EXP-038/gpt_crop.jsonl` |
| Bản đồ top 3 | bản đồ EXP-031 (DINOv2 cả khung · PatchCore · AnomalyCLIP, kho B0) → ngưỡng phân vị 95 / ảnh (EXP-038) → hợp + NMS theo `rank_pct` → top 3 / ảnh | `runs/LVL-EXP-038/raw_proposals.json` |
| Ngẫu nhiên | 20 ô trên mask cáp, cỡ lấy từ box gold, không chạm gold / ứng viên (seed 0) | `runs/LVL-EXP-045/audit_items.json` |
**124 mục audit → 59 vết thêm (thước A), theo nguồn đã đề xuất mục đó:**
| Nguồn (sau gộp box trùng) | Mục | → vết thêm `loi_chua_ghi` |
|---|---|---|
| chỉ Qwen A11_vote2 | 58 | **39** |
| GPT S2 + Qwen | 7 | 5 |
| chỉ GPT S2 | 9 | 8 |
| Qwen + bản đồ | 5 | 1 |
| GPT + Qwen + bản đồ | 1 | 1 |
| chỉ bản đồ top 3 | 24 | 2 |
| ngẫu nhiên | 20 | 3 |
| **Tổng** | **124** | **59** (Qwen có mặt trong 46 · GPT 14 · bản đồ 4 · ngẫu nhiên 3) |

## 1d. GT chi tiết (Andy #1499; V0 `gt_list048.py` → [results/gt_summary.json](results/gt_summary.json) · danh sách 59 vết thêm [results/gt2_added_list.csv](results/gt2_added_list.csv))
| Thước | Số box GT | Thêm so GT1 | Ghi chú |
|---|---|---|---|
| **GT1 = gold_andy v1** | **188** | — | 45 / 50 ảnh có vết; box = **khung bao mask SAM 3** của ứng viên Andy giữ (188 / 188 `derived_from_mask`); cỡ trung vị **43 × 92 px** |
| **GT2 = A** | **247** | +59 | box thêm = **box của nguồn** (chủ yếu Qwen), không phải Andy vẽ; cỡ trung vị **13 × 29 px** |
| A_sens | 228 | +40 | bỏ 19 vết thêm nằm trong box gold |
| A_strict | 196 | +8 | bỏ thêm vết < 1.500 px² |
| Cỡ box | GT1 | 59 vết thêm (GT2 − GT1) |
|---|---|---|
| rất nhỏ < 1.500 px² (< ~39 × 39) | 28 (15 %) | **44 (75 %)** |
| vừa 1.500–6.000 | 105 (56 %) | 10 |
| lớn 6.000–30.000 | 48 | 3 |
| rất lớn ≥ 30.000 | 7 | 2 |
GT1 theo lớp: crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded strand 3 (vết thêm **không có lớp** — audit chỉ hỏi có / không). Vết thêm theo nguồn: chỉ Qwen 39 · GPT S2 8 · GPT + Qwen 5 · ngẫu nhiên 3 · bản đồ 2 · bản đồ + Qwen 1 · cả ba 1.
| TP / FP / FN | GT1 | GT2 = A | A_sens | A_strict |
|---|---|---|---|---|
| GPT S2 (75 box) | 58 / 17 / 130 → F1 0,441 | 67 / 8 / 180 → 0,416 | 65 / 10 / 163 → 0,429 | 60 / 15 / 136 → 0,443 |
| Qwen A11_vote2 (111 box) | 29 / 82 / 159 → F1 0,194 | 75 / 36 / 172 → 0,419 | 59 / 52 / 169 → 0,348 | 31 / 80 / 165 → 0,202 |
F1 = 2·TP / (2·TP + FP + FN) — không dùng TN. Dự đoán **không đổi** (box cũ đã lưu); chỉ GT đổi.
## 4. Kết quả (V0, 2026-10-23 13:44 UTC, [results/c7.json](results/c7.json) · [results/c7.md](results/c7.md))
Thước: gold v1 **188** vết · A **+59** · A_sens **+40** · B = A + 35 vùng bỏ qua.
| Nguồn | F1 gold v1 | **F1 A** (P · R) | F1 A_sens | F1 B (P) |
|---|---|---|---|---|
| GPT S2 | 0,441 | **0,416** (0,89 · 0,27) | 0,429 | 0,420 (0,93) |
| S2 + F3 K_add 1 | 0,460 | **0,434** (0,76 · 0,30) | 0,447 | 0,439 (0,79) |
| **Qwen A11_vote2** (tự tìm box, cấu hình đã có) | **0,194** | **0,419** (0,68 · 0,30) | **0,348** | 0,443 (0,82) |
| Qwen A3 | 0,132 | 0,322 (0,73 · 0,21) | 0,255 | 0,334 (0,88) |
| Qwen A9 | 0,145 | 0,362 (0,62 · 0,26) | 0,292 | 0,378 |
| Bản đồ cũ top 3 | 0,414 | 0,363 (0,48 · 0,29) | 0,376 | 0,383 |
| Bản đồ F3 top 3 | 0,217 | 0,175 (0,44 · 0,11) | 0,187 | 0,177 |
| V1-rank top 3 (F3 + Qwen) | 0,193 | 0,156 | 0,166 | 0,157 |
| Qwen Q-S2r / Q-S2 (Q1) | 0,098 / 0,010 | 0,091 / 0,024 | 0,090 / 0,017 | 0,091 / 0,024 |
| Cặp | ΔF1 gold v1 [KTC] | ΔF1 A [KTC] | ΔF1 A_sens [KTC] |
|---|---|---|---|
| **Qwen A11_vote2 − GPT S2** | −0,247 [−0,360; −0,125] | **+0,003 [−0,124; +0,147]** | −0,081 [−0,207; +0,067] |
| Qwen A3 − GPT S2 | −0,309 [−0,428; −0,173] | −0,094 [−0,250; +0,069] | −0,174 [−0,332; −0,003] |
| V1-rank − bản đồ F3 | −0,024 [−0,054; 0] | −0,020 [−0,044; 0] | −0,021 [−0,046; 0] |
| S2 + F3 K_add 1 − GPT S2 | +0,019 [−0,013; +0,059] | +0,017 [−0,010; +0,051] | +0,017 [−0,011; +0,054] |
> **ĐÍNH CHÍNH (v0.3, CA-046, Andy #1498):** kết luận "Qwen ≈ GPT S2" dưới đây **không đứng vững** — nó dựa hoàn toàn vào các vết thêm **rất nhỏ**. Xem §4b.
- **Đảo kết luận cũ "Qwen thua GPT xa":** trên gold v1 Qwen A11_vote2 kém GPT S2 rõ (ΔF1 −0,25, KTC không chứa 0); trên thước A **ngang GPT S2** (+0,003, KTC [−0,12; +0,15]); trên A_sens vẫn kém nhưng **KTC chứa 0**. F1 A11_vote2 trên A = 0,419 / A_sens = 0,348 — **chạm mục tiêu nghiên cứu F1 ≥ 0,35, P ≥ 0,30** (FID §3.9) ở mức dev.
- **Không đổi:** Q1 (Qwen trên đường S2) vẫn rất thấp (F1 ≤ 0,09) · V1-rank vẫn kém bản đồ F3 · S2 + F3 vẫn +0,017–0,019 (KTC chứa 0).
- **Thận trọng (ghi trước, §1):** 59 vết thêm **đến từ chính box các nguồn đã audit** (Qwen A11_vote2 · GPT S2 · bản đồ cũ) → recall các nguồn này được lợi; A11_vote2 và GPT S2 đều audit **toàn bộ** box sai nên so **giữa hai nguồn này** tương đối cân; vẫn là **dev** (gold v1 đã dùng ≥ 15 lần). **Kết luận chính thức chỉ trên gold_final** (blind-first, FID-008 v1.5).

### 4b. Kiểm tính hợp lý (Andy #1498; V0 `plaus048.py` → [results/plausibility.json](results/plausibility.json))
| Đại lượng (50 ảnh gold_dev) | Qwen A11_vote2 | GPT S2 | Bản đồ top 3 | gold v1 |
|---|---|---|---|---|
| Box / box "sai" | 111 / **82** (74 %) | 75 / 17 (23 %) | 150 / 80 (53 %) | 188 vết |
| Box "sai" / ảnh · số ảnh có | 1,64 · 35 ảnh | 0,34 · 13 | 1,60 · 41 | — |
| **Diện tích trung vị box "sai"** | **598 px² (~24 × 24)** | 42.120 px² | 4.324 px² | box gold 3.649 · box Qwen trúng 2.684 |
| Phủ dải cáp của box "sai" | 5,8 % | 10,5 % | 3,1 % | gold phủ 9,7 % |
| Tỉ lệ Andy gắn "lỗi thật" — mục có Qwen, nhỏ < 1.500 px² | **51 / 55 = 93 %** | | | |
| … mục nguồn khác, vừa 1.500–6.000 px² | 7 / 19 = 37 % | | | |
| … vùng ngẫu nhiên (cỡ như gold, trung vị 3.459 px²) | 7 / 20 = 35 % | | | |
- Box "sai" của Qwen là **chấm rất nhỏ** trên cáp cũ; gần như mọi chấm nhỏ được gắn "lỗi thật". Chưa có định nghĩa chuyên gia cỡ tối thiểu của một "vết" (câu hỏi James V7) → đây là chỗ **rubric quyết định kết quả**, không phải model.
- **Thước A_strict** (A_sens bỏ vết thêm < 1.500 px²; chọn **sau** khi xem số — chỉ độ nhạy): Qwen A11_vote2 F1 **0,202**; **ΔF1 so GPT S2 −0,241 [−0,358; −0,115]** (gần như gold v1); GPT S2 0,443; S2 + F3 0,461.
- **Kết luận sửa:** Qwen chỉ "ngang GPT" **nếu** coi chấm nhỏ ~24 px là lỗi. Với vết cỡ thường, Qwen vẫn kém GPT rõ. Cần rubric cỡ tối thiểu + gold vẽ mù (F8.5 / gold_final) mới kết luận được.

![F1 trên 3 thước](figs/f1_rulers.png)
![Dịch chuyển P–R gold v1 → A](figs/pr_shift.png)

## 4c. Qwen làm bộ xác minh — chấm lại trên GT2 (QĐ 105, Andy #1525; V0 2026-10-24 00:31 UTC, [results/qwen_gt2.json](results/qwen_gt2.json) · [results/qwen_gt2.md](results/qwen_gt2.md))
Bước `qwen_gt2` (CPU, không gọi model): điểm Qwen `s` đã lưu — **Q3** (EXP-041: bản đồ cũ S3–S5 top 10 + GPT S2) và **F8.1** (EXP-044: bản đồ F3 B0) — chấm trên GT1 / **GT2** / A_strict; luật V1-rank / cổng `s ≥ t` / chỉ `s` như FID-017 §3.9.

| Cấu hình (GT2) | F1 | P · R | nháp / 25 ảnh Good |
|---|---|---|---|
| GPT S2 (mốc) | 0,416 | 0,89 · 0,27 | 0 |
| bản đồ cũ top 3 → **+ Qwen V1-rank** | 0,363 → **0,378** | 0,50 · 0,30 | 15 |
| bản đồ cũ top 5 → **+ Qwen V1-rank** | 0,391 → **0,423** | 0,42 · 0,43 | 25 |
| bản đồ F3 top 3 → + Qwen V1-rank | 0,175 → 0,156 | 0,39 · 0,10 | 0 |
| GPT S2 → lọc Qwen | 0,416 → 0,394 | 0,91 · 0,25 | 0 |

| Cặp (GT2) | ΔF1 [KTC 95 %] | Ghi chú |
|---|---|---|
| bản đồ cũ: V1-rank − chỉ bản đồ, K = 3 | +0,015 [−0,028; +0,057] | luật FID (ΔP ≥ +0,10) → FAIL |
| bản đồ cũ: V1-rank − chỉ bản đồ, K = 5 | **+0,032 [−0,004; +0,069]** | gần có ý nghĩa; luật FID → FAIL |
| **AUROC xếp hạng bản đồ cũ:** map + Qwen − map | **+0,041 [+0,005; +0,077]** | 404 đề xuất, 140 trúng — **có ý nghĩa**; Qwen `s` một mình 0,673 > map 0,641 |
| F3: V1-rank − chỉ bản đồ, K = 3 (CHÍNH FID) | −0,020 [−0,044; 0] | FAIL — F3 B0 quá ít đề xuất (89 / 27 ảnh) |
| GPT S2 lọc Qwen | −0,023 [−0,047; −0,002] | FAIL (như Q3) |
| **LOCAL bản đồ cũ + Qwen top 5 − GPT S2** | **+0,007 [−0,181; +0,203]** | F1 ngang GPT nhưng P thấp hơn 0,47 [0,30; 0,60]; chọn sau khi xem — chỉ độ nhạy |

![Qwen bộ xác minh trên GT2](figs/qwen_gt2.png)

**F8.1 tách đôi (QĐ 106, FID-017 v1.3; Andy #1532)** — dev GT2 ([results/qwen_gt2.md](results/qwen_gt2.md), cùng kết luận trên GT1 / A_strict):

| Đề xuất | F8.1a Gate (lọc `s ≥ t`): ΔP · ΔF1 [KTC] → quyết | F8.1b Ranking (V1-rank K 3): ΔAUROC · ΔF1 [KTC] · Δ spaced → quyết |
|---|---|---|
| **Bản đồ cũ** (S3 + S4 + S5, phân vị / ảnh) | +0,057 [−0,019; +0,124] · +0,015 [−0,036; +0,062] → **INCONCLUSIVE** | +0,041 [+0,005; +0,077] · +0,015 [−0,028; +0,057] · −0,028 → **PASS (dev)** |
| Bản đồ F3 B0 (hai tầng) | −0,038 [−0,186; +0,103] · −0,058 [−0,116; −0,010] → **FAIL** | 0,000 [−0,125; +0,112] · −0,020 [−0,044; 0] · −0,028 → **INCONCLUSIVE** |

*Luật F8.1b đặt sau khi xem số dev → "PASS (dev)" cần xác nhận trên tập chưa dùng (task 38 / gold_final).*

**Đọc:** (1) Qwen **có thêm thông tin xếp hạng** khi đề xuất đủ nhiều (bản đồ cũ: AUROC +0,041, KTC > 0, ổn định trên GT1 / GT2 / A_strict) · (2) trên F3 B0 không có chỗ xếp lại → F8.1 FAIL là do **nguồn đề xuất**, không phải do Qwen · (3) pipeline **chạy hoàn toàn local** (bản đồ cũ top 10 + Qwen, giữ 5) đạt F1 0,423 ≈ GPT S2 0,416 trên GT2 nhưng nháp gấp ~3 (P 0,42 vs 0,89; 25 nháp trên ảnh Good). Giới hạn: dev 50 ảnh dùng ≥ 15 lần · GT1 có 126 / 188 vết do chính bản đồ cũ đề xuất (CA-044) · K = 5 là cấu hình phụ, cặp local − GPT chọn sau khi xem.

## 4d. Spaced strand — lỗi cấu trúc theo nguồn (Andy #1530 / #1531; V0 2026-10-24, [results/by_class.md](results/by_class.md) · [results/spaced_q3.md](results/spaced_q3.md))
Recall theo lớp trên **GT1** (chỉ GT1 có lớp; 59 vết thêm GT2 = `missed_defect`), box dự đoán đã lưu, IoU 0,3. **Lưu ý vòng tròn:** 34 / 36 vết spaced strand GT1 do **bản đồ** đề xuất (2 do GPT) → recall bản đồ thổi phồng; nhưng GPT **có mặt** trong pool khi dựng GT1 mà chỉ đề xuất được 2 vết.

| Nguồn | spaced strand (36) | crushed (73) | long scratch (56) |
|---|---|---|---|
| **bản đồ cũ top 5 + Qwen V1-rank** | **0,694** | 0,562 | 0,429 |
| bản đồ cũ top 5 | 0,611 | 0,534 | 0,411 |
| bản đồ cũ top 3 | 0,444 | 0,411 | 0,286 |
| bản đồ cũ top 3 + Qwen V1-rank | 0,417 | 0,452 | 0,286 |
| bản đồ F3 hai tầng top 3 | 0,167 | 0,178 | 0,000 |
| GPT G3 · GPT S2 | 0,056 · 0,028 | 0,425 · 0,356 | 0,411 · 0,464 |
| mọi bậc Qwen tự tìm (A0–A11, Q-S2) | **0,000** | 0,00–0,29 | 0,00–0,25 |
![Spaced strand theo nguồn](figs/spaced.png)

**Đọc:** lỗi **cấu trúc** (spaced strand) gần như chỉ **bản đồ bất thường** (so với ảnh lành) bắt được; GPT / Qwen tự tìm bắt lỗi **bề mặt** (xước dài) tốt hơn → hai nhóm **bổ sung**. Qwen làm **bộ xếp hạng** trên bản đồ cũ không làm mất spaced strand ở K = 5 (0,611 → 0,694); K = 3 giảm nhẹ (0,444 → 0,417).

## 4e. F8.1b trên đề xuất S4 + S5 (QĐ 112, Andy #1564; V0 2026-10-24 14:22 UTC, [results/qwen_gt2.json](results/qwen_gt2.json) · [results/qwen_gt2.md](results/qwen_gt2.md))
- **Chạy:** `exp044.py qwen_gpu --props runs/LVL-EXP-046/proposals_s45_B0_old.json --out runs/LVL-EXP-044/qwen_s45.jsonl` — Qwen NF4 cùng prompt / cắt ô như EXP-044; K-81b tái lập `s` 20 ô Q0 lệch 0,0; 424 / 424 đề xuất (50 ảnh, top 10 / ảnh). Chấm `qwen_gt2` (thêm nguồn S4 + S5; mọi số cũ §4c **trùng từng số** — kiểm bằng lệnh).

| GT2 (dev) | Bản đồ | + Qwen V1-rank |
|---|---|---|
| AUROC xếp hạng đề xuất (424, 110 trúng) | 0,720 | **0,754** (Δ +0,034 [−0,006; +0,072]) |
| F1 top 3 | 0,353 | 0,343 (ΔF1 −0,010 [−0,058; +0,033]) |
| F1 top 5 | 0,368 | 0,376 (ΔF1 +0,008 [−0,018; +0,037]) |
| *so: bản đồ cũ (Q3) top 5* | *0,391* | ***0,423*** |

![F8.1b theo nguồn đề xuất](figs/f81b_sources.png)

- **F8.1b trên S4 + S5: INCONCLUSIVE** (cận dưới ΔAUROC −0,006 ≤ 0; ΔF1 K3 âm nhẹ trong nhiễu) · F8.1a Gate: FAIL. Qwen vẫn thêm thông tin xếp hạng **cùng cỡ** bản đồ cũ (+0,034 vs +0,041) nhưng KTC chạm 0.
- **Cấu hình tốt nhất trên dev vẫn là bản đồ cũ Q3 (S3 + S4 + S5 kiểu EXP-041) + Qwen V1-rank top 5 (F1 GT2 0,423).** Đề xuất Q3 khác đề xuất `b1_score` S3 + S4 + S5 (top 5: 0,391 vs 0,363 — cách dựng EXP-041 `_q3_props`, nguyên nhân: 3 vs 10 vùng / nguồn — EXP-046 §4l). Bỏ S3 làm proposal **không làm Qwen tốt hơn**; spaced (GT1) Δ −0,028 như Q3.
- **Bổ sung (Andy #1565 — đề xuất S4 + S5 dựng kiểu Q3, 3 vùng / nguồn, EXP-046 §4l; 282 / 282 box có sẵn `s` trong `qwen_s45.jsonl`, lấy theo toạ độ — 0 GPU):** bản đồ top 3 / top 5 = 0,358 / **0,402** → + Qwen V1-rank **0,383 / 0,411** (ΔF1 K3 +0,025 [−0,011; +0,067]); AUROC 0,687 → 0,725 (Δ +0,038 [−0,006; +0,079]) → **F8.1b INCONCLUSIVE** (Δ spaced +0,028); F8.1a Gate ΔP +0,10 [+0,03; +0,17] nhưng ΔF1 chạm 0 → INCONCLUSIVE. So **Q3 + Qwen V1-rank top 5 0,423** — chênh 0,012, trong nhiễu dev: hai cấu hình **ngang nhau**; S4 + S5 rẻ hơn (không cần S3).

## 5. Kết luận (dev — thước GT2, QĐ 105)
- **Thước quyết định đánh giá model** (RPT-026): cùng box dự đoán, Qwen A11_vote2 0,194 (GT1) → 0,419 (GT2) → 0,202 (bỏ chấm nhỏ).
- **Qwen không đủ để lọc** (F8.1a), **có ích để xếp hạng** đề xuất bản đồ cũ (F8.1b PASS dev) và **không làm mất lỗi cấu trúc** ở K = 5.
- **Hai nhóm nguồn bổ sung nhau:** bản đồ bất thường bắt lỗi cấu trúc (spaced strand), GPT / Qwen bắt lỗi bề mặt (xước dài).
- Pipeline **hoàn toàn local** (bản đồ cũ + Qwen, top 5) F1 ≈ GPT S2 nhưng P thấp (0,42 vs 0,89) — chưa thay được GPT làm nháp.

## 6. Đánh giá, bài học
- Mọi số ở đây là **dev** (50 ảnh dùng ≥ 15 lần, `SPLIT_UNVERIFIED`); K = 5, cặp local − GPT và ngưỡng F8.1b **chọn sau khi xem số** → chỉ độ nhạy.
- GT1 có 126 / 188 vết do bản đồ cũ đề xuất (34 / 36 spaced strand) → recall bản đồ thổi phồng; GPT có trong pool nhưng chỉ đề xuất 2 vết spaced.
- Chọn luật quyết theo **vai trò** của Qwen (lọc ≠ xếp hạng) — luật cũ chỉ đo lọc nên mọi cặp FAIL dù xếp hạng có cải thiện (→ QĐ 106).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.11 | 2026-10-24 | Báo cáo theo chuẩn (Andy #1577): §0 dòng cập nhật 24/10 chiều · hình `f81b_sources.png` (ΔAUROC + KTC theo nguồn) tại §4e · Word v0.11 |
| v0.10 | 2026-10-24 | §4e bổ sung S4 + S5 3 vùng / nguồn (Andy #1565): + Qwen top 5 0,411 ≈ Q3 + Qwen 0,423; F8.1b INCONCLUSIVE |
| v0.9 | 2026-10-24 | §4e F8.1b trên đề xuất S4 + S5 (QĐ 112, Andy #1564): INCONCLUSIVE (ΔAUROC +0,034 [−0,006; +0,072]); Q3 + Qwen V1-rank top 5 vẫn tốt nhất (0,423) |
| v0.8 | 2026-10-24 | Review (Andy #1540): tiêu đề theo nội dung · FID v1.3 + QĐ 103 / 105 / 106 · §0 Mục đích đủ §4c / §4d · số hình 4 (không phải 5) · Ổn chưa ghi loại phép đo · link kế hoạch v0.4 · lịch sử sắp xếp |
| v0.7 | 2026-10-24 | §0 đủ 8 dòng + §5 Kết luận + §6 Bài học theo EXP_TEMPLATE (Andy #1533) |
| v0.6 | 2026-10-24 | §4d spaced strand theo nguồn (`by_class`, `spaced048.py`, hình `spaced.png`; Andy #1530 / #1531) |
| v0.5 | 2026-10-24 | §4c Qwen bộ xác minh chấm lại trên GT2 (Q3 bản đồ cũ + F8.1 F3, bước `qwen_gt2`; Andy #1525, QĐ 105) |
| v0.4 | 2026-10-23 | §1d GT chi tiết GT1 / GT2 + danh sách 59 vết (Andy #1499) · `report_v0.4.docx` |
| v0.3 | 2026-10-23 | §4b kiểm hợp lý + thước A_strict → **đính chính "Qwen ≈ GPT"** (CA-046, Andy #1498) · `report_v0.3.docx` |
| v0.2 | 2026-10-23 | §1b nguồn gốc dữ liệu (Andy #1496) + `report_v0.2.docx` |
| v0.1 | 2026-10-23 | Chạy (Andy #1493) + 2 hình + `report_v0.1.docx` |
