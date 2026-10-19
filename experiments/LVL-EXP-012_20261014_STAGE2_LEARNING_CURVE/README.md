# LVL-EXP-012 — FID-007 §3.7 bước 3: đường học Stage 2 (box RF-DETR Small 7 lớp) — bao nhiêu nhãn đã duyệt thì model đủ dùng → đề xuất N (OPN-02 / OPN-03)
ID: LVL-EXP-012 | Version: v1.3 | Status: DONE | Date: 2026-10-16
Truy vết: SRS-ST1-005 (ô 11 "Enough labels to train?") · SRS-ST2-004 (ô 15 "Retrain due? — N new labels") · OPN-02 / OPN-03 · CT-009 · LVL-FID-007 v1.3 §3.6 + §3.7b bước 9 · EXP-010 (cùng công thức, cùng phép chia train / train-val) · Andy #394
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-012 -- python experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/exp012.py` ([exp012.py](exp012.py), [config.yaml](config.yaml)) → hình + tóm tắt `python` [fig_exp012.py](fig_exp012.py) → Word `python` [make_report.py](make_report.py) | Phần nặng: `runs/LVL-EXP-012/` (ngoài git)

> **Thăm dò, không quyết định.** Chỉ dùng TRAIN v3 (train + train-val của EXP-010); **không đọc gold**, không TEST. Nhãn = nhãn chuyên gia (trần, chưa qua người sửa).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Đo F1 box (có xét lớp) trên **train-val** theo số ảnh có lớp đó trong tập train: 10 → 20 → 50 → 100 → 200 ảnh / lớp, để đề xuất ngưỡng "đủ nhãn để train" (ô 11) và N "đến hạn train lại" (ô 15) — **theo lớp**, kèm số **đơn vị độc lập** |
| Chỉ số | F1 @ IoU 0,3 có xét lớp, theo lớp và gộp, trên 538 khung train-val (cùng EXP-010) · trung vị + khoảng của ≥ 2 seed · số ảnh **và** số đơn vị ở mỗi mức |
| Đầu vào | Tập train EXP-010 (2.162 khung; V0 theo lớp: bent 99 khung / 10 đơn vị · broken 271 / 18 · crushed 196 / 17 · deposit 255 / 20 · long scratch 257 / 15 · spaced 624 / 46 · welded 149 / 9; 769 khung sạch) |
| Đầu ra | Bảng + hình đường học theo lớp; đề xuất N theo lớp / nhóm lớp (không một N chung) |
| So với | EXP-010 (toàn bộ train) = điểm cuối đường |

| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Gộp 7 lớp đạt 0,9 × EXP-010 ở **k200** (~1.600 khung); spaced đủ ~100 ảnh / 9–13 lỗi; broken / welded / deposit ~200 ảnh; long scratch / bent không kết luận — §5 (bổ sung #956, QĐ 57) |

## 1. Cách rút mẫu (chốt trước)
1. Mỗi mức k ∈ {10, 20, 50, 100, 200}: với **mỗi lớp**, rút **theo nhóm đơn vị** (seed) cho tới khi tập có ≥ k khung chứa lớp đó; lớp có ít hơn k khung → lấy hết và ghi `capped` (bent ≤ 99, welded ≤ 149 → mức 200 = toàn bộ). Các mức **lồng nhau** (mức nhỏ ⊂ mức lớn, cùng seed).
2. Khung sạch thêm theo tỉ lệ của tập train đầy đủ (769 / 2.162 ≈ 36 %).
3. Train RF-DETR Small 7 lớp từ COCO công khai, **cùng công thức EXP-010** (15 epoch, batch 2 × 8, lr 1e-4) nhưng **`num_workers: 2`** (B2: nguyên nhân EXP-010 chậm, V1); chọn bản tốt nhất trên train-val như EXP-010.
4. ≥ 2 seed mỗi mức (seed rút mẫu = seed train).

## 2. Tiêu chí (chốt trước)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Mọi khung ∈ train EXP-010; 0 khung train-val / gold / TEST; mức lồng nhau đúng | đạt |
| C1 | Mọi mức × seed chạy hết, 0 OOM | đạt |
| Đề xuất "đủ nhãn" (**chỉ mô tả** — hệ số 0,9 do Claude đặt, không nguồn; diễn giải N gửi James qua CONS sau khi có số, #396) | Mức nhỏ nhất mà F1 lớp ≥ 0,9 × F1 lớp ở EXP-010 (toàn bộ train) **và** khoảng 2 seed không chứa 0; lớp < 5 đơn vị ở mức đó → `không đủ bằng chứng` dù đủ ảnh | — |

**Kiểm rút mẫu trên CPU (2026-10-13, V0, `nested_levels`, chưa train):** tổng khung mỗi mức (seed 0 / 1): k10 98 / 109 · k20 194 / 217 · k50 514 / 492 · k100 963 / 899 · k200 1.641 / 1.576 (gồm ~36 % khung sạch); mức 200 bị `capped` ở bent / crushed / welded. **Phát hiện:** ở k10, 10 ảnh của mỗi lớp chỉ đến từ **1–2 lỗi vật lý** (khung liền nhau cùng video) → trục "ảnh / lớp" che mất số lỗi độc lập; kết quả sẽ báo **cả hai trục** (ảnh và đơn vị) như README §0 đã chốt; nếu Andy muốn mức theo **đơn vị** (vd 1 / 2 / 5 / 10 lỗi / lớp) → mã EXP mới.

## 3. Ước GPU (V3 — chưa đo)
Theo tốc độ Auto_Label (2.514 khung × 15 epoch ≈ 103 phút, `num_workers` 2): mức 10 / 20 / 50 / 100 / 200 ≈ 70 / 140 / 350 / 700 / ≤ 1.400 khung có lỗi + khung sạch → ~1,8 giờ / seed cho cả 5 mức → **~3,5–4 giờ cho 2 seed** (qua đêm). Nếu `num_workers` 2 không nhanh hơn → ~6 giờ. **Cập nhật theo số khung thật (V0 rút mẫu):** ~3.400 khung / seed → ~2,3 giờ / seed → **~4,5–5 giờ cho 2 seed** (nếu `num_workers` 2 không giúp → ~7 giờ).

## 4. Kết quả
**Chạy:** lượt 1 (2026-10-14 15:40 → 21:20 UTC, mã **1** ở k50_s1 — `IndexError` chỉ số lớp 7; và phát hiện chọn nhầm checkpoint EMA epoch 0 ở mức nhỏ) → sửa v1.2 → lượt 2 (2026-10-16 15:33 → 18:34 UTC, **mã 0**; mức đã train chỉ chấm lại). [RUN_INFO.json](RUN_INFO.json) (lượt 2), [RUN_HISTORY.jsonl](RUN_HISTORY.jsonl). `git_dirty: true` — sửa v1.2 của `exp012.py` chưa commit lúc chạy (commit sau ở `de40c67`). Số liệu: [results/curve_full.json](results/curve_full.json) → [results/summary.json](results/summary.json) (sinh bằng `fig_exp012.py`, V0).

**C0** ĐẠT (V0 `curve_full.json` `c0`): cả 2 seed — mọi khung ⊂ train EXP-010, 0 khung train-val, 0 khung gold, các mức lồng nhau. **C1** ĐẠT: đủ 5 mức × 2 seed, lượt 2 mã 0.

![Đường học gộp](figs/fig1_curve_aggregate.png)

| Mức (ảnh / lớp) | 10 | 20 | 50 | 100 | 200 |
|---|---|---|---|---|---|
| Tổng khung s0 / s1 (gồm ~36 % khung sạch) | 98 / 109 | 194 / 217 | 514 / 492 | 963 / 899 | 1.641 / 1.576 |
| **F1 gộp 7 lớp** s0 / s1 (train-val) | 0,31 / 0,31 | 0,42 / 0,29 | 0,52 / 0,53 | 0,60 / 0,61 | **0,66 / 0,68** |
| Checkpoint chọn trên train-val | regular / regular | regular / regular | regular / ema | regular / regular | ema / ema |

Điểm cuối EXP-010 (toàn bộ train 2.162 khung, cùng train-val, 3 seed): F1 gộp **0,72 / 0,69 / 0,72** → 0,9 × trung vị = **0,64** (V0 `eval_full.json` `threshold_sweep_trainval`).

![Đường học theo lớp](figs/fig2_curve_per_class.png)

F1 theo lớp s0 / s1 (ngoặc: số **lỗi độc lập** của lớp trong tập train ở mức đó, thấp nhất–cao nhất 2 seed); cột cuối: mức nhỏ nhất mà **cả 2 seed** ≥ 0,9 × trung vị k200 của lớp:

| Lớp (nhãn train-val) | 10 | 20 | 50 | 100 | 200 | Mức "đủ" |
|---|---|---|---|---|---|---|
| broken strand (60) | 0,05 / 0,03 (1) | 0,44 / 0,26 (2–3) | 0,52 / 0,47 (4–7) | 0,57 / 0,61 (8–10) | 0,62 / 0,66 (12–14) | k200 |
| welded strand (27) | 0,46 / 0,48 (1) | 0,52 / 0,44 (2) | 0,56 / 0,67 (3–4) | 0,67 / 0,74 (7) | 0,78 / 0,82 (9) | k200 (= toàn bộ, `capped`) |
| deposit (99) | 0,00 / 0,33 (1) | 0,25 / 0,04 (2) | 0,62 / 0,63 (5–6) | 0,54 / 0,66 (8–10) | 0,77 / 0,81 (16) | k200 |
| spaced strand (151) | 0,39 / 0,25 (1–2) | 0,52 / 0,32 (1–2) | 0,54 / 0,56 (5–7) | 0,69 / 0,61 (9–13) | 0,67 / 0,61 (15–17) | **k100** |
| crushed (55) | 0,31 / 0,32 (1–2) | 0,33 / 0,19 (2–3) | 0,33 / 0,21 (3–5) | 0,41 / 0,25 (8–10) | 0,37 / 0,62 (17) | chưa đạt (2 seed lệch 0,25 ở k200) |
| long scratch (14) | 0,64 / 0,44 (1) | 0,48 / 0,73 (1–2) | 0,90 / 0,96 (2–4) | 0,97 / 1,00 (7) | 0,93 / 0,97 (12–13) | không đủ bằng chứng (k50 < 5 lỗi) |
| bent strand (5) | 0 / 0 (1) | 0 / 0 (3–4) | 0 / 0 (5–7) | 0 / 0 (10) | 0 / 0 (10) | không học được (F1 = 0 mọi mức) |

## 5. Kết luận
**ĐẠT** — C0, C1 (phép đo hợp lệ). Đề xuất (chỉ mô tả, hệ số 0,9 do Claude đặt, README §2):
1. **Gộp 7 lớp:** đạt 0,9 × EXP-010 ở **k200** (~1.600 khung, mỗi lớp ≤ 200 ảnh / 9–17 lỗi độc lập); k100 (0,60–0,61) chưa đạt. Đường còn đi lên ở k200 → chưa bão hoà.
2. **Theo lớp** (ô 11 "đủ nhãn"): spaced strand đủ ở **~100 ảnh / 9–13 lỗi**; broken, welded, deposit cần **~200 ảnh / 9–16 lỗi**; crushed chưa ổn định; long scratch và bent **không kết luận được** trên train-val (14 và 5 nhãn).
3. **N train lại (ô 15):** trong khoảng đo, thêm nhãn vẫn tăng F1 ở mọi lớp học được → chưa thấy điểm dừng; đề xuất N theo lớp cần thêm mức > 200 hoặc dữ liệu LineVue thật — **chưa đề xuất số N**.

## 6. Đánh giá, bài học
- **Lệch kế hoạch:** README §2 so mỗi lớp với F1 lớp của EXP-010 trên train-val, nhưng EXP-010 chỉ lưu F1 train-val **gộp** (theo lớp chỉ có trên gold) → gộp so với EXP-010, theo lớp so với k200 của chính EXP-012 (ghi trong `summary.json` `rule`).
- **Train-val nhỏ ở vài lớp:** long scratch 14 nhãn, bent 5, welded 27 → số theo lớp này dao động mạnh; long scratch train-val 0,93–0,97 trái ngược gold 0,16–0,20 (EXP-010) → train-val không đại diện cho lớp này.
- **Trục "ảnh" che trục "lỗi":** 10–20 ảnh / lớp chỉ là 1–3 lỗi độc lập (khung liền nhau cùng video) — EXP-013 đo theo số lỗi.
- Ngưỡng chọn trên chính train-val → số **lạc quan như nhau ở mọi mức**: so giữa các mức được, không phải số tuyệt đối. Nhãn = chuyên gia (trần).
- Lượt 1 dừng mã 1 + chọn nhầm checkpoint EMA epoch 0 ở mức nhỏ → sửa v1.2 chấm cả regular + EMA (bài học ghi ở PROJECT_STATUS).

**Báo cáo Word:** [report_v1.3.docx](report_v1.3.docx) ([make_report.py](make_report.py), số đọc từ `results/summary.json`).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.3 | 2026-10-16 | **DONE** — lượt 2 mã 0; §4–§7 điền (Andy #480); `fig_exp012.py` (2 hình + `summary.json`) + `make_report.py` → `report_v1.3.docx` |
| v1.2 | 2026-10-15 | Sửa lỗi (Andy #425 "tiếp", lượt 1 EXP-012 dừng mã 1 ở k50_s1): (a) ở mức nhỏ rfdetr lưu `checkpoint_best_total` = **EMA epoch 0** (gần như chưa train; V0: k10_s0 / k20_s0 dự đoán y hệt, F1 0,054 = nhau) → chấm **cả** `best_regular` và `best_ema` trên train-val, chọn F1 cao hơn (vẫn chọn trên train-val, không gold; ghi `checkpoint_choice`) · (b) bỏ dự đoán chỉ số lớp = 7 (ô "không có vật", gây `IndexError`), đếm `dropped_no_object_preds`. EXP-010 KHÔNG bị ảnh hưởng (V0: `best_total` = EMA epoch 7–11). Mức đã train không train lại, chỉ chấm lại. Không đổi kế hoạch / tiêu chí |
| v1.1 | 2026-10-14 | Sửa nhỏ (Andy #425 "tiếp"): `exp012.free_vram()` — `gc.collect(); torch.cuda.empty_cache()` sau mỗi lần train / chấm (bài học EXP-010: VRAM tràn sang RAM → chậm ~6×). Không đổi kế hoạch / tiêu chí |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #398 "duyệt": kế hoạch + tiêu chí như v0.1; hệ số 0,9 chỉ mô tả; `num_workers: 2` vào `config.yaml` (không viết cứng như `exp010.py:183`) |
| v0.1 | 2026-10-13 | Bản nháp (Andy #391 / #394, bước B1): mức 10 → 200 ảnh / lớp lồng nhau, rút theo đơn vị, ≥ 2 seed, chỉ train-val, `num_workers` 2. **Chờ Andy duyệt** |
