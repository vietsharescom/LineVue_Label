# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24: không vẽ lặp — tái dùng nhãn, chỉ vẽ thêm
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1582), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn (#1582)
"tại sao tạo nhiều task mà hình cũng giống nhau. tôi phải vẽ lặp đi lại. 38 khác gì 39. vì sao không láy của 38. nếu cần gì thì chỉ vẽ thêm"

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
Kiểm V0 (#1582): task 38 (24 ảnh `hold`, F8.5 / GT3) và task 39 (141 ảnh `train_fit`, audit B1) **không trùng ảnh** (0 id chung; dHash gần nhất 7 bit, 0 cặp ≤ 6) và không trùng gold_dev; nhưng **9 / 13 lượt quay (video) của task 38 cũng có trong task 39** → cùng cáp, cùng góc quay nên ảnh trông giống nhau. Trước đó Andy đã vẽ: gold_dev 50 (EXP-038), task 35, task 37 (audit F8.4).
