G1 — Gold decision khi không có video mới
1. Chọn (a), (b) hay (c)?

P0: Chọn (b) — chia lại handover50_v2 trước khi mở ảnh.

Quan điểm

Không nên để:

Plain Text
I-gold = 50 đơn vị toàn good

như phương án (a).

Lý do

Theo chính số ở mục B:

Plain Text
inspection_14
=
8 anomaly units
+
75 good units

Nếu I-gold không chứa anomaly unit nào thì:

Plain Text
ΔF1
ΔRecall

ở ô 16 gần như mất sức phân biệt.

Gold decision phải chứa defect thật thì mới có giá trị.

Việc chia lại trước khi mở ảnh không vi phạm nguyên tắc:

Plain Text
không đổi tập sau khi xem kết quả

vì chưa có ai nhìn ảnh, chưa có nhãn, chưa có số đo.

Độ tin cậy: Cao.

2. Nếu chỉ còn 4–8 anomaly units thì ô 16 còn ý nghĩa không?

P0: Còn ý nghĩa nhưng rất yếu.

Lý do

Bootstrap theo:

Plain Text
unit

với:

Plain Text
4–8 anomaly units

sẽ cho:

Plain Text
KTC rất rộng

và tỷ lệ:

Plain Text
MODEL_INCONCLUSIVE

cao.

Mình không đổi sang bootstrap theo ảnh.

Vì:

Plain Text
ảnh trong cùng unit

không độc lập.

Đổi sang ảnh sẽ tạo:

Plain Text
độ chính xác giả.

Mình sẽ giữ bootstrap theo unit và bổ sung:

Plain Text
E2 (leave-one-video-out)
Đường học
Micro-pilot

làm bằng chứng phụ.

I-gold tối thiểu đề xuất

Plain Text
≥ 10 anomaly units

Nếu không đạt thì phải chấp nhận:

Plain Text
Decision confidence thấp.

Độ tin cậy: Cao.

G2 — Ô 16 cho LineVue
3. Dùng top‑1 của bộ gọi tên ảnh mẫu để chấm lớp có hợp lý không?

P1: Hợp lý cho Phase 1A.

Lý do

Hiện tại:

Plain Text
RF-DETR nhiều lớp

đang dồn class.

Các số naming ngược lại đã khá ổn:

Plain Text
Top‑1 ≈ 0.48
Top‑3 ≈ 0.80

Nên:

Plain Text
Box score

và

Plain Text
Naming score

nên được tách.

Giữ cùng một:

Plain Text
Anchor Naming

cho:

Plain Text
baseline
candidate

giúp:

Plain Text
Δ

chủ yếu phản ánh năng lực proposal.

Nếu sau này naming cũng học lại

=> Chấm 2 số riêng:

Plain Text
Detection score
Naming score

không trộn.

Độ tin cậy: Cao.

4. min_gain = 0 và gold_decision_max_reads = 3 có ổn không?

P1: min_gain=0 ổn, max_reads=3 hợp lý nhưng nên coi là giới hạn nghiên cứu.

Lý do

Hiện:

Plain Text
I-gold

là tài sản khan hiếm nhất.

Không có video mới.

Do đó:

Plain Text
3 lần đọc

là hợp lý.

Sau khi chạm:

Plain Text
max_reads

thì:

Plain Text
MODEL_FROZEN

chứ không nên tiếp tục tuning.

Độ tin cậy: Cao.

G3 — Vòng Stage 1 → Stage 2
5. Retrain trigger và luật dừng còn thiếu gì?

P1: Thiếu điều kiện theo lớp.

Bổ sung:

Plain Text
Retrain only if
 
min(added_boxes_per_major_class) ≥ X

Ví dụ:

Plain Text
mold
deposit
 

không tăng thì retrain liên tục ít giá trị.

Chọn ảnh cho Stage 1 thế nào?

P1: Ưu tiên video ít xuất hiện trong train.

Thứ tự:

Plain Text
Video diversity
>
Class rarity
>
Random
 

Lý do:

Hiện pipeline đã có dấu hiệu:

Plain Text
same-route bias

nhiều hơn là thiếu box.

Độ tin cậy: Cao.

6. E2 và E3 có đáng giữ không?

E2

✅ Giữ.

Rẻ và cho biết độ phân tán.

E3

🟡 Có thể thu nhỏ.

Thay vì:

Plain Text
4+2 units

có thể:

Plain Text
2+2 units

chỉ để drift monitoring.

Không dùng ra quyết định.

Độ tin cậy: Vừa.

G4 — Giám sát người–máy
7. 5 ảnh mù có đủ không?

P1: Đủ để báo động, không đủ để kết luận.

Vai trò của:

Plain Text
5 ảnh

nên là:

Plain Text
canary set

không phải benchmark.

Ngưỡng manual-first

Hiện:

Plain Text
40%
0.10
1.5×

Mình sẽ giữ.

Chưa có bằng chứng để đổi.

Shadow negative samples

Nguy cơ lớn nhất:

Plain Text
Shadow
+
Defect cùng tồn tại

Nếu gán toàn vùng shadow là âm.

Khuyến nghị:

Plain Text
Shadow box

chỉ đánh vùng thuần shadow.

Không lấy cả defect đi kèm.

Độ tin cậy: Cao.

G5 — Không sót
8. H1–H20 còn sót gì?

P1: Có một vấn đề chưa thấy được xử lý rõ.

Plain Text
Ontology evolution

Hiện:

Plain Text
mold
deposit
discoloration

đang thay đổi.

Nên mình sẽ thêm:

Plain Text
Ontology compatibility matrix

để theo dõi giữa:

Plain Text
v1.3
v1.4
v1.5
...

Nếu không sau này rất khó so lịch sử.

Có mâu thuẫn với luật đã khóa không?

Mình chưa thấy mâu thuẫn nghiêm trọng.

Điểm đáng theo dõi nhất:

Plain Text
Center-match là số chính
 
FID-007
vẫn dùng IoU+class

Nên cần ghi rõ:

Plain Text
Operational metric
≠
Decision metric

tránh nhầm.

9. Chỗ có thể đang sai
P0 — Đơn vị vật lý

Các unit hiện:

Plain Text
physical_status = unverified

Nếu unit sai:

Plain Text
bootstrap
I-gold
E2

đều bị ảnh hưởng.

Đây là rủi ro lớn nhất.

P1 — Một video cho cả gold và handover

Hiện:

Plain Text
inspection_14
 

đang gánh cả:

Plain Text
gold
handover

Điều này không sai, nhưng làm:

Plain Text
Decision power

thấp.

Không nên diễn giải mạnh.

P1 — "Cả bốn trạng thái đều là Phase 1A đạt"

Mình đồng ý:

Plain Text
MODEL_REJECTED
MODEL_INCONCLUSIVE

vẫn là Phase‑1A hợp lệ.

Nhưng phải ghi:

Plain Text
Pipeline validated
≠
Model validated

Hai việc khác nhau.

Kết luận điều hành
Ưu tiên cao nhất
Chọn (b) handover50_v2.
Giữ bootstrap theo unit.
Dùng Anchor Naming chung cho baseline và candidate.
Giữ E2, thu nhỏ E3.
Thêm kiểm soát ontology evolution.
Không dùng ảnh để bootstrap thay cho unit.
Đánh giá chung

FID‑019 hiện khá chặt. Điểm yếu lớn nhất còn lại không nằm ở model mà nằm ở:

Plain Text
unit validity
+
single-video evaluation
+
ontology drift

Ba điểm này mới là nguồn rủi ro lớn nhất cho các quyết định sau ô 16.