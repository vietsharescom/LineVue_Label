# LVL-RPT-030 — LineVue: issues for the team meeting (25 Oct 2026)
ID: LVL-RPT-030 | Version: v0.5 | Status: DRAFT | Date: 2026-10-25
Truy vết: SRS-CS-001…010 · SRS-P1-001…006 · nối tiếp [LVL-RPT-022](../LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/README.md) v0.18 (họp 21/10) · [FID-018 v1.1](../../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) · [CONS-041](../../consultations/LVL-CONS-041_20261024_FID018_STAGE0_TRON_VONG_REQUEST.md) · [RPT-029](../LVL-RPT-029_20261024_TONG_HOP_3_TU_VAN_FID018/README.md) · QĐ 117–126 · Andy #1743
Owner: Andy Phan | Author: Claude | Đọc cho: **nhóm dự án + James** (tiếng Anh) | Số: **V0** = đọc / đo trong repo (nguồn ở mục Sources của Word) · ước lượng ghi "estimate"

## Tệp
- [LVL-RPT-030_MEETING_ISSUES_v0.5_EN.docx](LVL-RPT-030_MEETING_ISSUES_v0.5_EN.docx) — **bản gửi họp** (EN, 9 trang, 10 hình) · bản cũ [v0.4](LVL-RPT-030_MEETING_ISSUES_v0.4_EN.docx) · [v0.3](LVL-RPT-030_MEETING_ISSUES_v0.3_EN.docx) · [v0.2](LVL-RPT-030_MEETING_ISSUES_v0.2_EN.docx) (5 hình) · [v0.1](LVL-RPT-030_MEETING_ISSUES_v0.1_EN.docx) (không hình)
- [make_figs.py](make_figs.py) — sinh hình **chỉ từ tệp kết quả / nhãn trong repo** (Andy #1364) → `figs/` + [fig_data.json](figs/fig_data.json) (số trong hình)
- [make_report.py](make_report.py) — sinh lại Word (`python docs/records/reports/LVL-RPT-030_20261025_MEETING_ISSUES_LINEVUE/make_report.py`)

## Hình (V0 — sinh bằng make_figs.py)
| Hình | Nội dung | Nguồn số |
|---|---|---|
| [Fig. 1](figs/fig9_journey_to_plan.png) | Hành trình → kế hoạch: mỗi khâu đã đạt gì riêng lẻ, vì sao giờ thử trọn dây chuyền | RPT-028 §2–§4 (số V0 từ EXP) |
| [Fig. 2](figs/fig6_gpt_strip.png) | Đã đạt: GPT nhận dải cáp ×2 → tìm gấp đôi (29 → 58) | ghép từ EXP-038 `figs/l1_vs_l2_input.jpg`, nhãn EN |
| [Fig. 3](figs/fig7_box_vs_point.png) | Đã đạt: box giữ mask SAM 3 trên vết; point / Qwen tô cả cáp | ghép từ EXP-037 `figs/l50_gpt_vs_qwen.jpg` |
| [Fig. 4](figs/fig8_region_proposal.png) | Đã đạt: region proposal tại chỗ (bản đồ S4 / S5) rơi trên vết người vẽ | ghép từ EXP-046 `figs/t39_maps.png` |
| [Fig. 5](figs/fig1_gt3_precision_recall.png) | GT3 vẽ mù: precision vs recall 4 nguồn nháp local (ghép tâm) — recall 0,09–0,25 | EXP-044 `results/f85_loose.md` |
| [Fig. 6](figs/fig2_customer_folders.png) | Thư mục khách vs người xét: "good" 90 có vết / 15 lành · "anomaly" 56 / 2 | `image_purpose.json` + manifest |
| [Fig. 7](figs/fig3_class_mix.png) | Box theo lớp (ontology v1.4): GT3 v1.2 · nhãn train cũ · lô lớp hiếm 24 ảnh | `gt3_v1_2.json` · `human_labels_all.jsonl` · `m0_rare_labels.json` |
| [Fig. 8](figs/fig5_class_examples.png) | Ảnh ví dụ lớp mới / đổi: mold · deposit · discoloration · welded_strand · shadow (chọn tự động theo luật) | `m0_rare_labels.json` |
| [Fig. 10](figs/fig10_plan_status.png) | Kế hoạch: 3 bước xong tuần này · tiếp EXP-053 + thử gọi tên + Andy đánh dấu mask / OBB · sau: ô 5, pilot M0, Stage 2 · mở: câu hỏi James | `PLAN` trong make_figs.py (trạng thái theo PROJECT_STATUS #1704–#1754) |
| [Fig. 9](figs/fig4_label_coverage.png) | 164 / 2.230 ảnh người xét, theo mục đích | `image_purpose.json` |

Bảng màu: dataviz mặc định ô 1–3 (`#2a78d6` · `#eb6834` · `#1baf7a`), chạy `validate_palette.js` light: ALL PASS (aqua contrast WARN → in số trên cột).

## Nội dung (tóm tắt tiếng Việt)
| Mục | Nội dung |
|---|---|
| 1. Summary | (1) thước mù GT3 xong — **recall là nút thắt** (nguồn local R 0,21–0,28; GPT chưa chấm GT3) · (2) **LineVue ≠ Hydro** — danh sách lớp đổi 4 lần: mold rất nhiều (55 / 71 vết đen), welded nhiều, spaced 0 / 733 · (3) **thiếu nhãn người** (164 / 2.230 = 7 %, 76 dùng train; RF-DETR 41 ảnh R 0,09) · (4) "good enough" = tiết kiệm công, chưa đo |
| 2. Ba việc hứa 21/10 | thước mù độc lập — xong · pipeline — đang làm · câu hỏi James — mở rộng |
| 3. 7 vấn đề cần nhóm | recall nguồn nháp · thư mục good / anomaly của khách không tin được · lớp LineVue ≠ Hydro · chuẩn box từ Hydro · thiếu nhãn · một người không chuyên làm thước · cách quyết "good enough" — mỗi dòng: bằng chứng · vì sao quan trọng · đề xuất / cần quyết |
| 4. Thay đổi tuần này | FID-018 duyệt (3 AI × 2 vòng) · GT3 v1.2 đóng băng · ontology v1.0 → v1.4 · lô lớp hiếm 24 ảnh |
| 5. Việc tiếp | GT3 v1.3 (deposit / mold) · EXP-053 (~0,6 USD ước) · thử gọi tên bằng ảnh mẫu mới · pilot giờ công M0 · thêm lô Stage 1 |

## Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-25 | Andy #1755 "cập nhật kế hoạch vào báo cáo đã đến đâu tiếp theo làm gì": mục 5 thành **bảng kế hoạch 10 bước** (xong / tiếp / sau / mở · ai · công / chi phí, ước lượng ghi "estimate") + Fig. 10 + quyết định cần trong buổi họp · bảng và hình cùng đọc `PLAN` trong `fig_data.json` |
| v0.4 | 2026-10-25 | Andy #1753–#1754 (QĐ 127): **mục 1c "lỗi LineVue = lão hoá ngoài trời, khác Hydro"** (bảng lớp × nhóm nguyên nhân, số đọc từ `fig_data.json`: GT3 v1.3 + lô 60 ảnh) · Fig. 7 nhóm theo nguyên nhân · cập nhật số: lô 60 ảnh / 459 box, sổ 200 ảnh (112 train), thư mục "good" 113 / 15, GT3 v1.3 262 box, ontology v1.5 · Fig. 5 ghi rõ chấm trên GT3 v1.0 |
| v0.3 | 2026-10-25 | Andy #1745 "bổ sung vào summary những vấn đề đã thử nghiệm kết quả tốt trước kia (region proposal…), sau đó mới tới kế hoạch toàn dây chuyền hôm nay, có hình giải thích": Summary thêm ý đầu · **mục 1b** bảng 7 khâu đã đạt (số V0 + nguồn EXP) + lý do thử trọn dây chuyền · 4 hình mới (sơ đồ hành trình + 3 hình ghép từ EXP-037 / 038 / 046, nhãn EN) · đánh số hình lại theo thứ tự đọc |
| v0.2 | 2026-10-25 | Andy #1744 "phải có hình biểu đồ minh hoạ": thêm 5 hình sinh từ tệp kết quả (`make_figs.py`) · sửa số thư mục khách theo sổ 164 ảnh (good 90 / 15) |
| v0.1 | 2026-10-25 | Bản đầu (Andy #1743 "báo cáo tóm tắt vấn đề cần họp nhóm … cập nhật mới nhất"), khuôn theo RPT-022 v0.18 |
