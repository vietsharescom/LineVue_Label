# LVL-CONS-008 — Cross-check LVL-FID-005 v0.3 (GPT)
ID: LVL-CONS-008 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-005 v0.3 → v0.4 · SRS-CS-003, 004, 008–010 · ADD-05 · SL1-2, SL1-5, SL1-b, SL2-2e · OPN-04, OPN-08 · Andy #70 · quyết định 17, 19
Nguồn được hỏi: GPT (Andy hỏi ngoài, 2026-10-11 16:09) — nguyên văn ở `LVL-CONS-008/gpt_fid005.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-005 v0.3 cho GPT (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Đánh giá phản biện FID-005, phương án tốt nhất?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| P0-1 | GPT | Dùng gold để chọn ngưỡng / prompt / model lặp lại → lạc quan; số chính không lấy F1 tốt nhất trên gold; tách tập phát triển / tập quyết định / tập xác nhận độc lập | **Đúng (V1)**. Phạm vi: EXP-001 vẫn giữ ngưỡng tốt nhất để so số Auto_Label (Andy #70); **FID-005 (quyết định LineVue) thì nhận**. Tách gold = **ADD-05** (SRS §4, chờ Andy chọn) — liên kết, không tự quyết | Nhận | FID-005 v0.4 §3.1 |
| P0-2 | GPT | Quy tắc mask đủ chặt: dự đoán thừa, 1 mask phủ nhiều gold, IoU < 0,3, ảnh không vật, mask rỗng (dự đoán / gold); "mask rỗng → bỏ" sai | **Đúng (V0 đọc v0.3 T2)**: "bỏ" mask rỗng làm model trả nhiều mask rỗng trông tốt hơn | Nhận | §3.2 bảng ca biên |
| P0-3 | GPT | Định nghĩa mask IoU đầu–cuối = trung bình trên vật gold (bỏ sót = 0); báo kèm P / R / F1 vì nó không phạt dự đoán thừa | Đúng | Nhận | §3.2 |
| P0-4 | GPT | "≥ 5 đơn vị" là tối thiểu để báo, không bảo đảm đủ mạnh; bootstrap ghép cặp theo đơn vị, tính lại F1 mỗi lần | Đúng; khớp luật Andy #70 (chỉ diễn đạt rõ hơn) | Nhận | §3.3 |
| P1-3 | GPT | SAM 3 giúp / hại: quy tắc mask → box cố định, cùng ảnh, ghép độc lập 2 nhánh, bootstrap tính lại, đếm đầu ra lỗi; **giới hạn**: SAM 3 chỉ tinh chỉnh ứng viên của VLM, không chứng minh tìm được vật VLM sót; 3 câu hỏi tách riêng | Đúng | Nhận | §3.4 |
| P1-4 | GPT | Bảng A × B: hàng = lớp prompt, cột = lớp gold, không đếm lặp gold, đếm theo đơn vị, chỉ là chẩn đoán, không kết luận nguyên nhân | Đúng | Nhận | §3.5 |
| 5 | GPT | OBB chỉ là phép đo phụ đến khi OPN-08 chốt; góc tuần hoàn, vật gần vuông, đơn vị sai lệch tâm | Đúng | Nhận | §3.6 |
| 6 | GPT | Quyết định: `basis` không bắt buộc là số; gắn đúng lớp + phiên bản định nghĩa; định danh + thời điểm; quyết định lại = sự kiện mới, không ghi đè | Đúng; khớp FID-002 v0.5 (class_id, definition_version, sổ sự kiện) | Nhận | §3.7 |
| 7 | GPT | Mở rộng T1–T6 (ca biên, file sai lớp / sai model, quyết định lặp, IoU = 0,3 đúng biên); "lệch nửa = 1/3" chỉ đúng hình chữ nhật cùng cỡ | Đúng | Nhận | §4 |
| 7.2 | GPT | Hash: manifest ảnh, **nội dung** nhãn / mask, định nghĩa lớp, cấu hình chấm (ngưỡng, luật ghép, phiên bản bộ chấm) | Đúng (v0.3 chỉ hash danh sách khung + nhãn) | Nhận | §3.8 |
| 7.3 | GPT | Chống gold rò vào train: bản sao, cache, manifest, ảnh trùng nội dung khác tên, đơn vị bị chia giữa gold và train | Đúng một phần cho FID-005: kiểm **hash nội dung ảnh** + **đơn vị độc lập** giao nhau là làm được; hợp đồng đầy đủ thuộc FID-003 / 007 | Nhận phần FID-005 | §3.1 + T5 |
| 8 | GPT | Tệp chấm: đường dẫn dùng ID an toàn, `evaluation_id` duy nhất, không ghi đè, đủ trường tái lập | Đúng; khớp FID-002 v0.5 (class_id) | Nhận | §3.8 |
| 9 | GPT | Đồng bộ FID-002 / 005 / 007 | Đúng; FID-002 v0.5 đã có phần lớn; FID-007 chưa viết | Nhận (ghi phụ thuộc) | §2 |

## 3. Kết luận + việc
- GPT: **13 ý → nhận cả 13** (1 ý giới hạn phạm vi: EXP-001 giữ cách cũ theo Andy #70). Không ý nào trái đề bài hay quyết định Andy; không tự đặt ngưỡng.
- FID-005 → **v0.4 DRAFT**. Liên kết ADD-05 (tách gold) — Andy chọn trong PA-009.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- (không có ý nào bị bác) — chỉ giới hạn: luật "không lấy F1 tốt nhất trên gold làm số chính" áp cho **quyết định LineVue (FID-005)**; EXP-001 trên Hydro giữ số chính theo ngưỡng tốt nhất để so số Auto_Label (Andy #70), số chọn chéo là số phụ.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "đánh giá phản biện bài bản tư vấn đưa ra phương án tốt nhất cho dự án docs/records/Andy_Note/GPT.md" (#83, quyết định 17) |
