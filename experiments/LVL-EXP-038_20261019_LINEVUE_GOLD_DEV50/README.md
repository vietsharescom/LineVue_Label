# LVL-EXP-038 — Gold LineVue (trước gọi gold-dev50, QĐ 68): nhiều model đề xuất vết (GPT box, GPT cắt cáp phóng to, vùng nóng DINOv2 / PatchCore / AnomalyCLIP) → SAM 3 mask → Andy xác minh trong CVAT (2 vòng) → đóng băng làm thang đo, chấm ngược EXP-036 / 037
ID: LVL-EXP-038 | Version: v1.2 | Status: DONE | Date: 2026-10-19
Truy vết: **QĐ 67** (Andy #1075–#1082) · **QĐ 68** (Gold LineVue = VALIDATION, #1097 / #1098) · FID-014 v1.3 · James [20261019_james_50_anh_loi_ro.md](../../docs/records/source/20261019_james_50_anh_loi_ro.md) · FID-003 **v2.3** §3.4b (gold-dev50) + §3.3 (đóng băng) · SRS-CS-002 / 003 / 004 (người gán gold, không train, chấm mọi model) · slide 2 ô "People verify — Fix drafts in CVAT; labels saved" · nguồn [20261019_andy_auto_label_nhieu_khach.md](../../docs/records/source/20261019_andy_auto_label_nhieu_khach.md) §6 · tái dùng EXP-037 (GPT + SAM 3), EXP-031 (map DINOv2 / PatchCore / AnomalyCLIP), EXP-022 (mask cáp S0 + ảnh cắt cáp), FID-004 (SAM 3 box → mask) · không thay Gold FID-014 / 50 ảnh bàn giao QĐ 65
Owner: Andy Phan | Author: Claude | Phần nặng: `runs/LVL-EXP-038/` (ngoài git) · bộ đáp án: `projects/linevue/gold_dev50/v1/` (ngoài git, hash ghi ở đây)

> **v1.0 APPROVED — Andy #1083 "ok"**: duyệt kế hoạch + luật §2c + cho dùng S6 / S7 (model EXP-010 train trên Hydro CC BY-NC-SA) làm **công cụ gợi ý nội bộ** (không giao khách, không vào sản phẩm).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Có **thang đo vị trí vết** cho LineVue (Andy #1075: "làm gì cũng phải có thang đo tiêu chuẩn") — đáp án do **Andy xác minh**, AI chỉ đề xuất + vẽ mask cho nhanh (#1078) · dùng chấm ngược GPT (EXP-037) / Qwen (EXP-036) và model sau (YOLO, Stage 2) |
| Chỉ số | Bộ đáp án: số vết / ảnh, số ảnh có vết, nguồn từng vết, thời gian Andy · Chấm ngược (E10 vị trí): **recall theo vết** + precision box @ IoU 0,3, mask IoU, số đề xuất bị xoá / ảnh — theo từng nguồn |
| Đầu vào | 50 ảnh LineVue `train_dev` (mẫu EXP-017 / 037: 25 anomaly + 25 good) |
| Đầu ra | task CVAT vòng 1 / 2 · `gold-dev50 v1` (annotations + `gold_manifest.json` + hash) · bảng chấm ngược |
| Kết quả | (V0) **Gold LineVue v1** đóng băng: 50 ảnh, **188 vết** (crushed 73 · long_scratch 56 · spaced_strand 36 · deposit 12 · other 8 · welded_strand 3), Andy: Anomaly 45 / Good 5; **20 / 25 ảnh khách 'good' có vết** · chấm ngược mức vết F1: **GPT cắt cáp ×2 0,44** (P 0,77 R 0,31) · GPT nguyên khung 0,26 (R 0,15) · Qwen 4B 0,07 · point ≤ 0,04 · Hydro mask: GPT box → SAM 3 0,425 ≈ trần 0,483 |
| Kết luận | **ĐẠT** — khuyến nghị GPT box (cắt cáp) → SAM 3 làm **nháp** Stage 1; detector cuối = model train trên nhãn LineVue (§5) |

## 1. Vì sao (tóm tắt trao đổi #1071–#1080)
- EXP-037 chỉ chấm được **cấp ảnh** (nhãn khách good / anomaly) → ảnh có nhiều vết, GPT khoanh 1 vết vẫn tính "đúng" (Andy khoanh ảnh 1 / 2 Figure 1, #1072) → không biết recall theo vết.
- Gold FID-014 (80 ảnh gán mù) cần rubric khoá + lâu; Andy chọn cách nhanh, vẫn là **người quyết**: AI đề xuất → Andy giữ / xoá / vẽ thêm (#1076–#1078). Không leak train vì không model nào train trên 50 ảnh này (#1077).
- Nguồn đề xuất (#1079): gộp nhiều nguồn để Andy có nhiều gợi ý nhất; bỏ Qwen (box cả cáp / bu-lông — EXP-036 → thêm rác).

## 2. Kế hoạch (chốt trước khi chạy)
### 2a. Nguồn đề xuất (mọi đề xuất → SAM 3 box → mask; chỉ giữ đề xuất nằm trên sợi cáp)
| Mã | Nguồn | Có sẵn | Cách lấy box |
|---|---|---|---|
| S1 | GPT A-box (EXP-037) | ✅ `runs/LVL-EXP-037/sam.jsonl` | box GPT, mask SAM 3 đã có |
| S2 | **GPT trên ảnh cắt cáp + phóng to** (mới) | chạy 50 lượt `gpt-6.1-sol` (< 0,5 USD V2) | ảnh cắt theo `crop_xyxy` (EXP-022, `cable_map_full.csv`) → ×2 LANCZOS — **đính chính CA-043 (2026-10-22, V0 `exp038.py` dòng 77–80): không xoay; cột `rot90` không dùng** — prompt A-box EXP-037; box đổi về toạ độ ảnh gốc |
| S3 | Vùng nóng DINOv2 cả khung (EXP-031, AUROC 0,845) | ✅ `runs/LVL-EXP-031/maps_dinov2_full.npz` (23 × 42 ô, đủ 50 ảnh — V0) | trong mask cáp: ô ≥ phân vị 95 của ảnh đó → nối vùng → box (tối đa 3 vùng / ảnh) |
| S4 | Vùng nóng PatchCore | ✅ `maps_patchcore.npz` | như S3 |
| S5 | Vùng nóng AnomalyCLIP | ✅ `maps_anomalyclip.npz` | như S3 |
| S6 | **RF-DETR Small 7 lớp** LVL tự train trên Hydro TRAIN v3 (EXP-010; gold Hydro box F1 có lớp 0,64–0,66, không lớp 0,70) | ✅ `runs/LVL-EXP-010/full/box_s0..2/` | box (+ lớp Hydro, hiện làm gợi ý), ngưỡng thấp để nhiều gợi ý → SAM 3 |
| S7 | **Mask2Former** Swin-T LVL tự train (EXP-010) | ✅ `runs/LVL-EXP-010/full/m2f_s0..1/` | mask trực tiếp (không qua SAM 3) + box bao mask |
S6 / S7 (Andy #1081 / #1082): train trên cáp **Hydro** (nền xanh, trong phòng) → LineVue (ngoài trời) là **khác miền** — có thể ra ít / không đề xuất; thử rẻ (máy tại chỗ). **Licence:** model train trên Hydro CC BY-NC-SA 4.0, EXP-010 ghi "chỉ nội bộ hydro_sim" → dùng làm **công cụ gợi ý nội bộ** cho Andy (không giao khách, không ghi vào sản phẩm) — **cần Andy quyết** (CLAUDE.md: licence hỏi trước).
Ngưỡng S3–S5 (phân vị 95, 3 vùng) là **luật lấy gợi ý**, không phải ngưỡng phát hiện — mục đích cho Andy nhiều gợi ý; chỉnh nếu vòng 1 quá ít / quá nhiều (ghi lại).

### 2b. Gộp + lọc
- Gom đề xuất trùng (box IoU ≥ 0,5) → 1 ứng viên, ghi danh sách nguồn (hồ sơ).
- Bỏ ứng viên có tâm ngoài mask cáp S0 (dãn 20 px) · bỏ box ôm > 60 % chiều dài đoạn cáp nhìn thấy (kiểu "cả cáp").
- Tối đa 10 ứng viên / ảnh (ưu tiên nhiều nguồn cùng thấy, rồi S1 / S2).
- CVAT: 1 nhãn `ung_vien` (mask + box), **không hiện tên nguồn** · thuộc tính ẩn `so_nguon` (số nguồn cùng thấy — Andy bật xem nếu muốn).

### 2c. Andy xác minh (luật — QĐ 67)
- **Vòng 1:** mỗi ảnh — ứng viên đúng vết → giữ (sửa mask nếu cần) · sai → xoá · vết sót → kéo box nhãn `vet_sot` · xong ảnh → tag `da_xem`. Ảnh không có vết → để trống + tag `da_xem`.
- **Vòng 2:** Claude chạy SAM 3 trên mọi box `vet_sot` → đẩy mask lại → Andy duyệt / sửa / xoá.
- "Thế nào là vết": dùng hướng dẫn đợt 0 hiện có (`projects/linevue/label_review/HUONG_DAN_CVAT_DOT0_v1.1.md`, rubric r2a) — Andy quyết khi phân vân; ca khó gắn thuộc tính `uncertain`.
- **Luật kết luận cả ảnh (Andy #1120 / #1121):** ảnh sạch → tag `verdict` = Good; ảnh có ≥ 1 vết → **Anomaly** (tự suy, không cần tag); phân vân cả ảnh → tag Uncertain + mã.
- **Đáp án = quyết định của Andy.** Ghi nguồn từng vết tự động (`kept` / `edited` / `added_by_reviewer` + S1–S5) — chỉ là hồ sơ.
- **Không bao giờ train** trên 50 ảnh này (ghi vào manifest + kiểm khi build manifest train). Dùng để phát triển / so sánh; số nghiệm thu cuối chấm trên Gold FID-014 / 50 ảnh bàn giao.

### 2d. Đóng băng + chấm ngược
- `projects/linevue/gold_dev50/v1/`: `annotations.json` (mask RLE + box + `uncertain` + nguồn) · `gold_manifest.json` (người xác minh, ngày, thời gian, luật §2c, `annotation_hash`, `dataset_manifest_hash`, "do_not_train": true).
- Chấm ngược (sau đóng băng): GPT A-box / A-point / R (EXP-037), Qwen 4B (EXP-036, 20 ảnh), S2–S5 — recall theo vết, precision @ IoU 0,3, mask IoU; báo thêm recall trên vết `added_by_reviewer`.

### 2e. Công + chi phí
GPT S2: 50 lượt (< 0,5 USD V2) · S3–S5 + SAM 3: máy tại chỗ (~10 phút GPU) · Andy: vòng 1 ~1–1,5 giờ (V3), vòng 2 tuỳ số vết sót.

## 3. Cách chạy
`exp038.py --step gpt_crop` (S2) → `--step proposals` (S3–S5 + gộp + SAM 3) → `--step push1` (task CVAT vòng 1) → Andy → `--step pull1` → `--step sam_missed` + `--step push2` → Andy → `--step freeze` → `--step score`.

## 4. Kết quả
**Bước 1–3 (V0, 2026-10-19):**
- **S2 GPT cắt cáp phóng to ×2** (`runs/LVL-EXP-038/gpt_crop.jsonl`): 50 / 50 lượt, 0 lỗi · 97.953 token vào + 10.332 ra (~0,3 USD V2; ~1.550 token / ảnh, ít hơn ảnh nguyên khung 2.580) · có box ở **22 / 25** ảnh nhãn anomaly (S1 ảnh nguyên khung: 16 / 25) và 9 / 25 ảnh good · 75 box.
- **Đề xuất thô** (`raw_proposals.json`): S1 39 · S2 75 · S3 144 · S4 141 · S5 147 · **S6 RF-DETR 137 · S7 Mask2Former 250**.
- **S6 / S7 không dùng được trên LineVue (khác miền, như dự báo):** S6 125 / 137 box nằm **ngoài cáp** (thanh đỡ / bu-lông / nền), 12 ôm cả cáp · S7 208 / 250 ngoài cáp, 42 tô **cả sợi cáp** (độ dài = 100–178 % đoạn cáp) dù điểm cao (tới 0,97) → 0 ứng viên giữ lại. Model train trên Hydro (trong phòng, nền xanh) không chuyển sang LineVue (ngoài trời).
- **Gộp + lọc:** 933 thô → bỏ 333 ngoài cáp, 69 quá dài → **438 ứng viên** (4–10 / ảnh, trung vị 9; anomaly 8,6 · good 8,9) · nguồn đại diện: S1 33 · S2 37 · S3 138 · S4 121 · S5 109 · số nguồn cùng thấy: 1 nguồn 387 · 2 nguồn 47 · 3 nguồn 3 · 4 nguồn 1 → các nguồn **ít trùng nhau**.
- Mask: SAM 3 box → mask cho mọi ứng viên. Task CVAT **32** `linevue-exp038-gold-dev50-vong1` (50 ảnh, 438 mask nhãn `vet`, nhãn `vet_sot`, tag `da_xem`).
- Xem 1 ảnh (V3, Claude): ứng viên đều trên cáp; cụm đáy ảnh S1 + S2 cùng thấy; 1 ứng viên S4 ở mép trái giữa ảnh trúng một phần dải vết Andy khoanh (#1072), phần trên dải chưa có ứng viên → Andy vẽ `vet_sot`.

**Task CVAT tiếng Anh (QĐ 68, Andy #1101 "viết tiếng anh hết"):** task **33** `linevue-gold-v1-review` — 50 ảnh đổi tên **G001–G050** (xáo, không lộ nhãn khách qua tên tệp, FID-014 R6; bảng ánh xạ `runs/LVL-EXP-038/gold_en_map.csv` ngoài CVAT) · cùng 438 ứng viên. Nhãn:
| Nhãn | Loại | Thuộc tính |
|---|---|---|
| `verdict` | tag (1 / ảnh) | `decision`: not_set · Good · Anomaly · Uncertain · `uncertain_code`: U1_blurry · U2_borderline · U3_too_small · U5_other · `reason` |
| `defect` | mask (ứng viên) | `defect_type` · `uncertain` · `note` · `n_sources` |
| `missed_defect` | rectangle (vết sót → SAM 3 vẽ mask vòng 2) | `defect_type` · `note` |
`defect_type` (= rubric r2a `loai_vet`, dịch): 1_strand_break · 2_strand_lifted · 3_strand_gap · 4_dark_bright_streak · 5_foreign_material · 6_deformation · **7_pit_hole** (thêm Andy #1105: lỗ / rỗ trên mặt sợi) · **8_raised_rough** (thêm #1106: nốt kim loại nhô, gồ ghề, nhám) · light_dirt · light_scratch · discoloration · other. Task 32 (tiếng Việt) để nguyên, không dùng tiếp.

**Mỗi loại vết = 1 nhãn, 1 màu (Andy #1109)** — `recolor_task33.py`: nhãn `defect` + thuộc tính `defect_type` → **13 nhãn riêng**, màu sáng / bão hoà, khác màu cáp (bạc / xám) và nền (đất nâu / cây xanh): `candidate` (ứng viên máy chưa xác minh) #00FFFF · strand_break #FF0000 · strand_lifted #FF8000 · strand_gap #FFD400 · dark_bright_streak #FF00FF · foreign_material #0040FF · deformation #FF1493 · pit_hole #9400D3 · raised_rough #00FF40 · light_dirt #FFA07A · light_scratch #87CEFA · discoloration #DA70D6 · other_defect #ADFF2F (mỗi nhãn: `uncertain`, `note`). Chuyển 428 shape cũ (Andy đã chọn: discoloration 2 · pit_hole 2 · raised_rough 2 giữ đúng; còn lại → `candidate`); xoá nhãn `defect` rỗng. Xác minh = đổi nhãn `candidate` → loại vết, hoặc xoá.

**QĐ 69 (Andy #1115 / #1116) — thay danh mục trên bằng 7 lớp Hydro + `other`** (`hydro7_task33.py`): spaced_strand #FFD400 · deposit #0040FF · broken_strand #FF0000 · long_scratch #FF00FF · crushed #FF8000 · welded_strand #9400D3 · bent_strand #00FF40 · other #ADFF2F (vết đặc biệt LineVue, ghi `note`); định nghĩa = chuyên gia Hydro (EXP-037 §2b). Giữ `candidate`, `missed_defect`, `verdict`. 6 vết đã gán theo mã cũ (discoloration 2, pit_hole 2, raised_rough 2; khung 0–1) → `other` + note "was …" để Andy xem lại; xoá 12 nhãn cũ rỗng.

**Andy xác minh vòng 1 (V0, kéo task 33 → `runs/LVL-EXP-038/pull_r1.json`, 2026-10-19):** 50 / 50 khung đã xem · **188 vết** (crushed 73 · long_scratch 56 · spaced_strand 36 · deposit 12 · other 8 · welded_strand 3 · broken / bent 0) · 186 / 188 từ ứng viên (đổi nhãn, mask IoU ≥ 0,5 với mask ứng viên — nguồn S1 28 · S2 32 · S3 46 · S4 42 · S5 38), 2 vẽ mới · ~251 ứng viên xoá · 1 `candidate` còn (G007) · tag `verdict`: 5 ảnh Good (đều nhãn khách good), 45 ảnh có vết **chưa gắn verdict** · ảnh có vết: 25 / 25 nhãn khách anomaly và **20 / 25 nhãn khách good**.

**Đóng băng (V0, `exp038.py --step freeze`, 2026-10-20):** `projects/linevue/gold_linevue/v1/` (ngoài git) — `annotations.json` (188 vết, mask RLE + box + provenance) · `images.json` · `gold_manifest.json` · **annotation_hash `b1467104c4ed2d1e…`** · 50 ảnh: **Anomaly 45 · Good 5** (Andy) · nhãn khách → Andy: anomaly→Anomaly 25 · **good→Anomaly 20** · good→Good 5 · lớp: crushed 73 · long_scratch 56 · spaced_strand 36 · deposit 12 · other 8 · welded_strand 3 · nguồn: 186 từ ứng viên · 2 Andy vẽ thêm · `do_not_train: true` · chưa xem lại 15 % (Andy #1124 "ok").

**Chấm ngược trên Gold LineVue v1 (V0, `results/score_gold_v1.json`; box IoU 0,3 từ mask; cấp ảnh theo nhãn Andy):**
| Nguồn | Ảnh | Cấp ảnh P / R | Vết TP / FP / FN | **Vết P / R / F1** | Mask mIoU (vết Gold) |
|---|---|---|---|---|---|
| GPT A-box (EXP-037) | 50 | 0,96 / 0,49 | 29 / 10 / 159 | 0,74 / **0,15** / 0,26 | 0,16 |
| GPT A-point | 50 | 0,96 / 0,53 | 5 / 38 / 183 | 0,12 / 0,03 / 0,04 | 0,02 |
| GPT R (lặp A-box) | 50 | 0,96 / 0,53 | 27 / 14 / 161 | 0,66 / 0,14 / 0,24 | — |
| **GPT cắt cáp ×2 (S2)** | 50 | **1,00 / 0,69** | 58 / 17 / 130 | **0,77 / 0,31 / 0,44** | — |
| Qwen3-VL-4B (EXP-036) | 20 | 0,85 / 1,00 | 3 / 23 / 59 | 0,12 / 0,05 / 0,07 | 0,03 |
**Đọc kèm hạn chế:** vết Gold phần lớn là ứng viên máy (S1 28 · S2 32 · S3–S5 126) → nguồn góp ứng viên được lợi (vòng tròn), nhất là GPT S1 / S2; recall GPT bị chặn trên vì 126 vết Gold đến từ vùng nóng. 1 người xác minh, chưa xem lại 15 %.

**So sánh TRƯỚC (nhãn khách good / anomaly) và SAU (Gold LineVue v1, nhãn Andy) — cùng 50 ảnh, cùng dự đoán (V0, Andy #1125):**
| Nguồn | Thang đo | TP | FP | FN | TN | P | R | Mức vết (chỉ có SAU): P / R / F1 |
|---|---|---|---|---|---|---|---|---|
| GPT A-box | trước | 16 | 7 | 9 | 18 | 0,70 | 0,64 | — |
| | **sau** | 22 | 1 | 23 | 4 | **0,96** | **0,49** | 0,74 / 0,15 / 0,26 |
| GPT A-point | trước | 17 | 8 | 8 | 17 | 0,68 | 0,68 | — |
| | **sau** | 24 | 1 | 21 | 4 | 0,96 | 0,53 | 0,12 / 0,03 / 0,04 |
| GPT R | trước | 17 | 8 | 8 | 17 | 0,68 | 0,68 | — |
| | **sau** | 24 | 1 | 21 | 4 | 0,96 | 0,53 | 0,66 / 0,14 / 0,24 |
| GPT cắt cáp ×2 | trước | 22 | 9 | 3 | 16 | 0,71 | 0,88 | — |
| | **sau** | 31 | 0 | 14 | 5 | **1,00** | 0,69 | 0,77 / 0,31 / 0,44 |
| Qwen3-VL-4B (20 ảnh) | trước | 10 | 10 | 0 | 0 | 0,50 | 1,00 | — |
| | **sau** | 17 | 3 | 0 | 0 | 0,85 | 1,00 | 0,12 / 0,05 / 0,07 |
- **Vì sao số đổi:** 20 ảnh khách gắn good, Andy thấy có vết → "báo nhầm" theo nhãn khách hoá thành "đúng", và "đúng ảnh tốt" hoá thành "bỏ sót" → P tăng (0,70 → 0,96), R giảm (0,64 → 0,49). Không model nào đổi; chỉ thước đo đổi.
- **Thang mới đo được thứ thang cũ không đo được:** mức **vết** (bắt bao nhiêu vết, khoanh đúng không, mask khớp không). Thang cũ (cấp ảnh) tính "đúng" cả khi khoanh 1 / 7 vết.
- **Giới hạn:** sau đóng băng chỉ còn **5 ảnh Good** → FPR / TN rất không ổn định (một ảnh đổi = 20 %); cần thêm ảnh sạch khi mở rộng Gold.

![Hình 1 — trước / sau thang đo: P và R cấp ảnh, cùng 50 ảnh, cùng dự đoán](figs/before_after_image_level.png)
![Hình 2 — mức vết trên Gold LineVue v1: P / R / F1 theo nguồn](figs/defect_level_by_source.png)
![Hình 3 — chất lượng mask SAM 3 theo kiểu gợi ý (Hydro DEV20, mask chuyên gia độc lập — EXP-037)](figs/mask_quality_by_prompt.png)
Ghi chú mask LineVue: 29 vết GPT A-box khớp Gold có mask IoU trung vị 1,0 — **không dùng làm bằng chứng** vì mask Gold chính là mask SAM 3 Andy giữ lại (vòng tròn); chất lượng mask đánh giá trên Hydro (Hình 3).

### 4b. GPT lần 1 (chưa có chuẩn) vs lần 2 — từng ảnh theo thứ tự Gold G001–G050 (Andy #1129)
**Lần 1** = EXP-037 A-box: GPT trên ảnh nguyên khung, lúc đó chấm bằng nhãn khách good / anomaly (chưa có chuẩn). **Lần 2** = EXP-038 S2: GPT trên dải cáp cắt, phóng to ×2. Cả hai chấm lại trên **Gold LineVue v1** (box IoU ≥ 0,3). Prompt hai lần **giống hệt** (A-box EXP-037); khác nhau chỉ ở ảnh đưa vào.
| | Lần 1 (nguyên khung) | Lần 2 (cắt cáp ×2) |
|---|---|---|
| Vết Gold trúng | **29 / 188** | **58 / 188** |
| Box thừa (không trúng vết Gold) | 10 | 17 |
| **Precision vết** (gộp 188 vết) | **0,74** | **0,77** |
| **Recall vết** | **0,15** | **0,31** |
| **F1 vết** (gộp) | **0,26** | **0,44** |
| F1 trung bình theo ảnh (45 ảnh có vết, ảnh không box = 0) | 0.18 | 0.31 |
| Ảnh Anomaly (Andy) GPT không khoanh gì | 23 / 45 | 14 / 45 |
| Số ảnh lần 2 trúng **nhiều hơn** / **ít hơn** / bằng lần 1 | — | 12 / 0 / 38 |
![Ảnh gửi GPT — lần 1: nguyên khung · lần 2: dải cáp cắt theo mask cáp S0, phóng ×2 (G010)](figs/l1_vs_l2_input.jpg)
Nền **không** làm GPT khoanh sai chỗ (V0: lần 1 có 39 box, 0 box tâm ngoài mask cáp — Andy #1138); lợi của lần 2 nhiều khả năng do **độ phân giải** (vết nhỏ to hơn sau cắt + phóng) — chưa tách được tác dụng "cắt" và "phóng" (cần thử: cả khung phóng ×2 / dải cáp không phóng).
![Biểu đồ — GPT lần 1 vs lần 2: P / R / F1 gộp + F1 từng ảnh](figs/l1_vs_l2_prf.png)
Hình: mỗi ảnh 3 dải cáp cạnh nhau — **GOLD** (vết Andy, màu theo lớp) · **LẦN 1** (box vàng) · **LẦN 2** (box xanh lơ); chú thích đỏ = khách gắn good nhưng Andy thấy vết.
![G001–G010](figs/per_image_G001_G010.jpg)
![G011–G020](figs/per_image_G011_G020.jpg)
![G021–G030](figs/per_image_G021_G030.jpg)
![G031–G040](figs/per_image_G031_G040.jpg)
![G041–G050](figs/per_image_G041_G050.jpg)
**Đọc đúng (Andy #1130):** GPT **không tốt** ở mức vết — ở các ảnh như G002, G004, G007, G009 GPT bỏ sót **toàn bộ** vết Gold. "Tốt" chỉ đúng với **precision** (box GPT vẽ ra thường đúng) và **so với Qwen**. Nguyên nhân bỏ sót (V0): 12 vết ở 4 ảnh này đều đến từ **vùng nóng** DINOv2 / PatchCore / AnomalyCLIP (S3–S5), **nhỏ** (1.200–4.300 px ≈ 0,1–0,2 % khung; trung vị toàn Gold 2.039 px) — vết mảnh / nhẹ GPT không coi là lỗi hoặc không thấy ở độ phân giải gửi lên. Toàn Gold: 114 / 188 vết chỉ do vùng nóng đề xuất, 52 có GPT (S1 / S2).
Bảng từng ảnh (`results/per_image_l1_l2.json`; P = trúng / box GPT · R = trúng / vết Gold · F1; '–' = không xác định, vd không có box):
| Ảnh | Khách → Andy | Vết Gold | Lần 1: box / trúng · P / R / F1 | Lần 2: box / trúng · P / R / F1 |
|---|---|---|---|---|
| G001 | good → Anomaly | 3 | 1 / 1 · 1.00 / 0.33 / 0.50 | 1 / 1 · 1.00 / 0.33 / 0.50 |
| G002 | anomaly → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G003 | anomaly → Anomaly | 7 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G004 | good → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G005 | anomaly → Anomaly | 6 | 4 / 4 · 1.00 / 0.67 / 0.80 | 4 / 4 · 1.00 / 0.67 / 0.80 |
| G006 | anomaly → Anomaly | 8 | 1 / 1 · 1.00 / 0.12 / 0.22 | 1 / 1 · 1.00 / 0.12 / 0.22 |
| G007 | anomaly → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G008 | good → Anomaly | 5 | 3 / 3 · 1.00 / 0.60 / 0.75 | 4 / 3 · 0.75 / 0.60 / 0.67 |
| G009 | good → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G010 | anomaly → Anomaly | 2 | 0 / 0 · – / 0.00 / 0.00 | 1 / 1 · 1.00 / 0.50 / 0.67 |
| G011 | good → Anomaly | 7 | 0 / 0 · – / 0.00 / 0.00 | 1 / 1 · 1.00 / 0.14 / 0.25 |
| G012 | anomaly → Anomaly | 5 | 3 / 3 · 1.00 / 0.60 / 0.75 | 4 / 4 · 1.00 / 0.80 / 0.89 |
| G013 | anomaly → Anomaly | 3 | 1 / 1 · 1.00 / 0.33 / 0.50 | 1 / 1 · 1.00 / 0.33 / 0.50 |
| G014 | good → Anomaly | 2 | 0 / 0 · – / 0.00 / 0.00 | 1 / 1 · 1.00 / 0.50 / 0.67 |
| G015 | anomaly → Anomaly | 9 | 3 / 2 · 0.67 / 0.22 / 0.33 | 8 / 8 · 1.00 / 0.89 / 0.94 |
| G016 | anomaly → Anomaly | 6 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G017 | good → Good | 0 | 0 / 0 · – / – / – | 0 / 0 · – / – / – |
| G018 | good → Anomaly | 4 | 1 / 1 · 1.00 / 0.25 / 0.40 | 3 / 3 · 1.00 / 0.75 / 0.86 |
| G019 | anomaly → Anomaly | 4 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G020 | good → Good | 0 | 1 / 0 · 0.00 / – / 0.00 | 0 / 0 · – / – / – |
| G021 | anomaly → Anomaly | 2 | 1 / 1 · 1.00 / 0.50 / 0.67 | 1 / 1 · 1.00 / 0.50 / 0.67 |
| G022 | anomaly → Anomaly | 4 | 2 / 2 · 1.00 / 0.50 / 0.67 | 2 / 2 · 1.00 / 0.50 / 0.67 |
| G023 | good → Good | 0 | 0 / 0 · – / – / – | 0 / 0 · – / – / – |
| G024 | good → Anomaly | 10 | 5 / 5 · 1.00 / 0.50 / 0.67 | 15 / 10 · 0.67 / 1.00 / 0.80 |
| G025 | anomaly → Anomaly | 3 | 1 / 0 · 0.00 / 0.00 / 0.00 | 3 / 2 · 0.67 / 0.67 / 0.67 |
| G026 | anomaly → Anomaly | 4 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G027 | good → Anomaly | 5 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G028 | good → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G029 | anomaly → Anomaly | 5 | 0 / 0 · – / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G030 | anomaly → Anomaly | 1 | 1 / 1 · 1.00 / 1.00 / 1.00 | 1 / 1 · 1.00 / 1.00 / 1.00 |
| G031 | good → Good | 0 | 0 / 0 · – / – / – | 0 / 0 · – / – / – |
| G032 | good → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G033 | good → Anomaly | 1 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G034 | good → Anomaly | 1 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G035 | good → Anomaly | 5 | 0 / 0 · – / 0.00 / 0.00 | 4 / 4 · 1.00 / 0.80 / 0.89 |
| G036 | anomaly → Anomaly | 5 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 1 · 1.00 / 0.20 / 0.33 |
| G037 | anomaly → Anomaly | 1 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G038 | good → Good | 0 | 0 / 0 · – / – / – | 0 / 0 · – / – / – |
| G039 | anomaly → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G040 | anomaly → Anomaly | 4 | 0 / 0 · – / 0.00 / 0.00 | 4 / 4 · 1.00 / 1.00 / 1.00 |
| G041 | good → Anomaly | 1 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G042 | good → Anomaly | 4 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G043 | good → Anomaly | 4 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G044 | anomaly → Anomaly | 5 | 1 / 1 · 1.00 / 0.20 / 0.33 | 1 / 1 · 1.00 / 0.20 / 0.33 |
| G045 | good → Anomaly | 6 | 3 / 3 · 1.00 / 0.50 / 0.67 | 4 / 4 · 1.00 / 0.67 / 0.80 |
| G046 | good → Anomaly | 3 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G047 | anomaly → Anomaly | 4 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G048 | good → Anomaly | 5 | 0 / 0 · – / 0.00 / 0.00 | 0 / 0 · – / 0.00 / 0.00 |
| G049 | anomaly → Anomaly | 4 | 1 / 0 · 0.00 / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |
| G050 | anomaly → Anomaly | 9 | 0 / 0 · – / 0.00 / 0.00 | 1 / 0 · 0.00 / 0.00 / 0.00 |

## 5. Kết luận
**ĐẠT** mục đích EXP-038: có thang đo vị trí vết LineVue do Andy xác minh (Gold LineVue v1, 50 ảnh, 188 vết, đóng băng) và đã chấm ngược GPT / Qwen trên đó; giới hạn ở dưới.

**Khuyến nghị (Andy #1126 "kết luận cuối cùng là nên dùng GPT để detect và SAM 3 mask?"): CÓ — làm nguồn NHÁP Stage 1, KHÔNG làm detector cuối.**
| Câu hỏi | Bằng chứng (V0) | Kết luận |
|---|---|---|
| Ai chỉ chỗ tốt nhất zero-shot? | LineVue mức vết F1: GPT cắt cáp 0,44 · GPT nguyên khung 0,26 · Qwen 4B 0,07 · point ≤ 0,04 · Hydro box F1: GPT 0,69 vs Qwen 0,06–0,08 | **GPT box** (cắt cáp phóng to ×2) — chênh Qwen rất xa (Andy #1127) |
| Box hay point cho SAM 3? | Hydro mask mIoU: GPT box 0,425 ≈ trần 0,483 · GPT point 0,137 · Qwen point 0,10 | **Box** — point trên cáp xoắn → SAM 3 tô cả sợi |
| GPT đủ làm detector cuối? | bắt 31 % vết (cắt cáp), 15 % (nguyên khung); P 0,74–0,77 | **Không** — bỏ sót ~70 % vết; cần người sửa + model train |
| Detector cuối là gì? | Hydro: RF-DETR / Mask2Former train có giám sát F1 0,64–0,70 (EXP-010) ≫ zero-shot; bản Hydro sang LineVue ra ngoài cáp (khác miền) | **Model riêng train trên nhãn LineVue** (Stage 2, vòng James) — CT-041 |
**Đường đề xuất:** GPT (cắt dải cáp, phóng to ×2, box) → SAM 3 box → mask → OBB → người xác minh trong CVAT (7 lớp Hydro + other) → đủ nhãn → train RF-DETR + Mask2Former trên LineVue → model riêng thay GPT làm nháp. Chi phí GPT cắt cáp ~1.550 token vào / ảnh (~0,003–0,004 USD V2); LineVue được gửi AI ngoài (QĐ 36).
**Giới hạn:** Gold v1 nhỏ (50 ảnh, 5 Good), 1 người xác minh, phần lớn vết là ứng viên máy (GPT / vùng nóng được lợi); Qwen chỉ đo ảnh nguyên khung (chưa đo Qwen trên ảnh cắt cáp — so công bằng cần thêm); mask LineVue chưa đo độc lập.

(sơ bộ, V0) **Gold LineVue v1 đã có** — lần đầu LineVue có thang đo vị trí vết. Theo thang này: **nhãn khách lệch nhiều** (20 / 25 ảnh "good" có vết theo Andy) → mọi số cấp ảnh theo nhãn khách trước đây chỉ tham khảo · GPT ít báo nhầm (P 0,96–1,00) nhưng **bỏ sót đa số vết** — không phải "kết quả tốt" ở mức vết (A-box 15 %, cắt cáp phóng to 31 %) · phóng to dải cáp **gấp đôi** recall vết so với ảnh nguyên khung · point (GPT, Qwen) gần như không dùng được ở mức vết · Qwen 4B báo "có lỗi" mọi ảnh nhưng trúng 5 % vết.

## 6. Đánh giá, bài học
- Có thước rồi mới đo: cùng dự đoán, nhãn khách cho P 0,70 / R 0,64, Gold cho P 0,96 / R 0,49 (GPT nguyên khung) — thước sai dẫn tới kết luận sai về model (Andy #1075).
- Phóng to dải cáp là cải tiến rẻ nhất, gấp đôi recall vết của GPT.

### 6a. Kế hoạch cải tiến giai đoạn sau (Andy #1110 / #1111 — ghi lại, **chưa làm**)
**Vấn đề (Andy #1110, V0 đếm `proposals.jsonl`):** ứng viên kém hơn RF-DETR / Mask2Former (Hydro): không bó sát, chồng nhau, mask không phủ đều vết — 368 / 438 ứng viên (84 %) từ vùng nóng thô S3–S5 (ô ~46 px) + SAM 3 từ box lỏng; **146 cặp** ứng viên chồng nhau (gộp chỉ ở IoU ≥ 0,5). RF / M2F đẹp vì **train có giám sát**; bản train Hydro sang LineVue ra ngoài cáp / cả cáp (§4) → cần train trên nhãn LineVue.
| # | Cải tiến | Làm gì | Đo bằng |
|---|---|---|---|
| A | Làm sạch ứng viên | NMS chặt (IoU ≥ 0,3 hoặc box nằm trong box) · ưu tiên GPT S1 / S2 · vùng nóng tối đa 2 / ảnh · cắt mask SAM 3 trong box ∩ mask cáp | số ứng viên / ảnh, số cặp chồng, tỉ lệ Andy xoá |
| B | Vòng tự học (active learning, đúng vòng James Stage 1 → 2) | sau ~25 ảnh Andy xác minh: train nhanh RF-DETR + Mask2Former (khởi tạo COCO công khai, như EXP-010) trên nhãn Andy → đề xuất lại phần ảnh còn lại → Andy xác minh | công sửa / ảnh (giữ / xoá / vẽ thêm), mask IoU so nhãn Andy cuối, so với ứng viên vòng này |
Lưu ý B: model train trên ảnh Gold **chỉ là công cụ gợi ý** khi gán Gold, không dùng để chấm; model chấm chính thức train trên `train_fit` (không chạm Gold — QĐ 68). Cần README EXP riêng + Andy duyệt.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-20 | §4b GPT lần 1 vs lần 2 từng ảnh G001–G050 (5 hình + bảng) — Andy #1129 |
| v1.1 | 2026-10-20 | **DONE** — Gold LineVue v1 đóng băng (50 ảnh, 188 vết) + chấm ngược GPT / Qwen + so sánh trước / sau thước + 3 biểu đồ + kết luận §5 (Andy #1119–#1128) |
| v1.0 | 2026-10-19 | **APPROVED** — Andy #1083 "ok" (kế hoạch + S6 / S7 dùng nội bộ) |
| v0.1 | 2026-10-19 | Kế hoạch DRAFT — QĐ 67 (Andy #1075–#1080 "ok") |
