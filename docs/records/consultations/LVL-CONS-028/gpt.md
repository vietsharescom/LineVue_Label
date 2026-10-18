Dưới đây là bản FID-013 v0.3 viết lại theo hướng có thể đưa vào hồ sơ chính thức. Tôi giữ mục tiêu “thử nghiệm bổ sung, không thay pipeline chính”, nhưng làm rõ thiết kế đối chứng, kiểm soát dữ liệu/holdout, cách diễn giải kết quả và thứ tự ưu tiên. Phần đề xuất phương án khác tối ưu được đặt ở cuối, tách biệt với phạm vi FID để Andy có thể duyệt riêng.
Lưu ý: nội dung FID-012 được dẫn chiếu theo phần bạn cung cấp; tôi chưa kiểm tra trực tiếp mã nguồn LVL, cấu hình thực tế hay các artefact EXP. Các bước cần xác minh trước khi chạy được ghi thành gate, không xem là đã hoàn tất. 
LVL-FID-013 — Stage 0 LineVue: Thử nghiệm đối chứng bổ sung và phương án thay thế có điều kiện
ID: LVL-FID-013
Version: v0.3
Status: DRAFT — chờ Andy phê duyệt phạm vi và thứ tự ưu tiên
Date: 2026-10-17
Owner: Andy Phan
Author: Claude
Môi trường dự kiến: .venv-ad (anomalib 2.7.0; đã cài theo V0 #571), mã dùng chung tại src/lvl/stage0.py; các EXP mới E1–E4
Nguyên tắc: Nghiên cứu đối chứng; không tự động thay pipeline Stage 0 chính Qwen + SAM 3 (#634).
1. Mục đích và câu hỏi nghiên cứu
FID-013 bổ sung các phép thử có phạm vi hẹp nhằm trả lời những câu hỏi mà pipeline chính LVL-FID-012 chưa trực tiếp giải quyết:
1. E1 — Đối chứng anomaly detection (AD): Qwen3-VL 2B kNN hiện tại có thực sự tạo được tín hiệu bất thường hữu ích hơn hoặc kém hơn các phương pháp AD chuyên dụng khi đầu vào, tập đánh giá và cách tính chỉ số được giữ tương đương?
2. E2 — So sánh hai ảnh: Qwen3-VL 2B có thể phát hiện khác biệt bất thường giữa ảnh lỗi và ảnh tham chiếu tốt trong cùng điều kiện chụp hay không; kết quả có ổn định khi đảo thứ tự ảnh không?
3. E3 — SAM 3 mask-first: Nếu SAM 3 được yêu cầu tạo vùng mask trước khi có bộ phát hiện bất thường, các mask đó có phủ được lỗi được chuyên gia đánh dấu hay không?
4. E4 — VLM lớn làm mốc đối chứng: Một VLM lớn được Andy lựa chọn có thể đạt kết quả gì trên tập chẩn đoán đã được phép sử dụng, với chi phí và điều kiện gửi dữ liệu được ghi nhận?
Các phép thử này nhằm định lượng khả năng và giới hạn của các nhánh thay thế, không nhằm chọn cấu hình sản phẩm trực tiếp. Không có kết quả benchmark công bố nào được mặc định là dự báo hiệu năng trên LineVue.
2. Phạm vi, nguyên tắc và ngoài phạm vi
2.1 Phạm vi
EXP	Phép thử	Mục tiêu	Thứ tự ưu tiên đề xuất
E1	Đối chứng encoder/AD: DINOv2-small + kNN, PatchCore, Enhanced-PatchCore có điều kiện, EfficientAD	So sánh tín hiệu bất thường và chi phí với Qwen-kNN	Ưu tiên 1, sau gate P0 của FID-012
E2	Qwen3-VL 2B so sánh hai ảnh	Kiểm tra khả năng phân biệt lỗi với ảnh tham chiếu	Ưu tiên 3; chỉ chạy nếu còn giá trị sau E1
E3	SAM 3 mask-first trên Hydro	Kiểm tra khả năng đề xuất vùng có phủ lỗi	Ưu tiên 3; pilot nhỏ, dừng nếu không khả thi
E4	VLM lớn zero-shot trên tập chẩn đoán	Mốc đối chứng năng lực và chi phí	Ưu tiên 2 hoặc hoãn; cần Andy duyệt model, ngân sách và quyền gửi ảnhĐiều kiện chung: FID-013 chỉ bắt đầu sau khi các đầu vào, quy tắc đánh giá và trạng thái sử dụng tập dữ liệu liên quan của FID-012 được xác nhận. Không dùng kết quả E1–E4 để thay đổi pipeline chính hoặc chọn tham số của FID-012 khi chưa có quyết định riêng.
2.2 Ngoài phạm vi
FID-013 không:
- đưa bất kỳ nhánh E1–E4 nào vào pipeline sản phẩm;
- tự chọn cấu hình pipeline chính dựa trên kết quả E1–E4;
- mở hoặc đánh giá trên hold/TEST của FID-012, trừ khi Andy ban hành quyết định và quy trình đánh giá độc lập mới;
- biến nhãn chẩn đoán do Andy tạo thành ground truth chuyên gia;
- sử dụng đầu ra của VLM hoặc AD làm gold labels;
- triển khai corpus chữ/LLM ghép trong phạm vi hiện tại; nội dung này được hoãn theo CONS-025;
- chạy lại EXP-029; chỉ ghi nhận kết quả trước đó và việc 4B dùng corpus đa dạng hơn 2B;
- cho phép tự động thay active_model, tự động đưa nhãn vào train, hoặc thay đổi trạng thái dữ liệu/gold.
3. Dữ liệu, tập đánh giá và kiểm soát rò rỉ
3.1 Nguồn dữ liệu được phép
Các phép thử sử dụng dữ liệu đã được FID-012 cho phép:
- LineVue train_dev: chỉ dùng theo mục đích và trạng thái đã ghi trong FID-012; dữ liệu good train_fit chỉ được dùng để xây bộ nhớ hoặc huấn luyện các phương pháp normal-only nếu FID-012 cho phép.
- Hydro DEV20: dùng để phát triển và kiểm tra quy trình, theo split và điều kiện của nguồn dữ liệu.
- Tập chẩn đoán P0b: chỉ dùng cho các phép đo được FID-012 cho phép; các dấu vùng do Andy đánh dấu được coi là diagnostic annotations, không phải nhãn ground truth chuyên gia.
- Gold hoặc hold/TEST: không được tự ý dùng. Việc một tập đã được mở, xem, dùng trong báo cáo hoặc dùng để chọn cấu hình phải được ghi nhận trước khi quyết định nó còn đủ độc lập cho một phép thử hay không.
Mọi EXP phải ghi rõ danh sách ảnh/nhóm được dùng, split, nguồn nhãn, trạng thái “đã xem/đã dùng để ra quyết định” và hash manifest. Không được coi một lần chấm điểm đơn lẻ là bằng chứng rằng holdout vẫn mù.
3.2 Đối chứng công bằng
Các nhánh E1 phải dùng chung, trong phạm vi khả thi:
- cùng danh sách ảnh và cùng group split;
- cùng phiên bản ảnh/crop cáp và cùng cache mask cáp đã được FID-012 xác nhận;
- cùng hệ quy chiếu tọa độ đầu ra, phép chiếu bản đồ bất thường về ảnh gốc và quy tắc gom vùng của FID-012;
- cùng chỉ số đánh giá và cùng phương pháp ước lượng độ bất định theo nhóm.
Nếu một phương pháp yêu cầu đầu vào, tiền xử lý hoặc tập huấn luyện khác, khác biệt đó phải được nêu rõ; không được mô tả các kết quả là so sánh trực tiếp nếu chúng không còn tương đương.
3.3 Phân biệt hai loại kết quả
Báo cáo phải tách:
1. Detector-only: dùng cùng cache cáp/ROI đã cố định để so năng lực phát hiện bất thường bên trong vùng cáp.
2. End-to-end: bao gồm khả năng tự tạo hoặc tìm vùng cáp của từng phương pháp, nếu có.
Không gộp hai loại kết quả thành một bảng xếp hạng duy nhất. Sai sót của bộ tách cáp có thể che khuất hoặc làm sai lệch chất lượng detector.
4. Thiết kế thí nghiệm
4.1 E1 — Đối chứng encoder và anomaly detection
4.1.1 Các nhánh
Nhánh	Dữ liệu học/bộ nhớ	Vai trò	Điều kiện
Qwen3-VL 2B + kNN	Không huấn luyện trên nhãn lỗi; dùng cấu hình FID-012/EXP-028 đã có	Baseline hiện tại	Không chạy lại nếu artefact đủ và tương thích; ghi chính xác cấu hình được đem so
DINOv2-small + kNN	Theo quy trình bộ nhớ của baseline; không dùng nhãn lỗi để học	Đối chứng encoder	Ghi checkpoint, license, độ phân giải, lớp feature, chuẩn hóa và kNN
PatchCore (anomalib)	good train_fit được phép dùng	AD normal-reference	Ghi backbone, layers, sampling/coreset, distance, post-processing và ngưỡng
Enhanced-PatchCore	Theo phương pháp và số ảnh nominal của implementation được xác minh	Đối chứng nghiên cứu có điều kiện	Chỉ chạy nếu đạt toàn bộ gate §4.1.3
EfficientAD (anomalib)	good train_fit; tập calibration/ngưỡng tách riêng theo FID-012	AD normal-only có huấn luyện	Ghi kiến trúc, epoch, kích thước, seed, dữ liệu calibration và checkpointLưu ý thuật ngữ: PatchCore và EfficientAD không phải strict zero-shot. Chúng sử dụng ảnh nominal của LineVue để xây bộ nhớ hoặc huấn luyện. Trong báo cáo, gọi chúng là normal-reference/normal-only AD, không gọi là zero-shot.
4.1.2 Đầu vào và quy trình
1. Đóng băng manifest, group split, cache ROI/mask cáp và phiên bản code trước khi chạy.
2. Chạy các nhánh tuần tự trên GPU; không giả định RTX 2060 6 GB có thể giữ Qwen và AD cùng lúc.
3. Với mỗi nhánh, tạo anomaly score cấp ảnh và anomaly map cấp pixel nếu phương pháp hỗ trợ.
4. Chuyển anomaly map về tọa độ ảnh gốc bằng adapter đã kiểm thử; ghi transform và kiểm tra tính khứ hồi.
5. Áp dụng cùng quy tắc gom vùng FID-012 khi so pointing hit hoặc các chỉ số vùng. Không tinh chỉnh quy tắc gom vùng riêng cho từng nhánh trên tập đánh giá.
6. Lưu artefact có thể tái lập: config, seed, phiên bản thư viện, commit code, checkpoint/hash, manifest/hash, map/score đầu ra và log tài nguyên.
4.1.3 Gate riêng cho Enhanced-PatchCore
Enhanced-PatchCore chỉ được chạy nếu đáp ứng đủ các điều kiện sau:
1. Định danh phương pháp: ghi commit repo, checkpoint/backbone, cách trích đặc trưng, coreset, khoảng cách, tạo anomaly map, post-processing và điểm khác PatchCore gốc. Không dùng tên “Enhanced-PatchCore” cho một biến thể tự thiết kế chưa được đối chiếu với implementation nguồn.
2. Rà soát license: xác minh license code, backbone/checkpoint, dependency và điều kiện sử dụng dữ liệu. License code của repo không tự động bao phủ weights hoặc dataset. Chỉ cho phép chạy nội bộ khi các điều kiện dùng nội bộ đã được rà soát; bàn giao hoặc sử dụng thương mại cần rà soát riêng.
3. Sanity check tái lập: kiểm tra khả năng chạy và đánh giá trên split/phương thức được mô tả trong repo/bài báo, nếu có thể tiếp cận. Ghi sai khác về dữ liệu, preprocessing, metric và kết quả. Nếu không tái lập được, ghi rõ lý do và không dùng số công bố làm chuẩn xác nhận implementation.
4. Tương thích phần cứng: đo VRAM/RAM, thời gian xây bộ nhớ và inference thực tế trên môi trường LVL. Nếu không chạy được trong giới hạn tài nguyên, dừng nhánh.
Repo CableInspect-AD mô tả Enhanced-PatchCore là một nhánh riêng và công bố kết quả trên benchmark của họ; những kết quả đó không phải bảo đảm hiệu năng trên LineVue. Repo cũng báo cáo các phương pháp VLM/WinCLIP trong thiết lập zero-shot và Enhanced-PatchCore trong thiết lập 100-shot, vì vậy phải giữ đúng phân biệt này khi trích dẫn benchmark.
4.1.4 Chỉ số E1
Báo cáo từng chỉ số riêng, không tạo một “điểm tổng” tùy ý:
- image-level AUROC; bổ sung AUPR nếu nhãn và prevalence cho phép;
- false-positive rate trên ảnh nominal/good, với định nghĩa ngưỡng được ghi rõ;
- pointing hit theo group trên tập diagnostic annotations, ghi rõ đây là đánh giá chẩn đoán, không phải ground truth chuyên gia;
- nếu có mask gold phù hợp: coverage/recall vùng, IoU hoặc precision, đồng thời báo diện tích mask để nhận diện hiện tượng mask quá lớn;
- độ ổn định theo group/run/domain; khoảng tin cậy hoặc bootstrap phải lấy group làm đơn vị, không bootstrap các frame liên tiếp như quan sát độc lập;
- VRAM peak, RAM, thời gian inference/ảnh, thời gian xây bộ nhớ hoặc train, kích thước artefact;
- tỷ lệ lỗi và loại lỗi: không tìm thấy cáp, vùng bất thường ngoài cáp, nền/lượt chụp chi phối, map rỗng, vùng đề xuất quá lớn, lỗi chuyển tọa độ.
Nếu một metric không xác định được (ví dụ AUROC trong một group chỉ có một lớp), phải ghi “không xác định” thay vì gán giá trị.
4.1.5 Kết luận E1
E1 đưa ra một trong ba khuyến nghị:
1. Dừng nhánh đối chứng: không có bằng chứng đủ hữu ích hoặc chi phí/độ ổn định không phù hợp.
2. Tiếp tục nghiên cứu, chưa tích hợp: có tín hiệu đáng xem xét nhưng cần dữ liệu, đánh giá hoặc kiểm chứng thêm.
3. Đề xuất FID sửa đổi: đề nghị Andy phê duyệt một FID riêng để thay đổi hoặc bổ sung thành phần pipeline.
Không thay Qwen-kNN chỉ vì AUROC trên dev cao hơn. Quyết định phải xem xét đồng thời vị trí vùng, false positives trên good, ổn định theo nhóm, khả năng tái lập, chi phí và rủi ro dữ liệu. Mọi thay đổi pipeline là quyết định mới, không nằm trong quyền tự động của FID-013.
4.2 E2 — Qwen3-VL 2B so sánh hai ảnh
4.2.1 Câu hỏi
Kiểm tra khả năng Qwen phát hiện bất thường bằng so sánh ảnh tham chiếu với ảnh cần kiểm tra, không giả định rằng prompt này tương đương nhãn “defect” của khách hàng.
4.2.2 Thiết kế pilot
- Mục tiêu khoảng 100 cặp, nếu đủ cặp hợp lệ; báo số cặp thực tế và lý do loại.
- Có hai loại cặp: lỗi–good và good–good; nhãn cặp phải được xác định trước, có nguồn và mức chắc chắn.
- Ưu tiên cùng lượt chụp và cùng vị trí dọc cáp sau căn chỉnh; cách nhau ít nhất 30 frame theo quy tắc đã khóa. Không để các cặp trùng lặp hoặc gần trùng thuộc cùng nhóm bị tính như bằng chứng độc lập.
- Dùng Qwen3-VL 2B với prompt PR-F3 đã khóa trước. Chạy cả hai thứ tự ảnh.
- Lưu nguyên văn prompt, model/version, ảnh đầu vào, câu trả lời thô, parser và lỗi API/inference.
Prompt dự kiến:
Image 1 shows a normal cable. Does image 2 show any damage, dirt, deposit or abnormal mark that is not in image 1? Answer yes or no.

Prompt này bao hàm “damage, dirt, deposit or abnormal mark”; do đó có thể rộng hơn định nghĩa lỗi vận hành của khách hàng. Báo cáo phải giữ nguyên giới hạn diễn giải này.
4.2.3 Phân tích và quy tắc giữ/bỏ
Báo ma trận kết quả theo:
- loại cặp;
- thứ tự ảnh;
- tính nhất quán khi đảo thứ tự;
- tỷ lệ “yes” trên good–good;
- tỷ lệ phát hiện trên lỗi–good;
- câu trả lời không hợp lệ/không rõ.
Quy tắc pilot: chỉ giữ để nghiên cứu tiếp nếu kết quả nhất quán khi đảo thứ tự đạt ít nhất 80% và có khả năng phân biệt lỗi–good với good–good theo bảng kết quả. Nếu không đạt, bỏ nhánh trong phạm vi FID-013; không sửa prompt sau khi xem kết quả rồi tuyên bố đây vẫn là pilot đã khóa. Ngưỡng 80% là quy tắc sàng lọc nội bộ, không phải tiêu chuẩn chất lượng sản phẩm.
4.3 E3 — SAM 3 mask-first trên Hydro
4.3.1 Câu hỏi
Kiểm tra xem SAM 3, khi được cung cấp lưới point prompt mà không có detector đề xuất lỗi, có tạo các mask đủ phủ vùng lỗi gold để làm nguồn proposal hay không.
4.3.2 Quy trình
1. Chạy trên Hydro DEV20 để chọn mật độ/lưới point và quy tắc loại mask trùng.
2. Khóa cấu hình sau DEV20 trước khi đánh giá tập gold được phép.
3. Đo coverage: tỷ lệ lỗi gold có ít nhất một mask proposal với IoU ≥ 0.3; báo thêm tỷ lệ với IoU ≥ 0.5.
4. Báo số proposal trên mỗi frame, diện tích proposal, tỷ lệ proposal không giao với lỗi gold và tỷ lệ lỗi không được proposal phủ.
5. Ghi rõ các lỗi gold là box, polygon hay mask; không tính IoU giữa hai dạng hình học khác nhau nếu chưa định nghĩa phép chuyển đổi.
6. Báo riêng kết quả theo nhóm lỗi và group/cable; không xem các lỗi trong cùng chuỗi frame là độc lập.
4.3.3 Quy tắc dừng
Nếu coverage thấp, số proposal quá lớn, hoặc proposal chủ yếu bám vào cấu trúc bình thường của cáp, kết luận “mask-first chưa khả thi trong cấu hình đã thử” và dừng nhánh. Không tự động mở rộng mật độ point hoặc chỉnh tham số trên gold để cứu kết quả.
4.4 E4 — VLM lớn làm mốc đối chứng
4.4.1 Mục tiêu
Ước lượng một mốc đối chứng cho khả năng zero-shot của VLM lớn trên LineVue, không xem đây là phương án mặc định để triển khai.
4.4.2 Điều kiện trước khi chạy
Andy phải phê duyệt:
- model/API và phiên bản cụ thể;
- ngân sách tối đa và giới hạn số ảnh/lần gọi;
- prompt (tối đa 1–2 prompt khóa trước);
- quyền gửi ảnh LineVue tới nhà cung cấp, nơi xử lý, lưu giữ và điều khoản dữ liệu theo QĐ 36;
- tập ảnh được phép và trạng thái độc lập của tập đó.
Nếu chưa được phê duyệt model, chi phí hoặc quyền dữ liệu, E4 được hoãn; không thay bằng một API khác theo quyết định của người thực hiện.
4.4.3 Đánh giá
- Chỉ dùng tập chẩn đoán P0b đã đóng băng và được phép; không dùng P0c/hold/TEST.
- Nếu model trả score: báo AUROC/AUPR khi có thể tính hợp lệ, cùng các chỉ số vùng được hỗ trợ.
- Nếu model chỉ trả câu trả lời phân loại: báo precision, recall, F1 theo ngưỡng/quy tắc đã khóa và pointing hit nếu có tọa độ vùng.
- Ghi model/version, prompt, cấu hình API, thời điểm chạy, chi phí, lỗi, ảnh đã gửi và cách xử lý dữ liệu.
- Không dùng đầu ra làm nhãn gold, không sửa prompt theo từng ảnh, không chọn ví dụ thành công để thay cho đánh giá toàn tập.
5. Quy tắc phân tích và báo cáo chung
1. Báo toàn bộ cấu hình đã chạy, kể cả kết quả không thuận lợi; ghi rõ cấu hình thử nghiệm, cấu hình bị loại và lý do.
2. Không chọn winner bằng một metric duy nhất. AUROC dev cao không đủ để kết luận nhánh phù hợp sản phẩm.
3. Tách exploratory/dev khỏi holdout. Nếu tập đã được dùng để chọn cấu hình, phải ghi là dev/exploratory; không tiếp tục gọi là đánh giá độc lập.
4. Ước lượng độ bất định theo group. Dùng group/run/cable hoặc đơn vị độc lập đã xác định trong FID-002/FID-012; không coi frame liền kề là mẫu độc lập.
5. Báo cáo lỗi và độ phủ dữ liệu. Ghi số ảnh, số group, số lỗi/nominal, số lớp, số trường hợp metric không xác định và các trường hợp pipeline thất bại.
6. Không đưa ra kết luận nhân quả về encoder/model nếu các nhánh khác nhau về crop, resolution, split, ngưỡng hoặc tiền xử lý.
7. Lưu khả năng tái lập: commit, environment, config, seed, manifest/hash, checkpoint/license, kết quả thô và script tính metric.
6. Kiểm thử bổ sung
Ngoài các kiểm thử và hợp đồng chung được FID-012 quy định, FID-013 cần:
- Adapter anomaly map: kiểm tra chuyển map của từng AD model sang định dạng FID-012; xác nhận chiều, kích thước, transform và phép chiếu về ảnh gốc.
- Coordinate round-trip: dùng ảnh test tổng hợp có điểm/vùng biết trước để kiểm tra tọa độ sau crop/resize/transform và khi chuyển ngược.
- E1: kiểm tra tái lập score/map trên cùng artefact; kiểm tra không dùng ảnh ngoài manifest; kiểm tra group-level metrics và trường hợp metric không xác định.
- E2: kiểm tra cặp cùng group, khoảng cách frame, nhãn cặp, đảo thứ tự và parser câu trả lời.
- E3: kiểm tra loại proposal trùng, tính toán IoU/coverage và số proposal/frame.
- E4: kiểm tra khóa prompt/model, ngân sách, danh sách ảnh được phép gửi và log chi phí.
- Tài nguyên: đo peak VRAM/RAM và thời gian trên máy thực tế; không suy ra từ cấu hình phần cứng lý thuyết.
7. Rủi ro, điều kiện và câu hỏi phê duyệt
7.1 Rủi ro
- License chưa đủ: license của code không chứng minh quyền dùng checkpoint/backbone/dependency hoặc quyền thương mại. Trước khi rà soát đầy đủ, chỉ chạy theo phạm vi nội bộ được phép.
- GPU hạn chế: RTX 2060 6 GB có thể không đủ cho một số cấu hình; chạy tuần tự, ghi peak memory và dừng khi vượt giới hạn an toàn.
- Dữ liệu/holdout bị sử dụng trước: một tập đã xuất hiện trong báo cáo hoặc được dùng chọn tham số có thể không còn độc lập. Cần audit trước khi dùng lại.
- Nhãn khách hàng mơ hồ: “anomaly” không nhất thiết đồng nghĩa “defect/nonconforming”. Các metric phải phản ánh đúng định nghĩa nhãn và ghi nhận trường hợp bất đồng.
- Diagnostic annotations không phải gold: vùng do Andy đánh dấu hỗ trợ đánh giá định hướng, không thay thế đánh giá chuyên gia.
- Benchmark ngoài không chuyển giao trực tiếp: kết quả CableInspect-AD/Hydro không chứng minh hiệu năng trên LineVue.
7.2 Andy cần phê duyệt
1. E1: đồng ý chạy sau gate P0 của FID-012? Có giới hạn thời gian/GPU cho từng nhánh không?
2. Enhanced-PatchCore: có cho phép thực hiện sanity check repo/license trước khi quyết định chạy LineVue không?
3. E2: có giữ pilot so hai ảnh sau khi có kết quả E1, hay hoãn để tránh phân tán nguồn lực?
4. E3: có cần pilot mask-first trên Hydro không, hay bỏ để tập trung E1?
5. E4: chọn model/API và ngân sách, hoặc hoãn tới khi có kết quả E1?
6. Tập đánh giá: xác nhận tập chẩn đoán nào được phép dùng và tập nào đã bị xem/đã dùng để ra quyết định.
8. Đề xuất phương án khác tối ưu — đặt ngoài phạm vi FID-013
Phần này là đề xuất nghiên cứu để Andy xem xét, không phải quyết định triển khai và không thay đổi pipeline chính.
8.1 Đề xuất ưu tiên: so sánh các detector zero-shot/normal-reference theo từng vai trò
Thay vì mở rộng đồng thời nhiều nhánh không cùng bản chất, nên tổ chức một vòng thử nghiệm nhỏ, phân tầng theo câu hỏi:
Phương án	Chế độ	Vai trò phù hợp trong LVL	Hạn chế cần kiểm chứng
AnomalyCLIP	Zero-shot theo thiết lập phương pháp; không cần nhãn lỗi LineVue để chạy	Tạo anomaly score/map làm proposal cho vùng nghi ngờ	Domain shift, chất lượng localization trên bề mặt cáp, yêu cầu checkpoint/license
WinCLIP	Zero-shot; biến thể WinCLIP+ sử dụng normal reference	Đối chứng VLM/CLIP-based anomaly localization	Có thể nhạy với texture, crop và điều kiện chụp; kiểm tra VRAM/độ phân giải
PatchCore	Normal-reference; cần ảnh nominal train_fit	Baseline AD công nghiệp có anomaly map; phù hợp so với kNN hiện tại	Cần memory/coreset; nhạy với crop và phân phối ảnh good
EfficientAD	Normal-only training	Đối chứng khi cần tốc độ inference	Cần train và kiểm soát calibration; tài nguyên và độ ổn định phải đo
Grounding DINO + SAM 3	Open-vocabulary detection + segmentation; không phải anomaly detector	Thử tìm cáp/ROI hoặc đối tượng được mô tả bằng text, sau đó phân đoạn	Không nên kỳ vọng Grounding DINO tự phát hiện vết xước/khuyết tật không có tên lớp rõKhuyến nghị thực tế: trước hết thử một nhánh zero-shot localization (AnomalyCLIP hoặc WinCLIP) và một nhánh normal-reference (PatchCore). Giữ EfficientAD là nhánh sau nếu tốc độ là vấn đề. Grounding DINO chỉ nên thử như công cụ định vị cáp/ROI khi cache mask cáp của FID-012 không đủ tin cậy; không đưa nó vào bảng xếp hạng detector lỗi.
8.2 Thiết kế so sánh tối giản
Để tránh EXP phình rộng, đề xuất một vòng screening:
1. Khóa baseline: Qwen-kNN hiện tại từ artefact đã có, không tối ưu lại.
2. Chọn tối đa hai đối chứng ban đầu: một zero-shot map (AnomalyCLIP hoặc WinCLIP) và PatchCore normal-reference.
3. Detector-only trước: dùng cùng ROI cáp cố định, cùng manifest và cùng metric; chỉ chạy end-to-end nếu detector-only cho thấy tín hiệu đáng tiếp tục.
4. Không tune trên gold/holdout: tham số chỉ được chọn trên DEV được phép; giữ báo cáo toàn bộ cấu hình.
5. Ghi điều kiện checkpoint/license và tài nguyên trước khi chạy.
6. Chỉ mở nhánh thứ ba nếu hai nhánh đầu không trả lời được câu hỏi thực tế hoặc có lý do kỹ thuật được Andy phê duyệt.
Nếu cần định vị cáp bằng mô hình khác, đánh giá riêng chất lượng cable ROI; không quy lỗi localization cáp thành lỗi detector bất thường.
8.3 Vì sao đây là phương án tối ưu hơn
- Giảm số nhánh và thời gian GPU trước khi có bằng chứng ban đầu.
- So sánh đúng hai loại phương pháp khác nhau: zero-shot anomaly localization và normal-reference AD.
- Tách bài toán “cáp nằm ở đâu?” khỏi “vùng nào bất thường?”.
- Giảm nguy cơ chọn model theo AUROC dev đơn lẻ, trong khi bỏ qua false positives, vị trí vùng, độ ổn định theo group và chi phí.
- Không làm thay đổi pipeline chính, không biến thử nghiệm thành cam kết sản phẩm.
8.4 Điều kiện chuyển đề xuất thành công việc chính thức
Nếu Andy đồng ý phương án ở §8, cần tạo FID/EXP bổ sung hoặc sửa FID-013 để xác định chính xác:
- model, repo, commit, checkpoint và license;
- split/manifest được phép;
- quy trình detector-only và end-to-end;
- metric, cách tính CI theo group và quy tắc chọn cấu hình;
- tiêu chí dừng, ngân sách GPU/API và artefact phải lưu.
Cho đến khi có phê duyệt, §8 chỉ là khuyến nghị; các nhánh mới không tự động được phép chạy.
9. Lịch sử phiên bản
Version	Date	Thay đổi
v0.3	2026-10-17	Viết lại mục tiêu/phạm vi; phân biệt strict zero-shot với normal-reference; bổ sung kiểm soát tập đánh giá, so sánh detector-only/end-to-end, quy tắc metric và tái lập; chuẩn hóa gate Enhanced-PatchCore; thêm phương án nghiên cứu tối giản ở cuối, không thay pipeline chính
v0.2	2026-10-17	Tách E1a PatchCore và E1b Enhanced-PatchCore; thêm điều kiện định danh, license và sanity check; bổ sung chỉ số, artefact và các kết cục
v0.1	2026-10-17	Bản đầu: E1 đối chứng encoder/AD; E2 so hai ảnh; E3 SAM mask-first trên Hydro; E4 mốc VLM lớn10. Tài liệu tham chiếu
- LVL-FID-012, Stage 0 pipeline chính Qwen + SAM 3, phiên bản được phê duyệt hiện hành.
- LVL-CONS-025, Stage 0: làm trước/thử sau.
- LVL-CONS-026, review pilot FID-012.
- LVL-RPT-016, tổng hợp tư vấn Stage 0.
- CableInspect-AD code repository: https://github.com/mila-iqia/cableinspect-ad-code — dùng để định danh và kiểm tra implementation Enhanced-PatchCore; cần rà soát trực tiếp repo, checkpoint và license trước khi chạy.



Tách quyết định phê duyệt khỏi đề xuất nghiên cứuThu hẹp hoặc phân kỳ E1–E4

=================

Qwen3-VL và SAM 3; chỉ là 1 phơng án. cho tôi biết phương án khác tối ưu khác cũng zeroshot như tình huống này
Đúng. Qwen3-VL + SAM 3 chỉ là một phương án, không nên khóa kiến trúc LVL quanh nó trước khi so các hướng khác.

Với LineVue hiện tại — ảnh cáp 1920×1080, nhãn khách chỉ anomaly/good, chưa có defect box/mask đáng tin, defect nhỏ và kéo dài, các ảnh liên tiếp có thể thuộc cùng một lỗi vật lý — tôi sẽ so sánh các phương án theo 3 việc riêng:

Detect: ảnh nào khác thường so với ảnh “good”?

Localize: khác thường ở đâu trên cáp?

Segment: có tạo được mask hữu ích cho người duyệt không?

Không có mô hình zero-shot nào được bảo đảm tối ưu cho dữ liệu cáp LineVue chỉ từ kết quả benchmark công khai. Nên chọn bằng pilot cùng split và cùng metric, không dựa vào điểm MVTec rồi suy ra hiệu quả LineVue.

Các phương án đáng đem vào pilot
Phương án

Zero-shot theo nghĩa nào?

Phát hiện ảnh bất thường

Định vị vùng

Mask

Nhận xét cho LineVue

1. WinCLIP / WinCLIP+

Zero-shot; WinCLIP+ dùng một ít ảnh normal tham chiếu

Có

Có heatmap

Heatmap, không phải mask defect chuẩn

Đối chứng VLM anomaly phù hợp; cần thử trên cáp, nhất là vết nhỏ/dài. WinCLIP công bố zero-shot trên MVTec/VisA, nhưng đó không phải LineVue. 

arxiv.org
+1

2. AnomalyCLIP

Zero-shot trên target; model được huấn luyện trước trên các dataset phụ trợ

Có

Có anomaly map

Có thể tạo vùng/segmentation map

Rất đáng thử vì được thiết kế cho anomaly, thay vì VLM tổng quát nhận diện ngữ nghĩa. Tuy vậy, pretrained trên domain khác vẫn có thể hụt với cáp bện/ánh sáng LineVue. 

proceedings.iclr.cc
+1

3. PatchCore

Không “zero-data”: không fine-tune gradient, nhưng cần ảnh good của chính target làm memory

Có

Có patch anomaly map

Heatmap có thể threshold thành mask thô

Baseline mạnh khi có normal reference. Dễ giải thích: bất thường là patch khác các patch normal đã lưu. Bài gốc nhắm industrial anomaly và localization. 

openaccess.thecvf.com

4. PaDiM

Tương tự PatchCore: cần ảnh normal target, thường không fine-tune end-to-end

Có

Có

Heatmap

Baseline đơn giản theo phân phối đặc trưng patch; đáng làm nếu muốn so phương pháp normal-only nhẹ hơn. Không phải zero-shot tuyệt đối. 

GitHub

5. Grounding DINO → SAM 2/3

Open-vocabulary zero-shot theo câu mô tả đối tượng; không phải anomaly detector

Tìm object/box theo text

Box

SAM tạo mask từ box/point

Thử tốt cho tách cáp hoặc vật thể được mô tả; không nên kỳ vọng tự phát hiện “vết xước bất thường” nếu prompt không mô tả rõ. Grounding DINO là open-set detector; SAM 3 nhận text/exemplar/visual prompts. 

GitHub
+1

6. EfficientAD

Không zero-shot target: học đặc trưng normal từ ảnh target

Có

Có

Heatmap

Không đưa vào nhóm zero-shot nghiêm ngặt; có thể là nhánh “normal-only, ít huấn luyện” nếu cho phép dùng train_fit good. Tập trung tốc độ. 

openaccess.thecvf.com

Phân biệt quan trọng: nếu “zero-shot” nghĩa là không dùng bất kỳ ảnh LineVue nào để xây/hiệu chỉnh detector, ưu tiên WinCLIP và AnomalyCLIP. Nếu Andy chấp nhận dùng 586 ảnh good train_fit làm tham chiếu nhưng không dùng defect labels hay train gradient, PatchCore/PaDiM có thể phù hợp hơn với bản chất cold-start. Chúng vẫn không cần defect annotations, nhưng không phải zero-shot tuyệt đối.

Tôi sẽ ưu tiên thử 3 pipeline thay thế
A. AnomalyCLIP → anomaly map → điểm/box → SAM
Đối chứng zero-shot ưu tiên
AnomalyCLIP tạo bản đồ nghi bất thường, không cần học từ ảnh LineVue trong giai đoạn pilot.

Lấy vùng score cao làm proposal; sau đó SAM 3 hoặc SAM 2 tạo mask.

Qwen chỉ dùng sau cùng để mô tả vùng, không dùng làm detector chính.

Vì sao thử: AnomalyCLIP được thiết kế để tập trung vào abnormality/normality thay vì chỉ nhận diện danh tính vật thể. 

proceedings.iclr.cc

B. WinCLIP → anomaly map → điểm/box → SAM
Zero-shot VLM anomaly baseline
Dùng WinCLIP để chấm ảnh và heatmap ở nhiều cửa sổ/patch.

Đối chiếu WinCLIP với AnomalyCLIP trên đúng các ảnh LineVue.

Không mặc định dùng prompt “scratch” hoặc taxonomy cụ thể; bắt đầu với normal/abnormal prompts chuẩn của phương pháp, rồi khóa prompt.

Vì sao thử: WinCLIP được công bố cho zero-/few-shot anomaly classification và segmentation, nhưng kết quả benchmark công khai không đảm bảo cho cáp LineVue. 

arxiv.org

C. PatchCore trên ảnh cáp đã tách → anomaly map → SAM
Normal-reference baseline
Tạo memory bank từ ảnh good train_fit בלבד.

Đánh giá score/map trên train_dev; không dùng hold để chọn backbone, coreset hay ngưỡng.

So sánh với Qwen-kNN. Đây là đối chứng quan trọng vì cả hai đều dựa trên khoảng cách tới đặc trưng normal, nhưng encoder và cách xây memory khác nhau.

Vì sao thử: PatchCore được đề xuất cho industrial anomaly detection với memory bank patch-feature của mẫu nominal, đồng thời hỗ trợ localization. 

openaccess.thecvf.com

Còn Grounding DINO thì dùng ở đâu?
Tôi sẽ thử Grounding DINO chủ yếu cho tách cáp bằng prompt kiểu “braided metal power cable”, rồi dùng mask cáp làm vùng giới hạn cho detector anomaly. Không xếp nó ngang hàng với AnomalyCLIP/PatchCore về phát hiện lỗi: open-vocabulary object detection trả lời “vật thể được mô tả nằm ở đâu”, không trực tiếp trả lời “đoạn cáp này có bất thường không”. 

GitHub

Tương tự, SAM 3 có thể nhận text, exemplar, box hoặc point để segment đối tượng; nhưng mask SAM không tự chứng minh vùng được segment là defect. 

ai.meta.com

Pilot so sánh nên thiết kế thế nào?
Tôi đề nghị FID-013 có một ma trận nhỏ, không triển khai tất cả biến thể ngay:

ID

Detector / anomaly map

Tách cáp

Mask defect

E1

Qwen-kNN hiện tại

PR-S0 hiện tại

SAM 3

E2

AnomalyCLIP

cùng cable mask đã cache

SAM 3

E3

WinCLIP

cùng cable mask đã cache

SAM 3

E4

PatchCore

cùng cable mask đã cache

SAM 3

E5

Grounding DINO

detector tự tìm cáp

Không dùng cho defect mask; chỉ đánh giá cable localization

Để pilot không bị đánh tráo bởi preprocessing, nên chạy hai lượt:

Detector-only: cố định cùng cable mask, cùng ảnh, cùng split; so image AUROC, FP trên good, pointing hit theo nhóm.

End-to-end: cho từng phương án dùng bước tách cáp riêng; đo thêm tỷ lệ tách cáp thất bại và tác động lên detector.

Với mask defect, trước hết so SAM bằng cùng prompt points/boxes trên các detector khác nhau. Sau đó mới kiểm tra end-to-end proposal → SAM. Như vậy biết hệ thống kém do detector định vị sai hay do SAM tạo mask sai.

Thứ tự tôi chọn cho LineVue
AnomalyCLIP và WinCLIP — để kiểm tra có detector zero-shot anomaly nào vượt Qwen-kNN không.

PatchCore — nếu Andy chấp nhận normal-reference từ good train_fit; đây có thể là đối chứng thực dụng rất quan trọng.

Grounding DINO — riêng cho bài toán tách cáp, không thay anomaly detector.

EfficientAD/PaDiM — chỉ thêm nếu mở rộng phạm vi từ strict zero-shot sang normal-only adaptation.

Đừng chọn mô hình thắng chỉ bằng AUROC. Trên LineVue, tiêu chí thực tế nên là pointing hit theo nhóm + false-positive trên ảnh good + thời gian người duyệt + tài nguyên GPU. AUROC hiện tại của Qwen-kNN khoảng 0,71 được đo trên dev đã thử nhiều cấu hình, nên xem là kết quả khám phá có thể lạc quan, không phải mốc độc lập.

Nếu muốn, nội dung trên có thể được chuyển thành một mục E1–E4 cụ thể để chèn vào FID-013, gồm câu hỏi nghiên cứu, protocol, metric, điều kiện dừng và bảng quyết định.