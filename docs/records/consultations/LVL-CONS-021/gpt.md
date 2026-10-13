Tư vấn quy trình kiểm thử CVAT cho LineVue_Label
Tôi sẽ xem CVAT không chỉ là công cụ để sửa box và mask, mà là một mắt xích cần được kiểm thử bằng dữ liệu và thời gian thực tế trong toàn bộ quy trình LineVue_Label:
VLM tạo nháp → SAM 3 tạo mask → CVAT cho người kiểm tra, sửa và bổ sung → kiểm định nhãn → quyết định đã đủ dữ liệu để train Stage 2 hay chưa.
Theo tài liệu LVL-CONS-021 v0.1, hiện dự án mới thử nghiệm trên bộ dữ liệu công khai hydro_sim; CVAT chưa cài, chỉ có một người gán nhãn, và chất lượng nháp Qwen đang thấp. Vì vậy, tôi khuyến nghị chưa xây dựng tự động hóa CVAT quá sâu trước khi chứng minh được nháp thực sự giảm công sức. Nên kiểm thử từng bước, có đường cơ sở để so sánh và bảo vệ riêng GOLD/TEST. LVL-CONS-021_20261012_FID006_REQUEST.md

1. Thiết kế thử nghiệm nên có những nhánh nào?
Một tập ảnh TRAIN được chọn có kiểm soát
Chia theo lỗi vật lý / đơn vị độc lập, không lấy ngẫu nhiên các khung liền kề


Nhánh A
Gán từ đầu
Người dùng tạo nhãn trong CVAT mà không xem nháp của VLM/SAM 3.

Đo thời gian, số thao tác, số lỗi và chất lượng nhãn cuối.


Nhánh B
Sửa nháp
Người dùng kiểm tra, xóa, vẽ thêm và chỉnh box/mask trong CVAT.

Đo cùng các chỉ số của nhánh A, cộng thêm mức nháp được chấp nhận.



Đầu ra bắt buộc của cả hai nhánh
Nhãn cuối qua cùng một bộ kiểm định; log thời gian và thao tác; nguồn gốc nhãn; lỗi bỏ sót; kết quả theo từng lớp.


Điểm quan trọng: đừng chỉ hỏi “nháp có IoU tốt không?”. Câu hỏi kinh doanh thực sự là với chất lượng nhãn cuối tương đương, nháp có giảm thời gian và công sức của người gán nhãn không?
2. Trước tiên, xác định đúng vấn đề của nháp hiện tại
Số liệu trong LVL-CONS-021 cho thấy nháp hiện chưa đủ tốt để mặc định tin cậy:
Chỉ số trên GOLD	Qwen3-VL-2B	Qwen3-VL-4B
F1 box @ IoU 0,3	33,3	30,5
Box đúng	211	179
Box thừa	561	501
Box sót	283	315
Recall lỗi dài/mảnh	0–5%	0–5%
Nguồn: số liệu được ghi trong tài liệu dự án; đây là kết quả đo trên bộ dữ liệu mô phỏng, không phải kết quả đã xác nhận cho dữ liệu khách hàng. LVL-CONS-021_20261012_FID006_REQUEST.md

Từ đây có ba việc cần tách biệt:
- Chất lượng VLM: có tìm đúng đối tượng và đúng lớp không?
- Chất lượng SAM 3: mask có theo sát hình học của lỗi hay không?
- Hiệu quả CVAT: dù nháp chưa tốt, người dùng có hoàn thành nhãn cuối nhanh hơn mà không làm giảm chất lượng không?
Không nên gộp ba câu hỏi này thành một điểm số. Một mask đẹp không thể bù cho lỗi bị bỏ sót hoàn toàn; ngược lại, một nháp box chưa đẹp vẫn có thể hữu ích nếu chỉnh sửa nhanh hơn vẽ từ đầu.
3. Q1 — Đo công sửa nháp bằng chỉ số tự động
Tôi đồng ý dùng số box cần xóa, vẽ thêm, chỉnh sửa và IoU nháp–nhãn chuẩn. Tuy nhiên, đây chỉ là ước lượng khối lượng công việc, chưa phải phép đo thời gian lao động.
3.1. Định nghĩa thao tác theo từng đối tượng

Xóa (DELETE)
Nháp tạo ra đối tượng không tồn tại hoặc gán sai đến mức phải bỏ đối tượng đó. Một box thừa không nên tự động tính thành một thao tác xóa nếu nó được ghép nhầm với một đối tượng chuẩn khác.




Vẽ thêm (ADD)
Đối tượng chuẩn chưa có nháp tương ứng. Đây là lỗi recall, có thể đặc biệt tốn công với lỗi dài, mảnh hoặc khó quan sát.




Chỉnh sửa (EDIT)
Đối tượng có tương ứng nhưng vị trí, kích thước, góc, lớp hoặc mask sai. Tách riêng chỉnh box, chỉnh mask, đổi lớp và chỉnh OBB nếu có thể.




Chấp nhận (ACCEPT)
Nháp đạt tiêu chuẩn mà không cần sửa. Ghi riêng box và mask; không mặc định box tốt nghĩa là mask tốt.



Các loại thao tác phải được xác định trước khi chạy thử, nếu không kết quả giữa hai nhánh sẽ không so sánh được.
3.2. Ngưỡng IoU 0,3 và 0,9 nên được dùng thế nào?
Tôi đề xuất giữ hai ngưỡng này trong phân tích ban đầu, nhưng không dùng IoU đơn lẻ làm định nghĩa cuối cùng của thao tác.
IoU nháp–chuẩn	Cách diễn giải đề xuất
Không có cặp khớp	Ứng viên ADD hoặc DELETE; cần matching và kiểm tra lớp
Dưới 0,3	Nháp lệch nhiều; thường cần sửa lớn hoặc vẽ lại
0,3 đến dưới 0,9	Đối tượng đã được tìm thấy nhưng có thể cần chỉnh
Từ 0,9 trở lên	Ứng viên chấp nhận; chỉ được tính ACCEPT nếu lớp và hình học đều đạt quy tắc
Các vùng trên là nhóm phân tích thử nghiệm, không phải chuẩn chất lượng phổ quát.
Với lỗi dài và mảnh, IoU có thể thấp dù sai lệch hình học trông nhỏ; với lỗi nhỏ, dịch chuyển vài pixel có thể làm IoU thay đổi mạnh. Vì vậy, phải báo cáo theo lớp và loại hình học, không chỉ báo cáo trung bình toàn bộ.
Cần thêm các chỉ số:
- Box: số thao tác sửa, IoU box, lỗi lớp, số đối tượng bỏ sót và số box thừa.
- Mask: IoU mask, tỷ lệ mask cần sửa, số thành phần rời rạc, thời gian chỉnh mask.
- OBB: sai lệch tâm, chiều dài/rộng, góc và IoU OBB; không dùng riêng IoU để chẩn đoán nguyên nhân.
- Toàn quy trình: thời gian đến khi hoàn thành nhãn đạt chuẩn, tính cả việc xem ảnh, phát hiện đối tượng bị bỏ sót và kiểm tra cuối.
Nếu dùng thuật toán Hungarian để ghép nháp với nhãn chuẩn, phải áp dụng cùng quy tắc matching cho cả hai nhánh. Một box chuẩn chỉ được ghép với tối đa một nháp. Các đối tượng còn lại được tính là ADD hoặc DELETE theo phía tương ứng.
3.3. Mô hình chi phí sửa nên xây dựng
Thay vì chỉ đếm thao tác, nên đo trực tiếp thời gian và sau đó xây mô hình giải thích chi phí:
\[
T_{\text{tổng}} =
T_{\text{mở/xem ảnh}}+
T_{\text{kiểm tra}}+
T_{\text{ADD}}+
T_{\text{DELETE}}+
T_{\text{EDIT}}+
T_{\text{kiểm định}}
\]

Mỗi loại thao tác có thể tách thành thời gian thực đo. Sau khi có dữ liệu, mới xem số lần thao tác có dự đoán được thời gian hay không. Không nên gán sẵn một trọng số kiểu “một lần sửa mask bằng năm lần sửa box” nếu chưa đo.
Kết luận Q1: giữ số thao tác và IoU làm chỉ số chẩn đoán; lấy thời gian hoàn tất nhãn đạt chuẩn làm chỉ số hiệu quả chính. Độ tin cậy: cao về nguyên tắc đo lường; chưa đủ dữ liệu để xác định ngưỡng tối ưu cho hydro_sim.
4. Q2 — Thử nghiệm thời gian khi chỉ có một người gán nhãn
Thiết kế “sửa nháp so với gán từ đầu, đảo thứ tự” là hướng đúng, nhưng không nên cho rằng đảo thứ tự đã loại bỏ được hiệu ứng nhớ ảnh.
4.1. Cách chia ảnh
Có ba lựa chọn:
- Cùng ảnh, làm hai lần: kiểm soát độ khó tốt, nhưng lần thứ hai có lợi thế nhớ vị trí lỗi và cách gán.
- Hai ảnh khác nhau, chọn ngẫu nhiên: tránh nhớ ảnh, nhưng độ khó khác nhau có thể làm sai kết luận.
- Hai nhóm ảnh được ghép cặp theo độ khó, sau đó phân ngẫu nhiên vào hai nhánh: lựa chọn tôi khuyên dùng cho thử nghiệm chính.
Ghép cặp dựa trên những đặc tính đã biết trước khi đo: lớp lỗi, kích thước tương đối, độ mảnh, số đối tượng, mức che khuất và chất lượng ảnh. Với dữ liệu video, các ảnh thuộc cùng lỗi vật lý phải nằm cùng một nhánh trong phép so sánh chính để tránh việc gần như cùng một lỗi xuất hiện cả ở nhánh A lẫn B.
Nếu muốn đánh giá hiệu ứng học giao diện, có thể làm thêm một thử nghiệm nhỏ cho cùng người dùng thực hiện cả hai phương pháp trên những nhóm ảnh khác nhau. Ghi rõ đây là thử nghiệm crossover và có thể bị ảnh hưởng bởi học tập, mệt mỏi và kinh nghiệm tích lũy.
4.2. Cỡ mẫu
Tôi không khuyên chốt một con số lớn tùy ý trước khi có độ biến thiên của thời gian.
Dùng 20 ảnh theo kế hoạch hiện tại để kiểm tra:
- CVAT có nhập và xuất đúng dữ liệu không?
- Quy trình người dùng có hiểu được không?
- Các thao tác có được ghi nhận không?
- Những lỗi bỏ sót nào chưa có trong bảng kiểm?
Không dùng riêng 20 ảnh thử nghiệm để tuyên bố nháp tiết kiệm thời gian trên toàn bộ dự án.
Sau pilot, tính chênh lệch thời gian theo cặp hoặc theo đơn vị độc lập. Cỡ mẫu chính thức nên dựa trên độ biến thiên quan sát được, mức tiết kiệm tối thiểu có ý nghĩa thực tế và độ bất định mà bạn chấp nhận. Với dữ liệu có cụm theo lỗi vật lý/video, không coi hàng chục khung gần trùng là hàng chục quan sát độc lập.
4.3. Những thiên lệch phải ghi nhận
Thiên lệch	Biện pháp
Người gán nhãn đã quen một nhánh	Huấn luyện giao diện trước; đảo thứ tự giữa các nhóm ảnh
Nhánh có nhiều ảnh dễ hơn	Ghép cặp theo lớp và độ khó; phân ngẫu nhiên
Nháp làm người dùng tin vào kết quả sai	Đo lỗi bỏ sót và nhãn sai sau kiểm định độc lập với nháp
Người dùng mệt dần	Chia phiên làm việc, ghi thời điểm và thời lượng nghỉ
Biết mình đang thử phương pháp nào	Không thể loại bỏ hoàn toàn với một người; công khai đây là hạn chế
Đo thời gian không đồng nhất	Định nghĩa trước thời điểm bắt đầu, kết thúc, thời gian nghỉ và xử lý gián đoạn
Báo cáo nên có thời gian trung vị mỗi ảnh, phân bố thời gian, thời gian theo lớp, chênh lệch giữa hai nhánh và số lỗi cuối cùng. Không chỉ báo cáo một tỷ lệ phần trăm tiết kiệm.
Kết luận Q2: dùng pilot 20 ảnh để hoàn thiện phép đo; sau đó làm thử nghiệm so sánh có ghép cặp. Độ tin cậy: cao về thiết kế; cỡ mẫu cuối cùng chưa thể xác định khi chưa có số liệu thời gian.
5. Q3 — Lấy lô ảnh từ video như thế nào?
Đây là một trong những điểm dễ làm sai kết quả kiểm thử nhất của hydro_sim.
Ảnh liên tiếp trong video thường rất giống nhau. Nếu một lô có nhiều khung của cùng một lỗi vật lý, bạn có thể thấy thời gian trung bình thấp vì lỗi đã quen thuộc, nhưng kết quả không đại diện cho một lô ảnh mới từ khách hàng.
5.1. Quy tắc lấy mẫu tôi đề xuất
1. Chia theo đơn vị độc lập trước. Dùng mã lỗi vật lý; nếu không có metadata, dùng video hoặc lượt kiểm tra làm đơn vị thay thế và ghi rõ mức độ tin cậy.
2. Chọn đơn vị trước, chọn khung sau. Không lấy một số lượng cố định khung liền nhau rồi coi mỗi khung là một mẫu độc lập.
3. Lấy cả ảnh có lỗi lẫn ảnh sạch. Ảnh sạch giúp đo thời gian xác nhận không có lỗi và khả năng nháp tạo box giả. Không được chỉ kiểm thử trên ảnh đã có đối tượng.
4. Giữ phân bố lớp và độ khó. Bao gồm lỗi dài/mảnh, lỗi lớn, lỗi nhỏ, nhiều lỗi trong một ảnh và ảnh có chất lượng thấp.
5. Tách mẫu phát triển khỏi mẫu kiểm thử chính. Dùng pilot để hoàn thiện quy trình; không liên tục sửa pipeline theo kết quả của cùng một tập rồi coi kết quả cuối là đánh giá độc lập.
5.2. Có nên khử gần-trùng không?
Có, nhưng không nên xóa gần-trùng một cách máy móc. Trong vận hành thực tế, nhiều khung gần nhau có thể xuất hiện và cũng tạo ra chi phí kiểm tra thực sự.
Tôi đề xuất hai bộ kết quả:
- Bộ đánh giá theo đơn vị độc lập: mỗi lỗi vật lý đóng góp có kiểm soát, dùng cho so sánh phương pháp.
- Bộ mô phỏng lô vận hành: giữ phân bố khung và ảnh sạch gần với quy trình khách hàng, dùng để ước lượng công việc thực tế.
Nếu chưa có dữ liệu khách hàng, không thể khẳng định tỷ lệ ảnh sạch tối ưu. Hãy báo cáo tỷ lệ ảnh sạch thực tế trong hydro_sim và xem các tỷ lệ khác nhau như phân tích độ nhạy, không tuyên bố tỷ lệ nào đại diện cho khách hàng.
Kết luận Q3: chọn mẫu theo đơn vị độc lập, sau đó lấy khung; tách đánh giá chất lượng khỏi mô phỏng khối lượng công việc. Độ tin cậy: cao về nguyên tắc; tỷ lệ ảnh sạch và khoảng cách khung cần được đo từ dữ liệu thực tế.
6. Q4 — Chặn rò rỉ GOLD và TEST
Chia dữ liệu và hash nội dung ảnh là cần thiết, nhưng hash ảnh chính xác không đủ để phát hiện mọi dạng rò rỉ.
Hai khung từ cùng một lỗi có thể khác pixel nhưng gần như cùng nội dung. Ngược lại, một ảnh được resize hoặc nén lại cũng có thể mang hash khác.
Những đường rò phải kiểm tra
Nguy cơ	Cách kiểm soát
Cùng lỗi vật lý xuất hiện ở nhiều tập	Chia theo đơn vị độc lập; dùng vùng đệm khung như quy định FID-009
Ảnh trùng chính xác	Hash nội dung ảnh chuẩn hóa theo quy tắc cố định
Ảnh gần-trùng	Perceptual hash hoặc embedding như công cụ cảnh báo, không thay thế metadata đơn vị
Nhãn GOLD được đưa vào dữ liệu huấn luyện	Kiểm tra nguồn nhãn và tập hợp image/unit ID trước mỗi batch
Sửa prompt theo kết quả GOLD	Ghi phiên bản prompt; thay đổi sau khi xem GOLD phải được đánh dấu là phát triển thích ứng
Kết quả TEST ảnh hưởng pipeline	Ghi phiên bản model/prompt trước lần đánh giá; thay đổi theo TEST làm mất tính độc lập của đánh giá sau đó
Nhãn khách hàng bị trộn giữa dự án	Mỗi dự án có namespace, manifest và kho nhãn riêng
Đặc biệt, nếu người dùng sửa nhãn TRAIN trong CVAT rồi lấy những nhãn đó để chỉnh prompt, đây không tự động là rò rỉ GOLD. Nhưng nếu nhãn sửa được tạo từ GOLD hoặc TEST, hoặc quyết định pipeline được điều chỉnh dựa trên kết quả các tập này, thì tính độc lập của đánh giá bị ảnh hưởng.
Tôi khuyên bổ sung một kiểm tra tự động trước khi tạo mỗi batch:
- Không có unit_id nào xuất hiện ở nhiều vai trò dữ liệu.
- Không có ảnh GOLD/TEST trong đầu vào Stage 1.
- Mọi nhãn xuất đều có project_id, image_id, unit_id, split_role và nguồn nhãn.
- Lưu hash manifest, phiên bản pipeline và thời điểm tạo batch.
Các quy tắc chia tập đã được quyết định trong FID-009 nên được thực thi bằng kiểm tra tự động, không chỉ dựa vào việc người dùng nhớ quy trình. 
Kết luận Q4: hash là một lớp bảo vệ, không phải bằng chứng duy nhất. Độ tin cậy: cao.
7. Q5 — Lớp YES và NO xuất hiện trên cùng ảnh
Tôi khuyên giữ tất cả lớp trong cùng một task CVAT theo ảnh, nhưng phải có quy tắc kiểm tra rõ ràng cho từng lớp.
Ví dụ, trên một ảnh có lớp deposit là YES và long_scratch là NO:
- deposit: hiển thị nháp nếu pipeline được bật cho lớp này; người dùng kiểm tra và sửa.
- long_scratch: không có nháp không có nghĩa là ảnh không có lỗi; người dùng vẫn phải chủ động kiểm tra và vẽ từ đầu.
- Các lớp NO khác cũng phải được kiểm tra, dù ảnh đã có nhiều box nháp.
Nguy cơ lớn nhất là người gán nhãn nhìn thấy nháp rồi mặc định ảnh đã được xử lý đầy đủ. Đó là lỗi quy trình, không chỉ là lỗi model.
Cách giảm rủi ro
1. Hiển thị danh sách lớp cần kiểm tra ngay trong hướng dẫn task.
2. Có trạng thái hoàn tất theo lớp, chẳng hạn checked_yes_class và checked_no_class.
3. Không cho batch hoàn tất nếu còn lớp bắt buộc chưa được xác nhận.
4. Lưu riêng no_object_confirmed với not_reviewed; hai trạng thái này không được đồng nhất.
5. Trong pilot, cố ý chọn ảnh có nhiều lớp YES/NO để kiểm tra người dùng có bỏ sót lớp không.
Tôi chỉ tách task theo lớp nếu thử nghiệm cho thấy giao diện chung khiến người dùng bỏ sót nhiều hơn, hoặc nếu workflow cần phân công, quyền truy cập hay tiêu chuẩn kiểm định khác nhau. Tách task ngay từ đầu dễ làm tăng thao tác và gây khó khăn khi hợp nhất nhãn.
Kết luận Q5: một task chung, kiểm tra hoàn tất theo lớp. Độ tin cậy: cao về thiết kế; cần xác nhận bằng thử nghiệm usability.
8. Q6 — CVAT khứ hồi box + mask + OBB + điểm
Đây là điểm cần thử bằng file thực tế trước khi chạy pilot đầy đủ.
Theo tài liệu chính thức của CVAT, định dạng CVAT for images 1.1 hỗ trợ box, OBB, polygon, point, mask và attributes. COCO 1.0 hỗ trợ box, OBB, polygon, mask và attributes. Tuy nhiên, danh sách hỗ trợ định dạng không tự chứng minh pipeline chuyển đổi của LineVue_Label giữ nguyên mọi chi tiết sau nhiều lần nhập/xuất. 

CVAT
+2



Kiến trúc lưu trữ nên dùng
Manifest chuẩn của LineVue_Label
ID, nguồn nhãn, phiên bản pipeline, trạng thái review, split và liên kết ảnh


CVAT for images 1.1
Bản xuất/nhập phục vụ chỉnh sửa và lưu trữ đầy đủ các loại shape cùng attributes.
Khuyến nghị làm bản backup gốc.


COCO 1.0
Bản xuất phục vụ huấn luyện hoặc đánh giá detection/instance segmentation khi schema đích tương thích.
Không nên coi là bản lưu trữ duy nhất.




Tôi đề xuất lưu nguồn nhãn trong attributes hoặc manifest, ví dụ:
- annotation_source: draft_accepted, draft_edited, human_new
- model_name và model_version
- prompt_version
- sam_version hoặc pipeline version
- review_status
- project_id, image_id, unit_id
Đối với điểm, cần phân biệt điểm dùng làm prompt cho SAM 3 với điểm được gán nhãn như một keypoint của đối tượng. Không nên mặc định hai khái niệm này có cùng ý nghĩa trong COCO.
Bộ kiểm thử round-trip bắt buộc
Trước khi làm pilot 20 ảnh:
1. Tạo ảnh kiểm thử có box, OBB nghiêng, mask, polygon, point và attributes nguồn nhãn.
2. Import vào CVAT.
3. Mở và sửa từng loại shape.
4. Export theo CVAT for images 1.1.
5. Import lại vào một task kiểm thử mới.
6. So sánh nhãn trước/sau: lớp, tọa độ, góc, mask pixel, attributes và ID liên kết.
7. Thử riêng COCO nếu đó là định dạng đích cho Stage 2.
Chú ý các lỗi có thể xuất hiện: góc OBB đổi quy ước, hoán đổi chiều dài/rộng, mất attributes tùy định dạng, mask chuyển thành polygon hoặc raster khác, tọa độ thay đổi do clipping và point bị diễn giải sai.
Tài liệu chính thức mô tả định dạng và kiểu annotation được hỗ trợ; những sai lệch cụ thể trong phiên bản CVAT mà bạn cài cần được xác minh bằng round-trip test, không nên suy đoán trước. 

CVAT
+2



Kết luận Q6: dùng CVAT for images làm bản backup chuẩn, COCO làm bản phục vụ training khi phù hợp; duy trì manifest riêng của LineVue_Label. Độ tin cậy: cao về lựa chọn kiến trúc; cần kiểm thử phiên bản cụ thể.
9. Q7 — MAIN/SUGGEST, hàng ưu tiên và automation bias
Với một người dùng và nháp đang có nhiều box thừa, tôi không khuyên bật tất cả tính năng tự động cùng lúc.
Nên triển khai theo thứ tự
1. Phase 1 — SUGGEST mặc định. Hiển thị nháp như gợi ý; người dùng có thể sửa, xóa hoặc bỏ qua. Lớp NO vẫn phải được kiểm tra từ đầu.
2. Thống kê bất đồng. Ghi nhận khi Qwen và SAM 3 không nhất quán, box nằm ngoài ảnh, box quá lớn, mask phủ phần lớn ảnh hoặc có dấu hiệu bỏ sót. Những cờ này chỉ xếp hàng ưu tiên, không tự kết luận nhãn sai.
3. Hàng ưu tiên review. Ưu tiên lỗi có chi phí bỏ sót cao, lớp hiếm, ảnh không có nháp, nháp có dấu hiệu bất thường và lớp có hiệu suất thấp. Giữ khả năng xem toàn bộ ảnh.
4. MAIN chỉ sau khi có bằng chứng. Chỉ chuyển sang chế độ chính thức/nháp được chấp nhận nhanh cho lớp cụ thể sau khi đo được chất lượng và thời gian. Không áp dụng chung cho tất cả lớp.
Đo automation bias như thế nào?
Không chỉ đếm số nháp được chấp nhận. Một nháp sai được chấp nhận mà không kiểm tra là dấu hiệu rủi ro quan trọng.
Ghi nhận ít nhất:
- Tỷ lệ nháp được chấp nhận nguyên trạng.
- Tỷ lệ nháp sai nhưng được chấp nhận.
- Tỷ lệ đối tượng thật bị bỏ sót sau khi review.
- Tỷ lệ người dùng phát hiện lỗi ở ảnh không có nháp.
- Thời gian review theo lớp và theo mức bất đồng.
Trong một tập audit riêng, đối chiếu nhãn cuối với nhãn chuẩn mà không dựa vào trạng thái “accepted” của người dùng. Khi phù hợp, ẩn một phần thông tin gợi ý trong tập audit hoặc yêu cầu kiểm tra độc lập để giảm sự phụ thuộc vào nháp.
CVAT có các chức năng QA, review và ground-truth validation; chúng hữu ích cho quản lý chất lượng, nhưng không tự giải quyết được rủi ro automation bias trong quy trình một người. 

CVAT
+2



Kết luận Q7: SUGGEST trước, tự động hóa có điều kiện sau; đo lỗi chấp nhận sai và lỗi bỏ sót, không chỉ đo số thao tác giảm. Độ tin cậy: cao về hướng triển khai.
10. Q8 — “Đủ nhãn để train?” nên quyết định thế nào?
Tôi không khuyên đặt một ngưỡng cố định kiểu “đủ 100 ảnh mỗi lớp” cho mọi khách hàng công nghiệp. Số ảnh cần thiết phụ thuộc độ khó lớp, số đơn vị lỗi độc lập, sự đa dạng môi trường và chất lượng nhãn.
Với LineVue_Label, nên quyết định theo đơn vị độc lập và bằng chứng chất lượng, không chỉ theo tổng số khung.
Đề xuất tiêu chí chuyển Stage 1 → Stage 2
Tiêu chí	Bằng chứng cần có
Độ phủ lớp	Số đơn vị độc lập, số ảnh có lỗi và ảnh sạch cho từng lớp
Độ đa dạng	Các điều kiện hình ảnh, thiết bị, góc nhìn và miền triển khai cần thiết
Chất lượng nhãn	Kiểm tra box/mask/OBB, lỗi lớp và bỏ sót
Khả năng train	Số lượng nhãn đủ để chạy thử huấn luyện và đánh giá theo split hợp lệ
Bằng chứng tổng quát hóa	Kết quả trên validation độc lập; không dùng TEST để điều chỉnh
Chi phí còn lại	Thời gian gán nhãn dự kiến so với giá trị của việc bắt đầu train
Tôi sẽ dùng một đợt huấn luyện thử trên TRAIN và đánh giá trên VALIDATION/GOLD theo quy tắc dự án để xác định đường cong học tập. GOLD không được chuyển sang huấn luyện chỉ vì mô hình cần thêm dữ liệu. Nếu kết quả chưa đủ tốt, quay lại Stage 1, ưu tiên các lớp hoặc loại ảnh đang gây lỗi.
Với những lớp chỉ có rất ít lỗi vật lý, cần báo cáo REPORTABLE_LOW_N như FID-009 đã quy định; không được diễn giải một kết quả tốt trên vài đơn vị như bằng chứng tổng quát hóa đáng tin cậy. 
Kết luận Q8: không có một ngưỡng số ảnh chung đáng tin cậy cho mọi lớp của dự án này. Xây dựng tiêu chí theo lớp, theo đơn vị độc lập và theo kết quả validation. Độ tin cậy: cao về nguyên tắc; chưa đủ dữ liệu để đề xuất số ảnh cụ thể.
11. Q9 — Với nháp hiện tại, có nên dùng trong Stage 1 không?
Quan điểm của tôi: có thể tiếp tục thử nghiệm, nhưng chưa nên bật nháp cho toàn bộ lớp như quy trình mặc định.
F1 khoảng 30 trên GOLD và số box thừa cao cho thấy người dùng có thể phải dành nhiều thời gian loại bỏ nháp sai. Recall 0–5% với các lỗi dài/mảnh cũng có nghĩa là review nháp có nguy cơ bỏ sót lỗi nếu người dùng chỉ tập trung sửa các box đã có.
Nhưng kết quả đó chưa đủ để kết luận “gán từ đầu luôn rẻ hơn”, vì chưa có số đo thời gian so sánh công bằng trong CVAT. Đó chính là câu hỏi thử nghiệm cần giải quyết.
Ma trận quyết định theo lớp
Kết quả pilot	Quyết định
Nháp giảm thời gian, chất lượng cuối không giảm	Giữ SUGGEST cho lớp đó
Nháp giảm thời gian nhưng tăng lỗi bỏ sót	Chưa chấp nhận; sửa quy trình kiểm tra và audit lại
Nháp tăng thời gian hoặc tạo nhiều thao tác xóa	Gán từ đầu cho lớp đó
Chưa đủ dữ liệu hoặc kết quả không rõ	Tiếp tục pilot; chưa tự động chuyển sang MAIN
Tôi đặc biệt khuyên thử từng lớp riêng. Một lớp dễ tìm có thể hưởng lợi từ nháp, trong khi lỗi dài/mảnh cần người dùng gán từ đầu. Không nên ép tất cả lớp cùng theo một quyết định chỉ vì chúng nằm trong cùng dự án.

12. Kế hoạch triển khai tôi khuyên dùng
1

Kiểm thử kỹ thuật CVAT
Cài phiên bản xác định; kiểm tra import/export box, OBB, mask, point và attributes. Kiểm tra lưu nháp, sửa, xóa và khôi phục.
Đầu ra: round-trip report và mẫu dữ liệu chuẩn.



2

Pilot 20 ảnh
Chạy đủ lớp; kiểm tra ảnh sạch, ảnh có nhiều lớp YES/NO, nháp sai và lớp lỗi dài/mảnh. Hoàn thiện quy trình và công cụ ghi thời gian.
Đầu ra: danh sách lỗi, định nghĩa thao tác, thời gian pilot.



3

Thử nghiệm so sánh có kiểm soát
Chia nhóm ảnh theo đơn vị độc lập, ghép cặp theo độ khó và phân ngẫu nhiên vào nhánh sửa nháp hoặc gán từ đầu.
Đầu ra: thời gian, chất lượng nhãn cuối và khoảng bất định theo lớp.



4

Quyết định theo lớp
Giữ SUGGEST, chuyển MAIN có điều kiện hoặc tắt nháp ở lớp không đem lại lợi ích.
Đầu ra: quyết định E6 có căn cứ và ngưỡng review được ghi phiên bản.



5

Chạy Stage 1 theo lô
Lưu nhãn đã duyệt, provenance, manifest và log; kiểm tra tính toàn vẹn trước khi chuyển sang Stage 2.
Đầu ra: bộ nhãn có thể truy vết, tái lập và huấn luyện.



Checklist trước khi mở pilot
Danh sách kiểm tra
0/8

[ ] Chốt phiên bản CVAT và kiểm tra round-trip box, OBB, mask, point, attributes
[ ] Xác định thời điểm bắt đầu/kết thúc đo thời gian và cách ghi gián đoạn
[ ] Tách nhãn chuẩn khỏi nhãn nháp và không dùng GOLD/TEST làm dữ liệu Stage 1
[ ] Chốt quy tắc matching, IoU và phân loại ADD / DELETE / EDIT / ACCEPT
[ ] Chọn ảnh theo đơn vị độc lập, có ảnh sạch và lớp lỗi dài/mảnh
[ ] Hiển thị checklist xác nhận từng lớp YES và NO
[ ] Ghi nguồn nhãn, phiên bản model/prompt và trạng thái review
[ ] Có kiểm định cuối và audit lỗi bỏ sót trước khi đánh dấu hoàn tất
Đặt lạiSao chép checklist

CVAT có chức năng quality control, review và analytics. Tuy nhiên, tài liệu chính thức lưu ý analytics là tính năng trả phí trong CVAT Online và Enterprise; vì vậy, với môi trường một người dùng, nên thiết kế log thời gian và thao tác riêng của LineVue_Label thay vì phụ thuộc hoàn toàn vào analytics tích hợp. 

CVAT
+2



Kết luận cuối cùng
Ba việc quan trọng nhất trước khi triển khai rộng là:
1. Chứng minh hiệu quả thời gian: nháp phải nhanh hơn gán từ đầu trong điều kiện so sánh công bằng, với chất lượng nhãn cuối tương đương.
2. Bảo vệ tính toàn vẹn dữ liệu: provenance, split manifest và kiểm tra round-trip phải hoạt động trước khi nhãn được phép đi vào Stage 2.
3. Quyết định theo từng lớp: không bắt buộc dùng VLM + SAM 3 cho lớp mà nháp đang gây nhiều công sửa hoặc bỏ sót.
-----------
Nội dung bạn đưa là bản tóm tắt §1 của LVL-CONS-021, gồm bối cảnh, số liệu đo thực tế và 9 câu hỏi cần phản biện về FID-006 — quy trình Stage 1 từ nháp VLM + SAM 3 đến người kiểm tra, sửa nhãn trong CVAT.
Tôi sẽ giữ đúng phạm vi này khi đánh giá:
- A — Đề bài gốc: bảo toàn ý tưởng và quy trình trong slide, không tự thay đổi thiết kế của trưởng dự án.
- B — Số liệu thực nghiệm: dùng đúng số liệu đã đo; không suy diễn kết quả chưa có. Đặc biệt, F1 khoảng 30 chưa đủ để kết luận nháp có lợi hay không khi chưa đo thời gian trong CVAT.
- C — Thiết kế FID-006: phân biệt rõ thiết kế hiện tại với các đề xuất cải tiến.
- D — Q1–Q9: trả lời từng câu theo cấu trúc Quan điểm → Lý do → Nguồn kiểm chứng → Độ tin cậy, chỉ rõ điểm có thể sai và những việc cần kiểm thử trước khi quyết định.
Có ba nguyên tắc tôi sẽ giữ xuyên suốt:
1. Không đồng nhất chất lượng nháp với hiệu quả gán nhãn. Hiệu quả phải xét cả thời gian hoàn thành và chất lượng nhãn cuối.
2. Không xem các khung video gần trùng là những mẫu độc lập. Việc lấy mẫu và phân tích phải tính đến đơn vị lỗi vật lý.
3. Không tự động hóa trước khi có bằng chứng. Với một người dùng và nháp hiện tại còn nhiều box thừa, cần thử nghiệm có kiểm soát trước khi quyết định MAIN hay SUGGEST theo từng lớp.
Mục tiêu là đưa ra các khuyến nghị có thể chuyển thành thay đổi cụ thể cho FID-006 v1.1, đồng thời giữ nguyên những quyết định đã được phê duyệt nếu không có mâu thuẫn nghiêm trọng.