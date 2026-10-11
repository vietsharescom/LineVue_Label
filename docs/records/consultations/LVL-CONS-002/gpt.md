Đánh giá chuyên môn LVL-FID-001 — VLM Zero-shot Box Benchmark
Tôi đã đọc toàn bộ nội dung LVL-FID-001 v1.0, bao gồm phạm vi, kiến trúc module, phương pháp đánh giá, 6 tiêu chí kiểm thử T1–T6 và các quyết định đã ghi nhận của Andy. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Kết luận sơ bộ: FID-001 có nền tảng thiết kế tốt, nhưng tôi chưa khuyến nghị giữ nguyên toàn bộ thiết kế để triển khai mà không rà soát. Tài liệu đã có cấu trúc tương đối rõ, tuy nhiên tồn tại một số rủi ro phương pháp đánh giá có thể làm sai lệch kết luận về chất lượng model. Quan trọng hơn, cần phân biệt lỗi phải sửa trong code với các quyết định đã được Andy duyệt, tránh mở lại những vấn đề không cần thiết.
Tôi sẽ đánh giá theo đúng SRS và kiến trúc LVL bạn đã cung cấp, không thay đổi yêu cầu gốc một cách âm thầm.
1. Đánh giá tổng thể
LVL-FID-001 v1.0
Cần rà soát kỹ thuật

Phạm vi & truy vết
Tốt
Có liên kết với SRS, slide và quyết định của Andy.


Thiết kế module
Tốt
Có ranh giới project, VLM, dữ liệu và evaluate.


Phương pháp đánh giá
Cần sửa
Có nguy cơ lạc quan do chọn ngưỡng trên gold set.


Khả năng triển khai
Chưa xác minh
Cần kiểm tra điều kiện thực tế và các trường hợp biên.




Đây là đánh giá định tính về thiết kế tài liệu, không phải kết quả chạy code hoặc benchmark độc lập. Tôi chưa có kết quả thực thi để xác nhận các tiêu chí T1–T6 đã đạt.
2. Những điểm nên giữ nguyên
2.1. Tách lõi LVL khỏi dữ liệu đặc thù Hydro
Đây là quyết định thiết kế đúng hướng. FID định nghĩa project.yaml cho từng dự án và không cố định số lớp, tên lớp hay cấu trúc taxonomy. Hydro chỉ là bộ dữ liệu thử nghiệm. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Tôi đề nghị giữ:
- Lõi dùng chung trong src/lvl/.
- Adapter chuyển đổi CableInspect-AD dành riêng cho Hydro.
- Adapter VLM và adapter đọc dự đoán đã lưu.
- Kiểm thử cấu hình dự án có một lớp và ba lớp với tên tùy ý.
- Không sao chép code hoặc trọng số của Auto_Label sang LVL.
Đặc biệt, T6 là tiêu chí quan trọng để phát hiện việc code vô tình phụ thuộc vào bảy lớp của Hydro.
2.2. Phân biệt zero-shot và model đã huấn luyện
FID-001 đã xác định RF-DETR và YOLO là các mốc tham chiếu đã được train, không phải đối thủ cùng điều kiện với VLM zero-shot. Cách diễn giải này đúng về phương pháp nghiên cứu. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Nên giữ ba nhóm kết quả riêng:
1. VLM zero-shot có nhãn lớp.
2. Kết quả gộp của các model chỉ có dự đoán không gắn lớp.
3. Model đã train, làm mốc tham chiếu.
Không nên tạo một bảng xếp hạng duy nhất rồi kết luận model có F1 cao nhất là lựa chọn tốt nhất cho cold start.
2.3. Không tự động quyết định “Good enough?”
FID ghi rõ công cụ chỉ báo số theo từng lớp; ngưỡng YES/NO do Andy hoặc James quyết định. Đây là ranh giới trách nhiệm hợp lý giữa công cụ đo và quyết định nghiệp vụ.
2.4. Có tiêu chí kiểm thử trước khi code
T1–T6 bao gồm hiệu chuẩn dự đoán cũ, kiểm đếm dataset, kiểm thang tọa độ, unit test, bảo vệ gold set và kiểm tra tính tổng quát. Đây là nền tảng tốt để biến FID thành một đặc tả có thể nghiệm thu, thay vì chỉ là tài liệu mô tả ý tưởng.
3. Các lỗi và rủi ro cần ưu tiên sửa
Đây là phần quan trọng nhất của đánh giá. Tôi chia thành lỗi ảnh hưởng đến tính đúng đắn của phép đo, mâu thuẫn trong đặc tả và cải tiến kỹ thuật.
P0 · Bắt buộc rà soát

Vấn đề 1 — Chọn ngưỡng F1 tốt nhất ngay trên gold set
FID §3.4 quy định quét ngưỡng confidence từ 0,05 đến 0,95, rồi báo F1 chính tại ngưỡng tốt nhất trên gold set. Đây là điểm yếu lớn nhất trong phương pháp đánh giá. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Khi thử nhiều ngưỡng trên cùng tập dữ liệu, giá trị F1 cao nhất có xu hướng lạc quan hơn chất lượng thực tế. Nếu dùng chính giá trị này để so sánh các model hoặc quyết định cold start có đạt hay không, kết luận có thể thiếu tin cậy.
Cách sửa đề xuất:
- Chọn trước một ngưỡng confidence chung có cơ sở, nếu các model có confidence score đủ ý nghĩa để so sánh.
- Báo F1 tại ngưỡng đã cố định là kết quả chính; báo thêm đường precision–recall và kết quả quét ngưỡng như phân tích phụ.
- Nếu cần chọn ngưỡng riêng cho từng model, dùng tập phát triển độc lập, không dùng tập đánh giá cuối cùng để chọn.
- Ghi rõ việc lựa chọn ngưỡng và số lần thử.
Điểm quan trọng: SRS yêu cầu gold set không dùng để train; tối ưu ngưỡng không nhất thiết là train theo nghĩa thông thường, nhưng vẫn là một hình thức lựa chọn mô hình dựa trên dữ liệu đánh giá. Cần xử lý vấn đề này mà không vi phạm quy tắc gold set của dự án.

P0 · Mâu thuẫn đặc tả
Vấn đề 2 — T5 cấm đọc test Hydro nhưng Q7 cho phép dùng test
Trong FID §4, T5 ghi không đọc tập test Hydro. Tuy nhiên, §6 Q7 ghi Andy đã cho phép sử dụng tập test, chỉ đọc và chỉ để chấm. Hai quy định hiện không thống nhất. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Cách sửa đề xuất: Chỉnh T5 để phản ánh đúng quyết định mới nhất của Andy:
- Cho phép đọc test để đánh giá, theo đúng phạm vi được duyệt.
- Cấm dùng test để train, chọn prompt, hiệu chuẩn tọa độ hoặc lựa chọn ngưỡng.
- Ghi lại tập nào được dùng cho mục đích nào trong cấu hình dự án và hồ sơ phép đo.
Cũng cần phân biệt rõ frames_val579.txt với tập G-cân 442 khung lấy từ val và test. FID hiện chưa giải thích đủ quan hệ giữa hai tập và tập nào là tập đánh giá chính.
Tôi xem đây là điểm phải sửa trước khi chấp nhận kết quả benchmark là đáng tin cậy.

P0 · Tính hợp lệ thống kê
Vấn đề 3 — Bootstrap theo đơn vị độc lập nhưng quy tắc kết luận dựa vào số box
FID dùng bootstrap 2.000 lần theo đơn vị độc lập của dự án, nhưng R2 chỉ nói không kết luận cho lớp có dưới 20 box. Ví dụ bent strand có 10 box nhưng chỉ một đơn vị độc lập. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Một lớp có nhiều box từ cùng một lỗi vật lý không tương đương với nhiều lỗi vật lý độc lập. Vì vậy, chỉ đếm số box là chưa đủ để quyết định kết quả có thể suy rộng đến đâu.
Cách sửa đề xuất:
- Báo đồng thời số box, số ảnh có đối tượng và số đơn vị độc lập.
- Khi số đơn vị độc lập quá thấp, chỉ báo kết quả mô tả; không diễn giải khoảng tin cậy như bằng chứng mạnh về hiệu năng tổng quát.
- Xác định quy tắc tối thiểu dựa trên số đơn vị độc lập, thay vì chỉ dựa vào số box.
Không nên tự đặt một ngưỡng thống kê mới mà chưa xác định mục tiêu suy luận và cấu trúc dữ liệu thực tế.

P1 · Cần làm rõ
Vấn đề 4 — Phương pháp Hungarian và IoU cần đặc tả chặt hơn
FID quy định ghép dự đoán với nhãn thật bằng Hungarian, IoU ≥ 0,3 là TP, và báo thêm ở 0,5 và 0,7. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Cần bổ sung quy tắc xử lý cạnh có IoU dưới ngưỡng trong ma trận ghép, dự đoán trùng, ảnh không có đối tượng và các trường hợp nhiều box dự đoán cùng một box thật.
Cách sửa đề xuất: Đặc tả rõ thuật toán ghép một-một, cách loại các cặp không đạt IoU, cách đếm TP/FP/FN và xây dựng unit test cho những tình huống có thể cho kết quả khác nhau tùy cách triển khai.
Đây là phần cần làm rõ để kết quả của evaluate/score.py không phụ thuộc vào cách người lập trình tự diễn giải.

P1 · Cần làm rõ
Vấn đề 5 — Thang tọa độ T3 có tiêu chí đạt quá yếu
T3 yêu cầu tìm được ít nhất một cách diễn giải tọa độ đạt IoU trung vị ≥ 0,3 trên 20 khung dev. LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md

Điều này có thể phát hiện một số lỗi tọa độ nghiêm trọng, nhưng chưa đủ chứng minh parser xử lý đúng mọi đầu ra của model.
Cách sửa đề xuất:
- Kiểm tra tọa độ âm, vượt biên ảnh, box rỗng và box có chiều rộng hoặc chiều cao không hợp lệ.
- Kiểm thử chuyển đổi giữa tọa độ chuẩn hóa và pixel bằng các ví dụ có đáp án xác định.
- Lưu cách diễn giải tọa độ đã chọn theo từng model, không tự suy đoán lại trong từng lần chạy.
- Báo cả tỷ lệ đầu ra parse được và tỷ lệ box hợp lệ.
Ngưỡng IoU 0,3 có thể giữ như một điều kiện sàng lọc ban đầu; không nên xem nó là bằng chứng duy nhất về độ chính xác tọa độ.


4. Những điểm kỹ thuật cần bổ sung để code ổn định
Hạng mục	Đánh giá	Khuyến nghị
project.yaml	Hướng thiết kế tốt	Kiểm tra thêm lớp trùng tên, prompt rỗng, đường dẫn không tồn tại và đơn vị độc lập bị thiếu.
Adapter Qwen	Có cấu hình cơ bản	Ghi rõ model ID, revision, tokenizer, thư viện, precision và phương thức lượng tử hóa thực tế.
Adapter dự đoán lưu sẵn	Hữu ích để tiết kiệm API	Kiểm tra nguồn, tập ảnh, phiên bản model, ánh xạ lớp và tính đầy đủ của dự đoán.
Bộ chuyển box xoay	Đã xác định phạm vi	Kiểm thử box 0°, 90°, 45°, cắt theo biên và bảo toàn hệ tọa độ.
Benchmark hiệu năng	Có thời gian, median, p90 và VRAM	Tách thời gian tải model, khởi động, suy luận và xử lý từng lớp; ghi rõ số lần chạy và cách tính.
Bảo vệ dữ liệu	Có T5 và hook L3	Kiểm thử đường truy cập dữ liệu, không chỉ kiểm tra bằng quy ước hoặc tên tệp.
License	Đã nhận diện rủi ro	Kiểm tra license chính thức của từng checkpoint và các thành phần phụ thuộc trước khi phân phối hoặc dùng cho khách.
Các đề xuất này là phần hoàn thiện thiết kế, không có nghĩa mọi hạng mục đều là yêu cầu gốc từ James.
Một điểm cần đặc biệt lưu ý về phép đo gộp
FID dùng NMS 0,5 khi gộp dự đoán từ nhiều lớp. Đây là cách có thể dùng để duy trì khả năng so sánh với kết quả cũ, nhưng phải xác minh rằng quy tắc đó đúng với phương pháp đã tạo ra các số liệu Auto_Label được dùng trong T1.
Nếu hai hệ thống dùng cách xử lý NMS, ánh xạ lớp hoặc cách đếm TP/FP/FN khác nhau, chênh lệch F1 có thể đến từ phương pháp chấm chứ không phải từ model. Vì thế, T1 phải là kiểm thử tái lập chính xác quy trình chấm cũ, không chỉ là kiểm tra số liệu gần nhau.
5. Đối chiếu với SRS và kiến trúc tổng thể
Yêu cầu	Mức độ đáp ứng của FID-001
SRS-CS-001 — Khai báo lớp	Có cấu trúc project.yaml; ý nghĩa type, anchors, prompts vẫn cần xác nhận theo OPN-09.
SRS-CS-002/003 — Gold set do người gán, không train	Có thiết kế gold chỉ dùng để chấm; cần giải quyết ranh giới giữa chấm, chọn ngưỡng và chọn model.
SRS-CS-004 — Gold chấm mọi model	Có định hướng đánh giá từng lớp và gộp, nhưng phải làm rõ phạm vi của các model không có nhãn lớp.
SRS-CS-005 — VLM tìm box hoặc điểm	Có adapter trả box hoặc point.
SRS-CS-006 — Qwen tại chỗ, GPT chỉ khi dữ liệu công khai	Phù hợp với phạm vi FID; không gọi API GPT trong FID-001.
SRS-P1-002 — Đánh giá Qwen tại chỗ	Có các model Qwen và benchmark dự kiến.
SRS-P1-003 — Đo hiệu năng	Có metric thời gian và VRAM, cần xác minh cách đo thực tế.
SRS-P1-004 — So độ chính xác box	Có phương pháp IoU và các mốc tham chiếu, cần làm rõ tính so sánh giữa các model.
Các yêu cầu trên được truy xuất từ SRS v0.3; bản SRS hiện vẫn là DRAFT, vì vậy kết quả đối chiếu không đồng nghĩa SRS hoặc FID đã được nghiệm thu. SRS.md
SRS.md

Một giới hạn về phạm vi: FID-001 chỉ xử lý VLM tìm vật và đo box/point. Nó không thay thế FID cho SAM 3, mask, OBB, CVAT hay vòng huấn luyện Stage 2. Phân chia như vậy là hợp lý.
6. Kế hoạch chỉnh sửa đề xuất
Tôi khuyến nghị không viết lại toàn bộ FID. Nên giữ cấu trúc hiện tại và phát hành bản sửa đổi có kiểm soát.
1

Sửa mâu thuẫn và định nghĩa phép đo
Thống nhất T5 với Q7; xác định tập đánh giá chính; làm rõ cách chọn ngưỡng và thuật toán Hungarian.



2

Hoàn thiện kiểm thử
Bổ sung ca kiểm thử dữ liệu biên, tọa độ, đầu ra không hợp lệ, ghép box và bootstrap theo cụm.



3

Chạy và ghi nhận bằng chứng
Chạy T1–T6, lưu kết quả thực tế, phiên bản model, cấu hình, log, biểu đồ và các trường hợp không đạt. Không đánh dấu PASS chỉ vì tiêu chí đã được viết ra.



4

Phát hành phiên bản sửa đổi
Giữ lịch sử v1.0 đã được Andy duyệt; nếu có thay đổi phương pháp hoặc tiêu chí nghiệm thu, ghi rõ nội dung thay đổi, lý do và bằng chứng kiểm thử trong phiên bản kế tiếp.



7. Kết luận cuối cùng
Tôi đánh giá LVL-FID-001 có thể giữ làm nền tảng thiết kế, không cần loại bỏ hoặc viết lại từ đầu. Những điểm tốt nhất là lõi không phụ thuộc taxonomy Hydro, phân biệt zero-shot với model đã train, có tiêu chí nghiệm thu và chủ động kiểm soát nguồn dữ liệu.
Tuy nhiên, tôi khuyến nghị xử lý ba điểm trước tiên:
1. Sửa mâu thuẫn giữa T5 và Q7 về việc sử dụng tập test Hydro.
2. Sửa phương pháp lựa chọn ngưỡng F1 trên gold set để tránh báo cáo quá lạc quan.
3. Điều chỉnh cách diễn giải bootstrap và tiêu chí kết luận theo số đơn vị độc lập.
Sau đó mới nên xem kết quả benchmark là căn cứ cho quyết định kỹ thuật. Các phần còn lại có thể hoàn thiện trong quá trình triển khai, miễn là không làm thay đổi âm thầm phạm vi đã được duyệt.
Trạng thái đề xuất của tôi: giữ FID-001 làm baseline thiết kế; cần sửa đổi và xác minh kỹ thuật trước khi coi các phép đo là bằng chứng nghiệm thu. Đây là đánh giá độc lập của tôi, không thay thế trạng thái APPROVED đã được ghi trong tài liệu của Andy.