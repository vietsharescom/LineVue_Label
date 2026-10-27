# QĐ 150 — FID-019 độc lập với FID-018 v1.5 §3.5 · FID-019 v1.0 APPROVED · FID-018 §3.5 giữ DRAFT tới khi có kết quả
Ngày: 2026-10-26 | Phiên: SES-20261026-02 | Hàng đợi #1909–#1911

## Claude đề xuất (#1910, tóm tắt)
FID-019 v0.7 đã sửa 4 P0 của GPT r2 + 3 điều kiện của Grok r2; còn điều kiện (4): "FID-018 v1.5 §3.5 phải được duyệt cùng lúc hoặc trước" → Andy chọn A (duyệt FID-018 §3.5 nguyên bản, giữ đủ EXP-052 / 056 / 057 / 058) hoặc B ("đường gọn" #1896).

## Andy trả lời (nguyên văn, #1911)
"19 và 18 độc lập sao phải duyệt 18. iữ đủ EXP-052 / 056 / 057 / 058 chưa chạy thử mà"
"continue"

## Nội dung quyết định
1. **FID-019 độc lập với FID-018 v1.5 §3.5:** FID-019 không phụ thuộc việc *duyệt* FID-018 §3.5 — chỉ nhận **đầu vào** là cấu hình nguồn nháp đã khoá (tệp cấu hình + `provenance.json`) khi ô 5 có kết quả. Trước đó code / test FID-019 chạy với nguồn giả (test) hoặc cấu hình bản thử (ghi rõ). Bỏ dòng "FID-019 không APPROVED trước FID-018 v1.5" và điều kiện (4) ở FID-019 §6.
2. **FID-018 v1.5 §3.5 giữ DRAFT** — EXP-052 v0.3 / 056 chính thức / 057 / 058 chưa chạy; xét lại sau khi có kết quả (không duyệt kế hoạch chưa thử). "Đường gọn" #1896 vẫn chưa chốt.
3. **FID-019 v1.0 APPROVED** sau cross-check Grok r2 ("APPROVE với 3 điều kiện") + GPT r2 ("CONDITIONAL APPROVE", 4 P0 đã sửa ở v0.7; GPT: sửa xong, không đổi kiến trúc / cổng → APPROVED không cần vòng tư vấn mới). Q2 / Q3 / Q6–Q11 theo đề xuất §6 (Grok r2 + GPT r2 đồng ý). Được code + test + chạy script chia `inspection_14` theo QĐ 149 (chỉ manifest).
4. Thứ tự thực hiện vẫn theo §3.3; EXP-059 (vòng thật) vẫn chờ ô 5 B — đó là điều kiện của **thí nghiệm**, không phải của việc duyệt FID.
