Phản biện FID-008 v1.2 DRAFT (§3.10 + P17–P24 + Q11–Q17)

1. Đánh giá tổng thể
v1.2 đúng hướng và cần thiết. RPT-021 đã chỉ ra thất bại không nằm ở “model kém” mà ở đầu vào sai (ảnh nguyên khung, vết nhỏ hơn 1 token, phóng giả, thước chấm che mất tín hiệu). §3.10 biến các bài học đó thành cổng và hợp đồng pipeline — đây là bước đúng để không lặp EXP-040.
Mức chín: cao về ý tưởng, trung bình–cao về sẵn sàng code. Còn vài điểm phải chốt (Q11–Q17) và siết trước khi “approve to code”.

2. Phản biện từng khối §3.10





























































KhốiĐánh giáĐiểm mạnhRủi ro / thiếuSửa đề xuấta. Vai trò dữ liệuĐúng, quan trọng nhấtTách gold_dev / gold_final / train_fit / test; CONFIG_LOCKED; chặn chấm lại cùng cấu hìnhhold đang bị “đòi” bởi FID-011 D và FID-012 V → xung đột Q17Chốt Q17 theo (a): tách theo đơn vị (một phần hold = gold_final, phần còn = pha V). Không gộp hai vai trò trên cùng ảnh.b. Chuẩn bị ảnh (prep)Đúngprep vào meta + khoá chạy; bảng đường đi ảnh; cổng K5 độ phóng thựcChưa nói rõ khi S0 mask cáp thất bại trên ảnh khách (cáp mảnh, tối)Thêm: nếu không có mask cáp đạt → blocked hoặc fallback crop=none có cờ prep.degraded=true + báo cáo.c. Nguồn tìm vùng (linevue_region)Đúng GP1/GP2Hỏi mở, không tên lớp; lọc box dài; NMS; SAM trên ô cắt; _region → vung_nghipull chặn khi còn vung_nghi là cứng — đúng nhưng cần UX rõ (danh sách ảnh còn tag)Giữ. Sửa stage1 (Q12) là bắt buộc trước khi chạy LineVue.d. Hai thước + cổng GP5ĐúngTách “tìm vùng” vs E10; cổng trước push; ngưỡng pilot không phải tiêu chuẩn sản phẩmNgưỡng P≥0,5 / R≥0,3 (Q13) có thể cao với vết rất nhỏ / ít mẫuGiữ làm pilot threshold; ghi gate.kind=pilot_threshold. Không khóa cứng vào SRS sản phẩm.e. Audit K9Rất tốt5 ảnh chồng lớp; lệch toạ độ → blockedChỉ 5 ảnh — đủ smoke, không đủ phủ biến thểGiữ 5 cho mỗi cấu hình mới; thêm 1 ảnh “ô cắt sát mép” + 1 ảnh “nhiều vết” vào bộ audit cố định.f. Gold assistedĐúngBắt buộc gold_assisted + reviewed_fraction=1.0 cho finalQ14 số ảnh / Good còn mởƯu tiên (ii) 60–80 nếu Andy còn giờ; tối thiểu (i) ~50 với ≥20 Good.g. CancelCầnDọn run dở không để recovery_required treoXoá thư mục ngoài git cần Andy xác nhận từng lầnGiữ; log đường dẫn đã xoá.

3. Tiêu chí P17–P24









































PĐánh giáP17 Vai tròĐủ cứng — giữP18 prep + K5Đủ; thêm test fallback khi không có mask cápP19 Tìm vùngĐủ; phụ thuộc Q12P20 Hai thước + GP5ĐủP21 AuditĐủ smokeP22 Gold assistedĐủP23 CancelĐủP24 K6 + CONFIG_LOCKEDĐúng — K6 phải có trước GPU
Không thiếu tiêu chí lớn; thiếu chủ yếu là hòa Q17 và fallback prep.

4. Trả lời nhanh Q11–Q17 (khuyến nghị chốt)





































QKhuyến nghịQ11Sự kiện ngoại lệ trên v4 (không chia lại v5) — giữ truy vết EXP cũ.Q12Chấp nhận vung_nghi — cần sửa cvat_labels_spec / from_cvat + test trước GPU LineVue.Q13P≥0,5 · R≥0,3 làm pilot; ghi gate.kind=pilot_threshold.Q14Ưu tiên 60–80 ảnh nếu Andy còn công; tối thiểu ~50 với ≥20 Good, gold_assisted=true, xem 100%.Q15Huỷ + xoá run ce48d368 sau khi Andy xác nhận đường dẫn.Q16Thứ tự code đúng: g → a → b → K6 → c → e → d → f.Q17(a) Tách hold theo đơn vị: 50–80 ảnh = gold_final, phần còn cho FID-011/012 pha V. Không dùng cùng ảnh cho hai vai trò.

5. Rủi ro còn lại nếu duyệt vội

Q17 chưa chốt → hold bị hai FID “kéo” → rò hoặc mất validation Stage 0.
Q12 chưa code → nguồn linevue_region không pull được sạch.
Không có fallback khi S0 mask cáp fail → pipeline kẹt trên ảnh khách khó.
GP5 quá lạc quan → mọi nháp bị chặn, chỉ còn task vẽ từ đầu (vẫn đúng thiết kế, nhưng cần kỳ vọng rõ).
Audit chỉ 5 ảnh → đủ chặn lỗi toạ độ thô, không đủ bắt mọi biến thể phóng/cắt.


6. Kết luận phản biện
Nên duyệt v1.2 để code sau khi Andy chốt Q11–Q17 (khuyến nghị ở bảng trên).
§3.10 là phản ứng đúng và đủ với RPT-021:

không kết luận model khi đầu vào sai;
chuẩn bị ảnh thành tham số có cổng;
tìm vùng tách khỏi gán lớp;
gold_final chỉ chấm sau CONFIG_LOCKED;
huỷ được run dở.

Không đổi kiến trúc FID-002.

Thứ tự: chốt Q → code theo Q16 → test P17–P24 trên dự án giả → audit K9 trên 5 ảnh → mới GPU.
Một câu: v1.2 sửa đúng chỗ đau của EXP-040; điểm còn lại là hòa vai trò hold, nhãn vung_nghi, và fallback khi không cắt được cáp — chốt ba việc đó là đủ để approve to code.