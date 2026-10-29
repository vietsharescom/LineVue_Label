Các điểm cần thay đổi trong Phần 1 / Phần 2
E9.1 — So sánh phương án A và C
Trước: A là phương án hiện tại; C bổ sung model nền pretrain Hydro làm nguồn nháp Stage 0. So sánh được đặt trong bối cảnh RF-DETR trên LineVue có Recall@10 = 0,52 và Precision ≈ 0,60.

Sau: Phải định nghĩa lại A và C như một phép so sánh giữa hai hệ thống có nguồn nháp và chuẩn nhãn khác nhau:
- A: RF-DETR train trên LineVue, 1 lớp lỗi, nhãn v1.5.
- C: model nền pretrain Hydro (+ dữ liệu ngoài), 7 lớp Hydro + other.
Các số R@10 = 0,52 và P ≈ 0,60 chỉ mô tả A theo nhãn v1.5; không phải đường cơ sở đã đo theo chuẩn Hydro, và chưa có phép so sánh công bằng A–C trên cùng một bộ gold theo chuẩn mới.

Vì sao: A và C khác nhau cả về nguồn model, số lớp và hệ thống nhãn. Chênh lệch kết quả sau này có thể đến từ một hoặc nhiều yếu tố đó, không thể quy hết cho việc dùng model nền.
E9.3 — Thí nghiệm phân xử A và C
Trước: Chạy pilot A–C trên cùng ảnh LineVue, dùng cùng gold/taxonomy/evaluator; đề xuất 30–50 ảnh làm pilot thăm dò và chỉ chọn C nếu giảm thời gian thao tác mà không làm giảm chất lượng.

Sau: Giữ nguyên nguyên tắc thí nghiệm đối chứng, nhưng phải dựng gold LineVue theo chuẩn Hydro trước khi chấm A và C. Gold cần được rà để bổ sung các vết bị bỏ sót, xử lý rõ mold, discoloration, deposit, other, và xác định cách chấm các vết không còn thuộc taxonomy mới. Không dùng trực tiếp VALID v1.5 hiện tại làm gold chuẩn mới. Nếu dùng 30–50 ảnh, ghi rõ đây là pilot khám phá, không phải bằng chứng thống kê chắc chắn.

Cần báo cáo riêng:
- Chất lượng phát hiện theo chuẩn Hydro mới.
- Thời gian người dùng hoàn tất và số lần sửa nháp.
- Precision/Recall theo lớp, cùng các lỗi bỏ sót và phát hiện sai.
- Kết quả theo từng video hoặc nhóm điều kiện, tránh chỉ báo cáo một điểm tổng hợp.
Vì sao: VALID hiện tại chỉ gồm 15 ảnh từ 3 video; gold còn thiếu vết thật và taxonomy cũ không tương thích hoàn toàn với taxonomy mới. Nếu chấm trực tiếp trên gold cũ, phép so sánh có thể thiên lệch và không phản ánh chất lượng theo yêu cầu hiện hành.
E9.4 — Có đủ cơ sở để kết luận C tốt hơn A không?
Trước: C đáng thử có điều kiện; Hydro F1 hoặc kết quả từ model nền không đủ để kết luận sẽ chuyển giao tốt sang LineVue.

Sau: Kết luận thận trọng hơn: chưa có số liệu so sánh trực tiếp nào trên chuẩn nhãn Hydro mới để xác định A hay C tốt hơn. A cũng chưa được đo trên chuẩn nhãn mới; không thể xem các số v1.5 là baseline tương đương để kết luận C thắng hay thua.

Vì sao: A được huấn luyện trên 45 ảnh/266 vết theo nhãn cũ, trong đó 87 vết là mold. Khi chuyển taxonomy, cả nhãn train lẫn cách đánh giá đều thay đổi. Ngoài ra, GT3 cho P = 0,48 và R = 0,45 trên 24 ảnh thuộc 13 video, thấp hơn VALID; điều này cảnh báo kết quả VALID có thể không đại diện tốt, nhưng cũng chưa đủ để xác định nguyên nhân hoặc kết luận model sẽ hoạt động thế nào theo taxonomy mới.
E9.2 — Lưu đồ phương án C
Trước: Luồng cold-start có bước zero-shot → đánh giá → quyết định dùng nháp hay chuyển sang gán nhãn thủ công; C có thể bổ sung model nền làm nguồn nháp.

Sau: Giữ luồng cold-start, nhưng phải phân biệt rõ zero-shot là một nhánh thí nghiệm, không phải nguồn nháp hiện tại của A. Trong nhánh so sánh thực tế, thể hiện A (RF-DETR LineVue 1 lớp, nhãn v1.5) và C (model nền Hydro 7 lớp + other) như hai ứng viên riêng. Cả hai phải được đánh giá theo gold chuẩn Hydro mới trước khi quyết định sử dụng.

Vì sao: Qwen3-VL và GPT là kết quả thí nghiệm, không phải nguồn nháp hiện hành. Mô tả trước đó dễ khiến người đọc hiểu nhầm phép so sánh A–C là so sánh RF-DETR với zero-shot.
E1.1 / E7.1 — Diễn giải số liệu LineVue cũ
Trước: R@10 ≈ 0,52 và P ≈ 0,60 được dùng làm mô tả hiệu năng RF-DETR trên LineVue, với lưu ý rằng kết quả cần kiểm chứng thêm.

Sau: Mọi chỗ trích dẫn hai số này phải ghi rõ “theo nhãn LineVue v1.5, VALID v1 (15 ảnh, 3 video)”. Có thể bổ sung rằng khi bỏ mold và discoloration khỏi phép chấm, số liệu được báo cáo là R@10 = 0,62, P = 0,53, F1 = 0,57; nhưng đây vẫn là phép chấm theo dữ liệu và cách xử lý nhãn cũ, không phải kết quả theo chuẩn Hydro mới. Không dùng các số này làm bằng chứng hiệu năng theo taxonomy mới.

Vì sao: 61/172 vết thuộc mold và discoloration; chỉ có 10 vết deposit; nhãn deposit cũ còn lẫn với mốc. Đồng thời, các vết bị bỏ sót trong gold có thể khiến Precision bị đánh giá thấp giả. Hai thay đổi này tác động theo các hướng khác nhau nên không thể suy ra trước kết quả mới sẽ tăng hay giảm.
E9.5 — Điều kiện quyết định triển khai C
Trước: Chọn C nếu pilot cho thấy giảm ít nhất 20% thời gian thao tác mà chất lượng không suy giảm; ngưỡng 20% được ghi là đề xuất V3.

Sau: Giữ mức giảm 20% như ngưỡng đề xuất để ra quyết định, không phải tiêu chuẩn đã được xác thực. Chỉ áp dụng sau khi A và C được chấm trên cùng bộ gold theo chuẩn Hydro mới, với tiêu chí chất lượng và quy tắc chấp nhận được chốt trước khi chạy. Nếu chưa có gold đáng tin cậy, kết quả pilot chỉ được dùng để học hỏi, chưa đủ để quyết định thay nguồn nháp chính thức.

Vì sao: Các số đo hiện có chưa tương thích về taxonomy và có rủi ro từ gold thiếu nhãn. Không thể xác định “chất lượng không suy giảm” bằng cách so sánh trực tiếp với baseline v1.5.
Kết luận cuối Phần 2
Trước: C là phương án nên thử có điều kiện; không triển khai toàn bộ B1–B4 ngay.

Sau: Vẫn giữ kết luận này, nhưng thay đổi điều kiện tiên quyết: trước tiên chuẩn hóa gold LineVue theo Hydro và đo lại A; sau đó mới so sánh A–C trên cùng chuẩn. Chưa có căn cứ để tuyên bố C tốt hơn A, cũng chưa có căn cứ để loại C.

Vì sao: Thông tin mới làm thay đổi cách diễn giải baseline và thiết kế thí nghiệm, nhưng chưa cung cấp kết quả trực tiếp nào chứng minh model nền Hydro tốt hơn hay kém hơn trên LineVue theo taxonomy mới.
