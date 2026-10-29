E1.1 — “Đạt Slide 1” nghĩa là gì?
Chọn: B (chính) + C (phụ)

Không chọn A.

Vì sao

Slide 1 của đề bài mô tả:

Plain Text
Class definition
→ Gold
→ Zero-shot
→ Enough good?
→ YES: use draft
→ NO: human label

Nghĩa là tồn tại sẵn nhánh:

Plain Text
FAIL → Người tự gán

Do đó "đạt Slide 1" về mặt yêu cầu dự án là:

Quy trình cold-start hoạt động đúng và đưa ra quyết định đúng giữa draft hay human-label.

Không phải:

Zero-shot bắt buộc đạt chất lượng cao cho mọi lớp.

Mức chắc chắn:

V0: theo chính sơ đồ đề bài trong tài liệu.
V1: phù hợp với triết lý human-in-the-loop annotation của các hệ thống active learning công nghiệp.
Ngưỡng "đủ tốt"

Tôi không thấy nguồn chuẩn ngành nào quy định:

Plain Text
Recall >= X
Precision >= Y

cho auto-labeling.

Do đó:

V3 (đề xuất)

PASS nếu:

Plain Text
Recall ≥ 0.60
Precision ≥ 0.40

và

Plain Text
thời gian sửa nháp
<
80% thời gian vẽ tay

FAIL nếu vi phạm một trong hai.

Vì sao

Mục tiêu khách hàng là:

Plain Text
human effort reduction

không phải leaderboard.

Xếp model hiện tại
RF-DETR LineVue

Hiện:

Plain Text
R@10 = 0.52
P = 0.60

Kết luận:

Plain Text
Recall chưa đạt
Precision đạt

=> Tạm xếp:

Plain Text
INCONCLUSIVE

không phải PASS.

Lý do:

Chưa có số phút sửa nháp thực tế.

Thí nghiệm rẻ nhất

6 ảnh:

3 ảnh vẽ tay
3 ảnh sửa nháp

Andy ghi thời gian.

PASS nếu:

Plain Text
tiết kiệm ≥20%
Rủi ro nếu chọn sai

Nếu coi F1 là mục tiêu:

dễ tối ưu model
nhưng không giảm giờ công

=> khách không dùng.

E9.0 — Phương án hiện nay đã đạt đề bài chưa?
Slide 1
Chưa đạt hoàn toàn

Đạt:

✅ Có cold start

✅ Có gold

✅ Có zero-shot

✅ Có gate

✅ Có human fallback

Chưa đạt:

❌ chưa xác lập ngưỡng PASS/FAIL

❌ chưa có kết quả chứng minh Qwen tại chỗ đáp ứng yêu cầu đánh giá

❌ chưa có số đo tiết kiệm công

Slide 2
Chưa đạt hoàn toàn

Đạt:

✅ Stage 1

✅ Stage 2

✅ retrain

✅ keep/reject

✅ rollback

Chưa đạt:

❌ chưa chạy trọn một vòng thật được KEEP

❌ chưa chứng minh model mới tốt hơn gold-lock

Slide 3
Gần đạt

Đạt:

✅ GPT thử nghiệm

✅ Qwen benchmark

✅ one-user pipeline

Chưa đạt:

❌ benchmark Qwen chưa thành báo cáo khách hàng

Sửa tối thiểu
Mức 1 (tác động lớn nhất)
Bỏ gọi tên bằng ảnh mẫu

Lý do:

0,83 < 0,97 danh sách lớp cố định.

Công:

Rất nhỏ.

Mức 2
Sửa ranking

88% defect đã có proposal nhưng chỉ 31% và top-10.

Đây là nút thắt lớn nhất đang đo được.

Mức 3
P6 đo giờ công

Không có số này thì không chứng minh được giá trị khách hàng.

Mức 4
Chuẩn bị đường thay SAM 3

SAM 3 hiện chỉ dùng nội bộ.

Khuyến nghị:

vẫn dùng nghiên cứu
chuẩn bị SAM2 hoặc mask train riêng cho bản giao khách
E7.1(a) — Thứ tự P1–P7
Đánh giá

Hiện tại:

Plain Text
P1
P2
P3
P4
P5
P6
P7

khá hợp lý.

Tôi chỉ đổi nhẹ:

Plain Text
P1
P2
P3
P4
P6
P5
P7
Vì sao

Nếu P6 cho thấy:

Plain Text
sửa nháp chậm hơn vẽ tay

thì không nên tiếp tục đầu tư mạnh vào P5.

E7.1(b) — Chỉ làm được 5 việc

P3 bắt buộc.

Tôi chọn:

Giữ
Plain Text
P1
P2
P3
P6
P7
Hoãn
Plain Text
P4
P5
Vì sao

Câu hỏi khách hàng cần trả lời trước:

Plain Text
Có workflow hoạt động không?
Có tiết kiệm công không?

Không phải:

Plain Text
Model tốt thêm 3%
E7.1(c) — Tiêu chí xong
P1
Plain Text
Gold-dev
Gold-lock
 
có checksum
có quy tắc đọc
P2
Plain Text
VALID
GT3
I-gold
 
được quy về Hydro
P3

Có bảng:

Plain Text
Qwen
GPT
...

gồm:

Plain Text
Recall
Precision
VRAM
s/image
PASS/FAIL
P6

Có:

Plain Text
minutes/image

cho cả hai cách.

P7

Ít nhất:

Plain Text
1 vòng
 
Stage1→Stage2→Keep/Reject

hoàn thành.

E7.1(d) — Chia Epic

Tôi đồng ý với 6 epic.

EP1

Chuẩn lớp + nhãn

Đóng khi:

Plain Text
Hydro mapping khóa
EP2

Dataset

Đóng khi:

Plain Text
dataset freeze
EP3

Gold

Đóng khi:

Plain Text
gold-lock freeze
EP4

Stage 0

Đóng khi:

Plain Text
Qwen report
GPT report
PASS/FAIL gates
EP5

Stage 2

Đóng khi:

Plain Text
ít nhất một candidate model
được đánh giá hoàn chỉnh
EP6

Giá trị khách hàng

Đóng khi:

Plain Text
draft vs manual
đã đo được
E8 — Tổ chức dự án
Chọn: C
Plain Text
Cùng repo
Dự án mới
Vì sao

Hiện đã có:

pipeline 9 bước
626 test
hồ sơ ISO
cấu hình theo project

Tách repo sẽ làm mất nhiều giá trị truy vết.

Cấu trúc đề xuất
Plain Text
projects/
 
linevue_v1/
linevue_hydro/
 
core/
tests/
docs/
Rủi ro
Nếu chọn C

Có thể:

Plain Text
nhầm cấu hình

Giảm bằng:

Plain Text
project_id bắt buộc
Nếu chọn B

Nguy cơ:

Plain Text
mất test
mất lịch sử quyết định
sai khác code
 

Đây chính là lỗi nhóm đã gặp trước đó.

E7.2 — Điểm mù chưa thấy trong tài liệu
1. Chưa có KPI dừng gán nhãn

Thiếu:

Plain Text
khi nào đủ dữ liệu?

Hậu quả:

annotation vô hạn

Cần:

Plain Text
target boxes/class
target events/class
2. Chưa có tiêu chí khai tử lớp

Hiện:

Plain Text
cracking
corrosion
discolouration

gần như trống.

Cần quy định:

Plain Text
đã rà N ảnh
đã rà M giờ
 
→ class not observed
 
3. Chưa đo theo event

Các chỉ số hiện rất thiên:

Plain Text
frame
box

Khách bảo trì theo:

Plain Text
event

nên cần thêm:

Plain Text
event-recall
4. Chưa khóa KPI cuối

Tôi đề xuất KPI cuối:

Plain Text
Recall
Accepted draft %
Edit %
Minutes/image
Cost/image

Nếu không khóa từ đầu:

dễ tối ưu sai mục tiêu.
Kết luận ngắn
E1.1: chọn B + C, không chọn A.
E9.0: phương án hiện nay đã bám đúng 3 slide nhưng chưa chứng minh giá trị thực tế do thiếu số liệu giờ công.
Ưu tiên sửa: (1) bỏ image-naming, (2) sửa ranking, (3) đo P6, (4) chuẩn bị thay SAM3 khi bàn giao.
E8: chọn C, giữ một repo, tạo project mới linevue_hydro.
Điểm mù lớn nhất: chưa có tiêu chí dừng annotation, chưa có event-level metric, chưa có tiêu chí khai tử lớp hiếm.