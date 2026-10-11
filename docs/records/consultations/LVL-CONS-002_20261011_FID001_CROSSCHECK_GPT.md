# LVL-CONS-002 — Cross-check LVL-FID-001 v1.0 (GPT): rủi ro phương pháp đo
ID: LVL-CONS-002 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-001 v1.0 → v1.2, LVL-EXP-001 v1.0 · SRS-CS-002…004, SRS-P1-002…004 · quyết định 17
Nguồn được hỏi: GPT (Andy hỏi ngoài, 2026-10-11) — nguyên văn ở `LVL-CONS-002/gpt.md` (chép y nguyên từ `docs/records/Andy_Note/GPT.md`)

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-001 v1.0 cho GPT (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 FID-001 còn sót gì / rủi ro gì?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| P0-1 | GPT | Chọn ngưỡng điểm tốt nhất ngay trên gold → F1 lạc quan | **Đúng về nguyên tắc (V1 đọc FID §3.4)**, giới hạn: (a) Qwen không có điểm tin cậy → không quét, không bị ảnh hưởng; (b) chỉ GPT-6 / GPT-4o / RF-DETR / YOLO được lợi → so "Qwen ngang GPT" (C3) đang **thiên vị GPT**, tức thận trọng với Qwen; (c) giữ cách cũ là bắt buộc để hiệu chuẩn T1 với số Auto_Label | Nhận một phần: **thêm** F1 chọn ngưỡng chéo 2 nửa theo đơn vị độc lập (chọn trên nửa A, chấm nửa B, đổi vai) làm số phụ; số chính đổi hay không → Andy | FID-001 v1.2 §3.4 (chờ Andy) |
| P0-2 | GPT | T5 cấm đọc test nhưng Q7 cho dùng test → mâu thuẫn | **Đúng (V0 đọc FID)** — Claude quên sửa T5 khi Andy duyệt Q7 | Nhận | FID-001 v1.2 T5 (đã sửa) |
| P0-3 | GPT | Luật kết luận theo số box (R2 < 20 box) sai với bootstrap theo đơn vị độc lập | **Đúng (V1)**: bent strand G-579 có 10 box nhưng **1** đơn vị → bootstrap theo 1 cụm cho KTC độ rộng 0, trông "chắc" nhưng vô nghĩa | Nhận | FID-001 v1.2 R2: báo box / khung / đơn vị; quy tắc theo số đơn vị (số tối thiểu → Andy) |
| P1-4 | GPT | Đặc tả Hungarian chưa chặt (cặp dưới ngưỡng, nhiều nháp cho 1 gold) | **Đúng và là LỖI CODE (V0)**: `score.match` cực đại tổng IoU trên cả cặp dưới ngưỡng → ví dụ IoU [[0,30; 0,29], [0,35; 0,30]] ra 1 TP thay vì 2. Auto_Label `geometry.match_matrix` ưu tiên số cặp hợp lệ trước | Nhận | `src/lvl/score.py` sửa + test `test_match_maximizes_valid_pairs`; T1 chạy lại vẫn đạt (RF-DETR 78,47 → 78,54) |
| P1-5 | GPT | T3 (IoU trung vị ≥ 0,3) yếu; cần test parser: toạ độ âm, vượt biên, box rỗng, đổi thang | **Đúng một phần (V0)**: parser đã cắt biên + bỏ box rỗng nhưng **chưa có test**; tỉ lệ không đọc được đã ghi (`unparsed`) | Nhận | test parser + báo tỉ lệ box hợp lệ |
| §4 | GPT | `project.yaml` kiểm trùng tên lớp, prompt rỗng, đường dẫn | **Đúng (V0)**: `project.py` trong FID §3.3 **chưa viết** — lớp đang khai trực tiếp trong `config.yaml` | Nhận | `src/lvl/project.py` kiểm hợp lệ |
| §4 | GPT | Ghi model ID, revision, thư viện, lượng tử thực tế | **Đúng một phần**: RUN_INFO có Python / GPU / commit; **thiếu** revision snapshot HF + bản transformers / torch | Nhận | ghi vào `metrics_<model>.json` perf |
| §4 | GPT | Kiểm NMS gộp khớp phương pháp cũ | **Đã kiểm (V0)**: T1 tái lập 6 / 6 model lệch ≤ 0,04 điểm với NMS 0,5 không theo lớp | Không cần thêm | — |
| §4 | GPT | Licence từng checkpoint | Đã có: Qwen3-VL Apache-2.0 (LVL-REF-001); Qwen2.5-VL-3B chỉ dùng dự đoán đã lưu (FID Q4) | Không cần thêm | — |
| §2, §5 | GPT | Nên giữ: lõi tách Hydro, phân biệt zero-shot / có train, không tự quyết good enough, T1–T6 | Khớp FID v1.1 | — | — |

## 3. Kết luận + việc
- GPT: **phần lớn ý đúng**, 1 ý phát hiện **lỗi code thật** (Hungarian) — đã sửa; 1 mâu thuẫn văn bản (T5) — đã sửa.
- FID-001 **v1.2**: T5, R2 theo đơn vị độc lập, Hungarian đặc tả chặt, test parser, `project.py`, revision model, số phụ chọn ngưỡng chéo.
- Chờ Andy: (1) số chính là ngưỡng tốt nhất (giữ thang cũ) hay ngưỡng chọn chéo; (2) số đơn vị độc lập tối thiểu để kết luận một lớp.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **Bỏ hẳn cách chọn ngưỡng tốt nhất**: không bỏ được — cần nó để tái lập số Auto_Label (T1) và so cùng thang; thay vào đó báo thêm số chọn chéo.
- **Tự đặt ngưỡng thống kê mới**: GPT cũng khuyên không tự đặt; số tối thiểu để Andy quyết.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "yêu cầu claude đọc phần ý kiến cross check cho tôi biết còn sót gì. docs/records/Andy_Note/GPT.md" (#69, quyết định 17) |
