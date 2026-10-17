# LVL-EXP-017 — Qwen3-VL 2B / 4B zero-shot không lớp trên ảnh LineVue thật, chấm cấp ảnh theo nhãn khách
ID: LVL-EXP-017 | Version: v1.8 | Status: DONE | Date: 2026-10-17
Truy vết: SRS-P1-002 / 003 (Qwen tại chỗ, đo thực thi) · SRS-CS-005 · SRS §5b D-06 / D-07 / D-08 / D-09 · [LVL-FID-011 v3.1](../../docs/features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) bước A · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md) (bộ sạch + phép chia v4) · cùng prompt [EXP-014](../LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/README.md) · Andy #585 "duyệt và chạy ngay" + #586 "chỉ dùng qwen"
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-017 -- python experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/exp017.py --set sample50` rồi `--set train_dev` ([exp017.py](exp017.py), [config.yaml](config.yaml)) | Phần nặng: `runs/LVL-EXP-017/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Qwen chạy tại máy, chỉ prompt "defect on the cable" (không khai lớp), nhận ra ảnh lỗi LineVue tốt đến đâu |
| Phương án / biến thể | **Phương án A — biến thể A1** (hỏi Qwen bằng chữ, prompt chung, nhãn ép "defect") · [RPT-015 sơ đồ mã](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) |
| Chỉ số | P / R / F1 cấp ảnh + báo nhầm trên ảnh tốt; theo nhóm khung + KTC 95 %; theo lượt |
| Đầu vào | Bộ sạch LineVue v1, phép chia v4: **mẫu 50 ảnh** (25 lỗi / 25 tốt) của `train_dev` → toàn bộ `train_dev` (157 lỗi / 139 tốt) |
| Đầu ra | point / box mỗi ảnh (lưu thô); ảnh "có lỗi" = ≥ 1 đề xuất đọc được |
| Độ chính xác | train_dev 296 ảnh: **point 2B** P 0,67 / R 0,61 / F1 0,64, báo nhầm ảnh tốt **33 %** · point 4B 0,69 / 0,55 / 0,61, báo nhầm 28 % · **box 2B báo "có lỗi" trên 99 % ảnh tốt** (không phân biệt được) · box 4B báo nhầm 73 % |
| Ổn chưa | C0 ĐẠT (296 / 296 × 4, hỏng 2 / 1.184, VRAM ≤ 4,4 GB). **Kết luận: Qwen 2B / 4B zero-shot gần như không phân biệt ảnh lỗi / ảnh tốt LineVue** — mốc "đoán tất cả có lỗi" cho F1 0,69; point chỉ hơn ngẫu nhiên một ít (TPR 0,61 vs FPR 0,33) |
| So với model nào | 2B ≈ 4B; point > box rõ rệt (box gần như luôn báo lỗi); mốc Hydro: GPT-6 Astra F1 72,1 vs Qwen 2B 30,6 (RPT-002, khác dữ liệu) |
| Cải thiện | (1) crop quanh dây cáp trước khi hỏi (nền / thanh kẹp có thể bị coi là lỗi); (2) phát hiện bất thường học ảnh tốt (bước C, đã cài); (3) prompt mô tả lỗi cụ thể hơn / hỏi "có / không" trước khi hỏi vị trí |

## 1. Mục tiêu
Đo trên **dữ liệu khách thật** cách làm zero-shot Andy chọn (prompt, không khai lớp, không ai verify): Qwen3-VL 2B / 4B có nhận ra ảnh lỗi LineVue không, kêu nhầm ảnh tốt bao nhiêu. Chỉ dùng Qwen (Andy #586: không GPT / API).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Tiêu chí | Ngưỡng | Đơn vị đếm |
|---|---|---|
| C0 hợp lệ | mọi ảnh của tập chạy xong cả 2 model × 2 dạng; số trả lời hỏng ghi thật; VRAM đỉnh ≤ 6 GB | lượt hỏi |
| C1 báo cáo | P / R / F1 + báo nhầm trên ảnh tốt, cấp ảnh + cấp nhóm, KTC 95 % bootstrap theo nhóm, theo lượt | ảnh / nhóm |
- Không có ngưỡng "đạt" — đây là phép so. Kết quả ghi "theo nhãn khách, chưa diễn giải nghiệp vụ" (nhãn `anomaly` lẫn vết rất nhẹ — f670, Andy #539).
- Không mở `hold` / đề thi.

## 3. Cách chạy
- Ảnh: `data/clean/LineVue_v1/` (LVL-DS-002 v0.3), danh sách tập từ `projects/linevue/split/v4/manifest.json` (vai trò `train_dev`). Mẫu 50: mỗi nhóm tối đa 1 ảnh, xoay vòng theo lượt, seed 0 → `results/images_sample50.txt`.
- Model: `Qwen/Qwen3-VL-2B-Instruct` fp16 · `Qwen/Qwen3-VL-4B-Instruct` nf4 4-bit (Apache-2.0, như EXP-014); `max_pixels` 1.016.064; `do_sample = false`; thang toạ độ `rel1000` (EXP-014 coord_check).
- Prompt (giống EXP-014): point *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."* · box *"Locate every defect on the cable in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "defect"}]. If there is none, output []."* — chữ **"defect on the cable" do Claude đặt** (kế thừa EXP-014, khuôn Stage 0 "defect on the <sản phẩm>", D-09), **không** lấy từ mô tả của khách; mỗi ảnh hỏi 2 lần riêng (point, box). Kết quả là của **một** câu prompt — chưa thử câu khác.
- Dữ liệu: **chỉ `train_dev`** (296 ảnh) + mẫu 50 lấy từ `train_dev`; **không** dùng `train_fit` (Qwen zero-shot không học từ dữ liệu khách); `hold` / đề thi không mở.
- Chấm: ảnh có ≥ 1 đề xuất đọc được = "có lỗi"; trả lời hỏng tính "không thấy", đếm riêng; nhóm "có lỗi" nếu ≥ 1 ảnh của nhóm có đề xuất; bootstrap 2.000 lần theo nhóm, seed 0.

## 4. Kết quả (V0 — `results/metrics_*.json`, log `runs/LVL-EXP-017/stdout_20261017T16*.log`; theo nhãn khách, chưa diễn giải nghiệp vụ)
### 4.0 Bảng tổng (master table) — TP / FN / FP / TN, Precision, Recall, F1, báo nhầm
Sinh bằng [summary_table.py](summary_table.py) từ `results/metrics_train_dev_*.json` (V0). **Lượt (insp NN)** = phần `inspection_NN` trong **tên tệp** của khách (13 mã trong dataset, 9 có ảnh trong train_dev) + 4 video cũ `old_video_1…4` + nhóm `old_defect_folder`. **Suy luận (V3, chưa xác nhận — câu 5 hỏi James):** mỗi mã `inspection_NN` là một lần robot chạy dọc dây quay video — căn cứ: số khung `f000xxxxx` trong cùng mã chạy tới hàng chục nghìn, các khung liền nhau gần như giống hệt, ảnh 1920 × 1080 như khung video, nhóm cũ có tên `old_video_N_…_win_20240617…`; chưa biết mỗi mã là một sợi cáp, một ngày hay một tuyến. **⚠** = lượt có < 5 ảnh lỗi hoặc < 5 ảnh tốt → số không đáng tin (vd insp 40 chỉ 1 ảnh lỗi). Lượt chỉ có ảnh lỗi (insp 20 / 47, old_defect_folder) có Precision = 1,00 **hiển nhiên** (không có ảnh tốt để báo nhầm); lượt chỉ có ảnh tốt chỉ có báo nhầm (FPR).

**Tổng train_dev (296 ảnh)**

| Model · dạng | Ảnh lỗi | Ảnh tốt | TP | FN | FP | TN | Precision | Recall (TPR) | F1 | Báo nhầm (FPR) | TPR − FPR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2B point | 157 | 139 | 95 | 62 | 46 | 93 | 0,67 | 0,61 | 0,64 | 0,33 | 0,27 |
| 4B point | 157 | 139 | 86 | 71 | 39 | 100 | 0,69 | 0,55 | 0,61 | 0,28 | 0,27 |
| 2B box | 157 | 139 | 155 | 2 | 137 | 2 | 0,53 | 0,99 | 0,69 | 0,99 | 0,00 |
| 4B box | 157 | 139 | 142 | 15 | 102 | 37 | 0,58 | 0,90 | 0,71 | 0,73 | 0,17 |
| *Mốc: luôn nói "có lỗi"* | 157 | 139 | 157 | 0 | 139 | 0 | 0,53 | 1,00 | 0,69 | 1,00 | 0,00 |

**Theo lượt — 2B point**

| Lượt | Ảnh lỗi | Ảnh tốt | TP | FN | FP | TN | Precision | Recall (TPR) | F1 | Báo nhầm (FPR) | TPR − FPR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| inspection_04 | 13 | 14 | 9 | 4 | 5 | 9 | 0,64 | 0,69 | 0,67 | 0,36 | 0,34 |
| inspection_05 | 17 | 18 | 6 | 11 | 5 | 13 | 0,55 | 0,35 | 0,43 | 0,28 | 0,08 |
| inspection_09 | 0 | 6 | 0 | 0 | 3 | 3 | — | — | — | 0,50 | — |
| inspection_15 | 0 | 18 | 0 | 0 | 6 | 12 | — | — | — | 0,33 | — |
| inspection_19 | 47 | 18 | 27 | 20 | 3 | 15 | 0,90 | 0,57 | 0,70 | 0,17 | 0,41 |
| inspection_20 | 17 | 0 | 13 | 4 | 0 | 0 | 1,00 | 0,76 | 0,87 | — | — |
| inspection_29 | 24 | 19 | 9 | 15 | 4 | 15 | 0,69 | 0,38 | 0,49 | 0,21 | 0,16 |
| inspection_40 ⚠ | 1 | 5 | 1 | 0 | 3 | 2 | 0,25 | 1,00 | 0,40 | 0,60 | 0,40 |
| inspection_47 | 31 | 0 | 24 | 7 | 0 | 0 | 1,00 | 0,77 | 0,87 | — | — |
| old_defect_folder | 7 | 0 | 6 | 1 | 0 | 0 | 1,00 | 0,86 | 0,92 | — | — |
| old_video_1_20240617 | 0 | 14 | 0 | 0 | 14 | 0 | — | — | — | 1,00 | — |
| old_video_2_20240617 | 0 | 16 | 0 | 0 | 2 | 14 | — | — | — | 0,12 | — |
| old_video_3_20240617 | 0 | 5 | 0 | 0 | 0 | 5 | — | — | — | 0,00 | — |
| old_video_4_20240617 | 0 | 6 | 0 | 0 | 1 | 5 | — | — | — | 0,17 | — |

**Theo lượt — 4B point**

| Lượt | Ảnh lỗi | Ảnh tốt | TP | FN | FP | TN | Precision | Recall (TPR) | F1 | Báo nhầm (FPR) | TPR − FPR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| inspection_04 | 13 | 14 | 10 | 3 | 4 | 10 | 0,71 | 0,77 | 0,74 | 0,29 | 0,48 |
| inspection_05 | 17 | 18 | 9 | 8 | 6 | 12 | 0,60 | 0,53 | 0,56 | 0,33 | 0,20 |
| inspection_09 | 0 | 6 | 0 | 0 | 3 | 3 | — | — | — | 0,50 | — |
| inspection_15 | 0 | 18 | 0 | 0 | 5 | 13 | — | — | — | 0,28 | — |
| inspection_19 | 47 | 18 | 23 | 24 | 0 | 18 | 1,00 | 0,49 | 0,66 | 0,00 | 0,49 |
| inspection_20 | 17 | 0 | 12 | 5 | 0 | 0 | 1,00 | 0,71 | 0,83 | — | — |
| inspection_29 | 24 | 19 | 8 | 16 | 6 | 13 | 0,57 | 0,33 | 0,42 | 0,32 | 0,02 |
| inspection_40 ⚠ | 1 | 5 | 1 | 0 | 0 | 5 | 1,00 | 1,00 | 1,00 | 0,00 | 1,00 |
| inspection_47 | 31 | 0 | 18 | 13 | 0 | 0 | 1,00 | 0,58 | 0,73 | — | — |
| old_defect_folder | 7 | 0 | 5 | 2 | 0 | 0 | 1,00 | 0,71 | 0,83 | — | — |
| old_video_1_20240617 | 0 | 14 | 0 | 0 | 12 | 2 | — | — | — | 0,86 | — |
| old_video_2_20240617 | 0 | 16 | 0 | 0 | 1 | 15 | — | — | — | 0,06 | — |
| old_video_3_20240617 | 0 | 5 | 0 | 0 | 1 | 4 | — | — | — | 0,20 | — |
| old_video_4_20240617 | 0 | 6 | 0 | 0 | 1 | 5 | — | — | — | 0,17 | — |

**Theo lượt — 2B box**

| Lượt | Ảnh lỗi | Ảnh tốt | TP | FN | FP | TN | Precision | Recall (TPR) | F1 | Báo nhầm (FPR) | TPR − FPR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| inspection_04 | 13 | 14 | 13 | 0 | 14 | 0 | 0,48 | 1,00 | 0,65 | 1,00 | 0,00 |
| inspection_05 | 17 | 18 | 16 | 1 | 17 | 1 | 0,48 | 0,94 | 0,64 | 0,94 | 0,00 |
| inspection_09 | 0 | 6 | 0 | 0 | 6 | 0 | — | — | — | 1,00 | — |
| inspection_15 | 0 | 18 | 0 | 0 | 17 | 1 | — | — | — | 0,94 | — |
| inspection_19 | 47 | 18 | 47 | 0 | 18 | 0 | 0,72 | 1,00 | 0,84 | 1,00 | 0,00 |
| inspection_20 | 17 | 0 | 16 | 1 | 0 | 0 | 1,00 | 0,94 | 0,97 | — | — |
| inspection_29 | 24 | 19 | 24 | 0 | 19 | 0 | 0,56 | 1,00 | 0,72 | 1,00 | 0,00 |
| inspection_40 ⚠ | 1 | 5 | 1 | 0 | 5 | 0 | 0,17 | 1,00 | 0,29 | 1,00 | 0,00 |
| inspection_47 | 31 | 0 | 31 | 0 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| old_defect_folder | 7 | 0 | 7 | 0 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| old_video_1_20240617 | 0 | 14 | 0 | 0 | 14 | 0 | — | — | — | 1,00 | — |
| old_video_2_20240617 | 0 | 16 | 0 | 0 | 16 | 0 | — | — | — | 1,00 | — |
| old_video_3_20240617 | 0 | 5 | 0 | 0 | 5 | 0 | — | — | — | 1,00 | — |
| old_video_4_20240617 | 0 | 6 | 0 | 0 | 6 | 0 | — | — | — | 1,00 | — |

**Theo lượt — 4B box**

| Lượt | Ảnh lỗi | Ảnh tốt | TP | FN | FP | TN | Precision | Recall (TPR) | F1 | Báo nhầm (FPR) | TPR − FPR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| inspection_04 | 13 | 14 | 13 | 0 | 11 | 3 | 0,54 | 1,00 | 0,70 | 0,79 | 0,21 |
| inspection_05 | 17 | 18 | 14 | 3 | 17 | 1 | 0,45 | 0,82 | 0,58 | 0,94 | -0,12 |
| inspection_09 | 0 | 6 | 0 | 0 | 4 | 2 | — | — | — | 0,67 | — |
| inspection_15 | 0 | 18 | 0 | 0 | 13 | 5 | — | — | — | 0,72 | — |
| inspection_19 | 47 | 18 | 37 | 10 | 6 | 12 | 0,86 | 0,79 | 0,82 | 0,33 | 0,45 |
| inspection_20 | 17 | 0 | 16 | 1 | 0 | 0 | 1,00 | 0,94 | 0,97 | — | — |
| inspection_29 | 24 | 19 | 23 | 1 | 18 | 1 | 0,56 | 0,96 | 0,71 | 0,95 | 0,01 |
| inspection_40 ⚠ | 1 | 5 | 1 | 0 | 5 | 0 | 0,17 | 1,00 | 0,29 | 1,00 | 0,00 |
| inspection_47 | 31 | 0 | 31 | 0 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| old_defect_folder | 7 | 0 | 7 | 0 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| old_video_1_20240617 | 0 | 14 | 0 | 0 | 14 | 0 | — | — | — | 1,00 | — |
| old_video_2_20240617 | 0 | 16 | 0 | 0 | 7 | 9 | — | — | — | 0,44 | — |
| old_video_3_20240617 | 0 | 5 | 0 | 0 | 4 | 1 | — | — | — | 0,80 | — |
| old_video_4_20240617 | 0 | 6 | 0 | 0 | 3 | 3 | — | — | — | 0,50 | — |

### 4.1 train_dev — 296 ảnh (157 lỗi / 139 tốt), 127 nhóm, 14 lượt
| Model · dạng | TP | FP | FN | TN | P | R (TPR) | F1 | Báo nhầm ảnh tốt (FPR) | TPR − FPR | KTC 95 % F1 (nhóm) | Giây / ảnh |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2B · point | 95 | 46 | 62 | 93 | 0,674 | 0,605 | 0,638 | 0,331 | **0,27** | 0,51–0,72 | 0,60 |
| 4B · point | 86 | 39 | 71 | 100 | 0,688 | 0,548 | 0,610 | 0,281 | **0,27** | 0,49–0,70 | 1,07 |
| 2B · box | 155 | 137 | 2 | 2 | 0,531 | 0,987 | 0,690 | **0,986** | 0,00 | 0,50–0,80 | 1,93 |
| 4B · box | 142 | 102 | 15 | 37 | 0,582 | 0,905 | 0,708 | 0,734 | 0,17 | 0,54–0,80 | 2,83 |
| *Mốc: luôn trả lời "có lỗi"* | 157 | 139 | 0 | 0 | 0,530 | 1,000 | **0,693** | 1,000 | 0,00 | — | — |
- Trả lời hỏng: 2 / 1.184 lượt (2B box). VRAM đỉnh 4.437 MB (2B), 3.573 MB (4B nf4).
- **Đọc đúng bảng:** tập có 53 % ảnh lỗi nên F1 cao không có nghĩa — "luôn nói có lỗi" đã được F1 0,69. Chỉ số phân biệt là **TPR − FPR**: 0 = đoán mò, 1 = hoàn hảo. Point ~0,27; box 2B = 0 (báo lỗi trên mọi ảnh).
- Cấp nhóm: recall nhóm lỗi 0,90–1,00 nhưng F1 nhóm thấp (0,27–0,47) vì 107 nhóm ảnh tốt hay bị báo ít nhất 1 ảnh.

![Hình 1 — TPR (bắt được ảnh lỗi) theo FPR (báo nhầm ảnh tốt), train_dev 296 ảnh. Càng gần góc trên-trái càng tốt; đường chéo = đoán mò. Point cách đường chéo ~0,27; box 2B nằm trên đường chéo](figs/fig1_tpr_fpr.png)

### 4.2 Theo lượt (point; recall ảnh lỗi / báo nhầm ảnh tốt)
![Hình 2 — recall và báo nhầm theo lượt (insp NN = inspection_NN), dạng point (2B xanh, 4B cam). Số trên cột = đúng / tổng ảnh; cột mờ gạch chéo = lượt < 5 ảnh (insp 40 recall 1 / 1) — không đọc là tốt](figs/fig2_by_run_point.png)

Số đếm thật (bắt được / ảnh lỗi · báo nhầm / ảnh tốt):
| Lượt | Ảnh lỗi (nhóm) | Ảnh tốt | 2B point | 4B point |
|---|---|---|---|---|
| inspection_04 | 13 | 14 | 9 / 13 · 5 / 14 | 10 / 13 · 4 / 14 |
| inspection_05 | 17 | 18 | 6 / 17 · 5 / 18 | 9 / 17 · 6 / 18 |
| inspection_09 | 0 | 6 | — · 3 / 6 | — · 3 / 6 |
| inspection_15 | 0 | 18 | — · 6 / 18 | — · 5 / 18 |
| inspection_19 | 47 | 18 | 27 / 47 · 3 / 18 | 23 / 47 · 0 / 18 |
| inspection_20 | 17 | 0 | 13 / 17 · — | 12 / 17 · — |
| inspection_29 | 24 | 19 | 9 / 24 · 4 / 19 | 8 / 24 · 6 / 19 |
| **inspection_40** | **1** (1 nhóm) | 5 | **1 / 1** · 3 / 5 | **1 / 1** · 0 / 5 |
| **inspection_47** | **31 (2 nhóm)** | **0** | 24 / 31 · — | 18 / 31 · — |
| old_defect_folder | 7 | 0 | 6 / 7 · — | 5 / 7 · — |
| **old_video_1** | 0 | 14 | — · **14 / 14** | — · **12 / 14** |
| old_video_2 / 3 / 4 | 0 | 16 / 5 / 6 | — · 2 / 16 · 0 / 5 · 1 / 6 | — · 1 / 16 · 1 / 5 · 1 / 6 |
- **2B hay 4B:** không bên nào hơn rõ — 2B bắt nhiều hơn (95 vs 86 ảnh lỗi) nhưng báo nhầm nhiều hơn (46 vs 39 ảnh tốt); TPR − FPR cùng 0,27; KTC F1 chồng nhau (0,51–0,72 vs 0,49–0,70); theo lượt mỗi lượt một bên hơn, số ảnh quá ít. Nếu phải chọn: **2B** (chất lượng như nhau, nhanh gấp ~2: 0,6 vs 1,1 s / ảnh).
- **insp 40 "100 %" không có ý nghĩa:** chỉ **1 ảnh lỗi** trong train_dev.
- **insp 47 cao vì ít lỗi:** 31 ảnh nhưng chỉ **2 lỗi vật lý** (14 + 17 khung gần giống nhau) → trúng một khung thường trúng nhiều khung; **0 ảnh tốt** → không biết lượt này có báo nhầm không (Qwen báo "có lỗi" mọi ảnh thì recall vẫn cao).
- **Đáng chú ý thật: old_video_1 báo nhầm 14 / 14 (2B), 12 / 14 (4B)** — video nền đất / xe tải / xe cẩu → nhiều khả năng **nền làm Qwen tưởng có lỗi** (V3) → hướng cải thiện 1 (crop quanh dây cáp) nên thử trước.
- insp 05 / 29: Qwen chỉ bắt 35–53 % ảnh lỗi — thấp hơn trung bình.

### 4.3 Mẫu 50 ảnh (slide 3 "~50 images") — cùng xu hướng
2B point P 0,68 / R 0,68 / báo nhầm 0,32 · 4B point 0,62 / 0,52 / 0,32 · 2B box R 1,00 / báo nhầm 0,96 · 4B box 0,92 / 0,64.

### 4.4 Ví dụ (mẫu 50 ảnh, Qwen 2B)
![Hình 3 — vòng / khung đỏ = đề xuất của Qwen 2B. Mỗi ô ghi: loại (TP / FN / FP / TN) · model + dạng · nhãn khách · lượt + khung · tên tệp gốc. Hàng trên: point (TP / FN / FP). Hàng dưới: TN point; box trên ảnh tốt và ảnh lỗi — box khoanh cả sợi cáp](figs/fig3_examples_2b.png)

| Ô | Loại | Model · dạng | Nhãn khách | Tệp gốc (`data/clean/LineVue_v1/`) |
|---|---|---|---|---|
| 1 | TP | Qwen 2B · point | anomaly | `anomaly/val_anomaly_new_inspection_04_unspecified_f00076893_001160.jpg` |
| 2 | FN | Qwen 2B · point | anomaly | `anomaly/val_anomaly_new_inspection_29_unspecified_f00011935_000142.jpg` |
| 3 | FP | Qwen 2B · point | good | `good/val_normal_new_inspection_15_unspecified_f00007589_000908.jpg` |
| 4 | TN | Qwen 2B · point | good | `good/val_normal_new_inspection_04_unspecified_f00008796_000978.jpg` |
| 5 | FP box | Qwen 2B · box | good | `good/val_normal_new_inspection_04_unspecified_f00008796_000978.jpg` |
| 6 | TP box | Qwen 2B · box | anomaly | `anomaly/val_anomaly_new_inspection_04_unspecified_f00076893_001160.jpg` |
- **Box khoanh nguyên sợi cáp** trên cả ảnh tốt (f8796) lẫn ảnh lỗi (f76893) → box trả lời "đây là dây cáp", không phải "đây là lỗi" → giải thích FPR 0,99 (V0 nhìn hình; chưa đếm trên toàn tập).
- Point: TP f76893 điểm nằm ở mép cáp sát thanh kẹp; FP f7589 điểm trên thân cáp ảnh tốt. **Chưa kiểm** điểm có trúng đúng vết lỗi không (LineVue chưa có box — FID-011 §3).
- Hình sinh bằng [fig_exp017.py](fig_exp017.py). Mọi ô là **Qwen 2B**; ảnh gốc thu nhỏ 640 × 360, không chỉnh khác. Tệp gốc (`data/clean/LineVue_v1/`): f76893 = `anomaly/val_anomaly_new_inspection_04_unspecified_f00076893_001160.jpg` · f11935 = `anomaly/val_anomaly_new_inspection_29_unspecified_f00011935_000142.jpg` · f7589 = `good/val_normal_new_inspection_15_unspecified_f00007589_000908.jpg` · f8796 = `good/val_normal_new_inspection_04_unspecified_f00008796_000978.jpg`. train_dev gồm **cả** 157 ảnh lỗi + 139 ảnh tốt → hình chọn đủ TP / FN / FP / TN.

![Hình 4 — Andy khoanh xanh (#597) trên chính 6 ô của Hình 3 (cùng thứ tự, cùng tệp gốc như bảng trên): "theo mắt tôi thấy có slight scratch hay dirty nhẹ" — trên cả ảnh lỗi lẫn ảnh tốt (ô 3 f7589, ô 4–5 f8796)](figs/andy_markup_fig3_slight_marks.png)
- **Andy (#597) thấy vết sước / bẩn nhẹ trên cả 6 ô**, kể cả **2 ảnh khách gắn `good`** (f7589, f8796). Cùng với f670 (ảnh `anomaly` chỉ có sước rất nhẹ, #539) → **vết nhẹ có ở cả hai nhãn**; khách tách `anomaly` / `good` theo một tiêu chí mức độ mà ta chưa biết.
- Hệ quả: (1) một phần "báo nhầm" của Qwen trên ảnh tốt có thể là Qwen **thấy đúng vết nhẹ** nhưng khách không tính là lỗi; (2) zero-shot "defect on the cable" không biết **ngưỡng mức độ** của khách → TPR − FPR thấp là hợp lý; (3) **câu 1 / 2 gửi James** (nghĩa `anomaly` / `good`) là then chốt — cần tiêu chí mức độ hoặc ví dụ ranh giới.
- Điểm đỏ của Qwen ở f76893 / f7589 **không nằm trong** các vòng xanh của Andy (V0 nhìn hình) — Qwen chưa chỉ đúng chỗ vết Andy thấy.

### 4.5 So với EXP-014 (Hydro): point vẫn hơn box
EXP-014 chạy trên **Hydro** (không phải LineVue); EXP-017 là lần đầu Qwen chạy trên ảnh LineVue. Hai lần **chấm khác cách** (vị trí vs cấp ảnh) → chỉ so xu hướng.

**Cấu hình hai thí nghiệm** (V0 — đọc `config.yaml` + README của từng EXP):
| Mục | [EXP-014](../LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/README.md) | EXP-017 (thí nghiệm này) |
|---|---|---|
| Tiêu đề | Qwen3-VL 2B / 4B tìm lỗi **không chia lớp** (box + point) trên hydro_sim gold v1 | Qwen3-VL 2B / 4B zero-shot **không lớp** trên ảnh **LineVue thật**, chấm cấp ảnh theo nhãn khách |
| Ngày chạy | 2026-10-17 00:48 → 01:45 UTC | 2026-10-17 16:27 → 17:06 UTC (RUN_HISTORY: mẫu 50 16:27–16:34, train_dev 16:34–17:06) |
| Pipeline | ảnh → **Qwen** (zero-shot, không train) → JSON point / box → chấm. **Không** SAM 3, **không** model train | giống hệt: ảnh → **Qwen** → JSON point / box → chấm. **Không** SAM 3, **không** train |
| Dataset | Hydro-Québec CableInspect-AD (LVL-DS-001, công khai), **gold v1: 289 khung / 494 box lỗi chuyên gia** (7 lớp gộp thành 1) | LineVue (LVL-DS-002, khách), bộ sạch v1, **train_dev: 296 ảnh (157 `anomaly` / 139 `good`), 127 nhóm, 14 lượt** + mẫu 50 ảnh |
| Nhãn dùng chấm | box chuyên gia (vị trí lỗi) | nhãn cấp ảnh của khách (`anomaly` / `good`) — **không có vị trí** |
| Model | `Qwen/Qwen3-VL-2B-Instruct` fp16 · `Qwen/Qwen3-VL-4B-Instruct` nf4 4-bit | giống hệt |
| Prompt | point: *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."* · box: *"Locate every defect on the cable in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "defect"}]. If there is none, output []."* | **giống hệt** (Claude đặt, không từ khách) |
| Cài đặt sinh | `do_sample = false`, `max_new_tokens` 512, `max_pixels` 1.016.064, toạ độ `rel1000` | giống hệt |
| Đầu ra | point (x, y) / box (x1, y1, x2, y2) mỗi khung, 2 câu hỏi riêng | giống hệt |
| Số lượt | 289 × 2 dạng × 2 model = 1.156 | 296 × 2 × 2 = 1.184 |
| Cách chấm | **vị trí**: box khớp khi IoU ≥ 0,3; point khớp khi nằm trong box gold; ghép 1–1 Hungarian; KTC bootstrap theo lỗi vật lý | **cấp ảnh**: ảnh "có lỗi" = ≥ 1 đề xuất đọc được; so nhãn khách; KTC bootstrap theo nhóm khung |
| Trả lời hỏng | 2B box 11 / 289 · 2B point 21 / 289 · 4B 0 | 2B box 2 / 296 · còn lại 0 |

**Kết quả hai thí nghiệm:**
| | EXP-014 · Hydro 289 khung, box chuyên gia — chấm **vị trí** | EXP-017 · LineVue 296 ảnh, nhãn khách — chấm **cấp ảnh** |
|---|---|---|
| 2B · point | P 0,66 / R 0,38 / F1 **0,49** | bắt 61 %, báo nhầm 33 % → TPR − FPR **0,27** |
| 2B · box | P 0,41 / R 0,27 / F1 **0,33** | bắt 99 %, báo nhầm 99 % → **0,00** |
| 4B · point | P 0,60 / R 0,38 / F1 0,46 | bắt 55 %, báo nhầm 28 % → **0,27** |
| 4B · box | P 0,36 / R 0,22 / F1 0,28 | bắt 90 %, báo nhầm 73 % → **0,17** |
| Kết luận | **point > box** | **point > box** |
- Trên LineVue F1 của box (0,69–0,71) **trông cao hơn** point (0,61–0,64) — ảo: box báo "có lỗi" gần như mọi ảnh, tập có 53 % ảnh lỗi nên đoán "có lỗi" đã được F1 0,69.
- Vì sao box kém: box của Qwen **khoanh nguyên sợi cáp** (Hình 3) — trên Hydro cũng thấy box chứa cả sợi cáp (RPT-012 L5).

## 5. Kết luận
- C0 **ĐẠT**; C1 báo đủ.
- **Qwen3-VL 2B / 4B zero-shot với prompt "defect on the cable" không đủ để tự nhận ra ảnh lỗi LineVue:** dạng point bắt ~55–60 % ảnh lỗi nhưng kêu nhầm ~30 % ảnh tốt (chỉ hơn đoán mò một ít); dạng box gần như báo lỗi mọi ảnh. 4B không hơn 2B.
- Khớp với Hydro (Qwen 2B F1 30,6 vs GPT-6 Astra 72,1, RPT-002): **khoảng cách là do cỡ / năng lực model**, không phải do cách làm zero-shot.

## 6. Đánh giá, bài học
- Box zero-shot của Qwen nhỏ **khoanh nguyên sợi cáp** (Hình 3) → không dùng box để quyết "ảnh có lỗi"; nếu dùng Qwen, dùng point.
- Hướng cải thiện theo thứ tự công ít → nhiều (đề xuất, V3): (1) **crop quanh dây cáp** (D-09) rồi hỏi lại — loại thanh kẹp / nền; (2) **phát hiện bất thường học ảnh tốt** (EfficientAD / PatchCore, `.venv-ad` đã cài, FID-011 bước C) — không cần prompt, học đúng "cáp bình thường" của khách; (3) hỏi **"ảnh này có lỗi trên cáp không: yes / no"** trước khi hỏi vị trí; (4) model lớn hơn (Qwen 8B lượng tử hoá — VRAM 6 GB là giới hạn; hoặc GPU lớn hơn).
- Mọi số theo **nhãn khách**; nhãn `anomaly` lẫn vết rất nhẹ (f670) nên một phần "bỏ sót" có thể không phải lỗi chất lượng; ảnh `good` cũng có vết nhẹ (Hình 4).
- **Prompt mô tả chi tiết hơn có tốt hơn không?** (Andy #598) — **chưa biết, phải đo**; bằng chứng hiện có nghiêng về "không": trên Hydro, prompt **cụ thể theo loại lỗi** (EXP-002 / 004, 7 câu "broken strand on the cable"…) cho F1 **0,07–0,13**, precision 0,04–0,08 — Qwen nhỏ **chiều theo câu hỏi**, chỉ ra lỗi cả khi loại đó không có; prompt chung "defect on the cable" (EXP-014) đạt 0,49. Khác biệt: lần tới thử **một câu** liệt kê loại lỗi (C1) và thêm **mức độ** "only clear damage, ignore light dirt or faint scratches" (C2) — mô hình nhỏ thường **không làm theo câu phủ định** tốt (V3). Đề xuất: thử C1 / C2 **rẻ trên mẫu 50 ảnh**; ưu tiên A (yes / no) và B (crop cáp) — EXP-018.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.8 | 2026-10-17 | Sửa nhỏ (Andy tin #666): dòng §0 "Phương án / biến thể" theo sơ đồ mã RPT-015; Word `report_v1.8.docx`; không đổi số / kết luận |
| v1.0 | 2026-10-17 | Kế hoạch APPROVED (Andy #585 "viết lại fid cập nhật tôi duyệt và chạy ngay" + #586 "chỉ dùng qwen") |
| v1.1 | 2026-10-17 | DONE — chạy sample50 + train_dev (2 model × 2 dạng, 1.184 lượt); kết quả §0 / §4–6; Word `report_v1.1.docx` |
| v1.7 | 2026-10-17 | Andy #600 (insp 40 trông rất cao; insp là gì; cần master table): §4.0 **bảng tổng** (insp NN ghi rõ là suy luận từ tên tệp, #601; sửa dòng chèn bị mất backtick) TP / FN / FP / TN / P / R / F1 / FPR / TPR − FPR — tổng + theo lượt cho 4 cấu hình (`summary_table.py`), ⚠ lượt < 5 ảnh; Hình 2 ghi đúng / tổng trên cột + làm mờ lượt < 5 ảnh; giải thích "insp NN"; Word `report_v1.7.docx` |
| v1.6 | 2026-10-17 | Andy #599: Hình 3 mỗi ô ghi tên tệp gốc + nhãn khách + lượt / khung + model / dạng (truy vết) + bảng 6 ô; Hình 4 ghi rõ cùng 6 ô; §6 nhận xét "prompt chi tiết hơn" (#598); Word `report_v1.6.docx` |
| v1.5 | 2026-10-17 | §4.4: tệp gốc 4 ảnh ví dụ (Andy #596) + **Hình 4** Andy khoanh xanh vết nhẹ trên cả ảnh tốt (#597) + hệ quả; Word `report_v1.5.docx` |
| v1.4 | 2026-10-17 | Andy #593 "ghi bổ sung… tiêu đề thử nghiệm và pipeline, dataset, prompt, đầu ra": §4.5 thêm bảng cấu hình EXP-014 vs EXP-017 (tiêu đề, ngày, pipeline, dataset, nhãn chấm, model, prompt, cài đặt, đầu ra, số lượt, cách chấm, trả lời hỏng); Word `report_v1.4.docx` |
| v1.3 | 2026-10-17 | Andy #592 "đưa vào báo cáo" (#589–#591): §3 nguồn prompt (Claude đặt) + dữ liệu chỉ train_dev; §4.2 bảng số đếm theo lượt + 2B vs 4B + giải thích insp 40 / 47 / old_video_1; §4.5 so EXP-014 point vs box; Word `report_v1.3.docx` |
| v1.2 | 2026-10-17 | Andy #588 "báo cáo có hình ảnh và chuẩn báo cáo": thêm `figs/` 3 hình (`fig_exp017.py`: TPR–FPR, theo lượt, ví dụ có điểm / box) + §4.4 nhận xét box khoanh cả cáp; Word `report_v1.2.docx` có hình (thay v1.1) |
