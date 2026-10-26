# LVL-EXP-059 — Vòng gán nhãn lõi LineVue (slide 2): lô Stage 1 → "đủ nhãn để train?" → train model v1 trên mọi nhãn đã duyệt → Stage 2 nháp box + mask → "train lại đến hạn?" → giữ nếu tốt hơn trên gold (Phase 1A)
ID: LVL-EXP-059 | Version: v0.1 | Status: DRAFT | Date: 2026-10-26
Truy vết: **slide James 2** (Stage 1 ô 7–11 · Stage 2 ô 12–16: *"Enough labels to train? e.g. [__] images"* · *"Train model v1 — on all verified labels"* · *"Model drafts — pre-label model: boxes and masks"* · *"Retrain due? N new labels since last train"* · *"Kept if better on the gold set"*) · slide 1 (*"Gold set scores every model, now and later. It is never used for training"*) · slide 3 SL3-3 → SRS-P1-005 / 006 · BO-07 · QĐ 73 (**Phase 1A**) · ADD-05 (gold tách hai) · [FID-006](../../docs/features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) (ô 7–11, T8 ENOUGH_LABELS người quyết) · **[FID-007 v1.4](../../docs/features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) APPROVED** (ô 12–16: §3.5 luật giữ, §3.6 đường học, đếm đến hạn) · [FID-008 v1.5](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) (lệnh pipeline) · [FID-019](../../docs/features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) DRAFT (adapter + nguồn nháp LineVue) · CT-075 (D5 "trước lần giữ / bỏ model Stage 2 đầu tiên") · **QĐ 146** (D5, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · nối [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) · [EXP-058](../LVL-EXP-058_20261026_LO_M0_30_ANH_TINH_GIO/README.md)
Owner: Andy Phan | Author: Claude | Chạy (sau khi FID-019 + README duyệt): lệnh pipeline FID-008 / 019 + `python scripts/run_exp.py LVL-EXP-059 -- …` | Phần nặng: `runs/LVL-EXP-059/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code; **chặn bởi FID-019 chưa APPROVED + gold `decision` LineVue chưa có (D6 / CT-075)**)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chạy **một vòng lõi đúng slide 2 qua pipeline** (không script rời) cho ≥ 1 lớp: lô Stage 1 → người sửa → ô 11 "đủ nhãn?" (Andy quyết) → train **v1 trên mọi nhãn đã duyệt** → Stage 2 nháp **box + mask** → người sửa → ô 15 đến hạn (N nhãn mới) → ô 16 **giữ nếu tốt hơn trên gold**. Đạt = Phase 1A (QĐ 73) |
| Chỉ số | **Ô 16 (cổng, FID-007 §3.5, chốt v0.5):** **box F1 @ IoU 0,3 CÓ XÉT LỚP**, gộp vi mô, hiệu ghép cặp Δ = F1(ứng viên) − F1(đang dùng / mốc), KTC 95 % bootstrap theo đơn vị · **báo kèm, không làm cổng:** box F1 không xét lớp · ghép tâm 1–1 R@10 / F1@10 (FID-018 CA-051 — box mảnh) · mask / OBB · **câu hỏi riêng "bật nháp lớp nào"** = thời gian sửa nháp vs gán từ đầu (FID-006 §3.4, EXP-058) |
| Đầu vào | lô Stage 1 `hold` (không VALID / GT3 / `test` / M0 / D5) · nhãn đã duyệt hiện có (`annotation_complete`) · model khởi đầu = cấu hình khoá D1 (EXP-056 chính thức) · gold `decision` LineVue (**chưa có** — §2.4) |
| Đầu ra | sự kiện FID-002 (`ENOUGH_LABELS`, `STAGE2`, `MODEL_KEPT` / `MODEL_REJECTED` / `MODEL_INCONCLUSIVE` / `NO_VALID_BASELINE`) · model v1 (+ v2 nếu đến hạn) · sổ `read_for_scoring` · `results/vong1.json` |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | **mốc v1** = nháp Stage 1 tốt nhất có box của từng lớp, đóng băng danh sách trước khi chấm (FID-007 §3.5) — ở LineVue = nguồn ô 5 thời điểm A (EXP-057) |
| Cải thiện | `MODEL_KEPT` → v1 làm pre-label lô sau; `MODEL_INCONCLUSIVE` → thu thêm nhãn độc lập rồi đánh giá lại |

## 1. Mục tiêu
Slide 2 + slide 3 SL3-3 *"Establish core auto-labeling loop integration"*. Hydro đã mô phỏng vòng này (FID-007 §3.7, EXP-007…013, EXP-039); LineVue chưa chạy vòng nào qua pipeline (pipeline_map: `l_stage1` / `l_stage2` = chưa). EXP này là vòng đầu trên dữ liệu khách thật.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — luật lấy từ FID-006 / 007, không đặt luật mới)
**2.1 Trình tự (một vòng):**
1. Stage 1 lô ~40–60 ảnh `hold` (Q2 FID-019) — nháp nguồn khoá (ô 5 A) **chỉ khi** EXP-058 = `STAGE1_WITH_DRAFTS`; ngược lại Stage 1 vẽ từ đầu (slide 1 "NO · People label").
2. **Ô 11 (FID-006 T8):** báo số ảnh / đơn vị độc lập đã duyệt theo lớp → **Andy quyết** `ENOUGH_LABELS` (không tự chuyển). Gợi ý số từ đường học EXP-056 (§4d) — chỉ tham khảo (OPN-02).
3. **Ô 12:** train **v1 trên mọi nhãn đã duyệt** (FID-007 Q14: mọi lớp có nhãn; chỉ lớp `ENOUGH_LABELS` chuyển `STAGE2`); chọn cấu hình / epoch bằng train-val, **không** bằng gold (FID-007 §3.5); checkpoint theo CT-080.
4. **Ô 13–14:** nháp v1 = box RF-DETR + mask SAM 3 từ box (*"boxes and masks"* — slide 2; FID-007 v1.1: box RF-DETR + mask ghép) → CVAT → người sửa.
5. **Ô 15:** đếm `new_independent_units` theo lớp kể từ `model_id` hiện hành; `retrain_trigger` khai trong `project.yaml` (FID-007: **chưa có số** — OPN-03, đề xuất từ đường học) → đến hạn → người xác nhận train v2.
6. **Ô 16:** luật giữ FID-007 §3.5 nguyên văn.

**2.2 Tiêu chí:**

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| A1 vòng trọn qua pipeline | mọi bước có `run_log`, sự kiện FID-002, không ghi đè, người quyết ô 11 / 15 / 16 ghi sổ, round-trip CVAT | bắt buộc | bước |
| A2 cách ly | train ↔ gold `decision` không chung video; gold không vào train; mỗi lần đọc gold ghi `read_for_scoring` ≤ `gold_decision_max_reads` | bắt buộc | ảnh / video / lần đọc |
| A3 ô 16 | **Giữ** khi KTC 95 % của Δ gộp > 0 **và** không lớp nào (≥ 5 nhóm đơn vị) có KTC Δ lớp < 0 hoàn toàn; Δ ≥ `min_gain` | `MODEL_KEPT` / `REJECTED` / `INCONCLUSIVE` / `NO_VALID_BASELINE` (FID-007) | đơn vị |

**ĐẠT (Phase 1A)** = A1 + A2 + ô 16 cho ra **một trong bốn trạng thái hợp lệ** (giữ hay không giữ đều là vòng chạy đúng). `min_gain` và `gold_decision_max_reads` **bắt buộc khai trước khi chấm** — thiếu → code từ chối (FID-007 §3.5) → **Andy chốt số khi duyệt README** (đề xuất: `min_gain` = 0,02 · `max_reads` = 5 — V3).

**2.3 Hai quyết định tách nhau (FID-007):** giữ model (ô 16, cấp ứng viên) ≠ bật nháp Stage 2 cho lớp nào (thời gian sửa, cấp lớp — FID-006 §3.4).
**2.4 Gold `decision` LineVue — CHƯA CÓ (chặn bước ô 16).** *Cập nhật QĐ 148 (26/10): khách không có video mới → gold `decision` = **I-gold** (~33 đơn vị `inspection_14`, vẽ mù nhiều lớp) theo [FID-019 §3.2b E1](../../docs/features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) — đoạn dưới (D5 từ `hold`) là kế hoạch cũ, thay bằng I-gold.* GT3 = DEV_DIAGNOSTIC (chung video ảnh mẫu, đã dùng chẩn đoán nhiều lần) · VALID_SELECTION = tập **chọn cấu hình** (đã đọc nhiều lần) → **không** làm gold giữ / bỏ. Theo CT-075 điều kiện (4), **D5 vẽ mù** (ảnh `hold`, khác video ảnh mẫu / train, ≥ 20–30 ảnh lành) phải có **trước** ô 16 đầu tiên → làm ở D6 (lộ trình), là gold `decision` của vòng này. `gold_final` (`test` = `inspection_14`, FID-008 §3.11) **không** dùng ở ô 16 (FID-007: TEST chỉ mở một lần / bản phát hành).
**2.5 Mâu thuẫn cần Andy chốt:** FID-007 (13/10) chốt cổng = box F1 @ IoU 0,3 có xét lớp; FID-018 (25/10, CA-051 / QĐ 142) cho box mảnh LineVue dùng **ghép tâm 1–1**. Đề xuất: giữ cổng FID-007 (đã APPROVED), báo ghép tâm 1–1 kèm; nếu Andy muốn đổi cổng → sửa FID-007 trước khi chấm.

## 3. Cách chạy (sau FID-019)
| Bước (FID-008) | Máy | Việc |
|---|---|---|
| `batch` | CPU | lô `hold` (seed, theo video, ngoài gold / VALID / GT3 / `test` / M0 / D5) → `role_ledger` |
| `draft` → `push` | GPU / CVAT | nháp nguồn khoá (hoặc không nháp) → task |
| `pull` → `enough` | CVAT / CPU | nhãn + checklist + đếm theo lớp → Andy quyết ô 11 |
| `train` | GPU | v1 trên mọi nhãn đã duyệt — adapter RF-DETR ô dải cáp (FID-019) |
| `draft` (Stage 2) → `push` → `pull` | GPU / CVAT | nháp v1 box + mask → người sửa |
| `due` → `train` | CPU / GPU | đến hạn → v2 (người xác nhận) |
| `evaluate` → `keep` | CPU | ô 16 trên gold `decision` (D5) → sự kiện |

Chi phí (V3): Andy ~3–5 giờ (2 lô ~50 ảnh) + D5 vẽ mù ~1 giờ · GPU ~1–2 giờ · 0 USD.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
- Không dùng VALID / GT3 làm gold giữ / bỏ (đã dùng chọn / chẩn đoán — ADD-05) · không pretrain từ Hydro cho model giao khách (FID-007 §2) · không tự `enabled` model (người quyết) · không train trên ảnh chưa `annotation_complete` (CONS-044 r2-6).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D5; luật = FID-006 / 007 nguyên văn, sửa bản nháp đầu đặt luật 2b + VALID làm gold — Andy #1868 "đọc lại đề bài … không làm bừa") — chờ FID-019 + D6 + Andy duyệt (`min_gain`, `max_reads`, §2.5) |
