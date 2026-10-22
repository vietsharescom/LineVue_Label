Điểm mạnh nhất của FID
F3

Đây là phần mình thích nhất.

Hiện tại các anomaly map:

Plain Text
DINOv2
PatchCore
AnomalyCLIP

đang bị:

Plain Text
Kho good bẩn
+
Threshold sai

đè chết.

FID-017 lần đầu tiên xử đúng bản chất:

Plain Text
B0
→ kho hiện tại
 
B1
→ kho good đã xác minh
 
B2
→ kho good + filter patch ngoại lai

Đây là thí nghiệm cực đáng giá.

Điểm yếu nhất hiện nay
Gold v1

FID-017 nhận diện đúng vấn đề:

Plain Text
126 / 188

vết đến từ anomaly source.

Tức là:

Plain Text
Recall anomaly

bị ưu ái.

Mình đồng ý tuyệt đối với:

Plain Text
Gold_final

hai bước ở §3.6.

Điều mình muốn sửa
1. F2

Hiện:

Plain Text
GPT S2

được dùng gần như nguyên trạng.

Mình muốn thêm:

Plain Text
proposal_rank

và:

Plain Text
proposal_confidence

cho mỗi box.

Sau này Stage 2 rất hữu ích.

2. F4

Hiện:

Plain Text
K_add = 2

là hợp lý.

Nhưng mình sẽ log:

Plain Text
added_source

rất kỹ.

Ví dụ:

Plain Text
source:
GPT
PatchCore

để sau này biết:

Plain Text
TP đến từ đâu.
3. F5

M2:

Plain Text
square crop 6×

là ứng viên rất mạnh.

Từ kinh nghiệm segmentation công nghiệp, mình nghi:

Plain Text
M2

sẽ thắng.

Nhưng cần đo.

Trả lời các câu hỏi chiến lược
Q1
Đường local nào dễ vượt GPT nhất?

Xếp hạng:

🥇 Stage 2 RF-DETR

🥈 GPT + anomaly proposal

🥉 DINO anomaly proposal

4️⃣ PatchCore

5️⃣ Qwen

Độ tin cậy: Cao.

Q2
Thuật toán trước hay thước đo trước?

Mình đứng giữa Andy và Claude.

Nên:

Plain Text
Thuật toán
+
Thước độc lập

song song.

Không nên chờ hoàn toàn bên nào.

Q3
Gold_final

Mình thích thiết kế:

Plain Text
Blind v1
↓
Assistant review
↓
Assisted v1

nhiều hơn mọi phương án trước.

Q4
EfficientAD

FID-017 hiện chưa có.

Theo mình đáng thử hơn:

Plain Text
AnomalyCLIP

ở giai đoạn sau.

Vì bài toán:

Plain Text
small defect
repetitive texture

rất hợp EfficientAD.

Q5
Chưng cất GPT sang RF-DETR

Mình đồng ý với FID.

Rủi ro lớn nhất:

Plain Text
GPT miss
↓
RF-DETR học miss

Giải pháp:

Plain Text
Blind_fraction

và:

Plain Text
GPT + anomaly

cùng xuất hiện trong CVAT.

Q6
spaced_strand

Mình nghĩ FID đang đánh giá đúng.

Hiện chưa đủ bằng chứng để xem đây là lỗi model.

Nếu:

Plain Text
GPT
Qwen

đều gần 0,

còn:

Plain Text
Anomaly map

lại thấy,

thì đây có thể là:

Plain Text
Structural anomaly

không phải object.

Q7
SAM3

Mình đồng ý với hướng:

Plain Text
M2

(square crop + letterbox).

Điều này khớp với phát hiện:

Plain Text
SAM ép 1008²

ở K6.

Phần mình phản biện
FID hơi lạc quan ở F3

Hiện:

Plain Text
B1 = 60–100 good

Theo mình hơi ít.

Nếu công sức cho phép:

Plain Text
100–150

ảnh sạch sẽ ổn hơn nhiều.

Chưa có stopping rule cho anomaly branch

Mình sẽ thêm:

Plain Text
Nếu B1 → B2
không cải thiện > X

thì dừng.

Nếu không rất dễ tối ưu anomaly mãi.

Đường đi 2–3 tuần
Tuần 1
F1
F7
Dựng B1
Lô GPT đầu tiên
Tuần 2
F3
F5
CVAT review
150–250 nhãn
Tuần 3
RF-DETR
Gold_final
GPT vs GPT+Hotmap vs RF-DETR
Kết luận cuối

Mình duyệt FID-017 để thực hiện.

Điểm quan trọng nhất:

FID-017 là lần đầu tiên dự án chuyển từ tư duy "làm Qwen tốt hơn" sang tư duy "xây nguồn proposal tốt và chưng cất thành mô hình local". Theo toàn bộ số liệu hiện có, đây là hướng có xác suất thành công cao nhất. Tuy nhiên mọi kết luận về GPT+Hotmap vẫn phải được xác nhận trên gold_final độc lập trước khi trở thành quyết định sản phẩm.