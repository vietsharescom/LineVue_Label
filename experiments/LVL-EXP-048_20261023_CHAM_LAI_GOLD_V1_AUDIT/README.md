# LVL-EXP-048 — C7: chấm lại mọi nguồn trên "gold v1 + vết Andy xác nhận" (độ nhạy dev sau F8.4)
ID: LVL-EXP-048 | Version: v0.4 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-CS-002 / 003 / 008 · SRS-P1-002 · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.4 ("báo P trước / sau phân xử cho mọi nguồn") · [EXP-045](../LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md) (audit) · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §2c C7 · Andy #1493 "c7" · QĐ 86 (không sửa gold v1)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-048 -- python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/exp048.py` (CPU, 0 USD)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | F8.4 cho thấy gold v1 thiếu nhiều vết → các kết luận dev (Q1 FAIL, F8.1 FAIL, "local thua GPT xa") có đổi khi chấm trên thước đầy đủ hơn không? |
| Chỉ số | P / R / F1 tìm vùng @ 0,3 (ghép 1-1) trên 4 thước · ΔF1 cặp (bootstrap đơn vị) |
| Ổn chưa | (§4) |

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

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Chạy (Andy #1493) + 2 hình + `report_v0.1.docx` |
| v0.2 | 2026-10-23 | §1b nguồn gốc dữ liệu (Andy #1496) + `report_v0.2.docx` |
| v0.3 | 2026-10-23 | §4b kiểm hợp lý + thước A_strict → **đính chính "Qwen ≈ GPT"** (CA-046, Andy #1498) · `report_v0.3.docx` |
| v0.4 | 2026-10-23 | §1d GT chi tiết GT1 / GT2 + danh sách 59 vết (Andy #1499) · `report_v0.4.docx` |
