làm sao chia dataset cho khách hàng mới khi chưa biết dữ liệu của họ trông như thế nào, có những lớp nào, số lượng mỗi lớp ra sao và các ảnh có quan hệ với nhau thế nào?
Tôi cho rằng đây không chỉ là câu hỏi về tỷ lệ 70/15/15. Nó là câu hỏi về thời điểm chia dữ liệu, căn cứ chia, và cách tránh để quyết định kỹ thuật hôm nay làm sai lệch đánh giá mô hình ngày mai.
Theo ghi chú phiên LVL ngày 11/10/2026, PA-013 đang chờ Andy quyết định ba điểm: Q1 tỷ lệ 70/15/15, Q2 chia Hydro mới theo hướng cân bằng lớp, Q3 bỏ G-cân. Đồng thời, FID-003 đang ở trạng thái DRAFT, còn FID-009 cũng DRAFT. Vì vậy, tôi sẽ không coi các lựa chọn này là quyết định đã được duyệt.
1. Tự vấn: khi chưa có dataset khách hàng, ta thực sự biết gì?
Chưa biết phân bố lớp
Có thể khách hàng cung cấp hàng nghìn ảnh nhưng một lớp quan trọng chỉ xuất hiện vài chục lần. Chia ngẫu nhiên theo ảnh không bảo đảm các tập có đủ mẫu đại diện cho lớp đó.



Chưa biết đơn vị độc lập
Nhiều ảnh có thể đến từ cùng một vật thể, cùng một đoạn dây/cáp, cùng một phiên chụp hoặc cùng một video. Nếu những ảnh liên quan bị phân tán giữa train và validation, kết quả có thể tốt giả tạo.



Chưa biết ảnh có nhãn hay chưa
Ảnh thô, ảnh có nhãn chuyên gia và ảnh được mô hình tự gán nhãn có vai trò khác nhau. Không thể áp dụng cùng một quy trình chia mà không biết nguồn gốc và trạng thái nhãn.



Chưa biết mục tiêu đánh giá cuối cùng
Ta muốn đo khả năng hoạt động trên ảnh mới cùng điều kiện, trên vật thể chưa từng thấy, hay trên một nguồn thu thập khác? Mỗi mục tiêu có thể đòi hỏi cách chia theo đơn vị khác nhau.



Kết luận đầu tiên: chưa biết dataset khách hàng thì chưa có đủ căn cứ để chốt cách chia cụ thể cho dataset đó. Nhưng ta vẫn có thể thiết kế trước một quy trình tiếp nhận, khảo sát và chia dữ liệu, rồi chỉ thực hiện phép chia cuối cùng sau khi biết cấu trúc dữ liệu.
2. Câu hỏi phản biện số 1: 70/15/15 là quyết định gì?
Tôi sẽ không hỏi trước tiên “70/15/15 có phải tỷ lệ tốt nhất không?”. Tôi sẽ hỏi:
70/15/15 đang áp dụng cho tập Hydro mô phỏng, hay đang được định nghĩa thành quy tắc chung cho mọi dự án khách hàng?
Hai việc này phải tách biệt.
- Hydro mô phỏng: dữ liệu đã tồn tại, có thể khảo sát số lượng ảnh, nhãn và đơn vị độc lập để xây dựng phép chia cụ thể.
- Dự án khách hàng mới: dữ liệu và cấu trúc chưa biết. Tỷ lệ 70/15/15, nếu được duyệt cho Hydro, không tự động trở thành quy tắc tối ưu cho khách hàng.
- Quy trình LVL: có thể quy định trước cách khảo sát, cách xác định đơn vị độc lập và nguyên tắc chống rò rỉ dữ liệu, nhưng chưa nhất thiết khóa tỷ lệ cho mọi dự án.
Ví dụ, nếu có 1.000 ảnh nhưng 800 ảnh được chụp liên tiếp từ cùng một đối tượng, chia 700 ảnh train, 150 validation và 150 test ngẫu nhiên có thể tạo ra ba tập không thực sự độc lập. Con số 70/15/15 vẫn đúng về số lượng, nhưng không bảo đảm phép đánh giá đúng.
3. Câu hỏi phản biện số 2: cân bằng lớp là cân bằng cái gì?
PA-013 Q2 đề cập việc chia Hydro mới theo hướng cân lớp. Tôi muốn anh phân biệt ba khái niệm:
Khái niệm	Ý nghĩa	Nguy cơ nếu hiểu sai
Cân bằng khi chia	Phân bố lớp giữa các tập tương đối phù hợp với mục tiêu đánh giá	Có thể phá vỡ tính độc lập nếu chia từng ảnh thay vì nhóm
Cân bằng dữ liệu train	Tăng khả năng học các lớp hiếm bằng phương pháp phù hợp	Không được sao chép mẫu liên quan sang validation/test
Cân bằng validation/test	Làm cho phép đo có đủ mẫu để đánh giá các lớp quan trọng	Có thể không phản ánh phân bố thực tế của khách hàng nếu cố cân bằng quá mức
Tôi đề xuất nguyên tắc sau:
Ưu tiên chia theo đơn vị độc lập trước; sau đó mới cân nhắc phân bố lớp trong các ràng buộc đó. Không hy sinh tính độc lập để đạt tỷ lệ lớp đẹp.
Nếu một lớp chỉ xuất hiện trong một vài đơn vị độc lập, thuật toán không thể tạo ra một phép chia vừa độc lập vừa đại diện tốt chỉ bằng cách điều chỉnh tỷ lệ. Khi đó phải ghi rõ giới hạn, cân nhắc thu thập thêm dữ liệu hoặc thay đổi mục tiêu đánh giá.
4. Câu hỏi phản biện số 3: trước khi chia, ai xác nhận dataset có cấu trúc gì?
Tôi đề xuất quy trình tiếp nhận dataset khách hàng mới theo các bước sau. Đây là đề xuất thiết kế, chưa phải yêu cầu đã được duyệt trong FID.

Bước 1 — Tiếp nhận và kiểm kê
Ghi số ảnh, định dạng, kích thước, nguồn dữ liệu, metadata, nhãn hiện có, tệp trùng lặp và các thông tin nguồn gốc có thể sử dụng. Chưa chia train/validation/test ở bước này.



Bước 2 — Xác định nhóm liên quan
Tìm hiểu ảnh có thuộc cùng đối tượng, phiên chụp, video, lô sản xuất hoặc nguồn thu thập không. Xác định independent_unit dựa trên cấu trúc thực tế, không tự mặc định mỗi ảnh là một đơn vị độc lập.



Bước 3 — Khảo sát lớp và nhãn
Xác định lớp mục tiêu, số đơn vị có từng lớp, ảnh âm tính, nhãn chưa xác nhận và chất lượng annotation. Nếu chưa có nhãn, cần khảo sát hoặc gán nhãn mẫu trước khi biết chính xác phân bố lớp.



Bước 4 — Lập phương án chia
Chọn tỷ lệ phù hợp với mục tiêu và số đơn vị độc lập. Nếu cần phân bố lớp tương đối cân bằng, thực hiện trong phạm vi các nhóm độc lập và ghi nhận các lớp không đủ mẫu.



Bước 5 — Đóng băng manifest
Lưu danh sách ảnh, nhóm độc lập, vai trò split, seed, quy tắc chia, hash và phiên bản cấu hình. Sau khi đóng băng, không tự ý thay đổi split chỉ vì kết quả model không đẹp.



Nếu dataset ban đầu hoàn toàn chưa có nhãn, có thể thực hiện kiểm kê và xác định nhóm trước; phân tích phân bố lớp sẽ phải cập nhật sau khi có nhãn khảo sát. Không nên giả vờ rằng ta đã cân bằng được các lớp khi chưa biết ảnh nào thực sự chứa lớp nào.
5. Câu hỏi phản biện số 4: gold set có nằm trong phép chia 70/15/15 không?
Đây là câu hỏi cần làm rõ cùng FID-003, FID-005 và FID-009.
Tôi không khuyến nghị mặc định lấy một tập dữ liệu rồi chia ngẫu nhiên 70/15/15, sau đó tiếp tục trích gold từ các phần đó mà không quy định quan hệ giữa chúng.
Trước hết cần phân biệt mục đích:
- Train: dữ liệu được phép dùng để huấn luyện model.
- Validation/dev: dữ liệu dùng để phát triển, lựa chọn cấu hình hoặc điều chỉnh phương pháp.
- Gold dùng ra quyết định: dữ liệu có nhãn tham chiếu để đánh giá và hỗ trợ quyết định vận hành.
- Holdout độc lập: dữ liệu dành cho xác nhận cuối cùng, cần giữ độc lập với quá trình lựa chọn model/cấu hình.
Tên gọi có thể được dự án quy định khác nhau, nhưng vai trò phải rõ ràng. Theo định hướng FID-003/FID-005 đang bàn, nếu kết quả trên gold được dùng để thay đổi prompt, threshold hoặc lựa chọn model, thì không thể coi chính tập đó là kiểm tra cuối cùng hoàn toàn độc lập.
Ngoài ra, không chia các ảnh cùng một independent_unit sang nhiều vai trò khác nhau. Nếu gold chứa một phần ảnh của một nhóm, các ảnh liên quan thuộc train hoặc holdout cũng cần được kiểm soát theo chính sách chống rò rỉ đã chốt.
6. Vậy tôi khuyên Andy quyết định PA-013 thế nào?
Tôi sẽ không duyệt PA-013 theo kiểu “chọn 70/15/15 rồi áp dụng cho mọi dataset”. Tôi đề xuất tách quyết định thành hai tầng:
Tầng A — Quy tắc chung của LVL
1. Khảo sát dataset trước khi chia.
2. Xác định và lưu independent_unit.
3. Chia theo nhóm độc lập, không chia ngẫu nhiên từng ảnh nếu có quan hệ giữa ảnh.
4. Chỉ cân bằng lớp trong phạm vi dữ liệu và mục tiêu đánh giá cho phép.
5. Lưu split manifest, seed, hash, số lượng theo lớp và giới hạn của tập đánh giá.
6. Gold và holdout phải tuân theo chính sách vai trò dữ liệu được phê duyệt.
Tầng B — Cấu hình riêng cho Hydro mô phỏng
- Xác minh cấu trúc và số lượng thực tế của Hydro.
- Sau đó mới quyết định 70/15/15 có khả thi không.
- Quyết định Q2 về cân bằng lớp phải dựa trên số lớp và số đơn vị độc lập thực tế.
- Quyết định Q3 bỏ G-cân phải có lý do và xác nhận rằng các mục tiêu mà G-cân đang phục vụ không còn cần thiết; chỉ từ ghi chú phiên hiện tại, tôi chưa có đủ căn cứ để kết luận nên bỏ hay giữ G-cân.
7. Andy, hãy tự trả lời 4 câu trước khi duyệt PA-013
1. Tỷ lệ 70/15/15 anh muốn chốt cho phạm vi nào?

Chỉ cho Hydro mô phỏng trong EXP-001

Quy tắc mặc định cho mọi dự án LVL

Hydro dùng tỷ lệ cụ thể; LVL có quy trình khảo sát chung



2. Dataset khách hàng có metadata để xác định các ảnh liên quan không?

Đã biết đơn vị độc lập từ mã vật thể/phiên chụp/nguồn

Có metadata một phần, cần khảo sát thêm

Chưa biết; chỉ có thể bắt đầu từ tệp ảnh



3. Dataset mới có nhãn để xác định phân bố lớp chưa?

Chưa có nhãn

Có nhãn một phần hoặc nhãn cần xác minh

Đã có nhãn chuyên gia được kiểm tra



4. Anh muốn PA-013 quy định mức nào?

Chỉ quy định nguyên tắc chung; mỗi dự án cấu hình sau khảo sát

Có tỷ lệ mặc định, nhưng cho phép ngoại lệ có lý do

Bắt buộc 70/15/15 cho mọi dự án


Phân tích câu trả lời và đề xuất PA-013
Quan điểm của tôi ở thời điểm này: có thể chuẩn bị quy trình chia dataset ngay cả khi chưa có dữ liệu khách hàng, nhưng chưa thể khẳng định tỷ lệ hoặc cách cân bằng nào là tối ưu cho dataset chưa được khảo sát. Đối với PA-013, nên ưu tiên chốt nguyên tắc chia theo đơn vị độc lập và chống rò rỉ, còn tỷ lệ 70/15/15 và việc cân bằng lớp cần được đánh giá riêng trên Hydro trước khi áp dụng cho phép thử EXP-001.