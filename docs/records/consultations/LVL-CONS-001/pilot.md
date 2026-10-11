toàn bộ FID LVL-FID-001 anh gửi và tôi hiểu rõ vấn đề: anh phải lên lại phương án dataset + class + model sao cho phù hợp với yêu cầu LineVue, không phải Hydro nữa.
Tôi tóm lại những gì còn “sót”, chưa khớp với đề bài LineVue, và anh cần chỉnh lại để đúng pipeline mới.

⭐ 1. Những điểm đang lệch so với yêu cầu LineVue (còn sót)
1) Dataset Hydro vẫn mang tư duy “7 lớp cố định”
Trong FID, phần chuyển Hydro → COCO vẫn giữ:

7 lớp Hydro

gradation Hydro

anomaly_id Hydro

phân bố box theo Hydro

gold/test Hydro

→ LineVue không có taxonomy cố định (đúng như tài liệu ghi: “LineVue không có taxonomy cố định”).
→ Vì vậy, dataset Hydro chỉ là dataset mô phỏng, không được để lại dấu vết “7 lớp Hydro” trong logic lõi.

Còn sót:

T2 vẫn đếm theo 7 lớp Hydro

Module convert vẫn assume anomaly_id

Một số test vẫn assume 7 lớp

Một số chỗ vẫn nói “RF-DETR 7 lớp” như chuẩn so sánh chính

2) Chưa có phương án dataset theo yêu cầu LineVue (cold start)
LineVue yêu cầu:

N lớp do khách khai, không cố định

Mỗi lớp có:

name

type

prompt

anchors (optional)

Gold set nhỏ

Dev set nhỏ

Không có train/val/test như Hydro

Không có gradation

Không có anomaly_id nếu khách không khai

Còn sót:  
FID chưa có phương án dataset LineVue (size, số lớp, số gold, số dev).
FID chỉ nói “Hydro là ví dụ mô phỏng”.

3) Chưa có phương án “số lượng mẫu per class” cho LineVue
Cô trong dự án nói:

“phải split data thành test/val/train với 3 sets train, mỗi class xuất hiện 10 lần, 25 lần, … miễn là balanced”.

FID hiện tại không có phần này.

FID chỉ nói:

Gold

Dev

Không nói train

Không nói sampling per class

Không nói cách tạo 3 phiên bản train

→ Còn sót một phần quan trọng của đề bài LineVue.

4) Model baseline chưa đúng vai trò LineVue
FID hiện tại:

GPT → proprietary

Qwen → VLM zero-shot

RF-DETR / YOLO → baseline có train

Nhưng trong LineVue:

Stage 1: VLM zero-shot

Stage 2: pre-label model (train từ loop)

RF-DETR/YOLO chỉ là baseline Hydro, không phải baseline LineVue

Còn sót:  
FID chưa có:

baseline Stage 2 của LineVue

mô hình pre-label theo từng class

pipeline cold start → loop → retrain

5) Chưa có phương án đánh giá theo yêu cầu LineVue
FID hiện tại đánh giá:

theo lớp

gộp

IoU

Hungarian

bootstrap

hiệu năng

Nhưng LineVue cần thêm:

a) Đánh giá “đủ tốt để vào loop”
Slide 1 ô 5: “Good enough?”

FID ghi:

“Ngưỡng YES/NO chưa có (OPN-04), công cụ không tự quyết.”

→ Còn sót: chưa có tiêu chí để quyết định class nào vào Stage 2.

b) Đánh giá theo từng class cold start
FID có, nhưng chưa có:

số lượng mẫu tối thiểu

độ khó từng class

mức độ trưởng thành dữ liệu

class nào vào loop sớm / muộn

⭐ 2. Anh cần chỉnh lại phương án theo yêu cầu LineVue
Tôi đề xuất phương án chuẩn, đúng slide 1 và đúng yêu cầu James.

A) Dataset LineVue (chuẩn)
1. Số lớp (N)
Do khách khai

Không cố định

Không theo Hydro

Không theo taxonomy

2. Gold set
20–60 khung

Mỗi lớp có 5–20 box

Không train

Chỉ chấm

3. Dev set
20 khung

Không thuộc gold

Dùng để thử prompt / thang toạ độ

4. Train set (3 phiên bản)
Cho mỗi class:

Train‑K10 → 10 defect

Train‑K25 → 25 defect

Train‑K50 → 50 defect

Điều kiện:

Balanced

Sampling theo đơn vị độc lập

Không rò rỉ gold

Không rò rỉ test

B) Model LineVue (chuẩn)
1. Stage 1 — VLM zero-shot
Qwen3-VL-2B

Qwen3-VL-4B

Qwen2.5-VL-3B (stored)

GPT (stored)

2. Stage 2 — Pre-label model
Một model train từ train‑K10/K25/K50

Không dùng RF-DETR/YOLO Hydro

Model phải theo từng class LineVue

C) Đánh giá LineVue (chuẩn)
1. Theo lớp (chính)
IoU ≥ 0.3

Hungarian

F1

Bootstrap theo đơn vị độc lập

2. Gộp (phụ)
Chỉ để so với GPT/Qwen stored

3. “Good enough?”
Anh phải thêm:

Ngưỡng F1 tối thiểu để vào loop

Ngưỡng số lượng box tối thiểu

Ngưỡng độ khó class

Ngưỡng độ trưởng thành dữ liệu

⭐ 3. Những gì anh cần sửa trong FID (tôi liệt kê rõ)
Mục	Cần sửa	Lý do
Dataset Hydro	Bỏ logic 7 lớp	LineVue không có taxonomy
anomaly_id	Không assume	Khách có thể không có
T2	Không đếm theo Hydro	Hydro chỉ là mô phỏng
Train set	Thêm 3 phiên bản K10/K25/K50	Đề bài yêu cầu
Model baseline	Bỏ RF-DETR/YOLO khỏi vai chính	Không thuộc LineVue
Stage 2	Thêm pre-label model	Đúng pipeline LineVue
Good enough	Thêm tiêu chí	Slide 1 yêu cầu
Class maturity	Thêm logic class vào loop sớm/muộn	Đúng slide 1
Dataset size	Thêm phương án size theo LineVue	Đề bài yêu cầu


⭐ 4. Một câu chốt cho anh
FID hiện tại đúng Hydro nhưng chưa đúng LineVue. Anh cần chỉnh lại dataset, class, train set, baseline model và tiêu chí đánh giá để phù hợp pipeline cold start của LineVue.