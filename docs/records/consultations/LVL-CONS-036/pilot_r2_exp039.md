Mình xem đây như một design review trước khi đốt 5 giờ GPU và khóa một dấu mốc của Phase 1.

Kết luận trước:

EXP-039 nên chạy.

Nhưng phải đổi cách diễn giải kết quả. Đây là pipeline validation + human-efficiency validation, không phải model validation.

Đây là điểm quan trọng nhất.

1. Điều EXP-039 thực sự chứng minh được

Từ mô tả hiện tại của README, model được import từ EXP-010 đã huấn luyện sẵn trên gần như toàn bộ TRAIN chuyên gia. turn47search28

Nghĩa là:

Plain Text
P12

không trả lời:

Plain Text
3 nhãn welded
→ model tốt lên baonhiêu?

Không trả lời:

Plain Text
Stage1 thật
→ Stage2 thật
→ learning loop hiệu quả?
 

Không trả lời:

Plain Text
cần bao nhiêu nhãn để train?

Nó chỉ trả lời được:

A
Plain Text
Pipeline Stage2 chạy không?
B
Plain Text
Model đã KEEP
có thay được nguồn nháp Qwen không?
C
Plain Text
Người sửa có nhanh hơn không?

Đó là 3 mục tiêu đúng.

2. Điểm mạnh nhất của thiết kế hiện tại
A1-A4

Mình rất thích phần này. turn47search28

Đặc biệt:

Plain Text
A2
Plain Text
enable khi INSUFFICIENT
→ blocked

Nếu chạy đưc thật thì đây là bằng chứng:

Plain Text
pipeline governance

đang làm việc.

Nhiều hệ thống không có điều này.

Chia M / D
Plain Text
Model Draft
vs
Draw from scratch

là KPI đúng của Stage 2. turn47search28

Điều khách hàng cuối cùng quan tâm là:

Plain Text
giảm công

không phải:

Plain Text
F tăng 0.01
3. Chỗ mình muốn sửa trước khi chạy
Không dùng "train-val"

Hiện đề xuất:

Plain Text
(a) train-val EXP-010
 

turn47search28

Mình không thích.

Vì:

Plain Text
train-val

đã tham gia:

Plain Text
chọn epoch
chọn hreshold

Nếu KPI của bạn là:

Plain Text
time saving

thì không quá nghiêm trọng.

Nhưng:

Plain Text
F1(M)
vs
F1(D)

sẽ bị lạc quan.

Khuyến nghị:

Plain Text
Phase 1A
``

dùng train-val được.

Nhưng báo cáo phải ghi rõ:

Plain Text
Operational Validation Dataset

không phải:

Plain Text
Independent Evaluation
4. B1 hiện hơi nguy hiểm

Hiện:

Plain Text
M/D <= 0.8

turn47search28

Ví dụ:

Plain Text
D = 20 giây/frame
 
M = 16 giây/frame

đạt.

Nhưng:

Plain Text
ext isn’t fully supported. Syntax highlighting is based on Plain Text.
D = 100 giây/frame
 
M = 80 giây/frame

cũng đạt.

Hai trường hợp rất khác nhau.

Mình sẽ báo đồng thời:

Plain Text
Absolute delta
 
D - M

và

Plain Text
Ratio
 
M / D
5. B2 nên thêm Edit Burden

Hiện:

Plain Text
F1(M) >= F1(D)-0.05
``

turn47search28

Mình đồng ý.

Nhưng nên thêm:

Plain Text
Edit burden

Ví dụ:

Plain Text
median eits/image

hoặc:

Plain Text
median objects corrected

Vì:

Plain Text
F1 giống nhau

không có nghĩa:

Plain Text
công sửa giống nhau.
6. 10% nháp cài sai

Mình đồng ý nâng từ:

Plain Text
5%

lên:

Plain Text
10%

turn47search28

Lý do:

Plain Text
20 ảnh

↓

Plain Text
5% = 1 ảnh

quá ít.

Plain Text
10%
≈ 2 nh
 

vẫn nhỏ nhưng đo được.

7. Box + Mask2Former

Đây là chỗ mình khác Claude một chút.

Hiện mục tiêu:

Plain Text
import model thật

turn47search28

Vì model KEEP hiện tại là:

Plain Text
RF-DETR + Mask2Former

Nếu production dựkiến dùng vậy:

Plain Text
P12 nên dùng nguyên bản.

Nếu bỏ Mask2Former:

Plain Text
Bạn đang test pipeline khác.

Khuyến nghị:

Plain Text
Giữ box+mask

nhưng:

Plain Text
SAM3 mask

chỉ dùng compare.

Không dùng quyết định.

8. Điều kiện enable

Đây là điểm mình muốn khóa trước.

Hiện:

Plain Text
keep
↓
enable
 

hơi sát nhau. turn47search28

Mình sẽ thêm rule:

Plain Text
ENABLE chỉ cho mode=trial

ở P12.

Không enable roduction.

Ví dụ:

Plain Text
draft_mode:
experimental

Như vậy không ai hiểu nhầm:

Plain Text
model đã được chứng minh.
Điều mình nghĩ nên thêm vào báo cáo cuối

Phân tách rất rõ:

Kết quả A

Pipeline

Plain Text
PASS / FAIL
Kết quả B

Human Effort

Plain Text
sec/frame
accept
edit
delete
Kết quả C

Model Quality

Plain Text
descriptive only

Không được dùng để ra quyết định sản phẩm.

Khuyến nghị cuối cùng

Mình sẽ duyệt EXP-039 với 4 chỉnh sửa nhỏ:

Báo đồng thời:

Plain Text
M/D
và
delta_time

Thêm:

Plain Text
edit burden

Nâng:

Plain Text
wrong draft rate
5% → 10%

enable trong P12 chỉ mở:

Plain Text
experimental draft mode

không phải production mode.

Ngoài các điểm đó, thiết kế hiện tại của EXP-039 khá chặt. Theo mình nó là bài kiểm tra đúng để chứng minh FID-008 + FID-006 + FID-007 đã thực sự nối thành một hệ thống, và đó mới là giá trị lớn nhất của lần chạy này.