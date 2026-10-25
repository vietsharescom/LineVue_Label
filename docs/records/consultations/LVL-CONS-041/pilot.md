Đánh giá tổng thể

Mình cho rằng thiết kế hiện tại đã tiến rất xa so với trạng thái ban đầu và đa số quyết định lớn là hợp lý. Tuy nhiên có 2 điểm mình sẽ phản biện:

Các bạn đang đánh giá quá thấp giá trị của Stage 2 có giám sát.
Các bạn đang đánh giá quá cao độ tin cậy của một số kết quả trên gold_dev.

Ngược lại, mình đánh giá rất cao:

Plain Text
GPT S2
+
Anomaly proposal
+
Human review
+
RF-DETR

vì đó đúng là hướng có xác suất thành công cao nhất theo dữ liệu đã đo.

Q1 — Đường local nào có xác suất ≥ GPT S2 cao nhất?
Xếp hạng
#1 Stage 2 RF-DETR có giám sát

Quan điểm

Đây là ứng viên mạnh nhất.

Lý do

Các bạn đã có dữ liệu tham chiếu:

Plain Text
RF-DETR với vài trăm box
≈ GPT zero-shot

trên dataset công khai.

Trong khi GPT S2 hiện:

Plain Text
F1 ≈ 0.44

và RF-DETR chỉ mới học từ:

Plain Text
130 box

ở pilot. Nghĩa là chưa tới vùng dữ liệu có ý nghĩa.

Ước lượng (ý kiến)

Plain Text
300–500 box sạch
→ F1 0.40–0.55
 
800–1500 box sạch
→ F1 0.50–0.70

Độ tin cậy: Cao.

#2 S4 + S5 anomaly proposal

Quan điểm

Đây là nhánh local tốt nhất hiện nay.

Lý do

Các kết quả gần nhất:

Plain Text
S4 + S5

gần như không thua:

Plain Text
S3 + S4 + S5

nhưng đơn giản hơn, đồng thời giữ khả năng phát hiện spaced_strand.

Ước lượng

Plain Text
~0.35–0.45 F1

sau khi làm sạch B1/B2.

Độ tin cậy: Vừa-cao.

#3 Qwen verifier / ranking

Quan điểm

Có giá trị nhưng không phải hướng chính.

Các thí nghiệm mới nhất cho thấy:

Plain Text
Qwen detector
FAIL
 
Qwen gate
FAIL
 
Qwen ranking
INCONCLUSIVE → PASS(dev)
 

Qwen tạo tín hiệu phụ nhưng không tạo bước nhảy lớn.

Ước lượng

Plain Text
Tăng 0.02–0.05 F1

cho proposal source hiện tại.

Độ tin cậy: Vừa.

#4 Detector mở từ vựng / few-shot

Grounding DINO, OWLv2, DINO prototype.

Theo dữ liệu của chính nhóm:

Plain Text
AP50 ≈ 0.02–0.20

→ hiện chưa đáng đầu tư.

Độ tin cậy: Cao.

Q2 — Nên cải thiện thuật toán trước hay dựng thước trước?
Quan điểm

Làm song song.

Không đồng ý hoàn toàn với:

Plain Text
Andy: thuật toán trước

hay

Plain Text
Claude: thước trước

một cách tuyệt đối.

Cách tốt nhất
Plain Text
gold_dev
→ phát triển
 
GT3
→ xác nhận
 
gold_final
→ kết luận

Đây là mô hình chuẩn trong ML.

Q3 — GT3 có đủ không?
Quan điểm

GT3 hiện rất giá trị.

Nhưng:

Plain Text
24 ảnh
132 box

không đủ để trở thành thước cuối.

Nó là:

Plain Text
Independent Sanity Check

rất tốt.

Có cần nhãn lớp không?

Cho Stage 1:

❌ Không.

Plain Text
defect

là đủ.

Độ tin cậy

Cao.

Q4 — Nên cải thiện anomaly branch thế nào?
Quan điểm

Đừng tăng độ mịn nữa.

C5/T10 đã bác bỏ.

Ưu tiên
B1
Plain Text
verified_good
B2
Plain Text
clean_good_bank
Global threshold

thay:

Plain Text
95 percentile per image

bằng:

Plain Text
calibrated threshold

trên ảnh good sạch.

Q4b — Kho good bẩn

Đây là điểm mình thấy nghiêm trọng nhất.

Các bạn đã đo:

Plain Text
20 / 25 ảnh good

trong tập kiểm thực ra có defect.

Nếu tỷ lệ này phản ánh B0:

Plain Text
526 good

thì anomaly branch đang học sai ngay từ đầu.

Việc cần làm
Plain Text
50–100 verified good

là ưu tiên rất cao.

Q5 — Chưng cất GPT sang RF-DETR
Quan điểm

Đây là hướng mạnh nhất.

Rủi ro
Plain Text
GPT miss
↓
RF-DETR học miss
Giảm rủi ro

Proposal nên là:

Plain Text
GPT
+
S4
+
S5
 

không phải GPT đơn độc.

Q6 — spaced_strand
Quan điểm

Đây không còn là vấn đề model nữa.

Các số:

Plain Text
Qwen ≈ 0
GPT ≈ thấp
S4/S5 ≈ cao

gợi ý:

Plain Text
structural anomaly

chứ không phải object.

Khuyến nghị
Hỏi James.
Chuẩn hóa định nghĩa.
Cân nhắc đánh giá bằng center-hit.

Độ tin cậy: Cao.

Q7 — SAM3
Quan điểm

Các bạn chưa chứng minh được:

Plain Text
M0 tốt nhất

EXP-042 cho thấy gold mask hiện tại nghiêng về M0.

Do đó:

Plain Text
M0

chỉ nên là:

Plain Text
default tạm thời

Cho tới khi có mask độc lập.

Q8 — Trình tự thực hiện

Mình sẽ sắp lại như sau:

Plain Text
1. Hoàn thành GT3
2. B1/B2 (clean bank)
3. Chạy F2 GPT S2 lot 1
4. Andy sửa CVAT
5. RF-DETR pilot 1 lớp
6. S4+S5 proposal mới
7. Chấm trên GT3

Không mở thêm detector Qwen.

Chỗ nhóm có thể đang sai
1. Quá tập trung vào Qwen

Đã dành rất nhiều thử nghiệm cho:

Plain Text
A0→A11
Q0
Q1
Q3

Trong khi Stage 2 mới là mục tiêu chính.

2. Tin quá nhiều vào dev

Các kết quả:

Plain Text
0.19
0.42
0.58

đều đến từ các thước đã bị sử dụng nhiều lần.

3. Đánh giá thấp ảnh good bẩn

Theo mình đây là rủi ro lớn nhất hiện nay.

Kế hoạch 2 tuần
Tuần 1
Hoàn thành GT3.
Audit B1.
Tạo B2.
Chạy F2 GPT lot 1.
Tuần 2
Andy hoàn tất CVAT.
Train RF-DETR.
Chấm:
GPT S2
S4+S5
GPT+S4+S5
RF-DETR

trên GT3.

Kết luận cuối

Nếu phải chọn một con đường có xác suất cao nhất vượt GPT S2, mình chọn:

Plain Text
GPT S2
+
S4 PatchCore
+
S5 AnomalyCLIP
↓
Andy sửa
↓
RF-DETR Stage 2

Qwen không nên là proposal engine chính nữa. Vai trò khả dĩ nhất còn lại của Qwen là:

Plain Text
Verifier / Ranking Signal

và đó chỉ nên là nhánh phụ cho tới khi GT3 xác nhận giá trị của nó.