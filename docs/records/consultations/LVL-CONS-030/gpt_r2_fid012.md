Rà soát FID-012 v1.2 và đề xuất bản sửa đổi v1.3
Tôi đã đọc FID-012 v1.2 trong file đính kèm. Kết luận: giữ nguyên quyết định APPROVED của v1.2 cho phạm vi đã duyệt; nhưng nếu bổ sung quy trình kiểm nhãn/ca biên theo phần tư vấn trước, nên phát hành v1.3 như một sửa đổi có kiểm soát, không sửa ngầm bản đã duyệt.
Điểm quan trọng: FID-012 là đặc tả pipeline Stage 0 Qwen + kNN + SAM 3. Quy trình audit nhãn là hoạt động hỗ trợ kiểm soát dữ liệu, không nên biến FID-012 thành một đặc tả huấn luyện hay tự động sửa nhãn. Các bước chi tiết audit vẫn nên nằm trong FID-014 hoặc một EXP riêng; FID-012 chỉ cần khóa các điều kiện để pipeline không dùng sai dữ liệu audit.
Các bổ sung cần đưa vào FID-012
Vị trí	Nhận xét	Sửa đổi đề nghị
§3.1 Dữ liệu và độc lập	Đã nêu bộ nhớ good, split và lịch sử tiếp xúc hold, nhưng chưa khóa rõ tác động của nhãn được audit/cập nhật	Phân biệt nhãn gốc khách hàng, nhãn đã người kiểm duyệt xác nhận, và nhãn chưa chắc chắn; lưu phiên bản, lý do, người duyệt và thời điểm. Không ghi đè nhãn gốc
§3.5 P0	P0b hiện là tập khoanh vị trí chẩn đoán, sau FID-014 và chọn độc lập hàng điểm model. Đây là hàng rào tốt	Bổ sung rằng mẫu ngẫu nhiên P0b không được chọn theo điểm, thứ hạng hay bất đồng model. Ca nghi ngờ do model gợi ý chỉ là mẫu bổ sung/challenge, báo riêng
§3.6 P1	Ngưỡng vùng lấy từ 10% good train_fit để riêng; bộ nhớ kNN dựa trên good train_fit	Nêu rõ mọi nhãn được sửa sau audit chỉ được đưa vào bộ nhớ/ngưỡng sau khi duyệt, tạo dataset/artefact mới và ghi hash. Không âm thầm tái sử dụng kết quả cũ
§3.9 V	hold được chấm một lần sau khi khóa cấu hình; đây là nguyên tắc cần bảo toàn	Ghi rõ audit nhãn hoặc xem ca hold không được dùng để chọn model, prompt, tiền xử lý, ngưỡng, biến thể P1/P2. Nếu nhãn hold được kiểm lại theo một protocol riêng, phải giữ kết quả theo nhãn gốc và báo nhãn đã adjudicate riêng
§5 Test	Có unit test kỹ thuật, chưa có kiểm thử quản trị dữ liệu audit	Thêm test/kiểm tra hồ sơ: nhãn gốc bất biến; audit không tự sửa nhãn; tập audit không bị trộn vào Gold; split/group không đổi; artefact bộ nhớ và ngưỡng có hash
§6 Rủi ro	Đã nêu train_dev nhỏ và nguy cơ P1 chưa kết luận	Thêm rủi ro verification/selection bias: nếu chỉ kiểm các ảnh model nghi ngờ, không thể dùng tỷ lệ lỗi trong số đó để ước lượng tỷ lệ nhãn sai toàn dataset
Phần tư vấn nên được chuyển thành nguyên tắc bắt buộc
1. Model chỉ ưu tiên ca cần người xem; không quyết định nhãn đúng/sai. Điểm bất thường, bất đồng giữa mô hình, hoặc bản đồ vùng chỉ là tín hiệu chọn ca. Không tự động relabel.
2. OOF và bộ nhớ phải group-aware. Nếu dùng dự đoán ngoài mẫu để xếp hạng ca nghi nhãn, phải tách theo nhóm độc lập/inspection run, không chia ngẫu nhiên từng frame. Với các run train_dev chỉ có một nhãn, không tuyên bố có thể đánh giá phân biệt trong-run cho run đó.
3. Giữ mẫu audit ngẫu nhiên bên cạnh mẫu challenge. Mẫu ngẫu nhiên dùng ước lượng tình trạng nhãn trong quần thể; mẫu bất đồng/hard-case dùng tìm lỗi có hệ thống. Không gộp hai tỷ lệ thành một nếu chưa điều chỉnh xác suất lấy mẫu.
4. Gold là tập đánh giá độc lập, không phải tập để train hay chọn ngưỡng. Gold phải được chọn và khóa tách biệt với ảnh/nhãn dùng xây bộ nhớ, hiệu chỉnh ngưỡng hoặc phát triển pipeline.
5. Không mở rộng kết luận từ image-level sang localization. Xác nhận “ảnh có lỗi/không lỗi” không tự tạo ground-truth polygon/mask. Các chỉ số pointing, mask, phủ/phình vẫn cần vùng chuyên gia tương ứng.
6. Nếu audit dẫn đến thay đổi nhãn hoặc tập dữ liệu, đó là phiên bản dữ liệu mới. Phải ghi số ảnh/nhóm bị sửa, lý do, người duyệt, hash và tác động lên bộ nhớ/ngưỡng; không chỉ chạy lại và thay số báo cáo.
Các nguyên tắc này phù hợp với hướng v1.2 đã chốt: P0b chọn độc lập hàng điểm model, P1 C2 chỉ là lựa chọn tạm, và hold chỉ mở sau khi cấu hình khóa. Pasted markdown.md
Pasted markdown.md
Pasted markdown.md

Đoạn văn đề nghị chèn vào v1.3
Có thể thêm tiểu mục §3.1a — Audit nhãn và bảo toàn vai trò tập dữ liệu:
Audit nhãn là bước kiểm soát dữ liệu, không phải bước tự động sửa nhãn hoặc thay đổi pipeline. Mọi điểm số, thứ hạng, bản đồ bất thường và bất đồng giữa model chỉ được dùng để đề xuất ca cần người xem. Người duyệt quyết định trạng thái nhãn; model không được tự chuyển good thành anomaly hoặc ngược lại.
Audit phải phân biệt:
- Mẫu ngẫu nhiên: chọn độc lập với điểm model, dùng để ước lượng chất lượng nhãn trong phạm vi lấy mẫu.
- Mẫu challenge: chọn từ ca nghi ngờ, bất đồng hoặc khó; dùng phát hiện lỗi có hệ thống, không dùng trực tiếp để ước lượng tỷ lệ nhãn sai toàn dataset nếu không hiệu chỉnh theo thiết kế lấy mẫu.
- Gold: tập đánh giá độc lập, đóng băng; không dùng huấn luyện, xây bộ nhớ kNN, chọn prompt, tiền xử lý hoặc ngưỡng.
Mỗi thay đổi nhãn phải giữ nhãn gốc và ghi nhãn đã duyệt, lý do, người duyệt, thời điểm, phiên bản dữ liệu và hash. Nếu thay đổi nhãn làm thay đổi bộ nhớ good, ngưỡng vùng hoặc kết quả P1/P2, phải tạo artefact phiên bản mới và ghi rõ các kết quả nào cần chạy lại.
Không audit/chọn ca theo model trên hold trước lần validation đã khóa. Nếu có protocol kiểm nhãn riêng cho hold, phải được Andy phê duyệt trước; báo cáo riêng theo nhãn gốc và nhãn adjudicate, không dùng kết quả đó để lựa chọn hay điều chỉnh pipeline.

Thêm vào §5 Test
Kiểm tra quản trị dữ liệu: (1) nhãn gốc không bị ghi đè; (2) audit không tự động sửa nhãn; (3) danh sách mẫu ngẫu nhiên không phụ thuộc điểm model; (4) Gold không giao với tập dùng xây bộ nhớ/hiệu chỉnh ngưỡng; (5) mọi thay đổi nhãn tạo phiên bản và hash mới; (6) hold không được dùng chọn cấu hình sau khi mở.

Lịch sử phiên bản đề nghị
v1.3 — sửa đổi kiểm soát audit nhãn: bổ sung nguyên tắc audit chỉ hỗ trợ người duyệt; tách mẫu ngẫu nhiên và challenge; bảo toàn nhãn gốc và phiên bản dữ liệu; khóa Gold/hold khỏi train và lựa chọn pipeline; thêm kiểm thử quản trị dữ liệu. Không thay đổi thuật toán P1, lựa chọn C2 tạm, prompt, chỉ số hay cổng P2/P3/V của v1.2.

Phán quyết duyệt
Tôi khuyến nghị duyệt v1.3 sau khi đưa các điều khoản trên vào, với ranh giới sau:
- FID-012: giữ pipeline, đầu ra, chỉ số và các cổng; bổ sung guardrail audit.
- FID-014 / EXP audit: quy định chi tiết cách lấy mẫu, OOF/group split, cách người duyệt phân loại ca, cách tính tỷ lệ và khoảng tin cậy.
- Không thay đổi ngay: P1/P2, prompt, ngưỡng và bộ nhớ; chỉ cập nhật khi audit được duyệt tạo ra dữ liệu mới và có quyết định chạy lại.
Lưu ý: đây là nội dung rà soát và đề xuất sửa đổi, chưa phải bản file FID-012 v1.3 đã được chỉnh sửa. Bản hiện có ghi v1.2 APPROVED ngày 2026-10-18. Pasted markdown.md