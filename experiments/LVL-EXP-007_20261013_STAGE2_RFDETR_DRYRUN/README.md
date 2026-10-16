# LVL-EXP-007 — FID-007 bước 0–1: kiểm licence checkpoint + thử khô train RF-DETR (box) / RF-DETR-Seg NANO trên vài chục khung TRAIN v3
ID: LVL-EXP-007 | Version: v1.2 | Status: DONE | Date: 2026-10-13
Truy vết: SRS-ST2-001 / 002 (SL2-2a *"Train model v1 — On all verified labels"*, SL2-2b *"boxes and masks"*) · **LVL-FID-007 v1.0 §3.7 bước 0–1** + §3.2 (hai nhánh box / mask) · PA-015 (pretrain chỉ trọng số công khai) · Andy #339 (soạn đêm) · **Andy #352 duyệt cổng 2 + 3**, #353 cho chạy
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-007 -- python experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/exp007.py` (tham số chốt: [config.yaml](config.yaml))

> **v1.0:** trọng số NANO đã tải ([scripts/fetch_rfdetr_weights.py](../../scripts/fetch_rfdetr_weights.py), md5 khớp `rfdetr` 1.8.3, sha256 trong `projects/hydro_sim/models/pretrain/fetch_record.json`, ~0,5 GB). Model train trên hydro_sim **chỉ dùng nội bộ** (Hydro CC BY-NC-SA 4.0, LVL-DS-001).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | (0) chốt checkpoint nào được dùng (licence đúng bản) · (1) kiểm adapter + định dạng + VRAM / thời gian trên RTX 2060 trước khi train full (FID-007 bước 2) |
| Chỉ số | Bước 1 là **kiểm kỹ thuật**: chạy hết không lỗi, VRAM đỉnh, s / epoch, COCO đọc đúng box / mask, khung chỉ-có-box **không** vào nhánh mask, lưu / khôi phục checkpoint. Không đo chất lượng |
| Đầu vào | 48 khung TRAIN v3: train 20 đủ mask + 10 chỉ-có-box + 10 sạch · valid 8 đủ mask, đơn vị khác train (rút theo lỗi vật lý, 1 khung / đơn vị, seed 0) — không gold, không TEST |
| Đầu ra | 2 checkpoint thử (box NANO, Seg NANO) trong `runs/LVL-EXP-007/<nhánh>/` (ngoài git) + `results/dryrun.json`; chưa ghi hồ sơ model FID-007 §3.3 (thử khô, không phải model v1) |
| Độ chính xác | Không đo ở bước này |
| Ổn chưa | **ĐẠT C0–C3** (2026-10-13, mã 0, 1 phút 37 s cả hai nhánh): box NANO 15,7 s / epoch, VRAM reserved 2.638 MB; Seg NANO 22,3 s / epoch, 3.540 MB (≤ 5,5 GB) |
| So với model nào | — |
| Cải thiện | Bước 2: adapter `train_rfdetr.py` + test, README train full TRAIN v3 (nhánh box + mask) — VRAM còn dư, có thể thử batch / NANO lớn hơn |

## 1. Bước 0 — licence checkpoint (đọc nguồn chính 2026-10-13, V1)
| Checkpoint | Licence (nguồn) | Dùng ở FID-007? |
|---|---|---|
| RF-DETR **Detection** Nano / Small / Medium / Large | **Apache 2.0** — README chính thức `github.com/roboflow/rf-detr` mục License (đọc 2026-10-13) | ✅ đề xuất (nhánh box) |
| RF-DETR **Segmentation** Nano / Small / Medium / Large | **Apache 2.0** — cùng nguồn | ✅ đề xuất (nhánh mask) |
| RF-DETR Detection XL / 2XL, Atto / Femto / Pico (gói `rfdetr_plus`) | **PML 1.0** — cùng nguồn | ❌ không dùng (chưa cài, licence khác) |
| RF-DETR Segmentation XL / 2XL | README ghi Apache 2.0 (khác bản Detection XL) | ❌ không cần (6 GB) |
| Mask2Former `facebook/mask2former-swin-tiny-coco-instance` | Hugging Face hiển thị **"License: other"**, model card **không có điều khoản** (đọc 2026-10-13) | ❌ **chưa dùng** — không đủ căn cứ; xét lại nếu có điều khoản rõ |
| Code `rfdetr` 1.8.3 (đã cài) | Apache-2.0 — `rfdetr-1.8.3.dist-info/licenses/LICENSE` (V0) | ✅ |

**Còn phải làm trước khi tải (cổng 2):**
- README trên GitHub là **bản hiện tại**, có thể mới hơn 1.8.3 → khi tải, ghi URL tải thật trong `rfdetr/assets/model_weights.py` của bản 1.8.3 (vd `storage.googleapis.com/rfdetr/…`), sha256 tệp, và lưu bản licence (README mục License + `LICENSE`) vào `projects/hydro_sim/models/pretrain/` kèm sha256 → khối `pretrain:` theo khuôn `model_licences.sam3`.
- Trọng số COCO / Objects365 dùng để pretrain checkpoint: chưa tra điều khoản dữ liệu gốc — ghi "chưa kiểm" trong khối `pretrain`.
- **Dung lượng tải chưa biết** → kiểm kích thước trước khi tải; > 1 GB → hỏi Andy.

## 2. Bước 1 — thử khô (kế hoạch, chốt trước khi chạy)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Cổng | Khối `pretrain` qua `stage2.check_pretrain` (sha trọng số + licence); manifest qua `stage2.build_manifest` (kiểm rò, `mask_status`); adapter chỉ nhận manifest đã kiểm (T13) |
| C1 | Chạy được | Box NANO + Seg NANO, 2 epoch mỗi model, mã thoát 0, 0 OOM; VRAM đỉnh ≤ 5,5 GB (ghi 3 loại như EXP-003 T4) |
| C2 | Định dạng | Ảnh / box / mask đọc đúng (đếm khớp manifest); khung chỉ-có-box **không** có trong tập nhánh mask (kiểm khi chạy với `rfdetr` 1.8.3 — xác nhận điều đã đọc ở `coco.py` 170–172, `criterion.py` 442–543) |
| C3 | Lưu / khôi phục | Lưu checkpoint → nạp lại → dự đoán trên 2 khung trùng lần trước (hoặc ghi rõ lệch do GPU) |

**Cách làm ở v1.0 (khác v0.1, ghi rõ):**
- **Không viết adapter `src/lvl/train_rfdetr.py` ở bước này** — thử khô dùng [exp007.py](exp007.py) gọi thẳng `rfdetr`; adapter + test viết ở bước 2 sau khi biết định dạng / VRAM thật.
- **C0 manifest:** `stage2.build_manifest` sẽ **từ chối** (chưa lớp nào `ENOUGH_LABELS` — đúng FID-007) → thử khô **kiểm rò trực tiếp** trong `exp007.py`: mọi khung ∈ TRAIN v3, không khung val / test, đơn vị train ∩ valid = ∅, đơn vị ∩ val / test = ∅, không trùng khung. C0 pretrain vẫn qua `stage2.check_pretrain` thật.
- **C2** đọc lại tệp COCO đã xuất (pycocotools): đếm ảnh / nhãn khớp, nhánh mask 0 khung chỉ-box, 0 mask rỗng.
- **C3:** nạp `checkpoint_best_total.pth` **2 lần độc lập** → dự đoán 2 khung valid (ngưỡng 0, top 20) → lệch < 1e-3 = ĐẠT; ghi thêm lệch so model trong bộ nhớ (có thể khác vì checkpoint tốt nhất / EMA — chỉ ghi, không tính đạt).
- Tham số train: 2 epoch, batch 2, grad_accum 1, num_workers 0, độ phân giải mặc định của NANO.
- Thử khô CPU `--fake` (2026-10-13): rò sạch, C0 qua cả hai checkpoint, C2 ĐẠT (box train 40 ảnh / 43 nhãn, valid 8 / 10; mask train 30 / 30, valid 8 / 10) — [results/dryrun_fake.json](results/dryrun_fake.json).

Ước GPU: vài phút (chưa đo).

## 3. Chạy
`python scripts/run_exp.py LVL-EXP-007 -- python experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/exp007.py` — [RUN_INFO.json](RUN_INFO.json): 13:35:23 → 13:37:00 UTC, mã 0, commit `c809e5a` **+ sửa chưa commit** (`git_dirty: true` — exp007.py / config.yaml / README chưa commit lúc chạy; commit ngay sau). Môi trường: `rfdetr` 1.8.3, torch 2.13.0+cu130, RTX 2060 6 GB. Log `runs/LVL-EXP-007/stdout_20261013T133523Z.log` (ngoài git).

## 4. Kết quả (V0 [results/dryrun.json](results/dryrun.json))
| # | Tiêu chí | Box — RFDETRNano | Mask — RFDETRSegNano | Kết luận |
|---|---|---|---|---|
| C0 | Cổng pretrain `stage2.check_pretrain` (sha256 trọng số + LICENSE) · kiểm rò trực tiếp | qua (sha `d8d6b9ee…`) | qua (sha `a44613a4…`) | **ĐẠT** — 48 khung ∈ TRAIN v3, 0 khung val / test, đơn vị train ∩ valid = 0, đơn vị ∩ val / test = 0 |
| C1 | Chạy 2 epoch, 0 OOM, VRAM ≤ 5,5 GB | 31,5 s (15,7 s / epoch) · torch allocated 2.251 / reserved 2.638 MB · nvidia-smi toàn GPU 3.954 MB | 44,7 s (22,3 s / epoch) · 2.749 / 3.540 MB · 4.854 MB | **ĐẠT** (nvidia-smi gồm ~1,1 GB tiến trình khác lúc chạy) |
| C2 | Định dạng | train 40 ảnh / 43 nhãn · valid 8 / 10 | train 30 / 30 · valid 8 / 10 · 0 khung chỉ-box · 0 mask rỗng | **ĐẠT** |
| C3 | Lưu / khôi phục `checkpoint_best_total.pth` | nạp 2 lần → lệch 0,0 / 0,0 (2 khung, top 20) | lệch 0,0 / 0,0, 20 mask / khung | **ĐẠT** |

Ghi thêm (không tính đạt): dự đoán của model **trong bộ nhớ** sau `train()` **khác** checkpoint nạp lại trên cả 2 khung (khác danh sách lớp top 20) — khả năng do `checkpoint_best_total` là bản tốt nhất (EMA / regular) chứ không phải trọng số cuối (V3, chưa kiểm). Bước 2: **luôn nạp lại checkpoint** để dự đoán / chấm, không dùng model trong bộ nhớ. Mỗi nhánh lưu 3 tệp: `checkpoint_best_ema / _regular / _total.pth`.

**Báo cáo Word:** [report_v1.2.docx](report_v1.2.docx) — hình [fig_exp007.py](fig_exp007.py) → [figs/fig1_resources.png](figs/fig1_resources.png) (thời gian + VRAM, C1) · [figs/fig2_data.png](figs/fig2_data.png) (khung / nhãn mỗi nhánh, C2) · [figs/fig3_examples.png](figs/fig3_examples.png) (3 loại khung); Word [make_report.py](make_report.py), số đọc từ `results/`.

## 5. Kết luận
Bước 1 FID-007 **ĐẠT**: `rfdetr` 1.8.3 train được cả hai nhánh trên RTX 2060 với dữ liệu COCO xuất từ hydro_sim; nhánh mask chỉ nhận khung đủ mask; checkpoint khôi phục ổn định. Chỉ số mAP trong log (2 epoch, 8 khung valid) **không có nghĩa chất lượng** — không dùng.

## 6. Giới hạn
Thử khô 2 epoch / 48 khung; khung sạch không kiểm lân cận thời gian với khung valid (valid chỉ chọn theo đơn vị); `stage2.build_manifest` chưa chạy (đúng FID: chưa lớp nào `ENOUGH_LABELS`) — bước 2 phải đi qua manifest + adapter (T13).

## 7. Việc tiếp
README bước 2 (FID-007 §3.7): adapter `src/lvl/train_rfdetr.py` + test không GPU; train full TRAIN v3 hai nhánh; Andy duyệt trước khi chạy.

| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-14 | Sửa nhỏ sau DONE (Andy #411 "báo cáo chưa thấy gì"): thêm hình + báo cáo Word v1.2; ghi chú Mask2Former sau đó Q15 = A (Andy #364) và bài học EXP-010 (num_workers, VRAM tràn). Không đổi số / kết luận |
| v1.1 | 2026-10-13 | **DONE** — chạy GPU mã 0: C0–C3 ĐẠT; §3–§7 điền (V0 `results/dryrun.json`) |
| v1.0 | 2026-10-13 | **APPROVED** (Andy #352 cổng 2 + 3, #353 cho chạy): trọng số NANO đã tải; `exp007.py` + `config.yaml`; C0 manifest = kiểm rò trực tiếp (build_manifest từ chối đúng FID); adapter để bước 2; C3 = 2 lần nạp độc lập; thử khô CPU ĐẠT |
| v0.1 | 2026-10-13 | Bản nháp đêm (Andy #339): bước 0 licence đọc nguồn chính (RF-DETR Seg / Detection N–L Apache 2.0; Mask2Former "License: other" → chưa dùng) + kế hoạch bước 1. **Chờ Andy duyệt cổng 2 + 3** |
