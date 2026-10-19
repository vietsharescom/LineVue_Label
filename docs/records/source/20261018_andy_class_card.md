# Yêu cầu của Andy (chủ dự án) — nguyên văn, SES-20261018-02: định nghĩa lớp lỗi công nghiệp (Class Card) trước, chuyên gia định nghĩa, khách dùng sau
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (#911, #912, #914), không sửa câu chữ.

## 1. Chuyên gia phải định nghĩa trước (#911)
- "D:\LineVue_Label\docs\features\LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md thiếu nhiều *Rubric khách** (V5, QĐ 46): **Claude soạn v1.0 nháp** . CHUYÊN GIA PHẢI ĐỊNH NGHĨA THIẾT KẾ TRƯỚC CHỨ. KHÁCH HÀNG LÀ NGƯỜI SỬ DỤNG SAU NÀY. CỤ THỂ EXPERT 1 NHÌN VẾT DEPOSIT thì  andy định nghia đây là deposit, nhưng jame thì đây là contamination, và chuyên gia 3 có thể khách đây là acceptable. theo tôi phải có D:\LineVue_Label\docs\records\Andy_Note\Pilot.md"

## 2. GPT chỉ cần prompt — công nghiệp cần định nghĩa (#912)
- "GPT gần như chỉ cần prompt không cần định nghĩa. nhưng đây là thiết kế cho công nghiệp. đọc phần này? và vì sao trong các tư vấn chưa đi sâu vào vấn đề này. kiểm tra lại tư vấn combine . đọc từ dòng 140 D:\LineVue_Label\docs\records\Andy_Note\Pilot.md"
- (#913) "đọc phân tích từ dòng 180 D:\LineVue_Label\docs\records\Andy_Note\Pilot.md"

## 3. Viết consultation request (#914)
- "viết tôi consultain request. nêu rõ đề bài rất quan trong mà ngay từ stage 0 đã có ô khách hàng type prompt anchor,...và qua qwen và sam 3 có thể đề xuất tên loiạ defect và anotation tương ứng. phải nêu rõ trong request zero shot của qwen không thể bắng gpt và phải tìm cách khác như tận dụng hydro hay là khai báo chuyên gia từn loại defect...ngoài ra về model phải tương ứng thuật toán đề xuất chữ, hay đề xuất ...như đã phân tích ở trên. viết rất kỹ và tập trung vào vấn đề này"

## 4. Bối cảnh (Claude ghi, không phải lời Andy)
`Andy_Note/Pilot.md` (sha256 96e168542efc, 753 dòng) = trả lời của AI Pilot (Copilot) — Class Card, GPT vs LineVue, Hydro làm từ điển; là **tham khảo**, không phải yêu cầu. → LVL-CONS-034 request.

## 5. Request bổ sung (#922)
- "viết thêm requset bổ sung. tôi remind lại yêu cầu khi khách mới thì chỉ biết thông tin dataset cơ bản và mô tả bằng promt model là qwen sẽ không được như gpt thì cần giải pháp gì mà vẫn hiểu. hơn nữa, defect công nghiệp mà zeroshot thì cầ hiểu loại defect thống nhất chứ không phải mỗ lúc 1 từ khác nhau.  cvì ít data từ khách thì khả năng học rất kém, hơn nữa model không phải llm nên cần phải tận dụng nguồn data cùng ngành, cần trích xuất metadata thế nào đề nâng copus có giá trị lên để tăng khả năng nhận dạng.."
