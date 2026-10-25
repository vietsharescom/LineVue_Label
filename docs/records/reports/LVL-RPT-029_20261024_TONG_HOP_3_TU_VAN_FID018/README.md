# LVL-RPT-029 — Tổng hợp 3 tư vấn (Pilot · Grok · GPT) phản biện FID-018 Stage 0 trọn vòng
ID: LVL-RPT-029 | Version: v0.5 | Status: DRAFT | Date: 2026-10-24
Truy vết: SRS-CS-001…010 · SRS-P1-002 · [CONS-041 v0.5](../../consultations/LVL-CONS-041_20261024_FID018_STAGE0_TRON_VONG_REQUEST.md) §2a / §2b / §2c (bảng đối chiếu từng ý) · nguyên văn [pilot.md](../../consultations/LVL-CONS-041/pilot.md) · [grok.md](../../consultations/LVL-CONS-041/grok.md) · [gpt.md](../../consultations/LVL-CONS-041/gpt.md) · [FID-018 v0.3](../../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) · QĐ 113 / 116–119 · Andy #1688 / #1689 / #1691
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** (căn cứ duyệt FID-018 v0.3) | Số: **V0** = đã đo / đọc trong repo · **V2** = nguồn ngoài AI nêu, chưa mở · **V3** = ý kiến / ước lượng
Cách đọc: §0 tóm tắt → §2 / §3 / §4 **mỗi AI nói gì (đầy đủ, theo thứ tự trong bản trả lời, không thêm ý Claude)** → §5 **so GPT với Grok** → §6–§8 đồng thuận · đã đưa vào FID · việc tiếp.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Hỏi gì | 9 câu (Q1–Q9) phản biện FID-018: Class Card 3 tầng · prompt tìm lỗi · quy tên · gọi tên bằng anchors · bóng râm · cổng ô 5 theo giờ công · độc lập GT3 · thứ tự · chỗ có thể sai |
| Ai trả lời đúng câu | **Grok** và **GPT** trả lời đúng Q1–Q9. **Pilot** trả lời **bộ câu hỏi cũ** (trạng thái ~23/10), chỉ dùng được vài ý |
| Kết luận chung | Cả ba **đồng ý hướng** (Stage 0 → 1 → 2, tìm vùng không lớp → SAM 3 → OBB → gọi tên bằng anchors, cổng = công người). Không ai đề nghị làm lại nghiên cứu. Grok: "đúng hướng, chỉnh nhỏ, siết thước". GPT: **APPROVE WITH REVISION — sửa thiết kế trước khi chạy** |
| GPT vs Grok | Cùng hướng; **GPT chặt hơn về phương pháp** (GT3 không còn độc lập hoàn toàn · 15 cặp ghép ngẫu nhiên · INCONCLUSIVE · rủi ro OBB / chuẩn box Hydro / automation bias); **Grok thực tế hơn cho một người** (ít trường, ít bước). FID-018 v0.3 lấy thiết kế GPT, giữ mức vừa sức kiểu Grok (D5, N1c tuỳ chọn) — §5 |
| Đã đưa vào | FID-018 v0.2 (8 sửa từ Grok + Pilot) → **v0.3** (9 sửa từ GPT) — DRAFT, chờ Andy duyệt |
| Không nhận | Pilot: "S4 + S5 tăng sau làm sạch B1 / B2" (đã đo KHÔNG ĐẠT) · "S4 / S5 bắt spaced strand" (vòng tròn, lần 2) · mức F1 theo số box (không nguồn). GPT: "mask IoU với mask độc lập" (chưa có mask người vẽ → thay bằng đánh dấu đạt / không) |
| Andy cần quyết | duyệt FID-018 v0.3 · D1 + D2 (~30–35 phút) · D5 có / bao nhiêu ảnh · N1c + N1 / N1b tốn tiền GPT · lô M0 15 cặp ghép (§8) |

## 1. Ba nguồn
| Nguồn | Tệp nguyên văn (sha256 khớp bản Andy dán) | Đúng câu? | Số ý (CONS-041) | Nhận | Nguồn ngoài |
|---|---|---|---|---|---|
| Pilot (Copilot) | `pilot.md` — `7e96242c…6d08c3b` | **Không** (bộ câu cũ) | 13 | 6 (một phần) · 3 không | không |
| Grok | `grok.md` — `c9fb47e0…df3c5e688` | Có | 13 | 13 (2 ý ghi nhận V3) | không (tự ghi "không bịa paper") |
| GPT | `gpt.md` — `74a748d1…e6e7d115` | Có | 23 | 21 + 2 có điều kiện / một phần | W3C DCAT 3 · *Datasheets for Datasets* · DINOv2 — **V2** (không link / trang, chưa mở trong phiên) |

Không AI nào đưa **số đo mới**; mọi số trong trả lời là số ta đã đưa ở CONS-041 §1 (V0) hoặc ước lượng (V3).

## 2. GPT nói gì (đầy đủ — theo 11 mục của `gpt.md`)
### 2.0 Kết luận: APPROVE WITH REVISION
- Đồng ý cần chạy lại Stage 0 trên đúng dữ liệu LineVue, nhưng **không nên chỉ chạy lại các model để lấy P/R/F1**.
- FID-018 đi đúng khi quay về yêu cầu gốc James: hệ thống gán nhãn có AI hỗ trợ, nhiều khách; "Good enough?" = **tiết kiệm công gán nhãn mà không giảm chất lượng**, không phải ngưỡng F1 tuỳ ý.
- **Sửa thiết kế trước khi chạy, không phải làm lại toàn bộ nghiên cứu.**

### 2.1 Đánh giá tổng thể
| Thành phần | GPT quyết | Nhận xét |
|---|---|---|
| Class Card 3 tầng | Giữ, bổ sung | Đúng hướng cho hệ thống nhiều khách |
| Tìm vùng không cần lớp | Giữ làm baseline | Tránh VLM tự đặt tên tuỳ ý |
| SAM 3 → mask → OBB | Giữ | **Không được coi mask là đúng khi chưa có thước độc lập** |
| Gọi tên bằng anchors | Thử có đối chứng | Chưa chứng minh trên LineVue |
| Bóng râm = non-defect | Giữ, làm rõ | Phải phân biệt **bóng che lỗi** và **bóng bị nhầm thành lỗi** |
| GT3 v1.2 | Sửa giao thức | Tránh làm hỏng tính độc lập của thước |
| Ô 5 theo giờ công | Đúng mục tiêu | 30 ảnh **chỉ đủ pilot**, không đủ chứng minh tổng quát |
| Stage 0 → 1 → 2 | Giữ | Thêm cổng chất lượng và kiểm soát chi phí |

**Ba lý do không chạy nguyên phương án:** (1) GT3 24 ảnh, **chỉ 2 ảnh lành** — không đủ kết luận báo nhầm trên ảnh Good, nhất là khi thư mục Good của khách chứa nhiều lỗi · (2) **thước và ontology chưa ổn định** — GT3 vẽ theo 7 lớp Hydro, LineVue đã sang 6 lớp, thêm discoloration · (3) **hiệu quả nháp chưa đo theo thời gian** — precision tốt vẫn có thể làm người chậm hơn (s1b002: xoá 76 · giữ 18 · thêm 24). → **Vấn đề phương pháp, không giải bằng model lớn hơn.**

### 2.2 Q1 — Class Card 3 tầng (độ tin: cao về phiên bản / truy nguồn / quy tắc; vừa về ý James)
- Giữ thiết kế, nhưng biến Class Card thành **hợp đồng dữ liệu có phiên bản**. Ba tầng hợp tinh thần "Type, anchors, prompts", nhưng đó là **diễn giải của nhóm, James chưa xác nhận**.
- Trường đề nghị thêm:

| Trường | Tác dụng |
|---|---|
| `schema_version`, `project_id`, `customer_id` | cách ly khách, kiểm soát thay đổi |
| `roi_definition`, `exclusion_zones` | vật cần kiểm và vùng không chấm |
| `class_id`, `display_name`, `definition` | danh tính lớp ổn định |
| `positive_criteria`, `negative_criteria` | quy tắc có / không có lỗi |
| `aliases` | chuẩn hoá từ đồng nghĩa |
| `anchor_ids`, `anchor_source_split` | truy nguồn ảnh mẫu |
| `min_visible_size`, `box_policy`, `mask_policy` | chuẩn vẽ và cỡ chấm được |
| `ignore_policy`, `uncertain_policy` | vùng không phân xử được |
| `ontology_version`, `approval_status` | khoá ontology trước đánh giá |

- Ví dụ nồi hơi: "steam leak" có thể **không thấy được trong ảnh RGB tĩnh** → cần `sensor_modality` + `observable_evidence`, nếu không hệ thống bị đòi nhận ra thứ cảm biến không ghi được.
- Nguồn: W3C DCAT 3, *Datasheets for Datasets* — GPT tự ghi là tham khảo thiết kế, không bắt buộc.

### 2.3 Q2 — Prompt tìm lỗi (độ tin: cao về không dò prompt vô hạn; vừa về lợi ích P1 / P2)
- Chỉ **ablation nhỏ**, không mở lại dò prompt hàng loạt:

| Nhánh | Prompt | Mục đích |
|---|---|---|
| P0 | một câu mở, không hỏi tên lớp | baseline định vị |
| P1 | P0 + mô tả hiện tượng lỗi LineVue + điều kiện loại trừ bóng | kiểm tác dụng ngữ cảnh |
| P2 | một lượt tìm vùng **và** chọn `class_id` trong danh sách đóng | ràng buộc từ vựng giúp hay làm mất recall |

- Không hỏi từng lớp (đã đo: GPT "có" ~50 % lượt lớp vắng, một vùng nhiều lớp).
- "shadows are NOT defects" có thể bớt FP nhưng **chưa đo thì không phải bộ lọc tin được**; bóng có thể **che lỗi thật** → không loại cả vùng có bóng.
- Đo mỗi nhánh: TP / FP / FN, recall, nháp / ảnh, FP trên vùng bóng, **thời gian người sửa**; giữ tiền xử lý giống nhau, **không đổi prompt và crop cùng lúc**.

### 2.4 Q3 — Chuẩn hoá tên lỗi (độ tin: cao)
- **Alias cần nhưng không đủ**; không để VLM tự đặt tên rồi ép bằng alias. "gouge" = 17 crushed + 10 long scratch → tên mơ hồ, không ánh xạ tất định.
- Thứ tự: (1) danh sách đóng khi thử VLM gọi tên · (2) alias chỉ cho tên **một nghĩa**, tên mơ hồ → `needs_visual_classification` · (3) gọi tên bằng **ảnh vùng lỗi + anchors**, không chỉ chữ · (4) điểm các lớp sát nhau → `uncertain` cho người duyệt.
- **Tách hai độ đo:** định vị đúng · tên đúng *khi vùng đã trúng*. Khoanh đúng gọi sai = lỗi phân loại, không gộp vào lỗi định vị.

### 2.5 Q4 — Gọi tên bằng anchors (độ tin: cao về thiết kế so sánh; vừa về DINOv2 kNN tốt nhất)
- Bắt đầu bằng **DINOv2 kNN trên crop**, nhưng **không mặc định thắng** vì tốt trên Hydro. So ba nhánh trên cùng vùng người xác nhận, trước khi ghép detector:

| Nhánh | Cách | Ưu | Rủi ro |
|---|---|---|---|
| C0 | DINOv2 + cosine kNN | nhẹ, dễ cập nhật anchors, không train | học ánh sáng / nền cáp thay vì lỗi |
| C1 | logistic trên embedding DINOv2 | ranh giới lớp tốt hơn kNN | ít nhãn, lệch lớp |
| C2 | VLM chọn 1 lớp danh sách đóng, có anchors trong prompt | dùng ngữ cảnh | chậm, bị ảnh mẫu dẫn sai |

- SAM 3 làm **segmentation**, không làm classifier mặc định; muốn thử exemplar SAM 3 phải kiểm checkpoint / API có hỗ trợ thật.
- Số anchors: pilot **1 / 3 / 5 / 10 / lớp** + một nhánh dùng tất cả — để đo đường học, **không phải số tối ưu**.
- bent / broken / welded: không suy từ Hydro sang LineVue; cũng không nằm trong ontology LineVue.
- **Rò dữ liệu:** tách anchors và thước **theo video, cáp, đơn vị vật lý**, không chỉ theo ảnh — nếu không classifier học điều kiện chụp.
- Nguồn: DINOv2 — *Learning Robust Visual Features without Supervision*.

### 2.6 Q5 — Bóng râm (độ tin: cao)
- Đúng khi coi bóng là nhiễu lớn, nhưng **không biến bóng thành lớp lỗi xuất annotation**.
- Ba trạng thái: **defect** (bằng chứng lỗi vật lý) · **nuisance** (bóng, phản quang, ánh sáng gây nháp sai) · **ignore / occluded** (không xác định được do che khuất / ảnh kém).
- 30–50 box bóng: lấy **theo nhiều video, độ đậm, vị trí, hình dạng**; không coi là đại diện toàn bộ bóng.
- Hai cơ chế đo riêng: **N0 lọc hậu xử lý** (phân loại nhẹ nhận nháp bóng, chỉ loại khi đủ chắc; **đếm TP bị loại nhầm**) · **N1 hard negative** (vùng bóng đã xác nhận đưa vào train RF-DETR làm nền; **không cần lớp shadow**).
- **Không đưa ảnh bóng chưa rà toàn ảnh làm ảnh âm** — lỗi thật có thể nằm dưới bóng.

### 2.7 Q6 — Cổng ô 5: 30 ảnh và 50 % mask (độ tin: cao)
- **30 ảnh đủ pilot vận hành, chưa đủ** xác nhận lợi ích thời gian ổn định hay chất lượng tương đương.
- Quan trọng nhất: đo **thời gian hoàn thành một ảnh đạt chất lượng**, không chỉ thời gian thao tác trên nháp được giữ.

| Chỉ số | Vai trò |
|---|---|
| **Phút / ảnh hoàn tất** | chính (năng suất) |
| Phút / vết xác nhận | phụ, kiểm soát độ khó |
| **Vết bỏ sót sau người duyệt** | cổng an toàn chất lượng |
| Box / mask / class / OBB đạt chuẩn | chất lượng đầu ra |
| Số thao tác xoá / sửa / thêm | phân tích công |
| Tỉ lệ nháp giữ nguyên | mức hữu ích |
| Thời gian AI / GPU, tiền API | chi phí |
| Mức tin theo nháp AI | phát hiện automation bias |

- "≥ 50 % mask đạt" **không làm cổng cứng**: 50 % còn lại có thể sửa rất lâu · AI bỏ sót khiến người mất công tìm · "mask đạt" dễ bị định nghĩa quá dễ nếu so IoU với mask máy · nhiều box giả làm người chậm hơn.
- **Thiết kế pilot:** ~30 ảnh = **15 cặp** ghép theo video / số lỗi / độ khó / ánh sáng / bóng; trong cặp **ngẫu nhiên** một ảnh AI-assisted, một ảnh manual · **không** 15 đầu AI / 15 sau manual (học dần) · luân phiên ngẫu nhiên có cân bằng · **kiểm toàn ảnh ở cả hai chế độ** · mỗi ảnh lưu giờ bắt đầu / kết thúc / nghỉ, số thao tác, nhãn cuối · **audit mù** ít nhất một mẫu, lý tưởng cả 30 ảnh bởi người độc lập — một người vừa gán vừa audit thì **ghi giới hạn**.
- Quyết định: tiếp AI-assisted chỉ khi **có tín hiệu tiết kiệm thời gian và không có bằng chứng tăng bỏ sót lỗi nặng**; chênh nhỏ → **INCONCLUSIVE, không ép PASS**.

### 2.8 Q7 — GT3 còn độc lập không? (độ tin: cao)
- Giữ GT3 làm **thước đánh giá có điều kiện**, nhưng **không gọi là thước xác nhận chưa từng bị model ảnh hưởng**. Ba vấn đề: người vẽ đã tiếp xúc nháp AI sau khi tạo GT3 · ontology đổi 7 → 6 lớp · discoloration / sơn / keo có thể bị bỏ qua.
- Không sửa → thước sai định nghĩa mới; sửa không kiểm soát → mất độc lập → **sửa có truy vết**.
- **Giao thức GT3 v1.2:** đóng băng v1.0, không ghi đè · **khoá ontology LineVue v1.0 + rubric trước khi sửa** · ảnh gốc không overlay AI, không hiện prediction / provenance · **rà toàn bộ 24 ảnh, không chỉ 31 box `other`, tìm cả lỗi mới** · lưu từng thay đổi (thêm / xoá / đổi lớp / sửa hình, lý do, người duyệt) · **tách thay đổi do ontology với do phát hiện thiếu** · đóng băng v1.2 trước khi chạy và xem kết quả mới.
- Andy đã xem nháp → giao thức **giảm, không loại hết** thiên lệch; xác nhận nghiêm ngặt cần ảnh mới từ `hold` vẽ blind-first hoặc người thứ hai.
- Cỡ: 24 ảnh / 132 box / 2 ảnh lành — đủ sàng lọc khác biệt lớn về định vị; **2 ảnh lành không đủ** ước báo nhầm trên Good; lớp hiếm không đủ mẫu.
- Đề xuất: GT3 = **thước development đã khoá**, giữ test nguyên trạng, xây **tập xác nhận bổ sung theo đơn vị vật lý** — ưu tiên ảnh lành đã xác minh, bóng mạnh, lỗi mảnh, video chưa đại diện; không cần vẽ hàng trăm ảnh ngay.

### 2.9 Q8 — Thứ tự (độ tin: cao)
- Thứ tự nhìn chung đúng, nhưng **tách Stage 0 thành kiểm chất lượng kỹ thuật và kiểm hiệu quả công người**; không chờ hết nghiên cứu prompt / anchors / SAM 3 mới vào Stage 1.
- Sáu bước: (1) **khoá Class Card + sửa GT3** (ontology, rubric, audit 24 ảnh, kiểm split theo đơn vị vật lý, khoá cấu hình baseline) · (2) **Stage 0 trên LineVue** — S4 + S5, GPT S2 nếu được phép, **Qwen baseline đã khoá**, SAM 3, bộ gọi tên; cùng ảnh, cùng luật ghép; **không chọn cấu hình bằng thước xác nhận** · (3) **kiểm đầu ra** — chấm riêng box / mask / OBB / class; vết bỏ sót; vùng bóng; **không dùng mIoU với mask SAM 3 làm gold** · (4) **pilot Stage 1 30 ảnh** — AI-assisted vs manual · (5) **RF-DETR Stage 2** — chỉ nhãn train đã duyệt, split theo video / cáp, ảnh âm đã kiểm toàn ảnh, **một lớp defect** · (6) **lô Stage 2 đầu** — RF-DETR nháp, người sửa, đo thời gian, chấm model khoá; chỉ giữ model mới khi lợi ích được xác nhận.
- **Hoãn:** QLoRA Qwen · SAM 3 crop ablation mới · thử nhiều prompt · tối ưu classifier đa lớp.
- **Không bỏ Qwen** khỏi phép so — James yêu cầu nhánh local Qwen → báo công bằng kết quả Qwen đã khoá kể cả khi kém; không cần chạy lại 13 cấu hình.

### 2.10 Q9 — Giả định có thể sai
| Rủi ro | Vì sao nguy hiểm | Khắc phục |
|---|---|---|
| Một người không chuyên vừa xây gold vừa quyết lỗi | nhãn nhất quán nhưng sai kỹ thuật | khách / chuyên gia xác nhận rubric + một mẫu bất đồng |
| Coi GT3 độc lập hoàn toàn | vẽ mù ban đầu không xoá ảnh hưởng xem nháp sau | lưu provenance, tách dev và xác nhận mới |
| Dùng Hydro định chuẩn box LineVue | hai miền khác; box theo bề rộng sợi có thể không hợp mọi lỗi LineVue | **xin khách xác nhận quy tắc hình học trên ảnh LineVue** |
| Tìm vùng không lớp luôn tốt hơn | có lỗi cần kiến thức hiện tượng mới thấy | giữ một ablation class-aware có kiểm soát |
| Anomaly top 3–5 đủ cho người gán | recall thấp tạo cảm giác ảnh đã kiểm đủ | **bắt buộc kiểm toàn ảnh**, đo bỏ sót |
| Class Card dùng chung mọi khách | cảm biến, vật liệu, lỗi, ontology khác | schema chung, cấu hình + model theo dự án |
| Alias giải quyết tên lỗi | "gouge" không một-một | phân loại bằng ảnh + uncertain |
| Thư mục Good làm normal bank | phần lớn có lỗi | chỉ ảnh lành đã xác minh / phương pháp chịu nhiễm có kiểm chứng |
| F1 tốt = công cụ tốt | nháp sai + bỏ sót làm người chậm | đo chất lượng + phút / ảnh hoàn tất |
| Stage 2 tự cải thiện mỗi vòng | nhãn mới nhiễu / lệch / ít | so model trước trên thước khoá, **không tự động promote** |

- Đưa thêm lên P0: **OBB có thể đúng theo mask nhưng sai theo hình học lỗi thật** (mask ăn nền cáp → OBB là hình chữ nhật xoay của mask sai) → kiểm riêng OBB và khả năng sửa trong CVAT.

### 2.11 Quyết định cuối + tiêu chí nghiệm thu
| Hạng mục | GPT quyết |
|---|---|
| Kiến trúc Stage 0 | **APPROVE** |
| Class Card 3 tầng | **REVISE** |
| GT3 v1.2 | **REVISE FIRST** |
| Prompt / anchors | **LIMITED ABLATION** |
| Stage 1 pilot 30 ảnh | **APPROVE AS PILOT** |
| Stage 2 RF-DETR | **APPROVE AFTER LABEL AUDIT** |

| Nhóm nghiệm thu (khoá trước khi chạy, không một ngưỡng F1 duy nhất) | Điều kiện |
|---|---|
| Tái lập | cùng ảnh, model, prompt, preprocessing, threshold, manifest, run record |
| Cách ly dữ liệu | không lẫn khách, không lấy ảnh thước làm train / anchors |
| Detection | P / R / F1, recall theo loại lỗi, FP / ảnh, đặc biệt trên ảnh bóng |
| Segmentation | mask IoU / Dice với mask độc lập, tỉ lệ mask cần sửa |
| Classification | top-1 / top-3, confusion matrix, uncertain rate |
| Annotation | box + mask + OBB + `class_id` hợp lệ, import / export CVAT |
| Năng suất | phút / ảnh, số thao tác, tỉ lệ lỗi bỏ sót sau duyệt |
| Chi phí | GPU giây / ảnh, API USD / ảnh, thời gian người |

**Khuyến nghị cuối:** sửa GT3 + Class Card trước → **một vòng** Stage 0 có đối chứng giới hạn → nhanh chóng pilot người dùng 30 ảnh. **Đừng biến Stage 0 thành chuỗi thử model vô hạn.** Giá trị LineVue = nhãn cuối đúng hơn hoặc tương đương với ít công người hơn, và dùng quy trình đó để train detector local qua Stage 2.

## 3. Grok nói gì (đầy đủ — theo thứ tự `grok.md`)
### 3.0 Nhận định tổng
- **Đã đúng hướng:** GT3 vẽ mù là "thước độc lập duy nhất đáng tin hơn gold_dev" · tách tìm vùng (không lớp) → gọi tên bằng anchors khớp thực tế khách · QĐ 117 đúng bài toán sản phẩm · QĐ 118 "cần giữ cứng" · bỏ point, bỏ tối ưu Qwen tự tìm box khớp số đã đo.
- **Điểm yếu cấu trúc:** GT3 quá mỏng (24 ảnh, 132 box, 1 người, tên lớp chưa kiểm) để quyết theo lớp hay "good enough" vững · chỉ 12 ảnh lành — mọi anomaly bank / calibration yếu; PatchCore trên 526 "good" bẩn là rủi ro đã đo · phân bố lỗi LineVue ≠ Hydro → chuyển số Hydro sang đều lạc quan · **pipeline chưa chạy trọn 2 stage với người thật — đây mới là nút thắt**, không phải thêm một điểm F1 · bóng râm vừa là FP của maps vừa là nhầm của VLM.
- FID-018 đúng tinh thần slide, nhưng **cần siết thước, độc lập và kỳ vọng cỡ mẫu** trước khi coi "chạy lại Stage 0" là quyết định cổng.

### 3.1 Q1 — Class Card (độ tin: cao về hướng; vừa về danh sách trường)
- Đúng tinh thần "Type, anchors, prompts"; đủ để đổi khách không sửa code nếu thêm vài trường: **ví dụ biên** (chấp nhận / từ chối — một dòng chữ + 1–2 ảnh) · `severity_level` tuỳ chọn · `non_defect` giữ, **bắt buộc có ảnh mẫu bóng / phản quang** khi miền nhiễu mạnh · **version + approved_by**.
- Không có chuẩn "Class Card" bắt buộc; gần nhất là label schema / data card / ontology nhẹ (datasheets for datasets). **Không cần OWL nặng.**

### 3.2 Q2 — Prompt (độ tin: cao)
- Thử **câu mở + câu "KHÔNG phải lỗi"** trước; không hỏi từng lớp làm mặc định.
- Danh sách đóng một lượt: **hữu ích sau khi đã có vùng, không thay detect mở**.
- "Shadows are NOT defects": **tác dụng một phần** — vẫn cần lớp nhiễu / ảnh mẫu âm.
- Thứ tự: (1) câu mở + non-defect → (2) thêm câu ngữ cảnh "lỗi thường gặp…" chỉ khi (1) ổn → (3) danh sách đóng chỉ cho gọi tên / hậu xử lý.

### 3.3 Q3 — Tên (độ tin: cao cho Phase 1; vừa dài hạn)
- **Alias + quy `class_id` đủ cho Phase 1**; embedding / LLM map chỉ thêm khi alias không phủ.
- "gouge": **alias đa lớp có trọng số hoặc bắt người chọn** khi không unique; không gán cứng.

### 3.4 Q4 — Anchors (độ tin: vừa)
- DINOv2 kNN / prototype hợp lý khi ít nhãn; **phải đo trên LineVue**.
- Cách khác: ảnh mẫu trong prompt VLM (Qwen đã yếu; GPT có thể khá hơn nhưng tốn tiền) · **bộ phân loại nhẹ trên crop — đáng thử song song** · SAM 3 exemplar hợp cho mask, chưa phải tên lớp.
- **5–15 anchors / lớp**, đa dạng lượt + mức độ; tối thiểu 3 nếu lớp hiếm.
- **Rủi ro chung video: cao** (cùng cáp / ánh sáng → kNN lạc quan); anchors từ `train_fit`, không từ GT3 / hold; chấm tên trên GT3.

### 3.5 Q5 — Bóng râm (độ tin: cao)
- Đúng cách; làm đủ 3: (1) ảnh mẫu âm / non_defect trong detect · (2) **lớp nhiễu khi train detector (hoặc hard negative)** · (3) báo riêng FP do bóng.
- 30–50 box bóng hợp lý; đưa vào ngân hàng "không xuất" **và vào calibration anomaly nếu dùng maps**.

### 3.6 Q6 — Cổng giờ công (độ tin: cao về nguyên tắc; vừa về cỡ 30)
- Hướng đúng nhưng ~30 ảnh / một người / một lần **chỉ là tín hiệu sớm**. "≥ 50 % mask" hợp lý như **tín hiệu phụ**.
- Đo thêm: giây / ảnh nháp vs tay, **xen kẽ** để giảm học dần · ACCEPT / EDIT / DELETE / ADD · số vết người thêm (nháp sót) · chất lượng cuối vs GT3 hoặc tự kiểm lại · tỉ lệ "tin nháp" (tuỳ chọn, hỏi 1 câu / ảnh).

### 3.7 Q7 — GT3 (độ tin: cao về rủi ro; vừa về quy trình)
- Gán lại lớp / thêm discoloration sau khi thấy nháp **làm yếu độc lập nếu không kiểm soát**.
- Cách sạch: **khoá GT3 v1.1** (không sửa hình học đã dùng chấm) · lớp / discoloration làm trong phiên **mù tên nguồn, không hiện nháp**, hoặc người khác / sau ≥ 1 ngày · **báo hai số: hình học vs lớp (v1.2)**.
- 24 ảnh đủ tín hiệu sớm tổng, không đủ quyết theo lớp hiếm → **ô 5 dựa P / R / F1 gộp + giờ công**.

### 3.8 Q8 — Thứ tự (độ tin: cao)
- Hợp lý, chỉnh nhỏ: (1) siết thước GT3 v1.2 mù + **audit thêm ảnh lành nếu còn công (> 12)** · (2) Stage 0 trên GT3 (maps QĐ 113 + GPT nếu được) → SAM → anchors (pilot) · (3) ô 5 = GT3 + lô 30 ảnh nửa nháp / nửa tay · (4) lô Stage 1 lớn hơn · (5) **RF-DETR 1 lớp (hoặc 4–5 lớp chính)** → giữ trên GT3 · (6) nháp lô 2 = khép vòng.
- Trì hoãn gọi tên nhiều nhánh (QĐ 116) đến khi box ổn; **đừng chặn Stage 1**. GPU 8 GB + một người **khả thi nếu không chạy song song quá nhiều EXP**; ưu tiên lô người và một nguồn nháp chính.

### 3.9 Q9 — Chỗ có thể sai
GT3 24 ảnh quá mỏng để quyết theo lớp · kho 526 "good" bẩn (~82 % có vết) → PatchCore mang FP bóng + vết · 12 ảnh lành chưa đủ calibration · đánh giá chủ yếu F1 box trong khi sản phẩm là công người + mask đạt · gán lại GT3 không mù → mất độc lập · kỳ vọng maps LineVue ≈ số gold_dev (GT3 đã cho R 0,21–0,28) · **thiếu chuẩn hoá crop / SAM (6× box) khi so nguồn** → so mask nhiễu · "chạy thông code" ≠ "chạy trọn vòng người" · tên lớp GT3 chưa kiểm → số theo lớp đều mềm · **thiếu non_defect bóng trong train → detector Stage 2 học bóng = defect**.

### 3.10 Kết luận điều phối
| Hạng mục | Grok đánh giá |
|---|---|
| Mục tiêu đúng dataset | đúng — trọng tâm GT3 + LineVue, không lấy Hydro làm thước |
| Nguồn nháp | hợp lý (maps tại chỗ + GPT khi được phép); **Qwen tự tìm không ưu tiên** |
| Gọi tên | anchors hợp ít nhãn; cần đo LineVue |
| Cổng ô 5 | đúng tinh thần công người; cỡ mẫu chỉ cho tín hiệu sớm |
| Thước | **GT3 là tài sản quý nhất** — bảo vệ độc lập, không quá tải ý nghĩa thống kê |
| Lỗ hổng lớn nhất | ảnh lành sạch quá ít + GT3 mỏng + chưa có vòng người Stage 1 đầy đủ |

Khung đúng: bảo vệ / nâng GT3 (v1.2 mù, không phá hình học) → đo tìm vùng + mask trên GT3 → pilot gọi tên anchors trên vùng đúng → ô 5 = GT3 (tín hiệu) + lô ~30 ảnh giờ công → rồi mới mở rộng Stage 1 → RF-DETR → giữ trên GT3. **Không dùng gold_dev tuyên bố "Stage 0 đạt"**; không kỳ vọng F1 IoU 0,3 cao khi box ~22 px — báo thêm "tâm trong vết", nhưng cổng sản phẩm vẫn là công người + chất lượng nhãn cuối.

## 4. Pilot nói gì (trả lời bộ câu hỏi CŨ — tóm tắt `pilot.md`)
Pilot không trả lời Q1–Q9 CONS-041; câu hỏi Pilot tự đặt: đường local nào ≥ GPT S2 · thuật toán hay thước trước · GT3 đủ chưa · anomaly branch · chưng cất GPT → RF-DETR · spaced strand · SAM 3 · trình tự.
- **Tổng:** thiết kế đã tiến xa; phản biện 2 điểm — nhóm **đánh giá thấp Stage 2 có giám sát** và **đánh giá cao độ tin của kết quả gold_dev**. Hướng xác suất cao nhất: **GPT S2 + anomaly proposal + người duyệt + RF-DETR**.
- Xếp hạng đường local: #1 **RF-DETR Stage 2** (ước 300–500 box → F1 0,40–0,55; 800–1.500 → 0,50–0,70; "độ tin cao" — **số không nguồn, V3**) · #2 **S4 + S5** (~0,35–0,45 F1 *sau làm sạch B1 / B2* — **B1 / B2 đã đo KHÔNG ĐẠT**) · #3 Qwen verifier / ranking (+0,02–0,05) · #4 open-vocab (AP50 0,02–0,20, chưa đáng đầu tư).
- Thước: gold_dev phát triển → GT3 xác nhận → gold_final kết luận; GT3 = "independent sanity check", chưa phải thước cuối; Stage 1 chỉ cần lớp `defect`.
- Anomaly: đừng tăng độ mịn; ưu tiên verified_good / clean_good_bank, **ngưỡng toàn cục hiệu chỉnh trên ảnh good sạch** thay phân vị 95 % / ảnh; **kho good bẩn là rủi ro nghiêm trọng nhất**, cần 50–100 ảnh good xác minh.
- Chưng cất GPT → RF-DETR: hướng mạnh nhất; rủi ro RF-DETR học vết GPT sót → đề xuất từ **GPT + S4 + S5**, không GPT đơn độc.
- spaced strand là "bất thường cấu trúc", S4 / S5 bắt cao (**vòng tròn — đã loại ở CONS-039**); hỏi James, chấm center-hit.
- SAM 3: M0 chỉ là mặc định tạm tới khi có mask độc lập.
- Trình tự / 2 tuần: GT3 → B1 / B2 → GPT S2 lô 1 → Andy sửa CVAT → RF-DETR → chấm GPT S2 · S4 + S5 · GPT + S4 + S5 · RF-DETR trên GT3. Không mở thêm detector Qwen.
- Chỗ nhóm sai: quá tập trung Qwen · tin quá nhiều dev · đánh giá thấp ảnh good bẩn.

### 4b. Pilot gửi lại — phản biện đúng FID-018 (`pilot_r2.md`, sha256 `ae17f5f0…ac4e9fff`)
- Chấm: kiến trúc Stage 0 **9 / 10** · thực thi **8,5 / 10** · quản trị dữ liệu **9,5 / 10** · rủi ro còn lại: GT3 nhỏ + recall proposal thấp. **Nếu phải duyệt hôm nay: duyệt để thực hiện.**
- Điểm mạnh: tách **định vị** và **gọi tên** (đúng nhất — "gouge / abrasion / scratch" lẫn lộn) · ô 5 = tiết kiệm công người (QĐ 117 — cách hiểu đúng slide James) · S1–S5 giải rủi ro thước / lớp thay đổi trong lúc đo.
- Điểm yếu: **GT3 đủ ra quyết định pilot, chưa đủ khẳng định model A > B** · **recall proposal 0,21–0,28** → SAM 3 / OBB / gọi tên đều bị giới hạn bởi proposal.
- Giữ nguyên: N0 Qwen A11_vote2 (báo công bằng) · N2 S4 + S5 + cổng Qwen dùng lại EXP-044.
- Bổ sung: **ô 5 thêm "recall không giảm rõ"** (không chỉ precision).
- Thứ tự: khoá GT3 v1.2 → EXP-053 A → ô 5 → M0 30 ảnh → RF-DETR 1 lớp → giữ / bỏ. Câu hỏi đích: *nguồn nào giúp Andy gán nhanh hơn mà không giảm chất lượng nhãn cuối*.

### 4c. Cross-check FID-018 với cả 4 bản (Andy #1701)
Claude đọc lại nguyên văn 4 bản, tìm **18 chỗ FID v0.6 còn sót / lệch** (CONS-041 §2e X1–X18) → FID-018 **v0.7**. Lớn nhất: ô 5 thêm recall · N2 dùng kho B0 bẩn chưa ghi giới hạn · audit nhãn train trước RF-DETR · lọc bóng hậu xử lý + SAM 3 exemplar + crop 6× ghi rõ hoãn · ablation "biết lớp" hoãn có chủ ý · ảnh lành M0 vào sổ hiệu chỉnh · GPU chạy tuần tự.

### 4d. Grok gửi lại — cross-check FID v0.6 (`grok_r2.md`, sha256 `b39691d8…550056a3`)
- Kết luận: **FID-018 đủ chất lượng để APPROVED và thực hiện**; không cần vòng phản biện thiết kế thêm; duyệt sau khi Andy trả lời các câu §6.
- Nhất quán nội bộ: 12 điểm khớp (QĐ 117–120, hai loại số, đóng băng v1.2, ô 5 gộp, P0 / P1 chỉ đổi prompt, N2 dùng lại, gọi tên trên box Andy, M0 xen kẽ…) — **không thấy mâu thuẫn cứng**.
- Bảng rủi ro kèm cột **"cần nhớ khi báo cáo"** → FID v0.8 gom thành **§4 "Luật báo cáo EXP-053"**.
- Một câu: *chạy được; kết luận phải khiêm tốn (gộp, tín hiệu sớm, INCONCLUSIVE); sản phẩm thắng / thua ở M0 + vòng Stage 1 người, không ở F1 trên 24 ảnh.*
- **Dò lại từng ý Grok r1** (CONS-041 §2f): v0.7 vẫn sót 3 ý → FID v0.8: **Y1** số Hydro chuyển sang LineVue đều lạc quan · **Y2** thiếu bước **gom thêm nhãn Stage 1 trước khi train RF-DETR** (M0 30 ảnh không đủ — pilot 41 ảnh R 0,09) · **Y3** F1 IoU 0,3 thấp do box mảnh, luôn kèm ghép tâm.

### 4e. GPT gửi lại — cross-check FID v0.6 (`gpt_r2.md`, bản 23:05:47, sha256 `f1d6ee74…2223a06a`)
- Kết luận: **CONDITIONAL APPROVAL — 4 sửa bắt buộc trước EXP-053**; không cần mở thêm CONS hay thiết kế lại Stage 0. GPT tự ghi: chỉ đọc FID, chưa chạy repo → duyệt thiết kế, chưa xác nhận implementation.
- **P0-01 Thước định vị:** chấm định vị chỉ trên v1.1 (132) là nghịch lý — AI tìm đúng vết Andy mới thêm ở v1.2 vẫn bị tính FP → **định vị chính trên toàn bộ v1.2**, báo riêng 132 box cũ / box mới. *(Sửa QĐ 120 điểm 5 — chờ Andy xác nhận.)*
- **P0-02 Chưa có chấm end-to-end:** gọi tên trên box Andy = *oracle box*, không phải pipeline → thêm **predicted-box**: box AI → SAM 3 → OBB → `class_id`, đếm TP đúng **cả vị trí lẫn lớp**, recall theo lớp, **tỉ lệ annotation hoàn chỉnh đạt**.
- **P0-03 N3:** phải khoá trước luật gộp / bỏ trùng, thứ tự ưu tiên nguồn, provenance, **ngân sách nháp / ảnh**; báo cả số nháp phải duyệt / ảnh — cộng thẳng sẽ tăng recall giả và tăng công.
- **P0-04 Ô 5 hai thời điểm:** sau GT3 `PILOT_WITH_DRAFTS` / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` · sau M0 `STAGE1_WITH_DRAFTS` / `STAGE1_FROM_SCRATCH` / `INCONCLUSIVE` (code `decide.py` hiện chỉ có 2 trạng thái — V0).
- **P1:** P1 − P0 chỉ là tác dụng gộp, không chứng minh câu bóng · M0 ghi bảng cặp → task, INCONCLUSIVE ≠ không có lợi ích · lớp không có ảnh mẫu → `unsupported_class`, anchors chỉ từ ID đã khoá.
- **Số học:** 120 / 122 / 30 / 48 đều đúng; cần kiểm ở S1 rằng **10 box v1.1 thêm** là vết độc lập, không trùng.
- **Duyệt theo phần:** S1–S4 · validator · code + test = GO · EXP-053 = GO sau 4 P0 · M0 = GO sau khoá nguồn + cách đo · Stage 2 = chờ nhãn kiểm + kế hoạch riêng · "pipeline đạt hiệu quả trên khách mới" = **chưa đủ bằng chứng**.
- Câu chốt: *đừng để Stage 0 chạy đủ 5 ô mà chỉ đánh giá từng thành phần trong điều kiện lý tưởng — đo cả đường thật từ box AI tới annotation cuối, rồi kiểm người có xong nhanh hơn không.*
- → **FID-018 v0.9** (CONS-041 §2g W1–W11 + dò lại GPT r1: Z1 cặp theo ánh sáng / bóng · Z2 task đầu D / M ngẫu nhiên).

## 5. So GPT với Grok
### 5.1 Chung
| | Grok | GPT |
|---|---|---|
| Hướng | đúng hướng, chỉnh nhỏ, "siết thước" | APPROVE WITH REVISION — sửa thiết kế trước khi chạy |
| Độ sâu | ngắn, thực dụng; ít trường, ít bước | thiết kế thí nghiệm đầy đủ (ablation có kiểm soát biến, ghép cặp ngẫu nhiên, INCONCLUSIVE, audit mù, 8 nhóm nghiệm thu) |
| Nguồn | không dẫn paper ("không bịa paper") | DCAT 3 · Datasheets for Datasets · DINOv2 — không link (V2) |
| Số đo mới | không | không |

### 5.2 Chỗ khác nhau
| Vấn đề | Grok | GPT | Ai thuyết phục hơn (ý Claude) | Chốt FID-018 v0.3 |
|---|---|---|---|---|
| **GT3 có độc lập không** | "thước độc lập duy nhất đáng tin", "tài sản quý nhất" — bảo vệ là đủ | **không còn độc lập hoàn toàn** (Andy đã xem nháp ở task khác) → thước dev khoá, cần tập xác nhận mới | **GPT** — đúng thực tế | GT3 = dev khoá ("tín hiệu sớm") + D5 |
| **Sửa GT3** | khoá hình học v1.1; chỉ gán lại lớp + thêm discoloration, phiên không nháp | rà **cả 24 ảnh mọi lớp**, tìm vết sót; sổ thay đổi tách ontology / sót; khoá ontology trước | gộp — không mâu thuẫn | hình học v1.1 khoá **và** rà mọi lớp; box thêm tách `gt3_v1_2_them` |
| **Danh sách đóng lúc tìm vùng** | **không** — chỉ ở gọi tên | thử nhánh P2 | chưa ai đo → **tuỳ chọn** (tốn tiền GPT) | N1 mặc định; N1c tuỳ chọn |
| **Alias / tên mơ hồ** | alias **đủ cho Phase 1**; "gouge" → alias đa lớp có trọng số hoặc người chọn | alias **không đủ**; mơ hồ → `needs_visual_classification`, điểm sát → uncertain; tách độ đo định vị / tên | **GPT** — "gouge" 17 / 10 ủng hộ | bốn trạng thái quy tên |
| **Qwen** | "Qwen tự tìm không ưu tiên" | không tối ưu thêm, nhưng **báo baseline đã khoá** vì slide 3 yêu cầu so Qwen | **GPT** — đúng đề bài; thực ra không mâu thuẫn | N0 Qwen A11_vote2 một lần |
| **Bóng râm** | ảnh mẫu âm · lớp nhiễu **hoặc** hard negative · FP riêng · **đưa vào hiệu chỉnh bản đồ** | **không lớp shadow**, chỉ hard negative · 3 trạng thái (thêm **ignore**) · **đếm TP bị lọc nhầm** · không dùng ảnh bóng chưa rà toàn ảnh làm ảnh âm | **GPT** chi tiết hơn; giữ ý hiệu chỉnh bản đồ của Grok | §2 / §3.1 D4 / §4 |
| **Cổng giờ công M0** | nửa nháp / nửa tay, **xen kẽ**; quyết P / R / F1 gộp + giờ công | **15 cặp ghép ngẫu nhiên** · kiểm toàn ảnh cả hai chế độ · chính = **phút / ảnh hoàn tất** · bỏ sót = cổng an toàn · INCONCLUSIVE | **GPT** — chống học dần và tin nháp tốt hơn | §4 B theo GPT |
| **Số anchors** | 5–15 / lớp, tối thiểu 3 | đường học 1 / 3 / 5 / 10 / tất cả | **GPT** — đo thay vì đoán; rẻ | đường K trong EXP-052 |
| **Class Card** | ít trường (ví dụ biên, severity, version, approved_by); "không cần OWL nặng" | hợp đồng dữ liệu ~20 trường + `sensor_modality` / `observable_evidence` | Grok **gọn**, GPT **đủ cho khách khác** | trường GPT nhưng **tuỳ chọn** |

### 5.3 Ý chỉ một bên nêu
| Chỉ Grok | Chỉ GPT |
|---|---|
| thiếu chuẩn hoá crop / SAM (6× box) khi so mask giữa nguồn | **OBB khớp mask vẫn có thể sai lỗi thật** → kiểm riêng OBB + CVAT |
| đưa bóng vào hiệu chỉnh bản đồ bất thường | **chuẩn box DEC-001 lấy từ Hydro → cần khách xác nhận trên ảnh LineVue** |
| GPU 8 GB + một người khả thi nếu không chạy song song nhiều EXP | chuyên gia / khách xác nhận rubric lớp + mẫu bất đồng |
| F1 IoU 0,3 thấp là bình thường (box ~22 px) → báo "tâm trong vết" | top 3–5 gây cảm giác ảnh đã kiểm đủ (automation bias) |
| RF-DETR 1 lớp hoặc 4–5 lớp chính | Stage 2 không tự động promote |
| audit thêm ảnh lành, mục tiêu > 12 | rò theo video / cáp / đơn vị vật lý, không chỉ theo ảnh |
| | "Type, anchors, prompts" chưa được James xác nhận · steam leak không thấy trong RGB · 8 nhóm nghiệm thu khoá trước |

### 5.4 Đánh giá (ý Claude — V3)
- **GPT mạnh hơn về phương pháp:** chỉ ra chỗ Grok nói hơi quá ("GT3 độc lập duy nhất") và thêm rủi ro Grok bỏ sót (OBB, chuẩn box Hydro, automation bias).
- **Grok thực tế hơn cho một người:** theo hết GPT thì công Andy tăng đáng kể (rà 24 ảnh mọi lớp · D5 · 15 cặp ghép · audit mù).
- → FID-018 v0.3 lấy **thiết kế GPT**, giữ **mức vừa sức kiểu Grok**: D5 và N1c tuỳ chọn, không chặn EXP-053.

## 6. Đồng thuận (≥ 2 nguồn cùng ý)
| # | Ý | Pilot | Grok | GPT | Trong FID-018 |
|---|---|---|---|---|---|
| A1 | Cổng sản phẩm = **công người + chất lượng nhãn cuối**, không phải F1 / gold_dev | P13 | G13 | T12 / T23 | §1 / §4 (QĐ 117) |
| A2 | Tìm vùng bằng **câu mở**, không hỏi từng lớp | — | G3 | T4 | §3.2 N1 |
| A3 | "shadows are NOT defects" chưa đủ — cần lớp nhiễu / ảnh mẫu âm / đo FP trên bóng | — | G4 / G7 | T5 / T11 | §2 `non_defect` · §4 |
| A4 | Alias chỉ cho tên một nghĩa; **tên mơ hồ không gán cứng** | — | G5 | T6 | §2 bốn trạng thái |
| A5 | Anchors chỉ từ `train_fit`; **rò cùng video là rủi ro cao** | — | G6 | T9 | §2 · §3.1 D5 · §6 |
| A6 | Logistic nhẹ trên embedding chạy song song kNN | — | G6 | T7 | EXP-052 nhánh C (đã có) |
| A7 | 30 ảnh M0 / 24 ảnh GT3 chỉ là **tín hiệu sớm**; "≥ 50 % mask" không làm cổng cứng | P6 | G8 / G10 | T14 / T15 | §4 |
| A8 | Sửa GT3 phải **không hiện nháp** + tách bản / truy vết | — | G9 | T16 | §3.1 luật độc lập |
| A9 | Thứ tự hợp lý; **nghiên cứu gọi tên / prompt không chặn Stage 1** | P12 | G11 | T18 / T20 | §2 Không làm · §3.3 |
| A10 | Kho "good" bẩn + 12 ảnh lành là rủi ro lớn | P8 | G12 | T21 | §6 · D5 |
| A11 | Thiếu ảnh bóng trong train → detector học bóng = lỗi → bóng làm hard negative | — | G12 | T11 | §3.3 · §6 |
| A12 | Mask SAM 3 chưa phải thước; cần kiểm độc lập | P11 | — | T22 / T23 | §4 (Andy đánh dấu) |

## 7. Đã đưa vào FID-018 (ý mới, theo nguồn)
| Nguồn | Ý | Đưa vào |
|---|---|---|
| GPT T1 | Class Card = hợp đồng dữ liệu: `customer_id` · `ontology_version` · tiêu chí có / không · `anchor_ids` + `anchor_source_split` · `box_policy` (= DEC-001) · `mask_policy` · `ignore_policy` / `uncertain_policy` | FID §2 (trường tuỳ chọn) |
| GPT T2 | `sensor_modality` + `observable_evidence` | FID §2 · §5 test "boiler" |
| GPT T3 | cách hiểu "Type, anchors, prompts" chưa được James xác nhận | FID §1 · câu hỏi James |
| GPT T10 | ba trạng thái vùng defect · nuisance · **ignore** | FID §2 `ignore_policy` |
| GPT T11 | lọc bóng phải đếm TP bị loại nhầm; không dùng ảnh bóng chưa rà toàn ảnh làm ảnh âm | FID §3.1 D4 · §4 |
| GPT T13 | 15 cặp ghép · kiểm toàn ảnh cả hai chế độ · INCONCLUSIVE | FID §4 B |
| GPT T17 | tập xác nhận theo đơn vị vật lý | FID §3.1 **D5** |
| GPT T19 | Qwen baseline khoá | FID §3.2 N0 |
| GPT T21 | chuẩn box Hydro cần khách xác nhận · automation bias | FID §6 |
| GPT T22 | kiểm riêng OBB + CVAT round-trip | FID §3.2 (kiểm) · §4 |
| Grok G1 | `boundary_examples` · `severity` · `status` + `approved_by` | FID v0.2 (đã ghi yaml v2.1) |
| Grok G9 | báo hai số hình học / lớp | FID §3.1 |
| Pilot P9 | nguồn N3 = GPT ∪ S4 + S5 | FID §3.2 N3 |
| (chưa đưa) | Grok: chuẩn hoá crop / SAM khi so mask · bóng vào hiệu chỉnh bản đồ · "tâm trong vết" (đã có — ghép tâm CA-051) | xét khi viết README EXP-053 |

## 8. Việc tiếp theo (thứ tự đề xuất)
| # | Việc | Ai | Công / tiền (V3) | Chặn gì |
|---|---|---|---|---|
| 1 | Duyệt **FID-018 v0.3** | Andy | đọc ~15 phút | mọi bước sau |
| 2 | Ghi trường Class Card mới vào yaml + khoá `ontology_version` | Claude | — | D1 / D2 |
| 3 | **D1 + D2** task CVAT không nháp (rà cả 24 ảnh GT3, sổ thay đổi) → đóng băng GT3 v1.2 | Andy | ~30–35 phút | EXP-053 |
| 4 | README **EXP-053** theo §4 FID v0.3 (N0 / N1 / N2 / N3, ± N1c) → Andy duyệt → chạy | Claude → Andy | ~0,3 USD / nhánh GPT · < 1 giờ GPU | ô 5 tín hiệu sớm |
| 5 | Lô **M0** 30 ảnh = 15 cặp ghép | Andy | ~1–2 giờ | ô 5 xác nhận |
| song song | EXP-052 (thêm đường K) · D5 · câu hỏi James (type / anchors / prompts · chuẩn box · rubric lớp) | — | — | không chặn |

## 9. Giới hạn của báo cáo này
- Ba AI chỉ đọc CONS-041 §1 (không đọc repo) → nhận xét đúng tới mức §1 đúng. Ý về cỡ mẫu, thứ tự, rủi ro là **ý kiến (V3)**.
- §2–§4 là **tóm lại nguyên văn** (giữ ý, rút câu) — khi cần chính xác từng chữ, đọc tệp nguyên văn ở §1.
- Nguồn ngoài GPT nêu là công trình có thật nhưng **chưa mở trong phiên (V2)** — tham khảo thiết kế, không phải tiêu chuẩn bắt buộc.
- Pilot chưa trả lời đúng bộ câu v0.2 — nếu Andy gửi lại, bổ sung CONS-041 §2d và cập nhật báo cáo này.

## 10. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-24 | Andy #1703: §4e GPT gửi lại (CONDITIONAL APPROVAL, 4 P0 + 3 P1) → FID-018 v0.9 |
| v0.4 | 2026-10-24 | Andy #1702: §4d Grok gửi lại (đủ để APPROVED; luật báo cáo) + dò lại từng ý Grok r1 → 3 sót Y1–Y3 → FID-018 v0.8 |
| v0.3 | 2026-10-24 | Andy #1701: §4b Pilot gửi lại (đúng FID-018, duyệt để thực hiện, ô 5 thêm recall) · §4c cross-check 18 chỗ sót → FID-018 v0.7 |
| v0.2 | 2026-10-24 | Andy #1689 "gpt tư vấn rất nhiều vấn đề sao tổng hợp vài từ?" + #1691 "đưa vào báo cáo": thêm §2 **GPT nói gì đầy đủ** (11 mục) · §3 **Grok đầy đủ** (Q1–Q9 + kết luận) · §4 Pilot · §5 **so GPT với Grok** (9 điểm khác · ý riêng mỗi bên · đánh giá) · §7 thêm dòng ý Grok chưa đưa vào FID |
| v0.1 | 2026-10-24 | Bản đầu (Andy #1688): đồng thuận 12 ý · 6 điểm khác + cách chốt · 12 ý mới · việc tiếp |
