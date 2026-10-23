# LVL-CONS-039 — LineVue: cải thiện thuật toán / pipeline tìm vết tại chỗ trước, hay dựng thước đo độc lập trước? — báo cáo kết quả đã làm + tranh luận Andy ↔ Claude, xin tư vấn đi tiếp
ID: LVL-CONS-039 | Version: v0.6 | Status: DRAFT | Date: 2026-10-22
Liên quan: [EXP-041](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4c–§4d ([ladder.md](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/results/ladder.md), [screen.md](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/results/screen.md)) · [EXP-038](../../../experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md) (gold v1) · [EXP-037](../../../experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/README.md) · [EXP-031](../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) · [FID-008](../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.2 §3.10 · [CONS-037](LVL-CONS-037_20261020_EXP041_KE_HOACH_CHAY_LAI.md) · [RPT-023](../reports/LVL-RPT-023_20261022_REVIEW_REPO_NHOM_CV_AUTO_LABELING/README.md) §5 (SAM 3 cắt ô vuông) · CT-053 · Andy #1409–#1411
Nguồn được hỏi: (Andy gửi) **GPT · Grok · Pilot** — nguyên văn lưu ở `LVL-CONS-039/` (không sửa). Mã CONS-038 đã dành cho phản biện GPT trong `Andy_Note/GPT.md` (CT-054).

<!-- Andy #1411 (2026-10-22): "báo cáo các kết quả tư vấn về việc cải thiện model cho linevue. Thước đo cũng quan trọng nhưng phải tìm
     biện pháp thuật toán và pipeline về model trước khi làm thước đo. ... báo cáo kết quả những gì đã làm và nhận định so sánh hiện nay
     thế nào. ý kiến phản biện andy và claude đang tranh luận. cần tư vấn lại đi tiếp. đính kèm số liệu thử nghiệm".
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ — không tên tệp, không mã nội bộ). Dữ liệu: LineVue được phép gửi AI ngoài (QĐ 36);
     chỉ số tổng hợp, không ảnh. Đính kèm tuỳ chọn: §1.9 đã chứa đủ số; muốn gửi thêm bảng gốc → screen.md / ladder.md.
     Số trong §1: V0 = đọc từ tệp kết quả trong phiên 2026-10-22 (EXP-041 README §4c–§4d, screen.md, EXP-031 / 037 / 038, gold v1
     provenance); V2 = số Hydro RF-DETR lấy từ email 05/10 (chưa chạy lại); số của thành viên nhóm (SAM 3 fine-tune, GDINO / OWLv2) = V2. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi cần gì từ bạn
Chúng tôi đang làm công cụ **gán nhãn bán tự động** cho ảnh kiểm tra cáp điện của một khách hàng (gọi là LineVue). Sau khoảng 40 thí nghiệm, **mô hình tìm vết chạy tại chỗ (local) vẫn kém xa GPT**, và hai người trong dự án (chủ dự án — Andy, và trợ lý AI — Claude) đang **bất đồng** về việc nên làm gì tiếp. Xin bạn:
1. **Đọc kết quả §1.3–§1.6 và nhận định** tình hình hiện nay: cái gì đã chứng minh, cái gì chưa, số nào đáng tin.
2. **Phản biện cả hai lập trường §1.7** (Andy và Claude) — đồng ý / sửa / bỏ từng ý, kèm lý do. Không cần chọn phe; nếu cả hai sai, nói rõ.
3. **Trả lời các câu §1.8**, mỗi câu ghi **mức chắc chắn** (cao / vừa / thấp); nếu dẫn nguồn (bài báo / repo / tài liệu) thì ghi **năm + link**, đừng dẫn nguồn không chắc có thật; tách rõ "ý kiến" với "có nguồn".
4. **Đề xuất lộ trình 2–3 tuần** (≤ 1 trang): bước, tiêu chí đạt chốt trước, phép đo, cái gì làm song song.
5. **Chỉ ra chỗ chúng tôi có thể sai** — trong số liệu, cách đo, hay cách suy luận.

### 1.1 Bài toán và ràng buộc
- Ảnh: khung 1920 × 1080 trích từ video quay dọc **sợi cáp điện xoắn**; cáp chiếm một dải hẹp, phần còn lại là nền (đất, kẹp, giá đỡ). Vết lỗi thường **nhỏ** (cạnh ngắn trung vị ~42–44 px), **mảnh**, **mờ**.
- Khách chỉ có nhãn **cấp ảnh** (good / anomaly), **không** có box / mask từng vết, **không** có định nghĩa lớp lỗi riêng. Chúng tôi dùng tạm 7 lớp của một dataset công khai cáp điện (bent / broken / crushed / deposit / long scratch / spaced strand / welded) + "other".
- Vòng làm việc theo sơ đồ trưởng dự án: **Stage 1** — mô hình tìm vết → SAM 3 vẽ mask → **một người** (chủ dự án, **không phải chuyên gia** cáp) sửa trong CVAT → nhãn đã duyệt; **Stage 2** — train **mô hình pre-label riêng của dự án** (RF-DETR / YOLO…) trên nhãn đã duyệt, chỉ giữ khi tốt hơn trên tập chấm.
- Phần cứng: **1 GPU 6 GB** (RTX 2060). Ảnh LineVue **được phép** gửi API ngoài (GPT) trong giai đoạn thử; khách sau này có thể **không** cho → cần đường **local**.
- Thước đo hiện dùng cho Stage 1 = **"tìm vùng"**: P / R / F1 **không xét lớp**, ghép 1-1 (Hungarian) theo IoU box ≥ 0,3, KTC 95 % bootstrap theo đơn vị vật lý. Cổng chốt trước để cho nháp vào CVAT: **P ≥ 0,5 và R ≥ 0,3**.

### 1.2 Tập chấm hiện có ("gold v1") và điểm yếu của nó
- 50 ảnh LineVue (45 có lỗi, 5 Good), **188 vết** (crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded 3).
- Cách dựng: nhiều nguồn máy đưa **438 ứng viên** → người duyệt giữ / sửa / xoá trong 2 vòng CVAT → đóng băng.
- **Nguồn của 188 vết:** **126 chỉ từ bản đồ bất thường** (DINOv2 / PatchCore / AnomalyCLIP) · **60 có GPT tham gia** · **2 người tự vẽ thêm** · **0 từ Qwen**. Riêng **spaced strand: 34 / 36 vết chỉ từ bản đồ bất thường**, 2 từ GPT.
- 50 ảnh này đã bị chạy **13+ cấu hình** để chọn phương pháp → là tập **dev**, số lạc quan.

### 1.3 Mô hình VLM local (Qwen3-VL-4B, tại chỗ) — 13 cấu hình trên 50 ảnh dev
| Cấu hình | Đổi gì | Nháp | P | R | F1 |
|---|---|---|---|---|---|
| A0 | cả khung, hỏi 5 lớp | 241 | 0,017 | 0,021 | 0,019 |
| A1 | cắt dải cáp "×2", hỏi 5 lớp | 300 | 0,070 | 0,112 | 0,086 |
| A1 + lọc | + lọc box phủ cả ô + NMS | 62 | 0,306 | 0,101 | 0,152 |
| A2 | 1 câu hỏi mở + lọc | 20 | 0,450 | 0,048 | 0,087 |
| A3 | + cắt theo mask cáp, 3 ô, phóng ~12,8 px / token | 70 | 0,243 | 0,090 | 0,132 |
| A5 | câu hỏi xin nhiều box | 63 | 0,270 | 0,090 | 0,136 |
| A7 | + phóng tiếp ô bị khoanh cả ô | 159 | 0,132 | 0,112 | 0,121 |
| A8 | + lật ngang / dọc | 223 | 0,144 | 0,170 | 0,156 |
| A9 | + che vùng đã tìm, hỏi lại (≤ 4 lượt) | 101 | 0,208 | 0,112 | 0,145 |
| A10 | 4 câu theo nhóm hiện tượng / ô | 223 | 0,134 | 0,160 | 0,146 |
| A11 | gộp A3 + A8 + A9 + A10 | 373 | 0,102 | 0,202 | 0,136 |
| **A11 bỏ phiếu ≥ 2 nguồn** | tốt nhất | 111 | 0,261 | 0,154 | **0,194** |
**Nguyên nhân đã đo:** (1) Qwen trả **đúng 1 box / lượt hỏi** (146 / 150 ô; 0 lượt ≥ 2 box), kể cả khi câu hỏi xin nhiều box và ví dụ JSON 2 phần tử; (2) **51–56 % box phủ cả ô** → bị lọc; (3) điểm tin cậy từ xác suất token **không xếp hạng được** (AP 0,022); (4) câu hỏi mở **giảm recall** có ý nghĩa so với hỏi 5 lớp — cải thiện precision đến từ bước lọc + NMS; (5) **spaced strand 0 / 36 ở mọi cấu hình**. Kết luận nội bộ: dừng tối ưu Qwen zero-shot.

### 1.4 GPT (API) — cùng 50 ảnh, cùng thước
| Nguồn | Nháp | TP | P | R | F1 |
|---|---|---|---|---|---|
| GPT trên **đúng đường của Qwen A3** (3 ô, câu hỏi A3) | 327 | 62 | 0,190 | 0,330 | 0,241 |
| **GPT "S2"**: cắt dải cáp, phóng ×2, xoay, 1 câu hỏi mở + box | 75 | 58 | **0,773** | 0,308 | **0,441** |
<!-- ĐÍNH CHÍNH sau khi gửi (CA-043, 2026-10-22, V0 exp038.py dòng 77–80): S2 KHÔNG xoay. Giữ nguyên văn đã gửi để đối chiếu câu trả lời. -->
- Cùng đường cắt / câu hỏi, đổi Qwen → GPT: **R +0,24** [KTC +0,14; +0,34] — GPT trả ≥ 2 box ở 80 / 150 lượt (Qwen 0 / 150).
- Đổi đường A3 → S2 (cùng GPT): **P +0,58** — nhưng S2 khác A3 cùng lúc ở cách cắt, câu hỏi, số lượt → **chưa tách được** yếu tố nào.
- GPT S2 vẫn **sót 130 / 188 vết** (nhỏ / mờ / khe sợi); spaced strand 1–3 / 36. Chi phí ~0,30 USD / 50 ảnh.

### 1.5 Bản đồ bất thường (DINOv2 / PatchCore / AnomalyCLIP) làm "đề xuất vùng" — và ghép với GPT
Cách làm: mỗi model cho bản đồ điểm bất thường theo ô (~46 px); trong mask cáp lấy ô ≥ phân vị 95 của ảnh → nối vùng → box (tối đa 3 / ảnh / nguồn). DINOv2-small: kNN patch tới kho patch ảnh tốt (1 − cosine); PatchCore: WideResNet50 layer 2 + 3, coreset; AnomalyCLIP: zero-shot, không dùng ảnh LineVue. **Phân loại cấp ảnh** (AUROC, 296 ảnh dev, nhãn khách): DINOv2 cả khung 0,845 · PatchCore 0,778 · AnomalyCLIP 0,757 · (mốc Qwen + kNN 0,612).

| Cấu hình (tìm vùng, 50 ảnh dev) | Nháp / ảnh | P | R | F1 | Nháp trên 5 ảnh Good | spaced strand |
|---|---|---|---|---|---|---|
| GPT S2 (mốc) | 1,5 | 0,773 | 0,309 | 0,441 | 0 | 1 / 36 |
| DINOv2 / PatchCore / AnomalyCLIP riêng | 2,8–2,9 | 0,34 / 0,38 / 0,40 | 0,26 / 0,29 / 0,31 | 0,30 / 0,33 / 0,35 | 15 | 10 / 12 / 14 |
| Hợp 3 bản đồ, top 3 / 5 / 10 mỗi ảnh | 3,0 / 5,0 / 8,1 | 0,47 / 0,38 / 0,34 | 0,37 / 0,51 / 0,73 | 0,41 / 0,43 / 0,47 | 15 / 25 / 42 | 16 / 22 / 34 |
| **S2 + bản đồ top 1** | 2,5 | 0,672 | 0,447 | 0,537 | 5 | 5 / 36 |
| **S2 + bản đồ top 3** | 4,5 | 0,529 | 0,633 | **0,576** | 15 | 17 / 36 |
| S2 + bản đồ top 5 | 6,5 | 0,438 | 0,755 | 0,555 | 25 | 22 / 36 |
| S2 ∪ GPT-đường-A3 (và 2 cách lọc khác) | 1,1–7,1 | 0,20–0,89 | 0,26–0,38 | 0,26–0,40 | 0–14 | 1–2 / 36 |
**Bản đồ so với cái gì (đọc lại code):** DINOv2 và PatchCore so mỗi patch với **kho patch của 526 ảnh nhãn khách "good"** thuộc tập train (DINOv2 lấy 10 % patch / ảnh; PatchCore lấy mọi patch rồi rút gọn coreset 10 %) — **không** so với tập chấm, và tập chấm không nằm trong kho. AnomalyCLIP **không** dùng ảnh LineVue nào: câu chữ "bình thường / bất thường" đã học sẵn trên dataset công nghiệp khác (VisA). Hai điểm yếu đã thấy: (1) **nhãn khách "good" không sạch** — trên tập chấm, **20 / 25 ảnh khách gắn "good" thực ra có vết** → kho "ảnh tốt" nhiều khả năng lẫn vết, làm vết giống vết trong kho bị chấm điểm thấp; (2) đề xuất vùng lấy **phân vị 95 trong từng ảnh** → ảnh nào cũng ra đề xuất, kể cả ảnh lành (giải thích ~3 báo sai / ảnh Good ở top 3).

ΔF1 so S2 (bootstrap cặp): top 1 **+0,096** [+0,04; +0,16] · top 3 **+0,135** [+0,03; +0,26]. **Nhưng** 126 / 188 vết gold sinh từ chính các bản đồ này → recall của bản đồ (và của "S2 + bản đồ") **bị thổi phồng**; bản đồ đứng riêng F1 0,41–0,47 "ngang GPT" cũng thuộc diện nghi.

### 1.5b Các họ thuật toán đã / chưa thử — mỗi họ "học từ đâu" (bảng thảo luận nội bộ, để bạn phản biện)
| Họ | Học từ | Khi chạy trên một ảnh | Ra gì | Đã thử trên LineVue |
|---|---|---|---|---|
| **Phát hiện bất thường từ ảnh lành** (PatchCore, DINOv2-kNN, EfficientAD) | **chỉ ảnh lành**, không cần nhãn vết — ở đây kho = 526 ảnh nhãn khách "good" (nghi lẫn vết) | đo mỗi patch khác kho ảnh lành bao nhiêu → bản đồ điểm | bản đồ bất thường; **không** có tên lỗi | DINOv2, PatchCore: có (§1.5). EfficientAD: **chưa** |
| **Bất thường zero-shot chung** (AnomalyCLIP) | dữ liệu công nghiệp **khác** (VisA); không cần ảnh LineVue | so patch với câu chữ "bình thường / bất thường" đã học | bản đồ bất thường; không có tên lỗi | có (§1.5) |
| **VLM** (GPT qua API, Qwen3-VL tại chỗ) | kiến thức chung lúc pre-train; **không học từ ảnh LineVue** | đọc câu hỏi + ảnh, trả box (và tên lỗi nếu hỏi) | box + tên (tên không tin được) | có (§1.3–§1.4) |
| **Detector có giám sát** (RF-DETR, YOLO) | **nhãn vết đã người duyệt trong tập train** (không phải tập chấm) | tìm đúng các loại vết đã học, chạy hoàn toàn local | box (+ lớp) có điểm tin cậy | dataset công khai: có (§1.6). LineVue: **chưa** (chưa đủ nhãn) |
| **Detector mở từ vựng / few-shot** (Grounding DINO, OWLv2, DINOv2 prototype) | pre-train chung + (few-shot) vài ảnh mẫu | tìm theo chữ hoặc theo ảnh mẫu | box | thành viên nhóm thử trên dataset công khai: AP50 ~0,02–0,20 (§1.6) |
Chung cho mọi họ: **tập chấm (gold) chỉ dùng để chấm**, không dùng để train hay dựng kho.

### 1.6 Số tham chiếu khác
- **SAM 3 (box → mask)**: dataset công khai, 20 ảnh, 8 vết có mask: từ box chuyên gia mIoU 0,483 · từ box GPT 0,425 · từ **điểm** GPT 0,137 (điểm tô cả sợi). LineVue: SAM 3 chạy **cả khung** mIoU 0,71 nhưng chạy **trên ô cắt** chỉ 0,62 (ngược kỳ vọng; bộ xử lý SAM 3 **ép méo** mọi ảnh về 1008 × 1008, không giữ tỉ lệ).
- **Thành viên nhóm (dataset công khai, chưa kiểm lại):** SAM 3 từ box chuyên gia, **cắt ô vuông 6× box rồi phóng ~1024**: mIoU 0,559 trên 976 vết; fine-tune riêng mask decoder (4,2 M tham số, 26 phút T4) trên 2 cáp, thử cáp thứ 3: 0,441 → 0,663. Detector mở từ vựng (Grounding DINO, OWLv2) và DINOv2 few-shot: AP50 ~0,02–0,20.
- **Dataset công khai, 579 khung, một lớp "defect", IoU 0,3:** GPT zero-shot box F1 **72,1 %** (đã chấm lại) · **RF-DETR train trên 311 box chuyên gia (44 / lớp) 72,1 %** · RF-DETR trên toàn bộ 2.418 box 80,6 %. → Ở dữ liệu đó, **detector có giám sát với ~300 box đã ngang GPT zero-shot**.
- **Nhãn LineVue đã được người duyệt** (dùng được để train): crushed 19 · long scratch 21 · deposit 13 · spaced strand 3 — rất ít.

### 1.7 Hai lập trường đang tranh luận
**Andy (chủ dự án):**
- A1. Vẽ gold "mù" (không xem đề xuất) thì **khả năng sai cao**; chọn tên lớp cũng khó — cùng một vết người duyệt gọi *crushed* nhưng chuyên gia có thể gọi *long scratch* — vì người duyệt **không phải chuyên gia**. Nếu bắt buộc cần thước công bằng thì dùng **mô hình khác** (không phải GPT / Qwen — ví dụ YOLO hay mô hình khác) **giúp người tạo mẫu**.
- A2. Quan trọng hơn: **GPT đã tốt hơn rồi, chưa chấm cũng biết**. Việc trước tiên là **cải thiện mô hình local** trước khi chấm. Qwen tốt nhất chỉ F1 0,19; muốn lên mức GPT 0,44 phải **đổi thuật toán** — ví dụ bản đồ bất thường (heat map) hoặc đề xuất vùng (region proposal) — **trước, rồi mới làm thước đo**.

**Claude (trợ lý AI):**
- C1. Thước cho Stage 1 là **"tìm vùng" không xét lớp** → gold chỉ cần một lớp "defect"; chuyện đặt tên crushed / long scratch **không ảnh hưởng xếp hạng**. Lỗi ngẫu nhiên của người vẽ áp **đều** cho mọi mô hình; còn gold v1 lệch **có hướng** (bản đồ bất thường góp 126 / 188 vết) → thước lệch về một thí sinh tệ hơn thước có sai số ngẫu nhiên. Đồng ý dùng **mô hình trợ lý không nằm trong cuộc so** (đã có ứng viên từ RF-DETR / Mask2Former train trên dataset công khai) theo **hai bước**: người vẽ trước, rồi mới hiện ứng viên trợ lý để bổ sung, ghi riêng.
- C2. Đồng ý: dừng Qwen zero-shot; đổi thuật toán là đúng. **Nhưng** bản đồ bất thường đứng riêng đã đạt F1 0,41–0,47 trên gold v1 — đúng là con số bị thổi phồng nhất; nếu cải thiện local **dựa trên gold v1** sẽ "học tủ" theo đáp án mà chính các bản đồ đã soạn → cải thiện vẫn làm, nhưng **kết luận cuối phải chấm trên thước độc lập**.
- C3. Đường local mạnh nhất (theo sơ đồ trưởng dự án) **không phải zero-shot** mà là **Stage 2 có giám sát**: GPT S2 làm nháp Stage 1 → người sửa trong CVAT → **train RF-DETR / YOLO trên nhãn LineVue đã duyệt** (chưng cất GPT + người sang mô hình local). Số ở §1.6 (dataset công khai: RF-DETR 311 box ≈ GPT zero-shot) gợi ý hướng này khả thi. Nút thắt thật là **gom nhãn** (hiện chỉ 3–21 nhãn / lớp), không phải thuật toán zero-shot.
- C4. Thứ tự đề xuất: (1) ngay — Stage 1 với GPT S2 trên lô train → người sửa → nhãn → train RF-DETR một lớp; (2) song song, nhỏ — gold độc lập hai bước, một lớp, chấm **một lần** gồm GPT S2, S2 + bản đồ, RF-DETR LineVue; (3) bỏ tối ưu Qwen zero-shot.

**Vòng 2 — sau khi đọc lại code bản đồ bất thường:**
- **A3 (Andy).** Các họ khác nhau về bản chất: bản đồ bất thường (PatchCore, DINO-kNN, EfficientAD) **học từ ảnh lành**; GPT / Qwen **không học từ ảnh lành**; detector có giám sát (RF-DETR) học từ tập có nhãn. Phải **kiểm lại thuật toán** — bản đồ thực chất so với ảnh lành nào: ảnh lành của khách, hay tập chấm của người duyệt, hay nhãn chuyên gia của dataset công khai? Cải thiện phải nhắm vào **đúng bản chất từng họ**, không chỉnh chung chung.
- **C5 (Claude) — kiểm lại code, xác nhận.** Bản đồ so với **kho 526 ảnh nhãn khách "good"** của tập train; **không** so với tập chấm (tập chấm không nằm trong kho — không rò) và **không** so với dataset công khai (trừ AnomalyCLIP học sẵn trên VisA). Tập chấm chỉ dùng **lúc chấm điểm** — chính lúc đó mới sinh vòng tròn (§1.2).
- **C6 (Claude) — đính chính một ý của A3.** Detector có giám sát **không được học từ tập chấm**: nó học từ **nhãn train đã người duyệt** (ví dụ nháp GPT đã sửa trong CVAT); tập chấm chỉ để chấm. Train và chấm trên cùng tập chấm = số giả.
- **C7 (Claude) — hai điểm yếu thuật toán vừa thấy, sửa được, rẻ:** (a) **kho ảnh lành nhiều khả năng lẫn vết** — trên tập chấm, 20 / 25 ảnh khách gắn "good" có vết → vết giống vết trong kho bị chấm thấp → giảm recall; sửa: người duyệt xác minh ~50–100 ảnh thật sự lành rồi dựng lại kho (hoặc lọc patch ngoại lai); (b) **đề xuất = phân vị 95 trong từng ảnh** → ảnh nào cũng có đề xuất, kể cả ảnh lành (~3 báo sai / ảnh Good) và lưới thô ~46 px → box lỏng; sửa: ngưỡng chung hiệu chỉnh trên ảnh lành đã xác minh + làm sát box (SAM 3 trên ô vuông quanh box). Về nguyên lý, sợi xoắn là kết cấu lặp → họ "học từ ảnh lành" hợp với khe sợi (spaced strand) hơn VLM — **chưa chứng minh** vì tập chấm của lớp này vòng tròn.
- **Đồng ý chung vòng 2:** cải thiện theo **bản chất từng họ** — bản đồ: sạch kho + ngưỡng chung + box sát; VLM: chỉ GPT S2 làm nháp; có giám sát: gom nhãn đã duyệt rồi train. Kết luận "họ nào tốt hơn" vẫn cần thước độc lập (bất đồng §1.7 vòng 1 vẫn mở).

**Chỗ hai bên đã đồng ý:** GPT > Qwen rõ; dừng tối ưu Qwen zero-shot; cần đổi thuật toán / pipeline cho local; dùng mô hình trợ lý ngoài cuộc so là chấp nhận được. **Chỗ còn bất đồng:** làm **thuật toán trước rồi mới thước đo** (Andy) hay **làm song song, kết luận chỉ trên thước độc lập** (Claude); và **đường local** nên là zero-shot (bản đồ bất thường / đề xuất vùng) hay **có giám sát** (Stage 2 train trên nhãn đã duyệt).

### 1.8 Câu hỏi
- **Q1 — Đường local nào** có khả năng nhất đạt **≥ GPT S2** (tìm vùng F1 ≥ 0,44, P ≥ 0,5) trên LineVue với ràng buộc §1.1 (GPU 6 GB, một người duyệt không chuyên, ít nhãn)? Xếp hạng và ước công: (a) bản đồ bất thường (DINOv2 / PatchCore / AnomalyCLIP) + đề xuất vùng + SAM 3; (b) detector mở từ vựng / few-shot; (c) VLM local khác (lớn hơn, khác họ); (d) **Stage 2 có giám sát** (RF-DETR / YOLO) train trên nháp GPT đã người sửa; (e) kết hợp — nêu cụ thể.
- **Q2 — Thứ tự:** có nên **cải thiện thuật toán trước** (dùng gold v1 làm tập dev dù lệch) rồi mới dựng thước độc lập, hay phải dựng thước trước / song song? Nếu dùng gold v1 để phát triển, có cách nào **hiệu chỉnh độ lệch nguồn** (ví dụ chỉ chấm trên các vết **không** do nguồn đang chấm đóng góp; chấm "loại trừ nguồn"; trọng số) — cách đó có đủ để ra quyết định không?
- **Q3 — Dựng thước độc lập khi người duyệt không phải chuyên gia:** vẽ mù / hai bước (người trước, trợ lý sau) / để mô hình trợ lý ngoài cuộc so (đã train trên dataset công khai) đề xuất — cách nào ít lệch nhất? Bao nhiêu ảnh / bao nhiêu vết là đủ để phân biệt F1 0,44 với 0,58 (KTC)? Có cần nhãn lớp không, hay một lớp "defect" là đủ cho mục đích chọn nguồn nháp?
- **Q4 — Bản đồ bất thường làm đề xuất vùng:** cách nâng chất lượng cụ thể — ngưỡng / số vùng mỗi ảnh, tinh chỉnh ô thô ~46 px thành box sát (SAM 3? cắt ô vuông như §1.6?), xếp hạng đề xuất, giảm báo sai trên ảnh Good (hiện ~3 / ảnh Good ở top 3). Mô hình nào trong ba (hay khác — EfficientAD, UniAD…) hợp nhất cho vết **nhỏ, mảnh, mờ trên kết cấu xoắn lặp lại**?
- **Q4b — Kho "ảnh tốt" lẫn vết:** nhãn khách "good" sai ~80 % trên tập chấm (20 / 25). Nên làm sạch kho thế nào khi chỉ có một người duyệt không chuyên — người duyệt xác minh vài chục ảnh thật sự lành; lọc patch ngoại lai khỏi kho; dùng ảnh khác lượt quay / khác cáp; hay chuyển sang mô hình chịu được kho bẩn? Và thay ngưỡng "phân vị 95 trong từng ảnh" bằng ngưỡng chung hiệu chỉnh trên ảnh lành đã xác minh có hợp lý không?
- **Q5 — Chưng cất GPT + người sang mô hình local (Stage 2):** cần khoảng bao nhiêu nhãn đã duyệt để RF-DETR / YOLO một lớp đạt mức GPT S2? Rủi ro **chép thiên lệch của GPT** (GPT sót vết nhỏ / mờ → nhãn sót → mô hình cũng sót) và cách giảm (thêm đề xuất từ bản đồ bất thường vào nháp, chủ động lấy mẫu ảnh khó, người thêm vết sót…)?
- **Q6 — spaced strand (khe hở giữa sợi):** mọi nguồn gần như 0; tương phản trung vị 0,07; gold của lớp này 34 / 36 vết do bản đồ bất thường đề xuất. Nên: định nghĩa lại (cần chuyên gia?), quy ước box (cả khe hay đoạn nặng nhất), thước khác (centreline IoU, "tâm trong vết"), thuật toán chuyên biệt (phân tích chu kỳ sợi xoắn, đường thẳng song song…), hay tạm loại khỏi phạm vi Stage 1?
- **Q7 — SAM 3:** vì sao trên ô cắt lại kém hơn cả khung (0,62 vs 0,71) trong khi thành viên nhóm cắt **ô vuông 6× box** lại tốt hơn? Có nên chuẩn hoá "cắt ô vuông quanh box rồi phóng" cho mọi nguồn nháp?

### 1.9 Khuôn trả lời
Với mỗi mục: **quan điểm** · **lý do** · **nguồn** (năm + link, hoặc ghi "ý kiến") · **độ tin cậy** (cao / vừa / thấp). Phần §1.7: bảng "ý — đồng ý / sửa / bỏ — vì sao" cho **A1–A3, C1–C7**. Phần §1.5b: bảng họ thuật toán có sai / thiếu gì (họ nào chúng tôi bỏ sót, xếp sai "học từ đâu"); họ nào **nên thử tiếp** trên LineVue và vì sao. Cuối cùng: **lộ trình 2–3 tuần** + **"chỗ chúng tôi có thể sai"**.

---

## 2. Bảng đối chiếu (Claude điền sau khi có trả lời — AIMS §12 C4)
**Pilot** — nguyên văn `LVL-CONS-039/pilot.md` (chép từ `Andy_Note/Pilot.md` sửa lúc 2026-10-22 19:21:27, sha256 `12aeeb1d…` trùng; không sửa). Ghi chú: các chỗ "dẫn nguồn" của Pilot là mã hỏng (`turn132search8 / 9`), **không có link** → mọi ý "có nguồn" của Pilot tính là ý kiến (V3) trừ khi Claude tự kiểm.

| # | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 / V1 / SAI / V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| P1 | Pilot | Bảng §1.5b đúng; họ "học từ ảnh lành" = bank → khoảng cách → heat map | V1 (khớp code `exp031.py`: kNN DINOv2, PatchCore coreset) | Nhận | — |
| P2 | Pilot | GPT = **công cụ đề xuất vùng**, không phải bộ phân loại lỗi | V0 khớp số §1.3–§1.4 (tìm vùng P 0,77; tên lớp không tin được) | Nhận | khung báo cáo |
| P3 | Pilot | A1 đúng một phần: thước không xét lớp → tên lớp không ảnh hưởng xếp hạng (đồng ý C1) | V0 (thước tìm vùng FID-008 §3.10d không xét lớp) | Nhận | gold_final một lớp |
| P4 | Pilot | A2 đúng một nửa: Qwen là ngõ cụt; **sai** ở "thuật toán trước rồi mới thước" — không có thước độc lập thì mọi cải tiến học theo gold_dev | V3 (lập luận, khớp C2) | Nhận | thứ tự song song |
| P5 | Pilot | A3 đúng — mỗi họ cải thiện theo bản chất riêng, không có "fix chung" | V3 | Nhận | kế hoạch theo họ |
| P6 | Pilot | Đồng ý C1–C4; C3 (Stage 2 có giám sát) là kết luận quan trọng nhất; làm **song song**: Stage 1 + gold độc lập nhỏ + Stage 2 | V3; khớp sơ đồ 3 slide James (Stage 1 → Stage 2) | Nhận | lộ trình |
| P7 | Pilot | Q1 xếp hạng: ① Stage 2 RF-DETR / YOLO · ② GPT + bản đồ → nhãn → RF-DETR · ③ PatchCore / EfficientAD · ④ mở từ vựng · ⑤ Qwen; "detector có giám sát thường vượt VLM trong công nghiệp ổn định" (độ tin cậy cao) | Câu chung: **V3** (nguồn hỏng). Chỗ dựa duy nhất có số: dataset công khai RF-DETR 311 box ≈ GPT 72,1 % (V2 RF-DETR / V0 GPT). Không ước công như Q1 yêu cầu | Nhận hướng; độ tin cậy hạ "vừa" | lộ trình |
| P8 | Pilot | Q2: làm song song; gold_dev đủ để khám phá, kết luận cuối phải gold_final; "chấm loại trừ nguồn" chỉ để phân tích | V3 | Nhận | FID-008 v1.3 |
| P9 | Pilot | Q3: hai bước (Andy vẽ trước → xem trợ lý → bổ sung); một lớp "defect" là đủ | V3; khớp đề xuất C1 | Nhận | FID-008 v1.3 |
| P10 | Pilot | **Không trả lời** cỡ mẫu cần để phân biệt F1 0,44 với 0,58 (Q3) | — | Thiếu | Claude tự tính (việc mới) |
| P11 | Pilot | Q4: ưu tiên (1) làm sạch kho good, (2) bỏ phân vị 95 / ảnh → ngưỡng chung hiệu chỉnh trên good thật, (3) thử EfficientAD (WACV 2024) | Thứ tự (1)(2): V3, khớp C7. EfficientAD WACV 2024: V1 (kiến thức chung, chưa mở bài); **chưa có trong máy** — cài / licence / checkpoint cần Andy (L4) | Nhận (1)(2); (3) để sau | EXP mới |
| P12 | Pilot | Q4b: kho good bẩn là **vấn đề lớn nhất** nhánh bất thường; Andy xác nhận 50–100 ảnh sạch → `clean_good_bank_v1`; cải thiện hơn đổi model | Cơ sở V0: 20 / 25 khách-good có vết trên gold; mức cải thiện: V3 (chưa đo) | Nhận | EXP mới (ưu tiên) |
| P13 | Pilot | Q5: chưng cất GPT → RF-DETR đáng đầu tư nhất; rủi ro học sót; giảm bằng đưa **GPT + đề xuất bất thường** vào CVAT | V3; chi phí: thêm ~3 báo sai / ảnh lành (V0 §1.5) → tăng công duyệt | Nhận, đo công duyệt | Stage 1 |
| P14 | Pilot | Q6: spaced strand là **bất thường cấu trúc**, không phải vật thể — vì Qwen 0, GPT 1–3, bản đồ **16–34 / 36** | **Lập luận vòng tròn:** 34 / 36 vết spaced strand trong gold **do chính bản đồ đề xuất** (V0) → 16–34 / 36 không phải bằng chứng. Kết luận "bất thường cấu trúc" chỉ là giả thuyết (V3) | Nhận hướng (định nghĩa, box, centreline, hỏi James); **không nhận** bằng chứng | Q6 giữ mở |
| P15 | Pilot | Q7: cắt ô vuông 6× box tốt hơn vì 1008² ít méo; chuẩn hoá box → ô vuông → resize → SAM 3 cho mọi nguồn | Số 6× box là của thành viên nhóm trên dataset khác (V2); **không giải thích** vì sao ô cắt LineVue kém hơn cả khung (0,62 vs 0,71) | Nhận như thí nghiệm cần đo | EXP mới (rẻ) |
| P16 | Pilot | Lộ trình: T1 dừng Qwen, gold_final độc lập từ hold, clean bank · T2 EfficientAD / PatchCore trên clean bank, GPT + bản đồ vào CVAT, gom nhãn · T3 RF-DETR LineVue, so GPT / GPT + bản đồ / RF-DETR trên gold_final | V3; thiếu ước công vẽ gold + gom đủ nhãn để train ở T2–T3 | Nhận khung | lộ trình |
| P17 | Pilot | "Chỗ các bạn có thể sai": tin 0,58 quá sớm · đánh giá thấp kho good bẩn (có thể là lỗi lớn nhất) · coi spaced strand là bài toán detector · quá nhiều công cho Qwen | V3; điểm 1 và 4 khớp kết luận đã có; điểm 2 mới — nhận | Nhận | — |
| P18 | Pilot | Không nhận xét riêng **C5–C7** (chỉ C1–C4) | — | Thiếu | — |

**Grok** — nguyên văn `LVL-CONS-039/grok.md` (chép từ `Andy_Note/GROK.md` sửa lúc 2026-10-22 19:22:38, sha256 `e2dea569…` trùng; không sửa). Không dẫn nguồn ngoài; tự ghi "ý kiến" ở các ước lượng số.

| # | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 / V1 / SAI / V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| G1 | Grok | Đã chứng minh: GPT ≫ Qwen cùng thước · dừng Qwen · đầu vào ảnh quan trọng hơn đổi prompt · gold v1 là dev lệch nguồn · nhãn khách "good" bẩn · public ~300 box ≈ GPT (khác miền, chỉ gợi ý) | V0 khớp số §1.3–§1.6 | Nhận | khung báo cáo |
| G2 | Grok | Chưa chứng minh: maps 0,41–0,47 "ngang GPT", S2 + maps 0,54–0,58 (thước lệch), SAM 3 ô cắt kém, open-vocab, Stage 2 LineVue | V0 (đúng các giới hạn đã ghi) | Nhận | — |
| G3 | Grok | A1 đồng ý một phần (không suy ra "không cần thước độc lập") → hai bước một lớp; A2 **sửa** (dùng gold v1 để phát triển được, nhưng chọn nguồn / cổng phải trên thước độc lập); A3 đồng ý | V3; khớp Pilot P3–P5 | Nhận | FID-008 v1.3 |
| G4 | Grok | Đồng ý C1, C2, C5–C7; C3 = ứng viên số 1 nhưng chưa chứng minh trên LineVue; C4 **có điều kiện**: lô Stage 1 phải có cả ảnh dương và âm; không dùng gold do maps sinh để "chứng minh" maps | Điều kiện dương + âm: V0 có tiền lệ (lô b001 toàn âm → không đo được recall, RPT-020) | Nhận cả điều kiện | Stage 1 |
| G5 | Grok | Chỗ có thể sai — Andy: đánh giá thấp rủi ro học tủ; **Claude: lạc quan về tốc độ Stage 2** khi nhãn LineVue chỉ 3–21 / lớp và GPT sót vết nhỏ / mờ; cả hai: chưa nhấn đủ việc tạm loại spaced strand | V3; ý về Claude hợp lý (V0 số nhãn) | Nhận | rủi ro lộ trình |
| G6 | Grok | §1.5b đúng; nên thử thêm **EfficientAD / SimpleNet / UniAD** (nhẹ, hợp 6 GB); không ưu tiên VLM local lớn hơn trong 2–3 tuần | Tên phương pháp: V1 (kiến thức chung, chưa mở bài / repo); chưa có trên máy → cài / licence cần Andy (L4) | Nhận để cân nhắc | EXP sau |
| G7 | Grok | Q1 xếp hạng: (d) Stage 2 có giám sát · (e) GPT S2 (± maps đã lọc) → người sửa → Stage 2 · (a) maps + SAM 3 sau sạch kho (công thấp) · (b) open-vocab · (c) VLM local khác; độ tin vừa | V3; khớp Pilot P7 | Nhận | lộ trình |
| G8 | Grok | Q2 song song có kỷ luật; "loại trừ nguồn" giúp nhưng không thay gold độc lập khi 67 % vết từ maps | 67 % = 126 / 188: V0 đúng | Nhận | FID-008 v1.3 |
| G9 | Grok | Q3: hai bước, trợ lý ngoài cuộc so = RF-DETR public / **maps đã freeze**; một lớp đủ; **cỡ mẫu ~80–120 ảnh / ≥ 250–300 vết** (ý kiến) để tách 0,44 vs 0,58 — 50 ảnh không đủ | Cỡ mẫu: V3 (chưa tính) → Claude tính lại bằng bootstrap trên số đã có. **Lưu ý:** "maps đã freeze" làm trợ lý là **nguồn đang được chấm** (S2 + maps) → lại vòng tròn — không nhận phần này | Nhận hai bước; cỡ mẫu cần kiểm; không nhận maps làm trợ lý | việc mới (tính cỡ mẫu) |
| G10 | Grok | **Tự mâu thuẫn:** Q3 nói 80–120 ảnh, nhưng lộ trình tuần 2 ghi "gold độc lập nhỏ 40–60 ảnh" | V0 (đọc lại câu trả lời) | Ghi nhận — chờ số tính | — |
| G11 | Grok | Q4: sạch kho · ngưỡng chung · box sát (ô vuông 4–6× → SAM 3) · giới hạn đề xuất / ảnh + xếp theo điểm · thử EfficientAD | V3; khớp Pilot P11 + C7 | Nhận | EXP mới |
| G12 | Grok | Q4b: xác minh 50–100 ảnh lành + lọc patch ngoại lai; ngưỡng chung: có; chưa cần "model chịu kho bẩn" khi làm sạch còn rẻ; độ tin cao | V3; khớp Pilot P12 | Nhận | EXP mới (ưu tiên) |
| G13 | Grok | Q5: LineVue khó hơn public → ước **400–800 box đã duyệt** mới kỳ vọng gần GPT (ý kiến); giảm chép thiên lệch: maps bổ sung, active sampling ảnh khó, bắt buộc người tìm vết sót, không train trên nháp chưa sửa | V3; mục tiêu tuần 1 của chính Grok chỉ 80–150 box → xa 400–800 | Nhận biện pháp; số box = ý kiến | Stage 1 / 2 |
| G14 | Grok | Q6: **tạm loại spaced strand khỏi tiêu chí đạt Stage 1** đến khi có định nghĩa chuyên gia + quy ước box + thước; theo dõi riêng | V3; khác Pilot (Pilot không đề xuất loại) | Nhận đề xuất, **Andy quyết** | FID-008 v1.3 (chờ James) |
| G15 | Grok | Q7: chuẩn hoá ô vuông 4–6× cho mọi nguồn; 0,62 vs 0,71 là protocol không chuẩn (cả khung vs ô cắt khác cách phóng / cắt), cần đo lại có kiểm soát | V3; phê bình protocol hợp lý (V0: A3 vs A4 khác cách đưa ảnh) | Nhận | EXP mới (rẻ) |
| G16 | Grok | Lộ trình: T1 sạch kho + ngưỡng chung + Stage 1 GPT S2 (lô dương + âm) ≥ 80–150 box + dừng Qwen · T2 RF-DETR một lớp 1 seed + gold độc lập nhỏ hai bước + chấm một lần (GPT S2 · S2 + maps kho sạch · RF-DETR) · T3 chọn nguồn nháp mặc định, SAM 3 chuẩn, cổng CVAT chỉ nguồn đạt | V3; khác Pilot ở thứ tự (Pilot dựng gold_final ngay T1, Grok để T2) | Nhận khung | lộ trình |
| G17 | Grok | Kết luận điều phối: Andy đúng (GPT tốt hơn, đổi thuật toán, phân biệt họ, sửa maps đúng cách); Claude đúng (gold lệch, dừng Qwen, Stage 2 chính, kết luận trên thước độc lập, sạch kho); sai chung cần tránh = cải thiện trên gold lệch rồi công bố thắng GPT | V3 | Nhận | — |

**GPT** — nguyên văn `LVL-CONS-039/gpt.md` (chép từ `Andy_Note/GPT.md` sửa lúc 2026-10-22 19:23:57, sha256 `6f79698d…` trùng; không sửa). **Sự cố:** Andy dán đè lên `Andy_Note/GPT.md` → mất bản phản biện 21/10 (819 dòng, nguồn CT-054, chưa từng commit); **đã khôi phục** từ VS Code Local History (`unWl.md`, 21/10 07:28:28) → `Andy_Note/GPT_20261021_0728_khoi_phuc_vscode.md` (sha256 `5845eb2d…`).

| # | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 / V1 / SAI / V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| T1 | GPT | Kết luận: phê duyệt có điều kiện — anomaly proposal local + Stage 2 supervised **song song**, thước độc lập thiết kế **ngay từ đầu**; Andy đúng (hiểu bản chất từng họ), Claude đúng (không dùng gold v1 tuyên bố thắng GPT) | V3; khớp Pilot P6, Grok G17 | Nhận | — |
| T2 | GPT | Rủi ro cả hai đánh giá thấp: **chưa có định nghĩa lỗi + tiêu chuẩn xác minh từ chuyên gia cáp** — ảnh hưởng cả nhãn train lẫn gold, nhất là spaced strand | V0 (khách chỉ có nhãn cấp ảnh; câu hỏi James chưa trả lời) | Nhận | PA-046 / James |
| T3 | GPT | **C1 sửa:** lỗi người vẽ **không nhất thiết ngẫu nhiên** — có thể sót **có hệ thống** vết mờ và khe sợi | V3, hợp lý (đính chính lập luận "lỗi đều cho mọi model" của Claude) | **Nhận — Claude sai một phần** | FID-008 v1.3 (vùng bất định) |
| T4 | GPT | 20 / 25 "good" sai trên tập chấm **không có nghĩa** 80 % kho 526 ảnh sai — tập chấm có thể không đại diện | V0 đúng (tập chấm chọn có chủ đích, EXP-038 §1); Claude đã viết "~80 %" ở Q4b → **cần sửa cách nói** | **Nhận — sửa diễn đạt** | §1.5 / Q4b |
| T5 | GPT | Q1 xếp hạng + **ước công**: ① supervised + anomaly proposal (7–12 ngày công) · ② anomaly cải thiện (3–5) · ③ RF-DETR một lớp (5–8 + gán nhãn) · ④ few-shot / open-vocab (2–4, thấp–vừa) · ⑤ VLM lớn hơn (3–7, thấp); không buộc chọn giữa anomaly và RF-DETR (hai bài toán khác) | V3; nguồn: PatchCore CVPR 2022 (V1 đúng), **RF-DETR "ICLR 2026" — chưa kiểm**, Small Apache 2.0 — chưa kiểm | Nhận khung; nguồn RF-DETR cần kiểm | lộ trình |
| T6 | GPT | Không đặt mục tiêu F1 0,44 với **56 nhãn** hiện tại | V0: 19 + 21 + 13 + 3 = 56 | Nhận | — |
| T7 | GPT | Q2 song song; **"loại trừ nguồn" tạo thiên lệch ngược có lợi cho GPT** (loại cả vết thật do heatmap tìm), trọng số nguồn không xử lý được vết mọi nguồn sót → chỉ là sensitivity analysis | V3, lập luận đúng | Nhận | — |
| T8 | GPT | Q3 gold: chọn ảnh từ **video / cáp không có trong train, kho good, dev** · Andy vẽ ở độ phân giải gốc, zoom, không thấy proposal · lưu `blind_v1` bất biến · trợ lý ngoài cuộc so, Andy **không thấy tên nguồn** · đánh dấu **chắc / nghi / không quyết được** + quy tắc ignore định trước · khoá gold_final | V3; thêm 2 ý mới so Pilot / Grok: vùng bất định + giấu tên nguồn | Nhận | FID-008 v1.3 |
| T9 | GPT | Cỡ mẫu: không tính chính xác được từ hai F1 đơn lẻ (cần phương sai theo video, tương quan frame, độ trùng TP); thực dụng: **pilot 30–50 · bước đầu 80–120 · 150–250** nếu cần tách chênh nhỏ; bootstrap theo video / cáp | V3; nhất quán hơn Grok (G10); Claude vẫn tính được ước lượng từ dữ liệu gold v1 (phương sai theo đơn vị đã có) | Nhận; V1 làm rõ | việc V1 |
| T10 | GPT | Q4: giữ DINOv2-kNN + PatchCore làm baseline, **chưa thêm model mới** trước khi sửa dữ liệu + ngưỡng · **ngưỡng phải hiệu chỉnh RIÊNG từng nguồn** (thang điểm khác nhau) · ảnh lành phải được trả **0 proposal** · giảm bước không gian heatmap · hợp nhất đa tỉ lệ · SAM 3 tinh chỉnh · top K sau ngưỡng | V3; ý "ngưỡng riêng từng nguồn" đúng kỹ thuật (đính chính cách nói "ngưỡng chung" của C7) | Nhận | EXP V2 |
| T11 | GPT | Q4b: **không xoá 80 % kho**; audit ngẫu nhiên 60–100 / 526 phân tầng theo video; so 3 kho **B0** (hiện tại) / **B1** (đã xác minh) / **B2** (B1 + lọc patch) × 2 kiểu ngưỡng; B2 có rủi ro xoá cấu trúc bình thường hiếm | V3; thiết kế thí nghiệm rõ | Nhận | EXP V2 (thiết kế) |
| T12 | GPT | Q5: không suy ngưỡng nhãn từ dataset công khai; mốc đo learning curve: ~56 smoke · 150–250 · 400–600 · 800–1.200; **đa dạng đơn vị > số box**; một phần ảnh rà **không có proposal**; ghi nguồn; active sampling; gọi đúng tên "human-verified pseudo-labeling"; RF-DETR Small trên 6 GB: batch nhỏ, mixed precision | V3; khớp hướng Grok G13 | Nhận | Stage 2 |
| T13 | GPT | Q6: tạm loại spaced strand khỏi **kết luận thành công theo lớp** (không loại khỏi phạm vi); chốt định nghĩa (chuyên gia), quy tắc annotation, phép đo bổ sung (centreline, chốt **trước** khi xem kết quả); nhánh hình học / chu kỳ sợi sau ~20–30 ví dụ chuyên gia xác nhận | V3; khớp Grok G14 | Nhận | FID-008 v1.3 + James |
| T14 | GPT | Q7: chưa có nguyên nhân duy nhất; thí nghiệm **M0 cả khung · M1 crop chữ nhật · M2 vuông 6× + letterbox · M3 vuông 3× + letterbox · M4 vuông 6× + chuẩn hoá prompt**; **không chuẩn hoá crop 6× ngay** (số nhóm thuộc miền khác, chưa xác minh) | V3; thận trọng hơn Pilot / Grok, đúng hơn | Nhận | EXP V3 (thiết kế) |
| T15 | GPT | Sửa §1.5b: DINOv2 là backbone, kNN / bank mới là cơ chế · EfficientAD student–teacher · AnomalyCLIP **có** học khả năng nhận bất thường từ miền nguồn · VLM không đồng nhất · RF-DETR fine-tune từ pretrained · tách open-vocab vs few-shot prototype · thêm: few-shot anomaly patch-level, student–teacher, **hình học / chu kỳ**, **nhất quán thời gian (video)** | V1 (khớp kiến thức chung + code); ý **video / thời gian** là điểm bỏ sót lớn — LineVue là frame trích video | Nhận | §1.5b v0.3 |
| T16 | GPT | Lộ trình: T1 rubric defect / uncertain, chia theo video / cáp, audit 60–100 ảnh kho, **pilot gold mù 30–50** · T1–2 B0 / B1 / B2, ngưỡng, top K, SAM crop vuông, thu nhãn · T2 RF-DETR Small một lớp, learning curve · T3 khoá 2–3 cấu hình, kiểm độc lập **một lần**, KTC cặp theo video · cuối T3 keep / reject | V3 | Nhận khung | lộ trình |
| T17 | GPT | Cổng chốt trước: GP5 giữ (P ≥ 0,5, R ≥ 0,3); "vượt GPT" = ΔF1 > 0 trên tập độc lập, KTC cặp không chứa 0, không tăng FP / Good, công duyệt chấp nhận được; thiếu bằng chứng → **INCONCLUSIVE**, không đổi ngưỡng; Stage 2 **train được trước khi qua GP5** | V0 khớp FID-008 (GP5, INCONCLUSIVE P26) | Nhận | FID-008 v1.3 |
| T18 | GPT | Chỗ có thể sai: P0 gold **thiếu vết có hệ thống** (chỉ 2 / 188 người tự thêm) · P0 **nhầm anomaly với defect** · P0 sai đơn vị độc lập · P1 IoU 0,3 ưu ái box lớn · P1 **F1 không đo năng suất** (cần đo thời gian duyệt) · P1 ảnh Good khách chưa đáng tin | V0: 2 / 188 đúng; còn lại V3 hợp lý | Nhận | rủi ro |

### 2b. Vòng 2 — Pilot phản biện FID-017 v0.1
Nguyên văn `LVL-CONS-039/pilot_r2_fid017.md` (chép từ `Andy_Note/Pilot.md` sửa lúc 2026-10-22 19:41:52, sha256 `b76b3dc4…`; bản vòng 1 vẫn ở `pilot.md`).
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| R1 | Duyệt FID-017; F3 (kho B0 / B1 / B2) là phần giá trị nhất; gold_final hai bước §3.6 "đồng ý tuyệt đối" | V3 | Ghi nhận | — |
| R2 | F2: thêm `proposal_rank` + `proposal_confidence` mỗi box (có ích cho Stage 2) | **V0:** câu trả lời S2 chỉ có `bbox_2d` + `label`, **không có điểm tin cậy**; thứ tự box trong câu trả lời có sẵn | **Nhận `proposal_rank`** (miễn phí, từ thứ tự); **confidence chỉ là biến thể đo riêng** (phải đổi câu hỏi → không còn cấu hình S2 đã đo) | FID-017 v0.2 §3.2 |
| R3 | F4: log nguồn thêm (`added_source`) thật kỹ để biết TP đến từ đâu | FID v0.1 đã có `sources` mỗi box; thiếu **báo cáo quy TP theo nguồn** | Nhận | FID-017 v0.2 §3.4 + T4 |
| R4 | F5: M2 (vuông 6× + letterbox) "nghi sẽ thắng", nhưng cần đo | V3 | Nhận (giữ đo trước) | — |
| R5 | Q1 xếp hạng: RF-DETR · GPT + bản đồ · DINO · PatchCore · Qwen | V3, khớp vòng 1 | Ghi nhận | — |
| R6 | Q4: câu trả lời **tự mâu thuẫn** ("đáng thử hơn AnomalyCLIP ở giai đoạn sau" nhưng lý do lại là "rất hợp EfficientAD") | V0 (đọc lại) | Không dùng | — |
| R7 | Q6: GPT / Qwen gần 0, bản đồ "thấy" → có thể là bất thường cấu trúc | **Vẫn vòng tròn** (34 / 36 vết spaced strand do bản đồ đề xuất — như P14) | Không nhận bằng chứng | — |
| R8 | **B1 60–100 ảnh hơi ít → 100–150** nếu công cho phép | V3, hợp lý (kho nhỏ → bản đồ nhiễu) | Nhận một phần: **mục tiêu 100**, tối thiểu 60, mở rộng tới 150 nếu dao động FP / Good lớn | FID-017 v0.2 §3.3 |
| R9 | **Thiếu luật dừng cho nhánh bản đồ** — nếu B1 → B2 không cải thiện > X thì dừng, tránh tối ưu mãi | V3, đúng (bài học 13 cấu hình Qwen) | **Nhận** — ngưỡng ghi trước, Andy chốt | FID-017 v0.2 §3.3 + Q9 |
| R10 | Lộ trình: T1 F1, F7, B1, lô GPT đầu · T2 F3, F5, CVAT, 150–250 nhãn · T3 RF-DETR, gold_final, so GPT / GPT + bản đồ / RF-DETR | V3, khớp FID §3.8 | Nhận | — |

### 2c. Vòng 2 — GPT phản biện FID-017 v0.1 (REVISION_REQUIRED, "sẵn sàng 75 / 100")
Nguyên văn `LVL-CONS-039/gpt_r2_fid017.md` (chép từ `Andy_Note/GPT.md` sửa lúc 2026-10-22 19:43:38, sha256 `d9dc7116…`; câu trả lời vòng 1 vẫn ở `gpt.md`, sha256 `6f79698d…`).
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào FID-017 v0.3 |
|---|---|---|---|---|
| Q-P0-01 | Gold hai bước vẫn nghiêng về trợ lý → lưu riêng blind / assisted / nguồn / quyết định; chấm độ nhạy cả hai; gold chính = bản đã phân xử theo rubric khoá trước; chuyên gia xác nhận bất đồng | V3, đúng | Nhận | §3.6 mục 1 |
| Q-P0-02 | "Chấm bộ nhánh rồi chọn F1 cao nhất" phá ý nghĩa KTC xác nhận → khoá **một so sánh chính** (một nhánh local vs GPT S2), còn lại thăm dò / hiệu chỉnh nhiều phép so | V3, đúng (lỗi chọn-sau-khi-xem) | Nhận | §3.6 mục 2 + Q11 |
| Q-P0-03 | Ước cỡ mẫu trên gold v1 lệch có thể đánh giá thấp → coi là phân tích độ nhạy; pilot độc lập ước phương sai / tương quan; luật cỡ khoá trước; chấp nhận INCONCLUSIVE | V3, đúng | Nhận | §3.1 |
| Q-P0-04 | Không trùng tệp ≠ độc lập → loại trừ theo video / cáp / nhóm vật lý / ảnh gần trùng, khoá manifest mọi vai trò, cờ `SPLIT_UNVERIFIED` | **V0:** manifest LineVue có `run` (18), `group_id` (693), `dhash`, nhưng `independence_status` = estimated 2.002 / unknown 239 — chưa ảnh nào xác minh | Nhận | §3.0 (F0 mới) |
| Q-P0-05 | Loại spaced strand khỏi kết luận = đổi mẫu số sau khi biết kết quả → giữ trong thước chính theo rubric, chỉ ignore theo luật khoá trước; báo thêm độ nhạy | V3, đúng — **sửa đề xuất v0.2 của Claude (và Grok G14)** | Nhận | §3.6 mục 4 + Q6 |
| Q-P1-01 | Lấy model ID / endpoint / tham số từ bản ghi EXP-038, không suy từ tên | **V0:** `gpt-6.1-sol` 50 / 50 lượt, `temperature` không đặt | Nhận | §3.2 |
| Q-P1-02 | Test F2 bằng fixture + cache, không bắt API thật trả cùng box | V3, đúng | Nhận | T2 |
| Q-P1-03 | Ngưỡng ô phân vị 99,5 không kiểm FP / ảnh → thêm ngưỡng ảnh (điểm max / thành phần) + FPR ảnh trên tập lành độc lập | V3, đúng | Nhận | §3.3 ngưỡng hai tầng + T3 |
| Q-P1-04 | Lọc dài ≥ 0,6 nhịp có thể loại vết nhỏ → ablation bật / tắt, recall theo cỡ | V3 | Nhận | §3.3 |
| Q-P1-05 | Luật trùng IoU ≥ 0,3 sai với vết mảnh / box lỏng → thêm IoA / khoảng cách tâm | V3 | Nhận | §3.4 + T4 |
| Q-P1-06 | `blind_fraction` có thể lệch mẫu → gán ngẫu nhiên theo nhóm, ghi danh sách, báo yield + thời gian hai nhánh | V3 | Nhận | §3.4 + T4 |
| Q-P1-07 | M4 chưa rõ khác M2 → định nghĩa biến đổi + test thuận / ngược | V3 | Nhận | §3.5 bảng M0–M4 + T5 |
| Q-P1-08 | Mốc nhãn theo box, thiếu ảnh / video / âm / lớp khó / nguồn | V3 | Nhận | §3.7 |
| Q-P1-09 | Vùng `unsure` chưa có luật ghép khi chồng một phần | V3 | Nhận | §3.6 mục 3 (i)–(iv) + T7 |
| Q-P1-10 | T3 "ít nhất một ảnh Good 0 đề xuất" quá yếu | V3, đúng | Nhận | T3 (FPR ảnh ≤ 0,30, recall@3) |
| Q-OP | F2 chỉ `train_fit` mâu thuẫn với chấm GPT S2 trên gold_final → tách quyền `TRAIN_DRAFT` / `EVAL_LOCKED` | V0 (đọc FID v0.1 §3.2 vs §3.6), đúng | Nhận | §3.0 |
| Q-F3 | Không mặc định B1 (B0 đa dạng hơn); tập hiệu chỉnh tách khỏi kho (tự khớp) | V3 | Nhận | §3.3 |
| Q-F4 | Đo `K_add` 0–3, đừng mặc định 2 | V3 | Nhận | §3.4 |
| Q-F5 | 0,71 vs 0,62 phải cùng ảnh / box / luật ghép; tách chất lượng mask có điều kiện và end-to-end | V3 | Nhận | §3.5 |
| Q-F6 | 56 nhãn chỉ chạy thử; ảnh âm phải được rà toàn ảnh, không lấy "model không ra box" | V3, đúng | Nhận | §3.7 + T6 |
| Q-AC | Viết lại T1–T8 thành tiêu chí kiểm thử được; ranh giới FID-017 / FID-008 v1.3 rõ, F7 không chạy trước khi duyệt | V3 | Nhận | §0, §4 T0–T8 |

### 2d. Vòng 2 — Grok phản biện FID-017 v0.1 (duyệt có điều kiện)
Nguyên văn `LVL-CONS-039/grok_r2_fid017.md` (chép từ `Andy_Note/GROK.md` sửa lúc 2026-10-22 19:42:59, sha256 `8e641746…` trùng; không sửa; câu trả lời vòng 1 vẫn ở `grok.md`). **Grok đọc v0.1** (tiêu đề "v0.1 DRAFT", hỏi Q1–Q8) — cột "v0.3" ghi ý đó đã có trong FID-017 v0.3 hay chưa. Không dẫn nguồn ngoài.
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | FID-017 v0.3 / đưa vào |
|---|---|---|---|---|
| K1 | Kết luận: duyệt để làm theo thứ tự **F1 → F7 (FID-008 v1.3) → F2 / F3 / F5 → F4 → F6**; không "cải thiện maps trên gold v1 rồi công bố"; rủi ro chính: gold độc lập chậm / mỏng, Stage 2 chép thiên lệch GPT, công một người | V3; khớp §3.8 | Ghi nhận | Đã có (§3.8) |
| K2 | Điểm mạnh: tách vai trò 017 / 008 · F2 khoá S2 · F3 B0 / B1 / B2 + ngưỡng riêng nguồn + cho phép 0 đề xuất · F4 `blind_fraction` 20 % · F5 M0–M4 · F6 một lớp · F7 chấm một lần · trần tiền GPT | V3; khớp Pilot R1 | Ghi nhận | — |
| K3 | Số F3 trên gold v1 chỉ để **xếp hạng cấu hình dev** — **cấm** dùng trong cổng / "vượt GPT"; ghi cứng trong T3 + README EXP | V3, đúng (cùng Claude C-gold v1 lệch nguồn) | **Nhận** | Một phần (§3.3 "chọn trên dev, không tuyên bố thắng"); **thiếu câu cấm ở T3** → v0.4 T3 |
| K4 | Trợ lý gold bước 2 (RF-DETR public) phải **freeze trước khi mở gold_final**, không fine-tune trên LineVue | V3, đúng — fine-tune trên LineVue làm trợ lý mất "ngoài cuộc so"; freeze ngăn chỉnh sau khi xem gold | **Nhận** | Thiếu (§3.6 mục 1 chỉ ghi "train trên dataset công khai") → v0.4 §3.6 mục 1: hash trọng số trợ lý ghi vào `CONFIG_LOCKED` trước khi mở `assisted_v1` + test |
| K5 | F6 mốc ~56 chỉ chạy thử đường ống, không báo F1 làm bằng chứng; mốc có nghĩa từ 150–250 | V3; trùng Q-F6 | Ghi nhận | Đã có (§3.7, T6) |
| K6 | Gộp S2 + maps trước khi B1 sạch là sai thứ tự → **lô CVAT đầu chỉ S2** (± blind), bản đồ vào từ lô 2 khi B1 + ngưỡng xong | V3, hợp lý — kho B0 chưa sửa (FP / ảnh Good cao, EXP-031) sẽ đưa gợi ý nhiễu vào lô đầu | **Nhận** | Ngầm (§3.8: lô đầu tuần 1, F3 / F4 tuần 1–2) — **chưa ghi rõ** → v0.4 §3.8 mục 1 |
| K7 | `K_add` 2 ổn cho pilot; **log tỉ lệ box bản đồ được thêm / bị loại do trùng / NMS** | V3; v0.3 đã đo `K_add` 0–3 (Q-F4) nhưng chưa log tỉ lệ | Nhận phần log | v0.4 §3.4 `meta` (`n_map_candidates`, `n_added`, `n_dropped_overlap`) + T4 |
| K8 | Ước cỡ mẫu lạc quan vì phương sai lấy từ gold v1 — giữ disclaimer trong đầu ra script | V3; trùng Q-P0-03 | Ghi nhận | Đã có (T1 "sensitivity — không phải power xác nhận") |
| K9 | Người không chuyên → định nghĩa lỗi trôi: lô đầu thêm **5–10 ảnh "biên"** (bẩn nhẹ / bóng) để neo `sure` / `unsure` + checklist | V3, hợp lý; ảnh biên phải lấy từ `train_fit`, **không** từ gold / hold (F0) | **Nhận** | Thiếu → rubric FID-008 v1.3 (Q12) + v0.4 §3.8 mục 1 |
| K10 | T1–T8 "đủ"; T7 phụ thuộc FID-008 v1.3 — duyệt trước hoặc cùng lúc | V3; v0.3 đã viết lại T0–T8 kiểm thử được (Q-AC) | Ghi nhận | Đã có (§0, §3.6) |
| K11 | Q1–Q5, Q7, Q8 (v0.1): đồng ý khuyến nghị của Claude (duyệt + F1 ngay; lô 100, 1 USD / lô; 100 ảnh ~70 / 30, ≥ 5 video; công Andy không dồn một ngày; `blind_fraction` 20 %; một lớp; trợ lý RF-DETR / M2F public freeze) | V3; khớp v0.3 Q1–Q5, Q7, Q8 ("video" = `run` trong manifest — V0 18 `run`) | Ghi nhận | Đã có |
| K12 | **Q6: giữ "spaced strand báo riêng, không vào tiêu chí thành công"** | Ý này theo **v0.1 / v0.2**; v0.3 đã đổi theo GPT Q-P0-05 (loại sau khi biết model kém = đổi mẫu số) | **Không nhận** | Giữ v0.3 §3.6 mục 4 (xem §4) |
| K13 | Rủi ro: gold 30–50 ảnh → nhiều khả năng **INCONCLUSIVE** — là kết quả hợp lệ, không phải thất bại FID | V3; khớp §3.6 mục 5 | Ghi nhận | Đã có |
| K14 | Rủi ro: Stage 2 chép chỗ sót GPT → báo cáo tách **"nhãn có nguồn GPT" vs "người tự tìm"** | V3; v0.3 có `origin` mỗi box + báo nguồn mỗi mốc (§3.7, T4) | Ghi nhận | Đã có (`origin`) — báo cáo mốc ghi rõ hai nhóm |
| K15 | Rủi ro: B1 chỉ 60–100 ảnh → ngưỡng có thể không ổn định giữa video → **log theo video** | V3, hợp lý (18 `run`, V0) | **Nhận** | v0.4 §3.3 phép đo: FPR ảnh + FP / ảnh Good **theo `run`** |
| K16 | Lộ trình: CPU ngay F1 + khung 008 v1.3 · T1 audit B1, F2 lô 100 chỉ S2 · T1–2 F3, F5, F4 khi B1 sẵn · T2 F6 56 → 150–250, pilot gold 30–50 · T3 khoá 2–3 nhánh, chấm một lần. Không làm: thêm vòng Qwen, "maps ≈ GPT" từ gold v1, train trên hold / gold | V3; khớp §3.8 | Ghi nhận | Đã có; "khoá 2–3 nhánh" → theo v0.3 = **một so sánh chính** + nhánh thăm dò (Q-P0-02) |

**Tóm tắt §2d:** Grok duyệt có điều kiện (đọc v0.1); không nêu lỗi mới loại P0. **6 ý nhận chưa có trong v0.3** — K3 (cấm số gold v1 trong cổng, ghi ở T3) · K4 (freeze + hash trợ lý gold) · K6 (lô CVAT đầu chỉ S2) · K7 (log tỉ lệ box bản đồ thêm / loại) · K9 (5–10 ảnh biên neo rubric) · K15 (log FPR theo `run`) → FID-017 v0.4 khi Andy "ok". **Không nhận:** K12 (spaced strand ngoài tiêu chí — đã đổi ở v0.3).

## 3. Kết luận + việc
**Đủ 3 / 3 nguồn (Pilot · Grok · GPT). Nhắc AIMS §12 C4: ba AI cùng ý ≠ đúng — ý V3 chỉ vào FID / EXP sau khi Andy duyệt và đo.**

**Cả ba cùng ý (đồng thuận chiến lược):**
1. **Làm song song, không tuần tự** — gold v1 chỉ để phát triển; chọn nguồn nháp / cổng / tuyên bố "thắng GPT" chỉ trên thước độc lập. → Bác **thứ tự** "thuật toán trước rồi mới thước" (A2); nhận phần **đổi thuật toán** của A2 và **toàn bộ A3** (cải thiện theo bản chất từng họ).
2. **Dừng Qwen zero-shot**, giữ kết quả làm mốc.
3. **Gold độc lập hai bước, một lớp "defect"**: người vẽ trước, không thấy đề xuất → trợ lý **ngoài cuộc so** bổ sung → ghi nguồn. GPT thêm: đánh dấu **chắc / nghi / không quyết được** + quy tắc ignore định trước; người duyệt **không thấy tên nguồn** của ứng viên; chọn ảnh từ **video / cáp không có trong train, kho good, dev**.
4. **Sửa nhánh bản đồ theo đúng bản chất "học từ ảnh lành"**: làm sạch kho ảnh lành (xác minh / audit 50–100 ảnh) + bỏ "phân vị 95 / ảnh" → ngưỡng **hiệu chỉnh riêng từng nguồn** trên ảnh lành đã xác minh (ảnh lành được phép ra 0 đề xuất) + box sát + top K.
5. **Stage 2 có giám sát là đường local quan trọng nhất**: GPT S2 (± bản đồ) làm gợi ý → người sửa + **thêm vết sót** → train RF-DETR / YOLO một lớp; **train được ngay, không chờ cổng GP5** — chỉ dùng làm nguồn nháp chính thức mới phải qua cổng. Không kỳ vọng đạt GPT với ~56 nhãn hiện có.
6. **spaced strand**: tạm **không tính vào kết luận thành công** cho tới khi có định nghĩa chuyên gia + quy ước box + thước bổ sung (Grok, GPT; Pilot giữ nhưng bằng chứng vòng tròn).

**GPT bổ sung / sửa (nhận):**
- **C1 của Claude sai một phần:** lỗi người vẽ có thể **có hệ thống** (sót vết mờ, khe sợi), không chỉ ngẫu nhiên → cần vùng bất định + chuyên gia kiểm mẫu khó.
- **"~80 % kho bẩn" là suy rộng quá mức** — 20 / 25 là trên tập chấm chọn có chủ đích → phải **audit ngẫu nhiên phân tầng** trước khi kết luận; so kho **B0 / B1 / B2**.
- **"Loại trừ nguồn"** chỉ là phân tích độ nhạy, tạo thiên lệch ngược có lợi cho GPT.
- **Video / thời gian** là điểm bỏ sót của bảng §1.5b: frame cùng sợi cáp thấy cùng vết → chia và bootstrap theo **video / cáp**, cân nhắc gộp theo thời gian.
- **Rủi ro lớn nhất chung:** chưa có **định nghĩa lỗi từ chuyên gia cáp**; "bất thường" ≠ "lỗi cần sửa".
- **SAM 3:** không chuẩn hoá crop 6× ngay — đo có kiểm soát M0–M4 (cả khung · crop chữ nhật · vuông 6× / 3× + letterbox · vuông 6× + chuẩn hoá prompt).
- **F1 không đo năng suất** — cần đo thời gian duyệt.

**Còn mở — Andy quyết:**
- Cỡ gold_final: GPT — pilot **30–50** ảnh trước để ước phương sai, rồi 80–120; Grok 80–120 (G10 tự mâu thuẫn); FID-008 đang 50. → V1 Claude ước lượng bằng bootstrap trên gold v1.
- Thứ tự gold: Pilot / GPT — pilot gold mù ngay tuần 1; Grok — tuần 2.
- Thêm thuật toán: GPT — chưa thêm model mới trước khi sửa kho + ngưỡng; Pilot / Grok — thử EfficientAD (± SimpleNet / UniAD). → đồng thuận thực tế: **sửa kho + ngưỡng trước**, EfficientAD sau.
- spaced strand: ngoài phạm vi kết luận tạm thời (đề xuất) — chờ James.

**Việc đề xuất (chưa làm — Andy duyệt từng việc):**
| # | Việc | Loại | Cần |
|---|---|---|---|
| V1 | Ước cỡ mẫu gold_final (bootstrap theo đơn vị / video trên gold v1: phương sai, độ trùng TP giữa nguồn) — đối chiếu khuyến nghị 30–50 / 80–120 | CPU, không tiền | Andy "ok" |
| V2 | **Kho ảnh lành B0 / B1 / B2** × ngưỡng (phân vị / ảnh vs hiệu chỉnh riêng từng nguồn): audit ngẫu nhiên phân tầng 60–100 / 526 ảnh (Andy) → dựng lại DINOv2-kNN + PatchCore → FP / Good, recall@K, F1 dev | README EXP + công Andy ~1–2 giờ (V3) | Andy duyệt README |
| V3 | **SAM 3 M0–M4** cùng box, cùng ảnh | README EXP, GPU ngắn | Andy duyệt README |
| V4 | **Stage 1 GPT S2 → Stage 2**: lô train có cả dương + âm, một phần ảnh rà **không có gợi ý**, ghi nguồn từng box → RF-DETR Small một lớp, mốc ~56 / 150–250 / 400–600 | theo FID-008 (lệnh có sẵn) | Andy chọn lô + giờ sửa |
| V5 | **FID-008 v1.3**: gold_final hai bước một lớp + vùng bất định + giấu tên nguồn + chọn ảnh theo video / cáp; chấm một lần nhiều nhánh đã khoá; cổng "vượt GPT" = ΔF1 KTC cặp > 0 trên tập độc lập, INCONCLUSIVE; spaced strand theo dõi riêng | sửa FID + code + test | Andy duyệt |
| V6 | EfficientAD (sau V2) | cài / checkpoint / licence | Andy duyệt (L4) |
| V7 | Hỏi James / chuyên gia: định nghĩa lỗi (nhất là spaced strand), "bất thường" vs "lỗi cần sửa" | gộp PA-046 | Andy gửi |

## 4. Không nhận — vì sao
- **P14 (Pilot):** "bản đồ bắt 16–34 / 36 spaced strand ⇒ bất thường cấu trúc" — vòng tròn: 34 / 36 vết spaced strand của gold do chính bản đồ đề xuất (V0).
- **G9 (Grok), phần "trợ lý = maps đã freeze":** maps là nguồn đang được chấm → lại vòng tròn; trợ lý phải ngoài cuộc so (vd RF-DETR / Mask2Former train trên dataset công khai).
- **K12 (Grok vòng 2):** "spaced strand báo riêng, không vào tiêu chí thành công" — Grok đọc v0.1; v0.3 đã sửa theo GPT Q-P0-05: loại lớp khó khỏi mẫu số sau khi biết model kém ở lớp đó làm kết quả lạc quan; giữ trong thước chính theo rubric, báo thêm bản độ nhạy.
- **G10 (Grok):** cỡ gold 80–120 (Q3) mâu thuẫn 40–60 (lộ trình) — không dùng số nào trước khi V1 tính.
- **Pilot / Grok "chuẩn hoá crop 6× ngay cho mọi nguồn":** chưa đo trên LineVue — làm V3 trước (theo GPT T14).
- Mọi chỗ "dẫn nguồn" của Pilot (mã `turn132search*`, không link) → ý kiến. Nguồn GPT: PatchCore CVPR 2022, EfficientAD WACV 2024, AnomalyCLIP ICLR 2024 khớp kiến thức chung (V1, chưa mở bài); **RF-DETR "ICLR 2026" + licence Small Apache 2.0 — chưa kiểm**, không dùng làm căn cứ licence (L4).

## 5. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.6 | 2026-10-22 | §2d vòng 2: Grok phản biện FID-017 **v0.1** (nguyên văn `grok_r2_fid017.md`, sha256 8e641746, Andy #1424) — K1–K16; nhận K3 / K4 / K6 / K7 / K9 / K15 (chờ Andy → FID-017 v0.4); không nhận K12 (§4) |
| v0.5 | 2026-10-22 | §2c vòng 2: GPT phản biện FID-017 v0.1 (REVISION_REQUIRED; nguyên văn `gpt_r2_fid017.md`, sha256 d9dc7116) — nhận toàn bộ 5 P0 + 10 P1 + quyền TRAIN_DRAFT / EVAL_LOCKED → FID-017 v0.3; sửa đề xuất spaced strand (Q-P0-05) |
| v0.4 | 2026-10-22 | §2b vòng 2: Pilot phản biện FID-017 v0.1 (nguyên văn `pilot_r2_fid017.md`, sha256 b76b3dc4) — R1–R10; nhận R2 (một phần) / R3 / R8 (một phần) / R9 → FID-017 v0.2 |
| v0.3 | 2026-10-22 | Andy #1414–#1416: nguyên văn Pilot / Grok / GPT (`LVL-CONS-039/`, hash trùng); §2 P1–P18 · G1–G17 · T1–T18; §3 tổng hợp 3 / 3 + việc V1–V7; §4 không nhận. Sự cố: `Andy_Note/GPT.md` bị dán đè — bản 21/10 khôi phục từ VS Code History → `Andy_Note/GPT_20261021_0728_khoi_phuc_vscode.md` |
| v0.2 | 2026-10-22 | Andy #1412–#1413: §1.5 thêm "bản đồ so với cái gì" (V0 đọc exp031.py + config: kho 526 ảnh khách-good, AnomalyCLIP VisA, đề xuất phân vị 95 / ảnh) · §1.5b bảng các họ thuật toán "học từ đâu" · §1.7 vòng 2: A3 (Andy), C5–C7 (Claude) · Q4b kho lẫn vết + ngưỡng chung · §1.9 thêm A3, C5–C7, §1.5b |
| v0.1 | 2026-10-22 | Soạn phiếu xin tư vấn (Andy #1411): kết quả Qwen A0–A11, GPT G3 / S2, bản đồ bất thường + ghép S2, số tham chiếu (SAM 3, dataset công khai, nhóm), 2 lập trường Andy ↔ Claude, Q1–Q7 |
