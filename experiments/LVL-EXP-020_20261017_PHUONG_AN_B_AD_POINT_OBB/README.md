# LVL-EXP-020 — Phương án B bước B2 + B3: model học từ dữ liệu khách tìm lỗi → điểm cấp ảnh + point + OBB (LineVue)
ID: LVL-EXP-020 | Version: v1.1 | Status: SUPERSEDED | Date: 2026-10-17
Truy vết: SRS-P1-002 · SRS-CS-005 · SRS §5b D-06 / D-08 / D-09 · [LVL-RPT-014 §5.1 Phương án B](../../docs/records/reports/LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/README.md) · Andy tin #619 / #629 / #631 · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md) · mốc so [EXP-017](../LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) / [EXP-018](../LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/README.md)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-020 -- python experiments/LVL-EXP-020_20261017_PHUONG_AN_B_AD_POINT_OBB/exp020.py` | Phần nặng: `runs/LVL-EXP-020/` (ngoài git)
> **SUPERSEDED — thay bằng [LVL-EXP-021](../LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/README.md)** (Andy tin #634: Stage 0 chỉ Qwen + SAM 3). Chưa chạy thật — chỉ thử khô `--limit 5` (mã 0). `exp020.py` còn dùng: EXP-021 gọi lại hàm chấm / vùng.
> Mã EXP-019 đã dành cho P1h (Hydro giấu lớp, RPT-014 §4) → Phương án B dùng **EXP-020** (AIMS §4: không dùng lại số đã cấp).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Thay **bên tìm lỗi**: thay vì Qwen (EXP-017 / 018), dùng model **học từ ảnh của chính khách** — đo nhận ra ảnh lỗi tốt hơn Qwen không, và cho **point + OBB** chỗ nghi lỗi |
| Chỉ số | AIMS §13.1 **E10 — cấp ảnh có điểm**: **AUROC** (chính) + AP + P / R / F1 tại ngưỡng + TP / FN / FP / TN + KTC 95 % bootstrap theo nhóm; báo riêng các lượt có **cả hai nhãn**. Vị trí: LineVue **chưa có gold** → point + OBB chỉ để Andy xem |
| Đầu vào | Bộ sạch LineVue v1, phép chia v4: học trên `train_fit` (586 tốt / 697 lỗi), chấm `train_dev` (139 tốt / 157 lỗi) |
| Đầu ra | Mỗi ảnh: điểm kNN, điểm probe, tối đa 3 vùng — **point** (đỉnh vùng) + **OBB** (`geometry.mask_obb`) + điểm vùng |
| Độ chính xác | (điền khi DONE) |
| Ổn chưa | (điền khi DONE) |
| So với model nào | EXP-017 Qwen point (Youden 0,27, không có AUROC) · EXP-018 (Phương án A) · B2 vs B3 |
| Cải thiện | (điền khi DONE) |

## 1. Mục tiêu
Kiểm giả thuyết Phương án B (RPT-014 §5.1): nhãn `anomaly` / `good` của khách là tín hiệu mạnh hơn prompt; model học "cáp bình thường" của chính khách tìm lỗi tốt hơn Qwen zero-shot, và cho vị trí (point + OBB) để đưa SAM 3 / Qwen đặt tên ở bước sau (B4 / B5).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Nhánh | Cách | Dùng nhãn nào để học |
|---|---|---|
| **B2 kNN** (kiểu PatchCore / AnomalyDINO) | đặc trưng ô DINOv2-small (ảnh 896 × 504 → lưới 64 × 36 ô); bộ nhớ = 10 % ô ngẫu nhiên của ảnh `good` `train_fit`; điểm ô = 1 − cos tới ô gần nhất; điểm ảnh = trung bình 1 % ô cao nhất | chỉ ảnh `good` |
| **B3 probe** | hồi quy logistic trên đặc trưng ảnh (CLS + trung bình ô), học `anomaly` / `good` của `train_fit` | cả hai nhãn |
| **Point + OBB** | heatmap ô kNN → phóng về 1920 × 1080 → làm mờ σ 6 px → vùng > ngưỡng (phân vị 99,5 điểm ô trên ảnh tốt `train_dev`) → ≥ 400 px → tối đa 3 vùng: point = đỉnh, OBB = hình chữ nhật xoay nhỏ nhất | — |

| Tiêu chí | Chỉ số (E10) | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 hợp lệ | — | mọi ảnh `train_fit` + `train_dev` trích đặc trưng xong; VRAM đỉnh ≤ 6 GB | ảnh |
| C1 cấp ảnh | **AUROC** (chính) · AP · P / R / F1 tại ngưỡng Youden — **lạc quan** (chọn trên chính `train_dev`) + **số chéo** (chọn ngưỡng trên một nửa nhóm, chấm nửa kia) · KTC nhóm · AUROC riêng lượt có cả hai nhãn | không có ngưỡng đạt — phép so với Qwen (EXP-017 Youden 0,27) | ảnh / nhóm |
| C2 vị trí | số vùng / ảnh (lỗi vs tốt) · ảnh ghép point + OBB + heatmap, ghi tên tệp gốc | mô tả (không có gold vị trí LineVue) | vùng |
- **Rủi ro kiểm trong EXP:** (1) B3 có thể học **"lượt"** thay vì "lỗi" (5 lượt chỉ có ảnh lỗi) → báo AUROC riêng các lượt có cả hai nhãn + theo lượt; (2) B2 có thể chấm cao ảnh của lượt không có ảnh tốt trong bộ nhớ (cảnh lạ) → cùng cách kiểm; (3) **chưa crop cáp** (B1 hoãn — chưa có công cụ crop cáp chạy sẵn) → nền có thể gây vùng sai, xem trên ảnh ghép.
- Không mở `hold` / đề thi. Kết quả theo nhãn khách, chưa diễn giải nghiệp vụ.
- DINOv2-small (`facebook/dinov2-small`): **Apache-2.0** theo model card công khai (V2 — trong cache máy không có tệp LICENSE); có sẵn trong HF cache, không tải thêm. Dùng thử nghiệm nội bộ.

## 3. Cách chạy
`config.yaml` (tham số), `exp020.py` (trích đặc trưng → kNN + probe → chấm → vùng point + OBB → `results/drafts_train_dev_knn.jsonl`). Đặc trưng lưu `runs/LVL-EXP-020/feat_*.npz`. Ước GPU (V3): ~10–20 phút. Chạy **sau** EXP-018 (GPU 6 GB dùng chung).

## 4. Kết quả
(điền khi chạy xong)

## 5. Kết luận
(điền khi chạy xong)

## 6. Đánh giá, bài học
(điền khi chạy xong)

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-17 | **SUPERSEDED** bởi EXP-021 (Andy tin #634) — không chạy thật |
| v1.0 | 2026-10-17 | **APPROVED** — Andy tin #631 "viết ngay phương án b và cho chạy ngay sau đó. lưu ý là point và obb": B2 kNN + B3 probe trên DINOv2-small, đầu ra point + OBB; B1 crop cáp hoãn (ghi rủi ro) |
