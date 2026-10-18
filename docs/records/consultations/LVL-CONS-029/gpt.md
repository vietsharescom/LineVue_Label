Nhận định sơ bộ
FID-013 v0.5 đã tiến bộ rõ: phân biệt zero-shot với normal-reference, đặt benchmark ở vai trò nghiên cứu, khóa tập dữ liệu và chỉ số, đồng thời giới hạn vòng 1. Tuy nhiên, chưa nên duyệt để chạy nguyên văn. Có một số điểm kỹ thuật và thiết kế benchmark cần sửa trước, đặc biệt:
- “DINOv2-kNN” không đồng nghĩa “AnomalyDINO”; cần tránh gán tên phương pháp sai.
- Dùng “cùng ô cáp” chưa bảo đảm công bằng giữa mô hình có patch/token khác nhau; quy tắc “≤ khoảng 16 px ảnh gốc” chưa được định nghĩa đủ để thực thi.
- AUROC trong lượt có thể phù hợp với QĐ 39, nhưng phải kiểm tra chính xác định nghĩa stage0.auroc_within_runs, cách xử lý lượt chỉ có một lớp, và liệu mốc 0,612/0,843 có cùng manifest/phiên bản.
- Đối chiếu Qwen-kNN từ EXP-030/028 cần xác nhận artefact và cấu hình thực sự tồn tại; không nên ghi “lấy số” như thể đã có kết quả tái lập nếu chưa có.
- Các con số CableInspect-AD, license và cấu hình Enhanced-PatchCore cần đối chiếu trực tiếp với paper/repo; không nên dựa vào phần “V1” chưa kèm trích dẫn cụ thể trong FID.
Tôi sẽ tách dưới đây (A) điểm cần xác minh nguồn, (B) lỗi/thiếu trong thiết kế, và (C) quyết định cuối cùng nên ghi vào FID-013.## A. Cross-check các khẳng định kỹ thuật và nguồn
1. WinCLIP: phân biệt đúng zero-shot và few-shot
Paper CVPR 2023 mô tả WinCLIP cho cả zero-shot và few-normal-shot; WinCLIP+ tận dụng ảnh normal tham chiếu. Số paper nêu cho MVTec/VisA là benchmark trên những bộ đó, không phải dự báo LineVue. Anomalib 2.7.0 cũng có WinClip với k_shot=0 là zero-shot, k_shot>0 là few-shot, và đầu vào được quy định ở kích thước 240×240. Vì vậy FID cần khóa rõ phiên bản anomalib, k_shot=0, preprocessing và cách tạo map; không thể vừa ghi “ô cáp ở độ phân giải gốc của model” vừa bỏ qua transform 240×240 của implementation. 

openaccess.thecvf.com
+1



Sửa: WinCLIP nên được đưa lên vòng 1 cùng AnomalyCLIP nếu câu hỏi RQ3 thực sự là “khách mới chưa có ảnh good”. Lý do để hoãn WinCLIP vì đã có số CableInspect-AD là chưa đủ: số đó là benchmark khác và không thay thế phép đo trên LineVue. Tuy nhiên, nếu tài nguyên hạn chế, có thể chạy một zero-shot CLIP detector trước, rồi chạy detector thứ hai chỉ khi kết quả đầu không phân biệt được câu hỏi nghiên cứu.
2. AnomalyCLIP: zero-shot trên LineVue, nhưng không “zero-training”
Repo chính thức mô tả AnomalyCLIP là zero-shot trên target dataset sau khi model được huấn luyện bằng dữ liệu phụ trợ; README nói các dataset được thử bằng mô hình train một lần trên MVTec AD, ngoại trừ MVTec AD được train trên VisA. Code repo có MIT license. Những điều đó ủng hộ việc gọi nó là zero-shot đối với LineVue, nhưng không có nghĩa checkpoint chưa từng được train, cũng không tự xác nhận quyền thương mại của checkpoint/dữ liệu huấn luyện. 

GitHub
+1



Sửa: ghi riêng ba mục: (i) license code, (ii) license checkpoint/weights, (iii) điều khoản dataset huấn luyện được dùng để tạo checkpoint. Chỉ ghi “MIT” ở dòng code là đúng nhưng chưa đủ cho quyền dùng model trong sản phẩm.
3. DINOv2-small: có khác biệt cần làm rõ giữa model card và upstream
Hugging Face model card cho facebook/dinov2-small hiển thị Apache-2.0. Nhưng repo DINOv2 của Meta có các artefact/weights với điều khoản FAIR Noncommercial Research License. Không nên suy từ license một trang hoặc một bản phân phối sang mọi checkpoint DINOv2. 

Hugging Face
+1



Sửa: FID ghi model ID chính xác, nguồn tải, revision/commit, file checkpoint và license đi kèm đúng artefact sử dụng. Nếu lấy checkpoint HF thì lưu model card/license tại revision đó; nếu lấy weights upstream thì rà điều khoản upstream. Tạm chỉ nghiên cứu nội bộ cho đến khi xác minh xong.
4. CableInspect-AD / Enhanced-PatchCore: benchmark phải diễn giải có điều kiện
FID-013 đã tự ghi đúng một cảnh báo quan trọng: Enhanced-PatchCore sử dụng khoảng 100 ảnh nominal trong thiết lập nêu ở config, trong khi WinCLIP zero-shot không dùng ảnh LineVue. Do đó so sánh số AUPRO 0.53±0.08 với 0.27±0.06 không trả lời “model nào tốt hơn khi cùng lượng dữ liệu”; nó trả lời một câu hỏi hệ thống khác: hiệu năng trong hai chế độ thông tin khác nhau. Phải kiểm tra paper/config gốc, split, loại ảnh, crop/bỏ nền và metric trước khi trích dẫn con số như bằng chứng cùng miền. Hiện tôi chưa xác minh được toàn bộ các chi tiết repo được chép trong FID v0.5, nên không xác nhận chúng là chính xác chỉ từ văn bản này.
Sửa: coi các số CableInspect-AD là prior evidence, không phải căn cứ xếp hạng vòng 1. E1-C2 vẫn là nhánh vòng 2 có gate, không cần đưa vào vòng 1 để “đối chứng công bằng” với PatchCore nếu chưa tái lập được.
5. “DINOv2-kNN kiểu AnomalyDINO” là cách gọi dễ gây sai
DINOv2 feature extractor + kNN là một baseline tự xây. Nó không tự động là AnomalyDINO—tên phương pháp có thể chỉ một thuật toán/paper cụ thể, với quy trình và kết quả riêng. FID đã nêu AnomalyDINO trong phần nhận xét nhưng không đặc tả phương pháp đó trong E1-B.
Sửa: đặt tên E1-B là DINOv2-small patch-feature kNN (LVL baseline); bỏ cụm “kiểu AnomalyDINO” trừ khi triển khai đúng paper và ghi citation/config tương ứng.
6. Grounding DINO, SAM 3 và detector anomaly là các vai trò khác nhau
Phần phụ lục A nói đúng hướng khi không xem Grounding DINO là detector lỗi. Nếu cần thử, chỉ định nó là cable/ROI localization, sau đó đánh giá chất lượng ROI riêng. SAM 3 là segmentation theo prompt; mask-first trên Hydro là một phép thử proposal, không chứng minh SAM 3 tự phát hiện anomaly. Cần giữ phân biệt này trong báo cáo.

B. Các vấn đề thiết kế cần sửa trước khi duyệt code
B1. Vòng 1 đang nói “3 nhánh” nhưng thực tế có bốn thành phần
§2 ghi “Vòng 1 … 3 nhánh”, nhưng liệt kê E1-A, E1-B, E1-C1 và E1-ZS1: nếu tính baseline Qwen-A là một nhánh, tổng cộng là 4 nhánh; nếu nói “3 nhánh mới”, hãy ghi rõ ba nhánh mới là DINOv2-kNN, PatchCore và AnomalyCLIP, còn Qwen-A là baseline đã có. Nên thống nhất cách đếm xuyên suốt §2, §4 và câu hỏi Andy.
B2. Mốc baseline phải được tái tạo từ artefact, không chỉ trích một con số
FID ghi E1-A “lấy số EXP-030 (A) hoặc EXP-028” và dùng mốc AUROC trong lượt 0,612, AUPR 0,843. Trước khi chạy benchmark, phải kiểm tra:
- EXP-030/028 thực sự có raw per-image scores cho đúng cấu hình Qwen-kNN cần so;
- score được tính trên đúng 296 ảnh, cùng manifest và đúng group/run;
- FID-012 v1.1/QĐ 39 định nghĩa auroc_within_runs như thế nào;
- 0,612 và 0,843 thuộc cùng phiên bản dữ liệu/metric hay không.
Nếu thiếu raw scores, baseline cần được chạy lại đúng một lần trong môi trường đóng băng, dù FID muốn tránh chạy lại. Nếu không, ΔAUROC có thể so hai tập hoặc hai phép tính khác nhau.
B3. AUROC trong lượt: cần ghi công thức và điều kiện xác định
“AUROC trong lượt” là chỉ số chính theo QĐ 39, nhưng FID-013 không định nghĩa đủ:
- AUROC được tính riêng từng run rồi trung bình hay gộp các cặp ảnh trong run?
- các run chỉ có good hoặc chỉ có lỗi được bỏ khỏi phép trung bình, hay xử lý theo cách khác?
- trung bình macro hay weighted theo số ảnh?
- CI ghép cặp theo physical_unit_id có tái lấy mẫu đủ tầng để giữ cấu trúc run không?
Đề nghị FID trích nguyên định nghĩa từ FID-012/QĐ 39, không tự diễn giải lại. Báo số run có AUROC hợp lệ / tổng run, phương pháp gộp, CI và AUROC gộp chỉ là chỉ số tham khảo. Không được xem CI hẹp khi chỉ có 20 group là chắc chắn; số group hữu hiệu và sự phụ thuộc giữa group/run cần được trình bày.
B4. “Cùng ô cáp” vẫn chưa đảm bảo so sánh công bằng
Hiện FID nói cắt ô vuông bằng bề rộng dải cáp, overlap 25%, rồi “mỗi patch/token ≤ ~16 px ảnh gốc”. Nhưng:
- DINOv2-small có patch 14; Qwen vision tokens và CLIP/AnomalyCLIP không nhất thiết có cùng patch geometry;
- WinCLIP trong anomalib dùng input 240×240; Enhanced-PatchCore được ghi 224 px;
- resize cả ô dài/hẹp thành hình vuông có thể biến dạng tỷ lệ; letterbox/pad khác nhau cũng tác động map;
- “≤ ~16 px ảnh gốc” không định nghĩa cách tính khi resize, crop hoặc patch overlap.
Sửa bắt buộc: bỏ “patch/token ≤ ~16 px ảnh gốc” khỏi điều kiện công bằng chung, thay bằng bảng input preprocessing theo model: kích thước crop gốc, resize/letterbox, interpolation, normalization, model input size, feature-map grid, cách map score về tọa độ gốc. Công bằng ở benchmark nên là cùng vùng thông tin và cùng ảnh, không phải ép mọi model có cùng kích thước token.
B5. Threshold và calibration cần được phân biệt
FID ghi ngưỡng vùng riêng từng nhánh lấy từ 10% good để riêng, kể cả zero-shot. Điều này hợp lý như calibration trên ảnh nominal LineVue, nhưng khi đó nhánh zero-shot vẫn không dùng ảnh LineVue để xây detector, song có dùng ảnh LineVue để hiệu chỉnh threshold. Vì vậy:
- “zero-shot” phải định nghĩa là không dùng ảnh LineVue để train/xây detector, và báo riêng calibration nếu có;
- nếu muốn strict zero-shot tuyệt đối, threshold không được chọn bằng LineVue; chỉ dùng score liên tục và báo AUROC, hoặc chọn threshold ngoài LineVue;
- results/heldout_good.txt cần xác nhận không bị dùng để chọn prompt/model/threshold nhiều lần.
Không nên gộp “zero-shot detector” và “threshold calibrated on LineVue” thành một nhãn duy nhất.
B6. Image-level AUROC và pointing hit không cùng độ tin cậy
Pointing hit trên Andy P0b hữu ích nhưng diagnostic. Cần thêm các điều kiện:
- số ảnh/group có annotation hợp lệ, số vùng/điểm và coverage annotation;
- quy tắc hit (điểm nằm trong polygon? bbox? mask? vùng đã nới?);
- top-1/top-3 chọn từ proposal nào, theo score nào;
- ảnh có nhiều lỗi/không thấy lỗi/không thể đánh dấu xử lý ra sao.
Không nên viết “pointing hit theo nhóm” nếu chưa có phép tính/aggregation rõ trong FID-012.
B7. E1-A “mắt Qwen + kNN” có thể không tương đương pipeline chính
Cần phân biệt Qwen-kNN anomaly map với Stage 0 end-to-end Qwen + SAM 3. E1-A là baseline detector, không đại diện toàn bộ pipeline sản phẩm. Nên gọi “Qwen3-VL 2B patch/token feature kNN baseline (detector-only)” và không suy kết luận về SAM 3 hoặc Qwen naming từ E1-A.
B8. E1-C1 PatchCore cấu hình “giống Enhanced-PatchCore” có thể làm méo baseline
PatchCore gốc trong anomalib và Enhanced-PatchCore tùy repo có thể khác preprocessing, feature normalization, thresholding, memory sampling hoặc implementation. Cùng wide_resnet50_2, layer2/3, coreset 0.1, k=9 không đủ để bảo đảm so sánh thuật toán “PatchCore vs Enhanced-PatchCore” công bằng.
Đề nghị:
- E1-C1 dùng PatchCore anomalib 2.7.0 chuẩn, cấu hình được ghi và cố định;
- E1-C2 dùng code/repo Enhanced-PatchCore nguyên trạng sau gate;
- nếu muốn so riêng cải tiến thuật toán, tạo thêm ablation với cùng backbone/input/coreset nhưng chỉ thay phần cải tiến—đây là việc vòng 2, không bắt buộc vòng 1.
B9. “Ảnh lỗi–good” trong E2 cần tránh cặp không có đối chứng phù hợp
Cùng lượt/cách ≥30 frame chưa chắc cùng vị trí, cùng trạng thái ánh sáng hay cùng physical defect. Nên khóa tiêu chí match: vị trí dọc cáp, hướng/độ xoay, scale, exposure và định nghĩa nhãn cặp. Nếu không đủ cặp matched, E2 có thể chỉ đo khác biệt giữa hai ảnh chứ không đo defect comparison. Quy tắc 80% đảo thứ tự là screening heuristic, không phải bằng chứng độ chính xác; FID đã ghi chú đúng, nhưng cần báo confidence interval hoặc ít nhất mẫu số/ số cặp.
B10. E3 chỉ chấm trên 105/494 mask gold cần nói rõ giới hạn
Coverage chỉ được tính trên lỗi có mask chuyên gia; 105/494 không đại diện mặc nhiên cho toàn bộ defect population. Phải báo:
- 105 lỗi thuộc bao nhiêu frame/group/class;
- các mask gold được chọn/annotate theo quy tắc gì;
- denominator là defect instance, không phải frame;
- loại lỗi không có mask gold bị loại khỏi metric, không tính là miss.
Nếu lưới point được chọn trên DEV20, mật độ và mọi postprocessing phải khóa trước gold. “Bỏ trùng IoU >0.8” cần xác định IoU mask với mask và thứ tự xử lý.
B11. E4 gọi là “trần” nhưng không phải upper bound toán học
VLM lớn được gọi là “mốc đối chứng mạnh” hoặc “reference ceiling”, không phải “trần” nếu chỉ thử một model/API/prompt, và càng không phải trần của mọi hệ thống. FID nên đổi wording thành “mốc tham chiếu VLM lớn”. Nếu model trả tọa độ tự do, cần quy định parser, format, lỗi tọa độ và map về ảnh gốc.
B12. License table không thể kết luận “nội bộ ✅” chỉ vì code open-source
Tách rõ license code / pretrained weights / training data / dependencies / output-use terms. Dòng “AnomalyCLIP weights train trên MVTec AD (CC BY-NC-SA)” cần nguồn và xác minh chính xác dataset nào được dùng cho checkpoint cụ thể; README nêu protocol train trên MVTec, ngoại lệ MVTec dùng VisA, nhưng điều đó chưa tự chứng minh checkpoint đang dùng đã train trên bộ nào. 

GitHub




C. Tư vấn cuối cùng: nên duyệt FID-013 theo phiên bản nào?
Kết luận
Tôi khuyến nghị duyệt FID-013 v0.5 về hướng nghiên cứu, nhưng chưa duyệt chạy code theo đặc tả hiện tại. Trước khi bắt đầu GPU benchmark, nên phát hành v0.6 — “protocol locked” với các chỉnh sửa bắt buộc dưới đây.
Không cần viết lại toàn bộ FID từ đầu. V0.5 đã có cấu trúc phù hợp; nên sửa các điểm ảnh hưởng trực tiếp đến tính hợp lệ của kết quả và giảm bớt nhánh chưa cần thiết.
1. Vòng 1 nên thực hiện
Giữ ba đối chứng mới sau baseline Qwen đã có:
1. DINOv2-small patch-feature kNN — trả lời RQ1: đổi encoder nhưng giữ kNN.
2. PatchCore chuẩn anomalib 2.7.0 — trả lời RQ2: đổi thuật toán AD, dùng ảnh good LineVue.
3. AnomalyCLIP zero-shot trên LineVue — kiểm tra kịch bản khách chưa cung cấp ảnh good.
WinCLIP nên được đưa thành đối chứng zero-shot dự phòng của vòng 1, không nhất thiết phải chạy ngay. Nếu AnomalyCLIP không chạy được trên RTX 2060, map không hợp lệ, hoặc kết quả không rõ vì vấn đề implementation, WinCLIP trở thành lựa chọn thay thế. Nếu cả hai chạy được, chỉ nên chạy WinCLIP sau khi đã xem kết quả AnomalyCLIP và có lý do rõ ràng—không mở thêm nhánh chỉ để có bảng benchmark dài hơn.
Enhanced-PatchCore, EfficientAD, PaDiM, E2, E3 và E4 để vòng sau. Đây là cách cân bằng giữa việc có một đối chứng zero-shot thật và giới hạn thời gian/GPU.
2. Trước khi chạy: sửa 6 điểm bắt buộc trong v0.6
Ưu tiên	Sửa	Lý do
P0	Khóa manifest, raw baseline Qwen và định nghĩa AUROC trong lượt theo QĐ 39	Tránh ΔAUROC giữa các cấu hình/tập khác nhau
P0	Sửa tên E1-B thành DINOv2-small patch-feature kNN; bỏ “kiểu AnomalyDINO”	Không gán nhầm tên phương pháp
P0	Viết preprocessing riêng từng model, bỏ quy tắc token “≤~16 px”	Đảm bảo input và tọa độ có thể tái lập
P0	Tách zero-shot detector khỏi threshold calibration trên LineVue	Không làm sai bản chất “zero-shot”
P0	Ghi rõ cách tính pointing hit, FP trên good, CI và group aggregation	Metric phải được code/test trước khi benchmark
P1	Rà checkpoint/license và test inference/VRAM từng model	Tránh tải/chạy model không phù hợp hoặc không được phép
3. Cách diễn giải kết quả cần khóa
Không dùng các câu kết luận nhân quả mạnh như:
- “DINOv2 cao hơn Qwen ⇒ encoder Qwen là nút thắt.”
- “PatchCore cao hơn DINOv2 ⇒ thuật toán AD tốt hơn.”
- “AnomalyCLIP gần PatchCore ⇒ ảnh good khách không cần thiết.”
Nên sửa thành:
- “Trong thiết lập, dữ liệu và preprocessing đã khóa, DINOv2-kNN đạt kết quả cao/thấp hơn Qwen-kNN; đây là bằng chứng gợi ý về ảnh hưởng của encoder, chưa cô lập hoàn toàn mọi khác biệt.”
- “PatchCore cải thiện/không cải thiện trên cùng manifest và ROI; kết quả cần xét cùng false positives, localization, độ ổn định và chi phí.”
- “AnomalyCLIP đạt/không đạt mức hiệu năng tương đương PatchCore trên tập LineVue đã dùng; điều này chỉ hỗ trợ nhận định về tập và metric hiện tại, không chứng minh rằng khách hàng không cần ảnh good trong các điều kiện khác.”
Đặc biệt, AUROC ảnh tốt không đủ để kết luận Stage 0 tìm đúng vị trí lỗi. Cần báo riêng localization và false positives; nếu chưa có annotation vị trí đủ tin cậy, ghi rõ kết quả localization còn hạn chế, không thay bằng lời nhận xét chủ quan.
4. Quyết định về kiến trúc
Giữ nguyên ranh giới:
FID-012 là pipeline chính được phê duyệt. FID-013 là benchmark nghiên cứu, không có quyền thay model, threshold, SAM prompt, naming model hoặc trạng thái dữ liệu.

Nếu một nhánh FID-013 có kết quả tốt, bước tiếp theo không phải sửa thẳng pipeline mà là lập FID mới, xác định thay đổi, kiểm tra license, đánh giá trên split được phép và có Andy duyệt.
5. Đề nghị nội dung quyết định duyệt
Có thể thêm vào đầu FID-013 v0.6:
Decision recommendation: Approve the research scope, but authorize GPU execution only after the evaluation manifest, baseline raw scores, AUROC-within-run definition, model-specific preprocessing, calibration protocol, and checkpoint/license records are locked. Round 1 consists of DINOv2-small patch-feature kNN, standard PatchCore, and AnomalyCLIP, with the existing Qwen-kNN baseline reused only if its raw artefacts are verified. WinCLIP is a fallback/conditional comparator. No benchmark result authorizes a product-pipeline change; any such change requires a new FID and Andy’s approval.

Phán quyết cuối: v0.5 là bản nghiên cứu tốt, nhưng đang ở trạng thái “đúng hướng, protocol chưa khóa”. Tôi sẽ duyệt phạm vi và thứ tự thử nghiệm, yêu cầu sửa các điểm P0 trước, rồi mới cho chạy vòng 1. Không cần mở rộng thêm model ngay lúc này.