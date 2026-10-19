# LVL-RPT-019 — Báo cáo tổng dự án LVL đến 19/10/2026: đề bài · đã làm · số chính · pipeline một người dùng · còn thiếu · ý cần trao đổi
ID: LVL-RPT-019 | Version: v0.2 | Status: DRAFT | Date: 2026-10-19
Truy vết: SRS-P1-001…007 · SRS-CS-001…012 · SRS-ST1 / ST2 · QĐ 60 (sổ cái = [LVL-RPT-018](../LVL-RPT-018_20261018_BAN_DO_PIPELINE/README.md)) · **QĐ 61** (Word đọc được của sổ cái, có hình + ghi chú Andy; mã mới RPT-019 — #974) · Andy #972 / #1031 ("tóm tắt dự án đến nay, xem lại báo cáo tổng đã có những gì, cập nhật thêm, phần cuối ghi những ý cần trao đổi") · nguồn [3 slide James](../../source/20261009_james_slides/all.jpg) · [lời Andy 19/10](../../source/20261019_andy_auto_label_nhieu_khach.md)
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** (nắm toàn dự án, quyết việc tiếp) | Word: `LVL-RPT-019_BAO_CAO_TONG_DU_AN_v0.2.docx` — **Phần I** = báo cáo này · **Phần II** = nguyên văn RPT-004 / 011 / 012 / 014 / 015 (v0.14) / 016 / 017 kèm hình · **Phần III** = từng EXP-001 → 036 (§0 + hình chính) (sinh bởi [make_report.py](make_report.py)) | Số: V0 trừ khi ghi khác

> Báo cáo này **gom** các báo cáo tổng đã có (§1) và **cập nhật** tới 19/10. Sổ cái RPT-018 vẫn là nguồn duy nhất cho trạng thái từng bước; báo cáo này là bản đọc được, có hình, có nhận xét. Ghi chú của Andy: viết **comment trong Word** (QĐ 61 a) — cơ chế giữ comment khi sinh lại **chưa code** (§7).

## 0. Tóm tắt một trang
| Câu hỏi | Trả lời |
|---|---|
| Đề bài | 2 đề tài nối nhau (Andy #1022): **(1) Auto-label** — slide 1–2 James (cold start theo lớp → vòng gán nhãn 2 stage, model nháp riêng dự án), đã thử trên **Hydro** · **(2) LineVue** — slide 3 (thử trên dữ liệu khách thật 2.241 ảnh, Qwen tại chỗ, pipeline một người dùng). James có thể chưa rành / để Andy tự đề xuất → LVL tự xây theo chuẩn (QĐ 64) |
| Hydro (7 lớp chuyên gia) | Đủ vòng **trên thí nghiệm**: SAM 3 vẽ mask từ box chuyên gia (welded IoU 0,70) · Qwen zero-shot yếu (F1 ≤ 0,25 ở 6 / 7 lớp; welded 4B point 0,79) · **model Stage 2 riêng** box F1 có xét lớp **0,64–0,66** (3 seed, KEPT) · đủ nhãn ~200 ảnh / lớp |
| LineVue (khách, 0 lớp) | Qwen hỏi bằng chữ **gần đoán mò** (EXP-017 / 018 / 036) · **DINOv2 so với ảnh tốt** tách ảnh lỗi tốt nhất: AUROC trong lượt **0,845** (EXP-031) · chưa có lớp, chưa có Gold, **chưa đo vị trí** lỗi |
| Pipeline một người dùng | **FID-008 v1.0 APPROVED** (3 AI phản biện 2 vòng) · code `stage1.py` + `pipeline.py` (36 test) · **chạy thật trên CVAT**: p10c (3 khung) + b001 (17 khung) → nhãn đã duyệt vào kho — **vòng Stage 1 nối liền lần đầu** |
| Deploy (ADD-11a / 11b) | **11a nối liền kỹ thuật: Stage 1 xong, Stage 2 trong pipeline chưa chạy** (train + giữ model cần GPU + README EXP P12) · 11b bằng chứng model: chỉ gộp, theo lớp INSUFFICIENT (gold ít đơn vị) |
| Điểm yếu lớn nhất | **Nháp của VLM nhỏ** (Qwen 2B / 4B) — trỏ sai chỗ, SAM 3 tô cả sợi cáp; trên LineVue không tìm được lỗi khi hỏi mở |
| Việc tiếp quan trọng nhất | (1) Stage 2 trong pipeline (P12) · (2) LineVue **W6**: DINOv2 → vùng nghi → box → SAM 3 · (3) đo **công sửa nháp vs vẽ tay** (FID-006 bước 3 = KPI auto-label) |

## 1. Các báo cáo tổng đã có (rà 19/10)
| Báo cáo | Phạm vi | Bản | Trạng thái nội dung |
|---|---|---|---|
| [RPT-001](../LVL-RPT-001_20261011_PIPELINE_E2E/README.md) | lưu đồ pipeline end-to-end | v0.1 (11/10) | cũ — trước mọi thí nghiệm |
| [RPT-004](../LVL-RPT-004_20261011_LUU_DO_DU_AN/README.md) | lưu đồ dự án + dữ liệu | v0.6 (13/10) | cũ — chưa có LineVue |
| [RPT-011](../LVL-RPT-011_20261014_TONG_HOP_THU_NGHIEM_HYDRO/README.md) | **tổng hợp thí nghiệm Hydro** (Word) | v0.9 (16/10) | còn đúng phần Hydro EXP-001 → 014 |
| [RPT-015](../LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) | **Stage 0 LineVue** Qwen + SAM 3 (Word, nhiều hình) | v0.14 (17/10) | dừng 17/10 — thiếu EXP-025, 030–036, FID-012–016 |
| [RPT-017](../LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/README.md) | kiểm nhãn / ca biên LineVue | v0.3 (18/10) | còn đúng |
| [RPT-018](../LVL-RPT-018_20261018_BAN_DO_PIPELINE/README.md) | **sổ cái** — bản đồ sinh tự động (QĐ 57 / 60) | v1.1 (19/10) | cập nhật — nguồn số của báo cáo này |
→ Không có báo cáo nào phủ **cả dự án tới nay**; RPT-019 lấp chỗ đó. **Nơi tập trung (Andy #1033):** thư mục này chứa bản VI + EN và [bao_cao_tong_cu/](bao_cao_tong_cu/MANIFEST.md) — bản **chép** Word mới nhất của 8 báo cáo tổng cũ (bảng sha256, sinh bởi `gom_bao_cao_cu.py`; bản gốc giữ nguyên).

## 2. Đề bài và cách hiểu (V0 nguồn)
- **Slide 1 — Cold start:** *"first labels for a new class"*; *"Runs once per class, per project. Client data is never pooled, so every project starts here. Classes join the loop at different times."*; ô 1 *"Define class — Type, anchors, prompts"* (James **không định nghĩa** 3 mục này → OPN-09; type = box + point, anchors = ảnh mẫu là **Andy** quyết; prompts chưa ai định nghĩa — mọi câu prompt trong EXP là Claude soạn); ô 4 *"Box prompt → mask → OBB"*.
- **Slide 2 — Labeling loop:** Stage 1 VLM + SAM 3 nháp → người sửa CVAT → "đủ nhãn?" · Stage 2 *"pre-label model drafts, retrained as verified labels grow"* · *"Kept if better on the gold set"*. Từ khoá: **labels / pre-label / verified** → James mô tả **hệ thống gán nhãn tự động** (tiết kiệm công người — Andy thuật lại #1021).
- **Slide 3 — LineVue:** thử GPT ~50 ảnh (đã **đổi thành test bàn giao 50 ảnh**, QĐ 65) · Qwen tại chỗ + so box với model độc quyền · dựng pipeline một người dùng.
- **Cách nghĩ của Andy** (#1020): khách đưa dữ liệu bất kỳ, chưa biết lớp → **bước 1** tìm đúng vị trí + mask (chưa cần biết loại) · **bước 2** nhận dạng loại (contamination / deposit / corrosion…) để sửa chữa. Không mâu thuẫn slide: là **Stage 0 đứng trước ô 1** (D-06), giúp nền tảng auto-label chạy được cho khách chưa biết lớp.
![3 slide James 09/10](../../source/20261009_james_slides/all.jpg)

## 3. Hydro — đề tài auto-label (7 lớp chuyên gia, nội bộ CC BY-NC-SA 4.0)
| Bước slide | Kết quả chính (V0, từ sổ cái) | EXP |
|---|---|---|
| Gold + chia dữ liệu | gold v2 289 khung đóng băng · phép chia v3 | FID-003 / 009 |
| VLM tìm vật | Qwen zero-shot theo lớp yếu: box gộp 4B 30,5 / 2B 33,3; lỗi dài / mảnh ~0 · hỏi mở 1 lần precision 0,60–0,66 > hỏi 7 lần 0,13–0,17 | EXP-001 / 002 / 004 / 014 |
| SAM 3 mask | từ **box chuyên gia**: IoU welded 0,70 · deposit 0,62 · broken 0,61 … bent 0,36 · spaced 0,28 · **box > point** khi đưa vào SAM 3 (gold B0 0,420 vs P0 0,271) | EXP-003 / 006 / 025 |
| Good enough? (E6) | Andy YES cả 7 lớp (#336), ghi sổ | FID-005 |
| Stage 1 nháp | nháp Qwen + SAM 3 trên 20 khung DEV: **ACCEPT 0**, chủ yếu xoá nháp thừa; chỉ **welded 4B point** đáng dùng (F1 0,79) | EXP-005 / 008 / 011 |
| **Stage 2 model riêng** | RF-DETR 7 lớp: box F1 có xét lớp **0,641–0,655** (3 seed, KEPT gộp) · theo lớp welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · long scratch 0,18 · bent 0,00 | EXP-010 |
| Đủ nhãn? | gộp 7 lớp đạt 0,9 × EXP-010 ở ~200 ảnh / lớp; spaced ~100 ảnh | EXP-012 / 013 |
| Gợi ý tên lớp | ảnh mẫu (anchors) top-1 0,70 / top-3 0,90 trên vùng chuẩn · bỏ phiếu lỗi vật lý 0,6 → đúng 0,888 | EXP-034 / 035 |
![Stage 2 — F1 theo lớp (EXP-010)](../../../../experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/figs/fig1_per_class.png)
![Đường học: số ảnh / lớp → F1 (EXP-012)](../../../../experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/figs/fig1_curve_aggregate.png)
**Nhận xét:** đích của slide (model riêng dự án làm nháp tốt) **đạt trên Hydro** khi có nhãn chuyên gia; khâu yếu là **nháp zero-shot ban đầu** (Stage 1) — đúng chỗ model riêng sẽ thay.

## 4. LineVue — dữ liệu khách thật (2.230 ảnh sạch, nhãn khách cấp ảnh good / anomaly, 0 lớp)
| Hướng | Kết quả chính (V0) | EXP |
|---|---|---|
| Qwen hỏi bằng chữ (point / box, prompt khách, prompt mở) | gần đoán mò: point TPR − FPR 0,27; prompt khách Youden 0,05 / mở 0,12; **prompt theo ý Andy (tìm + gọi tên, box → SAM 3)**: báo lỗi **20 / 20** ảnh (P 0,50 · R 1,00), box ôm cả cáp (11) / bu-lông (6) | EXP-017 / 018 / **036** |
| Qwen "mắt" so với ảnh tốt (kNN) | tốt nhất tách cáp + thay nền AUROC 0,71; trong lượt 0,612 → C2 ô ×2 0,721 | EXP-021 → 024 / 030 / 032 |
| **Detector không chữ** | **DINOv2 cả khung AUROC trong lượt 0,845** · PatchCore 0,778 · AnomalyCLIP 0,757 | EXP-031 |
| Tách cáp (S0) | 882 + 572 ảnh có mask cáp | EXP-022 / 033 |
| Kiểm nhãn khách + Gold | vai trò khoá, điểm niêm phong `d1c322ab`; đợt 0 CVAT task 26 / 27 chờ Andy | EXP-033 |
| Vị trí lỗi / tên lỗi | **chưa đo** (cần vùng tham chiếu từ đợt 0) · chưa có Class Card | — |
![EXP-031: so 4 detector (AUROC trong lượt)](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/figs/e31_results.png)
![EXP-036: prompt theo ý Andy — box Qwen (vàng) + mask SAM 3 (tím) + tên](../../../../experiments/LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN/figs/exp036_20_anh.png)
**Nhận xét:** thứ tự tư duy Andy (tìm vị trí → mask → gọi tên) đúng; **công cụ bước 1 phải là detector không chữ** (DINOv2 trong vùng cáp), không phải Qwen. Gọi tên bằng ảnh mẫu + Class Card (FID-015 / 016), người duyệt. Bước nối **W6** (vùng nghi → box → SAM 3) chưa làm.

## 5. Pipeline một người dùng (P1-005 / 006) — mới 18–19/10
- **FID-008 v1.0 APPROVED** (QĐ 63): một lệnh `python -m lvl.pipeline <dự án> <bước>`, 15 bước theo slide, nhớ trạng thái **theo lớp**, dừng ở chỗ người, 3 nguồn nháp (Hydro Qwen + SAM 3 · model Stage 2 · LineVue Stage 0 — đang `blocked`), tách sự kiện thí nghiệm / pipeline / nhãn chuyên gia. Phản biện Pilot · Grok · GPT 2 vòng ([CONS-035](../../consultations/LVL-CONS-035_20261018_FID008_PIPELINE_PHAN_BIEN.md)).
- **Code:** `stage1.py` (FID-006 T1–T9) + `pipeline.py` (P1–P11) + `class_card` cổng bằng chứng — 36 test; toàn dự án **348 test xanh**.
- **Chạy thật trên CVAT (Hydro, lớp welded):**

| Lô | Khung | Kết quả |
|---|---|---|
| p10c (task 28) | 3 | khứ hồi 3 / 3 mask trùng điểm ảnh · Andy sửa 30 phút · checklist chặn đúng khi thiếu tag · 2 nhãn welded + 1 khung sạch |
| b001 (task 29) | 17 | Andy 10 phút (~35 s / khung) · **nháp 2B sai 16 / 16** (12 mask cả sợi cáp, 4 nhầm deposit / scratch) · Andy khớp chuyên gia 16 / 17 · nháp cài sai bị xoá 1 / 1 |

- **Phát hiện quan trọng:** gợi ý **điểm** cho SAM 3 + luật "chọn mask điểm cao nhất" → SAM 3 hay chọn **cả sợi cáp** (đã biết từ EXP-003 / 008: 1 điểm đúng → IoU 0,08). Slide James ghi **box → SAM 3**.

## 6. Trạng thái so với đề bài Phase 1 (slide 3)
| Yêu cầu | Trạng thái |
|---|---|
| P1-001 GPT ~50 ảnh LineVue | **đổi → test bàn giao 50 ảnh** (QĐ 65): đã chọn mù 25 good + 25 anomaly từ phần khoá `test`, chỉ chạy khi bàn giao |
| P1-002 Qwen tại chỗ | ✅ Hydro + LineVue |
| P1-003 hiệu năng tại chỗ | ⚠️ số rải rác (vd Qwen 4B ~3 s / ảnh, 3,6 GB) — bảng tổng tự động CT-036 chưa làm |
| P1-004 box Qwen vs model độc quyền | ✅ Hydro (Qwen 2B 30,6 vs GPT-6 Astra 72,1, EXP-001) |
| P1-005 pipeline một người dùng | ⚠️ FID-008 + code + Stage 1 chạy thật; Stage 2 trong pipeline chưa |
| P1-006 vòng gán nhãn lõi | ⚠️ Stage 1 nối liền (p10c / b001); train + giữ model + vòng 2 chưa |
| P1-007 hạ tầng | ✅ RTX 2060 + CVAT + run_exp + check_docs / progress + 348 test |

## 7. Việc còn thiếu (đã có kế hoạch)
1. **Stage 2 trong pipeline (P12):** `enough` → nhập nhãn chuyên gia 6 lớp (`expert_import`, Q8) → train 1 seed → `keep` → (đo thời gian) `enable` — cần README EXP P12 + GPU.
2. **Nháp tốt hơn cho Stage 1:** Qwen **4B** chạy trực tiếp · **lọc mask cả cáp** · gợi ý **box** thay điểm (theo slide) · thử "tìm rồi phân loại".
3. **LineVue W6:** DINOv2 (trong mask cáp) → vùng nghi → box → SAM 3; chấm trên polygon đợt 0 (EXP-033, chờ Andy thử task 27).
4. **FID-006 bước 3:** đo công sửa nháp vs vẽ tay — **KPI của auto-label**.
5. Class Card 7 lớp Hydro (định nghĩa, ảnh mẫu, box hay point từng lớp) · ontology `configs/ontology/` chưa tạo.
6. CT-036 bảng hiệu năng tự động · cơ chế giữ comment Word khi sinh lại RPT-019 (QĐ 61 a) · sửa `inject_errors` (box rộng hết ảnh) · push 3 commit đang chờ.

## 8. Ý cần trao đổi
### 8a. Andy quyết
| # | Vấn đề | Đề xuất Claude |
|---|---|---|
| 1 | **Định nghĩa "deploy"** và ngày mới (mốc 10:00 19/10 đã qua) | Deploy = ADD-11a đủ (thêm Stage 2 trong pipeline cho Hydro) — ước 1–2 ngày sau khi duyệt README P12 |
| 2 | Nguồn nháp Stage 1 lô tiếp: (A) Qwen 4B trực tiếp · (B) lọc mask cả cáp · (C) hỏi "có / không" trước · **box thay điểm** | **B + A + box** |
| 3 | Thí nghiệm "hỏi theo lớp" vs "tìm trước, phân loại sau" trên Hydro | Có — đo trên gold |
| 4 | Ưu tiên LineVue: W6 (vị trí lỗi) trước Class Card | W6 trước — EXP-036 cho thấy Qwen không làm bước 1 |
| 5 | Đưa FID-006 bước 3 (so A / B công sửa) **trước** deploy | Có — là bằng chứng giá trị của auto-label |
| 6 | Khung `C02_A02_frame_000354` (b001): Andy gọi welded, chuyên gia gọi deposit — sửa? | Sửa bằng lô sửa riêng (kho không ghi đè) |
| 7 | Class Card 7 lớp Hydro + ontology nháp | Làm sau P12 |
| 8 | Commit + push các thay đổi 19/10 | Andy duyệt |
### 8b. Hỏi James (email CT-034 — Andy sửa câu chữ trước khi gửi)
1. *Is the deliverable to the client **verified labels** (auto-labeling with a pre-label model), or a **defect detection / diagnosis** result?*
2. *Who defines the classes at "Define class" — the client up front, or should the system **discover and propose** defect types when the client does not know them?*
3. *"Type, anchors, prompts" — what exactly should each contain?* (OPN-09; type / anchors đã có cách hiểu của Andy)
4. *For the ~50-image test: does "detect and operate" mean image-level (defect / no defect), or location + mask + defect name?*
5. *Is the inspection region the cable only, or cable + clamp + support bar?* (EXP-036: model chọn cả bu-lông / thanh đỡ)
6. Báo James: thử GPT ~50 ảnh đã chuyển thành **test bàn giao** (QĐ 65).

## 9. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-19 | Andy #1033: bản tiếng Anh [README_EN.md](README_EN.md) → `…_v0.2_EN.docx` (dịch Phần I) + thư mục tập trung `bao_cao_tong_cu/` · Andy #1032 "chưa cập nhật các phần trước đây (RPT-015 v0.9.docx …)": Word thêm **Phần II** nguyên văn 7 báo cáo tổng cũ (README mới nhất, kèm hình) + **Phần III** mọi EXP (§0 + ≤ 3 hình); ảnh thu nhỏ `runs/rpt019_img/` |
| v0.1 | 2026-10-19 | Bản đầu — Andy #1031 (= #972, QĐ 61): rà 6 báo cáo tổng đã có, tóm tắt Hydro / LineVue / pipeline / Phase 1, ý cần trao đổi; Word có hình |
