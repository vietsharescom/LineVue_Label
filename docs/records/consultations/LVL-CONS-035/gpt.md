Phản biện LVL-FID-008 v0.1 — mức độ kết nối, rủi ro và điều kiện phê duyệt
1. Phán quyết tổng thể
Khuyến nghị: chưa duyệt để code nguyên trạng; duyệt có điều kiện phần kiến trúc pipeline và yêu cầu sửa các cổng trạng thái trước khi triển khai.
LVL-FID-008 đi đúng hướng khi gom FID-001 đến FID-016 vào một lệnh điều phối, giữ trạng thái lớp trong StateLog, tách nhật ký chạy khỏi sổ trạng thái, và không cho pipeline tự quyết những việc cần Andy duyệt.
Nhưng tài liệu hiện có một số rủi ro quan trọng: trạng thái dự án chưa chắc phản ánh đầy đủ tính hợp lệ của bằng chứng; cơ chế chạy lại có thể bỏ qua các thay đổi đầu vào; cổng gold và keep chưa tách đủ rõ giữa đã có kết quả với đủ điều kiện dùng kết quả; và đường Hydro có dữ liệu nháp sẵn nhưng chưa chứng minh toàn bộ quy trình từ CVAT đến model được đăng ký đã chạy trọn.
Tôi đánh giá theo nội dung FID-008 bạn cung cấp. Chưa có mã nguồn thực tế của FID-001…016, ProjectStore, StateLog và stage2_models trong nội dung này, nên các nhận định về hợp đồng API là rủi ro cần kiểm tra, không phải kết luận rằng mã hiện tại chắc chắn có lỗi.
Nên giữ
- Một CLI điều phối, không viết lại các FID.
- StateLog là nguồn trạng thái chính; runs.jsonl là nhật ký thực thi.
- Adapter nguồn nháp có metadata và truy vết.
- blocked khi LineVue chưa đủ điều kiện, thay vì giả vờ pipeline đã chạy.
- Dùng dữ liệu TRAIN và không lấy nháp từ các lượt đã chạy trên Gold.



Cần sửa trước khi code
- Định nghĩa rõ trạng thái theo từng lớp, từng phiên bản và từng vòng huấn luyện.
- Chốt điều kiện idempotency, phục hồi sau lỗi và xử lý chạy đồng thời.
- Tách kết quả đánh giá khỏi quyết định duyệt model.
- Xác minh luồng gold → coldstart → decide không làm nhiễm Gold vào nguồn nháp huấn luyện.
- Làm rõ Stage 2 huấn luyện một lớp hay bảy lớp và cách đánh giá tương ứng.



2. Các vấn đề nghiêm trọng nhất
Thứ tự dưới đây dựa trên mức ảnh hưởng đến tính đúng đắn và khả năng nghiệm thu, không phải mức độ dễ lập trình.
P0 — Cổng Gold có nguy cơ bị định nghĩa quá đơn giản
§3.1 mô tả gold tạo Gold set và chuyển sang GOLD_READY; coldstart sau đó chạy trên khung Gold và ghi kết quả đánh giá. Về mặt kiến trúc, điều này có thể hợp lệ nếu Gold chỉ dùng cho đánh giá. Tuy nhiên, tài liệu chưa định nghĩa rõ đầu ra nào từ Gold được phép đi vào bước nào tiếp theo.
Đặc biệt, §3.2 nói các dự đoán EXP-003/006/011 chạy trên khung Gold bị cấm dùng cho Stage 1, trong khi các dự đoán EXP-005/008 trên 20 khung DEV thuộc TRAIN v3 được phép dùng lại. Đây là quy tắc tốt, nhưng mới kiểm soát theo nguồn dự đoán được khai báo; chưa đủ để chứng minh không có rò rỉ qua ảnh, crop, mask, cache hoặc file trung gian.
Sửa bắt buộc:
- Mỗi ảnh và mọi sản phẩm dẫn xuất phải mang split_id, source_frame_id, source_run_id và nguồn dữ liệu.
- stage1.check_batch phải kiểm tra nguồn gốc của cả ảnh lẫn dự đoán, không chỉ tên tập tin hay thư mục.
- Chặn mọi mẫu thuộc Gold/holdout trong lô huấn luyện, kể cả khi được đổi tên hoặc copy sang thư mục khác.
- Tách quyền đọc Gold: bước đánh giá được đọc; bước tạo nháp huấn luyện không được lấy kết quả dự đoán từ Gold để tái sử dụng.
- Lưu hash và danh sách mẫu thực tế đã đánh giá để có thể kiểm toán.
Phân biệt quan trọng: cấm tái sử dụng dự đoán trên Gold cho Stage 1 là chưa đủ nếu model, ngưỡng hoặc prompt đã được lựa chọn dựa trên nhiều lần xem kết quả Gold. Nếu Gold đã tham gia quyết định phát triển, phải ghi rõ mức độ tiếp xúc; không mặc nhiên gọi đó là test độc lập.
P0 — keep đang trộn ba khái niệm
§3.1 dùng stage2.evaluate_keep rồi record_keep để ghi KEPT / REJECTED / INCONCLUSIVE. Nhưng §3.2(b) chỉ cho model đang KEPT tạo nháp; §3.6 cũng nhắc EXP-010 đã KEPT trong thử nghiệm nhưng model chưa được đăng ký qua stage2.train.
Tài liệu đang cần phân biệt:
1. Training completed: huấn luyện đã kết thúc.
2. Evaluation completed: đã chạy đánh giá với đủ dữ liệu.
3. Model accepted/deployed for drafting: người có thẩm quyền chấp nhận model làm nguồn nháp.
Một model có thể đã train và có kết quả đánh giá nhưng chưa được chấp nhận cho pipeline. Ngược lại, model được chấp nhận không có nghĩa mọi lớp đều đủ bằng chứng để dùng nháp.
Sửa bắt buộc: tách model_artifact_status, evaluation_status, deployment_status hoặc một cấu trúc tương đương. KEPT cần tham chiếu đến chính xác model hash, dataset manifest, gold version, metric report và quyết định duyệt. Không dùng một nhãn KEPT chung để đại diện cho mọi việc này.
P0 — “Một lớp chạy trọn vòng” chưa khớp hoàn toàn với “Stage 2 train cả 7 lớp”
Q1 đã nhận diện đúng mâu thuẫn: welded_strand có nháp tốt nhất trong một thử nghiệm nhưng chỉ có một đơn vị Gold; deposit có năm đơn vị nhưng nháp yếu. Một lựa chọn ưu tiên cải thiện khả năng gán nhãn, lựa chọn kia ưu tiên khả năng đánh giá.
Hai mục tiêu này không thể gộp thành một bằng chứng nghiệm thu:
- Pilot Stage 1: đo thời gian duyệt, thao tác sửa, chất lượng nháp và tỷ lệ nháp hữu ích.
- Pilot Stage 2: đo việc huấn luyện, đánh giá và đăng ký model theo tiêu chí đã định trước.
Nếu Stage 2 huấn luyện bảy lớp nhưng Gold chỉ đủ đánh giá một số lớp, không thể kết luận cả bảy lớp đều đạt. Tương tự, nếu train một lớp deposit, phải ghi rõ đây là model một lớp và không suy rộng kết quả sang pipeline đa lớp.
Khuyến nghị: tách ADD-11 thành hai tiêu chí con: một lớp đi hết vòng kỹ thuật và một lớp có đủ bằng chứng để quyết định model. Nếu yêu cầu của James bắt buộc chỉ có một tiêu chí, phải thống nhất trước rằng nghiệm thu chứng minh tính nối liền của pipeline hay hiệu quả của mô hình. Đây là hai tuyên bố khác nhau.
P1 — Idempotency đang mô tả chưa đủ để bảo đảm chạy lại an toàn
§3.3 nói chạy lại cùng đầu vào thì bỏ qua; đứt giữa chừng thì tiếp tục từ chỗ đứt. Đây là mục tiêu đúng, nhưng cần định nghĩa “cùng đầu vào” chính xác.
Nếu nội dung file thay đổi nhưng đường dẫn giữ nguyên, hoặc prompt/config/model version đổi, pipeline không được bỏ qua dựa trên tên bước và tên file.
Tôi đề nghị khóa định danh lần chạy bằng:
- step_id + class_id + project_id.
- Hash nội dung đầu vào và manifest.
- Hash cấu hình, prompt, model, phiên bản pipeline.
- Phiên bản trạng thái trước khi chạy.
- Hash và trạng thái xác nhận của đầu ra.
Nếu cùng đầu vào và cùng cấu hình, có thể tái sử dụng đầu ra đã hoàn tất. Nếu một trong các yếu tố thay đổi, phải tạo lần chạy mới hoặc yêu cầu người dùng xác nhận việc chạy lại.
Cần thêm test cho các trường hợp: tiến trình chết giữa lúc ghi file và ghi trạng thái; đầu ra đã tạo nhưng chưa ghi sự kiện; hai lệnh cùng chạy; file đầu vào đổi nội dung nhưng giữ tên; và bước trước thành công nhưng bước sau bị chặn.
P1 — Một sự kiện trạng thái không nên bị ghi trước khi đầu ra hợp lệ
P1 yêu cầu khi thiếu điều kiện thì ghi blocked nhưng không thay đổi trạng thái. Điều này đúng về ý nghĩa trạng thái, nhưng nhật ký vẫn nên ghi nhận lần thử bị chặn.
Tôi khuyến nghị:
- runs.jsonl: ghi lần chạy blocked kèm lý do.
- StateLog: không chuyển lớp sang trạng thái tiến triển mới.
- Bước thành công: chỉ ghi sự kiện chuyển trạng thái sau khi đầu ra đã được kiểm tra và lưu bền vững.
- Nếu không chắc bước đã hoàn tất, trạng thái phải phản ánh interrupted/recovery_required hoặc trạng thái tương đương, không giả định thành công.
Không cần bắt buộc thêm đúng tên trạng thái này nếu FID-002 có mô hình sự kiện khác; điều bắt buộc là phân biệt rõ “đã thử chạy” với “đã chuyển trạng thái hợp lệ”.
3. Vấn đề kết nối giữa các FID
Bảng §3.5 là danh sách gọi module, nhưng danh sách gọi module chưa phải hợp đồng tích hợp. Trước khi code pipeline.py, cần xác nhận các hợp đồng đầu vào/đầu ra sau.
Kết nối	Rủi ro cần kiểm tra	Điều kiện nghiệm thu
FID-002 ProjectStore / StateLog	Trạng thái trong event log và trạng thái suy ra từ file có thể lệch nhau	Có quy tắc chuyển trạng thái hợp lệ, phát hiện sự kiện trùng và phục hồi khi gián đoạn
FID-009 / 011 → FID-003	Split và Gold có thể không dùng cùng một định danh ảnh hoặc manifest	Mọi đơn vị Gold truy được về ảnh nguồn và vai trò split
FID-001 / 004 → FID-005	Dự đoán có thể thiếu phiên bản prompt, model hoặc liên kết box–mask	Từ mỗi kết quả đánh giá truy ngược được đến đúng lần chạy và đầu vào
FID-005 → FID-006	YES / NO có thể được ghi nhưng không lưu căn cứ và phạm vi quyết định	Quyết định lưu người duyệt, thời điểm, lý do, Gold version và phạm vi lớp
FID-006 → CVAT → FID-006 pull	Task có thể đã sửa nhưng chưa pull, hoặc pull lặp làm nhân đôi nhãn	Lưu task ID, phiên bản task, hash dữ liệu và trạng thái import
FID-006 → FID-007	Nhãn được duyệt có thể bị trộn với Gold hoặc nhãn của phiên bản taxonomy khác	Manifest huấn luyện xác định rõ nguồn, lớp, phiên bản và split
FID-007 → nguồn stage2_model	Model đã train có thể chưa được chấp nhận cho tạo nháp	Chỉ model được đăng ký và được bật cho lớp tương ứng mới được tạo nháp
FID-012 / 013 / 004 / 015 / 016 → LineVue	Các bước hiện hữu không có nghĩa toàn chuỗi tạo box đã được chứng minh	Giữ blocked đến khi W6 được thử nghiệm và LineVue có Class Card/Gold đạt cổng
Một lỗi cấu hình đáng chú ý: CVAT org=linevue
Trong bảng §3.1, lệnh push dùng push_task với tổ chức CVAT linevue, trong khi §3.6 yêu cầu chạy thử trên Hydro.
Nếu linevue là tên tổ chức CVAT thực tế dùng chung cho các dự án thì không nhất thiết sai; nhưng nếu đây là cấu hình gắn riêng với LineVue, pilot Hydro có thể đẩy task vào nhầm tổ chức hoặc project.
Sửa: tổ chức CVAT, project/task ID và các nhãn nguồn phải lấy từ cấu hình dự án. Thêm test khẳng định Hydro không vô tình dùng cấu hình LineVue và ngược lại.
Hai nguồn nháp cần chung giao diện nhưng không nên chung giả định
Giao diện:
source.drafts(batch, classes) → drafts + meta
là hợp lý. Tuy nhiên, Hydro và LineVue có đầu vào và trạng thái trưởng thành khác nhau:
- Hydro có các dự đoán Qwen/SAM 3 đã lưu, có thể tái sử dụng khi kiểm tra được provenance.
- LineVue có anomaly map, bước tạo vùng, bước tạo box W6 chưa đo, và hiện chưa có lớp được duyệt hoặc Gold.
Do đó, không nên buộc hai nguồn phải trả cùng một mức độ tin cậy hoặc cùng loại bằng chứng. Schema chung có thể có source_status, proposal_method, evidence_level, class_mapping_status và limitations. Một trường score chung không đủ nếu các nguồn tạo score theo những định nghĩa khác nhau.
Đặc biệt, không được coi score từ Qwen, SAM 3, anomaly map và DINOv2 là cùng một thang xác suất.
4. Những điểm cần chỉnh ngay trong §3.1–§3.6
4.1. Trạng thái phải xác định theo lớp, không chỉ theo dự án
Một dự án có thể có deposit đủ điều kiện Stage 2 nhưng welded_strand chưa đủ Gold; một lớp đã có model nhưng lớp khác chưa có anchors. Vì vậy, status cần hiển thị theo tối thiểu ba chiều:
- Project state: dự án đã khởi tạo, split đã khóa, cấu hình hợp lệ hay chưa.
- Class state: trạng thái của từng lớp, phiên bản Class Card và các cổng đã qua.
- Model state: model nào đang được chấp nhận cho lớp nào, dựa trên lần đánh giá nào.
Không nên dùng một trạng thái tổng duy nhất để suy ra mọi lớp đều đã đạt cùng tiến độ.
4.2. Cần định nghĩa rõ “bước tiếp theo”
status không nên chỉ lấy sự kiện mới nhất rồi đoán bước tiếp theo. Nó phải dựa trên máy trạng thái và điều kiện tiên quyết.
Ví dụ:
- Đã có nhãn duyệt nhưng thiếu checklist → bước tiếp là hoàn tất checklist, không phải train.
- Đã train nhưng Gold không đủ bằng chứng → bước tiếp là bổ sung đánh giá hoặc ghi INCONCLUSIVE, không phải tự động keep.
- Model đã được chấp nhận nhưng chưa bật cho lớp → không được dùng làm nguồn nháp.
- LineVue chưa có W6 → trả blocked với lý do và hành động cần làm.
Mỗi bước cần khai báo điều kiện trước, đầu ra bắt buộc, lỗi có thể phục hồi và hành động tiếp theo.
4.3. gold không nên bị gọi lại như một bước bình thường
Theo §3.1, Gold có bước gán, đóng băng và xác nhận. Sau khi đóng băng, không nên cho phép lệnh gold thông thường ghi đè Gold hiện có.
Nếu cần thay đổi Gold, phải tạo phiên bản mới, lưu lý do và đánh giá ảnh hưởng đến các model đã dùng phiên bản cũ. Đây là điều kiện cần để so sánh các lần chạy Stage 2 có ý nghĩa.
4.4. due phải gắn với model hiện hành
§3.1 mô tả due đếm số nhãn mới theo lớp. Cần xác định:
- Nhãn nào được tính là mới: nhãn đã duyệt sau lần train nào?
- Có loại trừ nhãn đã dùng trong lần train gần nhất không?
- Nếu nhãn cũ được sửa, có được tính là dữ liệu mới không?
- Nếu Class Card thay đổi định nghĩa, model cũ còn được coi là hợp lệ không?
Nên theo dõi label_revision và last_trained_label_revision hoặc một cơ chế tương đương. Nếu không, bộ đếm có thể yêu cầu train lại sai hoặc bỏ sót nhu cầu train lại.

5. Đánh giá P1–P8: tiêu chí nào đã đủ?
Tiêu chí	Nhận xét	Bổ sung cần thiết
P1 — Cổng	Đúng hướng	Kiểm tra không tạo artifact huấn luyện khi bị chặn; phân biệt log lần thử và trạng thái
P2 — Không tự quyết	Đúng hướng	Lưu người duyệt, lý do, phạm vi quyết định; kiểm tra không có đường vòng CLI
P3 — Chạy lại	Chưa đủ	Hash nội dung, cấu hình, model, prompt; kiểm thử phục hồi và chạy đồng thời
P4 — Truy vết	Chưa đủ	Bổ sung manifest mẫu, hash model và báo cáo đánh giá; hash đầu vào đơn lẻ chưa đủ
P5 — Nguồn nháp	Đúng hướng	Chuẩn hóa schema và ý nghĩa score; kiểm tra provenance cả ảnh lẫn dự đoán
P6 — status	Chưa đủ	Test mọi trạng thái hợp lệ và các tổ hợp trạng thái lớp/model
P7 — Trọn vòng giả	Cần mở rộng	Có crash recovery, dữ liệu thay đổi, duplicate pull, Gold leak và cấu hình chéo dự án
P8 — Hydro thật	Cần chốt mục tiêu	Phân biệt nghiệm thu pipeline kỹ thuật với nghiệm thu chất lượng model
Điểm đặc biệt: P7 là kiểm thử logic điều phối; nó không chứng minh CVAT thật, model thật hay quy trình phục hồi thật hoạt động đúng. P8 mới là bằng chứng tích hợp thực tế, nhưng cũng không tự động chứng minh hiệu quả nhận dạng.
Tôi sẽ bổ sung một tiêu chí P9: không thể dùng dữ liệu Gold làm dữ liệu huấn luyện, kể cả qua nguồn nháp đã lưu, cache hoặc file được đổi tên. Tiêu chí này phải có test âm chứng minh lệnh bị chặn.

6. Ý kiến về Q1–Q7: nên chốt thế nào?
Q1

Lớp pilot
Tôi nghiêng về welded_strand cho pilot Stage 1 nếu mục tiêu chính là đo quy trình sửa nháp, vì tài liệu cho biết nháp EXP-011 có kết quả tốt hơn. Nhưng không dùng kết quả đó làm bằng chứng Stage 2 đạt khi Gold chỉ có một đơn vị.
Stage 2 cần một tiêu chí riêng. Nếu chọn deposit, phải chấp nhận rằng pilot chủ yếu kiểm tra pipeline và có thể không chứng minh được lợi ích của nháp yếu. Không nên trộn hai kết quả thành một tuyên bố “đã chứng minh pipeline hiệu quả”.



Q2

Dùng dự đoán Hydro đã lưu
Đồng ý, nếu kiểm tra được hash ảnh, split, prompt, model và cấu hình. Không khớp provenance thì phải chạy lại trên dữ liệu TRAIN hợp lệ, không được tự tái sử dụng.



Q3

Lô khoảng 20 khung
Phù hợp cho pilot vận hành một người. Tuy nhiên, 20 khung chỉ đo quy trình và thời gian ban đầu; không đủ để kết luận recall theo lớp, chất lượng model hoặc khả năng tổng quát hóa.



Q4

Tỷ lệ nháp cài sai 5%
Có thể giữ làm tham số thí nghiệm, không coi là mức tối ưu đã được chứng minh. Ghi seed và số nháp thực tế được cài sai; kiểm tra nhãn sau khi đưa vào CVAT.



Q5

Để A/B sau deploy
Đồng ý nếu mục tiêu trước mắt là chứng minh tích hợp. Nhưng khi báo cáo ADD-11 phải ghi rõ chưa so sánh lợi ích của nguồn nháp; không được dùng kết quả pilot để tuyên bố Qwen/SAM 3 hiệu quả hơn gán từ đầu.



Q6

Một seed khi deploy, ba seed khi báo cáo
Hợp lý để giảm chi phí. Nhưng một seed chỉ chứng minh một lần chạy; cần lưu seed và cấu hình. Báo cáo ba seed phải dùng cùng quy tắc split và đánh giá, không chọn seed tốt nhất để đại diện.



Q7

Ghi record_keep cho EXP-010
Không ghi như một quyết định pipeline mới chỉ vì EXP-010 có kết quả thí nghiệm trước đó. Cần lưu đây là kết quả lịch sử được nhập vào sổ, phân biệt với model đã được đăng ký qua quy trình Stage 2. Chỉ ghi KEPT nếu đủ điều kiện và có quyết định được truy vết.




7. Thứ tự sửa và triển khai tôi khuyến nghị
1. Chốt hợp đồng trạng thái trước. Định nghĩa các trạng thái hợp lệ, chuyển trạng thái, điều kiện chặn, quyết định người dùng và cách phiên bản hóa Gold/model/Class Card.
2. Chốt hợp đồng dữ liệu giữa các FID. Manifest, schema nháp, schema nhãn đã duyệt, schema model và provenance. Không sửa logic bên trong các FID nếu chưa cần.
3. Viết test P1–P7 mở rộng. Đặc biệt kiểm thử idempotency, crash recovery, Gold leakage, duplicate CVAT pull và cấu hình Hydro/LineVue.
4. Chạy pilot CVAT thật trên 3 khung. Kiểm tra đẩy task, sửa, pull, import lặp và đối chiếu annotation trước khi chạy lô 20.
5. Chạy Hydro pilot một lớp. Báo cáo riêng thời gian, thao tác, tỷ lệ nháp dùng được, số nhãn sửa và lỗi pipeline. Chưa tuyên bố hiệu quả model nếu chưa có đủ bằng chứng.
6. Giữ LineVue ở trạng thái blocked. Chỉ mở nguồn này sau khi W6 có kết quả thử nghiệm và Class Card/Gold đáp ứng cổng tương ứng.
Kết luận
Tôi đánh giá LVL-FID-008 có nền tảng kiến trúc tốt nhưng v0.1 chưa đủ chặt để trở thành đặc tả triển khai nguyên trạng. Giá trị lớn nhất của FID là tạo một luồng có thể nhớ trạng thái, biết bước kế tiếp, truy vết và dừng đúng lúc cần người duyệt. Rủi ro lớn nhất là một pipeline chạy trơn tru nhưng báo trạng thái sai, dùng nhầm dữ liệu hoặc biến kết quả thí nghiệm cũ thành quyết định model chính thức.
Tôi đề nghị nâng lên v0.2 trước khi code, ưu tiên bốn việc: (1) tách trạng thái model/đánh giá/triển khai; (2) khóa provenance và chống rò Gold; (3) định nghĩa idempotency và phục hồi; (4) chốt phạm vi nghiệm thu ADD-11. Sau khi bốn việc này được giải quyết, phần còn lại của v0.1 có thể giữ phần lớn cấu trúc hiện tại, tránh viết lại các FID đã có.