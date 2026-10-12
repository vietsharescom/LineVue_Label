# LVL-CONS-019 — Đánh giá cuối LVL-FID-009 v0.5 (GPT)
ID: LVL-CONS-019 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-009 v0.5 · PA-013 · LVL-CONS-018 (lượt trước) · quyết định 21, 26 · S6 / S7 / S8 (Andy #156–158)
Nguồn được hỏi: GPT (Andy gửi v0.5, 2026-10-11) — nguyên văn ở `LVL-CONS-019/gpt.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi toàn văn FID-009 v0.5 cho GPT, xin đánh giá cuối trước khi duyệt (câu hỏi không do Claude soạn — ngoại lệ C2). GPT xác nhận đã đọc toàn văn v0.5, chưa kiểm các tài liệu CAL / FID / SRS được dẫn.

**Câu hỏi:**
- Q1 v0.5 đã duyệt được chưa; còn lỗi gì?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 = đọc FID-009 v0.5 trong phiên) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| P0-1 | GPT | Hash từng `unit_key` không xử lý được **liên thông phát hiện muộn** (U-A ở TRAIN, U-B ở ĐÁNH GIÁ, lô sau có ảnh chứa cả hai) | **Đúng.** §3.1 chỉ có "nhóm liên thông đi cùng" + hash theo `unit_key`; không có luật khi quan hệ mới nối hai bể đã khoá | Nhận (cách xử lý: Claude đề xuất khác — mục 3) | FID-009 §3.1, test mới |
| P0-2 | GPT | Thứ tự giữ miền TEST và chia 70 / 30 chưa rõ; `pool_ratio` áp sau khi tách miền | **Đúng một phần.** §3.2b có "miền giữ lại tách ở bước A trước", nhưng chưa nói hash chỉ chạy trên các miền còn lại và tỉ lệ cuối không cam kết cho toàn dự án | Nhận | FID-009 §3.1, §3.2b |
| P0-3 | GPT | `class_ids_seen` nằm trong manifest **chỉ nối thêm** nhưng thay đổi theo thời gian → tách sự kiện `split_assignment` / `label_observed` / `split_transition` | **Đúng** (V0 dòng §3.3) | Nhận | FID-009 §3.3 |
| P0-4 | GPT | T7 đòi bent strand ≥ 2 / 2 nhưng §3.2 nói tỉ lệ chỉ là mục tiêu → test có thể ép phá nhóm | **Đúng.** Sửa: T7 = khả thi thì 2 / 2; không khả thi → `SPLIT_INFEASIBLE` + nguyên nhân, không phá nhóm, không đổi seed theo kết quả | Nhận | FID-009 T7 |
| P1-1 | GPT | S6 "miền nhiều thứ hai" chỉ là quy tắc vận hành; cờ `class_not_present_in_test_domain`; giữ riêng từng chiều miền (camera / thiết bị / tuyến…) | S6 Andy đã chốt, giữ nguyên. Nhận cờ + `domain_fields` nhiều chiều, `domain_key` chỉ chiều đang kiểm định | Nhận một phần | FID-009 §3.0, §3.2b |
| P1-2 | GPT | S7 chưa nói gold lấy bao nhiêu đơn vị khi lớp < 5 | **Đúng** — FID-003 §3.2 chỉ có "≥ 5, rải đều, seed". Đề xuất Claude: không thêm số mới, dùng **chính luật bước B** (½ / ½, làm tròn về gold, TEST ≥ 1 khi ≥ 2 đơn vị) | Nhận (cách Claude — mục 3) | FID-009 §3.2 — Andy xác nhận |
| P1-3 | GPT | Tách `gold_evaluation_status` / `test_evaluation_status` / `train_group_cv_status`; k-fold trên TRAIN không thay kiểm định độc lập | Đúng, rẻ | Nhận | FID-009 §3.4 |
| P1-4 | GPT | Vùng đệm thời gian chỉ nói TRAIN–hold; phải áp mọi ranh giới tập; ảnh bị loại có trạng thái + lý do + ảnh tham chiếu | **Đúng** (V0 §3.1 dòng vùng đệm) | Nhận | FID-009 §3.1 |
| P1-5 | GPT | Sự kiện TEST thêm `test_annotation_snapshot_id`, `test_manifest_hash`, `model_release_id`, `metric_config_hash`; khác snapshot nhãn thì không so trực tiếp | Đúng — lớp mới gán dần trên ảnh TEST làm đổi phạm vi chấm | Nhận | FID-009 §3.3 |
| M-3.1 | GPT | Ghi chú bắt buộc: gold dùng lặp để chọn model → không phải ước lượng độc lập | Khớp S13 (FID-005, chờ Andy) | Nhận | FID-009 §1 + FID-005 |
| M-3.2 | GPT | Hydro v0.3-LVL là tái phân tích dữ liệu đã tiếp xúc | Đã có (§3.5 "holdout đã khoá"); thêm câu cho báo cáo EXP-001 | Đã có | EXP-001 |
| Nhỏ | GPT | salt / seed tạo 1 lần mỗi phiên bản split; chuẩn hoá trước khi hash cấu hình; ảnh trùng phát hiện muộn → dừng + sự kiện; báo cáo ghi snapshot nhãn; sắp lại số test (T7b); nơi lưu `split_report.json` | Đúng, rẻ | Nhận | FID-009 §3.1, §3.3, §3.4, §4, §5 |

## 3. Kết luận + việc
- GPT: 12 ý → **nhận 10**, **nhận một phần 1**, **đã có 1**; 4 P0 đều đúng (V0 đọc v0.5). 2 ý Claude nhận vấn đề nhưng đổi cách làm:
  - **P0-1:** GPT đề xuất **dừng** train / chấm khi xung đột. Claude đề xuất (V3): ảnh nối hai đơn vị khác bể → **cách ly** (`excluded`, lý do `link_conflict`, ghi đơn vị + ảnh tham chiếu), **không đổi bể** đơn vị nào (giữ T2), báo số ảnh cách ly trong `split_report`. Không ảnh nào nằm ở hai tập → hết rò mà không chặn pipeline một người dùng. Chỉ dừng khi quan hệ cho thấy **hai `unit_key` là cùng một vật** (khai trùng) → sự kiện + người quyết + phiên bản split mới.
  - **P1-2:** không thêm con số mới; lớp ít đơn vị dùng luật chung bước B: n = 1 → gold 1 / TEST 0 · n = 2 → 1 / 1 · n = 3 → 2 / 1 · n = 4 → 2 / 2. Khớp S7 của Andy (không dồn mọi đơn vị vào gold, TEST được trống).
- **Đề xuất dừng vòng phản biện:** v0.6 sửa đủ 4 P0 + P1 trong một lượt → Andy duyệt → APPROVED. Chỗ còn lại kiểm bằng **test code** (T1–T10, V0), không thêm lượt hỏi AI ngoài cho FID-009.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Dừng toàn bộ train / chấm khi liên thông muộn** (GPT P0-1, bản gốc): quá nặng cho pipeline một người; cách ly ảnh xung đột đạt cùng mục tiêu chống rò, giữ ổn định T2.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy #160 "đây là đánh giá cuối cùng chỉnh sửa tốt nhất. cho tôi ý kiến tối ưu" |
