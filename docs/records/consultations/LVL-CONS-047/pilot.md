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