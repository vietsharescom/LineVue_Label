# LVL-CONS-041 — Phản biện FID-018: Stage 0 trọn vòng theo slide James cho dự án khách (Class Card 3 tầng · alias · anchors · cổng ô 5)
ID: LVL-CONS-041 | Version: v1.0 | Status: DONE | Date: 2026-10-24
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

### 2c. GPT — [LVL-CONS-041/gpt.md](LVL-CONS-041/gpt.md) (chép nguyên văn từ `Andy_Note/GPT.md`, sửa 2026-10-24 22:16:25, 21.634 B, sha256 `74a748d1…e6e7d115` — khớp bản chép)
**Trả lời đúng Q1–Q9 CONS-041**, kết luận **APPROVE WITH REVISION** (kiến trúc Stage 0 APPROVE · Class Card REVISE · GT3 v1.2 REVISE FIRST · prompt / anchors LIMITED ABLATION · M0 30 ảnh APPROVE AS PILOT · RF-DETR APPROVE AFTER LABEL AUDIT). Nguồn ngoài GPT nêu: W3C DCAT 3, *Datasheets for Datasets*, DINOv2 (*Learning Robust Visual Features without Supervision*). Đây là công trình có thật mà Claude biết, nhưng **không có link / trang và chưa mở trong phiên → V2**. Mọi số GPT dùng đều lấy từ §1 (V0 của ta); GPT không đưa số mới.

| # | Q | Ý GPT (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| T1 | Q1 | Class Card = **hợp đồng dữ liệu có phiên bản**; thêm `customer_id` · `roi_definition` / `exclusion_zones` · `definition` + `positive_criteria` / `negative_criteria` · `anchor_ids` + `anchor_source_split` · `min_visible_size` / `box_policy` / `mask_policy` · `ignore_policy` / `uncertain_policy` · `ontology_version` + `approval_status` | yaml đã có `schema_version` · `project_id` · `class_card.version` / `status` / `approved_by` · `anchors_source` dạng chữ (V0). **Chưa có**: `customer_id`, vùng loại trừ, tiêu chí có / không, `anchor_ids` cụ thể, chính sách box / mask (box = DEC-001, chưa trỏ), chính sách ignore / uncertain | Nhận | FID-018 §2 tầng 0 "metadata" + tầng 3 thêm trường; trường mới **tuỳ chọn**, validator kiểm khi có |
| T2 | Q1 | Thêm `sensor_modality` + `observable_evidence` (vd "steam leak" có thể không thấy trong RGB tĩnh) | ý mới, hợp lý — Class Card giả "boiler" trong test FID-018 §5 đúng là có `steam leak` (V0 FID v0.2) | Nhận | §2 tầng 1 · §5 test: lớp không có `observable_evidence` → cảnh báo |
| T3 | Q1 | 3 tầng là **diễn giải của nhóm**, James chưa xác nhận | đúng — slide không định nghĩa "type / anchors / prompts" (§1 A, V0) | Nhận | §6 câu hỏi James (cùng V7) |
| T4 | Q2 | Ablation nhỏ 3 nhánh: **P0** câu mở · **P1** P0 + mô tả hiện tượng LineVue + câu loại trừ bóng · **P2** một lượt tìm vùng **và** chọn `class_id` trong danh sách đóng; không hỏi từng lớp; giữ tiền xử lý cố định, không đổi prompt + crop cùng lúc | P0 / P1 ≈ N1 / N1b của v0.2. **P2 trái với Grok G3** (danh sách đóng chỉ ở bước gọi tên). Chưa đo P2 trên LineVue — "hỏi 1 lớp / lượt" đã đo hại (EXP-037, V0) nhưng danh sách đóng **một lượt** là khác | Nhận có điều kiện | §3.2: N1 (= P0, mặc định) · N1b (= P1) · **N1c (= P2) ablation tuỳ chọn**, cùng crop ×2, chấm cùng luật; chạy khi Andy ok tiền (~0,3 USD / nhánh, V3); **không thay** N1 |
| T5 | Q2 | "shadows are NOT defects" không phải bộ lọc tin được khi chưa đo; bóng có thể **che lỗi thật** → không loại cả vùng bóng | khớp G4 (V3) | Nhận | §4 chỉ số FP trên bóng (đã có) · §6 |
| T6 | Q3 | Alias chỉ cho tên **một nghĩa**; tên mơ hồ → `needs_visual_classification`; điểm các lớp sát nhau → `uncertain`; **tách 2 độ đo**: định vị đúng · tên đúng *khi* vùng đã trúng | khớp G5 + FID-015 (trạng thái `uncertain_known`, V0) + FID v0.2 §4 "tên trên box trúng vết" | Nhận (đặt tên trạng thái) | §2: trạng thái quy tên = `class_id` · `needs_visual_classification` (mơ hồ) · `other_flag` (không khớp) |
| T7 | Q4 | So **C0** DINOv2 kNN · **C1** logistic trên embedding · **C2** VLM chọn danh sách đóng có anchors — trên vùng người xác nhận, trước khi ghép detector; SAM 3 làm mask, không làm classifier mặc định | trùng EXP-052 nhánh A / C / B (V0 README v0.2) | Nhận (đã có) | — |
| T8 | Q4 | Đường học theo số anchors **1 / 3 / 5 / 10 / tất cả** mỗi lớp (mức đo, không phải tối ưu) | Grok G6 đề 5–15; Hydro K = 5 top-3 0,82 (EXP-034, V0). Nhánh A rẻ (CPU) → thêm được | Nhận | EXP-052 nhánh A + C: thêm đường K (mô tả, không chọn K trên GT3) |
| T9 | Q4 | **Rò theo video / cáp**, không chỉ theo ảnh | EXP-052 §1 đã đếm: chung video 10 / 13 (V0); hiện chỉ báo tách lớp | Nhận | §6 rủi ro + §3.1 D5 (tập xác nhận khác video) |
| T10 | Q5 | Ba trạng thái: **defect** · **nuisance** (bóng, phản quang) · **ignore / occluded** (không phân xử được) | yaml có `non_defect: bong_ram` (= nuisance); **chưa có ignore / occluded** (V0) | Nhận | §2: `ignore_policy` + trạng thái `ignore` (không chấm, không train); khoanh mẫu bóng theo nhiều video / độ đậm / vị trí |
| T11 | Q5 | Hai cơ chế đo riêng: **N0 lọc hậu xử lý** (chỉ loại khi chắc, đếm TP bị loại nhầm) · **N1 hard negative** cho RF-DETR (một lớp, không cần lớp shadow); **không** đưa ảnh bóng chưa rà toàn ảnh thành ảnh âm | khớp G7 + QĐ 119 (V0) — ý "đếm TP bị loại nhầm" và "chưa rà toàn ảnh" mới | Nhận | §4 · §6 |
| T12 | Q6 | Chỉ số chính = **phút / ảnh hoàn tất** (đạt chất lượng), không phải thời gian trên nháp giữ lại; thêm phút / vết · vết bỏ sót sau duyệt · thao tác · tỉ lệ nháp giữ · GPU / USD · mức tin nháp | mở rộng G8 (V3 — phương pháp) | Nhận | §4 ô 5 xác nhận |
| T13 | Q6 | **15 cặp ghép** theo video / số lỗi / khó / sáng / bóng, **ngẫu nhiên** một ảnh M, một ảnh D trong cặp; thứ tự ngẫu nhiên cân bằng; **kiểm toàn ảnh ở cả hai chế độ**; audit mù chất lượng (lý tưởng người khác; một người → ghi giới hạn); kết quả có **INCONCLUSIVE** | chặt hơn G8 "xen kẽ M / D"; tương thích. Một người → audit độc lập không có (§1 B) | Nhận (thay G8) | §4 + EXP-053 / lô M0 |
| T14 | Q6 | "≥ 50 % mask đạt" không làm cổng cứng (4 lý do) | v0.2 đã hạ xuống tín hiệu phụ (G8) | Nhận (đã có) | — |
| T15 | Q7 | GT3 = **thước dev đã khoá có điều kiện**, không phải thước xác nhận nguyên vẹn (người đã thấy nháp sau đó · ontology đổi · ố màu có thể bỏ qua) | đúng: task 38 chưa từng hiện nháp (V0), nhưng Andy đã xem nháp ở task khác. FID v0.2 §3.2 đã ghi GT3 vai trò `gold_dev` (V0) | Nhận | §1 / §4: kết quả trên GT3 gọi là "tín hiệu sớm trên thước dev khoá", không gọi "xác nhận" |
| T16 | Q7 | Giao thức v1.2: đóng băng v1.0 · **khoá ontology + rubric trước khi sửa** · ảnh gốc không overlay / provenance · **rà cả 24 ảnh, tìm cả lỗi mới mọi lớp** (không chỉ 31 box `other`) · ghi từng thay đổi (thêm / xoá / đổi lớp / sửa hình + lý do) · **tách thay đổi do ontology với do phát hiện sót** · đóng băng v1.2 trước khi xem kết quả mới | khớp G9 phần lớn. **Khác v0.2:** D2 v0.2 chỉ thêm discoloration / sơn / keo → GPT mở rộng sang mọi lớp. Hình học v1.1 vẫn khoá (thêm → lớp riêng, G9) — không mâu thuẫn. v1.0 = bản khoá 122 box (`F85_LOCK` sha256 `797cecd7…`, V0) | Nhận | §3.1 D1 / D2 + sổ thay đổi `gt3_changes.csv` (loại: `ontology` / `missed`) |
| T17 | Q7 | 2 ảnh lành **không đủ** ước báo nhầm trên ảnh Good; cần tập xác nhận bổ sung **theo đơn vị vật lý**: ảnh mới `hold` vẽ blind-first, ưu tiên ảnh lành đã xác minh · bóng mạnh · lỗi mảnh · video chưa đại diện | đúng (V0: GT3 22 có vết / 2 lành). Test khoá `inspection_14` (226) giữ nguyên tới cuối | Nhận | §3.1 **D5** (mới — Andy quyết cỡ) · §6 |
| T18 | Q8 | Tách Stage 0 thành **kiểm chất lượng kỹ thuật** và **kiểm công người**; không chờ hết nghiên cứu prompt / anchors / SAM 3 mới vào Stage 1 | khớp G11 + QĐ 117 | Nhận | §3 thứ tự |
| T19 | Q8 | **Giữ Qwen baseline đã khoá** trong phép so Stage 0 (slide 3 mục 2 có nhánh Qwen), không chạy lại 13 cấu hình | đúng: slide 3 (2) "đánh giá Qwen … so bbox với model độc quyền" (§1 A, V0); FID v0.2 chỉ có Qwen làm cổng của N2 | Nhận | §3.2 **N0** = Qwen tự tìm, cấu hình khoá **A11_vote2** (tốt nhất trong 13, F1 0,194 dev — EXP-041, V0), chạy một lần trên 24 ảnh |
| T20 | Q8 | Hoãn: QLoRA Qwen · SAM 3 crop ablation · nhiều prompt · classifier đa lớp — không chặn | khớp §2 "Không làm" + G11 | Nhận | §2 Không làm |
| T21 | Q9 | 10 giả định có thể sai: một người không chuyên làm gold · GT3 coi là độc lập hoàn toàn · lấy chuẩn box Hydro cho LineVue · tìm vùng không lớp luôn tốt hơn · top 3–5 đủ · Class Card dùng chung · alias đủ · thư mục Good làm normal bank · F1 tốt = công cụ tốt · Stage 2 tự cải thiện | đã biết / khớp V0, trừ: **chuẩn box Hydro cho LineVue cần khách xác nhận** (DEC-001 đo ngược từ Hydro, V0) và **top 3–5 tạo cảm giác ảnh đã kiểm đủ** (automation bias) | Nhận | §6 rủi ro · câu hỏi James (rubric + chuẩn box) · Stage 1: bắt buộc kiểm toàn ảnh |
| T22 | Q9 | **OBB có thể đúng theo mask nhưng sai theo lỗi thật** (mask ăn nền cáp) → kiểm riêng OBB + import / export CVAT | EXP-053 đã có Andy đánh dấu OBB riêng (V0); **chưa có** bước kiểm import / export CVAT của OBB | Nhận | §4 dòng OBB + kiểm CVAT round-trip |
| T23 | tổng | Tiêu chí nghiệm thu Stage 0 khoá trước, 8 nhóm: tái lập · cách ly dữ liệu · detection · segmentation (với mask **độc lập**) · classification (top-1 / top-3, ma trận nhầm, tỉ lệ uncertain) · annotation hợp lệ · năng suất · chi phí | khớp §4 v0.2 phần lớn. "Mask IoU với mask độc lập" — **chưa có mask người vẽ** trên LineVue; thay bằng Andy đánh dấu đạt / không (QĐ 114, V0) | Nhận (trừ mask IoU) | §4 bảng đủ 8 nhóm |

**So 3 tư vấn — chỗ khác nhau và cách Claude chốt:**

| Điểm | Pilot | Grok | GPT | Chốt (đề xuất — Andy duyệt) |
|---|---|---|---|---|
| Danh sách đóng lúc tìm vùng | — | không (chỉ ở gọi tên) | thử P2 (ablation) | N1 câu mở mặc định; N1c danh sách đóng **tuỳ chọn**, không thay |
| Cổng giờ công M0 | — | xen kẽ M / D | 15 cặp ghép ngẫu nhiên + kiểm toàn ảnh + INCONCLUSIVE | theo GPT (chặt hơn, bao G8) |
| Sửa GT3 | — | khoá hình học, chỉ thêm (D2 discoloration) | rà cả 24 ảnh mọi lớp + sổ thay đổi tách ontology / sót | khoá hình học v1.1 **và** rà mọi lớp; box thêm tách lớp, ghi lý do |
| Vai trò GT3 | sanity check | tín hiệu sớm gộp | thước dev khoá, cần tập xác nhận mới | GT3 = dev khoá; thêm D5 tập xác nhận (Andy quyết cỡ) |
| Số anchors | — | 5–15 / lớp | đường 1 / 3 / 5 / 10 / tất cả | đường K trong EXP-052 (mô tả) |
| Qwen trong so sánh | quá tập trung Qwen | — | giữ baseline khoá | N0 Qwen một lượt (rẻ), báo công bằng |

### 2d. Pilot gửi lại — [LVL-CONS-041/pilot_r2.md](LVL-CONS-041/pilot_r2.md) (chép nguyên văn từ `Andy_Note/Pilot.md`, sửa 2026-10-24 23:05:07, 3.484 B, sha256 `ae17f5f0…ac4e9fff` — khớp bản chép)
**Lần này Pilot phản biện đúng FID-018** (bản Andy gửi có §3.0 S1–S5, N0 A11_vote2, N2 dùng lại EXP-044 → ~v0.6). Chấm: kiến trúc 9 / 10 · thực thi 8,5 / 10 · quản trị dữ liệu 9,5 / 10. Không dẫn nguồn ngoài, không số mới.

| # | Ý Pilot r2 | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| R1 | Tách định vị và gọi tên là quyết định đúng nhất ("gouge / abrasion / scratch" lẫn lộn) | khớp T6 / G5 (V0 75 box) | Nhận (đã có) | — |
| R2 | GT3 đủ **ra quyết định pilot**, chưa đủ **khẳng định model A > B** chắc chắn | khớp KTC ±0,08 gộp (V0) | Nhận | FID §4 A: so nguồn chỉ "không thua rõ", không tuyên bố A > B |
| R3 | Recall proposal 0,21–0,28 → **SAM 3 / OBB / gọi tên đều bị giới hạn bởi proposal** | đúng (V0 EXP-044 §4d); vì vậy gọi tên + mask "trần" chấm trên box Andy | Nhận | FID §4 A ghi rõ trần từ box Andy · §6 |
| R4 | **Ô 5 thêm "recall không giảm rõ"** (không chỉ precision) | hợp lý — nút thắt hiện là recall (V0) | Nhận | FID §4 A ô 5 |
| R5 | Thứ tự: khoá GT3 v1.2 → EXP-053 A → ô 5 → M0 → RF-DETR 1 lớp → giữ / bỏ | khớp §3.3 | Nhận (đã có) | — |
| R6 | Câu hỏi đích = nguồn nào giúp Andy gán nhanh hơn mà nhãn cuối không kém | khớp QĐ 117 | Nhận (đã có) | — |

### 2e. Cross-check FID-018 v0.6 với cả 4 bản trả lời (Andy #1701 "bản claude fid còn sót nhiều quá … cross check")
Claude đọc lại nguyên văn `gpt.md` · `grok.md` · `pilot.md` · `pilot_r2.md` trong phiên, dò từng ý với FID v0.6. **18 chỗ sót / lệch** → sửa ở FID v0.7:

| # | Nguồn | Ý bị sót / lệch | Sửa ở FID v0.7 |
|---|---|---|---|
| X1 | GPT Q4 (T7) | SAM 3 exemplar: nếu thử phải kiểm checkpoint / API thật sự hỗ trợ | §2 Không làm |
| X2 | GPT Q5 (T11) | **lọc nháp bóng hậu xử lý** (N0 bóng) chưa có chỗ — chỉ có hard negative | §2 Không làm (chờ 30–50 box bóng) + luật đếm TP bị lọc nhầm |
| X3 | GPT Q8 b1 | kiểm split theo **đơn vị vật lý** (anchors vs GT3) trước khi chạy | §3.2 ① |
| X4 | GPT Q8 b6 | lô Stage 2 đầu cũng **đo thời gian** như M0 | §3.3 |
| X5 | GPT §11 | RF-DETR **APPROVE AFTER LABEL AUDIT** — audit nhãn train trước khi train | §3.3 |
| X6 | GPT Q9 | **giữ một ablation class-aware** — FID đã hoãn P2 mà không ghi rủi ro | §2 Không làm + §6 |
| X7 | GPT Q9 | **thư mục Good làm normal bank** — N2 dùng bộ nhớ S4 từ kho B0 bẩn, FID chưa ghi giới hạn | §6 |
| X8 | GPT Q9 | schema chung, **cấu hình + model riêng theo dự án** | §2 |
| X9 | GPT Q1 | `display_name` / `definition` chưa nói ánh xạ trường nào | §2 tầng 3 |
| X10 | GPT Q2 | đo **thời gian người sửa theo nhánh** — chỉ M0 đo cho nguồn được chọn, chưa ghi lý do | §4 B |
| X11 | GPT Q6 / Grok Q6 | **mức tin nháp** — bỏ theo #1698, chưa ghi | §4 B |
| X12 | Grok Q2 | Grok muốn thêm câu ngữ cảnh **sau khi** câu mở ổn; FID chạy P0 + P1 cùng lúc — chưa ghi lý do | §3.2 ③ |
| X13 | Grok Q4 | ảnh mẫu **trải nhiều lượt / video**, lớp hiếm tối thiểu 3 | §3.2 ④ |
| X14 | Grok Q5 | đưa mẫu bóng vào **hiệu chỉnh bản đồ** (S4 / S5) | §3.1 D4 |
| X15 | Grok Q8 / Pilot P7 | gom **ảnh lành** ở M0 vào sổ (ảnh âm · kho bình thường · hiệu chỉnh ≥ 10 cho ngưỡng toàn cục) | §3.1 D4 |
| X16 | Grok Q8 | GPU 8 GB: chạy **tuần tự**, "song song" chỉ về lịch | §3.3 |
| X17 | Grok Q9 | **chuẩn hoá crop / SAM** khi so nguồn — chưa ghi (SAM 3 cùng chế độ QĐ 87 mọi nguồn; crop 6× chưa đo) | §2 Không làm + §4 A |
| X18 | Pilot r2 R2 / R3 / R4 | không tuyên bố A > B · trần do recall · **ô 5 thêm recall** | §4 A · §6 |
| (lệch) | FID §6 | câu hỏi (4) còn ghi "15 cặp ghép" — đã đổi sang 6 task × 5 ảnh (v0.5) | §6 |

### 2f. Grok gửi lại + dò lại từng ý Grok (Andy #1702 "đọc kỹ lại cross check từng tư vấn GROK.md")
**Grok r2** — [LVL-CONS-041/grok_r2.md](LVL-CONS-041/grok_r2.md) (chép nguyên văn từ `Andy_Note/GROK.md`, sửa 2026-10-24 23:04:37, 5.237 B, sha256 `b39691d8…550056a3` — khớp bản chép). Grok cross-check **FID v0.6** (chưa thấy v0.7):

| # | Ý Grok r2 | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| K1 | Hướng đúng · QĐ 120 đúng và cần · phạm vi gọn, hoãn đúng · sẵn sàng cao sau APPROVED · rủi ro còn lại vừa → **duyệt sau khi Andy trả lời câu §6; không cần vòng phản biện thêm** | khớp | Nhận | §6 |
| K2 | Nhất quán nội bộ: 12 điểm khớp (QĐ 117–120, hai loại số, đóng băng, ô 5 gộp, P0 / P1 chỉ đổi prompt, N2 dùng lại, gọi tên trên box Andy, M0 xen kẽ, không tuyên bố "đạt" từ GT3) — **không thấy mâu thuẫn cứng** | Claude dò lại trên v0.7: 12 điểm vẫn khớp; v0.7 chỉ thêm ghi chú / việc hoãn, không đổi kiến trúc | Nhận | — |
| K3 | Điểm mạnh giữ nguyên: tách định vị / tên · sổ `gt3_changes.csv` · 4 trạng thái quy tên · N0 một lần · M0 đơn giản · test không GPU | — | Nhận (đã có) | — |
| K4 | Bảng rủi ro + cột **"cần nhớ khi báo cáo"**: không kết luận spaced / discoloration · số gọi tên có thể lạc quan (chung video) · ghi "tín hiệu sớm" không "xác nhận" · không ước FP / Good từ GT3 · tránh automation bias · bóng làm hard negative · chuẩn box gửi James | các ý có rải trong FID, **chưa gom thành luật báo cáo** | Nhận | FID §4 **"Luật báo cáo EXP-053"** (mới) |
| K5 | Thứ tự sau APPROVED (S1–S3 → task S4 → Andy D1 + D2 → đóng băng → EXP-053 A → ô 5 → M0 → RF-DETR 1 lớp; song song EXP-052 B / D, D5) | khớp §3.0 / §3.3 | Nhận (đã có) | — |
| K6 | 5 việc Andy (duyệt · đọc Class Card · tiền GPT 0,6 USD · ok M0 · dirt → other) | khớp §6 | Nhận (đã có) | — |
| K7 | "Chạy được; kết luận phải khiêm tốn (gộp, tín hiệu sớm, INCONCLUSIVE); sản phẩm thắng / thua ở M0 + vòng Stage 1 người, không ở F1 trên 24 ảnh" | khớp QĐ 117 | Nhận | luật báo cáo |

**Dò lại từng ý Grok r1 (`grok.md`) với FID v0.7** (theo phòng ngừa CA-056 — mọi ý, kể cả "đã có"):

| Ý Grok r1 | Ở FID v0.7 | Kết quả |
|---|---|---|
| Tổng: GT3 vẽ mù đáng tin hơn gold_dev · tách tìm vùng / gọi tên · QĐ 117 / 118 · bỏ point, bỏ tối ưu Qwen | §1 · §2 · §3.2 · `type: [box]` · Không làm "chạy lại 13 cấu hình" | có |
| Tổng: GT3 mỏng · 12 ảnh lành · pipeline chưa chạy trọn vòng người · bóng kéo mọi nguồn | §6 · D4 (c) · §1 (b) · §2 `non_defect` | có |
| Tổng: **"phân bố lỗi LineVue ≠ Hydro → mọi chuyển giao số Hydro sang LineVue đều lạc quan"** | chỉ có ý chuẩn box DEC-001 từ Hydro; **thiếu cảnh báo số Hydro** (EXP-034 anchors top-3 0,82 · RF-DETR Hydro 0,64–0,66 · ~1.600 khung) | **SÓT → Y1** |
| Q1 ví dụ biên · severity · non_defect bắt buộc ảnh mẫu · version + approved_by · không cần OWL | §2 tầng 3 · `non_defect` | có |
| Q2 thứ tự câu mở → ngữ cảnh → danh sách đóng chỉ ở gọi tên · câu bóng tác dụng một phần | §3.2 ③ (X12) · §6 | có |
| Q3 alias đủ Phase 1 · "gouge" không gán cứng | §2 bốn trạng thái | có (FID chọn chặt hơn — theo GPT) |
| Q4 VLM few-shot (GPT khá hơn, tốn tiền) · logistic song song · SAM 3 exemplar cho mask · 5–15 anchors trải lượt, ≥ 3 lớp hiếm · rò chung video cao · anchors không từ GT3 / hold | Không làm (B) · ④ C1 · Không làm (X1) · ④ (X13) · ① · §2 | có |
| Q5 ba việc bóng + hiệu chỉnh bản đồ | §2 · §3.3 · §4 · D4 (b) | có |
| Q6 tín hiệu sớm · 50 % mask phụ · xen kẽ · ACCEPT / EDIT / DELETE / ADD · vết người thêm · chất lượng cuối vs GT3 / tự kiểm · tin nháp tuỳ chọn | §4 A / B · X11 | có |
| Q7 khoá v1.1 · phiên không nháp / ≥ 1 ngày · hai số · ô 5 gộp | §3.0 · §3.1 · §4 A | có |
| Q8 audit thêm ảnh lành · Stage 0 maps + GPT · ô 5 GT3 + lô 30 · **"lô Stage 1 lớn hơn → nhãn train" rồi mới RF-DETR** · RF-DETR 1 hoặc 4–5 lớp · nháp lô 2 khép vòng · gọi tên nhiều nhánh không chặn · GPU tuần tự | D4 (c) · §3.2 · §4 · **§3.3 đi thẳng M0 (30 ảnh) → train RF-DETR** — thiếu bước gom thêm nhãn (slide 2 "enough labels to train? [ ] images"; pilot 41 ảnh R 0,09, EXP-051) · §3.3 (X16) | **SÓT → Y2** |
| Q9 GT3 mỏng · kho 526 bẩn · 12 ảnh lành · tối ưu F1 thay công người · gán lại không mù · kỳ vọng maps ≈ gold_dev · crop / SAM · chạy thông ≠ trọn vòng · tên GT3 chưa kiểm · thiếu bóng trong train | §6 · X7 · D4 · QĐ 117 · §3.0 · §6 · X17 · §1 · D1 / D2 · §6 | có |
| Kết luận: **"không kỳ vọng F1 IoU 0,3 cao khi box người ~22 px — báo thêm tâm trong vết"** | ghép tâm có ở §4 A; **câu giải thích F1 IoU 0,3 thấp do box mảnh bị mất khi viết lại v0.3** (v0.2 §6 có) | **SÓT → Y3** |
| Kết luận: không dùng gold_dev tuyên bố "Stage 0 đạt" · cổng = công người + nhãn cuối | §6 | có |

**Sửa ở FID v0.8:** Y1 (§6 cảnh báo số Hydro) · Y2 (§3.3 lô Stage 1 tiếp tới khi đủ nhãn train) · Y3 (§4 A / luật báo cáo: F1 IoU 0,3 thấp do box mảnh) · K4 / K7 (luật báo cáo EXP-053).

### 2g. GPT gửi lại — cross-check FID v0.6 (Andy #1703 "đặc biệt gpt đọc chưa?")
[LVL-CONS-041/gpt_r2.md](LVL-CONS-041/gpt_r2.md) (chép nguyên văn từ `Andy_Note/GPT.md`, sửa 2026-10-24 23:05:47, 8.517 B, sha256 `f1d6ee74…2223a06a` — khớp bản chép; **khác bản 22:16 đã đọc ở §2c**). Kết luận **CONDITIONAL APPROVAL — APPROVE WITH 4 REQUIRED FIXES**: không cần mở thêm CONS / thiết kế lại; sửa 4 P0 rồi chạy EXP-053. GPT tự ghi phạm vi: chỉ đọc FID, chưa chạy repo / mở JSON → phê duyệt thiết kế, không phải xác nhận implementation.

| # | Ý GPT r2 | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| W1 | 10 hạng mục đạt (Class Card có phiên bản · tách 4 đầu ra · GT3 v1.0 / 1.1 / 1.2 + hash · Qwen A11_vote2 · P0 / P1 chỉ đổi prompt · N2 dùng lại · không dùng mask SAM 3 làm gold · C0 / C1 không chọn K trên GT3 · M0 phút / ảnh · RF-DETR chỉ nhãn duyệt) | khớp FID | Nhận (đã có) | — |
| **W2 (P0-01)** | **Định vị chỉ trên v1.1 (132) là nghịch lý**: AI tìm đúng một vết Andy mới thêm ở v1.2 vẫn bị tính FP trên v1.1 → **kết quả định vị chính trên toàn bộ v1.2** (sau khi xử lý `ignore` / `non_defect`), báo riêng 132 box cũ và box mới; không chọn cấu hình bằng số này | **đúng** — FID v0.8 §3.0 S5 + §4 A định vị trên v1.1 (V0 đọc FID). Không mâu thuẫn tinh thần G9 (không **sửa** hình học cũ; thêm box thì được). **Đổi QĐ 120 điểm (5)** → cần Andy xác nhận | Nhận (chờ Andy xác nhận đổi QĐ 120 (5)) | §3.0 S5 · §4 A |
| **W3 (P0-02)** | **Chưa có chấm end-to-end thật**: gọi tên C0 / C1 trên box Andy = *oracle box*, không phải pipeline → báo **hai chế độ**: oracle-box (chẩn đoán gọi tên) · **predicted-box** (box AI → SAM 3 → OBB → `class_id`, ghép với gold theo luật khoá trước) — báo TP đúng **cả vị trí lẫn lớp**, recall theo lớp, **tỉ lệ annotation hoàn chỉnh đạt**; mask / OBB chấm riêng | **đúng** — FID ④ chỉ gọi tên trên box Andy (V0); mask / OBB từ box nháp có Andy đánh dấu nhưng **không có số "đúng trọn bộ"**. Trùng ý Pilot r2 R3 | Nhận | §3.2 ④ · §4 A |
| **W4 (P0-03)** | **N3 cần luật gộp + ngân sách nháp khoá trước**: luật ghép / bỏ trùng + thứ tự ưu tiên nguồn · giữ provenance từng box · **số nháp tối đa / ảnh** + ảnh nhiều vết · báo P / R / F1 **và số nháp phải duyệt / ảnh**; không chỉnh sau khi xem GT3 | **đúng** — FID chỉ ghi "N3 = N1-P1 ∪ N2 (gộp, bỏ trùng)", chưa luật (V0). Cộng thẳng tăng recall giả + tăng công | Nhận | §3.2 ③ (yêu cầu) · README EXP-053 (số) |
| **W5 (P0-04)** | **Ô 5 có hai thời điểm nhưng một bộ trạng thái** → sau GT3: `PILOT_WITH_DRAFTS` / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` · sau M0: `STAGE1_WITH_DRAFTS` / `STAGE1_FROM_SCRATCH` / `INCONCLUSIVE`; nếu GT3 không chọn được nguồn vẫn chạy M0 **chẩn đoán**, không gọi triển khai chính thức | **đúng** — FID ⑤ ghi thẳng `STAGE1_*`; `src/lvl/decide.py` hiện chỉ `TARGET = {YES: STAGE1_WITH_DRAFTS, NO: STAGE1_FROM_SCRATCH}` (V0 dòng 9) → cần thêm trạng thái | Nhận | §3.2 ⑤ · §4 · §5 test · `decide.py` (khi làm) |
| W6 (P1-A) | P1 đổi cả mô tả lỗi + câu bóng → hiệu P1 − P0 chỉ đo **tác động gộp**, không chứng minh riêng câu "shadows are NOT defects" | đúng | Nhận | §4 A diễn giải · luật báo cáo |
| W7 (P1-B) | M0: giữ 15 cặp ngẫu nhiên, **ghi mapping cặp → task**, báo kết quả **theo cặp** ngoài tổng phút; 30 ảnh / 1 người → **INCONCLUSIVE ≠ không có lợi ích** | ghi mapping: rẻ → nhận. Thời gian **theo cặp** cần giờ từng ảnh — trái Andy #1698 (tự xem đồng hồ theo task) → báo theo cặp chỉ cho số không cần đồng hồ (ADD / DELETE / vết bỏ sót) | Nhận một phần | §4 B |
| W8 (P1-C) | Anchors: không dùng ảnh GT3, không dùng nhãn gold, ghi **chính xác anchor IDs**; lớp không có anchor (discoloration) → **`unsupported_class` / uncertain**, không ép chọn lớp khác | ID: đã có (`anchor_ids`). **`unsupported_class` chưa có** (V0 FID) | Nhận | §2 trạng thái quy tên · §5 test |
| W9 | Số học: 54 + 40 + 18 + 3 + 4 + 1 = 120 · + 2 = 122 · 15 × 2 = 30 · 6 × 5 = 30 · 2 × 24 = 48 lượt — **đúng**; 0,6 USD là dự toán | Claude tính lại: đúng | Ghi nhận | — |
| W10 | v1.1 hơn v1.0 **10 box** — chưa có bằng chứng là vết độc lập, không trùng → **kiểm ở S1** | đúng — chưa kiểm (CA-055 chỉ đếm) | Nhận | §3.0 S1 kiểm |
| W11 | Duyệt theo phần: S1–S3 · S4 · validator · `stage0_e2e.py` + test = **GO** · EXP-053 = GO sau 4 P0 · M0 = GO sau khoá nguồn + cách đo · Stage 2 = **chờ nhãn train được kiểm + kế hoạch đánh giá riêng** · "pipeline đạt hiệu quả trên khách mới" = **chưa đủ bằng chứng** | khớp; "kế hoạch đánh giá riêng Stage 2" chưa ghi | Nhận | §3.3 · luật báo cáo |

**Dò lại GPT r1 (`gpt.md`) theo CA-056** — 2 ý còn sót sau X1–X18: **Z1** Q6 ghép cặp theo **ánh sáng / bóng** (v0.5 chỉ còn "cùng video, số vết") · **Z2** Q6 **thứ tự D / M ngẫu nhiên có cân bằng** (v0.5 cố định D → M → …). Các ý khác của GPT r1 đã có (bảng §2c cột "Đưa vào" + X1–X18).

**Sửa ở FID v0.9:** W2 (định vị chính trên v1.2 — chờ Andy xác nhận đổi QĐ 120 (5)) · W3 hai chế độ oracle / predicted-box · W4 luật N3 + ngân sách nháp · W5 trạng thái ô 5 hai thời điểm · W6 · W7 (mapping cặp → task) · W8 `unsupported_class` · W10 kiểm 10 box ở S1 · W11 Stage 2 kế hoạch riêng · Z1 · Z2.

## 3. Kết luận + việc
- **ĐÃ sửa FID-018 → v0.2 (Andy #1682 "ok") + Class Card v2.1 trong `configs/projects/linevue.project.yaml`:** (1) Class Card v2.1 thêm `boundary_examples` · `severity` · `status` / `approved_by` (G1, đúng FID-016) · (2) alias mơ hồ → cờ người chọn (G5) · (3) D1 / D2 làm trong task **không hiện nháp**; giữ hình học GT3 v1.1, box thêm tách thành lớp phụ, báo hai số hình học / lớp (G9) · (4) **ô 5 quyết theo gộp** + giờ công; theo lớp chỉ mô tả; "≥ 50 % mask" = tín hiệu phụ (G8, G10) · (5) lô M0 **xen kẽ M / D theo ảnh** + đếm thao tác, vết người thêm, chất lượng cuối (G8) · (6) thêm nguồn N3 = GPT ∪ S4 + S5 (P9) · (7) EXP-052 không chặn lô M0 (G11) · (8) chỉ số báo nhầm trên bóng (G7).
- **GPT (§2c, v0.5) → FID-018 v0.3 (DRAFT, chờ Andy duyệt):** (1) Class Card thêm tầng 0 metadata (`customer_id`, `ontology_version`) + trường tuỳ chọn (`sensor_modality` / `observable_evidence`, tiêu chí có / không, `anchor_ids`, `box_policy` = DEC-001, `ignore_policy` / `uncertain_policy`) (T1 / T2 / T10) · (2) trạng thái quy tên `needs_visual_classification` (T6) · (3) nguồn **N0 Qwen A11_vote2** + **N1c danh sách đóng** tuỳ chọn (T4 / T19) · (4) GT3 v1.2: rà cả 24 ảnh mọi lớp, sổ thay đổi tách `ontology` / `missed`, GT3 = thước dev khoá (T15 / T16) · (5) **D5 tập xác nhận** khác video, ưu tiên ảnh lành (T17) · (6) lô M0 = **15 cặp ghép ngẫu nhiên**, kiểm toàn ảnh, chỉ số chính phút / ảnh hoàn tất, có INCONCLUSIVE (T12 / T13) · (7) OBB kiểm riêng + CVAT round-trip (T22) · (8) tiêu chí nghiệm thu 8 nhóm (T23) · (9) đường K anchors trong EXP-052 (T8).
- Báo cáo tổng hợp 3 tư vấn: [LVL-RPT-029](../reports/LVL-RPT-029_20261024_TONG_HOP_3_TU_VAN_FID018/README.md).
- **Pilot gửi lại (§2d, v0.6):** duyệt để thực hiện; thêm R2 / R3 / R4 (không tuyên bố A > B · trần do recall · ô 5 thêm recall).
- **Cross-check (§2e, v0.6):** 18 chỗ sót / lệch X1–X18 → **FID-018 v0.7**. Đủ 3 tư vấn — không còn chờ.
- **Grok gửi lại + dò lại từng ý Grok (§2f, v0.7):** Grok r2 "đủ để APPROVED, không cần vòng phản biện thêm" · v0.7 **vẫn sót 3 ý Grok r1** (Y1 số Hydro lạc quan · Y2 thiếu bước gom nhãn trước train · Y3 F1 IoU 0,3 thấp do box mảnh) + K4 luật báo cáo → **FID-018 v0.8**.
- **GPT gửi lại (§2g, v0.8):** CONDITIONAL APPROVAL — 4 sửa P0 (định vị chính trên v1.2 · chấm predicted-box end-to-end · luật gộp N3 + ngân sách nháp · trạng thái ô 5 hai thời điểm) + 3 P1 + kiểm 10 box v1.1 + dò lại GPT r1 (Z1 / Z2) → **FID-018 v0.9**. Cả 3 AI: không cần vòng phản biện thêm.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **P2 (Pilot) "S4 + S5 tăng sau làm sạch B1 / B2":** B1 / B2 đã đo KHÔNG ĐẠT (EXP-046 §4h–§4i).
- **P10 (Pilot) "S4 / S5 bắt spaced strand cao → bất thường cấu trúc":** vòng tròn (gold v1 spaced do bản đồ đề xuất) — lần 2 (CONS-039 §4 P14).
- **P1 số F1 theo số box:** ước không nguồn (V3) — không dùng làm mục tiêu.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-24 | DONE — đủ 3 AI × 2 vòng, FID-018 v1.0 APPROVED (Andy #1704 "duyệt all", QĐ 121) |
| v0.8 | 2026-10-24 | Andy #1703 "đặc biệt gpt đọc chưa?": chép `LVL-CONS-041/gpt_r2.md` (bản 23:05:47, sha256 khớp) · §2g 11 ý W1–W11 (4 P0 nhận — W2 chờ Andy xác nhận vì đổi QĐ 120 (5); W7 nhận một phần) + dò lại GPT r1 → Z1 / Z2 → FID-018 v0.9 |
| v0.7 | 2026-10-24 | Andy #1702 "đọc kỹ lại cross check từng tư vấn GROK.md": chép `LVL-CONS-041/grok_r2.md` (sha256 khớp) · §2f Grok r2 K1–K7 (nhận hết) + **dò lại từng ý Grok r1** → 3 sót Y1–Y3 + luật báo cáo → FID-018 v0.8 |
| v0.6 | 2026-10-24 | Andy #1701 "bản claude fid còn sót nhiều quá. đọc kỹ lại cross check …": chép `LVL-CONS-041/pilot_r2.md` (sha256 khớp) · §2d Pilot r2 6 ý (đúng FID-018; nhận cả 6) · **§2e cross-check 4 bản trả lời với FID v0.6 — 18 chỗ sót / lệch** → FID-018 v0.7 |
| v0.5 | 2026-10-24 | Andy #1688 "tiếp tục đánh giá tư vấn bổ sung vào fid … GPT.md": chép nguyên văn `LVL-CONS-041/gpt.md` (sha256 khớp) · §2c 23 ý — GPT trả lời đúng Q1–Q9 (APPROVE WITH REVISION); nhận 21, 2 nhận có điều kiện / một phần (T4 P2 tuỳ chọn · T23 trừ mask IoU) · bảng so 3 tư vấn · §3 chín sửa cho FID-018 v0.3 · RPT-029 |
| v0.4 | 2026-10-24 | Andy #1681 "đánh giá GROK.md": chép nguyên văn `LVL-CONS-041/grok.md` (sha256 khớp) · §2b 13 ý — Grok trả lời đúng Q1–Q9; nhận cả 13 (G2 / G4 ghi nhận V3) · §3 tám sửa đề xuất cho FID-018 v0.2 |
| v0.3 | 2026-10-24 | Andy #1680 "đánh giá Pilot.md": chép nguyên văn `LVL-CONS-041/pilot.md` (sha256 khớp) · §2a 13 ý — **Pilot trả lời bộ câu hỏi cũ, không phải Q1–Q9 CONS-041**; nhận P5 / P9 / P11 / phần P1 / P6 / P12 · không nhận P2 / P10 / số P1 |
| v0.2 | 2026-10-24 | Andy #1679 "request theo quy trình phải nêu đầy đủ tình huống": viết lại §1 tự đủ — A đề bài 3 slide · B ràng buộc · C dữ liệu (140 ảnh người xét, thư mục không đáng tin) · D đã thử · E quyết định đã có · F thiết kế FID-018 · G đã hỏi trước (C6) · H 9 câu hỏi |
| v0.1 | 2026-10-24 | Soạn câu hỏi (Andy #1678 "viết tôi consultation") — phản biện FID-018 trước khi duyệt |
