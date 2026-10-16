# LVL-EXP-005 — Stage 1 bước 2a: 20 khung DEV, Qwen3-VL 2B + 4B trả BOX cho đủ 7 lớp → SAM 3 nhận BOX → nháp; đo thao tác tự động so nhãn chuyên gia (bản ĐIỂM: EXP-008)
ID: LVL-EXP-005 | Version: v1.3 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-ST1-002 / 003 / 004 (SL2-1b *"VLM finds items"*, SL2-1c *"SAM 3 masks"*, SL2-1d *"People verify — Fix drafts in CVAT"*) · **LVL-FID-006 v1.2 §3.5 bước 2a** + §3.4 (định nghĩa thao tác) · E6 YES cả 7 lớp (Andy #336) · 2B + 4B (Andy #337 "ghi cả hai, pilot so") · **Andy #340 duyệt chạy GPU đêm nay ("A rồi B")**
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): `python scripts/run_exp.py LVL-EXP-005 -- python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/exp005.py` · thử khô `… exp005.py --fake` | Phần nặng: `runs/LVL-EXP-005/` + nháp `projects/hydro_sim/preds/<lớp>/sam3_exp005_<model>.jsonl` (ngoài git)

> **Suy luận, không train.** Không gold, không TEST. Qwen3-VL 2B / 4B + SAM 3 đã có tại máy (không tải). Kết quả là của dữ liệu Hydro mô phỏng.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-006 bước 2a: tạo nháp **đủ 7 lớp** trên 20 khung DEV và đếm **người sẽ phải làm bao nhiêu thao tác** nếu sửa nháp, trước khi đo thời gian thật trong CVAT (bước 2b) |
| Chỉ số | Số ADD / DELETE / EDIT-box / EDIT-mask / EDIT-lớp / ACCEPT theo lớp + nhóm IoU box ghép (< 0,3 · 0,3–0,7 · 0,7–0,9 · ≥ 0,9); thao tác / khung (trung vị); DELETE trên khung sạch |
| Đầu vào | 20 khung DEV (⊂ TRAIN v3, 15 có lỗi + 5 sạch) × 7 lớp × 2 model |
| Đầu ra | Nháp box (Qwen) + mask (SAM 3); bảng thao tác |
| Độ chính xác | 20 gold / 20 khung: **ACCEPT 0** cả hai model. 2B: 143 nháp → **DELETE 133** · EDIT 5 (+5 đổi lớp) · ADD 10. 4B: 114 nháp → **DELETE 106** · EDIT 5 (+3 đổi lớp) · ADD 12 |
| Ổn chưa | Kỹ thuật **ĐẠT** (C0). Nháp **chưa** giúp: sửa nháp ≈ 7 / 6 thao tác / khung (trung vị) so với ~1 thao tác / khung khi gán từ đầu (20 ADD / 20 khung) — chủ yếu là **xoá nháp thừa** |
| So với model nào | 4B ít nháp thừa hơn 2B (106 vs 133 DELETE; khung sạch 23 vs 35); welded 4B chỉ 2 DELETE + 2 EDIT — chỉ mô tả, ~15 lỗi |
| Cải thiện | Bước 2b (CVAT) đo **thời gian thật** — DELETE có thể nhanh hơn ADD; nhưng với tỉ lệ này ma trận FID-006 §3.4 nhiều khả năng cho "gán từ đầu" ở phần lớn lớp. Giảm nháp thừa: hỏi có / không trước, lọc box bao cả sợi cáp (RPT-007 H1) |

## 1. Mục tiêu
Bước 2a FID-006: nháp đúng cấu hình ô 3 / 4 (prompt + thang toạ độ EXP-002, SAM 3 EXP-003), hỏi **mọi lớp** trên mỗi khung (nháp DEV cũ của EXP-002 chỉ hỏi lớp có trên khung → không dùng đo, FID-006 §3.5), rồi phân loại thao tác **tự động** so nhãn chuyên gia.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Hợp lệ | 140 lượt / model có bản ghi (dùng lại lượt DEV của EXP-002 khi cùng lời gọi); SAM 3 qua cổng licence; mọi khung DEV ∈ TRAIN v3 (`exp003._dev_frames`); mã thoát 0 |
| C1 | Thao tác — **chỉ báo** | Bảng theo lớp + gộp cho 2B và 4B. Luật (FID-006 §3.4, cùng luật hai model): ghép 1-1 Hungarian **trong lớp** theo IoU box ≥ 0,3 → **ACCEPT** khi IoU box ≥ 0,9 **và** (gold không có mask hoặc IoU mask ≥ 0,9), còn lại **EDIT** (tách box / mask); nháp chưa ghép → ghép **chéo lớp** IoU ≥ 0,3 → **EDIT-lớp**; còn lại **DELETE** (nháp) / **ADD** (gold). Cặp đã ghép = EDIT, không tính DELETE + ADD. Mask nháp rỗng / hỏng = `invalid_mask` (không đạt) |

Ngưỡng 0,9 cho "đạt không cần sửa" là **định nghĩa vận hành** (FID-006 §3.4 báo cả 0,7 và 0,9), không phải chuẩn — bảng nhóm IoU báo kèm để đọc lại với ngưỡng khác.

## 3. Cách chạy
- Dữ liệu: LVL-DS-001, phép chia v3, `frames_dev20.txt` của EXP-002. Nhãn so: nhãn chuyên gia Hydro trên khung TRAIN (`hydro_gold._labels`).
- Model: `vlm_run._run_calls` (cấu hình EXP-002: prompt, `max_pixels`, `generation`); thang toạ độ `coord_check_<model>.json` (cả hai `rel1000`). SAM 3 `sam3_run.run` (cấu hình + cổng licence EXP-003), `prompt_source = vlm`.
- Thử khô 2026-10-13 (`--fake`: chỉ 19 / 140 lượt đã có, SAM giả lấp đầy box — **không phải kết quả**, `results/ops_fake.json`): đường ống chạy hết, 20 gold / 20 khung đếm đúng.

## 4. Kết quả
**Báo cáo Word:** [report_v1.3.docx](report_v1.3.docx) (v1.1 / v1.2 đã xoá 2026-10-16 Andy #445 — git `c809e5a`) — §3 "Box và điểm" (EXP-008), §4 "Qwen hay SAM 3?" 4 kiểu gợi ý, tóm tắt 8 câu ([fig_exp005.py](fig_exp005.py), Word [make_report.py](make_report.py), số đọc từ `results/`). Tính từ dữ liệu: nháp tạo thêm việc (thao tác > số vật của lớp) ở **7 / 7 lớp** với cả 2B và 4B.

![Số thao tác người phải làm theo lớp, 2B và 4B](figs/fig1_ops.png)
![Ví dụ khung DEV: nháp mọi lớp (cam) vs nhãn chuyên gia (xanh lá)](figs/fig2_example.png)

**Vì sao nháp hỏng — Qwen hay SAM 3?** (Andy #344; [fig_evidence.py](fig_evidence.py), `results/evidence.json`, V0) Cùng 8 lỗi có mask chuyên gia, cùng SAM 3, chỉ đổi box gợi ý (box Qwen EXP-005 vs box chuyên gia EXP-006): box Qwen trúng (IoU ≥ 0,89, 3 lỗi) → mask **bằng** box chuyên gia (0,68 / 0,68 · 0,71 / 0,73 · 0,85 / 0,85); box Qwen trượt (≤ 0,21, 5 lỗi) → mask 0,00–0,10 vs tới 0,77 với box chuyên gia. Lớp vắng: Qwen vẫn trả box bao cả cáp, SAM 3 tô cả cáp. **Ngoại lệ:** long scratch #456 kém cả hai cách (0,10 / 0,08) — SAM 3 cũng yếu với vết dài.

**Thêm ĐIỂM (Andy #345 / #346, EXP-008):** điểm Qwen nằm trong box chuyên gia ở 6 / 8 lỗi (trỏ đúng chỗ) nhưng mask SAM 3 TB 0,09 ≈ 1 điểm chuyên gia 0,08 → nhánh **điểm** hỏng ở **SAM 3** (luật chọn mask lấy cả sợi cáp), nhánh **box** hỏng ở **Qwen**. Bảng box vs điểm: báo cáo v1.3 §3.

![Hàng 1 lớp vắng; hàng 2–4 cùng lỗi: box Qwen vs box chuyên gia vs đáp án](figs/fig4_examples.png)
![Cùng 8 lỗi, cùng SAM 3: mask IoU khi box Qwen vs box chuyên gia](figs/fig3_same_object.png)

Chạy 2026-10-13 00:15 → 00:32 (log `runs/LVL-EXP-005/stdout_20261013T041541Z.log`, **mã thoát 0**, `RUN_INFO.json`); kết quả `results/ops.json` (V0 đọc trực tiếp). 140 / 140 lượt mỗi model (19 dùng lại từ EXP-002, 121 chạy mới), **0 lượt hỏng**. Tốc độ trung vị 2B **2,2 s / lượt** (đỉnh 4.438 MB) · 4B **3,2 s / lượt** (đỉnh 3.621 MB); lượt đầu 2B 10,9 s là khởi động.

| Lớp | 2B: DELETE · EDIT · đổi lớp · ADD | 4B: DELETE · EDIT · đổi lớp · ADD |
|---|---|---|
| bent strand | 20 · 0 · 0 · 0 | 18 · 0 · 0 · 0 |
| broken strand | 20 · 0 · 0 · 0 | 16 · 0 · 0 · 0 |
| crushed | 20 · 0 · 0 · 2 | 18 · 0 · 0 · 2 |
| deposit | 17 · 3 · 2 · 2 | 12 · 3 · 2 · 2 |
| long scratch | 17 · 1 · 1 · 3 | 20 · 0 · 1 · 4 |
| spaced strand | 20 · 0 · 2 · 2 | 20 · 0 · 0 · 4 |
| welded strand | 19 · 1 · 0 · 1 | **2 · 2 · 0 · 0** |
| **Gộp** | **133 · 5 · 5 · 10** (ACCEPT 0) | **106 · 5 · 3 · 12** (ACCEPT 0) |

- "DELETE 20" ở nhiều lớp = model trả **một box cho gần như mọi khung** khi được hỏi lớp không có mặt (khớp EXP-002: box thừa phần lớn bao cả sợi cáp). 5 khung sạch: 2B 35 · 4B 23 nháp phải xoá.
- EDIT tách: 2B box 4 / mask 3 · 4B box 4 / mask 2; không cặp nào đạt IoU box ≥ 0,9 → ACCEPT 0.

## 5. Kết luận
| Kết luận | Kết quả |
|---|---|
| C0 hợp lệ | **ĐẠT** — 140 / 140 lượt / model, SAM 3 qua cổng licence, khung DEV ∈ TRAIN, mã thoát 0 |
| C1 thao tác (mô tả) | Sửa nháp cần **~6–8× số thao tác** của gán từ đầu (2B 153 · 4B 126 thao tác vs 20 ADD) trên 20 khung này, gần hết là **xoá nháp thừa**; 0 nháp đạt không cần sửa. Chưa có thời gian người → chưa kết luận "nháp chậm hơn" (bước 2b) |

**Đầu vào cho FID-006 bước 2b (pilot CVAT):** dùng nháp `sam3_exp005_qwen3vl_{2b,4b}.jsonl`; dự kiến ma trận §3.4 rơi vào "nhiều DELETE → gán từ đầu" cho phần lớn lớp; welded 4B gần dùng được nhất (2 xoá + 2 sửa cho 2 vật) nhưng vẫn nhiều thao tác hơn gán từ đầu.

## 6. Đánh giá, bài học, giới hạn
- 20 khung DEV **đã dùng** chọn thang toạ độ (EXP-002 B4) → số mô tả, không phải đánh giá độc lập; ~15 lỗi vật lý.
- Thao tác đếm **tự động** so nhãn chuyên gia; **chưa** có thời gian người (bước 2b CVAT) — không suy ra "sửa nháp nhanh hơn".

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.3 (sửa tiêu đề) | 2026-10-13 | Andy #348: tiêu đề ghi rõ **box** Qwen → SAM 3 (V0: 143 / 114 gợi ý `prompt_type = box`, 0 điểm); điểm Qwen → SAM 3 = EXP-008 |
| v1.3 | 2026-10-13 | Andy #346 "point trình bày ở đâu": báo cáo v1.3 §3 bảng box vs điểm (EXP-008) + hình 3 / 4 thêm điểm Qwen và điểm chuyên gia; sửa kết luận: box → Qwen, điểm → SAM 3 |
| v1.2 | 2026-10-13 | Andy #344: phép thử "Qwen hay SAM 3" — cùng 8 lỗi, cùng SAM 3, đổi box gợi ý (hình 3, 4, `evidence.json`); báo cáo Word v1.2 §3. Kết luận: lỗi chính là bước tìm vật; long scratch SAM 3 cũng yếu |
| v1.1 | 2026-10-13 | **DONE** — chạy 00:15–00:32, mã 0; §0 / §4 / §5 điền (ACCEPT 0, DELETE 133 / 106) |
| v1.0 | 2026-10-13 | Kế hoạch + **APPROVED** — Andy #340 "A rồi B" (chạy GPU đêm nay); thử khô `--fake` OK |
