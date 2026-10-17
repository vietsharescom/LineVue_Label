# NAME_MAP — sổ tên cũ → tên mới (và tệp đã xoá)
Quy tắc: docs/iso/AIMS_MANUAL.md §5. Mỗi lần đổi tên / chuyển chỗ / xoá tệp → 1 dòng ở đây **cùng commit**. Mã tài liệu (ID) không đổi khi đổi tên tệp.

| Ngày | Tên / vị trí cũ | Tên / vị trí mới | Lý do | Commit |
|---|---|---|---|---|
| 2026-10-16 | `experiments/LVL-EXP-002_*/Meetingreport_v1.1_EN_Oct1426.docx` (chưa vào git) | `docs/records/reports/LVL-RPT-010_20261014_MEETING_COLD_START_GOOD_ENOUGH/Meetingreport_v1.1_EN_Oct1426.docx` | báo cáo họp → reports (AIMS v2.2 E8, Andy #444) | `9b47b55` |
| 2026-10-16 | `experiments/LVL-EXP-003_*/report_v1.2.docx`, `LVL-EXP-004_*/report_v1.0.docx`, `LVL-EXP-005_*/report_v1.1.docx` + `report_v1.2.docx`, `LVL-EXP-006_*/report_v1.1.docx` | **xoá** (bản Word cũ; git giữ: `704ab17`, `3bbc7ec`, `c809e5a`) | chỉ giữ Word mới nhất (CA-015 R2, Andy #445) | `9b47b55` |
| 2026-10-11 | `docs/records/cal_inputs/` (CAL-RPT-023, 024, 025 + `_v0.7.docx`), `docs/iso/fig/` (7 hình), `docs/iso/CAL_REFERENCES.md`, `docs/features/LVL-FID-001_20261011_CLASS_CONTRACT_PROJECT_CONFIG.md`, `docs/records/source/261007_NEWPIPELINE.md` | **đã xoá** — mốc trước khi xoá: git `3947906` | Andy: "làm lại từ đầu xoá hết những phần của claude từ auto lable thiết kế trên dự án này. Làm mới hoàn toàn để không bị nhiễm confused sau này" (CA-004) | (commit làm lại) |
| 2026-10-11 | `docs/iso/SRS.md` v2.0, `docs/iso/SOFTWARE_ARCHITECTURE.md` v1.0 (dựng từ dự án cũ) | viết mới cùng tên: SRS v0.1, SOFTWARE_ARCHITECTURE v0.1 (chỉ từ `docs/records/source/`); mã yêu cầu mới SRS-CS / ST1 / ST2 / P1 — **mã cũ SRS-G0 / S1 / S2 / OUT / NFR bỏ, không dùng lại** | như trên | (commit làm lại) |
| 2026-10-10 | `docs/cl04_context/source/`, `cal_inputs/`, `consultation/`, `COPY_MANIFEST.md` | `docs/records/source/`, `cal_inputs/`, `consultation/`, `COPY_MANIFEST.md` | tổ chức theo khuôn Euka (Andy) | (commit tổ chức lại) |
| 2026-10-10 | `docs/cl02_normative_references/CAL_REFERENCES.md` | `docs/iso/CAL_REFERENCES.md` | như trên | như trên |
| 2026-10-10 | `docs/cl08_operation/fig/` | `docs/iso/fig/` | như trên | như trên |
| 2026-10-10 | `docs/records/LATEST_SESSION.md` + `PENDING.md` | gộp vào `PROJECT_STATUS.md` (đã xoá 2 tệp) | một file trạng thái (khuôn Euka) | như trên |
| 2026-10-10 | `docs/iso/BRS.md` + `SRS.md` + `RTM.md` (bản 1) | gộp → `docs/iso/DE_BAI.md` → đổi tên `docs/iso/SRS.md` | rút gọn; "chỉ cần 1 theo iso", "bỏ tên đề bài" (Andy) | như trên |
| 2026-10-10 | `docs/iso/SOFTWARE_ARCHITECTURE.md` (bản 1) + `SOFTWARE_DESIGN.md` | gộp → `KIEN_TRUC.md` → đổi tên `docs/iso/SOFTWARE_ARCHITECTURE.md` | như trên | như trên |
| 2026-10-10 | `docs/iso/AI_ASSISTANT_CONTROL.md` | gộp vào `docs/iso/AIMS_MANUAL.md` §8 (đã xoá) | một sổ tay quản lý | như trên |
| 2026-10-10 | `PROJECT_INFO_FORM.md`, `PROJECT_KICKOFF.md` | đã xoá — nội dung vào `docs/iso/SRS.md` | Andy: "bỏ đi", kickoff không cần | như trên |
| 2026-10-10 | `docs/cl01…cl10/`, `docs/_template_iso/`, `START_ENGINE.md`, `QUICK_REFERENCE.md`, `AGENTS.md`, `LINEAGE.md`, `CLAUDE_INIT_PROMPT.md`, `CLAUDE_SYNC_PROMPT.md`, `scripts/*.ps1`, `session_end.ps1` | đã xoá (template không dùng) | Andy: "không dùng thì xoá"; gốc ở `D:\ISO_framework` tag `iso-framework-v1.1` | như trên |
| 2026-10-10 | `src/`, `tests/`, `prompts/`, `config/`, `conftest.py`, `.vscode/` (động cơ agent LLM + thư viện template) | đã xoá; `tests/` mới chỉ có `test_check_docs.py` | Andy: "dư thì xoá", "template không dùng bỏ cho gọn" | như trên |
| 2026-10-10 | `docs/records/consultation/261007_NEWPIPELINE.md` | `docs/records/source/261007_NEWPIPELINE.md` | bản tư vấn cũ chép từ CAL là nguồn đầu vào; thư mục tư vấn mới là `consultations/` theo AIMS_MANUAL §12 | (commit tổ chức lại) |
| 2026-10-10 | `docs/records/experiments/`, `docs/records/exp_data/` (chưa có hồ sơ) | `experiments/LVL-EXP-…/` (một mã một thư mục, trong git); phần nặng `runs/` ngoài git | AIMS_MANUAL v1.7 §13.1 — Andy: "cùng 1 thử nghiệm lưu quá nhiều nơi" | (commit tổ chức lại) |
| 2026-10-10 | `docs/records/sessions/LVL-SES-20261010-01.md`, `docs/records/daily/LVL-DAY-20261010.md` | `docs/records/sessions/2026-10/…`, `docs/records/daily/2026-10/…` | thư mục tháng (AIMS_MANUAL v1.8 §4) | (commit tổ chức lại) |
