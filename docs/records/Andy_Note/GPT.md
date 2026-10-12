Đánh giá phản biện cuối cùng — LVL-FID-009 v0.5
Kết luận của tôi: chưa nên chuyển v0.5 sang APPROVED hoặc bắt đầu triển khai src/lvl/split.py theo toàn bộ đặc tả hiện tại. Hướng thiết kế đã tiến bộ rõ rệt, đặc biệt ở việc chia theo đơn vị độc lập, xử lý lớp hiếm, quản lý tiếp xúc với TEST và phân biệt đánh giá trong miền với miền mới. Tuy nhiên, vẫn còn một số mâu thuẫn ở cấp thuật toán và hợp đồng dữ liệu có thể khiến code làm đúng đặc tả nhưng kết quả đánh giá vẫn bị rò hoặc không còn độc lập.
Tôi sẽ phân biệt ba loại nhận xét:
- Lỗi logic cần sửa trước khi duyệt: các quy tắc tự mâu thuẫn hoặc không thể đồng thời bảo đảm.
- Rủi ro phương pháp: có thể triển khai được, nhưng phải ghi rõ giới hạn và cách diễn giải.
- Cải tiến sau: không nhất thiết chặn việc xây dựng bộ chia dữ liệu cơ bản.
Đánh giá dưới đây dựa trên toàn bộ nội dung v0.5 bạn đã cung cấp và các quyết định S1–S9 được ghi trong tài liệu. Tôi chưa xác minh độc lập các tài liệu CAL/FID/SRS gốc được dẫn chiếu, nên những khẳng định trích từ các tài liệu đó được xem là tiền đề của đặc tả, không phải bằng chứng tôi đã kiểm tra trực tiếp.
1. Những lỗi cần sửa trước khi duyệt
Tôi xếp 4 vấn đề dưới đây là P0: nếu không sửa, bộ chia dữ liệu có thể tạo ra các tập không nhất quán dù toàn bộ test code vẫn xanh.
P0-1. Quy tắc “nhóm liên thông đi cùng nhau” chưa tương thích với cách hash từng unit_key
Ở §3.1, tài liệu yêu cầu:
- Các ảnh cùng đơn vị độc lập phải đi cùng tập.
- Nếu một ảnh chứa nhiều đơn vị, các đơn vị liên quan phải đi cùng tập.
- Phân bể bằng sha256(salt + project_id + unit_key).
Ba quy tắc này chưa đủ để xác định cách xử lý khi hai đơn vị đã được gán vào hai bể khác nhau nhưng sau đó phát hiện chúng cùng xuất hiện trong một ảnh.
Ví dụ:
Thời điểm	Đơn vị	Bể đã gán
Lô 1	U-A	TRAIN
Lô 1	U-B	EVALUATION
Lô 2	Phát hiện ảnh chứa cả U-A và U-B	Xung đột
Nếu ép hai đơn vị cùng bể, một đơn vị cũ phải đổi bể, trái T2. Nếu giữ nguyên bể, vi phạm quy tắc nhóm liên thông và có nguy cơ rò rỉ.
Đề xuất bắt buộc: không hash riêng từng unit_key rồi mặc định rằng mọi quan hệ được phát hiện sau này sẽ không ảnh hưởng đến phân chia. Cần có quy tắc phát hiện xung đột:
1. Nếu quan hệ mới nối hai đơn vị khác bể, đánh dấu SPLIT_CONFLICT và dừng việc train/chấm các tập liên quan.
2. Không tự động chuyển bể hay âm thầm loại ảnh để làm cho phép chia trông hợp lệ.
3. Chỉ cho phép giải quyết bằng một quyết định có ghi sổ; nếu phải thay đổi vai trò của dữ liệu đã khóa, tạo phiên bản split mới và ghi rõ phiên bản trước không còn là cùng một phép đánh giá.
4. Bổ sung test cho tình huống liên thông phát hiện muộn.
Đây là vấn đề cấu trúc, không phải lỗi có thể xử lý chỉ bằng cách chọn seed khác.
P0-2. Chưa xác định rõ TEST theo miền có nằm trong bể 30% hay không
§3.1 mô tả hash đơn vị vào TRAIN khoảng 70% hoặc EVALUATION khoảng 30%. Nhưng §3.2b yêu cầu khi có ít nhất 4 miền, giữ nguyên một miền làm TEST.
Nếu miền đó đã được hash vào TRAIN, phải chuyển dữ liệu đã khóa. Nếu miền đó đã vào EVALUATION, phải loại khỏi bước phân tầng VAL/TEST. Nếu 70/30 vẫn tính trên toàn bộ dữ liệu sau khi giữ miền, tỷ lệ TRAIN thực tế có thể thấp hơn đáng kể.
Đề xuất: xác định thứ tự phân chia rõ ràng và duy nhất:
1. Xác định miền mục tiêu và khóa miền TEST trước.
2. Gán toàn bộ đơn vị thuộc miền đó vào test.
3. Chỉ hash phần miền còn lại vào train hoặc hold.
4. Chỉ phân tầng hold của các miền còn lại thành val và test trong miền.
5. Báo cáo riêng tỷ lệ thực tế, vì sau khi giữ nguyên một miền, không thể cam kết tỷ lệ 70/15/15 cho toàn dự án.
Cần quyết định rõ pool_ratio có áp dụng sau khi tách miền TEST hay không. Tôi khuyến nghị là có.
P0-3. Manifest bất biến nhưng class_ids_seen thay đổi theo thời gian
§3.3 yêu cầu split_manifest.jsonl là append-only, mỗi dòng cũ không sửa. Tuy nhiên, schema hiện có class_ids_seen, trong khi lớp chỉ được biết sau khi người gán nhãn ở các giai đoạn sau.
Nếu cập nhật class_ids_seen trong dòng cũ, manifest không còn bất biến. Nếu không cập nhật, trường đó không phản ánh dữ liệu hiện tại.
Đề xuất: tách sự kiện phân chia và sự kiện gán nhãn:
- split_assignment: ảnh, hash, đơn vị, miền, vai trò, cấu hình và thời điểm gán.
- label_observed: ảnh/đơn vị, lớp xuất hiện, phiên bản định nghĩa lớp, người gán và thời điểm.
- split_transition: chỉ ghi khi có quyết định chuyển vai trò hợp lệ; không ghi đè sự kiện trước.
Bảng class × split phải được dựng từ các sự kiện này tại một phiên bản dữ liệu cụ thể. Như vậy, vừa giữ được lịch sử bất biến vừa cập nhật được thông tin lớp.
P0-4. T7 yêu cầu tối thiểu 2 đơn vị ở VAL và TEST, nhưng đặc tả lại nói tỷ lệ chỉ là mục tiêu
T7 yêu cầu bent strand có ít nhất 2 lỗi ở VAL và 2 lỗi ở TEST. Nhưng §3.2 nói 70/15/15 là mục tiêu, không bảo đảm; nhóm chứa nhiều lớp có thể làm cho phân tầng hoàn hảo bất khả thi.
Đây là mâu thuẫn giữa tiêu chí bắt buộc của test và giới hạn đã thừa nhận của thuật toán.
Đề xuất: sửa T7 thành kiểm tra hai điều:
- Với dữ liệu Hydro cụ thể và cấu hình/seed đã khóa, bộ chia tạo được kết quả đáp ứng điều kiện 2/2 hay không.
- Nếu không thể vì ràng buộc nhóm, thuật toán phải báo SPLIT_INFEASIBLE hoặc REPORTABLE_LOW_N, nêu nguyên nhân và không tự ý phá nhóm hay chọn seed theo kết quả model.
Nếu muốn T7 luôn phải xanh, cần xác nhận trước bằng phép chạy split thuần dữ liệu rằng cấu hình Hydro đã chọn thực sự khả thi. Không nên để test ép thuật toán vi phạm các quy tắc chống rò.

2. Các vấn đề P1 cần chốt trong đặc tả
P1-1. Quy tắc S6 chọn miền lớn thứ hai chưa có căn cứ đủ mạnh
Ưu tiên miền do khách hàng chỉ định làm mục tiêu triển khai là hợp lý. Nhưng nếu khách không chỉ định, “chọn miền có số đơn vị nhiều thứ hai” hiện là một heuristic, không phải nguyên tắc thống kê đã được chứng minh.
Cần xác định mục tiêu của quy tắc này là gì: đủ mẫu để đánh giá, giữ đủ dữ liệu train, hay đại diện cho miền khách có thể triển khai tiếp theo? Ba mục tiêu đó không luôn dẫn đến cùng một miền được chọn.
Tôi đề xuất:
- Giữ lựa chọn của khách hàng nếu được ghi nhận trước khi xem kết quả model.
- Nếu không có chỉ định, dùng miền lớn thứ hai chỉ như quy tắc mặc định vận hành; ghi rõ lý do và số đơn vị.
- Nếu miền được chọn thiếu các lớp quan trọng, vẫn giữ nguyên giao thức đã chọn và báo class_not_present_in_test_domain; không chuyển miền chỉ vì kết quả model hoặc vì muốn có bảng lớp đẹp hơn.
- Lưu tất cả trường miền độc lập, chẳng hạn camera, equipment, route, capture_session, delivery_batch. domain_key nên chỉ ra chiều domain nào đang được kiểm định trong dự án này, không gom các khái niệm khác nhau thành một khóa không phân biệt.
Leave-one-domain-out là một phương pháp khảo sát thường dùng, nhưng kết quả phụ thuộc vào miền bị bỏ ra; các tài liệu phương pháp cũng cảnh báo về sự thiếu ổn định khi số miền hạn chế. 

Springer Nature Link



P1-2. Lớp hiếm: quy tắc chọn gold chưa xác định số đơn vị phải chọn
S7 đã xử lý đúng một nguy cơ: không dồn tất cả đơn vị của lớp hiếm vào gold chỉ để thỏa yêu cầu “lớp nào cũng có gold”. Nhưng câu “theo quy tắc chọn mẫu đã thống nhất” vẫn chưa đủ để lập trình.
Ví dụ, một lớp có 3 đơn vị trong hold. Quy tắc hiện tại cho phép chọn một số đơn vị làm gold, giữ số còn lại chưa gán và để TEST trống. Nhưng chưa rõ phải chọn 1, 2 hay cả 3 làm gold, và cách bảo đảm quy tắc “mỗi lớp phải có gold” khi có nhóm liên thông.
Cần ghi rõ:
1. Đơn vị chọn gold được chọn theo đơn vị độc lập, không theo số khung.
2. Số đơn vị tối thiểu cần để lớp xuất hiện trong gold là bao nhiêu.
3. Nếu nhóm liên thông làm số lượng thực tế khác dự kiến, xử lý thế nào.
4. Nếu không thể vừa có gold vừa giữ được đánh giá độc lập, trạng thái nào được ghi và điều gì không được kết luận.
Tôi không đề xuất tự đặt một con số mới khi tài liệu chưa có căn cứ để chọn nó.
P1-3. REPORTABLE_LOW_N và group k-fold chưa được phân biệt về mục đích
§3.2b quy định group k-fold chỉ chạy trên TRAIN, không chạm VAL/GOLD hay TEST. Đây là ranh giới dữ liệu nhất quán với quyết định đã chốt.
Nhưng kết quả k-fold trên TRAIN chỉ cho biết hiệu suất trong các phép chia phát triển đó. Nó không thể thay thế phép đánh giá trên gold/test của lớp hiếm. Group-aware cross-validation hữu ích để tránh cùng một nhóm xuất hiện trong cả phần fit và phần đánh giá, nhưng phân tầng theo nhóm vẫn có thể không đạt tỷ lệ lớp mong muốn khi số nhóm ít hoặc phân bố nhóm lệch. 

scikit-learn 1.9.1 documentation
+1



Đề xuất: trong split_report.json, ghi riêng:
- gold_evaluation_status
- test_evaluation_status
- train_group_cv_status
Không được chuyển kết quả từ train_group_cv_status thành bằng chứng rằng lớp đã được kiểm định độc lập trên khách hàng.
P1-4. Vùng đệm thời gian và độ giống chưa được định nghĩa nhất quán với TEST theo miền
§3.1 chỉ nói loại khung TRAIN/hold cách nhau không quá buffer_frames. §3.2 lại nói loại ảnh TRAIN/VAL giống trực tiếp ảnh TEST.
Cần làm rõ vùng đệm thời gian áp dụng cho mọi ranh giới giữa các tập, bao gồm TRAIN–TEST, VAL–TEST và TEST miền mới, hay chỉ TRAIN–hold. Nếu chỉ áp dụng TRAIN–hold, một khung liền kề TEST có thể vẫn nằm trong VAL hoặc TRAIN ở các cấu hình khác.
Đề xuất định nghĩa chung: mọi ảnh bị vùng đệm loại đều có trạng thái excluded, lý do và ảnh tham chiếu; không được lặng lẽ xóa khỏi thống kê mẫu. Quy tắc metadata là chính, similarity chỉ là tín hiệu gắn cờ nếu chưa hiệu chỉnh.
P1-5. “Mở TEST một lần theo bản model phát hành” tốt cho kiểm toán, nhưng không bảo toàn tính độc lập qua nhiều vòng
S8 đã diễn đạt tương đối tốt: mỗi bản phát hành ghi một sự kiện test_result_viewed; nếu kết quả ảnh hưởng tới sửa model hoặc quy trình, các lần chấm sau không còn độc lập.
Điểm cần thêm là phiên bản nhãn TEST. Một bản model có thể được chấm khi mới có nhãn cho một số lớp; về sau, các lớp mới được gán nhãn trên cùng ảnh. Nếu không lưu snapshot nhãn và cấu hình metric, so sánh giữa hai bản model có thể không còn cùng điều kiện đánh giá.
Đề xuất thêm vào sự kiện TEST: test_annotation_snapshot_id, test_manifest_hash, model_release_id, metric_config_hash. Không nên gọi hai kết quả là so sánh trực tiếp nếu chúng dùng các snapshot nhãn khác nhau mà chưa tính lại trên cùng phạm vi dữ liệu.
Việc ghi sổ số lần mở TEST không ngăn được thích nghi dần theo kết quả. Nghiên cứu về adaptive data analysis và reusable holdout nhấn mạnh chính nguy cơ này khi tập giữ lại được dùng lặp đi lặp lại để định hướng lựa chọn mô hình. 

Cynthia Dwork



3. Hai điểm phương pháp cần ghi rõ để tránh hiểu sai
3.1. Gold có thể bị thích nghi dần, dù không dùng để chọn checkpoint
Tài liệu đã phân biệt đúng: chọn prompt, ngưỡng và checkpoint trên dev trong TRAIN; gold dùng để chấm và hỗ trợ quyết định “đủ tốt chưa?” hoặc “giữ model mới không?”.
Tuy nhiên, nếu nhiều model liên tiếp được chấm trên gold rồi người dùng chọn giữ model có kết quả tốt hơn, gold vẫn đang tham gia vào quá trình lựa chọn model ở cấp phát hành. Điều đó không giống chọn checkpoint bên trong một lần train, nhưng vẫn tạo nguy cơ thích nghi theo gold.
Tôi không yêu cầu bỏ quyết định của Andy về vai trò gold. Tôi đề nghị thêm một ghi chú bắt buộc:
Kết quả gold là căn cứ vận hành để ra quyết định trong vòng phát triển; khi được dùng lặp lại để so sánh và lựa chọn model, kết quả gold không được diễn giải như một ước lượng độc lập, không thiên lệch của hiệu suất tổng quát hóa. Đánh giá cuối cùng cần dựa trên TEST chưa được dùng để điều chỉnh model hoặc quy trình.

3.2. Hydro v0.3-LVL không phải đánh giá độc lập mới nếu dữ liệu đã được tiếp xúc
Tài liệu đã ghi nhận val/test cũ của Auto_Label đã được xem và gọi là “holdout đã khóa”, không phải dữ liệu chưa từng thấy. Đây là cách diễn đạt thận trọng.
Nhưng đổi cách chia dữ liệu không xóa được lịch sử tiếp xúc. Nếu dữ liệu Hydro đã được dùng để phát triển hoặc so sánh model, việc chia lại thành v0.3-LVL có thể hỗ trợ phân tích theo lớp tốt hơn, nhưng không biến các kết quả đó thành một phép đánh giá độc lập chưa từng được tiếp xúc.
Đề xuất giữ nguyên kế hoạch EXP-001, nhưng mọi báo cáo cần nêu rõ mục đích là tái phân tích/phân tầng lại dữ liệu đã tiếp xúc, không dùng để chứng minh hiệu suất trên holdout độc lập mới.

4. Các lỗi nhỏ hơn nhưng nên sửa ngay trong bản đặc tả
Vị trí	Vấn đề	Sửa đề xuất
§3.1	Hash tính trên unit_key, nhưng chưa nói cách tạo khóa ổn định cho nhóm nhiều đơn vị	Quy định khóa gán bể và xử lý xung đột liên thông trước khi code
§3.1	salt và stratify_seed chưa nêu rõ phạm vi vòng đời	Tạo một lần cho phiên bản split; không tự sinh lại khi chạy lại
§3.1	split_config_hash chưa định nghĩa cách chuẩn hóa cấu hình	Hash cấu hình chuẩn hóa, gồm các trường thực sự ảnh hưởng kết quả; thay đổi cấu hình phải tạo phiên bản mới
§3.3	class_ids_seen nằm trong manifest bất biến	Chuyển thông tin lớp sang sự kiện nhãn append-only
§3.3	Kiểm tra image_sha256 nằm trong một tập chưa mô tả cách xử lý ảnh trùng đã phát hiện sau khi khóa	Xung đột phải dừng và ghi sự kiện; không tự chuyển tập
§3.4	Báo cáo số mask nhưng chưa xác định phiên bản nhãn và phạm vi snapshot	Thêm phiên bản định nghĩa lớp/nhãn và snapshot được báo cáo
§4	Tên test T7b đứng trước T8/T7	Sắp lại mã test theo thứ tự số, không đổi ý nghĩa
§5	Hydro T7 chạy trước GPU nhưng chưa nêu rõ đầu ra được lưu ở đâu, gắn với cấu hình nào	Lưu split_report.json, config hash, manifest hash và phiên bản thuật toán
Một lưu ý về thuật toán: phân tầng theo nhóm không đồng nghĩa với việc luôn đạt phân bố lớp mong muốn. Ngay cả StratifiedGroupKFold cũng chỉ cố gắng cân bằng lớp trong khi giữ nguyên nhóm; kết quả có thể lệch khi số nhóm hoặc cấu trúc dữ liệu không cho phép phân tầng hoàn hảo. 

GitHub
+1



5. Thứ tự sửa trước khi giao Claude triển khai
Tôi đề xuất trình tự này để tránh viết code rồi phải sửa lại cấu trúc dữ liệu.
1. Chốt hợp đồng đơn vị và nhóm liên thông. Xác định khóa nào được hash, xử lý ra sao khi phát hiện quan hệ mới giữa các đơn vị đã ở khác tập; thêm trạng thái xung đột và quy tắc dừng.
2. Chốt thứ tự giữ miền và chia bể. Miền TEST được khóa trước; hash chỉ chạy trên phần dữ liệu còn lại; tỷ lệ cuối cùng được báo cáo thay vì cam kết.
3. Chốt mô hình manifest append-only. Tách sự kiện phân chia, gán nhãn, chuyển vai trò và mở kết quả TEST; định nghĩa phiên bản snapshot.
4. Chốt hành vi khi không thể phân tầng. Sửa T7 để không ép thuật toán phá nhóm; định nghĩa trạng thái lỗi hoặc báo cáo giới hạn khi không thể có đủ đơn vị.
5. Chốt quy tắc gold cho lớp hiếm. Xác định cách chọn mẫu và điều kiện tối thiểu để báo cáo, không tự suy diễn một số lượng chưa được phê duyệt.
6. Sau đó mới code và chạy test. Chạy test tổng hợp, sau đó chạy Hydro split và kiểm tra báo cáo; chỉ khi các kiểm tra chống rò đạt mới dùng kết quả cho EXP-001.
6. Quyết định cuối cùng
Khuyến nghị: giữ DRAFT, sửa các điểm P0

Đây là đánh giá thiết kế, không phải xác nhận rằng mã hiện tại đã được kiểm thử.

Nên giữ
Chia theo đơn vị độc lập; tách TRAIN, VAL/GOLD, TEST; xử lý lớp hiếm bằng REPORTABLE_LOW_N; ghi nhận tiếp xúc với TEST; giữ riêng giao thức trong miền và miền mới; hiệu chỉnh vùng đệm độ giống trước khi dùng.


Phải sửa trước khi duyệt
1. Xung đột giữa nhóm liên thông và hash ổn định.
2. Thứ tự giữ miền TEST và chia bể 70/30.
3. Manifest bất biến nhưng thông tin lớp thay đổi.
4. T7 đòi hỏi phân bố tối thiểu mà thuật toán không bảo đảm.



Nhận xét tổng thể: v0.5 đã xử lý tốt hơn nhiều rủi ro phương pháp so với một cách chia 70/15/15 ngẫu nhiên theo ảnh. Điểm yếu còn lại không phải thiếu thêm quy tắc cân lớp, mà là chưa định nghĩa đầy đủ cách duy trì tính nhất quán khi dữ liệu, quan hệ giữa các đơn vị và nhãn thay đổi theo thời gian.
Tôi sẽ không yêu cầu viết lại toàn bộ FID-009. Hãy sửa bốn điểm P0, chốt các quy tắc vận hành P1 nêu trên và bổ sung test cho các trường hợp xung đột. Sau đó có thể đánh giá lại để chuyển sang APPROVED.