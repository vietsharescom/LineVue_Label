# LVL-RPT-037 — Dataset và ground truth cho linevue_new theo chuẩn Hydro: thuật ngữ · nguồn dữ liệu định dùng · ground truth train theo 7 lớp
ID: LVL-RPT-037 | Version: v0.4 | Status: DRAFT | Date: 2026-10-28
Truy vết: SRS-ST2-001 (train model trên nhãn đã duyệt) · SRS-ST2-005 (giữ nếu tốt hơn trên gold) · QĐ 164 (7 lớp Hydro + `other`) · QĐ 165 (đồng bộ dataset ngoài) · QĐ 166 (chuẩn = chuyên gia Hydro) · QĐ 167 (train theo lớp, không tách mức) · QĐ 168 (chấm lại LineVue theo Hydro) · [LVL-RPT-036 §10.6–§10.8](../LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN/README.md) · [LVL-REF-007 §3.3](../../references/LVL-REF-007_20261027_NGUON_VA_TU_KHOA_CHUAN_DATASET_GOLD.md) · [LVL-CONS-051](../../consultations/LVL-CONS-051_20261028_LINEVUE_NEW_ZEROSHOT_GOLD_LOP_MODEL_REQUEST.md) · thẻ LVL-DS-001…007
Yêu cầu: [Andy #2131–#2146 nguyên văn](../../source/20261028_andy_rpt037_dataset_ground_truth_chuan_hydro.md) — "quay lại linevue_new. vẽ cho tôi bảng dataset đang định dùng và train ground truth" · "viết này vào file báo cáo rồi tôi trao đổi tiếp. word"
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (trao đổi tiếp) — chưa gửi ai

## 1. Mục đích
Gom một chỗ những gì đã thống nhất trong trao đổi 28/10 về **chuẩn nhãn**, **thuật ngữ đánh giá** và **dữ liệu định dùng** cho giai đoạn linevue_new, để Andy trao đổi tiếp. Báo cáo **chưa phải quyết định**: các điểm "đề xuất" ở §6–§8 chờ Andy duyệt (dự kiến QĐ 169).
Mức chắc chắn: **V0** đếm / đo trên tệp · **V1** nguồn gốc · **V2** nhìn hình / thứ cấp · **V3** suy luận / đề xuất.

## 2. Thuật ngữ đã thống nhất
### 2.1 Ba tầng: chuẩn → ground truth → các tập
| Tầng | Là gì | Ví dụ |
|---|---|---|
| **Chuẩn** (Class Card chuẩn Hydro) | **luật** để viết đáp án: 7 định nghĩa + ảnh mẫu + prompt; làm **một lần**, dùng suốt dự án và cho **mọi** dataset | "deposit = cáp bị ố …" |
| **Ground truth** (nhãn, đáp án) | **đáp án cụ thể trên từng ảnh**, viết theo chuẩn: vị trí box + tên lớp (+ mức là thuộc tính phụ) | "ảnh 123: box (x, y, w, h) = deposit" |
| **Train / validation / test** | **cách chia ảnh** (mỗi ảnh đều có ground truth) theo vai trò | ảnh 123 thuộc train; ảnh 456 thuộc validation |

### 2.2 Ba tập
| Tập | Ví von | Dùng để | Train trên đó? | Định nghĩa nguồn (V1) |
|---|---|---|---|---|
| **Train** | bài học | model học | **có** | *"The subset of the dataset used to train a model."* |
| **Validation** | đề thi thử | đánh giá ban đầu, chọn cấu hình / checkpoint / prompt; đọc nhiều lần | **không** | *"The subset of the dataset that performs initial evaluation against a trained model."* |
| **Test** | đề thi thật | quyết định cuối (giữ / bỏ model); đọc rất ít lần | **không** | *"A subset of the dataset reserved for testing a trained model."* |
Nguồn định nghĩa: Google Machine Learning Glossary ([developers.google.com/machine-learning/glossary](https://developers.google.com/machine-learning/glossary)) — *label*: "the 'answer' or 'result' portion of an example" · *ground truth*: "Reality. The thing that actually happened." · *holdout data*: "Examples intentionally not used ('held out') during training."
**Gold set** (slide James 09/10, V0): *"Build gold set: people label a small set; it is never trained on"* · *"Gold set scores every model, now and later. It is never used for training."* → gold = **validation + test của dự án** (đáp án chất lượng cao, không train). Còn mở: James có tách gold thành thi thử / thi thật không (V3).

### 2.3 Các luật đã trao đổi
1. **Đúng / sai của model** so với **ground truth của ảnh** (box chồng đủ — IoU ≥ ngưỡng — và cùng lớp). Chuẩn chuyên gia là cách **tạo** ground truth; model không so trực tiếp với định nghĩa chữ.
2. **Ground truth phải đúng ở cả 3 tập**; "có thể đúng, có thể sai" là **câu trả lời của model**, không phải đáp án.
3. **Cả 3 tập đều chứa good + anomaly**, cùng tỉ lệ. Ảnh good = đáp án rỗng **đã được người xác nhận sạch** (không tin tên thư mục — §3 ghi chú LineVue).
4. **Ảnh anomaly trong train phải vẽ hết vết**; anomaly chưa vẽ → **kho chờ gán** (Stage 1), không vào train (vết không box dạy model bỏ qua lỗi).
5. **Chia 70 / 15 / 15** (đề xuất V3 — lớp ít vết cần đề thi đủ vết), **theo vết vật lý / video** (không theo ảnh lẻ), **phân tầng theo lớp**.
6. **Dataset ngoài** chỉ **quy nhãn về chuẩn** rồi làm **train** — không cần bộ kiểm riêng. Chỉ **dữ liệu khách (LineVue)** cần bộ kiểm riêng, vì điểm trên Hydro không dự báo được LineVue (V0: model Hydro chạy trên LineVue → 125 / 137 box ngoài cáp).
7. **Good / anomaly không phải bước phân loại riêng** — suy ra từ ground truth: ảnh **≥ 1 box** = anomaly; ảnh **0 box đã có người xác nhận** = good. Tên thư mục của khách chỉ dùng làm **gợi ý khi chọn ảnh** (cân bằng lô), không làm đáp án (§3.1).
8. **Cách chia train / valid / test của dataset ngoài (Roboflow…) bị bỏ:** gộp lại → quy về **ảnh gốc** (bỏ đuôi `.rf.<hash>`, mỗi ảnh gốc một bản) → **lọc gần trùng** (dhash / DINOv2; DS-004 chứa trọn DS-003 → chỉ lấy phần riêng) → **quy nhãn** về 7 lớp + `other` (hoặc vẽ lại) → **toàn bộ vào train** (nguồn khác vật liệu trọng số thấp). Lý do: Roboflow chia theo ảnh lẻ và rải bản tăng mẫu ×2,4–4,9 của cùng ảnh sang các tập (V0: RF100 + algo 1.510 bản → 892 ảnh gốc → 347 nhóm gần trùng). Dataset ngoài hầu như chỉ có ảnh lỗi → **ảnh good lấy từ Hydro (~2.160 khung sạch) và LineVue (đã xác nhận)**.

### 2.4 Model học gì (tóm tắt)
Học có giám sát: model đoán box + lớp → so với ground truth → phạt khi sai vị trí, sai lớp, báo thừa, bỏ sót → chỉnh trọng số, lặp lại. Model **tự rút đặc trưng** (RF-DETR có backbone DINOv2 học sẵn); đặc trưng "tốt" là đặc trưng làm giảm phạt — **thước tốt / xấu chính là ground truth**. Do đó dataset train cần: **một chuẩn duy nhất** · **vẽ hết vết** · **đủ vết độc lập mỗi lớp** · **đa dạng** · **có ảnh âm** (good, bóng, khung robot).

## 3. Bảng 1 — Dataset định dùng cho linevue_new (V0)
| Nguồn | Ảnh | Ground truth hiện có | Đúng chuẩn Hydro chưa | Việc cần làm | Vai trò | Licence |
|---|---|---|---|---|---|---|
| **Hydro CableInspect-AD** (DS-001) | 4.798 (≈ 2.160 khung sạch) | box chuyên gia — 3.864 box / 193 vết, 7 lớp + mức | ✅ **chính là chuẩn** | chia lại 70 / 15 / 15 theo vết; tách ảnh mẫu | **chuẩn + train + validation (G-579) + test (G-bal)** | Kinectrics có giấy phép (QĐ 161) |
| **LineVue** (DS-002, khách) | 2.241 | 212 ảnh / 1.436 box theo **nhãn cũ v1.5**; ~2.000 ảnh chưa xét | ❌ | **chấm lại theo Hydro** (QĐ 168); xác nhận ảnh good thật | **train** (train_fit) + **validation / test của khách** | dữ liệu khách |
| RF100 cable damage (DS-003) | 1.318 | `thunderbolt` 690 box · `break` 822 box | ❌ tên khác | quy đổi nhãn + lọc trùng (CT-100) | train | CC BY 4.0 |
| cable-damage-algo (DS-004) | 2.000 (chứa trọn DS-003; phần riêng 614) | `heat_damage` · `break` · `wear` (nghi nhãn tự động) | ❌ | chỉ phần riêng; bỏ `wear` | train | CC BY 4.0 |
| transmission-line james-hif1g (DS-005) | 493 ảnh gốc | 1 lớp `Defect` trộn (2.798 box) | ❌ | **vẽ lại** theo 7 lớp | train (dây nhôm ngoài trời — gần miền nhất) | CC BY 4.0 |
| high-voltage-lines (DS-006) | 490 ảnh gốc | nhãn **cấp ảnh** (Stains 400 · "Cracks" 86 = thực ra sợi đứt chĩa ra) | ❌ | **vẽ lại** | train | CC BY 4.0 |
| Wire Rope (chờ DS-008) | 3.396 ảnh gốc | broken_wire · bird_caging · wear … (**cáp thép**) | ❌ | chép về (tạm giữ) + quy đổi | train phụ, **trọng số thấp** | MIT |
| MPCD drone (DS-007) | 1.871 | broken strand 1.906 box (drone, chụp xa) | ❌ | — | **không dùng** (miền drone, giữ riêng) | repo chưa kiểm |
**Ghi chú:** (1) thư mục `good` LineVue có ~4,7 vết / ảnh ≈ `anomaly` 5,0 (RPT-035 §6.5, V0) → không dùng tên thư mục làm đáp án rỗng. (2) `data/raw/` đổi lạ chiều 28/10 — đường dẫn DS-005 / 006 / 007 cần Andy xác nhận trước khi dùng (#2075).

### 3.1 Vì sao khách chia thư mục `good` / `anomaly` — có ý nghĩa gì
**Sự thật đo được (V0, RPT-035 §6.5 / C1):** LineVue 2.241 ảnh = `anomaly` 1.250 · `good` 991 (manifest). Ảnh *anomaly* = **107 đoạn clip ngắn** cắt dày quanh một vị trí dọc video; ảnh *good* = **khung lẻ rải đều** dọc video; 5 lượt quay chỉ có *anomaly*. **Số vết nhìn thấy không khác nhau:** vết / ảnh *anomaly* 5,0 vs *good* 4,7; trong 114 ảnh *good* đã vẽ, **103 (90 %) có vết** crushed / long_scratch; EXP-038: 20 / 25 ảnh *good* có vết; Qwen zero-shot không tách được hai thư mục (EXP-017).
**Giải thích có khả năng nhất (H1 — V3, cần James xác nhận):** nhãn thư mục **không đến từ vết bề mặt** mà từ **kênh cảm biến lõi thép của LineVue (LF / LMA)** — robot đo mất tiết diện / ăn mòn **bên trong** dây. Báo cáo LineVue (V1, tr. 5) tô màu **từng đoạn dây** *"good condition with no corrosion and/or pitting (green) … some signs (yellow) … severe (red)"* → *anomaly* ≈ **đoạn cảm biến báo bất thường**, cắt clip ảnh quanh vị trí đó để minh hoạ.
**Lý do chung trong ngành:** nhiều bộ dữ liệu kiểm tra (kể cả CableInspect-AD của Hydro — một benchmark **phát hiện bất thường**) chia `good` / `anomaly` vì phương pháp **học trên ảnh good**, rồi báo vùng **khác thường** (vd. PatchCore) — không cần box, nhưng **không gọi tên lớp**.
**Ý nghĩa cho dự án:**
| Dùng | Được không | Vì sao |
|---|---|---|
| Làm **ground truth** box lỗi bề mặt | ❌ | thư mục không khớp vết nhìn thấy (90 % ảnh *good* đã vẽ có vết) |
| Làm **ảnh good** (đáp án rỗng) cho validation / test | ❌ chưa — phải người xác nhận | sẽ phạt model khi tìm đúng vết |
| **Gợi ý chọn ảnh** (cân bằng lô, phân tầng theo video / sự kiện) | ✅ | không ảnh hưởng đáp án |
| Bài toán khác: **chấm tình trạng đoạn dây** (xanh / vàng / đỏ) hoặc khớp với LF / LMA | có thể — **nếu James xác nhận H1** | là phân loại đoạn / ảnh, không phải box (RPT-035 phương án B / C) |

## 4. Bảng 2 — Ground truth để train theo 7 lớp Hydro + `other`
Ký hiệu: **✅** dùng được ngay · **🔄** phải chấm lại / vẽ lại / quy đổi. Số V0; quy đổi lớp dataset ngoài là V2 (chờ Andy xem mẫu — CT-103).
| Lớp Hydro | Hydro (✅) vết · box | LineVue (🔄 từ v1.5) | Dataset ngoài (🔄) | Tình trạng |
|---|---|---|---|---|
| **melted strands** | 17 · 288 | welded 27 box | thunderbolt 690 · heat_damage 452 (phần riêng) | ít vết thật trên Hydro; nguồn ngoài nhiều nhưng cần xem mẫu |
| **deposits** | 39 · 610 | deposit 130 + **một phần** mold 269 (vệt đen) | — | đủ trên Hydro; LineVue phải tách deposit / mốc thật |
| **broken strands** | 31 · 580 | (trong other) | break 822 · HV "Cracks" 86 · transmission-line (vẽ lại) · Wire Rope 1.460 ảnh (thép) | nhiều nguồn nhất |
| **spaced strands** | 81 · 1.309 | (spaced cũ trong other) | — | đủ trên Hydro |
| **crushing** | 29 · 399 | crushed **533** | — | LineVue nhiều nhất |
| **long scratch** | 24 · 515 | long_scratch **337** | — | đủ |
| **twisted / bent** | **15 · 163** | — | — | **ít nhất** |
| **other** | 0 | discoloration 19 + mốc thật | HV Stains 400 (cấp ảnh) · mảng trắng transmission-line? | rất ít, cấp ảnh |
| *good (không box)* | ≈ 2.160 khung sạch | thư mục `good` **chưa tin được** | — | LineVue phải xác nhận |

## 5. Bộ kiểm (validation / test — không train)
| | Validation (thi thử) | Test (thi thật) | Tình trạng |
|---|---|---|---|
| **Hydro** (thước chung mọi model) | G-579 — 579 khung (243 sạch) | G-bal phần test — 205 khung | ✅ ground truth chuyên gia; cần đối chiếu lại với luật chia 70 / 15 / 15 theo vết |
| **LineVue** (thước riêng của khách) | VALID — 15 ảnh / 172 vết / 3 video (+ GT3 24 ảnh / 13 video) | I-gold — 30 ảnh / 113 vết vẽ mù (khoá, chưa đọc) | 🔄 theo v1.5 → **chấm lại theo Hydro**; quá nhỏ → cân nhắc mở rộng |
Số LineVue hiện có (R@10 0,52 · P 0,59 trên VALID; GT3 P 0,48 · R 0,45) là **thước cũ v1.5** — không dùng làm kết luận theo chuẩn Hydro (CONS-051 Bổ sung 1; 3 / 3 AI đồng thuận).

## 6. Kế hoạch chấm lại LineVue theo chuẩn Hydro (QĐ 168)
**QĐ** = quyết định của chủ dự án, đánh số trong PROJECT_STATUS. **QĐ 168:** nhãn LineVue v1.5 (tự định nghĩa, nhất là mold / deposit) không theo chuẩn Hydro → phải chấm lại trước khi ghép với Hydro; cách làm: bảng mẫu chuẩn Hydro + bộ phân loại train trên nhãn chuyên gia Hydro gợi ý lớp → người chỉ duyệt chỗ khác nhãn cũ.

### 6.1 Hiện có gì (V0)
LineVue **2.241 ảnh**; manifest chia: train 1.334 · hold 441 · test 226 · group_unknown 239 · loại 1. **Chỉ 220 ảnh có nhãn** (11 bộ, 2.518 box tính cả trùng; lấy một bộ / ảnh: 212 ảnh / 1.436 box) → **~2.020 ảnh chưa ai vẽ**. Ground truth cũ lệch: **mold 269 + deposit 130 = 399 / 1.436 box (28 %)**; VALID **61 / 172 vết (35 %)** là mold + discoloration; train cũ mold **87 / 266** vết.

### 6.2 Chấm lại trên dữ liệu nào — 4 đợt
| Đợt | Ảnh | Box (v1.5) | Chấm lại để làm | Dùng ở đâu |
|---|---|---|---|---|
| **A — trước tiên** | **VALID 15 + GT3 24 = 39 ảnh / 16 video** | ~434 | **Validation** (thi thử) của khách | **P3** chấm zero-shot · **đo lại A** (RF-DETR hiện tại) · **thí nghiệm phân xử** A / C |
| **B** | **I-gold 30 ảnh** (vẽ mù, khoá) | 138 | **Test** (thi thật) | quyết **giữ / bỏ model** ở Stage 2 (**P7**), tối đa 3 lần đọc — cần Andy quyết có chấm lại không (E10.2) |
| **C** | **~150 ảnh còn lại** (m0_tangmau · ra54 · B1 · gold_dev50 …) | ~1.000 | **Train** | train lại RF-DETR (A) và fine-tune model nền (C) |
| D (sau) | ảnh **chưa vẽ** (dần từ ~2.020 ảnh) | — | **Train** — vẽ mới theo chuẩn Hydro | **Stage 1** (slide 2): lô → nháp → người sửa → vào train |
| — | handover50 | — | **không đụng** | test bàn giao cuối (khoá) |

### 6.3 Mỗi box mold / deposit cũ → một trong 4 kết quả
| Kết quả | Khi nào (chuẩn Hydro, QĐ 164 / 166) |
|---|---|
| **deposits** | cáp **bị ố / phủ** (sơn, keo, cháy xém đen – xám); còn / không còn thấy sợi |
| **melted strands** | **kim loại sợi chảy** (lồi lõm, rỗ, giọt đông) |
| **other** | **mốc thật** hoặc đổi màu không thuộc 7 lớp |
| **xoá box** | **không phải lỗi** (rãnh tối bình thường, bóng) hoặc **quá nhẹ** theo luật Andy chốt |
**Vết nhẹ crushed / long scratch giữ lại** — Hydro cũng gán phần lớn là nhẹ (V0): crushing light **316 / 399 = 79 %** (định nghĩa: dập < bề rộng 1 sợi) · long scratch light **394 / 515 = 77 %** (xước < ⅓ sợi); LineVue crushed **533 box, ~95 % < 1 sợi** · long_scratch **337 box** → đúng mức "slight" của Hydro, chỉ xác nhận tên lớp.
**Luật "quá nhẹ" — chỉ cần quyết cho deposit / mold** (bài báo Hydro, V1: *"very light anomalies, such as light deposits and scratches, might have been missed, the experts agreed these are not critical"*): **(A)** không vẽ ố rất nhẹ · **(B)** vẽ, không tính chỉ số chính · **(C)** vẽ và tính.
**Vết rất nhỏ** là bài toán phát hiện vật nhỏ: chạy trên ô dải cáp phóng to đã giúp (V0, nhãn v1.5: long_scratch R@10 0,78; vết ≤ 13 px ô dải 0,40–0,47 vs cả ảnh 0,38); chuẩn hoá cỡ sợi (QĐ 165) đưa LineVue (~75 px / sợi) và Hydro (~36 px) về cùng tỉ lệ.

### 6.4 Sau này cần bao nhiêu (V3 — đề xuất)
| Dùng cho | Cần | Hiện có sau chấm lại (ước) |
|---|---|---|
| **Validation / test** khách | ~**50 vết / lớp** để đo recall đủ tin (Wilson: 50 vết → KTC [0,67; 0,89] quanh 0,80 — E3.2) | đủ cho **crushing · long scratch**; **thiếu** lớp còn lại → đo trên **Hydro** (G-579 / G-bal) |
| **Train** khách | **chưa có số** — ô *"Enough labels to train? e.g. [ ] images"* (slide James) đang để trống; mốc tham khảo (V0): RF-DETR Hydro ~44 box / lớp ≈ GPT | ~150 ảnh / ~1.000 box, lệch mạnh về crushed / scratch |

### 6.5 Thứ tự
0. **Thu gọn khung video — LVL-EXP-063** (QĐ 169, trước khi Andy chấm): CPU, 0 giờ Andy; chọn khung đại diện cho đợt C / D (§7.1).
1. **Đợt A** (39 ảnh) — cần ngay: 3 / 3 AI yêu cầu đo lại trên VALID chuẩn Hydro trước mọi quyết định; máy gợi ý → Andy duyệt chỗ khác; **làm thử 5 ảnh đo giờ** rồi ước tổng.
2. **Đợt B** (I-gold) — sau khi Andy quyết E10.2.
3. **Đợt C** (train) — song song P3.
4. **Đợt D** — chính là vòng Stage 1 (P7).
**Cần Andy quyết:** (1) làm đợt A, gộp GT3 vào validation? · (2) luật "quá nhẹ" deposit / mold (A / B / C).

## 7. Kho dữ liệu gộp chung (đề xuất — Andy #2152 "gộp chung lại thành dataset")
**Hướng:** gộp mọi nguồn thành **một kho chung theo chuẩn Hydro**. **Chưa dựng ngay** vì: (1) nhãn chưa cùng chuẩn — chỉ Hydro đúng chuẩn; (2) `data/raw/` đổi lạ (#2075); (3) code dựng kho cần **FID được duyệt** trước (AIMS §8).
**Thiết kế (V3):**
- Một kho, mỗi ảnh một dòng metadata: `nguon` (hydro / linevue / rf100 / …) · `anh_goc` · `vet_id` / `video` · `soi_px` · `he_so` · `licence` · `phien_ban_nhan`.
- Ground truth chuẩn Hydro (7 lớp + `other`).
- Chia **train / validation / test theo vết / video, 70 / 15 / 15, phân tầng theo lớp**; **dataset ngoài chỉ train**; validation / test chỉ **Hydro + LineVue** (good đã xác nhận).
- **Phiên bản kho** v1, v2 … (sha256); thêm nguồn = phiên bản mới.

| Bước | Nguồn | Điều kiện |
|---|---|---|
| **Kho v1** | **Hydro** (đã đúng chuẩn) | chia lại theo vết; làm được ngay sau khi FID duyệt |
| v2 | + **LineVue** đợt A–C (chấm lại — §6) | sau khi chấm lại |
| v3 | + RF100 / algo (quy đổi, lọc trùng) | sau khi Andy xem mẫu (CT-103) |
| v4 | + transmission-line / high-voltage (vẽ lại) · Wire Rope (trọng số thấp) | sau khi xác nhận `data/raw/` |
Mỗi phiên bản là một mốc **so model trước / sau** — thêm nguồn có làm model trên LineVue tốt lên không (CONS-051 E6.6).
**Bước tiếp đề xuất:** (1) QĐ 169 (chuẩn Hydro + Class Card v2.0 + luật chia + kho gộp có phiên bản) · (2) viết **FID kho gộp** → Andy duyệt · (3) dựng kho v1 (Hydro).

### 7.1 Thu gọn khung video — thử TRƯỚC khi chấm lại ground truth (QĐ 169, LVL-EXP-063)
**Vấn đề (V0):** LineVue 2.241 ảnh / **18 video** / 693 nhóm thời gian; **1.638 / 2.185 cặp khung liền kề (75 %) gần trùng** (dhash ≤ 6 trên cả khung — V2, có thể đếm dư do khung robot) · Hydro 4.798 khung / **193 vết** (12–17 khung / vết). Khung trùng tốn công gán, tốn thời gian chạy, và làm điểm cao giả nếu rơi vào cả train lẫn kiểm.
**Bước thu gọn khung (đặt đầu pipeline, dùng cho chọn ảnh gán · train · chạy thật):**
| Bước | Làm gì | Giữ giá trị gì |
|---|---|---|
| 1 | tách theo video, giữ thứ tự khung | vị trí dọc dây |
| 2 | **đo dây đi được bao xa** giữa 2 khung (trên dải cáp) → giữ khung khi dây đi gần hết một khung | **phủ đủ chiều dài dây** |
| 3 | **gộp khung gần trùng** (dhash / DINOv2 trên dải cáp) → 1 đại diện / nhóm, chọn **khung nét nhất** | bỏ khung mờ / trùng |
| 4 | **mã vết** `vet_id` (một vết qua nhiều khung = một mã) → gán trên khung đại diện; train ≤ 3 khung / vết; chia theo vết / video | đa dạng góc, không rò rỉ |
| 5 | chạy thật: model chỉ chạy khung đại diện, **theo dõi vết qua khung** → **1 sự kiện / vết** + vị trí dọc dây | khớp báo cáo theo đoạn của Kinectrics; đo **recall theo sự kiện** |
**EDA gọn mỗi video:** số khung → số khung đại diện → số vết → độ phủ chiều dài → độ nét.
**Thí nghiệm** [LVL-EXP-063](../../../../experiments/LVL-EXP-063_20261028_THU_GON_KHUNG_VIDEO/README.md) (DRAFT): Hydro (đo được độ phủ thật nhờ `anomaly_id`) + LineVue; thắng = độ phủ vết ≥ 99 % (Hydro) / 100 % clip anomaly (LineVue) và giảm khung ≥ 50 %; CPU, 0 USD, 0 giờ Andy. Kết quả dùng để chọn khung cho **đợt C / D** và mở rộng bộ kiểm; đợt A giữ ảnh đã chọn.

## 8. Đọc nhanh + đề xuất (chờ Andy)
1. **Ground truth đúng chuẩn mới chỉ có ở Hydro.** Mọi nguồn khác, kể cả LineVue, phải chấm lại / quy đổi trước khi train.
2. **Lớp yếu nhất:** twisted / bent (15 vết) và melted (17 vết trên Hydro).
3. **Việc gốc mở khoá mọi thứ:** chấm lại LineVue theo chuẩn Hydro → quy đổi nhãn dataset ngoài.
4. **Đề xuất QĐ 169 (V3):** Class Card v2.0 chuẩn Hydro (định nghĩa · prompt + tên đồng nghĩa · ảnh mẫu expert · đặc trưng vector · ranh giới lớp dễ nhầm · ảnh "không phải") là **bộ chuẩn duy nhất**; box chuyên gia Hydro chia **ảnh mẫu / train / validation / test không trùng vết**; luật §2.3.
5. **Bộ kiểm LineVue — chọn:** (a) tái dùng 69 ảnh (VALID + GT3 + I-gold), chỉ chấm lại lớp · **(b) (a) + bổ sung 20–30 ảnh mới (đề xuất)** · (c) vẽ gold mới hoàn toàn.
6. **Còn mở:** "gold set" của James có tách thi thử / thi thật không · ảnh mẫu chuẩn lấy từ train được không (câu hỏi ngắn cho GPT: `runs/LVL-CONS-051/hoi_ngan_thuat_ngu.md`).

## 9. Nguồn
| # | Nguồn | Dùng ở | Mức |
|---|---|---|---|
| N1 | Google Machine Learning Glossary — [developers.google.com/machine-learning/glossary](https://developers.google.com/machine-learning/glossary) (label · ground truth · holdout data · training / validation / test set) | §2 | V1 (đọc 28/10) |
| N2 | 3 slide James 09/10 — `docs/records/source/20261009_james_slides/all.jpg` | §2.2 | V0 (đọc ảnh) |
| N3 | Hydro-Québec trang dữ liệu mở — định nghĩa 7 loại + mức (REF-007 §3.3) | §2, §4 | V1 |
| N4 | LVL-RPT-036 §10.6–§10.8 · thẻ LVL-DS-001…007 · RPT-035 §6.5 · RPT-034 · EXP-056 §4h | §3–§5 | V0 |
| N5 | LVL-RPT-035 §2 (báo cáo / brochure LineVue Kinectrics — kênh LF / LMA, tô màu đoạn dây, V1) · §6.5 C1 (thư mục good / anomaly dọc video, V0) · giả thuyết H1 | §3.1 | V0 / V1 / V3 |

## 10. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.4 | 2026-10-28 | Andy #2154 / #2155: **§7.1 thu gọn khung video** (V0 75 % khung liền kề gần trùng · 5 bước · EDA · LVL-EXP-063) + §6.5 thêm bước 0 trước khi chấm lại (QĐ 169) |
| v0.3 | 2026-10-28 | Andy #2151–#2153: §2.3 luật 7 (good / anomaly suy từ box) + luật 8 (dataset ngoài: bỏ cách chia Roboflow, gộp ảnh gốc, lọc trùng, toàn bộ train) · **§3.1 vì sao khách chia good / anomaly** (V0 C1 + giả thuyết H1 cảm biến LF / LMA + ý nghĩa cho dự án) · **§7 kho dữ liệu gộp chung** (thiết kế + 4 phiên bản + bước tiếp); đánh số lại §8–§10 |
| v0.2 | 2026-10-28 | Andy #2147–#2150: thêm **§6 kế hoạch chấm lại LineVue** (QĐ là gì · hiện có 220 ảnh / 2.020 chưa vẽ · 4 đợt A–D + vai trò + nơi dùng · 4 kết quả cho box mold / deposit · vết nhẹ crushed / scratch giữ · luật "quá nhẹ" · cần bao nhiêu · thứ tự); đánh số lại §7–§9 |
| v0.1 | 2026-10-28 | Tạo theo Andy #2145 / #2146: thuật ngữ (§2) · bảng dataset (§3) · ground truth train theo 7 lớp (§4) · bộ kiểm (§5) · đề xuất (§6) — DRAFT để trao đổi |
