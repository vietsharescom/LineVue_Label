Cross-check kỹ LVL-FID-012 v0.3 (bản để code)
Đây là bản đã được chỉnh rất tốt sau CONS-026. Nhiều điểm yếu của v0.1 đã được xử lý đúng. Dưới đây là đánh giá theo góc nhìn sẵn sàng viết code + unit test.

1. Điểm mạnh vượt trội (đã sẵn sàng code)

Tách tầng rõ ràng: FID chỉ khóa nguyên tắc / định nghĩa / quy tắc chọn / cổng. Tham số cụ thể (cỡ box, λ, seed…) chuyển sang README + config.yaml của từng EXP → đúng AIMS và tránh FID phình to.
Định nghĩa chỉ số (§3.4) rất chặt:
image_score = trung bình 1% token cao nhất trong mask cáp, gộp max khi chồng ô.
Pointing hit top-1 theo nhóm được định nghĩa rõ (hợp vùng khoanh, xử lý not_visible / uncertain).
warnings tách khỏi “độ tin cậy”.
Có ước nhiễu nhãn từ not_visible.

Sửa thiên lệch quan trọng: Ngưỡng vùng lấy từ 10% good train_fit để riêng (không lấy từ train_dev như EXP-024) → đúng.
P0 đầy đủ và trung thực: Bỏ cổng cứng tùy ý, thêm baseline “chỉ lượt”, audit tách cáp (P0s), tập đối chứng hold (P0c tuỳ chọn).
P1 quy tắc chọn đa mục tiêu + luật “không phân được → giữ A” → rất thực tế với 20 nhóm.
P2 tách P2a (chất lượng SAM với hạt tốt) và P2b (đầu-cuối) → đúng phương pháp.
Đầu ra trường cố định (§3.3) + fallback_obb + not_grounded → rất tốt cho Stage 1 sau này.
Test đơn vị liệt kê đầy đủ và khả thi (không GPU).


2. Các điểm cần chỉnh / làm rõ trước khi code (quan trọng)
2.1. Định nghĩa chỉ số còn chỗ dễ code sai






























Vấn đềMức độKhuyến nghị sửaimage_score khi không có token nào trong mask cápTrung bìnhThêm luật rõ: nếu số token trong mask cáp < 3 → image_score = 0 hoặc nan + warning s0_failed / empty_cable_mask.Pointing hit khi ảnh có nhiều vùng khoanh chồng nhauThấpĐã nói “hợp mọi vùng” → OK, nhưng unit test phải cover trường hợp chồng.Gộp bản đồ khi nhiều ô (C1/C2)Trung bìnhPhải chiếu mọi token về toạ độ gốc trước, rồi mới lấy max theo pixel. Unit test khứ hồi + chồng là bắt buộc.proposal_point ngoài mask cápTrung bìnhNên thêm warning hoặc loại điểm nằm ngoài mask cáp (sau khi nới nhẹ).
2.2. P1 — Ablation

Thứ tự biến thể A → B1 → B1-sát → C1 → C2 là logic.
Luật “KTC chênh pointing chứa 0 → giữ A” rất tốt, nhưng cần ghi rõ trong code: luôn tính KTC bootstrap ghép cặp theo nhóm (seed cố định).
Cần lưu sha256 của bộ nhớ kNN và danh sách ảnh good được sample (kể cả 10% để riêng làm ngưỡng).

2.3. P2 — SAM 3

Biến thể K (chọn mask theo điểm kNN trung bình − λ × diện tích) là hợp lý.
Cần quy định rõ trong README EXP-025:
Cách lấy trục cáp (PCA trên mask cáp cục bộ quanh point).
Số mask ứng viên SAM 3 trả về.
Tie-break khi điểm bằng nhau.

warnings thresholds (50% / 1 mảnh / 10%) giữ được, nhưng bắt buộc log giá trị thô (diện tích tương đối, số mảnh, % ngoài cáp) để sau này có thể chỉnh ngưỡng dựa trên dữ liệu thật.

2.4. P0b / P0c

Cách chọn ảnh (mọi nhóm × 2–3 + 10 good, seed cố định, không theo điểm model) đúng.
Schema nhãn CVAT cần được khóa trong README EXP (polygon/box + point + uncertain/not_visible).
15% gán lại là mức tối thiểu chấp nhận được.

2.5. Prompt

PR-N4 đã được viết lại trung tính hơn → tốt.
Vẫn cần Andy duyệt chính thức chữ PR-N4 trước khi lock.


3. Rủi ro còn tồn tại (đã được nhận diện đúng)

20 nhóm ở train_dev → khả năng cao P1 rơi vào “chưa kết luận”. Luật giữ A đã có → OK.
Tập chẩn đoán do người không chuyên → chỉ đo “vùng đáng nghi”, không phải lỗi thật. FID đã nói rõ.
Encoder Qwen có thể yếu → đã chuyển đối chứng sang FID-013, đúng phạm vi.


4. Checklist sẵn sàng code (pass/fail)


















































Hạng mụcTrạng tháiGhi chúĐịnh nghĩa chỉ số đủ để viết unit testPassGần như đầy đủTrường đầu ra cố địnhPassRất tốtQuy tắc chọn P1PassCó luật không phân đượcTách tham số sang EXPPassĐúng nguyên tắcXử lý edge-case (mask cáp rỗng, point ngoài cáp, ô chồng)Cần bổ sung nhẹThêm 2–3 dòng vào §3.4Licence + GPU loggingPassĐã có bảngQuan hệ với FID-011 / FID-013PassRõ ràngTest liệt kêPassĐầy đủ

5. Kết luận cuối cùng
LVL-FID-012 v0.3 đủ chất lượng để đưa vào code.
Đây là bản FID Stage 0 tốt nhất từ trước đến nay:

Trung thực với hạn chế dữ liệu (20 nhóm, nhãn khách nhiễu).
Định nghĩa chỉ số chặt.
Tách đúng tầng (FID vs EXP).
Có luật xử lý khi không đủ bằng chứng thống kê.

Chỉ cần chỉnh rất nhỏ trước khi bắt đầu viết stage0.py:

Bổ sung luật image_score khi mask cáp quá ít token.
Làm rõ việc loại / cảnh báo proposal_point nằm ngoài mask cáp.
Andy chốt 5 câu hỏi mục 6 (đặc biệt PR-N4 và P0c).

Sau khi chỉnh 1–2 điểm trên + Andy trả lời câu hỏi, có thể coi là READY FOR IMPLEMENTATION.
Bạn muốn tôi soạn luôn đoạn diff nhỏ đề xuất sửa §3.3 / §3.4 (vài dòng) để đưa vào v0.4 không?