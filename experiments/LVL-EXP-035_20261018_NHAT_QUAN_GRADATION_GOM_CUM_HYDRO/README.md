# LVL-EXP-035 — Phân tích CPU trên dữ liệu EXP-034 (Hydro TRAIN, nội bộ): P1 tính thống nhất mã lớp theo lỗi vật lý + bỏ phiếu khung · P2 anchors theo lớp × `gradation` + cân bằng khung · P3 gom cụm vùng lỗi (khám phá lớp)
ID: LVL-EXP-035 | Version: v1.1 | Status: DONE | Date: 2026-10-18
Truy vết: SRS-CS-001 · SRS §5b D-12 · [LVL-FID-015](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v1.0 APPROVED (§3.3 trạng thái, §4 chỉ số) · [LVL-FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3 APPROVED (P3 gom cụm) · [LVL-FID-016](../../docs/features/LVL-FID-016_20261018_CLASS_CARD_ONTOLOGY_2_TANG.md) v0.1 DRAFT §3.6 / §5 (chỉ số — tham chiếu) · [LVL-CONS-034](../../docs/records/consultations/LVL-CONS-034_20261018_CLASS_CARD_GOI_Y_TEN_LOP_REQUEST.md) §2i.8 W3 / W4 / W5 · **QĐ 55**
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-035 -- python experiments/LVL-EXP-035_20261018_NHAT_QUAN_GRADATION_GOM_CUM_HYDRO/exp035.py` | Phần nặng: không (đọc `runs/LVL-EXP-034/`)

> **APPROVED theo QĐ 55** (Andy #937 "duyệt hết chạy đi" — duyệt chạy W3 → W4 → W5 của CONS-034 §2i.8). **Ghi rõ:** Andy duyệt **kế hoạch W3–W5**, **chưa đọc README này**; tham số §2 do Claude chốt **trước khi chạy** theo đúng mô tả W3–W5 + chỉ số FID-016 §5 / CONS-034. CPU, không GPU, không tải model, không dữ liệu mới. Hydro CC BY-NC-SA 4.0 → **chỉ nội bộ**.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Trả lời 3 câu từ CONS-034 bằng số, trên dữ liệu đã có: (P1) cùng một lỗi vật lý trên nhiều khung có ra **cùng mã lớp** không, bỏ phiếu khung có giúp không · (P2) **prototype con theo `gradation`** / cân bằng khung có tốt hơn cách đang chọn không · (P3) **gom cụm** vùng lỗi theo DINOv2 có ra nhóm gần với lớp chuyên gia không (đánh giá bước sinh ứng viên H2) |
| Chỉ số | E10 phân lớp vùng: **top-1 macro 7 lớp cấp lỗi vật lý** (như EXP-034) · P1: tỉ lệ lỗi nhất quán, số mã / lỗi, entropy, độ đúng + độ phủ sau bỏ phiếu · P3: độ thuần, ARI, NMI, tỉ lệ nhiễu, cụm trộn |
| Đầu vào | `runs/LVL-EXP-034/` (embedding DINOv2-small E-crop0, dự đoán out-of-fold, 2.452 vùng / 164 lỗi vật lý TRAIN) + `gradation` từ nhãn Hydro gốc |
| Đầu ra | `results/p1_consistency.json`, `results/p2_gradation.json`, `results/p3_cluster.json`, `figs/` |
| Độ chính xác | (V0, K = tất cả) **P1:** chỉ **38 %** lỗi vật lý (≥ 2 khung) ra 1 mã (KTC 32–44 %), trung bình **2,27 mã / lỗi**; bỏ phiếu ngưỡng 0,6 → đúng **0,888** trên **83,5 %** lỗi được gán (cấp khung 0,684; hiệu +0,20, KTC +0,16…+0,26) · **P2:** prototype lớp × `gradation` **0,660** > prototype lớp 0,622 (KTC hiệu +0,006…+0,069) nhưng **< cách đang dùng** S-knn mọi khung **0,701**; cân bằng khung / lỗi **làm giảm** (≤ 1 khung 0,604, ≤ 3 khung 0,647) · **P3:** HDBSCAN trên 1 điểm / lỗi: 10 cụm, **độ thuần 0,94, 0 cụm trộn**, nhưng **38 % lỗi là nhiễu**; phân cấp 7 cụm: phủ hết, độ thuần 0,62, 29 % cụm trộn |
| Ổn chưa | **ĐẠT** (C0 đạt 100 %: nối `gradation` 0 lệch, B0 tái lập top-1 EXP-034 100 %, 0 vùng gold; đủ bảng P1–P3). Câu chốt trước P1: **có** — bỏ phiếu 0,6 đúng hơn cấp khung trên phần được gán, đổi lại mất 16,5 % độ phủ |
| So với | EXP-034 cấu hình đã chọn E-crop0 \| S-knn (B0 = 0,701 ≈ EXP-034 K = tất cả mask 0,708 / box 0,695) |
| Cải thiện | (1) FID-016 / FID-015: **bỏ phiếu theo lỗi vật lý ngưỡng 0,6 + `uncertain`** (D2) là cơ chế thống nhất mã — không dựa vào từng khung · (2) **giữ S-knn mọi khung**; không đổi sang prototype con `gradation` hay cân bằng khung · (3) gom cụm sinh ứng viên: **HDBSCAN trên 1 điểm / lỗi vật lý** + hàng riêng cho phần nhiễu — thử trên LineVue cần liên kết khung (M13) + vùng thật (M4) |

## 1. Mục tiêu
- **P1 (W3)** — FID-016 N11 / §3.6: "cùng lỗi vật lý → cùng mã". Đo trên dự đoán **có sẵn** của EXP-034 (không chạy lại): mỗi lỗi vật lý có ≥ 2 khung → số mã lớp top-1 khác nhau, entropy, tỉ lệ nhất quán; **so 2 cách bỏ phiếu** (QĐ 54 D2): *mode* (Grok — luôn ra lớp) vs *ngưỡng* (GPT — phiếu lớp đầu ≥ 0,6 thì gán, không thì `uncertain`); **độ đúng tách riêng với nhất quán** (U13). Ổn định qua **5 lần rút anchors** (K = 1 / 3 / 5).
- **P2 (W4)** — CONS-034 K7 / R7 (anchors lớp × mức độ) + U21 (2 câu kiểm còn thiếu: K = tất cả **không cân bằng** khung / lỗi; lợi ích do **đa dạng hay gần trùng**). Cùng 5 fold, cùng embedding E-crop0, K = tất cả.
- **P3 (W5)** — CONS-034 X6 / X7 (M5): gom cụm **vùng lỗi đã cắt** (không cả ảnh), khử "nhiều khung một lỗi" bằng **điểm = trung bình mỗi lỗi vật lý** (+ biến thể ≤ 3 khung / lỗi); HDBSCAN (cho phép nhiễu) vs phân cấp; chấm bằng 7 lớp chuyên gia Hydro (đáp án nội bộ — LineVue chưa có).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — không sửa sau)
**Chung:** embedding **E-crop0**, so lớp **S-knn** (cấu hình EXP-034 đã chọn); 5 fold + vai trò A-anchor / A-dev **đúng** `EXP-034/results/folds.json` (sha256 regions kiểm); rào gold `exp034.gold_guard` + `assert_no_gold`; bootstrap cụm phân tầng theo lỗi vật lý 2.000 lần (seed 20261018, `exp034.boot_weights`).

### 2.1 P1 — tính thống nhất + bỏ phiếu
| Mục | Định nghĩa |
|---|---|
| Lỗi vật lý | `defect` = `unit|lớp` (như EXP-034); chỉ số nhất quán tính trên lỗi có **≥ 2 khung OOF** |
| Số mã / lỗi | số lớp top-1 khác nhau giữa các khung của lỗi (mục tiêu ≈ 1 — Pilot R4) |
| Nhất quán | tỉ lệ lỗi có **1 mã** · entropy (bit) phân bố top-1 trong lỗi |
| Bỏ phiếu *mode* | lớp nhiều phiếu nhất; hoà → lớp có s1 trung bình cao hơn; luôn ra lớp |
| Bỏ phiếu *ngưỡng t* | tỉ lệ phiếu lớp đầu ≥ t → gán, không → `uncertain`; **chính t = 0,6**; độ nhạy t ∈ {0,5; 0,75; 1,0}; biến thể trọng số √(diện tích box) |
| Độ đúng | macro 7 lớp **cấp lỗi vật lý**: khung (tỉ lệ khung đúng / lỗi) vs bỏ phiếu (lỗi đúng / lỗi được gán) + **độ phủ** (lỗi được gán / mọi lỗi) + **đúng tính cả `uncertain` là sai** |
| Ổn định qua lần rút | K ∈ {1, 3, 5}: tỉ lệ vùng có **cùng top-1 ở cả 5 lần rút** + đồng ý cặp trung bình |
| Bảng | K = 5 (trung bình 5 lần rút ± std) và K = tất cả |
**Câu hỏi chốt trước:** bỏ phiếu ngưỡng 0,6 có cho độ đúng trên phần được gán **cao hơn** độ đúng cấp khung (KTC 95 % hiệu ghép cặp > 0) không, và mất bao nhiêu độ phủ.

### 2.2 P2 — anchors lớp × `gradation` + cân bằng khung (K = tất cả, E-crop0)
| Mã | Cách | Câu hỏi |
|---|---|---|
| B0 | S-knn, mọi khung A-anchor | mốc (phải tái lập đúng dự đoán EXP-034 `E-crop0|S-knn|all` — kiểm 100 % trùng top-1) |
| B1 | S-proto, prototype lớp = trung bình mọi khung | mốc prototype |
| G1 | S-proto **theo lớp × `gradation`**, điểm lớp = max các prototype con | prototype con theo mức độ (K7) |
| G2 | S-proto **cân bằng lỗi**: trung bình từng lỗi → trung bình lớp | lỗi nhiều khung có chi phối prototype không (U21) |
| G3 | S-knn **≤ 1 khung / lỗi** (5 lần rút) | đa dạng (mỗi lỗi 1 ảnh) vs nhiều khung gần trùng (U21) |
| G4 | S-knn **≤ 3 khung / lỗi** (5 lần rút) | như G3 |
Chỉ số: top-1 macro 7 lớp cấp lỗi vật lý (trung bình 2 chế độ mask / box — như điểm EXP-034) + top-3 + recall từng lớp; **hiệu ghép cặp** G1 − B1, G2 − B1, G1 − B0, G3 − B0, G4 − B0 + KTC 95 %.
**Quy tắc kết luận (chốt trước):** "tốt hơn" chỉ khi KTC 95 % của hiệu **> 0**; chỉ là **khuyến nghị** cho đợt sau FID-015 (không đổi cấu hình đã chọn trong lần này).

### 2.3 P3 — gom cụm (khám phá)
| Mục | Cách |
|---|---|
| Điểm | (a) **1 điểm / lỗi vật lý** = trung bình chuẩn hoá embedding E-crop0 mọi khung của lỗi · (b) ≤ 3 khung / lỗi (seed) |
| Thuật toán | HDBSCAN (`min_cluster_size` ∈ {3, 5, 8}, khoảng cách euclid trên vector chuẩn hoá ≈ cosine; nhiễu = −1) · Agglomerative (cosine, average, `n_clusters` ∈ {7, 10, 14}) |
| Chỉ số (so 7 lớp) | **độ thuần** (purity, trên điểm không nhiễu) · ARI · NMI · tỉ lệ nhiễu · số cụm · **cụm trộn** (lớp đa số < 0,7) · **lớp bị chia** (số cụm giữ ≥ 10 % điểm của lớp) · số ảnh người phải xem ≈ 5 × số cụm |
| Ổn định | 10 lần lấy mẫu 80 % lỗi → ARI với lần gom trên toàn bộ (trên phần chung) |
| Phụ | NMI với nhãn lớp × `gradation` (cụm có theo mức độ không) |
**Không có ngưỡng ĐẠT** cho P3 (mô tả — chưa có mốc); báo cấu hình tốt nhất theo độ thuần **với** tỉ lệ nhiễu đi kèm (không chọn cấu hình chỉ vì độ thuần cao khi nhiễu lớn).

### 2.4 Tiêu chí hợp lệ (C0 — bắt buộc)
sha256 `regions.json` = `folds.json` · sha256 `embeddings.npy` = index · 0 vùng gold / ngoài TRAIN · nối `gradation` khớp lớp + lỗi vật lý **100 %** vùng · B0 tái lập top-1 EXP-034 **100 %** · anchors mọi fold ∩ A-dev = ∅.
**ĐẠT** = C0 đạt + đủ bảng P1 / P2 / P3. Mọi kết luận khác là **mô tả / khuyến nghị**.

## 3. Cách chạy
- Dữ liệu: LVL-DS-001 (Hydro, CC BY-NC-SA 4.0, nội bộ), phép chia v3 TRAIN — qua `runs/LVL-EXP-034/` (V0: 2.452 vùng, 644 mask, `embeddings.npy` fp16 [2452, 5, 384]).
- Code: `exp035.py` import `exp034.py` (dùng lại `load_split`, `load_embeddings`, `defect_index`, `per_defect`, `macro_w`, `boot_weights`, `fold_roles`, `gold_guard`) — không chép logic chấm.
- Seed 20261018. Tham số: `config.yaml`.

## 4. Kết quả (V0 — [`results/p1_consistency.json`](results/p1_consistency.json), [`results/p2_gradation.json`](results/p2_gradation.json), [`results/p3_cluster.json`](results/p3_cluster.json); chạy `run_exp.py`, log `runs/LVL-EXP-035/stdout_20261019T005854Z.log`, [RUN_INFO.json](RUN_INFO.json))
**C0 — ĐẠT:** sha256 regions / embedding khớp; 2.452 vùng TRAIN, 0 gold; nối `gradation` **0 lệch / 0 thiếu**; B0 tái lập top-1 EXP-034 `E-crop0|S-knn|all` **100 %**; anchors mọi fold ∩ A-dev = ∅. 164 lỗi vật lý, 163 có ≥ 2 khung OOF.

### 4.1 P1 — tính thống nhất mã lớp theo lỗi vật lý (E-crop0 | S-knn)
| Chỉ số (lỗi ≥ 2 khung) | K = 5 (5 lần rút, TB ± std) | K = tất cả |
|---|---|---|
| Top-1 macro cấp khung (điểm EXP-034) | 0,529 ± 0,016 | **0,701** |
| Lỗi ra **1 mã** | 0,158 ± 0,018 | **0,380** (KTC 0,319–0,439) |
| Số mã / lỗi (TB) | 2,79 | **2,27** |
| Entropy (bit) | 0,96 | 0,63 |
| Phân bố số mã / lỗi (K = tất cả) | — | 1 mã: 62 · 2: 41 · 3: 28 · 4: 22 · 5: 7 · 6: 2 · 7: 1 |
![P1 số mã / lỗi](figs/p1_codes_per_defect.png)

**Theo lớp (K = tất cả, tỉ lệ lỗi 1 mã):** spaced strand **0,77** (56 lỗi) · deposit 0,26 · long scratch 0,19 · bent 0,18 · broken 0,14 · crushed 0,14 · welded 0,09 — chỉ spaced strand gần "1 lỗi ≈ 1 mã".

**Bỏ phiếu khung (độ đúng macro 7 lớp cấp lỗi vật lý):**
| Cách | K = tất cả: độ phủ | đúng trên phần gán | đúng (`uncertain` = sai) | K = 5: độ phủ | đúng trên phần gán |
|---|---|---|---|---|---|
| Cấp khung (không bỏ phiếu) | 1,00 | 0,684 (KTC 0,630–0,740) | 0,684 | 1,00 | 0,518 |
| *mode* (Grok) | 1,00 | **0,778** (hiệu +0,093, KTC +0,060…+0,126) | 0,778 | 1,00 | 0,592 |
| **ngưỡng 0,6** (GPT, chính) | **0,835** | **0,888** (hiệu +0,203, KTC +0,156…+0,256) | 0,712 (hiệu +0,028, KTC −0,011…+0,063) | 0,677 | 0,726 |
| ngưỡng 0,6, trọng số √diện tích | 0,829 | 0,878 | 0,698 | 0,700 | 0,707 |
| ngưỡng 0,5 | 0,902 | 0,833 | 0,739 | 0,838 | 0,659 |
| ngưỡng 0,75 | 0,683 | 0,936 | 0,576 | 0,489 | 0,757 |
| ngưỡng 1,0 (mọi khung đồng ý) | 0,384 | 0,837 | 0,223 | 0,163 | 0,783 |
![P1 bỏ phiếu](figs/p1_vote_coverage_accuracy.png)

**Ổn định qua 5 lần rút anchors (cùng vùng):** K = 1 / 3 / 5 → vùng cùng top-1 ở cả 5 lần **0,017 / 0,137 / 0,213**; đồng ý cặp 0,29 / 0,45 / 0,52.

### 4.2 P2 — anchors lớp × `gradation` + cân bằng khung (K = tất cả)
| Mã | Cách | Top-1 macro (KTC 95 %) | Top-3 | Anchors / fold (TB) |
|---|---|---|---|---|
| B0 | S-knn mọi khung (đang dùng) | **0,701** (0,642–0,756) | 0,897 | 1.962 |
| B1 | S-proto lớp | 0,622 (0,562–0,678) | 0,860 | 1.962 |
| G1 | S-proto lớp × `gradation` | 0,660 (0,604–0,712) | 0,893 | 1.962 |
| G2 | S-proto cân bằng lỗi | 0,641 (0,584–0,694) | 0,888 | 1.962 |
| G3 | S-knn ≤ 1 khung / lỗi (5 lần rút) | 0,604 ± 0,014 (0,555–0,647) | 0,866 | 131 |
| G4 | S-knn ≤ 3 khung / lỗi (5 lần rút) | 0,647 ± 0,015 (0,591–0,697) | 0,875 | 390 |
| Hiệu ghép cặp | G1 − B1 **+0,038 (+0,006…+0,069) — tốt hơn** · G2 − B1 +0,019 (−0,010…+0,046) · G1 − B0 −0,042 (−0,080…−0,002) · G3 − B0 −0,098 (−0,133…−0,064) · G4 − B0 −0,054 (−0,076…−0,032) · B1 − B0 −0,079 (−0,123…−0,035) | | | |
![P2](figs/p2_configs.png)

Recall cấp khung theo lớp (B0 / G1): bent 0,51 / 0,45 · broken 0,74 / 0,78 · crushed 0,61 / 0,69 · deposit 0,63 / 0,51 · long scratch 0,81 / 0,70 · spaced 0,97 / 0,88 · welded 0,67 / 0,66.

### 4.3 P3 — gom cụm vùng lỗi (so 7 lớp chuyên gia)
| Điểm | Thuật toán | Số cụm | Nhiễu | Độ thuần | ARI | NMI | Cụm trộn | Ổn định ARI (TB / min) |
|---|---|---|---|---|---|---|---|---|
| 1 điểm / lỗi (164) | **HDBSCAN 3** | 10 | **0,378** | **0,941** | 0,427 | **0,763** | **0 %** | 0,70 / 0,61 |
| | HDBSCAN 5 | 7 | 0,482 | 0,894 | 0,362 | 0,683 | 14 % | 0,61 / 0,32 |
| | HDBSCAN 8 | 3 | 0,726 | 0,956 | 0,020 | 0,088 | 0 % | 0,85 / 0,70 |
| | phân cấp 7 | 7 | 0 | 0,616 | 0,456 | 0,486 | 29 % | 0,80 / 0,68 |
| | phân cấp 10 | 10 | 0 | 0,671 | **0,494** | 0,524 | 30 % | **0,84** / 0,68 |
| | phân cấp 14 | 14 | 0 | 0,738 | 0,399 | 0,534 | 29 % | 0,77 / 0,52 |
| ≤ 3 khung / lỗi (487) | HDBSCAN 3 | **35** | 0,474 | 0,875 | 0,351 | 0,578 | 20 % | 0,78 / 0,44 |
| | HDBSCAN 5 | 8 | 0,645 | 0,908 | 0,373 | 0,646 | 13 % | 0,42 / **−0,07** |
| | phân cấp 7 / 10 / 14 | 7 / 10 / 14 | 0 | 0,59 / 0,59 / 0,61 | 0,40 / 0,40 / 0,43 | 0,42 / 0,42 / 0,43 | 29–43 % | 0,76–0,82 |
![P3](figs/p3_purity_noise.png)

NMI với nhãn lớp × `gradation` ≈ NMI với lớp (HDBSCAN 3: 0,754 vs 0,763) → cụm **không** tách theo mức độ rõ hơn theo lớp. Spaced strand bị chia **3 cụm** ở HDBSCAN 3.

## 5. Kết luận: ĐẠT
C0 đạt 100 % và đủ bảng P1–P3 (§2.4). Câu chốt trước P1: **có** — bỏ phiếu ngưỡng 0,6 cho độ đúng trên phần được gán cao hơn cấp khung (+0,20, KTC > 0), mất 16,5 % độ phủ (K = tất cả); khi tính `uncertain` là sai thì **không** khác cấp khung có ý nghĩa (KTC −0,011…+0,063). P2: theo quy tắc chốt trước, chỉ **G1 > B1** là "tốt hơn"; **không** cấu hình nào tốt hơn B0 → khuyến nghị **giữ** S-knn mọi khung. P3: mô tả (không ngưỡng).

## 6. Đánh giá, bài học (V3 — diễn giải của Claude)
- **"1 lỗi ≈ 1 mã" không đạt được bằng dự đoán từng khung** (38 % ở K = tất cả, 16 % ở K = 5) — xác nhận lo ngại #922 và nguyên tắc FID-016 N11: tính thống nhất phải đến từ **cơ chế** (gom theo lỗi vật lý + bỏ phiếu + `uncertain`), không từ model. **Bỏ phiếu ngưỡng (GPT, D2)** tốt hơn *mode* (Grok) ở độ đúng trên phần gán (0,888 vs 0,778) — đúng lựa chọn QĐ 54 D2; cái giá là 16,5 % lỗi sang người duyệt. Ngưỡng là **tham số vận hành** (0,5 → 0,75: phủ 0,90 → 0,68, đúng 0,83 → 0,94) — Andy chọn theo khối lượng duyệt chấp nhận được.
- **Gợi ý phụ thuộc mạnh vào anchors được rút** (K = 5: chỉ 21 % vùng giữ nguyên top-1 qua 5 lần rút) → FID-016 `anchor_set_version` là **bắt buộc**; mỗi lần đổi anchors phải đánh giá lại (bảng §3.4 FID-016).
- **Nhiều khung của cùng lỗi trong bộ anchors giúp thật** (G3 / G4 < B0, đánh giá trên **lỗi khác** — phép chia theo lỗi vật lý chặn rò) → câu kiểm U21 "đa dạng hay gần trùng": các khung dọc video của một lỗi mang thêm góc nhìn có ích, không chỉ là gần trùng; cân bằng khung / lỗi (G2) **không** cải thiện có ý nghĩa.
- **Prototype con theo `gradation` chỉ giúp so với 1 prototype / lớp**; với S-knn (so từng anchor) đã hấp thụ biến thể → **không** đầu tư "anchors lớp × gradation" cho cách so hiện tại (khác khuyến nghị Grok K7 ưu tiên 1).
- **Gom cụm:** HDBSCAN trên **1 điểm / lỗi vật lý** cho cụm rất thuần (0,94, không cụm trộn) nhưng bỏ 38 % lỗi vào nhiễu → hợp vai **sinh ứng viên `candidate`** (người xem ~10 cụm × 5 ảnh = ~50 ảnh) **+ hàng riêng cho nhiễu**; điểm theo khung (≤ 3 / lỗi) xấu hơn rõ (35 cụm vụn, ổn định thấp) → xác nhận GPT X6: **gom theo lỗi vật lý trước khi gom cụm**. LineVue **không có `anomaly_id`** → cần liên kết khung tạm (M13) trước khi áp.
- **Giới hạn:** vùng **oracle** (box / mask chuyên gia) — vùng thật từ detector (M4) sẽ nhiễu hơn; Hydro ≠ LineVue (camera, lỗi, khách); bỏ phiếu chưa có trọng số chất lượng khung thật (chỉ √diện tích — không giúp); Hydro chỉ nội bộ.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-18 | **DONE** — chạy `run_exp.py` (mã 0); §0 / §4–§6 điền từ `results/`; 4 hình; `report_v1.1.docx` |
| v1.0 | 2026-10-18 | Kế hoạch — APPROVED theo QĐ 55 (Andy #937 duyệt chạy W3–W5; README chưa được Andy đọc — ghi rõ) |
