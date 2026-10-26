LINEVUE — BÁO CÁO TƯ VẤN KỸ THUẬT TỔNG HỢP CUỐI CÙNG
Đánh giá Stage 0, Stage 1, Stage 2 · EXP-053 · FID-017/018 · các restriction rules · chiến lược tăng độ chính xác

Phán quyết chuyên môn: LineVue cần thay đổi chiến lược tối ưu. Không nên tiếp tục coi các luật giới hạn hiện tại là bất biến, cũng không nên tháo bỏ hàng loạt luật để tăng điểm F1.

Tôi đề xuất giữ nghiêm các luật bảo vệ tính đúng đắn và khả năng tái lập, nhưng đưa các luật đang hạn chế khả năng phát hiện vào chương trình ablation có kiểm soát.

Đặc biệt, ba điểm phải thay đổi là:
1. Tách detection coverage khỏi instance localization. Thước ghép tâm một–nhiều hiện tại không đủ để quyết định model nào thực sự tạo annotation tốt hơn.
2. Giải phóng các hạn chế tìm kiếm: một lượt GPT/ảnh, Qwen chỉ được lọc vùng, anomaly top-3, crop thiếu ngữ cảnh và prompt thiên về lỗi cấu trúc.
3. Chuyển sang chiến lược hai đường: cải thiện cold-start bằng VLM/anomaly và huấn luyện detector chuyên dụng trên nhãn LineVue đã duyệt.
Không thể bảo đảm trước một mức F1 cụ thể. Điều có thể bảo đảm bằng thiết kế là mỗi phép thử đều xác định được nó cải thiện điều gì, có làm tăng false positives không, và kết quả có đủ độc lập để tin cậy không.
1. Cơ sở kiểm tra và phạm vi kết luận
Tôi đã đối chiếu báo cáo LVL-EXP-053 v0.4 với FID-018 v0.6 và FID-017 v0.4 được lưu trong tài liệu dự án, cùng lịch sử CONS-039/040 và các đánh giá trước đây.

Một điểm quan trọng về phiên bản: EXP-053 dẫn FID-018 v1.2 APPROVED và FID-017 v1.9, trong khi các bản FID tôi truy xuất trực tiếp là phiên bản cũ hơn. Vì vậy, tôi có thể đánh giá đầy đủ những luật và kết quả được ghi trong EXP-053, nhưng chưa thể xác nhận mọi khác biệt implementation trong hai FID mới nhất. Tôi cũng chưa kiểm trực tiếp mã nguồn, manifest và JSON gốc. report_v0.4.docx

GT3 v1.3
24 ảnh
254 vết được chấm

N3 coverage
22,8%
58/254, ghép tâm

End-to-end box + class
7,9%
20/254 vết



Kết quả này cho thấy Stage 0 chưa đạt mục tiêu, nhưng không cho phép quy toàn bộ lỗi cho một model. Cần phân biệt lỗi thước, lỗi proposal, lỗi geometry, lỗi classification và lỗi tích hợp.
2. Phân loại lại các restriction rules
Đây là quyết định kiến trúc quan trọng nhất của báo cáo.
Nhóm luật	Ví dụ	Quyết định
Safety & governance	Không dùng Gold để train, tách khách, kiểm license, duyệt API	Giữ bắt buộc
Evaluation integrity	Khóa thước, split theo video/cáp, lưu hash, không tuning trên hold	Giữ bắt buộc
Resource controls	GPU, token budget, thời gian, giới hạn batch	Giữ ngân sách tổng; cho phép phân bổ động
Model search restrictions	Một lượt/ảnh, top-3, một prompt, không hỏi theo lớp	Mở ablation có kiểm soát
Geometric restrictions	Box ô lưới, crop S2, SAM 3 M0, ngưỡng IoU/NMS	Kiểm chứng rồi thay nếu có lợi
Research scheduling restrictions	Hoãn Qwen, RF-DETR, normal bank, thử crop	Điều chỉnh theo bằng chứng và lợi ích kỳ vọng

Nguyên tắc: Một luật bảo vệ dữ liệu không được tháo để tăng F1. Nhưng một luật do lựa chọn triển khai, hạn chế thời gian hoặc giả định về model thì không nên trở thành giới hạn vĩnh viễn.
3. Phân tích từng nút thắt và quyết định thay đổi
3.1. Dữ liệu và Gold — P0
GT3 v1.3 có 262 box, trong đó báo cáo dùng 254 vết đủ điều kiện chấm. So với v1.2, thước đã thêm 140 và xóa 16 box. Một người thực hiện phần lớn việc vẽ, trong khi anchors có video chung với GT3 ở 12/13 video.

Kết luận: Không được dùng GT3 để tối ưu thêm rồi tuyên bố kết quả xác nhận độc lập. Tuy nhiên, cũng không nên loại bỏ GT3: nó là bộ development có giá trị để nghiên cứu nguyên nhân.

Đề xuất khóa ba mức thước:
Mức	Vai trò	Quyền sử dụng
DEV_DIAGNOSTIC	GT3 v1.3, phân tích FN, thiết kế giải pháp	Được xem chi tiết, không dùng để xác nhận cuối
VALID_SELECTION	Video/cáp tách từ train pool	Chọn prompt, checkpoint, threshold, ablation
FINAL_HOLDOUT	Đơn vị vật lý độc lập, blind-first	Chỉ chấm cấu hình đã khóa

Ngoài ra cần audit định nghĩa một defect instance. Một vùng mold liên tục bị chia thành nhiều box có thể làm instance recall giảm rất mạnh dù model đã phát hiện đúng vùng bất thường. Ngược lại, một box lớn che nhiều vết không phải là localization tốt.

Đây là việc cần làm trước khi đặt mục tiêu tăng F1.
3.2. GPT — các giới hạn cần mở
Luật hiện tại	Tác động	Phương án thay thế
Một lượt GPT trên cả dải cáp	Chỉ ~2 box/ảnh trong ảnh có ~10,6 vết	Chia đoạn cáp, chồng lấn, tổng hợp
Prompt nhấn mạnh lỗi cần sửa chữa	Có thể bỏ lỗi bề mặt	Prompt trung tính, bao phủ ontology
natural wear … NOT defects	Có thể mâu thuẫn với mold/deterioration	Phân biệt dấu hiệu xuống cấp với texture bình thường
Chỉ xem dải cáp cắt sẵn	Bỏ vùng ngoài ROI nếu ROI sai	Audit ROI, có biên an toàn
Tọa độ 0–1000, một tight box	Không phù hợp một số lỗi mảnh/dài	Kiểm tra point/region localization, refinement
Không hỏi theo lớp	Có thể bỏ hiện tượng ít nổi bật	Thử class-aware search giới hạn

Tôi khuyến nghị ba nhánh GPT, không phải hàng chục prompt:
- G0: S2 hiện tại, làm baseline.
- G1: S2 với prompt trung tính, nêu đầy đủ lỗi cấu trúc và bề mặt.
- G2: G1 + chia dải cáp thành các đoạn chồng lấn.
Sau đó mới xét G3 class-aware cho những lớp G2 còn bỏ sót, chẳng hạn mold. Mỗi nhánh phải có cùng luật matching và báo số nháp/ảnh.

Không nên áp đặt mục tiêu GPT phải trả 10 box/ảnh. Điều cần tăng là số defect instance đúng được phát hiện ở cùng ngân sách nháp, không phải số box sinh ra.
3.3. Qwen — không nên tiếp tục cấm mọi hướng cải thiện
Qwen tự tìm box zero-shot đã yếu, nhưng kết luận đó không chứng minh Qwen không có giá trị trong toàn pipeline.

Luật hiện tại khiến Qwen chủ yếu xếp hạng vùng do anomaly đề xuất. Điều này tạo một trần cứng: nếu anomaly không đề xuất vùng mold, Qwen không thể khôi phục.

Tôi đề nghị thử hai vai trò riêng:

Qwen verifier: Crop có box nghi lỗi → YES/NO/UNCERTAIN, không sinh tọa độ. Đánh giá sensitivity đối với TP và specificity đối với FP.

Qwen region search: Chỉ thử có giới hạn trên những đoạn cáp mà recognition pilot chứng minh Qwen nhận ra lỗi, đặc biệt mold và vết mảnh. Không lặp lại 13 cấu hình cũ.

Một lỗi cần kiểm là câu hỏi visible structural defect: câu này có thể khiến model xem nhiễm bẩn, mốc hoặc đổi màu là không thuộc nhiệm vụ. Thay bằng mô tả tương thích ontology và so trên cùng crop.

Điều kiện dừng: Nếu Qwen không tăng F1 hoặc không giảm thời gian người duyệt so với proposal-only trên validation riêng, dừng nhánh Qwen. Không mở QLoRA chỉ vì kết quả zero-shot thấp.
3.4. Anomaly — top-3 không phải nút thắt duy nhất
EXP-053 cho thấy giữ toàn bộ vùng anomaly cũng chỉ đạt recall khoảng 0,18. Do đó việc nâng top-3 lên top-10 không thể là chiến lược chính.

Cần tách:
1. Heatmap có điểm cao tại vùng lỗi thật không?
2. Region extractor có chuyển tín hiệu thành box đúng hình học không?
3. Bộ lọc Qwen có giữ hay loại nhầm vùng thật không?
4. Normal bank có chứa lỗi bị xem là bình thường không?
Thử nghiệm tốt nhất trước tiên là heatmap diagnostic trên vùng Gold và vùng lành đã xác minh, không cần train model mới.

Nếu heatmap phân biệt được lỗi nhưng box không đúng, thay box ô lưới bằng phương pháp nối thành phần, lấy vùng theo trục cáp hoặc fitting theo hướng vết dài.

Nếu heatmap không có tín hiệu tại mold/deposit, xây normal bank sạch từ ảnh hoặc vùng cáp đã xác minh lành, sau đó đánh giá lại. Không được tự động coi vùng ngoài box trên một ảnh là normal nếu ảnh chưa được rà đầy đủ.
3.5. RF-DETR — đường local cần ưu tiên
Với 112 ảnh và 679 box được báo cáo trong tập anchors/train, RF-DETR Small là ứng viên hợp lý hơn việc tiếp tục tối ưu prompt Qwen không giới hạn.

Nhưng tôi không đồng ý mặc định huấn luyện nhiều lớp trước.
Nhánh	Thiết kế	Mục đích
R0	RF-DETR Small một lớp defect	Đo năng lực localization không chịu mất cân bằng tên lớp
R1	RF-DETR Small nhiều lớp	Kiểm tra lợi ích class-aware
R2	R0 + sampling/augmentation hướng vết mảnh	Kiểm tra tác động tới thin defects
R3	R0/R1 với hard negatives đã xác minh	Giảm báo nhầm bóng và texture bình thường

R0 và R1 là hai phép thử đầu tiên. R2/R3 chỉ mở khi phân tích lỗi cho thấy cần.

Báo cáo phải tách rõ khả năng tìm vùng và khả năng gọi đúng lớp. Nếu R0 tìm được nhiều lỗi hơn nhưng R1 gọi tên tốt hơn, có thể dùng detector một lớp kết hợp classifier riêng thay vì ép mọi nhiệm vụ vào một detector nhiều lớp.
3.6. SAM 3 và OBB — không được bỏ, nhưng chưa phải ưu tiên chính
EXP-042 đã cho thấy vấn đề mask Gold chịu ảnh hưởng từ SAM 3 M0. EXP-053 còn chờ kết quả mask/OBB task 43.

Vì vậy:
- Hoàn thành task 43 để biết tỷ lệ mask và OBB đạt thực tế.
- Giữ M0 làm baseline tạm thời.
- Chỉ thử M2/M3 trên cùng box khi có bằng chứng M0 làm hỏng vết mảnh.
- Không dùng mIoU với mask sinh từ M0 để tuyên bố M0 thắng.
- Kiểm license SAM 3 trước khi dùng cho khách.
Đây là một nhánh quality refinement, không phải phương pháp giải quyết 77% vết chưa được phát hiện.
4. Thiết kế lại phép đánh giá: từ F1 đơn lẻ sang thước nhiều tầng
Tôi đề nghị thay thước ghép tâm một–nhiều làm chỉ số quyết định bằng một bộ thước phân tầng.
Tầng	Chỉ số chính	Vì sao
Coverage	Tỷ lệ vết được ít nhất một vùng proposal chạm	Đo nguồn có nhìn thấy vùng lỗi không
Localization	Precision/recall/F1 matching 1–1 ở IoU 0,3 và 0,5	Đo khả năng tạo box riêng cho từng lỗi
Budget	Recall@K, FP/ảnh, proposal/ảnh	Tránh tăng recall bằng nháp vô hạn
Thin defects	Recall theo độ rộng, độ dài, lớp	Không che thất bại ở vết mảnh
Classification	Top-1, Top-3, macro-F1, confusion	Tách gọi tên khỏi phát hiện
Segmentation	IoU/Dice với mask độc lập, tỷ lệ người chấp nhận	Đo mask thực sự
End-to-end	Tỷ lệ annotation đúng cả box, mask, OBB, class	Đo sản phẩm cuối
Human productivity	Phút/ảnh hoàn tất và chất lượng sau duyệt	Đo giá trị Stage 1

Hai thay đổi bắt buộc:

Thứ nhất, matching 1–1 phải là primary cho instance localization. Coverage một–nhiều được giữ làm diagnostic vì một box có thể bao phủ nhiều vết mà không thể thay thế nhiều annotation chính xác.

Thứ hai, cần báo quality–cost frontier: cùng số nháp được người duyệt, model nào tìm nhiều vết hơn? Một model trả 12 nháp/ảnh không thể chỉ so recall với model trả 2 nháp/ảnh mà bỏ qua công sửa.

Đối với mold hoặc hiện tượng kéo dài, cần thêm thước region-level riêng. Không thay đổi định nghĩa instance sau khi thấy model nào thắng.
5. Chương trình thực nghiệm đề xuất
Chương trình 4 giai đoạn

Đề xuất, chưa phải kết quả

1. Giai đoạn 0 — Measurement integrity
   
   Audit GT3, ontology, split, 1–1 matching, provenance và dữ liệu âm. Tạo valid từ train pool và xác nhận có holdout độc lập. Chạy lại scoring offline trên prediction đã lưu trước khi tiêu thêm GPU.
2. Giai đoạn 1 — Proposal rescue
   
   Chạy GPT G0/G1/G2, anomaly diagnostic và Qwen recognition/verifier pilot. So tại cùng ngân sách nháp. Đây là đường cold-start.
3. Giai đoạn 2 — Supervised local detector
   
   Chạy RF-DETR R0/R1 trên split đã khóa. Nếu có tín hiệu, thử augmentation vết mảnh và hard negatives. So với nguồn Stage 0 trên cùng validation.
4. Giai đoạn 3 — End-to-end và người dùng
   
   Ghép nguồn thắng với SAM 3, OBB, classifier; kiểm chất lượng mask và CVAT. Chạy micro-pilot manual vs assisted trước khi mở lô 30 ảnh. Khóa ứng viên và đánh giá trên holdout độc lập.

Ngân sách và luật dừng
Tôi đề nghị giới hạn từng nhánh bằng ngân sách GPU/API và số cấu hình, thay vì cấm trước một kỹ thuật có khả năng hữu ích.
Nhánh	Ngân sách thử ban đầu	Cổng mở tiếp
GPT	3 cấu hình G0/G1/G2	Tăng recall@K trên validation mà không làm FP vượt giới hạn đã khóa
Qwen	Recognition + verifier pilot	Có lợi ích vượt proposal-only
Anomaly	Heatmap diagnostic, sau đó 1 normal bank sạch	Có tín hiệu phân biệt lỗi và lành
RF-DETR	1-class và multi-class baseline	Vượt baseline ở cùng ngân sách proposal
SAM 3	Chấm task 43 trước	Chỉ ablate crop nếu mask vết mảnh không đạt
Classifier	Giữ top-3, thử crop có context	Top-1 hoặc thời gian chọn lớp cải thiện

Các mức ngân sách cụ thể phải dựa trên GPU thực tế, số video, tốc độ đo được và khả năng gán nhãn; không nên mặc định mọi EXP đều hoàn tất trong một giờ.
6. Những quyết định tôi không khuyến nghị
Không nên loại mold khỏi chỉ số chính để làm recall đẹp hơn. Mold chiếm tỷ trọng lớn trong GT3 và là một phần ontology LineVue hiện hành; chỉ loại nếu chuyên gia xác nhận nó không thuộc phạm vi yêu cầu.

Không nên chuyển toàn bộ sang RF-DETR và tuyên bố cold-start đã được giải quyết. Một detector huấn luyện bằng hàng trăm nhãn LineVue thuộc Stage 2, không phải giải pháp khách mới không có nhãn.

Không nên mặc định GPT tốt hơn Qwen ở mọi nhiệm vụ chỉ vì Qwen localization zero-shot kém. Recognition, verification và detection là ba năng lực khác nhau.

Không nên thay top-3 bằng top-10 hoặc bỏ NMS mà không đo số nháp trùng và thời gian người duyệt.

Không nên dùng kết quả GT3 đã phân tích nhiều lần làm phép xác nhận cuối cho model mới.

Và không nên khẳng định Stage 1 chắc chắn chậm hơn vẽ tay chỉ từ recall 0,23. Đó là tín hiệu bất lợi, nhưng thời gian và chất lượng sau duyệt vẫn phải được đo.
7. Bảng quyết định cuối cùng cho các restriction rules
Đây là bảng tôi đề nghị Andy dùng để phê duyệt thay đổi FID.
Restriction hiện tại	Quyết định	Lý do
Gold không được train/tuning	KEEP	Bảo vệ đánh giá
Tách theo video/cáp/đơn vị vật lý	STRENGTHEN	Tránh leakage
Một lượt GPT/ảnh	RELAX	Trần coverage đã được quan sát
GPT chỉ dùng prompt mở	RELAX	Cần thử mô tả đầy đủ ontology
Không thử class-aware search	CONDITIONAL RELAX	Chỉ mở nếu G2 còn bỏ lớp quan trọng
Qwen chỉ lọc anomaly top-3	RELAX	Không thể tìm lỗi nằm ngoài proposal
Qwen zero-shot A0–A11 không chạy lại	KEEP	Tránh lặp thí nghiệm đã yếu
QLoRA Qwen hoãn	KEEP FOR NOW	Chưa có bằng chứng đáng đầu tư
Normal bank từ ảnh Good khách	REPLACE	Nguy cơ học lỗi thành normal
Anomaly top-3 cố định	ABLATE	Chỉ sau khi kiểm heatmap
Box anomaly ô lưới	ABLATE	Hình học không phù hợp lỗi dài mảnh
SAM 3 M0 mặc định	KEEP TEMPORARILY	Chưa có mask độc lập đủ tốt để thay
Không train RF-DETR ở Stage 0	KEEP THE DISTINCTION	Nhưng chạy Stage 2 song song
Ghép tâm một–nhiều làm primary	REPLACE	Precision có thể lạc quan
Không tuning trên GT3	KEEP	GT3 đã là development evidence
Phải có README/approval mỗi EXP	KEEP, STREAMLINE	Truy vết tốt; có thể duyệt một kế hoạch nhiều nhánh
Hoãn đo công người vô thời hạn	CHANGE	Cần micro-pilot để quyết định giá trị sản phẩm

8. Tiêu chí thành công đề xuất
Tôi không đề nghị đặt một F1 duy nhất làm tiêu chí thành công. Cần ba cổng độc lập.

Gate A — Detection improvement. Ứng viên phải cải thiện instance recall hoặc recall@K trên validation khác nhóm, trong khi precision và FP/ảnh không suy giảm quá giới hạn khóa trước. Báo CI theo video/cáp. Nếu CI rộng, ghi INCONCLUSIVE.

Gate B — Annotation quality. Sau khi qua SAM 3, OBB và classifier, tỷ lệ annotation hoàn chỉnh phải cải thiện hoặc ít nhất không giảm ở các lỗi quan trọng. Không được lấy box recall làm đại diện cho chất lượng mask.

Gate C — Human productivity. AI-assisted phải giảm thời gian hoàn tất ảnh mà không làm tăng lỗi bỏ sót sau kiểm duyệt. Chỉ khi qua cổng này mới có cơ sở gọi Stage 1 là good enough theo mục tiêu sản phẩm.

Có thể đặt các ngưỡng định lượng cho từng cổng sau khi kiểm tra mức biến thiên trên validation/pilot. Việc tự chọn ngưỡng sau khi thấy kết quả holdout sẽ làm mất ý nghĩa xác nhận.
9. Chỉ thị cuối để nhóm triển khai
LINEVUE — FINAL TECHNICAL RECOMMENDATION
Trạng thái: Đề xuất phê duyệt kế hoạch cải thiện sau LVL-EXP-053 v0.4

Mục tiêu: Tăng độ chính xác thực tế của pipeline LineVue trong phát hiện, định vị, phân loại và tạo annotation; giảm công người gán nhãn; bảo đảm kết quả có thể tái lập và đánh giá độc lập.
Quyết định 1 — Sửa phương pháp đánh giá
Giữ nguyên toàn bộ kết quả EXP-053 đã công bố. Không ghi đè GT3 v1.3.

Bổ sung scoring 1–1 matching, recall@K, false positives/ảnh, recall theo lớp và kích thước, và coverage-level riêng.

Audit quy tắc defect instance, đặc biệt mold, cùng toàn bộ thay đổi GT3 v1.2 → v1.3.

Không dùng GT3 làm tập chọn cấu hình cho các cải tiến tiếp theo. Xác minh split theo đơn vị vật lý và tạo validation/holdout đủ điều kiện.
Quyết định 2 — Mở các giới hạn làm giảm detection coverage
Cho phép thí nghiệm GPT chia đoạn cáp, prompt trung tính bao phủ ontology và một nhánh class-aware có điều kiện.

Không giữ một lượt GPT/ảnh như giới hạn kiến trúc bắt buộc.

Cho phép kiểm tra Qwen recognition/verifier độc lập với anomaly top-3. Không mở lại 13 cấu hình zero-shot cũ.

Cho phép thay đổi thuật toán tạo box anomaly, sau khi đo được chất lượng heatmap và kiểm normal bank.

Mọi thay đổi phải có baseline, manifest, ngân sách và luật dừng được khóa trước.
Quyết định 3 — RF-DETR là nhánh local supervised chính
Chạy RF-DETR Small một lớp và nhiều lớp trên nhãn LineVue đã duyệt, cùng split và ngân sách train.

Đánh giá riêng mold, long scratch, deposit, vết mảnh và bóng.

Không dùng nhãn Gold hoặc ảnh chưa được xác nhận là âm để huấn luyện.

Không dùng kết quả RF-DETR supervised làm bằng chứng Stage 0 cold-start.
Quyết định 4 — Tạm giữ SAM 3, hoàn tất đo chất lượng
Hoàn thành đánh giá mask/OBB task 43. Không mở thêm ablation SAM 3 trước khi có kết quả.

Nếu M0 làm mất chi tiết vết mảnh, thử crop mode trên cùng box với thước mask độc lập.

Kiểm tra license trước khi đưa bất kỳ thành phần nào vào sản phẩm khách hàng.
Quyết định 5 — Đánh giá theo giá trị cuối cùng
Sau khi chọn được nguồn proposal có tín hiệu cải thiện, chạy end-to-end:

Proposal → SAM 3 → OBB → Classifier → CVAT → Human review.

Đo thời gian hoàn tất, lỗi bỏ sót, thao tác sửa/xóa/thêm và chất lượng nhãn cuối.

Thực hiện micro-pilot trước khi mở lô 30 ảnh. Không suy thời gian người từ F1.
Quyết định 6 — Kiểm soát tuyên bố kết quả
Mọi kết quả trên GT3 hiện tại được ghi là DEVELOPMENT.

Chỉ tuyên bố cải thiện độc lập khi model, threshold, ontology, matching và holdout đã khóa trước.

Nếu chưa đủ dữ liệu để xác nhận, kết luận INCONCLUSIVE và chỉ rõ dữ liệu còn thiếu.
Yêu cầu đầu ra của Claude
1. Bảng restriction rule: KEEP / RELAX / REPLACE / ABLATE, liên kết tới file code và quyết định gốc.
2. Báo cáo audit EXP-053 với kết quả scoring cũ và scoring mới.
3. Kế hoạch thí nghiệm GPT, Qwen, anomaly và RF-DETR, có baseline và điều kiện dừng.
4. Bảng ngân sách GPU/API/người và lịch triển khai.
5. Báo cáo kết quả theo class × defect width × video, kèm confidence intervals.
6. Quyết định GO / NO-GO / INCONCLUSIVE cho từng nhánh.
7. Kế hoạch xác nhận cuối trên dữ liệu độc lập.
Không yêu cầu viết lại toàn bộ pipeline trước khi có bằng chứng. Ưu tiên thay đổi nhỏ, đo được, có đối chứng và có khả năng đảo ngược.




10. Kết luận và mức độ chắc chắn
Nút thắt chính là proposal coverage
Bằng chứng mạnh

Thước ghép tâm đang làm precision lạc quan
Bằng chứng mạnh

Prompt hiện tại là nguyên nhân chính bỏ mold
Chưa xác nhận

RF-DETR sẽ vượt GPT trên LineVue
Chưa xác nhận

GPT chia đoạn sẽ tăng recall vết mảnh
Chưa xác nhận

SAM 3 là nút thắt chất lượng mask
Chờ task 43


Khuyến nghị cuối cùng của tôi: Phê duyệt chương trình cải thiện theo hai đường song song — GPT/anomaly/Qwen cho cold-start và RF-DETR cho local supervised — nhưng đặt việc sửa thước và kiểm soát split lên trước. Không nên giữ các restriction về prompt, số lượt tìm kiếm, top-K hoặc cách tạo box chỉ vì chúng đã được ghi trong FID cũ.

Điểm quan trọng nhất là chuyển từ câu hỏi “Làm sao tăng F1 trên GT3?” sang “Làm sao phát hiện đúng nhiều lỗi vật lý hơn, tạo annotation chính xác hơn, và giảm công người trên video LineVue chưa từng dùng để phát triển?”

Đó là tiêu chuẩn phù hợp để quyết định LineVue thực sự tiến bộ.