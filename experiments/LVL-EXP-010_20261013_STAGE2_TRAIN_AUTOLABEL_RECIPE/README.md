# LVL-EXP-010 — FID-007 §3.7 bước 2: train lại theo công thức Auto_Label trên TRAIN v3 (box RF-DETR Small 7 lớp + mask Mask2Former + cờ RF-DETR-Seg), nháp box + point + OBB
ID: LVL-EXP-010 | Version: v1.1 | Status: APPROVED | Date: 2026-10-13
Truy vết: SRS-ST2-001 / 002 (SL2-2a *"Train model v1 — On all verified labels"*, SL2-2b *"boxes and masks"*) · LVL-FID-007 **v1.1** §3.7 bước 2 + §3.2b A1–A7, A9, A10 · quyết định 33, 34, 35 · [LVL-REF-003](../../docs/records/references/LVL-REF-003_20261013_AUTO_LABEL_KET_QUA_VA_CHECKPOINT.md) · EXP-007 (thử khô `rfdetr` 1.8.3 ĐẠT) · Q15 = A
Owner: Andy Phan | Author: Claude | Chạy: **chưa** — README **APPROVED** (Andy #369, cổng 3); trước khi chạy GPU vẫn cần: adapter `src/lvl/train_rfdetr.py` + `src/lvl/train_m2f.py` + test không GPU, sửa `stage2.combine_drafts` sang G1 + point (T6 v1.1), thử khô `--fake` ĐẠT, rồi `scripts/run_exp.py LVL-EXP-010`

> Model **chỉ nội bộ hydro_sim** (Hydro CC BY-NC-SA 4.0; Mask2Former Q15 = A). Khởi tạo **chỉ từ trọng số COCO công khai** (RF-DETR Small, Mask2Former Swin-T COCO) — **không** khởi tạo từ checkpoint Auto_Label (đã thấy 197 khung gold → rò). TRAIN v3 dùng nhãn chuyên gia → đo **trần** (FID-007 §3.7 cảnh báo).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Model Stage 2 v1 của LVL theo công thức tốt nhất Auto_Label, chấm sạch trên gold v1 đủ 289 khung; so mốc Stage 1 tốt nhất có box (đóng băng) và đặt cạnh mốc EXP-009 |
| Chỉ số | **Cổng (FID-007 §3.5):** box F1 @ IoU 0,3 **có xét lớp**, gộp vi mô · báo kèm: box F1 không xét lớp · **point** (A9) theo thước EXP-004 + point trong mask gold · mask IoU G1 + clDice / Boundary IoU / phủ ≥ 90 % (A5) · **OBB** IoU xoay, F1 theo lớp (A10, FID-005 §3.6) · tất cả **theo lớp + theo seed** |
| Đầu vào | TRAIN v3 3.296 khung (nhánh box: mọi khung; nhánh mask: 454 khung đủ mask + khung sạch — T10); train-val tách **từ TRAIN theo đơn vị** (FID-009 §3.2b) để chọn epoch / ngưỡng / ngưỡng cờ |
| Đầu ra | 3 seed × (box Small 7 lớp + Mask2Former) + 1 seed RF-DETR-Seg cờ; hồ sơ model FID-007 §3.3; nháp T6 v1.1 (box + point + mask G1 + cờ) trên gold |
| Độ chính xác | (sau khi chạy) |
| Ổn chưa | (sau khi chạy) |
| So với model nào | Mốc Stage 1 tốt nhất có box (EXP-002 / 003, **đóng băng trước khi chấm**, ghi "chọn trên decision gold") · mốc EXP-009 trên 44 khung sạch (tham khảo) |
| Cải thiện | Đường học §3.6 (bước 3), lỗi dài (bước 4), đo công sửa (bước 6) |

## 1. Công thức (V1 Auto_Label, REF-003)
| Nhánh | Model | Công thức | Thời gian Auto_Label (V0) → ước LVL (V3, tuyến tính theo số khung) |
|---|---|---|---|
| Box | RF-DETR **Small**, **7 lớp** (Auto_Label: 1 lớp) | 15 epoch, batch 2 × accum 8, lr 1e-4, `best_total` (CAL-EXP-081 §2) | 1 giờ 43 / 2.514 khung → **~2 giờ 15 / seed** |
| Mask | Mask2Former Swin-T COCO-instance | 20 epoch, đánh giá mỗi 4 epoch trên **train-val**, input 1024 × 576 (CAL-EXP-033 run B) | 86 phút / 433 khung → **~1 giờ 30 / seed** |
| Cờ | RF-DETR-Seg Small | 20 epoch (CAL-EXP-031) | 63 phút → **~1 giờ 05**, 1 seed |
Ghép G1 + point A9 + cờ như EXP-009 §1 bước 2–4. **Tổng 3 seed ~12 giờ** (qua đêm), 1 seed ~4 giờ 50. Một việc GPU một lúc, không chạy job đọc dữ liệu song song (bài học CAL CA-096).

## 2. Tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Kiểm rò `stage2.train()` (T2 / T13): 0 khung gold / TEST, 0 đơn vị chung; báo cáo rò §3.1 · khởi tạo qua `check_pretrain` (COCO công khai) | 0 vi phạm |
| C1 | 3 seed chạy hết, 0 OOM, VRAM ≤ 5,5 GB | đạt |
| C2 | Chấm gold **một lần cho ứng viên cuối** (FID-007 §3.5), `gold_decision_max_reads` = 5 ghi sổ | đúng |
| C3 | Hợp đồng nháp T6 v1.2: box + point + `point_source` + mask G1 / `none` + `obb` + cờ | 100 % |
| Kết quả | Báo trung vị + khoảng 3 seed; luật giữ ô 16 (KTC Δ ghép cặp theo đơn vị, lớp < 5 nhóm `INSUFFICIENT_CLASS_EVIDENCE`) — đây là **mô phỏng** quyết định v1 vs mốc Stage 1 | mô tả |

## 3–7
(điền sau khi duyệt / chạy)

| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-13 | **APPROVED** — Andy #374: thêm OBB (A10) vào nháp + chỉ số |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #369 "approve cả LVL-FID-007 và exp 009 010" (cổng 3): công thức + tiêu chí C0–C3 chốt như v0.1; GPU chỉ sau adapter + test + thử khô ĐẠT |
| v0.1 | 2026-10-13 | Bản nháp (Andy #362 phương án 3, #364, #365 / #366): công thức Auto_Label trên TRAIN v3, 7 lớp, 3 seed, khởi tạo COCO công khai, nháp box + point. **Chờ** adapter + test + thử khô, rồi Andy duyệt |
