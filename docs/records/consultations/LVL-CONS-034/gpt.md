LVL-CONS-034 — Phản biện thiết kế Class Card cho lớp lỗi công nghiệp
Tôi hiểu yêu cầu trong tài liệu là phản biện lại cả thiết kế khai lớp đã duyệt trước đây, tập trung vào cách định nghĩa lớp lỗi, chuẩn hóa tên, sử dụng anchors và nối quy trình đó với annotation. Tôi sẽ lấy các kết quả thử nghiệm và ràng buộc trong tài liệu làm dữ kiện nền; những đề xuất mới sẽ được đánh dấu là khuyến nghị, không xem như kết quả đã đo. Pasted markdown.md

1. Kết luận điều hành
Khuyến nghị của tôi: chọn H6 làm nguyên tắc dữ liệu, dùng H2 có kiểm soát để khám phá lớp, và dùng H1 làm điều kiện phê duyệt lớp trước khi đưa vào vận hành. Không nên triển khai nguyên trạng bất kỳ hướng H1–H6 nào như một giải pháp độc lập.
Lý do cốt lõi là dự án đang xử lý ba câu hỏi khác nhau nhưng dễ bị nhập làm một:
1. Hiện tượng vật lý là gì? Ví dụ: vật liệu bám trên bề mặt, dây bị cong, sợi bị đứt.
2. Hiện tượng đó có bị xem là lỗi theo yêu cầu khách hàng không? Một vết bẩn có thể là bất thường về hình ảnh nhưng chưa chắc vi phạm tiêu chuẩn chấp nhận.
3. Tên và quyết định của người gán nhãn có đáng tin không? Hai người có thể dùng hai từ khác nhau cho cùng hiện tượng, hoặc đồng ý tên nhưng bất đồng về mức chấp nhận.
Một Class Card tốt phải giữ được ba tầng này riêng biệt, thay vì ép mọi bất đồng vào một tên lớp duy nhất.
Quyết định kiến trúc đề xuất
Giữ
H6 — Tách ba tầng
Là nền tảng của schema và lịch sử quyết định.


Dùng
H2 — Khám phá trước, đặt tên sau
Dùng để tạo danh sách hiện tượng ứng viên khi khách chưa có taxonomy; không cho AI tự biến cụm hình ảnh thành lớp nghiệp vụ đã được phê duyệt.


Bắt buộc
H1 — Phê duyệt Class Card
Mỗi lớp chính thức phải có định nghĩa, ví dụ dương/âm, tiêu chí phân biệt và người có thẩm quyền chấp thuận.


Có giới hạn
H3–H5
H3 chỉ làm tài liệu nghiên cứu nội bộ trong giới hạn giấy phép; H4 chỉ ánh xạ thuật ngữ có kiểm soát; H5 là nhánh thử nghiệm bổ sung, chưa thay thế hệ thống anchors đã có số đo.



Điểm phải sửa quan trọng nhất: nếu khách không có chuyên gia, chủ dự án không thể tự tạo ra “ground truth chuyên ngành” chỉ bằng cách duyệt ảnh. Ta vẫn có thể tạo một bộ nhãn nội bộ nhất quán và truy vết được, nhưng phải ghi đúng trạng thái của nó: taxonomy tạm thời đã được người phụ trách dự án và khách xác nhận theo phạm vi đã thống nhất, không gọi là tiêu chuẩn chuyên gia.
2. Phản biện các hướng H1–H6
Hướng	Đánh giá	Sửa đề xuất
H1 — Chuyên gia khai Class Card trước	Đúng về quản trị lớp, nhưng thiếu tính khả thi khi khách chưa có chuyên gia hoặc chưa biết tên lớp.	Dùng làm cổng phê duyệt lớp chính thức, không yêu cầu mọi lớp ứng viên phải có chuyên gia ngay từ phút đầu.
H2 — Khám phá cụm trước, đặt tên sau	Đúng cho khám phá, sai nếu coi cụm là lớp nghiệp vụ. Cụm theo hình ảnh có thể nhóm các hiện tượng khác nhau hoặc chia một hiện tượng thành nhiều cụm.	Tạo candidate phenomenon trước; người phụ trách xem cụm, xác nhận hiện tượng, rồi mới lập Class Card.
H3 — Dataset công khai làm từ điển	Hữu ích cho nghiên cứu, rủi ro nếu biến thành taxonomy mặc định cho khách.	Dùng làm danh sách thuật ngữ tham khảo nội bộ; không áp 7 lớp cáp công khai lên khách như ontology đã được xác nhận.
H4 — Chuẩn hóa từ đồng nghĩa	Cần thiết nhưng không thể chỉ dùng text embedding.	Dùng bảng thuật ngữ có kiểm soát, ánh xạ có nguồn gốc và trạng thái duyệt; AI chỉ đề xuất ánh xạ, người có thẩm quyền quyết định.
H5 — Dùng CLIP-family để đọc prompt	Đáng thử, chưa đủ căn cứ để thay DINOv2 + anchors.	Đặt thành benchmark phụ trên dữ liệu khách đã được duyệt. Prompt chữ không thay thế ví dụ ảnh và định nghĩa vận hành.
H6 — Tách tên lớp, mức chấp nhận và bất đồng	Đúng, nên trở thành nền tảng dữ liệu.	Lưu hiện tượng, thuộc tính quan sát, quyết định chấp nhận và ý kiến từng người ở các trường riêng.
2.1. Phản biện thêm vào thiết kế hiện tại (§1.4)
Điểm hiện tại	Đánh giá	Sửa đề xuất
type = box/point	Đang dùng sai nghĩa so với “loại lỗi”. Box/point là kiểu định vị hoặc annotation prompt, không phải bản chất của lớp.	Đổi thành localization_prompt_type hoặc annotation_prompt_type. class_type phải mô tả hiện tượng vật lý hoặc loại lỗi nghiệp vụ.
prompts	Thiếu phân vai. Một prompt có thể dùng để tìm vùng, một prompt để so ảnh–chữ, một mô tả dành cho người.	Tách localization_prompt, text_model_prompts, human_description; chỉ kích hoạt trường mà model tương ứng thực sự dùng.
anchors	Đúng nhưng chưa có quy tắc quản trị. Chỉ lưu ảnh mẫu không đủ để biết mẫu đó đại diện cho biến thể nào hoặc có được duyệt không.	Mỗi anchor cần ID, nguồn, lớp đã xác nhận, vùng crop/mask, biến thể, người duyệt và trạng thái.
definition_version	Đúng hướng nhưng quá gộp. Thay prompt không nhất thiết làm thay đổi định nghĩa nghiệp vụ; thay định nghĩa có thể làm các nhãn cũ không còn tương thích.	Tách phiên bản định nghĩa lớp, bộ anchors, prompt/model config và tiêu chuẩn chấp nhận. Ghi rõ thay đổi nào bắt buộc cold start lại.
AI soạn rubric Good/Anomaly, người không chuyên sửa	Rủi ro nếu dùng làm chuẩn kỹ thuật khách hàng.	Chỉ gọi là rubric tạm thời. Phân biệt “quan sát thấy hiện tượng”, “được phân loại là lỗi theo quy tắc nội bộ” và “được xác nhận là không phù hợp theo tiêu chuẩn khách”.
Một người duyệt	Đủ để chạy pilot, không đủ để tuyên bố đồng thuận chuyên gia.	Ghi người duyệt và mức thẩm quyền; dùng trạng thái needs_customer_confirmation cho các quyết định vượt quá thẩm quyền.
Tự đặt tên bằng VLM	Không được dùng làm nguồn sự thật.	Chỉ sinh mô tả ứng viên, chọn từ danh sách lớp chuẩn hoặc đề xuất lớp mới. Không ghi đè canonical name tự động.
Các thay đổi trên không yêu cầu đổi ngay mô hình phát hiện hay phân vùng. Đây là sửa schema và quyền ra quyết định để pipeline không biến một dự đoán của AI thành nhãn chuẩn mà không có dấu vết.
3. Trả lời 12 câu hỏi ở §1.7
Câu 1 — Class Card tối thiểu cần có trường gì?
Trả lời ngắn: Cần một hồ sơ định nghĩa lớp có thể kiểm toán, không chỉ gồm tên, prompt và ảnh mẫu.
Tôi đề xuất các nhóm trường sau:
- Định danh: class_id bất biến, canonical_name, status, definition_version.
- Định nghĩa hiện tượng: mô tả vật lý, đặc điểm nhìn thấy được, điều kiện bao gồm/loại trừ, các lớp dễ nhầm.
- Nghiệp vụ: quy tắc chấp nhận, mức độ nghiêm trọng nếu khách có quy định, phạm vi sản phẩm/đường kiểm tra áp dụng.
- Bằng chứng: anchors dương, ví dụ âm, ví dụ ranh giới, ảnh chưa rõ; nguồn và quyền sử dụng từng mẫu.
- Ngôn ngữ: từ đồng nghĩa được duyệt, thuật ngữ cấm hoặc dễ nhầm, mô tả dành cho người, prompt dành cho từng model.
- Annotation: định nghĩa vùng cần đánh dấu, loại hình học được phép, quy tắc box/mask/OBB, trường hợp không thể kết luận.
- Quản trị: người đề xuất, người duyệt, ngày hiệu lực, lịch sử thay đổi, lý do thay đổi và các phiên bản model/anchors liên quan.
Lý do: ISO 8785 cung cấp thuật ngữ và định nghĩa về các dạng không hoàn hảo bề mặt; nó là nguồn tham khảo thuật ngữ, không phải tiêu chuẩn nghiệm thu cho mọi loại cáp. CVAT cũng hỗ trợ đưa specification/hướng dẫn trực tiếp vào giao diện gán nhãn. 

Terms, definitions and parameters
+1



Nguồn: ISO 8785:1998, Geometrical Product Specification (GPS) — Surface imperfections — Terms, definitions and parameters (được ISO xác nhận còn hiệu lực năm 2025), ISO; CVAT, Specification for annotators, tài liệu sản phẩm, CVAT Docs.
Mức chắc chắn: Cao về cấu trúc quản trị và truy vết được đề xuất; trung bình về các trường nghiệp vụ cụ thể vì phải tùy sản phẩm và tiêu chuẩn khách hàng.
Câu 2 — Ai định nghĩa, theo thứ tự nào? Nếu khách không có chuyên gia thì sao?
Trả lời ngắn: Dùng quy trình hai nhánh: khám phá có kiểm soát khi chưa biết lớp, rồi phê duyệt định nghĩa trước khi dùng lớp đó để tạo nhãn chính thức.
Không nhất thiết phải có chuyên gia ngay ở bước đầu tiên. Nhưng nếu không có chuyên gia, phải hạn chế tuyên bố về độ tin cậy.
Quy trình tối thiểu:
1. Khám phá: hệ thống gom các vùng nghi ngờ hoặc người phụ trách chọn ví dụ; AI mô tả các điểm khác biệt có thể quan sát.
2. Xác minh hiện tượng: người phụ trách dự án và đại diện khách xem các ví dụ dương, âm, ranh giới.
3. Đặt tên tạm: tạo candidate_class_id, định nghĩa tạm và danh sách thuật ngữ ứng viên.
4. Xác nhận quy tắc nghiệp vụ: khách xác nhận hiện tượng nào được tính là lỗi, hoặc ghi rõ chưa có tiêu chuẩn.
5. Phê duyệt Class Card: khóa phiên bản dùng cho một đợt annotation.
6. Rà soát lại: nếu phát hiện trường hợp mâu thuẫn, mở phiên bản mới thay vì âm thầm đổi nghĩa lớp cũ.
Nếu khách không có chuyên gia, người duyệt có thể xác nhận cách nhóm và quy tắc vận hành nội bộ, nhưng không nên tự xác nhận những kết luận kỹ thuật vượt quá năng lực của họ.
Nguồn: CVAT, Consensus-based annotation (tài liệu hiện hành), cho thấy annotation nhiều người có thể làm lộ các trường hợp bất đồng và cần bước giải quyết; nó không tự bảo đảm rằng người đa số đúng về chuyên môn. CVAT Docs. 

CVAT



Mức chắc chắn: Cao về nguyên tắc phân quyền và truy vết; trung bình về số lượng ảnh cần để khách xác nhận.
Câu 3 — Có nên tách tên lớp, mức chấp nhận và bất đồng người?
Trả lời ngắn: Có. Đây là quyết định kiến trúc quan trọng nhất trong tài liệu.
Ví dụ một vùng có vật liệu bám trên dây:
- Người A gọi là deposit.
- Người B gọi là contamination.
- Người C nói hiện tượng có tồn tại nhưng nằm trong giới hạn chấp nhận.
Không nên ép thành một nhãn duy nhất. Lưu riêng:
1. Hiện tượng quan sát: surface_deposit (tên ví dụ, chưa phải nhãn đã được khách duyệt).
2. Thuộc tính quan sát: màu, vị trí, độ phủ, hình dạng hoặc mức độ nhìn thấy nếu cần.
3. Quyết định chấp nhận: acceptable, nonconforming, uncertain, kèm quy tắc/tiêu chuẩn áp dụng.
4. Ý kiến người gán: nhãn họ chọn, lý do, độ chắc chắn nếu có, thời điểm và phiên bản rubric.
5. Quyết định phân xử: ai quyết định, theo căn cứ nào, có thay đổi Class Card hay không.
Nếu bất đồng chỉ nằm ở từ ngữ, có thể chuẩn hóa thuật ngữ. Nếu bất đồng nằm ở việc có chấp nhận hay không, đó là bất đồng về tiêu chuẩn nghiệp vụ và phải được giải quyết ở tầng khác.
Nguồn: ISO 9000 có thuật ngữ quản lý chất lượng, nhưng trong câu trả lời này tôi không dùng nó để khẳng định một quy tắc nghiệm thu cụ thể cho cáp; quy tắc đó phải đến từ khách hàng hoặc tiêu chuẩn sản phẩm có liên quan. Với việc lưu bất đồng annotation, CVAT mô tả consensus và bước rà soát các trường hợp không đồng nhất. CVAT Consensus.
Mức chắc chắn: Cao về việc nên tách dữ liệu; các định nghĩa chấp nhận cụ thể phụ thuộc khách hàng.
Câu 4 — Chuẩn hóa từ đồng nghĩa thế nào để không gộp nhầm hiện tượng?
Trả lời ngắn: Dùng từ điển có kiểm soát + ánh xạ được duyệt, không dùng text embedding hay LLM làm quyết định cuối cùng.
Một bảng từ vựng nên có các loại quan hệ riêng:
- exact_synonym: cùng nghĩa trong phạm vi định nghĩa đã thống nhất.
- preferred_term: thuật ngữ được ưu tiên hiển thị.
- related_term: liên quan nhưng không đồng nghĩa.
- broader_term / narrower_term: khái niệm rộng hơn hoặc hẹp hơn.
- ambiguous_term: từ dễ chỉ nhiều hiện tượng.
- customer_specific_term: từ riêng của một khách, không tự động dùng cho khách khác.
Ví dụ deposit và contamination có thể gần nghĩa trong một ngữ cảnh, nhưng không nên mặc định là đồng nghĩa. Một từ có thể mô tả vật liệu bám, từ kia mô tả trạng thái nhiễm bẩn rộng hơn.
Quy tắc an toàn: LLM hoặc text embedding chỉ đề xuất ánh xạ; người có thẩm quyền duyệt từng quan hệ. Khi không chắc, giữ hai thuật ngữ riêng và đánh dấu related_term thay vì gộp.
Nguồn: ISO 8785:1998 là tài liệu tham khảo có kiểm chứng cho thuật ngữ về khuyết tật bề mặt, ISO. Tôi chưa xác minh được một ontology công khai duy nhất đủ bao quát các loại lỗi cáp và quy tắc nghiệm thu khác nhau của mọi khách hàng.
Mức chắc chắn: Cao về việc không tự động gộp từ gần nghĩa; trung bình về schema thuật ngữ đề xuất; thấp về tính đầy đủ của ontology chung cho mọi loại cáp.
Câu 5 — “Type, anchors, prompts” nên hiểu thế nào theo từng model?
Trả lời ngắn: Bảng trong tài liệu đúng về hướng tổng thể, nhưng type cần đổi tên và prompt phải gắn với đúng model tiêu thụ nó.
Bước	Thành phần	Input chính	Output	Vai trò của Class Card
Có bất thường không	DINOv2/PatchCore	Ảnh tốt tham chiếu, đặc trưng hình ảnh	Điểm bất thường, heatmap	Không dùng canonical name để ra quyết định nếu mô hình không đọc chữ
Ở đâu	Qwen-VL	Ảnh + chỉ dẫn định vị	Box/point	Dùng mô tả nhiệm vụ định vị; không coi đây là lớp đã xác nhận
Vẽ mask	SAM 3	Ảnh + box/point prompt	Mask	Cần quy tắc annotation và tiêu chí kiểm tra hình học
Lỗi gì	DINOv2 + anchors	Crop vùng + anchors đã duyệt	Top-k lớp chuẩn	Dùng class_id, anchor ID và phiên bản lớp
Lỗi gì — nhánh chữ	CLIP-family	Ảnh vùng + prompt văn bản	Điểm ảnh–chữ	Dùng prompt theo lớp; phải benchmark trên dữ liệu khách
Chuẩn hóa tên	Bảng từ vựng + LLM tùy chọn	Tên tự do + danh sách thuật ngữ	Ánh xạ ứng viên	Chỉ đề xuất, không tự phê duyệt
Lý do: DINOv2 + anchors đo tương đồng giữa các biểu diễn ảnh; nó không tự đọc ý nghĩa của từ trong Class Card. CLIP-family có cơ chế so sánh ảnh–văn bản, nhưng điều đó không bảo đảm hiểu đúng thuật ngữ công nghiệp của khách.
Nguồn: DINOv2, Learning Robust Visual Features without Supervision (2023), arXiv; AnomalyCLIP, Object-agnostic Prompt Learning for Zero-shot Anomaly Detection (2023), arXiv.
Mức chắc chắn: Cao về phân biệt đầu vào ảnh/anchors với đầu vào văn bản; trung bình về hiệu quả thực tế của nhánh CLIP cho lỗi cáp.
Câu 6 — Làm thế nào cải thiện VLM 2B/4B đặt tên lỗi?
Trả lời ngắn: Nên thử các cách giảm tự do sinh tên trước khi thử fine-tune. Tuy nhiên, dữ liệu hiện tại không chứng minh kỹ thuật nào sẽ khắc phục hoàn toàn thất bại đã đo.
Ưu tiên theo chi phí và khả năng kiểm soát:
1. Crop đúng vùng nghi lỗi: tránh hỏi model về cả ảnh khi vùng lỗi nhỏ.
2. Danh sách lớp đóng + lựa chọn “khác/không rõ”: yêu cầu chọn trong các tên đã được duyệt, thay vì tự nghĩ tên.
3. Đưa ví dụ ảnh đã duyệt vào ngữ cảnh: nếu model và giao diện hỗ trợ ảnh mẫu; đánh giá xem kết quả có cải thiện trên mẫu giữ riêng không.
4. Structured output: ép đầu ra theo schema như candidate_class_id, evidence, uncertainty_reason; điều này cải thiện tính nhất quán định dạng, không tự làm tăng độ đúng thị giác.
5. LoRA/fine-tune nhẹ: chỉ cân nhắc khi đã có đủ nhãn khách được xác nhận và phép đánh giá độc lập; với một người duyệt và GPU 6 GB, đây không phải bước đầu tiên.
Tài liệu hiện tại đã ghi nhận Qwen 2B/4B tự đặt tên trên ảnh khách không dùng được; vì vậy, không nên tiếp tục coi prompt tự do là nhánh chính. Có thể thử câu hỏi trắc nghiệm và ảnh mẫu như thí nghiệm phụ, nhưng phải đo lại.
Model phù hợp hơn? Không đủ bằng chứng trong tài liệu để chỉ định một model mở cụ thể tốt hơn Qwen3-VL 2B/4B cho đặt tên lỗi cáp trên GPU 6 GB. Lựa chọn model cần benchmark theo phiên bản, lượng VRAM thực tế, độ trễ và chất lượng trên tập khách đã duyệt.
Nguồn: Qwen3-VL (tài liệu/repository chính thức), GitHub; Structured Outputs của OpenAI mô tả việc ràng buộc định dạng đầu ra nhưng không chứng minh độ đúng nhận dạng hình ảnh, OpenAI Docs.
Mức chắc chắn: Cao về ưu tiên đầu ra có cấu trúc và danh sách đóng; trung bình về few-shot ảnh mẫu; thấp về model nào sẽ tốt nhất nếu chưa benchmark.
Câu 7 — Cần bao nhiêu anchors mỗi lớp? Chọn thế nào?
Trả lời ngắn: Không có số anchors tối thiểu phổ quát. Kết quả đã đo trong tài liệu dự án là bằng chứng trực tiếp tốt nhất cho quyết định hiện tại: top-1 macro tăng từ 0,36 ở K=1 lên 0,53 ở K=5 và 0,71 khi dùng tất cả; top-3 lần lượt có kết quả tốt hơn top-1. Nhưng đây là kết quả trên dataset cáp công khai, không bảo đảm tái hiện trên khách khác. Pasted markdown.md

Khuyến nghị:
- Dùng 5 anchors/lớp làm mục tiêu khởi đầu, không coi là ngưỡng đủ tin cậy.
- Chọn mỗi anchor từ một lỗi vật lý khác nhau khi có thể.
- Bao phủ biến thể quan sát được: hình dạng, kích thước, vị trí, ánh sáng và mức độ rõ.
- Không chọn toàn bộ anchors từ những khung gần trùng của một sự kiện.
- Lưu anchor âm và trường hợp dễ nhầm, nhưng không đưa chúng vào prototype dương của lớp.
- Khi một lớp có nhiều kiểu hình ảnh khác nhau, cân nhắc nhiều prototype; chỉ tách prototype khi có bằng chứng về các nhóm biến thể ổn định, không chỉ vì clustering tạo ra nhiều cụm.
Nguồn: Kết quả thử anchors nội bộ trong LVL-CONS-034; DINOv2 (2023), arXiv:2304.07193. MVTec AD (Bergmann et al., CVPR 2019) là benchmark anomaly detection công nghiệp có mask chính xác, nhưng không trực tiếp chứng minh rằng 5 anchors là số tối ưu cho phân lớp lỗi cáp. CVPR Open Access.
Mức chắc chắn: Cao về kết quả nội bộ được báo cáo; trung bình về quy tắc đa dạng anchors; thấp về số tối thiểu phổ quát.
Câu 8 — Khi vùng không giống anchors nào, khi nào tạo lớp mới?
Trả lời ngắn: Không nên đặt ngưỡng “lớp mới” chỉ dựa trên cosine thấp. Dùng trạng thái possible_new_class để mở một quy trình rà soát, không tự động tạo lớp.
Quy trình đề xuất:
1. Không khớp anchors: ghi nhận possible_new_class; cũng xem xét vùng kém chất lượng, ánh sáng khác, mask sai hoặc biến thể chưa có trong anchors.
2. Gom nhóm ứng viên: dùng embedding để nhóm các vùng có biểu hiện tương tự; đây là bước giảm tải rà soát, không phải kết luận taxonomy.
3. Kiểm tra ví dụ đại diện: người duyệt xem ảnh dương, âm, ranh giới và các cụm lân cận.
4. Quyết định: lớp mới, biến thể của lớp cũ, hiện tượng chấp nhận được, hoặc chưa rõ.
5. Tạo Class Card: chỉ sau khi đã có định nghĩa và thẩm quyền phê duyệt phù hợp.
6. Đánh giá lại: khi thêm lớp hoặc thay đổi định nghĩa, tạo phiên bản mới cho bộ anchors và cấu hình phân lớp.
Các bài toán open-set recognition nghiên cứu cách xử lý những trường hợp chưa thuộc các lớp đã biết; nhưng ngưỡng tối ưu và mức độ tin cậy phụ thuộc dữ liệu và mô hình. 

IEEE Xplore
+1



Nguồn: Gao, Yang & Li, A Survey on Open Set Recognition (2022), DOI 10.13232/j.cnki.jnju.2022.01.012; IEEE conference record.
Mức chắc chắn: Cao về việc phải xử lý lớp chưa biết riêng; trung bình về quy trình gom cụm; thấp về một ngưỡng cosine cố định cho mọi khách.
Câu 9 — Dataset công khai CC BY-NC-SA 4.0 được dùng đến đâu?
Trả lời ngắn: Theo ràng buộc của dự án, giữ dataset đó trong nghiên cứu nội bộ và không đưa ảnh, embedding hay model huấn luyện trên dữ liệu này vào sản phẩm khách. Đây là lựa chọn quản trị thận trọng, không phải kết luận pháp lý rằng mọi loại sử dụng embedding hoặc trọng số đều bị cấm trong mọi trường hợp.
Giấy phép CC BY-NC-SA 4.0 có điều khoản hạn chế sử dụng thương mại và yêu cầu ShareAlike đối với một số dạng adapted material. Tuy nhiên, cách áp dụng giấy phép với trọng số mô hình, embedding hoặc một pipeline có nhiều thành phần có thể phụ thuộc tình huống cụ thể và luật liên quan; trang Creative Commons cũng lưu ý họ không cung cấp tư vấn pháp lý. 

Creative Commons
+1



Phạm vi sử dụng tôi đề xuất:
- Dùng tên 7 lớp và mô tả chữ như tài liệu tham khảo nội bộ để kiểm tra quy trình Class Card.
- Dùng ảnh và nhãn dataset để nghiên cứu nội bộ theo giấy phép, nếu các điều kiện liên quan được đáp ứng.
- Không dùng anchors từ dataset đó làm anchors cho khách.
- Không dùng embedding được trích từ ảnh công khai làm prototype trong sản phẩm khách.
- Không chuyển trọng số được huấn luyện trên dữ liệu đó vào sản phẩm thương mại nếu chưa có đánh giá pháp lý phù hợp.
- Lưu nguồn và giấy phép cho từng asset; không giả định rằng chỉ cần bỏ ảnh gốc là mọi hạn chế đã biến mất.
Nguồn: Creative Commons, Attribution-NonCommercial-ShareAlike 4.0 International — Legal Code, CC BY-NC-SA 4.0.
Mức chắc chắn: Cao về điều khoản NonCommercial và ShareAlike của giấy phép; thấp–trung bình về kết luận pháp lý đối với từng dạng embedding/trọng số cụ thể.
Câu 10 — Pipeline Qwen → SAM 3 → gợi ý tên: thứ tự có hợp lý không?
Trả lời ngắn: Có, nhưng cần giữ riêng vùng ứng viên, mask được kiểm tra và nhãn lớp được xác nhận. Với kết quả nội bộ hiện có, box là điểm bắt đầu tốt hơn point cho SAM 3.
Pipeline đề xuất:
1. Bộ phát hiện bất thường hoặc Qwen tạo vùng nghi ngờ.
2. Kiểm tra vùng có đủ bằng chứng thị giác để tiếp tục hay không.
3. SAM 3 nhận box và tạo mask; không tự coi mask là chính xác chỉ vì đã được tạo.
4. Gợi ý lớp trên vùng đã định vị. Với nhánh anchors, thử cả crop/box và mask-derived crop theo thiết kế đã kiểm chứng.
5. Người duyệt xác nhận hoặc sửa hình học, lớp và trạng thái chấp nhận.
6. Lưu lịch sử chỉnh sửa để làm dữ liệu cho bước huấn luyện riêng của dự án.
Nên gợi ý tên trên mask hay box? Không có câu trả lời chung. Box giữ ngữ cảnh xung quanh; mask có thể tập trung vào hiện tượng nhưng nếu mask sai hoặc quá mảnh thì làm mất tín hiệu. Vì vậy, nên giữ nhánh crop/box làm baseline và kiểm tra nhánh mask như một lựa chọn phụ.
Kết quả SAM 3 được nêu trong tài liệu cho thấy box chuyên gia tốt hơn point ở các phép thử đã chạy. Đây là bằng chứng nội bộ cho lựa chọn khởi đầu, không phải định luật cho mọi dữ liệu khách. Pasted markdown.md

Nguồn: Kết quả SAM 3 và anchors trong LVL-CONS-034; tài liệu CVAT về annotation specification, CVAT Docs.
Mức chắc chắn: Cao về việc cần người duyệt và lưu riêng các bước; trung bình về lựa chọn box/mask cho phân lớp ở khách mới.
Câu 11 — Đánh giá chất lượng đặt tên khi chưa có gold chuyên gia
Trả lời ngắn: Có thể đo chất lượng của quy trình gán nhãn và mức nhất quán, nhưng không thể suy ra độ đúng chuyên môn tuyệt đối chỉ từ sự đồng thuận của người duyệt không chuyên.
Tôi đề xuất đo năm nhóm:
Nhóm	Chỉ số / bằng chứng
Gợi ý lớp	Top-1/top-3 trên một tập được người có thẩm quyền xác nhận; nếu chưa có, chỉ báo mức phù hợp do người duyệt đánh giá, không gọi là expert accuracy.
Khả năng từ chối	Tỷ lệ uncertain, possible_new_class, và tỷ lệ vùng cần người can thiệp.
Tính nhất quán	Người duyệt gán lại một phần mẫu sau một khoảng thời gian; đo mức đổi nhãn.
Đồng thuận	Hai người gán độc lập một tập con nếu có thể; báo tỷ lệ đồng thuận và loại bất đồng, không chỉ một con số tổng.
Tính ổn định taxonomy	Tần suất đổi tên, gộp/tách lớp và sửa định nghĩa qua các phiên bản.
Cỡ mẫu tối thiểu: Không có một con số duy nhất phù hợp mọi mục tiêu. Với pilot nhỏ, có thể bắt đầu bằng khoảng 50–100 vùng được chọn có chủ đích để phát hiện vấn đề quy trình, nhưng mẫu này không tự động đủ để ước lượng chính xác hiệu năng cho từng lớp. Cỡ mẫu cần dựa vào độ hiếm lớp, mức sai số chấp nhận được và việc các mẫu có độc lập hay thuộc cùng một lỗi vật lý.
Nếu chỉ có một người duyệt, hãy dùng một tập lặp lại để đo độ nhất quán nội bộ, nhưng không gọi đó là đồng thuận giữa chuyên gia.
Nguồn: CVAT, Consensus-based annotation, mô tả việc gán lặp, hợp nhất và rà soát các vùng bất đồng. CVAT Docs.
Mức chắc chắn: Cao về việc phải phân biệt nhất quán với độ đúng; trung bình về quy mô pilot 50–100 vùng.
Câu 12 — Thứ tự triển khai với một GPU 6 GB và một người duyệt
Trả lời ngắn: Bắt đầu bằng schema và quy trình phê duyệt, không bắt đầu bằng việc chọn thêm model.
Thứ tự ưu tiên:
1. Chốt schema Class Card và ba tầng dữ liệu.
2. Chốt vai trò người duyệt và các quyết định cần khách xác nhận.
3. Kiểm tra chất lượng thư mục Good/Anomaly và ghi nhận nhãn đáng nghi.
4. Tạo nhóm vùng ứng viên bằng pipeline hiện có; không yêu cầu Qwen tự đặt tên.
5. Lập danh sách hiện tượng ứng viên, gom cụm nếu có ích, nhưng không coi cụm là lớp chính thức.
6. Tạo Class Card tạm, kèm ảnh dương/âm/ranh giới.
7. Cho khách xác nhận định nghĩa và tiêu chuẩn chấp nhận.
8. Thu thập anchors đa dạng từ dữ liệu khách đã được duyệt.
9. Chạy baseline DINOv2 + anchors; benchmark CLIP-family hoặc VLM chỉ sau khi baseline và quy trình đánh giá đã ổn định.
10. Kiểm tra trên tập giữ riêng, sau đó mới cho hệ thống tạo nháp annotation có người duyệt.
Câu hỏi phải hỏi khách/trưởng dự án trước khi tiếp tục:
- “Anomaly” có nghĩa là bất thường về hình ảnh hay không phù hợp theo tiêu chuẩn sản phẩm?
- Ai có thẩm quyền xác nhận một hiện tượng là lỗi kỹ thuật?
- Có tiêu chuẩn, tài liệu QC hoặc mẫu giới hạn chấp nhận/không chấp nhận không?
- Một ảnh có nhiều hiện tượng thì gán nhiều lớp hay chỉ lớp chính?
- Có chấp nhận nhãn uncertain và possible_new_class trong quy trình sản xuất không?
- Ai được quyền đổi định nghĩa lớp và ai duyệt phiên bản mới?
- Dữ liệu, anchors và mô hình của từng khách có bị ràng buộc về lưu trữ, chia sẻ hoặc huấn luyện không?
Nguồn: Thứ tự triển khai là khuyến nghị dựa trên ràng buộc và kết quả thử nghiệm ghi trong LVL-CONS-034; chưa có nguồn bên ngoài nào chứng minh đây là trình tự tối ưu phổ quát.
Mức chắc chắn: Cao về thứ tự giảm rủi ro; trung bình về lịch triển khai cụ thể.
4. Thiết kế cuối đề xuất: LVL Class Card v1.0
4.1. Mẫu Class Card
Đề xuất dùng một hồ sơ có phiên bản, với class_id bất biến. Tên hiển thị có thể thay đổi; ID không được tái sử dụng cho một hiện tượng khác.
Class Card — mẫu minh họa
Draft

Ví dụ giả định: vật liệu bám trên bề mặt cáp. Chưa phải định nghĩa kỹ thuật đã được khách phê duyệt.

A. Định danh và định nghĩa
class_id
SURF-DEP-001
canonical_name
Surface deposit — tên tạm
phenomenon_definition
Vật liệu có vẻ bám hoặc tích tụ trên bề mặt cáp, phân biệt với cấu trúc kim loại của dây. Cần xác nhận phạm vi vật liệu và các trường hợp loại trừ.
include_criteria / exclude_criteria
Ghi rõ dấu hiệu quan sát được để bao gồm; ghi riêng các trường hợp như bóng phản chiếu, đổi màu, rỉ sét hoặc cấu trúc dây bị biến dạng nếu chúng thuộc lớp khác.

B. Ngôn ngữ và quan hệ lớp
preferred_term
Tên chuẩn được dùng trong báo cáo và dữ liệu huấn luyện.
approved_synonyms
Chỉ chứa các từ đã được xác nhận là đồng nghĩa trong phạm vi định nghĩa.
related_terms / confusable_classes
Ví dụ: contamination, discoloration, corrosion — quan hệ phải được người duyệt xác nhận, không tự động gộp.

C. Bằng chứng thị giác
positive_anchors[]
Mỗi anchor có ID, ảnh/crop, mask hoặc box nếu có, nguồn, lỗi vật lý hoặc sự kiện, biến thể, người duyệt và trạng thái.
negative_examples[]
Các trường hợp dễ nhầm nhưng không thuộc lớp.
boundary_examples[]
Các trường hợp chưa thể quyết định nếu thiếu tiêu chuẩn hoặc thêm ngữ cảnh.

D. Tiêu chuẩn nghiệp vụ và annotation
acceptance_rule
unknown cho đến khi khách xác nhận; không suy ra tiêu chuẩn nghiệm thu từ tên lớp.
severity_rule
Chỉ định nghĩa khi có căn cứ nghiệp vụ.
annotation_rule
Định nghĩa vùng cần đánh dấu, trường hợp nhiều lỗi chồng nhau, hình học được phép và trường hợp không thể vẽ mask đáng tin.

E. Model và quản trị
localization_prompt
Chỉ dẫn cho model tìm vùng; không phải định nghĩa lớp.
text_model_prompts[]
Các mô tả riêng cho model có khả năng so ảnh–văn bản.
definition_version / anchor_set_version / prompt_version
Quản lý riêng để phân biệt thay đổi ngữ nghĩa với thay đổi kỹ thuật.
proposed_by / approved_by / effective_at / change_log
Ghi rõ ai đề xuất, ai duyệt, thời điểm hiệu lực và lý do sửa đổi.
status
candidate → provisional → approved → deprecated.

Nguyên tắc quan trọng: một Class Card có thể được tạo ở trạng thái candidate mà chưa có chuyên gia, nhưng không được tự chuyển sang approved chỉ vì model gợi ý nhất quán hoặc người duyệt không chuyên đã đồng ý với AI.
4.2. Luồng Stage 0 đến annotation
#chatgpt-mermaid-_r_1hm_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_1hm_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_1hm_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_1hm_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-_r_1hm_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_1hm_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_1hm_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_1hm_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_1hm_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_1hm_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-_r_1hm_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-_r_1hm_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_1hm_ p{margin:0;}#chatgpt-mermaid-_r_1hm_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ .cluster-label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ .cluster-label span{color:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_1hm_ .label text,#chatgpt-mermaid-_r_1hm_ span{fill:rgb(13, 13, 13);color:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ .node rect,#chatgpt-mermaid-_r_1hm_ .node circle,#chatgpt-mermaid-_r_1hm_ .node ellipse,#chatgpt-mermaid-_r_1hm_ .node polygon,#chatgpt-mermaid-_r_1hm_ .node path{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .rough-node .label text,#chatgpt-mermaid-_r_1hm_ .node .label text,#chatgpt-mermaid-_r_1hm_ .image-shape .label,#chatgpt-mermaid-_r_1hm_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_1hm_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .rough-node .label,#chatgpt-mermaid-_r_1hm_ .node .label,#chatgpt-mermaid-_r_1hm_ .image-shape .label,#chatgpt-mermaid-_r_1hm_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_1hm_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_1hm_ .root .anchor path{fill:rgb(143, 143, 143)!important;stroke-width:0;stroke:rgb(143, 143, 143);}#chatgpt-mermaid-_r_1hm_ .arrowheadPath{fill:rgb(143, 143, 143);}#chatgpt-mermaid-_r_1hm_ .edgePath .path{stroke:rgb(143, 143, 143);stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .flowchart-link{stroke:rgb(143, 143, 143);fill:none;}#chatgpt-mermaid-_r_1hm_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-_r_1hm_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-_r_1hm_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-_r_1hm_ .labelBkg{background-color:rgba(252, 252, 252, 0.5);}#chatgpt-mermaid-_r_1hm_ .cluster rect{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .cluster text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ .cluster span{color:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(243, 243, 243);border:1px solid rgba(0, 0, 0, 0.1);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_1hm_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-_r_1hm_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_1hm_ .icon-shape,#chatgpt-mermaid-_r_1hm_ .image-shape{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-_r_1hm_ .icon-shape p,#chatgpt-mermaid-_r_1hm_ .image-shape p{background-color:rgb(252, 252, 252);padding:2px;}#chatgpt-mermaid-_r_1hm_ .icon-shape .label rect,#chatgpt-mermaid-_r_1hm_ .image-shape .label rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-_r_1hm_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_1hm_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_1hm_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_1hm_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_1hm_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_1hm_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_1hm_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_1hm_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_1hm_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_1hm_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_1hm_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(0, 79, 153);}#chatgpt-mermaid-_r_1hm_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(0, 79, 153);}#chatgpt-mermaid-_r_1hm_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_1hm_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_1hm_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .node rect,#chatgpt-mermaid-_r_1hm_ .node circle,#chatgpt-mermaid-_r_1hm_ .node ellipse,#chatgpt-mermaid-_r_1hm_ .node polygon,#chatgpt-mermaid-_r_1hm_ .node path{fill:rgb(229, 243, 255);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_1hm_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_1hm_ .node.mermaid-decision .label-container{fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_1hm_ .edgePaths .flowchart-link{stroke:rgb(143, 143, 143);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_1hm_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-_r_1hm_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}Stage 0: Tiếp nhận dữ liệukháchGood / Anomaly + mô tảKiểm tra dữ liệu và quyền sửdụngGhi nhận nhãn đáng nghiTìm vùng nghi ngờDetector / Qwen-VLGom nhóm ứng viênEmbedding ảnh + rà soátĐề xuất mô tả và tên ứng viênAI hỗ trợ, không tự phê duyệtNgười phụ trách xem ví dụdương / âm / ranh giớiTạo Class Card candidateQuy tắc nghiệp vụ đãđược xác nhận?Provisional / UncertainChờ khách xác nhậnKhóa phiên bản Class Cardvà bộ anchors kháchQwen đề xuất boxSAM 3 tạo maskDINOv2 + anchorsgợi ý top-3 lớp chuẩnNgười duyệt sửavùng, lớp và trạng tháiLưu annotation + provenancevà lịch sử chỉnh sửaTạo tập đánh giá độc lậpvà đánh giá theo phiên bảnChưaRồi





Ở luồng này, gom cụm chỉ giúp phát hiện các nhóm ứng viên, không quyết định ontology. Tương tự, kết quả từ Qwen, SAM 3 hay DINOv2 đều là đầu ra máy cần được lưu đúng nguồn gốc và trạng thái duyệt.
4.3. Quy tắc cập nhật phiên bản
Thay đổi	Hành động
Sửa chính tả hoặc tên hiển thị, không đổi nghĩa	Tăng phiên bản metadata; giữ class_id.
Thêm từ đồng nghĩa đã xác nhận	Cập nhật từ điển; ghi lịch sử ánh xạ.
Thêm anchor mới nhưng định nghĩa không đổi	Tăng anchor_set_version; đánh giá lại hiệu năng phân lớp.
Thay prompt định vị hoặc prompt ảnh–chữ	Tăng phiên bản prompt; kiểm tra lại model tương ứng.
Đổi điều kiện bao gồm/loại trừ hoặc tiêu chuẩn chấp nhận	Tạo phiên bản định nghĩa mới; xác định các nhãn cũ có cần rà soát lại không.
Gộp hoặc tách lớp	Lưu quan hệ lớp cũ–mới và lịch sử chuyển đổi; không âm thầm đổi nghĩa ID cũ.
5. Thứ tự triển khai thực tế
Với một người duyệt, một GPU 6 GB và dữ liệu khách chưa có taxonomy, tôi sẽ ưu tiên như sau:
1. Giai đoạn A — Chốt quản trị: tạo schema Class Card, trạng thái phê duyệt, quyền thay đổi định nghĩa và từ điển thuật ngữ.
2. Giai đoạn B — Khám phá: dùng pipeline phát hiện hiện có để thu thập vùng ứng viên; chỉ dùng VLM để mô tả/đề xuất, không dùng tên tự do làm nhãn chính thức.
3. Giai đoạn C — Xác nhận lớp: người phụ trách và khách rà soát ảnh dương, âm, ranh giới; nếu không có chuyên gia, giữ trạng thái tạm thời và ghi rõ giới hạn.
4. Giai đoạn D — Tạo anchors: lấy các ví dụ đa dạng từ dữ liệu khách đã được duyệt; giữ riêng theo từng dự án, không dùng ảnh/embedding của dataset CC BY-NC-SA trong sản phẩm khách.
5. Giai đoạn E — Benchmark: dùng DINOv2 + anchors làm baseline đã có số đo; chỉ thử CLIP-family hoặc cải thiện VLM như nhánh so sánh có kiểm soát.
6. Giai đoạn F — Annotation bán tự động: Qwen đề xuất vùng → SAM 3 tạo mask → hệ thống gợi ý top-3 lớp chuẩn → người duyệt xác nhận. Chỉ huấn luyện model riêng khi có đủ nhãn đã được duyệt và có đánh giá độc lập.
6. Khuyến nghị cuối cùng
Tôi khuyến nghị phê duyệt LVL-CONS-034 theo hướng sửa kiến trúc Class Card trước khi tiếp tục mở rộng model. Quyết định nền tảng là tách hiện tượng vật lý, mức chấp nhận và ý kiến người gán nhãn; dùng H2 để khám phá ứng viên, H1 để phê duyệt lớp chính thức và H6 để quản trị dữ liệu. H4 nên là bảng thuật ngữ có kiểm soát, H5 là benchmark phụ, còn H3 chỉ phục vụ nghiên cứu nội bộ theo giới hạn giấy phép. Kết quả hiện tại ủng hộ việc ưu tiên anchors hơn tự đặt tên bằng VLM trên dữ liệu khách, nhưng chưa chứng minh anchors sẽ tự giải quyết vấn đề khác biệt miền hoặc thiếu tiêu chuẩn nghiệp vụ. Trước khi làm tiếp, cần xác nhận với khách ai có thẩm quyền định nghĩa lỗi, “anomaly” có đồng nghĩa với “không đạt chuẩn” hay không, và ai được quyền duyệt phiên bản Class Card. Nếu chưa trả lời được, hệ thống vẫn có thể tạo nhãn tạm thời có truy vết, nhưng không nên quảng bá chúng như ground truth chuyên gia hoặc tiêu chuẩn chất lượng đã được khách xác nhận.