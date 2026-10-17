# LVL-EXP-024 — Phương án B: làm sạch bộ nhớ ảnh tốt (bỏ ô hiếm) + gom vùng (làm mượt heatmap, bỏ viền mask)
ID: LVL-EXP-024 | Version: v1.1 | Status: DONE | Date: 2026-10-17
Truy vết: SRS-P1-002 · SRS-CS-005 · SRS §5b D-09 · Andy tin #690–#692 · [LVL-EXP-022](../LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/README.md) §4.5 (Andy khoanh vết thật) · [LVL-EXP-023](../LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/README.md) · [LVL-RPT-015 sơ đồ mã](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-024 -- python experiments/LVL-EXP-024_20261017_LAM_SACH_BO_NHO_GOM_VUNG/exp024.py --variant bgfill` (rồi `crop`) | Phần nặng: `runs/LVL-EXP-024/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Andy khoanh vết thật (EXP-022 §4.5): ô top-1 / top-3 hay rơi **cạnh** vết; vệt sáng / mảng tối ít "lạ". Giả thuyết: **bộ nhớ "ảnh tốt" lẫn ô giống lỗi** (xước, ố, bẩn, phản quang trong ảnh `good`) + chọn **ô lẻ** thay vì vùng. Thử sửa cả hai |
| Phương án / biến thể | Phương án B — B2b (thay nền) và B2a (crop) + **làm sạch bộ nhớ** + **gom vùng** |
| Chỉ số | E10 cấp ảnh có điểm: **AUROC** + AP + P / R / F1 + KTC nhóm theo r = 0 / 2 / 5 / 10 % (r = 0 = tái lập EXP-022). Vị trí: ảnh ghép vùng (xem bằng mắt; chưa có gold vị trí — chờ Andy khoanh ~30 ảnh) |
| Đầu vào | Bộ cáp EXP-022 (`bgfill`, `crop`); bộ nhớ = ảnh tốt `train_fit` (bỏ ảnh cờ); chấm `train_dev` 296 ảnh |
| Độ chính xác | Làm sạch bộ nhớ **không giúp**: bgfill r 0 / 2 / 5 / 10 % = **0,715** / 0,702 / 0,694 / 0,705; crop 0,607 / 0,596 / 0,605 / 0,602 (r 0 tái lập đúng EXP-022). **Gom vùng cải thiện vị trí rõ** (V3, nhìn ảnh): trên 5 ảnh Andy khoanh, vùng đỏ (tổng điểm lớn nhất) **phủ đúng vết 3 / 5 + một phần 1 / 5** (ô lẻ EXP-022: top-1 0 / 5) |
| Ổn chưa | Cấp ảnh giữ B2b 0,71 (r 0). Vị trí: **gom vùng + bỏ viền mask = cách lấy vùng nên dùng**; vẫn báo vùng trên ảnh tốt (72 / 139 ảnh tốt có vùng — có ảnh `good` mang vết thật) |
| So với model nào | EXP-022 B2b 0,71 · B2a 0,61 |
| Cải thiện | Giữ r = 0; dùng gom vùng cho point / OBB; cần **thước đo vị trí** (Andy khoanh ~30 ảnh) để có số; rồi S3 SAM 3 trên vùng gom; validation `hold` |

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Bước | Cách |
|---|---|
| Làm sạch bộ nhớ | Mỗi ô bộ nhớ: **độ hiếm** = 1 − cos tới ô giống nhất của **ảnh tốt khác** (bỏ ô cùng ảnh). Bỏ **r %** ô hiếm nhất, r ∈ {0, 2, 5, 10}. Lý do (V3): ô vết xước / ố / bẩn lẫn trong ảnh `good` thì hiếm trong cả bộ ảnh tốt; ô cáp bình thường thì có nhiều ô giống ở ảnh tốt khác. **Không dùng ảnh lỗi** để lọc (ảnh lỗi phần lớn diện tích vẫn là cáp bình thường → sẽ xoá nhầm) — sửa so với đề xuất #690, ý tưởng kiểu SoftPatch (V2) |
| Gom vùng | Heatmap → làm mượt Gauss σ = 1 ô → bỏ ô ngoài / sát viền mask cáp (xói mòn 1 ô; nhiễu viền EXP-023) → vùng liên thông > ngưỡng (phân vị 99 ô đã làm mượt của ảnh tốt `train_dev`) → ≤ 3 vùng xếp theo **tổng điểm**; point = đỉnh vùng, OBB = `geometry.mask_obb` |
| S2 đặt tên | **Không chạy** (EXP-021 / 022 / 023: Qwen "normal" 100 %) |
| Tiêu chí | Chỉ số | Ngưỡng |
|---|---|---|
| C0 | chạy xong 2 biến thể × 4 mức r; VRAM ≤ 6 GB | — |
| C1 | AUROC + KTC theo r; r = 0 phải ≈ EXP-022 (kiểm tái lập) | phép so |
| C2 | ảnh ghép vùng (cùng 32 ảnh EXP-022 Hình 4) — vùng nằm **trong** vết Andy khoanh nhiều hơn ô lẻ? | mô tả (V3) |
- Chọn r tốt nhất **trên `train_dev`** để gom vùng → lạc quan, ghi rõ. Không mở `hold` / đề thi.

## 3. Cách chạy
`exp024.py --variant bgfill` rồi `--variant crop` (thử khô `--limit 3` trước). Ước (V3): ~7 phút / biến thể.

## 4. Kết quả (V0 — `results/{bgfill,crop}/metrics_train_dev.json`; log `runs/LVL-EXP-024/stdout_*.log`; số **dev**)
### 4.1 Làm sạch bộ nhớ — AUROC theo r (`train_dev` 296 ảnh)
| r (% ô hiếm bỏ) | bgfill: ô giữ · **AUROC** (KTC) · J chéo | crop: ô giữ · **AUROC** (KTC) · J chéo |
|---|---|---|
| **0** (= EXP-022) | 56.648 · **0,715** (0,59–0,83) · 0,36 | 21.933 · **0,607** (0,52–0,69) · 0,15 |
| 2 | 55.516 · 0,702 (0,58–0,82) · 0,32 | 21.494 · 0,596 (0,51–0,68) · 0,07 |
| 5 | 53.845 · 0,694 (0,57–0,81) · 0,34 | 20.845 · 0,605 (0,52–0,69) · 0,12 |
| 10 | 51.027 · 0,705 (0,58–0,82) · 0,31 | 19.745 · 0,602 (0,52–0,68) · 0,14 |
- Độ hiếm ô bộ nhớ: bgfill trung vị 0,033 (p95 0,128); crop 0,065 (p95 0,159). r tốt nhất trên `train_dev` = **0** cả hai biến thể.

![Hình 1 — AUROC theo r: bỏ ô hiếm không cải thiện](figs/fig1_auroc_theo_r.png)

### 4.2 Gom vùng (r = 0) — ảnh ghép cùng 32 ảnh EXP-022 Hình 4 (đánh giá bằng mắt — V3)
![Hình 2 — B2a crop: vùng gom (đỏ = tổng điểm lớn nhất)](figs/fig2_vung_crop.png)

![Hình 3 — B2b thay nền: vùng gom](figs/fig2_vung_bgfill.png)
| Ảnh Andy khoanh (EXP-022 Hình 5) | Ô lẻ top-1 (EXP-022) | **Vùng đỏ gom (EXP-024, crop)** |
|---|---|---|
| insp_04 f76905 (xước) | ngoài vết | **phủ đúng vùng xước** |
| insp_47 f27008 (mảng đen) | sát mép | **phủ đúng mảng đen** |
| insp_19 f65224 (2 mảng đen) | sát mép | **phủ đúng 2 mảng** |
| insp_19 f65257 (vệt trắng + vết dài) | ngoài | phủ **một phần** (vết "cc"; vệt trắng dài ngoài vùng) |
| insp_47 f27011 (vết dài mờ) | ngoài | **trượt** (vùng nhỏ ngoài vết) |
- Thêm: băng đen insp_40 f9106 được vùng đỏ phủ trọn. Ảnh có vùng: lỗi 114 / 157 · tốt 68 / 139 (crop); lỗi 120 / 157 · tốt 72 / 139 (bgfill) — ảnh tốt vẫn có vùng (vd insp_29 f15172 có vết xước thật — nhiễu nhãn).

## 5. Kết luận
**Làm sạch bộ nhớ (bỏ ô hiếm của ảnh tốt) không cải thiện chấm ảnh** (r 0 tốt nhất cả hai biến thể) → giả thuyết "bộ nhớ lẫn ô giống lỗi" chưa được ủng hộ ở mức ô hiếm. **Gom vùng (làm mượt + bỏ viền mask + xếp theo tổng điểm) cải thiện vị trí rõ**: vùng đỏ phủ đúng vết 3 / 5 + một phần 1 / 5 ảnh Andy khoanh, so với 0 / 5 khi lấy ô lẻ. C0 ĐẠT (2 biến thể × 4 mức r; VRAM ≤ 4,5 GB).

## 6. Đánh giá, bài học
- Đánh giá vị trí mới dựa **5 ảnh Andy khoanh** — cần thước đo ~30 ảnh để có số.
- Vết trắng dài / mờ (f65257, f27011) vẫn khó: giống phản quang trên cáp tốt.
- Cấu hình nên dùng cho bước tìm: **B2b chấm ảnh (0,71) + gom vùng trên crop cho point / OBB**; tiếp theo S3 SAM 3 trên vùng gom.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-17 | **DONE** — làm sạch bộ nhớ không giúp (r 0 tốt nhất); gom vùng phủ đúng vết 3 / 5 + 1 phần (V3); 3 hình (`fig_exp024.py`); Word `report_v1.1.docx` |
| v1.0 | 2026-10-17 | **APPROVED** — Andy tin #692 "ok" (đề xuất #690 / #691: làm sạch bộ nhớ + gom vùng); cách lọc bộ nhớ sửa thành "bỏ ô hiếm trong ảnh tốt" (không dùng ảnh lỗi — lý do §2) |
