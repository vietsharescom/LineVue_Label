# LVL-EXP-002 — Qwen3-VL 2B / 4B zero-shot tìm vật theo từng lớp, chấm trên VAL (gold) của phép chia hydro_sim v0.3-LVL
ID: LVL-EXP-002 | Version: v0.1 | Status: DRAFT | Date: 2026-10-11
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001, SRS-CS-005, SRS-CS-008 (SL1-1, SL1-3, SL1-5) · LVL-FID-001 v2.0, LVL-FID-009 v1.0 · thay phần "theo lớp trên G-cân" của LVL-EXP-001 (G-cân bỏ, PA-013 Q3) · CT-012
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): B0 `python` [make_frames.py](make_frames.py) `projects/hydro_sim/split/v1/split_assignment.csv` → `python scripts/run_exp.py LVL-EXP-002 -- python -m lvl.bench all --config experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/config.yaml` | Phần nặng: `runs/LVL-EXP-002/` (ngoài git)

> ⚠️ **BẢN NHÁP CŨ — KHÔNG CHẠY.** Soạn theo phép chia hydro_sim **v1** (đã thay bằng v3, RPT-005 E0); `frames_val_v03.txt` / `frames_dev20.txt` là của v1. Sẽ viết lại theo gold đóng băng (CT-016, sau PA-017), rồi Andy duyệt.

> **Đây là SUY LUẬN (inference) zero-shot, KHÔNG train model nào.** Hydro CableInspect-AD chỉ là dự án mô phỏng (quyết định 15); 7 lớp coi như 7 lớp mới. Kết quả là **tái phân tích dữ liệu đã tiếp xúc ở Auto_Label, không phải holdout độc lập mới** (FID-009 §3.5). TEST v0.3-LVL **không mở** ở EXP này.

## 1. Mục tiêu
Trả lời slide 3 ô 2 (SL3-2) và ô 3 / ô 5 slide 1 **theo từng lớp**, trên gold đúng luật 3 tập (FID-009 v1.0):
1. Qwen3-VL 2B / 4B chạy tại chỗ, zero-shot, tìm được từng lớp đến đâu trên **VAL v0.3-LVL** (390 khung, cân lớp, đơn vị không rò)? (SRS-P1-002)
2. Tốc độ / bộ nhớ trên RTX 2060 6 GB? (SRS-P1-003)
3. 4B có hơn 2B không — đáng chạy model lớn hơn tại chỗ? (chọn model cho ô 3, quyết định 27)

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy)
### 2.1 Quy trình
| Bước | Việc | GPU? | Ghi chú |
|---|---|---|---|
| B0 | `make_frames.py`: VAL 390 khung, dev 20 khung **mới từ TRAIN** (dev cũ của EXP-001 có 4 khung rơi vào VAL, 2 vào TEST), chép G-579 | không | V0 2026-10-11: VAL 390 · dev 20 (25 đơn vị) |
| B3 | Hiệu chuẩn thang: dự đoán ĐÃ LƯU (GPT-6, GPT-4o, Qwen2.5, InternVL, RF-DETR, YOLO) trên G-579 đáp án cũ → khớp Auto_Label ± 0,2 điểm | không | Chỉ chấm, không chạy model trên G-579 |
| B4 | Kiểm thang toạ độ (FID-001 T3) trên dev mới, mỗi model | có, ~1 phút | T3 không đạt → bỏ model đó |
| B5 | Chạy 2B rồi 4B: 390 khung × 7 lớp = 2.730 lượt / model; 2B dùng lại 89 khung đã chạy ở EXP-001 (cùng lời gọi) → còn 2.107 lượt | **có** | Ước tính (V0 từ `runs/`): 2B 2,2 s/lượt ≈ 1,3 h; 4B 3,4 s/lượt ≈ 2,6 h; tổng ≈ 4 h |
| B6 | Chấm theo lớp + gộp trên VAL v0.3-LVL (FID-001 §3.4, bootstrap theo đơn vị) | không | |

### 2.2 Dữ liệu
VAL v0.3-LVL = gold (`gold_role = decision`), 390 khung; số đơn vị theo lớp (V0 `split_report.json`): bent 3 · broken 3 · crushed 5 · deposit 7 · long scratch 4 · spaced 11 · welded 4. **5 / 7 lớp < 5 đơn vị → chỉ mô tả, không kết luận** (Andy #70, S7).

### 2.3 Tiêu chí
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | B3 lệch ≤ 0,2 điểm với 6 model đã lưu **và** mỗi model chạy đủ 390 × 7 lượt; kiểm rò FID-009 = 0 |
| C1 | Theo lớp trên VAL | **Chỉ báo** P / R / F1 + KTC 95 % (đơn vị); không quyết YES / NO (OPN-04) |
| C2 | 4B so 2B | Báo hiệu F1 từng lớp + gộp; không đặt ngưỡng |
| C4 | Chạy tại chỗ | VRAM đỉnh ≤ 5,5 GB · s/lượt trung vị ≤ 10 · không đọc được ≤ 5 % |
EXP **ĐẠT** khi C0 đạt. C1–C4 ghi ở §5.

## 3. Cách chạy
Dòng `Chạy` ở đầu. `run_exp.py` từ chối nếu README chưa APPROVED; tự ghi `RUN_INFO.json` (commit, git_dirty). Chạy nền; dở dang thì chạy lại tiếp từ chỗ dừng (`_run_calls` bỏ lượt đã có).

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chạy lại trên G-cân: trộn val + test v0.2 (PA-013 Q3). Không chạy trên TEST v0.3-LVL: TEST mở một lần / bản model (S8), chưa tới lúc.
- Không train: Stage 2 (FID-007) chưa viết; EXP này chỉ chọn model nháp ô 3.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Soạn kế hoạch — Andy #173 "chạy dự án đi", #176 "báo cáo kế hoạch … sử dụng gpu thế nào mục đích gì" |
