# LVL-EXP-003 — SAM 3: box / điểm → mask → OBB trên hydro_sim (spike S0, VRAM theo pha, tất định, chất lượng 2 tầng)
ID: LVL-EXP-003 | Version: v0.1 | Status: DRAFT | Date: 2026-10-12
Truy vết: SRS-CS-007 (SL1-4 *"SAM 3 makes masks — Box prompt → mask → OBB"*), SRS-ST1-003, SRS-CS-008 (SL1-5) · LVL-FID-004 v1.0 (T0, T4, T5, §5 EXP chất lượng), LVL-FID-005 v2.0 (§3.2–3.6), LVL-FID-003 v2.0 §3.5 · LVL-RPT-005 v1.0 bước **E5** · licence `model_licences.sam3` (Andy #172)
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): `python scripts/run_exp.py LVL-EXP-003 -- python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/exp003.py all` | Phần nặng: `runs/LVL-EXP-003/` + nháp mask `projects/hydro_sim/preds/<lớp>/sam3_exp003_*.jsonl` (ngoài git)

> **Suy luận, KHÔNG train.** SAM 3 (`Sam3TrackerModel`, trọng số đã có tại `D:\Auto_Label\models\sam3`, chỉ đọc, **không tải**). Chạy **sau** EXP-002 (GPU 6 GB dùng một việc một lúc). TEST **không mở**. Kết quả là của dữ liệu Hydro mô phỏng, không suy sang LineVue.

## 1. Mục tiêu
Trả lời slide 1 ô 4 trên hydro_sim, theo từng lớp:
1. API SAM 3 thật có đúng hợp đồng FID-004 §3.2 / §3.5 không (S0 / T0)? Chạy vừa RTX 2060 6 GB theo pha VLM → SAM 3 không (T4)? Chạy lại có ra cùng mask không (T5a)?
2. **Trần chất lượng mask** khi box đúng (tầng (a): box + điểm chuyên gia trên khung TRAIN có mask) — và SAM 3 có hơn mốc "mask = lấp đầy box" không.
3. **Chất lượng nháp thật** khi box do Qwen3-VL đưa (tầng (b): box EXP-002 trên gold v1, chấm FID-005) — và "SAM 3 giúp hay hại" so với box VLM gốc.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
### 2.1 Quy trình
| Bước | Việc | GPU | Ghi chú (V0 2026-10-12) |
|---|---|---|---|
| S0 (T0) | 1 khung dev (TRAIN): 1 box, 3 box, box diện tích 0 / ngoài ảnh / 2 px (gọi thẳng API để ghi hành vi thật), 1 điểm, nhiều điểm, ảnh nửa kích thước → `results/s0.json`: số mask / prompt, `iou_scores`, kích thước, thời gian, VRAM, bản thư viện | có, vài phút | khác giả định FID → **dừng, sửa FID theo S0** (FID-004 T0), không viết logic bù |
| T4 | Pha 1 Qwen3-VL-2B (1 lượt) → giải phóng → đo VRAM về nền → pha 2 SAM 3: warm-up, 1 ảnh, 20 khung dev (box chuyên gia) → giải phóng | có | `results/t4.json` |
| T5a | 20 khung dev × 2 lần nạp riêng, cùng đầu vào → số mask trùng 100 % / số pixel khác | có | không trùng → **không tự nới**, báo Andy |
| (a) | `prompt_source = reference`: khung **TRAIN v3** có mask chuyên gia, ≤ 60 mask / lớp rải theo lỗi vật lý (seed 0) → **box** chuyên gia (M2, nhãn độc lập, không suy từ mask) **và điểm** tham chiếu (`geometry.reference_point`) | có | 379 prompt × 2 kiểu: bent 30 (7 lỗi) · broken 60 (15) · crushed 60 (16) · deposit 60 (25) · long scratch 60 (15) · spaced 60 (37) · welded 49 (9) |
| (b) | `prompt_source = vlm`: box Qwen3-VL **2B và 4B** (cả hai, chốt trước — không chọn model trên gold) của EXP-002 trên 289 khung gold v1 → SAM 3 → chấm FID-005 (`score_mask`, gold qua `read_for_scoring`) | có | cần EXP-002 xong |

Thời gian GPU: **chưa biết** — S0 đo s / ảnh; ghi ước tính vào §4 trước khi chạy (a) / (b). Đã thử khô toàn bộ đường ống bằng segmenter giả lập (`--fake`, ghi vào `runs/LVL-EXP-003/fake/`, không phải kết quả): chạy hết 5 bước, box suy từ mask trùng box chuyên gia (IoU trung vị 0,99 — toạ độ khớp đầu cuối).

### 2.2 Dữ liệu
| Tầng | Ảnh | Nhãn so sánh | Đã từng dùng để chọn gì? |
|---|---|---|---|
| S0 / T4 / T5 | 20 khung dev (`frames_dev20.txt` của EXP-002, ⊂ TRAIN v3) | — | kiểm thang toạ độ Qwen (EXP-002 B4) |
| (a) | 379 mask chuyên gia trên khung TRAIN v3 (ngoài gold) | mask chuyên gia cùng khung | chưa |
| (b) | 289 khung gold v1 (VAL v3) | gold đóng băng (box mọi khung; mask chỉ khung lượt quay 1) | chấm EXP-002 (box) |

### 2.3 Tiêu chí
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | Cổng licence qua; S0 ghi đủ và hợp đồng §3.2 / §3.5 khớp đầu ra thật (T0); T4: đỉnh mỗi pha ≤ 5,5 GB, 0 OOM, VRAM về nền giữa 2 pha; T5a ghi số; mọi prompt có đúng 1 dòng (`valid` / `invalid` + lý do) |
| C1 | Tầng (a) theo lớp | **Chỉ báo**: IoU mask trung vị / trung bình + KTC 95 % (bootstrap theo lỗi vật lý), IoU OBB, IoU box-từ-mask; **SAM 3 − mốc lấp đầy box** + KTC; **điểm − box** + KTC; `fill_ratio` / `outside_ratio`; số `invalid` |
| C2 | Tầng (b) theo lớp | **Chỉ báo**: FID-005 mask + OBB (P / R / F1, IoU đầu–cuối, góc, tâm) trên khung có mask gold (Q1); "SAM 3 giúp hay hại" = F1 box-từ-mask − F1 box VLM + KTC ghép cặp trên **mọi** 289 khung; lớp < 5 đơn vị → chỉ mô tả |
| C3 | Bảng đọc lỗi (FID-004 §5) | (a) kém → SAM 3 / prompt / hậu xử lý; (a) tốt mà (b) kém → box VLM; mask đúng mà OBB sai → `geometry.py` |
EXP **ĐẠT** khi C0 đạt. Không quyết YES / NO ở đây — "good enough?" là E6 (Andy, `decide.record`, không ngưỡng tự đặt).

### 2.4 Giới hạn biết trước (V0)
- **Gold có mask rất ít:** số đơn vị có mask gold mỗi lớp ở (b) = bent 1 · broken 2 · crushed 3 · deposit 4 · long scratch 2 · spaced 4 · welded 1 → **mọi lớp < 5 đơn vị: phần mask / OBB của (b) chỉ mô tả**. Bằng chứng chính về chất lượng mask là (a) (7–37 lỗi / lớp, nhưng **trên TRAIN**, so với mask chuyên gia — trần khi box đúng).
- (a) và (b) khác tập ảnh → so mức, không so cặp.
- Mốc "lấp đầy box" chỉ là mốc dưới thô (mask = cả box), không phải phương án thay SAM 3.

## 3. Andy cần quyết trước khi duyệt
| # | Câu hỏi | Đề xuất |
|---|---|---|
| **Q1** | FID-005 chưa quy định cách chấm **mask** khi gold có box **không** có mask (Hydro: mask chỉ ở khung lượt quay 1). `score_masks` hiện dừng khi gặp gold không mask | **A (đề xuất):** chấm mask / OBB chỉ trên khung mà **mọi** gold của lớp đó có mask (khung sạch / lớp khác vẫn tính để đếm dự đoán thừa); ghi số khung + đơn vị; phần box ("giúp hay hại") vẫn chấm trên cả 289 khung. **B:** coi box không mask là "vùng bỏ qua" (dự đoán trùng box đó không tính thừa) — phức tạp hơn, phải sửa FID-005. **C:** bỏ chấm mask trên gold, chỉ dùng (a) |
| Q2 | Tầng (b) chạy cả 2B và 4B? | **Có** — chốt trước, tránh chọn model trên gold rồi chấm trên chính gold đó |

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không dùng box gold làm prompt (FID-004 Q3, Andy #166): tầng (a) dùng TRAIN ngoài gold.
- Không chọn ngưỡng / hậu xử lý trên gold: `POSTPROCESS` cố định trong `sam3_run.py` (mask_threshold 0, binarize).
- Thử khô đã bắt 1 lỗi thật trước khi chạy GPU: ngày trong khối licence YAML không ghi JSON được → sửa `sam3_run.check_licence` + test.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-12 | Kế hoạch (Andy #225 "làm cho xong"): S0 / T4 / T5 + tầng (a) / (b); thử khô `--fake` chạy hết; Q1 chấm mask khi gold thiếu mask, Q2 cả 2B + 4B — chờ Andy |
