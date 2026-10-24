# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: dừng task 39 · pilot RF-DETR · Stage 1 trên ảnh anomaly
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1583 / #1585 / #1586), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn
- #1583: "39 được 44 ảnh. vậy ok chưa? nếu vẽ 141 ảnh tống 4h mà có cần thei61t khong? thử trước 44 xem kết qua thề nào"
- #1584: "lhác biệt khá lớn hydro và linvue là loại defect. line vue chủ yếu cruseh và long scratch... task 39 chủ yếu là 2 lỗi này"
- #1585: "nếu có tiếp tục hết 141thì cũng không có các loại defect khác."
- #1586 (chọn trong câu hỏi của Claude "Chốt cách làm tiếp với task 39 và nhãn RF-DETR?"): "Dừng 39 + pilot + Stage 1 anomaly (Recommended)" — mô tả lựa chọn: "Dừng task 39 ở 44 ảnh (chỉ xác nhận điều kiện a) → CT-064 + README pilot RF-DETR (171 box, đường học 50/100 %) → sau pilot: lô Stage 1 ~30 ảnh train_fit anomaly (nháp S4+S5, Andy chỉ sửa, đo giờ công)"

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
V0: task 39 đã xét 44 / 141 (36 có vết, 151 box: crushed 45 % · long scratch 30 % · spaced 4 %); `train_fit` có 697 ảnh khách gán "anomaly" (Andy mới vẽ ~16). Hydro: spaced 35 % · deposit 18 % · crushed 11 % · long scratch 10 % (DEC-001, 276 lỗi).
