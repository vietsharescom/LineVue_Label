# LVL-EXP-002 — Qwen3-VL 2B / 4B zero-shot tìm vật theo từng lớp, chấm trên gold hydro_sim v1 (đã đóng băng)
ID: LVL-EXP-002 | Version: v1.0 | Status: APPROVED | Date: 2026-10-12
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001, SRS-CS-005, SRS-CS-008 (SL1-1, SL1-3, SL1-5) · LVL-FID-001 v2.0, LVL-FID-003 v2.0, LVL-FID-009 v1.0 · LVL-RPT-005 v1.0 bước E3 · PA-017 (gold = nhãn chuyên gia Hydro) · thay phần "theo lớp trên G-cân" của LVL-EXP-001
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): B0 `python` [make_frames.py](make_frames.py) `projects/hydro_sim` → `python scripts/run_exp.py LVL-EXP-002 -- python -m lvl.bench all --config experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/config.yaml` | Phần nặng: `runs/LVL-EXP-002/` (ngoài git)

> **Đây là SUY LUẬN (inference) zero-shot, KHÔNG train model nào.** Hydro CableInspect-AD = dự án mô phỏng `hydro_sim` (quyết định 15); 7 lớp coi như 7 lớp mới. Kết quả là **tái phân tích dữ liệu đã tiếp xúc ở Auto_Label, không phải holdout độc lập mới** (FID-009 §3.5). TEST **không mở**.

## 1. Mục tiêu
Trả lời slide 3 ô 2 (SL3-2) và slide 1 ô 3 / ô 5 **theo từng lớp**, trên **gold đã đóng băng** đúng luật 3 tập:
1. Qwen3-VL 2B / 4B chạy tại chỗ, zero-shot, tìm được từng lớp đến đâu? (SRS-P1-002)
2. Tốc độ / bộ nhớ trên RTX 2060 6 GB? (SRS-P1-003)
3. 4B có hơn 2B không — chọn model nháp cho ô 3 (quyết định 27)?

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
### 2.1 Quy trình
| Bước | Việc | GPU? | Ghi chú (V0 2026-10-12) |
|---|---|---|---|
| B0 | `make_frames.py`: `frames_gold_v1.txt` (289 khung gold), `frames_dev20.txt` (dev **từ TRAIN v3**, 15 khung lỗi khác nhóm + 5 sạch, không giao gold), chép G-579 | không | gold 289 · dev 20 |
| B3 | Hiệu chuẩn: dự đoán ĐÃ LƯU của 6 model trên G-579, đáp án cũ → lệch ≤ 0,2 điểm so số Auto_Label (FID-001 T1) | không | đã đạt ở EXP-001 (≤ 0,04) — chạy lại trong lượt `all` |
| B4 | Kiểm thang toạ độ (FID-001 T3) trên dev **mới**, mỗi model | có, ~1 phút / model | T3 không đạt → bỏ model đó |
| B5 | Qwen3-VL-**2B** (dùng lại 43 khung đã chạy ở EXP-001, cùng lời gọi → chạy **1.722 lượt**) rồi **4B** (**2.023 lượt**) | **có** | ước tính từ số đo thật: 2B 2,19 s / lượt ≈ **1,0 h** · 4B 3,39 s / lượt ≈ **1,9 h** · tổng ≈ **3 h** |
| B6 | Chấm theo lớp + gộp trên gold — **đọc gold qua `read_for_scoring`** (`score_mask.gold_box_gts`, FID-003 §3.5); bootstrap theo đơn vị | không | đường chấm đã chạy thử khô 2026-10-12 (đúng 7 lớp, 494 box gold) |

### 2.2 Gold (đã đóng băng — `projects/hydro_sim/gold/<lớp>/v1/`, GOLD_READY 7 lớp)
Nguồn: VAL của phép chia **v3** (FID-009 §3.5, `projects/hydro_sim/split/v3/`); cân như G-cân EXP-001: **≤ 60 khung / lớp rải theo lỗi + 60 khung sạch = 289 khung**, 7 lớp dùng chung tập khung; nhãn = **box chuyên gia Hydro** (M2, trùng CAL 3.864 / 3.864), `source = expert_labels_simulation`, `gold_role = decision`; người xem mẫu D4 = Andy (LVL-RPT-006 v1.1).

| Lớp | Box gold | Đơn vị lỗi ở VAL (v3) | Kết luận được? |
|---|---|---|---|
| spaced strand | 124 | 12 | có |
| long scratch | 119 | 4 | chỉ mô tả (< 5) |
| deposit | 73 | 6 | có |
| broken strand | 69 | 5 | có (tối thiểu) |
| welded strand | 54 | 3 | chỉ mô tả |
| crushed | 34 | 4 | chỉ mô tả |
| bent strand | 21 | 2 | chỉ mô tả |

### 2.3 Tiêu chí
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | B3 lệch ≤ 0,2 điểm (6 model đã lưu) **và** mỗi model chạy đủ 289 × 7 lượt; gold đọc qua `read_for_scoring` (hash ghi trong `metrics_*.json` → `gold_meta`) |
| C1 | Theo lớp | **Chỉ báo** P / R / F1 + KTC 95 % (bootstrap theo đơn vị); không quyết YES / NO (OPN-04); lớp < 5 đơn vị chỉ mô tả |
| C2 | 4B so 2B | Báo hiệu F1 từng lớp + gộp; không đặt ngưỡng |
| C4 | Chạy tại chỗ | VRAM đỉnh ≤ 5,5 GB · s / lượt trung vị ≤ 10 · không đọc được ≤ 5 % |
EXP **ĐẠT** khi C0 đạt. C1 / C2 / C4 ghi ở §5.

## 3. Cách chạy
Dòng `Chạy` ở đầu. `run_exp.py` từ chối nếu README chưa APPROVED; tự ghi `RUN_INFO.json` + `RUN_HISTORY.jsonl` + log riêng từng lượt (CA-010). Chạy nền; dở thì chạy lại, `_run_calls` bỏ lượt đã có. Chỉ chạy sau khi code đã commit (CA-007).

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chấm theo lớp trên G-cân (trộn val + test, PA-013 Q3). Không mở TEST (S8: một lần / bản model).
- Không train (Stage 2 = FID-007 chưa viết).
- Gold dùng nhãn chuyên gia Hydro (PA-017 A): so được với Auto_Label; ảnh hưởng của chuẩn gán lên số tuyệt đối ghi ở LVL-RPT-006.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Soạn theo phép chia v1 (Andy #173 / #176) — không chạy, đã thay |
| v0.2 | 2026-10-12 | Viết lại theo gold đóng băng (Andy #219 "dùng A", CT-016): gold 289 khung / 494 box, dev từ TRAIN v3, chấm qua `read_for_scoring`, ước tính GPU ≈ 3 h. Tệp cũ `frames_val_v03.txt` (phép chia v1) còn trong thư mục — chờ Andy cho xoá |
| v1.0 | 2026-10-12 | **APPROVED** — Andy #220 "duyệt EXP-002". Nội dung như v0.2. Đã xoá `frames_val_v03.txt` (Andy cho xoá, 2026-10-12) |
