Phản biện LVL-FID-003 v0.1 — Gold set + CVAT
Câu hỏi bạn nêu — “Dựa vào đâu trong gold set này làm chuẩn? Đây chính là tập validation” — là vấn đề cốt lõi cần giải quyết trước khi triển khai FID-003.
Tôi đồng ý rằng cần phản biện từ chính câu hỏi này, thay vì chỉ kiểm tra CVAT có xuất được nhãn hay hash có hoạt động hay không.
FID-003 hiện đề xuất một quy trình tạo gold set từ nhãn do người gán, kiểm tra, đóng băng bằng hash và xác nhận GOLD_READY. Nhưng đóng băng một bộ nhãn chỉ bảo đảm tính toàn vẹn của dữ liệu; nó không chứng minh bộ nhãn đó đúng, đại diện cho dữ liệu thực tế hoặc đủ đáng tin để làm chuẩn so sánh model.
Có ba câu hỏi độc lập cần trả lời:
1. Độ đúng của ground truth: Vì sao nhãn do người gán được xem là chuẩn?
2. Vai trò của tập dữ liệu: Gold set này dùng để phát triển và hiệu chỉnh hệ thống, hay dùng để đánh giá độc lập?
3. Điều kiện sẵn sàng: Khi nào bộ dữ liệu thực sự đủ điều kiện để gọi là GOLD_READY?
Nếu chưa giải quyết ba câu hỏi này, FID-003 có thể vận hành đúng về mặt phần mềm nhưng vẫn tạo ra các kết luận kỹ thuật không đáng tin cậy.
1. Phản biện lớn nhất: Gold set hiện đang gánh quá nhiều vai trò
Theo FID-003, gold set được tạo bằng cách chọn khung theo đơn vị độc lập, nhờ người gán nhãn trong CVAT, kiểm tra, đóng băng rồi chuyển sang GOLD_READY. Sau đó, FID-005 sử dụng gold để chấm các model hiện tại và tương lai. FID-003 cũng quy định gold không được dùng để train, chọn prompt hoặc chọn threshold.
Đây là các quy tắc quan trọng, nhưng cần phân biệt tên gọi gold set với vai trò thống kê thực tế của bộ dữ liệu.
Vai trò	Câu hỏi cần trả lời
Bộ tham chiếu nhãn	Nhãn trong bộ dữ liệu có đúng và nhất quán không?
Tập phát triển/validation	Có được dùng để so sánh phương án, sửa prompt, chọn threshold hoặc cải thiện pipeline không?
Tập quyết định	Có được dùng để quyết định lớp đã đủ tốt để chuyển Stage 1 không?
Tập xác nhận độc lập	Có còn độc lập với quá trình lựa chọn model và cấu hình không?
Một bộ dữ liệu có thể mang tên “gold”, nhưng nếu người phát triển liên tục xem điểm số trên đó rồi sửa prompt hoặc lựa chọn cấu hình, thì về chức năng nó đã trở thành tập validation dùng cho phát triển, chứ không còn là phép kiểm tra cuối cùng độc lập.
Đó chính là điểm cần sửa trong quan hệ giữa FID-003, FID-005 và FID-007.
2. Phản biện P0: Phải tách “nhãn chuẩn” khỏi “tập validation”
Tôi đề xuất phân biệt hai khái niệm ngay trong FID-003.
- Ground truth: nội dung nhãn được xác nhận là tham chiếu cho việc đánh giá — gồm class, box, mask và quan hệ với ảnh/đơn vị dữ liệu.
- Evaluation set: tập ảnh cùng nhãn được dùng trong một phép đánh giá cụ thể. Nó có thể phục vụ phát triển, quyết định vận hành hoặc xác nhận độc lập, tùy vai trò được quy định.
Một tập ảnh không tự trở thành ground truth đáng tin chỉ vì được đưa vào CVAT và xuất ra COCO. Tương tự, một bộ nhãn đã được kiểm tra và đóng băng vẫn có thể là tập validation nếu kết quả của nó được sử dụng để lựa chọn phương án.
Tôi đề xuất sửa nguyên tắc của FID-003 như sau
Đề xuất, cần Andy xác nhận:
1. Gold phải có quy trình xác lập nhãn và kiểm tra chất lượng riêng.
2. Mỗi phiên bản gold phải được gán vai trò sử dụng rõ ràng.
3. Không dùng tập xác nhận độc lập để chọn prompt, threshold, cấu hình hoặc model.
4. Nếu dùng một tập để hỗ trợ quyết định “good enough”, phải ghi nhận rằng nó đã được dùng cho mục đích đó.
5. Nếu sau này thay đổi nhãn gold, tạo phiên bản mới và truy nguyên những báo cáo đánh giá bị ảnh hưởng.
FID-003 đã có ý tưởng gold_role = decision và gold_role = holdout theo ADD-05. Tôi khuyến nghị phát triển điểm này thành một quy tắc chính thức, thay vì để nó chỉ là lựa chọn “nếu chọn ADD-05”.
Vai trò của hai tập nên được hiểu thế nào?
Gold — decision

Dùng làm tham chiếu để chấm nháp, phân tích lỗi và hỗ trợ người có thẩm quyền quyết định YES/NO theo quy trình đã thống nhất. Nếu kết quả được dùng để thay đổi prompt hoặc cấu hình, cần ghi nhận lịch sử sử dụng.

Gold — holdout

Được giữ riêng để xác nhận độc lập theo quy trình đã định trước. Không sử dụng kết quả holdout để lựa chọn prompt, threshold, model hoặc cấu hình.

Một lưu ý quan trọng: nếu holdout được dùng để đưa ra quyết định chọn model, rồi model tiếp tục được sửa dựa trên kết quả đó, holdout cũng dần mất tính độc lập. Không thể chỉ đổi tên bộ dữ liệu thành holdout để bảo đảm điều này.
Khuyến nghị: giữ decision và holdout là hai vai trò khác nhau; quản lý chúng theo đơn vị độc lập, không chia ngẫu nhiên từng ảnh. Tỷ lệ chia và số đơn vị cần có chưa nên tự chốt trước khi James trả lời OPN-05 và nhóm xác nhận cấu trúc dữ liệu.

3. Phản biện P0: Dựa vào đâu để coi nhãn của người gán là chuẩn?
Đây là câu hỏi sâu hơn cả chuyện validation.
FID-003 quy định Phase 1 chỉ có một người gán nhãn, ghi tên người gán và cho phép tạo phiên bản gold mới nếu cần. Điều này phù hợp với phạm vi một người dùng, nhưng ghi tên người gán không phải là bằng chứng nhãn đã đúng.
Tôi đề nghị bổ sung một quy trình xác lập ground truth tối thiểu.
3.1. Quy tắc nhãn phải có trước khi gán
Với mỗi lớp, cần xác định:
- Định nghĩa vật thể thuộc lớp.
- Trường hợp nào được gán nhãn và trường hợp nào không.
- Ranh giới vật thể khi vẽ box hoặc mask.
- Cách xử lý vật thể bị che khuất, chỉ nhìn thấy một phần hoặc có hình dạng không rõ.
- Cách xử lý nhiều vật thể gần nhau, các vật thể chồng lấn và vật thể gồm nhiều mảnh.
- Cách ghi nhận trường hợp ảnh không đủ thông tin để quyết định.
FID-003 hiện đề xuất đính kèm prompts[0] và description để người gán cùng hiểu một định nghĩa. Đây là khởi đầu tốt, nhưng prompt VLM không nên mặc nhiên được xem là hướng dẫn annotation hoàn chỉnh.
Lý do: prompt được viết để hướng dẫn mô hình tìm vật thể; hướng dẫn gán nhãn phải xác định cả các trường hợp biên và quy tắc xử lý bất đồng.
3.2. Kiểm tra nhãn trước khi đóng băng
Tôi đề nghị có checklist xác nhận cho từng lớp:
Hạng mục	Cần xác nhận
Định nghĩa lớp	Người gán có tài liệu định nghĩa và ví dụ rõ ràng.
Phạm vi vật thể	Các vật thể nhìn thấy trong ảnh được xử lý nhất quán theo quy tắc.
Box	Tọa độ hợp lệ, nằm trong ảnh và tuân thủ quy ước vẽ đã thống nhất.
Mask	Mask hợp lệ, đúng kích thước ảnh, ranh giới tuân thủ quy tắc.
Nhãn âm tính	Ảnh không có lớp đó được phân biệt với ảnh chưa kiểm tra hoặc chưa đủ thông tin.
Tính đầy đủ	Có kiểm tra rằng những vật thể thuộc lớp không bị bỏ sót theo quy trình đã định.
Đơn vị dữ liệu	Mỗi ảnh liên kết được với đúng đơn vị độc lập.
Người gán và phiên bản	Có người gán, thời điểm, hướng dẫn và phiên bản định nghĩa lớp.
Tôi muốn nhấn mạnh mục tính đầy đủ. Kiểm tra mọi box và mask hiện có đều hợp lệ không chứng minh rằng người gán đã đánh dấu hết các vật thể cần có. Một bộ nhãn có thể đúng đối với những vật thể đã gán nhưng vẫn thiếu nhiều vật thể.
3.3. Có cần người thứ hai kiểm tra không?
FID-003 nói rõ chưa làm nhiều người gán hoặc đo đồng thuận trong Phase 1. Tôi không đề nghị tự mở rộng phạm vi thành hệ thống annotation nhiều người.
Nhưng cần phân biệt:
- Không triển khai inter-annotator agreement: có thể chấp nhận ở Phase 1.
- Không có bất kỳ biện pháp kiểm tra chất lượng nào: không nên chấp nhận.
Một giải pháp khả thi trong phạm vi một người dùng là người gán tự rà soát theo checklist, xem lại các trường hợp khó và ghi lại các quyết định về trường hợp biên. Với các lớp quan trọng hoặc nhãn chuyên gia có sẵn, có thể yêu cầu một bước xác nhận bổ sung khi nguồn lực cho phép; đây là đề xuất, không phải yêu cầu đã được chốt.

4. Phản biện P0: “Ít nhất 5 đơn vị độc lập” không phải tiêu chuẩn gold đủ tốt
FID-003 đang tạm dùng quy tắc tối thiểu ≥ 5 đơn vị độc lập có lớp đó, theo quyết định Andy #70, trong lúc chờ James trả lời OPN-05. Nếu ít hơn 5, chỉ báo cáo mô tả.
Tôi đề nghị giữ đây là quy tắc tạm thời về cách báo cáo, không coi là bằng chứng gold đã đủ đại diện hoặc đủ mạnh về thống kê.
Vì sao?
- Năm đơn vị có thể chỉ chứa một vài vật thể dễ nhận diện.
- Năm đơn vị cùng điều kiện chụp không đại diện cho các điều kiện khác.
- Một đơn vị có thể chứa nhiều frame tương tự, khiến số frame lớn nhưng lượng thông tin độc lập nhỏ.
- Một lớp hiếm có thể không xuất hiện trong đủ các đơn vị.
- Một tập gold chỉ gồm ảnh dương tính không đo được false positive trên ảnh âm tính.
Đề xuất cho §3.1
Ngoài số đơn vị độc lập, cần ghi:
- Số đơn vị được xem xét.
- Số đơn vị được chọn vào gold.
- Số đơn vị có lớp mục tiêu.
- Số ảnh có lớp và số ảnh không có lớp.
- Số vật thể gold.
- Những điều kiện dữ liệu được đại diện và những điều kiện chưa có.
Không nên đặt thêm một số lượng tối thiểu mới nếu chưa có căn cứ. Nhưng GOLD_READY phải phản ánh việc quy trình đã được thực hiện và các hạn chế đã được ghi nhận, chứ không chỉ là một phép đếm.

5. Phản biện riêng cho nhánh mô phỏng Hydro: Nhãn chuyên gia có sẵn có thật sự là ground truth?
FID-003 §3.4 đề xuất dùng nhãn chuyên gia từ G-cân/G-579, chuyển đổi box xoay thành box thẳng, lấy mask từ cable_*_seg.json và nối box với mask theo ảnh, anomaly_id và lớp.
Đây là lợi thế lớn vì không cần tạo toàn bộ nhãn từ đầu. Nhưng cần tránh một suy luận chưa được chứng minh:
Nhãn được gọi là “expert labels” chưa tự động chứng minh rằng mọi nhãn đều chính xác, đầy đủ và phù hợp với định nghĩa lớp mà LVL đang đánh giá.

Cần phân biệt ba điều:
1. Nguồn gốc: nhãn được cung cấp bởi bộ dữ liệu hoặc chuyên gia.
2. Tính toàn vẹn: nhãn không bị thay đổi ngoài ý muốn trong quá trình nhập.
3. Tính hợp lệ cho nhiệm vụ LVL: nhãn phù hợp với định nghĩa lớp, hình học và tiêu chí đánh giá hiện tại.
Hash giúp kiểm tra điều thứ hai. Nó không tự chứng minh điều thứ ba.
5.1. Các rủi ro trong chuyển đổi dữ liệu Hydro
Điểm cần phản biện	Rủi ro	Kiểm tra nên có
Box xoay → box thẳng	Có thể thay đổi diện tích và độ bao phủ của vật thể.	Kiểm tra tọa độ trước/sau chuyển đổi, ảnh minh họa và các trường hợp góc đặc biệt.
Mask từ tệp segmentation	Mask có thể sai kích thước, thiếu hoặc không ánh xạ đúng ảnh.	Xác nhận định danh ảnh, kích thước và giá trị mask.
Nối box ↔ mask	Có thể nối sai nếu anomaly_id không duy nhất trong phạm vi giả định.	Kiểm tra tính duy nhất và tính đầy đủ của khóa ghép.
Nhãn chuyên gia ↔ class definition của LVL	Khái niệm lớp có thể khác giữa dataset gốc và dự án LVL.	Có bảng ánh xạ nhãn và xác nhận định nghĩa lớp trước khi chấm.
Chọn G-cân/G-579	Có thể vô tình trộn nguồn validation và test của bộ dữ liệu gốc.	Ghi rõ nguồn gốc và vai trò từng tập, không chỉ ghi tổng số frame.
T6 hiện yêu cầu dựng lại G-579 với 579 frame và 441 box. Đây là một phép kiểm tra số lượng hữu ích, nhưng đếm đúng 579 frame và 441 box không chứng minh nội dung gold đúng. Cần có kiểm tra ánh xạ, hình học và một bước xem xét mẫu thực tế.
5.2. Vấn đề quan trọng: Box suy ra từ mask không phải một nguồn xác nhận độc lập
Q3 đề xuất có mask gold để chấm mask SAM 3, rồi suy box từ mask.
Điều này có thể hợp lý nếu mục tiêu là lấy box làm hình bao ngoài nhất quán với mask. Tuy nhiên:
- Nếu box gold ban đầu và mask gold được tạo từ cùng một nhãn nguồn, chúng không độc lập hoàn toàn.
- Nếu box gold được suy ra trực tiếp từ mask gold, việc so box dự đoán với box đó chỉ đo mức độ phù hợp với hình bao của mask.
- Nếu box gốc là box xoay hoặc có quy ước annotation khác, box suy từ mask có thể không tương đương với box gốc.
Vì vậy, FID-003 nên ghi rõ box nào là nhãn gốc, box nào là box được chuyển đổi, box nào được suy ra từ mask. Không nên gộp chúng thành một trường box chung mà mất nguồn gốc.

6. Phản biện T1–T6: Các test hiện tại chứng minh điều gì và chưa chứng minh điều gì?
Test	Có thể chứng minh	Chưa chứng minh
T1 — Chia theo đơn vị	Không có đơn vị xuất hiện ở cả gold và phần ngoài gold; cùng seed tạo cùng danh sách.	Gold đại diện tốt cho dữ liệu thực tế.
T2 — Kiểm nhập	Validator phát hiện đúng các loại lỗi được dựng sẵn.	Người gán đã gán đầy đủ và chính xác mọi vật thể.
T3 — Đóng băng	Thay đổi nội dung nhãn dẫn đến hash/phiên bản thay đổi.	Nhãn trước khi đóng băng là đúng.
T4 — GOLD_READY	Chỉ chuyển trạng thái qua hàm có bằng chứng hợp lệ.	Bằng chứng gold đủ chất lượng nếu điều kiện chuyển trạng thái chỉ kiểm tra sự tồn tại của manifest.
T5 — Chống rò	Phát hiện ảnh trùng nội dung chính xác giữa các tập trong ca kiểm thử.	Phát hiện được mọi bản gần trùng, biến đổi ảnh hoặc rò rỉ do các frame tương quan.
T6 — Hydro	Dữ liệu nhập có số lượng và ánh xạ theo các điều kiện kiểm tra.	Nhãn chuyên gia hoàn toàn đúng hoặc phù hợp với mọi tiêu chí đánh giá LVL.
Hai điểm cần sửa cụ thể
T5 — Hash ảnh chỉ phát hiện trùng nội dung chính xác
Nếu ảnh gold bị đổi tên nhưng nội dung byte không đổi, hash nội dung có thể phát hiện. Nhưng nếu ảnh bị resize, nén lại hoặc chuyển đổi định dạng, hash thông thường có thể khác dù hai ảnh có cùng nội dung hình ảnh.
Đề xuất:
- Giữ exact content hash để phát hiện trùng chính xác.
- Dùng đơn vị độc lập và lineage để ngăn rò rỉ giữa các frame liên quan.
- Nếu có nhu cầu phát hiện ảnh gần trùng, bổ sung phương pháp kiểm tra riêng và ghi rõ giới hạn; không nên tuyên bố exact hash xử lý được mọi trường hợp.
T4 — GOLD_READY không nên chỉ dựa vào việc có gold_manifest.json
Manifest chỉ là bằng chứng mô tả dữ liệu. FID-002 cần có điều kiện chuyển trạng thái tương ứng với kết quả xác nhận của FID-003, chẳng hạn:
- Cấu trúc dữ liệu hợp lệ.
- Hash và phiên bản đã tạo thành công.
- Định nghĩa lớp và vai trò gold đã được ghi.
- Kiểm tra chất lượng theo checklist hoàn tất.
- Các hạn chế về số đơn vị hoặc phạm vi dữ liệu được ghi nhận.
- Không có lỗi ngăn cản sử dụng gold theo vai trò đã khai báo.
Không cần biến GOLD_READY thành một chứng nhận rằng nhãn chắc chắn hoàn hảo. Nên định nghĩa đây là trạng thái đã hoàn thành quy trình kiểm tra và đủ điều kiện sử dụng theo phạm vi đã khai báo.

7. Tôi đề nghị sửa định nghĩa GOLD_READY
Đây là chỉnh sửa quan trọng nhất về mặt thiết kế giữa FID-003 và FID-002.
Định nghĩa hiện tại có nguy cơ khiến GOLD_READY trở thành trạng thái “đã có nhãn và hash”. Tôi đề nghị thay bằng định nghĩa có điều kiện rõ ràng hơn.
---
GOLD_READY — Điều kiện xác nhận gold set

Một lớp chỉ được xác nhận GOLD_READY khi quy trình tạo và kiểm tra gold set đã hoàn tất theo phạm vi sử dụng được khai báo.

Điều kiện tối thiểu:

Gold được liên kết với đúng project_id, class_id và phiên bản định nghĩa lớp.

Danh sách ảnh, đơn vị độc lập và annotation được xác định rõ; không có lỗi cấu trúc chưa được xử lý.

Các kiểm tra hình học, nhãn, tính đầy đủ và ánh xạ dữ liệu theo quy tắc annotation đã được thực hiện.

Vai trò của gold được khai báo rõ ràng, bao gồm decision hoặc holdout nếu áp dụng.

dataset_manifest_hash, annotation_hash và phiên bản gold đã được ghi nhận.

Người thực hiện và kết quả kiểm tra được lưu trong hồ sơ gold.

Các hạn chế về số đơn vị độc lập, độ bao phủ dữ liệu và những trường hợp chưa được xác nhận được ghi nhận.

GOLD_READY xác nhận rằng quy trình tạo và kiểm tra đã hoàn tất theo phạm vi khai báo; không phải là bảo đảm tuyệt đối rằng mọi annotation đều không có sai sót, hoặc rằng gold set đại diện đầy đủ cho mọi dữ liệu tương lai.

Việc chuyển trạng thái phải thực hiện qua hàm quản lý trạng thái của FID-002 và tham chiếu đến bằng chứng của phiên bản gold cụ thể.
Những quyết định Andy cần chốt trước khi FID-003 được duyệt
Tôi không đề nghị chốt mọi thông số ngay. Chỉ nên chốt những điều ảnh hưởng đến tính đúng đắn của hệ thống.
Chọn phương án để tiếp tục phản biện hoặc chuẩn bị bản sửa FID-003. Các lựa chọn chưa tự động thay đổi trạng thái tài liệu.
1. Vai trò gold

Tách decision và holdout theo đơn vị độc lập (khuyến nghị)

Dùng một gold chung, chấp nhận đây là tập validation phục vụ quyết định


2. Điều kiện GOLD_READY

Bắt buộc checklist chất lượng và manifest hợp lệ (khuyến nghị)

Chỉ kiểm cấu trúc, hash và số đơn vị tối thiểu


3. Cỡ gold

Giữ ≥5 đơn vị/lớp như luật tạm thời, chờ James quyết OPN-05

Chưa cho GOLD_READY đến khi James chốt cỡ gold


4. Gold mô phỏng Hydro

Xác minh nguồn nhãn, ánh xạ và mẫu thực tế trước khi dùng (khuyến nghị)

Chỉ cần đạt kiểm tra số lượng và ánh xạ tự động


5. Quan hệ mask và box

Mask là nhãn chính; ghi rõ box suy ra từ mask (khuyến nghị nếu đánh giá mask là chính)

Giữ box và mask gold độc lập nếu nguồn nhãn hỗ trợ


Tiếp tục với các lựa chọn này
9. Kết luận phản biện
Tôi đánh giá FID-003 v0.1 đã có nền tảng tốt về quản lý dữ liệu và tính toàn vẹn, nhưng chưa đủ để chứng minh gold set là một chuẩn đánh giá đáng tin cậy.
Ba chỉnh sửa quan trọng nhất:
1. Xác định rõ gold là chuẩn nhãn, còn validation/decision/holdout là vai trò sử dụng tập dữ liệu. Không đánh đồng việc có gold với việc có một tập đánh giá độc lập.
2. Bổ sung quy trình kiểm tra chất lượng annotation trước khi đóng băng. Hash chỉ chứng minh tính toàn vẹn, không chứng minh nhãn đúng.
3. Định nghĩa GOLD_READY dựa trên quy trình và bằng chứng hoàn tất. Không chỉ dựa vào số nhãn, số đơn vị hoặc sự tồn tại của manifest.
Câu hỏi “Dựa vào đâu trong gold set này làm chuẩn?” nên được trả lời bằng một chuỗi bằng chứng: định nghĩa lớp rõ ràng → quy tắc annotation → nhãn được kiểm tra → dữ liệu và nguồn gốc được xác nhận → đóng băng phiên bản → kiểm soát vai trò sử dụng → đánh giá có thể tái lập.