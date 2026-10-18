Phản biện thiết kế + Trả lời 10 câu hỏi + Khuyến nghị cuối

1. Phản biện thiết kế §1.3























































Điểm thiết kếĐánh giáNhận xét & Đề xuất sửa1. Vị trí bước kiểm nhãn (sau chia tập, trước dựng bộ nhớ)ĐúngRất tốt. Đặt sau khi đã khóa hold/đề thi là bắt buộc để tránh rò.2. Phạm vi chỉ train_fit + train_devĐúngGiữ nguyên. Không được chạm hold.3. Quét bằng 3 model khác họ + out-of-foldĐúng, hơi thừa3 model là hợp lý. Out-of-fold theo lượt là cần thiết. Nên khóa rõ: chỉ dùng điểm out-of-fold, không dùng điểm in-fold.4. Điểm nghi ngờ = trung bình thứ hạng + ưu tiên cặp gần trùngĐúngTrung bình thứ hạng tốt hơn trung bình điểm thô (vì thang điểm khác nhau). Cặp gần trùng khác nhãn là tín hiệu mạnh, nên ưu tiên cao.5. 4 nhóm ưu tiênĐúngLogic rõ. Nhóm 2 (đồng thuận ngược) phải xem trước nhất.6. Người xem: đợt 50, xen 10% mù, không hiện điểm, quyết định Keep/Move/UncertainĐúngRất tốt. Việc bắt buộc khoanh vị trí khi Keep anomaly là điểm mạnh (tạo luôn tập chấm vị trí).7. Đầu ra tách rõ (tập đã kiểm / Gold / tập ca biên)Đúng nhưng còn thiếuThiếu quy tắc lấy mẫu Gold rõ ràng hơn (xem câu 4). Nên thêm: Gold phải có đủ đại diện ca biên và lượt.Lặp vòng (bộ nhớ sạch hơn → quét lại)Rủi roNguy cơ thiên lệch vòng 2 trở đi (model nhìn thấy quyết định người ở vòng 1). Nên giới hạn tối đa 2 vòng, và vòng 2 chỉ quét lại nhóm 2+3.Không tự đổi nhãnĐúng tuyệt đốiGiữ nguyên. Chỉ ghi quyết định người.
Tóm tắt phản biện §1.3:

Thiết kế nhìn chung đúng hướng và chuyên nghiệp. Điểm mạnh lớn nhất là làm sạch bộ nhớ good + tạo tập ca biên + tạo tập chấm vị trí ngay trong quá trình kiểm.
Rủi ro chính còn lại:

Thiên lệch xác nhận (confirmation bias) nếu người xem biết mình đang xem “nhóm nghi”. → Đã giảm bằng mẫu mù 10%, nhưng nên tăng lên 15–20% ở đợt đầu.
Gold vẫn có thể hơi lạc quan nếu lấy quá nhiều từ nhóm đồng thuận. → Phải phân tầng mạnh.

Sửa đề xuất trước khi chạy:

Tăng tỉ lệ mẫu mù lên 15% ở 2 đợt đầu.
Giới hạn tối đa 2 vòng quét.
Quy tắc lấy mẫu Gold phải khóa trước (xem câu 4).
Ghi rõ: mọi chỉ số cuối cùng trên hold chỉ dùng nhãn gốc (không dùng nhãn đã kiểm).


2. Trả lời 10 câu hỏi (§1.6)
Câu 1 – Confident Learning / Cleanlab với normal-reference detector

Trả lời ngắn: Áp dụng được một phần, nhưng không trực tiếp.

Lý do: Cleanlab gốc cần xác suất lớp (Northcutt et al., 2021). Detector normal-reference chỉ cho điểm bất thường. Có thể chuyển điểm thành pseudo-probability bằng ranking trong lượt hoặc fit một bộ phân lớp phụ (logistic trên điểm + đặc trưng đơn giản) rồi mới chạy confident learning.

Nguồn: Northcutt et al., “Confident Learning: Estimating Uncertainty in Dataset Labels”, JAIR 2021; Cleanlab docs (cleanlab.ai).

Mức chắc: Trung bình (cách chuyển đổi điểm → xác suất chưa có chuẩn công nghiệp).
Câu 2 – Gộp 3 detector

Trả lời ngắn: Trung bình thứ hạng là lựa chọn an toàn nhất hiện tại.

Lý do: Thang điểm của Qwen-kNN, DINOv2, AnomalyCLIP, PatchCore khác nhau hoàn toàn → trung bình điểm thô sai. Bỏ phiếu cứng dễ mất tín hiệu yếu. “Đồng thuận” nên định nghĩa bằng thứ hạng cao/thấp cùng chiều (ví dụ cả 3 nằm trong top 20% hoặc bottom 20% trong lượt), không dùng ngưỡng tuyệt đối.

Nguồn: Rank aggregation trong anomaly detection (xem các bài ensemble AD 2022–2024, ví dụ “Ensemble of Anomaly Detectors”).

Mức chắc: Cao.
Câu 3 – Chuẩn hoá điểm theo lượt

Trả lời ngắn: Nên dùng phân vị trong lượt khi lượt có đủ good.

Lý do: AUROC trong lượt đã chứng minh tín hiệu lượt rất mạnh (0,843). Xếp hạng toàn cục sẽ bị chi phối bởi lượt. Rủi ro: lượt chỉ có 1 nhãn không chuẩn hoá được → phải xử lý riêng (để điểm gốc hoặc loại khỏi xếp hạng nghi).

Nguồn: Thực hành chuẩn trong time-series / batch anomaly detection.

Mức chắc: Cao.
Câu 4 – Lấy mẫu Gold không thiên lệch

Trả lời ngắn: Phân tầng theo (lượt × nhóm ưu tiên 1–4 × ca biên).

Cỡ mẫu kiểm ngẫu nhiên: với tỉ lệ lọt kỳ vọng 5–10%, muốn khoảng tin cậy ±3% thì cần khoảng 150–250 ảnh ngẫu nhiên (công thức tỷ lệ nhị thức).

Nguồn: Cochran sampling formula; thực hành label auditing trong industry.

Mức chắc: Trung bình–Cao.
Câu 5 – Tập ca biên

Trả lời ngắn: Có khái niệm “hard / ambiguous samples” trong literature, nhưng chưa có benchmark chuẩn cho anomaly detection công nghiệp.

Chỉ số nên báo: (1) tỉ lệ đồng thuận người–model, (2) FPR @ TPR cố định trên tập ca biên, (3) AUROC riêng trên tập ca biên.

Nguồn: Các bài về “ambiguous samples” trong medical imaging và industrial inspection (2022–2025).

Mức chắc: Trung bình.
Câu 6 – Rủi ro rò / thiên lệch còn lại

Trả lời ngắn: Rủi ro chính là người xem bị ảnh hưởng bởi thứ tự xếp hạng (dù không hiện điểm).

Ước nhiễu nhãn trên hold bằng mẫu người xem mù (không sửa) là ý tưởng tốt và nên làm (20–30 ảnh).

Mức chắc: Cao.
Câu 7 – Xung đột với quy tắc gốc

Trả lời ngắn: Không mâu thuẫn nghiêm trọng nếu giữ đúng các ràng buộc đã nêu.

(a) Gold không train → OK nếu tách riêng.
(b) AUROC trong lượt → OK, vẫn dùng được trên nhãn đã kiểm.
(c) Chia theo nhóm vật lý → OK.
(d) Vòng 2 stage → OK, vì bước này chỉ làm sạch dữ liệu trước Stage 1.
Sửa: Chỉ cần ghi rõ trong FID rằng bước này nằm trước Stage 1 và không thay đổi luồng chính.

Câu 8 – Thứ tự triển khai trên 6 GB

Trả lời ngắn:

Chạy 3 detector out-of-fold trên train_fit + train_dev (ưu tiên DINOv2 cả khung + AnomalyCLIP).
Xếp hạng nghi ngờ + tạo 4 nhóm.
Người xem đợt đầu 50–100 ảnh (ưu tiên nhóm 2).
Cập nhật bộ nhớ good → quét lại 1 lần.
Lấy mẫu Gold + tập ca biên.
Lợi sớm nhất nằm ở việc làm sạch bộ nhớ good.

Câu 9 – Hướng 2 (thay VLM ở bước tìm)

Trả lời ngắn: Cần bằng chứng đầu-cuối trên cùng tập chấm vị trí: pointing hit + FP + thời gian người sửa.

Tiền lệ: Có một số pipeline công nghiệp kết hợp anomaly detector + SAM (2024–2025), nhưng ít công bố kết hợp thêm VLM đặt tên.

Mức chắc: Trung bình (tiền lệ còn mỏng).
Câu 10 – Chọn cấu hình tìm lỗi khi chưa có vùng khoanh

Trả lời ngắn: Chọn tạm theo AUROC trong lượt + FP, rồi xác nhận vị trí sau.

Rủi ro của cách này: có thể chọn cấu hình tốt về điểm ảnh nhưng kém về vị trí.

Rủi ro của cách chờ: chậm tiến độ rất nhiều.

Khuyến nghị: Chọn tạm 1–2 cấu hình tốt nhất, chạy song song việc khoanh, rồi xác nhận lại.

3. Khuyến nghị cuối
Duyệt thiết kế để chạy, với 4 điều kiện nhỏ trước khi bắt đầu:

Tăng tỉ lệ mẫu mù lên 15% ở 2 đợt đầu.
Khóa quy tắc lấy mẫu Gold (phân tầng lượt × nhóm ưu tiên × ca biên) trước khi người xem bắt đầu.
Giới hạn tối đa 2 vòng quét.
Mọi chỉ số cuối trên hold chỉ báo theo nhãn gốc.

Thứ tự làm đề xuất:

Chạy 3 detector out-of-fold (DINOv2 cả khung + AnomalyCLIP + PatchCore/Qwen ×2).
Tạo danh sách nghi ngờ + 4 nhóm.
Người xem đợt 1 (ưu tiên nhóm đồng thuận ngược).
Cập nhật bộ nhớ good → quét lại nhanh.
Lấy mẫu Gold + tập ca biên + tập chấm vị trí.
Mới quay lại chọn cấu hình tìm lỗi cuối cùng trên tập đã có vùng khoanh.

Thiết kế này phục vụ đúng mục tiêu quan trọng nhất hiện tại: làm sạch bộ nhớ good và tạo Gold + tập ca biên đáng tin, mà không phá vỡ pipeline và các tập đánh giá đã khóa.