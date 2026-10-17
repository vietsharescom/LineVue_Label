# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-17 (03): thử prompt kiểu khách + Qwen tự đặt tên lỗi
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #620–#624), không sửa câu chữ.

## 1. Câu hỏi
- (#620) "trước khi làm thử nghiệm này LVL-RPT-014 tôi cũng đã mô tả quy trình ý định. nhưng cuối cùng ra phương án thực hiện thì theo cái này. và trong kết quả tôi khg thấy bất cứ promt nào? vì sao"
- (#622) "ví dụ #512  là gì"

## 2. Yêu cầu / duyệt
- (#623) "vậy thử thêm 1 mẫu khác promt"
- (#624) "ok"

## 3. Bối cảnh (Claude ghi, không phải lời Andy)
Ví dụ #512 (nguồn `20261017_andy_stage0_kham_pha.md` §2): *"đay là lỗi dây cáp bị dơ bẩn, bám plastic hay sơn gỉ sét..."* — khách chỉ đưa prompt; Qwen nhận dạng + đặt tên; thống kê tên → đề xuất người duyệt. Claude hiểu #623 + #624 = chạy prompt P1 (câu #512, dịch tiếng Anh) **và** một mẫu prompt khác P2 (mở, không gợi ý loại lỗi), Qwen tự đặt tên — LVL-EXP-018.
