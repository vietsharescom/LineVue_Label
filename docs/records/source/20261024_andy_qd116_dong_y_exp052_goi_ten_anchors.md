# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24 (SES-20261024-02): gọi tên lỗi bằng ảnh mẫu · đồng ý kế hoạch EXP-052 · thảo luận RPT-028
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1608–#1615), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn
- #1608: "CT-066: gọi tên lỗi bằng ảnh mẫu trên LineVue nghĩa là kế hoạch gì"
- #1608: "đã có thử nghiệm prompt rồi"
- #1608: "trong thử nghiệm gpt thì nó tự detect và đề xuất chữ annotation nhưng mỗi lần tên khác nhau. thậm chi là cùng loại lỗi. vậy có ý nghĩa gì trong thực tế nếu đưa mẫu khách vào qwen quét qua làm sao nhận dạng đó là lỗi tên gì. việc so sánh ảnh vùng llỗi và dino có ý nghĩa gì"
- #1609: "viết kế hạoch thử? trên dataset gì"
- #1612: "những gì trao đổi từ # số này phải ghi vào báo cáo trên trước khi đi tiếp. 1. theo main pipeline của jame cho tôi biết với gpt hay qwen sam 3 và pippe line và quy trình và yêu cầu của jame thì đạt được nhưng gì? prompt? obb? box, point, annotation và hiệu suất bao nhiêu? và có thể áp dụng vào thự tế trên pinpeline này?"
- #1613: "ghi phần trên vào báo cáo. câu 2: point yếu đã bỏ, box dùng cho mask tốt hơn. GPT không có khả năng nhận dãng lỗi tên defect phải không? vậy với model pipeline này thì có cách nào để anchor đề xuất ra nhản đúng tương ứng box defect?"
- #1614: "ghi note lại và kế hoạch thử 2 p.an này  đưa ảnh mẫu của từng lớp và  ảnh mẫu (anchors) ra nhản cho từng box: 3. cắt vùng → DINOv2 a,b,c,d ghi lại đưa vào thừ nghiệm"
- #1615: "PHẦN NÀY LÀ BÁM THEO PIPELINE LINEVUE MÀ JAME ĐỀ XUẤT. đồng ý các kế hoạch CLAUDE trên và viết vào note báo cáo làm tiếp thào luận dưới đây. khi nào xong quay lại làm từng thừ nghiệm. cau 3. toàn bộ kết quả LVL-RPT-028 trên đã thử nghiệm trên dataset nào? đã thử nguyên pipeline stage 0,1,2? và câu 4. nếu áp dụng cho khách mới thật thì quy trình này có chạy được không? có phải train data không?                  PHẦN KẾ TIẾP TÔI SẼ ĐỀ CẬP QUY TRÌNH CỦA CẢI TIÉN ĐỀ XUẤT"

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
"Các kế hoạch CLAUDE trên" (#1615) = EXP-052 v0.2 §4: (1) FID-015 v1.1 thêm nhánh B (VLM + tấm ảnh mẫu) và C (logistic trên DINOv2) · (2) làm nhánh D (RF-DETR nhiều lớp) · (3) B-GPT ~1 USD · (4) tiêu chí ĐẠT (cận dưới KTC top-1 macro 3 lớp > 0,33 và top-1 box > 0,44). Thứ tự: thảo luận RPT-028 xong trước, rồi mới làm từng thử nghiệm. Phần §9 RPT-028 (câu 1–4) = "bám theo pipeline LineVue James đề xuất"; phần sau = quy trình cải tiến đề xuất.
