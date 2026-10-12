Tư vấn phản biện chi tiết LVL-FID-004 v0.1 (DRAFT)

SAM 3: box prompt → mask → OBB (slide 1 ô 4 + Stage 1)
Bạn nói đúng: lần này phải soi kỹ hơn vì Auto_Label đã thử SAM 2 / SAM 2 Tiny / SAM 3. FID này không được phép lặp lại các lỗ hổng cũ (licence, VRAM, prompt sai tinh thần slide, OBB không ổn định, mask rỗng bị nuốt, v.v.).
Dưới đây là phản biện sát đề bài James + kinh nghiệm thực tế từ các EXP trước.

1. Đánh giá tổng quan mức độ bám sát đề bài
Điểm mạnh rõ:

Đúng nguyên văn slide: “Box prompt → mask → OBB” (SL1-4 và SL2-1c). Không dùng text prompt hay concept prompt của SAM 3 → rất kỷ luật.
Tách rõ đầu vào là nháp VLM (FID-001), đầu ra phục vụ FID-005 (chấm) và Stage 1 (người sửa).
Có cổng licence bắt buộc (ADD-03) — đây là điểm tiến bộ lớn so với cách làm cũ.
Chạy theo pha để vừa RTX 2060 6 GB → thực tế.
OBB được định nghĩa rõ (min-area rotated rect, w ≥ h, θ ∈ [0°, 180°)) và đánh dấu angle_unstable khi gần vuông.

Điểm yếu / rủi ro cần siết mạnh:
FID vẫn còn mang tính “mô tả quy trình” nhiều hơn là “thiết kế cứng”. Một số quyết định quan trọng còn để mở hoặc chưa đủ enforcement, trong khi SAM 3 là thành phần dễ gây lỗi thầm lặng nhất trong pipeline (mask rỗng, box quá rộng → mask bao cả sợi, OBB nhảy góc, VRAM spike…).

2. Phản biện chi tiết từng phần quan trọng
2.1. Licence — cổng bắt buộc (phần quan trọng nhất về mặt pháp lý)
Tốt: Đọc văn bản gốc, không tóm tắt khoản 1.b.v, bắt buộc end_use_checked: true theo từng dự án.
Phản biện & siết thêm:

Chấp thuận nghiên cứu của James cho Auto_Label không được kế thừa sang LineVue / khách mới. FID đã nói đúng, nhưng cần nâng thành Must rõ ràng hơn: mỗi project.yaml phải có block sam3_licence riêng, và log phải ghi tên người xác nhận + ngày.
Nên lưu thêm hash của file LICENSE gốc vào sam3_licence để sau này chứng minh đã dùng đúng bản nào.
Khi chạy trên dữ liệu khách thật, nếu Andy/James chưa ký xác nhận end-use → dừng cứng, không có chế độ “cảnh báo rồi chạy”.

Khuyến nghị: Thêm tiêu chí đạt T1.1: “File đầu ra phải chứa licence_acceptance_hash và tên người xác nhận”.
2.2. Cách chạy SAM 3 (box prompt)
Đúng slide: Chỉ dùng box (hoặc điểm) làm prompt.
Rủi ro thực tế từ Auto_Label cần xử lý ngay:






























Rủi roMứcKhuyến nghị trong FIDBox VLM quá rộng (Qwen thường bao cả sợi cáp)CaoĐo rõ hai tầng như FID đã viết (a) box gold → (b) box VLM. Không được “sửa box” bằng heuristic. Chỉ đo và báo.multimask_output=False nhưng model vẫn có thể trả mask kémTrung bìnhLuôn ghi sam_score. Khi score thấp → đánh dấu low_confidence để FID-005 và người sửa biết.Mask rỗng / sai kích thướcCaoĐã có invalid — tốt. Phải đếm và báo tỷ lệ invalid theo lớp.Không tất định hoàn toàn giữa các lần chạyTrung bìnhT5 yêu cầu trùng mask là đúng, nhưng trên GPU thực tế đôi khi có khác biệt nhỏ do non-deterministic kernel. Nên cho phép sai khác ≤ 0,1% pixel và ghi rõ.
Theo pha VRAM (R1):

Cách làm “pha 1 VLM → giải phóng → pha 2 SAM 3” là bắt buộc. Nên thêm vào tiêu chí đạt: không được tồn tại bất kỳ đường code nào nạp đồng thời hai model.
2.3. Hình học — OBB và Box từ mask
Định nghĩa OBB hiện tại tốt, bám quy ước Hydro (CAL-RPT-022).
Siết thêm:

Mask nhiều mảnh = 1 vật → OBB bao toàn bộ là đúng với luật Hydro. Nhưng cần test case có 3–4 mảnh rời để chắc chắn.
angle_unstable khi w/h < 1,2 là hợp lý. FID-005 đã nói sẽ không báo góc trong trường hợp này → nhất quán.
Box từ mask phải cắt theo ảnh và không được có w/h ≤ 0.

OPN-08 (OBB có bắt buộc không?):

Giữ OBB là đầu ra phụ cho đến khi James trả lời là đúng. Nhưng schema đầu ra phải luôn có field OBB (có thể null hoặc đánh dấu unstable), để sau này không phải sửa code.
2.4. Tiêu chí đạt (T1–T6)
Nhìn chung khá tốt và cụ thể.
Đề xuất bổ sung / chỉnh:

T4 (VRAM): ≤ 5,5 GB là an toàn. Nên đo cả peak trong lúc chuyển pha (đôi khi còn residual).
T5 (Tất định): Nên cho phép sai khác rất nhỏ (ví dụ IoU mask ≥ 0,999) thay vì pixel-perfect 100%, vì thực tế GPU.
Thêm T7: Tỷ lệ mask invalid phải được ghi vào file đầu ra và không được > X% (X do Andy chốt sau khi có số đo).
Thêm T8: Đầu ra phải chứa box_vlm_original + box_from_mask + sam_score để FID-005 so sánh “SAM 3 giúp hay hại”.

2.5. Phép đo chất lượng (rất quan trọng)
Hai tầng đo mà FID đề xuất là bắt buộc và rất đúng hướng:

(a) SAM 3 từ box gold = trần chất lượng (upper bound).
(b) SAM 3 từ box Qwen = chất lượng nháp thật.

Nếu (a) đã kém thì vấn đề nằm ở SAM 3 hoặc dữ liệu.

Nếu (a) tốt mà (b) kém thì vấn đề nằm ở VLM (box quá rộng/sai).
Đây là cách duy nhất để không đổ lỗi oan cho SAM 3.

3. Các lỗ hổng cần xử lý trước khi đưa lên APPROVED









































#Lỗ hổngMức nguy hiểmCách xử lý1Licence end-use chưa được xác nhận theo từng dự án kháchCao (pháp lý)Cổng cứng + log người xác nhận2Chưa có cơ chế đánh dấu low_confidence khi sam_score thấpTrung bìnhThêm field và ngưỡng tạm3OBB còn phụ thuộc OPN-08Thấp–Trung bìnhGiữ là phụ, nhưng schema luôn có4Chưa nói rõ xử lý điểm (point prompt)Trung bìnhSAM 3 hỗ trợ point prompt; cần test riêng5Rủi ro box VLM quá rộng chưa có phương án quan sát đầy đủCaoBắt buộc chạy hai tầng đo (a)/(b) trước khi dùng nháp thật

4. Khuyến nghị hướng tới v0.2

Nâng cổng licence thành bắt buộc tuyệt đối, có hash file LICENSE.
Làm rõ schema đầu ra đầy đủ (mask RLE, sam_score, box_vlm, box_from_mask, OBB, invalid, low_confidence…).
Thêm xử lý point prompt (vì FID-001 hỗ trợ type: point).
Siết T5 (tất định) cho thực tế GPU.
Bắt buộc phép đo hai tầng (a)/(b) là điều kiện tiên quyết trước khi dùng nháp SAM 3 vào Stage 1.
Ghi rõ: SAM 3 không được fine-tune hay thay đổi trọng số trong LVL.


5. Kết luận phản biện
LVL-FID-004 v0.1 đúng tinh thần slide và đã tránh được nhiều sai lầm cũ (không dùng text prompt, có cổng licence, chạy theo pha). Tuy nhiên vẫn chưa đủ cứng về:

Enforcement licence theo từng dự án khách,
Quan sát chất lượng thực tế khi box VLM kém,
Schema đầu ra đầy đủ để FID-005 và người sửa CVAT dùng được ngay.

Đây là FID kỹ thuật cao và dễ gây lỗi thầm lặng. Cần soi kỹ hơn Auto_Label từng làm.