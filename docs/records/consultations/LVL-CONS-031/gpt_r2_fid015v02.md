Cross-check cuối — LVL-FID-015 v0.2
Tôi sẽ kiểm tra theo hướng có thể duyệt để bắt đầu code và chạy thí nghiệm hay chưa, không chỉ rà lỗi câu chữ. Tôi sẽ tách rõ: lỗi chặn triển khai, điểm cần sửa trong thiết kế, và những giả thuyết phải để thí nghiệm quyết định.
Đánh giá sơ bộ: FID-015 v0.2 đã có cấu trúc tốt: tách lỗi định vị, lỗi mask và lỗi phân lớp; chia dữ liệu theo lỗi vật lý; giữ Gold mù; không tự động chấp nhận top-1; và không dùng anchors Hydro cho LineVue. Tuy vậy, tôi chưa khuyến nghị đóng trạng thái DRAFT ngay, vì có vài điểm về phép chia dữ liệu và cách đánh giá cần chốt để kết quả không gây hiểu lầm. LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md

1. Các điểm cần sửa trước khi duyệt

P0 — §3.4 và §11: số cấu hình embedding chưa khớp với giới hạn 15
Tài liệu ghi E-crop có 3 mức lề {0; 0,25; 0,5} và có thể dùng CLS hoặc trung bình patch token; ngoài ra còn E-mask và E-early. Nếu mỗi cách lấy đặc trưng được tính riêng, số embedding có thể là 8 cấu hình, không phải 5: 3 mức lề × 2 cách lấy đặc trưng, cộng E-mask và E-early. Khi nhân với 3 cách so lớp, tổng có thể là 24 cấu hình, vượt giới hạn 15. LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md

Sửa: liệt kê chính xác từng cấu hình A1. Để giữ trần 15, cần khóa trước 5 embedding cụ thể, hoặc thay giới hạn 15 bằng giới hạn phù hợp. Không được để cách diễn giải này cho người code tự quyết.




P0 — §3.4: K = 10 không khả thi cho mọi lớp
Chia A-anchor/A-dev theo tỷ lệ 80/20 trên số lỗi vật lý. Bent strand và welded strand mỗi lớp có 11 lỗi vật lý TRAIN; A-anchor chỉ có khoảng 8–9 lỗi vật lý nếu chia theo tỷ lệ này. Vì mỗi anchor phải thuộc một lỗi vật lý khác nhau, K = 10 không thể chạy cho hai lớp đó. LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md

Sửa: dùng \(K \in \{1,3,5,\text{all}\}\) cho mọi lớp; hoặc định nghĩa rõ K tối đa theo số lỗi vật lý trong A-anchor. Không được âm thầm lấy nhiều anchor từ cùng một lỗi để đủ K.




P1 — §2, §3.4: cần phân biệt dữ liệu được dùng và dữ liệu được phép làm anchor
§2 nói dùng hết nhãn TRAIN, nhưng đồng thời chia thành A-anchor và A-dev. Hai ý này chỉ nhất quán nếu “dùng hết nhãn” nghĩa là dùng toàn bộ TRAIN trong quy trình, không có nghĩa mọi lỗi đều được dùng làm anchor.
Sửa: ghi rõ:
- A-anchor: nguồn duy nhất được lấy anchors.
- A-dev: chọn embedding, cách so lớp và ngưỡng; không được dùng làm anchors.
- Gold: chỉ đánh giá sau khi khóa cấu hình, không dùng để chọn tham số.
Nếu không ghi rõ, rất dễ xảy ra rò rỉ giữa bộ mẫu và bộ đánh giá.




P1 — §3.5 và §4: không gộp kết quả Q-oracle khác loại vùng
Q-oracle dùng mask chuyên gia cho lỗi có mask, nhưng dùng box chuyên gia cho các lỗi còn lại. Hai nhóm có chất lượng vùng truy vấn khác nhau; box có thể chứa nhiều nền hơn mask. Nếu gộp thành một con số chung, kết quả có thể phản ánh chất lượng vùng cắt chứ không chỉ năng lực phân lớp. LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md

Sửa: báo cáo riêng ít nhất:
- Q-oracle trên nhóm có expert mask.
- Q-oracle trên nhóm chỉ có expert box.
- Q-sam trên chính nhóm lỗi có thể đối chiếu hợp lệ.
Không diễn giải chênh lệch giữa các nhóm như thể chỉ có một biến thay đổi.



2. Các điểm quan trọng nên khóa trong tiêu chí triển khai
Vị trí	Cross-check	Quyết định đề nghị
§2, §7	Chia theo unit và kiểm tra dHash giữa A-anchor/A-dev	Giữ. Bổ sung điều kiện dHash phải có ngưỡng và cách xử lý cặp trùng được định nghĩa trong README/test, không chỉ ghi “phát hiện”.
§3.2	E-mask có thể chỉ chứa rất ít patch với lỗi mảnh	Giữ patches_in_mask; định nghĩa hành vi khi dưới 2 patch. Không tự động xem embedding đó đáng tin.
§3.3	possible_new_class dựa trên \(s_1 < \tau\)	Giữ như cờ rà soát, không kết luận chắc chắn là lớp mới. Điểm thấp cũng có thể do lớp đã biết nhưng hình thái khác hoặc vùng truy vấn kém.
§3.4	Chọn cấu hình theo top-1 macro trên A-dev	Giữ, nhưng ghi rõ kết quả A-dev là kết quả chọn lựa, không phải ước lượng hiệu năng độc lập.
§3.4	K và 5 lần rút mẫu	Giữ các lần rút có seed cố định; báo số lỗi vật lý thực tế ở mỗi K và độ biến thiên. K = all không phải phép rút ngẫu nhiên.
§3.6	Top-3 và 3 anchors gần nhất, không hiện cosine	Giữ. Cần bảo đảm ảnh anchors hiển thị đúng phiên bản lớp và bộ anchors đang chạy.
§4	Bootstrap theo lỗi vật lý	Giữ đơn vị bootstrap là lỗi vật lý, nhưng cảnh báo rằng các lớp chỉ có khoảng 11 lỗi vật lý vẫn cho khoảng tin cậy rất bất ổn.
§4, §5	Kiểm tra nhiễm nền trước khi đưa vào Stage 1	Giữ. Chưa có kết quả A2 thì chưa được tuyên bố mô hình đã loại trừ lối tắt nền/lượt.
§8	A1 → A2 → Gold → Q-sam	Giữ thứ tự. Không mở Gold để quyết định encoder, lề crop, K, τ hay δ.
§0, §9	Hydro không làm thư viện anchors cho LineVue	Giữ. Anchors LineVue phải do người có chuyên môn chọn và xác minh từ dữ liệu của chính LineVue.
Các điểm trên là kiểm tra logic của giao thức trong tài liệu; chúng không phải bằng chứng rằng mô hình đã đạt độ chính xác hoặc đã loại bỏ được nhiễm nền. LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md

3. Kiểm tra phạm vi và tuyên bố
Có ba ranh giới nên giữ nguyên:
- Không suy ra năng lực phân lớp từ AUROC phát hiện bất thường. DINOv2-small là baseline hợp lý để thử nghiệm, nhưng kết quả phân lớp 7 lớp vẫn phải được đo riêng.
- Không coi Q-oracle là kết quả đầu-cuối. Q-oracle chủ yếu đo phân lớp trên vùng chuyên gia; Q-sam bao gồm ảnh hưởng của mask; Q-e2e phải tính cả trường hợp VLM tìm trượt vùng.
- Không tuyên bố giảm công người duyệt trước pilot. Ước lượng từ top-1/top-3 chỉ là estimate; lợi ích thực tế cần đo thời gian, tỷ lệ sửa, tỷ lệ chấp nhận gợi ý sai và chất lượng nhãn cuối trong pilot có đối chứng. LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md
Tôi chưa xác minh độc lập toàn bộ nội dung của các bài tham khảo được liệt kê trong FID-015 ở lượt này. Vì vậy, cross-check này xác nhận tính nhất quán nội bộ của thiết kế, không phải chứng nhận mọi trích dẫn học thuật đều chính xác.
4. Quyết định cuối
Khuyến nghị: duyệt có điều kiện
Có thể duyệt phần thiết kế và bắt đầu chuẩn bị code CPU sau khi sửa các điểm P0. Chưa nên khóa FID-015 v0.2 làm bản triển khai cuối cùng trước khi chốt các câu hỏi ở §11.

Checklist bắt buộc trước khi chuyển sang APPROVED
[ ] Liệt kê rõ 5 embedding A1 hoặc điều chỉnh trần 15 cấu hình cho khớp.
[ ] Sửa K để mọi lớp đều chạy được mà không lặp lỗi vật lý.
[ ] Định nghĩa rõ A-anchor, A-dev và điều kiện không rò dữ liệu.
[ ] Tách kết quả Q-oracle theo loại vùng mask/box.
[ ] Giữ Gold mù và khóa toàn bộ tham số trước khi chấm.
[ ] Giữ các tuyên bố về giảm công người duyệt ở mức estimate cho đến pilot.
0/6 mục được đánh dấu hoàn tất trong checklist này.

Kết luận: ý tưởng lõi của FID-015 đáng triển khai và phù hợp với luồng “máy gợi ý, người quyết”. Hai lỗi rõ nhất cần sửa là lưới embedding không khớp giới hạn cấu hình và K = 10 không khả thi cho các lớp ít lỗi vật lý. Sau đó cần khóa ranh giới A-anchor/A-dev và báo cáo Q-oracle theo nhóm vùng. Những sửa đổi này không đòi hỏi thay đổi mục tiêu dự án hay huấn luyện một mô hình mới ngay từ đầu.