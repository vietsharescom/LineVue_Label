Thực thi SESSION END cho LineVue_Label (LVL) theo `docs/iso/AIMS_MANUAL.md` §11. Trạng thái trên đĩa phải khớp sự thật của phiên.

1. `python -m pytest tests -q` (gồm check_docs) — đỏ thì sửa hoặc ghi rõ vào WORKING_ON.
2. HÀNG ĐỢI PHIÊN: việc chưa XONG → chuyển thành PA / CT trong VIỆC MỞ (ghi `CHUYỂN → CT-NNN`), báo Andy danh sách; rồi `PROJECT_STATUS.md`: WORKING_ON (`(none)` nếu xong; còn dở → bước kế tiếp cụ thể), TRẠNG THÁI, 3 việc tiếp, VIỆC MỞ (đóng việc xong + bằng chứng), thêm 1 dòng LỊCH SỬ.
3. Viết `docs/records/sessions/YYYY-MM/LVL-SES-YYYYMMDD-NN.md` (Tóm tắt · Đã làm · Quyết định · Việc tiếp · Rủi ro / mang sang). Phiên cuối ngày → `docs/records/daily/YYYY-MM/LVL-DAY-YYYYMMDD.md`.
3b. **Tiến độ (QĐ 57 — nguồn duy nhất, sinh tự động):** EXP mới / FID mới → thêm vào `configs/pipeline_map.yaml` (+ sửa `trang_thai` / `thieu` của bước nếu đổi) → **BẮT BUỘC mỗi `end`** (Andy #957): `python scripts/progress.py` (cập nhật **vào tệp** khối tự động [LVL-RPT-018](../../docs/records/reports/LVL-RPT-018_20261018_BAN_DO_PIPELINE/README.md) + `pipeline.html`) → `--check` 0 vi phạm (bước 1 `pytest` cũng đỏ nếu quên). **Artifact chỉ đăng khi Andy yêu cầu** (cùng `url` ghi ở RPT-018). Không viết tiến độ tay ở nơi khác.
4. `_inbox/` còn tệp → báo Andy (§13.3). CHANGELOG; đổi tên tệp → NAME_MAP; `python scripts/check_docs.py --index`.
5. ~~Jira (AIMS_MANUAL §14 J4)~~ — **tạm dừng (QĐ 57, Andy #956)**: không cập nhật Jira cho tới khi Andy quyết bỏ hẳn / khôi phục; tiến độ = bước 3b.
6. Báo Andy: đã làm gì, tệp đổi, việc mở; hỏi commit (message có `[<mã>, LVL-NN]`) **và push** (không tự làm) — chưa push thì máy kia không thấy (§11c).
