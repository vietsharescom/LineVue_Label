# LVL-CONS-015 — Cross-check LVL-FID-004 v0.1 (GPT)
ID: LVL-CONS-015 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-004 v0.1 → v0.3 · SRS-CS-007, SRS-ST1-003 · OPN-08 · ADD-03 · FID-003 v1.0 §3.0, §3.5 · FID-005 v1.0 §3.2, §3.4 · quyết định 17
Nguồn được hỏi: ChatGPT (Andy hỏi ngoài, 2026-10-11 17:12) — nguyên văn ở `LVL-CONS-015/gpt_fid004.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-004 v0.1 cho GPT (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Tư vấn phản biện FID-004?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | GPT | Giữ: 2 pha, 2 tầng báo riêng; T5 là tất định không phải chất lượng; OBB thật cần ca biên | Đúng | Nhận | FID-004 v0.3 §3.3, T5 |
| 2 (P0) | GPT | **Kiểm API thật trước khi khoá thiết kế**: `multimask_output=False` chưa chắc hợp lệ với `Sam3Model` / `Sam3Processor`; spike: 1 / nhiều box, box sai, mask rỗng, cấu trúc đầu ra | **ĐÚNG — lỗi thật của Claude (V0)**: đọc mã nguồn `transformers` 5.14.1 trên máy: `Sam3Model` nhận box là **mẫu khái niệm** (chuẩn hoá cx, cy, w, h; tìm mọi vật giống), **không có** `multimask_output`; box → mask kiểu SAM 2 là **`Sam3TrackerModel`** (`input_boxes`, `multimask_output` mặc định `True`), đúng lớp Auto_Label đã dùng (`exp063_sam3_sanity.py`, V1). Số 1,97 s / 3,96 GB (CAL-EXP-006) đo `Sam3Model` → không áp được | Nhận | §3.2 Model, S0, T0 |
| 2.1 | GPT | Hợp đồng box: xywh → xyxy pixel ảnh gốc, diện tích dương, luật cắt cố định, lỗi có cấu trúc, lưu box gốc + box chuẩn hoá | Đúng | Nhận | §3.2, T8 |
| 2.3 | GPT | Point: không tự suy điểm từ box; chưa định nghĩa → ghi "chưa hỗ trợ" | Đúng; slide ghi box prompt | Nhận | §2, Q5, T8 |
| 3 | GPT | Ma trận A (box gold) / B (box VLM) / C (thời gian người sửa) | A: **sửa nguồn box** (FID-003 §3.5 — LVL-CONS-013 2.4). B: nhận, tính cả VLM bỏ sót (FID-005 §3.2 đã có). C: thuộc Stage 1 CVAT → FID-006 | Nhận một phần | §5 |
| 3.1 | GPT | Bảng đọc lỗi (box tốt / mask kém …) | Đúng, rẻ | Nhận | §5 |
| 3.2 | GPT | Trước khi chấm: số ảnh / mask / đơn vị độc lập, nguồn mask, ánh xạ box ↔ mask, tập đã dùng để chọn gì chưa | Đúng; trùng FID-003 §3.0 | Nhận | §5 |
| 4 | GPT | So SAM 2 Tiny / SAM 2 / SAM 3 bằng EXP riêng, cùng ảnh, cùng box, cùng chấm | Slide ghi **SAM 3**; so model khác = ngoài đề bài (cần ADD). Auto_Label đã có bằng chứng SAM 2 / 2.1 / SAM 3 làm mịn âm tính (CAL-EXP-063 §5, V1). Đề xuất: chỉ mở khi tầng (a) SAM 3 kém | Thành câu hỏi | Q4 |
| 5.1–5.3 | GPT | Quy ước OBB đầy đủ (tâm pixel, w / h theo cạnh, góc từ trục nào, 180 ≡ 0); 1,2 là ngưỡng đề xuất; mask rỗng không có OBB; mask suy biến; `component_count`; không bỏ mảnh nhỏ; tách `vlm_box` / `mask_aabb` / `mask_obb`; T2 / T3 thêm ca biên (1°, 179°, mỏng, sát góc, 1 pixel, có lỗ, nhiều mảnh, 4 đỉnh) | Đúng, rẻ | Nhận | §3.3, T2, T3 |
| 6 | GPT | `sam3_licence` mở rộng (tên, ngày bản, hash LICENSE, revision, ghi chú phạm vi); kiểm trước khi tải / nạp; hash đổi → dừng; cờ `true` không phải kết luận pháp lý | Đúng; trùng LVL-CONS-014 2.1 | Nhận | §3.1, T1 |
| 7.1 | GPT | Schema mỗi dự đoán (định danh, nguồn prompt, model, mask, điểm, hình học, hiệu năng, lỗi) + hash ảnh, hash cấu hình, bản thuật toán hình học; điểm SAM 3 chỉ ghi khi đã hiểu nghĩa | Đúng | Nhận | §3.5, §3.4 |
| 7.2 | GPT | FID-005 nhận mask IoU, P / R / F1, IoU đầu–cuối tính vật bỏ sót, theo đơn vị độc lập | **Đã có** ở FID-005 v1.0 (§3.2, §3.4) | Đã có | — |
| 7.3 | GPT | Khoá cấu hình hậu xử lý, ghi mỗi lượt, không chọn ngưỡng trên gold | Đúng | Nhận | §3.2 Hậu xử lý |
| 8 | GPT | T4: bắt đầu 1 ảnh, ghi VRAM trước / sau nạp / warm-up / đỉnh / sau giải phóng, 0 OOM; 5,5 GB là mục tiêu không phải bảo đảm. T5a / T5b | Đúng | Nhận | T4, T5, §5 |
| 11 | GPT | Thứ tự: API + licence → test không GPU → GPU → EXP | Đúng | Nhận | §5 |

## 3. Kết luận + việc
- GPT: 15 ý → **nhận 11**, **nhận một phần 1** (ma trận A / B / C), **đã có 1** (7.2), **thành câu hỏi Andy 1** (Q4 so SAM 2), ý "giữ" 1.
- **Phát hiện có giá trị nhất của cả 3 AI:** P0 kiểm API → lộ **lỗi Claude chọn sai lớp model** (`Sam3Model` thay vì `Sam3TrackerModel`). Nếu code theo v0.1, SAM 3 sẽ "tìm vật giống box" thay vì "vẽ mask cho đúng box" — sai đúng ô slide *"Box prompt → mask"*. Ghi vào điều tra #98.
- FID-004 → **v0.3**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Box gold trong FID-004:** gold chỉ FID-005 đọc (FID-003 §3.5).
- **Thử nghiệm C (thời gian người sửa) trong FID-004:** thuộc Stage 1 CVAT (FID-006).
- **So SAM 2 trong FID-004:** ngoài slide; EXP riêng nếu Andy duyệt (Q4).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy #97 "hoàn tất luôn fid 004" (GPT.md cập nhật 17:12, quyết định 17) |
