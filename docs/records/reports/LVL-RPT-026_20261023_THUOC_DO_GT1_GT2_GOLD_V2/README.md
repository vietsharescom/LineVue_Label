# LVL-RPT-026 — Thước đo quyết định kết quả đánh giá model: dataset LineVue, GT1 (gold v1) → GT2 (gold v2), GPT S2 vs Qwen
ID: LVL-RPT-026 | Version: v0.3 | Status: DRAFT | Date: 2026-10-23
Truy vết: SRS-CS-002 / 003 / 008 (gold do người, chấm mọi model trên gold) · SRS-P1-002 · [FID-017 v1.2](../../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.4 · [EXP-045](../../../../experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md) (audit mù) · [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) (chấm lại, §1b–§1d, §4b) · QĐ 103 · CA-044 · CA-046 · Andy #1501
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy + dev + AI theo dõi FID-017** | Số: **V0** = đếm / tính từ tệp kết quả EXP-045 / EXP-048 trong phiên 23/10 (không chạy lại model — Andy "không cần làm lại")

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Muốn chứng minh | **Thước đo (ground truth) quyết định kết quả đánh giá model.** Cùng box dự đoán đã lưu của GPT S2 và Qwen, chỉ đổi GT → F1 đổi, thứ hạng đổi |
| GT1 | `gold_linevue v1` = 188 vết / 50 ảnh gold_dev, làm từ ứng viên GPT + bản đồ (không có Qwen) |
| GT2 | **`gold_linevue v2`** = GT1 + **59 vết** Andy xác nhận "vết thật, gold v1 bỏ sót" trong audit mù 124 box (EXP-045) = **247 vết** |
| Kết quả | GPT S2 F1 **0,441 → 0,416** · Qwen A11_vote2 F1 **0,194 → 0,419** — từ "Qwen thua xa" thành "ngang nhau" chỉ vì đổi thước |
| Nhưng | 44 / 59 vết thêm là **chấm rất nhỏ** (< 1.500 px²); bỏ chúng (196 vết) → GPT 0,443 · Qwen 0,202 → kết luận lại đảo về như GT1 |
| Thang mới cho mọi nguồn (v0.2, QĐ 105) | GT2 = thước nhánh Qwen. Chấm lại **toàn bộ** dự đoán đã lưu (§5b): Qwen làm **bộ xác minh** trên bản đồ cũ **có thêm thông tin xếp hạng** (AUROC +0,041 [+0,005; +0,077]) — pipeline local bản đồ cũ + Qwen top 5 F1 **0,423** ≈ GPT S2 0,416 (P 0,42 vs 0,89); trên bản đồ F3 B0 Qwen không giúp (ít đề xuất) |
| Quyết | **Tạm chấp nhận GT2 = gold_linevue v2 để đi tiếp** (QĐ 103, dev, không độc lập) · lập **GT3** từ ảnh ngẫu nhiên, Andy vẽ mù (việc mở CT-059) |

## 1. Dataset LineVue (phép chia v4, LVL-DS-002, 2.230 ảnh — V0 `inventory048.py`)
| Vai trò | Ảnh | anomaly / good (nhãn khách) | Lượt quay | Vai trò trong đánh giá |
|---|---|---|---|---|
| `train_fit` | 1.283 | 697 / 586 | 17 | train Stage 2 · kho ảnh lành B0 (526) · lô Stage 1 |
| `train_dev` (ngoài gold_dev) | 246 | 132 / 114 | 13 | dev rộng (114 good = ảnh lành kiểm riêng F3) |
| **gold_dev** (⊂ train_dev) | **50** | 25 / 25 | 14 | **ảnh của GT1 / GT2** — dev, chung lượt quay với `train_fit` |
| `hold` | 424 | 265 / 159 | 15 | để riêng (63 % gần trùng `train_fit`) |
| `test` = gold_final | 226 | 120 / 106 | 1 (`inspection_14`) | đề thi, chưa lộ |
![Dataset LineVue phép chia v4](figs/dataset.png)

## 2. GT1 — gold_linevue v1 (EXP-038, 19–20/10) làm từ gì
1. 7 nguồn máy đề xuất ứng viên trên 50 ảnh: **GPT** S1 / S2 · **bản đồ** DINOv2 / PatchCore / AnomalyCLIP · RF-DETR · Mask2Former → gộp, ≤ 10 / ảnh → **SAM 3** vẽ mask.
2. Andy duyệt trong CVAT (task 33): giữ / sửa / xoá ứng viên, thêm vết thiếu.
3. Kết quả: **188 vết** / 45 ảnh · box = **khung bao mask SAM 3** (188 / 188) · cỡ trung vị 43 × 92 px · lớp: crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded strand 3.
4. Nguồn ứng viên của 188 vết: **chỉ bản đồ 126 · chỉ GPT 56 · GPT + bản đồ 4 · Andy tự vẽ 2 · Qwen 0**.

**Giới hạn của GT1:** chỉ có vết mà nguồn **đã đề xuất** (Andy gần như không vẽ thêm) → **thiếu vết** (audit: 35 % vùng ngẫu nhiên trên cáp có lỗi không ghi) · **nghiêng về GPT + bản đồ**, Qwen bị loại khỏi pool → box đúng của Qwen bị tính sai.

## 3. GT2 — gold_linevue v2 (QĐ 103) làm từ gì
1. Lấy box **bị tính sai (FP) trên GT1** của 3 nguồn — **dự đoán đã lưu trên cùng 50 ảnh** (không ảnh mới, không chạy lại):
   | Nguồn | Là gì | Box "sai" lấy |
   |---|---|---|
   | Qwen A11_vote2 | Qwen3-VL-4B NF4 zero-shot, dải cáp 3 ô ×2,5, gộp 4 cách hỏi (A3 · A8 · A10 · A9), giữ box ≥ 2 cách cùng thấy (EXP-041) | 82 / 82 |
   | GPT S2 | `gpt-6.1-sol`, dải cáp ×2, câu A-box (EXP-038) | 17 / 17 |
   | Bản đồ top 3 | DINOv2 / PatchCore / AnomalyCLIP, ngưỡng phân vị / ảnh (EXP-031 / 038) | 30 / 80 (ngẫu nhiên) |
   | Vùng ngẫu nhiên trên cáp | mốc nền, không chạm gold / ứng viên | 20 |
2. Gộp box trùng giữa nguồn → **124 mục**, ẩn tên nguồn → CVAT task 37 (box xanh `audit` + box đỏ `gold_v1` chỉ để xem).
3. Andy **chỉ gắn nhãn** mỗi box xanh: `real_defect` / `not_defect` / `uncertain`; nếu thật → `gold_co_box_lech` (vết đã có trong GT1) hay `loi_chua_ghi` (GT1 bỏ sót). **Không vẽ lại box.**
4. **59 mục `real_defect` + `loi_chua_ghi` → thêm vào GT1** với lớp `missed_defect`, **box = box của nguồn** → **GT2 = 247 vết**. GT1 giữ nguyên (`gold_linevue/v1`, hash `b1467104…`); GT2 ở `projects/linevue/gold_linevue/v2` (hash `09c17ed9…`, `build_gold_v2.py`), mỗi vết thêm ghi `provenance` (audit_id, nguồn, cờ nằm trong box v1).
| GT2 = GT1 + 59 | Số |
|---|---|
| 59 vết thêm theo nguồn | chỉ Qwen 39 · GPT S2 8 · GPT + Qwen 5 · ngẫu nhiên 3 · bản đồ 2 · bản đồ + Qwen 1 · cả ba 1 (**Qwen có mặt 46**) |
| Cỡ | **rất nhỏ < 1.500 px² 44** · vừa 10 · lớn 3 · rất lớn 2 — trung vị **13 × 29 px** (GT1: 43 × 92) |
| Nằm trong một box GT1 (IoA ≥ 0,5) | 19 (có thể đếm trùng một vết) |
![Thành phần GT2](figs/gt_composition.png)

## 4. Chỉ số GPT S2 vs Qwen: GT1 → GT2 (box dự đoán **không đổi**)
F1 = 2·TP / (2·TP + FP + FN); ghép 1-1 Hungarian, IoU ≥ 0,3; không dùng TN.
| | Thước | Số vết GT | Box dự đoán | TP | FP | FN | P | R | **F1** |
|---|---|---|---|---|---|---|---|---|---|
| **GPT S2** | GT1 | 188 | 75 | 58 | 17 | 130 | 0,773 | 0,309 | **0,441** |
| | **GT2** | 247 | 75 | 67 | 8 | 180 | 0,893 | 0,271 | **0,416** |
| | GT2 bỏ chấm nhỏ | 196 | 75 | 60 | 15 | 136 | 0,800 | 0,306 | 0,443 |
| **Qwen A11_vote2** | GT1 | 188 | 111 | 29 | 82 | 159 | 0,261 | 0,154 | **0,194** |
| | **GT2** | 247 | 111 | 75 | 36 | 172 | 0,676 | 0,304 | **0,419** |
| | GT2 bỏ chấm nhỏ | 196 | 111 | 31 | 80 | 165 | 0,279 | 0,158 | 0,202 |
![Trước / sau đổi thước](figs/before_after.png)

## 5. Vì sao chỉ số thay đổi
1. **TP tăng vì box "sai" trở thành "đúng"**: 59 vết thêm **chính là box FP** của các nguồn được Andy xác nhận → khi chấm lại, box khớp với chính nó (IoU = 1) → FP → TP. GPT +9 (17 FP → 8), Qwen +46 (82 FP → 36).
2. **Qwen tăng nhiều hơn vì có nhiều FP được audit hơn**, không phải vì tỉ lệ đổi cao hơn: GPT 9 / 17 = 53 % · Qwen 46 / 82 = 56 %.
3. **Recall có thể giảm** khi mẫu số tăng (188 → 247): GPT R 0,309 → 0,271 (vết thêm phần lớn do Qwen khoanh, GPT không có).
4. **Cỡ box quyết định:** box GT1 = cả vùng lỗi (43 × 92); box thêm = chấm nhỏ Qwen khoanh (13 × 29). 40 / 46 vết thêm có Qwen là chấm < 1.500 px²; 16 nằm trong vết GT1 có sẵn; chỉ ~2 là vết cỡ thường ngoài GT1. Bỏ chấm nhỏ → Qwen về 0,202.
5. **Kết luận:** cùng một model, cùng box dự đoán — F1 của Qwen đi từ 0,19 → 0,42 → 0,20 **chỉ do định nghĩa GT**. Thước đo (nguồn ứng viên, ai vẽ box, đơn vị "một vết", cỡ tối thiểu) **quyết định** đánh giá model nhiều như chính model.

## 5b. Chấm lại mọi nguồn trên thang mới GT2 (v0.2 — QĐ 105, Andy #1524 / #1525 / #1526)
**QĐ 105 (Andy #1524):** "đã tạo ra gt2 dùng làm chuẩn … không cần quá tỉ mỉ" → **GT2 là thước của nhánh Qwen** (dev, `SPLIT_UNVERIFIED`), không bắt buộc vẽ mù F8.5. Chấm lại **mọi dự đoán đã lưu** (không chạy lại model, 0 USD) — [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) §4 (Qwen tự tìm box, mọi bậc A0–A11) + §4c (Qwen làm bộ xác minh, bước `qwen_gt2`).

**(a) Qwen tự tìm box — thang A0–A11 trên GT2** (EXP-048 §4, V0): A11_vote2 **0,419** · A9 0,362 · A3 / A4 / A6 0,322 · A10 0,319 · G3 0,317 · A8 0,315 · A7 0,286 · A11 0,277 · A5 0,265 · A1 0,124 · A2 0,112 · Q-S2r 0,091 · A0 0,025 · Q-S2 0,024. GPT S2 0,416. Bỏ chấm nhỏ (A_strict) → A11_vote2 0,202, GPT 0,443 (CA-046).

**(b) Qwen làm bộ xác minh vùng (điểm thứ hai trên đề xuất) — GT2** (EXP-048 §4c, V0 2026-10-24):
| Nguồn đề xuất | Chỉ đề xuất → + Qwen (V1-rank) | ΔF1 [KTC 95 %] | AUROC xếp hạng: bản đồ → bản đồ + Qwen |
|---|---|---|---|
| **Bản đồ cũ** (S3–S5, 404 đề xuất), top 3 | 0,363 → 0,378 | +0,015 [−0,028; +0,057] | **0,641 → 0,682, Δ +0,041 [+0,005; +0,077]** |
| **Bản đồ cũ**, top 5 | 0,391 → **0,423** | +0,032 [−0,004; +0,069] | (như trên) |
| Bản đồ F3 B0 (89 đề xuất / 27 ảnh), top 3 — so sánh chính FID F8.1 | 0,175 → 0,156 | −0,020 [−0,044; 0] | 0,653 → 0,653, Δ 0,000 |
| GPT S2 → lọc Qwen | 0,416 → 0,394 | −0,023 [−0,047; −0,002] | — |
| **Local (bản đồ cũ + Qwen top 5) − GPT S2** | 0,423 vs 0,416 | +0,007 [−0,181; +0,203] | P 0,42 vs 0,89 · 25 nháp / 25 ảnh Good vs 0 |
![Qwen bộ xác minh trên GT2](figs/qwen_gt2.png)

**Đọc (dev):**
1. **Thước mới đổi kết luận về Qwen:** trên GT1 Qwen "thua xa"; trên GT2 Qwen tự tìm box (A11_vote2) ≈ GPT S2 — nhưng chỉ nhờ chấm nhỏ (§5). Bền hơn: Qwen làm **bộ xác minh** trên bản đồ cũ **thêm thông tin xếp hạng có ý nghĩa** (KTC > 0) và kết quả **giữ trên cả 3 thước** (GT1 +0,041 · GT2 +0,041 · A_strict +0,041) — không phụ thuộc chấm nhỏ.
2. **F8.1 FAIL là do nguồn đề xuất**, không phải Qwen: F3 B0 để 23 / 50 ảnh 0 đề xuất, 61 / 89 đề xuất đã nằm sẵn top 3 → không có chỗ xếp lại.
3. **Pipeline hoàn toàn local** (bản đồ cũ + Qwen) đạt F1 ≈ GPT S2 nhưng **nháp nhiều gấp ~3** (P 0,42) — cần giảm nháp sai trước khi dùng làm nháp Stage 1.
4. Luật FID F8.1 (ΔP ≥ +0,10) đo khả năng **lọc**; Qwen cải thiện **xếp hạng** → mọi cặp vẫn ghi FAIL theo luật. Đổi luật = Andy quyết.

**Giới hạn:** 50 ảnh dev dùng ≥ 15 lần · GT1 có 126 / 188 vết do chính bản đồ cũ đề xuất (CA-044) · K = 5 và cặp local − GPT **chọn sau khi xem số** (độ nhạy, không phải so sánh chính).

## 5c. Trên thước GT2: Qwen lọc hay xếp hạng · lỗi cấu trúc · nguồn bản đồ (v0.3 — QĐ 106 / 107, Andy #1532–#1540)
**(a) F8.1 tách đôi (QĐ 106, FID-017 v1.3)** — [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) §4c, dev GT2:
| Đề xuất | F8.1a Gate (Qwen **lọc** `s ≥ t`) | F8.1b Ranking (Qwen **xếp hạng lại**, V1-rank K 3) |
|---|---|---|
| Bản đồ cũ S3 + S4 + S5 (404 đề xuất) | ΔP +0,057 [−0,019; +0,124] → **INCONCLUSIVE** | ΔAUROC **+0,041 [+0,005; +0,077]** · ΔF1 +0,015 [−0,028; +0,057] · Δ spaced −0,028 → **PASS (dev)** |
| Bản đồ F3 B0 hai tầng (89 đề xuất) | ΔF1 −0,058 [−0,116; −0,010] → **FAIL** | ΔAUROC 0,000 [−0,125; +0,112] → **INCONCLUSIVE** |
Luật F8.1b đặt **sau khi xem số dev** → cần xác nhận trên tập chưa dùng (task 38 / gold_final).

**(b) Lỗi cấu trúc spaced strand** — EXP-048 §4d, recall trên GT1 (chỉ GT1 có lớp; 34 / 36 vết do bản đồ đề xuất — vòng tròn một phần):
| Nguồn | spaced strand | long scratch |
|---|---|---|
| bản đồ cũ top 5 + Qwen xếp hạng | **0,694** | 0,429 |
| bản đồ cũ top 3 | 0,444 | 0,286 |
| GPT S2 | 0,028 | **0,464** |
| mọi bậc Qwen tự tìm box | **0,000** | ≤ 0,25 |
![Spaced strand theo nguồn](figs/spaced.png)

**(c) Nguồn bản đồ** — [EXP-046](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) §4c–§4e, F1 GT2 top 3: **S5 AnomalyCLIP 0,305** (nguồn đơn tốt nhất, đang là đối chứng) · S4 PatchCore 0,284 · S3 DINOv2 0,251 · hợp S3 + S4 + S5 0,358. Lưới mịn / bước ½ ô / đa tỉ lệ (C5 / T10) **không** tăng recall → **bác bỏ "vết nhỏ vì ô bản đồ quá lớn"**, khoá lưới 23 × 42 (QĐ 107).
![S5 AnomalyCLIP và hợp nguồn](figs/s5.png)

**Đọc:** trên thước GT2, Qwen **không đủ để lọc** nhưng **có ích để xếp hạng** đề xuất bản đồ; bản đồ bất thường bắt **lỗi cấu trúc** mà GPT / Qwen tự tìm gần như bỏ sót, GPT bắt **lỗi bề mặt** tốt hơn → hai nhóm bổ sung. Mọi số là **dev** (50 ảnh, dùng ≥ 15 lần).

## 6. Quyết định + việc tiếp
- **QĐ 103 (Andy #1501):** tạm chấp nhận **GT2 = gold_linevue v2** để đi tiếp (dev, không độc lập; báo kèm "GT2 bỏ chấm nhỏ" như độ nhạy). GT1 giữ nguyên để so.
- **CT-059 — GT3 (Andy #1501 "sẽ thử lại random"):** chọn **ảnh ngẫu nhiên** (đề xuất từ phần `hold` không gần trùng `train_fit`, 20–30 ảnh — F8.5), Andy **vẽ mù toàn bộ vết** không xem đề xuất, theo **quy ước chốt trước**: "một vết = cả vùng lỗi" + cỡ tối thiểu (câu hỏi James V7) → sau đó mới xét pool mọi nguồn (che tên) → GT3 = bản phân xử. Lý do: GT2 vẫn chỉ thêm được vết mà nguồn đã khoanh (82 box "sai" của Qwen là gốc phần lớn vết thêm).
- **QĐ 105 (Andy #1524):** GT2 = thước nhánh Qwen; F8.5 / GT3 không bắt buộc (CVAT task 38 giữ, chưa vẽ).
- Tiếp (RPT-025 §2c, Andy #1527): cải thiện **nguồn đề xuất** cho Qwen (C5 bản đồ mịn / F3 nhiều đề xuất hơn) → V1-rank → chấm GT2.
- **QĐ 106:** F8.1 tách F8.1a Gate / F8.1b Ranking · **QĐ 107:** ưu tiên B1 / B2 → trích vùng từ heatmap → GT3 / F8.5 (task 38); khoá lưới 23 × 42 — kế hoạch ở RPT-025 v0.4 §2e.
- Kết luận chính thức GPT vs Qwen chỉ trên gold_final (F7).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-24 | **§5c** F8.1a / F8.1b trên GT2 · spaced strand theo nguồn · nguồn bản đồ S3 / S4 / S5 + C5 / T10 (2 hình mới) · §6 QĐ 106 / 107 (Andy #1540) |
| v0.2 | 2026-10-24 | §0 + **§5b chấm lại mọi nguồn trên GT2** (thang A0–A11 + Qwen bộ xác minh Q3 / F8.1, hình `qwen_gt2.png`) · §6 QĐ 105 (Andy #1524–#1526) |
| v0.1 | 2026-10-23 | Bản đầu (Andy #1501): dataset, GT1 / GT2, bảng trước / sau, 3 hình, QĐ 103, CT-059 GT3 |
