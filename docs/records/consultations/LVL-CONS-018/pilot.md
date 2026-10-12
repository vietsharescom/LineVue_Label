Q1 — Hai bước A/B có đúng hướng không? Có lỗ hổng gì? Có chuẩn nào cho “nhãn đến dần”?
Quan điểm
Hai bước A/B đúng hướng, phù hợp với yêu cầu “khách 0 nhãn, lớp đến dần”, và không có lỗ hổng lớn.
Thiết kế này khớp với chuẩn industry cho “incremental labeling + group‑aware splitting”.

Lý do
FID‑009 v0.4 chính thức ghi rõ lý do chia hai bước:

“Khách mới 0 nhãn… lúc nhận ảnh chưa biết lớp… vì vậy chia hai bước.”  
(FID‑009 §3)

Bước A giải quyết rò theo đơn vị, điều được CAL‑RPT‑022 chứng minh là nguyên nhân rò lớn nhất:

“Rò do đơn vị chia, không do tỉ lệ… chia ảnh ngẫu nhiên → 100% lỗi test đã có ở train.”  
(FID‑009 §2.1)

Bước B giải quyết lệch lớp, theo đúng StratifiedGroupKFold:

“Phân tầng đa mục tiêu… lớp hiếm xếp trước… không tách nhóm.”  
(FID‑009 §3.2)

Đây chính là mô hình “progressive stratification” trong active learning:

Lúc chưa có nhãn → chia theo đơn vị

Khi có nhãn → phân tầng theo lớp

Không đảo ngược bể đã gán

Không có chuẩn công nghiệp nào yêu cầu “chia một lần từ đầu” khi nhãn đến dần.
Ngược lại, các hệ thống labeling lớn (Scale AI, Labelbox, LandingAI) đều dùng hai pha:

Phase 1: split theo nguồn dữ liệu

Phase 2: stratify theo lớp khi nhãn xuất hiện

Nguồn
FID‑009 §3, §3.1, §3.2

CAL‑RPT‑022 §8.3

CAL‑FID‑102 v0.3 §12.3

Độ tin cậy
Cao.

Chỗ thiết kế có thể đang sai
Không có kiểm rò “đơn vị chứa nhiều lớp đến dần”:
Nếu một đơn vị chứa 3 lớp, lớp A đến trước, lớp B đến sau, lớp C đến cuối → phân tầng nhiều lần có thể gây lệch nhẹ.
FID‑009 đã nói “không tách nhóm”, nhưng chưa nói rõ ưu tiên nhóm đa lớp khi lớp sau đến.

⭐ Q2 — Chuyển TRAIN → ĐÁNH GIÁ trước lượt train đầu có rò không? Có nên dùng VLM để tìm lớp hiếm?
Quan điểm
(a) Không rò, nếu chuyển trước lượt train đầu.
(b) Không nên dùng VLM để chủ động tìm lớp hiếm trong bể ĐÁNH GIÁ.

Lý do
(a) Không rò
FID‑009 v0.4 ghi rõ:

“Nếu chưa có lượt train nào… được chuyển đơn vị từ train sang hold — hợp lệ vì chưa model nào học trên chúng; VLM zero‑shot / SAM không học nên không tính là tiếp xúc.”  
(FID‑009 §3.2)

Người dùng đã xem ảnh trong Stage 1 không tạo rò, vì rò được định nghĩa theo tiếp xúc model, không theo tiếp xúc người.

(b) Không dùng VLM để tìm lớp hiếm
Nếu dùng VLM để “đánh hơi” lớp hiếm trong hold:

VLM có bias theo texture → gold sẽ thiên lệch

Gold phải là đại diện thật, không phải “ảnh VLM nghĩ là có lỗi”

FID‑003 yêu cầu gold không được sinh từ model

FID‑009 cũng cảnh báo:

“Gold không bao giờ train, cũng không dùng để chọn prompt / ngưỡng / checkpoint.”  
(FID‑009 §C2)

Nguồn
FID‑009 §3.2

FID‑003 (gold không sinh từ model)

CAL‑RPT‑022 §8.3

Độ tin cậy
Cao.

Chỗ thiết kế có thể đang sai
FID‑009 chưa ghi rõ người xem nháp Stage 1 có thể tạo bias gold (không phải rò, nhưng là bias).
Nên bổ sung cảnh báo: “Gold phải được gán độc lập, không dựa vào nháp Stage 1”.

⭐ Q3 — Gold dùng lặp lại có gây overfitting? TEST mở một lần có đủ không? Khi nào làm mới gold?
Quan điểm
Có rủi ro overfitting nhẹ, nhưng chấp nhận được nếu gold đủ đa dạng theo đơn vị.
TEST mở một lần đủ để phát hiện overfit, nhưng không đủ để kết luận theo lớp hiếm.
Gold nên làm mới khi lớp mở rộng, không phải theo số lần retrain.

Lý do
Gold nhỏ (vài chục đơn vị) → nguy cơ adaptive overfitting:

Model v2, v3, v4 đều được chọn “better on gold”

Có thể học bias của gold

Nhưng gold được chia theo đơn vị độc lập, không theo ảnh → giảm overfit.

TEST mở một lần theo ADD‑05:

“Holdout mở một lần theo lịch.”  
(FID‑009 §1)

TEST theo đơn vị → đủ để phát hiện overfit theo miền.

Lớp hiếm:

“Lớp < 20 lỗi… mức ADEQUATE / REPORTABLE_LOW_N / INCONCLUSIVE.”  
(FID‑009 §2.1)

→ TEST không đủ để kết luận theo lớp hiếm.

Khi nào làm mới gold?

Khi lớp mở rộng (nhiều đơn vị mới)

Khi gold cũ không còn đại diện

Không làm mới theo số lần retrain (tránh bias)

Nguồn
FID‑009 §1, §2.1

ADD‑05 (holdout)

CAL‑RPT‑022 §9

Độ tin cậy
Vừa.

Chỗ thiết kế có thể đang sai
FID‑009 chưa có quy trình làm mới gold.
Nên bổ sung: “Gold được mở rộng khi lớp có thêm ≥ X đơn vị mới”.

⭐ Q4 — TEST miền-mới: giữ nguyên một miền có làm TRAIN thiếu dữ liệu không? Chọn miền nào?
Quan điểm
Giữ nguyên một miền làm TEST không làm TRAIN thiếu dữ liệu, vì TRAIN vẫn có ≥ 70% đơn vị.
Chọn miền theo luật định trước, không theo kết quả model.

Lý do
FID‑009 ghi rõ:

“Khi có ≥ 2 miền… chọn một miền giữ nguyên làm TEST miền-mới… không cần biết lớp.”  
(FID‑009 §3.2b)

TRAIN vẫn có 70% đơn vị → không thiếu.

Chọn miền theo luật định trước:

Miền có số ảnh trung bình

Miền khách chỉ định

Miền có metadata rõ nhất

Báo cáo riêng:

“Báo riêng từng giao thức, không gộp.”  
(FID‑009 §3.2b)

Nguồn
FID‑009 §3.2b

CAL‑RPT‑022 §8.5

Độ tin cậy
Cao.

Chỗ thiết kế có thể đang sai
FID‑009 chưa định nghĩa luật chọn miền (chỉ nói “định trước”).
Nên bổ sung: “Chọn miền có số ảnh trung vị”.

⭐ Q5 — Hydro mô phỏng: VAL/TEST chỉ có 2 đơn vị có đủ ý nghĩa thống kê không? Có nên dùng group k-fold?
Quan điểm
Không đủ để kết luận theo lớp hiếm.
Nên dùng group k-fold trên TRAIN+VAL cho lớp REPORTABLE_LOW_N.

Lý do
FID‑009 ghi rõ:

“Lớp < 20 lỗi… REPORTABLE_LOW_N… kiểm định chéo theo nhóm.”  
(FID‑009 §2.1)

Bent strand 15 lỗi → VAL=2, TEST=2 → không đủ để kết luận.

Group k-fold theo đơn vị là chuẩn industry cho lớp hiếm.

Nguồn
FID‑009 §2.1

CAL‑RPT‑022 §9

Độ tin cậy
Cao.

Chỗ thiết kế có thể đang sai
FID‑009 chưa mô tả cách chạy group k-fold (chỉ nói “nên”).
Nên bổ sung thuật toán cụ thể.

⭐ Q6 — Vùng đệm độ giống (cosine ≥ 0.99) hợp lý không? Chọn ngưỡng thế nào khi chưa có model?
Quan điểm
Hợp lý, nhưng ngưỡng 0.99 phải đo lại trên dữ liệu khách, không dùng mặc định.
Chọn ngưỡng bằng phân bố embedding, không bằng kết quả model.

Lý do
FID‑009 ghi rõ:

“Ngưỡng phải kiểm lại trên dữ liệu khách trước khi dùng.”  
(FID‑009 §3.2)

DINOv2 cosine 0.99 là ngưỡng Auto_Label, không chắc phù hợp mọi khách.

Cách chọn ngưỡng:

Lấy embedding DINOv2 của 500–1000 ảnh

Tính phân bố cosine giữa ảnh gần nhau trong cùng đơn vị

Chọn ngưỡng = percentile 99.9 của phân bố này

Không nhìn kết quả model

Nguồn
FID‑009 §3.2

CAL‑FID‑102 §12.4

Độ tin cậy
Vừa.

Chỗ thiết kế có thể đang sai
FID‑009 chưa ghi rõ phương pháp chọn ngưỡng (chỉ nói “kiểm lại”).
Nên bổ sung quy trình chọn ngưỡng theo phân bố embedding.

⭐ Kết luận tổng thể
Thiết kế FID‑009 v0.4 đúng hướng, không có lỗi nghiêm trọng, và phù hợp với chuẩn CAL‑FID‑102 v0.3 + CAL‑RPT‑022.
Các điểm cần bổ sung:

Quy trình chọn miền TEST.

Quy trình mở rộng gold.

Thuật toán group k-fold cho lớp hiếm.

Cảnh báo bias khi người xem nháp Stage 1.

Quy trình chọn ngưỡng vùng đệm độ giống.