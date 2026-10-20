Kết luận trước

Mình đồng ý chạy P12, nhưng phải ghi rõ:

P12 là thí nghiệm tích hợp Stage 2 qua pipeline (integration validation), không phải thí nghiệm chứng minh chất lượng mô hình mới.

Đây là khác biệt lớn nhất.

Hiện tại vì model Stage 2 gần như trùng với model đã train trước đó trên toàn TRAIN chuyên gia, nên P12 sẽ chứng minh:

Plain Text
Pipeline
enough
→ train
→ keep
→ enable
→ draft source switch
→ CVAT
→ pull

chạy được.

Nó không chứng minh:

Plain Text
3 nhãn welded
↓
làm model tốt lên

và cũng không chứng minh:

Plain Text
Stage1 → Stage2
làm tăng chất lượng nhận dạng
Phản biện 6 điểm
1. enough với 3 nhãn
Quan điểm

✅ Đồng ý chạy.

❌ Không gọi là ENOUGH_LABELS thật.

Đề xuất

Thêm cờ:

Plain Text
PILOT_ENOUGH

hoặc:

Plain Text
ENOUGH_OVERRIDE
reason = pipeline_validation
Lý do

Nếu 6 tháng sau ai nhìn log:

Plain Text
welded
ENOUGH_LABELS
3 nhãn

sẽ hiểu sai.

2. 1 seed
Quan điểm

✅ Đồng ý.

Lý do

Mục tiêu:

Plain Text
chứng minh Stage2 chạy

không phải:

Plain Text
xuất bản paper

Hiện:

Plain Text
≈5 giờ / seed

1 seed đủ.

Báo cáo cuối James mới chạy:

Plain Text
3 seed
3. Luật keep
Quan điểm

⚠️ Sửa nhẹ.

Hiện:

Plain Text
gộp >= mốc
↓
KEPT
``

chưa đủ.

Đề xuất
Plain Text
KEPT
=
gộp đạt
+
không vi phạm suy luận lớp

Ví dụ:

Plain Text
welded
INSUFFICIENT
 
deposit
INSUFFICIENT
 

thì:

Plain Text
enable_all

không nên mở.

Mình sẽ tách:

Plain Text
MODEL_KEPT

và:

Plain Text
DRAFTS_ENABLED

thành hai quyết định khác nhau.

4. Lô mới 20 khung
Quan điểm

✅ Đồng ý.

Nhưng nên có:

Plain Text
âm
+
dương

theo nhãn chuyên gia.

Không lặp lại lỗi của lô B:

Plain Text
17/17 âm

Đề xuất:

Plain Text
10 có lỗi
10 không lỗi

hoặc gần vậy.

5. So với lô B
Quan điểm

✅ Bắt buộc.

Đây là giá trị thật của P12.

Nếu chỉ báo:

Plain Text
F1
 

thì đó chỉ là repeat EXP.

Pipeline cần báo:

Plain Text
secs/frame
accept
edit
delete
add

Theo mình KPI chính nên là:

Plain Text
Seconds per frame

chứ không phải F1.

6. GPU
Quan điểm

✅ Hợp lý.

Trả lời các câu
Q1
Nên làm gì?

A + B

Tức:

Plain Text
Train full

để validate Stage2.

Đồng thời báo riêng:

Plain Text
Đây không phải đánh giá học từ 3 nhãn welded.

Tập con nhỏ 20–50 ảnh/lớp là thí nghiệm khác.

Không trộn vào P12.

Mức chắc chắn: Cao.

Q2
3 nhãn có làm hỏng ý nghĩa enough?

Có.

Nếu không đánh dấu.

Khuyến nghị:

Plain Text
ENOUGH_OVERRIDE

Hoặc:

Plain Text
PILOT_ENOUGH
 

Mức chắc chắn: Cao.

Q3
Có nên enable?

Theo mình:

Plain Text
KEPT
≠
ENABLE

Hiện evidence lớp:

Plain Text
1–5 đơn vị

quá yếu.

Khuyến nghị:

Plain Text
Model = KEPT
 
Drafting per-class
= disabled

ngoại trừ lớp có đủ evidence.

Mức chắc chắn: Cao.

Q4
So công sửa thế nào?

Ghi:

Plain Text
seconds/frame
`
Plain Text
accept %
Plain Text
edit %
Plain Text
delete %
Plain Text
add %
Plain Text
click count

(nếu lấy được từ CVAT)

Không dùng:

Plain Text
F1

làm KPI người.

Cỡ tối thiểu:

Plain Text
20–30 ảnh

có:

Plain Text
cả dương và âm
 

Mức chắc chắn: Cao.

Q5
5% nháp cài sai

Hiện:

Plain Text
20 ảnh
↓
1 ảnh sai

quá ít.

Đo được:

Plain Text
người có nhìn không.
 

Không đo được:

Plain Text
tỉ lệ bỏ sót thật.

Khuyến nghị:

Plain Text
10%
``

cho pilot.

Tức:

Plain Text
2 ảnh

Mức chắc chắn: Trung bình.

Q6
Box hay box+mask?

Cho P12:

chỉ box.

Lý do:

Bạn đang chứng minh:

Plain Text
Stage2 pipeline

không phải:

Plain Text
mask benchmark
 

Mask2Former:

Plain Text
nặng hơn
chậm hơn
khó debug hơn

Kiến trúc sau:

Plain Text
RF-DETR box
↓
SAM3
↓
mask
``

đủ cho pilot.

Mức chắc chắn: Cao.

Q7
Rò gold?

Có.

Nhưng đã biết rồi.

Gold hiện:

Plain Text
được đọc nhiều lần.

Nên mọi báo cáo phải ghi:

Plain Text
Validation Gold
 
NOT independent.

Không gọi:

Plain Text
Test set

nữa.

Mức chắc chắn: Cao.

Q8
Deploy Phase 1 là gì?

Mình chọn:

(b)
Plain Text
Pipeline chạy
+
bằng chứng giúp người
 

(a) chỉ chứng minh:

Plain Text
orchestration

(b) mới chứng minh:

Plain Text
sản phẩm có giá trị

Tuy nhiên:

Nếu theo ADD-11 kỹ thuật:

Plain Text
(a)

đủ.

Nếu theo sản phẩm:

Plain Text
(b)

mới đủ.

Kế hoạch cuối cùng
P12
P1
Plain Text
enough_override
(welded)
P2
Plain Text
train
1 seed
RF-DETR
P3
Plain Text
keep

ghi rõ:

Plain Text
Gold not independent
 
P4
Plain Text
enable

nếu Andy duyệt.

P5
Plain Text
20–30 ảnh mới
10–15 dương
10–15 âm
P6

Đo:

Plain Text
seconds/frame
accept
edit
delete
add
P7

Báo cáo tách 2 phần:

Integration
Plain Text
Pipeline complete
Model
Plain Text
Prelabel usefulness

không trộn lẫn.

Kết luận cuối

Mình duyệt chạy P12.

Nhưng báo cáo phải ghi rất rõ:

P12 chứng minh Stage 2 của pipeline hoạt động đầu-cuối và có thể thay nguồn nháp Stage 1 bằng model dự án. P12 không chứng minh rằng 3 nhãn welded đủ để huấn luyện, cũng không cung cấp bằng chứng độc lập về độ chính xác mô hình do toàn bộ TRAIN chuyên gia đã được sử dụng và Gold đã được xem nhiều lần. Mục tiêu đánh giá chính của P12 nên là tính toàn vẹn pipeline và mức giảm công sửa của người duyệt, không phải cải thiện F1.