Đúng. Dataset là rủi ro lớn nhất khi tách AutoLine khỏi LineVue — và tôi nghĩ cần thay đổi một điểm trong phương án vừa rồi:
Không nên để AutoLine phụ thuộc lâu dài vào kho dữ liệu của LineVue. Đọc dữ liệu từ LVL chỉ nên là giải pháp chuyển tiếp có kiểm soát, không phải kiến trúc vận hành cuối cùng.

Có thể tách code rất sạch nhưng vẫn còn “dính LineVue” ở dữ liệu, nhãn, split, gold, checkpoint hoặc lịch sử nguồn gốc. Vì vậy, cần tách dữ liệu thành một luồng công việc riêng, trước khi cho AutoLine huấn luyện.
1. Tách dataset thành 3 vùng độc lập

A. Hydro — nguồn công khai
Ứng viên ban đầu
Tải hoặc nhập dữ liệu vào kho riêng của AutoLine, lưu nguồn tải, phiên bản, SHA-256, giấy phép và điều kiện sử dụng. CC BY-NC-SA cần được xem xét theo mục đích sử dụng thực tế; không mặc định phù hợp với sản phẩm thương mại.




B. LineVue — dữ liệu khách hàng
Cách ly mặc định
Không copy sang AutoLine, không đưa vào tập huấn luyện hỗn hợp, không lấy gold hoặc nhãn LineVue làm nhãn Hydro. Chỉ mở quyền sử dụng khi có căn cứ cho phép rõ ràng. Nếu chưa có, AutoLine không được sử dụng nhóm này để train.




C. Năm dataset ngoài
Kiểm tra từng nguồn
Mỗi dataset phải có hồ sơ nguồn gốc và giấy phép riêng. Không coi chúng là dữ liệu tự do chỉ vì đã có sẵn trong LVL.



2. Kho AutoLine phải tự sở hữu dữ liệu của mình
Tôi đề xuất cấu trúc tối thiểu như sau:
D:\AutoLine\
├── datasets\
│   ├── sources\
│   │   ├── hydro\
│   │   └── external\
│   ├── quarantine\
│   │   └── pending_approval\
│   ├── processed\
│   ├── annotations\
│   ├── splits\
│   ├── gold\
│   └── manifests\
├── configs\
│   └── data_sources.yaml
├── src\
│   └── autoline\
└── tests\


quarantine chỉ là vùng cách ly, không phải nơi được phép train. Không đưa dữ liệu LineVue vào đó nếu việc sao chép bản thân dữ liệu chưa được cho phép.

Điều quan trọng hơn cấu trúc thư mục là các quy tắc:
- Không dùng symlink hoặc đường dẫn ngầm tới D:\LineVue_Label trong pipeline AutoLine.
- Mỗi ảnh, nhãn và bản dẫn xuất phải truy được về nguồn gốc.
- Mỗi split và gold phải được tạo riêng cho AutoLine; không mặc định tái sử dụng split/gold của LVL.
- Pipeline chỉ chấp nhận dataset có trạng thái sử dụng hợp lệ trong manifest.
- Thay đổi nguồn, nhãn hoặc phiên bản ontology phải tạo phiên bản dữ liệu mới, không âm thầm ghi đè.
3. Làm sao bảo đảm không còn “dính LineVue”?
Cần phân biệt hai mức:
Mức	Điều kiện đạt
Độc lập kỹ thuật	AutoLine đọc dữ liệu từ kho riêng, không cần truy cập thư mục LVL để chạy pipeline và test.
Độc lập về quyền sử dụng	Mọi dữ liệu, nhãn, checkpoint và dữ liệu dẫn xuất đều có nguồn gốc cùng quyền sử dụng được xác định; không có tài sản LineVue bị đưa vào trái phép.

Chỉ đạt mức đầu chưa đủ. Chép ảnh ra thư mục mới không làm thay đổi quyền sử dụng ảnh; tạo nhãn mới cũng không tự động xóa các hạn chế liên quan đến dữ liệu gốc.
4. Thứ tự nên đổi trong kế hoạch hiện tại
Tôi sẽ điều chỉnh lộ trình theo hướng này:
1. Kiểm kê dataset trước: liệt kê toàn bộ ảnh raw, annotation, gold, split, checkpoint và các bản dẫn xuất; gắn nhãn nguồn gốc.
2. Chốt điều kiện sử dụng: Hydro, LineVue và từng dataset ngoài được xét độc lập.
3. Tạo kho dataset AutoLine riêng: nhập những nguồn đã được duyệt, xác minh SHA-256 và tạo manifest.
4. Tạo split, gold và ontology AutoLine mới.
5. Sau đó mới chuyển pipeline và train.
Như vậy, AutoLine không cần chờ toàn bộ vấn đề của LineVue được giải quyết mới có thể phát triển: có thể xây hệ thống và kiểm thử với dữ liệu được phép sử dụng, trong khi nhóm dữ liệu chưa rõ quyền vẫn bị cách ly.

Điểm tôi muốn nhấn mạnh nhất: đừng lấy D:\LineVue_Label\data\raw làm nguồn dữ liệu vận hành lâu dài cho AutoLine. Hãy dùng LVL làm nguồn tham chiếu chuyển tiếp có kiểm soát, rồi chuyển sang kho dữ liệu độc lập khi đã xác minh quyền sử dụng.