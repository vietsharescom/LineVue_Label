# LVL-EXP-015 — Toàn bộ pipeline không người sửa: zero-shot Qwen → SAM 3 → train RF-DETR + Mask2Former trên nháp → chấm gold (mức sàn)
ID: LVL-EXP-015 | Version: v0.1 | Status: DRAFT | Date: 2026-10-16
Truy vết: SRS-ST1-002 · SRS-ST1-003 (SL2-1b / 1c: VLM tìm vật, SAM 3 mask) · SRS-ST2-001 · SRS-ST2-002 (SL2-2a / 2b: train model, nháp box + mask) · nguồn [20261016_andy_pipeline_san.md](../../docs/records/source/20261016_andy_pipeline_san.md) + [20261016_andy_khong_lop.md](../../docs/records/source/20261016_andy_khong_lop.md) · LVL-FID-004 (SAM 3) · LVL-FID-007 v1.3 (Stage 2, công thức EXP-010) · CA-017 · RPT-011 Bảng 6 hàng "Floor"
Owner: Andy Phan | Author: Claude | Chạy: **chưa** — chờ Andy duyệt kế hoạch + chọn biến thể (§2.1)

> **Lệch có chủ đích so với slide 2 James / SRS-ST1-004 / FID-007:** model Stage 2 ở đây train trên **nháp chưa người sửa**, không phải "nhãn đã duyệt". Mục đích là đo **mức sàn** của cả pipeline (RPT-011 Bảng 6), không đổi thiết kế sản phẩm. Kết quả chỉ nội bộ hydro_sim (Hydro CC BY-NC-SA; Mask2Former Q15 = A).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Hỏi gì | Nếu **không có người sửa**, chạy cả chuỗi Qwen → SAM 3 → train RF-DETR + Mask2Former trên nháp thì model cuối tốt đến đâu trên cùng gold? |
| Vì sao | Chưa bảng nào có kết quả chuỗi nối (CA-017). Hiện chỉ có từng đoạn: Qwen một mình (Bảng 1), James (Bảng 3), model train trên nhãn chuyên gia = **trần** (Bảng 4) |
| Đầu vào | hydro_sim **TRAIN v3**, đúng phép chia EXP-010: 2.162 khung train + 538 khung train-val. **Không** dùng nhãn chuyên gia của TRAIN; gold 289 khung chỉ để chấm |
| Đầu ra | 1 model RF-DETR (box) + 1 model Mask2Former (mask) train trên nháp; box / point / mask / OBB F1 + IoU mask đầu–cuối trên gold |
| So với | **sàn trên dưới**: Qwen một mình (EXP-014) · **trần**: EXP-010 (nhãn chuyên gia) — cùng gold, cùng chế độ chấm |
| GPU | ~6–7 giờ cho biến thể đề xuất (V3, ước từ EXP-002 / 003 / 010) |

## 1. Mục tiêu
1. Đo box F1, mask F1, IoU mask đầu–cuối của model train trên nháp zero-shot, trên gold 289 khung.
2. Đặt giữa hai mốc: Qwen một mình (cùng chế độ) và trần EXP-010 — để biết **phần train trên nháp lấy lại được bao nhiêu** so với nhãn chuyên gia, trước khi tốn công người sửa (hàng "Real" Bảng 6 = CVAT pilot).

## 2. Kế hoạch (chờ duyệt)
### 2.1 Biến thể — Andy chọn
| # | Chế độ | Gợi ý cho SAM 3 | Lý do | GPU (V3) | Claude đề xuất |
|---|---|---|---|---|---|
| **A** | **1 lớp** (hỏi 1 lần "defect on the cable") | **Qwen 2B box** | nháp 1 lớp đúng ~41 % (box) — Bảng 1; box → SAM 3 cho mask tốt hơn point (IoU 0,47 vs 0,31 — Bảng 2) | ~6–7 h / seed | **chạy trước, 1 seed** |
| B | 1 lớp | Qwen 2B point | point đúng ~66 % nhưng point → SAM 3 hay ra cả sợi cáp → mask nháp xấu | ~6–7 h | sau A nếu cần |
| C | 1 lớp | box Qwen **lọc bằng point** (giữ box có point Qwen bên trong) | ghép độ chính xác của point + mask của box; thêm 1 luật mới | ~8 h | để sau (cần luật duyệt) |
| D | **7 lớp** (hỏi 7 lần) | Qwen 2B / 4B box | nháp 7 lớp chỉ đúng 2–6 % (Bảng 3) → nhiều khả năng model hỏng; tốn Qwen ~15.000 lượt | ~14 h / seed | không đề xuất lúc này |

### 2.2 Các bước (biến thể A)
| Bước | Làm gì | Đầu ra |
|---|---|---|
| B0 | (CPU, trước) Chấm lại EXP-010 ở chế độ **1 lớp** cho point / mask / OBB + IoU đầu–cuối → có **trần** đủ cột | `results/ceiling_1class.json` |
| B1 | Qwen 2B, 1 câu / khung "defect on the cable" (khuôn EXP-014), trên 2.162 + 538 khung TRAIN | `runs/LVL-EXP-015/qwen_box.jsonl` |
| B2 | SAM 3 nhận box Qwen → mask → OBB (FID-004, luật cố định) | nháp box (từ mask) + mask + OBB |
| B3 | Xuất COCO 1 lớp "defect" từ nháp; khung không có nháp = khung sạch | `runs/LVL-EXP-015/coco/` |
| B4 | Train RF-DETR Small + Mask2Former Swin-T theo **công thức EXP-010**, từ COCO công khai; chọn checkpoint / ngưỡng trên **train-val nháp** (không nhìn nhãn chuyên gia, không nhìn gold) | checkpoint |
| B5 | Chấm trên gold 289 (FID-005): 1 lớp — box / point / mask / OBB F1, IoU mask đầu–cuối | `results/eval.json` |

### 2.3 Tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Hợp lệ: 0 khung gold / TEST trong train (kiểm hash như EXP-010); không đọc nhãn chuyên gia TRAIN ở B1–B4 | đạt |
| C1 | Chạy hết B1–B5, 0 OOM | đạt |
| C2 | Báo số **mô tả** (không ngưỡng): box / mask F1 và IoU đầu–cuối so với Qwen một mình (EXP-014) và trần (EXP-010 + B0), hiệu ghép cặp theo đơn vị + KTC 95 % | — |

## 3. Cách chạy
(viết sau khi duyệt: `config.yaml` + `exp015.py`, dùng lại `lvl.vlm_run`, `lvl.sam3_run`, `exp010` train / chấm)

## 4–7
(điền sau khi chạy)

| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-16 | Bản nháp kế hoạch (Andy #499 "ghi lại báo cáo phương án này. lập cho tôi phương án"): 4 biến thể, đề xuất A (1 lớp, Qwen 2B box → SAM 3, 1 seed); lệch có chủ đích khỏi "train trên nhãn đã duyệt" ghi rõ. **Chờ Andy duyệt** |
