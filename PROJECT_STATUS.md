# PROJECT_STATUS.md — LineVue_Label (LVL)
# File này là "trí nhớ" của Claude cho dự án — đọc ở SESSION START, cập nhật ở SESSION END.
# Một file duy nhất cho: trạng thái hiện tại · việc cần làm tiếp · việc mở (PA / CT / TP / CALREQ) · sai sót (CA) · lịch sử.
# Mục "LỊCH SỬ" chỉ CỘNG THÊM dòng mới (mới nhất trên đầu), không xoá dòng cũ.
# ============================================================================

## DỰ ÁN LÀ GÌ
Dự án khách số 1 của nền tảng auto-label: đưa một lớp lỗi mới của một khách công nghiệp từ 0 nhãn tới bộ nhãn
**mask** đã duyệt + model pre-label đạt mức chốt trên gold. Quy trình theo slide James 09/10 (Giai đoạn 0 →
Stage 1 → Stage 2). Yêu cầu dự án (SRS): [docs/iso/SRS.md](docs/iso/SRS.md); kiến trúc: [docs/iso/SOFTWARE_ARCHITECTURE.md](docs/iso/SOFTWARE_ARCHITECTURE.md). Code gán nhãn lõi ở CAL (`D:\Auto_Label`), dùng
theo tag — đường dẫn: [docs/iso/CAL_REFERENCES.md](docs/iso/CAL_REFERENCES.md).

## WORKING_ON (đọc ĐẦU TIÊN — AIMS_MANUAL §11)
**Commit phần tổ chức lại** (Andy "commit", 2026-10-10, phiên LVL đầu tiên) — `git add -A` + commit `docs(LVL): bo ISO tinh gon …`; pytest 16 passed trước khi commit.

## HÀNG ĐỢI PHIÊN (AIMS_MANUAL §11b — mọi việc Andy giao trong phiên, kể cả nhắn giữa chừng; tối đa 1 ĐANG LÀM)
| # | Việc (lời Andy, rút gọn) | Giao lúc | Trạng thái |
|---|---|---|---|
| 1 | "commit" — commit toàn bộ phần tổ chức lại (VIỆC TIẾP #2) | 2026-10-10 | ĐANG LÀM |

## TRẠNG THÁI HIỆN TẠI (cập nhật: 2026-10-10)
- **Giai đoạn:** 3 tài liệu nền DRAFT — `docs/iso/SRS.md` (yêu cầu + truy vết), `SOFTWARE_ARCHITECTURE.md`, `AIMS_MANUAL.md` v1.3 (sổ tay quản lý) — **chờ Andy duyệt SRS + AIMS_MANUAL**. Chưa FID, chưa code, chưa dữ liệu LineVue.
- **Git:** xem `git log --oneline -3`. Template: `D:\ISO_framework` tag `iso-framework-v1.1`. CAL tham chiếu: `8fc60d7`.
- **Test:** `python -m pytest tests -q` (test các thư viện quản trị giữ lại) — **16 passed** (V0, 2026-10-10 phiên LVL đầu tiên; trước khi dọn: 137 → 94 → 16).
- **Cấu trúc:** theo khuôn `D:\Euka_Email_Intelligence` (Andy 10/10): `docs/iso/` tài liệu nền · `docs/features/` FID · `docs/records/` RECORD + nguồn · `PROJECT_STATUS.md` trạng thái. Phần thừa của template ISO đã xoá (Andy: "không dùng thì xoá"); template gốc ở `D:\ISO_framework` tag `iso-framework-v1.1`.

## VIỆC CẦN LÀM TIẾP (đọc ở mỗi SESSION START)
1. **Kiểm hook chạy thật** (CT-004): mở phiên ở `D:\LineVue_Label` phải thấy "[LVL memory digest]"; mỗi lượt thấy "[LVL nhắc]" + "[Hàng đợi phiên]"; thử ghi tệp ngoài dự án phải bị chặn. Hỏng → sửa + ghi CA.
2. **Commit** toàn bộ phần tổ chức lại (hỏi Andy) — `docs(LVL): bo ISO tinh gon …`.
3. **Jira** (AIMS_MANUAL §14): Andy cài Jira Cloud (Free) + connector cho Claude Code (PA-002) → Claude tạo project LVL, Epic theo BO / tầng, issue theo SRS chưa làm (CT-005), thử 2 tuần.
4. Andy duyệt `docs/iso/SRS.md` + `docs/iso/AIMS_MANUAL.md` v1.9 (PA-001) → LVL-FID-001 (hợp đồng lớp + cấu hình dự án cho Hydro).
5. Đo Qwen3-VL bằng thư mục `experiments/LVL-EXP-001_…` + `scripts/run_exp.py` (CT-002).

## VIỆC MỞ
| ID | Việc | Ai | Trạng thái |
|---|---|---|---|
| PA-001 | Duyệt `docs/iso/SRS.md` + `docs/iso/AIMS_MANUAL.md` v1.9 (DRAFT 10/10) | Andy | OPEN |
| PA-002 | Cài Jira Cloud (gói Free, kiểm trang chính thức) + connector Jira cho Claude Code; tự nhập API token (Claude không đọc); cho phép Claude ghi lên Jira (§14 J6) | Andy | OPEN |
| CT-001 | Sau PA-001: LVL-FID-001 + SOFTWARE_ARCHITECTURE §5 + cột truy vết SRS §3 | Claude | OPEN |
| CT-002 | Đọc model card Qwen3-VL (licence, cỡ chạy được 6 GB); cập nhật CAL-PLN-008 (đo Qwen3-VL thay / thêm Qwen2.5-VL) | Claude | OPEN |
| CT-003 | Khi Andy duyệt CAL-PLN-008: chép sang `docs/records/`, cập nhật CAL_REFERENCES | Claude | OPEN |
| CT-004 | Kiểm hook `.claude/settings.json` chạy thật trong phiên LVL đầu tiên (SessionStart, UserPromptSubmit, chặn ghi ngoài, chặn commit đỏ); hỏng → sửa + ghi CA | Claude | OPEN |
| CT-005 | Sau PA-002: kiểm connector chạy với gói Free; tạo project LVL + Epic (BO / tầng) + issue (SRS chưa làm, CT / PA mở); bỏ tiến độ viết tay theo §14 J1; đo J7 sau 2 tuần | Claude | OPEN |
| CT-006 | Tách **template ISO cải tiến** từ LVL (sau khi hook đã kiểm thật CT-004 + chạy ổn 1–2 tuần): giữ phần chung — CLAUDE.md khung, `docs/iso/AIMS_MANUAL.md` (bỏ nội dung riêng LVL), mẫu FID / EXP / DS / REF / CONS, `scripts/` (check_docs, session_digest, hook_guard, run_exp), `tests/`, `.claude/` (settings + start / note / end), cây thư mục + `.gitignore`, PROJECT_STATUS / NAME_MAP / SENT_LOG rỗng; bỏ SRS / SOFTWARE_ARCHITECTURE / CAL_REFERENCES / hồ sơ LVL; thêm hướng dẫn tạo dự án mới. Vị trí + tên do Andy chọn (vd `D:\ISO_lean_template`). Andy sao chép hoặc Claude làm khi Andy bảo | Claude | OPEN |
| TP-001 | Câu hỏi James (BRS OPN-01…07 = CAL TP-027 + CAL-RPT-023 §9 câu 1–9) | Andy | OPEN |

### YÊU CẦU GỬI CAL (CALREQ — làm bên CAL theo CAL-FID, sau cổng D của CAL)
| ID | Yêu cầu | SRS | Mã dự kiến ở CAL |
|---|---|---|---|
| CALREQ-001 | Cấu hình dự án + trạng thái lớp | SRS-G0-001, 004 | FID-114 |
| CALREQ-002 | Làn tìm vật zero-shot song song | SRS-G0-105 | FID-220 |
| CALREQ-003 | Gold builder theo lớp, gold-dev / gold-lock, nhật ký đọc | SRS-G0-102, 103 | FID-612 |
| CALREQ-004 | Cổng good-enough PASS / FAIL / INCONCLUSIVE | SRS-G0-111 | FID-613 |
| CALREQ-005 | Tách dự án (`pid`, chặn đọc chéo, chặn API khi on-prem) | SRS-G0-008, 107 | FID-906 |
| CALREQ-006 | Xuất OBB suy ra từ mask | SRS-OUT-002 | FID-508 |
| CALREQ-007 | Kích hoạt train lại theo N + tỉ lệ sửa; giữ model theo lớp | SRS-S2-003, 004 | sửa FID-703 |
| CALREQ-008 | Chế độ gán tay trong CVAT khi cold start FAIL | SRS-S1-002 | sửa FID-502 |

## QUYẾT ĐỊNH (kế thừa CAL-RPT-025 §8, Andy duyệt 19/19 ngày 2026-10-10)
Nguyên văn: [docs/records/cal_inputs/CAL-RPT-025_…md](docs/records/cal_inputs/CAL-RPT-025_20261010_LINEVUE_STEP_ANALYSIS_MIGRATION_PLAN.md) §8. Tóm tắt:
1. Mỗi lớp khai **hợp đồng lớp** = chuẩn lớp + gold + luật chấm; gold chia **gold-dev / gold-lock**.
2. Làn tìm vật / mask chạy **song song**, chọn theo lớp bằng gold; GPT chỉ khi dữ liệu công khai.
3. "**Giai đoạn 0 — Thử nghiệm theo lớp**" = slide 1 + slide 3 việc 1–2.
4. Hydro = dataset thử chính (James chỉ định), công khai, không ràng buộc thêm.
5. Thư mục `D:\LineVue_Label`, repo riêng; code lõi ở CAL theo tag; tách lõi sau khi đủ điều kiện (CAL CT-141).
6. Andy 2026-10-10: ISO **đơn giản** theo nhu cầu quản lý tài liệu (cấu trúc, đặt tên, truy vết), bắt chước Euka; **đề bài là cốt lõi**; PROJECT_KICKOFF không cần.

7. **Andy 2026-10-10:** sẽ **sao một bản bộ ISO tinh gọn của LVL làm template ISO cải tiến** cho các dự án sau, thay cho bản gốc `D:\ISO_framework` ("bản gốc nặng quá") → CT-006.

## SAI SÓT (CA)
| ID | Ngày | Sai sót | Khắc phục | Trạng thái |
|---|---|---|---|---|
| — | — | (chưa có) | — | — |

## LỊCH SỬ (mới nhất trên đầu)
- **2026-10-10 (chốt phiên tạo dự án):** AIMS_MANUAL v1.9 (§14 Jira nguồn duy nhất cho tiến độ, thử 2 tuần); bàn giao sang cửa sổ LVL. Chi tiết: [LVL-SES-20261010-02](docs/records/sessions/2026-10/LVL-SES-20261010-02.md).
- **2026-10-10 (lưu trữ):** AIMS_MANUAL v1.7 §13 — thí nghiệm một mã một thư mục (`experiments/`, run_exp.py tự ghi RUN_INFO, INDEX có cột kết luận), thẻ dataset, tài liệu tham khảo, cửa vào `_inbox/` — Andy: "cùng 1 thử nghiệm lưu quá nhiều nơi… cách tối ưu của dân coding chuyên nghiệp… ghi vào quy định ISO".
- **2026-10-10 (tư vấn kiểm chéo):** AIMS_MANUAL v1.6 §12 — mỗi lượt tư vấn 1 tệp chính `LVL-CONS-NNN` (câu hỏi Q1… theo khuôn, bảng đối chiếu có cột kiểm chứng bắt buộc, kết luận, không nhận vì sao) + thư mục nguyên văn; luật C1–C6; check_docs kiểm; test 12 passed.
- **2026-10-10 (chống trôi việc):** thêm HÀNG ĐỢI PHIÊN + AIMS_MANUAL §11b (ghi mọi việc ngay, 1 việc đang làm, dòng tình trạng cuối mỗi câu trả lời, cuối phiên việc chưa xong → VIỆC MỞ); hook nhắc mỗi lượt in hàng đợi — Andy: "việc đang chat bị trôi do phát sinh việc khác và Claude cũng quên".
- **2026-10-10 (chống AI quên):** AIMS_MANUAL v1.4 §8 — thẻ nhắc 5 lớp, quy tắc O01–O09 / V / G / H / A, ai quản lý lớp nào; hook tự nạp trạng thái + thẻ nhắc (mở phiên, sau compact), 1 dòng nhắc mỗi lượt, chặn ghi ngoài dự án, chặn commit khi đỏ; test 10 passed; hook chưa thử trong phiên LVL thật (phiên này chạy từ CAL).
- **2026-10-10 (bộ ISO tinh gọn):** AIMS_MANUAL v1.3 (vai trò, trình tự, hồ sơ theo loại, đặt tên + phiên bản, bảng đăng ký đường dẫn, truy vết, 5 lớp + ai quản lý, kiểm tra bằng code, mở / đóng phiên); xoá phần template còn lại; `scripts/check_docs.py` + test; NAME_MAP, SENT_LOG, INDEX; LVL-SES-20261010-01, LVL-DAY-20261010. Chi tiết: [LVL-SES-20261010-01](docs/records/sessions/2026-10/LVL-SES-20261010-01.md).
- **2026-10-10 (dọn code template, Andy "dư thì xoá"):** xoá động cơ agent LLM của template (src/pipeline, src/adapters, src/core orchestrator / guard / resolver / state_machine, src/traceability, src/validation, prompts/, config/pipeline|schemas|contracts) + test của chúng (compliance, integration, traceability, validation, 3 hàm test gọi orchestrator / critic); giữ governance / audit / documents / reporting / risk; test 137 → 94 passed. Ghi "code ở đâu" vào SOFTWARE_ARCHITECTURE §4b.
- **2026-10-10 (dọn):** đổi tên theo ISO: `docs/iso/SRS.md` (yêu cầu + truy vết, thay DE_BAI) và `SOFTWARE_ARCHITECTURE.md` (thay KIEN_TRUC); xoá PROJECT_INFO_FORM và cả thư mục `docs/_template_iso/` (54 tệp template không dùng) — Andy: "chỉ cần 1 theo iso", "bỏ tên đề bài", "không dùng thì xoá".
- **2026-10-10 (rút gọn, Andy "có thể rút gọn không" → ok):** gộp BRS + SRS + RTM → `docs/iso/SRS.md`; SOFTWARE_ARCHITECTURE + SOFTWARE_DESIGN → `docs/iso/SOFTWARE_ARCHITECTURE.md`; AI_ASSISTANT_CONTROL → CLAUDE.md; xoá 6 tệp đã gộp (còn trong git history); sửa liên kết ở README, CLAUDE.md, PROJECT_STATUS, lệnh end / note, FID_TEMPLATE; CAL RPT-025 ghi v0.8c.
- **2026-10-10 (tạo dự án, từ phiên CAL 29):** tạo repo từ template `iso-framework-v1.1` (`New-ISOProject.ps1`); chép 17 tệp hồ sơ từ CAL @ `8fc60d7` (`docs/records/COPY_MANIFEST.md`); CAL_REFERENCES; commit `338b216`. Cùng ngày, theo Andy: bỏ hướng PROJECT_KICKOFF, tổ chức lại theo khuôn Euka (`docs/iso/` BRS = đề bài, SRS theo tầng, SAD, SDD khung, RTM STUB, AI_ASSISTANT_CONTROL; gộp LATEST_SESSION + PENDING vào file này; cl01…cl10 → `docs/_template_iso/`).
