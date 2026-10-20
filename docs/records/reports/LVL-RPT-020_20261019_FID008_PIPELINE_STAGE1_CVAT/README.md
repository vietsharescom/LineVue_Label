# LVL-RPT-020 — Kết quả chạy FID-008 (pipeline một người dùng) nối toàn hệ thống đêm 18 → 19/10: Stage 1 khứ hồi thật trên CVAT (p10c · b001)
ID: LVL-RPT-020 | Version: v0.2 | Status: DRAFT | Date: 2026-10-20
Truy vết: SRS-P1-005 · SRS-P1-006 · ADD-11a / 11b (SRS v0.10) · [FID-008 v1.0 APPROVED](../../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) (QĐ 62 / 63) · [FID-006 v1.2](../../../features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) · [3 slide James](../../source/20261009_james_slides/all.jpg) ô 9–11 · hàng đợi #976–#1012 · Andy #1145 / #1146
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** (biết lần chạy đêm qua đạt gì, hỏng ở đâu, làm gì tiếp) | Word: `LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx` (sinh bởi [make_report.py](make_report.py)) | Số: **V0** (đọc từ tệp kho) trừ khi ghi khác

> Báo cáo **tổng hợp lần chạy pipeline**, không phải báo cáo một thí nghiệm (AIMS E9): số Qwen / SAM 3 ở đây chỉ là **quan sát phụ** (n nhỏ, nháp lấy từ dự đoán lưu EXP-008); đánh giá Qwen / SAM 3 đủ cỡ nằm ở EXP-003 / 008 / 011 / 025 (trỏ bằng mã).

## 0. Tóm tắt một trang
| Câu hỏi | Trả lời |
|---|---|
| Đã chạy gì | FID-008 v1.0 APPROVED → code `src/lvl/stage1.py` + `src/lvl/pipeline.py` + CLI `python -m lvl.pipeline <dự án> <bước>` → **vòng Stage 1 thật trên CVAT** cho dự án `hydro_sim`, lớp `welded_strand`: lô **p10c** (3 khung, task CVAT 28) và lô **b001** (17 khung, task CVAT 29) |
| Đường nối có thông không | **CÓ — ĐẠT.** Lô → nháp (kiểm `image_sha256`) → push CVAT → Andy sửa → cổng checklist → pull → kho nhãn đã duyệt (không ghi đè). Khứ hồi p10c 3 / 3 mask trùng điểm ảnh; checklist chặn đúng khi thiếu tag; nháp cài sai bị xoá 1 / 1 |
| Nháp có giúp người không | **KHÔNG.** Lô b001: 16 nháp tự nhiên → Andy **xoá 15, sửa 1, chấp nhận 0**; so chuyên gia 0 / 17 khung có welded → nháp đúng **0 / 16**; 12 / 16 mask là **cả sợi cáp** |
| Công người | p10c 30 phút / 3 khung (gồm học giao diện CVAT) · b001 10 phút / 17 khung (~35 s / khung) |
| Andy so chuyên gia | khớp **16 / 17** khung b001; lệch 1: `C02_A02_frame_000354` Andy giữ welded, chuyên gia gọi deposit |
| Test tự động | `tests/test_lvl_stage1.py` 18 + `tests/test_lvl_pipeline.py` 18; toàn dự án **348 xanh** |
| ADD-11a (nối liền kỹ thuật) | **Stage 1 xong; Stage 2 trong pipeline chưa chạy** (`enough` → `train` → `keep` → `enable` cần GPU + README EXP P12 — CT-039) |
| ADD-11b (bằng chứng model) | chưa — sổ chưa có lớp nào `ENOUGH_LABELS` / `STAGE2` |
| Việc tiếp | (1) CT-039 Stage 2 qua pipeline · (2) đổi nguồn nháp: box thay point, lọc mask cả cáp, Qwen 4B (RPT-019 §8a mục 2) · (3) CT-038 sửa `inject_errors` · (4) Andy quyết khung 354 |

## 1. Đề bài và tiêu chí
- **Đề bài (slide James ô 9–11, SRS-P1-005 / 006):** pipeline một người dùng — nháp VLM + SAM 3 → người sửa trong CVAT → nhãn đã duyệt → (Stage 2) model riêng dự án.
- **Tiêu chí FID-008 §4:** P1–P9, P10 a-b (test tự động), **P10 c** (thử thật 3 khung: push → sửa → pull khớp loại / toạ độ / mask / `annotation_id`), P11 taxonomy, **P12** chạy trọn Hydro (§3.8, Q1 = A: 1 lớp `welded_strand` trước).
- **Phạm vi lần chạy này:** P10 c + nửa đầu P12 (Stage 1). Ảnh: khung **DEV / TRAIN** của Hydro (bộ CableInspect-AD), **chặn 289 ảnh gold**.

## 2. Các bước đã chạy (V0 — `projects/hydro_sim/data/`)
| Bước CLI | p10c | b001 |
|---|---|---|
| `batch` | 3 khung DEV → `batches/p10c.json` | 17 khung DEV (bỏ 3 khung p10c) → `batches/b001.json` |
| `draft` (nguồn a `stored_sam3`) | 3 nháp welded — dự đoán lưu EXP-008 **Qwen3-VL-4B point** → SAM 3 | EXP-008 4B chỉ có ở 3 khung đã dùng → đổi **Qwen3-VL-2B point** → 16 nháp tự nhiên + **1 nháp cài sai** (`inject_rate` 0,05, seed 0) |
| `push` | task CVAT **28** `hydro_sim-p10c` | task CVAT **29** `hydro_sim-b001` |
| Andy sửa | 30 phút | 10 phút |
| `pull` lần 1 | **chặn đúng** — 3 khung chưa có tag `lvl_checklist` (cổng T6), không lưu gì | — |
| `pull` | ĐẠT → `labels/reviewed/p10c.json` | ĐẠT → `labels/reviewed/b001.json` |

SAM 3: `facebook/sam3` rev `3c879f39826c`, fp16, RTX 2060. Box nháp = khung bao của mask SAM 3 (Qwen chỉ cho 1 điểm, không có box Qwen).

## 3. Kết quả
### 3.1 Đường nối (kỹ thuật) — ĐẠT
| Kiểm | Kết quả |
|---|---|
| Khứ hồi CVAT (P10 c) | push → kéo về chỉ đọc: **3 / 3 mask trùng điểm ảnh** |
| Cổng checklist | thiếu tag → `pull` từ chối; đủ tag 3 / 3 → lưu |
| Truy vết nháp | nháp mang `image_sha256` khớp manifest lô; `config_hash` / `revision` / `prompt_version` ghi trong `draft` |
| Nháp cài sai (kiểm người duyệt) | b001: 1 / 1 bị Andy xoá (`accepted_or_kept` 0) |
| Kho nhãn | ghi một lần, không ghi đè (số thời gian b001 ghi ở PROJECT_STATUS #1003 vì kho đã lưu trước) |
| Lỗi tìm thấy khi chạy thật | khoá chạy lại `draft` không tính tệp nguồn → đổi nguồn bị bỏ qua nhầm → **đã sửa** (khoá gồm sha256 tệp + meta, thêm test) |

### 3.2 Thao tác người duyệt (luật FID-006, IoU box ≥ 0,3)
| Lô | Nháp tự nhiên | ACCEPT | EDIT | DELETE | ADD | Nhãn đã duyệt |
|---|---|---|---|---|---|---|
| p10c (3 khung) | 3 | 0 | 1 | 2 | 1 | 2 welded `draft_edited` (khung 011, 123) + khung 421 `no_object_confirmed` |
| b001 (17 khung) | 16 | 0 | 1 | 15 | 0 | 1 welded + 16 khung `no_object_confirmed` |

p10c khung 123: Andy giữ `annotation_id` nhưng mask nới ~4 lần → IoU 0,19 → luật tính DELETE + ADD.

### 3.3 Chất lượng nháp (quan sát phụ, n nhỏ)
- **b001 so chuyên gia:** 0 / 17 khung có welded → 16 nháp 2B đều sai (precision 0). Lô toàn âm → **không đo được recall**.
- **Kiểu sai:** 12 / 16 nháp là **mask cả sợi cáp** (box rộng 1920 px, điểm SAM 3 0,99 — điểm Qwen → SAM 3 chọn mask lớn nhất); 4 nháp còn lại trùng vết deposit / long scratch / gần crushed (nhầm lớp).
- **Khớp kết quả cũ:** EXP-003 / 008 đã thấy 1 điểm → SAM 3 tô cả cáp; EXP-025 box > point. Slide James ghi **box → SAM 3**.
- **Hình** ([figs/b001_17_khung.png](figs/b001_17_khung.png), sinh bởi [fig_b001.py](fig_b001.py) — V0 từ `drafts/b001.json`, `labels/reviewed/b001.json`, nhãn chuyên gia): đỏ = nháp Qwen 2B point → SAM 3 (mask + box) · vàng = nhãn Andy sau sửa · xanh lá = nhãn chuyên gia (mọi lớp). 12 / 16 nháp có box ≥ 90 % bề ngang khung = mask tô cả sợi cáp; 4 nháp còn lại nằm trên vết **khác lớp** (deposit, crushed, crushed + deposit) — Qwen trỏ đúng chỗ có vết nhưng gọi sai lớp vì lô chỉ hỏi welded.

![Lô b001 — 17 khung: nháp (đỏ), nhãn Andy (vàng), nhãn chuyên gia (xanh lá)](figs/b001_17_khung.png)

- **Sai truy vết phát hiện khi vẽ hình (2026-10-20):** `drafts/b001.json` ghi `model = "qwen3vl-4b point (EXP-008) …"` nhưng `source_run_id = exp008_qwen3vl_2b` (tệp dự đoán 2B) — `scripts/pipeline_hydro_args.py` ghi cứng "4b" vào meta. Số trong báo cáo này đúng (2B, theo `source_run_id`); meta sai → CT-046.
- Nhắc lại số đủ cỡ (không phải từ lần chạy này): EXP-011 welded 4B point box F1 0,79 trên gold 289; DEV20 4B trúng 2 / 2 welded, 2B P 0,05.

### 3.4 Người so chuyên gia
Andy khớp chuyên gia **16 / 17** khung b001. Lệch: `C02_A02_frame_000354` — Andy welded [1813, 461, 107, 101], chuyên gia **deposit** [1813, 451, 107, 133] cùng chỗ (nháp gọi nhầm deposit → welded, người giữ nhãn nháp). Cách sửa đề xuất: lô sửa riêng (kho không ghi đè) — chờ Andy (RPT-019 §8a mục 6). **QĐ 73 (2026-10-20):** Andy xem ảnh so sánh rồi chọn; tới lúc đó khung này loại khỏi train.

![Khung 354: vàng = Andy (welded), xanh = chuyên gia (deposit); hàng 1 mẫu welded, hàng 2 mẫu deposit — nhãn chuyên gia TRAIN](figs/khung354_so_sanh.png)

## 4. Đánh giá theo tiêu chí
| Tiêu chí | Trạng thái |
|---|---|
| P1–P9, P10 a-b, P11 (test tự động) | ✅ 36 test FID-008 / 006 trong 348 xanh |
| P10 c thử thật 3 khung | ✅ ĐẠT (p10c) |
| P12 Stage 1 trên Hydro | ✅ chạy trọn (p10c + b001), nhãn vào kho |
| P12 Stage 2 (`enough` → `train` → `keep` → `enable`) | ❌ chưa — CT-039 (README EXP + GPU) |
| ADD-11a | ⚠️ Stage 1 nối liền; Stage 2 chưa |
| ADD-11b | ❌ chưa có model trong sổ |
| Giá trị auto-label (FID-006 bước 3: công sửa nháp vs vẽ tay) | ❌ chưa đo; lần này nháp xấu → sửa = chủ yếu xoá |

## 5. Kết luận
1. **Hệ thống nối thông**: lần đầu một lệnh đi từ lô ảnh → nháp → CVAT → người sửa → kho nhãn đã duyệt, có cổng chặn và truy vết.
2. **Điểm yếu nằm ở nguồn nháp**, không ở đường nối: Qwen point → SAM 3 cho mask cả cáp; nháp 2B gần vô dụng trên lô này.
3. Chưa đủ để gọi "deploy" theo ADD-11a — thiếu Stage 2 qua pipeline.

## 6. Việc tiếp (đã có mã)
| # | Việc | Mã |
|---|---|---|
| 1 | README EXP P12 Stage 2 qua pipeline → Andy duyệt → GPU | CT-039 |
| 2 | Đổi nguồn nháp lô tiếp: box thay point · lọc mask cả cáp · Qwen 4B trực tiếp | RPT-019 §8a mục 2 (Andy quyết) |
| 3 | Sửa `stage1.inject_errors` (box rộng hết khung không dịch được → nháp cài sai trùng nháp thật, gặp ở khung 606) | CT-038 |
| 4 | Khung 354: sửa nhãn bằng lô sửa riêng? | RPT-019 §8a mục 6 (Andy) |
| 5 | Đo công sửa nháp vs vẽ tay | FID-006 bước 3 |

## 7. Nguồn số (V0)
`projects/hydro_sim/data/batches/{p10c,b001}.json` · `data/drafts/{p10c,b001}.json` · `data/labels/reviewed/{p10c,b001}.json` (trường `ops`, `checklist`, `timing`) · `runs/pipeline_hydro/*_{batch,draft,push,pull}.json` (tham số CLI) · PROJECT_STATUS hàng đợi #992, #999–#1012 · [LVL-SES-20261018-04](../../sessions/2026-10/LVL-SES-20261018-04.md) · [RPT-019 §5](../LVL-RPT-019_20261019_BAO_CAO_TONG_DU_AN/README.md) · [RPT-018](../LVL-RPT-018_20261018_BAN_DO_PIPELINE/README.md). Dữ liệu ảnh ngoài git.

## 8. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-20 | + hình lô b001 17 khung (Andy #1179) + ảnh so sánh khung 354 (QĐ 73) + ghi sai truy vết meta 2B / 4B (CT-046). Word chưa xuất lại (chỉ khi Andy yêu cầu — #1064) |
| v0.1 | 2026-10-19 | Bản đầu (Andy #1145 / #1146) |
