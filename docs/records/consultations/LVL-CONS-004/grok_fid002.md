Tư vấn chuyên sâu LVL-FID-002 v0.1 (DRAFT)

Dự án + lớp: khai lớp, trạng thái từng lớp, cô lập dữ liệu giữa dự án
Tôi đã đọc kỹ toàn bộ FID-002, đối chiếu trực tiếp với SRS v0.3 (đặc biệt SRS-CS-001, CS-011, CS-012), SOFTWARE_ARCHITECTURE.md, FID-001 đã APPROVED, và các ô slide SL1-1 + SL1-a.

1. Đánh giá tổng quan mức độ bám sát đề bài
Điểm mạnh rõ ràng:

Đúng trọng tâm các yêu cầu cốt lõi:
SRS-CS-001 (Define class: type, anchors, prompts)
SRS-CS-011 (Cold start chạy một lần cho mỗi lớp, mỗi dự án; lớp vào vòng ở thời điểm khác nhau)
SRS-CS-012 (Dữ liệu khách không bao giờ gộp giữa các dự án)

Thiết kế project.yaml + classes_state.json là cách đúng và sạch để hiện thực hóa “Classes join the loop at different times”.
Cô lập dữ liệu được đặt lên hàng đầu (đúng luật tuyệt đối SL1-a).
Phạm vi được kiểm soát tốt: không đụng gold, VLM, SAM, scoring, Stage 1/2.

Kết luận mức độ phù hợp:

FID này cần thiết và đúng chỗ. Nó là nền tảng cấu trúc dữ liệu + trạng thái cho toàn bộ hệ thống. Tuy nhiên bản v0.1 còn khá mỏng về thiết kế chi tiết và còn một số điểm cần siết chặt trước khi đưa lên APPROVED.

2. Phân tích chi tiết theo từng phần
2.1. Khai báo dự án (project.yaml) — SL1-1
Ưu điểm:

Giữ được tính tổng quát (không hard-code số lớp, tên lớp).
Có trường added: YYYY-MM-DD → hỗ trợ tốt việc lớp vào ở thời điểm khác nhau.
data_root rõ ràng → thuận lợi cho cô lập.

Điểm cần cải thiện / làm rõ:






























Vấn đềMức độKhuyến nghịtype chỉ hỗ trợ box | pointTrung bìnhChấp nhận được tạm thời (vì OPN-09 chưa trả lời), nhưng nên ghi rõ đây là giả định và để mở rộng dễ dàng sau này (ví dụ thêm mask, obb nếu James yêu cầu).prompts là list, zero-shot chỉ dùng câu đầuTốtNên cho phép nhiều prompt và có cơ chế chọn / thử prompt sau này (dù hiện tại zero-shot dùng câu đầu).anchors để trốngĐúng với zero-shotGiữ nguyên. Chỉ cần đảm bảo schema cho phép có ảnh mẫu sau này mà không phá vỡ tương thích.Thiếu trường bắt buộc khác?—Nên cân nhắc thêm description (ngắn) và created_by để truy vết.
2.2. Sổ trạng thái từng lớp (classes_state.json)
Đây là phần quan trọng nhất của FID này.
Luồng trạng thái đề xuất:
textDEFINED → GOLD_READY → DRAFTED → SCORED → { STAGE1_WITH_DRAFTS | STAGE1_FROM_SCRATCH } → STAGE2
Đánh giá:

Logic đúng với slide (SL1-5 → YES/NO → Stage 1, sau đó mới sang Stage 2).
Việc bắt buộc có người quyết định YES/NO (ghi tên) là đúng tuyệt đối (OPN-04 + “công cụ không tự quyết”).
Thêm lớp mới không ảnh hưởng lớp cũ → đúng SL1-a.

Điểm yếu / rủi ro thiết kế:

Trạng thái lưu bằng JSON thường → dễ bị sửa tay (R1 đã nhận ra).
→ Khuyến nghị mạnh: chuyển sang append-only log (event sourcing nhẹ) hoặc ít nhất là có history[] + hash của bằng chứng (file chấm, gold snapshot…).
Thiếu một số trạng thái trung gian quan trọng:
Sau khi người sửa trong CVAT ở Stage 1 → cần trạng thái kiểu LABELS_VERIFIED hoặc READY_FOR_TRAIN trước khi sang Stage 2.
Khi retrain ở Stage 2 thất bại (không tốt hơn gold) → model cũ vẫn được giữ, trạng thái lớp không nên bị đẩy lùi.

Chưa nói rõ ai được quyền chuyển trạng thái (chỉ Andy? hay sau này nhiều người?).

2.3. Cô lập dữ liệu (SRS-CS-012) — Luật tuyệt đối
Đây là phần FID làm tốt nhất về ý tưởng, nhưng cần siết ở mức triển khai.
Điểm tốt:

Mọi đường dẫn phải resolve bên trong data_root.
Có tiêu chí T4 (test 2 dự án không đọc chéo).

Khuyến nghị bổ sung bắt buộc:

Không chỉ chặn .. và đường dẫn tuyệt đối. Nên dùng cơ chế mạnh hơn:
Resolve path → kiểm tra Path.resolve().is_relative_to(data_root.resolve()).
Tất cả hàm đọc ảnh / nhãn / dự đoán / model bắt buộc đi qua một lớp ProjectDataAccess (không cho phép truyền đường dẫn thô từ bên ngoài).

Test phải cover cả trường hợp symlink và hardlink nếu môi trường cho phép.
Model weights, file chấm, file trạng thái cũng phải nằm trong data_root hoặc một thư mục project-scoped rõ ràng.

2.4. Tiêu chí đạt (T1–T5)
T1–T5 nhìn chung hợp lý và đủ để kiểm soát chất lượng.
Đề xuất bổ sung tiêu chí:

T6 (mới): Không cho phép hai lớp trùng tên (không phân biệt hoa thường).
T7 (mới): Khi chuyển sang STAGE1_WITH_DRAFTS hoặc STAGE1_FROM_SCRATCH phải ghi rõ người quyết định + lý do ngắn (hoặc mã bằng chứng).
T8 (mới): File classes_state.json phải có version schema để sau này migrate được.


3. Các câu hỏi / quyết định cần Andy chốt trước khi APPROVED






























IDCâu hỏiKhuyến nghị của tôiQ1OPN-09 vẫn mở (Type, anchors, prompts nghĩa chính xác)Giữ giả định hiện tại, ghi rõ trong FID là tạm thờiQ2Một lớp có được “reset” cold start không?Không. Lớp cũ đóng băng, muốn đổi định nghĩa thì tạo lớp mới (tên mới). Đúng tinh thần “runs once per class”Q3Có cần hỗ trợ xóa / ẩn lớp không?Phase 1: chưa cần. Chỉ cho phép đóng băngQ4classes_state.json có được phép sửa tay không?Không. Chỉ được thay đổi qua API/hàm có kiểm tra điều kiện

4. Đánh giá mức độ sẵn sàng & khuyến nghị chỉnh sửa
Mức độ sẵn sàng hiện tại: 65–70%.

Đủ ý tưởng và đúng hướng, nhưng còn mỏng về:

Cơ chế lưu trạng thái an toàn (append-only / history)
Enforcement cô lập dữ liệu ở mức code (không chỉ validate path)
Một số trạng thái trung gian của vòng đời lớp
Quyền chuyển trạng thái

Khuyến nghị hành động trước khi đưa lên APPROVED:

Bổ sung cơ chế history + hash bằng chứng cho mọi lần chuyển trạng thái.
Siết phần cô lập dữ liệu (ProjectDataAccess layer).
Làm rõ hơn vòng đời trạng thái (đặc biệt đoạn Stage 1 → Stage 2).
Thêm 2–3 tiêu chí đạt liên quan đến an toàn trạng thái và cô lập.
Ghi rõ giả định về type và cách xử lý khi James trả lời OPN-09.


5. Kết luận chuyên môn
LVL-FID-002 là FID cần thiết và đúng trọng tâm. Nó giải quyết đúng ba yêu cầu nền tảng của Cold Start: khai lớp, trạng thái theo lớp, và cô lập dữ liệu dự án.
Bản v0.1 còn ở mức “đúng ý tưởng, chưa đủ cứng về thiết kế triển khai”. Nên chỉnh sang v0.2 với các điểm nêu trên trước khi Andy duyệt.
Bạn muốn tôi đề xuất luôn nội dung cụ thể cho bản v0.2 (viết lại các mục 3.2, 3.3 và bảng tiêu chí đạt) không? Hay bạn sẽ tự chỉnh rồi gửi lại bản mới để tôi review tiếp?