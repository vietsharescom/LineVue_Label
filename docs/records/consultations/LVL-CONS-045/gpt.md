LVL-CONS-045 — Phản biện độc lập lộ trình LineVue Phase 1
GO có điều kiện
Đánh giá dựa trên CONS-045 v0.1, kết quả EXP-053–056 được cung cấp

Kết luận chính: Tôi ủng hộ chọn RF-DETR cable-tile làm nguồn nháp chính, nhưng chưa ủng hộ khóa toàn bộ pipeline như cấu hình final deploy.

Tài liệu đã xác định đúng bước tiến lớn nhất: chuyển từ GPT/anomaly proposals sang detector được train trên annotation của LineVue. Tuy nhiên, còn bốn vấn đề có thể quyết định thành bại của Phase 1:
1. Đúng vị trí chưa đồng nghĩa đúng annotation: box rộng, mask sai và class sai vẫn có thể làm người sửa lâu hơn vẽ tay.
2. Dữ liệu đánh giá chưa độc lập đủ: 15 ảnh VALID từ ba video, checkpoint chọn trên chính VALID, còn chung tuyến cáp.
3. Bộ gợi ý tên chưa được kiểm tra trên box máy: DINOv2 top-3 0,80 chỉ là kết quả trên box người.
4. Chưa đo lợi ích công người: đây mới là tiêu chí thành công sản phẩm, không phải F1 đơn thuần.
Điểm cần giữ nguyên từ đề bài James: LineVue là hệ thống annotation có class, box, mask, OBB, human-in-the-loop, không phải dự án chỉ tối đa hóa defect detection. LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md

I. Phản biện H1–H15
H1 — Đọc kết quả và quyết định nguồn nháp
H1.1 — P0 | Chọn RF-DETR cable-tile: GO PROVISIONAL, chưa GO final.

V0: R1-tile đạt R@10 0,52, P 0,60, F1 0,56; vượt N3 cùng VALID với ΔR +0,23, ba trên ba video cùng chiều. Đây là đủ căn cứ chọn nguồn nháp ưu tiên cho micro-pilot.

Nhưng sau lọc box rộng, R còn 0,44 và F1 0,50. Kết quả best còn chịu selection bias do chọn checkpoint theo mAP trên VALID.

Cách kiểm: chạy checkpoint cuối đã có và checkpoint best trên cùng manifest, báo paired TP/FP/FN theo từng video, số box rộng, Recall theo class và kích thước lỗi. Chỉ dùng phép so này để chẩn đoán, không chọn thêm checkpoint trên VALID. Lần train chính thức dùng quy tắc checkpoint đã khóa trước và kiểm tra trên dữ liệu mới. LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md


H1.2 — P0 | Luật lọc 0,8 bề rộng dải: chấp nhận như giả thuyết, không chấp nhận như chân lý.

Luật này được tạo sau khi xem kết quả, nên dù ghi trước lần train mới vẫn phải đánh giá độc lập. Không nên thay bằng một luật diện tích hoặc aspect ratio mới chỉ vì nhìn hợp lý hơn: đó cũng là một lần lựa chọn hậu nghiệm.

Cách kiểm: khóa luật 0,8 cho thí nghiệm kế tiếp; đồng thời lưu raw proposals và báo riêng tỷ lệ TP bị loại, FP bị loại, recall của vết dài/mảnh, và số phút sửa box. Nếu mask/OBB giúp cứu box rộng mà không làm tăng công, không nên loại cứng mọi box rộng.

H1.3 — P1 | Đọc kết quả âm: đúng, nên đóng nhánh mặc định nhưng không xóa năng lực.
- GPT chia đoạn: R tăng 0,24 → 0,38 nhưng FP/ảnh 0,8 → 3,3; không đạt ngân sách FP. HOLD production default.
- Qwen kiểm lần hai: làm mất nhiều box có vết, không nâng mold. STOP nhánh verifier hiện tại.
- S4/S5: cải thiện nhỏ, mold không đổi. HOLD cho khách LineVue đã có nhãn, giữ làm research option cho cold start chưa có annotation.
Cách kiểm: chỉ mở lại nếu có cơ chế mới, một benchmark mới và tiêu chí incremental TP tại K=10 được đăng ký trước; không chạy lại cùng công thức. LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md

H2 — Cải thiện RF-DETR trong GPU 6 GB
H2.4 — P0 | Thứ tự ưu tiên: dữ liệu đầy đủ → dữ liệu khó → lỗi hình học → training → model khác.

Tôi đề xuất thứ tự thực thi:
1. Rà task 44 và sửa missing annotations trước train. Không được biến mold chưa gán nhãn thành background.
2. Bổ sung annotation theo failure taxonomy, ưu tiên lớp hiếm, vết mảnh, video/ánh sáng mới và hard negatives bóng.
3. Đo nguyên nhân FN/FP: missed tile, thiếu nhãn, box rộng, nhầm texture, score thấp, NMS mất box.
4. Train RF-DETR Small với cấu hình cố định, so theo learning curve và dữ liệu độc lập.
5. Chỉ sau đó mới thử tile size/overlap khác, ensemble hoặc backbone khác.
Cách kiểm: lập bảng theo class × video × kích thước vết × nguyên nhân bỏ sót. Dừng một hướng cải tiến khi hai vòng bổ sung dữ liệu có kiểm soát không cải thiện chỉ số chính trên tập quyết định phù hợp, hoặc không giảm công người. Không coi 24→45 ảnh R 0,50→0,52 là bằng chứng bão hòa.

H2.5 — P1 | Một lớp hay sáu lớp: giữ cả hai làm đối chứng, chưa chọn dứt điểm.

R0-tile 0,49 và R1-tile 0,52 là chênh lệch nhỏ, chưa đủ kết luận sáu lớp tốt hơn về proposal. Việc sáu lớp dồn tên về một class cũng không có nghĩa class-aware training hoàn toàn vô ích: supervision đa lớp có thể cải thiện localization dù head phân loại chưa tốt.

Cách kiểm: sau task 44, train R0 và R1 cùng ảnh, seed, tile, ngân sách, checkpoint rule; so paired recall, precision, FP, box geometry, đặc biệt mold và thin defects. Nếu R1 không có lợi ích rõ hoặc tốn công sửa hơn, chọn R0 làm proposal; DINOv2 vẫn chịu trách nhiệm tên. Không dùng top-1 class của RF-DETR để quyết nhãn ở giai đoạn này.
H3 — EXP-057: trọn pipeline và công người
H3.6 — P0 | EXP-057 B/C đúng hướng nhưng 6 ảnh chỉ đủ phát hiện vấn đề lớn, không đủ chứng minh Phase 1B.

Thiết kế 3 ảnh sửa nháp + 3 ảnh vẽ tay không phải paired comparison thực sự, dù ghép theo độ khó. Với một người, khác biệt giữa ảnh, thứ tự làm và hiệu ứng học có thể lớn hơn lợi ích model.

Cách kiểm: dùng sáu ảnh để làm feasibility pilot, phân tầng theo số vết và bóng, đảo thứ tự A/B, ghi thời gian thao tác và audit chất lượng. Nếu không muốn người vẽ cùng ảnh hai lần vì memory bias, dùng matched-pair khác ảnh nhưng phải gọi là matched comparison, không phải within-image paired test. M0 30 ảnh cần phân bổ ngẫu nhiên, cân bằng thứ tự, báo chênh lệch thời gian theo cặp, median và phân phối, không chỉ trung bình.

Bắt buộc đo:
- Tổng phút/ảnh từ mở ảnh đến lưu annotation hoàn chỉnh.
- Phút sửa/thêm box, mask/OBB, chọn tên.
- Số vết sót phải vẽ mới.
- Tỷ lệ annotation hoàn chỉnh, lỗi nghiêm trọng sau duyệt.
- Tỷ lệ người bỏ nháp và chuyển sang vẽ tay.
H3.7 — P0 | Không cần đợi benchmark mọi segmentation model mới được pilot.

Giữ SAM 3 M0 để chạy thử trọn chuỗi, nhưng không được coi mask/OBB là đạt chỉ vì API trả kết quả.

Trước micro-pilot, chọn một mẫu nhỏ box đúng, box rộng, vết mảnh và nhiều vết gần nhau; người tạo reference mask/OBB độc lập hoặc audit có quy tắc. So M0 với thao tác người sửa mask; M2 chỉ chạy nếu M0 có failure mode rõ.

Cách kiểm: mask IoU hoặc Dice trên reference hợp lệ, boundary/width error cho vết mảnh, OBB angle/coverage, tỷ lệ mask tràn sang cáp lành và thời gian sửa mask. Nếu chưa có reference mask, chỉ được báo annotation completion và thời gian sửa, không được công bố segmentation accuracy.

H3.8 — P0 | DINOv2 top-3 phải chứng minh giúp người, không chỉ đạt top-3 accuracy.

Top-3 0,80 trên box người là kết quả oracle. Trên box RF-DETR, crop có thể rộng hoặc chứa nhiều lỗi. Tên đúng trong top-3 cũng không bảo đảm người chọn nhanh hơn.

Cách kiểm: EXP-052 khóa classifier bằng cross-validation theo video, không để ảnh cùng video ở train và fold đánh giá. EXP-057 so UI có top-3 và UI chọn class thông thường, ghi top-1/top-3 trên box máy đã ghép đúng GT, tỷ lệ none of above, số lần đổi tên và giây chọn tên. Với class ít mẫu, báo n và NOT_EVALUABLE; không tối ưu theo accuracy gộp đơn thuần. LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md

H4 — Dataset, gold và model
H4.9 — P0 | Nguyên tắc kế thừa F3: đúng, nhưng phải kế thừa cả provenance, không chỉ file model.

Kế thừa model, code, cấu hình SAM, anchors và manifest đã khóa là hợp lý. Không cần train lại mọi thứ chỉ vì chuyển EXP.

Tuy nhiên, một artifact chỉ được tái sử dụng nếu kiểm tra được nguồn video, train data, anchors, cache, checkpoint-selection history và sự tách biệt với tập đánh giá đích.

Cách kiểm: mỗi run có manifest SHA256, danh sách video/physical unit, phiên bản ontology, config, checkpoint, normal bank và anchor provenance. Bắt buộc tái tạo artifact nếu có leakage hoặc không thể xác minh nguồn; không tái dùng kết quả cache cũ sau khi sửa nguồn dữ liệu.

H4.10 — P0 | Không nên tiêu hết hold 400 ảnh cho các thử nghiệm; nên xin thêm video mới.

Đề xuất phân bổ tạm thời, chỉ khi xác minh được các nhóm không trùng video/đơn vị vật lý:
Nhu cầu	Số ảnh dự kiến	Vai trò
Micro-pilot	6	Feasibility, không dùng làm gold
M0 productivity	30	Chứng minh công người
Stage 1 vòng đầu	40–60	Thu nhãn để train Stage 2
D5 decision gold	30–50	Quyết định giữ/bỏ model, không train
Hold còn lại	Chưa phân bổ	Reserve cho thử nghiệm kế tiếp
Gold final và test bàn giao	Ưu tiên video mới độc lập	Không chọn cấu hình

Không chia ảnh ngẫu nhiên rồi coi là độc lập. Với video liên tục, 6 ảnh gần nhau có thể mang gần như cùng thông tin. Phải phân nhóm theo video và, nếu nhận diện được, physical unit/cable run.

Nếu hold không đủ nhóm độc lập, giảm số thử nghiệm hoặc xin thêm video, không phá split để đủ số ảnh.

H4.11 — P0 | D5 phải là gold decision, không phải tập để liên tục sửa model.

Đề nghị D5 gồm khoảng 30–50 ảnh, có cả ảnh lành và ảnh lỗi, từ video chưa tham gia training, anchors hoặc chọn cấu hình; phân tầng độ khó và class khi có thể. Người gán nhãn mù với dự đoán model; cho phép unsure, lưu lý do và xử lý trước khi khóa gold.

Không thay âm thầm box F1@IoU 0,3 có xét class bằng center matching. Hai thước đo trả lời hai câu hỏi khác nhau:
- Center 1–1: vùng đề xuất có chạm đúng một defect hay không?
- IoU 0,3 + class: annotation box có tương đối khớp hình học và đúng tên hay không?
Giữ IoU 0,3 có xét class làm thước quyết định Stage 2 theo FID-007; báo center 1–1 như diagnostic song song. Với vết mảnh, bổ sung width error, containment/centerline hoặc mask quality, nhưng không thay gate hậu nghiệm. Nếu thước IoU 0,3 thực sự không phù hợp, phải làm quyết định thay đổi protocol trước lần đọc D5, có lý do và bộ thước độc lập.

H4.12 — P0 | test một video: chọn (c) xin video mới.

Tôi không chọn chia 50/33 hay 30/53 như giải pháp chính. Dù tách theo physical unit, cả hai vẫn thuộc inspection_14; đây không phải bằng chứng tổng quát hóa sang video/điều kiện mới.

Cách kiểm: yêu cầu khách bổ sung ít nhất vài video độc lập về thời điểm, điều kiện ánh sáng, tình trạng cáp; khóa một nhóm cho bàn giao và nhóm khác cho gold_final. Nếu không được cấp thêm, có thể thực hiện test bàn giao khoảng 50 ảnh theo yêu cầu hiện có, nhưng phải báo rõ phạm vi single-video acceptance, không tuyên bố hiệu suất trên khách/video mới. Không sử dụng cùng đơn vị vật lý ở cả gold_final và test bàn giao.

H4.13 — P1 | RF-DETR Small đủ để thử Phase 1; chưa có lý do chuyển Medium hoặc model khác.

Hardware 6 GB và train 6–13 phút/nhánh cho phép vòng lặp RF-DETR Small nhanh. Hiện chưa chứng minh lỗi chủ yếu do model capacity; khả năng cao còn bị giới hạn bởi missing labels, resolution, geometry và distribution shift.

Qwen giữ vai trò local cable localization và benchmark Phase 1 theo slide 3. Nhưng cần đo chất lượng tách dải cáp riêng: tỷ lệ mất vết do crop sai, coverage dải cáp, thời gian và lỗi theo video.

Cách kiểm: audit một số ảnh mà detector bỏ sót để phân biệt lỗi S0 crop với lỗi RF-DETR. Chỉ thử backbone/model khác nếu đã kiểm dữ liệu và tile mà vẫn có failure mode cụ thể. Trước khi dùng RF-DETR-Seg, YOLO-OBB hoặc model mới, kiểm VRAM thực tế, tốc độ và license phiên bản chính xác; tài liệu hiện chưa cung cấp đủ bằng chứng để phê duyệt chúng.
H5 — Lộ trình và rủi ro
H5.14 — P0 | D1–D10 đúng các đầu việc nhưng cần đổi thứ tự và tách hai quyết định.

Tôi đề nghị:
1. Ngay bây giờ: kiểm provenance, chốt nguồn RF-DETR provisional; chạy EXP-057 feasibility micro-pilot với model hiện có, không đợi task 44. Đây chỉ là kiểm tra khả năng dùng nháp, không phải kết luận hiệu suất final.
2. Song song: task 44 → train chính thức D1; EXP-052 chọn classifier D2 bằng video-group CV.
3. Sau khi khóa D1/D2: EXP-057 B trên nguồn chính thức, rồi M0 EXP-058 30 ảnh để kiểm lợi ích công người.
4. Trước Stage 2 keep/reject: dựng D5 độc lập, xác nhận thước đo và giới hạn số lần đọc; triển khai FID-019, chạy EXP-059 vòng Stage 1 → Stage 2.
5. Sau khi pipeline khóa: benchmark Qwen EXP-061 để hoàn thành Phase 1 comparison; cập nhật SRS và provenance; test bàn giao EXP-060 một lần trên phần test đã khóa.

Điểm cần sửa trong F2: micro-pilot trước task 44 không sai, miễn ghi rõ nó đánh giá bản thử và không dùng kết quả để tuyên bố model chính thức đạt Phase 1B. Ngược lại, trì hoãn mọi phép đo công người đến sau khi train thêm có nguy cơ đầu tư nhiều tuần vào model không giúp annotation nhanh hơn.

H5.15 — P0 | Rủi ro lớn nhất: hệ thống tạo nháp có vẻ đúng nhưng tăng công người và làm sai class.

Với một người không phải chuyên gia cáp, nguy cơ automation bias rất đáng quan tâm: người có thể bỏ sót vết vì tin rằng máy đã tìm đủ, hoặc chọn nhầm tên đầu tiên trong top-3.

Cách kiểm: pipeline cần hiển thị rõ proposal confidence chưa hiệu chỉnh, trạng thái needs_review, số vết người bổ sung, tỷ lệ đổi class, tỷ lệ mask phải vẽ lại, thời gian thao tác, class mix theo video và tỷ lệ ảnh bị S0 crop sai. Khi chuyển video/ánh sáng, nếu các chỉ số lệch khỏi baseline, hệ thống phải báo cảnh báo hoặc chuyển sang manual-first thay vì tự tin áp dụng model cũ.

II. Ba điều tôi muốn bổ sung vào CONS-045 trước khi APPROVE
1. Đừng tối ưu proposal F1 mà bỏ quên end-to-end class-aware annotation
Hiện V0 của RF-DETR là proposal F1 0,56, không phải final annotation F1. EXP-053 đã cho thấy trên nguồn cũ, đúng vị trí và đúng tên trên box máy chỉ đạt khoảng 5–8% vết. LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md


Nên thiết kế một bảng funnel bắt buộc:
GT defects

100%

RF-DETR proposal matched — Recall@10


SAM mask/OBB acceptable — conditional pass rate


Class đúng top-1 / trong top-3 — trên box máy


CVAT verified complete — thời gian + chất lượng cuối


Không được nhân máy móc các tỷ lệ nếu chúng được đo trên tập khác nhau. Phải tính từng tầng trên cùng tập ảnh, cùng proposal và cùng mapping GT.
2. Không thể coi top-3 = 0,80 là mức chất lượng tên khi deploy
EXP-052 có lý do chính đáng, nhưng 12 cấu hình trên 112 ảnh mẫu / 679 box dễ tạo selection bias nếu các fold ít video hoặc các crop cùng physical defect bị phân tán.

Bổ sung: nhóm cross-validation theo video và, nếu xác định được, defect identity; báo macro top-1, top-3 per class, calibration, tỷ lệ none of above, confusion mold–deposit–discoloration và thời gian chọn tên. Không lấy GT3 đã bị ảnh mẫu chung video làm bằng chứng độc lập.
3. Phase 1A và Phase 1B phải có quyết định tách biệt
Phase 1A là pipeline hoạt động, có nhãn duyệt, train/retrain, model gate, traceability và không ghi đè. Có thể đạt 1A dù AI chưa tiết kiệm thời gian.

Phase 1B đòi hỏi bằng chứng người sửa nháp nhanh hơn vẽ tay mà chất lượng không kém. Không thể dùng R@10 hoặc F1@10 thay thế bằng chứng này.

Tôi khuyên ghi hai trạng thái riêng trong báo cáo, không gom thành một DEPLOY_READY.
III. Bảng quyết định cuối
Hạng mục	Quyết định	Điều kiện
RF-DETR cable-tile nguồn chính	GO provisional	Không tuyên bố hiệu suất final
Task 44 + train chính thức	GO	Annotation complete, split theo video
DINOv2 + logistic top-3	GO pilot	EXP-052 khóa và đo trên box máy
SAM 3 M0	GO pilot	Audit mask/OBB và thời gian sửa
GPT proposal mặc định	HOLD	Chỉ mở nếu tăng unique TP tại K=10
Qwen verifier	STOP hiện tại	Không lặp lại prompt âm
S4/S5 LineVue đã có nhãn	HOLD	Giữ cho cold start khác
Micro-pilot 6 ảnh	GO ngay	Feasibility, không kết luận 1B
M0 30 ảnh	GO sau khóa pipeline	Randomized matched comparison
Stage 2 retrain/keep	GO có điều kiện	D5 độc lập, gate FID-007
Final deploy Phase 1B	HOLD	Chưa có bằng chứng tiết kiệm công người

IV. Chỉ thị đề nghị gửi Claude
Andy — quyết định phản biện LVL-CONS-045

Chấp nhận có điều kiện hướng RF-DETR Small cable-tile làm nguồn nháp chính cho LineVue Phase 1. Đây là PROVISIONAL_WINNER, không phải DEPLOY_READY.

Yêu cầu cập nhật CONS-045 và các FID/EXP liên quan:
1. P0 — Đánh giá: tách proposal localization, geometry mask/OBB, class suggestion và productivity thành bốn tầng đo độc lập. Không dùng F1 proposal thay cho class-aware end-to-end F1.
2. P0 — RF-DETR: hoàn thành task 44 trước lần train chính thức; giữ R0-tile và R1-tile làm đối chứng; khóa checkpoint rule và luật lọc box trước đánh giá mới. Luật lọc 0,8 là giả thuyết hậu nghiệm từ pilot, phải kiểm độc lập.
3. P0 — EXP-052: dùng video-group cross-validation, kiểm physical defect overlap nếu có; báo top-1/top-3 theo class, confusion matrix, none_of_above và kết quả trên RF-DETR boxes. Không coi top-3 0,80 trên human boxes là hiệu suất deploy.
4. P0 — EXP-057: chạy micro-pilot 6 ảnh ngay bằng model hiện có để phát hiện lỗi workflow, nhưng không kết luận Phase 1B. Đo thời gian thao tác, annotation completion, mask/OBB edit burden, class correction và số vết phải thêm. Sau khi khóa D1/D2, chạy đánh giá trọn pipeline chính thức.
5. P0 — Gold/test: D5 độc lập với training, anchors và model selection; giữ IoU 0,3 class-aware làm Stage 2 decision metric, center 1–1 là diagnostic song song. Ưu tiên xin thêm video độc lập cho gold_final/test; không tuyên bố generalization từ một video.
6. P0 — Product gate: phân biệt Phase 1A (pipeline hoạt động, traceability, model gate) và Phase 1B (người sửa nháp nhanh hơn vẽ tay, chất lượng không kém). Không công bố DEPLOY_READY nếu chưa có evidence Phase 1B.
7. P1 — Kiến trúc: giữ Qwen → SAM 3 chỉ tách dải cáp; RF-DETR tìm box; SAM 3 M0 mask/OBB; DINOv2 top-3; CVAT người quyết. GPT, S4/S5 và Qwen verifier không chạy mặc định. Chỉ mở lại khi có benchmark chứng minh giá trị bổ sung.
8. P1 — Provenance: mọi artifact phải có video/physical-unit manifest, config, checkpoint, anchor source, SHA256 và kiểm tra leakage. Không tái dùng cache không truy vết được.
9. P1 — Lộ trình: ưu tiên micro-pilot sớm, task 44 + train, EXP-052, EXP-057 chính thức, EXP-058 productivity, D5, EXP-059 Stage 2, EXP-060 bàn giao. EXP-061 Qwen benchmark cần hoàn thành theo slide 3 nhưng không chặn thử công người.
Ghi rõ từng đề xuất là V0, V1 hoặc V3; không biến giả thuyết thành kết quả. Đưa các điểm chưa có dữ liệu vào danh sách kiểm chứng, không tự kết luận đã đạt.

Trạng thái: GO tiếp tục nghiên cứu và tích hợp Phase 1A; HOLD tuyên bố Phase 1B/final deploy cho đến khi có đo công người và chất lượng trên dữ liệu độc lập.




Đánh giá tổng thể: CONS-045 đang đi đúng hướng kỹ thuật. Tôi không đề xuất thêm model lớn, đổi detector hoặc mở lại toàn bộ nghiên cứu. Việc quan trọng nhất bây giờ là biến RF-DETR từ một proposal winner thành một hệ thống annotation có class thực sự giúp người làm nhanh hơn, với bằng chứng độc lập cho từng tầng.