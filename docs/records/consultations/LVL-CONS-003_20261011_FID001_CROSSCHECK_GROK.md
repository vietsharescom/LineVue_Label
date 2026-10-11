# LVL-CONS-003 — Cross-check LVL-FID-001 v1.1 (Grok)
ID: LVL-CONS-003 | Version: v1.0 | Status: DONE | Date: 2026-10-11
Liên quan: LVL-FID-001 v1.1 → v1.2, LVL-EXP-001 v1.1 · SL1-1, SL1-3, SL1-5, SL3-2 · quyết định 16, 17 · LVL-CONS-001, LVL-CONS-002
Nguồn được hỏi: Grok (Andy hỏi ngoài, 2026-10-11) — nguyên văn ở `LVL-CONS-003/grok.md` (chép y nguyên từ `docs/records/Andy_Note/GROK.md`)

## 1. Câu hỏi (dán nguyên phần này cho AI / dev)
**Bối cảnh + bằng chứng:** Andy gửi LVL-FID-001 v1.1 cho Grok (câu hỏi không do Claude soạn — ngoại lệ C2).

**Câu hỏi:**
- Q1 FID-001 còn sót gì?

## 2. Bảng đối chiếu (Claude điền — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 2.1 | Grok | FID bám đúng SL1-1/3/5, SL3-2; không vi phạm yêu cầu nào; phạm vi không đụng SAM 3 / Stage 2 / CVAT | Khớp FID v1.1 + LVL-CONS-001 | — | — |
| 2.3a | Grok | Lấy **F1 @ IoU 0,5 làm số chính** khi so với model có train | **Không nhận**: trái quyết định Andy #70 (số chính giữ thang cũ IoU 0,3 để so với Auto_Label); 0,5 / 0,7 **đã báo** (fig4) | Không | — |
| 2.3c | Grok | Không kết luận lớp < 20–25 box | **Không nhận**: đơn vị đúng là **đơn vị độc lập**, không phải box (LVL-CONS-002 P0-3); Andy đã chốt ≥ 5 đơn vị (#70) | Không | — |
| 2.4 | Grok | Tách **2 bảng**: zero-shot vs model có train (mốc); không xếp hạng chung | **Đúng (V0 xem hình nháp fig2)**: hình nháp xếp chung một cột, chỉ phân màu | Nhận | `figs.fig2` 2 nhóm; README §4 hai bảng |
| 2.5a | Grok | Test cho `type: point` | **Đúng — LỖI THIẾU CODE (V0 đọc `score.py`)**: FID §3.4 có luật "điểm rơi trong box gold", code **chưa có** nhánh điểm | Nhận | `score.match` nhánh điểm + test |
| 2.5b | Grok | Test gold ∩ dev phải fail | **Đúng (V0)**: `prepare_data.py` có `assert`, nhưng chưa có kiểm tra chung trong lõi (`project.py` chưa viết — trùng LVL-CONS-002 §4) | Nhận | `src/lvl/project.py` + test |
| 2.2 | Grok | `type: box` là giả định tạm (OPN-09); anchors để trống, sau few-shot phải mở rộng | Đúng, đã ghi OPN-09 trong FID §3.2 | — | — |
| 3 | Grok | 4B có thể không vừa 6 GB → phương án chỉ 2B | Hợp lý; 4B dùng 4-bit nf4 (FID); đo VRAM đỉnh trong lượt chạy | — | ghi khi có số |
| 4 | Grok | Mẫu `project.yaml` cho LineVue | Đúng, rẻ; FID §3.5 mô tả nhưng chưa có tệp mẫu | Nhận | mẫu trong FID §3.5 |
| — | **Claude tự kiểm** | Bảng module FID §3.3 (`data/coco.py`, `vlm/base.py`, `evaluate/score.py`, `bench/run.py`…) **khác code thật** (`data.py`, `score.py`, `stored.py`, `vlm_run.py`, `bench.py`, `figs.py`) | V0 so tên tệp | Sửa FID | FID-001 v1.2 §3.3 |

## 3. Kết luận + việc
- Grok: **đánh giá tích cực, phần lớn xác nhận**; 4 ý nhận (2 bảng, nhánh điểm, `project.py` kiểm gold ∩ dev, mẫu `project.yaml`), 2 ý không nhận (F1 @ 0,5 làm số chính; luật theo box).
- Gộp với LVL-CONS-002 → **FID-001 v1.2**.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- **F1 @ IoU 0,5 làm số chính**: Andy chốt giữ thang cũ (IoU 0,3) để so với Auto_Label; 0,5 và 0,7 luôn được báo kèm.
- **Ngưỡng theo số box (< 20–25)**: box của cùng một lỗi vật lý không độc lập; dùng số đơn vị độc lập (Andy: ≥ 5).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-11 | Đối chiếu xong — Andy: "yêu cầu claude đọc phần ý kiến cross check cho tôi biết còn sót gì. docs/records/Andy_Note/GROK.md" (#71, quyết định 17) |
