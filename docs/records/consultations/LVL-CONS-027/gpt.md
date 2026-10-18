cross-check FID-012 v0.3 theo góc “đủ rõ và an toàn để bắt đầu code chưa?”. Lưu ý: hiện tôi chỉ có nội dung FID bạn dán, chưa có mã nguồn stage0.py, vlm_run.py, sam3_run.py, các README/config EXP hay FID-011/DS-002 để đối chiếu trực tiếp. Vì vậy, dưới đây là review đặc tả–logic–rủi ro triển khai, không phải xác nhận code hiện tại đã đúng.
Kết luận sơ bộ: v0.3 tiến bộ đáng kể, nhất là tách Detect/Localize/Mask/Name, quy định chỉ số và không gọi tên gợi ý là nhãn thật. Nhưng tôi chưa khuyên giao code toàn bộ pipeline theo FID này. Có một số điểm có thể code được ngay, một số cần chốt hợp đồng dữ liệu, và vài chỗ định nghĩa chỉ số/validation có thể tạo ra kết quả sai hoặc đánh giá quá lạc quan.
1. Các điểm chặn trước khi code pipeline end-to-end
BLOCKER 1 — Hợp đồng tọa độ chưa đủ chặt
FID nói có crop, chia ô, xoay 90°, chiếu tọa độ về ảnh gốc, nhưng chưa định nghĩa một hệ tọa độ thống nhất cho tất cả trường:
- bbox_2d Qwen trả về là pixel hay normalized? Theo thứ tự [x1,y1,x2,y2] nào, gốc tọa độ ở đâu?
- proposal_point, prompt_points, prompt_box, region_obb, mask_obb đều dùng tọa độ ảnh gốc hay có trường nào theo crop/tile?
- Crop/tile có padding không? Khi crop sát, tọa độ có bị lệch do resize hay mask nới?
- Xoay 90° theo chiều nào, quanh tâm nào, kích thước sau xoay là gì?
- Mask SAM được đưa về ảnh gốc bằng nearest-neighbor hay phép nội suy khác?
Rủi ro: pipeline có thể chạy và xuất hình trông hợp lý nhưng điểm/box/mask bị lệch vài pixel hoặc lệch cả tile; test “khứ hồi” cần bắt được chính xác điều đó.
Đề nghị thêm vào FID hoặc hợp đồng kỹ thuật: mọi tọa độ đầu ra là pixel ảnh gốc, quy ước xyxy/xy, biên inclusive hay exclusive, thứ tự trục, transform lưu tường minh, mask raster có cùng H×W với ảnh gốc. Với OBB, định nghĩa góc, thứ tự đỉnh và cách xử lý vùng rỗng/đường mảnh.
BLOCKER 2 — Chưa định nghĩa đủ cách tạo vùng từ anomaly_map
FID đã định nghĩa image_score, nhưng P1/P2 cần vùng để lấy proposal_point, region_obb và điểm đưa SAM. Hiện “gom vùng EXP-024” và “ngưỡng vùng lấy từ 10% good train_fit để riêng” chưa phải một thuật toán tái lập đầy đủ.
Cần khóa tối thiểu:
1. Cách lấy ngưỡng từ 10% ảnh good: quantile nào, trên score pixel hay score token, gộp ảnh/lượt ra sao?
2. Ngưỡng dùng chung toàn dự án hay theo lượt/domain? Nếu theo lượt, xử lý lượt ít ảnh hoặc lượt chỉ có một nhãn thế nào?
3. Cách chuyển token score sang bản đồ pixel; smoothing có/không, kernel và thứ tự thao tác.
4. Quy tắc nối thành phần liên thông, diện tích tối thiểu, lỗ, tách/ghép vùng.
5. Tối đa bao nhiêu vùng và cách xếp hạng; khi vùng có điểm bằng nhau thì tie-break ra sao.
6. proposal_point là pixel có score cực đại, centroid, hay điểm tối ưu khác? Nếu cực đại nằm ngoài cáp hoặc ở biên tile thì xử lý thế nào?
Đặc biệt: ngưỡng được ước lượng từ 10% good train_fit cần được đóng băng và lưu thành artifact, cùng seed/hash; không được “tính lại” theo từng ablation nếu như vậy mỗi biến thể được hiệu chỉnh trên một tập khác.
BLOCKER 3 — “Một lần mở hold” chưa được bảo đảm bởi lịch sử
FID tự nêu hold v4 chưa được kiểm tra xem có từng xuất hiện trong hình báo cáo cũ hay không. Đây không chỉ là việc kiểm SHA-256 trong figs/: ảnh có thể đã được xem qua bản crop, ảnh resize, hoặc báo cáo khác; ngoài ra, các EXP cũ có thể đã dùng nhãn/đặc trưng của cùng nhóm.
Nên thêm một hold contamination audit trước khi gọi hold là kiểm độc lập:
- Đối chiếu ảnh và nhóm với các EXP, report, cache, visualization đã mở/xem.
- Ghi rõ từng nhóm: unseen, seen_image, seen_group, used_for_decision, unknown.
- Nếu từng dùng để chọn prompt, preprocessing, ngưỡng hoặc biến thể, nhóm đó không còn là holdout độc lập cho quyết định ấy.
- Nếu contamination không thể loại trừ, báo hold là evaluation set đã tiếp xúc, không quảng bá như blind test.
“Chạy chấm một lần” là quy trình hữu ích, nhưng không làm dữ liệu trở nên độc lập nếu nó đã được xem hoặc dùng để ra quyết định từ trước.
BLOCKER 4 — Chọn P1 bằng cùng train_dev có winner’s curse
P1 thử A, B1, B1-sát, C1, C2 trên cùng train_dev, rồi chọn biến thể có pointing hit cao nhất trong các biến thể qua hai biên AUROC/FP. Luật “nếu KTC chứa 0 cho mọi biến thể thì giữ A” là thận trọng, nhưng không loại bỏ hoàn toàn độ lạc quan do thử nhiều cấu hình.
FID nên ghi rõ:
- P1 là chọn cấu hình trên dev, kết quả pointing/AUROC của cấu hình thắng là kết quả chọn lựa, không phải ước lượng độc lập.
- Báo mọi biến thể, số cấu hình đã thử và khoảng tin cậy ghép cặp theo nhóm; không chỉ báo biến thể thắng.
- Không thử thêm biến thể trên train_dev sau khi thấy kết quả, trừ khi mở một EXP mới và đánh dấu dev đã được dùng tiếp.
- hold chỉ đánh giá cấu hình đã khóa; không dùng kết quả hold để chọn lại preprocessing, ngưỡng, hay prompt.
Biên FP(A)+0,05 và AUROC(A)-0,03 có thể là tiêu chí vận hành do dự án chọn, nhưng cần định nghĩa FP và đơn vị tính nhất quán (ảnh, nhóm, hay lượt) trước khi code.

2. Các lỗi/điểm mơ hồ trong định nghĩa chỉ số
2.1 image_score: top 1% token, tối thiểu 3 token
Định nghĩa này có thể dùng được, nhưng cần test các trường hợp:
- Mask cáp rất nhỏ hoặc ảnh có ít token trong mask: “tối thiểu 3 token” có thể khiến tỷ lệ thực tế lớn hơn 1%.
- Nhiều tile chồng nhau: gộp score bằng max ở pixel có thể làm pixel được phủ nhiều lần có lợi thế bất thường nếu độ phủ không đồng đều.
- Token được chiếu về pixel: nhiều pixel có thể cùng nhận một token score; khi đó “mỗi token gốc tính một lần” cần nói rõ là tính trước hay sau chiếu.
- Ảnh không tìm thấy cáp, mask cáp rỗng hoặc PR-S0 thất bại: image_score là NaN, điểm mặc định, hay trạng thái riêng? Không nên gán 0, vì 0 có thể được hiểu là “bình thường”.
Nên có trạng thái rõ: cable_not_found, cable_mask_invalid, scoring_failed, scored.
2.2 Pointing hit: cách xử lý chưa đủ để bảo đảm chỉ số có ý nghĩa
Điểm top-1 trúng hợp tất cả vùng Andy khoanh là định nghĩa dễ hiểu, nhưng có vài nguy cơ:
- Nếu Andy khoanh vùng rộng hoặc nhiều vùng, hit dễ hơn; cần lưu diện tích vùng/ảnh và báo kết quả theo loại annotation.
- Nếu annotation là box, point trúng box không đồng nghĩa trúng defect pixel; phải báo riêng polygon vs box.
- “Ảnh không có vùng vượt ngưỡng → miss” cần định nghĩa vùng vượt ngưỡng là từ score map đã threshold theo quy tắc nào (BLOCKER 2).
- Ảnh not_visible bị loại mẫu số có thể làm chỉ số cao lên. Báo cả hit trên các ảnh còn lại và tỷ lệ not_visible, không gộp thành một điểm số duy nhất.
- uncertain vẫn tính hit: hợp lý nếu mục tiêu là “điểm trỏ vào vùng nghi ngờ”, nhưng cần báo riêng, như FID đã nói.
- Vì 2–3 ảnh mỗi nhóm, nhóm có nhiều ảnh dễ có nhiều quan sát hơn; FID đã chọn trung bình theo nhóm, nhưng cần unit test chứng minh đúng thứ tự: tính hit ảnh → trung bình trong nhóm → trung bình các nhóm.
2.3 FP vị trí trên good chưa có định nghĩa đủ cụ thể
“Tỉ lệ ảnh good có ≥1 vùng vượt ngưỡng” cần xác định:
- Một vùng vượt ngưỡng theo score peak, mean, diện tích, hay điều kiện nào?
- Có loại vùng ngoài cáp không?
- Có áp dụng too_large/disconnected/outside_cable để loại vùng hay chỉ cảnh báo?
- Nếu ảnh good có s0_failed, ảnh có nằm trong mẫu số không? Cần báo riêng, không âm thầm loại.
Và đây là FP theo nhãn khách good, không nhất thiết là FP nghiệp vụ: FID có nêu sự khác biệt này, nên tên báo cáo cần giữ nguyên sắc thái đó.

3. P0: có vài vấn đề về thiết kế audit
P0a — baseline “chỉ lượt”
Điểm baseline là tỷ lệ anomaly của từng lượt trong train_fit, rồi đánh giá trên train_dev. Cần xác nhận:
- Mỗi ảnh train_dev có ánh xạ được tới đúng lượt và lượt ấy có mặt trong train_fit không?
- Nếu một lượt không có ảnh ở train_fit, score baseline là gì?
- Nếu tỷ lệ anomaly của lượt là 0 hoặc 1, AUROC trong lượt không tính được; báo undefined/không đủ hai lớp, không bỏ qua mà không nêu.
- Bootstrap theo nhóm phải giữ cấu trúc ảnh thuộc nhóm; nếu một nhóm có nhiều ảnh, không bootstrap từng ảnh độc lập.
Baseline “chỉ lượt” tốt để phát hiện confound, nhưng nếu train/dev có cùng lượt thì nó đo khả năng tận dụng tương quan lượt–nhãn, không chứng minh mô hình nhận ra defect.
P0s — “ngẫu nhiên phân tầng” nhưng đồng thời “gồm ca khó đã biết”
Hai yêu cầu này có thể mâu thuẫn. Nếu cố tình đưa ca khó vào, P0s không còn là mẫu ngẫu nhiên thuần túy; nếu chỉ lấy ngẫu nhiên, chưa chắc các ca khó đã có mặt.
Nên tách thành hai phần:
- P0s-random: mẫu ngẫu nhiên phân tầng theo lượt, dùng ước lượng tỷ lệ lỗi tách cáp.
- P0s-challenge: tập ca khó đã biết, báo riêng, không gộp tỷ lệ với mẫu ngẫu nhiên.
Cần thêm quy tắc chọn 40 ảnh, seed, và tiêu chí “đạt” định lượng cho “phủ hết bề rộng cáp”, “nền lọt rõ”, “nhận nhầm thanh kẹp/ống”. Nếu chỉ ghi nhận xét bằng mắt, khó dùng làm cổng sửa PR-S0.
P0b/P0c — annotation người không chuyên
FID đã ghi đúng rằng đây là vùng Andy thấy đáng nghi, không phải ground truth lỗi. Nên giữ nguyên trong tên dataset và báo cáo: diagnostic localization annotations, không gọi là defect ground truth.
Với P0c hold, nên chọn ngẫu nhiên theo nhóm và chốt trước khi chạy P1; tránh lựa chọn ảnh sau khi đã xem anomaly map. Nếu P0c được khoanh cùng lúc, xen ngẫu nhiên với P0b là cách giảm kỳ vọng người gán, nhưng không thay thế blind annotation.

4. P2 SAM 3: tách oracle-mask và end-to-end là đúng, nhưng metric còn thiếu
P2a — SAM 3 với prompt chuyên gia
Đây là đánh giá prompt-conditioned mask quality, không phải chất lượng hệ thống tự tìm lỗi. Cần ghi rõ point/box chuyên gia là “oracle prompt” và báo riêng từng loại prompt.
“Point gold dịch vài pixel” cần khóa:
- Dịch theo phân phối nào, bao nhiêu lần mỗi lỗi, seed nào?
- Point dịch có thể rơi ra ngoài defect/đối tượng không? Nếu có, đó là stress test riêng, không gộp với perturbation nhỏ.
- Box gold là box defect hay box vùng quan sát? Nếu annotation Hydro là partial mask, cách tính IoU/Dice/clDice trên vùng không được gán phải xác định.
P2b — LineVue: vùng Andy khoanh được mask phủ ≥50%
Điều kiện “mask phủ ít nhất 50% vùng khoanh” gần với coverage/recall. Một mask khổng lồ phủ gần hết cáp có thể qua điều kiện này mà không có biên tốt. Cần thêm ít nhất một thước đo phạt mask quá lớn:
- precision/IoU đối với vùng Andy khoanh (với lưu ý vùng ấy là diagnostic annotation);
- hoặc tỷ lệ diện tích mask / diện tích vùng khoanh và mask / diện tích cáp;
- báo coverage và độ phình mask cùng nhau, không chỉ pass/fail 50%.
Các cảnh báo mask (too_large, disconnected, outside_cable) là heuristic hợp lý để báo người duyệt, nhưng không phải phép đo chất lượng đầy đủ. So cảnh báo với IoU