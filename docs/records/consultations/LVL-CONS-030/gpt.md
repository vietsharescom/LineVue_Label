Phản biện sơ bộ: điểm cốt lõi của thiết kế
Thiết kế này đúng hướng nếu xem nó là quy trình kiểm toán nhãn và tạo dữ liệu tham chiếu, không phải một cách “để model tự sửa nhãn”. Ba nguyên tắc nên giữ:
1. Model chỉ xếp hàng ảnh cần người xem; không tự đổi nhãn.
2. Người kiểm nhãn không thấy điểm model và có mẫu ngẫu nhiên mù, để giảm thiên lệch xác nhận.
3. Gold được lấy từ mẫu có chủ đích lẫn mẫu ngẫu nhiên, tách khỏi train, và đánh giá cuối cùng vẫn giữ nguyên hold/đề thi đã khóa.
Tuy nhiên, có một vấn đề cần xử lý trước: §1.3 đang dùng cùng quy trình người xem để vừa phát hiện nhãn sai, vừa xác định lỗi tinh vi/ca biên, vừa tạo Gold chấm model. Ba mục tiêu này có liên quan nhưng không đồng nhất. Nếu không tách vai trò, quy tắc chọn ảnh và cách ghi quyết định, Gold có thể vô tình đại diện quá nhiều cho ảnh mà detector đã gợi ý, còn “ca biên” bị định nghĩa theo sự bất đồng của chính các detector được đánh giá.
Tôi sẽ phân biệt dưới đây giữa bằng chứng từ nguồn và khuyến nghị thiết kế. Các số liệu LineVue bạn nêu là dữ liệu đầu vào của cuộc rà soát; tôi chưa xác minh độc lập các artefact/metrics của dự án.# Rà soát thiết kế kiểm nhãn, ca biên và Gold — LineVue
A. Phản biện §1.3
Điểm	Đánh giá	Sửa đề xuất
1. Đặt sau khi chia tập, trước memory/train	Đúng hướng. Giữ nguyên hold và đề thi là điều kiện quan trọng.	Thêm quy tắc: thao tác kiểm nhãn chỉ được đọc train_fit/train_dev; không đọc ảnh, score, embedding, preview hay metadata có thể tiết lộ nội dung hold/đề thi.
2. Giữ thư mục gốc, ghi quyết định riêng	Đúng, nhưng thiếu provenance. “Move” dễ bị hiểu là sửa nhãn nguồn.	Lưu original_label, review_label, review_action, lý do, reviewer, ngày, model/version dùng để xếp hàng, batch và trạng thái adjudication. Không overwrite nhãn khách.
3. Ba model khác họ; OOF cho model học từ good	Đúng về mục đích, chưa đủ định nghĩa. “Chia lượt K=5” có thể không tạo OOF hợp lệ nếu lượt ít, có liên hệ vật lý xuyên lượt, hoặc fold không chứa đủ normal reference.	OOF phải chia theo đơn vị độc lập đã dùng trong split, không chỉ theo lượt nếu physical unit/group bắc qua lượt. Ghi fold assignment cố định; fold không có đủ good reference thì score là unavailable, không tự fallback sang in-sample. AnomalyCLIP zero-shot không cần OOF.
4. Điểm nghi ngờ + trung bình thứ hạng + cặp gần trùng	Có ích để ưu tiên người xem; không phải xác suất nhãn sai.	Xếp hạng riêng theo nhãn gốc và lượt; chuẩn hoá chiều score trước khi rank. Ghi tie/missing. Near-duplicate là tín hiệu ưu tiên độc lập, không coi tự động là bằng chứng nhãn sai; cặp phải cùng physical group/điều kiện tương thích.
5. Bốn nhóm đồng thuận/bất đồng/không chắc	Ý tưởng hợp lý; định nghĩa nhóm đang quá phụ thuộc vào 3 model.	“Đồng thuận” cần xác định trên dự đoán nhị phân theo nhãn, sau một quy tắc threshold đã khoá; hoặc dùng rank/score để tạo queue tiers, không gọi đó là consensus label. “Vùng chồng” nên là vùng xếp hạng top-k/tie theo từng model, không tự bịa ngưỡng score chung.
6. Đợt 50, xen 10% random blind, reviewer không thấy score	Đúng về giảm confirmation bias, nhưng mẫu random cần có thiết kế thống kê.	Random mù phải lấy từ toàn bộ frame eligible, không chỉ phần chưa được model chọn; lưu xác suất chọn. 10% là tỷ lệ vận hành, không đảm bảo ước lượng prevalence đủ chính xác. Reviewer nên thấy ảnh và nhãn gốc (để đánh giá có đúng tiêu chuẩn khách không), nhưng không thấy score, model flag hay nhóm ưu tiên.
6. Move / Uncertain / Keep	Thiếu tiêu chuẩn quyết định và phân xử.	Viết hướng dẫn nhãn có ví dụ: “defect/nonconforming” theo tiêu chuẩn khách; “abnormal appearance” không đồng nghĩa defect. Uncertain cần lý do: ảnh mờ, không rõ tiêu chuẩn, lỗi quá nhỏ, hoặc bất đồng reviewer. Nếu có thể, 2 reviewer độc lập trên mẫu/ca bất đồng và adjudication bởi người có thẩm quyền.
6. Ảnh anomaly Keep → khoanh vị trí	Có lợi, nhưng có thể tạo Gold không đồng đều.	Khoanh theo protocol cố định: box/polygon/mask, quy tắc nhiều lỗi, lỗi không nhìn thấy, và vùng hợp lệ. Đừng chỉ khoanh những ảnh được model xếp đầu; Gold localization phải có mẫu ngẫu nhiên/stratified độc lập với model queue.
Dừng khi tỷ lệ tìm được ≈ random	Không đủ tiêu chí dừng.	Định nghĩa “tìm được” là confirmed label error hay bất kỳ ca biên? So sánh tỷ lệ confirmed mislabel giữa queue và random, kèm CI; dừng theo budget/CI hoặc yield threshold đã định trước. Nếu yield thấp nhưng CI rộng, chưa thể kết luận hết nhãn sai.
7. Tập đã kiểm → memory/train; Gold tách từ tập đã kiểm	Rủi ro lớn nhất của thiết kế. Gold lấy từ ảnh đã được review theo model queue sẽ có selection bias; cùng người và cùng tiêu chuẩn sửa nhãn có thể làm nhãn Gold “đồng bộ” với triage.	Tách label-audit pool khỏi Gold evaluation pool. Gold lấy mẫu xác suất từ eligible units, phân tầng theo lượt/nhãn gốc/queue tier/ca biên nhưng giữ xác suất chọn và dùng trọng số khi ước lượng toàn quần thể. Gold không được chọn chỉ từ ảnh đã bị flag.
Báo chỉ số trên nhãn gốc và nhãn đã kiểm	Đúng, nhưng phải đặt tên rõ.	Báo hai estimand: (i) performance so với customer-original labels; (ii) performance so với adjudicated audit labels trên chính subset được review. Không gọi subset đã sửa là “Gold đại diện toàn bộ dataset” nếu sampling không xác suất/không đủ coverage.
Ba chỉnh sửa quan trọng nhất
1. Tách ba sản phẩm dữ liệu: (a) nhãn audit đã xác minh; (b) Gold đánh giá độc lập; (c) tập ca biên/exploratory. Có thể cùng xuất phát từ nguồn ảnh được phép, nhưng phải có vai trò, sampling và quyền sử dụng riêng.
2. Không dùng “model consensus” làm chân lý. Consensus chỉ giúp xếp hàng. Model có thể cùng thất bại trên lỗi tinh vi, và các detector không độc lập hoàn toàn vì cùng ảnh, cùng ROI, cùng bias thị giác.
3. Không để 10% random trở thành nghi thức hình thức. Cần ghi sampling probability, mẫu số và CI; random blind là công cụ đo tỷ lệ lỗi bị queue bỏ sót, không chỉ là “kiểm thêm vài ảnh”.

B. Trả lời 10 câu §1.6
1. Confident learning/Cleanlab có dùng được với detector normal-reference chỉ cho anomaly score?
Trả lời ngắn: Không dùng trực tiếp score anomaly như pred_probs của Cleanlab. Có thể dùng score OOF làm feature/ranking, hoặc huấn luyện classifier phụ để tạo xác suất OOF, nhưng classifier phụ cần kiểm soát leakage và không được coi là oracle.
Lý do:
Confident Learning được xây quanh xác suất dự đoán các lớp, nhằm ước lượng joint distribution giữa nhãn quan sát và nhãn tiềm ẩn dưới giả định noise cụ thể. Cleanlab yêu cầu predicted probabilities; tài liệu khuyến nghị xác suất out-of-sample. Anomaly score thường chỉ là độ lệch khỏi normal, không phải xác suất P(good|image)/P(anomaly|image), thường chưa calibrated và có thể đổi scale theo model/lượt.
Với LineVue:
- Dùng OOF anomaly score để ưu tiên ảnh good có score cao và anomaly có score thấp.
- Nếu huấn luyện classifier phụ, tạo feature từ embedding/score và sinh xác suất OOF theo group split; kiểm tra calibration, class imbalance và group dependence.
- Cleanlab có thể là một phương pháp audit bổ sung, không phải phép xác nhận nhãn đúng. Nếu classifier phụ học chính các nhãn nhiễu, nó có thể hợp thức hoá nhãn sai.
- Chỉ 5/14 lượt có cả hai nhãn: confident learning toàn cục có thể phát hiện lệch nhãn do lượt/condition, chứ không nhất thiết phát hiện lỗi ảnh cá thể. Cần báo kết quả theo lượt và dùng reviewer adjudication.
Nguồn kiểm được:
- Northcutt, Jiang & Chuang, Confident Learning: Estimating Uncertainty in Dataset Labels, JAIR 2021 (bản arXiv 2019): arXiv:1911.00068. Nêu framework ước lượng noise dựa trên xác suất phân lớp. 
  
  huggingface.co
- Cleanlab documentation, Out-of-sample predicted probabilities và Datalab: cross-validation tutorial, stable docs. Cleanlab dùng pred_probs/embeddings và nhấn mạnh OOS probability. 
  
  GitHub
  +1
Mức chắc chắn: Cao về điều kiện đầu vào của Cleanlab; trung bình về hiệu quả trên LineVue, vì chưa có benchmark audit cụ thể.

2. Gộp 3 detector bằng rank, vote hay probability? Định nghĩa consensus thế nào?
Trả lời ngắn: Với mục tiêu xếp hàng để con người review, dùng rank aggregation là lựa chọn thực dụng ban đầu; không dùng trung bình probability nếu chưa calibration. Nhưng rank ensemble chỉ tạo priority score, không tạo “nhãn đồng thuận” có ý nghĩa xác suất.
Đề xuất:
- Chuyển score sao cho “càng đáng nghi càng cao” đối với cả hai loại lỗi: good bị nghi anomaly và anomaly bị nghi good. Có thể tạo hai queue riêng.
- Xếp hạng trong từng lượt khi có đủ reference; với lượt một nhãn, không ép percentile trong lượt. Dùng rank toàn bộ tập eligible trong strata phù hợp hoặc score gốc đã chuẩn hoá bằng reference cố định, rồi ghi rõ.
- Trung bình rank chỉ tính trên detector có score hợp lệ; báo số detector đóng góp. Near-duplicate/cặp khác nhãn tạo cờ phụ.
- Nếu cần định nghĩa tier: dùng top-q% theo từng detector/stratum, và định trước q theo năng lực review, chẳng hạn top 5/10/20%; tier “high priority” có thể là flag bởi ≥2 detector. Đây là quy tắc vận hành cần Andy phê duyệt, không phải ngưỡng khoa học phổ quát.
- Đánh giá ensemble bằng yield: tỷ lệ nhãn sai được xác nhận trong từng tier, recall lỗi nhãn trên mẫu random/Gold, và số ảnh review để tìm một lỗi. Đừng chỉ báo agreement giữa model.
Nguồn kiểm được:
- Cleanlab, Datalab: data issues: hỗ trợ nhiều loại issue và model output, nhưng không quy định rank ensemble 3 anomaly detectors. 
  
  docs.cleanlab.ai
- WinCLIP, Jeong et al., CVPR 2023: minh hoạ một anomaly method có score/image-map, nhưng không xác lập quy tắc ensemble cho audit nhãn. Paper. 
  
  openaccess.thecvf.com
Mức chắc chắn: Cao rằng raw scores không nên gộp nếu chưa calibration; trung bình rằng rank aggregation là tốt nhất—đây là khuyến nghị engineering, cần pilot đo yield.

3. Nhãn gắn với lượt: chuẩn hoá điểm trong lượt khi lượt chỉ có một nhãn?
Trả lời ngắn: Không thể tính AUROC trong lượt hoặc rank tương phản good–anomaly trong lượt khi lượt chỉ có một nhãn. Không chuẩn hoá bằng cách giả tạo lớp còn thiếu.
Lý do/rủi ro:
- AUROC cần positive và negative. Lượt một nhãn có AUROC undefined.
- Percentile trong lượt một nhãn vẫn có thể xếp ảnh “lạ nhất” của lượt, nhưng không nói ảnh nào là lỗi so với good trong cùng điều kiện.
- Chuẩn hoá theo lượt có thể loại bỏ tín hiệu condition/lighting thật, hoặc tạo score cao chỉ vì ảnh khác nhau trong lượt.
- Lượt nhỏ có rank không ổn định; cần ghi n, ties và uncertainty.
Sửa §1.3: dùng within-run rank/percentile chỉ khi lượt có đủ good reference và anomaly để so sánh. Với lượt một nhãn, giữ score và queue riêng, có thể dùng nearest matched good từ lượt/condition tương đồng nhưng đánh dấu đó là cross-run comparison, không trộn vào chỉ số within-run chính.
Nguồn kiểm được:
- PatchCore, Roth et al., CVPR 2022: normal-only training cho anomaly detection; nó không giải quyết việc một score thay thế xác suất lớp hoặc khắc phục nhãn theo lượt. Paper. 
  
  openaccess.thecvf.com
- WinCLIP, CVPR 2023, định nghĩa anomaly classification/segmentation và đánh giá trên benchmark có protocol riêng; không có cơ sở từ paper để coi percentile nội bộ một lớp là calibrated probability. Paper. 
  
  arxiv.org
Mức chắc chắn: Cao.

4. Gold không thiên lệch: sampling và cỡ mẫu random?
Trả lời ngắn: Dùng stratified probability sampling, trong đó có phần random đại diện toàn bộ eligible population và phần oversample các strata hiếm/ca biên; lưu xác suất chọn để có thể tính trọng số. Không lấy Gold chỉ từ “model đồng thuận” hoặc “model bất đồng”.
Thiết kế khuyến nghị:
1. Xác định population Gold được phép đại diện: ví dụ train_fit + train_dev đã kiểm nhãn, hay chỉ tập được review; không trộn hai định nghĩa.
2. Tạo strata trước khi lấy mẫu: lượt, nhãn gốc, audit tier, ca biên/không ca biên. Lấy ngẫu nhiên trong từng stratum.
3. Giữ random core đủ lớn để ước lượng prevalence/lỗi bị bỏ sót; oversample rare/hard strata để có đánh giá chi tiết. Khi tính estimate toàn population, dùng inverse-probability weights hoặc báo riêng từng stratum.
4. Nếu Gold dùng chấm model, phải khóa Gold và annotation trước khi so sánh/chọn model; model không được train trên Gold.
Cỡ mẫu random — ví dụ minh hoạ, không phải cỡ mẫu bắt buộc:
- Muốn có 95% cơ hội phát hiện ít nhất một lỗi nhãn nếu tỷ lệ lỗi thực là 5%: \(n \approx \ln(0.05)/\ln(0.95) \approx 59\) ảnh ngẫu nhiên.
- Nếu tỷ lệ lọt chỉ 1%: cần khoảng 299 ảnh.
- Muốn ước lượng tỷ lệ lỗi với sai số khoảng ±5 điểm phần trăm ở mức 95%, trường hợp bảo thủ \(p=0.5\) cần khoảng 385 mẫu trước hiệu chỉnh population hữu hạn; với population khoảng 1.580, cỡ mẫu hiệu chỉnh xấp xỉ 310. Đây là ước lượng gần đúng; dùng Wilson/exact binomial CI và hiệu chỉnh thiết kế nếu stratified/clustered.
Đối với ảnh có liên hệ vật lý, đơn vị lấy mẫu độc lập có thể là group/physical unit, không phải frame; lấy 300 frame từ vài defect group không tương đương 300 mẫu độc lập.
Nguồn kiểm được:
- NIST/SEMATECH, Selecting Sample Sizes: công thức xấp xỉ cỡ mẫu để ước lượng proportion với precision định trước. Handbook. 
  
  itl.nist.gov
- NIST, Exact Binomial Confidence Limits: khi số thành công/mẫu nhỏ, dùng CI binomial exact thay vì chỉ normal approximation. Reference. 
  
  itl.nist.gov
Mức chắc chắn: Cao về nguyên tắc sampling và công thức minh hoạ; cỡ Gold cuối cần quyết theo mục tiêu precision, group structure và reviewer budget.
5. Tập ca biên: có benchmark/hard-sample convention nào? Nên báo chỉ số gì?
Trả lời ngắn: Có khái niệm hard examples, ambiguous labels, out-of-distribution và anomaly localization trong literature, nhưng không có một chuẩn duy nhất định nghĩa “ca biên” cho LineVue. Cần định nghĩa theo nguồn khó, không chỉ “model bất đồng”.
Tách tối thiểu 3 loại:
- Label-ambiguous: reviewer không thể quyết định theo tiêu chuẩn khách; ví dụ dấu vết nhìn thấy nhưng chưa biết có phải nonconforming.
- Visually hard: lỗi thật nhưng rất tinh vi/nhỏ, hoặc good có biến thể bề ngoài giống lỗi.
- Model-hard: các detector sai hoặc bất đồng; đây là thuộc tính của hệ thống, không phải nhãn bản chất ảnh.
Ghi cả loại và nguồn xác định; có thể một ảnh thuộc nhiều loại.
Chỉ số nên báo:
- Trên nhãn đã adjudicate: AUROC trong lượt nếu có hai lớp; PR-AUC/precision–recall khi anomaly hiếm; FPR tại một TPR mục tiêu nếu mục tiêu vận hành đã chốt.
- Trên ca biên: sensitivity/recall theo từng hard category, FPR trên “valid-good variants”, và khoảng tin cậy.
- Với người: agreement giữa reviewer (raw agreement + Cohen’s κ khi phù hợp), tỷ lệ uncertain, tỷ lệ adjudication đổi quyết định. κ có thể bị ảnh hưởng prevalence; đừng dùng một mình.
- Báo riêng performance trên ca biên và performance trên population sample; không gộp thành một con số.
AUROC không thay thế precision/recall ở threshold vận hành; benchmark anomaly localization còn có các metric vùng/pixel, nhưng LineVue chưa có ground-truth localization nên chưa thể báo metric đó.
Nguồn kiểm được:
- Zheng et al., Benchmarking Unsupervised Anomaly Detection and Localization, arXiv 2022: so sánh phương pháp, thảo luận label ambiguity trong MVTec AD và metric anomaly detection/localization. arXiv. 
  
  arxiv.org
- MVTec AD official dataset page: benchmark có ảnh normal/defect và pixel-precise anomaly annotations; đây là một chuẩn benchmark, không phải quy tắc định nghĩa ca biên cho LineVue. MVTec AD. 
  
  Industrial Anomaly Detection Dataset
Mức chắc chắn: Cao về việc phải phân biệt các loại “hard”; trung bình về metric ưu tiên vì phụ thuộc tiêu chí chấp nhận lỗi của khách.

6. §1.3 còn rò rỉ/thiên lệch gì? Có nên audit mù trên hold để ước nhiễu nhãn?
Trả lời ngắn: Trong quy trình đang đề xuất, không nên đưa hold vào label-audit vòng này. Nếu dự án sau này muốn ước lượng chất lượng nhãn hold, cần Andy phê duyệt một audit riêng, chỉ xem mẫu đã định trước, không sửa nhãn gốc và không dùng kết quả để chọn/tune model.
Rủi ro còn lại:
1. Reviewer incorporation bias: reviewer thấy nhãn gốc và quyết định “Move” theo kỳ vọng nhãn; nên có guideline rõ và blind với model outputs.
2. Queue-selection bias: ảnh model nghi ngờ được review nhiều hơn; tỷ lệ lỗi trong queue không phải tỷ lệ lỗi toàn dataset.
3. Verification bias: chỉ ảnh bị nghi mới được khoanh vị trí; khi đó localization metric sẽ thiên về các ảnh model đã tìm thấy.
4. Group leakage: ảnh gần nhau/thuộc cùng physical defect có thể rơi vào queue/audit/Gold khác nhau. Sampling, split và OOF phải theo independence unit.
5. Repeated human-model loop: sửa labels → train/rebuild memory → triage lại → review tiếp có thể “hội tụ” về thiên kiến của model. Giữ log mỗi vòng, không coi các vòng sau là xác nhận độc lập.
6. Definition drift: “anomaly” trong folder có thể chỉ unusual appearance, còn “defect” là nonconforming. Nếu chưa có customer acceptance criterion, reviewer có thể thay nhãn theo cách hiểu riêng.
7. Gold contamination by selection: nếu Gold được lấy từ các ảnh đã xem theo score/consensus, model có thể được đánh giá trên subset dễ hoặc đã được quy trình model dẫn dắt.
Về hold: đánh giá trên nhãn khách và audit nhãn là hai câu hỏi khác nhau. Audit mù có thể hữu ích để ước lượng noise, nhưng sau khi người audit xem ảnh/ghi adjudicated label, hold không còn “untouched” theo nghĩa chặt. Nếu muốn giữ nó làm evaluation holdout nguyên trạng, không audit ảnh hold trong nghiên cứu này. Nếu cần audit sau, giữ bản đánh giá nguyên nhãn khách, tách bản audit và tuyệt đối không đưa audit findings vào model selection.
Nguồn kiểm được:
- Cleanlab cross-validation tutorial: OOS predictions là cần thiết để đánh giá label issues, tránh model đã học mẫu tự đánh giá chính mẫu đó. Tutorial. 
  
  GitHub
- NIST sample-size guidance: random sampling và uncertainty cần được định trước để ước lượng tỷ lệ population. Handbook. 
  
  itl.nist.gov
Mức chắc chắn: Cao về việc giữ hold nguyên trạng theo ràng buộc dự án; quyết định audit sau này là governance decision, không phải kết luận từ paper.

7. Có mâu thuẫn với Gold không train, AUROC trong lượt, group split và pipeline hai stage?
Trả lời ngắn: Không mâu thuẫn tất yếu, nhưng §1.3 cần sửa để không vô tình làm Gold thành tập train/validation hoặc phá group isolation.
- Gold không train: audit labels có thể phục vụ làm sạch train_fit; Gold đánh giá phải là subset tách riêng, không đưa vào normal memory, classifier fitting, threshold tuning hay prompt/model selection.
- AUROC trong lượt: giữ nguyên metric chính; audit chỉ giúp kiểm tra độ tin cậy của nhãn. Báo performance trên nhãn khách và audited subset riêng, không thay định nghĩa AUROC.
- Group split: tất cả ảnh cùng physical unit/group phải có một vai trò nhất quán. Nếu Gold lấy từ group, không lấy các frame cùng group vào training/memory. Nếu chỉ tách vài frame, leakage vẫn có thể xảy ra.
- Pipeline hai stage: hướng 1 chỉ dùng detector thay thế để triage nhãn; không đổi Qwen→SAM3 trong pipeline sản phẩm. Hướng 2 là thay kiến trúc và cần phê duyệt riêng, đúng như §1.5.
Sửa cụ thể: trước khi review, tạo bảng group_id → role (audit-train, gold, unreviewed, locked-hold/test). Nếu một group có nhiều ảnh, chọn vai trò cho cả group hoặc định nghĩa rõ một đơn vị độc lập nhỏ hơn có căn cứ. Gold phải “frozen” trước khi chấm/chọn model.
Nguồn kiểm được:
- PatchCore, Roth et al., CVPR 2022: normal-only examples được dùng để fit memory bank; nguồn này hỗ trợ phân biệt normal-reference training với evaluation, không thay quy tắc split LineVue. Paper. 
  
  openaccess.thecvf.com
- AnomalyCLIP, Zhou et al., ICLR 2024: zero-shot nghĩa là không có training samples của target dataset, nhưng model vẫn được train trên auxiliary data. Paper. 
  
  proceedings.iclr.cc
Mức chắc chắn: Cao.

8. Thứ tự triển khai sớm nhất trên RTX 2060 6 GB, khoảng 1.580 ảnh?
Trả lời ngắn: Chưa nên chạy ba model toàn bộ cùng lúc. Làm một pilot nhỏ kiểm tra pipeline/VRAM, rồi dùng detector rẻ/ổn định để tạo triage queue, sau đó mới mở rộng. Tận dụng score đã có khi có thể, nhưng phải xác nhận nó đáp ứng đúng mục tiêu audit và là OOF/out-of-sample.
Thứ tự khuyến nghị:
1. Khóa audit protocol và group map trước GPU. Định nghĩa reviewer rubric, sample design, label actions, queue tiers, logging, Gold separation.
2. Tạo random-blind pilot (ví dụ một batch nhỏ phân tầng, không dựa score) để đo thời gian review, tỷ lệ uncertain, mức nhất quán reviewer và lỗi/ca biên.
3. DINOv2-kNN pilot trên một mẫu group-disjoint, đo peak VRAM, throughput, map quality và tính ổn định theo lượt. DINOv2 là feature encoder; không nhầm nó với anomaly-specific model.
4. AnomalyCLIP zero-shot pilot cùng sample/ROI, với checkpoint và preprocessing được cố định. Đây là đối chứng không học từ ảnh khách, nhưng vẫn có thể lệch miền cáp.
5. PatchCore sau khi xác minh good memory sạch ở mức đủ dùng; nếu good contamination đáng kể, PatchCore normal-reference có thể học một phần defect như nominal. PatchCore paper định nghĩa phương pháp từ nominal-only examples, nên tính “sạch” của reference rất quan trọng.
6. Tạo priority queue và đánh giá yield trên batch review; không cần rerun model sau mỗi lần sửa vài ảnh. Chỉ rebuild memory theo các vòng đã ghi nhận, tránh loop vô hạn.
7. Khi có kết quả review, lấy Gold độc lập bằng sampling đã khoá, không lấy toàn bộ ảnh reviewer đã được dẫn tới từ model queue.
Ở 6 GB, batch 1/tuần tự, cache feature và kiểm tra memory footprint là lựa chọn thận trọng. Chưa thể kết luận model nào chạy vừa VRAM chỉ từ paper; cần đo trên môi trường cụ thể.
Nguồn kiểm được:
- PatchCore, CVPR 2022: memory bank từ nominal patch features và anomaly localization. Paper. 
  
  openaccess.thecvf.com
- DINOv2, Oquab et al., 2023: visual features học self-supervised; paper không khẳng định DINOv2-kNN là phương pháp anomaly detection đã được xác nhận cho cáp LineVue. arXiv.
- AnomalyCLIP, ICLR 2024: zero-shot anomaly detection với auxiliary training, benchmark trên 17 dataset, chưa chứng minh hiệu quả trên LineVue cable. Paper. 
  
  proceedings.iclr.cc
Mức chắc chắn: Cao về thứ tự logic; trung bình về throughput/VRAM, phải pilot thực tế.
9. Hướng 2: cần bằng chứng gì để thay/bổ sung VLM tìm lỗi? Có tiền lệ anomaly detector → SAM → VLM?
Trả lời ngắn: Chưa nên đề xuất thay bước tìm của pipeline chính chỉ từ AUROC ảnh. Cần một benchmark đầu-cuối, group-disjoint và trên cùng ảnh, so Qwen→SAM3 với detector anomaly→SAM3→Qwen. Tôi không tìm thấy trong các nguồn đã kiểm một paper/sản phẩm công nghiệp có đúng chuỗi DINOv2/PatchCore/AnomalyCLIP → SAM 3 → VLM đặt tên và đã được xác nhận trên cáp tương tự LineVue. Đây là giới hạn của bằng chứng đã tìm, không phải khẳng định rằng không có tiền lệ nào.
Bằng chứng cần có trước khi đề xuất thay:
1. Detection: AUROC trong lượt theo metric đã khóa; thêm PR-AUC/recall ở operating point, và hiệu quả theo defect group/condition.
2. Localization: người khoanh độc lập trên mẫu đại diện; point hit/box IoU/mask IoU hoặc metric đã thống nhất. Phải có cả lỗi nhỏ/tinh vi và good variants.
3. End-to-end: trên cùng ảnh và cùng tiêu chí, đo tỷ lệ lỗi được tìm đúng, SAM mask đạt tiêu chuẩn, Qwen gán tên đúng, false-positive annotations, số lần người sửa và thời gian review.
4. Ablation: tách detector proposal, SAM segmentation và Qwen classification; nếu detector anomaly có score tốt nhưng proposal lệch vị trí, pipeline có thể không tốt hơn.
5. Chi phí và triển khai: latency, VRAM/RAM, failure rate, license, local-only/data governance.
6. Gold: không train/tune trên Gold; khóa annotation trước khi so hai pipeline.
Tiền lệ gần nhưng không tương đương:
- PatchCore là anomaly detection + localization từ normal patch memory; không bao gồm SAM hay VLM đặt tên. Roth et al., CVPR 2022. 
  
  openaccess.thecvf.com
- AnomalyCLIP tạo image-level anomaly score và anomaly localization theo zero-shot; paper không xác nhận chuỗi SAM3→VLM cho LineVue. Zhou et al., ICLR 2024. 
  
  proceedings.iclr.cc
- SAM 3 là mô hình promptable concept segmentation/detection/tracking; nó không tự cung cấp bằng chứng rằng anomaly detector đầu vào sẽ tạo prompt box/point tốt cho defect tinh vi. Carion et al., SAM 3: Segment Anything with Concepts, arXiv 2025. 
  
  arxiv.org
Ý kiến thiết kế: Hướng 2 là kiến trúc hợp lý để nghiên cứu vì tách “tìm bất thường” khỏi “vẽ mask” và “đặt tên”, nhưng chỉ nên mở FID mới sau khi có localization và end-to-end evidence. Không suy từ detector-only AUROC sang chất lượng annotation.
Mức chắc chắn: Cao về yêu cầu bằng chứng; trung bình về nhận định “chưa thấy tiền lệ chính xác”, vì đó là kết quả tìm kiếm chứ không phải rà soát toàn bộ literature.

10. Chọn tạm detector theo AUROC trong lượt + FP, hay chờ khoanh vị trí?
Trả lời ngắn: Chọn tạm cấu hình để phục vụ triage/audit, nhưng chưa chọn winner của pipeline chính. Không cần dừng toàn bộ công việc chờ annotation vị trí; cũng không nên dùng AUROC/FP để tuyên bố detector đã đủ tốt cho SAM3.
Lý do:
- AUROC trong lượt trả lời khả năng phân biệt nhãn cấp ảnh trong các lượt có đủ hai lớp. Nó không cho biết anomaly map có trỏ đúng vết lỗi hay không.
- FP good theo ngưỡng có ích cho workload review, nhưng threshold calibration và nhãn khách có thể sai; cần báo theo nhãn gốc và audited labels.
- Chưa có localization GT nên chưa đánh giá được proposal hit, mask quality hoặc human correction cost.
- KTC rộng và chỉ 5/14 lượt có hai nhãn khiến thứ hạng có thể bất ổn; cần xem group-level consistency và paired uncertainty.
Quy trình quyết định nên là:
1. Dùng AUROC trong lượt + FP good + runtime để chọn một hoặc hai ứng viên tạm cho label triage.
2. Ghi trạng thái rõ: provisional_for_label_audit, không phải approved_for_pipeline.
3. Khoanh vị trí theo mẫu độc lập/stratified, không chỉ các ảnh detector đã ưu tiên.
4. Khi đủ localization evidence, so proposal và SAM3 trên cùng annotation; sau đó mới quyết định có mở FID thay pipeline.
5. Nếu chi phí khoanh lớn, làm pilot localization nhỏ nhưng có cả random/hard strata; đừng chỉ khoanh các “top suspicious” vì sẽ đánh giá detector trên mẫu đã chọn bởi chính nó.
Nguồn kiểm được:
- PatchCore paper đánh giá cả anomaly detection và localization; điều đó minh họa rằng image-level detection không tự thay thế localization assessment. CVPR 2022. 
  
  openaccess.thecvf.com
- MVTec AD cung cấp cả ảnh anomaly lẫn pixel-precise annotations để đánh giá localization; LineVue chưa có loại annotation tương đương. Dataset page. 
  
  Industrial Anomaly Detection Dataset
Mức chắc chắn: Cao về phân biệt detector triage với pipeline winner; trung bình về quy mô pilot localization cần thiết.

C. Khuyến nghị cuối
Tôi khuyến nghị duyệt §1.3 theo hướng “được triển khai pilot kiểm nhãn có kiểm soát”, nhưng chưa duyệt Gold construction hoặc quyết định đổi pipeline cho đến khi sửa protocol. Trước tiên hãy (1) chốt tiêu chuẩn khách phân biệt defect với “abnormal appearance”, group-level role và log provenance; (2) tách label-audit pool, Gold độc lập và hard-case set; (3) định nghĩa random/stratified sampling, xác suất chọn và cách tính CI; (4) làm pilot reviewer mù + DINOv2/AnomalyCLIP, dùng score chỉ để ưu tiên, không tự sửa nhãn; (5) đánh giá yield của queue so random và rà nhiễu nhãn theo lượt; (6) chỉ sau đó làm sạch normal memory và huấn luyện theo quy trình đã được trưởng dự án duyệt. Giữ hold/đề thi nguyên trạng, giữ Qwen→SAM3 là pipeline chính, và chỉ mở Hướng 2 bằng FID mới khi đã có localization và end-to-end evidence.