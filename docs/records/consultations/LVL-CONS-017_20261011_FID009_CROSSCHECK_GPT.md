# LVL-CONS-017 — Cross-check LVL-FID-009 v0.4 (GPT)
ID: LVL-CONS-017 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-009 v0.4 · PA-013 (Q1–Q3) · FID-003 v1.0 · FID-005 v1.0 · LVL-CONS-016 (Grok, cùng câu hỏi) · quyết định 17, 21, 26, 31
Nguồn được hỏi: GPT (Andy hỏi ngoài, 2026-10-11 21:50) — nguyên văn ở `LVL-CONS-017/gpt_fid009.md`

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi GPT câu hỏi chia dataset cho khách mới kèm ghi chú phiên (câu hỏi không do Claude soạn — ngoại lệ C2). GPT tự ghi chỉ dựa vào **ghi chú phiên**, **không có toàn văn FID-009 v0.4**.

**Câu hỏi:**
- Q1 Chia dataset thế nào khi chưa biết dữ liệu, lớp, số lượng, quan hệ giữa ảnh? Duyệt PA-013 thế nào?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 = tệp đọc trong phiên này) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | GPT | 4 điều chưa biết: phân bố lớp, đơn vị độc lập, trạng thái nhãn, mục tiêu đánh giá | Đúng; FID-009 §3 / §3.0 / §3.2b xử lý cả 4 (chia 2 bước; `unit_key`; khách 0 nhãn; đánh giá theo miền — quyết định 26) | Đã có | — |
| 2 | GPT | 70 / 15 / 15 cho Hydro hay quy tắc chung? Phải tách | Ý đúng. FID-009 Q1 đã ghi "mặc định V3, **khai lại trước lô đầu**, số cuối chờ James / khách" và §3.5 tách riêng Hydro — nhưng PA-013 Q1 chưa nói rõ phạm vi | Nhận (làm rõ câu PA) | PA-013 Q1: "mặc định LVL, khai được theo dự án; Hydro dùng v0.3-LVL" |
| 3 | GPT | Cân lớp **trong ràng buộc đơn vị độc lập**, không tách nhóm để đẹp tỉ lệ; lớp quá ít đơn vị → ghi giới hạn | Khớp FID-009 §3.2 ("không tách nhóm", `REPORTABLE_LOW_N`) và §2 (CAL-FID-102 v0.3 "báo lệch") | Đã có | — |
| 4 | GPT | Phân biệt cân khi chia / cân dữ liệu train / cân val-test | Đúng, hữu ích để viết rõ: FID-009 chỉ làm **cân khi chia** (VAL / TEST); cân dữ liệu train thuộc FID-007 (chưa viết) | Nhận (ghi phạm vi) | FID-009 §1 "Không làm": cân dữ liệu train → FID-007 |
| 5 | GPT | Quy trình tiếp nhận 5 bước: kiểm kê → nhóm liên quan → khảo sát lớp → phương án chia → đóng băng manifest | Khớp ô 0 "hồ sơ dữ liệu → kế hoạch thử" (quyết định 31) + FID-009 §3.0 / §3.1 / §3.3 / §3.4. Điểm khác: GPT để chia **sau** khảo sát lớp; FID-009 khoá bể TRAIN / ĐÁNH GIÁ **ngay lúc nhận** (chưa biết lớp), lớp chỉ dùng ở bước B — GPT tự thừa nhận ở đoạn cuối mục 4 ("chưa nhãn → kiểm kê + nhóm trước, phân bố lớp cập nhật sau") = cùng ý 2 bước | Đã có | — |
| 6 | GPT | Manifest lưu seed, quy tắc chia, hash, **phiên bản cấu hình** | FID-009 §3.3 `split_manifest.jsonl` có `assigned_by`, `batch_id`, chuỗi hash — **thiếu** `split_config_hash` (tỉ lệ, salt, buffer, ngưỡng độ giống) và seed của bước B | Nhận | FID-009 §3.3: thêm `split_config_hash` + `seed` bước B |
| 7 | GPT | Không đổi split vì kết quả model | Đã có (§2 "không chọn seed theo kết quả"; §3.2b miền giữ lại theo luật định trước) | Đã có | — |
| 8 | GPT | Phân biệt train / dev / gold / holdout; gold dùng chỉnh prompt / ngưỡng thì không còn là kiểm tra độc lập | Khớp FID-003 §1, FID-005 §3.1 (chọn trên **dev**, gold chỉ chấm), FID-009 (TEST đọc một lần). **Xác nhận lại phát hiện LVL-CONS-016 1.2:** câu FID-009 §2.1 "ngưỡng chọn chỉ trên validation" phải sửa vì ở LVL VAL = GOLD | Đã có + sửa câu | FID-009 §2.1 (như CONS-016) |
| 9 | GPT | Một `independent_unit` không trải nhiều vai trò | Đã có (FID-009 T1, kiểm rò 1; FID-003 T1 nhóm liên thông) | Đã có | — |
| 10 | GPT | Hydro: kiểm cấu trúc + số thật rồi mới quyết 70 / 15 / 15 khả thi | Đã có: FID-009 §3.4 + §5 — `split_report.json` + bảng lớp × tập **trước** khi chạy GPU; T7 đặt mức bent strand ≥ 2 / 2 | Đã có | — |
| 11 | GPT | Q3 G-cân: "chưa đủ căn cứ để bỏ hay giữ" | GPT chỉ có ghi chú phiên. Lý do đã ghi: G-cân lấy từ **val + test** v0.2 → trộn 2 tập, trái quyết định 21 và kiểm rò 3 (FID-009 §3.5); mục đích của G-cân (gold cân lớp) được thay bằng v0.3-LVL | Không nhận | — |
| 12 | GPT | Duyệt PA-013 theo 2 tầng: A quy tắc chung LVL · B cấu hình Hydro | Cấu trúc FID-009 đã như vậy (§3 chung, §3.5 Hydro); dùng được để **viết lại câu hỏi PA-013** cho rõ | Nhận (cách trình bày) | PA-013 |
| 13 | GPT | 4 câu Andy tự trả lời (phạm vi tỉ lệ; khách có metadata?; có nhãn?; mức quy định) | Câu 2–3 không trả lời được bây giờ (chưa có dữ liệu LineVue — OPN-01, OPN-06) → FID-009 đã thiết kế cho trường hợp xấu nhất (0 nhãn, lùi đơn vị — quyết định 19). Câu 1 + 4 = PA-013 Q1 → đề xuất "tỉ lệ mặc định, cho ngoại lệ có lý do" | Nhận một phần | PA-013 Q1 |

## 3. Kết luận + việc
- GPT: 13 ý → **đã có 7**, **nhận 4** (làm rõ phạm vi Q1, ghi phạm vi cân lớp, `split_config_hash` + seed, trình bày PA-013 hai tầng), **nhận một phần 1**, **không nhận 1** (Q3 "chưa đủ căn cứ" — lý do đã có).
- GPT cẩn trọng, không đề xuất số tự đặt; không phát hiện lỗi thiết kế trong FID-009. Cùng Grok (LVL-CONS-016), cả hai **không thấy toàn văn FID-009** → lần sau gửi kèm tệp FID.
- Gộp với LVL-CONS-016 → đề xuất FID-009 v0.5 (chờ Andy): (a) sửa câu §2.1 ngưỡng chọn trên dev; (b) khối `split:` trong `project.yaml` 2 bước, khai được; (c) `split_config_hash` + seed bước B trong manifest; (d) "Không làm": cân dữ liệu train → FID-007. PA-013 viết lại: **Tầng A** (luật chung, tỉ lệ mặc định 70 / 30 → ½ / ½ khai được) · **Tầng B** (Hydro v0.3-LVL, bỏ G-cân).

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Q3 giữ G-cân vì "chưa đủ căn cứ":** G-cân trộn val + test v0.2, trái quyết định 21; vai trò thay bằng v0.3-LVL.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy #149 "tiếp" (mở GPT.md sau CONS-016; quyết định 17) |
