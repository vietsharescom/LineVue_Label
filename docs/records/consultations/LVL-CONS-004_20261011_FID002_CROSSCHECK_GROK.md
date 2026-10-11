# LVL-CONS-004 — Cross-check LVL-FID-002 v0.1 (Grok): dự án + lớp + trạng thái + cô lập
ID: LVL-CONS-004 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-002 v0.1 → v0.2 · SRS-CS-001, 011, 012 · SL1-1, SL1-a, SL2-1d, SL2-1e, SL2-2e, SL3-3 · quyết định 17
Nguồn được hỏi: Grok (Andy hỏi ngoài, 2026-10-11 14:47) — nguyên văn ở `LVL-CONS-004/grok_fid002.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-002 v0.1 cho Grok (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Đánh giá phản biện FID-002, phương án tốt nhất?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 2.1a | Grok | `type` chỉ box / point → ghi rõ là giả định, dễ mở rộng (mask, obb) | Đúng; FID đã ghi OPN-09, chưa ghi "mở rộng được" | Nhận (ghi rõ) | FID-002 v0.2 §3.1 |
| 2.1b | Grok | Nhiều prompt + chọn / thử prompt sau này | **Đúng có điều kiện**: thử prompt chỉ trên **dev**, không trên gold (SL1-2 "never trained on"; LVL-CONS-002) | Nhận + ràng buộc | §3.1 |
| 2.1c | Grok | Thêm `description`, `created_by` | Không có trên slide; rẻ, giúp truy vết (V3) | Nhận (tuỳ chọn) | §3.1 |
| 2.2a | Grok | Trạng thái JSON dễ sửa tay → append-only + hash bằng chứng | **Đúng**: v0.1 chỉ ghi ở R1, chưa vào thiết kế / tiêu chí | Nhận | §3.2 + T2 |
| 2.2b | Grok | Thiếu trạng thái trước Stage 2 (đã duyệt nhãn / đủ để train) | **Đúng (V0 đọc slide 2)**: Stage 1 có quyết định *"Enough labels to train? e.g. [ ] images"* (SL2-1e) trước khi sang Stage 2 | Nhận | §3.2: cổng `ENOUGH_LABELS` do người quyết (ngưỡng OPN-02 / CT-009) |
| 2.2c | Grok | Retrain thất bại → không đẩy lùi trạng thái lớp | **Đúng (SL2-2e "Kept if better")**: trạng thái lớp giữ STAGE2; phiên bản model thuộc FID-007 | Nhận | §3.2 ghi chú |
| 2.2d | Grok | Ai được chuyển trạng thái? | Slide 3: *"single-user pipeline"* (SL3-3) → Phase 1 một người (Andy), ghi tên | Nhận | §3.2 |
| 2.3a | Grok | `resolve().is_relative_to(data_root)` + một lớp truy cập dữ liệu duy nhất (ProjectDataAccess) | **Đúng**: v0.1 chỉ nói chặn `..` / tuyệt đối — yếu hơn | Nhận | §3.3 + T4 |
| 2.3b | Grok | Test symlink **và hardlink** | Symlink: nhận (`resolve` theo symlink). **Hardlink: không kiểm được bằng đường dẫn** (cùng một tệp ở hai tên) → không nhận; chặn bằng việc chỉ ghi qua lớp truy cập | Nhận một phần | T4 |
| 2.3c | Grok | Model, tệp chấm, tệp trạng thái cũng trong thư mục của dự án | Đúng | Nhận | §3.3 |
| 2.4 | Grok | T6 trùng tên lớp; T7 người + lý do khi YES / NO; T8 version schema | T6 **đã có** (FID-001 `validate`, kế thừa ở T1) → ghi rõ; T7 nhận (thêm lý do); T8 nhận (rẻ) | Nhận | §4 |
| 3 | Grok | Q2 không reset lớp (tạo lớp mới); Q3 Phase 1 không xoá, chỉ đóng băng; Q4 không sửa tay | Khớp đề xuất của Claude ở v0.1 Q2; Q3, Q4 hợp lý | Nhận (chờ Andy chốt) | §6 |
| 4 | Grok | "Sẵn sàng 65–70%" | Ý kiến chủ quan, không kiểm được | — | — |

## 3. Kết luận + việc
- Grok: **12 ý → nhận 11 (đủ hoặc một phần), 1 không làm được (hardlink)**; điểm giá trị nhất: **cổng "đủ nhãn để train" trước Stage 2** (bám slide 2) và **một lớp truy cập dữ liệu duy nhất** cho cô lập.
- FID-002 → **v0.2 DRAFT**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Test hardlink**: kiểm bằng đường dẫn không phân biệt được hardlink; thay bằng quy tắc mọi đọc / ghi đi qua lớp truy cập dữ liệu của dự án.
- **Thử nhiều prompt** chỉ được trên dev, **không bao giờ trên gold**.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "đánh giá phản biện bài bản tư vấn đưa ra phương án tốt nhất cho dự án docs/records/Andy_Note/GROK.md" (#78, quyết định 17) |
