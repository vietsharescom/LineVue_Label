# LVL-EXP-011 — Stage 1 trên GOLD với ĐIỂM: điểm Qwen3-VL (EXP-004) → SAM 3 → mask → box + point + OBB; thêm point / OBB suy từ mask cho nháp box (EXP-003 tầng b)
ID: LVL-EXP-011 | Version: v1.2 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-CS-006 (SL1-3 *"Boxes or points"*) · SRS-CS-007 / SRS-ST1-003 (SL1-4, SL2-1c *"box → mask → OBB"*) · LVL-FID-002 v1.1 (box + point bắt buộc) · FID-004 (SAM 3, OBB) · FID-005 §3.2 / §3.6 · **quyết định 35** (box + point ở mọi model) · rà soát #372 / #373 · **Andy #374 duyệt (c)**
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-011 -- python experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/exp011.py` (viết + thử khô `--fake` trước)

> **Suy luận, không train, không gọi lại Qwen**: dùng điểm Qwen **đã lưu** của EXP-004 trên gold v1 (289 khung × 7 lớp × 2B / 4B). Lấp 2 ô thiếu của rà soát #372: (1) **Qwen point → SAM 3 trên gold** (trước chỉ có trên DEV20 — EXP-008); (2) **point suy từ mask SAM 3** cho nháp box đã có (EXP-003 tầng b). Không TEST.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Đặt **box** và **point** cạnh nhau trên **cùng gold, cùng SAM 3, cùng bộ chấm** cho Stage 1 (ô 3 → 4 → 5), đủ 4 đầu ra box / point / mask / OBB |
| Chỉ số | Theo lớp, 2B / 4B: **box** suy từ mask (F1 @ IoU 0,3, có xét lớp) · **point** (thước EXP-004: điểm trong box gold, ghép 1-1 trong lớp + điểm trong mask gold) — báo tách point **gốc Qwen** và point **suy từ mask** (`reference_point`) · **mask** IoU (FID-005 §3.2) · **OBB** IoU xoay (§3.6) · KTC bootstrap theo đơn vị |
| Đầu vào | `runs/LVL-EXP-004/pred_qwen3vl_{2b,4b}.jsonl` (điểm, gold v1 289 khung) · nháp mask EXP-003 tầng b (box Qwen → SAM 3) trong `projects/hydro_sim` · SAM 3 cùng cấu hình EXP-003 (cổng licence `model_licences.sam3`) |
| Đầu ra | Nháp điểm → mask (tệp nháp FID-004) · bảng 4 đầu ra × 2 nguồn gợi ý (box / point) × 2 model · hình 1 khung / lớp |
| So với | EXP-003 tầng b (gợi ý box, cùng gold) — so trực tiếp; EXP-008 (DEV20) — tham khảo |

| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Stage 1 trên gold **yếu** cả box lẫn điểm (F1 ≤ 0,25 ở 6 / 7 lớp); welded 4B point 0,79 vs box 0,52 (mask 0,54 vs 0,25); box tốt hơn ở deposit / spaced; chỉ **welded 4B point** đáng dùng — §5 (bổ sung #956, QĐ 57) |

## 1. Cách làm
1. Đọc điểm Qwen đã lưu (EXP-004), cùng thang toạ độ `EXP-004/results/coord_check_<model>.json`; điểm lỗi / ngoài ảnh → ghi `bad_point`, không đưa SAM 3.
2. SAM 3: gợi ý **điểm** như EXP-008 (box `w = h = 0`, luật chọn mask FID-004 §3.2 hiện hành) → mask → box suy từ mask + `reference_point(mask)` + `mask_obb(mask)` (FID-004 §3.3, cùng `geometry_version` với gold).
3. Nháp box đã có (EXP-003 tầng b): **không chạy lại SAM 3** — đọc mask đã lưu, tính thêm point + OBB.
4. Chấm qua FID-005 (`load_gold` / `read_for_scoring`, ghi sổ đọc gold): mỗi lớp × model × nguồn gợi ý một `evaluation_id`.

## 2. Tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Cổng licence SAM 3 qua · đầu vào = đúng tệp EXP-004 / EXP-003 (sha256 ghi vào results) · 0 khung ngoài gold v1 | đạt |
| C1 | Mỗi nháp có box + point + `point_source` + OBB (hoặc `none` có lý do) | 100 % |
| C2 | Chấm gold qua FID-005, ghi sổ; không chọn ngưỡng trên gold | đúng |
| Kết quả | Bảng box vs point × 4 đầu ra, theo lớp + KTC — mô tả, không quyết định thay E6 | — |

Ước GPU: SAM 3 ~0,38 s / ảnh (EXP-003 lượt 1, V1) × số khung có điểm hợp lệ (≤ 289 × 2 model) → khoảng 5–20 phút (chưa đo).

## 3. Chạy
`python scripts/run_exp.py LVL-EXP-011 -- python experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/exp011.py` — [RUN_INFO.json](RUN_INFO.json), mã 0 (code chưa commit lúc chạy → `git_dirty: true`). Đầu vào điểm: `runs/LVL-EXP-004/pred_qwen3vl_2b.jsonl` (sha `86d6fc45…`, 1.844 điểm, 368 lượt không đọc được) · `pred_qwen3vl_4b.jsonl` (sha `24aa6fa2…`, 2.715 điểm, 16 không đọc được). Nhập điểm → SAM 3: `projects/hydro_sim/preds/<lớp>/sam3_exp011_p_<model>.jsonl` (ngoài git). Nhập box: EXP-003 tầng b (đọc lại, không chạy lại). Kết quả: [results/exp011.json](results/exp011.json).

## 4. Kết quả (V0) — F1 @ IoU 0,3 theo lớp, gold v1 289 khung
Mỗi ô: **gợi ý ĐIỂM / gợi ý BOX** (cùng SAM 3, cùng bộ chấm). Box = box suy từ mask; point = `reference_point(mask)` trong box gold; mask / OBB = FID-005 trên khung đủ mask của lớp.

| Lớp (gold) | 2B box | 2B point | 2B mask | 4B box | 4B point | 4B mask | 4B OBB |
|---|---|---|---|---|---|---|---|
| bent (21) | 0,00 / 0,00 | 0,01 / 0,00 | 0 / 0 | 0,01 / 0,00 | 0,02 / 0,00 | 0 / 0 | 0 / 0 |
| broken (69) | 0,08 / 0,18 | 0,13 / 0,19 | 0,01 / 0,05 | 0,17 / 0,20 | 0,24 / 0,25 | 0,03 / 0,07 | 0,03 / 0,06 |
| crushed (34) | 0,02 / 0,04 | 0,08 / 0,09 | 0,03 / 0,05 | 0,03 / 0,04 | 0,11 / 0,08 | 0,05 / 0,06 | 0,04 / 0,05 |
| deposit (73) | 0,08 / 0,15 | 0,12 / 0,17 | 0,03 / 0,05 | 0,08 / 0,14 | 0,16 / 0,22 | 0,03 / 0,06 | 0,07 / 0,08 |
| long scratch (119) | 0,01 / 0,01 | 0,05 / 0,04 | 0 / 0 | 0,02 / 0,01 | 0,05 / 0,07 | 0 / 0 | 0 / 0 |
| spaced (124) | 0,00 / 0,02 | 0,07 / 0,15 | 0 / 0,02 | 0,01 / 0,02 | 0,04 / 0,15 | 0,01 / 0,02 | 0,01 / 0,02 |
| **welded (54)** | 0,18 / 0,09 | 0,27 / 0,09 | 0,04 / 0,05 | **0,54 / 0,49** | **0,79 / 0,52** | **0,54 / 0,25** | **0,54 / 0,30** |

Điểm gốc Qwen (trước SAM 3) trong box gold, 4B: welded 0,81 · deposit 0,22 · broken 0,27 — gần bằng point suy từ mask → SAM 3 **không** làm hỏng vị trí điểm, chỉ làm hỏng **hình** (mask / box). Point suy từ mask nằm trong mask gold (4B, gợi ý điểm): welded 8 / 9 · deposit 12 / 24 · crushed 9 / 14 · long scratch 0 / 16 · spaced 3 / 25.

## 5. Kết luận
**ĐẠT** — C0 (licence SAM 3, sha256 đầu vào ghi), C1 (mọi nháp có box + point + OBB suy từ mask, hoặc bị cổng từ chối có lý do), C2 (gold qua FID-005). Về chất lượng (mô tả, không phải tiêu chí):
- **Stage 1 trên gold vẫn yếu** với cả box lẫn điểm (F1 ≤ 0,25 ở 6 / 7 lớp) — khớp E6 / EXP-005 / 008: lỗi gốc là Qwen tìm vật kém + SAM 3 tô sai hình ở lỗi dài / mảnh.
- **Box hay điểm phụ thuộc lớp:** điểm tốt hơn rõ ở **welded** (4B point 0,79 vs 0,52; mask 0,54 vs 0,25) và nhỉnh ở crushed; box tốt hơn ở deposit / spaced (point 4B 0,22 vs 0,16 · 0,15 vs 0,04), **ngang** ở broken (0,25 vs 0,24). Không có lựa chọn chung cho mọi lớp → giữ **cả hai** (quyết định 35), chọn theo lớp ở FID-006.
- Lớp duy nhất nháp Stage 1 đáng dùng: **welded strand (4B, gợi ý điểm)**.

## 6. Giới hạn
Ngưỡng / luật chọn mask cho điểm như EXP-008 (FID-004 hiện hành); số đơn vị mỗi lớp nhỏ (KTC trong `exp011.json`), bent / welded < 5 đơn vị → chỉ mô tả; gold đã đọc nhiều lần cho Stage 1 (sổ `usage.jsonl`).

## 7. Việc tiếp
So với Stage 2 (EXP-010) trên cùng gold; FID-006: bật nháp theo lớp (welded = điểm).

**Báo cáo Word:** [report_v1.2.docx](report_v1.2.docx) — hình [fig_exp011.py](fig_exp011.py) → [figs/fig1_f1_by_class.png](figs/fig1_f1_by_class.png) (F1 theo lớp, điểm vs box) · [figs/fig2_examples.png](figs/fig2_examples.png) (ví dụ welded / long scratch); số đọc từ `results/` qua [make_report.py](make_report.py). Hình ví dụ đọc gold thêm 1 lần qua `score_mask.load_gold` (ghi sổ, chỉ minh hoạ).

| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-14 | Sửa nhỏ sau DONE (Andy #403 báo cáo có hình phân tích): thêm `fig_exp011.py` + `make_report.py` + báo cáo Word v1.2; không đổi số / kết luận |
| v1.1 | 2026-10-13 | **DONE** — chạy GPU mã 0; §3–§7 điền (V0 `results/exp011.json`): welded 4B gợi ý điểm tốt nhất (box 0,54 · point 0,79 · mask 0,54); 6 / 7 lớp F1 ≤ 0,25 |
| v1.0 | 2026-10-13 | **APPROVED** — Andy #374 "sửa ngay" duyệt (c) của rà soát #372: Qwen point → SAM 3 trên gold + point / OBB suy từ mask cho cả nháp box |
