# LVL-EXP-012 — FID-007 §3.7 bước 3: đường học Stage 2 (box RF-DETR Small 7 lớp) — bao nhiêu nhãn đã duyệt thì model đủ dùng → đề xuất N (OPN-02 / OPN-03)
ID: LVL-EXP-012 | Version: v1.2 | Status: APPROVED | Date: 2026-10-13
Truy vết: SRS-ST1-005 (ô 11 "Enough labels to train?") · SRS-ST2-004 (ô 15 "Retrain due? — N new labels") · OPN-02 / OPN-03 · CT-009 · LVL-FID-007 v1.3 §3.6 + §3.7b bước 9 · EXP-010 (cùng công thức, cùng phép chia train / train-val) · Andy #394
Owner: Andy Phan | Author: Claude | Chạy: **chưa** — README **APPROVED** (Andy #398, cổng 3); `config.yaml` + `exp012.py` đã viết (rút mẫu kiểm CPU đạt); còn thử khô, chạy sau khi EXP-010 xong (GPU một việc một lúc)

> **Thăm dò, không quyết định.** Chỉ dùng TRAIN v3 (train + train-val của EXP-010); **không đọc gold**, không TEST. Nhãn = nhãn chuyên gia (trần, chưa qua người sửa).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Đo F1 box (có xét lớp) trên **train-val** theo số ảnh có lớp đó trong tập train: 10 → 20 → 50 → 100 → 200 ảnh / lớp, để đề xuất ngưỡng "đủ nhãn để train" (ô 11) và N "đến hạn train lại" (ô 15) — **theo lớp**, kèm số **đơn vị độc lập** |
| Chỉ số | F1 @ IoU 0,3 có xét lớp, theo lớp và gộp, trên 538 khung train-val (cùng EXP-010) · trung vị + khoảng của ≥ 2 seed · số ảnh **và** số đơn vị ở mỗi mức |
| Đầu vào | Tập train EXP-010 (2.162 khung; V0 theo lớp: bent 99 khung / 10 đơn vị · broken 271 / 18 · crushed 196 / 17 · deposit 255 / 20 · long scratch 257 / 15 · spaced 624 / 46 · welded 149 / 9; 769 khung sạch) |
| Đầu ra | Bảng + hình đường học theo lớp; đề xuất N theo lớp / nhóm lớp (không một N chung) |
| So với | EXP-010 (toàn bộ train) = điểm cuối đường |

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

## 4–7
(điền sau khi duyệt / chạy)

| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-15 | Sửa lỗi (Andy #425 "tiếp", lượt 1 EXP-012 dừng mã 1 ở k50_s1): (a) ở mức nhỏ rfdetr lưu `checkpoint_best_total` = **EMA epoch 0** (gần như chưa train; V0: k10_s0 / k20_s0 dự đoán y hệt, F1 0,054 = nhau) → chấm **cả** `best_regular` và `best_ema` trên train-val, chọn F1 cao hơn (vẫn chọn trên train-val, không gold; ghi `checkpoint_choice`) · (b) bỏ dự đoán chỉ số lớp = 7 (ô "không có vật", gây `IndexError`), đếm `dropped_no_object_preds`. EXP-010 KHÔNG bị ảnh hưởng (V0: `best_total` = EMA epoch 7–11). Mức đã train không train lại, chỉ chấm lại. Không đổi kế hoạch / tiêu chí |
| v1.1 | 2026-10-14 | Sửa nhỏ (Andy #425 "tiếp"): `exp012.free_vram()` — `gc.collect(); torch.cuda.empty_cache()` sau mỗi lần train / chấm (bài học EXP-010: VRAM tràn sang RAM → chậm ~6×). Không đổi kế hoạch / tiêu chí |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #398 "duyệt": kế hoạch + tiêu chí như v0.1; hệ số 0,9 chỉ mô tả; `num_workers: 2` vào `config.yaml` (không viết cứng như `exp010.py:183`) |
| v0.1 | 2026-10-13 | Bản nháp (Andy #391 / #394, bước B1): mức 10 → 200 ảnh / lớp lồng nhau, rút theo đơn vị, ≥ 2 seed, chỉ train-val, `num_workers` 2. **Chờ Andy duyệt** |
