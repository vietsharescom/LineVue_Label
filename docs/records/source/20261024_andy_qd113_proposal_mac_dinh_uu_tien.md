# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: proposal mặc định S4 + S5 và thứ tự ưu tiên GT3 → B1 / B2 → RF-DETR Stage 2
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1575), không sửa câu chữ. Khối "Plain Text" là nội dung Andy dán.

## 1. Nguyên văn (#1575)
"Proposal mặc định"
```
Plain Text
S4 + S5 Top 3 hoặc Top 5 #1 GT3
#2 B1/B2
#3 Stage 2 RF-DETR Proposal branch hiện nên chuẩn hóa thành S4 (PatchCore, memory cố định) + S5 (AnomalyCLIP). Không còn bằng chứng để tiếp tục đầu tư vào S3 hoặc tăng độ mịn lưới. Trọng tâm tiếp theo nên chuyển sang GT3/B1-B2 và RF-DETR Stage 2.
```

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
Ngay sau EXP-046 §4j-b (thước box 36 ảnh / 151 box: S5 0,675 ≈ S4 0,657 > S3 0,579; coreset S4 không tất định → cố định bộ nhớ `s4_B0_memory.pt`) và RPT-025 v0.11 §0.4 (thứ tự 1–5 Claude đề xuất, Andy đã đồng ý #1569). Task 38 đang vẽ 10 / 24; task 39 đã xét 44 / 141.
