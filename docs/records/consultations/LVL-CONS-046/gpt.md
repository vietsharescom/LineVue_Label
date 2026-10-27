Phản biện FID-019 — LineVue sau ô 5: Gold, Stage 2, giữ/bỏ model và triển khai
HOLD một phần
9 câu phản biện · Ưu tiên P0/P1 · V0/V1/V3

Tôi ủng hộ tiếp tục xây FID-019, nhưng chưa phê duyệt cơ chế giữ/bỏ model và thiết kế gold hiện tại. Vấn đề lớn nhất không còn là RF-DETR hay DINOv2. Đó là nguy cơ một quy trình đánh giá có đầy đủ manifest, bootstrap và trạng thái vẫn đưa ra quyết định thiếu căn cứ vì dữ liệu độc lập quá ít.

Theo kiểm kê mới, inspection_14 có 83 nhóm thuật toán, nhưng chỉ 8 nhóm thuộc thư mục anomaly; cả 8 hiện nằm trong phần đã khóa cho bàn giao. Các nhóm còn lại chưa được xác minh là đơn vị vật lý thực sự. Đây là phát hiện làm thay đổi đáng kể tư vấn chia gold trước đó. Pasted markdown.md

I. Phản biện 9 câu hỏi
1. P0 — Chia lại gold hay giữ handover50_v1?
Quyết định: chọn (c), ưu tiên bảo toàn handover50_v1 nếu có thể tạo gold hợp lệ từ nguồn khác; nếu không, cho phép phương án (b) với quyết định thay đổi có kiểm soát.

Không nên mặc định chọn (a): 50 nhóm good còn lại có thể chứa defect, nhưng chưa có bằng chứng rằng chúng cung cấp đủ các class cần đánh giá. Cũng không nên mặc định chọn (b) rồi coi bốn nhóm anomaly ở gold là đủ.

Việc chia lại một tập đã khóa nhưng chưa mở ảnh, chưa xem nhãn thật, chưa xem kết quả model không nhất thiết là data snooping. Đây là sửa thiết kế dựa trên manifest, không phải tối ưu theo điểm số. Tuy nhiên, phải ghi rõ handover50_v1 bị supersede, lý do, thời điểm, seed, người phê duyệt và không chạy model trên v1 để so chọn v2.

Cách kiểm: trước khi quyết định, audit metadata không chứa kết quả model; xác minh nhóm có thể trùng nhau giữa các tập. Nếu chia v2, tạo hai tập disjoint theo nhóm, kiểm class coverage sau khi người gán nhãn mù, và không tiếp tục đổi tập vì kết quả class không đẹp.

Độ tin cậy: cao về nguyên tắc chống leakage; vừa về khả năng có gold đủ tốt từ dữ liệu hiện có.
2. P0 — Gold có 4–8 nhóm anomaly còn đủ cho bootstrap?
Không đủ cơ sở để tuyên bố một gate giữ/bỏ model có độ tin cậy cao.

Bootstrap theo đơn vị vẫn đúng hơn bootstrap theo ảnh khi ảnh trong cùng nhóm tương quan. Nhưng bootstrap không tạo ra thông tin độc lập mới. Nếu chỉ có bốn nhóm anomaly, các khoảng tin cậy có thể rất bất ổn; nếu không có nhóm chứa lỗi của một class, không thể đánh giá class đó.

Không nên chuyển sang bootstrap theo ảnh để có CI hẹp hơn. Đó là nguy cơ pseudoreplication.

Tôi đề xuất:
- Giữ bootstrap theo nhóm.
- Báo số nhóm thực tế chứa mỗi class, không dùng nhãn thư mục thay thế.
- Đặt INSUFFICIENT_EVIDENCE khi không đủ nhóm độc lập.
- Dùng E2 leave-one-video-out làm bằng chứng bổ trợ về biến thiên giữa video, không thay thế gold.
- Không đặt một con số nhóm tối thiểu rồi khẳng định đã đủ lực thống kê. Khoảng 20–30 nhóm độc lập chứa defect là mục tiêu thu thập V3, không phải ngưỡng có bảo đảm.
Cách kiểm: mô phỏng power hoặc minimum detectable effect bằng cấu trúc nhóm và số defect thực tế sau khi gold được vẽ mù; báo CI, số nhóm hiệu dụng, độ nhạy khi bỏ từng nhóm.

Độ tin cậy: cao.
3. P0 — Có nên dùng DINOv2 top-1 chung cho baseline và candidate?
Có, nếu mục tiêu là đo tác động thay đổi detector, nhưng phải khóa toàn bộ classifier.

Khi cùng một bộ DINOv2/logistic được dùng cho cả hai model, phép so giúp cô lập phần lớn thay đổi do proposal. Tuy nhiên, hai detector tạo crop khác nhau nên class accuracy vẫn có thể thay đổi. Vì thế không được nói Δ chỉ phản ánh box thuần túy.

Tôi đề xuất ba báo cáo riêng:
Thước đo	Mục đích
Class-agnostic box F1	Đo thay đổi localization
Class-aware box F1 với classifier cố định	Đo tác động detector lên pipeline có class
Classifier top-1/top-3 trên matched proposals	Xem crop thay đổi làm tên tốt/xấu ra sao

Nếu DINOv2 được train lại từ nhãn mới, phải đánh giá factorial:
- Detector cũ + classifier cũ.
- Detector mới + classifier cũ.
- Detector cũ + classifier mới.
- Detector mới + classifier mới.
Chỉ so cấu hình cuối với cuối sẽ không xác định được thành phần nào gây cải thiện. Để giữ gate FID-007 có ý nghĩa, phiên bản baseline phải được đóng băng đầy đủ trước lần đọc gold.

Cách kiểm: cùng I-gold, cùng IoU/class metric, lưu version detector, classifier, anchors, crop policy và ontology.

Độ tin cậy: cao.
4. P0 — min_gain=0 và max_reads=3 có hợp lý?
min_gain=0 có thể chấp nhận; max_reads=3 trên một gold nhỏ là rủi ro.

Nếu gate yêu cầu lower bound CI của Δ lớn hơn 0, thì min_gain=0 không có nghĩa chỉ cần tăng rất nhỏ ở point estimate là giữ model. Nhưng với gold ít nhóm, việc liên tục thử model rồi đọc cùng gold ba lần vẫn tạo adaptive overfitting.

Tôi đề xuất:
- min_gain=0: giữ cho Phase 1A thử nghiệm nếu đã được phê duyệt trước.
- max_reads=3: coi là trần vận hành, không phải ba lần đánh giá độc lập.
- Mỗi lần đọc phải có candidate và giả thuyết đã khóa, ghi mọi kết quả, kể cả rejected.
- Không chọn candidate dựa trên gold rồi sửa để thử tiếp mà vẫn tuyên bố gold chưa bị dùng cho model selection.
Khi hết lượt đọc mà không có video mới: freeze model đang dùng, chuyển sang manual-first hoặc candidate shadow mode, tiếp tục thu nhãn train, không tự động promote. Có thể báo MODEL_INCONCLUSIVE; không nới gate để ép ra kết luận.

Cách kiểm: audit log số lần đọc, candidate lineage, thời điểm khóa model và quyết định sau mỗi lượt.

Độ tin cậy: cao.
5. P0 — Retrain trigger và cách chọn lô Stage 1
Không nên dùng đơn thuần “N đơn vị mới” làm trigger retrain.

Số lượng nhãn tăng không đồng nghĩa thông tin tăng. Một lô 60 ảnh gần giống nhau có thể kém giá trị hơn 20 ảnh từ video mới hoặc nhiều class khó.

Đề xuất trigger gồm ba thành phần:
1. Data readiness: đủ ảnh annotation_complete, không trùng train/gold/test, không chứa lớp thiếu nhãn.
2. Coverage gain: có thêm class hiếm, video/điều kiện mới, hard negatives hoặc lỗi mà model đang bỏ sót.
3. Resource budget: đủ nhãn để đáng chi phí train và đánh giá.
Chọn lô Stage 1 theo hỗn hợp random theo nhóm/video + targeted sampling từ failure taxonomy, nhưng phải lưu selection probability/source để biết tập train bị thiên lệch như thế nào. Không lấy toàn bộ ảnh do model báo uncertainty cao mà bỏ qua ảnh model không đề xuất gì.

Luật dừng hai vòng REJECTED/INCONCLUSIVE là một operational pause, không phải kết luận model đã bão hòa. Phải phân biệt dừng vì hết gold, vì dữ liệu không cải thiện, hay vì không còn lợi ích công người.

Cách kiểm: learning curve theo số nhóm mới, recall per class trên evaluation hợp lệ, số phút annotation, và phân bố video/class của từng vòng.

Độ tin cậy: cao.
6. P1 — E2 và E3 có đáng chi phí?
Giữ E2 dạng diagnostic rẻ; không giữ E3 như một “drift gold” có sức kết luận.

E2 leave-one-video-out có thể giúp phát hiện model phụ thuộc video nào, nhưng train/evaluate lại nhiều lần cần kiểm ngân sách GPU. Có thể chọn vài fold đại diện hoặc chạy sau khi pipeline đã ổn định.

E3 với inspection_47 bốn nhóm và inspection_49 hai nhóm quá nhỏ để đưa ra tuyên bố drift tổng quát. Chúng có thể là sentinel cases: ví dụ kiểm tra lỗi crop, FP bóng, missing class và thay đổi ánh sáng, không phải một bộ gold độc lập mạnh.

Cách kiểm: E2 báo kết quả từng video, không chỉ trung bình; E3 báo case-level failure và ảnh hưởng đến manual-first, không tính CI giả chính xác.

Độ tin cậy: vừa.
7. P0 — Năm ảnh mù mỗi lô có bắt drift không?
Không đủ để chứng minh không có drift; chỉ phù hợp làm kiểm tra nhanh.

Nếu recall thực tế quanh 0,5, năm ảnh có thể có số defect rất khác nhau. Ngưỡng giảm 0,10 trên mẫu nhỏ dễ bị nhiễu.

Tôi đề xuất tách hai cơ chế:
- Safety trigger tức thời: crop mất cáp, lỗi nghiêm trọng, không thể sửa mask, class mới chưa hỗ trợ, hoặc video chưa từng gặp → manual-first ngay hoặc bắt buộc kiểm kỹ.
- Statistical drift monitoring: gom dữ liệu qua nhiều lô/nhóm, theo dõi tỷ lệ vết người bổ sung, FP bóng, class corrections và thời gian sửa; chỉ kết luận xu hướng khi đủ dữ liệu.
Các ngưỡng 40%, 0,10, 1,5× nên giữ là ngưỡng vận hành V3 ban đầu, không gọi là ngưỡng thống kê đã hiệu chuẩn. Nếu FP bóng baseline gần 0, tỷ lệ 1,5× có thể không ổn định; cần thêm ngưỡng tuyệt đối.

Mẫu âm bóng phải được rà đầy đủ: bóng che defect thật không được biến thành ảnh negative sạch.

Cách kiểm: thử replay các lô đã có nhãn để xem ngưỡng phát hiện false alarm/miss thế nào, sau đó khóa policy trước lô mới.

Độ tin cậy: cao.
8. P0 — Những thiếu sót hoặc mâu thuẫn còn lại trong FID-019
Tôi thấy sáu vấn đề cần bổ sung:
Vấn đề	Vì sao quan trọng	Cách kiểm
Class ontology chưa được khách xác nhận	Mold/deposit có thể không đúng nhu cầu cuối	Version ontology, mapping class, quy tắc other/unsure
Model chỉ bật nháp một số class	Detector vẫn có thể đề xuất vết thuộc class chưa được bật	Định nghĩa rõ display/suppress/route-to-review
Classifier dùng anchors	Anchor leakage có thể làm gold lạc quan	Manifest disjoint theo video/physical unit
Mask/OBB chưa có gold	Gate box F1 không bảo đảm annotation đầy đủ	Quality audit và thời gian sửa mask
Gold bị dùng thích nghi nhiều lần	CI không tự bảo vệ khỏi repeated selection	Candidate registry, read budget, immutable logs
Lỗi pipeline hoặc mất dữ liệu	Phase 1A cần an toàn vận hành	Idempotency, rollback, atomic writes, failure recovery

Một điểm đặc biệt: nếu Stage 2 train detector từ mọi nhãn đã duyệt nhưng classifier vẫn dùng anchors cũ, chất lượng class có thể không theo kịp detector. Phải version hai thành phần riêng và xác định rõ khi nào retrain classifier.

Độ tin cậy: cao đối với nhu cầu kiểm; mức độ thiếu trong code chưa thể xác minh vì chưa đọc repository.
9. P0 — Ba giả định có thể đang sai
9A. “Physical unit” chưa phải đơn vị độc lập đã được xác minh.

Các nhóm thuật toán gần nhau trong một video không chắc độc lập thống kê. Chúng có thể cùng đoạn cáp, ánh sáng, góc máy và cùng một defect kéo dài qua nhiều frame.

Do đó, bootstrap theo 83 nhóm có thể vẫn đánh giá quá lạc quan. Video mới là mức độc lập mạnh hơn, nhưng hiện chỉ có một video test.

Cách kiểm: audit một mẫu nhóm bằng hình ảnh và thời gian video, kiểm defect identity xuyên nhóm, thử sensitivity khi gộp nhóm lân cận. Báo algorithmic_cluster, không gọi verified_physical_unit cho đến khi xác nhận.

9B. Dùng một video cho cả handover và gold không tạo hai nguồn xác nhận độc lập.

Dù chia disjoint theo nhóm, cả hai vẫn có shared domain. Nếu dùng I-gold để chọn model, rồi test handover cùng video, test có thể lạc quan về khả năng tổng quát hóa.

Cách kiểm: giữ test bàn giao đúng yêu cầu, nhưng ghi rõ single-video handover. Không diễn giải I-gold và handover là hai validation độc lập về domain.

9C. “Bốn trạng thái đều Phase 1A đạt” là diễn giải quá rộng.

Bốn trạng thái KEPT/REJECTED/INCONCLUSIVE/NO_VALID_BASELINE đều có thể là kết quả hợp lệ của một lần chạy gate, nhưng không tự động chứng minh toàn bộ Stage 1 → Stage 2 hoạt động.

Ví dụ, NO_VALID_BASELINE vì thiếu provenance hoặc baseline hỏng có thể là lỗi chuẩn bị, không phải thành công. MODEL_INCONCLUSIVE vì thiếu dữ liệu vẫn có thể chứng minh logic gate chạy đúng, nhưng cần các bước train, evaluate, audit, rollback và người quyết hoàn chỉnh.

Cách kiểm: Phase 1A acceptance test phải bao gồm ít nhất một đường thành công, một đường từ chối, một đường inconclusive, kiểm rollback, không ghi đè, log đầy đủ và người phê duyệt. Kết quả gate là một thuộc tính của workflow, không phải toàn bộ tiêu chí nghiệm thu.

Độ tin cậy: cao.

II. Quyết định kiến trúc sau phản biện
Pipeline FID-019
GO

Qwen/SAM 3 tách cáp → RF-DETR tile tìm vết → SAM 3 mask/OBB → DINOv2 top-3 → CVAT → retrain.
Gold và model promotion
HOLD

Chưa đủ căn cứ coi một video và vài nhóm anomaly là thước quyết định mạnh; phải ghi rõ giới hạn hoặc bổ sung nguồn độc lập.
Phase 1A engineering
GO

Tiếp tục triển khai CLI, provenance, candidate registry, evaluate/keep, rollback và audit.
Phase 1B
HOLD

Chờ bằng chứng thời gian và chất lượng annotation từ M0.
III. Chỉ thị đề nghị gửi Claude
Andy — phản biện FID-019 sau ô 5

Tiếp tục triển khai thiết kế pipeline Stage 1 → Stage 2, nhưng chưa phê duyệt cơ chế gold/promotion hiện tại.
1. P0 — Gold: không giữ mặc định I-gold chỉ từ các nhóm good còn lại. Trước tiên xác minh nguồn độc lập có thể dùng; nếu không có, đề xuất chia lại inspection_14 bằng manifest chưa mở ảnh, với quyết định supersede handover50_v1 được ghi sổ. Không thay đổi tiếp theo dựa trên kết quả model.
2. P0 — Đơn vị thống kê: phân biệt algorithmic_cluster và verified_physical_unit. Không bootstrap theo ảnh để tạo CI đẹp; báo sensitivity khi gộp nhóm gần nhau. Một video không chứng minh cross-video generalization.
3. P0 — Gate ô 16: giữ IoU 0,3 class-aware theo FID-007. Dùng classifier khóa chung để so detector cũ/mới; nếu classifier đổi, đánh giá factorial hoặc giữ riêng classifier fixed-baseline comparison. Báo class-agnostic F1 song song.
4. P0 — Gold reads: giữ min_gain=0 nếu đã duyệt; max_reads=3 chỉ là trần, không phải ba lần xác nhận độc lập. Hết lượt hoặc thiếu evidence → không promote tự động.
5. P0 — Stage 1 sampling/retrain: không dùng N ảnh/đơn vị đơn thuần. Trigger phải kiểm annotation completeness, video/class coverage và provenance. Sampling kết hợp nhóm ngẫu nhiên với targeted hard cases, lưu selection source.
6. P0 — Drift: năm ảnh mù/lô chỉ là sentinel, không đủ chứng minh ổn định. Tách immediate safety trigger khỏi statistical drift; ngưỡng 40%, 0,10, 1,5× là V3, cần replay kiểm.
7. P0 — Phase 1A: bốn trạng thái gate là kết quả hợp lệ, không tự động là nghiệm thu. Phải test end-to-end success/reject/inconclusive, no-overwrite, rollback, event log và human approval.
8. P1 — E2/E3: E2 chỉ báo biến thiên giữa video; E3 là sentinel case-level, không gọi là independent drift gold. Không sử dụng để chọn model nếu đã chỉ định diagnostic.
9. P0 — Không có video mới: ghi giới hạn single-video acceptance và rủi ro cùng domain cho I-gold/handover; không tuyên bố hiệu suất khách mới. Không tự thay đổi tập đã khóa nếu chưa có quyết định Andy.
Trạng thái: GO engineering FID-019; HOLD chốt gold/promotion cho đến khi giải quyết các mục P0. Không mở ảnh hoặc chạy model trên test trước khi khóa phương án đánh giá.




Kết luận: Điều cần cải thiện nhất của LineVue lúc này là độ tin cậy của vòng giữ/bỏ model, không phải thêm một model AI mới. Một pipeline có thể hoạt động đúng kỹ thuật nhưng vẫn ra quyết định sai nếu gold không đủ độc lập. Giữ sự phân biệt đó sẽ giúp Phase 1A triển khai được mà không tạo ra tuyên bố hiệu suất vượt quá bằng chứng.