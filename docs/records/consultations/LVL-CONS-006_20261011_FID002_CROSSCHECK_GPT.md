# LVL-CONS-006 — Cross-check LVL-FID-002 v0.1 (GPT)
ID: LVL-CONS-006 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-002 v0.3 → v0.4 · SRS-CS-001, 002, 011, 012 · SL1-1, SL1-2, SL1-a, SL2-1e · D-04 · LVL-CONS-004, 005 · quyết định 17
Nguồn được hỏi: GPT (Andy hỏi ngoài, 2026-10-11 14:48) — nguyên văn ở `LVL-CONS-006/gpt_fid002.md`. GPT đọc **v0.1**; v0.2 / v0.3 đã có một phần.

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-002 v0.1 cho GPT (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Đánh giá phản biện FID-002, phương án tốt nhất?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| P0-1 | GPT | Điều kiện chuyển **DRAFTED** và **STAGE2** chưa có; cần bảng chuyển tiếp hợp lệ (cấm nhảy cóc) | **Đúng (V0 đọc v0.3)**: STAGE2 đã có cổng ENOUGH_LABELS (v0.2), nhưng DRAFTED chưa có điều kiện; chưa có bảng chuyển cho phép | Nhận | v0.4 §3.2 bảng chuyển |
| P0-2 | GPT | GOLD_READY "≥ 1 nhãn" quá yếu → để **FID-003 xác nhận** gold sẵn sàng, không tự đặt số ảnh | **Đúng**: cỡ gold là OPN-05; slide chỉ ghi "a small set" | Nhận | §3.2 |
| P0-3 | GPT | Cô lập chống cả symlink / **junction**, **UNC**, cache, checkpoint, log | v0.2 đã có `ProjectStore` + `resolve` + symlink; **thiếu**: junction / UNC (Windows), cache / log / báo cáo trong phạm vi | Nhận phần thiếu | §3.3 + T4 |
| P0-4 | GPT | **`class_id` ổn định + `definition_version`**; tên hiển thị tách khỏi định danh; điểm chấm gắn phiên bản | **Đúng, tốt hơn đề xuất cũ** ("tên mới = lớp mới"): tránh lẫn điểm chấm cũ với prompt mới, tránh dùng tên có dấu làm đường dẫn | Nhận (thay Q2 cũ — Andy chốt) | §3.1, §3.2, T7 |
| P1-a | GPT | Thiếu `independence_unit` → **không tự mặc định**, cảnh báo hoặc chặn chấm | Trái D-04 nếu chặn hẳn. **Andy chốt phương án kết hợp (quyết định 19, #81):** vẫn chấm theo D-04 nhưng là **số tạm**; dùng để quyết phải có Andy xác nhận một lần cho dự án | **Nhận một phần** | FID-002 v0.5 §3.2 + T8 |
| P1-b | GPT | Nhiều prompt mà chỉ dùng câu đầu → gây hiểu nhầm | Đúng | Nhận: Phase 1 **chỉ dùng `prompts[0]`**, câu sau bị bỏ qua có cảnh báo; không chọn prompt trên gold | §3.1 |
| P1-c | GPT | `anchors` chỉ khai, chưa ảnh hưởng kết quả | Đã có (v0.2) | Đã làm | — |
| P1-d | GPT | Một nơi kiểm hợp lệ duy nhất (không 2 validator lệch nhau) | Đúng | Nhận | §2 |
| P1-e | GPT | `added` nhập tay → hệ thống tự ghi thời điểm | Đúng (sổ sự kiện đã có thời điểm) | Nhận: bỏ `added` khỏi khai báo, dùng thời điểm sự kiện DEFINED | §3.1 |
| §7 | GPT | Current state + history; ghi an toàn (không nửa chừng); 2 tiến trình cùng ghi; JSON hỏng không lặng lẽ về mặc định | Sổ sự kiện có (v0.2); **thiếu**: ghi nguyên tử, khoá chống 2 tiến trình (có lượt GPU chạy nền), xử lý tệp hỏng | Nhận phần thiếu | §3.2 + T6 |
| §8 | GPT | T6 toàn vẹn trạng thái, T7 phiên bản định nghĩa + bằng chứng | v0.2 T6 là schema_version → gộp vào T1; T6 / T7 mới theo GPT | Nhận | §4 |

## 3. Kết luận + việc
- GPT: **11 ý → nhận 9 (đủ / phần thiếu), 1 đã có, 1 không nhận (trái D-04)**. Giá trị nhất: **`class_id` + `definition_version`**, **bảng chuyển trạng thái cho phép**, **GOLD_READY do FID-003 xác nhận**.
- FID-002 → **v0.4 DRAFT**. Q2 cũ ("tên mới = lớp mới") thay bằng phương án GPT — Andy chốt.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Chặn hẳn việc chấm khi thiếu đơn vị độc lập**: trái D-04. Thay bằng quyết định 19: chấm vẫn chạy (số tạm), chỉ chặn việc *dùng số tạm để quyết* khi Andy chưa xác nhận.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "đánh giá phản biện bài bản tư vấn đưa ra phương án tốt nhất cho dự án docs/records/Andy_Note/GPT.md" (#80, quyết định 17) |
