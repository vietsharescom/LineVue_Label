Thực thi SESSION START cho LineVue_Label (LVL). Coi mọi context summary là UNVERIFIED: đọc file thật.

1. Read `docs/records/LATEST_SESSION.md` (trạng thái, việc tiếp theo) và `docs/records/PENDING.md` (mục OPEN, CALREQ).
2. Chạy `python -m pytest tests -q` (PowerShell; `$env:PYTHONIOENCODING='utf-8'`). Ghi dòng cuối; so với LATEST_SESSION.
3. `git log --oneline -5` + `git status --short`; so với LATEST_SESSION. Lệch → nêu ALERT + ghi `docs/cl10_improvement/CORRECTIVE_ACTION.md`.
4. Nếu cần số liệu / dữ liệu CAL: chỉ đọc theo `docs/cl02_normative_references/CAL_REFERENCES.md`; kiểm CAL còn ở commit nào (`git -C D:\Auto_Label log --oneline -1`) — khác hash trong CAL_REFERENCES thì nêu ALERT.
5. Báo 1 khối:
---
SESSION START LVL: [ngày]
Trạng thái: [PRE-KICKOFF / …]
Tests: [dòng cuối pytest] | Git: [hash + sạch/bẩn] | CAL: [hash hiện tại vs tham chiếu]
NEXT: [3 việc từ LATEST_SESSION mục 3]
PA mở / CT mở / TP mở / CALREQ: [ngắn]
⚠️ ALERTS: [… / none]
---
6. Hỏi Andy bắt đầu từ đâu.

KHÔNG: đọc .env / token · ghi vào `D:\Auto_Label` · commit / push · sửa file trước khi Andy chọn việc.
