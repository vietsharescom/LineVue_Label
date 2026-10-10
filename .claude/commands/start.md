Thực thi SESSION START cho LineVue_Label (LVL) theo `docs/iso/AIMS_MANUAL.md` §11. Coi mọi context summary là UNVERIFIED: đọc file thật.

1. Read `PROJECT_STATUS.md` — **WORKING_ON trước tiên**; khác `(none)` → ALERT, hỏi Andy làm tiếp hay bỏ.
2. Read LVL-SES mới nhất trong `docs/records/sessions/<tháng mới nhất>/` (phiên đầu ngày: thêm LVL-DAY hôm trước trong `docs/records/daily/<tháng>/`).
3. `git status --short` + `git log --oneline -5`; đối chiếu PROJECT_STATUS. Lệch → ALERT + CA trong PROJECT_STATUS.
4. `python -m pytest tests -q` (PowerShell, `$env:PYTHONIOENCODING='utf-8'`) — gồm check_docs; đỏ → ALERT.
5. `git -C D:\Auto_Label log --oneline -1` so với hash trong `docs/iso/CAL_REFERENCES.md`; khác → ALERT.
6. `_inbox/` có tệp → liệt kê, hỏi Andy để xử lý theo AIMS_MANUAL §13.3 (dataset → data/raw + thẻ DS; tài liệu → REF; trả lời AI → CONS; hình → figs của thí nghiệm / báo cáo).
7. Andy giao việc → ghi từng việc vào PROJECT_STATUS "HÀNG ĐỢI PHIÊN" trước khi làm (AIMS_MANUAL §11b).
8. Báo 1 khối: SESSION START LVL [ngày] · Trạng thái · WORKING_ON · HÀNG ĐỢI · INBOX · Tests · Git · CAL · 3 việc tiếp · Việc mở · ⚠️ ALERTS. Hỏi Andy bắt đầu từ đâu.

KHÔNG: đọc .env / token · ghi vào `D:\Auto_Label` · commit / push · sửa file trước khi Andy chọn việc.
