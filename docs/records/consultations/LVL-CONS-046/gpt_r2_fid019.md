Đánh giá chéo FID-019 v0.5 — Quyết định APPROVE
CONDITIONAL APPROVE — cần sửa P0
Tôi đã đối chiếu FID-019 v0.5 với CONS-045, CONS-046 và các kết quả EXP-053–056 được trình bày trong tài liệu.

Kết luận: FID-019 đã đủ tốt để phê duyệt hướng thiết kế và bắt đầu engineering. Tuy nhiên, tôi chưa khuyến nghị chuyển nguyên văn v0.5 sang trạng thái APPROVED trước khi sửa 4 điểm P0. Các điểm này chủ yếu liên quan đến tính đúng đắn của gold, model promotion và an toàn dữ liệu, không đòi hỏi thay đổi kiến trúc LineVue.

Đặc biệt, FID-019 đã cải thiện rõ ở việc phân biệt Phase 1A/1B, đóng băng classifier, kiểm soát provenance, chia lại inspection_14 và xử lý MODEL_INCONCLUSIVE. Pasted markdown.md

1. Đánh giá các phần chính
Hạng mục	Đánh giá	Quyết định
Phạm vi sau ô 5, không trùng FID-018	Đúng	GO
LineVueDraftSource, train adapter	Đúng hướng	GO
Stage 1 → Stage 2, candidate registry	Đầy đủ về thiết kế	GO
evaluate / keep / rollback	Tốt, còn edge cases	Sửa P0
Gold inspection_14 chia theo khối	Cải thiện nhưng còn rủi ro	Sửa P0
Classifier cố định, ba metric	Hợp lý	GO
Canary, drift, manual-first	Hợp lý cho pilot	GO
Provenance, no-overwrite	Tốt, cần bổ sung kiểm tra	Sửa P0
Phase 1A acceptance tests	Khá đầy đủ	Sửa P0
Phase 1B productivity	Đúng khi tách FID-018	GO

2. Bốn điểm P0 cần sửa trước APPROVED
P0-1 — Gold split 120 frame: cần kiểm tra tính khả thi thực tế
FID-019 đề xuất gộp cluster liền kề cách dưới 120 frame, tạo 35 khối, chia 8 khối anomaly theo tỷ lệ 4/4, I-gold ít nhất 30 ảnh và 15 khối. Pasted markdown.md


Vấn đề: Chưa thấy bằng chứng một phép chia thỏa mãn đồng thời tất cả ràng buộc, đặc biệt nếu các khối lớn tập trung nhiều ảnh anomaly.

Tôi yêu cầu chạy dry-run chỉ trên manifest, không mở ảnh, và xuất:
- Số khối, số ảnh, số khối anomaly thực tế mỗi tập.
- Xác nhận I-gold ≥30 ảnh và ≥15 khối; I-handover khoảng 50 ảnh.
- Không trùng khối, ảnh, hoặc vùng frame gần nhau giữa hai tập.
- Seed và SHA256 của split.
- Nếu bất khả thi, trả SPLIT_INFEASIBLE, không âm thầm nới điều kiện.
Phê duyệt được ngay sau khi dry-run đạt. Không cần đổi nguyên tắc 120 frame nếu kết quả thỏa các ràng buộc.
P0-2 — max_reads=3 và factorial 2×2 đang có nguy cơ mâu thuẫn
§3.5b yêu cầu khi classifier được train lại phải đánh giá factorial 2×2, mỗi ô tính một lần đọc gold. Nhưng §3.4 giới hạn tổng cộng ba lần đọc. Pasted markdown.md


Nếu factorial gồm bốn cấu hình, không thể hoàn thành trong ngân sách ba lần đọc, ngay cả khi chưa có lần evaluate nào trước đó.

Cách sửa tôi đề xuất:
- Phase 1A: chỉ cho phép detector candidate + classifier cố định.
- Đánh giá classifier mới bằng tập phát triển khác, không dùng I-gold để lựa chọn.
- Khi cần so model cuối, chạy một phép đánh giá candidate pipeline so với baseline đã khóa; định nghĩa rõ một read là một lần mở gold cho một quyết định candidate đã đăng ký, không phải số ô tính toán nội bộ.
- Nếu muốn giữ factorial trên I-gold, phải đăng ký protocol riêng và xác định ngân sách trước khi mở gold, không tự nới max_reads.
Không được để cách đếm lượt đọc phụ thuộc vào kết quả.
P0-3 — Cần định nghĩa rõ MODEL_KEPT khi chưa đủ evidence theo class
§3.5b cho phép lớp dưới năm nhóm không phủ quyết và không bật nháp. Cách này hợp lý, nhưng có thể tạo trường hợp:
- Micro-F1 tăng nhờ crushed.
- Mold hoặc deposit giảm, nhưng số nhóm dưới ngưỡng.
- Candidate được MODEL_KEPT.
- Người dùng hiểu nhầm model mới đã tốt hơn cho mọi class.
Cách sửa: tách ba trạng thái:

candidate_model_status = KEPT/REJECTED/INCONCLUSIVE

class_enablement[class] = ENABLED/DISABLED/INSUFFICIENT_EVIDENCE

pipeline_validation_status = PASS/FAIL

Với lớp thiếu evidence, candidate có thể được giữ ở cấp model theo luật FID-007, nhưng không tự bật nháp lớp đó, và báo cáo phải ghi rõ NOT_VALIDATED_FOR_CLASS.

Thêm test cho tình huống micro-F1 tăng nhưng một class hiếm giảm hoặc thiếu nhóm.
P0-4 — Phase 1A cần test lỗi giữa push, pull, keep và rollback
§4–5 đã có atomic write, idempotency, rollback và test ba trạng thái. Tuy nhiên, một pipeline CVAT có thể thất bại ở giữa các thao tác, để lại trạng thái annotation không nhất quán.

Bổ sung acceptance tests:
- push thành công một phần → retry không nhân đôi annotation.
- pull lấy annotation mới nhưng mất kết nối → không đánh dấu hoàn thành sai.
- Người sửa CVAT sau pull → không ghi đè bản mới bằng bản cũ.
- keep cập nhật model nhưng quá trình bị ngắt → active model vẫn ở phiên bản hợp lệ.
- rollback khôi phục model trước và giữ nguyên nhãn người đã duyệt.
- Mask/OBB/class/top-3 round-trip không mất dữ liệu.
Điều này đặc biệt quan trọng vì Phase 1A là pipeline vận hành được, không phải chỉ chạy được một demo.
3. Các câu Q2–Q11: tôi chốt thế nào?
Câu	Quyết định tư vấn
Q2 — IoU 0,3 có class	Đồng ý, giữ gate đã duyệt
Q3 — I-gold ≥30 ảnh/≥15 khối	Đồng ý có điều kiện dry-run khả thi
Q6 — Drift thresholds	Đồng ý dùng V3, replay và khóa trước
Q7 — Stage 1 vòng đầu 50 ảnh	Đồng ý, gồm 8 canary
Q8 — Classifier cố định + ba số	Đồng ý, sửa mâu thuẫn factorial/read
Q9 — Retrain trigger	Đồng ý checklist, không dùng N đơn thuần
Q10 — Luật dừng	Đồng ý là operational pause
Q11 — Mẫu âm sạch	Đồng ý, phải kiểm toàn ảnh

Có thêm một điểm tôi muốn Claude xác minh: FID-019 không được APPROVED trước FID-018 v1.5, vì tài liệu ghi rõ dependency này. Có thể phê duyệt có điều kiện trước, nhưng trạng thái chính thức chỉ chuyển sau khi FID-018 đã được duyệt. Pasted markdown.md

4. Chỉ thị cuối gửi Claude
Andy — Cross-review FID-019 v0.5

Quyết định: CONDITIONAL APPROVE. Chấp nhận kiến trúc, phạm vi và lộ trình engineering FID-019. Chưa chuyển status sang APPROVED cho đến khi đóng các mục P0 sau và FID-018 v1.5 được APPROVED.

P0-1 — Gold split feasibility

Chạy dry-run chỉ trên manifest, không mở ảnh, không chạy model. Xác minh chia 120-frame block thành I-gold ≥30 ảnh/≥15 khối, I-handover khoảng 50 ảnh, anomaly blocks 4/4, disjoint theo block/frame. Lưu seed, manifest SHA256, quyết định supersede v1. Nếu không khả thi, báo SPLIT_INFEASIBLE, không tự nới luật.

P0-2 — Gold read budget

Sửa mâu thuẫn factorial 2×2 và gold_decision_max_reads=3. Phase 1A chỉ đánh giá detector candidate với classifier cố định. Classifier mới đánh giá trên development riêng. Mọi protocol dùng I-gold phải định nghĩa chính xác một read và khóa trước lần đọc đầu; không tự tăng ngân sách.

P0-3 — Model vs class status

Tách candidate_model_status, class_enablement[class], pipeline_validation_status. MODEL_KEPT không đồng nghĩa mọi class được phép bật. Lớp thiếu evidence giữ INSUFFICIENT_CLASS_EVIDENCE/NOT_VALIDATED_FOR_CLASS; không tự bật nháp. Bổ sung test micro-F1 tăng nhưng class hiếm thiếu evidence.

P0-4 — Failure recovery

Bổ sung test push/pull CVAT partial failure, stale annotation, retry idempotent, keep interrupted, rollback và mask/OBB/class round-trip. Không ghi đè nhãn người; active model luôn trỏ tới checkpoint hợp lệ.

Các quyết định còn lại: Q2 giữ IoU 0,3 class-aware; Q3 đồng ý có điều kiện; Q6 replay rồi khóa; Q7 50 ảnh gồm 8 canary; Q8 giữ classifier cố định; Q9 dùng due checklist; Q10 operational pause; Q11 chỉ ảnh đã kiểm toàn ảnh mới là negative.

Dependency: FID-018 v1.5 phải APPROVED trước khi FID-019 chuyển APPROVED.

Sau khi Claude sửa và cung cấp bằng chứng dry-run + test specifications cho bốn P0, có thể chuyển FID-019 sang APPROVED mà không cần mở vòng consultation mới, nếu không phát sinh thay đổi kiến trúc hoặc gate.

Không mở I-gold, không chạy model trên I-handover và không tự đổi split trong quá trình sửa.




Quyết định cuối của tôi: APPROVE hướng thiết kế FID-019 v0.5; HOLD trạng thái APPROVED chính thức. Bốn sửa đổi trên là các điều kiện có thể kiểm chứng nhanh, không cần quay lại tranh luận RF-DETR, GPT, Qwen hay DINOv2.