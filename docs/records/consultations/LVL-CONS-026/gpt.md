Đánh giá kỹ LVL-FID-012 v0.1
Kết luận sơ bộ: FID-012 có cấu trúc nghiên cứu tốt hơn một pipeline “Qwen phát hiện → SAM vẽ → Qwen đặt tên” đơn giản: nó đưa kiểm chứng AUROC lên trước, tách phát hiện khỏi định vị, có phép đo vị trí do người khoanh, có ablation SAM3 và khóa prompt. Tuy nhiên, tôi chưa khuyến nghị APPROVED để triển khai nguyên văn. Có một số vấn đề phương pháp luận có thể làm các kết quả trông tốt hơn thực tế, cùng vài điểm kỹ thuật chưa đủ đặc tả để code nhất quán.
Tôi sẽ phân biệt:
- Lỗi/thiếu có thể kết luận từ chính FID.
- Rủi ro cần kiểm tra bằng code, cấu hình hoặc dữ liệu — vì tôi chưa thấy các file triển khai và báo cáo EXP đính kèm trong lượt này.
- Đề xuất sửa FID, không coi đó là quyết định Andy đã phê duyệt.
1. Các điểm P0 cần sửa trước khi code/chạy GPU
P0.1 — “Baseline chỉ nền” và “chỉ mask” chưa phải đối chứng đủ mạnh
FID định nghĩa:
- Chỉ nền: tô xám cáp, giữ nền.
- Chỉ mask: tạo silhouette cáp trên nền xám.
Đây là các đối chứng hữu ích, nhưng cần xác định chính xác cái gì được giữ lại và cái gì bị phá hủy.
Vấn đề: silhouette hoặc nền vẫn có thể mã hóa thông tin lượt kiểm tra—ví dụ vị trí/góc cáp, độ rộng, vùng ảnh, bóng, ánh sáng, camera, hoặc cách mask được tạo. Nếu AUROC của đối chứng cao, điều đó cho thấy có confound; nhưng nếu thấp, không chứng minh AUROC 0,71 hoàn toàn dựa vào dấu hiệu lỗi.
Sửa đề xuất:
1. Bổ sung baseline nhãn theo lượt: dự đoán anomaly/good chỉ từ inspection_run (và báo mức AUROC/accuracy có thể đạt bằng thông tin lượt).
2. Báo bảng run × label, số nhóm lỗi và số ảnh mỗi ô; không chỉ AUROC trong những lượt có cả hai nhãn.
3. Làm đối chứng “nền hoán đổi/ghép” hoặc giữ nền nhưng hoán đổi giữa ảnh cùng điều kiện, nếu khả thi, để tách tín hiệu cảnh khỏi tín hiệu ảnh.
4. Mô tả rõ ảnh “chỉ mask” có còn giữ tọa độ, kích thước, hướng, độ sáng/viền của mask không.
Lưu ý: ngưỡng “AUROC đối chứng ≥0,65 thì coi 0,71 bị nhiễm” là quy tắc ra quyết định do dự án đặt, không phải ngưỡng thống kê phổ quát. Nó có thể dùng làm cảnh báo, nhưng cần ghi rõ rằng AUROC đối chứng 0,64 cũng chưa chứng minh sạch; và AUROC đối chứng 0,66 không tự động chứng minh toàn bộ mô hình là giả.
P0.2 — Tập khoanh vị trí từ train_dev không phải gold độc lập
FID đã ghi nhận train_dev được dùng nhiều lần. Dù Andy chọn ảnh ngẫu nhiên theo seed, tập khoanh vẫn thuộc dev đã bị dùng để thử cấu hình. Nó có thể giúp chẩn đoán, nhưng không nên dùng để đưa ra tuyên bố độc lập rằng một biến thể mới tổng quát tốt hơn.
Còn một vấn đề: chọn 2–3 ảnh trong mỗi nhóm lỗi rồi tính pointing hit một lần/nhóm là hợp lý để tránh một defect xuất hiện 20 frame được tính như 20 mẫu độc lập. Tuy nhiên, cần quy định cách gộp điểm ở cấp nhóm: một ảnh đại diện được chọn trước, trung bình hit của các ảnh, hay “trúng ít nhất một frame”. Ba cách này trả lời ba câu hỏi khác nhau.
Sửa đề xuất:
- Giữ tập này là diagnostic annotations, không gọi gold/validation độc lập.
- Đóng băng nhãn khoanh trước khi chấm các cấu hình P1.
- Báo cả:
  - hit theo ảnh;
  - hit theo nhóm, với quy tắc gộp định trước;
  - FP vị trí trên good;
  - tỷ lệ ảnh/nhóm bị gắn uncertain hoặc not_visible.
- Nếu cần so sánh độc lập, dùng hold đúng một lần theo quy trình FID—nhưng phải chắc rằng hold chưa từng được xem để lựa chọn mô hình/ngưỡng trong các thử nghiệm trước.
P0.3 — Định nghĩa “pointing hit” còn thiếu
“Ô điểm cao nhất nằm trong vùng khoanh” nghe rõ, nhưng trong hệ thống này điểm cao nhất có thể là token, pixel sau chiếu, hoặc đỉnh vùng đã làm mượt. FID phải chốt chính xác:
- Điểm kiểm tra là argmax trên bản đồ nào?
- Nếu top token nằm ngoài mask cáp thì có loại/đặt hit = 0 không?
- Nếu người khoanh polygon có lỗ hoặc nhiều vùng thì hit theo giao với vùng nào?
- Nếu nhóm có 2–3 ảnh, tiêu chí nhóm là gì?
- uncertain và not_visible có loại khỏi mẫu số không, và báo riêng ra sao?
Nếu không, cùng dữ liệu có thể cho kết quả khác nhau tùy code.
P0.4 — Quy tắc chọn biến thể P1 đang trộn hai mục tiêu
FID viết:
chọn biến thể pointing hit cao nhất mà AUROC không giảm quá 0,03 so A

Đây là tiêu chí không giảm AUROC quá mức, nhưng chưa có tiêu chí bảo đảm AUROC vẫn có giá trị. Một biến thể có pointing hit cao nhưng AUROC kém hoặc FP trên good nhiều có thể vẫn được chọn.
Sửa đề xuất: chọn bằng tiêu chí đa mục tiêu, ví dụ:
1. Không vượt ngưỡng FP vị trí trên ảnh good.
2. AUROC không thấp hơn mốc A quá biên đã định.
3. Trong các biến thể đạt hai điều kiện trên, chọn pointing hit theo nhóm cao nhất.
4. Nếu không biến thể nào đạt, giữ A hoặc kết luận chưa có biến thể cải thiện.
Biên 0,03 nên được gọi là biên thực dụng do dự án chọn, không phải ngưỡng có ý nghĩa thống kê. Bootstrap CI không “sửa” được việc thử nhiều biến thể trên cùng dev.
P0.5 — “Chạy hold một lần” chưa đủ nếu hold đã bị dùng trong quá khứ
FID-012 gọi hold là pha V độc lập, nhưng các thông tin dự án trước đây cho thấy nhiều thử nghiệm đã dùng train_dev, và có thể một số báo cáo đã tiếp cận các kết quả hold. FID phải ghi rõ lịch sử:
- Hold có từng được chấm bằng EXP trước đây không?
- Có ai đã xem ảnh/nhãn/kết quả hold và dựa vào đó đổi preprocessing, prompt, ngưỡng hay code không?
- “Một lần” là một lần mở dữ liệu, hay một lần chạy pipeline? Nếu mở kết quả rồi sửa bug, có được chạy lại không?
Nếu hold đã ảnh hưởng quyết định kỹ thuật, nó không còn là test độc lập hoàn toàn. Khi đó có thể dùng nó làm locked evaluation cho bản chốt hiện tại, nhưng cần minh bạch và giữ inspection_14 làm bài thi tương lai nếu thật sự chưa bị dùng.
2. Các vấn đề P1 trong định nghĩa pipeline
P1.1 — “586 ảnh good làm memory” phải kiểm tra nhiễm nhãn và nhóm
FID nói memory là 586 ảnh good từ train_fit, “theo nhãn khách”. Điều này nhất quán với việc không tự đổi nhãn, nhưng nhãn good có thể chứa ố, xước nhẹ đạt chuẩn, hoặc lỗi chưa được khách gọi là lỗi.
Do đó detector thực tế sẽ học “khác với tập ảnh được khách gắn good”, không nhất thiết học “không đạt chất lượng”. Đây không phải lỗi của kNN; đó là giới hạn định nghĩa mục tiêu.
Cần ghi trong FID/EXP:
- Điểm anomaly = độ khác biệt với mẫu tham chiếu good theo nhãn khách.
- Không diễn giải anomaly score thành xác suất lỗi hay mức độ nghiêm trọng.
- Báo false positive theo nhãn khách, và nếu được, phân tích riêng các ảnh good có ố/mark được ghi nhận.
- Kiểm tra memory có ảnh trùng/khung liền kề với ảnh dev/hold hay không theo nhóm defect/run, không chỉ hash ảnh.
Ngoài ra, “10% token của 586 ảnh tốt” chưa đủ tái lập. Phải ghi cách chọn token: random hay grid/đều, seed, token sau mask nào, có cân bằng theo run không, và memory size cuối cùng.
P1.2 — Điểm ảnh “trung bình 1% token cao nhất” có thể che lỗi nhỏ
Với lỗi mảnh, một điểm trung bình trên top 1% token có thể hữu ích hơn max để giảm nhiễu, nhưng tỷ lệ 1% phụ thuộc số token còn trên cáp. Khi thay crop geometry/scale, số token thay đổi; “top 1%” khi đó có thể đại diện diện tích khác nhau.
Cần chốt:
- Tính top 1% trên tất cả token, hay chỉ token nằm trong mask cáp?
- Dùng ceil/floor thế nào khi số token ít?
- Có chuẩn hóa số token sau mỗi biến thể không?
- Điểm ảnh tổng hợp từ nhiều crop: max, mean, hay weighted aggregation? FID nói “gộp vùng chồng bằng max”, nhưng chưa nói rõ gộp anomaly map và image score giữa crop như thế nào.
- Với C, crop chồng 25% có thể làm một lỗi xuất hiện trong nhiều crop; cần quy tắc để không tăng điểm chỉ vì được crop lặp.
P1.3 — A/B/C chưa tách hoàn toàn các yếu tố như FID tuyên bố
FID ghi C là “B-lề cắt ô vuông … phóng ×2”, nhằm tách hình học crop khỏi upscale. Nhưng A/B/C đang khác nhau đồng thời ở nhiều yếu tố:
- A: ảnh giữ khung, thay nền.
- B: crop/rotate, lề hoặc sát.
- C: crop ô, overlap, upscale.
Nếu C tốt hơn A, chưa biết lợi ích đến từ crop, rotation, kích thước token, overlap, hay upscale. B-lề/B-sát giúp một phần, nhưng cần một bộ ablation tối thiểu có cấu trúc:
1. A: full frame + cable background removed.
2. B1: cable crop, không upscale.
3. B2: cable crop + resize giữ nguyên kích thước đầu vào tương đương.
4. C1: tiled crop, không upscale.
5. C2: tiled crop ×2.
6. Lề và sát biên là yếu tố riêng, không trộn với upscale.
Không nhất thiết chạy mọi tổ hợp lớn. Nhưng phải đủ để diễn giải nguyên nhân nếu kết quả thay đổi.
P1.4 — Crop sát biên và “lỗi ở mép” chưa được kiểm soát
FID nêu đúng nguy cơ crop sát có thể cắt mất lỗi. Tuy nhiên, cần một test riêng về coverage: vùng cáp và vùng lỗi nằm sát mép crop được giữ lại bao nhiêu; crop có cắt đầu/biên cáp hoặc điểm nghi lỗi không.
Một lỗi bị cắt mất không chỉ làm localization kém mà còn có thể làm image-level score giảm. Nên ghi tỷ lệ vùng cáp bị crop bỏ và kiểm tra một nhóm ảnh có lỗi gần biên—không chọn theo kết quả model.
P1.5 — PR-F3 hiện chưa phải một phép so ảnh đối chứng sạch
Prompt F3 hỏi ảnh 2 có “damage, dirt, deposit or abnormal mark” không so với ảnh 1 “normal cable”. Đây là phép thử đáng làm, nhưng có ba nguy cơ:
1. Cụm từ damage, dirt, deposit or abnormal mark định nghĩa anomaly rộng hơn nhãn khách; kết quả yes/no không thể trực tiếp coi là dự đoán nhãn khách.
2. “Image 1 shows a normal cable” có thể dẫn Qwen tới câu trả lời theo khung prompt, nhất là khi ảnh thứ nhất thực tế không normal.
3. Đảo thứ tự ảnh không đảm bảo loại được thiên lệch vị trí; cần so kết quả đảo thứ tự và kiểm tra consistency trên cùng cặp.
FID cũng chưa định nghĩa cách tạo 100 crop: bao nhiêu cặp lỗi–good, good–good, lỗi–lỗi; cặp ghép theo cùng run/điều kiện hay ngẫu nhiên; có tránh ghép các frame liền kề chứa cùng defect không.
Sửa: coi F3 là nghiên cứu phụ; tạo cặp có nhãn rõ; ghi ma trận kết quả theo loại cặp và thứ tự; không gộp thành điểm chính nếu chưa chứng minh nó bổ sung thông tin ngoài kNN.
P1.6 — Tách cáp PR-S0 đang được xem như thành phần đã ổn định, nhưng audit còn mỏng
PR-S0 có 882/882 và “kiểm mắt 19/20”. Tỷ lệ kiểm mắt nhỏ, và không rõ 882 là tất cả ảnh, tất cả ảnh của một split, hay số ảnh pipeline xử lý thành công.
Cần bổ sung:
- Bao nhiêu ảnh được kiểm tra, chọn theo cách nào, và tiêu chí đạt là gì: box có chứa toàn bộ cáp? mask có phủ đủ sợi? nền lọt vào mask bao nhiêu?
- Các ca lỗi: cáp nghiêng, cáp sát mép, cáp che bởi clamp, nhiều đoạn cáp, ảnh mờ/ánh sáng phản quang.
- SAM3 mask cáp có được cache và khóa phiên bản không? Nếu mask cáp thay đổi giữa ablation, thì thay đổi đó có thể làm kết quả anomaly detector khác.
- Khi PR-S0 thất bại, pipeline dừng, fallback, hay vẫn chạy? Cần đầu ra lỗi rõ ràng, không để anomaly map trên nền sai.
Đề xuất: trước P1, làm audit mask cáp trên mẫu phân tầng theo run và tình huống khó, có acceptance criteria định lượng/định tính. 19/20 không đủ để tuyên bố độ tin cậy trên toàn dataset.
3. P2 — SAM 3: phần cần siết chặt nhất về đánh giá
P2.1 — “Hydro trước” hợp lý, nhưng lựa chọn trên DEV20 rồi báo gold phải được mô tả rõ
FID viết “Hydro gold 289 khung, mask chuyên gia; chọn trên DEV20, báo trên gold một lần”. Cần làm rõ DEV20 là:
- 20 ảnh/nhóm tách riêng khỏi 289 gold?
- Một phần của gold 289?
- Hay tập dev đã dùng trong EXP-014?
Nếu DEV20 thuộc gold 289, thì sau khi chọn G0–G3/K dựa trên DEV20, không được báo hiệu năng trên toàn bộ 289 như một test độc lập. Phần còn lại chưa dùng mới có thể là held-out subset, nếu phân chia theo nhóm độc lập và khóa trước.
Cũng cần ghi rõ các prompt Qwen đã lưu EXP-014 có được tạo/điều chỉnh dựa trên nhãn chuyên gia Hydro hay không. “Không gọi lại Qwen” tránh biến thiên inference, nhưng không tự động ngăn tuning leakage.
P2.2 — IoU/Dice trung bình có thể che hỏng hóc ở lỗi mảnh
FID có bổ sung clDice cho lỗi dài/mảnh—đó là hướng đúng. Nhưng nên báo:
- IoU/Dice theo từng instance, rồi macro-average theo lớp và nhóm.
- Tỷ lệ lỗi không có mask, mask toàn cáp, mask rỗng, hoặc nhiều mảnh.
- Với lỗi dài/mảnh: clDice, recall vùng lỗi, và sai lệch độ rộng/đường tâm nếu nhãn expert cho phép.
- Phân biệt SAM mask quality khi prompt đúng với end-to-end quality khi point/box đến từ Qwen-kNN.
Hai câu hỏi đó khác nhau. SAM có thể phân đoạn tốt khi prompt đúng nhưng pipeline tổng thể vẫn thất bại vì point lệch.
P2.3 — G0–G3/K còn thiếu thông số để tái lập
FID cần định nghĩa chính xác:
- “Cạnh ngắn ảnh” là cạnh ảnh gốc, crop cáp, hay vùng mask cáp?
- Box 5/10/20% có giới hạn min/max pixel không?
- Nếu point gần biên cáp, box được clip theo mask cáp thế nào?
- G3: khoảng cách d, cách xác định trục cáp và hướng ±, xử lý cáp cong ra sao?
- K: số mask SAM3 được sinh, cách tạo candidate, tie-break, ngưỡng điểm, cách tính “điểm kNN trung bình trong mask”.
- Candidate mask bị rỗng, toàn cáp hoặc nằm ngoài cable mask xử lý ra sao?
Đặc biệt: chọn mask theo anomaly score bên trong mask có thể tạo vòng lặp tự củng cố—candidate rộng hơn có thể bao phủ nhiều token bất thường/nhiễu và nhận score cao. Cần thêm penalty theo diện tích hoặc đánh giá trên Hydro; nhưng đừng thêm penalty rồi chọn trên cùng test subset.
P2.4 — Cờ mask_unreliable đang dùng ngưỡng chưa đủ chặt
Các điều kiện:
- mask >50% diện tích cáp;
- 1 mảnh rời;
- tràn ngoài cable mask >10%.
Đây là heuristic hợp lý để bắt một số failure, nhưng không phải chỉ báo tổng quát của mask sai. Ví dụ, một lỗi thật lớn có thể chiếm hơn 50% cáp; lỗi nhiều phần rời có thể đúng; một mask có IoU kém nhưng nằm hoàn toàn trong cable mask sẽ không bị bắt.
Nên:
- Gọi đây là rule-based warning, không phải confidence calibration.
- Báo từng lý do riêng (too_large, disconnected, outside_cable), không chỉ boolean.
- Trên Hydro, đo precision/recall của từng cảnh báo đối với mask không đạt ngưỡng chất lượng định trước.
- Không để mask_unreliable=false bị hiểu thành “mask đáng tin”.
P2.5 — OBB từ mask cần có fallback và nguồn gốc hình học
FID nói OBB từ mask, nhưng khi mask rỗng/không đáng tin thì “OBB thô” lấy từ đâu? Box quanh point có thể là prompt box, không phải box bao lỗi. Cần phân biệt trường đầu ra:
- proposal_point: point của anomaly map;
- prompt_box: box đưa vào SAM3;
- mask-derived-obb: OBB tính từ mask;
- fallback_obb: box heuristic quanh point, có cờ not_grounded.
Nếu không phân biệt, người dùng Stage 1 có thể tưởng OBB thô là biên lỗi đã phát hiện.
4. P3 — Gom cụm và đặt tên hiện còn quá dễ tạo cảm giác “đã khám phá lớp”
P3.1 — Silhouette trên dev không đủ để chọn số cụm rồi kết luận taxonomy
FID đề xuất chọn số cụm theo silhouette trên dev, lấy 5 crop đại diện mỗi cụm, Qwen mô tả và thống kê tên. Silhouette đo độ tách trong không gian embedding, không đo xem các cụm có phải các loại lỗi nghiệp vụ khác nhau hay không.
Các cụm có thể tách theo:
- lượt kiểm tra/ánh sáng;
- góc nhìn, vị trí trên cáp;
- độ lớn/độ tương phản;
- phản quang hoặc nền còn sót;
- mức độ nghiêm trọng thay vì loại lỗi.
Sửa: dùng clustering để sắp xếp mẫu cho người duyệt, không tuyên bố tự động khám phá class. Báo cluster stability qua seed/nhóm; kiểm tra tỷ lệ cluster dự đoán được từ inspection_run; người có chuyên môn xác nhận taxonomy.
P3.2 — PR-N4 yêu cầu Qwen mô tả “cùng nhóm” có thể gây hợp thức hóa cụm sai
Prompt nói “These crops come from the same group of similar marks…”. Nó tiền giả định rằng các crop thực sự cùng loại. Qwen có thể tạo mô tả chung, dù nhóm gom theo ánh sáng hoặc độ tương phản.
Sửa prompt/thiết kế:
- Đưa ảnh vào mà không khẳng định chúng cùng loại; hỏi “nêu điểm giống và khác quan sát được”.
- Cho Qwen được phép trả “không đủ bằng chứng/không thấy dấu hiệu lỗi”.
- Sau đó người duyệt mới quyết định có gộp thành tên lớp.
- Giữ nguyên câu trả lời thô và lưu ảnh đại diện/crop, không chỉ tên cuối.
P3.3 — Hydro “giấu lớp” chỉ kiểm khả năng gom lại 7 lớp đã biết
ARI/NMI/purity có ích nếu mapping giữa cluster và lớp được định nghĩa không nhìn test label. Nhưng “giấu tên lớp” không làm Hydro thành bài toán open-world: các lớp vẫn là 7 loại đã có trong dataset, và ảnh/mask chuyên gia mang cấu trúc của benchmark.
Vì vậy, kết quả Hydro có thể kiểm tra khả năng tổ chức/gom mẫu của phương pháp trong domain đó, không chứng minh Qwen sẽ phát hiện taxonomy mới trên khách LineVue.
P3.4 — PR-N1 “đặt tên riêng 1–3 từ” chưa có tiêu chí đánh giá
Prompt có thể sinh từ mô tả thị giác, nhưng hiện không có rubric phân biệt:
- mô tả hình thức (“vệt trắng dài”);
- tên lỗi vật lý (“sợi bung”);
- phân loại chất lượng (“không đạt”);
- suy đoán nguyên nhân (“ăn mòn”).
Với dữ liệu không có chuyên gia, nên đầu ra N1/N4 là mô tả quan sát hoặc “nhãn gợi ý”, không phải class chính thức. Cần rubric chấm: phù hợp crop, không suy đoán nguyên nhân, nhất quán giữa các ảnh cùng hiện tượng, và khả năng người duyệt chấp nhận/chỉnh sửa.
5. Lỗi nhất quán và thiếu đặc tả trong FID cần sửa trực tiếp
Mục	Vấn đề	Sửa cần thiết
§1 / §2	Pipeline được mô tả Detect → Localize → SAM → Name, nhưng §3.4 Qwen-kNN tạo đồng thời điểm ảnh, vùng, point, OBB.	Định nghĩa ranh giới rõ: image-level detect, anomaly-map localization, proposal point/OBB, SAM mask, name suggestion. Nêu bước nào có thể thất bại độc lập.
§3.1	train_dev ghi 296 ảnh, nhưng bảng split nêu 157 lỗi +139 good =296; hợp số. Tuy nhiên hold 424 và đề thi 226 ảnh chưa có thông tin nhóm/lượt trong FID.	Ghi đầy đủ số ảnh, defect groups, good, inspection runs, class/label status cho từng split; xác nhận không có overlap theo nhóm vật lý/run theo chính sách split.
§3.3	Chọn 2–3 ảnh trong mọi nhóm lỗi, nhưng “nhóm lỗi” có thể chưa được xác minh là defect vật lý độc lập.	Ghi “split group/estimated defect group” nếu chưa xác minh; nêu cách xử lý nhóm bị Andy đánh dấu không chắc.
§3.4	Memory lấy 10% token của 586 ảnh, nhưng không nêu sampling seed, cân bằng run, token count hoặc lưu trữ.	Thêm cấu hình cố định và checksum memory bank.
§3.4	“Điểm ảnh = trung bình 1% token cao nhất” nhưng không xác định ảnh score khi nhiều crop.	Định nghĩa aggregation chính xác và viết unit test.
§3.5	G0–G3/K có mã, nhưng G1 “5/10/20% cạnh ngắn” và G3 d chưa hoàn chỉnh.	Định nghĩa công thức pixel, clip, axis, d, candidate count, tie-break, fallback.
§3.5	mask_unreliable dựa trên 3 rule nhưng chưa định nghĩa cách tính diện tích và mảnh rời.	Quy định connectivity (4/8), hole, clipping, denominator và trường warning.
§3.6	N4 chọn số cụm bằng silhouette rồi Qwen đặt tên.	Thêm cluster stability, run-confound audit, và tuyên bố chỉ là công cụ hỗ trợ người khám phá lớp.
§4	Cổng P3 top-3 hit ≥0,5 được gọi “đề xuất”.	Chốt trước khi chạy hoặc bỏ cổng; hiện chưa có cơ sở để xem 0,5 là ngưỡng đủ dùng nghiệp vụ.
§5	Unit test “pointing hit theo nhóm (ví dụ tay)” chưa xác định test oracle và edge cases.	Viết test cho polygon, nhiều vùng, uncertain, not_visible, nhóm có nhiều frame, crop overlap, point ngoài cable mask.
§6	Nêu “CVAT org đã có” nhưng không ghi version/deployment/format export.	Ghi phiên bản CVAT, task/project, export format, label schema, quyền truy cập và nơi lưu annotation.
Một điểm cần làm rõ về “chỉ dùng Qwen + SAM3”
FID nói pipeline chính chỉ dùng Qwen3-VL + SAM3, nhưng §3.4 dùng kNN và §3.6 clustering. Đây không nhất thiết vi phạm quyết định Andy #634 nếu ý nghĩa là chỉ hai mô hình học sâu chính. Tuy nhiên, nên ghi rõ:
“Chỉ dùng Qwen3-VL và SAM3 làm model inference; kNN, xử lý hình học và clustering là thuật toán phụ trợ không học giám sát.”

Nếu “chỉ Qwen + SAM3” có nghĩa nghiêm ngặt hơn, cần xin xác nhận trước khi coi kNN/clustering được phép.
6. Rủi ro license và khả năng thực thi trên RTX 2060 6 GB
FID ghi đúng rằng cần rà SAM License, nhưng cổng license phải nằm trước khi dùng trên dữ liệu khách trong pipeline chính, không chỉ trước bàn giao thương mại. Cần kiểm tra từng artefact cụ thể:
- Qwen3-VL checkpoint 2B/4B và biến thể quantization đang dùng;
- SAM3 code, checkpoint và điều khoản áp dụng;
- thư viện inference, các model phụ/weights được kéo theo;
- quyền dùng thương mại, sửa đổi, phân phối, triển khai tại khách và chuyển giao weights.
Không thể xác nhận license chỉ từ tên model. FID nên có bảng artifact / version / hash / license source / commercial status / redistribution / customer handoff / reviewer / decision.
Về GPU, FID chưa có dự toán đủ để cam kết. Trên 6 GB, các rủi ro chính là:
- Qwen 4B, nhiều crop hoặc ảnh độ phân giải lớn làm tăng VRAM và thời gian;
- SAM3 candidate masks nhiều lần trên cùng ảnh có thể tạo chi phí inference đáng kể;
- cache encoder/token/mask bank có thể làm tăng RAM/VRAM hoặc disk;
- pipeline tuần tự có thể phù hợp hơn batch lớn, nhưng cần đo peak VRAM và latency thực tế.
Bổ sung bắt buộc vào EXP: GPU model/driver, precision/quantization, image resolution, batch size, peak VRAM, RAM, thời gian/ảnh và thời gian cho một inspection run. Không nên đưa con số dự kiến thành cam kết trước khi benchmark trên máy thật.
7. Đề xuất thứ tự sửa và chạy
Tôi sẽ giữ khung P0 → P1 → P2 → P3, nhưng làm rõ các cổng:
1. Trước GPU: xác minh split/nhãn/run, lịch sử hold, license artefact, khóa code/config/prompt; định nghĩa metric và aggregation.
2. P0: audit confound AUROC; tạo diagnostic localization annotations; không gọi tập này là gold độc lập.
3. P1: chạy ablation có khả năng diễn giải; chọn detector bằng tiêu chí đa mục tiêu đã khóa, không chỉ pointing hit.
4. P2: Hydro tách dev/test rõ ràng; báo SAM prompt-conditioned quality và end-to-end localization-conditioned quality riêng.
5. P3: mở khi P1/P2 đạt điều kiện đã chốt; clustering/name chỉ là đề xuất cho người duyệt.
6. V: mở hold chỉ khi chứng minh chưa bị dùng để lựa chọn; giữ inspection_14 làm test tương lai nếu nó thực sự độc lập.
8. Phán quyết đề xuất
FID-012 v0.1: RETURN FOR REVISION — chưa APPROVED để chạy toàn bộ pipeline.
Có thể chấp thuận phần thiết kế nghiên cứu sau khi sửa P0. Không cần bỏ toàn bộ FID: hướng tổng thể có lý, và những phép thử quan trọng đã được nêu. Nhưng bản hiện tại còn có thể dẫn tới kết luận sai vì:
- AUROC 0,71 có thể bị confound theo lượt/cảnh;
- localization diagnostic không độc lập;
- cách chọn biến thể P1 chưa cân bằng AUROC, hit và false positive;
- Hydro dev/test và quy tắc SAM chưa đủ rõ;
- clustering/Qwen naming có thể biến cụm thị giác thành “tên lỗi” mà chưa có xác nhận nghiệp vụ.
5 chỉnh sửa ưu tiên nhất trước khi duyệt
1. Ghi lịch sử và trạng thái độc lập của hold/inspection_14.
2. Chốt metric pointing hit theo ảnh và theo nhóm, cùng cách xử lý uncertain/not-visible.
3. Chỉnh quy tắc chọn P1 thành tiêu chí đa mục tiêu, khóa trước khi chạy.
4. Tách Hydro DEV và TEST theo nhóm, xác định DEV20 thuộc phần nào.
5. Đặc tả kNN, SAM3 candidate selection, warning flags và fallback OBB để implementation có thể tái lập.
Nếu Andy muốn cho phép code tiến hành song song, tôi chỉ cho phép code unit-test và hạ tầng logging trên nhánh nghiên cứu, chưa cho phép tạo kết quả EXP dùng để ra quyết định cho tới khi các mục trên được chốt.