Cross-check cuối LVL-FID-018 v1.3 — trước khi coding
REVISE BEFORE CODING
Tôi đã đọc bản FID-018 v1.3 đính kèm, bao gồm §3.4 có hiệu lực, tiêu chí §4, test §5 và lịch sử quyết định. Kiến trúc tổng thể đủ tốt để triển khai, nhưng bản hiện tại chưa nên được duyệt nguyên trạng cho coding.

Có 4 lỗi chặn cần sửa trước, đặc biệt liên quan đến quyết định mới về mold, tính hợp lệ của VALID_SELECTION, cách tính recall@K và các test đang mâu thuẫn với thí nghiệm.
1. Bốn vấn đề P0
P0	Vấn đề	Hậu quả nếu coding ngay
01	mold vẫn là lớp chính, trong khi đang cân nhắc loại	Coding theo ontology sai mục tiêu
02	VALID_SELECTION chỉ tách group_id, chưa bảo đảm độc lập theo video/cáp	Kết quả có thể lạc quan
03	Quy tắc prompt test bắt buộc câu loại trừ nhưng EXP-054 lại thử bỏ câu lọc	Test đỏ với cấu hình hợp lệ
04	Recall@5/10 chưa quy định đầy đủ cách xếp hạng giữa GPT, RF-DETR và anomaly	So sánh nguồn không công bằng

P0-01 — Chốt mold trước khi coding
FID hiện ghi:
- §3.4.2(6): Mold giữ trong số chính.
- §3.4.3: Mở nhánh GPT R3 khi mold ≤ 5/82.
- §3.4.4: N4 được đánh giá theo ontology có mold.
- §3.0: ontology hiện hành v1.5 gồm bảy lớp lỗi, trong đó có mold.
Nhưng cuộc thảo luận mới nhất đã mở khả năng loại mold khỏi phạm vi phát hiện.

Đây là thay đổi yêu cầu sản phẩm, không phải chỉnh một threshold.

Khuyến nghị: Chưa xóa mold khỏi dữ liệu. Nếu Andy xác nhận mold ngoài phạm vi sản phẩm, cập nhật ontology lên v1.6 với trạng thái nuisance hoặc ignore được định nghĩa rõ, giữ GT3 v1.3 và tạo evaluation view mới.

Đồng thời phải sửa điều kiện mở R3. Không được giữ gate mold ≤ 5/82 nếu mold không còn là defect mục tiêu.
P0-02 — VALID_SELECTION chưa đủ chặt
FID §3.4.2(1) quy định lấy ảnh đã vẽ hết từ train_fit, tách group_id, dùng làm validation chung để chọn mọi cấu hình.

Nhưng §3.0 ghi anchors chung video với GT3 ở 12/13 video. Điều đó cho thấy group_id không tự động bảo đảm độc lập vật lý.

Cần sửa:
- Khóa manifest train/valid trước mọi thử nghiệm.
- Ưu tiên tách theo video/inspection run hoặc cable identity thực tế.
- Kiểm tra trùng ảnh, near-duplicate, frame liền kề và nguồn anchors.
- RF-DETR không được train trên valid.
- Normal bank không được dựng từ valid.
- GPT/Qwen không được dùng valid làm exemplar hoặc anchors.
- Nếu không thể tách vật lý hoàn toàn, ghi rõ mức độc lập đạt được, không tuyên bố generalization.
Quan trọng: Cùng một validation có thể dùng để chọn nhiều nhánh trong vòng development, nhưng càng thử nhiều cấu hình càng có selection bias. Vì vậy phải giới hạn số nhánh và dành holdout cho xác nhận.
P0-03 — Mâu thuẫn prompt và unit test
§3.4.3 EXP-054 thử nhánh bỏ câu lọc may need repair và natural wear, trong khi §3.4.6 và §5 quy định mọi prompt phải có câu loại trừ bóng/phản quang.

Đây là hai loại câu khác nhau:
- Câu giới hạn phạm vi đối tượng: chỉ xét thân cáp.
- Câu giới hạn ngữ nghĩa lỗi: bóng, phản quang, mòn tự nhiên, lỗi cần sửa chữa.
Không nên gộp chúng thành một validation rule.

Sửa test thành:
- Bắt buộc câu giới hạn thân cáp ở mọi nhánh theo QĐ 134.
- Cho phép bật/tắt những câu lọc ngữ nghĩa thuộc ablation.
- Ghi chính xác prompt text/hash của từng nhánh.
- Không để test từ chối một nhánh mà thiết kế thí nghiệm đã phê duyệt.
Nếu muốn giữ câu loại trừ bóng trong mọi nhánh, thì phải mô tả rõ EXP-054 không kiểm tác động của việc bỏ câu loại trừ bóng, mà chỉ kiểm các câu lọc còn lại.
P0-04 — Chuẩn hóa recall@K
FID đã tiến bộ khi đổi số chính từ ghép tâm một–nhiều sang 1–1, nhưng R@5/10 còn thiếu một quy tắc kỹ thuật thiết yếu: box nào được chọn trước?

GPT có thể không trả confidence tương đương RF-DETR. Anomaly score cũng không cùng thang.

Nếu N4 gộp cả ba nguồn rồi sắp xếp trực tiếp theo score gốc, kết quả không hợp lệ.

Cần quy định trước:
1. Ranking trong từng nguồn.
2. Cách chọn box giữa các nguồn khi gộp.
3. Dedup/NMS, provenance và luật xử lý cùng một vết.
4. Tie-breaking tất định.
5. Box thiếu confidence.
6. Trường hợp ảnh có ít hơn K box.
7. So sánh cả nguồn độc lập và N4 theo cùng ngân sách.
Tôi đề nghị dùng một source-quota hoặc round-robin ranking cố định làm baseline N4. Score calibration chỉ được học trên VALID_SELECTION, không trên GT3.
2. Các vấn đề P1 nên sửa cùng lần này
Mục FID	Phát hiện	Sửa trước triển khai
§2, §3.4	ontology_version tăng khi thay prompt hoặc alias, nhưng chưa tách rõ ontology và experiment config	Dùng ontology_version cho định nghĩa lớp; prompt_version/config_hash cho prompt. Alias đổi nghĩa lớp mới tăng ontology
§3.4.3	Điều kiện B1 thắng dựa trên KTC không chứa 0 với valid có thể rất nhỏ	Cho phép INCONCLUSIVE; không ép chọn winner
§3.4.3 EXP-056	112 ảnh/679 box chưa chắc đủ độc lập và cân bằng cho 2×2 + đường học	Kiểm manifest, lớp và số nhóm trước; không hứa thời gian train 1–2 giờ
§3.4.4	N4 = union ba nguồn + Qwen, chưa định nghĩa fallback nếu Qwen loại hết proposal	Bắt buộc báo trước/sau verifier, số TP bị loại, và nhánh không verifier
§3.4.5	Micro-pilot 6 ảnh có thể bị ảnh hưởng bởi độ khó từng ảnh	Ghép 3 cặp theo độ khó, random hóa D/M, ghi đây là feasibility chứ không xác nhận hiệu quả
§3.3 vs §3.4	Stage 2 sau M0 ở lịch cũ, nhưng RF-DETR trước M0 ở vòng 2	Chỉ §3.4 là lịch hiệu lực; đánh dấu §3.3 là lịch lịch sử
§4	“KTC chồng nhau” được dùng như tiêu chuẩn không thắng	Dùng KTC của hiệu số ghép cặp, không chỉ xem hai KTC riêng có chồng nhau
§5	Test mapping 8→6 lớp và kiểm hình học v1.1→v1.2 thuộc giai đoạn cũ	Giữ regression tests, thêm test ontology v1.5/v1.6 và GT3 v1.3
§3.4.2	Ghép tâm 1–1 là số chính nhưng có thể chấp nhận box lớn phủ nhiều nền	Giữ IoU 0,3/0,5 và coverage; thêm box area ratio hoặc excess-background diagnostic
§3.4.3	EXP-055 có hai normal banks nhưng nguồn vùng lành có thể chưa rà đủ	Kiểm trạng thái reviewed-full-image và vùng ignore trước khi tạo bank

Một lưu ý riêng về mold: nếu chuyển sang nuisance, không được đơn giản xóa 82 box khỏi Gold rồi tính lại precision. Prediction chồng lên mold phải được xử lý theo một luật thống nhất: tính là false positive, hay bỏ qua nếu vùng được định nghĩa ignore. Hai lựa chọn cho kết quả khác nhau.
3. Những phần đã đủ tốt — giữ nguyên
Tôi không khuyến nghị viết lại FID từ đầu. Các phần sau đã có cơ sở kỹ thuật tốt và nên giữ:
- Class Card có phiên bản, tách dữ liệu khách và bảo vệ anchors khỏi Gold.
- Hai tầng đánh giá predicted-box và oracle-box, tránh lấy chất lượng classifier trên box người làm chất lượng pipeline.
- Ba mức thước VALID_SELECTION, DEV_DIAGNOSTIC và FINAL_HOLDOUT.
- Ghép tâm 1–1 là primary, một–nhiều chỉ là coverage diagnostic.
- RF-DETR 2×2 để phân biệt lợi ích của crop dải cáp với lợi ích của multi-class.
- Heatmap diagnostic trước khi dựng lại normal bank, tránh tiêu GPU không có cơ sở.
- Qwen verifier có luật dừng, không tiếp tục vô hạn.
- SAM 3 M2 chờ task 43, tránh tối ưu tầng sau khi detection chưa đạt.
- Ba cổng A/B/C: tìm vùng, annotation hoàn chỉnh và năng suất người.
- Giữ lịch sử GT3 và EXP-053, không sửa kết quả cũ.
Đây là những quyết định hợp lý để triển khai sau khi giải quyết P0.
4. Điều kiện duyệt coding
Có thể coding ngay các module không phụ thuộc quyết định mold

Scoring 1–1, recall@K framework, split audit, tọa độ tile, provenance, run manifest, regression tests và kiểm tra isolation.

Chưa nên chạy thí nghiệm chính thức

Cho tới khi ontology, VALID_SELECTION, prompt ablation và ranking N4 được khóa, cùng README EXP-054/055/056 được phê duyệt.

5. Chỉ thị sửa FID-018 gửi Claude
FINAL CROSS-CHECK — LVL-FID-018 v1.3
Decision: REVISE BEFORE CODING — four P0 corrections.

Do not rewrite the FID or reopen previously approved decisions unnecessarily. Keep §3.4 as the authoritative Round 2 execution plan.
P0-01 — Mold scope
Andy is considering removing mold from the target defects. Do not assume this decision has been approved.

Before locking the ontology, request one explicit decision: KEEP mold as target defect, or EXCLUDE mold from target detection.

If excluded:
- Preserve GT3 v1.3 and all EXP-053 results.
- Create a versioned evaluation view.
- Define whether mold is nuisance or ignore, including scoring behavior.
- Remove mold-based R3 triggers and update class-specific gates.
- Update Class Card, test fixtures, report labels and run manifests.
- Do not erase historical mold annotations.
P0-02 — Validation integrity
Create and audit a fixed VALID_SELECTION manifest before experiments.

Check image, group_id, video/inspection run, physical cable identity where available, near-duplicates, anchor overlap, normal-bank overlap and RF-DETR training overlap.

Use the same valid selection for model comparisons when appropriate, but ensure it is excluded from all training, anchors and normal-bank fitting.

If physical independence cannot be guaranteed, report the limitation and prohibit independent-generalization claims.
P0-03 — Prompt ablation consistency
Separate mandatory cable-ROI instructions from optional semantic filtering instructions.

Tests must accept every explicitly approved ablation arm.

Record exact prompt text, prompt hash, crop config and model parameters. State which individual prompt effects are identifiable and which are confounded.
P0-04 — Proposal ranking and matching
Specify deterministic ranking for each source and merged N4.

Do not directly compare uncalibrated GPT, RF-DETR and anomaly confidence scores.

Define source quotas or deterministic interleaving, NMS, provenance, tie-breaking, missing scores and fewer-than-K behavior.

Use 1–1 matching as primary; keep one-to-many coverage and IoU diagnostics.
P1 — Consistency cleanup
- Distinguish ontology version from prompt/config version.
- Mark historical §3.3 scheduling as superseded by §3.4.
- Replace overlap-of-CI language with paired-difference CI.
- Add tests for the current ontology and GT3 v1.3.
- Add before/after-Qwen verifier metrics.
- Validate RF-DETR sample counts and split before GPU runs.
- Preserve task 43 dependency for SAM 3.
- Treat the six-image pilot as exploratory.
Approval requirements
Return:
1. FID-018 v1.4 redline or exact change list.
2. P0/P1 closure table with section references.
3. Executable test matrix, including negative cases.
4. Immutable experiment manifests and budget gates.
5. List of unresolved Andy decisions.
Do not mark the FID APPROVED until the four P0 items are resolved. Do not launch EXP-054/055/056 using an unapproved ontology or evaluation protocol.




6. Phán quyết cuối
FID-018 v1.3: CONDITIONAL APPROVAL FOR IMPLEMENTATION PREPARATION, NOT YET APPROVED FOR EXPERIMENT EXECUTION.

Tôi đánh giá hướng nghiên cứu của bản v1.3 là phù hợp: tập trung vào proposal coverage, cho phép nới các restriction không cần thiết, đồng thời tăng độ nghiêm ngặt của thước đánh giá.

Tuy nhiên, để tránh mất thêm một vòng thí nghiệm, cần sửa bốn P0 trước khi khóa coding. Không có bằng chứng rằng chỉ riêng việc sửa những lỗi thiết kế này sẽ tăng F1; giá trị của chúng là giúp đo đúng và chọn đúng hướng cải thiện.

Một quyết định còn cần Andy xác nhận: mold chính thức được giữ hay loại khỏi mục tiêu phát hiện LineVue? Đây là thay đổi duy nhất tôi không nên tự quyết thay người phụ trách sản phẩm.

----------
Đánh giá phản hồi của Claude — FID-018 v1.4
Kết luận: Tôi đồng ý với phần lớn phản hồi của Claude. Có thể tiến hành sửa FID-018 v1.4, nhưng tôi đề nghị điều chỉnh 3 điểm trước khi Andy phê duyệt.

Claude đã kiểm tra thêm dữ liệu thực tế và xác nhận các vấn đề quan trọng. Đặc biệt, phát hiện 106 group_id trên 112 ảnh nhưng chỉ có 15 video làm thay đổi đáng kể mức độ nghiêm trọng của vấn đề validation.

Tuy nhiên, tôi không đồng ý rằng cả ba câu hỏi Claude đưa ra đều cần Andy quyết ở cùng cấp độ. Một số là quyết định sản phẩm; một số là yêu cầu kỹ thuật để bảo đảm kết quả đáng tin cậy.
1. Đánh giá bốn P0
P0	Phản hồi Claude	Đánh giá của tôi
Mold	Chưa có quyết định loại; đề nghị giữ	Đồng ý có điều kiện
VALID_SELECTION	Tách theo video, khoảng 3/15 video	Đồng ý, cần bổ sung kiểm tra
Prompt tests	Chỉ bắt buộc câu giới hạn thân cáp	Đồng ý
Recall@5/10	Round-robin RF-DETR → GPT → anomaly	Đồng ý làm baseline, không nên cố định là phương án tối ưu

P0-01 — Mold: tôi điều chỉnh khuyến nghị trước
Claude đúng ở điểm: Andy chưa phê duyệt loại mold, theo lịch sử quyết định mà Claude kiểm tra.

Tôi cũng đồng ý không nên loại mold chỉ vì recall hiện tại thấp. Nếu LineVue kiểm tra cáp ngoài trời, mold có thể là một dạng bất thường bề mặt quan trọng.

Tuy nhiên, câu hỏi thực sự không phải mold có khó phát hiện hay không, mà là:

Mold có thuộc loại hiện tượng khách hàng muốn được cảnh báo và xử lý hay không?

Tôi đề nghị Andy chọn một trong hai hướng:
- KEEP: Mold tiếp tục là defect mục tiêu. Giữ ontology và các thí nghiệm cải thiện mold.
- EXCLUDE: Mold không phải defect mục tiêu. Chuyển sang nuisance hoặc ignore với quy tắc chấm riêng, không xóa dữ liệu cũ.
Nếu chưa có xác nhận từ khách hàng, tôi nghiêng về KEEP tạm thời vì đây là phạm vi hiện hành theo QĐ 125/127. Không nên thay đổi ontology dựa trên điểm EXP-053.
P0-02 — VALID_SELECTION: phát hiện nghiêm trọng nhất
112
Ảnh mẫu

106
Group ID

15
Video


Số liệu Claude báo đã kiểm tra trong repo; tôi chưa xác minh độc lập manifest gốc.
Với dữ liệu như vậy, chia theo group_id gần như không ngăn được sự tương quan giữa các frame cùng video.

Tôi ủng hộ tách theo video, nhưng không nên đơn giản lấy ngẫu nhiên 3 video rồi xem đó là validation đáng tin cậy.

Cần kiểm tra:
1. Ba video validation có đủ các lớp lỗi cần đánh giá không?
2. Có đủ lỗi mảnh, bóng và ảnh lành không?
3. Có video thuộc cùng cáp hoặc cùng inspection session với train không?
4. Các ảnh validation có được rà đầy đủ mọi lỗi không?
5. Có bao nhiêu defect instance thực tế trong valid, thay vì chỉ đếm số ảnh?
Nếu 3 video không đủ đại diện, nên dùng video-grouped cross-validation cho nghiên cứu và khóa một tập validation cố định để so sánh các cấu hình chính. Với chỉ 15 video, không nên coi một split khoảng 20 ảnh là bằng chứng mạnh về khả năng tổng quát hóa.

Đặc biệt, không được chọn một split khác chỉ vì kết quả trên split đầu tiên không tốt.
P0-03 — Prompt tests: Claude sửa đúng
Tôi đồng ý hoàn toàn với việc phân biệt:
- ROI constraint: chỉ xét cáp, bỏ background và hardware.
- Semantic exclusions: bóng, phản quang, mòn tự nhiên, “may need repair”.
Nhưng cần thêm một điểm để thí nghiệm có giá trị khoa học:

Mỗi ablation chỉ thay đổi đúng yếu tố đang được kiểm tra.

Ví dụ, P0 và P1 hiện khác cả mô tả lớp, domain và câu loại trừ. Do đó P1−P0 không chứng minh riêng tác động của câu loại trừ bóng.

Claude cần lập bảng exact prompt diff và ghi yếu tố thay đổi ở mỗi cặp.
P0-04 — Recall@5/10: round-robin là hợp lý, nhưng chưa đủ
Tôi đồng ý dùng thứ tự cố định:

RF-DETR → GPT → anomaly

để tạo một baseline N4 dễ tái lập.

Tuy nhiên, đây là ưu tiên nguồn do con người đặt, không phải thứ tự chất lượng đã được chứng minh.

Cần thêm ba kiểm tra:
- Ablation theo nguồn: RF-DETR only, GPT only, anomaly only, RF-DETR+GPT và N4.
- Before/after dedup: Không để box trùng chiếm mất ngân sách K.
- Qwen reranking: Chỉ chấp nhận nếu trên validation cải thiện recall@K hoặc giảm nháp cần duyệt mà không làm mất nhiều true positives.
Tôi đề nghị N4 không mặc định thắng chỉ vì có nhiều nguồn. Nếu RF-DETR alone tốt hơn N4 ở cùng K, hãy dùng RF-DETR alone.

2. Ba câu hỏi Claude yêu cầu Andy quyết
Câu hỏi	Khuyến nghị của tôi	Có cần Andy phê duyệt?
(a) Mold	Giữ theo ontology hiện hành cho đến khi phạm vi sản phẩm được xác nhận	Có — quyết định sản phẩm
(b) VALID theo video	Bắt buộc tách theo video/cáp; kiểm đủ lớp và số lỗi	Nên thông báo Andy về giới hạn dữ liệu, nhưng không nên xem leakage là lựa chọn tùy ý
(c) prompt_version tách ontology_version	Tách version và hash, giữ provenance đầy đủ	Có — vì thay đổi QĐ 120

Về prompt_version: tôi ủng hộ Claude sửa QĐ 120
Đây là một cải tiến kiến trúc đáng làm.

Hiện tại FID yêu cầu thay prompt thì tăng ontology_version. Điều này làm trộn hai khái niệm:
- Ontology: Defect là gì, class_id, ranh giới giữa các lớp.
- Prompt: Cách yêu cầu GPT/Qwen tìm những defect đó.
Nếu thử 5 prompt cho cùng một ontology, không nên tạo 5 ontology mới.

Tôi đề nghị:
Thành phần	Khi nào tăng
ontology_version	Thay lớp, định nghĩa lớp, positive/negative criteria hoặc cách quy nhãn
prompt_version	Thay nội dung prompt có ảnh hưởng hành vi
anchor_set_version hoặc anchor_manifest_hash	Thay danh sách ảnh mẫu
experiment_config_hash	Thay crop, model, threshold, NMS, ranking hoặc cấu hình chạy

Riêng alias cần phân biệt: sửa chính tả hoặc thêm đồng nghĩa một–một không nhất thiết thay ontology; đổi ánh xạ ngữ nghĩa giữa các lớp thì phải tăng ontology.

Để không phá khả năng đọc lịch sử, giữ nguyên ontology_version và config_hash của run cũ; chỉ áp dụng schema mới cho run tiếp theo, có migration/compatibility test.
3. Một vấn đề tôi muốn Claude bổ sung trước khi chốt v1.4
Đảm bảo dữ liệu VALID_SELECTION có annotation đầy đủ, không chỉ có box của lớp được chọn làm anchors.

Đây là rủi ro đặc biệt quan trọng với 112 ảnh mẫu.

Nếu một ảnh được đưa vào train vì có crushed nhưng còn mold hoặc long scratch chưa được vẽ, model phát hiện đúng những lỗi chưa được gán nhãn sẽ bị tính là false positive.

Do đó trước EXP-054/055/056, cần có:
- annotation_complete = true sau khi rà toàn ảnh hoặc toàn ROI cáp;
- nhãn ignore cho vùng không thể kết luận;
- manifest số lỗi theo lớp, video và trạng thái review;
- không coi vùng không có box là normal nếu chưa được xác minh.
Nếu 112 ảnh không đủ điều kiện, không được ép dùng tất cả. Hãy xác định tập eligible thực tế rồi mới chọn split.
4. Phán quyết coding cuối cùng
APPROVE — sửa FID-018 v1.4

Claude có thể tạo CONS-044, bảng đóng P0/P1 và bản FID v1.4.
APPROVE — coding nền tảng

Scoring 1–1, manifest audit, tile coordinate mapping, ranking framework, provenance, prompt hashing và unit tests.
HOLD — chạy EXP-054/055/056

Chỉ mở khi scope mold, validation eligibility/split, prompt arms và N4 ranking đã khóa trong README.
Tôi không yêu cầu mở thêm một vòng tư vấn lớn. Claude đã xác nhận được những lỗi có thật và đề xuất sửa đúng hướng. Việc cần làm là chuyển chúng thành các điều kiện thực thi có thể kiểm bằng test.

Tôi chỉ bổ sung một điều kiện chặn: không được dùng tập VALID_SELECTION có nhãn chưa hoàn chỉnh.

Kết luận: Tôi ủng hộ Claude phát hành FID-018 v1.4 DRAFT, sau đó Andy duyệt. Nếu Andy chưa muốn quyết mold ngay, giữ nguyên mold theo QĐ 125/127 để không trì hoãn việc chuẩn bị code; tuyệt đối không âm thầm loại mold khỏi số chính vì kết quả model đang thấp.