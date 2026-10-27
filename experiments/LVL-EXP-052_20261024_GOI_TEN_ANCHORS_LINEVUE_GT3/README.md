# LVL-EXP-052 — Gọi tên lỗi bằng ảnh mẫu (R8, bản gọn): giữ cấu hình EXP-053, đo top-3 trên **box nháp RF-DETR** (đường thật pipeline) và trên box Andy, VALID
ID: LVL-EXP-052 | Version: v1.2 | Status: APPROVED | Date: 2026-10-27
Truy vết: slide James ô 1 *"Define class — Type, **anchors**, prompts"* (SL1-1) → SRS-CS-001 · SRS §5b D-12 · [FID-018 v1.5](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4.3 dòng **R8** (QĐ 141) · [FID-015 v1.0](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) (APPROVED — nhánh A) · QĐ 134 (tên = Class Card + ảnh mẫu; tên RF-DETR / GPT chỉ là ứng viên) · **QĐ 154** (D2′ — [nguồn](../../docs/records/source/20261027_andy_qd154_ke_hoach_sau_cons048.md)) · [LVL-CONS-048](../../docs/records/consultations/LVL-CONS-048_20261027_DANH_GIA_EXP056_VA_KE_HOACH.md) P6 / G14 / T12 · [LVL-RPT-033](../../docs/records/reports/LVL-RPT-033_20261027_BAO_CAO_CAI_TIEN_SAU_EXP056/README.md) §I ưu tiên 5 · mốc [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) §9 · [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) §4h (6b)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-052 -- python experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/exp052.py <bước>` | Phần nặng: `runs/LVL-EXP-052/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Trả lời **một câu cho D3 (EXP-057):** khi box là **nháp RF-DETR** (không phải box Andy), ảnh mẫu còn gợi ý đúng tên trong **top-3** không? Đầu ra pipeline = top-3 tên gợi ý trong CVAT, người **chọn** (QĐ 134) |
| Vì sao | EXP-053 (V1 §9): logistic top-1 0,48 / top-3 0,80, kNN top-3 0,83 — nhưng **(1) trên box Andy** (box hoàn hảo), **(2)** C0 vs C1 chỉ so trên GT3 (chọn sau khi xem), **(3)** ảnh mẫu chung video GT3 12 / 13. Trên nháp: RF-DETR tự gọi tên top-1 0,43 ≈ đoán 1 lớp 0,38; đúng chỗ + đúng tên ~20 % vết (EXP-056 §4h (6b)) — **chưa đo ảnh mẫu trên nháp** (CONS-048 P6 / T12) |
| Chỉ số | **Chính:** top-3 trên **nháp R1-tile đúng chỗ** (VALID) · phụ: top-1 · top-1 macro 4 lớp chính · recall từng lớp · ma trận nhầm · cùng chỉ số trên box Andy (VALID) để so EXP-053 |
| Đầu vào | Ảnh mẫu = sổ mục đích `nhan_train+anh_mau` (**112 ảnh / 847 box**, bảng dữ liệu 27/10) **bỏ mọi ảnh VALID** (+ ảnh GT3 / I-gold không có trong sổ này) · VALID 15 ảnh / 3 video / 172 vết (manifest khoá sha `52f1a1e1…`) · nháp R1-tile checkpoint cuối đã lưu `runs/LVL-EXP-056/chinh_thuc/preds_R1-tile_last_valid.json` (QĐ 152, không dự đoán lại) |
| Đầu ra | `results/data.json` · `results/cv.json` + **`results/selection.json` (khoá trước khi chấm)** · `results/score_valid.json` · hình ma trận nhầm |
| Độ chính xác / Ổn chưa | **V0 27/10:** nháp R1-tile top-1 0,427 / top-3 0,83 · mốc "3 lớp đông nhất" top-3 0,97 → **INCONCLUSIVE** (§5) |
| So với | mốc **đoán 1 lớp đông nhất** + **xáo nhãn ảnh mẫu** · RF-DETR tự gọi tên (top-1 0,43 trên cùng nháp) · EXP-053 (box Andy GT3, tham khảo — khác tập) |
| Cải thiện | cấu hình khoá → top-3 gợi ý cho EXP-057 (D3); nếu KHÔNG ĐẠT → mới mở lưới cấu hình / nhánh VLM (§2.5) |

## 1. Mục tiêu
FID-018 §3.4.3 R8: gọi tên là bước cuối của annotation (box → mask → OBB → **tên**). Câu hỏi: trên **nháp thật** của nguồn đã chốt (R1-tile, QĐ 152), ảnh mẫu có đưa tên đúng vào top-3 đủ thường để người chỉ cần **chọn** không?

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Cấu hình — giữ của EXP-053, không dò:** vector **DINOv2-small**, crop **E-crop0** (vuông 448, đệm xám) quanh box · hai bộ phân loại có sẵn: **C0** kNN `S-knn` (K = tất cả ảnh mẫu / lớp) · **C1** logistic `C = 1`, `class_weight = balanced`, `max_iter = 2000`, seed 0 (`experiments/LVL-EXP-053…/config.yaml` `goi_ten`).
**2.2 Chọn C0 hay C1 (không nhìn VALID / GT3):** kiểm chéo **bỏ-một-video** (`run`) trên ảnh mẫu (đã bỏ ảnh VALID); điểm = **top-3 box trung bình theo video**; hoà (< 0,02) → top-1 macro cao hơn → hoà nữa → C0 (rẻ hơn). Ghi `selection.json` **trước** khi chấm VALID.
**2.3 Đo trên VALID (cấu hình khoá, một lần):**
- **(a) nháp R1-tile đúng chỗ** — cặp ghép tâm 1–1 nháp ↔ vết Andy @ K = 10 (cùng luật EXP-056; V0 §4h (6b): 89 cặp); crop E-crop0 quanh **box nháp**; tên đúng = lớp vết Andy ghép.
- **(b) box Andy** — 172 vết lỗi VALID (bỏ shadow / unsure); để so với EXP-053 và tách "lỗi do box lệch" khỏi "lỗi do ảnh mẫu".

| Tiêu chí (trên (a) nháp) | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| Đủ dùng làm gợi ý | top-3 | **≥ 0,80** (theo EXP-053 0,80–0,83 — **Andy chốt QĐ 156**) và cận dưới KTC 95 % (bootstrap theo 3 video) > mốc đoán 1 lớp top-3 | cặp nháp đúng chỗ |
| Hơn RF-DETR tự gọi tên | top-1 | > 0,43 (RF-DETR R1-tile trên cùng cặp — EXP-056 §4h (6b)) **và** > xáo nhãn | cặp |

ĐẠT = cả hai dòng · KHÔNG ĐẠT = top-3 < 0,70 · còn lại INCONCLUSIVE. Lớp < 10 vết trên VALID → `NOT_EVALUABLE` (discoloration 1 · welded 0 · other 0).
**2.4 Không chấm GT3** (ảnh mẫu chung 12 / 13 video GT3 — không thêm thông tin, chỉ lạc quan). **Mở rộng sau E2 (mô tả):** khi có dự đoán ngoài-phần của kiểm chéo 100 ảnh (RPT-033 §I), đo lại (a) trên đó — ảnh mẫu bỏ ảnh của phần đang chấm.
**2.5 Chỉ khi KHÔNG ĐẠT:** mở lưới v0.3 (E-crop2 ngữ cảnh × DINOv2-base) chọn bằng cùng kiểm chéo; nhánh B (VLM xem ảnh mẫu, B-GPT cần Andy `--confirm-cost`). Không mở trước.
**2.6 Giới hạn ghi trước:** VALID 3 video → KTC rộng · lớp hiếm ít ảnh mẫu (discoloration 14 · welded 21 box) · chỉ đo tên **trên nháp đúng chỗ** (nháp sai chỗ không có tên đúng để chấm).

## 3. Cách chạy (code viết sau khi duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `data` | CPU | ảnh mẫu từ sổ mục đích (`nhan_train+anh_mau`), bỏ ảnh VALID · kiểm rò (chung ảnh với VALID / GT3 / I-gold = 0) · đếm theo lớp + theo video | `results/data.json` |
| `embed` | GPU (nhẹ) | vector E-crop0 DINOv2-small cho box ảnh mẫu + box Andy VALID + box nháp R1-tile VALID | `runs/LVL-EXP-052/emb_*.npz` |
| `cv` | CPU | bỏ-một-video C0 vs C1 → chọn → **khoá** | `results/cv.json` · `results/selection.json` |
| `score` | CPU | (a) nháp + (b) box Andy, một lần | `results/score_valid.json` + hình |

Chi phí (V3): GPU vài phút (1 backbone, 1 crop) · 0 USD · **Andy 0 công**. Không đổi code `class_card` / pipeline cho tới khi Andy duyệt kết quả.

## 4. Kết quả
**V0, 2026-10-27 15:25–15:26 UTC** ([exp052.py](exp052.py) → [results/](results/); `RUN_INFO.json` qua `run_exp.py`).
- **Dữ liệu** (`results/data.json`): ảnh mẫu **91 ảnh / 652 box lỗi** (sổ mục đích `nhan_train+anh_mau` bỏ 15 ảnh VALID; bỏ shadow) — crushed 266 · long_scratch 155 · mold 124 · deposit 61 · welded 21 · discoloration 13 · other 12; rò chung VALID / GT3 / I-gold = **0 / 0 / 0**. 913 vector (652 + 172 box Andy + 89 nháp).
- **Chọn — kiểm chéo bỏ-một-video trên ảnh mẫu** (`results/cv.json`, khoá `results/selection.json` trước khi chấm): top-3 TB video C0 kNN **0,72** · C1 logistic **0,75** → chọn **C1 logistic** (≥ 0,02).
- **Chấm VALID một lần** (`results/score_valid.json`):

| Tập | n | top-1 | top-3 [KTC video] | top-1 macro | Mốc 3 lớp đông nhất (top-3) | Mốc 1 lớp (top-1) | Xáo nhãn top-1 / top-3 | RF-DETR tự gọi top-1 |
|---|---|---|---|---|---|---|---|---|
| **(a) nháp R1-tile đúng chỗ** | 89 | **0,427** | **0,83** [0,75; 0,85] | 0,39 | **0,97** | 0,38 | 0,13 / 0,54 | 0,427 |
| (b) box Andy | 172 | 0,40 | 0,84 [0,44; 0,87] | 0,34 | 0,94 | 0,37 | 0,13 / 0,53 | — |

Theo lớp (a): crushed 0,56 · long_scratch 0,45 · deposit 0,33 (3) · **mold 0,22**; nhầm chính: mold → long_scratch 9 · crushed → other 8 · long_scratch → other 7. (b): mold → other 14 / → long_scratch 14 · crushed → other 15.

**So với kết quả gọi tên cao nhất trước đó — EXP-053 (25/10, V0 `experiments/LVL-EXP-053…/results/score.json` `ten_oracle`; Andy #1964):**

| | EXP-053 (25/10) | **EXP-052 (27/10)** |
|---|---|---|
| Tập chấm | GT3 24 ảnh / 254 box Andy | VALID 15 ảnh / 172 box Andy + 89 nháp R1-tile |
| Ảnh mẫu | A-mới 112 ảnh / 679 box — **chung 12 / 13 video với GT3** | 91 ảnh / 652 box — **bỏ ảnh VALID** (video VALID không có ảnh mẫu khác) |
| Chọn cấu hình | chọn tay, so trên GT3 | kiểm chéo bỏ-một-video trên ảnh mẫu, khoá trước |
| Logistic top-1 / top-3 / macro (box Andy) | **0,48** / 0,80 / **0,54** | 0,40 / 0,84 / 0,34 |
| kNN top-1 / top-3 (box Andy) | 0,41 / **0,83** | (không chọn — kiểm chéo 0,72 < 0,75) |
| Mốc lớp đông nhất (top-1) | 0,32 (mold) | 0,37 |
| **Hơn mốc (top-1)** | **+0,16** | **+0,03** |
| Xáo nhãn top-1 / top-3 | 0,19 / 0,59 (A-mới) · A-cũ xáo nhãn top-3 **0,82** | 0,13 / 0,53 |
| Trên nháp R1-tile | — (N3: đúng chỗ + đúng tên 8 %) | top-1 0,427 / top-3 0,83 |

**Khác ở đâu:** top-3 ~0,80–0,84 ở **cả hai** — và ở cả hai tập top-3 gần như mặc nhiên (GT3: xáo nhãn A-cũ vẫn 0,82; VALID: mốc 3 lớp đông nhất 0,94–0,97) → **top-3 không phải bằng chứng gọi tên tốt**. Khác thật nằm ở **top-1 hơn mốc: +0,16 (25/10) → +0,03 (27/10)**. Giả thuyết (V3, chưa kiểm — không chấm GT3 theo §2.4): (1) EXP-053 ảnh mẫu **chung video** với GT3 (cùng sợi cáp, cùng ánh sáng → "nhớ" lượt, lạc quan); (2) cấu hình EXP-053 chọn khi đã nhìn GT3; (3) khác tập (GT3 deposit 46 vết vs VALID 10). → Số 0,48 hôm 25/10 **không lặp lại** được khi tách lượt quay.

![Hình 1. Gọi tên bằng ảnh mẫu — EXP-053 (GT3, 25/10) vs EXP-052 (VALID, 27/10): top-1, top-3, mốc đoán 1 lớp, xáo nhãn](figs/fig1_so_sanh_goi_ten.png)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT / INCONCLUSIVE
**INCONCLUSIVE** (tiêu chí §2.3): top-3 nháp 0,83 ≥ 0,80 nhưng KTC dưới 0,75 **< mốc "luôn gợi ý 3 lớp đông nhất" 0,97** ✘ · top-1 0,427 **= RF-DETR tự gọi 0,427** (không hơn) ✘; không < 0,70 nên không KHÔNG ĐẠT.
**Đọc:** VALID gần như chỉ 4 lớp (crushed · long_scratch · mold · deposit) → **top-3 gần như mặc nhiên đúng**, chỉ số này không phân biệt cách gọi tên; top-1 ảnh mẫu = RF-DETR = chỉ hơn đoán 1 lớp ~0,05. Trên box Andy cũng vậy (0,40 / 0,84 vs mốc 0,94) → **không phải do box nháp lệch, mà do đặc trưng DINOv2 crop chưa phân biệt lớp LineVue** (mold ↔ long_scratch ↔ crushed). EXP-053 top-1 0,48 (GT3) không lặp lại trên VALID (khác tập, ảnh mẫu không còn chung video với tập chấm). `other` (12 box ảnh mẫu) hút nhầm.
**Hệ quả cho pipeline (đề xuất — Andy quyết):** D3 / CVAT dùng **danh sách lớp thứ tự cố định** (crushed → long_scratch → mold → deposit → …) cho người chọn, kèm tên RF-DETR / ảnh mẫu chỉ làm gợi ý mặc định; **không đầu tư thêm module gọi tên** ở giai đoạn này. §2.5 (lưới cấu hình / VLM) chỉ mở khi KHÔNG ĐẠT → **không mở**. Gọi tên mold là vấn đề dữ liệu / định nghĩa lớp (K10 — hỏi James / khách), không phải cấu hình.

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không dò lưới 12 cấu hình trước (v0.3) — EXP-053 đã có cấu hình chạy được; câu hỏi chưa trả lời là **box nháp**, không phải cấu hình (Andy #1956 / #1957) · không chọn trên GT3 / VALID (QĐ 142) · không dùng gold v1 / v2 / GT3 / I-gold làm ảnh mẫu (FID-015 §9, CA-052, QĐ 149) · không dùng tên RF-DETR / GPT làm tên chính (QĐ 134; EXP-056 §4h (6b)).

## 7. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-27 | Báo cáo (Andy #1964 "đã báo cáo D2 chưa? có khác gì name kết quả hôm qua cao nhất"): bảng so EXP-053 (top-1 hơn mốc +0,16 → +0,03; top-3 mặc nhiên ở cả hai) + Hình 1 + Word `report_v1.2.docx` (`make_report.py`) |
| v1.1 | 2026-10-27 | Chạy (QĐ 156): ảnh mẫu 91 / 652 · chọn C1 logistic (kiểm chéo) · VALID nháp top-1 0,427 / top-3 0,83 vs mốc 3 lớp 0,97 → **INCONCLUSIVE**; đề xuất danh sách lớp cố định cho D3 |
| v1.0 | 2026-10-27 | **APPROVED** — Andy #1959 "ok vậy cập nhật vào báo cáo và kế hoạch chạy theo kế hoạch" (QĐ 156); nội dung = v0.4, ngưỡng top-3 ≥ 0,80 chốt |
| v0.4 | 2026-10-27 | **Bản gọn D2′** (QĐ 154; Andy #1956 "D2 thử nghiệm trước đã làm khá tốt — vậy thử D2 là gì?" → #1957 "ok"): giữ cấu hình EXP-053 (DINOv2-small E-crop0; C0 vs C1 chọn bằng kiểm chéo bỏ-một-video trên ảnh mẫu); **chỉ số chính = top-3 trên nháp R1-tile đúng chỗ** (VALID) + box Andy; ảnh mẫu 112 / 847 box (bảng 27/10) bỏ VALID; bỏ GT3; lưới 12 cấu hình / nhánh B chỉ khi KHÔNG ĐẠT |
| v0.3 | 2026-10-26 | **Viết lại thành R8** (FID-018 v1.4 §3.4.3; QĐ 146 D2; Andy #1853 "Gọi tên R8 … code ngay"): lưới 12 cấu hình chọn bằng kiểm chéo bỏ-một-video trên ảnh mẫu → khoá → VALID / GT3 một lần; chỉ số chính top-3 + top-1 macro 4 lớp; nhánh B có điều kiện, bỏ D (EXP-056 §4f) |
| v0.2 | 2026-10-24 | Andy #1614: thêm nhánh **B-Qwen / B-GPT / B0** (ảnh mẫu từng lớp trong prompt VLM), **C** (logistic trên DINOv2), **D** (RF-DETR nhiều lớp); mọi nhánh cùng ảnh mẫu A1, cùng GT3, chấm một lần · **bỏ gold v1 khỏi ảnh mẫu** (FID-015 §9 — CA-052) |
| v0.1 | 2026-10-24 | Nháp đầu (Andy #1609) — chỉ nhánh A, ảnh mẫu A1 + gold v1 (sai, CA-052) |
