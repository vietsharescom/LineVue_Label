Phản biện chuyên sâu LVL-FID-006 (Stage 1) theo LVL-CONS-021
Tôi đã đọc kỹ toàn bộ ngữ cảnh §1 (A–D) và số liệu thật ở mục B. Dưới đây trả lời đúng khuôn, tập trung vào thực tế F1 nháp ~30–33 % và đặc thù một người dùng + dữ liệu video.

Q1 — Đo công sửa tự động (xoá / vẽ thêm / chỉnh, IoU 0,3 / 0,9)
Quan điểm: Thước đo đếm xoá / vẽ thêm / chỉnh là hợp lý và thực dụng, nhưng ngưỡng 0,9 cho “không cần chỉnh” hơi chặt.
Lý do: Trong tài liệu annotation cost, thời gian sửa tỷ lệ thuận với số thao tác (xoá, di chuyển, vẽ lại). IoU 0,3 là ngưỡng detection phổ biến để coi là “cùng vật”. IoU 0,9 tương đương yêu cầu gần như hoàn hảo; nhiều nghiên cứu dùng 0,7–0,8 làm ngưỡng “chấp nhận được không sửa”. Nên báo cả hai ngưỡng (0,7 và 0,9) và đo thêm IoU mask trung bình của các cặp được giữ.
Nguồn: Các nghiên cứu về model-assisted labeling cho thấy pre-label chỉ giảm thời gian rõ khi precision đủ cao; với precision thấp, số thao tác xoá + vẽ lại có thể cao hơn gán từ đầu.
Độ tin cậy: Cao.

Q2 — Đo thời gian với một người sửa
Quan điểm: Thiết kế “sửa nháp vs gán từ đầu, đảo thứ tự” là đủ tốt cho Phase 1, nhưng phải chấp nhận thiên lệch không tránh khỏi.
Lý do: Cùng một người → learning effect và memory effect rất mạnh. Nên chia thành hai khối khung khác nhau (không trùng ảnh), đảo thứ tự khối, và ghi nhận thời gian theo khối. Số khung tối thiểu để có tín hiệu: khoảng 40–60 khung mỗi điều kiện (sửa vs từ đầu). Thiên lệch chính: mệt mỏi, quen tay với nháp sai, và kỳ vọng “nháp phải tốt”. Báo cáo phải ghi rõ “một annotator, không thể loại bỏ learning/memory effect”.
Độ tin cậy: Cao.

Q3 — Lấy lô từ video (khung gần trùng)
Quan điểm: Bắt buộc rút theo đơn vị độc lập + khử gần-trùng mạnh.
Lý do: Khung liên tiếp gần như trùng → nếu không khử, người sửa sẽ “học thuộc” và thời gian đo bị nhiễu. Nên lấy tối đa 1–2 khung mỗi đơn vị lỗi vật lý, ưu tiên khoảng cách khung đủ lớn. Tỉ lệ khung sạch nên phản ánh phân bố thật của khách (thường cao hơn nhiều so với tập có lỗi). Nếu không biết, dùng 30–50 % khung sạch làm mức khởi điểm và ghi rõ.
Độ tin cậy: Cao.

Q4 — Chặn rò gold / TEST
Quan điểm: Kiểm theo phép chia + hash nội dung ảnh là cần thiết nhưng chưa đủ.
Lý do: Cùng một lỗi vật lý xuất hiện ở nhiều khung → vùng đệm khung giúp nhưng không tuyệt đối. Đường rò nguy hiểm hơn là rò gián tiếp qua quyết định của người: người sửa Stage 1 nhìn thấy pattern, sau đó vô thức dùng kiến thức đó khi quyết “good enough?” hoặc chỉnh prompt. Cần quy tắc cứng: không được xem bất kỳ ảnh gold/TEST nào trong lúc sửa Stage 1, và mọi thay đổi prompt phải được ghi nhận + không được chấm lại gold ngay sau đó.
Độ tin cậy: Cao.

Q5 — Ảnh có cả lớp YES và lớp NO
Quan điểm: Nên tách task theo lớp hoặc ít nhất tách rõ ràng trong giao diện.
Lý do: Rủi ro “ảnh trông như đã có nhãn” → người bỏ sót lớp NO là rất thực tế, đặc biệt khi một người làm việc lâu. Gộp chung chỉ nên dùng khi có cơ chế bắt buộc xác nhận từng lớp (checklist). Với Phase 1 một người, tách task an toàn hơn.
Độ tin cậy: Cao.

Q6 — CVAT khứ hồi box + mask + OBB + điểm
Quan điểm: COCO 1.0 là lựa chọn an toàn nhất hiện nay, nhưng OBB và thuộc tính nguồn nháp cần xử lý cẩn thận.
Lý do: CVAT hỗ trợ tốt box, polygon, mask (RLE). OBB thường được lưu dưới dạng attribute rotation khi export COCO; khi import lại có thể mất góc nếu không cấu hình đúng (từng có bug lịch sử). Điểm và thuộc tính nguồn (draft_accepted / draft_edited / human_new) nên lưu trong custom attributes. Khuyến nghị: luôn giữ bản export CVAT XML song song với COCO để phòng mất mát, và viết test khứ hồi ngay từ đầu.
Độ tin cậy: Cao.

Q7 — Tự động trước người (MAIN / SUGGEST) và automation bias
Quan điểm: Phase 1 chỉ nên làm mức SUGGEST nhẹ; không nên làm MAIN mạnh.
Lý do: Với F1 ~30 % và 53–56 % box thừa là box cả sợi cáp, nguy cơ automation bias rất cao (người chấp nhận nháp sai vì “máy đã vẽ”). Nên: (1) mặc định ẩn nháp hoặc để chế độ “gợi ý” dễ tắt, (2) chèn một tỷ lệ nhỏ nháp cố ý sai để đo tỷ lệ phát hiện của người, (3) bắt buộc xác nhận từng đối tượng thay vì “Accept all”.
Độ tin cậy: Cao.

Q8 — “Đủ nhãn để train?” (OPN-02)
Quan điểm: Không có con số phổ quát; nên dùng đường học (learning curve) theo đơn vị độc lập.
Lý do: Tài liệu công nghiệp hiện nay cho detector/segmenter khi dùng transfer learning thường khởi động được với 20–50 ảnh/lớp (đôi khi ít hơn với few-shot), nhưng để ổn định cần nhiều hơn, đặc biệt với lớp biến thiên mạnh. Cách có bằng chứng nhất: sau mỗi lô, train nhanh một model nhỏ trên dữ liệu đã duyệt + đánh giá trên gold (chỉ đọc), vẽ đường học theo số đơn vị. Dừng khi đường học bão hòa hoặc đạt mức chấp nhận được trên gold.
Độ tin cậy: Vừa–Cao.

Q9 — Chỗ có thể đang sai nhất (với F1 ~30 %)
Quan điểm: Với số liệu hiện tại, dùng nháp VLM + SAM 3 ở Stage 1 có nguy cơ tốn công hơn gán từ đầu, đặc biệt với các lớp dài/mảnh.
Lý do:

F1 30–33 %, box thừa gấp ~2,5–3 lần box đúng.
53–56 % box thừa là box bao cả sợi cáp → người phải xoá hàng loạt.
Recall lỗi dài/mảnh gần như 0 % → hầu hết vẫn phải vẽ từ đầu.
SAM 3 với điểm prompt còn chọn mask cả sợi.

Tổng chi phí sửa (xoá + chỉnh + vẽ thêm) rất có thể cao hơn gán từ đầu sạch. Đây là rủi ro lớn nhất của FID-006 nếu áp dụng đại trà cho mọi lớp YES.
Khuyến nghị: Chỉ dùng nháp cho những lớp đã được chứng minh “good enough” rõ ràng trên gold (ô 5), và đo công sửa thực tế trên 20–40 khung trước khi quyết định quy mô lớn. Với lớp recall thấp, nên chuyển sang NO (gán từ đầu) ngay.
Độ tin cậy: Cao (dựa trực tiếp trên số liệu mục B).

Chỗ chúng tôi có thể đang sai (tổng hợp)

Giả định rằng nháp F1 ~30 % vẫn giảm công sửa — đây là điểm yếu lớn nhất. Số liệu hiện tại cho thấy ngược lại với nhiều lớp.
Chưa có cơ chế đo automation bias khi chỉ có một người sửa.
Rủi ro bỏ sót lớp NO khi gộp task CVAT trên ảnh đã có nháp lớp YES.
Thiếu quy tắc cứng chống rò kiến thức từ Stage 1 sang quyết định good-enough / chỉnh prompt.
Ngưỡng IoU 0,9 cho “không cần chỉnh” có thể làm số liệu công sửa trông xấu hơn thực tế sử dụng.


Kết luận ngắn trước khi triển khai CVAT:
Với chất lượng nháp hiện tại, FID-006 nên được triển khai theo hướng thận trọng và đo lường trước:

Ưu tiên đo công sửa thật trên tập nhỏ (20–40 khung).
Chỉ giữ nháp cho lớp thực sự tốt trên gold.
Các lớp kém → chuyển NO sớm.
Tập trung làm tốt phần đo lường và chống bias trước khi mở rộng quy mô.