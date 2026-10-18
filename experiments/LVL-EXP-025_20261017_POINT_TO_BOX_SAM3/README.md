# LVL-EXP-025 — Point Qwen / vùng gom → box → SAM 3: kiểm "chỉ mask" (A0), chọn cách đổi point sang box trên gold Hydro (H), pipeline LineVue tới SAM 3 (L)
ID: LVL-EXP-025 | Version: v0.1 | Status: DRAFT | Date: 2026-10-17
Truy vết: Andy tin #697 / #699 ý 4 ([nguồn](../../docs/records/source/20261017_andy_review_pipeline_ke_hoach.md)) · [LVL-FID-011](../../docs/features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) v3.1 APPROVED §4 bước E ("vị trí trên gold Hydro cho công cụ thắng · crop quanh cáp") · FID-004 (SAM 3, OBB từ mask) · SRS-CS-005 / 006 / 007 · QĐ 35 (box + point) · RPT-011 Key finding (SAM 3 box > point) · [LVL-RPT-015](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) v0.9 §9.3
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-025 -- python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part {a0,h,l}` (viết sau khi duyệt; thử khô `--limit 3` trước) | Phần nặng: `runs/LVL-EXP-025/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | (A0) số B2b 0,71 có phải do **hình mask cáp** không · (H) Qwen tìm tốt bằng **point**, SAM 3 vẽ tốt từ **box** → đổi point sang box thế nào cho mask tốt nhất · (L) chạy pipeline LineVue tới SAM 3 với cách thắng |
| Chỉ số | E10: A0 cấp ảnh **AUROC** · H mask **mIoU + Dice** (chính), box suy từ mask P / R / F1 @ IoU 0,5 (+ 0,3), point trong mask gold, OBB IoU xoay (phụ) · L tỉ lệ vết Andy khoanh được mask phủ / point trúng (mô tả, ≤ 30 ảnh) |
| Đầu vào | A0: `data/clean/LineVue_v1_cable/mask/` (882 ảnh) · H: điểm Qwen 2B / 4B **đã lưu** `runs/LVL-EXP-014/point/pred_qwen3vl_{2b,4b}.jsonl` (không gọi lại Qwen) + gold hydro_sim v1 289 khung, DEV20 · L: B2b + gom vùng (EXP-024) và Qwen point trên ảnh crop cáp |
| Đầu ra | mask → box + point + OBB suy từ mask (FID-004) |
| Độ chính xác | — (chưa chạy) |
| Ổn chưa | — |
| So với | G0 = point thẳng vào SAM 3 (EXP-011); Qwen box → SAM 3 (EXP-003 tầng b) |
| Cải thiện | — |

## 1. Mục tiêu
1. **A0:** chấm B2b khi ảnh vào "mắt" Qwen **chỉ còn mask** (cáp tô một màu xám 160, nền xám 128 — không còn chi tiết cáp). AUROC ≈ 0,5 → 0,71 đến từ chi tiết cáp; AUROC cao → một phần do hình / vị trí mask (theo lượt).
2. **H:** trên gold Hydro, cách nào biến **point Qwen** thành gợi ý SAM 3 cho mask tốt nhất (G0–G4).
3. **L:** chạy LineVue S0 → S1 → point → box (cách thắng H) → SAM 3 → mask → point + OBB; xem bằng ảnh + chấm trên ảnh Andy khoanh.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Phần | Biến thể | Mô tả |
|---|---|---|
| A0 | — | như EXP-022 B2b (cùng bộ nhớ 586 ảnh tốt `train_fit`, cùng chấm `train_dev` 296), chỉ đổi ảnh vào |
| H | **G0** | 1 point → SAM 3 (luật chọn mask FID-004 hiện hành, = EXP-011) |
| H | **G1** | box vuông tâm point, cạnh s ∈ {5, 10, 20} % cạnh ngắn ảnh → SAM 3 |
| H | **G2** | point + box G1 cùng lúc |
| H | **G3** | point dương + 2 point âm cách point ± d dọc trục cáp (d ∈ {1, 2} × s) |
| H | **G4** | point → SAM 3 nhiều mask → mask nhỏ nhất nằm trong mask cáp → box của mask đó → SAM 3 lần 2 |
| L | P-K / P-Q | nguồn point: **P-K** đỉnh vùng gom B2b (EXP-024) · **P-Q** Qwen 2B point (prompt EXP-017 P0) trên ảnh **crop cáp** (`crop/`); box cắt theo mask cáp |

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | mọi khung / ảnh chạy xong; sha256 đầu vào ghi; VRAM đỉnh ≤ 6 GB; licence SAM 3 qua cổng `model_licences.sam3` | bắt buộc | — |
| C1 chọn cách (H) | mIoU trên **DEV20** cao nhất; KTC chênh so G0 không chứa 0 → chọn, ngang nhau → G đơn giản hơn | so sánh, không có ngưỡng "đạt" | lỗi vật lý |
| C2 báo cáo (H) | cách đã chọn + G0 chấm **một lần** trên gold v1 289 khung, theo lớp, KTC bootstrap | mô tả | lỗi vật lý |
| A0 | AUROC "chỉ mask" và chênh so 0,71 (bootstrap ghép cặp) | mô tả | ảnh |
| L | vết khoanh có mask phủ ≥ 50 % / point trong vết | mô tả (≤ 30 ảnh) | vết |

- Gold Hydro chỉ để **chọn cách**, không kết luận cho LineVue (FID-011 §3). Không mở `hold` / đề thi LineVue. Phần L chờ PA-025 (~30 ảnh khoanh); chưa có thì chỉ chạy 5 ảnh hiện có + ảnh ghép.

## 3. Cách chạy
Viết `exp025.py` + `config.yaml` sau khi Andy "ok": tái dùng `lvl.sam3_run`, `lvl.geometry` (`reference_point`, `mask_obb`), `lvl.score_mask` / FID-005 (`read_for_scoring`, ghi sổ đọc gold), EXP-022 / 024 (kNN, gom vùng). **Cần sửa code (V0, đã đọc `src/lvl/sam3_run.py`):** `Sam3TrackerSegmenter.segment` hiện chỉ nhận **1 box** hoặc **1 point dương** mỗi prompt → G0 / G1 / G4 chạy được ngay; **G2 (point + box) và G3 (point âm) cần thêm loại prompt** `"combo"` (nhiều point có nhãn 1 / 0 + box tuỳ chọn, `Sam3TrackerProcessor` `input_points` / `input_labels` / `input_boxes`) + test, không đổi hành vi box / point cũ. Thứ tự: A0 (~15 phút) → H thử khô `--limit 3` → H DEV20 → H gold → L. Ước H ~1–2 h (V3: 289 khung × 2 model × ~9 cấu hình, SAM 3 ~0,3–1 s / lượt).

## 4. Kết quả
## 5. Kết luận
## 6. Đánh giá, bài học
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-17 | Kế hoạch — Andy #699 ý 4 (point Qwen → box → SAM 3, pipeline tới SAM 3) + #696 (kiểm "chỉ mask"); chờ Andy duyệt |
