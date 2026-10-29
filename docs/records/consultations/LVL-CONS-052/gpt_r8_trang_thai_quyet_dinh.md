Bảng này đã đủ để chuyển thành quyết định triển khai, nhưng mục 8 và 10 cần tách rõ phần đã được phép làm với phần còn chờ xác nhận. Tôi đọc các lựa chọn của Andy như sau:
Trạng thái quyết định
#	Nội dung	Trạng thái
1	Chép code chọn lọc theo giai đoạn	Đã đồng ý
2	Đổi namespace lvl → autoline	Đã đồng ý
3	Nhập ảnh gốc vào kho AutoLine riêng, cho phép chép trên 1 GB	Đã đồng ý về phương án; chỉ nhập từng nguồn đã duyệt quyền
4	Mang khung ISO, viết mới nội dung	Đã đồng ý
5	Đóng băng LVL, commit hồ sơ khi Andy xác nhận riêng	Đã đồng ý về nguyên tắc; commit chưa được tự ý thực hiện
6	Cho phép ghi vào D:\AutoLine	Đã cấp quyền trong phạm vi thư mục này
7	project_id = autoline	Đã chốt
8	Điều tra dataset thiếu và nghi trùng	Được giao kiểm tra; không xóa dữ liệu
9	Vai trò dataset AutoLine	Đã duyệt bảng; vẫn tạm dừng gộp train
10	QĐ 36 về quyền dữ liệu LineVue có áp dụng cho AutoLine không	Chưa chốt — cần Andy xác nhận rõ

Hai việc cần giữ nguyên tắc
Mục 8 — Dataset: Claude có thể kiểm kê và so SHA-256 theo chỉ đạo, nhưng không được tự kết luận hai thư mục là cùng dataset chỉ dựa vào tên hoặc hash của một số ảnh. Cần so sánh danh sách file, hash từng ảnh, số lượng, nhãn và cấu trúc thư mục; báo cáo khác biệt trước khi quyết định giữ, nhập hay loại bỏ.

Mục 10 — Quyền dữ liệu LineVue: QĐ 36 ban đầu áp dụng cho LVL không tự động có hiệu lực đối với AutoLine. Cho đến khi Andy xác nhận phạm vi quyền và căn cứ sử dụng, dữ liệu LineVue cần tiếp tục bị cách ly khỏi quy trình train AutoLine.

Một điểm quan trọng: cho phép chép file về mặt thao tác không đồng nghĩa với cho phép sử dụng file để huấn luyện. Hai quyền này cần được ghi nhận riêng.
Việc nên làm tiếp theo
1. Lập hồ sơ quyết định AutoLine, ghi các mục 1–9 theo đúng phạm vi đã thống nhất.
2. Kiểm kê dataset và lập báo cáo SHA-256, không xóa hay sửa nguồn.
3. Giữ mục 10 ở trạng thái PENDING_Andy_approval.
4. Chỉ bắt đầu nhập từng dataset khi đã xác minh điều kiện sử dụng của nguồn đó.
Tôi chưa thực hiện thao tác trên ổ D, chưa kiểm tra hash và chưa ghi quyết định vào repo.