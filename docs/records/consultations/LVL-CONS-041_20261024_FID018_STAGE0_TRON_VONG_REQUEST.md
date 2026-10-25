# LVL-CONS-041 — Phản biện FID-018: Stage 0 trọn vòng theo slide James cho dự án khách (Class Card 3 tầng · alias · anchors · cổng ô 5)
ID: LVL-CONS-041 | Version: v0.2 | Status: DRAFT | Date: 2026-10-24
Liên quan: [LVL-FID-018](../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) v0.1 · [LVL-EXP-053](../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) v0.1 · SRS-CS-001…010 · OPN-04 / OPN-09 · QĐ 113–119 · [RPT-028](../reports/LVL-RPT-028_20261024_DANH_GIA_TONG_HOP_GPT_SAM3_VA_CAI_TIEN/README.md) §9 · CONS cũ cùng chủ đề đã đọc mục 4 (C6): CONS-031 · 033 · 034 · 039 · 040
Nguồn được hỏi: GPT · Grok · Pilot (Copilot) — Andy dán trả lời vào `docs/records/Andy_Note/` → Claude chép nguyên văn vào `LVL-CONS-041/` (không sửa)

## 1. Câu hỏi (dán nguyên phần này cho AI)
> Bạn không đọc được kho mã của chúng tôi — mọi thông tin cần thiết ở dưới. Số có mã EXP / QĐ để chúng tôi truy lại; bạn không cần mở.

### A. Dự án và đề bài gốc
- **Mục tiêu:** công cụ gán nhãn ảnh lỗi **có AI hỗ trợ**, cho nhiều khách công nghiệp; mỗi khách một dự án, **dữ liệu khách không bao giờ gộp**. Đầu ra annotation: **box + mask + OBB + tên lỗi**.
- **Đề bài = 3 slide của trưởng dự án (James), là GỢI Ý hướng, hiệu suất chưa ai biết — chúng tôi tự đo, tự đề xuất:**
  - Slide 1 *Cold start* (chạy **một lần / lớp / dự án**): ① *Define class — Type, anchors, prompts* → ② *Build gold set — people label a small set; it is never trained on* → ③ *VLM finds items — boxes or points; Qwen local; GPT only if data is public* → ④ *SAM 3 makes masks — box prompt → mask → OBB* → ⑤ *Good enough? — score the drafts on the gold set* → YES: Stage 1 người kiểm + sửa nháp · NO: Stage 1 người gán từ đầu trong CVAT. *"Gold set scores every model, now and later."*
  - Slide 2 *Labeling loop in two stages*: Stage 1 (lô ảnh → VLM → SAM 3 → người sửa CVAT → "đủ nhãn để train? e.g. [ ] images") → Stage 2 (train model pre-label v1 trên mọi nhãn đã duyệt → model nháp box + mask → người sửa → "retrain due? N new labels" → "kept if better on the gold set").
  - Slide 3 *Phase 1*: (1) thử GPT trên ~50 ảnh LineVue · (2) đánh giá VLM mở họ Qwen chạy tại chỗ, so độ chính xác bounding box với model độc quyền · (3) dựng pipeline một người dùng + vòng gán nhãn lõi.
- **Slide không ghi:** ngưỡng "good enough", số "[ ] images", nghĩa chính xác "type / anchors / prompts" (chúng tôi hiểu: type = box / point, anchors = ảnh mẫu, prompts = câu mô tả).

### B. Ràng buộc
- **Một người** (chủ dự án, không phải chuyên gia lỗi cáp) vừa gán nhãn vừa duyệt; công người là chi phí chính.
- Máy tại chỗ: 1 GPU ~8 GB; model tại chỗ: Qwen3-VL-4B (NF4) ~3 s / ảnh, SAM 3 ~0,4 s / ảnh, DINOv2-small, PatchCore, AnomalyCLIP, RF-DETR Small. GPT (API) chỉ được dùng vì khách LineVue cho phép gửi ảnh ra ngoài — **khách khác có thể không cho** → nhánh tại chỗ phải dùng được.
- Licence: checkpoint AnomalyCLIP / RF-DETR / Mask2Former mới dùng nội bộ; dataset Hydro (CC BY-NC-SA) chỉ làm tham chiếu nội bộ, **không** dùng ảnh / prototype Hydro trong sản phẩm cho khách.
- Quy tắc nội bộ: gold không bao giờ train / làm ảnh mẫu; cấu hình khoá trước khi chấm thước độc lập; không dò tham số trên thước.

### C. Dữ liệu khách LineVue
- **2.241 ảnh** (1920 × 1080) → bộ sạch 2.230 (bỏ 11 trùng); 13 lượt kiểm tra + 4 video cũ. **Cáp điện trên không đã lắp trên trụ, theo dõi lão hoá theo thời gian sử dụng** (khác Hydro: cáp trong nhà máy / phòng thử).
- Khách chỉ chia thư mục `anomaly` / `good` **theo mốc thời gian video, có khung đệm** → **không đáng tin**: trên ảnh người đã xét, thư mục "good": **77 có vết / 12 lành** · "anomaly": 47 có vết / 2 lành.
- Phép chia (theo nhóm / lượt, không theo thư mục): train_fit 1.283 · train_dev 246 (đã bị các model chạy nhiều lần → không sạch) · **gold_dev 50** · hold 400 · **GT3 24** · test khoá 226 (một lượt quay riêng) · loại 1.
- **Người mới xét 140 / 2.230 ảnh (6 %):**

| Bộ | Vai trò | Ảnh | Cách làm | Ghi chú |
|---|---|---|---|---|
| **GT3** | thước độc lập | 24 (22 có vết · 2 lành) · 132 box | **vẽ mù**, vẽ hết, một người | thước chính; tên lớp chưa ai kiểm |
| gold_dev 50 (GT1 → GT2) | thước dev | 50 · 247 vết | người **xác minh đề xuất** của GPT / bản đồ (186 / 188 box gốc từ đề xuất) + audit mù thêm 59 vết | lạc quan, không độc lập |
| task 39 | train | 47 xét / 141 (38 có vết · 8 lành) · 164 box | vẽ mù ảnh thư mục "good" | ban đầu để làm kho ảnh lành, nay làm nhãn train / ảnh mẫu |
| s1b002 | train | 20 (16 · 4) · 57 nhãn | người sửa nháp Qwen + checklist từng lớp | nháp Qwen: xoá 76 · giữ 18 · thêm 24 → chậm hơn vẽ tay |

- **Ảnh lành đã xác nhận dùng được để học: 12.** Kho "ảnh bình thường" cho PatchCore hiện là 526 ảnh thư mục "good" chưa xác nhận (mẫu kiểm: ~82 % có vết); làm sạch tự động (lọc ngoại lai, bỏ patch giống vết) **không đạt**.
- **Phân bố lỗi (box người):** crushed + long scratch ~75 % · deposit 6–15 % · spaced strand 2–4 % · bent / broken / welded ≈ 0 · Hydro ngược lại (spaced 35 %, bent / broken / welded 26 %). Bóng râm / bóng cây trên cáp **rất nhiều**. Ố màu, oxy hoá, bong sơn, vết sơn, keo dính có xuất hiện.

### D. Đã thử và kết quả (V0 = đã đo)

| Hạng mục | Kết quả |
|---|---|
| GPT hỏi mở, box, cắt dải cáp phóng ×2 → SAM 3 | box F1 **0,44** (P 0,77 · R 0,31) trên gold_dev 50 (lạc quan) · Hydro 20 khung: F1 0,69, mask SAM 3 mIoU 0,425 ≈ trần 0,483 · **chưa chấm GT3** |
| Qwen3-VL-4B tự tìm (13 cấu hình) | F1 0,01–0,19; báo lỗi gần mọi ảnh tốt |
| Point vs box | box tốt hơn rõ (SAM 3 từ box 0,420 > từ point 0,271; GPT point 0,32 vs box 0,69) → **bỏ point** |
| Hỏi 1 lớp / lượt (đúng chữ "once per class") | GPT nói "có" ở **50 %** lượt lớp vắng; 1 vùng bị gán 2–7 lớp; thêm định nghĩa lớp **không** sửa được |
| GPT tự đặt tên (75 box) | **22 tên khác nhau**; "gouge" (34 box) chia crushed 17 / long scratch 10 · "abrasion" rải 6 lớp · "scratch" ~70 % là long scratch; tên giống nhau trên ảnh lỗi và ảnh tốt |
| Qwen few-shot (1 dương + 1 âm trong prompt) | không cải thiện xếp hạng (INCONCLUSIVE) |
| Bản đồ bất thường (DINOv2 / PatchCore / AnomalyCLIP trên ô cáp) | cấp ảnh AUROC 0,845; box trên gold_dev F1 ~0,30 |
| Bản đồ S4 + S5 + Qwen xác minh — **GT3 độc lập** | đúng chỗ **P 0,54–0,76**, tìm ra **R 0,21–0,28** (ghép tâm); IoU 0,3 F1 0,06–0,10 vì box người rất mảnh (cạnh ngắn ~22 px) |
| Gọi tên bằng ảnh mẫu DINOv2 kNN — **chỉ Hydro** (vùng đúng) | top-1 0,53 / top-3 0,82 (5 mẫu / lớp) · 0,70 / 0,90 (mọi mẫu) · **LineVue chưa thử** |
| RF-DETR pilot (41 ảnh nhãn, 1 lớp) | GT3: P 0,84 · R 0,09 — quá ít nhãn |
| Stage 2 trên Hydro (nhãn chuyên gia) | RF-DETR 7 lớp F1 0,64–0,66; đạt 0,9 × tốt nhất ở ~1.600 khung |
| Bóng râm | Qwen nhầm bóng = deposit; bản đồ báo bóng là bất thường (2–3 / 12 vùng điểm cao) |
| Pipeline | chạy thông về code (20 bước); **chưa** chạy trọn vòng 2 stage với người thật trên LineVue |

### E. Quyết định đã có (không cần bàn lại trừ khi thấy sai rõ)
- QĐ 113: nguồn tại chỗ mặc định = bản đồ PatchCore + AnomalyCLIP, top 3–5.
- QĐ 116: kế hoạch gọi tên 5 nhánh (so ảnh · ảnh mẫu trong prompt VLM · logistic · RF-DETR nhiều lớp) — thí nghiệm riêng.
- **QĐ 117:** "Good enough" **không có ngưỡng F1** — nghĩa là "nháp có tiết kiệm công người không".
- **QĐ 118:** mỗi ảnh người đã xét **một mục đích** (nhãn train + ảnh mẫu / ảnh âm / hiệu chỉnh / thước) — ảnh thước không bao giờ train hay làm ảnh mẫu.
- **QĐ 119:** lớp LineVue = crushed · long scratch · spaced strand · deposit (gồm vết sơn, keo dính) · **discoloration** (ố màu, oxy hoá, bong sơn) · other; **bóng râm = nhãn "không phải lỗi"** (lớp nhiễu, khoanh mẫu 30–50 box). Chuẩn vẽ box (theo cỡ sợi, đo ngược từ nhãn chuyên gia Hydro) giữ nguyên.

### F. Thiết kế đề xuất (FID-018) — cần phản biện
1. **Class Card 3 tầng** khách tự khai, đổi khách **không sửa code**: (1) `domain` + `roi_prompt` (vật cần kiểm, bối cảnh) · (2) `detect_prompt` **một câu mở** + câu "cái gì KHÔNG phải lỗi" (bóng, phản quang, mòn tự nhiên) · (3) mỗi lớp = `class_id` + prompt mô tả + **aliases** (đồng nghĩa) + **anchors** (ảnh mẫu khách khoanh) · `non_defect` (lớp nhiễu, không xuất). Ví dụ khách nồi hơi: domain "boiler tube surface", lớp crack / corrosion / steam leak.
2. **Tìm vùng không cần lớp** (một câu mở) → SAM 3 mask → OBB từ mask → **gọi tên bằng anchors** (top-3, tất định) · tên tự do của GPT chỉ quy về `class_id` qua alias để so · annotation lưu **chỉ `class_id`**.
3. **Ô 5:** tín hiệu sớm trên GT3 (precision không thua rõ nguồn kia **và** ≥ 50 % mask từ box nháp người đánh dấu đạt) → **xác nhận** bằng giờ công lô Stage 1 đầu ~30 ảnh (nửa sửa nháp / nửa vẽ tay, chất lượng nhãn cuối không kém).
4. **Trước khi đo:** người gán lại 31 box `other` cũ và **bổ sung discoloration / sơn / keo** trên GT3 (thước cũ vẽ theo 7 lớp Hydro, có thể đã bỏ qua ố màu) → GT3 v1.2.
5. Sau đó: lô Stage 1 → train RF-DETR qua pipeline → giữ / bỏ trên GT3 → nháp lô 2 (= chạy trọn vòng).

### G. Đã hỏi trước (không cần nhắc lại)
- Dùng "kho lớp Hydro" cho LineVue → đã loại (licence + khác miền).
- Chuẩn hoá crop phóng 6× cho mọi nguồn → chưa đo, chưa làm.
- Nhiều lượt che vùng (Qwen) → đã đo, không có ý nghĩa.
- Thước vòng tròn (gold dựng từ chính nguồn đang chấm) → đã biết; vì vậy có GT3 vẽ mù.

### H. Câu hỏi
- **Q1 — Class Card 3 tầng** có đúng tinh thần "Type, anchors, prompts" không? Thiếu trường nào để dùng cho khách khác hẳn (vd nồi hơi)? Có khuôn chuẩn trong ngành (ontology / label schema / data card) nên theo?
- **Q2 — Prompt tìm lỗi:** một câu mở · hỏi từng lớp · cho GPT **chọn trong danh sách đóng** (một lượt) · thêm câu ngữ cảnh "lỗi thường gặp là …" — thử biến thể nào trước, vì sao? Câu "shadows are NOT defects" có tác dụng thật với VLM không?
- **Q3 — Thống nhất tên:** bảng alias có đủ không, hay nên quy tên bằng cách khác (embedding văn bản, LLM ánh xạ, từ vựng đóng)? Xử lý tên mơ hồ ("gouge") thế nào?
- **Q4 — Gọi tên bằng anchors:** còn cách nào tốt hơn khi ít nhãn (ảnh mẫu trong prompt VLM, bộ phân loại nhẹ, SAM 3 exemplar…)? Cần bao nhiêu anchors / lớp? Rủi ro khi anchors và thước **chung video** (cùng cáp, cùng ánh sáng)?
- **Q5 — Bóng râm** làm lớp nhiễu: đúng cách chưa (ảnh mẫu âm lọc nháp · lớp nhiễu khi train detector · đo báo nhầm)? Có cách tốt hơn?
- **Q6 — Cổng ô 5 theo giờ công:** nửa lô có nháp / nửa vẽ tay, ~30 ảnh, một người — đủ để kết luận không? Mốc "≥ 50 % mask đạt" có hợp lý? Nên đo thêm gì (người tin theo nháp, bỏ sót vết nháp không chỉ, học dần giữa hai nửa)?
- **Q7 — Thước GT3** (24 ảnh, một người, tên lớp chưa kiểm): gán lại lớp / bổ sung discoloration **sau khi người đã thấy nháp** có làm mất tính độc lập không? Làm thế nào cho sạch? Cỡ 24 ảnh có đủ cho quyết định ô 5 theo lớp?
- **Q8 — Thứ tự:** sửa thước (Q7) → chạy Stage 0 trọn vòng → lô Stage 1 → train RF-DETR → giữ / bỏ — có hợp lý với một người và GPU 8 GB không? Bước nào nên bỏ / đổi thứ tự?
- **Q9 —** Chỗ nào chúng tôi **có thể đang sai** hoặc thiếu trong cả thiết kế?

**Trả lời theo khuôn, mỗi Q:** Quan điểm · Lý do · Nguồn (link, trang) · Độ tin cậy (cao / vừa / thấp). **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai. Không chắc thì nói không chắc; không bịa nguồn.

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
### 2a. Pilot — [LVL-CONS-041/pilot.md](LVL-CONS-041/pilot.md) (chép nguyên văn từ `Andy_Note/Pilot.md`, sửa 2026-10-24 22:15:39, 6.280 B, sha256 `7e96242c…6d08c3b` — khớp bản chép)
**⚠️ Không trả lời đúng câu hỏi CONS-041:** Q1–Q8 của Pilot ("đường local nào ≥ GPT S2", "thuật toán trước hay thước trước", "GT3 đủ chưa", "anomaly branch", "chưng cất GPT → RF-DETR", "spaced strand", "SAM 3", "trình tự") là bộ câu hỏi **cũ** (kiểu RPT-025 / CONS-039–040), dựa trên trạng thái ~23/10 (khuyên làm B1 / B2 — đã KHÔNG ĐẠT 24/10). **Không có ý nào về Q1–Q9 CONS-041** (Class Card 3 tầng · prompt · alias · anchors · bóng râm · cổng giờ công · độc lập GT3 · thứ tự · chỗ sai). Vẫn đối chiếu các ý dùng được:

| # | Ý Pilot (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| P1 | Stage 2 RF-DETR có giám sát là đường mạnh nhất; 300–500 box → F1 0,40–0,55, 800–1.500 → 0,50–0,70 (độ tin cậy "cao") | Hướng khớp slide 2 + Hydro (RF-DETR 0,64–0,66, EXP-010 — V0). **Các mức F1 là ước không nguồn → V3**; "cao" là quá tay | Nhận hướng, không nhận số | FID-018 §2 (bước 5 sau Stage 0) |
| P2 | S4 + S5 ~0,35–0,45 F1 **sau làm sạch B1 / B2** | B1 / B2 **KHÔNG ĐẠT** (EXP-046 §4h–§4i, V0); GT3: R 0,21–0,28 | Không | §4 |
| P3 | Qwen: detector FAIL · gate FAIL · ranking INCONCLUSIVE → PASS (dev); +0,02–0,05 | khớp EXP-041 / 044 / 048 (V0); số tăng là V3 | Nhận (đã có) | — |
| P4 | Open-vocab (GDINO, OWLv2, DINO prototype) AP50 ~0,02–0,20 → chưa đáng đầu tư | số từ repo nhóm (Akshita — RPT-023, V0 notebook), **không phải LineVue** | Nhận (tham khảo) | — |
| P5 | gold_dev phát triển → GT3 xác nhận → gold_final kết luận | đúng cách đang làm (V1) | Nhận | — |
| P6 | GT3 = "independent sanity check", không đủ làm thước cuối; Stage 1 chỉ cần 1 lớp `defect` | khớp RPT-028 §9.16 (V0 KTC). "Không cần lớp" đúng cho **đo định vị**; nhưng annotation cuối cần tên (QĐ 119) | Nhận một phần | FID-018 §4 (box chấm 1 lớp; tên chấm riêng) |
| P7 | Ngưỡng toàn cục hiệu chỉnh trên ảnh good sạch thay phân vị 95 % / ảnh | cần ≥ 10 ảnh `hieu_chinh` — hiện **1** (sổ QĐ 118, V0) | Nhận (chờ dữ liệu) | việc mở: gom ảnh hiệu chỉnh từ lô M0 |
| P8 | Kho good bẩn là rủi ro lớn nhất; cần 50–100 ảnh verified good | đúng (82 % có vết, V0); nhưng đã thử task 39: 8 / 47 lành → cần ~400–500 ảnh (QĐ 115) | Nhận rủi ro, không nhận cách | hướng B1-vùng (RPT-028 §9.19) |
| P9 | Chưng cất GPT → RF-DETR, nhưng đề xuất từ **GPT + S4 + S5** (không GPT đơn độc) để bớt học vết GPT sót | hợp lý; khớp FID-017 F4 (gộp nguồn), chưa đo trên GT3 (V3) | Nhận | FID-018 §3.2 (thêm nguồn N3 = N1 ∪ N2) |
| P10 | spaced strand là "bất thường cấu trúc", S4 / S5 bắt cao | **vòng tròn** — đã loại ở CONS-039 §4 (P14): spaced trên gold v1 do chính bản đồ đề xuất; GT3 / task 39 spaced chỉ 2–4 % (V0) | Không | §4 |
| P11 | SAM 3 M0 chỉ là mặc định tạm tới khi có mask độc lập | đúng (CA-044, EXP-042 — V0) | Nhận | FID-018 §3.2 (đánh dấu mask = thước độc lập) |
| P12 | Trình tự: GT3 → B1 / B2 → GPT S2 lô 1 → Andy sửa → RF-DETR → S4 + S5 mới → chấm GT3 | GT3 xong, B1 / B2 đã thử (không đạt); phần còn lại khớp lô M0 → train → giữ / bỏ | Nhận phần sau | FID-018 §3 |
| P13 | Chỗ sai: quá tập trung Qwen · tin quá nhiều dev · đánh giá thấp good bẩn | Qwen: đúng (nhiều EXP, kết quả nhỏ — V0) · dev: đã biết (CA-044) · good bẩn: đã biết | Nhận (ghi nhớ) | — |

### 2b. Grok — [LVL-CONS-041/grok.md](LVL-CONS-041/grok.md) (chép nguyên văn từ `Andy_Note/GROK.md`, sửa 2026-10-24 22:15:28, 10.545 B, sha256 `c9fb47e0…df3c5e688` — khớp bản chép)
**Trả lời đúng Q1–Q9 CONS-041.** Không dẫn paper (tự ghi "không bịa paper"); ý về cỡ mẫu / thứ tự / rủi ro là ý kiến.

| # | Q | Ý Grok (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| G1 | Q1 | Class Card 3 tầng đúng tinh thần; thêm **ví dụ biên** (chấp nhận / từ chối, 1–2 ảnh) · `severity` tuỳ chọn · `version` + `approved_by` | FID-016 (APPROVED) **đã thiết kế** `boundary_examples[]` · `negative_examples[]` · `status` / `technical_review` · `gradation` — Class Card v2 trong yaml **chưa có** (V0). Mức nặng: nhãn GT3 có sẵn `cap` light / important (V0) | Nhận | Class Card v2.1: `boundary_examples` · `severity: [light, important]` · `approved_by` + `status` |
| G2 | Q1 | Không có chuẩn "Class Card" bắt buộc; gần nhất là label schema / datasheet / ontology nhẹ | ý kiến (V3), không dẫn nguồn | Ghi nhận | — |
| G3 | Q2 | Thứ tự: (1) câu mở + câu "không phải lỗi" → (2) thêm câu ngữ cảnh "lỗi thường gặp" chỉ khi (1) ổn → (3) **danh sách đóng chỉ ở bước gọi tên / hậu xử lý**, không thay detect mở | khớp số đã đo (hỏi theo lớp hại — EXP-037 V0); thứ tự là ý kiến | Nhận | FID-018 §3.2: N1 = câu mở; N1b (ngữ cảnh) để sau; danh sách đóng → nhánh gọi tên (EXP-052) |
| G4 | Q2 | "shadows are NOT defects" tác dụng một phần — vẫn cần lớp nhiễu / ảnh mẫu âm | V3 (chưa đo) — khớp QĐ 119 | Nhận | — |
| G5 | Q3 | Alias + quy `class_id` đủ cho Phase 1; LLM / embedding chỉ khi alias không phủ; **tên mơ hồ ("gouge") → alias đa lớp hoặc bắt người chọn**, không gán cứng | khớp dữ liệu 75 box (V0) | Nhận | FID-018 §2: alias mơ hồ → cờ người chọn (không vào lớp nào) |
| G6 | Q4 | Anchors hợp lý; **5–15 / lớp**, đa dạng lượt + mức độ, tối thiểu 3 lớp hiếm; anchors chỉ từ train_fit, chấm trên GT3; rủi ro chung video **cao**; logistic nhẹ thử song song | khớp QĐ 118 / EXP-052 (C); số anchors là ý kiến (Hydro: K = 5 top-3 0,82 — V0) | Nhận | FID-018 §3.1 (anchors đa dạng lượt) · EXP-052 |
| G7 | Q5 | Bóng râm: làm đủ 3 việc (ảnh mẫu âm · lớp nhiễu / hard negative · báo riêng FP do bóng) + **đưa vào hiệu chỉnh bản đồ** | khớp QĐ 119; ý hiệu chỉnh bản đồ mới (V3) | Nhận | FID-018 §4 (chỉ số "báo nhầm trên bóng") |
| G8 | Q6 | Cổng giờ công đúng hướng nhưng 30 ảnh / 1 người / 1 lần chỉ là **tín hiệu sớm**; "≥ 50 % mask đạt" chỉ là tín hiệu phụ; đo thêm: giây / ảnh **xen kẽ M / D** (giảm học dần) · ACCEPT / EDIT / DELETE / ADD · số vết người thêm (nháp sót) · chất lượng cuối vs GT3 / tự kiểm lại · (tuỳ) tỉ lệ "tin nháp" | pipeline đã đếm thao tác (s1b002 có `ops` — V0); xen kẽ M / D chưa có | Nhận | FID-018 §4: xen kẽ M / D theo ảnh + 4 chỉ số thêm; mốc 50 % = phụ |
| G9 | Q7 | **Khoá hình học GT3 v1.1** (không sửa box đã dùng chấm); gán lớp / thêm discoloration **trong phiên không hiện nháp model**, hoặc người khác / sau ≥ 1 ngày; **báo hai số: hình học vs lớp** | GT3 task 38 chưa từng hiện nháp (V0); D2 thêm box mới → phải tách bản | Nhận | FID-018 §3.1: D1 / D2 làm trong task CVAT **không có nháp**; box D2 = lớp phụ "v1.2-them", chấm tách |
| G10 | Q7 | 24 ảnh đủ tín hiệu sớm **gộp**, không đủ quyết theo lớp mỏng → **ô 5 quyết theo gộp (1 lớp defect) + giờ công**, theo lớp chỉ mô tả | khớp KTC RPT-028 §9.16 (V0: ±0,08 gộp, ±0,15–0,19 / lớp) | Nhận | FID-018 §4: ô 5 gộp; theo lớp mô tả |
| G11 | Q8 | Thứ tự hợp lý; thêm audit ảnh lành nếu còn công; RF-DETR 1 lớp hoặc 4–5 lớp chính; **không để gọi tên nhiều nhánh (QĐ 116) chặn Stage 1** | khớp RPT-028 §9.21 | Nhận | FID-018 §3: EXP-052 không chặn lô M0 |
| G12 | Q9 | Chỗ sai: GT3 mỏng cho quyết theo lớp · kho 526 bẩn · 12 ảnh lành · tối ưu F1 box thay công người · gán lại GT3 không mù · kỳ vọng số gold_dev · thiếu chuẩn hoá crop / SAM khi so mask · "chạy thông code" ≠ "chạy trọn vòng người" · tên GT3 chưa kiểm · **thiếu ảnh bóng trong train → detector học bóng = lỗi nếu train từ nháp** | tất cả đã biết / khớp V0, trừ ý cuối (V3, hợp lý) | Nhận (ghi nhớ) | FID-018 §6 rủi ro |
| G13 | tổng | Không dùng gold_dev để tuyên bố "Stage 0 đạt"; cổng sản phẩm = công người + chất lượng nhãn cuối | khớp QĐ 117 | Nhận | — |

## 3. Kết luận + việc
- **ĐÃ sửa FID-018 → v0.2 (Andy #1682 "ok") + Class Card v2.1 trong `configs/projects/linevue.project.yaml`:** (1) Class Card v2.1 thêm `boundary_examples` · `severity` · `status` / `approved_by` (G1, đúng FID-016) · (2) alias mơ hồ → cờ người chọn (G5) · (3) D1 / D2 làm trong task **không hiện nháp**; giữ hình học GT3 v1.1, box thêm tách thành lớp phụ, báo hai số hình học / lớp (G9) · (4) **ô 5 quyết theo gộp** + giờ công; theo lớp chỉ mô tả; "≥ 50 % mask" = tín hiệu phụ (G8, G10) · (5) lô M0 **xen kẽ M / D theo ảnh** + đếm thao tác, vết người thêm, chất lượng cuối (G8) · (6) thêm nguồn N3 = GPT ∪ S4 + S5 (P9) · (7) EXP-052 không chặn lô M0 (G11) · (8) chỉ số báo nhầm trên bóng (G7).
- Còn chờ: GPT (chưa có) · Pilot gửi lại đúng §1 v0.2.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **P2 (Pilot) "S4 + S5 tăng sau làm sạch B1 / B2":** B1 / B2 đã đo KHÔNG ĐẠT (EXP-046 §4h–§4i).
- **P10 (Pilot) "S4 / S5 bắt spaced strand cao → bất thường cấu trúc":** vòng tròn (gold v1 spaced do bản đồ đề xuất) — lần 2 (CONS-039 §4 P14).
- **P1 số F1 theo số box:** ước không nguồn (V3) — không dùng làm mục tiêu.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.4 | 2026-10-24 | Andy #1681 "đánh giá GROK.md": chép nguyên văn `LVL-CONS-041/grok.md` (sha256 khớp) · §2b 13 ý — Grok trả lời đúng Q1–Q9; nhận cả 13 (G2 / G4 ghi nhận V3) · §3 tám sửa đề xuất cho FID-018 v0.2 |
| v0.3 | 2026-10-24 | Andy #1680 "đánh giá Pilot.md": chép nguyên văn `LVL-CONS-041/pilot.md` (sha256 khớp) · §2a 13 ý — **Pilot trả lời bộ câu hỏi cũ, không phải Q1–Q9 CONS-041**; nhận P5 / P9 / P11 / phần P1 / P6 / P12 · không nhận P2 / P10 / số P1 |
| v0.2 | 2026-10-24 | Andy #1679 "request theo quy trình phải nêu đầy đủ tình huống": viết lại §1 tự đủ — A đề bài 3 slide · B ràng buộc · C dữ liệu (140 ảnh người xét, thư mục không đáng tin) · D đã thử · E quyết định đã có · F thiết kế FID-018 · G đã hỏi trước (C6) · H 9 câu hỏi |
| v0.1 | 2026-10-24 | Soạn câu hỏi (Andy #1678 "viết tôi consultation") — phản biện FID-018 trước khi duyệt |
