# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-16 / 17: Stage 0 tự nhận dạng và đề xuất loại lỗi
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #506, #511, #512), không sửa câu chữ.

## 1. Khách mới, chưa có thông tin
- "bất cứ data nào khg quan tậm loại gì? có cần promt hay khai báo anchor hay gì ngay từ đầu theo yêu cầu new client chưa có thông tin gì...và có vần stage 0 thử nghiệm trước, và người sẽ can thiệp cho đến khi đạt mới qua stage 1-2"
- "khách hàng ban đầu thường chỉ đưa datas và khưa biết gì? và chỉ mô tả là tên công ty ngành ngề sản phẩnm hay lỗi gì...giống như gpt aspha không cần hỏi gì zero shot. thì thiết kề qwen cũng vậy. chỉ việc promt và nhận dạng nó là gì khi qua stage 0, qua thống kê có nhiều lỗi hay tên giống nhau có thể đề xuqất human sẽ hỗ trợ điều chỉnh, và quyết định cho stage 1 . ý kiến này thế nào"

## 2. Hệ thống tự nhận dạng, đề xuất theo thời gian
- "hydro 7 classe đề tham khảo chính dự án liện quan cable này. nhưng trong tương lai khách hàng khác khác loại defect thì khg có 7 classes này. vậy hệ thống phải tự nhận dạng và dề xuất defect theo thời gian. ví dụ chỉ cần type promt " đay là lỗi dây cáp bị dơ bẩn, bám plastic hay sơn gỉ sét..." và qua nhiều lần mẫu đi qua qwen sẽ nhận dạng llm như gpt và đề xuấ. có the73 mỗi lần tên gôi khác nhau nhưng gần như là hiểu giống nhau như " dirty, deposit. plastic cover... và thống kế dạng lỗi xác xuất tên gôi cao nhất thì đề xuất cho review quyết định. và tiếp tục như vậychứ khg quyết định"
