# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24 (SES-20261024-03): ổn định thước GT3 và danh sách lớp (ontology) trước Stage 0; D5 hoãn
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1692–#1695), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn
- #1692: "ý kiến gpt về GT3 có thể dùng để sàng lọc các khác biệt lớn về localization. Nhưng 2 ảnh lành hoàn toàn không đủ để ước lượng ổn định false-positive rate trên ảnh Good. Với lớp hiếm, 132 box tổng cộng cũng không bảo đảm đủ mẫu theo lớp. có phải làm thêm mẫu?"
- #1693: "d5 khi nào cần? ghi vào note sẽ làm"
- #1694: "ý kiến gpt Thước và ontology chưa ổn định. giải quyết thế nào"
- #1695: "đồng ý. ghi đủ vào fid"
- #1696: "nhớ là sửa trên fid để thực hiện"

## 2. Bối cảnh (Claude đề xuất ở #1694, Andy "đồng ý" ở #1695 — đây là phần Andy đồng ý, không phải lời Andy)
Ba việc Andy cần làm: (a) chốt v1.1 = 132 box là chuẩn hình học · (b) đọc + khoá danh sách lớp v1.0 (Class Card) · (c) Claude dựng task CVAT D1 + D2 (không nháp). Năm bước: chốt bản thước (v1.0 = 122 giữ hồ sơ, v1.1 = 132 chuẩn hình học, không sửa / xoá box cũ) · khoá `ontology_version: 1.0` để đo (khác `approved` — ký sau EXP-053) · bảng quy đổi cố định lớp cũ → mới · D1 + D2 trong task không nháp + sổ `gt3_changes.csv` (`ontology` / `missed`) + đóng băng v1.2 trước khi xem kết quả · báo hai loại số tách nhau (định vị v1.1 1 lớp · tên v1.2 theo ontology v1.0). Luật về sau: đổi ontology → tăng `ontology_version`, chỉ chấm lại phần tên.
