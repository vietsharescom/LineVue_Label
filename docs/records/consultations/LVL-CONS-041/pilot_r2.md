Cross-check cuối cho LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2 cho thấy kiến trúc hiện tại khá chặt và đã phản ánh hầu hết bài học từ EXP-041, EXP-044, EXP-046, EXP-048 và FID-017.

Đánh giá tổng thể

Mình cho:

Plain Text
Kiến trúc Stage 0 9/10
Tính thực thi 8.5/10
Quản trị dữ liệu 9.5/10
Rủi ro còn lại GT3 nhỏ + proposal recall thấp

FID-018 hiện đã chuyển từ:

Plain Text
Qwen tìm lỗi
 

sang:

Plain Text
Proposal
↓
SAM3
↓
Naming
↓
Đo công người

Điều này phù hợp với dữ liệu thực nghiệm gần đây.

Điểm mạnh nhất
1. Tách "định vị" và "gọi tên"

Đây là quyết định đúng nhất trong FID.

Hiện dữ liệu cho thấy:

Plain Text
GPT proposal

và:

Plain Text
S4 + S5 proposal

có giá trị.

Nhưng:

Plain Text
Tên lớp
 

lại rất không ổn định.

Ví dụ:

Plain Text
gouge
abrasion
scratch

được dùng rất lẫn lộn.

Việc:

Plain Text
Proposal
↓
Anchors
↓
Class ID

là hợp lý hơn rất nhiều so với:

Plain Text
Proposal + Classify cùng lúc
2. Ô 5 được định nghĩa lại

QĐ 117:

Plain Text
Good Enough
=
tiết kiệm công người

thay vì:

Plain Text
F1 > X

Theo mình đây là cách hiểu đúng của slide James.

3. GT3 v1.2 và ontology freeze

Các bước:

Plain Text
S1
S2
S3
S4
S5

đã giải quyết khá tốt rủi ro:

Plain Text
thước thay đổi
 

và:

Plain Text
lớp thay đổi

trong lúc đo.

Điểm còn yếu
1. GT3 quá nhỏ

Hiện:

Plain Text
24 ảnh
132 box

và chính FID cũng ghi:

Plain Text
KTC rộng

Điều này rất đúng.

GT3 đủ để:

Plain Text
ra quyết định pilot

Nhưng chưa đủ để:

Plain Text
khẳng định model A > model B

ở mức chắc chắn cao.

2. Recall proposal đang thấp

Các proposal hiện tại:

Plain Text
R ≈ 0.21–0.28

trên GT3.

Điều này ảnh hưởng toàn bộ Stage 0.

Nếu proposal bỏ sót:

Plain Text
70–80%

vết,

thì:

Plain Text
Naming
SAM3
OBB

đều bị giới hạn bởi proposal.

Điều mình sẽ không đổi
N0

Giữ:

Plain Text
Qwen A11_vote2

để báo cáo công bằng.

Dù hiện tại nó không còn là proposal source chính.

N2

Giữ:

Plain Text
S4 + S5 + cổng Qwen

dùng lại kết quả EXP-044.

Hoàn toàn hợp lý.

Điều mình muốn bổ sung
Về ô 5

Hiện:

Plain Text
precision không thua rõ

là một điều kiện.

Mình sẽ ghi thêm:

Plain Text
Recall phải không giảm rõ
 

vì proposal source hiện nay đang bị giới hạn recall nhiều hơn precision.

Kết luận cuối

Nếu phải duyệt FID-018 hôm nay:

✅ Mình sẽ duyệt để thực hiện.

Thứ tự mình sẽ chạy:

Plain Text
1. Khóa GT3 v1.2
2. EXP-053 phần A
3. Ô 5 (tín hiệu sớm)
4. M0 (30 ảnh thật)
5. RF-DETR 1 lớp
6. Giữ/Bỏ Stage 2

Điều mình kỳ vọng nhất không phải:

Plain Text
Qwen thắng GPT

mà là câu hỏi:

Proposal nào thực sự giúp Andy gán nhãn nhanh hơn mà không làm giảm chất lượng nhãn cuối?

Đó mới là mục tiêu mà FID-018 hiện đã mô hình hóa khá đúng