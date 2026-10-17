Tôi đã đọc FID-011 v2.0. Ý tưởng chia thành train-fit, train-dev, val (gold), test chỉ số và một đề thi toàn lượt là có cấu trúc tốt hơn việc chia ngẫu nhiên ảnh. Nhưng xét kỹ phương pháp chia và cách dùng gold, tôi chưa khuyên ghi sổ P0 nguyên trạng. Có vài điểm cần giải quyết trước vì chúng có thể làm kết quả đánh giá bị lệch hoặc quá tự tin.
Tôi sẽ phân biệt: (1) điều đã hợp lý, (2) điểm cần sửa trước P0, và (3) các giới hạn cần ghi nhận nếu vẫn chạy theo bản hiện tại. 
1. Những điểm tôi đồng ý
- Chia theo physical_unit_id, không chia từng frame: đúng hướng để giảm leakage do nhiều ảnh cùng lỗi/đối tượng.
- Tách train_fit và train_dev: tốt; ngưỡng, prompt, số cụm, luật mask không nên được chọn trên test.
- Gold do người gán mù, không lấy nháp của model đang được đánh giá làm ground truth: nguyên tắc đúng.
- Tách test chỉ số và đề thi toàn hệ thống: có ích vì một bên đo từng khâu, bên kia đo pipeline end-to-end.
- Báo số theo đơn vị/lượt và KTC: hợp lý hơn báo mỗi frame như một quan sát độc lập.
- Ghi nhận ít lỗi độc lập, nền khác nhau và nhãn khách chưa được diễn giải nghiệp vụ: những giới hạn này cần được giữ rõ trong báo cáo.
Các điểm này đã được thể hiện trong FID-011 §2–§5. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md
 LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

2. Những điểm tôi sẽ sửa trước khi ghi sổ P0
P0-A — “physical unit” hiện vẫn là proxy, chưa chắc là lỗi vật lý độc lập
FID định nghĩa đơn vị bằng cụm frame cách nhau không quá 30 frame, cộng các cụm có dHash trùng 0 bit. Đây là quy tắc gom ảnh có thể tái lập, nhưng nó không chứng minh các nhóm tương ứng với các lỗi vật lý độc lập.
Rủi ro hai chiều:
- Gộp nhầm: cùng một đoạn video nhưng có nhiều lỗi vật lý khác nhau; quy tắc khoảng cách frame có thể gom chúng thành một unit.
- Tách nhầm: cùng một lỗi xuất hiện trong hai lượt/video khác nhau; frame cách xa hoặc ảnh khác đủ để không bị gộp, nhưng vẫn là cùng lỗi.
Vì vậy, tôi đề nghị trong manifest phân biệt rõ:
- grouping_unit_id — nhóm theo quy tắc kỹ thuật hiện hành;
- physical_unit_id — chỉ điền khi có cơ sở xác minh đối tượng/lỗi vật lý;
- physical_unit_status: verified, provisional, unknown;
- grouping_evidence: run/video/frame, dHash, xem xét thủ công, xác nhận khách hàng.
Nếu chưa thể xác minh, báo cáo phải gọi đó là “nhóm ảnh proxy cho đơn vị độc lập”, không khẳng định “62 lỗi độc lập”. Hiện bảng ghi 62, 23, khoảng 20 và 8 “đơn vị lỗi”; các con số đó cần được diễn giải thận trọng. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md
 LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

P0-B — Đề thi inspection_14 có vẻ hữu ích, nhưng chỉ đại diện cho một lượt
Một lượt nguyên vẹn là cách giữ holdout sạch nếu:
1. lượt đó chưa được dùng để thiết kế prompt, crop, quy tắc mask, chọn model hoặc điều chỉnh pipeline;
2. không có lỗi/đối tượng vật lý trùng với dữ liệu train ở các lượt khác;
3. metadata xác nhận đây thật sự là một lượt độc lập.
FID ghi nhận 8 nhóm lỗi và 0 cặp gần trùng với lượt khác. Nhưng “không có cặp gần trùng” chưa đồng nghĩa “không có cùng lỗi vật lý”. Cần kiểm tra thêm bằng run log/định danh vật thể hoặc review thủ công. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

Ngay cả khi sạch, kết quả trên một lượt chỉ hỗ trợ kết luận “pipeline đã thử trên inspection_14”. Nó không đủ để ước lượng chắc chắn hiệu năng trên mọi lượt kiểm tra mới, nhất là khi chỉ có 8 nhóm lỗi proxy. Tôi sẽ giữ đề thi, nhưng trình bày nó như một case-level holdout/exam, không như một test tổng quát đại diện cho phân phối tương lai.
P0-C — Val gold và test chỉ số: phải định nghĩa chính xác “được chạm” nghĩa là gì
FID cho val được chấm nhiều lần để quyết định “good enough?”/giữ model mới; test chỉ số được mở theo từng khâu “một lần”. Cách này có thể vận hành, nhưng có hai điều:
- Val không còn là đánh giá độc lập sau khi nhiều quyết định được chọn dựa trên kết quả val. Nó là tập phát triển/ra quyết định có gold, dù vẫn không train.
- Test chỉ số bị “dùng dần”: nếu test được mở cho nhiều khâu, nhiều prompt, nhiều ngưỡng hay nhiều phương án mask, thì qua các lần xem kết quả, nhóm nghiên cứu có thể vô tình tối ưu theo test. “Mỗi khâu một lần” chỉ an toàn nếu trước đó khâu và cấu hình được khóa bằng văn bản, và mỗi lần mở không dẫn đến sửa khâu rồi chấm lại trên cùng test.
Tôi khuyên bổ sung một evaluation ledger bắt buộc: tên khâu, phiên bản code/model/prompt, câu hỏi đánh giá, ngày mở, người xem, có thay đổi sau khi xem không, và test nào đã bị tiêu thụ. Nếu test đã ảnh hưởng lựa chọn, đánh dấu used_for_selection=true; không tiếp tục gọi nó là test độc lập cho lựa chọn đó.
Gold cũng cần tách vai trò về mặt quy trình: người gán không thấy nháp model; người chọn prompt/ngưỡng chỉ được xem val; test chỉ được xem theo protocol đã khóa. FID đã nói log mỗi lần val được đọc, nhưng tôi sẽ mở rộng log cho cả test chỉ số. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md
 LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

P0-D — Chia val/test “½–½ theo lớp” chưa thể bảo đảm đủ mẫu cho cả hai
FID dự kiến chia bể hold theo lớp ở P3, lớp hiếm trước, không tách đơn vị; yêu cầu mỗi lớp có ít nhất một unit ở val và lớp dưới 5 unit báo REPORTABLE_LOW_N. Nhưng điều kiện “mỗi lớp có ≥1 unit trong val” không đảm bảo lớp đó có unit trong test chỉ số. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md
 LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

Với lớp chỉ có 2 unit, không thể đồng thời có 1 unit ở val và 1 unit ở test mà vẫn có một nhóm đủ để phát triển/ra quyết định. Với lớp có 3–4 unit, chia đôi tạo ra số liệu rất bất ổn.
Tôi sẽ ghi quy tắc rõ hơn:
- Lớp có 1 unit: chỉ mô tả; không tuyên bố có đánh giá độc lập cho lớp đó.
- Lớp có 2 unit: chọn trước một unit cho val, một cho test chỉ số nếu cần phép đo; báo LOW_N, không dùng kết quả làm bằng chứng “good enough” mạnh.
- Lớp có 3–4 unit: chia có chủ đích theo mục tiêu, nhưng báo số unit thật và giới hạn; không ép tỷ lệ 50/50 như thể nó có ý nghĩa thống kê.
- Lớp có đủ unit: stratify theo group/unit, không theo frame; ghi seed, thuật toán và kết quả thực tế.
Nếu việc phát hiện lớp mới trên train làm nảy sinh lớp chưa có trong bể hold, không thể tự động tạo ra gold/test đại diện cho lớp đó. Ghi not evaluated hoặc thu thập một batch gold mới theo protocol, không kéo ảnh test vào train.
P0-E — Số ảnh good và cách chia cần audit lại
FID dự kiến đưa khoảng 15% ảnh tốt vào hold; bảng hiện ghi 598 good train-fit, 143 train-dev, khoảng 72 val và 72 test chỉ số, cùng 106 good ở inspection_14. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

Điều này có thể hợp lý nếu các ảnh tốt được phân bổ theo đơn vị/nguồn đúng cách, nhưng cần kiểm tra:
- 143 ảnh good trong train-dev có phải là đơn vị độc lập hay nhiều frame cùng một chuỗi?
- Val/test good có cùng nguồn, cùng lượt hoặc cùng bối cảnh với train-good không?
- Có đủ good từ các domain khác nhau để đo false-positive theo domain không?
- 15% là tỷ lệ đơn vị hay ảnh? FID ghi good_hold_frac: 0.15 theo đơn vị, nhưng bảng trình bày số ảnh; cần thể hiện cả hai để tránh hiểu sai.
Vì good hiện chưa được xác nhận nghiệp vụ, metric “false positive trên good” chỉ nên được mô tả là false positive theo nhãn khách hàng hiện có, chưa mặc nhiên là báo nhầm trên sản phẩm đã được xác nhận sạch. FID có ghi giới hạn này; nên giữ trong mọi bảng kết quả, không chỉ trong một chú thích. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md
 LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

P0-F — Chưa thấy quy trình gán nhãn cho test chỉ số
Đây là điểm tôi xem là thiếu sót lớn nhất trong phần gold/test.
FID §3 nói P3: Andy gán mù gold trong CVAT, đóng băng GOLD_READY; nhưng §4 mô tả rõ việc gán cho val. Sau đó P5 muốn đo từng khâu trên test chỉ số. Trong phần hiện có, tôi chưa thấy quy trình tạo annotation chuẩn cho test chỉ số: ai gán, gán box/point/class/severity ra sao, checklist nào, và khi nào khóa nhãn. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

Nếu test chỉ số chưa có nhãn người gán độc lập, thì không thể tính đáng tin cậy box IoU, point-in-box, mask IoU, recall theo lỗi hoặc false positive. Cần chốt một trong hai:
- Phương án A: Người gán tạo annotation riêng cho val và test chỉ số, đều gán mù, đều được kiểm tra/hash; test chỉ số vẫn không được dùng để chọn prompt/ngưỡng.
- Phương án B: Nếu nguồn lực chưa đủ, bỏ “test chỉ số” như một tập đánh giá độc lập ở giai đoạn này; dùng val cho phát triển và chỉ báo cáo phép đo trên val là kết quả development, không gọi là test.
Không nên để một tập được gọi là test nhưng chưa có ground truth được quy định.
3. Thứ tự thử nghiệm: hợp lý về ý tưởng, nhưng cần khóa điều kiện
Thứ tự P0 → P1 → P2 → P3 → P4 → P5 → P6 có logic: tìm tín hiệu bất thường trước, khám phá taxonomy trên train, tạo gold sau khi lớp đã định nghĩa, rồi đánh giá draft và pipeline. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

Tôi sẽ giữ thứ tự tổng thể, với các điều chỉnh:
1. Trước P0: kiểm tra mapping, nguồn dữ liệu, quyền dùng ảnh và trạng thái good; làm rõ idx/run/video và physical-group status. Không nhất thiết chờ James trả lời mọi câu mới ghi manifest, nhưng phải lưu các trường chưa biết như unknown, không tự suy diễn.
2. P0: tạo split có thể tái lập; ghi rõ unit proxy và unit đã xác minh. Kiểm tra overlap bằng cả hash, near-duplicate và review các nhóm có nghi vấn.
3. P1: chỉ chạy các nhánh đã qua license/data gate. So sánh ảnh gốc với crop là ablation tốt, nhưng cùng quy tắc crop cho good/anomaly và cùng split; nếu SAM3 dùng để tìm crop, ghi rõ phiên bản/nguồn model và chất lượng crop.
4. P2: khám phá lớp chỉ trên train-fit. Không cho val/test tham gia đặt tên lớp, chọn anchor, prompt, số cụm hay quyết định nhập/tách cụm.
5. P3: chốt taxonomy và annotation protocol trước khi gán gold. Tạo ground truth riêng cho test chỉ số nếu muốn giữ P5.
6. P4: val dùng để ra quyết định; log mọi lần đọc và mọi lựa chọn dựa trên nó.
7. P5: khóa cấu hình trước khi mở test chỉ số; một phép đo không được dẫn đến chỉnh cấu hình rồi báo lại trên cùng test như kết quả độc lập.
8. P6: chạy end-to-end trên inspection_14 chỉ sau khi xác minh lượt này chưa bị dùng trong phát triển và không chứa physical unit trùng với train/hold.
4. Một vấn đề về “gold lấy từ Stage 0”
EXP-019 trên Hydro có giá trị như một phép thử phương pháp: giả lập Stage 0 rồi so với gold chuyên gia để ước lượng lớp/lỗi bị bỏ sót và độ lạc quan của quy trình. Nhưng cần giữ đúng cách diễn giải:
- Hydro có taxonomy và expert annotations của riêng nó.
- Kết quả trên Hydro không tự chứng minh Stage 0 sẽ khám phá đủ lớp trên LineVue.
- Nếu “gold từ Stage 0” chỉ là các lỗi mà Stage 0 đã tìm thấy rồi người xác minh gán nhãn, nó không thể dùng để đo chính xác những lỗi Stage 0 không tìm thấy. Muốn đo sót, phải có danh sách lỗi chuyên gia độc lập, bao gồm cả các lỗi ngoài đề xuất của Stage 0.
FID gọi đây là bàn thử ý tưởng và đã ghi “không có ngưỡng đạt”; đó là cách đặt mục tiêu phù hợp. LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md
 LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md

5. Kết luận và quyết định đề xuất
Chưa nên ghi sổ P0 theo nguyên trạng. Tôi đánh giá FID-011 v2.0 là một kế hoạch thí nghiệm khá tốt, nhưng chưa phải split/evaluation protocol hoàn chỉnh.
Ba thay đổi tối thiểu trước P0:
1. Đổi tên hoặc bổ sung trạng thái cho đơn vị lỗi: phân biệt grouping proxy với physical unit đã xác minh.
2. Bổ sung protocol ground truth cho test chỉ số: hiện mô tả gán gold rõ cho val, chưa đủ rõ cho test.
3. Khóa quy tắc sử dụng val/test: val có thể được dùng ra quyết định nhưng không còn là đánh giá độc lập; test phải có nhãn, cấu hình khóa và ledger mở tập.
Sau đó, trước P6, cần xác minh inspection_14 không bị dùng trong phát triển và không chứa cùng lỗi vật lý với tập train.
Nếu các điều kiện này được thêm vào, tôi sẽ ủng hộ ghi sổ phép chia, với một lưu ý quan trọng trong báo cáo: số unit độc lập hiện tại là ước lượng cho đến khi được xác minh bằng metadata hoặc review.
