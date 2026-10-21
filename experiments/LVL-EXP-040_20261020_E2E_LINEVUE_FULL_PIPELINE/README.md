# LVL-EXP-040 — Chạy thông suốt toàn bộ quy trình slide James trên dữ liệu khách LineVue (cold start ô 1–5 → Stage 1 ô 7–11 → Stage 2 ô 12–13), model gọi thật, đánh giá hiệu quả như vận hành thật
ID: LVL-EXP-040 | Version: v1.4 | Status: APPROVED | Date: 2026-10-20
Truy vết: SRS-P1-002 / 005 / 006 · ADD-11a / 11b · [FID-008 v1.1](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) §3.1 · FID-001 (Qwen) · FID-004 (SAM 3) · FID-005 (ô 5) · FID-006 (Stage 1) · FID-007 (Stage 2) · QĐ 36 (LineVue được dùng AI ngoài) · QĐ 65 (50 ảnh bàn giao khoá) · QĐ 67–69 (Gold LineVue, 7 lớp Hydro + other) · QĐ 73 (Phase 1A / 1B) · QĐ 76 (dùng lại kết quả EXP cũ có truy vết) · **CA-035** (lần thử trước không gọi model) · Andy #1190–#1198
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-040 -- python experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/exp040.py <bước>` + `python -m lvl.pipeline linevue <bước> --by "Andy Phan"` | Phần nặng: `runs/LVL-EXP-040/` (ngoài git)

> **Khác lần thử FID-008 trước (CA-035):** mọi ô có model đều **gọi model thật trên ảnh của lần chạy này** (không đọc dự đoán cũ); mọi ô có người đều do **Andy làm thật**; mỗi ô có bằng chứng trong `runs.jsonl` / log GPU. Dữ liệu = **khách thật LineVue**, zero-shot (không train trước). Hydro không dùng.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Trả lời: (1) quy trình slide James **có chạy thông suốt** trên dữ liệu khách không — từng ô, model thật, người thật; (2) **hiệu quả vận hành** mỗi ô: chất lượng nháp (E10), công người (giây / ảnh, thao tác), thời gian máy, nhánh YES / NO ở ô 5 có đúng không |
| Chỉ số | Ô 3 (VLM box không điểm): **P / R / F1 @ IoU 0,5** theo lớp + gộp (E10), @ 0,3 phụ · Ô 4 (SAM 3 từ box Qwen): mask IoU trên cặp trúng + tỉ lệ mask "cả cáp" · Ô 5: quyết định YES / NO từng lớp theo luật §2 · Ô 10: giây / ảnh, ACCEPT / EDIT / DELETE / ADD · Ô 7–13: thời gian máy từng bước, VRAM · Thông suốt: đạt / không từng ô |
| Đầu vào | LineVue bộ sạch `data/clean/LineVue_v1` (LVL-DS-002, phép chia v4): **Gold LineVue v1 = 50 ảnh `train_dev`** (188 defect, Andy xác minh, đóng băng) · **lô Stage 1 = 20 ảnh `train_fit`** (10 nhãn khách anomaly + 10 good, chọn ngẫu nhiên seed 40) · **không** dùng `hold` / đề thi `inspection_14` / 50 ảnh bàn giao |
| Đầu ra | Sổ `projects/linevue/state/events.jsonl` + `reports/pipeline/runs.jsonl`; dự đoán Qwen / SAM 3 (`runs/LVL-EXP-040/`); task CVAT lô Stage 1; nhãn đã duyệt; bảng thông suốt ô 1–13; báo cáo E10 |
| Độ chính xác | Ô 3–4 trên 50 ảnh Gold LineVue (E10 box @ IoU 0,5): nguyên khung P 0,008 / R 0,011 / **F1 0,010**; cắt dải cáp + phóng ×2 **F1 0,013** (@ 0,3: 0,042); 65–96 % nháp là box cả ảnh đầu vào |
| Ổn chưa | **Thông suốt ô 1–10 (model gọi thật) · dừng ô 10 (Andy #1224: nháp làm tốn thời gian hơn vẽ tay) · Phase 1A một phần · Phase 1B KHÔNG ĐẠT** — §5 |
| So với model nào | Mốc cũ trên Gold LineVue (EXP-038 chấm ngược, V0): Qwen 4B F1 defect ~0,07 · GPT phóng to dải cáp ×2 F1 0,44 — chỉ tham khảo, khác prompt / cách hỏi |
| Cải thiện | (sau khi chạy) |

## 1. Mục tiêu
1. **Thông suốt (Phase 1A trên dữ liệu khách):** đi hết ô 1 → 13 của slide James bằng module + lệnh pipeline có sẵn, mỗi ô ghi lệnh đã chạy, model gọi lúc nào, kết quả.
2. **Hiệu quả như thật:** đo đúng những gì một dự án khách mới sẽ gặp — nháp zero-shot tốt tới đâu theo lớp, ô 5 quyết YES / NO thế nào, Andy mất bao lâu cho một lô 20 ảnh, máy mất bao lâu.
3. **Không** trả lời: model Stage 2 tốt hay không (20 ảnh nhãn quá ít — ô 12–13 chỉ kiểm thông suốt).

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy)
| # | Ô | Tiêu chí | Chỉ số | Ngưỡng |
|---|---|---|---|---|
| T1 | 1–13 | Mỗi ô chạy được bằng lệnh có sẵn, có bằng chứng | `runs.jsonl` started / ended `ok` hoặc log `run_exp`; ô có model ghi model + thời gian gọi | 100 % ô; 0 ô dùng dự đoán cũ |
| T2 | 2 | Gold đúng phiên bản, không vào train | hash Gold LineVue v1 `b1467104…` khớp; lô Stage 1 ∩ gold = ∅ | khớp; 0 |
| Q3 | 3 | Chất lượng Qwen zero-shot theo lớp | P / R / F1 @ IoU 0,5 (E10), @ 0,3 phụ; KTC 95 % bootstrap theo ảnh | báo số (không ngưỡng) |
| Q4 | 4 | Chất lượng SAM 3 từ box Qwen | mask IoU trung vị trên cặp trúng; % mask ≥ 90 % bề ngang cáp | báo số |
| D5 | 5 | **Luật YES / NO từng lớp (chốt trước):** YES khi precision @ IoU 0,5 **≥ 0,5** (mức hoà vốn nháp — RPT-011 §5) **và** ≥ 3 vết gold của lớp; lớp **không có gold** (bent, broken — V0 Gold LineVue không có) → **NO** (FID-003 "không gold → nhánh NO"); Andy xác nhận từng lớp | số lớp YES / NO + lý do | — |
| E10 | 10 | Công người lô 20 ảnh | giây / ảnh (giờ bắt đầu / kết thúc task), ACCEPT / EDIT / DELETE / ADD, nháp cài sai bị bắt | báo số |
| E10b | 10 | Chất lượng nhãn cuối của Andy | F1 @ IoU 0,5 nhãn Andy so nhãn **khách cấp ảnh** (ảnh khách anomaly có ≥ 1 nhãn?) — chỉ cấp ảnh vì lô không có gold vị trí | báo số |
| S12 | 12–13 | Stage 2 chạy được trên nhãn vừa có | train RF-DETR Small 1–2 epoch qua `pipeline.train` → model → nháp 5 ảnh `train_fit` khác | chạy xong, có nháp (không đánh giá chất lượng) |
**Thông suốt đạt** khi T1 + T2 đạt. Chất lượng (Q3, Q4, E10) **chỉ báo**, không có ngưỡng đạt — mục đích là biết thật hiện trạng. Nhánh NO ở ô 5 vẫn là thông suốt (người vẽ từ đầu, đúng slide).

## 3. Cách chạy (theo thứ tự; mỗi bước ghi vào bảng thông suốt §4)
| Bước | Ô | Lệnh / module (có sẵn) | Máy / người | Ước (V3) |
|---|---|---|---|---|
| 1 | 1 Define class | thêm 7 lớp Hydro + `other` vào `configs/projects/linevue.project.yaml` (QĐ 69; `type: box`, prompt = định nghĩa chuyên gia CableInspect-AD Table S1 như EXP-037 §2b) → `python -m lvl.pipeline linevue init --by "Andy Phan"` | Claude cấu hình, Andy duyệt | 15 phút |
| 2 | 2 Gold | đăng ký Gold LineVue v1 vào kho dự án qua `gold` module (`freeze` + `confirm_gold_ready` từng lớp có gold) — lớp không có gold (bent, broken) ở DEFINED | Claude, Andy xác nhận | 15 phút |
| 3 | 3 VLM | `vlm_run` Qwen3-VL-4B (nf4, như EXP-036) hỏi **từng lớp** (prompt lớp) trên 50 ảnh gold → box | GPU | ~20 phút (50 × 6 lớp có gold × ~3–4 s) |
| 4 | 4 SAM 3 | `sam3_run` box Qwen → mask (FID-004, như EXP-036) | GPU | ~10 phút |
| 5 | 3–4 chấm | `score` (Hungarian 1-1, IoU 0,5 / 0,3) + `score_mask` so Gold LineVue → tệp chấm → `SCORED` | CPU | 10 phút |
| 6 | 5 | `python -m lvl.pipeline linevue decide` từng lớp theo luật D5 — **Andy** | Andy | 5 phút |
| 7 | 7 | chọn 20 ảnh `train_fit` (seed 40) → `pipeline batch` (kiểm rò gold / đề thi) | CPU | 5 phút |
| 8 | 8–9 | lớp YES: `vlm_run` + `sam3_run` trên **20 ảnh lô** (gọi thật) → `pipeline draft` (`StoredSam3Source` đọc tệp **vừa sinh**, kiểm sha256) + cài sai 10 %; lớp NO: không nháp | GPU | ~10 phút |
| 9 | 10 | `pipeline push` → task CVAT (8 lớp, checklist) → **Andy gán / sửa 20 ảnh** (ghi giờ) → `pipeline pull` | Andy | ~30–40 phút |
| 10 | 11 | `pipeline enough` (cờ pilot) — **Andy** | Andy | 2 phút |
| 11 | 12 | `pipeline train` với **adapter RF-DETR thật** — ⚠️ **chưa có trong code** (chỉ có adapter giả trong test): cần bọc hàm train RF-DETR của EXP-010 thành adapter (~1 giờ code + test) | GPU | ~10 phút |
| 12 | 13 | suy luận model vừa train trên 5 ảnh `train_fit` khác → `draft` nguồn (b) chế độ thử | GPU | 2 phút |
| 13 | — | bảng thông suốt + chấm E10 + báo cáo | CPU | 1 giờ |
**Tổng (V3):** GPU ~1 giờ · Andy ~45–60 phút · Claude chuẩn bị ~1–2 giờ (gồm adapter bước 11).

## 4. Kết quả
### 4.1 Bảng thông suốt (cập nhật dần — V0)
| Ô | Lệnh / module | Model gọi thật | Kết quả | Đạt |
|---|---|---|---|---|
| 1 Define class | `configs/projects/linevue.project.yaml` (8 lớp, QĐ 69) + `pipeline init` (`exp040_ledger.py init_gold`, thử khô bản sao trước) | — | sổ `linevue` 0 → 8 sự kiện DEFINED | ✅ |
| 2 Gold | `gold.freeze` + `confirm_gold_ready` | — | 6 lớp GOLD_READY: crushed 73 vết / 29 ảnh · long scratch 56 / 21 · spaced 36 / 16 · deposit 12 / 5 · other 8 / 5 · welded 3 / 3; **bent, broken: không có gold → ở DEFINED** | ⚠️ (xem F1) |
| 3 VLM | `exp040.py cold_qwen` (Qwen3-VL-4B nf4, hỏi từng lớp có gold: 5 lớp × 50 ảnh) | ✅ Qwen3-VL-4B, 250 / 250 lượt, 2026-10-20 11:57–12:11 UTC, **3,1 s / lượt**, VRAM 3,65 GB, 0 câu không đọc được | 241 / 250 lượt trả **đúng 1 box = cả sợi cáp** (cao 100 % khung, rộng ~15 %), 9 lượt trả rỗng — Qwen "gật đầu" với mọi lớp | ✅ chạy · ❌ chất lượng |
| 4 SAM 3 | `exp040.py cold_sam` (box Qwen → SAM 3) | ✅ facebook/sam3, 241 mask, 108 s | **95–100 % mask tô cả sợi cáp** theo lớp | ✅ chạy · ❌ chất lượng |
| 3–4 chấm | `exp040.py cold_score` → `exp040_ledger.py scored` (DRAFTED → SCORED, tệp nháp + tệp chấm trỏ đúng sha nháp + gold) | — | **E10 P / R / F1 @ IoU 0,5 gộp: 0,008 / 0,011 / 0,010** (TP 2 · FP 239 · FN 178); chỉ deposit có 2 TP (P 0,04, R 0,17, mask IoU 0,67 trên 2 cặp); 4 lớp còn lại F1 0 (KTC [0; 0]); @ 0,3 giống hệt. Sổ: 6 lớp SCORED (26 sự kiện) | ✅ |
| 5 Good enough? | `exp040_ledger.py decide` → `pipeline.decide` (Andy) | — | Luật v1.0 (P @ 0,5 ≥ 0,5) → NO cả 6 lớp (lưu `results/cold_score_v1.0_rule.json`); **Andy #1203 bỏ ngưỡng (QĐ 79)** → **5 lớp YES** (spaced, deposit, long scratch, crushed, welded) → STAGE1_WITH_DRAFTS · `other` NO → STAGE1_FROM_SCRATCH · bent / broken kẹt DEFINED (F1). Sổ 32 sự kiện | ✅ |
| 7 Lô mới | `exp040.py s1_select` + `pipeline batch` | — | lô `s1b001`: 20 ảnh `train_fit` (10 anomaly + 10 good khách, seed 40); cổng chống rò đạt (700 ảnh gold / hold / đề thi / bàn giao bảo vệ) | ✅ |
| 8–9 Nháp | `exp040.py s1_models` (gọi thật) → `python -m lvl.pipeline linevue draft --args runs/LVL-EXP-040/s1_draft.json` | ✅ Qwen3-VL-4B 100 lượt + SAM 3 100 mask (380 s) | 100 nháp tự nhiên + 10 nháp cài sai (10 %, 4 kiểu) = 110 | ✅ |
| 10 Người sửa | `python -m lvl.pipeline linevue push --args runs/LVL-EXP-040/s1_push.json` | — | CVAT task 34 (nguyên khung) — **bỏ, chưa pull** (QĐ 80) | — |
| 7–10 (QĐ 80, cắt / phóng) | `exp040.py s1_models --crop` → CLI `batch` / `draft` / `push` (`s1_crop_*.json`) | ✅ Qwen3-VL-4B 100 lượt trên dải cáp ×2 + SAM 3 109 mask (441 s) | lô `s1b002` (cùng 20 ảnh) · 109 nháp + 11 cài sai = 120 · **CVAT task 35** → **chờ Andy sửa** | ⏳ |

![Ô 3–4: P / R / F1 @ IoU 0,5 theo lớp, KTC F1, % mask cả cáp](figs/e40_cold_prf.png)

![Ô 3–4 ví dụ lớp crushed: vàng = box Qwen, đỏ = mask SAM 3, xanh lá = vết gold](figs/e40_cold_examples_crushed.png)

Sửa thước trong lúc chạy (ghi trung thực): chỉ số "mask cả cáp" lần chấm đầu đo theo bề **ngang** (thói quen Hydro, cáp nằm ngang) → báo 0 %; ảnh LineVue cáp **dọc** → sửa đo theo chiều dài cáp (max ngang / dọc) → 95–100 %. Số P / R / F1 không đổi.

**Ảnh chụp CVAT task 34, frame 1 (Andy chụp khi sửa, 2026-10-20 — Andy #1205 / #1207):** khối hồng bên trái = 5 mask Qwen → SAM 3 (object #7–#11: long scratch, spaced, crushed, deposit, welded) **trùm cả sợi cáp**; khung tím trên giá đỡ / ốc vít (object #6 `s1b001-x00007`) = **nháp cài sai cố ý** (kiểu `shift`: box cả cáp dịch sang phải 1 bề rộng — V0 `drafts/s1b001.json`), không phải Qwen. Andy bắt được nháp cài sai (khoanh đỏ).

![CVAT task 34 frame 1 — 5 mask cả cáp (Qwen → SAM 3) + 1 nháp cài sai trên ốc vít; khoanh đỏ của Andy](figs/e40_cvat34_frame1_andy.png)

**Cùng frame 1 sau khi Andy xoá hết nháp (Andy #1208):** 2 vết **deposit rõ** (khoanh đỏ) mà Qwen không khoanh riêng — khi hỏi "deposit" Qwen trả `[435, 0, 569, 999]` (thang 0–1000) = cả sợi cáp. Ảnh gốc (V0 manifest): `anomaly/val_anomaly_new_inspection_09_unspecified_f00078818_000461.jpg`, nhãn khách **anomaly**, lượt `inspection_09` khung 78818, vai trò `train_fit` → **không** thuộc Gold LineVue (gold chỉ lấy `train_dev`; gold có 3 ảnh cùng lượt `inspection_09` nhưng khác khung / khác đơn vị).

![Frame 1 sau khi xoá nháp — 2 vết deposit Andy khoanh, Qwen không tìm ra](figs/e40_cvat34_frame1_andy_deposit.png)

**Frame 2 (Andy #1209)** — `val_anomaly_new_inspection_19_unspecified_f00038804_000371`, nhãn khách anomaly, `train_fit`: hỏi deposit / long scratch / crushed / welded → Qwen trả **cùng 1 box nhỏ** (thang 0–1000 ≈ [477, 597, 519, 700] — chỗ cáp giao giá đỡ) → **1 vật, 4 tên khác nhau** (hệ quả trực tiếp của hỏi ép từng lớp); hỏi spaced → cả cáp. **Andy xác nhận vật đó là `crushed` (#1210)** → Qwen **tìm đúng chỗ** 1 vết thật, chỉ đúng tên ở 1 / 4 câu (do hỏi lớp nào cũng gật). Đây là trường hợp nháp **có ích** (giữ mask crushed, xoá 3 tên sai). **Hai vết long scratch rõ** (Andy khoanh đỏ, trên và dưới giá đỡ) **không lớp nào khoanh**.

![Frame 2 — 1 vật bị gán 4 tên (welded / long scratch / deposit / crushed); 2 vết long scratch Andy khoanh, Qwen bỏ sót](figs/e40_cvat34_frame2_andy_4ten.png)

**Frame 4 (Andy #1212)** — `val_anomaly_new_inspection_20_unspecified_f00005016_000634`, nhãn khách anomaly, `train_fit`: Andy đánh dấu **2 vết (1, 2) loại spaced strand / scratch** trên cáp; Qwen hỏi cả 5 lớp đều trả **cùng box cả cáp** (thang 0–1000 ≈ [500, 0, 652, 1000]) → **bỏ sót cả 2 vết**, Andy xoá hết nháp.

![Frame 4 — 2 vết spaced / scratch (Andy đánh số 1, 2), Qwen chỉ khoanh cả cáp](figs/e40_cvat34_frame4_andy_spaced.png)

**Frame 6 (Andy #1213)** — `val_anomaly_new_inspection_29_unspecified_f00015080_000005`, nhãn khách anomaly, `train_fit`: Andy thấy **long scratch + đổi màu (discoloration)**; Qwen cả 5 lớp trả cùng box cả cáp ([459, 0, 615, 1000]) → bỏ sót. **Đổi màu không thuộc 7 lớp Hydro** → không có câu hỏi nào cho nó (lớp `other` không hỏi Qwen); gán `other` + ghi chú (QĐ 69).

![Frame 6 — long scratch + đổi màu, không ai nhận ra](figs/e40_cvat34_frame6_andy_scratch_discolor.png)

**Frame 7 (Andy #1214)** — `val_anomaly_new_inspection_29_unspecified_f00069796_000853`, nhãn khách anomaly, `train_fit`: Andy thấy **5 vết nhỏ dạng rỗ (pit hole) / crushed / deposit** dọc cáp; Qwen cả 5 lớp trả box cả cáp ([445–450, 0, 599, 1000]) → bỏ sót cả 5. "Pit hole" **không có trong 7 lớp Hydro** — gần nhất là crushed ("dented area smaller than one strand width") hoặc `other` + note.

![Frame 7 — 5 vết rỗ / crushed / deposit nhỏ, Qwen bỏ sót](figs/e40_cvat34_frame7_andy_pit.png)

**Frame 8 (Andy #1215)** — `val_anomaly_new_inspection_47_unspecified_f00059495_000519`, nhãn khách anomaly, `train_fit`: **crushed rất nặng** (Andy khoanh 2 vùng lớn); 5 nháp Qwen → SAM 3 đều **cả cáp** ([842, 0, 284, 1080] px) — trùng chỗ nhưng không khoanh riêng vùng bị đè; nháp crushed `d00068` còn lại trên CVAT là mask cả cáp.

![Frame 8 — crushed nặng; nháp chỉ là mask cả cáp](figs/e40_cvat34_frame8_andy_crushed.png)

**Âm khó — bóng râm / bóng cây (Andy #1226 / #1227, CVAT task 35):** frame 18 (`…old_video_1…_000590`, khách good): nháp Qwen hỏi **deposit** (cắt / phóng) `s1b002-d00047` box [940, 200, 130, 360] px **nằm đúng dải bóng** → model nhầm bóng thành deposit; frame 19 (`…old_video_2…_000659`, khách good): dải bóng ngang cáp, nháp chỉ là box cả cáp. Bóng **không phải lỗi** → không gán lớp lỗi (kể cả `other`); ghi danh sách âm khó `runs/LVL-EXP-040/hard_negatives_v0.json` cho Class Card (ví dụ âm) / prompt / đếm báo nhầm riêng.

![Frame 18 — dải bóng, Qwen gọi deposit](figs/e40_cvat35_frame18_bong.png)
![Frame 19 — dải bóng cây ngang cáp](figs/e40_cvat35_frame19_bong.png)

### 4.3 Kiểm chẩn đoán — "không phải do model, vì sao gộp lại không được?" (Andy #1216)
Cùng Qwen3-VL-4B, cùng prompt theo lớp, **chỉ đổi đầu vào**: cắt dải cáp (box cả cáp chính Qwen đã tìm ở ô 8, nới 10 %) + **phóng to ×2** (như GPT S2 EXP-038) — khung CVAT 1, 2, 4, 6, 7, 8 (`exp040_diag.py`, `runs/LVL-EXP-040/diag_crop.jsonl`, V0):
| Đầu vào | Lượt trả box **cục bộ** (không phải cả dải cáp) |
|---|---|
| Nguyên khung, thu về ~1 MP (ô 8, như chuỗi pipeline lần này) | **1 / 30** (chỉ crushed frame 2) |
| **Cắt dải cáp + phóng ×2** | **17 / 30** — frame 1: deposit + crushed trúng 2 vết đen Andy khoanh · frame 2: vết crushed · frame 4: 1 điểm nhỏ · **frame 7: 5 box nhỏ trùng 5 vết rỗ Andy khoanh** (+ một dãy box dọc khe sợi — báo thừa) · frame 6, 8: không có box cục bộ |
![Chẩn đoán: cắt dải cáp + phóng ×2 → Qwen khoanh được vết (vàng)](figs/e40_diag_crop.png)
**Chấm trên 50 ảnh Gold LineVue (V0 `results/cold_score.json` vs `results/cold_score_crop.json`, E10 box @ IoU 0,5 · @ 0,3 phụ):**
| Đầu vào | Box | TP / FP / FN @ 0,5 | P / R / F1 @ 0,5 | F1 @ 0,3 (R) | % mask cả cáp (deposit / crushed / long scratch) | s / lượt |
|---|---|---|---|---|---|---|
| Nguyên khung ~1 MP | 241 | 2 / 239 / 178 | 0,008 / 0,011 / **0,010** | 0,010 (0,011) | 96 / 100 / 100 % | 3,1 |
| Cắt dải cáp + phóng ×2 | 300 | 3 / 297 / 177 | 0,010 / 0,017 / **0,013** | **0,042 (0,056)** | **31 / 50** / 95 % | 3,3 |
Theo lớp (cắt / phóng): crushed F1 @ 0,3 **0,089** (R 0,082) · welded @ 0,3 R 0,67 (2 / 3 vết, P thấp) · deposit 0,024 · long scratch 0,015 · spaced 0. → Cắt / phóng làm Qwen **khoanh cục bộ** nhiều hơn (mask cả cáp giảm mạnh ở deposit / crushed) nhưng box **lệch / thừa** → số chuẩn vẫn rất thấp; 6 khung chẩn đoán lạc quan hơn tổng thể (chọn từ khung Andy đã thấy vết rõ).

**Kết luận (V3, nhìn hình + đếm V0):** nguyên nhân chính **không phải model** mà là **cách đưa ảnh vào** trong chuỗi gộp — thiếu bước cắt / phóng dải cáp (đã có ở các EXP riêng: EXP-022 S0 tách cáp, EXP-038 GPT S2) → vết nhỏ mất khi ảnh bị thu về ~1 MP. Chưa chấm trên gold (6 khung, không có đáp án vị trí ngoài khoanh tay của Andy) — cần chạy lại ô 3–4 với bước cắt / phóng để có số E10.

### 4.2 Phát hiện khi chạy thông suốt
- **F1 — nhánh NO khi không có gold không đi được trong sổ:** máy trạng thái FID-002 (`store.ALLOWED`) chỉ cho `DEFINED → GOLD_READY`; slide ô 5 + FID-003 ("không gold → nhánh NO") cần `DEFINED → STAGE1_FROM_SCRATCH`. Hệ quả: bent / broken không vào được Stage 1 qua pipeline (cổng `batch` / `draft` chặn lớp chưa có quyết định ô 5). Không vá trong EXP này (đổi FID-002) — ghi để Andy quyết.
- **F2 — không có đường "chấm lại cold start" sau ô 5:** đổi cách chuẩn bị ảnh (QĐ 80) là đổi nguồn nháp, không phải đổi định nghĩa lớp → không có trạng thái để ghi lại ô 3–5; `STAGE1_WITH_DRAFTS` không quay về `SCORED`. Ghi tệp chấm mới cạnh tệp cũ.
- **F3 (phát hiện lớn nhất — nhận xét Andy #1219):** không phải "Qwen tốt hơn sau khi cắt" mà là **pipeline chưa khoá phần chuẩn bị ảnh (image preparation)** → giới hạn ở **độ phân giải hiệu dụng** của pipeline (px ảnh gốc / token thị giác: nguyên khung ~46 px, cắt + phóng ×2 ~20 px; vết Gold LineVue cạnh ngắn trung vị 42 px) nhiều hơn là ở model. Chuỗi đề xuất: **tách cáp (mask) → cắt → phóng / chia ô → Qwen** (tìm / phân loại). V0: mask cáp EXP-022 (Qwen 2B "the cable" → SAM 3) đã có cho **50 / 50** ảnh gold và **19 / 20** ảnh lô Stage 1 (`data/clean/LineVue_v1_cable/cable_map_full.csv`) — chạy hiện tại dùng hộp bao box cả cáp của Qwen thay mask (đơn giản hơn, cùng ý).
- **F3 — chuỗi gộp thiếu bước chuẩn bị ảnh:** pipeline nối thẳng ảnh nguyên khung vào VLM; bước cắt / phóng dải cáp (EXP-022 / 038) nằm ngoài pipeline → mất vết nhỏ (§4.3). Cần thành một bước / tham số của nguồn nháp (FID-008 §3.3 a) khi viết lại.

## 5. Kết luận
**Dừng ở ô 10 theo quyết định Andy (#1224, 2026-10-20: "tốn thời gian quá. làm tiếp vô ích")** sau khi sửa ~6–8 khung task 34 / 35 (V3 — Andy không ghi phút; task không `pull` vì checklist chưa đủ 20 khung).
| Câu hỏi | Kết quả |
|---|---|
| **Thông suốt (T1)?** | **Ô 1 → 10 có** — mọi ô có model đều gọi Qwen3-VL-4B / SAM 3 thật trên ảnh của lần chạy (log `runs/LVL-EXP-040/`), sổ `linevue` ghi đúng init → GOLD_READY → DRAFTED → SCORED → quyết định ô 5 → batch → draft → push (CVAT task 34, 35). **Ô 11–13 không chạy** (không có nhãn đã duyệt → không `enough` / `train`). Adapter RF-DETR thật cho ô 12 đã viết + test (chưa chạy GPU) |
| T2 gold không rò | ✅ (cổng `batch` chặn 700 ảnh gold / hold / đề thi / bàn giao) |
| Q3–Q4 chất lượng nháp (E10, 50 ảnh Gold LineVue) | nguyên khung F1 @ 0,5 **0,010**; cắt dải cáp + phóng ×2 **0,013** (@ 0,3: 0,042) — 65–96 % nháp là box cả ảnh đầu vào |
| Ô 10 công người | **không đo được thời gian** (dừng giữa chừng); đánh giá định tính của Andy: nháp làm **tốn thời gian hơn vẽ tay** → nháp Qwen zero-shot (hỏi theo lớp) **hại** trên LineVue |
| **Phase 1A** | **một phần** — ô 1–10 thông suốt, 11–13 chưa |
| **Phase 1B** | **KHÔNG ĐẠT** — nháp không giúp người |
**Phát hiện chính (F1–F3):** (F3, lớn nhất) pipeline **chưa khoá bước chuẩn bị ảnh** → độ phân giải hiệu dụng (~46 px / token nguyên khung) lớn hơn vết (42 px) · hỏi ép từng lớp → "gật đầu" (Qwen trả "[]" chỉ 14 / 100 lượt; 1 vết nhận 4 tên) · khi không thấy vết Qwen trả box cả ảnh đầu vào · (F1) không có nhánh NO khi thiếu gold · (F2) không có đường chấm lại cold start sau ô 5.

## 6. Đánh giá, bài học — giới hạn biết trước
1 người gán / duyệt (không chuyên gia cáp) · Gold LineVue 50 ảnh, phần lớn defect là ứng viên máy được Andy xác minh (thiên lệch vòng tròn — EXP-038 §6) · bent / broken không có gold → không chấm được · lô Stage 1 20 ảnh chỉ có nhãn khách cấp ảnh (không có đáp án vị trí) → chất lượng nhãn cuối chỉ đo cấp ảnh · Stage 2 trên ~20 ảnh chỉ kiểm thông suốt · prompt theo lớp dùng tên + định nghĩa Hydro (khách chưa định nghĩa lớp).

## 8. Câu hỏi cho Andy (trả lời trước khi duyệt)
| # | Câu hỏi | Đề xuất Claude |
|---|---|---|
| 1 | Luật ô 5: precision @ 0,5 ≥ 0,5 và ≥ 3 vết gold → YES | Giữ (mốc hoà vốn đã dùng ở RPT-011) |
| 2 | Lô Stage 1: 20 ảnh `train_fit` (10 anomaly + 10 good khách) | Giữ |
| 3 | Bước 11 cần ~1 giờ code adapter RF-DETR thật — làm luôn hay dừng thông suốt ở ô 11 | **Làm luôn** — không có thì Stage 2 qua pipeline không chạy được thật |
| 4 | Hỏi thêm GPT ở ô 3 (LineVue được gửi AI ngoài — QĐ 36) để so Qwen | Không ở EXP này (Phase 1: Qwen tại chỗ là đường chính); GPT đã có ở EXP-037 / 038 |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.4 | 2026-10-20 | **APPROVED — chạy tiếp ô 11–13** (QĐ 81, Andy #1238; CA-037: v1.3 ghi DONE sớm). Andy sửa xong task 35 → `pull` 57 nhãn (run `5ebdbe4e`) · ô 11 `enough` pilot 4 lớp (spaced 3 · deposit 13 · long_scratch 21 · crushed 19 nhãn; `other` 1 nhãn không đưa vào) · ô 12 `exp040_stage2.py train` (RF-DETR Small 2 epoch qua `pipeline.train`) · ô 13 nháp thử. Cấu hình / dữ liệu / tiêu chí không đổi so với v1.0 |
| v1.3 | 2026-10-20 | **DONE — Phase 1A một phần (ô 1–10), Phase 1B KHÔNG ĐẠT.** Andy #1224 dừng sửa CVAT (nháp làm tốn thời gian hơn vẽ tay); §5 kết luận; ô 11–13 không chạy. Word chưa xuất (chỉ khi Andy yêu cầu) |
| v1.2 | 2026-10-20 | **QĐ 80** (Andy #1217 "a", sau chẩn đoán §4.3): ô 3–9 làm lại với **cắt dải cáp + phóng ×2** (`exp040.py --crop`, tệp hậu tố `_crop`; dải cáp = hộp bao box cả cáp Qwen đã trả ở lượt nguyên khung, nới 10 %); chấm lại Gold LineVue; Stage 1 batch mới `s1b002` (cùng 20 ảnh) → task CVAT mới; task 34 bỏ (chưa pull). Bản nguyên khung giữ làm đối chứng. Sổ: quyết định ô 5 (QĐ 79) giữ — máy trạng thái không có đường "chấm lại cold start" sau ô 5 (phát hiện F2) → số cắt / phóng ghi tệp chấm, không chuyển trạng thái |
| v1.1 | 2026-10-20 | QĐ 79 (Andy #1203): ô 5 bỏ ngưỡng precision ≥ 0,5 → lớp có hỏi Qwen + có gold = YES |
| v1.0 | 2026-10-20 | **APPROVED** — Andy #1200 "chạy đi approve" (QĐ 77); §8 theo đề xuất (luật ô 5 · 20 ảnh train_fit · code adapter RF-DETR · không GPT) |
| v0.1 | 2026-10-20 | Kế hoạch (Andy #1198 "viết ngay thử nghiệm trên linevue dataset chạy full pipeline, đánh giá hiệu quả hoạt động như thật"; sau CA-035). Mã EXP-040 dùng cho E2E; việc "chấm lại Hydro theo E10" (#1184) nếu làm sẽ là mã sau |
