BÁO CÁO TƯ VẤN CUỐI CÙNG
Định hướng nghiên cứu cho dự án AI-assisted Annotation Workflow cho LineVue / Kinectrics

Phiên bản: Independent Technical Review
 Ngày: 27/10/2026
 Phạm vi: Trả lời consultation request §D trên cơ sở RPT-035, REF-004, REF-005, dữ liệu LineVue hiện có, tài liệu Kinectrics và Hydro-Québec.

Executive Summary
Kết luận quan trọng nhất

Sau khi đối chiếu:

yêu cầu thực của Kinectrics,
dữ liệu LineVue hiện có,
ontology Hydro-Québec,
tài liệu LineVue,
kết quả thử nghiệm giai đoạn trước,

tôi cho rằng:

Rủi ro lớn nhất của dự án không nằm ở model mà nằm ở ontology và dữ liệu thực tế.

Hiện chưa có bằng chứng rằng dataset LineVue đang chứa đủ 7 tham số Kinectrics quan tâm. Từ toàn bộ số liệu hiện có, chỉ có bằng chứng mạnh cho:

damage
wear

trong khi:

overheating
cracking
corrosion
discolouration
bird caging

gần như chưa được xác nhận ở mức V0.

Do đó:

Ưu tiên đúng không phải train model mới mà là chứng minh dữ liệu có hay không có từng loại hư hại.

Kết luận trọng tâm 1
Dataset đúng chuyên ngành
1.1 Có dataset công khai phù hợp không?
Kết luận

KHÔNG tìm thấy dataset công khai nào thực sự tương đương LineVue.

Dataset gần nhất hiện nay là:

CableInspect-AD

Hydro-Québec:

4.798 ảnh
6.023 anomaly
7 loại hư hại
nhiều mức nghiêm trọng
nhãn chuyên gia
CC BY-NC-SA 4.0

nhưng ảnh được thu trong môi trường kiểm soát chứ không phải robot vận hành trên lưới truyền tải thực địa.

Đánh giá
Dataset	Giá trịCableInspect-AD	Rất cao
Wire Rope	Trung bình
James-HIF1G	Trung bình
InsPLAD	Chỉ hữu ích cho drone
Các dataset UAV defect khác	Tham khảo lớp
Khuyến nghị

CableInspect-AD nên được xem là:

nguồn định nghĩa lớp
nguồn ảnh mẫu
nguồn pretraining

không phải benchmark cuối cho LineVue.

1.2 Hướng tìm 5 loại defect còn thiếu
Kết luận

Không nên bắt đầu bằng anomaly detection.

Nên theo thứ tự:

Bước 1

Embedding retrieval

(CLIP / DINOv2)

Bước 2

Few-shot search

từ:

Hydro
Wire Rope
expert examples
Bước 3

VLM verification

"dấu hiệu bird caging?"

"dấu hiệu corrosion?"

Bước 4

Người kiểm top candidates

Tiêu chí dừng

Nếu:

đã xem top retrieval
đã xem anomaly candidates
không tìm thấy trường hợp thật

thì ghi:

No evidence detected in current LineVue dataset.

Không nên tiếp tục đầu tư annotation cho lớp đó.

1.3 Nếu dữ liệu thật không có lớp đó
Kết luận

Thứ tự ưu tiên:

Ưu tiên 1

Chưa hỗ trợ

Ưu tiên 2

Ảnh mẫu tham khảo

Ưu tiên 3

Synthetic

Không khuyến nghị

Train detector corrosion bằng dữ liệu Hydro rồi tuyên bố hỗ trợ corrosion trên LineVue.

Điều này có rủi ro chuyển miền rất lớn.

1.4 Dataset split
Kết luận

Không chia theo frame.

Chia theo:

Plain Text
Inspection
└── Event
└── Frames
Đồng thời

Báo cáo riêng:

Plain Text
Diameter-small
Diameter-medium
Diameter-large

vì hiện gold gần như chỉ nằm trên loại dây giữa.

Drone

Drone phải được xem là:

Dataset mới

không phải split mới.

1.5 Dataset ngoài miền dùng làm gì?
Kết luận

Rất hữu ích nhưng không làm benchmark.

Nên dùng:

✅ Class definition

✅ Few-shot examples

✅ Synthetic generation

✅ Pretraining

Không nên dùng:

❌ Final validation

❌ Final performance claims

Kết luận trọng tâm 2
Ontology và Gold Dataset
2.1 Ontology cuối nên là gì?
Khuyến nghị

Mức 1:

Plain Text
overheating
cracking
damage
wear
corrosion
discolouration
bird_caging

đúng theo Kinectrics.

Thuộc tính
Plain Text
severity
certainty
surface_condition
Không khuyến nghị

Tách sớm thành:

Plain Text
damage_crushed
damage_broken
damage_bent
...
 

khi dữ liệu còn quá ít.

2.2 Cặp lớp khó nhất
Mức cực khó
Plain Text
corrosion
vs
deposit
vs
mold
Mức rất khó
Plain Text
overheating
vs
discolouration
vs
weathering
Mức vừa
Plain Text
wear
vs
crushed
Kết luận

Phải tồn tại:

Plain Text
uncertain

vì nhiều trường hợp không thể xác định bằng ảnh RGB.

2.3 Mold / Deposit
Tôi đồng ý với hướng mới
Plain Text
surface_dirt
mold
foreign_material
shadow
ignore
 

là lớp phụ.

Không tính KPI chính.

2.4 Gold khi không có chuyên gia
Khuyến nghị mạnh

Gold cuối:

Plain Text
Class Card
+
Blind Annotation
+
Re-Annotation
+
External Review
 
Reviewer phù hợp

Ưu tiên:

Kỹ sư truyền tải
Kỹ sư OHL
Chuyên gia ACSR
Hydro-Québec / utility reviewer
Không khuyến nghị

AI làm người chấm thứ hai thay chuyên gia.

AI chỉ nên là:

Plain Text
assistant annotator
2.5 Quy đổi nhãn cũ

Khả thi.

Bản REF-005 đã gần đúng.

Đề xuất:

Cũ	Mớicrushed	damage
long_scratch	wear
welded	overheating
discoloration	discolouration
spaced_strand	bird_caging
deposit	surface_dirt
mold	mold

Sau đó audit riêng.

2.6 Đánh giá Class Card v1.6
Đánh giá tổng thể

Khoảng:

8.5 / 10

Phần tốt
severity theo bề rộng sợi
lớp phụ
certainty
mapping Hydro

Phần yếu nhất

Hiện chưa có đủ ví dụ thật cho:

Plain Text
cracking
corrosion
overheating

nên định nghĩa đang dựa nhiều vào tài liệu hơn dữ liệu.

Khuyến nghị

Nếu R3 không tìm thấy mẫu thật:

chuyển sang:

Plain Text
unsupported class

thay vì ép annotator vẽ.

Kết luận trọng tâm 3
Kế hoạch nghiên cứu
3.1 Hướng model nên tiếp tục
Giữ

✅ RF-DETR

✅ SAM

✅ CVAT

✅ Iterative retraining

✅ Gold blind annotation

Dừng

✅ image-retrieval naming

✅ DINO naming

✅ Qwen defect classification

Kết quả thực nghiệm đã cho thấy không đem lại lợi ích đủ lớn.

Dùng như baseline

Grounding-DINO

OWL-ViT

chỉ để báo cáo zero-shot.

Không kỳ vọng pipeline cuối.

3.1b Thí nghiệm zero-shot vs few-shot

Thiết kế chuẩn:

Plain Text
0 samples
1 sample
5 samples
10 samples
30 samples

cùng:

gold
prompt
dữ liệu

Đo:

Plain Text
Recall
Precision
Accept %
Edit %
Reject %
Seconds/image
Cost/image

Đây phù hợp hơn yêu cầu James so với chỉ F1.

3.2 Giữ - Dừng - Làm lại
Giữ
RF-DETR Stage 2
SAM
CVAT
Gold workflow
Dừng
defect naming bằng embedding
anomaly/good classification
mở rộng ontology quá sớm
Làm lại
VALID
Gold
KPI

sau khi ontology được chốt.

3.3 Kế hoạch R1-R7
Thiếu

Một bước cực quan trọng:

Plain Text
R3.5
Class existence audit

Mục tiêu:

Chứng minh lớp tồn tại hay không.

Tiêu chí dừng

R3

Không tìm được trường hợp sau N mẫu → dừng.

R6

Draft mất thời gian hơn vẽ tay → dừng.

3.4 KPI cuối cho Kinectrics
KPI số 1

Recall serious defects

không phải F1 tổng.

Đề xuất
Plain Text
Recall severe >= 80%
KPI phụ
Plain Text
Accept %
Edit %
Reject %
Hours/image
Cost/image
3.5 Quy trình bàn giao Kinectrics

Bộ tài liệu cuối nên gồm:

Class Card
Annotation Guide
Gold Creation SOP
Blind Review SOP
Quality Control SOP
CVAT SOP
AI Draft Workflow
Acceptance Metrics
Human Effort Metrics
Synthetic Data Policy
5 phát hiện phản biện quan trọng nhất
Phản biện 1

Không có bằng chứng rằng cả 7 tham số tồn tại trong dữ liệu LineVue.

Phản biện 2

Cracking có thể không nhìn thấy ở độ phân giải hiện nay.

Tài liệu ngành cho thấy nhiều vết nứt xuất phát từ lớp trong.

Phản biện 3

Corrosion có thể đang bị nhầm thành mold hoặc deposit.

Phản biện 4

Mold không phải hư hại chính của dây dẫn.

Hiện chưa thấy tài liệu ngành nào xem mold là defect quan trọng.

Phản biện 5

Nhiều box hiện tại phản ánh cách một người gán nhãn nhìn nhận, chưa phản ánh ontology chuyên gia.

Không nên dùng chúng làm chân lý cuối.

Khuyến nghị cuối cùng

Nếu chỉ được chọn một ưu tiên duy nhất cho quý tiếp theo, tôi khuyến nghị:

Plain Text
R3
(Xác minh sự tồn tại của 7 tham số trong dữ liệu thật)
 
→ Chốt ontology tối thiểu
 
→ Tạo gold đáng tin
 
→ Đo công người
 
→ Tối ưu pipeline RF-DETR + SAM + CVAT
 

Đây là hướng có xác suất thành công cao nhất, phù hợp nhất với yêu cầu gốc của Kinectrics: xây dựng quy trình tạo dữ liệu huấn luyện có trợ giúp AI từ thông tin rất ít, thay vì theo đuổi một mô hình nhận dạng mới.