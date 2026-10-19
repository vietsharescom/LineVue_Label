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

## 6. Dùng nhiều LLM làm "chuyên gia giả định" (#933, SES-20261018-03 — trao đổi, chưa phải quyết định)
- "chuyên gia định nghĩa rất dễ dùng llm đinh nghĩ promt hàng loạt khác nhau. ví dụ lỗi defect lon scratch nhiều model llm khác nhau ra hàng loạt cho vào thay giả địnhg chuện gia. và thực tế sau này cho chuyên gia làm"

## 7. Duyệt nguyên tắc → viết FID-016 (#935, SES-20261018-03)
- Claude hỏi: "Andy có thể trả lời 'ok 13 + D1–D10' (sửa điểm nào thì nói), kèm 'chốt #933' nếu muốn. Tôi sẽ viết FID-016 v0.1 DRAFT ngay." → Andy: "ok" (không kèm "chốt #933").

## 8. Duyệt §2i.9 + chạy (#937, SES-20261018-03)
- Andy chọn dòng CONS-034 §2i.9 câu 6 ("Thứ tự W3–W6: Claude đề xuất W3 → W4 → W5 (CPU, có sẵn dữ liệu) trong lúc chờ James (W2) và đợt 0 (W6)") và gõ: "duyệt hết chạy đi"

## 9. Duyệt 4 việc chờ (#938, SES-20261018-03)
- Claude liệt kê "Chờ Andy: 1. Đọc và duyệt FID-016: 7 câu ở §13, trong đó có câu chốt #933. 2. Ngưỡng bỏ phiếu (đề xuất 0,6). 3. Rubric r2 → upload đợt 0. 4. Commit" → Andy: "andy ok 1,2,3,4 code đi nhanh"

## 10. Mỗi vùng vết một polygon có loại (#943 → #944, SES-20261018-03)
- Andy (#943): "create a tag, 1 tag là 1 defect nhiều defect khác nhau thì nhiêu tag và đinh nghĩa loại defect tương ưng ?"
- Andy (#944, kèm ảnh ví dụ khoanh tay trên dải cáp — lưu `projects/linevue/label_review/examples/andy_944_dirty_xuoc.png`, ngoài git vì là ảnh khách): "nhìn hình ví dụ màu đỏ là dirty mà 3 vùng khác nhau. màu xanh là xước nhẽ 2 vùng khác nhau"

## 11. Trải nghiệm đích: khách đưa ảnh + prompt → hệ thống đề xuất box / mask / point + tên → người chỉ kiểm, sửa (#947, SES-20261018-03 — trao đổi)
- "ngay khi khách đưa mẫu mới thì đồng hời cho vào image và type prompt. hệ hống chạy và tự nhận dạng đề xuất ra mà hình box và shape mask bọc quanh vùng lỗi hoặc có thể point nếu có ý nghĩa  và đề xuất luôn annotation. user chỉ việu check lại có đúng mask vùng ảnh khg? box vị trí có đúng không? point có đúng không và anotation có đúng không nếu khôn thì vẽ tay thêm vùng ảnh cho đúng, và click vào ô annotation chọn list drop tên và chọn đúng tên ví dụ deposit, hay tên gì đó được đề nghịe"

## 5. Request bổ sung (#922)
- "viết thêm requset bổ sung. tôi remind lại yêu cầu khi khách mới thì chỉ biết thông tin dataset cơ bản và mô tả bằng promt model là qwen sẽ không được như gpt thì cần giải pháp gì mà vẫn hiểu. hơn nữa, defect công nghiệp mà zeroshot thì cầ hiểu loại defect thống nhất chứ không phải mỗ lúc 1 từ khác nhau.  cvì ít data từ khách thì khả năng học rất kém, hơn nữa model không phải llm nên cần phải tận dụng nguồn data cùng ngành, cần trích xuất metadata thế nào đề nâng copus có giá trị lên để tăng khả năng nhận dạng.."
