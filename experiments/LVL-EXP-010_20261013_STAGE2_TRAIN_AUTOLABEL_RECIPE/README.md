# LVL-EXP-010 — FID-007 §3.7 bước 2: train lại theo công thức Auto_Label trên TRAIN v3 (box RF-DETR Small 7 lớp + mask Mask2Former + cờ RF-DETR-Seg), nháp box + point + OBB
ID: LVL-EXP-010 | Version: v1.2 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-ST2-001 / 002 (SL2-2a *"Train model v1 — On all verified labels"*, SL2-2b *"boxes and masks"*) · LVL-FID-007 **v1.1** §3.7 bước 2 + §3.2b A1–A7, A9, A10 · quyết định 33, 34, 35 · [LVL-REF-003](../../docs/records/references/LVL-REF-003_20261013_AUTO_LABEL_KET_QUA_VA_CHECKPOINT.md) · EXP-007 (thử khô `rfdetr` 1.8.3 ĐẠT) · Q15 = A
Owner: Andy Phan | Author: Claude | Chạy: **XONG** 2026-10-14 10:58 (2 tiến trình, §3) — README APPROVED (Andy #369 / #370); báo cáo Word [report_v1.2.docx](report_v1.2.docx)

> Model **chỉ nội bộ hydro_sim** (Hydro CC BY-NC-SA 4.0; Mask2Former Q15 = A). Khởi tạo **chỉ từ trọng số COCO công khai** (RF-DETR Small, Mask2Former Swin-T COCO) — **không** khởi tạo từ checkpoint Auto_Label (đã thấy 197 khung gold → rò). TRAIN v3 dùng nhãn chuyên gia → đo **trần** (FID-007 §3.7 cảnh báo).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Model Stage 2 v1 của LVL theo công thức tốt nhất Auto_Label, chấm sạch trên gold v1 đủ 289 khung; so mốc Stage 1 tốt nhất có box (đóng băng) và đặt cạnh mốc EXP-009 |
| Chỉ số | **Cổng (FID-007 §3.5):** box F1 @ IoU 0,3 **có xét lớp**, gộp vi mô · báo kèm: box F1 không xét lớp · **point** (A9) theo thước EXP-004 + point trong mask gold · mask IoU G1 + clDice / Boundary IoU / phủ ≥ 90 % (A5) · **OBB** IoU xoay, F1 theo lớp (A10, FID-005 §3.6) · tất cả **theo lớp + theo seed** |
| Đầu vào | TRAIN v3 3.296 khung (nhánh box: mọi khung; nhánh mask: 454 khung đủ mask + khung sạch — T10); train-val tách **từ TRAIN theo đơn vị** (FID-009 §3.2b) để chọn epoch / ngưỡng / ngưỡng cờ |
| Đầu ra | 3 seed × (box Small 7 lớp + Mask2Former) + 1 seed RF-DETR-Seg cờ; hồ sơ model FID-007 §3.3; nháp T6 v1.1 (box + point + mask G1 + cờ) trên gold |
| Độ chính xác | Gold 289 khung, 3 seed: **box F1 có xét lớp 0,641–0,655** (P 0,73–0,81 · R 0,54–0,57) · không xét lớp 0,70 · point 0,42–0,60. Theo lớp (trung vị): welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · long scratch 0,18 · bent 0,00 |
| Ổn chưa | **ĐẠT C0–C3.** Ô 16 mô phỏng trên gold v2: **KEPT cả 3 seed** vs mốc Stage 1 tốt nhất có box (gộp 0,097 → 0,641–0,655, KTC Δ [0,40; 0,62]); theo lớp chỉ deposit đủ ≥ 5 nhóm (OK), 6 lớp `INSUFFICIENT_CLASS_EVIDENCE`. **Chưa ghi sổ `record_keep`** (cần Andy) |
| So với model nào | Mốc Stage 1 tốt nhất có box (EXP-002 / 003, **đóng băng trước khi chấm**, ghi "chọn trên decision gold") · mốc EXP-009 trên 44 khung sạch (tham khảo) |
| Cải thiện | Đường học §3.6 (bước 3), lỗi dài (bước 4), đo công sửa (bước 6) |

## 1. Công thức (V1 Auto_Label, REF-003)
| Nhánh | Model | Công thức | Thời gian Auto_Label (V0) → ước LVL (V3, tuyến tính theo số khung) |
|---|---|---|---|
| Box | RF-DETR **Small**, **7 lớp** (Auto_Label: 1 lớp) | 15 epoch, batch 2 × accum 8, lr 1e-4, `best_total` (CAL-EXP-081 §2) | 1 giờ 43 / 2.514 khung → **~2 giờ 15 / seed** |
| Mask | Mask2Former Swin-T COCO-instance | 20 epoch, đánh giá mỗi 4 epoch trên **train-val**, input 1024 × 576 (CAL-EXP-033 run B) | 86 phút / 433 khung → **~1 giờ 30 / seed** |
| Cờ | RF-DETR-Seg Small | 20 epoch (CAL-EXP-031) | 63 phút → **~1 giờ 05**, 1 seed |
Ghép G1 + point A9 + cờ như EXP-009 §1 bước 2–4. **Tổng 3 seed ~12 giờ** (qua đêm), 1 seed ~4 giờ 50. Một việc GPU một lúc, không chạy job đọc dữ liệu song song (bài học CAL CA-096).

## 2. Tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Kiểm rò `stage2.train()` (T2 / T13): 0 khung gold / TEST, 0 đơn vị chung; báo cáo rò §3.1 · khởi tạo qua `check_pretrain` (COCO công khai) | 0 vi phạm |
| C1 | 3 seed chạy hết, 0 OOM, VRAM ≤ 5,5 GB | đạt |
| C2 | Chấm gold **một lần cho ứng viên cuối** (FID-007 §3.5), `gold_decision_max_reads` = 5 ghi sổ | đúng |
| C3 | Hợp đồng nháp T6 v1.2: box + point + `point_source` + mask G1 / `none` + `obb` + cờ | 100 % |
| Kết quả | Báo trung vị + khoảng 3 seed; luật giữ ô 16 (KTC Δ ghép cặp theo đơn vị, lớp < 5 nhóm `INSUFFICIENT_CLASS_EVIDENCE`) — đây là **mô phỏng** quyết định v1 vs mốc Stage 1 | mô tả |

## 3. Chạy
Hai tiến trình (cùng code, cùng tham số [config.yaml](config.yaml)):
- **Tiến trình 1** — `run_exp.py LVL-EXP-010 -- python exp010.py` (2026-10-13 11:53 → dừng 2026-10-14 08:38, Andy #409 "chọn 1"): box RF-DETR Small 3 seed ✓ · Mask2Former s0 ✓ · s1 ✓ · s2 dừng ở epoch 2. Từ Mask2Former s0 epoch 9, mỗi epoch ~430 → ~1.200 s: **VRAM tràn sang shared memory** (812 MB, V0 perf counter; ứng dụng desktop chiếm VRAM) — PyTorch giữ vùng đã cấp nên không tự hồi phục. Không có dòng RUN_HISTORY (dừng tay).
- **Tiến trình 2** — `--stage m2f` (s0 / s1 có `best` → bỏ qua; s2 train lại: **192 s / epoch**, shared 80 MB) → `--stage rfseg` (lần 1 lỗi `UnicodeEncodeError` cp1252 do Claude khởi chạy thiếu `PYTHONIOENCODING=utf-8`; chạy lại có biến môi trường) → `--stage eval`. [RUN_HISTORY.jsonl](RUN_HISTORY.jsonl), [RUN_INFO.json](RUN_INFO.json) (= lượt eval, mã 0). `git_dirty: true` (sổ / báo cáo chưa commit; code EXP-010 không đổi từ `ebb0f62`).
- `results/train_full.json`: tiến trình 2 ghi "skipped" đè m2f s0 / s1 → khôi phục từ `runs/LVL-EXP-010/train_full_proc1_backup_20261014.json` (sha256 B336C8FD…), ghi `_merge_note`.
- Nháp gold: `runs/LVL-EXP-010/full/drafts_gold_s<k>.jsonl` (ngoài git). Kết quả: [results/eval_full.json](results/eval_full.json), [results/keep_o16.json](results/keep_o16.json) ([keep_o16.py](keep_o16.py), 0 GPU).

## 4. Kết quả (V0)
| Seed | Ngưỡng (chọn trên train-val) | Nháp | Box có xét lớp P / R / **F1** | Box không xét lớp F1 | Point F1 | 44 khung sạch (không xét lớp) | Δ vs Stage 1 2B [KTC] |
|---|---|---|---|---|---|---|---|
| 0 | 0,35 | 349 | 0,79 / 0,56 / **0,655** | 0,705 | 0,603 | 0,626 | +0,58 [0,43; 0,64] |
| 1 | 0,35 | 327 | 0,81 / 0,54 / **0,648** | 0,704 | 0,592 | 0,576 | +0,58 [0,41; 0,64] |
| 2 | 0,30 | 386 | 0,73 / 0,57 / **0,641** | 0,700 | 0,423 | 0,672 | +0,57 [0,42; 0,62] |

Mốc Stage 1 (cùng gold, có xét lớp, `stage1_baseline_box_class_aware`): Qwen 2B 0,073 · 4B 0,093. Mốc EXP-009 (checkpoint Auto_Label, 44 khung sạch, không xét lớp): 0,64 — EXP-010 0,58–0,67 trên **cùng** 44 khung → công thức tái lập được.

![Box F1 theo lớp: Stage 1 vs EXP-010](figs/fig1_per_class.png)

- **Theo lớp** ([figs/fig1_per_class.png](figs/fig1_per_class.png)): tăng mạnh ở spaced (0,02 → 0,83), broken (0,20 → 0,75), crushed (0,06 → 0,55), deposit (0,15 → 0,62), welded (0,49 → 0,89). **Còn yếu:** long scratch 0,18 (lỗi dài / mảnh), bent 0,00 (1 nhóm lỗi trên gold, 99 nhãn train).
- **Đầu ra** ([figs/fig2_outputs.png](figs/fig2_outputs.png)): precision 0,73–0,81 > mức hoà vốn ~0,5 (RPT-011 §5) — nháp đầu tiên nhiều khả năng tiết kiệm công (cần pilot CVAT).
- **Mask** ([figs/fig3_mask.png](figs/fig3_mask.png), khung đủ mask, ít đơn vị → mô tả): welded 0,75 ở cả IoU 0,3 và 0,5 (zero-shot point → SAM 3: 0,54 → 0,08); broken 0,45; spaced 0,45 → 0,26 ở IoU 0,5; bent / long scratch 0.
- **Ví dụ** ([figs/fig4_examples.png](figs/fig4_examples.png), seed 0): spaced / welded tìm đúng; một broken strand bị gán nhầm lớp welded; long scratch box quá rộng, mask rời rạc.
- **Cờ** (`MASK_DISAGREE` / `MASK_SHARED`, seed 0–2): 174 / 169 · 167 / 137 · 238 / 247 trên 349 / 327 / 386 nháp — gắn cho ~half nháp, như EXP-009: dùng xếp ưu tiên, chưa dùng loại nháp.
- **Train** (`train_full.json`): box 2,6–3,0 h / seed (VRAM reserved ≤ 4,70 GB); Mask2Former s0 / s1 5,3 / 6,6 h (tràn VRAM), s2 1,1 h; best epoch 4 / 12 / 4, IoU e2e train-val 0,52 / 0,56 / 0,57; RF-DETR-Seg 1,1 h, 5,27 GB.

**Báo cáo Word:** [report_v1.2.docx](report_v1.2.docx) — hình [fig_exp010.py](fig_exp010.py), Word [make_report.py](make_report.py), số đọc từ `results/`.

## 5. Kết luận
| # | Kết quả |
|---|---|
| C0 | **ĐẠT** — `data_full.json` `leak`: mọi khung train ∈ TRAIN v3, 0 khung gold trong train, 0 đơn vị chung train / train-val, 0 đơn vị chung với VAL / TEST; khởi tạo qua `check_pretrain` (sha256 trọng số COCO ghi trong `train_full.json`) |
| C1 | **ĐẠT** — 3 seed box + Mask2Former + 1 RF-DETR-Seg chạy hết, 0 OOM; VRAM reserved tối đa 5.270 MB ≤ 5,5 GB. Ghi: tràn VRAM sang shared ở tiến trình 1 (chậm, không OOM) |
| C2 | **ĐẠT** — đọc gold quyết định: 1 lần chấm (gold v1, 14/10 14:47) + 1 lần ô 16 (gold v2) ≤ 5; thêm 1 lần thử khô (ghi "THU KHO") và 2 lần đọc minh hoạ cho hình (ghi mục đích); ngưỡng chọn trên train-val |
| C3 | **ĐẠT** — mọi nháp có box + point + `point_source` (seed 0: 348 `mask_ref` + 1 `box_center`) + OBB (348 / 349; 1 nháp không mask → none) |
| Ô 16 | **KEPT cả 3 seed** (mô phỏng); theo lớp chỉ deposit đủ bằng chứng. **Chưa `record_keep`** — chờ Andy |

**Model Stage 2 train trên nhãn đã duyệt mạnh hơn zero-shot ~9× (box F1 có xét lớp 0,65 vs 0,07) trên cùng gold, KTC Δ không chứa 0** — hướng Stage 2 (slide 2) được xác nhận trên hydro_sim. Nhãn TRAIN v3 là nhãn chuyên gia → đây là **trần** (FID-007 §3.7), không phải nhãn qua người sửa nháp.

## 6. Giới hạn
- Theo lớp: 6 / 7 lớp < 5 nhóm đơn vị trên gold → chỉ mô tả. Mask / OBB ít đơn vị hơn nữa.
- Hydro CC BY-NC-SA, Mask2Former Q15 = A → model **chỉ nội bộ hydro_sim**, không dùng cho khách.
- Tiến trình 1 bị chậm (tràn VRAM) không đổi kết quả (cùng code, cùng seed), chỉ đổi thời gian; bài học đưa vào EXP-012 / 013 (`free_vram`).

## 7. Việc tiếp
Andy quyết ghi sổ ô 16 (`record_keep`) · EXP-012 / 013 (đường học, đang chạy) · RPT-009 báo cáo gộp · pilot CVAT đo thời gian sửa nháp EXP-010 · lỗi dài / mảnh (long scratch).

| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-14 | **DONE** — chạy GPU 2 tiến trình (§3), mã 0; §0 / §3–§7 điền (V0 `results/eval_full.json`, `keep_o16.json`); ô 16 KEPT 3 seed (chưa `record_keep`); hình + Word v1.2 (Andy #424 / #425) |
| v1.1 | 2026-10-13 | **APPROVED** — Andy #374: thêm OBB (A10) vào nháp + chỉ số |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #369 "approve cả LVL-FID-007 và exp 009 010" (cổng 3): công thức + tiêu chí C0–C3 chốt như v0.1; GPU chỉ sau adapter + test + thử khô ĐẠT |
| v0.1 | 2026-10-13 | Bản nháp (Andy #362 phương án 3, #364, #365 / #366): công thức Auto_Label trên TRAIN v3, 7 lớp, 3 seed, khởi tạo COCO công khai, nháp box + point. **Chờ** adapter + test + thử khô, rồi Andy duyệt |
