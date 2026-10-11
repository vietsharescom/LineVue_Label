# LVL-RPT-001 — Lưu đồ pipeline end-to-end LineVue_Label
ID: LVL-RPT-001 | Version: v0.1 | Status: DRAFT | Date: 2026-10-11
Truy vết: SRS-CS-001, SRS-CS-012, SRS-ST1-001, SRS-ST1-007, SRS-ST2-001, SRS-ST2-006, SRS-P1-001, SRS-P1-007 (toàn bộ SRS §3 v0.3)

## Version History
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản đầu — Andy: "vẽ cho tôi lưu đồ cho dự án từ end to end user. xuất vào trong file word. kèm giải thích toàn bộ từng phần theo pipeline quy trình từ vào đến kết thúc dạng bảng có cột model gì thuật toán gì, dataset dùng làm gì, human kiểm tra ở đâu vòng lặp thế nào" (#47) |
| v0.1 (EN) | 2026-10-11 | Bản tiếng Anh + mục 9 câu hỏi làm rõ kèm đề xuất cụ thể (#48); bản tiếng Việt chưa có mục 9 |

## Nội dung
- Word: [LVL-RPT-001_PIPELINE_E2E_v0.1.docx](LVL-RPT-001_PIPELINE_E2E_v0.1.docx) — 7 trang ngang: lưu đồ + 6 bảng (từng bước · model · dữ liệu · người kiểm · vòng lặp · Phase 1) + chỗ còn trống.
- Word tiếng Anh: [LVL-RPT-001_PIPELINE_E2E_EN_v0.1.docx](LVL-RPT-001_PIPELINE_E2E_EN_v0.1.docx) — 8 trang, cùng nội dung + **mục 9 "Points to clarify — with our concrete proposals"** (Q1–Q12: OPN-01…09 + loại pre-label model + điểm kết thúc, mỗi câu kèm đề xuất cụ thể V3) — Andy: "xuất cho tôi bảng tiếng anh" · "word" · "trong đó có bổ sung các ý kiến yêu cầu làm rõ dự án là gì?" · "và đề xuất cụ thể trong dự án này" (#48). Viết cho người đọc ngoài (James): bỏ mã việc nội bộ. Hình: [figs/pipeline_e2e_en.png](figs/pipeline_e2e_en.png); sinh lại: `fig_pipeline_en.py`, [make_rpt_en.py](make_rpt_en.py).
- Hình: [figs/pipeline_e2e.png](figs/pipeline_e2e.png) — 3 làn A cold start / B Stage 1 / C Stage 2, màu theo slide.
- Sinh lại: `python fig_pipeline.py figs/pipeline_e2e.png` rồi `python make_rpt.py figs/pipeline_e2e.png LVL-RPT-001_PIPELINE_E2E_v0.1.docx` ([fig_pipeline.py](fig_pipeline.py), [fig_pipeline_en.py](fig_pipeline_en.py), [make_rpt.py](make_rpt.py); cần matplotlib, python-docx).

## Nguồn và mức tin
Tổng hợp từ [SRS.md](../../../iso/SRS.md) v0.3 và [SOFTWARE_ARCHITECTURE.md](../../../iso/SOFTWARE_ARCHITECTURE.md) v0.1 — cả hai chỉ từ `docs/records/source/` (3 slide James). **Không phải yêu cầu mới.** Mỗi ô trong Word ghi nguồn: ô slide (đề bài) · D-01…05 (quyết định Andy) · V3 (Claude đề xuất, chưa duyệt) · OPN (câu hỏi mở) · ADD (chờ Andy chọn). Phần V3 chính: loại pre-label model (C1), cách tính OBB, độ đo chấm gold, điểm KẾT THÚC.
