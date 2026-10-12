# LVL-CONS-014 — Cross-check LVL-FID-004 v0.1 (Grok)
ID: LVL-CONS-014 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-004 v0.1 → v0.3 · SRS-CS-007, SRS-ST1-003 · OPN-08 · ADD-03 · FID-003 v1.0 §3.5 · FID-005 v1.0 · quyết định 17
Nguồn được hỏi: Grok (Andy hỏi ngoài, 2026-10-11 17:12) — nguyên văn ở `LVL-CONS-014/grok_fid004.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-004 v0.1 cho Grok (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Tư vấn phản biện FID-004?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | Grok | Giữ: đúng slide box prompt, không text prompt, cổng licence, theo pha, OBB rõ + `angle_unstable` | Khớp v0.1 | — | — |
| 2.1 | Grok | Khối `sam3_licence` riêng mỗi dự án, log người + ngày, **hash tệp LICENSE**, dừng cứng không "cảnh báo rồi chạy"; T1.1 | Đúng, rẻ; trùng LVL-CONS-015 §6 | Nhận | FID-004 v0.3 §3.1, T1 |
| 2.2a | Grok | `sam_score` thấp → `low_confidence` (ngưỡng tạm) | Ngưỡng **tự đặt**; điểm SAM 3 là điểm tự đánh giá, chưa xác minh ý nghĩa (LVL-CONS-015 §7.1). **Nhận phần ghi điểm**, không gắn cờ | Nhận một phần | §3.4 `sam3_iou_score` |
| 2.2b | Grok | Đếm + báo tỉ lệ `invalid` theo lớp; T7 "không > X %" (Andy chốt X sau) | Đếm: nhận. X: chưa có số → để sau EXP | Nhận một phần | §3.2 Lỗi, §3.5 dòng cuối |
| 2.2c | Grok | T5 cho phép sai khác ≤ 0,1 % pixel / IoU ≥ 0,999 | Ngưỡng tự đặt trước khi có số. Giữ T5a trùng 100 %; không trùng → ghi số + báo Andy chọn (ghi đề xuất 0,999 vào T5) | Nhận một phần | T5 |
| 2.2d | Grok | Không có đường code nào nạp đồng thời 2 model; đo VRAM lúc chuyển pha | Đúng | Nhận | §3.2 Theo pha, T4 |
| 2.3 | Grok | Test 3–4 mảnh rời; AABB w, h > 0; schema luôn có trường OBB (null / unstable) | Đúng, rẻ | Nhận | §3.3, T2, T3 |
| 2.4 | Grok | T8: đầu ra có box VLM gốc + box từ mask + điểm SAM để FID-005 so "SAM 3 giúp hay hại" | v0.1 đã có ý; v0.3 thành schema §3.5 | Nhận | §3.5 |
| 2.5 | Grok | Hai tầng (a) box gold / (b) box VLM là bắt buộc | **Sửa nguồn box (a)**: box gold trong FID-004 trái FID-003 v1.0 §3.5 (đã sửa ở v0.2, LVL-CONS-013 2.4) | Nhận (sửa nguồn) | §5 |
| 3.4 | Grok | Point prompt cần test riêng | LVL-CONS-015 2.3: chưa có định nghĩa điểm → **chưa hỗ trợ**, lỗi rõ ràng (Q5) | Nhận hướng GPT | §2, T8 |
| 4 | Grok | Ghi rõ SAM 3 không fine-tune trong LVL | v0.1 đã có ("Train SAM 3" ở Không làm) | Đã có | — |

## 3. Kết luận + việc
- Grok: 11 ý → **nhận 6**, **nhận một phần 4** (bỏ ngưỡng tự đặt / sửa nguồn box), **đã có 1**.
- Grok **không** phát hiện lỗi lớp model (`Sam3Model` vs `Sam3TrackerModel`) — xem LVL-CONS-015.
- FID-004 → **v0.3** (gộp LVL-CONS-013 / 014 / 015).

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Ngưỡng `low_confidence`, X % invalid, IoU ≥ 0,999 đặt trước:** chưa có số đo; ghi số thô, Andy chốt sau EXP.
- **Box gold trong FID-004:** gold chỉ FID-005 đọc (FID-003 §3.5).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy #97 "hoàn tất luôn fid 004" (GROK.md cập nhật 17:12, quyết định 17) |
