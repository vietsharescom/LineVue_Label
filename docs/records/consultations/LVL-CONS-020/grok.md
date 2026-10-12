Báo cáo phản biện chi tiết LVL-EXP-003 v0.1 (SAM 3) — dựa trên toàn văn README
Tôi đã đọc kỹ toàn bộ README EXP-003 v0.1. Dưới đây là đánh giá cập nhật, sát từng mục, kết hợp với các câu hỏi trong CONS-020.

1. Đánh giá tổng thể kế hoạch
Điểm mạnh rõ ràng:

Đúng tinh thần slide: Box / điểm prompt → mask → OBB, không dùng text prompt.
Tách rõ 2 tầng đo: (a) trần khi box đúng (trên TRAIN) và (b) nháp thật (trên gold) — đây là cách làm đúng và cần thiết.
Tuân thủ nghiêm ngặt các ràng buộc đã chốt: Gold không dùng để chọn gì, không nạp VLM + SAM cùng lúc, hậu xử lý cố định, không đặt ngưỡng good-enough.
Có S0 (spike API thật), T4 (VRAM theo pha), T5a (tất định) trước khi chạy nặng → rất tốt.
Thử khô --fake đã bắt được lỗi thật (licence YAML) → quy trình kiểm soát chất lượng tốt.
Giới hạn biết trước được ghi nhận rõ (gold mask cực ít → chỉ mô tả).

Mức độ sẵn sàng: Khoảng 75–80%. Có thể chạy sau khi chỉnh một số điểm dưới đây.

2. Trả lời các câu hỏi Q1–Q7 (cập nhật theo README đầy đủ)
Q1 — Chấm mask khi gold thiếu mask (chỉ có ở lượt quay 1)

Quan điểm: Phương án A mà README đang đề xuất là lựa chọn đúng nhất.

Lý do:

Giữ được việc đếm dự đoán thừa trên khung sạch / lớp khác.
Phần “SAM 3 giúp hay hại” (box) vẫn chạy trên toàn bộ 289 khung → không mất thông tin.
Phải ghi rõ số khung + số đơn vị thực tế được chấm mask.
Với 1–4 đơn vị/lớp: chỉ mô tả, không báo P/R/F1 có KTC như thể có ý nghĩa thống kê.

Độ tin cậy: Cao.
Q2 — Tầng (a) dùng TRAIN + box chuyên gia (đã chuyển từ xoay → thẳng)

Quan điểm: Hợp lệ như trần thực dụng của pipeline, nhưng bị lệch xuống.

Lý do: Box thẳng bao ngoài làm rộng hơn vật chéo → IoU trần bị kéo thấp, đặc biệt long scratch / spaced.

Khuyến nghị bổ sung: Thêm một dòng prompt = box bao sát mask (suy từ mask) để có trần hình học sạch, tách được lỗi biểu diễn box khỏi lỗi của SAM 3.
Độ tin cậy: Cao.
Q3 — Mốc “lấp đầy box”

Quan điểm: Mốc dưới hợp lý và nên giữ. Cách báo hiệu IoU + KTC bootstrap theo lỗi vật lý là đúng.

Nên giữ nguyên, và xem xét thêm mốc SAM 2.1 ở thí nghiệm sau.
Độ tin cậy: Cao.
Q4 — “SAM 3 giúp hay hại” chỉ so trên box thẳng

Quan điểm: Có rủi ro phạt oan.

Lý do: Box gold thẳng rộng hơn vật. Mask sát vật → box-từ-mask nhỏ hơn → IoU với box gold có thể thấp hơn box VLM gốc (thường bao rộng).

Khuyến nghị: Báo song song mask IoU (trên tập con có mask) và OBB IoU như chỉ số chính; so box chỉ là phụ.
Độ tin cậy: Cao.
Q5 — T5a đòi mask trùng 100 % pixel

Quan điểm: Không thực tế trên GPU fp16 + cuDNN.

Lý do: Non-determinism ở mức biên là bình thường.

Khuyến nghị sửa ngay: Báo số pixel khác + IoU giữa 2 lần chạy + tỷ lệ pixel khác nằm ở biên. Chỉ coi là fail nếu IoU < 0,999 hoặc số pixel khác vượt ngưỡng nhỏ hợp lý. Có thể bật torch.use_deterministic_algorithms(True) cho lần kiểm này.
Độ tin cậy: Cao.
Q6 — Prompt điểm (1 điểm gần tâm)

Quan điểm: Hợp lý cho vật compact, bất lợi rõ với vết dài/mảnh.

Nên báo cáo tách hoàn toàn nhánh điểm và nhánh box, không gộp.
Độ tin cậy: Cao.
Q7 — OBB

Quan điểm: Vẫn có nghĩa. Nên dùng box xoay chuyên gia chỉ để kiểm quy ước góc (báo riêng), không dùng để chấm chính khi thiếu mask gold.
Độ tin cậy: Cao.

3. Chỗ kế hoạch này có thể đang sai (cập nhật theo README)

Tiêu chí T5a / C0 — đòi hỏi trùng 100 % pixel (mục 2.1 và 2.3)
Rủi ro cao nhất về mặt thực thi. Sẽ tạo fail giả hoặc buộc phải nới tiêu chí sau khi chạy → mất uy tín. Cần sửa trước khi chạy GPU.
Cách tính “SAM 3 giúp hay hại” chỉ dựa trên F1 box thẳng (mục 2.3 C2 và tầng b)
Dễ đưa ra kết luận sai chiều. Nên nâng mask IoU / OBB IoU lên làm chỉ số chính khi có dữ liệu, box chỉ là phụ.
Thiếu điều kiện “box bao sát mask” trong tầng (a) (mục 2.1)
Khiến số trần bị nhiễm bởi cách chuyển box xoay → thẳng. Khó trả lời câu hỏi “SAM 3 kém hay box prompt kém”.
Gold mask cực ít được xử lý đúng về mặt nguyên tắc, nhưng chưa đủ mạnh về mặt trình bày
README đã ghi “chỉ mô tả”, nhưng cần nhấn mạnh hơn trong mọi bảng kết quả và trong phần kết luận sau này để tránh người đọc (hoặc chính mình) vô tình kết luận.
Chưa ước tính thời gian GPU trước khi chạy (a)/(b)
Mục 2.1 ghi “chưa biết — S0 đo s/ảnh”. Nên bắt buộc cập nhật ước tính vào §4 sau S0/T4 trước khi launch tầng nặng.


4. Khuyến nghị hành động trước khi duyệt & chạy GPU
Bắt buộc sửa trước:

Đổi tiêu chí T5a từ “trùng 100 % pixel” sang “IoU ≥ 0,999 + báo số pixel khác + vị trí khác (biên hay không)”.
Bổ sung trong tầng (a) một điều kiện prompt = box bao sát mask (ngoài box chuyên gia và điểm).
Làm rõ trong C2: chỉ số chính của “giúp hay hại” khi có mask là mask/OBB; box chỉ là phụ.

Nên làm:

Sau S0: cập nhật ước tính thời gian và VRAM thực tế vào README trước khi chạy (a)/(b).
Giữ nguyên quyết định chạy cả 2B và 4B (Q2) — đúng, tránh chọn model trên gold.

Không cần thay đổi:

Phương án A cho việc chấm mask khi gold thiếu mask.
Việc dùng TRAIN cho tầng (a).
Hậu xử lý cố định, không chọn trên gold.
Cấu trúc 2 tầng + S0/T4/T5a.


5. Kết luận
Kế hoạch EXP-003 v0.1 đã được xây dựng khá chặt, đúng slide và đúng các ràng buộc cứng của dự án. Đây là một trong những EXP được thiết kế tốt nhất từ đầu đến nay.
Điểm yếu chính nằm ở:

Tiêu chí tất định quá khắt khe so với thực tế GPU.
Cách diễn giải “giúp hay hại” dễ bị nhiễu bởi box thẳng rộng.
Thiếu một điều kiện trần hình học sạch.

Chỉ cần chỉnh 3–4 điểm trên là có thể yên tâm chạy GPU.

---
Phản biện chuyên nghiệp LVL-EXP-003 v0.1 (SAM 3) theo LVL-CONS-020
Tôi đã đọc kỹ toàn bộ ngữ cảnh §1 (A–F) và tóm tắt kế hoạch ở D. Dưới đây trả lời đúng khuôn bắt buộc, bám sát slide (Box prompt → mask → OBB), các ràng buộc đã chốt ở C, và thực tế đo được trên Hydro.

Q1 — Chấm mask khi gold chỉ có mask ở một phần khung
Quan điểm: Phương án (A) là chấp nhận được nhất trong các lựa chọn hiện có, nhưng phải báo cáo rất thận trọng và tách rõ.
Lý do: Gold mask chỉ tồn tại ở lượt quay thứ nhất của mỗi video → đây là thiên lệch chọn mẫu có thật (khác điều kiện chiếu sáng / góc / chuyển động so với các lượt sau). Phương án (B) “bỏ qua vùng không có mask” làm mất đi việc đếm dự đoán thừa (false positive) trên khung sạch hoặc lớp khác — sai với mục tiêu đánh giá nháp thật. Phương án (C) bỏ chấm mask trên gold hoàn toàn thì mất đi tầng (b) quan trọng nhất.
Với 1–4 lỗi vật lý/lớp có mask: chỉ được mô tả (trung vị IoU, số đơn vị, phân bố), không được kết luận “tốt/xấu” hay so sánh có ý nghĩa thống kê. Phải ghi rõ “chỉ trên tập con có mask gold – lượt quay 1”.
Nguồn: Nguyên tắc đánh giá trên tập con có nhãn đầy đủ khi nhãn không đầy đủ (common trong industrial datasets có partial annotation).
Độ tin cậy: Cao.

Q2 — Tầng (a) “trần khi box đúng” dùng mask TRAIN + box chuyên gia
Quan điểm: Hợp lệ như một upper-bound thực dụng, nhưng không phải trần lý tưởng.
Lý do: Dùng TRAIN thay vì gold là đúng vì gold mask quá ít và không được dùng để chọn gì cả (đúng ràng buộc C1). Box chuyên gia đã được chuyển từ box xoay → box thẳng bao ngoài → rộng hơn vật thật khi vật nằm chéo. Do đó số “trần” sẽ bị kéo xuống (đặc biệt với long scratch / spaced strand). Đây là trần thực tế của pipeline hiện tại, không phải trần tuyệt đối của SAM 3.
Nên thêm một điều kiện riêng: prompt = box bao sát mask (suy từ mask gold/TRAIN) để đo trần hình học thuần của SAM 3 khi box gần như hoàn hảo. Hai số này bổ sung nhau.
Độ tin cậy: Cao.

Q3 — Mốc “mask = lấp đầy box”
Quan điểm: Đây là mốc dưới hợp lý và rất hữu ích.
Lý do: Nó cho thấy mức độ “dễ” của bài toán nếu chỉ tô đầy box. Các lớp có fill_ratio thấp (long scratch 0,11 · spaced 0,14) chính là chỗ SAM 3 dễ thất bại hoặc dễ bị đánh giá oan. Cách báo SAM − mốc (hiệu IoU trung bình + KTC bootstrap theo lỗi vật lý) là đúng và nên giữ.
Nên có thêm mốc SAM 2.1 / SAM 2 (cùng box) ở thí nghiệm sau để biết tiến bộ tương đối, nhưng không bắt buộc trong EXP-003.
Độ tin cậy: Cao.

Q4 — “SAM 3 giúp hay hại” ở tầng (b)
Quan điểm: Cách so hiện tại (box-suy-từ-mask vs box VLM, cả hai đối chiếu box gold thẳng) có rủi ro phạt oan box bao sát.
Lý do: Box gold thẳng vốn đã rộng hơn vật. Nếu SAM 3 tạo mask sát vật → box-từ-mask nhỏ hơn → IoU với box gold thẳng có thể thấp hơn box VLM gốc (thường bao rộng). Kết quả có thể kết luận sai “SAM 3 làm hại” trong khi thực ra mask tốt hơn.
Khi gold mask quá ít, nên ưu tiên báo thêm:

Mask IoU (trên tập con có mask)
OBB IoU (nếu có)
và chỉ dùng so box như chỉ số phụ.

Độ tin cậy: Cao.

Q5 — T5a tất định (mask trùng 100 % pixel)
Quan điểm: Đòi hỏi 100 % pixel-perfect trên GPU fp16 + cuDNN là không thực tế.
Lý do: Các kernel convolution/attention trên GPU thường không tất định hoàn toàn ở mức bit, đặc biệt fp16. Ngay cả khi bật torch.use_deterministic_algorithms(True) vẫn có thể còn khác biệt nhỏ ở biên.
Nên đổi thành: báo số pixel khác, IoU giữa hai lần chạy, và tỷ lệ pixel khác nằm ở biên (morphological boundary). Chỉ fail nếu IoU < 0,999 hoặc số pixel khác > ngưỡng rất nhỏ (ví dụ 50–100 pixel trên ảnh 2 MP). Có thể bật chế độ tất định và chấp nhận chậm hơn cho lần kiểm T5a.
Độ tin cậy: Cao (kinh nghiệm thực tế PyTorch/cuDNN).

Q6 — Prompt điểm
Quan điểm: Một điểm gần tâm khối là điểm tham chiếu hợp lý, nhưng với vết dài/mảnh sẽ bất lợi rõ so với box.
Lý do: SAM với single positive point hoạt động tốt trên vật compact, kém hơn trên cấu trúc dài mỏng. So “điểm − box” sẽ thiên lệch về phía box. Nên báo riêng hai nhánh (box-prompt và point-prompt) và không gộp số.
Độ tin cậy: Cao.

Q7 — OBB
Quan điểm: OBB từ mask vẫn có nghĩa với lỗi nhiều mảnh (bao toàn bộ) và lỗi dài (hướng chính). Nên dùng box xoay chuyên gia để kiểm quy ước góc riêng, không dùng để chấm chính khi không có mask gold.
Lý do: Hàm min-area rotated rect là chuẩn. Với vật dài, θ vẫn có ý nghĩa. Khi không có mask gold thì không nên cố chấm OBB trên gold. Chỉ kiểm quy ước góc (θ ∈ [0°, 180°), w ≥ h) trên tập có mask.
Độ tin cậy: Cao.

Chỗ kế hoạch này có thể đang sai (bắt buộc)

Tầng (b) – cách tính “SAM 3 giúp hay hại” chỉ dựa trên box thẳng (§2.3 / phần chấm tầng b)
Rủi ro cao nhất. Box gold thẳng rộng hơn vật → dễ kết luận sai chiều hướng “giúp/hại”. Cần bổ sung mask IoU và/hoặc OBB IoU làm chỉ số chính khi có thể.
T5a đòi hỏi trùng 100 % pixel (§2.1 hoặc phần kiểm tất định)
Không thực tế trên GPU fp16. Sẽ làm fail giả hoặc buộc phải nới sau → mất uy tín tiêu chí. Nên đổi ngay sang IoU + số pixel khác.
Chấm mask trên gold khi số đơn vị có mask quá ít (1–4 / lớp)
Dù chọn phương án (A), việc báo P/R/F1 có KTC trên n=1–4 là gần như vô nghĩa. Kế hoạch cần ghi rõ “chỉ mô tả, không kết luận thống kê” và tách bảng riêng.
Thiếu điều kiện “box bao sát mask” trong tầng (a)
Khiến số “trần” bị ảnh hưởng bởi việc chuyển box xoay → box thẳng, khó tách lỗi của SAM 3 khỏi lỗi của cách biểu diễn box.
Prompt điểm chỉ dùng 1 điểm tâm với lớp dài/mảnh
Có thể làm điểm bị đánh giá thấp một cách không công bằng so với box. Cần báo cáo tách và cân nhắc thêm điểm phụ (endpoint) ở thí nghiệm sau nếu cần.


Khuyến nghị ưu tiên trước khi chạy GPU:

Sửa tiêu chí T5a (không đòi 100 % pixel).
Bổ sung cách báo “giúp/hại” bằng mask/OBB bên cạnh box.
Ghi rõ giới hạn thống kê của các lớp có ≤ 4 đơn vị có mask gold.
Thêm một dòng tầng (a) với prompt = box bao sát mask để có trần hình học sạch.

Kế hoạch tổng thể đã rất chặt và đúng tinh thần slide + ràng buộc C. Chỉ cần chỉnh các điểm trên là