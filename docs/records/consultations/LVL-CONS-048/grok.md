Phân tích kết quả EXP-056 chính thức (sau task 44) + Đề xuất phương án nâng cấp1. Tóm tắt số liệu chính (V0)












































TậpNhánhR@10PF1Ghi chúVALID (15 ảnh / 3 video)R0-full0.520.600.56PROVISIONAL_WINNER vs N3VALIDR1-tile0.520.590.55PROVISIONAL_WINNER vs N3GT3 (24 ảnh)R0-full0.520.550.54Thắng R1-tileGT3R1-tile0.450.480.46Thua R0-full (ΔR −0.07)Kết luận then chốt từ số:
RF-DETR đã vượt rõ N3 trên VALID → đủ điều kiện làm nguồn nháp chính.
Lợi thế ô dải cáp biến mất khi dữ liệu tăng từ 45 → 85 ảnh. Trên GT3, cả ảnh (R0-full) còn tốt hơn.
Nhiều lớp không giúp tìm vị trí và gọi tên rất kém (dồn lớp).
Đường học còn tăng nhẹ → chưa bão hòa.
Checkpoint “best” trên VALID không tin cậy → phải dùng checkpoint cuối.
2. Phân tích nguyên nhân (theo mức độ ảnh hưởng)


































Nguyên nhânMức ảnh hưởngBằng chứngThiếu dữ liệu (đặc biệt mold + vết mảnh)CaoMold trên GT3 chỉ 0.22–0.38; đường học còn tăngBox mảnh + IoU chặtCaomAP50 rất thấp (≤ 0.14) trong khi R ghép tâm caoOverlap train–GT3 (9/13 video)Trung bìnhSố GT3 lạc quan, nhưng ảnh hưởng cả hai nhánhMulti-class collapseTrung bìnhTop-1 đúng tên chỉ 0.21–0.42, dồn về 1 lớpKhông có hard negative bóng đủ mạnhTrung bìnhFP vẫn ~4–5 / ảnh3. Đề xuất phương án nâng cấp (ưu tiên theo hiệu quả / chi phí)P0 — Làm ngay (trước khi khóa nguồn cho FID-019 / EXP-059)
Chọn nhánh cuối cho pipeline
→ Ưu tiên R0-full (1 lớp, cả ảnh) vì:
Thắng trên GT3
Đơn giản hơn, ít rủi ro cắt ô
Dễ scale khi có thêm dữ liệu
Giữ R1-tile làm phương án dự phòng, so lại trên I-gold (D5).

Luật lọc box “cả dải” khóa trước
Bỏ các box có cạnh ngắn ≥ 0.7–0.8 bề rộng dải cáp (ghi trước, không chọn sau khi xem).
Cách kiểm: áp trên bản chính thức hiện tại → đo ΔR / ΔP trên VALID + GT3.
Tăng mẫu có mục tiêu (sau task 44)
Ưu tiên ảnh có mold + vết ≤ 13 px
Thêm hard-negative bóng (ảnh đã kiểm toàn ảnh, 0 vết)
Mục tiêu: đưa mold R trên GT3 từ ~0.30 lên ≥ 0.45.

P1 — Vòng tiếp theo (Stage 1 / Stage 2)
Đường học tiếp
Sau khi có thêm ~50–80 nhãn từ Stage 1 → train lại R0-full và đo trên I-gold.
Nếu ΔR@10 ≥ +0.05 thì tiếp tục thêm nhãn; nếu ngang thì chuyển sang cải tiến kiến trúc.
Cải tiến nhẹ kiến trúc (vẫn trong 6 GB)
Thử RF-DETR-Small với resolution 640 (thay 512) trên cả ảnh
Hoặc giữ 512 nhưng tăng số epoch / dùng cosine LR
Chỉ thử 1–2 cấu hình, khóa trước khi chấm.

Tách gọi tên hoàn toàn
Giữ RF-DETR chỉ làm detector 1 lớp.
Tên = DINOv2 + logistic trên ảnh mẫu (đã có top-3 0.80 oracle).
Không cố gắng cho RF-DETR học tên nữa.
P2 — Chỉ làm nếu P0 + P1 chưa đủ
Ensemble nhẹ R0-full + R1-tile (lấy union top-10, NMS) — chi phí thấp nhưng phức tạp vận hành.
Thử RF-DETR-Medium (nếu VRAM cho phép sau khi tối ưu).
Tăng độ chồng ô hoặc dùng multi-scale inference (chỉ khi chọn lại hướng ô).
4. Lộ trình đề xuất ngắn








































BướcViệcMục tiêuThời điểm1Khóa R0-full + luật lọc box cả dảiNguồn ổn định cho pipelineNgay2So R0-full vs R1-tile trên I-gold (D5)Quyết định cuốiSau khi vẽ I-gold3Stage 1 lấy thêm 50–80 ảnh (ưu tiên mold + mảnh)Đẩy R mold & R≤13pxEXP-0594Train lại + đánh giá trên I-goldQuyết định keep / rejectÔ 165Nếu vẫn < 0.55 → thử resolution 640 hoặc hard-negative mạnh hơnTăng thêm 0.03–0.05 RVòng 25. Kỳ vọng thực tế
Mục tiêu nghiên cứu R@10 ≥ 0.55 / F1 ≥ 0.60 có thể đạt sau thêm 50–100 nhãn tốt + luật lọc.
Trên GT3 hiện tại số bị lạc quan → số trên I-gold (độc lập hơn) sẽ thấp hơn 0.03–0.07.
Không nên kỳ vọng nhảy vọt lớn chỉ bằng thay model; dữ liệu và hard-negative mới là đòn bẩy chính ở giai này.
Khuyến nghị cuối cùng:

Khóa R0-full (1 lớp – cả ảnh) làm nguồn chính tạm thời, giữ R1-tile để so trên I-gold. Tập trung toàn bộ công sức còn lại vào tăng nhãn chất lượng cao (mold + vết mảnh) + hard-negative bóng. Đây là cách tăng độ chính xác hiệu quả nhất trong ràng buộc hiện tại.