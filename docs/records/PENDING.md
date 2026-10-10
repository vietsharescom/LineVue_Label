# PENDING — LineVue_Label (LVL)
Status: LIVING | Created: 2026-10-10 | Owner: Andy Phan | Maintained by: Claude
PA = việc Andy · CT = việc Claude · TP = hỏi James / AI khác · CALREQ = yêu cầu gửi CAL (sửa lõi). Ghi ngay khi phát sinh.

## OPEN
| ID | Việc | Ai | Trạng thái |
|---|---|---|---|
| PA-001 | Đọc + sửa `PROJECT_INFO_FORM.md` (nháp Claude 10/10), xoá mọi `[TO BE CONFIRMED]` | Andy | OPEN |
| CT-001 | Sau PA-001: chạy `CLAUDE_INIT_PROMPT.md` (5 file setup; CLAUDE.md đã viết sẵn — chỉ điền phần thiếu) | Claude | OPEN |
| CT-002 | Điền `docs/cl08_operation/PROJECT_KICKOFF.md` §1–9 (luật PIPEDA / EU, dữ liệu, phương án A / B / C, quét công nghệ Qwen-VL / SAM 3.x mới) | Claude | OPEN |
| PA-002 | Ký PROJECT_KICKOFF §10 — trước mọi FID / code | Andy | OPEN |
| TP-001 | Câu hỏi James (CAL TP-027 + CAL-RPT-023 §9 câu 1–9): LineVue là gì / ngành nào / được gửi cloud không; mask hay OBB; ai gán gold; good-enough đo bằng gì; hạn Phase 1; điều kiện dừng; N; bảng lỗi khách; box hay mask; model Stage 2 có detect thật không; quyền sở hữu | Andy | OPEN |
| CT-003 | Khi Andy duyệt CAL-PLN-008 (đo VLM mở trên Colab): chép sang `docs/cl08_operation/`, cập nhật CAL_REFERENCES | Claude | OPEN |
| CT-004 | Viết ProjectConfig `config/projects/linevue.json` sau khi CAL có đặc tả FID-114 (ProjectConfig + trạng thái lớp) | Claude | OPEN |

## YÊU CẦU GỬI CAL (CALREQ — làm bên CAL theo FID CAL, sau cổng D)
| ID | Yêu cầu | Mã dự kiến ở CAL |
|---|---|---|
| CALREQ-001 | ProjectConfig + trạng thái lớp (COLD / STAGE 1 / STAGE 2) | FID-114 |
| CALREQ-002 | Làn VLM zero-shot song song (Qwen / GPT / SAM 3 chữ + ảnh mẫu / RF-DETR trên anchors) | FID-220 |
| CALREQ-003 | Gold builder theo lớp, gold-dev / gold-lock + nhật ký đọc gold | FID-612 |
| CALREQ-004 | Cổng good-enough theo lớp (PASS / FAIL / INCONCLUSIVE) | FID-613 |
| CALREQ-005 | Gate tách dự án (`pid`, chặn đọc chéo, chặn API khi on-prem) | FID-906 |
| CALREQ-006 | Xuất OBB suy ra từ mask | FID-508 |
| CALREQ-007 | Kích hoạt train lại theo N + tỉ lệ sửa; giữ model theo lớp | sửa FID-703 |
| CALREQ-008 | Chế độ gán từ đầu trong CVAT khi cold start FAIL | sửa FID-502 |

## DECISIONS (kế thừa CAL-RPT-025 §8, Andy 2026-10-10 — 19/19)
Xem `docs/cl04_context/cal_inputs/CAL-RPT-025_…md` §8 (nguyên văn + ghi chú duyệt). Tóm tắt ở `CLAUDE.md`.

## DONE
| ID | Việc | Ngày |
|---|---|---|
| — | Tạo repo từ template `iso-framework-v1.1`, chép hồ sơ (COPY_MANIFEST), CAL_REFERENCES, CLAUDE.md, nháp PROJECT_INFO_FORM, RISK R-P01…05, start / note / end | 2026-10-10 |
