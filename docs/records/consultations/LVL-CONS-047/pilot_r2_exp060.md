1. EXP-060 rubric
1. P1 — Giữ rubric hiện tại nhưng thêm 10/50 ảnh blind-first

Quan điểm

Rubric 6 số hiện tại khá tốt cho mục tiêu bàn giao:

vết thấy,
vết trúng,
nháp sai,
mask phải vẽ lại,
top‑1,
top‑3,
cờ sót vết nặng.

Nó đo đúng giá trị sử dụng thực tế hơn F1 thuần.

Vấn đề

Người chấm đã thấy nháp.

Rủi ro:

Plain Text
Automation Bias

là có thật.

Khuyến nghị

Thêm:

Plain Text
10 ảnh blind-first

trong 50 ảnh.

Người chấm:

Plain Text
vẽ trước
↓
mới mở nháp

Dùng để ước lượng thiên lệch.

Độ tin cậy: Cao

2. P1 — Giữ P/R theo thư mục khách nhưng đẩy xuống phụ lục

Quan điểm

Không nên bỏ hẳn.

Lý do

Số thư mục khách:

Plain Text
good
anomaly

vẫn hữu ích để đối chiếu lịch sử.

Nhưng:

Plain Text
113 / 128 good
có vết

nên không đủ tin cậy để làm số chính.

Khuyến nghị

Báo:

Plain Text
Appendix only

và ghi rõ:

Plain Text
for reference only

khi trình James.

Độ tin cậy: Cao

3. P0 — Nếu Stage 2 không được giữ thì dùng nguồn ô 5 là hợp lý

Quan điểm

Có.

Đây đúng tinh thần Slide 2.

Nếu:

Plain Text
MODEL_REJECTED

hoặc:

Plain Text
MODEL_INCONCLUSIVE

thì:

Plain Text
proposal source ô 5

vẫn là baseline chính thức.

Điều phải ghi

Plain Text
RF-DETR candidate
not promoted

và:

Plain Text
Proposal source remains N3 / RF-DETR tile baseline

Độ tin cậy: Cao

4. P1 — Báo theo khối, không chỉ theo ảnh

Quan điểm

Rất nên.

Hiện:

Plain Text
4 anomaly blocks

Nếu chỉ báo theo ảnh:

Plain Text
một block lớn

có thể chi phối toàn bộ kết quả.

Khuyến nghị

Báo thêm:

Plain Text
Block success rate
 
4 / 4
3 / 4
2 / 4
...

bên cạnh P/R/F1.

Độ tin cậy: Cao

2. EXP-059
5. P1 — Trình tự đúng, nhưng chuẩn bị 2 lô ngay từ đầu

Quan điểm

Trình tự hiện tại hợp lý.

Không thấy bước thừa.

Điểm cần bổ sung

Ngay khi mở lô 1:

Plain Text
50 ảnh

nên chuẩn bị:

Plain Text
50 ảnh dự phòng

cho lô 2.

Reason:

Nếu:

Plain Text
Andy chưa thấy đủ dữ liệu

sau lô 1,

pipeline không bị dừng.

Độ tin cậy: Vừa-cao

6. P1 — A1/A2/A3 gần đủ cho Phase 1A

Quan điểm

Đủ cho:

Plain Text
Pipeline validation

chưa đủ cho:

Plain Text
Deployment validation
 

Bổ sung

Ghi riêng:

Plain Text
Defect classes seen
Defect classes not seen

trong từng lô.

Hiện:

Plain Text
mold
deposit

rất khác:

Plain Text
crushed
long_scratch

Độ tin cậy: Cao

3. Hai README và FID-019
7. P1 — Không thấy mâu thuẫn lớn

Điểm cần ghi rõ:

Plain Text
GT3
=
signal only
 
I-gold
=
decision gold

để tránh nhầm.

Ngoài ra:

Plain Text
Center 1–1
 

và:

Plain Text
IoU 0.3 class-aware

phải luôn xuất hiện cùng nhau.

Độ tin cậy: Cao

4. Chỗ có thể đang sai
8. P0 — "Đơn vị vật lý"

Đây là rủi ro lớn nhất.

Hiện:

Plain Text
physical_status = unverified

Nếu chia unit sai:

Plain Text
bootstrap
KTC
I-gold
 

đều bị ảnh hưởng.

P1 — Một người cho mọi việc

Hiện cùng một người:

Plain Text
train
gold
audit
handover

Điều này không sai với pilot.

Nhưng làm tăng rủi ro:

Plain Text
confirmation bias

và:

Plain Text
consistency bias

Nên 10 ảnh blind-first trong EXP‑060 có giá trị rất lớn.

P1 — "Cả 4 trạng thái ô 16 đều là thành công"

Mình đồng ý với điều này.

Nhưng nên viết rõ:

Plain Text
Phase 1A success
≠
Model success
 

Ví dụ:

Plain Text
MODEL_REJECTED

vẫn chứng minh:

Plain Text
pipeline hoạt động đúng.
Kết luận
EXP‑059

✅ APPROVE

Gợi ý: chuẩn bị sẵn lô 2 và ghi coverage theo lớp.

EXP‑060

✅ CONDITIONAL APPROVE

Điều kiện:

Thêm 10 ảnh blind-first.
Báo số theo block anomaly.
Đẩy P/R thư mục khách xuống phụ lục.
Ghi rõ GT3 chỉ là signal, không phải decision gold.

Độ tin cậy chung: Cao.

----------

Đánh giá EXP‑060 v0.3

Mình đánh giá:

Plain Text
Mục đích sản phẩm 9.5/10
Khả năng thực thi 9/10
Độ chặt phương pháp 8/10
Rủi ro còn lại Automation bias + single-video bias

Điểm tốt nhất của EXP‑060 là cuối cùng đã đổi số chính từ metric model sang giá trị sử dụng thực tế của người dùng.

EXP‑060 thực sự đo cái gì?

Không phải:

Plain Text
F1
Recall
Precision

mà là:

Plain Text
Khách hàng nhìn kết quả có dùng được không?

Đúng với câu gốc của James:

“Visual inspection of output quality & results”

Nghĩa là:

Plain Text
Test bàn giao

không phải:

Plain Text
Benchmark model.
Điều mình rất đồng ý
1. Tách T2 và T4

Hiện:

T2 = số chính
Plain Text
Andy nhìn ảnh thật
↓
Đếm:
- n_vet
- n_trung
- n_sai
- mask phải sửa
- OBB phải sửa
- top1/top3

Đây là cách đúng.

T4 = mô tả
Plain Text
P/R theo thư mục khách

chỉ còn là số tham khảo.

Rất đúng.

Vì:

Plain Text
good folder
 

đã được chứng minh:

Plain Text
113 / 128 ảnh vẫn có vết.

Nên không thể làm KPI chính.

2. I-handover và I-gold tách nhau theo khối

Mình đồng ý.

Không có video mới nên đây là giải pháp tốt nhất hiện còn lại.

Tuy nhiên phải ghi rõ:

Plain Text
single-video acceptance

trên mọi báo cáo.

3. Không cho chỉnh pipeline sau khi xem 50 ảnh

Đây là phần mình đánh giá cao nhất.

Nếu cho phép:

Plain Text
Xem ảnh
↓
đổi threshold
↓
chạy lại
 

thì:

Plain Text
handover

mất giá trị.

Chỗ mình thấy cần sửa
P0 — Thêm blind-first mini audit

Hiện:

Plain Text
Andy mở ảnh và xem nháp luôn.

Nguy cơ:

Plain Text
automation bias

rất cao.

Mình sẽ thêm:

Plain Text
10 / 50 ảnh
↓
Andy ghi n_vet trước
↓
mới mở nháp

Không cần nhiều.

Khoảng:

Plain Text
15 phút

là đủ.

P1 — Quy tắc tot/dung_duoc/kem

Hiện:

Plain Text
0.8
0.4
1
3

đều là:

Plain Text
V3

Mình không phản đối.

Nhưng nên báo:

Plain Text
raw counts

trước.

Đừng để:

Plain Text
Tot = 60%

thành KPI duy nhất.

P1 — Theo khối quan trọng hơn theo ảnh

Vì:

Plain Text
4 anomaly blocks

nên mình sẽ bổ sung bảng:

Plain Text
Block A
Block B
Block C
Block D
 
found / missed

Đôi khi:

Plain Text
25 ảnh

trông đẹp nhưng thực ra toàn đến từ 1 block.

Điều mọi người dễ hiểu sai
EXP‑060 không phải đánh giá proposal

Nó là:

Plain Text
Acceptance test

Ví dụ:

Plain Text
N3
 
Recall = 0.23

không đồng nghĩa:

Plain Text
Pipeline bàn giao = fail.

Nếu:

Plain Text
Andy sửa
nhanh hơn đáng kể

thì:

✅ vẫn là thành công.

Đây là khác biệt giữa:

Plain Text
Research metric

và

Plain Text
Product metric.
Liên hệ với RF‑DETR tile

Hiện:

Plain Text
R0-tile
 
Recall ≈ 0.49
F1 ≈ 0.52

cao hơn rất nhiều:

Plain Text
N3
 
Recall ≈ 0.23
F1 ≈ 0.36

Nên theo mình:

Plain Text
EXP‑060

nên chạy bằng:

Plain Text
active_model
=
R1-tile (nếu ô 16 giữ model)
 
ngược lại
 
=
N3

đúng như README ghi.

Kết luận
APPROVE với một điều kiện

✅ Giữ toàn bộ thiết kế hiện tại.

➕ Thêm:

Plain Text
10 ảnh blind-first

để kiểm automation bias.

➕ Báo thêm:

Plain Text
kết quả theo anomaly block
 

ngoài kết quả theo ảnh.

Nếu thêm được hai điểm đó, mình xem EXP‑060 là một acceptance test rất hợp lý và sát mục tiêu kinh doanh nhất hiện nay của LineVue.