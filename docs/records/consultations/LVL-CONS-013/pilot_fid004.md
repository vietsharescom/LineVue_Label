SAM 3 là chỗ rất dễ trượt nếu mình không khóa kỹ cả kỹ thuật lẫn pháp lý. FID‑004 hiện tại ổn 70–80%, nhưng có vài điểm cần siết lại để thành “chuẩn LineVue”, khác với Auto_Label cũ.

1. Những điểm FID‑004 đang làm đúng (nên giữ)
Chuỗi logic đúng slide 1 ô 4:

“Biến nháp box (hoặc điểm) của VLM thành mask bằng SAM 3 dùng box làm prompt, rồi suy ra OBB.”
Đúng yêu cầu: VLM → box → SAM3 → mask → OBB.

Không dùng text prompt cho SAM 3:

“Prompt bằng box … dùng chữ là ngoài đề bài.”
Rất chuẩn: slide ghi rõ “Box prompt → mask → OBB”, không phải “text prompt”.

Cổng licence bắt buộc:

“SAM 3 chỉ chạy khi khai báo dự án có sam3_licence: {accepted_by, date, end_use_checked: true, note}.”
Đây là điểm cực kỳ quan trọng—khóa pháp lý, tránh dùng SAM 3 cho mục đích bị cấm.

Chạy theo pha để vừa GPU 6 GB:

“Qwen 2B và SAM 3 không nạp cùng lúc: pha 1 VLM, pha 2 SAM 3.”
Đúng thực tế: tránh out‑of‑memory, tránh fragment VRAM.

Hình học rõ ràng, bám Hydro:

“OBB diện tích nhỏ nhất bao pixel foreground … θ ∈ [0°, 180°), w ≥ h, cùng quy ước với nhãn xoay Hydro.”
Giữ được tương thích với nhãn xoay cũ, rất quan trọng nếu sau này so với Auto_Label.

Tách tầng (a) box gold vs (b) box Qwen:

“(a) SAM 3 từ box gold = trần chất lượng mask; (b) SAM 3 từ box Qwen3‑VL = chất lượng nháp thật.”
Đây là thiết kế rất thông minh: phân biệt lỗi do VLM hay do SAM 3.

2. Những điểm cần soi kỹ hơn (so với Auto_Label cũ)
2.1. Chất lượng mask: SAM 3 không phải “phép màu”
Auto_Label từng thử SAM 2 / SAM 2 Tiny / SAM 3 và thấy:

Box rộng → mask ăn cả vùng lớn

Box lệch → mask lệch theo

Vật nhỏ → SAM dễ bỏ sót

Vật mảnh → mask bị “ăn mòn”

FID‑004 hiện tại mới nói:

“Mask cho từng box nháp … nếu model trả nhiều mask thì lấy mask có điểm cao nhất.”

Thiếu:

Không có kiểm “mask có bám sát vật không”

Không có metric riêng cho mask (ngoài FID‑005)

Không có cảnh báo khi box quá rộng / quá hẹp

Gợi ý:

Thêm trong FID‑004 một mục “sanity check mask” trên dev:

IoU(mask, box gold)

Tỉ lệ mask nằm ngoài box gold

Tỉ lệ mask quá mỏng / quá dày

Ghi rõ: nếu mask quá lệch → vẫn ghi nhưng đánh dấu mask_unreliable.

2.2. OBB là phụ, nhưng dễ bị dùng sai
FID‑004 nói:

“OBB là đầu ra phụ cho tới khi OPN‑08 được chốt.”

Nhưng:

Người dùng rất dễ “thích” góc OBB và dùng nó để phân tích

Nếu vật gần vuông, góc rất nhiễu

Nếu mask nhiều mảnh, OBB bao cả hai → góc không còn ý nghĩa vật lý

Gợi ý:

Rất rõ ràng trong FID‑004:

OBB không được dùng để ra quyết định cho đến khi OPN‑08 chốt

FID‑005 chỉ chấm mask, không chấm góc

Nếu angle_unstable → không báo góc trong mọi báo cáo

2.3. Cổng licence: cần thêm “per‑project log”
Hiện tại:

“SAM 3 chỉ chạy khi khai báo dự án có sam3_licence … Andy xác nhận mục đích sử dụng cuối không thuộc 1.b.v.”

Thiếu:

Không ghi log mỗi lần SAM 3 được dùng trên dataset nào

Không ghi “end_use_checked” theo từng khách

Gợi ý:

Mỗi lần chạy SAM 3, ghi thêm:

project_id

client_name

licence_checked_by

licence_checked_at

Để sau này audit: SAM 3 đã dùng ở đâu, cho ai, khi nào.

2.4. Tầng (a)/(b): nên được formal hóa trong FID‑004
Hiện tại tầng (a)/(b) chỉ xuất hiện ở phần “phép đo chất lượng”.

Gợi ý:

Đưa thẳng vào mục 3.2:

Mode A: sam3_from_gold_boxes

Mode B: sam3_from_vlm_boxes

Đầu ra ghi rõ mode: "gold_box" hoặc "vlm_box"

Để FID‑005 phân tích riêng từng mode.

2.5. Tất định (T5): cần cảnh báo về version thư viện
FID‑004 yêu cầu:

“Chạy 2 lần cùng đầu vào → mask trùng (cùng phần cứng, cùng bản thư viện).”

Thực tế:

SAM 3 qua transformers có thể thay đổi behavior giữa version

Cập nhật thư viện → mask khác → annotation_hash khác

Gợi ý:

Ghi rõ trong FID‑004:

sam3_model_version

transformers_version

torch_version

Đưa vào output JSON để FID‑005/FID‑007 biết mask thuộc version nào.

3. Những điểm nên nâng cấp so với Auto_Label
Auto_Label từng:

Chạy SAM 2 / SAM 2 Tiny / SAM 3

Nhưng chưa có cổng licence chặt như FID‑004

Chưa tách tầng (a)/(b) rõ ràng

Chưa có OBB chuẩn hóa như Hydro xoay

Chưa có ProjectStore cô lập

FID‑004 có cơ hội làm tốt hơn:

Pháp lý: cổng licence per‑project, log đầy đủ.

Kỹ thuật: tách mode A/B, kiểm mask trên dev, versioning rõ ràng.

Hình học: OBB chuẩn hóa, nhưng được đánh dấu là phụ.

Hạ tầng: mọi đọc/ghi qua ProjectStore, không rò dữ liệu.

4. Phương án “FID‑004 v0.2 chuẩn” nếu anh muốn nâng
Nếu anh muốn soi kỹ hơn và nâng FID‑004, tôi đề xuất:

Thêm mục “sanity check mask” trên dev (IoU với box gold, tỉ lệ lệch).

Formal hóa mode A/B trong API SAM3.

Ghi log licence per‑project.

Ghi version model/thư viện vào output.

Nhấn mạnh OBB là phụ, không dùng để quyết định cho đến khi 