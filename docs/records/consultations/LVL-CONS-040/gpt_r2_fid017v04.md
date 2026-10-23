LVL-FID-017 v0.4 — Final Cross-Check trước khi triển khai
APPROVE WITH CHANGES
Đánh giá: FID-017 đã đủ chi tiết để bắt đầu một số công việc kỹ thuật, nhưng chưa nên phê duyệt toàn bộ để chạy thí nghiệm hoặc mở cổng đánh giá độc lập.

Tài liệu đã xử lý tốt nhiều rủi ro của CONS-039 và CONS-040: tách vai trò dữ liệu, tái lập GPT S2 từ cấu hình gốc, hiệu chỉnh anomaly detector bằng ảnh lành, giữ nhãn âm do người xác nhận, và giới hạn thời gian nhánh Qwen.

Tuy nhiên, cross-check phát hiện một số vấn đề ảnh hưởng trực tiếp đến tính hợp lệ của kết quả:
- Luật tách dữ liệu theo run chưa đủ chặt cho tuyên bố đánh giá độc lập.
- Công thức chọn cỡ mẫu Gold final có lỗi logic.
- Phép thử chính được đề xuất chưa hoàn toàn khớp mục tiêu chứng minh model local vượt GPT.
- Một số điều kiện dừng và phép thử Qwen có thể dẫn đến kết luận sai.
- Quy trình gán nhãn và phân xử Gold vẫn cần kiểm soát chặt hơn đối với thiên lệch người duyệt.
Tôi sẽ phân biệt rõ P0 — phải sửa trước khi chạy phần liên quan và P1 — nên sửa để tăng độ tin cậy, thay vì yêu cầu dừng toàn bộ dự án.
1. Các vấn đề P0 — phải sửa trước khi thực hiện phần liên quan
Mã	Vị trí FID	Phát hiện	Yêu cầu sửa
P0-01	§3.0 F0	Cho phép fallback từ tách run sang group_id + dhash. Hai ảnh khác nhóm nhưng cùng vật lý, khác góc/ánh sáng vẫn có thể rò rỉ.	Với Gold final, yêu cầu xác minh độc lập ở cấp vật lý. Nếu không chứng minh được, giữ SPLIT_UNVERIFIED và chặn tuyên bố độc lập.
P0-02	§3.1 F1	Công thức max(cỡ cần theo ΔF1, cỡ Andy làm được) sai logic nguồn lực: có thể chọn cỡ lớn hơn khả năng thực hiện.	Tính n_required và n_feasible riêng. Nếu n_feasible < n_required, ghi rõ không đủ lực xác nhận; giữ INCONCLUSIVE nếu KTC không đạt.
P0-03	§3.6 F7, Q11	So sánh chính được đề xuất là S2 + anomaly vs GPT S2. Cả hai dùng GPT; không chứng minh một model local độc lập vượt GPT.	Đổi tên giả thuyết thành hybrid pipeline improves over GPT S2. Nếu mục tiêu là local vượt GPT, phải đặt RF-DETR local vs GPT S2 làm phép so sánh riêng trên Gold mới.
P0-04	§3.6 F7	blind_v1 và adjudicated_v1 đều được chấm nhưng chưa xác định rõ bản nào là primary và cách khóa rubric trước khi phân xử.	Chỉ định adjudicated_v1 là primary, blind_v1 là sensitivity. Khóa rubric, quy tắc adjudication, phiên bản Gold trước khi mở kết quả chấm.
P0-05	§3.9 F8.0	Q0 dùng 188 positive Gold v1 và negative từ ứng viên đã xóa. Đây là bài chẩn đoán trên dữ liệu đã chịu thiên lệch nguồn; AUROC 0,70 không phải bằng chứng đủ cho cascade.	Giữ Q0 làm pilot; thêm phép đo trên dev mới, theo nhóm, trước quyết định chính thức về F8.1.

Lỗi đặc biệt quan trọng: F1 và mục tiêu nghiên cứu
Hiện FID-017 đặt hai mục tiêu khác nhau:

Mục tiêu A — cải thiện nguồn nháp: GPT S2 + anomaly có tốt hơn GPT S2 đơn lẻ không?

Mục tiêu B — cải thiện model local: RF-DETR hoặc Qwen local có tốt hơn GPT S2 không?

Hai mục tiêu đều hợp lệ, nhưng không được dùng kết quả A để kết luận B. Đặc biệt, Stage 2 RF-DETR học từ nhãn đã được Andy duyệt, dù nháp ban đầu đến từ GPT, vẫn có thể được đánh giá như một detector local; phải ghi rõ provenance và chi phí tạo nhãn.
2. Các vấn đề P1 — nên sửa trước khi đóng băng cấu hình
Mã	Phần	Phát hiện và chỉnh sửa
P1-01	F3 anomaly	FPR ảnh mục tiêu 0,20 hiệu chỉnh trên ảnh lành cần KTC theo run; với tập hiệu chỉnh nhỏ, ngưỡng ước lượng không ổn định.
P1-02	F3 luật dừng	recall@3 trên 62 vết không chỉ từ anomaly vẫn là tập chọn từ GPT/người, không độc lập; dùng để sàng lọc, không xác nhận chất lượng.
P1-03	F4 fusion	Luật trùng dựa vào khoảng cách tâm có thể gộp hai lỗi sát nhau. Cần test ca hai lỗi thật cạnh nhau, không chỉ hai box của cùng lỗi.
P1-04	F4 provenance	Quy nguồn sau khi Andy sửa bằng IoU ≥ 0,5 có thể gán sai nếu box được sửa mạnh. Cần lưu ID nháp và liên kết thao tác CVAT trực tiếp, dùng hình học chỉ làm fallback.
P1-05	F5 SAM 3	Công thức M2/M3 và padding cần làm rõ khi crop vượt biên ảnh, crop bị cắt, hoặc resize có làm tròn; test hình học tổng hợp chưa đủ, cần test với processor thực tế.
P1-06	F6 Stage 2	Với một lớp defect, cần báo riêng recall của spaced_strand, long_scratch và vết nhỏ; F1 tổng có thể che thất bại ở lớp quan trọng.
P1-07	F8 cascade	Luật dừng ΔP < +0,10 hoặc KTC ΔF1 chứa 0 quá cứng trên pilot nhỏ. Phân biệt FAIL, PASS, INCONCLUSIVE; không dùng CI chứa 0 đồng nghĩa không hiệu quả.
P1-08	F8 audit	82 Qwen + 30 GPT + 30 anomaly + 20 random có thể trùng box/vết. Cần deduplicate, giữ source IDs ẩn và bảo đảm người duyệt không biết nguồn.
P1-09	§4 T1	Test yêu cầu tỷ lệ CI không chứa 0 tăng đơn điệu theo cỡ mẫu không luôn đúng với mô phỏng hữu hạn. Kiểm xu hướng trong dung sai thống kê, không bắt tăng tuyệt đối ở mọi bước.
P1-10	§4 T3	B0 + percentile tái lập box EXP-038 khớp tuyệt đối có thể thất bại do môi trường/thư viện. Cần phân biệt kiểm tra deterministic pipeline và so tọa độ với tolerance đã định.

3. Cross-check riêng CONS-040 → F8
Qwen S2 không xoay và S2r xoay

Đúng: FID đã sửa nhầm lẫn trước đó về GPT S2. S2 gốc không xoay, còn xoay 90° là một biến thể Qwen riêng. Đây là một cải tiến quan trọng cho tính tái lập.

Qwen verifier giữ box của anomaly

Đúng: không yêu cầu Qwen tự sinh box, đo sensitivity/specificity và false negatives theo lớp.

QLoRA chỉ sau bằng chứng nhận dạng

Đúng: giới hạn 1–2 ngày feasibility, ưu tiên RF-DETR, không suy từ VRAM inference sang VRAM training.

AUROC 0,70 làm cổng cứng cho cascade

Cần sửa: AUROC Q0 trên crop oracle không phản ánh đầy đủ phân bố proposal thực tế. Nếu Q0 thấp, có thể dừng hoặc giảm ưu tiên, nhưng kết luận phải ghi rõ chỉ áp dụng cho thiết lập đã thử.

Thử fp16 CPU offload

Hợp lý như phép chẩn đoán có giới hạn, nhưng phải khóa cùng ảnh, preprocessing, prompt, decoding. Nếu kết quả bằng nhau trên mẫu nhỏ, chỉ được kết luận chưa thấy tác động lớn của NF4, không kết luận GPU/lượng tử hoàn toàn không phải nút thắt.

4. Những điểm thiết kế đã đạt, nên giữ nguyên
Tôi khuyến nghị không viết lại toàn bộ FID. Các phần sau đã có cơ sở tốt:
- F2 dùng đúng GPT S2 từ run record, prompt hash, cache, trần chi phí và không gọi API trong unit test.
- F3 tách normal_bank khỏi normal_calibration, cho phép ảnh lành có 0 proposal.
- F4 giữ provenance, kiểm soát K_add, có nhánh không gợi ý để đo ảnh hưởng tới người gán nhãn.
- F5 đo chất lượng mask có điều kiện riêng với chất lượng end-to-end.
- F6 chỉ dùng nhãn đã người duyệt, không biến ảnh thiếu prediction thành ảnh âm.
- F7 khóa một so sánh chính và không dùng Gold final để chọn cấu hình.
- F8 giới hạn 4–6 ngày, tránh để Qwen trì hoãn RF-DETR.
5. Quyết định phê duyệt đề xuất
Phần	Quyết định
F0 split audit	Cho phép code/test ngay; chưa xác nhận độc lập
F1 gold sample-size	Cho phép sau khi sửa P0-02
F2 GPT S2 adapter	Cho phép code/test; API thật vẫn cần duyệt lô
F3 anomaly	Cho phép chuẩn bị; chỉ chạy sau F0 và README EXP
F4 fusion	Cho phép code/test; sửa provenance và test gộp nhầm
F5 SAM 3	Cho phép code/test hình học; benchmark sau README
F6 RF-DETR	Cho phép sau F0, audit nhãn âm và kiểm license
F7 Gold final	HOLD đến khi FID-008 v1.3 được phê duyệt và sửa P0
F8.0 Qwen Q0/Q1	Cho phép exploratory theo QĐ 96
F8.1–F8.3	Chạy theo cổng, sửa cách diễn giải PASS/FAIL/INCONCLUSIVE

Kết luận cuối
FID-017 v0.4: CONDITIONAL APPROVAL — không phải REJECT.

Tôi đề nghị phát hành v0.5 với 5 sửa đổi P0 và các sửa đổi P1 có ảnh hưởng tới test, rồi phê duyệt theo phần.

Ưu tiên thực hiện là F0 → F2/F5 code → F3/F4 → F6, song song F8.0 có giới hạn. Không cần đợi Gold final mới xây dựng detector, nhưng không được công bố local vượt GPT hoặc mở GP5 dựa trên Gold v1.

Một lưu ý về phạm vi cross-check: tôi đã kiểm tra nội dung FID-017 v0.4 được đính kèm, bao gồm phần truy vết và lịch sử phiên bản. Tôi chưa kiểm chứng trực tiếp repository, FID-008 v1.3, các test đang chạy hoặc số liệu gốc EXP, nên đây là đánh giá thiết kế trước triển khai, không phải xác nhận code đã đáp ứng tiêu chí.