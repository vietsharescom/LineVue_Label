Tư vấn chuyên sâu LVL-FID-014 v0.2
Nhận định sơ bộ: FID-014 có nền tảng thiết kế tốt và giải quyết đúng một rủi ro quan trọng của LineVue: nhãn good / anomaly do khách cung cấp có thể sai, trong khi lỗi thật lại có thể rất tinh vi. Tuy nhiên, tôi chưa khuyến nghị đưa v0.2 sang APPROVED nguyên trạng.
Điểm cần làm rõ nhất không phải là thêm model nào, mà là thiết kế lấy mẫu, tính độc lập của Gold, cách sử dụng nhãn đã kiểm và khả năng đưa ra kết luận thống kê đáng tin cậy.
Tôi giữ nguyên trạng thái của FID-012 và FID-013 là APPROVED. Các nhận xét dưới đây là tư vấn kỹ thuật cho FID-014, không phải quyết định thay Andy.
1. Đánh giá tổng thể
Nên giữ: kiến trúc ba sản phẩm dữ liệu
Nhãn audit, Gold độc lập và tập ca biên có mục đích khác nhau. Việc tách ba vai trò này là quyết định đúng và nên duy trì.



Nên giữ: model chỉ xếp hàng, con người quyết định
Điểm bất thường và đồng thuận giữa các model chỉ hỗ trợ ưu tiên kiểm tra. Không được tự chuyển nhãn good ↔ anomaly.



Cần sửa: định nghĩa Gold và cách ước lượng chất lượng nhãn
Lấy mẫu theo nhóm là đúng hướng, nhưng Gold có thể bị thiếu đại diện nếu chỉ tách từ train_fit; phân tầng theo thông tin chưa biết trước khi kiểm nhãn cũng cần định nghĩa lại.



Cần sửa: ranh giới giữa kiểm nhãn và lựa chọn model
Các bước dựng lại bộ nhớ, chạy model vòng hai, chấm trên hai loại nhãn và dùng Gold cần có thứ tự bất biến, tránh dùng kết quả đánh giá để quay lại lựa chọn cấu hình.



Nên giữ: bảo vệ hold và inspection_14
Quy tắc không quét, không xem, không sửa hai tập này là hàng rào quan trọng. Phải bảo vệ bằng code và quyền truy cập, không chỉ bằng hướng dẫn cho người vận hành.



2. Vấn đề quan trọng nhất: FID-014 đang có ba mục tiêu khác nhau
Tài liệu đã tách ba sản phẩm dữ liệu, nhưng vẫn cần phân biệt rõ ba mục tiêu khoa học và vận hành:
Mục tiêu	Câu hỏi cần trả lời	Thiết kế phù hợp
Kiểm nhãn	Trong dữ liệu huấn luyện, có bao nhiêu nhãn khách sai?	Mẫu ngẫu nhiên xác suất, có xác suất chọn và trọng số phù hợp
Tìm lỗi hiếm	Những trường hợp nào model hoặc người có thể bỏ sót?	Hàng ưu tiên theo model và tập challenge
Đánh giá model	Model có phát hiện tốt trên dữ liệu chưa dùng để lựa chọn cấu hình không?	Tập đánh giá được bảo vệ, quy trình chấm độc lập
Không nên gộp ba mục tiêu thành một danh sách ảnh được kiểm rồi dùng chung cho mọi phép tính.
Ví dụ, giả sử 50 ảnh được xếp hàng vì có điểm bất thường cao và 50 ảnh được lấy ngẫu nhiên. Nếu 30/50 ảnh ưu tiên có nhãn sai, nhưng chỉ 2/50 ảnh ngẫu nhiên có nhãn sai, ta không thể kết luận tỷ lệ nhãn sai của toàn bộ dữ liệu là 32%. Tỷ lệ này phụ thuộc vào cách lấy mẫu.
Khuyến nghị: giữ nguyên cấu trúc ba sản phẩm, nhưng ghi rõ mỗi ảnh được lấy theo cơ chế nào, xác suất chọn là bao nhiêu, ai đã xem ảnh và ảnh được phép dùng cho mục đích nào.
3. Sáu vấn đề kỹ thuật cần giải quyết trước khi phê duyệt
3.1. Gold chưa hoàn toàn độc lập với quá trình chọn model
FID-014 quy định Gold lấy từ các nhóm train_fit, tách khỏi bộ nhớ và không dùng để train. Đây là hướng đúng. Nhưng độc lập không chỉ có nghĩa là “không đưa ảnh vào bộ nhớ”.
Một bộ Gold đáng tin cần tránh ít nhất bốn dạng nhiễm:
- Nhiễm do huấn luyện: ảnh hoặc nhóm của ảnh Gold xuất hiện trong bộ nhớ hay dữ liệu train.
- Nhiễm do hiệu chỉnh: ảnh Gold được dùng để chọn ngưỡng, prompt, preprocessing hoặc cấu hình.
- Nhiễm do lựa chọn: ảnh được chọn vì model đã xếp nó vào nhóm nghi ngờ, sau đó lại dùng làm bằng chứng đánh giá chung mà không tính đến cơ chế lấy mẫu.
- Nhiễm do con người: người gán nhãn biết nhãn gốc, điểm model hoặc lý do ảnh được chọn.
FID đã xử lý phần lớn rủi ro này về mặt nguyên tắc. Tuy nhiên, còn một điểm cần khóa rõ: FID-012 quy định dành riêng 10% ảnh good trong train_fit để hiệu chỉnh ngưỡng vùng. FID-014 phải đảm bảo các nhóm Gold không chồng lấn với nhóm chứa ảnh hiệu chỉnh ngưỡng, cũng như với bộ nhớ good ở mọi fold. Nếu không, tuy Gold không trực tiếp vào bộ nhớ, nó vẫn có thể bị sử dụng gián tiếp để hiệu chỉnh hệ thống.
Đề xuất sửa §2 và §5:
1. Lập danh sách nhóm Gold và hash trước khi xem nhãn audit.
2. Khẳng định nhóm Gold loại khỏi bộ nhớ, dữ liệu train và mọi tập hiệu chỉnh ngưỡng.
3. Kiểm tra giao nhau với results/heldout_good.txt của FID-012 và các artefact thực tế của từng EXP.
4. Nếu phát hiện giao nhau, dừng trước khi chạy và tạo lại phép chia có truy vết; không tự âm thầm loại ảnh sau khi đã xem kết quả.
Một điểm thuật ngữ nữa: FID-012 đã có “Hydro gold” dùng cho mask chuyên gia. FID-014 nên phân biệt rõ Gold nhãn cấp ảnh với Gold mask/vị trí, để không vô tình sử dụng một loại ground truth thay cho loại còn lại.
3.2. Cách lấy mẫu Gold đang có một mâu thuẫn nội bộ
§5 quy định Gold không lấy từ ảnh đã được đẩy vào hàng model, nhưng đồng thời đề xuất phân tầng theo tầng ưu tiên và có/không ca biên.
Nếu tầng ưu tiên được tạo bởi điểm model, đây vẫn là lấy mẫu có điều kiện theo model, dù không trực tiếp lấy các ảnh đã được người duyệt xem.
Điều này không nhất thiết sai về thống kê. Vấn đề là phải chọn một trong hai thiết kế và gọi đúng tên:
Khuyến nghị
Thiết kế A — Gold xác suất độc lập với hàng model
Lấy mẫu ngẫu nhiên theo nhóm, phân tầng theo những biến đã biết trước như lượt và nhãn gốc. Không dùng điểm, thứ hạng, đồng thuận hay kết quả kiểm nhãn để chọn Gold. Khóa seed và danh sách trước khi xem.


Phương án thay thế
Thiết kế B — Gold lấy mẫu phân tầng theo điểm model
Chỉ dùng nếu cần tăng đại diện cho vùng điểm hiếm. Phải lấy mẫu xác suất trong từng tầng, lưu xác suất chọn, dùng trọng số thích hợp khi ước lượng và báo riêng kết quả theo tầng. Không được mô tả đây là một bộ Gold hoàn toàn độc lập với cơ chế xếp hàng.


Với mục tiêu hiện tại của LVL, tôi nghiêng về Thiết kế A cho Gold chính. Các trường hợp khó và bất đồng nên được khai thác qua tập challenge riêng. Như vậy, kiến trúc đơn giản hơn và giải thích được với nhóm dự án cũng như khách hàng.
3.3. Cỡ mẫu Gold: phải tính theo nhóm độc lập, không chỉ theo số ảnh
FID nêu các mốc như khoảng 59 mẫu để có 95% cơ hội bắt gặp ít nhất một lỗi nếu tỷ lệ lỗi thật là 5%, hoặc khoảng 100 mẫu để khi không thấy lỗi, cận trên gần 3%.
Các con số này có thể hữu ích như mốc tham khảo trong điều kiện lấy mẫu độc lập. Tuy nhiên, dự án định nghĩa physical_unit_id là nhóm khung ước lượng, và nhiều ảnh có thể thuộc cùng một nhóm. Vì thế, 100 ảnh không mặc nhiên tương đương 100 quan sát độc lập.
Ví dụ: nếu 100 ảnh chỉ đến từ 20 nhóm vật lý, thông tin độc lập có thể gần với 20 nhóm hơn là 100 ảnh. Lấy thêm nhiều khung gần nhau trong cùng nhóm không khắc phục được thiếu hụt về số nhóm độc lập.
Tôi đề xuất sửa §5 theo hướng:
- Đơn vị lấy mẫu và đơn vị tính cỡ mẫu chính là nhóm physical_unit_id.
- Chọn nhóm trước, rồi quy định trước số ảnh lấy trong mỗi nhóm.
- Báo cả số nhóm và số ảnh đã được duyệt.
- Khi ước lượng tỷ lệ nhãn sai, dùng phương pháp thống kê phù hợp với thiết kế lấy mẫu theo nhóm; không tính khoảng tin cậy như thể mọi ảnh độc lập.
- Ghi rõ mục tiêu của Gold: phát hiện lỗi hiếm, ước lượng tỷ lệ nhãn sai, hay đánh giá model. Ba mục tiêu này có thể cần cỡ mẫu khác nhau.
Đặc biệt, Gold lấy từ train_fit chỉ đại diện cho quần thể và cơ chế lấy mẫu đã định nghĩa tại đó. Không được suy rộng tự động thành tỷ lệ nhãn sai trên toàn bộ dữ liệu khách hoặc trên hold.
3.4. “Gold độc lập” chưa đồng nghĩa với “nhãn chắc chắn đúng”
FID-014 quy định Andy tự xem lại 15% ảnh sau ít nhất một ngày, không thấy quyết định trước. Đây là biện pháp hữu ích để đo tính nhất quán nội-người, nhưng không thể tự chứng minh tính đúng đắn của nhãn.
Nếu chỉ có một người duyệt:
- Cohen’s \(\kappa\) nội-người đo mức nhất quán giữa hai lượt xem, không phải độ chính xác tuyệt đối.
- Nếu rubric thiếu tiêu chuẩn kỹ thuật rõ, người duyệt có thể lặp lại cùng một sai lầm ở cả hai lượt.
- Trường hợp không thể phân biệt “lỗi theo tiêu chuẩn khách” với “biến thể chấp nhận được” cần được giữ ở Uncertain, không ép thành một nhãn nhị phân.
Khuyến nghị: giữ cơ chế tự xem lại, nhưng định nghĩa Gold là nhãn tham chiếu được adjudicate theo rubric đã khóa, độc lập với nhãn khách và đầu ra model. Nếu không có người thứ hai, báo cáo phải ghi rõ đây là Gold được xác nhận bởi một người duyệt, với kiểm tra nhất quán nội-người; không khẳng định đã có đồng thuận liên-người.
Với ảnh bất đồng hoặc chưa rõ tiêu chuẩn khách, cần ghi trạng thái phân xử và lý do. Chỉ đưa vào Gold nhị phân khi có quyết định đủ căn cứ; những ảnh còn chưa giải quyết phải được báo riêng, không tự loại khỏi báo cáo mà không nêu số lượng.
3.5. Hai model không có nghĩa là hai nguồn bằng chứng độc lập
FID-014 đề xuất DINOv2, AnomalyCLIP và một model normal-reference khác ở vòng hai. Ý tưởng dùng nhiều họ model để giảm phụ thuộc vào một bộ phát hiện là hợp lý. Tuy nhiên, cụm từ “2–3 model độc lập” dễ bị hiểu quá mức.
DINOv2-kNN và PatchCore có thể dùng đặc trưng thị giác học sẵn và có cơ chế phát hiện khác nhau, nhưng vẫn có thể cùng bỏ sót một dạng lỗi tinh vi. AnomalyCLIP có cơ chế zero-shot khác, nhưng cũng không bảo đảm độc lập với hai model kia. Đồng thuận không phải bằng chứng ground truth, và bất đồng cũng không chứng minh model nào sai.
Ngoài ra, FID-013 đã phân biệt detector-only trên ROI cáp với các cấu hình khác. FID-014 lại ghi DINOv2 chạy toàn khung bgfill, trong khi AnomalyCLIP chạy trên ô cáp. Kết quả AUROC 0,845 của DINOv2 toàn khung không nên được xem như bằng chứng trực tiếp rằng nó tốt hơn AnomalyCLIP 0,757 nếu đầu vào, tiền xử lý và thiết lập chấm khác nhau.
Hai điểm cần bổ sung:
1. Ghi rõ mỗi model đang sử dụng đúng artefact và cấu hình nào, bao gồm checkpoint, preprocessing, tập dữ liệu, commit và hash kết quả.
2. Chỉ dùng điểm của mỗi model để tạo hàng ưu tiên theo thiết kế đã khóa. Không diễn giải chênh lệch giữa các model thành xếp hạng chất lượng tuyệt đối nếu các thiết lập không tương đương.
Một điểm cần kiểm tra trước khi triển khai: DINOv2 toàn khung và AnomalyCLIP trên ô cáp có thể phát hiện các tín hiệu khác nhau. Đây có thể là ưu điểm cho hàng challenge, nhưng không nên gọi hai điểm số là hai phép đo cùng một đại lượng nếu chưa xác minh.
3.6. OOF theo nhóm: đúng hướng, nhưng phải khóa cách thực hiện
§3 đã yêu cầu fold theo physical_unit_id, không để nhóm ảnh đang chấm xuất hiện trong bộ nhớ. Đây là điều kiện cần để tránh rò rỉ giữa các khung có liên quan.
Tôi đề xuất bổ sung ba kiểm tra cụ thể:
- Kiểm tra theo nhóm và lượt: không chỉ loại nhóm đang chấm khỏi bộ nhớ, mà phải ghi rõ quy tắc phân fold khi các nhóm có liên quan hoặc cùng lượt. Nếu nhóm và lượt có cấu trúc phụ thuộc, phải tránh tạo ra kết quả OOF có vẻ độc lập nhưng vẫn chịu ảnh hưởng từ cùng điều kiện thu thập.
- Kiểm tra nguồn điểm: mỗi điểm OOF cần truy được fold, danh sách nhóm trong bộ nhớ, checkpoint, cấu hình và trạng thái hợp lệ. Điểm thiếu phải là unavailable, đúng như FID đã quy định; không thay bằng điểm in-sample.
- Tách model cần OOF khỏi model zero-shot: OOF có ý nghĩa trực tiếp với DINOv2-kNN và các model normal-reference có bộ nhớ/train từ LineVue. AnomalyCLIP zero-shot với LineVue không cần giả lập OOF nếu không dùng dữ liệu LineVue để huấn luyện detector; tuy nhiên, vẫn phải khóa checkpoint, tiền xử lý và cách tính điểm.
Cũng cần phân biệt OOF để tạo hàng ưu tiên với Gold độc lập để đánh giá. OOF không tự biến một tập dữ liệu thành Gold, và Gold không được đưa vào bộ nhớ của bất kỳ fold nào.
3.7. Chuẩn hóa điểm theo lượt: tránh biến thứ hạng thành xác suất giả
FID-014 đề xuất chuẩn hóa phân vị trong lượt khi lượt có đủ hai nhãn; lượt chỉ có một nhãn thì giữ điểm gốc và báo hàng riêng. Đây là một cách xử lý thực dụng, nhưng cần mô tả rõ ý nghĩa của thứ hạng.
Điểm số từ DINOv2, AnomalyCLIP và model normal-reference có thang đo khác nhau. Trung bình thứ hạng có thể giúp tổng hợp thứ tự ưu tiên, nhưng:
- Không thể diễn giải thứ hạng tổng hợp thành xác suất ảnh có nhãn sai.
- Không nên để một model có nhiều điểm hợp lệ chi phối âm thầm thứ hạng; phải ghi số model đóng góp cho từng ảnh.
- Lượt chỉ có một nhãn không cho phép đánh giá khả năng phân biệt hai lớp trong chính lượt đó. Việc giữ điểm gốc không giải quyết được giới hạn này.
- Nếu phân vị được tính từ dữ liệu có nhãn gốc, phải xác định rõ nhãn chỉ dùng để phân tầng thống kê hay có tham gia lựa chọn ảnh.
Đề xuất: giữ cơ chế hai hàng và trung bình thứ hạng như một công cụ xếp hàng, nhưng đặt tên đầu ra là priority_rank hoặc tương đương, không phải label_error_probability. Lưu điểm gốc, thứ hạng từng model, số model hợp lệ và cờ dồn theo lượt. Mọi ngưỡng q phải được khóa trước đợt xem; không điều chỉnh dựa trên tỷ lệ nhãn sai vừa quan sát rồi báo kết quả như thể quy tắc đã được đặt từ đầu.
4. Một điểm mâu thuẫn lớn: dùng nhãn đã kiểm để chấm model trên chính tập đã chọn
§7 đề xuất hai bộ số: theo nhãn khách gốc và theo nhãn audit đã phân xử trên đúng tập đã xem. Đây là ý tưởng hữu ích để phân tích tác động của nhãn sai, nhưng cần tránh diễn giải sai.
Hãy xét trường hợp một model được dùng để đẩy ảnh vào hàng ưu tiên, con người xem và sửa nhãn, sau đó model được chấm trên chính những ảnh đó. Kết quả theo nhãn audit có thể cho biết model đã hành xử ra sao trên các ca được xem xét, nhưng không phải ước lượng không thiên lệch về hiệu năng trên toàn bộ dữ liệu.
Đặc biệt, train_dev đã được dùng để lựa chọn cấu hình trong FID-012/013. Việc xem lại nhãn trên train_dev rồi chọn cấu hình dựa trên nhãn mới có thể hợp lý cho bước lựa chọn, nhưng kết quả sau lựa chọn vẫn là kết quả trên tập chọn cấu hình, không phải một đánh giá độc lập.
Tôi khuyến nghị chia rõ các loại báo cáo:
Báo cáo	Mục đích	Có được dùng để chọn cấu hình?
Theo nhãn khách gốc trên train_dev	Tái hiện mốc đã có, so sánh với lịch sử	Có, theo quy tắc FID-012/013 đã khóa
Theo nhãn audit trên các ảnh đã xem	Phân tích nhạy cảm với nhãn sai; hiểu lỗi model	Có thể hỗ trợ lựa chọn trên dev, nhưng phải ghi rõ là kết quả trên tập đã chọn/xem
Gold nhãn cấp ảnh, độc lập	Đánh giá theo mẫu xác suất đã khóa	Không dùng chọn cấu hình, prompt, ngưỡng hay preprocessing
hold theo nhãn khách gốc	Đánh giá một lần theo protocol đã khóa	Không được dùng để điều chỉnh sau khi xem kết quả
Cần thêm một quy tắc vào §7 và §8: nếu nhãn audit làm thay đổi bộ nhớ good hoặc cấu hình, mọi kết quả liên quan phải được ghi là artefact mới, kèm hash và danh sách nhóm bị ảnh hưởng. Không được ghi đè kết quả cũ.

5. Rủi ro lớn nhất về cách diễn giải kết quả hold
FID-014 nói dữ liệu khách có thể bị lẫn nhãn, nhưng đồng thời giữ nguyên hold và inspection_14, không quét hoặc xem chúng. Đây là quyết định bảo vệ đánh giá hợp lý và tôi không đề nghị phá bỏ.
Tuy nhiên, cần phân biệt hai khái niệm:
- Đánh giá theo nhãn khách: model có đồng ý với nhãn khách trên hold hay không.
- Đánh giá theo ground truth đã xác minh: model có phát hiện đúng lỗi thực tế hay không.
Nếu nhãn khách trên hold cũng có thể sai, điểm số của lần chấm một lần sẽ đo mức phù hợp với nhãn khách, chứ chưa chứng minh được hiệu năng phát hiện lỗi thực tế.
Ví dụ, model đánh dấu một ảnh là bất thường nhưng nhãn khách ghi good. Nếu ảnh đó thật sự có lỗi tinh vi, model có thể đúng về mặt kỹ thuật nhưng bị tính là false positive khi chấm theo nhãn khách. Ngược lại, model có thể đồng ý với nhãn khách sai và được tính là đúng.
Vì vậy, tôi đề nghị giữ nguyên quy tắc bảo vệ hold, nhưng sửa cách đặt tên và diễn giải chỉ số:
- Gọi đây là locked hold benchmark against customer-provided labels — bộ đánh giá khóa theo nhãn khách.
- Không gọi kết quả này là xác nhận ground truth độc lập.
- Không mở hold để kiểm nhãn chỉ vì kết quả thấp hoặc khó giải thích.
- Nếu sau này cần đánh giá theo ground truth thực tế trên hold, phải có protocol riêng, được Andy phê duyệt trước khi mở tập và không dùng kết quả đó để chọn lại cấu hình.
Đây là điểm quan trọng về tính trung thực của báo cáo: không thể vừa khẳng định nhãn khách có thể sai, vừa coi nhãn khách trên hold là sự thật tuyệt đối. Hai mục tiêu phải được báo cáo riêng.
6. Thứ tự thực hiện: cần điều chỉnh để không tự tạo vòng lặp thiên lệch
Thứ tự hiện tại tại §8 có một số điểm tốt: khóa vai trò trước, pilot ngẫu nhiên, chạy OOF, người duyệt, dựng lại bộ nhớ, tạo Gold và cuối cùng chấm lại. Tuy nhiên, tôi muốn làm rõ ranh giới giữa ba luồng dữ liệu để tránh Gold bị xem hoặc sử dụng gián tiếp trước khi đóng băng.
Luồng thực hiện đề xuất
Bước 1 — Khóa dữ liệu và vai trò
Chốt group_role.csv, seed, hash, danh sách nhóm Gold, danh sách nhóm dành cho hiệu chỉnh ngưỡng và quyền truy cập hold / inspection_14.


Bước 2 — Khóa rubric và pilot ngẫu nhiên mù
Ước lượng thời gian duyệt, mức Uncertain, các tình huống rubric chưa rõ. Sửa rubric nếu cần, sau đó khóa phiên bản dùng cho đợt chính.


Bước 3 — Tạo hàng ưu tiên trên dữ liệu được phép
Chạy các model và OOF cần thiết; tạo hàng nghi lỗi, hàng nghi good, hàng lỗi xử lý. Không đưa Gold vào bộ nhớ hay hàng duyệt thông thường.


Bước 4 — Audit nhãn và thu thập vị trí
Duyệt theo ngân sách, có mẫu ngẫu nhiên xác suất được bảo toàn. P0b của FID-012 vẫn lấy độc lập hàng ưu tiên; lưu quyết định, lý do, phiên bản rubric và thời gian.


Bước 5 — Đóng băng Gold độc lập
Lấy mẫu theo thiết kế đã khóa; gán nhãn mù; xử lý bất đồng; đóng băng nhãn, hash và nhật ký truy cập. Kiểm tra không trùng nhóm với bộ nhớ hoặc hiệu chỉnh.


Bước 6 — Tạo artefact mới và báo cáo
Dựng lại bộ nhớ good nếu nhãn audit thay đổi; chạy các phép đo dev theo quy tắc đã khóa; báo riêng kết quả nhãn gốc, nhãn audit, Gold và tập challenge. hold vẫn được bảo vệ.


Có một lưu ý: đây là thứ tự đề xuất, không phải thay đổi tự động đối với quyết định hiện hành. Đặc biệt, việc lấy mẫu Gold cần được quyết định trước khi người duyệt bắt đầu xem các ảnh có thể thuộc quần thể Gold. Nếu đã xem rồi, không thể coi lần gán nhãn sau đó là hoàn toàn mù với lịch sử trước.
Một điều kiện triển khai cần có trong code
§2 nói code phải assert vai trò trước khi đọc ảnh. Tôi đồng ý, nhưng nên mở rộng thành một kiểm tra quyền truy cập theo vai trò, không chỉ là một phép kiểm tra manifest.
Tối thiểu, trước khi đọc ảnh, tạo mask, tính embedding hoặc sinh preview, chương trình phải xác nhận:
- Nhóm thuộc vai trò được phép cho đúng thao tác.
- Nhóm Gold không đi vào bộ nhớ hoặc tập hiệu chỉnh.
- hold và inspection_14 bị từ chối ở cấp đầu vào cho mọi lệnh của FID-014.
- Mọi lần đọc dữ liệu, xuất ảnh, tạo cache và ghi artefact đều có nhật ký.
- Nếu manifest, hash, role hoặc danh sách nhóm không khớp, chương trình dừng thay vì tự suy đoán.
Đây là một điểm cần triển khai có kiểm thử. Không nên chỉ dựa vào việc người vận hành nhớ không mở thư mục bị khóa.
7. DQ-001: nên sửa yêu cầu trước khi đưa vào SRS
Tôi thấy một vấn đề về khả năng kiểm chứng trong câu DQ-001 hiện tại:
“Nhãn cấp ảnh của khách SHALL được kiểm bằng ≥ 2 model độc lập + người xác nhận ... trên phần train.”

Câu này có thể được hiểu là mọi ảnh trong phần train đều phải được hai model và con người kiểm tra. Nhưng quy trình tại §3–§6 chỉ đưa ảnh vào hàng ưu tiên, lấy mẫu ngẫu nhiên và duyệt theo ngân sách. Hai cách hiểu này không tương đương.
Tôi không khuyến nghị giữ nguyên câu hiện tại rồi giải thích bằng miệng sau này. Yêu cầu trong SRS phải khớp với quy trình thực sự triển khai.
Một bản nháp thay thế để Andy xem xét:
DQ-001 — Kiểm soát chất lượng nhãn cấp ảnh
1. Hệ thống SHALL bảo toàn nhãn gốc do khách cung cấp; mọi quyết định audit SHALL được lưu riêng, có phiên bản và truy vết được.
2. Trên phần dữ liệu được phép kiểm, hệ thống SHALL sử dụng đầu ra từ ít nhất hai phương pháp phát hiện có đặc tính khác nhau để hỗ trợ ưu tiên ảnh cần người xem. Đầu ra model SHALL NOT tự động thay đổi nhãn.
3. Người duyệt SHALL quyết định Keep Original Label, Move hoặc Uncertain theo rubric có phiên bản. Mọi thay đổi SHALL lưu nhãn gốc, quyết định, lý do, người duyệt, thời điểm và phiên bản dữ liệu.
4. Hệ thống SHALL phân biệt mẫu ngẫu nhiên xác suất, mẫu ưu tiên theo model và tập ca biên; SHALL lưu cơ chế chọn mẫu và thông tin cần thiết để diễn giải kết quả thống kê.
5. Gold nhãn cấp ảnh SHALL được lấy theo thiết kế xác suất đã khóa, tách khỏi bộ nhớ, train và các bước lựa chọn cấu hình; không được dùng Gold để điều chỉnh pipeline.
6. Hệ thống SHALL bảo vệ các tập đánh giá bị khóa theo vai trò dữ liệu và SHALL dừng nếu phát hiện truy cập không được phép.
7. Tập ca biên SHALL được lưu riêng, không gộp trực tiếp với mẫu xác suất khi ước lượng tỷ lệ nhãn sai của toàn quần thể.
Lưu ý: “Hai phương pháp có đặc tính khác nhau” là yêu cầu về tính đa dạng phương pháp, không phải khẳng định rằng sai số của chúng độc lập về mặt thống kê.




Đây là đề xuất câu chữ, chưa phải yêu cầu đã được Andy duyệt. Trước khi thêm vào SRS, cần đối chiếu với nguồn yêu cầu gốc và xác nhận mức bắt buộc của từng điều khoản.
8. Cỡ mẫu và ngân sách: dữ liệu hiện tại có thể không đủ để đạt mục tiêu thống kê
FID-012 mô tả train_fit có 84 nhóm ước lượng. Nếu Gold chỉ lấy từ nhóm train_fit và mục tiêu ban đầu là tách 10–15% số nhóm, thì quy mô dự kiến chỉ khoảng 8–13 nhóm.
Đây là một hạn chế lớn nếu muốn đồng thời:
- Ước lượng tỷ lệ nhãn sai có độ chính xác tốt.
- Phát hiện lỗi hiếm.
- Đánh giá model theo nhiều lượt và nhiều loại ca.
- Đưa ra kết luận dựa trên số nhóm độc lập.
Không nên cố giải quyết vấn đề này bằng cách lấy thêm nhiều ảnh từ các nhóm đã có rồi coi mỗi ảnh là một quan sát độc lập.
Cần phân biệt hai lựa chọn:
- Gold nhỏ, phục vụ kiểm tra ban đầu: có thể thực hiện trên dữ liệu hiện tại, nhưng phải công bố giới hạn về độ chính xác và phạm vi đại diện.
- Gold đủ lực thống kê cho mục tiêu định lượng: có thể đòi hỏi lấy nhiều nhóm hơn, điều chỉnh mục tiêu thống kê hoặc thu thập thêm dữ liệu. Không nên tuyên bố đã đạt cỡ mẫu cần thiết nếu số nhóm thực tế không đáp ứng.
Các mốc trong §5 — khoảng 59 mẫu, 100 mẫu hay 300 mẫu — cần được ghi là các phép tính tham khảo theo giả định cụ thể. Chúng không tự động là cỡ mẫu hợp lệ cho thiết kế phân tầng theo nhóm của LVL.
Tôi cũng đề nghị chưa khóa đồng thời cả ba quyết định sau khi chưa có pilot:
1. Tỷ lệ nhóm dành cho Gold.
2. Số ảnh mỗi nhóm.
3. Ngân sách giờ công cho mỗi đợt và tổng ngân sách.
Đợt 0 khoảng 50 ảnh có giá trị chính vì nó cung cấp dữ liệu thực tế về thời gian duyệt, tỷ lệ Uncertain và các vấn đề của rubric. Tuy nhiên, nếu pilot phát hiện rubric chưa đủ rõ, phải sửa và khóa rubric trước đợt chính; không nên gộp kết quả pilot chưa ổn định vào Gold như thể mọi ảnh đều được đánh giá theo cùng một tiêu chuẩn.
9. Quy tắc dừng: không nên dùng một ngưỡng yield duy nhất
FID-014 đề xuất dừng khi yield của hàng ưu tiên gần yield của mẫu ngẫu nhiên, có khoảng tin cậy đủ hẹp, hoặc khi hết ngân sách. Đây là hướng thực dụng. Nhưng hai loại yield cần được hiểu khác nhau:
- Yield nhãn sai: tỷ lệ ảnh có quyết định Move được xác nhận.
- Yield ca biên: tỷ lệ ảnh có visually-hard.
Hai đại lượng này không thể cộng thành một tỷ lệ “lỗi dữ liệu” duy nhất. Một ảnh có nhãn đúng nhưng rất khó phát hiện vẫn có giá trị lớn đối với quá trình xây dựng model.
Tương tự, enrichment ratio — chẳng hạn ngưỡng 1,2 trong hai đợt liên tiếp — chỉ là quy tắc vận hành được đề xuất, không phải bằng chứng rằng dữ liệu đã hết nhãn sai. Nếu mẫu ngẫu nhiên quá nhỏ, khoảng tin cậy rộng, hoặc tỷ lệ Uncertain cao, việc yield thấp không chứng minh rằng phần dữ liệu còn lại sạch.
Đề xuất cho §6:
- Báo riêng yield nhãn sai, yield ca biên và tỷ lệ Uncertain.
- So sánh hàng ưu tiên với mẫu ngẫu nhiên theo cùng định nghĩa và trong cùng phạm vi đủ điều kiện.
- Dùng khoảng tin cậy phù hợp với thiết kế lấy mẫu; không dùng tỷ lệ của hàng ưu tiên để ước lượng trực tiếp tỷ lệ nhãn sai toàn dataset.
- Dừng theo ngân sách là quyết định vận hành, không phải kết luận thống kê.
- Sau tối đa hai vòng, nếu chưa đạt mục tiêu, báo cáo rõ phần chưa giải quyết thay vì mặc định coi dữ liệu còn lại đã được kiểm chứng.
10. Sáu câu hỏi dành cho Andy: nên chốt theo thứ tự nào?
Sáu câu tại §12 là hợp lý. Tôi khuyến nghị thứ tự ưu tiên như sau:
Ưu tiên	Câu hỏi	Khuyến nghị của tôi
1	Gold tách bao nhiêu nhóm và cần cỡ mẫu nào?	Chốt mục tiêu thống kê trước, sau đó tính cỡ mẫu theo nhóm thực tế; không mặc định 10–15% là đủ
2	Ngân sách giờ công và số ảnh mỗi đợt?	Giữ pilot khoảng 50 ảnh làm điểm khởi đầu; dùng thời gian thực tế để lập ngân sách
3	Rubric do ai soạn?	Claude soạn nháp từ mô tả và ảnh ví dụ, Andy xác nhận trước khi dùng
4	CVAT có phải công cụ duyệt chính?	Giữ CVAT nếu đáp ứng việc khoanh vị trí, ghi quyết định và xuất dữ liệu có truy vết
5	q = 10% cho mỗi model?	Có thể thử trong pilot, nhưng cần tính kích thước hợp của các hàng và số ảnh thực sự phải duyệt
6	Có đưa DQ-001 vào SRS?	Có thể đưa sau khi sửa để phản ánh đúng việc ưu tiên và lấy mẫu, không hàm ý mọi ảnh đều phải được duyệt
Một lưu ý cho q: nếu hai model mỗi model đánh dấu 10% ảnh, số ảnh hợp nhất có thể thấp hơn hoặc cao hơn nhiều tùy mức trùng nhau. Với ba model, không thể lấy 10% làm mặc định cho tổng hàng duyệt. Cần lưu tỷ lệ trùng, số ảnh được đưa vào mỗi tầng và tổng khối lượng duyệt.
11. Danh sách chỉnh sửa đề xuất cho FID-014 v0.3
Nên sửa trước khi xin APPROVED
§2, §5
Khóa Gold không giao với bộ nhớ good, tập hiệu chỉnh ngưỡng và mọi artefact huấn luyện; làm rõ thiết kế lấy mẫu.


§4, §5
Phân biệt Gold xác suất độc lập với hàng model và mẫu challenge; ghi xác suất chọn, vai trò và lịch sử xem.


§5
Tính cỡ mẫu theo nhóm; ghi rõ giới hạn đại diện nếu chỉ có một người duyệt.


§7
Tách báo cáo trên tập đã chọn/xem khỏi đánh giá độc lập; không dùng kết quả dev đã chọn như benchmark độc lập.


§7, §8
Đổi cách diễn giải `hold`: benchmark theo nhãn khách, không mặc nhiên là ground truth đã xác minh.


§2, §10
Bảo vệ `hold` / `inspection_14` bằng kiểm tra vai trò trước khi đọc ảnh và bằng nhật ký truy cập.


§11
Sửa DQ-001 để yêu cầu đúng quy trình thực tế; không dùng từ 'independent models' theo nghĩa độc lập thống kê.


§12
Andy xác nhận sáu quyết định còn mở; không tự biến các con số đề xuất thành ngưỡng đã được duyệt.



Những gì tôi sẽ không thay đổi
- Không sửa pipeline chính đã duyệt tại FID-012.
- Không đưa benchmark FID-013 vào sản phẩm chỉ vì kết quả dev tốt hơn.
- Không dùng model để tự đổi nhãn.
- Không mở hold hoặc inspection_14 để giải quyết vấn đề nhãn sai.
- Không gộp mẫu ngẫu nhiên, hàng ưu tiên và tập ca biên thành một bộ dữ liệu đánh giá duy nhất.
- Không ghi đè kết quả hoặc nhãn cũ khi phát sinh phiên bản mới.
Kết luận
Tôi khuyến nghị FID-014 tiếp tục ở trạng thái DRAFT, sửa có trọng điểm trước khi xin Andy phê duyệt. Không cần viết lại toàn bộ tài liệu; cấu trúc hiện tại đã khá đầy đủ. Các sửa đổi quan trọng nhất là làm rõ tính độc lập của Gold, tính khả thi của cỡ mẫu theo nhóm, sự khác nhau giữa hàng ưu tiên và mẫu xác suất, cùng cách diễn giải kết quả đánh giá khi nhãn khách có thể sai.
Nếu chỉ ưu tiên ba việc trước khi bắt đầu EXP-033, tôi sẽ chọn:
1. Khóa thiết kế Gold và kiểm tra không giao với bộ nhớ/hiệu chỉnh.
2. Chốt rubric, mẫu ngẫu nhiên và cơ chế ghi xác suất chọn trước khi duyệt.
3. Định nghĩa rõ mỗi loại kết quả được dùng để làm gì, đặc biệt là không coi kết quả trên train_dev đã chọn cấu hình hoặc hold theo nhãn khách là bằng chứng ground truth độc lập.
Ba việc này giúp FID-014 thực sự bảo vệ được chất lượng dữ liệu và độ tin cậy của các thí nghiệm tiếp theo, thay vì chỉ tạo thêm một quy trình xem ảnh.