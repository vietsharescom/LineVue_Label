# LVL-EXP-022 — Bộ LineVue chỉ dây cáp (crop + thay nền) bằng Qwen + SAM 3, rồi chạy lại Phương án B
ID: LVL-EXP-022 | Version: v1.5 | Status: DONE | Date: 2026-10-17
Truy vết: SRS-CS-007 · SRS §5b D-06 / D-08 / D-09 (vùng kiểm tra = chỉ dây cáp, [Andy #536](../../docs/records/source/20261017_andy_vung_kiem_tra.md)) · [Andy #634 / #656–#663](../../docs/records/source/20261017_andy_phuong_an_b_qwen_sam3.md) · [LVL-RPT-015 §7](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) (vì sao + phương án C0–C6) · [LVL-EXP-021 §4.3](../LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/README.md) · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-022 -- python scripts/linevue_cable_mask.py --qa20` → (Andy xem) → `... linevue_cable_mask.py` → S1 trên 2 bộ | Phần nặng: `data/clean/LineVue_v1_cable/` + `runs/LVL-EXP-022/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | EXP-021 cho thấy "mắt" Qwen + kNN đo **độ lạ của cảnh** (rừng, người, robot) chứ không đo lỗi cáp (AUROC 0,48). Tạo **bộ mới chỉ dây cáp** (dữ liệu gốc giữ nguyên) rồi chạy lại để đo khi nền bị bỏ |
| Phương án / biến thể | **Phương án B — bước S0** (tách cáp) **+ biến thể B2a** (dải cáp crop) **và B2b** (thay nền xám) · [RPT-015 sơ đồ mã](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) |
| Chỉ số | Bước dữ liệu: tỉ lệ ảnh có box / mask hợp lệ, cờ mask < 1 % / > 40 %, kiểm 20 ảnh bằng mắt. Bước S1: AIMS E10 cấp ảnh có điểm — **AUROC** (chính) + AP + P / R / F1 tại ngưỡng + KTC nhóm; riêng lượt có cả hai nhãn |
| Đầu vào | 586 ảnh tốt `train_fit` + 296 ảnh `train_dev` (phép chia v4); nguồn chất lượng cao nhất (JPEG gốc khách; `old_defect_folder` = PNG gốc `data/raw`) |
| Đầu ra | `data/clean/LineVue_v1_cable/{crop, bgfill, mask}/*.png` + `cable_map_*.csv` + `boxes_qwen.json`; sau đó điểm / heatmap / vùng như EXP-021 cho 2 bộ |
| Độ chính xác | S0: **882 / 882** ảnh có mask cáp (3 cờ iou < 0,9). S1 `train_dev` 296 ảnh: **B2b thay nền AUROC 0,71** (KTC 0,59–0,83), AP 0,73, lượt có 2 nhãn 0,72; ngưỡng Youden: P 0,72 / R 0,69 / F1 0,70, FPR 0,30, **J 0,39** (số chéo J 0,36) · **B2a crop AUROC 0,61** (0,52–0,69), J 0,21 (chéo 0,15) · mốc B1 (cả ảnh) 0,48 |
| Ổn chưa | **Tách cáp (S0) cải thiện rõ:** B2b AUROC 0,48 → **0,71**, J (chéo) 0,36 **> A1 Qwen hỏi bằng chữ 0,27** — lần đầu một cách chỉ Qwen + SAM 3 vượt mốc A1. Chưa đủ dùng (báo nhầm 30 % ảnh tốt ở R 0,69). Heatmap: dải sáng trên vết lỗi cáp (insp_19 f65227) nhưng **vùng point / OBB vẫn rơi vào nền xám**; **Qwen đặt tên "normal" 100 %** (55 / 55 vùng) |
| So với model nào | EXP-021 (cả ảnh) AUROC 0,48 · EXP-017 point Youden 0,27 |
| Cải thiện | (1) **lấy vùng chỉ trong mask cáp** (point / OBB đang rơi vào nền); (2) B2a crop kém hơn B2b — kiểm cách crop (tỉ lệ, số ô); (3) S2 đặt tên cần crop sát vết + prompt khác (Qwen gọi mọi vùng "normal"); (4) S3 SAM 3 vùng lỗi sau khi (1) xong |

## 1. Mục tiêu
Chỉ so **ô trên cáp với ô cáp của ảnh tốt** để "mắt" Qwen đo lỗi cáp, không đo cảnh (RPT-015 §7.1). Chỉ dùng Qwen + SAM 3 (Andy #634).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Bước | Làm gì (RPT-015 §7.2) |
|---|---|
| D0 nguồn | `new_inspection` / `old_video`: JPEG gốc (bộ sạch hardlink, giống từng byte) · `old_defect_folder`: **PNG gốc** `data/raw/LineVue data` (bộ sạch đã đổi JPEG q95 — không dùng) |
| D1 tìm cáp | Qwen3-VL 2B (fp16, `max_pixels` 1.016.064, `do_sample = false`): *"Locate the power cable (the thick braided metal wire) in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "cable"}]."* — lấy box **cao nhất**; lưu `boxes_qwen.json` |
| D2 mask | SAM 3 (`Sam3TrackerModel`, `D:/Auto_Label/models/sam3`, fp16) nhận box → 1 mask; nới **12 px** (giữ mép cáp) |
| D3a crop | khung bao mask + lề 16 px; nếu cao > rộng → **xoay đúng 90°** (`np.rot90`, không nội suy); **giữ độ phân giải gốc** |
| D3b thay nền | ảnh nguyên khung, pixel ngoài mask nới = **xám (128, 128, 128)** |
| D4 lưu | **PNG không nén mất** (crop, bgfill, mask 8 bit); đường dẫn giữ như gốc, đuôi `.png` |
| D5 sổ | `cable_map_*.csv`: nguồn + sha256, box Qwen, điểm SAM 3, diện tích mask, khung crop, xoay, sha256 tệp mới, cờ (`no_box` / `empty_mask` / `mask_lt_1pct` / `mask_gt_40pct`) |
| D6 kiểm | **20 ảnh** đa dạng (rải theo lượt × nhãn + ảnh ống thép insp_14 f81744) → ảnh ghép `figs/qa20_cable_mask.png` → **Andy xem trước khi chạy đủ** |
| S1 | Phương án B như EXP-021 (code `exp021.py`: Qwen vision encoder + kNN 10 % ô ảnh tốt `train_fit` + điểm ảnh top 1 %) trên **bộ crop** và **bộ thay nền**, mỗi bộ một lượt; chấm `train_dev` |

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 dữ liệu hợp lệ | ảnh có mask hợp lệ / tổng | báo số thật; ảnh cờ ghi rõ, không bỏ lặng lẽ | ảnh |
| C1 kiểm mắt | 20 ảnh: mask đúng dây cáp | Andy duyệt | ảnh |
| C2 cấp ảnh (E10) | **AUROC** chính · AP · P / R / F1 tại ngưỡng (lạc quan + chéo) · KTC nhóm · lượt có 2 nhãn | không có ngưỡng đạt — so EXP-021 0,48 / EXP-017 0,27 | ảnh / nhóm |
- Không sửa `data/raw`, `data/clean/LineVue_v1`. Không mở `hold` / đề thi. Licence: Qwen3-VL Apache-2.0; SAM 3 cổng licence `sam3` (Andy #172) — thử nghiệm nội bộ.

### 2.1 Kết quả kiểm 20 ảnh (D6) + luật bổ sung chốt TRƯỚC khi chạy đủ (v1.1)
![Kiểm 20 ảnh — đỏ = box Qwen, xanh = viền mask SAM 3 | crop xoay ngang | thay nền xám](figs/qa20_cable_mask.png)
- **19 / 20 đúng dây cáp** (SAM 3 iou 0,96–0,99; mask 7–25 % ảnh; thanh kẹp / đất / cỏ / rừng tô xám). `old_video_1` mask 7,7 % — đúng (cáp xa, nhỏ). Ảnh `old_defect_folder` đọc từ **PNG gốc** (`source_kind = raw_png`).
- **1 / 20 sai:** `val_normal_new_inspection_14_unspecified_f00081744_000404` (ống thép — ngoài phạm vi D-09): Qwen khoanh dải đất cạnh ống, SAM 3 iou **0,70**, mask 7,0 %.
- **⚠ CA-021:** ảnh ống thép f81744 thuộc **đề thi** (`test`, `inspection_14`) — đưa vào 20 ảnh kiểm là sai luật "không mở đề thi". Chỉ dùng kiểm mask, **không chấm, không vào bộ nhớ**; tệp phái sinh giữ chờ Andy cho xoá. 19 ảnh còn lại thuộc `train_fit` good / `train_dev`.
- **Luật bổ sung (chốt trước khi chạy đủ):** cờ `sam3_iou_lt_0.9`; ảnh có **bất kỳ cờ** → **không vào bộ nhớ ảnh tốt** (tránh nhiễm "bình thường" bằng mask sai) và **báo riêng** khi chấm `train_dev` (chấm cả có / không có ảnh cờ).

## 3. Cách chạy
`scripts/linevue_cable_mask.py` (bước D, có `--qa20`); bước S1 `exp022.py --variant crop | bgfill` (cùng tham số S1 / S2 với EXP-021 — đọc `EXP-021/config.yaml`; point / OBB quy về toạ độ ảnh gốc; SAM 3 đã dùng ở bước D, không chạy lại ở S1). Ước (V3): D trên 882 ảnh ~30–45 phút (Qwen ~1–2 s + SAM 3 ~1 s / ảnh); S1 ~6 phút / bộ.

## 4. Kết quả (V0 — `data/clean/LineVue_v1_cable/cable_map_full.csv`, `results/{crop,bgfill}/metrics_train_dev.json`, log `runs/LVL-EXP-022/stdout_20261017T2*.log`; theo nhãn khách)
### 4.1 S0 — bộ chỉ dây cáp
| Mục | Kết quả |
|---|---|
| Ảnh có mask | **882 / 882** (586 tốt `train_fit` + 296 `train_dev`) |
| Mask / ảnh | trung vị 15,9 % (7,6–25,3 %) |
| Cờ | `sam3_iou_lt_0.9`: 3 ảnh, đều `old_video_1` (cáp xa; iou 0,84–0,87) → 2 ảnh `train_fit` **không vào bộ nhớ**, 1 ảnh `train_dev` báo riêng |
| Dung lượng | 681 MB (PNG không nén mất) |
| Kiểm 20 ảnh | 19 / 20 đúng (§2.1); ảnh sai = ống thép f81744 (đề thi — CA-021) |

### 4.2 S1 — cấp ảnh (E10 có điểm), `train_dev` 296 ảnh (157 lỗi / 139 tốt)
| Biến thể | Bộ nhớ (ô / ảnh) | **AUROC** (KTC nhóm) | AP | Lượt có 2 nhãn | Ngưỡng Youden (lạc quan): TP / FN / FP / TN → P / R / F1, FPR, J | Số chéo J |
|---|---|---|---|---|---|---|
| B1 cả ảnh (EXP-021, mốc) | 56.842 / 586 | 0,48 (0,39–0,58) | 0,51 | 0,51 | 149 / 8 / 119 / 20 → 0,56 / 0,95 / 0,70, 0,86, 0,09 | 0,07 |
| **B2a crop** | 21.933 / 584 | **0,61** (0,52–0,69) | 0,62 | 0,61 | 71 / 86 / 34 / 105 → 0,68 / 0,45 / 0,54, 0,24, 0,21 | 0,15 |
| **B2b thay nền** | 56.648 / 584 | **0,71** (0,59–0,83) | 0,73 | 0,72 | 108 / 49 / 42 / 97 → **0,72 / 0,69 / 0,70**, 0,30, **0,39** | **0,36** |
- Bỏ ảnh cờ (1 ảnh `train_dev`): B2a 0,61 · B2b 0,72 — không đổi kết luận.
- AUROC theo lượt (B2b): insp 04 0,76 · insp 05 0,51 · insp 19 0,85 · insp 29 0,63 · insp 40 1,00 (1 ảnh lỗi — quá ít).
- So **A1** (EXP-017, Qwen hỏi bằng chữ, 2B point): J 0,27 (P 0,67 / R 0,61) → B2b J chéo 0,36 cao hơn.

![Hình 1 — ROC: B1 cả ảnh (0,48) · B2a crop (0,61) · B2b thay nền (0,71) · điểm A1 Qwen hỏi bằng chữ](figs/fig1_roc_b1_b2a_b2b.png)

### 4.3 Vùng (point + OBB) và tên (S2)
| Biến thể | Ảnh có vùng: lỗi / tốt | Qwen đặt tên |
|---|---|---|
| B2a crop | 7 / 4 | "normal" 11 / 11 |
| B2b thay nền | **41 / 14** | "normal" 55 / 55 |
- Heatmap B2b (Hình 2): ảnh lỗi điểm cao nhất insp_19 f65227 (sợi cáp bung) có **dải ô sáng dọc trên cáp** đúng chỗ lỗi; nhưng **ô nền xám cũng sáng lấm tấm** và các vùng point / OBB phần lớn **rơi vào nền xám** → Qwen gọi "normal" (đúng với vùng đó).

![Hình 2 — B2b thay nền: ảnh | heatmap | phủ + vùng — dải sáng trên vết lỗi cáp nhưng vùng rơi vào nền xám](figs/fig2_heat_bgfill.png)

![Hình 3 — B2a crop: ảnh dải cáp xoay ngang | heatmap | phủ + vùng](figs/fig2_heat_crop.png)

### 4.4 Phân tích thăm dò (KHÔNG chốt trước — chỉ để định hướng)
- Tính điểm ảnh **chỉ trên ô nằm trong mask cáp** (≥ 50 % ô phủ mask, ~157 ô / ảnh, top 5 %) từ heatmap B2b đã lưu: **AUROC 0,67** (lượt có 2 nhãn 0,66) — **thấp hơn** 0,71 khi tính cả ảnh thay nền. Giả thuyết (V3): "mắt" Qwen chú ý toàn ảnh nên ô xám cạnh cáp cũng mang thông tin về cáp → không phải chỉ là nhiễu. Cần thí nghiệm chốt trước nếu muốn dùng.

### 4.5 Lỗi được tìm thế nào — ảnh ghép B2a top-1 / top-3 ô (thăm dò, Andy tin #678; đánh giá bằng mắt của Claude — V3, chưa có gold vị trí)
![Hình 4 — B2a: ô đỏ = ô khác ảnh tốt nhất, ô vàng = top-2 / 3; 24 ảnh lỗi (12 điểm cao nhất + 12 ngẫu nhiên) + 8 ảnh tốt](figs/fig4_detect_review_crop.png)

| Nhóm | Quan sát | Ví dụ |
|---|---|---|
| Trúng vết lỗi rõ | lỗi **lớn, tương phản** (sợi bung trắng, mảng đen, băng quấn) → ô đỏ / vàng rơi đúng vết | insp_19 f65257 · insp_47 f27008 · insp_19 f65224 · insp_04 f76905 (top-2) · insp_40 f9106 (top-2) |
| Báo nhầm do bóng râm | bóng robot hình bán nguyệt (lượt 47) làm ô sáng | insp_47 f27011, f30269 |
| Lỗi nhỏ / mờ | 12 ảnh lỗi ngẫu nhiên: ô đỏ phần lớn không ở vết thấy rõ | hàng 4–6 |
| Ảnh tốt điểm cao | khác miền ảnh (`old_video`) · ảnh `good` có vết xước thật (nhiễu nhãn) | old_video_1 f37440 · insp_29 f15172 |
- **Andy khoanh vết thật (tin #690 / #691)** — viền xanh = vết lỗi Andy thấy; ô đỏ / vàng = top-1 / top-3 của B2a:

![Hình 5 — Andy khoanh vết lỗi thật (xanh) trên ảnh ghép B2a](<figs/Screenshot 2026-10-17 192329.png>)

| Ảnh (Andy khoanh) | Ô đỏ / vàng so với vết khoanh (V0, nhìn ảnh) | Heatmap đầy đủ trên vết (V0) |
|---|---|---|
| insp_19 f65257 (vệt trắng dài + vết dài mờ dưới trái) | vàng sát mấy vết "cc" nhỏ; **vệt trắng dài và vết dưới trái không có ô** | vệt trắng **tím** (điểm thấp) — giống phản quang trên cáp tốt |
| insp_47 f27011 (vết dài mờ giữa cáp) | đỏ / vàng **ngoài** vùng khoanh | — |
| insp_04 f76905 (vùng xước) | **2 vàng trong vùng khoanh**, đỏ ở mép dưới ngoài | cụm cam / vàng phủ đúng vùng xước |
| insp_47 f27008 (mảng đen lớn) | đỏ + vàng **sát mép trái** vùng khoanh | trong mảng đen chỉ cam vừa; ô vàng nhất bên trái chỗ sạch |
| insp_19 f65224 (2 mảng đen) | vàng / đỏ **sát mép dưới** vùng khoanh | ô cam rải dọc vết, không ô nổi hẳn |
- Đọc (V3): top-1 / top-3 hay rơi **cạnh** vết thay vì giữa vết; vết dạng **vệt sáng / mảng tối** ít "lạ" vì bộ nhớ ảnh tốt có phản quang, bóng, ố màu, xước (nhãn `good` không sạch). Hướng sửa: làm sạch bộ nhớ (bỏ ô ảnh tốt quá giống ô ảnh lỗi `train_fit`) · gom vùng (làm mượt heatmap) thay vì ô lẻ · Andy khoanh ~30 ảnh → chấm tỉ lệ trúng.
- Đếm thô 12 ảnh lỗi điểm cao nhất: ~5 trúng vết rõ · 2–3 trúng bóng râm · còn lại không rõ (V3).
- Hướng cải thiện (chờ Andy): chuẩn hoá ánh sáng trên dải cáp · bộ nhớ theo miền (`old_video` riêng) · cắt ô nhỏ hơn · Andy khoanh vết thật ~30 ảnh để chấm top-1 / top-3 trúng / trượt.

## 5. Kết luận
**Tách cáp (S0) bằng Qwen + SAM 3 là bước tạo khác biệt lớn nhất tới giờ:** cùng "mắt" Qwen + kNN, AUROC từ **0,48 (cả ảnh) → 0,71 (thay nền)**; Youden chéo 0,36 — **vượt Qwen hỏi bằng chữ (A1, 0,27)**, lần đầu trong hướng chỉ Qwen + SAM 3. **Thay nền (B2b) tốt hơn crop (B2a)**. Chưa đủ dùng cho Stage 0 (báo nhầm 30 % ảnh tốt khi bắt 69 % ảnh lỗi); **vị trí** (point / OBB) và **tên** chưa dùng được (vùng rơi vào nền xám, Qwen gọi "normal" mọi vùng). C0 ĐẠT (882 / 882; VRAM ≤ 4,5 GB).

## 6. Đánh giá, bài học
- Andy #668 ("tách cáp chắc chắn sẽ tốt hơn") — **số ủng hộ**: +0,23 AUROC (B2b). Vẫn là trao đổi (#669), quyết đưa S0 vào FID-011 là việc của Andy.
- **B2a < B2b**: crop xoay ngang cho ít ô hơn (lưới ~34 × 11 vs 42 × 23) và mất bối cảnh hai bên; giả thuyết, chưa kiểm.
- **Vùng phải giới hạn trong mask cáp**: điểm ảnh dùng cả ảnh vẫn tốt hơn (§4.4), nhưng **vị trí** point / OBB phải nằm trên cáp → lấy vùng chỉ trong mask (sửa bước vùng, không đổi điểm ảnh).
- **S2 đặt tên chưa dùng được**: crop quanh vùng nền → Qwen "normal" đúng; cần vùng trên cáp trước.
- Kỹ thuật: tạo bộ cáp ~13 phút Qwen + ~8 phút SAM 3 cho 882 ảnh; S1 ~5 phút / biến thể.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.5 | 2026-10-17 | Sửa nhỏ sau DONE (Andy tin #690 / #691): §4.5 thêm **Hình 5 Andy khoanh vết thật** (`figs/Screenshot 2026-10-17 192329.png`, Andy lưu) + bảng so ô top-1 / top-3 với vết khoanh + heatmap trên vết; Word `report_v1.5.docx`; không đổi số |
| v1.4 | 2026-10-17 | Sửa nhỏ sau DONE (Andy tin #678): §4.5 ảnh ghép "lỗi được tìm thế nào" B2a top-1 / top-3 (`fig_detect_review.py`) + đánh giá bằng mắt (thăm dò); Word `report_v1.4.docx`; không đổi số |
| v1.3 | 2026-10-17 | **DONE** — S0 882 / 882; S1 B2a AUROC 0,61 · **B2b 0,71** (J chéo 0,36 > A1 0,27); vùng rơi vào nền xám, Qwen "normal" 100 %; phân tích thăm dò ô-chỉ-trên-cáp 0,67; 3 hình (`fig_exp022.py`) + Word `report_v1.3.docx` |
| v1.2 | 2026-10-17 | Sửa nhỏ (Andy tin #666): dòng §0 "Phương án / biến thể" theo sơ đồ mã RPT-015; không đổi số / kết luận |
| v1.1 | 2026-10-17 | Kiểm 20 ảnh xong (19 / 20 đúng; ống thép f81744 sai) → cờ `sam3_iou_lt_0.9` + luật ảnh cờ không vào bộ nhớ, báo riêng (§2.1) — chốt trước khi chạy đủ |
| v1.0 | 2026-10-17 | **APPROVED** — Andy tin #658 "data gốc giữ nguyên, chỉ tạo copy bộ mới và xử lý trên đó" + #662 (lưu chất lượng tốt nhất) + #663 "ok làm đi": bước D0–D6 theo RPT-015 §7.2, S1 trên crop + thay nền |
