Phản biện vòng 2 — LVL-CONS-034: từ prompt khách đến nhận dạng lỗi công nghiệp
Kết luận kiến trúc trước
Với điều kiện một GPU RTX 2060 6 GB, một người duyệt, dữ liệu khách chỉ vài trăm ảnh và không được phụ thuộc AI ngoài, tôi không khuyến nghị xây một hệ thống mà Qwen3-VL phải tự đọc prompt, tự hiểu ảnh, tự đặt tên lớp rồi tự tạo nhãn. Kết quả đã đo trong dự án cho thấy cách này chưa đáng tin.
Tôi khuyến nghị kiến trúc tách ngôn ngữ khỏi nhận dạng ảnh, với một lớp trung gian có kiểm soát là Industrial Defect Knowledge Base — cơ sở tri thức lỗi công nghiệp.
1. Hiểu yêu cầu bằng chữ
Khách nhập mô tả tự do → bộ ánh xạ thuật ngữ và thuộc tính → đề xuất một số hiện tượng chuẩn trong thư viện ngành.
Không cần VLM nhận dạng ảnh ở bước này; không tự động chốt lớp.


2. Xác nhận ý nghĩa nghiệp vụ
Hệ thống trình bày định nghĩa, ảnh mẫu dương, ảnh âm và trường hợp dễ nhầm. Khách hoặc người có thẩm quyền chọn, sửa hoặc đánh dấu chưa rõ.
Chỉ các lớp được duyệt mới có mã chuẩn và phiên bản Class Card chính thức.


3. Nhận dạng ảnh tại chỗ
DINOv2 + ngân hàng anchors để truy hồi ứng viên; detector hoặc thuật toán phát hiện bất thường để tìm vùng; SAM 3 để tạo mask khi phù hợp.
Ảnh quyết định mức độ giống nhau; mã lớp chuẩn quyết định cách gọi tên.


4. Kiểm soát độ tin cậy và tính nhất quán
Danh sách lớp đóng + unknown / uncertain / possible_new_class; tổng hợp theo lỗi vật lý và video; lưu phiên bản mô hình, anchors, Class Card và quyết định người duyệt.


Luận điểm quan trọng: prompt khách không cần được biến thành một “prompt thần kỳ” để mô hình thị giác hiểu hết. Nó cần được chuyển thành một yêu cầu có cấu trúc, có thể xác nhận và truy vết. Sau đó, mô hình ảnh làm việc trên các lớp chuẩn và ảnh mẫu tương ứng.
Cần giữ rõ ba loại đầu ra:
- Phát hiện: vùng nào có khả năng bất thường?
- Phân loại: vùng đó giống hiện tượng chuẩn nào?
- Chấp nhận chất lượng: hiện tượng đó có vi phạm tiêu chuẩn của khách không?
Một lớp lỗi có thể xuất hiện ở nhiều mức độ; và cùng một hiện tượng vật lý có thể được chấp nhận ở khách này nhưng bị loại ở khách khác. Không nên gộp ba câu hỏi này thành một nhãn duy nhất.
13. Thư viện định nghĩa lỗi do chuyên gia ngành soạn trước khách
Trả lời ngắn: Nên xây thư viện ngành trước khi triển khai cho khách, nhưng nên gọi đây là Industrial Defect Ontology / Knowledge Base, không phải bộ Class Card đã được khách phê duyệt.
Lý do
Thư viện này giải quyết bài toán mà mô hình thị giác không tự giải quyết được: định nghĩa một hiện tượng vật lý, phân biệt nó với hiện tượng gần giống và quy định tên chuẩn. Nó cũng giúp khách không cần bắt đầu bằng một taxonomy trống.
Tuy nhiên, cần phân biệt ba nguồn tri thức:
Nguồn	Được phép khẳng định điều gì?	Không được tự suy ra
Chuyên gia ngành	Định nghĩa kỹ thuật và cách phân biệt hiện tượng trong phạm vi chuyên môn	Tiêu chuẩn nghiệm thu riêng của mọi khách
Dữ liệu và nhãn của dự án công khai	Những lớp, thuộc tính và ví dụ mà dataset thực sự có	Một taxonomy phổ quát cho toàn ngành
Khách hàng	Ý nghĩa nghiệp vụ, yêu cầu nghiệm thu, mức độ chấp nhận	Không thể thay bằng tên lớp trong dataset khác
Với bộ dữ liệu cáp điện hiện tại, bảy lớp hiện có nên được giữ nguyên như taxonomy nguồn, sau đó bổ sung bảng ánh xạ sang taxonomy ngành. Không nên sửa tên lớp gốc chỉ để làm nó khớp với thư viện mới.
Ví dụ, deposit, contamination, dirt và plastic residue có thể liên quan về mặt ngôn ngữ nhưng không nhất thiết cùng một hiện tượng vật lý. Thư viện phải ghi rõ điều kiện nào cho phép ánh xạ chúng về cùng lớp và điều kiện nào cần hỏi lại khách.
Tôi đề xuất mỗi Class Card ngành có:
- canonical_class_id: mã bất biến.
- canonical_name: tên chuẩn.
- physical_definition: định nghĩa hiện tượng.
- inclusion_criteria, exclusion_criteria: điều kiện thuộc/không thuộc lớp.
- distinguishing_attributes: thuộc tính giúp phân biệt.
- positive_anchors, negative_anchors, boundary_cases: ảnh ví dụ.
- related_classes, confusable_classes: lớp liên quan và dễ nhầm.
- source, source_license, expert_review_status: nguồn và tình trạng thẩm định.
- customer_mapping: ánh xạ riêng của khách, có phiên bản.
Lưu ý: chuyên gia duyệt định nghĩa kỹ thuật không nhất thiết là người có quyền quyết định sản phẩm có đạt nghiệm thu hay không. Hai quyền này nên tách biệt.
Mức chắc chắn: Cao về kiến trúc dữ liệu và quản trị taxonomy; còn mức độ phù hợp của từng định nghĩa phải được kiểm chứng bằng chuyên gia và ảnh thực tế.
14. Dùng model nào để hiểu prompt tại bước ảnh, mask và annotation?
Trả lời ngắn: Nên thử SAM 3 với concept prompt và exemplar, nhưng không nên mặc định rằng SAM 3 sẽ hiểu đúng mọi thuật ngữ lỗi công nghiệp. Dùng CLIP-family cho nhánh so ảnh–chữ; dùng DINOv2 cho nhánh so ảnh–ảnh; dùng detector open-vocabulary khi cần định vị vùng từ mô tả.
SAM 3 thực sự hỗ trợ prompt bằng cụm danh từ ngắn, ảnh exemplar và kết hợp hai loại prompt. Đây là năng lực được mô tả trong bài báo ICLR 2026 và tài liệu chính thức của Meta. 

ICLR Proceedings
+2



Model/nhánh	Nên dùng cho	Giới hạn quan trọng
SAM 3 — concept prompt	Thử phân vùng khái niệm bằng cụm từ chuẩn, ví dụ “surface deposit”	Tên đúng về ngôn ngữ không bảo đảm hiểu đúng định nghĩa kỹ thuật của khách
SAM 3 — exemplar	Cho một vùng mẫu rồi tìm các trường hợp tương tự	Phải thử trên lỗi nhỏ, mảnh, cong và lẫn với cấu trúc cáp
DINOv2 + anchors	Truy hồi ảnh/vùng gần với các ảnh mẫu đã duyệt	Không đọc prompt chữ; phụ thuộc chất lượng, tính đa dạng và miền của anchors
CLIP / WinCLIP	So ảnh với mô tả lớp hoặc trạng thái bằng biểu diễn ảnh–chữ	Cần benchmark trên từ chuyên ngành và lỗi của khách
Grounding DINO / OWL-ViT	Thử định vị đối tượng/vùng theo ngôn ngữ mở	Không mặc định phát hiện được lỗi vật lý nhỏ, mảnh hoặc khác biệt tinh tế
Qwen3-VL 2B/4B	Chuẩn hóa đầu vào có cấu trúc, gợi ý mô tả, hỗ trợ quy trình duyệt	Theo số đo hiện có của dự án, không nên giao quyền tự đặt tên lớp
WinCLIP là nghiên cứu có liên quan trực tiếp: bài báo CVPR 2023 trình bày phân loại và phân đoạn bất thường zero-shot/few-shot bằng CLIP và các cửa sổ ảnh. Tuy nhiên, kết quả trên MVTec AD/VisA không dự đoán được hiệu quả trên dây cáp. 

CVPR
+1



Thử nghiệm nên làm trước khi thay kiến trúc
Trên một tập nhỏ có người duyệt nhãn, so sánh ba cấu hình:
1. DINOv2 + anchors.
2. SAM 3 + concept prompt chuẩn.
3. SAM 3 + exemplar, có thể kết hợp concept prompt.
Đánh giá riêng đúng vùng và đúng hiện tượng. Không dùng mIoU của mask làm đại diện cho độ chính xác phân loại lớp.
Kết quả SAM 3 hiện có của dự án — box mIoU khoảng 0,42–0,47 và point 0,27–0,31 theo bảng bạn cung cấp — mới là bằng chứng cho cấu hình prompt hình học đã thử. Nó không chứng minh concept prompt hay exemplar tốt hơn hoặc kém hơn, vì hai nhánh này chưa được thử trong cùng điều kiện.
Mức chắc chắn: Cao về khả năng prompt được công bố của SAM 3 và WinCLIP; trung bình về tính phù hợp với cáp điện; chưa đủ bằng chứng để kết luận model nào thắng trên dữ liệu khách.
15. Làm sao hiểu prompt khách khi VLM nhỏ yếu?
Trả lời ngắn: Ưu tiên phương án (a) + (b): một bộ ánh xạ ngôn ngữ sang thư viện lỗi chuẩn, kết hợp truy hồi Class Card và ảnh mẫu. Chỉ dùng phương án (c), tức chuyển prompt sang model đọc chữ, khi đã xác nhận được ý nghĩa của prompt. Cách này có thể chạy tại chỗ, không cần gọi AI ngoài khi khách không cho phép.
So sánh ba phương án
Phương án	Khả thi trên RTX 2060 6 GB?	Vai trò đề xuất
(a) Text → lớp chuẩn bằng từ điển, text embedding hoặc bộ phân loại văn bản nhỏ	Có, nếu dùng từ điển và text encoder gọn; chưa đo hiệu năng thực tế	Ưu tiên 1
(b) Text → truy hồi Class Card/ảnh mẫu → người dùng xác nhận	Có; truy hồi embedding thường nhẹ hơn chạy VLM sinh văn bản	Ưu tiên 1, song song với (a)
(c) Text chuẩn → SAM 3 concept / CLIP / Grounding DINO	Có thể triển khai về mặt kiến trúc, nhưng cần benchmark bộ nhớ, tốc độ và độ chính xác từng model	Ưu tiên 2
Kiến trúc tôi đề xuất
Đầu vào khách
“Lỗi dây cáp bị dơ bẩn, bám nhựa hay sơn gỉ sét…”


Bộ phân tích yêu cầu có cấu trúc
- Đối tượng: dây cáp
- Hiện tượng có thể có: chất bám, bẩn, lớp phủ, đổi màu/oxy hóa
- Thuộc tính còn thiếu: vật liệu, hình thái, mức độ, tiêu chí nghiệm thu
- Trạng thái: needs_clarification


Truy hồi Class Card
Tìm các lớp gần nhất theo định nghĩa, từ đồng nghĩa đã duyệt và ảnh mẫu; không chỉ dựa vào độ gần của từ.


Xác nhận bằng ảnh
Trình bày vài ảnh mẫu đại diện cho từng ứng viên, kèm trường hợp dễ nhầm. Khách chọn, bổ sung thông tin hoặc trả lời “không có lớp phù hợp”.


Đầu ra có kiểm soát
canonical_class_id + các thuộc tính + trạng thái xác nhận + phiên bản Class Card.


Tại sao không chỉ dùng text embedding?
Text embedding có thể tìm các mô tả gần nhau về mặt ngữ nghĩa, nhưng không bảo đảm hai từ mô tả cùng một hiện tượng vật lý. Ví dụ, “bụi bám” và “lớp phủ nhựa” có thể gần nhau trong không gian ngôn ngữ nhưng cần tách lớp nếu khác cơ chế hình thành hoặc tiêu chuẩn nghiệm thu.
Vì vậy, nên dùng truy hồi theo nhiều tín hiệu:
1. Thuật ngữ: tên chuẩn và từ đồng nghĩa được duyệt.
2. Định nghĩa: các điều kiện bao gồm/loại trừ.
3. Thuộc tính: vật liệu, hình thái, vị trí, độ bám, màu sắc.
4. Ảnh mẫu: bằng chứng thị giác.
5. Phản hồi người dùng: xác nhận, bác bỏ hoặc yêu cầu bổ sung.
Nếu thư viện có nhiều lớp cạnh tranh mà chưa phân biệt được, hệ thống nên hỏi câu hỏi đóng. Chẳng hạn: “Vùng này là vật liệu bám trên bề mặt, hay là lớp bề mặt đã đổi màu?” Đây là ví dụ về câu hỏi cần xác nhận, không phải kết luận rằng hai lớp đó luôn phân biệt được chỉ bằng ảnh.
Có nghiên cứu trực tiếp cho “text description → defect taxonomy mapping” không?
Có các nghiên cứu liên quan đến từng thành phần, nhưng trong phạm vi nguồn tôi xác minh được, chưa có đủ bằng chứng để khẳng định một hệ thống công bố đã giải quyết trọn vẹn việc ánh xạ mô tả tự do của khách sang taxonomy lỗi công nghiệp có kiểm soát.
- WinCLIP — CVPR 2023: dùng thông tin ngôn ngữ và hình ảnh cho nhận dạng bất thường zero-shot/few-shot. Đây là bằng chứng cho nhánh ảnh–chữ, không phải bằng chứng cho việc tự chuẩn hóa taxonomy.
- SAM 3 — ICLR 2026: hỗ trợ concept prompt và exemplar để phát hiện, phân đoạn đối tượng theo khái niệm. Đây là công cụ có thể đánh giá ở bước thị giác, không thay thế việc xác định ý nghĩa nghiệp vụ của lớp.
Mức chắc chắn: Cao về kiến trúc phân tách; trung bình về mức độ phù hợp của text embedding; chưa có số đo để tuyên bố phương án này đạt một tỷ lệ ánh xạ cụ thể trên dữ liệu khách.

16. Bảo đảm cùng hiện tượng luôn ra cùng mã lớp
Trả lời ngắn: Cần kết hợp danh sách lớp đóng, ánh xạ tên có kiểm soát, trạng thái từ chối phân loại, tổng hợp theo lỗi vật lý và quản lý phiên bản. Không một mô hình zero-shot nào tự bảo đảm tính thống nhất tuyệt đối.
16.1. Quy tắc đầu ra
Mỗi vùng ảnh phải trả về một cấu trúc tương tự:
{
  "candidate_class_id": "DEF-004",
  "status": "suggest",
  "confidence": null,
  "class_card_version": "1.2",
  "anchor_bank_version": "0.4",
  "model_version": "encoder-01",
  "review_required": true
}


confidence: null ở đây là chủ ý: chưa có xác suất đã hiệu chuẩn nên không được tự điền điểm giả. Trong triển khai thật, có thể bổ sung điểm tương đồng và ngưỡng đã hiệu chuẩn bằng dữ liệu duyệt.
Các trạng thái cần phân biệt:
- accepted: người có thẩm quyền đã duyệt nhãn.
- suggest: mô hình đề xuất một lớp đủ điều kiện để xem xét.
- uncertain: chưa đủ bằng chứng để chọn.
- unknown: chưa tìm được lớp phù hợp trong taxonomy hiện hành.
- possible_new_class: có nhóm hiện tượng đáng điều tra; chưa phải lớp mới được công nhận.
Không dùng unknown và possible_new_class thay thế lẫn nhau: trường hợp đầu có thể chỉ là ảnh khó; trường hợp sau là một giả thuyết về taxonomy cần người xem xét.
16.2. Bỏ phiếu theo nhiều khung hình
Đây là lợi thế của dữ liệu cáp có mã video, thứ tự khung hình và anomaly_id.
Đề xuất quy trình:
1. Gộp các khung có cùng anomaly_id thành một nhóm lỗi vật lý.
2. Tạo dự đoán riêng cho mỗi khung đủ chất lượng.
3. Tổng hợp bằng bỏ phiếu có trọng số, ưu tiên khung rõ nét, vùng lỗi đủ lớn và ảnh không bị che.
4. Nếu các khung mâu thuẫn, giữ trạng thái uncertain, không ép chọn lớp theo đa số.
5. Ghi lại cả nhãn theo khung và nhãn tổng hợp của lỗi vật lý.
Không được dùng mã lỗi vật lý như một nhãn có sẵn cho khách mới. Nó chỉ tồn tại khi có cơ chế theo dõi hoặc liên kết lỗi đáng tin cậy. Với dữ liệu khách không có anomaly_id, có thể thử liên kết theo thời gian và vị trí nhưng phải đo tỷ lệ liên kết sai.
16.3. Đo tính thống nhất như thế nào?
Tôi đề nghị tối thiểu bốn chỉ số:
Chỉ số	Định nghĩa	Mục đích
Physical-defect consistency	Tỷ lệ lỗi vật lý có cùng mã lớp qua các khung đủ điều kiện	Đo sự ổn định theo thời gian
Label entropy per defect	Độ phân tán của dự đoán lớp trong một lỗi vật lý	Phát hiện các lỗi bị phân loại không nhất quán
Cross-session agreement	Tỷ lệ cùng mẫu/lỗi cho cùng mã qua các phiên chạy hoặc phiên bản được cố định	Đo tính lặp lại
Abstention rate	Tỷ lệ vùng bị trả về uncertain hoặc unknown	Kiểm tra hệ thống có đang ép phân loại quá nhiều hay không
Nên báo cáo thêm số mã lớp khác nhau trên mỗi lỗi vật lý, tỷ lệ lỗi bị gán nhãn xung đột và kết quả riêng theo lớp.
Lưu ý quan trọng: tính nhất quán cao không đồng nghĩa độ chính xác cao. Một mô hình có thể nhất quán nhưng luôn nhầm deposit thành contamination. Vì vậy cần đánh giá riêng:
- Tính nhất quán nội bộ.
- Độ chính xác so với nhãn đã phân xử.
- Tỷ lệ bỏ ngỏ đúng lúc.
- Tỷ lệ phát hiện được hiện tượng chưa có trong taxonomy.
Ngưỡng suggest/uncertain nên được xác định trên tập phát triển độc lập với tập đánh giá cuối. Không nên đặt ngưỡng chỉ vì một giá trị cosine trông có vẻ cao.
Mức chắc chắn: Cao về nhu cầu tách nhãn, trạng thái và phiên bản; hiệu quả thực tế của bỏ phiếu cần được đo bằng các nhóm lỗi vật lý có liên kết đáng tin cậy.

17. Ít dữ liệu khách: tận dụng dữ liệu ngành nào, học như thế nào?
Trả lời ngắn: Với một người duyệt và GPU 6 GB, ưu tiên theo thứ tự: (a) encoder có sẵn + anchors đã duyệt; (e) active learning; (c) khảo sát dữ liệu ngành có quyền thương mại; (d) synthetic data có kiểm soát; rồi mới (b) fine-tune hoặc prompt learning.
17.1. So sánh năm hướng
Hướng	Ưu tiên	Lý do / điều kiện
(a) Encoder có sẵn + ảnh mẫu khách	1	Ít chi phí gán nhãn; có thể lập baseline ngay
(e) Active learning	1	Tập trung người duyệt vào mẫu khó, mẫu bất đồng, lớp thiếu
(c) Dataset cho phép sử dụng thương mại	2	Có thể mở rộng nghiên cứu, nhưng phải xác minh quyền dùng ảnh, nhãn và quyền tạo sản phẩm dẫn xuất
(d) Synthetic defects	2	Hữu ích khi thiếu ví dụ; cần đo lợi ích trên ảnh thật, không chỉ chất lượng hình ảnh tổng hợp
(b) Metric learning / prompt learning / fine-tune	3	Chỉ ưu tiên khi đã có tập nhãn đủ tin cậy và có đánh giá độc lập
Không có một số lượng ảnh tối thiểu phổ quát để bắt đầu fine-tune. Quyết định phải dựa vào số lỗi vật lý độc lập, độ đa dạng của điều kiện chụp và kết quả trên tập kiểm tra.
17.2. Dataset công khai: cái nào đáng khảo sát?
Các bộ dưới đây hữu ích để nghiên cứu các kỹ thuật liên quan, nhưng tôi chưa xác minh được bộ nào vừa tương đồng trực tiếp với lỗi cáp, vừa có quyền sử dụng thương mại rõ ràng cho toàn bộ dữ liệu và mọi thành phần cần thiết.









MVTec AD — tham chiếu kỹ thuật
Bài báo: Bergmann et al., CVPR 2019; phiên bản tạp chí IJCV 2021.
Có danh mục cable và ảnh bất thường được phân đoạn. Tuy nhiên, giấy phép CC BY-NC-SA 4.0 hạn chế sử dụng thương mại. Không dùng để huấn luyện sản phẩm thương mại nếu chưa có quyền phù hợp. 

Datasets at Hugging Face
+1



Trang dataset chính thức












KolektorSDD2 — lỗi bề mặt sản xuất
Božič, Tabernik & Skočaj, Computers in Industry, 2021.
Có ảnh lỗi và ảnh không lỗi trong môi trường công nghiệp. Nguồn phòng thí nghiệm nêu giấy phép CC BY-NC-SA 4.0 và yêu cầu liên hệ để sử dụng thương mại. 

ViCoS Lab



Trang dataset của nhóm nghiên cứu












NEU Surface Defect Database — phân loại lỗi kim loại
Có sáu loại lỗi bề mặt thép cán nóng, hữu ích cho nghiên cứu cách biểu diễn các khái niệm như vết xước và khuyết tật bề mặt. Nhưng trang dữ liệu được tìm thấy không nêu giấy phép tái sử dụng rõ ràng; không được coi là dataset có quyền thương mại chỉ vì tải được miễn phí. 

GitHub
+1



Trang tài nguyên của NEU



Kết luận về giấy phép: hiện chưa có cơ sở để khẳng định ba bộ trên đáp ứng điều kiện thương mại của dự án. Với mỗi dataset, cần kiểm tra điều khoản của chủ sở hữu, ảnh và nhãn, điều kiện tạo model dẫn xuất, quyền phân phối trọng số, và điều kiện áp dụng cho sản phẩm triển khai tại khách hàng.
Với dữ liệu cáp CC BY-NC-SA 4.0 hiện có, nên tách hẳn hai đường:
- Research-only: thử nghiệm phương pháp, xây benchmark nội bộ, phân tích taxonomy.
- Commercial-safe: encoder có quyền phù hợp, ảnh do khách cung cấp với quyền sử dụng được xác nhận, và dữ liệu được cấp phép thương mại rõ ràng.
Không nên suy luận rằng chỉ vì ảnh không được đóng gói vào sản phẩm thì model fine-tune, embedding hoặc anchors tạo từ ảnh đó đương nhiên được phép sử dụng thương mại. Phạm vi pháp lý của các thành phần dẫn xuất cần được xem xét riêng.
17.3. Synthetic data: nên dùng để làm gì?
Synthetic data phù hợp khi cần tạo biến thể có kiểm soát của lỗi đã biết, ví dụ thay đổi độ dài, góc, độ tương phản hoặc mức độ của vết xước. Nhưng cần tách:
- Synthetic anchors: ảnh minh họa để hỗ trợ truy hồi.
- Synthetic training data: ảnh và nhãn dùng để cập nhật trọng số mô hình.
- Synthetic evaluation data: kiểm thử độ bền với điều kiện đã thiết kế.
Ba vai trò này không thể thay thế nhau. Ảnh tổng hợp không nên được dùng làm bằng chứng duy nhất rằng mô hình nhận dạng tốt trên lỗi thật.
Với lớp lỗi cáp yếu, nên thử một thí nghiệm nhỏ có đối chứng: baseline ảnh thật; ảnh thật + synthetic; cùng quy trình đánh giá trên ảnh thật chưa tham gia tạo synthetic. Chỉ giữ synthetic nếu cải thiện được chỉ số đã định trước.
17.4. Active learning cho một người duyệt
Thay vì duyệt hàng trăm ảnh ngẫu nhiên, ưu tiên các mẫu:
1. DINOv2 đưa ra nhiều lớp gần ngang điểm nhau.
2. Các khung của cùng lỗi vật lý dự đoán khác nhau.
3. Một cụm ảnh chưa khớp với bất kỳ Class Card nào.
4. Lớp hiếm, lớp có tỷ lệ nhầm cao.
5. Mẫu có chất lượng hình ảnh tốt nhưng model vẫn không chắc chắn.
Mỗi lượt nên lưu cả lý do chọn mẫu, quyết định người duyệt và tác động lên phiên bản anchors. Như vậy có thể đo giá trị của một lượt duyệt thay vì chỉ đo số lượng ảnh đã gán nhãn.
Mức chắc chắn: Cao về thứ tự ưu tiên theo chi phí và kiểm soát rủi ro; chưa đủ bằng chứng để khẳng định một dataset ngoài nào có thể dùng thương mại cho dự án mà không có bước xác minh pháp lý.

18. Trích xuất metadata để xây corpus có giá trị
Trả lời ngắn: Corpus nên là một kho dữ liệu có cấu trúc, liên kết ảnh–vùng–lỗi vật lý–Class Card–thuộc tính–nguồn cấp phép, không phải tập hợp hàng nghìn câu mô tả tự do do VLM sinh.
Từ dữ liệu đã có, dự án có lợi thế quan trọng: anomaly_id, video, thứ tự khung hình, box xoay, mask và gradation. Đây là cơ sở tốt để xây corpus theo hiện tượng vật lý và diễn biến theo thời gian.
18.1. Những trường cần trích xuất
Nhóm	Trường đề xuất	Nguồn
Định danh	sample_id, frame_id, video_id, cable_id, anomaly_id	Metadata nguồn
Nhãn	source_class_id, canonical_class_id, class_card_version	Nhãn nguồn + ánh xạ đã duyệt
Mức độ	gradation_source, severity_customer, acceptance_status	Nguồn hoặc khách; không tự suy ra mức nghiệm thu
Hình học	Box xoay, góc, diện tích tương đối, chiều dài/rộng, tỷ lệ dài/rộng, diện tích mask	Tính từ annotation
Vị trí	Vùng sợi ngoài, khe, mép, trục cáp, vùng liên quan	Định nghĩa hình học + kiểm duyệt
Hình ảnh	Độ tương phản cục bộ, độ sắc nét, phơi sáng, che khuất, chất lượng crop	Tính tự động, có phiên bản thuật toán
Thời gian	Số khung, khoảng cách giữa khung, trạng thái xuất hiện/biến mất	Metadata video
Ngôn ngữ	Tên chuẩn, từ đồng nghĩa được duyệt, định nghĩa, thuộc tính có cấu trúc	Class Card
Provenance	Nguồn dataset, giấy phép, phiên bản, điều kiện sử dụng	Hồ sơ nguồn
Quyết định	Người gán nhãn, người phân xử, trạng thái duyệt, lý do sửa	Quy trình annotation
Hai lưu ý quan trọng:
- gradation là thuộc tính nguồn đã ghi nhận; không được tự coi nó là mức độ nghiêm trọng phổ quát cho các ngành khác.
- Vị trí như “sợi ngoài”, “khe” hoặc “mép” phải có quy tắc hình học phù hợp với cấu trúc cáp. Nếu không có cơ sở để xác định, hãy dùng unknown, không bắt mô hình tạo ra giá trị.
18.2. Tổ chức corpus như thế nào?
Nên chia thành các bảng hoặc thực thể liên kết:
ClassCard
class_id, định nghĩa, điều kiện bao gồm/loại trừ, phiên bản, người duyệt

Observation
sample_id, frame_id, vùng ảnh, box, mask, chất lượng ảnh

PhysicalDefect
anomaly_id, liên kết các khung, diễn biến thời gian, trạng thái liên kết

Attributes
Mức độ, hình thái, vị trí, tương phản, ánh sáng và nguồn của từng thuộc tính

ProvenanceAndLicense
Nguồn dữ liệu, điều khoản sử dụng, quyền tạo dẫn xuất, quyền triển khai

ReviewAndModelRun
Người duyệt, kết quả mô hình, phiên bản encoder, anchors, ngưỡng và quyết định cuối


Từ các thực thể này, hệ thống có thể tạo nhiều góc nhìn phục vụ những việc khác nhau:
- Ảnh–lớp cho truy hồi và phân loại.
- Ảnh–thuộc tính cho phân tích theo hình thái.
- Ảnh–văn bản có cấu trúc cho CLIP-family.
- Chuỗi khung–lỗi vật lý cho đánh giá tính ổn định.
- Mẫu dương/âm/boundary cho Class Card và quy trình đào tạo người duyệt.
18.3. Có nên dùng VLM 4B sinh mô tả?
Có, nhưng chỉ nên sinh mô tả có ràng buộc từ metadata đã biết. Không nên coi mô tả VLM là nhãn độc lập.
Ví dụ, thay vì yêu cầu VLM tự viết “đây là một vết lỗi có vẻ như nhựa nóng chảy bám lên cáp”, hệ thống đưa các trường đã xác minh:
{
  "class_id": "DEF-004",
  "canonical_name": "surface_deposit",
  "shape": "elongated",
  "location": "outer_strand",
  "gradation_source": "light",
  "contrast": "low",
  "uncertain_attributes": []
}


Sau đó sinh câu mô tả từ các trường này. Nếu không có thông tin vật liệu, không được tự thêm “nhựa”; nếu location chưa rõ, không được tự tạo vị trí.
Cần kiểm tra tự động rằng câu sinh ra không chứa thuộc tính ngoài schema. Quan trọng hơn, phải lưu dữ liệu nguồn và phiên bản template để có thể tái tạo mô tả.
Mức chắc chắn: Cao về thiết kế schema và truy vết; mức độ hữu ích của các thuộc tính mới đối với nhận dạng phải được đo bằng ablation, không được giả định mọi metadata đều giúp tăng độ chính xác.

19. Corpus giúp nhận dạng ra sao khi model chính không phải LLM?
Trả lời ngắn: Ưu tiên (b) ngân hàng anchors có cấu trúc, sau đó (d) ánh xạ prompt vào Class Card, (e) benchmark; chỉ đầu tư mạnh vào (a) học prompt CLIP hoặc fine-tune khi các bước trên đã chứng minh được giới hạn.
Một corpus chữ không tự thay đổi biểu diễn DINOv2. Nó chỉ tác động đến DINOv2 khi được dùng để chọn mẫu, tổ chức prototype, xác định nhóm cần duyệt hoặc tạo dữ liệu có nhãn cho một bước huấn luyện khác.
19.1. Giá trị thực tế của từng nhánh
Nhánh	Corpus được dùng ra sao?	Chỉ số chính
(b) Anchors theo lớp × mức độ	Chọn ảnh đại diện theo lớp, độ đa dạng, độ tương phản và mức độ	Top-1/top-3, macro recall, tỷ lệ uncertain
(d) Ánh xạ prompt	So prompt với định nghĩa, synonym đã duyệt, thuộc tính và Class Card	Tỷ lệ ánh xạ đúng, tỷ lệ hỏi lại, tỷ lệ gộp nhầm
(e) Đánh giá	Tạo tập kiểm tra có phân nhóm theo lớp, độ khó và điều kiện chụp	Hiệu năng theo lớp, tính nhất quán, calibration
(a) Học prompt CLIP-family	Dùng cặp ảnh–chữ có nhãn và mô tả chuẩn để điều chỉnh nhánh ảnh–chữ	Macro F1/top-3, mức cải thiện trên tập độc lập
(c) Truy hồi ảnh theo mô tả	Kết hợp text retrieval và ảnh mẫu	Recall@K, tỷ lệ truy hồi được ví dụ phù hợp
19.2. Đầu tư đầu tiên: ngân hàng anchors
Theo số liệu bạn cung cấp, DINOv2 có kết quả top-1 khoảng 0,36 với K=1, 0,53 với K=5 và 0,71 khi dùng toàn bộ anchors; top-3 với K=5 khoảng 0,82. Đây là kết quả đáng để điều tra tiếp, nhưng chưa đủ để kết luận rằng càng nhiều anchors luôn càng tốt.
Cần kiểm tra:
- Các anchors có phải là những lỗi vật lý độc lập hay nhiều khung của cùng lỗi?
- Tập đánh giá có trùng hoặc quá gần anchors không?
- Lợi ích đến từ độ đa dạng thật hay chỉ do có nhiều ảnh gần trùng?
- Các lớp có số lượng anchors tương đương không?
- Điểm số có cải thiện trên lớp hiếm và mẫu khó hay chỉ trên lớp phổ biến?
Tôi sẽ xây ngân hàng anchors theo từng Class Card, phân tầng theo mức độ và hình thái khi có đủ bằng chứng. Không nhất thiết mỗi tổ hợp lớp × mức độ phải có đủ anchors ngay từ đầu.
19.3. Cách chứng minh corpus thực sự có giá trị
Chạy các ablation cùng một tập đánh giá cố định:
1. Baseline: DINOv2 với một bộ anchors nhỏ, được chọn theo quy tắc rõ ràng.
2. Thêm metadata: chọn anchors theo lớp, mức độ và hình thái.
3. Thêm ví dụ biên: bổ sung ảnh dễ nhầm và ảnh âm đã được duyệt.
4. Thêm tổng hợp theo thời gian: dùng các khung thuộc cùng lỗi vật lý.
5. Thêm nhánh text: ánh xạ prompt qua Class Card hoặc CLIP-family.
Ở mỗi bước, giữ nguyên tập kiểm tra, quy tắc gán nhãn và tiêu chí so sánh. Báo cáo riêng macro top-1, top-3, recall từng lớp, tỷ lệ uncertain, tỷ lệ gộp nhầm và thời gian người duyệt.
Không dùng top-3 tăng lên làm bằng chứng duy nhất rằng corpus tốt hơn: top-3 có thể tăng trong khi top-1, độ chính xác lớp hiếm hoặc tính ổn định không cải thiện.

Quyết định tổng hợp đề xuất cho LVL-CONS-034
Phê duyệt về kiến trúc
- Tách ngôn ngữ, nhận dạng ảnh và tiêu chuẩn nghiệm thu.
- Xây thư viện Class Card ngành có nguồn, giấy phép và phiên bản.
- Giữ DINOv2 + anchors làm baseline nhận dạng ảnh.
- Thử SAM 3 concept/exemplar như nhánh mới, không thay thế baseline khi chưa benchmark.



Ưu tiên triển khai tiếp theo
1. Chốt schema Class Card và bảng ánh xạ thuật ngữ.
2. Tạo corpus ảnh–vùng–lỗi vật lý–metadata–provenance.
3. Xây truy hồi Class Card và anchors với trạng thái unknown/uncertain.
4. Đo tính nhất quán theo lỗi vật lý và theo phiên bản.
5. Sau đó mới so sánh CLIP, SAM 3 prompt và các phương án fine-tune.



Các điều kiện chưa được phép mặc định
- Chưa có bằng chứng rằng VLM nhỏ có thể tự chuẩn hóa prompt chuyên ngành đáng tin cậy.
- Chưa có bằng chứng rằng SAM 3 concept prompt tốt hơn box/exemplar trên lỗi cáp của dự án.
- Chưa xác nhận dataset ngoài nào phù hợp thương mại chỉ dựa vào quyền truy cập miễn phí.
- Chưa thể coi corpus chữ tự sinh là ground truth.



Kết luận cuối: Giá trị chiến lược lớn nhất không phải là tìm một VLM nhỏ “thông minh hơn”, mà là xây được lớp tri thức lỗi có cấu trúc, có ảnh mẫu, có nguồn gốc và có quy tắc xác nhận. Lớp này cho phép hệ thống dùng model ngôn ngữ nhỏ, model thị giác độc lập và quy trình người duyệt mà vẫn duy trì tên lớp chuẩn và khả năng truy vết.
