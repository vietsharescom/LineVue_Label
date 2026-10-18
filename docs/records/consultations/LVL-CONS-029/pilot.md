Mình đã đọc kỹ toàn bộ FID-013 v0.5 dưới góc nhìn:

Logic nghiên cứu.
Tính nhất quán với FID-012.
Khả năng triển khai thật.
Khả năng trả lời các RQ.
Rủi ro thống kê.
Rủi ro "benchmark rồi vẫn không ra quyết định".
Kết luận ngắn

FID-013 v0.5 đã ở mức APPROVE về mặt kỹ thuật.

So với v0.1 và v0.2:

rõ mục tiêu hơn nhiều;
tách được benchmark khỏi product;
tránh tranh luận vô tận giữa Qwen/DINO/PatchCore;
có RQ rõ ràng;
có vòng 1 / vòng 2;
có detector-only trước end-to-end.

Nếu mình là reviewer kỹ thuật:

Plain Text
APPROVE WITH MINOR COMMENTS

không block triển khai.

Cross-check RQ
RQ1

Qwen kém vì encoder?

Hiện tại:

Plain Text
E1-A Qwen-kNN
vs
E1-B DINOv2-kNN

Giữ nguyên:

cùng crop
cùng input
cùng kNN
cùng memory

khác duy nhất:

Plain Text
encoder

=> Trả lời được RQ1.

✅ đạt

RQ2

Kém vì thuật toán AD?

Hiện tại:

Plain Text
DINOv2-kNN
vs
PatchCore

Khác:

Plain Text
AD algorithm

Gần giữ nguyên representation.

=> RQ2 hợp lệ.

✅ đạt

RQ3

Ảnh good đáng giá bao nhiêu?

Hiện tại:

Plain Text
PatchCore

so với

Plain Text
AnomalyCLIP

Là:

Plain Text
normal-reference
vs
zero-shot

Đúng bản chất.

✅ đạt

Điểm mình thích nhất
Detector-only

Đây là quyết định cực đúng.

Nếu để:

Plain Text
Grounding
+
Detect
+
SAM
+
...

thì không biết lỗi ở đâu.

Hiện tại:

Plain Text
mọi nhánh
↓
cùng cable crop
↓
cùng anomaly map

=> so được detector.

✅

AUROC trong lượt

Đây là thay đổi quan trọng nhất.

Mình đồng ý với QĐ39.

Trước đây:

Plain Text
AUROC 0.71

có thể bị:

Plain Text
inspection run

chi phối.

Bây giờ:

Plain Text
Within-run AUROC
+
Pointing Hit

gần mục tiêu thực hơn.

✅

Tuy nhiên có 5 điểm nên sửa
1. Pointing Hit hiện còn thiếu định nghĩa

Hiện chỉ ghi:

Plain Text
pointing hit theo nhóm

Nhưng chưa khóa.

Nên ghi rõ:

Plain Text
Hit = point có điểm cao nhất
nằm trong polygon P0b.

Top-3:

Plain Text
Hit = ít nhất 1 trong 3 point
nằm trong polygon.

Group metric:

Plain Text
1 nhóm defect
= max(hit các ảnh trong nhóm)

nếu đúng như bạn định làm.

Phải khóa.

Hiện còn hơi mơ hồ.

⚠️ nên sửa.

2. Mốc E1-A chưa ổn định

Hiện ghi:

Plain Text
mốc EXP-030 A = 0.612

nhưng các tài liệu trước có:

Plain Text
0.71
0.72
0.84
0.61

ở các điều kiện khác nhau.

Dễ gây nhầm.

Nên ghi riêng:

Plain Text
Within-run AUROC = 0.612

và:

Plain Text
AUROC pooled = xxx

Không dùng ký hiệu:

Plain Text
A = 0.612

vì 6 tháng nữa không ai nhớ A là gì.

⚠️

3. RQ2 chưa hoàn toàn sạch

Hiện:

Plain Text
DINOv2-kNN
vs
PatchCore

PatchCore:

Plain Text
wide_resnet50_2

DINO:

Plain Text
DINOv2

Thực tế:

Plain Text
khác encoder
+
khác AD

cùng lúc.

Nghĩa là:

Plain Text
E1-C1 ≫ E1-B

chưa chứng minh được:

Plain Text
AD hơn

hay:

Plain Text
Encoder hơn.

RQ2 hiện chỉ trả lời tương đối.

Không phải sai.

Nhưng nên ghi chú:

Plain Text
RQ2 là bằng chứng gián tiếp.

⚠️

4. AnomalyCLIP ngưỡng

Hiện ghi:

Plain Text
99 percentile trên 10% good

Về mặt học thuật:

AnomalyCLIP vẫn là:

Plain Text
zero-shot detector

nhưng:

Plain Text
thresholded bằng dữ liệu khách.

Nên phân biệt:

Plain Text
Zero-shot detector

và

Plain Text
Zero-shot pipeline

để tránh tranh cãi sau này.

⚠️

5. E3 nên xuống phụ lục

Thẳng thắn:

Mình không tin E3 sẽ thắng.

Hiện dữ liệu nói:

Plain Text
SAM mạnh khi có prompt tốt.

Không có bằng chứng:

Plain Text
SAM tự sinh candidate defect tốt.

E3 có giá trị nghiên cứu.

Nhưng không phải blocker cho RQ1-RQ3.

Nếu thiếu thời gian mình sẽ:

Plain Text
E1
↓
E2
↓
E4
↓
E3 cuối cùng
Phần mạnh nhất của FID

Theo mình là:

Phụ lục A

Lần đầu tiên kiến trúc được nhìn rõ:

Plain Text
A1
Qwen-kNN
 
A2
PatchCore
 
A3
EfficientAD
 
A4
AnomalyCLIP
 
A5
VLM lớn

Đây thực chất là roadmap Stage-0.

Mình sẽ giữ nguyên.

✅

Thứ tự thực thi mình khuyên
Bắt buộc
EXP-A
Plain Text
E1-B
DINOv2-kNN
EXP-B
Plain Text
E1-C1
PatchCore
EXP-C
Plain Text
E1-ZS1
AnomalyCLIP

Sau đó mới đọc:

Plain Text
RQ1
RQ2
RQ3
Chỉ khi E1 có tín hiệu

mới chạy:

Plain Text
E2
E4

sau khi biết:

Plain Text
PatchCore thắng hay không.
Quyết định cuối cùng

Nếu Andy hỏi:

"FID-013 v0.5 đã chốt được chưa?"

Ý kiến của mình:

Plain Text
YES

với 3 chỉnh sửa nhỏ:

Khóa định nghĩa Pointing Hit.
Ghi rõ Within-run AUROC baseline thay vì "A=0.612".
Thêm note rằng RQ2 là bằng chứng gián tiếp vì PatchCore và DINOv2 khác cả encoder lẫn thuật toán.

Ngoài 3 điểm này, FID-013 v0.5 đã đủ chặt để code và chạy benchmark thực tế. Quan trọng hơn, sau vòng 1 nó sẽ thực sự trả lời được câu hỏi lớn nhất của toàn bộ dự án:

"Giới hạn hiện nay nằm ở Vision Encoder của Qwen, ở thuật toán kNN, hay ở chính dữ liệu LineVue?"