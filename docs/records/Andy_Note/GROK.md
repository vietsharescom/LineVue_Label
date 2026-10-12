Phản biện chuyên nghiệp LVL-FID-009 v0.4 theo LVL-CONS-018
Tôi đã đọc kỹ toàn bộ ngữ cảnh §1 (A–F), các ràng buộc đã chốt ở C, và tóm tắt thiết kế ở D. Dưới đây là trả lời đúng khuôn bắt buộc.

Q1 — Hai bước A (chia đơn vị khi chưa có nhãn) → B (phân tầng khi có gold) có đúng hướng không?
Quan điểm: Đúng hướng và là một trong những cách hợp lý nhất cho tình huống cold-start + nhãn đến dần.
Lý do:

Khi nhận ảnh chưa biết lớp nào tồn tại, không thể stratify theo lớp. Việc gán tất định đơn vị vào bể TRAIN (~70%) hoặc ĐÁNH GIÁ (~30%) bằng hash ngay từ đầu là cần thiết để đảm bảo tính bất biến và không bị “nhìn thấy” sau này. Chỉ khi người gán gold cho từng lớp mới phân tầng ½ VAL / ½ TEST bên trong bể ĐÁNH GIÁ là hợp lý. Cách này tránh được lỗi kinh điển “chia theo lớp ngay lúc nhận ảnh” (đã bị loại ở CONS-016/017).
Nguồn: Thực tiễn group-based split trong industrial inspection và video (Ultralytics best practices, group-aware splits trong metricgate, groupKFold). Không có chuẩn mực duy nhất cho “labels arrive incrementally”, nhưng active learning / continual learning literature đều nhấn mạnh phải giữ unit independence trước khi có nhãn.
Độ tin cậy: Cao.

Q2 — Bể ĐÁNH GIÁ 30% và chuyển đơn vị lớp hiếm trước lượt train đầu
(a) Chuyển TRAIN → ĐÁNH GIÁ cho lớp hiếm trước train đầu có rò không khi người đã xem/sửa nháp Stage 1?
Quan điểm: Có rủi ro rò về mặt con người (human leakage), dù về mặt model zero-shot thì chưa học.
Lý do: Người gán gold và người sửa nháp Stage 1 là cùng một người (Phase 1). Nếu người đó đã nhìn thấy và sửa nháp các ảnh thuộc đơn vị sắp chuyển sang gold, thì gold không còn hoàn toàn “unseen” đối với quyết định của con người. Đây là rò mềm, không phải data leakage cổ điển, nhưng vẫn làm yếu đi tính khách quan của “Good enough?”.
Nguồn: Nguyên tắc “validation set phải độc lập với mọi quyết định trước đó” (kể cả quyết định của người).
Độ tin cậy: Cao.
(b) Có nên dùng VLM chủ động tìm ứng viên lớp hiếm trong bể ĐÁNH GIÁ không?
Quan điểm: Không nên.
Lý do: Việc dùng VLM để “săn” lớp hiếm sẽ làm gold thiên lệch về phía những mẫu mà VLM hiện tại dễ phát hiện, đúng cái mà sau này ta muốn đo. Gold sẽ không còn đại diện cho phân bố thật.
Độ tin cậy: Cao.

Q3 — Gold dùng lặp lại nhiều lần (“Kept if better on the gold set”)
Quan điểm: Rủi ro adaptive overfitting là có thật và đáng kể khi gold chỉ vài chục đơn vị/lớp. TEST mở một lần giúp phát hiện nhưng không đủ để loại bỏ hoàn toàn.
Lý do: Mỗi lần so sánh “model mới có tốt hơn không?” trên cùng một gold nhỏ đều là một lần adapt. Đây chính là adaptive overfitting (khác với selection overfitting). Với gold nhỏ, phương sai cao → dễ chọn model may mắn trên gold nhưng kém trên phân bố thật. TEST holdout mở một lần chỉ phát hiện được sự suy giảm tổng thể, không phát hiện được việc ta đã “leo leaderboard” trên gold qua nhiều vòng retrain.
Nguồn: Tài liệu về adaptive overfitting trong HPO và repeated validation (Dwork et al. adaptive data analysis; các nghiên cứu meta-overfitting trong Bayesian optimization).
Độ tin cậy: Cao.
Cách làm mới gold: Chỉ nên làm mới khi có đủ đơn vị mới từ miền mới hoặc sau một khoảng thời gian dài + thay đổi phân bố rõ. Khi làm mới phải giữ phiên bản gold cũ để so sánh lịch sử model (điểm cũ gắn với gold_vN).

Q4 — TEST miền-mới
Quan điểm: Khi chỉ có 2–3 miền thì giữ hẳn một miền làm TEST là đánh đổi nặng, thường làm TRAIN thiếu dữ liệu quá mức.
Lý do: Với ít miền, việc giữ nguyên một miền làm TEST miền-mới sẽ làm giảm nghiêm trọng số đơn vị train, đặc biệt với lớp hiếm. Luật định trước hợp lý hơn là: ưu tiên giữ miền “khác biệt nhất” (nếu có metadata), hoặc quay về group k-fold / leave-one-domain-out trên TRAIN+VAL nếu chỉ có 1–2 miền.
Độ tin cậy: Cao (thực tiễn industrial multi-site).

Q5 — Hydro mô phỏng (bent strand 11/2/2)
Quan điểm: ≥ 2 VAL và ≥ 2 TEST gần như không có ý nghĩa thống kê. Nên cân nhắc group k-fold trên TRAIN+VAL cho lớp hiếm.
Lý do: Với n=2, khoảng tin cậy cực rộng, không thể kết luận gì đáng tin. Group k-fold (hoặc repeated group holdout) trên phần không phải TEST là cách phổ biến và trung thực hơn khi lớp cực hiếm.
Độ tin cậy: Cao.

Q6 — Vùng đệm độ giống (DINOv2 cosine ≥ 0,99, chỉ trực tiếp)
Quan điểm: Hợp lý ở mức nguyên tắc, nhưng ngưỡng 0,99 mang tính võ đoán và khó chọn trên dữ liệu khách mới mà không nhìn kết quả model.
Lý do: Near-duplicate removal là cần thiết với dữ liệu video/frame. Chỉ xét trực tiếp (không bắc cầu) là đúng để tránh over-pruning. Tuy nhiên chọn ngưỡng cố định trước khi có dữ liệu khách là rủi ro. Nên để ngưỡng khai báo được và kiểm tra phân bố cosine trên dữ liệu khách trước khi khóa.
Độ tin cậy: Vừa.

Chỗ thiết kế này có thể đang sai (bắt buộc)

Chuyển đơn vị lớp hiếm từ TRAIN → ĐÁNH GIÁ trước lượt train đầu (mục D)
Đây là điểm yếu nhất. Dù model zero-shot chưa học, nhưng con người (người gán gold = người sửa Stage 1) đã tiếp xúc → vi phạm tinh thần “gold chưa từng thấy” ở mức quyết định của người. Nên hạn chế tối đa hoặc chỉ cho phép chuyển những đơn vị chưa bao giờ được đưa vào vòng Stage 1.
Tỷ lệ ½ VAL / ½ TEST cố định bên trong bể ĐÁNH GIÁ
Với lớp cực hiếm (2–4 đơn vị) sẽ tạo ra VAL/TEST quá nhỏ đến mức vô nghĩa thống kê (đúng case bent strand). Thiết kế nên có nhánh đặc biệt: nếu số đơn vị trong bể ĐÁNH GIÁ < ngưỡng → chuyển sang chế độ “mô tả + group k-fold” thay vì cố tách VAL/TEST.
Thiếu cơ chế chống adaptive overfitting rõ ràng khi gold được dùng lặp lại nhiều vòng Stage 2
FID-009 hiện chỉ nói “TEST mở một lần”, nhưng chưa có quy tắc cứng về việc khi nào được phép so trên gold, bao nhiêu lần, và khi nào phải làm mới gold phiên bản mới.
Vùng đệm độ giống dùng ngưỡng lấy từ dự án trước
Nguy cơ không phù hợp với phân bố của khách mới. Nên bắt buộc kiểm tra lại phân bố trên dữ liệu khách trước khi áp dụng.


Tóm tắt khuyến nghị ưu tiên cao nhất:

Giữ nguyên tinh thần hai bước A→B (đúng hướng).
Siết mạnh quy tắc chuyển đơn vị lớp hiếm (giảm human leakage).
Thêm nhánh xử lý lớp cực hiếm (group k-fold thay vì tách VAL/TEST nhỏ).
Bổ sung quy tắc chống adaptive overfitting khi dùng lại gold nhiều lần