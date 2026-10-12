# INDEX — chỉ mục hồ sơ LVL (TỰ SINH — không sửa tay)
Sinh bằng `python scripts/check_docs.py --index` (docs/iso/AIMS_MANUAL.md §4, §9, §13). Số kế tiếp mỗi loại = số lớn nhất + 1. Cột Kết luận = sổ kết quả thí nghiệm (§13.1 E6).

| Loại | Tiêu đề | Version | Status | Kết luận | Date | Tệp |
|---|---|---|---|---|---|---|
| FID | LVL-FID-001 — Công cụ đo VLM zero-shot tìm vật theo từng lớp (cold start slide 1, ô 1–3–5) — Qwen tại chỗ, so model độc quyền | v2.0 | APPROVED |  | 2026-10-11 | [LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md](../../docs/features/LVL-FID-001_20261011_VLM_ZEROSHOT_BOX_BENCH.md) |
| FID | LVL-FID-002 — Dự án + lớp: khai lớp, trạng thái từng lớp, cô lập dữ liệu giữa dự án | v1.0 | APPROVED |  | 2026-10-11 | [LVL-FID-002_20261011_PROJECT_CLASS.md](../../docs/features/LVL-FID-002_20261011_PROJECT_CLASS.md) |
| FID | LVL-FID-003 — Gold set + CVAT: người gán gold, kiểm, đóng băng, xác nhận GOLD_READY (slide 1 ô 2) | v2.0 | APPROVED |  | 2026-10-11 | [LVL-FID-003_20261011_GOLD_SET_CVAT.md](../../docs/features/LVL-FID-003_20261011_GOLD_SET_CVAT.md) |
| FID | LVL-FID-004 — SAM 3: box prompt → mask → OBB (slide 1 ô 4, Stage 1) | v1.0 | APPROVED |  | 2026-10-11 | [LVL-FID-004_20261011_SAM3_MASK_OBB.md](../../docs/features/LVL-FID-004_20261011_SAM3_MASK_OBB.md) |
| FID | LVL-FID-005 — Chấm nháp trên gold + quyết "Good enough?" (slide 1 ô 5) | v2.0 | APPROVED |  | 2026-10-11 | [LVL-FID-005_20261011_SCORE_GOLD_GOOD_ENOUGH.md](../../docs/features/LVL-FID-005_20261011_SCORE_GOLD_GOOD_ENOUGH.md) |
| FID | LVL-FID-009 — Chia TRAIN / VALIDATION (gold) / TEST chống rò từ đầu, cân theo lớp khi có nhãn | v1.0 | APPROVED |  | 2026-10-11 | [LVL-FID-009_20261011_DATA_SPLIT.md](../../docs/features/LVL-FID-009_20261011_DATA_SPLIT.md) |
| SES | LVL-SES-20261010-01 — Tạo dự án LineVue_Label và dựng bộ ISO tinh gọn |  |  |  | 2026-10-10 | [LVL-SES-20261010-01.md](sessions/2026-10/LVL-SES-20261010-01.md) |
| SES | LVL-SES-20261010-02 — Hoàn thiện bộ ISO tinh gọn: hàng đợi, nhắc chống quên, tư vấn, lưu trữ, báo cáo phiên, Jira |  |  |  | 2026-10-10 | [LVL-SES-20261010-02.md](sessions/2026-10/LVL-SES-20261010-02.md) |
| SES | LVL-SES-20261010-03 — Phiên LVL đầu tiên: kiểm hook, template ISO tinh gọn, duyệt SRS, Jira, nháp FID-001 |  |  |  | 2026-10-10 | [LVL-SES-20261010-03.md](sessions/2026-10/LVL-SES-20261010-03.md) |
| SES | LVL-SES-20261011-01 — Làm lại sạch từ đầu theo 3 slide James; kế hoạch end-to-end + Jira mới (chuyển phiên) |  |  |  | 2026-10-11 | [LVL-SES-20261011-01.md](sessions/2026-10/LVL-SES-20261011-01.md) |
| SES | LVL-SES-20261011-02 — Laptop: kiểm khởi động 2 máy, SRS v0.3, AIMS v2.1, LVL-RPT-001 (VI + EN), chuyển khảo sát Qwen sang desktop |  |  |  | 2026-10-11 | [LVL-SES-20261011-02.md](sessions/2026-10/LVL-SES-20261011-02.md) |
| SES | LVL-SES-20261011-03 — Desktop: khảo sát Qwen, FID-001…005, EXP-001 đo Qwen3-VL, 12 lượt cross-check, Gantt + Jira |  |  |  | 2026-10-11 | [LVL-SES-20261011-03.md](sessions/2026-10/LVL-SES-20261011-03.md) |
| SES | LVL-SES-20261011-04 — Desktop: FID-003 duyệt, FID-004 cross-check 3 AI, FID-009 chia dữ liệu, lưu đồ dự án RPT-004 |  |  |  | 2026-10-11 | [LVL-SES-20261011-04.md](sessions/2026-10/LVL-SES-20261011-04.md) |
| DAY | LVL-DAY-20261010 — Báo cáo ngày |  |  |  | 2026-10-10 | [LVL-DAY-20261010.md](daily/2026-10/LVL-DAY-20261010.md) |
| DAY | LVL-DAY-20261011 — Báo cáo ngày |  |  |  | 2026-10-11 | [LVL-DAY-20261011.md](daily/2026-10/LVL-DAY-20261011.md) |
| CONS | LVL-CONS-001 — Cross-check LVL-FID-001 (Pilot): còn sót gì so với đề bài LineVue | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-001_20261011_FID001_CROSSCHECK.md](consultations/LVL-CONS-001_20261011_FID001_CROSSCHECK.md) |
| CONS | LVL-CONS-002 — Cross-check LVL-FID-001 v1.0 (GPT): rủi ro phương pháp đo | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-002_20261011_FID001_CROSSCHECK_GPT.md](consultations/LVL-CONS-002_20261011_FID001_CROSSCHECK_GPT.md) |
| CONS | LVL-CONS-003 — Cross-check LVL-FID-001 v1.1 (Grok) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-003_20261011_FID001_CROSSCHECK_GROK.md](consultations/LVL-CONS-003_20261011_FID001_CROSSCHECK_GROK.md) |
| CONS | LVL-CONS-004 — Cross-check LVL-FID-002 v0.1 (Grok): dự án + lớp + trạng thái + cô lập | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-004_20261011_FID002_CROSSCHECK_GROK.md](consultations/LVL-CONS-004_20261011_FID002_CROSSCHECK_GROK.md) |
| CONS | LVL-CONS-005 — Cross-check LVL-FID-002 v0.1 (Pilot) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-005_20261011_FID002_CROSSCHECK_PILOT.md](consultations/LVL-CONS-005_20261011_FID002_CROSSCHECK_PILOT.md) |
| CONS | LVL-CONS-006 — Cross-check LVL-FID-002 v0.1 (GPT) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-006_20261011_FID002_CROSSCHECK_GPT.md](consultations/LVL-CONS-006_20261011_FID002_CROSSCHECK_GPT.md) |
| CONS | LVL-CONS-007 — Cross-check LVL-FID-005 v0.1 / v0.2 (Pilot) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-007_20261011_FID005_CROSSCHECK_PILOT.md](consultations/LVL-CONS-007_20261011_FID005_CROSSCHECK_PILOT.md) |
| CONS | LVL-CONS-008 — Cross-check LVL-FID-005 v0.3 (GPT) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-008_20261011_FID005_CROSSCHECK_GPT.md](consultations/LVL-CONS-008_20261011_FID005_CROSSCHECK_GPT.md) |
| CONS | LVL-CONS-009 — Cross-check LVL-FID-005 v0.3 (Grok) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-009_20261011_FID005_CROSSCHECK_GROK.md](consultations/LVL-CONS-009_20261011_FID005_CROSSCHECK_GROK.md) |
| CONS | LVL-CONS-010 — Cross-check LVL-FID-003 v0.1 (Pilot) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-010_20261011_FID003_CROSSCHECK_PILOT.md](consultations/LVL-CONS-010_20261011_FID003_CROSSCHECK_PILOT.md) |
| CONS | LVL-CONS-011 — Cross-check LVL-FID-003 v0.1 (Grok) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-011_20261011_FID003_CROSSCHECK_GROK.md](consultations/LVL-CONS-011_20261011_FID003_CROSSCHECK_GROK.md) |
| CONS | LVL-CONS-012 — Cross-check LVL-FID-003 v0.1 (GPT): "Dựa vào đâu để coi gold là chuẩn?" | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-012_20261011_FID003_CROSSCHECK_GPT.md](consultations/LVL-CONS-012_20261011_FID003_CROSSCHECK_GPT.md) |
| CONS | LVL-CONS-013 — Cross-check LVL-FID-004 v0.1 (Pilot) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-013_20261011_FID004_CROSSCHECK_PILOT.md](consultations/LVL-CONS-013_20261011_FID004_CROSSCHECK_PILOT.md) |
| CONS | LVL-CONS-014 — Cross-check LVL-FID-004 v0.1 (Grok) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-014_20261011_FID004_CROSSCHECK_GROK.md](consultations/LVL-CONS-014_20261011_FID004_CROSSCHECK_GROK.md) |
| CONS | LVL-CONS-015 — Cross-check LVL-FID-004 v0.1 (GPT) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-015_20261011_FID004_CROSSCHECK_GPT.md](consultations/LVL-CONS-015_20261011_FID004_CROSSCHECK_GPT.md) |
| CONS | LVL-CONS-016 — Cross-check LVL-FID-009 v0.4 (Grok) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-016_20261011_FID009_CROSSCHECK_GROK.md](consultations/LVL-CONS-016_20261011_FID009_CROSSCHECK_GROK.md) |
| CONS | LVL-CONS-017 — Cross-check LVL-FID-009 v0.4 (GPT) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-017_20261011_FID009_CROSSCHECK_GPT.md](consultations/LVL-CONS-017_20261011_FID009_CROSSCHECK_GPT.md) |
| CONS | LVL-CONS-018 — Phản biện thiết kế chia dữ liệu FID-009 v0.4 (câu hỏi đầy đủ ngữ cảnh) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-018_20261011_FID009_REQUEST.md](consultations/LVL-CONS-018_20261011_FID009_REQUEST.md) |
| CONS | LVL-CONS-019 — Đánh giá cuối LVL-FID-009 v0.5 (GPT) | v1.0 | DONE |  | 2026-10-11 | [LVL-CONS-019_20261011_FID009V05_REVIEW_GPT.md](consultations/LVL-CONS-019_20261011_FID009V05_REVIEW_GPT.md) |
| DS | LVL-DS-001 — Hydro-Québec CableInspect-AD (dataset thử / dự án mô phỏng) + gói chia dùng chung v1 | v0.1 | DRAFT |  | 2026-10-11 | [LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md](datasets/LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md) |
| REF | LVL-REF-001 — Qwen3-VL: model card, licence, cỡ chạy được trên RTX 2060 6 GB | v1.1 | DONE |  | 2026-10-11 | [LVL-REF-001_20261011_QWEN3_VL_MODEL_CARD.md](references/LVL-REF-001_20261011_QWEN3_VL_MODEL_CARD.md) |
| EXP | LVL-EXP-001 — Cold start mô phỏng trên Hydro: Qwen zero-shot tìm vật theo từng lớp, chấm trên gold, so GPT | v1.2 | APPROVED | ĐẠT | 2026-10-11 | [LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/](../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579) |
| RPT | LVL-RPT-001 — Lưu đồ pipeline end-to-end LineVue_Label | v0.1 | DRAFT |  | 2026-10-11 | [LVL-RPT-001_20261011_PIPELINE_E2E/](reports/LVL-RPT-001_20261011_PIPELINE_E2E) |
| RPT | LVL-RPT-002 — Khảo sát SL3-2: kết quả VLM / detector đã đo ở Auto_Label và phần còn thiếu của họ Qwen | v0.1 | DRAFT |  | 2026-10-11 | [LVL-RPT-002_20261011_KHAO_SAT_QWEN/](reports/LVL-RPT-002_20261011_KHAO_SAT_QWEN) |
| RPT | LVL-RPT-003 — Kế hoạch end-to-end + Gantt (hôm nay 11/10 và lộ trình S1–S4) | v0.2 | SUPERSEDED |  | 2026-10-11 | [LVL-RPT-003_20261011_KE_HOACH_GANTT/](reports/LVL-RPT-003_20261011_KE_HOACH_GANTT) |
| RPT | LVL-RPT-004 — Lưu đồ dự án v2: đề bài James + thiết kế LVL + dữ liệu vào | v0.4 | DRAFT |  | 2026-10-11 | [LVL-RPT-004_20261011_LUU_DO_DU_AN/](reports/LVL-RPT-004_20261011_LUU_DO_DU_AN) |
