# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261025-02): câu 7 RPT-031 — Qwen "structural defect" · GPT "Natural wear … NOT defects"
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1803–#1806), không sửa câu chữ.

## 1. Nguyên văn
- #1803: "câu 7: "structural defect" (Qwen) Does the marked region contain a visible structural defect?  Nên đổi thành:

visible defect
contamination
deterioration
discoloration
structural damage"
- #1804 (nguyên văn trong khối, kể cả dấu ngoặc):
```
Natural wear ... NOT defects"

Mục này thấy đáng thử nhất đối với GPT.
```
- #1805: "bổ sung vào báo cáo"
- #1806 (nhắn giữa lúc Claude đang ghi): "câu 7 đồng ý claude"

## 2. Bối cảnh (không phải lời Andy)
Câu 7 trùng câu 3 (RPT-031 §8, `M2` đã duyệt QĐ 132 — có đủ 5 ý Andy + ví dụ "mold, dirt, paint or tape" + câu loại trừ bóng). Claude kiểm (V0): "structural defect" còn ở khoá `N` của `exp041.Q0_PROMPTS` (dòng 1697) và câu few-shot EXP-049; câu "Natural wear, light reflections, shadows and tree shade on the cable are NOT defects." ở `detect_prompt` yaml dòng 23 (P1) mâu thuẫn `domain` dòng 17 (black mold / weathering dirt = lỗi); P0 không có câu vẫn mold 1 / 82, 10 / 24 ảnh 0 box (P1: 8 / 24, 51 box). Đề xuất: (a) giữ `M2` + thêm `N2` cùng nội dung + đo AUROC trên box RF-DETR / GPT (vai trò kiểm lần hai QĐ 135) + test chặn QĐ 134 cho `M2` / `N2` · thêm nhánh **P1−NW** (P1 từng chữ, chỉ bỏ "Natural wear") đặt đầu EXP-054 — 24 lượt ~0,15 USD (V3). "bổ sung vào báo cáo" = nhận (a) + P1−NW, ghi vào RPT-031; #1806 "câu 7 đồng ý claude" = xác nhận câu 7 theo phương án (a) của Claude (giữ `M2`, không dùng câu Andy không ví dụ / không loại trừ bóng).
