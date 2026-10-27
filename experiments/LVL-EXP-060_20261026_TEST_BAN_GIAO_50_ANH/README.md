# LVL-EXP-060 — Test bàn giao 50 ảnh LineVue (QĐ 65): chạy pipeline đã khoá MỘT LẦN trên ảnh chọn mù từ phần khoá `test`, kiểm bằng mắt + P / R cấp ảnh theo nhãn khách → bàn giao Phase 1
ID: LVL-EXP-060 | Version: v1.0 | Status: APPROVED | Date: 2026-10-26
Truy vết: slide James 3 ô 1 (*"Test with LineVue data · Small initial sample set (~50 images) · Visual inspection of output quality & results"*) → **SRS-P1-001** (đổi → test bàn giao, **QĐ 65**) · QĐ 73 (deploy = Phase 1A / 1B — báo cáo ghi rõ mốc nào) · QĐ 101 (`gold_final` cũng lấy từ `test` = `inspection_14`) · [FID-009](../../docs/features/LVL-FID-009_20261011_DATA_SPLIT.md) (phép chia, kiểm rò; TEST mở một lần / bản phát hành) · [FID-011](../../docs/features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) v3.2 §7b (QĐ 101) · [FID-008 v1.5](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) §3.11 · PA-042 (ngày deploy chưa chốt) · **QĐ 146** (D7, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md))
Owner: Andy Phan | Author: Claude | Chạy (MỘT LẦN, khi bàn giao): lệnh pipeline FID-008 / 019 + `python scripts/run_exp.py LVL-EXP-060 -- …` | Phần nặng: `runs/LVL-EXP-060/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy; **chạy cuối cùng, sau D1–D6 + D8–D10**)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Bằng chứng bàn giao: pipeline **đã khoá** (nguồn box, tên, model v1 nếu có) chạy trên ~50 ảnh LineVue **chưa từng dùng khi xây dựng**, người xem bằng mắt chất lượng nháp + số cấp ảnh |
| Chỉ số | **Chính (QĐ 65 "kiểm bằng mắt") — Andy chấm từng ảnh theo rubric đếm §2.3** (khoá trước): vết thấy · TP (ghép một–một) · FN · FP nền / trùng · mask / OBB phải vẽ lại · tên top-1 / top-3 trên mẫu số khoá → **R vết theo nhận định người**, **nháp sai / ảnh**, phân bố `tot` / `dung_duoc` / `kem` (luật suy từ số đếm), bảng 16 khối, KTC 95 % bootstrap theo **khối** (QĐ 149) · **phụ lục mô tả:** cấp ảnh theo nhận định Andy + bảng chéo **thư mục khách × nhận định Andy** — **không** tính P / R theo thư mục (FID-019 H8: thư mục "good" 113 / 128 ảnh xét có vết) · báo **riêng** Phase 1A / 1B (`pipeline validated` ≠ `model validated`) · phụ: nháp / ảnh · giây / ảnh trên máy hiện có (SRS-P1-003) |
| Đầu vào | role `test` = `inspection_14` (V0: **226 ảnh · 120 anomaly / 106 good · 83 cluster · 1 video**; gộp cluster liền kề < 120 khung → **35 khối**, 8 khối anomaly) — **I-handover = `handover50_v2`** (QĐ 149, supersede `handover50_v1`): 4 khối anomaly + khối good, ~50 ảnh 25 / 25, vòng tròn theo cluster, seed ghi sổ, **không mở ảnh / không chạy model khi chọn** (QĐ 65) |
| Đầu ra | `results/handover.json` · hình nháp 50 ảnh · bảng kiểm bằng mắt · Word báo cáo bàn giao (tiếng Anh cho James — CLAUDE.md) |
| Độ chính xác / Ổn chưa | (chưa chạy) |
| So với | không so (một lần, mô tả) — so sánh có cổng nằm ở `gold_final` (FID-008 §3.11 A / B) |
| Cải thiện | sau bàn giao: phiên bản pipeline tiếp |

## 1. Mục tiêu
SRS-P1-001 / QĐ 65: test bàn giao duy nhất trên dữ liệu khoá; đọc **mốc Phase 1A / 1B** từ EXP-059 / 058, không tuyên bố hơn mức bằng chứng (vd không "pipeline đạt trên khách mới" — FID-018 §4 luật báo cáo). EXP-060 là **acceptance test** ("khách nhìn kết quả có dùng được không" — slide 3 *"visual inspection of output quality"*), **không** phải benchmark model; **không đo thời gian** — lợi ích tiết kiệm công (Phase 1B) lấy từ EXP-058, không suy từ EXP-060 (CONS-047 PL2-1 / PL2-5).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Chọn ảnh (QĐ 149 / 150 — chạy `scripts/linevue_split_v2.py` một lần, chỉ manifest):** chia `inspection_14` **theo khối** (cluster liền kề < 120 khung) → I-gold + I-handover không chung khối; I-handover 25 anomaly + 25 good theo nhãn khách, mỗi cluster 1 ảnh trước khi lấy ảnh thứ 2 (4 khối anomaly → nhiều ảnh / khối) · seed + sha manifest + lý do supersede `handover50_v1` (CA-065) ghi trong tệp · ghi `role_ledger` vai trò `handover` (FID-009) → ảnh này **không** vào I-gold / `gold_final`. Dry-run V0 (26/10): 16 khối / 50 ảnh, trùng với I-gold 0, 1000 / 1000 seed khả thi (FID-019 §3.2b). **Đã chia + khoá 26/10** (`python scripts/linevue_split_v2.py build`, seed 20261026, manifest sha `bd8159be…`): `projects/linevue/handover/handover50_v2.json` sha `c8143a545cf7f406…` — 50 ảnh / 16 khối, 25 anomaly / 25 good, 10 ảnh `blind_first` (5 / 5) + 5 ảnh `recheck` (ngoài 10 ảnh mù) · ghi `supersedes` = `handover50_v1` (sha `bde57c1c…`, giữ nguyên tệp).
**2.2 Chia `test` (đã chốt — QĐ 148 / 149):** khách không có video mới → bàn giao và I-gold (= gold `decision` + `gold_final`) cùng một video, chia theo khối; **không** là hai xác nhận độc lập về domain. *(Phương án cũ (a) 50 / 33 · (b) 30 / 53 · (c) video mới — đóng: (c) không có, (a) / (b) dựa trên tiền đề sai — `handover50_v1` đã chiếm cả 8 đơn vị anomaly, CA-065.)* Mọi số ghi **"single-video acceptance · algorithmic clusters"**; KTC bootstrap theo **khối** (4 khối anomaly → KTC rộng).
**2.3 Rubric kiểm bằng mắt (khoá khi README APPROVED — trước khi mở ảnh nào):**
Andy mở từng ảnh **có nháp**, **kiểm toàn ảnh** (không chỉ vùng nháp). **Luật ghép (một–một, CONS-047 GPT P0-1):** Andy đánh dấu mỗi vết thấy được (ontology v1.5 khoá); mỗi vết ghép **tối đa một** nháp có tâm nằm trong vết (nhiều nháp cùng trúng → nháp có điểm cao nhất là TP, còn lại là **trùng**); một nháp trúng hai vết → chỉ ghép vết đầu theo điểm, vết kia tính sót; ghép do **code** làm trên dấu của Andy (cùng `match11.py`), không đếm tay. Số ghi mỗi ảnh:
- `n_vet` (vết thấy được) · `n_tp` (vết ghép được nháp — ≤ `n_vet`) · `n_fn` = `n_vet − n_tp` · `n_fp_nen` (nháp không trúng vết nào: bóng / nền / giá đỡ) · `n_fp_trung` (nháp dư trên vết đã có TP) · `n_sai` = `n_fp_nen + n_fp_trung`;
- **hình học** (chỉ trên TP): `n_mask_ve_lai` · `n_obb_ve_lai` — "vẽ lại" = mask / OBB sai đối tượng **hoặc** phải sửa > ½ vùng (Andy đánh dấu `sua_nho` / `ve_lai`); **sai nặng** = ≥ ½ TP của ảnh phải vẽ lại mask hoặc OBB (CONS-047 GPT P1-4);
- **tên** (mẫu số khoá trước — GPT P0-2): chỉ tính trên TP có lớp được Andy xác nhận → `n_tp_class_evaluable` · `n_top1_dung` · `n_top3_dung` · `n_class_not_evaluable` (lý do: `unsure` / lớp chưa bật / nháp không có top-3 / box chứa ≥ 2 vết khác lớp) — **không** loại âm thầm khỏi mẫu số;
- cờ `sot_vet_nang` (bỏ sót vết dài / lớn mà Andy coi là nghiêm trọng).
Lớp suy **tự động** từ số đếm (ngưỡng V3, chốt khi duyệt — là **phân loại vận hành thử nghiệm**, không phải chuẩn chất lượng đã hiệu chuẩn):
- ảnh có vết: **`tot`** = `n_tp / n_vet` ≥ 0,8 · `n_sai` ≤ 1 · không mask / OBB phải vẽ lại · không `sot_vet_nang` — **`kem`** = `n_tp / n_vet` < 0,4 · hoặc `n_sai` ≥ 3 · hoặc `sot_vet_nang` · hoặc **sai nặng** hình học — còn lại **`dung_duoc`**;
- ảnh không vết (`n_vet` = 0, theo Andy — **không** theo thư mục khách): `tot` = 0 nháp sai · `dung_duoc` = 1–2 · `kem` ≥ 3.
**Ngưỡng là tạm (V3):** thử rubric + **đo thời gian chấm** trên lô Stage 1 của EXP-059 (ảnh phát triển, có nháp, cùng cách đếm — **không** thử trên I-handover), chỉnh nếu cần, rồi **khoá trước khi chạy EXP-060**; không chỉnh sau khi xem 50 ảnh bàn giao (CONS-047 GK-R / GPT P1-8).
**Vẽ mù 10 / 50 ảnh (P0 — CONS-047 PL2-2 / GK-1 / GPT P0-3):** 10 ảnh chọn trước bằng seed khi chia (phân tầng theo khối, 5 anomaly-thư-mục / 5 good) · Andy vẽ đầy đủ vết + lớp **trước khi mở nháp**, lưu **bản mù bất biến** (sha) → mở nháp → chấm cùng rubric, lưu bản thứ hai → so trên **chính 10 ảnh đó**: `n_chi_thay_sau_nhap` (vết chỉ nhận ra sau khi xem nháp) · `n_mu_nhap_bo` (vết đã vẽ mù mà nháp bỏ sót) · lớp đổi giữa hai bản; audit mọi chênh. 10 ảnh = **kiểm chẩn đoán**, không đủ ước chính xác mức automation bias của 50 ảnh. ~15–20 phút. 40 ảnh còn lại chấm khi thấy nháp, ghi "đã thấy nháp".
**Nhất quán một người (QĐ 151 — làm; GPT câu 8):** chấm lại ngẫu nhiên 5 ảnh (seed, chọn trước) sau ≥ 1 ngày, không xem lần trước → báo độ lệch từng số đếm; ca bất đồng / vết nặng có thể nhờ James xem (nếu có).
Giới hạn ghi rõ (bắt buộc trong báo cáo, mục **"Hạn chế: single-reviewer, non-independent visual assessment · đã thấy train / gold"** — GK-8 / GPT câu 8): người chấm thấy nháp ở 40 / 50 ảnh → có thể thiên theo nháp (automation bias); một người chấm, cũng là người vẽ train + I-gold; không có người thứ hai.

**2.4 Ngưỡng / cấu hình chạy:** **`handover_config_manifest`** khoá **trước** khi mở I-handover (CONS-047 GPT câu 7 / P1-7), tham chiếu trực tiếp sổ model / `active_model` sau EXP-059: detector (`detector_version`, checkpoint sha) · classifier (`classifier_version`, `anchor_set_version`) · `ontology_version` · tách dải cáp (Qwen + SAM 3, prompt) · SAM 3 chế độ mask · crop policy / tiền xử lý · ngưỡng điểm · top-K nháp / ảnh · luật lọc · **git sha code** · sha tệp chia + `split_sha` · `read_budget` đã dùng · trạng thái ô 16 · `pipeline_validated` / `model_validated` · lý do chọn nguồn · thời điểm khoá (khớp sha ghi ở EXP-059); **không** chọn / chỉnh ngưỡng hay đổi model trên 50 ảnh bàn giao. Trường **`source`**:
- `stage2_kept` — có model Stage 2 `MODEL_KEPT` ở EXP-059 → chạy `active_model` đó;
- `o5A` — Stage 2 không giữ model nào (`REJECTED` / `INCONCLUSIVE`) → chạy **cấu hình nguồn nháp khoá ở ô 5 A** (dự kiến RF-DETR ô dải cáp); báo cáo ghi *"Stage 2 training completed; candidate not promoted; handover evaluated using the approved Stage 0 source · single-video · low decision confidence"* — **không** diễn giải là cải thiện model Stage 2;
- ô 5 = `PILOT_MANUAL` (không có nguồn nháp đạt) → vẫn chạy nguồn khoá tốt nhất **làm minh hoạ**, ghi "drafts not productivity-validated (Phase 1B not met)".
**N3 (GPT ∪ bản đồ) không dùng cho bàn giao** — đã thua cổng A trên VALID (EXP-054 §4.3) và cần GPT cloud. Ảnh "dự đoán anomaly" (cho số mô tả cấp ảnh) = ảnh có ≥ 1 nháp sau ngưỡng khoá.

**2.5 Tiêu chí (mô tả + cổng tối thiểu, Andy chốt khi duyệt):**

| Tiêu chí | Chỉ số | Ngưỡng đề xuất | Đơn vị |
|---|---|---|---|
| T1 chạy trọn | pipeline khoá chạy hết 50 ảnh, không lỗi, có `run_log` + sha cấu hình | bắt buộc | ảnh |
| T2 kiểm bằng mắt (**chính**) — báo theo thứ tự (PL2-3: số thô trước, "% tốt" không là KPI duy nhất) | (1) **Σ số đếm thô**: `n_vet` · `n_tp` · `n_fn` · `n_fp_nen` · `n_fp_trung` · mask / OBB vẽ lại · `sot_vet_nang` · (2) R vết theo người (Σ `n_tp` / Σ `n_vet`, KTC khối) · nháp sai / ảnh · (3) phân bố `tot` / `dung_duoc` / `kem` · (4) thiên lệch trên 10 ảnh vẽ mù | báo (Andy đọc) | vết / ảnh |
| T2b **theo khối** (PL2-4 / GK-4 / GPT P1-6) | bảng **cả 16 khối** (4 anomaly-thư-mục + 12 good): số ảnh · `n_vet` · TP · FN · FP · vết nặng bỏ sót · top-1 / top-3 · mức khối **bắt được / một phần / không** (R khối ≥ 0,5 / 0 < R < 0,5 / 0 — V3) · tổng hợp **`blocks_with_major_defect`** và **`blocks_with_major_miss`** · 25 ảnh anomaly **không** tính như 25 đơn vị độc lập · KTC khối gắn nhãn *low statistical power* | báo | khối |
| T3 mask / OBB / tên | % TP phải vẽ lại mask / OBB · số ảnh "sai nặng" hình học · tên: `n_top1_dung` / `n_tp_class_evaluable`, `n_top3_dung` / `n_tp_class_evaluable`, `n_class_not_evaluable` theo lý do | báo | nháp |
| T4 cấp ảnh (**phụ lục, mô tả**) | (a) **cấp ảnh theo nhận định Andy** (ảnh có vết = `n_vet` > 0): ảnh có nháp vs ảnh có vết — giữ "số cấp ảnh" của QĐ 65 với đáp án là người, không phải thư mục · (b) **"Customer folder label agreement — descriptive only"**: bảng chéo thư mục khách (good / anomaly) × nhận định Andy (có vết / không), kèm số lượng — **không** gọi là precision / recall của model (CONS-047 GPT câu 2 / P1-5) · so EXP-037 GPT cấp ảnh trên `train_dev` chỉ mô tả (khác tập) | báo (phụ lục) | ảnh |
**Câu báo James (đề xuất — GPT câu 2):** *"We evaluated the approximately 50 handover images using human visual inspection of defect proposals, masks, and class suggestions. Customer folder labels were retained only as descriptive metadata because they were not reliable defect ground truth. This is a single-video visual acceptance test, not an independent estimate of deployment precision and recall."*
Mọi bảng báo cáo: ghi kèm **cả** ghép tâm 1–1 và IoU 0,3 có lớp khi có số box · **GT3 = tín hiệu chẩn đoán, I-gold = gold quyết định**, không dùng GT3 / VALID làm bằng chứng bàn giao (PL-7).

Không có ngưỡng "ĐẠT" cứng trên slide hay SRS (lời Andy Q-04, [nguồn](../../docs/records/source/20261011_andy_yeu_cau.md) §4: "Good‑enough phụ thuộc khách thật … Đề bài mới của James không yêu cầu ngưỡng good‑enough") → kết luận bàn giao = **mốc Phase 1A / 1B đã đạt** (từ EXP-058 / 059) + bảng T1–T4.

## 3. Cách chạy
| Bước | Máy | Việc |
|---|---|---|
| `select` | CPU | chọn mù §2.1 — chỉ đọc manifest (nhãn khách, đơn vị), **không** mở ảnh |
| `run` | GPU | pipeline khoá (`draft` FID-019) trên 50 ảnh, một lần |
| `blind` | CVAT | 10 ảnh vẽ mù — task **không nháp**, đẩy trước task có nháp |
| `review` | CVAT | Andy xem từng ảnh, ghi 6 số + cờ theo rubric §2.3 (thuộc tính CVAT hoặc bảng); 10 ảnh mù ghi thêm 2 số |
| `score` → `report` | CPU | lớp `tot` / `dung_duoc` / `kem` suy tự động · T1–T4 + T2b → Word EN (mục "Hạn chế" bắt buộc) |

Chi phí (V3): GPU ~10 phút · Andy ~60–95 phút (đếm theo rubric + 10 ảnh vẽ mù ~15–20 phút) · 0 USD (GPT chỉ khi pipeline khoá có nhánh GPT — QĐ 36 cho phép LineVue).

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
- Không chạy / mở ảnh `test` trước bàn giao (QĐ 65) · không dùng kết quả bàn giao để chỉnh pipeline / ngưỡng rubric rồi chạy lại (mở lần 2 = mất giá trị) · không gộp với `gold_final` · không dùng N3 / GT3 / VALID làm bằng chứng bàn giao.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-26 | **APPROVED — QĐ 151** (Andy #1919 "đồng ý"; CONS-047 v1.0 DONE): nội dung = v0.5 + chấm lại 5 ảnh sau ≥ 1 ngày chuyển từ tuỳ chọn → **làm** |
| v0.5 | 2026-10-26 | CONS-047 GPT (2 phần, CONDITIONAL — 3 P0): **luật ghép một–một** (nháp dư = `n_fp_trung`, `n_tp` ≤ `n_vet`, ghép bằng code trên dấu của Andy) · **mẫu số tên** (`n_tp_class_evaluable`, `n_class_not_evaluable` theo lý do) · vẽ mù lưu bản mù bất biến + so lớp · định nghĩa "vẽ lại" mask / OBB + "sai nặng" → `kem` · rubric = phân loại vận hành thử nghiệm · `handover_config_manifest` khoá đủ (detector · classifier · ontology · tách cáp · SAM 3 · crop · ngưỡng · top-K · git sha) · T2b bảng **16 khối** + `blocks_with_major_defect / miss` · T4 = cấp ảnh theo nhận định Andy + bảng chéo thư mục × Andy (bỏ "P / R theo thư mục") · câu báo James EN · chấm lại 5 ảnh sau ≥ 1 ngày (tuỳ chọn) · đo thời gian chấm trên lô Stage 1 |
| v0.4 | 2026-10-26 | CONS-047 Pilot (2 vòng) + Grok — cả hai CONDITIONAL APPROVE: §1 acceptance test, không đo thời gian (lợi ích công từ EXP-058) · §2.3 **vẽ mù 10 / 50 ảnh** (P0, so trên chính 10 ảnh) · ngưỡng rubric tạm → thử trên lô Stage 1 EXP-059, khoá trước khi chạy · mục "Hạn chế" bắt buộc · §2.4 `provenance.source` = `stage2_kept` / `o5A` + trường hợp `PILOT_MANUAL` · **N3 không dùng** · sha khớp EXP-059 · §2.5 T2 số thô trước · **T2b bảng theo khối** (bắt được / một phần / không) · T4 xuống phụ lục + chú thích cố định EN · GT3 = tín hiệu · chi phí Andy 60–95 phút. Chờ GPT (nếu gửi) + Andy duyệt |
| v0.3 | 2026-10-26 | Andy #1914 "sửa ngay": **số chính = kiểm bằng mắt theo rubric đếm** (§2.3 — 6 số + cờ sót vết nặng, lớp suy tự động, ảnh không vết theo nhận định Andy) · P / R cấp ảnh theo nhãn thư mục khách **chỉ mô tả** (trái H8 nếu làm số chính) · §2.4 ngưỡng / cấu hình = cấu hình pipeline khoá, sha trước khi chạy, không chỉnh trên 50 ảnh · T1–T4 viết lại · chi phí Andy 45–75 phút. Chờ cross-check CONS-047 + Andy duyệt |
| v0.2 | 2026-10-26 | Đồng bộ FID-019 v1.0 APPROVED (QĐ 149 / 150): I-handover = `handover50_v2` chia theo khối (supersede `handover50_v1`, CA-065) · §2.2 đóng (phương án cũ dựa tiền đề sai) · bootstrap theo khối · bỏ "mỗi đơn vị ≤ 1 ảnh" (không khả thi với 4 khối anomaly) · báo riêng 1A / 1B. Chờ Andy duyệt README |
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D7; QĐ 65) — chờ Andy duyệt + chốt §2.2 |
