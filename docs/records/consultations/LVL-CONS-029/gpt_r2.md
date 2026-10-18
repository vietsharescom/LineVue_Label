Kết luận rà soát cuối FID-013 v0.6
v0.6 đã chặt hơn đáng kể và có thể giữ cấu trúc nghiên cứu hiện tại. Nhưng tôi chưa khuyên ký “protocol locked” hoặc chạy GPU ngay. Còn một số điểm có thể làm kết quả sai diễn giải, hoặc khiến nhánh chạy không đúng điều kiện đã tuyên bố.
Tôi rà theo nội dung v0.6 bạn gửi và các quyết định/điểm đã nêu trong lịch sử tư vấn. Tôi không coi các hash, số liệu, file hay mã nguồn được trích trong FID là đã xác minh độc lập chỉ vì chúng xuất hiện trong tài liệu.
Các điểm P0 cần sửa trước khi chạy
1. Điều kiện “protocol locked” mâu thuẫn với bảng licence hiện tại (§0, §7).
§0 yêu cầu khoá checkpoint và licence từng artefact trước GPU. Nhưng §7 vẫn ghi nhiều weights, dataset train, dependency và quyền thương mại là “chưa kiểm”; AnomalyCLIP còn chưa xác nhận checkpoint cụ thể được train trên dataset nào. WinCLIP dự phòng cũng chưa có hồ sơ licence weights/dependency hoàn chỉnh.
Sửa thành một trong hai hướng:
- Hướng an toàn: trước khi chạy từng nhánh, ghi rõ model/checkpoint/revision, SHA-256, nguồn tải, licence code/weights/dataset/dependency và phạm vi được phép dùng; nhánh nào chưa đạt thì không chạy.
- Nếu Andy cho phép nghiên cứu nội bộ khi licence còn chưa rõ: ghi đó là một ngoại lệ được Andy phê duyệt riêng, có giới hạn sử dụng rõ ràng; không gọi là “đã khoá licence”, và không suy ra quyền thương mại/bàn giao.
Đặc biệt, câu “AnomalyCLIP không chạy được → WinCLIP thay” chỉ hợp lệ nếu WinCLIP đã qua cùng cổng licence và checkpoint. Nếu chưa, phương án dự phòng là “dừng zero-shot branch”, không tự động chuyển sang WinCLIP.
2. Định nghĩa “zero-shot” cần nói rõ phụ thuộc vào ROI LineVue (§2–3).
Detector zero-shot không dùng ảnh LineVue để xây detector, nhưng nhánh vẫn nhận mask cáp cache được tạo từ ảnh LineVue và có thể dùng 58 ảnh good để hiệu chỉnh ngưỡng. Vì thế nên đặt tên nhất quán trong bảng:
Zero-shot detector trên LineVue, với ROI/mask cáp LineVue và (nếu áp dụng) ngưỡng hiệu chỉnh LineVue.

Đây không làm mất giá trị thử zero-shot; nó chỉ tránh tạo ấn tượng rằng toàn bộ hệ thống không sử dụng bất kỳ thông tin LineVue nào. Báo AUROC detector không ngưỡng riêng với kết quả đã hiệu chỉnh ngưỡng, như tài liệu đã định.
3. “58 good, phân vị 99” chưa đủ xác định ngưỡng (§3).
Với 58 ảnh, phân vị 99 có thể gần như dựa vào điểm cực đại, tùy cách tính. Hơn nữa, “điểm ô/vùng” có thể có rất nhiều điểm tương quan bên trong mỗi ảnh. Tài liệu cần ghi rõ:
- Đơn vị lấy phân vị là ảnh, vùng, ô hay pixel?
- Mỗi ảnh good đóng góp một score nào (max, percentile, hay score vùng cao nhất)?
- Công thức phân vị/interpolation và cách xử lý ảnh không có vùng.
- Ngưỡng này chỉ dùng để báo FP/region/pointing, không dùng chọn model hoặc prompt.
Nếu không chốt, hai người triển khai cùng FID có thể tạo ra ngưỡng khác nhau dù dùng cùng 58 ảnh.
4. AUROC trong lượt và bootstrap cần được đặc tả đủ để tái lập (§3.1).
Hiện tài liệu nói AUROC từng lượt, trung bình trọng số theo số nhóm, bootstrap lấy nhóm trong từng lượt, nhưng chưa nêu rõ cách bootstrap bảo đảm mẫu có đủ hai nhãn. Bổ sung:
- Cách lấy mẫu nhóm theo lượt và xử lý bootstrap replicate chỉ có một nhãn.
- Với Δ AUROC, cùng một mẫu bootstrap nhóm phải áp dụng cho baseline và nhánh mới.
- Báo AUROC từng lượt, số lượt hợp lệ, macro-average và cách tính weighted-average (nếu vẫn dùng). Nêu rõ trọng số “số nhóm” là lựa chọn estimand đã định trước, không phải cách mặc định duy nhất.
- Kiểm tra và giải thích cặp số trong §3: Qwen-kNN pooled AUROC 0,604 và “baseline chỉ lượt AUROC gộp 0,843”. Cách ghi hiện tại dễ khiến người đọc tưởng hai số cùng chỉ một đại lượng. Đặt tên metric và nguồn tính cụ thể cho từng số.
Đồng thời, chỉ ghi sha256 a1136fc7… hoặc 141cfa1c… là chưa đủ cho một protocol tái lập: trong README/manifest của EXP cần hash đầy đủ, tên file, cách sinh và xác nhận số ảnh/nhãn/nhóm.
5. E2 prompt và cách đánh giá đảo thứ tự đang chưa khớp (§4.4).
Prompt hiện hỏi “Image 2 có bất thường mà Image 1 không có không?”. Nếu đảo cặp anomaly–good thành good–anomaly, đáp án đúng đổi từ yes sang no; do đó không thể tính “nhất quán khi đảo” bằng cách so hai chuỗi yes/no trực tiếp.
Chốt trước khi chạy một quy tắc rõ ràng, ví dụ:
- dùng prompt trung tính để chọn ảnh bất thường hơn; hoặc
- giữ prompt hiện tại nhưng chuẩn hoá đáp án theo vị trí ảnh good/anomaly trước khi tính consistency.
Cũng cần ghi rõ với good–good: câu trả lời yes có nghĩa gì trong phép đánh giá, và cặp đó có một ảnh “normal reference” cụ thể hay cả hai đều được xem là normal. Hai ngưỡng ghép cặp 10% đã ghi là đề xuất, cần Andy chốt trước vòng 2.
6. RQ1 “cùng thuật toán, cùng bộ nhớ” vẫn không cô lập riêng encoder (§1, §4.1).
E1-A và E1-B khác cả input resolution, lưới patch/token và cách lấy mẫu memory (10% token so với 10% patch). Tài liệu đã thừa nhận preprocessing khác nhau, nhưng cụm “chỉ đổi encoder” trong bảng RQ1 vẫn quá mạnh.
Đổi thành:
So sánh Qwen-kNN và DINOv2-kNN trong cấu hình detector-only đã khoá; kết quả gợi ý ảnh hưởng của encoder/representation, nhưng chưa cô lập encoder khỏi khác biệt độ phân giải, patch grid và memory sampling.

Nếu muốn kết luận sạch hơn về encoder, cần vòng ablation riêng với điều kiện tương thích được định nghĩa; không bắt buộc làm ngay ở vòng 1.
7. E4 chỉ dùng P0b diagnostic annotations — không nên trình bày như đánh giá chuẩn (§4.6).
Thêm một câu ngay cạnh P/R/F1 và pointing:
Kết quả trên P0b là đánh giá chẩn đoán theo annotation của Andy, không phải gold/benchmark độc lập; không dùng để xác nhận chất lượng sản phẩm hoặc làm ground truth.

Ngoài ra, điều kiện Andy duyệt API/ngân sách/quyền gửi ảnh nên yêu cầu xác nhận quyền truyền dữ liệu theo QĐ 36, không chỉ duyệt model và chi phí.
Các điểm P1 nên chỉnh để tránh diễn giải sai
- §4.2: “E1-ZS ≈ E1-C1” cần quy định “≈” là gì: CI của Δ chứa 0, hay một biên tương đương thực tiễn đã định trước? CI chứa 0 chỉ nói chưa thấy khác biệt có ý nghĩa theo phép kiểm đó; không chứng minh tương đương. Nếu chưa định nghĩa equivalence margin, viết “chưa phát hiện khác biệt rõ trong mẫu hiện tại”.
- §4.2: “mọi nhánh thấp → giới hạn dữ liệu/nhãn” vẫn là suy luận rộng. Có thể do ROI, resolution, metric, hoặc phương pháp chưa phù hợp. Hạ thành “kết quả chưa phân biệt được giới hạn mô hình với giới hạn dữ liệu/nhãn/tiền xử lý”.
- §5, SAM 3: “cùng prompt point/box” cần định nghĩa cách tạo prompt từ từng detector: lấy top proposal nào, box/point ra sao, có giới hạn số prompt không, và có giữ cùng quy tắc trên tất cả nhánh không. Nếu không, detector tốt hơn có thể được lợi do cấp nhiều/khác loại prompt.
- §4.5, E3: đã làm đúng khi dùng mẫu số là defect instances có expert mask và khóa mật độ trên DEV20. Bổ sung rằng kết quả chỉ áp dụng cho subset có mask chuyên gia, không suy rộng thành coverage trên toàn 494 defects. Quy tắc loại duplicate theo SAM score nên được khóa trước khi mở gold.
- §3.1: pointing hit hợp vùng Andy khoanh có thể rất rộng; tài liệu đã yêu cầu báo diện tích vùng/cáp, nên giữ các số đó sát bảng kết quả. Đừng chỉ báo hit rate.
- §3: “58 good dùng một lần mỗi nhánh” cần làm rõ: nhánh có thể được chấm trên 58 ảnh để ước lượng ngưỡng duy nhất, nhưng không được dùng các kết quả này để quyết định giữ/bỏ nhánh hay chọn cấu hình. Nếu có nhiều cấu hình, phải quy định cấu hình nào được hiệu chỉnh và tránh hiệu chỉnh lặp.
- §4.3: nếu không tái lập được kết quả CableInspect-AD trên split gốc, Enhanced-PatchCore vẫn có thể chạy như exploratory, nhưng phải ghi “không tái lập được benchmark gốc”; không so số trực tiếp với paper.
- §9: “Andy #760/#761 ‘ok’” và các sửa đã được đồng ý không đồng nghĩa toàn FID đã APPROVED. Giữ DRAFT và bốn quyết định §8 là phù hợp.
Khuyến nghị chốt trước khi Andy duyệt
Tôi sẽ không yêu cầu viết lại toàn bộ FID. Chỉ cần cập nhật các điểm P0 ở trên và đưa một checklist pre-GPU vào §8 hoặc README của EXP:
1. Andy phê duyệt phạm vi vòng 1 và ngoại lệ licence nếu có.
2. Manifest, nhãn, nhóm, số ảnh và hash đầy đủ của 296 ảnh + mốc Qwen được kiểm tra.
3. Cách tính AUROC/Δ/bootstrap và cách giải thích hai số pooled được khóa.
4. Quy tắc hiệu chỉnh ngưỡng từ 58 good được định nghĩa chính xác; không dùng để chọn model.
5. Model ID, revision, checkpoint hash, preprocessing và hồ sơ licence được hoàn tất cho từng nhánh sắp chạy.
6. Zero-shot được ghi đúng là detector zero-shot trên ROI cáp LineVue, kèm trạng thái calibration.
7. Test khứ hồi tọa độ và kiểm tra anomaly-map pass trước GPU.
Phán quyết: FID-013 v0.6 là một bản nghiên cứu có cấu trúc tốt; vòng 1 được thu gọn hợp lý: DINOv2-kNN, PatchCore chuẩn, AnomalyCLIP, đối chiếu với Qwen-kNN đã có. Tuy nhiên, hiện vẫn là “scope gần chốt, protocol chưa hoàn toàn khoá” vì các mâu thuẫn licence, định nghĩa ngưỡng và bootstrap có thể ảnh hưởng tính tái lập. Sau khi sửa các P0 và Andy duyệt §8, mới nên cho phép chạy GPU từng nhánh.