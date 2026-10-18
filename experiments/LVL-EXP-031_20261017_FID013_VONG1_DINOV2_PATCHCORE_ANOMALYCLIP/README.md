# LVL-EXP-031 — FID-013 vòng 1: DINOv2-small patch-feature kNN · PatchCore anomalib chuẩn · AnomalyCLIP zero-shot trên ô cáp LineVue (so mốc Qwen-kNN)
ID: LVL-EXP-031 | Version: v1.1 | Status: DONE | Date: 2026-10-18
Truy vết: [LVL-FID-013](../../docs/features/LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) **v0.7 APPROVED** §2 (vòng 1), §3 / §3.1 / §3a (dữ liệu, chỉ số, tiền xử lý), §7 (licence) · **QĐ 39** (AUROC trong lượt) · **QĐ 40** (ngoại lệ licence nội bộ) · QĐ 38 · [LVL-FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.1 §3.4 / §3.6 · mốc [LVL-EXP-030](../LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/README.md) · SRS-P1-002 · SRS-CS-005 · D-09 · LVL-DS-002 · Andy #766 / #767 "code và chạy gpu luôn" (= duyệt kế hoạch + chạy)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-031 -- python experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/exp031.py --branch dinov2_tile` (tương tự `dinov2_full`; PatchCore bằng `.venv-ad/Scripts/python.exe … --branch patchcore`; chỉ số `--part metrics`; thử khô `--limit 6`) | Phần nặng: `runs/LVL-EXP-031/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-013 vòng 1 — RQ1 (encoder), RQ2 (thuật toán, gián tiếp), RQ3 (zero-shot vs normal-reference) trên **cùng ảnh + cùng ô cáp**, detector-only |
| Chỉ số | **AUROC trong lượt** (QĐ 39, `stage0.auroc_within_runs`) + KTC + **Δ vs Qwen-kNN** ghép cặp · macro (phụ) · bảng từng lượt · AUROC gộp (tham khảo) · FP vị trí trên good · VRAM / thời gian |
| Đầu vào | `train_dev` 296 ảnh; bộ nhớ 526 good `train_fit`; 58 good để riêng (đặt ngưỡng vùng); bộ cáp `data/clean/LineVue_v1_cable/` |
| Đầu ra | `results/metrics.json`, `results/drafts_<nhánh>_train_dev.jsonl`; bản đồ lưới `runs/LVL-EXP-031/maps_*.npz` |
| Độ chính xác | AUROC trong lượt: **DINOv2 cả khung 0,845** (0,784–0,959) · **PatchCore 0,778** (0,700–0,887) · AnomalyCLIP 0,757 (0,662–0,867) · DINOv2 ô cáp 0,746 (0,663–0,909) — mốc Qwen-kNN 0,612; **cả 4 hơn mốc, KTC Δ không chứa 0** |
| Ổn chưa | **ĐẠT** về số (296 / 296 `scored`, sha256 mốc khớp) · **VRAM PatchCore đỉnh 8.008 MB > 6 GB** (tràn bộ nhớ chung — chạy được nhưng vượt tiêu chí C0 về tài nguyên; CA-024) |
| So với | mốc Qwen-kNN EXP-030 A: AUROC trong lượt **0,612** (0,514–0,736) |

## 1. Mục tiêu
Chạy 3 nhánh mới FID-013 vòng 1 + 1 cấu hình phụ, chấm cấp ảnh trên `train_dev`, so mốc Qwen-kNN (điểm thô EXP-030, không chạy lại).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Nhánh | FID-013 | Loại | Đầu vào | Model / cài đặt | Bộ nhớ / học |
|---|---|---|---|---|---|
| `dinov2_tile` | **E1-B** | normal-reference | ô cáp (bgfill → crop `crop_xyxy` → `np.rot90` → ô vuông cạnh = bề rộng dải, chồng 25 %) → **448 bicubic**, ImageNet | `facebook/dinov2-small` (HF, `models/hf`), patch 14 → 32 × 32, L2; điểm patch = 1 − cos tới patch gần nhất | 10 % patch / ảnh của 526 good, seed 0 |
| `dinov2_full` | **phụ — ngoài FID** | normal-reference | **cả khung bgfill** (như biến thể A) → 1344 × 756 → 96 × 54 patch | như trên | như trên |
| `patchcore` | **E1-C1** | normal-reference | ô cáp → `Resize(256)` bilinear (mặc định anomalib, không crop) + ImageNet | anomalib 2.7.0 `PatchcoreModel` (`wide_resnet50_2`, layer2 + 3, pooler 3 × 3 → 1536 × 32 × 32); `KCenterGreedy` + `SparseRandomProjection(eps 0.9)` coreset **0,1**; điểm patch = khoảng cách L2 tới phần tử bộ nhớ gần nhất (k 1, như anomalib) | **mọi** patch ô cáp của 526 good → coreset |
| `anomalyclip` | **E1-ZS1** | zero-shot detector trên ROI cáp LineVue | ô cáp → 518 (`test.sh` repo) | repo `zqhang/AnomalyCLIP` (MIT), checkpoint trong repo | **không** dùng ảnh LineVue để xây detector |
- **Chung (FID-013 §3 / §3.1):** bản đồ ô → pixel gốc (bilinear, gộp ô chồng bằng **max**, `stage0.tiles_to_pixel_map`) → **lưới 23 × 42** trên khung gốc (= lưới token biến thể A) → `image_score` top 1 % token trong mask cáp (min 3, như A) → AUROC trong lượt; ngưỡng vùng = phân vị 99 token đã làm mượt trên **58 good để riêng** (một lần / nhánh) → vùng → FP vị trí trên good. Mốc: sha256 `drafts_A_train_dev.jsonl` + danh sách 58 good kiểm trước khi chạy (lệch → dừng).
- **Dự phòng (FID-013 §2):** AnomalyCLIP không chạy được trên 6 GB → WinCLIP chỉ khi đủ hồ sơ checkpoint + licence; không → dừng nhánh zero-shot.
- **Không có ngưỡng "đạt"** (FID-013 §1). Không chỉnh cấu hình theo số `train_dev`; không chạm `hold` / đề thi. Pointing: chưa có P0b → "vị trí chưa đánh giá".
- **C0 hợp lệ:** 296 / 296 ảnh có `status`; VRAM đỉnh ≤ 6 GB; sha256 mốc khớp.
- **Khác FID / chuẩn — ghi rõ:** (1) `dinov2_full` là cấu hình phụ ngoài FID: mốc A dùng **cả khung**, các nhánh FID dùng **ô cáp** → so RQ1 bị lẫn đầu vào; `dinov2_full` so DINOv2 vs Qwen **cùng đầu vào cả khung**. (2) PatchCore: coreset chạy fp16 trên GPU, chiếu theo khúc (cùng thuật toán anomalib); bản đồ dùng điểm patch thô 32 × 32 (không qua `AnomalyMapGenerator` làm mờ σ 4); điểm ảnh tính chung bằng `stage0.image_score` cho mọi nhánh (không dùng `pred_score` anomalib). (3) Backbone timm `wide_resnet50_2.racm_in1k` (mặc định anomalib / timm) — licence weights chưa kiểm (QĐ 40).

## 3. Cách chạy
`exp031.py` (`--branch` → `runs/LVL-EXP-031/maps_<nhánh>.npz` + `resources_<nhánh>.json`; `--part metrics` → `results/`). Thử khô `--limit 6` cả 3 nhánh + metrics chạy được (V0 #767). Ước (V3): DINOv2 vài phút / nhánh; PatchCore ~2,1 triệu patch → coreset ~215 nghìn (greedy ~20–40 phút).

## 4. Kết quả (V0 — `results/metrics.json`, `results/drafts_<nhánh>_train_dev.jsonl`; bản đồ `runs/LVL-EXP-031/maps_*.npz`; log `runs/LVL-EXP-031/stdout_*.log`; `RUN_INFO.json` mã 0)
### 4.1 Đầu vào
![Hình 1 — đầu vào từng nhánh](figs/e31_inputs.png)
Mọi nhánh "ô cáp" dùng **cùng** dải cáp (bgfill → `crop_xyxy` → `np.rot90`) cắt ~4 ô vuông 357 px, chồng 25 %; mỗi model phóng ô theo cỡ vào riêng (FID-013 §3a). Cấu hình phụ DINOv2 nhìn **cả khung** như mốc Qwen A.

### 4.2 Bản đồ điểm (minh hoạ, cùng ảnh lỗi)
![Hình 2 — bản đồ điểm từng nhánh](figs/e31_maps.png)
Chưa có vết do người khoanh (P0b dời sau kiểm nhãn — QĐ 44) → hình chỉ để đọc cách mỗi model "nhìn", **vị trí chưa chấm**.

### 4.3 Chỉ số
![Hình 3 — AUROC trong lượt, Δ so mốc, FP](figs/e31_results.png)
| Nhánh | Loại | AUROC trong lượt (KTC) | macro (phụ) | Δ so Qwen-kNN (KTC ghép cặp) | AUROC gộp (tham khảo) | FP good | VRAM đỉnh · thời gian (880 ảnh) |
|---|---|---|---|---|---|---|---|
| Qwen-kNN A (mốc EXP-030) | normal-ref | 0,612 (0,514–0,736) | 0,668 | — | 0,604 | 24,5 % | — |
| E1-B DINOv2-small, ô cáp | normal-ref | 0,746 (0,663–0,909) | 0,785 | +0,134 (+0,072 → +0,240) | 0,827 | 18,0 % | 851 MB · 89 s |
| DINOv2-small, cả khung (phụ, ngoài FID) | normal-ref | **0,845** (0,784–0,959) | 0,872 | **+0,233** (+0,166 → +0,325) | 0,857 | 7,2 % | 991 MB · 129 s |
| E1-C1 PatchCore WRN50 (anomalib 2.7.0), ô cáp | normal-ref | 0,778 (0,700–0,887) | 0,809 | +0,166 (+0,077 → +0,257) | 0,862 | 22,3 % | **8.008 MB** · 1.819 s |
| E1-ZS1 AnomalyCLIP, ô cáp 518 | **zero-shot** (ROI cáp LineVue + ngưỡng hiệu chỉnh LineVue) | 0,757 (0,662–0,867) | 0,795 | +0,145 (+0,020 → +0,257) | 0,745 | 7,2 % | 5.048 MB · 1.084 s |
- Từng lượt (insp_04 / 05 / 19 / 29 / 40): DINOv2 cả khung 0,94 / 0,77 / 0,94 / 0,71 / 1,00 · PatchCore 0,78 / 0,69 / 0,90 / 0,68 / 1,00 · AnomalyCLIP 0,80 / 0,73 / 0,82 / 0,63 / 1,00 · DINOv2 ô 0,80 / 0,66 / 0,89 / 0,57 / 1,00 · Qwen A 0,61 / 0,52 / 0,69 / 0,52 / 1,00.
- PatchCore: 2.320.384 patch → coreset 232.038 (0,1), chiếu 361 chiều (`SparseRandomProjection` eps 0,9). AnomalyCLIP: checkpoint `9_12_4_multiscale_visa/epoch_15.pth`, CLIP ViT-L/14@336 — chạy vừa 6 GB, **không cần** dự phòng WinCLIP.
- Mọi nhánh 296 / 296 `scored`; sha256 mốc (`drafts_A_train_dev.jsonl`, danh sách 58 good) khớp.

## 5. Kết luận: ĐẠT (số hợp lệ); PatchCore vượt VRAM
**ĐẠT** tiêu chí số (296 / 296, mốc khớp). Nội dung (V3 — gợi ý, không nhân quả, FID-013 §4.2):
1. **RQ1 (encoder):** DINOv2-small cao hơn Qwen-kNN trong thiết lập đã khoá (ô cáp +0,134; cả khung +0,233) — **gợi ý** encoder / biểu diễn có ảnh hưởng; chưa cô lập (cỡ vào, lưới, cách lấy bộ nhớ khác).
2. **RQ2 (thuật toán, gián tiếp):** PatchCore 0,778 > DINOv2 ô cáp 0,746 nhưng KTC chồng nhau → **chưa phát hiện khác biệt rõ**; khác cả backbone lẫn thuật toán.
3. **RQ3 (zero-shot):** AnomalyCLIP không dùng ảnh LineVue để xây detector vẫn hơn mốc (+0,145, KTC sát 0) và **chưa phát hiện khác biệt rõ** so PatchCore → hợp kịch bản khách mới chưa có ảnh good; không suy ra "không cần ảnh good".
4. FP: DINOv2 cả khung và AnomalyCLIP thấp nhất (7,2 %); PatchCore / DINOv2 ô cáp cao (18–22 %).
5. **Phát hiện ngoài kế hoạch:** cấu hình phụ DINOv2 **cả khung** tốt nhất (0,845) — trái với Qwen (cả khung kém nhất). Cần lưu ý có thể một phần do khác biệt nền / viền giữa lượt (bài học EXP-030) — chỉ số trong lượt đã giảm rủi ro này nhưng chưa loại hẳn.

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Chỉ 5 / 14 lượt đủ 2 nhãn → KTC rộng; nhãn khách có thể lẫn (#772) → số là **trên nhãn khách v4**; vị trí chưa chấm.
- **Bài học CA-024:** PatchCore đầy đủ (2,3 triệu patch) vượt 6 GB nhiều lần; ba lần sửa (tensor tạm greedy, chiếu trên GPU, `cdist` fp32) → bản cuối 6,4 ms / vòng, lưu bộ nhớ coreset ra đĩa. Muốn vừa 6 GB thật cần giảm patch (vd. bộ nhớ sạch nhỏ hơn) hoặc fp16 toàn phần.
- **Vì sao không thử thêm** (DINOv2 trên ô phóng ×2, PatchCore trên backbone DINOv2, WinCLIP): FID-013 vòng 1 khoá 3 nhánh + 1 phụ; thêm cấu hình = vòng 2 / FID mới, Andy duyệt.
- **Dùng tiếp (QĐ 42):** DINOv2 cả khung + AnomalyCLIP (+ PatchCore vòng 2 sau khi bộ nhớ sạch) cho **quét kiểm nhãn FID-014** (Hướng 1); làm bước tìm thay Qwen = **phương án cải tiến** (Hướng 2) chỉ khi có bằng chứng đầu-cuối + James đồng ý.

## 6b. Việc tiếp
FID-014 (kiểm nhãn) → bộ nhớ sạch + P0b → chấm vị trí + chạy lại trên nhãn đã kiểm (2 estimand) → FID-013 vòng 2 nếu cần.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-18 | **DONE** — 4 nhánh chạy mã 0 (PatchCore chạy lại 3 lần — CA-024); kết quả §4 + 3 hình (`make_figs.py`) + Word `report_v1.1.docx` (QĐ 41) |
| v1.0 | 2026-10-17 | **APPROVED** — Andy #767 "code và chạy gpu luôn" (duyệt kế hoạch FID-013 v0.7 vòng 1 + chạy GPU khi Andy ngủ); thử khô `--limit 6` OK |
