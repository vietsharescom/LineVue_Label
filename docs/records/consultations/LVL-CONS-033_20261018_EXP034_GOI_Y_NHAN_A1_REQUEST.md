# LVL-CONS-033 — Kế hoạch thí nghiệm A1: gợi ý nhãn lớp bằng ảnh mẫu trên vùng lỗi oracle (DINOv2-small, lưới 15 cấu hình × K, coverage–accuracy) — xin phản biện kế hoạch
ID: LVL-CONS-033 | Version: v0.4 | Status: DRAFT | Date: 2026-10-18
Liên quan: [LVL-EXP-034](../../../experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/README.md) v0.1 DRAFT (kế hoạch được hỏi) · [LVL-FID-015](../../features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v1.0 APPROVED (thiết kế — không hỏi lại) · [LVL-CONS-031](LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md) v0.7 (2 vòng tư vấn thiết kế FID-015) · `src/lvl/anchors.py` (hàm đã code)
Nguồn được hỏi: (Andy gửi) Pilot · Grok · GPT — nguyên văn lưu ở `LVL-CONS-033/` (không sửa)

<!-- Andy #878 "và cho agent viết tôi consutation request experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/README.md".
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ — không tên tệp, không mã nội bộ; chỉ số tổng hợp; không ảnh).
     Dữ liệu nêu trong §1: Hydro = CableInspect-AD (công khai, CC BY-NC-SA 4.0 — không thương mại) → chỉ nghiên cứu nội bộ, chứng minh cách làm.
     Phạm vi: chỉ hỏi cách EXP-034 / đợt A1 thực hiện FID-015 v1.0; KHÔNG hỏi lại các điểm thiết kế đã chốt ở CONS-031 §2a–§2g
     (prototype / kNN / nhiều prototype, E-early, 3 trạng thái, K, licence Hydro…). Gửi kèm (tuỳ chọn): README EXP-034 Word. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi muốn gì từ bạn (3 sản phẩm)
Thiết kế tổng thể (§1.3) **đã được chính các bạn (3 AI tư vấn) phản biện 2 vòng và chủ dự án đã duyệt** — vòng này **không** xét lại thiết kế, chỉ xét **kế hoạch thí nghiệm đầu tiên ("đợt A1")** ở §1.4.
1. **Phản biện kế hoạch A1** (§1.4, §1.5): chỗ nào **sai / thiếu / thừa / rủi ro**, sửa thế nào — nhất là cách chọn cấu hình, thống kê, và kiểm tra trước khi chạy GPU.
2. **Trả lời các câu ở §1.6**, mỗi câu có **nguồn kiểm được** (tên bài / repo / tài liệu, năm, link) và **mức chắc chắn**; ghi rõ chỗ nào là ý kiến.
3. **Khuyến nghị cuối** (1 đoạn): **chạy như kế hoạch**, hay **phải sửa gì trước** (theo thứ tự ưu tiên).
Không cần code. Không đề xuất đổi thiết kế đã duyệt (§1.3), đổi encoder, hay dùng tập đánh giá cuối (Gold) để chọn tham số.

### 1.1 Bài toán
Hệ thống **gán nhãn bán tự động** cho ảnh kiểm tra **cáp điện công nghiệp**. Hệ thống đã có phần **"lỗi ở đâu"** (mô hình ngôn ngữ–thị giác chỉ vị trí → mô hình phân vùng vẽ mask). Việc mới: **"lỗi loại gì"** — sau khi đã có **vùng lỗi**, so vùng đó với **vài ảnh mẫu (anchors)** của từng lớp lỗi → gợi ý **top-3 lớp**; **người duyệt quyết định** (máy chỉ gợi ý).
Vòng này thử trên **dataset công khai về cáp, 7 lớp lỗi** (giấy phép không thương mại → chỉ nghiên cứu nội bộ, để chứng minh cách làm) trước khi áp cho khách thật — khách **chưa có tên lớp** (lớp sẽ do người đặt sau). Phần cứng: 1 GPU 6 GB.

**Thuật ngữ:**
| Từ | Nghĩa |
|---|---|
| **Lỗi vật lý** | một vết lỗi thật trên cáp; vì ảnh lấy từ video nên **một lỗi vật lý xuất hiện ở nhiều khung** |
| **Anchor** (ảnh mẫu) | một vùng lỗi điển hình của một lớp (ảnh + mask hoặc box) |
| **Prototype** | vector đại diện lớp = trung bình (rồi chuẩn hoá) embedding các anchors của lớp |
| **A-anchor / A-dev** | hai phần của tập TRAIN: A-anchor = **nguồn duy nhất** của anchors; A-dev = tập **chọn cấu hình + ngưỡng** (không làm anchors) |
| **Vùng oracle** | vùng lỗi lấy từ **nhãn chuyên gia** (mask hoặc box) thay vì từ máy — để đo **riêng** việc phân lớp, loại sai do định vị / vẽ mask |
| **s1 / gap** | điểm cosine của lớp top-1 / chênh điểm top-1 − top-2 |
| **Coverage–accuracy** | khi đổi ngưỡng: **coverage** = tỉ lệ vùng được gợi ý chắc (trạng thái `suggest`), **accuracy** = độ đúng top-1 trên phần đó |
| **Top-1 macro** | độ đúng top-1 tính riêng từng lớp rồi lấy trung bình 7 lớp (không để lớp đông lấn át) |

### 1.2 Hiện trạng (số đã đo / đếm)
- **TRAIN:** 3.296 khung · **2.452 lỗi** (box) · **644 có mask** chuyên gia · 7 lớp. Theo lớp (lỗi / có mask / số lỗi vật lý): bent strand 108 / 30 / 11 · broken strand 381 / 116 / 21 · crushed 265 / 70 / 21 · deposit 398 / 111 / 27 · long scratch 292 / 89 / 16 · spaced strand 830 / 179 / 57 · welded strand 178 / 49 / 11.
- **Gold** (tập chấm đóng băng, người gán, **không** dùng trong A1): 289 khung / 494 lỗi; khoảng 1 / 5 lỗi có mask (105 / 494).
- **Lớp mỏng:** bent và welded chỉ **11 lỗi vật lý** mỗi lớp → chia 80 / 20 thì A-dev chỉ còn **~2 lỗi vật lý** / lớp.
- **Encoder:** DINOv2-small mạnh nhất trong các encoder đã đo **cho phát hiện bất thường cấp ảnh** trên dữ liệu khách (AUROC trong lượt chụp: DINOv2-small patch kNN 0,845 · PatchCore 0,778 · AnomalyCLIP zero-shot 0,757 · encoder thị giác Qwen3-VL + kNN 0,612–0,721). **Độ đúng phân lớp chưa đo** — A1 là lần đo đầu tiên.
- **Đã code (chạy CPU, có test):** cắt khung giữ tỉ lệ + đệm xám; tô xám nền ngoài mask; xác định patch thuộc mask (mask phủ ≥ 50 % diện tích patch) + gộp patch, < 3 patch → dùng embedding dự phòng; chia A-anchor / A-dev theo lỗi vật lý + chuyển lỗi do ảnh gần trùng; rút K anchors (mỗi anchor một lỗi vật lý khác nhau); prototype / kNN / nhiều prototype (k-means trong lớp); 3 trạng thái; bảng coverage–accuracy; mã phiên bản bộ anchors. **Chưa code:** script chạy encoder + chấm điểm (viết sau khi kế hoạch được duyệt).

### 1.3 Thiết kế đã duyệt (chỉ để hiểu ngữ cảnh — KHÔNG phản biện lại)
- **3 nguồn sai đo tách riêng:** (1) định vị sai chỗ · (2) vẽ mask sai · (3) **phân lớp sai dù vùng đúng**. A1 chỉ đo **(3)** (vùng oracle).
- **5 embedding vùng** (encoder DINOv2-small): **E-crop0 / E-crop25 / E-crop50** = cắt khung bao + lề 0 / 0,25 / 0,5 × cạnh box, lấy **token CLS** · **E-mask** = lề 0,25, trung bình patch token thuộc mask · **E-early** = lề 0,25, **tô xám mọi pixel ngoài mask trước khi vào encoder**, rồi trung bình patch thuộc mask. E-mask / E-early có **< 3 patch** thuộc mask → dùng **E-crop25** cho vùng đó, **vẫn tính vào chỉ số chính**, gắn cờ "ít patch", báo riêng nhóm này.
- **3 cách so lớp:** **S-proto** (cosine tới prototype) · **S-knn** (cosine lớn nhất tới từng anchor) · **S-multi** (k-means trong lớp thành 2–4 cụm, ≥ 2 anchors / cụm, chỉ lớp có ≥ 8 lỗi vật lý trong bộ anchors; không đủ → "không áp dụng").
- **Trạng thái:** `suggest` (s1 ≥ τ và gap ≥ δ) · `uncertain_known` (s1 ≥ τ, gap < δ — mơ hồ giữa lớp đã biết) · `possible_new_class` (s1 < τ — cờ rà soát: có thể lớp mới, dạng khác của lớp đã biết, hoặc vùng kém). **Không hiện cosine** cho người duyệt (hiện top-3 + ảnh 3 anchors gần nhất).
- **K anchors / lớp ∈ {1, 3, 5, tất cả}:** K nhỏ rút mỗi anchor từ một lỗi vật lý khác nhau, 5 lần rút; "tất cả" = mọi khung của mọi lỗi trong A-anchor.
- **Vai trò dữ liệu:** A-anchor **80 %** / A-dev **20 %** **lỗi vật lý** mỗi lớp; mọi khung của một lỗi ở một phía; cặp khung **gần trùng (dHash ≤ 2 bit)** vắt hai phía → chuyển cả lỗi phía A-dev sang A-anchor, lặp tới hết. Lớp có < 5 lỗi vật lý ở A-dev → ghi "chưa đủ kết luận".
- **Lưới đúng 15 cấu hình** (5 embedding × 3 cách so), báo **mọi** cấu hình; số trên A-dev là "kết quả chọn lựa", không phải ước lượng độc lập. **Gold chấm một lần** sau khi khoá mọi tham số (đợt sau, không thuộc A1).

### 1.4 Kế hoạch A1 (phần cần phản biện)
1. **Chia dữ liệu:** theo lỗi vật lý trong từng lớp, 80 / 20, seed cố định; chuyển lỗi do dHash (tính trên ảnh gốc), ghi sổ từng lần; báo số lỗi vật lý / khung / video mỗi phía mỗi lớp; kiểm anchors ∩ A-dev = ∅. Gold không đọc.
2. **Encoder:** DINOv2-small, chuẩn hoá ImageNet, **đầu vào 448 × 448** (patch 14 px → lưới **32 × 32** patch), **fp16**; ghi revision + sha256.
3. **Ảnh vào:** mỗi vùng cắt khung giữ tỉ lệ + **đệm xám thành hình vuông** → đổi cỡ về 448. Lỗi **có mask** → mask chuyên gia; lỗi **chỉ có box** (đa số: 1.808 / 2.452) → **box dùng làm mask**. Hai nhóm báo **tách bảng**: **Q-oracle-mask** / **Q-oracle-box**.
4. **Tiết kiệm GPU:** E-mask dùng **chung một lượt encoder** với E-crop25 (cùng ảnh lề 0,25: CLS → E-crop25, patch trong mask → E-mask); E-early thêm 1 lượt. Lưu embedding một lần, mọi cấu hình so lớp tính lại trên CPU.
5. **Truy vấn:** mọi lỗi A-dev (mỗi khung một vùng); lưu top-3 + s1 + gap.
6. **Lưới:** 15 cấu hình × K ∈ {1, 3, 5, tất cả}; K nhỏ 5 lần rút (báo trung bình + độ lệch chuẩn); lớp thiếu lỗi → "không áp dụng".
7. **Chọn cấu hình:** ở **K = tất cả**, theo **top-1 macro trên A-dev**, KTC 95 % bootstrap **theo lỗi vật lý**; hoà → chọn cách đơn giản hơn (S-proto < S-knn < S-multi; E-crop < E-mask < E-early; lề nhỏ trước). Rồi vẽ đường cong K cho cấu hình đã chọn (và báo mọi cấu hình ở mọi K).
8. **Coverage–accuracy** (cấu hình đã chọn): quét **τ = phân vị 0, 5, …, 50 của s1** × **δ ∈ {0; 0,01; 0,02; 0,05; 0,1}** → bảng + hình; **chủ dự án (không chuyên ML) chọn điểm làm việc** trên A-dev, không trên Gold. Coverage tính = tỉ lệ `suggest`.
9. **Chỉ số báo:** top-1 macro (chính) + top-3, KTC bootstrap theo lỗi vật lý, ma trận nhầm, recall từng lớp, balanced accuracy, theo lượt / video, nhóm "ít patch" riêng. **Mốc so:** đoán lớp đông nhất (spaced strand), ngẫu nhiên theo tỉ lệ lớp — so mô tả (KTC chênh không chứa 0), **không cổng cứng**.
10. **Tiêu chí:** **C0 hợp lệ** (bắt buộc: không lỗi vật lý nào ở hai phía; 0 cặp gần trùng vắt hai phía; anchors ∩ A-dev = ∅; đủ 15 cấu hình × K; sha256 embedding + phiên bản bộ anchors; VRAM ≤ 6 GB) · **C1** chọn cấu hình (top-1 macro A-dev, K = tất cả) · **C2** đường cong K (mô tả) · **C3** coverage–accuracy (mô tả).
11. **Ước GPU (chưa đo, sẽ xác nhận bằng thử khô 20 vùng):** ~4 lượt encoder × 2.452 vùng ≈ 10.000 lượt DINOv2-small 448 px → **vài chục phút**; ghi dần theo vùng, chạy tiếp được nếu ngắt.

### 1.5 Lo ngại của chính chúng tôi (để bạn phản biện)
- **A-dev lớp mỏng quá nhỏ:** bent / welded ~2 lỗi vật lý ở A-dev → top-1 macro (trung bình 7 lớp) bị 2 lớp này kéo dao động mạnh; chọn cấu hình gần như dựa vào 5 lớp còn lại.
- **Chọn ở K = tất cả nhưng báo mọi K:** cấu hình tốt nhất ở K = tất cả có thể không tốt nhất ở K = 3–5 (khách thật sẽ chỉ có 5–10 anchors / lớp).
- **Dùng chung lượt encoder** cho E-crop25 và E-mask: E-mask thừa hưởng ảnh có lề 0,25 — có làm so sánh E-mask vs E-early bị lệch (E-early lại thấy ảnh đã tô xám)?
- **448 px vs vết dài mảnh:** cắt vuông + đệm xám một vết dài → vết chỉ chiếm vài patch 14 px; có nên tăng độ phân giải hay cắt thành nhiều ô?
- **Quy tắc "patch thuộc mask khi phủ ≥ 50 %":** với vết mảnh có thể còn rất ít patch → nhiều vùng rơi vào dự phòng E-crop25, xoá khác biệt giữa E-mask / E-early và E-crop.
- **Quá khớp khi chọn tốt nhất trong 15 cấu hình** trên A-dev nhỏ (một lần chia, một seed) — chênh giữa các cấu hình có thể chỉ là nhiễu.
- **Trình bày coverage–accuracy cho người không chuyên** để chọn τ / δ: bảng 11 × 5 = 55 điểm có dễ hiểu không; nên chọn theo quy tắc nào (vd "accuracy ≥ X với coverage lớn nhất")?
- **Vùng chỉ có box** (đa số lỗi) chứa nhiều nền; "box làm mask" khiến E-mask / E-early gần với E-crop0.
- **Đơn vị tính:** độ đúng tính trên từng khung (vùng) nhưng KTC bootstrap theo lỗi vật lý — lỗi vật lý có nhiều khung sẽ có trọng số lớn hơn.

### 1.6 Câu hỏi (trả lời từng câu, dẫn nguồn)
1. **Độ phân giải + cách cắt cho vết mảnh với DINOv2 (patch 14):** 448 × 448 cắt vuông đệm xám có hợp lý không? Nên tăng (vd 518 / 672), giữ tỉ lệ không vuông (DINOv2 nhận ảnh chữ nhật bội số 14), hay cắt nhiều ô dọc vết? Có bằng chứng về ảnh hưởng độ phân giải đầu vào tới đặc trưng DINOv2 cho vật thể nhỏ / mảnh?
2. **CLS vs trung bình patch cho crop:** thiết kế chỉ khoá E-crop = CLS. Với crop vùng lỗi nhỏ, CLS có kém trung bình patch (hoặc CLS ‖ trung bình patch như cách DINOv2 làm cho linear probe) không? Có nên ghi thêm trung bình patch **chỉ để báo** (ngoài lưới chọn) hay đó là "thêm cấu hình lén"?
3. **Ngưỡng patch thuộc mask (≥ 50 %) + ngưỡng dự phòng (< 3 patch):** có cách chuẩn hơn (gộp có trọng số theo diện tích phủ, mask mềm, hạ mask về lưới patch bằng nội suy) không? Nên báo trước tỉ lệ vùng rơi vào dự phòng thế nào để không đánh giá sai E-mask / E-early?
4. **Giao thức chọn với tập dev nhỏ, có cụm:** chọn 1 trong 15 cấu hình trên một lần chia 80 / 20 có đủ không, hay nên **chia lặp nhiều lần** (repeated grouped split / nested CV theo lỗi vật lý)? Nếu lặp: bao nhiêu lần / seed, và anchors có đổi theo mỗi lần chia không?
5. **Chọn ở K = tất cả hay theo từng K:** nên chọn một cấu hình chung, chọn riêng cho K nhỏ (gần thực tế khách 5–10 anchors / lớp), hay chọn theo trung bình qua các K?
6. **So sánh thống kê giữa các cấu hình:** bootstrap theo lỗi vật lý (cluster bootstrap) có đúng không khi một lỗi có nhiều khung? Có nên **bootstrap ghép cặp** (cùng mẫu cho mọi cấu hình) + hiệu chỉnh **so sánh nhiều lần** (15 cấu hình), hay quy tắc "trong KTC của cấu hình tốt nhất → chọn cái đơn giản nhất" (kiểu one-standard-error) là đủ? Độ đúng nên tính theo khung hay theo lỗi vật lý (gộp khung)?
7. **Lớp mỏng (~2 lỗi vật lý ở A-dev):** có nên loại 2 lớp này khỏi tiêu chí chọn (chọn theo macro 5 lớp, vẫn báo 7 lớp), dùng leave-one-defect-out cho riêng chúng, hay giữ macro 7 lớp?
8. **Quét τ / δ và chọn điểm làm việc:** τ theo phân vị s1 (0–50) và δ ∈ {0; 0,01; 0,02; 0,05; 0,1} có hợp lý không (δ cố định vs theo phân vị gap)? Coverage chỉ tính `suggest` — có nên báo thêm "top-3 đúng trong `uncertain_known`"? Cách chuẩn để chọn điểm làm việc (selective classification / risk–coverage, accuracy mục tiêu) và trình bày cho người không chuyên?
9. **Q-oracle-box trong chọn cấu hình:** chọn chỉ trên Q-oracle-mask (vùng sạch, 644 lỗi), chỉ trên Q-oracle-box (giống thực tế hơn khi chỉ có box), trên cả hai (báo tách), hay chọn trên mask và chỉ **báo** box?
10. **Thử khô trước khi chạy GPU đầy đủ:** ngoài đo thời gian / VRAM trên 20 vùng, nên kiểm gì (vd cùng ảnh → cùng embedding giữa fp16 / fp32, toạ độ mask khớp lưới patch sau đệm, tỉ lệ vùng dự phòng mỗi lớp, phân bố s1, kiểm "đúng ngẫu nhiên" bằng cách xáo nhãn anchors)?

### 1.7 Cách trả lời mong muốn
- Mỗi câu §1.6: **trả lời ngắn → lý do → nguồn (tên bài / năm / link) → mức chắc chắn (cao / trung bình / thấp)**.
- Phản biện §1.4 / §1.5: bảng **"điểm · đánh giá (đúng / sai / thiếu / thừa) · sửa"**.
- Kết thúc bằng **khuyến nghị cuối** (§1.0 mục 3): chạy như kế hoạch, hay sửa gì trước (thứ tự ưu tiên).

## 2. Bảng đối chiếu
(điền sau khi có trả lời Pilot · Grok · GPT — nguyên văn lưu `LVL-CONS-033/`)

### 2a. Pilot (Andy #898 — nguyên văn [pilot.md](LVL-CONS-033/pilot.md), sha256 `c295b0a22eae`)
**Nhận định chung (Claude): Pilot trả lời SAI CÂU HỎI.** Bài mở đầu bằng *"Nếu câu hỏi là: Phản biện của AI trước đó mạnh đến đâu?"* — tức là **chấm điểm các phản biện CONS-032 (EXP-033 kiểm nhãn)** rồi nhận xét chúng "chưa đụng tới A1". **Không** có bảng phản biện §1.4 / §1.5, **không** trả lời từng câu Q1–Q10 §1.6, **không** có nguồn, **không** có khuyến nghị cuối theo §1.0 mục 3. Có lẽ Pilot nhận cả trả lời CONS-032 lẫn câu hỏi CONS-033 trong cùng cuộc chat (V3 — đoán, Andy xác nhận).
**4 "rủi ro A1 chưa ai nói" của Pilot = 4 lo ngại chính chúng ta đã viết trong §1.5** (chọn 1 / 15 cấu hình trên A-dev nhỏ · K = tất cả vs K thực tế · box làm mask làm E-mask ≈ E-crop · patch thưa / fallback < 3 patch) → **không có thông tin mới**, chỉ xác nhận mức ưu tiên.

| # | Ý Pilot | Đối chiếu V0 | Claude đề xuất |
|---|---|---|---|
| P1 | Rủi ro số 1: chọn best trong 15 cấu hình trên A-dev nhỏ (bent / welded ~2 lỗi vật lý) → thắng do nhiễu | = §1.5 lo ngại 1 + 6, Q4 / Q6 / Q7 — Pilot **không** trả lời cách sửa (chia lặp, one-SE, bootstrap ghép cặp, macro 5 lớp) | xác nhận ưu tiên; chờ Grok / GPT trả lời Q4 / Q6 / Q7 |
| P2 | K = tất cả ≠ khách 5–10 anchors → lựa chọn không phản ánh triển khai | = §1.5 lo ngại 2, Q5 — không đề xuất cách chọn | xác nhận; chờ Q5 |
| P3 | 1.808 / 2.452 = 74 % là box → E-mask gần thành crop, "E-mask tốt hơn E-crop" bị loãng | số đúng (V0 §1.2: 2.452 lỗi, 644 mask → 1.808 box = 73,7 %); = §1.5 lo ngại 8, Q9; README đã báo **tách** Q-oracle-mask / Q-oracle-box | xác nhận; chờ Q9 (chọn trên mask hay cả hai) |
| P4 | 448 / 14 = 32 → 1.024 patch; vết mảnh chỉ phủ 1–2 patch → fallback nhiều → E-mask / E-early mất ý nghĩa | số đúng; = §1.5 lo ngại 4–5, Q1 / Q3 | xác nhận |
| P5 | **Trước GPU: báo tỉ lệ fallback < 3 patch theo lớp × mask / box × embedding; ≥ 40–50 % → dừng** | README §2.2 chỉ có cờ `low_patch_count`, **chưa có ngưỡng dừng** | **nhận (ý mới duy nhất có số)** — tính được **trên CPU** từ mask + lưới 32 × 32 trước khi chạy encoder; ngưỡng dừng do Andy chốt (40–50 % là ý kiến Pilot, không nguồn) |
| P6 | Histogram số patch phủ (1, 2, 3, …) | gắn với P5 | nhận — cùng bước CPU với P5 |
| P7 | Xáo nhãn anchors → top-1 ≈ 1 / 7 ≈ 14 %; cao hơn → nghi rò | **đã có trong Q10 của chính request** | nhận (đưa vào thử khô) |
| P8 | So fp16 / fp32 cosine vài vùng | **đã có trong Q10** | nhận |
| P9 | Kiểm dHash ≤ 2 không vắt A-anchor / A-dev | **đã là tiêu chí C0** (§1.4 mục 10) | đã có |
| P10 | (về CONS-032) ảnh lặp quan trọng nhưng không phải ưu tiên hàng đầu; κ nhạy với tỉ lệ → báo thêm agreement % + ma trận nhầm | FID-014 v1.1 SC-3 đã ghi "κ phụ thuộc tỉ lệ — không dùng một mình"; tự mâu thuẫn với chính mục 1A của Pilot ("ưu tiên cao") | thuộc CONS-032, không đổi FID-014; ghi chú cho báo cáo SC-3: kèm agreement % + ma trận nhầm |

**Kết luận §2a (giữ nguyên):** dùng được **P5 + P6** (kiểm fallback / số patch trên CPU trước GPU, có ngưỡng dừng) và xác nhận P7 / P8 vào thử khô. Q1–Q10 **chưa được Pilot trả lời** → đề xuất Andy **gửi lại nguyên §1 cho Pilot trong một cuộc chat mới** (không kèm trả lời CONS-032), hoặc bỏ Pilot vòng này và dựa vào Grok / GPT.

### 2b. Grok (Andy #899 — nguyên văn [grok.md](LVL-CONS-033/grok.md), sha256 `f40188e183ef`)
**Nhận định chung (Claude):** đúng câu hỏi, đủ bảng phản biện + 10 câu + khuyến nghị cuối; ngắn, thực dụng. **Nguồn:** chỉ có tên chung (DINOv2 — Oquab et al. 2023, "nested CV / repeated grouped split", "selective classification / risk-coverage"), **không link**, không bài cụ thể cho số nào → V3. Ý "DINOv2 native 518" khớp hiểu biết của Claude về bài DINOv2 (pha cuối huấn luyện độ phân giải cao 518) — chưa tra lại. Câu Q10 phần lớn **lặp lại danh sách kiểm có sẵn trong câu hỏi**.

| # | Ý Grok | Đối chiếu V0 / V2 | Claude đề xuất |
|---|---|---|---|
| G1 | Q7: chọn theo **macro 5 lớp** (loại bent + welded), vẫn báo 7 lớp | **V2 (20 % × số lỗi vật lý §1.2):** A-dev ≈ bent 2 · broken 4 · crushed 4 · deposit 5 · long scratch 3 · spaced 11 · welded 2 → chỉ **2 / 7 lớp** đạt ngưỡng "≥ 5 lỗi vật lý" của chính thiết kế (§1.3); chuyển lỗi do dHash còn đẩy thêm về A-anchor → **5 lớp còn lại vẫn 3–4 lỗi** | nhận hướng nhưng **chưa đủ**: một lần chia quá mỏng cho mọi lớp → xem G3 |
| G2 | Q5: không chọn chỉ ở K = tất cả; chọn theo **trung bình top-1 macro trên K ∈ {3, 5, tất cả}** hoặc ưu tiên K nhỏ | = lo ngại §1.5 mục 2; khách thật 5–10 anchors / lớp | **nhận** — trung bình K ∈ {3, 5, tất cả} (K = 3 / 5 lấy trung bình 5 lần rút) |
| G3 | Q4: một lần chia 80 / 20 chấp nhận được; nếu lặp → 3–5 lần chia, anchors đổi theo lần chia, báo phân bố thứ hạng | với A-dev 2–5 lỗi / lớp (G1), một lần chia = thứ hạng cấu hình gần như ngẫu nhiên; chi phí lặp **thấp** vì embedding tính một lần, mọi cấu hình so lớp chạy lại trên CPU (§1.4 mục 4) | **Claude đề xuất mạnh hơn Grok:** **5 lần chia lặp theo lỗi vật lý** (seed khoá), anchors đổi theo lần chia, chọn theo trung bình + báo phân bố thứ hạng — gần như không tốn thêm GPU |
| G4 | Q6: cluster bootstrap theo lỗi vật lý + **bootstrap ghép cặp** + quy tắc one-SE ("trong KTC cái tốt nhất → chọn cái đơn giản hơn"); độ đúng theo khung, KTC theo lỗi | thiết kế đã có thứ tự "đơn giản hơn" + bootstrap theo lỗi | **nhận** ghép cặp + one-SE |
| G5 | Q9: chọn trên **cả hai** (mask + box), báo tách; chỉ mask = lạc quan | 1.808 / 2.452 = 74 % là box | **nhận** |
| G6 | Q8: δ cố định + τ phân vị hợp lý; báo thêm **top-3 đúng trong `uncertain_known`**; trình bày **đường cong** + 2–3 điểm ứng viên (vd "accuracy ≥ 0,6 với coverage lớn nhất") | ngưỡng 0,6 là ví dụ, không nguồn | **nhận** đường cong + điểm ứng viên + top-3 trong `uncertain_known`; Andy đặt mức accuracy mục tiêu |
| G7 | Q1 / Q3: giữ 448 + quy tắc ≥ 50 % / < 3 patch cho A1; **bắt buộc báo tỉ lệ fallback theo lớp × mask / box** (+ kích thước vết theo lớp); cao → thử 518 ở A2 | = Pilot P5 / P6 (Pilot thêm ngưỡng dừng 40–50 %) | **nhận** — kiểm trên CPU trước GPU; Andy chốt ngưỡng dừng |
| G8 | Q2: CLS giữ; trung bình patch chỉ **báo phụ**, không vào lưới | FID-015 khoá lưới 15 cấu hình | **không nhận lúc này** — thêm số phụ dễ thành "cấu hình lén" khi đọc kết quả; để A2 nếu E-crop yếu |
| G9 | Dùng chung lượt encoder E-crop25 / E-mask chấp nhận được; E-early lượt riêng → so sánh công bằng | = §1.4 mục 4 | xác nhận |
| G10 | Q10: fp16 ≈ fp32, mask khớp lưới sau đệm, tỉ lệ fallback, phân bố s1, xáo nhãn anchors → ngẫu nhiên | **đã liệt kê trong câu hỏi Q10** | nhận (đưa vào thử khô) |

**Kết luận §2b:** Grok cho 4 sửa (macro 5 lớp, chọn trung bình theo K, đường cong coverage–accuracy, báo fallback) — nhận cả 4, riêng mục 1 Claude đề xuất **thêm chia lặp 5 lần** (G3) vì số lỗi vật lý A-dev quá ít cho mọi lớp, không chỉ bent / welded.

### 2c. GPT (Andy #900 — Andy ghi "tư vấn 3 grok", tệp là `GPT.md`; nguyên văn [gpt.md](LVL-CONS-033/gpt.md), sha256 `ebb1d914ddf4`)
**Nhận định chung (Claude):** **kỹ nhất** trong 3 nguồn — đủ bảng phản biện, 10 câu, 4 điều kiện bổ sung, quyết định cuối có thứ tự P0 / P1; tách rõ "lỗi thiết kế" / "rủi ro" / "lựa chọn kỹ thuật", tự ghi chỗ nào không có nguồn. **Kiểm nguồn (V1, WebSearch 2026-10-18):** Krstajic et al., *Cross-validation pitfalls…*, J Cheminform 6:10 (2014) — có thật, đúng ý (biến thiên theo cách chia phải tính khi chọn / đánh giá model) · Traub et al., arXiv 2407.01032, NeurIPS 2024 (AUGRC, risk–coverage) — có thật, đúng ý · DINOv2 arXiv 2304.07193 + model card (CLS cho k-NN, CLS ‖ trung bình patch cho linear probe) — khớp hiểu biết Claude · **PyTorch issue #69512 — không tìm thấy** đúng số; có commit benchmark PyTorch ghi fp16 vs fp32 lệch khi so `allclose` → ý "tính cosine ở fp32" vẫn hợp lý, số issue chưa xác minh.

| # | Ý GPT | Đối chiếu | Claude đề xuất |
|---|---|---|---|
| T1 | **P0: chốt đơn vị chính** — độ đúng theo **khung** hay theo **lỗi vật lý**; không gọi chung "accuracy"; lỗi 50 khung nặng hơn lỗi 2 khung | Pilot / Grok bỏ qua; Grok nói "theo khung" | **nhận** — chỉ số chính = **cấp lỗi vật lý** (điểm lỗi = tỉ lệ khung đúng của lỗi đó → trung bình trong lớp → macro), phụ = cấp khung; không cần luật bỏ phiếu |
| T2 | **P0: khoá quy tắc chọn trước khi xem kết quả**; tách 3 loại kết quả: khám phá (15 × mọi K) / chọn cấu hình / xác nhận (chỉ Gold, sau khoá) | = FID-015 (Gold một lần) | nhận — ghi quy tắc chọn vào README v0.2 trước khi code chấm |
| T3 | Q7: **giữ macro 7 lớp** làm chỉ số định trước, **macro 5 lớp chỉ là phân tích phụ**; bent / welded báo từng lỗi; leave-one-defect-out chỉ đo độ nhạy | **ngược Grok** (chọn theo macro 5) | xem §2d — giải bằng chia lặp |
| T4 | Q4: một lần chia đủ để thử pipeline, **yếu để chọn**; ~5 phép chia nhóm lặp, anchors lấy từ A-anchor của chính lần chia, báo phân bố; chia lặp **không tạo thêm lỗi độc lập** | khớp G3 + đề xuất Claude | **nhận** |
| T5 | Q5: K = tất cả chỉ tham chiếu; chọn theo K triển khai (vd K = 5) hoặc quy tắc kết hợp các K **định trước** | Grok: trung bình {3, 5, tất cả} | xem §2d |
| T6 | Q6: bootstrap ghép cặp theo lỗi vật lý; báo KTC chênh so với cấu hình tham chiếu; **"tương đương" phải định nghĩa trước** — KTC chồng nhau không phải bằng chứng tương đương | Grok: one-SE đủ | nhận ghép cặp; định nghĩa "tương đương" = KTC 95 % của chênh (ghép cặp) chứa 0 |
| T7 | Q9: báo tách mask / box, **định trước nhóm mục tiêu chính**; nếu triển khai chủ yếu có box → box là chính | Grok: chọn trên cả hai | xem §2d — Stage 0 sinh **mask SAM 3** (FID-012), không phải box |
| T8 | Q8: không bắt người không chuyên chọn trong 55 ô → **3–5 điểm làm việc** (coverage thấp / vừa / cao) kèm số mẫu + số lỗi; top-3 trong `uncertain_known` báo riêng; **s1 là cosine, không phải xác suất** | = G6, rõ hơn | **nhận** |
| T9 | Q1 / Q3: giữ 448 + quy tắc 50 %; 518 / 672 = thí nghiệm phụ có phiên bản (672 → 2,25 × patch); không diễn giải E-mask / E-early ở mẫu đã fallback | = G7 / Pilot P5 | nhận |
| T10 | Q2: CLS giữ; trung bình patch chỉ phân tích phụ **công bố trước**, không thay cấu hình thắng | = G8 | không thêm ở A1 (như G8) |
| T11 | Q10: checklist 12 mục (tái lập, fp16 vs fp32 cả thứ hạng top-k, lưới 32 × 32, mask khớp sau đệm, fallback theo lớp, NaN / chuẩn hoá, hoà điểm, xáo nhãn, VRAM sau warm-up, chạy tiếp, hash, rò rỉ); **tính cosine ở fp32** sau embedding fp16 | rộng hơn Q10 | **nhận** làm checklist thử khô |
| T12 | §4.2: **K = tất cả** = mọi khung của mọi lỗi A-anchor → lỗi nhiều khung chi phối prototype / kNN; K nhỏ = 1 anchor / lỗi → hai chế độ khác cấu trúc, không so thẳng | **ý mới**, đúng (FID-015 §1.3) | nhận — báo số khung + số lỗi vật lý anchors riêng; ghi chú khi so K |
| T13 | §4.1: thứ tự chia → tìm gần trùng → chuyển cả nhóm → lặp tới hết; lớp không đạt mà không làm A-dev quá nhỏ → báo rõ | = §1.3 (đã code `anchors`) | xác nhận |
| T14 | §4.4: hai trục báo cáo — chất lượng phân lớp (top-1 / top-3 / nhầm / recall) và chất lượng chọn lọc (coverage, đúng trong `suggest`, số vùng sang người duyệt, số `possible_new_class`) | bổ sung trình bày | nhận |

### 2d. Tổng hợp 3 nguồn (Claude — chờ Andy duyệt)
**Thứ tự tin cậy:** GPT > Grok > Pilot (Pilot trả lời sai câu hỏi — §2a).
**Ba nguồn cùng ý (nhận):** rủi ro số 1 = chọn 1 / 15 cấu hình trên A-dev quá nhỏ · không chỉ chọn ở K = tất cả · báo tách Q-oracle-mask / Q-oracle-box · **báo tỉ lệ fallback < 3 patch theo lớp × mask / box trước khi diễn giải** (Pilot thêm ngưỡng dừng 40–50 %) · giữ 448, quy tắc 50 %, dùng chung lượt encoder · thử khô có xáo nhãn anchors + fp16 / fp32.
**Phát hiện của Claude (V2):** A-dev một lần chia 80 / 20 ≈ bent 2 · broken 4 · crushed 4 · deposit 5 · long scratch 3 · spaced 11 · welded 2 lỗi vật lý → chỉ 2 / 7 lớp đạt "≥ 5" → vấn đề là **mọi lớp**, không chỉ bent / welded.
**Đề xuất sửa README EXP-034 v0.1 → v0.2 (Claude):**
1. **Chia lặp 5 lần theo lỗi vật lý dạng 5-fold nhóm** (mỗi lớp, seed khoá; mỗi lần 80 / 20 như FID-015; chuyển gần trùng theo §1.3): mỗi lỗi vật lý vào A-dev **đúng một lần** → gộp dự đoán out-of-fold, A-dev hiệu dụng = **toàn bộ TRAIN** (bent / welded 11 lỗi thay vì 2). Embedding tính một lần → chi phí thêm chỉ là CPU. Giải bất đồng T3 vs G1: **giữ macro 7 lớp** (GPT) vì mỗi lớp giờ đủ ≥ 11 lỗi; macro 5 lớp báo phụ.
2. **Chỉ số chính = top-1 macro cấp lỗi vật lý** (T1), phụ = cấp khung.
3. **Chọn theo K:** trung bình top-1 macro trên K ∈ {3, 5, tất cả} (Grok G2 — đã định trước, có K gần khách 5–10), báo mọi K; ghi chú K = tất cả khác cấu trúc (T12).
4. **Mask / box:** chỉ số chọn = **trung bình** macro của Q-oracle-mask và Q-oracle-box (Grok G5) — vì Stage 0 thật đưa vào **mask SAM 3** (gần mask) nhưng mask máy có nhiễu (gần box); báo tách cả hai. (GPT T7 muốn chọn một nhóm chính — Andy có thể chọn.)
5. **So sánh + hoà:** bootstrap ghép cặp theo lỗi vật lý; "tương đương" = KTC 95 % chênh ghép cặp chứa 0 → chọn cấu hình đơn giản hơn theo thứ tự §1.4 mục 7.
6. **Trước GPU (CPU):** tỉ lệ fallback + histogram số patch theo lớp × mask / box (Pilot P5 / P6, Grok G7); **ngưỡng dừng do Andy chốt** (đề xuất 40 %).
7. **Thử khô GPU:** checklist T11 (cosine tính fp32).
8. **Coverage–accuracy:** đường cong + **3–5 điểm làm việc** có số mẫu / số lỗi; s1 không phải xác suất (T8); báo 2 trục (T14).
**Không nhận:** thêm trung bình patch (G8 / T10) · 518 / 672 trong A1 (để A2) · macro 5 lớp làm tiêu chí chọn (thay bằng chia lặp).

## 3. Kết luận + việc (chờ Andy)
- Sau tư vấn: Claude đối chiếu từng ý → đề xuất sửa README EXP-034 v0.2 → Andy duyệt rồi mới viết `exp034.py` + chạy GPU.

## 4. Không nhận — vì sao
(điền sau khi có trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.4 | 2026-10-18 | §2c GPT (Andy #900): 14 ý, nguồn V1 (Krstajic 2014, Traub 2024 đúng; PyTorch #69512 không tìm thấy); §2d tổng hợp 3 nguồn — 8 sửa đề xuất (chia lặp 5-fold theo lỗi vật lý, chỉ số cấp lỗi vật lý, chọn trung bình K, mask / box trung bình, ghép cặp, fallback CPU, checklist thử khô, 3–5 điểm làm việc) |
| v0.3 | 2026-10-18 | §2b Grok (Andy #899): đúng câu hỏi, 10 ý; nhận 4 sửa; V2: A-dev chỉ 2 / 7 lớp ≥ 5 lỗi vật lý → đề xuất chia lặp 5 lần |
| v0.2 | 2026-10-18 | §2a Pilot (Andy #898): trả lời sai câu hỏi (chấm phản biện CONS-032), không trả lời Q1–Q10, không nguồn; 4 rủi ro = lo ngại §1.5 đã có; ý mới: kiểm tỉ lệ fallback + histogram patch trên CPU có ngưỡng dừng |
| v0.1 | 2026-10-18 | Request — Andy #878; viết bởi agent theo README EXP-034 v0.1 + FID-015 v1.0; số V0 từ các tệp |
