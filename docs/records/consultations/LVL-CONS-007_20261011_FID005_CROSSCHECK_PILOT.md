# LVL-CONS-007 — Cross-check LVL-FID-005 v0.1 / v0.2 (Pilot)
ID: LVL-CONS-007 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-005 v0.2 → v0.3 · SRS-CS-004, 008–010 · SL1-5, SL1-b, SL2-2e · OPN-01, OPN-04 · quyết định 17, 19 · Andy #70 (≥ 5 đơn vị) · LVL-CONS-005
Nguồn được hỏi: Copilot "Pilot" (Andy hỏi ngoài, 2026-10-11 15:00) — nguyên văn ở `LVL-CONS-007/pilot_fid005.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-005 cho Pilot (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Đánh giá phản biện FID-005, phương án tốt nhất?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | Pilot | Giữ: chấm từng lớp, không tự quyết, dùng bộ chấm FID-001, mask cho SAM 3, liên kết FID-002 | Khớp FID-005 v0.2. Ghi chú: Pilot gọi bộ chấm là "chuẩn CAL không được thay đổi" — **sai cách hiểu**: LVL viết mới, chỉ *hiệu chuẩn* cùng thang với số Auto_Label (FID-001 T1) | — | — |
| A | Pilot | Bảng "khung quyết định" có **ngưỡng số** theo loại lớp: *insulator, vegetation* F1 ≥ 0,55; *spacer, clamp* ≥ 0,50; *hairline crack* ≥ 0,40 | **SAI 2 lần (V0)**: (1) tên lớp kiểu đường dây **không có trong đề bài** (grep `docs/records/source/` + SRS = 0; OPN-01); (2) **đặt ngưỡng trước** trái lời Andy (*"Đề bài mới của James không yêu cầu ngưỡng good-enough … phụ thuộc số đo thật"*, OPN-04). Pilot còn ghi "Đề bài LineVue yêu cầu mỗi lớp có độ khó khác nhau / không có ngưỡng chung" — **slide không có câu này** | Không | — |
| B | Pilot | Cảnh báo 3 mức: < 5 đỏ, 5–10 vàng, > 10 OK | Mức "≥ 5 đơn vị" là **quyết định Andy #70**; mức 10 là **tự đặt**. Số đơn vị luôn được báo (`n_units`) — người đọc tự thấy | Không (giữ luật Andy) | — |
| C | Pilot | "Data maturity score = đơn vị / box / độ đa dạng góc nhìn" | Chỉ số gộp không định nghĩa được ("đa dạng góc nhìn" đo thế nào?). Các thành phần đo được **đã báo riêng**: số đơn vị, số box, số khung | Không (đã có thành phần) | — |
| D | Pilot | "Stability = độ lệch chuẩn F1 qua bootstrap" | **Đã có dạng tương đương**: KTC 95% bootstrap theo đơn vị (độ rộng KTC phản ánh dao động) | Không (đã có) | — |
| E | Pilot | ΔMask IoU = mask IoU(SAM 3) − box IoU(VLM); ΔF1 = F1 mask − F1 box → biết SAM 3 giúp hay hại | **Câu hỏi đúng, công thức sai**: trừ mask IoU cho box IoU là so 2 thước khác nhau. Cách đúng: so **box suy từ mask SAM 3** với **box VLM gốc** trên **cùng box gold, cùng IoU** (+ mask SAM 3 so mask gold riêng) | **Nhận (viết lại công thức)** | FID-005 v0.3 §3 |
| F | Pilot | Đánh giá prompt: báo nhầm, bỏ sót, nháp sai lớp | Báo nhầm / bỏ sót mức ảnh **đã có** (`image.fpr_clean`, `image.tpr`, FID-001). **"Nháp sai lớp" là mới và đúng**: nháp của prompt lớp A trùng gold lớp B → prompt khó phân biệt (Hydro: deposit ↔ welded hay nhầm, CLM-270 Auto_Label) | **Nhận (phần sai lớp)** | FID-005 v0.3 §3 |
| G | Pilot | Luật giữ model Stage 2: F1 tăng ≥ 0,05 **và** KTC không giao nhau | **Không nhận**: ngưỡng 0,05 tự đặt; "KTC không giao nhau" là luật quá chặt (sai thống kê — nên xét KTC của **hiệu ghép cặp**, đã có ở FID-005); luật "tốt hơn" thuộc **FID-007**, Andy duyệt | Không | — |

## 3. Kết luận + việc
- Pilot: 7 đề xuất → **nhận 2** (E viết lại công thức; F phần "nháp sai lớp"), **2 đã có** (D; phần báo nhầm / bỏ sót của F), **4 không nhận** (A, B, C, G).
- **Mẫu lặp lại**: lần thứ hai Pilot tự giả định LineVue là **đường dây điện** (LVL-CONS-005) và tự đặt ngưỡng số. Lời khuyên: khi hỏi Pilot, dán kèm câu "LineVue là dữ liệu gì chưa biết (OPN-01); không đặt ngưỡng (OPN-04)".
- FID-005 → **v0.3**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Mọi ngưỡng số** cho good enough / cảnh báo / giữ model: Andy chốt không đặt trước; chỉ luật ≥ 5 đơn vị (Andy #70).
- **Mọi ví dụ lớp kiểu đường dây** (insulator, vegetation, spacer, clamp, hairline crack): không có trong đề bài (OPN-01).
- **Chỉ số gộp mơ hồ** (maturity score): báo từng thành phần đo được thay vì một con số khó giải thích.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "đọc fid 205" (= FID-005, Pilot.md 15:00) (#82, quyết định 17) |
