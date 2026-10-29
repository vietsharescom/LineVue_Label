Dựa trên phan_1

E9.1 — Chọn lưu đồ nào?
Chọn: C (giữ khung 3 slide + thay nguồn nháp Stage 0 bằng model nền B2)
Vì sao

V0:

Qwen zero-shot F1 chỉ 0,07–0,09.
GPT đạt khoảng 0,44 trên LineVue.
RF-DETR đã đạt 0,64–0,66 trên Hydro và R@10=0,52 trên LineVue.
88% vết đã có proposal khớp nhưng chỉ 31% vào top-10 → vấn đề là ranking, không phải detector hoàn toàn mù.

Slide 1 yêu cầu có nhánh zero-shot cho cold-start, nhưng không yêu cầu zero-shot phải là nguồn nháp chính suốt vòng đời dự án.

Thí nghiệm rẻ nhất

50 ảnh:

Nhánh A: Stage 0 hiện tại.
Nhánh C: Model nền Hydro→LineVue.

Đo:

phút sửa/ảnh
số box giữ nguyên
số box phải sửa

Luật thắng ghi trước:

Plain Text
Giảm ≥20% thời gian so với lưu đồ hiện tại.
Rủi ro nếu sai

Có thể mất 1 vòng train nền không cải thiện chất lượng.

E9.2 — Lưu đồ đề xuất
Plain Text
Định nghĩa lớp
↓
Gold
↓
Zero-shot (Slide 1)
↓
Chấm trên Gold
↓
┌────PASS─────┐
│ │
Dùng nháp Human label
│ │
└──────┬──────┘
↓
CVAT sửa
↓
Stage 1
↓
Đủ dữ liệu?
↓
YES
↓
Model nền
(Hydro + dữ liệu ngoài)
↓
Fine-tune LineVue
↓
Stage 2
↓
Sinh nháp mới
↓
CVAT sửa
↓
Gold-lock
↓
KEEP ?
/ \
YES NO
| |
Deploy Rollback
Khác với hiện tại
Bỏ phụ thuộc vào "gọi tên bằng ảnh mẫu".

Lý do:

Kết quả đã thua danh sách lớp cố định.
Model nền xuất hiện sớm.

Lý do:

RF-DETR đang là thành phần mạnh nhất đã đo được.
Zero-shot chỉ phục vụ cold-start.

Đúng tinh thần slide 1.

E1.1 — "Đạt slide 1" là gì?
Chọn: B + C

Không chọn A.

Vì sao

Ngay sơ đồ đề bài ghi:

Plain Text
Nếu không đủ tốt
→ Người tự gán

Nghĩa là đề bài đánh giá quy trình ra quyết định, không đánh giá việc zero-shot phải luôn thắng.

Ngưỡng "đủ tốt"

Đề xuất:

Plain Text
Recall ≥ 0.60
Precision ≥ 0.40

hoặc

Plain Text
≥50% proposal được chấp nhận mà không sửa lớn.

Quan trọng hơn:

Plain Text
Thời gian sửa < thời gian vẽ tay.
Thí nghiệm rẻ nhất

20 ảnh.

So:

vẽ từ đầu
sửa nháp

PASS nếu:

Plain Text
giảm ≥20% thời gian.
Rủi ro nếu sai

F1 đẹp nhưng không tiết kiệm giờ công.

Khách sẽ không dùng.

E7.1 — Nếu chỉ làm được 5 việc trong 2–4 tuần
Thứ tự đề xuất
1. P1 — Gold

Xong khi:

Gold-lock tồn tại.
Không đổi nhãn nữa.
2. P2 — Chuẩn Hydro

Xong khi:

VALID
GT3
I-gold

đã quy về chuẩn Hydro.

3. P4 — Dữ liệu

Xong khi:

lọc gần trùng
chuẩn hóa nguồn

xong.

4. P5 — Model nền

Xong khi:

N0/N1/N2 đã được so.

5. P6 — Pilot giờ công

Xong khi có số:

Plain Text
phút/ảnh

cho:

vẽ tay
sửa nháp
Hoãn

P3 và P7.

Lý do:

Chưa giải quyết được gold và thời gian người dùng thì chạy thêm vòng huấn luyện chưa tạo giá trị lớn.

E8 — Tổ chức dự án
Chọn: C
Plain Text
Cùng repo
Nhưng project mới
Vì sao

Repo hiện có:

626 test
pipeline chạy được
hồ sơ ISO
lịch sử quyết định

Tách repo có rủi ro mất truy vết.

Cấu trúc
Plain Text
projects/
hydro_sim/
linevue_v1/
linevue_v2/
 
core/
tests/
Nếu vẫn tách

Mang tối thiểu:

pipeline code
test
evaluator
cấu hình
decision log
gold policy
keep/reject rule

Không mang:

notebook thử nghiệm cũ
experiment tạm thời
E7.2 — Đang thiếu gì?
1. Chưa có tiêu chí "đủ dữ liệu"

Tôi chưa thấy quy định:

Plain Text
bao nhiêu ảnh thì dừng gán?
bao nhiêu box/lớp thì train?

Nếu không có, dự án có thể kéo dài vô hạn.

2. Chưa có tiêu chí khai tử lớp

Hiện:

Plain Text
cracking
corrosion
discolouration

gần như không có dữ liệu.

Cần quy định:

Plain Text
Sau N giờ tìm kiếm hoặc M ảnh xem xét
→ class not observed
3. Chưa đo theo "sự kiện"

LineVue là video.

Nhưng phần lớn số liệu đang ở mức frame/box.

Cần thêm:

Plain Text
event recall
 

vì khách sửa chữa theo sự kiện, không theo frame.

4. Chưa khóa KPI cuối

Theo tôi KPI cuối nên là:

Giờ công/ảnh.
% nháp được chấp nhận.
Recall defect.
Chi phí/ảnh.

Không nên để F1 là KPI chính.

Kết luận

Nếu tôi phải ra quyết định ngay:

E9.1: Chọn C.
E1.1: Chọn B + C.
E8: Chọn C (cùng repo, project mới).
5 việc ưu tiên: P1 → P2 → P4 → P5 → P6.
Thiếu lớn nhất hiện nay: chưa chứng minh được sửa nháp nhanh hơn vẽ tay và chưa có tiêu chí dừng cho các lớp hiếm.