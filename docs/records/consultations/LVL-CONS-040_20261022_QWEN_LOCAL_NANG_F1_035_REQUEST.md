# LVL-CONS-040 — Qwen3-VL-4B tại chỗ: nâng tìm vùng LineVue từ F1 0,194 lên ≥ 0,35 — xin tư vấn sâu
ID: LVL-CONS-040 | Version: v0.6 | Status: DRAFT | Date: 2026-10-22
Liên quan: [EXP-041](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4 / §4c / §4d ([ladder.md](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/results/ladder.md), [screen.md](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/results/screen.md), [config.yaml](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/config.yaml)) · [EXP-038](../../../experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md) (gold v1, GPT S2) · [EXP-037](../../../experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/README.md) (câu hỏi A-box) · [EXP-031](../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) · [CONS-039](LVL-CONS-039_20261022_LINEVUE_CAI_THIEN_MODEL_LOCAL_REQUEST.md) (§1.8 thiếu phương án "Qwen xác minh vùng") · [FID-017](../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) v0.3 (không có vai trò Qwen) · Andy #1425–#1427
Nguồn được hỏi: (Andy gửi) **GPT · Grok · Pilot** — nguyên văn lưu ở `LVL-CONS-040/` (không sửa).

<!-- Andy #1427 (2026-10-22): "làm ngay tôi cần các tư vấn tư vấn sâu về cải thiện qwen trước hiện nay a11 là 0.19 phải nâng lên min 0.35".
     Bối cảnh #1425–#1426: CONS-039 §1.8 Q1 chỉ có (a) bản đồ + SAM 3 · (b) mở từ vựng · (c) VLM local khác · (d) Stage 2 · (e) kết hợp
     → KHÔNG có "bản đồ đề xuất → Qwen xác minh", "Qwen trên đường S2", "fine-tune Qwen" → câu "dừng Qwen" của 3 AI chỉ áp cho Qwen tự tìm box.
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ — không tên tệp, không mã nội bộ). Dữ liệu: LineVue được phép gửi AI ngoài (QĐ 36); chỉ số tổng hợp, không ảnh.
     Số trong §1: V0 = đọc từ EXP-041 README §4–§4d + config.yaml, EXP-038 README, EXP-031 README trong phiên 2026-10-22-03; GPU = nvidia-smi
     (RTX 2060 6144 MiB). Số dataset công khai (RF-DETR 311 box ≈ GPT) = V2 (email 05/10, chưa chạy lại). -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi cần gì từ bạn
Chúng tôi làm công cụ **gán nhãn bán tự động** cho ảnh kiểm tra cáp điện của một khách hàng (gọi là LineVue). Mô hình ngôn ngữ–thị giác **chạy tại chỗ** của chúng tôi là **Qwen3-VL-4B-Instruct**; tốt nhất hiện nay chỉ đạt **F1 tìm vùng 0,194** trên 50 ảnh dev, trong khi GPT (API) đạt **0,441**. Chủ dự án đặt mục tiêu: **nâng Qwen tại chỗ lên tối thiểu F1 0,35** trước khi chuyển trọng tâm sang việc khác. Ở vòng tư vấn trước, các phương án chúng tôi đưa ra **không có** cách dùng Qwen theo vai trò khác (ví dụ xác minh vùng do mô hình khác đề xuất, hay fine-tune) — nên lần này xin bạn **tư vấn sâu riêng về Qwen**:
1. **Chẩn đoán** (§1.3–§1.5): vì sao Qwen kém — năng lực model, cách đưa ảnh, cách hỏi, lượng tử hoá, hay vai trò sai? Số nào đáng tin, số nào không.
2. **Các cách nâng Qwen** (§1.6 Q1–Q8): với mỗi cách — cơ chế vì sao có thể giúp, **ước lượng F1 có thể đạt** (ghi rõ là ý kiến), công / GPU, rủi ro, cách đo.
3. **Xếp hạng** các cách theo khả năng đạt **F1 ≥ 0,35 với P ≥ 0,3** trên 6 GB, và nói thẳng nếu bạn cho rằng **0,35 không khả thi với Qwen3-VL-4B** ở mọi cách.
4. **Kế hoạch 1–2 tuần** (≤ 1 trang): thứ tự thử, tiêu chí dừng ghi trước, đo gì.
5. **Chỉ ra chỗ chúng tôi có thể sai** — trong số liệu, cách đo, cách suy luận.
Mỗi ý ghi **mức chắc chắn** (cao / vừa / thấp); dẫn nguồn (bài báo / repo / tài liệu) thì ghi **năm + link**, đừng dẫn nguồn không chắc có thật; tách "ý kiến" với "có nguồn".

### 1.1 Bài toán và ràng buộc
- Ảnh: khung **1920 × 1080** trích từ video quay dọc **sợi cáp điện xoắn**; cáp chiếm một dải hẹp (rộng ~355–525 px), phần còn lại là nền. Vết lỗi **nhỏ** (cạnh ngắn trung vị ~42 px), **mảnh**, **mờ** trên kết cấu sợi xoắn lặp lại.
- Thước "**tìm vùng**": P / R / F1 **không xét lớp**, ghép 1-1 (Hungarian) theo IoU box ≥ 0,3, KTC 95 % bootstrap theo đơn vị vật lý. Mục tiêu: **F1 ≥ 0,35**; cổng cho nháp vào công cụ gán nhãn: P ≥ 0,5 và R ≥ 0,3.
- Phần cứng: **1 GPU RTX 2060 6 GB** (Windows). Qwen3-VL-4B chạy **lượng tử 4-bit NF4**, tính toán fp16, sinh tham lam (`do_sample = false`), `max_new_tokens` 512, `max_pixels` ~1,0 MP; VRAM ≤ 3,6 GB mỗi ô; 2,8–4,1 s / ô. Qwen + SAM 3 cùng lúc vẫn vừa 6 GB.
- Nhãn có thể dùng để huấn luyện: nhãn LineVue đã người duyệt **rất ít** (crushed 19 · long scratch 21 · deposit 13 · spaced strand 3); một dataset **công khai** cáp điện có ~2.418 box chuyên gia (7 lớp, miền ảnh khác).
- Có sẵn trên máy: bản đồ bất thường DINOv2-small kNN / PatchCore / AnomalyCLIP (lưới ô ~46 px), SAM 3 (box → mask), mask dải cáp từng ảnh.

### 1.2 Tập chấm ("gold v1") và điểm yếu
- 50 ảnh (45 có lỗi, 5 Good), **188 vết** (crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded 3).
- Dựng bằng cách: nhiều nguồn máy đưa ứng viên → một người (không phải chuyên gia cáp) giữ / sửa / xoá → đóng băng.
- **Nguồn của 188 vết: 126 chỉ từ bản đồ bất thường · 60 có GPT tham gia · 2 người tự vẽ · 0 từ Qwen.** → Thước **bất lợi cho Qwen**: nháp Qwen trúng vết thật mà gold thiếu bị tính là sai. Ví dụ: ở cấu hình tốt nhất, 82 / 111 nháp Qwen không ghép được gold — chưa phân xử bao nhiêu là vết thật.
- 50 ảnh đã chạy **13 cấu hình Qwen** → số dev lạc quan (chọn sau khi xem).

### 1.3 Qwen — 13 cấu hình đã thử (cùng 50 ảnh, cùng thước)
Câu hỏi "mở" dùng ở A2–A9: ngữ cảnh *"This is an inspection image of an overhead power-line cable (stranded conductor)"* + tìm mọi lỗi nhìn thấy trên sợi cáp, mỗi lỗi một `bbox_2d` (toạ độ 0–1000) trong JSON + 2 câu âm khó: *"Shadows of trees, wires or the inspection robot on the cable are not defects"* · *"Light dirt and normal reflections are not defects"*. "Lọc" = bỏ box phủ ≥ 90 % ô theo trục dài + NMS 0,5.

| Cấu hình | Đổi gì | Lượt | Nháp | TP | P | R | F1 | Nháp / 5 ảnh Good |
|---|---|---|---|---|---|---|---|---|
| A0 | cả khung (~47 px ảnh / token), hỏi 5 lớp (5 lượt) | 250 | 241 | 4 | 0,017 | 0,021 | 0,019 | 23 |
| A1 | cắt dải quanh box Qwen, phóng ×2 (~20 px / token), hỏi 5 lớp | 250 | 300 | 21 | 0,070 | 0,112 | 0,086 | 20 |
| A1 + lọc | + lọc + NMS | 250 | 62 | 19 | 0,306 | 0,101 | 0,152 | — |
| A2 | A1 + 1 câu hỏi mở + lọc | 50 | 20 | 9 | 0,450 | 0,048 | 0,087 | 1 |
| A3 | cắt theo **mask cáp**, chia **3 ô** (chồng 10 %), phóng 2,5 (**~12,8 px ảnh / token**), câu mở | 150 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 |
| A5 | A3 + câu hỏi xin nhiều box ("up to 5 items") + ví dụ JSON 2 phần tử | 150 | 63 | 17 | 0,270 | 0,090 | 0,136 | 9 |
| A6 | A3 + điểm tin cậy = trung bình hình học xác suất token | 150 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 |
| A7 | + ô bị khoanh cả ô → chia 2 × 2, phóng ×5, hỏi lại | 450 | 159 | 21 | 0,132 | 0,112 | 0,121 | 16 |
| A8 | A7 + lật ngang / dọc mỗi ô | 750 | 223 | 32 | 0,144 | 0,170 | 0,156 | 26 |
| A9 | A3 + che vùng đã tìm (SAM 3 mask → inpaint) rồi hỏi lại, ≤ 4 lượt / ô | 256 | 101 | 21 | 0,208 | 0,112 | 0,145 | 13 |
| A10 | A3 nhưng **4 câu hẹp / ô** theo hiện tượng (vạch xước · lõm / dẹt · sợi đứt / hở · vật bám / cháy) | 600 | 223 | 30 | 0,134 | 0,160 | 0,146 | 45 |
| A11 | gộp A3 + A8 + A9 + A10 (NMS) | — | 373 | 38 | 0,102 | 0,202 | 0,136 | 64 |
| **A11 bỏ phiếu ≥ 2 nguồn** | chỉ giữ box ≥ 2 cấu hình cùng thấy | — | 111 | 29 | **0,261** | **0,154** | **0,194** | 12 |

Hiệu có ý nghĩa (bootstrap cặp): lọc + NMS ΔF1 +0,066 · câu mở so 5 câu theo lớp **ΔR −0,053** · lật ảnh (A8) ΔR +0,080 · A10 ΔR +0,069 · bỏ phiếu so A3 ΔF1 **+0,062**. Không có ý nghĩa: A5 (câu xin nhiều box) · A7 · A9.

### 1.4 Hiện tượng đã đo (nút thắt)
1. **Câu hỏi mở chung → đúng 1 box / lượt:** 0 / 350 lượt trả ≥ 2 box (146 / 150 ô trả 1 box), kể cả khi câu hỏi xin tới 5 box và ví dụ JSON có 2 phần tử. Nhưng **câu hỏi hẹp một loại hiện tượng** thì có: A10 64 / 600 lượt ≥ 2 box (tới 16); câu hỏi theo lớp trên dải cắt: 20 lượt ≥ 2 box (tới 13).
2. **51–56 % box phủ cả ô** (Qwen khoanh cả ô thay vì vết) → bị lọc; chia nhỏ ô (A7) **vẫn** khoanh cả ô con (302 / 466).
3. **Điểm tin cậy từ xác suất token không xếp hạng được** (AP 0,022; F1 tốt nhất ở ngưỡng thấp nhất).
4. **spaced strand** (khe hở giữa sợi, tương phản trung vị 0,07): **0 / 36 ở mọi cấu hình**.
5. Recall theo lớp (A10): crushed 16 / 73 · long scratch 11 / 56 · deposit 1 / 12 · other 1 / 8 · spaced strand 0 / 36.

### 1.5 GPT trên cùng thước — tách "model" với "cách đưa ảnh"
| Nguồn | Nháp | TP | P | R | F1 | Nháp / 5 ảnh Good |
|---|---|---|---|---|---|---|
| Qwen A3 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 |
| **GPT trên đúng đường A3** (cùng 3 ô, cùng phóng, cùng câu hỏi) | 327 | 62 | 0,190 | 0,330 | 0,241 | 14 |
| **GPT "S2"**: cắt **cả dải cáp** theo hộp bao, **xoay 90°** (cáp nằm ngang), phóng ×2, **1 lượt / ảnh**, câu hỏi "ảnh kiểm tra cáp điện trên không, chỉ xét sợi cáp, tìm mọi lỗi cần sửa, mỗi lỗi box + tên tự đặt 1–3 chữ", không ví dụ tên | 75 | 58 | **0,773** | 0,308 | **0,441** | 0 |
- Đổi Qwen → GPT trên cùng đường A3: **ΔR +0,24** [+0,14; +0,34], ΔF1 +0,11 — GPT trả ≥ 2 box ở 80 / 150 lượt, ít khoanh cả ô (25 / 353).
- Đổi đường A3 → S2 (cùng GPT): **ΔP +0,58** [+0,47; +0,70], ΔF1 +0,20 — nhưng S2 khác A3 cùng lúc ở cách cắt (1 dải vs 3 ô), xoay, câu hỏi, số lượt → chưa tách được yếu tố nào.
- **Qwen chưa từng chạy trên đường S2** (dải cáp nguyên + xoay 90° + câu hỏi kiểu S2, 1 lượt / ảnh).
<!-- ĐÍNH CHÍNH sau khi gửi (CA-043, 2026-10-22, V0 đọc exp038.py dòng 77–80): GPT S2 KHÔNG xoay — chỉ cắt crop_xyxy → ×2 LANCZOS.
     Chữ "xoay 90°" ở bảng §1.5 và dòng trên là sai; giữ nguyên văn đã gửi để đối chiếu câu trả lời. Ý "tách yếu tố xoay" của Grok K4 / GPT T4
     → không áp cho S2 (S2 không có xoay); thử "+ xoay" chỉ là biến thể mới. -->

- Bản đồ bất thường (DINOv2 / PatchCore / AnomalyCLIP), mỗi nguồn top 3 vùng / ảnh: P 0,34–0,40 · R 0,26–0,31 · F1 0,30–0,35; hợp 3 bản đồ top 3: P 0,47 · R 0,37 · F1 0,41 — **bị thổi phồng** vì 126 / 188 vết gold do chính các bản đồ này đề xuất. Điểm yếu đã biết: ~3 vùng sai / ảnh Good (ngưỡng phân vị 95 trong từng ảnh → ảnh nào cũng có đề xuất), box thô theo lưới ~46 px, kho ảnh "lành" lẫn vết.
- Tham khảo (dataset công khai, miền khác, chưa chạy lại): detector có giám sát RF-DETR train trên ~311 box chuyên gia ≈ GPT zero-shot (F1 ~72 %).

### 1.6 Câu hỏi
- **Q1 — Chẩn đoán:** từ §1.3–§1.5, giới hạn của Qwen3-VL-4B ở bài này chủ yếu do (a) **năng lực model 4B**, (b) **lượng tử 4-bit** làm hỏng định vị, (c) **cách đưa ảnh** (ô nhỏ, phóng lớn, không xoay), (d) **vai trò** (bắt model nhỏ vừa tìm vừa khoanh mọi vết), hay (e) **thước bất lợi** (0 vết gold từ Qwen)? Hiện tượng "1 box / lượt với câu mở" và "khoanh cả ô" có giải thích được bằng cách Qwen3-VL được huấn luyện grounding không?
- **Q2 — Qwen trên đường S2:** chạy Qwen trên **đúng** đường GPT S2 (dải nguyên + xoay 90° + phóng ×2 + câu hỏi S2) có đáng là phép thử đầu tiên không? Kỳ vọng gì, và nên tách yếu tố thế nào (xoay / dải nguyên vs ô / câu hỏi) cho rẻ nhất?
- **Q3 — Qwen làm bộ xác minh vùng đề xuất (cascade):** bản đồ bất thường (đã sửa: kho ảnh lành sạch, ngưỡng hiệu chỉnh trên ảnh lành, cho phép 0 đề xuất) đưa **top K vùng** → cắt ô vuông quanh từng vùng → Qwen trả lời **có lỗi / không** (± box sát hơn, ± tên). Có thể nâng P từ 0,34–0,47 của bản đồ đủ để F1 ≥ 0,35 không? Lấy điểm "có / không" thế nào cho xếp hạng được (logit token "Yes" / "No", so sánh cặp, hỏi nhiều lần) khi xác suất token toạ độ đã không xếp hạng được (AP 0,022)? Cách đưa ô cho Qwen (cỡ ô, có kèm ảnh tham chiếu lành, có đánh dấu vùng)?
- **Q4 — Fine-tune Qwen tại chỗ:** LoRA / QLoRA Qwen3-VL-4B trên 6 GB (RTX 2060, không bf16) có khả thi không? Dữ liệu: dataset công khai ~2.418 box (miền khác) và / hoặc nhãn LineVue đã duyệt (~56, sẽ tăng qua Stage 1). Bao nhiêu nhãn để thấy hiệu quả; định dạng huấn luyện (grounding nhiều box / ô, có ô âm); rủi ro quên kiến thức chung, rò dữ liệu chấm. So với train thẳng detector (RF-DETR) trên cùng nhãn — khi nào fine-tune VLM đáng hơn?
- **Q5 — Model / độ chính xác số:** đổi 4-bit NF4 → 8-bit (4B vừa 6 GB) có thể cải thiện định vị không; có đáng thử Qwen3-VL-8B 4-bit (nếu vừa 6 GB) hay model local khác cùng cỡ mạnh về grounding? Nêu tên model + cỡ + VRAM ước, chỉ nếu chắc có thật.
- **Q6 — Cách hỏi / giải mã:** cách nào thoát "1 box / lượt" mà không sinh nhiều box cả ô: câu hỏi hẹp theo hiện tượng (A10 mở được nhiều box nhưng 45 nháp / 5 ảnh Good), hỏi dạng **điểm** rồi để SAM 3 / bản đồ tạo box, hỏi dạng **lưới ô có / không** (Qwen tự làm bản đồ), lấy mẫu nhiều lần (nhiệt độ > 0) + bỏ phiếu, ví dụ ảnh trong câu hỏi (few-shot có ảnh vết mẫu / ảnh lành tham chiếu)? Nên ưu tiên cái nào?
- **Q7 — Gộp và lọc:** bỏ phiếu ≥ 2 cấu hình đã cho ΔF1 +0,062 có ý nghĩa. Có cách gộp / lọc tốt hơn khi không có điểm tin cậy dùng được (ví dụ dùng điểm bản đồ bất thường hoặc độ đồng thuận làm điểm, lọc theo hình học vết mảnh)?
- **Q8 — Thước:** với gold có 0 vết từ Qwen và 82 / 111 nháp Qwen chưa phân xử, nên đo tiến bộ của Qwen thế nào cho công bằng mà không "học tủ" trên 50 ảnh dev đã dùng 13 lần (ví dụ phân xử riêng nháp Qwen không khớp gold, tập dev mới nhỏ)? Mục tiêu 0,35 nên đặt trên thước nào?

### 1.7 Khuôn trả lời
Với mỗi Q: **quan điểm** · **cơ chế / lý do** · **ước lượng F1 có thể đạt** (ghi "ý kiến") · **công / GPU / rủi ro** · **cách đo + tiêu chí dừng** · **nguồn** (năm + link, hoặc "ý kiến") · **độ tin cậy** (cao / vừa / thấp). Sau đó: **bảng xếp hạng** các cách theo khả năng đạt F1 ≥ 0,35 · **kế hoạch 1–2 tuần** · **"0,35 có khả thi với Qwen3-VL-4B không"** (trả lời thẳng) · **"chỗ chúng tôi có thể sai"**.

---

## 2. Bảng đối chiếu (Claude điền sau khi có trả lời — AIMS §12 C4)

### 2a. Pilot
Nguyên văn `LVL-CONS-040/pilot.md` (chép từ `Andy_Note/Pilot.md` sửa lúc 2026-10-22 20:27:25, sha256 `b427ce05…` trùng; không sửa). Không có link nguồn; một mã `turn136search67` không phải link → coi là ý kiến. Mọi ước lượng F1 Pilot tự ghi "ý kiến".
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| L1 | Trả lời thẳng: Qwen **dò thẳng zero-shot khó đạt 0,35**; Qwen **xác minh vùng (cascade)** "có cơ hội"; Qwen **fine-tune** đủ nhãn "có thể"; RF-DETR Stage 2 xác suất cao nhất | V3 | Ghi nhận | — |
| L2 | Q1 chẩn đoán theo thứ tự: (1) **vai trò sai** (bắt model nhỏ vừa đề xuất vừa định vị) · (2) model nhỏ · (3) thước bất lợi — nhưng 0,19 → 0,44 quá xa để chỉ do thước · (4) cách đưa ảnh — sau A3 tăng ít nên "không còn là nút thắt chính" · (5) 4-bit chỉ mất một ít | (1)(3)(5) V3 hợp lý. **(4) mâu thuẫn chính Pilot Q2:** A5–A11 đều giữ đường A3 (3 ô), **chưa** thử dải nguyên + xoay (S2) — với GPT riêng đổi đường đã ΔP +0,58 (V0) → chưa đủ để nói đầu vào hết là nút thắt. "Qwen Team định vị 8B / 32B mạnh hơn về grounding": V1, chưa mở tài liệu | Nhận (1)(2)(3)(5); **không nhận (4)** | — |
| L3 | Q2: **chạy Qwen trên đường S2 — có, "phép thử rẻ nhất còn lại"**; ước F1 0,22–0,30; **dừng hẳn hướng Qwen dò thẳng nếu F1 < 0,25** | V3; khớp ghi chú §3 Claude; tiêu chí dừng ghi trước được | **Nhận** (tiêu chí dừng 0,25 — Andy chốt) | EXP mới / EXP-041 cấu hình 14 |
| L4 | Q3: **Qwen làm bộ xác minh = hướng mạnh nhất**: bản đồ → top K vùng → Qwen Yes / No → SAM 3; điểm = **logit Yes / No** hoặc **so sánh cặp**, không dùng xác suất token toạ độ (AP 0,022); ước F1 0,30–0,40; **dừng nếu P không tăng ≥ +0,10 so bản đồ** | V3; cơ chế hợp lý (bài toán có / không trên ô ≠ bài toán sinh toạ độ); logit Yes / No là điểm liên tục → xếp hạng được — **chưa đo**. Rủi ro: spaced strand Qwen 0 / 36 → bộ xác minh có thể loại nhầm lớp này | **Nhận** | F8 trong FID-017 |
| L5 | Q4: LoRA khả thi nhưng không phải bước đầu; 56 nhãn quá ít, cần **200–500 box**; ước 0,25 → 0,35; RF-DETR đáng ưu tiên hơn trên cùng nhãn | V3; "hạ tầng fine-tune công khai" V1. **Không trả lời** phần RTX 2060 không có bf16 / 6 GB | Nhận (để sau, khi đủ nhãn) | — |
| L6 | Q5: **8-bit đáng thử, rẻ**, ước +0,01–0,03; 8B 4-bit "rất căng" 6 GB; không thấy VLM local nào ≤ 6 GB hơn GPT S2 | V3; ước lượng nhỏ → đo kèm Q2, không làm riêng | Nhận một phần (biến thể phụ) | — |
| L7 | Q6: ưu tiên **(1) nhiều lượt che vùng (A9)** · (2) xác minh vùng · (3) lưới ô có / không; **không** thêm prompt engineering (A5 đã bác) | **(1) trái số đã đo:** A9 ΔF1 +0,014 [−0,01; +0,04], không có ý nghĩa (V0) → không xếp đầu. (2)(3) V3. "Không prompt thêm": khớp A5 (V0) | Nhận (2)(3) + "không prompt thêm"; **không nhận (1)** | — |
| L8 | Q7: điểm gộp = **0,5 × độ đồng thuận + 0,5 × điểm bản đồ** thay "vote ≥ 2" | V3; trọng số 0,5 / 0,5 là tuỳ ý → chọn trên dev = thêm một lần học tủ | Nhận ý (dùng điểm bản đồ làm điểm), **trọng số ghi trước**, không chỉnh theo dev | F8 |
| L9 | Q8: không ra quyết định trên gold v1; **tập mới 20–30 ảnh độc lập**; **phân xử ngẫu nhiên 30–50 trong 82 nháp Qwen không khớp**; 0,35 chỉ công nhận trên gold_final | V3, đúng; phân xử 30–50 nháp ≈ công nhỏ, đo được thước bất lợi bao nhiêu | **Nhận** | F8 + FID-008 v1.3 |
| L10 | Xếp hạng đạt ≥ 0,35: RF-DETR ★5 · GPT + bản đồ → RF-DETR ★5 · **Qwen xác minh + bản đồ ★4** · Qwen LoRA ★3 · Qwen S2 ★2 · Qwen dò thẳng hiện tại ★1 | V3 | Ghi nhận | — |
| L11 | Lộ trình: T1 Qwen-S2 · sạch kho ảnh lành 50–100 · EfficientAD làm mốc · T2 Qwen xác minh + bản đồ · thu nhãn · RF-DETR · cuối T2 gold_final so GPT S2 / GPT + bản đồ / Qwen xác minh / RF-DETR | V3; EfficientAD = cài model mới (L4 licence) — đã để sau ở CONS-039 §3; "so 4 nhánh trên gold_final" phải theo **một so sánh chính** (FID-017 §3.6 mục 2) | Nhận thứ tự Qwen-S2 → sạch kho → Qwen xác minh; EfficientAD giữ để sau | FID-017 §3.8 |
| L12 | Chỗ có thể sai: coi GPT 0,44 hay Qwen 0,19 là trần; đầu tư thêm prompt; **đánh giá thấp kho ảnh lành bẩn** ("có thể là lỗi lớn nhất ở nhánh anomaly") | V3; kho bẩn khớp CONS-039 C7 / FID-017 F3 | Ghi nhận | — |

### 2b. Grok
Nguyên văn `LVL-CONS-040/grok.md` (chép từ `Andy_Note/GROK.md` sửa lúc 2026-10-22 20:28:04, sha256 `759764ab…` trùng; không sửa). Không dẫn paper / link; tự ghi ước lượng = ý kiến.
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| K1 | Chẩn đoán: **(a) năng lực 4B lớn nhất** (cùng đường A3, Qwen → GPT ΔR +0,24) · (c) cách đưa ảnh lớn, **còn S2 chưa thử** · (d) vai trò sai lớn · (e) thước bất lợi trung bình–lớn (số tuyệt đối bi quan) · (b) 4-bit nhỏ–TB, chưa đo | V0 số đúng; **khác Pilot** ở thứ tự (Pilot: vai trò trước, model sau) — cả hai cùng có (a)(d) lớn; (c) Grok đúng hơn Pilot (S2 chưa thử) | Nhận | — |
| K2 | "1 box / lượt" = VLM nhỏ ưu tiên một đối tượng rõ khi câu mở; "khoanh cả ô" = tín hiệu vết yếu hơn kết cấu, ~13 px / token vẫn thô so vết 42 px | V3 (Grok tự ghi "vừa" về cơ chế huấn luyện) | Ghi nhận | — |
| K3 | Số đáng tin = các **hiệu cặp** (cùng 50 ảnh); số **không** đáng tin tuyệt đối = F1 0,194 như trần | V3, đúng | Ghi nhận | — |
| K4 | Q2: **Qwen trên đường S2 = ưu tiên số 1** (thông tin / chi phí); ước F1 0,22–0,28, khó ≥ 0,35 chỉ từ S2; **tách yếu tố từng bước**: (1) A3 + xoay 90° · (2) dải nguyên không chia ô · (3) câu S2 | V3; khớp Pilot L3. "Vài giờ GPU" quá cao — V0: 2,8–4,1 s / ô → 50 lượt ≈ vài phút | **Nhận** (S2 trước, rồi tách yếu tố) | EXP Qwen-S2 |
| K5 | Q3 cascade: bản đồ (B1, ngưỡng chung) R ≈ 0,35–0,45 + Qwen lọc P vùng ≈ 0,6–0,75 → **F1 0,32–0,42** (ý kiến); điểm = **P(Yes) / (P(Yes) + P(No))**, không token toạ độ; hỏi 2–3 cách diễn đạt + bỏ phiếu; ô vuông 3–6× + letterbox; ảnh lành tham chiếu thử sau | V3; khớp Pilot L4. Phụ thuộc F3 (bản đồ đã sửa) | **Nhận** | F8 |
| K6 | Q4 QLoRA 4-bit trên 6 GB có thể (rank thấp, batch 1, tích luỹ gradient; tuỳ stack trên Windows); public = chuyển miền; 200–500 box LineVue mới có tín hiệu; **RF-DETR cùng nhãn đáng hơn** cho bài chỉ cần box | V3; khớp Pilot L5 | Nhận (để sau, chỉ khi cascade thất bại) | — |
| K7 | Q5: 8-bit thử **một lần trên cấu hình thắng**, ΔF1 0–0,03; 8B 4-bit chỉ thử nếu đo vừa 6 GB, OOM → dừng; không đổi họ model | V3; khớp Pilot L6 | Nhận (biến thể phụ) | EXP Qwen-S2 |
| K8 | Q6: ưu tiên **Yes / No hoặc điểm trên vùng đề xuất**; "hỏi điểm → SAM 3 / bản đồ tạo box" ưu tiên thử cao; lưới ô có / không TB; câu hẹp TB (FP Good cao); nhiệt độ > 0 thấp–TB | V3; không mâu thuẫn số đo (khác Pilot: Grok không đặt A9 đầu) | Nhận | F8 |
| K9 | Q7: giữ vote ≥ 2; thêm điểm bản đồ tại box Qwen + lọc hình học + đồng thuận sau lật; **không một mình đưa 0,19 → 0,35** | V3 | Nhận | F8 |
| K10 | Q8: phân xử **20–40** nháp Qwen không khớp (TP thật / FP / không chắc); báo P trên nháp đã phân xử; mục tiêu 0,35 đặt trên **gold độc lập / dev mới**, không trên 50 ảnh đã dùng 13 lần | V3; khớp Pilot L9 (30–50) | **Nhận** | F8 + FID-008 v1.3 |
| K11 | Xếp hạng (chỉ nhánh Qwen): 1 cascade · 2 Qwen S2 + lọc + bỏ phiếu · 3 gộp S2 + A10 + điểm bản đồ · 4 QLoRA · 5 chỉ 8-bit / 8B · 6 tiếp câu mở zero-shot (rất thấp) | V3; khớp Pilot L10 | Ghi nhận | — |
| K12 | **Trả lời thẳng:** lối A0–A11 **không khả thi** (cao); cascade sau sửa bản đồ **có cửa, không đảm bảo** (vừa); nếu mục tiêu cứng là local ≥ 0,35 thì RF-DETR Stage 2 xác suất cao hơn | V3; khớp Pilot L1 | Ghi nhận | — |
| K13 | Kế hoạch T1: N1 Qwen S2 · N1–2 tách yếu tố · N2 8-bit · N3–4 bản đồ B1 + ngưỡng chung · N4–5 cascade Yes / No. **Luật dừng: S2 + 8-bit vẫn F1 < 0,25 *và* cascade P vùng < 0,55 → không thêm vòng prompt Qwen.** T2: phân xử 30–40 nháp · cascade + box tinh / điểm → SAM 3 · (tuỳ) QLoRA smoke · **quyết Qwen giữ vai trò xác minh hay hạ khỏi nguồn nháp** | V3; luật dừng **khác Pilot** (Pilot: S2 F1 < 0,25 → dừng dò thẳng; cascade ΔP < +0,10 → dừng) | Nhận thứ tự; **luật dừng — Andy chốt** | F8 §3.8 |
| K14 | Chỗ có thể sai: coi 0,194 là trần · kỳ vọng prompt thêm · **chưa chạy S2 mà kết luận đường ảnh đã tối ưu** · fine-tune VLM trước detector · tối ưu Qwen vào thước lệch · **đánh đồng "local" = "Qwen"** | V3, đúng | Ghi nhận | — |

### 2c. GPT
Nguyên văn `LVL-CONS-040/gpt.md` (chép từ `Andy_Note/GPT.md` sửa lúc 2026-10-22 20:28:23, sha256 `cfe3292e…` trùng; không sửa). Nguồn dẫn: Qwen3-VL repo chính thức (2025 — grounding 2D box / point, code fine-tune LoRA), QLoRA Dettmers và cộng sự NeurIPS 2023 → V1 (khớp kiến thức chung, chưa mở link); "Pasted markdown.md" = chính phiếu §1.
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| T1 | Phán quyết: 0,35 / P 0,30 **khả thi nếu đổi vai trò** sang xác minh vùng; chưa có bằng chứng Qwen 4B đạt; **không** tiếp prompt zero-shot kiểu A3–A11; chương trình 1–2 tuần trả lời 3 câu: S2? phân biệt vùng khi được chỉ sẵn? fine-tune có hơn RF-DETR? | V3; khớp Pilot L1 / Grok K12 | Ghi nhận | — |
| T2 | Chẩn đoán: vai trò quá khó (cao) · năng lực grounding / đếm 4B (vừa–cao, rõ trên A3 qua CT-050) · cách đưa ảnh (vừa, chưa thử S2) · thước lệch (cao) · NF4 (thấp — **chưa có bằng chứng**) | V0 số đúng; trung gian giữa Pilot (vai trò) và Grok (model) | Nhận | — |
| T3 | **Tách 3 năng lực: nhận dạng (vùng chỉ sẵn có lỗi?) · định vị · liệt kê**; A3–A11 trộn cả ba — "**thiếu sót thiết kế lớn nhất** của nhánh Qwen". Đề xuất **phép chẩn đoán nhị phân**: crop có lỗi đã xác minh vs crop lành đã xác minh, hỏi có / không, không toạ độ — yếu thì cascade khó thành | V3, **đúng và mới** (Pilot / Grok không nêu); rẻ: dùng vết gold v1 + ảnh Good / vùng lành, không cần bản đồ sửa → làm được **trước** F3 | **Nhận — ưu tiên cao** | EXP Qwen (bước 0) |
| T4 | Q2: S2 trước — **4 cấu hình tuần tự**: Q-S2 (dải ×2 + xoay + câu S2) · Q-S2a (không xoay) · Q-S2b (câu A3) · Q-S2c (3 ô + câu S2); chạy Q-S2 trước, mở ablation chỉ khi có tín hiệu; ước 0,12–0,30; nên chạy trên **dev mới có ảnh Good** (pilot 20–30 ảnh chỉ sàng lọc) | V3; khớp Grok K4 (tách từng bước). Dev mới chưa có → Q-S2 trên gold v1 vẫn so được trực tiếp A3 (cùng thước) nhưng ghi "dev lần 14" | Nhận (Q-S2 trước; S2a–c chỉ khi cần) | EXP Qwen |
| T5 | Q3 cascade = **ưu tiên 1**: câu cố định *"Does the marked region contain a visible structural defect in the cable conductor? Answer YES, NO, or UNCERTAIN."*; khung đánh dấu mảnh + đủ ngữ cảnh (thử cả không khung); **Qwen nói YES → giữ box bản đồ, không bắt Qwen sinh box mới** (tránh khoanh cả ô); trần recall = recall đề xuất; đo **sensitivity TP · specificity FP · F1 end-to-end · FN do Qwen (spaced strand) · giây / đề xuất**; ước 0,25–0,45; ~150 lượt / 50 ảnh ≈ 7–11 phút | V3; khớp Pilot L4 / Grok K5, chi tiết hơn. Thời gian khớp V0 (2,8–4,1 s / lượt) | **Nhận** | F8 |
| T6 | Điểm YES / NO = **xác suất có điều kiện của cả chuỗi trả lời** YES vs NO (tính cả cách tách token khác nhau); kiểm **AUROC, AUPRC, hiệu chuẩn, độ nhạy theo video**; giả thuyết, không bảo đảm | V3, chặt hơn Grok K5 | Nhận | F8 |
| T7 | Q4: fine-tune **không** sinh nhiều box trước; fine-tune **bộ phân loại YES / NO** trên crop (dương đã xác minh, âm khó: bóng, phản chiếu, vân sợi, vùng nóng không lỗi; chia theo video); bảng VRAM: LoRA fp16 4B ✗ (~8 GB trọng số) · QLoRA freeze vision, crop nhỏ = thử được nhưng OOM cao · tune cả vision ✗ · **classifier nhẹ trên embedding Qwen đóng băng = khả thi hơn**; ước 0,28–0,48 (bất định rất cao); thử VRAM tối đa 1–2 ngày | V3; "VRAM suy luận 3,6 GB ≠ train vừa 6 GB" đúng. Classifier trên embedding = ý mới, rẻ | Nhận (sau cascade, có giới hạn thời gian) | F8 (bước sau) |
| T8 | Q5: **8-bit 4B rủi ro cao trên 6 GB** (~4 GB trọng số + vision + overhead), 8B 4-bit cũng vậy; không gán khoảng F1 cho 8-bit; muốn đo riêng lượng tử thì so fp16 vs NF4 trên GPU lớn hơn | V3; **khác Pilot / Grok** ("rẻ, đáng thử"). V0: NF4 hiện ≤ 3,6 GB / ô → 8-bit thêm ~2 GB trọng số ≈ sát 6 GB → chỉ biết khi đo | Nhận một phần: 8-bit = **một lần thử load**, OOM / offload → bỏ | EXP Qwen (tuỳ) |
| T9 | Q6 thứ tự: P0 YES / NO trên crop chỉ vùng · P0 Q-S2 · P1 câu hẹp · P1 lưới YES / NO · P1 few-shot 1 dương + 1 âm (từ `train_fit`, không từ gold / cùng video) · P2 lấy mẫu + vote · **P2 điểm → SAM 3** (có thể tô cả sợi); **đừng dùng số box sinh ra làm chỉ số thành công** | V0: điểm → SAM 3 tô cả sợi đã đo (GPT point mask 0,137, CONS-039 §1.6) → GPT đúng hơn Grok K8 ("cao thử") | Nhận | F8 |
| T10 | Q7: ưu tiên gộp **nguồn khác bản chất** (bản đồ + Qwen) thay vote giữa biến thể Qwen (A3 / A8 / A9 / A10 không độc lập); so V0 vote2 · V1 điểm bản đồ + YES / NO · V2 + lọc hình học; xếp hạng = **hồi quy logistic nhỏ** (điểm bản đồ, biên logit YES / NO, cỡ box, chồng mask cáp, số nguồn) **train / chọn ngưỡng trên tập riêng, không trên gold v1** | V3; thay trọng số tuỳ ý 0,5 / 0,5 của Pilot L8 bằng cách học có kiểm soát | Nhận | F8 |
| T11 | Q8: phân biệt **chưa ghép (82) · FP đã xác nhận · có thể là gold thiếu**; **audit mù**: Andy duyệt 82 box **trộn thêm box GPT, bản đồ, vùng ngẫu nhiên, che tên nguồn** (real / not / uncertain; tách "gold có nhưng box lệch" vs "lỗi chưa ghi"); báo trước / sau phân xử **cho mọi model**; vẫn là dev. Dev mới theo đơn vị vật lý; gold_final chỉ chấm một lần (FID-008) | V3; chặt hơn Pilot L9 / Grok K10 (trộn nguồn + che tên → tránh thiên vị Qwen) | **Nhận** | F8 + FID-008 v1.3 |
| T12 | Toán: P = 0,30 → cần **R ≥ 0,42** để F1 0,35; R = 0,30 → cần P ≥ 0,42; cả hai vẫn **chưa qua GP5** (P ≥ 0,5) → mục tiêu nghiên cứu ≠ cổng Stage 1 | **V0 tính lại: đúng** (R = F1·P / (2P − F1) = 0,105 / 0,25 = 0,42; P = 0,105 / 0,25 = 0,42) | Nhận | §3 |
| T13 | Xếp hạng: 1 cascade (0,25–0,45, 2–4 ngày) · 2 classifier fine-tune nhẹ + bản đồ (0,28–0,48, 4–8 ngày) · 3 Q-S2 (0,12–0,30, 0,5–1 ngày) · 4 bản đồ + Qwen + bộ lọc học · 5 few-shot + câu hẹp + vote · 6 8-bit / 8B | V3; khớp Pilot / Grok ở hạng 1 | Ghi nhận | — |
| T14 | Kế hoạch: N1–2 audit nháp Qwen + dev mới + Q-S2 · N3–4 cascade không train (AUROC / AUPRC) · N5–6 cải thiện cascade có kiểm soát · N7–9 thử QLoRA / classifier nhẹ (chỉ nếu nhận dạng tốt) · N10 khoá một cấu hình hoặc dừng nhánh Qwen → RF-DETR; **INCONCLUSIVE nếu dev mới chưa đủ**; luật dừng 4 điều ghi trước | V3; không có ngưỡng số cho luật dừng ("không cải thiện đủ") → cần chốt số | Nhận thứ tự; **luật dừng cần số — Andy chốt** | F8 §3.8 |
| T15 | Chỗ có thể sai: coi gold thiếu = Qwen chắc bị đánh giá thấp (audit có thể xác nhận nhiều FP) · lẫn F1 0,35 với cổng Stage 1 · lẫn hiệu quả đề xuất với cascade (không thể vượt trần recall) · chọn nhiều lần trên cùng gold · đổ cho 4-bit khi chưa ablation · **bỏ qua thời gian người duyệt** · **không tách định vị với nhận dạng** | V3, đúng | Ghi nhận | — |
| T16 | Andy duyệt 3 quyết định: (1) Q-S2 + cascade YES / NO là hai thí nghiệm P0, **giới hạn 4–6 ngày** · (2) QLoRA chỉ mở khi Qwen phân biệt được vùng, **không trì hoãn RF-DETR Stage 2** · (3) giữ GP5 + gold_final độc lập | V3 | Chuyển Andy | §3 |

**Tóm tắt GPT:** cùng hướng Pilot / Grok, thêm 3 điểm mới đáng giá: **(1) phép chẩn đoán nhận dạng nhị phân trên crop đã xác minh** — rẻ, làm được ngay, là điều kiện cần cho cascade (T3); **(2) YES → giữ box bản đồ**, Qwen không sinh box (T5); **(3) audit mù trộn nguồn** cho 82 nháp chưa ghép (T11). Khác Pilot / Grok: 8-bit **rủi ro VRAM**, không phải "rẻ" (T8); điểm → SAM 3 ưu tiên **thấp** (T9).

**Tóm tắt Grok:** cùng kết luận với Pilot — **Qwen còn đường ở vai trò xác minh vùng, không ở dò thẳng**; bước đầu = **Qwen trên đường S2** (+ tách yếu tố, + 8-bit một lần). Khác Pilot: chẩn đoán đặt **năng lực 4B** lên đầu, và luật dừng cascade theo **P vùng tuyệt đối < 0,55** (Pilot: ΔP < +0,10 so bản đồ).

**Tóm tắt Pilot:** đồng ý với Andy rằng Qwen còn đường — **nhưng ở vai trò xác minh vùng, không phải dò thẳng**. Thứ tự đề xuất khớp ghi chú Claude: **Qwen trên đường S2 trước** (rẻ, có luật dừng F1 < 0,25), rồi **bản đồ (kho sạch) → Qwen Yes / No**. Không nhận: "đầu vào không còn là nút thắt" (L2-4) và "A9 ưu tiên 1" (L7-1) — trái số đã đo.

### 2d. Grok đánh giá chéo FID-017 v0.4 (sau khi gộp F8)
Nguyên văn `LVL-CONS-040/grok_r2_fid017v04.md` (chép từ `Andy_Note/GROK.md` sửa lúc 2026-10-22 21:15:40, sha256 `f931256a…` trùng; không sửa). Grok chỉ đọc văn bản FID (không chạy test / code) → mọi nhận định là V3.
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| X1 | F0: V0 0 ảnh verified, 239 unknown → `SPLIT_UNVERIFIED` gần như chắc bật lúc đầu; báo cáo phải quen INCONCLUSIVE, không coi là lỗi FID | V0 khớp FID §3.0 (estimated 2.002 / unknown 239) | Ghi nhận | FID §3.0 (đã có) |
| X2 | B1 = 100 (60–150) đủ pilot; FPR theo `run` giữ | V3; khớp §3.3 (K15) | Ghi nhận | — |
| X3 | Luật dừng bản đồ (Q9) thực tế | V3 | Ghi nhận | — |
| X4 | F8 giới hạn 4–6 ngày đúng; hết hạn INCONCLUSIVE, không làm chậm F6 | V3; khớp §3.9 | Ghi nhận | — |
| X5 | Licence RF-DETR / trợ lý Hydro: nội bộ OK, kiểm trọng số trước khi ra ngoài | V3; khớp Q16 | Ghi nhận | — |
| X6 | Rubric `sure` / `unsure` cần có **trước gold mù**, không cần trước F0–F2 | V3; khớp §0 (F7 chờ 008 v1.3) | Ghi nhận | — |
| X7 | Kiểm nhất quán nội bộ (S2 không xoay, không thêm Qwen tự tìm box, số F3 gold v1 chỉ dev, F7 sau 008 v1.3, lô 1 chỉ S2, Stage 2 train trước cổng, spaced strand trong thước chính, so sánh chính Q11, 0,35 ≠ GP5): **không thấy mâu thuẫn cứng**; **không còn P0** | V3 (Grok đọc văn bản) | Ghi nhận | — |
| X8 | Kết luận: **v0.4 đủ để APPROVED theo phần**; cho phép ngay F0 + F1 + F2 (fixture) + F5 (hình học) + F8.0; song song viết FID-008 v1.3; không cần thêm vòng phản biện thiết kế | V3 | Chuyển Andy quyết | FID §0 |

**Tóm tắt §2d:** Grok xác nhận v0.4 nhất quán, không còn P0, đề nghị duyệt theo phần. 6 điểm "siết nhẹ" (X1–X6) đều **đã có trong FID** — không cần sửa.

### 2e. GPT đánh giá chéo FID-017 v0.4 (APPROVE WITH CHANGES)
Nguyên văn `LVL-CONS-040/gpt_r2_fid017v04.md` (chép từ `Andy_Note/GPT.md` sửa lúc 2026-10-22 21:16:13, sha256 `3e52fafd…` trùng; không sửa). GPT tự ghi: chỉ đọc văn bản FID, chưa kiểm repo / test / số EXP. Claude kiểm từng ý với văn bản FID v0.4 (V0) trước khi sửa (Andy #1442 "báo cáo trước khi sửa"); sửa ở v0.5 (Andy #1443). Mã Y = mã GPT (P0-01… → Y1…).
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào FID-017 v0.5 |
|---|---|---|---|---|
| Y1 | P0-01: lùi `run` → `group_id` + `dhash` vẫn có thể rò (khác nhóm, cùng vật lý) | V0: §3.0 **đã** bật `SPLIT_UNVERIFIED` khi lùi; **thiếu** cách tắt cờ (xác minh cấp vật lý) | Nhận phần thiếu | §3.0 kiểm láng giềng N = 30 cặp · T0 |
| Y2 | P0-02: cỡ = max(cần, làm được) sai logic nguồn lực | V0: §3.1 đúng là ghi "lớn hơn của" — **lỗi Claude** | **Nhận** | §3.1 `n_required` / `n_feasible` · T1 |
| Y3 | P0-03: so sánh chính "S2 + bản đồ vs GPT S2" — cả hai dùng GPT, không chứng minh local vượt GPT | V0: §1 nói "local", Q11 chọn hybrid — mâu thuẫn mục tiêu | **Nhận** | §1 mục tiêu A / B · §3.6 mục 2, 5 · Q11 = (a) hai so sánh chính · T7 |
| Y4 | P0-04: chưa rõ primary; khoá rubric / phân xử trước | V0: §3.6 mục 1 **đã** ghi `adjudicated_v1` chính, rubric khoá trước; **thiếu** khoá quy tắc phân xử + hash phiên bản gold | Nhận phần thiếu | §3.6 mục 1 · T7 |
| Y5 | P0-05: Q0 trên dữ liệu lệch nguồn, AUROC 0,70 chưa đủ cho cascade → pilot + dev mới | V3 hợp lý (Q0 = ô "lý tưởng" quanh vết đã biết) — Claude xếp mức P1 | Nhận | §3.9 F8.0 (Q0 = pilot, ba trạng thái) · QĐ 96 sửa |
| Y6 | P1-01: FPR ảnh cần KTC theo `run` | V0: chưa có | Nhận | §3.3 · T3 |
| Y7 | P1-02: recall@3 trên 62 vết không độc lập → chỉ sàng lọc | V3 đúng | Nhận | §3.3 luật dừng |
| Y8 | P1-03: luật tâm có thể gộp hai lỗi thật sát nhau | V0: T4 chưa có ca ngược | Nhận | §3.4 · T4 |
| Y9 | P1-04: quy nguồn bằng IoU sai khi box bị sửa mạnh → dùng ID nháp | **V0:** `stage1.py` dòng 203 đẩy `annotation_id` + `annotation_source = model_draft`, dòng 239 đọc lại → có sẵn để dùng | Nhận | §3.4 · T4 |
| Y10 | P1-05: ca biên M2 / M3 + test qua processor thật | V0: T5 chỉ có tổng hợp | Nhận | §3.5 · T5 |
| Y11 | P1-06: Stage 2 một lớp phải báo recall riêng lớp khó / vết nhỏ | V0: §3.7 chỉ F1 | Nhận | §3.7 · T6 |
| Y12 | P1-07: luật dừng F8 quá cứng; cần PASS / FAIL / INCONCLUSIVE; KTC chứa 0 ≠ không hiệu quả | V3 đúng thống kê | Nhận | §3.9 F8.0 / F8.1 · QĐ 96 sửa · T9 |
| Y13 | P1-08: audit có thể trùng box / vết giữa nguồn → khử trùng lặp, nguồn ẩn | V3 | Nhận | §3.9 F8.4 · T9 |
| Y14 | P1-09: T1 "tăng đơn điệu" có thể sai do mô phỏng hữu hạn | V3 đúng — **lỗi thiết kế test của Claude** | Nhận | T1 (xu hướng trong dung sai) |
| Y15 | P1-10: T3 "khớp tuyệt đối" có thể vỡ do môi trường | V3 | Nhận | T3 (tất định vs dung sai) |
| Y16 | fp16 offload: bằng nhau trên mẫu nhỏ chỉ được nói "chưa thấy tác động lớn của NF4" | V0: EXP-041 §4e ghi "≈ 0 → GPU không phải nút thắt" — **nói quá** | Nhận | §3.9 F8.0 · EXP-041 §4e |
| Y17 | Mục tiêu A (nguồn nháp) ≠ mục tiêu B (model local); RF-DETR học từ nhãn Andy duyệt vẫn là local — ghi provenance + chi phí | V3 | Nhận | §1 · §3.7 |
| Y18 | Bảng quyết định từng phần (F0 / F2 / F4 / F5 code ngay; F1 sau Y2; F3 sau F0 + README; F6 sau F0 + audit âm + licence; F7 HOLD; F8.0 theo QĐ 96; F8.1–8.3 theo cổng) + "CONDITIONAL APPROVAL" | V3; khớp §0 | Chuyển Andy | §0 · Q1 |

**Tóm tắt §2e:** 16 / 18 ý đúng hoặc đúng một phần; Y1 / Y4 một nửa đã có. **Ba lỗi của Claude:** công thức cỡ mẫu (Y2), test T1 đơn điệu (Y14), câu fp16 nói quá (Y16). Sửa toàn bộ ở FID-017 v0.5 + QĐ 96 sửa (luật ba trạng thái).

## 3. Kết luận + việc
**Đủ 3 / 3 nguồn (Pilot · Grok · GPT). Nhắc AIMS §12 C4: ba AI cùng ý ≠ đúng — mọi ước lượng F1 ở §2 là ý kiến; chỉ số đo mới quyết.**

**Cả ba cùng ý:**
1. **Qwen tự tìm box (zero-shot, kiểu A0–A11) không đưa được 0,194 lên 0,35** — dừng thêm prompt / cấu hình kiểu đó.
2. **Đổi vai trò: bản đồ bất thường đề xuất vùng → Qwen trả lời YES / NO** = hướng Qwen số 1 (ước 0,25–0,45, ý kiến); điểm lấy từ xác suất YES / NO, **không** từ xác suất token toạ độ. Trần recall = recall của đề xuất; rủi ro loại nhầm spaced strand.
3. **Bước rẻ đầu tiên: Qwen trên đúng đường S2** (dải nguyên + xoay 90° + phóng ×2 + câu S2) — ước 0,12–0,30, khó tự đạt 0,35 nhưng gỡ biến chưa kiểm soát.
4. **Fine-tune để sau**, có giới hạn thời gian / VRAM; RF-DETR trên cùng nhãn vẫn đáng hơn cho bài chỉ cần box.
5. **Thước:** phân xử nháp Qwen chưa ghép gold (20–50 / 82); 0,35 chỉ công nhận trên **thước độc lập**, không trên 50 ảnh đã dùng 13 lần.
6. Qwen là **một** ứng viên local — không trì hoãn Stage 2 (RF-DETR).

**GPT bổ sung (nhận):** phép **chẩn đoán nhận dạng nhị phân** trên crop vết đã xác minh / crop lành (T3) · **YES → giữ box bản đồ**, Qwen không sinh box (T5) · **audit mù trộn nguồn, che tên** (T11) · bộ xếp hạng **logistic** học trên tập riêng thay trọng số tuỳ ý (T10) · **classifier nhẹ trên embedding Qwen** đóng băng thay QLoRA nếu VRAM không vừa (T7) · toán: P 0,30 cần R ≥ 0,42; **0,35 ≠ qua GP5** (T12).

**Còn mở — Andy quyết:**
- **Luật dừng (ghi trước, cần số):** Pilot — Q-S2 F1 < 0,25 → dừng dò thẳng; cascade ΔP < +0,10 so bản đồ → dừng · Grok — Q-S2 + 8-bit F1 < 0,25 **và** cascade P vùng < 0,55 → dừng · GPT — "không cải thiện đủ / không tăng F1 hoặc P tại recall tương đương" (chưa có số). → **Claude đề xuất:** Q-S2: ΔF1 so A3 cận dưới KTC ≤ 0 **và** F1 < 0,25 → dừng hướng dò thẳng · chẩn đoán nhị phân AUROC < 0,70 → không làm cascade · cascade: ΔP so bản đồ < +0,10 **hoặc** ΔF1 KTC chứa 0 → dừng.
- **8-bit:** Pilot / Grok "rẻ, thử" vs GPT "rủi ro VRAM" → thử load một lần, OOM / offload → bỏ.
- **Dev mới:** GPT muốn Q-S2 / cascade trên dev mới; chưa có → chạy trên gold v1 (ghi "dev lần 14+", chỉ so tương đối) song song với dựng dev mới (FID-017 F0 / F7).
- **Giới hạn thời gian nhánh Qwen:** GPT 4–6 ngày cho 2 thí nghiệm P0; Grok / Pilot 1–2 tuần.

**Việc đề xuất (chưa làm — Andy duyệt từng việc; thứ tự theo đồng thuận):**
| # | Việc | Loại | Cần |
|---|---|---|---|
| Q0 | **Chẩn đoán nhận dạng nhị phân** (GPT T3): crop quanh vết gold v1 (dương) + crop vùng lành / ảnh Good (âm) → Qwen YES / NO + xác suất → AUROC / AUPRC, theo lớp (spaced strand riêng) | GPU vài phút, 0 USD; không cần bản đồ sửa | Andy "ok" README |
| Q1 | **Q-S2** (Qwen trên đường S2) — S2a / S2b / S2c chỉ khi có tín hiệu; 8-bit thử load một lần | GPU vài phút, 0 USD | Andy "ok" README |
| Q2 | **Audit mù** 82 nháp Qwen chưa ghép + box GPT / bản đồ / ngẫu nhiên, che tên nguồn | công Andy ~30–60 phút (V3) | Andy |
| Q3 | **Cascade** bản đồ → Qwen YES / NO (giữ box bản đồ) — đo sensitivity / specificity / F1 / FN spaced strand / giây; trên bản đồ hiện tại làm mốc, trên bản đồ đã sửa (F3) để kết luận | GPU ~10 phút / lượt | sau Q0; ghi vào FID-017 **F8** |
| Q4 | Classifier nhẹ trên embedding Qwen / QLoRA thử VRAM (≤ 1–2 ngày) | chỉ khi Q0 / Q3 có tín hiệu | Andy |

**Ghi chú của Claude (không gửi — để Andy đọc trước khi gửi):**
- **Chỗ chưa thử rẻ nhất (V0 đọc EXP-041 / 038):** Qwen **chưa bao giờ chạy trên đường S2** — với GPT, riêng việc đổi đường A3 → S2 đã cho ΔP +0,58. A1 / A2 cũng là "dải ×2" nhưng cắt quanh box Qwen, **không xoay**, câu hỏi khác → không phải S2. Một lượt 50 ảnh ≈ vài phút GPU, 0 USD.
- **Cascade bản đồ → Qwen** cần bản đồ đã sửa (FID-017 F3) mới đo công bằng; chạy trên bản đồ hiện tại (kho bẩn, phân vị 95) vẫn đo được như mốc dev.
- **Rủi ro thước:** gold v1 có 0 vết từ Qwen → đạt 0,35 trên gold v1 khó hơn thực tế; ngược lại, thêm bất kỳ cấu hình nào nữa trên cùng 50 ảnh làm số dev lạc quan hơn. Kết luận "Qwen ≥ 0,35" vẫn phải xác nhận trên thước độc lập (FID-017 §3.6).
- Việc Andy duyệt sau khi có trả lời: README EXP mới (QĐ ghi trước khi chạy), thêm F8 / sửa FID-017 nếu nhận cascade.

## 4. Không nhận — vì sao
- **L2 (4) Pilot "sau A3 đầu vào không còn là nút thắt chính":** A5–A11 đều giữ đường A3 (3 ô, không xoay); chưa thử đường S2 — với GPT, riêng đổi đường A3 → S2 đã ΔP +0,58 (V0). Chính Pilot Q2 đề nghị thử S2.
- **L7 (1) Pilot "ưu tiên 1 = nhiều lượt che vùng (A9)":** A9 đã đo trên 50 ảnh: ΔF1 so A3 +0,014 [−0,01; +0,04], không có ý nghĩa (V0).
- **L8 trọng số 0,5 / 0,5:** tuỳ ý; nếu dùng phải ghi trước, không chỉnh theo dev.

## 5. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.6 | 2026-10-22 | §2e GPT đánh giá chéo FID-017 v0.4 (nguyên văn `gpt_r2_fid017v04.md`, sha256 3e52fafd, Andy #1442 / #1443) — Y1–Y18: nhận toàn bộ (Y1 / Y4 phần thiếu) → FID-017 v0.5 + QĐ 96 sửa (ba trạng thái) |
| v0.5 | 2026-10-22 | §2d Grok đánh giá chéo FID-017 v0.4 (nguyên văn `grok_r2_fid017v04.md`, sha256 f931256a, Andy #1441) — X1–X8: nhất quán, không P0, đề nghị APPROVED theo phần; không cần sửa FID |
| v0.4 | 2026-10-22 | §2c GPT (nguyên văn `gpt.md`, sha256 cfe3292e, Andy #1432) — T1–T16; nhận T3 (chẩn đoán nhận dạng nhị phân) · T5 (YES → giữ box bản đồ) · T10 (xếp hạng logistic trên tập riêng) · T11 (audit mù trộn nguồn) · T12 (toán F1); §3 tổng hợp 3 / 3 + việc Q0–Q4 + luật dừng đề xuất (Andy chốt) |
| v0.3 | 2026-10-22 | §2b Grok (nguyên văn `grok.md`, sha256 759764ab, Andy #1431) — K1–K14; nhận K4 (S2 + tách yếu tố) · K5 (cascade, P(Yes)/(P(Yes)+P(No))) · K7 (8-bit một lần) · K10 (phân xử 20–40 nháp) · K13 thứ tự; luật dừng khác Pilot → Andy chốt. Chờ GPT |
| v0.2 | 2026-10-22 | §2a Pilot (nguyên văn `pilot.md`, sha256 b427ce05, Andy #1430) — L1–L12; nhận L3 (Qwen trên đường S2, dừng nếu F1 < 0,25) · L4 (Qwen xác minh vùng, logit Yes / No, dừng nếu ΔP < +0,10) · L9 (phân xử 30–50 nháp Qwen không khớp) · L11 thứ tự; không nhận L2-4, L7-1 (§4). Chờ GPT / Grok |
| v0.1 | 2026-10-22 | Soạn phiếu xin tư vấn sâu cải thiện Qwen (Andy #1427): 13 cấu hình A0–A11 + vote2, 5 hiện tượng nút thắt, GPT cùng thước (G3 / S2), bản đồ bất thường, Q1–Q8 (chẩn đoán · Qwen trên đường S2 · Qwen xác minh vùng · fine-tune · 8-bit / model khác · cách hỏi · gộp · thước), khuôn trả lời |
