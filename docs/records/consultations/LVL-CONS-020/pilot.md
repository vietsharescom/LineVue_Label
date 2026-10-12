i theo đúng khuôn F, dựa trên phần D (tóm tắt EXP‑003) vì README chưa được dán đầy đủ. Mỗi Q: Quan điểm · Lý do · Nguồn (khái niệm / paper) · Độ tin cậy. Cuối cùng có mục riêng “Chỗ kế hoạch này có thể đang sai”.

Q1 — Chấm mask khi gold chỉ có mask ở một phần khung
Quan điểm:  
Phương án (A) là hướng đúng nhất, nhưng phải ghi rõ “subset khung có mask” và không dùng để kết luận theo lớp hiếm.

Lý do:

(A) chỉ chấm trên khung có mask gold → tránh “phạt oan” nơi không có mask.

(B) coi box không có mask là vùng bỏ qua → dễ che mất lỗi “mask sai vị trí”.

(C) bỏ chấm mask trên gold → mất luôn bằng chứng chính về chất lượng mask.

Thiên lệch chọn mẫu: khung lượt quay 1 có thể khác các lượt khác, nên kết luận chỉ được ghi là “chất lượng mask trên khung có mask gold”, không phải toàn bộ pipeline.

Nguồn:

Thực hành chuẩn trong segmentation: chỉ chấm IoU trên vùng có ground truth mask.

COCO / LVIS evaluation.

Độ tin cậy:  
Vừa.

Q2 — Tầng (a) dùng TRAIN + box chuyên gia
Quan điểm:  
Dùng mask chuyên gia trên TRAIN với prompt = box chuyên gia là hợp lệ, nhưng phải coi đó là “trần theo box thẳng”, không phải trần tuyệt đối. Nên thêm một điều kiện phụ với box suy từ mask.

Lý do:

Box xoay → box thẳng luôn rộng hơn vật khi vật nằm chéo → IoU mask với box thẳng bị “đè xuống” cho các lỗi dài / mảnh.

Tầng (a) đang đo: “SAM 3 có làm tốt hơn mốc lấp đầy box không, khi box đúng nhưng rộng”.

Thêm prompt = box bao sát mask (suy từ mask) cho một subset nhỏ → đo “trần thật” của SAM 3 khi box tối ưu.

Nguồn:

SAM 3 paper: performance phụ thuộc mạnh vào chất lượng box prompt.

Geometry of rotated vs axis‑aligned boxes.

Độ tin cậy:  
Vừa.

Q3 — Mốc “mask = lấp đầy box”
Quan điểm:  
Mốc “lấp đầy box” là mốc dưới hợp lý, đặc biệt cho lỗi dài / mảnh. Cách báo “SAM − mốc” bằng hiệu IoU trung bình + KTC bootstrap theo lỗi vật lý là đúng.

Lý do:

Với long scratch / spaced, box chứa rất nhiều nền → “lấp đầy box” cho IoU rất thấp → mốc dưới rõ ràng.

SAM 3 mà không vượt mốc này thì coi như không giúp gì.

So sánh bằng hiệu IoU trung bình + KTC bootstrap theo đơn vị là cách chuẩn để báo “lợi ích thêm” của SAM.

Nguồn:

Common baselines in segmentation: “full box fill” as trivial baseline.

Bootstrap CI theo đơn vị (Efron).

Độ tin cậy:  
Cao.

Q4 — “SAM 3 giúp hay hại” ở tầng (b)
Quan điểm:  
So box‑suy‑từ‑mask với box VLM trên box gold thẳng là chấp nhận được, nhưng phải thêm báo cáo trên OBB / mask cho lớp có mask gold, và ghi rõ “box gold thẳng rộng hơn vật”.

Lý do:

Box bao sát mask có thể bị phạt oan vì gold là box thẳng rộng hơn vật.

Tuy nhiên, pipeline thực tế sẽ dùng box thẳng (không xoay), nên việc so trên box thẳng vẫn phản ánh đúng “giúp hay hại” trong triển khai.

Với lớp có mask gold, nên thêm:

IoU OBB (SAM vs OBB gold)

IoU mask (SAM vs mask gold)

Khi gold mask ít, kết luận phải ghi là “trên subset có mask”.

Nguồn:

SAM 3 docs: OBB từ mask là chuẩn cho vật dài / mảnh.

Evaluation practice: box vs mask vs OBB.

Độ tin cậy:  
Vừa.

Q5 — T5a tất định
Quan điểm:  
Đòi mask trùng 100% pixel giữa 2 lần nạp là không thực tế nếu dùng cuDNN / GPU fp16. Nên báo IoU giữa 2 lần + số pixel khác + vị trí khác (biên), và chỉ bật chế độ tất định nếu thật sự cần reproducibility tuyệt đối.

Lý do:

cuDNN và nhiều kernel GPU không tất định (thứ tự cộng khác nhau).

fp16 càng dễ tạo sai khác nhỏ ở biên.

100% trùng pixel là yêu cầu quá cứng, dễ tạo “test đỏ” không có ý nghĩa.

IoU ~0.999 giữa 2 lần là đủ để coi là ổn định.

Bật deterministic mode của PyTorch sẽ làm chậm đáng kể, không cần cho thí nghiệm mô phỏng.

Nguồn:

PyTorch docs: deterministic vs nondeterministic ops.

cuDNN determinism notes.

Độ tin cậy:  
Cao.

Q6 — Prompt điểm
Quan điểm:  
Một điểm gần tâm khối là prompt hợp lý cho vật “khối” (bent, broken, crushed, deposit), nhưng không đủ công bằng cho vết dài / mảnh. So “điểm − box” sẽ thiên lệch về phía box cho long scratch / spaced.

Lý do:

SAM 3 với point prompt thường mở rộng quanh điểm theo texture / edge gần đó.

Với vết dài / mảnh, một điểm ở giữa không chứa đủ thông tin về hướng / độ dài → mask dễ bị ngắn hoặc phình.

Box prompt chứa toàn bộ vùng → có lợi thế rõ ràng.

Nếu muốn so công bằng, nên dùng:

nhiều điểm dọc theo vết

hoặc line prompt (nếu SAM 3 hỗ trợ)

Kết luận: “điểm − box” phải được ghi là “so trong điều kiện điểm ít, bất lợi cho vết dài”.

Nguồn:

SAM 1/2/3 papers: performance vs number of points.

Interactive segmentation literature.

Độ tin cậy:  
Vừa.

Q7 — OBB
Quan điểm:  
OBB từ mask có nghĩa với lỗi “khối” và một phần với vết dài, nhưng với lỗi nhiều mảnh / mảnh dài thì phải coi là mô tả hình học, không phải vị trí chính xác. Hydro có box xoay chuyên gia → nên dùng chúng để kiểm quy ước góc (báo riêng), không thay thế mask gold.

Lý do:

OBB từ mask cho ta: tâm, hướng chính, độ dài, độ rộng → hữu ích cho báo cáo hình học.

Với vết dài / mảnh, OBB vẫn mô tả “hướng” và “extent”, nhưng không nói được chi tiết từng đoạn.

Box xoay chuyên gia là nguồn tốt để kiểm:

góc OBB từ mask có lệch nhiều không

độ dài / rộng có lệch nhiều không

Khi không có mask gold, OBB từ box xoay có thể dùng làm mốc phụ, nhưng không thay thế mask gold trong đánh giá chính.

Nguồn:

Oriented bounding box geometry.

Hydro dataset docs (box xoay + mask).

Độ tin cậy:  
Vừa.

Chỗ kế hoạch này có thể đang sai
1. Q1 / tầng mask trên gold:

Chỉ chấm trên khung có mask gold là đúng, nhưng README cần ghi rõ thiên lệch chọn mẫu (lượt quay 1) và giới hạn kết luận: “chỉ trên subset có mask”.

2. Q2 / trần theo box chuyên gia:

Trần hiện tại là trần theo box thẳng, không phải trần tuyệt đối của SAM 3. README nên tách rõ:

“trần theo box thẳng”

“trần theo box suy từ mask” (subset nhỏ).

3. Q4 / “SAM 3 giúp hay hại”:

So trên box thẳng gold có thể phạt oan box‑suy‑từ‑mask. README nên bổ sung báo cáo song song trên OBB / mask cho lớp có mask gold.

4. Q5 / T5a tất định:

Yêu cầu “100% pixel trùng” là không thực tế với cuDNN fp16. README nên đổi sang:

báo IoU giữa 2 lần

số pixel khác

vị trí khác (biên).

5. Q6 / prompt điểm:

Một điểm cho vết dài / mảnh là bất lợi. README nên ghi rõ:

“so điểm vs box trong điều kiện điểm ít, bất lợi cho vết dài”

không dùng kết quả này để kết luận chung về SAM 3 trên long scratch / spaced.

6. Q7 / OBB:

README nên tách rõ:

OBB từ mask = chuẩn chính

OBB từ box xoay chuyên gia = mốc phụ để kiểm góc, không thay thế mask gold.