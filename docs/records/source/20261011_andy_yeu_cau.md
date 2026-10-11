# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-11
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat phiên 2026-10-10 / 11 (LVL-SES-20261010-03 và phiên tiếp), không sửa câu chữ; chỉ thêm tiêu đề mục và ngày. Thứ tự: cũ → mới. Câu nào sau thay câu trước thì câu sau có hiệu lực.

## 1. Nguồn của dự án
- "tất cả phải dựa vào đây "D:\LineVue_Label\docs\records\source"" · "ngay từ lúc này"
- "Tôi nhắc lại. trước đây auto lable là dự án nháp thử nghiệm dán nhãn tự động và dùng dataset cable từ hydro cung cấp. dự án đã thử nghiệm có kết quả đang nằm ở "D:\Auto_Label". Nay là dự án mới "D:\LineVue_Label\docs\records\source\20261009_james_slides\all.jpg" . Slide này là trích từ hình ảnh họp với trưởng dự án. Tôi có mô tả trong file này theo hiểu biết của tôi "D:\LineVue_Label\docs\records\source\PIPELINE LINEVUE.md". Và sau đó claude của dự án auto lable đã viết lại đề bài và tạo ra thư mục dự án LineVue NÀY. tôi andy yêu cầu bạn, caude phiên này HÃY ĐỌC LẠI RẤT KỸ VÀ BÁO CÁO CHO TÔI BIẾT CLAUDE ĐÃ HIỂU GÌ VÀ SẼ LÀM GÌ NGAY TỪ ĐẦU."
- "andy mô tả theo hiểu biết co thể sai. họ khg nói 1-2k ảnh. hãy bám vào đề bài mới. andy mô tả chỉ tham khảo."

## 2. Làm lại từ đầu
- "Claude viết nhiều tài liệu chưa đúng. bị lẫn qua hydro nhiều quá. Phải đọc lại đề bài sửa cho đúng. các tài liệu hệ thống ngay từ đầu."
- "làm lại từ đầu xoá hết những phần của claude từ auto lable thiết kế trên dự án này. Làm mới hoàn toàn để không bị nhiễm confused sau này"
- "tôi cần làm lại sạch từ đầu theo như hiểu biết của claude mới nhất này. tôi không muốn nhiễm hay bị misunderstood lần nữa"

## 3. Hydro, dữ liệu, code, Stage 1
- "hydro là dự án thử nghiệm do hydro dataset có chuẩn từ chuyên gia và thử nghiệm các mô hình. nên chỉ dùng làm tham khảo khi cần (b) chỉ làm dataset thử khi chưa có dữ liệu LineVue. theo yêu cầu mới thử nghiệm trên các model và yêu cầu datset tổng quát khác khó hơn."
- "chưa có dataset nên có thể copy từ hydro dataset hoặc cần thì lấy dataset mới cùng loại cable "D:\Auto_Label\data\raw"."
- "làm mới vì model khác như qwen families. trước đây đã từng thử qwen nhưng có thể chưa thử nghiệm sâu. nên làm mới."
- "stage 1 claude khải sát và đề xuất."
- "LVL không được dựa vào Hydro để thiết kế khuôn. Hydro chỉ là mô phỏng. Đơn vị độc lập của khách thật phải hỏi khách (OPN‑08), và nếu khách không trả lời thì dùng mức chặt nhất dữ liệu cho phép. SRS phải sửa để bỏ Table S1 và anomaly_id."

## 4. Khách thật, chuẩn lớp
- "Q‑06 và OPN‑08 phải thêm vào FID‑001 và SRS v1.1 vì khách LineVue thật không có anomaly_id và không có thang mức độ như Hydro."
- "theo đề bài mới thì chỉ đề cập đến gold set mà không thấy nói phải có table s1 hay technicla specification. vậy đưa table s1 cá tiêu chí của hydro vào liệu có khả thi và mục đích gì"
- "Q‑02: "distinguish_from" phải để TBD. Lý do: Table S1 không có; khách thật chưa có; FID‑001 không được suy luận; phân biệt lớp phải dựa trên số đo và ảnh thật ở G0_TRIAL."
- "Q‑04 — Ngưỡng good‑enough theo lớp làm gì Good‑enough phụ thuộc khách thật. Good‑enough phụ thuộc số đo thật trên gold-dev. Đề bài mới của James không yêu cầu ngưỡng good‑enough."
- (định dạng cấu hình) "Lý do: đồng nhất với CAL, hỗ trợ comment, phù hợp cấu hình nhiều lớp, phù hợp tài liệu ISO. Điều kiện: phải kiểm soát rủi ro YAML bằng test canary + licence gate + check-docs."
