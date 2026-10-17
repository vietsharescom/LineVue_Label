# LVL-EXP-021 — Phương án B chỉ với model Stage 0 (Qwen3-VL + SAM 3): "mắt" Qwen + kNN ảnh tốt tìm lỗi → Qwen đặt tên → SAM 3 → point + OBB
ID: LVL-EXP-021 | Version: v1.7 | Status: DONE | Date: 2026-10-17
Truy vết: SRS-P1-002 · SRS-CS-005 / 007 · SRS §5b D-06 / D-08 / D-09 · [LVL-RPT-014 §5.1 Phương án B](../../docs/records/reports/LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/README.md) · Andy tin #631 ("point và obb") / #634 ("trong pipeline stage 0 thì qwen và sam 3. trước mắt thử theo đúng model này") — [nguồn](../../docs/records/source/20261017_andy_phuong_an_b_qwen_sam3.md) · [slide 3 James "Focus on Qwen model family"](../../docs/records/source/20261009_james_slides/) · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md) · **thay [LVL-EXP-020](../LVL-EXP-020_20261017_PHUONG_AN_B_AD_POINT_OBB/README.md)** (DINOv2 — chưa chạy thật)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-021 -- python experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/exp021.py` | Phần nặng: `runs/LVL-EXP-021/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Phương án B (RPT-014 §5.1) **chỉ dùng Qwen + SAM 3**: phần "mắt" (vision encoder) của Qwen3-VL 2B + so với ảnh `good` của khách tìm chỗ lỗi; Qwen đặt tên vùng; SAM 3 vẽ mask → **point + OBB** |
| Phương án / biến thể | **Phương án B — biến thể B1** (so với ảnh tốt trên **cả ảnh**; bước S1 tìm · S2 đặt tên · S3 SAM 3) · [RPT-015 sơ đồ mã](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) |
| Chỉ số | AIMS E10 — **cấp ảnh có điểm**: **AUROC** (chính) + AP + P / R / F1 tại ngưỡng + TP / FN / FP / TN + KTC nhóm; riêng các lượt có cả hai nhãn. Vị trí: LineVue chưa có gold → ảnh ghép Andy xem + cờ mask SAM 3 to bất thường (≥ 5 % ảnh) |
| Đầu vào | Bộ sạch LineVue v1, phép chia v4: bộ nhớ = ảnh `good` `train_fit` (586); chấm `train_dev` (157 lỗi / 139 tốt) |
| Đầu ra | Mỗi ảnh: điểm kNN; ≤ 3 vùng: point + OBB (heatmap) · tên Qwen (vùng mạnh nhất) · box → mask SAM 3 → point + OBB |
| Độ chính xác | `train_dev` 296 ảnh: **AUROC 0,48** (KTC 0,39–0,58), AP 0,51; lượt có cả hai nhãn AUROC 0,51 — **đoán mò**. Tại ngưỡng Youden (lạc quan): P 0,56 / R 0,95 / F1 0,70, FPR 0,86, J 0,09; số chéo J 0,07 |
| Ổn chưa | **KHÔNG ĐẠT (so với mốc)** — kém cả Qwen hỏi bằng chữ (EXP-017 point J 0,27). **Ảnh ghép cho thấy vì sao: vùng nóng nằm trên NỀN** (đất, bộ phận robot, ô tô), không trên cáp — chưa crop cáp (B1 hoãn) nên "khác ảnh tốt" = "nền khác". Qwen đặt tên: 24 / 24 vùng = **"normal"**; SAM 3: 34 mask, nhỏ (trung vị 0,12 % ảnh), không mask nào ≥ 5 % ảnh |
| So với model nào | EXP-017 / 018 (Qwen hỏi bằng chữ, không có điểm số) — cùng Qwen 2B, khác cách dùng |
| Cải thiện | **Tách cáp trước (S0) là bắt buộc**: Qwen box "the cable" hoặc SAM 3 → chỉ so ô **trên cáp** với ô cáp của ảnh tốt; sau đó mới đánh giá lại "mắt" Qwen. Ô Qwen ~46 px có thể vẫn thô cho vết nhỏ (cắt ô độ phân giải cao hơn quanh cáp) |

## 1. Mục tiêu
Andy tin #634: Stage 0 = Qwen + SAM 3 → thử Phương án B **bằng đúng 2 model này** trước. Câu hỏi: dùng **"mắt" của Qwen** so với ảnh tốt của khách (có điểm số) có tìm ảnh lỗi tốt hơn **hỏi Qwen bằng chữ** (EXP-017 / 018) không; và Qwen + SAM 3 cho point + OBB + tên lỗi thế nào.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Bước | Model | Làm gì |
|---|---|---|
| **S1 tìm** | Qwen3-VL 2B — chỉ vision encoder | ảnh → 1344 × 736 (như EXP-017) → 966 token gộp (lưới 42 × 23, mỗi ô ~46 px ảnh gốc), dim 2048, chuẩn hoá L2; bộ nhớ = 10 % ô ngẫu nhiên của ảnh `good` `train_fit`; điểm ô = 1 − cos tới ô gần nhất; điểm ảnh = trung bình 1 % ô cao nhất |
| **S1 vùng** | — | heatmap → ảnh gốc → làm mờ σ 12 px → vùng > ngưỡng (phân vị 99,5 điểm ô ảnh tốt `train_dev`) ≥ 400 px → ≤ 3 vùng: **point** = đỉnh, **OBB** = `geometry.mask_obb` |
| **S2 đặt tên** | Qwen3-VL 2B (cùng model) | crop quanh vùng mạnh nhất (nới 100 %, ≥ 256 px) → prompt mở: *"This is a close-up crop of a cable from an inspection image. If something on the cable looks damaged or abnormal, name it in 1-3 words of your own. If the cable looks normal, answer "normal". Answer with the name only."* |
| **S3 mask** | SAM 3 (`Sam3TrackerModel`, `D:/Auto_Label/models/sam3`, fp16) | box bao vùng (nới 25 %) → mask (1 mask / box) → **point** = tâm mask, **OBB** = `geometry.mask_obb(mask)`; ghi diện tích mask |

| Tiêu chí | Chỉ số (E10) | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 hợp lệ | — | mọi ảnh trích đặc trưng xong; S2 + S3 chạy xong; VRAM đỉnh ≤ 6 GB | ảnh |
| C1 cấp ảnh | **AUROC** (chính) · AP · P / R / F1 tại ngưỡng Youden (**lạc quan**) + **số chéo** · KTC nhóm · AUROC lượt có cả hai nhãn | không có ngưỡng đạt — so EXP-017 (Youden 0,27) / EXP-018 | ảnh / nhóm |
| C2 vị trí + tên | số vùng / ảnh · tỉ lệ mask SAM 3 ≥ 5 % ảnh (nghi "cả sợi cáp") · bảng tên Qwen (ảnh lỗi vs tốt) · ảnh ghép ghi tên tệp gốc | mô tả | vùng / tên |
- **Rủi ro:** (1) "mắt" Qwen học khớp ngôn ngữ, chưa biết so ô tốt hay kém (V3) — chính là câu EXP này trả lời; (2) ô Qwen to (~46 px) → lỗi nhỏ có thể lẫn; (3) chưa tách cáp (S0) → nền có thể tạo vùng sai; (4) 5 lượt chỉ có ảnh lỗi → báo AUROC riêng lượt có cả hai nhãn; (5) thứ tự token gộp giả định theo hàng (kiểm bằng mắt trên heatmap).
- Licence: Qwen3-VL Apache-2.0 (như EXP-017); SAM 3 theo cổng licence `sam3` đã chấp nhận (Andy #172, EXP-003) — dùng thử nghiệm nội bộ. Không mở `hold` / đề thi.
- Mã chấm + vùng dùng lại `exp020.py` (`evaluate`, `regions`, `image_score`) — cùng cách chấm EXP-020 đã chốt.

## 3. Cách chạy
Thử khô `--limit 3` → chạy đủ. Chạy **sau** EXP-018 (GPU 6 GB dùng chung: Qwen 2B ~4,4 GB). Ước (V3): đặc trưng ~882 ảnh × ~0,3 s + đặt tên 296 × ~0,5 s + SAM 3 ~296 × 2 s ≈ 20–30 phút.

## 4. Kết quả (V0 — `results/metrics_train_dev.json`, `results/drafts_train_dev.jsonl`; log `runs/LVL-EXP-021/stdout_20261017T21*.log`; theo nhãn khách)
**Chạy:** v1.3 mã 0. Bộ nhớ kNN 56.842 ô (10 % mỗi ảnh của 586 ảnh tốt, từ 566.076 ô). VRAM: Qwen 4,26 GB · SAM 3 1,14 GB. Thời gian: đặc trưng ~4,6 phút, đặt tên + SAM 3 vài giây (ít vùng).

### 4.1 Cấp ảnh (E10 — có điểm)
| Chỉ số | Giá trị |
|---|---|
| **AUROC** (chính) | **0,48** (KTC 95 % nhóm 0,39–0,58) |
| AP | 0,51 (≈ tỉ lệ ảnh lỗi 157 / 296 = 0,53 → không hơn ngẫu nhiên) |
| AUROC — chỉ lượt có cả hai nhãn (insp 04 / 05 / 19 / 29 / 40) | 0,51 |
| Ngưỡng Youden (lạc quan): TP / FN / FP / TN | 149 / 8 / 119 / 20 → P 0,56 / R 0,95 / F1 0,70, FPR 0,86, J 0,09 |
| Số chéo (ngưỡng chọn trên nửa nhóm kia) | 148 / 9 / 122 / 17 → P 0,55 / R 0,94 / F1 0,69, FPR 0,88, J 0,07 |
| AUROC theo lượt | insp 04: 0,75 (13 / 14) · insp 05: 0,30 (17 / 18) · insp 19: 0,43 (47 / 18) · insp 29: 0,56 (24 / 19) · insp 40: 1,00 (1 / 5 — quá ít) |

### 4.2 Vị trí + tên + mask
| Mục | Kết quả |
|---|---|
| Ảnh có ≥ 1 vùng (ngưỡng ô = phân vị 99,5 ô ảnh tốt `train_dev` = 0,234) | 24 / 296 — ảnh lỗi 10 / 157 · ảnh tốt 14 / 139 → **ảnh tốt có vùng nhiều hơn ảnh lỗi** |
| Vị trí vùng (ảnh ghép) | **trên nền** — đất, bộ phận robot màu xanh, ô tô; **không vùng nào trên cáp** |
| Qwen đặt tên (vùng mạnh nhất, crop) | **"normal"** cho cả 24 vùng (10 ảnh lỗi + 14 ảnh tốt) — Qwen nói đúng: vùng đó **không có lỗi** |
| SAM 3 (box vùng → mask) | 34 mask; trung vị 0,12 % ảnh; 0 mask ≥ 5 % ảnh |

![Hình 1 — ROC S1 "mắt" Qwen + kNN (AUROC 0,48) và các điểm Qwen hỏi bằng chữ](figs/fig1_roc.png)

![Hình 2 — Heatmap + vùng: màu nóng nằm trên đất / robot / ô tô, không trên cáp; Qwen gọi các vùng là "normal"](figs/fig2_examples_heat_point_obb.png)

![Hình 3 — Heatmap riêng có thang màu (ảnh gốc | heatmap 42 × 23 ô | phủ + vùng): hàng 1 ảnh lỗi insp_40 f9106 — heatmap sáng thành vòng quanh băng đen trên cáp; hàng 3 ảnh tốt insp_29 f534 — sáng ở tay người + robot xanh; đất tạo nhiễu lấm tấm ở mọi ảnh](figs/fig3_heatmap_panels.png)
- **Đọc Hình 3 (v1.5, quan sát bằng mắt — V0 trên 4 ảnh, chưa đếm):** "mắt" Qwen **có phản ứng với lỗi lớn, khác biệt rõ trên cáp** (băng đen insp_40) — nhưng nền (người, robot, đất) cũng sáng ngang hoặc hơn → điểm ảnh lẫn lộn. Củng cố: **crop / thay nền cáp** trước khi so.

### 4.3 Vì sao phải crop cáp — phân tích 2 ảnh (v1.6, Andy tin #660–#662; V0 từ `drafts_train_dev.jsonl` + `heat_train_dev.npz`, nhìn bằng mắt)
![Hình 4 — Andy khoanh trên ảnh gốc (tin #661): ô 1, 2 = cáp đi trên rừng (idx001134); ô 3 = cáp đi trên nền đất / bê tông (insp_04 f12331)](figs/andy_markup_forest_soil_regions.png)

![Hình 5 — Ảnh rừng (ảnh lỗi điểm CAO nhất, 0,333): 3 vùng R1 / R2 / R3 phóng to = tán cây, không trên cáp; ảnh đất (ảnh lỗi điểm THẤP nhất, 0,198 — FN): heatmap tím đều](figs/fig4_why_crop_forest_vs_soil.png)

**Các lớp màu trên hình — cái gì do ai làm (Andy hỏi tin #661):**
| Thấy trên hình | Là gì | Ai tạo |
|---|---|---|
| Ô vuông tím → cam → vàng | **heatmap**: mỗi ô = 1 token "mắt" Qwen (~40–46 px ảnh gốc); màu = khoảng cách (1 − cos) tới ô giống nhất trong 586 ảnh tốt — tím = giống, vàng = khác nhất | Qwen chỉ cho **vector**; phép so + tô màu = code kNN |
| Khung xanh lá | OBB của vùng heatmap vượt ngưỡng | code (`regions` + `geometry.mask_obb`) |
| Khung xanh dương | OBB của mask SAM 3 (SAM 3 nhận box vùng) | SAM 3 + code |
| Vòng trắng | point = ô sáng nhất vùng | code |
| "Qwen: normal" | phần **duy nhất Qwen nói** — đặt tên vùng crop | Qwen (S2) |

**Ảnh rừng `val_anomaly_old_old_defect_folder_unspecified_idx001134_001134.jpg`** (1673 × 940, nhãn `anomaly`, điểm 0,333 — cao nhất trong ảnh lỗi, "báo lỗi"):
| Vùng | Point | Điểm vùng | Phóng to thấy | Qwen | Mask SAM 3 |
|---|---|---|---|---|---|
| R1 | (570, 266) | 0,283 | tán cây vàng sát mép cáp — point trên cây | — | iou 0,82 · 1,2 % ảnh (khối cây) |
| R2 | (1097, 140) | 0,274 | tán cây sẫm | — | iou 0,61 · 0,2 % ảnh |
| R3 | (1163, 834) | 0,292 | tán cây vàng | **normal** | iou 0,49 · 0,4 % ảnh |
- Cột heatmap chứa cáp (cột ~31–32 / 42): trung bình 0,08–0,09 — **ngang cột nền** (0,04–0,12); 10 ô sáng nhất (0,30–0,37) đều ở vùng cây.
- **Ảnh đất `val_anomaly_new_inspection_04_unspecified_f00012331_001013.jpg`** (nhãn `anomaly`, điểm 0,198 — thấp nhất, **không báo → FN**): heatmap gần như tím đều, 0 vùng.

**Vì sao điều này phá kết quả:**
1. **Đúng nhãn sai lý do:** rừng (nhóm `old_defect_folder` — chỉ có ảnh lỗi) không có trong bộ nhớ ảnh tốt (nền đất / cỏ) → ô cây "lạ" → ảnh rừng điểm cao → trùng nhãn `anomaly` nhờ **cảnh**, không nhờ lỗi. Mọi nhóm / lượt chỉ có ảnh lỗi (old_defect_folder, insp 20 / 47) hưởng lợi kiểu này.
2. **Ngược lại:** ảnh tốt có cảnh lạ (tay người, robot xanh — insp_29 f534, Hình 3) điểm cao → báo nhầm.
3. **Lỗi trên cáp nhỏ** (vài ô) không chiếm được "1 % ô lạ nhất" (~10 ô) khi nền có vật lạ; ngoại lệ là lỗi **to, khác hẳn** (băng đen insp_40, Hình 3).
4. (1) và (2) triệt nhau → **AUROC 0,48**. Qwen đặt tên + SAM 3 làm đúng việc (gọi "normal", vẽ mask cây) nhưng trên vùng sai.
→ **Chỉ so ô trên cáp với ô cáp của ảnh tốt** (crop / thay nền) mới đo được lỗi cáp. Phương án crop: [RPT-015 §7](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) + EXP mới.

## 5. Kết luận
**Phương án B với "mắt" Qwen trên cả ảnh KHÔNG tìm được ảnh lỗi (AUROC 0,48 — đoán mò)**, kém cả Qwen hỏi bằng chữ. Nguyên nhân thấy được trên ảnh: không crop cáp → so cả ảnh với ảnh tốt thì **nền thay đổi** (đất, robot, xe) lấn át vết lỗi nhỏ trên cáp. Chuỗi Qwen đặt tên → SAM 3 chạy đúng kỹ thuật (point + OBB + mask), Qwen còn **xác nhận đúng** các vùng nền là "normal" — nhưng đầu vào (vùng) sai nên đầu ra vô dụng. C0 ĐẠT (296 / 296; VRAM ≤ 4,3 GB).

## 6. Đánh giá, bài học
- **Tách cáp (S0) không thể hoãn** cho bất kỳ cách so với ảnh tốt nào: ảnh LineVue thay đổi nền rất nhiều giữa các khung / lượt (đất, cỏ, xe, bộ phận robot) — lớn hơn nhiều so với vết lỗi.
- Thứ tự token gộp của Qwen **đúng** (vùng nóng khớp vật thể thật trên ảnh) → heatmap tin được về vị trí.
- Qwen trả "normal" trên vùng nền → **Qwen làm bước xác nhận được** (khớp EXP-018 P2: ít báo nhầm).
- Lỗi kỹ thuật phiên này: 2 lần dừng ở bước lưu (MemoryError v1.0, lưới khác cỡ v1.2) → luật code: ghi `results/` **trước** tệp phụ lớn.
- Bước tiếp đề xuất (chờ Andy): S0 **crop cáp** bằng Qwen box "the cable" (hoặc SAM 3) → lặp S1 chỉ trên ô cáp → S2 / S3 như cũ.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.7 | 2026-10-17 | Sửa nhỏ (Andy tin #666): dòng §0 "Phương án / biến thể" theo sơ đồ mã RPT-015; Word `report_v1.7.docx`; không đổi số / kết luận |
| v1.6 | 2026-10-17 | Sửa nhỏ sau DONE (Andy tin #660–#662): **§4.3 vì sao phải crop cáp** — hình Andy khoanh (`andy_markup_forest_soil_regions.png`) + Hình 5 (`fig_why_crop`: ảnh rừng 3 vùng phóng to = tán cây; ảnh đất FN) + bảng lớp màu + phân tích; Word `report_v1.6.docx`; không đổi số / kết luận |
| v1.5 | 2026-10-17 | Sửa nhỏ sau DONE (Andy tin #659 "hình image heat mage chưa có trong báo cáo"): thêm **Hình 3 heatmap riêng có thang màu** (`fig_exp021.py fig_heat_panels`) + nhận xét; Word `report_v1.5.docx`; không đổi số / kết luận |
| v1.4 | 2026-10-17 | **DONE** — kết quả §0 / §4–§6 + 2 hình (`fig_exp021.py`) + Word `report_v1.4.docx`: AUROC 0,48; vùng nóng trên nền; Qwen "normal" 24 / 24; đề xuất crop cáp |
| v1.3 | 2026-10-17 | Lần chạy v1.2 (16:57) lỗi lại khi lưu heatmap: lưới khác cỡ theo ảnh (`old_defect_folder`) → lưu mỗi ảnh một khoá `.npz`, **ghi `results/` trước, heatmap sau**; S1 in lại AUROC 0,4819 (giống hệt lần trước — tất định) |
| v1.2 | 2026-10-17 | Sửa lỗi lưu heatmap (lần chạy 16:50 xong hết phần GPU, dừng ở `np.save` — `ValueError`; log in S1 AUROC 0,48) → chạy lại để có `results/` |
| v1.1 | 2026-10-17 | Sửa lỗi code (không đổi tiêu chí): lần chạy 16:39 dừng `MemoryError` khi lưu đặc trưng 586 ảnh tốt (~2,3 GB) → lấy **10 % ô mỗi ảnh** ngay khi trích (thay 10 % ô ngẫu nhiên toàn bộ — cùng tỉ lệ), không lưu đặc trưng thô |
| v1.0 | 2026-10-17 | **APPROVED** — Andy tin #634 "trong pipeline stage 0 thì qwen và sam 3. trước mắt thử theo đúng model này. chỉnh lại kế hoạch thử ngay kế tiếp" + #631 "chạy ngay… point và obb": thay EXP-020 (DINOv2) bằng Qwen vision encoder + Qwen đặt tên + SAM 3 |
