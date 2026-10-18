# LVL-CONS-031 — Gợi ý nhãn lớp lỗi bằng ảnh mẫu (anchors) + cách đánh giá SAM 3 với gợi ý vị trí có nhiễu — xin tư vấn thiết kế
ID: LVL-CONS-031 | Version: v0.7 | Status: DRAFT | Date: 2026-10-18
Liên quan: [LVL-FID-015](../../features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v0.1 DRAFT · [LVL-EXP-025](../../../experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/README.md) v1.0 · [LVL-FID-012](../../features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3 · [LVL-FID-014](../../features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v1.0 · nguồn [20261018_andy_anchors_goi_y_nhan.md](../source/20261018_andy_anchors_goi_y_nhan.md) (#846–#849) · SRS-CS-001 · SRS §5b D-12 · PA-015 · CT-031
Nguồn được hỏi: (Andy gửi) Pilot · Grok · GPT — nguyên văn lưu ở `LVL-CONS-031/` (không sửa)

<!-- Andy #850 "viết consultation" (sau FID-015 v0.1). Cách gửi: Andy dán NGUYÊN §1 (tự đủ, chỉ số tổng hợp, không ảnh, không tên tệp).
     Dữ liệu nêu trong §1: Hydro = CableInspect-AD (công khai); LineVue chỉ số tổng hợp (QĐ 36 cho phép gửi AI ngoài). Gửi kèm (tuỳ chọn): FID-015 v0.1 Word. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi muốn gì từ bạn (3 sản phẩm)
1. **Phản biện thiết kế** §1.3 (gợi ý nhãn lớp bằng ảnh mẫu) và §1.4 (đánh giá SAM 3 với gợi ý có nhiễu): chỗ nào **sai / thiếu / thừa / rủi ro**, sửa thế nào.
2. **Trả lời 10 câu ở §1.6**, mỗi câu có **nguồn kiểm được** (bài báo / repo / tài liệu, năm, link); ghi rõ chỗ nào là ý kiến.
3. **Khuyến nghị cuối** (1 đoạn): duyệt để chạy, hay phải sửa gì trước; thứ tự làm.
Không cần code. Không đề xuất đổi pipeline chính (VLM tìm → SAM 3 mask → người sửa → train model riêng) hay dùng tập đánh giá đã khoá.

### 1.1 Bài toán
Hệ thống gán nhãn bán tự động cho **ảnh kiểm tra cáp điện công nghiệp**. Pipeline do trưởng dự án đặt: mỗi **lớp lỗi** được khai bằng *type, anchors, prompts* → VLM (Qwen3-VL, chạy tại máy) **tìm** lỗi (box / điểm) → **SAM 3** vẽ mask → người duyệt sửa nháp trong CVAT → đủ nhãn thì train model riêng, chỉ giữ khi tốt hơn trên **Gold** (người gán, không bao giờ train). Chủ dự án xác nhận **anchors = ảnh mẫu của lớp**. Phần cứng: 1 GPU 6 GB.
Hiện pipeline trả lời được **"lỗi ở đâu"** nhưng **chưa trả lời "lỗi loại gì"** (vd deposit, spaced strand…). Ý tưởng mới: dùng ảnh mẫu của từng lớp để **gợi ý nhãn lớp** cho vùng lỗi, người duyệt chỉ cần xác nhận / chọn trong top-3.

### 1.2 Hiện trạng (đã làm, không đổi)
- **Dataset thử có nhãn lớp (công khai, cáp cùng loại, 7 lớp):** phần TRAIN 3.296 khung, **2.452 lỗi** (box), **644 có mask** chuyên gia; theo lớp (lỗi / có mask / số lỗi vật lý độc lập): bent strand 108 / 30 / 11 · broken strand 381 / 116 / 21 · crushed 265 / 70 / 21 · deposit 398 / 111 / 27 · long scratch 292 / 89 / 16 · spaced strand 830 / 179 / 57 · welded strand 178 / 49 / 11. **Gold** (tập chấm đóng băng): 289 khung / 494 lỗi; khoảng 1 / 5 lỗi có mask. Lỗi nhiều khung từ video → chia và tính KTC **theo lỗi vật lý**, không theo khung.
- **Dataset khách thật (LineVue):** chỉ có nhãn cấp ảnh good / anomaly (2.230 ảnh), **chưa có tên lớp**; tên lớp sẽ do người đặt sau bước gom cụm + VLM gợi ý tên. Nhãn khách có lẫn (đã thấy ảnh "good" có vết lỗi) → có bước kiểm nhãn riêng; Gold LineVue gán mù, không hiện gợi ý máy.
- **Đặc trưng đã đo (phát hiện bất thường cấp ảnh trên LineVue, AUROC trong lượt chụp):** DINOv2-small patch kNN cả khung 0,845 · PatchCore 0,778 · AnomalyCLIP zero-shot 0,757 · DINOv2 trên dải cáp 0,746 · Qwen3-VL vision encoder + kNN 0,612–0,721. → DINOv2 là encoder mạnh nhất đã đo (cho bất thường, **chưa đo cho phân lớp**).
- **SAM 3 (thử khô, 8 lỗi có mask, số nhỏ — không kết luận):** box chuyên gia → mIoU 0,48; 1 điểm (có nhiễu) → 0,16; điểm + box vuông 20 % → 0,41. SAM 3 với 1 điểm hay tô cả sợi cáp với lỗi dài / mảnh.

### 1.3 Thiết kế đề xuất A — gợi ý nhãn lớp bằng ảnh mẫu (FID-015 v0.1)
1. **Luồng:** ảnh mẫu dương mỗi lớp (ảnh + mask / box) → cắt vùng → encoder → embedding chuẩn hoá L2 → **prototype lớp** = trung bình rồi chuẩn hoá. Vùng mới (mask SAM 3 hoặc box) → embedding → **cosine** tới mọi prototype → **top-3** + độ chênh top-1 / top-2 → trạng thái `suggest` / `uncertain` (cosine top-1 < τ hoặc chênh < δ — chỗ cho lớp mới chưa có ảnh mẫu) / `không phải lỗi?` (gần prototype "âm" hơn — ảnh mẫu âm khó).
2. **SAM 3 chỉ khoanh vùng**, không dùng embedding SAM 3 để so lớp (huấn luyện cho tách vật, không cho phân biệt lớp). Encoder: **DINOv2-small** (mặc định) + Qwen3-VL vision encoder (so sánh).
3. **Embedding vùng:** E-crop (cắt khung bao + lề m ∈ {0,25; 0,5} × cạnh box, CLS / trung bình token) · E-mask (encoder trên khung cắt có lề, **trung bình patch token nằm trong mask** — giảm nền).
4. **Dữ liệu:** dùng **hết** nhãn TRAIN; chia TRAIN **theo lỗi vật lý** 80 % làm ảnh mẫu / 20 % chọn tham số (encoder, E-crop / E-mask, lề, τ, δ); **Gold chấm một lần** sau khi khoá. Ảnh mẫu không bao giờ lấy từ Gold.
5. **Số ảnh mẫu K mỗi lớp:** đường cong K ∈ {1, 3, 5, 10, tất cả}, mỗi K rút 5 lần (ảnh mẫu thuộc các lỗi vật lý khác nhau).
6. **Chỉ số:** độ đúng **top-1 macro theo lớp** + **top-3**, KTC bootstrap theo lỗi vật lý; ma trận nhầm; tỉ lệ `uncertain` vs độ đúng khi `suggest`; mốc: đoán lớp đông nhất, ngẫu nhiên theo tỉ lệ lớp. Hai chế độ vùng: **oracle** (mask / box chuyên gia — đo riêng việc đặt tên) và **SAM 3** (đầu-cuối).
7. **Ranh giới:** máy gợi ý, người quyết; gợi ý không tạo Gold, không hiện khi gán Gold / kiểm nhãn; khách thật áp dụng sau khi người đặt tên lớp và chọn ảnh mẫu.

### 1.4 Thiết kế đề xuất B — đánh giá SAM 3 với gợi ý vị trí có nhiễu (đang chạy, xin ý kiến 2 điểm)
Mục đích: chọn **cách đổi 1 điểm (do VLM chỉ) thành prompt SAM 3**: G0 = 1 điểm · G1 = box vuông quanh điểm (cạnh 5 / 10 / 20 % cạnh ngắn ảnh) · G2 = điểm + box vuông. Gợi ý lấy từ **chuyên gia có nhiễu** (để tách lỗi SAM 3 khỏi lỗi VLM): điểm giữa mask chuyên gia dịch Gauss σ, 3 lần / lỗi; box chuyên gia xê dịch ±10 %; điểm rơi ra ngoài mask báo riêng. Nhánh phụ: điểm VLM thật **chỉ lấy điểm trúng lỗi**, báo riêng (lạc quan theo cấu tạo). Chọn trên tập chọn, chấm Gold một lần.
**Hai vấn đề phát hiện khi thử khô:** (a) tập chọn ban đầu (20 khung) chỉ có **8 lỗi có mask** → đề xuất đổi sang **toàn bộ ~644 mask TRAIN**; (b) với σ = 0,25 × cạnh ngắn box chuyên gia, **67 % điểm nhiễu rơi ra ngoài mask** (lỗi dài / mảnh: box rộng nhưng vết hẹp) → đề xuất σ theo **độ dày mask** (từ distance transform), vd σ = 0,5 × độ dày.

### 1.5 Nhận định của chúng tôi (để bạn phản biện)
- Lợi lớn nhất của A: người duyệt **xác nhận 1 cú bấm** khi top-1 đúng, chọn trong 3 khi top-3 đúng; đồng thời cờ `uncertain` gợi ý **lớp mới**.
- Rủi ro chính của A: **nhiễm nền / lượt chụp** (cùng lượt → cùng nền → đoán theo nền), **lớp mất cân bằng** (830 vs 108), **ít lỗi vật lý** ở vài lớp (11) → KTC rộng; người duyệt **neo theo gợi ý sai**.
- Prototype trung bình có thể kém khi một lớp có **nhiều dạng** (vd lỗi dài vs ngắn) → kNN tới từng ảnh mẫu hoặc nhiều prototype / lớp có thể tốt hơn.
- Ở B, chúng tôi nghĩ "nhiễu theo độ dày" thực tế hơn "nhiễu theo box", nhưng chưa chắc VLM lệch theo kiểu nào.

### 1.6 Câu hỏi (trả lời từng câu, dẫn nguồn)
1. **Prototype (trung bình) vs kNN tới từng ảnh mẫu vs nhiều prototype / lớp** cho phân lớp vùng lỗi ít mẫu: cái nào hợp với K = 1–10 và K = vài trăm? Có tiền lệ few-shot defect classification trên ảnh công nghiệp?
2. **Encoder:** DINOv2 (tự giám sát) vs CLIP / AnomalyCLIP (gắn chữ) vs encoder VLM cho **phân biệt lớp lỗi tinh vi** trên cáp — bằng chứng nào? Có nên thử thêm DINOv2 base / large trong 6 GB?
3. **Embedding vùng:** mask pooling patch token vs crop + CLS vs crop có lề — cách nào giảm nhiễm nền tốt nhất? Lề bao nhiêu?
4. **Nhiễm nền / lượt:** làm sao kiểm và giảm việc đoán lớp theo nền / lượt chụp (vd đánh giá anchors khác lượt với truy vấn, che nền)?
5. **`uncertain` / lớp mới (open-set):** đặt τ / δ thế nào (theo tỉ lệ uncertain, theo calibration, theo khoảng cách tới prototype gần nhất)? Có phương pháp open-set chuẩn cho few-shot?
6. **Đánh giá:** top-1 / top-3 macro + KTC theo lỗi vật lý có đủ không? Có nên báo thêm "giảm công người duyệt" ước tính — đo thế nào trước khi có pilot CVAT?
7. **Neo người duyệt:** hiện top-1 hay top-3, có hiện cosine không, để giảm việc người chấp nhận gợi ý sai? Có nghiên cứu về automation bias trong gán nhãn có gợi ý?
8. **Chuyển sang khách thật:** sau khi người đặt tên lớp, cần bao nhiêu ảnh mẫu / lớp và chọn thế nào (đa dạng lượt, mức độ lỗi) để tin được gợi ý?
9. **(B) Tập chọn:** đổi sang toàn bộ ~644 mask TRAIN (không cân bằng lớp) hay giữ ≤ 60 mask / lớp (379, cân bằng)? Báo macro theo lớp có đủ bù mất cân bằng?
10. **(B) Mức nhiễu:** σ theo cạnh ngắn box vs theo độ dày mask vs lấy mẫu **đều trong mask** (điểm luôn trúng) — cách nào mô phỏng sát lệch của VLM / người click? Có giao thức chuẩn khi đánh giá SAM / SAM 2 với điểm nhiễu (vd đánh giá tương tác nhiều click)?

### 1.7 Cách trả lời mong muốn
- Mỗi câu: trả lời ngắn → lý do → nguồn (tên bài / năm / link) → mức chắc chắn (cao / trung bình / thấp).
- Phần phản biện §1.3 / §1.4: bảng "điểm · đánh giá (đúng / sai / thiếu / thừa) · sửa".
- Kết thúc bằng **khuyến nghị cuối** (§1.0 mục 3).

## 2. Bảng đối chiếu
### 2a. Pilot (Copilot) — Andy #851, nguyên văn `LVL-CONS-031/pilot.md` (chép từ `Andy_Note/Pilot.md` 12:48:56, sha256 `7085FF79…` giống)
**Phán quyết:** dùng Hydro theo 3 tầng — **thư viện prototype** (nhiều prototype / lớp) · **"từ vựng" đặt tên** cho cụm LineVue · **hiệu chỉnh `uncertain`** từ gold Hydro; **không** train classifier 7 lớp Hydro rồi áp thẳng LineVue; hiện cho người duyệt **3 ảnh Hydro gần nhất**, không chỉ tên. **Nguồn:** **không có** (không bài, không link) — mọi ý là ý kiến (V3). Không trả lời 10 câu §1.6 theo từng câu; **không** nói gì về phần B (EXP-025).
| # | Ý Pilot | Claude kiểm | Đánh giá | Đề xuất |
|---|---|---|---|---|
| PL1 | **Nhiều prototype / lớp** (deposit: sáng / tối / nhỏ / phủ rộng…) thay 1 prototype | trùng lo ngại §1.5 ("lớp nhiều dạng"); dạng con không có nhãn → phải **gom cụm trong lớp** (vd k-means k ∈ {1, 3, 5}) hoặc kNN tới từng ảnh mẫu | **đúng, có giá trị** | FID-015 §3.3: thêm biến thể **nhiều prototype / lớp** (gom cụm trong lớp) + kNN; chọn trên A-dev |
| PL2 | Áp **prototype Hydro** cho vùng lỗi **LineVue** → top-3 "visual analogy", hợp Stage 0 | **(1) Licence:** Hydro = CC BY-NC-SA 4.0 **không thương mại** (DS-001 V0) → dùng ảnh / prototype Hydro trong pipeline giao khách là **rủi ro licence**, chỉ được nghiên cứu nội bộ · **(2)** QĐ 3 (Hydro chỉ dataset thử) + QĐ 30 (không dùng Hydro làm pretrain dự án khách) · **(3) Tự mâu thuẫn:** 1-NN tới prototype Hydro **chính là** classifier Hydro áp thẳng LineVue — cùng rủi ro "mọi thứ thành deposit" Pilot cảnh báo ở dưới; LineVue không có nhãn lớp để đo sai | **không nhận cho sản phẩm**; nhận làm **thử nội bộ** có đo sụp đổ | nếu Andy muốn: nhánh thử nội bộ "Hydro → LineVue" chỉ báo **phân bố top-1** trên vùng lỗi LineVue (sụp về 1–2 lớp = không dùng được) + người xem mẫu; cần Andy quyết (đổi QĐ 3 / 30 phạm vi nội bộ) |
| PL3 | Hydro làm **"từ vựng"**: Qwen xem 5 ảnh đại diện cụm LineVue + ảnh Hydro, hỏi "giống lớp Hydro nào" → gợi ý tên | ý hay cho FID-012 P3 (đặt tên); nhưng **neo tên theo taxonomy Hydro** — LineVue có thể có lớp không có ở Hydro (vd "ố màu kim loại" thấy ở `inspection_14`, DS-002) → tên Hydro gợi ý sai mà nghe hợp lý; cùng vấn đề licence nếu đưa ảnh Hydro vào công cụ giao khách | **nhận một phần** | P3: dùng **tên lớp Hydro (chữ, không ảnh)** làm danh sách gợi ý **có lựa chọn "khác / lớp mới"**; ảnh Hydro chỉ nội bộ; người quyết tên |
| PL4 | Hiệu chỉnh `uncertain` (δ = chênh top-1 − top-2) **từ gold Hydro**: đường cong chênh vs độ đúng | ý đường cong **đúng**; nhưng làm trên **gold** = chọn tham số trên gold → trái FID-015 §3.4 / §9 (gold chấm một lần) | **đúng ý, sai dữ liệu** | dựng đường cong chênh vs độ đúng trên **A-dev (TRAIN)**, khoá δ, rồi báo trên gold một lần; ghi: δ Hydro **không chuyển** sang LineVue (cosine đổi theo miền) |
| PL5 | Không train classifier 7 lớp Hydro áp thẳng LineVue (khác camera / ánh sáng / cách đặt tên → sụp về 1 lớp, như Qwen gọi "dirt" mọi thứ) | khớp FID-015 §2 / §9 + SRS-CS-012 | **đúng (xác nhận)** | — (áp cả cho PL2) |
| PL6 | Hiện cho người duyệt **3 ảnh mẫu gần nhất**, không chỉ tên lớp — "một ảnh mẫu tương tự thường có giá trị hơn một chữ" | ý giao diện tốt; giúp người duyệt tự kiểm gợi ý (giảm neo mù); ảnh mẫu phải là **anchors của chính dự án** (licence + miền) | **đúng, có giá trị** | FID-015 §3.6: thêm `nearest_anchors` (3 anchors gần nhất, id + cosine) vào đầu ra; CVAT hiện ảnh anchors của dự án |
### 2b. Grok — Andy #852, nguyên văn `LVL-CONS-031/grok.md` (chép từ `Andy_Note/GROK.md` 12:52:17, sha256 `73538772…` giống)
**Phán quyết:** *"Duyệt để chạy sau khi sửa 3 điểm bắt buộc"* — (1) thêm kNN / nhiều prototype · (2) B: tập chọn ~644 mask TRAIN + σ theo độ dày mask · (3) khoá cách chọn τ / δ (calibration trên tập chọn). Thứ tự: sửa FID → chạy **B trước** (đang dở) → A trên vùng oracle → A đầu-cuối → chỉ đưa vào giao diện khi top-3 chấp nhận được. Trả lời đủ 10 câu.
**Kiểm nguồn (WebSearch 2026-10-18):** **có thật (V1):** Aniraj et al., *Masking Strategies for Background Bias Removal in Computer Vision Models*, ICCVW 2023, arXiv:2308.12127 — nhưng kết luận của bài là **"early masking" (xoá nền ở ảnh đầu vào) cho OOD tốt nhất**, kèm ViT gộp patch token (GAP) — **không** phải riêng "mask pooling" như Grok tóm · Yang et al., *Self-Supervised Models Are Strong Industrial Few-Shot Defect Classification Learners*, ECCV 2024 Workshops (doi 10.1007/978-3-031-92805-5_20) — có thật, **chưa đọc nội dung** · Snell et al. 2017 Prototypical Networks (bài kinh điển). **Không link, chưa kiểm (V3):** DGPN (J. Intell. Manuf. 2026), FaNet (Measurement 2023), "Overall Positive Prototype for FSOR" (Pattern Recognition 2024), "Bias in the Loop", "Stuck on Suggestions" (2026), "MIT study 2025", "HQ-SAM / MedSAM noisy prompt protocols".
| # | Ý Grok | Claude kiểm | Đánh giá | Đề xuất |
|---|---|---|---|---|
| GK1 | Prototype trung bình yếu khi K nhỏ / lớp nhiều dạng → **kNN / nhiều prototype**; K vài trăm thì trung bình ổn | trùng Pilot PL1 + §1.5 | **đúng, 2 / 2 nguồn** | FID-015 §3.3: 3 cách — trung bình · nhiều prototype (gom cụm trong lớp) · kNN; chọn trên A-dev theo K |
| GK2 | Encoder **DINOv2-small** giữ; base / large sau | khớp EXP-031 + bài ECCVW 2024 (V1 tiêu đề) | đúng | giữ; Qwen encoder chỉ để so |
| GK3 | **E-mask** (mask pooling) ưu tiên hơn E-crop; lề 0,25–0,5 | bài ICCVW 2023 (V1): **early masking** (tô nền ở đầu vào) tốt nhất, gộp patch token đi kèm — tức cần **thêm** biến thể **E-early** (xoá / tô xám nền trong khung cắt rồi gộp token), không chỉ late pooling | **đúng hướng, sửa chi tiết** | §3.2: thêm **E-early**; so E-crop / E-mask / E-early trên A-dev |
| GK4 | Kiểm nhiễm nền: đánh giá **anchors khác lượt** với truy vấn, che / thay nền, so E-mask vs E-crop | khớp §6 + bài học EXP-030 (lượt chi phối) | đúng | §4: báo thêm độ đúng **cross-lượt** (anchors và truy vấn khác video) |
| GK5 | τ / δ: **calibration trên tập chọn** (percentile khoảng cách / temperature) | khớp sửa PL4 (A-dev, không gold) | đúng | §3.3: khoá τ / δ bằng đường cong chênh vs độ đúng trên A-dev; ghi quy tắc trước |
| GK6 | Top-1 / top-3 macro + KTC theo lỗi vật lý **đủ**; giảm công chỉ đo ở pilot CVAT, **không đặt KPI cứng trước** | trái mốc §5 "top-3 ≥ 0,8" (Claude tự đặt) | đúng | §5: bỏ mốc cứng → mô tả + Andy quyết sau khi xem số |
| GK7 | Automation bias: **hiện top-3, không hiện cosine** | nguồn không link (V3); hợp lý; ghép với Pilot PL6 (hiện ảnh mẫu gần nhất) | đúng một phần | giao diện: top-3 + ảnh anchors gần nhất, **ẩn số cosine** |
| GK8 | Khách thật: **≥ 5–10 ảnh mẫu / lớp**, đa dạng lượt + mức độ, không chọn theo điểm model | khớp Thiết kế A FID-014 (không chọn theo model) | đúng | §2 LineVue: anchors 5–10 / lớp, đa lượt, người chọn |
| GK9 | (B) đổi sang ~644 mask TRAIN, báo macro theo lớp | khớp đề xuất Claude | **đúng** | EXP-025 v1.1 |
| GK10 | (B) σ theo độ dày mask + **thêm "điểm lấy đều trong mask"** (tách lỗi SAM khỏi lệch vị trí) | độ dày khớp đề xuất Claude; "đều trong mask" là **ý mới**, rẻ — đo SAM khi điểm luôn trúng nhưng ở vị trí bất kỳ trong vết | **đúng, ý mới** | EXP-025 v1.1: thêm hạt **P-u** (đều trong mask, 3 lần) báo riêng |
| — | Chạy **B trước** (đang dở) | hợp lý: B không phụ thuộc A | đúng | thứ tự |
**Nhận định Claude:** Grok **sâu hơn Pilot**: trả lời đủ 10 câu, 2 nguồn kiểm được, **1 ý mới cho B** (điểm đều trong mask), đồng ý cả 2 sửa EXP-025. Tóm sai nhẹ bài ICCVW 2023 (early masking mới là tốt nhất) → thêm E-early. Nhiều nguồn không link.

### 2c. GPT — Andy #853, nguyên văn `LVL-CONS-031/gpt.md` (chép từ `Andy_Note/GPT.md` 12:52:49, sha256 `69BD322C…` giống)
**Phán quyết:** *"Duyệt để chạy thử nghiệm **sau khi sửa protocol**, không duyệt vô điều kiện"* — ưu tiên 1: phép đo **không rò theo lỗi / lượt chụp**; ưu tiên 2: **tách 3 nguồn sai** (định vị VLM · vẽ mask SAM 3 · phân lớp embedding); sau đó mới tối ưu encoder. Đề xuất chia 3 đợt: **A1** baseline rẻ (DINOv2-small; prototype + kNN; crop + mask pooling; K 1 / 3 / 5 / 10; chỉ TRAIN) · **A2** tổng quát (khác lượt, can thiệp nền, từng lớp, uncertain; thêm nhiều prototype / encoder khác chỉ khi A1 cho thấy cần) · **A3** prompt SAM 3 (= EXP-025).
**Kiểm nguồn (WebSearch 2026-10-18):** **có thật (V1):** Kücking et al. 2024, *Automation Bias in AI-Decision Support*, Stud. Health Technol. Inform. 317, doi 10.3233/SHTI240871 — 210 người, đo tỉ lệ đồng ý khuyến nghị AI sai; **lợi ích cảm nhận cao ↔ đồng ý sai nhiều hơn** (khớp tóm tắt GPT; miền y tế). Bài kinh điển có tên cụ thể (không cần kiểm lại): Snell 2017, Oquab 2023 (DINOv2), Radford 2021 (CLIP), Zhou ICLR 2024 (AnomalyCLIP), Jeong CVPR 2021 (FSOR), Carion 2025 (SAM 3). **Chưa tìm thấy:** Zhan, Zhou & Xu 2022 *Fabric defect classification using prototypical network…* (Computers in Industry, doi 10.1016/j.compind.2022.103628) — tìm kiếm không ra bài này (ra bài khác cùng chủ đề) → **chưa kiểm được**, không dựa vào. Chưa kiểm: Lian & Hua 2024 (SAM 2 dưới nước). GPT tự ghi rõ: nguồn chỉ là cơ sở phương pháp, **không** chứng minh phương án nào thắng trên Hydro.
| # | Ý GPT | Claude kiểm | Đánh giá | Đề xuất |
|---|---|---|---|---|
| GT1 | **Tách 3 nguồn sai**: định vị (VLM) · vẽ mask (SAM 3) · phân lớp (embedding) | đúng là cấu trúc FID-012 P1 / P2 + FID-015 vùng oracle vs SAM 3; GPT nói gọn thành nguyên tắc | **đúng, khung tốt** | FID-015 §0 + báo cáo: mỗi số ghi thuộc nguồn sai nào |
| GT2 | **Không suy độ đúng phân lớp từ AUROC bất thường** (DINOv2 0,845 là phát hiện, không phải phân lớp) | đúng — FID-015 v0.1 §3.2 viết "mạnh nhất đã đo" dễ hiểu nhầm | **đúng** | sửa câu chữ: "mạnh nhất cho phát hiện bất thường; phân lớp chưa đo" |
| GT3 | Qwen3-VL encoder: ghi rõ checkpoint / cách lấy feature / phiên bản | đúng (FID-013 §7 đã có quy ước) | đúng | §3.2 |
| GT4 | Mask pooling: patch token có trường nhìn rộng → token trong mask vẫn mang nền; mask mảnh → ít patch | điểm mới, đúng kỹ thuật (patch 14 px DINOv2 vs vết vài px); củng cố biến thể E-early (Grok / ICCVW 2023) | **đúng** | §3.2: E-crop (lề 0 / 0,25 / 0,5) · E-mask · E-early; ghi số patch trong mask, cảnh báo khi < 2 |
| GT5 | **Chia theo lỗi vật lý** + kiểm liên hệ lỗi ↔ video ↔ lượt; frame gần trùng không rơi 2 phía; lớp chỉ 11 lỗi → chọn tham số dễ quá khớp → **giới hạn số lựa chọn** | khớp FID-015 §2 (chia theo `unit`); thêm: kiểm `unit` Hydro có vắt qua 2 phía không (V0 khi chạy) + giới hạn lưới tham số | **đúng** | §2 + §3.4: kiểm rò theo unit + video; lưới chọn tối đa ~12 cấu hình, ghi số đã thử |
| GT6 | K: mỗi ảnh mẫu từ **một lỗi vật lý độc lập**; báo biến thiên giữa các lần rút | khớp §3.3 | đúng | thêm: báo độ lệch giữa 5 lần rút |
| GT7 | **"Gần prototype âm" ≠ "không phải lỗi"** — cần tập âm đại diện + hiệu chỉnh riêng | đúng: anchors âm PA-015 (1–3 / lớp) không đại diện cho "mọi thứ không phải lỗi" | **đúng, sửa thiết kế** | §3.3: **bỏ** trạng thái `not_defect?` khỏi v0.2; ghi lại làm việc sau (cần tập âm đại diện) |
| GT8 | `uncertain` tách 2: **`uncertain_known`** (chênh top-1 / top-2 nhỏ — mơ hồ giữa lớp đã biết) và **`possible_new_class`** (xa mọi prototype — có thể lớp mới); ngưỡng chọn theo **đường cong coverage–accuracy**, không theo "tỉ lệ uncertain đẹp"; cosine không phải xác suất | sửa chỗ yếu của v0.1 (§3.4 "uncertain ≤ 20 %" do Claude đặt); khớp Grok GK5 | **đúng** | §3.3 / §3.4: 3 trạng thái `suggest` / `uncertain_known` / `possible_new_class`; τ, δ chọn trên A-dev theo coverage–accuracy (Andy chốt điểm làm việc) |
| GT9 | Báo tối thiểu: top-1 macro + top-3 · ma trận nhầm + recall từng lớp · KTC theo lỗi · coverage–accuracy · **theo lượt / cáp** · theo K · oracle vs SAM 3 | mở rộng §4 | đúng | §4 |
| GT10 | Kiểm nhiễm nền: **khác lượt** · **can thiệp nền** (che / thay nền giữ vùng lỗi, xem đổi lớp không) · **đối chứng chỉ-cáp / chỉ-nền** · **nhầm lớp theo lượt** | sâu nhất 3 nguồn; khớp bài học EXP-030 (lượt chi phối AUROC) | **đúng, quan trọng** | §4 / A2: 4 phép kiểm này |
| GT11 | Giảm công: trước pilot chỉ là **ước lượng** (ghi rõ); pilot có đối chứng có / không gợi ý; đo thời gian, tỉ lệ sửa, **chấp nhận sai**, chất lượng nhãn cuối | khớp Grok GK6 | đúng | §5 + pilot CVAT sau |
| GT12 | Giao diện: top-3, **không hiện cosine thô**, nút **"không có lớp phù hợp"**, không tự nhận top-1, **lưu cả gợi ý ban đầu lẫn nhãn cuối**; pilot ngẫu nhiên hoá có / không gợi ý | ghép Pilot PL6 (ảnh mẫu gần nhất) + Grok GK7 | **đúng** | §3.6 + ghi chú giao diện |
| GT13 | LineVue: chưa thể có K cố định; người có chuyên môn đặt tên + xác minh ví dụ trước khi dựng bộ mẫu | khớp §2 | đúng | — |
| GT14 | (B) **644 mask ≠ 644 lỗi độc lập**; tập chính = toàn bộ mask TRAIN, thống kê theo lỗi; tập cân bằng ≤ 60 / lớp = **phân tích độ nhạy** | khớp Grok GK9 + đề xuất Claude; ý "độ nhạy cân bằng" mới, rẻ (cùng lần chạy, chỉ lọc khi tổng hợp) | **đúng** | EXP-025 v1.1: báo thêm bảng con ≤ 60 / lớp (EXP-003 tầng a) |
| GT15 | (B) **Không chọn một σ duy nhất**: giữ **nhiễu theo box** (benchmark hình học) **và** nhiễu theo độ dày (độ nhạy với lỗi mảnh) **và** điểm VLM thật (đầu-cuối, kể cả trượt); "điểm đều trong mask" chỉ là **oracle có điều kiện** | **khác** Grok + Claude (thay hẳn σ box bằng σ độ dày); GPT có lý: hai nhánh trả lời hai câu khác nhau, chạy thêm rẻ | **đúng — nhận** | EXP-025 v1.1: 2 nhánh nhiễu (box, độ dày) + P-u (oracle) + Q (VLM thật); **quy tắc chọn G: phải thắng G0 (KTC > 0) ở CẢ 2 nhánh nhiễu**, không thì giữ G0 (bền hơn chọn theo 1 nhánh) |
| GT16 | (B) Q-hit: chỉ báo là **có điều kiện trúng** + **báo tỉ lệ VLM trúng lỗi trên toàn bộ** | code đã ghi `defects_hit / defects` mỗi model (V0 `qhit_hints`) | đúng (đã có) | báo cáo đặt tỉ lệ trúng cạnh số Q-hit |
| GT17 | (B) Box xê dịch: báo theo **lệch tâm, lệch kích thước, IoU box**, không chỉ "±10 %" | đúng, rẻ (tính từ hints đã lưu) | đúng | EXP-025 v1.1: ghi IoU(box nhiễu, box gold) mỗi lần |
**Nhận định Claude:** GPT **sâu nhất 3 nguồn** — chỉ ra 3 chỗ thiết kế sai / yếu thật mà Pilot / Grok không thấy: `not_defect?` từ prototype âm (GT7), ngưỡng uncertain theo tỉ lệ đẹp (GT8), và **thay hẳn** nhiễu box (GT15); thêm bộ kiểm nhiễm nền đầy đủ nhất (GT10). Nguồn cụ thể, phần lớn kiểm được; 1 bài không tìm thấy (Zhan 2022) — GPT không dựa nặng vào nó.

### 2d. Tổng hợp 3 nguồn (Claude) — đề xuất sửa
**Xếp hạng:** **GPT** (sâu, nguồn cụ thể, 3 lỗi thiết kế thật) > **Grok** (đủ 10 câu, 1 ý mới cho B, 2 nguồn kiểm được) > **Pilot** (2 ý giao diện / nhiều prototype tốt; ý trung tâm vướng licence; không nguồn). Phán quyết chung: **cả 3 cho chạy sau khi sửa protocol**; không ai đề nghị đổi pipeline.
**FID-015 v0.1 → v0.2 (F1–F10):**
| # | Sửa | Nguồn |
|---|---|---|
| F1 | 3 cách so lớp: prototype trung bình · **kNN** · **nhiều prototype / lớp** (gom cụm trong lớp, 2–4) | Pilot PL1, Grok GK1, GPT câu 1 (3 / 3) |
| F2 | Embedding vùng: E-crop (lề 0 / 0,25 / 0,5) · E-mask · **E-early** (xoá nền đầu vào); ghi số patch trong mask | Grok GK3 + ICCVW 2023 (V1), GPT GT4 |
| F3 | Trạng thái `suggest` / **`uncertain_known`** / **`possible_new_class`**; **bỏ `not_defect?`** (cần tập âm đại diện — việc sau) | GPT GT7, GT8 |
| F4 | τ / δ chọn trên A-dev theo **đường cong coverage–accuracy** (bỏ "uncertain ≤ 20 %"); cosine không phải xác suất | GPT GT8, Grok GK5, Pilot PL4 (đã sửa: không gold) |
| F5 | Chia theo lỗi vật lý + **kiểm rò unit ↔ video**; **giới hạn lưới chọn** (~12 cấu hình), ghi số đã thử; K: mỗi mẫu một lỗi, báo biến thiên giữa lần rút | GPT GT5, GT6 |
| F6 | Chỉ số: + ma trận nhầm, recall từng lớp, coverage–accuracy, **theo lượt**, theo K, oracle vs SAM 3; **bỏ mốc cứng top-3 ≥ 0,8** | GPT GT9, Grok GK6 |
| F7 | Kiểm nhiễm nền (A2): **khác lượt** · **can thiệp nền** · **chỉ-cáp / chỉ-nền** · nhầm lớp theo lượt | GPT GT10, Grok GK4 |
| F8 | Đầu ra + giao diện: top-3 + **3 anchors gần nhất (ảnh dự án)**, **ẩn cosine**, nút "không có lớp phù hợp", lưu gợi ý ban đầu + nhãn cuối | Pilot PL6, Grok GK7, GPT GT12 |
| F9 | Thứ tự 3 đợt: **A1** baseline rẻ → **A2** tổng quát / nhiễm nền → (A3 = EXP-025); thêm encoder / nhiều prototype chỉ khi A1 cho thấy cần | GPT §4, Grok |
| F10 | Câu chữ: DINOv2 "mạnh nhất cho **phát hiện bất thường**, phân lớp chưa đo"; ghi checkpoint Qwen encoder; Hydro **không** làm thư viện cho LineVue (CC BY-NC-SA 4.0) — tên lớp Hydro dạng chữ chỉ là gợi ý cho P3, có "lớp mới" | GPT GT2 / GT3, Pilot PL2 / PL3 (đã sửa) |
**EXP-025 v1.0 → v1.1 (E1–E6):**
| # | Sửa | Nguồn |
|---|---|---|
| E1 | Tập chọn = **toàn bộ mask TRAIN** (~644), KTC theo lỗi vật lý; bảng con ≤ 60 / lớp = độ nhạy | Grok GK9, GPT GT14 (2 / 2 + Claude) |
| E2 | **2 nhánh nhiễu**: σ theo cạnh box (giữ — benchmark hình học) **và** σ = 0,5 × độ dày mask (distance transform — độ nhạy lỗi mảnh); mỗi nhánh 3 lần / lỗi; báo trong / ngoài mask | GPT GT15 (Grok + Claude muốn thay → GPT thuyết phục hơn: chạy cả hai) |
| E3 | Hạt **P-u** = điểm đều trong mask (oracle có điều kiện), báo riêng | Grok GK10, GPT GT15 |
| E4 | **Quy tắc chọn G:** cách nào thắng G0 (KTC chênh > 0) ở **cả 2 nhánh nhiễu** → chọn mIoU trung bình cao nhất; không có → G0 | Claude (gộp GPT GT15) |
| E5 | Q-hit báo cạnh **tỉ lệ VLM trúng lỗi / tổng lỗi** | GPT GT16 (code đã có) |
| E6 | Box nhiễu: ghi IoU(box nhiễu, box gold) + lệch tâm | GPT GT17 |
Ước GPU EXP-025 v1.1: ~644 lỗi × (B0, B-n, P0 + 2 nhánh × 3 lần × 7 cách + P-u 3 × 7) ≈ 644 × 66 ≈ 42.000 prompt × ~0,5 s ≈ **5–6 giờ** (V3 theo nhịp thử khô) → đề xuất: chạy qua đêm, hoặc giảm P-u còn G0 + cách thắng.

### 2e. Grok rà lần cuối FID-015 v0.2 (Andy #858, nguyên văn `LVL-CONS-031/grok_r2_fid015v02.md`, chép từ `Andy_Note/GROK.md` 13:09:34, sha256 `43701D25…`)
**Phán quyết Grok:** *"Có thể duyệt FID-015 v0.2"* nếu Andy trả lời 4 câu §11 theo khuyến nghị + bổ sung 2 điểm nhỏ; *"không phát hiện lỗi logic nghiêm trọng hay mâu thuẫn với FID-012 / 013 / 014"*. Không nguồn mới (rà nội bộ).
| # | Ý Grok | Claude kiểm | Đánh giá | Đề xuất |
|---|---|---|---|---|
| GR1 | `patches_in_mask` < 3 → **fallback E-crop hoặc loại khỏi chỉ số chính** | đúng là lỗi mảnh (long scratch, spaced, bent) dễ chỉ còn 1–2 patch 14 px; nhưng **loại khỏi chỉ số chính** sẽ bỏ đúng nhóm lỗi khó → số **lạc quan** (trái tinh thần báo mọi trường hợp) | **đúng vấn đề, sửa cách xử lý** | khi < 3 patch → **fallback E-crop cho vùng đó, vẫn tính vào chỉ số chính**, gắn cờ `low_patch_count`, báo riêng nhóm này. Kèm: **cắt khung giữ tỉ lệ + đệm xám** khi đổi cỡ vào encoder (v0.2 chưa ghi — vết dài mảnh bị méo nếu ép vuông) |
| GR2 | **S-multi chỉ chạy khi lớp có ≥ 8 anchors** sau chia (bent / welded chỉ 11 lỗi vật lý) | v0.2: "≥ 2 × số cụm" (2–4 cụm → 4–8); Grok chặt hơn, đơn giản hơn; thực tế S-multi chỉ ở K = 10 / tất cả | đúng | khoá: S-multi khi lớp ≥ 8 anchors **và** ≥ 2 anchors / cụm; lớp không đủ → báo "không áp dụng" (không lùi lặng lẽ về S-proto) |
| GR3 | Đường cong K: báo **mean + std** top-1 / top-3 giữa 5 lần rút, nhất là K = 1 / 3 | đã có (§3.4 "trung bình **và** độ lệch") | xác nhận | ghi rõ "std" trong bảng §4 |
| GR4 | Q-sam chỉ sau khi EXP-025 khoá | đã có (§3.5, §8 bước 5) | xác nhận | — |
| GR5 | "Giảm công" chỉ là estimate tới pilot | đã có (§4) | xác nhận | — |
| GR6 | 4 câu §11 hợp lý, trả lời theo khuyến nghị | — | — | Andy chốt |
**Nhận định Claude:** Grok xác nhận v0.2 đã hấp thụ đủ tư vấn; 2 điểm siết có giá trị — nhận GR2 nguyên, nhận GR1 **có sửa** (fallback, **không** loại khỏi chỉ số chính) + thêm quy tắc cắt giữ tỉ lệ. Đủ điều kiện để Andy duyệt → **v1.0 APPROVED** = v0.2 + GR1 (bản Claude) + GR2 + GR3 chữ + 4 câu §11.

### 2f. GPT rà lần cuối FID-015 v0.2 (Andy #859, nguyên văn `LVL-CONS-031/gpt_r2_fid015v02.md`, chép từ `Andy_Note/GPT.md` 13:10:21, sha256 `7807C2DC…`)
**Phán quyết GPT:** *"duyệt có điều kiện"* — được chuẩn bị code CPU sau khi sửa **2 lỗi P0**; checklist 6 mục trước APPROVED. GPT tự ghi: chỉ kiểm nhất quán nội bộ, không chứng nhận trích dẫn.
| # | Ý GPT | Claude kiểm (V0 trên FID-015 v0.2) | Đánh giá | Đề xuất v1.0 |
|---|---|---|---|---|
| GP1 (P0) | **Lưới không khớp trần 15:** E-crop "CLS hoặc trung bình patch" × 3 lề = 6, + E-mask + E-early = **8 embedding × 3 cách = 24** > 15 | đúng: §3.2 v0.2 viết "lấy CLS **hoặc** trung bình mọi patch token" — mơ hồ, §3.4 lại nói "5 embedding" | **lỗi thật — Claude + Grok sót** | khoá **E-crop = CLS** (3 lề: 0 / 0,25 / 0,5) + E-mask + E-early = **đúng 5 embedding × 3 cách = 15**; liệt kê 15 cấu hình theo mã trong FID |
| GP2 (P0) | **K = 10 không khả thi** cho bent / welded: 11 lỗi vật lý × 80 % ≈ 8–9 trong A-anchor; mỗi anchor một lỗi khác nhau → không đủ 10 | đúng (V0 §2: bent 11, welded 11 lỗi vật lý) | **lỗi thật — Claude + Grok sót** | **K ∈ {1, 3, 5, tất cả}** cho mọi lớp; "tất cả" = mọi lỗi (mọi frame) trong A-anchor, **không phải rút ngẫu nhiên**; báo số lỗi vật lý thực có mỗi lớp ở mỗi K; cấm lấy nhiều anchor cùng lỗi để đủ K |
| GP3 (P1) | Ghi rõ vai trò: **A-anchor** = nguồn duy nhất của anchors · **A-dev** = chọn embedding / cách so / ngưỡng, **không** làm anchors · **Gold** chỉ chấm sau khi khoá | v0.2 có ý nhưng rải rác (§2, §3.4); "dùng hết nhãn TRAIN" dễ hiểu là mọi lỗi đều làm anchor | đúng | §2: bảng 3 vai trò + cấm dùng chéo |
| GP4 (P1) | **Không gộp Q-oracle mask và box**: box chứa nhiều nền hơn → chênh phản ánh chất lượng vùng, không chỉ phân lớp; báo riêng Q-oracle-mask / Q-oracle-box / Q-sam trên nhóm đối chiếu hợp lệ | đúng (Hydro gold: ~105 / 494 có mask) | **đúng, quan trọng** | §3.5 / §4: 3 bảng riêng; không đọc chênh giữa nhóm như một biến |
| GP5 | dHash A-anchor ↔ A-dev: **ngưỡng + cách xử lý** phải định nghĩa trong README / test | v0.2 chỉ "phát hiện → dừng, chia lại" | đúng | §2: ngưỡng **dHash ≤ 2 bit** (như DS-002) → cặp vắt hai phía thì **chuyển cả lỗi vật lý phía A-dev sang A-anchor** (quy tắc xác định, ghi sổ); test |
| GP6 | `patches_in_mask` < 2: định nghĩa hành vi, không coi embedding đó đáng tin | trùng Grok GR1 | đúng | gộp: < 3 patch → fallback E-crop, vẫn tính, cờ `low_patch_count`, báo riêng |
| GP7 | `possible_new_class` chỉ là cờ rà soát — điểm thấp có thể do hình thái khác của lớp đã biết hoặc vùng kém | khớp v0.2 ("chỉ là cờ") | xác nhận | thêm câu nguyên nhân khả dĩ |
| GP8 | Lớp ~11 lỗi vật lý → KTC rất bất ổn; A-dev chỉ ~2 lỗi / lớp mỏng | đúng — Claude bổ sung: A-dev bent / welded ≈ 2 lỗi vật lý → chọn tham số gần như dựa vào 5 lớp còn lại | đúng | §4: cảnh báo + báo "chưa đủ kết luận" khi < 5 lỗi vật lý ở A-dev / gold của lớp |
| GP9 | Ảnh anchors hiển thị đúng **phiên bản** bộ anchors đang chạy | đúng, rẻ | đúng | §3.6: `anchors_version` kèm mỗi ảnh hiện |
| GP10 | Giữ các ranh giới: không suy phân lớp từ AUROC; Q-oracle ≠ đầu-cuối; không tuyên bố giảm công trước pilot; Hydro không làm anchors LineVue | đã có | xác nhận | — |
**Nhận định Claude:** GPT bắt được **2 lỗi P0 thật** (lưới 24 ≠ 15; K = 10 không chạy được ở 2 lớp) mà Claude viết sai và Grok bỏ qua; 2 điểm P1 (vai trò A-anchor / A-dev / Gold; tách Q-oracle mask / box) đều đúng. Kết hợp Grok §2e: **v1.0 = v0.2 + GP1 + GP2 + GP3 + GP4 + GP5 + (GR1 / GP6 gộp) + GR2 + GP7 / GP8 / GP9 + 4 câu §11** (§11 câu 3 đổi thành K {1, 3, 5, tất cả}).

### 2g. Truy vết từng ý → FID-015 v0.3 (Andy #864 "muốn chắc chắn Claude đã cập nhật đủ tất cả ý kiến phản biện và kết luận cuối cùng vào FID")
Phần B (GK9, GK10, GT14–GT17) thuộc **EXP-025 v1.1**, không thuộc FID-015 — đã vào README EXP-025 v1.1 (E1–E6). Lần đối chiếu này phát hiện **1 ý sót: GT3** (ghi checkpoint / cách lấy feature encoder Qwen) → đã bổ sung §3.2.
| Ý | Kết luận đối chiếu | Vị trí FID-015 v0.3 |
|---|---|---|
| PL1 nhiều prototype / lớp | nhận | §3.3 S-multi |
| PL2 Hydro làm thư viện cho LineVue | **không nhận** (CC BY-NC-SA, QĐ 3 / 30, tự mâu thuẫn) | §0, §9 |
| PL3 Hydro "từ vựng" tên | nhận một phần (tên chữ + "lớp mới", người quyết) | §0 |
| PL4 đường cong δ | nhận, chuyển sang A-dev (không gold) | §3.4 |
| PL5 không classifier Hydro → LineVue | nhận | §0 |
| PL6 hiện 3 ảnh mẫu gần nhất | nhận | §3.6 |
| GK1 kNN / nhiều prototype | nhận | §3.3 |
| GK2 DINOv2-small, base / large sau | nhận | §3.2 |
| GK3 E-mask / E-early | nhận (sửa theo ICCVW 2023: thêm E-early) | §3.2 |
| GK4 kiểm khác lượt / che nền | nhận | §4 A2 |
| GK5 τ / δ trên tập chọn | nhận | §3.4 |
| GK6 không KPI cứng | nhận | §5 |
| GK7 top-3, ẩn cosine | nhận | §3.6 |
| GK8 LineVue 5–10 anchors / lớp, đa lượt | nhận | §2 |
| GT1 tách 3 nguồn sai | nhận | §0, §3.5 |
| GT2 không suy phân lớp từ AUROC | nhận | §3.2 |
| GT3 ghi checkpoint / cách lấy feature Qwen | nhận — **bổ sung ở lần đối chiếu này** | §3.2 |
| GT4 patch token mang nền, mask mảnh ít patch | nhận | §3.2 (patch ≥ 50 %, < 3 → fallback) |
| GT5 chia theo lỗi vật lý, kiểm rò, giới hạn lưới | nhận | §2, §3.4 |
| GT6 mỗi anchor một lỗi, độ lệch giữa lần rút | nhận | §3.4 |
| GT7 bỏ "không phải lỗi" | nhận | §3.3, §9 |
| GT8 uncertain_known / possible_new_class, coverage–accuracy | nhận | §3.3, §3.4 |
| GT9 bộ chỉ số tối thiểu | nhận | §4 |
| GT10 4 kiểm nhiễm nền | nhận | §4 A2 |
| GT11 giảm công = estimate tới pilot có đối chứng | nhận | §4 |
| GT12 giao diện (nút "không có lớp phù hợp", lưu gợi ý + nhãn cuối, pilot có / không gợi ý) | nhận | §3.6, §4 |
| GT13 LineVue: người có chuyên môn đặt tên + xác minh | nhận | §2 |
| GPT §4 3 đợt A1 / A2 / A3 | nhận | §8 |
| GR1 ít patch | nhận có sửa (fallback, vẫn tính) + cắt giữ tỉ lệ | §3.2 |
| GR2 S-multi ≥ 8 | nhận | §3.3 |
| GR3 mean + std giữa lần rút | nhận | §3.4, §4 |
| GR4 Q-sam sau EXP-025 | nhận | §3.5, §8 |
| GR5 giảm công = estimate | nhận | §4 |
| GR6 4 câu §11 | trình Andy | §11 |
| GP1 (P0) lưới 24 ≠ 15 | nhận — E-crop = CLS, liệt kê 15 | §3.2, §3.4 |
| GP2 (P0) K = 10 không khả thi | nhận — K {1, 3, 5, tất cả} | §3.4 |
| GP3 vai trò A-anchor / A-dev / Gold | nhận | §2 bảng vai trò |
| GP4 tách Q-oracle mask / box | nhận | §3.5, §4 |
| GP5 dHash ngưỡng + xử lý | nhận (≤ 2 bit, chuyển lỗi A-dev → A-anchor) | §2 |
| GP6 < 2 patch | gộp với GR1 | §3.2 |
| GP7 possible_new_class chỉ là cờ | nhận | §3.3 |
| GP8 lớp ~11 lỗi bất ổn | nhận | §2, §4 |
| GP9 anchors_version mỗi ảnh hiện | nhận | §3.6 |
| GP10 giữ ranh giới tuyên bố | nhận | §0, §4 |
**Kết luận đối chiếu:** mọi ý thuộc phạm vi FID-015 đều có vị trí trong v0.3 (1 ý sót GT3 đã bổ sung); 1 ý không nhận (PL2) có lý do ghi ở §0 / §9; phần B nằm ở EXP-025 v1.1.

**Nhận định Claude (Pilot):** Pilot có **2 ý tốt** (nhiều prototype / lớp; hiện ảnh mẫu gần nhất) + **1 ý đúng nhưng dùng sai dữ liệu** (đường cong δ → A-dev, không gold). Ý trung tâm (dùng Hydro làm thư viện cho LineVue) **vướng licence không thương mại** và **tự mâu thuẫn** với cảnh báo của chính Pilot. Không nguồn; bỏ trống phần B và 10 câu.

## 3. Kết luận + việc (chờ Andy)
- Sau tư vấn: Claude đối chiếu → đề xuất sửa FID-015 v0.2 + quyết 2 điểm EXP-025 → Andy duyệt.

## 4. Không nhận — vì sao
(điền sau khi có trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.7 | 2026-10-18 | Andy #864: §2g truy vết từng ý (Pilot / Grok / GPT, 2 vòng) → mục FID-015 v0.3; phát hiện + bổ sung 1 ý sót (GT3) |
| v0.6 | 2026-10-18 | Andy #859: §2f GPT rà lần cuối FID-015 v0.2 — "duyệt có điều kiện": **2 lỗi P0 thật** (lưới 8 × 3 = 24 ≠ 15; K = 10 không khả thi bent / welded) + P1 (vai trò A-anchor / A-dev / Gold; tách Q-oracle mask / box) + 6 điểm phụ; danh sách v1.0 gộp Grok §2e |
| v0.5 | 2026-10-18 | Andy #858: §2e Grok rà lần cuối FID-015 v0.2 — "có thể duyệt" + 2 điểm siết (patch < 3 → nhận có sửa: fallback E-crop, không loại khỏi chỉ số chính, + cắt giữ tỉ lệ; S-multi ≥ 8 anchors → nhận) |
| v0.4 | 2026-10-18 | Andy #853: §2c GPT (17 ý; kiểm web: Kücking 2024 có thật, Zhan 2022 không tìm thấy) + §2d tổng hợp 3 nguồn (GPT > Grok > Pilot): FID-015 sửa F1–F10, EXP-025 sửa E1–E6 (2 nhánh nhiễu, chọn G phải thắng ở cả 2, P-u, toàn bộ mask TRAIN); ước GPU ~5–6 h |
| v0.3 | 2026-10-18 | Andy #852: §2b Grok (10 câu + 3 sửa bắt buộc; kiểm nguồn web: ICCVW 2023 arXiv:2308.12127 + ECCVW 2024 có thật — bài 2023 nói early masking tốt nhất → thêm E-early; ý mới điểm đều trong mask cho B; đồng ý 644 mask + σ độ dày; bỏ KPI cứng) |
| v0.2 | 2026-10-18 | Andy #851: §2a Pilot (6 ý: nhận nhiều prototype / lớp, ảnh mẫu gần nhất; đường cong δ → A-dev không gold; không nhận Hydro làm thư viện cho LineVue — licence CC BY-NC-SA không thương mại + tự mâu thuẫn; không nguồn, bỏ trống phần B) |
| v0.1 | 2026-10-18 | Request — Andy #850 "viết consultation" sau FID-015 v0.1 (#849); gồm A (FID-015) + B (2 điểm EXP-025 từ thử khô GPU); số V0 Hydro TRAIN / LineVue / EXP-031 / EXP-025 dry20 |
