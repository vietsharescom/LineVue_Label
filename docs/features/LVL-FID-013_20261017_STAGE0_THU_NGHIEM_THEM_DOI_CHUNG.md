# LVL-FID-013 — Stage 0 LineVue: benchmark đối chứng + xác định trần (encoder AD, normal-reference, zero-shot AnomalyCLIP / WinCLIP, so 2 ảnh, mask trước, VLM lớn) — không thay pipeline chính
ID: LVL-FID-013 | Version: v0.5 | Status: DRAFT | Date: 2026-10-17
Truy vết: SRS-P1-002 (đánh giá VLM mở tại chỗ, so model) · SRS-P1-001 (GPT trên LineVue — E4) · SRS-CS-005 / 007 · **QĐ 38** (a) đối chứng nghiên cứu, (d) mốc trần sau việc 1 · QĐ 27 (thử song song nhiều họ model) · QĐ 36 (quyền dữ liệu LineVue) · QĐ 17 · [LVL-FID-012](LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) **v1.1 APPROVED** · **QĐ 39** (AUROC trong lượt) (pipeline chính — dùng chung dữ liệu §3.1, đầu ra §3.3, hợp đồng toạ độ §3.3a, chỉ số §3.4, gom vùng §3.6) · [LVL-CONS-025](../records/consultations/LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md) · [LVL-CONS-026](../records/consultations/LVL-CONS-026_20261017_FID012_REVIEW_PILOT.md) · [LVL-CONS-027](../records/consultations/LVL-CONS-027_20261017_FID012V03_REVIEW.md) §2d · [LVL-CONS-028](../records/consultations/LVL-CONS-028_20261017_FID013_VA_PHUONG_AN_ZEROSHOT_KHAC.md) · [LVL-RPT-016](../records/reports/LVL-RPT-016_20261017_TONG_HOP_TU_VAN_STAGE0/README.md) · Andy #737 / #741 / #743 / #746 / #748 / #751 / #752
Owner: Andy Phan | Author: Claude | Làm ở: `.venv-ad` (anomalib 2.7.0, đã cài — V0 #571), `.venv-ehpc` (Enhanced-PatchCore, vòng 2), `.venv-aclip` (AnomalyCLIP), `src/lvl/stage0.py` (dùng chung), EXP mới

## 0. Vai trò + nhận xét đánh giá tư vấn (CONS-028, Andy #752)
**Vai trò (3 / 3 nguồn đồng thuận, QĐ 38 a):** FID-013 là **benchmark nghiên cứu + xác định trần** cho bước tìm / định vị của FID-012. **Không có quyền đổi pipeline chính**; mọi đề xuất đổi kiến trúc sản phẩm → **FID mới** sau khi có số, do Andy quyết.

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

**Kết luận đánh giá (Claude):** 3 nguồn thống nhất cấu trúc **"detector chuyên anomaly → SAM 3 vẽ → Qwen đặt tên ở cuối"**; khác nhau ở nhánh thử trước. FID này chọn **vòng 1 trả lời đủ 3 câu hỏi nghiên cứu bằng 4 nhánh rẻ** (§4), bằng chứng cùng miền nghiêng về normal-reference nhưng **vẫn thử zero-shot (AnomalyCLIP)** vì đó là kịch bản khách mới không có ảnh good (#512).

## 1. Mục tiêu + câu hỏi nghiên cứu
| Mã | Câu hỏi | So sánh trả lời | Không làm |
|---|---|---|---|
| **RQ1** | "Mắt" Qwen kém vì **encoder**? | **E1-B DINOv2-kNN vs E1-A Qwen-kNN** — cùng thuật toán kNN, cùng bộ nhớ, chỉ đổi encoder | — |
| **RQ2** | Kém vì **thuật toán** (kNN thô vs AD công nghiệp)? | **E1-C1 PatchCore vs E1-B DINOv2-kNN** (cùng họ đặc trưng tự nhiên ảnh, khác thuật toán) | — |
| **RQ3** | **Ảnh good của khách đáng bao nhiêu?** (zero-shot vs normal-reference) | **E1-ZS AnomalyCLIP / WinCLIP vs E1-C1 PatchCore** | — |
| RQ4 | So 2 ảnh có thêm thông tin ngoài kNN? | E2 | — |
| RQ5 | Mask trước có khả thi? | E3 (Hydro) | — |
| RQ6 | Trần zero-shot VLM lớn? | E4 (khi Andy duyệt) | — |
Không đặt ngưỡng tuyệt đối ("< 0,60" … bị bác — CONS-028 §4); kết luận bằng **chênh tương đối + KTC ghép cặp theo nhóm**.

## 2. Thuật ngữ, phạm vi, vòng
- **Zero-shot** = không dùng bất kỳ ảnh LineVue nào để xây / huấn luyện / hiệu chỉnh detector (được phép model train sẵn trên dataset phụ trợ). **Normal-reference** = dùng ảnh good `train_fit` của khách (bộ nhớ / train), **không** dùng nhãn lỗi. Báo cáo luôn ghi loại.
- **Detector-only** = mọi nhánh dùng **cùng mask cáp cache** (EXP-030 P0s, `data/clean/LineVue_v1_cable/mask/`) và **cùng ô cáp** → so năng lực tìm trong vùng cáp. **End-to-end** (sau) = nhánh tự tìm cáp; chỉ khi detector-only có tín hiệu.
- **Vòng 1 (sàng lọc, 3 nhánh — GPT G11 "tối giản", vẫn trả lời đủ RQ1–RQ3):** E1-A (lấy số EXP-030 / EXP-028), **E1-B DINOv2-kNN**, **E1-C1 PatchCore**, **E1-ZS1 AnomalyCLIP**.
- **Vòng 2 (khi vòng 1 chưa trả lời đủ, hoặc có nhánh đáng đào sâu):** **E1-ZS2 WinCLIP** (cùng loại zero-shot với ZS1, đã có số trên cáp AUPRO 0,27), E1-C2 Enhanced-PatchCore (4 cổng §4.3), E1-D EfficientAD (+ PaDiM tuỳ chọn), end-to-end, E2, E3. **E4** khi Andy duyệt chi phí.
- **Không làm:** đưa nhánh nào vào sản phẩm; chọn cấu hình FID-012 dựa trên FID-013; mở `hold` / đề thi (trừ khi Andy quyết riêng); corpus chữ / LLM ghép / mask có tên (hoãn — CONS-025); Grounding DINO làm detector lỗi (chỉ thử tách cáp nếu P0s hỏng có hệ thống).

## 3. Dữ liệu, input, output, chỉ số chung (mọi nhánh E1)
| Mục | Quy định |
|---|---|
| **Dataset** | LineVue bộ sạch `data/clean/LineVue_v1/` + phép chia v4 (LVL-DS-002); bộ cáp `data/clean/LineVue_v1_cable/` (mask nới, cache) |
| Học / bộ nhớ (normal-reference) | **good `train_fit` trừ 10 % để riêng** — dùng **đúng danh sách để riêng của EXP-030** (`results/heldout_good.txt` + sha256) cho ngưỡng vùng; zero-shot: **không dùng** ảnh LineVue nào |
| Chấm cấp ảnh | **`train_dev` 296 ảnh** (157 lỗi / 20 nhóm · 139 good), nhãn khách |
| Chấm vị trí | **tập chẩn đoán P0b** (Andy khoanh, đóng băng) — khi có |
| Không dùng | `hold`, đề thi `inspection_14` |
| **Input chung (detector-only)** | ảnh gốc → mask cáp cache → **crop dải cáp có lề (mask nới 12 px), ngoài mask tô xám, xoay 90°** (`np.rot90`) → **cắt ô vuông** cạnh = bề rộng dải, chồng 25 % (`stage0.tile_boxes`) → mỗi ô đưa vào model ở độ phân giải gốc của model; **mỗi patch / token của model ≤ ~16 px ảnh gốc** (nếu cần phóng ô — ghi hệ số trong README EXP); phép biến đổi lưu bằng `stage0.Frame` |
| **Output chung** | mỗi ảnh: `status`, `image_score`, `anomaly_map` (điểm patch chiếu về pixel gốc, gộp ô bằng max — FID-012 §3.4), `proposal_point` ≤ 3 + `region_obb` (gom vùng FID-012 §3.6, **ngưỡng riêng mỗi nhánh** từ 10 % good để riêng — với zero-shot: phân vị 99 trên cùng 10 % good, chỉ để đặt ngưỡng vùng, ghi rõ), log tài nguyên |
| **Chỉ số (báo riêng, không gộp)** | **AUROC trong lượt (chính — QĐ 39, `stage0.auroc_within_runs`)** + KTC theo nhóm · **Δ AUROC trong lượt vs E1-A** (ghép cặp, mốc EXP-030 A = 0,612) · AUROC gộp + **AUPR** (tham khảo, **luôn kèm mốc "chỉ lượt"** 0,843 — EXP-030) · **pointing hit theo nhóm** (top-1, P0b) + top-3 · **FP vị trí trên good** · VRAM đỉnh / RAM / giây mỗi ảnh / thời gian xây bộ nhớ hoặc train · ca hỏng (không thấy cáp, vùng ngoài cáp, nền / lượt chi phối, map rỗng, lỗi chiếu toạ độ) |
| Artefact mỗi nhánh | config, seed, commit code, phiên bản thư viện, checkpoint + sha256, sha256 bộ nhớ (nếu có), map / điểm thô, log |

## 4. Chi tiết từng nhánh
### 4.1 E1 — bảng nhánh
| Mã | Phương pháp | Loại | Học từ | Model / cài đặt (mặc định — khoá ở README EXP) | Input riêng | Output riêng |
|---|---|---|---|---|---|---|
| **E1-A** | Qwen3-VL 2B "mắt" + kNN (pipeline chính) | normal-reference | good `train_fit` (bộ nhớ 10 % token / ảnh) | như FID-012 / EXP-030 biến thể A | — | số từ EXP-030 (A) hoặc EXP-028 (biến thể P1 chốt) — **không chạy lại** |
| **E1-B** | **DINOv2-small + kNN** (kiểu AnomalyDINO) | normal-reference | như E1-A | `facebook/dinov2-small` (HF), patch 14, ô đưa vào **448 px** (32 × 32 patch); bộ nhớ = 10 % patch / ảnh; 1 − cos tới patch gần nhất | ô cáp | bản đồ patch 32 × 32 / ô |
| **E1-C1** | **PatchCore** (anomalib 2.7.0) | normal-reference | good `train_fit` | wide_resnet50_2, layer2 + 3, coreset 0,1, k 9 (**giống Enhanced-PatchCore** để so được C2); ô đưa vào 224–256 px | ô cáp | `anomaly_map` anomalib / ô |
| **E1-ZS1** | **AnomalyCLIP** (ICLR 2024, repo MIT) | **zero-shot** (weights train sẵn trên MVTec AD) | **không dùng ảnh LineVue** | checkpoint chính thức (train MVTec); backbone / cỡ ảnh theo repo (ghi README); `.venv-aclip` riêng | ô cáp | anomaly map + điểm ảnh của AnomalyCLIP |
| E1-ZS2 | **WinCLIP** (anomalib) — **vòng 2** | **zero-shot** | không dùng ảnh LineVue (WinCLIP+ few-shot **không** chạy vòng 1) | prompt normal / abnormal mặc định của phương pháp, **không** thêm tên lỗi | ô cáp | anomaly map / ô |
| E1-C2 | **Enhanced-PatchCore** (vòng 2) | normal-reference | good `train_fit` (k-shot theo bài) | repo chính thức `src/enhanced-patchcore/`, `.venv-ehpc` | ô cáp (bài dùng **224 px** → không thu cả khung) | như C1 |
| E1-D | **EfficientAD** (vòng 2; PaDiM tuỳ chọn) | normal-reference có train | good `train_fit` (10 % để riêng = hiệu chỉnh) | anomalib; epoch / cỡ → README | ô cáp | anomaly map |
### 4.2 Đọc kết quả E1 → RQ
| Quan sát | Kết luận gợi ý (V3 — kiểm bằng KTC) |
|---|---|
| E1-B ≫ E1-A | encoder Qwen là nút thắt (RQ1) |
| E1-C1 ≫ E1-B | thuật toán AD hơn kNN thô (RQ2) |
| E1-ZS ≈ E1-C1 | ảnh good khách không bắt buộc → hợp khách mới (RQ3) |
| E1-ZS ≪ E1-C1 | ảnh good khách có giá trị lớn (như CableInspect-AD) |
| mọi nhánh ≈ E1-A, đều thấp | giới hạn nằm ở **dữ liệu / nhãn** (nhiễu nhãn khách, vết quá nhỏ), không ở model |
**Kết cục (chọn một, báo Andy):** (1) dừng đối chứng · (2) nghiên cứu tiếp, chưa tích hợp · (3) đề xuất **FID mới** đổi một phần pipeline (ví dụ thay encoder, giữ SAM 3 + Qwen đặt tên). **Không** đổi chỉ vì AUROC dev — xem cùng vị trí, FP, ổn định theo nhóm, chi phí, licence.

### 4.3 E1-C2 Enhanced-PatchCore — 3 điều kiện (giữ từ v0.2 / v0.3)
**Đọc code (V1):** README *"code that is modified from the anomalib repository"* (không phiên bản); `experiments/configs/hq_patchcore_kfold_kshot.yaml`: `backbone: wide_resnet50_2`, `layers: [layer2, layer3]`, `coreset_sampling_ratio: 0.1`, `num_neighbors: 9`, `image_size: 224`, `normalization: imagenet`, `normalization_method: min_max`, ngưỡng `method: adaptive`, K-fold theo cáp `C01…C03`, `num_train: 100`, `buffer: 5`, `num_k_shot: 10`; *"the threshold is also set using the train set"*.
**4 cổng:** (1) định danh đủ (commit, backbone, điểm khác PatchCore gốc) · (2) licence weights backbone + dependency (nội bộ được; thương mại chưa rà) · (3) **tái lập** gần số đã công bố trên phép chia gốc của bài (nếu repo có) · (4) **tương thích phần cứng** (GPT G5): đo VRAM / RAM / thời gian xây bộ nhớ + suy luận thật trên RTX 2060 6 GB, vượt giới hạn → dừng nhánh. Không đạt → chỉ E1-C1, không gán tên "Enhanced-PatchCore" cho biến thể tự làm.

### 4.4 E2 — so 2 ảnh (vòng 2, sanity check, chạy một lần)
| Mục | Quy định |
|---|---|
| Dataset | `train_dev` (+ ảnh good `train_fit` làm tham chiếu) |
| Input | ~100 cặp **có nhãn rõ**: lỗi–good và good–good, **cùng lượt**, cách ≥ 30 khung, ô cùng vị trí dọc cáp (sau xoay); Qwen3-VL 2B, prompt khoá **PR-F3** *"Image 1 shows a normal cable. Does image 2 show any damage, dirt, deposit or abnormal mark that is not in image 1? Answer yes or no."* — **cả hai thứ tự** |
| Output | câu trả lời thô + yes / no / không hợp lệ |
| Chỉ số | ma trận loại cặp × thứ tự; nhất quán khi đảo; tỉ lệ yes trên good–good; tỉ lệ phát hiện lỗi–good |
| Quy tắc | giữ nếu nhất quán ≥ 80 % **và** tách được hai loại cặp; không → bỏ hẳn, **không sửa prompt**; 80 % là **ngưỡng sàng lọc nội bộ**, không phải chuẩn chất lượng (GPT G8); nhãn cặp ghi nguồn + mức chắc chắn |

### 4.5 E3 — mask trước (Hydro, vòng 2)
| Mục | Quy định |
|---|---|
| Dataset | hydro_sim DEV20 (chọn mật độ lưới) → gold 289 khung (báo một lần); chấm mask **chỉ trên lỗi có mask chuyên gia** (105 / 494) |
| Input | khung Hydro + **lưới point** đều (mật độ → README) → SAM 3 (`sam3_run`) |
| Output | các mảnh mask (bỏ trùng IoU > 0,8) |
| Chỉ số | **độ phủ đề xuất** = tỉ lệ lỗi gold có ≥ 1 mảnh IoU ≥ 0,3 (và ≥ 0,5); số mảnh / khung; tỉ lệ mảnh không giao lỗi |
| Quy tắc dừng | độ phủ thấp hoặc mảnh bám cấu trúc cáp bình thường → "mask trước chưa khả thi", dừng; không tăng mật độ trên gold |

### 4.6 E4 — mốc trần VLM lớn (khi Andy duyệt)
| Mục | Quy định |
|---|---|
| Dataset | **chỉ P0b** đã đóng băng (không P0c / `hold`) |
| Input | ảnh gốc (hoặc ô cáp — chốt trước) + 1–2 prompt khoá (point + có / không) |
| Output | câu trả lời thô, toạ độ (nếu có), chi phí |
| Chỉ số | P / R / F1 (hoặc AUROC nếu có điểm) + pointing hit; chi phí / ảnh |
| Điều kiện | Andy duyệt **model / API / phiên bản, ngân sách, quyền gửi ảnh** (QĐ 36); không dùng đầu ra làm gold |

## 5. Quy tắc phân tích chung
Báo **mọi** cấu hình đã chạy · không chọn bằng một chỉ số · **không dùng AUROC gộp để chọn** (QĐ 39) · khi một nhánh E1 sang bước SAM 3: **so SAM 3 bằng cùng prompt point / box trên các detector khác nhau** (GPT G13) → tách lỗi do detector khỏi lỗi do SAM · tách dev / exploratory khỏi holdout · bootstrap theo **nhóm** (`physical_unit_id`) · ghi chỉ số "không xác định" thay vì gán · không kết luận nhân quả khi nhánh khác nhau về crop / độ phân giải / ngưỡng (vòng 1 giữ **cùng ô cáp** để so được).

## 6. Test (không GPU)
Bộ chuyển `anomaly_map` của từng model (anomalib / AnomalyCLIP / DINOv2) → định dạng FID-012: kích thước, chiều, chiếu về gốc khứ hồi qua `stage0.Frame` · gộp ô max · ghép cặp E2 (cùng lượt, cách ≥ 30 khung, nhãn cặp) · bỏ trùng mảnh E3 · khoá prompt / model E4.

## 7. Rủi ro + licence
| Artefact | Licence (nguồn) | Nội bộ | Thương mại / bàn giao |
|---|---|---|---|
| anomalib 2.7.0 (PatchCore, WinCLIP, EfficientAD, PaDiM) | Apache-2.0 (code — V2; đã chấp nhận dùng nội bộ #571) | ✅ | chưa rà weights backbone |
| wide_resnet50_2 ImageNet (torchvision) | chưa kiểm | ✅ (nghiên cứu) | chưa rà |
| DINOv2-small | **mâu thuẫn giữa nguồn** (Grok: Apache-2.0; GPT: một số weights điều khoản riêng) — chưa kiểm | ✅ (nghiên cứu) | chưa rà |
| AnomalyCLIP code | MIT (V1) | ✅ | code được |
| AnomalyCLIP weights | train trên **MVTec AD** (V1 README); MVTec AD CC BY-NC-SA (V2) | ✅ (nghiên cứu) | **rủi ro** — có thể phải tự train lại trên dữ liệu có licence thương mại |
| Enhanced-PatchCore | Apache-2.0 (thanh bên repo — V1) | ✅ | chưa rà weights |
| CableInspect-AD / hydro_sim | CC BY-NC-SA 4.0 (V1) | ✅ | kết quả Hydro chỉ nội bộ |
- GPU 6 GB: chạy tuần tự từng nhánh; AnomalyCLIP tác giả dùng 24 GB → đo thật, fp16, batch 1; vượt → ghi "không chạy được trên máy hiện có".
- Token lớn ở mọi họ CLIP / ViT → ô cáp bắt buộc (§3).

## 8. Câu hỏi cho Andy (khuyến nghị in đậm)
1. Vòng 1 = **E1-B DINOv2-kNN + E1-C1 PatchCore + E1-ZS1 AnomalyCLIP** (WinCLIP vòng 2), chạy **sau EXP-030 (đã xong)** — đồng ý? (detector-only cấp ảnh chạy được ngay; pointing chấm khi có P0b)
2. AnomalyCLIP: dùng **checkpoint chính thức (train MVTec) cho nghiên cứu nội bộ**, rà licence trước khi nói tới khách — đồng ý?
3. E4: **hoãn tới khi có số vòng 1**?
4. E3: **giữ ở vòng 2** (rẻ, Hydro) hay bỏ?

## Phụ lục A — kiến trúc thay thế (chỉ ghi nhận; mở FID mới khi có số vòng 1)
| Mã | Kiến trúc | Loại | Bằng chứng (mức) | Rủi ro | Ưu tiên nghiên cứu |
|---|---|---|---|---|---|
| A1 | Qwen-kNN → SAM 3 → Qwen đặt tên (**FID-012**) | normal-reference | LineVue B2b AUROC 0,71 dev (V0) | token 46 px; encoder căn ảnh–chữ | đang làm (sản phẩm) |
| A2 | DINOv2-kNN / PatchCore → SAM 3 → Qwen đặt tên | normal-reference | CableInspect-AD: PatchCore-family mạnh nhất trên cáp (V1) — với ~100 ảnh normal | cần ảnh good; licence weights | **cao** (vòng 1) |
| A3 | EfficientAD → SAM 3 → Qwen | normal-only có train | benchmark trong phòng (chưa kiểm số) | train + hiệu chỉnh | trung bình (vòng 2) |
| A4 | AnomalyCLIP / WinCLIP → SAM 3 → Qwen | **zero-shot** | AnomalyCLIP 17 dataset (V1, chưa có số cáp); WinCLIP trên cáp AUPRO 0,27 (V1) | domain ngoài trời; licence weights MVTec | **cao** (vòng 1 — kịch bản khách không có ảnh good) |
| A5 | VLM lớn trực tiếp (tìm + định vị + đặt tên) | zero-shot | GPT-6 Astra Hydro F1 72,1 (V2) | chi phí, gửi dữ liệu, không chạy tại chỗ | E4, khi Andy duyệt |
Chung cho A2–A4: **Qwen chỉ đặt tên ở cuối** (3 / 3 nguồn), SAM 3 vẽ mask từ box quanh vùng (FID-012 P2).

## 9. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-17 | Andy #754 "ok 1 + 2" (CONS-028 §2d — GPT): **chỉ số chính = AUROC trong lượt** (QĐ 39; mốc EXP-030 A 0,612; AUROC gộp + AUPR chỉ tham khảo kèm mốc chỉ lượt 0,843) · ghi rõ CableInspect-AD 0,53 vs 0,27 là **100-shot vs zero-shot** (G6) · Enhanced-PatchCore thêm **cổng 4 phần cứng** (G5) · **vòng 1 = 3 nhánh** DINOv2-kNN + PatchCore + AnomalyCLIP, WinCLIP → vòng 2 (G11) · E2 ngưỡng 80 % là sàng lọc nội bộ (G8) · so SAM 3 cùng prompt trên các detector (G13) |
| v0.4 | 2026-10-17 | Andy #748 / #751 / #752 "đồng ý viết bổ sung nhận xét đánh giá … chi tiết phương án thử gì dataset gì input output gì": **viết lại** — §0 vai trò + nhận xét đánh giá 3 nguồn (CONS-028) + bằng chứng V1 (CableInspect-AD, **AnomalyCLIP** ICLR 2024 MIT / weights MVTec, WinCLIP, PatchCore, AnomalyDINO, Enhanced-PatchCore); §1 **RQ1–RQ6**; §2 thuật ngữ zero-shot vs normal-reference, detector-only vs end-to-end, **vòng 1 = DINOv2-kNN + PatchCore + AnomalyCLIP + WinCLIP**; §3 dataset / input (ô cáp, patch ≤ ~16 px) / output / chỉ số chung; §4 bảng chi tiết từng nhánh + cách đọc → RQ + E2 / E3 / E4 dạng bảng; §7 bảng licence; **Phụ lục A** A1–A5 |
| v0.3 | 2026-10-17 | Andy #746: đọc code Enhanced-PatchCore (V1, ảnh 224 → ô cáp), khuyến nghị 3 câu |
| v0.2 | 2026-10-17 | Andy #741 / #743: E1a PatchCore + E1b Enhanced-PatchCore có điều kiện, 3 kết cục |
| v0.1 | 2026-10-17 | Bản đầu — Andy #737 |
