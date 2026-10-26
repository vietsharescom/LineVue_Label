# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261025-02): câu 9 RPT-031 — GPT theo đoạn cáp làm TRƯỚC prompt
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1810–#1812), không sửa câu chữ.

## 1. Nguyên văn
- #1810 (nguyên văn trong khối):
```
GPT theo đoạn cáp Hiện:

Plain Text
~10.6 defect / ảnh

GPT
≈ 2 proposal / ảnh

Đây là trần cứng. nên đổi lại thử nghiệm sẽ làm trước prompt.
```
- #1811: "ý kiên thế nào với Nới top 3 proposal"
- #1812: "đồng ý ghi báo cáo. và làm tiếp"

## 2. Bối cảnh (không phải lời Andy)
Claude kiểm (V0, `gpt_cap.py` trong thư mục LVL-RPT-031): box GPT / ảnh cao nhất 8 (P0) / 11 (P1); ảnh 0 box 10 / 8; tương quan số vết – số box 0,23 / 0,30; ảnh ≥ 12 vết vẫn 1,8–2,5 box → trần "mềm" (GPT tự chọn ít), không phải giới hạn định dạng. Đề xuất (sửa QĐ 135 "GPT theo đoạn có điều kiện"): bước 1 **T4-P1** (P1 từng chữ trên ~4 đoạn cáp chồng 10 %, quy về ảnh gốc, NMS) so P1 cache → tác dụng riêng chia đoạn (~96 lượt ≈ 0,6 USD, V3); bước 2 thí nghiệm 2 × 2 prompt (QĐ 137) trên cách cắt thắng (xấu nhất tổng ~2,4 USD; P-Andy cả dải); tiêu chí thắng bước 1: R ghép tâm @ 5 / 10 box / ảnh tăng rõ, P ≥ 0,5; RF-DETR (QĐ 135) song song. #1811 trả lời: nới top 3 đã quyết câu 4 (QĐ 133), không quyết mới. "đồng ý ghi báo cáo. và làm tiếp" = nhận đề xuất, ghi RPT-031, sang câu tiếp.
