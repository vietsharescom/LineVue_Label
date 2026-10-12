Phản biện kỹ thuật LVL-FID-004 v0.1 — SAM 3: Box prompt → Mask → OBB
Tôi khuyến nghị giữ FID-004 làm nền thiết kế, nhưng chưa nên chốt để code toàn bộ. Vì dự án Auto_Label đã thử nghiệm SAM 2, SAM 2 Tiny và SAM 3, lần này không nên chỉ chứng minh SAM 3 chạy được trên RTX 2060 6 GB. Cần làm rõ ba câu hỏi khác nhau:
1. SAM 3 có tạo được mask tốt khi box đầu vào hoàn hảo không?
2. SAM 3 có tạo được mask tốt khi box đầu vào do VLM dự đoán, có thể sai hoặc quá rộng không?
3. SAM 3 có thực sự tốt hơn các lựa chọn đã thử nghiệm, xét cả chất lượng, tốc độ, VRAM, độ ổn định và giấy phép không?
FID-004 hiện đã có nền tảng tốt: tách khâu tìm vật khỏi khâu tạo mask, không dùng prompt bằng chữ ngoài phạm vi, lưu lại box gốc và mask, có cổng licence, có bài test hình học và có hai tầng đánh giá chất lượng. Tuy nhiên, một số tiêu chí hiện tại chỉ xác nhận phần mềm hoạt động đúng, chưa chứng minh pipeline tạo nhãn tốt cho LineVue.
1. Điểm cần giữ và điểm phải xem xét lại
Giữ nguyên — kiến trúc hai pha
Chạy VLM trước, giải phóng model, sau đó chạy SAM 3 là phương án hợp lý để thử nghiệm trên GPU 6 GB. Nhưng phải đo VRAM thực tế, bao gồm bộ nhớ model, ảnh, tensor, cache và các phần cấp phát khác; không được xem con số VRAM từ thử nghiệm cũ là bảo đảm cho môi trường mới.



Giữ nguyên — hai tầng box gold và box VLM
Tầng (a) giúp đánh giá năng lực tạo mask trong điều kiện box đầu vào tốt; tầng (b) gần với chất lượng thực tế của pipeline. Cần giữ riêng kết quả, không gộp chúng thành một điểm số duy nhất.



Sửa — tiêu chí T5 “chạy hai lần mask trùng”
Đây là kiểm tra tính tất định, không phải chất lượng. Nếu phiên bản model, thuật toán hoặc phần cứng thay đổi, cần ghi nhận thay đổi đó và đánh giá lại; không nên giả định mọi cấu hình đều có thể tạo mask giống tuyệt đối.



Sửa — OBB và box bao mask
Các bài test hình học tổng hợp rất cần thiết, nhưng chưa đủ để bảo đảm OBB hữu ích trên vật thể thật, đặc biệt với mask nhiều mảnh, vật dài, vật cong hoặc vật có hình dạng không định hướng rõ.



Bổ sung — so sánh SAM 2, SAM 2 Tiny và SAM 3
FID-004 hiện mới đặc tả SAM 3. Điều đó phù hợp nếu FID này chỉ triển khai SAM 3, nhưng chưa đủ để kết luận SAM 3 là lựa chọn tốt nhất cho dự án. Cần có thí nghiệm so sánh riêng, dùng cùng dữ liệu, cùng prompt, cùng cách tính điểm và cùng điều kiện phần cứng khi có thể.



Lưu ý: đây là phản biện và đề xuất của tôi, không phải thay đổi đã được Andy hoặc James phê duyệt.
2. P0 — Kiểm tra API thực tế của SAM 3 trước khi khóa thiết kế
Đây là điểm tôi muốn soi kỹ nhất về mặt triển khai.
Tài liệu chính thức của Hugging Face xác nhận SAM 3 có thể nhận box prompt theo định dạng [x1, y1, x2, y2] bằng tọa độ pixel, rồi hậu xử lý mask về kích thước ảnh gốc. Tài liệu cũng mô tả điểm số đầu ra và các ngưỡng hậu xử lý. 

Hugging Face
+1



Vì vậy, FID-004 cần chốt rõ hợp đồng dữ liệu giữa FID-001 và FID-004. Không nên chỉ ghi chung chung “box (x, y, w, h)”.
2.1. Chuẩn hóa box đầu vào
Tôi đề nghị quy định:
- FID-001 có thể lưu box theo xywh, nhưng adapter SAM 3 phải chuyển sang xyxy trước khi gọi model.
- Quy định rõ tọa độ là pixel của ảnh gốc, không phải tọa độ đã resize hay tọa độ chuẩn hóa từ 0 đến 1.
- Box phải có diện tích dương, nằm trong giới hạn ảnh sau khi xử lý clipping theo một quy tắc thống nhất.
- Nếu box đầu vào sai hoặc không thể chuyển đổi, ghi lỗi có cấu trúc; không âm thầm sửa box rồi xem kết quả là hợp lệ.
- Lưu cả box gốc, box sau chuẩn hóa và thông tin phép chuyển đổi để truy vết.
Ví dụ, box dạng (x=100, y=150, w=400, h=300) phải được chuyển thành (x1=100, y1=150, x2=500, y2=450) trước khi truyền cho API nhận xyxy.
2.2. Chưa nên mặc định rằng multimask_output=False là tham số hợp lệ
FID-004 hiện ghi:
multimask_output=False; nếu model trả nhiều mask thì lấy mask có điểm cao nhất.

Đây là chỗ phải xác minh trực tiếp trên đúng phiên bản transformers và đúng lớp Sam3Model/Sam3Processor mà dự án định khóa. Tài liệu SAM 3 của Hugging Face mô tả luồng box prompt và hậu xử lý instance segmentation, nhưng không đủ căn cứ để khẳng định tham số multimask_output=False trong FID-004 được hỗ trợ đúng như dự kiến. 

Hugging Face
+1



Đề xuất:
1. Viết một spike nhỏ trên môi trường dự kiến triển khai.
2. Ghi lại phiên bản transformers, PyTorch, CUDA và revision của model.
3. Chạy thử một box, nhiều box, box sai, ảnh có kích thước khác nhau và đầu ra mask rỗng.
4. Kiểm tra cấu trúc output thực tế: số mask, điểm số, thứ tự mask và cách ghép mask với từng box.
5. Chỉ sau đó mới khóa hợp đồng đầu ra trong FID-004.
Nếu API thực tế không trả nhiều mask theo cách đang giả định, hãy sửa đặc tả cho đúng API thay vì xây thêm logic không cần thiết.
2.3. Xử lý type = point
FID-004 nói có thể dùng point nếu lớp khai báo type=point, nhưng mục tiêu chính được truy vết từ slide là box prompt → mask → OBB.
Đề xuất tách hai trường hợp:
- type=box: luồng chuẩn cần hoàn thiện trong FID-004.
- type=point: chỉ triển khai sau khi xác nhận schema đầu vào, cách tạo điểm, nhãn điểm dương/âm và cách liên kết đầu ra với đối tượng. Nếu chưa có định nghĩa rõ trong FID-001/FID-002, ghi là chưa hỗ trợ thay vì tự suy diễn cách chuyển box thành point.
Điểm quan trọng: không được tạo ra một điểm đại diện tùy ý từ box rồi coi đó là cùng một phép thử với box prompt. Hai loại prompt có thể tạo ra mask khác nhau.

3. P0 — Đánh giá SAM 3 phải tách lỗi VLM và lỗi segmentation
Thiết kế hai tầng trong §5 là đúng hướng. Tôi đề nghị biến nó thành một ma trận thử nghiệm chính thức, vì đây là nơi dự án có thể rút ra kết luận kỹ thuật có giá trị nhất.
Thử nghiệm A
Box chuẩn của con người → SAM 3 → mask
Mục đích: đo khả năng tạo mask khi vùng mục tiêu đã được xác định tốt.
Đầu vào là box gold được tạo theo một quy tắc cố định. So mask dự đoán với mask gold. Ghi rõ các box có được suy ra từ mask gold hay được gán độc lập; hai cách này không hoàn toàn tương đương.


Thử nghiệm B
Box VLM → SAM 3 → mask
Mục đích: đo chất lượng segmentation trong pipeline tự động thực tế.
Dùng đúng các box do FID-001 tạo ra, không chỉnh tay trước khi đưa vào SAM 3. Giữ nguyên cả box sai, box quá rộng và trường hợp không phát hiện được đối tượng để kết quả không bị đẹp giả tạo.


Thử nghiệm C — đề xuất bổ sung
Box VLM chưa chỉnh → SAM 3 → mask, so với mask sau khi người sửa
Mục đích: định lượng phần công việc SAM 3 thực sự tiết kiệm được.
Ghi tỷ lệ mask được người duyệt, tỷ lệ phải sửa lớn, tỷ lệ phải vẽ lại và thời gian chỉnh sửa. Đây là chỉ số vận hành bổ sung, không thay thế phép chấm khách quan trên gold.


3.1. Bảng phân tích lỗi bắt buộc
Trường hợp	Diễn giải đúng
Box gold tốt, mask kém	Vấn đề có thể nằm ở SAM 3, cách prompt hoặc quy tắc đánh giá mask.
Box gold tốt, mask tốt; box VLM kém, mask kém	Có dấu hiệu lỗi đầu vào từ VLM ảnh hưởng tới kết quả segmentation.
Box VLM tốt, mask kém	Cần điều tra SAM 3, phiên bản API, xử lý ảnh, prompt và loại đối tượng.
VLM không phát hiện đối tượng	SAM 3 không được gọi cho đối tượng đó; không được loại bỏ trường hợp này khỏi đánh giá end-to-end.
SAM 3 trả mask hợp lệ nhưng bao cả vật lân cận	Mask có thể hợp lệ về cấu trúc nhưng sai về ngữ nghĩa.
Mask đúng nhưng OBB sai	Lỗi có thể nằm trong thuật toán hình học, quy ước góc hoặc xử lý mask nhiều mảnh.
Lưu ý về phạm vi kết luận: Thử nghiệm A chỉ đánh giá SAM 3 trong điều kiện box tốt. Nó không chứng minh chất lượng của toàn pipeline. Thử nghiệm B phải tính cả lỗi không phát hiện từ FID-001, nếu mục tiêu là đánh giá nháp cuối cùng.
3.2. Cẩn trọng với 101 mask chuyên gia trên Hydro
FID-004 nêu 101 mask chuyên gia của tập validation Hydro. Đây là dữ liệu hữu ích để mô phỏng và so sánh, nhưng trước khi chốt EXP, cần xác minh:
- 101 mask thuộc bao nhiêu ảnh và bao nhiêu independent_unit?
- Các ảnh có liên quan theo cùng một đối tượng, cùng đoạn cáp hoặc cùng nguồn thu thập không?
- Những mask này có trùng hoặc liên quan với tập dùng để chọn model, prompt, threshold hay cấu hình trước đó không?
- Box gold được lấy từ nhãn nào và có bảo đảm đúng đối tượng tương ứng với mask gold không?
- val ở đây là validation của bộ dữ liệu Hydro, hay là holdout độc lập cho thử nghiệm LVL?
Nếu kết quả EXP được dùng để lựa chọn SAM 2 hay SAM 3, hoặc tinh chỉnh cấu hình, thì chính tập đó đã tham gia vào quá trình ra quyết định. Không nên tiếp tục gọi nó là một tập kiểm tra độc lập cho tuyên bố cuối cùng.
Điểm này phải nhất quán với FID-003: hash bảo vệ tính toàn vẹn của dữ liệu, nhưng không tự chứng minh tập gold độc lập, đại diện hoặc có nhãn hoàn toàn chính xác.
4. P0 — Đừng chỉ thử SAM 3: cần đối chứng với SAM 2 và SAM 2 Tiny
Vì Auto_Label đã thử ba lựa chọn, tôi đề xuất một thí nghiệm so sánh độc lập. Tuy nhiên, cần phân biệt rõ: đã từng thử nghiệm trong Auto_Label không có nghĩa kết quả cũ có thể so sánh trực tiếp với LineVue. Khác biệt về dữ liệu, phiên bản model, prompt, hậu xử lý và cách chấm có thể làm kết quả lệch nhau.
Tài liệu Meta mô tả SAM 2 là mô hình phân đoạn ảnh và video nhận prompt hình ảnh như box, point hoặc mask. Repo chính thức có các checkpoint SAM 2.1 Hiera Tiny, Small, Base Plus và Large; do đó, trước khi dùng tên “SAM 2 Tiny”, cần xác minh chính xác checkpoint đã dùng trong Auto_Label là bản nào. 

Meta AI
+1



4.1. Ma trận benchmark đề xuất
Tiêu chí	SAM 2 Tiny	SAM 2 / bản đã thử	SAM 3
Chất lượng mask từ box gold	Đo	Đo	Đo
Chất lượng mask từ box VLM	Đo	Đo	Đo
End-to-end có tính cả VLM bỏ sót	Đo	Đo	Đo
Tốc độ inference	Đo	Đo	Đo
VRAM đỉnh thực tế	Đo	Đo	Đo
Tỷ lệ lỗi/đầu ra không hợp lệ	Đo	Đo	Đo
Khả năng chạy ổn định theo lô	Đo	Đo	Đo
Licence và khả năng sử dụng cho khách	Kiểm tra theo đúng bản	Kiểm tra theo đúng bản	Kiểm tra SAM License
Không được điền trước kết quả từ kinh nghiệm hoặc tài liệu quảng bá của nhà phát triển. Các ô này phải lấy từ phép đo thực tế.
4.2. Điều kiện để so sánh công bằng
- Dùng cùng một tập ảnh và cùng một tập mask gold.
- Dùng cùng box đầu vào cho cả ba model trong phép thử segmentation có điều kiện.
- Không sửa box VLM bằng tay cho riêng một model.
- Giữ nguyên quy tắc chấm mask và cách xử lý trường hợp không có mask.
- Ghi rõ checkpoint, revision, precision, thư viện, kích thước ảnh, cấu hình hậu xử lý.
- Đo thời gian khởi tạo riêng với thời gian inference; không tính model load vào một model nhưng bỏ qua ở model khác.
- Nếu API của các model khác nhau, ghi lại khác biệt và tạo adapter riêng; không giả định đầu ra của chúng tương đương chỉ vì cùng gọi là mask.
Điều kiện quyết định: không chọn SAM 3 chỉ vì mask đẹp hơn ở vài ảnh minh họa. Phải cân bằng chất lượng trên toàn bộ tập thử nghiệm, độ ổn định và chi phí vận hành. Nếu SAM 2 Tiny cho chất lượng gần tương đương nhưng chạy nhanh và ít VRAM hơn đáng kể, đó vẫn có thể là lựa chọn thực dụng tốt hơn.
Tôi đề xuất benchmark này là một EXP riêng, được truy vết từ FID-004, thay vì mở rộng FID-004 thành một bộ điều phối nhiều model ngay từ đầu.

5. P0 — Phản biện phần OBB: thuật toán đúng chưa chắc đầu ra có ý nghĩa
FID-004 quy định OBB là hình chữ nhật xoay có diện tích nhỏ nhất bao mask, với \(w \ge h\), \(\theta \in [0^\circ,180^\circ)\), góc theo chiều kim đồng hồ trong hệ tọa độ ảnh.
Định nghĩa này có thể triển khai được, nhưng phải khóa thêm các trường hợp biên.
5.1. Các trường hợp hình học cần kiểm tra









Mask dài, hẹp và nghiêng
Kiểm tra góc, chiều dài, chiều rộng và việc chuẩn hóa \(w \ge h\). Đây là trường hợp phù hợp để phát hiện lỗi quy ước góc.












Mask gần vuông
Khi \(w/h\) gần 1, nhiều hướng có thể tạo ra hình chữ nhật bao gần tương đương. Không nên coi góc là một kết quả ổn định chỉ vì thuật toán trả về một con số.












Mask có nhiều mảnh rời
Nếu coi toàn bộ foreground là một đối tượng, OBB phải bao cả các mảnh. Nhưng cần ghi nhận khoảng trống lớn giữa chúng vì OBB có thể bao rất nhiều vùng nền.



5.2. Các điểm cần bổ sung vào định nghĩa
A. Quy ước tọa độ và góc
Lưu rõ:
- Tâm (cx, cy) theo pixel hay tọa độ chuẩn hóa.
- w, h là chiều dài theo cạnh OBB hay theo trục ảnh.
- Góc đo từ trục nào, chiều dương nào và cách chuẩn hóa sau khi hoán đổi w/h.
- Quy ước xử lý các góc tương đương như \(0^\circ\) và \(180^\circ\).
B. Định nghĩa angle_unstable
Hiện tại, FID-004 dùng điều kiện \(w/h < 1.2\). Đây là một ngưỡng quy ước do thiết kế đặt ra, chưa có bằng chứng trong nội dung hiện tại cho thấy nó tối ưu cho LineVue.
Tạm thời có thể dùng làm quy tắc kỹ thuật, nhưng nên:
- Đánh dấu đây là ngưỡng đề xuất cần xác nhận.
- Lưu tỷ lệ \(w/h\) và lý do đánh dấu.
- Không dùng góc của mask gần vuông để kết luận model nào tốt hơn.
- Không báo sai số góc cho trường hợp đã đánh dấu không ổn định.
C. Mask nhiều mảnh và mask rỗng
- Mask rỗng phải trả invalid, không được tạo OBB mặc định.
- Mask một pixel hoặc mask có kích thước suy biến phải có quy tắc riêng.
- Mask nhiều mảnh: FID-004 hiện quy định bao tất cả các mảnh. Giữ nguyên hành vi này nhưng ghi component_count để FID-005 có thể phân tích.
- Không tự ý bỏ các mảnh nhỏ trước khi tính OBB, trừ khi một yêu cầu khác được phê duyệt.
D. Phân biệt box gốc và box dẫn xuất
Tôi khuyến nghị không lưu chung một trường box cho mọi hình chữ nhật. Cần phân biệt tối thiểu:
- vlm_box: box ban đầu từ FID-001.
- mask_aabb: box thẳng bao mask SAM 3.
- mask_obb: OBB suy ra từ mask.
Nếu không phân biệt, khi mask làm box nhỏ đi hoặc lệch khỏi box ban đầu, hệ thống sẽ khó truy nguyên nguyên nhân.
5.3. Mở rộng T2 và T3
Ngoài các góc \(0^\circ, 30^\circ, 90^\circ, 135^\circ\) đang có, nên thêm:
- Góc sát ranh giới chuẩn hóa, ví dụ \(179^\circ\) và \(1^\circ\).
- Hình chữ nhật rất mỏng.
- Hình chữ nhật sát cạnh ảnh và chạm góc ảnh.
- Mask một pixel, mask rỗng, mask một hàng hoặc một cột.
- Mask có lỗ bên trong.
- Mask có hai hoặc nhiều thành phần rời.
- Kiểm tra tọa độ OBB có thể tái dựng thành bốn đỉnh hợp lệ và không vượt quá kích thước ảnh ngoài sai số số học cho phép.
Với các hình tổng hợp có đáp án biết trước, cần kiểm tra cả diện tích bao, tâm và kích thước; không chỉ kiểm tra góc.

6. P0 — Cổng licence: ý tưởng đúng, nhưng cần bằng chứng có thể kiểm toán
Tôi đồng ý với việc không cho phép chạy SAM 3 nếu chưa xác nhận điều khoản sử dụng. SAM License trên trang model facebook/sam3 ghi ngày cập nhật 19/11/2025; điều khoản có yêu cầu tuân thủ kiểm soát thương mại và hạn chế một số mục đích sử dụng cuối. 

facebook/sam3 at main



Tuy nhiên, end_use_checked: true chỉ là một cờ boolean. Nó không tự chứng minh ai đã kiểm tra, kiểm tra bản licence nào hoặc phạm vi dự án nào được phê duyệt.
Đề xuất nâng cấp sam3_licence
Trường	Ý nghĩa
accepted_by	Người xác nhận, có thẩm quyền phù hợp
date	Ngày xác nhận
license_name	Tên licence
license_version_or_date	Phiên bản/ngày trên văn bản đã đọc
license_file_hash	Hash của bản licence đã kiểm tra
project_id	Dự án được xác nhận
end_use_checked	Đã kiểm tra mục đích sử dụng cuối
end_use_note	Ghi nhận phạm vi xem xét, không cần lưu thông tin nhạy cảm không cần thiết
model_revision	Revision model được phép sử dụng
Các trường trên là đề xuất, không phải yêu cầu nguyên văn của SAM License.
Quy tắc vận hành nên chốt
1. Kiểm tra cổng licence trước khi tải hoặc nạp model; không chỉ kiểm tra trước bước inference.
2. Thiếu xác nhận, sai dự án hoặc hash licence thay đổi: dừng rõ ràng.
3. Không mặc định rằng chấp thuận nghiên cứu Auto_Label áp dụng cho LineVue hoặc khách hàng khác.
4. Ghi lại model và licence trong hồ sơ run để truy vết.
5. Nếu phân phối phần mềm hoặc trọng số, kiểm tra nghĩa vụ phân phối kèm licence theo đúng điều khoản áp dụng.
Tôi không xem việc có cờ true là kết luận pháp lý rằng một dự án được phép sử dụng. Nếu mục đích sử dụng cuối chưa rõ, cần người có thẩm quyền rà soát văn bản gốc trước khi bật cổng.
7. P1 — Chất lượng mask: FID-005 cần đo đúng những gì SAM 3 tạo ra
FID-004 không trực tiếp chấm chất lượng, nhưng phải xuất đủ dữ liệu để FID-005 chấm nhất quán.
7.1. Những thông tin cần lưu cho từng dự đoán
Tôi đề xuất mỗi kết quả mask có các nhóm trường sau:
Nhóm	Trường đề xuất
Định danh	project_id, class_id, definition_version, image_id, prediction_id, run_id
Nguồn prompt	source_prediction_id, prompt_type, vlm_box_original, sam3_box_xyxy
Model	model_name, model_revision, transformers_version, torch_version, precision
Mask	mask_status, mask_width, mask_height, mask_encoding, mask_rle, mask_threshold
Điểm số	sam3_score nếu API thực tế cung cấp và ý nghĩa của điểm đã được xác minh
Hình học	mask_aabb, mask_obb, component_count, angle_unstable
Hiệu năng	load_time_ms, inference_time_ms, postprocess_time_ms, peak_vram_mb
Lỗi	error_code, error_message, invalid_reason
Đây là schema đề xuất. Chỉ ghi sam3_score khi xác minh được điểm đó thực sự có trong output và hiểu nó đo điều gì; không được diễn giải thành xác suất mask đúng nếu chưa có cơ sở.
Ngoài ra, nên có input_image_hash, hash cấu hình và phiên bản thuật toán hình học. Điều này giúp biết hai lần chạy có thật sự dùng cùng đầu vào và cùng phương pháp hay không.
7.2. Chốt rõ phép đo mask
Tôi đề nghị FID-005 nhận được ít nhất:
- Mask IoU cho từng cặp dự đoán–gold được ghép.
- Precision, recall và F1 theo quy tắc matching đã thống nhất.
- End-to-end IoU với đối tượng bị bỏ sót được tính theo quy tắc FID-005.
- Số ảnh không có đối tượng, số đối tượng gold không được phát hiện và số mask dự đoán không hợp lệ.
- Kết quả theo independent_unit, không chỉ theo tổng số mask.
- Số lượng mask phải sửa lớn hoặc vẽ lại sau khi người dùng duyệt, nếu thu thập được ở CVAT.
Không được chỉ tính IoU trên các mask hợp lệ đã ghép rồi kết luận pipeline tốt. Cách đó có thể loại bỏ đúng các lỗi cần quan tâm nhất: không phát hiện được vật, trả mask rỗng hoặc tạo mask cho nhầm vật.
7.3. Khóa cấu hình hậu xử lý
Trong tài liệu Hugging Face, ví dụ box prompt sử dụng post_process_instance_segmentation với threshold, mask_threshold và kích thước ảnh gốc. 

Hugging Face



FID-004 nên ghi rõ cấu hình này trong mỗi run. Không nhất thiết phải chọn 0.5 vĩnh viễn, nhưng:
- Phải chốt một cấu hình ban đầu để benchmark.
- Không được thay threshold giữa các model mà không ghi nhận.
- Nếu thử nhiều threshold, phải ghi đây là một thí nghiệm cấu hình riêng.
- Nếu lựa chọn threshold dựa trên gold, phải tuân theo quy tắc phân vai của FID-003/FID-005; không dùng cùng tập đó để tinh chỉnh rồi tuyên bố kết quả là kiểm tra độc lập.

8. P1 — Đánh giá lại các tiêu chí T1–T6
Test	Đánh giá hiện tại	Đề xuất bổ sung
T1 — Licence	Đúng hướng	Kiểm tra thiếu trường, sai dự án, thiếu quyền xác nhận và hash licence không khớp; bảo đảm dừng trước khi nạp model.
T2 — OBB	Chưa đủ	Thêm trường hợp biên, kiểm tra tâm/kích thước/đỉnh OBB, quy ước góc, mask suy biến và mask nhiều mảnh.
T3 — RLE + AABB	Đúng hướng	Test round-trip với mask rỗng, mask một pixel, lỗ, nhiều mảnh, kích thước ảnh lớn và box sát biên.
T4 — VRAM	Ngưỡng đề xuất chưa được chứng minh	Đo riêng pha VLM và pha SAM 3, batch size, warm-up, peak VRAM, thời gian và số lần OOM.
T5 — Tất định	Cần định nghĩa rõ	Cùng môi trường và cấu hình: so mask chính xác nếu có thể; nếu không, ghi mức khác biệt pixel và nguyên nhân.
T6 — Cô lập/truy vết	Chưa đủ nếu chỉ kiểm tra vài trường	Kiểm tra mọi đường đọc/ghi, không ghi nhầm dự án, hash đầu vào và output, model revision, cấu hình và log lỗi.
8.1. T4 — Không nên xem 5,5 GB là tiêu chí duy nhất
Ngưỡng ≤ 5,5 GB là mục tiêu thiết kế đang đề xuất, không phải kết quả đã được chứng minh trên môi trường LineVue.
Khi đo, cần ghi:
- GPU và VRAM tổng.
- VRAM trước khi nạp model, sau khi nạp, sau warm-up và peak khi inference.
- Kích thước ảnh, số box trên ảnh và số ảnh trong batch.
- Thời gian inference mỗi ảnh và mỗi box.
- Có xảy ra OOM, fallback sang CPU hay cấp phát lại bộ nhớ không.
- Sau khi chạy hết lô, bộ nhớ có được giải phóng để chạy pha tiếp theo không.
Tôi đề xuất bắt đầu với batch_size=1 để kiểm tra tính khả thi, sau đó mới tăng batch nếu cần. Không được coi việc chạy được 20 ảnh là bằng chứng rằng mọi batch khách hàng đều chạy được.
8.2. T5 — Tất định không đồng nghĩa chất lượng ổn định
Tôi đề xuất tách thành hai phép đo:
- T5a — Tính lặp lại: cùng model revision, thư viện, phần cứng, cấu hình và đầu vào; kiểm tra mask có giống nhau hay không.
- T5b — Tính ổn định theo môi trường: thay đổi có kiểm soát một thành phần như phiên bản thư viện hoặc precision; đo mức thay đổi mask, không bắt buộc giống tuyệt đối.
Nếu kết quả thay đổi, phải ghi lại khác biệt. Đây là thông tin để đánh giá khả năng tái lập thí nghiệm, không tự động có nghĩa model kém.

9. Đề xuất thêm vào FID-004: giao thức EXP chính thức
Tôi khuyến nghị ghi một giao thức thí nghiệm ngắn trước khi chạy thử chất lượng.
EXP-SAM-001 — Benchmark segmentation
Đề xuất mới; cần Andy phê duyệt trước khi thực hiện.

Mục tiêu
Xác định chất lượng mask của SAM 3 trong điều kiện box gold và box VLM; đồng thời xác định khả năng vận hành trên GPU mục tiêu.

Dữ liệu
Dùng các ảnh Hydro có mask chuyên gia đã được xác minh nguồn gốc, mapping và vai trò đánh giá. Ghi số ảnh, số đối tượng và số independent_unit.

Nhánh thử nghiệm
A. Box gold → SAM 3.
B. Box VLM → SAM 3.
C. Đối chứng SAM 2 Tiny / SAM 2 đã dùng trước đó, nếu xác minh được model và có thể chạy theo giao thức tương đương.

Chỉ số
Mask IoU, precision/recall/F1 theo FID-005; tỷ lệ đầu ra không hợp lệ; thời gian inference; VRAM peak; tỷ lệ OOM; số đơn vị độc lập; số trường hợp người phải sửa lớn.

Đầu ra
Một báo cáo có manifest và hash dữ liệu, cấu hình, model revision, kết quả từng trường hợp, tổng hợp theo independent unit, lỗi và giới hạn của kết luận.


Không nên đặt trước ngưỡng “SAM 3 đạt chất lượng” chỉ từ 101 mask. Trước tiên phải xác minh tính độc lập và vai trò của tập dữ liệu, sau đó Andy/James mới chốt tiêu chí phù hợp với mục tiêu gán nhãn của LineVue.

10. Đoạn đề xuất để đưa trực tiếp vào FID-004
Phần dưới đây là nội dung sửa đổi đề xuất, chưa phải quyết định đã được phê duyệt.
3.2A. Hợp đồng đầu vào, inference và truy vết
FID-004 nhận ảnh và dự đoán từ FID-001 thông qua ProjectStore. Trước inference, adapter xác minh project_id, class_id, definition_version, image hash và loại prompt.
Đối với box prompt, adapter chuyển box từ định dạng nội bộ sang xyxy theo pixel của ảnh gốc, áp dụng quy tắc kiểm tra/clipping đã khai báo và ghi lại cả box gốc lẫn box sau chuyển đổi. Đầu ra phải được ánh xạ rõ ràng về source_prediction_id; lỗi đầu vào không được bỏ qua âm thầm.
Phiên bản transformers, PyTorch, model revision, precision và cấu hình hậu xử lý phải được khóa hoặc ghi vào từng run. Trước khi triển khai toàn bộ, một spike xác minh API thực tế của Sam3Model/Sam3Processor phải kiểm tra số lượng mask, cấu trúc output, điểm số, cách xử lý nhiều box và mask không hợp lệ.
Mỗi dự đoán phải lưu trạng thái valid hoặc invalid cùng lý do. Không được loại bỏ dự đoán lỗi khỏi báo cáo tổng hợp. RLE phải giải mã lại đúng mask nhị phân ở kích thước ảnh gốc.
3.5. Yêu cầu đánh giá và benchmark
Đánh giá SAM 3 gồm hai nhánh được báo cáo riêng:
- A: box gold → SAM 3 → mask.
- B: box VLM nguyên gốc → SAM 3 → mask.
Nhánh A đo chất lượng segmentation trong điều kiện box tốt; nhánh B đo chất lượng segmentation với đầu vào của pipeline tự động. Kết quả B phải giữ các trường hợp VLM bỏ sót hoặc tạo box sai trong đánh giá end-to-end theo quy tắc FID-005.
Khi so sánh với SAM 2/SAM 2 Tiny, sử dụng cùng ảnh, cùng box đầu vào và cùng quy tắc đánh giá khi có thể. Ghi rõ checkpoint, revision, precision, thư viện, thời gian inference, VRAM peak, tỷ lệ lỗi và giới hạn của phép so sánh.
4. Tiêu chí bổ sung
- Kiểm tra box đầu vào sai định dạng, ngoài ảnh, diện tích bằng 0 và tọa độ không hợp lệ.
- Kiểm tra ánh xạ một-một giữa prompt đầu vào và dự đoán đầu ra; nếu API trả số lượng mask khác dự kiến, ghi nhận rõ thay vì giả định thứ tự.
- Kiểm tra RLE round-trip, mask rỗng, mask một pixel, mask nhiều mảnh và mask chạm biên.
- Kiểm tra OBB ở các góc tương đương, hình gần vuông, hình chữ nhật rất mỏng và mask suy biến.
- Đo VRAM sau warm-up và trong inference; ghi riêng thời gian load, inference và post-processing.
- Chạy kiểm thử cô lập dự án và xác minh mọi output có thể truy ngược về ảnh, prompt, model revision, cấu hình và phiên bản thuật toán hình học.
5.1. Giới hạn diễn giải
Kết quả từ box gold không đại diện cho chất lượng end-to-end của VLM → SAM 3. Tập Hydro chỉ được dùng để đưa ra kết luận trong phạm vi nguồn dữ liệu, phân bố đối tượng và vai trò đánh giá đã xác minh. Không được tuyên bố khả năng tổng quát hóa sang dữ liệu khách chỉ dựa trên số lượng mask hoặc kết quả benchmark nội bộ.





11. Thứ tự thực hiện tôi khuyến nghị
1. P0 — Chốt API và cổng licence.
   Xác minh API thực tế, schema box, mask output, phiên bản thư viện và quy trình phê duyệt licence theo từng dự án.
2. P0 — Chốt vai trò gold và giao thức đánh giá.
   Phối hợp FID-003/FID-005 để xác minh 101 mask Hydro, số independent unit, mapping box–mask và việc dữ liệu đã được dùng trong lựa chọn model hay chưa.
3. P0 — Viết và chạy test hình học/RLE.
   Hoàn thiện test không cần GPU trước, nhất là các trường hợp biên và mask nhiều thành phần.
4. P1 — Đo tính khả thi GPU.
   Chạy batch nhỏ, đo VRAM và thời gian, sau đó mới thử lô 20 ảnh theo T4.
5. P1 — Chạy benchmark chất lượng.
   Tách box gold và box VLM, lưu đầy đủ kết quả, không tinh chỉnh trên tập được dùng để xác nhận cuối cùng.
6. P1 — So sánh các model đã thử trong Auto_Label.
   Chỉ đưa ra lựa chọn sau khi xác minh model, checkpoint và giao thức đánh giá có thể so sánh.
12. Các quyết định cần Andy/James chốt
1. OBB theo OPN-08

OBB là đầu ra phụ, chờ James chốt (khuyến nghị)

OBB là đầu ra bắt buộc của Stage 1



2. Loại prompt

Hoàn thiện box prompt trước; point là phạm vi mở rộng (khuyến nghị)

Triển khai box và point ngay trong FID-004



3. So sánh SAM 2 / SAM 2 Tiny / SAM 3

Tạo EXP benchmark riêng, FID-004 chỉ triển khai SAM 3 (khuyến nghị)

Gộp adapter và benchmark các model vào FID-004



4. 101 mask Hydro

Xác minh nguồn, mapping, independent unit và vai trò tập dữ liệu trước khi chấm (khuyến nghị)

Dùng ngay làm tập validation theo tài liệu hiện tại, ghi rõ giới hạn



5. Thử nghiệm GPU

Batch 1 trước, đo peak VRAM rồi tăng dần (khuyến nghị)

Chạy thẳng lô 20 ảnh theo T4


Tổng hợp quyết định cho FID-004
Kết luận: FID-004 có cấu trúc tốt, nhưng để “soi kỹ hơn” như lần này, trọng tâm không phải thêm nhiều test hình thức. Trọng tâm là xác minh đúng API, phân biệt lỗi box với lỗi mask, đánh giá trên gold có vai trò rõ ràng, so sánh công bằng với các model Auto_Label đã thử, và bảo đảm mọi kết quả có thể tái lập. Khi các điểm P0 được chốt, FID-004 sẽ đủ vững để chuyển sang triển khai và thí nghiệm có kiểm soát.