# LVL-EXP-051 — Pilot RF-DETR Stage 2 một lớp trên nhãn người hiện có (task 39 + s1b002) · đường học 50 % / 100 %
ID: LVL-EXP-051 | Version: v1.2 | Status: APPROVED | Date: 2026-10-24
Truy vết: SRS-ST2-001 · SRS-P1-006 · [FID-017 v1.9](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.7 F6 (điều kiện a–f) · QĐ 113 / 114 / 115 ([nguyên văn QĐ 115](../../docs/records/source/20261024_andy_qd115_dung_task39_pilot_stage1.md)) · [RPT-025 v0.14](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §0.4 ưu tiên 2 · CT-064
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-051 -- python experiments/LVL-EXP-051_20261024_RFDETR_PILOT_NHAN_TASK39/exp051.py <bước>` | Phần nặng: `runs/LVL-EXP-051/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | (1) Đường ống Stage 2 chạy thật trên nhãn LineVue · (2) **có đáng thêm nhãn không** (đường học 50 % → 100 %) · (3) RF-DETR có hơn nháp bản đồ S4 + S5 trên thước độc lập không — để quyết lô Stage 1 (QĐ 115) |
| Chỉ số | Bảng E10 "detect có điểm" là mAP; dự án chấm vùng **P / R / F1 @ IoU 0,3** (`region_score.IOU_MAIN`, như EXP-038 / 046 / 048 — so được với nháp bản đồ) · recall theo lớp **crushed / long scratch** (chính — #1584) + spaced · nháp / ảnh không vết |
| Đầu vào | 171 box người vẽ trên ảnh `train_fit`: task 39 (26 ảnh, 114 box) + s1b002 (16 ảnh, 57 box) · ảnh âm đã xác nhận: 7 `lanh` (task 39) + 4 `no_object_confirmed` (s1b002) |
| Đầu ra | box `defect` + điểm → `runs/LVL-EXP-051/preds_*.jsonl` |
| Độ chính xác | (chưa chạy) |
| Ổn chưa | (chưa chạy) — tiêu chí §2 |
| So với model nào | nháp S4 + S5 top 3 (QĐ 113) trên cùng GT3 / gold_dev |
| Cải thiện | (sau khi chạy) |

## 1. Dữ liệu (V0 kiểm CT-064, 2026-10-24) và điều kiện QĐ 113
| Mục | Giá trị |
|---|---|
| Ảnh train | **52 ảnh `train_fit`** (41 dương sau gộp 1 ảnh trùng task 39 ∩ s1b002 + 11 âm), 15 lượt quay, 50 `group_id` |
| Lớp (gộp, trước khi gộp ảnh trùng) | crushed 71 · long scratch 56 · deposit 19 · other 17 · spaced 6 · welded 1 · broken 1 = 171 — train **một lớp `defect`**, giữ lớp gốc để báo recall theo lớp |
| Ảnh trùng | 1 ảnh có ở cả task 39 và s1b002 → dùng box **task 39** (DEC-001, mới hơn), ghi lại |
| Rò với thước | chung `group_id` với GT3 = 0 · với gold_dev = 0 · dHash gần nhất tới GT3 = 9 bit (sạch) · **tới gold_dev: 7 ảnh train có cặp ≤ 6 bit (min 3)** → số gold_dev báo **hai cách**: đủ 50 ảnh và bỏ các ảnh gold_dev gần trùng train |
| Điều kiện (a) | **Andy xác nhận (#1589, 2026-10-24): "ếu \"đã vẽ hết\""** (chọn phương án "đã vẽ hết" cho 26 ảnh có vết task 39, pull 15:30 UTC) → chạy `data --andy-confirmed` |
| (b) vai trò | chỉ `train_fit` (`b1_sample` + s1b002); 41 ảnh `calib` + gold / `hold` / F8.5 bị loại — kiểm bằng code trước khi train |
| (c) âm | chỉ ảnh người đã xác nhận không vết |
| (d) chia | valid 20 % **theo `group_id`** (seed 0) — adapter `stage2_rfdetr` hiện chia ngẫu nhiên theo ảnh → `exp051.py` tự chia, dùng `coco_dataset` |
| Trọng số | `projects/linevue/models/pretrain/rf-detr-small.pth` (có sẵn); mã `rfdetr` Apache-2.0; **licence trọng số chưa kiểm → chỉ nội bộ** (FID §3.7 L4) |
| Môi trường | `rfdetr` (môi trường chính), torch 2.13 + CUDA; GPU 8 GB — công thức EXP-010 / 012 (batch 2, accum 8) |

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
| Mục | Chốt |
|---|---|
| Model | RF-DETR Small, 1 lớp `defect`, từ trọng số công khai; epochs 15 · batch 2 · grad_accum 8 · lr 1e-4 · độ phân giải mặc định · seed 0 |
| Đường học | **L50** = 50 % ảnh dương rút theo `group_id` (seed 0) + toàn bộ âm · **L100** = toàn bộ; cùng tập valid |
| Ngưỡng điểm | chọn trên **valid** (F1 lớn nhất, IoU 0,3), áp nguyên cho GT3 / gold_dev |
| Thước chính | **GT3** (24 ảnh task 38 vẽ mù, 14 ảnh khách "anomaly" + 10 "good") — chấm **sau** khi `f85_score` (EXP-044 §2.5) đã chạy, không đổi cấu hình |
| Thước phụ | gold_dev 50 / GT2 ("dev"; báo đủ 50 và bỏ ảnh gần trùng train) |
| So sánh | nháp S4 + S5 top 3 (3 vùng / nguồn) trên cùng ảnh |
| **Q1 đường ống — ĐẠT khi** | cả L50 / L100 train xong, loss train giảm, dự đoán đúng toạ độ (vẽ kiểm 3 ảnh), không OOM, kiểm vai trò (b) / chia (d) qua |
| **Q2 đáng thêm nhãn** | ΔF1 GT3 (L100 − L50) **≥ +0,05** → mở rộng nhãn (lô Stage 1 lớn hơn) · **< +0,02** → không thêm cùng loại nhãn (đổi hướng: lớp hiếm / proposal) · giữa → INCONCLUSIVE, giữ lô Stage 1 ~30 ảnh như QĐ 115 |
| **Q3 so nháp bản đồ** | F1 GT3 L100 so nháp S4 + S5 top 3 — **chỉ ghi**, pilot **không** thay nháp (luật slide James: giữ khi tốt hơn trên gold — quyết ở vòng sau với nhiều nhãn hơn) |
| Rủi ro ghi trước | GT3 24 ảnh → KTC rộng, INCONCLUSIVE khả năng cao · ít ảnh train (41 dương) → model có thể chưa học — là mục đích pilot · lớp hiếm (spaced 6) gần như chắc recall thấp |

## 3. Cách chạy
- Bước `data` (CPU): gom nhãn task 39 (pull mới nhất; nếu có tag `ve_het` → chỉ ảnh `ve_het`) + s1b002 → kiểm (b) vai trò, gộp ảnh trùng, chia valid theo nhóm → COCO `runs/LVL-EXP-051/dataset_{L50,L100}/` + `results/data.json` (số ảnh / box / lớp / run).
- Bước `train` (GPU, ước 10–30 phút / mức — V3): RF-DETR Small theo §2 → `runs/LVL-EXP-051/models/`.
- Bước `predict` (GPU, phút): GT3 24 ảnh + gold_dev 50 → `preds_*.jsonl`.
- Bước `score` (CPU): chỉ chạy khi GT3 đã có (`runs/LVL-EXP-044/f85_gt3.json`) → `results/score.json` + hình.
- Không chạy gì trên `inspection_14` / gold_final.
- **Thử khô (V0, 2026-10-24 16:38–16:40 UTC, `--dry` → `runs/LVL-EXP-051/dry/`, không phải kết quả):** `data` 41 ảnh dương / 169 box (ảnh trùng `…f00002446_000751` giữ box task 39) + 11 âm · 50 nhóm · valid 11 ảnh / 39 box (theo nhóm) · L50 train 26 ảnh / 70 box (11 run) · L100 41 ảnh / 130 box (14 run) · lớp train L100: crushed 54 · long scratch 39 · other 16 · deposit 14 · spaced 5 · welded 1 · broken 1 — `train` L50 1 epoch **25 s, VRAM 2,8 GB** (→ 15 epoch ước ~6 phút / mức) — `predict` 3 ảnh / tập: box đúng hệ toạ độ ảnh 1920 × 1080. Đường ống thông; train thật chờ điều kiện (a).

## 4. Kết quả
### 4a. Train (V0, 2026-10-24 16:42–16:53 UTC, điều kiện (a) Andy #1589; [results/data.json](results/data.json) · [results/train_L50.json](results/train_L50.json) · [results/train_L100.json](results/train_L100.json); `metrics.csv` trong `runs/LVL-EXP-051/models/<mức>/`)
| Mức | Ảnh train (dương) / box | Thời gian · VRAM | train/loss đầu → cuối | val mAP50 tốt nhất (11 ảnh valid) |
|---|---|---|---|---|
| L50 | 26 (17) / 70 | 315 s · 4,6 GB | 12,23 → 7,32 | 0,042 |
| L100 | 41 (32) / 130 | 317 s · 4,6 GB | 12,80 → 8,20 | 0,063 |

- **Q1 đường ống: ĐẠT** — cả hai mức train xong, loss giảm, không OOM, dự đoán đúng hệ toạ độ ảnh (thử khô §3), kiểm vai trò (b) + chia theo nhóm (d) qua trong bước `data`.
- val mAP50 rất thấp (0,04–0,06) — đúng kỳ vọng với 26–41 ảnh; L100 > L50 trên valid (chỉ 11 ảnh — không dùng để quyết Q2).
- Dự đoán đã lưu `runs/LVL-EXP-051/preds_{L50,L100}.jsonl` (valid + GT3 24 + gold_dev 50).
### 4b. Chấm GT3 + gold_dev (V0 2026-10-24 17:00 UTC; [results/score.json](results/score.json) · [results/score.md](results/score.md); ngưỡng chọn trên valid: L50 0,15 · L100 0,05; gold_dev bỏ 6 ảnh gần trùng train)
| Cấu hình | GT3 F1 (P · R) | gold_dev GT2 F1 | gold_dev sạch F1 |
|---|---|---|---|
| RF-DETR L50 | **0,023** (0,039 · 0,016) | 0,111 | 0,122 |
| RF-DETR L100 | **0,029** (0,036 · 0,025) | 0,018 | 0,020 |
| nháp S4 + S5 top 3 | **0,064** (0,091 · 0,049) | 0,358 | — |

- **Q2 (luật khoá): ΔF1 GT3 L100 − L50 = +0,006 [−0,030; +0,052] → KHÔNG_THÊM** — nhưng cả hai mức sát 0 (hiệu ứng sàn): luật không phân biệt được "thêm nhãn vô ích" với "model chưa học được gì" → đọc là **pilot quá nhỏ để trả lời Q2**.
- **Q3:** RF-DETR (41 ảnh) **kém** nháp S4 + S5 trên GT3 và gold_dev → không thay nháp (đúng luật slide James).
- **Chẩn đoán phụ (chọn SAU khi xem số — chỉ để hiểu, không thay kết quả khoá):** box GT3 **mảnh và dài** — cạnh ngắn trung vị **21,9 px** (gold v1: 42,0 px), dài 113 px, 5,1 box / ảnh (gold v1: 3,8) — Andy vẽ theo DEC-001 bám sợi; ô lưới bản đồ ~46 px → **IoU 0,3 gần như không đạt dù đề xuất đúng chỗ**. Ghép lỏng (tâm đề xuất trong box Andy / tâm box Andy trong đề xuất): nháp S4 + S5 top 3 **56 % đề xuất rơi trong box Andy** (P chặt 0,09) nhưng chỉ **21 % box Andy được chạm** · RF-DETR L50: 80 % đề xuất trong box Andy, 9 % box Andy được chạm · L100: 18 % / 4 %. → thước IoU 0,3 **không hợp** với kiểu box DEC-001; recall thật vẫn thấp.


## 5. Kết luận: Q1 ĐẠT · Q2 KHÔNG_THÊM theo luật (hiệu ứng sàn — chưa trả lời được) · Q3 RF-DETR kém nháp bản đồ
- Đường ống Stage 2 chạy thật trên nhãn LineVue (5 phút / mức, 4,6 GB).
- 41 ảnh / 130 box quá ít cho RF-DETR: F1 GT3 ~0,03, thấp hơn nháp bản đồ. Muốn RF-DETR có ý nghĩa cần **nhiều nhãn hơn, đa dạng lớp hơn** (Stage 1 trên ảnh anomaly — QĐ 115) — không phải thêm cùng loại ảnh "good".
- Thước IoU 0,3 không hợp kiểu box DEC-001 (cạnh ngắn ~22 px) → phải sửa thước trước khi so tiếp (CA-051).

## 6. Đánh giá, bài học
(chưa chạy)

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-24 | §4b chấm GT3 + gold_dev; §5 kết luận (Andy #1590) |
| v1.1 | 2026-10-24 | §4a train L50 / L100 (Andy #1589 điều kiện a): Q1 ĐẠT; dự đoán đã lưu; Q2 / Q3 chờ GT3 |
| v1.0 | 2026-10-24 | **APPROVED** (Andy #1588 "ok duyệt"); `config.yaml` + `exp051.py` (data / train / predict / score; `--dry` ghi `runs/LVL-EXP-051/dry/`); train thật chờ điều kiện (a) |
| v0.1 | 2026-10-24 | Kế hoạch (QĐ 115, Andy #1586) + dữ liệu kiểm CT-064 — DRAFT chờ Andy duyệt + điều kiện (a) |
