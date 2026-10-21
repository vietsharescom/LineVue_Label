Phản biện kết quả FID-008: Vì sao nháp tệ, và nên sửa ở đâu?
Dựa trên báo cáo LVL-RPT-020 v0.1, kết luận quan trọng nhất là: FID-008 đã chứng minh được pipeline kỹ thuật chạy xuyên suốt, nhưng cách tạo nháp hiện tại chưa tạo ra giá trị cho người gán nhãn. Hai kết quả này không mâu thuẫn nhau. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

Cần tách ba câu hỏi:
1. Đường ống có chạy đúng không? Có bằng chứng tốt: nháp được đẩy lên CVAT, người duyệt sửa, nhãn được kéo về; 3/3 mask của bài kiểm tra khứ hồi khớp pixel, checklist chặn đúng khi thiếu tag.
2. Nháp có xác định đúng vị trí và loại lỗi không? Trong lô b001, không.
3. Nháp có giúp tiết kiệm thời gian mà vẫn giữ chất lượng nhãn không? Chưa chứng minh được; kết quả hiện tại nghiêng mạnh về việc nháp làm tăng công sửa.
1. Mức độ thất bại được thể hiện trong số liệu
Nháp tự nhiên ở b001
16
trên 17 khung

Nháp được chấp nhận
0/16
Andy xoá 15, sửa 1

Mask phủ cả sợi cáp
12/16
75% nháp tự nhiên

Khung có welded trong b001
0/17
Lô toàn âm theo chuyên gia



Nguồn: LVL-RPT-020, mục 0 và 3.2–3.3. Đây là kết quả của lô nhỏ, không phải ước lượng hiệu năng tổng quát của toàn hệ thống. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx


Điểm cần nhấn mạnh: precision bằng 0 trên lô b001 không có nghĩa recall bằng 0. Vì cả 17 khung đều không có welded theo nhãn chuyên gia, lô này không thể đo khả năng tìm đúng welded trên ảnh có lỗi. Nó chỉ cho thấy mô hình tạo ra nhiều nháp welded sai trên các ảnh âm.
Ở lô p10c, 3 nháp có 0 ACCEPT, 1 EDIT và 2 DELETE; ngoài ra người duyệt ADD một annotation. Vì vậy, cả hai lô đều chưa cho thấy nháp tự nhiên được sử dụng trực tiếp mà không cần sửa đáng kể. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

2. Nguyên nhân gốc số 1: Qwen chỉ đưa một điểm, SAM 3 tự quyết định vùng mask
Đây là nguyên nhân có bằng chứng trực tiếp mạnh nhất.
Theo báo cáo, luồng tạo nháp b001 là:
Qwen3-VL-2B → 1 point → SAM 3 → mask → bounding box
Qwen không cung cấp box; box được suy ra từ mask SAM 3. Trong 16 nháp tự nhiên:
- 12 mask phủ gần như toàn bộ sợi cáp.
- Box tương ứng rộng khoảng 1.920 pixel.
- Điểm SAM 3 được ghi nhận có score 0,99.
- 4 nháp còn lại trùng với các vùng deposit, long scratch hoặc gần crushed, tức là nhầm vùng có vẻ bất thường thành welded strand. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx









Vấn đề A — Điểm không mô tả hình học của lỗi
Một điểm chỉ cho biết vị trí cần chú ý. Nó không xác định rõ chiều dài, chiều rộng, hai đầu hay đường cong của một sợi bị lỗi. Với lỗi dài, mảnh và nằm trên bó cáp nhiều sợi, điểm có thể nằm trong một vùng mà SAM 3 diễn giải thành cả sợi cáp.












Vấn đề B — SAM 3 chọn mask lớn thay vì mask đúng lỗi
Báo cáo mô tả SAM 3 chọn mask lớn nhất sau khi nhận điểm Qwen. Đây là lỗi ở cách kết hợp hai mô hình: vùng phân đoạn lớn được biến thành box lớn, dù điểm khởi đầu có thể nằm gần lỗi.



Lưu ý: hình minh hoạ ở trên chỉ giúp hình dung loại hình học của lỗi, không phải ảnh kết quả FID-008.
Score 0,99 không chứng minh mask đúng. Nó không thể thay thế kiểm tra xem mask có bao trọn đúng vùng lỗi, có phủ cả cáp hay có nhầm sang lỗi lân cận không. Pipeline hiện thiếu một cổng kiểm soát hình học đủ mạnh trước khi đưa nháp lên CVAT.
Đây cũng không phải vấn đề mới xuất hiện trong FID-008. Báo cáo ghi rõ các thử nghiệm EXP-003/008 trước đó đã quan sát hiện tượng một điểm khiến SAM 3 tô cả cáp; EXP-025 cho thấy box tốt hơn point. Vì vậy, FID-008 nhiều khả năng đã đưa một điểm yếu đã biết vào pipeline thực tế, chứ không phát hiện ra một lỗi hoàn toàn mới. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

3. Nguyên nhân số 2: Dùng Qwen 2B thay cho 4B khiến chất lượng nháp giảm
Trong lô p10c, ba nháp dùng dự đoán Qwen3-VL-4B đã lưu từ EXP-008. Nhưng b001 chỉ có dự đoán 4B ở ba khung đã dùng trước đó, nên 16 nháp tự nhiên chuyển sang Qwen3-VL-2B với point prompt. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

Báo cáo cũng dẫn lại kết quả trước đó:
Bằng chứng được báo cáo	Kết quả	Cách diễn giải
EXP-011, Qwen 4B point→box	Box F1 = 0,79 trên gold 289	Có tín hiệu rằng cấu hình 4B đáng kiểm tra tiếp
DEV20, Qwen 4B	Trúng 2/2 welded	Chỉ 2 trường hợp dương, chưa đủ để khẳng định tổng quát
Qwen 2B	Precision = 0,05	Cảnh báo mạnh về nháp sai trong đánh giá trước đó
LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx
Ba kết quả này là bằng chứng từ các lần đánh giá trước được báo cáo lại, không phải phép so sánh đối chứng trực tiếp trong FID-008. Chưa thể kết luận chênh lệch 2B–4B hoàn toàn do kích thước mô hình: cấu hình prompt, dữ liệu đầu vào và cách chuyển point thành mask cũng khác nhau.
Tuy vậy, quyết định thay 4B bằng 2B chỉ vì không có dự đoán 4B cho các khung mới đã tạo ra rủi ro chất lượng. Pipeline cần có chính sách rõ ràng khi không có dự đoán tương thích: dừng, yêu cầu xử lý thủ công, hoặc dùng một cấu hình dự phòng đã được kiểm định. Không nên mặc nhiên xem đầu ra 2B là nháp đủ tin cậy.
4. Nguyên nhân số 3: Mô hình không phân biệt được “có bất thường” với “đúng welded strand”
Bốn nháp còn lại không phủ cả cáp nhưng trùng vùng deposit, long scratch hoặc gần crushed. Điều này cho thấy vấn đề không chỉ nằm ở mask quá lớn.
Có hai nhiệm vụ khác nhau:
- Định vị: vùng nào trên ảnh đáng chú ý?
- Phân loại: vùng đó thuộc welded strand, deposit, long scratch hay lớp khác?
Qwen có thể tìm ra một vùng trông bất thường nhưng vẫn gán sai loại. Khi pipeline yêu cầu riêng lớp welded_strand, mọi bất thường khác bị coi là nháp sai.
Đây là lý do không nên dùng “đã tìm được một vùng” làm tiêu chí đủ để lưu nháp của lớp welded. Pipeline cần có khả năng từ chối khi không đủ bằng chứng về loại lỗi, thay vì buộc phải tạo annotation.
5. Nguyên nhân số 4: Lô b001 không phù hợp để đánh giá toàn diện năng lực tìm welded
Lô b001 có 17 khung và theo chuyên gia, không khung nào chứa welded. Vì vậy, đây là một phép thử âm tính hữu ích: mô hình có tránh tạo nháp welded trên ảnh không có welded không?
Kết quả là không: 16 nháp tự nhiên được tạo ra, không nháp nào đúng theo nhãn chuyên gia.
Nhưng lô này không thể trả lời:
- Mô hình có tìm được welded thật không?
- Nó bỏ sót bao nhiêu welded?
- Cấu hình mới có cải thiện recall không?
- Cách tạo nháp mới có tiết kiệm thời gian trên ảnh có lỗi không?
Để trả lời những câu hỏi đó, cần lô đo có cả ảnh dương và âm, với ảnh dương trải trên nhiều defect instance và điều kiện hình ảnh. Kết quả nên được phân tích theo từng lớp, không chỉ gộp thành một con số chung.
6. Nguyên nhân số 5: Pipeline đang thiếu cổng kiểm tra chất lượng nháp trước CVAT
FID-008 chứng minh rằng pipeline có thể đưa nháp qua CVAT và thu hồi nhãn đã duyệt đúng kỹ thuật. Nhưng việc chuyển một annotation qua lại thành công không đảm bảo annotation đó có ích.
Với kết quả hiện tại, pipeline nên kiểm tra ít nhất:
- Box không chiếm gần hết chiều rộng ảnh hoặc bao cả bó cáp một cách bất thường.
- Mask có kích thước, tỷ lệ dài/rộng và vị trí phù hợp với loại lỗi dự kiến.
- Vùng nháp có bằng chứng đủ rõ cho lớp được yêu cầu.
- Nháp không đạt điều kiện phải được đánh dấu uncertain hoặc chuyển sang vẽ thủ công, thay vì đưa ra như một đề xuất có vẻ chắc chắn.
Các điều kiện hình học cần được hiệu chỉnh bằng nhãn thật và theo từng loại lỗi. Không nên đặt một ngưỡng diện tích duy nhất cho tất cả các lớp, vì lỗi dài và mảnh có hình học khác lỗi deposit hay crushed.
Ngoài ra, báo cáo phát hiện một lỗi riêng trong inject_errors: box rộng hết khung không thể dịch chuyển nên nháp cài sai trùng với nháp thật ở khung 606. Đây là lỗi của cơ chế kiểm thử, không phải nguyên nhân chính làm 12/16 mask b001 phủ cả cáp. Tuy nhiên, nó có thể khiến phép thử khả năng phát hiện lỗi giả không đáng tin nếu chưa sửa. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx


7. Ưu tiên sửa theo mức độ ảnh hưởng
P0
Thay point bằng box khi có thể
Kiểm tra lại luồng Qwen box → SAM 3 và đo riêng hiệu quả so với point → SAM 3 trên cùng một tập ảnh. Nếu Qwen không thể tạo box đủ tin cậy, phải có phương án dự phòng rõ ràng.



P0
Chặn mask phủ cả cáp
Tạo kiểm tra hình học và cơ chế từ chối nháp. Đo tỷ lệ mask cả cáp, tỷ lệ box hợp lý và tỷ lệ nháp được người duyệt giữ lại.



P1
Không dùng 2B làm phương án thay thế chưa kiểm định
Đối chứng 2B và 4B trên cùng ảnh, cùng lớp, cùng quy trình tạo box/mask. Nếu 4B tốt hơn nhưng chậm hơn, cần đo cả thời gian và công sửa nháp.



P1
Tách đánh giá định vị khỏi phân loại
Chấm riêng: tìm được vùng lỗi, box đúng, mask đúng, class đúng và cuối cùng là nháp được chấp nhận. Điều này sẽ cho biết mô hình sai ở khâu nào.



 P2 
Đo công sửa nháp so với vẽ từ đầu
FID-008 chưa chứng minh được nháp tiết kiệm thời gian. Cần đối chứng trên cùng loại ảnh, có cả dương và âm, ghi thời gian và chất lượng nhãn cuối cùng cho cả hai cách.



Thiết kế phép thử tiếp theo
Tôi đề xuất một phép thử nhỏ nhưng có khả năng phân biệt nguyên nhân, thay vì thay đồng thời nhiều thành phần rồi không biết cải thiện đến từ đâu.
Nhánh	Cấu hình	Câu hỏi cần trả lời
A	Qwen 2B point → SAM 3	Baseline tái lập FID-008
B	Qwen 2B box → SAM 3	Chỉ đổi point thành box có cải thiện không?
C	Qwen 4B box → SAM 3	Kích thước mô hình có tạo thêm lợi ích không?
D	Box → SAM 3 + kiểm tra hình học / từ chối	Cổng lọc giảm nháp vô dụng đến mức nào?
Cả bốn nhánh phải dùng cùng ảnh, cùng nhãn tham chiếu và cùng quy tắc chấm. Bộ ảnh cần có cả welded thật lẫn ảnh không có welded, được chia theo defect instance hoặc cụm ảnh liên quan để tránh xem nhiều khung gần giống nhau như các bằng chứng độc lập.
Các chỉ số chính:
- Tỷ lệ mask phủ cả cáp.
- Box precision/recall/F1 theo tiêu chí IoU hiện hành.
- Mask IoU khi có ground truth mask.
- Tỷ lệ phân loại đúng welded và tỷ lệ từ chối.
- Tỷ lệ ACCEPT / EDIT / DELETE / ADD của người duyệt.
- Thời gian hoàn tất và chất lượng nhãn cuối cùng so với vẽ tay.
8. Kết luận phản biện
FID-008 không thất bại ở khả năng kết nối hệ thống; nó thất bại ở chất lượng của cơ chế đề xuất nhãn. Bằng chứng hiện tại chỉ ra ba vấn đề nổi bật: point prompt không đủ ràng buộc vùng phân đoạn, SAM 3 tạo mask quá rộng, và mô hình nhầm các bất thường khác thành welded strand. Việc chuyển từ Qwen 4B sang 2B ở b001 có thể làm vấn đề nặng hơn, nhưng chưa có đối chứng trực tiếp để xác định mức đóng góp.
Do đó, tôi không khuyến nghị chạy Stage 2 để huấn luyện model từ các nháp này ngay lúc này. Nên giữ nguyên thành quả kỹ thuật của FID-008, sửa nhánh tạo nháp và kiểm định nó trước. Nhãn do Andy sửa và xác nhận vẫn có thể dùng theo quy trình duyệt hiện hành; không nên coi nháp tự động bị xoá là dữ liệu huấn luyện hợp lệ.
Một giới hạn quan trọng: b001 chỉ có 17 khung và toàn âm, nên chưa thể kết luận pipeline auto-label nói chung vô dụng. Nhưng kết quả hiện tại đủ mạnh để kết luận rằng cấu hình Qwen 2B point → SAM 3 đang được dùng cho b001 chưa đạt điều kiện để làm nháp tự động hữu ích cho lớp welded strand.