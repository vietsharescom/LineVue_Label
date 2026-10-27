Đánh giá kết quả hiện tại

Nếu tổng hợp tất cả kết quả gần nhất:

Plain Text
N3 (GPT + S4 + S5)
Recall ≈ 0.23
Precision ≈ 0.80
 
↓
 
RF-DETR R0-full
Recall ≈ 0.52
Precision ≈ 0.55
 
↓
 
RF-DETR R1-tile
Recall ≈ 0.45
Precision ≈ 0.48

thì kết luận lớn nhất là:

✅ Stage 2 (RF‑DETR) đã vượt Stage 0 (GPT/N3) rất rõ về Recall.

✅ Bài toán hiện nay không còn là "GPT hay Qwen".

✅ Nút thắt đã chuyển sang:

Plain Text
Data
Label quality
Class definition
Deployment workflow
Những gì đã được chứng minh
1. Proposal hiện tại không đủ

Tốt nhất của Stage 0:

Plain Text
Recall ≈ 0.23

nghĩa là:

Plain Text
58 / 254 defect
 

được phát hiện.

Khoảng:

Plain Text
196 defect

không bao giờ đi vào pipeline.

Đây vẫn là nút thắt lớn nhất của toàn hệ thống.

2. Naming không còn là nút thắt chính

Kết quả:

Plain Text
Anchor Bank
 
Top‑1 ≈ 0.48
Top‑3 ≈ 0.80–0.83

cho thấy:

Khi box đúng, việc gọi tên đã ở mức dùng được.

Nó không còn là thành phần yếu nhất nữa.

3. RF‑DETR học được thật

Điều rất quan trọng:

Plain Text
45 ảnh
266 box
 
↓
 
85 ảnh
470 box

làm:

Plain Text
Recall
 
0.08
↓
0.52

Điều này chứng minh:

Dữ liệu có tác động lớn hơn nhiều so với các tinh chỉnh prompt GPT hay Qwen.

Đánh giá từng thành phần
GPT
Điểm mạnh
Plain Text
Precision cao

Ví dụ:

Plain Text
P ≈ 0.80–1.00
Điểm yếu
Plain Text
Recall thấp

Chỉ:

Plain Text
~2 box / ảnh

trong khi:

Plain Text
~10.6 defect / ảnh
 
Khuyến nghị

✅ Thử:

Plain Text
GPT segmented cable

(4 đoạn cáp)

Đây vẫn là thí nghiệm GPT đáng làm nhất.

Qwen
Đã chứng minh
Plain Text
Detector
FAIL
 
Gate
FAIL
Còn mở
Plain Text
Ranking
Verifier

nhưng lợi ích nhỏ.

Khuyến nghị

❌ Không đầu tư thêm vào detector.

✅ Chỉ giữ:

Plain Text
ROI extraction
Verifier phụ

nếu cần.

S4 + S5
Tình trạng
Plain Text
S4 ≈ S5

và:

Plain Text
S3

đã bị loại.

Vấn đề

Heatmap cho:

Plain Text
mold
≈ 0.57–0.60
 
deposit
≈ 0.48–0.56

Nghĩa là:

Bản đồ gần như không phân biệt được mold/deposit với nền.

Khuyến nghị

✅ Ưu tiên:

Plain Text
B1 / B2
Clean Normal Bank
RF‑DETR
Hiện là ứng viên sáng giá nhất

Đặc biệt:

Plain Text
R0-full
Recall = 0.52
Precision = 0.55

trên GT3.

Điều đáng chú ý

GT3 bác bỏ giả thuyết:

Plain Text
Tile chắc chắn thắng Full.

nên:

Plain Text
R1-tile

không còn là lựa chọn hiển nhiên.

Khuyến nghị

✅ Dùng:

Plain Text
R0-full
và
R1-tile

làm hai ứng viên chính cho D5.

Các cải tiến có ROI cao nhất
Hạng A
A1. Thêm dữ liệu train

Đây là thứ đã chứng minh hiệu quả.

Plain Text
85 ảnh
470 box

đã tạo bước nhảy lớn nhất của dự án.

Ưu tiên số 1.

A2. Clean good bank

Vì:

Plain Text
82–88%

ảnh good chứa defect.

Đây có thể là nguyên nhân gốc của:

Plain Text
mold
deposit

thất bại.

A3. GPT segmented cable

Rẻ.

Không cần model mới.

Có cơ sở dữ liệu mạnh.

Hạng B
B1. Prompt cleanup

Bỏ:

Plain Text
may need repair
 
structural defect
 
natural wear...
 

Khả năng cải thiện:

Plain Text
mold
deposit
B2. Anchor Bank expansion

Đặc biệt:

Plain Text
discoloration
welded
shadow
Hạng C
C1. RAG Naming

Đáng làm nhưng không cấp bách.

Hiện naming không còn là nút thắt chính.

Pipeline đề xuất hiện tại

Nếu mình phải chốt hôm nay:

Plain Text
Qwen
↓
Cable ROI
 
RF-DETR
↓
Box
 
SAM3
↓
Mask + OBB
 
Anchor Bank (DINO)
↓
Top‑3 class
 
CVAT
↓
Human review
 
↓
 
Stage 2 loop
Kết luận cuối
Điều đã rõ

✅ Qwen không phải lời giải chính.

✅ GPT không còn là proposal source duy nhất không thể thay thế.

✅ RF‑DETR đã vượt proposal Stage‑0.

✅ Naming đã đủ tốt để không còn là nút thắt lớn nhất.

Điều nên làm tiếp
RF‑DETR (ưu tiên cao nhất).
B1/B2 clean bank.
GPT segmented cable.
Prompt cleanup.
RAG/Anchor nâng cấp naming.

Nếu phải chọn một nơi đầu tư công sức tiếp theo để tăng độ chính xác toàn hệ thống, mình sẽ chọn:

Plain Text
RF-DETR + thêm dữ liệu huấn luyện
 

vì đó là hướng duy nhất đã có bằng chứng thực nghiệm mạnh rằng nó tạo ra bước nhảy lớn về Recall trên dữ liệu LineVue.