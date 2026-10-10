# LATEST_SESSION.md — LineVue_Label (LVL) Claude Memory
# ĐỌC ĐẦU TIÊN mỗi phiên. Trạng thái nằm trên đĩa, không trong trí nhớ chat.
# ============================================================================

## SESSION: LVL-SES-20261010-00 (khởi tạo, làm từ phiên CAL 29)

| Field | Value |
|---|---|
| Date | 2026-10-10 |
| Người tạo | Claude (phiên CAL 29), theo Andy: "Claude làm hết cho tôi có thư mục mới đầy đủ và sẽ khởi động trên đó kick off" |
| Template | `D:\ISO_framework` tag `iso-framework-v1.1` (`6fa186f`) |
| CAL tham chiếu | `D:\Auto_Label` commit `8fc60d7` (docs) / `fa021f0` (code D.1 + D.2) |
| Git LVL | xem `git log --oneline -3` (commit khởi tạo do Claude làm trong phiên CAL 29) |
| Tests | xem mục 2 |

---

## 1. ĐANG Ở ĐÂU
**PRE-KICKOFF.** Thư mục + hồ sơ nguồn đã có; chưa có FID, chưa có code, chưa có dữ liệu LineVue.
Đã làm khi tạo:
- Chép hồ sơ từ CAL (17 tệp) → `docs/cl04_context/` + `docs/cl08_operation/fig/` — danh sách + sha256: `docs/cl04_context/COPY_MANIFEST.md`.
- `docs/cl02_normative_references/CAL_REFERENCES.md` — đường dẫn tham khảo lại CAL (Hydro, model, số đo, chuẩn).
- `CLAUDE.md` viết cho LVL (quy tắc, kiểm soát AI, liên kết CAL).
- `PROJECT_INFO_FORM.md` — **Claude điền NHÁP** từ CAL-RPT-023 / 024 / 025; mục ghi `[TO BE CONFIRMED]` chờ Andy.
- `docs/cl06_planning/RISK_REGISTER.md` — thêm R-P01…R-P05 (Andy duyệt CAL-RPT-025 §8 câu 16).
- `docs/cl01_scope/EXCLUSIONS.md` — động cơ agent LLM của template không dùng cho gán nhãn; A.8.2 (nhà cung cấp AI) KHÔNG loại trừ.
- `.claude/commands/start.md`, `note.md`, `end.md`; `docs/records/PENDING.md`.
- Dọn: `venv/` (bản chép hỏng đường dẫn), cache, 2 nhật ký phiên của template.

## 2. TEST
Chạy `python -m pytest tests -q` đầu phiên (test của template). Kết quả lúc tạo (2026-10-10): **137 passed in 1.22s** (V0).

## 3. VIỆC TIẾP THEO (KICKOFF)
1. **Andy** đọc + sửa `PROJECT_INFO_FORM.md` (nháp Claude; xoá / thay mọi `[TO BE CONFIRMED]`).
2. Dán nội dung `CLAUDE_INIT_PROMPT.md` vào chat → Claude điền 5 file setup (CLAUDE.md identity, AIMS_SCOPE, BRS, AI_POLICY, RISK_REGISTER). Lưu ý: CLAUDE.md đã viết sẵn — chỉ điền phần còn thiếu, KHÔNG ghi đè quy tắc LVL.
3. Claude điền `docs/cl08_operation/PROJECT_KICKOFF.md` §1–9 (quét luật PIPEDA / EU, dữ liệu, 3 phương án A / B / C = lưu đồ A / B, quét công nghệ: Qwen-VL bản mới, SAM 3.x).
4. **Andy ký §10** → mới viết LVL-FID-001.
5. Song song (không chặn): câu hỏi James (CAL TP-027 + CAL-RPT-023 §9 câu 1–9).

## 4. QUYẾT ĐỊNH ĐÃ CHỐT (kế thừa, CAL-RPT-025 §8 — 19/19 Andy duyệt 2026-10-10)
Tóm tắt ở `CLAUDE.md` mục "QUY ƯỚC ĐÃ CHỐT". Nguyên văn: `docs/cl04_context/cal_inputs/CAL-RPT-025_…md` §8.

## 5. KHÔNG LÀM
Không code / FID trước khi ký kickoff · không ghi vào `D:\Auto_Label` · không chép dữ liệu Hydro · không chép code CAL.
