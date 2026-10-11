# LVL-CONS-001 — Cross-check LVL-FID-001 (Pilot): còn sót gì so với đề bài LineVue
ID: LVL-CONS-001 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-001 v1.0, LVL-EXP-001 v1.0 · SL1-1…SL1-5, SL1-a, SL1-b, SL2-1e · OPN-02, OPN-04, OPN-05 · quyết định 15, 16, 17
Nguồn được hỏi: Copilot ("Pilot", Andy hỏi ngoài, ngày 2026-10-11) — nguyên văn ở `LVL-CONS-001/pilot.md` (chép y nguyên từ `docs/records/Andy_Note/Pilot.md`, không sửa). `Andy_Note/GPT.md` rỗng → không có ý kiến GPT.

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi toàn bộ LVL-FID-001 (công cụ đo VLM zero-shot theo từng lớp, Hydro làm dự án mô phỏng) cho Copilot. Câu hỏi không do Claude soạn (ngoại lệ C2).

**Câu hỏi:**
- Q1 FID-001 còn sót gì so với yêu cầu LineVue (3 slide James)?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
Kiểm 2026-10-11 trên FID-001 v1.0, `src/lvl/`, `tests/test_lvl_score.py`, 3 ảnh slide (`docs/records/source/20261009_james_slides/`), lời Andy (`20261011_andy_yeu_cau.md`).

| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| Q1.1 | Pilot | Lõi còn "7 lớp, gradation, anomaly_id, phân bố box Hydro" | **SAI (V0 đọc code)**: 7 lớp chỉ ở `config.yaml` của dự án mô phỏng; gradation không dùng ở đâu; `anomaly_id` chỉ trong bộ chuyển Hydro `data.load_cableinspect`, lõi đọc trường chung `Gt.unit` | Không | — |
| Q1.2 | Pilot | T2 đếm theo 7 lớp Hydro | **Đúng nhưng đúng chỗ**: T2 kiểm **bộ chuyển Hydro** đọc đủ nhãn, không phải luật lõi | Không | — |
| Q1.3 | Pilot | Test còn assume 7 lớp | **SAI (V0)**: T6 `test_generic_any_number_of_classes` chạy 1 lớp + 3 lớp tên tuỳ ý | Không | — |
| Q1.4 | Pilot | RF-DETR 7 lớp là chuẩn so sánh chính | **SAI (V1 FID §1)**: ghi rõ "mốc tham chiếu", quyết định 16 của Andy, ngoài slide | Không | — |
| Q1.5 | Pilot | Chưa có phương án dataset LineVue (số lớp, gold, dev) | **Đúng một phần**: số lớp = khách khai (SL1-1); cỡ gold **chưa biết** (OPN-05, slide chỉ ghi "a small set"). Thiếu thật: mục "chạy trên dữ liệu LineVue thật" | Nhận phần thiếu | FID-001 v1.1 §3.5 |
| Q1.6 | Pilot | Gold 20–60 khung, 5–20 box / lớp; dev 20 khung | **Không truy được** về slide / lời Andy → V3 của Pilot | Không | — |
| Q1.7 | Pilot | Thiếu 3 tập train K10 / K25 / K50 "theo đề bài" | **SAI nguồn**: ý của bạn trong nhóm (#62), không có trên slide; thuộc Stage 2 *"Enough labels to train? e.g. [ ] images"* (SL2-1e, OPN-02, CT-009), không thuộc cold start zero-shot. Đã có K10 / K25 / K40 trong gói LVL-DS-001; K50 không làm được (bent strand 44 khung train) | Không (ngoài phạm vi) | FID-001 v1.1 §2 ghi rõ ngoài phạm vi |
| Q1.8 | Pilot | Thiếu pre-label model Stage 2 + vòng retrain | **Đúng là cần, nhưng là FID khác** (kế hoạch C7, SL2-2) | Không (ngoài phạm vi) | FID-001 v1.1 §2 |
| Q1.9 | Pilot | Thêm ngưỡng F1 / số box / độ khó / độ trưởng thành cho "good enough" | **Trái lời Andy (V1)**: "Đề bài mới của James không yêu cầu ngưỡng good‑enough … phụ thuộc số đo thật" (`20261011_andy_yeu_cau.md` §4); OPN-04 | Không | — |
| Q1.10 | Pilot | Lớp nào vào loop sớm / muộn | Slide có *"Classes join the loop at different times"* (SL1-a). Công cụ xuất số **theo lớp** = đầu vào cho quyết định; luật quyết định thuộc OPN-04 / FID Stage 1. Thiếu nhỏ: bảng từng lớp nên kèm **số đơn vị độc lập** để biết số có đáng tin không | Nhận phần nhỏ | FID-001 v1.1 §3.4 (đã có `units_found` — ghi rõ) |
| — | **Claude tự kiểm** (Pilot không thấy) | Khách không khai đơn vị độc lập → `score.units_of` lùi về **từng khung** (mức lỏng nhất), trái D-04 "mức chặt nhất dữ liệu cho phép" → KTC hẹp giả với LineVue | **V0 đọc code** — lỗi thật (không ảnh hưởng Hydro vì có `anomaly_id`) | Sửa | `src/lvl/score.py` + test; FID-001 v1.1 |

## 3. Kết luận + việc
- **Pilot: 10 ý → nhận 2 phần nhỏ (Q1.5, Q1.10), 8 ý không nhận** (sai với tệp thật, hoặc không có trong đề bài, hoặc ngoài phạm vi FID-001).
- **FID-001 v1.1** (sửa nhỏ, không đổi tiêu chí đã duyệt): §2 phạm vi ghi rõ Stage 2 → C7, K-shot → CT-009; §3.4 mức lùi đơn vị độc lập = nhóm (video / lượt chụp); §3.5 chạy trên dữ liệu LineVue.
- Code: `score.units_of` lùi về nhóm của khung; test mới.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Ngưỡng "good enough"** (F1 tối thiểu, số box, độ khó, độ trưởng thành): đề bài không có; Andy nói rõ không đặt trước, chốt theo số đo thật (OPN-04).
- **Cỡ gold / dev cụ thể** (20–60 khung, 5–20 box): không có nguồn; cỡ gold là OPN-05 hỏi James.
- **K10 / K25 / K50, pre-label model Stage 2**: đúng việc nhưng thuộc Stage 2 (SL2), không thuộc FID-001 cold start (SL1); K-shot đã có trong LVL-DS-001.
- **"Lõi còn dấu Hydro" / "test assume 7 lớp" / "RF-DETR là chuẩn chính"**: sai với code và FID v1.0 (kiểm V0).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong (DONE) — Andy: "yêu cầu claude đọc phần ý kiến cross check cho tôi biết còn sót gì" · "claude là dev chính … tôi sẽ quyết theo đề xuất" · "và phải bám theo yêu cầu đề bài" (#67, #68, quyết định 17) |
