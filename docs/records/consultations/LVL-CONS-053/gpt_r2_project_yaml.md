Tệp project.yaml này rất quan trọng cho việc rà soát LVL-RPT-039. Đối chiếu trực tiếp nội dung anh cung cấp, tôi thấy một điểm cần nhấn mạnh:

Không nên sao chép nguyên configs/projects/linevue.project.yaml thành cấu hình linevue_hydro. File này chứa các quyết định, đường dẫn dữ liệu, ontology, gold và thiết lập đánh giá riêng của LineVue v1.5. Một số phần có thể tái sử dụng, nhưng phải phân biệt rõ cấu hình dùng chung với cấu hình riêng của từng dự án.
1. Những điểm trộn lẫn hoặc có nguy cơ gây nhầm trong project.yaml
P0 — Ontology có nhiều trục phiên bản

File có ontology_version: "1.5", class_card.version: "2.1", và các definition_version riêng cho từng lớp, chẳng hạn deposit: 3, other: 4.

Đây có thể là các trục phiên bản hợp lệ, nhưng phải quy định rõ mỗi trục biểu thị điều gì. Không được coi definition_version: 3 của deposit trong LineVue đồng nghĩa với định nghĩa deposit phiên bản 3 của Hydro.



P0 — Bản đồ quy đổi nhãn chưa tự mô tả đầy đủ nguồn và đích

class_map_v1_to_v2 chứa các ánh xạ từ nhãn cũ sang ontology hiện tại. Các trường như ontology_map_1_0_to_1_1 và ontology_map_to_1_2 cũng có phạm vi riêng.

Khi có thêm Hydro, tên bản đồ dạng v1_to_v2 không đủ để nhận biết chắc chắn ontology nguồn, ontology đích và dự án áp dụng.



P0 — Gold và Stage 2 gắn cứng với LineVue

stage2.gold_file trỏ đến projects/linevue/data/splits/igold_v1.json. Cùng phần này còn có hash, quy tắc đọc gold, các lớp chính và thiết lập giám sát.

Không được tái sử dụng nguyên cấu hình này để đánh giá Hydro. Gold, kết quả đánh giá và quyết định giữ model phải có phạm vi dự án rõ ràng.



P1 — Đường dẫn dữ liệu mang ngữ nghĩa LineVue

data_dir: data/clean/LineVue_v1, raw_dir: data/raw/LineVue data và nhiều anchors_source tham chiếu trực tiếp đến projects/linevue/ hoặc runs/LVL-EXP-040.

Đây là các tham chiếu hợp lý cho LineVue hiện tại, nhưng không nên để cấu hình Hydro kế thừa rồi ghi kết quả vào những vị trí này.



P1 — Trạng thái Class Card chưa phải phê duyệt cuối

class_card.status: provisional và approved_by: null.

Cần giữ nguyên trạng thái này khi diễn giải cấu hình. Không được tự coi ontology đã được phê duyệt cuối chỉ vì ontology_locked có ngày khóa.



2. Ba điểm cần đưa vào danh sách kiểm soát trước khi chạy Hydro
Phát hiện trong file	Quy tắc cần áp dụng
model_licences ghi allowed_for_client: false	Không mặc định đưa model hoặc weights này vào sản phẩm bàn giao khách hàng. Phải xác minh lại phạm vi giấy phép trước khi thương mại hóa.
split dùng physical_unit_id, inspection_14, salt và tỷ lệ chia riêng	Không sao chép split của LineVue sang Hydro. Phải định nghĩa split và kiểm tra rò rỉ dữ liệu cho Hydro riêng.
stage2.main_classes: [crushed, long_scratch, mold, deposit]	Đây là tập lớp chính của Stage 2 LineVue trong file hiện tại, không tự động là tập lớp chính của Hydro.

Một chi tiết nữa: good_pool, no_run_frame_pool, good_hold_frac, holdout_domain và các thông số Stage 2 đều có thể ảnh hưởng đến kết quả đánh giá. Chúng phải được coi là cấu hình có phiên bản, không phải các giá trị mặc định dùng chung cho mọi dự án.
3. Riêng vấn đề dữ liệu khách hàng
Trong comment đầu file, cấu hình ghi dữ liệu LineVue ở data/raw/LineVue data, ngoài Git, và dẫn chiếu QĐ 36 / #533 về việc được sử dụng.

Điều này chưa đủ để kết luận mâu thuẫn với SRS-CS-012. Cần phân biệt phạm vi được phép sử dụng dữ liệu LineVue trong chính dự án LineVue với việc kết hợp dữ liệu giữa các khách hàng hoặc dự án.

Vì vậy, tôi đề xuất chưa thay đổi quyền sử dụng dữ liệu dựa trên riêng file này. Hãy đối chiếu QĐ 36, SRS-CS-012 và các quyết định về Hydro trước khi cho phép bất kỳ luồng train kết hợp nào.
4. Cách tổ chức cấu hình mà không phải di chuyển src/lvl/
Tôi đề xuất duy trì package Python hiện tại, nhưng tạo cấu hình dự án mới với định danh rõ ràng:
LineVue v1.5 — giữ nguyên

configs/projects/linevue.project.yaml · dữ liệu, ontology, gold và split hiện tại.

LineVue Hydro — cấu hình riêng

configs/projects/linevue_hydro.project.yaml · ontology được duyệt riêng, kho dẫn xuất riêng, gold riêng, split riêng và hồ sơ thí nghiệm riêng.

Code lõi — tái sử dụng có kiểm soát

src/lvl/ tiếp tục dùng chung khi phù hợp; mọi thao tác đọc/ghi phải tôn trọng project_id và không ghi vào tài nguyên thuộc dự án đóng băng.

Tên file cấu hình ở trên là đề xuất theo cấu trúc đang được mô tả, không phải xác nhận rằng file Hydro đã tồn tại.
5. Tôi khuyên thực hiện ngay bước nào?
Trước khi sửa hệ thống, hãy lập một bảng đối chiếu giữa cấu hình LineVue hiện tại và cấu hình Hydro dự kiến. Mỗi trường cần được xếp vào một trong ba nhóm:
- Dùng chung: logic xử lý và kiểm tra có thể dùng lại.
- Bắt buộc riêng: ontology, gold, split, dữ liệu dẫn xuất, kết quả đánh giá và trạng thái phê duyệt.
- Chưa được phép quyết định: quy tắc gộp nguồn dữ liệu, các lớp Hydro còn treo và những model có điều kiện giấy phép chưa rõ.
Sau khi hoàn thành bảng đó, mới tạo linevue_hydro.project.yaml và viết test ngăn cấu hình Hydro tham chiếu nhầm gold hoặc ghi vào kho LineVue.

Giới hạn xác minh: Tôi mới đối chiếu được nội dung project.yaml anh dán với các rủi ro trong LVL-RPT-039. Chưa có bằng chứng trực tiếp từ mã nguồn hiện hành để xác nhận ProjectStore, hook_guard.py và các script thực thi đã bảo vệ đầy đủ các trường hợp này. Vì vậy, chưa nên tuyên bố hệ thống đã an toàn chỉ từ cấu hình.