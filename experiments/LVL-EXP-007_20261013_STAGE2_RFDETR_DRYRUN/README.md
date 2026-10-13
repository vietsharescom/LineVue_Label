# LVL-EXP-007 — FID-007 bước 0–1: kiểm licence checkpoint + thử khô train RF-DETR (box) / RF-DETR-Seg NANO trên vài chục khung TRAIN v3
ID: LVL-EXP-007 | Version: v0.1 | Status: DRAFT | Date: 2026-10-13
Truy vết: SRS-ST2-001 / 002 (SL2-2a *"Train model v1 — On all verified labels"*, SL2-2b *"boxes and masks"*) · **LVL-FID-007 v1.0 §3.7 bước 0–1** + §3.2 (hai nhánh box / mask) · PA-015 (pretrain chỉ trọng số công khai) · Andy #339 (soạn đêm nay, không chạy)
Owner: Andy Phan | Author: Claude | Chạy: **chưa** — cần Andy duyệt **cổng 2** (checkpoint / licence + cho tải) và **cổng 3** (README này → APPROVED)

> **Bản nháp để Andy duyệt sáng 2026-10-13.** Chưa tải trọng số, chưa viết adapter `train_rfdetr.py`, chưa chạy GPU. Model train trên hydro_sim **chỉ dùng nội bộ** (Hydro CC BY-NC-SA 4.0, LVL-DS-001).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | (0) chốt checkpoint nào được dùng (licence đúng bản) · (1) kiểm adapter + định dạng + VRAM / thời gian trên RTX 2060 trước khi train full (FID-007 bước 2) |
| Chỉ số | Bước 1 là **kiểm kỹ thuật**: chạy hết không lỗi, VRAM đỉnh, s / epoch, COCO đọc đúng box / mask, khung chỉ-có-box **không** vào nhánh mask, lưu / khôi phục checkpoint. Không đo chất lượng |
| Đầu vào | ~40 khung TRAIN v3: 20 đủ mask + 10 chỉ-có-box + 10 sạch (rút theo lỗi vật lý, seed 0) — không gold, không TEST |
| Đầu ra | 2 checkpoint thử (box NANO, Seg NANO) + hồ sơ model (FID-007 §3.3) trong `projects/hydro_sim/models/` (ngoài git) |
| Độ chính xác | Không đo ở bước này |
| Ổn chưa | (sau khi chạy) |
| So với model nào | — |
| Cải thiện | Sau bước 1: README bước 2 (train full TRAIN v3, nhánh box + nhánh mask) |

## 1. Bước 0 — licence checkpoint (đọc nguồn chính 2026-10-13, V1)
| Checkpoint | Licence (nguồn) | Dùng ở FID-007? |
|---|---|---|
| RF-DETR **Detection** Nano / Small / Medium / Large | **Apache 2.0** — README chính thức `github.com/roboflow/rf-detr` mục License (đọc 2026-10-13) | ✅ đề xuất (nhánh box) |
| RF-DETR **Segmentation** Nano / Small / Medium / Large | **Apache 2.0** — cùng nguồn | ✅ đề xuất (nhánh mask) |
| RF-DETR Detection XL / 2XL, Atto / Femto / Pico (gói `rfdetr_plus`) | **PML 1.0** — cùng nguồn | ❌ không dùng (chưa cài, licence khác) |
| RF-DETR Segmentation XL / 2XL | README ghi Apache 2.0 (khác bản Detection XL) | ❌ không cần (6 GB) |
| Mask2Former `facebook/mask2former-swin-tiny-coco-instance` | Hugging Face hiển thị **"License: other"**, model card **không có điều khoản** (đọc 2026-10-13) | ❌ **chưa dùng** — không đủ căn cứ; xét lại nếu có điều khoản rõ |
| Code `rfdetr` 1.8.3 (đã cài) | Apache-2.0 — `rfdetr-1.8.3.dist-info/licenses/LICENSE` (V0) | ✅ |

**Còn phải làm trước khi tải (cổng 2):**
- README trên GitHub là **bản hiện tại**, có thể mới hơn 1.8.3 → khi tải, ghi URL tải thật trong `rfdetr/assets/model_weights.py` của bản 1.8.3 (vd `storage.googleapis.com/rfdetr/…`), sha256 tệp, và lưu bản licence (README mục License + `LICENSE`) vào `projects/hydro_sim/models/pretrain/` kèm sha256 → khối `pretrain:` theo khuôn `model_licences.sam3`.
- Trọng số COCO / Objects365 dùng để pretrain checkpoint: chưa tra điều khoản dữ liệu gốc — ghi "chưa kiểm" trong khối `pretrain`.
- **Dung lượng tải chưa biết** → kiểm kích thước trước khi tải; > 1 GB → hỏi Andy.

## 2. Bước 1 — thử khô (kế hoạch, chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Cổng | Khối `pretrain` qua `stage2.check_pretrain` (sha trọng số + licence); manifest qua `stage2.build_manifest` (kiểm rò, `mask_status`); adapter chỉ nhận manifest đã kiểm (T13) |
| C1 | Chạy được | Box NANO + Seg NANO, 2 epoch mỗi model, mã thoát 0, 0 OOM; VRAM đỉnh ≤ 5,5 GB (ghi 3 loại như EXP-003 T4) |
| C2 | Định dạng | Ảnh / box / mask đọc đúng (đếm khớp manifest); khung chỉ-có-box **không** có trong tập nhánh mask (kiểm khi chạy với `rfdetr` 1.8.3 — xác nhận điều đã đọc ở `coco.py` 170–172, `criterion.py` 442–543) |
| C3 | Lưu / khôi phục | Lưu checkpoint → nạp lại → dự đoán trên 2 khung trùng lần trước (hoặc ghi rõ lệch do GPU) |

Cần viết trước khi chạy: `src/lvl/train_rfdetr.py` (adapter: manifest → COCO tạm trong `cache/`, gọi `rfdetr`, trả `weights_relpath`, `conf_threshold`, `mask_match_iou`) + test không GPU (định dạng COCO xuất ra). Ước GPU: vài phút (chưa đo).

## 3–7
(điền sau khi duyệt / chạy)

| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-13 | Bản nháp đêm (Andy #339): bước 0 licence đọc nguồn chính (RF-DETR Seg / Detection N–L Apache 2.0; Mask2Former "License: other" → chưa dùng) + kế hoạch bước 1. **Chờ Andy duyệt cổng 2 + 3** |
