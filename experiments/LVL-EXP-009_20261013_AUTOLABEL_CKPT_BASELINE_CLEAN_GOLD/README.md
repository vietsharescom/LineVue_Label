# LVL-EXP-009 — Mốc tham khảo: checkpoint Auto_Label (box + point + mask + OBB) trên 44 khung gold v1 sạch
ID: LVL-EXP-009 | Version: v1.3 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-ST2-001 / 002 · LVL-FID-007 **v1.1** §3.2b **A8** (mốc checkpoint), A3 (G1), A4 (cờ), A9 (box + point), A10 (OBB) · quyết định 33, 34, 35 (Andy #358, #362, #365 / #366) · [LVL-REF-003](../../docs/records/references/LVL-REF-003_20261013_AUTO_LABEL_KET_QUA_VA_CHECKPOINT.md) · Q15 = A (Mask2Former chỉ nội bộ hydro_sim, Andy #364)
Owner: Andy Phan | Author: Claude | Chạy: **XONG** 2026-10-13 (mã 0, §3) — README APPROVED (Andy #367 / #374); báo cáo Word [report_v1.3.docx](report_v1.3.docx)

> **Suy luận, không train.** Checkpoint Auto_Label **chỉ đọc**, kiểm sha256 trước khi nạp. Chỉ chấm khung gold **sạch** đối với tập train / valid của chính các checkpoint (REF-003 §4). Kết quả là **mốc tham khảo** cho EXP-010, **không** phải mốc ô 16.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Biết checkpoint tốt nhất Auto_Label làm được gì trên gold LVL **khi không rò**: tìm vật (box), trỏ vật (point), vẽ vật (mask + OBB) — để EXP-010 (train lại trên TRAIN v3) có mốc so |
| Chỉ số | **Box** F1 @ IoU 0,3 **không xét lớp** (expA 1 lớp) · **Point** (A9): tỉ lệ nhãn gold có ≥ 1 point trong box gold (thước EXP-004, ghép 1-1) + point trong mask gold (khi có mask) — báo tách `point_source` · **Mask** IoU khớp G1 + clDice / Boundary IoU / phủ ≥ 90 % chiều dài cho lỗi dài (A5) · **OBB** (A10, FID-005 §3.6): IoU xoay ghép 1-1, F1 ở ngưỡng chính · cờ `MASK_DISAGREE` bắt bao nhiêu mask kém |
| Đầu vào | Gold v1 (289 khung) → **44 khung sạch chặt** (38 có lỗi, 6 không lỗi; 7 lỗi vật lý / 5 lớp) + **8 khung không lỗi có điều kiện** (báo tách). Script tính lại danh sách sạch từ tệp gốc, không dùng bảng tay |
| Đầu ra | Nháp theo hợp đồng FID-007 v1.2 T6: box, `point` + `point_source`, mask G1, `obb`, `flags`; bảng chỉ số; hình 1 khung / lớp |
| Độ chính xác | 44 khung sạch (83 box gold / 33 có mask, **7 lỗi vật lý**): **box F1 0,64** (P 0,72 · R 0,58, không xét lớp) · **point F1 0,56** (từ mask 0,53 · tâm box 0,11) · point trong mask gold 14 / 33 · mask F1 0,35 / IoU e2e 0,19 (17 khung đủ mask, **4 đơn vị → chỉ mô tả**) · OBB F1 0,35 · cờ `MASK_DISAGREE` bắt 14 / 16 mask kém · 8 khung không lỗi: **0 nháp** (0 báo nhầm) |
| Ổn chưa | **C0–C3 ĐẠT** (2026-10-13, mã 0, 4 phút 11 s val 579 + 35 s gold; VRAM reserved 1.256 MB). C1: code LVL viết mới **0,4947 (74 / 101)** vs production 0,4962 (75 / 101), 373 đề xuất MAIN khớp đúng |
| So với model nào | Không so để quyết — chỉ đặt cạnh nháp Stage 1 (EXP-005 box / EXP-008 point) trên **cùng 44 khung** nếu các khung đó có trong nháp đã lưu (kiểm khi viết code) |
| Cải thiện | EXP-010 |

## 1. Đường chạy (giống production Auto_Label — `production_lock.json` `propose` + `code_constants`, REF-003 §3)
1. **Box (v1.1, Andy #374):** RF-DETR Small **`exp081_m2/small_s0`** (sha `21a50114…fa7f`) — cùng phép chia với expA (train 2.514 / valid 579 trùng, V0) nhưng train trên **nhãn M2 đúng góc xoay** (CLM-338: F1 82,59 vs expA 83,05, trong KTC). **Lý do (rà soát #372, V0):** expA train trên nhãn trước sửa CA-112 — 109 / 171 box xoay trong train lệch chuẩn M2 (IoU < 0,9), khác chuẩn gold LVL. **expA chỉ dùng cho C1** (tái lập production). Ngưỡng 0,3, NMS 0,5, nguyên khung; cả hai checkpoint **1 lớp** → box chấm không xét lớp.
2. **Mask:** Mask2Former `run_B_e20` (input 1024 × 576, min_score 0,05, mask_thr 0,5, NMS 0,5) → **ghép G1** (`match_mode = pixels`, `min_px = 1`, giữ trọn mask) → box không có mask: `draft_mask_status = none` (**không** SAM 2 dự phòng — FID-007 v1.1 "không áp dụng"; ghi số box như vậy).
3. **Point (A9):** có mask → `geometry.reference_point(mask)`; không mask → tâm box (`point_source = box_center`). **OBB (A10):** có mask → `masks.obb_info(mask)`; không mask → none.
4. **Cờ (A4):** RF-DETR-Seg Small A vẽ mask cho cùng box; IoU với mask chính < 0,5 (`disagree_thr` của production_lock) → `MASK_DISAGREE`; 2 nháp chung điểm ảnh → `MASK_SHARED`.
5. Code **viết mới trong LVL** (quyết định 4): adapter Mask2Former qua `transformers`, RF-DETR qua `rfdetr` 1.8.3; **không import** code Auto_Label. Kiểm tái lập: chạy cùng đường trên **val Auto_Label 579** chỉ để so với `expected_val` của production_lock (e2e IoU 0,4962, 75 / 101; 373 đề xuất sau NMS) — lệch > 0,01 → dừng, tìm nguyên nhân trước khi chấm gold LVL.

## 2. Tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | sha256 5 checkpoint khớp REF-003 v1.1 (thêm EXP-081 small_s0) · khối `model_licences.mask2former` có · danh sách khung sạch tính lại = 44 + 8 (khác → dừng, báo) | khớp |
| C1 | Tái lập production trên val 579 (bước 5) | \|e2e IoU − 0,4962\| ≤ 0,01 và số đề xuất sau NMS = 373 ± 2 |
| C2 | Hợp đồng nháp T6 + A9: mỗi nháp có box + point + `point_source`; point `mask_ref` nằm trong mask | 100 % |
| C3 | Gold đọc **một lần** qua FID-005 (`read_for_scoring`, ghi sổ); không chọn ngưỡng trên gold | đúng |

Ước GPU: vài phút (52 + 579 khung, suy luận). VRAM ước < 2 GB (production_lock: L1 1.181 MB đỉnh — V1).

## 3. Chạy
`python scripts/run_exp.py LVL-EXP-009 -- python experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/exp009.py` — [RUN_INFO.json](RUN_INFO.json) (mã 0; code chưa commit lúc chạy → `git_dirty: true`). Tham số: [config.yaml](config.yaml). Code dùng chung: `src/lvl/stage2_models.py` (model + hàm thuần, test `tests/test_lvl_stage2_models.py`), `stage2.combine_drafts` (G1 + point + OBB + cờ, T6 v1.2). Nháp: `runs/LVL-EXP-009/drafts_gold_clean.jsonl` (ngoài git). Kết quả: [results/exp009.json](results/exp009.json).

## 4. Kết quả (V0)
**C0** sha256 5 checkpoint khớp REF-003 v1.1; khối `model_licences.mask2former` có; danh sách sạch tính lại = **44 + 8** (lý do loại: trong train 197 · đơn vị trong train 175 · trong valid 20 · đơn vị trong valid 15 · cách ≤ 5 khung 19 · gần trùng 23).

**C1 — tái lập production trên val 579 (expA + chia điểm ảnh độc quyền):**
| | Production (đầu ra tham chiếu Auto_Label) | LVL (code viết mới) |
|---|---|---|
| IoU e2e **khớp theo box** (thước `production_lock`) | **0,4962** · 75 / 101 | **0,4947** · 74 / 101 |
| IoU e2e khớp theo mask (thước CAL-RPT-018 G1) | 0,5362 · 82 / 101 | 0,5346 · 81 / 101 |
| Đề xuất MAIN | 373 | 373 |
Bộ chấm của LVL chấm lại **chính đầu ra tham chiếu** ra đúng 0,4962 / 75 → bộ chấm đúng. Lệch 0,0015 ở LVL: không có SAM 2 dự phòng (FID-007 v1.2 "không áp dụng"; production có 1 mask gold tìm bằng SAM 2) — 13 đề xuất MAIN không mask.
**Sửa trong lúc làm (ghi rõ):** v1.1 viết C1 = 0,4962 nhưng code đầu tiên của Claude chấm "khớp theo mask" (ra 0,5362 trên đầu ra tham chiếu); tra V0 `run_fid211_val.py::mask_metrics` → 0,4962 là **khớp theo box** → thêm `e2e_box_matched` (có test) và chấm đúng thước. Không đổi ngưỡng, không đổi dữ liệu.

**Gold — 44 khung sạch chặt (box EXP-081 small_s0 nhãn M2, Mask2Former G1, cờ RF-DETR-Seg):**
| Đầu ra | TP | FP | FN | P | R | F1 |
|---|---|---|---|---|---|---|
| Box (không xét lớp, IoU 0,3) | 48 | 19 | 35 | 0,72 | 0,58 | **0,64** |
| Point — mọi nháp (điểm trong box gold) | 42 | 25 | 41 | 0,63 | 0,51 | **0,56** |
| · point suy từ mask (61 nháp) | 38 | 23 | 45 | 0,62 | 0,46 | 0,53 |
| · point = tâm box (6 nháp không mask) | 5 | 1 | 78 | 0,83 | 0,06 | 0,11 |
| Mask (17 khung đủ mask, 33 mask gold) | 10 | 14 | 23 | — | — | 0,35 (IoU e2e 0,19; trung vị IoU cặp trúng 0,67) |
| OBB (cùng 17 khung) | 10 | 14 | 23 | — | — | 0,35 |
Point suy từ mask nằm trong mask gold: 14 / 33. Cờ: 16 mask kém (0 < IoU < 0,5) → `MASK_DISAGREE` bắt 14; tổng 43 / 67 nháp bị cờ lệch, 42 cờ `MASK_SHARED` (G1 cho một mask Mask2Former ghép nhiều box). 8 khung không lỗi có điều kiện: 0 nháp.

## 5. Kết luận
**ĐẠT** — C0, C1 (0,4947 vs 0,4962, 373 / 373), C2 (100 % nháp có box + point + OBB / `none`), C3 (gold đọc qua FID-005, ngưỡng không chọn trên gold). Checkpoint Auto_Label tái lập đúng trong LVL (C1). Trên 44 khung gold **sạch** (không rò), mốc tham khảo: **box F1 0,64 · point F1 0,56** (không xét lớp). Mask / OBB F1 0,35 chỉ trên 4 đơn vị — **chỉ mô tả**. Không kết luận theo lớp (7 lỗi vật lý, 0 crushed / welded) — đúng phạm vi A8.

## 6. Giới hạn
47 / 52 khung từ cáp C03 (cáp khó nhất của Auto_Label, 0,32); KTC box `[0,0; 0,64]` từ bootstrap 7 đơn vị → không dùng; box 1 lớp → không có F1 có xét lớp; mốc này **không** thay mốc ô 16 (FID-007 §3.5).

## 7. Việc tiếp
**Báo cáo Word:** [report_v1.3.docx](report_v1.3.docx) — hình [fig_exp009.py](fig_exp009.py) → [figs/fig1_metrics.png](figs/fig1_metrics.png) (P / R / F1 theo đầu ra) · [figs/fig2_examples.png](figs/fig2_examples.png) (3 khung ví dụ: tìm đủ / bỏ sót / cờ MASK_DISAGREE); số đọc từ `results/` qua [make_report.py](make_report.py). Hình ví dụ đọc gold thêm 1 lần qua `score_mask.load_gold` (ghi sổ, chỉ minh hoạ).

EXP-010 (train lại công thức Auto_Label trên TRAIN v3, 7 lớp) — so trên cùng 44 khung + đủ gold 289; EXP-011 (box vs point Stage 1 trên gold).

| Version | Date | Thay đổi |
|---|---|---|
| v1.3 | 2026-10-14 | Sửa nhỏ sau DONE (Andy #403 báo cáo có hình phân tích): dòng `Chạy` cập nhật (còn ghi "chưa"); thêm `fig_exp009.py` + `make_report.py` + báo cáo Word v1.3; không đổi số / kết luận |
| v1.2 | 2026-10-13 | **DONE** — chạy GPU mã 0: C0–C3 ĐẠT; §3–§7 điền (V0 `results/exp009.json`); ghi rõ sửa thước C1 sang khớp theo box (đúng định nghĩa 0,4962) |
| v1.1 | 2026-10-13 | **APPROVED** — Andy #374 "sửa ngay" (rà soát #372): box chính = EXP-081 small_s0 (nhãn M2), expA chỉ tái lập C1; thêm OBB (A10) vào đầu ra + chỉ số |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #367 "commit và approve" (cổng 3): kế hoạch + tiêu chí C0–C3 chốt như v0.1 |
| v0.1 | 2026-10-13 | Bản nháp (Andy #364 "ok làm" + #365 / #366 box + point): mốc A8 trên 44 khung sạch, đường chạy production Auto_Label, point từ mask, kiểm tái lập trên val 579 trước khi chấm gold. **Chờ Andy duyệt** |
