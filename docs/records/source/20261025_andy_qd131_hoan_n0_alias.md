# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261025-01): alias 3 tầng để sau · hoãn N0 · code tiếp EXP-053
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1769–#1770), không sửa câu chữ.

## 1. Nguyên văn
- #1769: "PHẦN NÀY ĐÃ CÓ CHƯA  Định nghĩa trước danh sách tên tương đương (aliases) cho từng lớp trong ontology. ontology + alias resolver. Alias exact match Semantic match 1.Exact alias 2,Fuzzy alias  3,LLM semantic mapping"
- #1769 (nhắn tiếp): "ontology v1.5 + Class Card + Anchor Naming"
- #1769 (nhắn tiếp): "CÓ NÊN KHÔNG HAY ĐỂ BỘ SUNG SAU"
- #1770: "OK VẬY NOTE LẠI CODE TIẾP"

## 2. Bối cảnh (không phải lời Andy)
Claude trả lời (V0): aliases từng lớp có trong yaml; resolver `class_card.normalize_name` (tầng 1 exact + cụm trong câu, 4 trạng thái) đã có; tầng 2 fuzzy và tầng 3 LLM semantic chưa có (FID-018 §2 không có tầng 3); gọi tên bằng anchors có thư viện, chưa nối EXP-053. Đề xuất: **fuzzy để sau** (xem tỉ lệ `other_flag` / `needs_visual_classification` ở EXP-053) · **LLM semantic để sau** (cần sửa FID, tốn tiền, không tất định) · **anchors làm ngay** · **N0 Qwen A11_vote2 hoãn lần này** (EXP-041 gắn cứng gold_dev, 4 lượt GPU; F1 0,194 dev; QĐ 109 Qwen không phải nguồn tìm vùng; N2 đã có Qwen xếp hạng). "OK VẬY NOTE LẠI CODE TIẾP" = nhận cả bảng đề xuất, ghi lại, viết tiếp `exp053.py`.
