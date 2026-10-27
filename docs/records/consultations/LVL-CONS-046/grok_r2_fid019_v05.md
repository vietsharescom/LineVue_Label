Đánh giá chéo FID-019 v0.5 — Khuyến nghị APPROVE (với điều kiện)Tóm tắt khuyến nghịAPPROVE với 3 điều kiện nhỏ (không chặn engineering GO).

FID này đã xử lý tốt hầu hết rủi ro Stage 0 → Stage 2 trong bối cảnh không có video mới, một video duy nhất cho gold + bàn giao, và lực thống kê thấp. Phần engineering (pipeline, provenance, sổ ứng viên, evaluate/keep, rollback, giám sát) đã chín. Phần gold/promotion vẫn đúng là HOLD.Điểm mạnh (đã đủ để APPROVE)
Phạm vi rõ ràng, không lấn sang FID-018 (đúng QĐ 148).
Xử lý triệt để H21–H26 (đặc biệt algorithmic_cluster, supersede handover50_v1 → v2 theo khối 120 khung, 4/4 anomaly, canary 8 ảnh, targeted ≤ 30 %).
Tách bạch số quyết định (ô 16 IoU 0,3 có lớp) vs số vận hành (ghép tâm 1–1 + audit mask/OBB) — rất đúng.
§3.5b (classifier khoá chung + ba số + factorial) giải quyết tốt vấn đề tên RF-DETR không dùng được.
Luật dừng + MAX_READS_REACHED + shadow mode + stop_reason bảo vệ tốt trước việc “đốt gold”.
Nghiệm thu Phase 1A (§4) tách pipeline validated / model validated / statistical power insufficient — đây là điểm quan trọng nhất để tránh tự tin sai.
Provenance và idempotency đủ mạnh cho một người dùng.
Rủi ro còn lại (không chặn APPROVE, nhưng phải ghi rõ)


































Rủi roMứcGhi chúLực ô 16 thấp (≤ 4 khối anomaly)CaoĐã được nhận diện rõ; MODEL_INCONCLUSIVE + nhãn “statistical power insufficient” là kết quả hợp lệ. Không cố ép KEPT.algorithmic_cluster chưa được người xác nhậnTrung bìnhBootstrap theo khối vẫn phụ thuộc giả định độc lập. Báo cáo độ nhạy 60/120/300 khung là biện pháp đúng.Một người vừa vẽ train + gold + auditTrung bìnhI-gold vẽ mù trước là bắt buộc; canary 8 ảnh giúp giảm automation bias.Ontology chưa khách xác nhậnTrung bìnhĐã có cơ chế ontology_version + ánh xạ.GPU 6 GB tuần tựThấpChỉ ảnh hưởng thời gian, không ảnh hưởng đúng/sai.3 điều kiện nhỏ trước khi coi là APPROVED chính thức
Q2 giữ nguyên (IoU 0,3 có lớp làm cổng quyết định) — đồng ý với đề xuất hiện tại. Chỉ cần khóa trong Class Card / project.yaml trước khi vẽ I-gold.
Q6 ngưỡng drift phải được replay trên lô cũ (task 39/40–42) rồi khóa policy trước lô Stage 1 đầu tiên. Không dùng ngưỡng V3 trực tiếp.
Đồng bộ các tài liệu liệt kê ở cuối §6 (README EXP-059/060, LINEVUE_DATA_REPORT, CONS_CONTEXT v1.2, configs…) trong cùng commit APPROVED.
Các câu hỏi còn mở (Q2–Q11) — đề xuất chốt
Q2: Giữ IoU 0,3 có lớp → Đồng ý.
Q3: Andy vẽ mù I-gold ≥ 30 ảnh / ≥ 15 khối, nhiều lớp + unsure → Đồng ý (ưu tiên chất lượng hơn tốc độ).
Q6: Dùng làm ngưỡng vận hành, replay rồi khóa → Đồng ý.
Q7: 50 ảnh (gồm 8 canary) → Đồng ý.
Q8: §3.5b đầy đủ → Đồng ý.
Q9: retrain_trigger như đề xuất → Đồng ý (ưu tiên new_independent_units theo lớp chính).
Q10: Luật dừng + stop_reason → Đồng ý.
Q11: Mẫu âm = ảnh đã kiểm toàn ảnh, 0 vết → Đồng ý.
Kết luậnFID-019 v0.5 đủ chất lượng để APPROVE.

Engineering có thể bắt đầu ngay (GO).

Gold/promotion và Phase 1B vẫn HOLD đúng như header.Sau khi Andy chốt 3 điều kiện nhỏ + đồng bộ tài liệu → đánh dấu APPROVED và tiến hành bước 1 (§3.3): chia handover50_v2.