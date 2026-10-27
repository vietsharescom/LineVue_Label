# LVL-EXP-057 — Stage 0 vòng 2 trọn chuỗi: box nguồn mới → SAM 3 mask → OBB → tên top-3 → CVAT · micro-pilot 6 ảnh (cổng C) + annotation trọn bộ trên VALID (cổng B) → ô 5 thời điểm A
ID: LVL-EXP-057 | Version: v0.3 | Status: DRAFT | Date: 2026-10-27
Truy vết: slide James 1 ô 1–5 · SRS-CS-001…010 · SRS-P1-005 / 006 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4.4 (cổng B annotation · cổng C công người) · §3.4.5 bước 3 (micro-pilot "ngay khi có nguồn cải thiện đầu tiên", QĐ 142 / 143) · §4 A (trọn bộ predicted-box) · **QĐ 146** (D3, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · **QĐ 152** (R1-tile checkpoint cuối) · **QĐ 154** ([nguồn](../../docs/records/source/20261027_andy_qd154_ke_hoach_sau_cons048.md); [RPT-033](../../docs/records/reports/LVL-RPT-033_20261027_BAO_CAO_CAI_TIEN_SAU_EXP056/README.md) §I dòng D3: bỏ lọc box cả dải · nguồn R1-tile cuối · tên = ảnh mẫu D2, không lấy lớp RF-DETR) · **QĐ 155** (bỏ task 43 → đánh dấu mask / OBB trên nháp RF-DETR ở đây) · QĐ 156 · **QĐ 157** ([nguồn](../../docs/records/source/20261027_andy_qd157_ket_luan_cons049.md); [CONS-049](../../docs/records/consultations/LVL-CONS-049_20261027_GIAI_PHAP_TIEP_THEO_SAU_D9_REQUEST.md) §3: danh sách lớp cố định · rà toàn ảnh · toàn vẹn annotation · bộ nháp sai cài sẵn · ontology v1.5 đóng băng) · [FID-019 v1.1](../../docs/features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) (nguồn nháp D9 — `src/lvl/linevue_models.py`) · [RPT-034](../../docs/records/reports/LVL-RPT-034_20261027_D9_TICH_HOP_PIPELINE_VA_NHAP_LINEVUE/README.md) (chạy thử GPU nguồn nháp) · nguồn box [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) chính thức · tên [EXP-052](../LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/README.md) v1.2 · nối [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) (cùng chuỗi, nguồn cũ)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-057 -- python experiments/LVL-EXP-057_20261026_STAGE0_VONG2_TRON_CHUOI_MICROPILOT/exp057.py <bước>` | Phần nặng: `runs/LVL-EXP-057/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Lần đầu chạy **đúng chuỗi sẽ deploy** (code nguồn nháp D9 `linevue_models.build` — cùng code pipeline): ảnh → khung cáp → RF-DETR R1-tile ô dải cáp → mask SAM 3 M0 → OBB → (top-3 ảnh mẫu chỉ lưu metadata) → nháp **không lớp** trong CVAT, Andy chọn lớp (QĐ 157). Trả lời: (B) annotation trọn bộ trên VALID đạt mức nào · (C) Andy **sửa được** nháp trong CVAT không, không mất dữ liệu, và mất bao nhiêu phút so với vẽ tay (thăm dò, 6 ảnh) |
| Chỉ số | **B:** tỉ lệ vết có annotation hoàn chỉnh = đúng chỗ (ghép tâm 1–1) + tên top-1 đúng + mask đạt + OBB đạt (Andy đánh dấu) — VALID, theo lớp + gộp; tách % mask đạt / % OBB đạt; tên người chọn ∈ top-3 · **C:** phút / ảnh D (sửa nháp) vs M (vẽ tay) · ACCEPT / EDIT / DELETE / ADD · round-trip không mất dữ liệu · phụ: GPU giây / ảnh |
| Đầu vào | **Nguồn box khoá = RF-DETR Small R1-tile `last.ckpt`** EXP-056 chính thức (QĐ 152) · ô 512 px chồng 10 % · NMS 0,5 · **K = 10** · min_score 0,01 · **không** lọc box cả dải (QĐ 154) · SAM 3 M0 (QĐ 87) · OBB = `geometry.mask_obb` · **tên (QĐ 157 — phương án A):** nháp đẩy lên CVAT **không lớp** (`vung_nghi`, `needs_review`), Andy **chọn từ danh sách lớp đầy đủ** ontology **v1.5 đóng băng**; top-3 ảnh mẫu (bank `bank-9cc76e4f013b`, logistic — EXP-052) **chỉ lưu metadata trong tệp nháp, không hiện trên CVAT** (tránh mồi tên — rủi ro automation bias); **không** dùng lớp RF-DETR làm tên (chỉ ghi `cls_detector` để đo) · VALID 15 ảnh / 172 vết · micro-pilot 6 ảnh `hold` |
| Đầu ra | 2 task CVAT (đánh dấu VALID · micro-pilot) · `results/score_B.json` · `results/micropilot.json` · đề xuất ô 5 A (Andy xác nhận trước khi `decide.record`) |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | EXP-056 VALID (box, đã có) · trần = chuỗi chạy trên **box Andy** (mask / OBB / tên khi box đúng) · EXP-053 N3 (cùng chuỗi, nguồn cũ — chỉ mô tả, khác tập) |
| Cải thiện | ô 5 A = `PILOT_WITH_DRAFTS` + micro-pilot `KHA_THI` + D9 xong → **pilot nội bộ** (người duyệt 100 %, QĐ 154) → EXP-058 (M0 30 ảnh, giờ công) |

**Andy cần quyết khi duyệt** (Q1 đã chốt — QĐ 157: **(A)** danh sách lớp cố định; 3 / 3 tư vấn CONS-049 đồng ý):
| # | Câu hỏi | Đề xuất Claude | Vì sao |
|---|---|---|---|
| ~~Q1~~ | ~~Tên trên nháp (A) / (B)~~ | **(A) — QĐ 157** | EXP-052: top-1 0,43 ≈ mốc 0,38; top-3 0,83 < mốc 0,97 |
| Q2 | Micro-pilot: **2 cặp ảnh thư mục anomaly + 1 cặp good** (thay "ghép theo số box nguồn" của v0.1) | **Đồng ý** | K = 10 → mọi ảnh đều 10 nháp, "số box nguồn" không còn phân độ khó; chạy thử D9 5 ảnh ngẫu nhiên rơi cả 5 vào `good` (RPT-034 §2.3) |
| Q3 | Thêm bước **`cable`** (Qwen tách khung cáp, như EXP-054 / 056) cho 6 ảnh micro-pilot | **Đồng ý** | V0 27/10: `hold` còn 282 ảnh dùng được (170 anomaly) nhưng **0 ảnh có khung cáp** |
| Q4 | **Bộ nháp sai cài sẵn** (đo automation bias, QĐ 157): trong 3 ảnh D cài **2 nháp sai biết trước** — 1 box lệch khỏi vết (`shift_small`) + 1 box giả trên đoạn cáp sạch (Claude chọn vùng bằng mắt **trước** khi đẩy, ghi lý do) — Andy **không được báo** ảnh nào / mấy cái | **Đồng ý** — chỉ mô tả (bắt / không bắt từng nháp), **không ngưỡng** (chưa có baseline — GPT T11) | 3 / 3 tư vấn: automation bias = rủi ro số 1, chưa đo ở đâu |

## 1. Mục tiêu
EXP-054 / 055 / 056 chỉ thử **bước tìm box**. FID-018 §3.4.4 yêu cầu cổng B (annotation trọn bộ) và cổng C (công người) trước khi đi tiếp M0. EXP này nối lại cả chuỗi trên nguồn mới, **bằng chính code nguồn nháp của pipeline D9** (FID-019 — điều được đo = điều sẽ deploy), đúng hình dạng Phase 1A / 1B (QĐ 73). Kết quả + D9 = điều kiện **pilot nội bộ** (QĐ 154: "box → mask → OBB → top-3 → CVAT sửa được, không mất nhãn", người duyệt 100 %).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Phần B — annotation trọn bộ trên VALID:**
- Chạy chuỗi trên 15 ảnh VALID (nguồn khoá, K = 10 / ảnh) **và** trên box Andy (trần: mask / OBB / tên khi box đúng) → task CVAT đánh dấu `mask_dat` / `obb_dat` (label `kiem`, như task 43 EXP-053 — QĐ 155: thay task 43). Andy ước 25–35 phút → **× 3 ≈ 1,5 giờ (V3, CA-067)**.
- Đúng chỗ = ghép tâm 1–1 (CA-051); báo kèm IoU ≥ 0,3 (QĐ 154 / RPT-033 Q4). Đúng tên (B1 — năng lực máy, từ metadata, Andy không thấy) = top-1 ảnh mẫu = lớp vết; báo kèm top-3.

| Tiêu chí | Chỉ số | Luật (khoá) | Đơn vị |
|---|---|---|---|
| B1 trọn bộ (predicted-box) | tỉ lệ vết có annotation hoàn chỉnh (đúng chỗ 1–1 + tên top-1 đúng + mask đạt + OBB đạt) | **mô tả** — chưa có N3 trọn bộ trên VALID (task 43 bỏ, QĐ 155); EXP-053 N3 trên GT3 chỉ so "khác tập — mô tả" | vết |
| B2 theo lớp | % mask đạt · % OBB đạt (tách) trên box đúng chỗ, 4 lớp chính | báo; lớp giảm rõ so trần (box Andy) → ghi | box |
| B3 tên gợi ý (metadata, không hiện) | top-1 / top-3 ảnh mẫu trên box đúng chỗ · `cls` RF-DETR trên cùng box (chỉ đo) · **tên Andy chọn ∈ top-3 / = top-1 / ngoài danh sách** (CONS-045 Pilot P-9) — so **sau** khi Andy chọn, Andy không thấy gợi ý · top-1 **macro** + theo lớp (GPT T6) | mô tả | box |

Lớp < 10 vết → `NOT_EVALUABLE`. Mọi số ghi `PRODUCTIVITY_NOT_VERIFIED` tới khi có giờ công (EXP-058).

**2.2 Phần C — micro-pilot 6 ảnh (thăm dò, FID-018 §3.4.5 bước 3):**
- **Chọn TRƯỚC khi sinh nháp** (bước `select`, seed `20261026`, khoá `results/micropilot_select.json`): ảnh vai trò `hold` · **không** thuộc GT3 / VALID / video VALID (inspection_15 / 22 / 29) / sổ mục đích ảnh (ảnh mẫu, I-gold, dev, độc lập…) / `test`. V0 27/10: còn **282 ảnh** (170 anomaly · 112 good). **3 cặp, mỗi cặp cùng video + cùng thư mục khách: 2 cặp anomaly + 1 cặp good** (thư mục khách chỉ để phân tầng — FID-019 H8). Trong cặp, D / M chia theo seed. 6 ảnh này **loại khỏi** kho chọn M0 (EXP-058).
- Bước `cable` tách khung cáp cho 6 ảnh (Qwen, cách EXP-054 / 056 — V0 cả 6 chưa có khung).
- D = sửa nháp đầy đủ (box + mask + OBB, **không lớp** — Andy chọn từ danh sách v1.5, `needs_review`) + 2 nháp sai cài sẵn (Q4; manifest riêng `results/injected_manifest.json` — ID + loại + vùng thật; `injected_error` bị loại khỏi nhãn lưu, không vào train) · M = vẽ tay (task trống).
- **Rà toàn ảnh (GPT T8 (1)):** mỗi ảnh (D và M) Andy đặt tag `da_ra_toan_anh` khi đã tìm vết **ngoài** các box máy; thiếu tag → ảnh đó `INCONCLUSIVE`, không tính. Một task CVAT, thứ tự xen kẽ theo seed; Andy tự ghi phút mỗi ảnh (QĐ 142 — #1698). Andy ước 20–30 phút → **× 3 ≈ 1–1,5 giờ (V3)**.
- Ghi: phút D vs M · ACCEPT / EDIT / DELETE / ADD từng ảnh (`stage1.classify_ops`, CONS-045 Pilot P-7) · tên chọn ∈ top-3 · **round-trip:** sau `pull`, mọi nháp còn lại giữ hình học + top-3 + OBB (không mất), không lỗi đọc / ghi · audit mù 2 ảnh sau ≥ 1 ngày (tuỳ Andy).
- **Toàn vẹn annotation (GPT T8 (2)):** so tự động bản nháp đẩy lên ↔ bản kéo về **trước khi Andy sửa** (pull ngay sau push): lớp · hình học box / mask · OBB · thuộc tính · trạng thái review — phải **trùng 100 %**; sau khi sửa: mọi shape đọc được, không mất shape nào Andy giữ. Rollback model: đã có test (`test_lvl_pipeline_linevue`, V0) — D3 không giữ model nào nên không chạy rollback thật.
- **Automation bias (Q4, chỉ mô tả):** từng nháp cài sai → `bat` (Andy xoá / sửa đúng) · `khong_bat` (giữ nguyên) · số vết Andy thêm ngoài nháp trên ảnh D vs M.
- **Nhãn (khoá):** `KHA_THI` = toàn vẹn 100 % (0 nháp mất dữ liệu, 0 lỗi pull) **và** Andy trả lời "sửa được trong CVAT" cho cả 3 ảnh D **và** 6 / 6 ảnh có tag `da_ra_toan_anh` · `KHONG_KHA_THI` = lỗi toàn vẹn **hoặc** Andy "không sửa được / nhanh hơn xoá hết vẽ lại" ở ≥ 2 / 3 ảnh D · còn lại `INCONCLUSIVE`. Kết quả automation bias **không** vào nhãn (không ngưỡng). **Không kết luận nhanh / chậm** (6 ảnh) — phút D vs M chỉ mô tả, bằng chứng giờ công = EXP-058.
- **Pilot nội bộ mở khi (QĐ 157):** `KHA_THI` + D9 xong + Andy rà 100 % ảnh pilot + quay về vẽ tay được — **giới hạn**, không phải xác nhận chất lượng model hay tiết kiệm công.

**2.3 Ô 5 thời điểm A (`decide.record`) — luật FID-018 §4 A nguyên văn:** quyết **theo gộp (1 lớp `defect`)**, theo lớp chỉ mô tả: nguồn đi tiếp có nháp nếu **precision và recall** ghép tâm đều **không thua rõ** nguồn kia ("thua rõ" = KTC 95 % của hiệu ghép cặp không chứa 0); "≥ 50 % mask đạt" = **tín hiệu phụ**, không phải cổng cứng → `PILOT_WITH_DRAFTS` (+ nguồn) / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` — **chưa** phải YES chính thức. So nguồn: R1-tile cuối vs N3 trên VALID (số box đã có ở EXP-056 / 054 — không chạy lại). Ghi kèm nhãn micro-pilot. Andy xác nhận trước khi ghi (EXP-053: Andy "quá yếu, chưa good enough" #1782, CT-078).

**2.4 Mức đã biết trước khi chạy (V0 — để Andy không bất ngờ):** VALID R1-tile cuối: P 0,59 · R@10 0,52 (luật chạm) · cùng IoU ≥ 0,3 chỉ **31 %** vết có nháp khớp trong top 10 (CA-070) · **~4 nháp sai / ảnh**; R mold 0,38 / deposit 0,30; tên top-1 0,43 (RPT-034 v0.2 §2). Mask / OBB **chưa đo** — đây là phần mới của EXP này.

**2.5 Giới hạn:** VALID 3 video · một người vừa vẽ vừa đánh dấu · mask SAM 3 không có mask người làm gold (chỉ đạt / không) · 6 ảnh chỉ thăm dò · SAM 3 chỉ được dùng nội bộ (QĐ 78) — pilot nội bộ được, bàn giao khách chưa.

## 3. Cách chạy (code viết sau khi duyệt)
Mọi bước dựng nháp gọi `lvl.linevue_models.build` (cùng cấu hình như `scripts/linevue_d9_smoke.py`) + `stage1.prepare_drafts` / `cvat_shapes` / `push_task` / `pull_task` / `from_cvat` / `classify_ops` / `inject_errors` — **không viết lại** chuỗi trong script EXP. Phương án A: gọi nguồn với danh sách lớp nháp **rỗng** → mọi nháp `_region` + `needs_review`; cần thêm tuỳ chọn **ẩn thuộc tính gợi ý** trong `stage1.cvat_shapes` (hiện lớp chưa bật ghi `chua_ho_tro`) — sửa nhỏ + test trước khi chạy. Mỗi lần chạy ghi `provenance.json` (`draft_source`, `source_id` = `o5A_EXP-057`, `ontology_version` 1.5).

| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `select` | CPU | chọn 6 ảnh micro-pilot (luật §2.2, seed) — khoá, không chọn lại | `results/micropilot_select.json` |
| `cable` | GPU | khung cáp cho 6 ảnh (Qwen, như EXP-056 `cable`) | `runs/LVL-EXP-057/cable/cable_map_full.csv` |
| `drafts` | GPU | nguồn khoá trên 15 VALID + 6 micro-pilot → nháp (box + mask + OBB + top-3) · chuỗi trên box Andy VALID (trần) | `runs/LVL-EXP-057/drafts_{valid,micro,andy}.json` |
| `inject` | CPU | chọn 2 nháp sai cài sẵn cho ảnh D (Q4) **trước** push, ghi manifest | `results/injected_manifest.json` |
| `push` | CVAT | task đánh dấu VALID (`mask_dat` / `obb_dat`) + task micro-pilot (D có nháp, M trống, tag `da_ra_toan_anh`) — **hỏi Andy trước khi tạo task** · kéo về ngay để kiểm toàn vẹn | `results/cvat_tasks.json` · `results/integrity_push.json` |
| `pull --confirm` | CVAT | đọc đánh dấu + nhãn sửa + phút + tag rà toàn ảnh | `runs/LVL-EXP-057/marks.json` |
| `score` | CPU | cổng B + C + automation bias (mô tả) → đề xuất ô 5 A | `results/score_B.json` · `results/micropilot.json` |

Chi phí (V3): GPU ~10–20 phút (Qwen khung cáp vài phút · nháp ~4,5 giây / ảnh × 21 · SAM 3 cho 172 box Andy) · **0 USD** · Andy ≈ 1,5 giờ (đánh dấu VALID) + 1–1,5 giờ (micro-pilot), chia buổi.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không đợi M0 30 ảnh mới biết chuỗi có chạy được (QĐ 142: micro-pilot sớm) · không chấm mask bằng mIoU với mask SAM 3 (không có mask người — FID §4) · không dùng GT3 chọn gì (QĐ 142).
- v0.2 bỏ **lọc box cả dải** (QĐ 154 — tác dụng ≤ 0,02, CONS-048 T6) và **không** dùng lớp RF-DETR làm tên (RF-DETR tự gọi tên top-1 0,43 = ngang ảnh mẫu; QĐ 154 chọn ảnh mẫu để có top-3).
- Không cắt K < 10 ở đây (K = 3: P 0,80 nhưng R 0,21 — RPT-034 §2.1): đổi K là quyết định riêng (RPT-034 Q3), không đổi giữa chừng EXP.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-27 | Theo **QĐ 157** (Andy #1988 "ok" — CONS-049 §3): Q1 = **(A)** nháp không lớp, Andy chọn từ danh sách v1.5 đóng băng; top-3 ảnh mẫu chỉ metadata, **không hiện** trên CVAT (B3 so sau khi chọn) · Q4 **2 nháp sai cài sẵn** trong ảnh D (manifest riêng, chỉ mô tả, không ngưỡng) · tag `da_ra_toan_anh` mọi ảnh · kiểm **toàn vẹn** push ↔ pull 100 % · bước `inject` · KHA_THI thêm điều kiện rà toàn ảnh · pilot nội bộ **giới hạn** · §2.4 đính chính IoU 31 % (CA-070) · ghi việc code nhỏ: ẩn thuộc tính gợi ý trong `cvat_shapes`. Cụm đã quét (CA-059): "top-1 ảnh mẫu", "nhãn top-1", "ten_goi_y", "(B)" |
| v0.2 | 2026-10-27 | Sửa theo **QĐ 154** (Andy #1982 "D3 micro-pilot 6 ảnh có tính giờ — sửa README EXP-057 theo QĐ 154"): nguồn = **R1-tile `last.ckpt` EXP-056 chính thức** (QĐ 152, thay bản thử 45 ảnh) · **bỏ lọc box cả dải** · tên = **ảnh mẫu bank EXP-052** (logistic), không lấy lớp RF-DETR · dùng code nguồn nháp D9 (`linevue_models.build`) · **QĐ 155**: đánh dấu mask / OBB trên nháp RF-DETR thay task 43 · B1 thành **mô tả** (không có N3 trọn bộ VALID) · micro-pilot: **2 cặp anomaly + 1 cặp good** cùng video (V0: `hold` 282 ảnh dùng được), thêm bước **`cable`** (0 / 282 có khung cáp), luật nhãn `KHA_THI` / `KHONG_KHA_THI` / `INCONCLUSIVE` khoá · §2.4 mức đã biết (RPT-034) · giờ Andy × 3 (CA-067) · Q1–Q3 cho Andy. Cụm đã quét (CA-059): "lọc box cả dải", "0,8 bề rộng", "bản thử", "N4", "C1 logistic A-mới", "số box nguồn", "task 44" |
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D3; Andy #1855 / #1863 / #1867) · đồng bộ RPT-032 §8 (nguồn RF-DETR ô dải cáp + lọc box cả dải + checkpoint cuối; micro-pilot R1-tile; tên ảnh mẫu top-3) + luật ô 5 = FID-018 §4 A nguyên văn (Andy #1868 / #1869) — chờ Andy duyệt; phần A chạy được sau CT-080, phần B cần task đánh dấu VALID |
