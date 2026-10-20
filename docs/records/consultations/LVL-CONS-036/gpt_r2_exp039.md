Tôi sẽ phản biện LVL-EXP-039 v0.1 trước khi chạy code, tập trung vào các quyết định có thể làm sai kết luận thí nghiệm hoặc khiến pipeline ghi nhận một trạng thái “đạt” quá mức. Tôi xem đây là bản kế hoạch DRAFT ngày 20/10/2026, chưa có kết quả chạy; vì vậy các ngưỡng và dự đoán trong file chưa được coi là kết quả đã xác minh. README.md

Kết luận sơ bộ
Chưa nên cấp phép chạy toàn bộ P12 theo bản v0.1 nguyên trạng. Kiến trúc thí nghiệm đã tiến bộ đáng kể: dùng model EXP-010 có sẵn thay vì giả vờ ba nhãn pipeline đủ để huấn luyện model, tách Phase 1A khỏi Phase 1B, đặt đối chứng vẽ tay, và ghi rõ Gold đã tiếp xúc. README.md

Tuy nhiên, tôi thấy ba điểm chặn trước khi chạy:
1. Lô M/D lấy từ train-val của EXP-010 chưa đủ độc lập để chứng minh hiệu quả trên dữ liệu mới. Model đã dùng train-val để chọn epoch/ngưỡng; hơn nữa, khung cùng đoạn video với khung train có thể rất giống nhau. Bản kế hoạch đã tự nhận giới hạn này, nhưng mức ảnh hưởng có thể lớn đến kết quả.
2. Cách chấm B2 và bootstrap cần làm rõ đơn vị nhãn cuối và đơn vị lấy mẫu. Nếu các khung cùng video/đơn vị lỗi được coi là quan sát độc lập, khoảng tin cậy có thể quá hẹp.
3. keep và enable đang được thử trong bối cảnh Gold thiếu bằng chứng theo lớp. Kế hoạch có ý định chặn enable cho lớp chưa đủ bằng chứng, nhưng cần xác minh code thực thi đúng, không chỉ dựa vào mô tả trong README.
Tôi sẽ không yêu cầu bỏ pilot. Tôi đề nghị sửa một số điều kiện và kiểm tra bằng test trước, rồi mới chạy phần GPU và CVAT.
1. Phản biện sâu các điểm quyết định
1.1. Model EXP-010 có sẵn: phù hợp cho tích hợp, không phải bằng chứng cải thiện model
Bản kế hoạch xác định model là EXP-010 seed 0, đã huấn luyện trên nhãn chuyên gia TRAIN, không bao gồm ba nhãn welded qua pipeline. Không train lại model chính; chỉ train thử một epoch trên khoảng 50 khung để kiểm tra lệnh train. README.md

Tôi đồng ý với cách làm này cho Phase 1A. Nó tránh nhập nhằng giữa hai câu hỏi: pipeline có dùng được model đã có hay không, và dữ liệu nhãn qua pipeline có cải thiện model hay không.
Nhưng cần khóa cách diễn giải:
- import_model → keep → draft thành công chứng minh pipeline có thể nạp và sử dụng model thí nghiệm.
- Lệnh train chạy thành công một epoch chứng minh đường thực thi huấn luyện có hoạt động ở mức cơ bản; không chứng minh model được huấn luyện đủ, hội tụ, hay tốt hơn.
- Vì model chính không học từ ba nhãn welded pipeline, P12 không thể dùng để tuyên bố ba nhãn này đã giúp model tốt lên.
- Nếu checkpoint EXP-010 được giữ lại, quyết định keep trong lần chạy này là quyết định giữ model cho pilot tích hợp, không phải phát hiện mới rằng model có chất lượng tốt.
Sửa đề xuất: lưu hai quyết định riêng:
- keep_scope = pipeline_pilot
- model_quality_claim = development_evidence_only
Không bắt buộc thêm đúng hai tên trường này nếu schema hiện có đã biểu diễn tương đương. Điều bắt buộc là người đọc log không thể hiểu nhầm quyết định giữ checkpoint cho pilot thành phê duyệt model sản xuất.
1.2. Rủi ro lớn nhất: chọn 40 khung từ train-val EXP-010
Bản kế hoạch đề xuất lấy 40 khung từ 538 khung train-val của EXP-010; model không học gradient trên các khung đó nhưng đã dùng chúng để chọn epoch/ngưỡng. File cũng cảnh báo model có thể đã thấy những khung cùng video trong phần train. README.md

Đây là điểm yếu lớn nhất của Phase 1B, không phải lỗi kỹ thuật của pipeline.
Cần phân biệt ba mức:
Nguồn lô đo	Model có thể đã tiếp xúc	Kết luận hợp lệ
Khung model trực tiếp học gradient	Có	Không dùng để đo hiệu quả tổng quát hóa
Khung train-val đã dùng chọn epoch/ngưỡng	Có tiếp xúc trong phát triển	Chỉ đo thăm dò; kết quả có thể lạc quan
Video/đơn vị độc lập chưa dùng trong phát triển	Ít rủi ro hơn nếu kiểm tra provenance và trùng lặp	Bằng chứng tốt hơn cho hiệu quả trên dữ liệu mới
Vì dữ liệu là các khung trích từ video dọc cáp, chia ngẫu nhiên theo khung có thể để các hình ảnh gần nhau rơi vào cả train và lô đo. Chỉ ghi “không học gradient” không giải quyết được vấn đề này.
Khuyến nghị ưu tiên:
- Nếu có thể mở khóa một phần test đã giữ kín, chưa từng dùng để chọn phương pháp, hãy cân nhắc lấy 40 khung theo đơn vị video/đoạn độc lập. Tuy nhiên, một khi đã dùng để chọn hoặc so sánh thiết kế, phần được mở khóa đó không còn là test kín cho các vòng sau.
- Nếu không thể sử dụng test, vẫn có thể chạy trên train-val để kiểm tra tính khả thi vận hành, nhưng phải đổi tên kết luận thành “pilot đo công sửa trên dữ liệu phát triển đã tiếp xúc”.
- Trước khi chọn khung, kiểm tra nguồn video, khoảng thời gian, hash và near-duplicate với dữ liệu huấn luyện. Ghi kết quả kiểm tra trước khi xem dự đoán.
Không nên tuyên bố Phase 1B có bằng chứng mạnh về lợi ích trên dự án mới nếu vẫn dùng train-val đã tiếp xúc. Có thể đạt Phase 1B theo nghĩa hẹp “bằng chứng ban đầu trong môi trường phát triển”, nhưng phải ghi rõ hạn chế đó trong kết luận.
1.3. Chia M/D: cần bảo đảm phép so sánh thực sự cùng điều kiện
Kế hoạch chia 40 khung thành 20 có lỗi và 20 không lỗi, rồi ngẫu nhiên theo tầng có lỗi/không lỗi × đoạn video thành M và D; thứ tự CVAT xen kẽ M1 → D1 → M2 → D2. README.md

Đây là hướng đúng. Tôi đề nghị bổ sung ba kiểm tra trước khi tạo task:
1. Cân bằng theo lớp lỗi: 20 khung dương trải bảy lớp không bảo đảm mỗi lớp có đủ số lượng. Báo số khung và số đơn vị lỗi mỗi lớp; không dùng kết quả gộp để kết luận từng lớp.
2. Cân bằng độ khó: nếu M vô tình có nhiều khung dễ hơn D, thời gian và F1 sẽ thiên lệch. Khi có thể, tạo các cặp tương đương theo lớp, mức độ rõ, chiều dài/độ mảnh và số lỗi trên khung, rồi phân ngẫu nhiên một khung/cặp vào mỗi nhánh.
3. Đóng băng trước khi xem dự đoán: lưu manifest, seed 39 và quy tắc phân bổ trước khi suy luận model. Không đổi phân bổ sau khi thấy nhánh nào khó hơn.
Một vấn đề nữa: nếu cùng một đoạn video có các khung tương tự ở cả M và D, người duyệt có thể nhớ vị trí hoặc cách sửa ở nhánh trước. Xen kẽ làm giảm hiệu ứng học theo thời gian, nhưng không loại bỏ hiệu ứng nhớ nội dung. Ghi lại các cụm video và cân nhắc phân tích riêng theo đoạn quay.
1.4. Tiêu chí B1: trung vị thời gian ≤ 0,8 là hợp lý, nhưng chưa đủ
Bản v0.1 đề xuất tỷ số trung vị thời gian M/D ≤ 0,8, tương đương giảm ít nhất 20%. README.md

Tôi đồng ý giữ 20% làm ngưỡng vận hành ban đầu, với điều kiện chủ dự án xác nhận rằng mức giảm này đủ đáng giá so với chi phí tạo, lưu và kiểm soát nháp.
Nhưng 20 khung mỗi nhánh quá ít để trung vị là toàn bộ câu chuyện. Cần báo thêm:
- Trung vị và các phân vị thời gian; tổng thời gian mỗi nhánh.
- Tỷ lệ khung phải xóa toàn bộ nháp và vẽ lại.
- Thời gian theo khung dương và âm riêng.
- Khoảng tin cậy của chênh lệch hoặc tỷ số thời gian, lấy mẫu theo đơn vị video/đoạn độc lập chứ không coi mọi khung là độc lập.
Nếu trung vị đạt 0,8 nhưng khoảng tin cậy rộng và bao gồm trường hợp không cải thiện, kết luận đúng là “chưa đủ bằng chứng về lợi ích thời gian”, không phải Phase 1B đã chứng minh thành công. Kế hoạch hiện đã có lưu ý này; nên giữ nguyên và biến thành quy tắc quyết định chính thức.
1.5. Tiêu chí B2: F1 cuối M không kém D quá 0,05
Bản kế hoạch đặt điều kiện \(F1(M) \ge F1(D)-0,05\), dùng box F1 @ IoU 0,3 có xét lớp, so với nhãn chuyên gia. README.md

Tôi đồng ý dùng F1 làm chỉ số tổng hợp, nhưng cần khóa định nghĩa F1 trước khi chạy:
- Chấm box ở cấp đối tượng, với ghép cặp một-một và điều kiện đúng lớp.
- Quy định rõ cách xử lý box trùng, nhiều dự đoán cho một GT, GT không có đối tượng, và dự đoán trên khung âm.
- Dùng cùng một bộ chấm, cùng ngưỡng và cùng quy tắc cho M và D.
- Báo precision và recall riêng bên cạnh F1, vì cùng một F1 có thể che giấu kiểu lỗi khác nhau.
Quan trọng hơn, không kém 0,05 là ngưỡng phi-kém hơn do dự án đề xuất, không phải một chuẩn đã được chứng minh phù hợp với bài toán này. Cần Andy xác nhận trước khi chạy. Với chỉ 20 khung mỗi nhánh, kết quả có thể dao động mạnh; nếu khoảng tin cậy không loại trừ mức giảm vượt 0,05 thì không thể khẳng định chất lượng không kém.
Một điểm kỹ thuật: nhãn cuối của M và D được so với cùng nhãn chuyên gia, nhưng người duyệt biết mình đang sửa nháp hay vẽ từ đầu. Vì vậy đây là đánh giá quy trình có người, không phải phép thử mù về độ chính xác của model. Đó không phải lý do bỏ thí nghiệm, chỉ là giới hạn cần ghi rõ.
1.6. Bootstrap theo đơn vị: phải định nghĩa “đơn vị” thật cụ thể
Kế hoạch ghi KTC bootstrap theo đơn vị, nhưng trong phần hiển thị chưa xác định rõ đơn vị là khung, video, đoạn video hay physical defect. README.md

Điểm này cần được chốt trước khi chạy. Với dữ liệu khung trích từ video, tôi khuyên:
- Đơn vị tái lấy mẫu chính nên là đoạn video hoặc nhóm khung có tương quan, không phải từng khung độc lập.
- Nếu nhiều khung chứa cùng một physical defect, không coi chúng là nhiều bằng chứng độc lập về khả năng xử lý lỗi đó.
- Với chỉ vài đơn vị độc lập, KTC bootstrap có thể không ổn định hoặc không đủ thông tin; cần báo số đơn vị và nói rõ KTC không đáng tin nếu số cụm quá ít.
Không nên chỉ ghi “bootstrap 95%” mà không ghi cách lấy mẫu, số lần lặp, đơn vị lấy mẫu và xử lý trường hợp không có đối tượng ở một lần lấy mẫu.
1.7. Cổng enable: kế hoạch nói đúng, nhưng phải kiểm chứng trên code thật
Kế hoạch yêu cầu draft bị chặn khi model chưa enable và không ở chế độ trial, đồng thời enable lớp có INSUFFICIENT phải bị chặn. Lô đo M được chạy ở trial = True. README.md

Có hai rủi ro:
- Chế độ trial có thể vô tình cho phép bỏ qua nhiều cổng hơn dự kiến.
- Nếu model có đủ quyền tạo nháp trong chế độ thử, cần bảo đảm nháp đó không tự trở thành nhãn đã duyệt hoặc làm thay đổi trạng thái lớp.
Trước khi chạy GPU, tôi yêu cầu có test xác nhận ít nhất:
1. Không enable được lớp INSUFFICIENT bằng đường thông thường.
2. trial cho phép đúng hành động được thiết kế, nhưng không cho phép ghi nhãn chưa duyệt vào kho chính.
3. Mọi override ghi người thực hiện, lý do, phạm vi và thời điểm.
4. draft bị chặn khi chưa enable và không trial.
5. Một lỗi ở bước push hoặc pull không khiến trạng thái được đánh dấu thành công khi nhãn chưa được xác minh.
Đây là yêu cầu về tính đúng của hệ thống, không phải chỉ tiêu model.
2. Các vấn đề cần sửa hoặc xác nhận trong README
Mức	Vấn đề	Hành động trước khi chạy
P0 — Chặn	Nguồn lô đo M/D là train-val đã dùng chọn epoch/ngưỡng	Andy quyết định dùng nguồn này với nhãn “development-exposed”, hay chọn nguồn độc lập hơn
P0 — Chặn	Định nghĩa đơn vị bootstrap chưa rõ	Chốt đơn vị lấy mẫu, số lần lặp và quy tắc khi cụm không có lỗi
P0 — Chặn	Chưa có bằng chứng code thực thi đúng cổng trial / enable / INSUFFICIENT	Chạy test âm và kiểm tra trạng thái thật trước GPU
P1 — Nên sửa	B1/B2 là ngưỡng do Claude đề xuất	Andy xác nhận tỷ số thời gian 0,8 và biên F1 0,05 trước khi xem kết quả
P1 — Nên sửa	Chia 20 M / 20 D có thể lệch độ khó	Lưu manifest cố định; cân bằng lớp, video và độ khó trước khi suy luận
P1 — Nên sửa	Cài sai 10% chỉ cho khoảng 2–3 lỗi	Báo số tuyệt đối; không diễn giải thành tỷ lệ phát hiện lỗi đáng tin cậy
P1 — Nên sửa	Train thử một epoch có thể bị hiểu nhầm là huấn luyện thành công	Ghi rõ đây là kiểm tra lệnh train, không phải đánh giá chất lượng
P1 — Nên sửa	Chưa thấy định nghĩa đủ chi tiết về chấm box cuối	Khóa ghép cặp một-một, đúng lớp, box trùng, khung âm và GT rỗng
P2 — Có thể sau pilot	KTC trên mẫu nhỏ có thể rất rộng	Báo số cụm độc lập; nếu chưa kết luận thì không mở rộng tuyên bố
P2 — Có thể sau pilot	So sánh với lô B khác phương pháp và khác phân bố	Chỉ dùng làm mốc lịch sử, không dùng làm đối chứng chính
README.md
3. Kế hoạch chạy đề xuất sau khi sửa

Bước 1 — Kiểm tra CPU, chưa dùng GPU
Kiểm tra schema, manifest, hash, quyền chuyển trạng thái, các cổng enough, keep, enable, trial, khứ hồi CVAT đủ bốn trường và tình huống phục hồi khi push/pull thất bại.
Đạt khi: mọi test chặn/cho phép đều đúng; không có nhãn chưa duyệt lọt vào kho chính.




Bước 2 — Khóa dữ liệu và thiết kế M/D
Chốt nguồn 40 khung, manifest và seed; kiểm tra trùng lặp; xác nhận cân bằng lớp/dương-âm; xác định đơn vị bootstrap và ngưỡng B1/B2.
Đạt khi: quyết định lấy mẫu được lưu trước khi xem dự đoán, không thay đổi sau khi biết kết quả.




Bước 3 — Thực hiện Phase 1A
Nhập nhãn chuyên gia, ghi PILOT_OVERRIDE, nhập checkpoint EXP-010, thực hiện quyết định keep, chạy một epoch thử theo đúng kế hoạch và ghi thời gian/VRAM. Không coi model thử một epoch là model dùng cho lô đo.
Đạt khi: toàn bộ bước và sự kiện có log, đúng nguồn nhãn/model, không ghi đè và không bật nhầm lớp.




Bước 4 — Chạy lô đo M/D
Chỉ sau khi các cổng trên đạt. Tạo nháp M, tạo task D vẽ tay, xen kẽ theo thứ tự đã khóa, ghi thời gian mỗi task, kéo nhãn về và đối chiếu với nhãn chuyên gia.
Đạt khi: thu đủ dữ liệu cho cả chỉ số thời gian và chất lượng; mọi trường hợp bất đồng được giữ lại để báo cáo.




Bước 5 — Ra quyết định riêng cho Phase 1A và 1B
- Phase 1A: dựa trên tích hợp, cổng, provenance và khứ hồi.
- Phase 1B: dựa trên thời gian và chất lượng cuối theo ngưỡng đã khóa.
- Nếu mẫu nhỏ hoặc KTC không đủ thông tin, ghi chưa kết luận, dù trung vị đạt ngưỡng.
Không suy rộng kết quả sang cả 7 lớp hoặc sang dự án mới chỉ từ pilot này.



4. Quyết định duyệt
Tôi đề nghị: duyệt có điều kiện phần chuẩn bị và test CPU; chưa duyệt chạy GPU/CVAT toàn bộ cho đến khi đóng ba điểm P0.
Bản v0.1 đã có cấu trúc hợp lý để chứng minh tích hợp và thử đo lợi ích vận hành. Nhưng điều quyết định tính khoa học của lần chạy không phải số giờ GPU: đó là lô đo có đủ độc lập không, phép so sánh M/D có công bằng không, và cổng quyết định có thực sự ngăn việc diễn giải quá mức không.
Một khi ba điểm P0 được giải quyết, có thể chạy pilot. Kết quả âm tính cũng có giá trị: nếu pipeline nối đúng nhưng nháp không giảm công hoặc chất lượng giảm, hệ thống vẫn có thể đạt Phase 1A mà chưa đạt Phase 1B.
Tôi cũng có thể tạo một sơ đồ luồng Phase 1A/1B với các cổng chặn trước GPU để nhóm dùng làm checklist chạy thử.