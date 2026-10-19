Cross-check cuối — LVL-FID-008 v0.2
Tôi đã đối chiếu bản LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md với các quyết định, cổng kiểm và tiêu chí nghiệm thu được ghi ngay trong tài liệu.
Kết luận sơ bộ: v0.2 đã cải thiện đáng kể về thiết kế và khả năng truy vết, nhưng vẫn có vài điểm cần khóa trước khi duyệt code. Đặc biệt, phải tách rõ ba mục tiêu: chứng minh pipeline chạy được, chứng minh quy trình gán nhãn hoạt động, và chứng minh mô hình có chất lượng đủ tốt. Đây là ba kết luận khác nhau.
1. Các điểm cần xử lý trước khi duyệt
P0
Stage 2 đang có một quyết định chưa được khóa: Q8.
§3.8 dự định huấn luyện cả 7 lớp bằng nhãn chuyên gia TRAIN v3, nhưng §6 Q8 vẫn yêu cầu Andy duyệt việc nhập nhãn này dưới nguồn expert_import. Vì vậy, đây chưa phải kế hoạch thực thi hoàn toàn xác định.
Đề nghị: quyết định rõ trước khi code. Nếu mục tiêu chính là kiểm tra tích hợp pipeline, có thể dùng nhãn chuyên gia đã có, nhưng phải ghi rõ nguồn và không mô tả chúng là nhãn mới được tạo qua Stage 1.



P0
Gold decision v2 chưa đủ để chứng minh chất lượng theo từng lớp.
§3.8 ghi số đơn vị Gold: deposit 5, spaced strand 4, broken strand 3, crushed 3, long scratch 2, welded strand 1, bent strand 1. Đây là số lượng nhỏ; các lớp có 1–2 đơn vị đặc biệt không đủ cơ sở để kết luận tổng quát về hiệu năng.
Đề nghị: keep phải có thể trả về INSUFFICIENT hoặc INCONCLUSIVE theo lớp, không ép mọi lớp thành KEPT/REJECTED. Nếu Gold đã được dùng để lựa chọn mô hình trước đây, báo cáo phải ghi mức độ tiếp xúc; không gọi đây là test độc lập.



P0
P9 chống rò Gold cần kiểm tra cả nguồn gốc dữ liệu, không chỉ hash tệp hiện tại.
§3.3a cấm tái sử dụng dự đoán đã chạy trên Gold; §4 P9 kiểm tra ảnh Gold bị đổi tên hoặc sao chép. Hướng thiết kế đúng, nhưng hash ảnh đơn lẻ không phát hiện được mọi trường hợp biến đổi ảnh, crop hoặc một dự đoán được gắn nhầm source_run_id.
Đề nghị: bắt buộc manifest nguồn có image_id, vai trò split, hash ảnh gốc, source_run_id và hash cấu hình/model/prompt. Bổ sung kiểm tra quan hệ giữa dự đoán và ảnh nguồn, cùng kiểm thử crop/biến đổi nếu các trường hợp đó có thể đi vào pipeline.



P1
push đang nêu cứng CVAT org linevue.
§3.1 nói đây là tổ chức dùng chung LVL, nhưng pilot thực tế là Hydro. Cần xác minh FID-006 có thực sự hỗ trợ dùng chung tổ chức và định tuyến task an toàn hay không.
Đề nghị: lấy org/project/task config từ cấu hình dự án; kiểm tra task được tạo đúng dự án và không trộn nhãn giữa Hydro với LineVue.



P1
P10 chỉ kiểm tra 3 khung là kiểm thử tích hợp tối thiểu, không phải xác nhận đầy đủ CVAT.
§4 yêu cầu so khớp loại, tọa độ, mask và annotation_id. Với lỗi dài/mảnh, cần thêm trường hợp mask rỗng, box/mask biên ảnh, nhiều annotation trên cùng ảnh và thao tác sửa/xóa annotation.
Đề nghị: giữ 3 khung làm smoke test bắt buộc, đồng thời có bộ kiểm thử hình học tự động trước khi chấp nhận lô đầu.



P1
Khóa chạy lại và phục hồi tốt về ý tưởng, nhưng phải định nghĩa tính nhất quán khi lỗi giữa các bước.
§3.4 đã quy định hash, recovery_required và khóa đồng thời. Tuy nhiên, khi đầu ra đã ghi mà sự kiện chưa ghi, lần chạy tiếp theo phải kiểm tra tính toàn vẹn và xác nhận đầu ra có đúng manifest/run hiện tại hay không — không tự động coi là thành công.
Đề nghị: P8 kiểm tra thêm đầu ra hỏng/không đầy đủ, chạy lại sau phục hồi và trường hợp lệnh CVAT thành công nhưng client bị timeout.



2. Kiểm tra riêng lựa chọn welded_strand
Tài liệu §3.8 và §6 Q1 đề xuất:
- Stage 1: welded_strand, dùng khoảng 20 khung TRAIN/DEV phù hợp provenance; thử CVAT trên 3 khung trước khi đẩy lô.
- Stage 2: dự kiến cả 7 lớp, tùy quyết định Q8.
- Bằng chứng hiện có: EXP-011 point prompt 4B đạt 0,79 theo tài liệu; welded_strand chỉ có 1 đơn vị trong Gold decision v2.
Điểm cần giữ nguyên khi diễn giải: 0,79 là kết quả thí nghiệm được ghi trong tài liệu, không phải bằng chứng rằng welded_strand đã đạt chất lượng triển khai. Tôi chưa xác minh lại trực tiếp artifact EXP-011 hay cách tính metric từ tệp hiện tại.
Vì vậy, lựa chọn này hợp lý nếu mục tiêu là kiểm tra luồng Stage 1 và đo thời gian thao tác. Nó không hợp lý nếu tiêu chí thành công của pilot là chứng minh độ chính xác nhận diện lớp.
3. Cross-check các kết nối FID
Kết nối	Đánh giá từ bản v0.2
FID-002 — trạng thái/sổ sự kiện	Có quy định nguồn sự kiện, trạng thái và khóa chạy lại; cần kiểm thử đồng bộ trạng thái sau phục hồi.
FID-009/011 — split	Đã đưa vào bước split; cần bảo đảm split thực tế và manifest nhất quán với nguồn dự đoán.
FID-003/014 — Gold	Có phiên bản Gold mới, freeze và cổng sẵn sàng; cần bảo vệ chống rò và công khai mức độ đã dùng Gold.
FID-001/004/005 — cold start	Luồng có thứ tự; không được coi các điểm Qwen, SAM 3 và anomaly score là cùng thang đo.
FID-006 — Stage 1/CVAT	Đã tách batch, draft, push, pull, enough; cần xác nhận cấu hình org và độ trung thực hình học.
FID-007 — Stage 2/model	Đã tách artifact, evaluation, decision, enabled — đây là cải tiến quan trọng. Cần xử lý rõ kết quả thiếu bằng chứng theo lớp.
FID-012/013/015/016 — LineVue	Việc blocked khi W6 chưa đo, chưa có Gold và Class Card chưa đủ điều kiện là đúng hướng. Không nên mở nguồn này chỉ vì pipeline giả chạy thành công.
Đây là đánh giá về thiết kế được mô tả trong tài liệu, không phải xác nhận rằng các module FID đã được kiểm tra trực tiếp về mã nguồn hoặc API thực tế.
4. Phạm vi nghiệm thu nên khóa trước khi code
Tôi đề nghị giữ P1–P12, nhưng ghi rõ ý nghĩa của hai kết quả:
- ADD-11a — tích hợp quy trình: các bước nối đúng, cổng hoạt động, CVAT round-trip chính xác, trạng thái/sổ sự kiện truy vết được và phục hồi được.
- ADD-11b — bằng chứng về model: báo cáo huấn luyện và đánh giá, có mức độ bằng chứng rõ ràng; được phép kết luận INSUFFICIENT nếu Gold không đủ.
Không dùng việc ADD-11a đạt để tuyên bố ADD-11b đạt. Cũng không dùng kết quả lịch sử EXP-010 đã nhập với origin=experiment để tự mở cổng enable.
5. Phán quyết cuối
Chấp thuận kiến trúc có điều kiện; chưa duyệt triển khai nguyên trạng.
Căn cứ: nội dung LVL-FID-008 v0.2 DRAFT, đặc biệt §3.3–3.8, §4 và §6.
Trước khi code, cần khóa ba việc:
1. Q8: xác định Stage 2 dùng nhãn chuyên gia có sẵn hay chỉ nhãn đã qua Stage 1.
2. Gold/model decision: định nghĩa cách xử lý INSUFFICIENT theo lớp và quy tắc không tuyên bố test độc lập khi Gold đã tiếp xúc.
3. P9/P10/P8: hoàn thiện kiểm thử provenance, CVAT round-trip và phục hồi sau lỗi.
Các phần còn lại có thể giữ nguyên về cấu trúc và triển khai theo từng bước.

Lưu ý cuối: đây là cross-check trên bản v0.2 được tải lên. Tôi chưa có toàn bộ mã nguồn FID-001…016, nội dung SRS-P1-005/006/007 và CONS-035 trong lượt kiểm tra này, nên chưa thể xác nhận các tên hàm, hợp đồng dữ liệu và điều kiện cổng có khớp triển khai thực tế 100% hay không.