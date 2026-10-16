# LVL-RPT-011 — Báo cáo tổng hợp thử nghiệm hydro_sim (trình họp): quy trình · dataset + define class · point + OBB · Qwen 2B / 4B · SAM 3 · Qwen → SAM 3 · model train · "good enough?" · đề xuất · hướng tiếp
ID: LVL-RPT-011 | Version: v0.1 | Status: DRAFT | Date: 2026-10-14
Truy vết: SRS-CS-001…007 · SRS-ST1-002…005 · SRS-ST2-001 / 002 · FID-002 · 003 · 004 · 005 · 006 · 007 · 009 · LVL-EXP-002 · 004 · 005 · 006 · 008 · 009 · 010 · 011 · lưu đồ [RPT-004](../LVL-RPT-004_20261011_LUU_DO_DU_AN/figs/luu_do_v4.png) · **Andy #423**
Owner: Andy Phan | Author: Claude

**Báo cáo Word (tiếng Anh, trình họp):** [LVL-RPT-011_TONG_HOP_THU_NGHIEM_HYDRO_v0.1.docx](LVL-RPT-011_TONG_HOP_THU_NGHIEM_HYDRO_v0.1.docx) — sinh bằng [make_report.py](make_report.py); mọi số đọc từ `results/` của EXP + `projects/hydro_sim/split/v3/split_report.json` + `configs/projects/hydro_sim.project.yaml` (V0, không gõ tay). Phần EXP-010 tự điền khi có `results/eval_full.json` — chạy lại script.

Hình: [figs/fig2_point_obb.png](figs/fig2_point_obb.png) (4 dạng nhãn trên nhãn chuyên gia TRAIN) · [figs/fig3_qwen_2b_4b.png](figs/fig3_qwen_2b_4b.png) · [figs/fig4_sam3_alone.png](figs/fig4_sam3_alone.png) · [figs/fig5_qwen_sam3.png](figs/fig5_qwen_sam3.png) · [figs/fig6_iou_threshold.png](figs/fig6_iou_threshold.png) · [figs/fig7_trained_vs_zeroshot.png](figs/fig7_trained_vs_zeroshot.png).

Ghi chú khi trả lời câu hỏi Andy (V0): "33 %" là **F1** box Qwen 2B ở IoU 0,3 (không phải IoU); "2B mạnh hơn 4B" đúng theo F1 cả box và point, nhưng 4B point recall cao hơn; "55 %" chưa có trên gold (số train-val) — chờ EXP-010.

| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-14 | Bản nháp (Andy #423) |
