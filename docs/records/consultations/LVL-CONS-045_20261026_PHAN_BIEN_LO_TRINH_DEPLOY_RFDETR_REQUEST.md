# LVL-CONS-045 — Phản biện sau vòng 2: RF-DETR ô dải cáp là nguồn nháp chính? · thiết kế thử nghiệm trọn pipeline (box → mask → OBB → tên → người) · lộ trình tới deploy Phase 1
ID: LVL-CONS-045 | Version: v1.1 | Status: DONE | Date: 2026-10-26
Liên quan: [FID-018 v1.4](../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4 · [FID-007 v1.4](../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) · [FID-008 v1.5](../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) · [FID-019](../../features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) DRAFT · [RPT-032](../reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) · EXP-053 / 054 / 055 / 056 (kết quả) · EXP-052 v0.3 / 057 / 058 / 059 / 060 / 061 (DRAFT) · QĐ 133–146 · CONS cũ cùng chủ đề đã đọc (mục G): CONS-041 · 042 · 043 · 044
Nguồn được hỏi: GPT · Grok · Pilot (Copilot) — Andy dán trả lời vào `docs/records/Andy_Note/` → Claude chép nguyên văn vào `LVL-CONS-045/` (không sửa) · yêu cầu: Andy #1879

## 1. Câu hỏi (dán nguyên phần này cho AI)
> Bạn không đọc được kho mã của chúng tôi — mọi thông tin cần thiết ở dưới. Số có mã EXP / QĐ / FID để chúng tôi truy lại; bạn không cần mở. Ký hiệu mức chắc chắn: **V0** = đã đo trên dữ liệu thật · **V1** = suy từ số đã đo · **V3** = ước lượng.

### A. Dự án và đề bài gốc
- **Mục tiêu:** công cụ gán nhãn ảnh lỗi có AI hỗ trợ cho khách công nghiệp; mỗi khách một dự án, **dữ liệu không gộp**. Đầu ra mỗi vết: **box + mask + OBB + tên lỗi**, người duyệt trong CVAT.
- **Đề bài = 3 slide của trưởng dự án (James)** — gợi ý hướng, hiệu suất chưa ai biết:
  - **Slide 1 *Cold start*** (một lần / lớp / dự án): ① *Define class — type, anchors, prompts* → ② *Build gold set — people label a small set; never trained on* → ③ *VLM finds items — boxes or points; Qwen local; GPT only if data is public* → ④ *SAM 3 makes masks — box → mask → OBB* → ⑤ *Good enough? — score drafts on gold* → YES: Stage 1 người sửa nháp · NO: Stage 1 người gán từ đầu. *"Gold set scores every model, now and later. It is never used for training."*
  - **Slide 2 *Labeling loop in two stages*:** Stage 1 (lô → VLM → SAM 3 → người sửa CVAT → *"Enough labels to train? e.g. [ ] images"*) → Stage 2 (*"Train model v1 on all verified labels"* → *"Model drafts — boxes and masks"* → người sửa → *"Retrain due? N new labels since last train"* → *"Kept if better on the gold set"*).
  - **Slide 3 *Phase 1*:** (1) thử GPT trên ~50 ảnh LineVue, kiểm bằng mắt · (2) đánh giá VLM mở họ Qwen chạy tại chỗ, đo hiệu năng local, **so độ chính xác bounding box với model độc quyền** · (3) dựng **pipeline một người dùng** + tích hợp **vòng gán nhãn lõi** + hạ tầng thử Phase 1.
- **Slide không ghi:** ngưỡng "good enough", số "[ ] images", N retrain. Chủ dự án: *"good-enough phụ thuộc khách thật … đề bài không yêu cầu ngưỡng good-enough"*.
- **Deploy (QĐ 73):** **Phase 1A** = pipeline nối Stage 1 → Stage 2 cho ≥ 1 lớp, có sổ / cổng / người quyết / không ghi đè · **Phase 1B** = 1A + bằng chứng nháp giúp người (sửa nháp nhanh hơn vẽ tay, chất lượng không kém) · **test bàn giao** (QĐ 65): ~50 ảnh chọn mù từ phần khoá `test`, chạy một lần.

### B. Ràng buộc
- **Một người** (chủ dự án, không phải chuyên gia cáp) vừa gán vừa duyệt; **công người là chi phí chính** (QĐ 117: good enough = tiết kiệm công người).
- Máy: Windows 11, **RTX 2060 6 GB** (V0). Thời gian đo được (V0): RF-DETR Small train 15 epoch ~6–13 phút / nhánh (45 ảnh, VRAM 4,6 GB) · Qwen3-VL-4B NF4 ~3 s / ảnh (3,6 GB) · SAM 3 ~0,4 s / ảnh · Qwen chấm vùng ~0,24 s / vùng.
- GPT (API) được dùng **chỉ vì khách LineVue cho phép** (QĐ 36); khách khác có thể không → nhánh tại chỗ phải tự đứng được. Ngân sách GPT nhỏ (trần 5 USD / EXP).
- Gold không train / không làm ảnh mẫu; cấu hình khoá **trước** khi chấm; không dò trên thước; `test` mở một lần / bản phát hành.

### C. Dữ liệu khách LineVue (V0)
- 2.230 ảnh sạch (1920 × 1080), cáp điện trên không, lão hoá ngoài trời; khách chia `anomaly` / `good` theo thời gian video — **không đáng tin** (thư mục "good": 113 / 128 ảnh người xét có vết).
- **Phép chia v4** (theo nhóm / lượt): train_fit 1.283 · train_dev 246 (đã bị model chạy nhiều) · gold_dev 50 · hold 400 (= 424 vai trò `hold` − 24 GT3) — **bổ sung sau khi gửi (V0, 26/10): 15 video, chỉ 1 video (4 ảnh good) không dùng ở train / VALID / GT3** (CA-064) · GT3 24 · **test 226 ảnh = 1 video (`inspection_14`) · 120 anomaly / 106 good · 83 đơn vị vật lý** · loại 1.
- **Lớp (ontology v1.5, QĐ 119–127):** crushed · long_scratch · deposit · **mold** · discoloration · welded_strand · other; **shadow = không phải lỗi**. Box vẽ theo DEC-001: box **mảnh** bám sợi (cạnh ngắn trung vị 13–19 px).
- **Nhãn người (200 ảnh đã xét):**

| Tập | Vai trò | Ảnh / vết | Ghi chú |
|---|---|---|---|
| **GT3 v1.3** | thước DEV_DIAGNOSTIC (chẩn đoán, chấm cấu hình khoá một lần) | 24 ảnh · 254 vết (mold 82 · crushed 63 · long_scratch 40+ · deposit 46…) | vẽ mù; chung video với ảnh mẫu 12 / 13 → lạc quan |
| **VALID_SELECTION v1** | **chọn mọi cấu hình** vòng 2 | 15 ảnh · **3 video** · 172 vết (crushed 64 · mold 60 · long_scratch 37 · deposit 10 · discoloration 1) | manifest khoá sha `52f1a1e1…`, tách theo video; 1 video chỉ 1 ảnh |
| train (vòng 2) | train RF-DETR · ảnh mẫu · kho | 45 ảnh · 10 video | chỉ ảnh `annotation_complete` |
| 53 ảnh cũ (task 35 + 39) | chờ rà (**CVAT task 44**) | 53 ảnh · 220 box | vẽ **trước** khi có lớp mold / shadow → 0 box mold; chưa dùng cho tới khi rà xong |
| ảnh mẫu (anchors) | gọi tên | 112 ảnh · 679 box | `train_fit` |
| D5 (dự kiến) | gold `decision` (giữ / bỏ model Stage 2) | chưa vẽ | ≥ 20–30 ảnh lành + ảnh có vết, khác video |
| `gold_final` | so sánh chính A / B (FID-008 §3.11, blind-first) | chưa vẽ | lấy từ `test` = `inspection_14` |

### D. Đã đạt — kết quả (V0, ghép tâm **1–1** = số chính định vị; K = 10 nháp / ảnh)
**D1. Vòng 1 — EXP-053 (Stage 0 trọn vòng trên GT3, nguồn cũ):**

| Nguồn | P | R [KTC 95 %] | F1 | nháp / ảnh |
|---|---|---|---|---|
| N1-P1 GPT + Class Card | 1,00* | 0,18 [0,11; 0,26] | 0,30 | 2,1 |
| N2 bản đồ bất thường (PatchCore + AnomalyCLIP) + Qwen xếp hạng | 0,70 | 0,14 | 0,23 | 2,75 |
| N3 = N1 ∪ N2 | 0,80* | 0,23 [0,17; 0,30] | 0,36 | 4,2 |

\* ghép tâm một–nhiều (số cũ); ghép 1–1 chấm lại: N3 P **0,56**. Mold **1 / 82** mọi nguồn. **Gọi tên bằng ảnh mẫu** (DINOv2 + logistic, trên box người — oracle): top-1 **0,48** · top-3 **0,80** · xáo nhãn 0,19. **Đúng chỗ + đúng tên trên box máy: 5–8 % vết.** Ô 5: máy `TECH_INCONCLUSIVE`, chủ dự án "chưa good enough". → **Nút thắt = proposal coverage** (77 % vết mất ở bước tìm), không phải gọi tên.

**D2. Phân tích nguyên nhân (dữ liệu đã lưu, 0 USD):** GPT **trần mềm** ~2 box / ảnh bất kể 10,6 vết / ảnh · bản đồ bất thường **không phân biệt mold / deposit** với cáp lành (AUROC 0,48–0,60) · RF-DETR cũ train cả ảnh 512 px → vết 13 px còn ~3,5 px · ghép một–nhiều phóng đại P.

**D3. Vòng 2 (VALID 15 ảnh / 172 vết, chọn cấu hình chỉ trên VALID):**

| EXP | Thử gì | Kết quả chính | Luật 2b (ghi trước) |
|---|---|---|---|
| **056** RF-DETR Small 2 × 2 {1 lớp, 6 lớp} × {cả ảnh 512, **ô 512 px độ phân giải gốc dọc dải cáp**} (45 ảnh train — **low-data pilot**) | R0-full R 0,08 · R1-full 0,39 · R0-tile 0,49 · **R1-tile R 0,52 · P 0,60 · F1 0,56 · mold 0,57 · vết ≤ 13 px 0,53** | ô vs cả ảnh `PROVISIONAL_WINNER` (3 / 3 video) |
| 056 độ nhạy | 11–15 % box nhánh ô ≈ **cả dải** (cạnh ngắn ≥ 0,8 bề rộng dải; box người ≤ 0,51) → bỏ: R1-tile **R 0,44 / F1 0,50** | chọn sau khi xem → chỉ mô tả |
| 056 đường học | 24 ảnh → 45 ảnh: R 0,50 → 0,52 (KTC −0,02 – 0,11) | "ngang" — không kết luận bão hoà |
| 056 tên (6 lớp) | top-1 trên box đúng chỗ 0,21–0,42, mỗi nhánh **dồn về 1 lớp** | RF-DETR không dùng để gọi tên |
| **054** GPT B1: cả dải vs chia 4 đoạn (75 lượt, ~0,45 USD) | R 0,24 → **0,38**, mold 8 → 14 / 60, nhưng P 0,77 → 0,57, FP / ảnh 0,8 → 3,3 | `INCONCLUSIVE` (trượt ngân sách FP) |
| **054** mốc **N3 chạy lại trên VALID** | R 0,29 · P 0,48 · F1 0,36 | mốc cổng A |
| **054 cổng A: RF-DETR R1-tile vs N3** | ΔR@10 **+0,23**, 3 / 3 video, P 0,60, FP trong ngân sách | **`PROVISIONAL_WINNER`** |
| **054** Qwen kiểm lần hai (loại box s < trung vị) | câu cũ `M`: AUROC 0,64, F1 0,56 → **0,43** (loại 50 box có vết) · câu mới `M2` / `N2` (bỏ "structural", thêm mold / dirt): AUROC 0,41 / 0,28, **không** nâng mold, bóng lên | dừng nhánh Qwen kiểm lần hai |
| **055** kho "bình thường" sạch (vùng cáp ngoài box người, 45 / 13 ảnh) vs kho cũ bỏ video VALID (390 ảnh) | N2 R 0,186 → 0,198 / 0,203; mold không đổi; báo nhầm trên bóng 7 → 4 / 3 | `INCONCLUSIVE` → bản đồ chỉ giữ cho khách **chưa có nhãn** |

**Giới hạn đọc kèm:** RF-DETR là bản thử 45 ảnh · checkpoint `best` chọn theo mAP trên chính VALID (epoch 7; checkpoint cuối epoch 14 có sẵn) · VALID 3 video (1 video 1 ảnh) · train / VALID / GT3 cùng tuyến cáp (không có định danh cáp) · **chưa đo công người** (`PRODUCTIVITY_NOT_VERIFIED`) · mask / OBB chưa có thước (chờ người đánh dấu, task 43).

### E. Quyết định đã có (không cần bàn lại trừ khi thấy sai rõ)
Ghép tâm 1–1 = số chính định vị (QĐ 142) · ba mức thước VALID / GT3 / holdout (QĐ 142) · luật 2b: ΔR@10 ≥ +0,05 · cùng chiều ≥ 2 / 3 video · P ≥ 0,5 · FP / ảnh ≤ 1,5 × mốc → `PROVISIONAL_WINNER` (QĐ 143) · mục tiêu nghiên cứu R@10 ≥ 0,55 / F1@10 ≥ 0,60 (không phải cổng) · mold giữ trong số chính · câu "chỉ xét cáp" bắt buộc mọi prompt (QĐ 134) · tên GPT / RF-DETR chỉ là ứng viên; tên = Class Card + ảnh mẫu (QĐ 134) · kho S4 không giao video VALID (QĐ 145) · Stage 2 luật giữ (FID-007 §3.5): Δ box F1 @ IoU 0,3 có xét lớp, ghép cặp, KTC bootstrap theo đơn vị, phủ quyết theo lớp ≥ 5 nhóm, `min_gain` + `gold_decision_max_reads` bắt buộc · `gold_final` blind-first (FID-008 §3.11).

### F. Đề xuất cần phản biện
**F1. Quy trình đề xuất (= "tốt nhất hiện có", PROVISIONAL):**
```
ảnh → S0 tách dải cáp (Qwen box cáp → SAM 3 mask cáp)
    → RF-DETR Small, ô 512 px độ phân giải gốc dọc dải, top 10 box / ảnh, BỎ box cạnh ngắn ≥ 0,8 bề rộng dải, checkpoint cuối
    → SAM 3 (chế độ M0) từ box → mask → OBB
    → tên: DINOv2 + logistic trên ảnh mẫu → top-3 gợi ý
    → CVAT: người sửa / thêm vết sót / chọn tên
    → nhãn đã duyệt → train lại RF-DETR → giữ nếu tốt hơn trên gold `decision`
GPT / bản đồ / Qwen-kiểm: không dùng (chỉ thêm GPT vào N4 nếu chứng minh bù được vết RF-DETR sót)
```
**F2. Lộ trình tới deploy (D1–D10) và thí nghiệm:**

| # | Việc | EXP / FID | Đầu vào lấy từ đâu |
|---|---|---|---|
| D1 | RF-DETR **chính thức**: rà 53 ảnh (task 44) → ~90 ảnh train, luật lọc + checkpoint cuối ghi trước → VALID → GT3 một lần | EXP-056 | dữ liệu + công thức EXP-056 bản thử (không dò thêm) |
| D2 | Gọi tên R8: 12 cấu hình (2 cách cắt × DINOv2 small / base × kNN K5 / tất cả / logistic), chọn bằng **kiểm chéo bỏ-một-video trên ảnh mẫu**, khoá → VALID / GT3 một lần; chỉ số chính top-3 | EXP-052 v0.3 | ảnh mẫu 112 ảnh (bỏ ảnh VALID), vector DINOv2 dùng lại EXP-053 |
| D3 | **Trọn chuỗi kiểu deploy** trên nguồn mới: (B) VALID — người đánh dấu mask / OBB đạt, tỉ lệ annotation hoàn chỉnh · (C) **micro-pilot 6 ảnh** `hold`: 3 sửa nháp + 3 vẽ tay, ghép cặp theo độ khó, tự ghi phút → ô 5 thời điểm A | EXP-057 | model D1 (lần đầu = bản thử), cấu hình tên D2, SAM 3 M0 như EXP-053 |
| D4 | Lô M0 30 ảnh: 15 cặp, 6 task × 5 ảnh xen kẽ sửa nháp / vẽ tay → ô 5 thời điểm B (Phase 1B) | EXP-058 | nguồn ô 5 A |
| D6 | D5 vẽ mù = gold `decision` LineVue | — | ảnh `hold` khác video |
| D9 | Tích hợp pipeline: nguồn nháp gọi model thật · adapter train RF-DETR ô dải cáp · evaluate / keep theo FID-007 | FID-019 | code EXP-056 / 057 |
| D5 | Vòng Stage 1 → Stage 2 (slide 2): lô `hold` → ô 11 "đủ nhãn" (người quyết) → v1 trên mọi nhãn đã duyệt → nháp box + mask → đến hạn N → ô 16 trên D5 (Phase 1A) | EXP-059 | model D1, nguồn D3 |
| D8 | Qwen tại chỗ: benchmark + so box Qwen (A11_vote2 / prompt P1) với GPT P1 và RF-DETR trên cùng VALID | EXP-061 | box GPT P1 VALID đã có (0 USD) |
| D10 | Cập nhật truy vết SRS | — | — |
| D7 | Test bàn giao ~50 ảnh `test`, chạy một lần | EXP-060 | pipeline khoá |

**F3. Nguyên tắc "kế thừa hay làm lại":** các bước sau **kế thừa artefact đã khoá** (model RF-DETR, cấu hình tên, chế độ SAM 3, khung cáp, manifest VALID) — **không** chạy lại vòng chọn; nhưng **ảnh đánh giá mới** cho mỗi câu hỏi mới (micro-pilot / M0 / lô Stage 1 lấy từ `hold` chưa dùng; D5 vẽ mù mới; `test` chỉ ở bàn giao). VALID chỉ dùng để chọn; GT3 chỉ chẩn đoán một lần.

**F4. Vì sao có EXP-052 và EXP-057 (không gộp vào EXP-053 / 056):**

| | EXP-052 v0.3 — chọn cấu hình gọi tên (R8) | EXP-057 — trọn chuỗi trên nguồn mới + micro-pilot |
|---|---|---|
| Khoảng trống | Gọi tên của EXP-053 (top-1 0,48 / top-3 0,80) dùng **một cấu hình chọn tay**, chấm trên GT3 mà ảnh mẫu **chung video 12 / 13** → có thể lạc quan; RF-DETR 6 lớp **không gọi tên được** (dồn 1 lớp) → tên phải từ ảnh mẫu, nhưng chưa có cấu hình **chọn đúng cách** | EXP-053 chạy trọn chuỗi **với nguồn cũ** (GPT + bản đồ, R 0,23); vòng 2 (EXP-054 / 055 / 056) **chỉ đo bước tìm box** — chưa ai chạy box RF-DETR → SAM 3 → OBB → tên → CVAT, chưa đo mask / OBB trên nguồn mới, **chưa đo công người** |
| Yêu cầu đã duyệt | FID-018 §3.4.3 dòng **R8** (QĐ 141): chọn crop / K / bộ phân loại / small–base bằng **kiểm chéo theo video** trên ảnh mẫu + đo top-3 gợi ý | FID-018 §3.4.4 **cổng B** (annotation trọn bộ không giảm) + **cổng C** (công người) + §3.4.5 bước 3 **micro-pilot** "ngay khi có nguồn cải thiện đầu tiên" (QĐ 142) → ô 5 thời điểm A |
| Vì sao không sửa EXP cũ | EXP-052 có từ 24/10 (DRAFT v0.2, nhánh A–D, chưa chạy); nhánh A / C đã chạy dạng tay trong EXP-053 → **dùng lại số 052** cho đúng phần còn thiếu (không mở mã mới) | EXP-053 APPROVED với cấu hình khoá (nguồn, thước GT3) — đổi nguồn sang RF-DETR / đổi tập sang VALID trong EXP-053 = sửa EXP đã khoá (AIMS E4: cấu hình mới → mã EXP mới) |
| Đầu ra dùng cho | cấu hình tên khoá → EXP-057 / 058 / 059 (thuộc tính top-3 trong CVAT) | ô 5 A → quyết EXP-058 (M0) có dùng nháp hay không |

### G. Đã hỏi trước (không cần nhắc lại)
CONS-041 (thiết kế FID-018: Class Card, alias, ô 5, M0) · CONS-042 (nhận xét EXP-053: proposal là nút thắt) · CONS-043 (ghép 1–1, ba mức thước, micro-pilot sớm) · CONS-044 (VALID tách video + chỉ ảnh nhãn đầy đủ, luật 2b + ngân sách FP, tách phiên bản).

### H. Câu hỏi
**H1 — Đọc kết quả:**
1. Với số ở D3 (R 0,52 / P 0,60 bản thử; 0,44 / F1 0,50 sau khi bỏ box cả dải; thắng N3 +0,23 trên cùng VALID 3 video), chọn **RF-DETR ô dải cáp làm nguồn nháp chính** có đủ căn cứ không? Rủi ro lớn nhất là gì (VALID nhỏ, checkpoint chọn trên VALID, cùng tuyến cáp, box cả dải)? Cần thêm phân tích nào **trước** khi khoá?
2. Luật lọc "bỏ box cạnh ngắn ≥ 0,8 bề rộng dải" được đặt **sau khi xem** số bản thử — ghi trước cho lần chính thức như vậy có chấp nhận được không, hay nên thay bằng luật khác (vd giới hạn diện tích box / tỉ lệ cạnh)?
3. Kết quả âm (GPT chia đoạn, kho sạch, Qwen câu mới) có đọc đúng không? Có hướng nào nên **đóng hẳn** hay **giữ cho khách khác**?

**H2 — Cải thiện RF-DETR (ưu tiên theo hiệu quả / chi phí, GPU 6 GB):**
4. Sau task 44 (~90 ảnh), nên ưu tiên: (a) thêm nhãn qua vòng Stage 1, (b) tăng mẫu lớp hiếm / vết mảnh (R2), (c) hard negative bóng (R3), (d) RF-DETR-Seg / model khác, (e) cỡ ô / độ chồng / resolution khác, (f) ensemble 1 lớp + 6 lớp? Thứ tự đề xuất và tiêu chí dừng?
5. 1 lớp (`defect`) hay 6 lớp cho nguồn nháp, khi tên đã do ảnh mẫu gợi ý? (R0-tile R 0,49 vs R1-tile 0,52, `INCONCLUSIVE`).

**H3 — Thiết kế thử nghiệm trọn pipeline (EXP-057):**
6. Thiết kế phần B (VALID: người đánh dấu `mask_dat` / `obb_dat`; tỉ lệ annotation hoàn chỉnh; so với EXP-053) và phần C (micro-pilot 6 ảnh, 3 cặp ghép theo số box nháp + bóng, tự ghi phút, audit mù 2 ảnh) có đủ để quyết ô 5 thời điểm A không? Thiếu gì?
7. Mask: giữ **SAM 3 M0** từ box RF-DETR, hay cần so M0 / M2 (cắt vuông 6 × cạnh dài) / RF-DETR-Seg / "model cho box, người vẽ mask" **trước** khi đo công người? Chấm mask thế nào khi không có mask người vẽ?
8. Tên: top-3 ảnh mẫu (oracle 0,80) hiện như thuộc tính để người chọn — cách hiển thị / đo nào cho biết gợi ý tên **giúp** hay **làm chậm** người?

**H4 — Dữ liệu, gold, model cho phần còn lại:**
9. **Kế thừa hay bắt đầu lại:** nguyên tắc F3 (kế thừa artefact khoá, ảnh đánh giá mới cho mỗi câu hỏi) có đúng không? Bước nào **bắt buộc** làm lại từ đầu?
10. **Nguyên liệu dataset** cần chuẩn bị (số ảnh, nguồn, vai trò) cho: micro-pilot (6) · M0 (30) · lô Stage 1 vòng 1 (đề xuất 40–60) · D5 gold `decision` (≥ 20–30 lành + có vết) · `gold_final` · test bàn giao 50 — **tất cả lấy từ `hold` 400 ảnh + `test` 226 ảnh / 83 đơn vị / 1 video**: phân bổ thế nào để không rò và đủ lực? Có nên xin khách thêm video trước?
11. **Gold:** D5 làm gold `decision` cho ô 16 (FID-007) — cỡ / cách chọn / cách vẽ (mù, một lớp hay nhiều lớp, có `unsure`) đề xuất? Cổng ô 16 giữ **box F1 @ IoU 0,3 có xét lớp** (FID-007, đặt trước khi biết box LineVue mảnh) hay chuyển sang **ghép tâm 1–1** (FID-018)?
12. `test` 226 ảnh / 83 đơn vị / **1 video** phải chia cho test bàn giao (QĐ 65, ~50 ảnh) **và** `gold_final` (QĐ 101): (a) 50 / 33 đơn vị · (b) 30 / 53 · (c) xin video mới — chọn gì?
13. **Model:** RF-DETR Small là đủ cho Phase 1, hay nên thử model khác (RF-DETR Medium / YOLO-OBB / RT-DETR) trong giới hạn GPU 6 GB và licence? Qwen chỉ còn vai trò tách dải cáp + EXP-061 benchmark — hợp lý?

**H5 — Lộ trình + rủi ro:**
14. Thứ tự D1 → D10 có điểm nào **thừa / thiếu / sai thứ tự**? Đặc biệt: micro-pilot chạy **trước** task 44 bằng bản thử có làm sai kết luận không?
15. Rủi ro lớn nhất cho deploy Phase 1A / 1B với **một người gán nhãn** và dữ liệu một khách? Cần chỉ số / cảnh báo nào trong pipeline để không "tự tin sai" (vd khi đổi video / mùa / ánh sáng)?

**Dạng trả lời mong muốn:** mỗi ý một dòng, đánh số theo H1–H15, ghi mức ưu tiên **P0** (chặn) / **P1** (nên) / **P2** (tuỳ chọn), kèm **cách kiểm** (đo gì, trên tập nào). Không cần nhắc lại phần đã có ở E / G.

## 2. Bảng đối chiếu (Claude điền khi có trả lời — mỗi ý một dòng)
### 2a. Pilot — [LVL-CONS-045/pilot.md](LVL-CONS-045/pilot.md) (chép nguyên văn từ `Andy_Note/Pilot.md`, sửa 2026-10-26 08:45:42, 5.242 B, sha256 `5af3410d99395ea3…` — khớp bản chép; Andy #1881)
Ghi chú chung: Pilot đánh số H1–H12 **riêng** (không theo H1–H15 của phiếu); các dấu `turn385search2` là trích dẫn nội bộ của Pilot, không phải nguồn mới — mọi số Pilot nêu đều lấy lại từ phiếu, **không có dữ liệu mới**.

| # | Ý Pilot | Claude kiểm (mức) | Nhận / chỉnh / không | Vào đâu |
|---|---|---|---|---|
| P-1 (H1) | RF-DETR tile = `PROVISIONAL_WINNER` hợp lý, chưa khoá chính thức; rủi ro lớn nhất = **video bias** (VALID 3 video), không phải thuật toán; trước khi khoá **GT3 + D5 phải cùng xu hướng** | đúng với phiếu D3 / RPT-032 §7 (V0: 1 video VALID chỉ 1 ảnh) | **nhận, chỉnh thứ tự:** GT3 một lần chấm ngay sau EXP-056 chính thức (CT-080 đề xuất 3); D5 chưa vẽ → **khoá nguồn cho micro-pilot / M0 dựa trên VALID + GT3**, D5 xác nhận trước ô 16 (D6) | EXP-056 §2 · lộ trình D1 / D6 |
| P-2 (H2) | luật lọc 0,8 bề rộng dải là **post-hoc** → đổi sang `box_area / cable_area` hoặc ràng buộc tỉ lệ cạnh | đúng là post-hoc (RPT-032 §6.6 ghi "chọn sau khi xem"). Nhưng luật đổi cũng sẽ được chọn sau khi xem cùng dữ liệu → không hết post-hoc; điều kiện "cạnh ngắn / bề rộng dải" vốn đã là tỉ lệ theo cáp (V1) | ~~chỉnh: + báo kèm `box_area / cable_area`~~ → **thay bằng G-2 (GPT)**: không thêm luật hậu nghiệm mới; khoá 0,8 + luôn chấm bản không lọc (V0: luật loại 14 TP / 3 FP) | EXP-056 config (CT-080) |
| P-3 (H3) | GPT chia đoạn: **giữ** cho khách cho phép cloud (R 0,24 → 0,38 là tín hiệu thật) | V0 khớp EXP-054 §4.1 | **nhận** — ghi vào kết luận EXP-054: giữ làm tuỳ chọn khách cloud + thử lại trong N4 có lọc FP | EXP-054 §5 |
| P-4 (H3) | Qwen gate / verifier / M2 / N2: **đóng (P0)** | V0 khớp EXP-054 §4.2 (lọc làm F1 0,56 → 0,36–0,43) | **nhận** (đã dừng theo luật §2.6) | EXP-054 §5 |
| P-5 (H3) | Kho sạch: **giữ** vì chưa tách được mold do model hay do kho | V0: EXP-055 kho sạch không đổi mold (0,13 → 0,13 / 0,15) + bước 0 S5 (không kho) cũng không thấy mold → V1: nguyên nhân ở **bản đồ**, không ở kho | **nhận phần "giữ"** (= QĐ 140: giữ cho khách chưa có nhãn); **không nhận lý do** — dữ liệu đã cho thấy kho không phải nguyên nhân | EXP-055 §5 |
| P-6 (H4) | Proposal **1 lớp** (R0-tile 0,49 ≈ R1-tile 0,52), tên do ảnh mẫu → kiến trúc đơn giản hơn | **V0 trái chiều một phần:** R1-tile hơn R0-tile ở **mold 0,57 vs 0,45** và **bền hơn khi bỏ box cả dải** (0,44 vs **0,37**, RPT-032 §6.6); R0 hơn ở long_scratch 0,68 vs 0,62; luật 2b R1 vs R0 = `INCONCLUSIVE` | **không nhận ngay** — giữ cả hai nhánh trong EXP-056 chính thức, chọn bằng luật 2b **sau khi đã áp luật lọc**; dùng R1 chỉ làm **vị trí** (tên RF-DETR bỏ — EXP-056 §4f) | EXP-056 chính thức |
| P-7 (H5) | EXP-057 đủ, **thêm ADD / EDIT / DELETE trên mỗi ảnh**, không chỉ thời gian | đúng — EXP-057 §2.2 mới có "vết người thêm · box xoá"; FID-018 §4 B có ACCEPT / EDIT / DELETE / ADD cho M0 | **nhận** | EXP-057 §2.2 |
| P-8 (H6) | SAM 3 **giữ M0**, không mở M2 trước Phase 1A (thước mask chưa độc lập) | khớp FID-018 §3.4.3 R7 ("chỉ khi M0 kém rõ", sau task 43) | **nhận** | EXP-057 (đã ghi) |
| P-9 (H7) | Tên: đo **"top-3 có được người chọn không"** trong CVAT, không chỉ accuracy | đúng — chưa có chỉ số này | **nhận** — thêm: % box người chọn tên ∈ top-3 / = top-1 / chọn ngoài danh sách | EXP-057 §2.1 B3 |
| P-10 (H8) | đồng ý nguyên tắc kế thừa artefact khoá + dữ liệu mới cho câu hỏi mới | — | **nhận** | — |
| P-11 (H9) | micro-pilot 6 ảnh đủ; **D5 ≥ 30 good + ≥ 30 anomaly, khác video** | CT-075 ghi ≥ 20–30 ảnh lành; `hold` 400 ảnh — **chưa đếm** ảnh khác video train / ảnh mẫu (V3) | **nhận có điều kiện** — đếm khả thi trên `hold` trước; Andy ~1,5–2 giờ vẽ mù (V3) | D6 |
| P-12 (H10) | D5 **blind-first, một lớp `defect`**; ô 16 LineVue đổi sang **ghép tâm 1–1** thay IoU 0,3 (vết 13 px) | **phát hiện mâu thuẫn:** FID-007 §3.5 cổng ô 16 = F1 **có xét lớp** → nếu D5 một lớp thì cổng FID-007 **không tính được** → phải sửa FID-007 cho LineVue (cổng một lớp, ghép tâm 1–1) | **nhận đề xuất, cần Andy duyệt sửa FID-007** (đổi quyết định đã APPROVED) | FID-007 / FID-019 Q1b / EXP-059 §2.5 |
| P-13 (H11) | `test`: (c) xin video mới; không được thì **30 / 53** hơn 50 / 33 | V0: 226 ảnh / 83 đơn vị / 1 video | **nhận làm đề xuất** — Andy chốt (30 lệch "~50 ảnh" slide 3) | EXP-060 §2.2 |
| P-14 (H12) | RF-DETR Small đủ cho Phase 1A | khớp (VRAM 4,6 GB / 6 GB) | **nhận** | — |
| P-15 | Rủi ro: P0 VALID nhỏ · P1 định nghĩa mold · P1 cùng tuyến cáp · P2 lớp hiếm ít ảnh mẫu | khớp RPT-032 §7 | **nhận** | CONS-045 §3 |
| P-16 | Kết luận: nâng RF-DETR tile thành nguồn chính ở mức PROVISIONAL; GPT / bản đồ chuyển vai bootstrap; ưu tiên **xác minh trên D5 / GT mới + micro-pilot**, không phải cải thiện model | khớp RPT-032 §8 + lộ trình D1–D3 | **nhận** | — |

### 2b. GPT — [LVL-CONS-045/gpt.md](LVL-CONS-045/gpt.md) (chép nguyên văn từ `Andy_Note/GPT.md`, sửa 2026-10-26 08:48:48, 22.471 B, sha256 `40dbc6466a4cc68b…` — khớp bản chép; Andy #1882)
Kết luận GPT: **GO có điều kiện** — RF-DETR cable-tile = nguồn nháp chính **PROVISIONAL**, chưa khoá pipeline final; HOLD tuyên bố Phase 1B / deploy. Mọi số GPT trích **khớp phiếu** (R 0,52 / P 0,60 / F1 0,56 · ΔR +0,23 · 0,44 / 0,50 · 0,24 → 0,38 · FP 0,8 → 3,3 · 5–8 % · 112 ảnh / 679 box · 6–13 phút) — không phát hiện số sai. **Claude kiểm thêm V0 (26/10, `chk_gpt45.py`):** (a) `hold` **424 ảnh / 15 video, chỉ 1 video (4 ảnh good) chưa dùng** ở train / VALID / GT3 · (b) VALID: **0 / 172** tâm vết ngoài khung cắt cáp (GT3 0 / 254 — FID-018 §3.4.7) · (c) luật lọc 0,8 trên R1-tile: bỏ 17 / 150 box, **TP 90 → 76** (14 / 17 box bị bỏ đang ghép được một vết).

| # | Ý GPT | Claude kiểm (mức) | Nhận / chỉnh / không | Vào đâu |
|---|---|---|---|---|
| G-1 (H1.1) | RF-DETR GO PROVISIONAL, chưa final; chạy **checkpoint cuối vs best** cùng manifest, báo TP / FP / FN cặp theo video, box rộng, R theo lớp / cỡ — **chẩn đoán, không chọn thêm** | `last.ckpt` có sẵn mỗi nhánh (V0, CA-062); `RFDetrBox` nạp `.ckpt` Lightning — **chưa kiểm** (V3) | **nhận** | EXP-056 (CT-080 đề xuất 3) |
| G-2 (H1.2) | Luật 0,8 = **giả thuyết hậu nghiệm**: khoá cho lần sau nhưng kiểm độc lập; **không** đổi sang luật diện tích / tỉ lệ (cũng hậu nghiệm); lưu raw proposals, báo TP / FP bị loại, R vết dài / mảnh, phút sửa box; mask / OBB cứu được box rộng thì không loại cứng | **V0 ủng hộ GPT:** luật loại 14 TP / 3 FP trên VALID → loại cứng có giá; trái ý Pilot P-2 | **nhận** (thay chỉnh P-2): khoá 0,8 cho EXP-056 chính thức **+ luôn chấm cả bản không lọc**; EXP-057 đo phút sửa box rộng | EXP-056 · EXP-057 |
| G-3 (H1.3) | GPT chia đoạn HOLD mặc định · Qwen verifier STOP · S4 / S5 HOLD cho LineVue, giữ cold start; chỉ mở lại với cơ chế mới + benchmark mới + tiêu chí TP tăng thêm @ K = 10 đăng ký trước | khớp EXP-054 / 055 (V0) | **nhận** | EXP-054 §5 · EXP-055 §5 |
| G-4 (H2.4) | Thứ tự: task 44 → bổ sung nhãn theo **phân loại lỗi** (lớp hiếm, mảnh, video / ánh sáng mới, bóng) → **đo nguyên nhân FN / FP** (ô bỏ sót, thiếu nhãn, box rộng, nhầm kết cấu, điểm thấp, NMS) → train cố định → mới thử ô / ensemble / backbone; dừng khi 2 vòng thêm dữ liệu không cải thiện; 24 → 45 ảnh không phải bão hoà | đã có R theo lớp / bề rộng / video (RPT-032 §6.3–6.4); **chưa có bảng nguyên nhân FN / FP** | **nhận** — thêm bước `failure` (CPU) vào EXP-056 chính thức | EXP-056 |
| G-5 (H2.5) | Giữ **cả R0 và R1** làm đối chứng sau task 44 (cùng ảnh / seed / luật), chọn R0 nếu R1 không lợi rõ; không dùng tên RF-DETR | khớp V0 (R1 mold 0,57 vs 0,45; bền hơn khi lọc 0,44 vs 0,37); trái Pilot P-6 | **nhận** | EXP-056 chính thức |
| G-6 (H3.6) | 6 ảnh chỉ là **feasibility**; gọi đúng là **matched comparison** (khác ảnh), đảo thứ tự A / B; M0: ngẫu nhiên, cân thứ tự, báo **chênh theo cặp, trung vị, phân phối**; đo bắt buộc: phút / ảnh đến khi lưu hoàn chỉnh · phút sửa box / mask-OBB / chọn tên · vết phải vẽ mới · tỉ lệ hoàn chỉnh + lỗi nặng sau duyệt · **tỉ lệ bỏ nháp chuyển vẽ tay** | EXP-057 §2.2 ghi "thăm dò", chưa có "bỏ nháp" và phút theo thao tác; FID-018 §4 B (Andy #1698) chỉ ghi phút **theo task** | **nhận phần lớn; chỉnh:** phút theo thao tác chỉ khi CVAT ghi được tự động (không bắt Andy bấm giờ từng bước — #1698) | EXP-057 · EXP-058 |
| G-7 (H3.7) | Giữ SAM 3 M0 chạy thử; **không** coi mask / OBB đạt vì API trả kết quả; có reference / audit có quy tắc thì mới báo IoU / Dice / width / OBB angle; không có → chỉ báo completion + thời gian sửa | EXP-057 phần B = Andy đánh dấu đạt / không (audit có quy tắc như task 43) — **không** có mask người vẽ | **nhận** — ghi rõ EXP-057 **không công bố độ chính xác segmentation**; reference mask chỉ cho một mẫu nhỏ nếu Andy đồng ý thêm công | EXP-057 §2.4 |
| G-8 (H3.8) | Top-3 phải chứng minh **giúp người**: EXP-052 CV theo video; EXP-057 so **UI có top-3 vs UI chọn lớp thường**, ghi top-1 / top-3 trên box máy, none-of-above, số lần đổi tên, giây chọn tên | đúng; 6 ảnh không đủ lực cho thêm một nhánh UI (V1) | **nhận đo; chỉnh thiết kế:** so UI top-3 vs thường đưa vào **M0 (EXP-058)**, EXP-057 chỉ đo top-1 / top-3 / none-of-above trên box máy | EXP-052 · 057 · 058 |
| G-9 (H4.9) | Kế thừa đúng, nhưng kế thừa **cả provenance**: manifest sha, video / đơn vị, ontology, config, checkpoint, normal bank, anchors, lịch sử chọn checkpoint; không tái dùng cache không truy vết được | đã có: manifest VALID sha · `run_exp` RUN_INFO · `prompt_hash` / `config_hash` · kho B0′ có kiểm (QĐ 145); **thiếu**: sha model RF-DETR + lịch sử chọn checkpoint trong một tệp | **nhận** — thêm `provenance.json` mỗi artefact khoá | FID-019 · EXP-056 |
| G-10 (H4.10) | **Không tiêu hết `hold`, xin video mới**; phân bổ tạm micro-pilot 6 · M0 30 · Stage 1 40–60 · D5 30–50 · reserve; chia theo video / đơn vị, không phá split | **V0 nặng hơn GPT nghĩ:** `hold` chỉ còn **1 video (4 ảnh) chưa dùng** → mọi tập "khác video" (D5, gold_final mới) **không làm được** bằng `hold`; các tập công người (micro-pilot, M0, Stage 1) dùng `hold` **chung video với train** được (không phải gold) | **nhận + nâng P0:** xin khách **video mới** (CT-057) là điều kiện cho D5 / gold_final độc lập; tạm thời D5 chỉ "khác ảnh, chung video" → ghi giới hạn | lộ trình D6 · EXP-059 §2.4 |
| G-11 (H4.11) | D5 30–50 ảnh, lành + lỗi, mù, cho `unsure`; **giữ IoU 0,3 có xét lớp làm cổng Stage 2 (FID-007)**, ghép tâm 1–1 chỉ chẩn đoán; muốn đổi phải quyết **trước** khi đọc D5, có lý do | đúng về thủ tục (không đổi cổng hậu nghiệm); **trái ý Pilot P-12** (D5 một lớp + ghép tâm) → nếu giữ FID-007 thì **D5 phải vẽ có lớp** | **nhận** — mặc định giữ FID-007; nếu Andy muốn đổi cổng → QĐ **trước** khi vẽ D5; D5 vẽ **có lớp** | EXP-059 §2.5 · FID-019 Q1b |
| G-12 (H4.12) | `test` một video: **(c) xin video mới**; không có → bàn giao ~50 ảnh ghi rõ **"single-video acceptance"**, không chung đơn vị với gold_final | V0: 226 ảnh / 83 đơn vị / 1 video | **nhận** | EXP-060 §2.2 |
| G-13 (H4.13) | RF-DETR Small đủ; Qwen giữ tách dải cáp + benchmark; **đo chất lượng tách dải cáp riêng** (vết mất do crop, theo video); model khác chỉ khi có failure mode + kiểm VRAM / licence | V0: 0 / 172 VALID + 0 / 254 GT3 vết ngoài khung cáp → crop **chưa** làm mất vết trên hai tập này; chưa đo theo video khác | **nhận** — thêm "vết ngoài khung cáp" vào bảng nguyên nhân G-4 cho mọi tập mới | EXP-056 · EXP-057 |
| G-14 (H5.14) | Thứ tự: ngay — micro-pilot bằng model hiện có (**không sai**, ghi là bản thử); song song task 44 + D1 + EXP-052; sau khoá D1 / D2 → EXP-057 chính thức → M0; trước Stage 2 → D5 + FID-019 → EXP-059; sau cùng EXP-061 + SRS + EXP-060 | khớp lộ trình D1–D10, khác: EXP-057 tách hai lần (bản thử / chính thức), EXP-061 sau khoá pipeline | **nhận** | pipeline_map D3 / D8 |
| G-15 (H5.15) | Rủi ro lớn nhất: **automation bias** — người tin máy bỏ sót vết / chọn tên đầu top-3; pipeline hiển thị confidence chưa hiệu chỉnh, `needs_review`, số vết người thêm, tỉ lệ đổi lớp, tỉ lệ vẽ lại mask, thời gian, phân bố lớp theo video, tỉ lệ crop sai; lệch baseline khi đổi video → cảnh báo / **manual-first** | chưa có trong FID-019 | **nhận** — thêm mục "giám sát + manual-first" vào FID-019 | FID-019 |
| G-16 (II.1) | **Bảng phễu bắt buộc** trên **cùng tập ảnh, cùng proposal**: vết → R@10 → mask / OBB đạt → tên top-1 / top-3 → hoàn chỉnh sau CVAT (thời gian + chất lượng); không nhân tỉ lệ đo trên tập khác nhau | đúng — EXP-053 fig 5 là phễu trên GT3; EXP-057 chưa ghi phễu | **nhận** — bảng chính của EXP-057 | EXP-057 §2.1 |
| G-17 (II.2) | EXP-052: CV nhóm theo video **và defect identity**; báo macro top-1, top-3 theo lớp, **calibration**, none-of-above, nhầm mold–deposit–discoloration, thời gian chọn tên; GT3 không phải bằng chứng độc lập | EXP-052 v0.3 có CV bỏ-một-video; thiếu calibration / none-of-above / defect identity (không có định danh vết vật lý — V0) | **nhận** (defect identity: ghi giới hạn) | EXP-052 §2 |
| G-18 (II.3) | Phase 1A và 1B **hai trạng thái riêng**, không gộp DEPLOY_READY | khớp QĐ 73 | **nhận** — EXP-060 báo hai dòng | EXP-060 §2.3 |
| G-19 (III) | Bảng quyết định: RF-DETR GO provisional · task 44 GO · DINOv2 top-3 GO pilot · SAM 3 M0 GO pilot · GPT HOLD · Qwen verifier STOP · S4 / S5 HOLD · micro-pilot GO ngay · M0 GO sau khoá · Stage 2 GO có điều kiện (D5 + FID-007) · Phase 1B / deploy HOLD | — | **nhận** (là đề xuất cho Andy quyết) | CONS-045 §3 |

### 2c. Grok — [LVL-CONS-045/grok.md](LVL-CONS-045/grok.md) (chép nguyên văn từ `Andy_Note/GROK.md`, sửa 2026-10-26 09:16:28, 5.821 B, sha256 `8d9b4e01ee6770ae…` — khớp bản chép; Andy #1887 — trả lời **sau** khi v1.0 chốt)
**Hiểu bối cảnh:** **có** — đánh số đúng H1–H15 của phiếu, trích đúng số (0,52 / 0,60 · 45 ảnh · ΔR +0,23 · 11–15 % box cả dải · 0,49 vs 0,52 · hold 400 · test 226 / 1 video), trả lời đủ cả câu Pilot bỏ sót (H2 thứ tự cải thiện · H5 micro-pilot trước task 44 · cảnh báo drift). **Chất lượng:** cụ thể (nhiều ngưỡng số) nhưng **5 chỗ trái luật đo đã khoá hoặc trái dữ liệu V0** (G-K2, K4, K5, K8, K10 dưới).

| # | Ý Grok | Claude kiểm (mức) | Nhận / chỉnh / không | Vào đâu |
|---|---|---|---|---|
| K1 (H1) | Chưa đủ căn cứ khoá; rủi ro VALID nhỏ + checkpoint best + cùng tuyến + box cả dải; bản chính thức ~90 ảnh, checkpoint cuối ghi trước, **GT3 một lần** | khớp RPT-032 §7 / GPT G-1 | **nhận** | EXP-056 chính thức |
| K2 (H1) | Đổi luật lọc sang **luật diện tích / tỉ lệ mới** (vd area ≤ 0,6 ô, max_side ≤ 0,7 bề rộng) dựa phân vị box người, **kiểm trên VALID đã lưu** rồi giữ nếu R không giảm | luật mới cũng chọn sau khi xem dữ liệu **và** chọn tiếp trên VALID (GPT H1.2); V0 luật hiện tại bỏ 14 TP | **không nhận** (như Pilot P-2) — theo G-2 | §4 |
| K3 (H1) | Đọc kết quả âm đúng; đóng Qwen verifier + GPT nguồn chính; bản đồ cho khách chưa nhãn | khớp V0 | **nhận** | EXP-054 / 055 §5 |
| K4 (H2) | Thứ tự: thêm nhãn Stage 1 **trên `hold` chưa dùng** → hard negative + lớp hiếm / vết ≤ 13 px → cỡ ô; **mỗi bước chấm trên GT3**, dừng khi R@10 ≥ 0,55 hoặc ΔR < +0,03 sau 2 vòng | (1) `hold` chưa dùng = **1 video / 4 ảnh** (V0) → lô Stage 1 phải lấy **train_fit chưa vẽ 1.223 ảnh** · (2) chấm GT3 **mỗi bước** biến GT3 thành tập chọn — trái ba mức thước (QĐ 142) | **chỉnh:** giữ thứ tự (≈ GPT G-4); nguồn nhãn = train_fit; mỗi bước chọn trên VALID, GT3 chỉ một lần cho cấu hình khoá | EXP-056 · EXP-059 |
| K5 (H2) | **1 lớp** (R0) cho nháp; chọn 1 lớp nếu ΔR ≤ 0,03 và FP thấp hơn **trên GT3** | V0 R1 mold 0,57 vs 0,45, bền khi lọc 0,44 vs 0,37; chọn trên GT3 = sai thước | **không nhận** cách chọn; giữ G-5 (R0 + R1, luật 2b trên VALID) | §4 |
| K6 (H3) | B + C chưa đủ: thiếu phút trung vị có KTC, tỉ lệ vết sót người thêm, audit mask / OBB ≥ 10 ảnh | đúng về chỉ số; KTC từ 3 cặp vô nghĩa (V1) | **nhận chỉ số**; KTC chỉ ở M0 | EXP-057 / 058 |
| K7 (H3) | Quyết ô 5 A từ micro-pilot: **sửa ≤ 70 % thời gian vẽ tay và sót ≤ 15 % → PILOT_WITH_DRAFTS** | trái FID-018 §4 A (ô 5 A quyết theo P / R kỹ thuật; micro-pilot = thăm dò, 6 ảnh không đủ lực — GPT H3.6) | **không nhận làm cổng ô 5 A**; ngưỡng "≤ 70 %" ghi làm **đề xuất số** cho "nhanh hơn rõ" của M0 (EXP-058 đề xuất 0,8 — Andy chốt) | EXP-058 §2 |
| K8 (H3) | SAM 3 M0 giữ; chấm mask tạm bằng **overlap với box người** hoặc người chấm đạt / không 20 box; < 80 % đạt → thử M2 | overlap mask–box không đo đúng hình mask (box mảnh chứa nền) → proxy yếu; người chấm đạt / không = phần B EXP-057 | **nhận phần người chấm + ngưỡng thử M2 (đề xuất)**; không nhận proxy box | EXP-057 §2.4 |
| K9 (H3) | Top-3 + ảnh mẫu cạnh box; đo giây chọn tên + tỉ lệ giữ / đổi; **chia 2 nhóm có / không top-3 trong 6 ảnh** | đo đúng (≈ GPT G-8); 2 nhóm trên 6 ảnh không đủ lực | **nhận đo; so UI ở M0** | EXP-057 / 058 |
| K10 (H4) | Phân bổ: micro-pilot / M0 / Stage 1 50 / D5 30 từ `hold`; **gold_final 40 + bàn giao 50 chia ngẫu nhiên theo ảnh từ `test`** ("random 50 / 176") | (1) D5 "khác video" từ `hold` **không làm được** (V0) · (2) chia `test` theo **ảnh** → cùng đơn vị vật lý ở hai tập (83 đơn vị) — trái GPT G-12 / FID-009 | **không nhận chia theo ảnh**; nếu không có video mới: chia **theo đơn vị** | EXP-060 §2.2 |
| K11 (H4) | D5 25–30 ảnh (½ lành), vẽ mù, **nhiều lớp + unsure**; **giữ cổng FID-007** (IoU 0,3 có lớp), chỉ đổi nếu D5 cho thấy quá khắt; vẽ D5 trước train Stage 2 | khớp GPT G-11 (trừ "đổi sau khi xem D5" = hậu nghiệm) | **nhận**, trừ phần đổi sau khi xem | EXP-059 §2.4–2.5 |
| K12 (H4) | `test`: (c) video mới; không thì 50 bàn giao / ~33 đơn vị gold_final | khác Pilot (30 / 53); hợp lệ nếu chia theo đơn vị | **nhận làm phương án** — Andy chốt | EXP-060 §2.2 |
| K13 (H4) | RF-DETR Small đủ; Medium chỉ khi R@10 < 0,50 sau ~90 ảnh; benchmark 1 epoch, dừng nếu > 5 GB hoặc > 20 phút | ngưỡng cụ thể, hợp lý (V3) | **nhận** | EXP-056 §6 |
| K14 (H5) | Micro-pilot **trước** task 44 có rủi ro sai (model yếu → thiên PILOT_MANUAL) → làm D1 trước; nếu bản thử ra xấu vẫn chạy lại sau D1 | GPT ngược lại (chạy sớm, ghi bản thử); vế sau của Grok (chạy lại sau D1) chính là cách dung hoà | **chỉnh:** chạy sớm (feasibility, ghi rõ bản thử) **+ bắt buộc chạy lại sau D1** — không kết luận âm từ bản thử | EXP-057 §2.2 |
| K15 (H5) | Rủi ro = automation bias + drift; cảnh báo: % box người thêm / sửa mỗi lô · R proxy trên 5 ảnh `hold` mỗi 50 nhãn · FP bóng > 1,5 × trung vị; dừng Stage 2 nếu % thêm > 40 % hoặc R proxy giảm ≥ 0,10 | cụ thể hơn GPT G-15; "R proxy" cần người vẽ 5 ảnh / 50 nhãn (tốn công) | **nhận** (ngưỡng = đề xuất, Andy chốt) | FID-019 |

**So ba AI:** Grok **đồng ý GPT** ở cổng Stage 2 (giữ FID-007, D5 nhiều lớp) · **giống Pilot** ở luật lọc mới + 1 lớp (cả hai không nhận) · **riêng Grok:** ngưỡng cụ thể cho cảnh báo drift / Medium / thử M2 (nhận làm đề xuất) · lỗi riêng: chấm GT3 lặp lại, chia `test` theo ảnh, quyết ô 5 từ 6 ảnh.

**So Pilot (2a):** GPT và Pilot **trái nhau 3 điểm** — luật lọc (Pilot đổi sang diện tích; GPT giữ 0,8 + kiểm độc lập — V0 ủng hộ GPT) · 1 lớp vs giữ cả hai (V0 ủng hộ GPT) · cổng Stage 2 (Pilot ghép tâm + D5 một lớp; GPT giữ FID-007, đổi phải quyết trước) → Claude theo **GPT** ở cả ba; đổi cổng = Andy quyết.

**Pilot không trả lời:** H4 phiếu (thứ tự cải thiện RF-DETR sau task 44) · H13 (vai trò Qwen) · H14 (micro-pilot chạy trước task 44 bằng bản thử có sai không) · H15 (cảnh báo drift khi đổi video / mùa) — chờ GPT / Grok.

## 3. Kết luận + việc (Pilot + GPT; Grok trả lời sau khi chốt v1.0 → §2c, **không đổi phương án**: Grok khớp GPT ở cổng Stage 2, các ý khác GPT đều trái luật đo đã khoá / dữ liệu V0; nhận thêm ngưỡng đề xuất cho cảnh báo drift, Medium, thử M2, và luật "chạy lại micro-pilot sau D1")

### 3.0 PHƯƠNG ÁN TỐT NHẤT (chốt — đề xuất cho Andy duyệt)
**Trạng thái:** RF-DETR ô dải cáp = **nguồn nháp chính `PROVISIONAL_WINNER`** (không DEPLOY_READY) · Phase 1A **GO** · Phase 1B / deploy **HOLD** tới khi có đo công người + dữ liệu độc lập (GPT III; Pilot đồng ý).

**Kiến trúc (khoá cho mọi EXP tiếp — GPT IV.7):**
```
ảnh → Qwen → SAM 3: CHỈ tách dải cáp (V0: 0 / 172 VALID + 0 / 254 GT3 vết ngoài khung)
    → RF-DETR Small ô 512 px gốc dọc dải, top 10 / ảnh — R0 (1 lớp) VÀ R1 (6 lớp) giữ song song tới khi luật 2b phân định
       luật lọc box cả dải 0,8 = GIẢ THUYẾT: khoá + luôn chấm bản không lọc (V0: luật bỏ 14 TP / 3 FP)
    → SAM 3 M0 → mask → OBB (không công bố độ chính xác segmentation khi chưa có reference)
    → DINOv2 + logistic ảnh mẫu → top-3 gợi ý (tên RF-DETR không dùng)
    → CVAT: người quyết mọi box / mask / tên
GPT · bản đồ S4 / S5 · Qwen verifier: KHÔNG chạy mặc định (GPT chia đoạn giữ cho khách cho phép cloud; bản đồ giữ cho cold start chưa nhãn)
```

**Thứ tự làm (GPT H5.14, khớp lộ trình D1–D10):**
1. **Ngay:** Andy duyệt CT-080 → Claude chấm checkpoint cuối vs best (chẩn đoán) + bản lọc / không lọc · **micro-pilot EXP-057 bằng bản thử** (feasibility, không kết luận 1B) · **xin khách video mới** (CT-057 — điều kiện D5 / gold_final / test độc lập).
2. **Song song:** task 44 → EXP-056 chính thức (R0 + R1, bảng nguyên nhân FN / FP, `provenance.json`) · EXP-052 (CV theo video, calibration, none-of-above).
3. **Sau khoá D1 / D2:** EXP-057 chính thức — **bảng phễu cùng tập** (vết → box → mask / OBB đạt → tên → hoàn chỉnh sau CVAT) → ô 5 A → EXP-058 M0 30 ảnh (so UI top-3 vs thường; chênh theo cặp + trung vị; tỉ lệ bỏ nháp).
4. **Trước Stage 2 keep / reject:** D5 vẽ mù **có lớp** (giữ cổng FID-007 — đổi phải QĐ trước) + FID-019 (thêm giám sát automation bias, manual-first khi lệch video) → EXP-059.
5. **Cuối:** EXP-061 Qwen (không chặn) → cập nhật SRS → EXP-060 bàn giao, báo **hai trạng thái 1A / 1B**, ghi "single-video acceptance" nếu không có video mới.

**Dữ liệu (V0, không có video mới — #1883 / LINEVUE_DATA_REPORT 26/10):** train = train_fit vẽ hết (45 + 53) · lô Stage 1 = **train_fit chưa vẽ 1.223 ảnh** · micro-pilot / M0 / D5 = `hold` ngoài 3 video VALID (302 ảnh), không chồng · bàn giao = `test` · `good` / `anomaly` khách chỉ phân tầng.

**Andy cần quyết (3):** (a) xin video mới · (b) cổng Stage 2: giữ FID-007 (khuyến nghị) hay đổi ghép tâm 1–1 trước khi vẽ D5 · (c) duyệt CT-080 + README EXP-052 v0.3 / 057 / 058 / 059 / 060 / 061 + FID-019 (kèm sửa theo §3.1).

### 3.1 Việc chi tiết
- **Đồng thuận:** RF-DETR ô dải cáp = nguồn nháp chính **PROVISIONAL** (không DEPLOY_READY) · Qwen verifier STOP · GPT / bản đồ không chạy mặc định · SAM 3 M0 giữ · micro-pilot chạy **ngay** bằng bản thử (ghi là feasibility) · Phase 1A / 1B báo riêng · xin **video mới**.
- **Theo GPT (V0 ủng hộ) ở 3 điểm Pilot khác:** giữ luật lọc 0,8 + kiểm độc lập · giữ R0 và R1 · giữ cổng FID-007 (đổi phải quyết trước khi vẽ D5).
- **Phát hiện khi kiểm (V0):** `hold` chỉ còn 1 video chưa dùng → **D5 / gold_final độc lập theo video cần video mới của khách** (CT-057) — điều kiện P0 của lộ trình D6 / D7.
- **Việc (chờ Andy duyệt từng mục, rồi Claude sửa README / FID):** (1) EXP-056 chính thức: chấm cả bản lọc / không lọc, best vs cuối (chẩn đoán), bảng nguyên nhân FN / FP, `provenance.json` · (2) EXP-052: + calibration, none-of-above, nhầm mold–deposit–discoloration · (3) EXP-057: bảng phễu cùng tập, tỉ lệ bỏ nháp, không công bố độ chính xác segmentation, top-1 / top-3 / none-of-above trên box máy · (4) EXP-058: so UI top-3 vs thường, báo chênh theo cặp + trung vị · (5) FID-019: giám sát automation bias + manual-first khi lệch video · (6) EXP-060: hai trạng thái 1A / 1B, "single-video acceptance" · (7) **xin khách video mới**.
- **Cần Andy quyết:** giữ cổng Stage 2 FID-007 (IoU 0,3 có lớp → D5 vẽ có lớp) **hay** đổi sang ghép tâm 1–1 (QĐ trước khi vẽ D5) · cách chia `test` khi không có video mới.

## 4. Không nhận — vì sao
| Ý | Nguồn | Vì sao |
|---|---|---|
| Đổi luật lọc sang `box_area / cable_area` / tỉ lệ cạnh | Pilot P-2 | cũng là luật chọn sau khi xem dữ liệu (GPT H1.2); V0 luật hiện tại đã bỏ 14 TP → cần kiểm độc lập, không thay luật |
| Proposal chỉ 1 lớp ngay | Pilot P-6 | V0: R1 mold 0,57 vs R0 0,45 · bền khi lọc 0,44 vs 0,37 → giữ cả hai tới khi luật 2b phân định (GPT H2.5) |
| D5 một lớp + cổng Stage 2 ghép tâm 1–1 (đổi ngay) | Pilot P-12 | đổi cổng đã APPROVED sau khi xem dữ liệu = hậu nghiệm (GPT H4.11); chỉ đổi bằng QĐ trước khi vẽ D5 |
| Lý do giữ kho sạch "chưa biết mold do kho hay model" | Pilot P-5 | V0 EXP-055: kho sạch không đổi mold; S5 không kho cũng không thấy → nguyên nhân ở bản đồ (vẫn giữ kho cho cold start — QĐ 140) |
| Đo phút theo từng thao tác do người bấm | GPT H3.6 (một phần) | Andy #1698 chỉ ghi phút theo task; đo theo thao tác chỉ khi CVAT tự ghi |
| So UI top-3 vs thường trong micro-pilot 6 ảnh | GPT H3.8 (một phần) | 6 ảnh không đủ lực cho thêm nhánh → chuyển sang M0 30 ảnh |

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-26 | §2c Grok 15 ý (Andy #1887): hiểu bối cảnh đủ; nhận 6 · chỉnh 4 · không nhận 5 (luật lọc mới, chọn 1 lớp trên GT3, cổng ô 5 từ 6 ảnh, proxy mask bằng box, chia `test` theo ảnh) · phương án §3.0 giữ nguyên |
| v1.0 | 2026-10-26 | **DONE** (Andy #1885 "hoàn tất tư vấn này báo cáo phương án tốt nhất"): §2a Pilot 16 ý · §2b GPT 19 ý (số khớp phiếu; kiểm thêm V0 hold theo video · vết ngoài khung cáp · TP mất khi lọc) · §3.0 phương án tốt nhất (kiến trúc + thứ tự + dữ liệu + 3 quyết định Andy) · §4 không nhận 6 ý · Grok không trả lời (GROK.md 0 byte) · đính chính hold (CA-064) |
| v0.1 | 2026-10-26 | Phiếu hỏi (Andy #1879 "viết consultation quan trọng này … rất chi tiết theo tiêu chuẩn consultation"): A đề bài · B ràng buộc · C dữ liệu · D kết quả EXP-053–056 (V0) · E quyết định · F quy trình + lộ trình D1–D10 + nguyên tắc kế thừa · G CONS cũ · H 15 câu |
