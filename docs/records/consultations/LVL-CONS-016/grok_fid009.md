Tự vấn & tư vấn chuyên sâu: Cách chia dataset cho khách hàng mới khi chưa có dữ liệu gì
Câu hỏi của bạn là đúng trọng tâm và rất thực tế:
“Chia dataset cho tập khách hàng mới khi chưa biết data của họ, chưa có gì thì làm thế nào?”
Đây không phải vấn đề kỹ thuật đơn thuần, mà là vấn đề thiết kế kiến trúc dữ liệu của toàn bộ LVL. Nếu giải sai từ đầu, sau này sẽ phá vỡ luật Gold set (validation bất biến) và luật không gộp dữ liệu khách.
Dưới đây là cách tư duy đúng và đề xuất thiết kế cụ thể, bám sát các FID đã có (đặc biệt FID-002, 003, 009) + luật tuyệt đối từ slide.

1. Nguyên tắc bất biến phải giữ vững
Dù khách chưa gửi dữ liệu, hệ thống vẫn phải được thiết kế sẵn theo các nguyên tắc sau:

Mỗi dự án khách = một không gian dữ liệu hoàn toàn cô lập (SRS-CS-012).
Gold set là tập validation cố định theo lớp, không bao giờ train, không dùng để chọn prompt/ngưỡng.
Đơn vị độc lập do khách khai (hoặc mức chặt nhất dữ liệu cho phép – D-04). Không bao giờ chia theo ảnh lẻ nếu ảnh đến từ video/lượt chụp.
Tỷ lệ chia và cách chia phải được khai báo trong project.yaml, không hard-code theo Hydro.
Khi chưa có dữ liệu thật → chỉ dùng cơ chế mô phỏng (như hydro_sim) để phát triển và kiểm thử quy trình. Dữ liệu mô phỏng không được dùng để ra quyết định “Good enough?” cho lớp của khách thật.


2. Cách thiết kế cơ chế chia dataset generic (cho khách chưa có data)
Khi chưa biết gì về dữ liệu khách, ta không chia cụ thể, mà thiết kế cơ chế chia trước.
2.1. Khai báo trong project.yaml (mở rộng từ FID-002 / FID-009)
YAMLproject: <mã_khách>
data_root: projects/<mã_khách>/data

independence_unit: <trường do khách khai>   # ví dụ: serial_number, defect_id, video_id... 
                                            # nếu khách không khai → dùng "group" (video/lượt chụp)

split:
  strategy: unit_based                      # bắt buộc theo đơn vị độc lập
  ratios:                                   # Q1 của FID-009 đang hỏi
    gold: 0.15                              # hoặc số đơn vị tối thiểu
    train: 0.70
    holdout: 0.15                           # nếu chọn ADD-05
  min_units_per_class_gold: 5               # luật tối thiểu hiện tại (Andy #70)
  recommended_units_per_class_gold: 15      # khuyến nghị để kết luận tin cậy
  seed: 42
  balance: class_aware                      # cố gắng cân lớp nếu đủ đơn vị
2.2. Logic chia khi dữ liệu khách bắt đầu về
Khi khách gửi dữ liệu lần đầu (hoặc từng đợt):

Hệ thống đọc toàn bộ đơn vị độc lập có trong dữ liệu.
Với từng lớp:
Lấy tất cả đơn vị chứa lớp đó.
Chia theo tỷ lệ đã khai (hoặc theo số đơn vị tối thiểu cho gold).
Đảm bảo một đơn vị chỉ thuộc đúng một tập (gold / train / holdout).

Gold được đóng băng ngay sau khi người gán xong (FID-003) → annotation_hash + dataset_manifest_hash.
Phần còn lại mới được đưa vào vòng Stage 1 (VLM + SAM 3 → người sửa).

2.3. Trường hợp khách gửi dữ liệu rất ít hoặc không cân

Nếu một lớp có < 5 đơn vị → chỉ tạo gold mô tả, không dùng để quyết “Good enough?” chính thức (đúng FID-005).
Nếu dữ liệu về từ từ → cho phép bổ sung gold theo phiên bản (v1 → v2), nhưng điểm chấm cũ vẫn gắn với phiên bản cũ.
Không bao giờ lấy thêm ảnh từ tập train đưa vào gold sau khi đã đóng băng.


3. Xử lý giai đoạn hiện tại (chưa có dữ liệu LineVue)
Hiện tại đang dùng hydro_sim làm dữ liệu mô phỏng → đây là cách đúng.
Khuyến nghị cụ thể cho PA-013 (FID-009):





















Câu hỏiKhuyến nghịQ1. Tỉ lệ 70/15/15Chấp nhận được cho mô phỏng. Nhưng nên để tỷ lệ khai báo được trong project.yaml, không hard-code. Gold nên ưu tiên chất lượng và đa dạng đơn vị hơn là đúng 15%.Q2. Chia Hydro mới cân lớpNên làm. Phiên bản chia cũ (G-cân) còn hạn chế. Tạo lại split mới theo đơn vị độc lập + cố gắng cân bằng số đơn vị/lớp trong gold.Q3. Bỏ G-cânĐồng ý bỏ nếu đã có split mới tốt hơn. Giữ G-579 làm tập tham chiếu hiệu chuẩn (vì đã dùng nhiều trong EXP trước), nhưng không dùng làm gold chính thức nữa.
Lưu ý quan trọng:

Dù chia Hydro đẹp đến đâu, nó vẫn chỉ là mô phỏng quy trình. Khi dữ liệu LineVue thật về, phải tạo project.yaml mới hoàn toàn và chia lại từ đầu theo đơn vị độc lập của khách.

4. Rủi ro nếu thiết kế sai






























Rủi roHậu quảCách phòngHard-code tỷ lệ / cách chia theo HydroKhi khách mới về phải sửa codeMọi thứ đưa vào project.yamlChia theo ảnh lẻRò dữ liệu giữa gold và train (đúng case Hydro từng bị)Bắt buộc theo đơn vị độc lậpCho phép bổ sung gold sau khi đã chấm nhiều modelĐiểm số bị lạc quan dầnChỉ cho phép phiên bản mới, điểm cũ gắn phiên bản cũDùng gold mô phỏng để ra quyết định cho khách thậtSai hoàn toàn mục tiêuTách rõ source: simulation vs source: customer

5. Đề xuất hành động ngay trong phiên này
Theo trạng thái bạn gửi, ưu tiên hiện tại là đẩy PA-012…016.
Với câu hỏi chia dataset, tôi đề xuất thứ tự như sau:

Andy duyệt nhanh PA-013 (FID-009) với hướng:
Q1: Cho phép khai báo ratios trong project.yaml (mặc định 70/15/15 hoặc 80/10/10).
Q2: Đồng ý tạo split Hydro mới cân theo đơn vị + lớp.
Q3: Bỏ G-cân làm gold chính, giữ làm tập tham chiếu nếu cần.

Sau khi PA-013 được duyệt → làm CT-014 (viết project.yaml cho hydro_sim + tệp chia mới).
Commit trước khi chạy lại EXP-001 (đúng CA-007).


Tóm lại:

Khi chưa có dữ liệu khách, ta không chia cụ thể, mà thiết kế cơ chế chia generic theo đơn vị độc lập + khai báo trong project.yaml. Mọi thứ đang làm với Hydro chỉ là mô phỏng quy trình để code và test được thôi.
Bạn muốn tôi viết luôn đề xuất cụ thể cho phần trả lời PA-013 (Q1–Q3) để bạn gửi Andy duyệt không? Hay cần tôi phân tích sâu hơn rủi ro của từng phương án chia?