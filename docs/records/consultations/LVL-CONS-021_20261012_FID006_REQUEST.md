# LVL-CONS-021 — Phản biện LVL-FID-006 (Stage 1: nháp VLM + SAM 3 → người sửa trong CVAT → "đủ nhãn để train?")
ID: LVL-CONS-021 | Version: v1.1 | Status: DONE | Date: 2026-10-12
Liên quan: [LVL-FID-006 v1.0](../../features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) · SRS-ST1-001…007 · SRS-CS-009 / 010 · OPN-02 · CT-009 · quyết định 29 · LVL-FID-009 §3.1 · EXP-002 / 003 / 004
Nguồn được hỏi: GPT · Grok · Pilot — nguyên văn lưu ở `LVL-CONS-021/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)

<!-- Cách gửi (bài học CONS-018: GPT không mở được tệp đính kèm): Andy dán NGUYÊN §1 dưới đây, rồi dán TOÀN VĂN
     docs/features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md ngay sau, trong CÙNG tin nhắn. Không cần gửi code.
     Dữ liệu nói tới là dataset CÔNG KHAI (Hydro-Québec CableInspect-AD) — được gửi GPT (CLAUDE.md §3). Không có dữ liệu khách.
     FID-006 đã APPROVED v1.0 (Andy #303); ý nhận từ tư vấn → v1.1, Andy duyệt lại. -->

## 1. Câu hỏi (dán nguyên phần này cho AI, kèm toàn văn FID-006 ngay sau)

> **Kèm theo ngay dưới đây:** toàn văn `LVL-FID-006 v1.0` — thiết kế đang hỏi. Hãy đọc hết trước khi trả lời. Nếu không thấy nội dung FID, nói rõ và chỉ trả lời dựa trên mục A–C.

### A. Đề bài gốc (slide của trưởng dự án, 09/10/2026 — phần liên quan, nguyên văn)
Dự án LineVue: công cụ **gán nhãn ảnh cho nhiều khách hàng công nghiệp**, mỗi khách một dự án riêng, tự khai lớp; dữ liệu khách không gộp.
**Slide 1 — Cold start:** 1 Define class — *Type, anchors, prompts* → 2 Build gold set — *People label a small set; it is never trained on* → 3 VLM finds items — *Boxes or points* → 4 SAM 3 makes masks — *Box prompt → mask → OBB* → 5 Good enough? — *Score the drafts on the gold set* → **YES:** *VLM + SAM 3 draft, people check and adjust* · **NO:** *people label from scratch in CVAT*.
**Slide 2 — STAGE 1 · No pre-label model yet:** *VLM + SAM 3 draft (or people label from scratch, if cold start failed)* — Next batch (*of client images*) → VLM finds items (*Qwen local; GPT if public*) → SAM 3 masks (*Box → mask → OBB*) → **People verify** (*Fix drafts in CVAT; labels saved*) → **Enough labels to train?** (*e.g. [ ] images* — số để trống) · NO → *next batch, repeat Stage 1* · YES → Stage 2 (train model pre-label riêng của dự án).
**Slide 3 — Phase 1:** đánh giá VLM mở họ Qwen tại chỗ; dựng pipeline một người dùng.

### B. Tình trạng thật (đo trong dự án, 2026-10-12, dữ liệu mô phỏng)
- Chưa có dữ liệu LineVue. Dùng dataset **công khai** Hydro-Québec CableInspect-AD làm dự án mô phỏng `hydro_sim`: ảnh cáp điện 1920×1080 từ video (khung liên tiếp gần giống nhau), 7 lớp lỗi, nhãn chuyên gia = box + mask (mask chỉ ở một phần khung).
- Chia theo **đơn vị độc lập = lỗi vật lý**, 70 / 15 / 15 theo lớp: **TRAIN 3.296 khung** · VAL = **GOLD 289 khung, 494 box, đóng băng** (27 lỗi vật lý gom thành **9 nhóm độc lập**) · TEST 657 khung (khoá, chưa mở).
- **Nháp VLM đo được** (EXP-002, Qwen3-VL 2B / 4B zero-shot, hỏi từng lớp, chấm gold, F1 @ IoU 0,3, gộp mọi lớp):
  F1 2B **33,3** [20,4–38,8] · 4B **30,5** [17,6–36,6] · box đúng / thừa / sót: 2B **211 / 561 / 283** · 4B **179 / 501 / 315** ·
  **53 % / 56 %** box thừa là box rộng ≥ 80 % ảnh (bao cả sợi cáp) · Recall lỗi dài / mảnh (long scratch, spaced, bent) **0–5 %**.
- Thử Qwen trả **điểm** (EXP-004, đang chạy): trên 20 khung thử, điểm rơi trong box chuyên gia 11 / 20 (2B), 14 / 20 (4B) so với box 5 / 20.
- **SAM 3** (EXP-003 lượt 1): 1,13 GB VRAM, 0,38 s / ảnh, chạy lại cho mask giống hệt 20 / 20; **prompt điểm** với luật "chọn mask điểm số cao nhất" ra mask **cả sợi cáp** (~26 % ảnh) thay vì vùng lỗi. Chất lượng mask (lượt 2) đang chạy.
- Quyết định "good enough?" (ô 5) theo từng lớp **chưa có**. Một người dùng (Andy) sẽ là người sửa duy nhất. CVAT chưa cài.

### C. Thiết kế FID-006 tóm tắt (đọc toàn văn kèm theo)
Lô ảnh mới qua bước chia (chỉ phần TRAIN vào Stage 1, gold / TEST bị chặn) → lớp YES: nháp VLM (hỏi **đủ mọi lớp YES**) + SAM 3 → CVAT người sửa → kho nhãn đã duyệt (nhãn mang nguồn `draft_accepted / draft_edited / human_new`) · lớp NO: gán từ đầu trong CVAT → sau mỗi lô người quyết "đủ nhãn?" (ô 11, chỉ báo số ảnh / đơn vị, không ngưỡng cố định).
**Đo công sửa:** (a) tự động so nhãn chuẩn: số box phải **xoá** / **vẽ thêm** / **chỉnh** (IoU nháp–chuẩn trong (0,3; 0,9)), IoU mask; (b) thời gian thật / khung trong CVAT: **sửa nháp** so với **gán từ đầu**, cùng số khung, **đảo thứ tự**.
**Kế hoạch thử:** 0 E6 (quyết YES / NO từng lớp) → 1a 20 khung thử, chạy lại đủ 7 lớp, đo tự động → 1b trọn quy trình CVAT trên 20 khung → 2 lô rút ngẫu nhiên theo đơn vị từ TRAIN (có khung sạch) + 454 khung có mask (phần mask).

### D. Câu hỏi
- **Q1 — Đo công sửa tự động.** Đếm xoá / vẽ thêm / chỉnh (ngưỡng IoU 0,3 và 0,9) có phải thước đo hợp lý cho "nháp giảm công review"? Có thước đo / mô hình chi phí sửa tốt hơn đã được công bố (vd theo số click, theo thời gian từng thao tác, cho box và cho mask) không? Ngưỡng 0,9 cho "không cần chỉnh" có quá chặt / lỏng?
- **Q2 — Đo thời gian với MỘT người sửa.** Thiết kế "sửa nháp vs gán từ đầu, đảo thứ tự" có đủ? Nên chia khung thế nào (cùng khung hai lần thì người nhớ ảnh; khác khung thì khác độ khó)? Cần bao nhiêu khung để kết luận được? Những thiên lệch nào không tránh được và nên báo thế nào?
- **Q3 — Lấy lô từ video.** Khung liên tiếp gần như trùng nhau. Lô Stage 1 nên rút theo đơn vị / video / khoảng cách khung, có khử gần-trùng không? Lô có khung sạch thì tỉ lệ bao nhiêu để giống lô thật của khách?
- **Q4 — Chặn rò gold / TEST.** Kiểm theo phép chia + hash nội dung ảnh có đủ không, khi cùng một lỗi vật lý xuất hiện ở nhiều khung (đã có vùng đệm khung giữa các tập)? Còn đường rò nào (vd nhãn sửa ở Stage 1 dùng để chỉnh prompt, rồi chấm lại gold)?
- **Q5 — Lớp YES và NO trên cùng ảnh.** Một ảnh có cả lỗi lớp YES (có nháp) và lớp NO (gán từ đầu): nên gộp chung một task CVAT hay tách theo lớp? Rủi ro người sửa bỏ sót lớp NO vì ảnh "trông như đã có nhãn"?
- **Q6 — CVAT khứ hồi box + mask + OBB (+ điểm).** Định dạng nhập / xuất nào giữ đủ thông tin (box xoay, mask RLE / polygon, điểm, thuộc tính nguồn nháp)? Rủi ro mất dữ liệu đã biết với CVAT (phiên bản, COCO vs CVAT XML)?
- **Q7 — Tự động trước người (quyết định 29: MAIN / SUGGEST, cờ bất đồng giữa model, hàng ưu tiên, xác nhận nhanh).** Phần nào đáng làm trong Phase 1 một người dùng? Nguy cơ **automation bias** (người chấp nhận nháp sai) — đo và giảm thế nào?
- **Q8 — "Đủ nhãn để train?" (OPN-02, số để trống).** Cách dựa trên bằng chứng để đề xuất số ảnh / đơn vị mỗi lớp (đường học, số đơn vị tối thiểu, theo độ khó lớp)? Có tài liệu / số liệu tham khảo cho detector / segmenter công nghiệp?
- **Q9 — Chỗ chúng tôi có thể đang sai.** Nêu thẳng điểm yếu lớn nhất của FID-006 với số liệu mục B (nháp F1 ~30, box thừa gấp ~3 box đúng): có nên dùng nháp ở Stage 1 không, hay với mức này gán từ đầu rẻ hơn?

**Trả lời theo khuôn, mỗi Q:** Quan điểm · Lý do · Nguồn (link, trang) · Độ tin cậy (cao / vừa / thấp). **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai. Không chắc thì nói không chắc; không bịa nguồn, không bịa số.

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 đo lại / V1 đọc nguồn / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| Q1 | Pilot | Đếm xoá / vẽ / chỉnh đo "lượng lỗi", chưa đo công sửa; thêm **chi phí sửa ước lượng** (vd xoá 1 · vẽ 3 · chỉnh box 2 · chỉnh mask 5) | Ý đúng: một thao tác xoá rẻ hơn chỉnh box lệch. **Trọng số 1 / 3 / 2 / 5 là tự đặt, không nguồn** (V3) | **Nhận ý, không nhận số**: trọng số phải **đo** từ thời gian thật ở bước 1b (giây / thao tác), rồi mới tính chi phí ước lượng | FID-006 §3.4 |
| Q2 | Pilot | Không dùng cùng ảnh hai lần (người nhớ ảnh); chia **Set A / Set B độ khó tương đương**, phiên 1 A-nháp / B-từ đầu, phiên 2 đảo | Đúng; FID v1.0 ghi "cùng số khung, đảo thứ tự" chưa nói rõ khác ảnh | **Nhận** — thêm: ghép A / B theo lớp + số lỗi + khung sạch (cân độ khó), hai phiên đảo vai | FID-006 §3.4 |
| Q7 | Pilot | F1 ~30 quá thấp để hiện mọi nháp → người bấm Save luôn (automation bias); Phase 1 **SUGGEST ẩn mặc định**, người phải bật mới thấy | Rủi ro đúng (53–56 % box thừa là box cả cáp — V0). Nhưng **ẩn nháp mặc định = gán từ đầu**, trái slide 2 *"Fix drafts in CVAT"* | **Nhận rủi ro, cơ chế để Andy chọn**: (a) ẩn mặc định như Pilot, hoặc (b) hiện nháp nhưng phải chấp nhận **từng box**, không lưu cả loạt; đo automation bias bằng vài lỗi cài sẵn | FID-006 §3.3 + Q mới Andy |
| Q8 | Pilot | Không dùng số cố định; "đủ" = khi model train **tốt hơn VLM + SAM 3 trên GOLD** thì mở Stage 2 | Ý "đo, không cố định" đúng (khớp OPN-02). **Chấm gold sau mỗi lượt train để quyết "đủ" làm gold thành tập chọn** (ADD-05 / quyết định 20) | **Nhận một phần**: "đủ" đo bằng đường học trên **phần TRAIN tách riêng**, không dùng gold lặp lại; gold chỉ dùng ở ô 16 | FID-006 §3.5 · FID-007 · CT-009 |
| Q9 | Pilot | **Chỗ sai lớn nhất: giả định ngầm "có nháp thì luôn tốt hơn"**. Với 561 thừa / 211 đúng / 283 sót chưa chứng minh nháp rẻ hơn; lỗi dài / mảnh có thể còn tốn hơn. Thước đo chính phải là **thời gian sửa**, không phải F1 | Đúng với số V0 (box thừa ≈ 2,7 × box đúng; Recall lỗi mảnh 0–5 %). FID v1.0 có đo công sửa nhưng **chưa có luật khi nháp không rẻ hơn** | **Nhận** — thước đo chính = **thời gian sửa nháp so với gán từ đầu, theo lớp**; lớp nào nháp **không rẻ hơn** → Stage 1 đi nhánh gán từ đầu dù ô 5 = YES (Andy quyết) | FID-006 §1, §3.1, §3.4 |
| Q3–Q6 | Pilot | Không trả lời | — | — | — |
| Q1 | Grok | Đếm xoá / vẽ / chỉnh hợp lý; ngưỡng 0,9 "không cần chỉnh" hơi chặt → **báo cả 0,7 và 0,9** + IoU mask trung bình cặp giữ lại | Hợp lý; "nhiều nghiên cứu dùng 0,7–0,8" **không có trích dẫn cụ thể** (V3) | **Nhận**: báo hai ngưỡng 0,7 / 0,9, không chọn một | FID-006 §3.4 |
| Q2 | Grok | Hai khối khung khác nhau, đảo thứ tự khối; **40–60 khung / điều kiện**; ghi rõ "một annotator" | Thiết kế trùng Pilot; số 40–60 **không nguồn** (V3) | **Nhận thiết kế**; số khung tính từ độ dao động đo ở bước 1b, 40–60 chỉ là mức khởi điểm | FID-006 §3.4, §3.5 |
| Q3 | Grok | Rút theo đơn vị + **khử gần-trùng**: 1–2 khung / lỗi vật lý, khung cách xa; khung sạch 30–50 % nếu không biết | Khử gần-trùng đúng (khung video liên tiếp). Tỉ lệ 30–50 % **tự đặt** (V3) | **Nhận** 1–2 khung / đơn vị + khoảng cách khung; tỉ lệ sạch = **tỉ lệ thật của TRAIN v3**, ghi rõ | FID-006 §3.5 |
| Q4 | Grok | Hash + phép chia cần nhưng chưa đủ; rò **gián tiếp qua người**: không xem ảnh gold / TEST khi sửa Stage 1; thay đổi prompt phải ghi sổ và **không chấm lại gold ngay sau** | Đúng; FID-001 đã cấm chọn prompt trên gold, nhưng chưa có luật cho người sửa Stage 1 | **Nhận** — thêm quy tắc người sửa + sổ đổi prompt | FID-006 §3.1 |
| Q5 | Grok | Ảnh có lớp YES + NO: **tách task theo lớp** (hoặc checklist bắt buộc từng lớp); Phase 1 tách an toàn hơn | Khớp cách FID-003 tạo task theo lớp | **Nhận**: Phase 1 một task CVAT / lớp | FID-006 §3.3 |
| Q6 | Grok | COCO 1.0 an toàn nhất; OBB lưu góc dạng thuộc tính dễ mất khi nhập lại; nguồn nháp lưu custom attribute; **luôn giữ CVAT XML song song**, test khứ hồi ngay từ đầu | Hướng hợp lý; "bug lịch sử mất góc" **chưa kiểm** (V3) — kiểm bằng T4 khi cài CVAT | **Nhận**: xuất COCO + CVAT XML; T4 kiểm cả góc OBB và thuộc tính nguồn | FID-006 §3.3, T4 |
| Q7 | Grok | Chỉ SUGGEST nhẹ; (1) ẩn mặc định hoặc dễ tắt, (2) **cài nháp sai cố ý** để đo tỉ lệ người phát hiện, (3) **xác nhận từng đối tượng**, không "Accept all" | Trùng Pilot về rủi ro; (2) + (3) khớp phương án (b) | **Nhận (2) + (3)**; ẩn hay hiện mặc định — Andy chọn | FID-006 §3.3 + Q Andy |
| Q8 | Grok | Không có số phổ quát; **đường học theo đơn vị**; sau mỗi lô train nhanh model nhỏ, chấm gold (chỉ đọc) | Đường học đúng. Chấm gold sau **mỗi lô** = dùng gold lặp lại để chọn (ADD-05), như Pilot | **Nhận một phần** — như Pilot Q8: đường học trên phần TRAIN tách riêng | FID-006 §3.5 · FID-007 · CT-009 |
| Q9 | Grok | Với số mục B, nháp **có nguy cơ tốn hơn gán từ đầu**, nhất là lớp dài / mảnh; chỉ dùng nháp cho lớp rõ ràng tốt trên gold; đo thật trên 20–40 khung trước; lớp Recall thấp → **chuyển NO sớm** | Trùng Pilot Q9, khớp số V0 | **Nhận** — như Pilot Q9 | FID-006 §1, §3.1, §3.4 |
| Q1 | GPT | Thao tác **ADD / DELETE / EDIT / ACCEPT** định nghĩa trước; tách chỉnh box / mask / đổi lớp / OBB; IoU 0,3 / 0,9 chỉ là nhóm phân tích; **chỉ số chính = thời gian tới nhãn đạt chuẩn**; mô hình chi phí xây **từ thời gian đo**, không gán trọng số trước | Trùng ý tôi không nhận trọng số Pilot; bổ sung ACCEPT + tách loại chỉnh | **Nhận** | FID-006 §3.4 |
| Q2 | GPT | Ảnh **ghép cặp theo độ khó** (lớp, kích thước, độ mảnh, số đối tượng) rồi phân ngẫu nhiên hai nhánh; **cùng lỗi vật lý nằm cùng một nhánh**; 20 ảnh chỉ để hoàn thiện phép đo, **cỡ mẫu tính từ độ biến thiên** đo được; báo trung vị / phân bố / theo lớp | Khớp Pilot + Grok, chặt hơn (cùng lỗi một nhánh) | **Nhận** | FID-006 §3.4, §3.5 |
| Q3 | GPT | **Chọn đơn vị trước, khung sau**; có ảnh sạch; **hai bộ kết quả**: (1) theo đơn vị độc lập để so phương pháp, (2) mô phỏng lô vận hành để ước công việc; tỉ lệ sạch = tỉ lệ thật hydro_sim + phân tích độ nhạy | Gộp được với Grok (khử gần-trùng cho bộ 1) | **Nhận** | FID-006 §3.5 |
| Q4 | GPT | Hash là một lớp bảo vệ; **kiểm tự động trước mỗi lô**: unit_id không ở nhiều vai trò, không gold / TEST, mỗi nhãn có project_id / image_id / unit_id / split_role / nguồn; lưu hash manifest + phiên bản pipeline; perceptual hash chỉ cảnh báo | Khớp FID-009 + Grok | **Nhận** | FID-006 §3.1, T2 |
| Q5 | GPT | **Một task chung theo ảnh**, có **checklist hoàn tất theo lớp** (YES / NO), tách `no_object_confirmed` khỏi `not_reviewed`; chỉ tách task theo lớp nếu pilot cho thấy bỏ sót nhiều hơn | **NGƯỢC Grok** (Grok: tách task theo lớp). Cách GPT gần vận hành thật hơn, có điều kiện chuyển | **Chờ Andy chọn** — đề xuất: GPT (task chung + checklist), pilot cố ý chọn ảnh lẫn YES / NO để kiểm | FID-006 §3.3 |
| Q6 | GPT | **CVAT for images 1.1 làm bản gốc** (đủ box, OBB, polygon, point, mask, attributes — tài liệu CVAT), **COCO 1.0 cho train**, manifest LVL riêng; tách điểm-prompt khỏi keypoint; bộ test khứ hồi 7 bước trước pilot | Cụ thể hơn Grok (Grok: COCO chính + XML phụ). Khả năng định dạng **theo tài liệu CVAT — chưa kiểm** (V2), T4 sẽ kiểm | **Nhận** (theo GPT) | FID-006 §3.3, T4 |
| Q7 | GPT | Thứ tự: **SUGGEST mặc định (hiện)** → cờ bất đồng chỉ để xếp hàng ưu tiên → hàng ưu tiên → **MAIN chỉ sau bằng chứng, theo lớp**; đo automation bias: tỉ lệ nháp sai được chấp nhận, bỏ sót sau review, trên tập audit | GPT **hiện** nháp, Pilot **ẩn** mặc định, Grok hai cách đều được + cài nháp sai + xác nhận từng đối tượng | **Nhận** = phương án (b): hiện nháp, xác nhận từng đối tượng, cài nháp sai, đo trên tập audit — Andy xác nhận | FID-006 §3.3 |
| Q8 | GPT | Không ngưỡng chung; tiêu chí theo lớp: độ phủ đơn vị, đa dạng, chất lượng nhãn, train thử + validation; lớp ít đơn vị → `REPORTABLE_LOW_N` (FID-009) | `REPORTABLE_LOW_N` có thật trong FID-009 (V0). GPT vẫn đánh giá "VALIDATION/GOLD theo quy tắc dự án" — cùng lo ngại dùng gold lặp lại | **Nhận một phần** — như Pilot / Grok Q8 | FID-006 §3.5 · FID-007 · CT-009 |
| Q9 | GPT | Tiếp tục thử nhưng **chưa bật nháp mặc định cho mọi lớp**; F1 30 chưa đủ kết luận "gán từ đầu luôn rẻ hơn" vì chưa đo thời gian; **ma trận quyết định theo lớp** (giảm thời gian + chất lượng giữ → SUGGEST · giảm thời gian nhưng tăng bỏ sót → chưa nhận · tăng thời gian → gán từ đầu · chưa rõ → pilot tiếp) | Cân bằng hơn Pilot / Grok; ba nguồn cùng hướng "đo thời gian, quyết theo lớp" | **Nhận** — ma trận vào FID | FID-006 §1, §3.1, §3.4 |
| Kế hoạch | GPT | 5 bước: test kỹ thuật CVAT (khứ hồi) → pilot 20 ảnh → so sánh có kiểm soát → quyết theo lớp → Stage 1 theo lô; **checklist 8 mục** trước pilot; log thời gian tự làm (analytics CVAT là tính năng trả phí) | Khớp §3.5 FID-006 + bổ sung bước 0 kỹ thuật | **Nhận** | FID-006 §3.5 |
| Vòng 2 | GPT (`gpt_r2.md`) | Duyệt **có điều kiện** v1.1: P0-1 tách `natural_draft` / `injected_error_audit` · P0-2 "hai phiên đảo vai" mơ hồ — đảo thứ tự trên nhóm ảnh khác, không chuyển đơn vị · P0-3 `annotation_id` LVL ổn định, không dựa ID nội bộ CVAT · P0-4 checklist + chặn đóng lô do LVL quản lý · hợp đồng CVAT 1.1 / COCO (chỉ trường đã xác minh) / manifest; điểm-prompt ở metadata · luật mask rỗng = invalid, cặp ghép = EDIT, `no_object_confirmed` chỉ khi người kiểm | Cả 6 ý **đúng logic** (Claude kiểm: P0-1 lỗi gây nhiễu đo thật; P0-2 câu v1.1 đọc được hai nghĩa; P0-3 / P0-4 hành vi CVAT chưa kiểm — V3, nhưng thiết kế ở LVL an toàn trong mọi trường hợp) | **Nhận cả 6** | LVL-FID-006 v1.2 (§3.3, §3.4, T4–T6, T9) |## 3. Kết luận + việc
- **LVL-FID-006 v1.1** (DRAFT, chờ Andy duyệt lại): câu hỏi đo chính = thời gian sửa nháp vs gán từ đầu theo lớp (Q9, cả 3 nguồn) · ma trận quyết định theo lớp (GPT) · kiểm tự động trước lô + quy tắc người (Q4) · task chung + checklist lớp (Q5, Andy #308) · nháp hiện, xác nhận từng đối tượng, cài nháp sai, MAIN theo lớp (Q7 (b), Andy #308) · CVAT 1.1 gốc + COCO train + manifest (Q6) · ADD / DELETE / EDIT / ACCEPT, nhóm IoU 0,3 / 0,7 / 0,9 (Q1) · ghép cặp độ khó, cỡ mẫu từ độ dao động (Q2) · chọn đơn vị trước khung sau, khử gần-trùng, hai bộ kết quả (Q3) · kế hoạch 0–5 + checklist pilot.
- Việc mới: không.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- Trọng số chi phí 1 / 3 / 2 / 5 (Pilot Q1): tự đặt, không nguồn — trọng số phải đo từ thời gian thật.
- Số khung 40–60 / nhánh, tỉ lệ sạch 30–50 % (Grok Q2, Q3): không nguồn — chỉ mức khởi điểm; tỉ lệ sạch = tỉ lệ thật TRAIN v3 + phân tích độ nhạy.
- Chấm gold sau mỗi lô để quyết 'đủ nhãn' (Pilot / Grok / GPT Q8): dùng gold lặp lại làm gold thành tập chọn (ADD-05 / quyết định 20); đo đường học trên phần TRAIN tách riêng.
- Ẩn nháp mặc định (Pilot Q7): ẩn = gán từ đầu, trái slide 2 'Fix drafts in CVAT'; Andy chọn (b).
- Tách task theo lớp ngay từ đầu (Grok Q5): Andy chọn task chung + checklist; chuyển sang theo lớp chỉ khi pilot thấy bỏ sót.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-12 | GPT vòng 2 (`gpt_r2.md`, duyệt có điều kiện) — 4 P0 + 2 điều chỉnh, nhận cả 6 → LVL-FID-006 v1.2 |
| v1.0 | 2026-10-12 | **DONE** — Andy #308 chọn Q5 (GPT) + Q7 (b); §3 / §4 điền; ý nhận → LVL-FID-006 v1.1 |
| v0.4 | 2026-10-12 | GPT trả lời Q1–Q9 + kế hoạch 5 bước → `LVL-CONS-021/gpt.md`; đối chiếu §2. Đủ 3 nguồn — chờ Andy chọn Q5, Q7 rồi viết FID-006 v1.1 |
| v0.3 | 2026-10-12 | Grok trả lời Q1–Q9 → `LVL-CONS-021/grok.md`; đối chiếu §2. Chờ GPT |
| v0.2 | 2026-10-12 | Pilot trả lời (Q1, Q2, Q7, Q8, Q9) → `LVL-CONS-021/pilot.md`; đối chiếu §2. Chờ GPT / Grok |
| v0.1 | 2026-10-12 | Soạn câu hỏi (Andy #304 "cho tôi consultation request") — Q1–Q9; số mục B lấy từ EXP-002 results (metrics, fp_breakdown), EXP-003 lượt 1, EXP-004 DEV |
