# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261025-02): câu 5 RPT-031 — ràng buộc KHÔNG bỏ "chỉ xét cáp" · tìm vùng trước, gọi tên sau
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1799–#1800), không sửa câu chữ.

## 1. Nguyên văn
- #1799: "5. Ràng buộc KHÔNG nên bỏ
"Only consider the cable itself" 

bolt
clamp
support
background

và Precision giảm mạnh.

 Giữ hướng tìm vùng trước, gọi tên sau."
- #1800: "ghi vào báo cáo"

## 2. Bối cảnh (không phải lời Andy)
Claude đối chiếu (V0): RPT-031 v0.5 §4.1 xếp "Only consider the cable itself" vào "không phải giới hạn thật"; P1.v2 §7.3 đã giữ câu (+ "ignore the background, clamps, bolts and support hardware"); RPT-021 / EXP-037: box trúng vết 42 / 54 sai lớp khi VLM tự gọi tên; EXP-053 gọi tên bằng ảnh mẫu logistic top-1 0,48 trên box Andy. "Precision giảm mạnh" khi bỏ câu = V3 (chưa có lần chạy bỏ câu). Đề xuất 5 điểm: (1) chuyển câu sang §4.2 "phải giữ" · (2) thêm luật §4.2 "tìm vùng trước, gọi tên sau" · (3) R3 hỏi theo nhóm và ví dụ lớp trong P1.v2 / M2 chỉ để tăng recall, nhãn nhóm không làm tên lớp · (4) test kiểm mọi prompt mới có câu chỉ xét cáp + loại trừ bóng · (5) EXP-054 báo số box ngoài thân cáp. "ghi vào báo cáo" = nhận cả 5 điểm, ghi vào RPT-031.
