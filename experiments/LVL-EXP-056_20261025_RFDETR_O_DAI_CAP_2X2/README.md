# LVL-EXP-056 — RF-DETR Small 2 × 2 {1 lớp, nhiều lớp} × {cả ảnh 512, ô dải cáp gần × 1} trên nhãn LineVue `train_fit` — chọn trên VALID_SELECTION, GT3 chấm một lần
ID: LVL-EXP-056 | Version: v0.2 | Status: APPROVED | Date: 2026-10-25
Truy vết: SRS-ST2-001 · SRS-P1-006 · SRS-CS-005 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4 (QĐ 132 / 135 / 141 / 142 / 143) · [LVL-RPT-031 v0.15](../../docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) §11, §17, §19 · [CONS-043](../../docs/records/consultations/LVL-CONS-043_20261025_GPT_TU_VAN_TONG_HOP_SAU_EXP053.md) ý 10 · [CONS-044](../../docs/records/consultations/LVL-CONS-044_20261025_GPT_CROSSCHECK_FID018_V13.md) P0-02 / r2-6 · nối [EXP-051](../LVL-EXP-051_20261024_RFDETR_PILOT_NHAN_TASK39/README.md) (pilot 1 lớp, 41 ảnh)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt gộp EXP-054 / 055 / 056 — QĐ 142; **chính thức sau task 44**): `python scripts/run_exp.py LVL-EXP-056 -- python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/exp056.py <bước>` | Phần nặng: `runs/LVL-EXP-056/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Thử nguồn proposal **học trực tiếp kiểu box Andy** (mảnh, bám sợi — DEC-001). EXP-051 kém (chạm 4–9 % box Andy) vì **ít nhãn** (41 ảnh / 130 box) **và** vì train 512 px **cả ảnh** 1920 × 1080 → vết 13 px còn ~3,5 px (V0, `runs/LVL-EXP-051/models/L100/training_config.json`). Tách hai nguyên nhân: **ô dải cáp** (nhìn rõ) × **nhiều lớp** (biết lớp) |
| Chỉ số | **Số chính:** R@10 / F1@10 **ghép tâm 1–1** (một lớp `defect`, gồm mold) trên **VALID_SELECTION** + đường R@1…10 · FP / ảnh · **luật 2b** · phụ: R theo lớp + R không tính mold · R theo bề rộng (≤ 13 px / 13–19 / > 19) · báo nhầm trên bóng · IoU 0,3 / 0,5 · box quá to · val mAP50 (chẩn đoán train) · tên (nhánh nhiều lớp) = **ứng viên gọi tên** so ảnh mẫu trên cùng box (QĐ 134) |
| Đầu vào | nhãn `train_fit` **`annotation_complete = true`** (manifest khoá, tách theo video): **hiện 59 ảnh / 13 video / 459 box** (lô tăng mẫu task 41 / 42) → sau task 44 thêm 53 ảnh / 220+ box · ảnh âm đã xác nhận · trọng số công khai `projects/linevue/models/pretrain/rf-detr-small.pth` |
| Đầu ra | 4 model (R0 / R1 × cả ảnh / ô) + đường học · dự đoán VALID / GT3 → nguồn cho N4 |
| Độ chính xác | (chưa chạy) — mốc EXP-051 L100 (GT3, IoU 0,3): F1 0,029; mốc N3 chạy lại trên VALID (EXP-054 §2.7) |
| Ổn chưa | (chưa chạy) — §2 |
| So với model nào | N3 trên cùng VALID (cổng A, FID §3.4.4) · từng nguồn riêng trong N4 |
| Cải thiện | nhánh `PROVISIONAL_WINNER` → nguồn RF-DETR cho N4; **không `promote`** (slide 2 "kept if better on the gold set") |

## 1. Mục tiêu
FID-018 v1.4 §3.4.3 dòng EXP-056. Câu hỏi: (a) cắt ô dải cáp gần độ phân giải gốc có làm RF-DETR thấy vết mảnh / mold không? (b) nhiều lớp có hơn 1 lớp `defect` ở **tìm vùng** không (tên chấm riêng)? (c) đường học 50 % → 100 %: còn thiếu nhãn hay thiếu cách nhìn (luật đọc R6, QĐ 141)? Mục tiêu nghiên cứu chung (QĐ 143): R@10 ≥ 0,55 · F1@10 ≥ 0,60.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — không sửa sau)
**2.1 Dữ liệu + split (FID §3.4.2 (1), CONS-044 P0-02 / r2-6):**
- **Một manifest khoá chung** EXP-054 / 055 / 056 (`projects/linevue/data/splits/valid_selection_v1.json`, **sha256 `52f1a1e1531197ee…`**, khoá 25/10: VALID inspection_15 · 22 · 29 = 15 ảnh / 172 vết; train 45 ảnh / 266 vết — `scripts/valid_selection.py`): VALID = các **video** được chọn bằng seed ghi trước (~20 % số video, ưu tiên đủ 4 lớp chính + có vết mảnh + bóng); **train = các video còn lại**; `old_defect_folder` (thư mục, không phải video) chỉ vào train. Kiểm: không chung `run` train ↔ VALID · gần trùng dHash · không giao GT3.
- **Trước task 44:** chỉ 59 ảnh sạch → train ~45 ảnh → chạy được nhưng ghi **bản thử** (EXP-051 41 ảnh ~0). **Chính thức** sau task 44 (+ 53 ảnh) — Andy rà xong, `annotation_complete` cập nhật; **53 ảnh cũ chưa rà không vào train** (vùng mốc chưa vẽ → model học mold = nền).
- **Kiểm trước GPU** (CONS-044 P1 / r5 — bước `preflight`, dừng nếu không đạt): số ảnh / box / lớp / video phần train và VALID · mọi ảnh train `annotation_complete` · train ↔ VALID **không chung video** · **cùng một tập train / VALID cho cả 4 nhánh** · lớp < 10 box ở train → chỉ mô tả lớp đó; **không hứa thời gian train**. V0 (manifest khoá): train 45 ảnh / 266 vết — crushed 95 · mold 87 · long_scratch 32 · deposit 25 · welded 14 · discoloration 12 · other 1 (→ nhánh nhiều lớp: `other` không train được, discoloration / welded chỉ mô tả).
- **Trước task 44 = low-data pilot** (GPT r5): kết quả kém **không** là bằng chứng RF-DETR không hợp; đường học 50 / 100 % trên 45 ảnh rất nhiễu → **không** kết luận "bão hoà" từ đường phẳng.
- Lớp nhiều lớp: 7 lớp ontology v1.5 (crushed · long_scratch · deposit · mold · discoloration · welded_strand · other); `shadow` không là lớp train (vùng shadow bỏ khỏi âm của lớp khác — chỉ dùng ở R3 dưới đây); `ignore` không train.

**2.2 Bốn nhánh chính (2 × 2):**

| Nhánh | Lớp | Đầu vào model |
|---|---|---|
| R0-full | 1 lớp `defect` | cả ảnh, `resolution` 512 (= EXP-051, mốc nối) |
| R1-full | 7 lớp | cả ảnh 512 |
| **R0-tile** | 1 lớp `defect` | **ô dải cáp**: khung cáp S2 (Qwen 2B → SAM 3, có sẵn) → ô vuông **512 px ở độ phân giải gốc**, chồng 10 %; box cắt theo ô, giữ box có ≥ 50 % diện tích trong ô |
| **R1-tile** | 7 lớp | ô dải cáp như trên |

Chung: RF-DETR Small, trọng số công khai, epochs 15 · batch 2 · grad_accum 8 · lr 1e-4 · seed 0 (công thức EXP-051, không dò) · lớp hiếm: lấy mẫu lặp ảnh lớp < 30 box (FID §3.0 "Lệch lớp — Stage 2"). Dự đoán ô → quy về ảnh gốc → NMS 0,5 mép ô → **xếp theo điểm, cắt K = 10 / ảnh** (không cần ngưỡng điểm cho R@10; FP / ảnh và P báo ở K = 10).

**2.3 Đường học (R6, QĐ 141):** nhánh tốt nhất trong 4 (theo luật 2b) train lại ở **50 %** video train (seed ghi trước) → so 100 %. **Luật đọc:** 100 % > 50 % rõ (ΔR@10 ≥ +0,05 cùng chiều ≥ 2 / 3 video) → **thiếu nhãn** → đề xuất lô Stage 1 nhắm lớp yếu · ngang → thiếu do **cách nhìn**, không do số nhãn.

**2.4 Nhánh có điều kiện (CONS-043 ý 10, QĐ 142):** **R2** tăng mẫu vết mảnh (lặp ô có box cạnh ngắn ≤ 19 px) — chỉ khi R vết ≤ 13 px của nhánh tốt nhất < một nửa R toàn bộ · **R3** hard negative (21 box `shadow` + ảnh âm xác nhận làm ô âm) — chỉ khi báo nhầm trên bóng > 20 % số FP. Mỗi nhánh một lần train, không dò.

**2.5 Tiêu chí (luật 2b — FID §3.4.2, QĐ 143):** nhánh là `PROVISIONAL_WINNER` so **N3 chạy lại trên cùng VALID** (EXP-054 §2.7) khi: (i) ΔR@10 1–1 ≥ +0,05 · (ii) cùng chiều ≥ 2 / 3 video VALID · (iii) P 1–1 ≥ 0,5 · (iv) FP / ảnh ≤ 1,5 × mốc. Thiếu → `INCONCLUSIVE`. So trong 2 × 2: "ô vs cả ảnh" (giữ lớp) và "nhiều lớp vs 1 lớp" (giữ đầu vào) cùng luật. Kết quả ghi `PRODUCTIVITY_NOT_VERIFIED`. Nhánh nhiều lớp: tên top-1 / top-3 / macro **trên box đúng chỗ**, so ảnh mẫu (C1 logistic EXP-053) trên **cùng box** — chỉ ứng viên (QĐ 134).

**2.6 GT3 — một lần:** nhánh được chọn (+ R0-full làm mốc nối EXP-051) chấm trên GT3; không chọn lại sau khi xem. Ghi rõ: train_fit chung video GT3 (11 / 13 video lô tăng mẫu) → số GT3 có thể lạc quan.

**2.7 Giới hạn ghi trước:** ít nhãn (~45 ảnh trước task 44; ~90 sau) · VALID ~3 video → KTC không ổn định · thử 4 + 1–2 cấu hình trên cùng VALID → thiên lệch chọn (xác nhận cần D5) · licence trọng số RF-DETR chưa kiểm → **chỉ nội bộ** (FID-017 §3.7 L4) · **không** dùng làm bằng chứng cold start (model có nhãn = Stage 2 — CONS-043 ý 14).

## 3. Cách chạy (code viết sau khi duyệt gộp)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `data` | CPU | đọc manifest khoá · kiểm `annotation_complete` · đếm ảnh / box / lớp / video (dừng nếu thiếu) · cắt ô dải cáp (R*-tile) · COCO full / tile, 1 lớp / 7 lớp | `runs/LVL-EXP-056/dataset_*/` · `results/data.json` |
| `train --arm R0-full|R1-full|R0-tile|R1-tile` | GPU | công thức §2.2 (GPU tuần tự; không chạy song song EXP GPU khác) | `runs/LVL-EXP-056/models/<nhánh>/` |
| `predict --set valid` | GPU | dự đoán → quy ảnh gốc → NMS → top 10 | `preds_<nhánh>_valid.jsonl` |
| `score --set valid` | CPU | ghép 1–1, R@K, luật 2b, theo lớp / bề rộng / video → **`results/selection.json` (khoá)** | `results/score_valid.json` |
| `curve` (+ `R2` / `R3` nếu điều kiện) | GPU | đường học 50 % · nhánh có điều kiện | `results/curve.json` |
| `predict --set gt3` → `score --set gt3` | GPU / CPU | **một lần**, chỉ nhánh trong `selection.json` + R0-full | `results/score_gt3.json` + hình |

Code: `exp056.py` (mới) dùng `stage2_rfdetr.py` / `coco_dataset` / `pipeline.train` có sẵn + hàm nền tảng (manifest, cắt ô ↔ toạ độ ảnh gốc, ghép 1–1, R@K, luật 2b); test: toạ độ ô ↔ ảnh gốc (ảnh tổng hợp), box cắt theo ô, VALID không chung `run` với train.

**Chi phí (V3):** 4 lần train + 1 đường học (+ ≤ 2 điều kiện) — EXP-051: ~5 phút / lần ở 41 ảnh, VRAM 4,6 GB; ô dải cáp nhiều mẫu hơn → lâu hơn, **không hứa thời gian** · 0 USD · Andy 0 công (ngoài task 44).
**Vì sao không ảnh hưởng code / pipeline LineVue:** model mới chỉ nằm trong `runs/LVL-EXP-056/`, **không `promote`**, không ghi sổ model pipeline · `stage2_rfdetr` chỉ được gọi (cắt ô là hàm mới, mặc định không cắt = như cũ) · không đụng GT3, EXP-051 / 053.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: PROVISIONAL_WINNER / INCONCLUSIVE
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chỉ thêm nhãn rồi train lại như EXP-051 (không tách được "thiếu nhãn" với "nhìn không thấy") · không tăng `resolution` cả ảnh lên cao (GPU 8 GB; ô dải cáp đạt độ phân giải gốc với chi phí thấp hơn — V3) · không train trên 53 ảnh cũ chưa rà (CONS-044 r2-6) · không chọn trên GT3 (QĐ 142) · RF-DETR nhiều lớp không thay gọi tên bằng ảnh mẫu (QĐ 134).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-25 | **APPROVED** — Andy #1837 "duyệt all và code ngay" (QĐ 144, duyệt gộp; chính thức sau task 44); nội dung = v0.1 |
| v0.1 | 2026-10-25 | Bản đầu theo **FID-018 v1.4 APPROVED** §3.4.3 (Andy #1836 "viết read me exp cho xong"): 2 × 2 {1 lớp, nhiều lớp} × {cả ảnh 512, ô dải cáp gần × 1} (QĐ 135) · manifest khoá chung tách video, chỉ ảnh `annotation_complete` (53 ảnh cũ sau task 44) · đường học 50 / 100 % + luật đọc (QĐ 141) · R2 / R3 có điều kiện (QĐ 142) · luật 2b + ngân sách FP, `PROVISIONAL_WINNER` / `PRODUCTIVITY_NOT_VERIFIED` (QĐ 143) · không `promote`. Chờ Andy **duyệt gộp** EXP-054 / 055 / 056 |
