# SRS.md — System Requirements Specification, LineVue_Label (LVL) | ISO/IEC/IEEE 29148:2018 | v0.10 DRAFT
# Version History:
# v0.10 2026-10-18  §4 ADD-11 tách ADD-11a (nối liền kỹ thuật) / ADD-11b (bằng chứng model) — Andy #985, QĐ 62, LVL-CONS-035.
# v0.9  2026-10-18  §5b thêm D-12 anchors = ảnh mẫu (Andy #849, trả lời một phần OPN-09) → LVL-FID-015.
# v0.8  2026-10-18  §5b thêm D-11 kiểm soát chất lượng nhãn cấp ảnh (DQ-001, LVL-FID-014 §11) — Andy #826 QĐ 46.
# v0.7  2026-10-17  D-10 sửa theo Andy #566 đổi ý: gold = khung lỗi + ảnh tốt người xác nhận sạch.
# v0.6  2026-10-17  §5b thêm D-10 gold chỉ gồm khung có lỗi (Andy #552).
# v0.5  2026-10-17  §5b thêm D-09 vùng kiểm tra LineVue = chỉ dây cáp (Andy #536).
# v0.4  2026-10-17  §5b thêm D-06 (Stage 0 khám phá — nguồn Andy 16 / 17-10), D-07 (quyền dataset LineVue — QĐ 36), D-08 (kế hoạch CONS-024 v0.7 duyệt, gồm baseline bất thường) — Andy #523–#527; truy vết cho LVL-FID-011.
# v0.3  2026-10-11  A1 LVL-28 — đối chiếu lại §0 với 3 ảnh slide (V0): thêm chú thích màu riêng của slide 3; bỏ phần Claude diễn giải lẫn trong §3: SRS-CS-001 bỏ "(tên lớp)", "(ảnh mẫu)" → câu hỏi OPN-09; SRS-P1-004 bỏ "trên cùng ảnh" (đã ở ADD-10); SRS-P1-006 bỏ "(cold start → Stage 1 → Stage 2)" (đã ở ADD-11).
# v0.2  2026-10-11  Thuần đề bài James: §3 chỉ còn yêu cầu có trên 3 slide; quyết định / diễn giải của Andy tách sang §5b (không phải đề bài); tiêu chí nghiệm thu (Claude suy ra từ slide 3) → §4 ADD-09…11; ADD-01 (lời Andy) → §5b D-04; SRS-P1-003 bỏ chữ "bộ nhớ"; bỏ BO-08, SRS-P1-008 — Andy: "đúng theo đề bài gốc của jame … các file khác là do andy tự đọc và diễn giải có thể chưa hoàn hảo" → "ok".
# v0.1  2026-10-11  Viết mới từ đầu, chỉ từ 3 slide James 09/10 — Andy: "làm lại từ đầu xoá hết những phần của claude từ auto lable thiết kế trên dự án này. Làm mới hoàn toàn để không bị nhiễm confused sau này" · "tôi cần làm lại sạch từ đầu theo như hiểu biết của claude mới nhất này". Bản cũ (v1.0–v2.0, dựng từ phân tích của dự án cũ) đã bỏ — còn trong git `3947906` (CA-004).
# Trạng thái: DRAFT — chờ Andy duyệt. Duyệt file này = được viết FID.
# Chuẩn tham chiếu: ISO/IEC/IEEE 29148 (yêu cầu + truy vết) — khung, không xin chứng nhận.
# Kiến trúc (THẾ NÀO): SOFTWARE_ARCHITECTURE.md
# ============================================================================

## 0. NGUỒN — mọi yêu cầu phải truy về một ô slide
| Mã | Nguồn | Vai trò |
|---|---|---|
| **SL1 · SL2 · SL3** | 3 slide James 09/10 — trích từ buổi họp với trưởng dự án ([all.jpg](../records/source/20261009_james_slides/all.jpg); từng slide `1.jpg`, `2.jpg`, `3.jpg`) | **ĐỀ BÀI — nguồn yêu cầu duy nhất** (§1–§3, §5) |
| A | Lời Andy (chủ dự án), nguyên văn: [20261011_andy_yeu_cau.md](../records/source/20261011_andy_yeu_cau.md) | **không phải đề bài** — quyết định / diễn giải của Andy, chỉ ở §5b |
| AD | Mô tả của Andy (`docs/records/source/PIPELINE LINEVUE.md`) | **không phải đề bài** — chỉ tham khảo; Andy: "andy mô tả theo hiểu biết co thể sai … hãy bám vào đề bài mới" |
| V3 | Claude đề xuất / suy ra | **không phải yêu cầu**; chỉ ở §4, Andy duyệt từng dòng |
**Luật (Andy 2026-10-11):** *"tất cả phải dựa vào đây `D:\LineVue_Label\docs\records\source`" — "ngay từ lúc này"*; *"đúng theo đề bài gốc của jame … các file khác là do andy tự đọc và diễn giải có thể chưa hoàn hảo"*. → §1–§3 và §5 **chỉ** từ 3 slide; lời Andy ở §5b; suy ra của Claude ở §4.

**Mã ô slide** (đọc trực tiếp ảnh, 2026-10-11):
| Ô | Nguyên văn trên slide |
|---|---|
| SL1 — *"Cold start: first labels for a new class"* | |
| SL1-1 | **1 · Define class** — *Type, anchors, prompts* |
| SL1-2 | **2 · Build gold set** — *People label a small set; it is never trained on* |
| SL1-3 | **3 · VLM finds items** — *Boxes or points. Qwen locally; GPT only if data is public* |
| SL1-4 | **4 · SAM 3 makes masks** — *Box prompt → mask → OBB* |
| SL1-5 | **5 · Good enough?** (quyết định) — *Score the drafts on the gold set* |
| SL1-Y | **YES · VLM + SAM 3 draft** — *In Stage 1: people check and adjust* → *Go to labeling loop, Stage 1, next slide* |
| SL1-N | **NO · People label** — *Stage 1 starts from scratch in CVAT* |
| SL1-a | *Runs once per class, per project. Client data is never pooled, so every project starts here. Classes join the loop at different times.* |
| SL1-b | *Gold set scores every model, now and later. It is never used for training.* |
| SL2 — *"Labeling loop in two stages"* | |
| SL2-1 | **STAGE 1 · No pre-label model yet**: *VLM + SAM 3 draft (or people label from scratch, if cold start failed)* |
| SL2-1a | **Next batch** — *Of client images* |
| SL2-1b | **VLM finds items** — *Qwen local; GPT if public* |
| SL2-1c | **SAM 3 masks** — *Box → mask → OBB* |
| SL2-1d | **People verify** — *Fix drafts in CVAT; labels saved* |
| SL2-1e | **Enough labels to train?** (quyết định) — *e.g. [ ] images* · NO → *next batch, repeat Stage 1* · YES → Stage 2 |
| SL2-2 | **STAGE 2 · The pre-label model drafts, and is retrained as verified labels grow** |
| SL2-2a | **Train model v1** — *On all verified labels* |
| SL2-2b | **Model drafts** — *Pre-label model: boxes and masks* |
| SL2-2c | **People verify** — *Fix drafts in CVAT; labels saved* |
| SL2-2d | **Retrain due?** (quyết định) — *N new labels since last train* · NO → *next batch, repeat Stage 2* |
| SL2-2e | **YES · Retrain** — *Kept if better on the gold set* |
| SL3 — *"Action Items & Next Steps"* | |
| SL3-1 | **1 · LineVue GPT Test** — *Testing visual recognition capabilities on specialized dataset*: *Test with LineVue data* · *Small initial sample set (~50 images)* · *Visual inspection of output quality & results* |
| SL3-2 | **2 · Open Source Models** — *Evaluating local open-source VLM alternatives*: *Focus on Qwen model family* · *Benchmark local execution performance* · *Compare bounding box accuracy against proprietary models* |
| SL3-3 | **3 · Pipeline Build** — *Constructing initial end-to-end user workflow*: *Start building single-user pipeline version* · *Establish core auto-labeling loop integration* · *Prepare base infrastructure for Phase 1 testing* |
Chú thích màu trên slide 1–2: vàng = VLM · xanh dương = segmentation · cam = người · xanh lá = training · nét đứt = quyết định. Slide 3: *"yellow = VLM / GPT · blue = open-source models · orange = pipeline implementation"*.

## 1. VẤN ĐỀ (TẠI SAO)
Mỗi dự án (khách) đến với **lớp lỗi mới cần nhãn đầu tiên** (SL1). **Dữ liệu khách không bao giờ gộp**, nên **mọi dự án đều bắt đầu từ cold start**, và các lớp vào vòng ở các thời điểm khác nhau (SL1-a).
Cách làm theo slide: **VLM tìm vật + SAM 3 tạo mask** làm nháp, **người sửa trong CVAT**, một **gold set** nhỏ do người gán chấm mọi model (SL1); khi đủ nhãn đã duyệt thì **train model pre-label riêng của dự án**, và train lại khi nhãn duyệt tăng, chỉ giữ model mới nếu tốt hơn trên gold set (SL2).
**Việc trước mắt (Phase 1, SL3):** thử GPT trên dữ liệu LineVue · đánh giá VLM mở họ Qwen chạy tại chỗ · dựng pipeline một người dùng.
*(Dữ liệu thử khi chưa có dữ liệu LineVue: quyết định của Andy — §5b D-01, không phải đề bài.)*

## 2. MỤC TIÊU + NGHIỆM THU
| ID | Mục tiêu | Nguồn |
|---|---|---|
| BO-01 | Tạo **nhãn đầu tiên cho một lớp mới** bằng VLM + SAM 3 | SL1 |
| BO-02 | **Người sửa nháp** trong CVAT thay vì vẽ từ đầu | SL1-Y, SL2-1d, SL2-2c |
| BO-03 | **Gold set** chấm mọi model, bây giờ và sau này; **không bao giờ train** | SL1-2, SL1-b |
| BO-04 | **Model pre-label riêng của dự án**, train lại khi nhãn duyệt tăng, **chỉ giữ khi tốt hơn trên gold set** | SL2-2 |
| BO-05 | **Dữ liệu khách không gộp**; GPT **chỉ** khi dữ liệu công khai | SL1-a, SL1-3, SL2-1b |
| BO-06 | Đánh giá **VLM mở họ Qwen chạy tại chỗ** so với model độc quyền | SL3-2 |
| BO-07 | **Pipeline một người dùng** với vòng gán nhãn lõi cho Phase 1 | SL3-3 |
*(BO-01…07 là Claude gom các ô slide thành mục tiêu — mỗi dòng ghi ô nguồn. Slide không ghi tiêu chí nghiệm thu; đề xuất của Claude ở §4 ADD-09…11.)*

## 3. YÊU CẦU (CÁI GÌ) + TRUY VẾT
Mỗi dòng truy về **một ô slide** (§0). Khi một FID làm xong yêu cầu: sửa cột FID + Trạng thái ngay tại đây.

### CS — Cold start cho một lớp mới (SL1)
| ID | Yêu cầu | Ô slide | BO | Ưu tiên | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-CS-001 | Mỗi lớp SHALL được khai bằng **type**, **anchors**, **prompts** (nghĩa từng mục → OPN-09) | SL1-1 | BO-01 | Must | — | chưa làm |
| SRS-CS-002 | Mỗi lớp SHALL có **gold set nhỏ do người gán** | SL1-2 | BO-03 | Must | — | chưa làm |
| SRS-CS-003 | Gold set SHALL NOT được dùng để train, ở bất kỳ bước nào | SL1-2, SL1-b | BO-03 | Must | — | chưa làm |
| SRS-CS-004 | Gold set SHALL được dùng để chấm **mọi model**, bây giờ và sau này | SL1-b | BO-03 | Must | — | chưa làm |
| SRS-CS-005 | VLM SHALL tìm vật trên ảnh, trả **box hoặc điểm** | SL1-3 | BO-01 | Must | — | chưa làm |
| SRS-CS-006 | VLM SHALL chạy **Qwen tại chỗ**; **GPT chỉ khi dữ liệu công khai** | SL1-3 | BO-05 | Must | — | chưa làm |
| SRS-CS-007 | **SAM 3** SHALL tạo **mask từ box prompt**; **OBB** suy ra từ mask | SL1-4 | BO-01 | Must | — | chưa làm |
| SRS-CS-008 | Bản nháp (VLM + SAM 3) SHALL được **chấm trên gold set** để quyết "good enough?" | SL1-5 | BO-01, BO-03 | Must | — | chưa làm |
| SRS-CS-009 | Good enough = YES → lớp vào **Stage 1** với nháp VLM + SAM 3, người kiểm và sửa | SL1-Y | BO-02 | Must | — | chưa làm |
| SRS-CS-010 | Good enough = NO → **Stage 1 bắt đầu bằng người gán từ đầu trong CVAT** | SL1-N | BO-02 | Must | — | chưa làm |
| SRS-CS-011 | Cold start SHALL chạy **một lần cho mỗi lớp, mỗi dự án**; lớp vào vòng ở **thời điểm khác nhau** | SL1-a | BO-01 | Must | — | chưa làm |
| SRS-CS-012 | Dữ liệu khách SHALL NOT gộp giữa các dự án; **mỗi dự án bắt đầu từ cold start** | SL1-a | BO-05 | Must | — | chưa làm |

### ST1 — Stage 1: chưa có model pre-label (SL2 trên)
| ID | Yêu cầu | Ô slide | BO | Ưu tiên | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-ST1-001 | Stage 1 SHALL xử lý **từng lô ảnh mới** của khách | SL2-1a | BO-02 | Must | — | chưa làm |
| SRS-ST1-002 | Mỗi lô: **VLM tìm vật** (Qwen tại chỗ; GPT nếu công khai) | SL2-1b | BO-01, BO-05 | Must | — | chưa làm |
| SRS-ST1-003 | Mỗi lô: **SAM 3** tạo mask (box → mask → OBB) | SL2-1c | BO-01 | Must | — | chưa làm |
| SRS-ST1-004 | **Người sửa nháp trong CVAT**; nhãn đã sửa SHALL được lưu | SL2-1d | BO-02 | Must | — | chưa làm |
| SRS-ST1-005 | Sau mỗi lô SHALL quyết **"đủ nhãn để train?"** theo một **số ảnh** (slide để trống *"e.g. [ ] images"* → OPN-02) | SL2-1e | BO-04 | Must | — | chưa làm |
| SRS-ST1-006 | Chưa đủ → **lô tiếp, lặp Stage 1**; đủ → sang **Stage 2** | SL2-1e | BO-04 | Must | — | chưa làm |
| SRS-ST1-007 | Khi cold start thất bại, Stage 1 = **người gán từ đầu** (không có nháp VLM + SAM 3) | SL2-1, SL1-N | BO-02 | Must | — | chưa làm |

### ST2 — Stage 2: model pre-label riêng của dự án (SL2 dưới)
| ID | Yêu cầu | Ô slide | BO | Ưu tiên | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-ST2-001 | SHALL **train model v1 trên mọi nhãn đã duyệt** | SL2-2a | BO-04 | Must | — | chưa làm |
| SRS-ST2-002 | Model pre-label SHALL **nháp cả box và mask** | SL2-2b | BO-04 | Must | — | chưa làm |
| SRS-ST2-003 | **Người sửa nháp trong CVAT**; nhãn SHALL được lưu | SL2-2c | BO-02 | Must | — | chưa làm |
| SRS-ST2-004 | **Train lại đến hạn** khi có **N nhãn mới** kể từ lần train trước (N → OPN-03) | SL2-2d | BO-04 | Must | — | chưa làm |
| SRS-ST2-005 | Model train lại SHALL **chỉ được giữ nếu tốt hơn trên gold set** | SL2-2e | BO-03, BO-04 | Must | — | chưa làm |
| SRS-ST2-006 | Chưa đến hạn → **lô tiếp, lặp Stage 2** | SL2-2d | BO-04 | Must | — | chưa làm |

### P1 — Việc Phase 1 (SL3)
| ID | Yêu cầu | Ô slide | BO | Ưu tiên | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-P1-001 | SHALL thử **GPT** trên **dữ liệu LineVue**, mẫu nhỏ **~50 ảnh**, **kiểm bằng mắt** chất lượng kết quả | SL3-1 | BO-01 | Must | — | **ĐỔI → test bàn giao 50 ảnh — QĐ 65** (Andy #1025, 2026-10-19): không thử GPT lúc xây dựng (QĐ 59 / 64); 50 ảnh LineVue chọn mù từ phần khoá, chỉ chạy **khi bàn giao**, kiểm bằng mắt + số cấp ảnh · **QĐ 66** (Andy #1037 / #1054, 2026-10-19): mở lại thử GPT lúc xây dựng = LVL-EXP-037 (50 ảnh `train_dev` + Hydro DEV20); 50 ảnh bàn giao giữ |
| SRS-P1-002 | SHALL đánh giá **VLM mở họ Qwen** chạy **tại chỗ** | SL3-2 | BO-06 | Must | — | chưa làm |
| SRS-P1-003 | SHALL **đo hiệu năng thực thi tại chỗ** (*benchmark local execution performance*) | SL3-2 | BO-06 | Must | — | chưa làm |
| SRS-P1-004 | SHALL **so độ chính xác bounding box** của Qwen với **model độc quyền** | SL3-2 | BO-06 | Must | — | chưa làm |
| SRS-P1-005 | SHALL dựng **pipeline một người dùng** | SL3-3 | BO-07 | Must | — | chưa làm |
| SRS-P1-006 | Pipeline SHALL **tích hợp vòng gán nhãn lõi** (*core auto-labeling loop integration*) | SL3-3 | BO-07 | Must | — | chưa làm |
| SRS-P1-007 | SHALL chuẩn bị **hạ tầng nền cho thử nghiệm Phase 1** | SL3-3 | BO-07 | Must | — | chưa làm |

## 4. ĐỀ XUẤT BỔ SUNG — KHÔNG CÓ TRÊN SLIDE (Andy chọn từng dòng; chưa phải yêu cầu)
| ID | Đề xuất | Vì sao | Nguồn | Andy |
|---|---|---|---|---|
| ADD-02 | **Hồ sơ mỗi lượt chạy** (đầu vào, phiên bản, hash, seed) để tái lập | so model "tốt hơn trên gold" (SL2-2e) cần biết chính xác đã chạy gì | V3 (AIMS_MANUAL §13.1) | ? |
| ADD-03 | Ghi **licence** mọi trọng số / dataset trước khi dùng | giao nhãn / model cho khách | V3 (AIMS_MANUAL L4) | ? |
| ADD-04 | Ghi **chi phí** mỗi lượt chạy (API GPT, GPU, thời gian) | so GPT với Qwen tại chỗ (SL3-2) | V3 | ? |
| ADD-05 | Tách gold làm hai: một phần cho quyết định "good enough?" / giữ model, một phần chỉ đọc lúc bàn giao | "kept if better on the gold set" lặp nhiều vòng thì gold dần thành tập chọn, điểm lạc quan | V3 | ✓ Andy 2026-10-11 (quyết định 20 / D1, LVL-CONS-012) |
| ADD-06 | Mỗi nhãn ghi **nguồn** (người / model nào, lúc nào) | phân biệt nhãn người duyệt với nháp máy khi train (SL2-2a "verified labels") | V3 | ? |
| ADD-07 | Xuất nhãn đã duyệt ra định dạng chuẩn (vd COCO: box + mask + OBB) | dùng nhãn ngoài pipeline | V3 | ? |
| ADD-08 | Chạy được trên máy hiện có: Windows 11 + RTX 2060 6 GB | ràng buộc phần cứng Phase 1 | V0 (`nvidia-smi` 2026-10-11) | ? |
| ADD-09 | Nghiệm thu SRS-P1-001: GPT chạy trên ~50 ảnh, kết quả được xem bằng mắt **và ghi lại** (ảnh + nhận xét) | slide không ghi tiêu chí nghiệm thu | V3 (suy từ SL3-1) | ? |
| ADD-10 | Nghiệm thu SRS-P1-002…004: có số đo thực thi tại chỗ (vd thời gian / ảnh, bộ nhớ GPU) và độ chính xác bounding box của Qwen so với model độc quyền **trên cùng ảnh** | như trên | V3 (suy từ SL3-2) | ? |
| ADD-11 | Nghiệm thu SRS-P1-005…007: pipeline một người dùng chạy trọn cold start → Stage 1 → Stage 2 cho **ít nhất 1 lớp** — **tách thành ADD-11a / 11b** (QĐ 62, CONS-035 GPT P0: "pipeline nối liền" ≠ "model hiệu quả") | như trên | V3 (suy từ SL3-3) | ✓ tách — Andy #985 |
| ADD-11a | **Nối liền kỹ thuật:** ≥ 1 lớp đi hết các bước lệnh FID-008 (lô → nháp → CVAT → nhãn đã duyệt → "đủ nhãn?" → train → đánh giá → ghi quyết định), mọi chuyển trạng thái có trong sổ + truy vết; **không** kết luận về chất lượng model / lợi ích nháp | SL3-3 "single-user pipeline", "core auto-labeling loop integration" | V3 | ✓ Andy #985 |
| ADD-11b | **Bằng chứng model:** quyết định giữ / bỏ model (ô 16) dựa trên gold decision **đủ đơn vị** (≥ 5 đơn vị / lớp để kết luận theo lớp; ít hơn → chỉ báo gộp, ghi INSUFFICIENT) + ghi rõ chưa so A / B nháp vs gán từ đầu nếu chưa đo | SL2-2e "Kept if better on the gold set" | V3 | ✓ Andy #985 |
(ADD-01 chuyển sang §5b D-04 vì là lời Andy, không phải đề xuất của Claude; số ADD-01 không dùng lại.)

## 5. RÀNG BUỘC
| Loại | Ràng buộc | Nguồn |
|---|---|---|
| Phạm vi Phase 1 | Một người dùng (Andy) | SL3-3 |
| Model | Qwen chạy tại chỗ; GPT chỉ cho dữ liệu công khai | SL1-3, SL2-1b |
| Dữ liệu | Dữ liệu khách không gộp giữa dự án | SL1-a |
| Công cụ người duyệt | CVAT | SL1-N, SL2-1d, SL2-2c |
**Ngoài phạm vi:** mọi thứ không có trên 3 slide, cho tới khi Andy / James yêu cầu (quyết định của Andy ở §5b; đề xuất của Claude ở §4).

## 5b. QUYẾT ĐỊNH CỦA CHỦ DỰ ÁN — KHÔNG PHẢI ĐỀ BÀI JAMES
Nguồn: lời Andy nguyên văn [20261011_andy_yeu_cau.md](../records/source/20261011_andy_yeu_cau.md). Andy: *"các file khác là do andy tự đọc và diễn giải có thể chưa hoàn hảo"* → các dòng dưới **không phải yêu cầu của James**; là cách Andy cho làm trong khi chờ James trả lời, có thể đổi.
| ID | Quyết định | Andy (nguyên văn, rút) |
|---|---|---|
| D-01 | **Dữ liệu thử:** chưa có dữ liệu LineVue → dùng Hydro hoặc dataset cùng loại cáp khác; Hydro chỉ làm dataset thử / tham khảo khi chưa có dữ liệu LineVue · **ĐỔI — QĐ 161 / 162 (Andy #2058, 2026-10-27, [nguyên văn](../records/source/20261027_andy_hydro_kinectrics_giay_phep_day_nen_camera.md)):** Kinectrics có giấy phép → **toàn bộ Hydro làm nền huấn luyện + kết hợp LineVue**; model phải phát hiện trên mọi đường kính dây (phương án: LVL-RPT-036 v0.2; dòng SRS mới chờ Andy duyệt) | "chỉ làm dataset thử khi chưa có dữ liệu LineVue" · "có thể copy từ hydro dataset hoặc cần thì lấy dataset mới cùng loại cable" · #2058 "toàn bộ dataset của hydro làm nền huấn luyện" / "kinetric có giấy phép không lo" |
| D-02 | **Code viết mới trong LVL**, không dùng lại code dự án cũ | "làm mới vì model khác như qwen families" |
| D-03 | Thử trên **nhiều model** và **dataset tổng quát khác, khó hơn** | "theo yêu cầu mới thử nghiệm trên các model và yêu cầu datset tổng quát khác khó hơn" |
| D-04 | **Đơn vị độc lập** để chia gold / lô / train: hỏi khách (OPN-06); khách không trả lời → **mức chặt nhất dữ liệu cho phép** (lượt chụp / tệp video → cụm ảnh gần trùng); không chia theo ảnh lẻ khi ảnh từ video | "Đơn vị độc lập của khách thật phải hỏi khách … nếu khách không trả lời thì dùng mức chặt nhất dữ liệu cho phép" |
| D-05 | Ngưỡng Stage 1 "đủ nhãn để train": **Claude khảo sát + đề xuất** (OPN-02) | "stage 1 claude khải sát và đề xuất" |
| D-06 | **Stage 0 khám phá** (trước SL1-1, cho khách chưa có lớp): VLM tìm lỗi **không chia lớp**, đặt tên, thống kê tên gần nghĩa → **đề xuất** lớp; **người review và quyết định**, máy không tự quyết; lặp mỗi lô. Nguồn: [20261016_andy_khong_lop.md](../records/source/20261016_andy_khong_lop.md), [20261017_andy_stage0_kham_pha.md](../records/source/20261017_andy_stage0_kham_pha.md) | "hệ thống phải tự nhận dạng và dề xuất defect theo thời gian … đề xuất cho review quyết định … chứ khg quyết định" |
| D-07 | **Quyền dataset LineVue** (QĐ 36): được train / fit, dev, test; được gửi AI ngoài (GPT…) và lên GitHub; ảnh vẫn ngoài git, chỉ commit thẻ DS + sha256. Với LineVue, điều kiện "GPT chỉ khi dữ liệu công khai" (SRS-CS-006) coi như thoả do chủ dữ liệu cho phép. Nguồn: [20261017_andy_quyen_du_lieu_linevue.md](../records/source/20261017_andy_quyen_du_lieu_linevue.md) | "được toàn quyền dùng data này. kể cả đưa ra ngoài" · "được phép lên gpt git hub..." |
| D-08 | **Kế hoạch sau tư vấn LVL-CONS-024 v0.7** (§3.1, 17 dòng + thứ tự 8 bước) được duyệt làm **khung nghiên cứu**: gồm baseline **phát hiện bất thường học trên ảnh `good`** (ngoài slide James) so với Qwen point; mỗi dòng vẫn là giả thuyết, chạy qua FID / EXP. Nguồn: [20261017_andy_duyet_ke_hoach.md](../records/source/20261017_andy_duyet_ke_hoach.md) | "đồng ý all" · "approve cho kế hoạch chạy" · "viết fid nhanh" |
| D-09 | **Vùng kiểm tra LineVue = chỉ dây cáp** (không gồm kẹp, thanh đỡ, nền). Lỗi ngoài cáp không phải đối tượng gán nhãn; crop / ROI quanh cáp là hợp lệ. Nguồn: [20261017_andy_vung_kiem_tra.md](../records/source/20261017_andy_vung_kiem_tra.md) | "chỉ cáp cable only" |
| D-12 | **Anchors = ảnh mẫu của lớp** (trả lời OPN-09 phần anchors — Andy, chưa phải James): mỗi lớp khai một bộ ảnh mẫu (vùng lỗi điển hình, kèm mẫu âm khó — PA-015 "3–5 dương / 1–3 âm khó từ TRAIN"); dùng để **gợi ý nhãn lớp** cho người duyệt ([LVL-FID-015](../features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md)); đổi anchors = `definition_version` + 1 (FID-002). Nguồn: [20261018_andy_anchors_goi_y_nhan.md](../records/source/20261018_andy_anchors_goi_y_nhan.md) | "SRS OPN-09 ảnh mẫu đã có rồi . viết ngay" |
| D-11 | **Kiểm soát chất lượng nhãn cấp ảnh (DQ-001)** — 7 điều ở [LVL-FID-014 §11](../features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md): bảo toàn nhãn gốc + quyết định audit có phiên bản; ≥ 2 phương pháp **khác cơ chế** chỉ **hỗ trợ ưu tiên** người xem, không tự đổi nhãn; người quyết Keep / Move / Uncertain theo rubric có phiên bản; tách mẫu ngẫu nhiên / mẫu ưu tiên / tập ca biên; Gold cấp ảnh lấy theo thiết kế xác suất đã khoá, tách khỏi bộ nhớ / train / chọn cấu hình; bảo vệ tập đánh giá khoá bằng vai trò dữ liệu; tập ca biên lưu riêng. Nguồn: [20261018_andy_kiem_nhan_gold_ca_bien.md](../records/source/20261018_andy_kiem_nhan_gold_ca_bien.md), [20261018_andy_gold_quy_trinh.md](../records/source/20261018_andy_gold_quy_trinh.md) (QĐ 43, 45, 46) | "tập anamally và good có thể lẫn một số hình vào nhau … human verify chuyển qua good, ngược lại qua anomally" · "OK CHỐT" |
| D-10 | **Gold (validation): phần chính là khung có lỗi; kèm nhóm nhỏ ảnh tốt người xác nhận sạch (không vẽ) để đo báo nhầm** — dữ liệu khách thật chưa có box / khung chuyên gia (FID-003 v2.2). Lịch sử: #552 "good không cần" → #566 đổi ý. Nguồn: [20261017_andy_gold_chi_loi.md](../records/source/20261017_andy_gold_chi_loi.md) | "validation gold thì phải có lỗi mới làm mẫu" · "phần này andy đã đổi ý. data hiện nay là thật và chưa có box hay frame từ chuyên gia" |

## 6. RỦI RO
| ID | Rủi ro | Mức | Kiểm soát |
|---|---|---|---|
| R-01 | Thiết kế bị nhiễm dự án cũ (đã xảy ra — CA-004) | Cao | mọi yêu cầu truy về ô slide (§0); phần ngoài slide chỉ vào qua §4 khi Andy duyệt |
| R-02 | Chưa có dữ liệu LineVue (SRS-P1-001 cần dữ liệu LineVue) → kết quả trên dataset thay thế không đại diện | Cao | ghi rõ dataset trong mọi kết quả; dataset thay thế theo §5b D-01, D-03 |
| R-03 | VLM nhỏ chạy được tại chỗ có thể yếu | Trung bình | đo trước (SRS-P1-003 / 004) |
| R-04 | Model mới kém hơn ghi đè model đang dùng | Cao | chỉ giữ khi tốt hơn trên gold set (SRS-ST2-005) |
| R-05 | Dữ liệu khách lẫn giữa dự án | Cao | không gộp (SRS-CS-012); dữ liệu ngoài git trong `data/` |

## 7. CÂU HỎI MỞ (không chặn việc duyệt)
| ID | Câu hỏi | Ai |
|---|---|---|
| OPN-01 | LineVue là gì (dữ liệu / sản phẩm, ngành)? Dữ liệu có được gửi cloud (quyết GPT dùng được không)? | James |
| OPN-02 | Stage 1 "đủ nhãn để train" = bao nhiêu ảnh (slide *"e.g. [ ] images"* để trống)? | James — trong lúc chờ: Claude khảo sát + đề xuất (§5b D-05) |
| OPN-03 | "N new labels since last train" — N bao nhiêu? | James / đo |
| OPN-04 | "Good enough?" chấm thế nào, ngưỡng nào? | James / khách |
| OPN-05 | Gold set cỡ bao nhiêu, ai gán? | James / khách |
| OPN-06 | Khách có đơn vị độc lập (mã lỗi, số serial, vị trí; ảnh từ video hay chụp rời) không? Không có thì chia gold / train / lô theo gì? | James / khách |
| OPN-07 | Hạn Phase 1, ngân sách GPT / GPU? | Andy / James |
| OPN-08 | OBB có là đầu ra bắt buộc không (slide có *"mask → OBB"*)? | James |
| OPN-09 | *Define class — "Type, anchors, prompts"*: mỗi mục cụ thể là gì (vd anchors = ảnh mẫu? prompts = câu lệnh cho VLM? type = tên lớp hay loại hình học?) — **một phần đã trả lời bởi Andy:** type = box + point (FID-002 v1.1, #268 / #273); **anchors = ảnh mẫu** (§5b D-12, #849); prompts vẫn chờ James | James |

*SRS v0.3 DRAFT | ISO/IEC/IEEE 29148:2018 | LineVue_Label | 2026-10-11 — viết từ 3 slide James 09/10*
