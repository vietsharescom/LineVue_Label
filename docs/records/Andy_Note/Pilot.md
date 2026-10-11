Những điểm FID‑003 làm rất đúng (nên giữ nguyên)
Gold chỉ để chấm, không train

“Gold chỉ để chấm mọi model, bây giờ và sau này (SL1-b), không bao giờ dùng để train, chọn prompt hay chọn ngưỡng”
Đây là trụ cột: gold = chuẩn đánh giá, không bị “nhiễm” bởi training. Đúng slide 1 ô 2.

Chọn gold theo đơn vị độc lập, không theo ảnh lẻ

“Theo đơn vị độc lập … mọi khung của một đơn vị vào cùng một tập. Gold và phần còn lại … không chung đơn vị.”
Đây là cách duy nhất để tránh rò rỉ giữa gold và train/dev/test. Rất chuẩn.

Đóng băng bằng annotation_hash + phiên bản gold

“Sửa gold sau đóng băng → phiên bản gold mới (v<N+1>). Điểm chấm cũ vẫn gắn phiên bản cũ”
Cực kỳ quan trọng: gold là versioned, không bị sửa âm thầm. Đúng tinh thần “audit trail”.

Kiểm nhập chặt chẽ (lớp, ảnh, hình, đơn vị)  
Bắt lỗi:

nhãn không thuộc class

ảnh ngoài manifest

box sai kích thước

mask rỗng

thiếu trường independence_unit
→ Đây là lớp “validation” bắt buộc trước khi coi gold là chuẩn.

Xuất hash ảnh + đơn vị gold cho FID‑007 (chống rò)

“Xuất danh sách hash ảnh + đơn vị gold, để kiểm rò trước khi train.”
Đúng bài: train phải check “không đụng gold”.

2. Những điểm còn thiếu hoặc có rủi ro tiềm ẩn
2.1. Cỡ gold: mới có “tối thiểu”, chưa có “khuyến nghị”
Hiện tại:

“luật tối thiểu là ≥ 5 đơn vị độc lập có lớp đó … ít hơn thì chỉ báo mô tả”

Đây là ngưỡng tối thiểu, nhưng chưa có:

khuyến nghị cho lớp dễ / khó

khuyến nghị theo số lượng lỗi trong lớp

khuyến nghị theo độ đa dạng bối cảnh

Gợi ý:  
Thêm bảng khuyến nghị:

Lớp phổ biến, dễ (vegetation, insulator): 10–20 đơn vị

Lớp trung bình (spacer, clamp): 8–15 đơn vị

Lớp hiếm, khó (hairline crack): 5–10 đơn vị, nhưng cảnh báo rộng KTC

Để người gán không “dừng” ở đúng 5 đơn vị rồi nghĩ là đủ.

2.2. CVAT: chưa nói rõ cách kiểm chất lượng người gán
Hiện tại:

“Phase 1 một người; ghi người gán + cho phép phiên bản gold mới; đo đồng thuận để sau”

Rủi ro:

Một người gán → bias cá nhân

Không có bước review thứ hai

Không có cơ chế “spot check”

Gợi ý:

Thêm tùy chọn “review pass”:

người thứ hai xem lại 10–20% gold

nếu lệch nhiều → yêu cầu phiên bản gold mới

Ghi thêm trường reviewer + review_notes trong gold_manifest.json.

2.3. Hướng dẫn trong CVAT: mới dùng prompts[0], chưa có “definition”
Hiện tại:

“Đính kèm câu mô tả lớp (prompts[0], description) để người gán và VLM hiểu cùng một định nghĩa”

Rủi ro:

Prompt của VLM thường ngắn, không đủ chi tiết cho người gán

Người gán cần “định nghĩa vận hành” rõ hơn (ví dụ: thế nào là “broken”, thế nào là “minor damage”)

Gợi ý:

Thêm trường definition trong project.yaml cho mỗi lớp

CVAT hiển thị cả:

prompts[0] (cho VLM)

definition (cho người gán)

2.4. Gold âm tính: chưa nói rõ tỉ lệ và cách chọn
Hiện tại:

“Có khung không có lớp (âm tính) theo tỉ lệ khai trong cấu hình, để đo báo nhầm.”

Rủi ro:

Nếu tỉ lệ âm tính quá thấp → không đo được false positive

Nếu tỉ lệ quá cao → gold bị loãng, F1 khó đọc

Gợi ý:

Đề xuất tỉ lệ mặc định: 20–40% khung gold là âm tính

Chọn âm tính theo đơn vị độc lập khác với đơn vị có lỗi, để tránh rò.

2.5. Nhánh mô phỏng Hydro: cần nhấn mạnh “chỉ là mô phỏng”
Hiện tại:

“Gold = nhãn chuyên gia … Không qua CVAT.”

Đúng về mặt kỹ thuật, nhưng dễ khiến người đọc nhầm Hydro là “chuẩn LineVue”.

Gợi ý:

Thêm câu:

“Nhánh Hydro chỉ là mô phỏng để thử code; không phải quy trình chính thức cho khách LineVue.”

3. Đánh giá tổng thể quy trình FID‑003
Nếu nhìn như một pipeline:

Chọn gold theo đơn vị độc lập → rất đúng, tránh rò.

Tạo task CVAT với nhãn từ project.yaml → đúng, bám FID‑002.

Người gán + xuất COCO → đúng, dùng format chuẩn.

Nhập + kiểm + đóng băng + version → rất tốt, có hash, có version.

Xác nhận GOLD_READY qua FID‑002 → đúng, không bypass trạng thái.

Xuất hash cho FID‑007 → đúng, chống rò train.

Điểm mạnh:

Rõ ràng, có kiểm, có hash, có version, có chống rò.

Bám chặt slide 1 ô 2: “People label a small set; it is never trained on”.

Điểm cần siết:

Cỡ gold (khuyến nghị, không chỉ tối thiểu).

Chất lượng người gán (review, spot check).

Định nghĩa lớp cho người gán (không chỉ prompt).

Tỉ lệ âm tính.

Nhấn mạnh Hydro chỉ là mô phỏng.

4. Phương án “tốt nhất cho dự án” nếu anh muốn nâng FID‑003 lên v0.2
Nếu anh muốn FID‑003 thật “production‑grade” cho LineVue, tôi đề xuất:

Thêm mục 3.5 “Khuyến nghị cỡ gold theo loại lớp”

Thêm mục 3.6 “Review chất lượng gold” (optional, nhưng nên có)

Thêm trường definition cho lớp trong FID‑002 và dùng ở CVAT

Ghi rõ tỉ lệ âm tính khuyến nghị

Thêm câu nhấn mạnh Hydro là mô phỏng