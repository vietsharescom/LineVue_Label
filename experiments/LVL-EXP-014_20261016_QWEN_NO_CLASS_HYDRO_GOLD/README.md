# LVL-EXP-014 — Qwen3-VL 2B / 4B tìm lỗi KHÔNG CHIA LỚP (box + point) trên hydro_sim gold v1
ID: LVL-EXP-014 | Version: v1.1 | Status: DONE | Date: 2026-10-16
Truy vết: SRS-P1-002 (SL3-2 *"evaluate open Qwen-family VLMs locally"*) · SRS-CS-005 (SL1-3 *"VLM finds items — Boxes or points"*) · nguồn [20261016_andy_khong_lop.md](../../docs/records/source/20261016_andy_khong_lop.md) · **Andy #457 "bay giờ cho chạy qwen 2b và 4b trên hydro sim" + "không chia lớp"** (= duyệt chạy) · so với LVL-EXP-002 (box theo lớp), LVL-EXP-004 (point theo lớp)
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONIOENCODING='utf-8'`): thử khô `python experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/exp014.py --limit 3` → chính thức `python scripts/run_exp.py LVL-EXP-014 -- python experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/exp014.py` ([exp014.py](exp014.py), [config.yaml](config.yaml)) | Phần nặng: `runs/LVL-EXP-014/` (ngoài git)

> Suy luận zero-shot, KHÔNG train. **Chỉ khác EXP-002 / EXP-004 ở câu hỏi:** hỏi **1 lần / khung** "defect on the cable" thay vì 7 lần, mỗi lần một lớp; chấm **không xét lớp** (mọi nhãn gold = "defect"). Ảnh, gold v1, 2 model, khuôn câu hỏi, cách đọc toạ độ, luật ghép giữ nguyên.

## 0. Tóm tắt (bổ sung #956, QĐ 57 — lấy từ §5)
| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Không lớp: **2B point P 0,66 · R 0,38 · F1 0,49**; point > box cả 2 model; hỏi 1 lần precision 0,60–0,66 vs 0,13–0,17 khi hỏi 7 lần — §5 |

## 1. Mục tiêu
Andy (#455): *"khách hàng đầu tiên chưa biết gì thì không có class"* — trước khi khai lớp, VLM tìm được lỗi đến đâu?
1. Qwen3-VL 2B / 4B hỏi **không lớp** tìm được bao nhiêu lỗi trên gold hydro_sim (P / R / F1), bằng **box** và **point**?
2. So với **cùng model hỏi theo lớp** (EXP-002 / 004, số gộp không xét lớp): hỏi 1 lần chung tốt hơn hay kém hơn hỏi 7 lần?
3. Số GPT-6 Astra cũ (F1 0,74 trên G-579 Hydro gốc, Auto_Label) **chỉ tham khảo** — khác tập ảnh (20 / 289 khung trùng), ngưỡng chọn trên tập chấm (Andy #457: "đồng ý kết quả hydro gốc tham khảo"). GPT **không chạy** ở EXP này.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Bước | Làm gì | Ước |
|---|---|---|
| B0 | Kiểm CPU (2026-10-16, V0): config hợp lệ (1 lớp, 289 gold, 20 dev, không giao); gold đóng băng đọc qua `read_for_scoring` = **289 khung / 494 box**; câu hỏi đúng khuôn | xong |
| B1 thử khô | `--limit 3`: 3 lượt / model / dạng → đọc được JSON, đúng thang toạ độ | ~5 phút |
| B2 chính thức | 289 khung × 1 câu × 2 dạng × 2 model = **1.156 lượt** | ~1 giờ (V3, ước từ 1,9–3,2 s / lượt EXP-002 / 004) |
| B3 chấm | không xét lớp: box IoU ≥ 0,3 (báo kèm 0,5 / 0,7); point nằm trong box gold; ghép 1–1 Hungarian; KTC bootstrap theo lỗi vật lý | trong B2 |

- **Thang toạ độ:** chép `coord_check_<model>.json` của EXP-002 (box) / EXP-004 (point) — cùng model, cùng dạng `bbox_2d` / `point_2d`, đều `rel1000` (V0). Không chạy lại B4 trên DEV (DEV có nhãn theo lớp, không hỏi "defect").
- **Chạy sau chuỗi GPU EXP-012 → EXP-013** (không chạy song song: GPU 6 GB).

| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | đủ 289 lượt / model / dạng; gold 494 box qua `read_for_scoring`; thang toạ độ từ EXP nguồn |
| C1 | Báo cáo | P / R / F1 không xét lớp + KTC, box + point, 2B + 4B; đặt cạnh số gộp EXP-002 / 004 — **không đặt ngưỡng** (đo mô tả) |
Lưu ý so sánh: số "gộp" EXP-002 / 004 = hợp nháp 7 lần hỏi theo lớp rồi bỏ lớp (+ NMS 0,5); EXP-014 = 1 lần hỏi chung, cùng cách chấm gộp.

## 3. Cách chạy
Dòng `Chạy` ở đầu. `exp014.py` gọi `lvl.vlm_run.run` / `score` cho từng dạng (box, point) với `class_prompts = {defect: "defect on the cable"}`; kết quả `results/metrics_<box|point>_<model>.json`, thang toạ độ đã dùng `results/coord_check_<box|point>_<model>.json` (có `copied_from`).

## 4. Kết quả
**Chạy** (chuỗi nền, log `runs/LVL-EXP-014/chain.log`): chờ EXP-013 xong 20:46 → thử khô `--limit 3` mã 0 (20:48) → chính thức `run_exp.py` 2026-10-17 00:48 → 01:45 UTC, **mã 0** ([RUN_INFO.json](RUN_INFO.json)). Đủ 289 lượt / model / dạng; gold 494 box qua `read_for_scoring` (C0 ĐẠT). Số: `results/metrics_<box|point>_<model>.json` (V0); so với số gộp `metrics_<model>.json` của EXP-002 (box) / EXP-004 (point).

![Không lớp vs theo lớp](figs/fig1_no_class.png)

| Model · dạng | **Không lớp** P / R / F1 (KTC 95 % F1) | đúng / sai / sót | Theo lớp, gộp (EXP-002 / 004) P / R / F1 |
|---|---|---|---|
| 2B box | 0,41 / 0,27 / **0,33** (0,17–0,40) | 133 / 188 / 361 | 0,27 / 0,43 / 0,33 |
| 4B box | 0,36 / 0,22 / **0,28** (0,16–0,39) | 110 / 194 / 384 | 0,26 / 0,36 / 0,31 |
| 2B point | 0,66 / 0,38 / **0,49** (0,38–0,58) | 189 / 96 / 305 | 0,17 / 0,62 / 0,26 |
| 4B point | 0,60 / 0,38 / **0,46** (0,36–0,56) | 187 / 126 / 307 | 0,13 / 0,69 / 0,21 |

Câu trả lời không đọc được (nội bộ, C0): 2B box 11 / 289 · 2B point 21 / 289 · 4B 0.

## 5. Kết luận
**ĐẠT** (C0, C1 — đo mô tả, không ngưỡng).
1. Hỏi **không lớp**, **point hơn box ở cả 3 chỉ số** với cả 2B và 4B; tốt nhất **2B point: P 0,66 · R 0,38 · F1 0,49**.
2. So với hỏi 7 lần theo lớp (cùng cách chấm bỏ lớp): hỏi 1 lần **precision cao hơn hẳn** (point 0,60–0,66 vs 0,13–0,17), recall thấp hơn; F1 point **gần gấp đôi** (0,46–0,49 vs 0,21–0,26), F1 box ngang (KTC chồng nhau).
3. 2B ≈ 4B (2B nhỉnh F1 cả 2 dạng, KTC chồng nhau).
4. GPT-6 Astra cũ F1 0,74 (G-579 Hydro gốc) **chỉ tham khảo** — khác tập ảnh, ngưỡng lạc quan.

## 6. Đánh giá, bài học
- Precision point không lớp (0,60–0,66) **vượt mức hoà vốn ≈ 0,5** — lần đầu một đầu ra zero-shot của Qwen trên hydro_sim qua mức này; nhưng nháp **không có lớp** → người vẫn phải đặt lớp, và recall chỉ ~0,38 (sót ~60 %).
- Hỏi theo lớp sinh nhiều nháp sai vì Qwen trả lời cả khi lớp vắng (EXP-002 / 004); hỏi chung "defect" giảm hẳn nháp sai.
- Gợi ý (chưa đo): dùng point không lớp làm bước "tìm chỗ có lỗi" trước, rồi mới hỏi lớp / đưa SAM 3 — cần README EXP mới, Andy duyệt.

**Báo cáo Word:** [report_v1.1.docx](report_v1.1.docx) ([make_report.py](make_report.py), số đọc từ `results/`).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-16 | **DONE** — chạy mã 0; §4–§6 điền; `make_report.py` → hình + `report_v1.1.docx` |
| v1.0 | 2026-10-16 | **APPROVED** — Andy #457 "bay giờ cho chạy qwen 2b và 4b trên hydro sim" + "không chia lớp"; kế hoạch + tiêu chí như trên; B0 kiểm CPU đạt |
