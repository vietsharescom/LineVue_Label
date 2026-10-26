Nhận xét sau EXP‑053 và GT3 v1.3

Mình nghĩ chúng ta nên điều chỉnh ưu tiên.

Các số hiện tại cho thấy:

Plain Text
Naming (Anchor Bank)
 
Top‑1 ≈ 0.48
Top‑3 ≈ 0.83

đã vượt xa mức đoán ngẫu nhiên và không còn là nút thắt chính.

Trong khi:

Plain Text
Proposal tốt nhất (N3)
 
Recall ≈ 0.23

nghĩa là khoảng 3/4 defect vẫn không bao giờ đi vào pipeline.

Điều đó gợi ý rằng:

Plain Text
Proposal coverage

chứ không phải:

Plain Text
Naming

mới là nút thắt lớn nhất của Stage 0.

Về prompt hiện tại

Có một số câu có khả năng tự hạn chế model:

Plain Text
structural defect

có thể làm giảm khả năng phát hiện:

Plain Text
mold
deposit
discoloration

vì đây không phải lỗi cấu trúc.

Tương tự:

Plain Text
may need repair
 

có thể làm model bỏ qua các bất thường bề mặt.

Mình đề xuất thử một biến thể prompt trung tính hơn:

Plain Text
Find all visible defects, deterioration,
contamination, discoloration or abnormal
conditions of the conductor surface and structure.

và tránh dùng:

Plain Text
structural defect
may need repair

trong bài toán proposal.

Đề xuất ưu tiên

Proposal:

Plain Text
GPT S2
+
S4 PatchCore
+
S5 AnomalyCLIP

vẫn là hướng chính.

RF‑DETR multi-class trên:

Plain Text
112 ảnh / 679 box

nên được ưu tiên trước các thử nghiệm detector Qwen mới.

Qwen:

Không mở thêm detector zero-shot.
Chỉ giữ lại các nhánh:
Plain Text
ranking
verification
few-shot
nếu GT3 tiếp tục cho tín hiệu tích cực.

Tiếp tục phân tích:

Plain Text
mold
deposit

vì đây có vẻ là nguyên nhân lớn nhất làm Recall thấp hiện nay.

Tóm tắt một câu

Với dữ liệu hiện tại, proposal recall mới là nút thắt chính; naming bằng Anchor/RAG đã đủ hứa hẹn. Nên ưu tiên tăng coverage của proposal và mở rộng RF‑DETR Stage 2 trước khi đầu tư thêm vào Qwen detector.