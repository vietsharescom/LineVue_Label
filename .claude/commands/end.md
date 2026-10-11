Thực thi SESSION END cho LineVue_Label (LVL) theo `docs/iso/AIMS_MANUAL.md` §11. Trạng thái trên đĩa phải khớp sự thật của phiên.

1. `python -m pytest tests -q` (gồm check_docs) — đỏ thì sửa hoặc ghi rõ vào WORKING_ON.
2. HÀNG ĐỢI PHIÊN: việc chưa XONG → chuyển thành PA / CT trong VIỆC MỞ (ghi `CHUYỂN → CT-NNN`), báo Andy danh sách; rồi `PROJECT_STATUS.md`: WORKING_ON (`(none)` nếu xong; còn dở → bước kế tiếp cụ thể), TRẠNG THÁI, 3 việc tiếp, VIỆC MỞ (đóng việc xong + bằng chứng), thêm 1 dòng LỊCH SỬ.
3. Viết `docs/records/sessions/YYYY-MM/LVL-SES-YYYYMMDD-NN.md` (Tóm tắt · Đã làm · Quyết định · Việc tiếp · Rủi ro / mang sang). Phiên cuối ngày → `docs/records/daily/YYYY-MM/LVL-DAY-YYYYMMDD.md`.
4. `_inbox/` còn tệp → báo Andy (§13.3). CHANGELOG; đổi tên tệp → NAME_MAP; `python scripts/check_docs.py --index`.
5. Jira (AIMS_MANUAL §14 J4): mỗi issue động tới trong phiên → đúng trạng thái + 1 comment (đã làm gì, tệp, commit nếu có).
6. Báo Andy: đã làm gì, tệp đổi, việc mở; hỏi commit (message có `[<mã>, LVL-NN]`) **và push** (không tự làm) — chưa push thì máy kia không thấy (§11c).
