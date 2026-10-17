# LVL-EXP-023 — B2c: crop dây cáp + tô màu ngoài mask (xám / xanh lá tương phản) + chuẩn hoá sáng
ID: LVL-EXP-023 | Version: v1.1 | Status: DONE | Date: 2026-10-17
Truy vết: SRS-P1-002 · SRS-CS-005 · SRS §5b D-09 · [Andy #677–#683](../../docs/records/source/20261017_andy_phuong_an_b_qwen_sam3.md) · [LVL-EXP-022](../LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/README.md) (B2a / B2b, bộ cáp S0) · [LVL-RPT-015 sơ đồ mã](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-023 -- python experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/make_variants.py` → `exp023.py --variant crop_gray | crop_green | crop_green_clahe` | Phần nặng: `data/clean/LineVue_v1_cable/crop_*/` + `runs/LVL-EXP-023/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Crop (B2a) chỉ đúng **vị trí** vết trên cáp nhưng chấm ảnh kém hơn thay nền (B2b, 0,61 vs 0,71). Thử bỏ 2 nguồn nhiễu của crop: **mẩu nền thật ở mép** (tô màu) và **bóng robot** (chuẩn hoá sáng); và **màu nền tương phản** với kim loại (Andy #682) |
| Phương án / biến thể | **Phương án B — biến thể B2c** (crop + tô màu ngoài mask): **B2c-1** xám · **B2c-2** xanh lá · **B2c-3** xanh lá + CLAHE |
| Chỉ số | AIMS E10 cấp ảnh có điểm: **AUROC** chính + AP + P / R / F1 tại ngưỡng (lạc quan + chéo) + KTC nhóm; so B2a / B2b bằng **bootstrap ghép cặp** theo nhóm. Vị trí: ảnh ghép top-1 / top-3 (xem bằng mắt) |
| Đầu vào | Bộ cáp EXP-022 (mask + khung crop + xoay); ảnh nguồn gốc; bộ nhớ = ảnh tốt `train_fit` (bỏ ảnh cờ), chấm `train_dev` 296 ảnh |
| Đầu ra | 3 bộ PNG mới + `variants_b2c_map.csv` (sha256); điểm / heatmap / vùng / tên mỗi nhánh |
| Độ chính xác | `train_dev` 296 ảnh: **B2c-1 xám AUROC 0,65** (KTC 0,55–0,73), J chéo 0,23 · **B2c-2 xanh lá 0,63** (0,55–0,71), J chéo −0,05 · **B2c-3 xanh lá + CLAHE 0,61** (0,53–0,67), J chéo 0,07 · mốc B2a 0,61 · **B2b 0,71** |
| Ổn chưa | **Không nhánh nào vượt B2b.** B2c-1 nhỉnh hơn B2a (+0,04, KTC −0,04–0,12 — chưa chắc); **xanh lá không hơn xám** (−0,02); **CLAHE không giúp điểm ảnh** (−0,02) dù bớt ô đỏ rơi vào bóng robot; xuất hiện **ô nóng ở viền** cáp / nền màu. Giả thuyết "nền tương phản cao giúp nhận dạng" (Andy #682) **chưa được số ủng hộ** |
| So với model nào | EXP-022 B2a (0,61) · B2b (0,71) · A1 (Youden 0,27) |
| Cải thiện | Giữ **B2b để chấm ảnh**; vị trí: crop (B2a / B2c-1) khoanh vết lớn; bỏ ô sát viền mask khi lấy vùng; hướng tiếp theo nên là **cắt ô nhỏ hơn** hoặc **thước đo vị trí** (Andy khoanh) thay vì đổi màu nền |

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Nhánh | Crop + xoay (như B2a) | Ngoài mask | Chuẩn hoá sáng | Trả lời câu hỏi |
|---|---|---|---|---|
| B2c-1 `crop_gray` | có | xám (128, 128, 128) | không | bỏ mẩu nền thật ở mép crop có giúp không (vs B2a) |
| B2c-2 `crop_green` | có | **xanh lá (0, 160, 60)** — gần phông Hydro | không | màu tương phản có hơn xám không (vs B2c-1) |
| B2c-3 `crop_green_clahe` | có | xanh lá | **CLAHE** kênh L (Lab), clip 2,0, lưới 8 × 8 — tính trên ROI rồi tô xanh | chuẩn hoá sáng có giảm nhầm bóng robot không (vs B2c-2) |
- Diện tích ngoài mask trong crop (V0, 296 ảnh `train_dev`): trung vị **12,6 %** (B2b: 84,2 %).
- S1 / S2: **giống hệt EXP-021 / 022** (`exp023.py` = bản sao `exp022.py`, chỉ đổi biến thể + đường dẫn).
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | 3 bộ đủ ảnh; S1 xong 3 nhánh; VRAM ≤ 6 GB | — | ảnh |
| C1 cấp ảnh | AUROC + KTC; chênh so B2a / B2b bằng bootstrap ghép cặp (KTC 95 %) | không có ngưỡng đạt — phép so | ảnh / nhóm |
| C2 vị trí | ảnh ghép top-1 / top-3 (24 lỗi + 8 tốt, cùng ảnh EXP-022 Hình 4) | mô tả | ô |
- Không mở `hold` / đề thi. Dữ liệu gốc + bộ cáp EXP-022 không sửa (thêm thư mục con mới).

## 3. Cách chạy
`make_variants.py` (CPU) → `exp023.py --variant …` × 3 (thử khô `--limit 3` trước mỗi nhánh). Ước (V3): tạo ảnh ~5 phút; S1 ~5 phút / nhánh.

## 4. Kết quả (V0 — `results/*/metrics_train_dev.json`, `results/compare_bootstrap.json`; log `runs/LVL-EXP-023/stdout_*.log`; theo nhãn khách, số **dev**)
**Tạo ảnh:** 882 ảnh × 3 bộ (`data/clean/LineVue_v1_cable/crop_gray | crop_green | crop_green_clahe/`, PNG không nén mất, `variants_b2c_map.csv` sha256). Bộ nhớ mỗi nhánh 21.933 ô (584 ảnh tốt, bỏ 2 ảnh cờ).

### 4.1 Cấp ảnh (E10 có điểm), `train_dev` 296 ảnh (157 lỗi / 139 tốt)
| Nhánh | **AUROC** (KTC nhóm) | AP | Lượt có 2 nhãn | Ngưỡng Youden (lạc quan) P / R, FPR, J | J chéo | Ảnh có vùng lỗi / tốt | Qwen đặt tên |
|---|---|---|---|---|---|---|---|
| B2a crop (EXP-022) | 0,61 (0,52–0,69) | 0,62 | 0,61 | 0,68 / 0,45, 0,24, 0,21 | 0,15 | 7 / 4 | normal |
| **B2b thay nền (EXP-022)** | **0,71 (0,59–0,83)** | **0,73** | **0,72** | 0,72 / 0,69, 0,30, 0,39 | **0,36** | 41 / 14 | normal |
| **B2c-1** crop + xám | 0,65 (0,55–0,73) | 0,68 | 0,63 | 0,66 / 0,54, 0,31, 0,23 | 0,23 | 5 / 1 | normal |
| **B2c-2** crop + xanh lá | 0,63 (0,55–0,71) | 0,64 | 0,64 | 0,62 / 0,82, 0,58, 0,24 | −0,05 | 6 / 1 | normal |
| **B2c-3** crop + xanh lá + CLAHE | 0,61 (0,53–0,67) | 0,63 | 0,62 | 0,60 / 0,84, 0,63, 0,21 | 0,07 | 4 / 2 | normal |

### 4.2 So ghép cặp (bootstrap 2.000 lần theo nhóm khung, seed 0)
| So sánh | Chênh AUROC TB | KTC 95 % | Tỉ lệ > 0 |
|---|---|---|---|
| B2c-1 xám − B2a crop | +0,042 | −0,039 – 0,116 | 0,85 |
| B2c-2 xanh − B2c-1 xám | −0,023 | −0,105 – 0,060 | 0,29 |
| B2c-3 CLAHE − B2c-2 xanh | −0,020 | −0,090 – 0,049 | 0,29 |
| B2c-1 xám − B2b thay nền | −0,066 | −0,199 – 0,064 | 0,18 |
| B2c-2 xanh − B2b thay nền | −0,089 | −0,190 – 0,011 | 0,04 |
| B2c-3 CLAHE − B2b thay nền | −0,108 | −0,225 – 0,014 | 0,04 |

![Hình 1 — ROC 5 nhánh: B2b vẫn cao nhất](figs/fig1_roc_5_nhanh.png)

### 4.3 Vị trí — ảnh ghép top-1 / top-3 (cùng 32 ảnh như EXP-022 Hình 4; đánh giá bằng mắt — V3)
![Hình 2 — B2c-1 crop + xám](figs/fig2_review_crop_gray.png)

![Hình 3 — B2c-3 crop + xanh lá + CLAHE](figs/fig2_review_crop_green_clahe.png)
- Cả hai vẫn **trúng lỗi lớn** như B2a (insp_04 f76905 vùng xước — nay trúng ở **top-1**; insp_47 f27008 mảng đen; insp_40 f9106 băng đen).
- **CLAHE bớt ô đỏ rơi vào bóng robot** (insp_47 f27011, f30269 — ô đỏ dời khỏi bóng) nhưng không đổi được điểm ảnh.
- **Nhiễu mới ở viền** cáp / nền màu: ô đỏ / vàng sát mép trên / dưới (insp_47 f30308, insp_29 f11917, insp_47 f30317) — ô Qwen vắt qua ranh giới cáp + màu nền thì "lạ".

## 5. Kết luận
**Đổi màu nền và chuẩn hoá sáng trên crop KHÔNG cải thiện chấm ảnh:** B2c-1 xám 0,65 · xanh lá 0,63 · xanh lá + CLAHE 0,61 — đều dưới **B2b thay nền 0,71** (xanh / CLAHE thấp hơn B2b ở 96 % bootstrap). Màu tương phản (xanh lá) **không hơn** xám; CLAHE **không hơn** không CLAHE. Vị trí trên crop vẫn khoanh được lỗi lớn, CLAHE bớt nhầm bóng nhưng thêm nhiễu viền. C0 ĐẠT (882 × 3 ảnh; 3 nhánh xong; VRAM ≤ 4,5 GB).

## 6. Đánh giá, bài học
- Giả thuyết Andy #682 ("nền tương phản cao giúp nhận dạng") — **số chưa ủng hộ** ở cấp ảnh; ý kiến trao đổi, không đổi quyết định nào.
- Khác biệt B2b ↔ crop không nằm ở màu nền mà nhiều khả năng ở **khung hình** (B2b giữ khung 1920 × 1080 → lưới 42 × 23; crop → ~34 × 11 ô) và **bối cảnh** quanh cáp (V3).
- **Ô vắt qua viền mask** gây nóng giả → khi lấy vùng (point / OBB) nên bỏ ô sát viền.
- Hướng có lợi hơn: **cắt dải cáp thành nhiều đoạn, phóng to** (nhiều ô hơn trên cáp) hoặc **thước đo vị trí** (Andy khoanh ~30 ảnh) để chọn cách theo vị trí, không chỉ theo AUROC.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-17 | **DONE** — B2c-1 0,65 · B2c-2 0,63 · B2c-3 0,61 (< B2b 0,71); bootstrap ghép cặp (`compare.py`); 3 hình (`fig_exp023.py`); Word `report_v1.1.docx` |
| v1.0 | 2026-10-17 | **APPROVED** — Andy tin #683 "ok" (đề xuất #682: B2c-1 xám / B2c-2 xanh lá / B2c-3 xanh lá + chuẩn hoá sáng) |
