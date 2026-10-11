# LVL-CONS-012 — Cross-check LVL-FID-003 v0.1 (GPT): "Dựa vào đâu để coi gold là chuẩn?"
ID: LVL-CONS-012 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-003 v0.3 → v0.4 · LVL-FID-002 v1.0 (GOLD_READY) · SRS-CS-002, 003, 004 · ADD-05 · OPN-05 · Andy #70 · LVL-CONS-010, 011 · quyết định 17
Nguồn được hỏi: GPT (Andy hỏi ngoài, 2026-10-11 16:39) — nguyên văn ở `LVL-CONS-012/gpt_fid003.md`. GPT đọc **v0.1**.

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-003 v0.1 cho GPT kèm câu "Dựa vào đâu trong gold set này làm chuẩn? Đây chính là tập validation" (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Tư vấn phản biện FID-003?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1–2 | GPT | Tách **"nhãn chuẩn" (ground truth)** khỏi **"vai trò dùng tập"** (phát triển / quyết định / xác nhận độc lập); `gold_role` là quy tắc chính thức, không chỉ "nếu chọn ADD-05"; tập đã dùng để chọn thì không còn độc lập | **Đúng (V1 đọc v0.3)**: v0.3 có `gold_role` nhưng chỉ khi chọn ADD-05; chưa ghi lịch sử dùng tập | Nhận — cách tách cuối cùng Andy chốt (D1) | FID-003 v0.4 §3.0 |
| 3.1 | GPT | **Quy tắc gán nhãn** trước khi gán: định nghĩa, gán / không gán, ranh giới, bị che, một phần, vật sát nhau / chồng, nhiều mảnh, "không đủ thông tin" | **Đúng**: v0.2 dùng `description` làm định nghĩa nhưng thiếu ca biên | Nhận | §3.2 (hướng dẫn gán theo lớp) |
| 3.2 | GPT | Checklist trước khi đóng băng, nhất là **tính đầy đủ** (không bỏ sót vật) — kiểm hợp lệ hình học không chứng minh đã gán hết | **Đúng, lỗ hổng thật**: v0.3 chỉ kiểm hình học / lớp / ảnh | Nhận | §3.3 checklist |
| 3.3 | GPT | Phase 1 không cần đồng thuận nhiều người, nhưng **phải có kiểm chất lượng**: tự rà theo checklist + ghi quyết định ca biên | Khớp v0.2 (tự kiểm lại tuỳ chọn) — nâng thành **bắt buộc** theo checklist | Nhận | §3.3 |
| 4 | GPT | ≥ 5 đơn vị chỉ là luật báo cáo tạm; báo thêm: đơn vị xem xét / chọn / có lớp, ảnh có / không có lớp, số vật, **điều kiện dữ liệu đã / chưa đại diện**; **không đặt số mới** | Đúng; khớp Andy #70 | Nhận | §3.1 |
| 5.1 | GPT | Nhãn chuyên gia Hydro **không tự động là đúng cho LVL**: kiểm chuyển box xoay, mask, khoá nối, bảng ánh xạ lớp, nguồn val / test; **xem mẫu thực tế** | **Đúng**: T6 v0.3 chỉ đếm số (579 / 441); CAL-RPT-022 từng phát hiện lỗi xoay → cần xem mẫu | Nhận | §3.4 + T6 |
| 5.2 | GPT | Ghi **nguồn của box**: box gốc / box chuyển đổi / box suy từ mask — không gộp một trường | **Đúng**: liên quan FID-005 §3.4 (box từ mask) | Nhận | §3.3 (`box_source`) |
| 6 | GPT | Ghi rõ test **chứng minh gì / chưa chứng minh gì**; hash nội dung **chỉ bắt trùng y hệt**, không bắt ảnh resize / nén lại → dựa vào đơn vị độc lập + nguồn gốc; ảnh gần trùng cần phương pháp riêng | **Đúng**: v0.2 T5 ngầm cho rằng hash đủ | Nhận | §5 + T5 |
| 7 | GPT | **GOLD_READY** = hoàn tất quy trình + bằng chứng (cấu trúc, hash, vai trò, checklist chất lượng, hạn chế ghi nhận), không chỉ "có manifest" | **Đúng**: FID-002 v1.0 để "FID-003 xác nhận" → FID-003 phải định nghĩa | Nhận | §3.6 |

## 3. Kết luận + việc
- GPT: **9 / 9 ý nhận**; không đặt ngưỡng, không giả định lĩnh vực. Đây là bản phản biện **sâu nhất** cho FID-003.
- FID-003 → **v0.4 DRAFT**.
- **Andy chốt 5 điểm** (GPT đưa lựa chọn, Claude khuyến nghị):
  - D1 tách decision / holdout theo đơn vị (= duyệt ADD-05).
  - D2 GOLD_READY bắt buộc checklist chất lượng.
  - D3 giữ ≥ 5 đơn vị là luật tạm.
  - D4 Hydro: xem mẫu thực tế trước khi dùng.
  - D5 mask là nhãn chính, ghi nguồn box.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- (không có ý nào bị bác)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "Tư vấn phản biện cho fid 003 docs/records/Andy_Note/GPT.md" (#91, quyết định 17) |
