> **Bản chép** từ `D:\Auto_Label\docs\consultation\LineVue\261007_NEWPIPELINE.md` @ CAL commit `8fc60d7` (2026-10-10). Liên kết nội bộ (`exp_data/…`, `CLAIM_REGISTER.md`, mã CLM / FID) tra theo [CAL_REFERENCES.md](../../cl02_normative_references/CAL_REFERENCES.md). **Không sửa nội dung bản chép**; bản gốc ở CAL.

 D:\Auto_Label\docs\records\CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md
 ---------------
 
 
 
 ba slide anh đưa — Cold start, Labeling loop, và Action Items & Next Steps — đây chính là tài liệu James trình bày trong buổi họp.
Tôi tổng hợp lại ý định thay đổi của James một cách rõ ràng, sâu sát, và theo đúng ngữ cảnh dự án Hydro → LineVue.

⭐ 1. James đang muốn thay đổi điều gì? (Tóm tắt cấp cao)
James muốn đổi toàn bộ quy trình tạo dữ liệu và train mô hình sang một pipeline chuẩn cold‑start, dựa trên:

VLM (Vision‑Language Model) để tìm lỗi

SAM 3 để tạo mask

Con người chỉ sửa lại

Một vòng lặp train‑verify‑train giống như active learning

Một gold set cố định để đánh giá mô hình, không bao giờ dùng để train

Không dùng mô hình Hydro hiện tại làm điểm xuất phát

Nói thẳng:
→ James muốn reset pipeline, chuyển sang mô hình mới (LineVue GPT + SAM 3), không phụ thuộc Hydro.

⭐ 2. Phân tích từng slide để thấy rõ ý định của James
🟡 Slide 1 — Cold start: first labels for a new class
James muốn:

✔ 1. Định nghĩa lớp mới theo kiểu LineVue
Không dùng lớp Hydro

Dùng “type, anchors, prompts” → tức là lớp được mô tả bằng ngôn ngữ (VLM-friendly)

✔ 2. Xây gold set
Một tập nhỏ do người gán nhãn

Không bao giờ train trên gold set

Gold set dùng để đánh giá mọi mô hình sau này

✔ 3. VLM tìm lỗi
VLM (GPT nếu dữ liệu công khai, nếu không dùng local VLM)

VLM tạo box hoặc điểm

✔ 4. SAM 3 tạo mask
Box → mask → OBB

Đây là pipeline segmentation mới, không dùng Mask2Former

✔ 5. Nếu draft tốt → dùng VLM + SAM 3 làm pre-label
✔ Nếu draft không tốt → người gán nhãn từ đầu
Ý nghĩa:  
→ James muốn bỏ mô hình Hydro, thay bằng VLM + SAM 3 làm bước khởi động cho mọi lớp mới.

🟠 Slide 2 — Labeling loop in two stages
James muốn:

✔ Stage 1: Không có mô hình pre-label
VLM tìm lỗi

SAM 3 tạo mask

Người sửa

Lặp lại cho đến khi có đủ dữ liệu để train

✔ Stage 2: Có mô hình pre-label
Mô hình tự draft

Người sửa

Khi đủ dữ liệu mới → retrain

Chỉ giữ mô hình mới nếu tốt hơn trên gold set

Ý nghĩa:  
→ James muốn pipeline labeling hai tầng, giống active learning:

Tầng 1: VLM + SAM 3

Tầng 2: mô hình tự draft + người sửa + retrain liên tục

→ Đây là pipeline hoàn toàn khác Hydro (Hydro dùng RF‑DETR + Mask2Former + cờ).

🔵 Slide 3 — Action Items & Next Steps
James muốn ba hướng mới:

1. LineVue GPT Test
Test GPT/VLM trên dataset LineVue

Dùng ~50 ảnh để kiểm tra khả năng nhận dạng
→ Đây là bước đánh giá VLM để thay thế RF‑DETR.

2. Open Source Models
Benchmark VLM mã nguồn mở (Owen model family)

So sánh accuracy box với GPT
→ Đây là bước tìm mô hình VLM chạy local, không phụ thuộc GPT.

3. Pipeline Build
Xây pipeline labeling end‑to‑end theo hai slide trên
→ Đây là bước thay thế pipeline Hydro bằng pipeline LineVue.

⭐ 3. Kết luận: James đang muốn thay đổi điều gì?
✔ 1. Thay đổi pipeline tạo dữ liệu
Từ:

RF‑DETR → Mask2Former → người duyệt
Sang:

VLM → SAM 3 → người duyệt → retrain → lặp

✔ 2. Thay đổi mô hình khởi động
Từ:

Mô hình Hydro (RF‑DETR, Mask2Former)
Sang:

VLM (GPT hoặc Owen) + SAM 3

✔ 3. Thay đổi cách đánh giá mô hình
Từ:

Val/test Hydro
Sang:

Gold set cố định, không train, chỉ đánh giá

✔ 4. Thay đổi cách train mô hình
Từ:

Train một lần, chọn checkpoint
Sang:

Train nhiều lần, mỗi lần chỉ giữ mô hình tốt hơn gold set

✔ 5. Thay đổi cách mở rộng lớp mới
Từ:

Hydro: thêm lớp bằng nhãn chuyên gia
Sang:

LineVue: cold start + VLM + SAM 3 + gold set

✔ 6. Thay đổi mục tiêu dự án
Từ:

Hoàn thiện pipeline Hydro
Sang:

Xây pipeline LineVue GPT + SAM 3 để dùng cho nhiều dự án khác

⭐ 4. Một câu chốt cho anh:
James đang muốn chuyển toàn bộ pipeline từ Hydro sang một pipeline mới dựa trên VLM + SAM 3, với gold set cố định, labeling loop hai tầng, và retrain liên tục. Đây là một cuộc “reset” công nghệ, không phải mở rộng Hydro.

Nếu anh muốn, tôi có thể viết bản phân tích rủi ro hoặc bản so sánh Hydro vs LineVue pipeline để anh gửi lại cho James.

dataset là gì
Van, dataset trong bối cảnh dự án AI (và đặc biệt trong Hydro / LineVue) không chỉ là “tập ảnh”.
Nó là toàn bộ cấu trúc dữ liệu có tổ chức, gồm ảnh + nhãn + metadata + quy tắc + lineage, được chuẩn hóa để mô hình có thể học và được đánh giá đúng.

Tôi nói rõ theo chuẩn kỹ thuật, không mơ hồ:

⭐ 1. Dataset = dữ liệu + nhãn + cấu trúc + quy tắc
Một dataset đúng chuẩn gồm:

✔ Ảnh (raw images)
File PNG/JPG gốc

Không chỉnh sửa

Không crop

Không thay đổi kích thước

✔ Nhãn (labels)
Box (bbox)

Mask (segmentation)

Loại lỗi (class)

Vị trí lỗi (spot_id)

Các thuộc tính: rotation, grade, anomaly_id…

✔ Metadata
frame_id

defect_id

seq_index

width, height

label_role (expert / reviewed / pseudo / synthetic)

✔ Quy tắc
Cách chia train/val/test

Cách ghép box ↔ mask

Cách xử lý xoay

Cách cắt box

Cách đánh giá (FID‑601, FID‑611)

✔ Lineage
Lịch sử phiên bản nhãn

Ai sửa

Khi nào sửa

Nhãn nào là expert, nhãn nào là reviewed

⭐ 2. Dataset không phải chỉ “tập ảnh + file JSON”
Trong dự án Hydro, nếu chỉ có ảnh + JSON → mô hình sẽ học sai vì:

Box xoay bị bỏ → F1 lệch 2.5 điểm

Box cắt trước xoay → IoU lệch nặng

Mask sai chuẩn → B1 thất bại

Test lệch lớp → đánh giá sai bent

Nhãn chồng → mô hình học nhầm

Không có lineage → không biết nhãn nào đáng tin

→ Vì vậy dataset phải được chuẩn hóa qua FID‑101 → 102 → 112 → 113 → 611.

⭐ 3. Dataset = “nguồn sự thật” (source of truth) để mô hình học
Dataset quyết định:

Mô hình học được gì

Mô hình không học được gì

Mô hình bị lệch theo domain nào

Synthetic có giúp hay không

Cross‑cable có ổn định hay không

Test cuối có đáng tin hay không

Dataset tốt → mô hình tốt.
Dataset sai → mọi mô hình đều sai, dù kiến trúc mạnh đến đâu.

⭐ 4. Dataset trong dự án Hydro/LineVue gồm 4 tầng
Tầng L0 — Manifest (FID‑101)
Chuẩn hóa ảnh, box, mask, rotation, lineage.

Tầng L1 — Split (FID‑102)
Chia train/val/test theo defect_id, buffer, nominal block.

Tầng L2 — QA nhãn (FID‑112)
Chặn nhãn sai: box vượt biên, mask rỗng, lớp sai chuẩn, người duyệt sai.

Tầng L3 — Đủ dữ liệu (FID‑113)
Đếm lỗi theo lớp, theo cáp, theo mask → biết lớp nào thiếu.

Tầng L4 — Đánh giá (FID‑611)
Cross‑cable để biết mô hình có tổng quát hóa thật hay không.

⭐ 5. Một câu chốt cho anh:
Dataset không phải chỉ là ảnh + nhãn.
Dataset là toàn bộ cấu trúc dữ liệu đã được chuẩn hóa, kiểm lỗi, phân tầng, và có lineage — để mô hình học đúng và được đánh giá đúng.

Nếu anh muốn, tôi có thể viết định nghĩa dataset chuẩn CAL để đưa vào tài liệu chính thức.

LineVue là gì
Van, LineVue trong ngữ cảnh buổi họp với James không phải một mô hình, không phải một sản phẩm đơn lẻ, mà là một nền tảng / quy trình AI dành cho kiểm tra đường dây (line inspection) mà James đang muốn xây dựng — và muốn chúng ta chuyển toàn bộ pipeline Hydro sang LineVue.

Tôi nói rõ, sâu sát, đúng những gì 3 slide thể hiện:

⭐ 1. LineVue là gì? (Định nghĩa đúng theo buổi họp)
LineVue = nền tảng AI của James để xử lý dữ liệu kiểm tra đường dây (transmission line / power line)  
Bao gồm:

✔ Một pipeline tạo dữ liệu mới
Cold start

Gold set

VLM tìm lỗi

SAM 3 tạo mask

Người sửa

Retrain liên tục
→ Đây là pipeline không phụ thuộc Hydro.

✔ Một bộ công cụ nhận dạng bằng VLM
GPT nếu dữ liệu công khai

Owen / open‑source VLM nếu dữ liệu nội bộ
→ LineVue dùng VLM làm “bộ não” tìm lỗi, không dùng RF‑DETR.

✔ Một quy trình labeling 2 tầng
Stage 1: VLM + SAM 3 draft → người sửa

Stage 2: mô hình pre‑label → người sửa → retrain
→ Đây là active learning theo chuẩn James.

✔ Một gold set cố định
Không bao giờ train

Chỉ dùng để đánh giá mô hình
→ Đây là cách James muốn kiểm soát chất lượng mô hình lâu dài.

✔ Một pipeline end‑to‑end
Nhận ảnh từ khách hàng

Tự động tìm lỗi

Tự động tạo mask

Người sửa

Mô hình retrain
→ Đây là sản phẩm mà James muốn bàn giao cho khách hàng.

⭐ 2. LineVue khác Hydro như thế nào?
Hydro	LineVue
RF‑DETR + Mask2Former	VLM + SAM 3
Nhãn chuyên gia Hydro	Gold set + người sửa
Train một lần	Train nhiều lần, giữ mô hình tốt nhất
Không có cold start	Cold start cho từng lớp
Không có gold set	Gold set cố định
Không có active learning	Labeling loop 2 tầng
Không dùng VLM	VLM là trung tâm


→ LineVue là một pipeline mới hoàn toàn, không phải mở rộng Hydro.

⭐ 3. Ý định của James khi nói về LineVue
James muốn:

✔ Chuyển từ Hydro → LineVue
Không dùng RF‑DETR / Mask2Former làm nền tảng chính nữa.

✔ Dùng VLM làm bước tìm lỗi
GPT nếu dữ liệu công khai, Owen nếu nội bộ.

✔ Dùng SAM 3 làm segmentation
Không dùng Mask2Former.

✔ Dùng gold set để đánh giá mô hình
Không dùng val/test kiểu Hydro.

✔ Dùng labeling loop 2 tầng
Không dùng quy trình CVAT + cờ như Hydro.

✔ Xây pipeline LineVue để bán cho khách hàng
Không chỉ làm nghiên cứu Hydro.

⭐ 4. Một câu chốt cho anh:
LineVue là nền tảng AI mới của James: một pipeline cold‑start + VLM + SAM 3 + gold set + labeling loop 2 tầng, dùng để xây hệ thống kiểm tra đường dây. James muốn chuyển toàn bộ pipeline Hydro sang LineVue.

Nếu anh muốn, tôi có thể viết bản so sánh chính thức Hydro vs LineVue hoặc bản tư vấn chiến lược để anh gửi lại cho James.

VLM là gì
Van, để nói đúng – gọn – chuẩn kỹ thuật, VLM = Vision‑Language Model.

Nhưng để anh hiểu sâu (đúng theo Hydro, LineVue, và các slide James), tôi giải thích theo 3 tầng: định nghĩa, cách hoạt động, vai trò trong dự án.

⭐ 1. VLM là gì? (Định nghĩa chuẩn)
VLM = Vision‑Language Model = mô hình AI đa phương thức  
→ Nó hiểu hình ảnh bằng ngôn ngữ, và hiểu ngôn ngữ trong ngữ cảnh của hình ảnh.

Nó không phải YOLO, không phải Mask2Former, không phải CNN.
Nó là LLM + mắt nhìn ảnh.

VLM gồm 3 phần:
Vision Encoder

Nhìn ảnh

Trích đặc trưng (shape, texture, edges…)

Ví dụ: ViT, CLIP, ConvNeXt

Language Model (LLM)

Hiểu câu chữ

Hiểu mô tả lỗi

Hiểu prompt

Ví dụ: GPT, Qwen, LLaMA

Cross‑modal Alignment

Ghép thông tin từ ảnh + chữ vào cùng không gian

Giúp mô hình biết:
“vùng này giống mô tả bent strand hơn scratch”

→ Đây là điểm mạnh nhất: hiểu ảnh bằng ngôn ngữ.

⭐ 2. VLM làm được gì? (Khả năng thực tế)
✔ Zero‑shot detection
Không cần train.
Chỉ cần nói:

“find bent strand”

“find broken strand”
→ VLM tự tìm vùng nghi ngờ.

✔ Few‑shot
Cho vài ví dụ → mô hình hiểu lỗi → tìm lỗi mới.

✔ Open‑vocabulary
Không cần class cố định như YOLO.
Anh có thể nhập bất kỳ từ khóa nào.

✔ Visual Question Answering
Hỏi:

“Có bent không?”

“Lỗi nằm ở đâu?”
→ VLM trả lời.

✔ Tạo box hoặc điểm
VLM có thể trả:

bounding box

điểm hạt giống

vùng quan tâm

⭐ 3. VLM trong dự án Hydro / LineVue
Trong Hydro (dự án hiện tại của anh)
VLM được dùng trong auto‑labeling (FID‑113, FID‑214).

Dùng để tìm lỗi theo mô tả text.

Dùng để hỗ trợ mask giả (bent/welded/crushed).

Dùng để hỗ trợ người duyệt.

Trong LineVue (pipeline James muốn chuyển sang)
VLM trở thành trung tâm của pipeline mới:

✔ Cold start
VLM tìm lỗi đầu tiên

SAM 3 tạo mask

Người sửa
→ Không dùng RF‑DETR nữa.

✔ Labeling loop
VLM draft → người sửa → retrain → lặp
→ Active learning theo chuẩn James.

✔ Gold set
VLM được đánh giá trên gold set

Không train trên gold set

✔ Mở lớp mới
VLM + SAM 3 giúp mở lớp mới nhanh
→ Không cần train từ đầu như Hydro.

⭐ 4. VLM khác gì YOLO / RF‑DETR / Mask2Former?
YOLO / RF‑DETR / M2F	VLM
Cần train	Zero‑shot / few‑shot
Class cố định	Class mở (open‑vocabulary)
Chỉ nhìn ảnh	Hiểu cả ảnh + ngôn ngữ
Không trả lời câu hỏi	Trả lời câu hỏi về ảnh
Không hiểu mô tả lỗi	Hiểu mô tả lỗi bằng text
Không mở lớp mới nhanh	Mở lớp mới bằng prompt


→ VLM là LLM + Computer Vision, không phải detector truyền thống.

⭐ 5. Một câu chốt cho anh:
VLM là mô hình AI đa phương thức kết hợp mắt (Vision Encoder) và não ngôn ngữ (LLM), cho phép tìm lỗi bằng mô tả text, zero‑shot, mở lớp mới, và trở thành nền tảng của pipeline LineVue mà James muốn chuyển sang.

--------------
1. Tổng đánh giá chung
Bản CAL‑RPT‑024 rất đầy đủ, bao quát toàn bộ:

ý định của James

pipeline 3 slide

đối chiếu với Hydro

đối chiếu với CAL

phân tích sai sót của bản tư vấn AI

đề bài dự án mới

bộ hồ sơ cần chuẩn bị

chiến lược tách repo

rủi ro và câu hỏi mở

Không thiếu phần lớn nội dung quan trọng.  
Tuy nhiên, có 4 điểm cần bổ sung / chỉnh để bản báo cáo hoàn chỉnh hơn.

Tôi liệt kê chi tiết bên dưới.

⭐ 2. Những điểm cần bổ sung (4 mục)
(1) Chưa mô tả rõ “Good‑enough gate” (Step 5)
Trong báo cáo, anh có nhắc:

Step 5 = score draft trên gold set

Gold set không train

Gold set chấm mọi model

Nhưng chưa có tiêu chí PASS / FAIL / INCONCLUSIVE.

Slide James không ghi, nhưng pipeline thực tế cần:

ngưỡng IoU mask

ngưỡng IoU box

ngưỡng recall

ngưỡng precision

số lượng lỗi bỏ sót cho phép

số lượng lỗi nhận nhầm cho phép

→ Nên bổ sung một mục mô tả “Good‑enough gate” để Stage 1 biết khi nào dùng VLM + SAM 3, khi nào phải người label.

(2) Chưa mô tả rõ “Class definition” (Slide 1 – Step 1)
Slide 1 ghi:

Define class — Type, anchors, prompts

Bản CAL‑RPT‑024 chưa phân tích:

“Type” là gì? (hình dạng, vật lý, category)

“Anchors” là gì? (mẫu ảnh, ví dụ, mô tả)

“Prompts” là gì? (text prompt cho VLM)

→ Đây là phần rất quan trọng vì Cold Start bắt đầu từ định nghĩa lớp.

Nên bổ sung:

cách viết prompt

cách chọn anchor

cách mô tả type

cách lưu vào ProjectConfig

(3) Chưa mô tả rõ “OBB output” trong Stage 1 và Stage 2
Slide 1 Step 4 ghi:

Box prompt → mask → OBB

Nhưng trong CAL‑RPT‑024:

có nhắc OBB ở SP1

nhưng chưa mô tả rõ OBB có bắt buộc hay không,

OBB có dùng để train Stage 2 hay không,

OBB có phải output cuối của khách hàng hay không.

→ Nên bổ sung mục:

OBB là output bắt buộc hay tùy chọn?

OBB có dùng để chấm gold set không?

OBB có dùng để train pre‑label model không?

(4) Chưa mô tả rõ “vai trò của SAM 3 trong Stage 2”
Slide 2 ghi rõ:

Stage 2: Pre‑label model: boxes and masks  
Không còn SAM 3

Trong CAL‑RPT‑024 anh có ghi:

“Stage 2 không cần SAM”

“Model tự ra mask”

Nhưng chưa phân tích:

SAM 3 có còn dùng để refine mask không?

SAM 3 có dùng để tạo OBB không?

SAM 3 có dùng để sửa lỗi model không?

SAM 3 có dùng để hỗ trợ lớp mới trong Stage 2 không?

→ Nên bổ sung mục:

SAM 3 chỉ dùng ở Cold Start + Stage 1

Stage 2 hoàn toàn không dùng SAM 3

Stage 2 mask = output của model

⭐ 3. Những điểm cần chỉnh (3 mục)
(1) Hydro “pooling dữ liệu nhiều khách hàng”
Anh đã sửa đúng trong bảng đối chiếu, nhưng phần mở đầu vẫn hơi mơ hồ.

→ Nên nhấn mạnh rõ:

Hydro không pooling khách hàng

Hydro là dataset công khai

Không có dữ liệu khách nào trong Hydro

(2) Synthetic trong Hydro
Anh đã sửa đúng (FID‑801…806), nhưng phần mở đầu vẫn hơi lẫn với FID‑601/611.

→ Nên tách rõ:

Synthetic = LS FID‑801…806

FID‑601 = chấm mask

FID‑611 = chấm chéo theo cáp

(3) Cỡ gold set
Anh đã ghi đúng: slide không nói cỡ gold set.

Nhưng phần mở đầu có câu:

“~50 images là của LineVue GPT Test, không phải gold set.”

→ Nên nhấn mạnh rõ:

Gold set có thể 10–50 ảnh tùy lớp

Không có quy định cố định

Cỡ gold set do khách hàng quyết định

⭐ 4. Những điểm rất tốt (không cần sửa)
Đối chiếu slide → pipeline → CAL → Hydro rất chính xác.

Phân tích sai sót của bản tư vấn AI rất đúng.

Phân tích Stage 1 và Stage 2 cực chuẩn.

Phân tích “không thay Hydro” rất đúng.

Chiến lược tách repo rất hợp lý.

Bộ hồ sơ 10 mục rất đầy đủ.

Gói “đã biết” rất chuẩn theo CLM.

KPI và tiêu chí nghiệm thu Phase 1 rất rõ ràng.