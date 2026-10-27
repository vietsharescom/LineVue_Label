# LVL-EXP-059 — Vòng gán nhãn lõi LineVue (slide 2): lô Stage 1 → "đủ nhãn để train?" → train model v1 trên mọi nhãn đã duyệt → Stage 2 nháp box + mask → "train lại đến hạn?" → giữ nếu tốt hơn trên gold (Phase 1A)
ID: LVL-EXP-059 | Version: v1.0 | Status: APPROVED | Date: 2026-10-26
Truy vết: **slide James 2** (Stage 1 ô 7–11 · Stage 2 ô 12–16: *"Enough labels to train? e.g. [__] images"* · *"Train model v1 — on all verified labels"* · *"Model drafts — pre-label model: boxes and masks"* · *"Retrain due? N new labels since last train"* · *"Kept if better on the gold set"*) · slide 1 (*"Gold set scores every model, now and later. It is never used for training"*) · slide 3 SL3-3 → SRS-P1-005 / 006 · BO-07 · QĐ 73 (**Phase 1A**) · ADD-05 (gold tách hai) · [FID-006](../../docs/features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) (ô 7–11, T8 ENOUGH_LABELS người quyết) · **[FID-007 v1.4](../../docs/features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) APPROVED** (ô 12–16: §3.5 luật giữ, §3.6 đường học, đếm đến hạn) · [FID-008 v1.5](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) (lệnh pipeline) · **[FID-019 v1.0](../../docs/features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) APPROVED** (QĐ 150 — adapter, nguồn nháp, I-gold, §3.5b ô 16, §4 nghiệm thu) · QĐ 146 / 148 / 149 / 150 · [CONS-046](../../docs/records/consultations/LVL-CONS-046_20261026_PHAN_BIEN_FID019_SAU_O5_REQUEST.md) · nối [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) · [EXP-058](../LVL-EXP-058_20261026_LO_M0_30_ANH_TINH_GIO/README.md)
Owner: Andy Phan | Author: Claude | Chạy (sau khi README duyệt + code FID-019): lệnh pipeline FID-008 / 019 + `python scripts/run_exp.py LVL-EXP-059 -- …` | Phần nặng: `runs/LVL-EXP-059/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy; **chặn bởi:** code FID-019 · chia `inspection_14` (QĐ 149) + I-gold vẽ mù · ô 5 B của FID-018 (EXP-058))
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chạy **một vòng lõi đúng slide 2 qua pipeline** (không script rời) cho ≥ 1 lớp: lô Stage 1 → người sửa → ô 11 "đủ nhãn?" (Andy quyết) → train **v1 trên mọi nhãn đã duyệt** → Stage 2 nháp **box + mask** → người sửa → ô 15 đến hạn → ô 16 **giữ nếu tốt hơn trên gold**. Là phần (ii) của nghiệm thu Phase 1A (FID-019 §4) |
| Chỉ số | **Ô 16 — số quyết định (FID-007 §3.5 + FID-019 §3.5b):** box F1 @ IoU 0,3 **có xét lớp** (lớp = top-1 classifier ảnh mẫu **khoá chung** cho mốc và ứng viên), gộp vi mô, Δ ghép cặp, KTC 95 % bootstrap theo **khối** (QĐ 149) · **ba số báo cùng:** F1 không lớp · F1 có lớp · top-1 / top-3 classifier trên proposal khớp · **số vận hành (không làm cổng):** ghép tâm 1–1 R@10 / F1@10 · audit mask / OBB · **"bật nháp lớp nào"** = thời gian sửa vs vẽ tay (FID-006 §3.4) |
| Đầu vào | lô Stage 1 = **train_fit chưa vẽ** (1.223 ảnh; không VALID / GT3 / `test` / M0) · nhãn đã duyệt (`annotation_complete`) · mốc = cấu hình nguồn nháp khoá ở ô 5 A (tệp + `provenance.json`) · gold `decision` = **I-gold** (`inspection_14`, ≥ 15 khối / ≥ 30 ảnh, vẽ mù nhiều lớp — FID-019 §3.2b) |
| Đầu ra | sự kiện FID-002 · `candidate_model_status` / `class_enablement[lớp]` / `pipeline_validation_status` · model v1 (+ v2 nếu đến hạn) · sổ ứng viên + sổ `read_for_scoring` · `results/vong1.json` |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | **mốc v1** (FID-007 §3.5) = cấu hình nguồn ô 5 A, đóng băng `detector_version` / `classifier_version` / `anchor_set_version` / `ontology_version` trước lần đọc I-gold đầu |
| Cải thiện | `MODEL_KEPT` → v1 làm pre-label lô sau (chỉ lớp `ENABLED`); `MODEL_INCONCLUSIVE` → thu thêm nhãn rồi đánh giá lại (trong `max_reads`); **không giữ model nào** → lô sau + bàn giao (EXP-060) dùng cấu hình nguồn ô 5 khoá (`provenance.source = o5A`) (CONS-047 GK-7) |

## 1. Mục tiêu
Slide 2 + slide 3 SL3-3 *"Establish core auto-labeling loop integration"*. Hydro đã mô phỏng vòng này (FID-007 §3.7, EXP-007…013, EXP-039); LineVue chưa chạy vòng nào qua pipeline (pipeline_map: `l_stage1` / `l_stage2` = chưa). EXP này là vòng đầu trên dữ liệu khách thật.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — luật lấy từ FID-006 / 007 / 019, không đặt luật mới)
**2.1 Trình tự (một vòng):**
1. **Stage 1 lô 50 ảnh train_fit chưa vẽ** (FID-019 Q7, gồm **8 ảnh canary** Andy vẽ mù trước khi mở nháp) — vòng 1 **ngẫu nhiên phân tầng theo video**, ưu tiên video ít ảnh trong train, mỗi ảnh ghi `selection_source` (QĐ 149). **`batch` chọn luôn lô 2 (50 ảnh dự phòng, cùng luật, seed ghi sổ — chỉ manifest)** nhưng **chỉ mở** khi ô 11 chưa đủ (CONS-047 PL-5 / GK-5); lô 2 là **kho dự phòng**, không bắt buộc vẽ hết — ghi **số lô và số ảnh thực tế** đã vẽ (GPT câu 5). **Hai nhánh, ghi rõ:** (a) EXP-058 = `STAGE1_WITH_DRAFTS` → Stage 1 sửa nháp nguồn khoá · (b) EXP-058 = `STAGE1_FROM_SCRATCH` / `INCONCLUSIVE` → Stage 1 **vẽ tay từ đầu** (slide 1 "NO · People label"), không đẩy nháp; canary vẫn vẽ mù như nhau. Test tích hợp FID-019 phủ **cả hai nhánh**.
2. **Ô 11 (FID-006 T8):** báo số ảnh / khối đã duyệt **theo lớp**, kèm **lớp đã thấy / chưa thấy** trong lô (số vết · số khối theo lớp; lớp 0 vết ghi rõ — CONS-047 PL-6) → **Andy quyết** `ENOUGH_LABELS` / **`NOT_ENOUGH_LABELS`** (ghi sổ, không tự chuyển). `NOT_ENOUGH_LABELS` → mở lô 2 (rồi lô tiếp từ train_fit nếu cần, cùng luật chọn) **trước** khi train v1, lặp Stage 1. Gợi ý số từ đường học EXP-056 — chỉ tham khảo (OPN-02).
3. **Ô 12:** train **v1 trên mọi nhãn đã duyệt** (FID-007 Q14); ảnh đã kiểm toàn ảnh, 0 vết = mẫu âm (FID-019 Q11); **checkpoint cuối**, không chọn epoch trên gold; ứng viên vào **sổ ứng viên** kèm giả thuyết khoá trước.
4. **Ô 13–14:** nháp v1 = box RF-DETR + mask SAM 3 từ box → CVAT → người sửa; box lớp chưa `ENABLED` hiện với `needs_review`, không ẩn (FID-019 H24).
5. **Ô 15 `due`** — **bắt buộc gọi và ghi quyết định** sau khi lô Stage 2 đầu (nháp v1) đã được sửa + `pull` hoàn chỉnh: checklist 3 phần (sẵn sàng dữ liệu · coverage gain · ngân sách) + `new_independent_units` theo lớp chính → **`NOT_DUE`**: ghi sổ, **không** train v2 — ứng viên đi ô 16 là **v1** · **`DUE`**: chỉ train v2 khi đã có **nhãn mới đã duyệt** từ lô Stage 2 **và** người xác nhận; ứng viên đi ô 16 là v2. **Không** train v2 chỉ để hoàn tất sơ đồ; Phase 1A **không** đòi phải có v2 (CONS-047 GPT câu 5).
6. **Ô 16:** luật giữ FID-007 §3.5 + FID-019 §3.5b — ứng viên (v1 hoặc v2) so **mốc ô 5 khoá**; **một lần đọc** = một quyết định ứng viên đã đăng ký; Phase 1A chỉ detector mới + classifier cố định.

**2.2 Tiêu chí:**

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| A1 vòng trọn qua pipeline | mọi bước có `run_log`, sự kiện FID-002, không ghi đè, người quyết ô 11 / 15 / 16 ghi sổ, round-trip CVAT | bắt buộc | bước |
| A2 cách ly | train ↔ I-gold không chung video (`inspection_14` chỉ `test`); video ảnh mẫu ∩ video I-gold = ∅; gold không vào train; mỗi lần đọc ghi `read_for_scoring` ≤ `gold_decision_max_reads` · `role_ledger` đánh dấu **`negative`** cho ảnh 0 vết làm mẫu âm và **`canary_round`** cho canary — canary chỉ vào nhãn train **sau** khi đã đo xong vòng của nó (không train model rồi chấm canary của chính vòng đó — CONS-047 GK-6) · sha tệp chia + cấu hình nguồn ghi ở đây và khớp EXP-060 | bắt buộc | ảnh / video / lần đọc |
| A3 ô 16 | **Giữ** khi KTC 95 % của Δ gộp > 0 **và** không lớp nào (≥ 5 nhóm) có KTC Δ lớp < 0 hoàn toàn; lớp < 5 nhóm → `INSUFFICIENT_EVIDENCE` / `NOT_VALIDATED_FOR_CLASS` | `MODEL_KEPT` / `REJECTED` / `INCONCLUSIVE` (+ `NO_VALID_BASELINE` chỉ khi không có mốc hợp lệ — **do lỗi chuẩn bị = không đạt**) | khối |

**Kiểm tra bằng code ở từng ranh giới (assertion — không phải cổng mới; CONS-047 GPT câu 6):**
- **trước `train`:** mọi ảnh thuộc vai trò train · `annotation_complete` (đã duyệt hết lớp) · ảnh âm có xác nhận "kiểm toàn ảnh, 0 vết" · canary có bản vẽ mù **trước** nháp (timestamp) và chỉ vào train sau khi đo xong vòng · annotation mới đã `pull` xác nhận · không ảnh nào thuộc I-gold / I-handover / VALID / GT3 / M0 · video ảnh mẫu ∩ video I-gold = ∅;
- **trước `evaluate`:** mốc / ứng viên / classifier / `ontology_version` đã khoá · ứng viên có trong sổ + `provenance.json` hợp lệ · `read_budget` còn;
- **trước `keep`:** trạng thái ô 16 hợp lệ · quyết định người ghi sổ;
- test **cả đường lỗi** (vi phạm từng điều trên → từ chối), không chỉ đường thành công.

**ĐẠT (phần (ii) Phase 1A — FID-019 §4)** = A1 + A2 + ô 16 ra trạng thái hợp lệ. Cấu hình **khoá trước khi vẽ I-gold** (QĐ 149 / 150): `gate_metric` = box F1 @ IoU 0,3 có lớp · **`min_gain` = 0** (cận dưới KTC > 0 — FID-007 Andy #334) · **`gold_decision_max_reads` = 3** (trần vận hành) · hết lượt → `MAX_READS_REACHED`, giữ model hiện hành, ứng viên shadow mode, không promote. Báo cáo ghi **"single-video (`inspection_14`) · algorithmic clusters · ≤ 4 khối anomaly trong gold · decision confidence thấp"**; > 50 % lần đọc `INCONCLUSIVE` → "statistical power insufficient".

**2.3 Hai quyết định tách nhau (FID-007):** giữ model (ô 16, cấp ứng viên) ≠ bật nháp Stage 2 cho lớp nào (thời gian sửa, cấp lớp — FID-006 §3.4).
**2.4 Gold `decision` LineVue = I-gold** (QĐ 148 / 149, FID-019 §3.2b E1): chia lại `inspection_14` **theo khối** (gộp cluster liền kề < 120 khung), `handover50_v1` supersede bằng `handover50_v2`, 4 / 4 khối anomaly; dry-run V0 khả thi (I-gold 15 khối / 30 ảnh). Andy vẽ mù **trước** khi có kết quả Stage 2 nào. GT3 (DEV_DIAGNOSTIC) và VALID_SELECTION (tập chọn) **không** làm gold giữ / bỏ. *(Kế hoạch cũ "D5 từ `hold`" — bỏ: `hold` chỉ còn 1 video / 4 ảnh chưa dùng, CA-064.)*
**2.5 Cổng ô 16 (đã chốt — FID-019 Q2, QĐ 150):** giữ cổng FID-007 (IoU 0,3 có lớp), báo ghép tâm 1–1 kèm (số vận hành ≠ số quyết định).

## 3. Cách chạy (sau code FID-019)
| Bước (FID-008 / 019) | Máy | Việc |
|---|---|---|
| `batch` | CPU | lô train_fit chưa vẽ (seed, phân tầng video, 8 canary, `selection_source`) → `role_ledger` |
| `draft` → `push` | GPU / CVAT | nháp nguồn khoá (hoặc không nháp) → task |
| `pull` → `enough` | CVAT / CPU | nhãn + checklist + đếm theo lớp → Andy quyết ô 11 |
| `train` | GPU | v1 trên mọi nhãn đã duyệt — adapter RF-DETR ô dải cáp → sổ ứng viên |
| `draft` (Stage 2) → `push` → `pull` | GPU / CVAT | nháp v1 box + mask → người sửa |
| `due` → (`train` nếu `DUE`) | CPU / GPU | checklist → `NOT_DUE` (ghi sổ, ứng viên = v1) hoặc `DUE` + nhãn mới → v2 (người xác nhận) |
| `evaluate` → `keep` | CPU | ô 16 trên I-gold → sự kiện + ba trạng thái |
| `rollback` (nếu cần) | CPU | trả `active_model` về model trước |

Chi phí (V3): Andy ~3–5 giờ (2 lô ~50 ảnh) + I-gold vẽ mù ~1–1,5 giờ · GPU ~1–2 giờ · 0 USD.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
- Không dùng VALID / GT3 làm gold giữ / bỏ (đã dùng chọn / chẩn đoán — ADD-05) · không pretrain từ Hydro cho model giao khách (FID-007 §2) · không tự `enabled` model (người quyết) · không train trên ảnh chưa `annotation_complete` (CONS-044 r2-6) · không bootstrap theo ảnh (CONS-046).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-26 | **APPROVED — QĐ 151** (Andy #1919 "đồng ý"; CONS-047 v1.0 DONE). Nội dung = v0.4 |
| v0.4 | 2026-10-26 | CONS-047 GPT (CONDITIONAL): **sửa lỗi logic** — `due` bắt buộc gọi sau lô Stage 2 đầu; `NOT_DUE` → ứng viên ô 16 = v1, không train v2; `DUE` → v2 chỉ khi có nhãn mới đã duyệt + người xác nhận; Phase 1A không đòi v2 · nhánh `NOT_ENOUGH_LABELS` (lô 2 là kho dự phòng, ghi số lô / ảnh thực tế) · **assertion** trước `train` / `evaluate` / `keep` + test đường lỗi |
| v0.3 | 2026-10-26 | CONS-047 (Pilot APPROVE · Grok CONDITIONAL): `batch` chọn sẵn lô 2 (chỉ mở khi ô 11 chưa đủ, trước train v1) · ghi rõ hai nhánh sửa nháp / vẽ tay theo EXP-058 + test phủ cả hai · ô 11 báo lớp đã thấy / chưa thấy · A2: `role_ledger` `negative` + `canary_round` (canary vào train sau khi đo xong vòng) · sha khớp EXP-060 · fallback "không giữ model → nguồn ô 5 khoá". Chờ GPT (nếu gửi) + Andy duyệt |
| v0.2 | 2026-10-26 | Đồng bộ FID-019 v1.0 APPROVED (QĐ 149 / 150, CONS-046): lô Stage 1 `hold` → **train_fit chưa vẽ** 50 ảnh gồm 8 canary · D5 → **I-gold** chia theo khối · bootstrap theo khối · `min_gain` 0 / `max_reads` 3 (thay đề xuất 0,02 / 5) + `MAX_READS_REACHED` / shadow · mốc + ba số + classifier khoá chung (§3.5b) · ba trạng thái model / lớp / pipeline · `NO_VALID_BASELINE` do lỗi = không đạt · §2.5 đóng (giữ cổng FID-007) · bước `rollback`. Chờ Andy duyệt README |
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D5; luật = FID-006 / 007 nguyên văn, sửa bản nháp đầu đặt luật 2b + VALID làm gold — Andy #1868 "đọc lại đề bài … không làm bừa") — chờ FID-019 + D6 + Andy duyệt (`min_gain`, `max_reads`, §2.5) |
