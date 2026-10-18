# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-18 (05): quét kiểm nhãn Good / Anomaly bằng model + người xác nhận, tập ca biên, Gold, bảo vệ hold / inspection_14
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #772–#784), không sửa câu chữ. Các tin này là **trao đổi**; chỉ thành quyết định khi Andy nói rõ "chốt / duyệt / quyết định" (CA-020).

## 1. Nhãn bị lẫn, lỗi tinh vi (#772)
- "phần này trao đổi ngoài thử nghiệm: tập anamally và good có thể lẫn một số hình vào nhau. Và hôm qua cũng đã tìm thấy suble visua diference. đây là thử thách của khách hàng cần vượt qua. và trong thực tế cũng thường gặp vấn đề mix each other này. ý của tôi model phải thiết kế ngoài  bước eda lọc làm sạch nhưng còn có mix each other nữa. và nếu nó đúng là loại good thì cho human verify chuyển qua good, ngược lại qua anomally. kết quả sẽ có bộ mẫu chuẩn hơn trước khi vào model hạn chế confude"

## 2. Quét toàn bộ dataset (#773)
- "I'd rather use the model to identify suspicious Good/Anomaly cases across the dataset, then let humans review them. This can produce many more high-quality samples and better address the customer's real challenge."

## 3. Giữ 2 thư mục, hỏi xung đột (#774)
- "giữ riêng 2 folder hiện nay. quét là ảnh nào suspicuo thì human review. và quy trình này hỗ trợ cho toàn bộ việc thử nghiệm từ trước nay? có bị xung đột gì không"

## 4. Ca biên (#775)
- "Mục tiêu không chỉ là tìm ảnh gắn nhãn sai, mà còn là xác định các trường hợp Good/Anomaly thực sự nằm ở vùng biên (subtle visual differences). Đây mới là thử thách thực tế của khách hàng."

## 5. Ưu tiên theo độ nghi ngờ (#776)
- "tôi nghiêng về hướng quét toàn bộ Good và Anomaly, sau đó ưu tiên human review cho các ảnh có độ nghi ngờ cao. Cách này mở rộng tốt hơn và có thể tạo được nhiều mẫu chất lượng hơn thay vì chỉ thu được một tập nhỏ đã làm sạch."

## 6. Ba lựa chọn cho người xem (#777)
- "Một điểm nữa là ảnh bị flag không nên mặc định xem là nhãn sai. Có thể đó là lỗi tinh vi thực sự hoặc một biến thể hợp lệ của Good. Vì vậy reviewer nên có ít nhất ba lựa chọn: Keep Original Label, Move to Good/Anomaly, và Uncertain. Như vậy ta vừa cải thiện chất lượng dữ liệu vừa không làm mất các trường hợp khó vốn là trọng tâm của bài toán."

## 7. Bảo vệ hold / inspection_14 (#778)
- "The dataset-cleaning idea makes sense, but I believe the hold set and inspection_14 must remain protected. Improving label quality is valuable, but preserving an unbiased evaluation is even more important. Otherwise, we may end up with cleaner labels but less trustworthy performance numbers"

## 8. Gold (#779, #780)
- "cho đền nay vẫn chưa tìm được gold validation dataset?"
- "vậy qua quét tổng quát này có nhận dạng và làm được bộ gold không? và nên dùng 2 - 3 tool cross check đề phân biệt sơ bộ và nhóm nó lại theo mong muốn phần nào vào gold phần nao là biên nghi ngờ khó, phần nào là cần chuyển qua lại..."

## 9. Tóm tắt Andy dán (#781)
- "Instead of using a single detector, we could cross-check the entire Good and Anomaly dataset with two or three independent models (e.g., DINOv2, Qwen Vision Encoder, and AnomalyCLIP). The results can then be grouped into: (1) high-confidence Gold candidates, (2) suspected mislabels requiring relabeling, (3) boundary or hard samples where models disagree, and (4) uncertain cases. Human reviewers would focus only on these flagged groups. This process can gradually build a trusted Gold dataset while preserving a separate set of genuinely difficult samples that represent the customer's real challenge.
  Lưu ý lớn nhất: không đụng hold và inspection_14 ở giai đoạn này. Chỉ quét train_fit và train_dev để tạo Gold. Khi Gold đủ tốt mới đem đánh giá trên hold/inspection_14 đã khóa. Như vậy vừa xây được bộ chuẩn, vừa không làm mất tính khách quan của các kết quả sau này."

## 10. Tư vấn + định vị (#782, #783, #784)
- "có cần consultation request"
- "viết cho tôi"
- "consultation request vấn đề này. nhớ là nêu hiện tại đang đã làm gì và việc mới chỉ có tốt hệ thống không xung đột"
- "phần này sẽ bổ sung vào thiết kế sau này cho dữ liệu thật công nghiệp"
- "khách hàng thường mix nhau dataset họ không biết. và chì  mô tả"
