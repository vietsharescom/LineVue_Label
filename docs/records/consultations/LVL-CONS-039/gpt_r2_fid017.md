Review LVL-FID-017 v0.1 — trước khi triển khai
CONDITIONAL APPROVAL
Kết luận: FID-017 có kiến trúc đúng hướng và có thể dùng làm cơ sở triển khai. Tuy nhiên, tôi chưa khuyến nghị Andy phê duyệt toàn bộ v0.1 để code ngay. Có 5 vấn đề P0 cần sửa, chủ yếu liên quan đến tính độc lập của Gold, phân tách dữ liệu, khả năng tái lập và tính hợp lệ của các cổng quyết định.

Tôi đánh giá tài liệu theo ba góc độ: đúng phương pháp khoa học, đủ chi tiết để lập trình và kiểm thử, và không làm sai lệch quyết định Stage 1 → Stage 2.
Mức sẵn sàng triển khai ước tính
75/100



Điểm đánh giá chủ quan về độ hoàn chỉnh của đặc tả, không phải điểm chất lượng model hay kết quả kiểm thử code.
1. Những phần nên giữ nguyên
Hạng mục	Đánh giá	Lý do
F2 — GPT S2 làm nguồn nháp	Giữ	Có baseline thực nghiệm, chi phí thấp, có cache và giới hạn tiền
F3 — B0/B1/B2 và ngưỡng riêng	Giữ hướng	Sửa đúng hai điểm yếu của anomaly detection
F4 — Fusion có provenance	Giữ hướng	Giữ S2 làm lõi, thêm proposal local có kiểm soát
F5 — SAM 3 M0–M4	Giữ	Có đối chứng và test hình học
F6 — RF-DETR một lớp	Giữ	Phù hợp tình trạng thiếu ontology chuyên gia
F7 — Gold độc lập	Giữ mục tiêu, sửa giao thức	Hiện có nguy cơ dùng Gold chưa đủ độc lập
Không train trên Gold/hold	Giữ bắt buộc	Bảo vệ tính hợp lệ của đánh giá

Các phần này được mô tả ở §2–§3 của FID-017. LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md

2. Năm vấn đề P0 phải sửa trước khi triển khai
P0-01 — Gold hai bước chưa thực sự độc lập

§3.6 yêu cầu trợ lý ngoài cuộc so là RF-DETR/Mask2Former train trên dataset công khai. Điều này giảm thiên lệch trực tiếp nhưng không loại bỏ thiên lệch từ trợ lý. Nếu trợ lý đề xuất thêm các vết mà người vẽ mù không thấy, Gold vẫn nghiêng về kiểu vết trợ lý phát hiện.

Sửa: lưu riêng blind_v1, assisted_v1, nguồn ứng viên và quyết định của người duyệt. Đánh giá độ nhạy kết quả trên cả hai bản; chỉ dùng bản đã adjudicate làm Gold chính thức theo rubric khóa trước. Nên có chuyên gia xác nhận mẫu bất đồng hoặc vùng khó.



P0-02 — Cổng “vượt GPT” có nguy cơ lựa chọn sau khi nhìn Gold

§3.6 cho phép chấm một bộ nhánh trong một lần, nhưng chưa xác định nhánh thắng được chọn như thế nào. Nếu chấm ba nhánh rồi chọn nhánh có F1 cao nhất, khoảng tin cậy 95% thông thường không còn bảo đảm ý nghĩa xác nhận như một so sánh định trước.

Sửa: khóa một nhánh local chính và một so sánh chính với GPT S2; các nhánh còn lại là exploratory hoặc dùng hiệu chỉnh multiple comparisons. Không cho phép chọn cấu hình thắng rồi gọi đó là phép thử xác nhận độc lập.



P0-03 — F1 ước cỡ mẫu dùng phương sai Gold v1 lệch nguồn

§3.1 mô phỏng ΔF1 trên Gold v1, rồi dùng kết quả để quyết định cỡ Gold final. Điều này có thể đánh giá thấp số ảnh cần thiết, vì độ biến thiên và hiệu ứng của heatmap trên Gold mới có thể khác nhiều.

Sửa: coi script là sensitivity analysis, không phải power analysis xác nhận. Dùng pilot độc lập để ước lượng tương quan và phương sai theo nhóm. Khóa quy tắc cỡ mẫu trước khi xem hiệu quả trên Gold final; nếu chưa đủ nguồn lực, chấp nhận kết quả INCONCLUSIVE.



P0-04 — Quy tắc phân tách dữ liệu chưa đủ cho kho Good

§3.3 yêu cầu B1 không thuộc Gold/hold/dev, nhưng chưa yêu cầu loại trừ cùng video/cáp với tập đánh giá. Việc không trùng file không bảo đảm độc lập nếu các frame gần nhau hoặc cùng vết.

Sửa: dùng physical_unit_id, video/cáp và kiểm tra trùng/near-duplicate; khóa manifest cho train, kho normal, calibration, dev, hold và test. Nếu chưa có metadata đáng tin, phải đánh dấu SPLIT_UNVERIFIED và không cho phép tuyên bố đánh giá độc lập.



P0-05 — Loại spaced_strand khỏi kết luận có thể làm đổi mục tiêu sau thử nghiệm

§3.6 nói báo riêng, không tính vào kết luận thành công đến khi có định nghĩa chuyên gia. Nhưng đây là lớp rất khó, có 36/188 vết Gold v1. Nếu loại khỏi F1 chính sau khi biết model kém ở lớp này, kết quả sẽ lạc quan.

Sửa: giữ một thước localization tổng thể trên mọi vết được xác minh theo rubric; chỉ loại những vùng thực sự không thể xác định là lỗi bằng quy tắc ignore đã khóa. Báo thêm phân tích riêng spaced_strand và phiên bản sensitivity loại lớp này, nhưng không âm thầm thay đổi mẫu số.



Các điểm P0 liên quan trực tiếp §3.1, §3.3 và §3.6. LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md
 LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md
 LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md

3. Các vấn đề P1 về thuật toán và triển khai
Mã	Vấn đề	Sửa trước khi chạy thí nghiệm
P1-01	F2 ghi model gpt-6.1-sol, nhưng không có bằng chứng trong FID rằng định danh này khớp chính xác snapshot S2	Lấy model ID, API endpoint, version và cấu hình từ manifest EXP-038; không suy từ tên
P1-02	F2 test IoU ≥ 0,95 với kết quả cũ có thể thất bại do model không quyết định hoàn toàn	Test tọa độ trên response fixture; test tái lập bằng cache, không bắt live API tạo cùng box
P1-03	F3 dùng phân vị 99,5 của điểm ô trên ảnh normal; không kiểm soát trực tiếp FP/ảnh	Hiệu chỉnh thêm ngưỡng max-score/connected-component theo ảnh và đo FPR trên normal độc lập
P1-04	F3 nối ô rồi lọc chiều dài ≥ 0,6 nhịp cáp có thể loại vết nhỏ	Ablation bật/tắt và đo recall theo kích thước; không khóa trước khi có kết quả
P1-05	F4 dùng IoU box ≥ 0,3 để coi là trùng; với vết mảnh và box lỏng, có thể gộp nhầm hoặc bỏ trùng	Test cùng Gold ID nhưng box không overlap; thêm containment/center-distance có điều kiện
P1-06	F4 blind_fraction=20% có thể giảm số nhãn train và tạo sai lệch chọn mẫu	Chọn ngẫu nhiên theo nhóm, ghi assignment; đánh giá yield và thời gian sửa riêng hai nhánh
P1-07	F5 M4 chưa đủ rõ khác M2 ở bước nào	Định nghĩa chính xác transform, hệ tọa độ và test inverse transform
P1-08	F6 mốc 150–1.200 tính theo box nhưng không ràng buộc số ảnh/video	Báo cả box, ảnh, video, số âm, lớp khó và nguồn nhãn
P1-09	F7 unsure chỉ có hai trạng thái nhưng chưa định nghĩa vùng ignore khi prediction overlap một phần	Chốt IoA/IoU với ignore, thứ tự matching TP và ignore, tránh prediction sai bị miễn FP
P1-10	T3 chỉ yêu cầu ít nhất một ảnh Good có 0 proposal	Quá yếu: đặt ngưỡng FP/Good và recall tối thiểu trên calibration/validation riêng

Một điểm vận hành cần làm rõ thêm: §3.2 nói GPT chỉ chạy train_fit, trong khi §3.6 yêu cầu so GPT S2 trên Gold final. Hai việc này không nhất thiết mâu thuẫn nếu có hai quyền chạy tách biệt: TRAIN_DRAFT cho train_fit và EVAL_LOCKED cho Gold final. FID hiện chưa mô tả ngoại lệ đánh giá có kiểm soát, nên nếu code đúng §3.2, lượt chấm cuối có thể bị chặn. LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md
 LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md

4. Những lỗi dễ gây kết luận sai trong từng phần
F3 — Anomaly detection
Tôi không khuyến nghị chuyển mặc định sang B1 ngay khi audit xong. Kho 526 ảnh hiện tại tuy nghi nhiễm lỗi nhưng có độ đa dạng. B1 sạch hơn nhưng nhỏ hơn, có thể thiếu điều kiện ánh sáng và biến thể cáp. Phải đo B0/B1/B2 trên cùng dev và giữ kho nào có đánh đổi recall–FP tốt nhất.

Ngoài ra, nếu dùng ảnh B1 để dựng kho rồi dùng chính chúng hiệu chỉnh ngưỡng, điểm anomaly có thể quá thấp do self-match. FID đã yêu cầu tập calibration riêng — điều này đúng và cần test không giao nhau theo nhóm.
F4 — Fusion
“Giữ toàn bộ S2” là một lựa chọn hợp lý cho recall nhưng không có nghĩa luôn tốt về F1. Với K_add = 2, cần chấm ít nhất S2, S2+1, S2+2 và S2+3 trên dev để hiểu điểm tối ưu; đừng tự coi K_add = 2 là tốt nhất vì nằm giữa top 1 và top 3 trước đây.
F5 — SAM 3
Kết quả mIoU 0,71 và 0,62 phải chắc chắn dùng cùng tập ảnh, cùng box và cùng quy tắc ghép mask. Nếu hai cấu hình khác đầu vào, chênh lệch không thể quy riêng cho resize.

Đặc biệt, mask IoU cao không đồng nghĩa phát hiện đúng nhiều vết hơn. Nên báo riêng chất lượng segmentation có điều kiện trên box đúng và hiệu quả end-to-end.
F6 — RF-DETR
Mốc 56 nhãn chỉ nên dùng smoke test. Chưa nên đặt điều kiện “F1 phải tăng” ở giai đoạn này. Cần xác nhận train loss hợp lý, inference trả box đúng tọa độ, không OOM và nhãn không rò.

Một rủi ro nữa: nhãn đã duyệt từ S2+heatmap vẫn có thể bỏ sót lỗi. Vì vậy ảnh được coi là âm phải được rà soát toàn bộ; không được lấy ảnh không có box sau model làm negative tự động.
5. Đề xuất sửa Acceptance Criteria trước khi Andy duyệt
Test	Điều chỉnh bắt buộc
T1	Báo sensitivity/power theo nhiều giả định hiệu ứng và ICC; không dùng Gold v1 để bảo đảm số mẫu final
T2	Test API bằng fixture và cache; tách quyền TRAIN_DRAFT/EVAL_LOCKED, khóa model/prompt/prep
T3	Kiểm overlap theo physical unit; test normal FPR/ảnh, không chỉ một ảnh không có proposal
T4	Kiểm provenance, trùng box, blind assignment, chi phí người duyệt
T5	Test forward/inverse transform với box/mask hình học, không chỉ lệch ≤ 1 px chung chung
T6	Test negative labels đã audit, train/valid split theo video và manifest đủ
T7	Test Gold một lần, primary comparison khóa trước, ignore matching, giữ spaced_strand theo rubric
T8	Test không hồi quy và kiểm hash artifact/manifest

6. Quyết định triển khai theo từng phần
F1 — Script ước cỡ Gold
Có thể bắt đầu

F2 — GPT S2 adapter
Có thể code với mock

F3 — Anomaly adapter
Sửa P0-04 trước

F4 — Fusion
Cần chốt matching

F5 — SAM 3 modes
Có thể code/test hình học

F6 — RF-DETR Stage 2
Cần audit nhãn/split

F7 — Gold final/FID-008
Chưa cho phép chấm final


7. Phán quyết cuối cho LVL-FID-017 v0.1
Không REJECT FID-017. Đề nghị REVISION_REQUIRED trước khi đổi sang APPROVED.

Tôi đề nghị Claude cập nhật v0.2 với các yêu cầu tối thiểu:
1. Sửa 5 vấn đề P0, đặc biệt Gold độc lập, primary comparison, phân tách dữ liệu theo video/cáp, cỡ mẫu và spaced_strand.
2. Tách TRAIN_DRAFT và EVAL_LOCKED, giữ Gold không bị truy cập ngoài sự kiện đánh giá đã khóa.
3. Sửa T1–T7 thành acceptance criteria có thể kiểm thử, không chỉ mô tả hành vi.
4. Ghi rõ ranh giới FID-017 và FID-008 v1.3; không cho phép F7 chạy trước khi FID-008 được Andy duyệt riêng.
5. Giữ GPT S2 làm baseline, nhưng không thay đổi cấu hình đã đo mà không ghi phiên bản mới.
Sau các sửa đổi đó, có thể duyệt triển khai theo từng phần mà không cần đợi hoàn thành toàn bộ Gold. Việc thu nhãn và huấn luyện Stage 2 nên tiếp tục song song, vì đó mới là đường xây model local có khả năng vượt GPT trong dài hạn.