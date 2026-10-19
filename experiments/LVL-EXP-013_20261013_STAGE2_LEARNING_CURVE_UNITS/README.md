# LVL-EXP-013 — FID-007 §3.7 bước 3 (trục thứ 2): đường học Stage 2 theo **số lỗi độc lập** (1 / 2 / 5 / 10 lỗi / lớp) — cần bao nhiêu lỗi khác nhau thì model đủ dùng
ID: LVL-EXP-013 | Version: v1.3 | Status: DONE | Date: 2026-10-18
Truy vết: SRS-ST1-005 (ô 11 "Enough labels to train?") · SRS-ST2-004 (ô 15 "Retrain due? — N new labels") · OPN-02 / OPN-03 · CT-009 · LVL-FID-007 v1.3 §3.6 + §3.7b bước 9 · EXP-012 (trục ảnh — phát hiện k10 = 1–2 lỗi / lớp) · EXP-010 (cùng công thức, cùng train / train-val) · Andy #400 (b) / #401 "chạy hết" → chọn chạy cả A (EXP-012) + B (EXP-013)
Owner: Andy Phan | Author: Claude | Chạy: **xong** 2026-10-16 18:35 → 10-17 00:46 UTC (RUN_INFO, mã 0) — README APPROVED (Andy #402, 2 seed); báo cáo §4–§7 viết 2026-10-18 (#910)

> **Thăm dò, không quyết định.** Chỉ dùng TRAIN v3 (train + train-val của EXP-010); **không đọc gold**, không TEST. Nhãn = nhãn chuyên gia (trần, chưa qua người sửa).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Vì sao có EXP này | EXP-012 rút theo **ảnh / lớp**; kiểm rút mẫu trên CPU (V0, EXP-012 README §2) cho thấy ở k10, 10 ảnh mỗi lớp chỉ đến từ **1–2 lỗi vật lý** (khung liền nhau cùng video) → trục ảnh che mất số lỗi độc lập. Người gán nhãn thật sẽ gặp **lỗi mới**, không phải thêm khung của cùng lỗi → cần trục **lỗi** |
| Mục đích | Đo F1 box (có xét lớp) trên **train-val** theo số **đơn vị (lỗi vật lý) độc lập / lớp** trong tập train: 1 → 2 → 5 → 10 lỗi / lớp; đề xuất ngưỡng "đủ nhãn để train" (ô 11) và N (ô 15) theo **số lỗi**, theo lớp |
| Chỉ số | F1 @ IoU 0,3 có xét lớp, theo lớp và gộp, trên 538 khung train-val (cùng EXP-010 / 012) · trung vị + khoảng của 2 seed · số lỗi **và** số ảnh ở mỗi mức |
| Đầu vào | Tập train EXP-010 (2.162 khung; V0 theo lớp: bent 99 khung / 10 đơn vị · broken 271 / 18 · crushed 196 / 17 · deposit 255 / 20 · long scratch 257 / 15 · spaced 624 / 46 · welded 149 / 9; 769 khung sạch) |
| Đầu ra | Bảng + hình đường học theo lớp (trục lỗi); so với EXP-012 ở **cùng số ảnh** (đa dạng lỗi vs nhiều khung) |
| So với | EXP-010 (toàn bộ train) = điểm cuối đường · EXP-012 (trục ảnh) |

| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | 10 lỗi / lớp → F1 0,60–0,63 (chưa đạt 0,65); trục lỗi ≈ trục ảnh ở cùng số khung; long scratch / welded / deposit ≥ 0,7 từ ~5 lỗi; bent = 0 — §5 (bổ sung #956, QĐ 57) |

## 1. Cách rút mẫu (chốt trước)
1. Mỗi mức u ∈ {1, 2, 5, 10}: với **mỗi lớp**, xáo thứ tự đơn vị có lớp đó (seed) → lấy **mọi khung train** của u đơn vị đầu (cả video của lỗi — giống người gán nhãn một lỗi). Lớp có ít hơn u đơn vị → lấy hết, ghi `capped` (welded 9 < 10). Các mức **lồng nhau** (cùng thứ tự đơn vị cho mọi u, cùng seed).
2. Khung của đơn vị lớp khác lọt vào (một khung nhiều lớp) → giữ cả khung và mọi nhãn của khung (không xoá nhãn); ghi số đơn vị thật mỗi lớp ở mỗi mức.
3. Khung sạch thêm theo tỉ lệ tập train đầy đủ (769 / 2.162 ≈ 36 %), như EXP-012.
4. Train RF-DETR Small 7 lớp từ COCO công khai, **cùng công thức EXP-012** (15 epoch, batch 2 × 8, lr 1e-4, `num_workers` 2); chọn bản tốt nhất trên train-val như EXP-010.
5. **2 seed** mỗi mức (seed rút mẫu = seed train) — Andy #402 (Claude đề xuất 3 vì ở u = 1 / 2 kết quả phụ thuộc nặng vào lỗi nào được rút; với 2 seed, khoảng phân tán ở u = 1 / 2 chỉ là chỉ báo thô).

## 2. Tiêu chí (chốt trước)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Mọi khung ∈ train EXP-010; 0 khung train-val / gold / TEST; mức lồng nhau đúng; số đơn vị mỗi lớp ở mức u = min(u, số đơn vị lớp) | đạt |
| C1 | Mọi mức × seed chạy hết, 0 OOM | đạt |
| Đề xuất "đủ lỗi" (**chỉ mô tả** — hệ số 0,9 do Claude đặt, không nguồn, giống EXP-012) | Mức u nhỏ nhất mà F1 lớp ≥ 0,9 × F1 lớp ở EXP-010 **và** khoảng 2 seed không chứa 0 | — |
| So trục (chỉ mô tả) | Ở cùng số ảnh (± 20 %), F1 của EXP-013 (nhiều lỗi) so với EXP-012 (ít lỗi, nhiều khung) — lớp nào lợi từ đa dạng lỗi | — |

## 3. Ước GPU (V3 — chưa đo, suy từ ước EXP-012)
Số khung có lỗi ước theo khung / đơn vị trung bình (V0 bảng §0, ≈ 5–14 khung / đơn vị): u1 / 2 / 5 / 10 ≈ 70 / 140 / 350 / 650 khung có lỗi / seed → ~1.900 khung / seed kể cả khung sạch. Theo ước EXP-012 (~3.400 khung ≈ 2,3 h) → **~1,3 h / seed → ~4 h cho 3 seed** (nếu `num_workers` 2 không giúp → ~6 h). **Cập nhật theo rút mẫu V0 (2 seed):** 2.172 / 2.484 khung / seed (cả 4 mức, gồm khung sạch) → ~1,5–1,7 h / seed → **~3–3,5 h cho 2 seed** (nếu 
um_workers 2 không giúp → ~5 h).

**Kiểm rút mẫu trên CPU (2026-10-13, V0, `exp013.py --sample` → `results/curve_sample.json`, chưa train):** C0 đạt cả 2 seed (⊂ train EXP-010, 0 khung train-val, 0 khung gold, lồng nhau, đủ số đơn vị mục tiêu). Tổng khung mỗi mức (seed 0 / 1): u1 113 / 186 · u2 253 / 292 · u5 589 / 705 · u10 1.217 / 1.301 (gồm ~36 % khung sạch); welded capped ở u10 (9 đơn vị). **Lưu ý:** vì một khung có thể mang nhiều lớp, số đơn vị thật của lớp hay gặp chung cao hơn mục tiêu (vd spaced: u1 = 4, u10 = 28–30 đơn vị) — kết quả báo số đơn vị **thật** (§1.2), không phải u danh nghĩa.

## 4. Kết quả (V0 [`results/curve_full.json`](results/curve_full.json); RUN_INFO 2026-10-16 18:35 → 10-17 00:46 UTC, mã 0, log `runs/LVL-EXP-013/stdout_20261016T183558Z.log`; **báo cáo muộn** — chạy xong 10-17, viết 10-18 theo Andy #910, CT-022)
**C0 ĐẠT** (`c0`, cả 2 seed): mọi khung ⊂ train EXP-010, 0 khung train-val, 0 khung gold, các mức lồng nhau, đủ số đơn vị mục tiêu. **C1 ĐẠT**: 4 mức × 2 seed, mã 0, không OOM (VRAM đặt chỗ ≤ 4,6 GB).

![So trục ảnh / trục lỗi](figs/fig1_axes_compare.png)

| Mức (lỗi / lớp, danh nghĩa) | 1 | 2 | 5 | 10 |
|---|---|---|---|---|
| Tổng khung s0 / s1 (gồm ~36 % khung sạch) | 113 / 186 | 253 / 292 | 589 / 705 | 1.217 / 1.301 |
| **F1 gộp 7 lớp** s0 / s1 (train-val, IoU 0,3) | 0,35 / 0,29 | 0,33 / 0,37 | 0,53 / **0,64** | **0,63 / 0,60** |
| Checkpoint chọn trên train-val | regular / regular | ema / regular | regular / ema | ema / ema |
| Thời gian train s0 / s1 | 22 / 24 phút | 28 / 29 phút | 43 / 48 phút | 72 / 76 phút |
- **So EXP-012 (trục ảnh) ở số khung gần nhau:** ~500–700 khung: EXP-013 u5 0,53 / 0,64 vs EXP-012 k50 0,52 / 0,53 · ~1.200 khung: EXP-013 u10 0,63 / 0,60 vs EXP-012 k100 (≈ 930 khung) 0,60 / 0,61 và k200 (≈ 1.600) 0,66 / 0,68 · ~200 khung: EXP-012 k20 s0 0,42 > EXP-013 u2 0,33. → **hai đường gần trùng trong độ phân tán 2 seed**; lợi từ "nhiều lỗi khác nhau" chỉ thấy ở u5 seed 1.
- **Điểm cuối EXP-010** (2.162 khung, 3 seed): 0,72 / 0,69 / 0,72 → 0,9 × trung vị = **0,65** — EXP-013 chưa đạt ở u10 (0,60–0,63).

![Theo lớp](figs/fig2_per_class.png)

| F1 lớp (TB 2 seed) | u1 | u2 | u5 | u10 | Đơn vị thật u10 (s0 / s1) |
|---|---|---|---|---|---|
| bent | 0,01 | 0,00 | 0,00 | 0,00 | 10 / 10 |
| broken | 0,22 | 0,26 | 0,53 | 0,61 | 14 / 15 |
| crushed | 0,29 | 0,24 | 0,36 | 0,34 | 13 / 12 |
| deposit | 0,22 | 0,41 | 0,71 | 0,69 | 13 / 13 |
| long scratch | 0,43 | 0,53 | 0,87 | 0,92 | 12 / 12 |
| spaced | 0,40 | 0,38 | 0,54 | 0,59 | 30 / 28 |
| welded | 0,54 | 0,45 | 0,77 | 0,83 | 9 / 9 (capped) |

## 5. Kết luận
**ĐẠT** — C0, C1 (phép đo hợp lệ). Đề xuất (chỉ mô tả, hệ số 0,9 do Claude đặt, README §2):
1. **Gộp 7 lớp:** 10 lỗi / lớp (~1.200–1.300 khung) cho F1 0,60–0,63, **chưa đạt** 0,9 × EXP-010 (0,65); EXP-012 đạt ở k200 (~1.600 khung). Đường từ u5 → u10 phẳng / lệch theo seed → cần > 10 lỗi / lớp hoặc thêm khung.
2. **Trục lỗi vs trục ảnh:** ở cùng số khung, hai trục **gần trùng** trong độ phân tán 2 seed → với dữ liệu Hydro, **chưa có bằng chứng** "nhiều lỗi khác nhau" tốt hơn "nhiều khung của ít lỗi"; chỉ u5 seed 1 nghiêng về trục lỗi.
3. **Theo lớp (ô 11 "đủ nhãn"):** long scratch, welded, deposit đạt ≥ 0,7 từ **~5 lỗi / lớp** (train-val nhỏ, long scratch lạc quan — EXP-012 §6); broken / spaced ~0,6 ở 10 lỗi; crushed dừng ~0,35; **bent = 0 mọi mức** (train-val chỉ 5 nhãn bent → không đo được).
4. **N train lại (ô 15):** chưa thấy bão hoà ở đa số lớp đến 10 lỗi — cùng kết luận EXP-012.

## 6. Đánh giá, bài học
- **Báo cáo muộn 1 ngày** (chạy xong 10-17, để CT-022) → trái luật "xong là báo ngay" (QĐ 41, Andy #906); phát hiện khi rà #909.
- **2 seed** (Andy #402): ở u1 / u2 kết quả phụ thuộc nặng lỗi nào được rút → độ phân tán lớn (u5: 0,53 vs 0,64); kết luận trục chỉ là chỉ báo thô.
- **Số đơn vị thật > danh nghĩa** ở lớp hay đi chung khung (spaced u1 = 4, u10 = 28–30) → báo số thật (§1.2).
- Train-val nhỏ ở vài lớp (bent 5, long scratch 14, welded 27 nhãn) → F1 lớp dao động; ngưỡng chọn trên chính train-val → số lạc quan như nhau ở mọi mức (so giữa mức được, không phải số tuyệt đối).
- Lỗi chọn checkpoint EMA epoch 0 (v1.2) đã sửa trước khi chạy: u1_s0 / u1_s1 / u2_s1 EMA F1 0,054 → chọn regular đúng.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.3 | 2026-10-18 | **DONE** — báo cáo §4–§7 + 2 hình (`fig_exp013.py`) + `report_v1.3.docx` từ `results/curve_full.json` có sẵn (Andy #910 "làm ngay"; rà #909 phát hiện chưa báo cáo — CT-022); không chạy lại |
| v1.2 | 2026-10-15 | Sửa lỗi (Andy #425 "tiếp", lượt 1 EXP-012 dừng mã 1 ở k50_s1): (a) ở mức nhỏ rfdetr lưu `checkpoint_best_total` = **EMA epoch 0** (gần như chưa train; V0: k10_s0 / k20_s0 dự đoán y hệt, F1 0,054 = nhau) → chấm **cả** `best_regular` và `best_ema` trên train-val, chọn F1 cao hơn (vẫn chọn trên train-val, không gold; ghi `checkpoint_choice`) · (b) bỏ dự đoán chỉ số lớp = 7 (ô "không có vật", gây `IndexError`), đếm `dropped_no_object_preds`. EXP-010 KHÔNG bị ảnh hưởng (V0: `best_total` = EMA epoch 7–11). Mức đã train không train lại, chỉ chấm lại. Không đổi kế hoạch / tiêu chí |
| v1.1 | 2026-10-14 | Sửa nhỏ (Andy #425 "tiếp"): `exp012.free_vram()` — `gc.collect(); torch.cuda.empty_cache()` sau mỗi lần train / chấm (bài học EXP-010: VRAM tràn sang RAM → chậm ~6×). Không đổi kế hoạch / tiêu chí |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #402 "2 seed B — EXP-013": như v0.1, đổi 3 → **2 seed**; ước GPU theo rút mẫu V0 |
| v0.1 | 2026-10-13 | Bản nháp (Andy #400 (b) / #401: chạy cả trục ảnh EXP-012 và trục lỗi): mức 1 / 2 / 5 / 10 lỗi / lớp, lồng nhau, lấy cả video của lỗi, 3 seed, chỉ train-val, `num_workers` 2 |
