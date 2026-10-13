Đánh giá cuối cùng LVL-FID-006 v1.1 — trước khi code
Kết luận của tôi: duyệt có điều kiện về thiết kế; chưa duyệt triển khai code ngay.
Bản v1.1 đã giải quyết đúng trọng tâm của Stage 1: không mặc định nháp VLM + SAM 3 luôn có lợi, mà phải đo xem sửa nháp có nhanh hơn gán từ đầu theo từng lớp, trong khi chất lượng nhãn cuối không giảm hay không. Tài liệu cũng đã có cổng chống rò dữ liệu, nguồn gốc nhãn, kiểm thử CVAT round-trip và tiêu chí T1–T8. LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md

Tôi không đề nghị viết lại FID-006. Trước khi giao code, tôi khuyên xử lý một số điểm hẹp nhưng quan trọng dưới đây. Vì bạn mới cung cấp tài liệu thiết kế, đây là duyệt specification, chưa phải xác nhận code đã đúng hoặc các bài test đã pass.
1. Bốn điểm cần sửa trước khi ký duyệt
P0
P0-1 — Tách nháp sai được cài vào khỏi phép đo hiệu quả thực tế
§3.3 yêu cầu cố ý cài một tỷ lệ nhỏ nháp sai để đo automation bias. Ý tưởng này hợp lý, nhưng phải đánh dấu rõ các đối tượng được cài sai và tách kết quả của chúng khỏi phép đo thời gian thực tế của nhánh B.
Nếu trộn hai nhóm, bạn không thể biết thời gian tăng là do model thực sự tạo nháp kém hay do thử nghiệm cố tình thêm lỗi.
Sửa: có hai báo cáo: natural_draft (nháp tự nhiên) và injected_error_audit (nháp cài lỗi). Chỉ nhóm thứ nhất dùng để so sánh hiệu quả vận hành chính; nhóm thứ hai dùng để đo khả năng phát hiện và chấp nhận nháp sai.



P0
P0-2 — Làm rõ phép thử hai phiên và đảo vai
§3.4 nói hai nhóm ảnh khác nhau, cùng lỗi vật lý chỉ ở một nhánh, nhưng cũng nói “hai phiên đảo vai”. Nếu hiểu là đưa cùng lỗi vật lý sang cả hai nhánh thì sẽ vi phạm nguyên tắc chia mẫu.
Sửa: định nghĩa hai phiên là đảo thứ tự thực hiện A/B trên các nhóm ảnh ghép cặp khác nhau; không chuyển cùng đơn vị lỗi vật lý giữa hai nhánh. Ghi rõ thứ tự phiên và cách phân ngẫu nhiên.



P0
P0-3 — Không đồng nhất ID nội bộ CVAT với ID ổn định của LineVue
T4 yêu cầu ID trùng trước/sau round-trip. Đây là mục tiêu tốt nếu nói về định danh của LineVue, nhưng không nên mặc định ID nội bộ của annotation trong CVAT sẽ luôn là định danh nghiệp vụ ổn định qua mọi lần import.
Sửa: tạo annotation_id ổn định ở manifest LineVue; kiểm tra liên kết sau import/export bằng ID đó và thuộc tính hình học. Nếu CVAT đổi ID nội bộ, phải có ánh xạ rõ ràng; không âm thầm ghép nhãn sai.



P0
P0-4 — Xác định checklist lớp thuộc thành phần nào
§3.3 yêu cầu không đóng lô khi còn lớp not_reviewed. Đừng giả định đây là chức năng sẵn có của CVAT.
Sửa: quy định checklist được quản lý bởi lớp tích hợp LineVue (stage1.py/ProjectStore hoặc thành phần điều phối tương ứng). CVAT cung cấp môi trường gán nhãn; LineVue chịu trách nhiệm trạng thái hoàn tất theo lớp và chặn đóng lô.



2. Hai điều chỉnh kỹ thuật nên đưa vào đặc tả
2.1. Làm rõ hợp đồng định dạng CVAT và COCO
Tài liệu chính thức hiện hành mô tả CVAT for images 1.1 là định dạng gốc, hỗ trợ OBB, box, polygon, point, mask và attributes. Vì vậy, lựa chọn này phù hợp làm định dạng backup gốc. 

CVAT
+1



Tuy nhiên, bảng định dạng của CVAT liệt kê COCO 1.0 với các kiểu annotation và thuộc tính riêng, không nên mặc định rằng mọi OBB, point prompt và metadata nội bộ của LineVue sẽ được bảo toàn nguyên vẹn trong COCO. 

CVAT
+1



Tôi đề nghị sửa hợp đồng:
- CVAT for images 1.1: định dạng backup/round-trip cho annotation.
- COCO 1.0: định dạng xuất phục vụ huấn luyện, chỉ với các trường và kiểu annotation mà pipeline đích đã xác minh.
- LVL manifest: nguồn chuẩn cho project_id, unit_id, annotation_id, nguồn nhãn, phiên bản model/prompt, split và trạng thái review.
- Điểm prompt SAM 3: lưu trong metadata của lần suy luận, trừ khi có yêu cầu riêng biến nó thành annotation point của đối tượng.
T4 nên kiểm thử từng loại dữ liệu bằng mẫu dựng sẵn, không chỉ kiểm tra file xuất có tồn tại.
2.2. Chốt quy tắc xử lý dữ liệu thiếu hoặc lỗi
Trước khi viết code matching và log, cần định nghĩa:
- Mask rỗng hoặc không hợp lệ được ghi là lỗi/invalid, không tính như một mask đạt.
- EDIT không được đồng thời tính thành DELETE và ADD cho cùng một đối tượng nếu quy tắc matching đã xác định đây là một đối tượng tương ứng.
- Một lớp được đánh dấu no_object_confirmed chỉ sau khi người dùng đã kiểm tra; không suy ra trạng thái này từ việc không có nháp.
- Các lớp ít đơn vị lỗi phải được báo cáo riêng; không dùng nhiều khung gần trùng để tạo cảm giác cỡ mẫu lớn hơn thực tế.
Những điều này không thay đổi kiến trúc FID-006; chúng giúp kết quả kiểm thử có thể giải thích và tái lập.
3. Những phần tôi đồng ý giữ nguyên
Phần	Đánh giá
Đo thời gian hoàn thành nhãn đạt chuẩn làm chỉ số chính	Đồng ý
So sánh sửa nháp với gán từ đầu, ghép cặp độ khó	Đồng ý
Quyết định SUGGEST/MAIN theo từng lớp	Đồng ý
Task chung theo ảnh, checklist riêng cho từng lớp YES/NO	Đồng ý
Chặn GOLD/TEST khỏi Stage 1, kiểm tra unit_id	Đồng ý
Pilot 20 ảnh để hoàn thiện phép đo, không tuyên bố kết quả tổng quát	Đồng ý
Chỉ báo số lượng theo lớp ở ô 11, không tự động quyết định đủ nhãn	Đồng ý
Tách nhãn đã duyệt khỏi GOLD	Đồng ý
CVAT có chức năng quality control và review, nhưng các chức năng analytics/quality analytics được tài liệu hiện hành giới hạn theo sản phẩm. Vì vậy, quyết định ghi thời gian bằng công cụ riêng của LineVue là hợp lý, không cần phụ thuộc vào analytics của CVAT. 

CVAT
+1



4. Quyết định duyệt
Duyệt có điều kiện — LVL-FID-006 v1.1
Phạm vi: đặc tả Stage 1, chưa phải xác nhận code hoặc kết quả chạy thực tế.

Trước khi code chính thức
- [ ] Sửa bốn điểm P0 ở trên.
- [ ] Andy duyệt lại v1.1; đến lúc đó v1.0 vẫn là bản được phê duyệt theo lịch sử tài liệu.
- [ ] PA-015 được duyệt.
- [ ] Có quyền cài CVAT trước khi chạy các kiểm thử tích hợp phụ thuộc CVAT.
- [ ] Xác nhận cổng E6 sau kết quả EXP-003 lượt 2 và EXP-004 trước khi chạy thử Stage 1 theo kế hoạch.
  
  
  Sau khi code
- [ ] T1–T3 và T5–T8 pass trên dự án giả theo §5.
- [ ] T4 pass trên phiên bản CVAT thực tế đã cài.
- [ ] Nhánh nháp tự nhiên và nhánh cài lỗi có báo cáo riêng.
- [ ] Không có GOLD/TEST trong batch Stage 1; manifest và nguồn nhãn truy vết được.

Khuyến nghị cuối: không cần thiết kế lại FID-006. Hãy sửa đúng các điểm trên, rồi triển khai từng phần theo T1–T8. Tôi chưa thể ký xác nhận “đã sẵn sàng chạy code” chỉ dựa vào tài liệu, bởi PA-015 và các cổng phê duyệt/cài đặt vẫn đang mở; nhưng về hướng kiến trúc, bản v1.1 đã đủ vững để tiến tới duyệt triển khai sau khi hoàn tất các điều kiện này.