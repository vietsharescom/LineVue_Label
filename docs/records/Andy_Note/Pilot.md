đọc xong README v0.1 thì bức tranh rõ hơn nhiều—SAM 3 trong EXP‑003 đang gánh một phần rất “nhạy” của pipeline: biến box/điểm thành mask/OBB để người dùng dựa vào.

Mình đi đúng khuôn F: mỗi Q có Quan điểm · Lý do · Nguồn (khái niệm/paper) · Độ tin cậy, rồi một mục riêng “Chỗ kế hoạch này có thể đang sai” chỉ rõ § trong README.

Q1 — Chấm mask khi gold chỉ có mask ở một phần khung
Quan điểm:  
Phương án A là lựa chọn đúng nhất cho EXP‑003, với điều kiện:

ghi rõ đây là subset khung có mask gold,

không dùng kết luận mask/OBB tầng (b) để nói chung cho lớp (vì mọi lớp < 5 đơn vị).

Lý do:

Hydro: mask chỉ ở khung lượt quay 1 → nếu chấm trên toàn bộ 289 khung, phần lớn gold chỉ có box, không có mask → dễ “phạt oan” SAM 3 ở nơi không có ground truth mask.

A: “chấm mask/OBB chỉ trên khung mà mọi gold của lớp đó có mask” → đúng tinh thần evaluation: chỉ so sánh trên vùng có ground truth.

B: coi box không mask là “vùng bỏ qua” → phải sửa FID‑005, logic phức tạp, dễ che mất lỗi “mask sai vị trí nhưng trùng box”.

C: bỏ chấm mask trên gold, chỉ dùng tầng (a) → mất luôn bằng chứng “nháp thật” trên gold, trong khi slide 1 muốn biết chất lượng draft trên gold.

Thiên lệch chọn mẫu: khung lượt quay 1 có thể khác các lượt quay khác (góc quay, ánh sáng, vị trí lỗi). Kết luận phải ghi rõ: “chất lượng mask/OBB trên khung có mask gold”, không suy sang toàn bộ pipeline.

Nguồn:

Thực hành chuẩn trong segmentation: COCO/LVIS chỉ chấm IoU trên vùng có ground truth mask.

README §2.4: mọi lớp < 5 đơn vị có mask gold → “chỉ mô tả”.

Độ tin cậy:  
Vừa.

Q2 — Tầng (a) làm bằng chứng chính về chất lượng mask (TRAIN + box chuyên gia)
Quan điểm:  
Dùng mask chuyên gia trên TRAIN với prompt = box chuyên gia là hợp lệ cho “trần khi box đúng”, nhưng phải coi đó là trần theo box thẳng, không phải trần tuyệt đối của SAM 3. Nên thêm một điều kiện phụ nhỏ với prompt = box suy từ mask (bao sát) để đo “trần thật”.

Lý do:

README §2.2: tầng (a) dùng 379 mask TRAIN, box chuyên gia là box xoay đã đổi sang box thẳng → box thẳng luôn rộng hơn vật khi vật nằm chéo.

Với lỗi dài/mảnh (long scratch, spaced), box thẳng chứa rất nhiều nền → IoU mask với box thẳng bị “đè xuống” ngay cả khi SAM 3 làm tốt.

Tầng (a) đang trả lời: “SAM 3 có hơn mốc lấp đầy box không, khi box đúng nhưng rộng?” → đúng mục tiêu, nhưng không phải trần tuyệt đối.

Thêm một subset nhỏ (vd 10–20 mask/lớp) với prompt = box bao sát mask (suy từ mask gold) → đo “trần thật” của SAM 3 khi box tối ưu, không bị box thẳng làm lệch.

Không dùng box gold làm prompt trên gold (đã chốt ở §6), nên việc này chỉ làm trên TRAIN là hợp lệ.

Nguồn:

SAM 3 paper: chất lượng box prompt ảnh hưởng mạnh đến IoU mask.

README §2.2, §2.4.

Độ tin cậy:  
Vừa.

Q3 — Mốc “mask = lấp đầy box” và cách báo “SAM − mốc”
Quan điểm:  
Mốc “mask = lấp đầy box” là mốc dưới hợp lý, đặc biệt cho lỗi dài/mảnh. Cách báo “SAM 3 − mốc” bằng hiệu IoU trung bình + KTC 95% bootstrap theo lỗi vật lý là đúng và nên giữ.

Lý do:

README §2.4: mốc “lấp đầy box” đã đo trên TRAIN, cho thấy long scratch/spaced có IoU rất thấp (0.11, 0.14) → mốc dưới rõ ràng.

Với bent/crushed/deposit, “lấp đầy box” vẫn cho IoU trung bình ~0.3–0.4 → baseline hợp lý.

SAM 3 mà không vượt mốc này thì coi như không giúp gì so với “đổ đầy box”.

Hiệu IoU trung bình + KTC bootstrap theo lỗi vật lý là cách chuẩn để báo “lợi ích thêm” của một phương pháp so với baseline, tránh chỉ nhìn số trung bình.

Mốc khác (SAM 2.1 cùng box) là ý hay, nhưng đúng như README §2.4: nên để thí nghiệm sau, không trộn vào EXP‑003.

Nguồn:

Baseline trong segmentation: “full box fill” thường dùng làm mốc dưới.

Bootstrap CI (Efron) cho IoU theo đơn vị.

Độ tin cậy:  
Cao.

Q4 — “SAM 3 giúp hay hại” ở tầng (b), so trên box thẳng gold
Quan điểm:  
So box‑suy‑từ‑mask với box VLM, cả hai đối chiếu box gold thẳng, là chấp nhận được cho câu hỏi “giúp hay hại trong triển khai thực tế”, nhưng phải:

ghi rõ “box gold thẳng rộng hơn vật”,

bổ sung báo cáo song song trên OBB/mask cho lớp có mask gold (dù chỉ mô tả).

Lý do:

Pipeline thực tế của LineVue sẽ dùng box thẳng (không xoay) cho người dùng, nên việc so trên box thẳng gold phản ánh đúng “giúp hay hại” trong bối cảnh triển khai.

Box bao sát mask (từ SAM 3) có thể bị phạt oan vì gold là box thẳng rộng hơn vật, đặc biệt với vết dài/mảnh.

Tuy nhiên, nếu SAM 3 cải thiện F1 box thẳng (so với box VLM) thì đó là lợi ích thực tế: người dùng sẽ thấy box thẳng tốt hơn.

Với lớp có mask gold (dù < 5 đơn vị), nên thêm:

IoU OBB (SAM vs OBB gold)

IoU mask (SAM vs mask gold)
→ báo “chỉ mô tả”, không kết luận, nhưng giúp đọc lỗi: SAM đúng mask mà box thẳng bị phạt, hay ngược lại.

README §2.3 đã nói: phần mask/OBB của (b) chỉ mô tả vì mọi lớp < 5 đơn vị → phù hợp.

Nguồn:

SAM 3 docs: OBB từ mask là chuẩn cho vật dài/mảnh.

README §2.3, §2.4.

Độ tin cậy:  
Vừa.

Q5 — T5a tất định: đòi mask trùng 100% pixel
Quan điểm:  
Đòi mask trùng 100% pixel giữa 2 lần nạp trên GPU fp16 là không thực tế. Nên:

giữ T5a,

báo IoU giữa 2 lần + số pixel khác + vị trí khác (biên),

không bật deterministic mode trừ khi thật sự cần reproducibility tuyệt đối.

Lý do:

cuDNN và nhiều kernel GPU không tất định: thứ tự cộng khác nhau → sai khác nhỏ ở biên.

fp16 càng dễ tạo sai khác nhỏ do rounding.

100% trùng pixel là yêu cầu quá cứng, dễ tạo “test đỏ” không có ý nghĩa thực tế.

IoU ~0.999 giữa 2 lần là đủ để coi là ổn định; nếu IoU tụt xuống 0.95–0.9 thì mới đáng báo lỗi.

Bật deterministic mode của PyTorch sẽ làm chậm đáng kể, không cần cho thí nghiệm mô phỏng Hydro.

README §2.1: “không tự nới, báo Andy” → tốt, nhưng nên nới tiêu chí từ “100% pixel” sang “IoU ~1, sai khác ở biên”.

Nguồn:

PyTorch docs: deterministic vs nondeterministic ops.

cuDNN determinism notes.

Độ tin cậy:  
Cao.

Q6 — Prompt điểm: một điểm gần tâm khối
Quan điểm:  
Một điểm gần tâm khối là prompt hợp lý cho lỗi “khối” (bent, broken, crushed, deposit), nhưng không đủ công bằng cho vết dài/mảnh (long scratch, spaced). So “điểm − box” sẽ thiên lệch về phía box cho các lớp này; kết luận phải ghi rõ điều đó.

Lý do:

SAM 3 với point prompt thường mở rộng quanh điểm theo texture/edge gần đó.

Với vết dài/mảnh, một điểm ở giữa không chứa đủ thông tin về hướng/độ dài → mask dễ bị ngắn hoặc phình, trong khi box prompt chứa toàn bộ vùng → có lợi thế rõ ràng.

README §2.2: điểm tham chiếu = pixel mask gần tâm khối nhất → tốt cho khối, nhưng không cho “đường”.

Nếu muốn so công bằng, cần:

nhiều điểm dọc theo vết, hoặc

line/curve prompt (nếu SAM 3 hỗ trợ).

Kết luận “điểm − box” phải được ghi là: “so trong điều kiện điểm ít, bất lợi cho vết dài/mảnh”, không dùng để kết luận chung về SAM 3 trên long scratch/spaced.

Nguồn:

SAM 1/2/3 papers: performance vs number of points.

Interactive segmentation literature.

Độ tin cậy:  
Vừa.

Q7 — OBB: từ mask, từ box xoay chuyên gia
Quan điểm:  
OBB từ mask có nghĩa với lỗi “khối” và một phần với vết dài/mảnh, nhưng với lỗi nhiều mảnh/mảnh dài phải coi là mô tả hình học, không phải vị trí chính xác. Hydro có box xoay chuyên gia → nên dùng chúng để:

kiểm quy ước góc/tâm/extent (báo riêng),

không thay thế mask gold trong đánh giá chính.

Lý do:

OBB từ mask cho ta: tâm, hướng chính, độ dài, độ rộng → hữu ích cho báo cáo hình học (SRS‑CS‑007).

Với vết dài/mảnh, OBB vẫn mô tả “hướng” và “extent”, nhưng không nói được chi tiết từng đoạn; nhiều mảnh rời rạc càng khó.

Box xoay chuyên gia là nguồn tốt để kiểm:

góc OBB từ mask có lệch nhiều không,

độ dài/ rộng có lệch nhiều không.

Khi không có mask gold, OBB từ box xoay có thể dùng làm mốc phụ để kiểm geometry, nhưng không thay thế mask gold trong FID‑005 scoring.

README §2.3: FID‑005 mask + OBB là chỉ báo chính trên khung có mask gold; phần còn lại chỉ mô tả.

Nguồn:

Oriented bounding box geometry.

Hydro dataset docs (box xoay + mask).

Độ tin cậy:  
Vừa.

Chỗ kế hoạch này có thể đang sai (bắt buộc)
1. §2.1 / T5a — yêu cầu “mask trùng 100% pixel”:

Với cuDNN fp16, yêu cầu này gần như chắc chắn không đạt, dù SAM 3 ổn định.

Nên sửa tiêu chí T5a từ “100% pixel trùng” sang “IoU ~1, sai khác nhỏ ở biên”, báo số pixel khác + vị trí khác.

2. §2.3 / C2 — chấm mask/OBB tầng (b) trên gold:

README nói “chỉ mô tả” vì mọi lớp < 5 đơn vị, nhưng chưa ghi rõ thiên lệch chọn mẫu (khung lượt quay 1).

Nên bổ sung: “kết luận mask/OBB tầng (b) chỉ áp dụng cho khung có mask gold (lượt quay 1), không suy sang toàn bộ pipeline”.

3. §2.2 / tầng (a) — “trần khi box đúng”:

Trần hiện tại là trần theo box thẳng (xoay → thẳng), không phải trần tuyệt đối của SAM 3.

Nên tách rõ trong README:

“trần theo box thẳng”,

thêm một điều kiện phụ nhỏ với box suy từ mask để đo “trần thật”.

4. §2.2 / prompt điểm cho vết dài/mảnh:

Một điểm gần tâm khối là bất lợi cho long scratch/spaced.

Nên ghi rõ trong README: “so điểm vs box trong điều kiện điểm ít, bất lợi cho vết dài/mảnh; không dùng kết quả này để kết luận chung về SAM 3 trên các lớp đó”.

5. §2.3 / “SAM 3 giúp hay hại” chỉ trên box thẳng:

So trên box thẳng gold có thể phạt oan box‑suy‑từ‑mask.

Nên bổ sung báo cáo song song trên OBB/mask cho lớp có mask gold (dù chỉ mô tả), để đọc lỗi geometry.