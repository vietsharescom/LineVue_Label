Tư vấn phản biện chuyên sâu LVL-FID-003 v0.1 (DRAFT)

Gold set + CVAT: người gán gold, kiểm, đóng băng, xác nhận GOLD_READY
Câu bạn nhấn mạnh là đúng và là trái tim của toàn bộ Cold Start:
“dựa vào đâu trong gold set này làm chuẩn? đây chính là tập validation”
Gold set không phải tập train, không phải tập chọn prompt, không phải tập tinh chỉnh ngưỡng. Nó là tập validation cố định, bất biến, dùng để chấm mọi model từ bây giờ đến mãi sau (SL1-2 + SL1-b). Mọi thiết kế của FID-003 phải phục vụ đúng mục đích này, không được lệch một ly.
Dưới đây là phản biện thẳng, bám sát đề bài James và các luật tuyệt đối.

1. Đánh giá tổng quan mức độ bám sát đề bài
Điểm mạnh:

Đúng trọng tâm SL1-2: “People label a small set; it is never trained on”.
Có cơ chế đóng băng bằng hash (annotation_hash + dataset_manifest_hash) → rất tốt để bảo vệ tính bất biến.
Chọn khung theo đơn vị độc lập (không theo ảnh lẻ) → đúng D-04 và tránh rò dữ liệu.
Tách rõ nhánh mô phỏng Hydro (không qua CVAT) và nhánh thật (qua CVAT).
Liên kết đúng với FID-002 (GOLD_READY) và FID-005 (hash để chống đổi gold giữa các lần chấm).

Điểm yếu cốt lõi (cần phản biện mạnh):
FID-003 hiện đang tập trung nhiều vào quy trình vận hành (chọn khung → CVAT → nhập → đóng băng), nhưng chưa đủ cứng về bản chất “validation set bất biến”.

Nếu không siết ngay từ đầu, sau này rất dễ xảy ra các hành vi vô tình phá vỡ luật tuyệt đối:

Dùng gold để chọn prompt “tốt hơn”.
Dùng gold để tinh chỉnh ngưỡng “Good enough?”.
Sửa gold sau khi đã có điểm chấm mà không tạo phiên bản mới rõ ràng.
Rò đơn vị độc lập giữa gold và tập train/Stage 1.


2. Phản biện chi tiết theo từng phần quan trọng
2.1. Bản chất Gold set = Validation set cố định
Vấn đề:
FID viết “Gold chỉ để chấm mọi model… không bao giờ dùng để train, chọn prompt hay chọn ngưỡng”.

Nhưng chưa có cơ chế kỹ thuật đủ mạnh để enforce điều này ở mức code.
Phản biện & khuyến nghị bắt buộc:

Gold phải được coi là read-only sau khi đóng băng.
Mọi hàm đọc gold chỉ trả về dữ liệu + hash.
Không tồn tại API nào cho phép “lấy danh sách khung gold để làm gì đó khác ngoài chấm”.
FID-007 (train) và bất kỳ FID nào khác phải nhận danh sách hash ảnh gold để tự kiểm tra rò, chứ không được nhận đường dẫn hay danh sách khung trực tiếp.

Tách rõ hai vai trò nếu chọn ADD-05 (rất khuyến khích duyệt sớm):
gold_role = decision → dùng để quyết “Good enough?” và “giữ model hay không”.
gold_role = holdout → chỉ đọc lúc bàn giao / báo cáo cuối, không bao giờ dùng để ra quyết định trong vòng lặp.
Nếu không tách, sau nhiều vòng Stage 2 gold sẽ dần trở thành tập “đã thấy”, điểm số lạc quan (đúng lo ngại trong ADD-05).
Cỡ gold (OPN-05)

Luật tạm “≥ 5 đơn vị” là mức tối thiểu để báo số, không phải mức đủ để tin cậy.

FID nên ghi rõ: “Dưới 15–20 đơn vị độc lập thì kết luận ‘Good enough?’ chỉ mang tính tham khảo, không được dùng làm căn cứ chính thức”.

2.2. Chọn khung theo đơn vị độc lập
Tốt: Không chia theo ảnh lẻ.
Còn thiếu:

Chưa nói rõ cách xử lý khi một đơn vị độc lập xuất hiện ở nhiều video/lượt chụp (trường hợp Hydro từng bị rò 67% nếu chia theo video).
Chưa có kiểm tra “mọi khung của một đơn vị phải cùng tập” ở mức nghiêm ngặt (T1 mới chỉ nói “không đơn vị nào có khung ở cả gold và ngoài gold” — đúng nhưng chưa đủ mạnh về mặt chứng minh).

Khuyến nghị:

Khi chọn gold, phải xuất ra file gold_units.json chứa danh sách đơn vị + toàn bộ khung thuộc đơn vị đó. File này là bằng chứng bất biến.
2.3. Đóng băng và phiên bản hóa
Đây là phần FID làm tốt nhất về ý tưởng.
Siết thêm:

annotation_hash phải hash toàn bộ nội dung nhãn + mask + class_id + tọa độ đã chuẩn hóa, không chỉ file JSON thô (tránh bị ảnh hưởng bởi thứ tự key hay khoảng trắng).
Mỗi lần sửa gold → bắt buộc tạo v<N+1>, và điểm chấm cũ bị gắn cứng với v<N>. FID-005 đã có T3, nhưng FID-003 phải đảm bảo không bao giờ cho phép “ghi đè” hash cũ.
gold_manifest.json nên chứa:
hash ảnh
hash annotation
danh sách đơn vị
người gán
thời gian đóng băng
definition_version của lớp (để tránh dùng gold của định nghĩa lớp cũ)


2.4. Tích hợp CVAT (Phase 1 một người dùng)
Rủi ro lớn nhất hiện tại (Q2):
LVL không được dùng lại hạ tầng CVAT của Auto_Label nếu chưa được Andy cho phép rõ.

FID đang viết “CVAT tại chỗ”, nhưng chưa có quyết định chính thức về việc dựng instance mới.
Khuyến nghị:

Phase 1: ưu tiên nhánh mô phỏng Hydro trước (đã có nhãn chuyên gia).
Chỉ dựng CVAT riêng khi Andy duyệt Q2 (Docker, dung lượng, bảo mật).
Task CVAT phải gắn class_id + definition_version để sau này kiểm được nhãn có thuộc đúng định nghĩa lớp hay không.

2.5. Nhánh mô phỏng Hydro
Tốt vì cho phép làm ngay mà không phụ thuộc CVAT.
Cần siết:

Phải ghi rõ source: expert_labels_simulation và không được coi đây là gold “người gán trong LVL”.
Khi có dữ liệu LineVue thật, gold Hydro chỉ còn vai trò tham khảo / hiệu chuẩn quy trình, không được dùng để ra quyết định “Good enough?” cho lớp LineVue.


3. Các lỗ hổng nghiêm trọng cần xử lý trước khi APPROVED









































#Lỗ hổngMức độ nguy hiểmCách xử lý bắt buộc1Chưa có cơ chế kỹ thuật chặn việc dùng gold để chọn prompt / ngưỡngCaoMọi hàm đọc gold chỉ phục vụ score.py. Không có API “get_gold_frames_for_other_purpose”2Chưa bắt buộc tách decision / holdoutTrung bình–CaoĐề xuất Andy duyệt ADD-05 ngay3Luật “≥ 5 đơn vị” quá thấp để tin cậyTrung bìnhGhi rõ ngưỡng khuyến nghị (15–20+) và cảnh báo mạnh4CVAT instance chưa được quyết địnhCao (về mặt vận hành)Tách rõ: Phase 1 ưu tiên nhánh mô phỏng; CVAT thật chỉ khi Andy duyệt5Thiếu definition_version của lớp trong goldTrung bìnhBắt buộc ghi vào manifest

4. Khuyến nghị cấu trúc lại FID-003 (hướng tới v0.2)

Mở đầu phải khẳng định mạnh:Gold set là tập validation bất biến của dự án. Mọi model, mọi phiên bản, mọi thời điểm đều bị chấm trên cùng một gold (theo phiên bản). Gold không bao giờ tham gia train, chọn prompt, hay tinh chỉnh ngưỡng.
Nâng cơ chế đóng băng + phiên bản hóa lên thành yêu cầu Must.
Thêm tiêu chí đạt về “không tồn tại đường đọc gold cho mục đích khác ngoài chấm”.
Làm rõ mối quan hệ với FID-005 (hash) và FID-007 (chống rò train).
Tách rõ hai chế độ: Simulation (Hydro) và Production (CVAT + người gán thật).


5. Kết luận phản biện
FID-003 v0.1 đúng hướng nhưng còn ở mức “quy trình vận hành”, chưa đủ cứng về bản chất validation set bất biến — đúng cái bạn gọi là “câu chốt lõi của toàn bộ cold start”.
Nếu không siết ngay từ FID này, các FID sau (đặc biệt FID-005 và FID-007) sẽ rất khó bảo vệ được luật “Gold set scores every model, now and later. It is never used for training.”
Ưu tiên hành động:

Siết cơ chế bất biến + chống lạm dụng gold.
Quyết định rõ về ADD-05 (tách decision/holdout).
Quyết định Q2 (CVAT instance).
Nâng luật cỡ gold từ “tối thiểu 5” thành “tối thiểu + khuyến nghị”.