# LVL-RPT-025 — Kế hoạch thực hiện FID-017 ưu tiên nhánh Qwen (F8): làm gì · khi nào · bao lâu · ai · cổng
ID: LVL-RPT-025 | Version: v0.14 | Status: DRAFT | Date: 2026-10-24
Truy vết: SRS-P1-002 (VLM mở họ Qwen tại chỗ) · SRS-CS-005 / 008 · QĐ 104–109 · [FID-017 v1.5](../../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) APPROVED (§0 cổng · §3.8 thứ tự · §3.9 F8 · §4 T9 · §6 Q13–Q15) · [EXP-041](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4e (Q0 / Q1) + §4f (Q3) · QĐ 96–101 · CA-044 · CA-045 · Andy #1482
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy + dev + AI theo dõi FID-017** | Số: **V0** = đọc / chạy trong phiên 23/10 · **V3** = ước lượng thời gian (chưa đo)

> **Nguyên tắc (CA-045):** kế hoạch này **không thêm việc ngoài FID-017**, chỉ xếp lại các việc FID đã duyệt theo đường phụ thuộc của nhánh Qwen. Mọi cổng giữ nguyên: README EXP Andy duyệt trước GPU · F8.2 / F8.3 chỉ sau F8.1 có tín hiệu (§0) · không chạy gì trên `inspection_14` · tiền GPT Andy duyệt từng lô.

## 0. KẾ HOẠCH HIỆN HÀNH (v0.13, 2026-10-24 tối — QĐ 113; Andy #1568 / #1577 / #1580)
> Mọi số: **dev 50 ảnh gold_dev, thước GT2** (QĐ 105), dùng ≥ 15 lần, `SPLIT_UNVERIFIED` → chỉ **xếp hạng nội bộ**, chưa phải kết quả xác nhận (K3). Số V0 = chạy trong phiên; thời gian = V3 (ước, chưa đo). Các mục §0b (kế hoạch v0.7–v0.10) và §1–§2g là **lịch sử**.

### 0.1 Được (V0)
| # | Kết quả | Số | Nguồn |
|---|---|---|---|
| Đ1 | **Thước độc lập 70 box** (Andy vẽ mù, 21 ảnh ngoài gold_dev) cho biết nguồn nào "thấy" vết LineVue | 70 box: S5 0,747 · S4 0,668 · S3 0,552 → **151 box (36 ảnh): S5 0,675 ≈ S4 0,657 > S3 0,579** (S3 dưới ngưỡng 0,65; "S5 hơn hẳn" không giữ) | [EXP-046 §4j / §4j-b](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| Đ2 | **Proposal QĐ 112 = S4 + S5, giữ 3 vùng / nguồn** — tốt nhất khi chỉ dùng bản đồ | F1 GT2 top 5 **0,402** (S3 + S4 + S5 cùng cách: 0,391) · recall spaced strand **0,667** | [EXP-046 §4k / §4l](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| Đ3 | **Tìm ra lỗi dựng đề xuất** trong `b1_score`: giữ 10 vùng / nguồn thay vì 3 (EXP-038) → làm thấp mọi số §4f–§4k (so sánh giữa kho vẫn công bằng) | top 5: 10 vùng 0,368 → 3 vùng 0,402; bộ lọc tâm / dài không tác dụng | [EXP-046 §4l](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| Đ4 | **Qwen xếp hạng lại (V1-rank) thêm thông tin ổn định** trên mọi nguồn đề xuất | ΔAUROC +0,041 (bản đồ cũ — **F8.1b PASS**) · +0,034 (S4 + S5 10 vùng) · +0,038 (S4 + S5 3 vùng) | [EXP-048 §4c / §4e](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) |
| Đ5 | **Cấu hình local tốt nhất (dev)** | bản đồ cũ Q3 + Qwen V1-rank top 5 **0,423** ≈ S4 + S5 (3 vùng) + Qwen **0,411** (chênh trong nhiễu; S4 + S5 rẻ hơn, không cần S3) | [EXP-048 §4e](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) |
| Đ7 | **Sẵn sàng chấm GT3 (task 38) — cấu hình khoá trước** | cáp + bản đồ S3 / S4 / S5 + đề xuất P1 (S4 + S5) 116 / P2 (S3 + S4 + S5) 165 box + `s` Qwen 281 / 281 (tái lập lệch 0) · `F85_LOCK` sha256 `797cecd7…` | [EXP-044 §2.5](../../../../experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/README.md) |
| Đ8 | **Phát hiện tái lập:** coreset S4 lệch tới 5,6 giữa hai lần dựng (S5 lệch 0) → bộ nhớ S4 cố định `s4_B0_memory.pt` cho mọi tập | — | [EXP-046 §4j-b](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| Đ6 | **Qwen làm cổng giảm nháp trên ảnh lành** (F8.1a trên S4 + S5 3 vùng) | ΔP +0,10 [+0,03; +0,17] (KTC không chạm 0) · nháp trên ảnh Good dev 15 → 6; ΔF1 +0,018 (chạm 0) | [EXP-048 §4e](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) |


**Hình chính (V0):**

![Bản đồ trên ảnh task 39 — box Andy vẽ mù vs S3 / S4 / S5](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/figs/t39_maps.png)

![Thước box S3 / S4 / S5](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/figs/t39_auroc.png)

![Cách dựng proposal + Qwen](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/figs/proposals.png)

![F8.1b theo nguồn đề xuất](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/figs/f81b_sources.png)

![Làm sạch kho B0](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/figs/bank_clean.png)

### 0.2 Chưa được (V0)
| # | Việc | Kết quả | Nguồn |
|---|---|---|---|
| C1 | **Làm sạch kho ảnh lành B0** (kho nhiễm vết ~88 % — task 39) | **KHÔNG ĐẠT cả 3 cách:** kho Hydro (F1 0,358 → 0,19) · B2 lọc ngoại lai (AUROC trong / ngoài box 0,529) · B3 bỏ patch giống mẫu vết (cổng 0,566 < 0,65) | [EXP-046 §4g–§4i](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| C2 | Qwen F8.1b trên S4 + S5 | **INCONCLUSIVE** — ΔAUROC +0,038 [−0,006; +0,079] (KTC chạm 0) | [EXP-048 §4e](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) |
| C3 | Qwen few-shot (F8.2) · Qwen trên dải S2 (F8.2-S2) | **INCONCLUSIVE** — ΔAUROC −0,013 / +0,018, KTC chứa 0 | [EXP-049](../../../../experiments/LVL-EXP-049_20261024_F82_QWEN_FEWSHOT_XEP_HANG/README.md) · [EXP-050](../../../../experiments/LVL-EXP-050_20261024_F82_S2_QWEN_NHAN_DIEN_TREN_DAI_S2/README.md) |
| C4 | Lưới bản đồ mịn / bước ½ ô / đa tỉ lệ (C5 / T10) | **KHÔNG ĐẠT** — khoá lưới 23 × 42 (QĐ 107) | [EXP-046 §4c / §4d](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| C5 | **Recall còn thấp** | proposal tốt nhất top 5: R GT2 ≈ 0,40 → ~60 % vết chưa được đề xuất | [EXP-046 §4l](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| C6 | **Nháp trên ảnh lành còn nhiều** | chế độ cũ: mọi ảnh Good 114 đều có nháp (FPR ảnh 1,0; ~3 box / ảnh top 3); ngưỡng hai tầng top 3 giảm nháp / ảnh Good 3,00 → 0,54 (−82 %) nhưng F1 S4 + S5 (10 vùng) 0,353 → 0,220 | [EXP-046 §4k](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| C7 | **Local chưa vượt GPT S2** | Q3 + Qwen top 5 − GPT S2: ΔF1 +0,007 [−0,18; +0,20] (ngang), ΔP −0,47 (GPT chính xác hơn nhiều) | [EXP-048 §4c](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) |
| C8 | **Chưa có xác nhận trên tập chưa dùng** — GT3 / task 38 chưa vẽ; mọi kết luận trên đây là dev | — | QĐ 105 · CT-059 |

### 0.3 Phân tích
1. **Nút thắt không phải kho ảnh lành.** Nguồn mạnh nhất (S5) không dùng kho; S3 kNN không tách vết khỏi cáp lành ngay cả khi loại ảnh khỏi kho của chính nó; ba cách làm sạch kho đều thất bại. → **Dừng đầu tư vào kho** (B1 / B2 / B3 / Hydro); task 39 không còn là ưu tiên.
2. **Cách dựng đề xuất quan trọng ngang chọn model.** Chỉ đổi 10 → 3 vùng / nguồn đã +0,034 F1 — lớn hơn mọi biến thể kho đã thử. → Đòn bẩy rẻ còn lại nằm ở **heatmap → box** (số vùng, gộp mảnh dọc sợi, cổng ảnh), đúng FID §3.3 "Vùng → box".
3. **Qwen là bộ xếp hạng / cổng thứ hai đáng tin, chưa phải bộ tìm vết.** Tín hiệu xếp hạng +0,03–0,04 AUROC lặp lại trên 3 nguồn đề xuất — nhất quán nhưng nhỏ so với nhiễu 50 ảnh → cần thước lớn hơn / độc lập để chốt (GT3), không cần thêm biến thể Qwen trước đó.
4. **Hai lỗi chính của nháp: thiếu vết (R 0,40) và thừa nháp trên ảnh lành (FPR ảnh 1,0).** Cổng ảnh (bản đồ S5 + Qwen F8.1a) là cách trực tiếp giảm nháp thừa — đã có tín hiệu ΔP +0,10.
5. **Dev đã cạn.** Mọi chênh lệch còn lại (0,01–0,03) nằm trong nhiễu dev → **GT3 / task 38 là đường găng** của mọi quyết định cấu hình tiếp theo.
6. **Rủi ro mới:** S5 AnomalyCLIP thành nguồn chính → **checkpoint `_visa` + licence** (chưa xác nhận) phải xử lý trước khi nháp từ S5 vào bất cứ gì giao khách.
8. **Phân bố lỗi LineVue khác Hydro (Andy #1584, V0):** LineVue ≈ 70–75 % **crushed + long scratch** (gold v1: 39 % + 30 %; task 39: 45 % + 30 %) — Hydro ngược lại (spaced 35 % · deposit 18 % · crushed 11 % · long scratch 10 %, 276 lỗi). → thước báo **recall crushed + long scratch là chính** (spaced vẫn báo — 19 % ảnh lỗi, nhưng 4 % trong kho "good") · nhãn task 39 khớp phân bố LineVue → hợp làm nhãn RF-DETR · bảng cỡ DEC-001 cho 2 lớp này chỉ từ 31 / 27 lỗi Hydro → hiệu chỉnh bằng box LineVue sau · theo lớp crushed (151 box) S3 0,69 ≈ S4 / S5 0,67 → theo dõi recall crushed khi chấm GT3.
7. **Đường sản phẩm (slide James):** proposal + Qwen → CVAT nháp → người sửa → **model riêng dự án (RF-DETR Stage 2)** chỉ giữ khi tốt hơn trên gold. RF-DETR chưa kiểm sẵn sàng (CT-064) — là việc Claude làm được ngay, không cần Andy.

### 0.4 Kế hoạch ưu tiên tiếp theo — **QĐ 113** (phương án B, Andy #1575 / #1580 — [chốt](../../source/20261024_andy_qd113_chot_phuong_an_b.md))
**Proposal mặc định:** S4 PatchCore (bộ nhớ cố định) + S5 AnomalyCLIP, 3 vùng / nguồn · **top 3 = nháp CVAT · top 5 = ứng viên Qwen** · cổng Qwen quyết sau GT3.

| Ưu tiên | Việc | Ai · chi phí (V3) | Trạng thái / cổng |
|---|---|---|---|
| **1** | **GT3 / task 38** — chấm **một lần** theo `F85_LOCK` (EXP-044 §2.5): F8.1b trên P1 (S4 + S5) · P1 vs P2 · cổng Qwen | Claude chuẩn bị **XONG** · **Andy vẽ (10 / 24)** → `f85_pull --confirm` → `f85_score` (CPU, phút) | đang chờ Andy |
| **2** | **RF-DETR Stage 2 (F6) — pilot (QĐ 115)**: nhãn = 114 box task 39 (26 ảnh, **dừng task 39 ở 44 ảnh**) + 57 nhãn cũ = 171 box · âm = ảnh `lanh` · **đường học 50 % / 100 %** · recall riêng crushed + long scratch | Claude: **CT-064 (đang làm)** → README pilot (Andy duyệt) → train (GPU, ước 1–2 giờ) | điều kiện a–f ↓ |
| **2b** | **Stage 1 trên ảnh `train_fit` anomaly** (697 ảnh; QĐ 115): lô ~30 ảnh, nháp S4 + S5 top 3 + Qwen, 70 % bất đồng / 30 % ngẫu nhiên; Andy chỉ sửa (QĐ 114) · đo giờ công / ảnh | Claude tạo task · Andy sửa | sau pilot |
| **3** | **B1 thử nhỏ** — kho ảnh `lanh` task 39 cho S4 (không đặt mục tiêu 60; B2 chỉ trên B1) | Claude, GPU ~10 phút (bộ nhớ S4 dựng lại từ B1) | sau 2 |
| phụ | heatmap → box (số vùng / gộp mảnh dọc sợi) · licence checkpoint `_visa` AnomalyCLIP (S5 nay là nguồn mặc định) · F2 GPT lô 1 | Claude · Andy (licence, giá token) | khi rảnh |

**Điều kiện trước khi train RF-DETR bằng box task 39** (khắc phục điểm yếu Claude nêu ở #1579):

| # | Điều kiện | Vì sao |
|---|---|---|
| a | **Andy xác nhận box task 39 = toàn bộ vết của ảnh** (theo DEC-001); ảnh chưa vẽ hết → không dùng | task 39 thiết kế để audit kho; RF-DETR không có vùng bỏ qua → vết sót thành "nền" |
| b | **Loại 41 ảnh `calib`** + mọi ảnh gold / `hold` / F8.5 — chỉ ảnh `train_fit` (`b1_sample`) | đúng vai trò (FID §3.0 / §3.7); hiện ~26 ảnh có box sau khi loại |
| c | Âm = ảnh `lanh` (verified_good) của `b1_sample` | cấm lấy ảnh "model không ra box" làm âm (CONS-039 §2c) |
| d | Chia train / valid theo `run` / `group_id` (F0) | chống rò |
| e | Báo số box theo lớp trước khi train (hiện: crushed 68 · long scratch 46 · other 20 · deposit 9 · spaced 6 · welded 1 · broken 1 — chưa loại `calib`) | lớp hiếm → báo recall theo lớp, không để F1 tổng che |
| f | Chấm trên **GT3** (24 ảnh, chưa dùng train) + gold_dev ("dev"); **giữ model chỉ khi tốt hơn nháp S4 + S5** cùng thước | luật Stage 2 trên slide James |

**Dừng / không làm tiếp:** làm sạch kho bằng đặc trưng S3 (B2 / B3 / Hydro) · C5 / T10 · S3 trong proposal · thêm biến thể Qwen (few-shot / S2 / fine-tune F8.3) trước GT3.
**Andy quyết / làm:** (1) vẽ xong task 38 · (2) **điều kiện (a)** — task 39: các ảnh đã vẽ có vẽ hết vết chưa? (tiếp tục task 39 = thêm nhãn RF-DETR) · (3) DEC-001 v0.1 · (4) licence `_visa` · (5) giá token F2.

## 0b. Kế hoạch v0.7–v0.10 (lịch sử — thay bởi §0)
(v0.7, 2026-10-24 — gộp QĐ 107 / 108 / 109)
**Đã chốt:** Qwen = **nhận diện vết khi có vùng tốt / tín hiệu xếp hạng thứ hai** (không phải proposal engine — QĐ 109; F8.1b PASS dev) · nhánh bản đồ: thành công hiện nay **đến nhiều từ AnomalyCLIP** → giữ **ensemble S3 + S4 + S5** (QĐ 108); nút thắt = **kho good B0** + **chuyển heatmap → proposal** · **dừng C5 / T10**, khoá lưới 23 × 42 (QĐ 107) · thước: **GT2** (QĐ 105).
**Lộ trình tổng (QĐ 109):** GT3 / F8.5 → few-shot verification → GPT + heatmap → RF-DETR Stage 2.

| # | Việc | Nhánh | Ai · chi phí | Trạng thái |
|---|---|---|---|---|
| **1a** | **Task 39 — B1**: audit 141 ảnh (100 B0 + 41 hiệu chỉnh) → `verified_good` | bản đồ (QĐ 108 "ưu tiên cao nhất") | **Andy** ~1,5–2 giờ | ⏳ chờ Andy |
| **1b** | **Task 38 — F8.5 / GT3**: 24 ảnh `hold` vẽ mù (DEC-001) → chấm lại F8.1a / F8.1b trên thước chưa dùng | Qwen (QĐ 109 ưu tiên 1) | **Andy** ~1–1,5 giờ → Claude | ⏳ chờ Andy |
| 2 | **B2** (loại patch ngoại lai) → **F3 chạy lại trên B1 / B2** (ensemble S3 + S4 + S5, chấm GT2 + spaced strand) | bản đồ | Claude, ~45–60 phút GPU | sau 1a |
| 3 | **F8.2 few-shot verifier** — [EXP-049](../../../../experiments/LVL-EXP-049_20261024_F82_QWEN_FEWSHOT_XEP_HANG/README.md) (README DRAFT) | Qwen (ưu tiên 2) | Andy duyệt → GPU ~15–20 phút | ⏳ chờ duyệt |
| 3b | **F8.2-S2** — Qwen nhận diện box GPT S2 trên ảnh dải S2 (chưa từng thử; FID v1.5) | Qwen | Claude viết README → Andy duyệt → GPU ~5 phút | chưa viết |
| 4 | Trích vùng từ heatmap (bổ sung FID §3.3) | bản đồ | Claude → Andy duyệt | sau 2 |
| 5 | GPT + heatmap (F4) → **RF-DETR Stage 2** (F6, nhãn đã duyệt 57 + nhãn âm B1; thêm nhãn qua F2 lô 1) | đường chính | Claude chuẩn bị; F2 cần giá token + "ok lô 1" | sau 1a |
| — | **Andy quyết:** làm task 38 hay 39 trước · ngưỡng F8.1b (D1) · ngưỡng B2 · checkpoint `_visa` + licence AnomalyCLIP · giá token F2 | — | Andy | ⏳ |
| dừng | C5 / T10 · F8.3 fine-tune (chưa mở) | — | — | — |

**Kết quả đêm 24/10 (QĐ 110 / 111, V0 — báo cáo chuẩn trong từng EXP):**
| Việc | Kết quả | Báo cáo |
|---|---|---|
| Kho ảnh lành **Hydro** chuẩn hoá (Hc khớp bề rộng cáp · Hs khớp bề rộng sợi) | **KHÔNG ĐẠT** — kém B0 rất xa: ensemble F1 GT2 0,358 → 0,19 / 0,21; spaced 0,39 → 0,11 (khác loại cáp: Hydro ~8,5 sợi mảnh, LineVue ~4,7 sợi to) | [EXP-046 §4g](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) |
| **EXP-049** F8.2 few-shot (1 dương spaced + 1 âm) | **KHÔNG ĐẠT (INCONCLUSIVE)** — ΔAUROC xếp hạng −0,013 [−0,055; +0,029]; F1 K5 0,423 → 0,436 trong nhiễu | [EXP-049](../../../../experiments/LVL-EXP-049_20261024_F82_QWEN_FEWSHOT_XEP_HANG/README.md) DONE |
| **EXP-050** F8.2-S2 (Qwen trên ảnh dải S2) | **KHÔNG ĐẠT (INCONCLUSIVE)** — crop ΔAUROC +0,018 [−0,009; +0,045]; box GPT trên GT2 67 / 75 trúng → không đo được lọc | [EXP-050](../../../../experiments/LVL-EXP-050_20261024_F82_S2_QWEN_NHAN_DIEN_TREN_DAI_S2/README.md) DONE |
**Đọc:** (1) kho "bình thường" phải là **cáp LineVue** → quay lại làm sạch B0: **B2 tự động trên B0** + kiểm bằng 70 box task 39 (không thêm công Andy), hoặc dùng ảnh có vết **bỏ patch trong box** (cần bổ sung FID) · (2) Qwen zero-shot + V1-rank trên bản đồ cũ vẫn là cấu hình tốt nhất (F8.1b PASS dev); few-shot / đường S2 chưa thêm gì → ưu tiên **GT3 / F8.5 (task 38)** để xác nhận trên tập chưa dùng, rồi GPT + heatmap → RF-DETR.

**Cập nhật 24/10 chiều (CT-065, V0 — [EXP-046 §4h / §4i](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md)):** làm sạch B0 không tốn công Andy **KHÔNG ĐẠT** cả hai cách — **B2** tự động (AUROC trong / ngoài box 0,529) · **B3** bỏ patch giống mẫu vết 70 box (cổng LOO 0,566 < 0,65) → đặc trưng patch S3 không tách vết khỏi cáp lành. Việc 2 (B2 → F3) **thay bằng**:

| # | Việc | Nhánh | Ai · chi phí | Trạng thái |
|---|---|---|---|---|
| **2'** | **Thước 70 box cho S3 / S4 / S5** (Andy #1562 "AnomalyCLIP chưa thử?" → "viết vào kế hoạch và thử"; FID-017 v1.7 §3.3): thước 70 box task 39 (21 ảnh khách "good" Andy vẽ mù `vet`, DEC-001): mỗi nguồn bản đồ trên lưới 23 × 42, ô cáp tâm trong box vs ô cáp ngoài box → AUROC gộp + trung bình theo ảnh; **ảnh được chấm phải bị loại khỏi kho của chính nó** (S3: kNN bỏ patch cùng ảnh — dùng lại `b2_audit`; S4 PatchCore: coreset B0 như EXP-031, bỏ phần tử bộ nhớ cùng ảnh; S5 AnomalyCLIP: zero-shot, không kho); ngưỡng "nguồn thấy vết" = AUROC ≥ 0,65 (như cổng B3). Mục đích: biết nguồn nào thật sự "thấy" vết LineVue → dồn trọng số ensemble / kho vào nguồn đó | bản đồ | Claude, GPU ~15 phút | **XONG** — S5 AnomalyCLIP **0,747** · S4 PatchCore 0,668 · S3 DINOv2 0,552 (không thấy vết) → [EXP-046 §4j](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md); đề xuất: ensemble nghiêng S5 (+ S4), đo lại GT2 — chờ Andy |
| **2''** | **Proposal = S4 PatchCore + S5 AnomalyCLIP** (QĐ 112, Andy #1563) | bản đồ | Claude, CPU | **XONG** — F1 GT2 top 5 0,368 (S3 + S4 + S5: 0,363) · spaced 0,61 (0,53) → [EXP-046 §4k](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md); Qwen F8.1b trên S4 + S5 (Andy #1564): **INCONCLUSIVE** — ΔAUROC +0,034 [−0,006; +0,072], F1 K5 0,376 < Q3 + Qwen 0,423 → [EXP-048 §4e](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) · **sửa cách dựng (Andy #1565): 3 vùng / nguồn** → S4 + S5 bản đồ top 5 **0,402**, + Qwen 0,411 ≈ Q3 + Qwen 0,423 ([EXP-046 §4l](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md)) |

**Claude làm ngay được trong lúc chờ (CPU, 0 USD):** README F8.2-S2 (3b) · code `b1_pull` + B2 kèm test (để 2 chạy ngay khi xong 1a) · kiểm sẵn sàng RF-DETR Stage 2 (5).
**Đề xuất thứ tự công Andy:** **task 39 trước** — mở khoá cả F3 chạy lại (đề xuất tốt hơn cho Qwen) lẫn RF-DETR (nhãn âm đã audit); task 38 sau (cần đề xuất bản đồ trên 24 ảnh — dùng được bản đồ B1 nếu có). Andy đổi thì làm theo.

## 1. Đường phụ thuộc (v0.2 — lịch sử, đã thay bởi §0)
```
F0 khoá (Andy 30 cặp) ──┬──> F3 bản đồ đã sửa ──(B1 audit Andy)──┐
                        └──> F8.5 dev mới (Andy vẽ mù 20–30 ảnh) ─┼──> F8.1 V1-rank CHẠY THẬT ──> quyết PASS / FAIL / INCONCLUSIVE
F8.4 audit mù gold v1 (Andy 30–60 phút) ──> thước công bằng cho dev ─┘            │
                                                                                  ├─ PASS → F8.2 cách hỏi / F8.3 (a) bộ phân loại → (b) QLoRA (Andy duyệt từng việc)
                                                                                  └─ FAIL / hết hạn → dừng nhánh Qwen làm bộ xác minh (ghi phạm vi)
```
- **F8.1 không đo lại trên bản đồ cũ** — đã có mốc Q3; FID §3.9: "kết luận trên bản đồ F3 + dev mới F8.5".
- **F8.4 trước mọi phép đo mới trên gold v1** (bài học CA-044: gold v1 có thể nghiêng về nguồn đã sinh ra nó).
- **EXP-043 (F8.3 a) tạm dừng** (CA-045) — chỉ mở sau F8.1 có tín hiệu.

## 2. Lịch chi tiết (v0.2 — lịch sử)
Ngày = lịch dự kiến (V3); "Claude" = việc CPU / code / README làm được ngay; "Andy" = công người; "GPU" chỉ sau README APPROVED.
| # | Việc (mã FID) | Ai | Khi | Bao lâu | Đầu ra | Cổng / điều kiện xong |
|---|---|---|---|---|---|---|
| **1** | **README EXP-044 F8.1** — V1-rank trên bản đồ F3 + F8.5: đề xuất, ô + câu (Q0 M), luật kết hợp hạng, K = 3, so sánh chính vs "chỉ bản đồ F3 top 3", luật ba trạng thái `decide_cascade`, hạn chót | Claude | **23/10 (ngay)** | ~1 giờ | `experiments/LVL-EXP-044_…/README.md` DRAFT | Andy duyệt README (không GPU tới khi có F3 + F8.5) |
| **2** | **F8.4 code + task CVAT** — chọn mẫu (82 A11_vote2 + 30 S2 + 30 bản đồ chưa ghép + 20 ngẫu nhiên, seed 0), khử trùng lặp → `source_ids` ẩn, trộn, che nguồn; test T9 F8.4 | Claude | 23/10 | ~2–3 giờ | `src/lvl/qwen_verify.py` (hàm audit) + test · README EXP-045 · task CVAT local | Andy duyệt README → đẩy task |
| 3 | **F0 30 cặp** `projects/linevue/f0/neighbor_review.csv` | **Andy** | 23–24/10 | ~15 phút | CSV điền | Claude nạp `review_ok` → tắt `SPLIT_UNVERIFIED` cho gold_final (nếu 0 `same_physical`, ≤ 2 `unsure`) |
| **4** | **README EXP-046 F3** + `src/lvl/anomaly_region.py` + test T3 (kho ∩ hiệu chỉnh = ∅, tái lập S3 / S4 EXP-038 (a) tất định (b) ≤ 2 px) | Claude | 23–24/10 | ~3–4 giờ | code + test + README DRAFT | Andy duyệt README |
| 5 | **Chọn mẫu audit B1** (~100 ảnh good `train_fit` phân tầng `run` + ~40 `normal_calibration` khác nhóm) → task CVAT | Claude | 24/10 (sau #3) | ~1 giờ | danh sách + task | F0 khoá |
| 6 | **Audit B1 + hiệu chỉnh** (`verified_good` / có vết) | **Andy** | 24–26/10 | ~1,5–2 giờ | nhãn audit | — |
| 7 | **F8.4 audit mù** (`real_defect` / `not_defect` / `uncertain`) | **Andy** | 24–26/10 | ~30–60 phút | `gold_v1_audit` (không sửa gold v1) | Claude chấm P trước / sau phân xử mọi nguồn |
| 8 | **F8.5 chọn 20–30 ảnh dev mới** — xem §3 Q2 (không có `run` tách được) | Claude chọn · **Andy vẽ mù** | 24–27/10 | Claude ~30 phút · Andy ~1–1,5 giờ | `gold_dev_v2` (blind-first, một lớp) | F0 khoá + rubric FID-008 v1.3 |
| 9 | **F3 chạy** — T3 (a)(b) (~5 phút, coreset B0 đã lưu) → kho B1 coreset (~25 phút GPU, V0 EXP-031 1.520 s) → ngưỡng hai tầng → đề xuất top K | GPU | 26–27/10 | ~45 phút | bản đồ F3 + `results` | README EXP-046 APPROVED + B1 xong; luật dừng §3.3 |
| **10** | **F8.1 chạy thật** — Qwen NF4 (+ fp16 phụ) trên đề xuất F3 top 10 / ảnh (gold v1 dev + F8.5) → V1-rank K = 3 → `decide_cascade` | GPU | **27–28/10** | ~15 phút GPU (V0 Q3 ~9 phút / 50 ảnh) + chấm CPU | `results/f81.json` + báo cáo | README EXP-044 APPROVED; trong hạn 28–30/10 |
| 11 | **Quyết nhánh Qwen** | **Andy** | 28–30/10 | — | QĐ mới | PASS → mở F8.2 / F8.3 (a) (EXP-043 sẵn) · FAIL / INCONCLUSIVE → dừng hoặc gia hạn |
| 12 | F8.2 / F8.3 (chỉ khi PASS) — (a) bộ phân loại nhẹ (EXP-043, ~15 phút GPU) → (b) QLoRA thử VRAM ≤ 1–2 ngày | Claude + GPU | sau 30/10 | 0,5–2 ngày | EXP riêng | Andy duyệt từng việc; không làm chậm F6 |

**Song song (FID §3.8 Tuần 1, không thuộc đường Qwen):** F1 `scripts/gold_sample_size.py` (Claude, ~2 giờ, CPU) · F2 lô 1 GPT S2 (code xong; cần Andy giá token + "ok lô 1", ~0,60 USD) · V7 hỏi James · EXP-042 F5 chờ mask độc lập.

## 2b. Trạng thái (cập nhật 2026-10-23 chiều, V0)
| # | Việc | Trạng thái | Kết quả / báo cáo |
|---|---|---|---|
| 1 | README F8.1 | ✅ | [EXP-044](../../../../experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/README.md) |
| 2 | F8.4 code + mẫu | ✅ phần CPU · ⏳ đẩy CVAT | [EXP-045](../../../../experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md): 124 mục / 47 ảnh (GPT S2 chỉ 17 thay 30) |
| 4 + 9 | F3 code + chạy **vòng B0** (bản đồ EXP-031 đã lưu, CPU; Andy #1484) | ✅ B0 · ⏳ B1 | [EXP-046](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) v0.2 + hình + Word: S4 hai tầng FP / ảnh Good 2,94 → 0,45 (−85 %); R@3 gold v1 0,287 → 0,144 (vòng tròn CA-044); **23 / 50 ảnh dev 0 đề xuất** (chặn ở ngưỡng ô / độ thô lưới — đính chính theo C2) |
| 10 | F8.1 trên F3 B0, **chỉ gold v1 dev** (F8.5 chưa có) | ✅ dev | [EXP-044](../../../../experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/README.md) v0.4 + hình + Word: AUROC xếp hạng map 0,653 = map + Qwen 0,653 (Δ 0,000 [−0,12; +0,12]); V1-rank ΔF1 −0,024 → **FAIL (dev)**; Qwen trung vị `s` 0,041 (nghiêng NO) |
| 10b | **F8.1 tách đôi (QĐ 106, FID-017 v1.3)** — chấm lại trên GT2 (QĐ 105) | ✅ dev | [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) §4c: bản đồ cũ **F8.1a INCONCLUSIVE · F8.1b PASS (dev)** · F3 B0 F8.1a FAIL · F8.1b INCONCLUSIVE → F8.2 được mở (Andy duyệt từng việc) |
| C5 / T10 | **Bản đồ mịn + bước ½ ô + đa tỉ lệ** (FID §3.3 T10) cho S3 DINOv2 **và** S4 PatchCore | ✅ **KHÔNG ĐẠT** | [EXP-046](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) §4c–§4d: mọi biến thể kém lưới gốc 23 × 42; hai tầng cắt spaced strand (S4 0,333 → 0,167) |
| S5 | **AnomalyCLIP** (đối chứng FID) + hợp nguồn | ✅ | EXP-046 §4e: **S5 nguồn đơn tốt nhất F1 GT2 0,305**; S3 + S4 → + S5 0,284 → 0,358; "bản đồ cũ" = S3 + S4 + S5 (CA-050) |
| spaced | Recall theo lớp mọi nguồn (Andy #1530 / #1531) | ✅ | [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) §4d: spaced strand bản đồ cũ 0,444 · top 5 + Qwen **0,694** · GPT S2 0,028 · Qwen tự tìm 0 |
| F8.5 | Chọn 24 ảnh `hold` sạch + CVAT task 38 vẽ mù | ✅ task · không bắt buộc vẽ (QĐ 105) | EXP-044 §4b |
| 3, 6, 7, 8 | công Andy (30 cặp · B1 · F8.4 · F8.5) | ⏳ chờ Andy (30 cặp chỉ cần trước F7 — CA-047) | — |

## 2c. Bước tiếp theo + đề xuất mới (xếp hàng — Andy chọn ưu tiên)
| Ưu tiên đề xuất | Việc | Nguồn | Ai · chi phí | Vì sao |
|---|---|---|---|---|
| **A1** | **Andy quyết nhánh Qwen F8.1** | kết quả #10 | Andy | ✅ **(b) giữ tới F8.5 — QĐ 102** |
| **A2** | Andy điền **30 cặp F0** | §2 #3 | Andy ~15 phút | mở F3-B1 + F8.5 (đường găng) |
| **C1** | **S2 + bản đồ F3** (gộp F4 — mục tiêu A): bản đồ có thêm vết GPT bỏ sót không? | FID §3.4 + §3.6 (A) — **mới đề xuất** (#1486) | Claude, CPU vài phút | ✅ XONG ([EXP-047](../../../../experiments/LVL-EXP-047_20261023_F4_S2_CONG_BAN_DO_F3_KADD/README.md)): K_add = 1 F1 0,441 → 0,460 (+8 TP), ΔF1 +0,019 [−0,013; +0,059], +0,26 FP / ảnh Good |
| **C2** | **Quét ngưỡng F3**: mục tiêu FPR ảnh 0,20 / 0,30 / 0,40 × q 99 / 99,5 × K 3 / 5 (đường recall–FP, dev) | FID §3.3 "chọn theo đánh đổi" — **mới** (#1486) | Claude, CPU vài phút | ✅ XONG (EXP-046 §4b): hạ ngưỡng không tăng recall, chỉ tăng FP → giữ mặc định; giới hạn = độ thô lưới → C5 |
| C3 | **F8.4 `push` / `pull`** task CVAT local (124 mục) | §2 #2 | Claude ~1 giờ → Andy ~30–40 phút | thước công bằng cho mọi nguồn |
| C4 | **F1** `scripts/gold_sample_size.py` + T1 | FID §3.8 Tuần 1 | Claude ~2 giờ, CPU | còn nợ từ Tuần 1 (CA-045) |
| C5 | **Bản đồ mịn hơn** (bước ½ ô + đa tỉ lệ), vết nhỏ | FID §3.3 (T10) — **mới** (#1486) | GPU ~30 phút (coreset B0 có sẵn) | ❌ **KHÔNG ĐẠT cho cả S3 DINOv2 + S4 PatchCore** (T10 đúng FID: bước ½ ô / đa tỉ lệ — EXP-046 §4d, #1529; S5 = đối chứng) · lưới mịn C5 S3 ([EXP-046](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) §4c, 2026-10-24): DINOv2 lưới gốc 54 × 96 → F1 GT2 cũ 0,251 → 0,106 · hai tầng 0,104 → 0,113 (FP ×3) |
| C6 | Đính chính EXP-041 §4c + FID-017 §3.5 (thước SAM 3 vòng tròn) + K-check "nguồn gốc thước" vào AIMS §13.1 | CA-044 | Claude, tài liệu | Andy duyệt sửa FID / AIMS |
| — | F2 lô 1 GPT S2 | FID §3.8 | cần giá token + "ok lô 1" | ~0,60 USD |

| **C7** *(mới — từ kết quả F8.4)* | **Chấm lại trên "gold v1 + vết Andy xác nhận"** (`gold_v1_audit`: thêm 59 vết `loi_chua_ghi`, bỏ qua `uncertain`) cho **mọi nguồn đã đo**: thang Qwen A0–A11 / Q-S2 / Q-S2r · GPT S2 · bản đồ cũ / F3 · S2 + bản đồ · V1-rank — **độ nhạy dev**, không sửa gold v1 (QĐ 86) | [EXP-045](../../../../experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md) §3: gold v1 thiếu nhiều vết (35 % vùng ngẫu nhiên có lỗi); P Qwen 0,26 → 0,75 | Claude, CPU ~1 giờ | ✅ XONG [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) v0.3: Qwen A11_vote2 ≈ GPT S2 **chỉ khi** tính vết rất nhỏ (~24 px, Andy gắn lỗi 93 %); bỏ vết < 1.500 px² → kém GPT rõ (ΔF1 −0,24) — **CA-046** · cần rubric cỡ tối thiểu + F8.5 vẽ mù |

| **C8** *(mới — Andy #1501)* | **GT3 (CT-059):** ảnh ngẫu nhiên (`hold` sạch, 20–30 ảnh = F8.5), Andy vẽ mù theo quy ước "một vết = cả vùng lỗi" + cỡ tối thiểu → xét pool mọi nguồn → chấm lại GPT S2 / Qwen A11_vote2 / bản đồ F3 / S2 + F3 | QĐ 103 (gold v2 tạm) · [RPT-026](../LVL-RPT-026_20261023_THUOC_DO_GT1_GT2_GOLD_V2/README.md) | Claude chọn ảnh ~30 phút → Andy vẽ ~1,5–2 giờ | cần 30 cặp F0 + quy ước cỡ vết (James V7) |

**Đề xuất thứ tự (cập nhật sau F8.4):** **C7 lên đầu** (rẻ, có thể đổi hướng nhánh Qwen) → C4 / C5. Trước đó: A1 → A2 (Andy) song song C1 → C2 → C3 → C4 → C5 (Claude). Andy đổi thứ tự thì Claude làm theo.

## 2g. NHÁNH QWEN (v0.6 — QĐ 109, Andy #1542 [nguyên văn](../../source/20261024_andy_qd109_qwen_recognition.md)) — bổ sung §2f
**Vai trò:** Qwen **không phải proposal engine** mà là **bộ nhận diện vết khi có vùng tốt** → **tín hiệu xếp hạng thứ hai** (map + Qwen `s` → xếp hạng; F8.1b PASS dev — phát hiện lớn nhất của F8). **Mục tiêu: tăng độ chính xác nhận diện của Qwen.**
**Lộ trình tổng:** GT3 / F8.5 → few-shot verification → GPT + heatmap (S2 + S3 + S4 + S5) → RF-DETR Stage 2 — "giữ được local AI, vừa vượt hiệu năng GPT proposal hiện tại".
| Ưu tiên Qwen | Việc | Ai · chi phí | Cổng |
|---|---|---|---|
| **1** | **F8.5 / GT3** — task 38 (24 ảnh `hold` vẽ mù, DEC-001) → chấm lại F8.1a / F8.1b trên thước chưa dùng | Andy ~1–1,5 giờ → Claude CPU (cần đề xuất bản đồ + `s` Qwen trên 24 ảnh: GPU ~5 phút) | — |
| **2** | **F8.2 few-shot verifier** — [EXP-049](../../../../experiments/LVL-EXP-049_20261024_F82_QWEN_FEWSHOT_XEP_HANG/README.md) (README DRAFT) | Andy duyệt README → GPU ~15–20 phút | README APPROVED |
| **2b** | **F8.2-S2** — Qwen **nhận diện box GPT S2 trên chính ảnh dải S2** (chưa từng thử; FID v1.5 ngoại lệ) | README riêng → GPU ~5 phút (75 box / 50 ảnh, 0 USD — dùng S2 đã lưu) | README APPROVED |
| sau | GPT + heatmap (F4, EXP-047 K_add) → RF-DETR Stage 2 (F6) | §2f song song B | sau B1 |
Nhánh bản đồ (§2f) giữ nguyên: **B1 → B2 → F3 chạy lại** (Andy audit task 39) — hai nhánh chạy song song; công Andy: task 39 (B1) và task 38 (GT3) — Andy chọn làm cái nào trước.

## 2f. KẾ HOẠCH MỚI (v0.5 — QĐ 108, Andy #1541 [nguyên văn](../../source/20261024_andy_qd108_anomalyclip_b1_b2.md)) — thay §2e
**Cách hiểu sau CA-050:** thành công hiện nay của nhánh bản đồ **đến nhiều từ S5 AnomalyCLIP** (EXP-046 §4e) → **giữ AnomalyCLIP trong ensemble S3 + S4 + S5** (FID-017 v1.4). Nút thắt lớn nhất nhiều khả năng ở **chất lượng kho good B0** và **cách chuyển heatmap thành proposal**, không ở độ mịn lưới → **dừng C5 / T10**.
| Thứ tự | Việc | Ai · chi phí | Trạng thái / cổng |
|---|---|---|---|
| **1 (cao nhất)** | **B1** — audit 141 ảnh (100 B0 phân tầng `run` + 41 hiệu chỉnh) → `verified_good` | Andy ~1,5–2 giờ (CVAT task 39) → Claude `b1_pull` | ⏳ chờ Andy |
| **2** | **B2** — loại patch ngoại lai trong kho good (ngưỡng ghi trước FID v1.4: phân vị 99,5 khoảng cách kNN khác ảnh) | Claude, CPU / GPU nhẹ | sau B1 |
| **3** | **F3 chạy lại trên B1 và B2** — kho mới cho S3 DINOv2 (kNN) + S4 PatchCore (coreset mới ~25 phút GPU); S5 zero-shot giữ, hiệu chỉnh lại trên `normal_calibration` đã xác minh → ensemble S3 + S4 + S5 (cũ / hai tầng) → chấm GT2 + spaced strand + FP / ảnh Good; so B0 | Claude ~45–60 phút GPU | sau B1 / B2 |
| sau 3 | Trích vùng từ heatmap (bổ sung FID §3.3 → Andy duyệt) | Claude | CT-063 |
| **Song song A** | **F8.5 / GT3** — task 38 (24 ảnh `hold`, vẽ mù) → đánh giá lại Qwen xếp hạng (F8.1b) trên thước mới | Andy ~1–1,5 giờ → Claude CPU | ⏳ chờ Andy |
| **Song song B** | **RF-DETR Stage 2** (FID §3.7 F6 — một lớp `defect`): nhãn đã duyệt hiện có (57 nhãn / 16 ảnh `train_fit`, `s1b002`) + nhãn âm từ B1 (`verified_good`) → mốc đường ống; thêm nhãn qua F2 lô GPT S2 → CVAT (cần giá token + "ok lô 1", CT-060) | Claude chuẩn bị (CPU) → GPU khi đủ nhãn | FID: "chỉ sau F0 + nhãn âm đã audit" → sau B1 |
| dừng | C5 / T10 (độ mịn lưới, bước ½ ô, đa tỉ lệ) | — | QĐ 107 / 108 |
| giữ hàng | D1 ngưỡng F8.1b · D2 EXP-049 few-shot (DRAFT) · D3 | — | §2d |

## 2e. Ưu tiên mới (v0.4 — QĐ 107, Andy #1535 [nguyên văn](../../source/20261024_andy_uu_tien_b1_b2_proposal.md)) — thay thứ tự §2d
**C5 / T10 đã bác bỏ giả thuyết "vết nhỏ vì ô quá lớn" → giữ lưới 23 × 42, không đầu tư thêm C5 / T10.** Chưa chứng minh: nhánh bản đồ đã tối ưu · S4 là nguồn tốt nhất · cần model bản đồ mới.
| Ưu tiên | Việc | Ai · chi phí | Ghi chú |
|---|---|---|---|
| **1** | **B1 / B2 — kho ảnh lành sạch** (FID §3.3): Claude chọn mẫu B1 (~100 / 526 good `train_fit` phân tầng `run` + ~40 `normal_calibration` khác nhóm) → task CVAT → **Andy audit** (`verified_good` / có vết) → dựng B1, B2 → chạy lại bản đồ S3 / S4 / S5 + F3 → chấm GT2 + spaced strand | Claude ~1 giờ → Andy ~1,5–2 giờ → GPU ~30–45 phút (PatchCore coreset mới) | = §2 #5 / #6 / #9 · **#5 XONG 24/10: CVAT task 39 (141 ảnh) — chờ Andy audit** |
| **2** | **Trích vùng từ heatmap** (= §2d D5): gộp mảnh / tách theo dải sợi / cỡ box theo vết — bổ sung FID-017 §3.3 → Andy duyệt → CPU trên bản đồ đã lưu | Claude | lưới khoá 23 × 42 |
| **3** | **GT3 / F8.5** (task 38, 24 ảnh vẽ mù — §2d D6) → đánh giá lại **Qwen xếp hạng (F8.1b)** trên thước mới | Andy ~1–1,5 giờ → Claude CPU | xác nhận F8.1b PASS dev |
| sau | D1 ngưỡng F8.1b · D2 EXP-049 few-shot (README DRAFT) · D3 · D4 vai trò S5 · D7 đường chính | — | giữ trong hàng |

## 2d. Hàng việc mới (v0.3, 2026-10-24 — Andy #1533: "đề xuất thử nghiệm / kế hoạch tiếp thì đưa vào kế hoạch")
Căn cứ: GT2 = thước nhánh Qwen (QĐ 105) · F8.1 tách đôi (QĐ 106): trên **bản đồ cũ S3 + S4 + S5** F8.1a Gate INCONCLUSIVE · **F8.1b Ranking PASS (dev)** → F8.2 mở (Andy duyệt từng việc). Thứ tự đề xuất (Andy đổi thì Claude làm theo):
| # | Việc | Nguồn trong FID | Ai · chi phí | Vì sao / cổng |
|---|---|---|---|---|
| **D1** | **Andy xác nhận ngưỡng F8.1b** (cận dưới ΔAUROC > 0 · cận trên ΔF1 K3 ≥ 0 · Δ spaced ≥ −0,05) — đặt sau khi xem số dev | FID v1.3 §3.9 | Andy | không xác nhận → PASS chỉ là "dev, tiêu chí sau khi xem" |
| **D2** | **F8.2 P1 few-shot** (1 dương + 1 âm từ `train_fit`, không từ gold / cùng `run` tập chấm) trên đề xuất **bản đồ cũ top 10** → `s` mới → V1-rank → ΔAUROC xếp hạng + F1 K3 / K5 + spaced, GT2 | FID §3.9 F8.2 (P1 few-shot) | Claude: README EXP mới (Andy duyệt) → GPU ~10–15 phút, 0 USD | tăng AUROC xếp hạng (hiện +0,041) |
| D3 | **F8.2 P1 2–3 cách diễn đạt + bỏ phiếu** · đồng thuận sau lật (V2) trên cùng đề xuất | FID §3.9 F8.2 / V2 | Claude, GPU ~15 phút | giảm nháp sai (P bản đồ cũ + Qwen top 5 = 0,42) |
| D4 | **Vai trò S5 AnomalyCLIP**: đối chứng → nguồn đề xuất (S5 tốt nhất đơn nguồn) | FID §3.3 (đổi = Andy quyết) | Andy (+ kiểm checkpoint `_visa`, licence — EXP-031 ghi "chưa xác nhận") | nếu đổi: sửa FID-017 §3.3 |
| D5 | **Cách tạo box từ bản đồ** (gộp mảnh gần nhau / tách theo dải sợi) — giới hạn thật sau C5 / T10 | chưa có trong FID → bổ sung FID-017 §3.3 | Claude viết bổ sung → Andy duyệt → CPU | T10: độ mịn không phải đòn bẩy |
| D6 | **Task 38 vẽ mù (24 ảnh)** → xác nhận F8.1b trên tập chưa dùng | FID §3.9 F8.5 (QĐ 105: không bắt buộc) | Andy ~1–1,5 giờ | PASS dev → PASS chính thức |
| D7 | Đường chính (song song, không thuộc Qwen): F2 lô 1 GPT S2 → F4 → CVAT → F6 RF-DETR | FID §3.2 / §3.4 / §3.7 | cần giá token + "ok lô 1" (CT-060) | mục tiêu B: model local |
| — | Còn từ §2c: C4 F1 `gold_sample_size.py` (CPU ~2 giờ) · C6 đính chính EXP-041 §4c / FID §3.5 | §3.8 | Claude | nợ Tuần 1 |

## 3. Rủi ro + câu hỏi cho Andy
| Q | Rủi ro / câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Thứ tự 1 → 2 → 4 (Claude) và 3 → 6 / 7 → 8 (Andy) như §2? | **Duyệt** |
| Q2 | **F8.5 không có `run` tách được** (V0 F0: `train_fit` / dev / `hold` chung 17 / 18 run; chỉ `inspection_14` tách — đó là gold_final, cấm dùng). Chọn F8.5 từ đâu? (a) `hold` phần **không** gần trùng `train_fit` (≈ 37 % `hold`, V0 F0 / CT-058) → ghi `SPLIT_UNVERIFIED` · (b) chờ video mới (CT-057) · (c) bỏ F8.5, F8.1 chỉ trên gold v1 dev + bản F8.4 | **(a)** — 20–30 ảnh từ `hold` sạch theo dHash + khác `group_id`, vẽ mù; ghi rõ "dev, SPLIT_UNVERIFIED" |
| Q3 | Hạn 28–30/10 phụ thuộc công Andy (#3, #6, #7, #8 ≈ 3,5–4,5 giờ trong 23–27/10) | Andy xếp lịch; trễ → Claude báo, Andy gia hạn (Q13) |
| Q4 | F8.4 dùng 82 nháp **A11_vote2** (Qwen) — nhánh Qwen tự tìm box đã dừng (Q1 FAIL); vẫn giữ như FID? | **Giữ** (FID §3.9) — đo P của mọi nguồn trên cùng thước |

## 4. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.14 | 2026-10-24 | §0.3 ý 8 (phân bố lỗi LineVue ≠ Hydro, Andy #1584) · §0.4 QĐ 115: dừng task 39 ở 44 ảnh, pilot RF-DETR đường học, 2b Stage 1 anomaly |
| v0.13 | 2026-10-24 | §0.4 viết lại theo **QĐ 113** (phương án B, Andy #1580): proposal mặc định · thứ tự GT3 → RF-DETR (box task 39) → B1 nhỏ · điều kiện a–f trước khi train; HTML v0.13 |
| v0.12 | 2026-10-24 | §0 cập nhật (Andy #1577): Đ1 theo 151 box · Đ7 sẵn sàng GT3 · Đ8 coreset S4 · 5 hình chính · trạng thái ưu tiên 1 · #1575 / #1576 chờ chốt; HTML v0.12 |
| v0.11 | 2026-10-24 | **§0 viết lại** (Andy #1568): 0.1 Được · 0.2 Chưa được · 0.3 Phân tích · 0.4 Kế hoạch ưu tiên 1–5 + dừng + Andy quyết; §0 cũ → §0b lịch sử; HTML v0.11 |
| v0.10 | 2026-10-24 | §0 việc 2'' proposal S4 + S5 (QĐ 112) — XONG |
| v0.9 | 2026-10-24 | §0 cập nhật CT-065: B2 / B3 trên B0 KHÔNG ĐẠT (EXP-046 §4h / §4i) → việc 2' thước 70 box S3 / S4 / S5 (Andy #1562) |
| v0.8 | 2026-10-24 | §0 kết quả đêm 24/10: kho Hydro KHÔNG ĐẠT · EXP-049 / EXP-050 KHÔNG ĐẠT (INCONCLUSIVE) + đọc / hướng tiếp (QĐ 110 / 111) |
| v0.7 | 2026-10-24 | **§0 viết lại thành KẾ HOẠCH HIỆN HÀNH** gộp QĐ 107–109 (bảng việc 1a–5 + Andy quyết + Claude làm ngay); §1–§2 đánh dấu lịch sử — Andy #1543 (§0 cũ v0.2 làm người đọc thấy kế hoạch cũ trước) |
| v0.6 | 2026-10-24 | **§2g nhánh Qwen (QĐ 109, Andy #1542):** Qwen = nhận diện / xếp hạng thứ hai; ưu tiên 1 F8.5 / GT3 · 2 F8.2 few-shot (EXP-049) · 2b F8.2-S2 (Qwen trên ảnh dải S2) · lộ trình GT3 → few-shot → GPT + heatmap → RF-DETR |
| v0.5 | 2026-10-24 | **§2f KẾ HOẠCH MỚI (QĐ 108, Andy #1541):** 1 B1 → 2 B2 → 3 F3 chạy lại trên B1 / B2 (ensemble S3 + S4 + S5) · song song F8.5 / GT3 + RF-DETR Stage 2 · dừng C5 / T10 · giữ AnomalyCLIP |
| v0.4 | 2026-10-24 | §2e ưu tiên mới QĐ 107 (Andy #1535): 1 B1 / B2 · 2 trích vùng từ heatmap · 3 GT3 / F8.5 Qwen xếp hạng; khoá lưới 23 × 42, dừng C5 / T10 |
| v0.3 | 2026-10-24 | §2b trạng thái C5 / T10 / S5 / spaced / F8.5 / F8.1 tách đôi · **§2d hàng việc mới D1–D7** (mọi đề xuất phiên 24/10 đưa vào kế hoạch — Andy #1533) |
| v0.2 | 2026-10-23 | §2b trạng thái (F3 B0 + F8.1 dev xong) · §2c bước tiếp + đề xuất mới C1 / C2 / C5 xếp hàng (Andy #1487) |
| v0.1 | 2026-10-23 | Bản đầu (Andy #1482) sau CA-045 |
