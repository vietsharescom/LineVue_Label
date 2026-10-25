# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-24 (SES-20261024-02): danh sách lớp lỗi LineVue (prompt + anchors, đồng nghĩa)
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1662–#1675), không sửa câu chữ (giữ cả lỗi gõ).

## 1. Nguyên văn
- #1662: "7 lớp + other  là hydro, vậy có làm khó cho linevue hay cho data set của khách mới sau này? lưu ý là chỉ có prompt và anchor"
- #1663: "tôi hỏi: xem như là thử nghiệm này theo data khách đưa là linevue. và linevue thì có đặc tính là thường thì có 3 4 loại efect trên. và việc này khai báo trong prompt?"
- #1664: "nếu có khách hàng mới khác thì promt sẽ ghi ngay đầu vào vì dụ defect crack staem boiler..."
- #1665: "vậy anchor là gì? và obb có ghi ở đây, và zero shot thế nào"
- #1666: "lưu ý gpt khi làm promt thì kết quả thế nào mà ra annotation đúng lỗi nhưng khác tên dirty, contimination, ...cùng nghĩa nhưng khác tên...vậy có cần khai báo cri=usde đồng nghĩa gỉ, và thống nhật tên gọi annotation"
- #1667: "crush là gì gồm nhửng tên đ6òng nghãi là gì"
- #1668: "deposit là gì đồng nghĩa là gì"
- #1669: "theo hydro thì bị bóng râm không phải là defect. trong linevue thì bóng râm khá nhiếu, ố màu cũng có nên là lỗi discoloration bong tróc sơn ố màu oxyhoá..vết sơn là deposit, vết keo dính là deposit..Thống kế lại lỗi của linevue thướng :crush, space, long scrat, deposit, discola, bóng râm other...kiếm tra lại"

- #1670: "discoloration đồng ý other, bóng râm bỏ"
- #1671: "tôi hỏi"
- #1672: "bóng râm model dễ nhận họn deposit hay discoloration"
- #1673: "nhưng thức tế trên linevue khá nhiều bóng râm. nếu bỏ thì model làm sao nhận biết bỏ"
- #1674 (trả lời câu Claude "Andy chốt không: 1. discoloration là lớp riêng · 2. bóng râm là nhãn `bong_ram` 'không phải lỗi', khoanh mẫu ~30–50 box, không tính vào kết quả lỗi"): "ok"
- #1675: "phân tích defect này rất đúng vì cùng là cable nhưng hydro là trong nhà máy hay đứt bent strand...còn linevue thì không có bent strang không có nhiều sppace strand...vì dây này là thành phẩm đã lắp trên trụ điện chỉ theo dõi theo thời gian sử dụng"

## 2. Ngữ cảnh (Claude ghi, không phải lời Andy)
Trước đó lớp LineVue = 7 lớp Hydro + `other` (QĐ 104 / DEC-001 C2, `configs/projects/linevue.project.yaml`). #1669 chốt danh sách theo đặc tính LineVue: **crushed · spaced strand · long scratch · deposit (gồm vết sơn, vết keo dính) · discoloration (bong tróc sơn, ố màu, oxy hoá)** + **bóng râm = KHÔNG phải lỗi** (theo Hydro; LineVue có nhiều — âm khó) + `other`. Dữ liệu trước đây: Andy đã đánh dấu bóng râm là âm khó ở task 35 (#1226 / #1227, `runs/LVL-EXP-040/hard_negatives_v0.json`); ố màu từng ghi `other` ("was discoloration" trong gold v2).

Chốt #1674: **discoloration = lớp riêng** · **bóng râm = nhãn `bong_ram` không phải lỗi** (lớp nhiễu: khoanh mẫu ~30–50 box ở `train_fit`, không tính vào kết quả lỗi, bỏ khi xuất annotation; làm ảnh mẫu âm lọc nháp + lớp nhiễu RF-DETR + đo báo nhầm) + câu `detect_prompt` "shadows and tree shade on the cable are NOT defects".
