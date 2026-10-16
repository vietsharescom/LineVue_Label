# LVL-EXP-008 — Stage 1 bước 2a với ĐIỂM: 20 khung DEV, Qwen3-VL 2B + 4B trả điểm cho đủ 7 lớp → SAM 3 nhận điểm → nháp; đếm thao tác
ID: LVL-EXP-008 | Version: v1.2 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-CS-006 (SL1-3 *"VLM finds items — Boxes or points"*) · SRS-ST1-002 / 003 · LVL-FID-002 v1.1 (box + point bắt buộc, Andy #268) · LVL-FID-006 §3.5 bước 2a + §3.4 · EXP-004 (câu hỏi điểm) · EXP-005 (cùng khung, cùng luật, bản box) · **Andy #345 chọn "(a) + (b)" — duyệt chạy GPU**
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): `python scripts/run_exp.py LVL-EXP-008 -- python experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/exp008.py` · thử khô `… exp008.py --fake` | Phần nặng: `runs/LVL-EXP-008/` + nháp `projects/hydro_sim/preds/<lớp>/sam3_exp008_<model>.jsonl` (ngoài git)

> **Suy luận, không train.** Không gold, không TEST, không tải gì. Bù thiếu sót EXP-005 (chỉ hỏi box — Andy #345).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | So **điểm** với **box** (EXP-005) làm đầu vào cho nháp Stage 1: cùng 20 khung, cùng 7 lớp, cùng SAM 3, cùng luật đếm thao tác |
| Chỉ số | Thao tác ADD / DELETE / EDIT / ACCEPT (FID-006 §3.4) · số nhãn chuyên gia có ≥ 1 điểm Qwen nằm trong box (luật chấm EXP-004) · lượt lớp vắng vẫn trả điểm |
| Đầu vào | 20 khung DEV (TRAIN v3) × 7 lớp × Qwen3-VL 2B / 4B, câu hỏi `point_2d` (EXP-004) |
| Đầu ra | Điểm Qwen → mask SAM 3 (luật chọn mask FID-004 §3.2) → box suy từ mask; bảng thao tác |
| Độ chính xác | ACCEPT 0 cả hai. Lỗi thật được trỏ trúng: 2B 11 / 20 · 4B 14 / 20 (box EXP-005: 5 / 20). Tổng thao tác: 2B 124 (box 153) · 4B 177 (box 126) |
| Ổn chưa | **ĐẠT** (C0; 2 lần chạy đầu dừng vì lỗi đọc trường của Claude — §6). Nháp điểm **chưa** dùng được: Qwen trỏ đúng chỗ nhưng SAM 3 cho mask cả sợi cáp |
| So với model nào | EXP-005 (box), cùng khung; 2B vs 4B — mô tả |
| Cải thiện | Sửa luật chọn mask cho điểm (FID-004) + EXP mới; chặn lớp vắng (hỏi có / không) |

## 1. Mục tiêu
EXP-005 chỉ hỏi box. Andy #268 chốt box **và** điểm đều trong phạm vi (FID-002 v1.1). EXP-008 đo nháp khi đầu vào là **điểm**, trên đúng các khung của EXP-005.
**Biết trước (V0, không GPU — EXP-005 hình 4 / `evidence.json`):** với 8 lỗi có mask trên 20 khung, **1 điểm chuyên gia (đúng) → SAM 3** cho IoU mask TB **0,08** (box chuyên gia 0,48) — luật "`iou_scores` cao nhất" thường chọn mask cả sợi cáp (EXP-003 S0). Dự kiến điểm Qwen → SAM 3 **không tốt hơn**; EXP này đo số thật, **không đổi luật chọn mask** (đổi = sửa FID-004 + EXP mới).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Hợp lệ | 140 lượt / model có bản ghi (dùng lại 19 lượt DEV của EXP-004 khi cùng lời gọi); thang toạ độ `coord_check` EXP-004; SAM 3 qua cổng licence; khung DEV ∈ TRAIN v3; mã thoát 0 |
| C1 | Thao tác — **chỉ báo** | Như EXP-005 C1 (cùng hàm `exp005.ops`); box nháp = box suy từ mask SAM 3; mask hỏng → giữ vị trí điểm |
| C2 | Điểm — **chỉ báo** | Số nhãn chuyên gia có ≥ 1 điểm Qwen cùng lớp nằm trong box (= luật EXP-004) · lượt lớp vắng vẫn trả điểm · câu trả lời box (bị bỏ) |

## 3. Cách chạy
Như EXP-005, đổi: cấu hình Qwen = EXP-004 (`point_2d`), thang toạ độ `EXP-004/results/coord_check_<model>.json`, `run_id = exp008_<model>`. Điểm đưa vào `sam3_run` dạng box `w = h = 0` (như điểm oracle EXP-003).

## 4. Kết quả
Chạy 2026-10-13 (log `runs/LVL-EXP-008/stdout_*.log`, lần cuối **mã thoát 0**, `RUN_INFO.json`); `results/ops.json` (V0). **Báo cáo Word (bộ đầy đủ, trong thư mục này):** [report_v1.2.docx](report_v1.2.docx) — hình [fig_exp008.py](fig_exp008.py) → [figs/fig1_ops.png](figs/fig1_ops.png) (thao tác theo lớp) · [figs/fig2_point_vs_box.png](figs/fig2_point_vs_box.png) (điểm vs box cùng 20 khung) · [figs/fig3_same_object.png](figs/fig3_same_object.png) (cùng 8 lỗi, 4 kiểu gợi ý) · [figs/fig4_examples.png](figs/fig4_examples.png) (ảnh điểm Qwen 4B → mask SAM 3); Word [make_report.py](make_report.py), số đọc từ ``results/`` + EXP-005 ``results/``. Báo cáo gộp box + điểm: LVL-RPT-008.

| | 2B | 4B |
|---|---|---|
| Qwen trả | 110 điểm (32 lượt hỏng — lặp chuỗi) | 168 điểm (spaced 90 điểm / 20 khung) |
| Lớp vắng vẫn trả điểm | 93 / 93 lượt đọc được | 75 / 121 |
| Nhãn có ≥ 1 điểm trong box | **11 / 20** | **14 / 20** |
| SAM 3 nhận → mask hợp lệ | 110 → 110 | 168 → 164 (4 `bad_point` bị cổng từ chối) |
| DELETE · EDIT · đổi lớp · ADD · ACCEPT | 104 · 3 · 3 · 14 · 0 | 157 · 6 · 1 · 13 · 0 |
| Tổng thao tác (gán từ đầu = 20) | 124 | 177 |
| Tốc độ Qwen (trung vị) | 1,9 s / lượt | 2,6 s / lượt |

Cùng 8 lỗi có mask (EXP-005 `evidence.json`): điểm Qwen trong box chuyên gia 6 / 8; mask SAM 3 TB **0,09** (điểm chuyên gia 0,08; box chuyên gia 0,48).

## 5. Kết luận
| Kết luận | Kết quả |
|---|---|
| C0 | **ĐẠT** |
| C1 / C2 | Điểm **tìm được nhiều lỗi hơn** box nhưng vẫn trả điểm cho lớp vắng; nháp điểm ACCEPT 0. Nút thắt nhánh điểm là **SAM 3** (luật "`iou_scores` cao nhất" chọn mask cả cáp — kể cả với điểm đúng chỗ), không phải vị trí điểm của Qwen |

## 6. Giới hạn
- **Sự cố chạy (lỗi của Claude):** lần 1 dừng ở bước đếm vì đọc toạ độ điểm ở `prompt_box_original` (với điểm là `prompt_point`); lần 2 dừng ở 4 điểm `bad_point` (cổng adapter từ chối, không lưu toạ độ). Sửa: đọc `prompt_point`, bỏ qua + đếm điểm bị từ chối (`sam3_rejected_by_gate`). Kết quả Qwen / SAM 3 đã lưu được dùng lại, không chạy lại. Thử khô không bắt được vì SAM giả luôn trả mask hợp lệ.
- 20 khung DEV đã dùng chọn thang toạ độ (EXP-002 / 004 B4) → mô tả, ~15 lỗi.
- Thao tác đếm tự động so nhãn chuyên gia, chưa có thời gian người.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-14 | Sửa nhỏ sau DONE (Andy #414 "báo cáo cũng ở đây nguyên bộ"): bộ báo cáo đầy đủ trong thư mục EXP-008 (4 hình + Word v1.2) thay vì chỉ trỏ sang EXP-005 / RPT-008 (CA-015). Không đổi số / kết luận |
| v1.1 | 2026-10-13 | **DONE** — §0 / §4 / §5 / §6 (sửa 2 lỗi đọc trường, mã thoát 0 lần 3) |
| v1.0 | 2026-10-13 | Kế hoạch + **APPROVED** — Andy #345 "(a) + (b)" |
