# LVL-CONS-023 — Phản biện LVL-FID-007 v0.1 (Stage 2: train model pre-label → nháp box + mask → train lại → chỉ giữ nếu tốt hơn trên gold), kèm kết quả đến 2026-10-12 23:30 (EXP-003 lượt 2 xong + bảng E6)
ID: LVL-CONS-023 | Version: v1.2 | Status: DONE | Date: 2026-10-12
Liên quan: [LVL-FID-007 v0.1](../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) · EXP-002 / 003 / 004 · FID-005 / 006 / 009 · LVL-RPT-007 H6 · LVL-CONS-022 · SRS-ST2-001…006
Nguồn được hỏi: GPT · Grok · Pilot — nguyên văn lưu ở `LVL-CONS-023/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)

<!-- Cách gửi (bài học CONS-018): Andy dán NGUYÊN §1 dưới đây, rồi dán TOÀN VĂN
     docs/features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md ngay sau, trong CÙNG tin nhắn,
     và ĐÍNH KÈM experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/report_v1.3.docx (báo cáo SAM 3 + bảng E6).
     Dữ liệu nói tới là dataset CÔNG KHAI (Hydro-Québec CableInspect-AD). Số Auto_Label là dự án nội bộ trước,
     không có dữ liệu khách. Andy #322 (2026-10-12). -->

## 1. Câu hỏi (dán nguyên phần này cho AI, kèm toàn văn LVL-FID-007 ngay sau)

> **Kèm theo ngay dưới đây:** toàn văn `LVL-FID-007 v0.1` — thiết kế Stage 2 đang hỏi — và tệp đính kèm `LVL-EXP-003 report_v1.3.docx` (kết quả SAM 3, bảng E6). Đọc hết trước khi trả lời. Nếu không thấy nội dung, nói rõ và chỉ trả lời dựa trên mục A–E.

### A. Đề bài gốc (slide của trưởng dự án, 09/10/2026 — nguyên văn phần liên quan)
LineVue: công cụ **gán nhãn ảnh cho nhiều khách hàng công nghiệp**, mỗi khách một dự án, tự khai lớp; **dữ liệu khách không gộp**.
**Slide 1 — Cold start:** Define class → Build gold set (*"People label a small set; it is never trained on"*) → VLM finds items (*Boxes or points; Qwen locally; GPT only if data is public*) → SAM 3 makes masks (*Box prompt → mask → OBB*) → Good enough? (*score drafts on the gold set*).
**Slide 2 — Stage 1:** next batch → VLM → SAM 3 → people fix drafts in CVAT → *"Enough labels to train? e.g. [ ] images"*.
**Slide 2 — Stage 2 (đối tượng của FID-007):** *"Train model v1 — On all verified labels"* → *"Model drafts — Pre-label model: boxes and masks"* → *"People verify — Fix drafts in CVAT; labels saved"* → *"Retrain due? — N new labels since last train"* → NO: *"next batch, repeat Stage 2"* · YES: *"Retrain — Kept if better on the gold set"*.
**Slide 3 — Phase 1:** GPT test (~50 ảnh), Qwen tại chỗ, pipeline **một người dùng**.
Slide **không** cho số N, không cho luật "better", không cho model cụ thể.

### B. Dữ liệu thử (chưa có dữ liệu LineVue) — hydro_sim từ Hydro CableInspect-AD (CC BY-NC-SA 4.0, model train trên đó **chỉ dùng nội bộ**)
- 4.798 khung từ 18 video, 3 cáp, 7 lớp lỗi; 3.864 box + 976 mask chuyên gia; 193 lỗi vật lý.
- Phép chia LVL **v3** theo lớp, theo đơn vị lỗi (70 / 15 / 15): **TRAIN 3.296** · VAL 496 · TEST 657 · vùng đệm loại 349 khung.
- **Gold v1** = 289 khung lấy từ VAL v3, 494 box (60 khung sạch); gold chỉ để chấm, không train.
- **Vì sao không train trên phép chia train gốc của Hydro (2.514 khung):** 197 / 289 khung gold v1 nằm trong train gốc (val gốc 20 · test gốc 45 · loại 27) → train trên đó = train lên gold. Stage 2 trên hydro_sim train **chỉ TRAIN v3** (gồm 20 khung DEV dùng để thử prompt).
- TRAIN v3 có mask chỉ ở **454 khung (644 mask)**; phần còn lại chỉ có box.
- Máy: Windows 11, **RTX 2060 6 GB**; `rfdetr` 1.8.3 (code Apache-2.0, có biến thể RF-DETR-Seg NANO…LARGE); Mask2Former `swin-tiny-coco-instance` có trong cache, licence trọng số chưa kiểm.

### C. Kết quả đến lúc này — trên gold v1, model zero-shot (chưa train), F1 @ IoU 0,3
| | Qwen3-VL 2B | Qwen3-VL 4B |
|---|---|---|
| **Box** (EXP-002) F1 gộp [KTC 95 %] | 33,3 [20,4–38,8] | 30,5 [17,6–36,6] |
| Box đúng / thừa / sót | 211 / 561 / 283 | 179 / 501 / 315 |
| Recall box lỗi dài / mảnh (long scratch · spaced · bent) | 0,8 · 3,2 · 4,8 % | 3,4 · 3,2 · 0 % |
| **Điểm** (EXP-004; điểm trúng = nằm trong box gold — luật dễ hơn box) F1 [KTC 95 %] | 26,0 [13,9–31,4] | 21,4 [11,8–25,8] |
| Điểm đúng / thừa / sót · P · **R** | 304 / 1.540 / 190 · 16,5 · **61,5** | 343 / 2.372 / 151 · 12,6 · **69,4** |
| Recall điểm theo lớp (bent · broken · crushed · deposit · long scratch · spaced · welded) | 57,1 · 36,2 · 58,8 · 32,9 · **9,2** · **6,5** · 92,6 | 42,9 · 52,2 · 64,7 · 58,9 · **12,6** · **16,1** · 85,2 |
| Tốc độ / VRAM | — | 2,65 s / lượt (trung vị), đỉnh 3.576 MB, NF4 4-bit |

**Box F1 theo lớp** (EXP-002, cùng gold v1; số "gộp" ở trên coi 7 lớp = 1 lớp "lỗi"): 2B / 4B — welded 9,9 / **48,9** · broken 17,9 / 19,1 · deposit 14,7 / 14,0 · crushed 5,4 / 5,6 · spaced 1,9 / 1,9 · long scratch 0,5 / 2,0 · bent 0,6 / 0,0. **Điểm F1 theo lớp** (EXP-004) 2B / 4B — welded 27,9 / **80,7** · broken 14,0 / 26,9 · deposit 13,8 / 22,1 · crushed 12,0 / 13,5 · bent 7,9 / 8,7 · long scratch 5,4 / 7,4 · spaced 7,0 / 2,7. Gold mỗi lớp chỉ **1–5 nhóm đơn vị** → số theo lớp chỉ mô tả.

**SAM 3 — EXP-003 lượt 2 (XONG 2026-10-12 23:09; 0 mask invalid, 0 lỗi nhánh SAM; lặp lại 20 / 20 mask trùng 100 %; đỉnh VRAM 1,13 GB, 0,38 s / ảnh)**

*Tầng (a)* — gợi ý **lý tưởng** lấy từ nhãn chuyên gia, 379 mask trên khung TRAIN v3. IoU mask so mask chuyên gia, trung bình [KTC 95 %, bootstrap cụm theo lỗi vật lý]:
| Lớp (mask · lỗi) | box chuyên gia | box bao sát mask (oracle) | 1 điểm (oracle) | SAM 3 − lấp đầy box |
|---|---|---|---|---|
| welded strand (49 · 9) | 0,70 [0,60–0,77] | 0,77 | 0,44 | +0,14 [0,05–0,22] |
| deposit (60 · 25) | 0,62 [0,52–0,72] | 0,71 | 0,49 | +0,20 [0,12–0,29] |
| broken strand (60 · 15) | 0,61 [0,52–0,69] | 0,77 | 0,55 | +0,31 [0,22–0,39] |
| crushed (60 · 16) | 0,49 [0,39–0,61] | 0,55 | 0,23 | +0,21 [0,11–0,31] |
| long scratch (60 · 15) | 0,40 [0,26–0,55] | 0,43 | **0,11** | +0,26 [0,13–0,41] |
| bent strand (30 · 7) | 0,36 [0,27–0,43] | 0,57 | **0,18** | +0,02 [−0,05–0,09] |
| spaced strand (60 · 37) | 0,28 [0,23–0,34] | 0,38 | **0,18** | +0,08 [0,01–0,15] |
→ Lỗi gọn khá (0,61–0,70); **lỗi dài / mảnh kém kể cả với box bao sát (oracle)**. Một điểm kém box ở 5 / 7 lớp (KTC < 0): luật "mask điểm số cao nhất" hay chọn mask **cả sợi cáp**. Box bao sát > box chuyên gia ở mọi lớp → box chuyên gia vẽ riêng, lệch mask một phần.

*Tầng (b)* — box **Qwen** (EXP-002) → SAM 3 → box suy từ mask, chấm trên gold v1. Hiệu **F1 box-từ-mask − F1 box Qwen** ở IoU 0,3 / 0,5 / 0,7, mọi lớp, cả 2B và 4B: **−2,5 … +1,7 điểm**, mọi KTC chứa / chạm 0 → **SAM 3 không sửa được nháp**; nút thắt là **bước tìm vật** (SAM 3 chỉ nhận box Qwen: không tìm được vật bỏ sót, không loại được box thừa). Mask trên khung gold có mask (chỉ mô tả, 1–4 đơn vị / lớp), IoU tốt nhất trung vị 2B / 4B: welded 0,54 / 0,54 · broken 0,53 / 0,54 · crushed 0,27 / 0,53 · deposit 0,18 / 0,17 · spaced 0,02 / 0,02 · long scratch 0,00 / 0,01 · bent 0,03 / 0,03.

*Bảng E6 (quyết "Good enough?" từng lớp — Andy chưa quyết)*, gợi ý của Claude: **welded** thử YES (điểm 4B F1 80,7 + SAM 3 0,70; gold chỉ 1 đơn vị có mask) · **deposit, broken** NO tạm (mask khá, tìm vật yếu) · **crushed, long scratch, bent, spaced** NO (người gán từ đầu). → Với gần hết lớp, **Stage 1 sẽ là người gán từ đầu**, nên **model Stage 2 (FID-007) là nguồn nháp chính** của dự án — đây là lý do FID-007 quan trọng. Chi tiết + hình: báo cáo `LVL-EXP-003 report_v1.3.docx` (đính kèm).

**Mốc model CÓ TRAIN** (dự án trước Auto_Label, cùng dataset, train trên train gốc 2.514 khung, chấm trên val gốc 579 khung = G-579, tách khỏi train gốc): RF-DETR full **80,5** · YOLO11n full 78,3 · RF-DETR **44 ảnh / lớp** 77,1 / 73,7 / 72,5 (3 seed) · YOLO11n 44 / lớp 67,5 / 66,8 / 71,1 · so với zero-shot Qwen3-VL-2B 30,6 · GPT-6 74,4 (API). Bài học Auto_Label: mask Mask2Former lỗi dài IoU TB 0,476, chỉ 42,5 % lỗi dài phủ ≥ 90 % chiều dài; train có trọng tâm cho lỗi dài **không cải thiện**; dao động giữa seed lớn hơn hiệu ứng.

### D. Tóm tắt FID-007 v0.1 (bản đầy đủ dán kèm)
Train chỉ trên nhãn đã duyệt thuộc TRAIN; kiểm rò gold / TEST bằng hash trước mỗi lần train; train-val nội bộ tách từ TRAIN theo đơn vị (không dùng gold); pretrain chỉ trọng số công khai qua cổng licence; **RF-DETR-Seg** đề xuất cho v1 (một model ra box + mask), so với RF-DETR box + SAM 3 và Mask2Former; mỗi lượt train có `model_id` + hồ sơ tái lập; "đến hạn" = đếm nhãn mới theo lớp (ảnh + đơn vị), ngưỡng N chưa có → đề xuất từ đường học 10 → 200 ảnh / lớp; ô 16: so ứng viên với model đang dùng trên gold `decision`, cùng hash gold, luật đề xuất "gộp tốt hơn **và** không lớp nào giảm quá δ; ngang / không chắc → giữ model cũ"; model v1 so với nháp Stage 1 (VLM + SAM 3); ghi sổ mỗi lần đọc gold. Kế hoạch hydro_sim: kiểm licence → thử khô đo VRAM → train full TRAIN v3 → đường học → so phương án mask cho lỗi dài → mô phỏng vòng Stage 2.

### E. Câu hỏi
- **Q1 — Luật "Kept if better on the gold set".** Gold v1 nhỏ (289 khung, số lỗi vật lý mỗi lớp 2–12 đơn vị). Luật "gộp tốt hơn + không lớp nào giảm quá δ; không chắc → giữ cũ" có hợp lý không? Nên chọn δ, khoảng tin cậy (bootstrap theo đơn vị?), kiểm định cặp (cùng ảnh, hai model) thế nào để **không giữ nhầm model kém** và **không chặn mãi model tốt hơn** khi gold nhỏ?
- **Q2 — Dùng gold lặp lại ở ô 16.** Mỗi lần train lại đều chấm gold để quyết giữ → gold dần thành tập chọn. Với gold nhỏ, có cách nào thực tế để giới hạn (số lần dùng, tách gold `decision` / holdout, đổi một phần gold theo thời gian) mà vẫn đúng slide *"never trained on"* và *"Kept if better on the gold set"*?
- **Q3 — Model v1 so với gì.** v1 không có model trước. So với nháp Stage 1 (VLM điểm / box + SAM 3) trên gold có công bằng không, khi hai bên ra kiểu đầu ra khác nhau (điểm vs box + mask)? Đề xuất chỉ số chung (box F1, mask IoU, thời gian sửa?). **Theo bảng E6, 6 / 7 lớp có thể không có nháp Stage 1 (người gán từ đầu)** — khi đó v1 nên so với gì để "kept if better" có nghĩa?
- **Q4 — Train segmentation khi mask thiếu.** TRAIN v3 có box cho mọi lỗi nhưng mask chỉ ở 454 / 3.296 khung. Với RF-DETR-Seg / Mask2Former: train seg chỉ trên khung có mask, hay train box cho mọi khung + loss mask chỉ khi có mask (thư viện có hỗ trợ không?), hay sinh mask giả (SAM 3) cho phần còn lại — **với kết quả SAM 3 ở mục C** thì mask giả cho lỗi dài có làm hỏng model không?
- **Q5 — N ("N new labels since last train") và cách train lại.** Đếm theo ảnh hay theo **đơn vị lỗi độc lập**? Ước N từ đường học (10 → 200 ảnh / lớp, ≥ 2 seed) như FID-007 §3.6 có đúng hướng không? Train lại **từ đầu** (từ pretrain công khai) hay **tiếp từ model trước** — rủi ro / chi phí mỗi cách?
- **Q6 — Chọn model cho lỗi dài / mảnh trên GPU 6 GB.** RF-DETR-Seg vs Mask2Former vs RF-DETR box + SAM 3 (mục C cho thấy SAM 3 kém với lỗi dài kể cả gợi ý lý tưởng). Có lựa chọn nào tốt hơn cho vết dài / khe giữa sợi (2024–2026)? **Nêu nguồn cụ thể** (bài báo / repo, năm, kết quả), không chắc thì nói không chắc.
- **Q7 — Kế hoạch thử trên hydro_sim (FID-007 §3.7).** Train full TRAIN v3 bằng **nhãn chuyên gia** (chưa qua người sửa CVAT) chỉ đo **trần** của model. Thứ tự bước 0–5 có hợp lý không? Thiếu phép đo nào để kết luận được cho LineVue (dữ liệu khách khác Hydro)?
- **Q8 — Licence + rò rỉ.** Kiểm rò bằng hash nội dung ảnh + `unit_id`, perceptual hash chỉ cảnh báo — đủ chưa với ảnh từ video (khung kề gần trùng)? Licence trọng số RF-DETR (code Apache-2.0, trọng số tải riêng) và Mask2Former (Meta) — cần kiểm gì trước khi giao model cho khách?
- **Q9 — Pretrain bằng dataset công khai cùng ngành.** Ngoài trọng số công khai (COCO), có nên pretrain / train thêm bằng dataset công khai cùng ngành (vd ảnh dây cáp / đường dây khác, licence cho thương mại) trước ô 12 không? Dự án trước thấy chỉ +1,5 F1 và không ổn định giữa seed. Thiết kế thử thế nào (≥ 3 seed, so có / không), kiểm rò gì, và khi nào **không** nên dùng (lớp khác định nghĩa, khác miền ảnh)?
- **Q10 — Chỗ chúng tôi có thể đang sai.** Nói thẳng: thiết kế Stage 2 có chỗ nào sai so với slide, hoặc lặp lại hướng Auto_Label đã thất bại (mục C, bài học Auto_Label)?

**Trả lời theo khuôn, mỗi Q:** Quan điểm · Lý do · Nguồn (link, trang) · Độ tin cậy (cao / vừa / thấp). **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai. Không chắc thì nói không chắc; không bịa nguồn, không bịa số.

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 đo lại / V1 đọc nguồn / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| tổng | Pilot | Stage 1 = bước tạo dữ liệu train (bootstrapping), Stage 2 mới tạo giá trị | Khớp bảng E6 gợi ý (6 / 7 lớp NO) — V0 số EXP-002 / 003 / 004; Andy chưa quyết E6. Lưu ý: bảng so của Pilot đặt Qwen (gold v1) cạnh RF-DETR 80,5 (**G-579, tập khác**) | Nhận (có điều kiện E6) | FID-007 phần đầu |
| Q1 | Pilot | δ không cố định; model mới thắng khi KTC mới **tách** KTC cũ | Ý đúng (bất định phụ thuộc số đơn vị). Cách "hai KTC không chồng" quá khắt khe khi so **ghép cặp** cùng ảnh (V3, thống kê chuẩn) → dùng **KTC của hiệu Δ ghép cặp**, bootstrap theo đơn vị; lớp < 5 nhóm không phủ quyết (Andy #70) | Một phần | §3.5, Q1, T8 |
| Q2 | Pilot | Mốc = "Best Stage 1 baseline", không chỉ box Qwen | Đúng; nhưng **điểm** chấm "trong box" ≠ box F1 → mốc chỉ gồm nháp **có box** (box Qwen, box-từ-mask SAM 3) | Nhận, sửa phạm vi | §3.5, Q2 |
| Q3 | Pilot | Một model nhiều lớp (193 lỗi, dễ học thuộc) | Đã có trong v0.1 | Đã có | Q3 |
| Q4 | Pilot | Không pseudo-mask toàn bộ; detection mọi khung + mask loss chỉ chỗ có mask | **V0:** TRAIN 454 khung đủ mask / 1.793 khung có lỗi, 0 khung mask một phần; `rfdetr` 1.8.3 biến vật thiếu mask thành **mask 0** (`coco.py` 170–172), **mask loss mọi vật** (`criterion.py` 442–543) → "mask loss chỉ chỗ có mask" **không có sẵn**. Thay bằng **hai nhánh**: box trên toàn TRAIN, mask trên 454 khung đủ mask + khung sạch | Nhận ý, đổi cách làm | §3.2, Q7, T10, R2 |
| Q5 | Pilot | Đếm đơn vị độc lập, không đếm khung | Đã có (§3.5, FID-009) | Đã có | — |
| Q6 | Pilot | Lỗi dài: SAM 3 kém kể cả box oracle → vấn đề ở segmentation; không kỳ vọng RF-DETR-Seg tự giải | V0 EXP-003 tầng (a) (long 0,43 · spaced 0,38 với box bao sát); nhưng tầng (b) cho thấy **tìm vật cũng kém** (Recall box 0,8–4,8 %) — cả hai | Nhận | §3.2, R3 |
| sai | Pilot | Sai lớn nhất: giả định "mask tốt = Stage 2 tốt"; nên tối ưu **detection** trước | Hợp số EXP-003 + Auto_Label (CONS-022 §1 B); slide vẫn bắt nháp mask (SRS-ST2-002) → giữ mask nhưng **cổng giữ xét box** | Nhận | phần đầu, §3.2, §3.5, Q8 |
| + | Pilot | Điểm Qwen = tín hiệu vị trí → điểm → RF-DETR-Seg / dựng hình học, cho lỗi dài | Ngoài phạm vi FID-007 (ghép nhiều nguồn = FID-010 / H7); RF-DETR không nhận điểm làm gợi ý (V3) | Chuyển FID-010 | — |
| Q1 | Grok | Luật gộp + δ (3–5 điểm F1, chốt trước) + kiểm định cặp; KTC chồng → giữ cũ | Cùng hướng v0.2 (KTC hiệu ghép cặp). δ 3–5 điểm **không nguồn** → không thêm | Một phần | Q1 (giữ v0.2) |
| Q2 | Grok | Tách gold decision / holdout; giới hạn số lần đọc decision (5–8) rồi làm mới một phần, giữ bản cũ | Ý đúng (ADD-05 đã có); số 5–8 không nguồn → biến `gold_decision_max_reads`, Andy chốt số | Nhận, số để Andy | §3.5, Q9, T9 |
| Q3 | Grok | Lớp NO: so với "không có nháp"; v1 phải chứng minh giảm công sửa | Nhận: tách "giữ model" (gold) với "bật nháp cho lớp" (đo thời gian FID-006 §3.4) | Nhận | §3.5, Q10, T11 |
| Q4 | Grok | Box mọi khung + mask loss chỉ khi có mask; RF-DETR-Seg / Mask2Former "thường hỗ trợ ignore" | **SAI với `rfdetr` 1.8.3 (V0)**: vật thiếu mask → mask 0 + loss mọi vật. Mask2Former chưa kiểm. Giữ cách hai nhánh v0.2 | Không nhận phần "hỗ trợ sẵn" | §3.2 (giữ) |
| Q5 | Grok | Đếm đơn vị; train lại **từ pretrain công khai**, không train tiếp | Nhận phần train lại (tái lập, không tích luỹ sai) | Nhận | §3.3 |
| Q6 | Grok | Chưa có model vượt trội có nguồn cho vết dài / 6 GB → đo ở bước 4 | Khớp; Grok tự nói thiếu nguồn | Đồng ý | §3.7 bước 4 |
| Q7 | Grok | Thiếu đo công sửa nháp Stage 2; train ít nhất 1 lần trên nhãn người sửa | Nhận | Nhận | §3.7 bước 6, 7 |
| Q8 | Grok | Hash + unit_id chưa đủ với video; perceptual hash cảnh báo + vùng đệm khung | Vùng đệm 5 khung đã có (`hydro_sim.project.yaml` `buffer_frames: 5`, V0) | Đã có | — |
| Q9 | Grok | Pretrain dataset công khai: thận trọng, ≥ 3 seed, "chấm trên gold" | Nhận thiết kế; **không** chọn trên gold (thành tập chọn) → chọn trên train-val, gold chấm một lần cuối | Một phần | §3.7 bước tuỳ chọn |
| Q10 | Grok | Gánh nặng dồn hết lên Stage 2; luật giữ trên gold nhỏ dễ bảo thủ / không ổn định; metric cuối là công sửa, không phải F1 gold | Nhận hai ý đầu (R1, Q9, Q10). "Công sửa là metric cuối" — slide chốt *"Kept if better on the gold set"* → gold vẫn là cổng **giữ**; công sửa là cổng **dùng nháp** | Một phần | §3.5, T11 |
| + | Grok | Lỗi dài: "model chỉ cho box + người vẽ mask"; làm bước 0–1 trước | Nhận | Nhận | §3.7 bước 6, ghi chú thứ tự |
| tổng | GPT | Duyệt **có điều kiện**: kiến trúc + test không GPU sau khi sửa P0; chưa duyệt tải trọng số, GPU, đổi `active_model` | Hợp lý; tách thành **ba cổng duyệt** | Nhận | FID-007 đầu tài liệu, Q11 |
| Q1 | GPT | KEPT / REJECTED / **INCONCLUSIVE** tách lý do; bootstrap cặp theo đơn vị; ngưỡng cải thiện tối thiểu; không đặt δ cố định bây giờ | Khớp hướng v0.2 (KTC Δ ghép cặp); thêm INCONCLUSIVE + `min_gain` | Nhận | §3.5, T8, Q12 |
| Q2 | GPT | Chỉ chấm gold cho ứng viên cuối đã chọn bằng TRAIN / train-val; ghi lý do; holdout cuối tách riêng; không có số lần tối đa phổ quát | Nhận; holdout cuối = TEST (FID-009); số lần đọc vẫn để Andy chốt (Q9) | Nhận | §3.5 |
| Q3 | GPT | **NO_VALID_BASELINE** cho lớp không có nháp Stage 1; không so trực tiếp box F1 với thời gian sửa | Khớp T11 (Grok); thêm trạng thái | Nhận | §3.5 |
| Q4 | GPT | `mask_unknown` ≠ `verified_no_object`; thí nghiệm B0 / S1 / S2 / S3 (S3 mask giả `pseudo_sam3`, làm sau cùng); phải kiểm đúng `rfdetr` 1.8.3 | Đúng — Claude đã kiểm code (V0: không có sẵn bỏ qua mask) | Nhận | §3.2, T12 |
| Q5 | GPT | Đếm 6 trường, đơn vị là chính; `from_public_pretrain` mặc định, `from_active_model` là nhánh thử cần `parent_model_id` + manifest cộng dồn | Nhận | Nhận | §3.3, §3.5 |
| Q5b | GPT | Đường học là thăm dò; báo theo lớp + seed; mức ít đơn vị = không đủ bằng chứng | Nhận | Nhận | §3.6 |
| Q6 | GPT | RF-DETR-Seg ứng viên đầu, không khoá; thêm baseline crop độ phân giải cao / semantic seg cho vết mảnh; đo phủ chiều dài, độ rộng, mảnh đứt, tràn nền | Nhận; nguồn bài báo GPT nêu (GDALR 2024, SegFormer crack) **chưa kiểm** (V2) | Nhận | §3.2, §3.7 bước 4 |
| Q7 | GPT | Bước 1 kiểm parser / loss với khung chỉ-có-box; phân tầng độ mảnh; độ nhạy độ phân giải; nhiều seed; tách thí nghiệm model / quy trình; pilot trên dữ liệu khách trước khi nói Stage 2 có ích | Nhận | Nhận | §3.7 |
| Q8 | GPT | Thêm kiểm lân cận thời gian + báo cáo rò trước train; licence phải đúng checkpoint; checklist cổng pretrain | Nhận; khuôn = `model_licences.sam3` (V0). Licence GPT nêu: RF-DETR-Seg Apache-2.0 (Roboflow), Mask2Former HF "License: other" — **V2, chưa kiểm** | Nhận | §3.1, §3.2, T4, T13 |
| Q9 | GPT | Pretrain dataset ngoài: nhánh nghiên cứu A / B / C, không mặc định; không chọn tỉ lệ trộn trên gold; "cùng ngành ≠ cùng phân phối" | Nhận | Nhận | §3.7 bước tuỳ chọn |
| Q10 | GPT | 7 rủi ro (luật giữ, một model, không mốc, đếm ảnh, mask thiếu, cổng licence chỉ là metadata, đường học diễn giải quá) + kiểm rò phải ở lớp điều phối | Tất cả đã đưa vào v0.2–v0.4 | Nhận | §3.1, T13 |
| r2 tổng | GPT vòng 2 | v0.4 đúng hướng; duyệt có điều kiện sau 4 P0 + 2 P1; không viết lại; giữ 8 nguyên tắc (không train gold / TEST, không tự đổi `active_model`, …) | Hợp lý | Nhận | FID-007 v0.5 |
| r2 P0-1 | GPT vòng 2 | Mốc Stage 1 chọn trên gold rồi dùng chính gold quyết → đóng băng mốc trước, ghi "chọn trên decision gold", không gọi là đánh giá độc lập | Đúng (v0.2 Claude chỉ nói "mốc khó hơn", chưa nói giới hạn) | Nhận | §3.5 |
| r2 P0-2 | GPT vòng 2 | "F1 gộp" chưa định nghĩa: EXP-002 gộp coi 7 lớp = 1 lớp; phải chốt có xét lớp hay không | **V0:** `score.py:44` số gộp **không xét lớp**; số theo lớp có xét lớp → cổng = box F1 **có xét lớp, gộp vi mô**; không xét lớp báo kèm | Nhận | §3.5, Q13, T8 |
| r2 P0-3 | GPT vòng 2 | Lớp < 5 đơn vị không phủ quyết ≠ đã chứng minh không giảm → `INSUFFICIENT_CLASS_EVIDENCE`; giữ model cấp ứng viên, bật nháp cấp lớp | Nhận | Nhận | §3.5, T8 |
| r2 P0-4 | GPT vòng 2 | Hai nhánh mà T6 đòi box + mask mỗi vật → phải có hợp đồng ghép; provenance tách | Nhận: box chính nhánh box, mask ghép Hungarian (ngưỡng chọn trên train-val), không ghép được → `draft_mask_status = none` | Nhận | §3.2, T6 |
| r2 P1-1 | GPT vòng 2 | T14 cô lập dữ liệu khách (manifest 1 `project_id`, namespace, không khởi tạo từ model dự án khác) | Nhận; `ProjectStore` đã chặn đường dẫn ngoài dự án (kiến trúc §5 luật 3) — thêm test ở tầng Stage 2 | Nhận | T14 |
| r2 P1-2 | GPT vòng 2 | Model nhiều lớp khi chỉ vài lớp ENOUGH_LABELS: train lớp nào, lớp khác dự đoán thử không, không chuyển cả dự án | Train mọi lớp có nhãn đã duyệt (FID-006 checklist đủ lớp → nhãn đủ theo khung); chỉ lớp ENOUGH_LABELS → STAGE2; lớp khác dự đoán nội bộ, không hiện nháp | Nhận | §3.4, Q14 |
| r2 + | GPT vòng 2 | `min_gain`, `gold_decision_max_reads` không quyết sau khi xem kết quả; thiếu → từ chối chấm | Nhận: bắt buộc, không mặc định | Nhận | §3.5, Q9, Q12 |
| r2 tổng | Grok vòng 2 | v0.4 **đủ điều kiện duyệt cổng (1) thiết kế**; "bản tốt nhất có thể hiện nay"; làm test T1–T13 rồi bước 0 + 1 | Grok xét **v0.4**, chưa thấy v0.5 (4 P0 của GPT vòng 2); không ý nào mâu thuẫn v0.5 | Đồng ý | — |
| r2 Q9 | Grok vòng 2 | `gold_decision_max_reads` bắt đầu thấp 5–6 | Không nguồn → ghi làm gợi ý; Andy chốt số | Ghi nhận | Q9 |
| r2 Q12 | Grok vòng 2 | `min_gain` = 0 hợp lý | Khớp đề xuất v0.5 (bắt buộc khai, đề xuất 0) | Đồng ý | Q12 |
| r2 khác | Grok vòng 2 | `from_active_model` giữ là nhánh thử; pretrain dataset ngoài chỉ mở khi có thẻ DS + licence + Andy đồng ý; INCONCLUSIVE sẽ thường gặp vì gold nhỏ | Khớp v0.4 / v0.5 | Đồng ý | — |

## 3. Kết luận + việc
- **Cả ba nguồn đồng ý:** chỉ train trên TRAIN đã duyệt, kiểm rò hash, cổng licence, không pseudo-mask SAM 3 cho lỗi dài, đếm theo đơn vị độc lập, một model nhiều lớp làm điểm bắt đầu, làm bước 0 → 1 trước.
- **Điểm mới quan trọng nhất (Pilot + EXP-003):** Stage 2 là nguồn nháp chính nếu E6 phần lớn NO → **box là cổng giữ, mask là đầu ra phụ**.
- **Kiểm bằng code (Claude, V0):** `rfdetr` 1.8.3 không bỏ qua mask thiếu → hai nhánh box / mask; câu của Grok "thường hỗ trợ ignore" sai với bản đang cài.
- **Đã đưa vào [FID-007 v0.4](../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md)** (v0.2 Pilot · v0.3 Grok · v0.4 GPT). Andy duyệt §6 Q1–Q14 (Q9 số lần đọc gold, Q12 `min_gain` cần Andy chốt số).
- **GPT vòng 2 (`gpt_r2.md`) xét v0.4:** duyệt có điều kiện → 4 P0 + 2 P1 đã đưa vào **FID-007 v0.5** (bản trình duyệt cuối). Andy duyệt v0.5 + chốt Q9 / Q12.
- **Grok vòng 2 (`grok_r2.md`) xét v0.4:** đủ điều kiện duyệt thiết kế, không đòi sửa; gợi ý Q9 5–6 (không nguồn), Q12 = 0. **Hai nguồn vòng 2 không mâu thuẫn** → FID-007 v0.5 là bản trình duyệt cuối.
- **Việc sau khi duyệt:** code `stage2.py` + test T1–T13 không GPU → bước 0 (kiểm licence checkpoint đúng bản 1.8.3, Mask2Former) → bước 1 thử khô (README EXP, Andy cho GPU).

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **"KTC mới phải tách KTC cũ" (Pilot):** quá khắt khe khi so ghép cặp trên cùng ảnh → dùng KTC của hiệu Δ.
- **δ cố định 3–5 điểm F1 (Grok):** không nguồn; GPT cũng khuyên chưa đặt δ cố định.
- **"RF-DETR-Seg / Mask2Former thường hỗ trợ bỏ qua mask loss" (Grok):** sai với `rfdetr` 1.8.3 (V0, `coco.py` 170–172, `criterion.py` 442–543); Mask2Former chưa kiểm.
- **Chọn pretrain dataset ngoài bằng điểm trên gold (Grok Q9):** biến gold thành tập chọn → chọn trên train-val.
- **"Công sửa là metric cuối thay F1 gold" (Grok Q10):** slide chốt *"Kept if better on the gold set"* → gold là cổng **giữ**; công sửa là cổng **dùng nháp** (T11).
- **Điểm Qwen → RF-DETR-Seg (Pilot):** ghép nhiều nguồn thuộc FID-010 / H7, không thuộc FID-007.

## 5. Nguồn số trong §1 (Claude đọc 2026-10-12, V0)
- B: `docs/records/reports/LVL-RPT-004_20261011_LUU_DO_DU_AN/data_tables_v05.json` (`raw`, `v3`, `gold_v1`, `gold_v1.origin_in_old_split`, `train_use`); `rfdetr-1.8.3.dist-info/licenses/LICENSE`; cache HF `models--facebook--mask2former-swin-tiny-coco-instance` (chỉ `config.json` + `model.safetensors`).
- C box: LVL-CONS-022 §1 C (EXP-002 v1.1); box F1 theo lớp: `experiments/LVL-EXP-002_…/results/metrics_qwen3vl_{2b,4b}.json` (`gold_v1.per_class.f1`). SAM 3 lượt 2 đủ: `tier_a.json` (`mask_iou_mean`, `_ci95`, `tight_box`, `point`, `sam_minus_box_fill`) + `tier_b.json` (`sam_helps_box`, `mask_descriptive`) + `RUN_INFO.json` (mã thoát 0, 22:21–23:09); bảng E6: `report_v1.3.docx` §4 (dựng bằng `make_report.py`). C điểm: `experiments/LVL-EXP-004_…/results/metrics_qwen3vl_{2b,4b}.json` (`gold_v1.aggregate`, `per_class.recall`, `perf`). C SAM 3: `experiments/LVL-EXP-003_…/results/tier_a.json` (`per_class.*.box|point.mask_iou_median`, `mask_iou_ge_0.5`) — ghi lúc 22:32, lượt 2 còn chạy tầng (b). Mốc có train: `data_tables_v05.json` → `g579.models`. Bài học Auto_Label: LVL-CONS-022 §1 B (CAL-RPT-018).

## 6. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-12 | Grok vòng 2 (Andy #333): nguyên văn `grok_r2.md` (hash khớp); §2 thêm 4 dòng; §3 ghi kết luận — không đổi FID-007 ngoài gợi ý Q9 |
| v1.1 | 2026-10-12 | GPT vòng 2 (Andy #332 "bản duyệt cuối"): nguyên văn `gpt_r2.md` (hash khớp); §2 thêm 8 dòng (r2); §3 ghi kết luận vòng 2 → FID-007 v0.5 |
| v1.0 | 2026-10-12 | **DONE** — nguyên văn `LVL-CONS-023/pilot.md`, `grok.md`, `gpt.md` (hash khớp `Andy_Note/`); §2 đối chiếu 32 dòng (Pilot 9 · Grok 11 · GPT 12); §3 kết luận; §4 không nhận 6 ý → FID-007 v0.2 / v0.3 / v0.4 (Andy #329–#331) |
| v0.2 | 2026-10-12 | Andy #328 "bổ sung kết quả mới nhất": §1 C thêm box / điểm F1 theo lớp, **EXP-003 lượt 2 đủ** (tầng a 3 điều kiện + KTC, tầng b SAM 3 không đổi F1 box), bảng E6 gợi ý; đính kèm `report_v1.3.docx`; Q3 thêm trường hợp không có nháp Stage 1; **Q9** mới: pretrain bằng dataset công khai cùng ngành (#323); "chỗ sai" thành Q10 |
| v0.1 | 2026-10-12 | Soạn câu hỏi — Andy #322 "viết consultation request có cập nhật kết quả đến lúc này" + ô 12 train hydro_sim TRAIN v3 (không train gốc, không VAL / TEST / gold; 20 DEV được). Kết quả mới: EXP-004 4B, EXP-003 lượt 2 tầng (a). Q1–Q9 |
