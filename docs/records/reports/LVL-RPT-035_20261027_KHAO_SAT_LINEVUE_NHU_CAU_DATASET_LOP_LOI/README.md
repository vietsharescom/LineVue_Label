# LVL-RPT-035 — Khảo sát trước giai đoạn mới LineVue: LineVue là ai, cần gì · chuẩn defect thế giới · dataset hiện có / cần có · tận dụng kết quả đến nay
ID: LVL-RPT-035 | Version: v0.12 | Status: DRAFT | Date: 2026-10-27
Truy vết: SRS-CS-001 … SRS-CS-012 (lớp mới, gold) · SRS-ST1-001 · SRS-P1-005 / 006 / 007 · [FID-018](../../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) · [FID-019](../../../features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) · [LVL-REF-004](../../references/LVL-REF-004_20261027_MUC_DO_NGHIEM_TRONG_HU_HAI_DAY_DAN.md) · [LVL-REF-005](../../references/LVL-REF-005_20261027_TIEU_CHUAN_GOLD_VA_BO_DEFECT_DAY_DAN.md) · [LVL-REF-006](../../references/LVL-REF-006_20261027_BANG_LICENCE_THANH_PHAN_PIPELINE.md) · [LVL-DS-001](../../datasets/LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md) · [LVL-DS-002](../../datasets/LVL-DS-002_20261017_LINEVUE.md) · QĐ 125–127 / 149 / 157 / 158 · K10
Yêu cầu: [Andy #2019–#2021 nguyên văn](../../source/20261027_andy_giai_doan_moi_linevue_khao_sat_dataset_classes.md) — "báo cáo chính thức … có nghiên cứu và số liệu **trước khi** chạy hết kế hoạch FID-018 / 019 … khảo sát bài bản dataset, tiêu chuẩn defect từ mọi nguồn … tận dụng kết quả LineVue đến nay … trước giai đoạn mới với new dataset và new classes"
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (quyết) → tư vấn ngoài ([LVL-CONS-050](../../consultations/LVL-CONS-050_20261027_GIAI_DOAN_MOI_LINEVUE_DATASET_LOP_REQUEST.md)) → câu hỏi James / khách
Mức chắc chắn: **V0** = đếm / đo trên tệp thật trong phiên 27/10 · **V1** = đọc nguồn gốc (PDF, trang chính thức) · **V2** = tóm tắt thứ cấp / kết quả tìm kiếm · **V3** = giả thuyết, suy luận chưa kiểm. **Không phải yêu cầu** — mọi đề xuất ở đây chờ Andy / James trước khi vào SRS (CLAUDE.md điều 2).

## 0. Tóm tắt — Andy cần quyết gì
**Trọng tâm giai đoạn mới (Andy #2037, [nguyên văn](../../source/20261027_andy_trong_tam_nghien_cuu_dataset_classes_gold.md)):** đúng chủ đề Kinectrics — **tự động gán nhãn**, đúng lĩnh vực LineVue, đúng **7 lỗi họ liệt kê** — tập trung 3 vấn đề: **(1) dataset đúng chuyên ngành: cáp trên cao hư hại theo thời gian vận hành** (khác Hydro: vết phần lớn tạo ra, chụp trong phòng thí nghiệm) · **(2) phân loại lớp + gold dataset chuẩn chuyên gia** · **(3) tư vấn tập trung tài liệu, model, kết quả giai đoạn trước → kế hoạch nghiên cứu đúng** (§10). **Ràng buộc (Andy #2034, [nguyên văn](../../source/20261027_andy_kinectrics_khong_cung_cap_tu_tim_hieu.md)): Kinectrics không cung cấp thêm thông tin** → mọi câu hỏi tự tìm hiểu (§8.1).
**Nhu cầu khách (Andy #2026, [nguyên văn](../../source/20261027_andy_nhu_cau_kinectrics_quy_trinh_dan_nhan.md)):** *Kinectrics **chưa có phần mềm dán nhãn tự động** → muốn team **phân tích nhãn và đề xuất quy trình dán nhãn**; nhu cầu rất lớn vì robot LineVue **chạy dọc cáp điện cao thế để chụp và chẩn đoán defect cho sửa chữa**.* **Mục tiêu lớp (Andy #2032):** 7 tham số kiểm trực quan Kinectrics — overheating · cracking · damage · wear · corrosion · discolouration · bird caging / popped strands; nhãn hiện có chỉ phủ tốt **damage (crushed) + wear (long_scratch)** — bảng ánh xạ §4b.
→ Sản phẩm team giao = **phân tích nhãn + quy trình dán nhãn** (khớp 3 slide James); mục đích ảnh = **chẩn đoán vết bề mặt để sửa chữa** (khả năng (a) + (c) ở §2.2). Vì vậy **bộ lớp phải theo mức "cần sửa chữa"** (cơ học · nhiệt / điện · ăn mòn), và một phần của "đề xuất quy trình" chính là **định nghĩa lớp + hướng dẫn chú thích** — việc ta đang làm bằng tay.

**Ba phát hiện thay đổi cách nhìn dự án:**
1. **LineVue (Kinectrics) cốt lõi là cảm biến lõi thép, không phải camera** (V1, brochure 8 trang): robot đo **diện tích kim loại còn lại của lõi thép (LMA, ±5 % trên 2–3 ft)** + **lỗi cục bộ (LF: rỗ ăn mòn, đứt sợi thép)**, rồi tô **xanh / vàng / đỏ theo đoạn** (tốt / có ăn mòn-rỗ / nặng) kèm **ảnh dây** của đoạn đó. Camera là phần **nhìn mặt ngoài**; Kinectrics kiểm trực quan 7 tham số (quá nhiệt · nứt · hư hại · mòn · ăn mòn · đổi màu · sợi bung) bằng camera HD + AI.
2. **Thư mục `anomaly` / `good` của khách KHÔNG khớp vết bề mặt** (V0): trong 114 ảnh thư mục *normal* Andy đã vẽ, **103 ảnh (90 %) có vết crushed / long_scratch**; EXP-038 cũ: 20 / 25 ảnh *good* có vết; EXP-017: Qwen không tách được anomaly / good. → **Giả thuyết H1 (V3, cần James):** nhãn ảnh của khách có thể đến từ **kênh cảm biến lõi thép (LF / LMA)** của đoạn dây, không từ vết nhìn thấy.
3. **Bộ lớp hiện tại (v1.5) do ta tự đặt và trộn hai trục** — cơ chế hư hại (crushed, xước) với tình trạng bề mặt (bẩn, mốc). Mold + deposit chiếm **31 % vết TRAIN · 41 % VALID · 50 % GT3** nhưng chỉ **3,5 % ở I-gold vẽ mù** (V0); ngành **không** coi rêu / mốc / bóng là hư hại; dây cũ **tự sẫm màu** khi lão hoá (độ phát xạ ~0,5 → ~0,8, V2) → "vệt đen dọc rãnh" nhiều khả năng là **lão hoá bình thường**, không phải lỗi.

| # | Câu hỏi cho Andy | Đề xuất Claude | Vì sao (một dòng) |
|---|---|---|---|
| Q1 | Gửi [CONS-050](../../consultations/LVL-CONS-050_20261027_GIAI_DOAN_MOI_LINEVUE_DATASET_LOP_REQUEST.md) cho Pilot / Grok / GPT | **Gửi** (kèm README này) | quyết định đổi bộ lớp + dataset = khó đảo ngược (AIMS §12 C1) |
| Q2 | Duyệt **kế hoạch nghiên cứu R1–R7** (§10) và giao việc tự tìm hiểu §8.1 (Kinectrics không cung cấp — #2034) | **Duyệt R1 + R2 làm ngay** (Claude, CPU, 0 USD) | trả lời H1 + thước bề rộng sợi + bộ lớp nháp trước khi vẽ thêm |
| Q3 | Trong lúc chờ: dừng / giữ gì của kế hoạch FID-018 / 019 | **Giữ việc CPU / không tốn công vẽ** (CT-096 chấm lại, E4 xếp hạng lại, D8 Qwen); **tạm hoãn** việc tốn công vẽ theo lớp v1.5 (D5 lô Stage 1, task audit lớp) — §9.2 | không vẽ thêm theo ontology có thể phải bỏ (CA-067: công người là chi phí chính) |
| Q4 | Mold / deposit-rãnh / shadow | Theo #2019 trả lời trước: **lớp phụ / vùng bỏ qua, không xoá** (mở rộng QĐ 158) | giữ được để tham khảo; xoá làm model học "mốc = nền tốt" (§6.3) |
| Q5 | Hướng giai đoạn mới | **Phương án A / B** (§9.1); **C bỏ** — không có dữ liệu cảm biến (#2034) | — |
| Q6 | Kho `D:\Auto_Label\data\raw` (#2022, §6.4) | Claude tự phân tích bộ `transmission-line` (`james-hif1g`) (§8.1 C4); cho phép chép bộ này (+ Wire Rope, high-voltage) sang LVL làm **nguồn tham chiếu / pretrain, không làm thước** | bộ của James có thể là mẫu lớp "bột trắng / bong lớp phủ" LineVue đang thiếu |
| Q8 | **Sau tư vấn vòng 1 (Pilot + Grok + GPT, §11.7):** rà ngoài · `mold` riêng / gộp · N của R3.5 · thứ tự ontology tạm → R3 → R3.5 → chốt | Duyệt thứ tự + N = 300; rà ngoài tuỳ chi phí | 2 / 2 AI đồng thuận dừng vẽ v1.5, 7 tham số, giữ RF-DETR + SAM + CVAT; khác nhau ở thứ tự (§11.2) |
| Q7 | Phạm vi giai đoạn này | **Chỉ dây dẫn, ảnh camera mặt ngoài, 7 lỗi Kinectrics** (#2037); phụ kiện / X-quang / lĩnh vực khác (ghi nhận James 27/09, §6.4) = ngoài phạm vi | tập trung đúng chủ đề |

## 1. Vì sao có báo cáo này
| Giai đoạn | Dữ liệu | Lớp lỗi lấy từ đâu | Bài học |
|---|---|---|---|
| Thử thách đầu (James) | Hydro-Québec CableInspect-AD (LVL-DS-001, chỉ dùng thử) | **chuyên gia Hydro-Québec** — 7 loại có mức | pipeline chạy được trên dữ liệu có nhãn chuyên gia |
| LineVue 17/10 → nay | 2.241 ảnh khách, **chỉ nhãn thư mục** anomaly / good, 0 lớp (DS-002) | **ta tự tìm, tự đặt** (Andy vẽ, ontology v1.0 → v1.5, đổi 5 lần trong 2 ngày — QĐ 121–127) | nhãn một người, không chuẩn ngoài; lớp lẫn (REF-004 §2d); số đo phụ thuộc cách vẽ |
| **27/10 — biết LineVue là ai** | (như trên) | **cần lấy từ nhu cầu khách + chuẩn ngành** | báo cáo này: khảo sát trước khi vẽ / train tiếp |

## 2. LineVue là ai, làm gì, cần gì
### 2.1 Thiết bị (V1 — brochure Kinectrics `20260727_LV_LineVue8PG_Brochure_Web.pdf` tr. 2–5, đọc chữ 27/10; brochure Letter tr. 6–8 qua REF-004)
- **Mục đích chính:** *"Measuring the remaining steel core cross-section provides a direct assessment of the most important conductor parameter — actual remaining strength"* (tr. 2). Dây đã vận hành **> 70 năm**; dùng để quyết **thay dây** (chi phí vốn lớn).
- **Cảm biến:** LMA = trung bình diện tích kim loại lõi thép còn lại trên ~2–3 ft (± 5 %); LF = lỗi cục bộ (**rỗ nặng, đứt sợi thép**) (tr. 5). 5 mẫu / inch, ~40 m / phút, dây đang mang điện tới 500 kV (tr. 3–4).
- **Camera:** bản Distribution có *"on-board camera to view exterior conductor condition"* (tr. 3); brochure Letter (tr. 8) ghi cả 3 bản có *"High definition camera"*; brochure 2025 ghi camera là **tuỳ chọn** (V2, kết quả tìm kiếm) → **camera có thể không có trên mọi lượt**.
- **Báo cáo đầu ra (tr. 5, nguyên văn):** *"The colourized LF and LMA graphs and conductor images below highlight the sections of a single conductor span that were considered to be in good condition with no corrosion and/or pitting (green), had some signs of corrosion and/or pitting (yellow), and had severe corrosion and/or pitting (red)."* → đơn vị báo cáo = **đoạn dây theo khoảng cách**, 3 mức; ảnh minh hoạ cho đoạn.
- **AI hiện có của Kinectrics (tr. 5):** AI / ML *"actively removes signal noise from the collected data, reduces the need for human intervention … reduce the time required for the data reporting process"* — **cho tín hiệu cảm biến**; brochure Letter: kiểm trực quan *"high-resolution camera system combined with AI-based image processing"* với 7 tham số.
- **Nguồn ảnh của dataset (Andy #2040, [nguyên văn + hình](../../source/20261027_andy_linevue_robot_camera_co_dinh.md)):** ảnh LineVue chụp từ **camera cố định gắn trên robot chạy dọc dây** (ảnh bìa brochure: robot treo trên dây giữa hai cột) — **không phải drone**. Khớp dữ liệu: nhiều crop có **thanh nhôm bắt vít của khung robot** (V2), tỉ lệ ổn định (dây ~290 px, sợi ~65–80 px — §6.5). Hệ quả: khoảng cách camera–dây cố định → đo mức theo bề rộng sợi khả thi; chỉ thấy **một phía** dây; khung robot che một phần; rung / nhoè khi chạy ~40 m / phút; ánh sáng ngoài trời. Ảnh drone (nếu có sau này) = miền khác (giữ khoảng cách vì nhiễu điện từ — V2: 15–30 m với 345–765 kV, [MDPI Drones 8/2/47](https://www.mdpi.com/2504-446X/8/2/47)) → gold riêng.
- **Brochure Letter (V1, đọc lại 27/10 — Andy #2029):** *"Visual Inspection of Conductors and Hardware"* là **một dịch vụ riêng** (tr. 7), cạnh *"Steel Core Inspection Using LineVue® and AI Reporting"*; báo cáo LineVue = đồ thị xanh / vàng (ăn mòn vừa) / đỏ (ăn mòn nặng) + **RTS còn lại của lõi thép**. Mục lục brochure liệt kê **nhiều dịch vụ kiểm định**: corona, X-quang, kết cấu thép, móng bê tông, borescope mối nối, cột gỗ, lưới tiếp địa, đo nhiệt mối nối, nhiệt hồng ngoại → khớp ghi nhận "Kinectrics kiểm định nhiều lĩnh vực" (§6.4) ở mức **V1 cho danh mục dịch vụ** (chưa phải yêu cầu cho LVL).
- **Thực tế triển khai (V2, T&D World / Ameren):** người vận hành ghi kết quả → Kinectrics đánh giá → **báo cáo cho từng khoảng cột: độ bền còn lại (RTS) của lõi thép**; lấy mẫu ~2 % khoảng cột.

### 2.2 Họ cần gì từ AI ảnh
**Đã biết (Andy #2026, lời chủ dự án kể lại nhu cầu khách — chưa có văn bản Kinectrics):** Kinectrics chưa có phần mềm dán nhãn tự động; cần team **phân tích nhãn + đề xuất quy trình dán nhãn**; ảnh robot dùng để **chẩn đoán defect cho sửa chữa** → nghiêng về (a) + (c) dưới; (b) / H1 vẫn còn mở (nhãn anomaly / good lấy từ đâu).
**Bảng gốc (V3 — trước #2026):**
| Khả năng | Dấu hiệu ủng hộ | Hệ quả cho dự án |
|---|---|---|
| (a) **Tìm vết bề mặt nghiêm trọng** (sợi đứt / bung, cháy hồ quang, đổi màu nhiệt, ăn mòn bột trắng) để báo cáo trực quan | 7 tham số trực quan của Kinectrics | box / mask theo lớp **chuẩn ngành**, recall nhóm nghiêm trọng là chính |
| (b) **Chấm tình trạng đoạn dây** xanh / vàng / đỏ từ ảnh, khớp với LMA / LF | báo cáo theo đoạn 3 mức; nhãn thư mục anomaly / good (H1) | bài toán **phân loại đoạn / ảnh** (có thể hồi quy mức), không phải đếm box |
| (c) **Gán nhãn nhanh dữ liệu ảnh** cho chính đội Kinectrics (đúng slide James: công cụ gán nhãn) | 3 slide James = vòng gán nhãn 2 stage | công cụ hiện tại đúng hướng, nhưng **lớp phải do khách định nghĩa** |

## 3. Hydro-Québec CableInspect-AD — thực chất là gì (V1, bài gốc arXiv 2409.20353 đọc 27/10)
- **Dữ liệu:** *"experts selected three cables used in the field. The cables are suspended for image acquisition, and an apparatus with a moving camera is used … uniform background"* → **cáp đã qua sử dụng, chụp trong phòng thí nghiệm**, nền đồng nhất, camera di chuyển tay; 18 video, 1920 × 1080; **4.798 ảnh** (2.639 lỗi / 2.159 tốt).
- **"193 defect":** *"193 unique anomalies, comprising 110 manually created and 83 pre-existing real-world anomalies. The total number of anomalies annotated is 6,023"* → **193 vết vật lý** (57 % do chuyên gia tạo ra có chủ đích), mỗi vết thấy ở nhiều khung → 6.023 box; **7 loại**, mỗi loại tới 3 mức.
- **Đính chính so với lời Andy #2021:** không phải "cáp trong nhà máy trước khi ra công trường" (kiểm xuất xưởng) — là **cáp thực địa đem về phòng thí nghiệm** + vết tạo thêm. Ý chính vẫn đúng: **điều kiện chụp và phân bố vết khác LineVue thực địa** (ngoài trời, nền thay đổi, lão hoá, bẩn).
- **Chuẩn chú thích (Bảng S1, nguyên văn rút gọn):** welded strand (superficial / partial / deep — sợi dính do nóng chảy) · broken strand (partial / complete / extracted) · spaced strand (light: không thấy lớp dưới / important: thấy lớp dưới) · bent strand · crushed · long scratch (light < ⅓ bề rộng sợi / important > ⅓) · **deposit (light: nhỏ hơn bề rộng một sợi / important: lớn hơn)** — mức đo theo **bề rộng một sợi**.
- **Quy trình gold:** ≥ 4 chuyên gia, viết hướng dẫn chung, **5 vòng rà đến đồng thuận**; *"very light anomalies, such as light deposits and scratches, might have been missed, the experts agreed these are not critical, as they would not require immediate repair"* → **chuyên gia không bắt vẽ hết vết nhẹ / bẩn nhẹ** — trái với cách ta đang "vẽ hết mọi vết" (QĐ 123).
- **Giới hạn tự nhận:** tỉ lệ lỗi cao hơn thực tế; **không có tuyết, phân chim** và các điều kiện ngoài trời. Licence **CC BY-NC-SA 4.0** (bài, phụ lục B) — REF-005 / REF-006 ghi "CC-BY-NC 4.0" → **cần sửa** (thiếu SA).
- **Lệch định nghĩa giữa hai nguồn Hydro-Québec:** REF-005 §3.1 (trang dữ liệu mở) ghi *Melted strands / Twisted strands / Deposits: cáp bị vấy* — bài gốc ghi *Welded / Bent strand / Deposit theo bề rộng sợi* → khi dùng làm chuẩn phải trích **một** bản (đề xuất: bảng S1 của bài, có trang).

## 4. Tiêu chuẩn và hiểu biết ngành về hư hại dây dẫn (V1 / V2)
| Nhóm | Dấu hiệu nhìn thấy | Mức quan trọng | Nguồn |
|---|---|---|---|
| Cơ học | sợi đứt, sợi bung / lệch lớp (bird caging), ép bẹp, cong | **cao** — giảm bền kéo; ngưỡng sửa theo số sợi (≤ ⅓ ống nối, ≤ ½ dây quấn — AFL) | REF-004 §1 (V1 / V2), CableInspect-AD (V1) |
| Nhiệt / điện | cháy hồ quang / sét: chảy sợi, hạt kim loại, bắn toé; **đổi màu do quá nhiệt / ủ** | **cao** — sợi chảy còn ~69 % bền; nhôm mất bền > ~100 °C | REF-004 §1 (V2) |
| Mài mòn / ăn mòn | xước dài, mòn; **bột trắng (nhôm), gỉ (thép)**, rỗ | vừa → cao; ăn mòn lớp trong **không thấy** từ ngoài tới khi nặng | REF-004, EPRI qua GlobalSpec (V2) |
| Sửa chữa | ống nối, dây quấn sửa | ghi nhận vị trí | REF-004 (V2) |
| **Lão hoá bề mặt** | **dây sẫm màu dần** do oxy hoá + bám bẩn; mặt dưới sẫm hơn mặt trên; độ phát xạ mới ~0,5 → cũ ~0,8 | **bình thường** — dùng trong tính nhiệt, không là hư hại | kết quả tìm kiếm 27/10 (V2): bằng sáng chế lớp phủ dây (USPTO 11174398), bài phát xạ dây bện (ResearchGate 380534842), bài kiểm bề mặt dây (municipalinfonet) |
| Sinh học / bóng | rêu, mốc, bóng | **không nguồn nào coi là hư hại** | REF-004 §1 (V2) |
- **Hư hại do sét — thang của chính Kinectrics (V1, đọc 27/10, Andy #2030):** báo cáo thử nghiệm Kinectrics cho 3M, số 9513-004-RC-0002-R00 (26/09/2003, `LVL-REF-004/goc/06_OEB_lightning_arc_record177182.pdf`): hồ quang mô phỏng 50–220 C trên ACSR / ACCR 477 và 795 kcmil. Mỗi cú đánh ghi **số sợi hỏng theo 4 cột: Broken · Major Melting · Minor Melting · Splatter (có / không)**. Nguyên văn: *"Damage can range from minor surface roughness to varying degrees and extent of splattering and/or melting of metal to fully broken strands"* · *"Assessing the damage … does have a subjective component"* · *"splattering over 4, 5 or 6 strands with no broken strands may result in a lower residual strength than … 1 or 2 broken strands"* · hư hại **chỉ ở lớp nhôm ngoài** (nhìn thấy được bằng camera) · sợi nhỏ dễ hỏng hơn. Ảnh phụ lục (V2, Claude xem tr. B-7, C-8): **hố / hạt kim loại chảy đông lại, bắn toé, vùng ố vàng-nâu quanh vết** trên sợi nhôm. → Ứng viên lớp **`arc_damage`** với thuộc tính đếm sợi theo đúng 4 cột Kinectrics; dễ lẫn với `crushed` / `discoloration` / `welded_strand` (Hydro "welded" = sợi chảy dính) trong nhãn LineVue hiện tại — cần xem lại mẫu (V3).
- **Không tìm thấy** thang mức độ chính thức của EPRI / CIGRE cho hư hại nhìn thấy trên dây (V2, tìm kiếm 27/10) — gần nhất: bảng S1 Hydro-Québec (theo bề rộng sợi) + 3 mức xanh / vàng / đỏ của Kinectrics (theo đoạn) + ngưỡng sửa AFL / USDA RUS (theo số sợi).
- Ngành thừa nhận **kiểm bằng mắt chỉ thấy bề mặt**; ăn mòn lõi thép có thể trông như dây sạch (EPRI qua GlobalSpec, V2) → đó là lý do LineVue dùng cảm biến từ.

## 4b. Mục tiêu lớp từ khách: 7 tham số kiểm trực quan của Kinectrics ↔ nhãn hiện có (Andy #2032, [nguyên văn](../../source/20261027_andy_7_tham_so_kinectrics_muc_tieu_lop.md))
Andy: *"đây là các loại lỗi mục đích họ cần làm cho khách hàng"* — brochure tr. 7 (V1): overheating · cracking · damage · wear · corrosion · discolouration · bird caging / popped strands. Lưu ý: brochure ghi *"such as"* (danh sách ví dụ) và **không** có định nghĩa / mức → định nghĩa đo được lấy từ Hydro-Québec (bảng S1) + báo cáo sét Kinectrics (§4) cho tới khi James cung cấp.
Số box: TRAIN / VALID / GT3 / I-gold (V0, #2019); "khác" của GT3 gồm 2 `spaced_strand` cũ; gold_dev50 cũ (EXP-038) có **36 `spaced_strand`** đã gộp vào `other` theo QĐ 122.
| # | Tham số Kinectrics | Nghĩa trên ảnh dây (đề xuất — V2 / V3) | Lớp v1.5 hiện có → số box | Định nghĩa / mức đo được có sẵn | Khoảng trống |
|---|---|---|---|---|---|
| 1 | **Signs of overheating** | sợi sẫm / ánh màu do nhiệt, ủ mềm; chảy / hạt kim loại do hồ quang, sét | `discoloration` 13 / 1 / 4 / 1 (lẫn #5) · `welded_strand` 21 / 0 / 3 / 0 | Kinectrics sét: Broken · Major / Minor Melting · Splatter (V1) · Hydro "welded" superficial / partial / deep | **gần như không có mẫu**; chưa tách "nhiệt" khỏi "đổi màu" |
| 2 | **Cracking** | nứt trên sợi (mỏi, ma sát) | — (0) | Hydro "broken strand — partial: modified but still connected" (gần nhất) | **chưa có lớp, chưa có mẫu** |
| 3 | **Damage** | hư hại cơ học: ép bẹp, cong, sợi đứt | `crushed` 224 / 64 / 66 / 64 · `other` 9 / 0 / 9 / 0 | Hydro crushed (theo bề rộng sợi) · broken strand (partial / complete / extracted) · bent strand | **lớp có nhiều mẫu nhất**; sợi đứt chưa tách khỏi crushed / other |
| 4 | **Wear** | mòn, xước dọc sợi, mòn bóng do kẹp / ma sát | `long_scratch` 126 / 37 / 45 / 44 | Hydro long scratch (< / > ⅓ bề rộng sợi) | có mẫu; cần thêm mức |
| 5 | **Corrosion** | bột trắng (nhôm), gỉ nâu (thép), rỗ | — (0 lớp riêng) · **nghi lẫn trong `deposit` 50 / 10 / 46 / 1 và `mold`** | — (Kinectrics chỉ có xanh / vàng / đỏ cho **lõi thép**) | **chưa có lớp**; bộ `james-hif1g` (đốm trắng trên dây nhôm, §6.4) có thể là mẫu |
| 6 | **Discolouration** | đổi màu cục bộ bất thường (khác lão hoá sẫm đều) | `discoloration` 13 / 1 / 4 / 1 | — | ít mẫu; phải phân biệt với **lão hoá bình thường** (§4) và với #1 |
| 7 | **Bird caging / popped strands** | sợi bung, giãn, vênh, chĩa ra | — (v1.5 không có; **36 `spaced_strand` cũ** trong gold_dev50 → `other`) | Hydro spaced strand (light / important: thấy lớp dưới?) · broken strand "extracted" | **có mẫu cũ bị gộp mất** — tách lại được từ nhãn GT2 |
| — | *(không trong 7 tham số)* | `mold` 123 / 60 / 82 / 3 · `deposit` (phần bẩn / rãnh) · `shadow` 19 / 4 / 7 / 25 | — | → **lớp phụ / vùng bỏ qua** (QĐ 158 mở rộng) — khớp: Kinectrics không kiểm mốc / bụi / bóng |
**Đọc bảng:** nhãn hiện có phủ tốt **#3 Damage** và **#4 Wear** (≈ 90 % vết không tính mold / deposit); **#1, #2, #5, #6, #7 gần như trống** — đúng các tham số "cần sửa chữa" quan trọng (nhiệt, nứt, ăn mòn, sợi bung). Chưa biết dữ liệu khách có chứa chúng hay không → việc **lọc ~2.000 ảnh chưa xem** (§9.2) trở thành ưu tiên; 31–50 % công vẽ hiện tại nằm ở mold / deposit — **ngoài** 7 tham số.

## 5. Dataset công khai liên quan (V2 trừ khi ghi khác)
| Dataset | Ảnh / nền | Lớp | Licence / có tải được | Dùng cho LineVue |
|---|---|---|---|---|
| **CableInspect-AD** (Hydro-Québec, NeurIPS 2024) | 4.798 ảnh 1920 × 1080, phòng thí nghiệm, camera sát dây (V1) | 7 loại + mức (V1) | CC BY-NC-SA 4.0 (V1); đã có trong repo (DS-001) | **chuẩn định nghĩa** + ~~nghiên cứu nội bộ; không đưa vào sản phẩm khách (NC)~~ → **QĐ 161 / 162 (27/10): Kinectrics có giấy phép — nền huấn luyện** (LVL-RPT-036) |
| **MPCD** (PowerLine-MTYOLO, *Drones* 2025) | ảnh drone, phân đoạn cáp + sợi đứt | cable · broken strand | tác giả ghi công bố trên GitHub — **chưa kiểm** licence / tải | miền **drone** (Andy #1971) |
| InsPLAD (arXiv 2311.01619) | ~10,6k ảnh UAV phụ kiện | 17 phụ kiện, lỗi chủ yếu ăn mòn | xem trang (chưa kiểm) | ăn mòn phụ kiện — không phải sợi dây |
| Processes 2024 (12 / 9 / 1832) | 1.660 ảnh dây | healthy · loose strand · broken strand | **không rõ** có công bố | tham khảo lớp |
| Yi và cộng sự 2022 (trong tổng quan arXiv 2502.07826, V1 đọc bảng 10) | 5.200 ảnh RGB **cận cảnh mặt dây** | **mức lão hoá bề mặt** (phân loại nhiều mức, MAE 3,80) | không rõ | **mô hình gần nhất cho "tình trạng bề mặt cấp ảnh"** (§9.1 phương án B) |
| Tổng quan arXiv 2502.07826 (V1 đọc mục 6 / 9.2) | danh mục dataset đường dây | chủ yếu sứ / phụ kiện / vật lạ; dây: lão hoá, sợi đứt, ăn mòn (X-quang) | — | *"datasets created by utility companies are not available to the public"* → **thiếu dataset dây dẫn công khai** |
→ **Không có dataset công khai nào** là ảnh **robot chạy trên dây ngoài trời, cận cảnh, nhãn chuyên gia** như LineVue. Dữ liệu khách là tài sản hiếm; chuẩn nhãn phải lấy từ khách + Hydro-Québec.

## 6. Dataset LineVue hiện có — số liệu (V0, 27/10)
### 6.1 Toàn bộ
| Mục | Số | Nguồn |
|---|---|---|
| Ảnh gốc khách / bộ sạch | 2.241 / 2.230 (1920 × 1080; thư mục anomaly 1.239 · good 991) | LINEVUE_DATA_REPORT §1, DS-002 |
| Nguồn | 13 lượt `new_inspection` + 4 `old_video` + `old_defect_folder`; tên tệp có số khung video | DS-002 |
| Nhãn khách | **chỉ thư mục** anomaly / good; trong tên: `unspecified` (gần hết), `cable_deform` (2 ảnh) | DS-002 |
| Người đã xét (box) | **230 / 2.230 ảnh (~10 %)**, một người vẽ (Andy) | LINEVUE_DATA_REPORT bản 27/10 |
| Ảnh drone | **0** | REF-004 v1.3 |

### 6.2 Các bộ nhãn người đang dùng (box; scratchpad `lop_phu_stats.py`, #2019)
| Bộ | Ảnh | Vết lỗi | crushed | long_scratch | mold | deposit | khác | shadow |
|---|---|---|---|---|---|---|---|---|
| TRAIN EXP-056 | 85 | 566 | 224 | 126 | 123 | 50 | 43 | 19 |
| VALID | 15 | 172 | 64 | 37 | 60 | 10 | 1 | 4 |
| GT3 v1.3 | 24 | 255 | 66 | 45 | 82 | 46 | 16 | 7 |
| **I-gold (vẽ mù, inspection_14)** | 30 | 113 | 64 | 44 | **3** | **1** | 1 | 25 |
- mold + deposit / vết: **31 % · 41 % · 50 % · 3,5 %** → mật độ phụ thuộc **video và cách vẽ** (không tách được hai nguyên nhân — V3).
- Box mold nhỏ (diện tích trung vị ~1.000–1.450 px) và dày (3,5–5 box / ảnh có mold) → vẽ từng mảng của một tình trạng lan toả.
- Box chồng lên crushed / long_scratch: mold 5–9 %, deposit 12–50 % (V0) — **không đo được vết ẩn dưới mốc** từ nhãn (vết ẩn không được vẽ).
- E3 (cùng 28 vùng, hai lượt): lượt 1 vết thật 16 → lượt 2 **8**; 10 / 28 vùng đổi kết luận khi đổi tiêu chí (mold 4 → 0, deposit 2 → 0).

### 6.3 Thư mục khách vs nhãn người (V0, scratchpad `folder_vs_label.py`)
| Thư mục khách | Ảnh đã vẽ | Có vết chính (crushed / long_scratch / discoloration / welded / other) | Không vết |
|---|---|---|---|
| anomaly | 53 | 50 (94 %) | 0 |
| **normal (good)** | 114 | **103 (90 %)** | 10 |
⚠️ Mẫu **không ngẫu nhiên** (ảnh được chọn để vẽ, lô tăng mẫu chọn theo lớp hiếm) → không suy ra tỉ lệ toàn bộ; nhưng cùng chiều với EXP-038 (20 / 25 ảnh *good* có vết, mẫu ngẫu nhiên 25 + 25) và EXP-017 (Qwen zero-shot không tách anomaly / good; *"khách tách anomaly / good theo một tiêu chí mức độ mà ta chưa biết"*).

### 6.4 Kho dataset cũ bị quên — `D:\Auto_Label\data\raw` (Andy #2022; V0 liệt kê + đếm **chỉ đọc** 27/10, scratchpad `auto_label_raw.py` / `james_tl.py`; hồ sơ Auto_Label CAL-DEC-004 / CAL-PLN-004 đọc V1)
6 bộ gốc + `CableInspect-AD`; 22 thư mục `_…` là **bản dẫn xuất thí nghiệm cũ** (~260 GB ảnh PNG tách ô / tăng mẫu) — không phải dữ liệu mới.
| Bộ | Ảnh | Lớp (số nhãn) | Licence (README) | Ảnh trông thế nào | Liên quan LineVue |
|---|---|---|---|---|---|
| **transmission-line.v3i** — Roboflow workspace **`james-hif1g`** | 1.185 (346 gốc × 3 tăng mẫu), 640 × 640 | `Defect` (2.798) — 1 lớp | CC BY 4.0 | **ảnh chụp tay cận cảnh dây nhôm bện ngoài trời**, nhiều **đốm / mảng trắng bong** trên sợi (V2 — Claude xem 2 ảnh) | **cao nhất** — có thể là dữ liệu James / Kinectrics tự gom; mẫu trực tiếp cho lớp "**bột trắng / ăn mòn / bong lớp phủ**" mà LineVue chưa có (V3, phải hỏi James) |
| CableInspect-AD (Hydro-Québec) | 4.798 PNG (12,1 GB) | 7 loại — **đính chính CA-073:** **3.864 box** trong `cable_1..3.json` (spaced 1.309 · deposit 610 · broken 580 · long scratch 515 · crushed 399 · welded 288 · bent 163) + 976 mask trong `cable_*_seg.json`; bản trước ghi "4.840 box" là gộp box + mask | **CC BY-NC-SA 4.0** (`license.txt`, V0) · **QĐ 161: Kinectrics có giấy phép** → được dùng làm nền huấn luyện (RPT-036) | phòng thí nghiệm, nền đồng nhất | đã có bản trong LVL `data/raw/cableinspect_ad` (DS-001) |
| Wire Rope Defects | 16.524 | broken_wire 12.815 · wear 6.525 · mechanical_damage 4.182 · unknown 745 · **bird_caging 661** · kink 396 | MIT | **cáp thép** (dây cáp cẩu), 46 % gần trùng trong bộ (CAL-PLN-004) | mẫu sợi đứt / bung / mòn — khác vật liệu |
| high-voltage-transmission-lines | 1.278 | Metal_Cable 404 · **Moderate_condition_Stains 400** · Out_of_use_Cracks 86 | CC BY 4.0 | trộn ảnh hiện trường + ảnh sản phẩm; box gần cả ảnh (nhãn cấp ảnh); ví dụ xem: sợi đứt chĩa ra trên nền xanh (V2) | lớp **"vết bẩn — tình trạng vừa"** = ví dụ ngoài về **tình trạng bề mặt cấp ảnh** (phương án B) |
| araz | 1.980 | broken_cable (2.023) | CC BY 4.0 | ảnh toàn cảnh, xa (CAL-PLN-004) | thấp (khác góc nhìn) — có thể cho miền **drone** |
| kinectrics_general_sector2 | 2.499 | ống: Corrosion 3.143 · crack 817 · pitting 1.227 · galvanic 471 · crevice 402 · SCC 114 · hole / rupture / rust / void … | CC BY 4.0 (4 bộ Roboflow) | ảnh ống / kim loại | **không cho dây**; nhưng có **hồ sơ yêu cầu dữ liệu gửi Kinectrics** (`DATA_REQUIREMENTS_FOR_KINECTRICS_EN.md`, 6 mục, DRAFT chưa gửi) + 7 ảnh mẫu Hydro-Québec — dùng lại được cho câu hỏi §8.1 |
**Ghi nhận cũ quan trọng (V3 — lời Andy kể lại cuộc gọi James 27/09, ghi trong `kinectrics_general_sector2/README.md` dự án Auto_Label; KHÔNG phải nguồn yêu cầu của LVL):** Kinectrics là công ty kiểm định **nhiều lĩnh vực**; James nói công cụ gán nhãn *"rất cần cho dataset của công ty"* và cần mở rộng sang **lò hơi, bình / ống áp lực, lò nhiệt, nứt lò hạt nhân** ngoài cáp điện. → nếu đúng, thiết kế lớp phải **khai báo được theo lĩnh vực** (đúng hướng FID-002 lớp theo dự án); muốn dùng làm yêu cầu, Andy phải xác nhận lại với James và lưu vào `docs/records/source/`.
**Đã có kết luận cũ (CAL-DEC-004, Andy duyệt 04/10 ở Auto_Label):** các bộ trên được phép dùng train / pretrain / đo ngoài phân phối; **val / test chỉ dùng dữ liệu chính dự án**; kiểm rò trước khi dùng (pHash: 0 ảnh trùng Hydro ở 8 bộ cáp; `kinectrics_general_sector2` có 6 ảnh trùng Hydro). Chưa thấy trong hồ sơ đã tra kết quả pretrain bằng `transmission-line` / Wire Rope (V0 tra giới hạn). **Đưa vào LVL = chép sang `data/raw/` + thẻ DS → cần Andy cho phép (L4: di chuyển tệp, licence).**

### 6.5 Kết quả R1 — hiểu dữ liệu (Andy #2038 "ok r1 r2"; CPU, 0 USD, script scratchpad chỉ đọc)
**C1 — nhãn anomaly / good của khách nằm thế nào dọc video (V0, `r1_c1_folder_timeline.py`, `r1_c1_bursts.py`, manifest 2.002 ảnh `new_inspection`):**
| | Số cụm (khung cách > 30 = cụm mới) | Ảnh / cụm (trung vị) | Độ dài cụm (khung, trung vị / max) | Bước khung giữa ảnh liền kề |
|---|---|---|---|---|
| **anomaly** (1.211 ảnh) | **107** | **10** (1–47) | **57** / 258 | 3–6 khung |
| **good** (791 ảnh) | 543 | 1 (387 cụm chỉ 1 ảnh) | 0 / 84 | 24–108 khung |
- Ảnh *anomaly* = **107 đoạn clip ngắn** cắt dày quanh một vị trí; ảnh *good* = **khung lẻ rải đều** dọc video. 5 lượt (20, 22, 46, 47, 49) chỉ có *anomaly*. Không ảnh *good* nào nằm trong ≤ 30 khung của ảnh *anomaly* (trừ 1).
- Trên các ảnh đã vẽ: vết chính / ảnh — *anomaly* trung bình **5,0**, *good* **4,7** (V0) → **số vết nhìn thấy không phân biệt** hai thư mục.
- **Đọc (V3):** khách gán *anomaly* cho **vị trí / sự kiện** dọc dây (đánh dấu rồi cắt clip), không theo mật độ vết bề mặt; nguồn đánh dấu (cảm biến LF / LMA hay người xem) **không xác định được** khi không có dữ liệu khác (#2034). → **Không dùng nhãn thư mục làm thước** cho 7 tham số; dùng được làm **đơn vị chia dữ liệu** (107 sự kiện — đã dùng trong DS-002).
**C3 — bề rộng sợi (V2):** đo tự động bằng FFT / tự tương quan **không ổn định** (bắt nửa chu kỳ ~35 px ở nhiều lượt); đo bằng mắt 2 ảnh (`inspection_29`, `inspection_04`): dây ~285–290 px, **4 sợi thấy ngang dây, mỗi sợi ~65–80 px**, góc xoắn ~10–15°; khớp chế độ 75 px ở 3 lượt (19 / 20 / 22). `old_video` khác cỡ (dây 140–480 px). Dây / sợi ≈ 4 → **dây bện ít sợi lớp ngoài** (V3: hợp với dây phân phối — bản Distribution LineVue có camera).
- **3 loại đường kính dây (Andy #2041, [nguyên văn](../../source/20261027_andy_3_loai_duong_kinh_day.md); V0 bề rộng dây px trong bản đồ khung cáp, 928 ảnh, `r1_c3_diameter_groups.py`):**
| Nhóm | Bề rộng dây trên ảnh (px, trung vị theo lượt) | Lượt / nguồn | Ảnh có khung cáp |
|---|---|---|---|
| D1 — nhỏ | ~140 | `old_video_1` (2024-06-17) | 65 |
| D2 — vừa (chính) | ~265–310 | 13 lượt `new_inspection` (04 … 49) + `old_defect_folder` | 753 |
| D3 — lớn | ~465–476 | `old_video_2 / 3 / 4` (2024-06-17) | 110 |
→ ~90 % ảnh khách (2.002 `new_inspection`) thuộc **một** loại dây (D2); hai loại còn lại chỉ ở 200 ảnh `old_video` (4 video cùng ngày). Hệ quả: (1) **đo mức theo bề rộng sợi của chính ảnh** (không dùng px cố định — Phụ lục A); (2) gold / VALID / test nên **phân tầng theo nhóm dây** và báo số theo nhóm — hiện I-gold + handover50 (`inspection_14`) + VALID đều là D2; **GT3 có 1 ảnh D1 (3 vết) + 3 ảnh D3 (17 vết)**; TRAIN 66 D2 · 9 D1 · 10 D3 (V0, đính chính CA-071) → D1 / D3 **quá ít để đo**; (3) với ít ảnh D1 / D3, model có thể kém ở dây khác cỡ (V3). Ghi chú: px ~ đường kính chỉ khi khoảng cách camera như nhau (camera cố định trên robot — #2040); loại dây cụ thể (mm, số sợi) chưa xác định.
- **Áp thước 70 px vào box đã vẽ (V0 box):** crushed cạnh ngắn trung vị **0,30 sợi**, **95 % < 1 sợi** (Hydro: nhẹ) · long_scratch 0,30 sợi, **55 % < ⅓ sợi** (Hydro: nhẹ) · mold 0,18 sợi (90 % < ⅓) · deposit 0,25 sợi · welded 0,66 sợi · discoloration **3,6 sợi** (box rất to) → **phần lớn nhãn hiện có là mức nhẹ**, loại mà chuyên gia Hydro-Québec nói *"not critical … would not require immediate repair"*.
**C4 — bộ `james-hif1g` (V0 đếm, V2 nhìn 30 ảnh — `r1_c4_james.py`):** **493 tên ảnh gốc** (479 `DSC_…` + 14 `-_2025…`) → 1.185 bản sau tăng mẫu (không rò tăng mẫu qua tập train / valid / test); 2 box / ảnh (tối đa 8), box ~1 % diện tích ảnh. Ảnh: **dây nhôm bện ngoài trời đã lão hoá (sẫm / đen)**, box "Defect" chủ yếu ở **mảng mòn bóng lộ kim loại sáng**; nhiều ảnh có **sợi đứt chĩa ra** (popped strands). → **Đúng miền "dây hư theo thời gian trên cao"** (trọng tâm 1): nguồn mẫu cho `wear` (mòn bóng) và `bird_caging` (sợi chĩa ra — thường **không** có box riêng). Ghi chú: CAL-PLN-004 cũ ghi "346 gốc × 3" — đếm lại theo tên tệp ra 493 (chưa đối chiếu cách đếm cũ).
**R2 — Class Card v1.6 DRAFT:** [Phụ lục A](PHU_LUC_A_CLASS_CARD_v1.6_DRAFT.md) — 7 lớp chính theo 7 tham số + 4 lớp phụ + bảng quy đổi + hướng dẫn chú thích v0.1; 5 bảng crop cho Andy xem ở `runs/LVL-RPT-035/c7/` (ngoài git; 175 ô; chỉ mục `c7_index.csv`).

## 7. Kết quả LineVue đến nay — tận dụng được gì (V0 từ README thí nghiệm)
| Kết quả | Số chính | Giữ / tận dụng cho giai đoạn mới |
|---|---|---|
| Phân loại ảnh anomaly / good zero-shot (EXP-017 / 018) | Qwen ≈ ngẫu nhiên; tên lỗi chỉ "dirt" | bằng chứng cho H1 (nhãn khách không theo vết nhìn thấy) |
| GPT tìm vùng (EXP-037 / 038) | F1 mức vết 0,44 (cắt cáp × 2); không gọi tên được | GPT chỉ hợp làm nháp vị trí; không dùng để định nghĩa lớp |
| Pipeline nháp → CVAT (EXP-040) | Andy: nháp làm **tốn thời gian hơn vẽ tay** (#1224) | thước "giờ công" là thước thật — giữ cho D3 / D4 |
| **RF-DETR ô dải cáp** (EXP-056) | VALID R@10 0,52 · GT3 0,45 · bỏ mold → 0,62; E1: **~85 % vết có nháp khớp** nhưng 31–52 % trong top 10; E2 gộp không thắng | **tìm vùng không lớp** dùng lại được với **mọi** bộ lớp mới (model không phụ thuộc tên lớp) |
| Gọi tên (EXP-052) | top-3 0,83 < mốc danh sách cố định 0,97 | tên do người (+ chuẩn ngành), máy không gọi tên tới khi có lớp chuẩn |
| Pipeline một người dùng D9 (FID-019) | 9 / 9 bước, 626 test, ~4,5 giây / ảnh | **khung giữ nguyên**; chỉ thay ontology + thước |
| I-gold vẽ mù 30 ảnh / 15 khối | 113 vết (crushed 64 · long_scratch 44) | **quy đổi được** sang lớp mới bằng bảng (crushed / long_scratch có trong chuẩn Hydro-Québec) |
| Khung cáp S0, chia theo khối 120 khung (QĐ 149) | — | giữ: chống rò theo đoạn dây |
| Hướng dẫn CVAT, task audit, CA-067 (ước giờ sai × 3–5) | — | kế hoạch công người phải nhân hệ số |

## 8. Khoảng trống — điều chưa biết (phải tìm hiểu trước khi vẽ / train tiếp)
### 8.1 Câu hỏi → ai tìm hiểu (Kinectrics không cung cấp — Andy #2034)
| # | Câu hỏi | Ai | Cách tìm | Andy cần |
|---|---|---|---|---|
| C1 | Nhãn anomaly / good lấy từ đâu (H1)? | Claude | số khung trong tên tệp: ảnh *anomaly* thành **đoạn liền** dọc video (như đoạn cảm biến 2–3 ft) hay rải rác như vết; so với vị trí vết Andy vẽ | — |
| C2 | Dữ liệu khách có 5 tham số thiếu (overheating · cracking · corrosion · discolouration · bird caging)? | Claude → Andy | nháp RF-DETR + GPT hỏi đúng 7 tham số + phát hiện bất thường trên ~2.000 ảnh chưa xem → xếp ảnh nghi ngờ | xem nhanh top ảnh |
| C3 | Loại dây, số sợi, **bề rộng sợi (px)**? | Claude | đo trên ảnh (cần cho mức theo bề rộng sợi kiểu Hydro) | xác nhận vài ảnh |
| C4 | Bộ `james-hif1g` là gì, "Defect" gồm gì? | Claude | xem 346 ảnh gốc + box, gom nhóm hình dạng | xem kết quả |
| C5 | Định nghĩa đo được cho 7 tham số | Claude → Andy duyệt | Hydro S1 + Kinectrics sét + AFL / USDA + ENA → nháp Class Card v1.6 | duyệt |
| C6 | Overheating ↔ discolouration ↔ lão hoá sẫm màu? | Claude + CONS | tài liệu + ảnh discoloration hiện có | xem mẫu |
| C7 | Nhãn cũ lẫn bird caging (36 `spaced_strand`) / ăn mòn (trong deposit)? | Claude → Andy | tách lại từ GT2; cắt crop deposit | xem ~20 + 20 crop |
| A1–A7 | Đầu ra (box / mask) · lớp phụ mold / bẩn / shadow · thay chuyên gia bằng gì · tiêu chí đạt · phạm vi · dữ liệu tổng hợp 2D trên LineVue · dạng đề xuất quy trình | **Andy quyết** | gợi ý từ đề bài James 16/09 + CONS-050 | quyết |
| — | Dữ liệu cảm biến LF / LMA khớp khung | **bỏ** | không có → phương án C không khả thi | — |
**Câu hỏi cũ dự định gửi James (giữ làm hồ sơ — không gửi theo #2034):**
1. Thư mục **anomaly / good** do ai gán, theo tiêu chí gì — **tín hiệu LF / LMA** của đoạn, hay người xem ảnh? (H1)
2. **Đầu ra** AI ảnh họ cần: box vết · mask · mức đoạn xanh / vàng / đỏ · danh sách vị trí theo khoảng cách? Dùng cho ai (kỹ sư báo cáo, tự động)?
3. **Danh sách lớp + định nghĩa + mức** họ dùng (Kinectrics 7 tham số?); có ảnh mẫu / hướng dẫn chú thích không?
4. Bụi, mốc, rãnh đen do lão hoá có phải hạng mục họ báo cáo không? `deposit` nghĩa là gì?
5. Có **dữ liệu LF / LMA + khoảng cách** khớp với từng khung ảnh không (tên tệp có số khung)?
6. Loại dây (ACSR / ACSS, đường kính), camera, bản LineVue nào; có ảnh **drone** không, khi nào?
7. Có chuyên gia của họ **rà một mẫu nhỏ** (vd. 30 ảnh I-gold) để đo đồng thuận không?
8. Tiêu chí "đạt" để dùng: giảm bao nhiêu công người / recall nhóm nghiêm trọng tối thiểu?
9. Bộ Roboflow `james-hif1g/transmission-line` (1.185 ảnh, 1 lớp `Defect`, đốm trắng trên dây nhôm) là dữ liệu gì, của ai, "Defect" gồm những gì?
10. Phạm vi: chỉ dây dẫn LineVue, hay công cụ cho nhiều lĩnh vực kiểm định của Kinectrics (ghi nhận 27/09)?
11. (#2026) "Đề xuất quy trình dán nhãn" họ chờ ở dạng nào: tài liệu quy trình + hướng dẫn chú thích · phần mềm chạy tại Kinectrics · bộ nhãn mẫu? Ai trong Kinectrics sẽ dán nhãn (kỹ sư kiểm định hay người gán nhãn thuê)?

### 8.2 Khoảng trống dữ liệu
| Cần | Hiện có | Thiếu |
|---|---|---|
| Lớp do khách / chuẩn định nghĩa | lớp tự đặt v1.5 | định nghĩa khách; ánh xạ sang Hydro-Québec / Kinectrics |
| Vết nghiêm trọng (sợi đứt, bung, cháy, ăn mòn bột trắng) | gần như **0** box (welded 21, other 12) | không biết dữ liệu khách có hay không — cần lọc 2.000 ảnh chưa xem |
| Mức nghiêm trọng mỗi vết | thuộc tính `cap` (nhẹ / quan trọng) có nhưng chưa theo chuẩn bề rộng sợi | quy tắc đo theo bề rộng sợi |
| Nhãn đoạn / ảnh (tình trạng bề mặt) | 0 | — (phương án B) |
| Người thứ hai / chuyên gia | 0 | đồng thuận chưa đo |
| Miền drone | 0 ảnh | ảnh mẫu khách |

## 9. Đề xuất giai đoạn mới (ĐỀ XUẤT — chờ CONS-050 + James)
### 9.1 Ba phương án
| | A — Chuẩn hoá lớp, giữ bài toán box | B — Hai tầng: box vết nghiêm trọng + tình trạng đoạn | C — Theo nhãn cảm biến (nếu H1 đúng) |
|---|---|---|---|
| Lớp | bộ Hydro-Québec + nhiệt / ăn mòn (REF-005 §3.2); mold / deposit-rãnh / shadow = phụ | Tầng 1 như A (chỉ nhóm cơ học + nhiệt + ăn mòn) · Tầng 2: mức bề mặt đoạn / ảnh (sạch / lão hoá / bẩn nặng / nghi ăn mòn) | xanh / vàng / đỏ theo đoạn từ LF / LMA |
| Dữ liệu cần | vẽ lại theo chuẩn (quy đổi crushed / long_scratch; xem lại mold / deposit) | như A + 1 nhãn / đoạn (nhanh) | ghép ảnh ↔ LF / LMA theo khoảng cách (phải có từ khách) |
| Tận dụng | RF-DETR, D9, I-gold (quy đổi) | như A + EXP-017 / 018 (thước cấp ảnh) | EXP-017 (thước cấp ảnh), khung chống rò |
| Rủi ro | vết nghiêm trọng có thể rất hiếm trong dữ liệu khách | thêm một model + một thước | ảnh có thể **không chứa** thông tin lõi thép (ăn mòn trong không thấy) → model học nhiễu |
| Khi nào chọn | James xác nhận cần box vết | James cần cả vết và mức đoạn | James xác nhận H1 + có dữ liệu LF / LMA |

### 9.2 Kế hoạch FID-018 / 019 trong lúc chờ (đề xuất)
| Việc kế hoạch | Đề xuất | Lý do |
|---|---|---|
| D9 (code xong) | giữ | khung không phụ thuộc lớp |
| CT-096 (QĐ 158 + VALID v2 + chấm lại) | **làm** (CPU) — thêm bản "bỏ mold + deposit" | số này cần cho mọi phương án |
| E4 / EXP-062 (xếp hạng lại, CPU) | làm sau duyệt | tìm vùng không lớp — dùng lại được |
| D8 Qwen tại chỗ (GPU) | làm khi GPU rảnh | yêu cầu slide 3, không phụ thuộc lớp |
| D3 micro-pilot (6 ảnh, Andy ~1–1,5 giờ) | **có thể làm** với 1 lớp "vết" (không lớp) | đo giờ sửa nháp vs vẽ tay không cần bộ lớp |
| D5 lô Stage 1 · task audit lớp · vẽ thêm theo v1.5 | **tạm hoãn** tới khi có bộ lớp mới | tránh công vẽ phải bỏ |
| D7 test bàn giao | hoãn | thước bàn giao đổi theo phương án |
| Lọc 2.000 ảnh chưa xem tìm **vết nghiêm trọng** (sợi đứt / bung / cháy / bột trắng) | **đề xuất mới** — nháp RF-DETR + GPT hỏi đúng 7 tham số Kinectrics, Andy xem nhanh top ảnh | biết dữ liệu khách có nhóm nghiêm trọng không, trước khi chọn A / B |

## 10. Kế hoạch nghiên cứu đề xuất (ĐỀ XUẤT — Andy #2037; chờ Andy duyệt + CONS-050 phản biện)
**Mục tiêu (đề bài James 16/09 + #2026 / #2032 / #2037):** quy trình **tự động gán nhãn** ảnh camera LineVue cho **7 lỗi Kinectrics**, ít nhãn tay, người **kiểm** thay vì vẽ, đo bằng chất lượng nhãn · công người · chi phí · model cuối. **Không phụ thuộc** thông tin từ Kinectrics (#2034).
| Bước | Trọng tâm | Việc | Ai / chi phí | Đầu ra | Tiêu chí dừng / đi tiếp |
|---|---|---|---|---|---|
| **R1** ✅ | 1 + 2 | **Hiểu dữ liệu:** C1 (anomaly / good ↔ đoạn video) · C3 (số sợi, bề rộng sợi px) · C4 (`james-hif1g`) — **XONG 27/10, §6.5** | Claude, CPU, 0 USD | bảng V0 trong RPT-035 v0.6 | — (luôn làm) |
| **R2** ▶ | 2 | **Bộ lớp nháp theo 7 tham số** — **nháp XONG ([Phụ lục A](PHU_LUC_A_CLASS_CARD_v1.6_DRAFT.md)), chờ Andy duyệt + xem 5 bảng crop** (Class Card v1.6 DRAFT): định nghĩa nhìn thấy được + mức (bề rộng / số sợi) + ảnh mẫu từ Hydro / Kinectrics / LineVue; mold / bẩn / rãnh / shadow = lớp phụ; bảng quy đổi nhãn cũ (C5 + C7) | Claude soạn → **Andy duyệt** (~20 + 20 crop) | Class Card v1.6 + hướng dẫn chú thích v0.1 | Andy duyệt → QĐ; chưa duyệt thì không vẽ thêm |
| **R3** | 1 | **Tìm mẫu 5 tham số thiếu** trong ~2.000 ảnh chưa xem (C2): nháp RF-DETR + GPT hỏi theo tham số + bất thường (PatchCore / AnomalyDINO) + ảnh giống từ vài mẫu | Claude (GPU vài giờ, GPT có tiền — Andy duyệt) → Andy xem top | danh sách ảnh ứng viên theo tham số | tham số nào sau khi xem top-N **không có** → ghi "dữ liệu khách không có", không tìm tiếp |
| **R4** | 2 | **Gold mới theo bộ lớp v1.6**: chia theo khối (QĐ 149), vẽ mù, **Andy vẽ lại mù ~10 % sau ≥ 1 ngày** (đo đồng thuận); quy đổi I-gold cũ bằng bảng; thêm ảnh từ R3 | Andy (giờ ước × 3 — CA-067) + Claude | gold v2 + tỉ lệ đồng ý theo lớp | đồng ý < ngưỡng (đặt trước) → sửa hướng dẫn, không train |
| **R5** | 3 | **So phương pháp gán nhãn tự động** trên gold v2, cùng ngân sách: RF-DETR train lại theo vòng (đã có) · open-vocabulary detector (Grounding DINO / OWL) · anomaly few-shot · zero-shot vs few-shot theo số ví dụ (đề bài) | Claude, GPU | bảng recall theo tham số, FP / ảnh, chi phí / ảnh | chọn 1–2 nguồn nháp cho R6 |
| **R6** | 3 | **Đo công người** (đề bài "Human Effort"): micro-pilot sửa nháp vs vẽ tay — giờ / ảnh, % nhận / sửa / bỏ / không chắc | Andy ~1–1,5 giờ ước (× 3) | số công người | nháp không nhanh hơn vẽ tay → quay lại R5 |
| **R7** | 1 (phần 2 đề bài) | **Dữ liệu tổng hợp 2D** cho tham số hiếm: chỉnh ảnh LineVue thật (thêm vết kiểu Hydro / Kinectrics) → tự gán nhãn → có giúp model cuối không | Claude, GPU | thí nghiệm có / không ảnh tổng hợp | chỉ làm nếu R3 cho thấy tham số hiếm **có trong thực tế** nhưng quá ít; chờ Andy trả lời #2028 |
| **Giao** | — | **Đề xuất quy trình gán nhãn cho Kinectrics**: hướng dẫn chú thích + vòng máy gợi ý → người kiểm + đồng thuận + số đo R5 / R6 | Claude soạn, Andy chốt | tài liệu tiếng Anh gửi James | sau R6 |
| **R3.5** *(mới — sau tư vấn vòng 1, §11; chờ Andy)* | 1 + 2 | **Kiểm tra lớp có tồn tại** (Pilot): mỗi tham số = top-K ứng viên R3 **+ mẫu ngẫu nhiên N ảnh định trước** (đề xuất N = 300) do người xem | Andy xem + Claude tổng hợp | bảng *có / "No evidence detected in current LineVue dataset"* theo tham số | 0 ca trong N ảnh ngẫu nhiên ⇒ tỉ lệ ≤ 3 / N (KTC 95 %, quy tắc ba; N 300 → ≤ 1 %) → lớp = **`unsupported`** |
**Thứ tự đề xuất:** R1 → R2 (song song R3 phần không tốn tiền) → R4 → R5 → R6 → (R7) → giao. **Sau tư vấn vòng 1 (§11, chờ Andy duyệt):** R1 ✅ → **R2 = ontology tạm** (duyệt Phụ lục A) → R3 → **R3.5** → **chốt ontology tối thiểu** (lớp không có = `unsupported`) → R4 gold v2 (phân tầng D1 / D2 / D3, ≥ 50 vết nặng độc lập, vẽ mù 2 lượt + rà ngoài nếu Andy duyệt) → R5 (zero- / few-shot 0 / 1 / 5 / 10 / 30, lặp chọn mẫu ≥ 3) → R6 → (R7) → Stage 1 có **active learning** → giao. Việc kế hoạch cũ: CT-096 / E4 / D8 vẫn làm được (CPU / GPU, không tốn công vẽ); D5 / D7 / vẽ thêm theo v1.5 **tạm hoãn** (§9.2).

### 10b. Dùng lại kết quả cũ · dataset xưởng · yêu cầu ít dữ liệu (Andy #2039 — V0 từ README thí nghiệm, V2 tìm kiếm)
| Thành phần | Giai đoạn 1 — Hydro | Giai đoạn 2 — LineVue | Hệ mới |
|---|---|---|---|
| Qwen3-VL zero-shot tìm lỗi | theo lớp F1 0,14–0,19 (EXP-002); không lớp point F1 0,49 (EXP-014) | cấp ảnh ≈ ngẫu nhiên (EXP-017 / 018) | ❌ không làm nháp; ✅ tách khung dây + "Qwen tại chỗ" (slide 3, D8) |
| SAM 3 box → mask | box GPT → mask mIoU 0,425 ≈ trần 0,483 (EXP-037); box > point (EXP-025) | trong D9, 100 % ảnh có mask | ✅ giữ (nội bộ — licence) |
| RF-DETR Stage 2 | **KEPT 3 / 3 seed, 0,64–0,66 vs Stage 1 0,097** (EXP-010) | 1 lớp "vết" R@10 0,52; ~85 % vết có nháp khớp (EXP-056) | ✅ **lõi** — tìm vùng không lớp, dùng lại với bộ lớp mới |
| GPT zero-shot | box F1 0,69 (EXP-037) | R 0,64 ảnh, FPR 0,28; không gọi tên | ⚠️ cold start lớp mới (tốn tiền) |
| Gọi tên ảnh mẫu | top-3 0,82 (EXP-034) | không hơn danh sách cố định (EXP-052) | ❌ dừng |
| Bất thường (PatchCore / AnomalyCLIP / bản đồ F3) | — | EXP-031 vượt VRAM · EXP-046 KHÔNG ĐẠT | ⚠️ chỉ cho R3 (tìm ảnh lỗi hiếm) |
| Pipeline D9 · CVAT · chia khối · gold vẽ mù · luật giữ model | mô phỏng KEPT | 9 / 9 bước, 626 test | ✅ giữ nguyên |
**Dataset chụp dưới đất / xưởng / phòng thí nghiệm (§6.4):** chuẩn định nghĩa + ảnh mẫu chú thích (Hydro) · **ảnh mẫu few-shot** cho tham số thiếu (bird caging: Wire Rope 661 box; sợi đứt: Hydro 730, araz; mòn bóng: `james-hif1g`) · thử **pretrain** (CAL-DEC-004 cho phép, chưa đo lợi) · **nguồn vết ghép** cho dữ liệu tổng hợp (R7) · ❌ không làm thước; Hydro CC BY-NC-SA không vào sản phẩm khách.
**Yêu cầu ít dữ liệu — đề xuất thêm SRS (truy về [đề bài James 16/09](../../source/20260916_james_scope/BAN_CHU_scope_va_kickoff.md); CHỜ Andy duyệt):** SRS-SC-001 ba luồng đầu vào (mô tả · mô tả + ảnh mẫu · mô tả + ví dụ có nhãn) · SRS-SC-002 **so zero-shot vs few-shot + đường cong theo số ví dụ** (0 / 1 / 5 / 10 / 30 mỗi lớp) · SRS-SC-003 prompt lấy từ Class Card, có phiên bản · SRS-SC-004 Accept / Edit / Reject / Uncertain + % từng loại + giờ / ảnh · SRS-SC-005 chi phí / ảnh, ước bộ lớn · SRS-SC-006 đo model cuối · SRS-SC-007 dữ liệu tổng hợp 2D.
**Thu dữ liệu trên dây đang mang điện:** robot LineVue chạy trên dây mang điện là cách dùng chính (brochure V1: thử 60–345 kV, thiết kế tới 765 kV, vòng chống corona); ảnh dataset = camera cố định trên robot (#2040). Drone: phải giữ khoảng cách vì nhiễu điện từ (V2: nhiễu trong 15 m với 345 kV, 30 m với 765 kV — [MDPI Drones 8/2/47](https://www.mdpi.com/2504-446X/8/2/47)) → sợi vài px, nhoè, nền lộn xộn → chỉ thấy lỗi lớn → **gold drone riêng**. Hydro: phòng thí nghiệm, không điện, nền đồng nhất → ảnh rõ, khác miền.
**Link / từ khoá để tải (V2, chưa mở trong phiên):** PTL-AI Furnas ([SIBGRAPI](https://sol.sbc.org.br/index.php/sibgrapi/article/view/22887)) · MPCD ([MDPI Drones 9/7/505](https://www.mdpi.com/2504-446x/9/7/505), GitHub tác giả [phd-benel](https://github.com/phd-benel/MPID)) · [InsPLAD](https://github.com/andreluizbvs/InsPLAD) · [WinCLIP](https://openaccess.thecvf.com/content/CVPR2023/html/Jeong_WinCLIP_Zero-Few-Shot_Anomaly_Classification_and_Segmentation_CVPR_2023_paper.html) · AnomalyDINO · HITL anomaly (arXiv 2608.07770) · ISP-AD (arXiv 2503.04997) · từ khoá: `broken strand` · `conductor defect` · `power cable damage` · `bird caging` · `strand breakage UAV` · `transmission line conductor corrosion` · `overhead line wear`.

## 11. Phản biện tư vấn vòng 1 — Pilot + Grok + GPT (Andy #2043 – #2046; chi tiết từng ý: [CONS-050 §2–§4](../../consultations/LVL-CONS-050_20261027_GIAI_DOAN_MOI_LINEVUE_DATASET_LOP_REQUEST.md))
**Nguồn:** nguyên văn [`pilot.md`](../../consultations/LVL-CONS-050/pilot.md) (9.469 B, sha256 `6140fb42…`) · [`grok.md`](../../consultations/LVL-CONS-050/grok.md) (5.565 B, sha256 `6838b142…`); cả hai đọc phiếu CONS-050 v0.6 + RPT-035 v0.9 + REF-004 v1.4 + REF-005 v0.1. Lượt GPT + kết luận đủ 3 AI: §11.7.
**Chất lượng tư vấn:** Pilot trả lời đủ Q1.1–Q3.5 + 5 phản biện; Grok là bản tóm tắt chiến lược (bỏ Q1.3, Q2.2, Q3.5). **Cả hai không đưa link / nguồn và không ghi độ tin cậy** (khuôn trả lời bắt buộc) → ý mới = **V3**; phần lớn trùng nội dung RPT-035 → là **đồng thuận, không phải bằng chứng độc lập** (AIMS §12 C4).

### 11.1 Đồng thuận 2 / 2 AI (khớp số V0 của báo cáo)
| # | Điểm | Khớp với |
|---|---|---|
| 1 | Rủi ro chính là **ontology + dữ liệu**, không phải model; chỉ **damage + wear** có bằng chứng V0 | §4b (crushed 418 · long_scratch 252 box) |
| 2 | **Dừng vẽ nhãn theo v1.5**; tạm hoãn D5 / lô Stage 1 | §9.2 |
| 3 | Lớp mức 1 = **7 tham số Kinectrics**; không tách lớp con sớm; bắt buộc `uncertain`; Phụ lục A dùng được (Pilot 8,5 / 10; Grok "bản tốt nhất hiện có") | Phụ lục A A1 |
| 4 | mold / bẩn / bóng / vật lạ = **lớp phụ**, không tính KPI | QĐ 158 · Phụ lục A A2 |
| 5 | **Giữ** RF-DETR ô dải (1 lớp) + SAM 3 + CVAT + train lại theo vòng + gold vẽ mù; **dừng** gọi tên bằng ảnh mẫu / Qwen phân loại / thư mục anomaly / good làm thước | §10b · R1-C1 (§6.5) |
| 6 | Tìm tham số thiếu: **embedding (DINOv2 / CLIP) + VLM hỏi theo tham số trên top-k + người xem**; không bắt đầu bằng phát hiện bất thường | EXP-046 KHÔNG ĐẠT · EXP-031 vượt VRAM |
| 7 | Chia **lượt → sự kiện → khung**; **phân tầng D1 / D2 / D3**; drone = **dataset riêng** | QĐ 149 · §6.5 |
| 8 | Dataset ngoài miền (Hydro, Wire Rope, `james-hif1g`): ảnh mẫu, định nghĩa, pretrain, nguồn vết tổng hợp — **không làm thước** | §10b |
| 9 | KPI ưu tiên **recall lỗi nặng** (+ báo mọi mức); phụ: % nhận / sửa / bỏ, giây / ảnh, chi phí / ảnh | đề bài James 16/09 |
| 10 | Gold không có chuyên gia khách = hướng dẫn từ tài liệu ngành + **vẽ mù 2 lượt** + **rà ngoài bởi kỹ sư đường dây** (Grok: 1–2 người, 30–50 ảnh, trả phí); AI chỉ là trợ lý, không thay người chấm | Phụ lục A A4 |

### 11.2 Bất đồng giữa hai AI và cách xử lý (đề xuất Claude)
| Vấn đề | Pilot | Grok | Đề xuất |
|---|---|---|---|
| Thứ tự | tìm lớp có tồn tại (R3) → **chốt ontology tối thiểu** | **khoá Class Card v1.6** → tìm | **ontology tạm** (duyệt Phụ lục A) → R3 → **R3.5** → **chốt** (lớp không có = `unsupported`) — §10 |
| Quy đổi nhãn cũ | quy đổi thẳng (welded → overheating, spaced → bird_caging, deposit → surface_dirt) rồi audit | bảng ánh xạ + **xem lớp mơ hồ trước** | theo **Grok / Phụ lục A A3**: bảng crop C7 (V2) cho thấy nhiều box cũ sai nghĩa (rãnh bình thường, mảng đen bám, box ngang dây) |
| `mold` | lớp phụ **riêng** | gộp trong lớp phụ | **Andy chọn** |

### 11.3 Bổ sung khoa học của Claude cho ý tư vấn
- **Tiêu chí dừng "không thấy lớp"** (cả hai AI không nêu cỡ mẫu): top-K tìm kiếm không phải mẫu ngẫu nhiên → thêm **mẫu ngẫu nhiên N định trước**; 0 ca trong N ảnh ⇒ tỉ lệ ≤ 3 / N (quy tắc ba, KTC 95 %): N 100 → ≤ 3 % · **N 300 → ≤ 1 %** · N 1.000 → ≤ 0,3 %.
- **KPI "recall nặng ≥ 80 %" (Pilot) — ngưỡng không có nguồn, và đo không nổi với gold nhỏ:** 95 % crushed hiện là mức nhẹ (§6.5) → ít vết nặng. Recall 0,80 có KTC 95 % (Wilson): 10 vết **[0,49; 0,94]** · 20 vết **[0,58; 0,92]** · 50 vết **[0,67; 0,89]** · 100 vết **[0,71; 0,87]** → gold v2 cần **≥ 50 vết nặng độc lập**; đặt ngưỡng **sau R3.5**.
- **Đồng thuận nội bộ "≥ 80 % trên 10 % ảnh" (Grok):** ngưỡng chưa có nguồn, phép đo chưa định nghĩa → định nghĩa trước khi dùng: khớp box IoU ≥ 0,3 **và** cùng lớp, báo **theo lớp**, kèm KTC.
- **Thí nghiệm 0 / 1 / 5 / 10 / 30 mẫu:** lặp chọn mẫu ≥ 3 lần; mẫu lấy từ đơn vị khác gold (chống rò); KTC theo đơn vị; lớp hiếm có thể dừng trước 30.
- **Thiếu sót chung của hai AI:** SAM 3 chưa được giao khách (REF-006) · pretrain bằng Hydro dính licence NC-SA · rà ngoài vướng ràng buộc "Kinectrics không cung cấp" (#2034) → phải tự tìm người, chi phí, bảo mật (QĐ 36 cho phép gửi ngoài).
- **Cracking có thể không thấy** ở độ phân giải hiện tại (Pilot) — hợp lý (V3): sợi ~65–80 px nhưng chưa biết mm / px; nứt mỏi thường ở lớp trong / dưới kẹp (REF-004, V2); ảnh nhoè khi robot chạy.

### 11.4 Ý không nhận
| Ý | Ai | Vì sao |
|---|---|---|
| "Train detector corrosion bằng Hydro" (ví dụ) | Pilot | Hydro **không có lớp corrosion** (bảng S1, V1) — nguyên tắc vẫn nhận |
| `james-hif1g` chỉ "trung bình" | Pilot | dây **ngoài trời đã lão hoá** (R1-C4) → gần miền LineVue hơn Hydro cho wear / bird caging |
| "VALID / GT3 / I-gold đều từ cùng một video" | Grok | **sai (V0)**: VALID 3 video · GT3 13 lượt · I-gold `inspection_14`; chỉ đúng "cùng một người gán" |
| "Claude chạy tìm tham số thiếu — 0 công người" | Grok | kết luận "lớp có" cần **người xem**; VLM GPT tốn tiền |
| Gọi bước tìm tham số thiếu là "R1" | Grok | đó là **R3** (R1 = hiểu dữ liệu, đã xong) |
| Ngưỡng cố định "recall nặng ≥ 80 %", "đồng thuận ≥ 80 %" | Pilot, Grok | chưa có nguồn — đặt sau R3.5 / sau khi định nghĩa phép đo |

### 11.5 Đính chính phát hiện khi đối chiếu (CA-071)
Kiểm câu "cùng video" của Grok → phát hiện báo cáo (v0.8–v0.9) ghi sai "thước chỉ có dây D2": **GT3 có 1 ảnh D1 (3 vết) + 3 ảnh D3 (17 vết)**, TRAIN 9 D1 + 10 D3 (V0) — đã sửa §6.5; kết luận "D1 / D3 quá ít để đo" giữ.

### 11.6 Andy quyết (sau vòng 1)
(a) **thuê kỹ sư đường dây rà ngoài** 30–50 ảnh? (2 / 2 AI đề nghị) · (b) `mold` riêng hay gộp `surface_dirt` · (c) **N của R3.5** (đề xuất 300) · (d) thứ tự **ontology tạm → R3 → R3.5 → chốt** (§10) · (e) duyệt Phụ lục A làm ontology tạm + xem 5 bảng crop C7.

### 11.7 Lượt GPT và kết luận vòng 1 đủ 3 AI (Andy #2046)
**Nguồn:** [`gpt_bao_cao_tu_van_cuoi_cung.docx`](../../consultations/LVL-CONS-050/gpt_bao_cao_tu_van_cuoi_cung.docx) (49.900 B, sha256 `a45d21ff…`) + [bản trích chữ](../../consultations/LVL-CONS-050/gpt_bao_cao_tu_van_cuoi_cung_TRICH_CHU.md). GPT **chặt chẽ nhất về phương pháp** (thang V0–V3, giới hạn, cổng go / no-go, thiết kế A / B, 7 link — chưa mở, V2) nhưng dựa chủ yếu REF-004 / 005, **chưa cập nhật** #2034, #2040 và lặp lỗi licence của REF-005 (CA-072).
**GPT thêm (nhận):**
| # | Ý GPT | Vì sao quan trọng |
|---|---|---|
| 1 | Kết luận âm = **"không tìm thấy trong ngân sách tìm kiếm này"**, không "không tồn tại"; **hiệu chuẩn bộ tìm trên lớp đã biết** (bộ tìm bắt được bao nhiêu % crushed / long_scratch đã có nhãn) | cho R3.5 một thước "độ bao phủ" — bổ sung quy tắc ba |
| 2 | Gọi đúng tên **"gold nội bộ theo hướng dẫn vX"**; **đồng thuận ≠ đúng kỹ thuật**; đo đồng thuận **tách lớp / mức / vị trí box-mask-OBB**; lớp thiếu mẫu → NOT_EVALUABLE | khắc phục lỗ hổng "đồng thuận ≥ 80 %" chưa định nghĩa |
| 3 | Recall ≈ 0,8 ± 0,1 (95 %) cần **~62 vết nặng độc lập** (V0 tính lại 61,5 ✓); tương quan theo video → cần hơn | mục tiêu cỡ gold v2 |
| 4 | **A / B công người là cổng bắt buộc**: cùng ảnh, thứ tự ngẫu nhiên, thời gian đầu-cuối (gồm thêm lỗi sót, reject, uncertain, QA), chỉ so khi chất lượng tương đương, bootstrap theo video; không giảm → **AI chỉ làm tìm kiếm / triage** | V0 EXP-040: nháp từng chậm hơn vẽ tay |
| 5 | Đánh giá mask SAM 3 **độc lập** (không suy mask tốt từ box tốt); active learning **so với ngẫu nhiên cùng ngân sách**; định nghĩa **"shot"** (ảnh / lỗi vật lý / ví dụ prompt) | điều kiện cho R5 |
| 6 | Cổng **G1** định nghĩa + nhãn · **G2** chất lượng model · **G3** lợi ích công · **G4** triển khai / miền / licence / rollback | khung quyết định tiến / dừng |
| 7 | "Bỏ mold vì metric tốt hơn" = **rò qua chỉnh ontology theo kết quả** → khoá luật trước lần đọc I-gold đầu (V0: chưa đọc lần nào) | QĐ v1.6 phải ghi lý do theo ngành, không theo số |
| 8 | Khung chất lượng dữ liệu **ISO/IEC 25012** cho tài liệu bàn giao | trả lời phần "khung tham khảo" Pilot / Grok bỏ |
**GPT — không nhận:** licence "CC BY-NC 4.0" (sai, CA-072) · "ảnh robot là V3" (đã xác nhận #2040) · P0 "hỏi K10 với James / khách", "thu thêm ảnh thật" (Kinectrics không cung cấp — #2034) · bảng lớp theo REF-005 §3.2 cũ (chưa xét Phụ lục A — chỉ nhận nguyên tắc "ánh xạ sang hình thái").
**Kết luận vòng 1 (3 / 3 AI):**
- **Đồng thuận:** rủi ro chính = định nghĩa lớp + gold + dữ liệu · không mở rộng gán nhãn theo luật chưa khoá · giữ RF-DETR ô dải + SAM 3 + CVAT + gold vẽ mù · dừng gọi tên bằng ảnh mẫu; Qwen vai trò hẹp · mold / bẩn / bóng = lớp phụ · tìm lớp thiếu = nhiều bộ tìm + người xem · phân tầng D1 / D2 / D3; drone riêng · dataset ngoài miền không làm thước · KPI ưu tiên recall nặng, **chưa chốt ngưỡng** (Pilot 0,80 · GPT 0,90 — cả hai không nguồn) · chuyên gia ngoài cho lớp rủi ro.
- **Hoà giải 3 bất đồng:** (1) thứ tự → **ontology tạm có QĐ → R3 → R3.5 → chốt ontology tối thiểu, khoá luật trước lần đọc I-gold đầu**; (2) lớp = 7 tham số (Pilot / Grok) hay hình thái (GPT) → **hai tầng, `kieu` bắt buộc** với damage / overheating / bird_caging, báo cáo gom theo 7 tham số; (3) quy đổi nhãn cũ → **audit crop trước** (Grok / GPT / Phụ lục A A3).
- **Kế hoạch §10 sau vòng 1 (chờ Andy):** R1 ✅ → R2 ontology tạm (QĐ) → R3 (nhiều bộ tìm, phân tầng, ngân sách định trước) → **R3.5** (top + mẫu ngẫu nhiên N = 300 + hiệu chuẩn trên lớp đã biết; kết luận âm = "không tìm thấy trong ngân sách") → chốt ontology → R4 **gold nội bộ** v2 (≥ 62 vết nặng độc lập nếu có; đồng thuận tách lớp / mức / vị trí; chuyên gia ngoài nếu Andy duyệt) → R5 (0 / 1 / 5 / 10 / 30 shot, định nghĩa shot, lặp ≥ 3) → **R6 A / B công người = cổng G3** → (R7) → active learning vs ngẫu nhiên → giao (tài liệu theo ISO/IEC 25012); P0 không đạt → AI = triage.
- **Andy quyết:** (a) chuyên gia ngoài · (b) mold riêng / gộp · (c) N + ngân sách R3.5 · (d) thứ tự hoà giải · (e) `kieu` bắt buộc · (f) duyệt Phụ lục A làm ontology tạm (→ QĐ) + 5 bảng crop.

## 12. Nguồn số liệu
- V1 đọc 27/10: `docs/records/references/LVL-REF-004/goc/01_CableInspect-AD_arXiv2409.20353.pdf` (tr. 3–4, 10, 15–16) · `…/goc/Pictures/20260727_LV_LineVue8PG_Brochure_Web.pdf` (tr. 2–5) · `…/goc/10_Review_DL_power_line_inspection_arXiv2502.07826.pdf` (mục 6, 9.2, bảng 10) — trích chữ bằng PyMuPDF, scratchpad `pdf_text.py`.
- V0 đếm 27/10: `projects/linevue/data/labels/{m0_rare_labels, ra54_v1_5, gt3_v1_3, igold_v1_labels}.json` · `projects/linevue/data/splits/valid_selection_v1{,_ext}.json` · `runs/LVL-EXP-056/e3/e3_result_v2_turn{1,2_chot}.json` — scratchpad `lop_phu_stats.py`, `folder_vs_label.py` (chỉ đọc).
- V0 từ README: [EXP-017](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) · [EXP-018](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/README.md) · [EXP-037](../../../../experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/README.md) · [EXP-038](../../../../experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md) · [EXP-040](../../../../experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/README.md) · [EXP-052](../../../../experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/README.md) · [EXP-056](../../../../experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) §4h · [LINEVUE_DATA_REPORT](../../../../projects/linevue/data/LINEVUE_DATA_REPORT.md).
- V2 tìm kiếm 27/10: [Kinectrics brochure Letter](https://www.kinectrics.com/files/brochures/Condition_Assessment_and_Monitoring_of_Overhead_Lines_Brochure_Letter_Web_061726.pdf) · [Kinectrics brochure 2025](https://www.kinectrics.com/files/brochures/Condition-Assessment-and-Monitoring-of-Overhead-Lines-Brochure_070425.pdf) · [LineVue 8 trang](https://www.kinectrics.com/files/brochures/20260727_LV_LineVue8PG_Brochure_Web.pdf) · [LineVue 2022](https://www.kinectrics.com/files/brochures/LineVueBrochure_LV040822.pdf) · [T&D World — Ameren](https://tdworld.com/overhead-transmission/article/55313742/ramping-up-resiliency-and-reliability-in-illinois) · [GlobalSpec — EPRI conductor condition](https://electronics360.globalspec.com/article/20024/assessing-condition-of-overhead-transmission-conductors) · [ENA conductor condition monitoring](https://www.energynetworks.com.au/news/conductor-condition-monitoring-milestone-1-report/) · [Emissivity in stranded conductors](https://www.researchgate.net/publication/380534842_Analyzing_the_role_of_emissivity_in_stranded_conductors_for_overhead_power_lines) · [Conductor surface test](https://municipalinfonet.com/energy/magazine/369/article/Optimize-Capacity-of-Overhead-Lines-by-Conductor-Surface-Test.htm) · [USPTO 11174398 self-cleaning coating](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11174398) · [ACSR after 60 years](https://www.researchgate.net/publication/347331927_Characterization_of_an_aluminum_conductor_steel_reinforced_ACSR_after_60_years_of_operation) · [PowerLine-MTYOLO / MPCD](https://doi.org/10.3390/drones9070505) · [Processes 2024 broken / loose strands](https://doi.org/10.3390/pr12091832) · [YOLOv5s–U-Net conductor defects](https://pmc.ncbi.nlm.nih.gov/articles/PMC12074235) · [Strand breakage YOLOv8](https://www.researchgate.net/publication/385259052_Research_on_detection_method_of_transmission_line_strand_breakage_based_on_improved_YOLOv8_network_model) · [Distribution broken strands](https://link.springer.com/article/10.1007/s10791-026-10121-0).

- V2 tìm kiếm 27/10 (lượt 2, #2037): [ENA conductor condition monitoring — dấu hiệu nhìn thấy](https://www.energynetworks.com.au/news/conductor-condition-monitoring-milestone-1-report/) · [Aged ACSR conductors II — 20 dây Hydro-Québec, mất kẽm ↔ giảm cơ tính](https://www.researchgate.net/publication/3271792_Aged_ACSR_conductors_II_Prediction_of_remaining_life) · [ACSR > 60 năm, Pháp](https://www.sciencedirect.com/science/article/abs/pii/S1350630720315636) · [ACSR 26 năm, hư dưới tạ chống rung / kẹp néo](https://www.sciencedirect.com/science/article/abs/pii/S1350630711002160) · [ACSR 460 kV Paraná — mòn ma sát](https://www.researchgate.net/publication/257519754_Damage_investigation_of_the_aged_aluminium_cable_steel_reinforced_ACSR_conductors_in_a_high-voltage_transmission_line) · [ACSR nhôm sau 30 năm](https://www.sciencedirect.com/science/article/abs/pii/S135063072300554X) · [LineScout (Hydro-Québec)](https://www.researchgate.net/publication/273771174_LineScout_Technology_Opens_the_Way_to_Robotic_Inspection_and_Maintenance_of_High-Voltage_Power_Lines) · [LineRanger](https://www.researchgate.net/publication/335327285_LineRanger_Analysis_and_Field_Testing_of_an_Innovative_Robot_for_Efficient_Assessment_of_Bundled_High-Voltage_Powerlines) · [Human-in-the-loop anomaly detection — benchmark → công cụ](https://arxiv.org/pdf/2608.07770) · [3LC — gán nhãn bán tự động Grounding DINO, 100 ảnh hạt giống chuyên gia](https://www.edge-ai-vision.com/2025/12/breaking-the-human-accuracy-barrier-in-computer-vision-labeling/) · [AnomalyDINO (WACV 2025)](https://openaccess.thecvf.com/content/WACV2025/papers/Damm_AnomalyDINO_Boosting_Patch-Based_Few-Shot_Anomaly_Detection_with_DINOv2_WACV_2025_paper.pdf) · [ISP-AD (vết thật + tổng hợp)](https://arxiv.org/pdf/2503.04997). Kết luận lượt 2: **không thấy dataset ảnh công khai** về dây đã vận hành lâu năm (các bài chỉ mô tả mẫu cắt); các nghiên cứu mẫu dây cũ cho thấy hư hại tập trung **dưới tạ chống rung / kẹp** (V2).

## 13. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.12 | 2026-10-27 | Andy #2046: **§11.7 lượt GPT + kết luận vòng 1 đủ 3 AI** (8 ý mới nhận: kết luận âm trong ngân sách + hiệu chuẩn bộ tìm, gold nội bộ, ≥ 62 vết nặng, A / B công người = cổng, mask độc lập, G1–G4, rò qua chỉnh ontology, ISO/IEC 25012 · 4 ý không nhận · hoà giải 3 bất đồng · kế hoạch §10 sau vòng 1) · §0 Q8 · Word v0.12 |
| v0.11 | 2026-10-27 | Andy #2045 "viết cả hai nghiên cứu Pilot và Grok vào báo cáo, trước khi đọc GPT": **§11 phản biện tư vấn vòng 1** (đồng thuận 10 điểm · 3 bất đồng + cách xử lý · bổ sung khoa học: quy tắc ba, KTC Wilson cho KPI, định nghĩa đồng thuận, thiết kế few-shot · 6 ý không nhận · CA-071 · 5 việc Andy quyết) · §10 thêm **R3.5** + thứ tự sau tư vấn · Word v0.11 |
| v0.10 | 2026-10-27 | **Đính chính CA-071** (#2044): §6.5 — GT3 có 1 ảnh D1 (3 vết) + 3 ảnh D3 (17 vết), TRAIN 9 D1 + 10 D3 (trước ghi "thước chỉ D2"); kết luận "D1 / D3 quá ít để đo" giữ · Word v0.10 |
| v0.9 | 2026-10-27 | Andy #2039 / #2042: **§10b** dùng lại kết quả Hydro / LineVue (Qwen / SAM 3 / RF-DETR / GPT / gọi tên / bất thường / pipeline) · dataset xưởng dùng làm gì · đề xuất SRS-SC-001…007 (zero- / few-shot, chờ Andy) · thu dữ liệu trên dây mang điện vs drone · link tải · Word v0.9 (bản gửi tư vấn CONS-050 v0.6) |
| v0.8 | 2026-10-27 | Andy #2041: §6.5 bảng **3 loại đường kính dây** (V0: ~140 / ~265–310 / ~465–476 px; D2 = ~90 % ảnh; I-gold + handover50 chỉ D2) + hệ quả gold phân tầng · Phụ lục A thêm `nhom_day` · Word v0.8 |
| v0.7 | 2026-10-27 | Andy #2040: §2.1 nguồn ảnh = camera cố định trên robot chạy dọc dây (không phải drone) + hệ quả cho dữ liệu; drone = miền khác · Word v0.7 |
| v0.6 | 2026-10-27 | Andy #2038 "ok r1 r2": **§6.5 kết quả R1** (C1: anomaly = 107 clip sự kiện, good = khung lẻ, vết / ảnh như nhau → không dùng thư mục làm thước · C3: sợi ~65–80 px, 95 % crushed < 1 sợi = mức nhẹ · C4: `james-hif1g` = dây nhôm lão hoá ngoài trời, mòn bóng + sợi chĩa) · **R2: Phụ lục A Class Card v1.6 DRAFT** + 5 bảng crop `runs/LVL-RPT-035/c7/` · §10 R1 ✅ R2 ▶ · Word v0.6 kèm Phụ lục A |
| v0.5 | 2026-10-27 | Andy #2034 (Kinectrics không cung cấp) + #2037 (3 trọng tâm): §0 khối trọng tâm + ràng buộc, Q2 / Q5–Q7 sửa (bỏ "hỏi James", phương án C bỏ, phạm vi = dây dẫn) · §8.1 bảng câu hỏi → ai tìm hiểu · **§10 kế hoạch nghiên cứu R1–R7** · §11 nguồn tìm kiếm lượt 2 · Word v0.5 |
| v0.4 | 2026-10-27 | Andy #2032 "đây là các loại lỗi mục đích họ cần làm cho khách hàng": §0 dòng mục tiêu lớp · **§4b bảng ánh xạ 7 tham số Kinectrics ↔ lớp v1.5 (số box V0) ↔ định nghĩa Hydro / Kinectrics sét ↔ khoảng trống** · Word v0.4 |
| v0.3 | 2026-10-27 | Andy #2029 / #2030: §2.1 brochure Letter đọc lại V1 (dịch vụ "Visual Inspection" riêng, RTS, danh mục nhiều dịch vụ kiểm định) · §4 hư hại do sét theo báo cáo Kinectrics 9513-004-RC-0002-R00 (Broken · Major / Minor Melting · Splatter; ứng viên lớp `arc_damage`) · Word v0.3 |
| v0.2 | 2026-10-27 | Andy #2026 nhu cầu Kinectrics (chưa có phần mềm dán nhãn tự động → phân tích nhãn + đề xuất quy trình; ảnh để chẩn đoán defect sửa chữa): §0 khối nhu cầu · §2.2 đã biết · câu hỏi James 11 · Word v0.2 |
| v0.1 | 2026-10-27 | Word `LVL-RPT-035_KHAO_SAT_LINEVUE_NHU_CAU_DATASET_LOP_LOI_v0.1.docx` (7 trang, [make_report.py](make_report.py) — Andy #2023 "dễ đọc": chữ đậm, tô dòng tiêu đề bảng, độ rộng cột theo chữ). §6.4 kho `D:\Auto_Label\data\raw` (Andy #2022, chỉ đọc) + Q6 / Q7 + câu hỏi James 9–10. Tạo (Andy #2021): LineVue là ai (brochure V1) · CableInspect-AD thực chất (bài gốc V1, đính chính "nhà máy") · chuẩn ngành + lão hoá sẫm màu (V2) · dataset công khai · số V0 dataset LineVue (lớp theo bộ, thư mục khách vs nhãn) · tận dụng kết quả · 8 câu hỏi James · 3 phương án + kế hoạch trong lúc chờ |
