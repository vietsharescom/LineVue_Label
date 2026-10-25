Thực thi SESSION START cho LineVue_Label (LVL) theo `docs/iso/AIMS_MANUAL.md` §11. Coi mọi context summary là UNVERIFIED: đọc file thật.

1. Read `PROJECT_STATUS.md` — **WORKING_ON trước tiên**; khác `(none)` → ALERT, hỏi Andy làm tiếp hay bỏ.
2. Read LVL-SES mới nhất trong `docs/records/sessions/<tháng mới nhất>/` (phiên đầu ngày: thêm LVL-DAY hôm trước trong `docs/records/daily/<tháng>/`).
3. `git fetch origin` + `git rev-list --left-right --count "HEAD...origin/master"` (AIMS_MANUAL §11c): origin mới hơn → ALERT, hỏi Andy cho `git pull --ff-only` trước khi đọc tiếp; ghi máy đang chạy (desktop `D:\` / laptop `C:\Projects\`). Rồi `git status --short` + `git log --oneline -5`; đối chiếu PROJECT_STATUS. Lệch → ALERT + CA trong PROJECT_STATUS.
4. `python -m pytest tests -q` (PowerShell, `$env:PYTHONIOENCODING='utf-8'`) — gồm check_docs; đỏ → ALERT.
5. Nhắc nguồn: mọi yêu cầu / thiết kế chỉ dựa vào `docs/records/source/` (Andy 2026-10-11); `D:\Auto_Label` không phải nguồn yêu cầu.
6. `_inbox/` có tệp → liệt kê, hỏi Andy để xử lý theo AIMS_MANUAL §13.3 (dataset → data/raw + thẻ DS; tài liệu → REF; trả lời AI → CONS; hình → figs của thí nghiệm / báo cáo).
6b. `python scripts/progress.py --plan` — **KẾ HOẠCH** (`configs/pipeline_map.yaml` `ke_hoach`, Andy #1761): đối chiếu với dữ liệu thật (giờ sửa task CVAT trong kế hoạch so với tệp đã kéo / bảng dữ liệu đã sinh); dòng nào lệch hoặc cũ hơn dữ liệu → ALERT. "3 việc tiếp" lấy từ đây, không chỉ từ PROJECT_STATUS.
7. Andy giao việc → ghi từng việc vào PROJECT_STATUS "HÀNG ĐỢI PHIÊN" trước khi làm (AIMS_MANUAL §11b).
8. Báo 1 khối: SESSION START LVL [ngày] · Trạng thái · WORKING_ON · HÀNG ĐỢI · INBOX · Tests · Git · KẾ HOẠCH (việc chưa xong) · 3 việc tiếp · Việc mở · ⚠️ ALERTS. Hỏi Andy bắt đầu từ đâu.

KHÔNG: đọc .env / token · ghi ra ngoài thư mục repo (`D:\LineVue_Label` / laptop `C:\Projects\LineVue_Label`) · commit / push / pull · sửa file trước khi Andy chọn việc.
