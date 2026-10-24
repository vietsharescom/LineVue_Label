# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: Qwen = nhận diện vết (không phải proposal engine), F8.1 phát hiện lớn nhất, ưu tiên nhánh Qwen
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1542), không sửa câu chữ. Các khối "dán" là nội dung Andy dán xen lời mình (Andy chọn đưa vào yêu cầu); khối cuối bị cắt giữa câu trong tin gốc.

## 1. Nguyên văn (#1542) — theo đúng thứ tự
- "EXP-044 Qwen không phải Proposal Engine. Qwen tự tìm defect. A11_vote2 không cho thấy Qwen là một bộ proposal mạnh. khai thác Qwen có năng lực nhận biết defect và chỉ có region tốt thì tốt Defect Recognition,. F8.1 là phát hiện lớn nhất của EXP-044"
```
Map
+
Qwen score
↓
Ranking
```
- "Secondary Ranking Signal. CA-050 thay đổi hoàn toàn cách đọc anomaly branch."
```
mục tiêu là tăng Accuracy của Qwen

Mình sẽ xếp hạng như sau.

Ưu tiên 1
F8.5 / GT3
```
- ".  Ưu tiên 2
F8.2 Few-shot Verifier."
```
Qwen-S2

Qwen chưa được kiểm thật sự trên:

Plain Text
GPT S2 image path
```
```
tập trung vào:

Plain Text
GT3/F8.5
↓
Few-shot Verification
↓
GPT + Hotmap
↓
RF-DETR Stage 2

Đây là con đường có xác suất cao nhất để vừa giữ được local AI, vừa vượt hiệu năng hiện tại của GPT Proposal t
```

## 2. Bối cảnh (Claude ghi, không phải lời Andy)
"Hotmap" = heatmap (bản đồ bất thường). Đối chiếu V0 trước khi ghi QĐ 109: đã thử (a) Q1 Q-S2 / Q-S2r = Qwen **tự tìm box** trên đường ảnh S2 (F1 ≤ 0,09) và (b) Q3 "GPT S2 lọc Qwen" = Qwen chấm box GPT S2 bằng ô cắt kiểu Q0 trên **ảnh gốc** (ΔF1 −0,023 FAIL); **chưa** thử Qwen **nhận diện** box GPT S2 trên **chính ảnh dải S2** → đúng như Andy nói. "F8.1 … EXP-044": số F8.1b PASS (dev) nằm ở EXP-048 §4c (chấm lại `s` của Q3 / EXP-044 trên GT2).
