# LVL-CONS-020 — Phản biện kế hoạch thí nghiệm SAM 3 (LVL-EXP-003 v0.1) trước khi chạy GPU
ID: LVL-CONS-020 | Version: v1.1 | Status: DONE | Date: 2026-10-12
Liên quan: [LVL-EXP-003 v0.1](../../../experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/README.md) · LVL-FID-004 v1.0 · LVL-FID-005 v2.0 · LVL-FID-003 v2.0 §3.5 · LVL-RPT-005 E5 · SRS-CS-007, SRS-ST1-003, SRS-CS-008
Nguồn được hỏi: GPT · Grok · Pilot — nguyên văn lưu ở `LVL-CONS-020/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)

<!-- Cách gửi (bài học CONS-018: GPT không mở được tệp đính kèm): Andy dán NGUYÊN §1 dưới đây, rồi dán TOÀN VĂN
     experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/README.md ngay sau, trong CÙNG tin nhắn. Không cần gửi code.
     Dữ liệu nói tới là dataset CÔNG KHAI (Hydro-Québec CableInspect-AD) — được gửi GPT (CLAUDE.md §3). Không có dữ liệu khách. -->

## 1. Câu hỏi (dán nguyên phần này cho AI, kèm toàn văn README EXP-003 ngay sau)

> **Kèm theo ngay dưới đây:** toàn văn `LVL-EXP-003 README v0.1` — kế hoạch thí nghiệm đang hỏi. Hãy đọc hết trước khi trả lời. Nếu không thấy nội dung README, nói rõ và chỉ trả lời dựa trên mục D.

### A. Đề bài gốc (slide của trưởng dự án, 09/10/2026 — phần liên quan, nguyên văn)
Dự án LineVue: công cụ **gán nhãn ảnh cho nhiều khách hàng công nghiệp**, mỗi khách một dự án riêng, tự khai lớp.
**Slide 1 — "Cold start: first labels for a new class":** 1 Define class — *Type, anchors, prompts* → 2 Build gold set — *People label a small set; it is never trained on* → 3 VLM finds items — *Boxes or points. Qwen locally; GPT only if data is public* → **4 SAM 3 makes masks — *Box prompt → mask → OBB*** → 5 Good enough? — *Score the drafts on the gold set* → YES: VLM + SAM 3 draft, people check and adjust · NO: people label from scratch in CVAT.
Ghi chú slide: *"Gold set scores every model, now and later. It is never used for training."*
**Slide 3 — Phase 1:** đánh giá VLM mở họ Qwen chạy tại chỗ; dựng pipeline một người dùng.

### B. Tình trạng thật (đo trong dự án, 2026-10-12)
- Chưa có dữ liệu LineVue. Dùng dataset **công khai** Hydro-Québec CableInspect-AD làm **dự án mô phỏng** `hydro_sim`: ảnh cáp điện 1920×1080, 7 lớp lỗi (bent / broken / welded strand, long scratch, crushed, spaced strand, deposit), nhãn chuyên gia = box xoay (đã đổi sang box thẳng) + mask polygon **chỉ ở khung của lượt quay thứ nhất** mỗi video.
- Máy: **RTX 2060 6 GB**, một người dùng. Qwen3-VL-2B đo đỉnh 4,4 GB VRAM; SAM 3 (`facebook/sam3`, lớp `Sam3TrackerModel` của transformers 5.14.1, trọng số 3,4 GB) — **chưa đo** trên máy này.
- Chia dữ liệu theo **đơn vị = lỗi vật lý** (cáp + mã lỗi), 70 / 15 / 15 theo lớp: TRAIN · VALIDATION = **GOLD** (đã đóng băng: 289 khung, 494 box) · TEST (không mở).
- Thí nghiệm trước (EXP-002, đang chạy): Qwen3-VL 2B / 4B zero-shot đưa box từng lớp trên 289 khung gold → các box này sẽ làm prompt cho SAM 3 ở tầng (b).
- **Số đã đo (V0):**
  - Gold có mask rất ít: số **lỗi vật lý** có mask gold mỗi lớp = bent 1 · broken 2 · crushed 3 · deposit 4 · long scratch 2 · spaced 4 · welded 1 (box có mask: 8 / 9 / 14 / 24 / 16 / 25 / 9).
  - TRAIN có nhiều mask hơn: chọn ≤ 60 mask / lớp rải theo lỗi vật lý → 379 mask, 7–37 lỗi vật lý / lớp.
  - **Mốc "mask = lấp đầy box chuyên gia"** (không SAM) so với mask chuyên gia trên chính các mask TRAIN đó, IoU trung vị: bent 0,38 · broken 0,28 · crushed 0,31 · deposit 0,42 · long scratch 0,11 · spaced 0,14 · welded 0,56 → lỗi dài / mảnh (long scratch, spaced) chiếm rất ít diện tích box.
  - Box chuyên gia và mask chuyên gia được vẽ **riêng**: trên 379 mask TRAIN chỉ **11 box có xoay**; IoU(box chuyên gia, box bao sát mask) trung vị 0,47–0,74 theo lớp; spaced strand: box chuyên gia chỉ bằng ~0,52 diện tích box bao mask (nhỏ hơn), broken ~1,5 (rộng hơn).
  - Dự án trước (Auto_Label, V1): SAM 2 / 2.1 / SAM 3 làm kém trên vết dài / mảnh.

### C. Đã chốt — xin KHÔNG bàn lại, chỉ phản biện nếu thấy sai nghiêm trọng
1. **Gold không bao giờ train, không dùng để chọn prompt / ngưỡng / hậu xử lý / model.** Gold chỉ đọc qua một hàm chấm duy nhất; mỗi lần đọc ghi sổ.
2. SAM 3 dùng **box làm prompt** (đúng slide); thêm **điểm** (1 điểm dương / vật) vì VLM có thể trả điểm. Không dùng prompt chữ của SAM 3.
3. **OBB luôn suy ra từ mask** bằng một hàm hình học chung (hình chữ nhật xoay diện tích nhỏ nhất bao mọi pixel); gold OBB = OBB của mask gold, cùng hàm.
4. Không đặt ngưỡng "good enough" trong thí nghiệm — người quyết YES / NO từng lớp sau khi xem số.
5. Không đặt con số tự chế khi không có nguồn hoặc số đo. Lớp < 5 đơn vị → chỉ mô tả, không kết luận.
6. Kết quả trên Hydro mô phỏng không dùng ra quyết định cho khách thật.
7. VLM và SAM 3 **không nạp cùng lúc** (6 GB): pha VLM → giải phóng → pha SAM 3.

### D. Kế hoạch EXP-003 (tóm tắt — toàn văn README ở dưới)
- **S0:** gọi API thật trên 1 khung TRAIN: 1 box, 3 box, box diện tích 0 / ngoài ảnh / 2 px, 1 điểm, nhiều điểm, ảnh nửa kích thước → ghi cấu trúc đầu ra (số mask / prompt, `iou_scores`), thời gian, VRAM. Khác giả định → sửa thiết kế theo API.
- **T4:** Qwen3-VL-2B 1 lượt → giải phóng → đo VRAM về nền → SAM 3 trên 20 khung TRAIN; đỉnh mỗi pha ≤ 5,5 GB, 0 OOM.
- **T5a:** 2 lần nạp riêng, cùng đầu vào → yêu cầu mask trùng 100 % pixel; không trùng thì báo số pixel khác, không tự nới.
- **Tầng (a) "trần khi box đúng":** 379 mask chuyên gia TRAIN; prompt = **box chuyên gia** (box xoay → box thẳng, nhãn độc lập, không suy từ mask) **và** điểm tham chiếu (pixel mask gần tâm khối nhất). Báo theo lớp: IoU mask (trung vị, trung bình + KTC 95 % bootstrap theo lỗi vật lý), IoU OBB, IoU box-từ-mask, **SAM 3 − mốc lấp đầy box**, **điểm − box**, `fill_ratio` / `outside_ratio`.
- **Tầng (b) "nháp thật":** box Qwen3-VL **2B và 4B** trên 289 khung gold → SAM 3 → chấm: ghép Hungarian, IoU 0,3 (báo thêm 0,5 / 0,7), P / R / F1 mask + OBB, IoU đầu–cuối (tính cả vật VLM bỏ sót); **"SAM 3 giúp hay hại"** = F1 của box-suy-từ-mask − F1 của box VLM gốc, cả hai so với box gold, KTC ghép cặp theo đơn vị, trên mọi 289 khung.
- Hậu xử lý SAM 3 cố định (ngưỡng logit 0, không chọn trên gold); box: 1 mask / box; điểm: 3 mask, chọn `iou_scores` cao nhất.

### E. Câu hỏi
- **Q1 — Chấm mask khi gold chỉ có mask ở một phần khung.** Phương án đang đề xuất (A): chấm mask / OBB chỉ trên khung mà **mọi** gold của lớp đó có mask (khung sạch / lớp khác vẫn tính dự đoán thừa). Khác: (B) coi box gold không có mask là "vùng bỏ qua"; (C) bỏ chấm mask trên gold, chỉ dùng tầng (a). Phương án nào đúng chuẩn đánh giá? (A) có thiên lệch chọn mẫu không (khung lượt quay 1 khác các lượt khác)? Với 1–4 lỗi vật lý / lớp, nên báo gì và không nên báo gì?
- **Q2 — Tầng (a) làm bằng chứng chính về chất lượng mask.** Dùng mask chuyên gia trên TRAIN (không phải gold) với prompt = box chuyên gia có hợp lệ không? Box chuyên gia vẽ riêng với mask (lệch nhau: IoU trung vị 0,47–0,74, có lớp box nhỏ hơn mask, có lớp rộng hơn — mục B) — điều này làm số "trần" lệch thế nào? Có nên thêm prompt = box bao sát mask (suy từ mask) làm điều kiện riêng không, và báo hai điều kiện ra sao?
- **Q3 — Mốc so sánh.** "Mask = lấp đầy box" có phải mốc dưới hợp lý không? Còn mốc / điều kiện nào nên có (vd SAM 2.1 cùng box — đã định làm ở thí nghiệm sau)? Cách báo **SAM − mốc** (hiệu IoU trung bình, KTC bootstrap theo lỗi vật lý) có đúng không?
- **Q4 — "SAM 3 giúp hay hại" ở tầng (b).** So box-suy-từ-mask với box VLM, cả hai đối chiếu **box gold** — mà box gold do chuyên gia vẽ riêng, không khớp hình bao mask (mục B). Box bao sát mask có bị phạt oan hay được lợi không công bằng? Có nên so trên OBB / mask thay vì box thẳng không, khi gold mask quá ít?
- **Q5 — T5a tất định.** Đòi mask trùng 100 % pixel giữa 2 lần nạp trên GPU fp16 có thực tế không (thuật toán cuDNN không tất định)? Nếu không trùng, nên báo gì (số pixel khác, IoU giữa 2 lần, khác ở biên)? Có nên bật chế độ tất định của PyTorch và chấp nhận chậm hơn không?
- **Q6 — Prompt điểm.** Điểm tham chiếu = pixel mask gần tâm khối nhất (luôn nằm trong mask). Với vết dài / mảnh (long scratch, spaced strand), một điểm có đủ để so công bằng với box không? So "điểm − box" như vậy có thiên lệch về phía box không?
- **Q7 — OBB.** OBB từ mask có nghĩa với lỗi nhiều mảnh / mảnh dài không? Hydro còn có box xoay của chuyên gia — nên dùng chúng để kiểm quy ước góc (báo riêng) hay để chấm OBB khi không có mask gold?

### F. Khuôn trả lời
Mỗi Q: **Quan điểm** · **Lý do** · **Nguồn** (link / bài báo / trang tài liệu, nếu có) · **Độ tin cậy** (cao / vừa / thấp).
**Bắt buộc:** một mục riêng "**Chỗ kế hoạch này có thể đang sai**" — chỉ ra cụ thể mục nào trong README (§2.1 / §2.2 / §2.3 / §2.4 / §3).
Không chắc thì nói không chắc; không bịa nguồn; không đưa con số mới nếu không có nguồn hoặc lý do tính được. Không bàn lại mục C trừ khi thấy sai nghiêm trọng (nói rõ vì sao).

## 2. Bảng đối chiếu (Claude điền khi có trả lời — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 / V1 / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| — | Pilot | Tự ghi: **README chưa được dán đủ**, chỉ dựa vào mục D | Giới hạn thật — như GPT ở CONS-018. Lần sau kiểm tin nhắn có đủ toàn văn README trước khi gửi | — | quy trình gửi |
| Q1 | Pilot | Chọn **A**; ghi rõ "subset khung có mask", thiên lệch lượt quay 1, không kết luận lớp hiếm | Khớp đề xuất README §3; giới hạn kết luận đúng (V0: 1–4 đơn vị / lớp) | Nhận | EXP-003 §2.4 (ghi thiên lệch lượt quay 1) |
| Q1 | Pilot | "(C) bỏ chấm mask trên gold → mất **bằng chứng chính** về mask" | **Sai tiền đề:** bằng chứng chính về mask là tầng (a) (7–37 đơn vị / lớp), không phải gold (1–4 đơn vị) — README §2.4 đã ghi | Không nhận lý do | — |
| Q1 | Pilot | Nguồn "COCO / LVIS: chỉ chấm IoU trên vùng có ground truth mask" | **Ngược chiều:** theo hiểu biết của Claude (V2, chưa mở tài liệu trong phiên), COCO có vùng `iscrowd` bị **bỏ qua** khi ghép, LVIS có nhãn "not exhaustive" — gần **phương án B** ("vùng bỏ qua") hơn A. Nguồn không link | Không nhận nguồn · B đáng cân nhắc lại | Q1 — Andy chọn (A hay B) |
| Q2 | Pilot | (a) hợp lệ nhưng là "trần theo box chuyên gia"; **thêm điều kiện prompt = box bao sát mask** | **Nhận điều kiện thêm.** Nhưng lý do "box xoay → box thẳng rộng hơn vật" **gần như không đúng trên dữ liệu này** — V0: chỉ **11 / 379** box tầng (a) có xoay; IoU(box chuyên gia, box bao sát mask) trung vị 0,47–0,74; spaced: box chuyên gia chỉ **0,52×** diện tích box bao mask (nhỏ hơn). Lệch do chuyên gia vẽ box và mask **riêng**, không do xoay. Tiền đề này nằm trong chính câu hỏi CONS-020 (Claude đặt) → sửa | **Nhận** (lý do sửa) | EXP-003 §2.1 tầng (a): thêm prompt box-bao-sát-mask; sửa câu hỏi mục B / Q2 / Q4 |
| Q3 | Pilot | Mốc lấp đầy box hợp lý; hiệu IoU + KTC bootstrap theo đơn vị đúng | Khớp README; nguồn chung chung (Efron = bootstrap, đúng tên) | Đồng ý | — |
| Q4 | Pilot | "Pipeline thực tế dùng **box thẳng**, nên so trên box thẳng phản ánh triển khai" | **Sai:** đầu ra chính thức bắt buộc là **mask + OBB** (quyết định 25, slide *"Box prompt → mask → OBB"*), không phải box thẳng | Không nhận | — |
| Q4 | Pilot | Thêm báo cáo OBB / mask cho lớp có mask gold, ghi "trên subset" | README §2.3 C2 **đã có** (FID-005 mask + OBB trên khung có mask gold) | Đã có | — |
| Q4 | Pilot | Nguồn "SAM 3 docs: OBB từ mask là chuẩn cho vật dài / mảnh" | Không link; SAM 3 là model phân đoạn, Claude không biết tài liệu SAM 3 nào nói về OBB (V3) — **coi như nguồn không kiểm được** | Không nhận nguồn | — |
| Q5 | Pilot | 100 % trùng pixel "không thực tế" với cuDNN fp16; báo IoU 2 lần + số pixel khác + vị trí (biên); IoU ~0,999 là đủ | Một phần đúng: báo IoU + pixel khác + vị trí là **thêm có ích**. Nhưng "không thực tế" **chưa chứng minh**: bất tất định GPU phần lớn ở phép cộng nguyên tử (thường gặp khi lan truyền ngược); suy luận có thể vẫn trùng — T5 sẽ đo. FID-004 T5 **đã** ghi "không trùng → không tự nới, báo số pixel, Andy chọn"; 0,999 trùng số Grok đề xuất ở CONS-014, **không nguồn** | Nhận một phần | EXP-003 T5: thêm IoU giữa 2 lần + vị trí pixel khác (biên / trong); giữ "không tự nới" |
| Q5 | Pilot | Chế độ tất định PyTorch "làm chậm đáng kể" | Không số, không nguồn (V3) | Không nhận | — |
| Q6 | Pilot | 1 điểm bất lợi cho vết dài / mảnh → ghi rõ "so trong điều kiện ít điểm", không kết luận chung | Đúng, nên ghi | Nhận | EXP-003 §2.4 |
| Q6 | Pilot | Dùng **nhiều điểm dọc vết** hoặc "line prompt" | Ngoài phạm vi FID-004 v1.0 §2 ("không làm: nhiều điểm cho một vật", Phase 1 = 1 điểm dương). "Line prompt" SAM 3 — Claude không biết có (V3). Muốn làm → sửa FID-004, Andy duyệt | Không nhận (bây giờ) | ghi việc sau nếu điểm kém |
| Q7 | Pilot | OBB từ mask = mô tả hình học với lỗi nhiều mảnh; box xoay chuyên gia dùng **kiểm quy ước góc**, báo riêng, không thay mask gold | Khớp FID-004 §3.3 ("260 box xoay chuyên gia → đối chiếu quy ước góc, báo riêng"). **Phát hiện nhờ câu này:** README EXP-003 v0.1 **chưa có** bước đối chiếu góc đó | Nhận | EXP-003 §2.1: thêm bước kiểm góc OBB-từ-mask vs box xoay chuyên gia (TRAIN, khung có cả hai) |
| — | Pilot lượt 2 | Đọc **đủ README v0.1** (`pilot_r2.md`, 08:47); kết luận Q1–Q7 **giữ như lượt 1** — dưới đây chỉ ghi điểm **mới / khác** | Lượt 2 trích đúng § README; vẫn không link nguồn nào | — | — |
| Q1 | Pilot r2 | Lý do mới chống C: bỏ chấm mask trên gold → mất bằng chứng **nháp thật trên gold**, mà slide ô 5 muốn chấm draft trên gold | **Đúng hơn lượt 1:** ô 5 *"Score the drafts on the gold set"* (V1 slide). Củng cố: giữ phần mask (b) dù chỉ mô tả, không bỏ (C) | Nhận | EXP-003 §2.3 (lý do giữ (b)) |
| Q1 | Pilot r2 | Nguồn vẫn "COCO / LVIS chỉ chấm trên vùng có ground truth" | Như lượt 1 — không nhận, nghiêng về B (V2) | Không nhận | — |
| Q2 | Pilot r2 | Vẫn "box thẳng **luôn** rộng hơn vật khi nằm chéo"; trích "README §2.2" | **SAI với dữ liệu (V0):** 11 / 379 box có xoay; spaced box chuyên gia **nhỏ hơn** box bao mask (0,52×). README §2.2 không ghi câu đó — tiền đề lấy từ câu hỏi v0.1 (Claude đã sửa ở v0.2) | Không nhận lý do | — |
| Q2 | Pilot r2 | Điều kiện box-bao-sát-mask chỉ trên **subset 10–20 mask / lớp** | Số tự đặt, không lý do. Chạy đủ 379 mask rẻ (chỉ SAM 3, không VLM) và so ghép cặp được với box chuyên gia trên **cùng** mask → nên chạy đủ | Không nhận số | EXP-003: điều kiện box-bao-sát trên cả 379 |
| Q4 | Pilot r2 | Lặp: "LineVue dùng box thẳng cho người dùng"; "SAM 3 docs: OBB" | Như lượt 1 — sai (đầu ra mask + OBB, quyết định 25); nguồn không kiểm được | Không nhận | — |
| Q4 | Pilot r2 | Nếu SAM 3 tăng F1 box thẳng so với box VLM thì đó vẫn là lợi ích thật cho người sửa | Hợp lý — box suy từ mask là thứ người thấy trong CVAT cùng mask | Đồng ý | — |
| Q5 | Pilot r2 | **Đổi tiêu chí T5a** từ "100 % pixel" sang "IoU ~1, khác ở biên"; IoU 0,95–0,9 "mới đáng báo lỗi" | **Không đổi tiêu chí:** FID-004 v1.0 T5 (APPROVED) ghi "không trùng → không tự nới, báo số + nguyên nhân, **Andy chọn** sau khi có số". Ngưỡng 0,95–0,9 tự đặt, không nguồn. Phần "báo IoU + vị trí pixel khác" đã nhận ở lượt 1 | Không nhận (giữ FID) | — |
| Q7 | Pilot r2 | Dùng box xoay chuyên gia kiểm **góc + tâm + kích thước** OBB (báo riêng) | Mở rộng nhẹ lượt 1 (thêm tâm, kích thước) — hợp với FID-005 §3.6 (đã báo sai lệch tâm) | Nhận | EXP-003 bước kiểm góc: báo góc + tâm + w / h |
| — | Grok | **2 bản** trong `grok.md`: bản 1 đọc đủ README v0.1 (+ đánh giá tổng thể, "sẵn sàng 75–80 %"); bản 2 theo §1, bị cắt cuối. Kết luận hai bản như nhau | "75–80 %" không có cách tính — không dùng | — | — |
| Q1 | Grok | Chọn **A**; với 1–4 đơn vị **không báo P / R / F1 kèm KTC** như thể có ý nghĩa — bảng riêng, chỉ mô tả (trung vị IoU, số đơn vị) | **Đúng, cụ thể hơn Pilot.** Hiện `score_masks` vẫn trả F1 + KTC kèm cảnh báo `< 5 đơn vị` → nên trình bày bảng mô tả riêng | Nhận | EXP-003 §2.3 C2 + cách trình bày §4 |
| Q1 | Grok | (B) "bỏ qua vùng không mask" làm **mất đếm dự đoán thừa** trên khung sạch / lớp khác | **Không đúng hẳn:** B chỉ bỏ qua dự đoán trùng **box gold không có mask**; dự đoán thừa ở chỗ khác vẫn đếm. Lý do chống B hợp lý hơn: phải sửa FID-005 | Không nhận lý do | — |
| Q2 | Grok | Thêm prompt = **box bao sát mask** (trần hình học sạch) | Cùng Pilot → nhận. Lý do "xoay → thẳng" sai với dữ liệu (V0: 11 / 379 box xoay) — lệch do vẽ riêng | Nhận (sửa lý do) | EXP-003 tầng (a) |
| Q4 | Grok | **Rủi ro cao nhất:** "giúp / hại" so trên box gold có thể kết luận sai chiều; nâng mask / OBB IoU thành **chỉ số chính**, box là phụ | **Lo ngại có thật nhưng nhỏ hơn và có giới hạn — đo V0:** box bao sát của mask **hoàn hảo** chỉ trùng box chuyên gia ở **90,5 %** (IoU ≥ 0,3; spaced 78 %, bent 83 %, broken 85 %) / **71,5 %** (≥ 0,5) trên 379 mask TRAIN → "phạt oan" tối đa ~10 % ở ngưỡng chính. **Không nâng mask thành chỉ số chính được:** chính Grok (Q1) nói 1–4 đơn vị là vô nghĩa thống kê → mâu thuẫn trong trả lời. Cách sửa khớp dữ liệu: báo "giúp / hại" kèm **trần box của mask hoàn hảo** theo lớp (số trên) để đọc đúng chiều | Nhận một phần | EXP-003 §2.3 C2: thêm trần box-của-mask-hoàn-hảo theo lớp (từ tầng (a)) |
| Q5 | Grok | 100 % pixel **không thực tế**; fail nếu IoU < 0,999 hoặc > 50–100 pixel; có thể bật `torch.use_deterministic_algorithms(True)` | Hai AI cùng ý **không làm nó đúng** (AIMS §12 C4). **Đọc lại README v0.1 (V0):** C0 chỉ ghi "**T5a ghi số**" — 100 % **không** phải điều kiện ĐẠT của EXP; không trùng → báo số, Andy chọn (đúng FID-004 T5). Grok / Pilot hiểu nhầm là tiêu chí đỗ / trượt. 0,999 và 50–100 pixel: tự đặt, không nguồn. Bật chế độ tất định: chỉ làm khi T5 cho thấy khác, như một phép thử riêng | Nhận một phần | EXP-003 T5: ghi rõ "100 % là câu hỏi, không phải ngưỡng ĐẠT" + báo IoU, pixel ở biên |
| Q6 | Grok | Báo **tách** nhánh box và nhánh điểm, không gộp; điểm phụ (đầu mút) để thí nghiệm sau | README đã báo riêng (box, điểm, hiệu điểm − box). Điểm đầu mút = nhiều điểm / vật → ngoài FID-004 v1.0 | Đã có · không nhận (bây giờ) | — |
| Q7 | Grok | Box xoay chuyên gia chỉ để kiểm quy ước góc, không chấm chính | Cùng Pilot, cùng FID-004 §3.3 | Nhận | EXP-003 bước kiểm góc |
| Sai | Grok | Chưa ước tính giờ GPU trước (a) / (b) → bắt buộc cập nhật sau S0 / T4 | README §2.1 **đã ghi** "ghi ước tính vào §4 trước khi chạy (a) / (b)" — Grok nhắc lại; nên thành **bước dừng** trong script | Đã có (làm chặt hơn) | `exp003.py all`: dừng sau T5, chờ ước tính + Andy |
| — | GPT | Đọc README v0.1 + §1; thẩm định **thiết kế**, không phải kết quả; tách rõ yêu cầu README / nhận định / đề xuất | Trích đúng §; có 3 nguồn có tên (PyTorch docs deterministic, COCO API GitHub, ai.meta.com) — V2, chưa mở trong phiên | — | — |
| Lic | GPT | **P0: không chạy S0 (kể cả 1 ảnh) trước khi qua cổng licence** | **Bắt lỗi thật (V0):** `exp003.py` S0 / T4 / T5 nạp SAM 3 **không qua cổng** (chỉ (a) / (b) qua `sam3_run.run`). Đã sửa: `_seg()` gọi `check_licence` trước mọi đường nạp; thử: xoá khối licence → S0 bị chặn | **Nhận · đã sửa** | `exp003.py _seg` |
| Q1 | GPT | A; thêm: khung âm tính chỉ tính là âm khi **nhãn lớp đó đầy đủ** trên khung; khung có vật nhưng thiếu mask không bị coi là âm; báo số khung / đơn vị vào–loại theo lớp + lý do | Đúng và cụ thể nhất. A đã loại khung có box-không-mask; **phải ghi giả định** "nhãn chuyên gia Hydro đầy đủ theo khung" (Andy xác nhận ở D4, RPT-006 v1.1) | Nhận | EXP-003 §2.3 C2 + §2.4 |
| Q2 | GPT | Giữ 2B + 4B; không dùng so sánh này để chọn model rồi gọi là đã kiểm độc lập (gold đã dùng ở EXP-002) | Đúng, thêm giới hạn diễn giải | Nhận | EXP-003 §2.4 |
| Q3 | GPT | Hiệu **ghép cặp trên cùng instance** Δᵢ = IoU_SAM − IoU_fill, bootstrap theo lỗi vật lý; báo cả hai + Δ + số đơn vị | `exp003.py` **đã làm đúng như vậy** (`sam_minus_box_fill` ghép cặp theo prompt, bootstrap theo `unit`) — V0 đọc code | Đã có | — |
| Q4 | GPT | Giữ ΔF1 box nhưng **chỉ là phép đo box** (tương thích nhãn box), không phải bằng chứng chất lượng mask; báo ở **0,3 / 0,5 / 0,7** | Khớp số đo trần 90,5 % / 71,5 % (dòng Grok Q4). `score_mask.sam_helps` hiện chỉ chạy ngưỡng chính → thêm 0,5 / 0,7 | Nhận | EXP-003 C2 + `exp003.py` |
| Q5 | GPT | **Giữ tiêu chí 100 %**, không tự nới; PASS / FAIL / BLOCKED; ghi môi trường + cờ tất định; so mask nhị phân sau ngưỡng; bật chế độ tất định "nếu tương thích" | **Duy nhất trong 3 AI khớp FID-004 T5.** Phân loại PASS / FAIL / BLOCKED → nhận. Bật chế độ tất định **chỉ cho T5** thì T5 không còn đại diện lượt chạy thật → T5 chạy **đúng cấu hình lượt thật**, ghi trạng thái cờ; nếu FAIL mới thử lượt riêng có cờ | Nhận một phần | EXP-003 T5 |
| Q6 | GPT | Điểm tầng (a) là **điểm oracle** (lấy từ mask chuyên gia) — không phải điểm Qwen sẽ đưa; không kết luận "điểm kém box trong thực tế" từ đó | **Đúng, điểm mới quan trọng** — Pilot / Grok không thấy | Nhận | EXP-003 §2.1 / §2.4 (gọi "điểm oracle") |
| Q7 | GPT | Ghi số mảnh + cảnh báo OBB bao nhiều mảnh; báo OBB cùng mask, không thay; box xoay chỉ kiểm quy ước | `n_parts`, `obb_multi_part` **đã có** (FID-004 §3.3, `geometry.mask_obb`); kiểm góc đã nhận | Đã có | — |
| S0 | GPT | Bảng **hợp đồng API** cho từng tình huống (1 box, 3 box, box 0, ngoài ảnh, 2 px, 1 / nhiều điểm, nửa kích thước); `iou_scores` là điểm tự chấm, không phải IoU thật | Khớp FID-004 §3.4 (`sam3_iou_score` chỉ ghi). Bảng giúp đọc S0 → nhận | Nhận | EXP-003 §4 (bảng S0) |
| T4 | GPT | Tách VRAM PyTorch (đã cấp / giữ lại) với mức GPU công cụ ngoài; ghi giờ warm-up; vượt 5,5 GB → C0 không đạt, **không tự giảm ảnh / đổi dtype** trong cùng lượt | `exp003.t4` đã có `max_memory_allocated` + nvidia-smi; **thiếu** `memory_reserved` và giờ warm-up riêng → thêm | Nhận | `exp003.py t4` |
| fill | GPT | Định nghĩa `fill_ratio` / `outside_ratio` trước khi chạy | **Đã định nghĩa** ở FID-004 §3.4 + `geometry.box_checks` — GPT không có FID. README nên trích lại | Đã có (trích vào README) | EXP-003 §2.3 |
| Kết | GPT | Tách **3 kết luận**: hợp lệ kỹ thuật (C0) · bằng chứng chất lượng (C1 / C2) · quyết định dùng (E6 Andy) — C0 ĐẠT ≠ SAM 3 đủ tốt | Đúng tinh thần README §2.3; nên thành bảng trong §5 | Nhận | EXP-003 §5 |
| — | GPT lượt 2 | Đánh giá **README v0.2** (`gpt_r2.md`, 09:20) — "**duyệt có điều kiện**": giữ kiến trúc, siết định nghĩa trước lượt nặng; tự ghi chưa xem code | Đúng phạm vi; nêu rõ chỗ "cần xác minh" thay vì khẳng định lỗi | — | — |
| r2 §2.1 | GPT r2 | "Trần box của mask hoàn hảo" nói quá: số tính trên **TRAIN**, chưa phải trần trên gold → đổi tên "mốc tham chiếu hình học", ghi tập / cách tính; nếu được, tính thêm trên subset gold có mask (mô tả) | **Đúng** — 90,5 % / 71,5 % tính trên 379 mask TRAIN (V0) | Nhận | README C2; `exp003`: `geometry_reference_train` + `geometry_reference_gold_subset` |
| r2 §2.2 | GPT r2 | `tight_box` dựng từ mask mục tiêu = **oracle chẩn đoán**, không phải điều kiện vận hành | Đúng | Nhận | README §2.4 |
| r2 §2.3 | GPT r2 | "Kiểm góc chạy xong" ≠ "quy ước đúng"; tách **quy ước (hình tổng hợp, PASS / FAIL)** khỏi đối chiếu chuyên gia (mô tả); ghi vì sao 15 / 19 cặp bị loại | **Đúng.** Quy ước tổng hợp **đã có** = `test_lvl_geometry` T2 (PASS). Ghi lý do loại (V0): **cả 15 vì mask chuyên gia nhiều mảnh** — README v0.2 chưa ghi; Claude suýt ghi sai "gần vuông" khi soạn v0.3, sửa theo số đo | Nhận | README §2.1 + C0; `angle_check` ghi `angle_excluded_reason` |
| r2 §2.4 | GPT r2 | Chốt ước lượng: trung bình theo mask hay theo lỗi; bootstrap cụm theo lỗi giữ mọi quan sát | Code (V0): trung bình **theo mask**, bootstrap **cụm theo lỗi** đã đúng; thêm `mean_per_unit` (theo lỗi) làm số phụ | Nhận | README C1; `_unit_mean_ci` |
| r2 §2.5 | GPT r2 | Q1 = A cần **assert** trong bộ chấm (khung có instance thiếu mask bị loại cả khung; "không mask" ≠ "không vật") | Logic đã đúng (`box_only` loại cả khung) nhưng chưa có assert → thêm | Nhận | `exp003.score_tier_b` |
| r2 §3.1 | GPT r2 | **Manifest lượt 1** + điều kiện cho lượt 2 (licence, S0, T4, T5, cấu hình, Andy cho phép) | Nhận — `run1_manifest.json`; `heavy` từ chối khi thiếu manifest / cấu hình đổi / thiếu `--andy-ok` / T5 không PASS mà thiếu `--accept-t5`. Thử khô: chặn đúng 2 trường hợp | Nhận | `exp003.py` |
| r2 §3.3 | GPT r2 | Ước tính giờ GPU gồm warm-up, dao động, số prompt thật, giờ riêng 2B / 4B / SAM 3 | Hợp lý — điền §4.2 sau T4 | Nhận | README §4.2 khi điền |
| r2 §4 | GPT r2 | Trường hợp biên `fill_ratio` / `outside_ratio`; không cắt mask theo box; tách tên 3 loại IoU | Code (V0) **đã đúng** (mask rỗng → invalid; mẫu 0 → null; không cắt mask; `sam3_iou_score` / `mask_iou` / `iou_between_runs`) — ghi vào README | Đã có (ghi rõ) | README §2.3 |
| r2 §6 | GPT r2 | 6 điểm cần kiểm code (licence mọi đường, ánh xạ prompt, nhiều mask, ghép cặp, nhật ký, tái lập) | Licence: test + thử khô chặn (V0). Ghép cặp / nhiều mask: `Segmenter.segment` kiểm số mask = số prompt, chọn `iou_scores` cao nhất (test T8 / T9). Ánh xạ thật: S0. Fake tách `runs/…/fake/`. Tái lập: manifest | Đã có / S0 | — |

## 3. Kết luận + việc
- **Pilot (2026-10-12):** 14 ý → nhận 4 · nhận một phần 1 · đồng ý 1 · đã có 1 · không nhận 6 (2 lý do sai, 3 nguồn không kiểm được / ngược chiều, 1 ngoài phạm vi) · 1 giới hạn (không thấy README đầy đủ).
- **Giá trị thật:** (1) thêm điều kiện prompt **box bao sát mask** ở tầng (a); (2) T5 báo thêm IoU + vị trí pixel khác; (3) ghi rõ giới hạn điểm với vết dài; (4) nhắc bước **kiểm góc** bằng box xoay chuyên gia mà README thiếu.
- **Điểm yếu:** không có link nào; một nguồn (COCO / LVIS) thực ra ủng hộ phương án B hơn A; một khẳng định sai về đầu ra triển khai (box thẳng).
- **Claude tự sửa:** tiền đề "box chuyên gia thẳng rộng hơn vật vì xoay" trong câu hỏi mục B / Q2 / Q4 — đo V0 cho thấy chỉ 11 / 379 box có xoay → lệch box ↔ mask là do vẽ riêng. Gửi GPT / Grok nên dùng bản câu hỏi đã sửa.
- **Pilot lượt 2 (đọc đủ README, 08:47):** 9 ý mới → nhận 3 · đồng ý 1 · không nhận 5. Thêm được: lý do giữ phần mask tầng (b) (ô 5 chấm draft trên gold), kiểm OBB thêm tâm + kích thước. Vẫn lặp 2 khẳng định sai (box thẳng luôn rộng hơn; LineVue dùng box thẳng) và đề nghị **nới tiêu chí T5** trái FID-004 v1.0 đã duyệt.
- **Grok (2 bản, bản 1 đọc đủ README):** 10 ý → nhận 3 · nhận một phần 3 · đã có 2 · không nhận 1 lý do · 1 số tự đặt bỏ qua. Mạnh hơn Pilot ở Q1 (không báo F1 + KTC cho 1–4 đơn vị) và chỉ đúng **chỗ rủi ro nhất** (Q4) — Claude đo được mức thật (~10 % phạt oan tối đa ở IoU 0,3). Yếu: cùng tiền đề "xoay → rộng" (do câu hỏi v0.1), hiểu nhầm T5 là tiêu chí ĐẠT, mâu thuẫn Q1 / Q4 về mask làm chỉ số chính.
- **Pilot + Grok cùng đề nghị** (đã kiểm từng ý): box bao sát mask ở (a) ✅ · T5 báo IoU + pixel biên ✅ (không nới tiêu chí — tiêu chí vốn chỉ "ghi số") · kiểm góc OBB bằng box xoay ✅ · giới hạn điểm với vết dài ✅ · ghi thiên lệch lượt quay 1 ✅.
- **GPT:** 13 ý → nhận 8 (1 đã sửa code) · nhận một phần 1 · đã có 4 · không nhận 0. **Tốt nhất ba nguồn:** bắt lỗi thật (S0 / T4 / T5 không qua cổng licence), điểm oracle (Q6), khung âm tính cần nhãn đầy đủ (Q1), và **giữ** tiêu chí T5 đúng FID (Pilot / Grok đòi nới).
- **Ba nguồn trái nhau ở T5** (Pilot / Grok: nới; GPT: giữ) → theo GPT vì khớp FID-004 v1.0 đã duyệt; hai AI cùng ý không làm nó đúng.

### 3.1 Gộp 3 nguồn → sửa EXP-003 (v0.2), chờ Andy cho làm
| # | Sửa | Nguồn |
|---|---|---|
| E1 | ✅ (đã làm) Mọi đường nạp SAM 3 qua cổng licence | GPT |
| E2 | Tầng (a) thêm điều kiện prompt **box bao sát mask** (đủ 379, ghép cặp với box chuyên gia) | Pilot, Grok |
| E3 | Gọi điểm tầng (a) là **điểm oracle**; giới hạn điểm với vết dài / mảnh | GPT, Pilot, Grok |
| E4 | Q1 = A + giả định nhãn đầy đủ theo khung; báo khung / đơn vị vào–loại theo lớp + lý do; bảng mask (b) **chỉ mô tả**, không F1 + KTC | GPT, Grok |
| E5 | "Giúp / hại" = phép đo box, ở 0,3 / 0,5 / 0,7, kèm **trần box của mask hoàn hảo** theo lớp (V0 90,5 % / 71,5 %) | GPT, Grok, Claude đo |
| E6 | T5: giữ 100 %, PASS / FAIL / BLOCKED, chạy đúng cấu hình lượt thật, ghi cờ tất định + IoU + pixel ở biên | GPT (Pilot / Grok phần báo số) |
| E7 | Bước kiểm OBB (góc, tâm, w / h) bằng box xoay chuyên gia — báo riêng | Pilot, Grok, GPT |
| E8 | T4 thêm `memory_reserved` + giờ warm-up; script **dừng sau T5** để ghi ước tính giờ GPU, Andy cho chạy (a) / (b) | GPT, Grok |
| E9 | §2.3 trích định nghĩa `fill_ratio` / `outside_ratio`; §5 bảng 3 kết luận (C0 / C1–C2 / E6); §4 bảng hợp đồng API S0 | GPT |
| E10 | Ghi thiên lệch lượt quay 1; 2B / 4B không dùng để chọn model | Pilot, Grok, GPT |

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- Pilot: "(C) mất bằng chứng chính" (bằng chứng chính là tầng (a)) · "pipeline dùng box thẳng" (đầu ra là mask + OBB, quyết định 25) · nguồn "SAM 3 docs về OBB" (không kiểm được) · "deterministic chậm đáng kể" / IoU 0,999 (không nguồn) · nhiều điểm / line prompt (ngoài FID-004 v1.0).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-12 | Đối chiếu **GPT lượt 2** về README v0.2 (`gpt_r2.md`, Andy #235): 9 ý — nhận 7, đã có 2; EXP-003 → **v0.3** (bản trình duyệt) |
| v1.0 | 2026-10-12 | Đối chiếu GPT (`LVL-CONS-020/gpt.md`, Andy #231): 13 ý, bắt lỗi cổng licence ở S0 / T4 / T5 (đã sửa `exp003.py`); gộp 3 nguồn → §3.1 E1–E10; DONE |
| v0.4 | 2026-10-12 | Đối chiếu Grok (`LVL-CONS-020/grok.md`, 2 bản, Andy #230); đo V0 trần box của mask hoàn hảo (90,5 % ở IoU 0,3) cho Q4; chờ GPT |
| v0.3 | 2026-10-12 | Đối chiếu Pilot lượt 2 (đọc đủ README, `LVL-CONS-020/pilot_r2.md`, Andy #229): 9 ý mới — nhận 3, đồng ý 1, không nhận 5 (gồm nới T5 trái FID-004) |
| v0.2 | 2026-10-12 | Đối chiếu Pilot (`LVL-CONS-020/pilot.md`, Andy #227); **sửa tiền đề câu hỏi** mục B / Q2 / Q4 (box chuyên gia lệch mask do vẽ riêng, không do xoay — V0 11 / 379 box có xoay); chờ GPT / Grok |
| v0.1 | 2026-10-12 | Soạn câu hỏi đủ ngữ cảnh cho EXP-003 v0.1 (Andy #226). Số ở mục B đo trong phiên (V0): đơn vị có mask gold, 379 mask TRAIN, mốc lấp đầy box |
