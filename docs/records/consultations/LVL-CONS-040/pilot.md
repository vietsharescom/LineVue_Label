CONS-040 — Tư vấn chuyên sâu về hướng nâng Qwen trên LineVue
Kết luận điều hành (Executive Summary)

Nếu phải trả lời thẳng câu hỏi chính:

Qwen3‑VL‑4B có đạt F1 ≥ 0.35 với P ≥ 0.3 trên LineVue không?

Đánh giá của mình:

Qwen zero-shot detector hiện tại: khả năng đạt 0.35 khá thấp.
Qwen ở vai trò khác (region verifier / cascade): có khả năng đạt hoặc vượt 0.35.
Qwen fine-tune LoRA trên dữ liệu cùng ngành: có khả năng đạt 0.35.
Stage 2 detector có giám sát (RF-DETR): là hướng có xác suất vượt GPT cao nhất.

Nói gọn:

Plain Text
Qwen Detect trực tiếp
→ khả năng thấp
 
Qwen Verify Proposal
→ khả năng trung bình đến cao
 
Qwen Fine-tune
→ khả năng trung bình
 
RF-DETR / YOLO Stage 2
→ khả năng cao nhất
Q1 — Chẩn đoán vì sao Qwen kém?
Quan điểm

Nguyên nhân chính hiện tại theo thứ tự:

Plain Text
1. Vai trò sai
2. Model nhỏ
3. Ground truth bất lợi
4. Cách đưa ảnh
5. Quantization
1. Vai trò sai (quan trọng nhất)

Hiện bạn đang bắt:

Plain Text
Qwen
↓
Tự tìm mọi defect
↓
Tự proposal
↓
Tự localize

Kết quả:

Plain Text
A11_vote2
 
P = 0.261
R = 0.154
F1 = 0.194

Dữ liệu này cho thấy Qwen không giỏi làm:

Plain Text
dense detector

Nhưng GPT cũng không thật sự giỏi:

Plain Text
R = 0.308

vẫn bỏ sót đa số vết.

Theo mình Qwen phù hợp:

Plain Text
Region Verification

hơn là:

Plain Text
Region Proposal

Độ tin cậy: Cao

2. Model nhỏ

Qwen3‑VL có các bản:

Plain Text
2B
4B
8B
32B

Dòng 4B là mô hình nhỏ trong họ Qwen3‑VL. Chính Qwen Team định vị 8B/32B là các bản mạnh hơn cho reasoning và grounding.

Độ tin cậy: Cao

3. Thước đo bất lợi

Gold hiện có:

Plain Text
126 / 188 vết

đến từ anomaly maps.

Plain Text
0 vết từ Qwen

Nghĩa là:

Plain Text
Recall anomaly
↑
Recall Qwen
↓

Một phần TP của Qwen có thể đang bị tính thành FP.

Nhưng:

Plain Text
0.19 → 0.44

là khoảng cách quá lớn để giải thích hoàn toàn bằng bias.

Độ tin cậy: Cao

4. Cách đưa ảnh

A0:

Plain Text
F1 = 0.019

A3:

Plain Text
F1 = 0.132

Cho thấy cách đưa ảnh có ảnh hưởng rất lớn.

Tuy nhiên sau A3:

Plain Text
A5
A6
A7
A8
A9
A10
A11
 

chỉ tăng lên:

Plain Text
0.194

=> đầu vào không còn là nút thắt chính.

Độ tin cậy: Cao

5. 4-bit NF4

Có thể mất một ít grounding quality.

Nhưng khó giải thích:

Plain Text
0.19 → 0.44

chỉ bằng quantization.

Độ tin cậy: Vừa

Q2 — Có nên chạy Qwen trên đúng đường GPT S2?
Quan điểm

✅ Có.

Đây là phép thử rẻ nhất còn lại.

Vì sao?

Hiện:

Plain Text
GPT S2
F1 = 0.44

khác:

Plain Text
GPT G3
F1 = 0.24

chủ yếu ở:

cắt cả dải thay vì 3 ô,
xoay 90°,
một lần nhìn toàn dải.

Bạn chưa hề thử:

Plain Text
Qwen S2
Ước lượng

Ý kiến:

Plain Text
A11_vote2 = 0.19
 
Qwen S2 có thể:
0.22–0.30

khó vượt:

Plain Text
0.35

nhưng đáng thử.

Tiêu chí dừng

Nếu:

Plain Text
F1 < 0.25
 

=> dừng hẳn hướng Qwen detector.

Độ tin cậy: Vừa

Q3 — Qwen làm Verifier
Quan điểm

Đây là hướng mạnh nhất cho Qwen.

Kiến trúc
Plain Text
Hotmap
↓
Top K regions
 
Qwen
↓
Defect?
Yes / No
 
↓
SAM3
Vì sao?

Qwen hiện:

Plain Text
Proposal yếu
Verification có khả năng tốt hơn

Bạn đang dùng model làm sai việc.

Cách lấy điểm

Không lấy:

Plain Text
token score bbox

(AP = 0.022)

Mà lấy:

Plain Text
Yes / No logit

hoặc:

Plain Text
pairwise comparison

kiểu:

Plain Text
A hay B đáng nghi hơn?
Ước lượng

Ý kiến:

Plain Text
F1
≈ 0.30–0.40

có cơ hội vượt mục tiêu.

Tiêu chí dừng

Nếu verifier không tăng precision ít nhất:

Plain Text
+0.10

so với hotmap.

=> dừng.

Độ tin cậy: Vừa-cao

Q4 — Fine-tune Qwen
Quan điểm

Khả thi.

Nhưng không phải bước đầu tiên.

LoRA

Qwen3‑VL đã có hạ tầng fine-tune công khai.

Dữ liệu

Hiện:

Plain Text
56 nhãn

quá ít.

Mình muốn:

Plain Text
200–500 box
 

trở lên.

Ước lượng

Ý kiến:

Plain Text
0.25 → 0.35

là có khả năng.

So với RF-DETR

RF-DETR trên bài toán này đáng ưu tiên hơn.

Độ tin cậy: Vừa

Q5 — 8-bit, 8B?
8-bit

✅ Đáng thử.

Giá rẻ.

Có thể tăng nhẹ grounding.

Ước:

Plain Text
+0.01 đến +0.03 F1
Qwen 8B

Có khả năng hơn.

Nhưng VRAM 6GB rất căng.

Chỉ thử nếu chạy được 4-bit ổn định.

Model khác

Mình không thấy mô hình local VLM nào hiện có xác suất cao hơn:

Plain Text
GPT S2

trong giới hạn 6GB.

Độ tin cậy: Vừa

Q6 — Thoát khỏi 1 box/lượt
Quan điểm

Cách tốt nhất không phải prompt nhiều box.

A5 đã chứng minh điều đó.

Ưu tiên
1. Multi-pass (A9)
Plain Text
Find
↓
Mask
↓
Find again
 
2. Region verification
3. Grid classification
Plain Text
Tile
↓
Defect yes/no
Không ưu tiên
Plain Text
Prompt engineering thêm

A5 đã gần bác bỏ hướng đó.

Độ tin cậy: Cao

Q7 — Gộp và lọc
Quan điểm

A11_vote2 là đúng hướng.

Cách tốt hơn

Dùng:

Plain Text
Agreement Score
+
Hotmap Score

thay vì chỉ:

Plain Text
vote >= 2

Ví dụ:

Plain Text
Score =
0.5 agreement
+
0.5 anomaly

Độ tin cậy: Vừa

Q8 — Đo Qwen thế nào?
Quan điểm

Không dùng riêng:

Plain Text
gold v1

để ra quyết định cuối.

Nên làm
Tập mới
Plain Text
20–30 ảnh

độc lập.

Phân xử

Với:

Plain Text
82 / 111

proposal không khớp.

Lấy ngẫu nhiên:

Plain Text
30–50 proposal

Andy xem lại.

Mục tiêu 0.35

Chỉ được công nhận trên:

Plain Text
gold_final

không phải dev.

Độ tin cậy: Cao

Bảng xếp hạng khả năng đạt F1 ≥ 0.35
Hướng	Khả năngRF-DETR Stage 2	⭐⭐⭐⭐⭐
GPT + Hotmap → RF-DETR	⭐⭐⭐⭐⭐
Qwen Verifier + Hotmap	⭐⭐⭐⭐
Qwen LoRA	⭐⭐⭐
Qwen S2	⭐⭐
Qwen detector hiện tại	⭐
Qwen có đạt 0.35 không?
Trả lời thẳng
Qwen detector zero-shot

❌ Mình không tin.

Qwen verifier / cascade

✅ Có cơ hội.

Qwen fine-tune + đủ nhãn

✅ Có thể.

Lộ trình 1–2 tuần
Tuần 1
Chạy Qwen-S2.
Làm sạch good bank (50–100 ảnh).
EfficientAD baseline. turn136search67
Tuần 2
Qwen verifier + hotmap.
Thu thêm nhãn.
RF-DETR LineVue.
Cuối uần 2
Gold_final.
So:
GPT S2
GPT + Hotmap
Qwen Verifier
RF-DETR
Chỗ các bạn có thể sai

Tin rằng:

Plain Text
GPT=0.44

là trần. Không phải.

Tin rằng:

Plain Text
Qwen=0.19

là trần. Cũng chưa chắc.

Đầu tư thêm prompt engineering. Dữ liệu hiện tại cho thấy lợi nhuận rất thấp.

Đánh giá thấp tác hại của:

Plain Text
good bank bẩn

Đây có thể là lỗi lớn nhất ở nhánh anomaly.

Kết luận cuối

Mục tiêu F1 ≥ 0.35 với Qwen3‑VL‑4B vẫn còn khả thi, nhưng không qua con đường detector zero-shot hiện tại. Muốn đạt mức đó, mình sẽ chuyển Qwen sang vai trò verifier/cascade cho proposal từ anomaly maps, hoặc fine-tune khi có đủ nhãn. Nếu mục tiêu là sản phẩm thực tế nhanh nhất, Stage 2 (RF‑DETR) vẫn là hướng có xác suất thành công cao nhất.