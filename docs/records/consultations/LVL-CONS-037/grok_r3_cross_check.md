Cross-check cuối — LVL-FID-008 v1.2 DRAFT
Chấp thuận có điều kiện
Tôi đã đối chiếu file mới LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG(1).md với những vấn đề đã phản biện ở vòng trước.

Kết luận: Bản mới đã tiếp thu phần lớn các phản biện quan trọng. Tôi không thấy lý do phải thiết kế lại kiến trúc FID-008. Tuy nhiên, còn 4 điểm cần sửa hoặc làm rõ trước khi coi đặc tả là hoàn chỉnh, trong đó có 2 điểm có thể ảnh hưởng trực tiếp đến tính hợp lệ của EXP-041.

Đây là review đặc tả tài liệu, chưa phải xác nhận code hoặc kết quả chạy thực tế.
1. Những vấn đề đã được giải quyết
Phản biện trước	Đối chiếu bản mới	Đánh giá
CONFIG_LOCKED không chứng minh độc lập	Đã bổ sung exposed và phân biệt khoá với đạt	Đạt ở mức thiết kế
Thiếu mẫu số khi chấm	Đã bổ sung mẫu số, Hungarian 1–1 và box bị lọc oan	Đạt
Lọc/NMS làm mất truy vết	Đã có merged_from	Đạt
GP5 thiếu xử lý bằng chứng yếu	Đã có PASS / FAIL / INCONCLUSIVE theo KTC	Đạt có điều kiện
Gold hỗ trợ bởi máy có thiên lệch	Đã ghi người duyệt thấy gì, nguồn ứng viên, Q18	Đạt có điều kiện
Audit 5 ảnh quá hẹp	Đã mở thành bộ cố định 5–7 ảnh, gồm sát mép và nhiều vết	Đạt
Huỷ run làm mất bằng chứng	Đã giữ log, hash và phân biệt 4 kết quả run	Đạt
Model dự phòng đổi ngầm	Đã chặn đổi 4B → 2B và yêu cầu cấu hình mới	Đạt
Các thay đổi này đã xuất hiện trực tiếp trong §3.10 và P25–P27, không chỉ trong lịch sử phiên bản.
2. Bốn điểm còn lại
P0-A. gold_final đang có nguy cơ trở thành tập chọn model
§3.10a cho phép đánh giá gold_final một lần cho mỗi cấu hình đã khoá, rồi tạo CONFIG_LOCKED mới sau khi xem kết quả.

Cách này có thể truy vết được, nhưng nếu dùng kết quả của cấu hình trước để chọn cấu hình sau thì gold_final đã trở thành dữ liệu phát triển.

Cần sửa: Quy định rằng gold_final chỉ được dùng để đánh giá cấu hình được lựa chọn trước; nếu tiếp tục tối ưu dựa trên kết quả đó, phải hạ mức tuyên bố độc lập của tập này. CONFIG_LOCKED mới không khôi phục tính độc lập.

Đây là vấn đề nghiêm trọng nhất còn lại.
P0-B. Cổng keep cần phân biệt đánh giá cuối và lựa chọn model
Trong §3.10a, gold_dev bị chặn khi keep (trừ pilot), còn gold_final được dùng cho ô 16.

Điều này tạo ra một vấn đề: nếu ô 16 dùng để chọn giữa nhiều model hoặc cấu hình, thì dùng gold_final cho lựa chọn đó sẽ làm mất vai trò final evaluation.

Đề nghị phân biệt:
- keep_candidate: quyết định phát triển dựa trên gold_dev.
- final_evaluate: kiểm tra cấu hình đã khoá trên gold_final.
- Quyết định triển khai của Andy có thể tham khảo final evaluation, nhưng không được âm thầm biến nó thành vòng tối ưu tiếp theo.
Không nhất thiết thêm trạng thái vào FID-002; có thể thực hiện bằng loại quyết định và basis trong sổ.
P1-C. Phễu 5 tầng chưa hoàn toàn là phễu lồng nhau
§3.10d mô tả chuỗi tìm vùng → box đúng → mask đúng → lớp đúng → người chấp nhận.

Nhưng E10 là chỉ số precision/recall/F1 có xét lớp, không tự động là tập con của các mask đạt IoU ≥0,5. Một box có thể đúng lớp nhưng mask sai, hoặc mask tốt nhưng lớp sai.

Cần sửa: Nếu muốn báo “số còn lại / số vào” ở từng tầng, phải định nghĩa điều kiện tích luỹ trên cùng tập prediction–GT đã ghép. Đồng thời báo E10 độc lập như một metric tổng thể.

Nếu không, tỷ lệ chuyển đổi giữa các tầng sẽ gây hiểu nhầm.
P1-D. P21 không còn khớp hoàn toàn với §3.10e
§3.10e đã đổi audit thành bộ cố định 5–7 ảnh, nhưng P21 vẫn ghi audit sinh 5 hình.

Đây là lỗi nhất quán nhỏ nhưng dễ gây test sai.

Sửa P21 thành: audit sinh đầy đủ hình cho số ảnh trong manifest cố định, kiểm các ca vết nhỏ, vết lớn, Good, sát mép và nhiều vết; test cộng sai lệch 5 px phải bị chặn.
3. Các quyết định Q11–Q19
Tôi ủng hộ phương án triển khai hai bước ở Q19:
Bước 1 — Code và test kỹ thuật

Cho phép triển khai §3.10 và test P17–P27 sau khi v1.2 được duyệt. Không chạy GPU chính thức, không sử dụng hold.



Bước 2 — EXP-041 chính thức

Chỉ chạy khi vai trò dữ liệu, Q17, Q18, README EXP-041 và các cổng K5/K6/K9 được xác nhận.



Đối với Q17, tôi nghiêng về phương án (a) tách hold theo đơn vị độc lập, với điều kiện kiểm tra lịch sử tiếp xúc và không để các đơn vị liên quan xuất hiện ở cả hai phía.

Đối với Q18, chọn không dùng chính cấu hình đang được chấm để tạo ứng viên gold. Tuy nhiên, vẫn cần kiểm tra các nguồn ứng viên khác có liên quan đến cấu hình đó hay không.
4. Kết luận phê duyệt
Phạm vi	Quyết định đề xuất
Kiến trúc FID-008 v1.2	APPROVE có điều kiện
§3.10 kỹ thuật và P17–P27	APPROVE TO CODE sau khi duyệt
EXP-041 GPU	HOLD đến khi giải quyết cổng dữ liệu
Tuyên bố chất lượng model	Chưa đủ bằng chứng
Thay đổi FID-002	Không cần
Tôi đề nghị sửa 4 điểm trên, không mở thêm vòng thiết kế lớn. Bản v1.2 đã đủ trưởng thành để chuyển sang kiểm thử triển khai có kiểm soát. Phần cần bảo vệ chặt nhất bây giờ là tính độc lập của gold_final và ý nghĩa của quyết định keep, chứ không phải bổ sung thêm model hay thêm chỉ số.