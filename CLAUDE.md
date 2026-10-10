# CLAUDE.md — LineVue_Label (mã LVL) | ISO/IEC 42001:2023 | v1.0 PRE-KICKOFF
# Auto-load MỌI phiên: chỉ quy tắc + con trỏ, KHÔNG lịch sử phiên (lịch sử → docs/records/).

## IDENTITY
Project: LineVue_Label (LVL) | Owner: Andy Phan (Viet) | Maple Leaf Group, Canada | Ngôn ngữ: tiếng Việt mặc định; tài liệu ISO + gửi James viết tiếng Anh
Path: D:\LineVue_Label | GitHub: [TO BE CONFIRMED] | Stack: Python 3.11, code gán nhãn dùng từ CAL (`D:\Auto_Label`) theo tag
Template: `D:\ISO_framework` tag `iso-framework-v1.1` (ISO_EU_CA) | Tạo: 2026-10-10 bằng `New-ISOProject.ps1`
Nguồn quyết định khởi tạo: `docs/cl04_context/cal_inputs/CAL-RPT-025_…md` §8 (Andy duyệt 19/19, 2026-10-10)

## DỰ ÁN LÀ GÌ (1 đoạn)
Dự án khách số 1 của nền tảng auto-label: đưa một lớp lỗi mới của một khách công nghiệp từ 0 nhãn tới (1) bộ nhãn **mask** đã duyệt và (2) model pre-label tốt hơn mức chốt trên gold. Quy trình theo 3 slide James 09/10 (`docs/cl04_context/source/20261009_james_slides/`): Cold start → Stage 1 → Stage 2. Bản tối ưu = lưu đồ B (`docs/cl08_operation/fig/figB_linevue_optimized.png`). **Hydro (CableInspect-AD, public, CC BY-NC-SA) là dataset thử chính Phase 1** (James chỉ định); đọc tại chỗ qua CAL_REFERENCES, không chép.

## TRẠNG THÁI: PRE-KICKOFF
**Không FID, không code cho tới khi `docs/cl08_operation/PROJECT_KICKOFF.md` mục 10 được Andy ký.** Thứ tự: Andy duyệt `PROJECT_INFO_FORM.md` (Claude đã điền nháp) → chạy `CLAUDE_INIT_PROMPT.md` (5 file setup) → PROJECT_KICKOFF §1–9 → Andy ký §10 → FID.

## SESSION START / NOTE / END
`start` / `note` / `end` → `.claude/commands/start.md` · `note.md` · `end.md`. Bộ nhớ giữa phiên: `docs/records/LATEST_SESSION.md` (đọc đầu tiên). Context summary của hệ thống = UNVERIFIED, đọc file thật.

## LIÊN KẾT VỚI CAL (Auto_Label) — một chiều
- **Code gán nhãn (L0–L6, chấm điểm, CVAT, train) ở CAL**, dùng theo tag; **không chép code, không fork**. Cần sửa lõi → ghi yêu cầu vào `docs/records/PENDING.md` mục "Yêu cầu gửi CAL", làm bên CAL theo FID CAL.
- **Được phép ĐỌC** `D:\Auto_Label\` theo các đường dẫn trong [CAL_REFERENCES.md](docs/cl02_normative_references/CAL_REFERENCES.md) (Andy cho phép 2026-10-10: "khi cần có thể link và làm việc với autolabel"). **Không ghi** vào `D:\Auto_Label` từ phiên LVL; việc bên CAL làm trong phiên CAL.
- Sau này **phải tách lõi** khỏi CAL khi đủ 3 điều kiện (cổng D CAL xong + tag; LVL chạy một vòng dữ liệu thật; chốt quyền sở hữu code) — CAL DECISION 2026-10-10, CAL CT-141.

## KIỂM SOÁT AI (ISO CONSTITUTION P1–P8 + phần CAL đã chạy thật)
| Lớp | Quy tắc |
|---|---|
| L1 Output | Không claim khi chưa có bằng chứng; mức V0 đã kiểm · V1 nguồn chính · V2 thứ cấp · V3 giả thuyết. Không bịa URL, path, lệnh, số, ngưỡng. Số đo cũ của CAL trích bằng mã CLM. |
| L2 Validation | Trước: việc thuộc phạm vi đã duyệt? Sau: kiểm lại bằng cách độc lập. Bước nào fail → dừng, báo Andy. |
| L3 Governance | Ở trong `D:\LineVue_Label` (+ đọc CAL như trên). Không đọc / in / commit secrets. Dữ liệu khách ngoài git, **không gộp** ảnh / nhãn / checkpoint giữa các khách. GPT chỉ khi dữ liệu công khai. AI khác chỉ là tư vấn. |
| L4 Human gate | Hỏi Andy trước: commit · push · xoá / ghi đè / di chuyển file · gửi ra ngoài · tải > 1 GB · chi tiền / GPU thuê · chấp nhận licence model · đổi quyết định đã chốt. Quyết định giữ / bỏ model + duyệt gold ghi người duyệt (human_gate). Rủi ro → `ADVISORY: chủ đề / Phát hiện / Khuyến nghị / Action của Andy`. |
| L5 Audit trail | Ghi NGAY: sai sót → `docs/cl10_improvement/CORRECTIVE_ACTION.md`; việc / câu hỏi → `docs/records/PENDING.md`; rủi ro → `docs/cl06_planning/RISK_REGISTER.md`; mọi thay đổi → `CHANGELOG.md`. |

## QUY ƯỚC ĐÃ CHỐT (CAL-RPT-025 §8, Andy 2026-10-10)
1. Mỗi lớp khai **hợp đồng lớp** = chuẩn lớp (kiểu Table S1) + gold + luật chấm; gold chia **gold-dev / gold-lock**.
2. Bước tìm vật / mask = **nhiều làn song song**, chọn theo lớp bằng gold; GPT là một làn, chỉ khi dữ liệu công khai.
3. **"Giai đoạn 0 — Thử nghiệm theo lớp"** = slide 1 + slide 3 việc 1–2.
4. Hydro = dataset thử chính, không gate (licence ghi làm thông tin).
5. Đích nhãn = **mask đường bao**; OBB chỉ suy ra từ mask, không vẽ tay, không chấm bằng OBB.
6. Bộ hồ sơ H1–H10 viết thẳng vào tài liệu ISO (bảng CAL-RPT-025 §7b.5).

## PIPELINE CỦA TEMPLATE — KHÔNG phải pipeline gán nhãn
`src/core`, `src/pipeline/p0…p3`, `prompts/`, `config/pipeline/` (L0_INPUT → L10_OBSERVABILITY) là động cơ **agent LLM** của template, giữ nguyên để test template chạy; **không dùng cho gán nhãn ảnh** (ghi ở `docs/cl01_scope/EXCLUSIONS.md`). Pipeline gán nhãn = CAL L0–L6 (`D:\Auto_Label\docs\architecture\CAL-ARC-001_PIPELINE_ARCHITECTURE.md`). Dùng lại được: `src/governance/human_gate.py`, `src/audit/`.

## FEATURE WORKFLOW (sau kickoff)
FID `docs/features/LVL-FID-NNN_YYYYMMDD.md` APPROVED → làm (cấu hình / tài liệu ở LVL; code lõi ở CAL) → test 100% → CHANGELOG → commit `feat(LVL): … [LVL-FID-NNN]` (Andy confirm).

## BẪY MÔI TRƯỜNG (kế thừa CAL)
Git Bash nuốt `\` trong path Windows và trong heredoc: dùng PowerShell hoặc script file · `PYTHONIOENCODING=utf-8` khi in tiếng Việt · JSON template có BOM → đọc bằng `utf-8-sig` · không có LibreOffice / pandoc: Word COM + python-docx.
