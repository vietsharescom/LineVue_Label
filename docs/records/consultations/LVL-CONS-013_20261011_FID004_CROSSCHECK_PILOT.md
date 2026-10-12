# LVL-CONS-013 — Cross-check LVL-FID-004 v0.1 (Pilot)
ID: LVL-CONS-013 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-004 v0.1 → v0.2 · SRS-CS-007, SRS-ST1-003 · SL1-4, SL2-1c · OPN-08 · ADD-03 · FID-003 v1.0 §3.5 (gold chỉ để chấm) · FID-005 v1.0 §3.4, §3.6 · quyết định 17
Nguồn được hỏi: Copilot "Pilot" (Andy hỏi ngoài, 2026-10-11) — nguyên văn ở `LVL-CONS-013/pilot_fid004.md` (bản nguyên văn kết thúc giữa câu "… cho đến khi", chép đúng như nhận)

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-004 v0.1 cho Pilot (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 Tư vấn phản biện FID-004?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | Pilot | Giữ: chuỗi box → mask → OBB, không prompt chữ, cổng licence, chạy theo pha 6 GB, OBB theo quy ước Hydro, tách tầng (a) / (b) | Khớp FID-004 v0.1 | — | — |
| 2.1 | Pilot | Thiếu kiểm "mask có bám vật không": IoU(mask, box gold), tỉ lệ mask ngoài box gold, mask quá mỏng / dày; mask lệch → `mask_unreliable` | **Đúng phần rủi ro (V1):** Auto_Label đo SAM 2 / 2.1 / SAM 3 làm mịn tự động trên vết dài / mảnh **âm tính** (CAL-EXP-063 §5 ý 3; CAL-EXP-031 §4: SAM 0,47 / 0,37 trên spaced / long scratch). **Sai phần cách làm:** so với **box gold** trong FID-004 trái **FID-003 v1.0 §3.5** (gold chỉ đọc qua `read_for_scoring`, chỉ FID-005 gọi); ngưỡng "quá mỏng / dày" **tự đặt**. **Nhận một phần:** ghi số thô cho mỗi mask, **không cần gold** — tỉ lệ mask lấp box prompt, tỉ lệ pixel mask ngoài box prompt, mask chạm mép box prompt, số mảnh; **không** gắn `mask_unreliable` bằng ngưỡng tự đặt — ngưỡng (nếu cần) chỉ đặt sau EXP, Andy duyệt | Nhận một phần | FID-004 v0.2 §3.4, T7, R3 |
| 2.2 | Pilot | OBB không dùng để quyết định tới khi OPN-08 chốt; FID-005 chỉ chấm mask, không chấm góc; `angle_unstable` → không báo góc ở mọi báo cáo; mask nhiều mảnh → góc mất nghĩa | Đúng, rẻ. FID-005 v1.0 §3.6 đã để OBB phụ. Thêm cờ `obb_multi_part` khi mask > 1 mảnh | Nhận | §3.3 |
| 2.3 | Pilot | Log mỗi lần dùng SAM 3: `project_id`, `client_name`, `licence_checked_by`, `licence_checked_at` | Đúng cho audit. `client_name` **không thêm**: FID-002 "1 dự án = 1 khách" → `project_id` đã đủ, không nhân bản tên khách vào log. **Nhận:** mỗi lượt chạy ghi bản chụp khối `sam3_licence` + 1 dòng vào sổ `sam3_usage.jsonl` của dự án | Nhận một phần | §3.1, T1 |
| 2.4 | Pilot | Đưa tầng (a) / (b) thành 2 chế độ trong §3.2: `gold_box` / `vlm_box`, đầu ra ghi chế độ | **Nhận chế độ, sửa nguồn box:** tầng (a) dùng **box gold** trái FID-003 §3.5 — đây cũng là **lỗi của Claude trong FID-004 v0.1 §5** (viết cùng lúc FID-003 v0.1, chưa sửa khi FID-003 v0.3 thêm §3.5). Chế độ: `prompt_source = vlm` / `reference`; `reference` = box có nhãn **ngoài gold** (dev của dự án; Hydro: khung train có mask chuyên gia — CAL-EXP-031 §4, V1) | Nhận (sửa nguồn) | §3.2, §5, Q3 |
| 2.5 | Pilot | Ghi `sam3_model_version`, `transformers_version`, `torch_version` vào đầu ra | v0.1 đã có "model + revision"; thiếu bản thư viện. Nhận: model id + revision, `transformers`, `torch`, CUDA, GPU | Nhận | §3.2, T6 |
| 3 | Pilot | So với Auto_Label: chưa có cổng licence, chưa tách (a) / (b), chưa OBB chuẩn, chưa ProjectStore | Không kiểm (Auto_Label không phải nguồn yêu cầu); không ảnh hưởng FID | — | — |

## 3. Kết luận + việc
- Pilot: 5 góp ý → **nhận 2** (2.2, 2.5), **nhận một phần / sửa cách làm 3** (2.1, 2.3, 2.4), **không nhận**: ngưỡng tự đặt (2.1), `client_name` (2.3), dùng box gold trong FID-004 (2.1, 2.4).
- **Phát hiện quan trọng (Claude tự kiểm khi đối chiếu):** FID-004 v0.1 §5 tầng (a) "SAM 3 từ box gold" **mâu thuẫn FID-003 v1.0 §3.5** đã duyệt. Nguyên nhân: sửa FID-003 (v0.3) không rà lại FID-004 viết cùng lúc. Ghi vào điều tra #98.
- Lần này Pilot **không** giả định LineVue = đường dây điện.
- FID-004 → **v0.2**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **So mask với box / mask gold trong FID-004:** gold chỉ được FID-005 đọc (FID-003 §3.5). Chất lượng mask so với gold là việc của FID-005 §3.4.
- **Ngưỡng "quá mỏng / dày", `mask_unreliable` tự động:** ngưỡng tự đặt; ghi số thô, ngưỡng đặt sau khi có EXP.
- **`client_name` trong log:** 1 dự án = 1 khách (FID-002), `project_id` đủ.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "vậy phải hoàn tất luôn fid 004 rồi mới chạy … fid 004 docs/records/Andy_Note/Pilot.md" (#97, quyết định 17) |
