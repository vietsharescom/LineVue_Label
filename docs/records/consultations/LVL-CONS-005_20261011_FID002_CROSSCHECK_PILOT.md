# LVL-CONS-005 — Cross-check LVL-FID-002 v0.1 (Pilot)
ID: LVL-CONS-005 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-002 v0.2 → v0.3, LVL-FID-005 v0.1 → v0.2 · SRS-CS-001, 008, 011, 012 · SL1-1, SL1-a, SL1-5 · OPN-01, OPN-06 · CA-004 · quyết định 17
Nguồn được hỏi: Copilot "Pilot" (Andy hỏi ngoài, 2026-10-11 14:48) — nguyên văn ở `LVL-CONS-005/pilot_fid002.md`. Pilot đọc **FID-002 v0.1**; v0.2 (sau LVL-CONS-004) đã có nhiều ý dưới đây.

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-002 v0.1 cho Pilot (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Đánh giá phản biện FID-002, phương án tốt nhất?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1a | Pilot | "Mỗi dự án = một LineVue **site / feeder** / khách" | **Không truy được (V0)**: `docs/records/source/` + SRS không có chữ site / feeder; LineVue là gì còn là **OPN-01** | Không (giữ "một khách / một bộ dữ liệu") | — |
| 1b | Pilot | Ví dụ đơn vị độc lập cho LineVue: `span_id`, `tower_id`, `inspection_run` | **Không truy được (V0)**: tự giả định LineVue là đường dây; ví dụ chung (video / lượt chụp) đã có | Không | — |
| 2.1 | Pilot | Thư mục con cố định + mọi module chỉ đọc qua `project.py` | **Đã có ở v0.2** (`ProjectStore`, `projects/<mã>/{data, gold, preds, scores, models, state}`) | Đã làm | — |
| 2.2 | Pilot | Ví dụ lớp "sát LineVue": *broken insulator*, *vegetation near conductor* + ảnh mẫu | **Không truy được (V0)** — đây đúng loại "nhiễm giả định" của CA-004; FID dùng ví dụ trung tính | Không | — |
| 2.3a | Pilot | Trạng thái có `history[]` | **Đã có ở v0.2** (sổ sự kiện ghi nối tiếp + chuỗi hash) | Đã làm | — |
| 2.3b | Pilot | Ghi `decision` + `threshold` cho YES / NO | **Đúng một phần**: ghi **cơ sở người dùng để quyết** (số / ngưỡng họ dựa vào) là truy vết tốt; **không** đặt ngưỡng sẵn trong công cụ (OPN-04, lời Andy) | Nhận (trường `basis` tự do) | FID-002 v0.3 §3.2; FID-005 v0.2 |
| 2.4a | Pilot | Tên lớp không trùng / không rỗng; prompt không toàn khoảng trắng; câu đầu dùng cho zero-shot | **Đã có** (FID-001 `validate` + test; v0.2 §3.1 ghi "câu đầu") | Đã làm | — |
| 2.4b | Pilot | `independence_unit` nếu khai **phải có trong metadata**; nếu không khai, **ghi log rõ** việc lùi về group | **Đúng, mới (V0 đọc FID-002 v0.2)**: chưa có kiểm tồn tại trường, chưa có log lùi | Nhận | FID-002 v0.3 §3.1 + T1 |
| 3 | Pilot | Câu "khoá đề bài": một dự án = một khách, không gộp; lớp không cùng tiến độ; **"good enough" chấm riêng từng lớp, không gộp lớp** | Hai câu đầu đã có (§1, T3); câu thứ ba **đúng và nên ghi rõ ở FID-005** (slide "once per class") | Nhận (câu 3) | FID-005 v0.2 §1 |
| 4 | Pilot | Thêm ví dụ dự án "linevue_demo" 3 lớp *insulator / vegetation / spacer* + test thêm lớp thứ 4 | Test "thêm lớp khi lớp cũ ở STAGE2" **đã có (T3)**; tên lớp kiểu đường dây **không nhận** (như 2.2) | Không (đã có phần đúng) | — |

## 3. Kết luận + việc
- Pilot: 10 ý → **nhận 3** (cơ sở quyết định, kiểm / log đơn vị độc lập, câu "chấm riêng từng lớp"), **4 đã có ở v0.2**, **3 không nhận** vì tự giả định LineVue là đường dây điện (không có trong đề bài — OPN-01).
- FID-002 → v0.3; FID-005 → v0.2.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Mọi ví dụ "LineVue world"** (insulator, vegetation, spacer, tower, span, feeder, site): đề bài **không nói LineVue là dữ liệu gì** (OPN-01). Viết ví dụ như vậy vào FID là đưa giả định vào thiết kế — đúng lỗi CA-004. Ví dụ trong FID giữ **trung tính** cho tới khi James trả lời.
- **Ngưỡng trong công cụ** (vd "F1 ≥ 0,6"): chỉ ghi lại như *cơ sở người đã dùng*, không đặt sẵn.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "đánh giá phản biện bài bản tư vấn đưa ra phương án tốt nhất cho dự án docs/records/Andy_Note/Pilot.md" (#79, quyết định 17) |
