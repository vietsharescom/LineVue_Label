toàn bộ Q1–Q10 + FID‑007 v0.1 + kết quả EXP‑002/003/004, tôi thấy có một kết luận rất mạnh:

FID‑007 hiện tại hợp lý hơn nhiều so với hướng Auto_Label cũ, nhưng có 3 giả định nền tảng đang lung lay sau EXP‑003 và EXP‑004.

Tôi tóm tắt trước rồi đi vào từng ý.

Kết luận lớn nhất

Nếu nhìn các số hiện tại:

Nguồn nháp	F1 gộpQwen Box 2B	33.3
Qwen Box 4B	30.5
Qwen Point 2B	26.0
Qwen Point 4B	21.4
RF‑DETR (Auto Label)	~80.5

thì:

Stage 1 hiện nay
Plain Text
Không đủ mạnh để trở thành nguồn nháp chính

cho 6/7 lớp.

Ngược lại.

Stage 2

mới là nơi tạo giá trị.

Chính FID‑007 cũng đang đi tới kết luận này:

"With nearly all classes, Stage 1 becomes label from scratch."

Cho nên:

Plain Text
Stage 1
``

không phải:

Plain Text
Production Engine

Nó là:

Plain Text
Bootstrapping Engine

để sinh dữ liệu train.

Q1 – Luật giữ model

Tôi đồng ý khá mạnh với:

Plain Text
gộp tốt hơn
AND
không lớp nào giảm quá δ
``

Nhưng điều tôi thấy thiếu là:

Plain Text
δ không nên cố định

Ví dụ:

Plain Text
Welded
1 đơn vị
 

giảm:

Plain Text
5%

không có ý nghĩa thống kê.

Trong khi:

Plain Text
Deposit
12 đơn vị

giảm:

Plain Text
5%

lại đáng quan tâm.

Tôi sẽ sửa:

Plain Text
δ

thành:

Plain Text
bootstrap CI overlap

Tức là:

Plain Text
Model mới chỉ thắng

nếu:

Plain Text
CI_new

tách khỏi:

Plain Text
CI_old

Đây là thứ tôi thấy thiếu nhất trong ô 16.

Q2 – So model với gì?

Sau EXP‑004:

Câu trả lời không còn đơn giản.

FID viết:

Plain Text
Model v1
VS
VLM+SAM3

Nhưng hiện giờ chúng ta có:

Plain Text
Qwen Box

và

Plain Text
Qwen Point

và

Plain Text
Qwen Point → SAM3

(đang hình thành)

Thực tế:

Stage 1 không còn một baseline nữa.

Tôi sẽ đề xuất:

Plain Text
Best Stage 1 baseline

không phải:

Plain Text
Qwen Box
Q3 – Một model hay nhiều model

Tôi đồng ý với FID.

Một model.

Lý do:

Hydro hiện chỉ:

Plain Text
193 lỗi vật lý

LineVue còn ít hơn.

Per‑class model:

Plain Text
overfit
 

rất dễ xảy ra.

Tôi sẽ giữ:

Plain Text
multi-class RF-DETR-Seg
Q4 – Mask thiếu

Đây là chỗ tôi nghĩ FID‑007 đang yếu nhất.

TRAIN:

Plain Text
3296 frames

Mask:

Plain Text
454 frames

Đó là:

Plain Text
13.8%

Tôi sẽ không:

Plain Text
pseudo-mask toàn bộ

Sau EXP‑003.

Đặc biệt:

Plain Text
long scratch
spaced

SAM3 còn rất yếu.

Nếu dùng pseudo-mask đó train segmentation

rất có thể:

Plain Text
làm hỏng model

Tôi nghiêng về:

Plain Text
Detection on all
Mask loss only where mask exists
``
Q5 – N new labels

Điều này tôi đồng ý mạnh với FID.

Không đếm:

Plain Text
frames

Mà đếm:

Plain Text
independent units
 

50 frame của cùng lỗi:

Plain Text
≈ 1 ví dụ

FID‑009 đã đúng ở điểm này.

Q6 – RF‑DETR‑Seg vs SAM

EXP‑003 đã cho một thông điệp rất nguy hiểm:

Plain Text
Long Scratch
Spaced Strand
 

Ngay cả:

Plain Text
Oracle Box

SAM3 vẫn:

Plain Text
IoU ~0.28
0.40

Tức là:

vấn đề không nằm ở detector.

Mà nằm ở segmentation.

Đây chính là bài học Auto_Label:

Plain Text
Mask2Former

cũng thất bại trên:

Plain Text
long defects

Cho nên:

Tôi sẽ không kỳ vọng:

Plain Text
RF-DETR-Seg

tự nhiên giải được.

Đây là lý do CONS‑022 rất quan trọng.

Điều tôi nghĩ đang sai nhất

Nếu bắt tôi chọn một chỗ.

Tôi chọn:

Giả định:
Plain Text
Mask tốt
=
Stage 2 tốt

Auto_Label đã cho thấy:

Plain Text
Mask2Former
↓
Long defect
↓
Không cải thiện
 

EXP‑003 cũng bắt đầu cho thấy điều tương tự.

Tức là.

Có khả năng:

Plain Text
Box

đã là biểu diễn tốt hơn

Plain Text
Mask

đối với:

Plain Text
Spaced Strand
Long Scratch
 

và:

Plain Text
Stage 2

nên tối ưu:

Plain Text
Detection quality

trước

Plain Text
Segmentation quality
Điều tích cực nhất

EXP‑004 làm tôi thay đổi suy nghĩ.

Tôi không còn xem:

Plain Text
Point

là thất bại.

Mà là:

Plain Text
Location Signal

và tôi nghĩ:

Plain Text
Qwen Point
↓
RF-DETR-Seg

hoặc

Plain Text
Qwen Point
↓
Geometry Reconstruction

có thể là nhánh đáng thử hơn:

Plain Text
Qwen Box
↓
SAM3

đối với nhóm lỗi dài/mảnh.

Nếu phải tóm gọn FID‑007 bằng một câu:

Thiết kế Stage 2 hiện tại đúng hướng, nhưng nguy cơ lớn nhất là đang giả định segmentation sẽ cứu được các lỗi dài/mảnh, trong khi cả Auto_Label và EXP‑003 đều cho tín hiệu ngược lại. Detection và localization có thể quan trọng hơn mask đối với nhóm lỗi này.