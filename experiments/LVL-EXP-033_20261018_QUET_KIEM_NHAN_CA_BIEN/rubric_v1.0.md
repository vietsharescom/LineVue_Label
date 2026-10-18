# Rubric kiểm nhãn LineVue — Good / Anomaly / Uncertain (nháp cho người xem)
ID: LVL-EXP-033-RUBRIC | Version: v1.0 | Status: DRAFT (nháp Claude — Andy sửa) | Date: 2026-10-18
Truy vết: [LVL-FID-014](../../docs/features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v1.0 §2.4 (rubric v1.0 nháp → đợt 0 → khoá v1.1), §4 · QĐ 46 câu 6 (Claude soạn nháp, Andy chốt) · SRS §5b D-09 (chỉ dây cáp) · nguồn nhận xét của Andy: [f670](../../docs/records/source/20261017_andy_danh_gia_f670.md) (#539, #540, #597, #603–#605), [nhóm lẫn nhãn](../../docs/records/source/20261018_andy_nhom_lan_nhan.md) (#834), [vùng kiểm tra](../../docs/records/source/20261017_andy_vung_kiem_tra.md) (#536), [không chuyên gia](../../docs/records/source/20261017_andy_khong_chuyen_gia.md) (#579) · README [EXP-033](README.md) v0.2

> **Giới hạn phải đọc trước:** khách LineVue **chỉ đưa 2 thư mục `good/` + `anomaly/`**, **không có văn bản định nghĩa lỗi** (V0: không tệp nào trong `docs/records/source/` là mô tả lỗi của khách — câu *"dây cáp bị dơ bẩn, bám plastic hay sơn gỉ sét"* ở #512 là **ví dụ prompt Andy đặt**, không phải lời khách). Andy **không phải chuyên gia** và James không verify (#579). Rubric này = **cách hiểu của Andy / Claude rút từ ảnh đã xem**, mọi quyết định ghi "rubric v1.x, 1 người duyệt"; chỗ ❓ là **câu hỏi gửi James / khách** (email PA-023). Không dùng rubric này để khẳng định "đúng tiêu chuẩn khách".

## 1. Phạm vi nhìn
- **Chỉ xét dây cáp** (D-09, Andy #536). **Bỏ qua** kẹp, thanh đỡ, bánh xe, ống thép (vd f81744 là ống thép — #605), nền đất / cây / xe. Vết ngoài cáp **không** làm ảnh thành Anomaly.
- Xem **dải cáp phóng to** + ảnh gốc. Ảnh quá mờ / tối / che khuất dải cáp → **Uncertain** (lý do "mờ").

## 2. Ba quyết định
| Chọn | Khi nào | Ví dụ đã có (ảnh `train_fit` / `train_dev`, đều **ngoài** quần thể Gold) |
|---|---|---|
| **Anomaly** (lỗi) | thấy **vết rõ trên dây cáp** khác hẳn phần cáp xung quanh: sợi cáp **đứt / tưa / lệch / hở khe**, **vệt sẫm hoặc sáng bất thường dọc sợi**, **vật lạ bám** trên cáp, **biến dạng** (bẹp, xoắn lạ) | `inspection_04` f4396, `inspection_09` f5317 / f5326 — Andy #540 "phân biệt rõ anomaly"; `inspection_09` f5329 (sợi tối gần đỉnh) — Andy khoanh #834; ảnh mờ `inspection_22` có vòng đỏ — Andy #603 "vòng đỏ là lỗi" |
| **Good** (đạt) | dây cáp **đều**: sợi xoắn liên tục, độ sáng đều theo chiều dài; khác biệt chỉ do ánh sáng / bóng / mờ chuyển động | các ảnh good cùng bố cục trong nhóm `inspection_09:a000` (DS-002 v0.6 — cáp đều, không vết) |
| **Uncertain** | không quyết được **theo rubric này** — bắt buộc chọn **lý do** (§4) | — |
- Ảnh Anomaly (giữ hoặc chuyển sang Anomaly) → **khoanh vết** (polygon) — FID-014 §4.
- **Chuyển Anomaly → Good bắt buộc ghi lý do** (FID-014 §4, V6).

## 3. Vùng biên — chưa có tiêu chuẩn khách (❓ hỏi James / khách)
| Trường hợp | Đã thấy ở | Cách xử lý tạm ở v1.0 | ❓ Câu hỏi |
|---|---|---|---|
| **Sước rất nhẹ**, không làm hỏng sợi | `inspection_05` f670 (nhãn khách **anomaly**) — Andy #539 "sước nhẹ rất nhẹ không ảnh hưởng chất lượng"; `inspection_04` f16229 (anomaly) — Andy #834 "xước rất nhẹ" | **Uncertain**, lý do "chưa rõ tiêu chuẩn"; thẻ `visually-hard` | Sước nhẹ không ảnh hưởng chất lượng có tính là lỗi (anomaly) không? |
| **Bẩn / vết nhẹ** trên ảnh good | `inspection_15` f7589, `inspection_04` f8796 (nhãn **good**) — Andy #597 "slight scratch hay dirty nhẹ" | **Uncertain**, "chưa rõ tiêu chuẩn"; `visually-hard` | Bẩn nhẹ / vết nhẹ trên cáp: good hay anomaly? |
| **Ố / đổi màu kim loại** | nhiều ảnh good `inspection_14` (đề thi — **không xem**; ghi nhận từ #604) | gặp ở `train_fit` / `train_dev` → **Uncertain**, "chưa rõ tiêu chuẩn" | Ố màu / oxy hoá bề mặt có phải lỗi? |
| **Ảnh good có vết rõ như lỗi** | `inspection_09` f71978 (nhãn **good**) — Andy #834 "good cũng có vết defect" | nếu vết rõ theo §2 → **Move → Anomaly** (khoanh vết); nếu mức như sước nhẹ → Uncertain | — (đây là đúng loại lẫn nhãn FID-014 cần tìm) |
| Lỗi chỉ thấy ở **một đoạn** khung (nửa khung không thấy) | ghi nhận lượt 22 (PROJECT_STATUS) | xét **cả ảnh**: có vết ở bất kỳ đoạn cáp nào trong ảnh → Anomaly | Nhãn anomaly gắn theo khung hay theo đoạn? |

## 4. Lý do Uncertain (chọn đúng 1)
`mờ` (không nhìn rõ dải cáp) · `chưa rõ tiêu chuẩn` (vùng biên §3) · `quá nhỏ` (nghi có vết nhưng dưới mức nhìn chắc) · `bất đồng` (dùng khi phân xử / xem lại không khớp). Uncertain **giữ nhãn gốc**.

## 5. Thẻ phụ (FID-014 §4)
`visually-hard` — lỗi tinh vi thật hoặc biến thể hợp lệ của good (= "ca biên") · `label-ambiguous` — không quyết được theo rubric. (`model-hard` do máy ghi, người không chọn.) Ghi **một câu mô tả khác biệt** (vd "vệt sáng mảnh giữa cáp dài ~1/5 khung").

## 6. Cách xem (nhắc lại FID-014 §4 — không đổi ở đây)
Không xem điểm / cờ / tầng / nháp model. Mẫu ngẫu nhiên + Gold: **không thấy nhãn gốc**. Đợt 0: một nửa ảnh hiện nhãn gốc, một nửa ẩn (đo cách hiển thị). Ghi phiên bản rubric (`v1.0`) vào mỗi quyết định.

## 7. Sau đợt 0
Andy xem các ca Uncertain + ca khó ở đợt 0 → sửa §2 / §3 (thêm ví dụ, đổi cách xử lý tạm) → **khoá v1.1** trước đợt 1 và trước khi gán Gold (FID-014 §2.4). Câu ❓ đã có trả lời của James / khách → đổi cách xử lý theo trả lời, ghi nguồn.

## 8. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-18 | Nháp đầu — Claude soạn (Andy #873 "đồng ý viết cả 2 README EXP-033 EXP-034", QĐ 46 câu 6) từ nhận xét Andy #536 / #539 / #540 / #597 / #603–#605 / #834; ghi rõ không có định nghĩa lỗi của khách; 4 câu ❓ cho James / khách |
