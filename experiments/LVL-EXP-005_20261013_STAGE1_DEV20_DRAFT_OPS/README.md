# LVL-EXP-005 — Stage 1 bước 2a: 20 khung DEV, Qwen3-VL 2B + 4B hỏi đủ 7 lớp → SAM 3 → nháp; đo thao tác tự động so nhãn chuyên gia
ID: LVL-EXP-005 | Version: v1.0 | Status: APPROVED | Date: 2026-10-13
Truy vết: SRS-ST1-002 / 003 / 004 (SL2-1b *"VLM finds items"*, SL2-1c *"SAM 3 masks"*, SL2-1d *"People verify — Fix drafts in CVAT"*) · **LVL-FID-006 v1.2 §3.5 bước 2a** + §3.4 (định nghĩa thao tác) · E6 YES cả 7 lớp (Andy #336) · 2B + 4B (Andy #337 "ghi cả hai, pilot so") · **Andy #340 duyệt chạy GPU đêm nay ("A rồi B")**
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): `python scripts/run_exp.py LVL-EXP-005 -- python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/exp005.py` · thử khô `… exp005.py --fake` | Phần nặng: `runs/LVL-EXP-005/` + nháp `projects/hydro_sim/preds/<lớp>/sam3_exp005_<model>.jsonl` (ngoài git)

> **Suy luận, không train.** Không gold, không TEST. Qwen3-VL 2B / 4B + SAM 3 đã có tại máy (không tải). Kết quả là của dữ liệu Hydro mô phỏng.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-006 bước 2a: tạo nháp **đủ 7 lớp** trên 20 khung DEV và đếm **người sẽ phải làm bao nhiêu thao tác** nếu sửa nháp, trước khi đo thời gian thật trong CVAT (bước 2b) |
| Chỉ số | Số ADD / DELETE / EDIT-box / EDIT-mask / EDIT-lớp / ACCEPT theo lớp + nhóm IoU box ghép (< 0,3 · 0,3–0,7 · 0,7–0,9 · ≥ 0,9); thao tác / khung (trung vị); DELETE trên khung sạch |
| Đầu vào | 20 khung DEV (⊂ TRAIN v3, 15 có lỗi + 5 sạch) × 7 lớp × 2 model |
| Đầu ra | Nháp box (Qwen) + mask (SAM 3); bảng thao tác |
| Độ chính xác | (điền sau khi chạy) |
| Ổn chưa | (điền sau khi chạy) — EXP **ĐẠT** khi C0 đạt |
| So với model nào | 2B vs 4B (cùng khung, cùng luật) — chỉ mô tả |
| Cải thiện | (điền sau khi chạy) |

## 1. Mục tiêu
Bước 2a FID-006: nháp đúng cấu hình ô 3 / 4 (prompt + thang toạ độ EXP-002, SAM 3 EXP-003), hỏi **mọi lớp** trên mỗi khung (nháp DEV cũ của EXP-002 chỉ hỏi lớp có trên khung → không dùng đo, FID-006 §3.5), rồi phân loại thao tác **tự động** so nhãn chuyên gia.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Hợp lệ | 140 lượt / model có bản ghi (dùng lại lượt DEV của EXP-002 khi cùng lời gọi); SAM 3 qua cổng licence; mọi khung DEV ∈ TRAIN v3 (`exp003._dev_frames`); mã thoát 0 |
| C1 | Thao tác — **chỉ báo** | Bảng theo lớp + gộp cho 2B và 4B. Luật (FID-006 §3.4, cùng luật hai model): ghép 1-1 Hungarian **trong lớp** theo IoU box ≥ 0,3 → **ACCEPT** khi IoU box ≥ 0,9 **và** (gold không có mask hoặc IoU mask ≥ 0,9), còn lại **EDIT** (tách box / mask); nháp chưa ghép → ghép **chéo lớp** IoU ≥ 0,3 → **EDIT-lớp**; còn lại **DELETE** (nháp) / **ADD** (gold). Cặp đã ghép = EDIT, không tính DELETE + ADD. Mask nháp rỗng / hỏng = `invalid_mask` (không đạt) |

Ngưỡng 0,9 cho "đạt không cần sửa" là **định nghĩa vận hành** (FID-006 §3.4 báo cả 0,7 và 0,9), không phải chuẩn — bảng nhóm IoU báo kèm để đọc lại với ngưỡng khác.

## 3. Cách chạy
- Dữ liệu: LVL-DS-001, phép chia v3, `frames_dev20.txt` của EXP-002. Nhãn so: nhãn chuyên gia Hydro trên khung TRAIN (`hydro_gold._labels`).
- Model: `vlm_run._run_calls` (cấu hình EXP-002: prompt, `max_pixels`, `generation`); thang toạ độ `coord_check_<model>.json` (cả hai `rel1000`). SAM 3 `sam3_run.run` (cấu hình + cổng licence EXP-003), `prompt_source = vlm`.
- Thử khô 2026-10-13 (`--fake`: chỉ 19 / 140 lượt đã có, SAM giả lấp đầy box — **không phải kết quả**, `results/ops_fake.json`): đường ống chạy hết, 20 gold / 20 khung đếm đúng.

## 4. Kết quả
(điền sau khi chạy)

## 5. Kết luận
(điền sau khi chạy)

## 6. Đánh giá, bài học, giới hạn
- 20 khung DEV **đã dùng** chọn thang toạ độ (EXP-002 B4) → số mô tả, không phải đánh giá độc lập; ~15 lỗi vật lý.
- Thao tác đếm **tự động** so nhãn chuyên gia; **chưa** có thời gian người (bước 2b CVAT) — không suy ra "sửa nháp nhanh hơn".

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-13 | Kế hoạch + **APPROVED** — Andy #340 "A rồi B" (chạy GPU đêm nay); thử khô `--fake` OK |
