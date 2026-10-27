# LVL-EXP-056 — RF-DETR Small 2 × 2 {1 lớp, nhiều lớp} × {cả ảnh 512, ô dải cáp gần × 1} trên nhãn LineVue `train_fit` — chọn trên VALID_SELECTION, GT3 chấm một lần
ID: LVL-EXP-056 | Version: v0.7 | Status: APPROVED | Date: 2026-10-27
Truy vết: SRS-ST2-001 · SRS-P1-006 · SRS-CS-005 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4 (QĐ 132 / 135 / 141 / 142 / 143) · [LVL-RPT-031 v0.15](../../docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) §11, §17, §19 · [CONS-043](../../docs/records/consultations/LVL-CONS-043_20261025_GPT_TU_VAN_TONG_HOP_SAU_EXP053.md) ý 10 · [CONS-044](../../docs/records/consultations/LVL-CONS-044_20261025_GPT_CROSSCHECK_FID018_V13.md) P0-02 / r2-6 · nối [EXP-051](../LVL-EXP-051_20261024_RFDETR_PILOT_NHAN_TASK39/README.md) (pilot 1 lớp, 41 ảnh)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt gộp EXP-054 / 055 / 056 — QĐ 142; **chính thức sau task 44**): `python scripts/run_exp.py LVL-EXP-056 -- python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/exp056.py <bước>` | Phần nặng: `runs/LVL-EXP-056/` (ngoài git)

## 0. Tóm tắt (đã chạy chính thức 27/10 — §4g / §5; bảng dưới giữ kế hoạch gốc, 3 dòng kết quả cập nhật)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Thử nguồn proposal **học trực tiếp kiểu box Andy** (mảnh, bám sợi — DEC-001). EXP-051 kém (chạm 4–9 % box Andy) vì **ít nhãn** (41 ảnh / 130 box) **và** vì train 512 px **cả ảnh** 1920 × 1080 → vết 13 px còn ~3,5 px (V0, `runs/LVL-EXP-051/models/L100/training_config.json`). Tách hai nguyên nhân: **ô dải cáp** (nhìn rõ) × **nhiều lớp** (biết lớp) |
| Chỉ số | **Số chính:** R@10 / F1@10 **ghép tâm 1–1** (một lớp `defect`, gồm mold) trên **VALID_SELECTION** + đường R@1…10 · FP / ảnh · **luật 2b** · phụ: R theo lớp + R không tính mold · R theo bề rộng (≤ 13 px / 13–19 / > 19) · báo nhầm trên bóng · IoU 0,3 / 0,5 · box quá to · val mAP50 (chẩn đoán train) · tên (nhánh nhiều lớp) = **ứng viên gọi tên** so ảnh mẫu trên cùng box (QĐ 134) |
| Đầu vào | nhãn `train_fit` **`annotation_complete = true`** (manifest khoá, tách theo video): **hiện 59 ảnh / 13 video / 459 box** (lô tăng mẫu task 41 / 42) → sau task 44 thêm 53 ảnh / 220+ box · ảnh âm đã xác nhận · trọng số công khai `projects/linevue/models/pretrain/rf-detr-small.pth` |
| Đầu ra | 4 model (R0 / R1 × cả ảnh / ô) + đường học · dự đoán VALID / GT3 → nguồn cho N4 |
| Độ chính xác | **VALID** (checkpoint cuối, K 10): R0-full R 0,52 / P 0,60 · R1-tile 0,52 / 0,59 · N3 0,29 / 0,48 · **GT3 một lần:** R1-tile R 0,45 / P 0,48 · R0-full 0,52 / 0,55 (§4g) |
| Ổn chưa | Vượt N3 rõ (PROVISIONAL_WINNER); ô vs cả ảnh INCONCLUSIVE theo luật chạm, nhưng IoU ≥ 0,3 ô dải gấp ~1,8 lần (box cả ảnh to × 4,6–6,3 — §4h); bỏ mold → R 0,62 (vượt mục tiêu R), F1 chưa tới 0,60; chọn nhánh ở D5 trên I-gold (QĐ 152) |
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
**Trạng thái: LOW-DATA PILOT** (45 ảnh train lô tăng mẫu, trước task 44) · VALID = manifest khoá `52f1a1e1…` (15 ảnh / 3 video / 172 vết) · ghép tâm 1–1, K = 10 · bootstrap theo video (3 video → KTC không ổn định, chỉ mô tả) · checkpoint `best_total` (RF-DETR chọn theo mAP trên VALID — **thiên lệch chọn**, chờ Andy quyết dùng checkpoint cuối; R0-tile: best epoch 13 mAP50 0,138, epoch cuối 14 0,125) · `PRODUCTIVITY_NOT_VERIFIED`.

**4a. Preflight (2026-10-26 02:31 UTC, `results/preflight.json`):** ĐẠT 5 / 5 sau bước `cable` EXP-054 (22 / 22 khung cáp) · train 45 ảnh / 266 vết (crushed 95 · mold 87 · long_scratch 32 · deposit 25 · welded 14 · discoloration 12 · other 1) · VALID 15 / 172 · train ↔ VALID không chung video.

**4b. Dữ liệu (`results/data_*.json`):** R0-full 45 ảnh / 266 box · R1-full 70 (45 + 25 lặp lớp hiếm) / 470 · R0-tile 125 ô / 331 · R1-tile 194 ô (125 + 69 lặp) / 590. *Lỗi code đã sửa trước khi train R1: lần ghi ảnh lặp ghi đè `_annotations.coco.json` — R0-full không bị ảnh hưởng (không lặp).* Lưu ý: chỉ nhánh nhiều lớp lặp ảnh hiếm → R1 − R0 = tác dụng **gộp** (nhiều lớp + lặp mẫu).

**4c. VALID (V0, `results/score_valid.json`; mốc = R0-full vì N3 trên VALID — EXP-054 — chưa có):**

| Nhánh | Train | val mAP50 (max) | **R@10** [KTC video] | **P 1–1** | **F1@10** | R@5 | FP / ảnh | R mold (60) | R ≤ 13 px | R không mold | box / vết (trung vị) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R0-full (cả ảnh 512) | 344 s · 4,6 GB | 0,011 | 0,081 [0,02; 0,44] | 0,093 | 0,087 | 0,04 | 9,1 | 0,12 | 0,04 | 0,06 | 3,6 |
| **R0-tile (ô 512 px gốc)** | 545 s · 4,6 GB | 0,138 | **0,488** [0,45; 0,67] | **0,56** | **0,522** | 0,30 | 4,4 | **0,45** | **0,42** | 0,51 | 1,2 |
| R1-full (6 lớp + lặp, cả ảnh) | 358 s | 0,030 | 0,390 [0,38; 0,44] | 0,45 | 0,416 | 0,24 | 5,5 | 0,37 | 0,36 | 0,40 | 4,4 |
| **R1-tile (6 lớp + lặp, ô)** | 753 s | 0,048 | **0,523** [0,51; 0,67] | **0,60** | **0,559** | 0,33 | 4,0 | **0,57** | **0,53** | 0,50 | 1,6 |

Theo lớp R0-tile: crushed 0,42 · long_scratch 0,68 · deposit 0,40 (10 vết) · mold 0,45 · discoloration `NOT_EVALUABLE` (1 vết). Theo video R@10: inspection_15 0,52 (mốc 0,12) · 22 0,67 (0,44) · 29 0,45 (0,02).

**Luật 2b R0-tile vs R0-full:** `PROVISIONAL_WINNER` — ΔR@10 +0,41 (KTC video 0,22–0,43) · 3 / 3 video tốt hơn · P 0,56 ≥ 0,5 · FP 4,4 ≤ 1,5 × 9,1. **So mục tiêu nghiên cứu (QĐ 143):** R@10 0,49 / F1@10 0,52 — **qua mốc M2** (R ≥ 0,45, F1 ≥ 0,50), chưa tới mục tiêu (0,55 / 0,60). *Mốc đúng cho cổng A là N3 trên VALID (EXP-054) — chưa có; so với N3 trên GT3 (R 0,22 / P 0,56, khác tập) chỉ để tham khảo.*

**Luật 2b (cùng VALID, K 10):** R0-tile vs R0-full `PROVISIONAL_WINNER` (+0,41, 3 / 3) · R1-full vs R0-full `INCONCLUSIVE` (+0,31 nhưng P 0,45 < 0,5, 2 / 3) · R1-tile vs R0-full `PROVISIONAL_WINNER` (+0,44, 3 / 3) · **R1-tile vs R0-tile `INCONCLUSIVE`** (+0,035, KTC −0,02 – 0,07, 1 / 3 video).

**Đọc 2 × 2 (V0, mô tả):** **ô dải cáp là tác dụng chính** — cả ảnh → ô: 1 lớp +0,41, nhiều lớp +0,13 · nhiều lớp (+ lặp mẫu, **gộp**) giúp mạnh khi cả ảnh (+0,31) nhưng **không rõ** khi đã dùng ô (+0,035). R1-tile qua **M2** (R ≥ 0,45, F1 ≥ 0,50), gần mục tiêu (0,55 / 0,60): thiếu ~0,03 R / ~0,04 F1. Theo lớp R1-tile: long_scratch 0,62 · mold 0,57 · crushed 0,44 · deposit 0,40 (10 vết) · discoloration `NOT_EVALUABLE`. Val mAP50 thấp (≤ 0,14) mà R ghép tâm cao → mAP (IoU chặt, theo lớp) không hợp để đọc kiểu box mảnh DEC-001 (CA-051).

**Độ nhạy — box rộng gần cả dải (phát hiện khi vẽ ví dụ ảnh RPT-032; chọn SAU khi xem → chỉ mô tả, V0 `RPT-032/results/sensitivity_box_ca_dai.json`):** nhánh ô sinh 17–23 / 150 box có cạnh ngắn ≥ 0,8 bề rộng dải (thường bằng cả ô 512 px); không box Andy nào > 0,51 · bỏ chúng: R0-tile R 0,49 → **0,37** · R1-tile R 0,52 → **0,44**, F1 0,56 → **0,50** · R1-full 0,39 → 0,38 · R0-full không đổi → ô vẫn hơn rõ, nhưng lần chạy chính thức cần **luật lọc box "cả dải" ghi trước** (RPT-032 §8 đề xuất 1). Checkpoint `best`: R0-tile epoch 13 / cuối 14 · **R1-tile epoch 7 (mAP50 0,048) / cuối 14 (0,039)**.

**Chọn nhánh cho đường học** (luật ghi trước: nhiều nhánh qua → R@10 cao nhất): **R1-tile**.

**4d. Đường học (R6, QĐ 141) — R1-tile:** 50 % video train (seed 0: 24 ảnh / 5 video, 115 ô / 370 box gồm lặp) → VALID **R@10 0,500 · P 0,57 · F1 0,534** · 100 % (45 ảnh / 10 video) **0,523 · 0,60 · 0,559** → Δ R@10 **+0,023** (KTC video −0,02 – 0,11), 2 / 3 video → **ngang** theo luật đọc (ngưỡng +0,05). *Đọc có điều kiện (GPT r5):* trên 24 → 45 ảnh đường học **rất nhiễu**; **không** kết luận "bão hoà" / "đủ nhãn" — mới gợi ý cách nhìn (ô dải cáp) quan trọng hơn số ảnh **ở cỡ dữ liệu này**; kiểm lại sau task 44 (~90 ảnh).

**4e. GT3:** ~~chưa chấm~~ → đã chấm một lần ở §4g (27/10).

**4f. Chẩn đoán gọi tên theo lớp — nhánh nhiều lớp R1 (V0, 2026-10-26 05:30 UTC, Andy #1860; [name_diag.py](name_diag.py) → [results/name_diag_valid.json](results/name_diag_valid.json); bản thử, checkpoint `best` chọn trên VALID — CT-080; KHÔNG chọn cấu hình):** trong các cặp ghép tâm 1–1 @ K = 10 (nháp đúng chỗ), % nháp có `cls` = lớp vết.

| Nhánh | Vết đúng chỗ / 172 | Đúng tên / đúng chỗ (top-1) | Đúng chỗ + đúng tên / vết | crushed | long_scratch | mold | Nhầm chính |
|---|---|---|---|---|---|---|---|
| R1-full | 67 | **0,33** | 0,13 | 0 / 22 | 8 / 20 | 14 / 22 | crushed → mold 18 · long_scratch → mold 11 |
| R1-tile | 90 | **0,21** | 0,11 | 5 / 28 | 1 / 23 | 12 / 34 | crushed → discoloration 14 · mold → discoloration 13 |
| R1-tile 50 % | 86 | **0,42** | 0,21 | 29 / 31 | 0 / 24 | 7 / 26 | long_scratch → crushed 22 · mold → crushed 18 |

**Đọc:** RF-DETR nhiều lớp **chưa gọi tên được** — mỗi nhánh dồn về **một lớp chiếm ưu thế khác nhau** (mold / discoloration / crushed) → top-1 0,21–0,42 là do lớp dồn, không phải phân biệt lớp (long_scratch gần 0 ở 2 / 3 nhánh). Không so thẳng EXP-053 (logistic ảnh mẫu top-1 **0,48** / top-3 0,80 là **oracle-box trên GT3**, tập khác). Khớp QĐ 134: RF-DETR không thay gọi tên bằng ảnh mẫu; dùng RF-DETR làm **nguồn vị trí (R0 / 1 lớp)**, tên lấy từ ảnh mẫu (C0 / C1 → R8). Đo lại sau task 44 (~90 ảnh).

**4g. CHÍNH THỨC sau task 44 (V0, 2026-10-27 12:36–13:46 UTC, `--run chinh_thuc` → `runs/LVL-EXP-056/chinh_thuc/` + [results/chinh_thuc/](results/chinh_thuc/); bản thử §4a–§4f giữ nguyên):**
- **Dữ liệu:** task 44 kéo về theo QĐ 153 (`ra54_v1_5.json`, `--andy-done`) → `valid_selection.py extend`: train +40 ảnh = **85 ảnh / 12 video / 566 vết** (crushed 224 · long_scratch 126 · mold 123 · deposit 50 · welded 21 · discoloration 13 · other 9); 13 ảnh task 44 thuộc video VALID → loại (VALID không đổi, sha `52f1a1e1…`). Preflight ĐẠT 5 / 5 sau bước `cable` riêng (6 ảnh mới; không ghi đè `cable_map_full.csv` EXP-054). Công thức train như §2 (15 epoch, seed 0).
- **Sửa code khi chạy:** `--run` (thư mục con, không ghi đè bản thử) · `--ckpt best|last` (chấm cả hai — CT-080) · bước `cable` nạp Qwen cpu → cuda (nạp thẳng `cuda:0` crash access violation 27/10; tệp safetensors đọc đủ 625 tensor) · bước `gt3` (khoá `selection.json`, chấm MỘT lần).
- **Train:** R0-full 396 s · R1-full 451 s · R0-tile 927 s · R1-tile 1 057 s · R1-tile 50 % 668 s (VRAM ~4,6 GB).

**VALID (15 ảnh / 172 vết / 3 video, K = 10, mốc N3@VALID R 0,29 / P 0,48):**

| Nhánh | R@10 best → **cuối** | P cuối | F1 cuối | FP / ảnh cuối | 2b vs N3 (cuối) | Bản thử 45 ảnh (best) |
|---|---|---|---|---|---|---|
| R0-full | 0,51 → **0,52** | 0,60 | 0,56 | 4,0 | PROVISIONAL_WINNER 3 / 3 | 0,08 |
| R1-full | 0,53 → **0,37** | 0,42 | 0,39 | 5,8 | INCONCLUSIVE (P < 0,5) | 0,39 |
| R0-tile | 0,53 → **0,49** | 0,56 | 0,52 | 4,4 | PROVISIONAL_WINNER 2 / 3 | 0,49 |
| R1-tile | 0,49 → **0,52** | 0,59 | 0,55 | 4,1 | PROVISIONAL_WINNER 3 / 3 | 0,52 |
| R1-tile 50 % video (39 ảnh / 6 video) | 0,50 → **0,46** | 0,53 | 0,49 | 4,7 | PROVISIONAL_WINNER 3 / 3 | 0,50 |

Theo lớp (cuối): R0-full crushed 0,55 · long_scratch 0,59 · mold 0,42 · deposit 0,70 (10 vết) — R1-tile 0,53 · **0,78** · 0,38 · 0,30 — N3 0,34 · 0,32 · 0,22 · 0,30.

**Chọn cho GT3 (Andy #1938 "ok R1-tile", CT-080 — QĐ 152):** R1-tile checkpoint **cuối** (không chọn trên VALID — FID-019 H3) + mốc R0-full cuối (§2.6) → `selection.json` khoá trước khi chấm.

**GT3 — MỘT lần (24 ảnh / 254 vết / 13 video; `results/chinh_thuc/score_gt3.json`, khoá):**

| Nhánh (cuối) | R@10 [KTC video] | P | F1 | FP / ảnh | crushed | long_scratch | mold | deposit |
|---|---|---|---|---|---|---|---|---|
| **R1-tile** (chọn) | **0,45** [0,36; 0,54] | 0,48 | 0,46 | 5,25 | 0,67 | 0,61 | 0,22 | 0,24 |
| R0-full (mốc) | **0,52** [0,45; 0,60] | 0,55 | 0,54 | 4,46 | 0,73 | 0,64 | 0,38 | 0,35 |

Luật 2b R1-tile vs R0-full: **INCONCLUSIVE** — ΔR −0,07 · 2 / 13 video tốt hơn · P 0,48 < 0,5. ⚠️ 9 / 13 video GT3 có ảnh trong train (§2.6) → cả hai số có thể lạc quan (áp như nhau cho hai nhánh).

**4h. Phân tích (V0, 2026-10-27, Andy #1941; [report_figs.py](report_figs.py) → [results/chinh_thuc/analysis.json](results/chinh_thuc/analysis.json) + `figs/`).** Chỉ đọc dự đoán đã lưu — không train / dự đoán lại, **không chọn lại nhánh** (GT3 đã khoá §2.6). Các phép chấm dưới đây là **mô tả** (chỉ số phụ README §0: R theo lớp · không tính mold · IoU 0,3 / 0,5 · box quá to · bề rộng), không thay luật 2b.

*(1) Có vs không tính mold + discoloration.* Vết lớp mold / discoloration chuyển sang `ignore` (luật sẵn có của `stage0_e2e`: không tính vào R; nháp chỉ chạm chúng bỏ khỏi mẫu số P). VALID còn 111 / 172 vết, GT3 168 / 254.

| Tập · nhánh (cuối) | R tất cả → **bỏ mold + disc** | P tất cả → bỏ | F1 tất cả → bỏ |
|---|---|---|---|
| VALID R0-full | 0,52 → **0,62** | 0,60 → 0,54 | 0,56 → 0,58 |
| VALID R1-full | 0,37 → **0,40** | 0,42 → 0,33 | 0,39 → 0,36 |
| VALID R0-tile | 0,49 → **0,60** | 0,56 → 0,50 | 0,52 → 0,54 |
| VALID R1-tile | 0,52 → **0,62** | 0,59 → 0,53 | 0,55 → 0,57 |
| VALID N3 | 0,29 → **0,35** | 0,48 → 0,41 | 0,36 → 0,38 |
| GT3 R0-full | 0,52 → **0,61** | 0,55 → 0,48 | 0,54 → 0,54 |
| GT3 R1-tile | 0,45 → **0,56** | 0,48 → 0,42 | 0,46 → 0,48 |

![Hình 1. Có vs không tính mold + discoloration — VALID (5 nguồn) và GT3 (2 nhánh), checkpoint cuối](figs/fig1_co_khong_mold_discoloration.png)

**Đọc:** bỏ mold + discoloration → **recall tăng ~0,10** ở mọi nhánh RF-DETR (mold là lớp khó nhất: VALID R mold 0,30–0,42, GT3 0,22–0,38 — Hình 2) nhưng **precision giảm ~0,06**: các nháp trúng mold bị bỏ khỏi cả tử lẫn mẫu → phần nháp còn lại có tỉ lệ trúng thấp hơn. F1 gần như không đổi (±0,03). **Thứ hạng các nhánh không đổi**; RF-DETR vẫn hơn N3 rõ. Vượt mục tiêu nghiên cứu R@10 ≥ 0,55 (QĐ 143) **chỉ khi bỏ mold** (VALID R0-full / R1-tile 0,62) — mục tiêu F1 0,60 vẫn chưa đạt. → Mold là nút thắt của recall; discoloration quá ít vết (VALID 1, GT3 3) để đo riêng.

*(2) Box quá to — luật ghép "chạm" vs IoU.* Luật chính (ghép tâm 1–1, cạnh = chạm, CA-051) tính một nháp là "trúng" nếu **chạm** vết, kể cả nháp to gấp nhiều lần vết. Ví dụ ảnh (Hình 5–8) cho thấy R0-full sinh **box dài gần hết chiều cáp** (hẹp hơn ngưỡng "cả dải" 0,8 nên không bị lọc) chạm nhiều vết một lúc.

| Nhánh (cuối) | Diện tích nháp / vết (trung vị cặp ghép) | R chạm | R IoU ≥ 0,1 | **R IoU ≥ 0,3** | R IoU ≥ 0,5 |
|---|---|---|---|---|---|
| VALID R0-full | **× 4,6** | 0,52 | 0,30 | **0,17** | 0,08 |
| VALID R1-full | × 1,8 | 0,37 | 0,24 | 0,15 | 0,06 |
| VALID R0-tile | × 0,9 | 0,49 | 0,44 | **0,30** | 0,17 |
| VALID R1-tile | × 0,9 | 0,52 | 0,45 | **0,31** | 0,19 |
| VALID N3 | × 0,9 | 0,29 | 0,26 | 0,15 | 0,08 |
| GT3 R0-full | **× 6,3** | 0,52 | 0,30 | **0,17** | 0,08 |
| GT3 R1-tile | × 0,7 | 0,45 | 0,39 | **0,29** | 0,20 |

![Hình 1c. Recall theo luật ghép: chạm (thước chính) vs IoU ≥ 0,1 / 0,3; ×N = box nháp to gấp N lần vết](figs/fig1c_luat_ghep_cham_vs_iou.png)

**Đọc:** khi đòi box **khớp vết** (IoU ≥ 0,3), **nhánh ô dải cáp gấp ~1,8 lần nhánh cả ảnh** (GT3 R1-tile 0,29 vs R0-full 0,17; VALID 0,31 vs 0,17). Lợi thế của R0-full trên GT3 theo luật "chạm" (0,52 vs 0,45) **đến từ box quá to** (× 6,3 diện tích vết) — với người sửa nhãn, box to gấp 6 lần vẫn phải vẽ lại → không tiết kiệm công (QĐ 117). Đây là chỉ số phụ đã ghi trong README §0 trước khi chạy, nhưng **đọc sau khi xem GT3** → mô tả, không đổi nhãn luật 2b (R1-tile vs R0-full vẫn INCONCLUSIVE theo thước chính); củng cố QĐ 152 (giữ R1-tile, quyết ở D5 trên I-gold) và **đề nghị D5 chấm thêm IoU ≥ 0,3 + tỉ lệ diện tích** cạnh luật chạm.

**Dữ liệu theo IoU ≥ 0,3 (V0, 2026-10-27, CONS-048 P5 — dự đoán bản thử `runs/LVL-EXP-056/preds_*_valid.json`, cùng VALID):** bản thử 45 ảnh → chính thức 85 ảnh (cùng checkpoint best): R0-full 0,02 → 0,12 · R1-full 0,12 → 0,11 · R0-tile 0,22 → 0,30 · R1-tile 0,23 → 0,32 (checkpoint cuối R1-tile 0,31). → thêm dữ liệu giúp thật ở nhánh ô (+0,08…+0,09) và R0-full (+0,10) khi đòi box khớp vết, **nhỏ hơn nhiều** so với 0,08 → 0,52 theo luật chạm.

*(3) Box "cả dải".* Bỏ nháp có cạnh ngắn ≥ 0,8 bề rộng dải (RPT-032 đề xuất 1) chỉ đổi R ≤ 0,02 ở bản chính thức (bản thử: −0,08…−0,12) → model 85 ảnh hầu như **không còn** box cả dải; vấn đề nay là box **dài** chứ không phải box **rộng**.

![Hình 1b. Độ nhạy: bỏ nháp box cả dải (checkpoint cuối)](figs/fig1b_bo_box_ca_dai.png)

*(4) Theo lớp và bề rộng vết.* long_scratch là lớp nhánh ô dải làm tốt nhất (VALID R1-tile 0,78 vs R0-full 0,59); mold yếu ở mọi nhánh; deposit VALID chỉ 10 vết (R0-full 0,70 dao động mạnh — GT3 46 vết: 0,35 / 0,24). Vết mảnh ≤ 13 px: ô dải 0,40–0,47 vs cả ảnh 0,38 vs N3 0,11; vết > 19 px: cả ảnh 0,72 (box to dễ chạm vết to).

![Hình 2. Recall@10 theo lớp — VALID và GT3, checkpoint cuối](figs/fig2_recall_theo_lop.png)

![Hình 4. (a) Recall theo K = 1…10 · (b) Recall theo bề rộng vết — VALID, checkpoint cuối](figs/fig4_recall_theo_k_va_be_rong.png)

*(5) Checkpoint và dữ liệu.* Best (chọn theo mAP trên VALID) vs cuối lệch −0,04…+0,02, riêng R1-full **−0,16** → checkpoint best không đáng tin để chọn. Thêm 40 ảnh task 44: nhánh cả ảnh tăng mạnh (R0-full 0,08 → 0,51; *giả thuyết V3:* phần lớn nhờ học sinh box dài — diện tích × 4,6 — chưa kiểm); nhánh ô dải gần như giữ nguyên theo luật chạm. Đường R@K (Hình 4a) chưa bão hoà ở K = 10 với mọi nhánh RF-DETR (N3 phẳng từ K ≈ 7).

![Hình 3. (a) Checkpoint best vs cuối · (b) bản thử 45 ảnh vs chính thức 85 ảnh (VALID)](figs/fig3_checkpoint_va_du_lieu.png)

*(6b) Gọi tên (naming) — nhánh nhiều lớp R1, model chính thức (Andy #1942; cùng cách §4f: trong các cặp ghép tâm 1–1 @ K 10 = nháp **đúng chỗ**, % nháp có `cls` = lớp Andy vẽ; top-1 — RF-DETR chỉ trả 1 lớp / box).* Mốc "đoán 1 lớp nhiều nhất" = tỉ lệ lớp đông nhất trong các vết đúng chỗ (đoán mù một tên cho mọi nháp).

| Tập · nhánh | Đúng chỗ / vết | **Đúng tên / đúng chỗ (top-1)** | Mốc đoán 1 lớp | Đúng chỗ + đúng tên / vết | crushed | long_scratch | mold | deposit | Model gọi là (đếm) |
|---|---|---|---|---|---|---|---|---|---|
| VALID R1-full best | 91 / 172 | 0,23 | 0,36 (mold) | 0,12 | 0 / 29 | 21 / 21 | 0 / 33 | 0 / 7 | long_scratch 81 |
| VALID R1-full cuối | 63 / 172 | 0,35 | 0,37 (crushed) | 0,13 | 17 / 23 | 5 / 14 | 0 / 22 | 0 / 3 | crushed 41 · long_scratch 21 |
| VALID R1-tile best | 85 / 172 | 0,46 | 0,34 | 0,23 | 27 / 29 | 10 / 25 | 2 / 27 | 0 / 4 | crushed 62 · long_scratch 18 |
| **VALID R1-tile cuối** | 89 / 172 | **0,43** | 0,38 | 0,22 | 28 / 34 | 9 / 29 | **1 / 23** | 0 / 3 | crushed 60 · long_scratch 22 |
| VALID R1-tile 50 % cuối | 79 / 172 | 0,53 | 0,33 | 0,24 | 25 / 26 | 6 / 24 | 11 / 25 | 0 / 4 | crushed 50 · mold 15 |
| **GT3 R1-tile cuối** | 114 / 254 | **0,45** | 0,39 | 0,20 | 39 / 44 | 6 / 27 | **4 / 18** | 0 / 11 | crushed 80 · long_scratch 12 |

![Hình 9. Gọi tên bằng RF-DETR nhiều lớp: (a) đúng tên / nháp đúng chỗ so mốc đoán 1 lớp · (b)(c) ma trận nhầm R1-tile cuối trên VALID và GT3](figs/fig9_goi_ten.png)

**Đọc:** RF-DETR nhiều lớp **chưa gọi tên được** — model **dồn về `crushed`** (60 / 89 nháp VALID, 80 / 114 GT3): đúng crushed 82–89 %, nhưng long_scratch 22–31 %, **mold 4–22 %**, deposit 0 % (mold / long_scratch / deposit / other → bị gọi là crushed). Top-1 0,43–0,45 **chỉ hơn mốc đoán mù 1 lớp 0,05–0,06**; cùng một công thức train mà mỗi lần train dồn về lớp khác (R1-full best → long_scratch, cuối → crushed; R1-tile 50 % → crushed + mold) → tên **không ổn định**. Đúng chỗ **và** đúng tên chỉ ~**20–24 %** số vết. Không so thẳng với gọi tên bằng ảnh mẫu EXP-053 (logistic **top-1 0,48 / top-3 0,80** trên box Andy GT3 — oracle-box, tập / box khác); nhưng ảnh mẫu cho được top-3 và không dồn lớp. → Khớp **QĐ 134**: dùng RF-DETR làm **nguồn vị trí**; tên lấy từ **ảnh mẫu** (D2 — EXP-052 v0.3, chờ Andy duyệt README) và hiển thị trong CVAT dạng **gợi ý top-3 + `needs_review`** (FID-019), không tự gán. Lý do có thể (V3, chưa kiểm): lớp lệch (crushed 224 / 566 box train), box cùng lúc phải học vị trí + tên với 85 ảnh.

*(6c) R0-full và R1-tile bắt vết khác nhau? (V0, 2026-10-27, CONS-048 GPT P0-2; dự đoán đã lưu, checkpoint cuối, K 10; [results/chinh_thuc/bo_sung_R0full_R1tile.json](results/chinh_thuc/bo_sung_R0full_R1tile.json)).* Mỗi vết Andy xếp vào: cả hai bắt · chỉ R0-full · chỉ R1-tile · cả hai sót. "Hợp (oracle)" = R nếu biết trước nháp nào đúng — **trần lý thuyết, không phải hiệu suất triển khai** (gộp thật phải giữ ngân sách 10 nháp / ảnh → thấp hơn).

| Tập · luật | Cả hai | Chỉ R0-full | Chỉ R1-tile | Cả hai sót | R hợp (oracle) | R từng nhánh |
|---|---|---|---|---|---|---|
| VALID · chạm | 56 | 34 | 33 | 49 | **0,72** | 0,52 / 0,52 |
| VALID · IoU ≥ 0,3 | 13 | 17 | **40** | 102 | 0,41 | 0,17 / 0,31 |
| GT3 · chạm | 76 | 57 | 38 | 83 | **0,67** | 0,52 / 0,45 |
| GT3 · IoU ≥ 0,3 | 18 | 24 | **55** | 157 | 0,38 | 0,17 / 0,29 |

**Đọc:** hai nhánh **bổ sung nhau rõ** — theo luật chạm mỗi nhánh có ~35–55 vết nhánh kia sót (mold: VALID 14 / 12, GT3 24 / 11; long_scratch nghiêng R1-tile; crushed GT3 nghiêng R0-full). Theo IoU ≥ 0,3, phần riêng chủ yếu của R1-tile. Gợi ý: **gộp R0-full + R1-tile** (union → NMS → top 10) là ứng viên có trần cao nhất hiện có — nhưng chưa đo bản gộp thật; chỉ thử trên VALID với ngân sách K = 10 + FP cố định, không chọn trên GT3 (GT3 ở bảng này chỉ mô tả).

*(6d) E1 — chẩn đoán vết sót (V0, 2026-10-27 15:22 UTC, QĐ 154 / 156; [e1_diag.py](e1_diag.py) → [results/chinh_thuc/e1_diag.json](results/chinh_thuc/e1_diag.json); dự đoán lại VALID + GT3 với checkpoint cuối **không cắt top-10**, lưu cả nháp thô `runs/LVL-EXP-056/chinh_thuc/raw_*.json`; chỉ mô tả — GT3 không dùng để chọn).* Mỗi ảnh R1-tile sinh ~900 nháp thô → ~317 sau NMS; R0-full ~290 → ~215.

| Tập · nhánh | Trúng @10 | Chạm nhưng nháp đã ghép vết khác | Chỉ chạm ở hạng 11–20 | Hạng > 20 | Bị NMS / mép ô / không nháp | **Vết có nháp KHỚP (IoU ≥ 0,3) ở đâu đó** | trong đó top-10 / 11–20 / > 20 | Không nháp khớp |
|---|---|---|---|---|---|---|---|---|
| VALID R1-tile (172) | 89 | 8 | 34 | 41 | 0 / 0 / 0 | **150 (87 %)** | 54 / 26 / 70 | 20 |
| VALID R0-full (172) | 90 | **69** | 3 | 10 | 0 / — / 0 | 80 (47 %) | 30 / 9 / 39 | **92** |
| GT3 R1-tile (254) | 114 | 16 | 44 | 80 | 0 / 0 / 0 | **206 (81 %)** | 73 / 34 / 99 | 43 |
| GT3 R0-full (254) | 133 | **107** | 6 | 8 | 0 / — / 0 | 136 (54 %) | 42 / 22 / 72 | **115** |

*(Cột "khớp ở đâu đó" gồm cả 2–5 vết chỉ có nháp khớp trước NMS.)* R@K luật chạm (K > 10 chỉ chẩn đoán): VALID R1-tile K 5 / 10 / 15 / 20 = 0,29 / 0,52 / 0,63 / 0,70 · R0-full 0,35 / 0,52 / 0,60 / 0,68.

![Hình 10. E1 — vì sao vết trúng / sót và recall theo K 1…20 (VALID + GT3, checkpoint cuối)](figs/fig10_e1_vet_sot.png)

**Đọc:** không vết nào "không có nháp" hay "bị NMS loại" theo luật chạm (với ~300 nháp / ảnh, chạm dễ xảy ra ngẫu nhiên → xem cột IoU 0,3). **R1-tile: mô hình THẤY ~85 % vết** (có nháp khớp IoU ≥ 0,3) **nhưng xếp điểm sai** — 96 / 172 vết VALID chỉ có nháp khớp ở hạng > 10 → **nút thắt là xếp hạng / điểm, không phải phát hiện.** **R0-full: hình dạng box sai** — 92 / 172 vết không có nháp nào khớp; nó "trúng" nhờ box to chạm nhiều vết (69 vết VALID bị tranh 1–1). → Đòn bẩy rẻ mới (chưa đo): **sắp xếp lại nháp R1-tile** (vd. hạn mức nháp theo ô / theo vùng, hoặc chấm lại điểm) — vì nháp đúng đã có sẵn.

*(6e) E2 — kiểm chéo 5 phần theo lượt quay (V0, 2026-10-27 17:32 UTC, QĐ 156 + Andy #1960; luật GHI TRƯỚC RPT-033 §I; [cv_e2.py](cv_e2.py) → [results/cv_e2/cham.json](results/cv_e2/cham.json); 100 ảnh / 738 vết / 15 lượt + `old_defect_folder`, dự đoán ngoài-phần, checkpoint cuối, K 10; train ~24 phút / phần).*

| Nhánh | R chạm [KTC lượt] | P | F1 | FP / ảnh | R IoU ≥ 0,3 | Diện tích | Luật 2b vs R1-tile |
|---|---|---|---|---|---|---|---|
| R1-tile (mốc) | 0,550 [0,49; 0,64] | 0,406 | 0,467 | 5,94 | **0,344** | × 0,78 | — |
| R0-full | 0,564 | 0,416 | 0,479 | 5,84 | 0,168 | **× 6,66** | INCONCLUSIVE (ΔR +0,014, 6 / 15) |
| **gộp R0 + R1** | **0,599** [0,55; 0,67] | **0,442** | **0,509** | 5,58 | 0,332 | × 0,99 | INCONCLUSIVE — ΔR **+0,049** (< +0,05), 9 / 15 lượt, P < 0,5 |
| R1-tile hạn mức theo ô | 0,545 | 0,402 | 0,463 | 5,98 | 0,343 | × 0,77 | INCONCLUSIVE (ΔR −0,005) |

![Hình 11. E2 — kiểm chéo 5 phần theo lượt quay: R / P / F1 luật chạm và R IoU ≥ 0,3; ×N = diện tích nháp / vết (e2_fig.py)](figs/fig11_e2_kiem_cheo.png)

**Đọc:** **không nhánh nào thắng theo luật ghi trước** → giữ R1-tile (QĐ 152). **Gộp** gần ngưỡng nhất (ΔR +0,049, F1 cao nhất 0,51, P cao nhất, diện tích × 1, 9 / 15 lượt) nhưng hụt +0,05 và P < 0,5 (mọi nhánh P < 0,5 ở kiểm chéo — mỗi phần train ít ảnh hơn); IoU 0,3 không tăng (0,33 vs 0,34). **Hạn mức theo ô không giúp** → vấn đề xếp hạng E1 không do dồn nháp vào một ô. So VALID 3 lượt (§4g: R1-tile 0,52, R0-full 0,52): trên 15 lượt R0-full vẫn ngang R1-tile theo luật chạm nhưng IoU 0,3 chỉ bằng một nửa — **kết luận §4h (2) đứng vững trên tập lớn hơn**.

*(6f) E3 — rà nháp "sai" trên VALID (đang chờ Andy; QĐ 154 / 156 / 157; [e3_task.py](e3_task.py) → `runs/LVL-EXP-056/e3/e3_build.json`, V0 27/10).* FP top 10 chấm như `score_valid` tái lập đúng: R1-tile 61 · R0-full 60. Trong đó **42 / 61 và 47 / 60 chạm box Andy đã vẽ** (nháp trùng vết đã ghép / nằm trên shadow / vùng bỏ qua) → không thể là vết sót; chỉ **19 + 13** nháp không chạm box Andy nào → gộp hai nhánh **28 vùng** (inspection_29 12 · 15 10 · 22 6) → **CVAT task 46** (nhánh ẩn, box Andy quanh đó hiện tham khảo) → Andy #1997 "hình khá mờ": **task 47** bản v2 (`build_v2 --v2`: cắt ≥ 448 px, phóng 2× Lanczos, PNG, ghép gốc + CLAHE chỉ để nhìn; ảnh khách gốc chính là JPEG này — không có nguồn sắc hơn); task 46 bỏ, giữ nguyên. Điểm RF-DETR của 28 nháp: 0,09–0,41 (trung vị 0,13) — máy cũng **không chắc** ở các vùng này.
**Kết quả (V0, kéo 27/10 21:05 UTC, `runs/LVL-EXP-056/e3/e3_result_v2.json`):** 28 / 28 có kết luận — **`vet_that` 16** (long_scratch 7 · mold 4 · crushed 3 · deposit 2) · **`khong_phai_vet` 12** · `khong_chac` 0 · 1 mục là **sửa box cũ** (e3_011, khung xanh trùng box `long_scratch` cũ) → **15 vết mới** Andy đã sót. Theo nhánh: R1-tile 10 / 15 mục là vết thật · R0-full 6 / 13. **Ước nhanh (V1, chưa chấm lại chính thức):** nếu các nháp đó thành trúng, P VALID R1-tile ~0,59 → ~0,66, R0-full ~0,60 → ~0,64; R gần như không đổi (thêm 15 vết vào mẫu số, thêm ~10 / ~6 trúng). Chấm lại chính thức = dựng **VALID v2** (+15 vết, sửa 1 box) → chấm lại mọi nhánh (CPU) — bước sau. **Lượt 1 khoá** (`e3_result_v2_turn1.json`, sha256 `81b845d10cec3f30…`); Andy làm **lượt 2** trên cùng task 47 theo **QĐ 158** (mold + deposit giữa hai sợi → `khong_phai_vet`) → `pull --turn 2` → so hai lượt.
**Lượt 2 (V0, kéo 27/10 21:13 UTC, `e3_result_v2_turn2.json`):** `vet_that` **8** (long_scratch 5 · crushed 2 · 1 chưa chọn lớp — e3_016) · `khong_phai_vet` 20. **Bản chốt lượt 2** `e3_result_v2_turn2_chot.json` (sha256 `6620d6c27e0bd7c3…`): e3_016 lớp = `long_scratch` (Andy #2013, ghi tay, trường `sua_tay`; tệp kéo về giữ nguyên) → **long_scratch 6 · crushed 2**. Đổi so lượt 1: 10 khung — 4 mold + 2 deposit giữa hai sợi + e3_021 (vệt giữa hai sợi) → `khong_phai_vet` (đúng QĐ 158); thêm e3_024 (crushed) · e3_010 (long_scratch) → `khong_phai_vet`; e3_016 ngược lại `khong_phai_vet` → `vet_that`. Theo nhánh: R1-tile 6 / 15 · R0-full 2 / 13. Ước nhanh (V1): P R1-tile ~0,59 → ~0,63 · R0-full ~0,60 → ~0,61. → Phần lớn "vết Andy sót" ở lượt 1 là **mold / rãnh bẩn** — tách theo QĐ 158 thì chỉ còn ~7–8 vết hư hại thật bị sót trên VALID. Andy ghi nhận nhiều nhận định về lớp khi làm task này (mold / deposit / rãnh sợi bị đen) → [REF-004 §2d](../../docs/records/references/LVL-REF-004_20261027_MUC_DO_NGHIEM_TRONG_HU_HAI_DAY_DAN.md) — **ghi nhận, phân tích sau full pipeline** (Andy #2008). Hệ quả đọc trước: phần lớn FP là **nháp trùng / trên bóng** chứ không phải vết người sót → E3 chỉ có thể nâng P tối đa ~28 / 150 nháp; nháp trùng là việc của xếp hạng / bớt trùng (EXP-062 C2). Kết quả → VALID v2 → chấm lại.

*(6) Ví dụ ảnh* — quy tắc chọn ghi trước trong code: mỗi video VALID lấy ảnh **nhiều vết nhất** + ảnh GT3 nhiều vết nhất (không chọn theo kết quả). Xanh lá = vết Andy (nhạt = mold / discoloration) · xanh dương = nháp trúng (luật chạm) · đỏ = nháp sai · top 10. Thấy rõ: R0-full box dài phủ nhiều sợi; R1-tile box nhỏ bám vết, bỏ sót nhiều vết mold nhạt.

![Hình 5. VALID inspection_15 — R0-full trúng 8 / 15, R1-tile 7 / 15 (theo luật chạm)](figs/fig5_vi_du_valid_inspection_15.png)

![Hình 6. VALID inspection_22 — R0-full 5 / 9, R1-tile 4 / 9](figs/fig6_vi_du_valid_inspection_22.png)

![Hình 7. VALID inspection_29 — R0-full 9 / 26, R1-tile 10 / 26](figs/fig7_vi_du_valid_inspection_29.png)

![Hình 8. GT3 inspection_22 — R0-full 6 / 20, R1-tile 5 / 20](figs/fig8_vi_du_gt3_inspection_22.png)

## 5. Kết luận: PROVISIONAL_WINNER / INCONCLUSIVE
1. **RF-DETR là nguồn nháp vị trí: PROVISIONAL_WINNER so với N3** — mọi nhánh (trừ R1-full checkpoint cuối) vượt N3 trên VALID (R ~0,5 vs 0,29, 3 / 3 video).
2. **Ô dải cáp vs cả ảnh: INCONCLUSIVE theo thước chính (luật chạm)** — 85 ảnh: VALID ngang nhau; GT3 R0-full hơn R1-tile 0,07 (R1-tile hơn 2 / 13 video). **Nhưng §4h (2):** box R0-full to gấp 4,6–6,3 lần vết; đòi khớp vết (IoU ≥ 0,3) thì **ô dải gấp ~1,8 lần cả ảnh** (GT3 0,29 vs 0,17) → lợi thế cả ảnh theo luật chạm là do box quá to, không tiết kiệm công vẽ. Đọc sau khi xem GT3 → mô tả, không đổi nhãn luật.
3. **Nhánh được chọn (R1-tile cuối) KHÔNG thắng mốc trên GT3** → không đổi nhánh sau khi xem GT3 (§2.6); hướng pipeline theo **QĐ 152**: giữ R1-tile cho D9, so thêm R0-full trên **I-gold** (vẽ mù, độc lập — task 45) ở D5 rồi mới quyết.
4. **Đường học:** 39 → 85 ảnh, R1-tile cuối 0,46 → 0,52 (VALID 3 video, KTC rộng) — còn tăng nhẹ, chưa thấy bão hoà; nhánh cả ảnh tăng mạnh nhất theo dữ liệu.
5. **Checkpoint best vs cuối:** chênh tới ±0,16 (R1-full) → chọn best trên VALID không tin được; dùng checkpoint cuối (khớp FID-019).
6. **Mold là nút thắt recall** (§4h (1)): bỏ mold + discoloration → R +0,10 (VALID R0-full / R1-tile 0,62 — vượt mục tiêu R 0,55), P −0,06, F1 ±0,03; thứ hạng nhánh không đổi. Discoloration quá ít vết để đo riêng.
7. **Gọi tên: RF-DETR nhiều lớp KHÔNG dùng để gọi tên** (§4h (6b)) — top-1 0,43–0,45 trên nháp đúng chỗ, chỉ hơn đoán mù 1 lớp ~0,05; dồn về crushed, mold 4–22 %; đúng chỗ + đúng tên ~20 % vết. Tên → ảnh mẫu (D2 / EXP-052) dạng gợi ý top-3 + `needs_review` (QĐ 134, FID-019).
8. **Đề nghị cho D5 (I-gold, QĐ 152):** chấm R1-tile vs R0-full bằng luật chạm **và** IoU ≥ 0,3 + tỉ lệ diện tích nháp / vết (ghi vào README EXP-059 trước khi chạy D5 — cần Andy duyệt).

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chỉ thêm nhãn rồi train lại như EXP-051 (không tách được "thiếu nhãn" với "nhìn không thấy") · không tăng `resolution` cả ảnh lên cao (GPU 8 GB; ô dải cáp đạt độ phân giải gốc với chi phí thấp hơn — V3) · không train trên 53 ảnh cũ chưa rà (CONS-044 r2-6) · không chọn trên GT3 (QĐ 142) · RF-DETR nhiều lớp không thay gọi tên bằng ảnh mẫu (QĐ 134).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.7 | 2026-10-27 | §4h (6d) E1 chẩn đoán vết sót (R1-tile thấy ~85 % vết nhưng xếp hạng sai; Hình 10) · (6e) E2 kiểm chéo 5 phần 100 ảnh / 15 lượt (không nhánh nào thắng; gộp ΔR +0,049) · số IoU bản thử (CONS-048 P5) · R0 / R1 bổ sung nhau (6c) |
| v0.6 | 2026-10-27 | **Gọi tên trên model chính thức** (Andy #1942 "không thấy đề cập gọi tên naming"): §4h (6b) bảng + Hình 9 (top-1 vs mốc đoán 1 lớp, ma trận nhầm VALID / GT3) · §5 mục 7 (đề nghị D5 → mục 8) · `report_figs.py` thêm `naming` |
| v0.5 | 2026-10-27 | **Phân tích + hình** (Andy #1941 "chưa phân tích, chưa có hình minh hoạ và biểu đồ accuracy so sánh có mold discoloration và không"): §4h — có / không mold + discoloration · box quá to (chạm vs IoU 0,1 / 0,3 / 0,5, tỉ lệ diện tích) · box cả dải · theo lớp / bề rộng / K · best vs cuối · bản thử vs chính thức · 4 ví dụ ảnh (quy tắc chọn ghi trước) — 9 hình `figs/`, `report_figs.py`; §5 thêm 6–7, sửa 2 · chỉ đọc dự đoán đã lưu, không chọn lại nhánh |
| v0.4 | 2026-10-27 | **Chạy chính thức sau task 44** (Andy #1936 "ok"): §4g (85 ảnh train, 5 nhánh, best + cuối) + GT3 một lần (Andy #1938 "ok R1-tile" — R1-tile cuối R 0,45 vs mốc R0-full 0,52, INCONCLUSIVE) + §5 kết luận + QĐ 152 (Andy #1939 "c") · tiêu chí §2 không đổi; thêm `--run` / `--ckpt` / `cable` / `gt3` vào `exp056.py` |
| v0.3 | 2026-10-26 | §4f chẩn đoán gọi tên theo lớp R1 (Andy #1860) + Word `report_v0.3.docx` (giữa kỳ — bản thử trước task 44; kết quả §4a–§4d phiên 25/10 ghi vào bản này) · tiêu chí §2 không đổi |
| v0.2 | 2026-10-25 | **APPROVED** — Andy #1837 "duyệt all và code ngay" (QĐ 144, duyệt gộp; chính thức sau task 44); nội dung = v0.1 |
| v0.1 | 2026-10-25 | Bản đầu theo **FID-018 v1.4 APPROVED** §3.4.3 (Andy #1836 "viết read me exp cho xong"): 2 × 2 {1 lớp, nhiều lớp} × {cả ảnh 512, ô dải cáp gần × 1} (QĐ 135) · manifest khoá chung tách video, chỉ ảnh `annotation_complete` (53 ảnh cũ sau task 44) · đường học 50 / 100 % + luật đọc (QĐ 141) · R2 / R3 có điều kiện (QĐ 142) · luật 2b + ngân sách FP, `PROVISIONAL_WINNER` / `PRODUCTIVITY_NOT_VERIFIED` (QĐ 143) · không `promote`. Chờ Andy **duyệt gộp** EXP-054 / 055 / 056 |
