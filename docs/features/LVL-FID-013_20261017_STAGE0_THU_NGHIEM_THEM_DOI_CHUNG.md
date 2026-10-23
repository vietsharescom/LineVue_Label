# LVL-FID-013 — Stage 0 LineVue: benchmark đối chứng + mốc tham chiếu (encoder AD, normal-reference, zero-shot AnomalyCLIP / WinCLIP, so 2 ảnh, mask trước, VLM lớn) — không thay pipeline chính
ID: LVL-FID-013 | Version: v0.8 | Status: APPROVED | Date: 2026-10-17
Truy vết: SRS-P1-002 (đánh giá VLM mở tại chỗ, so model) · SRS-P1-001 (GPT trên LineVue — E4) · SRS-CS-005 / 007 · **QĐ 38** (a) đối chứng nghiên cứu, (d) mốc trần sau việc 1 · QĐ 27 (thử song song nhiều họ model) · QĐ 36 (quyền dữ liệu LineVue) · QĐ 17 · [LVL-FID-012](LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) **v1.1 APPROVED** · **QĐ 39** (AUROC trong lượt) (pipeline chính — dùng chung dữ liệu §3.1, đầu ra §3.3, hợp đồng toạ độ §3.3a, chỉ số §3.4, gom vùng §3.6) · [LVL-CONS-025](../records/consultations/LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md) · [LVL-CONS-026](../records/consultations/LVL-CONS-026_20261017_FID012_REVIEW_PILOT.md) · [LVL-CONS-027](../records/consultations/LVL-CONS-027_20261017_FID012V03_REVIEW.md) §2d · [LVL-CONS-028](../records/consultations/LVL-CONS-028_20261017_FID013_VA_PHUONG_AN_ZEROSHOT_KHAC.md) · [LVL-CONS-029](../records/consultations/LVL-CONS-029_20261017_FID013V05_REVIEW.md) §2b–§2d · **QĐ 40** (ngoại lệ licence nghiên cứu nội bộ) · [LVL-RPT-016](../records/reports/LVL-RPT-016_20261017_TONG_HOP_TU_VAN_STAGE0/README.md) · Andy #737 / #741 / #743 / #746 / #748 / #751 / #752 / #760 / #761 / #763 / #764 / #765
Owner: Andy Phan | Author: Claude | Làm ở: `.venv-ad` (anomalib 2.7.0, đã cài — V0 #571), `.venv-ehpc` (Enhanced-PatchCore, vòng 2), `.venv-aclip` (AnomalyCLIP), `src/lvl/stage0.py` (dùng chung), EXP mới

## 0. Vai trò + nhận xét đánh giá tư vấn (CONS-028, Andy #752)
**Vai trò (3 / 3 nguồn đồng thuận, QĐ 38 a):** FID-013 là **benchmark nghiên cứu + mốc tham chiếu** cho bước tìm / định vị của FID-012. **Không có quyền đổi pipeline chính** (model, ngưỡng, prompt SAM 3, model đặt tên, trạng thái dữ liệu); mọi đề xuất đổi kiến trúc sản phẩm → **FID mới** sau khi có số, rà licence, do Andy quyết.

**Điều kiện chạy GPU (v0.7 "protocol locked" — CONS-029 §2b–§2d):** chạy **từng nhánh** vòng 1 chỉ khi nhánh đó đã khoá đủ: tập chấm + mốc Qwen-kNN thô (§3, tệp `auroc_within.json`, kiểm sha256) · định nghĩa AUROC trong lượt + ngưỡng (§3.1) · tiền xử lý (§3a, giá trị thật ghi README EXP) · tách detector zero-shot khỏi ngưỡng hiệu chỉnh (§2) · **hồ sơ** checkpoint (model ID, revision, sha256, nguồn tải) + licence 4 lớp **đã ghi** (§7) · test khứ hồi toạ độ + bộ chuyển map xanh (§6). **Licence:** chưa rà xong ≠ khoá — vòng 1 chạy theo **ngoại lệ nghiên cứu nội bộ QĐ 40** (Andy #765): chỉ nội bộ, **không** suy ra quyền thương mại / bàn giao, không đưa kết quả cho khách khi chưa rà. Nhánh thiếu hồ sơ → không chạy. Checklist 7 mục pre-GPU (GPT §2d) → README EXP-031.

**Nhận xét đánh giá các nguồn (chi tiết: CONS-028):**
| Nguồn | Đóng góp đúng | Lỗi / nói quá |
|---|---|---|
| Pilot | thiếu **zero-shot thật** (AnomalyCLIP / WinCLIP) — "thiếu sót lớn nhất"; câu hỏi nghiên cứu encoder vs thuật toán; phụ lục kiến trúc thay thế | xếp AnomalyCLIP số 1 mà không xét bằng chứng cùng miền; ngưỡng "< 0,60" tự đặt; "991 good" (bộ nhớ thực 586) |
| Grok | thứ tự normal-reference (AnomalyDINO, EfficientAD) trước zero-shot; AnomalyDINO 96,6 % 1-shot MVTec (V1 đúng) | FID-012 "v0.5 blocked" (thực v1.0); "Qwen-kNN từ EXP-028" (chưa chạy); "định vị Qwen phụ thuộc SAM" (sai — từ bản đồ kNN); "WinCLIP đặt tên được" (sai); đảo vai trò so QĐ 38; 4 khẳng định không nguồn (60 ms, DINOv2 Apache, SAM-AD / SAM-LLaVA, AdaptCLIP) |
| GPT | thuật ngữ **zero-shot vs normal-reference**; **detector-only vs end-to-end**; sàng lọc gọn ≤ 2–3 nhánh; Grounding DINO chỉ để tách cáp; PaDiM tuỳ chọn | không đưa bằng chứng cùng miền vào xếp hạng |
| (không ai nêu) | — | AnomalyCLIP / WinCLIP **cũng bị token lớn** → phải chạy trên ô cáp; **weights AnomalyCLIP train trên MVTec AD** (licence phi thương mại — V2) |

**Bằng chứng đã kiểm (V1, Claude đọc nguồn gốc 2026-10-17):**
- **CableInspect-AD** (NeurIPS 2024, = dataset hydro_sim): Enhanced-PatchCore F1 > mọi VLM trừ CogVLM-17B; trên dataset crop / bỏ nền: **Enhanced-PatchCore AUPRO 0,53 ± 0,08 vs WinCLIP 0,27 ± 0,06** → trên **đúng miền cáp**, normal-reference hơn zero-shot rõ — **lưu ý (GPT G6, CONS-028 §2d):** so sánh này **không ngang hàng**: Enhanced-PatchCore dùng **~100 ảnh normal** (config `num_train: 100`, V1), WinCLIP **0 ảnh** (zero-shot) → nó đo *giá trị của ảnh good*, không phải "thuật toán nào tốt hơn".
- **AnomalyCLIP** (ICLR 2024, Zhou · Pang · Tian · He · Chen): *"Object-agnostic Prompt Learning for Zero-shot Anomaly Detection"*, zero-shot trên **17 dataset** công nghiệp + y tế; code **MIT** (`github.com/zqhang/AnomalyCLIP`); README: *"We test all datasets by training once on MVTec AD. For MVTec AD, AnomalyCLIP is trained on VisA"*; thí nghiệm trên RTX 3090 24 GB. **Chưa có số trên cáp.**
- **WinCLIP** (CVPR 2023): zero-shot 91,8 % (MVTec) / 78,1 % (VisA); có trong anomalib (repo CableInspect-AD dùng anomalib để chạy WinCLIP).
- **PatchCore** (CVPR 2022): image AUROC "up to 99.6 %" MVTec · **AnomalyDINO** (WACV 2025): 1-shot MVTec 93,1 → 96,6 %.
- **Enhanced-PatchCore** (repo `mila-iqia/cableinspect-ad-code`, Apache-2.0): wide_resnet50_2, layer2 + 3, coreset 0,1, k 9, **ảnh 224**, ngưỡng adaptive, anomalib bản sửa không phiên bản.

**Kết luận đánh giá (Claude):** 3 nguồn thống nhất cấu trúc **"detector chuyên anomaly → SAM 3 vẽ → Qwen đặt tên ở cuối"**; khác nhau ở nhánh thử trước. FID này chọn **vòng 1 trả lời RQ1–RQ3 bằng 3 nhánh mới + mốc Qwen-kNN đã có** (§4), bằng chứng cùng miền nghiêng về normal-reference nhưng **vẫn thử zero-shot (AnomalyCLIP)** vì đó là kịch bản khách mới không có ảnh good (#512).

## 1. Mục tiêu + câu hỏi nghiên cứu
| Mã | Câu hỏi | So sánh trả lời | Không làm |
|---|---|---|---|
| **RQ1** | "Mắt" Qwen kém vì **encoder**? | **E1-B DINOv2-small patch-feature kNN vs E1-A Qwen3-VL 2B patch-feature kNN** trong cấu hình detector-only đã khoá — kết quả **gợi ý** ảnh hưởng của encoder / biểu diễn, **chưa cô lập** encoder khỏi khác biệt cỡ vào, lưới patch / token và cách lấy mẫu bộ nhớ (CONS-029 §2d P0-6); tách sạch = ablation riêng, không ở vòng 1 | — |
| **RQ2** | Kém vì **thuật toán** (kNN thô vs AD công nghiệp)? | **E1-C1 PatchCore vs E1-B DINOv2-kNN** — **so gián tiếp**: khác **cả** backbone (WRN50 vs DINOv2) **lẫn** thuật toán → chỉ gợi ý; tách sạch = vòng 2 tuỳ chọn **PatchCore trên backbone DINOv2-small** | — |
| **RQ3** | **Ảnh good của khách đáng bao nhiêu?** (zero-shot vs normal-reference) | **E1-ZS1 AnomalyCLIP (hoặc WinCLIP dự phòng) vs E1-C1 PatchCore** | — |
| RQ4 | So 2 ảnh có thêm thông tin ngoài kNN? | E2 | — |
| RQ5 | Mask trước có khả thi? | E3 (Hydro) | — |
| RQ6 | **Mốc tham chiếu VLM lớn** (một model / API / prompt — không phải "trần" của mọi hệ thống) | E4 (khi Andy duyệt) | — |
Không đặt ngưỡng tuyệt đối ("< 0,60" … bị bác — CONS-028 §4); kết luận bằng **chênh tương đối + KTC ghép cặp theo nhóm**.

## 2. Thuật ngữ, phạm vi, vòng
- **Zero-shot detector** = không dùng ảnh LineVue nào để **xây / huấn luyện** detector (được phép model train sẵn trên dataset phụ trợ — "zero-shot với LineVue", không phải "chưa từng train"). **Ngưỡng hiệu chỉnh trên LineVue** là việc **tách riêng**: AUROC (không cần ngưỡng) của nhánh zero-shot = zero-shot thuần; FP vị trí / gom vùng / pointing của nhánh zero-shot dùng ngưỡng từ ảnh good LineVue → ghi nhãn **"zero-shot detector trên ROI cáp LineVue [+ ngưỡng hiệu chỉnh LineVue]"** trong **mọi bảng** (CONS-029 #4, Grok #6, §2d P0-2) — ROI = mask cáp cache tạo từ ảnh LineVue (EXP-030 P0s), nên hệ thống **không** hoàn toàn không dùng thông tin LineVue. **Normal-reference** = dùng ảnh good `train_fit` của khách (bộ nhớ / train), **không** dùng nhãn lỗi. Báo cáo luôn ghi loại.
- **Detector-only** = mọi nhánh dùng **cùng mask cáp cache** (EXP-030 P0s, `data/clean/LineVue_v1_cable/mask/`) và **cùng ô cáp** → so năng lực tìm trong vùng cáp. **End-to-end** (sau) = nhánh tự tìm cáp; chỉ khi detector-only có tín hiệu.
- **Vòng 1 (sàng lọc) = 3 nhánh mới + 1 mốc đã có** (GPT G11 "tối giản", vẫn trả lời RQ1–RQ3): mốc **E1-A** (điểm thô EXP-030, không chạy lại) + nhánh mới **E1-B DINOv2-small patch-feature kNN**, **E1-C1 PatchCore anomalib chuẩn**, **E1-ZS1 AnomalyCLIP**.
- **Luật dự phòng zero-shot (CONS-029 #9, Grok #5):** AnomalyCLIP **không chạy được trên RTX 2060 6 GB** (fp16, batch 1), hoặc map hỏng / không hợp lệ vì lỗi cài đặt → **E1-ZS2 WinCLIP** (anomalib, `k_shot = 0`) lên vòng 1 **thay** (cùng vai zero-shot) — **chỉ khi** WinCLIP đã có đủ hồ sơ checkpoint + licence như §0 / §7 (CONS-029 §2d P0-1); chưa đủ → **dừng nhánh zero-shot**, ghi lý do, không tự chuyển. Cả hai chạy được → **chỉ** chạy WinCLIP khi có lý do ghi rõ sau khi xem số AnomalyCLIP, không chạy để bảng dài thêm.
- **Vòng 2 (khi vòng 1 chưa trả lời đủ, hoặc có nhánh đáng đào sâu):** E1-C2 Enhanced-PatchCore (4 cổng §4.3), E1-D EfficientAD (+ PaDiM tuỳ chọn), PatchCore trên backbone DINOv2 (tách RQ2), end-to-end, rồi theo thứ tự **E2 → E4 (khi Andy duyệt chi phí) → E3** (CONS-029 #12).
- **Không làm:** đưa nhánh nào vào sản phẩm; chọn cấu hình FID-012 dựa trên FID-013; mở `hold` / đề thi (trừ khi Andy quyết riêng); corpus chữ / LLM ghép / mask có tên (hoãn — CONS-025); Grounding DINO làm detector lỗi (chỉ thử tách cáp nếu P0s hỏng có hệ thống).

## 3. Dữ liệu, input, output, chỉ số chung (mọi nhánh E1)
| Mục | Quy định |
|---|---|
| **Dataset** | LineVue bộ sạch `data/clean/LineVue_v1/` + phép chia v4 (LVL-DS-002); bộ cáp `data/clean/LineVue_v1_cable/` (mask nới, cache) |
| Học / bộ nhớ (normal-reference) | **good `train_fit` trừ 10 % để riêng** — dùng **đúng danh sách để riêng của EXP-030** (`results/heldout_good.txt`, 58 ảnh, sha256 danh sách `a1136fc7c2f545fbd008d79c55ea1203df217ba9d8fd419451bab79fc74a4493` — EXP-030 `metrics.json`) cho ngưỡng vùng; zero-shot: **không dùng** ảnh LineVue nào để xây detector |
| **Dùng tập để riêng (CONS-029 #16)** | 58 ảnh good để riêng **chỉ để đặt ngưỡng vùng**, **một lần** mỗi nhánh (phân vị 99 điểm ô / vùng theo FID-012 §3.6); **không** dùng để chọn prompt, model, backbone, cỡ ô hay cấu hình. Đặt lại ngưỡng sau khi xem số `train_dev` → ghi là cấu hình mới. Điểm trên 58 ảnh **không** dùng để giữ / bỏ nhánh; nhánh có nhiều cấu hình → mỗi cấu hình hiệu chỉnh **một lần**, ghi số cấu hình (§2d P1-f) |
| Chấm cấp ảnh | **`train_dev` 296 ảnh** (157 lỗi / 20 nhóm · 139 good), nhãn khách; 14 lượt, **5 lượt có đủ 2 nhãn** |
| **Mốc E1-A (CONS-029 #14)** | điểm thô `experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/results/drafts_A_train_dev.jsonl` (296 ảnh: 157 lỗi / 139 good, 14 lượt; sha256 `141cfa1cb92b4d5df55c12eb30b5d299850f286531202c8c9f17f3273e6cafff`) → **`results/auroc_within.json`** (sinh bởi `within_run.py`, V0 #761): Qwen-kNN **AUROC trong lượt = 0,612** (KTC 0,514–0,736). Δ của mọi nhánh tính **ghép cặp trên đúng 296 ảnh này**; EXP mới kiểm sha256 trước khi chấm, lệch → dừng |
| Chấm vị trí | **tập chẩn đoán P0b** (Andy khoanh, đóng băng) — khi có |
| Không dùng | `hold`, đề thi `inspection_14` |
| **Input chung (detector-only)** | ảnh gốc → mask cáp cache → **crop dải cáp có lề (mask nới 12 px), ngoài mask tô xám, xoay 90°** (`np.rot90`) → **cắt ô vuông** cạnh = bề rộng dải, chồng 25 % (`stage0.tile_boxes`) → mỗi ô đưa vào model theo **bảng tiền xử lý §3a** (ô đã vuông → resize vuông, không letterbox, không méo tỉ lệ); phép biến đổi lưu bằng `stage0.Frame`. **Công bằng = cùng ảnh + cùng vùng thông tin (cùng ô cáp)**, không ép mọi model cùng cỡ token (bỏ quy tắc "≤ ~16 px" của v0.4–v0.5 — CONS-029 #6) |
| **Output chung** | mỗi ảnh: `status`, `image_score`, `anomaly_map` (điểm patch chiếu về pixel gốc, gộp ô bằng max — FID-012 §3.4), `proposal_point` ≤ 3 + `region_obb` (gom vùng FID-012 §3.6, **ngưỡng riêng mỗi nhánh** từ 58 good để riêng — với zero-shot: cùng cách, ghi nhãn "ngưỡng hiệu chỉnh LineVue" §2), log tài nguyên |
| **Chỉ số (báo riêng, không gộp)** | **AUROC trong lượt (chính — QĐ 39, định nghĩa §3.1)** · **Δ AUROC trong lượt vs mốc Qwen-kNN** (ghép cặp, cùng mẫu bootstrap) · AUROC gộp + AUPR (tham khảo; ghi kèm 2 mốc **khác đại lượng** — EXP-030, **không** dùng ký hiệu "A = …" — CONS-029 #2, §2d P0-4): (i) **AUROC gộp của điểm Qwen-kNN** = 0,604; (ii) **AUROC gộp của điểm "tỉ lệ lỗi của lượt trong `train_fit`"** (`stage0.run_rate_scores`, không nhìn ảnh) = 0,843) · **pointing hit** (§3.1) · **FP vị trí trên good** (§3.1) · VRAM đỉnh / RAM / giây mỗi ảnh / thời gian xây bộ nhớ hoặc train · ca hỏng (không thấy cáp, vùng ngoài cáp, nền / lượt chi phối, map rỗng, lỗi chiếu toạ độ) |
| Artefact mỗi nhánh | config, seed, commit code, phiên bản thư viện, **model ID + nguồn tải + revision**, checkpoint + sha256, sha256 bộ nhớ (nếu có), map / điểm thô, log |

### 3.1 Định nghĩa chỉ số (chép nguyên, không diễn giải lại — CONS-029 #1, #15)
| Chỉ số | Định nghĩa (nguồn) |
|---|---|
| **AUROC trong lượt** (QĐ 39, `stage0.auroc_within_runs`) | AUROC tính **riêng từng lượt** có đủ 2 nhãn → **trung bình có trọng số = số nhóm của lượt**; lượt chỉ 1 nhãn = "undefined", **loại khỏi trung bình**; KTC 95 % **bootstrap lấy lại nhóm (có hoàn lại) trong từng lượt** (n 1000, seed 0); replicate nào có lượt chỉ còn 1 nhãn → **bỏ lượt đó khỏi replicate** (mẫu số trọng số đổi theo replicate — đúng code); Δ = nhánh − mốc trên **cùng mẫu bootstrap**. Trọng số "số nhóm" là **estimand chọn trước** (QĐ 39), không phải cách duy nhất → báo kèm **trung bình không trọng số (macro)** làm số phụ (§2d P0-4). **Luôn báo:** số lượt hợp lệ / tổng (dev: 5 / 14), **bảng AUROC từng lượt**, cảnh báo lượt nhỏ (`inspection_40` n 6, Qwen-kNN = 1,0). Số nhóm hữu hiệu ít → KTC rộng; KTC hẹp **không** đồng nghĩa chắc chắn |
| **Pointing hit (chính)** (FID-012 §3.4) | điểm kiểm = `proposal_point` **top-1**; hit = nằm trong **hợp** mọi vùng Andy khoanh trên ảnh (polygon / box, lỗ bỏ qua) — ảnh nhiều lỗi dùng hợp các vùng; ảnh không có vùng vượt ngưỡng → miss; thứ tự: **hit từng ảnh → trung bình trong nhóm → trung bình các nhóm**. Báo thêm (phụ): gộp nhóm bằng **max** (Pilot), top-3, hit theo ảnh, theo loại khoanh, diện tích vùng khoanh / diện tích cáp; báo số ảnh / nhóm có khoanh hợp lệ |
| **Ngưỡng vùng** (FID-012 §3.6 bước 3, `stage0.region_threshold` — §2d P0-3) | đơn vị = **token / patch của bản đồ đã làm mượt (σ 1) nằm trong mask cáp xói mòn**; gộp **mọi** giá trị của 58 ảnh good để riêng (không lấy 1 điểm / ảnh); `np.percentile(v, 99)` (nội suy tuyến tính mặc định numpy); **một ngưỡng / nhánh / cấu hình**, tính một lần, lưu artefact + sha256. Lưới khác nhau giữa model → số giá trị khác nhau → ngưỡng là của riêng nhánh, không so số ngưỡng giữa nhánh. Chỉ dùng cho vùng / FP / pointing |
| `not_visible` / `uncertain` (FID-012 §3.4) | `not_visible` **loại khỏi mẫu số** pointing, báo riêng tỉ lệ · `uncertain` vẫn tính, báo riêng hit có / không `uncertain` |
| **FP vị trí trên good** (FID-012 §3.4) | tỉ lệ ảnh good (nhãn khách) có ≥ 1 vùng (§3.6 FID-012) — đơn vị **ảnh**, kèm theo **nhóm**; ảnh `status ≠ scored` giữ trong mẫu số, báo riêng; ghi "theo nhãn good của khách" |

### 3a. Tiền xử lý từng model (CONS-029 #6 — giá trị "chưa kiểm" khoá ở README EXP sau khi đọc code, V0)
| Nhánh | Ô gốc | Resize / nội suy | Chuẩn hoá | Cỡ vào model | Lưới đặc trưng | Chiếu điểm về gốc |
|---|---|---|---|---|---|---|
| E1-A Qwen-kNN | ô cáp (EXP-030) | như EXP-030 / FID-012 (không đổi) | processor Qwen3-VL | như EXP-030 | token sau gộp 2 × 2 | `stage0.Frame` (đã test) |
| E1-B DINOv2-small | ô cáp vuông | resize vuông **448**, bicubic | ImageNet mean / std | 448 × 448 | 32 × 32 patch (patch 14) | upsample bilinear lưới → ô → `Frame` |
| E1-C1 PatchCore | ô cáp vuông | mặc định anomalib 2.7.0 `Patchcore.configure_pre_processor`: `Resize(256, 256, antialias)`, **không center crop** (V0 đọc code `.venv-ad` #763) — giữ không crop để không mất mép ô | ImageNet mean / std (V0) | 256 × 256 | feature map layer2 + 3 | `anomaly_map` anomalib → cỡ ô → `Frame` |
| E1-ZS1 AnomalyCLIP | ô cáp vuông | resize **518** (`test.sh` repo `--image_size 518`, V1 #762); nội suy + backbone CLIP → đọc code, ghi README | CLIP mean / std | 518 × 518 | lưới patch ViT (`--features_list 24` …) | map của repo → cỡ ô → `Frame` |
| E1-ZS2 WinCLIP (dự phòng) | ô cáp vuông | resize **240** (backbone `ViT-B-16-plus-240`, V0 đọc code `.venv-ad` — CONS-029) | CLIP | 240 × 240 | cửa sổ đa tỉ lệ | map anomalib → cỡ ô → `Frame` |
Mỗi bộ chuyển có test khứ hồi toạ độ (§6) trước khi chạy GPU.

## 4. Chi tiết từng nhánh
### 4.1 E1 — bảng nhánh
| Mã | Phương pháp | Loại | Học từ | Model / cài đặt (mặc định — khoá ở README EXP) | Input riêng | Output riêng |
|---|---|---|---|---|---|---|
| **E1-A** (mốc) | **Qwen3-VL 2B patch-feature kNN (detector-only)** — bộ tìm của pipeline chính, **không** đại diện toàn pipeline (không kết luận gì về SAM 3 / đặt tên từ E1-A — CONS-029 #17) | normal-reference | good `train_fit` (bộ nhớ 10 % token / ảnh) | như FID-012 / EXP-030 biến thể A | — | điểm thô EXP-030 (§3 "Mốc E1-A") — **không chạy lại**; biến thể P1 (EXP-028) khi có → mốc bổ sung, ghi rõ |
| **E1-B** | **DINOv2-small patch-feature kNN (baseline LVL)** — tự xây, **không** phải AnomalyDINO (CONS-029 #5) | normal-reference | như E1-A | `facebook/dinov2-small` (HF, ghi revision), patch 14, ô **448 px** (32 × 32 patch); bộ nhớ = 10 % patch / ảnh; 1 − cos tới patch gần nhất | ô cáp | bản đồ patch 32 × 32 / ô |
| **E1-C1** | **PatchCore anomalib 2.7.0 chuẩn** (CONS-029 #8) | normal-reference | good `train_fit` | wide_resnet50_2, layer2 + 3, coreset 0,1, k 9 (= mặc định PatchCore); tiền xử lý **mặc định anomalib** (§3a) — **không** chỉnh "giống Enhanced-PatchCore" | ô cáp | `anomaly_map` anomalib / ô |
| **E1-ZS1** | **AnomalyCLIP** (ICLR 2024, code MIT) | **zero-shot với LineVue** (weights train sẵn trên dataset phụ trợ) | **không dùng ảnh LineVue** để xây detector | checkpoint chính thức (ghi tên tệp, sha256, dataset train của **đúng** checkpoint — §7); backbone / cỡ ảnh theo repo; `.venv-aclip` riêng | ô cáp | anomaly map + điểm ảnh của AnomalyCLIP |
| E1-ZS2 | **WinCLIP** (anomalib 2.7.0, `k_shot = 0`) — **dự phòng vòng 1** (§2) | **zero-shot với LineVue** | không dùng ảnh LineVue (WinCLIP+ few-shot **không** chạy) | prompt normal / abnormal mặc định của phương pháp, **không** thêm tên lỗi; vào 240 × 240 | ô cáp | anomaly map / ô |
| E1-C2 | **Enhanced-PatchCore** (vòng 2) | normal-reference | good `train_fit` (k-shot theo bài) | repo chính thức `src/enhanced-patchcore/`, `.venv-ehpc` | ô cáp (bài dùng **224 px** → không thu cả khung) | như C1 |
| E1-D | **EfficientAD** (vòng 2; PaDiM tuỳ chọn) | normal-reference có train | good `train_fit` (10 % để riêng = hiệu chỉnh) | anomalib; epoch / cỡ → README | ô cáp | anomaly map |
### 4.2 Đọc kết quả E1 → RQ
| Quan sát (Δ ghép cặp, KTC không chứa 0) | Cách viết kết luận (V3 — **gợi ý, không nhân quả** — CONS-029 #13) |
|---|---|
| E1-B > E1-A | "Trong thiết lập, dữ liệu và tiền xử lý đã khoá, DINOv2-kNN cao hơn Qwen-kNN — **gợi ý** encoder có ảnh hưởng (RQ1); chưa cô lập mọi khác biệt (cỡ vào, lưới patch)" |
| E1-C1 > E1-B | "PatchCore cải thiện trên cùng tập và ô cáp — **gợi ý** về thuật toán (RQ2), nhưng khác cả backbone → gián tiếp; cần xét cùng FP, vị trí, ổn định, chi phí" |
| KTC Δ(E1-ZS − E1-C1) chứa 0 | "**chưa phát hiện khác biệt rõ** giữa AnomalyCLIP / WinCLIP và PatchCore **trong mẫu hiện tại**" — KTC chứa 0 **không** chứng minh tương đương (không đặt biên tương đương — §2d P1-a); **không** suy ra khách không cần ảnh good (RQ3) |
| E1-ZS < E1-C1 | ảnh good khách **có giá trị trên tập này** (cùng chiều CableInspect-AD — số đó chỉ là bằng chứng trước, không dùng xếp hạng) |
| mọi nhánh không khác E1-A, đều thấp | "kết quả **chưa phân biệt được** giới hạn do model với giới hạn do dữ liệu / nhãn / tiền xử lý (ROI, độ phân giải, chỉ số)" (§2d P1-b) — cần vòng 2 để tách |
AUROC cấp ảnh tốt **không đủ** để nói Stage 0 tìm đúng vị trí: luôn báo pointing + FP vị trí; chưa có P0b → ghi "vị trí chưa đánh giá", không thay bằng nhận xét chủ quan.
**Kết cục (chọn một, báo Andy):** (1) dừng đối chứng · (2) nghiên cứu tiếp, chưa tích hợp · (3) đề xuất **FID mới** đổi một phần pipeline (ví dụ thay encoder, giữ SAM 3 + Qwen đặt tên). **Không** đổi chỉ vì AUROC dev — xem cùng vị trí, FP, ổn định theo nhóm, chi phí, licence.

### 4.3 E1-C2 Enhanced-PatchCore — 3 điều kiện (giữ từ v0.2 / v0.3)
**Đọc code (V1):** README *"code that is modified from the anomalib repository"* (không phiên bản); `experiments/configs/hq_patchcore_kfold_kshot.yaml`: `backbone: wide_resnet50_2`, `layers: [layer2, layer3]`, `coreset_sampling_ratio: 0.1`, `num_neighbors: 9`, `image_size: 224`, `normalization: imagenet`, `normalization_method: min_max`, ngưỡng `method: adaptive`, K-fold theo cáp `C01…C03`, `num_train: 100`, `buffer: 5`, `num_k_shot: 10`; *"the threshold is also set using the train set"*.
**4 cổng:** (1) định danh đủ (commit, backbone, điểm khác PatchCore gốc) · (2) licence weights backbone + dependency (nội bộ được; thương mại chưa rà) · (3) **tái lập** gần số đã công bố trên phép chia gốc của bài (nếu repo có) · (4) **tương thích phần cứng** (GPT G5): đo VRAM / RAM / thời gian xây bộ nhớ + suy luận thật trên RTX 2060 6 GB, vượt giới hạn → dừng nhánh. Không đạt → chỉ E1-C1, không gán tên "Enhanced-PatchCore" cho biến thể tự làm. Cổng (3) không đạt nhưng (1)(2)(4) đạt → được chạy **exploratory**, ghi rõ "không tái lập được benchmark gốc", **không** so số trực tiếp với bài (§2d P1-g).

### 4.4 E2 — so 2 ảnh (vòng 2, sanity check, chạy một lần)
| Mục | Quy định |
|---|---|
| Dataset | `train_dev` (+ ảnh good `train_fit` làm tham chiếu) |
| Input | ~100 cặp **có nhãn rõ**: lỗi–good và good–good, **cùng lượt**, cách ≥ 30 khung, ô cùng vị trí dọc cáp (sau xoay); Qwen3-VL 2B, prompt khoá **PR-F3** *"Image 1 shows a normal cable. Does image 2 show any damage, dirt, deposit or abnormal mark that is not in image 1? Answer yes or no."* — **cả hai thứ tự** |
| Output | câu trả lời thô + yes / no / không hợp lệ |
| **Tiêu chí ghép cặp (CONS-029 #19)** | khoá trước khi chạy: cùng lượt · vị trí dọc cáp (ô cùng chỉ số sau xoay) · hướng / độ xoay cáp tương đương · tỉ lệ (bề rộng dải chênh ≤ 10 %) · phơi sáng (độ sáng trung bình ô chênh ≤ 10 %) — hai biên 10 % do Claude đề xuất, **Andy duyệt #765**; không đủ cặp đạt → ghi số cặp thực có, **không** nới tiêu chí |
| **Chuẩn hoá đáp án (sửa lỗi logic v0.4–v0.6 — CONS-029 §2d P0-5, CA-023)** | prompt khẳng định "image 1 normal" → đáp án **đúng = yes ⇔ ảnh 2 là ảnh lỗi**. Thứ tự **good → lỗi** (ảnh 1 good): đúng = yes. **good–good** (ảnh 1 = tham chiếu chỉ định, ảnh 2 = ảnh còn lại): đúng = no; chạy cả 2 cách chỉ định tham chiếu. Thứ tự **lỗi → good** (ảnh 1 lỗi) = **phép thử "tiền đề sai"** báo riêng (đúng = no), **không** gộp vào chỉ số chính. **Nhất quán** = trả lời **đúng** ở cả hai thứ tự của cùng cặp, **không** phải "hai câu trả lời giống nhau" |
| Chỉ số | ma trận loại cặp × thứ tự (đáp án đã chuẩn hoá); tỉ lệ nhất quán; tỉ lệ yes trên good–good (= FP); tỉ lệ phát hiện ở thứ tự good → lỗi; kết quả "tiền đề sai" riêng — **mọi tỉ lệ kèm mẫu số (số cặp) + KTC** |
| Quy tắc | giữ nếu nhất quán ≥ 80 % **và** tách được hai loại cặp; không → bỏ hẳn, **không sửa prompt**; 80 % là **ngưỡng sàng lọc nội bộ**, không phải chuẩn chất lượng (GPT G8); nhãn cặp ghi nguồn + mức chắc chắn |

### 4.5 E3 — mask trước (Hydro, vòng 2)
| Mục | Quy định |
|---|---|
| Dataset | hydro_sim DEV20 (chọn mật độ lưới) → gold 289 khung (báo một lần); chấm mask **chỉ trên lỗi có mask chuyên gia** (105 / 494) |
| Input | khung Hydro + **lưới point** đều (mật độ → README) → SAM 3 (`sam3_run`) |
| Output | các mảnh mask (bỏ trùng IoU > 0,8) |
| Chỉ số | **độ phủ đề xuất** = tỉ lệ lỗi gold có ≥ 1 mảnh IoU **mask–mask** ≥ 0,3 (và ≥ 0,5); số mảnh / khung; tỉ lệ mảnh không giao lỗi |
| **Mẫu số + giới hạn (CONS-029 #18)** | mẫu số = **số lỗi (instance)** có mask chuyên gia, không phải số khung; báo 105 lỗi thuộc bao nhiêu khung / nhóm / lớp + quy tắc chọn mask gold của bộ dữ liệu; lỗi không có mask gold **loại khỏi** chỉ số (không tính miss); 105 / 494 **không** đại diện toàn bộ lỗi. Bỏ trùng: sắp mảnh theo điểm SAM 3 giảm dần, bỏ mảnh có IoU mask–mask > 0,8 với mảnh đã giữ (thứ tự này Claude đề xuất, **Andy duyệt #765**; khoá trước khi mở gold). Mật độ lưới + hậu xử lý khoá trên DEV20 trước khi chạm gold |
| Quy tắc dừng | độ phủ thấp hoặc mảnh bám cấu trúc cáp bình thường → "mask trước chưa khả thi", dừng; không tăng mật độ trên gold |

### 4.6 E4 — mốc tham chiếu VLM lớn (khi Andy duyệt; một model / API / prompt — không phải "trần")
| Mục | Quy định |
|---|---|
| Dataset | **chỉ P0b** đã đóng băng (không P0c / `hold`) |
| Input | ảnh gốc (hoặc ô cáp — chốt trước) + 1–2 prompt khoá (point + có / không) |
| Output | câu trả lời thô, toạ độ (nếu có), chi phí; **parser khoá trước** (định dạng toạ độ, hệ toạ độ model → ảnh gốc qua `stage0.Frame`, câu trả lời không đọc được = "không hợp lệ", không sửa tay) |
| Chỉ số | P / R / F1 (hoặc AUROC nếu có điểm) + pointing hit; chi phí / ảnh — **kết quả trên P0b là đánh giá chẩn đoán theo khoanh của Andy, không phải gold / benchmark độc lập**; không dùng xác nhận chất lượng sản phẩm hay làm ground truth (§2d P0-7) |
| Điều kiện | Andy duyệt **model / API / phiên bản, ngân sách** và xác nhận **quyền truyền ảnh LineVue** cho đúng nhà cung cấp đó (QĐ 36); không dùng đầu ra làm gold |

## 5. Quy tắc phân tích chung
Báo **mọi** cấu hình đã chạy · không chọn bằng một chỉ số · **không dùng AUROC gộp để chọn** (QĐ 39) · khi một nhánh E1 sang bước SAM 3: **so SAM 3 bằng cùng prompt point / box trên các detector khác nhau** (GPT G13) — **cùng quy tắc FID-012 §3.7 P2b**: hạt = `proposal_point` (≤ 3 / ảnh, theo thứ tự điểm vùng), cùng biến thể G0–G3 / K đã khoá ở EXP-025, cùng số prompt mọi nhánh (§2d P1-c) → tách lỗi do detector khỏi lỗi do SAM · tách dev / exploratory khỏi holdout · bootstrap theo **nhóm** (`physical_unit_id`) · ghi chỉ số "không xác định" thay vì gán · không kết luận nhân quả khi nhánh khác nhau về crop / độ phân giải / ngưỡng (vòng 1 giữ **cùng ảnh + cùng ô cáp**, tiền xử lý riêng theo §3a, ghi rõ khác biệt) · số CableInspect-AD / MVTec / VisA là **bằng chứng trước**, không dùng xếp hạng vòng 1.

## 6. Test (không GPU)
Kiểm sha256 mốc E1-A + danh sách 58 good để riêng · `auroc_within_runs` trên dữ liệu giả có lượt 1 nhãn · bộ chuyển `anomaly_map` của từng model (anomalib / AnomalyCLIP / DINOv2) → định dạng FID-012: kích thước, chiều, chiếu về gốc khứ hồi qua `stage0.Frame` · gộp ô max · ghép cặp E2 (cùng lượt, cách ≥ 30 khung, nhãn cặp) · bỏ trùng mảnh E3 · khoá prompt / model E4.

## 7. Rủi ro + licence
Tách 4 lớp quyền (CONS-029 #11): **code · weights / checkpoint · dữ liệu train của weights · dependency**. Vòng 1 chạy theo **QĐ 40 — ngoại lệ nghiên cứu nội bộ** (Andy #765): ô "chưa kiểm" được phép chạy nội bộ, **không** gọi là "đã khoá licence", không suy quyền thương mại / bàn giao, không đưa kết quả cho khách khi chưa rà.
| Nhánh | Code | Weights / checkpoint | Dữ liệu train weights | Dependency | Thương mại / bàn giao |
|---|---|---|---|---|---|
| E1-C1 PatchCore, WinCLIP, EfficientAD, PaDiM | anomalib 2.7.0 Apache-2.0 (V2; nội bộ #571) | wide_resnet50_2 torchvision / CLIP `ViT-B-16-plus-240` — chưa kiểm | ImageNet / dữ liệu CLIP — chưa kiểm | torch, open_clip — chưa kiểm | chưa rà |
| E1-B DINOv2-small | tự viết (LVL) | **Apache-2.0** — README repo Meta: *"DINOv2 code and model weights are released under the Apache License 2.0"*; FAIR Noncommercial chỉ áp cho Cell-DINO / XRay-DINO (V1 #762); HF `facebook/dinov2-small` cũng `apache-2.0` (V1); lưu model card + revision | LVD-142M — chưa kiểm | transformers — chưa kiểm | weights được; dữ liệu train chưa rà |
| E1-ZS1 AnomalyCLIP | MIT (LICENSE, © 2024 Qihang Zhou — V1 #762) | checkpoint **trong repo**: `checkpoints/9_12_4_multiscale/epoch_15.pth`, `checkpoints/9_12_4_multiscale_visa/epoch_15.pth` (V1); repo không có điều khoản riêng cho weights | README tự mâu thuẫn: *"training once on MVTec AD"* / *"For MVTec AD, AnomalyCLIP is trained on VisA"* → **chưa xác nhận** checkpoint nào train trên bộ nào; MVTec AD CC BY-NC-SA (V2) | open_clip / CLIP — chưa kiểm | **rủi ro** — hỏi tác giả (gửi ngoài — Andy duyệt) hoặc tự train lại trên dữ liệu có quyền thương mại |
| E1-C2 Enhanced-PatchCore | Apache-2.0 (thanh bên repo — V1) | WRN50 ImageNet — chưa kiểm | — | anomalib bản sửa — chưa kiểm | chưa rà |
| Dữ liệu Hydro (E3) | — | — | CableInspect-AD / hydro_sim CC BY-NC-SA 4.0 (V1) | — | kết quả Hydro chỉ nội bộ |
- GPU 6 GB: chạy tuần tự từng nhánh; AnomalyCLIP tác giả dùng 24 GB → đo thật, fp16, batch 1; vượt → ghi "không chạy được trên máy hiện có" → **WinCLIP thay** (§2).
- Token lớn ở mọi họ CLIP / ViT → ô cáp bắt buộc (§3).

## 8. Câu hỏi cho Andy — **ĐÃ TRẢ LỜI #765 "aprove duyet all": đồng ý cả 4 theo khuyến nghị in đậm** (+ QĐ 40 ngoại lệ licence nội bộ, 2 biên 10 % E2, thứ tự bỏ trùng E3)
1. Vòng 1 = **E1-B DINOv2-small patch-feature kNN + E1-C1 PatchCore chuẩn + E1-ZS1 AnomalyCLIP** (WinCLIP dự phòng — §2), so mốc Qwen-kNN 0,612 (EXP-030) — đồng ý? (detector-only cấp ảnh chạy được ngay; pointing chấm khi có P0b)
2. AnomalyCLIP: dùng **checkpoint chính thức cho nghiên cứu nội bộ**, rà licence 4 lớp (§7) trước khi nói tới khách — đồng ý?
3. E4: **hoãn tới khi có số vòng 1**?
4. E3: **giữ, xếp cuối vòng 2** (E2 → E4 → E3; rẻ, Hydro) hay bỏ?

## Phụ lục A — kiến trúc thay thế (chỉ ghi nhận; mở FID mới khi có số vòng 1)
| Mã | Kiến trúc | Loại | Bằng chứng (mức) | Rủi ro | Ưu tiên nghiên cứu |
|---|---|---|---|---|---|
| A1 | Qwen-kNN → SAM 3 → Qwen đặt tên (**FID-012**) | normal-reference | LineVue B2b AUROC 0,71 dev (V0) | token 46 px; encoder căn ảnh–chữ | đang làm (sản phẩm) |
| A2 | DINOv2-kNN / PatchCore → SAM 3 → Qwen đặt tên | normal-reference | CableInspect-AD: PatchCore-family mạnh nhất trên cáp (V1) — với ~100 ảnh normal | cần ảnh good; licence weights | **cao** (vòng 1) |
| A3 | EfficientAD → SAM 3 → Qwen | normal-only có train | benchmark trong phòng (chưa kiểm số) | train + hiệu chỉnh | trung bình (vòng 2) |
| A4 | AnomalyCLIP / WinCLIP → SAM 3 → Qwen | **zero-shot** | AnomalyCLIP 17 dataset (V1, chưa có số cáp); WinCLIP trên cáp AUPRO 0,27 (V1) | domain ngoài trời; licence weights MVTec | **cao** (vòng 1 — kịch bản khách không có ảnh good) |
| A5 | VLM lớn trực tiếp (tìm + định vị + đặt tên) | zero-shot | GPT-6 Astra Hydro F1 72,1 (V2) | chi phí, gửi dữ liệu, không chạy tại chỗ | E4, khi Andy duyệt |
Chung cho A2–A4: **Qwen chỉ đặt tên ở cuối** (3 / 3 nguồn), SAM 3 vẽ mask từ box quanh vùng (FID-012 P2).

## 8b. Việc chờ điều kiện — chuyển từ FID-017 v1.0 (QĐ 97, Andy #1446 "không chặn")
| Việc | Nguồn | Mở khi | Cách làm khi mở |
|---|---|---|---|
| **EfficientAD / SimpleNet / UniAD** (họ "học từ ảnh lành", nhẹ, hợp 6 GB — V1 tên phương pháp, chưa mở bài) | CONS-039 P11 / G6 / G11 / V6 · CONS-040 L11 | FID-017 F3 (kho ảnh lành B1 + ngưỡng hai tầng) **xong một vòng** theo luật dừng FID-017 §3.3 | cài + checkpoint + licence → hỏi Andy (L4; QĐ 40 ngoại lệ nội bộ); dùng **cùng kho B1 + `normal_calibration` + thước F3**; README EXP riêng |
| **Thuật toán dùng nhất quán thời gian** giữa các khung cùng video (LineVue = khung trích video) | CONS-039 T15 | sau FID-017 F6 mốc 150–250 nhãn | thiết kế trong FID mới; hiện chỉ dùng `run` cho phân tách / bootstrap (FID-017 F0) |

## 9. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.8 | 2026-10-22 | **APPROVED** (QĐ 97, Andy #1446 "không chặn"): thêm §8b việc chờ điều kiện chuyển từ FID-017 (EfficientAD / SimpleNet / UniAD; nhất quán thời gian). Không đổi thiết kế vòng 1 đã duyệt |
| v0.7 | 2026-10-17 | **APPROVED** — Andy #765 "aprove duyet all" (4 câu §8 theo khuyến nghị, **QĐ 40** ngoại lệ licence nghiên cứu nội bộ, số đề xuất E2 / E3). Sửa theo CONS-029 **§2c** (Grok vòng 2: không lỗi mới; ý "chỉ mở vòng 2 khi tín hiệu rõ" không nhận) + **§2d** (GPT vòng 2): §0 licence "đã ghi" + ngoại lệ, chạy từng nhánh, checklist pre-GPU → README · RQ1 "chưa cô lập encoder" · nhãn zero-shot "trên ROI cáp LineVue" · WinCLIP thay chỉ khi đủ hồ sơ, không thì dừng · hash đầy đủ + số ảnh / nhãn / lượt · tên rõ 2 số AUROC gộp (0,604 / 0,843) · §3.1 bootstrap replicate 1 nhãn + estimand trọng số nhóm + macro phụ + **ngưỡng vùng** (chép FID-012 §3.6 / `region_threshold`) · §3a PatchCore 256 không crop (V0), AnomalyCLIP 518 (V1) · §4.2 "chưa phát hiện khác biệt rõ", "chưa phân biệt được giới hạn" · §4.3 exploratory khi không tái lập · **§4.4 E2 chuẩn hoá đáp án theo vị trí (lỗi logic — CA-023)** · E4 P0b = chẩn đoán, quyền truyền ảnh · §5 prompt SAM 3 theo FID-012 P2b · §7 kết quả #762 (DINOv2 Apache-2.0, checkpoint AnomalyCLIP trong repo) |
| v0.6 | 2026-10-17 | Andy #760 / #761 "ok" (duyệt 19 sửa — CONS-029 §2b #1–#13 + Claude #14–#19 từ bài GPT; Grok #5 / #6): **"protocol locked"** — điều kiện chạy GPU (§0) · bỏ chữ "trần" (tiêu đề, §0, RQ6, E4) · tách **zero-shot detector** khỏi **ngưỡng hiệu chỉnh LineVue** (§2) · vòng 1 = **3 nhánh mới + mốc** · luật dự phòng AnomalyCLIP → WinCLIP · vòng 2 thứ tự E2 → E4 → E3 · **mốc E1-A** từ tệp `EXP-030/results/auroc_within.json` (0,612, KTC 0,514–0,736, sha256; `within_run.py` V0) · luật dùng 58 good để riêng · **§3.1** định nghĩa AUROC trong lượt / pointing / FP chép FID-012 · **§3a** bảng tiền xử lý từng model (bỏ "≤ ~16 px") · đổi tên E1-A / E1-B (bỏ "kiểu AnomalyDINO") · PatchCore anomalib **chuẩn** · RQ2 gián tiếp · §4.2 câu kết luận không nhân quả · E2 tiêu chí ghép cặp · E3 mẫu số instance · E4 parser · §7 licence 4 lớp. **Chưa APPROVED** — chờ 4 câu §8 |
| v0.5 | 2026-10-17 | Andy #754 "ok 1 + 2" (CONS-028 §2d — GPT): **chỉ số chính = AUROC trong lượt** (QĐ 39; mốc EXP-030 A 0,612; AUROC gộp + AUPR chỉ tham khảo kèm mốc chỉ lượt 0,843) · ghi rõ CableInspect-AD 0,53 vs 0,27 là **100-shot vs zero-shot** (G6) · Enhanced-PatchCore thêm **cổng 4 phần cứng** (G5) · **vòng 1 = 3 nhánh** DINOv2-kNN + PatchCore + AnomalyCLIP, WinCLIP → vòng 2 (G11) · E2 ngưỡng 80 % là sàng lọc nội bộ (G8) · so SAM 3 cùng prompt trên các detector (G13) |
| v0.4 | 2026-10-17 | Andy #748 / #751 / #752 "đồng ý viết bổ sung nhận xét đánh giá … chi tiết phương án thử gì dataset gì input output gì": **viết lại** — §0 vai trò + nhận xét đánh giá 3 nguồn (CONS-028) + bằng chứng V1 (CableInspect-AD, **AnomalyCLIP** ICLR 2024 MIT / weights MVTec, WinCLIP, PatchCore, AnomalyDINO, Enhanced-PatchCore); §1 **RQ1–RQ6**; §2 thuật ngữ zero-shot vs normal-reference, detector-only vs end-to-end, **vòng 1 = DINOv2-kNN + PatchCore + AnomalyCLIP + WinCLIP**; §3 dataset / input (ô cáp, patch ≤ ~16 px) / output / chỉ số chung; §4 bảng chi tiết từng nhánh + cách đọc → RQ + E2 / E3 / E4 dạng bảng; §7 bảng licence; **Phụ lục A** A1–A5 |
| v0.3 | 2026-10-17 | Andy #746: đọc code Enhanced-PatchCore (V1, ảnh 224 → ô cáp), khuyến nghị 3 câu |
| v0.2 | 2026-10-17 | Andy #741 / #743: E1a PatchCore + E1b Enhanced-PatchCore có điều kiện, 3 kết cục |
| v0.1 | 2026-10-17 | Bản đầu — Andy #737 |
