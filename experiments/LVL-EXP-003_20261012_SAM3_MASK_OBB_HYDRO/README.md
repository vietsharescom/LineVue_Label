# LVL-EXP-003 — SAM 3: box / điểm → mask → OBB trên hydro_sim (spike S0, VRAM theo pha, tất định, chất lượng 2 tầng)
ID: LVL-EXP-003 | Version: v1.3 | Status: DONE | Date: 2026-10-12
Truy vết: SRS-CS-007 (SL1-4 *"SAM 3 makes masks — Box prompt → mask → OBB"*), SRS-ST1-003, SRS-CS-008 (SL1-5) · LVL-FID-004 v1.0 (T0, T4, T5, §5 EXP chất lượng), LVL-FID-005 v2.0 (§3.2–3.6), LVL-FID-003 v2.0 §3.5 · LVL-RPT-005 v1.0 bước **E5** · licence `model_licences.sam3` (Andy #172) · phản biện [LVL-CONS-020 v1.0](../../docs/records/consultations/LVL-CONS-020_20261012_EXP003_REQUEST.md) (Pilot · Grok · GPT → E1–E10)
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): **lượt 1** `python scripts/run_exp.py LVL-EXP-003 -- python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/exp003.py all` (S0, T4, T5, kiểm góc — **tự dừng**) → ghi ước tính giờ GPU vào §4.2, Andy cho chạy → **lượt 2** `… exp003.py heavy --andy-ok "<lời Andy>"` (tầng (a), (b)); lượt 2 **tự từ chối** nếu thiếu `run1_manifest.json`, config / `exp003.py` / trọng số đổi sau lượt 1, thiếu lời Andy, hoặc T5a không PASS mà không có `--accept-t5` | Phần nặng: `runs/LVL-EXP-003/` + nháp mask `projects/hydro_sim/preds/<lớp>/sam3_exp003_*.jsonl` (ngoài git)

> **Suy luận, KHÔNG train.** SAM 3 (`Sam3TrackerModel`, trọng số đã có tại `D:\Auto_Label\models\sam3`, chỉ đọc, **không tải**). **Mọi đường nạp SAM 3 qua cổng licence trước** (E1). Chạy **sau** EXP-002 (GPU 6 GB một việc một lúc). TEST **không mở**. Kết quả là của dữ liệu Hydro mô phỏng, không suy sang LineVue.

## 0. Tóm tắt (bổ sung #956, QĐ 57 — lấy từ §5)
| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Box chuyên gia → mask IoU TB welded 0,70 · deposit 0,62 · broken 0,61 · crushed 0,49 · long scratch 0,40 · bent 0,36 · spaced 0,28; hơn mốc lấp đầy 6 / 7 lớp; 1 điểm oracle kém box 5 / 7 lớp — §5 |

## 1. Mục tiêu
Trả lời slide 1 ô 4 trên hydro_sim, theo từng lớp, thành **ba kết luận tách nhau** (§5):
1. **Hợp lệ kỹ thuật (C0):** API SAM 3 thật đúng hợp đồng FID-004 §3.2 / §3.5 (S0 / T0)? Vừa RTX 2060 6 GB theo pha VLM → SAM 3 (T4)? Chạy lại ra cùng mask (T5a)? Quy ước góc OBB khớp chuyên gia?
2. **Bằng chứng chất lượng (C1 / C2):** (a) mask tốt đến đâu khi box đúng — với box chuyên gia, box bao sát mask, điểm oracle — và có hơn mốc "lấp đầy box" không; (b) nháp thật khi box do Qwen3-VL đưa, chấm trên gold.
3. **Quyết định dùng** — **không** thuộc EXP này: E6, Andy quyết "good enough?" từng lớp. **C0 ĐẠT không có nghĩa SAM 3 đủ tốt** (CONS-020 GPT).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
### 2.1 Quy trình
| Bước | Việc | GPU | Ghi chú (V0 2026-10-12) |
|---|---|---|---|
| S0 (T0) | Qua cổng licence → 1 khung dev (TRAIN): 1 box, 3 box, box diện tích 0 / ngoài ảnh / 2 px (gọi thẳng API để ghi hành vi thật), 1 điểm, nhiều điểm, ảnh nửa kích thước → `results/s0.json` + **bảng hợp đồng API** §4.1 | có, vài phút | khác giả định FID → **dừng, sửa FID theo S0**, không viết logic bù. `iou_scores` = điểm model tự chấm, **không** phải IoU thật |
| T4 | Pha 1 Qwen3-VL-2B (1 lượt) → giải phóng → VRAM về nền → pha 2 SAM 3: warm-up, 1 ảnh, 20 khung dev (box chuyên gia) → giải phóng. Ghi **tách** 3 loại số: PyTorch đã cấp phát (đỉnh) · PyTorch giữ lại (đỉnh) · nvidia-smi; giờ warm-up / 1 ảnh / 20 khung | có | vượt 5,5 GB / OOM → C0 không đạt; **không** tự giảm ảnh / đổi dtype trong cùng lượt (lượt cấu hình khác = ghi riêng) |
| T5a | 20 khung dev × 2 lần **nạp riêng**, cùng đầu vào, **đúng cấu hình lượt thật** (không bật chế độ tất định riêng cho T5) → so mask nhị phân | có | **PASS** (mọi mask trùng 100 %) / **FAIL** (khác: báo số pixel, IoU giữa 2 lần, tỉ lệ pixel khác nằm ở biên, cờ tất định) / **BLOCKED** (lỗi môi trường). **Không tự nới** (FID-004 T5) — FAIL thì Andy chọn bước sau |
| Kiểm góc | **(i) Quy ước — PASS / FAIL:** hình chữ nhật tổng hợp góc biết trước (0°, 1°, 30°, 90°, 135°, 179°, mỏng, sát góc ảnh, vuông, nhiều mảnh) → θ ± 1°, tâm / w / h ± 1 px = `tests/test_lvl_geometry.py` T2. Chiều xoay của nhãn Hydro đã khớp CAL (`rotated_aabb` M2 = `axis_box` 3.864 / 3.864). **(ii) Đối chiếu chuyên gia — chỉ mô tả:** OBB-từ-mask vs box xoay chuyên gia, khung TRAIN có cả hai; ghi lý do từng cặp bị loại khỏi so góc | không | (i) **PASS** (V0, pytest xanh 2026-10-12). (ii) thử khô (số thật, không model): 19 cặp, chỉ **4** đủ điều kiện so góc → lệch 0,3–1,3°; **15 cặp loại, cả 15 vì mask chuyên gia nhiều mảnh** (`obb_multi_part` — góc OBB bao nhiều mảnh không có nghĩa vật lý; `angle_check.json`). OBB IoU trung vị 0,34 vì box xoay và mask **vẽ riêng** — không phải bằng chứng `geometry` sai |
| **DỪNG** | Ghi ước tính giờ GPU vào §4.2 → `run1_manifest.json` (hash config + `exp003.py`, commit, revision trọng số, trạng thái licence / S0 / T4 / T5 / kiểm góc) → Andy cho chạy lượt 2 | — | lệnh `all` tự dừng; `heavy` kiểm manifest (cấu hình đổi → đo lại lượt 1), ghi `heavy_permit.json` kèm nguyên lời Andy. T5a FAIL → dừng, Andy quyết; BLOCKED → sửa môi trường trước |
| (a) | `prompt_source = reference`: khung **TRAIN v3** có mask chuyên gia, ≤ 60 mask / lớp rải theo lỗi vật lý (seed 0). **Ba điều kiện trên cùng mask:** `box` = box chuyên gia (vẽ riêng với mask) · `tight_box` = box bao sát mask (trần hình học) · `point` = **điểm oracle** (pixel mask gần tâm khối) | có | 379 mask × 3: bent 30 (7 lỗi) · broken 60 (15) · crushed 60 (16) · deposit 60 (25) · long scratch 60 (15) · spaced 60 (37) · welded 49 (9) |
| (b) | `prompt_source = vlm`: box Qwen3-VL **2B và 4B** (cả hai, chốt trước) của EXP-002 trên 289 khung gold v1 → SAM 3 → chấm FID-005 (`score_mask`, gold qua `read_for_scoring`) | có | cần EXP-002 xong |

Đã thử khô cả hai lượt bằng segmenter giả lập (`--fake`, ghi vào `runs/LVL-EXP-003/fake/`, **không phải kết quả**): chạy hết; box suy từ mask trùng box nhập (toạ độ khớp đầu cuối); cổng licence chặn đúng khi thiếu khối.

### 2.2 Dữ liệu
| Tầng | Ảnh | Nhãn so sánh | Đã từng dùng để chọn gì? |
|---|---|---|---|
| S0 / T4 / T5 | 20 khung dev (`frames_dev20.txt` của EXP-002, ⊂ TRAIN v3) | — | kiểm thang toạ độ Qwen (EXP-002 B4) — chỉ dùng kiểm API / VRAM, không tuyên bố chất lượng |
| Kiểm góc | khung TRAIN có box xoay + mask chuyên gia (19 cặp) | box xoay chuyên gia | chưa |
| (a) | 379 mask chuyên gia trên khung TRAIN v3 (ngoài gold) | mask chuyên gia cùng khung | chưa |
| (b) | 289 khung gold v1 (VAL v3) | gold đóng băng (box mọi khung; mask chỉ khung lượt quay 1) | **đã chấm box EXP-002** → không phải kiểm độc lập mới |

### 2.3 Tiêu chí + định nghĩa
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | Cổng licence qua trước mọi lần nạp; S0 ghi đủ, hợp đồng §3.2 / §3.5 khớp đầu ra thật (T0); T4 đỉnh mỗi pha ≤ 5,5 GB, 0 OOM, VRAM về nền giữa 2 pha; T5a có trạng thái PASS / FAIL / BLOCKED kèm số; **quy ước góc PASS** (kiểm góc (i)); mọi prompt có đúng 1 dòng (`valid` / `invalid` + lý do) |
| C1 | Tầng (a) theo lớp — **chỉ báo** | Cho từng điều kiện `box` / `tight_box` / `point`: IoU mask trung vị / trung bình + KTC 95 %, IoU OBB, IoU box-từ-mask, `fill_ratio` / `outside_ratio`, số `invalid`. **Hiệu ghép cặp trên cùng mask**, bootstrap theo lỗi vật lý: SAM 3 − lấp đầy (chính box đó) · `tight_box` − `box` · `point` − `box`. Báo **từng lớp**, không chỉ số gộp. **Ước lượng:** trung bình **theo mask** (chỉ số chính) + trung bình **theo lỗi vật lý** (phụ); KTC = bootstrap **cụm theo lỗi vật lý** (giữ mọi mask của lỗi được lấy mẫu); hiệu ghép cặp tính trên cùng mask rồi gom theo lỗi |
| C2 | Tầng (b) theo lớp — **chỉ báo** | (i) **Phép đo box** "giúp / hại": F1 box-từ-mask − F1 box VLM, cả hai so box gold, KTC ghép cặp theo đơn vị, ở IoU **0,3 / 0,5 / 0,7**, KTC bootstrap ghép cặp **cụm theo đơn vị** (giữ mọi khung của đơn vị), đọc kèm **mốc tham chiếu hình học** — **không** gọi là "trần": (1) **trên TRAIN** (379 mask tầng (a)): box bao sát mask chuyên gia trùng box chuyên gia vẽ riêng ở 90,5 % (IoU ≥ 0,3) · 71,5 % (≥ 0,5) (V0); (2) **trên subset gold có mask** (box bao sát mask gold vs box gold, cùng instance) — chỉ mô tả, 1–4 đơn vị. Đây **không** phải bằng chứng chất lượng mask. (ii) **Mask / OBB:** chỉ trên khung mà **mọi** gold của lớp có mask (Q1 = A); 1–4 đơn vị / lớp → **bảng mô tả** (IoU tốt nhất của từng instance gold + đơn vị), **không trình F1 / KTC** |
| C3 | Bảng đọc lỗi (FID-004 §5) | (a) kém → SAM 3 / prompt / hậu xử lý; `tight_box` tốt mà `box` kém → box chuyên gia lệch mask; (a) tốt mà (b) kém → box VLM; mask đúng mà OBB sai → `geometry.py` |

Định nghĩa (FID-004 §3.4, `geometry.box_checks`): `fill_ratio` = số pixel mask / diện tích box prompt (pixel, sau cắt theo ảnh) · `outside_ratio` = pixel mask nằm ngoài box prompt / tổng pixel mask · `touches_edge` = cạnh box mà mask chạm. Chỉ ghi, **không** ngưỡng, không cờ tự động. Trường hợp biên (code `geometry` / `sam3_run`, V0 đọc lại): mask rỗng → `invalid` (`empty_mask`), **không** tính tỉ lệ; `outside_ratio` = null khi mẫu số 0; box hỏng → `invalid` (`bad_box`), không gọi model; box vượt ảnh → ghi cả `prompt_box_original` và `prompt_box_xyxy` đã cắt; mask **không** bị cắt theo box sau suy luận. Tên ba loại IoU tách nhau: `sam3_iou_score` (model tự chấm) · `mask_iou` (so mask chuyên gia / gold) · `iou_between_runs` (T5a). Mốc **lấp đầy box** = mask là toàn bộ box prompt (không SAM) — mốc dưới thô, **không** phải phương án cạnh tranh.

EXP **ĐẠT** khi C0 đạt. Không quyết YES / NO ở đây.

### 2.4 Giới hạn biết trước
- **Gold có mask rất ít (V0):** đơn vị có mask gold mỗi lớp = bent 1 · broken 2 · crushed 3 · deposit 4 · long scratch 2 · spaced 4 · welded 1 → phần mask / OBB của (b) **chỉ mô tả**; bằng chứng chính về mask là (a) (7–37 lỗi / lớp, nhưng **trên TRAIN**). Với 7–37 lỗi, KTC có thể rộng — trình độ bất định, không xếp hạng lớp theo điểm trung bình.
- **Thiên lệch chọn mẫu:** mask gold chỉ ở khung lượt quay 1 → kết quả mask (b) là "trên khung lượt quay 1 có mask", không suy cho mọi khung.
- **Giả định Q1 = A:** khung không có gold của lớp được coi là âm tính hợp lệ vì nhãn chuyên gia Hydro đầy đủ theo khung (Andy xác nhận ở D4, LVL-RPT-006 v1.1); khung có vật mà thiếu mask **bị loại**, không coi là âm. Báo số khung vào / loại theo lớp + lý do.
- **Box chuyên gia vẽ riêng với mask** (V0: chỉ 11 / 379 box có xoay; IoU box chuyên gia ↔ box bao mask trung vị 0,47–0,74) → `box` là trần "theo box chuyên gia", `tight_box` là trần hình học.
- **`tight_box` là điều kiện oracle** (dựng từ chính mask mục tiêu) để **chẩn đoán** khả năng phân đoạn — không phải ước lượng hiệu quả của bộ tạo box triển khai được; không suy "SAM 3 sẽ đạt tương tự với box Qwen".
- **Điểm là oracle** (lấy từ mask chuyên gia) và chỉ 1 điểm → bất lợi cho vết dài / mảnh; **không** kết luận "điểm kém box trong thực tế" hay về SAM 3 trên long scratch / spaced từ phép so này.
- **2B vs 4B** trên gold đã dùng ở EXP-002: báo quan sát, **không** dùng để chọn model rồi gọi là đã kiểm độc lập.
- (a) và (b) khác tập ảnh → so mức, không so cặp. Sau khi xem gold, đổi prompt / ngưỡng / hậu xử lý = vòng phát triển thích nghi, ghi rõ, không gọi là bằng chứng độc lập.

## 3. Andy đã quyết (#236)
| # | Câu hỏi | Đề xuất (sau CONS-020) |
|---|---|---|
| **Q1** | Chấm **mask** khi gold có box không có mask | **A** — cả Pilot, Grok, GPT cùng chọn: chỉ khung mà mọi gold của lớp có mask, kèm giả định §2.4, bảng mô tả, không F1 / KTC. B (vùng bỏ qua) phải sửa FID-005; C mất bằng chứng nháp trên gold (ô 5) |
| Q2 | Tầng (b) chạy cả 2B và 4B | **Có** — ba nguồn đồng ý; chốt trước, không chọn model trên gold |

## 4. Kết quả
**Báo cáo Word cho người đọc (Andy):** [report_v1.3.docx](report_v1.3.docx) — lượt 1 + lượt 2 + **bảng E6**, mở đầu bằng bảng tóm tắt 8 câu (EXP_TEMPLATE §0, Andy #275), hình (`figs/`, dựng bằng [fig_exp003.py](fig_exp003.py) + [fig_exp003_run2.py](fig_exp003_run2.py); bản cũ lượt 1: `report_v1.2.docx` (đã xoá 2026-10-16 Andy #445 — git `704ab17`); Word bằng [make_report.py](make_report.py), số đọc từ `results/` — không gõ tay). README này là hồ sơ kỹ thuật (truy vết, tiêu chí, V0–V3). Số phụ của hình: `results/fig_info.json`.

![S0 — 3 box chuyên gia → 3 mask SAM 3 đúng thứ tự (khung C03_A01_frame_000195)](figs/fig1_s0_box.png)
![S0 — 1 điểm → 3 mask; luật “điểm số cao nhất” chọn mask cả sợi cáp](figs/fig2_s0_point.png)
![T4 — VRAM theo pha Qwen → giải phóng → SAM 3](figs/fig3_t4_vram.png)
![Kiểm góc — OBB từ mask chuyên gia vs box xoay chuyên gia (cặp ổn định)](figs/fig4_angle.png)
![EXP-002 — F1 box zero-shot theo lớp (đầu vào tầng b)](figs/fig5_exp002_f1.png)

**Lượt 1** chạy 2026-10-12 (log `runs/LVL-EXP-003/stdout_20261012T150521Z.log`, mã thoát 0; `results/s0.json`, `t4.json`, `t5.json`, `angle_check.json`, `run1_manifest.json` — V0 đọc trực tiếp). Môi trường: transformers 5.14.1 · torch 2.13.0+cu130 · CUDA 13.0 · RTX 2060 · trọng số `facebook/sam3` revision `3c879f39…` · fp16. Cổng licence **PASS**. `run1_manifest.git_dirty = true` chỉ vì `results/`, `RUN_INFO.json`, `RUN_HISTORY.jsonl` chưa commit — `src/` và `exp003.py` sạch (commit `d39108f`).

### 4.1 S0 — hợp đồng API (khung dev `C01_B01_frame_000147`, 1920 × 1080)
| Trường hợp | Cần xác nhận | Thật (V0) | Khớp FID-004? |
|---|---|---|---|
| 1 box | số mask / box khi `multimask_output=False` | **1 mask** `(1, 1080, 1920)` — đúng kích thước ảnh gốc; `iou_scores` 0,787; 2.085 px; 0,17 s | ✅ |
| 3 box | mask ánh xạ đúng thứ tự prompt | **CHƯA THỬ** — khung được chọn chỉ có **1** box chuyên gia (`box_many` thực tế 1 prompt). Dev có khung 3 box: `C03_A01_frame_000195` | ⚠️ thiếu |
| box diện tích 0 (gọi thẳng API) | API từ chối / trả gì | **Không từ chối:** trả 1 mask 13 px, `iou_scores` 0,11 → adapter **phải** chặn trước (đã có: `normalize_box` → `bad_box`, không gọi model — test T8) | ✅ (nhờ adapter) |
| box ngoài ảnh (gọi thẳng API) | hành vi | **Không báo lỗi:** trả mask **rỗng** (0 px), `iou_scores` 0,35 → adapter chặn trước (`bad_box`); nếu lọt, `empty_mask` | ✅ (nhờ adapter) |
| box 2 px | có đầu ra không | có: 38 px, `iou_scores` 0,38 | ✅ (ghi nhận) |
| 1 điểm | số mask | **3 mask** `(3, 1080, 1920)`, `iou_scores` [0,737 · 0,003 · 0,018] → chọn mask 0 (872 px); 2 mask còn lại 562.021 / 77.579 px (gần cả ảnh) — luật "chọn `iou_scores` cao nhất" chọn đúng mask nhỏ hợp lý | ✅ |
| nhiều điểm | ánh xạ từng điểm ↔ mask | **CHƯA THỬ** — chỉ có 1 điểm (cùng lý do 3 box) | ⚠️ thiếu |
| ảnh nửa kích thước | mask theo kích thước ảnh vào | mask `(1, 540, 960)`, 575 px ≈ ¼ của 2.085 (đúng tỉ lệ diện tích), `iou_scores` 0,777 | ✅ |
- `iou_scores` là điểm model tự chấm (vd box ngoài ảnh mask rỗng vẫn 0,35) — **không** dùng làm chất lượng (FID-004 §3.4).
- **Đã bổ sung (lượt 1 chạy lại, log `stdout_20261012T151050Z.log`, Andy #240 "ok"):** `exp003.s0` chọn khung dev **nhiều box nhất** = `C03_A01_frame_000195` (3 box chuyên gia, cả 3 có mask):

| Trường hợp | Thật (V0) | Khớp FID-004? |
|---|---|---|
| 1 box | 1 mask, 29.242 px, `iou_scores` 0,893 | ✅ |
| **3 box** | **3 mask, đúng thứ tự**: mask 1 = 29.245 px (≈ chạy 1 box: 29.242 — lệch 3 px do chạy theo lô), mask 2 = 37.148 px (0,944), mask 3 = 1.804 px (0,222; box sát mép trái) | ✅ một–một |
| box 0 / ngoài ảnh / 2 px | trả mask 9 / 6 / 24 px, không báo lỗi → adapter chặn trước (`bad_box`) | ✅ (nhờ adapter) |
| **3 điểm** | **3 × 3 mask, đúng thứ tự** (điểm 1 ≈ chạy 1 điểm) | ✅ một–một |
| nửa kích thước | mask `(1, 540, 960)`, 7.523 px ≈ ¼ của 29.242 | ✅ |

- ⚠️ **Phát hiện về prompt điểm (FID-004 R5):** trên khung này, mask có `iou_scores` **cao nhất** ở cả 3 điểm là mask **~548.000 px (~26 % ảnh — nhiều khả năng cả sợi cáp)**, điểm 0,72–0,96; mask nhỏ (~26.000–30.000 px, gần cỡ box chuyên gia) điểm chỉ 0,06–0,14. Luật đã chốt "chọn `iou_scores` cao nhất" (FID-004 §3.2, không chọn trên gold) sẽ chọn **mask cả cáp** → dự kiến điều kiện `point` của tầng (a) cho IoU thấp. Ở khung lượt 1 ban đầu luật chọn đúng mask nhỏ (0,737). **Không đổi luật trong EXP này** (đổi = sửa FID-004 + EXP mới); lượt 2 sẽ đo đúng mức ảnh hưởng (`fill`, `point − box`). FID-004 R5 dự đoán ngược chiều ("mask một phần vật") — thực tế có thể là "mask cả vật lớn chứa lỗi".

### 4.2 T4 — VRAM theo pha, T5a, kiểm góc
| Phép đo | Kết quả (V0) | Đạt? |
|---|---|---|
| Pha 1 Qwen3-VL-2B | nạp 16,4 s; đỉnh 4.489 MB; **sau giải phóng 62,1 MB** (PyTorch), nvidia-smi 1.162 MiB | ✅ về nền |
| Pha 2 SAM 3 | nạp 2,7 s; **đỉnh 1.134,6 MB** đã cấp phát · 1.284 MB giữ lại · nvidia-smi 2.349 MiB (gồm ứng dụng khác) | ✅ ≤ 5,5 GB |
| Tốc độ SAM 3 | warm-up 0,60 s · 1 ảnh 0,40 s · 15 khung / 20 box: **0,38 s / ảnh** (trung vị), 5,7 s tổng | — |
| Sau giải phóng SAM 3 | nvidia-smi 1.165 MiB (về mức trước) · 0 OOM | ✅ |
| **T5a** | 15 khung · 20 mask × 2 lần nạp riêng: **20 / 20 trùng 100 %**, 0 pixel khác; cờ tất định đều **tắt** (cấu hình lượt thật) | **PASS** |
| Kiểm góc (i) quy ước | `test_lvl_geometry` T2 (hình tổng hợp) | **PASS** |
| Kiểm góc (ii) đối chiếu chuyên gia | 19 cặp; 4 đủ điều kiện → lệch góc trung vị **0,87°**; 15 loại vì mask nhiều mảnh; OBB IoU trung vị 0,34; lệch tâm 14,3 px; cạnh dài OBB / box ≈ 0,97 | mô tả |
- **Đã sửa (lượt 1 chạy lại):** lần đầu, `vram_after_load_mb` (4.489,4) / `vram_after_unload_mb` (1.134,6) ở pha SAM 3 là **đỉnh tích luỹ** (`max_memory_allocated`), không phải mức hiện tại. Thêm `Segmenter.vram_now_mb()` (`memory_allocated`); chạy lại: **sau nạp SAM 3 975,9 MB** (gồm ~62 MB còn lại của pha VLM) · **sau giải phóng 62,1 MB** (= mức sau pha VLM) · đỉnh suy luận 1.134,6 MB · đỉnh tích luỹ cả tiến trình 4.489,4 MB (pha VLM) ghi riêng `vram_peak_since_process_start_mb`. Trường `vram_before_load_mb` = null (adapter chưa nạp torch trước `load`) — mức trước nạp đọc ở pha VLM `vram_after_unload_mb` 62,1. T4 đạt; **T5a PASS lần 2** (20 / 20).

### 4.3 Ước tính giờ GPU lượt 2 (từ T4: 0,38 s / ảnh + nạp 3–10 s / lượt)
| Phần | Lượt ảnh SAM 3 (ước tính) | GPU |
|---|---|---|
| (a) 379 mask × 3 điều kiện, 7 lớp | ~372 ảnh × 3 ≈ 1.120 + 21 lần nạp | ~10 phút |
| (b) box 2B + 4B, 7 lớp × ≤ 289 khung | ≤ 2 × 7 × 289 ≈ 4.050 (khung có box) + 14 lần nạp | ~25–30 phút |
| Chấm (CPU: giải mã mask, bootstrap 2.000) | — | ~15–30 phút (thử khô `--fake` mất > 10 phút) |
| **Tổng** | | **~1 h (ước tính, V3)** — GPU 6 GB dư (đỉnh SAM 3 ~1,1 GB) |

### 4.4 Lượt 2 — tầng (a): SAM 3 với gợi ý từ nhãn chuyên gia (C1)
Chạy 2026-10-12 22:21 → 23:09 (log `runs/LVL-EXP-003/stdout_20261013T022138Z.log`, **mã thoát 0**, `RUN_INFO.json`; lệnh `heavy --andy-ok` Andy #277; `heavy_permit.json`). Kết quả `results/tier_a.json` (V0 đọc trực tiếp). 379 mask TRAIN v3, **0 invalid** ở cả 3 điều kiện. Hình: ![Tầng (a) — IoU mask theo lớp, 3 điều kiện + mốc lấp đầy box](figs/fig6_tier_a.png) (dựng bằng [fig_exp003_run2.py](fig_exp003_run2.py)).

| Lớp (mask · lỗi) | `box` chuyên gia: IoU TB [KTC 95 %] · trung vị · ≥ 0,5 | SAM 3 − lấp đầy box [KTC] | `tight_box` − `box` [KTC] | `point` − `box` [KTC] | IoU OBB trung vị (box) |
|---|---|---|---|---|---|
| welded strand (49 · 9) | 0,70 [0,60–0,77] · 0,73 · 86 % | +0,14 [0,05–0,22] | +0,07 [0,01–0,15] | −0,26 [−0,44 – −0,12] | 0,71 |
| deposit (60 · 25) | 0,62 [0,52–0,72] · 0,68 · 67 % | +0,20 [0,12–0,29] | +0,09 [0,03–0,16] | −0,14 [−0,24 – −0,03] | 0,70 |
| broken strand (60 · 15) | 0,61 [0,52–0,69] · 0,61 · 75 % | +0,31 [0,22–0,39] | +0,16 [0,09–0,23] | −0,06 [−0,15 – 0,05] | 0,60 |
| crushed (60 · 16) | 0,49 [0,39–0,61] · 0,51 · 50 % | +0,21 [0,11–0,31] | +0,06 [0,01–0,10] | −0,27 [−0,36 – −0,17] | 0,58 |
| long scratch (60 · 15) | 0,40 [0,26–0,55] · 0,28 · 40 % | +0,26 [0,13–0,41] | +0,04 [0,01–0,06] | −0,29 [−0,42 – −0,17] | 0,47 |
| bent strand (30 · 7) | 0,36 [0,27–0,43] · 0,28 · 23 % | +0,02 [−0,05 – 0,09] | +0,20 [0,09–0,34] | −0,18 [−0,32 – 0,06] | 0,41 |
| spaced strand (60 · 37) | 0,28 [0,23–0,34] · 0,25 · 15 % | +0,08 [0,01–0,15] | +0,10 [0,03–0,17] | −0,10 [−0,17 – −0,01] | 0,34 |

- **SAM 3 hơn mốc lấp đầy box** ở 6 / 7 lớp (KTC > 0); **bent** không phân biệt được (KTC chứa 0).
- **Lỗi gọn** (welded, deposit, broken) IoU TB 0,61–0,70; **lỗi dài / mảnh** (long scratch, bent, spaced) 0,28–0,40, trung vị 0,25–0,28.
- `tight_box` > `box` ở **mọi lớp** (KTC > 0) → một phần sai do box chuyên gia vẽ riêng, lệch mask (C3); nhưng kể cả `tight_box` (oracle), spaced chỉ 0,38, long scratch 0,43.
- **1 điểm oracle kém box** ở 5 / 7 lớp (KTC < 0; broken, bent KTC chứa 0); trung vị điểm long scratch 0,05 · bent 0,05 · spaced 0,04 — khớp phát hiện S0 (luật "`iou_scores` cao nhất" chọn mask cả cáp). Theo §2.4: điểm là oracle 1 điểm, **không** kết luận "điểm kém box trong thực tế".

### 4.5 Lượt 2 — tầng (b): Qwen3-VL → SAM 3 trên gold v1 (C2)
Kết quả `results/tier_b.json` (V0). **0 lỗi nhánh SAM**, 0 invalid. Box Qwen gốc (`f1_a`) **trùng F1 theo lớp EXP-002** (vd bent 2B 0,6 · welded 4B 48,9) → cùng tập, cùng bộ chấm. Hình: ![Tầng (b) — F1 box-từ-mask − F1 box Qwen @ IoU 0,5](figs/fig7_tier_b.png)

**(i) Phép đo box "giúp / hại"** (F1 %, box-từ-mask SAM 3 − box Qwen, KTC ghép cặp theo đơn vị):
| Lớp | 2B @0,3 / 0,5 / 0,7 | 4B @0,3 / 0,5 / 0,7 |
|---|---|---|
| bent strand | −0,6 / 0,0 / 0,0 | 0,0 / 0,0 / 0,0 |
| broken strand | 0,0 / +0,6 / +1,7 | +0,6 / −1,2 / −0,6 |
| crushed | −1,2 / 0,0 / 0,0 | −1,2 / −2,5 / −0,6 |
| deposit | 0,0 / −0,5 / 0,0 | −0,6 / −2,2 / 0,0 |
| long scratch | 0,0 / 0,0 / 0,0 | −1,0 / 0,0 / 0,0 |
| spaced strand | 0,0 / 0,0 / 0,0 | 0,0 / 0,0 / 0,0 |
| welded strand | −0,6 / 0,0 / +1,2 | 0,0 / −1,5 / 0,0 |
→ Mọi hiệu trong khoảng **−2,5 … +1,7 điểm F1**, mọi KTC chứa 0 hoặc chạm 0. **SAM 3 không sửa được nháp Qwen**: nút thắt là **box Qwen** (F1 theo lớp 0–19 %, trừ welded 4B 48,9), không phải SAM 3. Giới hạn ghi trong tệp: SAM 3 chỉ nhận box VLM → không tìm được vật VLM bỏ sót.

**(ii) Mask trên khung gold có mask (Q1 = A) — CHỈ MÔ TẢ** (1–4 đơn vị / lớp, không F1 / KTC):
| Lớp (đơn vị có mask · instance) | 2B: IoU tốt nhất trung vị · ≥ 0,5 | 4B: IoU tốt nhất trung vị · ≥ 0,5 |
|---|---|---|
| welded strand (1 · 9) | 0,54 · 6 / 9 | 0,54 · 5 / 9 |
| broken strand (2 · 9) | 0,53 · 5 / 9 | 0,54 · 5 / 9 |
| crushed (3 · 14) | 0,27 · 6 / 14 | 0,53 · 7 / 14 |
| deposit (4 · 24) | 0,18 · 7 / 24 | 0,17 · 7 / 24 |
| spaced strand (4 · 25) | 0,02 · 1 / 25 | 0,02 · 1 / 25 |
| long scratch (2 · 16) | 0,00 · 0 / 16 | 0,01 · 0 / 16 |
| bent strand (1 · 8) | 0,03 · 0 / 8 | 0,03 · 0 / 8 |
Khung vào / loại theo lớp + lý do (khung có gold nhưng không có mask — ngoài lượt quay 1): bent 276 / 13 · broken 244 / 45 · crushed 269 / 20 · deposit 247 / 42 · long scratch 237 / 52 · spaced 192 / 97 · welded 244 / 45.

## 5. Kết luận
| Kết luận | Cổng | Kết quả |
|---|---|---|
| Hợp lệ kỹ thuật | C0 | **ĐẠT** — licence PASS · S0 đủ (§4.1) · T4 ≤ 5,5 GB, 0 OOM, về nền · T5a PASS 2 lần · quy ước góc PASS · lượt 2 mã thoát 0, 0 invalid, 0 lỗi nhánh SAM |
| Chất lượng mask khi box đúng | C1 | **Lỗi gọn khá, lỗi dài / mảnh kém** — IoU TB welded 0,70 · deposit 0,62 · broken 0,61 · crushed 0,49 · long scratch 0,40 · bent 0,36 · spaced 0,28 (box chuyên gia); hơn mốc lấp đầy 6 / 7 lớp; 1 điểm oracle kém box 5 / 7 lớp |
| Chất lượng nháp Qwen → SAM 3 trên gold | C2 | **SAM 3 không đổi F1 box** (−2,5 … +1,7 điểm, KTC chứa 0); nháp vẫn yếu vì box Qwen; mask mô tả: gọn ~0,5, dài / mảnh ~0 |
| Có dùng không ("good enough?") | **E6 — Andy**, ngoài EXP này | Bảng E6 trong [report_v1.3.docx](report_v1.3.docx) §4 (box EXP-002 + điểm EXP-004 + SAM 3 EXP-003 theo lớp) — **Andy #336: YES cả 7 lớp** (thử hết, không chặn; nháp 2B ghi quyết định, 4B pilot so — #337); ghi sổ bằng `scripts/e6_record_hydro_sim.py` |

Đọc lỗi (C3): (a) kém ở bent / long scratch / spaced kể cả `tight_box` → giới hạn của **SAM 3 với vật dài / mảnh** (prompt box / 1 điểm); `tight_box` > `box` → box chuyên gia lệch mask một phần; (a) khá mà (b) kém ở welded / deposit / broken → **box VLM** là nút thắt.

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không dùng box gold làm prompt (FID-004 Q3, Andy #166): tầng (a) dùng TRAIN ngoài gold.
- Không chọn ngưỡng / hậu xử lý trên gold: `POSTPROCESS` cố định trong `sam3_run.py` (mask_threshold 0, binarize).
- Thử khô bắt 1 lỗi thật trước khi chạy GPU: ngày trong khối licence YAML không ghi JSON được → sửa `sam3_run.check_licence` + test.
- CONS-020 (GPT) bắt 1 lỗi thật: S0 / T4 / T5 nạp SAM 3 không qua cổng licence → sửa `exp003._seg` (E1).
- **Không nới tiêu chí T5** dù Pilot / Grok đề nghị (IoU 0,999, 50–100 pixel — không nguồn): FID-004 v1.0 đã duyệt ghi "không tự nới, Andy chọn sau khi có số"; GPT đồng ý giữ.
- Không thêm nhiều điểm / điểm đầu mút / "line prompt" (Pilot, Grok): ngoài FID-004 v1.0 (Phase 1 = 1 điểm dương) — để EXP sau nếu cần.
- Không thêm SAM 2.1 vào EXP này (cả ba nguồn): EXP so sánh riêng (quyết định 22).
- GPT lượt 2 (đánh giá v0.2, "duyệt có điều kiện"): đổi tên "trần" → mốc tham chiếu hình học; tách kiểm quy ước góc (tổng hợp, PASS / FAIL) khỏi đối chiếu chuyên gia (mô tả); chốt ước lượng theo mask / theo lỗi; assert Q1 trong bộ chấm; cổng manifest trước lượt nặng. 4 điểm "cần xác minh trong code" (bootstrap cụm, mask rỗng, mẫu số 0, cắt box) — **đã đúng sẵn** (V0 đọc code), không sửa.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-12 | Kế hoạch (Andy #225 "làm cho xong"): S0 / T4 / T5 + tầng (a) / (b); thử khô `--fake`; Q1 / Q2 chờ Andy |
| v0.2 | 2026-10-12 | Theo LVL-CONS-020 v1.0 E1–E10 (Andy #232 "đồng ý"): cổng licence mọi đường nạp (E1); (a) thêm `tight_box`, gọi điểm là oracle (E2, E3); Q1 = A + giả định nhãn đầy đủ + bảng mô tả, không F1 / KTC (E4); "giúp / hại" = phép đo box ở 0,3 / 0,5 / 0,7 + trần mask hoàn hảo (E5); T5 PASS / FAIL / BLOCKED, giữ 100 % (E6); bước kiểm góc (E7); T4 tách 3 loại VRAM + lệnh `all` tự dừng trước lượt nặng (E8); định nghĩa `fill_ratio` / `outside_ratio`, bảng hợp đồng S0, 3 kết luận (E9); giới hạn lượt quay 1 + 2B / 4B (E10). Thử khô lại cả hai lượt |
| v0.3 | 2026-10-12 | Bản trình duyệt — theo GPT lượt 2 (`LVL-CONS-020/gpt_r2.md`, Andy #235 "cập nhật bản final"): "trần box" → **mốc tham chiếu hình học** (TRAIN + subset gold có mask, mô tả); kiểm góc tách **quy ước (PASS / FAIL, test tổng hợp T2)** khỏi đối chiếu chuyên gia (mô tả, ghi lý do loại cặp); ước lượng theo mask (chính) + theo lỗi (phụ), bootstrap cụm theo lỗi; `tight_box` = oracle chẩn đoán; assert Q1 trong `exp003.score_tier_b`; **cổng manifest** lượt 2 (`run1_manifest.json`, `--andy-ok`, `--accept-t5`, chặn khi cấu hình đổi); quy tắc trường hợp biên + tên 3 loại IoU. Thử khô: cổng chặn đúng 2 trường hợp (thiếu manifest, thiếu lời Andy) |
| v1.0 | 2026-10-12 | **APPROVED** — Andy #236 "Duyệt EXP-003 v0.3". Nội dung như v0.3; **Q1 = A**, **Q2 = có** (2B + 4B). Chạy lượt 1 sau khi EXP-002 xong + commit (CA-007) |
| v1.1 | 2026-10-12 | Kết quả **lượt 1** §4.1–4.3 (Andy #239 "viết báo cáo thử nghiệm"): licence PASS · T4 đạt (SAM 3 đỉnh 1,13 GB, 0,38 s / ảnh) · **T5a PASS** (20 / 20) · quy ước góc PASS. **S0 thiếu 2 trường hợp** (3 box, nhiều điểm — khung chọn chỉ 1 box) → sửa `exp003.s0` + ghi VRAM hiện tại, chạy lại lượt 1 trước lượt 2. Ước tính lượt 2 ~1 h. Kế hoạch / tiêu chí không đổi |
| v1.3 | 2026-10-12 | **DONE** — kết quả **lượt 2** §4.4 (tầng a) + §4.5 (tầng b) + §5 (Andy #327; lượt 2 22:21 → 23:09, mã thoát 0): C0 ĐẠT; C1 lỗi gọn IoU 0,61–0,70, lỗi dài / mảnh 0,28–0,40; C2 SAM 3 không đổi F1 box nháp Qwen. Hình 6 / 7 (`fig_exp003_run2.py`); báo cáo Word v1.3 + bảng E6. Kế hoạch / tiêu chí không đổi |
| v1.2 | 2026-10-12 | Lượt 1 **chạy lại** (Andy #240): S0 đủ — 3 box → 3 mask đúng thứ tự, 3 điểm → 3 × 3 mask đúng thứ tự; T4 ghi đúng VRAM hiện tại (`vram_now_mb`); T5a PASS lần 2. **Phát hiện:** luật điểm "iou_scores cao nhất" chọn mask ~26 % ảnh (cả cáp) ở khung 3 điểm — giữ luật, lượt 2 đo ảnh hưởng. Kế hoạch / tiêu chí không đổi |
