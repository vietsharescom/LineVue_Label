# LVL-RPT-009 — Báo cáo gộp trên GOLD: Stage 1 (Qwen → SAM 3, box và điểm) · mốc checkpoint Auto_Label · Stage 2 v1 (train lại công thức Auto_Label) — box / point / mask / OBB
ID: LVL-RPT-009 | Version: v0.1 | Status: SUPERSEDED | Date: 2026-10-13
Truy vết: SRS-CS-006 / 007 · SRS-ST1-003 · SRS-ST2-001 / 002 / 005 / 006 · LVL-FID-007 v1.3 §3.5 + §3.7b bước 6–8 · LVL-EXP-009 v1.2 · LVL-EXP-010 v1.1 (đang chạy) · LVL-EXP-011 v1.1 · LVL-REF-003 v1.1 · quyết định 33–35 · Andy #377 / #388 (bước 1b)
Owner: Andy Phan | Author: Claude

> **Bản khung v0.1** — điền sẵn phần đã có số V0 (EXP-009, EXP-011); phần Stage 2 (EXP-010) và ô 16 điền khi EXP-010 xong (~06:00 14/10) + `keep_o16.py` chạy trên gold v2. Word dựng sau khi đủ số.

## 1. Đầu vào (cùng cho mọi model)
- **Gold v2** hydro_sim: 289 khung, 494 nhãn chuyên gia (= gold v1, chỉ đổi `definition_version` 2, `type` [box, point] — CT-018); VAL v3, **không train**. Bent 21 · broken 69 · crushed 34 · deposit 73 · long scratch 119 · spaced 124 · welded 54 box.
- **Đơn vị độc lập** (bootstrap): chỉ **deposit** có ≥ 5 nhóm đơn vị → 6 lớp còn lại `INSUFFICIENT_CLASS_EVIDENCE` (chỉ mô tả, không phủ quyết — Andy #70).
- **44 khung sạch** (REF-003 §4): tập con gold KHÔNG rò với checkpoint Auto_Label — chỉ dùng để so với mốc EXP-009.

## 2. Ba nhóm model (đầu ra đủ box + point; mask + OBB nếu có)
| Nhóm | Ô lưu đồ | Model | Train trên | Box / point / mask / OBB |
|---|---|---|---|---|
| Stage 1 | ô 3 → 4 (→ 8 → 9) | Qwen3-VL 2B / 4B (zero-shot) → SAM 3 | không train | box Qwen hoặc điểm Qwen → mask SAM 3 → box / point / OBB suy từ mask |
| Mốc Auto_Label | ô 13 (tham khảo) | RF-DETR Small EXP-081 (1 lớp, nhãn M2) + Mask2Former run_B + cờ RF-DETR-Seg | Auto_Label train (rò 197 khung gold → chỉ 44 khung sạch) | box · point từ mask · mask G1 · OBB |
| **Stage 2 v1** | ô 12 → 13 → 16 | RF-DETR Small **7 lớp** + Mask2Former + cờ RF-DETR-Seg, khởi tạo COCO công khai, 3 seed | TRAIN v3 (2.162 khung, train-val 538) | box · point từ mask · mask G1 · OBB |

## 3. Stage 1 trên gold — box vs điểm (EXP-011, V0)
F1 @ IoU 0,3 theo lớp, Qwen **4B** (gợi ý ĐIỂM / gợi ý BOX): welded box 0,54 / 0,49 · point 0,79 / 0,52 · mask 0,54 / 0,25; deposit point 0,16 / 0,22; spaced point 0,04 / 0,15; broken point 0,24 / 0,25; bent / long scratch / crushed ≤ 0,11. **6 / 7 lớp F1 ≤ 0,25** → Stage 1 chỉ dùng được cho **welded (điểm)**. Chi tiết: [EXP-011 README](../../../../experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/README.md) §4.

## 4. Mốc checkpoint Auto_Label — 44 khung sạch (EXP-009, V0)
Box F1 **0,64** (P 0,72 · R 0,58, không xét lớp) · point **0,56** · mask / OBB 0,35 (4 đơn vị — mô tả) · cờ `MASK_DISAGREE` bắt 14 / 16 mask kém · 0 báo nhầm trên 8 khung không lỗi. Tái lập production 0,4947 vs 0,4962. Chi tiết: [EXP-009 README](../../../../experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/README.md) §4.

## 5. Stage 2 v1 (EXP-010) — *chờ kết quả*
- Train-val (không phải gold, V0 log `rfdetr` epoch 15): box F1 gộp 0,59 / 0,55 / 0,57 (3 seed); welded 0,83–0,91 · deposit 0,60–0,75 · broken 0,55–0,62 · spaced 0,48–0,55 · crushed 0,34–0,43 · long scratch 14 box / bent 5 box (quá ít). Mask2Former seed 0 epoch 8: IoU mask train-val 0,494.
- *(điền)* gold 289: box F1 có xét lớp (cổng) · không xét lớp · point · mask / OBB theo lớp · 3 seed (trung vị + khoảng).
- *(điền)* 44 khung sạch: so mốc Auto_Label (cùng thước không xét lớp).

## 6. Ô 16 — giữ model? (FID-007 §3.5, `keep_o16.py`, gold v2) — *chờ*
Mốc Stage 1 đóng băng = nguồn có box tốt nhất theo lớp trong 4 nguồn (Qwen box 2B / 4B · SAM 3 gợi ý box 2B / 4B), ghi "chọn trên decision gold". Selftest đường ống (ứng viên giả = Qwen 4B): INCONCLUSIVE, Δ gộp −0,004 (KTC −0,019 … +0,005) — đúng vì ứng viên ≈ mốc.
*(điền)* KEPT / REJECTED / INCONCLUSIVE theo seed; trạng thái theo lớp.

## 7. Đề xuất bật nháp theo lớp (bước 1c) — *chờ*
Chỉ đề xuất; bật thật cần đo thời gian sửa trong CVAT (FID-006 §3.4, T11).

## 8. Giới hạn
TRAIN v3 = nhãn chuyên gia (trần, chưa qua người sửa) · gold đã đọc nhiều lần cho Stage 1 (sổ `usage.jsonl`) · mốc Stage 1 chọn trên gold · 1 dataset (3 cáp Hydro), không phải LineVue.

| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-16 | **SUPERSEDED — thay bằng [LVL-RPT-011](../LVL-RPT-011_20261014_TONG_HOP_THU_NGHIEM_HYDRO/README.md)** (Andy #430 "RPT-009 SUPERSEDED"): RPT-011 đã gộp Stage 1 (EXP-002 / 004 / 011) · mốc Auto_Label (EXP-009) · Stage 2 (EXP-010) trên cùng gold; số chi tiết EXP-010 ở báo cáo riêng EXP-010 v1.2 (CA-015: tránh 2 báo cáo cùng nội dung) |
| v0.1 | 2026-10-13 | Bản khung (Andy #391, bước 1b): §1–§4 điền V0 (EXP-009 / 011), §5–§7 chờ EXP-010 + ô 16 |
