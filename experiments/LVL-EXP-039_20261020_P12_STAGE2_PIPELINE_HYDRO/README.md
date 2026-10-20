# LVL-EXP-039 — P12: Stage 2 qua pipeline một người dùng trên Hydro (nhập model EXP-010 s0 → keep → nháp thử → lô đo M / D có đối chứng vẽ tay) — mốc Phase 1A / 1B
ID: LVL-EXP-039 | Version: v1.0 | Status: APPROVED | Date: 2026-10-20
Truy vết: SRS-P1-005 / 006 · ADD-11a / 11b · [FID-008 v1.1 APPROVED](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) §3.8 bước 3–7, §3.9 a–f, P12–P16 · [FID-006](../../docs/features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) bước 3 (so công sửa) · [FID-007](../../docs/features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) · QĐ 70–74 · [CONS-036](../../docs/records/consultations/LVL-CONS-036_20261019_P12_STAGE2_PIPELINE_REQUEST.md) §3 · tiếp [LVL-RPT-020](../../docs/records/reports/LVL-RPT-020_20261019_FID008_PIPELINE_STAGE1_CVAT/README.md) (Stage 1 thật) · CT-039 · Andy #1168
Owner: Andy Phan | Author: Claude | Chạy: `python -m lvl.pipeline hydro_sim <bước> --args runs/pipeline_hydro/exp039_<bước>.json --by "Andy Phan"` (+ suy luận GPU qua `python scripts/run_exp.py LVL-EXP-039 -- …`) | Phần nặng: `runs/LVL-EXP-039/` (ngoài git)

> **Thí nghiệm tích hợp**, không phải thí nghiệm chất lượng model (cả 3 AI tư vấn, CONS-036 §3). Model = **EXP-010 seed 0 có sẵn** (QĐ 70) — **không** train lại, **không** gồm 3 nhãn welded pipeline. Số trên gold = **Validation Gold, development-exposed** (đã đọc nhiều lần), không phải test độc lập. Dữ liệu Hydro CC BY-NC-SA 4.0 — chỉ nội bộ.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | (A) chứng minh vòng Stage 2 chạy thật qua pipeline → **Phase 1A** · (B) **pilot đo công sửa trên dữ liệu phát triển đã tiếp xúc** ("Operational Validation Dataset", không phải Independent Evaluation — Pilot): nháp model Stage 2 có làm Andy sửa nhanh hơn vẽ tay mà chất lượng không kém → **Phase 1B nghĩa hẹp** ("bằng chứng ban đầu trong môi trường phát triển" — QĐ 73, CONS-036 §2d) |
| Chỉ số | (A) đạt / không từng bước + sổ truy vết · (B) **chính:** thời gian / khung M ÷ D (theo task, tách dương / âm); **chất lượng nhãn cuối:** box P / R / F1 @ IoU 0,3 có xét lớp so nhãn chuyên gia (E10 box; `score.match` + KTC 95 % `score.bootstrap_f1` theo đơn vị lỗi, §3.5) · phụ: ACCEPT / EDIT / DELETE / ADD, tỉ lệ khung xoá hết nháp, IoU nháp → cuối, nháp cài sai bị bắt (số tuyệt đối), sai lớp, bỏ sót — **dương / âm báo riêng** |
| Đầu vào | Model EXP-010 s0 (RF-DETR Small box 7 lớp + Mask2Former); lô đo 40 khung Hydro (§3.3, **Andy chọn nguồn khung — §8 câu 1**) |
| Đầu ra | Sổ pipeline (`runs.jsonl`, `events.jsonl`), model nhập `hydro_sim/rfdetr_m2f/v1`, quyết định `keep`, 8 task CVAT M / D (5 khung / task), nhãn đã duyệt, bảng công sửa |
| Độ chính xác | (chưa chạy) |
| Ổn chưa | (chưa chạy) — tiêu chí §2 |
| So với model nào | Nhánh D (vẽ tay, không nháp) cùng lô · mốc lịch sử lô b001 (nháp Qwen 2B point → SAM 3, 35 s / khung, ACCEPT 0) — chỉ tham khảo |
| Cải thiện | (sau khi chạy) |

## 1. Mục tiêu
1. **Phase 1A (ADD-11a):** các bước `import_expert` → `enough` (cờ pilot) → `import_model` → `keep` → `draft` (chế độ thử) → `push` → `pull` → `status` chạy đúng trên sổ thật, có cổng, người quyết, không ghi đè, truy vết đủ.
2. **Phase 1B (FID-006 bước 3):** cùng một người, cùng lô, nháp model (M) so với vẽ tay (D): nhanh hơn bao nhiêu, chất lượng có giữ.
3. **Không** trả lời: model có tốt hơn nhờ nhãn pipeline · 3 nhãn welded có đủ · chất lượng tổng quát hoá (gold đã tiếp xúc).

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy — không sửa sau)
| # | Tiêu chí | Chỉ số | Ngưỡng | Đơn vị đếm |
|---|---|---|---|---|
| A1 | Mỗi bước pipeline chạy, sổ đúng | `runs.jsonl` started / ended `ok`; sự kiện đúng `origin`; `status` hiện "(pilot)" + model nhập `experiment` | 100 % bước; 0 lỗi truy vết | bước |
| A2 | Cổng chặn đúng trên dữ liệu thật | `draft` nguồn model khi chưa `enable` và không `trial` → `blocked`; `enable` lớp INSUFFICIENT → `blocked` | chặn đúng 2 / 2 | lần thử |
| A3 | Không rò | lô đo không chứa khung gold / val / test / p10c / b001; không khung `excluded_from_train` | 0 | khung |
| A4 | Khứ hồi CVAT đủ 4 trường (sửa thiếu sót P10 c — GPT, CONS-036 §2c) | nháp đẩy lên → kéo về chưa sửa (task kiểm 3 khung): loại · toạ độ · mask · `annotation_id` | 4 / 4 trường khớp | nháp |
| A5 | Cổng trial / enable có test trước GPU (GPT P0-3) | test P13–P16 + "nháp thử không vào kho nhãn, không đổi trạng thái lớp" + "lỗi push / pull → `exit = error`, không sự kiện" | xanh hết **trước** bước GPU | test |
| B1 | **Nhanh hơn** | tổng thời gian / khung M ÷ D (4 task / nhánh, §3.4) **+ hiệu tuyệt đối D − M (giây / khung)** (Pilot); báo riêng dương / âm + tỉ lệ khung xoá hết nháp | tỉ số **≤ 0,8** (nhanh hơn ≥ 20 %); hiệu tuyệt đối chỉ báo | khung (theo task) |
| B2 | **Chất lượng không kém** | box F1 @ IoU 0,3 có xét lớp (P / R kèm), nhãn cuối M vs D so nhãn chuyên gia; KTC 95 % hiệu F1(M) − F1(D) bootstrap theo đơn vị lỗi | cận dưới KTC hiệu **> −0,05** | box |
| B2b | **Edit burden** (Pilot) | trung vị thao tác / khung (M: EDIT + DELETE + ADD; D: ADD) + số đối tượng phải sửa | chỉ báo (phụ) | khung |
| B3 | Người còn nhìn nháp | nháp cài sai bị xoá / sửa | báo **số tuyệt đối** (n ≈ 2–3 — chỉ mô tả, không ngưỡng) | nháp cài sai |
**Luật quyết định (khoá trước khi chạy):** **Phase 1A đạt** khi A1–A5 đạt. **Phase 1B (nghĩa hẹp) đạt** khi 1A + B1 + B2 đạt. B1 đạt nhưng tỉ số dương / âm ngược chiều nhau, hoặc B2 có cận dưới KTC ≤ −0,05, hoặc < 5 cụm đơn vị → ghi **"chưa đủ bằng chứng"**, không ghi đạt. Kết quả **âm** (nháp không giảm công) vẫn là kết quả hợp lệ: 1A đạt, 1B không đạt. Không suy rộng sang từng lớp hay dự án mới. Số 0,8 / 0,05 là **ngưỡng dự án do Claude đề xuất**, Andy xác nhận (§8 câu 3).

## 3. Cách chạy
### 3.1 Sổ và nhãn (CPU)
1. `import_expert` nhãn chuyên gia TRAIN v3 cho 6 lớp ≠ welded (`origin = expert_import`, Q8); luật trùng khung §3.9f (khung có nhãn pipeline → bỏ nhãn chuyên gia cùng lớp cùng khung).
2. `exclude` khung `C02_A02_frame_000354` (QĐ 73, chờ Andy phân xử).
3. `enough` × 7 lớp — **Andy** (`--by`), `basis.mode = pilot_pipeline_validation`, lý do "P12 tích hợp — nhãn đủ do nhập chuyên gia, không phải do pipeline".
### 3.2 Model (CPU, không train)
4. `import_model`: `runs/LVL-EXP-010/full/box_s0/checkpoint_best_total.pth` + `m2f_s0/best/model.safetensors`; hash tại chỗ; ngưỡng 0,35 (chọn trên train-val, EXP-010 §4); `origin = experiment`, `exp_id = LVL-EXP-010`, `trained_on` = "TRAIN v3 nhãn chuyên gia (EXP-010), không gồm nhãn pipeline" → 7 lớp → STAGE2.
5. `keep` trên gold decision v2 với dự đoán EXP-010 s0 đã lưu (`results/eval_full.json` / đầu vào `keep_o16.json`) vs mốc Stage 1 tốt nhất có box (đóng băng) → **Andy xác nhận ghi**; sự kiện mang `keep_scope = pipeline_pilot`, `model_quality_claim = development_evidence_only` (giữ cho pilot tích hợp, **không** phải duyệt model sản xuất). Theo lớp: chỉ deposit đủ ≥ 5 đơn vị (EXP-010 V0) → 6 lớp INSUFFICIENT → **không `enable` lớp nào** ngoài khi Andy quyết riêng; lô đo dùng **chế độ thử**.
6. *(kiểm lệnh `train`, QĐ 70)* train thử 1 epoch trên ~50 khung, model thử **không** dùng, không `keep` — **chỉ kiểm lệnh + sổ, không đánh giá chất lượng / hội tụ**; ghi thời gian + VRAM.
### 3.3 Lô đo M / D (§3.9d) — khoá TRƯỚC khi suy luận model
7. **Chọn 40 khung**: 20 có lỗi (theo nhãn chuyên gia, trải các lớp) + 20 không lỗi; không trùng p10c / b001; bỏ khung `excluded`. **Nguồn khung — §8 câu 1** (đề xuất: phần **train-val của EXP-010**, 538 khung / 313 có lỗi / 48 đơn vị lỗi / 17 video — model không học gradient trên các khung này, chỉ dùng chọn epoch / ngưỡng). Trước khi chọn: kiểm hash + dHash gần trùng với khung đã train **cùng video**, ghi kết quả.
8. **Ghép cặp rồi chia** (seed 39): ghép 2 khung tương đương theo (có / không lỗi, lớp chính, số lỗi trên khung, video nếu được) → mỗi cặp 1 khung vào **M**, 1 vào **D** ngẫu nhiên → M 20 (10 dương + 10 âm) / D 20 (10 + 10). Ghi manifest + bảng cặp + số khung / đơn vị lỗi mỗi lớp mỗi nhánh **trước** bước 9; không đổi sau đó.
9. **GPU** (~10–20 phút, V3): suy luận EXP-010 s0 (box + Mask2Former) trên 20 khung M → dự đoán lưu (`score_kind = stage2_conf`); SAM 3 từ box model trên cùng khung → **chỉ lưu để so mask**, không đưa lên CVAT.
10. `draft` M: nguồn model, `trial = True` (Andy `--by` + lý do), cài sai **10 %**, 4 kiểu (box lệch · mask cả cáp · sai lớp · nháp giả trên khung âm). `draft` D: nguồn rỗng.
### 3.4 Andy làm CVAT (~30–50 phút, V3 theo b001)
11. **8 task × 5 khung**, tách dương / âm, **xen kẽ** M+ → D+ → M− → D− → M+ → D+ → M− → D−; nhãn 7 lớp Hydro; checklist mỗi khung. Ghi **giờ bắt đầu / kết thúc mỗi task** (thời gian / khung = thời gian task ÷ 5). CVAT không cho giờ từng khung (V3, chưa kiểm API sự kiện) → **không** báo phân vị từng khung.
12. `pull` 4 task → kho nhãn đã duyệt.
### 3.5 Chấm (CPU)
13. Nhãn cuối M và D so nhãn chuyên gia — **định nghĩa khoá:** `score.match` theo từng lớp (Hungarian 1-1, IoU box ≥ 0,3, chỉ cặp hợp lệ; nhãn thừa = FP kể cả trên khung âm; nhãn chuyên gia thiếu = FN; khung âm không nhãn = không TP / FP / FN), gộp vi mô 7 lớp; P / R / F1 kèm nhau. **KTC:** `score.units_of` (đơn vị = đơn vị lỗi vật lý trên nhãn; khung sạch → `clean:<video>`) + bootstrap 2.000 lần, seed 0 (lần lấy mẫu rỗng → F1 0); hiệu F1(M) − F1(D) bootstrap ghép theo cụm; báo số cụm, < 5 cụm → "KTC không đáng tin". · thao tác FID-006 · IoU nháp → cuối · nháp cài sai · dương / âm riêng · mask Mask2Former vs SAM 3 (mô tả) · **phụ (Grok):** thời gian M ÷ D ở task 1–4 vs 5–8 (hiệu ứng học trong phiên, chỉ mô tả).
14. Kết quả → §4–§6; báo cáo tách **A Pipeline (đạt / không) · B Công người (thời gian, thao tác, edit burden) · C Chất lượng model (chỉ mô tả — không dùng quyết định sản phẩm)**; Word `report_v1.x.docx`.

## 4. Kết quả
- **A5 ĐẠT (2026-10-20, V0):** code FID-008 v1.1 §3.9 + `tests/test_lvl_pipeline.py` P13–P16 + 2 test GPT P0-3 (nháp thử không vào kho / không đổi trạng thái; lỗi pull → `exit = error`, không sự kiện) — toàn dự án **353 test xanh**. Test bắt 1 lỗi thật trước khi chạy: `split_md` ghép chéo khung lỗi / không lỗi khi tầng có số lẻ → đã sửa.
- **§3.3 bước 7–8 — chọn + chia lô đo (2026-10-20 00:27, V0 [results/manifest_md.json](results/manifest_md.json), `exp039.py select`):** train-val EXP-010 538 khung − 3 đã dùng / chờ phân xử = 535 ứng viên; **kiểm gần trùng: 322 / 535 (60 %) có dHash ≤ 2 với khung đã train cùng video → bỏ** (xác nhận lo ngại GPT P0-1 bằng số); còn 213 (22 đơn vị lỗi dương). Chọn 20 dương (mỗi đơn vị lỗi ≤ 1 khung, xoay vòng lớp) + 20 âm (xoay vòng video) → ghép cặp, chia seed 39: **M** 20 (10 dương, 12 đơn vị lỗi; box: deposit 4 · spaced 4 · crushed 2 · broken 2 · welded 1 · bent 1) · **D** 20 (10 dương, 10 đơn vị; deposit 2 · spaced 3 · broken 4 · crushed 2 · long scratch 1). Manifest đóng băng (`manifest_hash` trong tệp) **trước** suy luận.
- **§3.3 bước 9 — GPU (00:30, V0 [results/infer_s0.json](results/infer_s0.json), `exp039.py infer`):** EXP-010 s0 (box RF-DETR Small + Mask2Former, ngưỡng 0,35) trên 40 khung: **12,3 s (0,31 s / khung), VRAM 986 MB**; 26 nháp (25 có mask) — M 14 (14 trên khung dương, **0 trên khung âm**) · D 12 (chỉ lưu cho mục C). Dự đoán: `runs/LVL-EXP-039/preds_stage2_s0.jsonl` (sha256 trong `infer_s0.json`). Mask đọc đúng bằng `geometry.decode_rle` (1080 × 1920). SAM 3 từ box (so mask) **chưa chạy** — không chặn.
- Các bước còn lại (ghi sổ `hydro_sim`, train thử, CVAT, chấm): chưa chạy — chờ Andy "ok" ghi sổ thật.

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
(chưa chạy) — **giới hạn biết trước:** **kết quả B1 / B2 là CẬN TRÊN (upper bound) của lợi ích nháp trên dự án mới** — model đã thấy cùng video / cáp / ánh sáng (Grok, CONS-036 §2e) · F1 so chuyên gia là **proxy**, không phải chân lý · 1 người không chuyên · 20 + 20 khung · gold đã tiếp xúc · **lô đo cùng video với khung train** (Hydro chia theo đơn vị lỗi; mọi video có ở train / val / test — V0) → nháp có thể tốt hơn dự án mới thật · train-val đã dùng chọn epoch / ngưỡng · **không mù** (Andy biết đang sửa nháp hay vẽ tay) → đo quy trình có người, không đo độ chính xác model · thời gian theo task, không theo khung · nhãn chuyên gia làm tham chiếu (bất đồng → ghi, không tự phân xử).

## 8. Câu hỏi cho Andy (trả lời trước khi duyệt)
| # | Câu hỏi | Đề xuất Claude |
|---|---|---|
| 1 | **Nguồn 40 khung lô đo.** Model EXP-010 đã train trên ~2.160 khung TRAIN → lấy khung đó thì model "thuộc bài", nháp tốt giả. Chọn: (a) **train-val EXP-010** (538 khung, không học gradient, chỉ chọn ngưỡng) · (b) TRAIN đã train (thiên lệch nặng) · (c) phần **test** khoá của Hydro (sạch nhất, nhưng tiêu đề thi — cần Andy mở khoá 40 khung) | **(a)**, kết luận ghi "dữ liệu phát triển đã tiếp xúc". **V0 (2026-10-20):** Hydro v3 chia theo đơn vị lỗi — **cả 18 video có mặt ở train, val và test**; train-val EXP-010 có 17 video, đều có trong phần train → (c) **không** cho video độc lập (GPT P0-1 giả định có), chỉ đổi "đã dùng chọn ngưỡng" lấy "đề thi" → không đáng tốn đề thi. (V0 phụ: ~596 khung TRAIN không có trong cache EXP-010 — chưa rõ vì sao, chưa dùng) |
| 2 | Nhãn 7 lớp hay chỉ welded ở lô đo | **7 lớp** (model 7 lớp; welded ít mẫu ở train-val: 27 box) |
| 3 | Ngưỡng B1 / B2 | M ÷ D ≤ 0,8 · F1(M) ≥ F1(D) − 0,05 |
| 4 | Khung 354 | Andy chọn trên [ảnh so sánh](../../docs/records/reports/LVL-RPT-020_20261019_FID008_PIPELINE_STAGE1_CVAT/figs/khung354_so_sanh.png) — không chặn P12 (đã loại khỏi train) |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-20 | **APPROVED** — Andy #1173 (QĐ 75): nội dung v0.2; §8 theo đề xuất (1 train-val EXP-010 · 2 bảy lớp · 3 ngưỡng 0,8 / 0,05 · 4 khung 354 không chặn). Tổng hợp phản biện: CONS-036 §3b. Thứ tự: code §3.9 + test → A5 xanh → GPU |
| v0.2 | 2026-10-20 | + Pilot phản biện v0.1 (CONS-036 §2f, Andy #1172): B1 thêm hiệu tuyệt đối D − M · B2b edit burden · tên "Operational Validation Dataset" · báo cáo A / B / C (C chỉ mô tả). + Grok phản biện v0.1 (CONS-036 §2e, Andy #1171): "cận trên" in đậm §6 · phân tích phụ task 1–4 vs 5–8; §8 Grok trùng 4 đề xuất Claude. — Theo GPT phản biện README v0.1 (CONS-036 §2d, Andy #1170): kết luận B đổi tên "pilot trên dữ liệu phát triển đã tiếp xúc"; thêm A5 (test cổng trước GPU); B1 theo task tách dương / âm (8 task × 5 khung); B2 theo cận dưới KTC hiệu; luật "chưa đủ bằng chứng" chính thức; khoá định nghĩa chấm (`score.match`, `units_of`, `bootstrap_f1`); ghép cặp M / D + đóng băng manifest trước suy luận; `keep_scope = pipeline_pilot`; §8 câu 1 thêm V0 về video. Không nhận "video độc lập" (Hydro không có) |
| v0.1 | 2026-10-20 | Kế hoạch (Andy #1168; FID-008 v1.1 QĐ 74; QĐ 70–73). Chờ Andy trả lời §8 + duyệt. Code §3.9 đang làm (#1166) |
