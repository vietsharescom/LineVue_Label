# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-23 / 24 (02): tách F8.1 thành Gate Test và Ranking Test
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1532), không sửa câu chữ.

## 1. Yêu cầu (#1532)
- "Tách F8.1 thành hai phép thử khác nhau:

F8.1a — Gate Test  F8.1b — Ranking Test"

## 2. Bối cảnh (Claude ghi, không phải lời Andy)
Trước câu này Claude báo (EXP-048 §4c, RPT-026 §5b): luật F8.1 cũ (FID-017 §3.9, `decide_cascade`: ΔP ≥ +0,10 và cận dưới ΔF1 > 0) đo khả năng **lọc**; trên GT2 Qwen cải thiện **xếp hạng** đề xuất bản đồ cũ (ΔAUROC +0,041 [+0,005; +0,077]) nhưng mọi cặp vẫn FAIL theo luật cũ; Claude đề xuất (a) đổi luật sang xếp hạng / (b) dừng. Câu #1532 = Andy chọn tách thành hai phép thử. Luật cụ thể của F8.1b do **Claude đề xuất** (QĐ 106, FID-017 v1.3 §3.9) — đặt **sau khi đã xem số dev**, Andy xác nhận.
