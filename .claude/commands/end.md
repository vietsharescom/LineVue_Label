Thực thi SESSION END cho LineVue_Label (LVL). Mục tiêu: trạng thái trên đĩa khớp sự thật của phiên, nhẹ nhất có thể.

1. Cập nhật `docs/records/LATEST_SESSION.md`: session ID (LVL-SES-YYYYMMDD-NN), đang ở đâu, test, việc tiếp theo (3 việc), quyết định mới.
2. Cập nhật `docs/records/PENDING.md` (đóng việc xong → DONE kèm bằng chứng; thêm việc mới).
3. Ghi `CHANGELOG.md` cho mọi thay đổi trong phiên.
4. Chạy `python -m pytest tests -q`; ghi dòng cuối vào LATEST_SESSION.
5. Báo Andy: đã làm gì, chưa commit gì (không tự commit / push khi Andy chưa confirm).
