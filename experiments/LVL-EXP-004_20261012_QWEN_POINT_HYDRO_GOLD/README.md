# LVL-EXP-004 — Qwen3-VL 2B / 4B trả ĐIỂM (point) theo lớp trên hydro_sim gold v1 — so với box (EXP-002)
ID: LVL-EXP-004 | Version: v1.1 | Status: DONE | Date: 2026-10-12
Truy vết: SRS-CS-005 (SL1-3 *"VLM finds items — Boxes or points"*) · SRS-P1-002…004 (SL3-2) · LVL-FID-001 v2.0 §3.4 (điểm = box w = h = 0, trúng = điểm nằm trong box gold cùng lớp) · **Andy #268 "box và point là hai yêu cầu trong scope … tôi xác nhận là có, vậy thử ngay"** (quyết định của Andy, không chờ OPN-09) · cùng dữ liệu / model / cách chấm với [LVL-EXP-002](../LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/README.md)
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): **B4 chạy thử** `python scripts/run_exp.py LVL-EXP-004 -- python -m lvl.bench coordcheck --model <qwen3vl_2b|qwen3vl_4b> --config experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/config.yaml` → **chính thức** `… -m lvl.bench all --config …` (sau commit, CA-007) | Phần nặng: `runs/LVL-EXP-004/` (ngoài git)

> Suy luận zero-shot, KHÔNG train. **Chỉ khác EXP-002 ở câu hỏi:** xin `point_2d` (một điểm trên mỗi vật) thay vì `bbox_2d`. Ảnh, gold v1, 7 lớp, 2 model, luật ghép, bootstrap giữ nguyên → so **điểm vs box** trên cùng dữ liệu.

## 0. Tóm tắt (bổ sung #956, QĐ 57 — lấy từ §5)
| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Recall điểm **61,5 / 69,4 %** (2B / 4B) > box 42,7 / 36,2 %; F1 điểm 26,0 / 21,4 < box 33,3 / 30,5 (điểm thừa nhiều) — §5 C2 |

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
**Xong cả 2 model (V0, `results/metrics_*.json`; lượt kết thúc 2026-10-13 02:21 UTC, mã thoát 0).** **4B** gộp: F1 **21,4** [11,8–25,8] · P 12,6 · **R 69,4** (box EXP-002: 30,5 · 26,3 · 36,2) · đúng / thừa / sót 343 / 2.372 / 151 · không đọc được **0,8 %** (C4 ĐẠT) · 2,65 s / lượt · 3.576 MB · **65 câu trả lời lặp ≥ 6 điểm chiếm 1.169 / 2.715 điểm (43 %)** → nguồn điểm thừa chính của 4B; Recall theo lớp: broken 52,2 · crushed 64,7 · deposit 58,9 · welded 85,2 (P 76,7) · spaced 16,1 · long scratch 12,6 · bent 42,9. **2B:** 2B gộp: F1 **26,0** [13,9–31,4] · P 16,5 · **R 61,5** (box EXP-002: 33,3 · 27,3 · 42,7) · đúng / thừa / sót 304 / 1.540 / 190 · **không đọc được 18,2 %** (> 5 %, C4 KHÔNG ĐẠT cho 2B) · 1.635 / 2.023 lượt trả đúng 1 điểm. Recall theo lớp tăng mạnh: bent 4,8 → 57,1 · crushed 26,5 → 58,8 · welded 31,5 → 92,6. Hình: [fig_exp004.py](fig_exp004.py)

![Điểm vs box](figs/fig1_point_vs_box.png)
![Ví dụ điểm trên gold](figs/fig2_point_examples.png)
![Số điểm mỗi câu trả lời](figs/fig3_points_per_answer.png)
![Cách chấm điểm + phép tính](figs/fig4_evaluation.png)

**Báo cáo Word (Andy #317):** [report_v1.1.docx](report_v1.1.docx) (sinh lại 2026-10-16 cho khớp README v1.1 — Andy #437; bản cũ: `report_v1.0.docx` (đã xoá 2026-10-16 Andy #445 — git `3bbc7ec`)) — 6 trang, theo 3 câu hỏi mục đích, 4 hình ([make_report.py](make_report.py)).

## 5. Kết luận
| Tiêu chí | Kết quả (V0, `results/metrics_*.json`) |
|---|---|
| C0 hợp lệ | **ĐẠT** — 2.023 / 2.023 lượt mỗi model, gold qua `read_for_scoring`; T3: 4B đạt, 2B ngoại lệ thang 0–1000 theo Andy #269 "chạy a" |
| C1 theo lớp | chỉ mô tả (1–5 nhóm đơn vị / lớp) — bảng theo lớp trong báo cáo Word |
| C2 điểm vs box | Recall điểm **61,5 / 69,4 %** (2B / 4B) > box 42,7 / 36,2 %; F1 điểm 26,0 / 21,4 < box 33,3 / 30,5 (điểm thừa nhiều); luật điểm dễ hơn box |
| C4 chạy tại chỗ | **4B ĐẠT** (0,8 % không đọc được · 2,6 s / lượt · 3.576 MB). **2B KHÔNG ĐẠT** ngưỡng không đọc được ≤ 5 %: **18,2 %** (368 / 2.023 lượt — lặp chuỗi điểm), 1,9 s / lượt · 4.436 MB |

**EXP ĐẠT** (C0). Điểm tìm được nhiều lỗi hơn box nhưng thừa nhiều và 2B hỏng nhiều → dùng ở EXP-008 (điểm → SAM 3) và RPT-008.

## 6. Đánh giá, bài học
- Sổ sách: kết quả + báo cáo Word xong 2026-10-12 nhưng README chưa chuyển DONE tới 2026-10-13 (Andy #352) — sót của Claude.
- Điểm Qwen → SAM 3 đo ở EXP-008 (20 khung DEV): điểm đúng chỗ nhưng SAM 3 cho mask cả sợi cáp — xem LVL-RPT-008.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-13 | **DONE** — §5 / §6 điền (Andy #352: sổ sách); C4 2B không đạt (18,2 % không đọc được) |
| v1.0 | 2026-10-12 | **APPROVED** theo Andy #268 ("thử ngay"): kế hoạch + tiêu chí như trên; chạy thử DEV trước, chính thức sau commit |
