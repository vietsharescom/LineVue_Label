1. P1: Rubric 6 số + cờ “sót vết nặng” + lớp tự động đủ khách quan để làm số chính bàn giao nếu người chấm ghi rõ “đã thấy nháp”. Ngưỡng 0,8 / 0,4 / 1 / 3 nháp sai nên giữ tạm (V3) và hiệu chỉnh sau 1–2 lô. Nên bắt vẽ mù 10/50 ảnh trước khi xem nháp để đo automation bias (chi phí ~15–20 phút chấp nhận được).

Quan điểm: Rubric tốt hơn nhãn thư mục, nhưng vẫn phụ thuộc một người. Lý do: Thư mục khách bẩn đã chứng minh. Độ tin cậy: cao.

Cách kiểm: So sánh điểm rubric trên 10 ảnh mù vs 40 ảnh thấy nháp; nếu chênh > 0,15 thì báo bias.2. P1: Giữ P/R theo nhãn thư mục khách chỉ làm số mô tả (không làm số chính) là đúng hướng; không bỏ hẳn vì James có thể hỏi. Báo rõ: “P/R thư mục chỉ tham khảo — thư mục khách không đáng tin (V0: good 113/128 có vết); số chính = rubric người chấm”.

Quan điểm: Tránh bị đọc nhầm. Lý do: H8 đã xác nhận thư mục bẩn. Độ tin cậy: cao.

Cách kiểm: Mọi bảng kết quả EXP-060 phải có dòng chú thích cố định như trên.3. P0: Nếu Stage 2 không giữ model nào (REJECTED/INCONCLUSIVE) thì bàn giao chạy nguồn ô 5 là chấp nhận được. Phải ghi rõ trong báo cáo: “Bàn giao dùng cấu hình nguồn ô 5 A (chưa có model Stage 2 được giữ) · single-video · decision confidence thấp”.

Quan điểm: Đúng với tinh thần Phase 1A procedural. Lý do: Không có model mới thì fallback về nguồn đã khoá. Độ tin cậy: cao.

Cách kiểm: provenance.json của bản bàn giao phải chứa source = o5A hoặc source = stage2_kept.4. P1: Với chỉ 4 khối anomaly nên báo kèm số theo khối (mỗi khối “bắt được / không / một phần”) bên cạnh số theo ảnh. Bootstrap theo khối KTC rất rộng — chỉ dùng để mô tả, không kết luận.

Quan điểm: Cần minh bạch lực thống kê. Lý do: 4 khối quá ít. Độ tin cậy: cao.

Cách kiểm: Bảng kết quả có cột “theo khối (4 anomaly)”.5. P1: Trình tự §2.1 đủ; thiếu rõ ràng nhánh “Stage 1 vẽ tay khi M0 = FROM_SCRATCH”. Lô 50 ảnh (gồm 8 canary) đủ cho ô 11 lần đầu; không cần lên kế hoạch 2 lô ngay, nhưng README nên ghi “nếu Andy chưa ENOUGH_LABELS sau lô 1 thì chạy lô 2 trước khi train v1”.

Quan điểm: Linh hoạt tốt. Lý do: Một người quyết ô 11. Độ tin cậy: vừa.

Cách kiểm: Test tích hợp phải cover cả nhánh có nháp và không nháp.6. P0: A1 + A2 + A3 đủ đo “vòng chạy đúng” (phần ii Phase 1A). Còn thiếu điều kiện cách ly: canary không được dùng làm mẫu âm; ảnh mẫu gọi tên không giao video với I-gold (đã có); ảnh 0 vết dùng làm mẫu âm phải được đánh dấu rõ trong role_ledger.

Quan điểm: Gần đủ, bổ sung nhỏ. Lý do: Tránh rò rỉ. Độ tin cậy: cao.

Cách kiểm: role_ledger và provenance.json phải chặn canary / ảnh mẫu vào train âm.7. P1: Không mâu thuẫn lớn giữa EXP-059 / EXP-060 / FID-019 v1.0. Chỉ cần đồng bộ: EXP-060 dùng đúng handover50_v2 (không còn v1); EXP-059 ghi rõ fallback nguồn ô 5 khi không có model được giữ.

Quan điểm: Đồng bộ tốt sau QĐ 149/150. Lý do: Cả hai đều trỏ FID-019. Độ tin cậy: cao.

Cách kiểm: Sha của tệp chia và cấu hình nguồn phải khớp giữa hai README.8. P0 (bắt buộc): Chỗ dễ sai nhất là cùng một người (Andy) vừa vẽ train, vẽ I-gold, vừa chấm bàn giao EXP-060 → thiên lệch mạnh (biết trước lỗi nào hay gặp, biết model yếu chỗ nào). Không có cách loại bỏ hoàn toàn; chỉ giảm bằng: (1) vẽ mù 10 ảnh trước khi xem nháp, (2) ghi rõ “single-annotator bias” trong mọi báo cáo, (3) không dùng kết quả bàn giao để điều chỉnh model/cấu hình.

Quan điểm: Rủi ro cấu trúc không giải được trong Phase 1. Lý do: Một người duy nhất. Độ tin cậy: cao.

Cách kiểm: Báo cáo EXP-060 phải có mục “Hạn chế: single annotator + đã thấy train/gold”.Kết luận:

EXP-059: CONDITIONAL APPROVE (bổ sung nhánh vẽ tay + cách ly canary/ảnh âm).

EXP-060: CONDITIONAL APPROVE (thêm vẽ mù 10 ảnh + báo theo khối + chú thích rõ P/R thư mục).
-----------



1. P1: Rubric 6 số + cờ “sót vết nặng” + lớp tự động đủ khách quan để làm số chính bàn giao nếu người chấm ghi rõ “đã thấy nháp”. Ngưỡng 0,8 / 0,4 / 1 / 3 nháp sai nên giữ tạm (V3) và hiệu chỉnh sau 1–2 lô. Nên bắt vẽ mù 10/50 ảnh trước khi xem nháp để đo automation bias (chi phí ~15–20 phút chấp nhận được).

Quan điểm: Rubric tốt hơn nhãn thư mục, nhưng vẫn phụ thuộc một người. Lý do: Thư mục khách bẩn đã chứng minh. Độ tin cậy: cao.

Cách kiểm: So sánh điểm rubric trên 10 ảnh mù vs 40 ảnh thấy nháp; nếu chênh > 0,15 thì báo bias.2. P1: Giữ P/R theo nhãn thư mục khách chỉ làm số mô tả (không làm số chính) là đúng hướng; không bỏ hẳn vì James có thể hỏi. Báo rõ: “P/R thư mục chỉ tham khảo — thư mục khách không đáng tin (V0: good 113/128 có vết); số chính = rubric người chấm”.

Quan điểm: Tránh bị đọc nhầm. Lý do: H8 đã xác nhận thư mục bẩn. Độ tin cậy: cao.

Cách kiểm: Mọi bảng kết quả EXP-060 phải có dòng chú thích cố định như trên.3. P0: Nếu Stage 2 không giữ model nào (REJECTED/INCONCLUSIVE) thì bàn giao chạy nguồn ô 5 là chấp nhận được. Phải ghi rõ trong báo cáo: “Bàn giao dùng cấu hình nguồn ô 5 A (chưa có model Stage 2 được giữ) · single-video · decision confidence thấp”.

Quan điểm: Đúng với tinh thần Phase 1A procedural. Lý do: Không có model mới thì fallback về nguồn đã khoá. Độ tin cậy: cao.

Cách kiểm: provenance.json của bản bàn giao phải chứa source = o5A hoặc source = stage2_kept.4. P1: Với chỉ 4 khối anomaly nên báo kèm số theo khối (mỗi khối “bắt được / không / một phần”) bên cạnh số theo ảnh. Bootstrap theo khối KTC rất rộng — chỉ dùng để mô tả, không kết luận.

Quan điểm: Cần minh bạch lực thống kê. Lý do: 4 khối quá ít. Độ tin cậy: cao.

Cách kiểm: Bảng kết quả có cột “theo khối (4 anomaly)”.5. P1: Trình tự §2.1 đủ; thiếu rõ ràng nhánh “Stage 1 vẽ tay khi M0 = FROM_SCRATCH”. Lô 50 ảnh (gồm 8 canary) đủ cho ô 11 lần đầu; không cần lên kế hoạch 2 lô ngay, nhưng README nên ghi “nếu Andy chưa ENOUGH_LABELS sau lô 1 thì chạy lô 2 trước khi train v1”.

Quan điểm: Linh hoạt tốt. Lý do: Một người quyết ô 11. Độ tin cậy: vừa.

Cách kiểm: Test tích hợp phải cover cả nhánh có nháp và không nháp.6. P0: A1 + A2 + A3 đủ đo “vòng chạy đúng” (phần ii Phase 1A). Còn thiếu điều kiện cách ly: canary không được dùng làm mẫu âm; ảnh mẫu gọi tên không giao video với I-gold (đã có); ảnh 0 vết dùng làm mẫu âm phải được đánh dấu rõ trong role_ledger.

Quan điểm: Gần đủ, bổ sung nhỏ. Lý do: Tránh rò rỉ. Độ tin cậy: cao.

Cách kiểm: role_ledger và provenance.json phải chặn canary / ảnh mẫu vào train âm.7. P1: Không mâu thuẫn lớn giữa EXP-059 / EXP-060 / FID-019 v1.0. Chỉ cần đồng bộ: EXP-060 dùng đúng handover50_v2 (không còn v1); EXP-059 ghi rõ fallback nguồn ô 5 khi không có model được giữ.

Quan điểm: Đồng bộ tốt sau QĐ 149/150. Lý do: Cả hai đều trỏ FID-019. Độ tin cậy: cao.

Cách kiểm: Sha của tệp chia và cấu hình nguồn phải khớp giữa hai README.8. P0 (bắt buộc): Chỗ dễ sai nhất là cùng một người (Andy) vừa vẽ train, vẽ I-gold, vừa chấm bàn giao EXP-060 → thiên lệch mạnh (biết trước lỗi nào hay gặp, biết model yếu chỗ nào). Không có cách loại bỏ hoàn toàn; chỉ giảm bằng: (1) vẽ mù 10 ảnh trước khi xem nháp, (2) ghi rõ “single-annotator bias” trong mọi báo cáo, (3) không dùng kết quả bàn giao để điều chỉnh model/cấu hình.

Quan điểm: Rủi ro cấu trúc không giải được trong Phase 1. Lý do: Một người duy nhất. Độ tin cậy: cao.

Cách kiểm: Báo cáo EXP-060 phải có mục “Hạn chế: single annotator + đã thấy train/gold”.Kết luận:

EXP-059: CONDITIONAL APPROVE (bổ sung nhánh vẽ tay + cách ly canary/ảnh âm).

EXP-060: CONDITIONAL APPROVE (thêm vẽ mù 10 ảnh + báo theo khối + chú thích rõ P/R thư mục).tư vấn file tiếp theo trênĐánh giá EXP-060 v0.3 (sau khi đọc full README)Kết luận nhanhCONDITIONAL APPROVE — gần đạt, chỉ cần 3 chỉnh nhỏ trước khi Andy duyệt chính thức.Điểm đã tốt (giữ nguyên)
Số chính chuyển sang rubric đếm của người (§2.3) là đúng hướng (H8 đã chứng minh thư mục khách bẩn).
P/R theo nhãn thư mục chỉ còn mô tả + chú thích rõ ràng.
Cấu hình khoá trước, không chỉnh trên 50 ảnh (§2.4) đúng QĐ 65.
Báo riêng Phase 1A / 1B + “single-video acceptance · algorithmic clusters”.
Fallback nguồn ô 5 khi không có model được giữ đã được ghi nhận.
Bootstrap theo khối + ghi rõ KTC rộng với chỉ 4 khối anomaly.
3 chỉnh bắt buộc trước APPROVE1. Automation bias (P0)

Hiện tại Andy mở ảnh đã có nháp.

→ Thêm bước bắt buộc: vẽ mù / đánh dấu vết trên 10 ảnh ngẫu nhiên trước khi xem nháp (chi phí ~15–20 phút).

Ghi rõ trong §2.3 và trong báo cáo: “10 ảnh mù để ước lượng bias; 40 ảnh còn lại thấy nháp”.2. Báo cáo theo khối (P1)

Với chỉ 4 khối anomaly, số theo ảnh dễ gây hiểu nhầm.

→ Bảng kết quả chính phải có thêm cột/phần theo khối (mỗi khối: bắt được / một phần / không bắt được + số vết).

KTC bootstrap theo khối chỉ dùng mô tả, không kết luận.3. Lớp tự động + ảnh không vết (P1)

Ngưỡng tot / dung_duoc / kem (0,8 / 0,4 / 1 / 3) vẫn là V3.

→ Khóa ngưỡng khi APPROVE README, nhưng ghi rõ “ngưỡng tạm, sẽ hiệu chỉnh sau 1–2 lô thực nếu cần”.

Ảnh n_vet = 0 theo Andy (không theo thư mục) là đúng — giữ.Các điểm khác (không chặn)
Chi phí Andy 45–75 phút hợp lý.
Không có ngưỡng “ĐẠT” cứng là đúng với lời Andy.
handover50_v2 + chia theo khối đã đồng bộ FID-019.
Không mâu thuẫn với EXP-059 / FID-019.
Chỗ dễ sai nhất (nhắc lại)Cùng một người (Andy) vừa vẽ train + I-gold + chấm bàn giao → bias cấu trúc không loại bỏ được.

Chỉ giảm bằng 10 ảnh mù + ghi rõ “single-annotator + đã biết train/gold” trong mọi báo cáo gửi James.Khuyến nghị cuối:

Sửa 3 điểm trên → APPROVE EXP-060 v0.3.

Sau đó có thể chạy scripts/linevue_split_v2.py và tiến hành vẽ I-gold.