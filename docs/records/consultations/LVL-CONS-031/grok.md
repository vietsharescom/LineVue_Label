Phản biện thiết kế + Trả lời 10 câu hỏi + Khuyến nghị cuối

1. Phản biện thiết kế §1.3 và §1.4























































ĐiểmĐánh giáSửa đề xuất§1.3 – Prototype trung bìnhThiếu / rủi roPrototype trung bình yếu khi lớp có nhiều dạng (dài vs ngắn, nhẹ vs nặng). Nên thêm ngay biến thể kNN tới từng ảnh mẫu và/hoặc multi-prototype, đặc biệt khi K ≤ 5–10.§1.3 – Encoder mặc định DINOv2-smallĐúngGiữ. DINOv2 mạnh ở texture/structure fine-grained; phù hợp cáp hơn CLIP. Không cần base/large ngay trên 6 GB.§1.3 – E-mask (mask pooling)Đúng & quan trọngƯu tiên E-mask hơn E-crop. Mask pooling giảm background bias rõ rệt trong fine-grained classification.§1.3 – Chia 80/20 theo lỗi vật lýĐúngGiữ nguyên.§1.3 – uncertain / open-setThiếu chi tiếtCần khóa cách chọn τ/δ (calibration trên tập chọn hoặc percentile khoảng cách). Hiện còn mở.§1.3 – Không hiện gợi ý khi gán GoldRất đúngGiữ tuyệt đối.§1.4 – Đổi sang toàn bộ ~644 maskĐúngNên đổi. 8 lỗi quá mỏng để chọn tham số.§1.4 – σ theo độ dày maskĐúng hơnNên dùng. σ theo box làm 67% điểm rơi ngoài mask với lỗi dài/mảnh.§1.4 – Thiếu biến thể điểm trong maskThiếuThêm nhánh “điểm lấy đều trong mask” để tách lỗi SAM khỏi lỗi lệch vị trí.
Tóm tắt: Thiết kế A đúng hướng nhưng còn yếu ở prototype đơn giản và open-set. Thiết kế B cần sửa ngay hai điểm đã phát hiện (tập chọn + cách nhiễu).

2. Trả lời 10 câu hỏi (§1.6)
1. Prototype trung bình vs kNN vs multi-prototype

→ K = 1–10: kNN hoặc multi-prototype tốt hơn prototype trung bình. K vài trăm: prototype trung bình ổn định.

Lý do: Prototype trung bình bị kéo bởi outlier khi mẫu ít; kNN giữ đa dạng dạng lỗi.

Nguồn: Prototypical Networks (Snell et al., 2017); DGPN (J. Intelligent Manufacturing, 2026); FaNet (Measurement, 2023); nhiều bài few-shot defect 2024–2026.

Mức chắc: Cao.
2. Encoder: DINOv2 vs CLIP / AnomalyCLIP vs VLM

→ DINOv2 phù hợp hơn cho phân biệt lớp lỗi tinh vi trên cáp.

Lý do: DINOv2 học texture/structure; CLIP mạnh semantic nhưng yếu fine-grained.

Nguồn: ECCV 2024 Workshops “Self-supervised Models are Strong Industrial Few-Shot Defect Classification Learners”; nghiên cứu PCB 2025 (DINOv2 vs CLIP); DiCLIP.

DINOv2-base/large: thử sau nếu VRAM dư, không ưu tiên.

Mức chắc: Cao.
3. Embedding vùng

→ Mask pooling (trung bình token trong mask) giảm nhiễm nền tốt nhất. Lề 0.25–0.5 cạnh box hợp lý.

Nguồn: Masking strategies for background bias (ICCVW 2023, arXiv:2308.12127); mask pooling trong fine-grained & re-ID.

Mức chắc: Cao.
4. Nhiễm nền / lượt

→ Kiểm bằng: đánh giá cross-lượt (anchors khác lượt với query), che/thay nền, so E-mask vs E-crop.

Giảm bằng mask pooling + chọn anchors đa dạng lượt.

Mức chắc: Cao (dự án đã quan sát lượt chi phối mạnh).
5. uncertain / open-set

→ Đặt τ/δ bằng calibration trên tập chọn (percentile khoảng cách hoặc temperature scaling).

Nguồn: Overall Positive Prototype for FSOR (Pattern Recognition, 2024); prototype + EVT open-set fault diagnosis.

Mức chắc: Trung bình.
6. Đánh giá

→ Top-1 / top-3 macro + KTC theo lỗi vật lý là đủ và đúng.

“Giảm công người duyệt” chỉ đo được sau pilot CVAT thật (thời gian xác nhận vs gán từ đầu). Không đặt KPI cứng trước.

Mức chắc: Cao.
7. Neo người duyệt (automation bias)

→ Hiện top-3, không hiện cosine.

Nguồn: “Bias in the Loop” (2024/2025); “Stuck on Suggestions” (computational pathology, 2026); MIT study 2025 về LLM-assisted annotation.

Mức chắc: Cao.
8. Chuyển sang khách thật

→ Tối thiểu 5–10 ảnh mẫu / lớp, ưu tiên đa dạng lượt + mức độ lỗi. Chọn có kiểm soát (không chỉ theo điểm model).

Mức chắc: Trung bình.
9. (B) Tập chọn

→ Đổi sang toàn bộ ~644 mask TRAIN, báo macro theo lớp. Giữ ≤ 60/lớp mất đại diện lớp hiếm.

Mức chắc: Cao.
10. (B) Mức nhiễu

→ σ theo độ dày mask thực tế hơn σ theo box. Thêm biến thể “điểm lấy đều trong mask”.

Nguồn: HQ-SAM / SAM evaluation protocols; MedSAM noisy prompt studies; interactive segmentation benchmarks.

Mức chắc: Cao.

3. Khuyến nghị cuối
Duyệt để chạy sau khi sửa 3 điểm bắt buộc:

§1.3: Thêm biến thể kNN / multi-prototype (không chỉ trung bình).
§1.4: Đổi tập chọn sang toàn bộ mask TRAIN + dùng σ theo độ dày mask.
Khóa cách chọn τ/δ cho uncertain (calibration trên tập chọn).

Thứ tự thực hiện đề xuất:

Sửa FID theo 3 điểm trên → APPROVED.
Chạy B trước (đánh giá SAM 3 với nhiễu) vì đang dở và ảnh hưởng trực tiếp P2.
Chạy A trên oracle mask trước, sau đó đầu-cuối với SAM 3.
Chỉ khi A đạt top-3 macro chấp nhận được mới đưa vào giao diện người duyệt (vẫn giữ quy tắc không hiện gợi ý khi gán Gold / kiểm nhãn).

Thiết kế tổng thể đúng hướng và khả thi trên GPU 6 GB. Chỉ cần siết phần prototype và giao thức nhiễu là có thể triển khai an toàn.