LVL-CONS-051 — Rà soát lại sau thông tin bổ sung 1Chỉ nêu những chỗ thay đổi. Các câu không nêu = không đổi.E1.1 — “Đạt slide 1” nghĩa là gì?Trước → Sau → Vì sao
Trước: Coi R@10 = 0.52 · P = 0.60 là PASS ngưỡng “đủ tốt” đề xuất (≥ 0.40 R + ≥ 0.50 P).
Sau: Số 0.52 / 0.60 chỉ là thước trên nhãn v1.5 (có 35 % mold + discoloration). Sau khi chấm lại theo chuẩn Hydro, số này chưa biết. Hiện tại không thể xếp model vào PASS/FAIL trên chuẩn mới.
Vì sao: Thông tin bổ sung mục 1 + 6. Ngưỡng vẫn giữ nguyên, nhưng kết luận PASS/FAIL phải chờ P2 (chấm lại nhãn) xong.
E9.0 — Phương án hiện nay đã đủ đạt đề bài chưa?Trước → Sau → Vì sao
Trước: Xếp RF-DETR LineVue R@10 0.52 là bằng chứng nguồn nháp đã khá.
Sau: Nguồn nháp Stage 0 hiện tại đã là RF-DETR train trên LineVue (1 lớp, nhãn v1.5), không phải zero-shot. Zero-shot chỉ là thí nghiệm. Vì vậy “chỗ chưa đạt” của slide 1 không còn là “zero-shot yếu”, mà là chưa có cổng zero-shot chính thức + chưa đo nguồn nháp trên chuẩn Hydro.
Vì sao: Mục 5 thông tin bổ sung.
E9.1 — So sánh các phương ánTrước → Sau → Vì sao
Trước: Coi so sánh A vs C là “zero-shot yếu vs model nền Hydro”.
Sau: So sánh thật sự là:
A (hiện nay): RF-DETR train trên LineVue, 1 lớp, nhãn v1.5.
C (Claude): Model nền pretrain Hydro (+ dữ liệu ngoài), 7 lớp Hydro + other.
→ Khoảng cách giữa A và C nhỏ hơn và chưa đo được trên cùng thước Hydro. Ưu thế của B2/C giảm từ “rõ ràng” xuống “giả thuyết V3 cần thí nghiệm”.

Vì sao: Mục 5 + 6.
Kết luận chọn vẫn là (C), nhưng mức tin cậy giảm: phải chạy thí nghiệm phân xử trước khi lock.E9.3 — Thí nghiệm phân xửTrước → Sau → Vì sao
Trước: So zero-shot Qwen/GPT vs model nền Hydro.
Sau: Phải so RF-DETR LineVue hiện tại (1 lớp, nhãn v1.5) vs model nền pretrain Hydro (7 lớp), và cả hai phải được chấm trên cùng bộ gold đã quy đổi / chấm lại theo chuẩn Hydro.
Vì sao: Mục 5 + 6. Nếu không quy đổi nhãn trước, thí nghiệm sẽ so hai thước khác nhau → vô nghĩa.
Bổ sung bắt buộc vào thiết kế thí nghiệm:
Chấm lại (hoặc quy đổi) bộ kiểm 40–50 ảnh theo chuẩn Hydro trước.
Chỉ sau đó mới chạy hai nhánh và so giờ người + R/P.
Các câu khác
E7.1, E7.2, E8, E9.2, E9.4: Không đổi.
Lý do: Các khuyến nghị về thứ tự việc (P1/P2 trước), tổ chức repo, lưu đồ, và cách trình bày với khách không phụ thuộc vào số 0.52/0.60 cụ thể.
Tóm tắt ảnh hưởng lớn nhấtMọi kết luận “model hiện tại đã khá” hoặc “zero-shot quá yếu nên phải thay” đều phải được gắn nhãn “theo nhãn v1.5”. Sau P2 (chấm lại theo Hydro), toàn bộ số LineVue có thể dịch chuyển cả hai chiều (R tăng khi bỏ mold, P tăng khi bổ sung vết sót).Do đó P1 + P2 trở thành điều kiện tiên quyết cứng trước mọi quyết định giữ hay thay nguồn nháp Stage 0.
