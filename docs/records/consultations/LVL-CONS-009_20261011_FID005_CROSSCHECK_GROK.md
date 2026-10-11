# LVL-CONS-009 — Cross-check LVL-FID-005 v0.3 (Grok)
ID: LVL-CONS-009 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-005 v0.4 → v0.5 · SRS-CS-004, 008–010 · SL1-5, SL1-b · Andy #70 · LVL-CONS-008 · quyết định 17
Nguồn được hỏi: Grok (Andy hỏi ngoài, 2026-10-11 16:12) — nguyên văn ở `LVL-CONS-009/grok_fid005.md`. Grok đọc **v0.3**; v0.4 (sau LVL-CONS-008, GPT) đã có phần lớn ý.

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-005 v0.3 cho Grok (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Đánh giá phản biện FID-005, phương án tốt nhất?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 2.1a | Grok | Nháp chỉ có box (SAM 3 chưa chạy) vẫn phải chấm được | **Mới, đúng**: v0.4 chỉ ghi chung "loại đầu ra không hỗ trợ" | Nhận | FID-005 v0.5 §3.2 |
| 2.1b | Grok | FID-005 chỉ gọi hàm chuyển trạng thái của FID-002, không tự quản trạng thái | v0.4 §3.7 đã ghi "ghi vào sổ sự kiện FID-002"; **chưa có tiêu chí** | Nhận (thêm T7) | §3.7 + T7 |
| 2.2a | Grok | Mask: **lấy F1 @ IoU 0,5 làm số chính** khi so model | **Không có trong đề bài**; ngưỡng IoU chính cho mask LineVue là một **quyết định** (EXP-001 dùng 0,3 để cùng thang Auto_Label, Andy #70). Không tự đổi | Không — chuyển thành câu hỏi Q4 cho Andy | §6 Q4 |
| 2.2b | Grok | Định nghĩa mask IoU đầu–cuối | **Đã có ở v0.4** (LVL-CONS-008 P0-3) | Đã làm | — |
| 2.2c | Grok | OBB chỉ trên cặp đã ghép | **Đã có ở v0.4** §3.6 | Đã làm | — |
| 2.3 | Grok | Báo cả 2 chiều SAM 3 (box từ mask vs box VLM; mask vs gold) | **Đã có ở v0.4** §3.4 (3 câu hỏi) | Đã làm | — |
| 2.4a | Grok | `basis` có cấu trúc tối thiểu (`primary_metric`, `value`, `note`) | GPT (CONS-008) khuyên **không ép** `basis` là ngưỡng số. Kết hợp: cấu trúc **tuỳ chọn** + ghi chú tự do bắt buộc | Nhận một phần | §3.7 |
| 2.4b | Grok | Kiểm hash gold khi ghi quyết định | **Đã có ở v0.4** §3.7 | Đã làm | — |
| 2.5 | Grok | T5 để FID-007 chịu chính; thêm T7 (hash gold khác → từ chối so); T8 (quyết định gọi đúng hàm FID-002) | T5: **đã như vậy ở v0.4**; "hash khác → từ chối" **đã có** (T3 v0.4); T8 → nhận thành T7 | Nhận phần chưa có | T7 |
| 3 | Grok | Ghi rõ prompt đã dùng; đồng bộ `scores/` ↔ trạng thái phải nhất quán | Prompt đã dùng: **đã có** (§3.8); nhất quán: FID-002 ghi nguyên tử + quyết định chỉ nhận `evaluation_id` tồn tại (T4) | Đã làm | — |
| 4 | Grok | "Sẵn sàng ~80%" | Ý kiến chủ quan | — | — |

## 3. Kết luận + việc
- Grok: 11 ý → **nhận 3** (nhánh chỉ box, T7 gọi hàm FID-002, `basis` cấu trúc tuỳ chọn), **6 đã có ở v0.4**, **1 chuyển thành câu hỏi Andy** (ngưỡng IoU chính cho mask), 1 ý kiến chủ quan.
- FID-005 → **v0.5**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Tự đổi số chính sang IoU 0,5**: không có căn cứ trong đề bài; là quyết định của Andy (Q4).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "đánh giá phản biện bài bản tư vấn đưa ra phương án tốt nhất cho dự án docs/records/Andy_Note/GROK.md" (#84, quyết định 17) |
