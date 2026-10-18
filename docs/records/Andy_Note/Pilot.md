Đánh giá tổng thể: kế hoạch 1a → 1b → 1c → rubric → đợt 0 → điểm niêm phong là hợp lý và đủ chặt để chạy pilot, nhưng có 5 rủi ro lớn cần vá trước khi duyệt: (1) đợt 0 quá nhỏ để kết luận về hiệu ứng hiện/ẩn nhãn, (2) chưa có đo độ nhất quán của chính người duyệt, (3) chưa quy định cách suy rộng từ mẫu nhóm sang cấp ảnh, (4) "ảnh đã lộ" chỉ là lower-bound, và (5) chưa xác định có chấm lại score sau khi làm sạch nhãn hay không.

A. Phản biện §1.4 và §1.5
Điểm	Đánh giá	Khuyến nghịKhoá vai trò trước khi xem ảnh	Đúng	Giữ nguyên
Exposed trước khi rút Gold	Đúng	Giữ nguyên
Seed cố định + hash	Đúng	Giữ nguyên
Gold tách khỏi dev/calib	Đúng	Giữ nguyên
Đợt 0 50 ảnh	Thiếu	Chỉ xem là pilot quy trình, không dùng kết luận thống kê mạnh
Hiện/ẩn nhãn gốc 25/25	Hợp lý nhưng yếu	Đo thời gian là chính, Move-rate chỉ mô tả
1 người duyệt	Rủi ro lớn	Thêm ảnh lặp ẩn danh để đo intra-rater
Uncertain có lý do	Đúng	Chuẩn hoá mã lý do U1-U5
Polygon cho anomaly	Đúng	Giữ nguyên
Điểm niêm phong	Đúng	Hash + timestamp + nhật ký tạo file
Rubric	Hợp lý	Bổ sung thư viện ví dụ dương / âm / biên
B. Trả lời 12 câu
1. Đợt 0 50 ảnh đủ không?

Trả lời ngắn: Đủ cho pilot quy trình, không đủ để kết luận chắc về tỷ lệ Chuyển.

Lý do:

Nếu tỷ lệ sai nhãn thật chỉ 3-5% thì mỗi nhánh 25 ảnh kỳ vọng:

Plain Text
25 × 5% = 1.25 ảnh

gần như không đủ để phát hiện khác biệt meaningful.

Ngược lại:

Plain Text
giây / ảnh
 

là biến liên tục nên dễ thấy hiệu ứng hơn.

Có nhiều nghiên cứu cho thấy khi người gán nhìn thấy nhãn gợi ý hoặc gợi ý từ AI sẽ bị anchoring bias và automation bias.

Khuyến nghị: coi hiện/ẩn nhãn là phép đo mô tả; chưa nên dùng để ra quyết định lớn nếu chỉ có 50 ảnh.

Mức chắc chắn: Cao.

2. Phân tầng đợt 0 thế nào?

Không nên ép:

Plain Text
31 lượt × 2 nhãn

vào 50 ảnh.

Nên:

phân tầng theo nhãn gốc
phân bổ theo lượt theo PPS (proportional to size)
bootstrap theo nhóm vật lý

vì ảnh trong cùng nhóm không độc lập.

Lấy KTC theo nhóm sẽ hợp lý hơn KTC theo ảnh.

Mức chắc chắn: Cao.

3. Gold 25% anomaly và 10% good?

Tôi thấy hợp lý.

Với:

Plain Text
84 nhóm anomaly
405 nhóm good

sẽ cho khoảng 20 anomaly groups và khoảng 40 good groups, đủ để khởi tạo Gold.

Điểm mạnh:

anomaly được lấy đậm hơn
vẫn bảo tồn phần lớn ảnh good cho memory bank

Nên giữ giới hạn:

Plain Text
≤5 ảnh/group

để tránh nhóm 79 ảnh thống trị Gold.

Đây thực chất là thiết kế giống lấy mẫu cụm 2 giai đoạn.

Mức chắc chắn: Trung bình-cao.

4. Exposed có thể làm tốt hơn?

Có.

Hiện tại mới phát hiện:

Plain Text
image_id
filename

Nên bổ sung:

perceptual hash
kiểm hash trên ảnh ghép
log CVAT
log truy cập công cụ

Tuy nhiên không thể chứng minh tuyệt đối ảnh chưa từng được xem.

Do đó nên ghi:

exposed là lower-bound, không phải bằng chứng chưa từng lộ.

Mức chắc chắn: Cao.

5. Rubric nên cấu trúc thế nào?

Nên có 4 phần:

định nghĩa Good
định nghĩa Anomaly
vùng biên
thư viện ví dụ

Framework công nghiệp thường nhấn mạnh:

defect library
visual standards
golden samples

để đảm bảo nhất quán đánh giá.

Mức chắc chắn: Cao.

6. Hỏi khách thế nào?

Nên đổi thành câu đóng.

Ví dụ:

Vết xước nhẹ nhưng không lộ sợi có được xem là lỗi không?
 □ Good □ Minor defect □ Anomaly

Thay vì:

"sước nhẹ có phải lỗi không?"

Nên gửi kèm:

2-3 ảnh đại diện
cùng mức zoom

để khách trả lời nhanh.

Mức chắc chắn: Cao.

7. Vùng biên nên làm gì?

Khuyến nghị:

Giữ quyết định chính:

Plain Text
Good
Anomaly
Uncertain

nhưng thêm tag:

Plain Text
minor_defect
borderline
hard_case

không tạo lớp chính mới.

Nếu tạo lớp mới sẽ làm thay đổi toàn bộ pipeline đánh giá.

Mức chắc chắn: Cao.

8. QC cho 1 người duyệt?

Tôi đề nghị thêm:

Ảnh lặp bí mật

Ví dụ:

Plain Text
50 ảnh thật
+5 ảnh lặp
 

Người duyệt không biết.

Sau đó tính:

Plain Text
Intra-rater agreement
Cohen kappa

Đây là cách rất phổ biến để kiểm tra sự ổn định người gán nhãn.

Ngoài ra:

tối đa 50-100 ảnh/phiên
nghỉ giữa phiên
theo dõi drift đầu/cuối phiên

Mức chắc chắn: Cao.

9. CVAT có đủ để đo thời gian?

CVAT có analytics và working-time tracking.

Tuy nhiên chính CVAT cũng lưu ý thời gian được tính từ event phía client và không nên xem là nguồn duy nhất cho năng suất.

Khuyến nghị:

dùng log CVAT
cộng thêm timestamp mở/đóng ảnh riêng

để đối chiếu.

Mức chắc chắn: Cao.

10. OOF K=5 theo nhóm?

Nên chia theo:

Plain Text
physical_group

không phải lượt.

Mục tiêu OOF là tránh rò nhóm.

Nếu bộ nhớ good bị nhiễm ảnh lỗi, hiệu năng kNN anomaly detection có thể bị giảm; đây là vấn đề contamination trong anomaly detection đã được ghi nhận rộng rãi.

Tôi khuyến nghị:

điểm niêm phong giữ nguyên
sau khi dữ liệu sạch hơn thì chấm lại phiên bản mới để so sánh

Mức chắc chắn: Cao.

11. Niêm phong điểm có đủ không?

Có.

Tôi thích:

Plain Text
chấm trước
hash
niêm phong
không mở

hơn là chờ sau đợt 0.

Vì:

chứng minh điểm được tạo trước khi người xem ảnh
giảm nghi ngờ "đã xem rồi mới chấm"

Nên lưu:

Plain Text
sha256
timestamp
commit hash
manifest

để audit.

Mức chắc chắn: Cao.

12. Nhóm lẫn nhãn nên làm gì?

Không đưa vào Gold.

Nhưng nên:

tạo danh sách review ưu tiên riêng
không trộn vào mẫu ngẫu nhiên dùng để ước lượng tỷ lệ

Tức là tách:

Plain Text
Random audit sample

và

Plain Text
Targeted investigation sample

Sẽ tránh làm lệch ước lượng.

Về thứ tự:

Plain Text
1a → 1b → 1c → rubric → đợt 0 → score

là đúng.

Tôi không đổi.

Mức chắc chắn: Cao.

Khuyến nghị cuối

Tôi sẽ duyệt chạy bước 0–3 sau khi bổ sung 4 sửa đổi nhỏ:

Thêm 5 ảnh lặp bí mật trong đợt 0 để đo intra-rater agreement.
Ghi rõ đợt 0 chỉ là pilot, không đủ để kết luận mạnh về hiệu ứng hiện/ẩn nhãn.
Chuẩn hoá lý do Uncertain thành mã (U1–U5).
Ghi rõ exposed chỉ là lower-bound, không bảo đảm ảnh chưa từng được xem.

Ngoài các điểm trên, thiết kế hiện tại nhìn chung đúng hướng, có kiểm soát rò rỉ dữ liệu tốt, Gold được bảo vệ hợp lý và cách niêm phong điểm đủ thuyết phục cho audit nội bộ.