Phản biện thiết kế FID-015 và đánh giá SAM 3 — Hydro / LineVue
Kết luận điều hành
Khuyến nghị: duyệt có điều kiện để chạy thử nghiệm, nhưng sửa protocol trước khi dùng Gold. Hai hướng A và B đều hợp lý; vấn đề chính không phải chọn một encoder “tốt nhất” trên lý thuyết, mà là tách được ba nguồn sai số:
1. Sai định vị: VLM không tìm đúng vùng lỗi.
2. Sai segmentation: SAM 3 nhận prompt nhưng vẽ mask sai.
3. Sai phân lớp: vùng lỗi đã được xác định, nhưng embedding không phân biệt đúng loại lỗi.
Kết quả thử khô bạn cung cấp cho thấy sai số prompt có thể ảnh hưởng lớn đến segmentation: box chuyên gia đạt mIoU 0,48, trong khi một điểm nhiễu đạt 0,16; thêm box vuông vào điểm đạt 0,41. Đây là kết quả nội bộ trên 8 lỗi có mask, không phải bằng chứng tổng quát về SAM 3. Tuy nhiên, nó đủ để yêu cầu đánh giá riêng chất lượng prompt trước khi quy lỗi cho model.
Tôi đồng ý với hướng dùng DINOv2 làm baseline cho gợi ý lớp, nhưng không đồng ý coi cosine prototype và ngưỡng uncertain là lời giải đã hoàn chỉnh. Cần benchmark theo lỗi vật lý, kiểm soát lượt chụp, đánh giá vùng oracle so với vùng SAM 3, và đo mức giảm công người duyệt.
Một giới hạn quan trọng của bằng chứng công khai: các nghiên cứu về few-shot classification, DINOv2, CLIP và open-set recognition cung cấp cơ sở để thiết kế thí nghiệm, nhưng không có nguồn nào trong số đó tự chứng minh phương pháp nào tốt nhất cho bảy lớp lỗi cáp của bạn. Điều đó phải được xác định trên dữ liệu Hydro bằng protocol đã khóa.
1. Phản biện §1.3 — gợi ý nhãn lớp từ ảnh mẫu
Điểm thiết kế	Đánh giá	Sửa đổi đề xuất
Prototype = trung bình embedding ảnh mẫu	Đúng để làm baseline, chưa đủ để kết luận tốt nhất	So sánh prototype, kNN và nhiều prototype/lớp bằng cùng split và cùng encoder
DINOv2-small làm encoder mặc định	Hợp lý vì kết quả anomaly hiện tại trên LineVue tốt, nhưng chưa đo phân lớp	Giữ DINOv2-small làm baseline; không dùng AUROC bất thường để suy ra accuracy phân lớp
Qwen3-VL vision encoder làm đối chứng	Cần làm rõ	Xác định chính xác checkpoint, cách lấy feature và phiên bản; embedding encoder không mặc nhiên là embedding phân lớp tốt
Crop + CLS hoặc trung bình patch trong mask	Đúng hướng, nhưng phải tách ảnh hưởng nền khỏi ảnh hưởng hình học	Thử crop có lề và mask pooling; kiểm tra nền và lượt chụp riêng
Chia 80% ảnh mẫu / 20% chọn tham số theo lỗi vật lý	Có nguy cơ chọn tham số quá khớp khi chỉ có 11 lỗi vật lý ở một số lớp	Dùng grouped split; toàn bộ frame của cùng lỗi vật lý phải nằm cùng partition. Giới hạn số lựa chọn và khóa cấu hình trước Gold
K = 1, 3, 5, 10, tất cả; 5 lần rút	Hợp lý nhưng cần định nghĩa	Mỗi mẫu phải đến từ một lỗi vật lý độc lập. Báo cả biến thiên giữa các lần rút và độ bất định theo lỗi
Top-1/top-3 macro và bootstrap theo lỗi	Đúng nhưng chưa đủ	Thêm confusion matrix, coverage–accuracy khi abstain, hiệu năng theo lượt chụp và hiệu năng trên từng lớp
“Gần prototype âm hơn” = không phải lỗi	Chưa an toàn	Không mặc định khoảng cách tới negative prototype là xác suất “không phải lỗi”. Cần tập âm có đại diện và hiệu chỉnh ngưỡng riêng
uncertain khi cosine thấp hoặc chênh top-1/top-2 nhỏ	Đúng ý tưởng, chưa đủ về calibration	Chọn ngưỡng trên tập chọn độc lập; báo coverage và selective accuracy. Không coi cosine là xác suất
Người duyệt xác nhận bằng một cú bấm	Mục tiêu UX hợp lý nhưng tuyên bố lợi ích còn sớm	Đo thời gian, tỷ lệ chấp nhận sai, tỷ lệ sửa và tỷ lệ bỏ qua gợi ý trong pilot
Vấn đề quan trọng nhất: ảnh mẫu phải độc lập theo lỗi vật lý
Trong dữ liệu của bạn, nhiều khung có thể chứa cùng một lỗi vật lý. Nếu một frame của lỗi xuất hiện trong ảnh mẫu, frame khác của cùng lỗi xuất hiện trong tập chọn, hệ thống có thể nhận ra cùng vết lỗi hoặc cùng cấu hình chụp thay vì học được đặc trưng chung của lớp.
Vì vậy, cần chia theo physical_defect_id, đồng thời kiểm tra liên hệ giữa lỗi vật lý, video và lượt chụp. Nếu một lỗi kéo dài qua nhiều lượt hoặc có các frame gần trùng, phải bảo đảm các frame liên quan không rơi vào hai partition khác nhau.
Một thay đổi nhỏ nhưng có giá trị cao
Tôi sẽ thêm baseline nearest-neighbor không cần học trước khi thử các phương án phức tạp:
- Prototype trung bình mỗi lớp.
- kNN tới từng ảnh mẫu.
- Nhiều prototype mỗi lớp.
- Cùng ba phương pháp trên với DINOv2-small.
Lý do: đây là phép so sánh trực tiếp để biết việc lấy trung bình có làm mất các kiểu hình thái khác nhau của cùng lớp hay không. Không cần huấn luyện một classifier mới để thực hiện bước đầu này.
Nghiên cứu Fabric defect classification using prototypical network of few-shot learning algorithm (Zhan, Zhou & Xu, 2022, Computers in Industry) cho thấy prototype-based few-shot learning đã được nghiên cứu trực tiếp cho phân loại lỗi vải, bao gồm dữ liệu mất cân bằng. Đây là tiền lệ gần với inspection công nghiệp, nhưng không phải bằng chứng rằng prototype trung bình sẽ thắng kNN trên cáp điện. 

ScienceDirect
+1



2. Phản biện §1.4 — đánh giá SAM 3 với prompt có nhiễu
Điểm thiết kế	Đánh giá	Sửa đổi đề xuất
G0: một điểm	Cần có làm baseline	Giữ, nhưng tách điểm trong mask và điểm ngoài mask
G1: box vuông quanh điểm	Hữu ích để đo tác động box	Định nghĩa cạnh box theo kích thước ảnh và vùng cáp; tránh box quá lớn chứa nhiều nền
G2: điểm + box	Đúng hướng	Giữ; so sánh với box chuyên gia và các prompt khác trên cùng lỗi
Điểm giữa mask chuyên gia rồi dịch Gaussian	Hữu ích cho kiểm soát sai số	Không dùng làm mô hình duy nhất của sai số VLM; phân phối Gaussian không nhất thiết giống lỗi định vị thực tế
Box chuyên gia xê dịch ±10%	Cần thiết	Báo theo độ lệch tâm, độ lệch kích thước và IoU box, không chỉ ghi một mức ±10%
Điểm VLM thật chỉ lấy điểm trúng lỗi	Có thiên lệch lạc quan	Chỉ báo là conditional-on-hit. Phải báo thêm tỷ lệ VLM trúng lỗi trên toàn bộ trường hợp
Tăng tập chọn lên 644 mask TRAIN	Khuyến nghị, có điều kiện	Dùng toàn bộ mask đủ điều kiện, nhưng chia theo lỗi vật lý và báo số lượng độc lập từng lớp
σ = 0,5 × độ dày mask	Hợp lý như một nhánh thử nghiệm	Định nghĩa “độ dày” rõ ràng và giới hạn điểm trong phạm vi ảnh; không mặc định đây là mô hình nhiễu thật
Chấm Gold một lần	Đúng về nguyên tắc	Khóa các mức nhiễu, metric, lựa chọn prompt và quy tắc tổng hợp trước khi mở Gold
SAM 3 là model promptable segmentation hỗ trợ text và visual prompts; tài liệu chính thức cũng mô tả prompt bằng exemplar và khả năng refine bằng các click tiếp theo. Điều này củng cố lý do đánh giá nhiều kiểu prompt thay vì giả định một điểm luôn đủ. Tuy nhiên, tài liệu của Meta không chứng minh rằng prompt nào tối ưu cho vết lỗi mảnh trên cáp của bạn. 

Meta AI
+2



Không nên chọn một giá trị σ duy nhất ngay lúc này
Tôi đồng ý dùng độ dày mask để xây dựng một nhánh nhiễu có tính đến hình học, nhưng cần phân biệt ba protocol:
- Nhiễu hình học có kiểm soát: điểm bắt đầu từ tâm mask rồi dịch theo một phân phối xác định. Dùng để đo độ nhạy của SAM 3.
- Nhiễu theo độ dày: độ lệch chuẩn tỷ lệ với độ dày cục bộ của mask. Dùng để kiểm tra xem độ nhạy có thay đổi với lỗi mảnh hay không.
- Prompt từ VLM thật: dùng toàn bộ đầu ra thực, kể cả trường hợp trúng và trượt. Dùng để đo hiệu năng end-to-end.
Điểm lấy đều bên trong mask chỉ là đối chứng oracle có điều kiện, không phải mô phỏng lỗi định vị. Nếu mọi điểm đều nằm trong mask, phép đo sẽ loại bỏ một phần quan trọng của sai số thực tế.
Một nghiên cứu đánh giá SAM 2 trên ảnh dưới nước cũng ghi nhận hiệu năng phụ thuộc loại prompt: box ground truth cho kết quả tốt trong khi point prompts có thể giảm chất lượng. Đây là bằng chứng gián tiếp rằng phải đánh giá theo prompt, nhưng khác domain và khác phiên bản model nên không thể lấy kết quả đó làm dự báo số liệu cho SAM 3 trên cáp. 

Hugging Face
+1



3. Trả lời 10 câu hỏi ở §1.6
Câu 1 — Prototype trung bình, kNN hay nhiều prototype/lớp?
Trả lời ngắn: Với K = 1–10, so sánh prototype và kNN trước; khi K lớn hơn, thêm nhiều prototype/lớp. Không có cơ sở để khẳng định một phương án luôn thắng.
Lý do
- K = 1: prototype trung bình không có lợi thế vì chỉ có một embedding mẫu. Nearest-neighbor là baseline tự nhiên.
- K = 3–10: prototype trung bình gọn, nhanh, ít nhạy với từng mẫu đơn lẻ; nhưng có thể làm mất các mode hình thái khác nhau.
- K = vài trăm: kNN tới mọi mẫu có thể giữ được các cụm hình thái, nhưng nhạy với mẫu nhiễu và chi phí truy vấn cao hơn. Nhiều prototype/lớp là thỏa hiệp: phân cụm mẫu trong từng lớp rồi so sánh với các tâm cụm.
Nghiên cứu về Prototypical Networks (Snell, Swersky & Zemel, NeurIPS 2017) thiết lập cơ sở cho việc đại diện mỗi lớp bằng một prototype trong few-shot classification. Nghiên cứu lỗi vải của Zhan và cộng sự (2022) cung cấp tiền lệ gần với bài toán công nghiệp. Cả hai không quyết định được phương án tốt nhất cho Hydro. 

ScienceDirect
+1



Khuyến nghị: benchmark 3 lựa chọn — prototype, kNN và 2–4 prototype/lớp — trên cùng split, cùng embedding. Chỉ tăng số prototype khi có bằng chứng cải thiện theo lỗi vật lý, không chỉ theo frame.
Mức chắc chắn: Cao về cách thiết kế so sánh; trung bình về phương án sẽ thắng.
Câu 2 — DINOv2, CLIP/AnomalyCLIP hay encoder VLM?
Trả lời ngắn: DINOv2-small là baseline hợp lý nhất cho thí nghiệm đầu tiên. CLIP và Qwen3-VL là đối chứng có giá trị; chưa có bằng chứng rằng chúng tốt hơn cho phân biệt bảy lớp lỗi cáp.
Lý do
- DINOv2 được thiết kế để học visual features tổng quát bằng tự giám sát và báo cáo khả năng chuyển giao trên nhiều tác vụ thị giác. Đây là lý do hợp lý để thử nó cho embedding vùng. 
  
  DOI
  +1
- CLIP học liên kết ảnh–văn bản, có lợi thế khi muốn sử dụng mô tả ngôn ngữ hoặc tên lớp mới. Nhưng khả năng zero-shot với từ ngữ không đồng nghĩa với khả năng phân biệt các lỗi cáp có hình thái gần nhau. 
  
  Proceedings of Machine Learning Research
  +1
- AnomalyCLIP được thiết kế cho phát hiện bất thường zero-shot và tập trung vào biểu diễn normality/abnormality, không phải trực tiếp tối ưu phân loại bảy loại lỗi có nhãn. 
  
  ICLR Proceedings
  +1
- Kết quả Qwen3-VL vision encoder + kNN trên LineVue mà bạn đưa ra đo phát hiện bất thường cấp ảnh, không đo phân lớp vùng. Vì vậy không được xếp hạng encoder phân lớp từ các AUROC đó.
Có nên thử DINOv2-base/large trên GPU 6 GB?
Tôi không khuyến nghị large ở vòng đầu. Base có thể là đối chứng sau khi small đã được benchmark. Việc inference có thể vừa bộ nhớ không đồng nghĩa việc chạy được toàn pipeline nhanh, ổn định hoặc hiệu quả hơn. Đo peak VRAM, thời gian mỗi vùng và accuracy theo lỗi trước khi quyết định.
Mức chắc chắn: Cao về việc không suy ra phân lớp từ AUROC anomaly; trung bình về lựa chọn encoder tốt nhất.
Câu 3 — Mask pooling, crop + CLS hay crop có lề?
Trả lời ngắn: Không chọn một cách duy nhất theo lý thuyết; so sánh ít nhất crop + CLS, crop + lề với mask pooling trên patch token.
Lý do
- Crop + CLS dễ triển khai nhưng có thể trộn thông tin nền và vật thể.
- Crop có lề giúp giữ cấu trúc xung quanh lỗi, có thể hữu ích cho lỗi mà ngữ cảnh cáp quan trọng; nhưng lề lớn cũng tăng nhiễm nền.
- Mask pooling chỉ tổng hợp patch token thuộc vùng mask, có tiềm năng giảm nền; nhưng patch token thường có receptive field lớn hơn một pixel, nên token nằm trong mask vẫn có thể chứa thông tin nền. Với mask mảnh, số patch được chọn có thể rất ít.
Thiết kế thử: E-crop với lề 0,25 và 0,5 lần cạnh box; E-mask trên cùng crop; thêm baseline crop không lề nếu khả thi. Khóa cùng backbone, cùng ảnh mẫu và cùng cách đánh giá.
Không có nguồn được dẫn ở đây chứng minh lề 0,25 hoặc 0,5 là tối ưu cho dây dẫn. Đây là các mức thử nghiệm do thiết kế của bạn đề xuất, không phải hằng số khoa học đã được xác lập.
Mức chắc chắn: Cao về nhu cầu ablation; thấp về phương án pooling sẽ thắng.
Câu 4 — Kiểm tra nhiễm nền/lượt chụp như thế nào?
Trả lời ngắn: Phải có kiểm tra chéo lượt chụp và một phép thử can thiệp nền; chỉ báo macro accuracy không đủ.
Các phép kiểm tra đề xuất
1. Cross-capture: ảnh mẫu và ảnh truy vấn phải đến từ các lượt chụp khác nhau khi dữ liệu cho phép.
2. Grouped evaluation: toàn bộ frame của cùng lỗi vật lý thuộc cùng partition; nếu nhiều lỗi chung một lượt chụp, báo thêm kết quả theo lượt.
3. Background intervention: che hoặc thay vùng nền nhưng giữ vùng lỗi; kiểm tra dự đoán có đổi lớp không.
4. Cable-only / background-only control: chạy đối chứng trên nền hoặc vùng cáp không chứa lỗi để phát hiện shortcut.
5. Confusion by capture: lập bảng nhầm lớp theo lượt chụp/cable để phát hiện mô hình gắn lớp với điều kiện chụp.
Các phép thử này là khuyến nghị phương pháp luận cho dataset của bạn; tôi không khẳng định đã có kết quả thực nghiệm nào chứng minh nhiễm nền đang xảy ra trong A. Tuy nhiên, vì dữ liệu video và các lượt chụp có tính tương quan, rủi ro đó đủ quan trọng để kiểm tra.
Mức chắc chắn: Cao về thiết kế kiểm soát; mức độ nhiễm nền thực tế hiện chưa biết.
Câu 5 — Đặt uncertain và phát hiện lớp mới như thế nào?
Trả lời ngắn: Dùng cả độ tương đồng và khoảng cách giữa top-1/top-2 làm tín hiệu, nhưng hiệu chỉnh ngưỡng trên tập chọn; không xem cosine là xác suất.
Lý do
Ngưỡng cosine cố định có thể thay đổi ý nghĩa giữa lớp, encoder và loại crop. Chênh lệch top-1/top-2 nhỏ báo hiệu mơ hồ giữa các lớp đã biết, trong khi khoảng cách xa mọi prototype có thể báo hiệu mẫu ngoài phân phối. Hai trường hợp này không giống nhau.
Open-set recognition nghiên cứu việc nhận diện lớp chưa thấy trong khi vẫn phân loại các lớp đã biết. Few-Shot Open-Set Recognition by Transformation Consistency (Jeong, Choi & Kim, CVPR 2021) là một nguồn liên quan trực tiếp đến kết hợp few-shot và từ chối lớp chưa biết. 

CVPR



Khuyến nghị thực hiện
- suggest: đủ điều kiện theo ngưỡng đã khóa.
- uncertain_known: có khả năng thuộc lớp đã biết nhưng không đủ tin cậy để gợi ý tự tin.
- possible_new_class: xa các lớp hiện có hoặc không khớp với bộ mẫu đã biết; đây chỉ là cờ để người xem xét, không tự tạo lớp mới.
- non_defect/unknown: chỉ khi có tập âm đủ đại diện và được hiệu chỉnh riêng; không suy ra chỉ từ việc “gần negative prototype”.
Chọn ngưỡng theo đường cong coverage–accuracy: tăng tỷ lệ mẫu được gợi ý thì độ chính xác trên phần được gợi ý thay đổi thế nào. Không đặt ngưỡng chỉ để đạt một tỷ lệ uncertain đẹp mắt.
Mức chắc chắn: Cao về protocol; trung bình về cách hiệu chỉnh tối ưu cho dữ liệu này.
Câu 6 — Top-1/top-3 macro và KTC theo lỗi đã đủ chưa?
Trả lời ngắn: Chưa. Đây là bộ chỉ số cốt lõi nhưng cần thêm hiệu năng khi từ chối gợi ý và thời gian người duyệt.
Bộ báo cáo tối thiểu
- Top-1 macro accuracy và top-3 accuracy.
- Confusion matrix và recall theo từng lớp.
- KTC bootstrap theo lỗi vật lý, không bootstrap frame độc lập.
- Coverage–accuracy theo ngưỡng uncertain.
- Kết quả theo lượt chụp/cable và theo K ảnh mẫu.
- So sánh oracle region với vùng do SAM 3 tạo.
Đo giảm công người duyệt trước pilot CVAT
Không thể khẳng định tiết kiệm thời gian chỉ từ accuracy. Trước pilot, có thể tính một ước lượng lý thuyết từ tỷ lệ top-1/top-3 đúng và giả định thời gian xác nhận/sửa từng trường hợp. Nhưng phải gắn nhãn đó là estimate, không phải measured productivity.
Sau đó chạy pilot có đối chứng trên các ảnh tương đương: một nhóm gán nhãn không có gợi ý, một nhóm có gợi ý. Đo thời gian, tỷ lệ sửa, tỷ lệ chấp nhận sai và chất lượng nhãn cuối cùng.
Mức chắc chắn: Cao.
Câu 7 — Làm thế nào giảm automation bias khi người duyệt thấy top-1/top-3?
Trả lời ngắn: Trong giai đoạn kiểm chứng, nên hiển thị top-3 theo cách không gây neo quá mạnh, không hiển thị cosine thô như thể đó là xác suất và có nút “không thuộc lớp nào”.
Thiết kế giao diện đề xuất
- Hiển thị nhãn gợi ý cùng chức năng xác nhận, sửa hoặc từ chối.
- Cho phép chọn “không có lớp phù hợp” và báo cáo tần suất sử dụng.
- Không tự động chấp nhận top-1 chỉ vì score cao.
- Với tập pilot, ngẫu nhiên hóa hoặc cân bằng thứ tự có/không có gợi ý để đo tác động của máy lên quyết định người.
- Lưu cả nhãn gợi ý ban đầu lẫn nhãn cuối của người duyệt.
Một nghiên cứu thực nghiệm về automation bias trong hỗ trợ quyết định (Kücking và cộng sự, 2024) đo xu hướng đồng ý với khuyến nghị AI sai và cho thấy lợi ích cảm nhận của hệ thống có thể liên quan đến tỷ lệ đồng ý sai. Đây là bằng chứng từ hỗ trợ quyết định y tế, không phải nghiên cứu trực tiếp về gán nhãn công nghiệp, nên chỉ dùng làm cơ sở cảnh báo. 

Sage Journals



Mức chắc chắn: Cao về việc cần đo chấp nhận sai; trung bình về giao diện tối ưu.
Câu 8 — Chuyển sang LineVue: cần bao nhiêu ảnh mẫu/lớp?
Trả lời ngắn: Chưa thể đưa ra con số cố định. Dùng đường cong hiệu năng theo K và chọn mẫu đa dạng theo lượt chụp, hình thái, độ lớn và độ rõ của lỗi.
Cách làm
- Bắt đầu với K = 1, 3, 5, 10 như đề xuất.
- Mỗi ảnh mẫu phải đại diện cho một lỗi vật lý khác nhau nếu có thể.
- Tránh chọn toàn bộ mẫu từ một lượt chụp hoặc một hình thái duy nhất.
- Báo hiệu năng theo từng lớp và theo lượt chụp.
- Chỉ tăng K khi đường cong cho thấy có lợi ích đáng kể hoặc các kiểu hình thái chưa được đại diện.
Với LineVue hiện chỉ có nhãn good/anomaly cấp ảnh và tên lớp chưa được xác lập, không thể lấy ngay các nhãn anomaly đó làm ground truth cho từng lớp lỗi. Cần người có chuyên môn đặt tên lớp và xác minh ví dụ trước khi xây support set.
Mức chắc chắn: Cao về cách chọn mẫu; chưa có cơ sở để tuyên bố một K tối thiểu đủ tin cậy.
Câu 9 — B: dùng toàn bộ 644 mask hay cân bằng ≤60 mask/lớp?
Trả lời ngắn: Dùng toàn bộ mask TRAIN đủ điều kiện cho đánh giá chính về độ phủ dữ liệu, nhưng báo thêm kết quả cân bằng theo lớp và theo lỗi vật lý. Không dùng một tập duy nhất để trả lời mọi câu hỏi.
Vì sao
644 mask không đồng nghĩa 644 lỗi vật lý độc lập. Một số lớp có nhiều mask hơn do nhiều frame hoặc nhiều lỗi được gán mask; nếu chia ngẫu nhiên theo mask, cùng lỗi có thể xuất hiện trong train và validation của prompt.
Nếu chọn tối đa 60 mask mỗi lớp, bạn có tập tương đối cân bằng, nhưng loại bỏ nhiều mask ở lớp spaced strand và giảm tính đại diện của phân bố tự nhiên. Macro average không tự sửa được rò rỉ hoặc thiếu đa dạng; nó chỉ cân bằng trọng số các lớp trong metric.
Khuyến nghị
1. Tập chính: toàn bộ mask TRAIN đủ điều kiện, chia theo lỗi vật lý.
2. Báo macro accuracy và per-class metrics.
3. Tập cân bằng ≤60 mask/lớp: dùng làm phân tích độ nhạy, không thay thế đánh giá chính.
4. Nếu một lớp chỉ có 11 lỗi vật lý độc lập, báo rõ độ bất định; không diễn giải số lượng frame/mask lớn như số mẫu độc lập lớn.
Mức chắc chắn: Cao.
Câu 10 — Mô phỏng nhiễu SAM 3: theo box, theo độ dày hay điểm đều trong mask?
Trả lời ngắn: Không chọn duy nhất một. Dùng nhiễu theo box làm benchmark hình học, nhiễu theo độ dày làm phân tích độ nhạy với hình thái, và prompt VLM thật làm đánh giá end-to-end.
Nhánh	Mục tiêu	Giới hạn
Gaussian theo cạnh box	Đo độ nhạy với sai lệch tọa độ theo kích thước vùng	Không mô phỏng tốt vết rất mảnh khi box chứa nhiều nền
Gaussian theo độ dày mask	Kiểm tra ảnh hưởng độ mảnh của lỗi	Độ dày mask chưa chắc phản ánh sai số của VLM
Điểm lấy đều bên trong mask	Đo hiệu năng có điều kiện khi prompt chắc chắn trúng lỗi	Là oracle, không phải mô phỏng lỗi thực tế
Điểm/box từ VLM thật	Đo pipeline thực tế	Phải tính cả trường hợp không trúng lỗi
Nghiên cứu về đánh giá SAM có sử dụng các protocol prompt không lặp và lặp, trong đó điểm tiếp theo có thể được chọn dựa trên vùng sai của mask hiện tại. Đây là cơ sở để phân biệt đánh giá prompt ban đầu với đánh giá tương tác sửa mask. 

PMC



Đề xuất cho σ theo độ dày: giữ như một nhánh phụ, không thay thế nhánh Gaussian theo box. Với lỗi dài/mảnh, cần định nghĩa độ dày từ distance transform và kiểm tra phân phối điểm nằm trong/ngoài mask. Không điều chỉnh σ dựa trên kết quả Gold.
Mức chắc chắn: Cao về việc cần tách các loại nhiễu; trung bình về mức nhiễu nào gần với VLM thật nhất.
4. Protocol thực nghiệm tôi đề nghị chốt trước khi chạy
Để tránh thí nghiệm phình to trên một GPU 6 GB, tôi sẽ chia thành ba đợt.
A1
Baseline phân lớp — chi phí thấp
DINOv2-small; prototype và kNN; crop và mask pooling; K = 1, 3, 5, 10. Chia theo lỗi vật lý. Chỉ dùng TRAIN để lựa chọn.



A2
Kiểm tra tính tổng quát
Đánh giá khác lượt chụp, can thiệp nền, phân tích từng lớp và uncertain. Thêm nhiều prototype/lớp hoặc encoder khác chỉ khi A1 chỉ ra nhu cầu cụ thể.



A3
Prompt SAM 3
So sánh box chuyên gia, G0/G1/G2, nhiễu theo box, nhiễu theo độ dày và VLM thật. Chạy trên toàn bộ mask TRAIN đủ điều kiện, nhưng tính thống kê theo lỗi vật lý.



A1 và A3 có thể triển khai song song ở mức chuẩn bị dữ liệu, nhưng phải thống nhất manifest, ID lỗi vật lý và cách chia partition. Không cần chạy mọi biến thể encoder × pooling × K × prompt ngay từ đầu; hãy dùng kết quả vòng đầu để thu hẹp lựa chọn.
5. Danh mục nguồn kiểm chứng
Các nguồn dưới đây hỗ trợ cơ sở phương pháp; chúng không thay thế kết quả thực nghiệm riêng của Hydro.
1. DINOv2: Oquab et al., 2023, DINOv2: Learning Robust Visual Features without Supervision, arXiv. Bài báo. 
   
   DOI
2. CLIP: Radford et al., ICML 2021, Learning Transferable Visual Models From Natural Language Supervision. PMLR. 
   
   Proceedings of Machine Learning Research
3. AnomalyCLIP: Zhou et al., ICLR 2024, AnomalyCLIP: Object-agnostic Prompt Learning for Zero-shot Anomaly Detection. Bài báo · Repo chính thức. 
   
   ICLR Proceedings
   +1
4. Few-shot prototype: Snell, Swersky & Zemel, NeurIPS 2017, Prototypical Networks for Few-shot Learning. Bài báo.
5. Few-shot phân loại lỗi công nghiệp: Zhan, Zhou & Xu, Fabric defect classification using prototypical network of few-shot learning algorithm, Computers in Industry, 2022. DOI: 10.1016/j.compind.2022.103628. 
   
   ScienceDirect
   +1
6. Few-shot open-set: Jeong, Choi & Kim, CVPR 2021, Few-Shot Open-Set Recognition by Transformation Consistency. CVF Open Access. 
   
   CVPR
7. SAM 3: Carion et al., 2025, SAM 3: Segment Anything with Concepts. Bài báo · Repo chính thức. 
   
   Research - AI at Meta
   +1
8. Đánh giá prompt SAM 2: Lian & Hua, 2024, Evaluation of Segment Anything Model 2: The Role of SAM2 in the Underwater Environment. arXiv. 
   
   Hugging Face
9. Automation bias: Kücking et al., 2024, Automation Bias in AI-Decision Support: Results from an Empirical Study. DOI: 10.3233/SHTI240871. 
   
   Sage Journals
Lưu ý: tôi không dùng các nguồn này để khẳng định trước rằng DINOv2 sẽ thắng, mask pooling sẽ tốt hơn crop, hay σ theo độ dày sẽ phản ánh chính xác lỗi VLM. Đó là các giả thuyết cần được kiểm chứng.
6. Khuyến nghị cuối
Duyệt để chạy thử nghiệm sau khi sửa protocol, không duyệt vô điều kiện thiết kế hiện tại. Với FID-015 §1.3, giữ DINOv2-small làm baseline và so sánh prototype, kNN, nhiều prototype/lớp; tách hiệu năng phân lớp trên vùng oracle khỏi hiệu năng end-to-end với vùng SAM 3; chia và bootstrap theo lỗi vật lý; thêm kiểm tra khác lượt chụp, nhiễm nền và coverage–accuracy của uncertain. Với §1.4, mở rộng tập chọn lên toàn bộ mask TRAIN đủ điều kiện, giữ ba nhánh nhiễu riêng biệt và báo rõ nhánh điểm VLM chỉ trúng lỗi là kết quả có điều kiện. Khóa toàn bộ lựa chọn trước khi mở Gold. Ưu tiên đầu tiên là bảo đảm phép đo không bị rò rỉ theo lỗi/lượt chụp; ưu tiên thứ hai là tách lỗi định vị, segmentation và phân lớp; chỉ sau đó mới tối ưu encoder hoặc mở rộng kiến trúc.