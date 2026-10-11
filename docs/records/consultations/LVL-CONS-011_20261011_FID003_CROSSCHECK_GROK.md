# LVL-CONS-011 — Cross-check LVL-FID-003 v0.1 (Grok)
ID: LVL-CONS-011 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-003 v0.2 → v0.3 · SRS-CS-002, 003, 004 · SL1-2, SL1-b · ADD-05 · OPN-05 · Andy #70 · LVL-CONS-010 · quyết định 17
Nguồn được hỏi: Grok (Andy hỏi ngoài, 2026-10-11 16:36) — nguyên văn ở `LVL-CONS-011/grok_fid003.md`. Grok đọc **v0.1**; v0.2 (LVL-CONS-010) đã có câu "Hydro chỉ là mô phỏng".

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-003 v0.1 cho Grok (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Tư vấn phản biện FID-003?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 2.1a | Grok | Gold **chỉ đọc** sau đóng băng; **không có đường đọc gold cho mục đích khác ngoài chấm**; FID-007 nhận **hash**, không nhận đường dẫn / danh sách khung | **Đúng, lỗ hổng thật (V0 đọc v0.2)**: FID chỉ *nói* "không dùng để chọn prompt", chưa có cơ chế ép bằng code | Nhận | FID-003 v0.3 §3.5 + T7 |
| 2.1b | Grok | Duyệt ADD-05 sớm (tách decision / holdout) | Khớp khuyến nghị FID-005 Q3; vẫn là quyết định của Andy (PA-009) | Ghi nhận (Andy quyết) | §6 |
| 2.1c | Grok | "Dưới **15–20** đơn vị thì kết luận chỉ để tham khảo" | **Không nhận**: số tự đặt, trái luật Andy #70 (≥ 5); FID-005 §3.3 đã ghi ≥ 5 **là tối thiểu, không bảo đảm đủ** | Không | — |
| 2.2 | Grok | Đơn vị xuất hiện ở nhiều video / lượt chụp; xuất `gold_units.json` (đơn vị + mọi khung) làm bằng chứng | **Đúng, lỗ hổng thật**: một khung có thể chứa **2 đơn vị** → phải gom **nhóm liên thông** (đơn vị cùng xuất hiện trong một khung đi cùng nhau), như cách chia của Auto_Label (CAL-RPT-022 §2.2 bước 1) — v0.2 chưa có | Nhận | §3.1 + T1 |
| 2.3a | Grok | `annotation_hash` trên dữ liệu **chuẩn hoá** (không phụ thuộc thứ tự khoá / khoảng trắng) | Đúng | Nhận | §3.3 |
| 2.3b | Grok | Không bao giờ ghi đè hash cũ; manifest có hash ảnh, hash nhãn, đơn vị, người gán, thời điểm, `definition_version` | Phần lớn đã có; **thiếu `definition_version`** trong manifest | Nhận phần thiếu | §3.3 |
| 2.4 | Grok | Phase 1 ưu tiên nhánh Hydro; CVAT riêng chỉ khi Andy duyệt Q2; task CVAT gắn `class_id` + `definition_version` | Đúng; khớp Q2 | Nhận | §3.2 |
| 2.5 | Grok | Gold Hydro không bao giờ dùng để quyết "good enough" cho lớp LineVue | Đúng (v0.2 đã có câu "chỉ là mô phỏng"; thêm câu này) | Nhận | §3.4 |
| 4 | Grok | Mở đầu khẳng định "gold = tập đánh giá bất biến" | Đúng, rẻ | Nhận | §1 |

## 3. Kết luận + việc
- Grok: 9 ý → **nhận 7**, 1 ghi nhận để Andy quyết (ADD-05), **không nhận 1** (15–20 đơn vị).
- Hai lỗ hổng thật: **(1) chưa ép bằng code việc gold chỉ dùng để chấm**; **(2) chưa gom nhóm liên thông khi một khung có 2 đơn vị** (có thể làm rò đơn vị giữa gold và phần còn lại).
- FID-003 → **v0.3**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Ngưỡng 15–20 đơn vị**: tự đặt; luật hiện hành ≥ 5 (Andy #70), và đã ghi rõ ≥ 5 chỉ là tối thiểu.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "Tư vấn phản biện cho fid 003. docs/records/Andy_Note/GROK.md" (#90, quyết định 17) |
