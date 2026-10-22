LVL-CONS-039 — Tư vấn kỹ thuật độc lập cho LineVue
Khuyến nghị: phê duyệt có điều kiện
Kết luận: Tôi nghiêng về phương án phát triển local anomaly proposal và Stage 2 supervised song song, đồng thời xây dựng thước đánh giá độc lập ngay từ đầu. Andy đúng khi yêu cầu hiểu bản chất từng họ thuật toán trước khi cải thiện; Claude đúng khi cho rằng không thể dùng Gold v1 để tuyên bố model vùng nóng đã vượt GPT.

Tuy nhiên, cả hai đang đánh giá hơi thấp một vấn đề quan trọng hơn: chưa có định nghĩa lỗi và tiêu chuẩn xác minh đầy đủ từ chuyên gia cáp. Đây là rủi ro đối với cả nhãn huấn luyện lẫn Gold cuối, đặc biệt là spaced_strand.
I. Kết luận từ dữ liệu hiện có (§1.3–§1.6)
GPT S2
0,441
F1 trên Gold v1

Local Qwen tốt nhất
0,194
F1 trên Gold v1

GPT + heatmap top 3
0,576
F1 dev, lệch nguồn Gold


Đã chứng minh tương đối chắc
- Trên đường A3 giống nhau, GPT tìm được 62 vết so với 17 của Qwen. Đây là bằng chứng tốt rằng khác biệt năng lực model có ảnh hưởng lớn đến recall.
- Cấu hình GPT S2 tạo ít proposal hơn G3 nhưng precision cao hơn rất nhiều. Toàn bộ cấu hình ảnh + prompt + hậu xử lý ảnh hưởng mạnh đến chất lượng.
- Qwen3-VL-4B zero-shot không đạt cổng P ≥ 0,5 và R ≥ 0,3 trong 13 cấu hình đã thử. Dừng nhánh tối ưu này là hợp lý.
- Trên Gold v1, GPT + heatmap top 3 cải thiện F1 từ 0,441 lên 0,576. Đây là kết quả phát triển có thiên lệch, chưa phải xác nhận độc lập.
Chưa chứng minh
- Heatmap local tốt ngang hoặc hơn GPT trên dữ liệu mới.
- RF-DETR huấn luyện trên LineVue có thể đạt F1 ≥ 0,44 với 56 nhãn đã duyệt hiện tại.
- Các nhãn good/anomaly của khách có thể chuyển trực tiếp thành ground truth cấp vết.
- SAM 3 có thể tạo mask đáng tin cậy cho mọi loại lỗi.
- Bất kỳ nguồn proposal nào hiện tại giúp người duyệt tiết kiệm thời gian so với vẽ từ đầu.
Điểm cần sửa trong cách đọc số: Gold v1 có 126/188 vết chỉ đến từ heatmap. Điều này làm phép đánh giá nghiêng về nguồn heatmap, nhưng không cho phép định lượng chính xác mức thổi phồng. Đồng thời, 20/25 ảnh khách gắn Good trong tập chấm có vết không đồng nghĩa tỷ lệ nhãn Good sai của toàn bộ 526 ảnh kho là 80%: tập chấm có thể được chọn không đại diện.
II. Phản biện Andy và Claude (§1.7)
Ý	Quyết định	Lý do
A1 — Gold vẽ mù dễ sai	Sửa	Đúng rằng người không chuyên có thể bỏ sót. Nhưng dùng AI để tạo Gold ngay từ đầu cũng tạo thiên lệch nguồn. Nên dùng hai bước độc lập và chuyên gia kiểm tra mẫu khó.
A2 — Cải thiện local trước rồi mới làm thước	Không đồng ý thứ tự	Có thể cải thiện ngay trên dev, nhưng thước độc lập phải được thiết kế song song, trước khi lựa chọn cấu hình cuối.
A3 — Phân biệt nguồn học của từng họ	Đồng ý	Đây là yêu cầu đúng. Phải kiểm cả dữ liệu thực tế được dùng khi inference, không chỉ tên thuật toán.
C1 — Một lớp defect; sai số người vẽ ngẫu nhiên	Sửa	Một lớp là đủ cho localization tổng thể, nhưng lỗi người vẽ không nhất thiết ngẫu nhiên; có thể bỏ sót có hệ thống các vết mờ và khe sợi.
C2 — Heatmap bị thiên lệch Gold	Đồng ý	126/188 vết do nguồn đang được chấm đề xuất; không thể lấy F1 dev làm bằng chứng xác nhận.
C3 — Stage 2 supervised là hướng local chính	Đồng ý có điều kiện	Là hướng đáng ưu tiên dài hạn, nhưng chưa có đủ nhãn và chưa có bằng chứng trên LineVue.
C4 — GPT tạo nháp, người sửa, train và dựng Gold song song	Đồng ý, cần bổ sung	Phải kiểm tra vết bị GPT bỏ sót, tách dữ liệu theo video/cáp và giữ lô nhãn độc lập với Gold.
C5 — Kho good thuộc train, không dùng Gold	Đồng ý theo mô tả code	Không có dấu hiệu rò dữ liệu trực tiếp vào kho; vẫn phải kiểm tra trùng đơn vị vật lý và thiên lệch chọn Gold.
C6 — Detector không train trên tập chấm	Đồng ý	Đây là quy tắc bắt buộc, kể cả với crop, tile, pseudo-label và synthetic.
C7 — Sạch kho, ngưỡng chung, box sát	Đồng ý có điều kiện	Cơ chế hợp lý, chi phí thấp; nhưng kho sạch có thể nhỏ, ngưỡng chung có thể không ổn định giữa các video, và SAM 3 không tự sửa được box sai.

Phán quyết bất đồng: Andy đúng về việc đổi thuật toán và kiểm nguồn dữ liệu. Claude đúng về yêu cầu kiểm chứng độc lập và hướng supervised. Cả hai nên thống nhất rằng không cần chờ Gold hoàn hảo để nghiên cứu, nhưng không được chốt model dựa vào Gold có thiên lệch nguồn.
III. Q1 — Xếp hạng đường local có khả năng đạt GPT S2
Xếp hạng dưới đây là nhận định kỹ thuật dựa trên số liệu LineVue, không phải xác suất thành công đã đo.
Hạng	Phương án	Công ước tính	Khả năng	Tin cậy
1	Kết hợp supervised detector + anomaly proposal	7–12 ngày công, sau khi có nhãn	Cao nhất về dài hạn	Vừa
2	Anomaly proposal cải thiện: kho sạch, ngưỡng chuẩn hóa, box sát	3–5 ngày công	Tốt nhất để thử ngay	Vừa
3	RF-DETR Small một lớp trên nhãn LineVue	5–8 ngày công + thời gian gán nhãn	Có tiềm năng vượt GPT	Vừa
4	Detector few-shot/open-vocabulary	2–4 ngày công pilot	Chưa có tín hiệu tốt từ dataset công khai	Thấp–vừa
5	VLM local lớn hơn/khác họ	3–7 ngày công, rủi ro VRAM	Không ưu tiên	Thấp

Công ước tính là ngày công kỹ thuật, không phải thời gian GPU; các công việc có thể chồng lấp.

Khuyến nghị: Không nên buộc chọn giữa anomaly detection và RF-DETR. Chúng giải quyết hai bài toán khác nhau. Anomaly detection tìm vùng khác bình thường, kể cả chưa biết tên lỗi. RF-DETR học phân biệt các vùng đã được xác minh và có thể loại nhiều proposal giả.

Nguồn tham khảo có thật: PatchCore — Roth et al., CVPR 2022 mô tả bộ nhớ đặc trưng patch bình thường; RF-DETR — Roboflow, ICLR 2026 cung cấp detector fine-tuning, các bản Small thuộc nhánh Apache 2.0. Các công trình này chứng minh khả năng của thuật toán trong các benchmark của chúng, không chứng minh kết quả LineVue. 

Open Access CVF
+1



Phương án triển khai tôi ưu tiên
- Ngắn hạn: DINOv2/PatchCore sạch kho + hiệu chỉnh ngưỡng + giữ GPT S2 làm baseline.
- Trung hạn: RF-DETR Small một lớp defect, huấn luyện trên nhãn đã duyệt.
- Dài hạn: RF-DETR + anomaly proposal có kiểm soát; chỉ giữ fusion nếu thực sự tăng chất lượng hoặc giảm công sửa.
Không nên đặt mục tiêu phải đạt F1 0,44 ngay với 56 nhãn hiện tại. Đây là số nhãn quá ít để dự đoán đáng tin hiệu quả supervised trên LineVue.
IV. Q2–Q3 — Thước đo độc lập và Gold
Q2. Làm thuật toán trước hay làm Gold trước?
Trả lời: Làm song song. Tin cậy: cao.

Gold v1 tiếp tục là tập phát triển, nhưng không được dùng để xác nhận thành công cuối. Có thể thử kho sạch, ngưỡng chung, NMS, RF-DETR trên tập này mà không cần chờ Gold mới.

Tôi không khuyến nghị dùng phép chấm “loại trừ nguồn” làm kết luận chính. Nếu loại tất cả vết do heatmap tạo ra, sẽ loại cả nhiều vết thật; khi đó lại tạo thiên lệch ngược có lợi cho GPT. Trọng số theo nguồn cũng không giải quyết được các vết mà mọi nguồn đều bỏ sót, vì chúng hoàn toàn không được quan sát.

Các phép chấm theo nguồn chỉ hữu ích như sensitivity analysis, không thay thế được Gold độc lập.
Q3. Gold thế nào khi Andy không phải chuyên gia?
Trả lời: Gold hai giai đoạn, một lớp defect cho localization, cộng adjudication có kiểm soát. Tin cậy: cao về thiết kế, vừa về số mẫu.

Tôi đề xuất:
1. Chọn ảnh từ các video/cáp không có trong train, kho good hoặc tập dev; giữ nguyên danh sách và tiêu chí chọn trước.
2. Andy xem ảnh ở độ phân giải gốc, có thể zoom, vẽ mọi vùng nghi lỗi mà không thấy bất kỳ proposal nào.
3. Lưu bản blind_v1 bất biến.
4. Một nguồn trợ lý ngoài cuộc so đưa thêm ứng viên; Andy xét từng vùng, không thấy tên nguồn. Nếu cần, thêm nguồn từ tất cả các thí sinh sau khi predictions đã khóa và đánh giá bằng cùng quy trình adjudication.
5. Đánh dấu vùng chắc chắn, nghi ngờ và không thể quyết định; vùng bất định có quy tắc ignore định trước, không ép gán nhãn.
6. Khóa gold_final, ghi provenance và không thay đổi theo kết quả model.
Một lớp defect đủ để so P/R/F1 định vị không xét lớp, nhưng chưa đủ để xác định đúng tất cả lỗi kỹ thuật. Với spaced_strand, cần định nghĩa của chuyên gia hoặc ít nhất quy tắc hình học rõ ràng.
Bao nhiêu ảnh là đủ?
Không thể xác định chính xác từ F1 0,44 và 0,58 đơn lẻ. Cần biết số vết/ảnh, tương quan giữa các frame, phương sai theo video và độ trùng TP giữa hai hệ thống.

Đề xuất thực dụng:
Quy mô	Mục đích
30–50 ảnh	Pilot để ước lượng phương sai, lỗi quy trình
80–120 ảnh	Tập kiểm chứng bước đầu nếu có đủ video/cáp độc lập
150–250 ảnh	Mức nên cân nhắc nếu cần phân biệt chênh lệch F1 nhỏ hoặc nhiều lớp

Đây là ước lượng lập kế hoạch, không phải phép tính power. Nếu 100 ảnh đều từ một video, kích thước mẫu độc lập vẫn rất thấp.

Cần bootstrap theo video/cáp; tính KTC cặp của ΔF1, đồng thời đo precision, recall và FP/Good. Nếu Gold mới được dùng để chọn top 1 hay top 3, nó không còn là final độc lập cho lần chọn đó.
V. Q4–Q4b — Cải thiện bản đồ bất thường
Q4. Nên cải thiện như thế nào?
Quan điểm: Giữ DINOv2-kNN và PatchCore làm hai baseline chính; chưa thêm model mới trước khi sửa dữ liệu và ngưỡng. Tin cậy: vừa.

Vấn đề hiện tại là phương pháp biến heatmap thành box chưa phù hợp với ảnh Good và vết nhỏ.
Thay đổi	Tác động mong đợi	Cách kiểm chứng
Thay phân vị 95 từng ảnh bằng ngưỡng hiệu chỉnh	Giảm proposal bắt buộc trên ảnh Good	FP/Good, recall
Chuẩn hóa điểm theo video/cáp nếu cần	Giảm biến thiên ánh sáng và nền	KTC theo video
Giảm bước không gian của heatmap	Định vị vết nhỏ chính xác hơn	Recall theo kích thước
Hợp nhất vùng nóng đa tỷ lệ	Giữ vết dài/mảnh và vết nhỏ	IoU 0,3/0,5
Dùng SAM 3 để tinh chỉnh vùng	Có thể cải thiện mask và box	IoU box trước/sau, mask Dice
Giới hạn proposal top K	Kiểm soát công duyệt	Recall@K, FP@K

Lưu ý kỹ thuật quan trọng: Không nên áp dụng một ngưỡng chung trực tiếp lên điểm DINOv2, PatchCore và AnomalyCLIP vì thang điểm khác nhau. Mỗi nguồn cần hiệu chỉnh riêng, tốt nhất trên tập normal đã xác minh và tách khỏi tập chấm.

Có thể thử top K sau khi đã qua ngưỡng tuyệt đối. Khi ảnh thực sự lành, hệ thống phải được phép trả 0 proposal.
Thuật toán nào nên thử tiếp?









PatchCore + DINOv2-kNN

Đã có kết quả LineVue và không cần nhãn vết. Đây là hai lựa chọn hợp lý nhất để tối ưu ngay. Nhưng chúng không nhất thiết độc lập: cả hai đều so đặc trưng patch với dữ liệu tham chiếu.












EfficientAD

Đáng làm pilot nếu cần tốc độ local và đủ ảnh normal sạch. Thuật toán student–teacher được công bố tại WACV 2024, nhưng chưa có bằng chứng nó vượt PatchCore trên LineVue. 

Open Access CVF















Nhánh hình học kết cấu sợi

Dành riêng cho spaced_strand: phân tích hướng sợi, tính tuần hoàn, khe hở và gián đoạn cấu trúc. Đây là đề xuất nghiên cứu, chưa được chứng minh.



AnomalyCLIP vẫn nên giữ làm đối chứng zero-shot. Công trình AnomalyCLIP, ICLR 2024 sử dụng học prompt về normality/abnormality từ dữ liệu nguồn, không phải bộ nhớ ảnh Good của LineVue. 

ICLR Proceedings



Q4b. Làm sạch kho Good thế nào?
Tin cậy: cao về việc cần audit; vừa về phương pháp tốt nhất.

Tôi không khuyên xóa ngay 80% kho dựa vào tỷ lệ 20/25 trong tập chấm. Trước hết lấy mẫu ngẫu nhiên khoảng 60–100 ảnh trong 526 ảnh, phân tầng theo video/cáp, và audit ở độ phân giải đủ để thấy vết.

Nên so sánh ba kho:
- B0: Kho hiện tại 526 ảnh khách gắn Good.
- B1: Kho ảnh normal đã xác minh, dù nhỏ hơn.
- B2: Kho B1 kết hợp lọc patch nghi bất thường, có kiểm soát.
Cần lưu ý rằng loại patch có điểm bất thường cao dựa trên chính mô hình đang huấn luyện có thể xóa mất những cấu trúc bình thường hiếm gặp. Vì vậy B2 là một thí nghiệm, không phải mặc định tốt hơn B1.

Đối với nhiều video, nên đánh giá cả kho normal toàn cục và kho normal theo miền quay. Kho theo video có thể phù hợp ánh sáng hơn, nhưng dễ che mất lỗi lặp lại trong cùng video.

Ưu tiên kiểm chứng: B0/B1/B2 × ngưỡng phân vị từng ảnh/ngưỡng tuyệt đối đã hiệu chỉnh, trước khi đầu tư thêm kiến trúc anomaly detection.
VI. Q5 — Stage 2: cần bao nhiêu nhãn để RF-DETR đạt GPT?
Quan điểm: Không thể suy ra một ngưỡng nhãn cố định từ Hydro sang LineVue. Tin cậy: cao.

Trên dataset công khai, 311 box giúp RF-DETR đạt F1 tương đương GPT, và 2.418 box giúp đạt F1 cao hơn. Đây là bằng chứng khả thi cho miền dữ liệu đó, không phải đường cong học của LineVue.

Tôi đề xuất các mốc thu thập dữ liệu để đo learning curve, không coi là cam kết hiệu quả:
Mốc nhãn đã duyệt	Mục đích
Hiện tại ~56	Smoke test train/inference, phát hiện lỗi pipeline
150–250	Baseline một lớp defect, đánh giá lỗi phổ biến
400–600	Đo learning curve và hiệu quả bổ sung ảnh khó
800–1.200	Kiểm tra khả năng vượt GPT và độ ổn định giữa video/cáp

Ưu tiên số ảnh và đơn vị vật lý đa dạng, không chỉ số box. 600 box từ một video có thể kém hữu ích hơn 200 box từ nhiều cáp, ánh sáng và điều kiện khác nhau.

Để giảm sao chép thiên lệch GPT:
- Một phần ảnh phải được người duyệt rà soát không có proposal.
- Phần còn lại có thể dùng S2 và vùng nóng làm gợi ý, nhưng mọi box train phải được xác minh.
- Ghi riêng nguồn proposal và vết người thêm.
- Chủ động lấy mẫu ảnh khó, ảnh nhiều vết, ảnh Good và những nơi các model bất đồng.
- Khi đánh giá supervised, phân tích recall riêng nhóm vết chỉ do người vẽ hoặc anomaly proposal tìm ra.
Không gọi việc này là knowledge distillation thuần túy. Đây chính xác hơn là human-verified pseudo-labeling / teacher-assisted supervised learning, vì nhãn cuối được người sửa và bổ sung.

Với RTX 2060 6 GB, nên bắt đầu RF-DETR Small ở resolution mặc định hoặc cấu hình tiết kiệm bộ nhớ, batch nhỏ, mixed precision và gradient accumulation khi cần. Nếu vẫn không đủ VRAM, thử detector nhẹ hơn. Không nên nâng resolution trước khi baseline hoạt động ổn định.
VII. Q6 — spaced_strand: bài toán cần tách riêng
Nguồn Gold v1 của spaced_strand
34/36
Vết đến từ anomaly proposal, không phải nguồn xác nhận độc lập.

Quan điểm: Không loại spaced_strand khỏi phạm vi an toàn, nhưng tạm loại khỏi kết luận thành công theo lớp cho đến khi có định nghĩa và thước phù hợp. Tin cậy: cao.

Ba việc cần làm:
1. Chốt định nghĩa: Khi nào khe giữa sợi là bất thường? Độ rộng, chiều dài, thay đổi so với chu kỳ sợi bình thường, hay mức độ nghiêm trọng nào? Cần chuyên gia cáp xác minh một tập ví dụ.
2. Chốt quy tắc annotation: Box bao toàn bộ đoạn khe bất thường hay chỉ đoạn nặng nhất? Vết kéo dài qua nhiều tile có phải một instance không?
3. Chốt phép đo bổ sung: Bên cạnh box IoU 0,3, dùng centerline overlap, khoảng cách đường tâm hoặc điểm nằm trong vùng có dung sai. Không thay IoU chính sau khi xem kết quả model.
Nếu dùng một box rộng bao cả dải sợi, model có thể đạt IoU nhưng không chỉ ra đúng khe. Ngược lại, một box rất mảnh có thể bị phạt nặng vì lệch vài pixel. Đây là lý do cần thước hình học riêng.

Nhánh xử lý hướng sợi và phân tích tính tuần hoàn đáng thử sau khi có khoảng 20–30 ví dụ được chuyên gia xác nhận, gồm cả khe bình thường và bất thường. Con số này chỉ là quy mô pilot đề xuất.
VIII. Q7 — Vì sao SAM 3 trên crop lại kém?
Quan điểm: Chưa xác định nguyên nhân duy nhất; biến dạng tỉ lệ ảnh là giả thuyết đáng kiểm tra đầu tiên. Tin cậy: vừa.

Nếu bộ xử lý ép mọi ảnh về 1008 × 1008 không giữ tỉ lệ, crop dài và hẹp có thể bị kéo méo hình học của sợi. Ngoài ra còn các yếu tố: kích thước box tương đối trong ảnh, context bị mất, prompt coordinates, padding và cách nội suy mask.

Thử nghiệm nên cố định cùng box và cùng tập ảnh, so:
Cấu hình	Kiểm tra
M0 — Full-frame	Baseline hiện tại
M1 — Crop chữ nhật + resize	Tái lập kết quả kém
M2 — Crop vuông 6× box + letterbox	Giữ tỉ lệ, giữ context
M3 — Crop vuông 3× box + letterbox	Kiểm tra mức context
M4 — Crop vuông 6× + box prompt chuẩn hóa	Kiểm tra lỗi transform

Đo mask IoU/Dice trên cùng vết, chia theo kích thước và loại lỗi, đồng thời kiểm tra sai lệch tọa độ sau khi đưa mask về ảnh gốc.

Không chuẩn hóa crop 6× ngay. Kết quả 0,559 trên 976 vết và fine-tune decoder 0,441→0,663 của thành viên nhóm thuộc miền dữ liệu khác, chưa được xác minh độc lập trong CONS-039. Nó là giả thuyết tốt để thử, không phải tiêu chuẩn đã được chứng minh trên LineVue.
IX. Kiểm tra bảng họ thuật toán §1.5b
Bảng hiện tại nhìn chung đúng về phân loại lớn, nhưng cần sửa một số điểm.
Họ	Điểm cần sửa/bổ sung	Ưu tiên LineVue
PatchCore, DINOv2-kNN	DINOv2 là backbone đặc trưng; kNN/memory bank mới là cơ chế anomaly. Kho Good bẩn ảnh hưởng trực tiếp.	P0
EfficientAD	Không chỉ là so patch với kho; dùng student–teacher học trên normal và có thành phần xử lý bất thường logic.	P1
AnomalyCLIP	Không hoàn toàn “không học dữ liệu bất thường”; đã học khả năng nhận diện anomaly từ miền nguồn.	P0 đối chứng
GPT, Qwen VLM	Prompt, crop, tokenization ảnh và khả năng xuất nhiều box đều ảnh hưởng. Không nên coi toàn bộ VLM là một họ có hành vi giống nhau.	GPT P0; Qwen dừng
RF-DETR, YOLO	Có thể khởi tạo pretrained rồi fine-tune trên nhãn LineVue; không nhất thiết học từ đầu.	P0
Grounding DINO, OWLv2	Open-vocabulary detection khác few-shot prototype; nên tách thành hai hàng.	P2
Patch-level few-shot anomaly	Dùng vài mẫu normal/anomaly được xác minh, không cần detector đầy đủ.	P1
Student–teacher / feature distillation	Học biểu diễn normal hoặc nhãn hỗ trợ; có thể nhẹ hơn detector lớn.	P1
Geometry / periodicity anomaly	Học hoặc ước lượng hướng, chu kỳ sợi, sai lệch khe.	P1 riêng spaced_strand
Temporal consistency từ video	Khai thác các frame liên tiếp, gom cùng vết qua thời gian.	P1 khi có metadata

Điểm bị bỏ sót đáng chú ý nhất là video. LineVue không phải tập ảnh độc lập tự nhiên; các frame trích từ cùng một sợi cáp có thể nhìn thấy cùng vết nhiều lần. Temporal fusion có thể tăng độ tin cậy hoặc giảm false positives, nhưng phải kiểm tra khả năng liên kết cùng một lỗi qua frame và tránh đếm trùng.
X. Lộ trình 3 tuần đề xuất cho LVL-CONS-039
Đây là kế hoạch thực hiện đề xuất, không phải thí nghiệm đã chạy. Các cổng cần được Andy duyệt và khóa trước.
Thời gian	Công việc	Sản phẩm và tiêu chí
Tuần 1	Chốt rubric defect/uncertain; chia tập theo video/cáp; audit 60–100 ảnh kho Good; tạo pilot Gold blind 30–50 ảnh	Rubric, exposure ledger, baseline blind, số normal xác minh
Tuần 1–2	Song song thử B0/B1/B2, ngưỡng chung, top K; kiểm SAM crop vuông; thu nhãn LineVue train	Bảng FP/Good, recall@K, F1 dev, mask IoU; không dùng Gold final để chọn
Tuần 2	RF-DETR Small một lớp; so với detector nhẹ nếu cần; tiếp tục thu nhãn	Train/inference chạy được trên 6 GB; learning curve đầu tiên
Tuần 3	Khóa 2–3 cấu hình: GPT S2, local anomaly cải thiện, local RF-DETR/fusion nếu sẵn sàng; kiểm độc lập một lần	P/R/F1 IoU 0,3, KTC cặp theo video, FP/Good, thời gian duyệt
Cuối tuần 3	Quyết định keep/reject	Không hạ GP5; chọn model chỉ khi có bằng chứng và chi phí vận hành chấp nhận được

Cổng chốt trước
- Đủ điều kiện đưa nháp Stage 1: P ≥ 0,5 và R ≥ 0,3 theo quy tắc GP5 hiện hành, bao gồm cách xử lý KTC đã được duyệt.
- Đủ điều kiện tuyên bố vượt GPT: ΔF1 dương trên tập độc lập, KTC 95% cặp không chứa 0; không làm tăng FP/Good hoặc công duyệt đến mức không chấp nhận được.
- Không đủ bằng chứng: Nếu mẫu quá ít, nhãn bất định nhiều hoặc KTC rộng, ghi INCONCLUSIVE, không tự đổi ngưỡng.
- Stage 2: Có thể tiếp tục train ngay cả khi chưa đạt GP5; chỉ việc sử dụng model làm nguồn nháp chính thức mới phải qua cổng.
XI. Những chỗ LineVue có thể đang sai
P0 — Gold thiếu vết có hệ thống. Chỉ 2/188 vết được người tự bổ sung. Có thể cả GPT và heatmap đều đang được đánh giá trên tập chưa đầy đủ.



P0 — Nhầm anomaly với defect. Một vùng khác kết cấu bình thường chưa chắc là lỗi kỹ thuật cần sửa hoặc cần báo khách hàng.



P0 — Sai đơn vị độc lập. Bootstrap theo đơn vị vật lý chỉ đúng nếu ID video/cáp/defect được xác định và nhóm không chồng lấn giữa train, dev, final.



P1 — Thước IoU 0,3 ưu ái box lớn. Đặc biệt với vết mảnh, một box rộng có thể ghép đúng nhưng khó dùng để tạo mask hoặc sửa trong CVAT.



P1 — F1 không đo năng suất. Hệ thống nhiều box có thể tăng recall nhưng làm người duyệt chậm hơn; cần thử nghiệm thời gian với thứ tự ảnh được đối trọng.



P1 — Ảnh Good của khách chưa đáng tin. Không được dùng trực tiếp để đánh giá FP/Good hoặc tạo kho normal mà không audit.



XII. Quyết định tôi đề nghị Andy phê duyệt
Phê duyệt LVL-CONS-039 theo hướng kết hợp, với bốn quyết định:
1. Dừng nhánh Qwen3-VL-4B zero-shot; giữ kết quả làm baseline nghiên cứu.
2. Ưu tiên sửa anomaly proposal bằng kho normal xác minh, hiệu chỉnh ngưỡng và cải thiện localization. Đây là nhánh local có thể kiểm tra nhanh nhất.
3. Bắt đầu Stage 2 supervised ngay, không chờ anomaly detection đạt GP5; dùng GPT S2 và vùng nóng hỗ trợ thu nhãn, nhưng người phải xác minh và bổ sung vết bỏ sót.
4. Xây Gold độc lập song song, theo blind-first + adjudication, có cơ chế ghi vùng bất định và kiểm tra chuyên gia cho những định nghĩa kỹ thuật chưa rõ.
Mức chắc chắn tổng thể: vừa–cao đối với chiến lược, thấp đối với dự đoán F1 cuối.

Điểm mấu chốt: LineVue không cần tìm một model zero-shot local giống GPT. LineVue cần xây một hệ thống local học từ dữ liệu cáp thật, có khả năng phát hiện những lỗi GPT bỏ sót, được đánh giá trên thước không thiên vị bất kỳ nguồn nào. Đó là con đường có cơ sở tốt nhất để vượt GPT S2 một cách có thể kiểm chứng.