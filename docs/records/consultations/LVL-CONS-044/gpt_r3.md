Kiểm tra phê duyệt cuối — LVL-FID-018 v1.4
APPROVE WITH CORRECTIONS
Tôi đã kiểm tra bản v1.4 DRAFT ngày 25/10/2026, tập trung vào các điều khoản có hiệu lực ở §3.4, điều kiện chạy EXP-054/055/056, bảng đóng P0/P1 và các test.

Kết luận sơ bộ: Bốn P0 của lần review trước đã được xử lý về mặt thiết kế. Quyết định giữ mold cũng đã được ghi nhận theo Andy #1829. Tuy nhiên, tôi tìm thấy một số mâu thuẫn còn sót trong chính bản v1.4. Cần sửa trước khi duyệt chạy thí nghiệm; không cần mở lại toàn bộ thiết kế.

Điểm đáng chú ý nhất: §3.4.2 đã chuyển VALID_SELECTION sang tách theo video, nhưng §3.4.3 EXP-056 vẫn ghi valid 20% theo group_id. Nếu coder làm theo dòng EXP-056, lỗi rò dữ liệu mà chúng ta vừa sửa có thể xuất hiện trở lại.
1. Kết quả kiểm tra
Mức	Vị trí	Vấn đề	Yêu cầu
P0	§3.4.3 EXP-056	Vẫn ghi valid theo group_id	Sửa thành split theo video/run
P0	§5 và §6	Test và rủi ro vẫn ghi split theo group_id; §5 còn bắt buộc câu loại trừ bóng	Đồng bộ với §3.4.2 và §3.4.6
P1	§3.4.3 EXP-054 B3	Gate mold ≤ 5/82 dùng mẫu số GT3 để quyết có mở nhánh	Đổi sang điều kiện trên VALID_SELECTION
P1	§3.4.4 Gate A	So ứng viên trên VALID với mốc N3 R=0,22/P=0,56 đo trên GT3	Chạy N3 trên cùng VALID để so sánh
P1	§3.4.2(2)	Bootstrap theo group_id dù split theo video	Bootstrap theo video/run; nếu quá ít video, ghi CI không ổn định
P1	§3.4.2(7)	Chính sách phiên bản còn chờ Andy	Chốt một lựa chọn trước khi khóa manifest

Vấn đề cần sửa cụ thể
A. Split và test phải thống nhất tuyệt đối. §3.4.2(1) đã ghi đúng rằng VALID_SELECTION tách theo video, nhưng EXP-056 vẫn có câu “valid 20% theo group_id”. §5 cũng giữ test cũ, và §6 nhắc lại cách split cũ như rủi ro hiện hành.

Đây không chỉ là lỗi biên tập: coder có thể triển khai sai vì các phần trong cùng FID đưa ra hai yêu cầu khác nhau.

B. Gate mold phải dùng validation. Andy đã quyết giữ mold cho vòng 2, nên giữ mục tiêu nghiên cứu là đúng. Nhưng mold ≤ 5/82 là ngưỡng gắn với GT3. Nếu dùng nó để quyết chạy B3, GT3 đã tham gia chọn thí nghiệm, trái với luật ba mức thước.

Đề nghị viết lại: “Chỉ mở B3 nếu mold vẫn có recall thấp trên VALID_SELECTION theo ngưỡng và cỡ mẫu tối thiểu khóa trước; nếu không đủ mold để đánh giá, ghi INCONCLUSIVE, không dùng GT3 để thay thế.”

C. Gate A phải so cùng tập. N3 R=0,22/P=0,56 trên GT3 là số lịch sử, được giữ để tham khảo. Quyết định ứng viên mới thắng hay thua phải dựa trên N3 và ứng viên được chấm cùng ảnh VALID, cùng luật matching và cùng K.

D. Bootstrap cần theo đơn vị độc lập thực tế. Nếu split theo video nhưng bootstrap theo 106 group_id, CI có thể quá hẹp do nhiều frame cùng video tương quan. Dùng video/run làm đơn vị resampling; với khoảng ba video validation, CI sẽ rất bất ổn. Không nên dùng tiêu chí “CI không chứa 0” như điều kiện thắng cứng khi dữ liệu không đủ.
2. Những điểm tôi xác nhận đã sửa đúng
- mold giữ trong số chính cho vòng 2 theo Andy #1829.
- VALID_SELECTION yêu cầu annotation_complete = true, với 53 ảnh cũ chờ task 44.
- Prompt tách câu giới hạn cáp bắt buộc và câu lọc ngữ nghĩa có thể ablate.
- N4 có ranking tất định, dedup trước cắt K, ablation nguồn và nhánh Qwen.
- Kết quả trên GT3 được gọi là development, không phải xác nhận độc lập.
- Micro-pilot 6 ảnh được xác định là thăm dò.
- Task 43 là điều kiện trước ablation SAM 3.
- RF-DETR không tự động promote khi có kết quả tốt trên dev.
Các thay đổi này phù hợp với những vấn đề đã nêu trong các vòng review trước.
3. Quyết định về versioning
Tôi đề nghị Andy phê duyệt tách version, tức chọn phương án mới trong §3.4.2(7):

ontology_version dành cho định nghĩa lớp; prompt_version dành cho câu prompt; anchor_set_version dành cho tập ảnh mẫu; experiment_config_hash dành cho cấu hình thực nghiệm.

Giữ nguyên metadata của EXP-053 và những run lịch sử. Đây là quyết định quản trị phiên bản, không phải thay đổi nhãn Gold.
4. Chỉ thị sửa cuối cho Claude
LVL-FID-018 v1.4 — FINAL APPROVAL PATCH
Decision: CONDITIONAL APPROVAL — minimal corrections required.

Andy không yêu cầu mở lại kiến trúc, không thêm EXP và không thay đổi các quyết định đã duyệt.

Sửa đúng các điểm sau:
1. EXP-056 (§3.4.3): Thay valid 20% theo group_id bằng VALID_SELECTION tách theo video/run theo §3.4.2(1). Mọi train, valid, anchors và normal bank phải tuân thủ manifest đã khóa.
2. §5 và §6: Đồng bộ regression tests và rủi ro với §3.4 hiện hành. Xóa yêu cầu mọi prompt phải chứa câu loại trừ bóng; chỉ câu giới hạn cáp là bắt buộc. Thay split theo group_id bằng split theo video/run. Giữ các test lịch sử nhưng ghi rõ phạm vi.
3. EXP-054 B3: Không dùng điều kiện mold ≤ 5/82 trên GT3 để mở thí nghiệm. Định nghĩa gate theo VALID_SELECTION, có ngưỡng và số mẫu tối thiểu khóa trước. Không đủ dữ liệu → INCONCLUSIVE.
4. Gate A: So N3 baseline và ứng viên trên cùng VALID_SELECTION, cùng K và cùng matching. Các số N3 trên GT3 chỉ là historical reference.
5. Confidence intervals: Đổi bootstrap group_id sang video/run cho so sánh vòng 2. Nếu số video quá ít, báo uncertainty và INCONCLUSIVE, không ép GO.
6. Versioning: Đề xuất phê duyệt tách ontology_version, prompt_version, anchor_set_version, experiment_config_hash, giữ khả năng đọc run cũ. Ghi quyết định sửa QĐ 120 trước khi khóa config.
7. Consistency check: Tìm toàn FID các cụm valid theo group_id, mold ≤ 5/82, câu loại trừ bóng bắt buộc, ontology v1.6 vì đổi prompt, và so N3 trên GT3. Phân loại lịch sử hay luật hiệu lực; không để hai luật hiệu lực mâu thuẫn.
Sau khi sửa, xuất FID-018 v1.4 FINAL, bảng đối chiếu từng điểm và test tương ứng. Không viết lại toàn bộ FID.




5. Phán quyết để Andy duyệt
Tôi khuyến nghị Andy phê duyệt có điều kiện FID-018 v1.4, với sáu nội dung sửa ở trên.
- GO: Hoàn tất bản vá, coding nền tảng và unit tests.
- GO sau khi khóa manifest và duyệt README: EXP-054, EXP-055.
- GO sau task 44 và kiểm dữ liệu train/valid: EXP-056.
- Chưa GO: Tuyên bố model cải thiện trên dữ liệu độc lập hoặc triển khai Stage 1 chính thức khi chưa qua cổng đánh giá tương ứng.
Không cần thêm một vòng tư vấn kiến trúc. Nhưng tôi chưa thể xác nhận toàn bộ code/repo đã đạt, vì lần kiểm tra này dựa trên FID đính kèm, chưa chạy test hay kiểm trực tiếp manifest.

Quyết định cuối: FID v1.4 đủ cơ sở để duyệt sau bản vá ngắn, chưa nên ký APPROVED nguyên trạng.