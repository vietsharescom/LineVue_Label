# LVL-CONS-016 — Cross-check LVL-FID-009 v0.4 (Grok)
ID: LVL-CONS-016 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-009 v0.4 · PA-013 (Q1–Q3) · FID-002 v1.0 · FID-003 v1.0 / v1.2 · FID-005 v1.0 · quyết định 17, 19, 21, 26 · SRS-CS-012
Nguồn được hỏi: Grok (Andy hỏi ngoài, 2026-10-11, phiên sau SES-04) — nguyên văn ở `LVL-CONS-016/grok_fid009.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi Grok câu hỏi "chia dataset cho khách hàng mới khi chưa có dữ liệu gì" kèm trạng thái phiên (câu hỏi không do Claude soạn — ngoại lệ C2). Theo nội dung trả lời, Grok **không thấy toàn văn FID-009 v0.4** (đề xuất của Grok là phép chia **một bước**, không nhắc bước A / B, miền, vùng đệm).

**Câu hỏi:**
- Q1 Chia dataset cho khách mới chưa có dữ liệu thế nào? Khuyến nghị PA-013 Q1–Q3?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 = tệp đọc trong phiên này) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1.1 | Grok | Mỗi dự án cô lập; không chia theo ảnh lẻ; đơn vị độc lập do khách khai, lùi mức chặt nhất | Khớp SRS-CS-012, FID-002 `independence_unit`, FID-009 §3.1, quyết định 19 | Đã có | — |
| 1.2 | Grok | Gold không train, không dùng chọn prompt / ngưỡng | Khớp FID-003 §1, FID-005 §3.1 (chọn trên **dev**). **Phát hiện phụ:** FID-009 §2.1 dòng RPT-022 §6 ghi "ngưỡng chọn **chỉ trên validation**" — đúng ở Auto_Label (val ≠ gold) nhưng ở LVL **VAL = GOLD** → câu này mâu thuẫn FID-005 nếu đọc thẳng | Đã có + sửa câu FID-009 | FID-009 §2.1 (chờ Andy cho sửa) |
| 1.3 | Grok | Tỉ lệ + cách chia khai trong `project.yaml`, không hard-code theo Hydro | Ý đúng; FID-009 Q1 đã ghi "mặc định V3, khai lại trước lô đầu" nhưng **chưa có khối YAML cụ thể** trong FID-002 / FID-009 | Nhận | FID-009 §3.1: khối `split:` (CT-014) |
| 1.4 | Grok | Dữ liệu mô phỏng không dùng ra quyết định cho khách thật; tách `source: simulation / customer` | Đã có: FID-003 §3.4 `source: expert_labels_simulation`, gold Hydro không dùng cho quyết định LineVue (FID-003 v0.3) | Đã có | — |
| 2.1 | Grok | YAML `ratios: gold 0.15 / train 0.70 / holdout 0.15` | Cùng con số FID-009 Q1, nhưng Grok chia **một lần**; FID-009 tách bể 70 / 30 lúc nhận rồi ½ / ½ khi có lớp → kết quả **70 / 15 / 15 theo đơn vị của từng lớp**. Khối YAML nên phản ánh 2 bước (`pool_ratio`, `val_test_ratio`) | Nhận một phần | CT-014 |
| 2.2 | Grok | **Lúc dữ liệu về: với từng lớp, lấy đơn vị chứa lớp đó, chia theo tỉ lệ** | **Sai với khách mới**: lúc nhận ảnh **chưa có nhãn → chưa biết lớp** (SRS §1, slide 1 "classes join the loop at different times"). Đây đúng là lý do FID-009 chia 2 bước (§3) | Không nhận | — |
| 2.3 | Grok | `min_units_per_class_gold: 5` | Khớp luật tạm Andy #70 (FID-003 §3.2) | Đã có | — |
| 2.4 | Grok | `recommended_units_per_class_gold: 15` | Số tự đặt, không có nguồn; **Andy đã không nhận** ngưỡng 15–20 ở FID-003 v0.3 (#90, LVL-CONS-011) | Không nhận | — |
| 2.5 | Grok | `seed: 42` | Bước A FID-009 gán **tất định bằng hash** `sha256(salt + project_id + unit_key)` — ổn định khi lô mới đến (T2); seed ngẫu nhiên không bảo đảm điều này. Seed chỉ cần cho phân tầng bước B / Hydro (FID-009 T7) | Không nhận (cho bước A) | — |
| 2.6 | Grok | `balance: class_aware` "cố gắng cân lớp" | FID-009 bước B đã có thuật toán cụ thể (phân tầng đa mục tiêu, lớp hiếm trước, TEST ≥ 1, không tách nhóm) — chặt hơn "cố gắng" | Đã có | — |
| 2.7 | Grok | Gold đóng băng bằng hash; sửa → phiên bản mới, điểm cũ gắn phiên bản cũ | Đã có FID-003 §3.3, FID-005 T3 | Đã có | — |
| 2.8 | Grok | Lớp < 5 đơn vị → chỉ mô tả | Đã có FID-005, FID-009 `REPORTABLE_LOW_N` | Đã có | — |
| 2.9 | Grok | "Không bao giờ lấy ảnh từ train đưa vào gold sau đóng băng" | Không mâu thuẫn: FID-009 §3.2 cho chuyển `train → hold` **chỉ trước lượt train đầu**, và là đưa vào bể ĐÁNH GIÁ, không sửa gold đã đóng băng | Đã có | — |
| 3.Q1 | Grok | 70 / 15 / 15 chấp nhận; cho khai trong YAML; gợi ý cả **80 / 10 / 10** | Khai trong YAML: nhận (1.3). 80 / 10 / 10: không nguồn, làm VAL / TEST lớp hiếm còn mỏng hơn (FID-009 §2.1 RPT-022 §9) | Nhận một phần | — |
| 3.Q2 | Grok | Nên tạo split Hydro mới cân lớp | Khớp đề xuất FID-009 Q2 (v0.3-LVL) | Đồng ý | — |
| 3.Q3 | Grok | "Phiên bản chia cũ (G-cân) còn hạn chế"; bỏ G-cân, giữ G-579 làm tham chiếu hiệu chuẩn | **Nhầm tên**: G-cân không phải phép chia cũ — G-cân là gold cân bằng lấy từ val + test v0.2 (quyết định 15), bỏ vì trái luật 3 tập (FID-009 §3.5). Phần kết luận (bỏ G-cân, v0.2 / G-579 chỉ hiệu chuẩn) **khớp** FID-009 §3.5 | Đồng ý kết luận | — |
| 4 | Grok | "Chia theo ảnh lẻ → rò … đúng case Hydro từng bị" | Không chính xác: phép chia v0.2 Hydro chia **theo lỗi vật lý** (rò 0 %), vấn đề của nó là **lệch lớp**; rò 100 % là phép thử chia ảnh ngẫu nhiên trong CAL-RPT-022 §8.3 (V1 qua FID-009 §2.1) | Không nhận (câu chữ) | — |
| 5 | Grok | Thứ tự: duyệt PA-013 → CT-014 → commit trước khi chạy EXP-001 | Khớp WORKING_ON + CA-007 | Đã có | — |
| — | Grok (thiếu) | Không đề cập: đánh giá **theo miền** (quyết định 26), vùng đệm thời gian / độ giống, kiểm rò bằng code trước mỗi lần chấm / train, ổn định khi lô mới đến | FID-009 đã có các phần này (§3.1–§3.3, T1–T6) — Grok không thấy toàn văn | — | — |

## 3. Kết luận + việc
- Grok: 18 ý → **đã có 9**, **nhận 1** (khối YAML khai tỉ lệ), **nhận một phần 2**, **đồng ý 2** (Q2, Q3 kết luận), **không nhận 4** (chia một bước theo lớp lúc nhận, 15 đơn vị, seed 42 cho bước A, câu "Hydro rò theo ảnh lẻ").
- Grok **không** phát hiện lỗi thiết kế nào trong FID-009; điểm yếu chính của đề xuất Grok (chia theo lớp lúc chưa có nhãn) chính là vấn đề FID-009 đã giải.
- **Claude tự phát hiện khi đối chiếu (1.2):** FID-009 §2.1 câu "ngưỡng chọn chỉ trên validation" cần sửa thành "ngưỡng chọn trên **dev (trong TRAIN)**; VAL = GOLD chỉ chấm (FID-005 §3.1); TEST đọc một lần".
- Việc đề xuất (chờ Andy): FID-009 → v0.5 = (a) sửa câu §2.1; (b) thêm khối `split:` trong `project.yaml` (2 bước, khai được, mặc định 70 / 30 + ½ / ½, `buffer_frames`, `domain_key`, `holdout_domain`). Không đổi Q1–Q3 của PA-013.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Chia theo lớp ngay lúc nhận ảnh:** khách mới 0 nhãn → chưa biết lớp; phải chia 2 bước (FID-009 §3).
- **15 đơn vị / lớp khuyến nghị:** số tự đặt, Andy đã không nhận (#90).
- **`seed` ngẫu nhiên cho bước A:** hash đơn vị mới bảo đảm lô sau không làm đổi tập (T2).
- **80 / 10 / 10:** không nguồn; làm lớp hiếm mỏng hơn ở VAL / TEST.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy #147 "đánh giá ý kiến này báo cáo GROK.md" (quyết định 17) |
