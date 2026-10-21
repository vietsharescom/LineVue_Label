Phản biện bổ sung FID-008 v1.2 DRAFT — sau thất bại EXP-040
Tôi đánh giá §3.10 là đúng hướng và cần thiết, nhưng chưa nên xem v1.2 là bản đã đủ điều kiện triển khai toàn bộ. Thay đổi quan trọng nhất là chuyển trọng tâm từ “Qwen/SAM 3 có dự đoán được không?” sang “ảnh đầu vào có giữ được tín hiệu của lỗi, đầu ra có đúng hình học, và phép đo có thực sự đánh giá đúng nhiệm vụ không?”.
Theo phần EXP-040 được ghi trong bản dự thảo, có ba phát hiện đáng chú ý:
- 237/241 box là cả sợi cáp khi đưa ảnh nguyên khung vào Qwen.
- Cắt và phóng ảnh giúp box cục bộ tăng từ 4 lên 92; 54 box có tâm nằm trong vết. Tuy nhiên, 42/54 trường hợp trúng vùng vẫn sai lớp.
- Thước tìm vùng không xét lớp @ IoU 0,3 cho kết quả khác đáng kể so với thước có lớp @ IoU 0,5. Cách chấm cũ có thể che mất phần cải thiện về định vị. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx
Các con số này hỗ trợ giả thuyết rằng độ phân giải đầu vào, cách tạo vùng ứng viên và cách chấm là ba vấn đề riêng biệt. Chúng chưa chứng minh rằng chỉ cần sửa §3.10 thì toàn bộ pipeline sẽ đạt chất lượng cần thiết.
Tôi chia phản biện thành ba mức:
- P0 — cần giải quyết trước khi chạy EXP-041 chính thức: tránh rò dữ liệu, khoá đúng cấu hình, xác minh hình học và đảm bảo phép đo có ý nghĩa.
- P1 — cần chốt trước khi dùng kết quả để quyết định: tiêu chí cổng, cách tính mẫu số, xử lý nháp không đọc được và tiêu chuẩn đánh giá chất lượng.
- P2 — cần làm rõ để bảo trì lâu dài: tính nhất quán của trạng thái, sổ sự kiện, phục hồi và quy tắc huỷ run.
1. P0 — những điểm có thể làm EXP-041 cho ra kết quả sai lệch
P0.1. Phải tách lỗi đầu vào khỏi lỗi mô hình
§3.10b và §3.10c hiện thay đổi nhiều thứ cùng lúc:
- Cắt theo mask cáp thay vì ảnh nguyên khung.
- Thay đổi độ phóng và kích thước model thực nhận.
- Chia ảnh thành các ô, có chồng lấp.
- Chuyển từ tìm theo tên lớp sang tìm vùng trước, gán lớp sau.
- Chạy SAM 3 trên ô cắt thay vì ảnh toàn khung.
- Lọc box quá dài và gộp box trùng giữa các ô.
Đây là những thay đổi hợp lý, nhưng nếu chạy một lần rồi thấy tốt hơn thì sẽ không biết yếu tố nào tạo ra cải thiện. Nếu vẫn tệ, cũng khó biết nên sửa Qwen, cách chia ô, SAM 3 hay quy tắc lọc.
Đề nghị bổ sung vào §3.10 hoặc README EXP-041:
1. Lưu baseline EXP-040 với đúng cấu hình và dữ liệu đã dùng.
2. Kiểm tra riêng ảnh đầu vào và phép biến đổi toạ độ.
3. So sánh ít nhất hai cấu hình trên cùng một tập ảnh: ảnh nguyên khung và ảnh chuẩn bị theo §3.10b.
4. Sau khi xác nhận lợi ích của chuẩn bị ảnh, mới bật tìm vùng không gắn lớp và SAM 3 theo ô.
5. Chỉ kết luận cải thiện khi sử dụng cùng tập tham chiếu và cùng quy tắc ghép dự đoán với nhãn.
Không nhất thiết phải thực hiện một ma trận ablation lớn trên GPU 6 GB. Mục tiêu là giữ đủ đối chứng để xác định nguyên nhân, không phải thử mọi tổ hợp.
P0.2. Không được để hold vừa là gold cuối vừa là dữ liệu cho quyết định phát triển
§3.10a xác định hold là nguồn dự kiến cho gold_final, nhưng chính dự thảo cũng ghi rằng hold đang được dành cho FID-011 bước D và FID-012 pha V. Q17 chưa được Andy chốt.
Đây là xung đột về vai trò dữ liệu, không phải vấn đề đặt tên đơn thuần.
Nếu dùng một phần hold để chọn cách cắt, độ phóng, prompt hoặc cách chạy SAM 3, thì phần ảnh đó đã tham gia phát triển cấu hình. Nó không thể tiếp tục được coi là tập đánh giá cuối độc lập cho chính cấu hình được chọn từ kết quả đó.
Đề nghị: chưa triển khai đường gold_final bằng hold cho đến khi Q17 được chốt và có manifest chia theo đơn vị độc lập. Nếu phải dùng hold để phát triển Stage 0, hãy ghi rõ phần đã tiếp xúc và không gọi phần đó là đánh giá cuối độc lập.
Đặc biệt, CONFIG_LOCKED chỉ bảo đảm rằng cấu hình được ghi lại và không bị âm thầm thay đổi. Nó không tự làm cho dữ liệu đã xem trở thành độc lập. Việc tạo cấu hình mới sau khi xem kết quả cũng không xoá được mức tiếp xúc trước đó.
P0.3. Năm ảnh audit là cổng kiểm tra kỹ thuật, không phải bằng chứng chất lượng
§3.10e yêu cầu audit --n 5 trước lượt GPU đầu tiên. Đây là kiểm tra tốt để phát hiện lỗi biến đổi toạ độ, lỗi quy đổi box và sai lệch mask khi đi qua CVAT.
Tuy nhiên, năm ảnh không thể xác nhận rằng nguồn tìm vùng có precision/recall đủ tốt, nhất là khi lỗi dài, mảnh và hiếm.
Nên phân biệt hai loại kiểm tra:
Kiểm tra	Mục đích	Kết luận được phép
Audit 5 ảnh	Kiểm tra đường đi ảnh, box, mask và toạ độ	Đường biến đổi có vẻ đúng trên mẫu kiểm tra
Đánh giá gold_dev	Ước lượng chất lượng tìm vùng và phân loại	Bằng chứng phát triển, đã tiếp xúc
Đánh giá gold_final độc lập	Đánh giá cấu hình đã khoá	Chỉ hợp lệ nếu vai trò dữ liệu và quy trình độc lập được bảo đảm
Một cấu hình có thể vượt qua audit hình học nhưng vẫn tìm sai vùng. Ngược lại, một mô hình có thể tìm đúng vùng nhưng lỗi khi quy đổi box về ảnh gốc. Hai lỗi này phải được chấm riêng.
P0.4. Phải định nghĩa rõ mẫu số và cách ghép dự đoán
RPT-021 ghi 237/241 box là cả sợi cáp; sau cắt/phóng, số box cục bộ tăng từ 4 lên 92, trong đó 54 box có tâm nằm trong vết. Những số này cho thấy sự khác biệt lớn, nhưng cần kiểm tra tính so sánh của chúng trước khi kết luận mức cải thiện.
Ví dụ, 54 box có tâm trong vết không đồng nghĩa với 54 vết được định vị đúng. Một box có thể chỉ chạm tâm vết nhưng không bao phủ đủ hình dạng; nhiều box có thể cùng trỏ tới một vết; một vết có thể không có box nào.
Tôi đề nghị §3.10d bắt buộc ghi:
- Tổng số ảnh, số ảnh có lỗi và số ảnh âm.
- Tổng số vết tham chiếu theo từng lớp và theo đơn vị lỗi vật lý.
- Tổng số box thô, box bị lọc, box sau NMS và box không đọc được.
- Quy tắc ghép một-một giữa dự đoán và ground truth.
- Precision, recall, F1 không xét lớp tại IoU 0,3; IoU 0,5 là thước phụ.
- Tỷ lệ tâm box nằm trong vết ±10 px chỉ là chỉ số phụ, không thay thế IoU.
- Kết quả có xét lớp được báo riêng, không dùng để phủ định khả năng định vị.
Cần thêm kiểm tra rằng các box bị lọc không làm mất vết thật, đặc biệt vết dài chiếm phần lớn chiều dài ô. Nếu lọc box dài ≥90% chiều dài ô, phải đo cả số box sai bị loại và số box đúng bị loại.
2. P1 — các thước đo và cổng quyết định cần phản biện thêm
P1.1. Không dùng cùng một ngưỡng để kết luận cả “tìm vùng” và “gán lớp”
§3.10d đã sửa đúng một điểm quan trọng: tách thước tìm vùng không xét lớp khỏi E10 có xét lớp. Tôi ủng hộ cấu trúc hai thước này.
Nhưng cần quy định rõ cách dùng từng thước:
- Thước tìm vùng: dùng để quyết định có nên tiếp tục thử quy trình gợi ý vùng cho người duyệt.
- E10 có xét lớp: dùng để đánh giá cả định vị lẫn phân loại.
- SAM 3 từ box nguồn và từ box gold: đo hai vấn đề khác nhau; kết quả từ box gold là mức tham chiếu có điều kiện, không phải hiệu quả đầu-cuối của pipeline.
Với kết quả EXP-040, 42/54 box có tâm trong vết vẫn sai lớp. Vì vậy, một hệ thống có thể cải thiện rõ việc tìm vùng mà chưa giúp người duyệt xác định loại lỗi. Nếu mục tiêu là giảm công gán nhãn, kết quả tìm vùng vẫn có thể hữu ích, nhưng chỉ khi thao tác đổi lớp và xoá vùng sai không tốn nhiều công hơn vẽ từ đầu.
P1.2. Cổng GP5: P ≥ 0,5 và R ≥ 0,3 chỉ nên là ngưỡng pilot
Ngưỡng đề xuất trong Q13 là precision tối thiểu 0,5 và recall tối thiểu 0,3 tại IoU 0,3. CONS-037 cũng ghi đây là ngưỡng pilot, không phải tiêu chuẩn chất lượng sản phẩm.
Tôi đồng ý với cách phân loại đó, nhưng cần thêm ba điều kiện:
1. Ngưỡng được chốt trước khi xem kết quả của cấu hình cần đánh giá.
2. Báo số đơn vị độc lập và khoảng tin cậy; không chỉ báo một điểm P/R.
3. Nếu số mẫu quá nhỏ hoặc khoảng tin cậy quá rộng để phân biệt đạt với không đạt, kết luận phải là chưa đủ bằng chứng, không phải tự động đạt.
Nếu không đạt GP5, hành vi đúng là không đưa nháp tự động lên CVAT theo quy trình có nháp. Nhưng nên cho phép chạy chế độ đánh giá nội bộ để nghiên cứu nguyên nhân, không ghi nhận đó là một lần triển khai thành công.
P1.3. gold_assisted = true là minh bạch về nguồn gốc, không phải bảo đảm tính độc lập
§3.10f yêu cầu ghi gold_assisted, nguồn ứng viên máy và tỷ lệ rà soát; gold_final cần reviewed_fraction = 1.0. Đây là bước tốt để truy vết.
Tuy nhiên, người duyệt 100% ảnh không tự loại bỏ thiên lệch do gợi ý máy. Nếu người duyệt nhìn thấy box hoặc lớp do chính cấu hình đang được đánh giá đề xuất, quyết định cuối có thể bị ảnh hưởng bởi gợi ý đó.
Đề nghị ghi thêm trong báo cáo:
- Người duyệt có thấy đề xuất máy hay không.
- Đề xuất nào được hiển thị, từ nguồn và phiên bản nào.
- Có bao nhiêu nhãn được giữ nguyên, sửa, xoá hoặc bổ sung.
- Quy trình phân xử các trường hợp bất đồng với nhãn tham chiếu.
Nếu gold_final được xây dựng có hỗ trợ từ máy, phải báo rõ điều đó và đánh giá mức độc lập thực tế. Với các trường hợp quan trọng, cần có bước xác minh tham chiếu không phụ thuộc vào dự đoán đang được chấm.
P1.4. Đừng gộp “độ chính xác của nháp” với “giá trị tiết kiệm công”
Mục tiêu cuối của FID-008 không chỉ là tạo ra box đẹp hơn. Pipeline cần giúp người dùng hoàn thành nhãn nhanh hơn mà không làm giảm chất lượng.
Do đó, ngoài các chỉ số mô hình, phép thử phải ghi:
- Thời gian sửa một ảnh có lỗi và một ảnh âm.
- Số thao tác ACCEPT / EDIT / DELETE / ADD.
- Số lần đổi lớp, số vùng phải vẽ lại và số lỗi do nháp gây ra.
- Chất lượng nhãn cuối cùng theo cùng một tiêu chí giữa cách có nháp và vẽ tay.
- Kết quả theo lớp, không chỉ trung bình gộp.
Đặc biệt, lô b001 trước đây có 0/16 nháp được chấp nhận và 15 nháp bị xoá. Đó là tín hiệu cảnh báo về công sửa, nhưng không đủ để định lượng mức tiết kiệm thời gian nếu không có đối chứng vẽ tay tương ứng. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

3. P2 — các vấn đề thiết kế và tính nhất quán trong FID-008
P2.1. Quy tắc nguồn dữ liệu cần được kiểm tra cả ở cấp ảnh gốc lẫn ảnh cắt
§3.10b yêu cầu lưu crop_of, hash ảnh gốc và resized_wh. Đây là hướng đúng. Tôi đề nghị không chỉ kiểm hash ảnh cắt, mà còn phải xác minh quan hệ giữa ảnh cắt, ảnh gốc và manifest.
Nếu cùng một ảnh gốc được chia thành nhiều ô, tất cả ô cần truy ngược được về đúng ảnh và đúng phiên bản chuẩn bị ảnh. Nếu ảnh được cắt hoặc phóng lại với tham số khác, phải tạo lần chạy mới.
Điều này đặc biệt quan trọng khi có các ô chồng lấp: NMS có thể gộp box trùng giữa các ô, nhưng không được làm mất nguồn gốc của box nào đã bị gộp.
P2.2. Cần tách score của Qwen khỏi score của SAM 3
§3.3 đã quy định score_kind bắt buộc và không gộp các thang điểm khác nhau. Tôi ủng hộ điều này.
Trong kết quả FID-008, SAM 3 có score 0,99 nhưng tạo mask cả cáp. Vì vậy, score đó không nên được diễn giải như xác suất annotation đúng. Tương tự, Qwen không trả confidence thì phải ghi score = null, không tự tạo điểm giả.
Cổng lọc nên dựa trên các điều kiện đã được kiểm chứng như hình học, độ phù hợp của vùng và kết quả đánh giá trên tập phát triển; không nên đặt một ngưỡng score chung cho các nguồn khác nhau.
P2.3. Trạng thái và lịch sử phiên bản không được che khuất kết quả thất bại
§3.10g bổ sung cancel cho run dở. Đây là thay đổi cần thiết, nhưng nên bảo đảm ba việc:
- Run bị huỷ vẫn giữ được mã run, lý do, người huỷ và liên kết tới log gốc.
- Việc xoá artifact tạm không xoá bằng chứng về lần chạy thất bại.
- Run blocked, cancelled, failed và completed phải phân biệt rõ trong status và báo cáo.
Tương tự, việc một cấu hình mới được CONFIG_LOCKED không có nghĩa cấu hình đó đã đạt. Sổ phải thể hiện riêng trạng thái khoá cấu hình và kết quả đánh giá.
4. Đề nghị bổ sung vào bản phản biện chính thức
Có thể thêm một mục mới vào tài liệu FID-008 v1.2, ngay sau §3.10, trước phần tiêu chí đạt. Đây là nội dung đề xuất để Andy xem xét, chưa phải quyết định đã được duyệt.
§3.11 — Phản biện sau EXP-040 và cổng bằng chứng cho EXP-041
Trạng thái: Đề xuất phản biện vòng 2; không thay đổi máy trạng thái FID-002 và chưa thay đổi các quyết định đã được Andy phê duyệt.
Kết luận từ EXP-040: Đầu vào ảnh nguyên khung làm mất khả năng phân biệt các vết nhỏ; 237/241 box là cả sợi cáp. Chuẩn bị ảnh theo vùng và phóng ảnh làm tăng số box cục bộ, nhưng 42/54 box có tâm nằm trong vết vẫn sai lớp. Vì vậy, phải tách ba vấn đề: giữ tín hiệu hình ảnh, tìm đúng vùng và xác định đúng lớp. Không được dùng kết quả của một vấn đề để suy ra hai vấn đề còn lại đã đạt.
P0 — Điều kiện trước khi chạy EXP-041 chính thức
1. Chốt vai trò dữ liệu trước khi chạy. gold_dev chỉ dùng phát triển và pilot; gold_final chỉ đánh giá cấu hình đã khoá nếu tính độc lập được bảo đảm; test tiếp tục bị khoá tới bàn giao. Chưa dùng hold làm gold_final cho tới khi Q17 được Andy quyết và sổ chia ghi đúng vai trò.
2. Lưu baseline EXP-040 và cấu hình chuẩn bị ảnh mới. So sánh trên cùng ảnh, cùng tham chiếu và cùng quy tắc chấm; không thay nhiều thành phần mà không lưu được đối chứng.
3. audit --n 5 là cổng kỹ thuật về hình học và đường đi ảnh, không thay thế đánh giá chất lượng trên gold_dev.
4. Chuẩn hoá mẫu số, quy tắc ghép dự đoán–ground truth một-một và cách tính precision/recall/F1. Báo số ảnh, số vết tham chiếu, số box thô, số box bị lọc/gộp và số box không đọc được.
5. CONFIG_LOCKED chỉ xác nhận cấu hình được ghi và khoá; không chứng minh dữ liệu đánh giá độc lập. Mọi lần chấm gold_final phải được ghi lại, kể cả kết quả không tốt.
P1 — Điều kiện trước khi dùng kết quả để quyết định
6. Báo riêng thước tìm vùng không xét lớp tại IoU 0,3, IoU 0,5 phụ, E10 có xét lớp và kết quả mask. Tâm box nằm trong vết là chỉ số phụ, không thay thế IoU.
7. Cổng GP5 P ≥ 0,5 và R ≥ 0,3 là ngưỡng pilot, không phải tiêu chuẩn sản phẩm. Chốt trước khi đánh giá; báo số đơn vị độc lập và khoảng tin cậy. Khi bằng chứng chưa đủ, kết luận inconclusive.
8. Báo rõ gold_assisted, nguồn đề xuất máy và việc người duyệt có nhìn thấy đề xuất hay không. Rà soát 100% không tự bảo đảm tính độc lập của nhãn tham chiếu.
9. Đo công sửa nháp so với vẽ tay: thời gian theo ảnh dương/âm, ACCEPT/EDIT/DELETE/ADD, đổi lớp, vẽ lại và chất lượng nhãn cuối cùng.
P2 — Truy vết và phục hồi
10. Mỗi ô cắt phải truy ngược được về ảnh gốc, hash, cấu hình chuẩn bị ảnh và lần chạy; box bị NMS gộp vẫn giữ được truy vết.
11. Không diễn giải score SAM 3 là xác suất annotation đúng. Score phải có score_kind; nếu nguồn không trả score thì ghi null.
12. cancelled, failed, blocked và completed phải phân biệt; huỷ run không xoá bằng chứng log và không tạo sự kiện chuyển trạng thái thành công.
Quy tắc kết luận: FID-008 có thể đạt tích hợp kỹ thuật mà chưa đạt giá trị auto-label. EXP-041 chỉ được kết luận cải thiện chất lượng tìm vùng khi phép đo đầu vào, mẫu số và quy tắc ghép đã được xác minh; chỉ được kết luận cải thiện giá trị cho người dùng khi có đối chứng thời gian và chất lượng nhãn cuối cùng. Không suy ra hiệu quả tổng quát từ một lô nhỏ hoặc chỉ từ ảnh âm.




5. Quyết định tôi đề xuất cho vòng duyệt này
Hạng mục	Khuyến nghị
Kiến trúc §3.10	Chấp thuận có điều kiện
Code các kiểm tra chuẩn bị ảnh, hash, quy đổi toạ độ	Có thể tiến hành sau khi xác định rõ tiêu chí kiểm thử
Chạy GPU EXP-041 chính thức	Chờ chốt nguồn dữ liệu, cấu hình đối chứng và cổng đánh giá
Dùng hold làm gold_final	Chưa chấp thuận khi Q17 còn mở
Dùng kết quả EXP-041 để tuyên bố deploy	Không; cần thêm bằng chứng về chất lượng và công người dùng
Kết luận cuối: Điểm yếu của FID-008 hiện không còn chỉ là “Qwen và SAM 3 ghép không tốt”. EXP-040 cho thấy pipeline trước đó vừa gặp vấn đề về độ phân giải, vừa gặp vấn đề định vị, phân loại và cách đo. §3.10 đã xử lý đúng hướng, nhưng cần khoá các điều kiện bằng chứng ở §3.11 trước khi chạy lại. Mục tiêu của EXP-041 không phải tạo ra nhiều box hơn; mục tiêu là xác định được vùng lỗi đúng, giữ được khả năng truy vết và chứng minh rằng quy trình mới thực sự hữu ích hơn cho người gán nhãn.