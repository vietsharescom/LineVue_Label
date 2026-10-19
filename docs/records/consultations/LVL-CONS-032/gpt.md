Phản biện kế hoạch kiểm nhãn Good / Anomaly — bước 0–3 và rubric
Kết luận điều hành
Khuyến nghị: duyệt có điều kiện; sửa giao thức trước khi chạy đợt 0 chính thức. Không cần thiết kế lại các nguyên tắc đã duyệt ở §1.3. Các điểm cần tập trung là cách lấy mẫu, phép thử hiện/ẩn nhãn gốc, cách giữ Gold độc lập, rubric khi chưa có tiêu chuẩn khách hàng, và quy tắc tạo điểm OOF.
Theo tài liệu, LineVue có 2.230 ảnh, trong đó train-fit gồm 1.283 ảnh thuộc 17 lượt quay; train-dev gồm 296 ảnh thuộc 14 lượt. Có 84 nhóm anomaly và 405 nhóm good trong train-fit. Chỉ 5/14 lượt train-dev có đủ cả hai nhãn, nên ước lượng AUROC trong lượt hiện chưa ổn định. Đây là các giới hạn thực tế cần thiết kế quanh, không phải lý do để bỏ quy trình. Pasted markdown.md

Ba quyết định quan trọng nhất:
1. Đợt 0 là pilot để kiểm tra quy trình và thời gian, không phải mẫu đủ mạnh để kết luận nhãn khách sai bao nhiêu phần trăm, hoặc nhãn gốc làm tăng tỷ lệ chuyển nhãn bao nhiêu.
2. Gold phải được rút và cách ly trước khi người duyệt tiếp tục xem ảnh. Phải tách rõ nhóm dự trữ Gold, Gold nháp, Gold v1 và nhóm đã lộ.
3. Điểm model phải được niêm phong và không ảnh hưởng đợt 0. Chấm trước hay sau đợt 0 đều có thể hợp lệ nếu cách ly được bảo đảm; tôi nghiêng về chấm sau đợt 0 để giảm rủi ro vận hành, nhưng chỉ khi việc đó không làm thay đổi dữ liệu hoặc quyết định đã khóa trước.
Các phần dưới đây giữ nguyên những nguyên tắc bạn đã duyệt và chỉ phản biện cách hiện thực. Tôi phân biệt rõ khuyến nghị phương pháp với điều đã được nghiên cứu xác nhận; những điểm chưa thể xác minh từ tài liệu sẽ được nêu là chưa có bằng chứng trực tiếp.
A. Phản biện §1.4 — bước 0–3
Hạng mục	Đánh giá	Sửa đề nghị
1a — Khóa vai trò nhóm	Đúng, nhưng cần làm rõ	Khóa vai trò theo nhóm vật lý; nhóm lẫn Good/Anomaly xếp phía anomaly để tránh nhóm ảnh lỗi lọt vào bộ nhớ Good. Gắn cờ không đồng nghĩa kết luận nhãn sai.
1b — Danh sách ảnh đã lộ	Đúng hướng, chưa đủ	Bổ sung manifest tập trung, hash ảnh, nguồn phát hiện, lý do loại và thời điểm. Nhóm đã lộ không được vào Gold; việc loại nhóm gần trùng cần quy tắc riêng, không mở rộng tùy ý sau khi thấy kết quả.
1c — Rút nhóm dự trữ Gold	Cần sửa cách ước lượng	Tách xác suất chọn nhóm và xác suất chọn ảnh trong nhóm. Giới hạn 5 ảnh/nhóm giúp giảm chi phối của nhóm lớn nhưng làm mẫu không còn tự động đại diện cho toàn bộ ảnh nếu không dùng trọng số.
Bước 0 — Rubric	Nên làm trước đợt 0	Khóa bản nháp đủ để pilot có tính nhất quán, nhưng cho phép sửa sau pilot; ghi phiên bản và thay đổi. Ảnh minh họa phải đến từ nhóm kiểm-train/dev, không từ nhóm dự trữ Gold.
Bước 2 — Đợt 0	Đúng mục tiêu pilot, chưa đủ để kiểm định nhãn gốc	50 ảnh phù hợp để tìm lỗi quy trình, đo thời gian và phát hiện vùng rubric khó. 25/25 hiện/ẩn chỉ là thử nghiệm thăm dò; không nên dùng nó làm căn cứ mạnh để kết luận hiện nhãn gốc tốt hơn hay xấu hơn.
Bước 3 — Điểm niêm phong	Đúng nguyên tắc	Khóa checkpoint, tiền xử lý, cách chia fold và mã nguồn; lưu hash đầu ra. Chỉ mở điểm sau khi đợt 0 kết thúc và rubric đã khóa. Không tạo hàng ưu tiên từ điểm trong lúc pilot.
Các yêu cầu này phù hợp với giao thức hiện tại, vốn quy định vai trò theo nhóm, Gold rút trước khi xem ảnh, pilot ngẫu nhiên và điểm model được niêm phong. Pasted markdown.md

Những sửa đổi tôi xem là bắt buộc
1. Không dùng 50 ảnh pilot để ước lượng chính xác tỷ lệ nhãn sai. Với 25 ảnh ở mỗi nhánh, nếu tỷ lệ chuyển nhãn thực tế chỉ 5%, số ca kỳ vọng mỗi nhánh chỉ là 1,25. Chênh lệch vài ca có thể làm tỷ lệ phần trăm thay đổi rất lớn. Hơn nữa, nhãn do một người không chuyên xác định theo rubric hiện tại không phải ground truth độc lập.
2. Đợt 0 không được dùng ảnh đã xem trước đó. “Ngẫu nhiên” không có nghĩa là ảnh được chọn ngẫu nhiên từ tập đã bị lộ. Cần loại nhóm đã lộ khỏi quần thể pilot nếu mục tiêu là đánh giá trải nghiệm xem mù và kiểm tra rubric mới.
3. Không được để giới hạn 5 ảnh/nhóm biến thành mẫu cấp ảnh không trọng số. Với nhóm anomaly có thể chứa tới 79 ảnh, xác suất một ảnh được chọn thấp hơn nhiều so với ảnh trong nhóm nhỏ nếu trước tiên rút nhóm rồi lấy tối đa 5 ảnh. Cần lưu xác suất chọn ở cả hai giai đoạn.
4. Tách “nhãn sai”, “khó nhìn” và “chưa rõ tiêu chuẩn”. Chúng trả lời ba câu hỏi khác nhau: ảnh có nằm sai thư mục không; ảnh có đủ rõ để đánh giá không; và khách có định nghĩa tình huống đó là lỗi hay không. Không nên cộng chúng thành một tỷ lệ duy nhất.
B. Trả lời 12 câu hỏi ở §1.7
1. Cỡ đợt 0 và phép thử hiện/ẩn nhãn gốc
Khuyến nghị: giữ 50 ảnh cho pilot quy trình, nhưng không dùng phép chia 25/25 để khẳng định có hay không có anchoring.
- Thời gian/ảnh: nếu 25 ảnh mỗi nhánh được phân bổ ngẫu nhiên độc lập, có thể so sánh thời gian trung bình hoặc trung vị và báo khoảng tin cậy. Tuy nhiên, độ nhạy của phép thử phụ thuộc vào độ biến thiên thời gian thực tế; hiện chưa có dữ liệu pilot để tính cỡ mẫu đáng tin.
- Tỷ lệ Chuyển: với 25 ảnh mỗi nhánh, nếu tỷ lệ chuyển thực tế thấp, số ca rất ít. Ví dụ, tỷ lệ 5% chỉ tương ứng kỳ vọng 1,25 ca trong mỗi nhánh. Kết quả sẽ không đủ ổn định để quyết định chính sách hiện nhãn.
- Trong-người: không nên cho cùng một người xem cùng ảnh hai lần, lần đầu hiện nhãn rồi lần sau ẩn nhãn, để so sánh trực tiếp. Người duyệt có thể nhớ ảnh và quyết định trước đó. Khoảng cách một ngày không bảo đảm loại bỏ hiệu ứng nhớ.
- Thiết kế phù hợp hơn: chia ảnh ngẫu nhiên thành hai nhóm độc lập, phân bổ cân bằng theo lượt và nhãn gốc trong phạm vi có thể. Giữ nguyên việc người duyệt không thấy điểm model. Nếu sau này muốn đánh giá trong-người, dùng ảnh khác tương đương và thứ tự ngẫu nhiên, đồng thời phân tích ảnh hưởng của thứ tự.
Nghiên cứu về thiết kế crossover nhấn mạnh ảnh hưởng của thứ tự và hiệu ứng mang sang giai đoạn sau; áp dụng ở đây là suy luận phương pháp, không phải bằng chứng trực tiếp trên người gán nhãn ảnh công nghiệp. 

PMC
+1



Nguồn: Considerations for crossover design in clinical study (2021), Korean Journal of Anesthesiology.
Mức chắc chắn: cao về việc 50 ảnh không đủ cho kết luận mạnh khi tỷ lệ chuyển thấp; trung bình về thiết kế thử nghiệm tối ưu vì chưa biết phương sai thời gian và tỷ lệ nhãn sai nền.
2. Phân tầng đợt 0 khi có 31 lượt quay
Khuyến nghị: không tạo 31 × 2 tầng cứng rồi buộc mỗi tầng phải có mẫu. Với 50 ảnh, cách đó dễ tạo ra nhiều tầng chỉ có 0–1 ảnh.
Nên làm như sau:
1. Lấy mẫu ngẫu nhiên từ nhóm kiểm-train và dev, loại các nhóm đã lộ và nhóm dự trữ Gold.
2. Phân bổ gần tỷ lệ giữa hai nhãn gốc, đồng thời ưu tiên giữ đại diện cho các lượt có đủ hai nhãn.
3. Với lượt chỉ có một nhãn, vẫn có thể lấy ảnh để đo thời gian và độ khó thao tác, nhưng không dùng chúng để ước lượng trực tiếp tỷ lệ chuyển nhãn giữa Good và Anomaly trong cùng lượt.
4. Lưu xác suất chọn từng ảnh. Nếu phân bổ không tỷ lệ, dùng trọng số nghịch đảo xác suất chọn khi ước lượng tỷ lệ toàn quần thể.
5. Nếu nhiều ảnh cùng một nhóm vật lý được lấy, tính khoảng tin cậy bằng bootstrap theo nhóm, không bootstrap từng ảnh độc lập.
Đây là một pilot phục vụ hiệu chỉnh quy trình. Không cần cố làm cho nó trở thành một khảo sát ước lượng chính xác toàn bộ tỷ lệ nhãn sai.
Nguồn: Multiple Imputation in Two-Stage Cluster Samples Using The Weighted Finite Population Bayesian Bootstrap (2017), PMC. Bài này hỗ trợ nguyên tắc xử lý lấy mẫu cụm hai giai đoạn và xác suất chọn khác nhau; cách phân tầng cụ thể trên LineVue là đề xuất thiết kế.
Mức chắc chắn: cao về xử lý cụm và trọng số; trung bình về phân bổ tối ưu với chỉ 50 ảnh.
3. Gold: 25% nhóm anomaly, 10% nhóm good, tối đa 5 ảnh/nhóm
Khuyến nghị: các tỷ lệ này có thể dùng làm điểm khởi đầu cho việc dự trữ, nhưng không thể kết luận chúng tạo ra Gold đủ mạnh nếu chưa tính số nhóm còn lại sau khi loại nhóm hiệu chỉnh và nhóm đã lộ.
Cần tách hai mục tiêu:
- Gold theo nhóm: muốn biết tỷ lệ nhóm có lỗi hoặc mức độ phổ biến của lỗi giữa các nhóm.
- Gold theo ảnh: muốn ước lượng tỷ lệ ảnh bị gắn nhãn sai.
Hai mục tiêu cần cách tính khác nhau. Khi lấy tối đa 5 ảnh mỗi nhóm, xác suất chọn ảnh phụ thuộc vào kích thước nhóm. Để ước lượng cấp ảnh không lệch, phải lưu xác suất chọn nhóm và xác suất chọn ảnh bên trong nhóm, rồi dùng trọng số thích hợp.
Ví dụ, nếu nhóm \(g\) có \(N_g\) ảnh, được chọn với xác suất \(\pi_g\), và lấy ngẫu nhiên \(m_g\) ảnh trong nhóm, xác suất chọn một ảnh trong nhóm đó là:
\[
\pi_{ig}=\pi_g\frac{m_g}{N_g}
\]

Trọng số cơ bản của ảnh là \(1/\pi_{ig}\). Không nên lấy trung bình không trọng số của tất cả ảnh Gold rồi gọi đó là tỷ lệ của toàn bộ ảnh.
Tôi không khuyến nghị tăng tỷ lệ Gold chỉ vì muốn có nhiều ảnh hơn. Trước tiên hãy chạy phép tính trên quần thể thực sau khi loại nhóm hiệu chỉnh và nhóm đã lộ; báo số nhóm và số ảnh còn lại cho từng nhãn, cùng độ chính xác dự kiến. Nếu số nhóm anomaly còn quá ít, cần công bố rõ Gold chỉ hỗ trợ kiểm tra sơ bộ.
Nguồn: Multiple Imputation in Two-Stage Cluster Samples Using The Weighted Finite Population Bayesian Bootstrap (2017), PMC.
Mức chắc chắn: cao về nguyên tắc lấy mẫu hai giai đoạn và trọng số; trung bình về tỷ lệ 25%/10% vì chưa có thống kê sau khi loại các nhóm không đủ điều kiện.
4. Danh sách ảnh đã lộ: cách làm bền hơn
Khuyến nghị: tạo một manifest tập trung thay vì duy trì nhiều danh sách rời.
Mỗi bản ghi nên có:
- image_id, hash tệp và hash ảnh đã chuẩn hóa;
- physical_group_id;
- nguồn phát hiện ảnh đã lộ;
- mã tài liệu, đường dẫn hoặc phiên xem nếu có;
- trạng thái exposed, near_duplicate_exposed hoặc unknown;
- lý do loại khỏi quần thể Gold và thời điểm ghi nhận.
Hash chính xác giúp tìm cùng tệp; perceptual hash hoặc so sánh embedding có thể hỗ trợ tìm ảnh gần trùng. Tuy nhiên, ảnh gần trùng không phải lúc nào cũng là cùng một nhóm vật lý, và ngưỡng gần trùng có thể tạo loại nhầm.
Có nên loại mọi ảnh gần trùng với ảnh đã lộ? Không nên loại tự động chỉ vì khoảng cách hash nhỏ. Nên xác định trước quy tắc: nếu gần trùng cùng đoạn cáp hoặc cùng sự kiện vật lý, loại cả nhóm khỏi Gold; nếu chỉ giống nền hoặc cấu trúc cáp, gắn cờ để xử lý theo quy tắc đã khóa.
Giới hạn “hình ghép không có mã ảnh” phải được ghi nhận là không thể xác minh đầy đủ, không nên tuyên bố danh sách ảnh đã lộ là hoàn chỉnh.
Nguồn: NIST, AI Risk Management Framework 1.0 (2023) và AI RMF Playbook — hỗ trợ nguyên tắc quản trị, truy xuất nguồn gốc và ghi nhận giới hạn; không quy định trực tiếp thuật toán hash cho ảnh đã lộ. 

NIST
+1



Mức chắc chắn: cao về manifest và truy xuất nguồn gốc; trung bình về ngưỡng gần trùng tối ưu.
5. Rubric khi khách chưa có định nghĩa lỗi
Khuyến nghị: giữ cấu trúc hiện tại, nhưng thêm trường “cơ sở quyết định” và tránh biến các ví dụ tạm thành tiêu chuẩn kỹ thuật của khách.
Một rubric thực dụng nên có:
1. Phạm vi: chỉ đánh giá phần cáp; các vật thể ngoài phạm vi không tự làm ảnh thành Anomaly.
2. Định nghĩa thao tác: dấu hiệu nào đủ rõ để xếp Anomaly, dấu hiệu nào phù hợp Good.
3. Ví dụ dương và âm: ảnh có lỗi rõ, ảnh bình thường nhưng khác ánh sáng, ảnh mờ hoặc bị che.
4. Vùng biên: sước rất nhẹ, bẩn, đổi màu, oxy hóa, dấu hiệu chỉ xuất hiện trên một đoạn cáp.
5. Quy tắc chất lượng ảnh: không nhìn rõ thì Uncertain, không ép về Good.
6. Phiên bản và nguồn quyết định: rubric_version, người duyệt, ngày, và liệu quy tắc dựa trên giả định của chủ dự án hay câu trả lời của khách.
Đặc biệt, “khác hẳn phần xung quanh” vẫn có thể mơ hồ đối với các vết tinh vi. Hãy mô tả các dấu hiệu quan sát được thay vì chỉ dùng tính từ như “rõ”, “lạ” hoặc “bất thường”.
Không có tài liệu trong nguồn hiện tại xác lập định nghĩa lỗi cáp LineVue. Vì vậy, rubric ở giai đoạn này phải được gọi là rubric vận hành tạm của dự án, không phải tiêu chuẩn nghiệm thu của khách.
Nguồn: Yonemura, Considerations and Standards for Visual Inspection Techniques (1976), NBS IR 76-1142, NIST. Đây là tài liệu nền về kiểm tra trực quan, không phải tiêu chuẩn hiện hành chuyên biệt cho loại cáp này. 

NIST
+1



Mức chắc chắn: cao về cấu trúc rubric; thấp về ngưỡng kỹ thuật cụ thể cho sước nhẹ, bẩn và oxy hóa khi chưa có tiêu chuẩn khách.
6. Viết lại bốn câu hỏi gửi khách
Khuyến nghị: dùng câu hỏi đóng, mỗi câu có cặp ảnh minh họa và cho phép chọn “chưa đủ thông tin”. Không nên hỏi khách “có tính là lỗi không?” mà không đưa ra mức độ cụ thể.
Câu 1 — Sước nhẹ
Khi bề mặt cáp có vết sước nhẹ nhưng chưa thấy sợi đứt, tưa hoặc biến dạng, cách phân loại nào đúng với tiêu chuẩn của quý công ty?
- Good
- Anomaly
- Phụ thuộc mức độ — vui lòng chọn mức tối thiểu được xem là lỗi
- Chưa đủ thông tin để quyết định
Đính kèm hai ảnh gần giống nhau: một ảnh sước nhẹ, một ảnh sước rõ hơn.

Câu 2 — Bẩn hoặc vết nhẹ
Nếu có vết bẩn hoặc vết bám trên bề mặt nhưng chưa thấy hư hại cấu trúc cáp, đó là:
- Good
- Anomaly
- Chỉ Anomaly khi vượt mức độ hoặc diện tích xác định
- Chưa đủ thông tin
Nếu chọn phụ thuộc mức độ, xin xác định yếu tố quyết định: diện tích, độ tương phản, vị trí hay khả năng ảnh hưởng đến chất lượng.

Câu 3 — Ố màu hoặc đổi màu kim loại
Nếu cáp có vùng đổi màu hoặc oxy hóa nhưng hình dạng sợi vẫn liên tục, quy tắc nào được áp dụng?
- Good
- Anomaly
- Chỉ Anomaly khi có dấu hiệu hoặc mức độ cụ thể
- Chưa đủ thông tin
Đề nghị khách đánh dấu một ảnh chấp nhận được và một ảnh không chấp nhận được, nếu có.

Câu 4 — Lỗi chỉ xuất hiện trên một phần khung
Nếu một đoạn cáp trong ảnh có lỗi nhưng phần còn lại bình thường, nhãn cấp ảnh nên là:
- Anomaly nếu bất kỳ đoạn nào có lỗi
- Anomaly chỉ khi lỗi vượt ngưỡng kích thước hoặc mức độ
- Gắn nhãn theo từng đoạn cáp, không chỉ theo ảnh
- Quy tắc khác — vui lòng mô tả

Nên hỏi thêm: “Quy tắc Good/Anomaly dùng để đánh giá chất lượng sản phẩm, quyết định bảo trì hay chỉ để sàng lọc ảnh?” Câu này quan trọng vì cùng một dấu hiệu bề mặt có thể được xử lý khác nhau theo mục đích sử dụng. Cũng cần hỏi khách có tài liệu, mẫu chuẩn hoặc người có thẩm quyền phân xử các trường hợp biên hay không.
Mức chắc chắn: cao về cách giảm mơ hồ của câu hỏi; câu trả lời đúng về mặt kỹ thuật phải đến từ khách hoặc chuyên gia được khách chỉ định.
7. Vùng biên: Uncertain hay nhãn mức độ riêng?
Khuyến nghị: trong giai đoạn kiểm nhãn này, giữ ba quyết định chính Good / Anomaly / Uncertain; bổ sung thẻ mô tả mức độ quan sát được mà không tự tạo lớp sản phẩm mới.
Ví dụ:
- Quyết định: Uncertain
- Lý do: chưa rõ tiêu chuẩn
- Thẻ phụ: sước nhẹ
- Mô tả: “Có vết sáng mảnh trên bề mặt, chưa thấy đứt sợi.”
Cách này giữ được thông tin để hỏi khách về sau mà không buộc người duyệt tự định nghĩa “lỗi nhẹ” như một lớp chính thức.
Không nên coi Uncertain là một nhãn có thể bỏ qua vô hạn. Trần 25% trong tài liệu nên được dùng như ngưỡng kích hoạt xem lại rubric, không phải mục tiêu cần ép xuống bằng cách gán các ca mơ hồ thành Good hoặc Anomaly. Pasted markdown.md

Nếu sau này khách xác nhận mức độ 0–3, có thể thêm trường ordinal riêng. Nhưng chưa nên thay đổi nhãn chính trước khi có định nghĩa khách hàng.
Nguồn: NIST AI RMF 1.0 (2023), khung quản trị rủi ro AI, hỗ trợ việc ghi nhận bất định và giới hạn hệ thống; không quy định số lớp Uncertain cụ thể.
Mức chắc chắn: cao về việc giữ lại thông tin vùng biên; trung bình về ngưỡng Uncertain 25%, vốn là quy tắc vận hành nội bộ cần được hiệu chỉnh từ pilot.
8. Kiểm soát chất lượng khi chỉ có một người duyệt
Khuyến nghị: kết hợp tự xem lại sau thời gian cách quãng, ảnh lặp ẩn danh và theo dõi xu hướng theo thứ tự; không coi bất kỳ biện pháp nào là thay thế cho người phân xử độc lập.
Tôi đề nghị:
- Giữ việc xem lại 15% sau ít nhất một ngày như thiết kế hiện tại.
- Chèn một số ảnh lặp ẩn danh trong đợt làm việc để kiểm tra nhất quán ngắn hạn.
- Chia phiên làm việc thành các khối vừa sức, ghi thời gian nghỉ và số ảnh liên tục đã xem.
- Theo dõi tỷ lệ Good/Anomaly/Uncertain, thời gian/ảnh và tỷ lệ đổi nhãn theo thứ tự xem. Nếu tỷ lệ thay đổi mạnh về cuối phiên, xem xét mệt mỏi hoặc trôi tiêu chuẩn.
- Tách độ nhất quán nội-người khỏi độ chính xác. Một người có thể nhất quán nhưng vẫn áp dụng sai tiêu chuẩn của khách.
Về cỡ mẫu: không có một con số cố định đủ bảo đảm khoảng tin cậy hữu ích cho mọi bài toán. Độ chính xác của Cohen’s kappa phụ thuộc vào tỷ lệ từng nhãn, mức đồng thuận và số quan sát độc lập. Với các ca lỗi hiếm, mẫu nhỏ thường tạo khoảng tin cậy rộng. 

PubMed
+1



Nguồn:
- Sim & Wright, The Kappa Statistic in Reliability Studies: Use, Interpretation, and Sample Size Requirements (2005), PubMed.
- Bujang & Baharum? Không dùng làm căn cứ ở đây; nên xác định cỡ mẫu từ độ rộng khoảng tin cậy mong muốn và tỷ lệ nhãn dự kiến thay vì áp dụng quy tắc số mẫu cứng.
Mức chắc chắn: cao về việc tách nhất quán khỏi chính xác; trung bình về tỷ lệ 15% và số ảnh lặp tối ưu. Tỷ lệ 15% là lựa chọn vận hành, không phải hằng số khoa học.
9. CVAT: ẩn nhãn gốc và đo giây/ảnh
Khuyến nghị: trước khi chạy, tạo một task thử nghiệm và xác nhận trực tiếp rằng người duyệt không thể suy ra nhãn gốc từ giao diện, tên tệp, thuộc tính, màu sắc, thứ tự hoặc metadata.
Các điểm cần kiểm tra:
- Dùng mã ảnh trung tính, không đưa good hoặc anomaly vào tên task/ảnh.
- Tách dữ liệu hiện và ẩn nhãn bằng manifest ngoài giao diện; không để nhãn gốc xuất hiện trong attributes hay đường dẫn.
- Xáo thứ tự bằng seed cố định; lưu thứ tự đã trình bày để có thể tái lập.
- Bắt buộc lý do cho Uncertain và các trường hợp chuyển nhãn theo quy tắc đã duyệt.
- Kiểm tra polygon bắt buộc đối với ảnh được quyết định là Anomaly, nhưng cho phép lưu nhiều polygon nếu có nhiều vùng lỗi.
- Đo thời gian qua log sự kiện nếu phiên bản CVAT triển khai cung cấp dữ liệu cần thiết; đối chiếu với một mẫu nhỏ bằng đồng hồ độc lập trước khi tin vào số giây/ảnh.
CVAT có trang Analytics hiển thị working time theo mili giây, cùng thời điểm bắt đầu/kết thúc sự kiện; tuy nhiên phải kiểm tra đúng phiên bản triển khai và định nghĩa thời gian đang được ghi. Không mặc định mọi khoảng thời gian đó đều là thời gian nhìn ảnh tích cực. 

CVAT
+1



Nguồn: CVAT Analytics và CVAT API/SDK examples.
Mức chắc chắn: cao về việc phải kiểm tra log và tránh rò nhãn qua metadata; trung bình về độ chính xác thời gian vì phụ thuộc phiên bản và cấu hình thực tế.
10. OOF K = 5 theo nhóm: chia fold thế nào và có cần chấm lại?
Khuyến nghị: chia fold theo nhóm vật lý trước, rồi cố gắng cân bằng theo lượt và nhãn gốc; không ép mọi lượt phải có đủ hai nhãn nếu dữ liệu không có.
Với mỗi ảnh được chấm:
- Bộ nhớ Good của fold đó không được chứa nhóm vật lý của ảnh.
- Nhóm Gold và nhóm hiệu chỉnh không được vào bộ nhớ.
- Nếu fold không có đủ ảnh Good tham chiếu phù hợp, trả về “không có điểm” theo quy tắc đã duyệt; không fallback sang in-sample.
- Ghi lại các lượt không có đủ cả hai nhãn để tránh diễn giải AUROC trong lượt trên một mẫu con quá nhỏ như kết quả tổng quát.
Có nên chấm lại sau khi bộ nhớ Good được kiểm? Có thể chạy một phiên bản điểm mới sau khi kiểm nhãn, nhưng đó phải là một phiên bản pipeline mới với checkpoint, bộ nhớ, hash và thời điểm khác. Không được ghi đè điểm cũ hoặc trộn điểm cũ và mới trong cùng một hàng ưu tiên mà không đánh dấu nguồn.
Về ảnh lỗi lẫn trong bộ nhớ Good: rủi ro này là có cơ sở. Các phương pháp memory-bank xây dựng biểu diễn bình thường từ mẫu Good; nếu mẫu tham chiếu có lỗi, những đặc trưng lỗi có thể bị xem như bình thường và làm giảm khả năng phát hiện. Nghiên cứu gần đây về bộ tham chiếu bị nhiễm cũng phân tích trực tiếp rủi ro đó. 

Springer Nature Link
+2



Nguồn:
- A Survey of Deep Learning for Industrial Visual Anomaly Detection (2025), Springer.
- Latent Outlier Exposure for Anomaly Detection with Contaminated Data (Qiu et al., ICML 2022), PMLR.
Mức chắc chắn: cao về nguyên tắc nhóm phải được giữ cùng fold và nguy cơ nhiễm bộ nhớ; trung bình về việc nên chấm lại ngay sau đợt 1 vì còn phụ thuộc mục tiêu của từng phiên bản điểm.
11. Niêm phong điểm: trước hay sau đợt 0?
Khuyến nghị: ưu tiên chấm sau khi đợt 0 hoàn tất, nhưng chỉ khi checkpoint, tiền xử lý, chia fold và quy tắc chấm đã khóa trước đó.
Lý do không phải vì chấm sau tạo ra điểm chính xác hơn. Cả hai thứ tự đều hợp lệ về mặt phương pháp nếu người duyệt không thể nhìn thấy điểm và việc chạy model không ảnh hưởng đến chọn ảnh pilot. Chấm sau có lợi thế vận hành: ít nguy cơ vô tình mở bảng điểm hoặc tạo hàng ưu tiên trong khi rubric còn đang được hoàn thiện.
Tuy nhiên, cần phân biệt:
- Khóa cấu hình model: phải làm trước đợt 0.
- Tính điểm: có thể làm sau đợt 0.
- Mở điểm và tạo hàng ưu tiên: chỉ sau khi pilot hoàn tất, rubric khóa và điều kiện bắt đầu đợt 1 được ghi nhận.
Để chứng minh niêm phong:
1. Lưu hash của manifest, cấu hình, checkpoint và mã nguồn.
2. Lưu hash của file điểm đầu ra sau khi chấm.
3. Ghi nhật ký thời gian, tài khoản hoặc tiến trình tạo file.
4. Tách quyền đọc file điểm khỏi giao diện người duyệt; nếu chỉ có một người và không có hệ thống phân quyền độc lập, ghi rõ đây là kiểm soát quy trình chứ không phải bằng chứng chống truy cập tuyệt đối.
5. Không sửa file điểm; nếu phải chạy lại, tạo phiên bản mới.
Nguồn: NIST, AI Risk Management Framework 1.0 (2023), NIST, hỗ trợ quản trị, tài liệu hóa và truy xuất nguồn gốc; không quy định bắt buộc thời điểm chạy model.
Mức chắc chắn: cao về việc khóa cấu hình và lưu bằng chứng; trung bình về thứ tự chạy trước/sau vì đây chủ yếu là quyết định giảm rủi ro vận hành.
12. Nhóm lẫn nhãn, ảnh Good có vết lỗi và thứ tự các bước
Khuyến nghị: giữ các nhóm đã lộ ngoài quần thể Gold, nhưng không bỏ chúng khỏi quy trình kiểm nhãn. Có thể đưa chúng vào một hàng kiểm tra có mục tiêu riêng, tách khỏi mẫu ngẫu nhiên.
Điều này giải quyết hai mục tiêu khác nhau:
- Mẫu ngẫu nhiên: ước lượng tỷ lệ nhãn sai và các ca biên trong quần thể xác định trước.
- Hàng có mục tiêu: xử lý các nhóm đã có dấu hiệu đáng nghi hoặc đã được người xem nhận ra.
Không được gộp tỷ lệ chuyển nhãn của hàng có mục tiêu vào ước lượng tỷ lệ nhãn sai của mẫu ngẫu nhiên nếu không có thiết kế trọng số phù hợp. Những ảnh này đã được chọn vì có thông tin trước đó nên không còn đại diện ngẫu nhiên.
Thứ tự đề nghị
Tôi đề xuất điều chỉnh thứ tự vận hành như sau:
1

Khóa phạm vi dữ liệu và vai trò nhóm
Xác minh tập khóa bị chặn; khóa nhóm, nhóm hiệu chỉnh, dev và tập dự trữ Gold trước khi xem thêm ảnh.



2

Lập manifest ảnh đã lộ
Thực hiện trước khi rút Gold; mọi nhóm đã lộ bị loại khỏi quần thể Gold.



3

Rút và khóa nhóm dự trữ Gold
Tính lại số nhóm/ảnh sau khi loại nhóm hiệu chỉnh và nhóm đã lộ; lưu seed, xác suất chọn và hash.



4

Soạn rubric v0 và khóa giao thức pilot
Chỉ dùng ảnh kiểm-train/dev; không dùng ảnh thuộc nhóm dự trữ Gold.



5

Chạy đợt 0 mù
50 ảnh ngẫu nhiên; phép thử hiện/ẩn nhãn gốc được coi là thăm dò; đo thời gian, lý do và các ca khó.



6

Sửa và khóa rubric v1
Ghi rõ thay đổi từ rubric v0, các câu hỏi cần khách trả lời và các trường hợp vẫn chưa có tiêu chuẩn.



7

Chấm model và niêm phong điểm
Chạy OOF, kiểm tra đủ ảnh hoặc lý do không có điểm, tạo hash; không mở điểm trước khi hoàn tất pilot.



Tôi không khuyến nghị chấm điểm song song rồi đưa một phần kết quả cho người duyệt pilot. Chấm song song về mặt tính toán có thể tiết kiệm thời gian, nhưng không đem lại lợi ích đủ lớn để đánh đổi rủi ro lộ thứ tự ưu tiên hoặc làm thay đổi cách người duyệt xem ảnh.
Nguồn: Qiu et al., Latent Outlier Exposure for Anomaly Detection with Contaminated Data (ICML 2022), PMLR; NIST AI RMF 1.0 (2023), NIST. Đây là cơ sở cho việc quản lý dữ liệu nhiễm và giữ quy trình truy xuất được, không phải bằng chứng trực tiếp rằng một thứ tự duy nhất là tối ưu.
Mức chắc chắn: cao về việc tách mẫu ngẫu nhiên khỏi hàng kiểm tra có mục tiêu; cao về việc không cho điểm model tác động đợt 0; trung bình về thứ tự tối ưu giữa bước rút Gold và các thao tác chuẩn bị khác, miễn là Gold được khóa trước khi ảnh được xem.

C. Checklist trước khi chạy
Điều kiện sẵn sàng
0/10

[ ] P0
 — Tập khóa được chặn bằng code và có nhật ký; không chỉ dựa vào cam kết vận hành.
[ ] P0
 — Bảng vai trò theo nhóm được khóa trước khi xem ảnh; nhóm lẫn nhãn không bị coi là ground truth.
[ ] P0
 — Gold được rút sau khi loại nhóm hiệu chỉnh và nhóm đã lộ; không có giao với bộ nhớ Good, dev hoặc tập khóa.
[ ] P0
 — Xác suất chọn nhóm và ảnh được lưu để tính ước lượng có trọng số.
[ ] P0
 — Rubric v0 và hướng dẫn pilot được khóa trước khi bắt đầu đợt 0.
[ ] P1
 — Phép thử 25/25 được ghi rõ là thăm dò; không dùng để kết luận mạnh về anchoring.
[ ] P1
 — CVAT được kiểm tra để không lộ nhãn gốc qua tên file, thuộc tính, metadata hoặc thứ tự.
[ ] P1
 — Định nghĩa thời gian/ảnh được kiểm tra với log CVAT trên phiên bản thực tế.
[ ] P1
 — Cấu hình OOF, checkpoint, tiền xử lý, fold và quy tắc không có điểm được khóa trước khi chấm.
[ ] P1
 — Nhóm đã lộ được chuyển sang hàng kiểm tra có mục tiêu riêng, không gộp vào mẫu ngẫu nhiên.
 Sao chép checklist
Khuyến nghị cuối
Duyệt có điều kiện để triển khai bước 0–3, sau khi sửa các điểm P0. Giữ nguyên nguyên tắc máy chỉ xếp hàng, người quyết; nhãn gốc bất biến; Gold độc lập; điểm model niêm phong; và nhóm vật lý là đơn vị tránh rò rỉ. Thứ tự làm nên là: khóa vai trò và tập bị chặn → lập danh sách ảnh đã lộ → rút Gold → khóa rubric v0 → chạy pilot mù 50 ảnh → cập nhật và khóa rubric v1 → chấm OOF và niêm phong điểm. Xem phép thử hiện/ẩn là thăm dò, không phải kiểm định có đủ lực thống kê; dùng trọng số nếu cần ước lượng tỷ lệ nhãn sai cấp ảnh từ mẫu cụm; và tách các nhóm đã lộ sang hàng kiểm tra có mục tiêu để không làm sai lệch mẫu ngẫu nhiên.
Cuối cùng, do LineVue chưa có định nghĩa lỗi chính thức và chỉ có một người duyệt không chuyên, kết quả giai đoạn này nên được gọi là nhãn đã rà soát theo rubric nội bộ phiên bản v1, không gọi là ground truth chuyên gia hoặc xác nhận tiêu chuẩn khách hàng.