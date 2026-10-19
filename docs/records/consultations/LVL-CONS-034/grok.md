Phản biện thiết kế + Trả lời 12 câu hỏi + Đề xuất thiết kế cuối

1. Phản biện §1.4 (thiết kế hiện tại) và §1.5 (các hướng)




























































ĐiểmĐánh giáSửa đề xuấtKhai lớp hiện tại chỉ có type / prompts / anchors / definition_versionThiếuThiếu tên chuẩn, định nghĩa nghiệp vụ, từ đồng nghĩa, ví dụ âm, tiêu chí chấp nhận, người định nghĩa/duyệt. Đây là lỗ hổng trung tâm.Rubric Good/Anomaly do AI + chủ dự án (không chuyên gia)Rủi roĐúng thực tế nguồn lực, nhưng thứ tự “AI soạn → chủ dự án sửa” dễ thành định nghĩa chủ quan. Cần quy trình tối thiểu có khách duyệt.Kết luận từ số đo: VLM nhỏ không thay GPT; anchors hoạt động; box > pointĐúngGiữ. Đây là nền tảng vững.H1 – Chuyên gia khai Class Card trướcĐúng hướng, thiếu thực tếLý tưởng nhưng khách mới thường không có chuyên gia. Cần phiên bản tối thiểu khi không có chuyên gia.H2 – Khám phá trước, đặt tên sauĐúng với khách cold-startPhù hợp nhất khi chưa có tên lớp. Rủi ro cụm hình ≠ lớp nghiệp vụ → bắt buộc người duyệt cụm + chuẩn hoá.H3 – Dataset công khai làm từ điển nội bộĐúng giới hạnChỉ dùng tên + mô tả chữ làm gợi ý ontology; tuyệt đối không dùng ảnh/embedding.H4 – Chuẩn hoá chữCần nhưng nguy hiểmBảng đồng nghĩa + người duyệt là bắt buộc. Text embedding một mình dễ gộp nhầm.H5 – CLIP-family cho bước “lỗi gì”Phụ, không chínhCó thể thử song song, nhưng DINOv2 + anchors hiện đo được tốt hơn trên dữ liệu này. Prompt chữ vẫn cần cho tài liệu và CLIP.H6 – Tách 3 tầngĐúng và nên làmTên lớp · mức chấp nhận · bất đồng người phải tách. Không tách sẽ trộn “là gì” với “có được chấp nhận không”.Bảng model ↔ cái nó tiêu thụGần đúngSửa nhẹ: bước “lỗi gì” ưu tiên DINOv2 + anchors; CLIP/VLM là lớp phụ / gợi ý chữ.
Tóm tắt phản biện:

Thiết kế hiện tại còn thiếu tầng Class Card (chuẩn hoá ngữ nghĩa). Hướng đúng nhất là H2 + H6 + phiên bản tối thiểu của H1: khám phá từ dữ liệu → người duyệt cụm → tạo Class Card → anchors từ cụm đã duyệt. VLM nhỏ không được giao vai trò đặt tên tự do.

2. Trả lời 12 câu hỏi (§1.7)
1. Class Card – cấu trúc tối thiểu / đầy đủ

→ Tối thiểu: class_id, tên chuẩn, định nghĩa ngắn, 5–10 anchors dương, ví dụ âm/dễ nhầm, tiêu chí chấp nhận/từ chối, người định nghĩa, phiên bản, ngày.

Đầy đủ thêm: từ đồng nghĩa, mức độ nghiêm trọng, limit samples / boundary samples, câu hỏi gửi khách.

Nguồn: Defect catalogue / defect library thực hành công nghiệp (LeanSuite Defect Catalogue Template; Kinova Aesthetic Visual Inspection; FDA defect libraries; MIL-STD / ANSI defect classification).

Mức chắc: Cao.
2. Ai định nghĩa, thứ tự nào

→ Lý tưởng: chuyên gia định nghĩa trước. Khi không có chuyên gia: khám phá từ dữ liệu (H2) → người duyệt cụm → khách duyệt 5–10 ảnh mẫu + 3–5 câu đóng → tạo Class Card v0.

Quy trình tối thiểu vẫn truy vết được nếu mọi quyết định ghi người + phiên bản.

Mức chắc: Cao.
3. Tách 3 tầng

→ Nên tách. Mô hình dữ liệu: class_id (tên chuẩn) + severity / accept_reject (theo tiêu chuẩn khách) + annotator_id + decision (có phân xử).

“A gọi deposit, B gọi contamination, C chấp nhận được” → cùng vùng có thể có nhiều nhãn người, một lớp chuẩn, một quyết định chấp nhận cuối.

Mức chắc: Cao.
4. Chuẩn hoá ngữ nghĩa / từ đồng nghĩa

→ Controlled vocabulary + bảng đồng nghĩa do người duyệt + (tuỳ chọn) text embedding chỉ để gợi ý. Không tự động gộp.

Nguồn: Ontology / controlled vocabulary cho defect (Zero Defect Manufacturing ontology; LPBF defect ontology; SKOS thesaurus trong maintenance).

Mức chắc: Cao.
5. “Type, anchors, prompts” nên hiểu thế nào

→ Type = hình thức chỉ vị trí (box/point). Anchors = ảnh mẫu cho bước “lỗi gì” (DINOv2). Prompts = (1) tài liệu cho người + (2) đầu vào cho model đọc chữ (CLIP/VLM) nếu dùng.

Bảng model ↔ tiêu thụ gần đúng; ưu tiên DINOv2 + anchors cho “lỗi gì”, prompt chữ không bắt buộc cho bước đó.

Mức chắc: Cao.
6. VLM nhỏ đặt tên kém

→ Kỹ thuật cải thiện đã có bằng chứng: few-shot với ảnh mẫu trong ngữ cảnh, hỏi trắc nghiệm trên danh sách tên chuẩn (không hỏi tự do), crop vùng lỗi, constrained decoding / JSON. Fine-tune LoRA nhẹ trên mẫu đã duyệt cũng khả thi.

Model mở 2B–4B trên 6 GB vẫn yếu hơn GPT; dùng như gợi ý chữ phụ, không phải nguồn chân lý.

Nguồn: VLM few-shot / in-context learning cho inspection; prompt engineering zero/few-shot defect (2023–2026).

Mức chắc: Cao.
7. Gợi ý tên bằng anchors

→ 5–10 anchors / lớp là mức thực tế; đa dạng hình thái + lượt quay. Nhiều prototype khi lớp có dạng con rõ.

Nguồn: Few-shot industrial defect classification (5-shot phổ biến; một số báo 5–30 ảnh/lớp); kết quả nội bộ dự án (K=5 top-1 macro 0,53, top-3 0,82).

Mức chắc: Cao.
8. Khám phá lớp mới

→ Ngưỡng khoảng cách tới mọi prototype → cờ possible_new_class → gom cụm phần còn lại → người duyệt quyết định tạo lớp mới / biến thể / chấp nhận được.

Nguồn: Novel Class Discovery / AnomalyNCD / ProtoAnomalyNCD (2024–2025) cho industrial multi-class anomaly.

Mức chắc: Cao.
9. Dataset công khai

→ Hợp lệ: dùng tên lớp + mô tả chữ làm ontology gợi ý; dùng để chứng minh phương pháp anchors/kNN. Không dùng ảnh, embedding, model huấn luyện trên nó vào sản phẩm khách.

Mức chắc: Cao.
10. Annotation đi kèm tên

→ Pipeline hợp lý: detector bất thường / Qwen (vị trí, ưu tiên box) → SAM 3 (mask từ box) → gợi ý tên trên vùng mask hoặc crop box (DINOv2 + anchors) → người duyệt.

Gợi ý trên mask sạch hơn khi mask tốt; trên box thực tế hơn khi chỉ có box.

Mức chắc: Cao.
11. Đánh giá đặt tên khi chưa có gold chuyên gia

→ Đo: top-k đồng thuận với người duyệt, độ ổn định tên theo thời gian, tỉ lệ chuyển lớp sau xem lại, độ thuần cụm. Cỡ mẫu tối thiểu vài chục vùng / lớp đã duyệt.

Mức chắc: Trung bình.
12. Thứ tự triển khai với nguồn lực hiện tại

→ (1) Khoá quy trình kiểm nhãn Good/Anomaly + hỏi khách 4–6 câu đóng.

(2) Detector không chữ + OOF để xếp hàng ảnh nghi.

(3) Khám phá cụm trên vùng nghi (DINOv2) → người duyệt cụm → Class Card v0 + 5–10 anchors.

(4) Gợi ý tên bằng anchors + người xác nhận.

(5) SAM 3 mask từ box.

(6) Chỉ khi có Class Card ổn định mới nghĩ Stage 2 pre-label.

Câu hỏi bắt buộc hỏi khách/trưởng dự án: tiêu chuẩn chấp nhận sước nhẹ / bẩn / ố; nhãn anomaly theo khung hay theo đoạn; ai có quyền duyệt Class Card.

Mức chắc: Cao.

3. Đề xuất thiết kế cuối
A. Mẫu Class Card (tối thiểu + khuyến nghị)
textclass_id: DEP-001
canonical_name: deposit
synonyms: ["contamination", "dirt", "plastic residue", "bám nhựa"]
definition: "Vật lạ hoặc lớp bám trên bề mặt sợi cáp, khác rõ với độ sáng/cấu trúc sợi xung quanh."
positive_anchors: [5–10 ảnh + mask/box, đa dạng lượt/hình thái]
negative_examples: [2–5 ảnh dễ nhầm: bóng, ố nhẹ, bẩn chấp nhận được]
acceptance_criteria: "Chấp nhận nếu diện tích < X hoặc chỉ là ố màu không làm thay đổi kết cấu sợi; từ chối nếu..."
severity_levels: optional (0–3) hoặc Critical/Major/Minor
defined_by: person_id + role
approved_by: person_id
version: 1.2
created_at / updated_at
source: "cluster review 2026-10 + customer answers Q1–Q4"
B. Luồng từ Stage 0 → đề xuất tên + annotation

Cold-start dữ liệu khách
Chỉ có good/anomaly (có lẫn).
Detector không chữ (DINOv2/PatchCore) + OOF → xếp hàng ảnh nghi.
Kiểm nhãn Good/Anomaly (rubric + câu hỏi khách) → làm sạch bộ nhớ good.

Khám phá lớp (khi chưa có tên)
Lấy vùng nghi (box từ Qwen hoặc heatmap).
Embedding DINOv2 → gom cụm.
VLM nhỏ (tuỳ chọn) chỉ đề xuất mô tả chữ cho cụm (không tự đặt tên cuối).
Người duyệt cụm → quyết định “đây là một lớp” / “gộp” / “chấp nhận được” / “lớp mới”.

Tạo Class Card v0
Người chọn 5–10 anchors từ cụm đã duyệt.
Điền định nghĩa ngắn + từ đồng nghĩa + tiêu chí chấp nhận (có thể nhờ khách trả lời câu đóng).
definition_version = 1.

Gợi ý tên cho vùng mới
DINOv2 + anchors (kNN / multi-prototype) → top-3 tên chuẩn + trạng thái (suggest / uncertain_known / possible_new_class).
Không hiện cosine; hiện 3 anchors gần nhất.
Người quyết định; mọi quyết định lưu kèm phiên bản Class Card.

Annotation
Ưu tiên box từ VLM/detector → SAM 3 mask.
Gợi ý tên trên vùng (mask nếu có, không thì crop box).
Người sửa mask + xác nhận/sửa tên trong CVAT.

Lớp mới / biến thể
possible_new_class → hàng đợi riêng → người duyệt → cập nhật Class Card hoặc tạo card mới.


C. Bảng model ↔ bước (đã chỉnh)















































BướcModel chínhPrompt chữAnchors ảnhĐầu raCó bất thường?DINOv2 / PatchCoreKhôngẢnh good tham chiếuĐiểm + heatmapỞ đâu?Qwen-VL (box ưu tiên)CóKhôngBox / pointVẽ maskSAM 3KhôngKhôngMask → OBBLỗi gì?DINOv2 + anchorsKhôngCóTop-3 tên chuẩnGợi ý chữ phụCLIP-family / VLM nhỏCóCó thểMô tả / đồng nghĩa (chỉ tham khảo)
D. Thứ tự làm với nguồn lực hiện tại

Khoá quy trình kiểm nhãn Good/Anomaly + gửi câu hỏi đóng cho khách.
Chạy detector không chữ, làm sạch bộ nhớ good.
Khám phá cụm trên vùng nghi → duyệt cụm → Class Card v0 + anchors.
Bật gợi ý tên bằng anchors (FID-015 đã thiết kế).
Ghép Qwen (box) → SAM 3 → gợi ý tên → người duyệt.
Chỉ khi Class Card ổn định và có đủ anchors mới mở Stage 2 pre-label.

Câu hỏi bắt buộc hỏi trước khi làm tiếp:

Tiêu chuẩn chấp nhận cho sước nhẹ / bẩn / ố màu?
Nhãn anomaly gắn theo cả khung hay theo đoạn cáp có vết?
Ai có quyền duyệt/cập nhật Class Card?
Khách có thể cung cấp 5–10 ảnh mẫu “đúng là lỗi này” và “gần giống nhưng chấp nhận được” không?


Kết luận thiết kế:

Không dựa vào VLM nhỏ tự đặt tên. Xây Class Card làm tầng chuẩn hoá duy nhất. Với khách không có chuyên gia: khám phá từ dữ liệu → người duyệt cụm → Class Card tối thiểu → anchors → gợi ý bằng ảnh. Tách rõ tên lớp và mức chấp nhận. Đây là thiết kế vừa trung thực với số đo hiện có, vừa đủ truy vết cho môi trường công nghiệp.