# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: kết hợp S5 AnomalyCLIP + PatchCore làm proposal
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1563), không sửa câu chữ. Khối "dán" là nội dung Andy dán vào giữa lời mình (Andy chọn đưa vào yêu cầu).

## 1. Nguyên văn (#1563)
- "kết hợp"
```
S5 (AnomalyCLIP)
+
PatchCore

làm proposal.
```

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
Ngay sau EXP-046 §4j (thước 70 box task 39): AUROC ô trong / ngoài box S5 AnomalyCLIP 0,747 · S4 PatchCore 0,668 · S3 DINOv2 0,552 (không thấy vết). Claude đề xuất "ensemble nghiêng về S5 (+ S4), giảm / bỏ S3, đo lại GT2" — Andy trả lời bằng yêu cầu trên.
