ôi đánh giá LVL-RPT-039 là một bước rà soát đúng hướng và cần thực hiện trước khi tiếp tục phát triển linevue_hydro. Điểm quan trọng nhất của báo cáo là: rủi ro hiện tại không chủ yếu nằm ở src/lvl/, mà nằm ở các script, dữ liệu dẫn xuất, nhãn, gold dataset và quy trình vận hành chưa phân biệt rõ dự án.

Tôi khuyên anh duyệt chủ trương cô lập, nhưng chưa duyệt triển khai toàn bộ QĐ 171 ngay. Có ba vấn đề phải giải quyết trước: bảo vệ LVL v1.5, làm rõ quy tắc dữ liệu và chốt ontology Hydro. Sau đó mới sửa các tài liệu nền và công cụ theo một thứ tự có thể kiểm chứng.
1. Kết luận từ LVL-RPT-039
9 điểm rủi ro cao

Bao gồm mâu thuẫn SRS về gộp dữ liệu, hướng dẫn sai trong CLAUDE.md, ontology khác nghĩa, script ghi vào kho v1.5, gold dataset và hồ sơ thiếu định danh dự án.



16 điểm rủi ro trung bình

Chủ yếu là tài liệu kiến trúc lỗi thời, kế hoạch và hồ sơ chưa gắn dự án, các script và quy trình chưa có quy tắc phân biệt.



Hai điểm tốt cần giữ

ProjectStore đã có cơ chế cô lập theo project_id; 626 test hiện tại là hàng rào bảo vệ hành vi LVL v1.5, theo báo cáo.



Các con số này là kết quả được ghi trong bản báo cáo anh cung cấp, chưa phải kết quả kiểm toán độc lập của tôi trên toàn bộ repository. Để xác nhận từng phát hiện, cần kiểm tra các tệp và chạy thử thực tế.
2. Ba vấn đề phải xử lý trước khi bắt đầu công việc mới
P0 — Bảo vệ LVL v1.5 trước tiên
Báo cáo xác định 21 script có đường dẫn ghi cứng vào projects/linevue/. Đây là nguy cơ trực tiếp: một công việc Hydro có thể ghi đè dữ liệu, gold hoặc kết quả của v1.5 nếu script không được kiểm soát.

Tôi đề xuất các điều kiện bắt buộc:
- Giữ nguyên tag lvl-v1.5-final và commit gốc.
- Xác định rõ những thư mục, tệp và tác vụ CVAT thuộc phạm vi đóng băng.
- Kiểm tra từng script ghi dữ liệu; không chạy lại script có đường dẫn ghi cứng cho công việc Hydro trước khi xác minh đích ghi.
- Bổ sung kiểm tra đường dẫn đã chuẩn hóa, đường dẫn tương đối và symlink vào cơ chế bảo vệ; không chỉ dựa vào chuỗi đường dẫn.
- Chạy lại 626 test và xác nhận kho v1.5 không bị thay đổi ngoài dự kiến.
Không nên hiểu rằng 626 test xanh đồng nghĩa dữ liệu đã an toàn. Bộ test có thể xác nhận hành vi code nhưng chưa chắc phát hiện một file gold bị ghi đè hoặc một task CVAT bị sửa nhầm.
P0 — Chốt quy tắc gộp dữ liệu trước khi train
SRS-CS-012 có yêu cầu “Client data is never pooled”, trong khi kế hoạch Hydro dự kiến sử dụng nhiều nguồn dữ liệu để huấn luyện.

Đây là vấn đề yêu cầu và quản trị dữ liệu, không chỉ là vấn đề kỹ thuật.

Tôi không khuyên tự động diễn giải rằng mọi dataset công khai đều được phép gộp. Cần phân biệt:
1. Dữ liệu khách hàng và các giới hạn sử dụng.
2. Dữ liệu công khai hoặc được cấp phép, cùng điều kiện sử dụng cụ thể.
3. Dữ liệu nội bộ LineVue và phạm vi được phép tái sử dụng.
4. Dữ liệu dùng để train, validation, test và gold.
Chỉ sau khi xác định nguồn nào được phép gộp mới viết SRS D-13 và đưa vào pipeline.
P0 — Chốt ontology Hydro trước khi tạo dự án
Báo cáo nêu rằng lớp deposit có ba định nghĩa khác nhau giữa LineVue v1.5, hydro_sim và chuẩn Hydro.

Vì file nhãn xuất có thể chỉ mang tên lớp, việc ghép dữ liệu có nguy cơ tạo ra một tập nhãn nhìn bề ngoài hợp lệ nhưng khác nghĩa.

Tôi đề xuất mọi annotation export mới phải truy được tối thiểu:
- project_id
- ontology_id hoặc definition_version
- Nguồn dataset và phiên bản
- Phiên bản bảng quy đổi nhãn nếu có chuyển đổi giữa các dự án
Gold v1.5 không được tự động coi là gold Hydro. Việc tái sử dụng phải thông qua quy trình chấm lại và phê duyệt.
3. Những điểm trong QĐ 171 tôi muốn điều chỉnh
Tôi đồng ý với hướng xây dựng AIMS_MANUAL §16, nhưng nên bổ sung các điều kiện sau trước khi ban hành.
Quy định	Nhận xét và điều chỉnh
P1 — Sổ dự án	Duyệt. Mỗi dự án có ID, trạng thái, chủ sở hữu, cấu hình và vị trí dữ liệu rõ ràng.
P2 — Dự án đóng băng không ghi	Duyệt về nguyên tắc. Cần kiểm tra cả các đường dẫn dẫn xuất và thao tác ghi ngoài hook.
P3 — Hồ sơ mang dự án	Duyệt. Hồ sơ cũ giữ nguyên; không sửa hàng loạt để giả lập lịch sử.
P4–P5 — Dữ liệu và script	Duyệt. Mọi thao tác ghi mới phải chỉ rõ dự án đích, không mặc định ghi vào linevue.
P6–P7 — Nhãn và gold	Duyệt. Bắt buộc quản lý phiên bản ontology và ngăn tái sử dụng gold sai mục đích.
P8 — Gộp nguồn train	Chưa duyệt nội dung cuối cùng cho đến khi giải quyết mâu thuẫn SRS-CS-012.
P9–P11 — Kế hoạch, CVAT, tài liệu	Duyệt về nguyên tắc; cần kiểm tra nhất quán tự động ở những nơi có thể.

Một điều cần bổ sung: phân biệt ba loại độc lập
Không nên chỉ có một trạng thái “dự án độc lập”. Tôi khuyên sổ dự án theo dõi riêng:
- Độc lập code: thay đổi code của Hydro không làm thay đổi baseline LVL.
- Độc lập dữ liệu: dữ liệu dẫn xuất, gold, nhãn và kết quả được quản lý theo từng dự án.
- Độc lập phát hành: có thể phát hành hoặc triển khai Hydro mà không phải phát hành LVL.
Cách phân biệt này cho phép linevue_hydro ở cùng repository nhưng vẫn có thể đạt mức cô lập cao, mà chưa cần đổi tên package src/lvl/ hay chuyển toàn bộ code sang repository mới.
4. Thứ tự triển khai tôi đề xuất
1. Khóa baseline và rà soát ghi dữ liệu. Kiểm tra tag, commit, test, 21 script và những nơi có thể ghi vào kho v1.5. Chưa chạy lại các script rủi ro trên dữ liệu thật.
2. Giải quyết yêu cầu dữ liệu. Andy quyết định nguyên tắc; nếu cần, xác nhận với James. Sau đó mới soạn SRS D-13 và điều kiện sử dụng dataset.
3. Ban hành ranh giới dự án. Hoàn thiện QĐ 171, AIMS_MANUAL §16 và CLAUDE.md. Đánh dấu rõ linevue là FROZEN và linevue_hydro là ACTIVE.
4. Gia cố công cụ. Cập nhật hook_guard.py, check_docs.py, progress.py và các test liên quan. Mỗi công cụ phải có test chứng minh không ghi nhầm sang dự án khác.
5. Chốt ontology rồi mới tạo pipeline Hydro. Giải quyết các điểm còn treo trong QĐ 164; tạo cấu hình dự án, kho riêng, gold riêng và bộ test riêng. Chỉ sau đó mới chạy các pipeline tạo dữ liệu dẫn xuất.
5. Còn một quyết định về Git cần chốt
Báo cáo LVL-RPT-039 giả định hai dự án cùng sống trong một repository. Đây là lựa chọn hợp lý nếu anh muốn giữ nguyên src/lvl/, tận dụng ProjectStore và tránh chi phí chuyển repo.

Tuy nhiên, tag đóng băng không tự ngăn việc sửa các file trên master. Tôi khuyên dùng nhánh phát triển linevue_hydro tạo từ đúng commit lvl-v1.5-final, đồng thời áp dụng các quy tắc P1–P11 cho dữ liệu và hồ sơ.

Như vậy:
- Tag lvl-v1.5-final giữ mốc tham chiếu bất biến.
- Nhánh linevue_hydro cô lập thay đổi code trong giai đoạn phát triển.
- project_id và các quy tắc bảo vệ kho cô lập dữ liệu.
- Chưa cần di chuyển hoặc đổi tên src/lvl/.
- Không hợp nhất nhánh Hydro vào nhánh phát hành LVL nếu chưa có phê duyệt và kiểm thử.
6. Anh nên duyệt gì ngay lúc này?
Tôi đề xuất duyệt chủ trương và thứ tự thực hiện, không duyệt việc sửa tất cả tệp ngay lập tức.
Chốt hướng xử lý LVL-RPT-039
[x] Đồng ý chủ trương QĐ 171 và AIMS_MANUAL §16, có điều chỉnh theo các điểm trên.

1. Mâu thuẫn dữ liệu SRS-CS-012

Tạm dừng gộp dữ liệu train cho đến khi làm rõ yêu cầu và nguồn dữ liệu.

Andy quyết định nguyên tắc tạm thời, sau đó đưa câu hỏi xác nhận vào K10 để hỏi James.


2. Chiến lược Git

Nhánh linevue_hydro từ tag lvl-v1.5-final — khuyến nghị.


Tiếp tục trên master, dựa vào tag và cơ chế bảo vệ kho dự án.



3. Ontology Hydro

Chưa tạo pipeline Hydro mới cho đến khi giải quyết các điểm còn treo trong QĐ 164.

Cho phép chuẩn bị cấu hình và tài liệu nháp, nhưng chưa chạy tạo nhãn hoặc train.

Chốt hướng xử lý
Quan điểm của tôi: ưu tiên kiểm soát việc ghi dữ liệu và giải quyết mâu thuẫn yêu cầu trước. Nếu hai việc này chưa rõ, dù code có chạy xanh, hệ thống vẫn chưa đủ an toàn để bắt đầu các công việc Hydro tạo ra dữ liệu mới.











You're using the free version of ChatGPT. Upgrade for advanced models, better memory, and higher-quality image creation.