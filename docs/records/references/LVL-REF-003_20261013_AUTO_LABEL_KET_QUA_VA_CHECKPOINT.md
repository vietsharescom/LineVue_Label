# LVL-REF-003 — Tham chiếu Auto_Label: kết quả tốt nhất (CAL-RPT-018) + 4 checkpoint production + khung gold sạch
ID: LVL-REF-003 | Version: v1.1 | Status: DONE | Date: 2026-10-13
Nguồn (chỉ đọc, không chép tệp sang LVL): `D:\Auto_Label\docs\deliverables\CAL-RPT-018_20261007_TEST_RESULTS_20261006_v1.0.docx` (chữ + bảng + 13 hình) · `D:\Auto_Label\config\production_lock.json` (khoá 2026-10-08) · CAL-RES-024 v1.0 · CAL-RES-030 v0.2 · CAL-FID-211 v0.2 §9–§10 · CAL-FID-205 · CLAIM_REGISTER CLM-182, 189, 276, 334–338 | Độ tin cậy: V1 (tài liệu gốc Auto_Label) · V0 phần kiểm bằng lệnh (sha256, tập train đọc từ checkpoint, khung sạch) | Thẻ: Andy #356 / #358 / #359 / #360 / #363 · quyết định 33, 34

## 1. Vì sao có thẻ này
Andy #358 chọn CAL-RPT-018 làm **nguồn kỹ thuật** (quyết định 33): LVL lấy cách làm + số đo + hướng đã loại từ Auto_Label; **yêu cầu** vẫn chỉ từ `docs/records/source/`. Áp dụng ở [LVL-FID-007](../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) v1.1 §3.2b (A1–A9). Thẻ này là chỗ duy nhất LVL ghi đường dẫn + hash vào Auto_Label, để mọi EXP trích cùng một nguồn.

## 2. Kết quả tốt nhất (val Auto_Label 579 khung / 101 mask chuyên gia / 441 box; test không đọc)
| Thành phần | Số | Nguồn |
|---|---|---|
| Box RF-DETR Small `expA` (1 lớp `defect`, 15 epoch, 1 giờ 43) | F1 80,6 → **83,05** khi chấm bằng đáp án đúng góc xoay; test đọc 1 lần (28/09) F1 68,2; train lại nhãn M2 3 seed 82,28 ± 0,38 (không thay) | CAL-RES-030 §1, CLM-338 |
| Mask Mask2Former Swin-T `run_B_e20` (433 khung đủ mask, 20 epoch, 86 phút, tốt nhất epoch 12) + ghép **G1** | IoU 0,537, lỗi dài TB / trung vị 0,476 / 0,614; G0 cũ 0,506 / 0,424; đầu cuối qua Orchestrator kỳ vọng **0,4962** (75 / 101) | CAL-RPT-018 #4, `production_lock.json` `expected_val` |
| Cờ RF-DETR-Seg Small A (433 khung, 20 epoch, 63 phút) | dùng một mình 0,414; công tắc cờ bắt 20 / 24 mask kém | CLM-182, CAL-RPT-018 #12 |
| SAM 2 tiny | dùng một mình 0,447; dự phòng + click CVAT | CAL-RES-024 §2 |
| Hướng đã loại | SAM làm mịn (4 lần âm tính), gộp model, cắt / phóng ảnh, ROI ×2, box từ mask, 213-D, SRL, lan truyền khung kề | CAL-RPT-018 §2–§10, CAL-RES-024 §8–§12e |
| **Point** | **Auto_Label không có point** — "điểm" ở CAL-FID-205 = điểm tin cậy | CAL-FID-205 §1 (V0 đọc) |

## 3. 4 checkpoint production (sha256 kiểm lại V0 2026-10-13 — khớp `production_lock.json`)
| Tên | Đường dẫn (gốc `D:\Auto_Label`) | sha256 | Tập train (đọc từ checkpoint, V0) | Licence |
|---|---|---|---|---|
| rfdetr-small-hydro | `experiments/rfdetr_cableinspect_expA/checkpoint_best_total.pth` | `df4ef674…8dccc` | `data/raw/_cable_rfdetr_work_A/train` 2.514 khung; valid 579 | Apache-2.0 |
| mask2former-hydro | `experiments/mask2former_swin_tiny_A_run_B_e20/best` (thư mục) | `3129cc9f…76a3` (`dir_sha256` kiểu Auto_Label; riêng `model.safetensors` = `9a3cba25…e177`) | `data/raw/_cable_rfdetr_seg_work/train` 433 khung (⊂ train box) | HF "other" → **chỉ nội bộ hydro_sim** (FID-007 Q15 = A, Andy #364; `model_licences.mask2former`) |
| rfdetr-seg-hydro | `experiments/rfdetr_seg_small_A/checkpoint_best_total.pth` | `292c9851…aebe` | như Mask2Former | Apache-2.0 |
| sam2 | `models/sam2-hiera-tiny/sam2_hiera_tiny.pt` | `65b50056…1125` | zero-shot | Apache-2.0 |
| **rfdetr-small-m2** (v1.1, ngoài production_lock) | `experiments/exp081_m2/small_s0/checkpoint_best_total.pth` | `21a50114…fa7f` | `data/raw/_cable_rfdetr_work_A2_m2/train` — **cùng 2.514 khung train + 579 valid với expA** (V0), nhãn **M2 đúng góc xoay**; F1 82,59 (CLM-338) | Apache-2.0 |

**Rà soát #372 (V0):** cả 4 checkpoint fine-tune đều **1 lớp `defect`** (RF-DETR đầu lớp 2, Mask2Former `num_labels` 1); **expA train trên nhãn trước sửa CA-112** — 109 / 171 box xoay trong train lệch M2 (IoU < 0,9) → LVL dùng `rfdetr-small-m2` làm box chính (EXP-009 v1.1), expA chỉ để tái lập production. Ảnh gold 289 + val 579 **trùng byte** với ảnh Auto_Label, 1920 × 1080.

Cả các checkpoint fine-tune trên Hydro → theo PA-015 **không** làm khởi tạo cho model giao khách. Hằng số production (ngưỡng RF-DETR 0,3, Mask2Former input 1024 × 576, `match_mode = pixels`, `min_px = 1`, NMS 0,5…) ở `production_lock.json` `code_constants`.

## 4. Khung gold v1 LVL sạch đối với các checkpoint trên (V0, #363)
Loại khung gold khi: nằm trong train (197) · đơn vị lỗi nằm trong train (175) · nằm trong valid 579 (20) · đơn vị trong valid (15) · cách khung train / valid ≤ 5 khung cùng video (19) · gần trùng DINOv2 ≥ 0,99 với khung train / valid (23; tệp `data/processed/manifest/near_duplicate_pairs.json`). Một khung có thể nhiều lý do.
- **Sạch chặt: 44 khung** (gốc test v0.2): 38 có lỗi + 6 không lỗi; **7 lỗi vật lý / 5 lớp** (bent 2 · broken 2 · spaced 2 · deposit 1 · long scratch 1); **0 crushed, 0 welded**.
- **Có điều kiện: 8 khung không lỗi** gốc excluded, cách train 6–42 khung — gần trùng **không kiểm được** (embedding Auto_Label thiếu 915 khung đệm, CLM-337).
- 47 / 52 khung từ cáp C03 → chỉ là **mốc tham khảo**, không kết luận theo lớp.
- Danh sách khung + lý do: tạo lại bằng script của LVL-EXP-009 (khi viết), không dựa vào bảng tay.

## 5. Giới hạn
Số Auto_Label đo trên val Auto_Label, khác gold LVL và khác bộ chấm (Auto_Label: khớp theo mask, sót = 0; LVL: box F1 có xét lớp) → không so thẳng. Licence Mask2Former chưa giải (Auto_Label TP-019 mở). Thẻ không thay đổi khi Auto_Label đổi khoá — đổi `production_lock.json` → kiểm lại sha + viết v1.1.

## 6. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-13 | Andy #374: thêm checkpoint `rfdetr-small-m2` (EXP-081 small_s0) + kết quả rà soát #372 (1 lớp, nhãn xoay expA, frame trùng byte) |
| v1.0 | 2026-10-13 | Bản đầu (Andy #360) |
