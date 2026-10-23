Cross-check final — LVL-FID-017 v0.4 DRAFT1. Kết luận tổng




























Hạng mụcĐánh giáHướng thiết kếĐúng và đã chín — GPT S2 nháp chính · maps sửa đúng bản chất · Stage 2 một lớp · thước độc lập · Qwen đổi vai trò (cascade), không thêm A0–A11Hấp thụ phản biệnRất đầy — §6b truy vết ~170 mã; test test_fid017_trace.py đỏ nếu sótPhân tách / chống ròMạnh hơn v0.1 — F0 + SPLIT_UNVERIFIED + TRAIN_DRAFT / EVAL_LOCKEDSẵn sàng code theo phần (§0)Có — F0/F1/F2/F5/F8.0 có thể bắt đầu sau APPROVED; F7 chặn đúng bởi 008 v1.3Rủi ro còn lạiVừa — chủ yếu vận hành (công Andy, B1 nhỏ, INCONCLUSIVE), không phải lỗ hổng kiến trúc lớnKhuyến nghị: Duyệt v0.4 theo phần sau khi Andy chốt nhanh Q1–Q16 (hầu hết đã có đề xuất rõ). Không cần vòng phản biện thiết kế thêm trước code F0–F2–F5–F8.0.2. Kiểm nhất quán nội bộ












































KiểmKết quảS2 không xoay (CA-043)Khớp §3.2; F8.0 có biến thể Q-S2 (không xoay) + Q-S2r (xoay) — đúngKhông thêm Qwen tự tìm box mởKhớp §1, §2, F8Số F3 trên gold v1 chỉ ranking devKhớp §3.3 + K3F7 không chạy trước 008 v1.3Khớp §0, §2, §3.6Lô CVAT đầu ưu tiên S2 (maps sau)Khớp K6 / §3.8Stage 2 train được trước cổng; chỉ enable nháp chính thức cần cổngKhớpspaced giữ trong thước chính + độ nhạyKhớp P0-05 (đổi so v0.2 — đã ghi)So sánh chính lượt đầu = S2 + maps đã sửa; RF-DETR thăm dò đến đủ nhãnKhớp Q11Qwen mục tiêu 0,35 ≠ cổng GP5Khớp CONS-040Không thấy mâu thuẫn cứng giữa các mục.3. Điểm còn cần siết nhẹ (không chặn duyệt)














































#ĐiểmMứcGhi chú1F0 independenceTrung bìnhV0: 0 ảnh verified, 239 unknown → gần như chắc SPLIT_UNVERIFIED bật lúc đầu. Báo cáo phải quen với INCONCLUSIVE; không coi đó là lỗi FID.2B1 = 100 (60–150)Thấp–TBĐủ pilot; FPR theo run đã yêu cầu — giữ.3Luật dừng maps (Q9)ThấpMột vòng, FP/Good −50 % và recall@3 trên vết không-do-maps không giảm >0,05 — thực tế, tránh tối ưu vô hạn.4F8 giới hạn 4–6 ngàyThấpĐúng; hết hạn → INCONCLUSIVE, không kéo dài làm chậm F6.5Licence RF-DETR / trợ lý HydroThấp (Q16)Đã ghi nội bộ OK; kiểm trọng số trước mọi thứ ra ngoài.6Rubric sure/unsureThấpGhi “viết cùng 008 v1.3” — cần có trước gold mù, không cần trước F0–F2.Không có P0 còn mở trong bản v0.4.4. Đối chiếu với tư vấn đã đưa




















































Ý tư vấn trướcTrong v0.4?Dừng Qwen open-ended A0–A11CóCascade maps → Qwen Yes/No là hướng Qwen số 1Có (F8.1)Qwen trên S2 (+ biến thể xoay)Có (F8.0)Sạch kho + ngưỡng hai tầng + 0 đề xuấtCó (F3)GPT S2 khóa từ bản ghi lần chạyCó (CA-043)Stage 2 một lớp + mốc đường họcCóGold độc lập / so sánh chính khóa trướcCó (F7 → 008 v1.3)Cấm công bố thắng từ gold v1CóPhân tách run/group/dhashCó (F0)blind_fraction, nguồn ẩn CVATCó (F4)SAM M0–M4 có kiểm soátCóKhông sót ý lớn.5. Thứ tự thực hiện sau APPROVED (giữ §0 + §3.8)textNgay (CPU):     F0 split_audit · F1 sample size · khung 008 v1.3
Song song:      F2 code+test (fixture) · F5 code+test hình học · F8.0 Q0/Q1 (QĐ 96)
Sau F0:         F3 README → Andy duyệt → chạy · audit B1
Lô 1 CVAT:      ưu tiên chỉ S2 (+ blind); maps khi B1+ngưỡng xong
Sau nhãn:       F6 mốc 56 → 150–250
F7:             chỉ sau 008 v1.3 APPROVED
F8:             ≤ 4–6 ngày cho 8.0+8.1; 8.2/8.3 có điều kiện, không chặn F66. Rủi ro còn lại (thành thật, không chặn)
SPLIT_UNVERIFIED kéo dài → nhiều báo cáo INCONCLUSIVE cho đến khi verify thêm bằng mắt / đủ run tách.
B1 nhỏ + ngưỡng theo run → maps có thể dao động; một vòng dừng (Q9) là đúng.
Stage 2 chép chỗ sót GPT — blind + active sampling lô 2+ đã có; không hết rủi ro.
Công một người — audit + lô 100 + gold mù là thật; trải tuần, không dồn.
0,35 Qwen — vẫn không đảm bảo; FID đã đúng khi đặt F8 là nhánh giới hạn thời gian, không phải đường chính.
7. Kết luận cross-checkFID-017 v0.4 đủ để APPROVED theo phần.
Kiến trúc nhất quán với CONS-039/040 và số đã đo.
Truy vết phản biện gần như toàn bộ; có test chống sót mã.
Cổng và quyền chạy đủ chặt để không lặp EXP-040 / vàng lệch.
Phần Qwen được đặt đúng vai trò (xác minh), đúng giới hạn thời gian, không cạnh tranh tài nguyên với Stage 2.
Việc Andy cần trước code lớn:
Duyệt v0.4 theo §0.
Chốt Q1–Q16 (đề xuất trong FID hầu hết ổn).
Cho phép F0 + F1 + F2 (fixture) + F5 (hình học) + F8.0 ngay.
Song song viết FID-008 v1.3 (chặn F7).
Không cần chỉnh thiết kế thêm trước khi triển khai các phần trên.