Tôi sẽ lấy LVL-FID-007 v0.4 làm bản đang được xem xét cuối cùng, không quay lại đánh giá v0.1 như thể những cập nhật trước chưa xảy ra.
Vì FID-007 quyết định cách LineVue tạo dữ liệu, huấn luyện model, sử dụng gold và cải thiện năng suất gán nhãn cho từng khách hàng, tiêu chuẩn duyệt phải cao hơn một bản thiết kế code thông thường. Tôi sẽ đánh giá theo ba câu hỏi cốt lõi:
1. Có đúng yêu cầu slide 2, các ô 12–16 không?
2. Có rủi ro khoa học hoặc kỹ thuật nào khiến model được giữ lại dù thực tế kém, hoặc khiến dự án không bao giờ chấp nhận được model tốt hơn không?
3. Có thể cho phép code phần nào ngay, và những gì bắt buộc phải chờ quyết định hoặc thí nghiệm?
Tôi cũng sẽ giữ nguyên các ràng buộc đã được xác lập: gold/TEST không được dùng để train; dữ liệu khách không được gộp; mọi thao tác qua ProjectStore; và duyệt thiết kế không đồng nghĩa với duyệt checkpoint hay cấp phép chạy GPU.
Quyết định cuối cùng của GPT đối với LVL-FID-007 v0.4
Chưa duyệt nguyên trạng để bắt đầu code Stage 2
Đánh giá thiết kế dựa trên toàn văn v0.4, các số liệu thí nghiệm được ghi trong tài liệu và các ràng buộc của LineVue.
Khuyến nghị: duyệt có điều kiện sau khi xử lý 4 điểm P0 bên dưới.
Tôi không đề xuất viết lại FID-007 từ đầu. v0.4 đã giải quyết được phần lớn các vấn đề quan trọng của v0.1, gồm mask thiếu, chặn rò rỉ, provenance, hạn mức đọc gold, và tách quyết định giữ model khỏi quyết định dùng model làm nháp. Nhưng còn một số điểm liên quan trực tiếp đến tính đúng đắn của kết quả và kiến trúc triển khai cần được chốt trước khi gọi đây là bản được duyệt.

1. Đánh giá tổng thể: v0.4 đã đúng hướng chưa?
Trục đánh giá	Kết luận
Bám sát slide 2, ô 12–16	Đúng hướng
Gold/TEST không tham gia train	Thiết kế đúng; cần giữ kiểm tra ở lớp điều phối
Model pre-label cho dự án riêng	Đúng hướng
Tách box và mask khi dữ liệu mask thiếu	Cải thiện quan trọng so với v0.1
Quyết định giữ model bằng so sánh ghép cặp	Đúng nguyên tắc; còn phải sửa giao thức baseline
Quyết định lớp nào được dùng nháp	Đã tách đúng khỏi quyết định giữ model
Cô lập dữ liệu khách	Nguyên tắc có, cần tiêu chí kiểm thử rõ hơn
Sẵn sàng cho code không GPU	Có điều kiện
Sẵn sàng tải checkpoint/train GPU	Chưa; phải qua các cổng riêng
Điểm tôi đánh giá cao nhất ở v0.4 là không còn đồng nhất “model được giữ” với “model phải được dùng làm nháp cho mọi lớp”. Đây là quyết định kiến trúc đúng: model có thể cải thiện phát hiện vật thể nhưng vẫn chưa tạo ra đủ lợi ích cho người sửa nháp ở một số lớp.
2. Bốn điểm P0 phải xử lý trước khi duyệt
P0-1 — Không chọn “baseline tốt nhất trên gold” rồi dùng chính gold để quyết định model mới
Trong §3.5, v0.4 chọn nháp Stage 1 tốt nhất có box làm mốc v1, dựa trên những kết quả Qwen/SAM 3 đã chấm trên gold v1. Đây là điểm cần sửa đầu tiên.
Vấn đề: nếu chọn mô hình baseline tốt nhất trong nhiều ứng viên bằng chính tập gold rồi tiếp tục dùng tập đó để quyết định ứng viên Stage 2 có tốt hơn không, quyết định đã chịu ảnh hưởng của quá trình lựa chọn trên gold. Việc chọn baseline tốt nhất có thể làm ngưỡng vượt qua khó hơn, nhưng không biến phép so sánh đó thành một đánh giá độc lập.
Sửa đề xuất cho §3.5:
- Đóng băng danh sách baseline trước khi đánh giá Stage 2.
- Nếu đã dùng gold để lựa chọn baseline, ghi rõ đó là baseline được lựa chọn trên decision gold, không gọi kết quả là đánh giá độc lập.
- Không thử nhiều cấu hình Stage 2 trên gold. Chỉ đưa ứng viên cuối, đã chọn bằng TRAIN/train-val, vào phép so sánh.
- Giữ nguyên yêu cầu so sánh ghép cặp trên cùng ảnh, cùng phiên bản gold và cùng quy tắc chấm.
Có thể tiếp tục dùng baseline Stage 1 hiện tại cho thí nghiệm hydro_sim để giữ tính liên tục với EXP-002/003/004. Nhưng báo cáo phải nêu rõ giới hạn này, và không được diễn giải kết quả là một đánh giá cuối hoàn toàn độc lập.
P0-2 — Phải định nghĩa rõ chỉ số “F1 gộp” dùng cho luật giữ model
Tài liệu ghi box F1 @ IoU 0,3 là chỉ số chính và có kết quả theo từng lớp. Tuy nhiên, dữ liệu EXP-002 trước đó cũng có điểm gộp được tính khi coi nhiều lớp lỗi như một lớp “defect”.
Đây không phải hai phép đánh giá tương đương.
Nếu model Stage 2 phải dự đoán cả vị trí lẫn lớp, phép ghép cặp và chỉ số quyết định cần phản ánh đúng yêu cầu đó. Một box đúng vị trí nhưng gán sai lớp không nên mặc nhiên được xem là dự đoán hoàn toàn đúng trong đánh giá có xét lớp.
Sửa đề xuất cho §3.5:
1. Ghi rõ phép matching có yêu cầu đúng lớp hay không.
2. Báo riêng:
   - box detection không xét lớp, để đo khả năng tìm đúng vật;
   - box detection có xét lớp, để đo khả năng tạo nháp đúng lớp.
3. Chốt trước chỉ số nào là cổng giữ model. Không đổi cách tính sau khi đã xem kết quả ứng viên.
4. Giữ bảng theo lớp, số đơn vị độc lập và khoảng tin cậy; không để một chỉ số gộp che mất lớp quan trọng bị giảm.
Tôi không khuyên thay FID-005 hoặc tự ý đổi metric trong FID-007. Việc cần làm là chốt chính xác FID-005 đang đo gì và FID-007 sử dụng kết quả nào để ra quyết định.
P0-3 — Luật bootstrap theo lớp ít đơn vị cần một trạng thái vận hành an toàn
v0.4 quy định lớp có dưới 5 nhóm đơn vị không phủ quyết việc giữ model. Quy tắc này có thể hợp lý để tránh một lớp quá nhỏ chặn toàn bộ ứng viên, nhưng cũng có nghĩa model có thể được giữ dù chưa có đủ bằng chứng rằng một lớp hiếm được cải thiện.
Sửa đề xuất:
- Giữ nguyên cách báo khoảng tin cậy bootstrap theo đơn vị.
- Với lớp có quá ít đơn vị, ghi INSUFFICIENT_CLASS_EVIDENCE hoặc trạng thái tương đương trong báo cáo lớp.
- Không diễn giải “không phủ quyết” thành “đã chứng minh không giảm”.
- Giữ T11: không bật nháp cho lớp đó nếu chưa có phép đo vận hành cho thấy giảm thời gian mà không giảm chất lượng.
- Đặt quyết định giữ model ở cấp ứng viên; đặt quyết định bật nháp ở cấp lớp.
Như vậy, bạn không cần đặt một \(\delta\) cố định thiếu cơ sở, nhưng cũng không đánh đồng thiếu bằng chứng với bằng chứng tốt.
P0-4 — Phải làm rõ hợp đồng đầu ra box + mask của hai nhánh
v0.4 đã xác định đúng rằng RF-DETR box có thể train trên toàn TRAIN, còn RF-DETR-Seg chỉ train trên khung có mask đầy đủ và khung sạch. Điều này phù hợp với phát hiện trong mã rfdetr==1.8.3 được ghi trong tài liệu: nhãn mask thiếu có thể bị diễn giải thành mask rỗng.
Tuy nhiên, kiến trúc hiện có hai nhánh nhưng T6 vẫn yêu cầu nháp mỗi đối tượng có cả box và mask. Cần định nghĩa rõ cách kết hợp hai đầu ra trong lúc suy luận.
Sửa đề xuất cho §3.2–3.4:
- Xác định nhánh nào sinh box chính.
- Xác định nhánh nào sinh mask nháp và cách ghép mask với box tương ứng.
- Nếu mask không hợp lệ hoặc không có bằng chứng đủ tin cậy, phải giữ trạng thái chưa xác minh, không giả định mask đó đúng.
- Ghi provenance của box và mask riêng nếu chúng được sinh từ hai model khác nhau.
- Giữ mask_status = unknown cho nhãn thật chưa có mask; không nhầm trạng thái này với mask rỗng hoặc mask dự đoán.
Mục tiêu không phải buộc phải có mask tốt ngay ở v1. Mục tiêu là không để hợp đồng dữ liệu nói một điều nhưng pipeline thực tế làm một điều khác.

3. Hai sửa đổi P1 nên đưa vào cùng bản trước khi đóng review
P1-1 — Bổ sung test cô lập dữ liệu khách
Ràng buộc “không gộp dữ liệu khách” là nguyên tắc xuyên suốt LineVue, vì vậy nên kiểm thử trực tiếp trong FID-007 thay vì chỉ dựa vào cách tổ chức thư mục.
Bổ sung một tiêu chí T14:
- Manifest train chỉ chứa project_id được phép.
- Manifest chứa nhiều project_id phải bị từ chối.
- Checkpoint, model artifact, manifest và log phải được ghi vào namespace của dự án tương ứng.
- Không cho phép vô tình dùng model đã train trên dữ liệu khách khác làm checkpoint khởi tạo.
- Chỉ checkpoint công khai đã qua cổng licence mới được dùng làm điểm khởi đầu mặc định.
Đây là kiểm thử rẻ, không cần GPU, nhưng có giá trị lớn đối với kiến trúc nhiều khách hàng.
P1-2 — Làm rõ cổng thời gian train và phạm vi chuyển trạng thái
FID-007 có model nhiều lớp nhưng trạng thái ENOUGH_LABELS và STAGE2 được quản lý theo lớp. Vì vậy, cần nói rõ:
- Khi chỉ một số lớp đạt ENOUGH_LABELS, model nhiều lớp được train với những lớp nào.
- Những lớp chưa đạt trạng thái có được dự đoán thử nội bộ không.
- Lớp chưa được phê duyệt sử dụng nháp Stage 2 phải tiếp tục đi Stage 1, như tài liệu đang quy định.
- Không chuyển trạng thái toàn dự án sang Stage 2 chỉ vì một lớp đã train xong.
Điểm này không nhất thiết đòi hỏi một model riêng cho từng lớp. Chỉ cần state machine và manifest phản ánh đúng phạm vi lớp đã được phép dùng.
4. Những phần nên giữ nguyên, không nên thiết kế lại
Tôi khuyên không mở lại các quyết định sau chỉ vì đang ở vòng duyệt cuối:
- Không train gold hoặc TEST.
- Không tự động thay active_model.
- Không đặt N cố định khi chưa có đường học.
- Không dùng mask giả SAM 3 làm nhãn chuẩn.
- Không ép một kiến trúc cho mọi loại lỗi.
- Không gộp quyết định giữ model với quyết định bật nháp cho lớp.
- Không tự động chạy GPU chỉ vì FID-007 được duyệt.
- Không đưa dữ liệu Hydro/hydro_sim hoặc dữ liệu khách khác vào model giao khách.
Đây là những nguyên tắc quan trọng của v0.4 và nên được giữ trong phiên bản chính thức.
5. Phạm vi có thể duyệt ngay sau khi sửa
Được triển khai sau khi chốt P0
- stage2.py với state machine, manifest, đếm nhãn mới và ghi sự kiện.
- ProjectStore integration và kiểm soát phạm vi dự án.
- Test không GPU T1–T14.
- Model giả để kiểm thử KEPT, REJECTED, INCONCLUSIVE, NO_VALID_BASELINE.
- Kiểm tra schema dữ liệu, mask_status, provenance và cổng leakage.



Vẫn phải chờ phê duyệt riêng
- Tải từng checkpoint và xác minh giấy phép.
- Chạy thử khô GPU theo README EXP được duyệt.
- Train full hydro_sim hoặc dữ liệu khách.
- Thay đổi active_model hay bật nháp cho một lớp.



Một chi tiết vận hành: gold_decision_max_reads và min_gain không nên được quyết định sau khi đã xem kết quả ứng viên. Nếu các giá trị này chưa chốt, code có thể hỗ trợ cấu hình nhưng phải từ chối chạy bước đánh giá cuối khi thiếu cấu hình bắt buộc.
6. Quyết định cuối cùng
Tôi không phê duyệt nguyên trạng v0.4 để bắt đầu toàn bộ code Stage 2. Tôi phê duyệt có điều kiện về mặt kiến trúc và khuyến nghị chuyển sang v0.5 với bốn sửa đổi P0 nêu trên.
Sau khi sửa, nên thực hiện theo thứ tự:
1. Chốt FID-007 v0.5 và cập nhật tiêu chí T1–T14.
2. Code stage2.py và test không GPU.
3. Kiểm tra adapter, parser, mask loss và hợp đồng đầu ra.
4. Andy phê duyệt riêng checkpoint/giấy phép.
5. Andy phê duyệt README EXP trước mỗi lần chạy GPU.
6. Đo trên hydro_sim trước; sau đó mới đánh giá lợi ích trên dữ liệu của dự án khách được phép sử dụng, với gold riêng.
Kết luận cốt lõi: v0.4 đã hình thành được kiến trúc Stage 2 hợp lý cho LineVue. Phần cần sửa không phải là hướng đi tổng thể, mà là những hợp đồng quyết định model nào được giữ, metric nào được dùng để chứng minh cải thiện, và cách bảo đảm hai nhánh box/mask không tạo ra nhãn sai. Sửa chính xác những điểm này sẽ giúp FID-007 trở thành nền tảng triển khai đáng tin cậy hơn, thay vì tiếp tục mở rộng tài liệu mà chưa khóa được các điều kiện ra quyết định.