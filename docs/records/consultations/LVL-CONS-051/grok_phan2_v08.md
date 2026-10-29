LVL-CONS-051 v0.8 — Phần 2 — So sánh phương ánTôi trả lời đúng vai trò chuyên gia, chỉ dựa trên số liệu và ràng buộc đã cho.E9.1 — So sánh các phương án(1) Chọn phương án: (C) — giữ khung 3 slide + B2 (model nền làm nguồn nháp Stage 0) + B4 (hai tầng nhãn).(2) Vì sao + chấm điểm








































Tiêu chí(A) Hiện nay (chỉ sửa)(B) Ghép nhiều B1–B4(C) Claude chọn (khung + B2 + B4)Đúng đề bàiCao (giữ nguyên slide 1–3)Trung bình–thấp (dễ lệch “zero-shot trước”)Cao (zero-shot vẫn chạy ở cold start)Giờ người gánCao (zero-shot yếu → người sửa nhiều)Thấp nhất nếu B1+B3 tốtThấp hơn A rõ (model nền mạnh hơn zero-shot)Đo đượcCaoTrung bình (nhiều luật phức tạp)CaoRủi roTrung bình (zero-shot yếu đã đo)Cao (phức tạp, dễ over-fit luật)Trung bình–thấpCông sửa codeThấp nhấtCaoTrung bình (chỉ thêm nhánh model nền + nhãn cấp ảnh)Điểm mạnh của (C):
B2 tận dụng thành phần mạnh nhất đã đo (RF-DETR F1 0.64–0.66 trên Hydro, R@10 0.52 trên LineVue) thay vì bắt đầu từ zero-shot rất yếu (Qwen 0.07–0.09).
B4 giải quyết đúng vấn đề thực tế: corrosion / discolouration / surface_dirt lan toả, khó vẽ box chính xác (quan sát V0 từ mold/deposit).
Vẫn giữ zero-shot ở cold start → không phá slide 1.
Điểm yếu / chỗ sai của lựa chọn Claude (C):
B2 giả định pretrain Hydro → fine-tune LineVue sẽ tốt ngay từ Stage 0. Đây là V3 — chưa đo trên dữ liệu LineVue thực địa (khác miền rõ: phòng thí nghiệm vs ngoài trời).
B4 tăng độ phức tạp nhãn (box + cấp ảnh/đoạn). Với một người gán, rủi ro không nhất quán cao hơn.
Chưa có cơ chế rõ ràng “khi nào thì zero-shot được phép thắng model nền” → dễ thành “model nền là mặc định”.
(3) Thí nghiệm rẻ nhất để kiểm

Train RF-DETR trên Hydro (đã có) → dự đoán zero-shot vs model nền trên cùng 30–50 ảnh LineVue gold (chưa dùng để train). So R@10 / P / % nháp người phải sửa. Luật thắng ghi trước: model nền thắng nếu ΔR ≥ +0.08 và P không giảm.(4) Rủi ro nếu chọn sai

Chọn (A) tiếp tục tốn giờ người vì zero-shot yếu. Chọn (B) quá phức tạp, dễ không xong trong 1 người. Chọn (C) mà không đo B2 trước → có thể đưa model nền kém vào Stage 0.E9.2 — Lưu đồ phương án chọn (C)text[Định nghĩa lớp + chuẩn Hydro]
          ↓
[Gold vẽ mù / chấm lại theo Hydro]     ← P1 + P2
          ↓
┌─────────────────────────────────────┐
│          STAGE 0 (Cold start)       │
│  ┌─────────────┐    ┌─────────────┐ │
│  │ Zero-shot   │    │ Model nền   │ │  ← B2 (khác hiện nay)
│  │ (Qwen/GPT)  │    │ (RF-DETR    │ │
│  │ chỉ lớp mới │    │ pretrain    │ │
│  │ hoặc cổng)  │    │ Hydro)      │ │
│  └──────┬──────┘    └──────┬──────┘ │
│         └────────┬─────────┘        │
│                  ↓                  │
│         Chọn nguồn nháp tốt hơn     │
│         (luật thắng ghi trước)      │
│                  ↓                  │
│         SAM / mask + OBB            │
│         + tên (danh sách cố định)   │
└──────────────────┬──────────────────┘
                   ↓
            CVAT người sửa
                   ↓
┌─────────────────────────────────────┐
│          STAGE 1                    │
│  Lô ảnh (phân tầng video + canary)  │
│  Nháp → người sửa                   │
│  Hai tầng nhãn:                     │  ← B4 (khác hiện nay)
│    - Box cho vết đếm được           │
│    - Nhãn cấp ảnh/đoạn cho          │
│      corrosion / discolouration /   │
│      surface_dirt                   │
└──────────────────┬──────────────────┘
                   ↓
            Đủ nhãn?
                   ↓
┌─────────────────────────────────────┐
│          STAGE 2                    │
│  Train RF-DETR trên nhãn đã duyệt   │
│  Giữ chỉ khi tốt hơn trên gold khóa │
│  (tối đa 3 lần đọc)                 │
└─────────────────────────────────────┘Chỗ khác phương án hiện nay (có bằng chứng):
Stage 0 có hai nguồn nháp song song, chọn theo luật thắng (B2) — bằng chứng: zero-shot Qwen F1 0.07–0.09 vs RF-DETR 0.52 (V0).
Nhãn hai tầng (B4) — bằng chứng: mold/deposit chiếm 31–50 % box nhưng chuyên gia Hydro coi vết nhẹ / bẩn không critical; corrosion/discolouration lan toả.
E9.3 — Thí nghiệm phân xử rẻ nhấtThiết kế:
Dữ liệu: 40–50 ảnh LineVue đã có nhãn (hoặc gold nhỏ mới), chia 2 phần.
Nhánh A (hiện nay): zero-shot Qwen/GPT → người sửa.
Nhánh C (đề xuất): model nền (RF-DETR pretrain Hydro) → người sửa.
Thước chính:
Giờ người / ảnh (sửa nháp).
R@10 / P trên gold khóa (chưa dùng train).
% ACCEPT / EDIT / DELETE.

Luật thắng ghi trước: C thắng nếu giờ người giảm ≥ 25 % và R@10 không giảm quá 0.03.
Công: 1 người × 1.5–2 ngày + GPU < 1 ngày (chỉ infer).
Đây là thí nghiệm rẻ nhất có thể phân xử được vì tính cả giờ người (ràng buộc 1 người).E9.4 — Có phá đề bài không?Có rủi ro bị coi là lệch slide 1, nhưng có thể trình bày để vẫn đạt:
Slide 1 yêu cầu “VLM finds items — boxes or points”.
→ Giữ zero-shot chạy đầy đủ ở cold start cho mọi lớp mới và như cổng chấm. Model nền chỉ là nguồn nháp bổ sung khi đã có dữ liệu cùng miền.
Cách trình bày an toàn:
“Stage 0 vẫn bắt đầu bằng zero-shot theo đúng slide 1. Khi lớp đã có dữ liệu pretrain (Hydro), hệ thống so sánh zero-shot với model nền trên gold và chọn nguồn tốt hơn theo luật thắng ghi trước. Zero-shot không bị bỏ, chỉ không còn là nguồn duy nhất.”
Rủi ro còn lại: Nếu trưởng dự án đọc cứng “VLM trước, model sau” thì B2 có thể bị từ chối. Giảm rủi ro bằng cách chạy thí nghiệm E9.3 trước và đưa số vào báo cáo.Tóm tắt khuyến nghị cuối Phần 2
Chọn (C) với điều kiện phải chạy thí nghiệm phân xử E9.3 trước khi lock.
Điểm yếu chính của Claude: chưa đo B2 trên miền LineVue thực địa (V3).
Giữ nguyên tinh thần 3 slide, chỉ nâng cấp nguồn nháp Stage 0 và cách nhãn tình trạng bề mặt cho phù hợp dữ liệu thực tế đã quan sát.