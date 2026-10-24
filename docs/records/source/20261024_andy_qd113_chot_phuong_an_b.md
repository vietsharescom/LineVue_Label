# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: chốt QĐ 113 theo phương án B của Claude
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1579 / #1580), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn
- #1579 (trả lời câu hỏi "Chốt thứ tự ưu tiên tiếp theo (sẽ ghi QĐ 113)?"): "việc dùng box task 39 để huấn luyện RF-DETR vì k đồng ý claude"
- #1580 (sau khi Claude giải thích lý do + điểm yếu, đưa 3 phương án A / B' / B): "đồng ý claude. bổ sung vào kế hoạch trước khi thử"

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
Nối tiếp [20261024_andy_qd113_proposal_mac_dinh_uu_tien.md](20261024_andy_qd113_proposal_mac_dinh_uu_tien.md) (#1575) và phản biện #1576. Phương án B Claude đề xuất (#1579): proposal mặc định S4 (bộ nhớ cố định) + S5, 3 vùng / nguồn, top 3 cho nháp CVAT / top 5 cho ứng viên; cổng Qwen quyết sau GT3; thứ tự **#1 GT3 → #2 RF-DETR Stage 2 dùng box task 39 (loại ảnh `calib`) + 57 nhãn cũ → #3 B1 thử nhỏ**. Claude hiểu "đồng ý claude" = chọn **B**.
