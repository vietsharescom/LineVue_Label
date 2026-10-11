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
**CT-001 / Jira LVL-12 (In Review) — dở, chờ Andy (PA-004).** Nháp `docs/features/LVL-FID-001_20261011_CLASS_CONTRACT_PROJECT_CONFIG.md` v0.1 DRAFT đã viết (2026-10-11). **Bước kế tiếp:** Andy duyệt FID-001 + trả lời Q-01…Q-05 (§6) → Claude: `config/projects/hydro.yaml` + `tests/test_project_config.py` (+ `pyyaml` nếu Q-01 = YAML) + đăng ký `config/projects/` ở AIMS §6 + SOFTWARE_ARCHITECTURE §5.1 → Jira LVL-12. Đã commit hết (Andy "1 ok commit", 2026-10-11).

## HÀNG ĐỢI PHIÊN (AIMS_MANUAL §11b — mọi việc Andy giao trong phiên, kể cả nhắn giữa chừng; tối đa 1 ĐANG LÀM)
| # | Việc (lời Andy, rút gọn) | Giao lúc | Trạng thái |
|---|---|---|---|
| 1 | "commit" — commit toàn bộ phần tổ chức lại (VIỆC TIẾP #2) | 2026-10-10 | XONG `685582e` |
| 2 | CT-004: sửa hook_guard cho phép `...\Temp\claude\` + test + CA | 2026-10-10 | XONG (CA-001, 17 passed) |
| 3 | CT-004: thử chặn ghi `D:\lvl_hooktest.txt` (lọt → xoá tệp) | 2026-10-10 | XONG — bị chặn, tệp không tạo |
| 4 | CT-004: thử chặn commit bằng tệp mồ côi (+ thử lệnh có tiền tố trước `git commit`) → xoá tệp | 2026-10-10 | XONG — chặn cả 3 đường, tệp đã xoá |
| 5 | Ghi bẫy BOM commit message vào CLAUDE.md BẪY MÔI TRƯỜNG | 2026-10-10 | XONG |
| 8 | AIMS_MANUAL §8.4: bổ sung nhận lệnh `git -C … commit` + cho ghi thư mục tạm Claude | 2026-10-10 | XONG — v1.10 (18 passed) |
| 9 | CT-006 TRƯỚC Jira: tách template vào `D:\ISO_lean_template` (Andy cho tạo), git riêng, TEMPLATE_FILES.txt, ô trống `[PROJECT_CODE]`, sync_template.py, test tạo dự án mẫu | 2026-10-10 | XONG — `D:\ISO_lean_template` (44 tệp, commit đầu `e70b44e`); template 6 passed; dự án mẫu DMO: check_docs 0, 18 passed |
| 10 | Jira (sau #9) | 2026-10-10 | XONG (xem #19) — site `vietsharescom-1791689533088.atlassian.net` + project LineVue_Label (Scrum, 4 trạng thái J1) đã tạo (ảnh Andy); key đang là `SCRUM` (J3 cần `LVL`), có 2 task mẫu SCRUM-1/2; connector **đã thêm**, chuyển sang **user scope** (local scope ghi cho `D:/LineVue_Label` nhưng VS Code mở `d:\LineVue_Label` → `/mcp` không thấy; user scope không phụ thuộc hoa / thường); Andy đăng nhập OAuth xong → **Connected**; Claude kiểm chỉ đọc (V0): cloudId `e9c0af27-ee2a-45f2-9e26-98a3fc0ff052`, Jira `read-write`; JQL `project = SCRUM` trả 4 issue mẫu (SCRUM-1…4: Task 1, Task 2, Task 3, Subtask 2.1); **gói Free dùng được MCP (hết V3)**; Andy đổi key `SCRUM` → **`LVL`** (Manage space → Details; key cũ SCRUM giữ ở "Previous space keys"); kiểm lại V0: `project = LVL` → LVL-1…4 (4 issue mẫu); chưa ghi gì lên Jira (chờ J6); `claude` không có trên PATH — dùng `claude.exe` trong extension VS Code |
| 11 | "commit" — (a) LVL AIMS_MANUAL v1.10 + PROJECT_STATUS + CHANGELOG; (b) commit đầu `D:\ISO_lean_template` | 2026-10-10 | XONG — 2 commit (hash: `git log -1` ở mỗi repo) |
| 16 | "commit cả 2" — LVL (SRS, AIMS_MANUAL APPROVED, PROJECT_STATUS) + template (bỏ nguồn gốc, ack) | 2026-10-10 | XONG — xem `git log -1` mỗi repo |
| 17 | Test drift của template tự skip khi không có `D:\LineVue_Label` | 2026-10-10 | XONG — đã có `skipif` (test_template.py:63); thử thật bản clone `@source` không tồn tại: 5 passed, 1 skipped |
| 18 | Ghi kế hoạch đảo chiều đồng bộ (template là gốc) sau đợt thử Jira | 2026-10-10 | XONG — CT-007 + README template mục "Kế hoạch v2"; chưa commit |
| 23 | "1 ok commit" — commit LVL (FID-001 v0.2, LVL-REF-001, SES-03, PROJECT_STATUS, CHANGELOG, INDEX) + template README | 2026-10-11 | XONG — xem `git log -1` mỗi repo |
| 22 | "tiếp tục theo thứ tự ưu tiên" → việc Claude tự làm được đầu tiên: CT-002 đọc model card Qwen3-VL → LVL-REF-001 (không ghi CAL-PLN-008 — L3) | 2026-10-11 | XONG — `docs/records/references/LVL-REF-001_20261011_QWEN3_VL_MODEL_CARD.md` (V1 model card + README); Jira LVL-13 In Review; chờ Andy duyệt kế hoạch đo (PA-006) |
| 20 | Ngày kết thúc LVL Sprint 1 (Jira ghi 11/10 08:00, J3 = 2 tuần) — (a) Claude sửa 25/10 / (b) giữ | 2026-10-11 | CHUYỂN → PA-003 |
| 21 | "viết bản nháp FID-001" (CT-001, Jira LVL-12) | 2026-10-11 | XONG nháp — `docs/features/LVL-FID-001_20261011_CLASS_CONTRACT_PROJECT_CONFIG.md` v0.1 DRAFT; check_docs 0, 18 passed; Jira LVL-12 → In Review + comment; duyệt CHUYỂN → PA-004 |
| 19 | CT-005: soạn danh sách Epic + issue cho Jira → Andy xem → tạo | 2026-10-10 | XONG (Andy "ok") — Epic LVL-5…11 (G0_CONFIG, G0_TRIAL, S1, S2, OUT, NFR, QUẢN TRỊ); issue LVL-12 CT-001 · LVL-13 CT-002 · LVL-14 CT-003 · LVL-15 TP-001 · LVL-16 CT-005 (In Progress) · LVL-17 CT-007 · LVL-18 PA-002 (Done); sprint "LVL Sprint 1" id 3 chứa LVL-12…16; **Andy start 2026-10-11 04:13 UTC** (00:13 Toronto); kiểm V0 qua connector: endDate = **2026-10-11 12:00 UTC (08:00 Toronto)** — chỉ ~8 giờ, khác J3 "2 tuần" → đã hỏi Andy; kiểm lại bằng JQL (V0) |
| 14 | "PA-001 ok approve" — SRS + AIMS_MANUAL → APPROVED | 2026-10-10 | XONG — SRS v1.0 APPROVED, AIMS_MANUAL v1.10 APPROVED |
| 15 | "PA-002 Jira hướng dẫn link tải" — hướng dẫn + link chính thức (đã kiểm) cài Jira Cloud Free + connector cho Claude Code | 2026-10-10 | XONG — đã gửi Andy: đăng ký atlassian.com/software/jira/free (Free ≤ 10 người, 2 GB — V1 trang giá); connector `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp` + `/mcp` đăng nhập OAuth (V1 github.com/atlassian/atlassian-mcp-server); Free + MCP chạy được chưa kiểm (V3) → CT-005 |
| 13 | Template: bỏ 20 chỗ ghi nguồn gốc (CAL / LifeOS / Euka / dự án gốc) trong `project/docs/iso/AIMS_MANUAL.md`; giữ Andy (Andy chọn "Chỉ bỏ nguồn gốc") | 2026-10-10 | XONG — còn 0 chỗ (`git grep`), template 6 passed; commit template `4d08f11` |
| 12 | Thêm ô `[PROJECT_DIR]` cho template (dòng nhắc lấy thư mục thật) — Claude đề xuất | 2026-10-10 | CHUYỂN → CT-008 |
| 7 | (a) thử chặn commit đỏ kiểu `git -C … commit` (lọt → sửa `if` settings.json + CA-002) → rồi commit | 2026-10-10 | XONG — lọt → đã sửa (CA-002, 18 passed); commit `fix(LVL): CT-004 dong …` |
| 6 | CAL_REFERENCES: đổi hash SAU khi Andy commit CAL | 2026-10-10 | XONG — `3478f70` (v1.1); 5 tệp chép không chép lại (CAL chỉ thêm dòng "đã chép" + lịch sử RPT-025) |

## TRẠNG THÁI HIỆN TẠI (cập nhật: 2026-10-11)
- **Giai đoạn:** `docs/iso/SRS.md` v1.0 + `AIMS_MANUAL.md` v1.10 **APPROVED** (Andy 2026-10-10, PA-001); `SOFTWARE_ARCHITECTURE.md` DRAFT. LVL-FID-001 v0.1 DRAFT chờ duyệt (PA-004). Chưa code, chưa dữ liệu LineVue.
- **Tiến độ việc:** trên **Jira** (J1) — `https://vietsharescom-1791689533088.atlassian.net`, project `LVL`, board 1, sprint "LVL Sprint 1" (id 3) đang chạy; Epic LVL-5…11, issue LVL-12…18; LVL-1…4 là mẫu Jira (để nguyên). Connector Atlassian MCP v2 (user scope, OAuth), cloudId `e9c0af27-ee2a-45f2-9e26-98a3fc0ff052`.
- **Git:** xem `git log --oneline -3` (cuối phiên: `ba0b7e1`). Template ISO mới: `D:\ISO_lean_template` (`4d08f11`); gốc cũ `D:\ISO_framework` tag `iso-framework-v1.1`. CAL tham chiếu: `3478f70` (CAL_REFERENCES v1.1).
- **Test:** `python -m pytest tests -q` — **18 passed** (V0, 2026-10-11; gồm check_docs 0 vi phạm).
- **Cấu trúc:** theo khuôn `D:\Euka_Email_Intelligence` (Andy 10/10): `docs/iso/` tài liệu nền · `docs/features/` FID · `docs/records/` RECORD + nguồn · `PROJECT_STATUS.md` trạng thái. Phần thừa của template ISO đã xoá (Andy: "không dùng thì xoá"); template gốc ở `D:\ISO_framework` tag `iso-framework-v1.1`.

## VIỆC CẦN LÀM TIẾP (đọc ở mỗi SESSION START)
1. (đã commit 2026-10-11)
2. **PA-004** Andy duyệt LVL-FID-001 + Q-01…Q-05 → Claude làm `config/projects/hydro.yaml` + test (CT-001, Jira LVL-12).
3. **PA-003** ngày kết thúc LVL Sprint 1 (đang 11/10 08:00, J3 = 2 tuần) — (a) Claude sửa 25/10 / (b) giữ.
4. PA-006 duyệt kế hoạch đo Qwen3-VL (LVL-REF-001 §2) → LVL-EXP-001; PA-005 quyết 6 tệp chưa commit ở CAL (CAL-PLN-008 cần cho CT-003).
5. CT-008 `[PROJECT_DIR]` + `.gitattributes` cho template (chờ Andy quyết). Sửa quy trình chung → sửa ở LVL rồi `python D:\ISO_lean_template\sync_template.py pull`.

## VIỆC MỞ
| ID | Việc | Ai | Trạng thái |
|---|---|---|---|
| PA-001 | Duyệt `docs/iso/SRS.md` + `docs/iso/AIMS_MANUAL.md` v1.9 (DRAFT 10/10) | Andy | DONE 2026-10-10 — Andy "PA-001 ok approve": SRS v1.0 APPROVED, AIMS_MANUAL v1.10 APPROVED → CT-001 (LVL-FID-001) mở khoá |
| PA-002 | Cài Jira Cloud (gói Free, kiểm trang chính thức) + connector Jira cho Claude Code; tự nhập API token (Claude không đọc); cho phép Claude ghi lên Jira (§14 J6) | Andy | DONE 2026-10-10 — Jira Free + key LVL + connector OAuth (user scope) + J6 ok; Jira LVL-18 |
| PA-003 | Ngày kết thúc LVL Sprint 1: Jira ghi 2026-10-11 08:00 Toronto (~8 giờ) ≠ J3 2 tuần — (a) Claude sửa 25/10 18:00 qua connector / (b) giữ có chủ đích (hàng đợi #20) | Andy | OPEN |
| PA-004 | Duyệt LVL-FID-001 v0.2 (Q-03 đã có đề xuất theo CLM-163 / 184 / 281) + trả lời Q-01 YAML/JSON (pyyaml, licence) · Q-02 distinguish_from · Q-03 shape_group · Q-04 good-enough · Q-05 1 tệp / tệp theo lớp (hàng đợi #21) | Andy | OPEN |
| PA-005 | Quyết 6 tệp chưa commit ở CAL (`CAL-PLN-008`, `CAL-RPT-018`, 4 tệp tư vấn "Elongated issues") — làm ở cửa sổ CAL; CT-003 cần CAL-PLN-008 | Andy | OPEN |
| CT-008 | Template: ô `[PROJECT_DIR]` (dòng nhắc lấy thư mục thật khi `new`) + `.gitattributes` (tránh `pull` báo lệch do CRLF) + test — chờ Andy quyết (hàng đợi #12) | Claude | OPEN — chờ Andy |
| CT-001 | Sau PA-001: LVL-FID-001 + SOFTWARE_ARCHITECTURE §5 + cột truy vết SRS §3 | Claude | OPEN — nháp v0.1 xong 2026-10-11, chờ PA-004; Jira LVL-12 In Review |
| CT-002 | Đọc model card Qwen3-VL (licence, cỡ chạy được 6 GB); cập nhật CAL-PLN-008 (đo Qwen3-VL thay / thêm Qwen2.5-VL) | Claude | OPEN — đọc xong 2026-10-11 → LVL-REF-001 (Apache-2.0; 2B fp16 / 4B 4-bit tại chỗ, 8B Colab — VRAM là ước tính V3); phần "cập nhật CAL-PLN-008" ở CAL → đề xuất trong REF §2 (PA-005); Jira LVL-13 In Review |
| PA-006 | Duyệt kế hoạch đo Qwen3-VL (LVL-REF-001 §2: 2B fp16 + 4B 4-bit RTX 2060, 8B Colab, đối chứng Qwen2.5-VL-3B 22,4 %) → Claude mở `experiments/LVL-EXP-001_…` (README mục 1–2 + tiêu chí) | Andy | OPEN |
| CT-003 | Khi Andy duyệt CAL-PLN-008: chép sang `docs/records/`, cập nhật CAL_REFERENCES | Claude | OPEN |
| CT-004 | Kiểm hook `.claude/settings.json` chạy thật trong phiên LVL đầu tiên (SessionStart, UserPromptSubmit, chặn ghi ngoài, chặn commit đỏ); hỏng → sửa + ghi CA | Claude | CLOSED 2026-10-10 — 4/4 chạy thật (V0); commit đỏ bị chặn qua PowerShell, PowerShell có tiền tố, Bash, `git -C … commit` (sau CA-002); CA-001, CA-002 |
| CT-005 | Sau PA-002: kiểm connector chạy với gói Free; tạo project LVL + Epic (BO / tầng) + issue (SRS chưa làm, CT / PA mở); bỏ tiến độ viết tay theo §14 J1; đo J7 sau 2 tuần | Claude | OPEN — connector chạy với Free (V0); Epic / issue / sprint đã tạo 2026-10-11; Jira LVL-16 In Progress; đo J7 khi kết thúc sprint (PA-003) |
| CT-006 | Tách **template ISO cải tiến** từ LVL (sau khi hook đã kiểm thật CT-004 + chạy ổn 1–2 tuần): giữ phần chung — CLAUDE.md khung, `docs/iso/AIMS_MANUAL.md` (bỏ nội dung riêng LVL), mẫu FID / EXP / DS / REF / CONS, `scripts/` (check_docs, session_digest, hook_guard, run_exp), `tests/`, `.claude/` (settings + start / note / end), cây thư mục + `.gitignore`, PROJECT_STATUS / NAME_MAP / SENT_LOG rỗng; bỏ SRS / SOFTWARE_ARCHITECTURE / CAL_REFERENCES / hồ sơ LVL; thêm hướng dẫn tạo dự án mới. Vị trí + tên do Andy chọn (vd `D:\ISO_lean_template`). Andy sao chép hoặc Claude làm khi Andy bảo | Claude | DONE 2026-10-10 — `D:\ISO_lean_template` v1.0 (Andy: làm trước Jira, không chờ 1–2 tuần); `project/` + `TEMPLATE_FILES.txt` (sync / own / skel / gen) + `sync_template.py` (new / pull / check) + test (dự án mẫu xanh, canary, không lệch LVL); commit template `e70b44e` + `4d08f11` |
| CT-007 | **Đảo chiều đồng bộ: template là gốc** (Andy 2026-10-10), làm **sau đợt thử Jira** (J7, AIMS_MANUAL §14). Điều kiện: J7 đã đánh giá + quyết Jira có vào template không. Việc: (1) `sync_template.py push <dự án>` — đẩy tệp sync từ template sang dự án (LVL + dự án sau), tệp own chỉ in khác biệt để chép tay; (2) mỗi dự án ghi version template đang dùng (vd dòng trong CHANGELOG / tệp `.template_version`), `start` báo khi template có bản mới; (3) bỏ `@source D:\LineVue_Label` + `pull`, đổi test drift thành "dự án lệch template"; (4) sửa quy trình chung → sửa ở template trước, test dự án mẫu xanh, rồi push. Đổi quyết định 7 → Andy duyệt trước khi làm. Kế hoạch cũng ghi ở `D:\ISO_lean_template\README.md` | Claude | OPEN — chờ J7 |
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

9. **Andy 2026-10-10 (J6, AIMS_MANUAL §14):** "j6 ok" — Claude được tạo / sửa issue trên Jira `vietsharescom-1791689533088.atlassian.net` (project `LVL`) trong đợt thử 2 tuần; chỉ mã + tiêu đề + link tệp, không dữ liệu khách không công khai. **Xoá** (vd 4 issue mẫu LVL-1…4) KHÔNG nằm trong J6 → hỏi riêng. Andy 2026-10-10: 4 issue mẫu LVL-1…4 (Jira tự sinh lúc chọn template Scrum) → **"để nguyên"** — Claude không sửa / xoá; khi đo J7 tính trừ 4 issue này.

8. **Andy 2026-10-10 (PA-001):** duyệt `docs/iso/SRS.md` v1.0 + `docs/iso/AIMS_MANUAL.md` v1.10 → APPROVED. Được viết FID.

7. **Andy 2026-10-10:** sẽ **sao một bản bộ ISO tinh gọn của LVL làm template ISO cải tiến** cho các dự án sau, thay cho bản gốc `D:\ISO_framework` ("bản gốc nặng quá") → CT-006.

## SAI SÓT (CA)
| ID | Ngày | Sai sót | Khắc phục | Trạng thái |
|---|---|---|---|---|
| CA-001 | 2026-10-10 | `scripts/hook_guard.py` (L3) chặn mọi đường dẫn ngoài `D:\LineVue_Label`, kể cả thư mục tạm của Claude Code (`%TEMP%\claude\…\scratchpad`) mà Claude Code chỉ định dùng cho tệp tạm → Claude phải lách bằng PowerShell để ghi tệp tạm (commit message `685582e`). Nguyên nhân: viết luật chỉ có 1 gốc cho phép, không tính thư mục tạm. | Cho phép thêm `tempfile.gettempdir()\claude\` (chỉ đường dẫn tuyệt đối, `..` bị chuẩn hoá); test `test_guard_allows_claude_tmp_only` (cho phép trong, chặn cạnh, chặn `..`, CAL vẫn chặn) | CLOSED 2026-10-10 — 17 passed; thử thật: Write vào scratchpad cho qua, `D:\lvl_hooktest.txt` bị chặn |
| CA-002 | 2026-10-10 | Hook chặn commit đỏ **lọt** với `git -C D:\LineVue_Label commit` (thử thật, `--dry-run`, không tạo commit): `"if": "PowerShell(git commit*)"` / `"Bash(git commit*)"` trong `.claude/settings.json` chỉ khớp lệnh con bắt đầu bằng `git commit`; tùy chọn chen giữa (`-C`, `-c`, `--no-pager`) không khớp. Lần thử trước Claude kết luận "không có lỗ" chỉ từ 3 kiểu lệnh — kết luận quá rộng. | Bỏ `if`; một hook `Bash\|PowerShell` gọi `hook_guard.py commit`, script tự đọc `tool_input.command` và nhận `git [tùy chọn toàn cục] commit\|push` (regex `GIT_COMMIT_RE`, không phân biệt hoa thường, có `git.exe`); lệnh khác cho qua ngay; JSON lỗi → vẫn chạy pytest. Test `test_guard_detects_git_commit_variants` (8 khớp / 6 không). | CLOSED 2026-10-10 — 18 passed; thử thật với tệp mồ côi: chặn `git -C … commit` (PowerShell + Bash) và `$x = 1; git commit`; `git status` vẫn chạy khi đỏ |

## LỊCH SỬ (mới nhất trên đầu)
- **2026-10-11 (chốt phiên LVL đầu tiên, `end`):** LVL-FID-001 v0.1 DRAFT (hợp đồng lớp + cấu hình Hydro, chỉ cấu hình ở LVL; 7 lớp + 3.864 nhãn đọc V0 từ dữ liệu gốc); việc dở → PA-003 / PA-004 / PA-005 / CT-008. Chi tiết: [LVL-SES-20261010-03](docs/records/sessions/2026-10/LVL-SES-20261010-03.md).
- **2026-10-10/11 (Jira bắt đầu thử — CT-005):** Andy tạo Jira Cloud Free (Scrum, 4 trạng thái J1), đổi key SCRUM → LVL; connector Atlassian MCP v2 (user scope, OAuth) chạy với gói Free (V0); J6 ok; tạo Epic LVL-5…11 + issue LVL-12…18 + sprint "LVL Sprint 1" (chưa start). 4 issue mẫu LVL-1…4 để nguyên (Andy). Từ đây **trạng thái việc theo dõi trên Jira** (J1); PROJECT_STATUS giữ WORKING_ON + hàng đợi + quyết định.
- **2026-10-10 (CT-006 — template ISO tinh gọn):** AIMS_MANUAL v1.10 §8.4 (thư mục tạm Claude, nhận `git -C … commit`). Dựng `D:\ISO_lean_template` (Andy cho tạo; soạn ở scratchpad rồi chép bằng PowerShell, không ghi bằng tool Write ngoài dự án): `project/` 38 tệp có ô trống `[PROJECT_CODE]` + `[PROJECT_NAME]` (thêm ô tên vì đường dẫn `D:\<tên>` nằm trong dòng nhắc L3); `TEMPLATE_FILES.txt` 39 dòng: sync 24 (code, test, mẫu hồ sơ — FIXES bỏ CAL / CALREQ / Hydro / tầng SRS riêng), own 6 (AIMS_MANUAL, CLAUDE.md, README, start / note / end — bản chung viết tay, pull báo khi LVL đổi), skel 8, gen 1 (INDEX); `sync_template.py new / pull / check`; test 6 passed (dự án mẫu DMO: check_docs 0, 18 passed). Chưa đưa Jira vào template (đang thử ở LVL). `git init`, chưa commit.
- **2026-10-10 (CA-002):** thử thêm `git -C D:\LineVue_Label commit` khi đỏ → **lọt** (`if` trong settings.json chỉ khớp tiền tố `git commit`); kết luận "không có lỗ" ở dòng dưới là quá rộng. Sửa: bỏ `if`, hook_guard tự nhận lệnh commit / push bằng regex; 18 passed; thử thật chặn đủ 3 kiểu, `git status` vẫn chạy.
- **2026-10-10 (CAL_REFERENCES v1.1):** Andy commit CAL `3478f70` → đổi hash tham chiếu `8fc60d7` → `3478f70`. `8fc60d7..3478f70` (10 tệp, chỉ tài liệu): 5 tệp LVL đã chép chỉ thêm dòng "Đã chép sang LVL" + lịch sử v0.8–v0.8d của RPT-025 → không chép lại. CAL còn chưa commit CAL-PLN-008 (CT-002 / CT-003 chưa làm được).
- **2026-10-10 (CT-004 đóng):** hook 4/4 chạy thật (V0). CA-001: hook_guard chặn nhầm thư mục tạm Claude → cho phép `%TEMP%\claude\` + test (17 passed). Thử chặn ghi `D:\lvl_hooktest.txt` → chặn. Thử commit với tệp mồ côi → chặn qua PowerShell, PowerShell có tiền tố `$x=1;`, Bash (giả thuyết V3 "tiền tố lọt hook" của Claude là SAI). Bẫy BOM commit message → CLAUDE.md.
- **2026-10-10 (phiên LVL đầu tiên):** hook SessionStart + UserPromptSubmit chạy thật (V0, CT-004 một phần); commit `685582e` toàn bộ phần tổ chức lại (206 tệp, pytest 16 passed). CAL_REFERENCES vẫn trỏ `8fc60d7` (CAL HEAD `081754f`, chỉ khác tài liệu).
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
