LVL-CONS-040 — Tư vấn chuyên sâu về Qwen3-VL-4B cho LineVue
Phán quyết sơ bộ: Mục tiêu F1 ≥ 0,35 và Precision ≥ 0,30 có thể khả thi nếu thay đổi vai trò của Qwen từ tự tìm mọi lỗi sang xác minh các vùng nghi lỗi do hệ thống khác đề xuất. Nhưng hiện chưa có bằng chứng rằng Qwen3-VL-4B sẽ đạt mục tiêu đó trên LineVue.

Tôi không khuyến nghị tiếp tục thử hàng loạt prompt zero-shot theo kiểu A3–A11. Tôi khuyến nghị một chương trình nghiên cứu giới hạn 1–2 tuần, tập trung vào ba câu hỏi:
1. Qwen có cải thiện khi dùng đúng đường chuẩn bị ảnh S2 của GPT không?
2. Qwen có phân biệt được vùng lỗi thật với vùng nghi lỗi giả khi được chỉ sẵn vị trí không?
3. Nếu hai hướng trên thất bại, fine-tune Qwen có đáng hơn huấn luyện RF-DETR trên cùng dữ liệu không?
I. Chẩn đoán nguyên nhân Qwen yếu
Qwen tốt nhất
0,194
F1, A11_vote2

GPT S2
0,441
F1, cùng Gold v1

Qwen spaced strand
0/36
Trên 13 cấu hình



Dữ liệu quan trọng nhất là phép thử CT-050: trên cùng đường A3, GPT phát hiện 62/188 vết, Qwen chỉ 17/188. Chênh lệch recall +0,24 với KTC 95% [+0,14; +0,34]. Vì vậy, khác biệt model là có thật trong cấu hình A3; không thể quy toàn bộ thất bại của Qwen cho cách cắt ảnh. Pasted markdown.md


Tuy nhiên, Qwen chưa từng được thử trên S2, nên chưa thể khẳng định GPT vẫn hơn nhiều nếu dùng đúng cấu hình đầu vào tốt nhất của GPT.
Xếp hạng nguyên nhân
Nguyên nhân	Đánh giá	Tin cậy
Vai trò quá khó: vừa phát hiện, định vị, đếm tất cả lỗi nhỏ	Nguyên nhân chính có khả năng cao	Cao
Năng lực grounding/đếm nhiều đối tượng của Qwen 4B	Giới hạn rõ trên đường A3	Vừa–cao
Cách đưa ảnh và prompt	Có tác động, chưa thử S2	Vừa
Gold v1 thiên lệch nguồn	Làm kết quả khó diễn giải độc lập	Cao
Lượng tử NF4 gây giảm chất lượng	Chưa có bằng chứng thực nghiệm	Thấp

Qwen chỉ trả một box trong các lượt prompt mở, nhưng có thể trả nhiều box khi hỏi theo hiện tượng. Điều đó cho thấy đây không phải giới hạn cứng của bộ giải mã JSON. Có khả năng prompt mở kích hoạt kiểu trả lời một vùng nổi bật, còn prompt hẹp làm thay đổi hành vi tìm kiếm.

Hiện tượng khoanh gần hết ô cũng có thể là thất bại về grounding hoặc sự không chắc chắn của model trước kết cấu lặp lại. Chưa có đủ bằng chứng để khẳng định nguyên nhân nằm ở cách Qwen được huấn luyện grounding. Pasted markdown.md

II. Q1–Q2 — Chẩn đoán và thử Qwen trên đường S2
Q1. Vấn đề nằm ở đâu?
Quan điểm: Qwen có biểu hiện không phù hợp với nhiệm vụ dense defect discovery — tìm nhiều lỗi nhỏ trong một ảnh. Nhưng chưa xác định được đó là giới hạn không thể cải thiện của trọng số 4B.

Cần tách ba năng lực:
- Recognition: Nhìn một vùng đã chỉ sẵn, biết có lỗi hay không.
- Localization: Biết vùng nào chứa lỗi và khoanh đúng.
- Enumeration: Tìm đủ nhiều lỗi, không dừng sau vùng nổi bật đầu tiên.
Các thử nghiệm A3–A11 trộn cả ba. Vì vậy, một model có khả năng recognition tốt nhưng enumeration kém vẫn có F1 tổng thấp.

Tôi đề xuất làm một bài kiểm tra chẩn đoán có nhãn riêng: cho Qwen xem các crop chứa lỗi đã xác minh và crop lành đã xác minh, hỏi nhị phân, không yêu cầu tọa độ. Nếu bài này cũng yếu, cascade sẽ khó thành công.

Ước lượng F1 (ý kiến): Qwen zero-shot giữ nguyên cách làm cũ có khả năng chỉ quanh 0,13–0,22 trên Gold v1; không có căn cứ để hứa đạt 0,35. Tin cậy: vừa về xu hướng, thấp về khoảng dự đoán.

Nguồn: Qwen3-VL chính thức công bố khả năng grounding 2D, hỗ trợ box và point; điều đó không bảo đảm phát hiện đủ vết cáp nhỏ trong ảnh công nghiệp. Qwen3-VL official repository (2025). 

GitHub



Q2. Thử đường S2 trước tiên?
Có. Đây là phép thử discovery đầu tiên nên chạy. Tin cậy: cao về thứ tự, thấp về mức tăng F1.

S2 chưa được chạy với Qwen. Chi phí tương đối thấp và có thể loại bỏ một biến chưa kiểm soát.

Tôi đề xuất 4 cấu hình, nhưng chỉ chạy tuần tự khi cần:
Cấu hình	Crop	Xoay	Prompt	Mục đích
Q-S2	Cả dải cáp ×2	90°	S2	Đối chứng GPT S2
Q-S2a	Cả dải ×2	Không	S2	Tách ảnh hưởng xoay
Q-S2b	Cả dải ×2	90°	Prompt A3	Tách prompt
Q-S2c	Ba ô A3	Theo A3	Prompt S2	Kiểm tra tương tác crop/prompt

Nên chạy Q-S2 trước trên một tập phát triển mới, có cả ảnh Good. Chỉ mở các ablation còn lại nếu có tín hiệu tích cực hoặc cần chẩn đoán.

Để giảm chi phí, có thể dùng 20–30 ảnh làm pilot. Nhưng 20–30 ảnh không đủ để xác nhận F1 0,35; đây chỉ là bước sàng lọc.

Ước lượng F1 (ý kiến, độ tin cậy thấp): 0,12–0,30; vượt 0,35 có thể xảy ra nhưng tôi không xem là kịch bản cơ sở.

Tiêu chí dừng: Nếu Q-S2 không cải thiện đáng kể so với A3 trên tập tương thích, vẫn thường xuyên khoanh cả dải và không trả nhiều box, dừng prompt/crop ablation. Không dùng một kết quả xấu trên mẫu rất nhỏ để tuyên bố Qwen không thể cải thiện bằng mọi phương pháp.
III. Q3 — Qwen làm bộ xác minh vùng nghi lỗi: hướng ưu tiên số 1
Đây là thay đổi vai trò quan trọng nhất trong CONS-040.
Cascade đề xuất
Ảnh cáp → DINOv2 / PatchCore → vùng nghi lỗi


Crop vuông quanh vùng + context + Qwen Yes/No


Giữ / loại / không chắc


Box proposal ban đầu → SAM 3 → CVAT


Cơ chế
Qwen không cần tìm vị trí hoặc đếm mọi lỗi. Model chỉ cần trả lời một câu hỏi:
Does the marked region contain a visible structural defect in the cable conductor? Answer YES, NO, or UNCERTAIN.

Nên đưa vùng nghi lỗi bằng khung đánh dấu mảnh và đủ context xung quanh; đồng thời thử bản crop không có khung để kiểm tra ảnh hưởng của annotation trực quan. Không dùng khung che lên chính vết.

Quan trọng: Nếu Qwen nói YES, giữ box do anomaly detector đề xuất. Không bắt Qwen xuất box mới ở bước đầu. Như vậy tránh được hiện tượng khoanh cả ô.
Có thể đạt F1 0,35 không?
Về mặt toán học, hoàn toàn có thể nếu proposal đầu vào đủ recall.

Ví dụ trên Gold v1, union anomaly có P ≈ 0,47 và R ≈ 0,37, tương đương F1 ≈ 0,41. Nếu Qwen loại được FP mà không làm mất quá nhiều TP, cascade có thể giữ F1 trên 0,35.

Nhưng Qwen cũng có thể loại nhầm nhiều TP, đặc biệt là spaced_strand. Cascade không thể tăng recall vượt trần proposal đầu vào nếu chỉ giữ hoặc loại box.

Tôi đề xuất đo:
- Sensitivity: tỷ lệ proposal TP được Qwen giữ.
- Specificity: tỷ lệ proposal FP được Qwen loại.
- Precision/recall end-to-end: chấm lại sau lọc.
- False negatives do Qwen gây ra: đặc biệt với spaced_strand.
- Latency: giây/proposal và giây/ảnh.
Ước lượng F1 (ý kiến, tin cậy thấp): 0,25–0,45 trên Gold v1; khoảng này có thể giảm đáng kể trên Gold độc lập vì thiên lệch nguồn.
Cách lấy điểm YES/NO
Ưu tiên so điểm xác suất có điều kiện của các chuỗi trả lời hoàn chỉnh YES và NO, tính cả trường hợp tokenization khác nhau, trên cùng prompt và ảnh. Không dùng xác suất token tọa độ làm proxy cho độ tin cậy phân loại.

Thử thêm UNCERTAIN nếu model được hiệu chỉnh và quy tắc xử lý đã khóa. Một câu trả lời nhị phân có thể có logit margin hữu ích dù điểm tin cậy box trước đây không xếp hạng được; phải kiểm tra AUROC, AUPRC, calibration và độ nhạy theo video.

Đây là giả thuyết cần kiểm chứng, không phải bảo đảm rằng logits YES/NO sẽ có tính phân biệt.

Chi phí (ước tính): 1–3 ngày lập trình, 1–2 ngày đo; RTX 2060 6 GB inference như hiện tại. Nếu có 3 proposal/ảnh, 50 ảnh cần khoảng 150 lượt Qwen; thời gian model thuần khoảng 7–11 phút theo tốc độ hiện tại, chưa kể tải model và xử lý ảnh.

Tiêu chí dừng: Nếu Qwen không cải thiện precision hoặc F1 so với proposal-only trên validation mới, hoặc loại mất quá nhiều TP, không dùng Qwen làm filter chính thức.

Tin cậy: cao về tính khả thi triển khai; thấp–vừa về khả năng cải thiện F1.
IV. Q4 — Fine-tune Qwen: có đáng không?
Quan điểm: Đáng nghiên cứu, nhưng chưa phải bước đầu tiên. Fine-tune trực tiếp Qwen3-VL-4B trên 6 GB là rủi ro kỹ thuật cao hơn fine-tune một detector chuyên dụng.
1. LoRA / QLoRA trên RTX 2060
QLoRA là phương pháp có thật, sử dụng trọng số nền 4-bit và adapter LoRA để giảm bộ nhớ huấn luyện. Công trình gốc là Dettmers và cộng sự, NeurIPS 2023. Tuy nhiên, kết quả tiết kiệm VRAM của QLoRA trên LLM không chứng minh Qwen3-VL-4B đa phương thức sẽ train vừa 6 GB với ảnh độ phân giải cao. 

NeurIPS Papers




Qwen cũng cung cấp code fine-tuning cho họ Qwen3-VL, bao gồm LoRA và các cờ điều khiển thành phần vision/language. Qwen3-VL fine-tuning implementation (2025–2026). 

GitHub




Ước lượng tài nguyên:
Cách	RTX 2060 6 GB	Đánh giá
LoRA trên model fp16 4B	Khó khả thi	Chỉ trọng số 4B fp16 đã khoảng 8 GB
QLoRA 4-bit, freeze vision, crop nhỏ	Có thể thử nhưng nguy cơ OOM cao	Cần microbatch 1, checkpointing, giới hạn image tokens
QLoRA 4-bit, tune cả vision encoder	Không khuyến nghị	Activation và gradient memory lớn
Train classifier nhẹ trên embedding Qwen	Khả thi hơn	Giữ Qwen frozen, nhưng phải đo embedding có phân biệt lỗi không
RF-DETR Small fine-tune	Ưu tiên hơn	Kiến trúc trực tiếp phục vụ localization

Không nên lấy VRAM inference 3,6 GB rồi suy ra training cũng vừa 6 GB. Training cần lưu activations và gradient cho các phần được cập nhật.
2. Huấn luyện cái gì?
Tôi khuyên không bắt đầu bằng fine-tune Qwen để sinh danh sách nhiều box. Hãy fine-tune nhiệm vụ dễ hơn:
- Input: crop vùng nghi lỗi, có đủ context.
- Output: YES / NO / UNCERTAIN.
- Positive: vùng chứa lỗi đã người xác minh.
- Hard negative: bóng, phản chiếu, vân sợi bình thường, vùng nóng nhưng không có lỗi.
- Split theo video/cáp, không theo crop ngẫu nhiên.
Chỉ khi classifier có ích mới thử grounding SFT nhiều box.

Với dataset công khai 2.418 box khác miền, có thể pretrain kỹ năng nhận dạng lỗi, nhưng cần negative examples và kiểm tra domain shift. Không nên giả định 2.418 box đều tương đương 2.418 mẫu độc lập.
3. Cỡ nhãn và kỳ vọng
Ý kiến, độ tin cậy thấp: vài chục positive có thể đủ cho smoke test hoặc phát hiện tín hiệu ban đầu; để chứng minh cải thiện bền vững, cần nhiều hơn và đặc biệt cần hard negatives từ nhiều video. Không có ngưỡng nhãn cố định nào bảo đảm F1 0,35.

Ước lượng F1 nếu fine-tune Qwen classifier rồi lọc anomaly proposal: 0,28–0,48 trên dev, độ bất định rất cao. Đây không phải dự báo kết quả.

Tiêu chí dừng: Dành tối đa 1–2 ngày cho feasibility test VRAM. Nếu không chạy ổn định trên 6 GB hoặc không vượt classifier nhẹ trên cùng crop, dừng QLoRA và chuyển sang RF-DETR.
V. Q5 — Thử 8-bit hay model lớn hơn?
Quan điểm: Chưa có lý do đủ mạnh để nâng model trước khi kiểm tra S2 và cascade.
Phương án	Ước lượng bộ nhớ trọng số	Khả thi trên 6 GB
Qwen3-VL-4B NF4	~2 GB phần trọng số 4B, chưa kể vision/overhead	Đã chạy
Qwen3-VL-4B 8-bit	~4 GB phần trọng số 4B, chưa kể vision/overhead	Rủi ro cao
Qwen3-VL-8B 4-bit	~4 GB phần trọng số 8B, chưa kể vision/overhead	Rủi ro cao
Qwen3-VL-2B 8-bit	~2 GB phần trọng số 2B, chưa kể vision/overhead	Dễ thử hơn nhưng model nhỏ hơn

Các số là xấp xỉ theo số tham số danh nghĩa, không phải VRAM peak đo được. Model multimodal còn vision tower, activations, KV cache, workspace và overhead. Qwen3-VL-4B/8B là model chính thức; Qwen3-VL-2B cũng có trong bản phát hành. 

GitHub




Nếu có cơ hội dùng GPU lớn hơn trong một phép thử chẩn đoán, so cùng model 4B ở fp16 và NF4 sẽ giúp đo riêng ảnh hưởng lượng tử. Nhưng với RTX 2060 6 GB, không nên coi 8-bit hay 8B là lựa chọn mặc định.

Ước lượng F1 (ý kiến, tin cậy thấp): Không có căn cứ định lượng đáng tin để dự báo 8-bit sẽ tăng bao nhiêu. Tôi không gán một khoảng F1 cụ thể cho thay đổi precision số học.

Tiêu chí dừng: Nếu không load vừa, phải offload đáng kể hoặc latency tăng quá mức mà không có cải thiện rõ trên validation, dừng.
VI. Q6 — Prompt và decoding: làm sao thoát một box mỗi lượt?
Tôi xếp thứ tự:
Thử nghiệm	Ưu tiên	Lý do
YES/NO trên crop được chỉ vùng	P0	Loại bỏ bài toán đếm và sinh tọa độ
Qwen S2	P0	Chưa được kiểm soát trên đường GPT tốt nhất
Câu hỏi hẹp theo hiện tượng	P1	A10 đã tăng số TP nhưng nhiều FP
Lưới ô YES/NO	P1	Có thể tạo heatmap thô, nhưng nhiều lượt và chưa chứng minh
Few-shot ảnh lỗi/ảnh lành	P1	Có thể giúp định nghĩa lỗi, phải tránh ví dụ từ Gold
Sampling nhiều lần + vote	P2	Tăng chi phí, chưa chứng minh cải thiện
Point → SAM 3	P2	Điểm có thể dẫn SAM 3 sang cả dải cáp, cần kiểm chứng riêng

Điểm quan trọng là đừng dùng số lượng box được sinh làm chỉ số thành công. A10 đã chứng minh có thể tăng box nhưng precision rất thấp.

Few-shot nên thử 1 ảnh positive và 1 ảnh negative được chuyên gia xác nhận, lấy từ train_fit. Không dùng ví dụ trong Gold hoặc cùng video với tập chấm.

Ước lượng F1 (ý kiến, thấp): Prompt/decoding-only có thể giúp, nhưng tôi không kỳ vọng ổn định đạt ≥ 0,35 từ mức 0,194 hiện tại.
VII. Q7 — Gộp và lọc tốt hơn vote2?
Quan điểm: Có, nhưng ưu tiên kết hợp nguồn khác bản chất thay vì tiếp tục vote giữa các biến thể Qwen.

A11_vote2 đạt F1 0,194, nhưng các nguồn A3/A8/A9/A10 không độc lập hoàn toàn. Đồng thuận của chúng có thể phản ánh cùng một lỗi hệ thống.

Tôi đề xuất so ba bộ lọc:
- V0: Vote2 Qwen hiện tại.
- V1: Anomaly score + Qwen YES/NO.
- V2: Anomaly score + Qwen YES/NO + geometry filter.
Nếu cần ranking, có thể thử mô hình logistic regression nhỏ trên đặc trưng: điểm anomaly đã chuẩn hóa, logit margin YES/NO, kích thước box, overlap với cable mask, số nguồn đồng thuận. Nhưng phải huấn luyện và chọn threshold trên train/validation riêng, không trên 50 ảnh Gold v1.

Ước lượng F1 (ý kiến, thấp): 0,25–0,45 trên dev nếu nguồn anomaly đủ recall; không thể bảo đảm vượt GPT hay đạt 0,35 trên dữ liệu độc lập.

Tiêu chí dừng: Nếu V1/V2 không vượt proposal-only về F1 hoặc precision ở recall tương đương, không triển khai cascade.
VIII. Q8 — Thước công bằng cho Qwen
Đây là điều kiện quyết định để mọi thử nghiệm tiếp theo có giá trị.

Tài liệu CONS-040 nêu 188 vết Gold, trong đó 126 chỉ từ heatmap, 60 có GPT tham gia, 2 do người tự vẽ và 0 từ Qwen. Vì vậy cần audit các proposal Qwen không khớp Gold, nhưng không được mặc định tất cả là lỗi thật. Pasted markdown.md

Phát hiện cần sửa ngay
Tài liệu nói 82/111 nháp Qwen không khớp Gold, trong khi A11_vote2 có 111 proposal và 29 TP, nên 82 FP theo Gold v1 là đúng về số học.

Nhưng cần phân biệt:
- Unmatched proposal: 82 box chưa ghép Gold.
- Confirmed false positive: Box đã được người kiểm tra và xác nhận không phải lỗi.
- Potential missing Gold: Box có thể là lỗi thật nhưng chưa có trong Gold.
Không được gọi cả 82 box là lỗi giả đã xác minh.
Tôi đề xuất hai phép đánh giá
A. Audit Gold v1 (chẩn đoán, không dùng để chứng minh vượt GPT).

Cho Andy duyệt mù 82 box không khớp, trộn thêm mẫu box từ GPT, anomaly và vùng ngẫu nhiên, che tên nguồn. Ghi kết quả real_defect, not_defect, uncertain, đồng thời phân biệt lỗi đã có Gold nhưng box lệch và lỗi thật chưa được ghi.

Sau audit, báo số liệu trước và sau adjudication cho tất cả model, không chỉ Qwen. Vì đã nhìn các prediction, tập này vẫn là dev.

B. Dev mới + Gold final độc lập.

Tạo một tập dev mới từ các đơn vị vật lý không trùng train hoặc Gold final. Gold được vẽ blind-first, có rubric thống nhất, và adjudication có kiểm soát.

Khóa Q-S2 và cascade trên dev mới. Chỉ dùng Gold final cho một lần đánh giá xác nhận theo FID-008.

Mục tiêu F1 ≥ 0,35 phải được xác định trên Gold độc lập, không phải Gold v1 đã dùng 13 lần. Đồng thời cần P ≥ 0,30 như mục tiêu CONS-040 và kiểm tra GP5 P ≥ 0,50, R ≥ 0,30 riêng biệt nếu muốn đưa nháp chính thức.

Một điểm toán học đáng chú ý: tại P = 0,30, muốn F1 ≥ 0,35 cần R ≥ 0,42. Nếu R chỉ 0,30, thì phải có P ≥ 0,42 để F1 đạt 0,35. Nhưng cả hai trường hợp vẫn chưa đủ GP5 nếu P dưới 0,50.

Tin cậy: cao về thiết kế đánh giá; thấp về việc Qwen sẽ đạt ngưỡng.
IX. Xếp hạng khả năng đạt F1 ≥ 0,35, P ≥ 0,30
Các khoảng F1 dưới đây là ước lượng chủ quan trên dữ liệu phát triển, không phải dự báo thống kê, không phải kết quả đã đo. Không được dùng làm cam kết trên Gold độc lập.
Hạng	Phương án Qwen	F1 giả thuyết	Công ước tính	Khả năng đạt mục tiêu
1	Qwen xác minh anomaly proposal (cascade)	0,25–0,45	2–4 ngày	Có cơ sở nhất để thử
2	Qwen classifier fine-tune nhẹ + anomaly	0,28–0,48	4–8 ngày, phụ thuộc VRAM	Có tiềm năng nhưng rủi ro
3	Qwen trên đường GPT S2	0,12–0,30	0,5–1 ngày	Thấp–vừa
4	Anomaly + Qwen + bộ lọc học trên dev riêng	0,25–0,45	2–4 ngày	Phụ thuộc chất lượng cascade
5	Few-shot + prompt hẹp + vote	Không đủ cơ sở ước lượng hẹp	2–4 ngày	Thấp
6	Đổi 8-bit / 8B	Chưa thể ước lượng	1–3 ngày, có thể OOM	Thấp trên 6 GB

Tôi xếp cascade lên đầu vì thay đổi đúng bài toán Qwen phải giải, không chỉ thay đổi prompt. Fine-tune có trần tiềm năng cao hơn nhưng khó triển khai và khó kiểm chứng hơn trên 6 GB.
X. Kế hoạch thử nghiệm 1–2 tuần
LVL-CONS-040 — Proposed experiment plan
Chưa phê duyệt

1. Ngày 1–2: Kiểm tra thước và Q-S2
   
   Audit mẫu Qwen unmatched; tạo dev mới theo nhóm. Chạy Qwen trên đường S2. Ghi số box, tỷ lệ box phủ cả crop, P/R/F1, recall theo lớp.
2. Ngày 3–4: Cascade không huấn luyện
   
   Tạo vùng nghi lỗi từ anomaly detector, cho Qwen YES/NO. Đo sensitivity TP, specificity FP, AUROC/AUPRC và F1 end-to-end. So với proposal-only.
3. Ngày 5–6: Cải thiện cascade có kiểm soát
   
   Chỉ nếu cascade có tín hiệu: thử context crop 3×/6×, khung đánh dấu, logits YES/NO và một bộ lọc hình học. Không chọn ngưỡng trên Gold v1.
4. Ngày 7–9: Fine-tune feasibility
   
   Chỉ nếu Qwen nhận dạng vùng tốt hoặc cascade cho tín hiệu tích cực: thử QLoRA microbatch 1, freeze vision, crop nhỏ; so với classifier nhẹ trên cùng nhãn. Giới hạn thời gian và VRAM.
5. Ngày 10: Quyết định
   
   Chọn một cấu hình Qwen đã khóa; nếu chưa đạt mục tiêu trên dev mới, dừng nhánh Qwen và chuyển nguồn lực sang RF-DETR. Nếu đạt, đưa vào kế hoạch Gold final theo FID-008.

Tiêu chí dừng ghi trước:
- Q-S2 không cải thiện đủ so với baseline trên dev mới, đồng thời vẫn có hành vi khoanh cả crop → không mở rộng prompt search.
- Cascade không tăng F1 hoặc không cải thiện precision tại recall tương đương proposal-only → dừng Qwen verifier.
- QLoRA không chạy ổn định trên 6 GB sau một pilot kỹ thuật có giới hạn → dừng fine-tune VLM.
- Không dùng Gold final để điều chỉnh prompt, threshold hoặc chọn model.
Nếu dữ liệu dev mới chưa đủ để ra quyết định, ghi INCONCLUSIVE, không ép kết luận chỉ vì đã hết hai tuần.
XI. Những điểm nhóm có thể đang sai
1. Nhầm thiếu Gold với Qwen bị đánh giá thấp chắc chắn. Gold thiên lệch nguồn là thật, nhưng chưa biết trong 82 proposal không khớp có bao nhiêu lỗi thật. Audit có thể giúp Qwen hoặc cũng có thể xác nhận nhiều false positives.

2. Nhầm F1 ≥ 0,35 với đạt cổng Stage 1. Mục tiêu nghiên cứu P ≥ 0,30 thấp hơn GP5 P ≥ 0,50. Cần giữ hai quyết định riêng.

3. Nhầm hiệu quả proposal-only với hiệu quả cascade. Qwen verifier có thể loại FP, nhưng cũng có thể loại TP và không thể tạo lại lỗi mà proposal nguồn bỏ sót.

4. Nhầm kết quả nhiều lần trên cùng Gold với cải thiện có khả năng tổng quát hóa. Sau 13 cấu hình và nhiều phép chọn, bootstrap thông thường không xóa được selection bias.

5. Nhầm 4-bit là nguyên nhân chính mà không có ablation. Không có phép thử cùng model, cùng ảnh, cùng prompt ở hai độ chính xác để xác định tác động của lượng tử.

6. Bỏ qua chi phí thời gian người duyệt. Một cascade chậm và lọc nhầm lỗi quan trọng có thể kém hữu ích hơn việc cho Andy xem proposal anomaly trực tiếp.

7. Không tách lỗi localization và lỗi recognition. Đây là thiếu sót thiết kế thí nghiệm lớn nhất của nhánh Qwen trước đây.
XII. Trả lời thẳng: Qwen3-VL-4B có đạt F1 0,35 được không?
Có thể, nhưng tôi không kỳ vọng đạt một cách ổn định bằng zero-shot detection như A3–A11.

Nếu Qwen3-VL-4B được dùng làm verifier cho anomaly proposal, mục tiêu F1 ≥ 0,35 và P ≥ 0,30 là một giả thuyết khả thi để kiểm chứng. Nếu dùng Qwen làm detector tự tìm và khoanh mọi lỗi, dữ liệu hiện tại chưa cho thấy con đường đáng tin để tăng từ 0,194 lên 0,35.

Tôi đề nghị Andy phê duyệt ba quyết định:
- Duyệt Q-S2 và cascade YES/NO như hai thí nghiệm P0, giới hạn 4–6 ngày.
- Chỉ mở QLoRA sau khi có bằng chứng Qwen phân biệt được vùng lỗi, và không để thử nghiệm này trì hoãn RF-DETR Stage 2.
- Giữ nguyên GP5 và Gold final độc lập, không tuyên bố Qwen đạt mục tiêu chỉ từ Gold v1.
Kết luận LVL-CONS-040: Đừng yêu cầu Qwen 4B làm một detector mà nó đã thất bại qua 13 cấu hình. Hãy kiểm tra xem Qwen có thể trở thành một bộ phân biệt lỗi chuyên biệt trong pipeline local hay không. Nếu không, kết quả âm cũng có giá trị: nó cho phép đóng nhánh Qwen bằng bằng chứng, thay vì tiếp tục tiêu thời gian GPU vào prompt search.