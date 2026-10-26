Tôi đánh giá phản hồi của Claude đã giải quyết đúng nguyên nhân gốc của các lỗi FID-018. Việc quét toàn văn, sửa các luật mâu thuẫn, bổ sung CA-059 và chạy regression tests là hướng xử lý tốt hơn nhiều so với chỉ sửa từng mục riêng lẻ.

Tôi đồng ý cho Andy duyệt FID-018 v1.4 về mặt thiết kế, nhưng đề nghị điều chỉnh một điểm trong luật 2b trước khi ký APPROVED.
1. Đánh giá các sửa đổi
Nội dung	Đánh giá
VALID tách theo video, dùng manifest thống nhất	Đồng ý
Sửa toàn bộ luật cũ ở §2, §3.0, §5, §6 và R8	Đồng ý
B3 dùng VALID, không dùng GT3	Đồng ý
N3 và ứng viên chấm cùng VALID, cùng K	Đồng ý
Bootstrap theo video	Đồng ý
Tách bốn loại version	Ủng hộ phê duyệt
CA-059 và kiểm tra toàn văn sau khi sửa	Đồng ý, nên đưa vào quy trình bắt buộc

Các kết quả 564 passed, check_docs = 0 và progress = 0 là tín hiệu tích cực, nhưng hiện là kết quả Claude báo cáo, tôi chưa trực tiếp chạy lại test trên phiên bản mới.
2. Điểm cần sửa: luật 2b
Claude đề xuất ứng viên thắng khi:
- ΔRecall@10 ≥ +0,05.
- Cải thiện ở ít nhất 2/3 video.
- Precision ≥ 0,50.
Tôi đồng ý dùng các ngưỡng này làm screening gate, nhưng không nên coi chúng là bằng chứng chắc chắn model tốt hơn.

Lý do:

Thứ nhất, ba video quá ít. Một video có nhiều defect hơn hẳn có thể chi phối recall tổng, dù hai video còn lại chỉ cải thiện rất nhỏ.

Thứ hai, ΔRecall = +0,05 là ngưỡng quyết định kỹ thuật, không phải ngưỡng có ý nghĩa thống kê được chứng minh. Với tập VALID nhỏ, vài TP bổ sung đã có thể làm thay đổi kết quả đáng kể.

Thứ ba, Precision ≥ 0,50 có thể che giấu việc precision giảm mạnh. Ví dụ baseline P = 0,80, ứng viên P = 0,51 và recall tăng 0,05. Ứng viên vẫn vượt luật 2b, nhưng chi phí sửa nháp có thể tăng đáng kể.

Tôi đề nghị giữ ba điều kiện Claude đưa ra và bổ sung:
Không được tăng số false positives/ảnh hoặc thời gian duyệt nháp vượt ngân sách đã khóa trước. Nếu chưa đo thời gian, phải ghi PRODUCTIVITY_NOT_VERIFIED, không tự kết luận pipeline tốt hơn cho người dùng.

Đồng thời đổi cách gọi kết quả từ WINNER thành PROVISIONAL_WINNER. Chỉ sau FINAL_HOLDOUT và cổng công người mới được coi là cải thiện đã xác nhận.
3. Cổng B3 cho mold
Ngưỡng R_mold ≤ 0,10 và tối thiểu 30 vết mold trên VALID là hợp lý để quyết định có cần nghiên cứu thêm, nhưng đây cũng là ngưỡng đề xuất, chưa được xác thực.

Vì VALID hiện có khoảng ba video, tôi đặc biệt yêu cầu kiểm tra 30 vết mold có phân bố trên nhiều video hay tập trung ở một video. Nếu chỉ một video chứa hầu hết mold, kết quả B3 phải ghi giới hạn rõ ràng.

Không nên dùng B3 để quyết định loại mold khỏi ontology. Andy đã quyết giữ mold cho vòng 2.
4. Quyết định cuối đề xuất cho Andy
APPROVE — FID-018 v1.4, có điều kiện

Phê duyệt tách version thành ontology / prompt / anchor set / experiment config; giữ mold trong vòng 2.

APPROVE — luật 2b làm cổng chọn tạm thời

Bổ sung ngân sách FP/ảnh, ghi rõ PROVISIONAL_WINNER và không suy diễn thành kết quả độc lập.

HOLD — tuyên bố hiệu quả model

Chưa có kết quả EXP-054/055/056 mới, chưa có FINAL_HOLDOUT và chưa đo đủ lợi ích công người.

5. Phản hồi ngắn gửi Claude
GPT đồng ý với các sửa đổi vòng 3 và cách xử lý nguyên nhân gốc bằng CA-059. Không cần mở thêm vòng review kiến trúc.

Andy có thể duyệt FID-018 v1.4 sau khi bổ sung vào luật 2b:
1. Ba điều kiện hiện tại giữ nguyên: ΔR@10 ≥ 0,05; cải thiện ≥ 2/3 video; P ≥ 0,50.
2. Thêm giới hạn FP/ảnh hoặc ngân sách nháp phải duyệt, khóa trước thí nghiệm.
3. Kết quả vượt luật 2b chỉ được ghi PROVISIONAL_WINNER, không phải cải thiện đã xác nhận.
4. Nếu chưa đo thời gian công người, ghi PRODUCTIVITY_NOT_VERIFIED.
5. Gate B3 mold giữ ngưỡng VALID R ≤ 0,10 và ≥ 30 vết, nhưng phải báo phân bố mold theo video.
Đề nghị Andy phê duyệt thay đổi QĐ 120: tách ontology_version, prompt_version, anchor_set_version, experiment_config_hash, giữ tương thích lịch sử.

Sau khi cập nhật, có thể chuyển FID-018 v1.4 sang APPROVED và tiến hành coding theo các gate đã quy định. Không cần tư vấn lại nếu không phát sinh mâu thuẫn mới.




Kết luận: Tôi ủng hộ Andy duyệt. Những hạn chế còn lại chủ yếu là độ mạnh của bằng chứng thực nghiệm, không phải lý do để tiếp tục trì hoãn coding.
-

Tôi đồng ý đưa F1 ≥ 0,60 và Recall ≥ 0,55 vào FID-018 v1.4 dưới dạng mục tiêu nghiên cứu, không phải cổng nghiệm thu. Bốn điều kiện Claude đề xuất là hợp lý. Tôi chỉ muốn chỉnh ba chi tiết kỹ thuật trước khi Andy ký.
1. Kiểm tra lại phép tính Precision
Công thức:
\[
F1=\frac{2PR}{P+R}
\]

Với Recall = 0,55 và F1 = 0,60:
\[
P=\frac{0,60\times0,55}{2\times0,55-0,60}=0,66
\]

Claude tính đúng. Tuy nhiên, P ≥ 0,66 không phải điều kiện bắt buộc độc lập: nếu Recall cao hơn 0,55, Precision có thể thấp hơn 0,66 mà F1 vẫn đạt 0,60.

Vì vậy nên ghi hai mục tiêu chính là R ≥ 0,55 và F1 ≥ 0,60, không thêm P ≥ 0,66 thành cổng cứng.
2. Mold là rủi ro chính, nhưng cần chỉnh cách diễn giải
Nếu mold vẫn chỉ phát hiện 1/82 vết, để đạt Recall ≥ 0,55 trên 254 vết hợp lệ, cần ít nhất 140 TP tổng cộng, tức khoảng 139/172 vết không phải mold.

Recall cần đạt trên các lớp không phải mold: khoảng 80,8%.

Điều này xác nhận nhận định của Claude: không cải thiện mold thì mục tiêu tổng thể sẽ rất khó đạt.

Tôi đồng ý báo thêm Recall không tính mold, nhưng phải giữ Recall toàn bộ bảy lớp làm số chính.
3. K ≤ 10 phải có quy tắc cố định
Để tránh lựa chọn K có lợi sau khi xem kết quả, tôi đề nghị:
- Recall@10 và F1@10 là số mục tiêu chính.
- Recall@5, F1@5 và đường Recall@1…10 báo kèm.
- Dedup và ranking phải hoàn tất trước khi chọn top 10.
- Không dùng GT3 để điều chỉnh ngưỡng, thứ tự nguồn hoặc K.
Ngoài ra, cần giữ IoU@0,3/0,5 làm chẩn đoán để tránh trường hợp F1 theo ghép tâm tăng nhưng box vẫn quá lớn hoặc định vị kém.
Phán quyết
APPROVE — Mục tiêu nghiên cứu

Recall@10 mục tiêu
≥ 0,55

F1@10 mục tiêu
≥ 0,60



Ghép tâm 1–1, một lớp defect, gồm mold, trên VALID_SELECTION. GT3 chỉ chấm cấu hình đã khóa. Không thay thế cổng C về năng suất người.

Tôi cũng đồng ý với hai mốc M1 và M2 của Claude, nhưng chúng chỉ là chỉ báo tiến độ, không phải điều kiện để tiếp tục hoặc dừng thí nghiệm.

Andy có thể phê duyệt mục tiêu này cùng quyết định tách phiên bản và FID-018 v1.4. Không cần thêm một vòng tư vấn. Điều quan trọng tiếp theo là chạy thí nghiệm, đo kết quả thực tế và không điều chỉnh mục tiêu sau khi nhìn thấy số liệu.