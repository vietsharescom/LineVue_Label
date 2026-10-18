Phản biện kế hoạch chạy bước 0–3 + Rubric + Trả lời 12 câu hỏi + Khuyến nghị cuối

1. Phản biện kế hoạch §1.4 và Rubric §1.5























































ĐiểmĐánh giáSửa đề xuấtBước 1a – Khoá vai trò nhómĐúngGiữ nguyên. 4 nhóm lẫn nhãn xếp về anomaly + cờ là hợp lý.Bước 1b – Danh sách ảnh đã lộThiếuQuét mã ảnh + tên tệp là tốt nhưng không bắt được hình ghép không ghi mã. Nên bổ sung: (1) chủ dự án liệt kê tay theo trí nhớ các phiên xem trước; (2) nếu có hash ảnh trong hình ghép thì so khớp; (3) ghi rõ “danh sách đã lộ không đầy đủ” như giới hạn đã biết.Bước 1c – Rút nhóm dự trữ GoldĐúng hướng, cần siết25% anomaly / 10% good hợp lý. Giới hạn ≤5 ảnh/nhóm tốt để tránh nhóm lớn chi phối. Nên rút ngẫu nhiên đều trong nhóm (không trọng số theo cỡ nhóm) và ghi xác suất chọn để sau này còn ước lượng không lệch.Bước 0 – Rubric trước đợt 0ĐúngGiữ. Ảnh ví dụ chỉ lấy từ kiểm-train/dev.Bước 2 – Đợt 0 (50 ảnh, 25 hiện/25 ẩn)Rủi ro cao về cỡ mẫu50 ảnh (25/25) quá mỏng để phát hiện chênh tỉ lệ Chuyển nếu tỉ lệ nhãn sai chỉ vài %. Chênh thời gian có thể đo được hơn. Nên tăng lên 80–100 ảnh hoặc bỏ phép thử hiện/ẩn nếu ngân sách không cho phép, chỉ mô tả.Bước 3 – Chấm điểm niêm phongĐúngChấm trước đợt 0 rồi niêm phong là chấp nhận được (tránh ảnh hưởng người xem). Nên chấm lại sau khi bộ nhớ good sạch (đợt 1+) và báo cả hai phiên bản.Rubric – Vùng biên đẩy vào UncertainRủi roĐúng về nguyên tắc (chưa có tiêu chuẩn khách), nhưng dễ làm Uncertain > 25%. Nên thêm thẻ mức độ (0–3) hoặc “lỗi nhẹ / biến thể good” để sau này khách quyết lại mà không cần xem lại ảnh.Rubric – Chỉ nhìn dây cápĐúngGiữ.1 người duyệt, không chuyên giaGiới hạn đã biếtGhi rõ trong mọi báo cáo. Tự xem lại 15% chỉ đo nhất quán, không đo đúng.
Tóm tắt phản biện:

Kế hoạch tổng thể đúng và kỷ luật. Điểm yếu chính nằm ở cỡ đợt 0 quá nhỏ cho phép thử hiện/ẩn và rubric đẩy quá nhiều vào Uncertain. Cần siết hai điểm này trước khi chạy.

2. Trả lời 12 câu hỏi (§1.7)
1. Cỡ đợt 0 + phép thử hiện/ẩn

→ 50 ảnh (25/25) khó phát hiện chênh tỉ lệ Chuyển nếu tỉ lệ nhãn sai thấp; chênh thời gian dễ đo hơn. Nên tăng lên 80–100 hoặc chỉ coi là mô tả.

Nguồn: Nghiên cứu anchoring bias trong annotation (Berzak et al., EMNLP 2016; “Bias in the Loop” 2024/2025; MIT study 2025 về LLM-assisted annotation).

Mức chắc: Cao.
2. Phân tầng đợt 0

→ Với 50 ảnh và nhiều lượt, nên gộp lượt thành nhóm lớn hơn (vd theo miền quay) hoặc phân bổ tỉ lệ gần đúng, chấp nhận một số tầng 0–1 ảnh. KTC bootstrap theo nhóm (không theo ảnh).

Mức chắc: Trung bình (ý kiến thực dụng).
3. Tỉ lệ Gold 25%/10% và ≤5 ảnh/nhóm

→ Hợp lý. 25% anomaly (cận trên) giữ đủ tín hiệu; 10% good giữ bộ nhớ. Rút đều trong nhóm + ghi xác suất chọn.

Nguồn: Two-stage cluster sampling (sách thống kê lấy mẫu; ứng dụng đánh giá bản đồ lớn).

Mức chắc: Cao.
4. Danh sách ảnh đã lộ

→ Quét mã + tên tệp là nền tảng. Bổ sung: chủ dự án liệt kê tay + (nếu có) so hash ảnh trong hình ghép. Không nên loại cả nhóm “gần trùng” trừ khi dHash rất cao (tránh loại thừa).

Mức chắc: Trung bình.
5. Cấu trúc rubric khi không có định nghĩa khách

→ Định nghĩa rõ + ví dụ dương/âm + vùng biên + câu hỏi gửi khách là chuẩn.

Nguồn: Hướng dẫn annotation công nghiệp (Kinova Aesthetic Visual Inspection; tiêu chuẩn kiểm tra ngoại quan; best practices defect taxonomy 2025–2026).

Mức chắc: Cao.
6. Hỏi khách

→ Viết lại thành câu đóng + kèm cặp ảnh ví dụ + thang mức độ (0–3). Thêm câu: “Nhãn anomaly gắn theo cả khung hay theo đoạn cáp nhìn thấy lỗi?”

Mức chắc: Cao (ý kiến thiết kế).
7. Vùng biên: Uncertain hay thẻ riêng

→ Nên tạo thẻ/mức độ riêng (“lỗi nhẹ”, thang 0–3) ngoài Uncertain. Giữ nhãn gốc nhưng không làm mất thông tin và không đẩy Uncertain vượt trần.

Mức chắc: Cao.
8. Kiểm soát chất lượng 1 người

→ Ngoài tự xem lại 15%: chèn ảnh lặp ẩn danh trong đợt, giới hạn số ảnh/phiên (tránh mệt), theo dõi thời gian. Cỡ mẫu xem lại ≥ 30–50 để κ có KTC tạm dùng được.

Nguồn: Hướng dẫn sample size Cohen’s kappa (McHugh 2012; Real Statistics; nhiều tutorial 2024–2026) — thường cần ≥30–100 tùy tỉ lệ.

Mức chắc: Cao.
9. CVAT gán mù

→ Tạo 2 task hoặc attribute ẩn nhãn gốc; xáo thứ tự; bắt buộc trường lý do; đo thời gian bằng log CVAT + ghi thời gian bắt đầu/kết thúc phiên thủ công (log CVAT không luôn đủ mịn).

Mức chắc: Trung bình.
10. OOF K=5 theo nhóm

→ Chia fold theo nhóm (đúng nguyên tắc đã duyệt). Lượt 1 nhãn → nhiều ảnh “không có điểm” là chấp nhận được, báo riêng. Nên chấm lại sau khi bộ nhớ good sạch.

Nguồn: Nghiên cứu contaminated normal set trong anomaly detection (PatchCore/kNN tương đối robust hơn Mahalanobis, nhưng vẫn bị ảnh hưởng — arXiv về pollution 2022–2024).

Mức chắc: Cao.
11. Niêm phong điểm

→ Chấm trước đợt 0 rồi niêm phong (hash + nhật ký) là đủ và an toàn hơn. Chấm sau đợt 0 dễ bị áp lực mở sớm.

Mức chắc: Cao.
12. Nhóm lẫn nhãn + thứ tự

→ Không phá tính ngẫu nhiên: giữ mẫu ngẫu nhiên; nhóm lẫn nhãn đã xếp “đã lộ” + có thể đưa vào hàng ưu tiên riêng (ngoài đợt 0). Thứ tự 1a→1b→1c→rubric→đợt 0→chấm điểm ổn, không cần đổi lớn.

Mức chắc: Cao.

3. Khuyến nghị cuối
Duyệt để chạy sau khi sửa 3 điểm:

Tăng cỡ đợt 0 lên 80–100 ảnh, hoặc bỏ phép thử hiện/ẩn nếu ngân sách không cho phép (chỉ mô tả).
Rubric: thêm thẻ/mức độ cho vùng biên (“lỗi nhẹ”, thang 0–3) thay vì đẩy hết vào Uncertain.
Danh sách ảnh đã lộ: bổ sung liệt kê tay của chủ dự án + ghi rõ giới hạn không đầy đủ.

Thứ tự thực hiện đề xuất:

1a → 1b (có bổ sung tay) → 1c → khoá rubric (có thẻ mức độ) → đợt 0 → chấm điểm niêm phong → phân tích đợt 0 → khoá rubric cuối + ngân sách giờ công → chuyển sang đợt 1.
Kế hoạch hiện tại đúng nguyên tắc đã duyệt và đủ kỷ luật để chạy. Chỉ cần siết cỡ mẫu đợt 0 và cách xử lý vùng biên là có thể triển khai an toàn.