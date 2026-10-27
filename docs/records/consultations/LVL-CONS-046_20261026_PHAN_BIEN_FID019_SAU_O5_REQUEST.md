# LVL-CONS-046 — Phản biện FID-019 v0.4 (phần sau ô 5): gold `decision` khi không có video mới · cổng giữ model Stage 2 · vòng Stage 1 → Stage 2 · giám sát · không sót vấn đề Stage 0
ID: LVL-CONS-046 | Version: v1.2 | Status: DONE | Date: 2026-10-26
Liên quan: [FID-019 v0.4](../../features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) DRAFT · [FID-007 v1.4](../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) APPROVED §3.5 · [FID-018 v1.5](../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) §3.5 DRAFT · EXP-059 / 060 (DRAFT) · QĐ 65 · QĐ 148 · CA-065 · CONS cũ cùng chủ đề đã đọc (mục F): CONS-041 · 043 · 044 · **045**
Nguồn được hỏi: GPT · Grok · Pilot (Copilot) — Andy dán trả lời vào `docs/records/Andy_Note/` → Claude chép nguyên văn vào `LVL-CONS-046/` (không sửa) · yêu cầu: Andy #1903 ("kết thúc stage 0 và kết hợp nhiều vấn đề từ exp trước … kiểm tra kỹ không bị miss") · #1904

**Cách gửi (Andy):** phiên mới với mỗi AI → dán (1) toàn bộ [CONS_CONTEXT_LINEVUE.md](CONS_CONTEXT_LINEVUE.md) **v1.1** → (2) nguyên **mục 1** dưới → (3) tuỳ chọn: dán thêm toàn văn FID-019 v0.4 nếu AI hỏi chi tiết. Mỗi AI một phiên riêng (không cho AI này đọc trả lời của AI kia).

## 1. Câu hỏi (dán nguyên phần này cho AI)
> Bạn đã nhận bối cảnh dự án (CONS_CONTEXT v1.1). Phiếu này hỏi về **phần sau ô 5** — tích hợp pipeline, vòng Stage 1 → Stage 2 và gold để giữ / bỏ model. Bạn không đọc được kho mã; mọi thông tin cần ở dưới. Mức chắc chắn: **V0** = đã đo / đếm trên dữ liệu thật · **V1** = suy từ số đã đo · **V3** = ước lượng.

### A. Trạng thái khi hỏi (V0, 26/10)
- Stage 0 **chưa đóng chính thức**: nguồn nháp tốt nhất = RF-DETR Small ô 512 px dọc dải cáp, `PROVISIONAL_WINNER` trên VALID (15 ảnh / 3 video). Còn chờ: rà 53 ảnh cũ (task 44) → train chính thức ~90 ảnh (checkpoint cuối, luật lọc box cả dải ghi trước) → GT3 một lần → micro-pilot 6 ảnh + lô M0 30 ảnh đo công người (Phase 1B).
- FID-019 = thiết kế phần **sau** ô 5. Câu hỏi ở đây **không** bàn lại nguồn nháp / luật 2b / ô 5 (đã hỏi ở CONS-045).

### B. Phát hiện mới khi rà lại (V0 — sửa tiền đề phiếu trước)
Phiếu CONS-045 hỏi chia `test` (`inspection_14`, 226 ảnh / 83 đơn vị vật lý) theo "(a) 50 / 33 đơn vị · (b) 30 / 53". Đếm lại từ manifest:

| | Đơn vị | Ảnh |
|---|---|---|
| `inspection_14` tổng | 83 | 226 |
| — thư mục khách `anomaly` | **8** | 120 |
| — thư mục khách `good` | 75 | 106 |
| **Tập bàn giao đã khoá 19/10** (`handover50_v1`, chọn mù chỉ đọc manifest, seed ghi sổ, **chưa ai mở ảnh**) | 33 = **cả 8 anomaly** + 25 good | 50 = 25 anomaly (7 đơn vị lấy 3 ảnh, 1 đơn vị 4 ảnh) + 25 good |
| **Còn lại cho gold** | 50 — **toàn `good`, 0 anomaly** | 69 |

- Nhãn thư mục khách **không đáng tin** (ở tập khác: thư mục `good` 113 / 128 ảnh người xét có vết) → đơn vị "good" vẫn **có thể** có vết, nhưng ở `inspection_14` **chưa biết** (không mở ảnh — V3).
- "Đơn vị vật lý" = nhóm khung gần nhau của cùng một đoạn cáp (`physical_status` = `unverified` cả 226 ảnh — nhóm do thuật toán, chưa người xác nhận).
- Khách **không có video mới** (QĐ 148). Mọi video khác đã có ảnh dùng cho train / VALID / GT3 / ảnh mẫu. `hold` chỉ còn 1 video (4 ảnh good) chưa dùng.

### C. Thiết kế FID-019 v0.4 (tóm tắt)
1. **Pipeline một người dùng** (lệnh `status · batch · draft · push · pull · enough · train · due · evaluate · keep`): nguồn nháp gọi model thật; adapter train RF-DETR ô dải cáp (checkpoint cuối, model mới mức `candidate`, không tự bật); mọi bước ghi sổ sự kiện, không ghi đè; `provenance.json` cho mọi artefact khoá.
2. **Dữ liệu:** lô Stage 1 = 40–60 ảnh `train_fit` chưa vẽ (1.223 ảnh sẵn) · train = mọi ảnh đã vẽ hết lớp · ảnh bóng đã duyệt "không vết" vào train làm mẫu âm.
3. **Đánh giá độc lập không video mới:** **E1** chia `inspection_14` theo đơn vị → **I-gold** (gold `decision` cho ô 16 + `gold_final`) và **I-handover** (bàn giao một lần) · **E2** kiểm chéo bỏ-một-video RF-DETR trên train — **chỉ báo độ phân tán** giữa video, không chọn cấu hình · **E3** để dành video ít dùng khỏi train Stage 2 để theo dõi drift — ứng viên `inspection_47` (4 đơn vị) + `inspection_49` (2 đơn vị).
4. **Ô 16 "Kept if better on the gold set"** (luật FID-007, đã duyệt trước khi có dữ liệu LineVue): Δ = F1(ứng viên) − F1(đang dùng), **box F1 @ IoU 0,3 có xét lớp**, gộp vi mô, ghép cặp cùng ảnh, KTC 95 % bootstrap theo đơn vị · **giữ** khi KTC Δ gộp > 0 **và** không lớp nào (≥ 5 nhóm đơn vị) giảm rõ · lớp < 5 nhóm → `INSUFFICIENT_CLASS_EVIDENCE` (báo, không phủ quyết, không bật nháp lớp đó) · kết quả: `MODEL_KEPT` / `MODEL_REJECTED` / `MODEL_INCONCLUSIVE` / `NO_VALID_BASELINE` — cả bốn đều là "vòng chạy đúng" (Phase 1A) · `min_gain` + `gold_decision_max_reads` khai trước, thiếu → code từ chối · "giữ model" (cấp ứng viên) tách khỏi "bật nháp lớp nào" (cấp lớp, theo thời gian sửa vs vẽ tay).
5. **Mốc / ứng viên / lớp ở ô 16 (FID-007 chưa nói cho LineVue):** mốc = cấu hình nguồn nháp khoá ở ô 5, đóng băng trước lần đọc gold đầu · ứng viên = RF-DETR train lại trên mọi nhãn đã duyệt · **RF-DETR 6 lớp không gọi tên được** (top-1 0,21–0,42, dồn về 1 lớp — V0) → đề xuất lớp khi chấm = **top-1 của bộ gọi tên ảnh mẫu (DINOv2 + logistic), giống nhau cho mốc và ứng viên** → Δ chủ yếu phản ánh box.
6. **Giám sát mỗi lô** (ngưỡng đề xuất): % box người thêm · % sửa / xoá · % đổi tên (ngoài top-3) · % mask vẽ lại · phút / ảnh · % vết ngoài khung cáp · FP trên bóng · **R kiểm tra** = 5 ảnh đầu mỗi lô Andy vẽ mù trước khi mở nháp → **`manual-first`** cho lô sau khi % thêm > 40 % · R kiểm tra giảm ≥ 0,10 · FP bóng > 1,5 × trung vị · video chưa có trong train.
7. **Số cần chốt (đề xuất Claude):** `min_gain` = **0** (chủ dự án đã chốt 0 cho dự án thử trước; KTC đã co theo số đơn vị) · `gold_decision_max_reads` = **3** (I-gold là tập độc lập duy nhất) · `retrain_trigger`: vòng 1 train khi người chọn "đủ nhãn", vòng sau N = số đơn vị của một lô Stage 1 · **luật dừng**: thôi thêm vòng khi 2 vòng liên tiếp `REJECTED` / `INCONCLUSIVE` hoặc chạm `max_reads` → báo người.

### D. Bảng "không sót" — vấn đề từ Stage 0 và chỗ xử lý trong FID-019 (rút gọn)
| # | Vấn đề (V0) | Xử lý |
|---|---|---|
| H1 | RF-DETR mới `PROVISIONAL` (VALID 3 video, 1 video 1 ảnh) | không gọi DEPLOY_READY; pipeline dùng cấu hình sau train chính thức + GT3 một lần |
| H2 | luật lọc box cả dải chọn sau khi xem (bỏ 14 TP / 3 FP) | lưu nháp thô trước lọc để đo lại |
| H3 | checkpoint `best` chọn trên VALID | checkpoint cuối; không chọn epoch trên VALID / gold |
| H4 | F1 IoU 0,3 thấp với box mảnh | giữ cổng FID-007, luôn báo kèm ghép tâm 1–1 + F1 không xét lớp |
| H5 | tên RF-DETR không dùng được | lớp ở ô 16 lấy từ bộ gọi tên ảnh mẫu khoá chung |
| H6 | lớp hiếm (discoloration 1 vết VALID · welded · deposit 10) | `INSUFFICIENT_CLASS_EVIDENCE`, không bật nháp |
| H7 | thiếu ảnh bóng trong train → học bóng = lỗi | mẫu âm bóng + giám sát FP bóng |
| H8–H9 | thư mục `good` bẩn; FP trên ảnh lành chưa ước được | "ảnh sạch" = người vẽ mù không có vết; FP / ảnh sạch đo trên I-gold |
| H10 | recall nháp ~0,44–0,52 → người tưởng đã đủ | kiểm toàn ảnh bắt buộc + `manual-first` |
| H11 | vết ngoài khung cáp 0 / 172 · 0 / 254 — chưa đo video khác | giám sát mỗi lô + trên I-gold |
| H12 | GPT chia đoạn / bản đồ / Qwen kiểm: không đạt | không chạy mặc định |
| H13 | `hold` hết video độc lập | lô Stage 1 lấy `train_fit` chưa vẽ |
| H14 | cùng tuyến cáp, không định danh cáp | ghi "single-video (`inspection_14`)", không tuyên bố tổng quát hoá |
| H15 | một người vừa vẽ train, gold, audit | I-gold vẽ mù, vẽ trước khi có kết quả Stage 2 |
| H16 | mold / deposit chưa được khách xác nhận | ghi "ontology v1.5 nội bộ" |
| H17–H19 | provenance · Phase 1A ≠ 1B · GT3 chỉ một lần | `provenance.json` · báo riêng 1A / 1B · GT3 không dùng ở ô 16 |
| H20 | 24 → 45 ảnh: ΔR +0,02 (KTC qua 0) — chưa biết bão hoà | luật dừng vòng Stage 2 |

### E. Quyết định đã có (không cần bàn lại trừ khi thấy sai rõ)
Không có video mới (QĐ 148) · test bàn giao ~50 ảnh chọn mù, chạy một lần (QĐ 65) · chia mọi tập **theo đơn vị**, không theo ảnh · gold không train / không làm ảnh mẫu · không đổi cổng / tập sau khi xem kết quả · Phase 1A / 1B báo riêng · luật ô 16 FID-007 (mục C4) đã duyệt — chỉ đổi bằng quyết định **trước** khi vẽ I-gold.

### F. Đã hỏi trước (không cần nhắc lại)
CONS-045: nguồn nháp RF-DETR, luật lọc, R0 / R1, micro-pilot / M0, giữ cổng FID-007 (GPT + Grok đồng ý; Pilot muốn ghép tâm 1–1 + gold một lớp), chia `test` (hỏi trên tiền đề sai — mục B), giám sát automation bias.

### G. Câu hỏi
**G1 — Gold `decision` khi không có video mới (P0):**
1. Với số ở mục B, chọn cách nào: **(a)** giữ `handover50_v1` đã khoá → I-gold = 50 đơn vị `good` còn lại (0 đơn vị anomaly) · **(b)** chia lại có ghi trước (`handover50_v2`, seed mới, vẫn không mở ảnh): 8 đơn vị anomaly chia 4 / 4, phần good bù sao cho bàn giao ~50 ảnh · **(c)** cách khác (vd I-gold nhiều ảnh / đơn vị anomaly, khung cách xa, bootstrap theo đơn vị)? Chọn lại một tập đã khoá nhưng **chưa ai mở** có phải là vi phạm "không đổi tập sau khi xem" không?
2. Gold chỉ có ≤ 4–8 đơn vị anomaly (hoặc 0) thì cổng ô 16 (KTC bootstrap theo đơn vị) **còn ý nghĩa không**? Nếu gần như chắc ra `MODEL_INCONCLUSIVE`, nên: giữ nguyên và chấp nhận (Phase 1A vẫn đạt vì vòng chạy đúng) · đổi đơn vị bootstrap (ảnh thay vì đơn vị — giả định độc lập yếu hơn) · hay bổ sung bằng chứng khác (E2, đường học)? Cỡ I-gold tối thiểu bạn đề xuất?

**G2 — Ô 16 cho LineVue:**
3. Lớp khi chấm "có xét lớp" lấy từ **top-1 bộ gọi tên ảnh mẫu khoá chung** cho mốc và ứng viên (C5) — hợp lý không? Nếu bộ gọi tên cũng học lại từ nhãn mới mỗi vòng thì nên chấm thế nào để tách tác dụng box và tên?
4. `min_gain` = 0 và `gold_decision_max_reads` = 3 cho một gold ~50 ảnh / 1 video — hợp lý? Khi chạm giới hạn đọc mà không có video mới để làm mới gold thì làm gì?

**G3 — Vòng Stage 1 → Stage 2:**
5. `retrain_trigger` và **luật dừng** ở C7 — có thiếu điều kiện nào (vd theo lớp, theo video mới vào lô)? Lô Stage 1 lấy `train_fit` chưa vẽ: nên chọn ngẫu nhiên theo video, ưu tiên video ít ảnh trong train, hay ưu tiên lớp hiếm (rủi ro thiên lệch chọn)?
6. E2 (bỏ-một-video, chỉ báo phân tán) và E3 (để dành 4 + 2 đơn vị) **có đáng chi phí không** khi tập quá nhỏ? Bỏ E3 hay thay bằng gì?

**G4 — Giám sát người-máy:**
7. "R kiểm tra" = 5 ảnh mù / lô 40–60 ảnh: đủ để bắt drift không, hay chỉ là nhiễu? Ngưỡng `manual-first` (40 % · 0,10 · 1,5 ×) có cần đổi? Mẫu âm bóng trong train có rủi ro gì (vd bóng che vết thật)?

**G5 — Không sót:**
8. Bảng D (H1–H20): còn vấn đề nào từ kết quả Stage 0 (mục bối cảnh §6–§7) **chưa** được xử lý trong thiết kế sau ô 5? Có điểm nào trong FID-019 **mâu thuẫn** với luật đã khoá (mục E / bối cảnh §8–§9)?
9. **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai — đặc biệt ở cách hiểu "đơn vị vật lý", ở việc dùng một video cho cả bàn giao và gold, và ở giả định "cả bốn trạng thái ô 16 đều là Phase 1A đạt".

**Dạng trả lời mong muốn:** mỗi ý một dòng, đánh số theo câu 1–9, ghi **P0** (chặn) / **P1** (nên) / **P2** (tuỳ chọn), kèm **cách kiểm** (đo gì, trên tập nào). Mỗi câu: quan điểm · lý do · nguồn (nếu có, có link) · độ tin cậy (cao / vừa / thấp). Không chắc thì nói không chắc; không bịa nguồn. Không cần nhắc lại phần đã có ở E / F.

## 2. Bảng đối chiếu (Claude điền khi có trả lời — mỗi ý một dòng)
### 2a. Pilot — [LVL-CONS-046/pilot.md](LVL-CONS-046/pilot.md) (chép nguyên văn từ `Andy_Note/Pilot.md`, sửa 2026-10-26 21:10:05, 6.620 B, sha256 `b5998b38815c0a49…` — khớp bản chép; Andy #1905)
**Hiểu bối cảnh:** có — trả lời đủ 9 câu theo số, trích đúng số mục B (8 / 75 đơn vị) và C. Không có dữ liệu mới; một số ngưỡng không có căn cứ (≥ 10 đơn vị anomaly, `X`).
**Claude kiểm thêm V0 (26/10, manifest v4 — vì Pilot nêu "đơn vị vật lý" là rủi ro P0):** 226 ảnh `test` đều `independence_status = estimated`; trong một đơn vị các khung cách nhau trung vị **6 khung**; giữa hai đơn vị liền kề cách **tối thiểu 36, trung vị 96 khung** (50 / 84 ranh giới < 120 khung). 8 đơn vị anomaly = 8 đoạn khung liền (6–30 ảnh, mỗi đoạn ≤ 175 khung). Gộp đơn vị liền kề thành **khối** theo khoảng cách khung: < 60 → 70 khối · < 120 → **35 khối** · < 300 → 16 khối; cả ba mức vẫn **8 khối có anomaly**. Với `handover50_v1`: **7 / 14 / 8 khối** (theo ngưỡng 60 / 120 / 300) có ảnh ở **cả** bàn giao lẫn phần còn lại → nếu hai đơn vị liền kề cùng một đoạn cáp thì gold và bàn giao rò sang nhau. (fps video chưa biết — khoảng khung ↔ giây là V3.)

| # | Ý Pilot | Claude kiểm (mức) | Nhận / chỉnh / không | Vào đâu |
|---|---|---|---|---|
| P-1 (G1.1) | Chọn **(b)** chia lại `handover50_v2` trước khi mở ảnh; gold không có anomaly → ô 16 mất sức phân biệt; chia lại khi chưa ai xem ảnh / nhãn / số **không** vi phạm "không đổi tập sau khi xem" | khớp V0 mục B; `handover50_v1` chọn chỉ từ manifest, chưa mở (V1) | **nhận** (chờ GPT / Grok); thêm: chia theo **khối** (P-14), không theo đơn vị rời | FID-019 Q5 · EXP-060 §2.2 |
| P-2 (G1.2) | 4–8 đơn vị anomaly: ô 16 còn ý nghĩa nhưng rất yếu, `MODEL_INCONCLUSIVE` cao; **giữ bootstrap theo đơn vị**, không đổi sang ảnh (độ chính xác giả); bổ sung E2 + đường học + micro-pilot làm bằng chứng phụ | đúng (V1: ảnh trong đơn vị cách 6 khung — gần trùng). Micro-pilot đo công người, **không** phải bằng chứng giữ model → không dùng cho ô 16 | **nhận** phần bootstrap + E2 / đường học; **không nhận** micro-pilot cho ô 16 | FID-019 §3.2b · §3.5b |
| P-3 (G1.2) | I-gold tối thiểu **≥ 10 đơn vị anomaly**; không đạt → ghi "decision confidence thấp" | **V0: `inspection_14` chỉ có 8 đơn vị anomaly tổng** → ≥ 10 không làm được với mọi cách chia; số 10 không có căn cứ (V3). Lưu ý: "anomaly" ở đây là **thư mục khách**; đơn vị `good` vẫn có thể có vết (chưa biết) | **chỉnh:** không đặt ngưỡng cứng; ghi **"decision confidence thấp"** vào mọi báo cáo ô 16 LineVue + báo số đơn vị **có vết theo nhãn Andy** sau khi vẽ I-gold | FID-019 §3.2b |
| P-4 (G2.3) | Lớp ở ô 16 = top-1 ảnh mẫu khoá chung mốc + ứng viên: hợp lý Phase 1A; Δ phản ánh proposal; nếu bộ gọi tên học lại → chấm **hai số riêng** (detection · naming), không trộn | khớp §3.5b (V1) | **nhận** — thêm luật "học lại bộ gọi tên → báo detection (không xét lớp) và naming (top-1 / top-3 trên box đúng chỗ) riêng" | FID-019 §3.5b · Q8 |
| P-5 (G2.4) | `min_gain` = 0 ổn; `max_reads` = 3 hợp lý, coi là giới hạn nghiên cứu; chạm giới hạn → **`MODEL_FROZEN`**, không tuning tiếp | khớp đề xuất; `MODEL_FROZEN` **không** có trong FID-007 — FID-007 đã có "đạt giới hạn → báo, **dừng so** tới khi người làm mới gold" (V1) | **nhận ý**, **không thêm trạng thái mới** (đổi FID-007 APPROVED): dùng hành vi "dừng so" sẵn có; ghi rõ không có video mới thì không làm mới gold → model hiện hành giữ nguyên | FID-019 Q4 |
| P-6 (G3.5) | `retrain_trigger` thiếu **điều kiện theo lớp**: retrain khi `min(added_boxes_per_major_class) ≥ X` (mold, deposit không tăng thì retrain ít giá trị) | FID-007 đã đếm `new_independent_units` **theo lớp** (V1); `X` không có số (V3) | **chỉnh nhận:** N theo **đơn vị độc lập mới của lớp chính** (crushed · long_scratch · mold · deposit), không theo box (50 khung một vật ≈ 1 ví dụ — FID-007); số X chốt sau lô 1 | FID-019 Q9 |
| P-7 (G3.5) | Chọn lô Stage 1: **đa dạng video > lớp hiếm > ngẫu nhiên**; lý do "same-route bias nhiều hơn thiếu box" | ưu tiên video: tính được từ manifest, không cần model (V1). "Lớp hiếm" **trước khi vẽ** chỉ biết qua dự đoán model → chọn lô bằng model = thiên lệch chọn. Câu "same-route bias nhiều hơn thiếu box" **không có số** (V3) | **nhận** phần đa dạng video (phân tầng theo video, ưu tiên video ít ảnh trong train, seed); **không nhận** chọn theo lớp hiếm dự đoán ở vòng 1 | FID-019 §3.4 `batch` |
| P-8 (G3.6) | E2 **giữ** (rẻ, cho độ phân tán) · E3 thu nhỏ "2 + 2 đơn vị", chỉ theo dõi drift, không ra quyết định | E3 v0.4 đã "chỉ mô tả"; "2 + 2" không khớp V0 (`inspection_49` chỉ có 2 đơn vị, `inspection_47` 4) | **nhận** E2 + vai trò E3 chỉ theo dõi; giữ ứng viên 4 + 2 (thu nhỏ thêm không có lợi) | FID-019 §3.2b · Q5b |
| P-9 (G4.7) | 5 ảnh mù / lô = **canary set** (báo động, không kết luận); giữ ngưỡng 40 % · 0,10 · 1,5 × | — | **nhận** — đổi tên "R kiểm tra" → "canary 5 ảnh", ghi rõ chỉ báo động | FID-019 §3.6 |
| P-10 (G4.7) | Mẫu âm bóng: rủi ro **bóng + vết cùng chỗ**; chỉ đánh vùng **thuần bóng**, không lấy vết đi kèm | V1: detector không có lớp "âm"; vùng không có box là nền. Rủi ro thật là **ảnh bóng có vết bị sót** dùng làm ảnh âm | **chỉnh nhận:** mẫu âm = **ảnh** người đã kiểm toàn ảnh, 0 vết; ảnh bóng có vết train bình thường (vết là dương); không vẽ "box bóng" làm âm | FID-019 Q11 · §3.4 `train` |
| P-11 (G5.8) | Thiếu **kiểm soát thay đổi ontology** (mold / deposit / discoloration đang đổi) → thêm ma trận tương thích v1.3 / v1.4 / v1.5… | đã có một phần (V1): `ontology_version` trong provenance · FID-007 "cùng `definition_version`, đổi gold → chấm lại cả hai" · `label_renames` / `class_map_v1_to_v2` · QĐ 128 không so số khác bản thước. **Chưa có** một bảng ánh xạ chung các bản | **nhận** (P2): luật "ô 16 chỉ so khi mốc, ứng viên, I-gold cùng `ontology_version`; ontology đổi → vẽ lại / quy đổi gold theo bảng ánh xạ, ghi bản mới" + bảng ánh xạ ontology ở Class Card | FID-019 §3.5b · H16 |
| P-12 (G5.8) | Ghi rõ **operational metric (ghép tâm 1–1) ≠ decision metric (IoU 0,3 + lớp ở ô 16)** | khớp H4 (V1) | **nhận** — câu rõ ràng ở §3.5 | FID-019 §3.5 |
| P-13 (G5.9) | **P0: đơn vị vật lý `unverified`** — sai đơn vị thì bootstrap / I-gold / E2 đều sai; rủi ro lớn nhất | **V0 ủng hộ** (đoạn trên): đơn vị liền kề cách 36–120 khung có thể cùng đoạn cáp; với `handover50_v1` 14 khối (ngưỡng 120) nằm vắt bàn giao ↔ phần còn lại | **nhận, nâng P0** → P-14 | FID-019 §3.2b |
| P-14 (Claude, từ P-13) | — | — | **đề xuất:** chia `inspection_14` theo **khối** (gộp đơn vị liền kề có khoảng khung < ngưỡng ghi trước, vd 120) thay vì đơn vị; bootstrap ô 16 cũng theo khối; ngưỡng chọn **trước** khi mở ảnh (chỉ từ manifest) | FID-019 Q5 (mới Q5c) |
| P-15 (G5.9) | Một video gánh cả gold + bàn giao: không sai nhưng lực quyết định thấp, không diễn giải mạnh | khớp H14 | **nhận** | FID-019 §3.2b |
| P-16 (G5.9) | Đồng ý `REJECTED` / `INCONCLUSIVE` vẫn là Phase 1A hợp lệ, nhưng ghi **"pipeline validated ≠ model validated"** | khớp QĐ 73 (V1) | **nhận** — câu này vào tiêu chí §4 + EXP-059 / 060 | FID-019 §4 |
| P-17 | Kết luận: FID-019 "khá chặt"; rủi ro lớn nhất = **đơn vị hợp lệ + đánh giá một video + ontology trôi** | — | ghi nhận | — |

**Pilot không trả lời / trả lời thiếu:** cách chọn I-gold khi gold không đủ 10 đơn vị (chỉ nói "chấp nhận confidence thấp") · ngưỡng `X` · cách làm mới gold khi chạm `max_reads` mà không có video mới — chờ GPT / Grok.

### 2b. Grok — [LVL-CONS-046/grok.md](LVL-CONS-046/grok.md) (chép nguyên văn từ `Andy_Note/GROK.md`, sửa 2026-10-26 21:11:06, 27.386 B, sha256 `c6d5f56f81d5a342…` — khớp bản chép; Andy #1906)
**Cấu trúc tệp (V0):** dòng 1–29 = trả lời **CONS-045** cũ (trùng nguyên văn [LVL-CONS-045/grok.md](LVL-CONS-045/grok.md)) → Grok trả lời **trong cùng phiên** CONS-045, không thấy trả lời của AI khác · dòng 30–102 = phiếu Andy dán · **trả lời CONS-046 = dòng 102–138** (câu 1–9). **Hiểu bối cảnh:** có — đúng số mục B / C, đủ 9 câu, không có dữ liệu mới; vài ngưỡng không căn cứ (≥ 15 đơn vị, CV > 0,15, 8–10 ảnh).

| # | Ý Grok | Claude kiểm (mức) | Nhận / chỉnh / không | Vào đâu |
|---|---|---|---|---|
| K-1 (câu 1) | **(b)** chia lại `handover50_v2` 4 / 4 anomaly, bù good; giữ (a) → gần như chắc `INCONCLUSIVE`; chọn lại tập chưa ai mở **không** vi phạm luật; khoá manifest + seed trước khi mở ảnh | = Pilot P-1 (V1) | **nhận** — hai AI cùng ý; chia theo **khối** (P-14) | FID-019 Q5 |
| K-2 (câu 2) | ô 16 với 4–8 đơn vị anomaly: ý nghĩa hình thức, gần chắc `INCONCLUSIVE` → chấp nhận, báo Phase 1A đạt (vòng chạy đúng); **không** bootstrap theo ảnh; bổ sung E2 + đường học | = Pilot P-2 | **nhận** | FID-019 §3.2b |
| K-3 (câu 2) | I-gold tối thiểu **≥ 30 ảnh / ≥ 15 đơn vị (≥ 4 anomaly nếu có thể)** | khả thi với (b): ≥ 4 anomaly + ≥ 11 good (V1 từ mục B); số 30 / 15 không căn cứ (V3) nhưng khớp lực tối thiểu của bootstrap | **nhận làm sàn** (thay "≥ 10 anomaly" của Pilot — không làm được, P-3) | FID-019 Q3 / Q5 |
| K-4 (câu 2) | **mô phỏng lực trước**: bootstrap giả lập với 4–8 đơn vị anomaly → tỉ lệ `INCONCLUSIVE`; > 70 % → ghi hạn chế | ý mới, đúng thủ tục (không đọc gold): dùng phương sai F1 theo đơn vị đã có trên VALID / GT3 làm đầu vào (V1) | **nhận** (P1) — chạy **trước** khi vẽ I-gold, chỉ để báo lực; không đổi cổng | FID-019 §3.2b (mới) |
| K-5 (câu 3) | lớp = top-1 bộ gọi tên khoá chung; **khoá bộ gọi tên tại ô 5, chỉ học lại sau khi model box đã `MODEL_KEPT`**; kiểm: F1 có lớp vs không lớp chênh > 0,05 → báo riêng | gần Pilot P-4 (Pilot: học lại thì báo hai số riêng) — Grok chặt hơn: không học lại trước khi box được giữ (V1) | **nhận** cả hai: khoá tới khi box `KEPT`; học lại → báo detection / naming riêng | FID-019 §3.5b · Q8 |
| K-6 (câu 4) | `min_gain` 0 / `max_reads` 3 hợp lý; chạm giới hạn → dừng vòng Stage 2, báo **`MAX_READS_REACHED`**, chuyển giám sát drift; không tự bật model mới; **khoá model hiện tại và chỉ cho phép manual-first** | phần "dừng so, giữ model hiện hành, không bật model mới" = FID-007 sẵn có (V1). "**chỉ** manual-first" = bỏ nháp của model đã được giữ dù không có tín hiệu xấu — không có căn cứ | **nhận** sự kiện `MAX_READS_REACHED` (sự kiện sổ, không phải trạng thái ô 16 mới) + dừng so; **không nhận** "chỉ manual-first" — manual-first chỉ khi cảnh báo §3.6 bật | FID-019 Q4 |
| K-7 (câu 5) | trigger + luật dừng đủ; thiếu: lớp < 5 nhóm liên tục → không bật nháp lớp đó; lô Stage 1 **ưu tiên video ít ảnh trong train, rồi ngẫu nhiên trong video; không ưu tiên lớp hiếm** | điều kiện lớp < 5 nhóm = FID-007 `INSUFFICIENT_CLASS_EVIDENCE` sẵn có (V1); chọn lô = Pilot P-7 (bỏ phần lớp hiếm) | **nhận** | FID-019 §3.4 `batch` · Q9 |
| K-8 (câu 6) | E2 giữ (rẻ); **bỏ E3** (6 đơn vị quá ít), thay bằng R kiểm tra + FP bóng mỗi lô; E2: CV R giữa video > 0,15 → cảnh báo | **trái Pilot P-8** (giữ E3 chỉ theo dõi). V0: E3 = 4 + 2 đơn vị; muốn theo dõi phải vẽ các ảnh đó mỗi vòng (thêm công) trong khi canary đã đo cùng thứ; CV 0,15 = V3 | **nhận bỏ E3** (Claude nghiêng Grok: lợi ít, tốn công vẽ) — **Andy chốt** (Q5b); CV > 0,15 nhận làm ngưỡng báo, không phải cổng | FID-019 §3.2b · Q5b |
| K-9 (câu 7) | 5 ảnh mù dễ nhiễu → **8–10 ảnh**, hoặc giữ 5 nhưng vẽ mù trước khi mở nháp; giữ ngưỡng 40 % · 0,10 · 1,5 × | v0.4 đã yêu cầu vẽ mù trước (V1); Pilot: 5 đủ làm canary. Ảnh canary sau đó vào nhãn train → chi phí thêm chủ yếu là luật "vẽ mù" | **chỉnh:** canary **8 ảnh / lô** (giữa hai ý), chỉ báo động — Andy chốt | FID-019 §3.6 · Q6 |
| K-10 (câu 7) | mẫu âm bóng: chỉ ảnh bóng người xác nhận "không vết" và **không chồng box người** | = cách chỉnh P-10 (mẫu âm = ảnh 0 vết) | **nhận** | FID-019 Q11 |
| K-11 (câu 8) | bảng D đủ; báo cáo Phase 1A luôn kèm ghép tâm 1–1; ghi "single-video (`inspection_14`)" mọi nơi; `provenance.json` thêm trường **`video_scope`** | H4 / H14 đã có; `video_scope` mới (V1) | **nhận** `video_scope` | FID-019 §3.7 |
| K-12 (câu 9) | (1) đơn vị chỉ là nhóm thuật toán → bootstrap theo nó **phóng đại độ tin cậy** · (2) một video → không tổng quát hoá · (3) "bốn trạng thái = 1A đạt" đúng thủ tục, sai giá trị sản phẩm nếu luôn `INCONCLUSIVE` → báo riêng **"Phase 1A procedural success / statistical power insufficient"**; > 50 % lần đọc `INCONCLUSIVE` → gắn "low statistical power"; mọi báo cáo ghi "single-video, algorithm-units, anomaly-units ≤ 8" | (1) = Pilot P-13, **V0 ủng hộ** (đơn vị liền kề cách 36–120 khung) · (3) cùng ý Pilot P-16, cụ thể hơn | **nhận** cả ba; nhãn báo cáo: `pipeline validated` / `model validated` / `statistical power insufficient` | FID-019 §3.2b · §4 |

**So hai AI:** cùng ý ở 7 điểm (b · giữ bootstrap đơn vị · không ảnh · top-1 khoá chung · min_gain 0 / max_reads 3 · chọn lô theo video không theo lớp · đơn vị `unverified` là rủi ro P0 · pipeline ≠ model) · **khác 3 điểm:** E3 (Pilot giữ nhỏ · Grok bỏ) · cỡ canary (Pilot 5 · Grok 8–10) · cỡ I-gold tối thiểu (Pilot ≥ 10 anomaly — không làm được · Grok ≥ 15 đơn vị / ≥ 4 anomaly — làm được) · **riêng Grok:** mô phỏng lực trước, khoá bộ gọi tên tới khi box `KEPT`, `video_scope` · **riêng Pilot:** kiểm soát ontology. Cả hai **chưa** trả lời: làm mới gold thế nào khi chạm `max_reads` mà không có video mới (Grok: dừng; Pilot: đóng băng) → kết luận tạm: **dừng so, giữ model hiện hành**, ghi giới hạn. Chờ GPT.

### 2c. GPT — [LVL-CONS-046/gpt.md](LVL-CONS-046/gpt.md) (chép nguyên văn từ `Andy_Note/GPT.md`, sửa 2026-10-26 21:11:41, 17.730 B, sha256 `2b0b1eabe9aefecb…` — khớp bản chép; Andy #1907)
**Kết luận GPT:** **GO** engineering FID-019 (CLI, provenance, candidate registry, evaluate / keep, rollback, audit) · **HOLD** chốt gold / promotion tới khi giải xong các P0 · Phase 1B HOLD (chờ M0). **Hiểu bối cảnh:** có — trích đúng 8 / 83 nhóm, cả 8 trong bàn giao; trả lời đủ 9 câu + bảng chỉ thị. Không có số mới; tự ghi "chưa đọc repository" ở câu 8 (đúng).

| # | Ý GPT | Claude kiểm (mức) | Nhận / chỉnh / không | Vào đâu |
|---|---|---|---|---|
| G-1 (câu 1) | **(c)**: giữ `handover50_v1` **nếu** tạo được gold hợp lệ từ nguồn khác; không có → **(b)** với quyết định thay thế có kiểm soát: ghi `handover50_v1` bị **supersede**, lý do, thời điểm, seed, người duyệt, **không chạy model trên v1 để so chọn v2**; sau khi vẽ mù kiểm class coverage, **không đổi tập tiếp** vì class không đẹp | **V0: không có nguồn độc lập khác** — khách không có video mới (QĐ 148), `hold` chỉ 1 video / 4 ảnh good chưa dùng (CA-064) → (c) quy về **(b)** | **nhận** — ba AI cùng về (b); thêm thủ tục supersede của GPT vào QĐ | FID-019 Q5 · EXP-060 §2.2 · QĐ mới |
| G-2 (câu 2) | bootstrap theo nhóm, không theo ảnh (pseudoreplication); báo **số nhóm thực tế chứa mỗi lớp** theo nhãn người, **không** dùng nhãn thư mục; không đủ nhóm → `INSUFFICIENT_EVIDENCE`; **không đặt số nhóm tối thiểu rồi tuyên bố đủ lực** — 20–30 nhóm có vết là mục tiêu thu thập (V3); sau khi vẽ: mô phỏng power / MDE theo cấu trúc nhóm thật, độ nhạy bỏ-từng-nhóm | trái **sàn cứng** của Grok (≥ 15 đơn vị) / Pilot (≥ 10 anomaly); hợp với V1: đơn vị `good` có thể có vết, "anomaly" là nhãn thư mục | **nhận** — sàn Grok (≥ 30 ảnh / ≥ 15 khối, ≥ 4 khối anomaly-thư-mục) giữ làm **cỡ chia** (quyết trước, từ manifest), **không** làm bằng chứng đủ lực; lực báo bằng MDE + bỏ-từng-khối **sau** khi vẽ (cùng mô phỏng trước của Grok K-4) | FID-019 §3.2b |
| G-3 (câu 3) | top-1 khoá chung đúng để đo tác động detector, nhưng **crop khác nhau → tên cũng đổi** → không được nói "Δ chỉ phản ánh box" · ba số: F1 box **không lớp** · F1 **có lớp** (classifier cố định) · top-1 / top-3 classifier trên proposal khớp · classifier học lại → **đánh giá factorial 2 × 2** (detector cũ / mới × classifier cũ / mới); mốc đóng băng đủ trước lần đọc gold | sửa đúng câu của Claude ("Δ chủ yếu phản ánh box" — V1); factorial bao trùm ý Pilot P-4 / Grok K-5 | **nhận** — §3.5b ghi ba số + factorial khi classifier đổi; giữ luật Grok: classifier khoá tới khi detector `KEPT` (giảm số lần đọc gold) | FID-019 §3.5b · Q8 |
| G-4 (câu 4) | `min_gain` 0 chấp nhận (cổng là cận dưới KTC > 0); **`max_reads` 3 = trần vận hành, không phải 3 lần xác nhận độc lập**; mỗi lần đọc phải có ứng viên + giả thuyết khoá trước, ghi mọi kết quả kể cả REJECTED; không chọn ứng viên trên gold rồi sửa thử tiếp · hết lượt: **freeze model đang dùng, manual-first hoặc candidate shadow mode**, tiếp tục thu nhãn, không promote tự động; không nới cổng | khớp FID-007 (cận dưới KTC > 0 — V1). "manual-first **hoặc** shadow mode" mềm hơn Grok K-6 | **nhận**: trần vận hành · sổ ứng viên (candidate registry) · hết lượt → giữ model hiện hành, ứng viên mới chạy **shadow mode** (sinh nháp, không hiện cho người), không promote · **không nhận** manual-first mặc định (giữ như K-6) — manual-first chỉ khi cảnh báo §3.6 | FID-019 Q4 · §3.4 |
| G-5 (câu 5) | trigger **không** chỉ "N đơn vị": (1) sẵn sàng dữ liệu (`annotation_complete`, không giao gold / test, không lớp thiếu nhãn) · (2) **coverage gain** (lớp hiếm, video / điều kiện mới, hard negative, lỗi model đang sót) · (3) ngân sách · chọn lô = **ngẫu nhiên theo nhóm / video + targeted theo failure taxonomy**, **lưu nguồn chọn / xác suất chọn**; không chỉ lấy ảnh model "không chắc" · luật dừng hai vòng = **tạm dừng vận hành**, không phải "đã bão hoà"; ghi lý do dừng (hết gold / dữ liệu không cải thiện / hết lợi ích công) | khác Pilot / Grok (không targeted). V1: targeted ở vòng 1 cần model dự đoán → thiên lệch; GPT chấp nhận nếu ghi nguồn chọn | **chỉnh nhận:** vòng 1 = ngẫu nhiên phân tầng theo video (ưu tiên video ít ảnh train — Pilot / Grok) · từ vòng 2 cho phép phần targeted ≤ 30 % (đề xuất V3) từ bảng nguyên nhân FN / FP, ghi `selection_source` mỗi ảnh · `due` = checklist 3 phần (người xác nhận) + N theo lớp chính · luật dừng ghi `stop_reason` | FID-019 §3.4 `batch` / `due` · Q9 / Q10 |
| G-6 (câu 6) | E2 giữ (diagnostic; có thể vài fold đại diện, báo **từng video**) · E3 không phải "drift gold" — chỉ **sentinel case-level** (lỗi crop, FP bóng, lớp thiếu, ánh sáng), không tính KTC | ba AI: Pilot giữ nhỏ · Grok bỏ · GPT sentinel | **nhận:** E2 báo từng video · **E3 bỏ dạng loại-khỏi-train** (Grok); vai trò sentinel do canary §3.6 đảm nhận — Andy chốt Q5b | FID-019 §3.2b · Q5b |
| G-7 (câu 7) | 5 ảnh mù chỉ là kiểm nhanh · **tách hai cơ chế:** (1) **safety trigger tức thời** (crop mất cáp, lỗi nặng, mask không sửa được, lớp mới chưa hỗ trợ, video chưa gặp → manual-first ngay) · (2) **drift thống kê** gom nhiều lô · ngưỡng 40 % / 0,10 / 1,5 × = vận hành V3, không phải đã hiệu chuẩn; FP bóng nền ~0 → cần **ngưỡng tuyệt đối** · **replay** các lô đã có nhãn để xem báo động giả / sót rồi khoá policy · mẫu âm bóng phải rà đủ | ý mới (hai cơ chế, ngưỡng tuyệt đối, replay) — V1 hợp lý; replay dùng lô đã vẽ (task 39 / 40–42 …) | **nhận** cả ba; canary 8 ảnh (K-9) thuộc cơ chế (2) | FID-019 §3.6 · Q6 |
| G-8a (câu 8) | ontology chưa được khách xác nhận → version, mapping, luật `other` / `unsure` | = Pilot P-11 | **nhận** (gộp P-11) | FID-019 §3.5b |
| G-8b | **lớp chưa bật nháp nhưng detector vẫn đề xuất** → phải định nghĩa **display / suppress / route-to-review** | **chưa có** trong FID-019 (V1) — thiếu thật | **nhận** — đề xuất: không ẩn box (ẩn = mất vết); hiện với cờ `needs_review` + tên "chưa hỗ trợ", không gợi top-3 | FID-019 §3.4 `push` (mới) |
| G-8c | anchors (ảnh mẫu) rò sang gold → lạc quan | **V0:** ảnh mẫu 112 ảnh thuộc `train_fit`; `inspection_14` toàn vai trò `test`, 0 ảnh train_fit → không chung video | **nhận kiểm** — thêm test: anchors ∩ video I-gold = ∅ | FID-019 §5 |
| G-8d | mask / OBB chưa có gold → cổng box F1 không bảo đảm annotation đủ | đúng (H4) — box F1 không nói gì về mask | **nhận** — báo kèm audit mask / OBB (người đánh dấu đạt / không như task 43) + phút sửa mask; không làm cổng | FID-019 §3.5 |
| G-8e | gold dùng thích nghi nhiều lần → candidate registry, read budget, log bất biến | = G-4 | **nhận** (gộp G-4) | FID-019 §3.4 |
| G-8f | lỗi pipeline / mất dữ liệu → **idempotency, rollback, ghi nguyên tử, khôi phục** | FID-008 có "không ghi đè" + sổ sự kiện (V1); **chưa** có rollback `active_model` / ghi nguyên tử trong FID-019 | **nhận** | FID-019 §2 / §4 / §5 |
| G-8g | detector train trên mọi nhãn nhưng classifier dùng anchors cũ → tên tụt sau → **version riêng hai thành phần**, luật khi nào train lại classifier | khớp G-3 | **nhận** — `provenance.json` tách `detector_version` / `classifier_version`; classifier học lại = ứng viên riêng (factorial) | FID-019 §3.7 |
| G-9A | "physical unit" chưa phải đơn vị độc lập → gọi **`algorithmic_cluster`**, không gọi `verified_physical_unit` tới khi xác nhận; audit mẫu nhóm bằng hình + thời gian, độ nhạy khi **gộp nhóm lân cận** | = Pilot P-13 / Grok K-12; **V0 đã đo** (§2a: khối theo khoảng khung) | **nhận** — đổi tên trong FID; chia + bootstrap theo **khối** (P-14) + báo độ nhạy 3 ngưỡng 60 / 120 / 300 | FID-019 §3.2b |
| G-9B | một video cho handover + gold ≠ hai xác nhận độc lập về domain; dùng I-gold chọn model rồi test bàn giao cùng video → lạc quan | = H14 / Pilot P-15 | **nhận** | FID-019 §3.2b · EXP-060 |
| G-9C | **"bốn trạng thái = Phase 1A đạt" quá rộng**: `NO_VALID_BASELINE` do thiếu provenance / mốc hỏng là **lỗi chuẩn bị**; nghiệm thu 1A phải có **≥ 1 đường KEPT, 1 REJECTED, 1 INCONCLUSIVE**, kiểm rollback, không ghi đè, log đủ, người duyệt | chặt hơn Pilot P-16 / Grok K-12; V1: đường KEPT / REJECTED trên dữ liệu thật không ép được → làm bằng **test tích hợp dữ liệu giả** | **nhận, chỉnh:** tiêu chí §4 Phase 1A = (i) test tích hợp đủ 3 đường + rollback + không ghi đè (dữ liệu giả) **và** (ii) EXP-059 một vòng thật ra trạng thái hợp lệ; `NO_VALID_BASELINE` do lỗi chuẩn bị = **không đạt** | FID-019 §4 · §5 |
| G-10 (II–III) | Quyết định: pipeline GO · gold / promotion **HOLD** · Phase 1A engineering GO · Phase 1B HOLD; chỉ thị 9 mục cho Claude | khớp bảng trên | **nhận** — dùng làm trạng thái FID-019 v0.5 | §3 |

### 2d. Grok vòng 2 — cross-check FID-019 v0.5 trước duyệt — [LVL-CONS-046/grok_r2_fid019_v05.md](LVL-CONS-046/grok_r2_fid019_v05.md) (chép nguyên văn từ `Andy_Note/GROK.md`, sửa 2026-10-26 21:34:23, 3.842 B, sha256 `4fc88e606c84445d…` — khớp bản chép; Andy #1909)
**Kết luận Grok:** **APPROVE với 3 điều kiện nhỏ** (không chặn engineering GO); gold / promotion + Phase 1B vẫn HOLD. Đồng ý Q2–Q11 theo đề xuất. Không có số / dữ liệu mới.

| # | Ý Grok r2 | Claude kiểm (mức) | Nhận | Vào đâu |
|---|---|---|---|---|
| R2-1 | Q2 giữ IoU 0,3 có lớp — **khoá trong Class Card / `project.yaml` trước khi vẽ I-gold** | V0: ~~**chưa có `project.yaml` LineVue**~~ → **đính chính CA-066:** `configs/projects/linevue.project.yaml` có sẵn, chỉ chưa có khoá stage2; `src/lvl/stage2.py` đã bắt buộc `min_gain` / `gold_decision_max_reads` (từ chối nếu thiếu) | **nhận** — ghi vào config dự án khi code, trước khi vẽ | FID-019 v0.6 §3.5b |
| R2-2 | Q6: replay lô cũ (task 39 / 40–42) rồi khoá policy trước lô Stage 1 đầu; không dùng ngưỡng V3 trực tiếp | đã có ở v0.5 §3.6 (V1) | **nhận** (đã có) | §3.6 |
| R2-3 | sửa đồng bộ tài liệu cuối §6 **trong cùng commit APPROVED** | khớp CA-059 | **nhận** | §6 điều kiện (3) |
| R2-4 | rủi ro còn lại: lực ô 16 thấp (cao) · cluster chưa xác nhận · một người · ontology · GPU — không chặn | khớp §6 rủi ro | ghi nhận | — |
**Claude cross-check thêm (V0, 26/10):** (a) **chia theo khối khả thi**: 35 khối = 8 anomaly (6 / 8 / 12 / 14 / 14 / 17 / 19 / 30 ảnh) + 27 good (106 ảnh; 18 khối có ≥ 2 ảnh) → I-gold 4 + 11 khối × 2 ảnh = 30 ảnh làm được; v0.5 ghi "≤ 1–2 ảnh / khối" và "≥ 30 ảnh / ≥ 15 khối" chưa khớp nhau → v0.6 ghi rõ "2 ảnh / khối, thiếu thì thêm khối" · (b) bàn giao với 4 khối anomaly phải lấy nhiều ảnh / khối (như v1) → EXP-060 bootstrap theo khối · (c) **phụ thuộc chưa xử lý:** FID-019 ghi "không APPROVED trước FID-018 v1.5" mà FID-018 §3.5 còn DRAFT và "đường gọn" #1896 chưa chốt → thêm điều kiện (4).

### 2e. GPT vòng 2 — cross-check FID-019 v0.5 trước duyệt — [LVL-CONS-046/gpt_r2_fid019.md](LVL-CONS-046/gpt_r2_fid019.md) (chép nguyên văn từ `Andy_Note/GPT.md`, sửa 2026-10-26 21:35:00, 9.406 B, sha256 `42426dbb0e6e9ffe…` — khớp bản chép; Andy #1910)
**Kết luận GPT:** **CONDITIONAL APPROVE** — duyệt hướng thiết kế + engineering; giữ APPROVED chính thức tới khi sửa 4 P0 **và** FID-018 v1.5 APPROVED; sửa xong, không đổi kiến trúc / cổng → APPROVED **không cần vòng tư vấn mới**. Đồng ý Q2–Q11 (Q3 có điều kiện dry-run, Q8 sửa mâu thuẫn đọc gold).

| # | Ý GPT r2 | Claude kiểm (mức) | Nhận | Vào đâu |
|---|---|---|---|---|
| GR-1 (P0-1) | dry-run chia khối chỉ trên manifest: số khối / ảnh / khối anomaly mỗi tập · I-gold ≥ 30 ảnh / ≥ 15 khối · bàn giao ~50 · không trùng khối / ảnh / vùng khung gần · seed + sha · không đạt → `SPLIT_INFEASIBLE`, không nới luật | **V0 đã chạy** (scratchpad `split_v2_dryrun.py`, manifest v4 sha `bd8159be…` = manifest của `handover50_v1`): seed 20261026 → I-gold 15 khối / 30 ảnh (4 khối anomaly) · bàn giao 16 khối / 50 ảnh (25 anomaly / 25 good, 4 khối anomaly) · trùng 0 / 0 · khoảng khung gần nhất 120 · **1000 / 1000 seed OK**. Không ghi tệp chia (chờ APPROVED) | **nhận — đạt** | FID-019 v0.7 §3.2b |
| GR-2 (P0-2) | **factorial 2 × 2 mỗi ô một lần đọc mâu thuẫn `max_reads` 3**; Phase 1A chỉ detector + classifier cố định; classifier mới chấm trên tập phát triển riêng; định nghĩa "một lần đọc" = mở gold cho một quyết định ứng viên đã đăng ký; factorial trên I-gold chỉ với protocol + ngân sách riêng khai trước | **đúng — lỗi của Claude ở v0.5** (V1: 4 > 3) | **nhận** | §3.5b |
| GR-3 (P0-3) | `MODEL_KEPT` có thể do crushed trong khi mold / deposit giảm nhưng dưới ngưỡng nhóm → tách `candidate_model_status` / `class_enablement[lớp]` / `pipeline_validation_status`; `NOT_VALIDATED_FOR_CLASS`; test "micro-F1 tăng, lớp hiếm giảm / thiếu nhóm" | đúng (V1: FID-007 chỉ phủ quyết lớp ≥ 5 nhóm) | **nhận** | §3.5b · §5 |
| GR-4 (P0-4) | test khôi phục lỗi: push một phần → retry không nhân đôi · pull mất kết nối → không đánh dấu hoàn tất · sửa CVAT sau pull → không ghi đè bản mới · keep bị ngắt → `active_model` hợp lệ · rollback giữ nhãn người · round-trip mask / OBB / lớp / top-3 | chưa có đủ trong v0.6 (V1) | **nhận** | §4 (i) · §5 |
| GR-5 | phụ thuộc FID-018 v1.5: duyệt có điều kiện được, APPROVED chính thức chỉ sau FID-018 v1.5 APPROVED | = điều kiện (4) v0.6 | **nhận** | §6 |

## 3. Kết luận + việc (Pilot + Grok + GPT — v1.0)
### 3.0 Phương án tốt nhất (đề xuất cho Andy duyệt → FID-019 v0.5)
**Trạng thái:** FID-019 engineering **GO** (CLI, adapter, provenance, sổ ứng viên, evaluate / keep, rollback, giám sát) · **gold / promotion HOLD** tới khi Andy chốt Q5 + QĐ supersede · Phase 1B HOLD (M0) — GPT; Pilot / Grok không phản đối.

**Ba AI đồng thuận (vào FID ngay khi Andy duyệt):**
1. **Chia lại `inspection_14`** trước khi mở ảnh (b): `handover50_v1` **supersede** bằng `handover50_v2` — ghi lý do (CA-065), thời điểm, seed, người duyệt; không chạy model trên v1; sau khi vẽ không đổi tập tiếp.
2. **Đơn vị thống kê = khối** (gộp `algorithmic_cluster` liền kề theo khoảng khung, ngưỡng ghi trước) — chia và bootstrap theo khối; báo độ nhạy 60 / 120 / 300 khung; không bootstrap theo ảnh.
3. **Cỡ chia:** I-gold ≥ 30 ảnh / ≥ 15 khối, gồm ≥ 4 khối anomaly-thư-mục (Grok); bàn giao ~50 ảnh — **không** gọi là đủ lực; lực báo bằng mô phỏng trước (Grok) + MDE / bỏ-từng-khối sau khi vẽ (GPT); số nhóm có vết theo **nhãn người**, không theo thư mục.
4. **Ô 16:** giữ cổng FID-007 · classifier khoá chung (khoá tới khi detector `KEPT`) · báo **ba số** (F1 không lớp · F1 có lớp · top-1 / top-3 trên proposal khớp) · classifier đổi → factorial 2 × 2 · `min_gain` 0 · `max_reads` 3 = trần vận hành + sổ ứng viên · hết lượt → giữ model hiện hành, ứng viên shadow mode, không promote.
5. **Báo cáo:** "single-video (`inspection_14`) · algorithmic clusters · ≤ 8 khối anomaly" · `pipeline validated` ≠ `model validated` · ">50 % lần đọc INCONCLUSIVE → low statistical power".
6. **Phase 1A nghiệm thu** = test tích hợp đủ đường KEPT / REJECTED / INCONCLUSIVE + rollback + không ghi đè (dữ liệu giả) **và** một vòng thật EXP-059 ra trạng thái hợp lệ; `NO_VALID_BASELINE` do lỗi chuẩn bị = không đạt.
7. **Lô Stage 1:** vòng 1 ngẫu nhiên phân tầng video (ưu tiên video ít ảnh train) · từ vòng 2 targeted ≤ 30 % theo bảng nguyên nhân, ghi `selection_source` · `due` = checklist sẵn sàng / coverage / ngân sách + N theo lớp chính · luật dừng = tạm dừng có `stop_reason`.
8. **Giám sát:** safety trigger tức thời (manual-first ngay) tách khỏi drift thống kê nhiều lô · ngưỡng V3 + ngưỡng tuyệt đối FP bóng · replay lô cũ để khoá policy · mẫu âm = ảnh đã kiểm toàn ảnh, 0 vết.
9. **Bổ sung thiết kế:** lớp chưa bật nháp → hiện với `needs_review`, không ẩn · `provenance.json` + `video_scope`, `detector_version` / `classifier_version` · rollback `active_model`, ghi nguyên tử, chạy lại an toàn · test anchors ∩ video I-gold = ∅ · audit mask / OBB báo kèm · kiểm soát đổi ontology.

**Andy cần chốt (ba AI khác nhau / đổi quyết định cũ):**
- (a) **QĐ supersede `handover50_v1` → v2** (đổi khoá QĐ 65) + ngưỡng khối (đề xuất **120 khung**).
- (b) **E3:** bỏ dạng loại-khỏi-train (Grok / GPT) hay giữ nhỏ (Pilot) — đề xuất **bỏ**.
- (c) **Canary:** 5 (Pilot) / 8 (Claude) / 8–10 (Grok) ảnh mù mỗi lô — đề xuất **8**.
- (d) **Hết `max_reads`:** giữ model hiện hành + ứng viên shadow (Claude, GPT một nhánh) hay **manual-first** (Grok, GPT nhánh kia) — đề xuất giữ model hiện hành.
- (e) Targeted ≤ 30 % từ vòng 2 (GPT) hay chỉ ngẫu nhiên phân tầng (Pilot / Grok).

### 3.1 Việc
- Sau khi Andy chốt (a)–(e): **FID-019 v0.5** (theo 3.0) · README EXP-059 / 060 đồng bộ (đã liệt kê ở FID-019 §6) · QĐ mới + nguồn nguyên văn.
- Script chia mới (`handover50_v2` + I-gold, theo khối, chỉ đọc manifest) — chỉ chạy sau QĐ.
- CONS_CONTEXT v1.2 khi phương án gold chốt.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
| Ý | Nguồn | Vì sao |
|---|---|---|
| I-gold tối thiểu ≥ 10 đơn vị anomaly | Pilot P-3 | V0: `inspection_14` chỉ có 8 đơn vị anomaly tổng — không làm được |
| Dùng micro-pilot làm bằng chứng cho ô 16 | Pilot P-2 | micro-pilot đo công người, không đo model tốt hơn trên gold |
| Chọn lô Stage 1 theo lớp hiếm ở vòng 1 | Pilot P-7 (một phần) | trước khi vẽ chỉ biết lớp qua dự đoán model → thiên lệch chọn; từ vòng 2 cho targeted có ghi nguồn (GPT G-5) |
| Trạng thái mới `MODEL_FROZEN` | Pilot P-5 | FID-007 APPROVED đã có hành vi "dừng so" — không thêm trạng thái; ghi sự kiện `MAX_READS_REACHED` |
| Hết `max_reads` → **chỉ** manual-first | Grok K-6 (GPT một nhánh) | model hiện hành đã được giữ bằng lần đọc hợp lệ; bỏ nháp khi không có tín hiệu xấu là mất lợi ích không căn cứ — manual-first do cảnh báo §3.6 quyết (Andy chốt (d)) |
| Đặt số nhóm tối thiểu rồi tuyên bố đủ lực | Grok K-3 (một phần) | GPT G-2: số nhóm chỉ là cỡ chia; lực phải đo (MDE) |
| Nguồn gold độc lập khác ngoài `inspection_14` | GPT G-1 (c) | V0: không có video mới (QĐ 148), `hold` chỉ 1 video / 4 ảnh good chưa dùng |

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-26 | §2e GPT vòng 2 cross-check (Andy #1910): CONDITIONAL APPROVE, 4 P0 — nhận cả 4 (P0-2 = lỗi Claude: factorial vs `max_reads`); dry-run chia khối V0 đạt (1000 / 1000 seed) → FID-019 v0.7 |
| v1.1 | 2026-10-26 | §2d Grok vòng 2 cross-check FID-019 v0.5 (Andy #1909): APPROVE với 3 điều kiện — nhận cả 3; Claude thêm V0 khả thi chia khối + điều kiện (4) phụ thuộc FID-018 v1.5 §3.5 → FID-019 v0.6 |
| v1.0 | 2026-10-26 | **DONE** — §2c GPT 17 ý (Andy #1907; GO engineering / HOLD gold-promotion): nhận 13 · chỉnh 3 · không nhận 1 phần (manual-first mặc định sau `max_reads`) · §3.0 phương án tốt nhất (9 điểm đồng thuận) + 5 điểm Andy chốt · §4 không nhận 7 ý |
| v0.3 | 2026-10-26 | §2b Grok 12 ý (Andy #1906; trả lời trong cùng phiên CONS-045 — dòng 1–29 tệp là trả lời cũ): nhận 9 · chỉnh 2 · không nhận 1 phần ("chỉ manual-first" sau `max_reads`); so hai AI: cùng 7 điểm, khác 3 (E3 · canary · cỡ I-gold). Chờ GPT |
| v0.2 | 2026-10-26 | §2a Pilot 17 ý (Andy #1905): nhận 10 · chỉnh 5 · không nhận 2 phần (micro-pilot cho ô 16 · chọn lô theo lớp hiếm dự đoán); kiểm V0 đơn vị liền kề → đề xuất chia / bootstrap theo **khối** (P-14). Chờ GPT / Grok |
| v0.1 | 2026-10-26 | Soạn câu hỏi (Andy #1903 / #1904) từ FID-019 v0.4 — 9 câu G1–G5; mục B sửa tiền đề chia `test` của CONS-045 (CA-065) |
