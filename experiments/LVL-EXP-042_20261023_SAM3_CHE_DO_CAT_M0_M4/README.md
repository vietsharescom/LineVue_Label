# LVL-EXP-042 — SAM 3 chế độ cắt M0–M4: cùng ảnh, cùng box, đo mask có điều kiện và đầu–cuối
ID: LVL-EXP-042 | Version: v0.4 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-CS-007 · SRS-ST1-003 · [3 slide James](../../docs/records/source/20261009_james_slides/all.jpg) ô 4 ("SAM 3 makes masks — Box prompt → mask → OBB") · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.5 F5 + T5 (APPROVED, QĐ 97) · [EXP-041](../LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4c (A3 0,71 / A4 0,62) · CONS-039 P15 / G15 / Q-F5 · CONS-040 Y10 · CA-044
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-042 -- python experiments/LVL-EXP-042_20261023_SAM3_CHE_DO_CAT_M0_M4/exp042.py <check_inputs|gpu_check|run|score|diag>` | Phần nặng: `runs/LVL-EXP-042/` (ngoài git)

> **Phạm vi duyệt:** Andy #1475 "ok gpu_check" → `gpu_check`. Andy #1477 "tôi đi ngủ · claude làm xong báo cáo theo chuẩn" → Claude **hiểu** là chạy hết `run` + `score` với Q1–Q3 **theo đề xuất §6b** — **Andy xác nhận lại**. Mọi kết quả là dev; **không đổi mặc định SAM 3**. Status giữ APPROVED (chưa DONE) vì kết luận chờ thước độc lập (§6).

> Mọi số dưới đây là **V0** (đọc / chạy trong phiên 2026-10-23): `check_inputs` 04:16 UTC (CPU, ngoài `run_exp.py` vì README chưa duyệt) · `gpu_check` 04:27 · `run` 04:30–04:47 (17,5 phút, 2.630 / 2.630 lượt) · `score` 04:47 · `diag` 04:51 UTC (đều qua `run_exp.py`, log `runs/LVL-EXP-042/stdout_*.log`).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chọn cách đưa ảnh cho SAM 3 (cả khung ép méo · crop chữ nhật · ô vuông 6× / 3× · ô vuông tự dựng tensor), đo **cùng ảnh, cùng box, cùng luật ghép** trên 50 ảnh gold_dev. Thay cho so sánh cũ 0,71 vs 0,62 |
| Chỉ số | Mask từ prompt cho trước (bảng E10): **mIoU** + Dice + tỉ lệ vật IoU ≥ 0,5 / ≥ 0,75, KTC 95 % theo đơn vị vật lý, Δ mIoU cặp so M0. Phụ: đầu–cuối trên box GPT S2 (phễu tầng 2 → 3) |
| Đầu vào | 50 ảnh gold_dev (45 lỗi / 5 Good) · 188 box gold có mask · 75 box GPT S2 |
| Đầu ra | 2.630 mask (263 box × 5 chế độ × 2 biến thể) · [f5.json](results/f5.json) · [diag.json](results/diag.json) · 4 hình |
| Độ chính xác | Trên mask gold v1: M0 **0,801** [0,782; 0,821] · M2 = M4 0,628 · M3 0,608 · M1 0,563. Nhưng **186 / 188 mask gold = mask SAM 3 cả khung (M0) của EXP-038** → thước **vòng tròn**, nghiêng M0 |
| Ổn chưa | **CHƯA KẾT LUẬN ĐƯỢC** chế độ nào cho mask tốt hơn — thước không độc lập (CA-044). Đã chứng minh: hình học cắt đúng (T5 hai tầng PASS), processor không biến đổi lần hai (M2 = M4 526 / 526 mask), multimask không giúp |
| So với | M0 = cách hiện tại (EXP-041 A3) |
| Cải thiện | (1) đo lại trên **mask độc lập** — tái dùng 2.630 mask đã có, chỉ chấm lại, không cần GPU · (2) đính chính số cũ EXP-041 (0,71 / 0,62 cũng vòng tròn) · (3) giữ M0 cho tới khi có thước độc lập (§6) |

## 1. Mục tiêu
1. Trả lời FID-017 Q7 / CONS-039 P15: ô vuông quanh box (kiểu thành viên nhóm, 6×) có cho mask tốt hơn cả khung không, khi đo **cùng ảnh, cùng box**?
2. Tách hai câu hỏi (CONS-039 Q-F5): (a) mask có tốt hơn **khi box đúng** không; (b) có thêm **vết tìm được** sau mask trên box nháp thật (GPT S2) không.
3. Kiểm lỗi biến đổi toạ độ / kích thước lần hai do bộ xử lý SAM 3 (M4 so M2).

**Không trả lời:** chế độ nào tốt nhất cho khách. Số trên gold v1 là **dev** (đã dùng ≥ 15 lần, lệch nguồn). **Không chạy gì trên `inspection_14` / gold_final** (QĐ 101).

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy)
**Chế độ** ([src/lvl/sam3_mode.py](../../src/lvl/sam3_mode.py), đúng bảng FID-017 §3.5):
| Mã | Ảnh đưa SAM 3 | V0 trên 263 box (`check_inputs`) |
|---|---|---|
| M0 | cả khung 1920 × 1080, bộ xử lý ép về 1008² (k ≈ 0,53 × 0,93) | hiện tại |
| M1 | crop chữ nhật, lề 1× cạnh box mỗi phía (cắt bớt ở mép), resize thẳng 1008² | 94 bị cắt ở mép · k 0,93–19,8 |
| M2 | ô vuông `s = max(6 × cạnh dài, 256)`, `s ≤ 1080`, dịch vào trong, phóng giữ tỉ lệ | 77 bị chặn `s = 1080` · 164 dịch · k 0,93–3,94 |
| M3 | như M2, 3× | 22 bị chặn · 105 dịch |
| M4 | như M2, tự dựng tensor 1008² (rescale + normalize theo `image_processor`), `original_sizes = [[1008, 1008]]` | như M2 |

Biến thể: **single** (1 mask / box, như hiện tại) và **multimask** (3 mask, chọn `iou_scores` cao nhất, không chọn theo gold).

**Bước kiểm trước (K):**
| K | Kiểm | Kết quả |
|---|---|---|
| K-F5a | gold dev 188 box đều có mask · S2 75 box / 31 ảnh | ✅ V0 |
| K-F5b | 0,71 / 0,62 có cùng ảnh, box, luật ghép không? Tính lại từ `runs/LVL-EXP-041/ladder_sam.jsonl` | ✅ cùng box · A3 0,7062 / A4 0,6216 · chỉ n = 14 cặp |
| K-F5c | T5 tầng 2 (`gpu_check`): hình tổng hợp qua processor thật IoU ≥ 0,9 ở M1–M4 · M0 tái lập 5 ảnh | ✅ PASS (§4.1) |
| T5 tầng 1 | hình học `A` / `A⁻¹` ≤ 1 px, gồm chạm mép, `s` bị chặn, làm tròn, đường chéo mảnh | ✅ [tests/test_lvl_sam3_mode.py](../../tests/test_lvl_sam3_mode.py) 81 test |
| **K-F5d (thiếu — CA-044)** | **mask gold có sinh từ chính model đang đo không?** | ❌ **không có trong kế hoạch v0.1**; kiểm sau khi chạy (`diag`): **có** — §4.3 |

**Tiêu chí chọn chế độ (dev, nội bộ):**
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C1 mask có điều kiện tốt hơn | Δ mIoU cặp (X − M0 single) trên 188 box gold | cận dưới KTC 95 % > 0 | vùng gold, bootstrap theo đơn vị vật lý |
| C2 không mất vết đầu–cuối | phễu S2 tầng 3 (mask IoU ≥ 0,5) | X ≥ M0 (số đếm) | vết gold |
| C3 không hỏng theo cỡ | mIoU nhóm `nho_<43` (19 box) và `lon_>180` (39 box) | không thấp hơn M0 quá 0,05 | vùng gold |
- Đạt C1 + C2 + C3 → ứng viên. Không ứng viên → **giữ M0**. Không đổi mặc định khi chưa có quyết định của Andy.

## 3. Cách chạy
- Dữ liệu: LVL-DS-002, `data/clean/LineVue_v1`. Gold dev qua `exp041.gold_dev()` (kiểm hash `b1467104…`). Box S2 qua `exp041._s2_preds()`. Đơn vị bootstrap = `physical_unit_id` (manifest v4).
- Model: `facebook/sam3` fp16 (`D:/Auto_Label/models/sam3`, revision `3c879f39…`). Licence: `linevue.project.yaml` không có khối `model_licences.sam3` → theo **QĐ 78** (Andy #1201: thử nghiệm nội bộ, không giao khách); `gpu_check.json` ghi `basis` + revision + sha256 `LICENSE`. Box gold làm prompt **chỉ trong phép đo này**; không ghi vào kho dự án `preds/`.
- [config.yaml](config.yaml) · seed 42 · `check_inputs` → `gpu_check` → `run` (ghi tiếp được) → `score` → `diag` (thêm sau khi thấy kết quả ngược giả thuyết). Hình: `fig042.py` · Word: `make_report.py --ver v0.3`.
- GPU RTX 2060: 2.630 lượt SAM 3 trong **17,5 phút**. **0 USD.**
- Code mới: `src/lvl/sam3_mode.py` · `sam3_run.py` thêm 2 chỗ (`_embed` nhận `{"pixels": …}` cho M4; `box_multimask`, mặc định `False` — hành vi cũ không đổi).

## 4. Kết quả
### 4.1 Kiểm hình học + processor (K-F5c) — PASS
[results/gpu_check.json](results/gpu_check.json) · RTX 2060 · transformers 5.14.1 · torch 2.13.0+cu130:
| Hình tổng hợp (nền phẳng) | M1 | M2 | M3 | M4 |
|---|---|---|---|---|
| giữa nhỏ 42 × 30 | 0,994 | 1,000 | 1,000 | 1,000 |
| chạm mép 35 × 28 | 1,000 | 1,000 | 1,000 | 1,000 |
| lớn bị chặn 300 × 700 | 0,996 | 0,995 | 0,995 | 0,995 |
| dọc mảnh 14 × 860 | 0,999 | 0,931 | 0,931 | 0,931 |
- Mọi ô ≥ 0,9. Thấp nhất: box dọc mảnh ở M2–M4 (`s` bị chặn 1080 → thu nhỏ k = 0,93).
- **M0 tái lập:** 9 box / 5 ảnh, 2 lần giống hệt, IoU so mask A3 đã lưu = 1,000 cả 9.

### 4.2 mIoU trên mask gold v1 (đọc cùng §4.3 — thước vòng tròn)
[results/f5.json](results/f5.json) · [results/f5.md](results/f5.md):
| Chế độ (1 mask / box) | mIoU [KTC 95 %] | Dice | IoU ≥ 0,5 | IoU ≥ 0,75 | Δ mIoU so M0 [KTC] | S2: tầng 2 → 3 |
|---|---|---|---|---|---|---|
| **M0** cả khung | **0,801** [0,782; 0,821] | 0,883 | 97,9 % | 76,1 % | (mốc) | 52 → 50 |
| M1 crop chữ nhật | 0,563 [0,533; 0,591] | 0,703 | 67,6 % | 10,1 % | −0,238 [−0,270; −0,210] | 52 → 40 |
| M2 ô vuông 6× | 0,628 [0,600; 0,653] | 0,755 | 80,3 % | 21,8 % | −0,174 [−0,199; −0,151] | 52 → 45 |
| M3 ô vuông 3× | 0,608 [0,581; 0,632] | 0,743 | 76,6 % | 17,0 % | −0,194 [−0,216; −0,172] | 52 → 42 |
| M4 = M2 tensor tự dựng | 0,628 [0,600; 0,653] | 0,755 | 80,3 % | 21,8 % | −0,174 [−0,198; −0,151] | 52 → 45 |
- **Multimask** (chọn `iou_scores`) không giúp: M0 0,758 (Δ −0,043 [−0,059; −0,028]); M1–M4 ±0,002 so bản 1 mask.
- Theo cỡ vết (1 mask): M0 0,81 / 0,80 / 0,81 (nhỏ / vừa / lớn) · M2 0,63 / 0,60 / 0,72 — chế độ cắt kém đều ở mọi cỡ.
- Đầu–cuối trên box S2: tìm vùng **không đổi** giữa các chế độ (TP 58 · FP 17 · F1 @ 0,3 = 0,441, đúng vì box không đổi). mIoU trên cặp ghép: M0 **0,917** — cao hơn cả trên box gold (dấu hiệu vòng tròn mạnh nhất, §4.3).

![mIoU theo chế độ](figs/miou_modes.png)
![Δ mIoU so M0](figs/delta_vs_m0.png)
![mIoU theo cỡ vết](figs/by_size.png)

### 4.3 Chẩn đoán: thước không độc lập (CA-044)
Kết quả ngược giả thuyết → kiểm trước khi tin ([results/diag.json](results/diag.json)):
| Kiểm | Kết quả V0 | Nghĩa |
|---|---|---|
| Mask gold v1 so mask ứng viên EXP-038 (SAM 3 **cả khung**, `exp038.py` `seg.segment(img, …)`) | **186 / 188 IoU ≥ 0,99** · trung vị 1,000 · 2 / 188 < 0,5 | Khi duyệt CVAT, Andy giữ nguyên mask máy cho 186 vết → **"mask gold" = đầu ra M0**. Box gold lại suy từ mask (`box_source = derived_from_mask`) |
| Độ chính xác pixel (trung vị) | M0 0,95 · M1 0,95 · M2 0,93 · M3 0,94 | Mask chế độ cắt **không lệch vị trí** — không phải lỗi quy đổi toạ độ |
| Độ phủ pixel (trung vị) | M0 0,90 · M1 0,62 · M2 0,73 · M3 0,71 | Mask chế độ cắt **nhỏ hơn** mask M0 (diện tích 68–80 %) |
| Mask ngoài box (trung vị) | ≤ 0,4 % mọi chế độ | — |
| Mask gần rỗng (< 10 % diện tích box, **thước không phụ thuộc gold**) | M0 3 · M1 8 · M2 5 · M3 1 · M4 5 / 263 | Sập mask hiếm ở mọi chế độ; không phải nguyên nhân chính |
| M2 so M4 | 526 / 526 mask giống hệt | Processor **không** biến đổi lần hai |

Hình ví dụ (3 vết M0 hơn M2 nhiều nhất · 3 vết M2 hơn M0): có ca M2 sập gần rỗng trên vết tương phản thấp (hàng 1–3), có ca M2 bám vết tốt hơn còn M0 trượt ra ngoài (hàng 5–6). **Không phân xử được bằng gold v1** vì gold chính là M0.

![Ví dụ M0 vs M2](figs/examples_m0_m2.png)

## 5. Kết luận: CHƯA KẾT LUẬN ĐƯỢC
- **C1 / C2 / C3 không đánh giá được**: thước (mask gold v1) do chính M0 sinh ra trong 186 / 188 vết → mọi so sánh nghiêng M0. "M0 0,80 vs cắt 0,56–0,63" **không** chứng minh M0 tốt hơn.
- **Đã chứng minh được (không phụ thuộc gold):** hình học cắt + quy đổi đúng (T5 hai tầng); processor SAM 3 không biến đổi lần hai (M2 = M4); chế độ cắt cho mask nhỏ hơn M0 (~70–80 % diện tích), cùng độ chính xác pixel; multimask không giúp; sập mask hiếm ở mọi chế độ.
- **Giữ M0** làm mặc định (đúng luật §2 "không ứng viên → giữ M0") — lý do là **thiếu thước độc lập**, không phải M0 thắng.
- **Đính chính số cũ:** EXP-041 A3 0,71 / A4 0,62 và mọi "trần SAM 3" / mIoU mask trên gold v1 cũng đo bằng thước vòng tròn này → không dùng để so cách đưa ảnh cho SAM 3.

## 6. Đánh giá, bài học, đề xuất việc tiếp theo
**Bài học (CA-044):** trước khi dùng một tập gold làm thước cho model X, phải kiểm **gold có sinh từ X không** (provenance), không chỉ "cùng ảnh / box / luật ghép". Gold "người duyệt" từ ứng viên máy mà người không sửa = nhãn của máy. Đề xuất thêm K-check này vào mọi README EXP (AIMS §13.1, Andy duyệt).

**Vì sao không chọn M2 dù trực giác + thành viên nhóm cho là tốt hơn:** không có số độc lập ủng hộ; trên gold v1, M2 kém M0 nhưng gold v1 không xử được. Chọn M2 lúc này là đổi mặc định dựa trên ý kiến.

**Đề xuất việc tiếp theo (xếp theo giá trị / chi phí):**
| # | Việc | Chi phí | Cần Andy |
|---|---|---|---|
| 1 | **Mask độc lập trên LineVue**: Andy vẽ mask **mù** (không hiện mask máy) cho ~30–40 vết gold_dev chọn phân tầng theo cỡ + lớp → chấm lại **2.630 mask đã có** (bước `score` với gold mới) — **không cần chạy GPU lại** | ~45–60 phút Andy · CPU | Duyệt + thời gian vẽ |
| 2 | **Mask chuyên gia công khai Hydro** (LVL-DS-001, EXP-003 có mask chuyên gia độc lập): chạy M0–M4 trên box chuyên gia (8 vết / 20 ảnh — nhỏ, chỉ kiểm hướng) | ~5 phút GPU · 0 USD | README EXP mới (Andy duyệt) |
| 3 | **Đính chính** EXP-041 §4c (A3 / A4) + FID-017 §3.5 (Q1: M1 không tái lập 0,62; thước gold v1 vòng tròn) + thêm K-check nguồn gốc thước vào AIMS §13.1 | CPU, tài liệu | Duyệt sửa |
| 4 | Giữ M0 trong pipeline; khi có kết quả #1 / #2 → nếu một chế độ cắt thắng có KTC → `prep` + `CONFIG_LOCKED` (FID-008) | — | Quyết định sau #1 |
| 5 | Việc khác đang chờ (không phụ thuộc EXP-042): F3 README + T3 tái lập S3 / S4 bằng kho B0 (#1473) · F2 lô 1 cần giá token + "ok lô 1" (#1476) · điền 30 cặp `neighbor_review.csv` | — | Andy |

### 6a. Vì sao làm F5 (SAM 3) trước, không phải cải thiện Qwen (Andy #1478 / #1479)
Nguồn V0: FID-017 v1.2 §0 + §3.9 F8 · EXP-041 §4e / §4f · QĐ 96–100.
| Bước Qwen (F8) | Nội dung | Tình trạng 2026-10-23 |
|---|---|---|
| F8.0 Q0 | Qwen YES / NO trên ô khoanh sẵn quanh vết | **Đã làm 22/10 — PASS** AUROC 0,783 (fp16 0,812) |
| F8.0 Q1 | Qwen tự tìm box theo đường S2 (thẳng / xoay) | **Đã làm — cả hai FAIL** → dừng hướng Qwen tự tìm box (QĐ 96) |
| F8.1 mốc (Q3) | Qwen xác minh đề xuất bản đồ (cascade) | **Đã làm** — kết hợp hạng +0,042; lọc GPT S2 FAIL → luật V1-rank (QĐ 100) |
| F8.1 kết luận | V1-rank trên bản đồ F3 đã sửa + dev mới F8.5 | **Chặn:** F3 cần Andy audit kho ảnh lành B1; F8.5 cần F0 xong (Andy điền 30 cặp) |
| F8.2 / F8.3 | cách hỏi khác · fine-tune | §0: chỉ khi F8.1 có tín hiệu + Andy duyệt từng việc |
| F8.4 | audit mù gold v1 | cần công Andy ~30–60 phút |
- Đề xuất GPU đêm 23/10 (#1471, Andy "phiên này làm") chỉ gồm việc **không cần Andy ngồi**; không bước Qwen nào đủ điều kiện mà không cần dữ liệu của Andy → chọn F5.
- **Vênh trong FID-017:** §0 ghi F8.3 cần "F8.1 có tín hiệu"; §3.9 ghi "khi **Q0 hoặc** F8.1 cho thấy Qwen phân biệt được" (Q0 đã PASS). **Andy #1479 "ưu tiên qwen cải thiện ngay"** → mở bước Qwen làm được ngay (#1480), F5 tạm xếp sau.
- Giới hạn thời gian nhánh Qwen: F8.0 + F8.1 tối đa 4–6 ngày làm việc kể từ Q0 (22/10).

### 6b. Câu hỏi cho Andy (Claude đã chạy theo đề xuất — #1477, xác nhận lại)
| Q | Câu hỏi | Đề xuất (đã áp dụng) |
|---|---|---|
| Q1 | FID §3.5 ghi M1 "tái lập kết quả 0,62". Nhưng 0,62 (A4) là SAM 3 trên **ô Qwen** (dải cáp chia 3), không phải crop quanh box → M1 theo chữ FID không tái lập 0,62 | Giữ M1 như FID; K-F5b là phần tái lập; đính chính FID-017 §3.5 (đề xuất #3) |
| Q2 | Chạy multimask cho cả 5 chế độ? | Có (đã chạy, tổng 17,5 phút) |
| Q3 | Tiêu chí C1–C3? | Duyệt — nhưng trên gold v1 không đánh giá được (§5) |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Kế hoạch + K-F5a / K-F5b (CPU) + T5 tầng 1; chờ Andy duyệt mới chạy GPU (#1472) |
| v0.2 | 2026-10-23 | APPROVED phạm vi `gpu_check` (Andy #1475); gpu_check PASS |
| v0.3 | 2026-10-23 | `run` + `score` + `diag` (Andy #1477, Q1–Q3 theo đề xuất); phát hiện thước vòng tròn (CA-044) → CHƯA KẾT LUẬN; đề xuất việc tiếp theo §6; hình + `report_v0.3.docx` |
| v0.4 | 2026-10-23 | §6a vì sao làm F5 trước Qwen + tình trạng nhánh Qwen F8 (Andy #1479); Andy ưu tiên Qwen → F5 xếp sau; `report_v0.4.docx` |
