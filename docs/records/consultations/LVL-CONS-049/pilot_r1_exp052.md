Đánh giá EXP‑052 v1.2 (D2 Naming)
Điểm mới đáng chú ý
RF‑DETR R1‑tile hiện là proposal source chính (QĐ 152), nhưng:
VALID: R≈0.52, P≈0.59
GT3: R≈0.45, P≈0.48
E2 cross‑validation: R≈0.55, P≈0.41 turn444search4
E1 cho thấy:
~85% vết đã có proposal khớp ở đâu đó
chỉ ~52% lọt top‑10
nt thắt nghiêng về ranking/scoring, không hoàn toàn là detection. turn444search4
D2 cho thấy:
Naming hiện chưa thắng baseline mạnh
Top‑3 cao nhưng không có niều giá trị phân biệt
Top‑1 ≈ 0.43 là điểm cần nhìn. turn444search4
D9 đã xong về mặt pipeline engineering.
D5, D3, E1, E2 đang là các quyết định chiế lược tiếp theo. turn444search4

Mình sẽ chờ 2 file còn lại rồi mới làm:

đối chiếu chéo giữa RPT‑033, RPT‑034 và reprt_v0.7,
tìm mâu thuẫn,
xác định nút thắt thật,
đề xuất roadmap tối ưu tiếp theo,
trả lời Q1–Q9 ở mức tư vấn kỹ thuật.


Đây là một kết quả âm nhưng cực kỳ giá trị, vì lần đầu tiên nhóm kiểm được giả thuyết:

"Anchor Bank + DINO + Logistic có thực sự giải quyết được bài toán gọi tên lỗi hay không?"

Câu trả lời hiện tại là:

Chưa. Ít nhất chưa tốt hơn đáng kể so với baseline đơn giản.

1. Phát hiện lớn nhất
Kết quả cũ (EXP‑053)

Trước đây:

Plain Text
Top‑1 = 0.48
Top‑3 = 0.80

trên GT3.

Lúc đó ai cũng dễ kết luận:

Anchor Bank đang hoạt động tốt.

Kết quả mới (EXP‑052)

Khi:

bỏ hoàn toàn ảnh VALID khỏi Anchor Bank,
dùng leave-one-video-out để chọn cấu hình,
đo trên VALID thực,

thì:

Plain Text
Top‑1 = 0.427

và:

Plain Text
Baseline lớp đông nhất = 0.38

Chênh lệch:

Plain Text
+0.03 đến +0.05

rất nhỏ.

=> Đây là kết quả quan trọng nhất.

2. Top‑3 hiện gần như vô nghĩa

Đây là phát hiện rất mạnh của báo cáo:

Plain Text
Top‑3 = 0.83

nghe có vẻ đẹp.

Nhưng:

Plain Text
Mốc 3 lớp đông nhất
≈ 0.94 – 0.97
 

Nghĩa là:

Nếu luôn trả:

Plain Text
crushed
long_scratch
mold

thì đã gần thắng rồi.

Do đó:

Top‑3 hiện không còn là thước đo phân biệt tốt.

Mình hoàn toàn đồng ý với kết luận này.

3. Vấn đề không nằm ở box

Đây là phát hiện rất quan trọng.

Báo cáo đo trên:

(a)
Plain Text
RF‑DETR proposal đúng chỗ

và

(b)
Plain Text
Box Andy

Kết quả:

Plain Text
Top‑1 ≈ 0.43

và:

Plain Text
Top‑1 ≈ 0.40

gần nhau.

Điều đó chứng minh:

Naming hiện tại không yếu vì proposal lệch.

Mà yếu từ chính:

Plain Text
Feature Space
4. DINO hiện chưa tách được lớp

Mình cho đây là kết luận kỹ thuật mạnh nhất:

Các lỗi chính:

Plain Text
mold
long_scratch
crushed

đang lẫn vào nhau.

Ví dụ:

Plain Text
mold
→ long_scratch
 
crushed
→ other
 
long_scratch
→ other

là các lỗi nhầm chính được báo cáo.

=> DINO feature hiện tại chưa đủ phân tách taxonomy LineVue.

5. Ý nghĩa với Pipeline

Hiện tại pipeline:

Plain Text
RF‑DETR
↓
Box
 
SAM3
↓
Mask
 
DINO Naming
↓
Top‑3

đang bị hiểu quá lạc quan.

Sau D2:

Đúng hơn là:
Plain Text
RF‑DETR
✓
 
SAM3
✓
 
Naming
?
6. Có nên tiếp tục đầu tư Naming không?
Không phải lúc này

Mình đồng ý với đề xuất của báo cáo:

Dùng danh sách lớp cố định cho D3 thay vì tiếp tục đầu tư naming.

Lý do:

Hiện:

Plain Text
Proposal Recall ≈ 0.45–0.55

trong khi:

Plain Text
Naming Top‑1 ≈ 0.43

Nút thắt lớn hơn vẫn là proposal.

7. Việc nên làm tiếp
Ưu tiên 1
D3 (micro‑pilot)

Đây là phép thử quan trọng nhất.

Mục tiêu:

Plain Text
Good Enough ?
 

không phải:

Plain Text
Top‑1 ?
 
Ưu tiên 2
E3 (rà lại FP)

CA‑067 vừa chứng minh:

Plain Text
53 ảnh cũ
↓
+198 box

được thêm vào sau rà soát.

Có nghĩa là rất nhiều:

Plain Text
FP hiện nay

có thể là:

Plain Text
Gold miss
Ưu tiên 3
R8 thật sự

Leave‑one‑run‑out cho Naming.

Chỉ khi đó mới biết:

Plain Text
0.43

là hiệu năng thật hay vẫn còn bias.

Đề xuất cụ thể
Ngay bây giờ

✅ Dùng:

Plain Text
Danh sách lớp cố định

cho:

Plain Text
D3
EXP‑057
Hoãn
Plain Text
RAG
Anchor tuning
Qwen naming
GPT naming
Mở lại khi
Plain Text
Top‑1 > Majority + 0.10

hoặc có bằng chứng rõ hơn.

Kết luận cuối

EXP‑052 v1.2 bác bỏ phần lớn kết luận lạc quan từ EXP‑053 về phần gọi tên. Khi loại bỏ same‑video bias và khóa cấu hình trước khi chấm, Top‑1 chỉ còn khoảng 0.43 và gần với baseline lớp đông nhất. Điều này cho thấy DINO + Logistic hiện chưa phân biệt tốt các lớp LineVue. Ở thời điểm này, Naming chưa đủ mạnh để trở thành trọng tâm phát triển. Ưu tiên nên chuyển sang D3 (Good Enough), E3 (rà FP/nhãn thiếu) và tiếp tục cải thiện proposal/ranking hơn là đầu tư thêm vào module gọi tên.