# LVL-CONS-010 — Cross-check LVL-FID-003 v0.1 (Pilot)
ID: LVL-CONS-010 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-003 v0.1 → v0.2 · SRS-CS-002, 003, 004 · SL1-2, SL1-b, SL3-3 · OPN-01, OPN-05 · FID-002 v1.0 (`description`) · quyết định 15, 17
Nguồn được hỏi: Copilot "Pilot" (Andy hỏi ngoài, 2026-10-11 16:35) — nguyên văn ở `LVL-CONS-010/pilot_fid003.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-003 v0.1 cho Pilot (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Tư vấn phản biện FID-003?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | Pilot | Giữ: gold chỉ chấm, chọn theo đơn vị, đóng băng hash + phiên bản, kiểm nhập, xuất hash cho FID-007 | Khớp FID-003 v0.1 | — | — |
| 2.1 | Pilot | Bảng khuyến nghị cỡ gold: *vegetation, insulator* 10–20 đơn vị; *spacer, clamp* 8–15; *hairline crack* 5–10 | **SAI (V0)**: lớp kiểu đường dây **không có trong đề bài** (OPN-01) — **lần thứ 3** (LVL-CONS-005, 007); số 8–20 **tự đặt**; cỡ gold là **OPN-05** (James) | Không | — |
| 2.2 | Pilot | Người thứ hai xem lại 10–20 % gold; trường `reviewer`, `review_notes` | Phase 1 là **một người dùng** (SL3-3) → không có người thứ hai; tỉ lệ 10–20 % tự đặt. **Nhận một phần:** trường `reviewer` / `review_notes` **tuỳ chọn** + **tự kiểm lại** (cùng người gán lại một mẫu nhỏ sau một thời gian, ghi chênh lệch) | Nhận một phần | FID-003 v0.2 §3.2 |
| 2.3 | Pilot | Người gán cần **định nghĩa vận hành** rõ hơn prompt VLM | **Đúng**: prompt VLM ngắn. FID-002 v1.0 **đã có** trường `description` → dùng làm định nghĩa cho người gán (khuyến nghị viết rõ "thế nào là có / không"); CVAT hiện cả hai. Không cần trường mới | Nhận (dùng `description`) | §3.2 |
| 2.4 | Pilot | Tỉ lệ âm tính mặc định 20–40 %; âm tính chọn từ đơn vị khác đơn vị có lỗi | Tỉ lệ 20–40 % **tự đặt** → không nhận số; **nhận**: âm tính chọn **theo đơn vị**, từ đơn vị không có lớp đó, và **báo số / tỉ lệ âm tính** trong `gold_manifest.json` (Hydro G-cân: 60 / 442 khung sạch) | Nhận một phần | §3.1 |
| 2.5 | Pilot | Nhấn mạnh nhánh Hydro **chỉ là mô phỏng** | Đúng, rẻ | Nhận | §3.4 |

## 3. Kết luận + việc
- Pilot: 5 góp ý → **nhận 3** (2.3 đủ; 2.2, 2.4 một phần), **nhận 1 câu chữ** (2.5), **không nhận 1** (2.1).
- **Mẫu lặp lại lần 3**: Pilot tự giả định LineVue = đường dây điện + tự đặt ngưỡng số. Khuyến nghị cho Andy giữ nguyên: dán kèm *"LineVue là dữ liệu gì chưa biết (OPN-01); không đặt ngưỡng / cỡ (OPN-04, OPN-05)"* khi hỏi Pilot.
- FID-003 → **v0.2**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Cỡ gold theo "loại lớp" kiểu đường dây**: không có trong đề bài; cỡ gold là OPN-05.
- **Người kiểm thứ hai bắt buộc / tỉ lệ cố định**: Phase 1 một người dùng (SL3-3).
- **Tỉ lệ âm tính cố định**: khai trong cấu hình, báo ra số thật.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "Tư vấn phản biện cho fid 003. docs/records/Andy_Note/Pilot.md" (#89, quyết định 17) |
