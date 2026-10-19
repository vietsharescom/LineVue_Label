Cross-check lần cuối — LVL-FID-008 v0.2 DRAFT
Đã đối chiếu v0.2 với phản biện trước (v0.1), QĐ 62, và các FID liên quan (002, 006, 007, 012–016).

1. Đánh giá tổng thể
Mức sẵn sàng: Cao — đủ điều kiện duyệt để code sau khi Andy chốt Q8.
v0.2 đã hấp thụ đúng gần như toàn bộ điểm yếu của v0.1:













































Điểm trước (v0.1)Trạng thái trong v0.2Q1 lớp thử mơ hồĐã chốt A: Stage 1 welded_strand + Stage 2 7 lớp, ô 16 gộpThiếu tách experiment vs pipelineCó origin = pipeline | experiment; EXP không mở cổngThiếu bảng trạng tháiCó §3.2 (lớp + 4 mức model)LineVue giả nhápVẫn blocked có lý do — đúngCVAT chưa thử thậtP10 bắt buộc trial 3 khungPhục hồi / chạy lại yếu§3.4 khóa hash đầy đủ + recovery_required + lockTaxonomy Class Card ngoài sổ§3.7 sự kiện taxonomy vào cùng events.jsonlstatus một chiều3 chiều: dự án / lớp / model + bước tiếp suy từ máy trạng tháiThiếu bước bật nháp modelCó enable tách khỏi keep
Đây là bản đã chín, không còn lỗ hổng kiến trúc lớn.

2. Các điểm còn cần siết (nhỏ)









































#ĐiểmMứcNhận xét1Q8 — nhập expert_import cho 6 lớpPhải chốtĐây là câu hỏi mở duy nhất còn lại. Khuyến nghị: cho phép expert_import nhưng bắt buộc ghi rõ trong sổ (origin=expert_import, không gọi là “người sửa nháp”), và báo cáo ADD-11b tách “lớp qua Stage 1 thật” vs “lớp nhập chuyên gia”. Không cho thì Stage 2 chỉ còn welded → ô 16 gần như vô nghĩa.2Cổng init nhận provisionalNhẹĐúng cho pilot nội bộ. Cần đảm bảo nhãn giao khách chỉ từ approved (FID đã ghi — giữ cứng trong test P11).3Pred lưu chỉ 20 khung DEVĐã xử lýProvenance khớp mới dùng lại — đủ.4Gold đã đọc nhiều lần (R2)Đã biếtBáo mức tiếp xúc gold trong README EXP — đủ trung thực.5W6 vẫn thiếuĐúnglinevue_stage0 = blocked đến khi có EXP — không cần sửa thêm.
Không phát hiện mâu thuẫn logic với FID-002 / 006 / 007 / 016.

3. Kiểm tiêu chí P1–P12

























































Tiêu chíĐánh giáP1 CổngRõ, đủP2 Không tự quyếtRõ, gồm cả enable và Class CardP3 Chạy lạiKhóa hash đầy đủ hơn v0.1P4 Truy vếtĐủ (input/config/output/git + model hash)P5 Nguồn nhápCó score_kind + source_run_id — quan trọngP6 status 3 chiềuĐủ để “pipeline nhớ”P7 Vòng giảBao gồm discoverP8 Phục hồiMạnh (chết giữa chừng, pull lặp, concurrent)P9 Chống rò GoldTest âm cần thiết — giữP10 CVAT 3 khungBắt buộc trước lô 20 — đúngP11 TaxonomyChuỗi hash + chặn chuyển sai thẩm quyềnP12 Hydro thật§3.8 rõ; ADD-11a/11b tách

4. Khuyến nghị trả lời Q8 (đưa Andy)
Cho phép expert_import cho 6 lớp chưa qua Stage 1, với điều kiện:

Sự kiện ghi origin = expert_import (không phải pipeline người sửa nháp).
Báo cáo ADD-11b tách:
bằng chứng Stage 1 thật = chỉ welded_strand;
Stage 2 7 lớp = mixed (1 lớp pipeline + 6 lớp expert_import).

Ô 16 gộp được chạy; theo lớp vẫn báo INSUFFICIENT đúng số đơn vị gold.

Nếu Andy không muốn mixed evidence → chỉ train welded (chấp nhận ô 16 không kết luận được theo lớp).

5. Kết luận cross-check
Duyệt FID-008 v0.2 để code sau khi:

Andy chốt Q8 (khuyến nghị: cho expert_import + báo cáo tách).
Không đổi thêm kiến trúc.

Thứ tự triển khai đề xuất:

Duyệt FID (có Q8).
Code + test P1–P9, P11 (dự án giả).
P10 — trial CVAT 3 khung.
P12 — pilot Hydro theo §3.8 (Stage 1 welded → Stage 2 7 lớp).
README EXP: ADD-11a (các bước + sổ) và ADD-11b (quyết định model + mức bằng chứng) tách.
LineVue chỉ mở khi hết blocked (W6 + Class Card ≥ provisional + Gold).

Tóm một câu: v0.2 đã nối đúng các FID thành pipeline một người dùng có nhớ, có cổng, có tách experiment/pipeline và có chỗ cho taxonomy; chỉ còn Q8 cần Andy chốt trước khi code.