# LVL-CONS-022 — Phản biện kế hoạch Giai đoạn 2 (LVL-RPT-007): nhận dạng lỗi DÀI / MẢNH, điểm VLM + SAM + model có train
ID: LVL-CONS-022 | Version: v0.1 | Status: DRAFT | Date: 2026-10-12
Liên quan: [LVL-RPT-007 v0.1](../reports/LVL-RPT-007_20261012_KE_HOACH_GIAI_DOAN_2/README.md) · EXP-002 / 003 / 004 · FID-001 / 004 / 006 · CAL-RPT-018 (Auto_Label, chỉ tham khảo) · SRS-CS-005, SRS-CS-007, SRS-ST2-001…006
Nguồn được hỏi: GPT · Grok · Pilot — nguyên văn lưu ở `LVL-CONS-022/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)

<!-- Cách gửi (bài học CONS-018): Andy dán NGUYÊN §1 dưới đây, rồi dán TOÀN VĂN
     docs/records/reports/LVL-RPT-007_20261012_KE_HOACH_GIAI_DOAN_2/README.md ngay sau, trong CÙNG tin nhắn.
     Dữ liệu nói tới là dataset CÔNG KHAI (Hydro-Québec CableInspect-AD). Số Auto_Label (CAL-RPT-018) là dự án nội bộ trước,
     không có dữ liệu khách. Andy #316 (2026-10-12). -->

## 1. Câu hỏi (dán nguyên phần này cho AI, kèm toàn văn LVL-RPT-007 ngay sau)

> **Kèm theo ngay dưới đây:** toàn văn `LVL-RPT-007 v0.1` — kế hoạch Giai đoạn 2 đang hỏi. Đọc hết trước khi trả lời. Nếu không thấy nội dung, nói rõ và chỉ trả lời dựa trên mục A–D.

### A. Đề bài gốc (slide của trưởng dự án, 09/10/2026 — nguyên văn phần liên quan)
LineVue: công cụ **gán nhãn ảnh cho nhiều khách hàng công nghiệp**, mỗi khách một dự án, tự khai lớp; dữ liệu khách không gộp.
**Slide 1 — Cold start:** Define class (*type, anchors, prompts*) → Build gold set (*never trained on*) → **VLM finds items — *Boxes or points*; Qwen locally; GPT only if data is public** → **SAM 3 makes masks — *Box prompt → mask → OBB*** → Good enough? (*score drafts on the gold set*) → YES: VLM + SAM 3 drafts, people adjust · NO: people label from scratch in CVAT.
**Slide 2 — Stage 1:** batch → VLM → SAM 3 → people fix in CVAT → enough labels? → **Stage 2:** train the project's own pre-label model (*drafts box + mask*) → people fix → retrain when due → **kept only if better on the gold set**.
**Slide 3 — Phase 1:** GPT test (~50 images, when data is public) · open-source Qwen locally · single-user pipeline.

### B. Bài học từ dự án trước (Auto_Label, CAL-RPT-018, 07/10/2026 — chỉ tham khảo, cùng dataset Hydro, tập val 579 khung, 101 mask chuyên gia / 20 lỗi vật lý)
- **Model có train:** RF-DETR box **F1 79,95 %**; mask Mask2Former + ghép box ↔ mask theo điểm ảnh ("G1"): IoU mask TB **0,537**; **lỗi dài** IoU TB **0,476**, trung vị **0,614**; **chỉ 42,5 % lỗi dài được phủ ≥ 90 % chiều dài**; **10 / 40 mask lỗi dài bị sót hẳn**.
- **Hình dạng:** mask lỗi dài đi **đúng đường tâm** (clDice trung vị **0,81**) nhưng **sai bề rộng / biên** (Boundary IoU **0,41**).
- **Nhãn là trần:** recall theo chất lượng box chuyên gia A / B / C (box khớp mask → lệch hình dạng) = **0,82 / 0,59 / 0,35**; chấm theo khung bao mask thay vì box chuyên gia: F1 0,806 → 0,781.
- **SAM tự động (SAM 2 tiny, SAM 2.1 large, SAM 3, 10 kiểu gợi ý gồm điểm dương / âm lấy từ mask Mask2Former): ÂM TÍNH, lần thứ 4** — trên khe dài chạy dọc sợi, SAM **tô cả thân cáp** (IoU **0,013–0,023**) vì khe nằm giữa các sợi giống hệt nhau; chỉ ổn với vết dạng mảng (0,585). Kết luận Auto_Label: chỉ dùng SAM làm **công cụ click trong CVAT** và làm cờ, trừ khi **fine-tune SAM trên cáp**.
- **Model zero-shot dùng một mình** cho lỗi dài: IoU **0,29–0,32**. **Gộp nhiều model** (bỏ phiếu 5 model 0,552) làm **phủ chiều dài giảm** 42,5 → 32,5 % → không đạt. **3 model cùng tô sai** một vật nổi bật (cái kẹp kim loại) → **đồng thuận ≠ đúng**; nhiều model chỉ hữu ích làm **cờ** (bắt 21 / 24 mask kém với 56 % box bị gắn cờ).
- **Train có trọng tâm** (ảnh cắt dọc cáp, lặp khung lỗi dài, Skeleton Recall Loss) **không cải thiện** lỗi dài; mask giả (612) chỉ tăng phủ chiều dài +7,5…+10 và làm lỗi gọn kém đi; dao động giữa seed lớn hơn hiệu ứng.
- **Lan truyền từ khung kề** (video): trần oracle 5 / 10 lỗi dài cứu được, quy tắc thực tế chỉ 1 / 10 với 314 báo nhầm.
- **Đóng góp sai số:** spaced strand + long scratch = **55 % box bị sót**, **50 % phần mask mất**.
- Licence trọng số Mask2Former **chặn dùng thương mại** (chưa giải quyết).

### C. LineVue (LVL) đang thử — zero-shot, cùng dataset (gold v1 = 289 khung VAL, 494 box, chỉ **9 nhóm lỗi độc lập**), F1 @ IoU 0,3
| | Qwen3-VL 2B | Qwen3-VL 4B |
|---|---|---|
| **Box** (EXP-002) F1 gộp [KTC 95 %] | 33,3 [20,4–38,8] | 30,5 [17,6–36,6] |
| Box đúng / thừa / sót | 211 / 561 / 283 | 179 / 501 / 315 |
| Box thừa là box bao **cả sợi cáp** (rộng ≥ 80 % ảnh) | 53 % | 56 % |
| Recall box lỗi dài / mảnh (long scratch · spaced · bent) | 0,8 · 3,2 · 4,8 % | 3,4 · 3,2 · 0 % |
| **Điểm** (EXP-004; điểm trúng = nằm trong box gold — luật dễ hơn box) F1 / P / **R** | 26,0 / 16,5 / **61,5** | (đang chạy) |
| Recall điểm theo lớp | bent **57,1** · crushed 58,8 · welded 92,6 · long scratch **9,2** · spaced **6,5** | — |
| Hành vi điểm | **1 điểm / câu hỏi** ở 1.635 / 2.023 lượt; ở chỗ có ≥ 2 lỗi cùng lớp **chưa lần nào** trả ≥ 2 điểm; trả lời cho cả lớp không có trên ảnh; **18,2 % câu trả lời hỏng** (lặp chuỗi điểm) | — |
| **SAM 3 + điểm** (EXP-003 lượt 1, 1 khung) | luật "mask điểm số cao nhất" chọn mask **cả sợi cáp** (~26 % ảnh) | — |
So mốc trên tập khác (G-579, dự đoán Auto_Label đã lưu chấm lại): RF-DETR 80,5 · YOLO 78,3 · GPT-6 74,4 (zero-shot API) · Qwen3-VL-2B 30,6.

### D. Ý tưởng của Andy (Giai đoạn 2, trong RPT-007)
1. **Điểm** tăng Recall rõ (đặc biệt lỗi nhỏ) → dùng điểm để **cải thiện độ chính xác** quy trình.
2. Kinh nghiệm Auto_Label: **vẽ mask thay box** cho lỗi dài (RF + Mask2Former ~82 % — lời Andy, chưa kiểm); với vật **mảnh / dài** người gán chỉ cần **bấm vài điểm** dọc vết.
3. **Kết hợp hoặc song song** điểm VLM với model có train: C (người bấm điểm → SAM trong CVAT) → B (điểm → SAM → mask nháp → người sửa → nhãn mask → train RF-DETR-Seg / Mask2Former) → A (Stage 2: RF song song điểm Qwen; điểm bắt lỗi RF sót).
Các hướng H1–H7 trong RPT-007 §2.3.

### E. Câu hỏi
- **Q1 — Mâu thuẫn cốt lõi.** Mục B cho thấy SAM (2 / 2.1 / 3) nhận điểm **tô tràn cả thân cáp** trên khe dài; mục C cho thấy điểm VLM tìm được nhiều lỗi hơn box. Với bằng chứng này, **"điểm VLM → SAM → mask" có đáng thử cho lỗi dài / mảnh không**, hay chỉ cho lỗi gọn? Nếu có, cần điều kiện gì (nhiều điểm dọc vết, điểm âm, box giới hạn, SAM fine-tune / adapter trên cáp)?
- **Q2 — Biểu diễn lỗi dài.** Thay box / mask vùng, có nên biểu diễn lỗi dài bằng **đường tâm (polyline) + bề rộng** (khớp phát hiện clDice 0,81 cao nhưng Boundary IoU 0,41 thấp), hoặc **box xoay (OBB)**? Ý Andy "bấm vài điểm dọc vết" có thể thành **nhãn polyline** không, và model nào học được dạng nhãn này?
- **Q3 — Công nghệ mới nhất (2024–2026) cho vết dài / mảnh / curvilinear** (vết nứt, khe, xước trên bề mặt công nghiệp): kiến trúc / loss / cách prompt nào có bằng chứng tốt? (vd segmentation cấu trúc đường cong, SAM tinh chỉnh bằng adapter / LoRA, model phát hiện từ vựng mở có điểm tin cậy, VLM grounding mới). **Nêu nguồn cụ thể (bài báo, năm, kết quả)** — không chắc thì nói không chắc.
- **Q4 — Kết hợp điểm VLM với model có train (hướng A / H7).** Thiết kế ghép thế nào để **tận dụng Recall** của điểm mà **không bùng box thừa** (VLM trả 1 điểm cho mọi câu hỏi, kể cả lớp vắng; không có điểm tin cậy)? Có nên dùng điểm làm **gợi ý cho người** (SUGGEST) chứ không làm nháp tự động?
- **Q5 — Lấy nhiều điểm / nói "không có".** Với cơ chế VLM sinh chữ (1 đáp án / câu hỏi), cách nào hợp lý nhất: cắt ảnh thành ô, hỏi lặp có che vùng đã tìm, hỏi số lượng trước, hỏi có / không trước? Chi phí GPU / rủi ro của từng cách?
- **Q6 — Thước đo cho lỗi dài.** LVL đang chấm F1 box @ IoU 0,3 và "điểm trong box". Có nên chuyển sang **clDice / Boundary IoU / phủ chiều dài** (như Auto_Label) cho lớp dài, và chấm điểm theo **khoảng cách tới đường tâm** thay vì "nằm trong box"?
- **Q7 — Ưu tiên H1–H7** (RPT-007 §2.3) với ràng buộc: GPU 6 GB, một người, gold chỉ 9 nhóm độc lập, licence (Mask2Former chặn thương mại; YOLO / Ultralytics; GDINO / OWLv2 chưa kiểm). Hướng nào nên bỏ, hướng nào nên thêm?
- **Q8 — Chỗ chúng tôi có thể đang sai.** Nói thẳng: kế hoạch Giai đoạn 2 có đang lặp lại hướng Auto_Label đã thất bại không (mục B)? Điểm VLM có thật sự giúp được lỗi dài, hay chỉ giúp lỗi gọn (bent / crushed / welded) vốn đã dễ hơn?

**Trả lời theo khuôn, mỗi Q:** Quan điểm · Lý do · Nguồn (link, trang) · Độ tin cậy (cao / vừa / thấp). **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai. Không chắc thì nói không chắc; không bịa nguồn, không bịa số.

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 đo lại / V1 đọc nguồn / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| | | (chờ trả lời) | | | |

## 3. Kết luận + việc
- (chờ trả lời)

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- (chờ trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-12 | Soạn câu hỏi — Andy #316: kết quả đã thử (LVL EXP-002 / 003 / 004) + bài học Auto_Label (CAL-RPT-018, đọc 2026-10-12) + ý tưởng Andy (điểm, mask, kết hợp / song song); trọng tâm lỗi dài / mảnh. Q1–Q8 |
