1. Ưu tiên: Pipeline trước, ở lại
Chọn: Pipeline trước, chưa tách repo ngay

- Giữ nguyên mốc lvl-v1.5-final.
- Tiếp tục cải thiện pipeline trên nhánh phát triển riêng.
- Không di chuyển src/lvl/ hoặc đổi package Python trong giai đoạn này.
- Tách dữ liệu, cấu hình nhãn Hydro và model theo ranh giới rõ ràng.
- Chỉ tách AutoLine thành repo độc lập khi nhu cầu phát hành riêng đủ rõ.

Lý do: giảm rủi ro kỹ thuật, giữ lịch sử Git và tập trung nguồn lực vào chất lượng nhận diện cable trước.
2. Tên dự án mới: linevue_hydro
Chọn: linevue_hydro

Tên này phù hợp hơn với giai đoạn hiện tại vì đây là nhánh phát triển pipeline theo chuẩn Hydro trên nền tảng LineVue, chưa phải một sản phẩm đã tách hoàn toàn.
Thành phần	Tên đề xuất
Dự án gốc	LineVue_Label
Mốc bảo vệ	lvl-v1.5-final
Hướng phát triển mới	linevue_hydro
Package Python tạm thời	lvl
Sản phẩm độc lập trong tương lai	AutoLine

Tên AutoLine vẫn được giữ làm định hướng sản phẩm tương lai. Chưa cần dùng tên này cho dự án đang phát triển nếu việc đó khiến phạm vi sản phẩm và kiến trúc bị hiểu là đã độc lập.
3. Quy tắc quan trọng
Ở lại để phát triển không có nghĩa là sửa trực tiếp phiên bản đã đóng băng.

Tôi đề xuất tạo nhánh phát triển mới từ mốc đã xác nhận, tách cấu hình Hydro khỏi cấu hình LVL v1.5, và có bộ test xác nhận rằng những thay đổi mới không làm hỏng baseline cũ. Tên linevue_hydro trước mắt là tên dự án/nhánh công việc, không bắt buộc phải đổi tên package Python.

Khi pipeline Hydro đã có gold dataset, model và kết quả đánh giá đủ ổn định, ta đánh giá lại việc tách AutoLine thành repo và sản phẩm độc lập.

Kết luận: Pipeline trước, ở lại; tên hướng phát triển mới là linevue_hydro; giữ AutoLine cho giai đoạn sản phẩm độc lập.