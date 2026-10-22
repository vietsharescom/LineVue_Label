# LVL-RPT-024 — Báo cáo tổng hợp: cải thiện mô hình tìm vết tại chỗ cho LineVue — kết quả đã làm, tư vấn 3 nguồn (CONS-039), phân tích và kết luận cuối
ID: LVL-RPT-024 | Version: v0.1 | Status: DRAFT | Date: 2026-10-22
Truy vết: SRS-CS-005 / 007 / 008 (tìm vật, SAM 3, chấm nháp trên gold) · SRS-CS-002 / 003 / 004 (gold do người, không train, chấm mọi model) · SRS-ST1-002 / 003 · SRS-ST2-001 (Stage 2) · Andy #1417 · [CONS-039](../../consultations/LVL-CONS-039_20261022_LINEVUE_CAI_THIEN_MODEL_LOCAL_REQUEST.md) v0.3 (Pilot · Grok · GPT) · [EXP-041](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4c–§4d · [EXP-038](../../../../experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md) · [EXP-037](../../../../experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/README.md) · [EXP-031](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) · [FID-008](../../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.2 · [RPT-023](../LVL-RPT-023_20261022_REVIEW_REPO_NHOM_CV_AUTO_LABELING/README.md) §5
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** (nội bộ — để chốt hướng; không gửi James nguyên văn) | Số: **V0** = đọc từ tệp kết quả trong phiên 22/10 · **V2** = số của tài liệu khác chưa chạy lại · **V3** = ý kiến / giả thuyết (kể cả mọi ý của 3 cố vấn chưa đo)

---

## 0. Kết luận cuối (đọc phần này nếu chỉ có 2 phút)
1. **Mô hình local hiện tại thua GPT xa, và đã rõ nguyên nhân.** Qwen3-VL-4B tốt nhất F1 0,19 (13 cấu hình) so với GPT S2 0,44 trên cùng thước — do Qwen chỉ trả 1 box / lượt và hay khoanh cả ô, không phải do câu hỏi. **Dừng tối ưu Qwen zero-shot** (cả 3 cố vấn cùng ý).
2. **Con số tốt nhất hiện có — GPT S2 + bản đồ bất thường top 3, F1 0,58 — chưa tin được**, vì thước đo (gold v1) do chính bản đồ đó soạn 126 / 188 vết (spaced strand 34 / 36). Đây là kết quả **dev**, không phải bằng chứng.
3. **Andy đúng về hướng**: phải đổi thuật toán, và phải cải thiện **theo bản chất từng họ** (A3 — cả 3 cố vấn đồng ý). **Claude đúng về kỷ luật đo**: không được chọn / tuyên bố trên thước lệch. **Thứ tự "thuật toán trước rồi mới thước" bị cả 3 cố vấn bác** → **làm song song**: cải thiện trên gold v1 (dev), kết luận trên thước độc lập.
4. **Đường local chính = Stage 2 có giám sát** (RF-DETR / YOLO một lớp, train trên nháp GPT đã người sửa + vết người thêm). Trên dataset công khai, RF-DETR với 311 box đã ngang GPT zero-shot (72,1 %). LineVue hiện mới **56 nhãn đã duyệt** → bắt đầu gom nhãn ngay, train được trước khi qua cổng; **không** kỳ vọng ngang GPT sớm.
5. **Nhánh bản đồ bất thường sửa được, rẻ**: kho "ảnh lành" dựng từ nhãn khách "good" có thể **lẫn vết**, và cách lấy đề xuất "5 % ô cao nhất mỗi ảnh" khiến ảnh lành nào cũng bị đề xuất. Sửa: audit kho → kho đã xác minh, ngưỡng hiệu chỉnh riêng từng nguồn, box sát.
6. **Rủi ro lớn nhất chưa xử lý: chưa có định nghĩa lỗi của chuyên gia cáp** ("bất thường" ≠ "lỗi cần sửa"), nhất là spaced strand → tạm không tính spaced strand vào kết luận thành công; hỏi James.
7. **Đề xuất Andy duyệt ngay (rẻ, không GPU):** V1 ước cỡ gold độc lập · V5 sửa FID-008 lên v1.3 (gold hai bước, vùng không chắc, chấm một lần) · V7 hỏi James định nghĩa lỗi. Tiếp theo: V2 kho ảnh lành, V3 SAM 3 có kiểm soát, V4 gom nhãn → RF-DETR (§7).

---

## 1. Bối cảnh
- **Bài toán:** gán nhãn bán tự động vết lỗi trên ảnh kiểm tra cáp điện của khách LineVue (khung 1920 × 1080 từ video; vết nhỏ — cạnh ngắn trung vị ~42–44 px, mảnh, mờ). Khách chỉ có nhãn **cấp ảnh** good / anomaly.
- **Vòng làm việc** (3 slide James): Stage 1 — mô hình tìm vết → SAM 3 → một người (không chuyên) sửa trong CVAT → nhãn; Stage 2 — train **mô hình pre-label riêng của dự án**, chỉ giữ khi tốt hơn.
- **Ràng buộc:** 1 GPU 6 GB; GPT chỉ được dùng cho LineVue (QĐ 36) — khách sau có thể không cho → cần đường **local**.
- **Thước đo Stage 1 ("tìm vùng"):** P / R / F1 **không xét lớp**, ghép 1-1 theo IoU box ≥ 0,3, KTC 95 % bootstrap theo đơn vị. Cổng GP5 cho nháp vào CVAT: **P ≥ 0,5 và R ≥ 0,3**.

## 2. Thước đo hiện có (gold v1) và vấn đề của nó (V0)
| | Giá trị |
|---|---|
| Ảnh / vết | 50 ảnh (45 lỗi, 5 Good) · 188 vết: crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded 3 |
| Cách dựng | máy đưa 438 ứng viên → Andy giữ / sửa / xoá, 2 vòng CVAT |
| **Nguồn vết** | **126 chỉ từ bản đồ bất thường** · 60 có GPT · **2 người tự vẽ** · 0 từ Qwen |
| spaced strand | **34 / 36 chỉ từ bản đồ bất thường**, 2 từ GPT |
| Mức tiếp xúc | 13+ cấu hình đã chạy và chọn trên 50 ảnh này → tập **dev**, số lạc quan |
| Nhãn khách | **20 / 25 ảnh khách gắn "good" có vết** (theo Andy) |
**Hệ quả:** (a) nguồn nào góp ứng viên thì được lợi khi chấm — bản đồ bất thường được lợi nhất; (b) vết **mọi nguồn cùng sót** gần như không có trong gold → recall của tất cả bị thổi phồng; (c) GPT (cố vấn) lưu ý thêm: lỗi người duyệt có thể **có hệ thống** (sót vết mờ / khe sợi), không chỉ ngẫu nhiên.

## 3. Kết quả đã làm (V0 — cùng 50 ảnh, cùng thước)
### 3.1 Qwen3-VL-4B tại chỗ — 13 cấu hình (EXP-041 §4c)
| Cấu hình | Nháp | P | R | F1 |
|---|---|---|---|---|
| A0 cả khung, hỏi 5 lớp | 241 | 0,017 | 0,021 | 0,019 |
| A1 cắt dải "×2", 5 lớp | 300 | 0,070 | 0,112 | 0,086 |
| A1 + lọc cả ô + NMS | 62 | 0,306 | 0,101 | 0,152 |
| A3 mask cáp, 3 ô, phóng | 70 | 0,243 | 0,090 | 0,132 |
| A8 + lật ngang / dọc | 223 | 0,144 | 0,170 | 0,156 |
| **A11 bỏ phiếu ≥ 2 nguồn** (tốt nhất) | 111 | 0,261 | 0,154 | **0,194** |
**Nguyên nhân đã đo:** 1 box / lượt ở 146 / 150 ô (câu hỏi xin nhiều box không đổi được); 51–56 % box phủ cả ô; điểm tin cậy token không xếp hạng được (AP 0,022); câu hỏi mở giảm recall; spaced strand 0 / 36 ở mọi cấu hình.

### 3.2 GPT (EXP-037 / 038, CT-050)
| Nguồn | Nháp | TP | P | R | F1 |
|---|---|---|---|---|---|
| GPT trên đúng đường Qwen A3 (G3) | 327 | 62 | 0,190 | 0,330 | 0,241 |
| **GPT S2** — dải cáp ×2, 1 câu hỏi mở + box | 75 | 58 | **0,773** | 0,308 | **0,441** |
Đổi Qwen → GPT cùng đường: **R +0,24** [+0,14; +0,34] (GPT trả ≥ 2 box ở 80 / 150 lượt). Đổi đường A3 → S2: **P +0,58** (chưa tách được do cắt / câu hỏi / số lượt). GPT S2 vẫn **sót 130 / 188 vết**; spaced strand 1–3 / 36.

### 3.3 Bản đồ bất thường + ghép với GPT (EXP-041 §4d)
| Cấu hình | Nháp / ảnh | P | R | F1 | Nháp trên 5 ảnh Good |
|---|---|---|---|---|---|
| DINOv2 / PatchCore / AnomalyCLIP riêng | 2,8–2,9 | 0,34–0,40 | 0,26–0,31 | 0,30–0,35 | 15 |
| Hợp 3 bản đồ top 3 / 5 / 10 | 3,0 / 5,0 / 8,1 | 0,47 / 0,38 / 0,34 | 0,37 / 0,51 / 0,73 | 0,41 / 0,43 / 0,47 | 15 / 25 / 42 |
| **S2 + bản đồ top 1** | 2,5 | 0,672 | 0,447 | 0,537 | 5 |
| **S2 + bản đồ top 3** | 4,5 | 0,529 | 0,633 | **0,576** | 15 |
ΔF1 so S2: top 1 +0,096 [+0,04; +0,16] · top 3 +0,135 [+0,03; +0,26] — **trên thước lệch** (§2).

### 3.4 Thuật toán bản đồ — kiểm lại code (V0, `exp031.py` + config)
| Model | So với gì | Khi chạy |
|---|---|---|
| DINOv2-kNN | kho patch từ **526 ảnh tập train nhãn khách "good"** (10 % patch / ảnh) | khoảng cách patch tới patch "good" gần nhất |
| PatchCore | cùng 526 ảnh, mọi patch WideResNet50 → coreset 10 % | khoảng cách tới phần tử kho gần nhất |
| AnomalyCLIP | **không dùng ảnh LineVue** — học sẵn trên VisA | so patch với câu chữ bình thường / bất thường |
**Không** so với gold (gold không nằm trong kho — không rò); gold chỉ dùng **lúc chấm**. Đề xuất vùng (EXP-038) = ô ≥ **phân vị 95 trong từng ảnh** → nối vùng → box (lưới ~46 px). Phân loại cấp ảnh (AUROC, 296 ảnh dev): DINOv2 cả khung 0,845 · PatchCore 0,778 · AnomalyCLIP 0,757 · Qwen-kNN 0,612.

### 3.5 Số tham chiếu
- **SAM 3 box → mask:** dataset công khai (20 ảnh, 8 mask): box chuyên gia 0,483 · box GPT 0,425 · điểm GPT 0,137. LineVue: cả khung 0,71 vs ô cắt 0,62 (ngược kỳ vọng; bộ xử lý ép méo về 1008²).
- **Thành viên nhóm (V2):** SAM 3 cắt ô vuông 6× box 0,559 (976 vết); fine-tune decoder 0,441 → 0,663 (khác miền, chưa kiểm lại).
- **Dataset công khai 579 khung, một lớp:** GPT zero-shot F1 **72,1 %** (V0 chấm lại) · RF-DETR 311 box **72,1 %** · RF-DETR 2.418 box **80,6 %** (V2).
- **Nhãn LineVue đã duyệt:** crushed 19 · long scratch 21 · deposit 13 · spaced strand 3 = **56**.

## 4. Các họ thuật toán — "học từ đâu" (đã sửa theo tư vấn)
| Họ | Học từ | Ra gì | Trạng thái LineVue | Ưu tiên (GPT cố vấn) |
|---|---|---|---|---|
| Bất thường từ ảnh lành — DINOv2-kNN, PatchCore | kho ảnh lành (hiện là nhãn khách, nghi bẩn) | bản đồ; không tên lỗi | đã chạy | **P0** (sửa kho + ngưỡng) |
| Student–teacher — EfficientAD | ảnh lành (học biểu diễn, không chỉ so kho) | bản đồ | chưa | P1 (sau khi kho sạch) |
| Bất thường zero-shot — AnomalyCLIP | dữ liệu công nghiệp khác (có học "bất thường" ở miền nguồn) | bản đồ | đã chạy | P0 đối chứng |
| VLM — GPT / Qwen | pre-train chung; hành vi rất khác nhau giữa model | box (+ tên, không tin được) | đã chạy | GPT P0 · **Qwen dừng** |
| Detector có giám sát — RF-DETR / YOLO | **nhãn train đã người duyệt** (pretrained rồi fine-tune) — **không học từ gold** | box + điểm tin cậy | chưa (56 nhãn) | **P0** |
| Open-vocabulary (Grounding DINO, OWLv2) ≠ few-shot prototype | pre-train + chữ / vài mẫu | box | nhóm thử: AP50 0,02–0,20 | P2 |
| Hình học / chu kỳ sợi | ước lượng hướng, chu kỳ, khe | vùng khe bất thường | chưa | P1 riêng spaced strand |
| Nhất quán thời gian (video) | các frame liên tiếp | gộp / lọc vết qua frame | chưa | P1 khi có metadata |

## 5. Tranh luận Andy ↔ Claude và phán quyết của 3 cố vấn
| Ý | Nội dung | Pilot | Grok | GPT | Phán quyết |
|---|---|---|---|---|---|
| **A1** (Andy) | vẽ mù dễ sai, không chuyên chọn tên lỗi; dùng model khác giúp dựng mẫu | đúng một phần | đồng ý một phần | sửa | **Nhận:** gold **một lớp** (không cần tên) + **hai bước** + trợ lý ngoài cuộc so; **không** bỏ thước độc lập |
| **A2** (Andy) | GPT đã tốt hơn; cải thiện local trước, thước sau | đúng một nửa | sửa | không đồng ý thứ tự | **Nhận** "đổi thuật toán"; **bác** "thước sau" → **song song** |
| **A3** (Andy) | mỗi họ khác bản chất, phải kiểm "học từ đâu", cải thiện đúng bản chất | đúng (điểm mạnh nhất) | đồng ý | đồng ý | **Nhận toàn bộ** |
| **C1** (Claude) | thước một lớp; lỗi người vẽ ngẫu nhiên → công bằng | đồng ý | đồng ý | **sửa** | **Nhận một phần:** lỗi người có thể **có hệ thống** → thêm vùng "không chắc" + chuyên gia kiểm mẫu khó |
| **C2** (Claude) | gold v1 lệch; không kết luận trên đó | đồng ý mạnh | đồng ý | đồng ý | **Nhận** |
| **C3** (Claude) | đường local chính = Stage 2 có giám sát | đồng ý mạnh nhất | ứng viên số 1 | đồng ý có điều kiện | **Nhận** — chưa chứng minh trên LineVue; nút thắt = nhãn |
| **C4** (Claude) | GPT nháp → người sửa → train; song song gold nhỏ; bỏ Qwen | đồng ý | có điều kiện (lô dương + âm) | cần bổ sung (vết sót, chia theo video) | **Nhận + điều kiện** |
| **C5–C6** | bản đồ so kho good, không so gold; detector không học từ gold | — | đồng ý | đồng ý | **Nhận** |
| **C7** (Claude) | sạch kho, ngưỡng chung, box sát | (= Q4 ưu tiên) | đồng ý, làm ngay | có điều kiện | **Nhận, sửa:** ngưỡng **riêng từng nguồn**; "~80 % kho bẩn" là suy rộng → **audit ngẫu nhiên** trước |
**Grok phê bình Claude:** lạc quan về tốc độ Stage 2 (56 nhãn) → nhận. **GPT phê bình chung:** chưa có định nghĩa lỗi chuyên gia; F1 không đo năng suất người duyệt; bootstrap phải theo **video / cáp**.

## 6. Phân tích
### 6.1 Cái đã chứng minh (dùng được để quyết)
- GPT ≫ Qwen trên cùng thước (ΔR +0,24 cùng đường; F1 0,44 vs 0,19) — lợi thế này lớn hơn nhiều mức lệch gold có thể giải thích (gold cũng nghiêng về GPT nhưng Qwen 0 nguồn → khoảng cách có thể bị phóng đại, nhưng không đảo chiều — V3).
- Qwen3-VL-4B zero-shot bão hoà: thêm câu hỏi / phóng / lật / gộp chỉ dịch F1 0,13 → 0,19.
- Đầu vào ảnh (cắt dải, phóng) và hậu xử lý (lọc + NMS) quan trọng hơn câu chữ.

### 6.2 Cái chưa chứng minh (không được dùng để quyết)
- "S2 + bản đồ" (0,58) hơn S2 (0,44) trên dữ liệu mới.
- Bản đồ đứng riêng "ngang GPT" (0,41–0,47).
- RF-DETR LineVue sẽ đạt GPT với X nhãn.
- spaced strand là "bất thường cấu trúc" (bằng chứng hiện có là vòng tròn).
- Cắt ô vuông 6× là cách tốt nhất cho SAM 3 trên LineVue.

### 6.3 Vì sao "song song" thay vì "thuật toán trước"
Cải thiện **dựa trên gold v1** sẽ tối ưu khớp với đáp án mà bản đồ tự soạn ("học tủ"). Không có thước độc lập thì không phân biệt được "thuật toán tốt hơn" với "khớp đáp án hơn". Nhưng thước độc lập **không phải điều kiện để bắt đầu** cải thiện — chỉ là điều kiện để **chọn và tuyên bố**. Vì vậy: cải thiện ngay trên dev; dựng thước độc lập nhỏ song song; khoá cấu hình → chấm **một lần**.

### 6.4 Vì sao Stage 2 là đường chính
Bản đồ bất thường chỉ biết "khác ảnh lành" (không tên, nhiều báo sai trên kết cấu xoắn); VLM local đã bão hoà; detector có giám sát học **đúng loại vết của khách** và chạy hoàn toàn local. Dataset công khai cho thấy ~300 box đủ ngang GPT ở miền dễ hơn → LineVue khó hơn, cần đo đường học (mốc 150–250 / 400–600 / 800–1.200 nhãn). Nút thắt là **công gom nhãn**, nên bắt đầu ngay; bản đồ đã sửa đóng vai **bổ sung vùng GPT sót** vào CVAT để model không chép chỗ sót của GPT.

## 7. Lộ trình đề xuất (chưa làm — Andy duyệt từng việc)
| # | Việc | Khi | Loại / cần | Sản phẩm |
|---|---|---|---|---|
| **V1** | Ước cỡ gold độc lập (bootstrap theo đơn vị / video trên gold v1, độ trùng TP giữa nguồn) | ngay | CPU · Andy "ok" | số ảnh / vết cần, pilot 30–50 có đủ không |
| **V5** | FID-008 v1.3: gold hai bước một lớp + vùng "không chắc" + giấu tên nguồn + chọn ảnh theo video / cáp ngoài train / kho / dev; chấm **một lần** nhiều nhánh đã khoá; cổng "vượt GPT" = ΔF1 KTC cặp > 0 trên tập độc lập, không tăng FP / Good; INCONCLUSIVE khi thiếu bằng chứng; spaced strand theo dõi riêng | tuần 1 | sửa FID + code + test · Andy duyệt | FID-008 v1.3 APPROVED |
| **V7** | Hỏi James / chuyên gia: định nghĩa lỗi (spaced strand, vết ố, "bất thường" vs "lỗi cần sửa") | tuần 1 | Andy gửi (gộp PA-046) | rubric defect / uncertain |
| **V2** | Kho ảnh lành **B0 / B1 / B2** × ngưỡng (phân vị / ảnh vs hiệu chỉnh riêng từng nguồn): Andy audit ngẫu nhiên phân tầng 60–100 / 526 ảnh → dựng lại DINOv2-kNN + PatchCore | tuần 1–2 | README EXP · công Andy ~1–2 giờ (V3) | FP / Good, recall@K, F1 dev |
| **V3** | SAM 3 **M0–M4** (cả khung · crop chữ nhật · vuông 6× / 3× + letterbox · vuông 6× + chuẩn hoá prompt), cùng box | tuần 1–2 | README EXP · GPU ngắn | mask IoU / Dice theo cỡ / lớp |
| **V4** | Stage 1 GPT S2 (+ bản đồ đã sửa) trên lô train có **cả dương + âm**; một phần ảnh Andy rà **không gợi ý**; ghi nguồn từng box → RF-DETR Small một lớp (batch nhỏ, mixed precision) | tuần 1–3 | FID-008 lệnh có sẵn · Andy chọn lô + giờ sửa | đường học đầu tiên (~56 → 150–250 nhãn) |
| **Gold** | Pilot gold mù 30–50 ảnh (theo V1, V5) → khoá 2–3 cấu hình → chấm **một lần** | tuần 2–3 | công Andy vẽ (~2–3 giờ, V3) | P / R / F1 + KTC theo video, FP / Good, thời gian duyệt |
| **V6** | EfficientAD (sau V2) | tuần 3+ | cài / checkpoint / licence · Andy duyệt (L4) | so B1 |
**Không làm:** thêm cấu hình Qwen zero-shot; tuyên bố "local ≈ GPT" hay "S2 + bản đồ thắng" từ gold v1; chuẩn hoá crop 6× trước V3; dùng gold để train.

## 8. Rủi ro
| Rủi ro | Mức | Giảm thiểu |
|---|---|---|
| Không có định nghĩa lỗi chuyên gia → nhãn và gold đều mơ hồ | cao | V7; vùng "không chắc" trong gold; spaced strand ngoài kết luận |
| Gold độc lập vẫn thiếu vết có hệ thống (người không chuyên) | cao | hai bước + trợ lý ngoài cuộc so + chuyên gia kiểm mẫu khó |
| Stage 2 chép chỗ sót của GPT | vừa | bản đồ đã sửa bổ sung vùng; ảnh rà không gợi ý; người thêm vết sót |
| Công gom nhãn lớn (một người) | vừa | đo thời gian duyệt; active sampling ảnh khó; mốc đường học |
| Chia / bootstrap sai đơn vị (frame cùng video) | vừa | chia + KTC theo video / cáp |
| F1 cao nhưng người duyệt chậm hơn | vừa | đo thời gian duyệt (thứ tự đối trọng) |

## 9. Câu hỏi Andy cần quyết
1. Duyệt **V1 + V5 + V7** để bắt đầu ngay?
2. Duyệt hướng **song song** (thay "thuật toán trước rồi mới thước")?
3. spaced strand: đồng ý **tạm không tính** vào kết luận thành công cho tới khi có định nghĩa?
4. Công Andy: audit kho ảnh lành (~1–2 giờ), vẽ gold mù pilot (~2–3 giờ), sửa nháp Stage 1 (theo lô) — lịch thế nào?

## 10. Nguồn
- Tư vấn: [CONS-039](../../consultations/LVL-CONS-039_20261022_LINEVUE_CAI_THIEN_MODEL_LOCAL_REQUEST.md) §2 (P1–P18, G1–G17, T1–T18), §3–§4; nguyên văn [LVL-CONS-039/](../../consultations/LVL-CONS-039/) (`pilot.md`, `grok.md`, `gpt.md`).
- Số liệu: EXP-041 [ladder.md](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/results/ladder.md) · [screen.md](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/results/screen.md) · README §4c–§4d · EXP-038 README §1 / §4 · EXP-031 README §2 / §4 · gold v1 `annotations.json` (provenance).
- Kiểm code bản đồ: `experiments/LVL-EXP-031_…/exp031.py` (`load_sets`, `run_dinov2`, `run_patchcore`) + `config.yaml`.
- Số dataset công khai: script + câu trả lời GPT 579 khung (chấm lại 22/10) · RF-DETR từ email 05/10 (V2).

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-22 | Tạo (Andy #1417 "viết báo cáo tổng hợp có phân tích kết luận cuối cùng"): tổng hợp kết quả EXP-031 / 037 / 038 / 041, kiểm code bản đồ, CONS-039 (3 nguồn), phán quyết tranh luận, phân tích, lộ trình V1–V7, rủi ro, câu hỏi cho Andy |
