# LVL-EXP-009 — Mốc tham khảo: 4 checkpoint production Auto_Label (box + mask + point) trên 44 khung gold v1 sạch
ID: LVL-EXP-009 | Version: v1.0 | Status: APPROVED | Date: 2026-10-13
Truy vết: SRS-ST2-001 / 002 · LVL-FID-007 **v1.1** §3.2b **A8** (mốc checkpoint), A3 (G1), A4 (cờ), A9 (box + point) · quyết định 33, 34, 35 (Andy #358, #362, #365 / #366) · [LVL-REF-003](../../docs/records/references/LVL-REF-003_20261013_AUTO_LABEL_KET_QUA_VA_CHECKPOINT.md) · Q15 = A (Mask2Former chỉ nội bộ hydro_sim, Andy #364)
Owner: Andy Phan | Author: Claude | Chạy: **chưa** — README **APPROVED** (Andy #367, cổng 3); còn viết `exp009.py` + thử khô `--fake` (CPU) rồi mới chạy GPU qua `scripts/run_exp.py LVL-EXP-009`

> **Suy luận, không train.** Checkpoint Auto_Label **chỉ đọc**, kiểm sha256 trước khi nạp. Chỉ chấm khung gold **sạch** đối với tập train / valid của chính các checkpoint (REF-003 §4). Kết quả là **mốc tham khảo** cho EXP-010, **không** phải mốc ô 16.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Biết checkpoint tốt nhất Auto_Label làm được gì trên gold LVL **khi không rò**: tìm vật (box), trỏ vật (point), vẽ vật (mask) — để EXP-010 (train lại trên TRAIN v3) có mốc so |
| Chỉ số | **Box** F1 @ IoU 0,3 **không xét lớp** (expA 1 lớp) · **Point** (A9): tỉ lệ nhãn gold có ≥ 1 point trong box gold (thước EXP-004, ghép 1-1) + point trong mask gold (khi có mask) — báo tách `point_source` · **Mask** IoU khớp G1 + clDice / Boundary IoU / phủ ≥ 90 % chiều dài cho lỗi dài (A5) · cờ `MASK_DISAGREE` bắt bao nhiêu mask kém |
| Đầu vào | Gold v1 (289 khung) → **44 khung sạch chặt** (38 có lỗi, 6 không lỗi; 7 lỗi vật lý / 5 lớp) + **8 khung không lỗi có điều kiện** (báo tách). Script tính lại danh sách sạch từ tệp gốc, không dùng bảng tay |
| Đầu ra | Nháp theo hợp đồng FID-007 v1.1 T6: box, `point` + `point_source`, mask G1, `flags`; bảng chỉ số; hình 1 khung / lớp |
| Độ chính xác | (sau khi chạy) |
| Ổn chưa | (sau khi chạy) |
| So với model nào | Không so để quyết — chỉ đặt cạnh nháp Stage 1 (EXP-005 box / EXP-008 point) trên **cùng 44 khung** nếu các khung đó có trong nháp đã lưu (kiểm khi viết code) |
| Cải thiện | EXP-010 |

## 1. Đường chạy (giống production Auto_Label — `production_lock.json` `propose` + `code_constants`, REF-003 §3)
1. **Box:** RF-DETR Small `expA` (`RFDETRSmall(pretrain_weights=…)`), ngưỡng 0,3, NMS 0,5, nguyên khung.
2. **Mask:** Mask2Former `run_B_e20` (input 1024 × 576, min_score 0,05, mask_thr 0,5, NMS 0,5) → **ghép G1** (`match_mode = pixels`, `min_px = 1`, giữ trọn mask) → box không có mask: `draft_mask_status = none` (**không** SAM 2 dự phòng — FID-007 v1.1 "không áp dụng"; ghi số box như vậy).
3. **Point (A9):** có mask → `geometry.reference_point(mask)`; không mask → tâm box (`point_source = box_center`).
4. **Cờ (A4):** RF-DETR-Seg Small A vẽ mask cho cùng box; IoU với mask chính < 0,5 (`disagree_thr` của production_lock) → `MASK_DISAGREE`; 2 nháp chung điểm ảnh → `MASK_SHARED`.
5. Code **viết mới trong LVL** (quyết định 4): adapter Mask2Former qua `transformers`, RF-DETR qua `rfdetr` 1.8.3; **không import** code Auto_Label. Kiểm tái lập: chạy cùng đường trên **val Auto_Label 579** chỉ để so với `expected_val` của production_lock (e2e IoU 0,4962, 75 / 101; 373 đề xuất sau NMS) — lệch > 0,01 → dừng, tìm nguyên nhân trước khi chấm gold LVL.

## 2. Tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | sha256 4 checkpoint khớp REF-003 · khối `model_licences.mask2former` có · danh sách khung sạch tính lại = 44 + 8 (khác → dừng, báo) | khớp |
| C1 | Tái lập production trên val 579 (bước 5) | \|e2e IoU − 0,4962\| ≤ 0,01 và số đề xuất sau NMS = 373 ± 2 |
| C2 | Hợp đồng nháp T6 + A9: mỗi nháp có box + point + `point_source`; point `mask_ref` nằm trong mask | 100 % |
| C3 | Gold đọc **một lần** qua FID-005 (`read_for_scoring`, ghi sổ); không chọn ngưỡng trên gold | đúng |

Ước GPU: vài phút (52 + 579 khung, suy luận). VRAM ước < 2 GB (production_lock: L1 1.181 MB đỉnh — V1).

## 3–7
(điền sau khi duyệt / chạy)

| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-13 | **APPROVED** — Andy #367 "commit và approve" (cổng 3): kế hoạch + tiêu chí C0–C3 chốt như v0.1 |
| v0.1 | 2026-10-13 | Bản nháp (Andy #364 "ok làm" + #365 / #366 box + point): mốc A8 trên 44 khung sạch, đường chạy production Auto_Label, point từ mask, kiểm tái lập trên val 579 trước khi chấm gold. **Chờ Andy duyệt** |
