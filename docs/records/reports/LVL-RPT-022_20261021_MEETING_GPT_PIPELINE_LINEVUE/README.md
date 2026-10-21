# LVL-RPT-022 — Báo cáo họp dự án: thử nghiệm GPT (EXP-037 / 038) và tiến độ pipeline LineVue (EXP-039 / 040 / 041)
ID: LVL-RPT-022 | Version: v0.1 | Status: DRAFT | Date: 2026-10-21
Truy vết: SRS-P1-001 / 002 / 005 / 006 · CT-052 · Andy #1325 (note sáng 21/10) · Andy #1331 ("báo cáo meeting … dạng slide PowerPoint, tập trung vấn đề chính, hình ảnh biểu đồ chỉ số") · [EXP-037](../../../../experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/README.md) · [EXP-038](../../../../experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md) · [EXP-039](../../../../experiments/LVL-EXP-039_20261020_P12_STAGE2_PIPELINE_HYDRO/README.md) · [EXP-040](../../../../experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/README.md) · [EXP-041](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4b–§4d · phản biện GPT `docs/records/Andy_Note/GPT.md` (chưa chép CONS — PA-047)
Owner: Andy Phan | Author: Claude | Đọc cho: **họp dự án** (Andy trình bày) | Số: **V0** — đọc từ tệp kết quả, nguồn ghi ở chân mỗi slide + speaker notes; không gọi model

## Tệp
- **Dùng để họp (v0.2, Andy #1335):** [deck VI v0.2](LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.2.pptx) · [deck EN v0.2](LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.2_EN.pptx) — 21 slide, **lời thuyết trình nằm trong ghi chú người nói** (Presenter View) + nguồn phía dưới · kịch bản in: [Word VI](LVL-RPT-022_KICH_BAN_THUYET_TRINH_v0.2.docx) (~11 phút) · [Word EN](LVL-RPT-022_KICH_BAN_THUYET_TRINH_v0.2_EN.docx) (~9 phút) — một nguồn lời: [script_text.py](script_text.py), Word tạo bằng [make_script_docx.py](make_script_docx.py). Các tệp v0.1 bên dưới là bản cũ (v0.1 EN đang mở trong PowerPoint lúc dựng nên không ghi đè).
- Deck: [LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.1.pptx](LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.1.pptx) (21 slide, 16:9, tiếng Việt, biểu đồ gốc PowerPoint + 6 slide hình minh hoạ)
- Hình minh hoạ (Andy #1334): [figs/](figs/) cắt / ghép từ figs EXP-037 / 038 / 041 bằng [prep_figs.py](prep_figs.py) — không tạo số mới: [LineVue Qwen vs GPT box vs điểm](figs/r22_gpt_vs_qwen.jpg) · [GPT gán 4–5 lớp / vùng (Hydro)](figs/r22_per_class.jpg) + câu hỏi dưới từng cột [VI](figs/r22_per_class_vi.jpg) / [EN](figs/r22_per_class_en.jpg) · [cả khung vs dải cáp ×2](figs/r22_crop_input.jpg) · [GPT bỏ sót G001–G010](figs/r22_gpt_misses.jpg) · [K9 ảnh nhiều vết](figs/r22_k9_multi.jpg) · [Qwen khoanh cả ô](figs/r22_qwen_whole_tile.jpg) · bản có dải ghi chú từng cột (Andy #1345): [r22_gpt_vs_qwen VI](figs/r22_gpt_vs_qwen_vi.jpg) / [EN](figs/r22_gpt_vs_qwen_en.jpg) · [r22_crop_input VI](figs/r22_crop_input_vi.jpg) / [EN](figs/r22_crop_input_en.jpg) · [r22_gpt_misses VI](figs/r22_gpt_misses_vi.jpg) / [EN](figs/r22_gpt_misses_en.jpg) · [r22_k9_multi VI](figs/r22_k9_multi_vi.jpg) / [EN](figs/r22_k9_multi_en.jpg) · [r22_qwen_whole_tile VI](figs/r22_qwen_whole_tile_vi.jpg) / [EN](figs/r22_qwen_whole_tile_en.jpg)
- Tạo lại: `python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/build_deck.py` ([build_deck.py](build_deck.py))
- **Bản tiếng Anh** (Andy #1332): [LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.1_EN.pptx](LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.1_EN.pptx) — cùng 15 slide / số / biểu đồ, lời viết cho đội dự án + James; tạo lại bằng [build_deck_en.py](build_deck_en.py) (dùng lại phần hàm vẽ của `build_deck.py`)

## Cấu trúc
| # | Slide | Thông điệp |
|---|---|---|
| 1–2 | Bìa · Ba điều cần nhớ | GPT mạnh nhất nhưng sót 69 % · pipeline chạy thật · hướng GPT + vùng nóng → model riêng |
| 3–7 | Phần 1 — GPT | box > điểm (Hydro F1 0,69 vs 0,32) · hỏi theo lớp gây "đồng ý giả" (61 / 121) · LineVue F1 0,44 (S2) · nguồn gốc gold 126 vùng nóng / 60 GPT / 2 Andy |
| 8–13 | Phần 2 — Pipeline | trạng thái 4 nhóm ô · K9 0 px / IoU 1,0 · Qwen 13 cấu hình tốt nhất 0,19 · CT-050 GPT cùng đường · S2 + vùng nóng F1 0,58 (dev, chưa độc lập) |
| 14 | GPT dùng ở đâu | 4 chỗ dùng + chỗ cố ý không dùng · tổng chi GPT ≈ 6 USD |
| 15 | Bước tiếp | kiểm mù độc lập (CT-053) · Stage 2 LineVue · mục tiêu "vượt GPT" · hỏi James |

## Quy tắc trình bày đã áp (từ phản biện GPT, CA-039)
Tách **Đã đo / Chưa chứng minh / Áp dụng** · ghi đơn vị đếm (ảnh / vết) · "mốc tham chiếu" thay "trần" · cảnh báo thiên lệch gold (P0) ngay trên slide có số dev.

## Giới hạn
Số dev trên 50 ảnh gold_dev đã thử nhiều cấu hình (lạc quan); S2 + vùng nóng chấm trên gold có 126 / 188 vết sinh từ chính vùng nóng; mẫu Hydro EXP-037 nhỏ (20 ảnh) không có KTC. Chưa có bản tiếng Anh (làm khi Andy yêu cầu gửi James).

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-21 | Lời thuyết trình từng slide VI + EN (Andy #1335) vào ghi chú người nói + Word kịch bản; deck đổi tên v0.2 |
| v0.1 + hình | 2026-10-21 | + 6 slide hình minh hoạ cả bản VI và EN (Andy #1334) → 21 slide; QA ảnh xuất PowerPoint (sửa 3 tiêu đề EN xuống dòng) |
| v0.1 EN | 2026-10-21 | Bản tiếng Anh (Andy #1332) — QA ảnh xuất PowerPoint (sửa tiêu đề slide 12, nhãn ô số slide 5 / 10) |
| v0.1 | 2026-10-21 | Bản đầu (CT-052) — 15 slide, QA bằng ảnh xuất từ PowerPoint (sửa tràn chữ slide 5 / 10, tiêu đề slide 11) |
