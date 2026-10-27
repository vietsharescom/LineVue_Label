Tư vấn LineVue — phản biện Q1–Q9 sau RPT-034
Kết luận chính: CONDITIONAL GO cho pilot nội bộ; HOLD deploy khách hàng. Tôi đồng ý ưu tiên đo hiệu quả người sửa nháp trước khi train thêm, nhưng không đồng ý đổi toàn bộ ontology theo mức độ ngay, không khuyến nghị dùng K thích nghi mặc định khi chưa đo, và không coi 626 test xanh là bằng chứng chất lượng nháp.

Tôi dựa trên RPT-033 v0.6, EXP-052 v1.2, RPT-034 v0.1 và phiếu tư vấn Q1–Q9. Những số V0 dưới đây là kết quả được báo cáo trong tài liệu, chưa phải số tôi tự chạy lại trên repository. EXP-056 Word v0.7 chưa có bản đầy đủ để kiểm toán độc lập.
Q1 — Chuỗi việc tối ưu tới pilot và deploy
P0 | Quan điểm: Giữ D3 → pilot nội bộ → D4 → D5 → D7, nhưng thêm hai cổng ngắn trước D3: kiểm tính toàn vẹn D9 và đóng băng ontology dùng trong pilot. Không cần giải quyết toàn bộ ontology ngành trước D3.

Lý do: D3 chỉ có sáu ảnh, chủ yếu trả lời pipeline có sửa được không. Việc đổi nhãn lớn lúc này có thể làm chậm câu hỏi cấp bách hơn: liệu nháp có giảm công người hay không.
Thứ tự	Việc	Tiêu chí dừng
1	Commit D9 tại local, kiểm manifest và nguồn model	Provenance đủ, rollback chạy được, test lỗi CVAT xanh
2	Đóng băng ontology v1.5 cho phép thử, lập danh sách nhãn đang tranh cãi	Không còn nhãn bị đổi âm thầm giữa các phép đo
3	Sửa và duyệt EXP-057; chạy D3	Round-trip đúng, sửa được, không mất annotation
4	Mở pilot nội bộ giới hạn, người rà 100% ảnh	Có checklist rà toàn ảnh, log lỗi và khả năng quay về manual
5	Chạy E3 và D4, đồng thời chẩn đoán ranking offline	Có dữ liệu FP thật và thời gian D/M theo cặp
6	Khắc phục S0, chuẩn bị counter và due checklist cho D5	Lô hợp lệ, đủ ảnh, script chấm được kiểm thử
7	D5 theo FID-019 đã duyệt, sau đó D7 một lần	Có quyết định model hợp lệ và nghiệm thu bàn giao

Bỏ/hoãn: đổi backbone, train classifier naming mới, full ontology migration và ensemble chính thức. Giữ D8 theo yêu cầu slide 3, nhưng không để D8 chặn pilot nếu nó không nằm trên đường vận hành của D3.

Chi phí V3: kiểm D9/ontology khoảng 1–3 giờ công kỹ thuật; D3 khoảng 1–2 giờ Andy, có thể lâu hơn vì CA-067. Độ tin cậy: cao về thứ tự, vừa về chi phí.
Q2 — Ranking: làm gì rẻ nhất mà không retrain?
P0 | Quan điểm: Thử reranking offline trên predictions đã lưu, giữ K=10 là đối chứng chính. Không đổi sang K thích nghi làm mặc định ngay.

Thứ tự thử hợp lý: kiểm score calibration theo tile và lớp; giảm trùng lặp giữa các proposal; thử quota đa dạng theo vùng; sau đó mới thử tín hiệu ảnh mẫu hoặc contrast. Không giả định điểm ảnh mẫu là xác suất “có defect” — EXP-052 chỉ chứng minh classifier gọi tên chưa tốt, không chứng minh nó phân biệt defect với background.

Có một điểm số liệu cần sửa trước khi triển khai: RPT-033 ghi 54 vết trong top-10, 26 hạng 11–20, 70 hạng trên 20 và 20 không có proposal, tổng 170 thay vì 172. Các con số cũng cần tách IoU-matched recall khỏi touch recall. Không nên kết luận “85% đã thấy, chỉ 52% lọt top-10” nếu hai tỷ lệ dùng luật ghép khác nhau.

Phép thử: cùng một tập ảnh, cùng matching 1:1, đo R-touch, R-IoU0.3, P, FP/ảnh, diện tích box/vết và số box người phải xử lý; so K=3, 5, 10 và K thích nghi. Dùng đánh giá ngoài-phần theo video cho việc chọn chính thức; VALID đã được dùng nhiều lần nên chỉ thích hợp chẩn đoán.

Tiêu chí dừng đề xuất V3: không cải thiện recall IoU0.3 hoặc công sửa dự kiến tại FP budget tương đương thì dừng; không tiếp tục dò nhiều cấu hình trên VALID. Chi phí: CPU vài giờ kỹ thuật, GPU có thể bằng 0 nếu đủ predictions. Độ tin cậy: cao về phương pháp, thấp về mức tăng.
Q3 — Có đổi ontology theo mức độ ngay không?
P0 | Quan điểm: KHÔNG đổi toàn bộ trước D3/D4. Làm một ontology audit nhỏ trước khi vẽ thêm nhiều ảnh cho D5.

Lý do: các nhóm A/B/C/D/E là phân loại theo cơ chế hoặc mức độ ảnh hưởng, còn crushed, mold, deposit, long_scratch là nhãn theo hình thái. Hai hệ không nhất thiết ánh xạ 1:1. Ảnh camera đơn thuần cũng không luôn đủ để kết luận quá nhiệt, ăn mòn hay mức độ nguy hiểm.

Đặc biệt, “không có nguồn nào coi mold là hư hại” không chứng minh các vùng đang gán mold là vô hại. Chúng có thể là ăn mòn bị đặt tên sai, hoặc chất bám che khuất bề mặt.

Việc cụ thể: rà mù khoảng 20 vùng mold, 20 deposit, thêm một số discoloration; ghi visual_appearance, suspected_mechanism, severity_if_known, uncertain. Tách nhãn quan sát được khỏi chẩn đoán cơ chế. Chỉ chuyển nhãn tự động khi mapping thực sự 1:1; trường hợp nhập nhằng phải để needs_review, không quy đổi cưỡng bức.

Giữ I-gold v1.5 bất biến. Nếu sau này có ontology v2, tạo bản ánh xạ và thước riêng, không sửa GT gốc hoặc thay gate đã APPROVED.

Tiêu chí dừng: nếu tỷ lệ nhãn không thể quy đổi chắc chắn đáng kể, tạm giữ v1.5 và yêu cầu chuyên gia xác nhận trước migration. Chi phí V3: 1–3 giờ Andy, cộng thời gian phản hồi chuyên gia. Độ tin cậy: cao.
Q4 — Naming: bỏ hay tiếp tục đầu tư?
P1 | Quan điểm: Tạm dừng R&D naming. Trong CVAT, dùng danh sách lớp đầy đủ dễ chọn, có thể sắp theo tần suất, nhưng không tự gán lớp phổ biến thành kết luận.

EXP-052 cho thấy top-1 ảnh mẫu 0,427, bằng RF-DETR; top-3 0,83 thấp hơn danh sách ba lớp phổ biến 0,97. Điều này không chứng minh danh sách cố định luôn tốt hơn trên video mới, nhưng đủ để nói chưa có bằng chứng đầu tư thêm vào DINOv2/logistic sẽ tiết kiệm công.

Giữ score/top-3 ảnh mẫu trong metadata để nghiên cứu, không bắt người dùng phải tin nó. Nếu hiển thị tên mặc định, cần needs_review rõ ràng và không cho hoàn tất khi chưa xác nhận.

Khi nào mở lại: sau D4 nếu thời gian chọn lớp là phần đáng kể của tổng thời gian, hoặc lỗi tên gây nhiều rework. Khi đó đo top-1 macro, accuracy theo lớp, thời gian chọn tên và tỷ lệ người chấp nhận sai — không dùng top-3 micro đơn độc.

Tiêu chí dừng V3: classifier không giảm thời gian chọn tên hoặc không vượt baseline cố định trên video độc lập thì giữ UI đơn giản. Chi phí hiện tại: gần 0; nghiên cứu lại có thể tốn nhiều giờ nhãn và GPU. Độ tin cậy: cao.
Q5 — Chọn dữ liệu D5 và khi nào retrain?
P0 | Quan điểm: Giữ lô đầu ngẫu nhiên phân tầng theo video, không chuyển toàn bộ 50 ảnh sang chọn chủ đích. Từ vòng 2 mới sử dụng targeted selection theo giới hạn đã duyệt trong FID-019.

Lý do: chọn toàn ảnh khó hoặc lớp A/B/C sẽ tăng số nhãn hữu ích nhưng làm mất khả năng quan sát lỗi thông thường của pipeline. Đặc biệt, không nên bỏ mold khỏi ưu tiên chỉ vì nghi ngờ nó không phải defect có giá trị: nhãn này hiện chiếm 60/172 vết VALID và có recall thấp.

Đề xuất thực hiện:
- Vòng đầu: giữ quy tắc chọn lô đã APPROVED, 8 canary vẽ mù, không chọn theo kết quả model trên I-gold.
- Vòng tiếp: targeted tối đa 30% theo luật đã duyệt, ưu tiên các trường hợp thiếu nhãn, lỗi mảnh, phản sáng, lớp khó và video ít được đại diện.
- Nhãn âm: chỉ đánh dấu negative khi đã rà toàn ảnh, không suy ra từ thư mục good.
- Train lại: chỉ sau khi có đủ annotation mới được Andy duyệt và checklist due xác nhận, không train lại chỉ để hoàn thành một bước quy trình.
Bao nhiêu ảnh mới đủ? Chưa có bằng chứng để chọn ngưỡng thống kê cố định. Lô 50 ảnh là điểm bắt đầu hợp lý theo kế hoạch đã duyệt, không phải bảo đảm tăng recall. Đường học 39 → 85 ảnh tăng R từ 0,46 lên 0,52 chỉ là V0 trên VALID, không ngoại suy tuyến tính.

Tiêu chí dừng: không đủ nhãn mới → NOT_DUE; đủ nhãn → train ứng viên, đánh giá theo cổng FID-019, có thể KEPT, REJECTED hoặc INCONCLUSIVE. Không dùng I-gold nhiều lần để thử từng ý tưởng.

Chi phí V3: GPU khoảng vài chục phút mỗi lần train theo cấu hình hiện tại; công Andy có thể nhiều giờ và là phần tốn kém nhất. Độ tin cậy: cao về quy trình, thấp về số ảnh cần để cải thiện model.
Q6 — EXP-057 sáu ảnh có đủ mở pilot nội bộ?
P0 | Quan điểm: CONDITIONAL YES, nhưng chỉ đủ cho pilot nội bộ giới hạn, có người duyệt toàn bộ, không phải xác nhận chất lượng model hoặc tiết kiệm công.

Cổng KHA_THI hiện tại — round-trip 100% và sửa được ba ảnh D — là điều kiện cần nhưng chưa đủ. Tôi đề nghị bổ sung ba kiểm tra nhỏ, không biến D3 thành D4:
1. Rà toàn ảnh trước khi hoàn tất: người dùng xác nhận đã tìm defect ngoài các box máy đề xuất.
2. Không mất nhãn sau round-trip: so annotation trước/sau push, pull và sửa lại; bao gồm class, mask, OBB, thuộc tính và trạng thái review.
3. Ghi thời gian và rework: lưu thời gian D/M từng ảnh, số box xóa/thêm/sửa và lỗi mask/OBB. Chỉ mô tả, không kết luận D nhanh hơn M từ 3 ảnh mỗi nhánh.
Thêm tối thiểu một trường hợp ảnh khó hoặc ảnh có nhiều vết trong sáu ảnh, nếu quy tắc lấy mẫu EXP-057 cho phép; nếu không, ghi rõ hạn chế thay vì thay mẫu sau khi xem kết quả.

Tiêu chí mở pilot: 100% round-trip chính xác; không có lỗi mất dữ liệu nghiêm trọng; người dùng sửa và xác nhận được toàn ảnh; rollback hoạt động. Nếu phát hiện lỗi mất annotation hoặc workflow khiến người dùng không thể sửa, HOLD pilot.

Chi phí V3: khoảng 1–2 giờ người, có thể hơn. Độ tin cậy: cao.
Q7 — SAM 3 chưa được phép dùng cho khách: chuẩn bị thay thế lúc nào?
P0 cho deploy khách | Quan điểm: Chuẩn bị phương án thay thế ở mức thiết kế ngay, nhưng chưa cần train hoặc tích hợp một segmentation model mới trước D3.

RPT-034 ghi allowed_for_client: false. Do đó pipeline chạy thành công với SAM 3 không đủ điều kiện bàn giao khách.

Tôi đề xuất tách interface mask thành module độc lập: detector box → mask provider → OBB → CVAT. Giữ SAM 3 cho phép thử nội bộ theo phạm vi hiện được cho phép. Đồng thời lập bảng kiểm license của toàn bộ trọng số và thành phần triển khai, không chỉ SAM 3.

Phương án dự phòng nên thử theo thứ tự chi phí:
- Mask thủ công từ box trong CVAT.
- Một segmentation provider có quyền sử dụng phù hợp, sau khi xác minh giấy phép.
- Train RF-DETR-Seg hoặc model segmentation khác chỉ nếu dữ liệu mask, GPU và nhu cầu thực tế cho phép.
Không coi mask hình chữ nhật từ box là thay thế tương đương segmentation. Nó có thể hỗ trợ tạo shape ban đầu, nhưng không chứng minh chất lượng mask cho vết mảnh.

Tiêu chí dừng: nếu chưa có mask provider hợp lệ và workflow sửa mask được nghiệm thu, không deploy chức năng mask tự động cho khách. Không đợi đến D7 mới kiểm license vì D7 là kiểm tra bàn giao một lần, không phải nơi phát hiện thiếu thành phần nền tảng.

Chi phí V3: thiết kế interface và kiểm license vài giờ; triển khai phương án thay thế chưa thể ước đáng tin cậy. Độ tin cậy: cao.
Q8 — Những giả định LineVue có thể đang sai
P0 | Quan điểm: Có ít nhất sáu điểm có thể làm sai kết luận kỹ thuật nếu không được kiểm soát.
Rủi ro	Vì sao đáng lo	Kiểm chứng rẻ nhất
Thước luật chạm	Box rất lớn có thể tăng recall nhưng làm người sửa lâu hơn	Báo song song IoU0.3, diện tích box/vết và thời gian sửa
Nhãn thiếu CA-067	Một phần FP có thể là defect thật chưa được gán	E3 rà crop FP, tạo phiên bản nhãn mới, không ghi đè
VALID chỉ 3 video	Nhiều box không tạo thành nhiều mẫu độc lập	Bootstrap theo video, không theo box
GT3 có trùng video train	Kết quả có thể lạc quan	Chỉ báo mô tả, không dùng chọn cấu hình
Chọn model khi so sánh INCONCLUSIVE	“Giữ R1-tile” dễ bị hiểu thành “R1-tile tốt nhất”	Ghi rõ retained by rule, không phải demonstrated winner
Tối ưu F1 thay vì công người	Tăng F1 có thể không giảm thao tác, nhất là mask khó sửa	D4 đo thời gian, defect bỏ sót và rework

Một vấn đề bổ sung là mẫu số dữ liệu chưa nhất quán giữa các báo cáo: RPT-033 nêu kho Stage 1 đủ điều kiện 902 ảnh, trong khi phiếu mới nêu 1.170 ảnh chưa vẽ, 504 có khung cáp. Hai số có thể cùng đúng ở hai tầng lọc khác nhau, nhưng chưa có bảng đối chiếu chứng minh. Cần báo rõ raw pool → eligible pool → S0-ready pool → selected batch trước D5.

Tiêu chí dừng: nếu không chứng minh được tách biệt dữ liệu, provenance hoặc matching metric nhất quán, không mở đánh giá model trên I-gold. Chi phí V3: vài giờ kiểm manifest và script; công rà nhãn E3 riêng. Độ tin cậy: cao.
Q9 — Bốn rủi ro ưu tiên của chủ dự án
Tôi đồng ý automation bias đứng số 1, nhưng đề xuất xem localization và chất lượng ontology là hai rủi ro gần ngang nhau, tùy mục tiêu: pilot vận hành hay chất lượng nhãn để retrain. Naming của máy nên xếp sau.
Rủi ro	Cách đo rẻ nhất	Cổng pilot nội bộ	Cổng deploy khách
1. Automation bias	So defect bỏ sót ở ảnh vẽ mù với ảnh sửa nháp; log số box máy bị giữ sai	Checklist rà toàn ảnh, 100% human review	Không tăng bỏ sót defect nghiêm trọng so với manual trên D4; audit có truy vết
2. Localization	Số box xóa/thêm/sửa, IoU, mask/OBB đạt và thời gian sửa	Mọi shape sửa được, không mất nhãn	Chứng minh workflow không làm tăng công hoặc bỏ sót nghiêm trọng
3. Ontology/naming quality	Rà mù mẫu mold/deposit, đo tỷ lệ nhãn bất đồng hoặc không chắc	Khóa version, cho phép unsure	Định nghĩa lớp được khách xác nhận, có quy trình xử lý trường hợp nhập nhằng
4. Machine naming	Top-1 macro và thời gian chọn lớp so danh sách cố định	Gợi ý không tự xác nhận	Không tăng lỗi lớp hoặc thời gian sửa

Các ngưỡng định lượng cho automation bias chưa có baseline đáng tin cậy. Tôi không đề xuất bịa một ngưỡng 90% hay 95% để hợp thức hóa deploy. Với defect nghiêm trọng, nên ghi riêng số bỏ sót và xem từng trường hợp; chỉ khi có đủ mẫu mới chốt tỷ lệ chấp nhận cùng khách.
Có nên cài nháp sai có chủ đích?
Có, nhưng chỉ trong bộ kiểm thử nội bộ được kiểm soát; không cài ngẫu nhiên vào lô Stage 1 thật.

Thử một số lỗi đã biết trước trong D4 hoặc một mini-audit riêng: box lệch, tên sai, box giả trên vùng sạch. Gắn ID và ground truth của lỗi thử nghiệm trong manifest riêng, không để annotation thử đi vào tập train hay dữ liệu khách. Vì số mẫu nhỏ, tỷ lệ phát hiện chỉ mang tính chẩn đoán.

Không khuyến nghị vẽ mù trước rồi mở nháp trên cùng ảnh để đo tiết kiệm thời gian. Người đã nhìn và vẽ ảnh sẽ nhớ defect, khiến thời gian sửa nháp bị thiên lệch. Thiết kế đó hữu ích để nghiên cứu người có bỏ sót gì khi xem nháp, nhưng không phải đối chứng D/M công bằng. D4 nên tiếp tục dùng cặp ảnh tương tự và phân bổ D/M như kế hoạch.

Machine naming và ontology quality phải tách riêng trong đánh giá: một bên là model dự đoán tên, bên kia là tên chuẩn có đúng và nhất quán không. Nếu ground truth tên chưa đáng tin, accuracy của classifier cũng không đáng tin.

Chi phí V3: audit lỗi cài sẵn khoảng 1–2 giờ chuẩn bị và kiểm tra, chưa tính thời gian Andy; độ tin cậy cao về thiết kế, thấp về sức mạnh thống kê của mẫu nhỏ.

Quyết định đề xuất cho Q1–Q4 trong RPT-034
Quyết định	Kết luận
Q1 — Commit D9	GO có điều kiện: commit local sau khi xác nhận diff, test và provenance; không push
Q2 — D3 micro-pilot	GO: sửa README, duyệt và chạy, bổ sung kiểm rà toàn ảnh và integrity
Q3 — Đo K thấp hơn 10	GO diagnostic: offline, không đổi default trước kết quả
Q4 — Danh sách lớp hay top-3 ảnh mẫu	Chọn danh sách lớp cố định cho thao tác chính, giữ top-3 như metadata không bắt buộc

Kết luận cuối
Ưu tiên ngay: commit D9 có kiểm tra → đóng băng ontology cho pilot → duyệt và chạy D3 → mở pilot nội bộ giới hạn nếu qua cổng kỹ thuật → E3/D4 → chuẩn bị D5 → D7.

Không nên dùng thêm GPU để train lại cùng dữ liệu trước khi biết người sửa nháp có tiết kiệm công hay không. Và không nên bỏ mold khỏi chiến lược dữ liệu trước khi xác minh liệu đó là bám bẩn, ăn mòn hay một nhãn hình thái đang bị hiểu sai.

Trạng thái: D9 CONDITIONAL GO; EXP-057 CONDITIONAL APPROVE cho micro-pilot; deploy nội bộ chờ D3 PASS; deploy khách HOLD cho đến khi có bằng chứng giờ công, chất lượng annotation, license hợp lệ và nghiệm thu bàn giao.