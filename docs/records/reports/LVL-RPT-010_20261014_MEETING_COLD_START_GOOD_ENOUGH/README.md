# LVL-RPT-010 — Báo cáo họp dự án 14/10: khó khăn cold start (A) + ngưỡng "good enough?" (B) theo 3 slide James
ID: LVL-RPT-010 | Version: v0.1 | Status: DRAFT | Date: 2026-10-14
Truy vết: SRS-CS-001…007 (slide 1 ô 1–5) · OPN-09 · LVL-FID-002 v1.1 · FID-005 · LVL-EXP-005 · 006 · 008 · 009 · 011 · nguồn: [all.jpg](../../source/20261009_james_slides/all.jpg) · ý Andy: `Dataset and Cold Start Challenges.docx` (tệp Andy, chưa xếp mã) · **Andy #418** ("làm báo cáo họp trước 10h00")
Owner: Andy Phan | Author: Claude

**Báo cáo Word (tiếng Anh, gửi họp):** [LVL-RPT-010_MEETING_COLD_START_GOOD_ENOUGH_v0.1.docx](LVL-RPT-010_MEETING_COLD_START_GOOD_ENOUGH_v0.1.docx) — sinh bằng [make_report.py](make_report.py), số đọc từ `results/` của các EXP (không gõ tay); hình mới [figs/fig1_good_enough.png](figs/fig1_good_enough.png), hình khác trỏ thẳng `figs/` của EXP-006 / 008.

Nội dung: 1. Slide James · 2. Trả lời câu hỏi của Andy (type / anchors / prompts; LineVue là gì; dữ liệu không công khai) · 3. A — 6 khó khăn có số đo (A1 ít lỗi độc lập · A2 VLM không nói "không có" · A3 lỗi mảnh · A4 điểm → SAM 3 cả cáp · A5 nhãn chuyên gia không khớp · A6 mất cân bằng / lớp đổi định nghĩa) · 4. B — ngưỡng: cùng mask khác ngưỡng IoU khác kết luận; đề xuất luật theo lớp + theo kiểu nhãn + công sửa (pilot) · 5. Câu hỏi cho James · 6. Việc tiếp hôm nay.

Giới hạn: EXP-010 (model Stage 2 train) chưa có số lúc viết; số EXP-001 / 002 không đưa vào (chưa kiểm lại V0 trong phiên này).

| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-14 | Bản nháp cho họp (Andy #418) |
