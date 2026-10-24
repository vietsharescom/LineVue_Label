# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: CA-050 đổi cách hiểu nhánh bản đồ, ưu tiên B1 / B2, giữ AnomalyCLIP, kế hoạch mới
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1541), không sửa câu chữ (giữ cả lỗi gõ). Các khối "dán" là nội dung Andy dán vào giữa lời mình (Andy chọn đưa vào yêu cầu).

## 1. Nguyên văn (#1541) — lời Andy xen khối dán, theo đúng thứ tự
- "exp 46 CA-050 làm thay đổi cách hiểu toàn bộ anomaly branch S5 = AnomalyCLIP hành công của anomaly branch hiện nay đến nhiều từ AnomalyCLIP. Ưu tiên cao nhất
B1"
```
Audit 141 ảnh:

Plain Text
100 ảnh B0
+
41 ảnh calibration

↓

Plain Text
verified_good
```
- ". B2

Loại patch ngoại lai trong kho good."
```
F3 chạy lại

Trên:

Plain Text
B1
B2
```
- ". va2 ghi nha65n ke61 hoa5ch moi71 cho"
```
Song song

Tiếp tục:

Plain Text
F8.5
GT3

và:

Plain Text
RF-DETR Stage 2
```
- ". EXP‑046 v0.9 đang nói:

Nút thắt của anomaly branch không nằm ở độ mịn lưới hay multi-scale. Nút thắt lớn nhất hiện nay nhiều khả năng nằm ở chất lượng kho ảnh good (B0) và cách chuyển heatmap thành proposal."
```
Dừng nhánh C5/T10.

✅ Ưu tiên B1/B2.

✅ Giữ AnomalyCLIP trong ensemble.

✅ Tiếp tục GT3 và Stage 2.
```

## 2. Bối cảnh (Claude ghi, không phải lời Andy)
"va2 ghi nha65n ke61 hoa5ch moi71 cho" = "và ghi nhận kế hoạch mới cho" (gõ Telex). CA-050: "bản đồ cũ" (nguồn của F8.1b PASS dev) = hợp S3 + S4 + **S5**; EXP-046 §4e: S5 AnomalyCLIP đơn nguồn F1 GT2 0,305 (cao nhất), thêm S5 vào S3 + S4: 0,284 → 0,358. FID-017 v1.3 §3.3 ghi S5 = "đối chứng, không vào nháp mặc định" → "giữ AnomalyCLIP trong ensemble" = đổi FID (→ v1.4, QĐ 108).
