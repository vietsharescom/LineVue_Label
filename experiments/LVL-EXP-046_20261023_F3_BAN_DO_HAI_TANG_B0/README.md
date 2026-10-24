# LVL-EXP-046 — F3 bản đồ bất thường: ngưỡng hai tầng (B0) · C2 quét ngưỡng · C5 / T10 độ mịn lưới · S5 AnomalyCLIP · chuẩn bị B1
ID: LVL-EXP-046 | Version: v0.19 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-CS-005 · SRS-ST1-002 · [FID-017 v1.3](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.3 F3 + T3 (**luật: kho, hiệu chỉnh, hai tầng, lọc dài, phép đo, luật dừng — ở đó, không chép lại**) · [EXP-031](../LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) (bản đồ) · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) bước 4 / 9 · Andy #1484 "làm đi, thử nghiệm ra kết quả" · QĐ 105 (GT2) / 107 (ưu tiên B1 / B2, khoá lưới)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-046 -- python experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/exp046.py` | Phần nặng: `runs/LVL-EXP-046/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-017 §3.3 F3 — sửa nguồn đề xuất bản đồ bất thường để có ít nháp sai trên ảnh lành mà không mất vết: vòng **B0** (ngưỡng hai tầng, §4) + C2 quét ngưỡng (§4b) + C5 lưới mịn (§4c) + T10 bước ½ ô / đa tỉ lệ cho S3 DINOv2 **và** S4 PatchCore (§4d) + S5 AnomalyCLIP đối chứng (§4e) + chọn mẫu audit B1 (§4f) |
| **Cập nhật 24/10 chiều (§4h–§4l, V0)** | **Proposal mặc định = S4 + S5, giữ 3 vùng / nguồn** (QĐ 112): F1 GT2 top 5 **0,402** (cao nhất khi chỉ dùng bản đồ; S3 + S4 + S5 cùng cách 0,391) · thước box Andy vẽ mù (36 ảnh / 151 box): AUROC **S5 0,675 ≈ S4 0,657 > S3 0,579** (S3 dưới ngưỡng 0,65) · làm sạch kho B0 **KHÔNG ĐẠT** (B2 AUROC 0,529 · B3 0,566 · Hydro) · lỗi dựng đề xuất cũ (10 vùng / nguồn) đã sửa · coreset S4 không tất định → bộ nhớ cố định |
| Chỉ số | P / R@3 / F1 tìm vùng @ IoU 0,3 (bảng E10 VLM box dùng 0,5 — dự án dùng 0,3 cho vùng, như EXP-038) trên gold v1 → **GT2 (QĐ 105)** · recall theo cỡ vết + **spaced strand** · FPR ảnh + FP / ảnh trên 114 ảnh Good kiểm riêng |
| Đầu vào | 50 ảnh gold_dev (LVL-DS-002) · bản đồ EXP-031 (S3 DINOv2 cả khung, S4 PatchCore ô cáp, S5 AnomalyCLIP, kho B0 526 ảnh good) · bản đồ chạy lại (C5 DINOv2 54 × 96 GPU 139 s; T10 PatchCore pixel GPU 146 s) |
| Đầu ra | box đề xuất top K / ảnh + điểm + `rank_pct` (`runs/LVL-EXP-046/proposals_*.json`) |
| Độ chính xác | Tốt nhất đơn nguồn trên GT2: **S5 AnomalyCLIP 0,305** (đối chứng, §4e) · S4 lưới gốc, chế độ cũ 0,284 (P 0,39 · R 0,22) · S4 hai tầng (F3 B0 chọn) 0,176 với FP / ảnh Good 2,94 → 0,45 (−85 %) · mọi biến thể lưới mịn / ½ ô / đa tỉ lệ 0,07–0,20 |
| Ổn chưa | **Một phần.** B0 hai tầng ĐẠT luật dừng FID (giảm FP ≥ 50 %) nhưng mất recall (F1 0,284 → 0,176; spaced strand 0,333 → 0,167). C2, C5, T10: **KHÔNG ĐẠT** — không biến thể nào hơn lưới gốc |
| **Giá trị chính của C5 / T10** | **Bác bỏ giả thuyết "vết nhỏ bị sót vì ô bản đồ quá lớn"** (chính §4b C2 đề ra: "giới hạn recall = độ thô lưới → C5 là đòn bẩy"): tăng độ phân giải (C5 54 × 96), bước ½ ô và đa tỉ lệ (T10, S3 + S4) **đều không tăng** F1 / recall (T10: recall vết nhỏ < 43 px của mọi biến thể 0,00–0,05, không hơn lưới gốc S4 0,088; C5 không đo theo cỡ — F1 giảm) → **giữ lưới 23 × 42, không đầu tư thêm C5 / T10** (QĐ 107). Giới hạn nằm ở **kho ảnh lành** và **cách trích vùng từ heatmap** |
| **Kho Hydro (QĐ 110, §4g)** | **KHÔNG ĐẠT** — kho ảnh lành Hydro chuẩn hoá (Hc / Hs) kém B0 rất xa (ensemble 0,358 → 0,19–0,21; spaced 0,39 → 0,11): khác loại cáp → kho phải là cáp LineVue |
| **Cách hiểu sau CA-050 (QĐ 108)** | Thành công hiện nay của nhánh bản đồ **đến nhiều từ S5 AnomalyCLIP** (đơn nguồn 0,305; hợp + S5: 0,284 → 0,358; "bản đồ cũ" của F8.1b PASS dev gồm S5) → **giữ AnomalyCLIP trong ensemble** (FID-017 v1.4). Nút thắt lớn nhất nhiều khả năng ở **chất lượng kho good B0** (S3 / S4) và **cách chuyển heatmap thành proposal** |
| Chưa chứng minh | (1) nhánh bản đồ **đã tối ưu** · (2) S4 PatchCore là nguồn tốt nhất (thực tế S5 AnomalyCLIP đơn nguồn 0,305 > S4 0,284; chỉ dev) · (3) **cần model bản đồ mới** — chưa thử B1 / B2 và cách trích vùng khác thì chưa kết luận được |
| So với model nào | Bản đồ cũ (hợp S3 + S4 + S5, phân vị / ảnh) F1 GT2 0,363 · GPT S2 0,416 · Qwen A11_vote2 0,419 (EXP-048) |
| Cải thiện | → [RPT-025 v0.12](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §0 (kế hoạch hiện hành — không ghi ở đây) |

## 1. Lần chạy này — dữ liệu (V0) và lệch FID
| Mục | Giá trị |
|---|---|
| Bản đồ | `runs/LVL-EXP-031/maps_dinov2_full.npz` (S3) · `maps_patchcore.npz` (S4), lưới 23 × 42, kho = B0 526 ảnh good `train_fit` · AnomalyCLIP (S5) = đối chứng — vòng B0 không dùng, chấm riêng ở §4e |
| Hiệu chỉnh | 58 ảnh good để riêng của EXP-030 **trừ 17 ảnh chung nhóm với kho** (luật tầng 2) → **41** |
| Ảnh lành kiểm riêng | **114** ảnh good `train_dev` không thuộc gold_dev, 0 chung nhóm với kho, 11 lượt quay |
| Dev | 50 ảnh gold v1 (188 vết; **58 vết không do bản đồ đề xuất** — FID ước 62) |
| Code | `src/lvl/anomaly_region.py` + 7 test T3 (gồm **T3 b: tái lập đúng box S3 / S4 EXP-038 trên 50 ảnh**) |
| **Lệch FID** | D1 hiệu chỉnh + ảnh lành kiểm riêng = **nhãn khách "good", chưa Andy xác minh** (FID: "đã xác minh") · D2 T3 (a) "chạy model hai lần" **chưa làm** — dùng bản đồ đã lưu, không chạy lại DINOv2 / PatchCore · D3 chưa có B1 / B2 |

## 4. Kết quả (V0, 2026-10-23 11:46 UTC, [results/f3.json](results/f3.json) · [results/f3.md](results/f3.md))
| Cấu hình (B0) | P | R@3 (gold v1) | F1 | R@3 vết không do bản đồ (n = 58) | FPR ảnh, 114 Good [KTC theo run] | FP / ảnh Good | Luật dừng |
|---|---|---|---|---|---|---|---|
| S4 PatchCore, cũ (phân vị / ảnh) | 0,383 | 0,287 | 0,328 | 0,052 | 1,00 | 2,94 | (mốc) |
| **S4, hai tầng (chọn)** | **0,443** | 0,144 | 0,217 | **0,086** | **0,26** [0,11; 0,45] | **0,45** (−85 %) | ✅ |
| S3 DINOv2, hai tầng | 0,357 | 0,080 | 0,130 | 0,034 | 0,11 [0,03; 0,24] | 0,18 (−94 %) | ✅ |
| S3 + S4 hợp, hai tầng | 0,403 | 0,144 | 0,212 | 0,069 | 0,32 [0,18; 0,50] | 0,56 | — (FPR > 0,30) |
- Ngưỡng hai tầng **đạt mục tiêu F3**: ảnh lành gần như không còn nháp (dev 5 ảnh Good: 15 → 0; 114 ảnh Good: FP / ảnh 2,94 → 0,45). Lọc dài không đổi gì đáng kể.
- **R@3 trên gold v1 giảm một nửa** (0,287 → 0,144) — **đọc thận trọng (CA-044):** 126 / 188 vết gold v1 sinh ra từ chính cách cũ (phân vị / ảnh) → cách cũ được lợi. Trên **58 vết không do bản đồ đề xuất** (thước ít vòng tròn hơn), recall **tăng** 0,052 → 0,086 (n nhỏ, rất thấp ở cả hai).
- Chọn theo luật ghi trước: **S4 hai tầng, không lọc dài** → đề xuất top 10 / ảnh cho EXP-044 (89 đề xuất / 27 ảnh dev — 23 ảnh dưới ngưỡng ảnh = 0 đề xuất).
- Lệch FID D1–D3 (§1) còn nguyên: hiệu chỉnh / ảnh lành chưa xác minh; chưa có B1.
- **Điểm yếu thấy được trên hình:** ảnh có nhiều vết nhỏ (10 vết gold) ra **0 đề xuất**; 23 / 50 ảnh dev không có đề xuất. ~~Chặn ở ngưỡng ảnh~~ — **đính chính bằng §4b (C2):** chặn ở **ngưỡng ô** (q 99,5 = 36,77 > ngưỡng ảnh 36,44) và gốc là **độ thô lưới bản đồ** — ~~giả thuyết này~~ **bị bác bỏ ở §4c / §4d** (C5 / T10: lưới mịn, bước ½ ô, đa tỉ lệ đều không tăng recall).

### 4b. C2 — quét ngưỡng (RPT-025 §2c, Andy #1488; V0 2026-10-23 12:17 UTC, [results/f3_sweep.json](results/f3_sweep.json) · [results/f3_sweep.md](results/f3_sweep.md))
Lưới: mục tiêu FPR ảnh {0,20 · 0,30 · 0,40} × ngưỡng ô q {95 · 97 · 98 · 99 · 99,5} × K {3 · 5}, S4 B0; kèm F1 khi gộp S2 (K_add = 1, `fuse.add_map`).
| Cấu hình (K = 3) | ảnh có đề xuất / 50 | P | R | R vết không do bản đồ | FP / ảnh Good (114) | S2 + bản đồ K_add 1: F1 · ΔF1 [KTC] |
|---|---|---|---|---|---|---|
| **FPR 0,20 · q 99,5 (mặc định FID)** | 27 | **0,443** | 0,144 | **0,086** | **0,45** | 0,460 · +0,019 [−0,013; +0,059] |
| FPR 0,20 · q 99 | 28 | 0,406 | 0,138 | 0,052 | 0,53 | **0,465** · +0,024 [−0,011; +0,068] |
| FPR 0,20 · q 95 | 28 | 0,284 | 0,112 | 0,103 | 0,82 | 0,449 · +0,008 |
| FPR 0,40 · q 95 | 34 | 0,294 | 0,144 | 0,103 | 1,42 | 0,454 · +0,013 |
- **Hạ ngưỡng không tăng recall** (R 0,10–0,14 mọi ô lưới) mà P giảm, FP / ảnh Good tăng 2–3 lần: ngưỡng thấp làm các ô dính thành vùng to → box lệch IoU với vết. Nâng mục tiêu FPR ảnh gần như không đổi gì vì **ngưỡng ô** mới là ràng buộc.
- **Kết luận C2: giữ mặc định FID (0,20 · 99,5).** q 99 cho F1 gộp nhỉnh hơn (+0,005) — trong nhiễu, không đổi. Giới hạn recall nằm ở **độ thô lưới 23 × 42 (ô ~46 px)** → C5 (bản đồ mịn hơn) là đòn bẩy tiếp theo. *(Giả thuyết tại thời điểm C2 — **bị bác bỏ** ở §4c / §4d, QĐ 107.)*

![C2 quét ngưỡng](figs/sweep.png)

![Đánh đổi FP trên ảnh lành vs recall](figs/tradeoff.png)
![Ví dụ cách cũ vs hai tầng](figs/examples.png)

### 4c. C5 — bản đồ mịn (RPT-025 §2c, QĐ 102; Andy #1527; V0 2026-10-24 00:43–00:46 UTC, [results/fine_gpu.json](results/fine_gpu.json) · [results/fine_score.json](results/fine_score.json) · [results/fine_score.md](results/fine_score.md))
- **Cách làm (rẻ nhất):** S3 DINOv2 cả khung chạy ở 1344 × 756 → lưới token gốc **54 × 96 (ô ~20 px)**; EXP-031 gộp về 23 × 42 (ô ~46 px). Bước `fine_gpu` chạy lại đúng cấu hình EXP-031 (kho B0 526 ảnh, 10 % patch, seed 0) và **giữ lưới gốc** — 139 s GPU, VRAM 991 MB. **Tái lập:** gộp bản mịn về 23 × 42 khớp bản EXP-031 **lệch 0,0** (354 ảnh). Chưa làm bước ½ ô / đa tỉ lệ (lưới gốc đã mịn hơn 2,3 lần).
- Bước `fine_score` (CPU): F3 (`anomaly_region`, ngưỡng hiệu chỉnh riêng từng bản đồ trên **41** ảnh hiệu chỉnh — 58 good để riêng trừ 17 chung nhóm kho) trên S3f vs S3 / S4 23 × 42, K = 3, chấm GT1 / **GT2** / A_strict (QĐ 105).

| Bản đồ · chế độ | ảnh có đề xuất / 50 | F1 GT2 | P · R GT2 | FP / ảnh Good 114 |
|---|---|---|---|---|
| S3 23 × 42 · cũ | 50 | 0,251 | 0,34 · 0,20 | 2,90 |
| **S3f 54 × 96 · cũ** | 50 | **0,106** | 0,14 · 0,09 | 3,00 |
| S3 23 × 42 · hai tầng | 19 | 0,104 | 0,36 · 0,06 | 0,18 |
| **S3f 54 × 96 · hai tầng** | 25 | **0,113** | 0,25 · 0,07 | 0,59 |
| S4 PatchCore · cũ | 50 | 0,284 | 0,39 · 0,22 | 2,94 |
| S4 · hai tầng (F3 B0 đã chọn) | 27 | 0,175 | 0,44 · 0,11 | 0,45 |
![C5 bản đồ mịn](figs/c5_fine.png)

- **Kết luận C5 — CHỈ cho S3 DINOv2: KHÔNG ĐẠT.** (Đính chính Andy #1528: DINOv2 chỉ là một trong các thuật toán bản đồ; **chưa thử** bản đồ mịn cho S4 PatchCore — nguồn tốt nhất, F1 GT2 cũ 0,284 — và S5 AnomalyCLIP → không được kết luận cho cả nhánh bản đồ.) Lưới mịn làm F1 giảm mạnh ở chế độ cũ (0,251 → 0,106) và chỉ nhỉnh ở hai tầng (0,104 → 0,113) với FP / ảnh Good tăng 3 lần. Nguyên nhân (V3, chưa đo riêng): ô nhỏ → vùng bị tách mảnh, box nhỏ hơn vết (gold trung vị 43 × 92 px) → IoU < 0,3. "Độ thô lưới" (§4b) **không phải** đòn bẩy recall với cách tạo box hiện tại. ~~Theo luật dừng FID §3.3 → dừng tối ưu bản đồ~~ → chỉ dừng nhánh S3 lưới mịn; không chạy Qwen trên S3f. Sau đó đã làm: S4 PatchCore + S3 theo đúng T10 (§4d) · S5 AnomalyCLIP (§4e). Còn mở: cách tạo box từ bản đồ (RPT-025 §2e ưu tiên 2).

### 4d. T10 đúng FID §3.3 — bước ½ ô + đa tỉ lệ cho S3 DINOv2 **và** S4 PatchCore (Andy #1528 / #1529 / #1530; V0 2026-10-24 01:05–01:08 UTC, [results/t10.json](results/t10.json) · [results/t10.md](results/t10.md) · [results/t10_patchcore_gpu.json](results/t10_patchcore_gpu.json))
- **Bản đồ pixel:** S3 = bản đồ token 54 × 96 (C5) phóng về khung · S4 = `t10_patchcore_gpu.py` (.venv-ad, dùng lại coreset EXP-031, 205 ảnh = 50 gold_dev + 41 hiệu chỉnh + 114 good kiểm riêng, ~146 s GPU) → bản đồ pixel 1/4. **Tái lập lưới gốc 23 × 42:** S3 tương quan 1,0 (lệch 0,0) · S4 0,998 (lệch do ô chồng / thu nhỏ 1/4; F3 S4 hai tầng 0,176 = EXP-046 0,175).
- **Biến thể (FID T10, model không đổi):** `base` 23 × 42 · `half` = cửa sổ 1 ô gốc (~46 px), bước ½ ô (lưới 46 × 84) · `ms_mean` / `ms_max` = hợp cửa sổ 1 ô + 2 ô gốc. Box ở lưới nửa ô nới ½ ô nhỏ mỗi phía (= dấu chân cửa sổ). Ngưỡng hiệu chỉnh riêng từng (nguồn, biến thể).

| Bản đồ · chế độ | F1 GT2 base → half / ms_mean / ms_max | Recall spaced strand (GT1) base → half / ms_mean / ms_max |
|---|---|---|
| S3 DINOv2 · cũ | **0,251** → 0,189 / 0,168 / 0,184 | **0,278** → 0,167 / 0,111 / 0,167 |
| S3 DINOv2 · hai tầng | **0,104** → 0,081 / 0,071 / 0,081 | **0,083** → 0 / 0 / 0 |
| S4 PatchCore · cũ | **0,284** → 0,179 / 0,202 / 0,180 | **0,333** → 0,222 / 0,222 / 0,222 |
| S4 PatchCore · hai tầng | **0,176** → 0,121 / 0,118 / 0,128 | **0,167** → 0,139 / 0,083 / 0,139 |
![T10 biến thể bản đồ](figs/t10.png)

- **Kết luận T10 (cả S3 và S4): KHÔNG ĐẠT** — mọi biến thể bước ½ ô / đa tỉ lệ kém lưới gốc ở F1 GT2 và recall spaced strand. Giới hạn: cách tạo box ở lưới nửa ô (nới ½ ô) là một lựa chọn — chưa thử cách khác (V3). Kèm C5 (§4c) → **độ mịn lưới không phải đòn bẩy** với F3 hiện tại; tốt nhất vẫn là **lưới gốc, chế độ cũ** (S4 0,284; hợp S3 + S4 + S5 top 3 = bản đồ cũ 0,363).
- **Spaced strand (Andy #1530):** chế độ **hai tầng cắt mất lỗi cấu trúc** (S4 0,333 → 0,167; S3 0,278 → 0,083) — cái giá của giảm FP trên ảnh lành. Bản đồ cũ (hợp S3 + S4 + S5) giữ 0,444 (EXP-048 §4d).
- AnomalyCLIP (S5) = đối chứng theo FID §3.3, không thử biến thể.

### 4e. S5 AnomalyCLIP — đối chứng FID §3.3 (Andy #1534 "thử nghiệm chưa thấy anomalyclip"; V0 2026-10-24 01:40 UTC, [results/s5.json](results/s5.json) · [results/s5.md](results/s5.md))
Bản đồ S5 EXP-031 đã lưu (lưới 23 × 42, zero-shot, checkpoint `_visa` **chưa xác nhận** — EXP-031), CPU. Ngưỡng hiệu chỉnh riêng S5 trên 41 ảnh hiệu chỉnh.

| Cấu hình (chế độ cũ = phân vị / ảnh) | F1 GT2 | P · R GT2 | recall spaced / crushed / long scratch (GT1) | FP / ảnh Good 114 |
|---|---|---|---|---|
| **S5 AnomalyCLIP top 3** | **0,305** | 0,41 · 0,24 | 0,389 / 0,342 / 0,268 | 2,85 |
| S5 hai tầng top 3 | 0,115 | 0,52 · 0,06 | 0,083 / 0,110 / 0,054 | 0,26 |
| S3 + S4 top 3 | 0,284 | 0,38 · 0,23 | 0,389 / 0,274 / 0,196 | 2,98 |
| **S3 + S4 + S5 top 3** (= "bản đồ cũ") | **0,358** | 0,47 · 0,29 | 0,389 / **0,425** / 0,286 | 3,00 |
| S3 + S4 top 5 | 0,332 | 0,34 · 0,33 | 0,500 / 0,342 / 0,411 | 4,88 |
| S3 + S4 + S5 top 5 | **0,363** | 0,36 · 0,36 | **0,528** / 0,507 / 0,375 | 4,98 |
![S5 AnomalyCLIP và hợp nguồn](figs/s5.png)

- **S5 là nguồn đơn tốt nhất** (F1 GT2 0,305 > S4 0,284 > S3 0,251) và **góp thêm** khi hợp: S3 + S4 → S3 + S4 + S5 top 3 F1 0,284 → 0,358 (chủ yếu crushed 0,274 → 0,425). Hai tầng cũng cắt mất vết như S3 / S4.
- **Đính chính (CA-050):** "bản đồ cũ" dùng ở Q3 / F8.1b (EXP-041 `_q3_props`, `HEAT = S3, S4, S5`) là **hợp S3 + S4 + S5** — một số chỗ đã ghi nhầm "S3 + S4" (đã sửa). F8.1b PASS (dev) là trên nguồn có S5.
- S5 theo FID-017 §3.3 là **đối chứng** (không vào nháp mặc định) — đổi vai trò = Andy quyết (RPT-025 §2d **D4**).

### 4f. B1 — chọn mẫu audit kho ảnh lành + task CVAT (QĐ 107 ưu tiên 1, Andy #1535; V0 2026-10-24 02:00 UTC, [results/b1_select.json](results/b1_select.json) · [results/b1_cvat_task.json](results/b1_cvat_task.json))
- Bước `b1_select` (CPU, seed 20261024): **100 ảnh** từ kho B0 (good `train_fit`, nhãn khách) **phân tầng theo `run`** (11 lượt, tỉ lệ theo cỡ, tối thiểu 1 / lượt) + **41 ảnh hiệu chỉnh** đang dùng (58 good để riêng EXP-030 trừ 17 chung nhóm kho) = **141 ảnh**; 0 ảnh gold_dev; 0 ảnh thiếu mask cáp. Ghi chú: đếm lại B0 theo nhãn = **528** ảnh (EXP-031 dùng 526 — bỏ 2 ảnh không có mask cáp; mẫu không chứa 2 ảnh đó).
- Bước `b1_push`: **CVAT task 39** `linevue-exp046-b1-audit-20261023-220036` (local http://localhost:8080), 141 khung trộn thứ tự, **0 nhãn ban đầu**. Andy: ảnh lành → tag **`lanh`** · có vết → vẽ box **`vet`** (`lop`, `chac`) theo [LVL-DEC-001](../../docs/records/decisions/LVL-DEC-001_20261023_CHUAN_VET_LINEVUE_THEO_HYDRO.md) + bảng chuẩn · không chắc → tag **`khong_chac`** · **thêm tag `co_vet` (Andy #1548, 24/10)**: có vết mà không vẽ box → `has_defect` · **thêm tag `ve_het` (QĐ 113 điều kiện a, Andy #1581, bước `b1_add_tag`; nhãn cũ giữ nguyên 151 box / 40 tag)**: Andy xác nhận ảnh đã vẽ hết vết → mới được dùng làm nhãn RF-DETR (FID-017 v1.9 §3.7).
- **Chuẩn bị sẵn (2026-10-24, Andy #1545 — chạy khô đạt cả 3 bước, `runs/LVL-EXP-046/dry/`):**
  1. `exp046.py b1_pull` — đọc task 39 → `anomaly_region.b1_verdicts` (`lanh` + 0 box → `verified_good` · box `vet` → `has_defect` · `khong_chac` → `unsure` · `lanh` + box / `khong_chac` → `conflict`) → B1, `normal_calibration`, danh sách ảnh khách "good" có vết; **từ chối** khi còn ảnh chưa xét / mâu thuẫn. Cần **≥ 10** ảnh hiệu chỉnh `verified_good` (luật `calibrate`).
  2. `exp046.py b1_s3_gpu` — S3 DINOv2 (cấu hình EXP-031) kho B1 + **B2** (`anomaly_region.b2_keep`: bỏ patch có khoảng cách kNN tới ảnh khác > phân vị 99,5) → bản đồ 23 × 42 (~2–3 phút GPU).
  3. `.venv-ad … b1_patchcore_gpu.py` — S4 PatchCore kho B1 (coreset mới) + B2 **áp trên bộ nhớ coreset** (lệch FID §3.3: lọc trên ~440k patch × 1536 chiều ước nhiều giờ GPU) (~10–20 phút GPU).
  4. `exp046.py b1_score` — B0 / B1 / B2 × {S3, S4, S5, ensemble S3 + S4 + S5} × {cũ top 3 / 5, hai tầng top 3} → GT1 / GT2 / A_strict + spaced strand + FP / ảnh Good 114; lưu đề xuất ensemble top 10 / kho cho Qwen.
- Tiếp (sau khi Andy audit): `b1_pull` → B1 = ảnh `lanh` 0 box (sổ `verified_good`, không sửa nhãn khách) · `normal_calibration` = ảnh hiệu chỉnh `lanh` · B2 = B1 bỏ patch ngoại lai (ngưỡng ghi trước) → coreset / kNN mới S3 / S4 / S5 → F3 → chấm GT2 + spaced strand + FP / ảnh Good.

### 4g. Kho ảnh lành Hydro chuẩn hoá — H-cáp / H-sợi (QĐ 110, Andy #1551–#1555; nội bộ, licence CC BY-NC-SA)
- **Lý do:** task 39 (B1) — 24 / 141 ảnh đã xét, **21 ảnh khách "good" có vết (88 %)** (crushed 35 box · long scratch 22 · deposit 4 · spaced 4 …) → B1 ≥ 60 ảnh lành cần ~500 ảnh chấm → task 39 tạm dừng; thử kho ảnh lành Hydro.
- **Chọn ảnh** (`hydro_prep`, V0 [results/hydro_prep.json](results/hydro_prep.json)): 299 khung Hydro **không có box** (~100 / cáp, rải đều theo video).
- **Chuẩn hoá về hệ LineVue:** tách cáp khỏi nền xanh → **nắn thẳng** (góc trung vị 1,68° → dư tối đa 0,17°) → xám 128 ngoài mask nới 12 px → **ánh sáng**: mean / std từng kênh pixel cáp → thống kê cáp LineVue (60 ảnh B0: 130,3 / 141,0 / 129,0 ± 71 / 70 / 67) → cắt dải ngang.
- **Cỡ — hai biến thể** (V0 đo chu kỳ sợi, [results/hydro_prep_strand.json](results/hydro_prep_strand.json)): LineVue chu kỳ sợi **73,5 px**, ~**4,7 sợi** / bề rộng dải 353 px (36 ảnh) · Hydro 31–36 px, ~**8,5 sợi** / cáp 291 px → **cáp khác loại** (sợi Hydro mảnh hơn ~2 lần). **Hc** = khớp **bề rộng cáp** (dải ngang; khung S3: dải dọc rộng 348 px giữa khung xám 1920 × 1080) · **Hs** = khớp **bề rộng sợi** (phóng ×2,04–2,37 theo cáp → 3 dải con cao 353 px: mép trên / giữa / mép dưới → 897 dải).
![Hydro chuẩn hoá vs LineVue](figs/hydro_norm.jpg)
- **Kho:** S3 DINOv2 (`hydro_s3_gpu`, [results/hydro_s3_gpu.json](results/hydro_s3_gpu.json)): Hc 299 khung / 154.882 patch · Hs 897 / 464.646 · S4 PatchCore (`b1_patchcore_gpu.py --hydro=Hc|Hs`, 4 ô ngẫu nhiên / dải, coreset 10 %) · S5 zero-shot giữ nguyên · hiệu chỉnh = 41 ảnh cũ (nhãn khách — lệch FID D1 còn nguyên).
- **Kết quả** (V0 2026-10-24 04:10 UTC, `b1_score`, [results/b1_score.json](results/b1_score.json) · [results/b1_score.md](results/b1_score.md); S4 Hc / Hs: [results/Hc_s4_gpu.json](results/Hc_s4_gpu.json) · [results/Hs_s4_gpu.json](results/Hs_s4_gpu.json) — 299 dải × 4 ô, 1,22 triệu patch → coreset 122.470, ~9 phút GPU / kho):

| Nguồn (chế độ cũ) | F1 GT2: **B0** → Hc / Hs | Recall spaced strand: **B0** → Hc / Hs |
|---|---|---|
| S3 DINOv2 top 3 | **0,251** → 0,104 / 0,099 | **0,278** → 0,056 / 0,028 |
| S4 PatchCore top 3 | **0,284** → 0,107 / 0,092 | **0,361** → 0,056 / 0,056 |
| ensemble S3 + S4 + S5 top 3 | **0,358** → 0,191 / 0,207 | **0,389** → 0,111 / 0,111 |
| ensemble top 5 | **0,363** → 0,217 / 0,225 | **0,528** → 0,222 / 0,222 |
| hai tầng (S4) top 3 | **0,175** → 0,000 / 0,000 | **0,167** → 0 / 0 |
![Kho Hydro vs B0](figs/hydro_bank.png)

- **Kết luận kho Hydro: KHÔNG ĐẠT** — cả Hc và Hs kém B0 rất xa ở mọi nguồn (F1 giảm ~60 %, spaced strand gần mất hết); khớp bề rộng sợi (Hs) không hơn khớp bề rộng cáp (Hc). Chuẩn hoá hướng / nền / ánh sáng / cỡ **không bù được khác loại cáp** (Hydro ~8,5 sợi mảnh / cáp, bước bện khác vs LineVue ~4,7 sợi to): kho Hydro làm mọi vùng LineVue "lạ" như nhau → xếp hạng mất ý nghĩa. Ensemble còn ~0,2 chủ yếu nhờ S5 (zero-shot, không dùng kho).
- **Hệ quả:** kho "bình thường" phải là **cáp LineVue** → quay lại hướng làm sạch B0 (B2 tự động trên B0, hoặc dùng ảnh có vết nhưng bỏ patch trong box Andy vẽ — task 39 đã có 70 box) — RPT-025.

### 4h. B2 tự động trên toàn kho B0 — kiểm bằng 70 box `vet` task 39 (CT-065 (a)+(b), Andy #1560 "ok"; V0 2026-10-24 13:18 UTC, `exp046.py b2_audit`, [results/b2_audit.json](results/b2_audit.json); bản đồ khoảng cách `runs/LVL-EXP-046/b2_audit_dmaps.npz`)
- **Cách đo:** kho S3 DINOv2 B0 đúng cấu hình EXP-031 (526 ảnh, 10 % patch, seed 0 → 272.468 patch) → `anomaly_region.b2_keep` (phân vị 99,5; khoảng cách tới patch gần nhất của **ảnh khác**; ngưỡng 0,4168; bỏ 1.363 patch). Thước = 21 ảnh khách "good" Andy vẽ 70 box `vet` (pull 03:33 UTC; ảnh gốc = bgfill 1920 × 1080, không đổi toạ độ). Patch "trong box" = tâm patch trong box và trên mask cáp; "ngoài box" = trên cáp, ngoài mọi box. Đối chứng: 3 ảnh Andy xác minh `lanh`.

| Phép đo | Trong box | Ngoài box (cùng ảnh) |
|---|---|---|
| Patch kho **thật** của ảnh có vết bị B2 bỏ | **4 / 364 (1,1 %)** | 14 / 812 (1,7 %) |
| Mọi patch cáp có khoảng cách > ngưỡng B2 | 2,8 % (4.878 patch) | 2,0 % (12.402 patch) |
| AUROC khoảng cách: trong vs ngoài box | **0,529** | — |

- Theo box: 26 / 70 box có ≥ 1 patch vượt ngưỡng (box lớn nhiều patch nên dễ "trúng" ngẫu nhiên — không phải bằng chứng); chỉ **6 / 70** box có ≥ 50 % patch vượt. Theo lớp (≥ 1 patch): crushed 16 / 35 · long scratch 4 / 22 · deposit 3 / 4 · spaced 1 / 4 · other 0 / 3 · welded 1 / 1 · broken 1 / 1. Ảnh đối chứng `lanh`: 0,5 % / 1,2 % / 2,6 % patch vượt ngưỡng — ngang ngoài box.
![Làm sạch kho B0](figs/bank_clean.png)

- **Kết luận B2 (S3): KHÔNG ĐẠT** — B2 **không phân biệt** patch vết với patch lành (AUROC 0,53 ≈ ngẫu nhiên; patch trong box bị bỏ ít hơn ngoài box). Giải thích (V3, suy luận): kho nhiễm vết ~88 % → mỗi patch vết luôn có patch vết **giống nó ở ảnh khác** trong kho → khoảng cách nhỏ → B2 (lọc ngoại lai) không thấy; B2 chỉ làm được khi vết là thiểu số. Chưa chạy S4 PatchCore (cùng nguyên lý kNN nên không kỳ vọng khác — chưa đo).
- **Hệ quả:** không chạy F3 lại với B2 (bước (c) CT-065 không còn ý nghĩa). Hướng còn lại cần Andy duyệt trước khi làm (bổ sung FID-017 §3.3): dùng 70 box làm **mẫu vết** — bỏ khỏi kho mọi patch giống patch trong box (lan ra toàn B0), hoặc làm tiếp B1 bằng tag (không vẽ box).

### 4i. B3 — bỏ khỏi kho B0 patch giống mẫu vết 70 box (FID-017 v1.6 §3.3, Andy #1561; V0 2026-10-24 13:27 UTC, `exp046.py b3_gpu`, [results/b3_gpu.json](results/b3_gpu.json))
- **Luật ghi trước** (FID v1.6, viết trước khi chạy): mẫu vết E = patch S3 DINOv2 (lưới 54 × 96) tâm trong box `vet` + trên cáp (4.878 patch, 21 ảnh); `sim` = cos lớn nhất tới E của **ảnh khác** (LOO theo ảnh); **cổng: AUROC `sim` trong box vs cáp ngoài box (12.402 patch) ≥ 0,65**, không qua → dừng.
- **Kết quả: AUROC LOO 0,566 < 0,65 → B3 KHÔNG ĐẠT, dừng** — không làm sạch kho, không chạy F3. Tại τ = phân vị 90 ngoài box (cos 0,9695): bắt 15,0 % patch trong box khi bỏ 10,0 % patch ngoài box (gần ngẫu nhiên).
- **Đọc cùng §4h (V3, suy luận):** cả khoảng cách tới kho (B2, AUROC 0,529) lẫn độ giống mẫu vết ảnh khác (B3, 0,566) đều gần ngẫu nhiên → đặc trưng **patch DINOv2-small ở cỡ này không tách vết Andy vẽ khỏi cáp lành** — làm sạch kho theo đặc trưng S3 không khả thi, và nhiễm kho có thể **không phải** nguyên nhân chính S3 bỏ sót. Giới hạn: box bao trọn vùng lỗi (DEC-001) nên "trong box" lẫn nhiều patch sợi lành → AUROC bị pha loãng; chưa thử S4 (WRN50) / S5 (AnomalyCLIP).

### 4j. Thước 70 box cho S3 / S4 / S5 — nguồn nào "thấy" vết LineVue (FID-017 v1.7 §3.3, Andy #1562; V0 2026-10-24 14:02 UTC, [results/t39_score.json](results/t39_score.json))
- **Cách đo (ghi trước, FID v1.7):** 21 ảnh / 70 box `vet` task 39; lưới 23 × 42; ô cáp tâm trong box vs ô cáp ngoài box → AUROC; ảnh được chấm **loại khỏi kho của chính nó** — S3: kNN bỏ patch cùng ảnh (`b2_audit`) · S4: PatchCore kho B0 (2,32 triệu patch → coreset 232.038), bỏ bộ nhớ cùng ảnh (`t39_maps_gpu.py s4`, [results/t39_s4_gpu.json](results/t39_s4_gpu.json)) · S5: AnomalyCLIP zero-shot (`t39_maps_gpu.py s5`; 7 ảnh có sẵn ở EXP-031 tái lập lệch 0,0 — [results/t39_s5_gpu.json](results/t39_s5_gpu.json)). Ngưỡng "thấy vết" AUROC ≥ 0,65.

| Nguồn | AUROC gộp | TB theo ảnh | Ảnh ≥ 0,65 | Thấy vết? | crushed (35) | long scratch (22) | spaced (4) | deposit (4) |
|---|---|---|---|---|---|---|---|---|
| S3 DINOv2 | 0,552 | 0,493 | 3 / 21 | **không** | 0,757 | 0,548 | 0,372 | 0,560 |
| S4 PatchCore | 0,668 | 0,602 | 8 / 21 | có (sát ngưỡng) | 0,670 | 0,631 | 0,618 | 0,654 |
| **S5 AnomalyCLIP** | **0,747** | **0,671** | **10 / 21** | **có** | 0,719 | **0,742** | **0,675** | 0,595 |

![Bản đồ trên ảnh task 39](figs/t39_maps.png)

- **Kết luận:** **S5 AnomalyCLIP thấy vết LineVue tốt nhất** (không cần kho — không chịu nhiễm B0), S4 vừa qua ngưỡng, **S3 gần ngẫu nhiên** (trừ crushed). Khớp §4e (S5 nguồn đơn tốt nhất trên GT2) bằng một **thước độc lập** (Andy vẽ mù, ảnh ngoài gold_dev). Theo lớp số box nhỏ (spaced / deposit 4 box) — chỉ định hướng.
- **Hệ quả (đề xuất, chờ Andy):** (1) ensemble đề xuất **nghiêng về S5 (+ S4)**, S3 giảm trọng số / bỏ — phải đo lại trên GT2 trước khi đổi (FID §3.3 chọn trên dev, K3) · (2) làm sạch kho chỉ còn ý nghĩa với S4 (S4 thấy vết 0,67) — cổng B3 trên đặc trưng S4 nếu Andy muốn · (3) S3 kNN không đáng đầu tư thêm.

#### 4j-b. Thước box mở rộng — task 39 pull 15:30 UTC: 36 ảnh / 151 box (Andy #1571 / #1573; V0 2026-10-24 15:41 UTC, [results/t39b_score.json](results/t39b_score.json))
- Cùng cách đo §4j (FID v1.7); bản đồ bộ `t39b` (`t39_maps_gpu.py s3 / s5 / s4 --set=t39b`): S3 kNN bỏ patch cùng ảnh (hàm `s3` mới) · S4 dùng bộ nhớ đã lưu `runs/LVL-EXP-046/s4_B0_memory.pt` · S5 zero-shot.

| Nguồn | AUROC gộp (36 ảnh / 151 box) | §4j (21 / 70) | Ảnh ≥ 0,65 | crushed (68) | long scratch (46) | spaced (6) | deposit (9) |
|---|---|---|---|---|---|---|---|
| S3 DINOv2 | 0,579 | 0,552 | 10 / 36 | 0,691 | 0,604 | 0,475 | 0,547 |
| S4 PatchCore | **0,657** | 0,668 | 16 / 36 | 0,673 | 0,661 | 0,551 | 0,550 |
| S5 AnomalyCLIP | **0,675** | 0,747 | 16 / 36 | 0,672 | 0,671 | **0,779** | 0,453 |

![Thước box S3 / S4 / S5](figs/t39_auroc.png)

- **Đọc:** với gấp đôi box, **S5 và S4 gần ngang nhau** (0,675 vs 0,657 — cả hai qua ngưỡng 0,65; khoảng cách §4j 0,08 co lại còn 0,02), S3 vẫn dưới ngưỡng → **QĐ 112 (S4 + S5, bỏ S3) vẫn đúng**; câu "S5 tốt hơn hẳn" ở §4j **không giữ** — chỉ còn S5 hơn rõ ở spaced strand (6 box, chỉ định hướng). Deposit cả ba nguồn yếu.
- **Phát hiện tái lập (bài học):** bản đồ S4 của 21 ảnh chung **lệch tối đa 5,6** giữa lần chạy §4j (bộ nhớ dựng trong lượt) và `t39b` (bộ nhớ dựng ở lượt F8.5, đã lưu) — **coreset S4 không tất định giữa các lần dựng** (S5 lệch 0,0). Từ nay S4 dùng **một** bộ nhớ đã lưu (`s4_B0_memory.pt`) cho mọi tập (F8.5 / GT3 cũng dùng bộ này) → số S4 giữa các tập so được với nhau; số S4 §4j / §4k–§4l (bộ nhớ khác) chỉ so trong chính lượt đó.

### 4k. Proposal S4 PatchCore + S5 AnomalyCLIP (QĐ 112, Andy #1563; V0 2026-10-24 14:10 UTC, `b1_score`, [results/b1_score.json](results/b1_score.json) · [results/b1_score.md](results/b1_score.md))
- Cách gộp giữ nguyên (hạng phân vị trong từng nguồn → NMS → top K), kho B0, hiệu chỉnh 41 ảnh; dev 50 ảnh GT2. Chạy lại `b1_score`: 30 cấu hình cũ **trùng từng số** với lần trước (kiểm bằng lệnh); thêm 9 cấu hình S4 + S5. Đề xuất S4 + S5 top 10 cho Qwen: `runs/LVL-EXP-046/proposals_s45_B0_old.json`.

| Kho B0 · chế độ | F1 GT2: S3 + S4 + S5 → **S4 + S5** | Recall spaced (GT1) | FP / ảnh Good 114 |
|---|---|---|---|
| cũ top 3 | 0,358 → **0,353** | 0,389 → **0,417** | 3,00 → 3,00 |
| cũ top 5 | 0,363 → **0,368** | 0,528 → **0,611** | 4,98 → 4,92 |
| hai tầng top 3 | 0,206 → **0,220** | 0,194 → 0,194 | 0,65 → **0,54** |

- **Đọc:** bỏ S3 **không mất gì** về F1 (chênh ±0,01, trong nhiễu dev — chưa có KTC) và **tăng recall spaced strand** (top 5: 0,53 → 0,61); hai tầng ít nháp sai hơn. Khớp §4j (S3 không thấy vết). Dev dùng nhiều lần (`SPLIT_UNVERIFIED`) → chỉ xếp hạng nội bộ (K3), xác nhận trên GT3 / task 38.

### 4l. Vì sao đề xuất Q3 tốt hơn `b1_score` — giữ 3 vùng / nguồn (Andy #1565; V0 2026-10-24 14:30 UTC, `exp046.py q3style`, [results/q3style.json](results/q3style.json))
- **Tách nguyên nhân** (dev 50 ảnh, GT2): Q3 (EXP-041 `_q3_props`) = box thô EXP-038 + lọc tâm trong mask cáp nới 20 px + dài ≤ 0,6 nhịp cáp; `b1_score` = `legacy_boxes(max_regions=10)` không lọc. Biến thể: lọc bật / tắt (raw và legacy) · legacy giữ 3 vùng.
- **Kết quả:** bộ lọc tâm / dài **không đổi gì** (cùng số ở mọi biến thể). Khác biệt **chỉ do số vùng giữ lại mỗi nguồn**: EXP-038 `s35.max_regions = 3`, `b1_score` = 10. `legacy_boxes(max_regions=3)` **trùng box EXP-038 50 / 50 ảnh** và tái lập đúng Q3 (F1 GT2 top 3 / top 5 = 0,363 / 0,391). Giữ 10 vùng → mỗi nguồn thêm vùng yếu, hạng phân vị gộp kém cân bằng giữa nguồn.

| Proposal (B0, dev GT2) | F1 top 3 | **F1 top 5** | spaced top 5 (GT1) |
|---|---|---|---|
| S3 + S4 + S5, 10 vùng / nguồn (`b1_score`, §4k) | 0,358 | 0,363 | 0,528 |
| S4 + S5, 10 vùng / nguồn (§4k) | 0,353 | 0,368 | 0,611 |
| S3 + S4 + S5, 3 vùng / nguồn (= Q3) | 0,363 | 0,391 | 0,611 |
| **S4 + S5, 3 vùng / nguồn (QĐ 112, Q3-style)** | 0,358 | **0,402** | **0,667** |

![Cách dựng proposal](figs/proposals.png)

- **Kết luận:** proposal QĐ 112 dựng đúng = **S4 + S5, 3 vùng / nguồn** → tốt nhất khi chỉ dùng bản đồ (top 5 0,402). Số `b1_score` (§4f–§4k) đều dùng 10 vùng — so sánh **giữa các kho** vẫn công bằng (cùng cách dựng) nhưng mức tuyệt đối thấp hơn cách dựng Q3. Đề xuất top 10: `runs/LVL-EXP-046/proposals_s45q3_B0.json` (282 box). Qwen trên đề xuất này: [EXP-048 §4e](../LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md).

## 5. Kết luận: MỘT PHẦN (B0 qua luật dừng) · C2 / C5 / T10 KHÔNG ĐẠT
- **Giá trị chính (Andy #1535):** C5 / T10 **bác bỏ** giả thuyết "vết nhỏ vì ô bản đồ quá lớn" — tăng độ phân giải, bước ½ ô, đa tỉ lệ đều không giúp (S3 và S4) → **khoá lưới 23 × 42** (QĐ 107); đòn bẩy còn lại: **kho ảnh lành B1 / B2** và **trích vùng từ heatmap**.
- **B2 tự động trên B0 (§4h): KHÔNG ĐẠT** — AUROC trong / ngoài box Andy vẽ 0,53; kho nhiễm vết là đa số nên lọc ngoại lai không bắt được.
- **Cách dựng proposal (§4l):** giữ **3 vùng / nguồn** (như EXP-038 / Q3), không phải 10 → S4 + S5 top 5 F1 GT2 **0,402** (cao nhất khi chỉ dùng bản đồ); bộ lọc tâm / dài không tác dụng.
- **Proposal S4 + S5 (§4k, QĐ 112):** F1 GT2 ngang S3 + S4 + S5 (top 5 0,368 vs 0,363), recall spaced cao hơn (0,61 vs 0,53) → bỏ S3 khỏi proposal.
- **Thước 70 box (§4j): S5 AnomalyCLIP thấy vết tốt nhất (AUROC 0,747) · S4 0,668 · S3 0,552 (không)** — thước độc lập xác nhận S5 là nguồn mạnh nhất.
- **B3 mẫu vết (§4i): KHÔNG ĐẠT** — cổng tách LOO AUROC 0,566 < 0,65; đặc trưng patch S3 không tách vết khỏi cáp lành.
- **Kho Hydro (§4g): KHÔNG ĐẠT** — khác loại cáp, chuẩn hoá không bù được; kho bình thường phải lấy từ cáp LineVue.
- **Chưa chứng minh:** nhánh bản đồ đã tối ưu · S4 là nguồn tốt nhất · cần model bản đồ mới.
- Ngưỡng hai tầng giảm mạnh nháp sai trên ảnh lành (FP / ảnh Good −85 %) nhưng **cắt mất vết thật**, nhất là **lỗi cấu trúc spaced strand** (S4 0,333 → 0,167) — vết bản đồ bắt được mà GPT / Qwen không bắt (EXP-048 §4d).
- **Độ mịn lưới không phải đòn bẩy** với cách tạo box hiện tại: lưới mịn 54 × 96 (S3), bước ½ ô, đa tỉ lệ mean / max (S3 + S4) đều kém lưới gốc 23 × 42.
- **S5 AnomalyCLIP** là nguồn đơn tốt nhất và góp nhiều nhất vào hợp nguồn (§4e) — **CA-050 đổi cách hiểu cả nhánh bản đồ**: thành công hiện nay đến nhiều từ AnomalyCLIP → **giữ trong ensemble** (QĐ 108, FID-017 v1.4). B1 / B2 cải thiện S3 / S4 (có kho); S5 zero-shot chỉ hưởng hiệu chỉnh.
- Nguồn bản đồ dùng tiếp cho Qwen xếp hạng: **bản đồ cũ (hợp S3 + S4 + S5, phân vị / ảnh, lưới gốc)** — F8.1b PASS (dev) trên nguồn này (EXP-048 §4c).

## 6. Đánh giá, bài học
- **Cách dựng đề xuất quan trọng ngang chọn nguồn** (§4l): chỉ đổi 10 → 3 vùng / nguồn đã +0,034 F1 top 5 — lớn hơn mọi biến thể kho đã thử; mọi bước dựng đề xuất phải ghi rõ tham số (`max_regions`) và tái lập được với cách dựng tham chiếu (EXP-038) trước khi so.
- **Thước độc lập nhỏ dễ đổi kết luận** (§4j → §4j-b): 70 box cho "S5 hơn hẳn" (0,747 vs 0,668), 151 box còn 0,675 vs 0,657 — kết luận theo thước nhỏ ghi "chỉ định hướng".
- **Kiểm tái lập từng nguồn**: S5 lệch 0,0 giữa các lần chạy nhưng S4 lệch tới 5,6 (coreset) → mọi so sánh S4 giữa các tập phải dùng **một** bộ nhớ đã lưu.
- **Làm sạch kho bằng chính đặc trưng của model kNN không khả thi khi kho nhiễm vết là đa số** (§4h / §4i) — vết không phải ngoại lai; cần nhãn người (B1) hoặc model không dùng kho (S5).
- **Kết luận phải ghi đúng phạm vi đã đo** (CA-049): C5 chỉ thử S3 mà ghi "dừng tối ưu bản đồ" → đính chính; T10 làm lại cho cả S3 + S4 đúng FID §3.3.
- **"Thu nhỏ ô" ≠ "bước ½ ô"**: thu nhỏ ô tách vết thành mảnh; bước ½ ô giữ cỡ ô — vẫn không hơn, nên giới hạn nằm ở **cách tạo box từ bản đồ** (thành phần liên thông + ngưỡng), không ở độ phân giải.
- Giảm FP bằng ngưỡng toàn tập (hai tầng) trả giá bằng recall lỗi cấu trúc → đánh giá bản đồ luôn báo kèm **recall spaced strand**.
- Vì sao không chọn phương án khác: AnomalyCLIP (S5) = đối chứng theo FID §3.3 — đã chấm ở §4e (lưới gốc), chưa thử biến thể T10 cho S5; EfficientAD / SimpleNet / UniAD ở "Không làm" của FID-017 (cần FID + licence).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.19 | 2026-10-24 | Báo cáo theo chuẩn (Andy #1577): §0 thêm dòng cập nhật 24/10 chiều · 4 hình mới tại chỗ (`bank_clean.png` §4h–§4i · `t39_maps.png` bản đồ trên ảnh + `t39_auroc.png` §4j · `proposals.png` §4l) · §6 thêm 4 bài học · Word v0.19 |
| v0.18 | 2026-10-24 | §4j-b thước box 36 ảnh / 151 box: S5 0,675 ≈ S4 0,657 > S3 0,579 (QĐ 112 vẫn đúng; "S5 hơn hẳn" không giữ) + phát hiện coreset S4 không tất định → dùng bộ nhớ đã lưu (Andy #1573) |
| v0.17 | 2026-10-24 | §4l nguyên nhân Q3 > `b1_score` = 3 vs 10 vùng / nguồn (lọc tâm / dài không tác dụng); S4 + S5 3 vùng top 5 0,402; `q3style` (Andy #1565) |
| v0.16 | 2026-10-24 | §4k proposal S4 + S5 (QĐ 112, Andy #1563): ngang S3 + S4 + S5 về F1, spaced tốt hơn; `proposals_s45_*` cho Qwen |
| v0.15 | 2026-10-24 | §4j thước 70 box S3 / S4 / S5 (FID-017 v1.7): S5 0,747 · S4 0,668 · S3 0,552; `t39_maps_gpu.py` + `t39_score` (Andy #1562) |
| v0.14 | 2026-10-24 | §4i B3 (FID-017 v1.6) — cổng tách AUROC 0,566 < 0,65 → KHÔNG ĐẠT, dừng; bước `b3_gpu` + B3 trong `b1_score` (Andy #1561) |
| v0.13 | 2026-10-24 | §4h B2 tự động trên toàn B0 (S3) kiểm bằng 70 box task 39 — KHÔNG ĐẠT (AUROC 0,529); bước `b2_audit` (CT-065, Andy #1560) |
| v0.12 | 2026-10-24 | §4g kho ảnh lành Hydro chuẩn hoá Hc / Hs (QĐ 110, Andy #1551–#1555): chuẩn bị + kết quả `b1_score` — KHÔNG ĐẠT; hình `hydro_norm.jpg`, `hydro_bank.png`; mã B1 / B2 sẵn (§4f) |
| v0.11 | 2026-10-24 | §0 + §5 cách hiểu sau CA-050: thành công nhánh bản đồ đến nhiều từ AnomalyCLIP → giữ trong ensemble (QĐ 108, Andy #1541) |
| v0.10 | 2026-10-24 | Review (Andy #1540): tiêu đề theo nội dung · FID v1.3 · link kế hoạch v0.4 · đánh dấu giả thuyết "độ thô lưới" (§4, §4b) đã bị bác bỏ · §4c hiệu chỉnh 41 (không phải 58) + "còn mở" đã làm · §1 S5 · lịch sử sắp xếp |
| v0.9 | 2026-10-24 | §4f B1: chọn 141 ảnh audit (100 B0 phân tầng `run` + 41 hiệu chỉnh) + CVAT task 39 (Andy #1535, QĐ 107) |
| v0.8 | 2026-10-24 | §0 + §5: giá trị chính C5 / T10 = bác bỏ "vết nhỏ vì ô quá lớn" + "chưa chứng minh" (Andy #1535, QĐ 107) |
| v0.7 | 2026-10-24 | §4e S5 AnomalyCLIP + hợp nguồn (`s5_score`, hình `s5.png`; Andy #1534) · đính chính "bản đồ cũ" = S3 + S4 + S5 (CA-050) |
| v0.6 | 2026-10-24 | §0 đủ 8 dòng + §5 Kết luận + §6 Bài học theo EXP_TEMPLATE (Andy #1533); đề xuất tiếp → RPT-025 v0.3 |
| v0.5 | 2026-10-24 | §4d T10 đúng FID (S3 + S4 × bước ½ ô / đa tỉ lệ, `t10_patchcore_gpu.py` + `t10_score`, hình `t10.png`) — KHÔNG ĐẠT; recall spaced strand theo biến thể (Andy #1528–#1530) |
| v0.4 | 2026-10-24 | §4c C5 bản đồ mịn 54 × 96 (`fine_gpu` + `fine_score`, hình `c5_fine.png`) — KHÔNG ĐẠT (Andy #1527) |
| v0.3 | 2026-10-23 | §4b C2 quét ngưỡng + hình `sweep.png` + đính chính "chặn ở ngưỡng ảnh" → ngưỡng ô / độ thô lưới · `report_v0.3.docx` |
| v0.2 | 2026-10-23 | 2 hình + `report_v0.2.docx` (Andy #1487) |
| v0.1 | 2026-10-23 | Chạy vòng B0 (Andy #1484) |
