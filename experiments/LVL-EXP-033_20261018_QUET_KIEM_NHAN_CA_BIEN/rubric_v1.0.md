# Rubric kiểm nhãn LineVue — Good / Anomaly / Uncertain (nháp cho người xem)
ID: LVL-EXP-033-RUBRIC | Version: v1.0 (nháp r2) | Status: DRAFT — **r2 dùng cho đợt 0, provisional** (Andy #938, QĐ 56; taxonomy tạm — không phải tiêu chuẩn khách; khoá v1.1 sau đợt 0) | Date: 2026-10-18
Truy vết: [LVL-FID-014](../../docs/features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v1.0 §2.4 (rubric v1.0 nháp → đợt 0 → khoá v1.1), §4 · QĐ 46 câu 6 (Claude soạn nháp, Andy chốt) · SRS §5b D-09 (chỉ dây cáp) · nguồn nhận xét của Andy: [f670](../../docs/records/source/20261017_andy_danh_gia_f670.md) (#539, #540, #597, #603–#605), [nhóm lẫn nhãn](../../docs/records/source/20261018_andy_nhom_lan_nhan.md) (#834), [vùng kiểm tra](../../docs/records/source/20261017_andy_vung_kiem_tra.md) (#536), [không chuyên gia](../../docs/records/source/20261017_andy_khong_chuyen_gia.md) (#579) · README [EXP-033](README.md) v0.2

> **Giới hạn phải đọc trước:** khách LineVue **chỉ đưa 2 thư mục `good/` + `anomaly/`**, **không có văn bản định nghĩa lỗi** (V0: không tệp nào trong `docs/records/source/` là mô tả lỗi của khách — câu *"dây cáp bị dơ bẩn, bám plastic hay sơn gỉ sét"* ở #512 là **ví dụ prompt Andy đặt**, không phải lời khách). Andy **không phải chuyên gia** và James không verify (#579). Rubric này = **cách hiểu của Andy / Claude rút từ ảnh đã xem**, mọi quyết định ghi "rubric v1.x, 1 người duyệt"; chỗ ❓ là **câu hỏi gửi James / khách** (email PA-023). Không dùng rubric này để khẳng định "đúng tiêu chuẩn khách".

> **Tên gọi:** đây là **rubric vận hành tạm của dự án**, không phải tiêu chuẩn nghiệm thu của khách. Mỗi quy tắc ghi **nguồn**: `[A]` = giả định của Andy / Claude từ ảnh đã xem · `[K]` = câu trả lời của khách / James (chưa có).

## 1. Phạm vi nhìn
- **Chỉ xét dây cáp** (D-09, Andy #536). **Bỏ qua** kẹp, thanh đỡ, bánh xe, ống thép (vd f81744 là ống thép — #605), nền đất / cây / xe. Vết ngoài cáp **không** làm ảnh thành Anomaly.
- Xem **dải cáp phóng to** + ảnh gốc. Ảnh quá mờ / tối / che khuất dải cáp → **Uncertain** (lý do "mờ").

## 2. Ba quyết định
| Chọn | Khi nào | Ví dụ đã có (ảnh `train_fit` / `train_dev`, đều **ngoài** quần thể Gold) |
|---|---|---|
| **Anomaly** (lỗi) `[A]` | thấy trên dây cáp **ít nhất một dấu hiệu quan sát được** (thay cho tính từ "rõ / lạ"): (1) **sợi đứt** — đầu sợi rời, khoảng trống trên đường xoắn · (2) **sợi tưa / bung** — sợi nhô khỏi mặt cáp · (3) **sợi lệch / hở khe** — khe giữa 2 sợi rộng hơn các khe bên cạnh · (4) **vệt sẫm hoặc sáng dọc sợi** khác màu phần cáp hai bên, **vẫn thấy khi đổi đoạn so sánh** (không phải bóng / chói) · (5) **vật lạ bám** — khối có viền, che mặt sợi · (6) **biến dạng** — cáp bẹp, gập, xoắn ngược | `inspection_04` f4396, `inspection_09` f5317 / f5326 — Andy #540 "phân biệt rõ anomaly"; `inspection_09` f5329 (sợi tối gần đỉnh) — Andy khoanh #834; ảnh mờ `inspection_22` có vòng đỏ — Andy #603 "vòng đỏ là lỗi" |
| **Good** (đạt) `[A]` | **không** có dấu hiệu (1)–(6): sợi xoắn liên tục, khe đều, độ sáng đều theo chiều dài; khác biệt chỉ do ánh sáng / bóng / mờ chuyển động (thay đổi khi so đoạn khác cùng ảnh) | các ảnh good cùng bố cục trong nhóm `inspection_09:a000` (DS-002 v0.6 — cáp đều, không vết) |
| **Uncertain** | không quyết được **theo rubric này** — bắt buộc chọn **lý do** (§4) | — |
- Ảnh Anomaly (giữ hoặc chuyển sang Anomaly) → **khoanh vết** (polygon) — FID-014 §4.
- **Chuyển Anomaly → Good bắt buộc ghi lý do** (FID-014 §4, V6).
- **Bổ sung r2a (Andy #944 — ví dụ "đỏ = dirty 3 vùng, xanh = xước nhẹ 2 vùng"; schema nhãn CVAT v2):** **mỗi vùng vết = 1 polygon `vet`**, kể cả vết vùng biên của ảnh Uncertain U2 (không chỉ ảnh Anomaly); mỗi polygon chọn **`loai_vet`**: 6 dấu hiệu §2 (`1_soi_dut` … `6_bien_dang`) hoặc vùng biên §3 (`ban_nhe_dirt-light`, `xuoc_nhe_scratch-light`, `o_mau_discolor`) hoặc `khac` + `mo_ta`. Ảnh vẫn **1 tag** quyết định cả ảnh — quy tắc Good / Anomaly / Uncertain **không đổi**. `loai_vet` là **hiện tượng quan sát** (FID-016 trạng thái `candidate`), **không** phải tên lớp chính thức của khách.

## 3. Vùng biên — chưa có tiêu chuẩn khách (❓ hỏi James / khách)
**Nguyên tắc (QĐ 49 a, FID-014 v1.1 R5):** người duyệt không chuyên **không tự đặt tiêu chuẩn khách** → loại vết chưa có tiêu chuẩn → **Uncertain U2 + thẻ loại vết + 1 câu mô tả** (không ép thành Good / Anomaly; không lớp mới). Khách trả lời → đổi cách xử lý `[K]`, gán lại các ảnh U2 cùng thẻ.

| Trường hợp | Thẻ loại vết | Đã thấy ở | Cách xử lý tạm `[A]` | ❓ Câu (§3a) |
|---|---|---|---|---|
| **Sước rất nhẹ**, không làm hỏng sợi | `scratch-light` | `inspection_05` f670 (nhãn khách **anomaly**) — Andy #539 "sước nhẹ rất nhẹ không ảnh hưởng chất lượng"; `inspection_04` f16229 (anomaly) — Andy #834 "xước rất nhẹ" | **Uncertain U2** + `visually-hard` | Q1 |
| **Bẩn / vết nhẹ** trên ảnh good | `dirt-light` | `inspection_15` f7589, `inspection_04` f8796 (nhãn **good**) — Andy #597 "slight scratch hay dirty nhẹ" | **Uncertain U2** + `visually-hard` | Q2 |
| **Ố / đổi màu kim loại** | `discolor` | nhiều ảnh good `inspection_14` (đề thi — **không xem**; ghi nhận từ #604) | gặp ở `train_fit` / `train_dev` → **Uncertain U2** | Q3 |
| **Ảnh good có vết như lỗi** | — | `inspection_09` f71978 (nhãn **good**) — Andy #834 "good cũng có vết defect" | có dấu hiệu (1)–(6) §2 → **Move → Anomaly** (khoanh vết); chỉ mức sước / bẩn nhẹ → Uncertain U2 + thẻ | — (đúng loại lẫn nhãn FID-014 cần tìm) |
| Lỗi chỉ thấy ở **một đoạn** khung (nửa khung không thấy) | `partial` | ghi nhận lượt 22 (PROJECT_STATUS) | xét **cả ảnh**: có dấu hiệu ở bất kỳ đoạn cáp nào → Anomaly | Q4 |

### 3a. Câu hỏi gửi khách / James (câu đóng — theo GPT CONS-032 T9; kèm 2–3 ảnh **cùng mức phóng** mỗi câu, ảnh từ nhóm đã lộ, không từ Gold)
**Q1 — Sước nhẹ.** Bề mặt cáp có vết sước nhẹ nhưng **chưa thấy sợi đứt, tưa hoặc biến dạng**. Phân loại đúng theo tiêu chuẩn của quý công ty: ☐ Good · ☐ Anomaly · ☐ Phụ thuộc mức độ — xin chọn mức tối thiểu được xem là lỗi · ☐ Chưa đủ thông tin. *(Kèm: 1 ảnh sước nhẹ + 1 ảnh sước rõ hơn.)*
**Q2 — Bẩn / vết bám.** Có vết bẩn hoặc vết bám trên bề mặt nhưng **chưa thấy hư hại cấu trúc cáp**: ☐ Good · ☐ Anomaly · ☐ Chỉ Anomaly khi vượt mức độ / diện tích xác định — yếu tố quyết định: ☐ diện tích ☐ độ tương phản ☐ vị trí ☐ ảnh hưởng chất lượng · ☐ Chưa đủ thông tin.
**Q3 — Ố / đổi màu kim loại.** Cáp có vùng đổi màu hoặc oxy hoá nhưng **hình dạng sợi vẫn liên tục**: ☐ Good · ☐ Anomaly · ☐ Chỉ Anomaly khi có dấu hiệu / mức độ cụ thể · ☐ Chưa đủ thông tin. *(Nếu có: xin đánh dấu 1 ảnh chấp nhận được + 1 ảnh không chấp nhận được.)*
**Q4 — Lỗi một phần khung.** Một đoạn cáp trong ảnh có lỗi, phần còn lại bình thường → nhãn cấp ảnh: ☐ Anomaly nếu bất kỳ đoạn nào có lỗi · ☐ Anomaly chỉ khi lỗi vượt ngưỡng kích thước / mức độ · ☐ Gắn nhãn theo từng đoạn cáp · ☐ Quy tắc khác: ……
**Q5 — Mục đích nhãn.** Quy tắc Good / Anomaly dùng để: ☐ đánh giá chất lượng sản phẩm · ☐ quyết định bảo trì · ☐ chỉ sàng lọc ảnh cần người xem · ☐ khác: ……
**Q6 — Tài liệu / người phân xử.** Quý công ty có ☐ tài liệu tiêu chuẩn kiểm tra ngoại quan · ☐ bộ ảnh mẫu chuẩn (đạt / không đạt) · ☐ người có thẩm quyền phân xử ca biên? Nếu có, xin gửi / cho liên hệ.

## 4. Lý do Uncertain (chọn đúng 1 mã)
**U1** `mờ` (không nhìn rõ dải cáp) · **U2** `chưa rõ tiêu chuẩn` (vùng biên §3 — kèm thẻ loại vết) · **U3** `quá nhỏ` (nghi có vết nhưng dưới mức nhìn chắc) · **U4** `bất đồng` (dùng khi phân xử / xem lại không khớp) · **U5** `khác` (bắt buộc 1 câu mô tả). Uncertain **giữ nhãn gốc**. Tỉ lệ Uncertain báo **tách theo mã**; > 25 % một đợt = **cờ xem lại rubric**, không phải mục tiêu ép xuống — vượt do U2 → gửi câu hỏi khách.

## 5. Thẻ phụ (FID-014 §4)
`visually-hard` — lỗi tinh vi thật hoặc biến thể hợp lệ của good (= "ca biên") · `label-ambiguous` — không quyết được theo rubric. (`model-hard` do máy ghi, người không chọn.) Ghi **một câu mô tả khác biệt** (vd "vệt sáng mảnh giữa cáp dài ~1/5 khung").

## 6. Cách xem (nhắc lại FID-014 §4 — không đổi ở đây)
Không xem điểm / cờ / tầng / nháp model. Mẫu ngẫu nhiên + Gold: **không thấy nhãn gốc** (ảnh mang **mã trung tính**, không thấy tên tệp gốc). Đợt 0: một nửa ảnh hiện nhãn gốc, một nửa ẩn (đo cách hiển thị). Phiên ≤ 50 ảnh, nghỉ giữa phiên. Ghi phiên bản rubric (`v1.0`) vào mỗi quyết định. Ảnh Anomaly (kể cả Gold) → khoanh polygon từng vết.

## 7. Sau đợt 0
Andy xem các ca Uncertain + ca khó ở đợt 0 → sửa §2 / §3 (thêm ví dụ, đổi cách xử lý tạm) → **khoá v1.1** trước đợt 1 và trước khi gán Gold (FID-014 §2.4). Câu ❓ đã có trả lời của James / khách → đổi cách xử lý theo trả lời, ghi nguồn.

## 8. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 r2 | 2026-10-18 | Sửa trước đợt 0 theo CONS-032 v0.4 §2e + QĐ 49 (Andy #890): định nghĩa Anomaly / Good bằng 6 dấu hiệu quan sát được (thay "rõ / lạ") · nguồn quy tắc `[A]` / `[K]` · vùng biên = Uncertain U2 + thẻ loại vết (`scratch-light`, `dirt-light`, `discolor`, `partial`) · §3a 6 câu hỏi khách dạng câu đóng (GPT T9) · mã U1–U5, trần 25 % = cờ · mã ảnh trung tính, polygon cả Gold. Chưa dùng cho ảnh nào → giữ số phiên bản v1.0 |
| v1.0 | 2026-10-18 | Nháp đầu — Claude soạn (Andy #873 "đồng ý viết cả 2 README EXP-033 EXP-034", QĐ 46 câu 6) từ nhận xét Andy #536 / #539 / #540 / #597 / #603–#605 / #834; ghi rõ không có định nghĩa lỗi của khách; 4 câu ❓ cho James / khách |
