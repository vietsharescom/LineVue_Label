# LVL-EXP-028 — Phương án A3: hỏi Qwen bằng chữ trên ô cáp phóng to — điểm tin cậy yes / no, so 2 ảnh, point + tên
ID: LVL-EXP-028 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17
Truy vết: Andy tin #704–#708 ([nguồn](../../docs/records/source/20261017_andy_review_pipeline_ke_hoach.md) — "đã có kế hoạch thử nghiệm nào cho phần này? chưa có thì tạo mới") · [LVL-RPT-015](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) v0.10 §5a.3 / §5a.5 · [LVL-FID-011](../../docs/features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) v3.1 APPROVED §4 bước A (Qwen prompt) / E (crop quanh cáp, D-09) · Andy #634 (Stage 0 chỉ Qwen + SAM 3) · SRS-P1-002 / SRS-CS-005 · so với EXP-017 (A1), EXP-018 (A2), EXP-022 (B2b)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-028 -- python experiments/LVL-EXP-028_20261017_A3_QWEN_O_CAP_PHONG_TO_YESNO/exp028.py --variant {a3a,a3b,a3c}` (viết sau khi duyệt; thử khô `--limit 3`) | Phần nặng: `runs/LVL-EXP-028/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Sửa đúng 4 lý do Phương án A chưa đạt (RPT-015 §5a.3): vết < 1 token → **ô cáp phóng to**; không có điểm tin cậy → **xác suất "yes"**; không biết "bình thường" → **so 2 ảnh**; chiều theo prompt → **prompt mở, không gợi ý loại lỗi**. Qwen hỏi bằng chữ có đuổi kịp / vượt B2b (AUROC 0,71) không |
| Chỉ số | E10 cấp ảnh có điểm: **AUROC** (chính) + AP; phụ: tại ngưỡng Youden chọn trên dev P / R / F1, FPR, J chéo (2 nửa nhóm); KTC 95 % bootstrap theo nhóm · vị trí: ô điểm cao nhất trúng vết Andy khoanh (mô tả) · tên: số tên khác nhau, tên trên ảnh tốt |
| Đầu vào | `data/clean/LineVue_v1_cable/crop/` (dải cáp đã xoay ngang, độ phân giải gốc; ví dụ V0 crop 357 × 1080 → 1080 × 357) · `train_dev` 296 ảnh (157 lỗi / 139 tốt) · ảnh tham chiếu = 586 ảnh tốt `train_fit` (A3c) |
| Đầu ra | điểm ô + điểm ảnh; point + tên 1–3 từ (A3b) |
| Độ chính xác | — (chưa chạy) |
| Ổn chưa | — |
| So với | A1 Youden 0,27 (EXP-017) · A2b FPR 0,05 (EXP-018) · **B2b AUROC 0,71** (EXP-022) — cùng `train_dev` |
| Cải thiện | — |

## 1. Mục tiêu
1. Tăng số token Qwen trên cáp: cắt dải cáp thành **ô vuông cạnh = bề rộng dải** (chồng 25 %), **phóng to ×2** trước khi vào Qwen → mỗi token ≈ 16 px ảnh gốc (so với ≈ 46 px khi hỏi cả ảnh — V3, tính từ patch 16 × gộp 2 × 2; số thật đo ở B0).
   Số token trên cáp hiện có (V3, tính từ cỡ ảnh × patch 16 × gộp 2 × 2; ví dụ crop V0 357 × 1080): **B2b** cả khung 42 × 23, cáp ~8 cột → **~180 token**; **B2a** crop không phóng (lưới ~34 × 11, RPT-015 §5c) → **~370 token**; **ô ×2** (4 ô × ~22 × 22) → **~1.900 token** (~10× B2b). Lưu ý phản chứng: B2a đã có ~2× token B2b mà AUROC thấp hơn (0,61 vs 0,71) → thêm token **chưa chắc đủ**; B2d đo đúng điều này.
2. Có **điểm liên tục** từ Qwen hỏi bằng chữ (xác suất token đầu "yes" / "no") → AUROC, so thẳng với B2b.
3. Cho Qwen thấy **"bình thường" của khách** (ô cùng chỗ ở ảnh tốt gần nhất) → giảm báo nhầm do ố / phản quang.

4. **Cắt sát biên cáp (Andy #712):** bộ crop hiện tại để **2 dải lề** hai bên cáp = mask nới **12 px** + lề **16 px** (LVL-DS-002) + phần nghiêng của khung chữ nhật. Ví dụ V0 (`cable_map_full.csv`, ảnh đầu): crop rộng **357 px**, mask 16,3 % khung ≈ **313 px** / hàng (gồm nới 2 × 12) → cáp thật ≈ **289 px** (V3) → lề ≈ **34 px mỗi bên (~19 % bề rộng)**. Cắt sát → cùng cỡ ô, **thêm ~19 % token trên cáp** và bỏ dải nền.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
**Nguồn ô cáp (áp cho mọi biến thể):**
| Mã | Cách cắt | Vai trò |
|---|---|---|
| **S1 sát biên** (Andy #712) | khung = bao mask SAM 3 **gốc, không nới**, lề 0; pixel ngoài mask nằm trong khung (nêm nền do cáp nghiêng) tô xám 128; xoay 90° bằng `np.rot90` (không nội suy) | **chính** |
| S0 có lề | crop hiện tại `LineVue_v1_cable/crop/` (nới 12 px + lề 16 px) | đối chứng — cùng ô, cùng cỡ |
- Rủi ro S1 (V3): lỗi **ở mép cáp** (sợi bung, sợi tách — kiểu `broken` / `spaced` ở Hydro) có thể bị cắt; mép mask SAM 3 lệch vài px. Vì vậy giữ S0 làm đối chứng; ảnh ghép B0 cho Andy xem mép trước khi chạy.
- **V0 (đã đọc `scripts/linevue_cable_mask.py`):** bộ cũ chỉ lưu mask **đã nới** (`cv2.dilate` 12 px) và crop là **ảnh gốc nguyên khung** (dải lề là **nền thật**, không tô xám). Mask gốc không lưu → S1 chạy lại **SAM 3** từ box Qwen đã lưu (`boxes_qwen.json`, không gọi lại Qwen; ~882 ảnh, vài phút — V3), sửa script thêm tuỳ chọn `--dilate 0 --pad 0 --fill-outside` (giữ mặc định cũ).
- S1 lưu bộ mới `data/clean/LineVue_v1_cable_tight/` (PNG không nén mất, sổ sha256 như S0; không sửa bộ cũ — Andy #658), thêm mục vào LVL-DS-002.

| Biến thể | Mô tả | Prompt (nguyên văn, chốt trước) |
|---|---|---|
| **A3a** yes / no trên ô | mỗi ô 1 lượt; điểm ô = p(yes) / (p(yes) + p(no)) ở token đầu; **điểm ảnh = max ô** | *"This is a close-up of a power cable. Is there any damage, dirt, deposit or abnormal mark on the cable surface? Answer yes or no."* |
| **A3b** point + tên trên ô | như EXP-018 P2 mở, trên từng ô; ảnh "có lỗi" = ≥ 1 điểm (so A2b); điểm ảnh = số ô có điểm (thứ hạng) | P2 EXP-018 nguyên văn |
| **B2d** kNN trên ô phóng to (Andy #709 "tăng token của cable") | cùng ô ×2 như A3; "mắt" Qwen 2B + kNN, bộ nhớ = ô ×2 của 586 ảnh tốt `train_fit` (lấy mẫu 10 % như EXP-021); điểm ảnh = trung bình 1 % token cao nhất (như EXP-022) → so thẳng B2b / B2a: **chỉ đổi số token trên cáp** | — (không prompt) |
| **A3c** so 2 ảnh | ảnh 1 = ô cùng vị trí của **ảnh tốt `train_fit` gần nhất** (kNN đặc trưng "mắt" Qwen cả dải, như EXP-022) · ảnh 2 = ô cần hỏi; điểm như A3a | *"Image 1 shows a normal cable. Does image 2 show any damage, dirt, deposit or abnormal mark that is not in image 1? Answer yes or no."* |

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | mọi ảnh × ô chạy xong; tỉ lệ trả lời không phải yes / no ghi số thật (vẫn tính điểm từ logit); VRAM đỉnh ≤ 6 GB; sha256 đầu vào ghi | bắt buộc | — |
| C1 so sánh | AUROC từng biến thể, chênh so B2b / A1 bằng bootstrap ghép cặp | mô tả, không có ngưỡng "đạt" | ảnh / nhóm |
| C2 chọn | biến thể AUROC cao nhất, KTC chênh so B2b không chứa 0 → đề xuất thay / ghép (điểm A3 + B2b) | quy tắc chọn | — |

- Chỉ **2B** (4B không hơn 2B ở A1 / A2, chậm hơn); 4B chỉ chạy nếu A3 2B vượt B2b.
- Ngưỡng, cỡ ô, hệ số phóng chốt ở đây, **không dò trên `train_dev`** (đã dùng nhiều lần → lạc quan). Không mở `hold` / đề thi.
- Phụ (thăm dò, ghi rõ): ghép điểm A3a + B2b (trung bình thứ hạng) — chỉ mô tả.

## 3. Cách chạy
- **B0 (CPU):** đo cỡ crop thật của 296 ảnh (`cable_map_full.csv` cột `crop_xyxy`), số ô / ảnh, số token / ô sau phóng; ảnh ghép 3 ảnh × ô để Andy xem trước.
- **Cần thêm code (V0, đã đọc `src/lvl/vlm_run.py` — hiện chỉ sinh chữ):** hàm lấy **logit token đầu** cho "yes" / "no" (biến thể chữ hoa / có dấu cách) + nhận **2 ảnh** trong một lượt; test với ảnh giả; không đổi hàm cũ.
- Ước (V3): ~4 ô / ảnh × 296 ảnh ≈ 1.200 lượt / biến thể; A3a / A3c ~1 token ra → ~15–30 phút; A3b ~30–60 phút.

## 4. Kết quả
## 5. Kết luận
## 6. Đánh giá, bài học
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-17 | Andy #712 "cắt vào sát boundary": nguồn ô **S1 sát biên** (mask không nới, lề 0) là chính, S0 có lề làm đối chứng; ước lề hiện tại ~34 px / bên (~19 %); rủi ro lỗi mép; bộ mới `LineVue_v1_cable_tight/` |
| v0.2 | 2026-10-17 | Andy #709 "tăng token của cable": thêm **B2d** (kNN trên ô ×2) — tách tác dụng "thêm token" khỏi "hỏi bằng chữ"; số token trên cáp hiện có (V0 / V3) ở §1 |
| v0.1 | 2026-10-17 | Kế hoạch — Andy #708 "chưa có thì tạo mới" (phần hỏi Qwen bằng chữ, RPT-015 §5a.5); chờ Andy duyệt |
