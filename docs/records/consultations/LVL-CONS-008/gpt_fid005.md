Đánh giá kỹ thuật LVL-FID-005 v0.3 — Chấm nháp trên gold và quyết định “Good enough?”
Tôi sẽ đánh giá tài liệu FID-005 theo đúng nội dung bạn cung cấp, tập trung vào yêu cầu của James, các quyết định Andy đã ghi nhận và những điểm cần làm rõ trước khi triển khai. Tôi không coi các đề xuất mới dưới đây là quyết định đã được phê duyệt.
Nhận định tổng quát: FID-005 có thiết kế khá tốt về mặt mục tiêu: chấm riêng từng lớp, giữ quyết định YES/NO cho con người, đánh giá mask riêng với box và tạo cơ sở để FID-007 so sánh model. Tuy nhiên, có một số vấn đề phương pháp luận cần giải quyết trước khi coi kết quả chấm là bằng chứng nghiệm thu đáng tin cậy.
Có 6 điểm tôi ưu tiên nhất:
1. Gold set không được dùng để huấn luyện, đồng thời cần hạn chế việc dùng kết quả gold để liên tục điều chỉnh prompt hoặc lựa chọn mô hình.
2. Phải thống nhất rõ thế nào là “mask trúng”, cách tính precision/recall/F1 và cách xử lý mask rỗng, dự đoán trùng hoặc ảnh không có vật thể.
3. Bootstrap ghép cặp cần tôn trọng đơn vị độc lập; ngưỡng 5 đơn vị chỉ nên là điều kiện tối thiểu để báo cáo thận trọng, không phải bảo đảm rằng kết luận đã đủ mạnh.
4. Phải làm rõ mask IoU đầu–cuối, vì đây là chỉ số có thể phản ánh đồng thời khả năng tìm đúng vật thể và độ chính xác của mask.
5. Cần quy định cách tính “SAM 3 giúp hay hại” sao cho so sánh công bằng giữa box VLM gốc và box suy ra từ mask.
6. Tệp quyết định YES/NO phải lưu đủ bằng chứng và phiên bản cấu hình, nhưng không được để phần mềm tự quyết thay con người.
Các nhận định chi tiết bên dưới bám theo FID-005 v0.3 do bạn cung cấp.
1. Phạm vi và vai trò của FID-005 trong toàn bộ hệ thống
FID-005 không chỉ là một module tính điểm. Nó có ba nhiệm vụ khác nhau:
Nhiệm vụ	Đầu ra	Trách nhiệm
Chấm chất lượng nháp	Metrics cho box/point, mask và các phép so sánh liên quan	src/lvl/score.py
Cung cấp bằng chứng để quyết định	Tệp chấm gắn với gold, model, prompt và đơn vị độc lập	scores/<lớp>/...json
Ghi quyết định của con người	YES hoặc NO, người quyết định, lý do và căn cứ	src/lvl/decide.py
Cách chia này hợp lý. Nhưng cần giữ ranh giới giữa ba việc:
- Scoring: tính toán số đo theo phương pháp đã định nghĩa.
- Decision support: trình bày số đo, độ bất định và cảnh báo.
- Decision: con người chọn YES hoặc NO; phần mềm chỉ ghi nhận và kiểm tra tính hợp lệ của quyết định.
Điểm cuối cùng đặc biệt quan trọng vì Andy đã ghi rõ rằng James chưa đưa ra ngưỡng “good enough”. Không nên tự thêm ngưỡng để hệ thống tự động phân loại YES/NO.
Truy vết yêu cầu
- SRS-CS-004: dùng gold để đánh giá các model.
- SRS-CS-008, SRS-CS-009, SRS-CS-010: liên quan đến nháp và hai nhánh YES/NO theo tài liệu FID.
- LVL-FID-001: cung cấp nền tảng chấm box/point.
- LVL-FID-002: cần nhận quyết định cho đúng lớp và chuyển trạng thái theo bằng chứng.
- LVL-FID-007: dùng kết quả so sánh model để quyết định giữ model mới hay không.
Tôi sẽ không thay đổi nội dung các yêu cầu này; các đề xuất dưới đây là để làm cho cách thực hiện rõ ràng và có thể kiểm thử.

2. P0 — Những vấn đề cần giải quyết trước khi code
P0-1. Dùng gold để chọn ngưỡng hoặc chọn model có thể làm kết quả lạc quan giả tạo
FID-005 quy định tái sử dụng FID-001 §3.4 để chấm box/point và dùng cùng gold để so sánh hai model. FID-007 cũng dự kiến giữ model nếu nó tốt hơn trên gold.
Rủi ro nằm ở việc dùng cùng một bộ gold vừa để đánh giá, vừa để lựa chọn lặp đi lặp lại. Ngay cả khi không dùng gold để cập nhật trọng số model, việc chọn prompt, threshold, cấu hình hay checkpoint dựa trên kết quả gold vẫn có thể khiến kết quả trên chính bộ gold đó trở nên quá lạc quan.
Điều này đặc biệt đáng chú ý vì FID-001 trước đó có phần quét threshold rồi báo F1 tốt nhất trên gold.
Đề xuất sửa FID-005:
1. Báo cáo kết quả tại threshold đã được quy định trước, nếu threshold đó có ý nghĩa và phù hợp với mô hình.
2. Có thể báo cáo thêm đường precision–recall hoặc bảng quét threshold để phân tích, nhưng không dùng kết quả tốt nhất trên bộ đánh giá cuối cùng làm bằng chứng chính.
3. Nếu cần lựa chọn threshold hoặc prompt, dùng tập phát triển độc lập.
4. Phân biệt rõ bộ dữ liệu dùng để ra quyết định “good enough” với bộ dùng để xác nhận độc lập quyết định giữ model mới.
5. Ghi lại việc lựa chọn cấu hình đã diễn ra trên tập nào.
Trong SRS, ý tưởng phân tách gold phục vụ quyết định và gold/tập kiểm tra chỉ dùng để xác nhận độc lập đã được nêu ở phần đề xuất bổ sung. Nên kiểm tra lại phần này trước khi chốt FID-005, tránh để hai FID đưa ra quy tắc không thống nhất.
P0-2. Phải định nghĩa chính xác cách chấm mask
FID-005 hiện nêu:
- Ghép nháp và gold theo Hungarian.
- Cặp có mask IoU ≥ 0,3 được tính là trúng.
- Báo precision, recall, F1 mask.
- Báo median IoU của cặp trúng.
- Báo mask IoU đầu–cuối, trong đó gold không có nháp được tính 0.
Đây là hướng tốt, nhưng chưa đủ để hai người triển khai độc lập cho ra cùng một kết quả.
Cần bổ sung các quy tắc sau:
Trường hợp	Quy tắc cần xác định
Một gold, nhiều mask dự đoán chồng lên nó	Chỉ một dự đoán được ghép với gold đó; các dự đoán dư phải được tính là false positive nếu hợp lệ về mặt đầu vào.
Một mask dự đoán chồng lên nhiều gold	Mỗi gold chỉ được ghép tối đa một lần; các gold không được ghép là false negative.
Mask IoU thấp hơn 0,3	Không được tính là true positive; phải xác định cách xử lý cạnh không hợp lệ trước hoặc trong bước Hungarian.
Không có gold và không có dự đoán	Không tự động coi ảnh đó là một true positive. Quy tắc đưa ảnh vào mẫu số phải nhất quán.
Có gold nhưng không có dự đoán	False negative; IoU đầu–cuối của vật thể gold bị bỏ sót là 0.
Không có gold nhưng có dự đoán hợp lệ	Dự đoán không ghép được phải bị tính false positive.
Mask dự đoán rỗng	Phải xác định là dự đoán lỗi/không hợp lệ hay là một trường hợp bị loại có ghi nhận; không được âm thầm bỏ qua.
Mask gold rỗng	Phải xác định đây là nhãn không hợp lệ hay là cách biểu diễn ảnh không có vật thể.
Đặc biệt: dòng T2 “mask rỗng → bỏ” cần được viết lại. Nếu “bỏ” có nghĩa là bỏ hẳn khỏi phép tính, một model trả ra nhiều mask rỗng có thể trông tốt hơn thực tế. Nên phân biệt rõ mask dự đoán rỗng với mask gold rỗng và ghi nhận các trường hợp không hợp lệ trong báo cáo.
P0-3. “Mask IoU đầu–cuối” cần định nghĩa mẫu số
FID-005 nói mask IoU đầu–cuối tính trường hợp gold không có nháp là 0. Nhưng chưa nói rõ cách tổng hợp qua các ảnh hoặc đơn vị độc lập.
Tôi đề xuất định nghĩa một phép đo ở cấp vật thể:
\[
IoU_{\text{E2E}} =
\frac{1}{N_{\text{gold}}}
\sum_{i=1}^{N_{\text{gold}}} q_i
\]

Trong đó:
- \(N_{\text{gold}}\) là số vật thể gold hợp lệ trong phạm vi đánh giá.
- \(q_i\) là mask IoU của dự đoán được ghép với vật thể gold thứ \(i\).
- Nếu vật thể gold không có dự đoán ghép hợp lệ, \(q_i=0\).
Đây là đề xuất định nghĩa, không phải công thức đã được Andy phê duyệt.
Cần ghi rõ phép đo này trả lời câu hỏi: trên mỗi vật thể gold, hệ thống vừa tìm được vật thể vừa tạo được mask tốt đến mức nào?
Tuy nhiên, phép đo này chưa phạt trực tiếp mọi dự đoán thừa. Vì vậy phải báo song song precision, recall và F1 mask. Không nên chỉ dùng một chỉ số duy nhất để quyết định chất lượng nháp.
P0-4. “≥ 5 đơn vị độc lập” không có nghĩa là đã đủ dữ liệu để kết luận
FID-005 nêu điều kiện tối thiểu 5 đơn vị độc lập mới kết luận và cảnh báo khi ít hơn 5 đơn vị.
Tôi đồng ý rằng phải tránh khẳng định quá mức khi gold quá nhỏ. Nhưng cần diễn đạt rõ:
- Dưới 5 đơn vị: không đưa ra kết luận mạnh; có thể trình bày số liệu mô tả kèm cảnh báo.
- Từ 5 đơn vị trở lên: được phép tính và báo cáo kết quả theo quy trình, nhưng không có nghĩa là khoảng tin cậy đủ hẹp hay kết luận đủ chắc chắn.
- Nếu chỉ có vài đơn vị, bootstrap có thể không phản ánh được đầy đủ biến thiên của dữ liệu thực tế.
- Số vật thể, số ảnh có vật thể và số đơn vị độc lập phải được báo riêng; không thay số đơn vị độc lập bằng số lượng bounding box hoặc mask.
Đặc biệt, bootstrap ghép cặp để so sánh hai model cần lấy mẫu lại theo đơn vị độc lập, giữ nguyên cặp kết quả của hai model trên cùng đơn vị trong mỗi lần bootstrap. Không được lấy mẫu lại từng box/mask độc lập nếu các vật thể thuộc cùng video hoặc cùng lượt chụp có tương quan.

3. P1 — “SAM 3 giúp hay hại?” cần bảo đảm so sánh công bằng
Đây là phần có giá trị nhất trong FID-005 v0.3. Tài liệu đã sửa cách so sánh từ việc trừ mask IoU và box IoU — hai đại lượng khác nhau — sang so sánh box suy ra từ mask SAM 3 với box VLM gốc, trên cùng box gold, cùng luật ghép và cùng IoU.
Tôi đồng ý với thay đổi này. Không nên lấy mask IoU − box IoU làm điểm “SAM 3 giúp/hại”.
3.1. Cách tổ chức phép so sánh
Cùng ảnh đầu vào và cùng box gold


Nhánh A
Box VLM gốc

Ghép với box gold theo cùng quy tắc, tính F1.


Nhánh B
Box suy ra từ mask SAM 3

Ghép với chính box gold theo cùng quy tắc, tính F1.



So sánh trên cùng đơn vị độc lập
\(\Delta F1 = F1_{\text{SAM-box}}-F1_{\text{VLM-box}}\)
Báo hiệu số, khoảng tin cậy 95% và số đơn vị độc lập.



3.2. Những quy tắc cần ghi thêm
1. Box suy ra từ mask phải có quy tắc chuẩn hóa cố định. Ví dụ: lấy bounding rectangle bao quanh các pixel foreground. Cần thống nhất cách xử lý tọa độ, clipping và mask rỗng.
2. Hai nhánh phải dùng cùng tập ảnh và cùng box gold. Nếu một nhánh bỏ qua ảnh lỗi còn nhánh kia vẫn tính ảnh đó, so sánh sẽ không công bằng.
3. Mỗi nhánh được ghép độc lập với gold. Không ép box SAM 3 phải ghép đúng với box mà VLM đã ghép trước đó, vì điều đó có thể làm sai lệch phép đo.
4. F1 phải được tính lại trong từng mẫu bootstrap. Không chỉ tính hiệu F1 một lần rồi bootstrap các box riêng lẻ.
5. Phải báo số lượng đầu vào không hợp lệ của từng nhánh. Ví dụ, VLM không tạo box, SAM 3 trả mask rỗng hoặc không thể chuyển mask thành box.
Một điểm rất quan trọng: nếu SAM 3 chỉ được gọi khi VLM đã tìm thấy box, phép so sánh này đo tác động của SAM 3 trên các ứng viên mà VLM đã tạo ra, không chứng minh SAM 3 có thể tự tìm được những vật thể VLM bỏ sót. FID-005 nên ghi rõ giới hạn diễn giải này.
3.3. Cần phân biệt ba câu hỏi
Câu hỏi	Phép đo phù hợp
VLM tìm đúng vật thể đến đâu?	Box VLM gốc so với box gold.
Mask SAM 3 chính xác đến đâu?	Mask SAM 3 so với mask gold.
Bước SAM 3 có cải thiện box đầu ra không?	Box suy từ mask SAM 3 so với box VLM gốc, cùng box gold.
Ba câu hỏi này liên quan nhưng không thể thay thế lẫn nhau. Một mask có thể không tốt về biên nhưng bounding box của nó vẫn tốt; ngược lại, một mask có vẻ tương đối tốt nhưng box bao quanh có thể kém hơn box VLM gốc.

4. P1 — Bảng nhầm lớp A × B phải được định nghĩa rõ
FID-005 bổ sung bảng nhầm lớp theo ý tưởng: nháp từ prompt lớp A lại ghép được với vật thể gold của lớp B. Mục tiêu là tìm các lớp có prompt khó phân biệt. Đây là một hướng chẩn đoán hữu ích.
Tuy nhiên, cần làm rõ bảng này không phải ma trận confusion classification thông thường. Nó xuất phát từ các dự đoán có vị trí và hình dạng.
Ví dụ minh họa
Giả sử dự án có hai lớp:
- A: sợi cáp bị cong.
- B: sợi cáp bị đứt.
Nếu prompt A tạo ra một box chồng khớp với vật thể gold thuộc lớp B, hệ thống có thể ghi nhận một trường hợp nhầm A → B.
Nhưng để trường hợp này được tính đúng, cần trả lời:
- Box của A có được phép ghép với gold của B dù khác lớp không?
- Nếu nhiều box của A cùng chồng lên một vật thể B, tính một lần hay nhiều lần?
- Nếu box A chồng lên cả một vật thể A và một vật thể B, quy tắc ghép nào áp dụng?
- Bảng được tính theo số dự đoán, số ảnh hay số đơn vị độc lập?
- Các lớp không có vật thể gold trong một đơn vị có được tính là âm tính hay không?
Khuyến nghị
- Giữ bảng A × B như một báo cáo chẩn đoán riêng, không thay thế phép chấm precision/recall/F1 theo từng lớp.
- Định nghĩa rõ hàng là lớp prompt/dự đoán và cột là lớp gold.
- Quy định một vật thể gold không bị đếm lặp trong cùng phép ghép.
- Báo số đơn vị độc lập chứa nhầm lớp, ngoài tổng số trường hợp nhầm.
- Ghi rõ đây là lỗi định vị/nhầm lớp theo phép ghép hình học, không mặc nhiên kết luận prompt là nguyên nhân duy nhất.
Lý do của điểm cuối: mô hình có thể nhầm vì prompt, vì vật thể khó phân biệt, vì VLM tạo box sai vị trí hoặc vì định nghĩa nhãn gold chưa đủ rõ. Bảng này giúp phát hiện nơi cần điều tra, nhưng không tự chứng minh nguyên nhân.

5. OBB suy từ mask: hiện chỉ nên là phép đo phụ có điều kiện
FID-005 đề xuất đánh giá gián tiếp OBB thông qua góc và tâm của OBB suy ra từ mask nháp so với OBB suy từ mask gold. Tài liệu cũng ghi rõ câu hỏi OPN-08 về việc OBB có bắt buộc hay không.
Tôi đề xuất không đưa OBB vào tiêu chí quyết định “good enough” bắt buộc cho đến khi OPN-08 được chốt.
Nếu cần giữ phép đo này trong báo cáo thử nghiệm, cần bổ sung:
- Cách suy ra OBB từ mask.
- Quy ước góc và đơn vị góc.
- Cách tính sai lệch góc có xét tính tuần hoàn; ví dụ, hai hướng tương đương không nên bị coi là sai lệch lớn chỉ vì cách biểu diễn góc khác nhau.
- Cách xử lý vật thể gần vuông hoặc mask không có hướng rõ ràng.
- Cách xử lý mask nhiều mảnh và hình dạng có thể tạo ra OBB không ổn định.
- Cách tính sai lệch tâm: theo pixel hay chuẩn hóa theo kích thước ảnh.
- Việc chỉ đo trên cặp trúng có nghĩa là kết quả không bao gồm các vật thể bị bỏ sót.
Ngoài ra, chỉ so góc và tâm không thể hiện đầy đủ chất lượng OBB. Nếu sau này OBB là đầu ra bắt buộc, cần có phép đo kích thước hoặc mức chồng lấp OBB riêng, được xác định trong FID tương ứng.

6. Quyết định YES/NO: cần ghi căn cứ mà không tự tạo ngưỡng
Phần decide.record(lớp, YES/NO, người, lý do, basis, tệp chấm) là hợp lý. Trường basis giúp truy nguyên người quyết định đã dựa trên số liệu nào.
Tuy nhiên, tôi khuyến nghị làm rõ bốn điều.
Thứ nhất, không bắt buộc basis phải là một ngưỡng số. Andy đã nêu rằng ngưỡng good-enough chưa được James xác nhận và phụ thuộc vào số đo thực tế. basis có thể là mô tả hoặc danh sách các chỉ số mà người quyết định đã cân nhắc; không nên ép phải nhập một ngưỡng chưa được thống nhất.
Thứ hai, quyết định phải liên kết với đúng lớp và đúng phiên bản định nghĩa. Không được lấy kết quả chấm của một prompt cũ để quyết định cho phiên bản lớp đã thay đổi.
Thứ ba, phải lưu danh tính người quyết định và thời điểm quyết định. Nếu chỉ lưu tên, lý do và tệp chấm mà không có thời điểm hoặc định danh quyết định, việc truy nguyên về sau sẽ khó hơn.
Thứ tư, quyết định không được tự thay thế kết quả chấm. YES/NO là quyết định nghiệp vụ của con người; metrics là bằng chứng kỹ thuật. Hai dữ liệu này phải lưu riêng và liên kết với nhau.
Tôi cũng đề nghị quy định hành vi khi người dùng quyết định lại. Không nên ghi đè quyết định cũ; cần ghi sự kiện quyết định mới cùng lý do thay đổi, đồng thời xác định FID-002 sẽ phản ánh trạng thái hiện tại ra sao.

7. Đánh giá từng tiêu chí nghiệm thu T1–T6
Các tiêu chí hiện có đi đúng hướng, nhưng một số tiêu chí mới mô tả ví dụ thử nghiệm mà chưa định nghĩa đầy đủ điều kiện PASS/FAIL.
Test	Đánh giá	Khuyến nghị sửa
T1 — Box/point	Tái sử dụng 34 test của FID-001 giúp tránh viết lại logic.	Chạy regression suite thực tế và xác nhận vẫn PASS; không chỉ ghi con số 34 passed như một cam kết trên giấy.
T2 — Mask IoU	Có các ca cơ bản nhưng chưa đủ kiểm thử phép ghép và cách tính metrics.	Bổ sung duplicate predictions, nhiều gold, IoU dưới ngưỡng, ảnh âm tính, mask rỗng, mask sai kích thước và mask nhiều mảnh.
T3 — Gold không đổi	Hash danh sách khung và nhãn là cần thiết.	Phải xác định hash bao phủ những gì: định danh ảnh, phiên bản annotation, mask, lớp, đơn vị độc lập và phiên bản tập dữ liệu.
T4 — Quyết định	Bắt buộc người quyết định, tệp chấm và lịch sử append-only là đúng.	Kiểm thử người rỗng, file không tồn tại, file sai lớp, file thuộc model khác và quyết định lặp lại.
T5 — Gold không dùng để train	Ý tưởng đúng, nhưng test truyền danh sách khung gold vào hàm train chưa đủ.	Kiểm tra đường dẫn dữ liệu, manifest, bản sao, cache và lineage để phát hiện dữ liệu gold đi vào huấn luyện qua đường gián tiếp.
T6 — SAM 3 giúp/hại và nhầm lớp	Bao phủ hai chức năng quan trọng.	Bổ sung trường hợp kết quả bằng 0, kết quả âm, không có dự đoán, không có gold, nhiều dự đoán cùng khớp một gold và bootstrap ghép cặp.
7.1. T2 — Sửa ví dụ kiểm thử cho chính xác
Tài liệu nêu “mask lệch nửa = 1/3”. Điều này đúng với trường hợp hai hình chữ nhật có cùng kích thước, cùng chiều cao và lệch nhau một nửa chiều rộng theo phương ngang, nếu không có phần lệch theo phương khác.
Nhưng không nên dùng câu đó như quy tắc tổng quát cho mọi mask bị lệch một nửa. Nên viết test bằng các mask cụ thể, biết trước giao và hợp, để xác nhận giá trị IoU tính được.
Cũng cần có test xác nhận:
- Một cặp có IoU đúng bằng 0,3 được xử lý nhất quán với quy tắc ≥ 0,3.
- Các cạnh không hợp lệ không thể chiếm mất cặp hợp lệ tốt hơn trong Hungarian matching.
- Mỗi dự đoán và mỗi gold chỉ được ghép tối đa một lần.
- Mask nhiều mảnh của cùng một vật thể được đánh giá theo đúng quy tắc mà FID đã nêu.
7.2. T3 — Hash phải phản ánh đúng bộ dữ liệu được chấm
Nếu hash chỉ bao phủ danh sách frame và nhãn ở dạng tên tệp, nội dung mask có thể bị thay đổi mà hash vẫn không thay đổi, tùy cách triển khai.
Tôi đề xuất phân biệt:
- dataset_manifest_hash: định danh manifest và danh sách ảnh.
- annotation_hash: nội dung nhãn gold thực tế, bao gồm mask hoặc hình học tương ứng.
- class_definition_hash: định nghĩa và phiên bản lớp được chấm.
- evaluation_config_hash: các tham số ảnh hưởng đến phép chấm, bao gồm threshold, matching rule và phiên bản scorer.
Có thể kết hợp các hash này thành một định danh evaluation, hoặc lưu riêng rồi liên kết trong báo cáo. Không nhất thiết phải có bốn tệp hash riêng; quan trọng là có thể phát hiện các thay đổi có ảnh hưởng đến kết quả.
Đối với yêu cầu “hai model so sánh trên cùng gold”, phải xác nhận cả hai kết quả sử dụng cùng bộ dữ liệu và cùng cấu hình đánh giá có liên quan. Cùng hash tên frame nhưng khác phiên bản mask gold vẫn không phải một phép so sánh hợp lệ.
7.3. T5 — Bảo vệ gold khỏi training
Test hiện tại đề cập đường gọi train của FID-007 nhận danh sách frame gold thì phải lỗi. Đây là một test tốt, nhưng nên coi nó là một trường hợp trong bộ kiểm thử lớn hơn.
Các rủi ro cần xét:
- Gold được sao chép sang thư mục khác rồi đưa vào train.
- Cache hoặc tệp xuất từ gold bị sử dụng như dữ liệu huấn luyện.
- Manifest training vô tình chứa các frame gold.
- Dữ liệu gold có cùng ảnh hoặc cùng nguồn với dữ liệu training nhưng tên tệp khác.
- Một đơn vị độc lập bị chia giữa gold và train, gây rò rỉ dữ liệu liên quan.
FID-005 không cần tự xây dựng hệ thống chống rò rỉ dữ liệu hoàn chỉnh. Nhưng hợp đồng giữa FID-003, FID-005 và FID-007 phải xác định cách nhận diện tập gold và cách kiểm tra trước khi huấn luyện.

8. Định dạng tệp chấm cần đủ thông tin để tái lập kết quả
FID-005 đề xuất lưu tại scores/<lớp>/<model>_<ngày>.json. Cách đặt này dễ đọc, nhưng không nên để tên lớp hoặc tên model do người dùng nhập trực tiếp quyết định đường dẫn vật lý. Có thể dùng ID an toàn cho đường dẫn và lưu tên hiển thị trong nội dung báo cáo.
Tôi đề xuất tối thiểu có các nhóm trường sau:
Nhóm	Thông tin cần lưu
Nhận diện	project_id, class_id, phiên bản định nghĩa lớp
Đầu vào	Manifest/hash ảnh, annotation hash, gold-set ID, đơn vị độc lập
Model	Model ID, revision/checkpoint, loại model, phiên bản adapter
Cấu hình	Prompt đã dùng, threshold, quy tắc matching, IoU threshold, phiên bản scorer
Box/point	TP, FP, FN và các metrics đã thống nhất
Mask	TP, FP, FN, precision, recall, F1, median matched IoU, end-to-end IoU
So sánh	Model A/B, hiệu số metrics, khoảng tin cậy, phương pháp bootstrap, số đơn vị độc lập
Chất lượng dữ liệu	Số ảnh, số ảnh có vật thể, số vật thể gold, số dự đoán, số output lỗi
Trạng thái đánh giá	Thời điểm chạy, trạng thái hoàn tất/lỗi, cảnh báo về kích thước gold
Truy nguyên	evaluation_id, log hoặc đường dẫn chi tiết đến các kết quả liên quan
Không nhất thiết mọi trường đều có giá trị cho mọi loại model. Ví dụ, một model chỉ có box không cần trường mask metrics; thay vào đó nên ghi rõ loại output nào không được hỗ trợ.
Quy tắc quan trọng
Nếu chạy lại cùng model và cùng cấu hình, không nên âm thầm ghi đè kết quả cũ. Mỗi lần chạy nên có một evaluation_id duy nhất, hoặc cơ chế versioning tương đương, để quyết định của con người luôn trỏ đến đúng bản báo cáo đã được xem.

9. Các điểm cần thống nhất giữa FID-002, FID-005 và FID-007
Đây là phần tôi khuyên xử lý trước khi triển khai vì ba FID liên kết trực tiếp với nhau.
Chủ đề	FID-002	FID-005	FID-007 cần làm rõ
Trạng thái lớp	Nhận quyết định và chuyển trạng thái	Ghi YES/NO cho từng lớp	Chỉ huấn luyện khi trạng thái và dữ liệu đầu vào hợp lệ
Định danh lớp	Cần ID ổn định và trạng thái riêng	Mọi báo cáo gắn đúng lớp	Model/checkpoint phải liên kết với lớp và phiên bản định nghĩa
Gold	Quản lý sẵn sàng theo lớp	Chấm và so sánh trên gold	Không đưa gold vào train; quy định tập dùng để quyết định giữ model
Bằng chứng	Lưu mã bằng chứng chuyển trạng thái	Lưu báo cáo chấm và quyết định	Ghi checkpoint, dữ liệu huấn luyện và kết quả đánh giá của model mới
Thay đổi định nghĩa	Quản lý phiên bản lớp	Không dùng kết quả cũ sai ngữ cảnh	Đánh giá lại khi thay đổi ảnh hưởng đến nhiệm vụ
“Tốt hơn”	Không tự quyết	Cung cấp hiệu số và khoảng tin cậy	Chốt tiêu chí giữ model, không để scorer tự suy diễn
Một vấn đề cần đặc biệt chú ý
FID-005 nói dùng cùng gold để so hai model, còn FID-007 dự kiến giữ model nếu tốt hơn trên gold. Nếu cùng một bộ dữ liệu được dùng lặp đi lặp lại để lựa chọn nhiều checkpoint, kết quả cuối cùng có thể bị thiên lệch theo hướng có lợi cho model được chọn.
Tôi khuyến nghị thống nhất cách phân vai:
- Tập phát triển: lựa chọn prompt, threshold và cấu hình nếu cần.
- Tập quyết định: phục vụ đánh giá “good enough” và quyết định vận hành theo quy trình đã chốt.
- Tập xác nhận độc lập: kiểm tra kết luận giữ model mới khi cần bằng chứng độc lập.
Đây là đề xuất tổ chức đánh giá; tên gọi, số lượng tập và cách phân bổ phải được thống nhất với SRS và các FID liên quan. Không nên tự tách tập theo tỷ lệ phần trăm khi chưa biết cấu trúc dữ liệu và số đơn vị độc lập thực tế.
10. Những chỉnh sửa tôi đề xuất đưa thẳng vào FID-005 v0.4
Tôi khuyến nghị giữ nguyên mục tiêu, phạm vi và các quyết định đã ghi nhận trong v0.3; chỉ bổ sung các quy tắc còn thiếu. Không tự đưa ngưỡng YES/NO vào tài liệu.
P0
Sửa §3 — Phương pháp chấm
Bổ sung định nghĩa đầy đủ về Hungarian matching cho mask, xử lý cạnh IoU không hợp lệ, mask rỗng, ảnh không có vật thể, dự đoán dư và trường hợp gold bị bỏ sót.



P0
Sửa §3 — Bảo vệ tính độc lập của gold
Nêu rõ tập nào được dùng để lựa chọn threshold/prompt và tập nào dùng để xác nhận cuối cùng. Không dùng F1 tốt nhất từ việc quét trên gold cuối cùng làm kết quả chính.



P0
Sửa §3 — Bootstrap và báo cáo
Quy định lấy mẫu theo đơn vị độc lập, giữ cặp hai model trong từng đơn vị, tính lại hiệu F1 trong mỗi lần bootstrap và báo số đơn vị cùng cảnh báo khi dữ liệu nhỏ.



 P1 
Sửa §3 — SAM 3 giúp/hại và nhầm lớp
Chốt cách chuyển mask thành box, cách ghép độc lập cho hai nhánh, quy tắc bảng nhầm lớp A × B và phạm vi diễn giải kết quả.



P1
Sửa §3–§5 — Bằng chứng và kiểm thử
Bổ sung định danh/hash của dữ liệu, annotation, lớp và cấu hình đánh giá; mở rộng T2–T6; kiểm tra đường rò rỉ gold vào training thay vì chỉ kiểm tra danh sách frame đầu vào.



P1
Sửa §6 — Câu hỏi còn mở
Giữ nguyên việc chưa chốt ngưỡng YES/NO; ghi rõ OPN-08 về OBB và thống nhất tiêu chí “model tốt hơn” với FID-007.



11. Quyết định nào nên giữ, quyết định nào chưa nên chốt?
Nội dung	Khuyến nghị
“Good enough” quyết định riêng từng lớp	Giữ nguyên.
Con người quyết định YES/NO	Giữ nguyên.
Không đặt trước ngưỡng YES/NO	Giữ nguyên.
Dùng mask làm phép đo chính	Giữ như đề xuất V3, nhưng cần Andy xác nhận và làm rõ OPN-08/đầu ra thực sự bắt buộc.
IoU ≥ 0,3 để ghép cặp	Có thể giữ làm quy tắc hiện tại, nhưng phải bảo đảm nhất quán với FID-001 và kiểm thử biên.
Tối thiểu 5 đơn vị độc lập	Giữ như điều kiện cảnh báo/tối thiểu hiện tại; không diễn giải thành bảo đảm đủ sức mạnh thống kê.
Giữ model nếu tốt hơn trên gold	Chưa đủ để kết luận; cần FID-007 định nghĩa phép so sánh và bảo vệ tập đánh giá khỏi việc lựa chọn lặp lại.
OBB là tiêu chí bắt buộc	Chưa chốt khi OPN-08 chưa được giải quyết.
12. Kết luận và thứ tự thực hiện
FID-005 v0.3 có nền tảng tốt và thể hiện đúng tinh thần của quy trình: đo lường bằng dữ liệu, quyết định theo từng lớp và không để phần mềm tự đặt ra tiêu chuẩn nghiệp vụ chưa được thống nhất.
Nhưng tôi chưa khuyến nghị code hoàn chỉnh theo bản hiện tại. Ba việc cần giải quyết trước là:
1. Chốt phương pháp chấm mask và các trường hợp biên.
2. Chốt cách sử dụng gold, bootstrap và so sánh model để tránh kết luận lạc quan giả tạo.
3. Đồng bộ hợp đồng dữ liệu, bằng chứng và trạng thái với FID-002 và FID-007.
Sau đó mới hoàn thiện test, chạy thử trên dữ liệu Hydro và lưu kết quả thực nghiệm. Không nên đánh dấu nghiệm thu chỉ vì test tự dựng đã PASS; cần phân biệt test tính đúng của code với bằng chứng cho thấy phương pháp có giá trị trên dữ liệu thật.