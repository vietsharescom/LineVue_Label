LVL-CONS-018 — Phản biện chuyên môn FID-009 v0.4
Tôi sẽ bám sát đề bài James, sáu câu hỏi Q1–Q6 và những quyết định anh đã chốt trong mục C. Tôi không đề nghị quay lại tranh luận những quyết định đó, trừ khi phát hiện mâu thuẫn nghiêm trọng về phương pháp.
Một giới hạn cần nói rõ: trong tin nhắn hiện tại, tôi thấy đầy đủ nội dung CONS-018 mà anh dán, nhưng chưa truy cập được tệp đính kèm LVL-FID-009_20261011_DATA_SPLIT.md v0.4 và ba tệp tư vấn gpt.md, grok.md, pilot.md. Vì vậy, phần phản biện dưới đây dựa trên nội dung FID-009 được tóm tắt ở mục D; tôi chưa thể xác nhận các chi tiết chỉ có trong tệp gốc hay hoàn thành việc đối chiếu ý kiến của ba nguồn.
Kết luận điều hành
Hai bước A → B có hướng tiếp cận hợp lý, nhưng thiết kế hiện tại có một lỗ hổng nghiêm trọng: một đơn vị dữ liệu đã được người dùng xem hoặc sửa nháp không thể được coi là hoàn toàn chưa tiếp xúc chỉ vì VLM/SAM chưa được train trên nó.
Tôi cũng thấy ba điểm cần xem xét ở cấp kiến trúc:
1. Tách vai trò dữ liệu theo lớp trong khi đơn vị độc lập phải thống nhất ở cấp dự án. Nếu một đơn vị đã thuộc VAL hoặc TEST vì lớp A, thì khi lớp B xuất hiện sau này, không thể tùy tiện đổi vai trò đơn vị đó để đạt tỷ lệ lớp mong muốn.
2. Gold được dùng lặp lại để chọn giữ model. Đây là yêu cầu thực tế của slide James, nhưng nó làm phát sinh rủi ro lựa chọn thích nghi theo thời gian. Một TEST chỉ mở một lần có ích, nhưng không tự khắc phục mọi vấn đề nếu TEST nhỏ, không đại diện hoặc bị dùng để ra quyết định sau khi đã mở.
3. Tỷ lệ 70/15/15 theo lớp chỉ là mục tiêu phân bổ, không phải bảo đảm thống kê. Với lớp hiếm, số đơn vị độc lập và cách chọn đơn vị quan trọng hơn việc đạt đúng tỷ lệ phần trăm.
Các quyết định ba tập riêng, không trộn; gold không train hoặc chọn prompt/threshold/checkpoint; chia theo đơn vị độc lập; đánh giá theo miền; không tự chế ngưỡng; và không dùng Hydro để quyết định cho khách thật sẽ được giữ nguyên trong phân tích.
Q1 — Hai bước A rồi B có đúng hướng không?
Đúng hướng, nhưng cần sửa hợp đồng chia dữ liệu
Quan điểm
Giữ ý tưởng A → B, nhưng không nên cam kết rằng phép chia sẽ luôn đạt 70/15/15 cho từng lớp. A phù hợp với tình trạng chưa biết nhãn; B có thể tận dụng nhãn đến sau để kiểm tra mức độ bao phủ. Tuy nhiên, việc chia phải có một quy tắc thống nhất cho toàn bộ đơn vị độc lập của dự án.
Lý do
Bước A giải quyết đúng bài toán “chưa biết lớp”. Hash tất định có thể tạo ra phân bổ ổn định cho các đơn vị mới mà không cần biết nhãn. Đây là cơ chế triển khai được, nhưng nó không phải phương pháp bảo đảm cân bằng lớp. Tỷ lệ phân bổ thực tế có thể lệch, nhất là khi số đơn vị chứa lớp hiếm rất ít.
Bước B giải quyết một vấn đề khác: khi đã biết lớp, ta có thể đánh giá mức độ đại diện của các tập. Nhưng B không thể tự do phân chia từng lớp như thể mỗi lớp là một dataset độc lập, vì cùng một đơn vị có thể chứa nhiều lớp.
Ví dụ:
- Đơn vị U-001 chứa lớp A và B.
- Khi lớp A được gán nhãn, U-001 đã thuộc VAL.
- Khi lớp B xuất hiện, thuật toán muốn đưa U-001 vào TEST để đạt tỷ lệ lớp B.
Nếu đổi U-001 sang TEST, vai trò của lớp A bị thay đổi theo. Nếu không đổi, lớp B có thể không đạt tỷ lệ dự kiến. Cách giải quyết đúng là giữ vai trò của đơn vị nhất quán ở cấp dự án và chấp nhận phân bố lớp thực tế có thể không cân bằng.
Đây là nguyên tắc phù hợp với các phương pháp chia theo nhóm như GroupKFold: các mẫu thuộc cùng nhóm không được xuất hiện đồng thời trong hai phía của một phép chia. Tuy nhiên, GroupKFold là công cụ đánh giá chéo, không phải thuật toán tự giải quyết hoàn toàn bài toán phân lớp đến dần của LVL. 

scikit-learn 1.9.1 documentation
+1



Hai điểm cần sửa trong FID-009
1. Tách vai trò đơn vị khỏi trạng thái đã biết lớp. Mỗi đơn vị có một vai trò split thống nhất. Nhãn lớp đến sau chỉ cập nhật thống kê phân bố, không tự động làm thay đổi vai trò.
2. Tỷ lệ 70/15/15 là mục tiêu tham khảo, không phải điều kiện bắt buộc cho từng lớp. Nếu một lớp không có đủ đơn vị ở VAL hoặc TEST, ghi rõ giới hạn và chờ dữ liệu độc lập bổ sung thay vì chuyển các đơn vị đã tiếp xúc sang tập đánh giá.
Tôi cũng lưu ý một vấn đề trong bước A: nếu giữ một miền làm TEST ngay khi tiếp nhận, việc chia tiếp bể đánh giá ở bước B phải tôn trọng miền TEST đó. Không thể đồng thời hứa rằng miền TEST luôn được giữ nguyên, mọi lớp đều được phân tầng riêng và toàn bộ dataset vẫn đạt đúng 70/15/15.
Có phương pháp chuẩn nào cho trường hợp nhãn đến dần không?
Tôi chưa thấy căn cứ để gọi một thuật toán cụ thể là “chuẩn” cho toàn bộ tình huống của LVL. Đây là sự kết hợp của ba bài toán:
- Chia theo nhóm độc lập.
- Phân tầng có điều kiện sau khi nhãn được bổ sung.
- Duy trì tính độc lập của tập đánh giá trong một quy trình học tăng dần.
Cách phù hợp là dùng group-aware split với vai trò cố định, theo dõi phân bố lớp sau mỗi lần gán nhãn, và có quy trình bổ sung mẫu đánh giá khi lớp hiếm chưa đủ đại diện. Phần cuối là chính sách thiết kế cho LVL, không phải một thuật toán có thể bảo đảm mọi lớp đều được cân bằng.
Độ tin cậy: Cao về nguyên tắc chia theo nhóm; vừa về thiết kế A → B cụ thể vì chưa đọc được toàn bộ FID-009 v0.4.

Q2 — Chuyển TRAIN sang ĐÁNH GIÁ trước lượt train đầu có thật sự không rò rỉ?
Q2(a) — Người dùng đã xem hoặc sửa nháp rồi
Quan điểm: không thể coi việc chuyển đơn vị là an toàn chỉ vì chưa train model. Tuy nhiên, cũng cần phân biệt hai loại tiếp xúc.
Loại tiếp xúc	Ý nghĩa
Model chưa được train trên đơn vị	Không có rò rỉ trực tiếp qua trọng số của model dự án theo nghĩa thông thường
Người dùng đã xem nháp VLM/SAM và sửa annotation	Có thể tạo ra thiên lệch trong quá trình lựa chọn, gán nhãn và quyết định cấu hình; cần kiểm soát riêng
Nếu người dùng đã xem box và mask nháp rồi chỉnh sửa, điều đó không tự động làm cho mọi đánh giá sau này vô giá trị. Nếu đơn vị được giữ ngoài mọi tập train/dev, nhãn tham chiếu được kiểm tra độc lập và không dùng kết quả của nó để lựa chọn cấu hình, vẫn có thể đánh giá model trên đơn vị đó.
Nhưng trong LVL, người dùng vừa sửa nháp Stage 1, vừa gán gold, vừa quyết định model có “good enough” hay không. Đây là nguy cơ lớn hơn một phép chia sai về mặt tệp: cùng một người đã tiếp xúc với dự đoán và có thể vô thức mang kỳ vọng từ dự đoán vào nhãn tham chiếu.
Tôi đề xuất phân biệt:
- Rò rỉ vào huấn luyện: đơn vị hoặc nhãn của nó được đưa vào train.
- Tiếp xúc trong quy trình: người dùng đã xem ảnh, dự đoán hoặc sửa nhãn.
- Rò rỉ vào quyết định: kết quả của đơn vị được dùng để chọn prompt, threshold, checkpoint hoặc model.
Ba trạng thái này không đồng nhất.
Khuyến nghị: đơn vị dành cho VAL/TEST nên được chỉ định trước khi người dùng xem nháp hoặc gán nhãn theo quy trình Stage 1. Nếu cần chuyển đơn vị từ TRAIN sang ĐÁNH GIÁ vì lớp hiếm, ưu tiên một đơn vị độc lập chưa qua quy trình xem/sửa nháp, thay vì chỉ kiểm tra rằng model chưa được train.
Nếu không còn đơn vị nào như vậy, có thể sử dụng dữ liệu đã có cho mục đích đánh giá nội bộ với nhãn và hạn chế được ghi rõ, nhưng không nên gọi đó là đánh giá hoàn toàn độc lập.
Độ tin cậy: Cao về việc cần tách model leakage khỏi human/process leakage; vừa về mức độ thiên lệch thực tế vì còn phụ thuộc cách người dùng đã sửa nháp và cách model được lựa chọn.
Q2(b) — Có nên dùng VLM chủ động tìm lớp hiếm trong bể ĐÁNH GIÁ?
Có thể dùng để tìm ứng viên, nhưng không được chỉ lấy các ảnh VLM phát hiện làm gold đại diện.
VLM tìm ứng viên có lợi về hiệu suất gán nhãn, nhưng tạo ra nguy cơ verification/selection bias: ảnh có lớp mà VLM phát hiện dễ được đưa vào gold, trong khi ảnh VLM bỏ sót có thể không bao giờ được gán nhãn.
Tôi đề xuất chia quy trình chọn mẫu gold thành hai luồng, vẫn nằm trong các tập dữ liệu đã chốt:
- Luồng khảo sát: chọn mẫu ảnh/đơn vị theo một quy tắc độc lập với dự đoán để tìm cả đối tượng bị bỏ sót và ảnh không có lớp mục tiêu.
- Luồng tìm ứng viên: dùng VLM đề xuất các ảnh có khả năng chứa lớp hiếm, sau đó con người xác minh.
Các mẫu từ luồng tìm ứng viên có thể được đánh dấu là challenge samples để đo năng lực trên các tình huống khó. Khi tổng hợp kết quả, phải tách riêng chúng khỏi mẫu đại diện cho phân bố vận hành; nếu gộp thì cần phương pháp lấy mẫu và trọng số được xác định rõ.
Lý do là một tập được làm giàu có chủ đích cho lớp hiếm có thể hữu ích để đo hiệu năng lớp đó, nhưng không tự phản ánh tỷ lệ xuất hiện thật hoặc hiệu năng tổng thể trên dữ liệu khách hàng. Các nghiên cứu về lấy mẫu đánh giá cũng nhấn mạnh rằng độ lệch lớp ảnh hưởng đến cách ước lượng các chỉ số. 

PMC



Độ tin cậy: Cao.

Q3 — Gold nhỏ được dùng lặp lại để giữ model: rủi ro lớn đến đâu?
Quan điểm
Rủi ro là có thật và tăng theo số lần ra quyết định thích nghi dựa trên cùng một tập gold. Không thể định lượng mức rủi ro cụ thể nếu chưa biết số lần so sánh, số đơn vị độc lập, độ biến thiên của metric và quy tắc chọn model.
Nghiên cứu về adaptive data analysis cho thấy việc liên tục điều chỉnh giả thuyết hoặc phương pháp dựa trên kết quả của cùng một tập holdout có thể làm mất tính độc lập của kết luận và tạo ra kết quả lạc quan giả. 

PubMed
+1



Phải giải quyết một điểm thuật ngữ trong quyết định đã chốt
Mục C của CONS-018 nói gold không dùng để chọn prompt, threshold hoặc checkpoint; đồng thời gold được dùng để chấm và để con người quyết định có giữ model mới hay không.
Hai ý này có thể tương thích nếu định nghĩa chính xác:
- Chọn checkpoint trong quá trình huấn luyện: dựa trên dev.
- Quyết định vận hành có giữ model mới thay model hiện tại: so sánh trên gold theo quy tắc đã khai báo.
Nhưng quyết định giữ model mới vẫn là một dạng model selection/promotion dựa trên gold. Vì vậy, không nên tuyên bố gold hoàn toàn không tham gia lựa chọn model. Nên ghi rõ đây là tập quyết định vận hành có sử dụng lặp lại, không phải một tập test độc lập dùng để chứng minh hiệu năng cuối cùng.
TEST mở một lần có đủ không?
Không đủ để bảo đảm kết luận đúng trong mọi trường hợp. Nó giúp hạn chế việc điều chỉnh theo kết quả test, nhưng còn phụ thuộc vào:
- Số đơn vị độc lập thực tế.
- Khả năng đại diện cho lớp và miền cần triển khai.
- Chất lượng nhãn.
- Chỉ số và tiêu chí đánh giá được xác định trước.
- Việc kết quả TEST có bị dùng tiếp để điều chỉnh model hoặc quy trình hay không.
Nếu TEST được mở, kết quả cho thấy model mới yếu ở một lớp, sau đó nhóm sửa prompt hoặc pipeline dựa trên chính kết quả đó, TEST đã tham gia vào quyết định phát triển. Lần đánh giá sau không còn là một lần kiểm tra độc lập trên tập chưa sử dụng.
Nên làm mới gold khi nào và làm thế nào?
Tôi đề xuất không thay thế gold cũ, mà quản lý các phiên bản gold bất biến.
1. Giữ một tập anchor ổn định để theo dõi thay đổi theo thời gian.
2. Bổ sung các đơn vị độc lập mới khi có lớp, miền hoặc điều kiện vận hành mới; gán version mới thay vì sửa đè.
3. So sánh model cũ và mới trên cùng phiên bản gold để có phép so sánh ghép cặp.
4. Dùng holdout mới cho xác nhận độc lập khi cần kết luận cuối cùng về một model hoặc phạm vi triển khai mới.
5. Nếu định nghĩa lớp thay đổi, ghi phiên bản định nghĩa và không so sánh trực tiếp các điểm số như thể hai bộ nhãn hoàn toàn tương đương.
Nếu gold nhỏ và được dùng lặp lại, có thể tiếp tục dùng nó cho quyết định vận hành, nhưng cần công khai số đơn vị, số lần so sánh và hạn chế suy luận. Không có cơ sở để đặt một con số mới về thời điểm bắt buộc phải làm mới gold khi chưa có dữ liệu và quy tắc ra quyết định cụ thể.
Độ tin cậy: Cao về rủi ro tái sử dụng thích nghi; vừa về thời điểm cụ thể để tạo phiên bản gold mới.

Q4 — Chỉ có 2–3 miền: giữ một miền làm TEST có làm TRAIN thiếu dữ liệu quá không?
Quan điểm
Không có câu trả lời chung rằng phải giữ hay không giữ miền TEST. Quyết định phải phụ thuộc vào mục tiêu đánh giá: LVL cần chứng minh model hoạt động trên dữ liệu cùng miền đã biết, hay cần đánh giá khả năng tổng quát hóa sang miền chưa thấy?
Nếu yêu cầu thật sự là đánh giá miền mới, kiểm tra trên các ảnh ngẫu nhiên của cùng miền không thay thế được kiểm tra trên miền chưa thấy. Tuy nhiên, với chỉ 2–3 miền, một miền holdout chỉ cho phép kết luận trực tiếp về chính miền đó; nó không đủ để ước lượng ổn định biến thiên giữa các miền. Nghiên cứu về domain generalization cũng lưu ý kết quả leave-one-domain-out có thể phụ thuộc mạnh vào miền được chọn. 

Springer Nature Link
+1



Chọn miền nào?
Tôi đề xuất một quy tắc lựa chọn định trước, dựa trên mục tiêu triển khai, không dựa trên điểm số model:
1. Ưu tiên miền phản ánh sự thay đổi mà hệ thống cần xử lý trong thực tế, chẳng hạn camera hoặc thiết bị chưa xuất hiện trong tập phát triển.
2. Nếu có nhiều miền cùng phù hợp, dùng quy tắc đã công bố trước để lựa chọn; không chọn miền sau khi xem model hoạt động tốt hay kém.
3. Kiểm tra trước xem miền đó có chứa các lớp cần đánh giá không. Nếu một lớp hoàn toàn không xuất hiện trong miền TEST, không thể kết luận hiệu năng của lớp đó trên miền mới.
4. Ghi rõ lý do chọn miền và giới hạn của kết quả.
Không nên đặt thêm một quy tắc như “luôn giữ miền mới nhất” nếu chưa xác định rằng miền mới nhất là mục tiêu đánh giá phù hợp nhất với khách hàng.
Nếu chỉ giữ được một miền làm TEST thì báo cáo thế nào?
Báo cáo phải ghi rõ:
- Tên hoặc mã miền đã giữ lại.
- Số đơn vị độc lập, ảnh và đối tượng của từng lớp trong miền đó.
- Những lớp không xuất hiện hoặc có quá ít đơn vị để đánh giá.
- Kết quả trên miền được giữ lại, kèm độ bất định phù hợp với số đơn vị.
- Không khái quát kết quả đó thành “model tổng quát hóa tốt trên các miền mới”.
Có thể thực hiện leave-one-domain-out trên các miền hiện có để khảo sát độ nhạy theo miền, nhưng nếu dùng kết quả đó để lựa chọn thiết kế/model thì không còn miền nào hoàn toàn độc lập cho kết luận cuối cùng. Khi có miền mới trong tương lai, nên giữ lại để kiểm tra độc lập nếu mục tiêu sản phẩm yêu cầu.
Độ tin cậy: Cao về giới hạn suy luận; vừa về lựa chọn miền cụ thể vì chưa biết cấu trúc miền của khách hàng.

Q5 — Hydro có 15 lỗi bent strand: chia 11/2/2 có ý nghĩa thống kê gì? Có nên group k-fold không?
Quan điểm
Chia khoảng 11/2/2 có thể giúp lớp xuất hiện trong cả ba tập, nhưng hai đơn vị ở VAL và hai đơn vị ở TEST không tạo ra một phép đánh giá đủ mạnh để kết luận chất lượng tổng quát hóa.
Giả sử có đúng hai đơn vị độc lập trong TEST và cả hai đều được phát hiện, recall quan sát là 100%. Nhưng khoảng tin cậy nhị thức chính xác 95% cho xác suất phát hiện trong mô hình Bernoulli đơn giản vẫn xấp xỉ 15,8%–100%. Đây chỉ là minh họa về độ bất định khi có hai quan sát thành công; không phải khoảng tin cậy cho F1 hoặc cho toàn bộ pipeline phát hiện vật thể.
Vì vậy, ngưỡng “TEST ít nhất có hai đơn vị” chỉ có thể được hiểu là điều kiện tối thiểu để có mẫu đánh giá, không phải tiêu chuẩn chứng minh chất lượng.
Có nên dùng group k-fold?
Có thể dùng cho mục đích phát triển trên phần TRAIN/dev, nhưng không dùng để thay thế gold hoặc TEST đã chốt.
Cần giữ nguyên các quyết định của anh:
- Gold không train.
- Gold không dùng để chọn prompt, threshold hoặc checkpoint.
- TEST là holdout riêng.
- Không dùng Hydro để quyết định cho khách thật.
Theo đó, nếu muốn khảo sát độ ổn định của phương pháp trên Hydro, có thể dùng group cross-validation trên các đơn vị được phép dùng cho phát triển, giữ các nhóm độc lập ở hai phía của từng fold. Không đưa gold hay TEST đã khóa vào quá trình đó. GroupKFold hỗ trợ nguyên tắc không để cùng một nhóm xuất hiện ở cả train và test của một fold. 

scikit-learn 1.9.1 documentation
+1



Tuy nhiên, group k-fold không tự tạo thêm dữ liệu. Khi số đơn vị có lớp hiếm ít, từng fold vẫn có thể chứa rất ít đơn vị và kết quả dao động mạnh. Vì vậy:
- Báo kết quả từng fold và số đơn vị thực tế.
- Không dùng trung bình cross-validation như thể đó là bằng chứng độc lập từ một tập test mới.
- Không đặt một số fold cố định nếu chưa kiểm tra khả năng phân bổ các đơn vị.
- Giữ nguyên TEST độc lập để xác nhận cuối cùng trong phạm vi mà nó đại diện.
Riêng với Hydro
Phép chia v0.3-LVL có thể hữu ích để kiểm tra xem code xử lý phân tầng theo nhóm có hoạt động hay không. Nhưng nó không giải quyết được vấn đề thiếu mẫu của bent strand. Kết quả Hydro phải được ghi là mô phỏng kỹ thuật, không được dùng để suy ra rằng một lớp hiếm của khách hàng thật sẽ có cùng đặc tính.
Độ tin cậy: Cao.

Q6 — Vùng đệm độ giống DINOv2 cosine ≥ 0,99: có hợp lý không?
Quan điểm
Chưa có đủ căn cứ để xem 0,99 là ngưỡng phù hợp cho dữ liệu khách hàng. Ngưỡng này nên được coi là giả thuyết kỹ thuật cần hiệu chỉnh, không phải hằng số tổng quát.
Độ tương đồng embedding không đồng nghĩa với hai ảnh là bản sao hoặc cùng một đơn vị vật lý. Hai ảnh của các vật thể công nghiệp khác nhau nhưng cùng hình dạng có thể rất giống nhau; ngược lại, hai ảnh của cùng một cảnh có thể khác nhau do góc chụp, crop, ánh sáng hoặc biến đổi hình ảnh.
Nghiên cứu về near-duplicate leakage đã chỉ ra rằng bản sao và ảnh gần trùng có thể khiến kết quả đánh giá lạc quan; đồng thời, chỉ dùng khoảng cách embedding hoặc một ngưỡng tự động có thể tạo cả false positive lẫn false negative. 

PMC
+1



Chọn ngưỡng mà không nhìn kết quả model thế nào?
Tôi đề xuất quy trình hiệu chỉnh dựa trên các cặp ảnh và nhãn tương đồng, không dựa trên điểm số của model cần đánh giá.
1. Tạo tập cặp để hiệu chỉnh.
   Lấy các cặp ứng viên từ nhiều mức cosine khác nhau, bao gồm ảnh trùng chính xác, cùng cảnh có biến đổi, cùng vật thể ở lượt chụp khác và các vật thể khác nhưng trông tương tự. Không chỉ lấy các cặp mà DINOv2 cho điểm rất cao.
2. Gán nhãn quan hệ cho cặp.
   Phân biệt bản sao chính xác, near-duplicate, cùng đơn vị vật lý nhưng ảnh khác, chỉ tương tự về ngoại hình và khác biệt. Các loại này không nên bị gộp thành một nhãn “trùng” chung.
3. Chọn quy tắc theo mục tiêu chống rò rỉ.
   Xác định trước ưu tiên: phát hiện nhiều cặp có nguy cơ rò rỉ hay giảm số cặp phải kiểm tra thủ công. Chọn ngưỡng theo kết quả trên tập cặp đã gán nhãn và ghi rõ trade-off.
4. Đóng băng cấu hình trước khi chấm model.
   Lưu phiên bản embedding model, preprocessing, cosine threshold và quy tắc xử lý cặp. Không điều chỉnh ngưỡng chỉ vì một model cho kết quả tốt hoặc xấu trên TEST.
Quy trình này là đề xuất kỹ thuật cho LVL; không có căn cứ để tuyên bố nó là một tiêu chuẩn duy nhất.
Có nên giữ quy tắc “chỉ trực tiếp, không bắc cầu”?
Tôi không khuyến nghị xóa quy tắc này ngay, nhưng cần làm rõ rằng nó không bảo đảm phát hiện hết các chuỗi ảnh liên quan.
Ví dụ, A gần giống B và B gần giống C, nhưng A không đạt ngưỡng so với C. Nếu chỉ xét các cặp trực tiếp, một số quan hệ có thể bị bỏ qua. Ngược lại, tự động gộp mọi cặp bằng connected components có thể gộp quá rộng nếu một chuỗi tương đồng kéo dài qua nhiều ảnh.
Cách an toàn hơn là:
- Dùng metadata về video, lượt chụp, vật thể hoặc nguồn dữ liệu làm bằng chứng chính để xác định nhóm độc lập.
- Dùng DINOv2, perceptual hash hoặc phương pháp tương tự để phát hiện cặp đáng nghi.
- Xem xét các cặp vượt ngưỡng và các chuỗi có quan hệ đáng nghi trước khi quyết định loại ảnh hoặc gán chung nhóm.
- Ghi lại lý do xử lý từng trường hợp; không tự động xem embedding similarity là bằng chứng chắc chắn hai ảnh thuộc cùng đơn vị vật lý.
Độ tin cậy: Cao về việc không thể mặc định ngưỡng 0,99; vừa về cách kết hợp các phương pháp vì còn phụ thuộc loại ảnh công nghiệp và cấu trúc dữ liệu thực tế.

8. Chỗ thiết kế này có thể đang sai
Đây là các điểm tôi đề nghị đưa thẳng vào bảng phản biện FID-009. Tôi phân biệt lỗi logic có thể xác định từ phần tóm tắt với các rủi ro cần kiểm tra trong tệp v0.4.
Mức	Vị trí trong thiết kế	Vấn đề	Hướng xử lý
P0	§D, bước B	Phân tầng theo từng lớp có thể xung đột với nguyên tắc một đơn vị chỉ có một vai trò split khi đơn vị chứa nhiều lớp.	Phân vai ở cấp đơn vị; khi nhãn mới đến, cập nhật thống kê và chấp nhận phân bố lớp không hoàn hảo.
P0	§D, lớp hiếm	Chuyển TRAIN → ĐÁNH GIÁ sau khi người dùng đã xem/sửa nháp có thể tạo thiên lệch quy trình. Chưa train model không đồng nghĩa chưa tiếp xúc.	Ưu tiên đơn vị đánh giá chưa qua quy trình xem/sửa; nếu không có, ghi rõ hạn chế và không gọi kết quả là hoàn toàn độc lập.
P0	§D, TEST miền-mới và bước B	Giữ nguyên một miền làm TEST nhưng đồng thời phân chia bể đánh giá theo lớp có thể xung đột về tỷ lệ và vai trò.	Quy định thứ tự ưu tiên: miền TEST được giữ nguyên; phân tầng lớp không được thay đổi vai trò đã khóa.
P0	Mục C.2 và Stage 2	Gold dùng để quyết định giữ model mới, nhưng đặc tả cũng nói không dùng gold để chọn checkpoint. Có thể hiểu được nếu phân biệt hai cấp quyết định, nhưng cần định nghĩa rõ.	Phân biệt chọn checkpoint trong quá trình train với quyết định promotion model; công khai việc gold được dùng lặp lại cho promotion.
P0	Mục C.1 và §D	“TEST mở một lần” chưa đủ rõ trong hệ thống có lớp mới xuất hiện dần. Cần xác định một lần là theo dự án, theo phiên bản model hay theo lớp.	Khóa chính sách mở TEST và việc công bố kết quả; không dùng kết quả TEST để điều chỉnh rồi tiếp tục gọi các lần chấm sau là độc lập.
P1	§D, vùng đệm DINOv2	Cosine ≥ 0,99 chưa được hiệu chỉnh trên dữ liệu khách; chỉ xét cặp trực tiếp có thể bỏ sót quan hệ gián tiếp.	Hiệu chỉnh bằng cặp ảnh đã gán nhãn quan hệ, ghi cấu hình và kiểm tra thủ công cặp nghi ngờ.
P1	§D, phân tầng lớp hiếm	Mục tiêu 70/15/15 có thể không đạt được khi số đơn vị độc lập của lớp ít.	Báo số lượng thực tế và trạng thái REPORTABLE_LOW_N; không di chuyển các đơn vị chỉ để đạt tỷ lệ.
P1	§D, hash và manifest	Hash chuỗi manifest giúp truy vết thay đổi, nhưng không tự chứng minh nhãn đúng, các đơn vị độc lập hoặc tập dữ liệu đại diện.	Lưu cả provenance, unit mapping, phiên bản nhãn, quy tắc chia và kết quả kiểm rò rỉ.
Một điểm cần chốt rõ về “TEST mở một lần”
Nếu mục tiêu là một phép xác nhận cuối cùng độc lập, thì việc gán nhãn bổ sung cho lớp mới trên ảnh TEST không nhất thiết đồng nghĩa đã sử dụng TEST để lựa chọn model. Nhưng nếu kết quả chấm lớp mới được xem rồi dùng để sửa model, prompt hoặc quy trình, thì lần đánh giá đó đã tham gia vào quyết định phát triển.
Vì vậy, cần phân biệt mở dữ liệu để bổ sung nhãn với mở kết quả đánh giá để ra quyết định. Chính sách hiện tại nên định nghĩa rõ hai sự kiện này, thay vì chỉ có một cờ test_opened.
9. Bảng tổng hợp để đưa vào LVL-CONS-018
Q	Quan điểm	Hành động đề xuất	Độ tin cậy
Q1	Giữ A → B nhưng sửa cách phối hợp	Split theo unit cố định; không bảo đảm 70/15/15 cho mọi lớp	Cao về nguyên tắc
Q2	Không tự động coi chuyển tập trước train là sạch; có thể dùng VLM tìm ứng viên	Giữ mẫu khảo sát độc lập, tách kết quả challenge và mẫu đại diện	Cao
Q3	Gold dùng lặp lại có rủi ro adaptive overfitting	Giữ gold phiên bản bất biến, dùng anchor và holdout độc lập khi xác nhận cuối	Cao về rủi ro
Q4	Giữ miền TEST nếu phù hợp mục tiêu triển khai; không khái quát quá mức	Chọn theo quy tắc định trước; báo rõ chỉ có một miền holdout	Cao về giới hạn suy luận
Q5	11/2/2 chỉ cho phép đánh giá rất hạn chế	Group CV trên phần được phép dùng cho phát triển; giữ gold và TEST riêng	Cao
Q6	Chưa đủ cơ sở chốt cosine 0,99	Hiệu chỉnh bằng cặp ảnh đã gán nhãn, không nhìn điểm model	Cao về việc cần hiệu chỉnh
10. Thứ tự ưu tiên sửa FID-009 v0.4
Tôi đề nghị không viết lại toàn bộ FID-009. Chỉ cần xử lý theo thứ tự:
1. Sửa hợp đồng split: một unit có một vai trò thống nhất, dù chứa nhiều lớp.
2. Sửa quy trình xử lý lớp hiếm: không chuyển unit đã tiếp xúc sang tập đánh giá rồi tuyên bố độc lập chỉ vì model chưa train.
3. Định nghĩa cách dùng gold và TEST: đặc biệt là khác biệt giữa lựa chọn checkpoint, promotion model, bổ sung nhãn và mở kết quả.
4. Định nghĩa ưu tiên giữa miền holdout và tỷ lệ split: không để hai quy tắc mâu thuẫn.
5. Giữ vùng đệm DINOv2 ở trạng thái cần hiệu chỉnh: chưa chốt 0,99 là ngưỡng tổng quát.
6. Bổ sung báo cáo cho lớp hiếm: số unit, số ảnh, số đối tượng, các lớp không đánh giá được và mức độ bất định.
Nguồn tham khảo chính
- scikit-learn — GroupKFold: chia các nhóm không chồng lấn giữa các fold. 
  
  scikit-learn 1.9.1 documentation
- scikit-learn — Cross-validation for grouped data: giải thích vì sao các mẫu phụ thuộc cùng nhóm không nên nằm ở cả train và validation/test. 
  
  scikit-learn 1.9.1 documentation
  +1
- Dwork et al. — The Reusable Holdout, Science (2015): nền tảng về rủi ro của phân tích thích nghi và việc tái sử dụng tập holdout. 
  
  PubMed
- Do We Train on Test Data? Purging CIFAR of Near-Duplicates: bằng chứng thực nghiệm về ảnh trùng/gần trùng có thể làm sai lệch đánh giá. 
  
  PMC
- Domain generalization through meta-learning: a survey: các chiến lược đánh giá theo miền và giới hạn khi kết quả phụ thuộc vào miền được giữ lại. 
  
  Springer Nature Link
Các nguồn này hỗ trợ những nguyên tắc phương pháp luận, không phải bằng chứng rằng một cấu hình cụ thể của FID-009 đã được kiểm chứng.
Kết luận cuối: Tôi giữ nguyên các quyết định nền của Andy, nhưng đề nghị chưa duyệt PA-013 cho tới khi xử lý ba điểm P0: vai trò split nhất quán ở cấp unit, chuyển unit lớp hiếm sau khi đã tiếp xúc, và chính sách sử dụng lặp lại gold/TEST. Đây là những điểm có thể làm sai ý nghĩa của toàn bộ kết quả đánh giá, không chỉ làm lệch tỷ lệ dataset.