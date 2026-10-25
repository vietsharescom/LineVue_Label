LVL-FID-018 v0.6 — Final Cross-Check
APPROVE WITH 4 REQUIRED FIXES
Tôi đã kiểm tra bản FID-018 v0.6 theo mục tiêu gốc của James, các quyết định QĐ 117–120, số liệu LineVue và tính hợp lệ của thí nghiệm EXP-053.

Phán quyết: Thiết kế đã đủ trưởng thành để triển khai Stage 0, không cần mở thêm một vòng tư vấn kiến trúc. Tuy nhiên, tôi phát hiện 4 vấn đề cần sửa trước khi chạy phép đo chính thức, trong đó có một lỗi số học trong quy đổi lớp và một rủi ro lớn trong cách đánh giá pipeline end-to-end.
1. Những phần đã đạt — không cần sửa lại
Hạng mục	Đánh giá
Class Card có phiên bản, ontology và cách ly khách	Đạt về thiết kế
Tách localization, segmentation, OBB, classification	Đúng
GT3 v1.0 / v1.1 / v1.2, giữ lịch sử và hash	Đúng hướng
Qwen A11_vote2 làm baseline local, không chạy lại 13 cấu hình	Hợp lý
GPT P0/P1 chỉ đổi prompt, giữ preprocessing	Đúng thiết kế ablation
N2 dùng lại dự đoán đã có	Tiết kiệm chi phí
Không dùng mask SAM 3 làm Gold để chấm SAM 3	Đúng
C0 kNN / C1 logistic, không chọn K trên GT3	Hợp lý
M0 đo phút/ảnh hoàn tất, không lấy F1 làm cổng duy nhất	Đúng mục tiêu sản phẩm
RF-DETR chỉ train trên nhãn người duyệt	Đúng

Điểm tiến bộ lớn nhất là FID không còn đánh đồng model có F1 cao với công cụ giúp người gán nhãn nhanh hơn.
2. Bốn sửa đổi bắt buộc trước EXP-053
P0-01 — Không dùng GT3 v1.1 thiếu vết làm thước định vị chính duy nhất
FID §3.0 S4 cho phép Andy bổ sung vết bị sót vào v1.2, nhưng §3.0 S5 vẫn quyết định localization trên đúng 132 box của v1.1.

Điều này tạo nghịch lý: nếu AI phát hiện đúng một vết mà Andy mới bổ sung ở v1.2, prediction đó vẫn có thể bị tính là FP trên v1.1.

Sửa: Giữ v1.1 để tái lập lịch sử, nhưng thêm bảng localization trên toàn bộ v1.2 làm kết quả chính của EXP-053, sau khi xử lý ignore và non_defect. Báo riêng kết quả trên 132 box cũ và box mới. Không chọn cấu hình bằng các kết quả này rồi gọi đó là xác nhận độc lập.
P0-02 — Chưa có phép chấm bốn đầu ra end-to-end thực sự
FID §3.2 ô ④ gọi tên C0/C1 trên box Andy GT3, tức vùng đã đúng. Đây là thí nghiệm classification oracle box, không phải kết quả của pipeline:

AI box → SAM 3 → OBB → class_id.

Nếu AI bỏ sót vùng, tạo box sai hoặc cắt mất đặc trưng nhận dạng, điểm gọi tên trên box Andy không phản ánh lỗi đó.

Sửa: Báo hai chế độ:
- Oracle-box: box Andy → classifier, để chẩn đoán riêng khả năng gọi tên.
- Predicted-box: box AI → SAM 3 → OBB → classifier, để đo toàn pipeline.
Trong chế độ thứ hai, ghép prediction với Gold theo luật khóa trước, rồi báo TP đúng cả vị trí lẫn lớp, recall theo lớp và tỷ lệ annotation hoàn chỉnh đạt yêu cầu. Chấm mask/OBB riêng, không suy chúng đúng từ box đúng.
P0-03 — N3 fusion cần quy tắc gộp và giới hạn nháp cố định
FID §3.2 định nghĩa N3 = N1-P1 ∪ N2, nhưng chưa khóa cách xử lý hai box cùng một vết, box gần nhau và số nháp tối đa.

Nếu cộng thẳng, N3 có thể tăng recall bằng cách tạo nhiều nháp trùng, làm công người tăng. Nếu NMS quá mạnh, có thể gộp hai lỗi sát nhau.

Sửa: Ghi trong README EXP-053 trước khi chạy:
- Quy tắc matching/dedup và thứ tự ưu tiên nguồn.
- Cách giữ provenance của box.
- Ngân sách nháp/ảnh và xử lý ảnh có nhiều vết.
- Báo cả P/R/F1 và số nháp phải duyệt/ảnh.
Không điều chỉnh các tham số này sau khi xem điểm GT3.
P0-04 — Quyết định ô 5 đang có hai thời điểm nhưng chưa có hai trạng thái rõ ràng
FID §3.2 ô ⑤ ghi ngay STAGE1_WITH_DRAFTS hoặc STAGE1_FROM_SCRATCH, trong khi §4 nói M0 mới là phép xác nhận công người và còn có INCONCLUSIVE.

Điều này có thể khiến hệ thống ghi YES chính thức trước khi biết sửa nháp có tiết kiệm thời gian không.

Sửa: Tách:
Thời điểm	Trạng thái
Sau GT3	PILOT_WITH_DRAFTS / PILOT_MANUAL / TECH_INCONCLUSIVE
Sau M0	STAGE1_WITH_DRAFTS / STAGE1_FROM_SCRATCH / INCONCLUSIVE

Nếu pilot kỹ thuật không chọn được nguồn đáng tin, vẫn có thể chạy một lô M0 chẩn đoán với nguồn đã khóa, nhưng không được gọi là triển khai chính thức.
3. Ba lưu ý P1 nên sửa cùng lúc
P1-A — Prompt P0/P1: Nếu P1 thay cả mô tả lỗi và câu loại trừ bóng, kết quả chỉ đo tác động tổng hợp, không chứng minh riêng câu “shadows are NOT defects” có hiệu quả. Không cần thêm nhánh mới, chỉ sửa cách diễn giải.

P1-B — M0: Sáu task luân phiên D/M tốt hơn chia thành hai nửa liên tiếp, nhưng vẫn có thể chịu ảnh hưởng thứ tự và độ khó. Giữ 15 cặp ngẫu nhiên, ghi mapping cặp→task và ít nhất báo kết quả theo cặp, ngoài tổng phút/ảnh. Với 30 ảnh và một người, không nên diễn giải INCONCLUSIVE thành không có lợi ích.

P1-C — Anchors: Báo chung video với Gold là cần nhưng chưa đủ. Khi huấn luyện logistic hoặc tạo kNN, phải bảo đảm không dùng ảnh GT3, không dùng nhãn Gold và ghi chính xác các anchor IDs. Với lớp không có anchor như discoloration, trả unsupported_class/uncertain, không ép model chọn một lớp khác.
4. Kiểm lại số học và tính nhất quán
Tôi kiểm lại trực tiếp các con số trong FID:
- 54 + 40 + 18 + 3 + 4 + 1 = 120: đúng.
- 120 + 2 other = 122: đúng.
- 24 ảnh / 132 box của v1.1: nhất quán trong tài liệu.
- 15 cặp × 2 ảnh = 30 ảnh; 6 task × 5 ảnh = 30 ảnh: đúng.
- 2 nhánh GPT × 24 ảnh = 48 lượt xử lý ảnh: hợp lý; 0,6 USD là dự toán, không phải chi phí đã đo.
Vì vậy, không có lỗi cộng 120/122 như tôi đã nghi ngờ ở phần mở đầu. Điểm cần kiểm là tính đầy đủ của bảng ánh xạ và số box thực tế trong file JSON, không phải phép cộng.

Một vấn đề dữ liệu khác: FID ghi v1.0 = 122, v1.1 = 132, nhưng chỉ mô tả yêu cầu kiểm mọi box cũ còn trong bản mới. Chưa có bằng chứng trong tài liệu rằng 10 box tăng thêm đều là vết độc lập và không phải duplicate. Đây là một kiểm tra phải chạy khi S1 thực hiện.
5. Phê duyệt theo phần
Công việc	Quyết định
S1–S3: khóa thước, ontology, bảng quy đổi	GO
S4: CVAT D1/D2 và sổ thay đổi	GO
Class Card validator, alias, anchor provenance	GO
Viết stage0_e2e.py và unit tests	GO
Chạy EXP-053, công bố bảng đánh giá	GO sau 4 sửa P0
M0 pilot 30 ảnh	GO sau khi khóa nguồn và cách đo
Stage 2 RF-DETR	Chờ nhãn train được kiểm và kế hoạch đánh giá riêng
Tuyên bố pipeline đạt hiệu quả trên khách mới	CHƯA ĐỦ BẰNG CHỨNG

6. Quyết định cuối
FID-018 v0.6: CONDITIONAL APPROVAL.

Không cần mở thêm CONS hoặc thiết kế lại Stage 0. Chỉ cần phát hành v0.7 với bốn chỉnh sửa P0, sau đó triển khai EXP-053.

Điểm quan trọng nhất là đừng để một Stage 0 chạy đủ năm ô nhưng chỉ đánh giá từng thành phần trên điều kiện lý tưởng. Cần đo cả đường đi thật từ box AI đến annotation cuối cùng, rồi kiểm tra xem con người có hoàn thành công việc nhanh hơn hay không.

Đó mới là phép thử trực tiếp nhất đối với yêu cầu James đặt ra cho LineVue.

Phạm vi xác minh: Tôi đã kiểm tra toàn văn FID-018 v0.6 được tải lên và đối chiếu với số liệu bạn cung cấp. Tôi chưa chạy repository, mở các JSON Gold hay kiểm tra code và run records thực tế, nên đây là phê duyệt thiết kế có điều kiện, không phải xác nhận implementation đã đúng.