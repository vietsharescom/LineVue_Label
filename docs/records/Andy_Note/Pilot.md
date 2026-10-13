FID‑006: Người sửa nhãn trong CVAT có thật sự nhanh hơn gán từ đầu không?

Nếu câu trả lời là không, toàn bộ Stage 1 mất ý nghĩa.

Tôi tập trung vào Q1, Q2, Q7, Q8, Q9 vì đó là các câu quyết định sống còn.

Q1 — Thước đo công sửa tự động
Quan điểm

Đếm:

Plain Text
Delete
Add
Edit

là cần thiết nhưng chưa đủ.

Nó đo "lượng lỗi".

Nó không đo:

Plain Text
công sửa thật
Vấn đề lớn

Hiện tại:

Plain Text
Box đúng = 211
Box thừa = 561
Box thiếu = 283
 

F1 khoảng:

Plain Text
33%
 

Nhưng:

1 box thừa:

Plain Text
Delete = 1 click

1 box lệch:

Plain Text
Resize
Drag
Zoom

có thể:

Plain Text
10–20 giây

Hai lỗi có chi phí hoàn toàn khác.

Tôi đề xuất

Ngoài:

Plain Text
delete
add
edit

ghi thêm:

Plain Text
estimated correction cost

ví dụ:

Hành động	CostDelete	1
Add	3
Edit box	2
Edit mask	5

Lúc đó mới ước lượng được:

Plain Text
review burden

Độ tin cậy:

Plain Text
Cao
 
Q2 — Một người sửa
Quan điểm

Thiết kế hiện tại tương đối đúng.

Nhưng có một lỗi lớn:

Memory effect

Nếu Andy sửa:

Plain Text
Image A

hôm nay.

3 ngày sau:

Plain Text
Image A

lại xuất hiện.

Andy sẽ nhớ.

Không còn là:

Plain Text
draft vs scratch

nữa.

Tôi đề xuất

Không dùng cùng ảnh hai lần.

Dùng:

Plain Text
Set A
Set B
``

có độ khó tương đương.

Ví dụ:

Plain Text
20 ảnh draft
20 ảnh scratch
 

Xong:

Plain Text
Đổi thứ tự

Session 2

Plain Text
20 scratch
20 draft

Độ tin cậy:

Plain Text
Cao
Q7 — Automation Bias

Đây là rủi ro lớn nhất của FID‑006.

Quan điểm

F1:

Plain Text
~30%

là quá thấp để:

Plain Text
show all labels automatically

Người dùng sẽ thấy:

Plain Text
Ồ có nhãn rồi

và:

Plain Text
nhấn Save

Trong khi:

Plain Text
53–56%

box thừa là:

Plain Text
Cả sợi cáp

Đó không phải lỗi nhỏ.

Tôi đề xuất

Phase 1 chỉ làm:

MAIN
Plain Text
Human
SUGGEST
Plain Text
ẩn mặc định

Người dùng phải:

Plain Text
bật suggestions

mới thấy.

Tránh:

Plain Text
automation bias

Độ tin cậy:

Plain Text
Cao
Q8 — "Đủ nhãn để train?"
Quan điểm

Không nên dùng số:

Plain Text
50
100
500

cố định.

Slide 2 thực ra nói:

Plain Text
Enough labels to train?

Nghĩa là:

Plain Text
đủ

bao nhiêu phải được đo.

Tôi đề xuất

Đúng với line của James:

Plain Text
Train
↓
Gold
↓
Train
↓
Gold
``

Khi:

Plain Text
Model > VLM + SAM3

trên GOLD.

Thì:

Plain Text
Stage 2

được mở.

Tôi hoàn toàn đồng ý với OPN‑02.

Q9 — Chỗ có thể sai nhất

Theo tôi đây là câu quan trọng nhất.

Quan điểm

Hiện tại:

Plain Text
F1 30–33%

không đủ bằng chứng rằng:

Plain Text
Draft

rẻ hơn:

Plain Text
Scratch

Ngược lại.

Tôi nghi ngờ:

Plain Text
long scratch
spaced
bent

đang làm:

Plain Text
review cost

cao hơn scratch.

Lý do

Box thừa:

Plain Text
561

Box đúng:

Plain Text
211

Tức là:

Plain Text
3 box sai
 

mới có:

Plain Text
1 box đúng

Đây là ngưỡng rất nguy hiểm.

Tôi nghĩ FID‑006 đang giả định:

Plain Text
Draft
=
có lợi

Nhưng số liệu hiện nay chưa chứng minh điều đó.

Điều phải đo là:

Plain Text
Time to Correct

không phải:

Plain Text
F1

Có thể:

Plain Text
F1 = 30%

nhưng:

Plain Text
tiết kiệm 40%

thời gian.

Hoặc:

Plain Text
F1 = 30%

và:

Plain Text
tốn hơn Scratch

Hiện giờ chưa ai biết.

Điểm tôi nghĩ FID-006 có thể đang sai nhất

Không phải CVAT.

Không phải SAM 3.

Không phải Qwen.

Mà là giả định ngầm:

"Có draft thì luôn tốt hơn không có draft."

Với các số hiện tại:

Plain Text
F1 ~30%
561 FP
283 FN
``

tôi chưa tin điều đó.

Và tôi nghĩ:

Q9 phải trở thành mục tiêu chính của Phase 1.

Không phải:

Plain Text
Qwen mạnh tới đâu?

Mà là:

Plain Text
Draft có thật sự giảm thời gian người gán hay không?
 

Nếu câu này là "Không", toàn bộ Stage 1 phải đổi hướng.