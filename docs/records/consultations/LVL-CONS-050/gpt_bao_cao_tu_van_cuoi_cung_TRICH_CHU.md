BÁO CÁO TƯ VẤN CUỐI CÙNG
LineVue / Kinectrics — nghiên cứu phát hiện và đánh giá hư hại dây dẫn trên không
Mã tư vấn: LVL-CONS-050  |  Ngày: 27/10/2026  |  Phiên bản: Final
Cơ sở chính: LVL-REF-004 v1.4; LVL-REF-005 v0.1 (DRAFT); các kết quả nghiên cứu nội bộ RPT-033/034/035 và EXP liên quan được mô tả trong yêu cầu tư vấn.
## 1. Tóm tắt điều hành
Khuyến nghị tiếp tục nghiên cứu LineVue, nhưng chưa mở rộng quy mô gán nhãn gold hoặc tuyên bố hiệu quả sản phẩm. Nút thắt hiện tại không chỉ là mô hình phát hiện; đó là độ tin cậy của định nghĩa lớp, độ đại diện của gold dataset, khả năng tìm các lớp hiếm/chưa có nhãn và bằng chứng định lượng rằng quy trình AI thực sự giảm công người.
- Dùng 7 tham số kiểm tra trực quan do chính Kinectrics công bố làm khung tham chiếu nghiệp vụ: overheating, cracking, damage, wear, corrosion, discolouration, conductor bird caging/popped strands. Đây là nhóm tham số cấp cao, chưa phải ontology hoàn chỉnh cho từng box.
- Dùng CableInspect-AD của Hydro-Québec làm tham chiếu về hình thái và mức độ, không coi ảnh phòng thí nghiệm là gold đại diện cho LineVue ngoài hiện trường; giấy phép CC BY-NC 4.0 cần được rà soát trước khi dùng trong dự án thương mại.
- Giữ nguyên ontology v1.5 trong lúc thực hiện các bước đã khóa; QĐ 158 đã chọn mold là lớp phụ, vẫn được ghi nhận nhưng không tính vào chỉ số chính. Không thay đổi luật chấm sau khi bắt đầu đọc I-gold.
- Ưu tiên P0: chốt định nghĩa/luật chấm; audit mù vệt đen dọc rãnh và mold/deposit; chạy micro-pilot gold; kiểm tra đồng thuận và chuyên môn; đo thời gian làm việc đầu-cuối.
- Không dùng kết quả tìm kiếm trong top-N để kết luận một lớp không tồn tại. Chỉ báo cáo 'chưa tìm thấy trong ngân sách tìm kiếm đã áp dụng' và nêu độ bao phủ/audit.
- Đánh giá riêng recall nhóm hư hại cơ học và nhiệt/điện có ảnh hưởng lớn; đồng thời báo precision, false positives, độ chắc chắn, mức độ nghiêm trọng và thời gian sửa nháp. Recall phát hiện không tự động chứng minh giá trị vận hành.
Kết luận quyết định: tiếp tục theo hướng nghiên cứu có kiểm soát; chưa mở rộng nhãn và chưa cam kết thay thế kiểm tra chuyên gia cho đến khi vượt qua các cổng chất lượng nhãn, hiệu năng trên gold độc lập và tiết kiệm công lao động.
## 2. Phạm vi, nguồn và mức độ tin cậy
Báo cáo tổng hợp hai tài liệu tham chiếu được cung cấp: LVL-REF-004 v1.4 (DONE) và LVL-REF-005 v0.1 (DRAFT), cùng các kết quả thí nghiệm nội bộ đã được nêu trong consultation request. Báo cáo không coi các đề xuất trong REF-004/005 là quyết định chính thức, ngoại trừ quyết định đã được ghi nhận rõ.
| Loại bằng chứng | Cách dùng trong báo cáo | Giới hạn |
|---|---|---|
| V1 — đọc tài liệu gốc | Dùng cho nội dung đã đọc trong brochure Kinectrics và trang dữ liệu Hydro-Québec. | Chỉ xác nhận nội dung nguồn nói; không thay thế ý kiến kỹ sư phụ trách dây dẫn. |
| V2 — tóm tắt tìm kiếm/web | Dùng để định hướng và xây giả thuyết kỹ thuật. | Một số PDF chưa đọc toàn văn hoặc không tải được; cần xác minh trước khi dùng làm tiêu chuẩn chấp nhận. |
| V3 — nhận định/giả thuyết nội bộ | Dùng để xác định câu hỏi audit và thử nghiệm tiếp theo. | Không coi là sự thật đã xác minh. |
| V0 — số liệu/thực nghiệm nội bộ | Dùng làm baseline nếu có split, cấu hình và cách tính truy vết được. | Không suy rộng ngoài tập, phiên bản, hoặc điều kiện thử nghiệm đã nêu. |

Đặc biệt, việc 2.241 ảnh JPG 1920×1080 có thể là ảnh camera robot LineVue là giả thuyết V3, chưa xác nhận với khách. Hiện chưa có ảnh drone để đo miền chuyển đổi robot → drone.
## 3. Kết luận tư vấn theo ba trọng tâm
### 3.1. Trọng tâm 1 — dữ liệu, nguồn ảnh và tìm lớp thiếu
Chưa có cơ sở để khẳng định tồn tại một bộ dữ liệu công khai đồng thời đại diện cho dây ACSR/ACSS đã vận hành lâu năm, ảnh cận cảnh ngoài trời từ robot LineVue, đủ các lớp cần thiết và nhãn chuyên gia phù hợp. Đây là kết luận có giới hạn theo các nguồn đã rà soát, không phải bằng chứng rằng không có bộ dữ liệu nào khác.
| Nguồn | Giá trị sử dụng | Không nên dùng để |
|---|---|---|
| Kinectrics LineVue / OHL brochure | Khung tham số nghiệp vụ cấp cao; xác định các dấu hiệu kiểm tra bằng camera. | Tự suy ra ngưỡng severity hoặc quy tắc chẩn đoán chưa được tài liệu định nghĩa. |
| CableInspect-AD (Hydro-Québec) | Tham chiếu hình thái, taxonomy và mức độ: melted, deposits, broken, spaced, crushing, long scratch, twisted strands. | Thay thế gold LineVue ngoài hiện trường; dùng cho sản phẩm thương mại khi chưa rà soát điều kiện CC BY-NC 4.0. |
| InsPLAD | Tham khảo miền drone và ăn mòn phụ kiện. | Đại diện trực tiếp cho hư hại sợi dây dẫn; nhãn chủ yếu ở cấp ảnh. |
| PowerLine-MTYOLO/MPCD và các bộ UAV khác | Baseline phụ trợ cho sợi đứt/bung và hình thái dây. | Coi nhãn gộp/nhãn từ nhiều nguồn là gold độc lập; bỏ qua license của từng nguồn gốc. |
| Transmission-line / Wire Rope Defects nội bộ đã tìm thấy | Nguồn khởi tạo ví dụ và hard negatives. | Đồng nhất mảng trắng với ăn mòn hoặc coi wire rope là dây ACSR. |

#### Chiến lược tìm lớp hiếm/chưa được gán nhãn
- Lập manifest theo nguồn, inspection/video, loại dây nếu biết, đường kính, chất lượng ảnh, trạng thái nhãn và quyền sử dụng. Dedupe bằng hash/perceptual hash và gom các frame liền kề hoặc cùng một khuyết tật vật lý vào cùng nhóm.
- Lấy mẫu phân tầng theo inspection/video và các miền D1/D2/D3; không để tập D2 chiếm ưu thế mà không báo cáo.
- Kết hợp nhiều bộ tìm kiếm: RF-DETR trên cable-strip crops; embedding/kNN theo ảnh tham chiếu; VLM để xếp hạng ứng viên; anomaly detection few-shot như AnomalyDINO/PatchCore trên vùng cáp đã mask.
- Gộp và khử trùng ứng viên, sau đó review mù: xem top-ranked cùng một mẫu ngẫu nhiên ngoài top-N. Đo recall tìm kiếm trên lớp đã biết để ước lượng độ bao phủ.
- Ghi kết quả âm là 'không tìm thấy trong ngân sách tìm kiếm này', không ghi 'không tồn tại'. Chỉ kết luận lớp thiếu sau khi đã nêu quy trình tìm, ngân sách, audit ngẫu nhiên và giới hạn phát hiện.
Nếu một lớp hiếm không có đủ ảnh thật, ưu tiên thu thập thêm ảnh LineVue thật; dùng dữ liệu gần miền để khởi tạo hoặc tham khảo; chỉ thử dữ liệu tổng hợp sau khi xác nhận lớp đó có thật và có thể kiểm tra trên gold LineVue độc lập. Không đánh giá recall chính trên ảnh tổng hợp.
### 3.2. Trọng tâm 2 — ontology, Class Card và gold dataset
Bộ 7 tham số Kinectrics là khung nghiệp vụ đáng tin cậy nhất trong các tài liệu được cung cấp, nhưng là nhóm tham số cấp cao. Để gán nhãn đối tượng và đánh giá mô hình, cần ánh xạ chúng sang hình thái quan sát được, có quy tắc 'không chắc', mức độ và nhãn phụ. Không được tự động đồng nhất tên lớp cũ với chẩn đoán kỹ thuật.
| Nhóm | Lớp đề xuất để xem xét | Dấu hiệu/luật gán chính | Trạng thái khuyến nghị |
|---|---|---|---|
| A — cơ học | broken_strand | Sợi đứt: partial / complete / protruding theo Hydro-Québec. | P0: thêm vào audit; không gộp mặc định vào crushed/other. |
| A — cơ học | crushed | Ép/biến dạng; mức nhẹ/nặng có thể tham chiếu bề rộng so với một sợi. | Giữ lớp hiện tại, chuẩn hóa mức. |
| A — cơ học | spaced_strand / bird_caging | Sợi giãn, bung hoặc lộ lớp dưới; phân biệt giãn nhẹ với thấy sợi lớp dưới. | P0/P1: chuyên gia duyệt ánh xạ bird caging và spaced strands. |
| A — cơ học | twisted_strand / bent_strand | Biến dạng sợi; không tự động coi mọi khoảng cách giữa sợi là hư hại. | P1: chỉ giữ nếu có ví dụ và định nghĩa nhất quán. |
| B — nhiệt/điện | melted_strand / arc_burn | Sợi chảy/dính, hạt kim loại đông, bắn tóe, rỗ; phân biệt với đổi màu đơn thuần. | P0: làm rõ thuật ngữ 'welded'. |
| B — nhiệt/điện | discoloration | Đổi màu vùng cục bộ; không kết luận quá nhiệt chỉ từ màu nếu thiếu dấu hiệu khác. | Giữ, nhưng không xem mọi vệt tối là quá nhiệt. |
| C — bề mặt | long_scratch / abrasion | Xước/mài mòn; Hydro-Québec dùng ngưỡng tương đối với bề rộng sợi. | Giữ và khóa luật severity. |
| C — bề mặt | corrosion | Bột trắng, gỉ hoặc rỗ có thể gợi ý ăn mòn; ảnh ngoài không thấy hết ăn mòn bên trong. | P0: audit mẫu mold/deposit và xác nhận chuyên gia. |
| D — dấu sửa chữa | repair | Ống nối hoặc dây quấn sửa; ghi nhận hiện diện/vị trí, không mặc định là lỗi. | P1: tách khỏi defect chính. |
| E — bề mặt/không chính | deposit, mold/biological, foreign_object | Phải tách vật lạ bám, bẩn/mốc, và vật thể ngoại lai; không gộp vì giống màu. | Mold đã có quyết định phụ; deposit cần K10. |
| Điều kiện ảnh | shadow, ignore, uncertain, other | Shadow là điều kiện ảnh; ignore là không thể đánh giá; uncertain là không đủ căn cứ phân lớp. | Giữ luật riêng và khóa cách tính. |

#### Quyết định đã có và điểm chưa được quyết
- Đã có: QĐ 158 chọn phương án (b) — mold là lớp phụ, vẫn ghi nhận nhưng không tính vào chỉ số chính; vùng mold được xử lý theo cổng/luật bỏ qua đã nêu. Cấu hình stage2.main_classes, luật chấm ô 16 và README EXP-059 phải được đồng bộ trước lần đọc I-gold đầu tiên.
- Chưa quyết: định nghĩa nghiệp vụ của deposit trong báo cáo LineVue; bụi/mốc bám lâu ngày có phải hạng mục khách hàng quan tâm; mẫu nào là corrosion; có cần thêm broken_strand, bird_caging/spaced_strand, melted_strand/arc_burn, twisted_strand và repair.
- Giữ nguyên ontology v1.5 trong lúc chạy các bước đã khóa. Chỉ chuyển Class Card v1.6 sau khi Andy/khách duyệt, lập quyết định có mã và cập nhật luật chấm trước khi mở I-gold.
- Tách hai trục: (i) hư hại gốc quan sát được; (ii) tình trạng bề mặt như sạch/bẩn-mốc/không rõ. Đây là giả thuyết thiết kế đáng thử vì các ví dụ cho thấy cùng vệt tối dọc rãnh bị gán deposit, mold và crushed; chưa nên áp dụng hồi tố toàn bộ nếu chưa audit và phê duyệt.
#### Mức độ nghiêm trọng và tính đúng đắn kỹ thuật
Hydro-Québec cung cấp các mức quan sát tương đối rõ cho một số lớp: melted strands (superficial/partial/deep), broken strands (partial/complete/protruding), deposits (slight/major), spaced strands (slight/major), crushing (slight/major), long scratch (slight/major), twisted strands (slight/major). Có thể dùng làm điểm khởi đầu cho Class Card, nhưng không nên chuyển nguyên xi sang mọi lớp LineVue.
Không có cơ sở trong tài liệu hiện có để tuyên bố một ngưỡng phổ quát về số sợi đứt hoặc severity áp dụng cho mọi dây và mọi cấu hình. Ngưỡng sửa chữa từ nhà cung cấp phụ kiện hoặc hướng dẫn phục hồi sau bão chỉ có phạm vi áp dụng riêng; cần chủ lưới/kỹ sư khách xác nhận trước khi biến thành cổng an toàn.
Không có chuyên gia kỹ thuật xác nhận thì bộ nhãn chỉ nên gọi là 'gold nội bộ theo hướng dẫn gán nhãn phiên bản X', không gọi là gold kỹ thuật đã được xác thực. Đồng thuận giữa người gán đo tính nhất quán, không chứng minh nhãn đúng về kỹ thuật.
#### Gold dataset: quy trình tối thiểu
- Khóa Class Card, luật uncertainty/ignore/mold, định nghĩa mức độ, quy tắc box và cách ghép dự đoán với nhãn trước khi mở lần đọc I-gold đầu.
- Tạo pilot nhỏ có các lớp phổ biến, hiếm, hard negatives và nhiều video/miền; gán mù, không xem nháp máy.
- Một khuyết tật vật lý là một đơn vị; các frame liên tiếp/crops của cùng lỗi phải cùng nhóm dữ liệu. Giữ physical_unit_id để tránh đếm giả số mẫu độc lập.
- Đánh giá lại mù một phần ảnh sau ít nhất một ngày; báo agreement theo lớp/nhóm severity và tách riêng agreement lớp, severity, vị trí box/mask/OBB.
- Ưu tiên review chuyên gia cho các lớp có ảnh hưởng đến an toàn/độ bền, các trường hợp uncertain và các lớp có nhầm lẫn cao.
- Nếu số positive độc lập chưa đủ, báo NOT_EVALUABLE hoặc khoảng tin cậy rộng; không coi không có lỗi trong mẫu nhỏ là recall cao.
Mẫu tính cỡ mẫu chỉ để lập kế hoạch: trong xấp xỉ nhị thức đơn giản, ước lượng recall khoảng 0,8 với sai số ±0,1 ở mức tin cậy 95% cần khoảng 62 positive độc lập. Đây không phải con số bảo đảm cho dữ liệu có tương quan theo video; cỡ mẫu cuối phải xét clustering, tỷ lệ lớp và mục tiêu rủi ro.
### 3.3. Trọng tâm 3 — mô hình, thí nghiệm và giá trị vận hành
Các kết quả hiện có là baseline nghiên cứu, chưa đủ để chứng minh sản phẩm. RPT-035 nêu RF-DETR trên cable-strip crops có R@10 = 0,52; khoảng 85% traces có draft IoU ≥ 0,3; 31–52% draft nằm trong top 10; 103/114 ảnh trong folder 'good' được gán main trace. Các con số này phụ thuộc tập và cấu hình cụ thể; cần giữ nguyên như baseline có truy vết, không suy rộng sang toàn bộ ảnh hay hiệu quả vận hành.
| Phương pháp | Khuyến nghị | Điều kiện kiểm chứng |
|---|---|---|
| RF-DETR trên cable-strip crops | Giữ làm ứng viên baseline. | Đánh giá lại trên gold độc lập; báo theo lớp, D1/D2/D3 và nguồn ảnh. |
| SAM 3 từ box | Giữ như bước hỗ trợ mask. | Đánh giá mask độc lập; không suy mask tốt từ box tốt. |
| GPT zero-shot / VLM | Dùng khởi tạo và xếp hạng ứng viên. | Không dùng output zero-shot làm gold; đo lỗi và thời gian sửa. |
| Qwen local | Vai trò hẹp như tìm vùng dây/strip nếu có ích. | Không coi là bộ phát hiện defect chính nếu kết quả gần ngẫu nhiên. |
| DINOv2 + logistic / image-example naming | Giữ làm kết quả lịch sử hoặc baseline phụ. | Không tiếp tục tối ưu nếu không có giả thuyết mới và tiêu chí dừng. |
| Grounding DINO / OWL | Baseline open-vocabulary có giới hạn ngân sách. | Cùng tập, cùng ngân sách ứng viên và cùng gold. |
| AnomalyDINO / PatchCore | Thử cho phát hiện lớp lạ/hiếm. | Chỉ ứng viên anomaly; không tự sinh nhãn 7 lớp. Kiểm tra chuyển miền LineVue. |
| VLM fine-tuning | Hoãn. | Chỉ xem xét khi gold ổn định, có đủ dữ liệu thật và license hợp lệ. |
| Active learning | Thử sau baseline. | So sánh với lấy mẫu ngẫu nhiên cùng ngân sách và phân tầng. |
| Dữ liệu tổng hợp | Hoãn đến khi chứng minh thiếu dữ liệu thật. | Chấp nhận chỉ khi cải thiện trên gold LineVue thật, không chỉ synthetic. |

#### Thiết kế so sánh bắt buộc
- Cố định split, ontology, luật chấm, gold và ngân sách tìm kiếm trước khi so sánh; mọi thay đổi sau đó tạo phiên bản mới và phải được ghi nhận.
- Chia theo lượt inspection/video hoặc đơn vị nguồn lớn nhất có thể; không để frame liền kề, crop hay nhiều góc cùng khuyết tật rơi vào cả train và test.
- Tách metric box, mask, OBB, phân lớp và severity. Dùng IoU ≥ 0,3 và luật matching hiện hành chỉ khi đó là tiêu chí đã khóa; không thay luật để làm đẹp kết quả.
- Báo precision, recall, F1, false positives trên ảnh/đoạn cáp, recall lớp nặng, uncertain rate, khoảng tin cậy và hiệu năng theo D1/D2/D3.
- Với 0/1/5/10/30-shot, định nghĩa rõ shot là ảnh, khuyết tật vật lý hay ví dụ prompt; không tính frame trùng hoặc nhiều crop của cùng một lỗi là shot độc lập.
#### Cổng giá trị vận hành — đo công người
Giai đoạn 1B đã cho tín hiệu cảnh báo: người gán sửa nháp lâu hơn tự vẽ. Vì vậy, tiết kiệm công phải là cổng bắt buộc, không phải chỉ số phụ.
- Chọn cùng một mẫu ảnh và người gán đủ năng lực; so sánh quy trình tự vẽ với quy trình có nháp AI, thứ tự được ngẫu nhiên hóa để giảm hiệu ứng học.
- Đo tổng thời gian từ mở ảnh đến nhãn được duyệt, gồm sửa box/mask/lớp, thêm lỗi bị sót, reject nháp, xử lý uncertain và QA.
- Đo chất lượng nhãn cuối cùng và lỗi bỏ sót trong cả hai quy trình; không so sánh thời gian nếu chất lượng khác nhau đáng kể.
- Báo trung vị, phân vị, tỷ lệ Accept/Edit/Reject/Uncertain và thời gian theo lớp. Bootstrap theo video/đơn vị lỗi thay vì coi từng frame là độc lập.
- Nếu AI không giảm thời gian đầu-cuối ở chất lượng tương đương, không mở rộng gán nhãn bằng workflow đó; chuyển sang hỗ trợ tìm kiếm/triage hoặc quay lại vẽ tay.
Ngưỡng recall nghiêm trọng ≥ 0,90 chỉ có thể dùng làm giả thuyết thảo luận ban đầu, không phải tiêu chuẩn ngành hay tiêu chí đã được khách phê duyệt. Kinectrics/khách cần xác định mức chấp nhận rủi ro và đủ số mẫu độc lập trước khi khóa cổng.
## 4. Kế hoạch thực hiện và cổng quyết định
| Ưu tiên | Việc cần làm | Đầu ra/tiêu chí hoàn thành |
|---|---|---|
| P0 — trước khi mở rộng gold | K10 với James/khách: xác nhận LineVue/camera/loại dây; định nghĩa deposit, corrosion, mold; xin ảnh ví dụ và ý nghĩa mức độ. | Biên bản trả lời; thuật ngữ và lớp được duyệt hoặc ghi rõ chưa biết. |
| P0 | Thực hiện audit mù khoảng 50 vùng vệt đen dọc rãnh; rà soát khoảng 20 mold + 20 deposit theo kế hoạch trong REF-004. | Bảng số lượng theo nhãn cũ, hình thái, mức chắc chắn; không trộn nhóm chưa phân giải vào kết luận chính. |
| P0 | Đồng bộ quyết định QĐ 158 về mold với cấu hình và luật chấm trước lần đọc I-gold đầu. | Class Card/README/config/version khớp nhau; checksum hoặc manifest được lưu. |
| P0 | Chạy micro-pilot gold mù; đo đồng thuận và nhờ chuyên gia duyệt các lớp rủi ro. | Báo cáo agreement, uncertain, lỗi luật gán; danh sách NOT_EVALUABLE. |
| P0 | Lập manifest provenance, dedupe và split theo video/đơn vị lỗi; khóa test. | Tập dữ liệu có thể tái tạo; không leakage giữa train/dev/gold/test. |
| P1 | Chạy so sánh mô hình cùng gold/ngân sách và đo labor A/B. | Bảng per-class metrics, CI, thời gian, Accept/Edit/Reject. |
| P1 | Kiểm tra chuyển miền robot → drone khi có ảnh drone thực tế. | Gold drone riêng; báo cáo chênh lệch theo góc nhìn/khoảng cách/độ phân giải. |
| P2 — hoãn | Synthetic data, VLM fine-tuning, mở rộng quy mô annotation. | Chỉ mở khi P0 đạt và có bằng chứng thiếu dữ liệu thật. |

### Cổng go/no-go
| Cổng | GO khi | NO-GO khi |
|---|---|---|
| G1 — định nghĩa và nhãn | Class Card, uncertain/ignore/mold và severity được khóa; gold có truy vết và audit. | Còn nhầm lẫn lớp có ảnh hưởng lớn; không có cơ chế chuyên gia hoặc giới hạn chưa được nêu. |
| G2 — chất lượng mô hình | Đạt ngưỡng do khách phê duyệt trên gold độc lập; báo CI và từng lớp/severity. | Chỉ có số tổng hợp; lớp hiếm không đủ mẫu; kết quả phụ thuộc đổi luật chấm. |
| G3 — lợi ích công việc | Giảm thời gian đầu-cuối ở chất lượng nhãn tương đương. | Nháp AI làm chậm hơn vẽ tay hoặc bỏ sót cần sửa khiến lợi ích biến mất. |
| G4 — triển khai/miền | Nguồn ảnh, license, versioning, rollback và khả năng tái lập được xác nhận. | Chưa rõ quyền dùng dữ liệu hoặc kết quả drone bị suy rộng từ robot. |

## 5. Rủi ro chính và biện pháp kiểm soát
| Rủi ro | Tác động | Biện pháp kiểm soát |
|---|---|---|
| Nhãn nội bộ bị coi nhầm là gold kỹ thuật | Mô hình có thể tối ưu theo cách gán nhưng sai với cơ chế hư hại thực. | Gọi đúng là internal gold; chuyên gia duyệt lớp rủi ro; lưu uncertain. |
| Vệt đen dọc rãnh bị gán deposit/mold/crushed | Model học rãnh tự nhiên thành defect và tạo false positives. | Audit mù; nhóm riêng; không trộn vào metric chính trước khi định nghĩa. |
| Bỏ mold vì metric tốt hơn | Data leakage qua điều chỉnh ontology theo kết quả; thước đo mất tính độc lập. | Giữ QĐ 158 đã chọn; khóa luật trước I-gold; không tối ưu ontology trên test. |
| Gold lệch D2 hoặc frame liền kề trùng split | Hiệu năng tổng thể bị thổi phồng, không phản ánh D1/D3. | Phân tầng theo video/miền, dedupe và nhóm theo lỗi vật lý. |
| Ảnh lab/public khác ảnh LineVue ngoài trời | Domain shift làm recall giảm khi triển khai. | Dùng public data làm tham chiếu/pretraining; đánh giá trên LineVue gold độc lập. |
| Đồng thuận cao nhưng sai kỹ thuật | Đánh giá sai mức độ rủi ro vận hành. | Tách agreement khỏi technical validity; expert review và xác nhận khách. |
| Không đo công lao động | Pipeline có thể tăng khối lượng sửa thay vì tiết kiệm. | A/B time trial bắt buộc; đo đầu-cuối ở chất lượng tương đương. |
| License không phù hợp | Rủi ro quyền sử dụng dữ liệu/đầu ra trong dự án khách. | Rà soát license của dataset và mọi nguồn con trước khi huấn luyện/chia sẻ. |

## 6. Câu hỏi cần chốt với Kinectrics/khách hàng (K10)
- LineVue, model camera và loại dây trong bộ ảnh hiện tại là gì? Có phải ACSR/ACSS và ảnh từ robot không?
- Trong báo cáo LineVue, 'deposit' được định nghĩa thế nào? Có bao gồm bụi/bẩn/mốc thời tiết không? Có ảnh mẫu chuẩn không?
- Mold/biological contamination có phải mục tiêu kiểm tra vận hành, hay chỉ là tình trạng bề mặt cần loại khỏi chỉ số defect chính?
- Khách phân biệt corrosion với bụi/mốc/dầu bẩn như thế nào trên ảnh RGB? Có xác nhận bằng LMA, kiểm tra hiện trường hoặc thông tin khác không?
- Các lớp nào ảnh hưởng đến quyết định bảo trì/thay dây? Quy tắc severity và mức chấp nhận bỏ sót cho từng lớp là gì?
- Có ảnh drone thực tế và thông tin camera/độ phân giải/khoảng cách để xây gold riêng cho miền drone không?
- Dataset công khai/ảnh bên thứ ba được phép dùng ở bước nào: nghiên cứu nội bộ, huấn luyện, demo, hay sản phẩm thương mại?
## 7. Khuyến nghị cuối cùng
Khuyến nghị là GO có điều kiện cho nghiên cứu tiếp theo, nhưng NO-GO cho mở rộng quy mô gán nhãn hoặc tuyên bố sản phẩm ở thời điểm này. Thứ tự đầu tư nên là: (1) chốt định nghĩa và luật chấm; (2) audit các lớp mơ hồ và dựng gold pilot độc lập; (3) đo hiệu năng mô hình theo lớp và miền; (4) chứng minh giảm công người; rồi mới (5) mở rộng dữ liệu, thử synthetic hoặc fine-tuning.
Ba nguyên tắc cần giữ xuyên suốt: (i) không tìm thấy không đồng nghĩa không tồn tại; (ii) đồng thuận giữa người gán không đồng nghĩa nhãn đúng về kỹ thuật; (iii) recall phát hiện không đồng nghĩa giá trị vận hành nếu chưa đo false positives, chi phí sửa và chất lượng nhãn cuối.
Nếu các cổng P0 không đạt, lựa chọn hợp lý là thu hẹp vai trò AI thành công cụ tìm kiếm/triage và hỗ trợ gán nhãn, thay vì ép hệ thống thành bộ phân loại defect tự động. Nếu các cổng đạt, có thể tiến tới pilot có giám sát, giữ người chịu trách nhiệm chuyên môn và quy trình rollback.
## Phụ lục A — nguồn tham chiếu chính
- LVL-REF-004 v1.4 — Mức độ nghiêm trọng các loại hư hại bề mặt dây dẫn trên không (ACSR) + LineVue (Kinectrics), ngày 27/10/2026. Tài liệu phân biệt V1/V2/V3 và ghi rõ một số nguồn web mới chỉ được đọc qua tóm tắt tìm kiếm.
- LVL-REF-005 v0.1 — Tiêu chuẩn gold dataset + bộ defect dây dẫn trên không cho LineVue; DRAFT, ngày 27/10/2026.
- Kinectrics, Condition Assessment and Monitoring of Overhead Lines brochure, bản Letter được lưu tại LVL-REF-004/goc/05_Kinectrics_OHL_condition_brochure_letter.pdf, trang 6–8 theo REF-004.
- Kinectrics, LineVue overhead conductor inspection tools: https://www.kinectrics.com/capabilities/products/transmission-distribution-products/linevue-overhead-conductor-inspection-tools
- CableInspect-AD / Hydro-Québec: https://mila-iqia.github.io/cableinspect-ad/ ; bài báo: https://arxiv.org/abs/2409.20353. REF-005 ghi CC BY-NC 4.0; cần rà soát trước khi sử dụng cho dự án thương mại.
- AnomalyDINO, WACV 2025: https://openaccess.thecvf.com/content/WACV2025/html/Damm_AnomalyDINO_Boosting_Patch-Based_Few-Shot_Anomaly_Detection_with_DINOv2_WACV_2025_paper.html ; code: https://github.com/dammsi/AnomalyDINO
- PowerLine-MTYOLO: https://github.com/phd-benel/PowerLine-MTYOLO
- ISO/IEC 25012:2008 — Data Quality Model: https://www.iso.org/standard/35736.html. Dùng như khung chất lượng dữ liệu, không phải ontology kỹ thuật cho hư hại dây.
## Phụ lục B — giả định và giới hạn
- Báo cáo sử dụng các con số thí nghiệm nội bộ như được ghi trong consultation request/tóm tắt nguồn; trước khi dùng cho quyết định chính thức cần đối chiếu experiment log, split manifest, model/config và metric script.
- Các mức severity và ngưỡng kỹ thuật nêu trong tài liệu tham chiếu là điểm khởi đầu hoặc trích dẫn theo phạm vi nguồn; không được áp dụng như tiêu chuẩn chung cho mọi dây dẫn nếu chưa có kỹ sư/khách xác nhận.
- Tình trạng ảnh drone chưa có mẫu đánh giá; mọi khẳng định về khả năng dùng chung model robot/drone hiện là yêu cầu thiết kế cần kiểm chứng.
- Các thuật ngữ tiếng Anh được giữ lại khi giúp đối chiếu Class Card, dataset và mã lớp hiện hành.
