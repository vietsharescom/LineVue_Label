# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: giá trị C5 / T10 + ưu tiên B1 / B2, trích vùng từ heatmap, GT3 / F8.5
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1535), không sửa câu chữ. Phần trong khối "dán" là nội dung Andy dán vào (nguồn ngoài, Andy chọn đưa vào yêu cầu).

## 1. Lời Andy (#1535)
- "giá trị lớn nhất của C5/T10. là gì sao không thấy trong báo cáo C5: tăng độ phân giải bản đồ không giúp "Defect nhỏ vì ô anomaly quá lớn."

T10: bước 1/2 ô và đa tỉ lệ cũng không giúp. đáng đầu tư:

A. B1 / B2."

## 2. Nội dung Andy dán kèm (#1535)
```
hưa chứng minh:

anomaly branch đã tối ưu;
S4/PatchCore là nguồn tốt nhất;
cần model anomaly mới.

🎯 Việc đáng làm tiếp:

B1/B2 (clean good bank).
Cải thiện proposal extraction từ heatmap.
Tiếp tục GT3/F8.5 đánh giá lại Qwen ranking trên thước mới.
Giữ nguyên lưới 23×42, không đầu tư thêm vào C5/T10.
```

## 3. Bối cảnh (Claude ghi, không phải lời Andy)
Trước câu này: EXP-046 §4c (C5 lưới mịn S3) + §4d (T10 bước ½ ô / đa tỉ lệ S3 + S4) + §4e (S5 AnomalyCLIP) — mọi biến thể kém lưới gốc 23 × 42. EXP-046 §4b (C2) từng ghi "giới hạn recall = độ thô lưới → C5 là đòn bẩy tiếp theo". Claude hiểu: giá trị chính của C5 / T10 = **bác bỏ giả thuyết** đó; đưa vào báo cáo + kế hoạch theo thứ tự Andy (QĐ 107).
