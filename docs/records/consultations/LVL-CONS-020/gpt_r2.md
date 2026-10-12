Double-check LVL-EXP-003 v0.2 — thẩm định phương án tối ưu
Kết luận sơ bộ: v0.2 đã cải thiện đáng kể so với v0.1. Các sửa đổi quan trọng nhất đều đúng hướng: cổng licence được đưa lên trước mọi lần nạp model, all tự dừng trước phần chạy nặng, chất lượng box được tách khỏi chất lượng mask, thiếu mask gold được xử lý rõ hơn, và quyết định sử dụng được tách khỏi kết quả kỹ thuật.
Tôi sẽ kiểm tra thêm một tầng nữa: không chỉ xem các sửa đổi có hợp lý hay không, mà còn xem liệu phép đo có thực sự trả lời đúng câu hỏi của dự án, có nguy cơ tạo kết luận sai ở đâu, và có thể tiết kiệm thời gian GPU mà không làm giảm giá trị bằng chứng hay không.
Phạm vi đánh giá là nội dung README v0.2 bạn vừa cung cấp, đối chiếu với các quyết định đã nêu trong LVL-CONS-020 và những nguyên tắc đánh giá mô hình liên quan. Tôi chưa có mã nguồn exp003.py, sam3_run.py, geometry.py hay score_mask trong lượt này, nên các nhận định về logic triển khai bên trong những hàm đó sẽ được đánh dấu là cần kiểm tra, không coi là lỗi đã xác nhận.
1. Đánh giá tổng thể
Đúng hướng — nên giữ nguyên
Tách C0/C1/C2/E6; licence gate; hai lượt chạy; Q1 = A; Qwen 2B và 4B chốt trước; T5a không tự nới tiêu chí; không mở TEST.



Cần làm rõ trước khi chạy heavy
Cách định nghĩa và tính “trần box của mask hoàn hảo”; phép so sánh tight_box với box; tính hợp lệ của bootstrap theo đơn vị; tính đầy đủ của nhãn âm tính; điều kiện kiểm góc OBB.



Chưa thể kết luận đạt chất lượng
README chưa có kết quả SAM 3 thật. Thử khô --fake chỉ xác minh một phần đường ống và kiểm soát luồng, không xác nhận hành vi API, VRAM, mask hay chất lượng thực tế.



Nhận định của tôi: không cần thiết kế lại EXP-003. Nên giữ kiến trúc v0.2, xử lý một số điểm về định nghĩa và tính toán trước khi chạy heavy, sau đó thực hiện theo đúng hai lượt đã thiết kế.
2. Những điểm quan trọng nhất cần double-check
2.1. P0 — “Trần box của mask hoàn hảo” chưa được định nghĩa đủ chặt
Trong C2, bạn ghi:
Đọc kèm trần box của mask hoàn hảo từ (a): 90,5% ở IoU 0,3 và 71,5% ở IoU 0,5.

Đây là điểm tôi muốn kiểm tra kỹ nhất trong v0.2.
Nếu hai số 90,5% và 71,5% được tính bằng cách lấy mask chuyên gia ở TRAIN, chuyển thành box rồi so với box chuyên gia được vẽ độc lập, chúng đo được mức độ tương thích giữa box từ mask và box chuyên gia trong TRAIN. Chúng chưa phải là trần thực nghiệm đã được xác nhận trên gold của tầng (b).
Tại sao quan trọng? Tầng (b) đánh giá trên 289 khung gold, nhưng mask gold chỉ có ở một số khung thuộc lượt quay 1. Hơn nữa, README đã ghi nhận box chuyên gia và mask chuyên gia được vẽ riêng, có thể khác nhau đáng kể. Vì thế, chênh lệch giữa hai kiểu hình học có thể thay đổi theo lớp, hình dạng lỗi và cách vẽ nhãn.
Tôi đề xuất sửa tên và cách trình bày như sau:
- Nếu 90,5% và 71,5% được tính từ TRAIN: gọi là “mốc tham chiếu hình học trên TRAIN”, không gọi là trần đã xác nhận cho gold.
- Ghi rõ công thức, tập ảnh, lớp và ngưỡng IoU đã dùng để tính hai con số.
- Nếu có thể tính từ mask gold trên cùng subset đánh giá tầng (b), báo cáo riêng dưới tên “trần box quan sát được trên mask-gold subset”. Nhưng với chỉ 1–4 đơn vị mỗi lớp, số này vẫn chỉ mang tính mô tả.
- Nếu không thể tính trực tiếp trên gold, giữ mốc TRAIN như một tham chiếu, nhưng không dùng nó để khẳng định rằng SAM 3 đã đạt một tỷ lệ phần trăm cụ thể của chất lượng tối đa trên gold.
Điểm này không đòi hỏi thay đổi pipeline. Chỉ cần bảo đảm tên chỉ số không nói quá điều dữ liệu chứng minh được.
2.2. P0 — tight_box là phép thử oracle, không phải điều kiện vận hành
Thêm tight_box là một cải tiến có giá trị. Nó giúp tách hai nguồn vấn đề:
- Box chuyên gia có thể rộng hoặc lệch so với mask chuyên gia.
- SAM 3 có thể không tạo mask tốt ngay cả khi vùng đầu vào đã ôm sát đối tượng.
Tuy nhiên, vì tight_box được tạo trực tiếp từ mask mục tiêu, nó sử dụng thông tin hình học mà pipeline thực tế không có trước khi segmentation. Do đó:
Điều kiện	Ý nghĩa hợp lệ
box	SAM 3 với box chuyên gia được vẽ độc lập
tight_box	Chẩn đoán SAM 3 khi hình học đầu vào đã được biết từ mask chuyên gia
point	Chẩn đoán SAM 3 với điểm oracle nằm trong mask
Box Qwen ở tầng (b)	Điều kiện gần với pipeline sử dụng thực tế hơn
Tôi khuyến nghị giữ tight_box, nhưng bổ sung một câu rõ ràng trong mục giới hạn:
tight_box là điều kiện oracle để chẩn đoán khả năng segmentation; không phải ước lượng hiệu quả của một bộ tạo box có thể triển khai trong pipeline.

Đồng thời, không dùng kết quả tight_box để kết luận rằng SAM 3 sẽ đạt chất lượng tương tự khi nhận box từ Qwen.
2.3. P0 — Kiểm tra góc OBB hiện chưa có tiêu chí PASS/FAIL đủ rõ
README ghi:
- 19 cặp box xoay và mask chuyên gia.
- 4 cặp góc ổn định lệch 0,3–1,3°, trung vị 0,87°.
- IoU OBB trung vị 0,34 do box xoay và mask được vẽ riêng.
- C0 yêu cầu bước kiểm góc chạy xong.
Tôi thấy có một điểm cần làm rõ: “chạy xong kiểm góc” khác với “đã xác nhận quy ước góc khớp”.
Nếu chỉ 4 trong 19 cặp cho góc ổn định, cần ghi lý do 15 cặp còn lại không dùng được hoặc không ổn định. Nếu “4 cặp góc ổn định” chỉ là các trường hợp có thể so sánh đáng tin cậy, không nên suy rộng kết luận từ chúng sang toàn bộ 19 cặp.
Ngoài ra, hai OBB có thể biểu diễn cùng một hình chữ nhật nhưng dùng góc khác nhau do quy ước đổi chiều rộng/chiều cao, góc modulo 90° hoặc 180°, hoặc hệ tọa độ ảnh có trục \(y\) hướng xuống. Vì vậy, so sánh góc cần chuẩn hóa quy ước trước.
Phương án tốt hơn: tách kiểm tra quy ước và kiểm tra chất lượng hình học.
1. Kiểm tra quy ước hình học: dùng các hình chữ nhật tổng hợp có góc đã biết, gồm hình ngang, dọc và một số góc nghiêng. Xác nhận geometry trả đúng góc, tâm, kích thước và quy ước chiều rộng/chiều cao.
2. Đối chiếu với dữ liệu chuyên gia: dùng 19 cặp như một phân tích mô tả để xem OBB từ mask khác box xoay chuyên gia ra sao. Không xem IoU thấp ở đây là bằng chứng chắc chắn rằng geometry.py sai, vì hai loại nhãn được tạo độc lập.
3. Định nghĩa tiêu chí: nếu kiểm tra tổng hợp đúng quy ước, ghi PASS cho phép kiểm tra quy ước; kết quả đối chiếu chuyên gia được báo riêng, không gộp vào cùng một kết luận.
Điều này không có nghĩa phải thay đổi quy tắc OBB đã chốt. Nó chỉ giúp tránh một kết luận sai trong C0.
2.4. P1 — Bootstrap theo lỗi vật lý đúng hướng, nhưng phải chốt đơn vị ước lượng
v0.2 đã sửa đúng điểm quan trọng: so sánh các phương pháp trên cùng mask và bootstrap theo lỗi vật lý, thay vì coi tất cả các khung hoặc mask là các mẫu độc lập.
Tuy nhiên, với dữ liệu có 7–37 lỗi vật lý mỗi lớp và số mask trên mỗi lỗi không đồng đều, cần chốt thêm một chi tiết: mỗi lỗi vật lý có trọng số bằng nhau hay mỗi mask có trọng số bằng nhau trong kết quả cuối?
Hai cách trả lời hai câu hỏi khác nhau:
- Trung bình theo mask: ước lượng chất lượng trung bình của một mask; lỗi có nhiều mask sẽ đóng góp nhiều hơn.
- Trung bình theo lỗi vật lý: ước lượng chất lượng trung bình của một lỗi độc lập; mỗi lỗi đóng góp ngang nhau.
Cả hai đều có thể hợp lệ, nhưng không được trộn lẫn. Tôi khuyến nghị:
- Giữ IoU trung vị/trung bình theo mask như README đang dự kiến.
- Ghi rõ cách tính trung bình theo mask hay theo lỗi vật lý.
- Bootstrap lấy mẫu lại các lỗi vật lý, giữ nguyên toàn bộ các quan sát thuộc mỗi lỗi được lấy mẫu.
- Nếu mục tiêu là đánh giá một lỗi vật lý điển hình, bổ sung số trung bình theo lỗi như một thống kê phụ, không nhất thiết thay thế chỉ số chính.
Đối với C2, F1 ghép cặp theo đơn vị cũng phải giữ toàn bộ khung thuộc đơn vị được lấy mẫu. Không bootstrap từng khung độc lập khi chúng thuộc cùng một lỗi hoặc cùng một nhóm thu nhận.
2.5. P1 — Q1 = A tốt, nhưng phải kiểm tra logic của bộ chấm
Bạn đã bổ sung giả định rằng nhãn box Hydro đầy đủ theo khung, nên khung không có đối tượng của lớp đang xét được coi là âm tính hợp lệ. Đây là một giả định được README nêu rõ, không phải điều tôi cần tự thay thế bằng một giả định khác.
Tôi khuyến nghị kiểm tra nó bằng một số assertion trong bộ chấm:
- Nếu một khung có đối tượng của lớp nhưng thiếu mask gold, khung đó không được đưa vào mask/OBB scoring.
- Nếu khung không có đối tượng của lớp, dự đoán mask/box của lớp đó vẫn được tính theo quy tắc false positive đã định, với điều kiện nhãn lớp đầy đủ.
- Nếu khung có nhiều instance thuộc cùng lớp, chỉ cần một instance thiếu mask thì khung bị loại khỏi phần mask/OBB của lớp đó theo Q1 = A.
- Không được dùng việc “không có mask” làm bằng chứng rằng “không có đối tượng”.
- Phải xuất số khung được đưa vào và loại ra cho từng lớp.
Nếu các điều kiện này đã được thực thi đúng trong score_mask, không cần sửa kiến trúc. Nhưng README hiện mô tả ý định chấm, chưa đủ để xác minh mã nguồn đã thực hiện chính xác.

3. Kiểm tra quy trình chạy hai lượt — có tối ưu không?
Tôi ủng hộ việc đổi từ một lệnh all chạy xuyên suốt sang hai lượt có điểm dừng. Với GPU 6 GB, đây là cải tiến về quản lý rủi ro và quyền kiểm soát chi phí tính toán.

Lượt 1 — Kiểm tra và lập dự toán

1. Kiểm tra licence trước mọi đường nạp SAM 3.
2. Chạy S0 và ghi bảng hợp đồng API.
3. Chạy T4 để đo VRAM, thời gian warm-up và inference.
4. Chạy T5a theo đúng cấu hình dự kiến dùng thật.
5. Kiểm tra quy ước góc OBB.
6. Ghi kết quả, ước tính thời gian GPU cho heavy và dừng chờ Andy duyệt.



Lượt 2 — Chạy chất lượng

1. Chạy tầng (a): 379 mask × ba điều kiện prompt.
2. Chạy tầng (b): Qwen 2B và 4B → SAM 3 → chấm trên gold theo Q1.
3. Ghi số liệu theo lớp, theo lỗi vật lý và các trường hợp không hợp lệ.
4. Xuất báo cáo E5; không tự đưa ra quyết định E6 thay Andy.


3.1. Một cải tiến nhỏ nên bổ sung: kiểm tra điều kiện trước khi cho phép chạy heavy
Lượt 2 nên kiểm tra một manifest kết quả từ lượt 1, thay vì chỉ dựa vào việc người chạy đã đọc báo cáo.
Manifest tối thiểu nên có:
- license_gate = PASS.
- Trạng thái S0 và đường dẫn bảng hợp đồng API.
- Trạng thái T4, peak VRAM và thời gian ước tính.
- Trạng thái T5a: PASS, FAIL hoặc BLOCKED.
- Kết quả kiểm tra quy ước OBB.
- Hash hoặc mã nhận diện cấu hình, phiên bản code và trọng số.
- Xác nhận đã được Andy cho phép chạy phần nặng.
Điểm này đặc biệt hữu ích nếu sau này có sửa code giữa hai lượt. Không nên cho phép heavy chạy với cấu hình khác cấu hình đã được dùng để ước tính thời gian hoặc kiểm tra VRAM mà không ghi rõ.
3.2. Nếu T5a FAIL thì có được chạy heavy không?
README đã nói Andy chọn bước tiếp theo sau khi T5a FAIL. Tôi khuyến nghị giữ nguyên quy tắc đó.
Không nhất thiết phải mặc định hủy mọi thử nghiệm chất lượng khi T5a FAIL. Tuy nhiên, không nên tự động chạy heavy: phải dừng và để Andy quyết định có tiếp tục để thu thập số liệu mô tả hay không. Nếu tiếp tục, báo cáo phải nêu rõ rủi ro tái lập và không trình bày các lần chạy như một kết quả tất định đã xác nhận.
Nếu T5a BLOCKED do lỗi môi trường, ưu tiên sửa môi trường trước khi tốn GPU cho hàng trăm prompt.
3.3. Ước tính thời gian GPU: cần ghi cả thời gian và số lượt thực tế
README yêu cầu điền ước tính giờ GPU trước khi chạy heavy, đây là quyết định tốt. Nhưng không nên chỉ nhân số ảnh với thời gian của một ảnh nếu warm-up, xử lý nhiều mask, giải mã mask hoặc ghi kết quả tạo thêm chi phí.
Tôi đề xuất báo cáo:
- Thời gian warm-up.
- Thời gian trung bình và khoảng dao động trên 20 khung.
- Số prompt dự kiến thực sự được xử lý ở tầng (a) và (b), sau khi loại các trường hợp không hợp lệ.
- Thời gian riêng cho Qwen 2B, Qwen 4B và SAM 3.
- Tổng giờ GPU dự kiến, kèm dự phòng được ghi rõ là ước tính.
- Tổng thời gian thực tế sau khi hoàn thành.
Không thể đưa ra một con số giờ GPU đáng tin cậy từ README hiện tại vì chưa có số đo T4 thật.
4. Double-check các định nghĩa metric
4.1. fill_ratio và outside_ratio
v0.2 đã định nghĩa rõ hai chỉ số này. Đó là một cải tiến tốt vì giúp đọc hành vi mask ngoài IoU.
Tôi đề nghị bổ sung cách xử lý các trường hợp biên:
Trường hợp	Quy tắc nên dùng
Mask rỗng	Không tính outside_ratio bằng 0; ghi N/A hoặc trạng thái riêng vì mẫu số bằng 0
Box không hợp lệ	Ghi prompt invalid cùng lý do; không tính tỷ lệ dựa trên diện tích box bằng 0
Box vượt ngoài ảnh	Ghi rõ box trước và sau clipping; dùng cùng quy ước diện tích trong toàn bộ lần chạy
Mask chạm cạnh box	Ghi touches_edge, không tự động coi đó là lỗi
Mask vượt ngoài box	Cho phép ghi nhận outside_ratio; không tự cắt mask để làm đẹp metric
Điểm cuối cùng quan trọng: nếu cắt mask theo box prompt sau khi inference thì sẽ thay đổi kết quả segmentation. Chỉ thực hiện nếu đó là một bước hậu xử lý đã được FID quy định từ trước; không tự thêm để cải thiện số đo.
4.2. iou_scores không phải IoU thực tế
README đã sửa đúng khi nói iou_scores là điểm do model tự đánh giá. Nên tiếp tục bảo đảm hai loại số liệu được đặt tên khác nhau trong JSON và báo cáo:
- predicted_iou_score: điểm do model trả về.
- mask_iou_vs_ground_truth: IoU thực tế tính với mask chuyên gia.
- mask_iou_between_runs: IoU dùng kiểm tra T5a giữa hai lần chạy.
Không nên đặt tên chung là iou cho cả ba, vì dễ dẫn đến việc dùng nhầm điểm mô hình làm bằng chứng chất lượng.
4.3. Mask và box phải được chấm riêng
Đây là điểm v0.2 đã xử lý tốt. Các tài liệu đánh giá segmentation và detection thường phân biệt IoU của mask với IoU của box; hai chỉ số trả lời hai câu hỏi khác nhau. 

ai.meta.com
+1



Tôi khuyến nghị duy trì ba nhóm kết quả độc lập:
1. Mask: mask IoU, P/R/F1 khi dữ liệu đủ điều kiện chấm.
2. Box: F1 của box từ mask so với box VLM gốc, theo các ngưỡng đã khóa.
3. OBB: IoU, góc, tâm và kích thước; giải thích giới hạn do khác biệt giữa mask và box chuyên gia.
Không cộng hoặc gộp ba nhóm thành một điểm “SAM score” duy nhất. Với dữ liệu ít, điểm tổng hợp dễ che giấu một lớp mà SAM 3 làm rất kém.

5. Rà soát cổng C0, C1, C2 và E6
Cách chia ba kết luận trong v0.2 là đúng. Tôi đề xuất làm rõ thêm cách xử lý các trạng thái chưa đủ dữ liệu để tránh báo cáo “ĐẠT” quá rộng.
Thành phần	Câu hỏi	Kết quả nên cho phép
C0 — Kỹ thuật	API, licence, VRAM, T5a, OBB và log có đạt điều kiện?	ĐẠT / KHÔNG ĐẠT; T5a ghi trạng thái riêng
C1 — Tầng (a)	SAM 3 làm gì khi box đúng hoặc sát mask?	Chỉ báo theo lớp, có bất định
C2 — Tầng (b)	Qwen → SAM 3 hoạt động thế nào trên gold?	Box metric trên toàn bộ tập đủ nhãn box; mask/OBB chỉ trên subset hợp lệ
E6 — Quyết định sử dụng	Có đủ tốt để dùng cho từng lớp không?	Andy quyết định riêng theo lớp
Tôi không khuyến nghị đổi quy tắc EXP ĐẠT = C0 đạt, vì đó là định nghĩa đã chốt. Thay vào đó, cần ghi rõ trong báo cáo cuối:
EXP-003 ĐẠT theo C0 chỉ xác nhận tính hợp lệ kỹ thuật của phép thử. Kết quả C1/C2 được báo cáo độc lập; không tự động suy ra quyết định dùng SAM 3.

Nếu C1/C2 thiếu dữ liệu, hãy ghi “chỉ báo mô tả” hoặc “chưa đủ bằng chứng” thay vì biến trạng thái đó thành đạt hoặc không đạt chất lượng.
5.1. T5a: không bật deterministic riêng là đúng mục tiêu, nhưng cần ghi chính xác
README v0.2 ghi T5a phải dùng đúng cấu hình lượt thật, không bật chế độ tất định riêng cho T5. Tôi đồng ý nếu câu hỏi là liệu cấu hình inference thực tế có cho kết quả lặp lại 100% hay không.
Tuy nhiên, nên lưu rõ cấu hình deterministic hiện có ở thời điểm chạy. Nếu ứng dụng vốn đã bật các tùy chọn deterministic thì không cần tắt chúng chỉ để T5a “tự nhiên” hơn. Nếu chưa bật, không nên bật riêng cho T5a rồi tuyên bố cấu hình vận hành mặc định tất định.
PyTorch lưu ý rằng các thuật toán deterministic có thể chậm hơn và tính tái lập không được đảm bảo xuyên phiên bản hoặc nền tảng. 

PyTorch 2.14 documentation
+1



T5a vẫn nên giữ tiêu chí mask nhị phân trùng 100%. Đây là một tiêu chí chặt và dễ kiểm tra. Nếu thất bại, các số pixel khác, IoU giữa hai lần chạy và sai khác biên là dữ liệu chẩn đoán, không phải lý do tự hạ tiêu chí.
6. Những kiểm tra trong mã nguồn tôi sẽ yêu cầu trước khi ký duyệt
README v0.2 mô tả thiết kế tốt hơn, nhưng có một số lỗi chỉ có thể phát hiện bằng cách xem mã. Tôi không khẳng định các lỗi này đang tồn tại; đây là các điểm cần xác minh trong exp003.py, sam3_run.py, geometry.py và bộ chấm FID-005.

1. Licence gate phải bao phủ mọi đường nạp
Không chỉ lệnh all mà cả heavy, gọi trực tiếp hàm chạy SAM 3, kiểm thử API và các đường chạy phụ đều phải bị chặn khi licence chưa hợp lệ. Thử khô nên chứng minh được việc chặn này mà không nạp trọng số.




2. Tọa độ và ánh xạ prompt
Với 3 box, xác nhận mỗi mask được ánh xạ đúng box tương ứng; với ảnh nửa kích thước, xác nhận tọa độ prompt, kích thước ảnh và mask được chuyển đổi nhất quán. Không giả định rằng số mask luôn bằng số prompt nếu API chưa xác nhận.




3. Xử lý đầu ra nhiều mask
Với point prompt, nếu API trả nhiều mask, phải xác nhận iou_scores được ghép đúng với từng mask và quy tắc chọn mask cao nhất thực sự là quy tắc đã chốt. Không dùng điểm do model trả về như ground-truth IoU.




4. Matching và F1
Xác nhận Hungarian matching được thực hiện theo lớp, ngưỡng IoU áp dụng đúng, một ground truth không bị ghép với nhiều dự đoán, và các dự đoán dư/bỏ sót được tính đúng. Khi so box gốc với box từ mask, phải giữ cùng dữ liệu và quy tắc scoring.




5. Nhật ký và khả năng truy xuất
Mỗi prompt cần một bản ghi có ID, lớp, ảnh, nguồn prompt, trạng thái hợp lệ, lý do, cấu hình, thời gian và liên kết đến đầu ra. Phải phân biệt dữ liệu thật với --fake; kết quả giả lập không được ghi vào cùng vùng kết quả như thể đã chạy SAM 3 thật.




6. Tái lập giữa hai lượt
Lưu hash cấu hình, phiên bản code, nhận diện trọng số và các file đầu vào. Nếu cấu hình thay đổi sau lượt 1, cảnh báo và yêu cầu đo lại những điều kiện bị ảnh hưởng trước khi chạy heavy.



7. Bản sửa cuối cùng tôi khuyến nghị cho README v0.2
Tôi không đề nghị viết lại toàn bộ README. Chỉ cần bổ sung hoặc sửa bốn nội dung dưới đây.
Sửa 1 — Đổi tên “trần box”
Vị trí: mục 2.3, C2
Thay “trần box của mask hoàn hảo từ (a)” bằng “mốc tham chiếu hình học từ mask chuyên gia trên TRAIN”, cho đến khi xác nhận được phép tính trần trực tiếp trên subset gold có mask. Ghi tập ảnh và cách tính hai số 90,5% và 71,5%.

Sửa 2 — Xác định rõ kiểm tra góc OBB
Vị trí: mục 2.1, Kiểm góc; mục 2.3, C0
Tách kiểm tra quy ước góc bằng hình tổng hợp đã biết trước khỏi đối chiếu hình học với 19 cặp nhãn chuyên gia. Không dùng việc “chạy xong” để thay cho việc xác nhận đúng quy ước.

Sửa 3 — Chốt estimand của bootstrap
Vị trí: mục 2.3, C1/C2
Ghi rõ IoU trung bình được tính theo mask hay theo lỗi vật lý; bootstrap lấy mẫu theo lỗi vật lý và giữ các quan sát thuộc cùng lỗi trong một cụm. Với so sánh ghép cặp, tính chênh lệch trên cùng đơn vị.

Sửa 4 — Thêm điều kiện cho phép chạy lượt 2
Vị trí: phần hướng dẫn chạy PowerShell
Lượt 2 chỉ được bắt đầu sau khi có kết quả lượt 1, cổng licence hợp lệ, ước tính thời gian GPU, cấu hình được nhận diện rõ và quyết định tiếp tục của Andy. Nếu T5a FAIL/BLOCKED, dừng chờ quyết định thay vì tự chạy tiếp.

8. Quyết định đề xuất
Khuyến nghị: duyệt có điều kiện

Có thể duyệt kiến trúc v0.2. Chưa nên ký duyệt để chạy heavy cho đến khi làm rõ các điểm P0.
Đây là khuyến nghị thẩm định thiết kế, không phải xác nhận rằng mã nguồn đã vượt qua các kiểm tra.

Trước lượt 1
- Xác nhận licence gate hoạt động ở mọi đường nạp.
- Chốt cách gọi và diễn giải mốc box của mask hoàn hảo.
- Bổ sung tiêu chí kiểm tra quy ước góc OBB.
  Sau lượt 1, trước heavy
- Kiểm tra kết quả S0 và T4 có đủ để ước tính tài nguyên không.
- Xử lý trạng thái T5a theo đúng PASS/FAIL/BLOCKED.
- Xác nhận cấu hình lượt 2 và quyết định cho phép chạy.
  Sau lượt 2
- Báo cáo C0, C1, C2 riêng biệt.
- Giữ rõ giới hạn của mask gold lượt quay 1 và số lỗi vật lý ít.
- Chuyển quyết định “good enough?” từng lớp cho E6 của Andy.

Kết luận cuối: v0.2 đã đạt mức thiết kế thực nghiệm tốt hơn rõ rệt so với v0.1. Ba quyết định tôi đánh giá đặc biệt đúng là dùng tight_box như phép chẩn đoán oracle, không đánh đồng box F1 với mask quality, và tách lượt kiểm tra tài nguyên khỏi lượt chạy nặng. Các điểm còn lại chủ yếu là làm chặt định nghĩa chỉ số và tiêu chí xác nhận, không cần thay đổi kiến trúc tổng thể.
Một lưu ý cuối: vì đây là đánh giá README chứ chưa phải đánh giá code, tôi chưa thể xác nhận rằng logic của score_mask, geometry và licence gate thực sự khớp với thiết kế. Nếu mục tiêu tiếp theo là ký duyệt để chạy thật, bước có giá trị cao nhất là kiểm tra trực tiếp ba phần mã đó cùng exp003.py, thay vì tiếp tục mở rộng tài liệu ở mức khái niệm.