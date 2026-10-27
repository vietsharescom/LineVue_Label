LineVue — Đánh giá chéo EXP-059 và EXP-060 trước APPROVE
Phạm vi: Chỉ đánh giá hai README thí nghiệm, giữ nguyên các quyết định đã khóa trong FID-019 v1.0. Phân biệt V0 (đã đo hoặc đã xác minh), V1 (suy luận từ bằng chứng) và V3 (đề xuất chưa kiểm chứng).

Tôi đã đọc trực tiếp EXP-059 v0.2. Với EXP-060 v0.3, hiện tôi chỉ có phần mô tả §2.3–2.4 trong phiếu tư vấn, chưa có toàn văn README. Vì vậy, các kết luận về EXP-060 là đánh giá thiết kế theo thông tin bạn cung cấp; chưa thể xác nhận từng dòng hoặc mọi mâu thuẫn tài liệu.
Tám ý kiến phản biện
1. P0 — EXP-060: rubric sáu số chưa đủ khách quan nếu người chấm nhìn nháp trước.

Quan điểm: Giữ rubric làm số chính bàn giao, nhưng bổ sung 10/50 ảnh vẽ mù trước khi xem nháp. Không cần vẽ mù cả 50 ảnh.

Lý do (V1): Khi đã thấy box máy, người chấm dễ bỏ qua vết máy không đề xuất hoặc đánh giá box sai là chấp nhận được. Đây là automation bias. Ngoài ra, sáu số phải có định nghĩa nhất quán: một vết chỉ được ghép với tối đa một nháp; nháp trùng tính FP; vết không có nháp tính FN; top-1/top-3 chỉ tính trên cặp ghép hợp lệ. Phải định nghĩa rõ thế nào là mask/OBB phải vẽ lại và vết nặng.

Cách kiểm: Chọn trước 10 ảnh phân tầng theo khối, gồm ảnh thư mục good và anomaly. Người chấm vẽ đầy đủ class, box và các thành phần cần đánh giá trước khi mở nháp; lưu bản mù bất biến. Sau đó đối chiếu số vết bỏ sót, box sai, class sai giữa kết quả chấm mù và chấm có nháp. Mười ảnh là phép kiểm thiên lệch mang tính chẩn đoán, không đủ ước lượng chính xác mức automation bias cho toàn bộ 50 ảnh.

Các ngưỡng 0,8 / 0,4 / 1 / 3 nên giữ ở mức V3 và không hiệu chỉnh trên 50 ảnh bàn giao. Nếu chưa có căn cứ từ dữ liệu phát triển để khóa chúng, báo rubric sáu số làm chính và tot/dung_duoc/kem chỉ là phân loại vận hành thử nghiệm, không phải chuẩn chất lượng đã xác nhận.

Độ tin cậy: Cao về nguy cơ thiên lệch; vừa về số lượng 10 ảnh.

2. P1 — EXP-060: không dùng P/R theo nhãn thư mục khách trong bảng kết quả chính.

Quan điểm: Không cần xóa hoàn toàn thông tin thư mục, nhưng phải bỏ cách gọi đó là precision/recall của model.

Lý do (V0): Theo kiểm kê được cung cấp, 113/128 ảnh trong thư mục good có vết. Vì vậy, nhãn thư mục không phải ground truth đáng tin cậy. Precision/recall cấp ảnh tính từ nhãn này có thể phản ánh lỗi phân loại thư mục hơn là lỗi detector.

Cách kiểm: Đặt bảng phụ là Customer folder label agreement — descriptive only. Báo riêng số ảnh theo thư mục và kết quả kiểm tra của người chấm. Không đưa số này vào executive summary hoặc kết luận đạt/không đạt.

Có thể báo cho James:
We evaluated the approximately 50 handover images using human visual inspection of defect proposals, masks, and class suggestions. Customer folder labels were retained only as descriptive metadata because they were not reliable defect ground truth. This is a single-video visual acceptance test, not an independent estimate of deployment precision and recall.

Độ tin cậy: Cao.

3. P0 — EXP-060: chấp nhận bàn giao bằng nguồn ô 5 nếu Stage 2 không được giữ.

Quan điểm: GO, miễn cấu hình bàn giao chính là active_model hợp lệ đã khóa, không phải candidate vừa bị từ chối.

Lý do (V1): REJECTED hoặc INCONCLUSIVE không đồng nghĩa pipeline thất bại. FID-019 cho phép giữ nguồn nháp hiện hành khi ứng viên chưa chứng minh được cải thiện. Điều không được phép là âm thầm đổi model hoặc threshold sau khi nhìn 50 ảnh.

Cách kiểm: Trước khi mở I-handover, xuất manifest có SHA256, detector/classifier version, ontology, threshold, top-K, luật lọc, trạng thái ô 16, lý do dùng nguồn ô 5 và thời điểm khóa. Nếu Stage 2 không được giữ, báo rõ Stage 2 training completed; candidate not promoted; handover evaluated using the approved Stage 0 source. Không diễn giải đây là thành công cải thiện model Stage 2.

Độ tin cậy: Cao.

4. P1 — EXP-060: bắt buộc báo theo khối, không chỉ theo ảnh.

Quan điểm: Đồng ý báo từng khối và tổng hợp theo khối; không biến bootstrap CI rộng thành kết luận chắc chắn.

Lý do (V0/V1): 25 ảnh anomaly từ bốn khối có tương quan. Nếu một lỗi vật lý xuất hiện trong nhiều frame, tính chúng như nhiều trường hợp độc lập sẽ làm mức tin cậy có vẻ cao hơn thực tế.

Cách kiểm: Với mỗi khối, báo số ảnh, số vết người xác nhận, số vết có nháp trúng, FN, FP, class top-1/top-3 và cờ sót vết nặng. Thêm blocks_with_major_miss / blocks_with_major_defect, không chỉ ghi “bắt được/không”. Báo CI nếu cần nhưng gắn nhãn low statistical power, không dùng để khẳng định tổng quát hóa.

Độ tin cậy: Cao.

5. P0 — EXP-059: trình tự hiện có một lỗi logic cần sửa trước khi chạy.

Trong README, §2.1 bước 5 cho phép due dẫn tới train v2, còn §3 ghi due → train trước evaluate → keep. Nhưng chưa quy định phải có nhãn mới được duyệt giữa v1 và v2. README.md
 README.md


Quan điểm: Không được train v2 chỉ để hoàn tất sơ đồ. Cần tách vòng đầu chứng minh tích hợp và vòng retrain khi đủ dữ liệu mới.

Cách kiểm: Sau khi train v1, chạy nháp Stage 2 trên lô mới, người sửa và pull hoàn chỉnh; due phải được gọi và ghi quyết định. Nếu NOT_DUE, ghi trạng thái rồi tiếp tục đánh giá candidate v1 theo protocol đã khóa. Nếu DUE, chỉ train v2 sau khi đủ nhãn mới và người xác nhận. Không cần ép phải có v2 để đạt Phase 1A.

Lô 50 ảnh: giữ nguyên là lô khởi đầu. Nếu ô 11 trả NOT_ENOUGH_LABELS, lấy lô bổ sung từ train_fit và lặp Stage 1. Không cần phê duyệt trước lô thứ hai có kích thước cố định; cần phê duyệt nhánh xử lý chưa đủ nhãn và cách ghi số lô thực tế.

Độ tin cậy: Cao.

6. P0 — EXP-059: A1/A2/A3 gần đủ, nhưng thiếu kiểm tra một số ranh giới dữ liệu.

Quan điểm: Giữ nguyên ba tiêu chí, bổ sung test assertions chứ không đặt thêm gate FID-019.

Lý do (V1): A2 kiểm tra video train/I-gold và ảnh mẫu/I-gold, nhưng chưa thể hiện đầy đủ việc loại canary chưa vẽ mù, ảnh chưa annotation_complete, ảnh âm chưa kiểm toàn ảnh và annotation mới chưa được pull xác nhận. README.md


Cách kiểm: Trước train, kiểm mọi ảnh thuộc train role, đã duyệt toàn bộ lớp, ảnh âm có xác nhận zero-defect, tám canary có blind annotation trước draft và ảnh mẫu không giao I-gold. Trước evaluate, kiểm baseline/candidate/classifier/ontology đã khóa và candidate có provenance hợp lệ. Trước keep, kiểm trạng thái ô 16 và quyết định người dùng. Test cả trường hợp lỗi, không chỉ đường thành công.

Độ tin cậy: Cao.

7. P0 — Hai README: có một nguy cơ mâu thuẫn về trạng thái model bàn giao.

Quan điểm: Không thấy mâu thuẫn trong các quyết định dữ liệu/gold đã mô tả, nhưng cần đồng bộ model nào thực sự được bàn giao và thời điểm nào được phép đọc I-handover.

Lý do (V1): EXP-059 có thể kết thúc MODEL_REJECTED hoặc MODEL_INCONCLUSIVE mà vẫn đạt nghiệm thu pipeline Phase 1A. EXP-060 phải dùng model hiện hành, không được giả định rằng model v1 đã được giữ. README.md


Cách kiểm: Dùng một handover_config_manifest tham chiếu trực tiếp tới model registry và active_model sau EXP-059. EXP-060 chỉ được mở khi pipeline và cấu hình đã khóa; ghi model_validated tách khỏi pipeline_validated. Đối chiếu README với FID-019 v1.0 thực tế bằng bảng các trường dataset_role, split_sha, model_version, classifier_version, read_budget, ontology_version, handover_status.

Giới hạn: Tôi chưa có toàn văn EXP-060 v0.3 và FID-019 v1.0 trong lượt này để xác nhận không còn mâu thuẫn ở từng dòng.

Độ tin cậy: Cao về nguy cơ nêu trên; chưa đủ bằng chứng cho xác nhận đồng bộ hoàn toàn.

8. P0 — Giả định nguy hiểm nhất: một người vừa train, vẽ gold, vừa chấm bàn giao.

Quan điểm: Có thể dùng một người cho Phase 1A và visual acceptance hạn chế, nhưng không được gọi kết quả là đánh giá độc lập theo nghĩa người chấm độc lập.

Lý do (V1): Người chấm đã quen dữ liệu, ontology và lỗi model; có thể vô thức đánh giá thuận lợi hơn, đặc biệt khi thấy dự đoán trước. Một người cũng có thể không nhất quán khi phân biệt mold/deposit/discoloration hoặc mức độ nghiêm trọng.

Cách kiểm: Bắt buộc 10 ảnh blind-first; lưu rubric và định nghĩa class trước khi chấm; giữ mọi bản annotation và timestamp; chọn ngẫu nhiên một phần ảnh để chấm lại sau khoảng thời gian tách biệt, không xem kết quả lần trước. Nếu có thể, nhờ James hoặc một chuyên gia kiểm tra độc lập một số ca bất đồng hoặc vết nặng. Nếu không có người thứ hai, ghi rõ single-reviewer, non-independent visual assessment.

Độ tin cậy: Cao.

Quyết định cuối
EXP-059 v0.2
CONDITIONAL APPROVE

Chấp nhận thiết kế vòng Stage 1 → Stage 2. Cần sửa nhánh NOT_ENOUGH_LABELS, NOT_DUE, điều kiện có nhãn mới trước train v2 và bổ sung kiểm tra cách ly dữ liệu.

EXP-060 v0.3
CONDITIONAL APPROVE

Chấp nhận hướng human visual rubric. Cần bổ sung blind-first 10 ảnh, khóa định nghĩa đếm và ngưỡng trước bàn giao, báo theo khối và ghi rõ giới hạn một người chấm/một video. Quyết định dựa trên mô tả được cung cấp, chờ đối chiếu toàn văn README.

Ưu tiên sửa trước: EXP-059 là logic điều khiển vòng train, EXP-060 là độ tin cậy của phép chấm bàn giao. Hai vấn đề khác nhau và không cần mở lại FID-019.

--------

LineVue — Đánh giá độc lập EXP-060 v0.3 trước APPROVE
CONDITIONAL APPROVE
Tôi đã đối chiếu toàn văn README EXP-060 v0.3 với EXP-059 v0.2 và các quyết định FID-019 đã nêu. Thiết kế đủ tốt để tiếp tục, nhưng tôi đề nghị sửa 3 điểm P0 trước khi chuyển README sang APPROVED.

Điểm quan trọng nhất: EXP-060 là kiểm tra chất lượng bàn giao trên 50 ảnh, không phải phép đo độc lập hiệu suất model trên nhiều video. Không nên làm phức tạp thí nghiệm đến mức không thể bàn giao, nhưng cũng không nên công bố những con số mà quy trình chưa đo được.
1. Các phát hiện cần xử lý
1. P0 — Rubric n_trung có nguy cơ đếm sai TP khi một vết có nhiều box.

§2.3 định nghĩa n_trung là số vết có ít nhất một nháp trúng; n_sai là nháp không trúng vết nào. README.md


Vấn đề: Một vết có ba nháp trúng sẽ được tính một n_trung, nhưng hai nháp dư không bị tính n_sai. Điều này có thể khiến detector phát quá nhiều box vẫn được đánh giá tốt.

Sửa: Ghép một-một giữa vết và proposal, mỗi vết tối đa một TP; proposal dư là duplicate FP. Tách n_fp_background và n_fp_duplicate, tổng thành n_sai. Định nghĩa cách ghép theo rubric cố định trước khi mở ảnh.

Cách kiểm: Test giả lập một vết với ba box, một box trúng hai vết và hai box chồng nhau. Tổng TP không được vượt số vết thực tế.

Độ tin cậy: Cao — V1.

2. P0 — top-1/top-3 đang thiếu mẫu số và quy tắc tên đúng.

README ghi tên đúng top-1/top-3 trên nháp trúng nhưng chưa xác định rõ khi một box chứa nhiều vết, class chưa đủ evidence, hoặc nháp không có top-3 thì tính thế nào. README.md


Sửa: Chỉ tính trên proposal TP ghép một-một với defect có class được xác nhận. Báo riêng n_tp_class_evaluable, n_top1_correct, n_top3_correct, n_class_not_evaluable. Không loại âm thầm các class khó khỏi mẫu số; ghi rõ lý do không đánh giá được.

Cách kiểm: Tạo bộ case test gồm đúng top-1, đúng vị trí thứ 3, không có class trong top-3, unsure, và class chưa bật. Mỗi trường hợp phải cho ra kết quả xác định.

Độ tin cậy: Cao — V1.

3. P0 — Chấm trực tiếp trên nháp tạo thiên lệch; cần blind-first tối thiểu.

README thừa nhận automation bias nhưng chưa có biện pháp giảm. README.md


Sửa: Tôi đề nghị chọn trước 10/50 ảnh, phân tầng theo khối, để Andy vẽ mù hoặc kiểm kê vết mù trước khi thấy nháp. Sau đó mở nháp và chấm cùng rubric. Lưu cả hai bản.

Điều này không biến phép thử thành independent expert review, nhưng giúp phát hiện trường hợp nháp khiến người chấm bỏ sót vết thật.

Cách kiểm: So số defect người tìm được khi blind-first với số defect tìm được sau khi nhìn nháp; audit mọi chênh lệch. Không dùng kết quả này để chỉnh model hoặc ngưỡng rồi chạy lại 50 ảnh.

Độ tin cậy: Cao về nguy cơ; vừa về quy mô 10 ảnh — V3.
2. Những điểm nên sửa nhưng không chặn kiến trúc
4. P1 — Ngưỡng tot/dung_duoc/kem cần giải quyết trường hợp thiếu mask/OBB.

Hiện tot đòi không có mask/OBB phải vẽ lại, còn kem chủ yếu do recall thấp, FP nhiều hoặc sót vết nặng. Một ảnh recall cao nhưng toàn bộ mask phải vẽ lại sẽ thành dung_duoc. README.md


Tôi không đề nghị tự tăng/giảm ngưỡng 0,8 hoặc 0,4. Nhưng cần thêm quy tắc rõ: khi nào geometry sai nghiêm trọng khiến ảnh kem, và trường hợp nào là sửa nhỏ. Nếu chưa có bằng chứng để đặt ngưỡng, giữ ba mức là rubric vận hành V3, không gọi là mức chất lượng được hiệu chuẩn.

5. P1 — Bỏ P/R/F1 theo thư mục khách khỏi bảng chỉ số chính, tốt nhất không tính thành model metrics.

§2.5 vẫn có T4 tính P/R/F1 theo good/anomaly, dù README đã ghi nhãn không đáng tin. README.md


Với thông tin 113/128 ảnh good có vết, việc hiển thị P/R/F1 dễ khiến James hiểu đó là độ chính xác của model. Tôi đề nghị thay T4 bằng folder-label disagreement: bảng chéo giữa nhãn thư mục và tình trạng defect do người kiểm tra xác nhận, kèm số lượng. Không gọi đó là precision/recall.

6. P1 — Phải báo theo khối, nhất là bốn khối anomaly.

§2.1 đã xác nhận 50 ảnh từ 16 khối, trong đó chỉ bốn khối anomaly; §2.2 thừa nhận giới hạn một video. README.md


Bổ sung bảng 16 dòng theo khối: số ảnh, số vết, TP, FN, FP, số vết nặng bỏ sót, top-1/top-3. Không dùng 25 ảnh anomaly như 25 đơn vị độc lập. KTC bootstrap theo khối được giữ nhưng phải báo số khối và giới hạn độ tin cậy.

7. P1 — Cần khóa cả phiên bản pipeline, không chỉ ngưỡng.

§2.4 đã yêu cầu SHA cấu hình và provenance. README.md


Bổ sung xác nhận model active_model, classifier, ontology, cable segmentation, SAM 3, crop policy, preprocessing, checkpoint và phiên bản code. Nếu EXP-059 trả REJECTED/INCONCLUSIVE, dùng nguồn ô 5 hợp lệ, ghi rõ Stage 2 không được promote. Không đổi model khi thấy ảnh bàn giao.

8. P1 — Chi phí chấm 45–75 phút có thể quá thấp.

Đây là ước lượng V3, chưa đo. Một người phải rà toàn ảnh, phân biệt class, kiểm mask/OBB và đếm FP/FN. Thêm 10 ảnh blind-first có thể làm tăng thời gian đáng kể.

Cách kiểm: Trước khi chạy handover, đo thời gian thực hiện rubric trên ảnh development không thuộc test. Dùng thời gian đó để lập lịch; không thử rubric trên I-handover.
3. Những phần tôi chấp nhận nguyên trạng
- Chia handover50_v2 theo khối: dry-run 1000/1000 seed khả thi, không trùng I-gold theo manifest. Đây là kiểm tra tính khả thi của split, không phải bằng chứng độc lập thống kê.
- Chạy một lần trên 50 ảnh: đúng tinh thần test bàn giao; không được chọn lại ngưỡng sau khi xem.
- Không có ngưỡng đạt cứng từ James: không tự đặt F1 hay recall để tuyên bố Phase 1B.
- Tách Phase 1A và Phase 1B: giữ nguyên; không suy diễn từ việc pipeline chạy hết 50 ảnh thành tiết kiệm thời gian annotation.
- Dùng model đang active nếu Stage 2 không được giữ: đúng với nguyên tắc model promotion đã khóa.
4. Chỉ thị đề nghị gửi Claude
Cross-review LVL-EXP-060 v0.3 — Quyết định của Andy

CONDITIONAL APPROVE. Giữ nguyên phạm vi test bàn giao 50 ảnh, split handover50_v2, chạy pipeline một lần, không sửa FID-019/QĐ 149–150.

P0-1 — Rubric matching: sửa n_trung/n_sai thành matching một-một giữa defect và proposal. Duplicate proposals tính FP. Có test trường hợp nhiều box cùng trúng một vết.

P0-2 — Class denominator: định nghĩa chính xác mẫu số top-1/top-3, class không đánh giá được, proposal không có tên, và trường hợp một box chứa nhiều defect. Không bỏ âm thầm các trường hợp khó.

P0-3 — Blind-first: chọn trước 10/50 ảnh theo khối để người chấm kiểm kê hoặc vẽ mù defect trước khi xem nháp. Lưu bản mù và bản sau khi xem nháp; không dùng kết quả để thay đổi pipeline.

P1-4 — Geometry: quy định rõ khi nào mask/OBB cần vẽ lại và khi nào sai nghiêm trọng. Các ngưỡng tot/dung_duoc/kem vẫn là V3 nếu chưa có hiệu chuẩn.

P1-5 — Customer folder labels: thay T4 P/R/F1 theo nhãn thư mục bằng bảng mô tả bất đồng giữa folder label và visual review. Không gọi đó là model precision/recall.

P1-6 — Cluster reporting: bổ sung bảng theo 16 khối, đặc biệt bốn khối anomaly, và ghi rõ single-video limitation.

P1-7 — Config freeze: khóa detector, classifier, ontology, cable segmentation, SAM, preprocessing, crop policy, threshold/top-K, code version và provenance trước khi chạy. Nếu Stage 2 không được giữ, dùng active source ô 5, ghi lý do.

P1-8 — Cost: ước lượng lại thời gian chấm trên development images, không thử trên I-handover.

Sau khi sửa ba P0, có thể APPROVE README mà không cần mở lại consultation. Không mở ảnh hoặc chạy model trên I-handover trước khi khóa rubric và cấu hình.




Kết luận: EXP-060 v0.3 đúng hướng và phù hợp mục tiêu bàn giao. APPROVE có điều kiện, không cần thay model hay mở lại luật FID-019. Ba sửa P0 là cần thiết để số liệu bàn giao không bị thổi phồng bởi box trùng, cách tính tên hoặc thiên lệch của người chấm.