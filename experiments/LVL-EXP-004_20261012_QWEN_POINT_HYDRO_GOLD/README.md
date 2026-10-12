# LVL-EXP-004 — Qwen3-VL 2B / 4B trả ĐIỂM (point) theo lớp trên hydro_sim gold v1 — so với box (EXP-002)
ID: LVL-EXP-004 | Version: v1.0 | Status: APPROVED | Date: 2026-10-12
Truy vết: SRS-CS-005 (SL1-3 *"VLM finds items — Boxes or points"*) · SRS-P1-002…004 (SL3-2) · LVL-FID-001 v2.0 §3.4 (điểm = box w = h = 0, trúng = điểm nằm trong box gold cùng lớp) · **Andy #268 "box và point là hai yêu cầu trong scope … tôi xác nhận là có, vậy thử ngay"** (quyết định của Andy, không chờ OPN-09) · cùng dữ liệu / model / cách chấm với [LVL-EXP-002](../LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/README.md)
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): **B4 chạy thử** `python scripts/run_exp.py LVL-EXP-004 -- python -m lvl.bench coordcheck --model <qwen3vl_2b|qwen3vl_4b> --config experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/config.yaml` → **chính thức** `… -m lvl.bench all --config …` (sau commit, CA-007) | Phần nặng: `runs/LVL-EXP-004/` (ngoài git)

> Suy luận zero-shot, KHÔNG train. **Chỉ khác EXP-002 ở câu hỏi:** xin `point_2d` (một điểm trên mỗi vật) thay vì `bbox_2d`. Ảnh, gold v1, 7 lớp, 2 model, luật ghép, bootstrap giữ nguyên → so **điểm vs box** trên cùng dữ liệu.

## 1. Mục tiêu
1. Qwen3-VL 2B / 4B **có trả được điểm** không (đọc được, đúng thang toạ độ)?
2. Điểm tìm lỗi tốt đến đâu theo lớp (P / R / F1, điểm trúng = nằm trong box gold cùng lớp)?
3. **Điểm hay box tốt hơn**, nhất là lớp dài / mảnh (long scratch, spaced, bent — box F1 ≤ 2 ở EXP-002)?

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Bước | Việc | GPU |
|---|---|---|
| B4 chạy thử | 20 khung DEV (TRAIN, không giao gold) × lớp có trên khung: model trả điểm đọc được không, chọn thang toạ độ (T3: điểm trúng box chuyên gia) | vài phút / model |
| B3 | Kiểm bộ chấm (như EXP-002) | không |
| B5–B6 | Nếu T3 đạt: 289 khung gold × 7 lớp × 2 model → chấm điểm-trong-box | ~3 h (ước tính từ EXP-002: 2,3 / 3,2 s / lượt) |

| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | T3 đạt trên DEV; đủ 289 × 7 lượt / model; gold qua `read_for_scoring` |
| C1 | Theo lớp | chỉ báo P / R / F1 + KTC (lớp < 5 nhóm → chỉ mô tả) |
| C2 | Điểm vs box | báo F1 điểm (EXP-004) cạnh F1 box (EXP-002), cùng gold, cùng model — không đặt ngưỡng |
| C4 | Chạy tại chỗ | như EXP-002 (≤ 5,5 GB · ≤ 10 s / lượt · không đọc được ≤ 5 %) |
Lưu ý so sánh: điểm trúng chỉ cần **nằm trong** box gold, box trúng cần IoU ≥ 0,3 → luật điểm dễ hơn; báo rõ khi so.

## 3. Cách chạy
Dòng `Chạy` ở đầu. `run_exp.py` ghi RUN_INFO + log riêng từng lượt. Code: `vlm_run.parse` đọc `point_2d` → box w = h = 0; `score._hit` chấm điểm-trong-box (test `test_parser_points`, `test_point_type_inside_box`).

## 4. Kết quả
### 4.1 B4 chạy thử 20 khung DEV (2026-10-12, log `stdout_20261012T182537Z.log` · `…182943Z.log`, V0 `results/coord_check_*.json`)
| | 2B | 4B |
|---|---|---|
| Trả điểm `point_2d` đọc được | có (15 / 19 lượt) | có (19 / 19) |
| Điểm trúng box chuyên gia theo thang **0–1000** / pixel thu nhỏ / pixel gốc | **11** / 0 / 4 (trên 20) | **14** / 0 / 4 |
| So box (EXP-002, cùng 20 khung, thang 0–1000) | 5 / 20 | 5 / 20 |
| T3 (cách tốt nhất ≥ 3 × cách thứ hai) | **KHÔNG ĐẠT theo luật** (11 < 3 × 4) | ĐẠT (14 ≥ 12) |
| Không đọc được | **4 / 19** — model lặp chuỗi điểm thẳng hàng (vd 30+ điểm cho spaced) tới khi bị cắt ở 512 token | 0 |
- Đọc: cả hai model **trả được điểm**, thang 0–1000 rõ ràng đúng (pixel thu nhỏ 0 trúng; "pixel gốc" 4 trúng là trùng hợp — điểm 0–1000 rơi vào vùng pixel trên ảnh 1920×1080). Luật T3 viết cho box nên phạt 2B. Điểm trúng nhiều hơn box trên DEV nhưng **luật điểm dễ hơn** (chỉ cần nằm trong box) và DEV không dùng kết luận.
- **Quyết định Andy #269 "chạy a" (2026-10-12):** chấp nhận thang **0–1000 cho 2B** như ngoại lệ T3 (luật T3 viết cho box), chạy cả 2B và 4B. Code: `bench all --t3-accept qwen3vl_2b=rel1000 --andy-ok "chạy a"` → `coord_check_qwen3vl_2b.json` giữ kết quả luật gốc (`t3_rule`) + ghi ngoại lệ (`t3_override`); test `test_t3_accept_andy_exception`. Tỉ lệ không đọc được của 2B báo đúng số đo trên gold (C4 ≤ 5 %).
- Lệnh chính thức: `python scripts/run_exp.py LVL-EXP-004 -- python -m lvl.bench all --config experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/config.yaml --t3-accept qwen3vl_2b=rel1000 --andy-ok "chạy a"` (sau commit, CA-007).

### 4.2 Chính thức trên gold v1
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
(chưa chạy)

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-12 | **APPROVED** theo Andy #268 ("thử ngay"): kế hoạch + tiêu chí như trên; chạy thử DEV trước, chính thức sau commit |
