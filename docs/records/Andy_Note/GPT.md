Báo cáo thẩm định kỹ thuật LVL-EXP-003 v0.1 — SAM 3: Box/Point → Mask → OBB
Ngày đánh giá: 12/10/2026 · Cơ sở: README LVL-EXP-003 v0.1, nội dung LVL-CONS-020 đã cung cấp và các quyết định thiết kế LVL được ghi nhận trước đó.
1. Kết luận điều hành
Sau khi có README đầy đủ hơn, tôi đánh giá kế hoạch EXP-003 có cấu trúc thực nghiệm hợp lý và có thể triển khai sau khi làm rõ một số điểm quan trọng. README đã giải quyết tốt nhiều vấn đề của một thử nghiệm kỹ thuật nghiêm túc: tách hai tầng đánh giá, khóa trước tiêu chí, không dùng TEST, không chọn ngưỡng theo gold, kiểm tra API thật trước khi chạy hàng loạt và tách việc đo GPU theo từng pha.
Tuy nhiên, có một điểm cần phân biệt rõ: EXP-003 có thể đạt C0 về tính hợp lệ của phép đo nhưng điều đó không có nghĩa SAM 3 đạt chất lượng tốt hoặc sẵn sàng dùng trong sản phẩm. Theo README, EXP được tuyên bố ĐẠT khi C0 đạt; C1 và C2 là các chỉ báo chất lượng, còn quyết định “good enough?” thuộc E6 của Andy. Đây là cách tách cổng kỹ thuật khỏi quyết định sản phẩm hợp lý, nhưng báo cáo cuối phải thể hiện thật rõ ba kết luận độc lập:
- Tính hợp lệ kỹ thuật: API, hợp đồng đầu vào/đầu ra, VRAM, tính tất định và nhật ký chạy có đáp ứng yêu cầu không?
- Bằng chứng chất lượng: SAM 3 tạo mask/OBB tốt đến đâu trong từng điều kiện đã thử?
- Quyết định sử dụng: Andy có chấp nhận chất lượng đó cho bước tiếp theo hay không?
Không được suy ra kết luận thứ ba chỉ từ việc thử nghiệm đạt C0.
Khuyến nghị tổng thể
Giữ nguyên kiến trúc thử nghiệm hai tầng (a)/(b).
Tầng (a) trả lời SAM 3 có khả năng tạo mask khi được cung cấp box chuyên gia hay không; tầng (b) trả lời pipeline thực tế với box từ Qwen có tạo ra kết quả tốt hơn hay kém hơn.


Cần làm rõ trước khi chạy chính thức: Q1 về gold thiếu mask; Q4 về cách diễn giải “SAM 3 giúp hay hại”; cách tính khoảng tin cậy theo lỗi vật lý; và ý nghĩa của kiểm tra tất định T5a.


Giữ nguyên các quyết định đã chốt: không mở TEST, không dùng gold để train hoặc điều chỉnh prompt/ngưỡng/hậu xử lý, không chạy Qwen và SAM 3 đồng thời trên GPU 6 GB, và không suy rộng kết quả Hydro sang khách hàng thật.



Một giới hạn quan trọng: README cho biết EXP chưa chạy và mục kết quả vẫn để trống. Vì vậy, báo cáo này thẩm định thiết kế và tính hợp lệ dự kiến của phương pháp, không phải kết quả thực nghiệm của SAM 3. Các điểm dưới đây được phân biệt giữa yêu cầu ghi trong README, nhận định kỹ thuật và đề xuất bổ sung.
2. Đánh giá cấu trúc thử nghiệm và dữ liệu
2.1. Hai tầng đánh giá là thiết kế đúng

Tầng (a) — SAM 3 khi box đã đúng
379 mask chuyên gia trên TRAIN v3 · ngoài gold


Câu hỏi được trả lời: Nếu vị trí đối tượng đã được xác định tương đối tốt, SAM 3 có tạo được mask tốt hơn việc lấp đầy box không?
Đây là thử nghiệm cô lập khâu segmentation. Dùng box chuyên gia độc lập với mask để tạo prompt là hợp lý vì không lấy chính mask mục tiêu để tạo box đầu vào. Tuy nhiên, box chuyên gia chuyển từ rotated box sang AABB vẫn có thể chứa nhiều nền.
Cách diễn giải: Chất lượng SAM 3 có điều kiện theo loại box đầu vào đã thử, không phải trần tuyệt đối về khả năng segmentation của mô hình.


Tầng (b) — Pipeline thực tế với box Qwen
289 khung gold v1 · Qwen3-VL-2B và 4B


Câu hỏi được trả lời: Khi box do Qwen cung cấp, bước SAM 3 có cải thiện mask hoặc kết quả hình học không, và nó có làm giảm chất lượng so với box VLM gốc không?
Đây là đánh giá pipeline gần với sử dụng thực tế hơn. Nó kết hợp hai nguồn sai số: box từ VLM và quá trình chuyển box/điểm thành mask.
Cách diễn giải: Kết quả phản ánh tổ hợp Qwen + SAM 3 + quy tắc hậu xử lý trên bộ dữ liệu này. Nó không tự chứng minh SAM 3 tốt hoặc xấu độc lập với chất lượng box.


Điểm mạnh lớn nhất của thiết kế là không trộn lẫn hai câu hỏi này. Nếu tầng (a) tốt nhưng tầng (b) kém, hướng điều tra ưu tiên là chất lượng box VLM, quy tắc chuyển tọa độ và các trường hợp box không bao phủ đối tượng. Nếu tầng (a) đã kém, cần kiểm tra prompt, hành vi API và đặc tính đối tượng trước khi quy trách nhiệm cho Qwen.
Tuy nhiên, có một giới hạn đã được README ghi nhận: tầng (a) và (b) dùng các tập ảnh khác nhau. Vì vậy, không được lấy chênh lệch số đo giữa hai tầng làm một phép so sánh trực tiếp. Chỉ được so sánh hai phương pháp trên cùng ảnh, cùng instance và cùng quy tắc chấm.
2.2. Dữ liệu theo lớp và mức độ chắc chắn
Lớp	Mask TRAIN dùng ở tầng (a)	Số lỗi vật lý ở tầng (a)	Đơn vị có mask gold ở tầng (b)
bent	30	7	1
broken	60	15	2
crushed	60	16	3
deposit	60	25	4
long scratch	60	15	2
spaced strand	60	37	4
welded strand	49	9	1
Các con số này dẫn đến ba hệ quả:
1. Tầng (a) là nguồn bằng chứng chính về mask, nhưng số lỗi vật lý vẫn thấp ở một số lớp. Nhiều mask hoặc nhiều khung của cùng một lỗi không tương đương với nhiều lỗi vật lý độc lập.
2. Tầng (b) không đủ để xếp hạng ổn định chất lượng mask giữa các lớp. Với chỉ 1–4 đơn vị có mask gold, số đo theo lớp phải được xem là mô tả trường hợp đã quan sát, không phải ước lượng đáng tin cậy cho mọi lỗi tương lai.
3. Các lớp có số lượng khác nhau đáng kể. Không nên chỉ đưa một điểm trung bình gộp toàn bộ dữ liệu mà không trình bày kết quả riêng từng lớp.
README đã chủ động ghi rõ giới hạn này; tôi khuyến nghị giữ nguyên. Không nên bổ sung một ngưỡng chất lượng tổng hợp để biến các dữ liệu ít thành kết luận chắc chắn hơn mức bằng chứng cho phép.
2.3. Vấn đề split và gold đã từng được dùng
README cho biết các khung dev20 đã từng được sử dụng để kiểm tra thang tọa độ Qwen trong EXP-002 B4; tầng (a) nằm trên TRAIN ngoài gold; tầng (b) sử dụng 289 khung gold đã được dùng để chấm box EXP-002.
Điều này không tự động làm vô hiệu phép thử. Tuy nhiên, cần giữ rõ ranh giới:
- dev20 có thể dùng để kiểm tra API, kích thước ảnh, tọa độ và VRAM; không nên dùng kết quả ở đó để tuyên bố chất lượng tổng quát.
- Dùng đầu ra Qwen đã cố định của EXP-002 làm prompt cho SAM 3 là hợp lý để đánh giá tác động của bước segmentation lên các box ấy.
- Chạy cả 2B và 4B theo kế hoạch đã khóa trước giúp tránh việc chọn một model sau khi xem kết quả rồi trình bày điểm của model thắng như thể đó là phép đánh giá độc lập.
- Sau khi xem gold, không điều chỉnh prompt, threshold, hậu xử lý hay quy tắc chấm rồi tiếp tục gọi cùng tập gold là bằng chứng độc lập. Nếu có thay đổi dựa trên kết quả, phải ghi nhận đó là một vòng phát triển thích nghi.
Đây là điểm cần thực hiện nghiêm túc trong vận hành, không chỉ ghi trong README.
3. Thẩm định từng câu hỏi Q1–Q2 trong README
Q1 — Gold có box nhưng thiếu mask: nên chọn A, B hay C?
Khuyến nghị: chọn A làm phương án chính, nhưng phải bổ sung điều kiện về tính đầy đủ của nhãn.
Phương án A chỉ chấm mask/OBB trên những khung mà mọi instance gold thuộc lớp đang đánh giá đều có mask. Đây là cách đơn giản và dễ kiểm toán hơn phương án B, đồng thời vẫn giữ được đánh giá mask/OBB ở tầng (b), thay vì bỏ hoàn toàn như phương án C.
Điều kiện quan trọng là phải phân biệt:
- Instance đã được xác nhận có mask gold: có thể chấm IoU mask và OBB theo quy tắc đã định.
- Instance có box gold nhưng không có mask: không thể giả định box đó chính là mask hoặc dùng nó để tính IoU mask.
- Khung không có đối tượng của lớp đang chấm: chỉ được tính là âm tính hợp lệ nếu nhãn của lớp đó được xác nhận đầy đủ trên khung.
- Khung có đối tượng nhưng mask bị thiếu: không được coi như khung âm tính và đếm dự đoán tương ứng là false positive chỉ vì thiếu nhãn mask.
Tôi không khuyến nghị phương án B làm phương án chính ở phiên bản này. Ignore region có thể hữu ích nếu nhãn không đầy đủ, nhưng cần định nghĩa chính xác cách xử lý dự đoán giao với vùng bỏ qua, dự đoán chỉ giao một phần, và cách tính precision/recall. Đó là thay đổi đáng kể đối với bộ chấm, không nên thêm vội trong một EXP đang kiểm tra hành vi API.
Phương án C chỉ nên là phương án dự phòng nếu dữ liệu mask gold không đủ để tạo được tập con đánh giá hợp lệ. Nó không trả lời được câu hỏi mask thực tế của tầng (b).
Điều cần thêm vào README:
1. Quy tắc xác định một khung đủ điều kiện chấm mask cho từng lớp.
2. Số khung và số đơn vị vật lý được đưa vào, bị loại ra theo từng lớp và lý do.
3. Xác nhận nhãn trên các khung âm tính có đầy đủ đối với lớp đang đánh giá hay không.
4. Báo cáo rõ kết quả tầng (b) là kết quả trên mask-evaluable subset, không đại diện cho toàn bộ 289 khung.
5. Phần “giúp hay hại” vẫn có thể tính trên toàn bộ 289 khung nếu mục tiêu so sánh là box và nhãn box đầy đủ.
Q2 — Có nên chạy cả Qwen 2B và 4B ở tầng (b)?
Có. Giữ nguyên quyết định chạy cả hai.
Lý do: kế hoạch đã chốt trước cả hai model, nên kết quả sẽ cho biết SAM 3 phản ứng thế nào với hai bộ box khác nhau mà không cần lựa chọn model dựa trên kết quả gold.
Tuy nhiên, cần trình bày đúng phạm vi kết luận. Đây là so sánh trên tập gold đã sử dụng trong EXP-002, không phải kiểm chứng độc lập trên một tập test chưa mở. Nếu một model cho kết quả tốt hơn, có thể báo cáo quan sát đó, nhưng không nên dựa vào chính so sánh này để chọn model rồi tuyên bố kết quả lựa chọn đã được xác nhận độc lập.
4. Thẩm định các vấn đề kỹ thuật cần bổ sung hoặc làm rõ
README chỉ nêu Q1 và Q2 trong mục Andy cần quyết. Những vấn đề dưới đây là các điểm tôi khuyến nghị bổ sung vào bản kế hoạch trước khi chạy chính thức, không phải các quyết định đã được Andy phê duyệt.
Q3 — Mốc “mask = lấp đầy box” có hợp lý không?
Có. Giữ làm baseline hình học đơn giản, nhưng không gọi nó là một phương án segmentation cạnh tranh với SAM 3.
Baseline này trả lời một câu hỏi hữu ích: nếu không chạy segmentation mà chỉ tô kín box, mask IoU sẽ đạt bao nhiêu? Đây là đối chứng đơn giản, dễ tái lập và giúp xác định SAM 3 có thêm giá trị hình học hay không.
Tuy nhiên, README đã nói đúng rằng đây chỉ là mốc dưới thô. Một mask lấp đầy box có thể đạt kết quả tương đối tốt với lỗi dạng khối, nhưng sẽ kém với vết xước dài, dây mảnh hoặc đối tượng có hình dạng phức tạp. Do đó, không nên lấy baseline này làm tiêu chuẩn chất lượng sản phẩm.
Cách tính chênh lệch nên giữ như sau:
\[
\Delta_i = IoU_{\mathrm{SAM3},i} - IoU_{\mathrm{fillbox},i}
\]

Tính chênh lệch trên cùng instance, sau đó bootstrap theo lỗi vật lý. Không nên lấy trung bình IoU SAM 3 trừ trung bình IoU baseline từ hai tập khác nhau.
Báo cáo nên có:
- IoU trung vị và trung bình của SAM 3.
- IoU trung vị và trung bình của fill-box baseline.
- Chênh lệch ghép cặp \(\Delta\) và KTC 95%.
- Số lỗi vật lý độc lập, số mask và số instance trong từng lớp.
Với số lỗi vật lý chỉ từ 7 đến 37 tùy lớp, khoảng tin cậy có thể rộng và không ổn định. Cần trình bày độ bất định thay vì chỉ xếp hạng các lớp theo điểm trung bình.
Có thể nghiên cứu SAM 2.1 làm đối chứng ở một EXP sau, nhưng tôi không khuyến nghị thêm vào EXP-003 hiện tại. Việc đó sẽ làm tăng khối lượng chạy và thêm biến số khi mục tiêu trước mắt là xác minh SAM 3 trên RTX 2060 6 GB.
Q4 — “SAM 3 giúp hay hại” khi so box từ mask với box VLM gốc
Đây là điểm tôi đánh giá cần làm rõ nhất sau Q1.
README định nghĩa:
\[
\Delta F1 =
F1_{\mathrm{box\ từ\ mask}} -
F1_{\mathrm{box\ VLM}}
\]

Công thức có thể dùng để trả lời một câu hỏi hẹp: thay đổi từ box VLM sang box được suy ra từ mask có cải thiện chỉ số box hay không? Nhưng nó không trực tiếp đo chất lượng mask.
Lý do: gold box được chuyển từ expert rotated box sang AABB. Trong khi đó, box suy ra từ mask có thể ôm sát hình dạng đối tượng hơn, nhưng không nhất thiết trùng với AABB của expert box. Một mask tốt vẫn có thể tạo box không khớp hoàn toàn với nhãn box đang dùng.
Tôi đề xuất giữ phép so sánh F1 trong README vì nó phản ánh một phần tính hữu ích của pipeline hiện tại, nhưng sửa cách diễn giải:
- Box metric: đo khả năng tương thích với nhãn box hiện có.
- Mask metric: đo chất lượng phân đoạn trên subset có mask gold đầy đủ.
- OBB metric: đo chất lượng hình học theo quy tắc OBB đã chốt.
Không nên lấy \(\Delta F1\) box làm bằng chứng duy nhất rằng SAM 3 cải thiện hoặc làm giảm chất lượng mask.
Với tầng (b), nên báo cáo chênh lệch box F1 ở các ngưỡng IoU 0.3, 0.5 và 0.7 đã định trước, dùng cùng khung và cùng quy tắc ghép cặp. Nếu thực hiện bootstrap, cần lấy mẫu lại theo lỗi vật lý hoặc đơn vị độc lập, không coi mọi khung video là mẫu độc lập.
Q5 — T5a có nên bắt buộc mask trùng từng pixel 100%?
Giữ tiêu chí 100% như một phép kiểm tra nghiêm ngặt, nhưng không được mặc định rằng SAM 3 chắc chắn đạt.
README yêu cầu nạp model hai lần riêng biệt, chạy cùng đầu vào trên 20 khung dev và ghi số pixel khác nhau. Đây là một bài kiểm tra tái lập tốt. Tuy nhiên, kết quả phụ thuộc vào toàn bộ môi trường phần mềm và phần cứng, không chỉ trọng số mô hình.
Tài liệu PyTorch nêu rõ torch.use_deterministic_algorithms(True) sẽ chọn thuật toán tất định khi có thể; nếu không có thuật toán tất định phù hợp, một số thao tác sẽ phát sinh lỗi. Tùy chọn này cũng không tự đảm bảo mọi ứng dụng đều tái lập hoàn toàn. 

PyTorch 2.14 documentation
+1



Tôi đề xuất T5a thực hiện theo trình tự:
1. Chạy hai lượt độc lập, mỗi lượt nạp model riêng, cùng ảnh, prompt, kích thước, dtype, cấu hình và quy tắc hậu xử lý.
2. Cố định seed và bật chế độ deterministic của PyTorch nếu tương thích với pipeline.
3. Ghi phiên bản PyTorch, Transformers, CUDA, driver, GPU, dtype, cấu hình inference và trạng thái các tùy chọn deterministic.
4. So sánh mask nhị phân sau khi áp dụng cùng threshold, không chỉ so sánh iou_scores.
5. Nếu không trùng, ghi số pixel khác, IoU giữa hai mask, tỷ lệ pixel khác trên ảnh, và nếu có thể, sai khác ở biên mask.
Kết quả T5a cần được phân loại rõ:
- PASS: hai lượt tạo mask trùng hoàn toàn.
- FAIL: hai lượt khác mask và đã xác nhận khác biệt thực sự.
- BLOCKED: chưa thể kết luận vì lỗi môi trường hoặc hành vi API chưa được giải quyết.
Không được tự nới từ 100% xuống một tỷ lệ thấp hơn sau khi thấy kết quả. Nếu không đạt, báo cáo đúng thực tế và đề xuất quyết định tiếp theo.
Q6 — Một điểm tham chiếu có đủ cho vết xước dài hoặc dây mảnh không?
Trong tầng (a), điểm lấy từ geometry.reference_point được xây dựng từ thông tin tham chiếu của đối tượng. Nếu điểm được xác định từ mask chuyên gia, đó là một oracle point: điểm có lợi thế vì được biết hình dạng mục tiêu.
Điểm này vẫn hữu ích để trả lời câu hỏi: SAM 3 có phản ứng ra sao khi được cung cấp một điểm nằm trong đối tượng? Nhưng không nên coi đó là điểm mà Qwen sẽ cung cấp trong sử dụng thực tế.
Với các lớp như long scratch và spaced strand, một điểm đơn có thể không đủ để phân biệt đối tượng với cấu trúc lân cận. Đây là rủi ro cần quan sát trong kết quả, không phải lý do để tự thay đổi prompt sau khi xem điểm số.
Khuyến nghị:
- Giữ so sánh box và point như kế hoạch.
- Ghi rõ điểm ở tầng (a) là điểm tham chiếu oracle.
- So sánh box và point trên cùng các instance, cùng ảnh, cùng điều kiện chấm.
- Báo cáo riêng từng lớp, nhất là các lớp mảnh và dài.
- Không kết luận “point kém box trong thực tế” chỉ từ so sánh với oracle point.
Nếu Qwen chưa có đầu ra point thực tế, không cần bổ sung một chiến lược sinh point mới vào EXP-003. Đó nên là một thử nghiệm riêng khi có nhu cầu.
Q7 — OBB lấy từ toàn bộ mask có thể sai về ý nghĩa hình học không?
Có thể, đặc biệt với mask gồm nhiều thành phần rời nhau.
Theo quy ước đã chốt, OBB được suy ra từ toàn bộ pixel foreground bằng cùng hàm min-area rectangle cho cả mask dự đoán và mask gold. Cách này có ưu điểm là nhất quán, dễ tái lập và không tạo ra hai quy tắc khác nhau cho prediction và ground truth.
Nhưng nếu mask có nhiều mảnh rời nhau, OBB có thể bao trùm cả khoảng trống giữa các mảnh. Với lỗi dài và mảnh, chỉ một vài pixel ngoài biên cũng có thể làm thay đổi góc hoặc kích thước OBB đáng kể.
Khuyến nghị:
1. Giữ quy tắc OBB đã chốt; không đổi cách tính chỉ để làm kết quả tốt hơn.
2. Ghi số thành phần liên thông của mask và cảnh báo khi OBB bao trùm nhiều mảnh rời nhau.
3. Báo cáo IoU OBB, góc và tâm cùng với mask IoU, không dùng OBB như chỉ số thay thế hoàn toàn cho mask.
4. Có thể dùng expert rotated box để kiểm tra quy ước góc, thứ tự tọa độ và cách chuẩn hóa hình học.
5. Không thay mask-derived gold OBB bằng expert OBB trong cùng chỉ số mà không định nghĩa rõ đó là một phép đánh giá khác.
Đặc biệt, nếu hệ thống dùng OBB trong bước xuất nhãn, cần xác minh quy ước góc, chiều rộng/chiều cao và hệ tọa độ trước khi diễn giải sai số OBB như lỗi segmentation.

5. Đánh giá S0, T4 và tiêu chí C0
S0 — API spike
S0 là bước đúng và nên chạy trước tất cả các thử nghiệm chất lượng. README yêu cầu thử một box, nhiều box, box không hợp lệ, point, nhiều point và ảnh giảm kích thước; đồng thời ghi cấu trúc đầu ra, số mask, iou_scores, thời gian, VRAM và phiên bản thư viện.
Điểm tôi khuyến nghị bổ sung là một bảng hợp đồng API rõ ràng cho từng tình huống:
Trường hợp	Điều cần xác nhận
Một box	Hình dạng và số lượng đầu ra có đúng với FID-004 không?
Ba box	Kết quả có ánh xạ đúng về từng prompt không?
Box diện tích 0	API từ chối, bỏ qua hay trả đầu ra?
Box ngoài ảnh	Hành vi thực tế và thông báo lỗi là gì?
Box 2 px	Có hợp lệ về mặt API và tạo ra đầu ra nào?
Một điểm	Định dạng tọa độ và số mask trả về?
Nhiều điểm	Có phân biệt positive/negative point không, và ánh xạ đầu ra ra sao?
Ảnh nửa kích thước	Kích thước đầu vào, tọa độ prompt và mask đầu ra có nhất quán không?
Không nên tự viết logic bù để ép API trả kết quả theo giả định của FID. Nếu hành vi thật khác hợp đồng thiết kế, dừng và sửa hợp đồng như README đã quy định.
iou_scores cũng cần được hiểu là điểm chất lượng do mô hình trả về, không mặc nhiên là IoU thực tế với mask chuyên gia. Chỉ số chất lượng thực tế vẫn phải được tính bằng đối chiếu mask dự đoán với ground truth.
T4 — VRAM trên RTX 2060 6 GB
Nguyên tắc chạy Qwen rồi giải phóng trước khi nạp SAM 3 là phù hợp với giới hạn GPU của dự án. Tuy nhiên, ngưỡng 5,5 GB và 0 OOM là điều kiện thử nghiệm, không phải điều đã được chứng minh trước.
Tôi đề xuất ghi ít nhất:
- VRAM nền trước mỗi pha.
- VRAM peak trong warm-up và inference.
- VRAM đã cấp phát và VRAM được PyTorch giữ lại, nếu có thể lấy từ allocator.
- Mức VRAM hệ thống/GPU quan sát được bằng công cụ ngoài PyTorch.
- Thời gian warm-up, thời gian một ảnh và thời gian trung bình trên 20 khung.
- Kết quả giải phóng model, bộ nhớ GPU và trạng thái trước khi chuyển pha.
Lưu ý: VRAM hiển thị từ PyTorch không nhất thiết bằng toàn bộ VRAM mà hệ thống GPU đang sử dụng. Cần chọn cách đo rõ ràng và không trộn các loại số đo trong cùng một cột.
Nếu Qwen hoặc SAM 3 vượt 5,5 GB, hoặc có OOM, hãy ghi nhận đúng tiêu chí C0 là không đạt. Không nên tự giảm kích thước ảnh hoặc đổi dtype sau khi thấy kết quả rồi ghi chung vào cùng lần chạy. Nếu cần thử cấu hình khác, tạo một lần chạy được ghi rõ cấu hình riêng.
C0 — “ĐẠT” chỉ có nghĩa phép đo hợp lệ
Đây là một điểm trong README tôi ủng hộ. C0 yêu cầu cổng licence, API, VRAM, ghi nhận T5a và mỗi prompt có một dòng valid hoặc invalid kèm lý do.
Nhưng nên trình bày ở phần kết luận theo dạng:
Cổng	Kết luận được phép đưa ra
C0	Hạ tầng và phép đo có đáp ứng các điều kiện đã chốt không?
C1	SAM 3 có tạo mask/OBB hữu ích trong điều kiện box chuyên gia không?
C2	Pipeline Qwen → SAM 3 hoạt động ra sao trên gold có điều kiện đánh giá hợp lệ?
E6	Andy có chấp nhận chất lượng để chuyển sang bước tiếp theo không?
C1 và C2 có thể cho kết quả tốt hoặc xấu mà không thay đổi định nghĩa của C0. Một EXP đạt C0 nhưng C1/C2 yếu vẫn là một thử nghiệm kỹ thuật hợp lệ, chỉ là chưa chứng minh được chất lượng mong muốn.
6. Các điểm cần chốt về báo cáo số liệu
Tôi đề xuất bổ sung các quy ước sau để tránh kết quả đẹp nhưng dễ hiểu sai.
6.1. Bootstrap và khoảng tin cậy
- Bootstrap theo lỗi vật lý/đơn vị độc lập, không bootstrap từng khung như các quan sát độc lập nếu nhiều khung thuộc cùng lỗi.
- Với so sánh SAM 3 và fill-box, lấy mẫu lại cùng đơn vị cho cả hai phương pháp rồi tính chênh lệch.
- Với “SAM giúp hay hại”, dùng bootstrap ghép cặp theo đơn vị trên cùng các khung.
- Ghi số đơn vị vật lý thực sự tham gia bootstrap và cách xử lý đơn vị có nhiều mask.
- Với lớp chỉ có một vài đơn vị, hiển thị kết quả từng đơn vị hoặc chỉ số mô tả; không đưa ra kết luận tổng quát chỉ vì KTC 95% được tính ra.
6.2. Quy tắc ghép cặp và ngưỡng IoU
README nêu Hungarian matching, IoU 0.3 và báo cáo thêm 0.5/0.7. Điều này phù hợp với mục tiêu đo chất lượng detection/segmentation ở nhiều mức khắt khe khác nhau.
Cần bảo đảm các lần chấm dùng cùng quy tắc ghép cặp và cùng ngưỡng khi so sánh các phương pháp. COCO API cũng tách loại đánh giá box và segmentation, và hỗ trợ cấu hình các ngưỡng IoU; điều đó củng cố nguyên tắc không trộn box metric và mask metric thành cùng một kết luận. 

GitHub
+1



Ngoài ra, nên ghi rõ:
- Quy tắc xử lý dự đoán không có đối tượng ghép cặp.
- Quy tắc xử lý nhiều dự đoán trùng cùng một ground truth.
- Cách tính end-to-end IoU khi bỏ sót ground truth.
- Cách xử lý lớp không có ground truth hợp lệ trong một tập con.
Đây là các chi tiết triển khai bộ chấm, không phải đề nghị thay đổi kiến trúc FID-005.
6.3. fill_ratio và outside_ratio
README yêu cầu ghi hai chỉ số này nhưng phần nội dung được cung cấp chưa định nghĩa công thức. Cần ghi công thức cụ thể trước khi chạy, chẳng hạn:
- fill_ratio: tỷ lệ diện tích mask trên diện tích box prompt.
- outside_ratio: tỷ lệ pixel mask nằm ngoài box prompt trên tổng pixel mask.
Đây là đề xuất định nghĩa, không phải khẳng định README hiện đã dùng các công thức đó. Nếu ý nghĩa dự kiến khác, cần giữ định nghĩa chính thức của dự án và ghi vào README.
Các chỉ số này có thể giúp phát hiện mask phủ gần hết box, mask tràn khỏi box hoặc hành vi bất thường. Nhưng chúng không thay thế IoU với ground truth.

7. Kiểm soát licence và phạm vi dữ liệu
README ghi rõ phải qua model_licences.sam3 trước khi chạy và trọng số tại D:\Auto_Label\models\sam3 chỉ được đọc, không tải lại. Đây là một cổng bắt buộc, không phải một thủ tục nên hoàn thiện sau.
Không nên chạy S0 bằng SAM 3 thật, kể cả chỉ một ảnh, trước khi cổng licence xác nhận được phép sử dụng cho dự án và mục đích thử nghiệm này. Việc đã dùng model trong dự án khác không tự động cấp quyền sử dụng trong LVL hoặc trên dữ liệu khách hàng. 
Trang chính thức của Meta mô tả SAM 3 có thể dùng prompt hình ảnh như box và các loại prompt khác để phân đoạn đối tượng; tuy nhiên, mô tả năng lực kỹ thuật không thay thế việc kiểm tra điều khoản licence áp dụng cho bản trọng số cụ thể mà dự án đang sử dụng. 

ai.meta.com



Các giới hạn khác trong README nên tiếp tục được giữ:
- Không train trong EXP-003.
- Không mở TEST.
- Không dùng kết quả Hydro mô phỏng để khẳng định chất lượng trên dự án khách hàng thật.
- Không tải lại hoặc thay đổi trọng số ngoài kế hoạch đã ghi.
- Không đồng thời nạp Qwen và SAM 3 trên GPU 6 GB.
8. Danh sách thay đổi đề xuất trước khi chạy
Đây là danh sách khuyến nghị thẩm định, không phải danh sách thay đổi đã được Andy duyệt.
Checklist sửa README
0/8 đã đánh dấu

[ ] P0
Hoàn tất cổng licence

Xác nhận model_licences.sam3 cho đúng model, dự án và mục đích dùng; chỉ sau đó mới chạy S0.


[ ] P0
Chốt quy tắc Q1

Chỉ chấm mask/OBB trên khung có nhãn mask đầy đủ cho lớp; xác nhận các khung âm tính thực sự đã được gán nhãn đầy đủ.


[ ] P0
Sửa cách diễn giải Q4

Tách rõ box F1, mask metrics và OBB metrics; không dùng box F1 làm đại diện cho chất lượng mask.


[ ] P1
Ghi quy tắc bootstrap

Bootstrap theo lỗi vật lý, dùng chênh lệch ghép cặp cho SAM 3 − fill-box và SAM giúp/hại.


[ ] P1
Bổ sung quy ước T5a

Ghi môi trường, cấu hình deterministic và cách đo số pixel khác; không tự nới tiêu chí 100%.


[ ] P1
Định nghĩa fill_ratio/outside_ratio

Chốt công thức, mẫu số và hệ tọa độ trước khi chạy.


[ ] P1
Bổ sung log VRAM/thời gian

Tách VRAM PyTorch và mức sử dụng GPU quan sát được; ghi riêng warm-up và inference.


[ ] P2
Ghi số liệu mask-evaluable subset

Báo cáo số khung, số instance và số lỗi vật lý theo lớp sau khi áp dụng Q1.


 Sao chép checklist
9. Kết luận cuối cùng
Tôi đánh giá LVL-EXP-003 v0.1 đủ nền tảng để tiến tới triển khai, nhưng nên sửa README trước khi chạy chính thức. Không cần thiết kế lại toàn bộ EXP và cũng không nên mở rộng thêm model hoặc hậu xử lý ở giai đoạn này.
Các việc quan trọng nhất là:
1. Qua cổng licence trước khi chạy model.
2. Chốt Q1 sao cho nhãn mask thiếu không bị hiểu nhầm thành ground truth âm tính.
3. Giữ Q4 nhưng chỉ xem F1 box là phép đo box, không phải bằng chứng chất lượng mask.
4. Báo cáo kết quả theo lớp, theo lỗi vật lý và theo tập con thực sự đủ nhãn.
5. Giữ nguyên tiêu chí tất định đã chốt; nếu không đạt, ghi đúng kết quả.
6. Không đánh đồng C0 ĐẠT với việc SAM 3 đủ tốt để dùng trong sản phẩm.
Trình tự thực hiện hợp lý là cổng licence → S0 → cập nhật FID nếu API thực tế khác thiết kế → T4 → T5a → tầng (a) → tầng (b) → báo cáo E5 → Andy quyết định E6. Trình tự này giảm nguy cơ tốn GPU cho một đường ống chưa đúng hợp đồng, đồng thời giữ nguyên các ranh giới dữ liệu và quy tắc đánh giá đã thống nhất.