H1 — Đọc kết quả

P0: Chưa đủ căn cứ khoá RF-DETR ô dải cáp làm nguồn chính (R@10 0,52 / P 0,60 bản thử 45 ảnh; ΔR +0,23 vs N3 trên VALID 3 video). Rủi ro lớn nhất: VALID quá nhỏ + checkpoint best chọn trên chính VALID + cùng tuyến cáp → lạc quan; box cả dải còn 11–15 %. Cách kiểm: chạy bản chính thức ~90 ảnh (sau task 44) với checkpoint cuối ghi trước → chấm một lần trên GT3 (ghép tâm 1–1, K=10); nếu ΔR ≥ +0,05 vs N3 và P ≥ 0,5 trên ≥ 2/3 video GT3 thì mới PROVISIONAL_WINNER.
P0: Luật lọc “cạnh ngắn ≥ 0,8 bề rộng dải” đặt sau khi xem số → không chấp nhận ghi trước nguyên xi. Thay bằng luật diện tích/tỉ lệ cạnh khóa trước (vd max(area_box / area_cable_tile) ≤ 0,6 hoặc max_side ≤ 0,7 * width_cable) dựa trên phân vị box người đã có. Cách kiểm: áp luật mới trên bản thử đã lưu → so R/P với bản không lọc trên VALID; chỉ giữ nếu không giảm R rõ.
P1: Đọc đúng — GPT chia đoạn tăng R nhưng phá ngân sách FP; kho sạch và Qwen câu mới không cứu mold. Đóng hẳn nhánh Qwen kiểm lần hai và GPT làm nguồn chính; giữ bản đồ bất thường chỉ cho khách chưa có nhãn (như đã ghi). Cách kiểm: không cần chạy lại; nếu khách mới không có nhãn thì đo AUROC mold/deposit trên kho sạch vs kho cũ.

H2 — Cải thiện RF-DETR

P0: Thứ tự ưu tiên sau task 44 (~90 ảnh): (a) thêm nhãn Stage 1 trên hold chưa dùng → (b) hard-negative bóng + tăng mẫu lớp hiếm/vết ≤13 px → (c) cỡ ô/độ chồng → dừng khi R@10 ≥ 0,55 hoặc ΔR < +0,03 trên GT3 sau 2 vòng. (d)(e)(f) chỉ sau khi (a)(b) bão hòa. Cách kiểm: mỗi bước chấm một lần trên GT3 (checkpoint cuối, luật lọc khóa trước); dừng nếu không thỏa luật 2b.
P1: Ưu tiên 1 lớp (defect) cho nguồn nháp (R0-tile 0,49 gần R1-tile 0,52, INCONCLUSIVE; tên đã tách sang ảnh mẫu). Cách kiểm: train cả hai trên ~90 ảnh → so R@10 / P / FP trên GT3; chọn 1 lớp nếu ΔR ≤ 0,03 và FP thấp hơn.

H3 — Thiết kế EXP-057

P0: Phần B + C chưa đủ quyết ô 5 thời điểm A. Thiếu: (1) số phút trung vị sửa nháp vs vẽ tay có KTC, (2) tỉ lệ vết sót người thêm trên nháp, (3) audit mù chất lượng mask/OBB trên ≥ 10 ảnh. Cách kiểm: micro-pilot 6 ảnh + audit 2 ảnh → nếu thời gian sửa ≤ 70 % vẽ tay và tỉ lệ sót ≤ 15 % thì PILOT_WITH_DRAFTS; ngược lại PILOT_MANUAL.
P1: Giữ SAM 3 M0 từ box RF-DETR trước khi đo công người; chỉ so M0/M2 nếu mask_dat trên VALID cho thấy IoU thấp. Chấm mask tạm bằng overlap với box người (proxy) hoặc người chấm “đạt/không đạt” trên 20 box. Cách kiểm: trên VALID, tính % mask “đạt” + thời gian chỉnh mask; nếu < 80 % đạt thì thử M2 trước M0.
P1: Hiển thị top-3 tên + ảnh mẫu cạnh box trong CVAT; đo thời gian chọn tên + tỉ lệ người giữ gợi ý vs đổi. Cách kiểm: micro-pilot chia 2 nhóm (có/không top-3) trên 6 ảnh → so phút/ảnh và accuracy tên so với Class Card.

H4 — Dữ liệu, gold, model

P0: Nguyên tắc F3 đúng. Bắt buộc làm lại từ đầu chỉ: (1) RF-DETR chính thức sau task 44 (checkpoint + luật lọc ghi trước), (2) mọi ảnh đánh giá mới (micro-pilot/M0/Stage1/D5 từ hold chưa dùng). Cách kiểm: manifest sha + danh sách video khóa trước mỗi EXP.
P0: Phân bổ từ hold 400 + test 226 (1 video): micro-pilot 6 (hold, 3 video khác nhau) · M0 30 (hold, xen kẽ) · Stage 1 vòng 1 50 (hold) · D5 30 (hold, ≥15 lành + 15 có vết, khác video) · gold_final 40 (test) · bàn giao 50 (test còn lại). Xin khách thêm ≥ 2 video trước D5 nếu hold còn < 200 ảnh sạch. Cách kiểm: bảng phân bổ video/ảnh khóa trước; không dùng chung video giữa D5 và test.
P1: D5 = 25–30 ảnh (½ lành, ½ có vết), vẽ mù một người, nhiều lớp + unsure, từ hold khác video. Giữ cổng ô 16 = box F1 @ IoU 0,3 có xét lớp (FID-007) vì đã khóa trước; chỉ chuyển ghép tâm nếu D5 cho thấy IoU 0,3 quá khắt với box mảnh. Cách kiểm: vẽ D5 trước khi train Stage 2; chấm bootstrap theo đơn vị.
P0: Chọn (c) xin video mới nếu được; nếu không thì (a) 50 bàn giao / ~33 đơn vị cho gold_final (giữ test nguyên video). Cách kiểm: nếu xin được → tách theo video; nếu không → random 50/176 còn lại, khóa trước khi chạy.
P1: RF-DETR Small đủ cho Phase 1 (đã fit 6 GB, train nhanh). Chỉ thử Medium nếu R@10 < 0,50 sau ~90 ảnh. Qwen chỉ tách dải + EXP-061 là hợp lý. Cách kiểm: benchmark thời gian/VRAM Medium trên 1 epoch; nếu > 5 GB hoặc train > 20 phút thì dừng.

H5 — Lộ trình + rủi ro

P0: Thứ tự D1→D10 đúng hướng nhưng micro-pilot (D3) chạy trước task 44 bằng bản thử có rủi ro sai kết luận (model yếu → thiên về FROM_SCRATCH). Sửa: D1 trước → D3/D4 sau model chính thức. Cách kiểm: nếu micro-pilot bản thử cho FROM_SCRATCH thì vẫn chạy lại sau D1.
P0: Rủi ro lớn nhất = automation bias + drift video/mùa/ánh sáng trên một người + một khách. Cảnh báo trong pipeline: (1) % box người thêm/sửa mỗi lô, (2) R proxy trên 5 ảnh hold ngẫu nhiên mỗi 50 nhãn, (3) cảnh báo khi FP bóng > 1,5× trung vị. Cách kiểm: log tự động trong CVAT adapter; dừng Stage 2 nếu % thêm > 40 % hoặc R proxy giảm ≥ 0,10.
TIẾP TỤC TƯ VẤN CẢI TIẾN LINE VUE. ## 1. Câu hỏi (dán nguyên phần này cho AI)
Bạn đã nhận bối cảnh dự án (CONS_CONTEXT v1.1). Phiếu này hỏi về **phần sau ô 5** — tích hợp pipeline, vòng Stage 1 → Stage 2 và gold để giữ / bỏ model. Bạn không đọc được kho mã; mọi thông tin cần ở dưới. Mức chắc chắn: **V0** = đã đo / đếm trên dữ liệu thật · **V1** = suy từ số đã đo · **V3** = ước lượng.
### A. Trạng thái khi hỏi (V0, 26/10)

Stage 0 **chưa đóng chính thức**: nguồn nháp tốt nhất = RF-DETR Small ô 512 px dọc dải cáp, PROVISIONAL_WINNER trên VALID (15 ảnh / 3 video). Còn chờ: rà 53 ảnh cũ (task 44) → train chính thức ~90 ảnh (checkpoint cuối, luật lọc box cả dải ghi trước) → GT3 một lần → micro-pilot 6 ảnh + lô M0 30 ảnh đo công người (Phase 1B).
FID-019 = thiết kế phần **sau** ô 5. Câu hỏi ở đây **không** bàn lại nguồn nháp / luật 2b / ô 5 (đã hỏi ở CONS-045).

### B. Phát hiện mới khi rà lại (V0 — sửa tiền đề phiếu trước)
Phiếu CONS-045 hỏi chia test (inspection_14, 226 ảnh / 83 đơn vị vật lý) theo "(a) 50 / 33 đơn vị · (b) 30 / 53". Đếm lại từ manifest:
text|                                                                                                             | Đơn vị                          | Ảnh                                                            |
| ----------------------------------------------------------------------------------------------------------- | ------------------------------- | -------------------------------------------------------------- |
| `inspection_14` tổng                                                                                        | 83                              | 226                                                            |
| — thư mục khách `anomaly`                                                                                   | **8**                           | 120                                                            |
| — thư mục khách `good`                                                                                      | 75                              | 106                                                            |
| **Tập bàn giao đã khoá 19/10** (`handover50_v1`, chọn mù chỉ đọc manifest, seed ghi sổ, **chưa ai mở ảnh**) | 33 = **cả 8 anomaly** + 25 good | 50 = 25 anomaly (7 đơn vị lấy 3 ảnh, 1 đơn vị 4 ảnh) + 25 good |
| **Còn lại cho gold**                                                                                        | 50 — **toàn `good`, 0 anomaly** | 69                                                             |

Nhãn thư mục khách **không đáng tin** (ở tập khác: thư mục good 113 / 128 ảnh người xét có vết) → đơn vị "good" vẫn **có thể** có vết, nhưng ở inspection_14 **chưa biết** (không mở ảnh — V3).
"Đơn vị vật lý" = nhóm khung gần nhau của cùng một đoạn cáp (physical_status = unverified cả 226 ảnh — nhóm do thuật toán, chưa người xác nhận).
Khách **không có video mới** (QĐ 148). Mọi video khác đã có ảnh dùng cho train / VALID / GT3 / ảnh mẫu. hold chỉ còn 1 video (4 ảnh good) chưa dùng.

### C. Thiết kế FID-019 v0.4 (tóm tắt)

**Pipeline một người dùng** (lệnh status · batch · draft · push · pull · enough · train · due · evaluate · keep): nguồn nháp gọi model thật; adapter train RF-DETR ô dải cáp (checkpoint cuối, model mới mức candidate, không tự bật); mọi bước ghi sổ sự kiện, không ghi đè; provenance.json cho mọi artefact khoá.
**Dữ liệu:** lô Stage 1 = 40–60 ảnh train_fit chưa vẽ (1.223 ảnh sẵn) · train = mọi ảnh đã vẽ hết lớp · ảnh bóng đã duyệt "không vết" vào train làm mẫu âm.
**Đánh giá độc lập không video mới:** **E1** chia inspection_14 theo đơn vị → **I-gold** (gold decision cho ô 16 + gold_final) và **I-handover** (bàn giao một lần) · **E2** kiểm chéo bỏ-một-video RF-DETR trên train — **chỉ báo độ phân tán** giữa video, không chọn cấu hình · **E3** để dành video ít dùng khỏi train Stage 2 để theo dõi drift — ứng viên inspection_47 (4 đơn vị) + inspection_49 (2 đơn vị).
**Ô 16 "Kept if better on the gold set"** (luật FID-007, đã duyệt trước khi có dữ liệu LineVue): Δ = F1(ứng viên) − F1(đang dùng), **box F1 @ IoU 0,3 có xét lớp**, gộp vi mô, ghép cặp cùng ảnh, KTC 95 % bootstrap theo đơn vị · **giữ** khi KTC Δ gộp > 0 **và** không lớp nào (≥ 5 nhóm đơn vị) giảm rõ · lớp < 5 nhóm → INSUFFICIENT_CLASS_EVIDENCE (báo, không phủ quyết, không bật nháp lớp đó) · kết quả: MODEL_KEPT / MODEL_REJECTED / MODEL_INCONCLUSIVE / NO_VALID_BASELINE — cả bốn đều là "vòng chạy đúng" (Phase 1A) · min_gain + gold_decision_max_reads khai trước, thiếu → code từ chối · "giữ model" (cấp ứng viên) tách khỏi "bật nháp lớp nào" (cấp lớp, theo thời gian sửa vs vẽ tay).
**Mốc / ứng viên / lớp ở ô 16 (FID-007 chưa nói cho LineVue):** mốc = cấu hình nguồn nháp khoá ở ô 5, đóng băng trước lần đọc gold đầu · ứng viên = RF-DETR train lại trên mọi nhãn đã duyệt · **RF-DETR 6 lớp không gọi tên được** (top-1 0,21–0,42, dồn về 1 lớp — V0) → đề xuất lớp khi chấm = **top-1 của bộ gọi tên ảnh mẫu (DINOv2 + logistic), giống nhau cho mốc và ứng viên** → Δ chủ yếu phản ánh box.
**Giám sát mỗi lô** (ngưỡng đề xuất): % box người thêm · % sửa / xoá · % đổi tên (ngoài top-3) · % mask vẽ lại · phút / ảnh · % vết ngoài khung cáp · FP trên bóng · **R kiểm tra** = 5 ảnh đầu mỗi lô Andy vẽ mù trước khi mở nháp → **manual-first** cho lô sau khi % thêm > 40 % · R kiểm tra giảm ≥ 0,10 · FP bóng > 1,5 × trung vị · video chưa có trong train.
**Số cần chốt (đề xuất Claude):** min_gain = **0** (chủ dự án đã chốt 0 cho dự án thử trước; KTC đã co theo số đơn vị) · gold_decision_max_reads = **3** (I-gold là tập độc lập duy nhất) · retrain_trigger: vòng 1 train khi người chọn "đủ nhãn", vòng sau N = số đơn vị của một lô Stage 1 · **luật dừng**: thôi thêm vòng khi 2 vòng liên tiếp REJECTED / INCONCLUSIVE hoặc chạm max_reads → báo người.

### D. Bảng "không sót" — vấn đề từ Stage 0 và chỗ xử lý trong FID-019 (rút gọn)
text| #       | Vấn đề (V0)                                                | Xử lý                                                                             |
| ------- | ---------------------------------------------------------- | --------------------------------------------------------------------------------- |
| H1      | RF-DETR mới `PROVISIONAL` (VALID 3 video, 1 video 1 ảnh)   | không gọi DEPLOY_READY; pipeline dùng cấu hình sau train chính thức + GT3 một lần |
| H2      | luật lọc box cả dải chọn sau khi xem (bỏ 14 TP / 3 FP)     | lưu nháp thô trước lọc để đo lại                                                  |
| H3      | checkpoint `best` chọn trên VALID                          | checkpoint cuối; không chọn epoch trên VALID / gold                               |
| H4      | F1 IoU 0,3 thấp với box mảnh                               | giữ cổng FID-007, luôn báo kèm ghép tâm 1–1 + F1 không xét lớp                    |
| H5      | tên RF-DETR không dùng được                                | lớp ở ô 16 lấy từ bộ gọi tên ảnh mẫu khoá chung                                   |
| H6      | lớp hiếm (discoloration 1 vết VALID · welded · deposit 10) | `INSUFFICIENT_CLASS_EVIDENCE`, không bật nháp                                     |
| H7      | thiếu ảnh bóng trong train → học bóng = lỗi                | mẫu âm bóng + giám sát FP bóng                                                    |
| H8–H9   | thư mục `good` bẩn; FP trên ảnh lành chưa ước được         | "ảnh sạch" = người vẽ mù không có vết; FP / ảnh sạch đo trên I-gold               |
| H10     | recall nháp ~0,44–0,52 → người tưởng đã đủ                 | kiểm toàn ảnh bắt buộc + `manual-first`                                           |
| H11     | vết ngoài khung cáp 0 / 172 · 0 / 254 — chưa đo video khác | giám sát mỗi lô + trên I-gold                                                     |
| H12     | GPT chia đoạn / bản đồ / Qwen kiểm: không đạt              | không chạy mặc định                                                               |
| H13     | `hold` hết video độc lập                                   | lô Stage 1 lấy `train_fit` chưa vẽ                                                |
| H14     | cùng tuyến cáp, không định danh cáp                        | ghi "single-video (`inspection_14`)", không tuyên bố tổng quát hoá                |
| H15     | một người vừa vẽ train, gold, audit                        | I-gold vẽ mù, vẽ trước khi có kết quả Stage 2                                     |
| H16     | mold / deposit chưa được khách xác nhận                    | ghi "ontology v1.5 nội bộ"                                                        |
| H17–H19 | provenance · Phase 1A ≠ 1B · GT3 chỉ một lần               | `provenance.json` · báo riêng 1A / 1B · GT3 không dùng ở ô 16                     |
| H20     | 24 → 45 ảnh: ΔR +0,02 (KTC qua 0) — chưa biết bão hoà      | luật dừng vòng Stage 2                                                            |
### E. Quyết định đã có (không cần bàn lại trừ khi thấy sai rõ)
Không có video mới (QĐ 148) · test bàn giao ~50 ảnh chọn mù, chạy một lần (QĐ 65) · chia mọi tập **theo đơn vị**, không theo ảnh · gold không train / không làm ảnh mẫu · không đổi cổng / tập sau khi xem kết quả · Phase 1A / 1B báo riêng · luật ô 16 FID-007 (mục C4) đã duyệt — chỉ đổi bằng quyết định **trước** khi vẽ I-gold.
### F. Đã hỏi trước (không cần nhắc lại)
CONS-045: nguồn nháp RF-DETR, luật lọc, R0 / R1, micro-pilot / M0, giữ cổng FID-007 (GPT + Grok đồng ý; Pilot muốn ghép tâm 1–1 + gold một lớp), chia test (hỏi trên tiền đề sai — mục B), giám sát automation bias.
### G. Câu hỏi
**G1 — Gold decision khi không có video mới (P0):**

Với số ở mục B, chọn cách nào: **(a)** giữ handover50_v1 đã khoá → I-gold = 50 đơn vị good còn lại (0 đơn vị anomaly) · **(b)** chia lại có ghi trước (handover50_v2, seed mới, vẫn không mở ảnh): 8 đơn vị anomaly chia 4 / 4, phần good bù sao cho bàn giao ~50 ảnh · **(c)** cách khác (vd I-gold nhiều ảnh / đơn vị anomaly, khung cách xa, bootstrap theo đơn vị)? Chọn lại một tập đã khoá nhưng **chưa ai mở** có phải là vi phạm "không đổi tập sau khi xem" không?
Gold chỉ có ≤ 4–8 đơn vị anomaly (hoặc 0) thì cổng ô 16 (KTC bootstrap theo đơn vị) **còn ý nghĩa không**? Nếu gần như chắc ra MODEL_INCONCLUSIVE, nên: giữ nguyên và chấp nhận (Phase 1A vẫn đạt vì vòng chạy đúng) · đổi đơn vị bootstrap (ảnh thay vì đơn vị — giả định độc lập yếu hơn) · hay bổ sung bằng chứng khác (E2, đường học)? Cỡ I-gold tối thiểu bạn đề xuất?

**G2 — Ô 16 cho LineVue:**
3. Lớp khi chấm "có xét lớp" lấy từ **top-1 bộ gọi tên ảnh mẫu khoá chung** cho mốc và ứng viên (C5) — hợp lý không? Nếu bộ gọi tên cũng học lại từ nhãn mới mỗi vòng thì nên chấm thế nào để tách tác dụng box và tên?
4. min_gain = 0 và gold_decision_max_reads = 3 cho một gold ~50 ảnh / 1 video — hợp lý? Khi chạm giới hạn đọc mà không có video mới để làm mới gold thì làm gì?
**G3 — Vòng Stage 1 → Stage 2:**
5. retrain_trigger và **luật dừng** ở C7 — có thiếu điều kiện nào (vd theo lớp, theo video mới vào lô)? Lô Stage 1 lấy train_fit chưa vẽ: nên chọn ngẫu nhiên theo video, ưu tiên video ít ảnh trong train, hay ưu tiên lớp hiếm (rủi ro thiên lệch chọn)?
6. E2 (bỏ-một-video, chỉ báo phân tán) và E3 (để dành 4 + 2 đơn vị) **có đáng chi phí không** khi tập quá nhỏ? Bỏ E3 hay thay bằng gì?
**G4 — Giám sát người-máy:**
7. "R kiểm tra" = 5 ảnh mù / lô 40–60 ảnh: đủ để bắt drift không, hay chỉ là nhiễu? Ngưỡng manual-first (40 % · 0,10 · 1,5 ×) có cần đổi? Mẫu âm bóng trong train có rủi ro gì (vd bóng che vết thật)?
**G5 — Không sót:**
8. Bảng D (H1–H20): còn vấn đề nào từ kết quả Stage 0 (mục bối cảnh §6–§7) **chưa** được xử lý trong thiết kế sau ô 5? Có điểm nào trong FID-019 **mâu thuẫn** với luật đã khoá (mục E / bối cảnh §8–§9)?
9. **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai — đặc biệt ở cách hiểu "đơn vị vật lý", ở việc dùng một video cho cả bàn giao và gold, và ở giả định "cả bốn trạng thái ô 16 đều là Phase 1A đạt".
**Dạng trả lời mong muốn:** mỗi ý một dòng, đánh số theo câu 1–9, ghi **P0** (chặn) / **P1** (nên) / **P2** (tuỳ chọn), kèm **cách kiểm** (đo gì, trên tập nào). Mỗi câu: quan điểm · lý do · nguồn (nếu có, có link) · độ tin cậy (cao / vừa / thấp). Không chắc thì nói không chắc; không bịa nguồn. Không cần nhắc lại phần đã có ở E / F.1. P0: Chọn (b) chia lại handover50_v2 ghi trước (seed mới, không mở ảnh): chia 8 đơn vị anomaly 4/4, bù good để bàn giao ~50 ảnh; I-gold nhận phần anomaly còn lại + good. Giữ handover50_v1 (0 anomaly) làm I-gold gần như chắc MODEL_INCONCLUSIVE và mất lực thống kê. Chọn lại tập đã khoá nhưng chưa ai mở ảnh không vi phạm “không đổi tập sau khi xem kết quả” vì chưa có kết quả nào được xem.

Quan điểm: Ưu tiên cân bằng anomaly/good cho gold quyết định. Lý do: Thư mục khách không đáng tin + 0 anomaly → cổng bootstrap theo đơn vị mất ý nghĩa. Nguồn: Mục B + QĐ 65/101. Độ tin cậy: cao.

Cách kiểm: Khóa manifest handover50_v2 + seed trước khi mở bất kỳ ảnh nào; đếm đơn vị anomaly/good sau chia.2. P0: Cổng ô 16 với ≤ 4–8 đơn vị anomaly (hoặc 0) vẫn có ý nghĩa hình thức nhưng gần như chắc ra MODEL_INCONCLUSIVE → chấp nhận và báo Phase 1A đạt vì “vòng chạy đúng”. Không đổi sang bootstrap theo ảnh (giả định độc lập yếu hơn). Bổ sung bằng chứng E2 (phân tán video) + đường học (số nhãn vs R proxy). Cỡ I-gold tối thiểu đề xuất: ≥ 30 ảnh / ≥ 15 đơn vị (trong đó ≥ 4 anomaly nếu có thể).

Quan điểm: Giữ nguyên luật FID-007, không hạ chuẩn thống kê. Lý do: KTC bootstrap theo đơn vị đã khai trước; hạ xuống ảnh sẽ thiên vị. Nguồn: FID-007 + mục B. Độ tin cậy: cao.

Cách kiểm: Chạy bootstrap giả lập trên 4–8 đơn vị anomaly giả định → quan sát tỷ lệ INCONCLUSIVE; nếu > 70 % thì ghi rõ hạn chế trong báo cáo Phase 1A.3. P1: Lớp khi chấm lấy từ top-1 bộ gọi tên ảnh mẫu khoá chung (cùng checkpoint cho mốc và ứng viên) là hợp lý — Δ chủ yếu phản ánh box. Nếu bộ gọi tên học lại từ nhãn mới mỗi vòng thì khóa bộ gọi tên tại thời điểm ô 5 (không học lại) để tách tác dụng box vs tên; chỉ cho phép học lại sau khi model box đã MODEL_KEPT.

Quan điểm: Tách box và tên để Δ sạch. Lý do: RF-DETR 6 lớp đã chứng minh không gọi tên được (V0). Nguồn: EXP-056 + C5. Độ tin cậy: cao.

Cách kiểm: Trên I-gold, so F1 có xét lớp (top-1 cố định) vs F1 không xét lớp; nếu chênh > 0,05 thì báo riêng.4. P1: min_gain = 0 và gold_decision_max_reads = 3 hợp lý cho gold ~50 ảnh / 1 video (KTC đã co theo số đơn vị). Khi chạm giới hạn đọc mà không có video mới: dừng vòng Stage 2, báo MAX_READS_REACHED, chuyển sang giám sát drift trên E3 + R kiểm tra; không tự bật model mới.

Quan điểm: Giữ ngưỡng đã chốt trước. Lý do: Chủ dự án đã chốt 0; 3 lần đọc là trần hợp lý khi gold độc lập duy nhất. Nguồn: C7 + quyết định dự án thử trước. Độ tin cậy: vừa.

Cách kiểm: Log số lần đọc gold; khi = 3 thì khóa model hiện tại và chỉ cho phép “manual-first”.5. P1: retrain_trigger (vòng 1 theo “đủ nhãn”, sau đó theo số đơn vị của một lô) + luật dừng (2 vòng liên tiếp REJECTED/INCONCLUSIVE hoặc max_reads) đủ; thiếu điều kiện theo lớp hiếm (nếu lớp < 5 nhóm đơn vị liên tục thì không bật nháp lớp đó). Lô Stage 1 lấy train_fit chưa vẽ: ưu tiên video ít ảnh trong train (giảm drift), sau đó ngẫu nhiên trong video; không ưu tiên lớp hiếm (rủi ro thiên lệch chọn).

Quan điểm: Ưu tiên đa dạng video hơn lớp. Lý do: Tập nhỏ + cùng tuyến cáp → video mới quan trọng hơn. Nguồn: H13 + C7. Độ tin cậy: vừa.

Cách kiểm: Manifest lô ghi tỷ lệ video mới / lớp hiếm; so R kiểm tra giữa lô ưu tiên video vs ngẫu nhiên.6. P2: E2 (bỏ-một-video, chỉ báo phân tán) đáng chi phí thấp (chạy offline trên train đã có). E3 (để dành 4+2 đơn vị) không đáng khi tập quá nhỏ và không có video độc lập thật — bỏ E3, thay bằng R kiểm tra 5 ảnh mù + giám sát FP bóng mỗi lô.

Quan điểm: Tiết kiệm ảnh hiếm. Lý do: 6 đơn vị quá ít để theo dõi drift có ý nghĩa. Nguồn: Mục B + C3. Độ tin cậy: vừa.

Cách kiểm: Tính phương sai R giữa video trên train (E2); nếu CV > 0,15 thì cảnh báo drift mạnh.7. P1: “R kiểm tra” 5 ảnh mù / lô 40–60 ảnh chỉ bắt drift thô, dễ nhiễu; tăng lên 8–10 ảnh hoặc giữ 5 nhưng yêu cầu Andy vẽ mù trước khi mở nháp. Ngưỡng manual-first (40 % thêm · ΔR ≥ 0,10 · FP bóng > 1,5×) giữ nguyên. Mẫu âm bóng trong train có rủi ro bóng che vết thật → chỉ đưa bóng đã người xác nhận “không vết” và không overlapping box người.

Quan điểm: 5 ảnh borderline. Lý do: Phương sai cao trên tập nhỏ. Nguồn: C6 + H7. Độ tin cậy: vừa.

Cách kiểm: Trên 2–3 lô giả, so độ ổn định R kiểm tra 5 vs 10 ảnh; quan sát % bóng che vết trên mẫu âm.8. P1: Bảng D đã cover hầu hết; còn thiếu xử lý rõ ràng cho F1 @ IoU 0,3 quá thấp với box mảnh (H4) khi báo cáo Phase 1A — luôn báo kèm ghép tâm 1–1. Không mâu thuẫn lớn với luật đã khoá; chỉ cần ghi rõ “single-video (inspection_14)” mọi nơi tuyên bố kết quả.

Quan điểm: Bảng đủ, chỉ cần bổ sung báo cáo. Lý do: FID-007 giữ nguyên nhưng số LineVue cho thấy IoU 0,3 khắt. Nguồn: EXP-056 + FID-007. Độ tin cậy: cao.

Cách kiểm: Mọi báo cáo ô 16 phải có cả hai số (IoU 0,3 + ghép tâm); kiểm provenance.json có trường “video_scope”.9. P0 (bắt buộc): Ba chỗ dễ sai: (1) “đơn vị vật lý” chỉ là nhóm thuật toán unverified — không phải đơn vị độc lập thật, bootstrap theo nó phóng đại độ tin cậy; (2) dùng một video (inspection_14) cho cả bàn giao và gold → mọi kết luận chỉ đúng trên video đó, không được tuyên bố tổng quát hoá; (3) giả định “cả bốn trạng thái ô 16 đều là Phase 1A đạt” đúng về quy trình nhưng sai về giá trị sản phẩm nếu liên tục INCONCLUSIVE vì gold quá yếu — cần báo riêng “Phase 1A procedural success / statistical power insufficient”.

Quan điểm: Đây là rủi ro lớn nhất còn lại. Lý do: Không có video mới + đơn vị unverified + 0–8 anomaly. Nguồn: Mục B + QĐ 148 + FID-007. Độ tin cậy: cao.

Cách kiểm: Mọi báo cáo Phase 1A phải ghi rõ “single-video, algorithm-units, anomaly-units ≤ 8”; nếu > 50 % lần đọc ra INCONCLUSIVE thì đánh dấu “low statistical power”.