# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24 (SES-20261024-02): ảnh lành / có vết để dành riêng theo mục đích
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1649–#1656), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn
- #1649: "Nạp task 39 (47 ảnh, 164 box, 8 ảnh lành) vào sổ bằng import_expert ảnh này là defect và lành ...toàn bộ cho vào train phai không?"
- #1650: "trong kế hoạch tạo task 38 và 39 làm gì"
- #1651: "khác nhau ảnh lành và good anomaly"
- #1652: "như vậy lành nghĩa là gold validation"
- #1653: "vậy lành đã tao ra rồi task 39 dùng làm gì"
- #1654: "vậy mục đích lành và có vết là dùng tạo đặc trưng cho mô del học anomaly"
- #1655: "vậy ảnh lành phải đề dành riêng cho đúng mục đích dùng sau này"
- #1656: "hay ảnh có vết cũng vậy"

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
Ảnh lành đã xác nhận rất ít (12 ảnh `train_fit` dùng được); model bất thường (S4) chỉ học ảnh lành, model Stage 2 học ảnh có vết (dương) + ảnh lành (âm), gold đo cả hai. #1655 / #1656 → mỗi ảnh người đã xét được gán **một mục đích** trong sổ, không dùng lẫn (vd ảnh hiệu chỉnh ngưỡng / ảnh thước không vào train) — QĐ 118.
