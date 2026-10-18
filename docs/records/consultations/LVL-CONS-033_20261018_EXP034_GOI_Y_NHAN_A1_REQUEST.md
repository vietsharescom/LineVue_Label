# LVL-CONS-033 — Kế hoạch thí nghiệm A1: gợi ý nhãn lớp bằng ảnh mẫu trên vùng lỗi oracle (DINOv2-small, lưới 15 cấu hình × K, coverage–accuracy) — xin phản biện kế hoạch
ID: LVL-CONS-033 | Version: v0.1 | Status: DRAFT | Date: 2026-10-18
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

## 3. Kết luận + việc (chờ Andy)
- Sau tư vấn: Claude đối chiếu từng ý → đề xuất sửa README EXP-034 v0.2 → Andy duyệt rồi mới viết `exp034.py` + chạy GPU.

## 4. Không nhận — vì sao
(điền sau khi có trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-18 | Request — Andy #878; viết bởi agent theo README EXP-034 v0.1 + FID-015 v1.0; số V0 từ các tệp |
