LineVue — Đánh giá phương án chạy lại Stage 0 (FID-018)
APPROVE WITH REVISION
Kết luận: Tôi đồng ý cần chạy lại Stage 0 trên đúng dữ liệu LineVue, nhưng không nên chỉ chạy lại các model để lấy P/R/F1. Phương án FID-018 đã đi đúng hướng khi quay về yêu cầu gốc của James: một hệ thống gán nhãn có AI hỗ trợ, phục vụ nhiều khách, trong đó tiêu chí Good enough? là tiết kiệm công gán nhãn mà không làm giảm chất lượng, chứ không phải một ngưỡng F1 tùy ý.

Tôi đề nghị sửa thiết kế trước khi chạy, không phải làm lại toàn bộ nghiên cứu.
1. Đánh giá tổng thể
Thành phần	Quyết định	Nhận xét
Class Card 3 tầng	Giữ, bổ sung	Đúng hướng cho hệ thống nhiều khách
Tìm vùng không cần lớp	Giữ làm baseline	Tránh VLM tự đặt tên tùy ý
SAM 3 → mask → OBB	Giữ	Nhưng không được coi mask là đúng khi chưa có thước độc lập
Gọi tên bằng anchors	Thử có đối chứng	Chưa chứng minh trên LineVue
Bóng râm là non-defect	Giữ, làm rõ	Phải phân biệt bóng che lỗi và bóng bị nhầm thành lỗi
GT3 v1.2	Sửa giao thức	Tránh làm hỏng tính độc lập của thước
Ô 5 dựa trên giờ công	Đúng mục tiêu	30 ảnh chỉ đủ pilot, không đủ chứng minh tổng quát
Stage 0 → Stage 1 → Stage 2	Giữ	Thêm cổng chất lượng và kiểm soát chi phí

Từ dữ liệu hiện có, có ba nguyên nhân khiến tôi không khuyến nghị chạy nguyên phương án:
1. GT3 mới có 24 ảnh, chỉ 2 ảnh lành. Chưa đủ để kết luận đáng tin về tỷ lệ báo nhầm trên ảnh Good, nhất là khi thư mục Good của khách chứa nhiều lỗi.
2. Thước và ontology chưa ổn định. GT3 được vẽ theo 7 lớp Hydro trước đây, còn LineVue đã chuyển sang 6 lớp, có thêm discoloration.
3. Hiệu quả thực tế của nháp AI chưa được đo theo thời gian. Một kết quả có precision tốt vẫn có thể làm người gán nhãn chậm hơn — trường hợp s1b002 đã cho thấy 76 nháp Qwen bị xóa, chỉ giữ 18 và phải thêm 24.
Đây là các vấn đề phương pháp, không phải lỗi cần giải bằng model lớn hơn.
2. Q1 — Class Card 3 tầng
Quan điểm: Giữ thiết kế, nhưng phải biến Class Card thành một hợp đồng dữ liệu có phiên bản.

Ba tầng domain/ROI, detect_prompt và classes/anchors phù hợp với tinh thần Type, anchors, prompts. Tuy nhiên, cách hiểu này là diễn giải hợp lý của nhóm, không phải định nghĩa được James xác nhận.

Tôi đề nghị bổ sung các trường sau:
Trường	Tác dụng
schema_version, project_id, customer_id	Cách ly khách và kiểm soát thay đổi
roi_definition, exclusion_zones	Xác định vật cần kiểm và vùng không chấm
class_id, display_name, definition	Danh tính lớp ổn định
positive_criteria, negative_criteria	Quy tắc có/không có lỗi
aliases	Chuẩn hóa từ đồng nghĩa
anchor_ids, anchor_source_split	Truy nguồn ảnh mẫu
min_visible_size, box_policy, mask_policy	Chuẩn vẽ và kích thước có thể chấm
ignore_policy, uncertain_policy	Xử lý vùng không thể phân xử
ontology_version, approval_status	Khóa ontology trước đánh giá

Đặc biệt, ví dụ nồi hơi có lớp steam leak không nhất thiết là lỗi nhìn thấy được trong ảnh RGB tĩnh. Class Card phải có sensor_modality và observable_evidence, nếu không hệ thống có thể bị yêu cầu nhận diện hiện tượng mà cảm biến không quan sát được.

Nguồn: Đề bài FID-018 §F; chuẩn tham khảo W3C DCAT 3 cho metadata dataset và Datasheets for Datasets cho tài liệu hóa dữ liệu. Đây là tài liệu tham khảo thiết kế, không phải tiêu chuẩn bắt buộc cho Class Card.

Độ tin cậy: Cao về yêu cầu phiên bản, truy nguồn và quy tắc gán nhãn; vừa về cách diễn giải ý định James.
3. Q2 — Prompt tìm lỗi: nên thử biến thể nào?
Quan điểm: Chỉ nên thử một bộ ablation nhỏ, không mở lại prompt search hàng loạt.

Đề xuất 3 nhánh:
Nhánh	Prompt	Mục đích
P0	Một câu mở, không hỏi tên lớp	Baseline localization
P1	P0 + mô tả hiện tượng lỗi LineVue + điều kiện loại trừ bóng	Kiểm tra ngữ cảnh
P2	Một lượt yêu cầu tìm vùng và chọn class_id từ danh sách đóng	Kiểm tra việc ràng buộc từ vựng có giúp hay gây mất recall

Không ưu tiên hỏi từng lớp: nhóm đã đo GPT báo có lỗi trong khoảng 50% lượt hỏi về lớp vắng, và cùng một vùng bị gán nhiều lớp.

Câu “shadows are NOT defects” có thể giúp model tránh một số false positives, nhưng không được coi là bộ lọc đáng tin nếu chưa đo. Bóng có thể che một lỗi thật, nên không được loại toàn bộ vùng có bóng.

Cần đo theo từng nhánh: box TP/FP/FN, recall, nháp/ảnh, FP trên vùng bóng, và thời gian người sửa. Giữ preprocessing giống nhau, không thay prompt và cách crop cùng lúc.

Nguồn: FID-018 §D, kết quả prompt theo lớp và bóng râm; phương pháp kiểm soát biến là khuyến nghị thiết kế thí nghiệm.

Độ tin cậy: Cao về việc không lặp prompt search không giới hạn; vừa về lợi ích của P1/P2.
4. Q3 — Chuẩn hóa tên lỗi
Quan điểm: Alias là cần thiết nhưng không đủ. Không nên cho VLM tự đặt tên rồi dùng alias để ép mọi tên vào lớp.

Ví dụ gouge đã được phân thành 17 crushed và 10 long scratch. Vì vậy, gouge là tên mơ hồ, không thể ánh xạ tất định thành một class_id.

Tôi đề xuất thứ tự:
1. Ưu tiên output danh sách đóng khi thử VLM gọi tên.
2. Alias chỉ ánh xạ tên một nghĩa; tên mơ hồ trả về needs_visual_classification.
3. Gọi tên bằng ảnh vùng lỗi và anchors, không chỉ dựa vào chuỗi chữ.
4. Nếu điểm các lớp gần nhau, trả uncertain để người duyệt thay vì ép lớp.
Tách hai độ đo: localization correctness và class correctness conditional on a matched region. Nếu model khoanh đúng nhưng gọi sai tên, phải ghi lỗi classification, không gộp thành lỗi localization.

Nguồn: FID-018 §D: 75 box GPT có 22 tên tự do và alias mơ hồ.

Độ tin cậy: Cao.
5. Q4 — Gọi tên bằng anchors: phương án nào tốt nhất?
Quan điểm: Với LineVue hiện tại, nên bắt đầu bằng DINOv2 kNN trên crop vùng lỗi, nhưng không được mặc định đây là phương pháp thắng vì kết quả tốt trên Hydro.

Nên so ba nhánh trên cùng các vùng lỗi do người xác nhận, trước khi ghép với detector:
Nhánh	Phương pháp	Ưu điểm	Rủi ro
C0	DINOv2 embedding + cosine kNN	Nhẹ, dễ cập nhật anchors, không train	Dễ học ánh sáng và nền cáp thay vì lỗi
C1	Logistic regression trên embedding DINOv2	Có thể học ranh giới lớp tốt hơn kNN	Ít nhãn, mất cân bằng lớp
C2	VLM chọn một lớp trong danh sách đóng, có anchors trong prompt	Dùng thông tin ngữ cảnh	Chậm, có thể bị ảnh mẫu dẫn sai

SAM 3 nên làm nhiệm vụ segmentation, không phải classifier mặc định. Nếu thử khả năng dùng exemplar của SAM 3, phải xác minh checkpoint và API hiện tại thực sự hỗ trợ đúng cơ chế đó.

Số anchors: Tôi đề nghị pilot với 1, 3, 5 và 10 anchors/lớp, rồi dùng tất cả anchors hợp lệ ở một nhánh đối chứng. Đây là các mức để đo learning curve, không phải số mẫu tối ưu đã được chứng minh.

Với các lớp gần như chưa có nhãn như bent, broken, welded, không được suy kết quả từ Hydro sang LineVue. Các lớp này hiện cũng không nằm trong ontology LineVue đã quyết định.

Rò rỉ dữ liệu: Không chỉ loại cùng ảnh. Cần tách anchors và thước theo video, cáp hoặc đơn vị vật lý; nếu không, classifier có thể nhận ra điều kiện chụp thay vì hiện tượng lỗi.

Nguồn: FID-018 §D, §E, §H; DINOv2 — Learning Robust Visual Features without Supervision.

Độ tin cậy: Cao về thiết kế so sánh; vừa về việc DINOv2 kNN là lựa chọn tốt nhất.
6. Q5 — Xử lý bóng râm
Quan điểm: Đúng khi xem bóng râm là nguồn nhiễu quan trọng, nhưng không nên biến bóng thành một lớp lỗi xuất ra annotation.

Tôi đề xuất ba trạng thái phân biệt:
- defect: có bằng chứng lỗi vật lý.
- nuisance: bóng, phản quang hoặc hiệu ứng ánh sáng gây nháp sai.
- ignore/occluded: vùng không thể xác định có lỗi hay không do che khuất hoặc chất lượng ảnh.
Đối với 30–50 box bóng dự kiến, nên lấy mẫu theo nhiều video, độ đậm, vị trí trên cáp và hình dạng bóng. Không coi các box đó là đại diện cho toàn bộ phân bố bóng.

Thử hai cơ chế riêng:

N0 — lọc hậu xử lý: dùng mẫu bóng để huấn luyện bộ phân loại nhẹ nhận biết nháp bóng, nhưng chỉ loại nháp khi đủ chắc chắn. Cần đo số TP bị loại nhầm.

N1 — hard-negative training: đưa các vùng bóng đã xác nhận không có lỗi vào dữ liệu huấn luyện RF-DETR. Với detector một lớp, các vùng này có thể là background/hard negatives; không nhất thiết tạo lớp shadow thứ hai.

Không nên đưa ảnh bóng chưa rà soát toàn bộ thành ảnh âm, vì lỗi thật có thể tồn tại ngay dưới bóng.

Nguồn: FID-018 §C–E; cách dùng hard negatives là khuyến nghị phương pháp.

Độ tin cậy: Cao.
7. Q6 — Cổng ô 5: 30 ảnh và 50% mask có đủ không?
Quan điểm: 30 ảnh đủ làm pilot vận hành, chưa đủ để xác nhận lợi ích thời gian ổn định hoặc chất lượng tương đương.

Điểm quan trọng nhất là phải đo thời gian để hoàn thành một ảnh đạt chất lượng, không chỉ thời gian thao tác trên những nháp được giữ.

Đề xuất đo:
Chỉ số	Vai trò
Phút/ảnh hoàn tất	Primary về năng suất
Phút/vết được xác nhận	Phụ, kiểm soát độ khó
Số vết bị bỏ sót sau khi người duyệt	Cổng an toàn chất lượng
Box/mask/class/OBB đạt chuẩn	Chất lượng đầu ra
Số thao tác xóa, sửa, thêm	Phân tích công sức
Tỷ lệ nháp được giữ nguyên	Phân tích mức hữu ích
Thời gian AI/GPU và tiền API	Chi phí hệ thống
Mức độ tin theo nháp AI	Phát hiện automation bias

Mốc ≥50% mask đạt không nên là cổng cứng vì:
- 50% mask có thể đúng nhưng 50% còn lại sửa rất lâu.
- AI có thể bỏ sót lỗi, khiến người duyệt mất thời gian tìm lại.
- Mask đạt có thể được định nghĩa quá dễ nếu chỉ nhìn IoU với mask do máy tạo.
- Nhiều box lỗi giả có thể khiến người gán nhãn chậm hơn.
Thiết kế pilot tốt hơn
Chia khoảng 30 ảnh thành 15 cặp theo video, số lỗi dự kiến, độ khó, ánh sáng và bóng. Trong mỗi cặp, phân ngẫu nhiên một ảnh vào nhánh AI-assisted, ảnh kia vào manual.

Không chia 15 ảnh đầu làm AI, 15 ảnh sau làm manual vì người gán nhãn có thể học dần theo thời gian.

Nên luân phiên hai chế độ theo thứ tự ngẫu nhiên có cân bằng. Người gán nhãn phải kiểm tra toàn ảnh ở cả hai chế độ, không chỉ các vùng AI đánh dấu.

Sau mỗi ảnh, lưu thời gian bắt đầu/kết thúc, thời gian nghỉ, số thao tác, nhãn cuối. Chất lượng cần được audit mù ít nhất trên một mẫu, lý tưởng là toàn bộ 30 ảnh bởi người độc lập. Nếu chỉ một người vừa gán vừa audit, phải ghi giới hạn này.

Quyết định pilot: Chỉ tiếp tục AI-assisted khi có tín hiệu tiết kiệm thời gian và không có bằng chứng tăng bỏ sót lỗi nghiêm trọng. Nếu chênh lệch nhỏ, kết luận INCONCLUSIVE, không ép PASS.

Nguồn: FID-018 §F–H; nguyên tắc thiết kế paired randomized pilot.

Độ tin cậy: Cao.
8. Q7 — GT3 có còn là thước độc lập sau khi sửa nhãn?
Quan điểm: Có thể giữ GT3 làm thước đánh giá có điều kiện, nhưng không được gọi là thước xác nhận hoàn toàn chưa từng bị ảnh hưởng bởi model.

GT3 hiện có 24 ảnh, 132 box, được vẽ mù ban đầu. Đây là một bước tiến lớn so với Gold dev dựng từ proposal. Tuy nhiên, có ba vấn đề:
1. Người vẽ đã tiếp xúc với các nháp AI sau khi tạo GT3.
2. Ontology thay đổi từ 7 lớp Hydro sang 6 lớp LineVue.
3. Các hiện tượng discoloration, sơn và keo có thể đã bị bỏ qua khi vẽ ban đầu.
Không sửa GT3 thì thước sai định nghĩa mới. Sửa không kiểm soát thì thước mất tính độc lập. Cách xử lý tốt nhất là sửa có truy vết.
Giao thức GT3 v1.2
- Đóng băng GT3_v1.0, không ghi đè.
- Khóa ontology LineVue v1.0 và rubric trước khi sửa.
- Mở ảnh gốc không có overlay AI, không hiển thị prediction hoặc provenance.
- Rà toàn bộ 24 ảnh, không chỉ 31 box other. Phải tìm cả lỗi mới chưa có box.
- Lưu từng thay đổi: thêm, xóa, đổi lớp, sửa hình học, lý do và người duyệt.
- Tách thay đổi do cập nhật ontology khỏi thay đổi do phát hiện thiếu lỗi.
- Đóng băng GT3 v1.2 trước khi chạy và xem kết quả Stage 0 mới.
Vì Andy đã từng xem nháp, giao thức này giảm nhưng không loại bỏ hoàn toàn nguy cơ thiên lệch. Nếu cần phép thử xác nhận nghiêm ngặt, nên dùng thêm ảnh mới từ hold được vẽ blind-first, hoặc một người thứ hai độc lập.
GT3 có đủ lớn không?
Ảnh
24


Box
132


Ảnh lành
2



GT3 có thể dùng để sàng lọc các khác biệt lớn về localization. Nhưng 2 ảnh lành hoàn toàn không đủ để ước lượng ổn định false-positive rate trên ảnh Good. Với lớp hiếm, 132 box tổng cộng cũng không bảo đảm đủ mẫu theo lớp.

Tôi đề xuất dùng GT3 làm thước development đã khóa, đồng thời giữ test nguyên trạng và xây một tập xác nhận bổ sung theo đơn vị vật lý. Không nhất thiết phải vẽ hàng trăm ảnh ngay: ưu tiên thêm ảnh lành đã xác minh, ảnh có bóng mạnh, ảnh lỗi mảnh và các nhóm video chưa đại diện.

Nguồn: FID-018 §C, §F, §H.

Độ tin cậy: Cao.
9. Q8 — Thứ tự triển khai tối ưu
Quan điểm: Thứ tự đề xuất nhìn chung đúng, nhưng cần tách Stage 0 thành kiểm tra chất lượng kỹ thuật và kiểm tra hiệu quả công người. Không cần chờ mọi nghiên cứu về prompt, anchors hoặc SAM 3 hoàn tất mới bắt đầu Stage 1.
1. Khóa Class Card và sửa GT3
   
   Hoàn tất ontology, rubric, audit 24 ảnh; kiểm tra split theo đơn vị vật lý và khóa cấu hình các baseline.
2. Chạy Stage 0 trên LineVue
   
   Chấm nguồn local mặc định S4+S5, GPT S2 nếu được phép, Qwen baseline đã khóa, SAM 3 và bộ gọi tên trên cùng ảnh, cùng luật matching. Không chọn cấu hình bằng thước xác nhận.
3. Kiểm tra chất lượng đầu ra
   
   Chấm riêng box, mask, OBB, class; kiểm tra vết bỏ sót và vùng bóng. Không dùng mIoU với mask SAM 3 làm Gold.
4. Pilot Stage 1 — 30 ảnh
   
   So AI-assisted với manual, đo thời gian, chất lượng nhãn cuối, số nháp bị xóa và số lỗi bị bỏ sót.
5. Train RF-DETR Stage 2
   
   Chỉ dùng nhãn train đã duyệt. Giữ split theo video/cáp, bao gồm ảnh âm đã kiểm toàn ảnh. Bắt đầu một lớp defect.
6. Lô Stage 2 đầu tiên
   
   Dùng RF-DETR tạo nháp cho ảnh mới, người sửa, đo thời gian và chấm model đã khóa. Chỉ giữ model mới nếu có lợi ích được xác nhận theo tiêu chí đã định.

Những gì nên hoãn
Không nên để QLoRA Qwen, SAM 3 crop ablation mới, thử nhiều prompt hoặc tối ưu classifier đa lớp chặn đường triển khai này.

Cũng không nên bỏ Qwen khỏi phép so Stage 0: yêu cầu của James có nhánh local Qwen, nên cần báo cáo công bằng kết quả Qwen đã khóa, kể cả khi kém. Nhưng không cần chạy lại cả 13 cấu hình.

Nguồn: FID-018 §A, §D–H.

Độ tin cậy: Cao.
10. Q9 — Những giả định có thể đang sai
Đây là các điểm tôi cho rằng nhóm cần kiểm tra nghiêm túc nhất.
Rủi ro	Vì sao nguy hiểm	Cách khắc phục
Một người không chuyên vừa xây Gold vừa quyết định lỗi	Có thể tạo nhãn nhất quán nhưng sai về mặt kỹ thuật	Nhờ khách hoặc chuyên gia xác nhận rubric và một mẫu bất đồng
Coi GT3 là độc lập hoàn toàn	Vẽ mù ban đầu không xóa được ảnh hưởng từ các lần xem nháp sau đó	Lưu provenance, tách dev và xác nhận mới
Dùng kết quả Hydro để định chuẩn box LineVue	Hai miền khác nhau; box theo bề rộng sợi có thể không phù hợp mọi lỗi LineVue	Xin khách xác nhận quy tắc hình học trên ảnh LineVue
Tìm vùng không cần lớp luôn tốt hơn	Một số lỗi cần kiến thức về hiện tượng mới phát hiện được	Giữ một ablation class-aware có kiểm soát
Anomaly top 3–5 đủ cho người gán nhãn	Recall thấp có thể tạo cảm giác ảnh đã được kiểm tra đầy đủ	Bắt buộc kiểm toàn ảnh, đo lỗi bị bỏ sót
Class Card dùng chung mọi khách	Loại cảm biến, vật liệu, lỗi và ontology khác nhau	Dùng schema chung nhưng cấu hình và model theo dự án
Alias giải quyết được tên lỗi	Tên mơ hồ như gouge không ánh xạ một-một	Dùng phân loại dựa trên ảnh và trạng thái uncertain
Ảnh thư mục Good dùng làm normal bank	Phần lớn mẫu kiểm tra thực tế có lỗi	Chỉ dùng ảnh lành đã xác minh hoặc phương pháp chịu nhiễm có kiểm chứng
F1 tốt nghĩa là công cụ tốt	Nháp sai và bỏ sót làm tăng thời gian người sửa	Đo chất lượng và phút/ảnh hoàn tất
Stage 2 tự cải thiện sau mỗi vòng	Nhãn mới có thể nhiễu, mất cân bằng hoặc quá ít	So với model trước trên thước khóa, không tự động promote

Một rủi ro nữa cần đưa lên P0: đầu ra OBB có thể đúng theo mask nhưng sai theo hình học lỗi thật. Nếu mask bao gồm nền cáp, OBB chỉ là hình chữ nhật xoay của một mask sai. Phải kiểm riêng tính hợp lệ của OBB và khả năng chỉnh sửa trong CVAT.
11. Quyết định cuối cho FID-018
Kiến trúc Stage 0
APPROVE

Class Card 3 tầng
REVISE

GT3 v1.2
REVISE FIRST

Prompt / anchors experiments
LIMITED ABLATION

Stage 1 pilot 30 ảnh
APPROVE AS PILOT

Stage 2 RF-DETR
APPROVE AFTER LABEL AUDIT


Đề xuất tiêu chí nghiệm thu Stage 0
Không dùng một ngưỡng F1 cố định làm điều kiện duy nhất. Tôi đề nghị khóa các tiêu chí sau trước khi chạy:
Nhóm	Điều kiện nghiệm thu
Tái lập	Cùng ảnh, model, prompt, preprocessing, threshold, manifest và run record
Cách ly dữ liệu	Không lẫn khách, không lấy ảnh thước làm train/anchors
Detection	P/R/F1, recall theo loại lỗi, FP/ảnh, đặc biệt trên ảnh bóng
Segmentation	Mask IoU/Dice với mask độc lập, tỷ lệ mask cần sửa
Classification	Top-1/top-3, confusion matrix, uncertain rate
Annotation	Box + mask + OBB + class_id hợp lệ, import/export CVAT
Năng suất	Phút/ảnh, số thao tác, tỷ lệ lỗi bỏ sót sau duyệt
Chi phí	GPU giây/ảnh, API USD/ảnh, thời gian người

Đối với một sản phẩm có AI hỗ trợ, Stage 0 không cần chứng minh AI hoàn hảo. Nó phải cung cấp đủ bằng chứng để quyết định nên cho người sửa nháp hay gán từ đầu, trên đúng dữ liệu khách và đúng loại lỗi.

Khuyến nghị cuối: Sửa GT3 và Class Card trước, chạy một vòng Stage 0 có đối chứng giới hạn, sau đó nhanh chóng thực hiện pilot người dùng 30 ảnh. Đừng biến Stage 0 thành một chuỗi thử nghiệm model vô hạn. Giá trị quyết định của LineVue nằm ở việc nhãn cuối đúng hơn hoặc tương đương, với ít công người hơn, và có thể dùng quy trình đó để huấn luyện detector local qua Stage 2.