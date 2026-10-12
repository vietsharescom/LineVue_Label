# LVL-CONS-018 — Phản biện thiết kế chia dữ liệu FID-009 v0.4 (câu hỏi đầy đủ ngữ cảnh)
ID: LVL-CONS-018 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-009 v0.4 · PA-013 · SRS-CS-003, SRS-CS-004, SRS-CS-012, SRS-ST2-005 · ADD-05 · OPN-05, OPN-06 · quyết định 19, 21, 26 · thay cho lượt hỏi thiếu ngữ cảnh LVL-CONS-016 / 017
Nguồn được hỏi: GPT · Grok · Pilot — nguyên văn ở `LVL-CONS-018/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)

<!-- Bài học CONS-016 / 017 (Andy 2026-10-11): "chưa có consultation request đúng nên AI không hiểu" · "khi không hiểu đề bài context thế nào thì không trả lời chính xác". Lượt này: §1 tự đứng được — đề bài nguyên văn, ràng buộc, điều đã chốt, thiết kế hiện tại, câu hỏi hẹp. Andy dán NGUYÊN §1 + GỬI KÈM tệp docs/features/LVL-FID-009_20261011_DATA_SPLIT.md (v0.4). -->

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)

> **Gửi kèm:** tệp `LVL-FID-009_20261011_DATA_SPLIT.md` (v0.4) — thiết kế đang hỏi. Hãy đọc hết tệp đó trước khi trả lời. Nếu không đọc được tệp, nói rõ và chỉ trả lời dựa trên phần tóm tắt ở mục D.

### A. Đề bài gốc (3 slide của trưởng dự án, 09/10/2026 — nguyên văn)
Dự án LineVue: công cụ **gán nhãn ảnh cho nhiều khách hàng công nghiệp**, mỗi khách một dự án riêng, tự khai lớp.

**Slide 1 — "Cold start: first labels for a new class"**
1 Define class — *Type, anchors, prompts* → 2 Build gold set — *People label a small set; it is never trained on* → 3 VLM finds items — *Boxes or points. Qwen locally; GPT only if data is public* → 4 SAM 3 makes masks — *Box prompt → mask → OBB* → 5 Good enough? — *Score the drafts on the gold set* → YES: VLM + SAM 3 draft, people check and adjust (Stage 1) · NO: people label from scratch in CVAT.
Ghi chú slide: *"Runs once per class, per project. Client data is never pooled, so every project starts here. Classes join the loop at different times."* · *"Gold set scores every model, now and later. It is never used for training."*

**Slide 2 — "Labeling loop in two stages"**
Stage 1 (no pre-label model yet): next batch of client images → VLM finds items → SAM 3 masks → people verify in CVAT → *Enough labels to train? (e.g. [ ] images)* → NO: next batch · YES: Stage 2.
Stage 2: train model v1 *on all verified labels* → model drafts → people verify → *Retrain due? (N new labels since last train)* → YES: retrain, *"Kept if better on the gold set"*.

**Slide 3 — Phase 1:** thử GPT trên ~50 ảnh LineVue; đánh giá VLM mở họ Qwen chạy tại chỗ, so độ chính xác box với model đóng; dựng pipeline một người dùng.

### B. Tình trạng thật
- **Khách mới có 0 nhãn** khi giao ảnh. Lúc nhận ảnh **chưa biết** lớp nào có trong ảnh, số lượng mỗi lớp, chưa chắc có metadata. Lớp do khách khai **dần dần**, mỗi lớp vào vòng ở thời điểm khác nhau.
- Chưa có dữ liệu LineVue. Đang dùng dataset **công khai** Hydro-Québec CableInspect-AD (ảnh cáp điện, 7 loại lỗi, nhãn chuyên gia) làm **dự án mô phỏng** để code và đo. Phép chia cũ của Hydro (70 / 15 / 15 theo số khung, nhóm theo lỗi vật lý, không cân lớp) cho lớp "bent strand" 6 / 1 / 8 lỗi ở train / val / test (tổng 15 lỗi) → lệch lớp.
- Phase 1: **một người dùng** gán gold + sửa nháp. Không đặt ngưỡng "good enough" trước (trưởng dự án / khách quyết theo số đo).

### C. Đã chốt — xin KHÔNG bàn lại, chỉ phản biện nếu thấy sai nghiêm trọng
1. **Ba tập riêng, không trộn:** TRAIN (train + dev) · VALIDATION = GOLD (chỉ chấm + người quyết "good enough?" / "giữ model mới?") · TEST (holdout, mở một lần theo lịch).
2. **Gold không bao giờ train, cũng không dùng để chọn prompt / ngưỡng / checkpoint** — mọi lựa chọn làm trên **dev** (nằm trong TRAIN).
3. Chia theo **đơn vị độc lập** (vật / lỗi vật lý / video / lượt chụp do khách khai); khách không khai → lùi về video / lượt chụp + cảnh báo. Không bao giờ chia theo ảnh lẻ.
4. Đánh giá tổng quát hoá **theo miền** (thiết bị / tuyến / camera / lượt giao dữ liệu), biết từ metadata lúc nhận, không theo lớp.
5. Không đặt con số tự chế (vd "khuyến nghị 15 đơn vị / lớp", 80 / 10 / 10) khi không có nguồn hoặc số đo.
6. Dữ liệu mô phỏng (Hydro) không dùng ra quyết định cho khách thật.

### D. Thiết kế hiện tại (tóm tắt FID-009 v0.4 — chi tiết trong tệp gửi kèm)
- **Bước A — lúc nhận ảnh, chưa có nhãn:** mỗi nhóm đơn vị gán tất định bằng `sha256(salt + project_id + unit_key)` vào **bể TRAIN ~70 %** hoặc **bể ĐÁNH GIÁ ~30 %**. Lô sau đến: đơn vị cũ giữ bể, đơn vị mới gán bằng hash. Vùng đệm thời gian 5 khung trong cùng video. Có ≥ 2 miền → giữ nguyên một miền làm **TEST miền-mới** ngay bước này.
- **Bước B — khi người gán gold cho lớp c:** chỉ làm trong bể ĐÁNH GIÁ; chia các nhóm có lớp c thành **½ VAL / ½ TEST** bằng phân tầng đa mục tiêu theo nhóm (lớp hiếm trước, TEST ≥ 1 nếu lớp có ≥ 2 đơn vị, không tách nhóm). Đơn vị đã gán VAL / TEST không đổi khi lớp khác đến sau. Kết hợp A × B ≈ **70 / 15 / 15 theo số đơn vị của từng lớp**.
- **Lớp hiếm thiếu đơn vị trong bể ĐÁNH GIÁ:** trước lượt train đầu tiên được chuyển đơn vị của lớp đó từ TRAIN sang ĐÁNH GIÁ (VLM / SAM zero-shot không học nên chưa tính là tiếp xúc); sau lượt train đầu → khoá, lớp báo `REPORTABLE_LOW_N` (< 5 đơn vị: chỉ mô tả, không kết luận).
- **Vùng đệm độ giống quanh TEST:** loại khỏi TRAIN / VAL ảnh giống trực tiếp ảnh TEST (DINOv2 cosine ≥ 0,99, lấy từ dự án trước, phải kiểm lại trên dữ liệu khách), không gộp bắc cầu.
- **Kiểm rò bằng code** trước mọi lần chấm / train; manifest nối tiếp có chuỗi hash; báo cáo bảng lớp × tập trước khi dùng.
- **Hydro:** phép chia cũ chỉ để tái lập số cũ; phép chia mới v0.3-LVL phân tầng theo lớp cho mọi kết luận theo lớp; val / test cũ đã từng được xem ở dự án trước → gọi "holdout đã khoá", không gọi "chưa từng thấy".

### E. Câu hỏi
- **Q1 — Hai bước có đúng hướng không?** Với khách 0 nhãn, lớp đến dần, chia A (theo đơn vị, chưa biết lớp) rồi B (phân tầng khi có gold) có lỗ hổng gì? Có phương pháp chuẩn / tài liệu nào cho đúng tình huống này (chia khi nhãn đến dần) không?
- **Q2 — Bể ĐÁNH GIÁ 30 % và chuyển đơn vị trước lượt train đầu.** (a) Chuyển TRAIN → ĐÁNH GIÁ cho lớp hiếm trước lượt train đầu có thật sự không rò không, khi người dùng **đã xem / sửa nháp** các ảnh đó trong Stage 1 (người cũng là người gán gold)? (b) Có nên dùng VLM để **chủ động tìm** ứng viên lớp hiếm trong bể ĐÁNH GIÁ không, và điều đó có làm gold thiên lệch không?
- **Q3 — Gold dùng lặp lại.** Slide yêu cầu "Kept if better on the gold set" ở mỗi lần retrain → cùng một gold được dùng để so nhiều lần. Rủi ro chọn quá khớp (adaptive overfitting) lớn đến đâu với gold nhỏ (vài chục đơn vị / lớp)? TEST mở một lần có đủ để phát hiện không? Nên làm mới gold khi nào, bằng cách nào mà vẫn so được với model cũ?
- **Q4 — TEST miền-mới.** Khách chỉ có 2–3 miền: giữ hẳn một miền làm TEST có làm TRAIN thiếu dữ liệu quá không? Chọn miền nào (luật định trước nào hợp lý)? Báo cáo thế nào khi chỉ có 1 miền giữ lại?
- **Q5 — Hydro mô phỏng.** Bent strand chỉ 15 lỗi vật lý: chia v0.3-LVL được khoảng 11 / 2 / 2. Mức ≥ 2 VAL và ≥ 2 TEST có nghĩa gì về thống kê? Nên thay bằng kiểm định chéo theo nhóm (group k-fold) trên TRAIN + VAL cho lớp hiếm không?
- **Q6 — Vùng đệm độ giống** (cosine ≥ 0,99, chỉ trực tiếp, không bắc cầu): hợp lý không? Cách chọn ngưỡng trên dữ liệu khách mới mà không nhìn kết quả model?

### F. Khuôn trả lời
Mỗi Q: **Quan điểm** · **Lý do** · **Nguồn** (link / bài báo / trang, nếu có) · **Độ tin cậy** (cao / vừa / thấp).
**Bắt buộc:** một mục riêng "**Chỗ thiết kế này có thể đang sai**" — chỉ ra cụ thể mục nào trong FID-009.
Không chắc thì nói không chắc; không bịa nguồn; không đưa con số mới nếu không có nguồn hoặc lý do tính được.

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 đo lại / V1 đọc nguồn / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| Q1 | Pilot | Hai bước A / B đúng hướng, không lỗ hổng lớn | Khớp lý do FID-009 §3 — nhưng Pilot chủ yếu **trích lại FID-009**, không thêm bằng chứng ngoài | Đồng ý (không thêm thông tin) | — |
| Q1 | Pilot | "Scale AI, Labelbox, LandingAI đều dùng hai pha"; gọi là "progressive stratification trong active learning" | **Không có nguồn / link**; Claude không kiểm được (V3). Không dùng làm căn cứ | Không nhận | — |
| Q1 | Pilot | Có thể sai: đơn vị chứa nhiều lớp đến dần → phân tầng nhiều lần gây lệch | FID-009 §3.2 đã có "đơn vị đã gán VAL / TEST không đổi, lớp sau phân tầng trên phần chưa gán" → không rò; **hệ quả** (lớp đến sau có thể lệch khỏi ½ / ½ vì một phần đơn vị đã bị khoá) chưa ghi rõ | Nhận một phần | FID-009 §3.2 + §3.4: báo lệch riêng cho lớp đến sau |
| Q2a | Pilot | Chuyển TRAIN → ĐÁNH GIÁ không rò vì "rò tính theo tiếp xúc model, không theo người" | **Không trả lời đúng câu hỏi.** Claude kiểm FID-009 §3.2 + slide 2: đơn vị ở bể TRAIN có thể **đã có nhãn Stage 1 đã duyệt** (người sửa nháp VLM) trước khi chuyển. FID-009 **chưa ghi** (1) phải bỏ các nhãn Stage 1 của đơn vị bị chuyển khỏi kho nhãn train, (2) gold của đơn vị đó gán lại, không lấy nhãn Stage 1. Lỗ hổng thật — Claude phát hiện khi đối chiếu | Không nhận lý do · lỗ hổng mới | FID-009 §3.2 (đề xuất v0.5) |
| Q2a | Pilot | Có thể sai: người xem nháp Stage 1 → bias gold; thêm "gold gán độc lập, không dựa vào nháp" | Pilot trích "FID-003 yêu cầu gold không được sinh từ model" — **V0 grep FID-003 v1.2: không có câu này** (trích sai). Nhưng ý đúng và **đang thiếu**: FID-003 chưa cấm gán gold bằng cách sửa nháp VLM / SAM (điểm chấm sẽ thiên về model) | Nhận ý (sửa nguồn) | FID-003 §3.2: gold gán từ đầu, không nạp nháp model vào task CVAT gold |
| Q2b | Pilot | Không dùng VLM chủ động tìm lớp hiếm trong bể ĐÁNH GIÁ (gold thiên lệch) | Khớp FID-003 §3.2 (chọn rải đều theo đơn vị, seed cố định). Trích "(FID-009 §C2)" sai chỗ — đó là mục C của câu hỏi CONS-018. Đánh đổi chưa nói: lớp rất hiếm có thể không đủ 5 đơn vị gold → `REPORTABLE_LOW_N` | Đồng ý (giữ thiết kế) | — |
| Q3 | Pilot | Rủi ro overfit gold "nhẹ, chấp nhận được"; TEST một lần "đủ phát hiện overfit theo miền" | Khẳng định **không có lý do / nguồn**; không ước lượng mức rủi ro với gold vài chục đơn vị — chưa trả lời câu hỏi | Không nhận | — |
| Q3 | Pilot | Thiếu quy trình làm mới gold; "mở rộng khi lớp có thêm ≥ X đơn vị" | Đúng là thiếu (FID-003 có phiên bản gold nhưng chưa có **khi nào / cách so model cũ**). X không có số → không nhận ngưỡng. Đề xuất Claude (V3): gold phiên bản mới → chấm lại **cả model đang dùng và model ứng viên** trên cùng phiên bản mới trước khi so | Nhận một phần | FID-003 (quy trình phiên bản gold mới) — chờ Andy |
| Q4 | Pilot | Giữ một miền làm TEST "không làm TRAIN thiếu vì TRAIN vẫn ≥ 70 % đơn vị" | **Sai:** miền giữ lại bị loại **trước** phép 70 / 30 → với 2–3 miền, TRAIN mất 33–50 % dữ liệu và mất cả sự đa dạng của miền đó (FID-009 §3.2b) | Không nhận | — |
| Q4 | Pilot | Luật chọn miền chưa định nghĩa; đề xuất "miền có số ảnh trung vị" | Đúng là FID-009 chỉ có ví dụ ("nhiều ảnh thứ hai" hoặc khách chỉ định). Cần **một luật cố định** — trung vị hay thứ hai đều V3, Andy chọn | Nhận một phần | FID-009 §3.2b — Andy chọn luật |
| Q5 | Pilot | 2 VAL / 2 TEST không đủ kết luận lớp hiếm; dùng group k-fold trên TRAIN + VAL | Khớp FID-009 §2 / §3.2b (R3). Trích "Lớp < 20 lỗi" ghi §2.1, thật ở §2 (CAL-FID-102 §12.2) — lệch nhỏ | Đã có | — |
| Q5 | Pilot | FID-009 chưa mô tả cách chạy group k-fold | Đúng — chỉ có tên giao thức | Nhận | FID-009 §3.2b (số fold, đơn vị, báo khoảng) hoặc kế hoạch EXP |
| Q6 | Pilot | Ngưỡng 0,99 phải đo lại; chọn bằng phân bố embedding, không bằng kết quả model | Khớp FID-009 §3.2 ("kiểm lại trên dữ liệu khách"); ý "chọn từ phân bố, không nhìn model" đúng | Nhận ý | FID-009 §3.2 |
| Q1 | Grok | Hai bước A → B đúng hướng; nguồn: group split, `GroupKFold`, "Ultralytics best practices", "metricgate"; tự nói **không có chuẩn duy nhất** cho nhãn đến dần | Kết luận khớp FID-009 §3. `GroupKFold` có thật (scikit-learn); "Ultralytics / metricgate" **không link, chưa kiểm** (V3). Grok trung thực về giới hạn nguồn | Đồng ý | — |
| Q2a | Grok | Có **rò mềm do người** (người sửa nháp Stage 1 = người gán gold); chỉ cho chuyển **đơn vị chưa từng vào vòng Stage 1** | **Đúng câu hỏi, đúng lỗ hổng** (cùng phát hiện của Claude ở dòng Pilot Q2a). Luật đề xuất kiểm được bằng code: đơn vị có `batch_id` Stage 1 trong `split_manifest` → cấm chuyển. Chặt hơn "trước lượt train đầu" và tự giải luôn chuyện nhãn Stage 1 | **Nhận** | FID-009 §3.2 + T5 (đề xuất v0.5) |
| Q2b | Grok | Không dùng VLM săn lớp hiếm — gold thiên về mẫu VLM dễ thấy, đúng thứ cần đo | Cùng kết luận Pilot; lý do rõ hơn | Đồng ý (giữ thiết kế) | — |
| Q3 | Grok | Adaptive overfitting **có thật, đáng kể** với gold vài chục đơn vị; TEST một lần chỉ thấy suy giảm tổng, không thấy "leo bảng" qua nhiều vòng; nguồn Dwork et al. (adaptive data analysis) | Lý luận đúng, trái với Pilot ("nhẹ"). Nguồn có tên tác giả nhưng **không link** — Claude biết hướng nghiên cứu này (V2, chưa kiểm trong phiên). Hiện có: FID-003 ghi **lịch sử dùng** gold `decision`; FID-005 có **bootstrap ghép cặp, KTC 95 % của hiệu** (V0) → thiếu **luật dùng** chúng khi "Kept if better" | Nhận | FID-005 / FID-007 (luật giữ model) — chờ Andy |
| Q3 | Grok | Làm mới gold khi có đủ đơn vị mới / miền mới / phân bố đổi; giữ gold cũ, điểm gắn `gold_vN` | Khớp FID-003 §3.3 (phiên bản). "Khi nào" vẫn không có số — đúng (không bịa ngưỡng) | Nhận một phần | FID-003 (cùng dòng Pilot Q3) |
| Q4 | Grok | 2–3 miền: giữ hẳn một miền làm TEST là **đánh đổi nặng**; thay bằng **leave-one-domain-out** (k-fold theo miền) trên TRAIN + VAL; nếu giữ thì chọn miền "khác biệt nhất" | Đúng (Claude cũng bác lập luận Pilot). Leave-one-domain-out hợp với quyết định 26 mà không mất hẳn một miền khỏi TRAIN. "Khác biệt nhất" cần thước đo → V3, dễ thành chọn theo dữ liệu | Nhận một phần | FID-009 §3.2b: ≤ 3 miền → leave-one-domain-out; ≥ 4 → giữ một miền theo luật cố định — Andy chọn |
| Q5 | Grok | n = 2 gần như vô nghĩa; group k-fold trên phần không phải TEST | Đã có (FID-009 R3, §3.2b) | Đã có | — |
| Q6 | Grok | Đệm độ giống đúng nguyên tắc; 0,99 võ đoán; ngưỡng **khai báo được**, xem phân bố cosine trên dữ liệu khách trước khi khoá | Đã có "kiểm lại"; thêm "khai được" vào khối `split:` (CONS-016) | Nhận | FID-009 khối `split:` |
| W2 | Grok | Lớp cực hiếm (2–4 đơn vị trong bể ĐÁNH GIÁ): **không tách ½ / ½**, chuyển sang "mô tả + group k-fold" | Ý đúng về thống kê, nhưng **không được bỏ gold**: slide SL1-2 / SL1-5 bắt buộc gold để chấm "good enough?". Phương án khớp slide (V3): lớp dưới ngưỡng → toàn bộ đơn vị vào **VAL (gold)**, TEST lớp đó trống, báo `REPORTABLE_LOW_N` + group k-fold. Ngưỡng dùng luật ≥ 5 đơn vị đã có (Andy #70), không đặt số mới | Nhận một phần | FID-009 §3.2 — Andy chọn |
| — | GPT | Tự ghi: **không mở được tệp FID-009 gửi kèm**, chỉ dựa vào mục D | Giới hạn thật → vài P0 của GPT FID-009 đã xử lý (dòng dưới). Lần sau: dán toàn văn FID vào tin nhắn, không chỉ đính kèm | — | AIMS §12 bài học |
| P0-1 | GPT | Đơn vị chứa nhiều lớp: phân tầng theo lớp có thể đổi vai trò đơn vị → vai trò phải cố định ở cấp đơn vị, lớp sau chỉ cập nhật thống kê | **Đã có** FID-009 §3.2: "đơn vị đã vào VAL / TEST không đổi khi lớp khác đến sau; nhóm chứa nhiều lớp gán theo tổng lệch nhỏ nhất" (GPT không thấy tệp) | Đã có | — |
| Q1 | GPT | 70 / 15 / 15 là **mục tiêu, không bảo đảm**; lớp hiếm báo số thật, không chuyển đơn vị chỉ để đạt tỉ lệ | Khớp §3.4 (tỉ lệ thật so mục tiêu) + Pilot Q1 (báo lệch lớp đến sau); ghi rõ chữ "mục tiêu" | Đã có (sửa chữ) | FID-009 §3.2 |
| P0-2 | GPT | Chưa train ≠ chưa tiếp xúc; tách 3 loại: **rò vào train** · **tiếp xúc trong quy trình** (người xem / sửa nháp) · **rò vào quyết định**; chỉ chuyển đơn vị chưa qua xem / sửa; không có thì ghi hạn chế, không gọi "độc lập" | Cùng kết luận Grok Q2a + lỗ hổng Claude phát hiện; thêm **3 thuật ngữ** rõ ràng. V0 FID-009 §3.3: bể ĐÁNH GIÁ đã khoá lúc nhận và Stage 1 chỉ lấy lô từ `train` (T6) → lối hở **duy nhất** là đường chuyển bể | **Nhận** | FID-009 §3.2, §3.3, T5 |
| Q2b | GPT | VLM được dùng **tìm ứng viên** lớp hiếm, nhưng tách 2 luồng: mẫu **đại diện** (chọn độc lập với dự đoán) và mẫu **thử thách** (VLM tìm, người xác minh) — báo riêng, không gộp | Khác Pilot / Grok ("không dùng"). Hợp lý: giữ gold đại diện sạch, vẫn có đường cho lớp quá hiếm. Thêm việc cho người dùng; ý ngoài slide (V3) | Nhận một phần | FID-003 — Andy chọn |
| P0-4 | GPT | Mâu thuẫn chữ: "gold không dùng chọn checkpoint" vs "giữ model mới nếu tốt hơn trên gold" | **Đúng, V0:** FID-005 §3.1 ghi "không dùng chọn … cấu hình hay checkpoint", nhưng slide SL2-2e "Kept if better on the gold set" là **chọn model**. Phải định nghĩa: chọn checkpoint trong lúc train = dev; **nâng cấp model (promotion)** = gold, dùng lặp lại, công khai số lần | **Nhận** | FID-005 §3.1 (+ FID-007) |
| Q3 | GPT | Rủi ro tăng theo số lần quyết trên cùng gold, không định lượng được khi chưa biết số lần / số đơn vị; nguồn Dwork et al., *The Reusable Holdout*, Science 2015; gold phiên bản bất biến + tập **anchor** ổn định + so ghép cặp trên **cùng phiên bản** + công khai số lần so | Khớp Grok Q3; có nguồn cụ thể (Claude biết bài này — V2, link chưa mở). Không đặt số mới — đúng mục C5 | **Nhận** | FID-003 (phiên bản gold) + FID-005 (luật promotion) |
| P0-5 | GPT | "TEST mở một lần" chưa định nghĩa (theo dự án / model / lớp?); phải tách **mở dữ liệu để gán nhãn lớp mới** khỏi **mở kết quả chấm để ra quyết định** | **Đúng, lỗ hổng thật:** lớp đến sau cần gán nhãn trên ảnh TEST (bước B) → FID-009 chưa phân biệt 2 sự kiện này | **Nhận** | FID-009 §3.3: sự kiện `test_labeled` / `test_result_viewed` — Andy chọn phạm vi "một lần" |
| P0-3 | GPT | Giữ miền TEST + phân tầng bể ĐÁNH GIÁ có thể xung đột → định thứ tự ưu tiên | FID-009 §3.2b ngầm: miền giữ lại tách ở bước A, bước B chỉ trên phần còn lại — **chưa viết rõ** | Nhận một phần | FID-009 §3.2b |
| Q4 | GPT | Chọn miền theo **mục tiêu triển khai** (thay đổi hệ thống cần chịu), kiểm miền có đủ lớp; leave-one-domain-out chỉ để **khảo sát độ nhạy** — dùng để chọn thì không còn miền độc lập | Bổ sung đúng cho Grok Q4: leave-one-domain-out được, nhưng không dùng chọn model / thiết kế | Nhận một phần | FID-009 §3.2b — Andy chọn luật |
| Q5 | GPT | 2 / 2 trúng → KTC 95 % nhị thức chính xác ≈ **15,8 % – 100 %**; group CV chỉ trên phần **được dùng phát triển**, **không đưa gold / TEST vào** | Số V0 (Claude tính lại: √0,025 = 0,1581). **Bắt lỗi FID-009:** R3 và §3.2b ghi "kiểm định chéo theo nhóm trên **TRAIN + VAL**" — VAL = GOLD → với model có train (Stage 2), fold sẽ **train trên gold**, trái SRS-CS-003. Pilot và Grok đều nhắc lại câu sai này mà không thấy | **Nhận** | FID-009 R3, §3.2b: k-fold chỉ trên TRAIN |
| Q6 | GPT | 0,99 là giả thuyết; hiệu chỉnh bằng **tập cặp ảnh có gán quan hệ** (trùng / gần trùng / cùng vật / chỉ giống / khác), metadata là bằng chứng chính, embedding chỉ để gắn cờ, người xem cặp nghi ngờ, đóng băng cấu hình trước khi chấm | Đúng hướng, có nguồn (*Do We Train on Test Data?*, CIFAR near-duplicates — V2). Tốn công gán cặp; với Phase 1 một người → bản rút gọn | Nhận một phần | FID-009 §3.2 |
| P1 | GPT | Chuỗi hash manifest không chứng minh nhãn đúng / đơn vị độc lập; lưu provenance, phiên bản nhãn, quy tắc chia, kết quả kiểm rò | Phần lớn đã có (§3.3, §3.4); thiếu `split_config_hash` (CONS-017) | Nhận một phần | FID-009 §3.3 |
| Kết | GPT | **Chưa duyệt PA-013** tới khi xử lý 3 P0 (vai trò đơn vị, chuyển bể sau tiếp xúc, dùng lặp gold / TEST) | Đồng ý — P0-1 đã có; 2 điểm còn lại + lỗi k-fold vào v0.5 rồi mới trình PA-013 | Đồng ý | PA-013 |
| Q6 | Pilot | Cụ thể: 500–1000 ảnh, percentile 99,9 của cosine **trong cùng đơn vị** | Số **tự đặt, không nguồn** (vi phạm mục C5 câu hỏi). Logic nghi ngờ: phân bố trong cùng đơn vị đo "cùng vật", còn vùng đệm cần bắt **ảnh gần trùng khác đơn vị** — percentile cao của phân bố cùng-đơn-vị sẽ bỏ sót | Không nhận | — |

## 3. Kết luận + việc
- **Pilot (22:02):** 14 ý → đồng ý 2 · đã có 1 · nhận 1 · nhận ý 2 · nhận một phần 3 · không nhận 5 (trong đó Q2a: không nhận lý do nhưng lộ ra 1 lỗ hổng mới, Claude phát hiện khi đối chiếu). Pilot đọc tệp gửi kèm (trích đúng phần lớn mục), nhưng chủ yếu **trích lại FID-009**, độ tin cậy "cao" không kèm nguồn ngoài, 2 trích dẫn sai chỗ (FID-003, "§C2"), 1 nhận định sai (Q4).
- **Giá trị thật:** (1) lỗ hổng nhãn Stage 1 của đơn vị chuyển bể; (2) gold phải gán từ đầu, không sửa nháp model; (3) quy trình phiên bản gold mới; (4) luật chọn miền cố định; (5) mô tả group k-fold; (6) chọn ngưỡng đệm từ phân bố embedding.
- **Grok (22:02):** 9 ý → đồng ý 2 · đã có 1 · nhận 3 · nhận một phần 3 · không nhận 0. Trả lời **đúng trọng tâm** cả 6 câu, tự ghi giới hạn nguồn; đúng ở 2 chỗ Pilot sai (Q2a rò do người, Q4 giữ miền làm mất dữ liệu TRAIN). Điểm yếu: nguồn không link.
- **Pilot và Grok trái nhau** ở Q3 (overfit gold "nhẹ" và "đáng kể") và Q4 → Claude theo Grok, có lý do trong từng dòng; hai AI cùng ý không có nghĩa là đúng (AIMS §12 C4).
- **GPT (22:02):** 13 ý → đã có 2 · nhận 5 · nhận một phần 5 · đồng ý 1 · không nhận 0. **Không mở được tệp gửi kèm** nhưng bắt được 3 lỗi thật mà Pilot / Grok không thấy: k-fold trên TRAIN + VAL = train trên gold; chữ "không chọn checkpoint" mâu thuẫn "Kept if better on gold"; "TEST mở một lần" chưa tách gán nhãn / xem kết quả. Nguồn có tên bài cụ thể.

### 3.1 Gộp 3 nguồn (CONS-016 / 017 / 018) → đề xuất sửa (chờ Andy)
| # | Sửa | Ở đâu | Nguồn | Andy phải chọn? |
|---|---|---|---|---|
| S1 | Ngưỡng / prompt chọn trên **dev (trong TRAIN)**, không "trên validation" | FID-009 §2.1 | CONS-016 (Claude) | — |
| S2 | Khối `split:` trong `project.yaml` (2 bước, tỉ lệ, `buffer_frames`, `domain_key`, ngưỡng đệm — khai được) + `split_config_hash` + seed bước B | FID-009 §3.1, §3.3 | CONS-016, 017; Grok Q6; GPT P1 | — |
| S3 | **Chỉ chuyển TRAIN → ĐÁNH GIÁ đơn vị chưa từng vào lô Stage 1** (kiểm bằng `batch_id`); 3 loại tiếp xúc: train / quy trình / quyết định | FID-009 §3.2, T5 | Grok, GPT, Pilot (lỗ hổng Claude) | — |
| S4 | **Group k-fold chỉ trên TRAIN**, không bao giờ gồm VAL (gold) / TEST; báo từng fold + số đơn vị, không cố định k trước khi xem phân bổ | FID-009 R3, §3.2b | GPT Q5 | — |
| S5 | 70 / 15 / 15 là **mục tiêu**; báo lệch, đặc biệt lớp đến sau | FID-009 §3.2, §3.4 | GPT Q1, Pilot Q1 | — |
| S6 | Thứ tự: miền giữ lại tách ở bước A trước, bước B chỉ trên phần còn lại; ≤ 3 miền → leave-one-domain-out **chỉ khảo sát độ nhạy**, không dùng chọn | FID-009 §3.2b | GPT P0-3, Q4; Grok Q4 | **Có** — luật chọn miền (mục tiêu triển khai do khách chỉ định / số ảnh trung vị / thứ hai) |
| S7 | Lớp < 5 đơn vị trong bể ĐÁNH GIÁ: toàn bộ vào VAL (gold), TEST lớp đó trống, `REPORTABLE_LOW_N` | FID-009 §3.2 | Grok W2 (Claude chỉnh cho khớp slide) | **Có** |
| S8 | Hai sự kiện TEST: `test_labeled` (gán nhãn lớp mới) ≠ `test_result_viewed` (xem kết quả để quyết); "một lần" tính theo … | FID-009 §3.3 | GPT P0-5 | **Có** — theo dự án / theo bản model phát hành |
| S9 | Ngưỡng đệm độ giống: hiệu chỉnh bằng tập cặp ảnh có gán quan hệ, metadata là bằng chứng chính, người xem cặp nghi ngờ; đóng băng trước khi chấm | FID-009 §3.2 | GPT Q6, Grok Q6 | — |
| S10 | Gold **gán từ đầu**, không nạp nháp VLM / SAM vào task CVAT gold | FID-003 §3.2 | Pilot Q2a (sửa nguồn) | — |
| S11 | Phiên bản gold mới: giữ bản cũ + tập anchor; so model cũ / mới **trên cùng phiên bản**; công khai số lần đã so | FID-003 §3.3 | GPT Q3, Grok Q3, Pilot Q3 | — |
| S12 | Luồng **mẫu thử thách** (VLM tìm lớp hiếm, người xác minh) tách khỏi gold đại diện, báo riêng | FID-003 §3.2 | GPT Q2b (Pilot / Grok: không dùng) | **Có** — dùng hay không |
| S13 | Phân biệt **chọn checkpoint** (dev) với **nâng cấp model / promotion** (gold, slide SL2-2e); luật promotion dùng bootstrap ghép cặp đã có | FID-005 §3.1 (+ FID-007) | GPT P0-4, Grok Q3 | **Có** — luật "tốt hơn" (KTC hiệu > 0 hay chỉ điểm cao hơn) |
- **PA-013 chưa trình duyệt** cho tới khi FID-009 v0.5 có S1–S9 (theo GPT "Kết", Claude đồng ý). Sau đó PA-013 = Q1–Q3 cũ + 5 lựa chọn S6 / S7 / S8 / S12 / S13.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- Đã không nhận ở LVL-CONS-016 / 017: chia theo lớp ngay lúc nhận ảnh; 15 đơn vị / lớp khuyến nghị; seed ngẫu nhiên cho bước A; 80 / 10 / 10; giữ G-cân.
- Bài học quy trình: AI không mở được tệp đính kèm (GPT) → lần sau **dán toàn văn FID** ngay trong tin nhắn cùng §1.
- Pilot: "các hãng lớn đều dùng hai pha" (không nguồn) · "rò chỉ tính theo tiếp xúc model" (bỏ qua nhãn Stage 1 đã duyệt) · "TRAIN vẫn ≥ 70 %" khi giữ miền (sai thứ tự phép chia) · percentile 99,9 cùng-đơn-vị (số tự đặt, đo sai thứ) · "overfit gold nhẹ" (không lý do).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Soạn câu hỏi đủ ngữ cảnh (Andy #150, #151) — thay lượt hỏi thiếu ngữ cảnh CONS-016 / 017 |
| v0.2 | 2026-10-11 | Đối chiếu trả lời Pilot (22:02, `LVL-CONS-018/pilot.md`) — Andy #152; chờ GPT / Grok |
| v0.3 | 2026-10-11 | Đối chiếu trả lời Grok (22:02, `LVL-CONS-018/grok.md`) — Andy #153; chờ GPT |
| v1.0 | 2026-10-11 | Đối chiếu GPT (22:02, `LVL-CONS-018/gpt.md`) — Andy #154; gộp 3 nguồn → §3.1 S1–S13; DONE |
