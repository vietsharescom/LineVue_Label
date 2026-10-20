# LVL-CONS-036 — Kế hoạch chạy thật Stage 2 qua pipeline một người dùng (P12, Hydro): train model riêng → giữ / bỏ → bật làm nháp → lô mới người sửa — xin phản biện trước khi viết README EXP
ID: LVL-CONS-036 | Version: v0.1 | Status: DRAFT | Date: 2026-10-19
Liên quan: [LVL-FID-008](../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.0 §3.8 bước 3–4 · P12 · Q1 / Q6 / Q8 · [LVL-FID-007](../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) (Stage 2) · [LVL-FID-006](../../features/LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) bước 3 (đo công sửa) · [LVL-RPT-020](../reports/LVL-RPT-020_20261019_FID008_PIPELINE_STAGE1_CVAT/README.md) (Stage 1 thật p10c / b001) · EXP-010 (công thức Stage 2) · SRS-P1-005 / 006 · ADD-11a / 11b · CT-039 · Andy #1149 / #1150
Nguồn được hỏi: (Andy gửi) Pilot · Grok · GPT — nguyên văn lưu ở `LVL-CONS-036/` (không sửa)

<!-- Andy #1150 (2026-10-19): "viết tôi request consultation cần gì" — sau #1149 (README EXP P12 nói gì, cần duyệt gì).
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ — không tên tệp, không mã nội bộ). Dữ liệu: chỉ dataset công khai Hydro (CC BY-NC-SA 4.0) + số tổng hợp; không ảnh khách.
     Phạm vi: phản biện KẾ HOẠCH thí nghiệm P12 (6 điểm §1.5) — không mở lại thiết kế pipeline đã duyệt, trừ khi thấy nó làm thí nghiệm vô nghĩa. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi muốn gì từ bạn
Chúng tôi sắp chạy **thật** nửa sau vòng gán nhãn bán tự động (Stage 2) qua pipeline một người dùng. Trước khi viết kế hoạch thí nghiệm và dùng GPU, xin bạn:
1. **Phản biện 6 điểm §1.5**: đồng ý / sửa / bỏ, kèm lý do. Đặc biệt: thí nghiệm này **chứng minh được gì và không chứng minh được gì**.
2. **Trả lời các câu §1.6**, mỗi câu ghi **mức chắc chắn**; nếu dẫn nguồn (bài báo / repo / tài liệu) thì ghi **năm + link**, đừng dẫn nguồn không chắc có thật; tách rõ ý kiến vs có nguồn.
3. **Đề xuất kế hoạch cuối** (≤ 1 trang): bước, tiêu chí đạt chốt trước, số đo, cái gì báo tách.

### 1.1 Bài toán và ràng buộc
- Hệ thống **gán nhãn bán tự động** ảnh kiểm tra **cáp điện** (khung trích từ video quay dọc cáp). Vòng làm việc theo sơ đồ trưởng dự án: **Stage 1** — VLM (Qwen3-VL tại chỗ) tìm vật → SAM 3 vẽ mask → người sửa trong CVAT → nhãn đã duyệt · **Stage 2** — train **model pre-label riêng của dự án** trên nhãn đã duyệt → **chỉ giữ khi tốt hơn trên gold set** → model đó làm nháp cho lô mới → người sửa → đủ nhãn mới thì train lại.
- **Một người duyệt** (chủ dự án, **không phải chuyên gia** cáp). **1 GPU 6 GB** (RTX 2060). Model độc quyền chỉ cho dữ liệu công khai.
- **Dataset thử:** dataset công khai cáp điện (CC BY-NC-SA 4.0, chỉ nghiên cứu nội bộ): **7 lớp lỗi có nhãn chuyên gia** (bent strand · broken strand · crushed · deposit · long scratch · spaced strand · welded strand). Đã chia theo đơn vị (đoạn video) thành TRAIN (~3.300 khung, có nhãn chuyên gia đầy đủ) và **gold** 289 khung (đóng băng, không bao giờ train).
- **Pipeline đã có** (thiết kế đã duyệt, đã code, test tự động trên dự án giả xanh): mỗi bước là một lệnh; trạng thái nhớ **theo lớp**; các bước quyết định **bắt buộc người** (`enough` = đủ nhãn để train · `keep` = giữ / bỏ model · `enable` = bật model làm nháp cho lớp); nháp mang hash ảnh nguồn; kho nhãn không ghi đè; mỗi nhãn / sự kiện có `origin` ∈ {`pipeline` (qua người sửa nháp), `experiment` (kết quả thí nghiệm cũ), `expert_import` (nhãn chuyên gia có sẵn)}.

### 1.2 Đã chạy thật (Stage 1, lớp welded strand, 18–19/10)
| Lô | Khung | Nháp | Người sửa | Kết quả |
|---|---|---|---|---|
| A (thử 3 khung) | 3 TRAIN | Qwen3-VL-4B **point** → SAM 3 (dự đoán lưu từ thí nghiệm trước) | 30 phút (gồm học giao diện) | khứ hồi CVAT 3 / 3 mask khớp từng điểm ảnh; cổng checklist chặn đúng; 2 nhãn welded + 1 khung xác nhận không có |
| B | 17 TRAIN | Qwen3-VL-2B point → SAM 3: 16 nháp + 1 nháp **cài sai** (5 %) | 10 phút (~35 s / khung) | **ACCEPT 0 · EDIT 1 · DELETE 15 · ADD 0**; theo chuyên gia lô **không có** welded (0 / 17) → nháp đúng 0 / 16; **12 / 16 mask tô cả sợi cáp**; nháp cài sai bị xoá 1 / 1; người khớp chuyên gia 16 / 17 khung |
→ Đường nối kỹ thuật **đạt**; nháp Stage 1 (point → SAM 3) **không giúp người**. Lô B toàn âm → không đo được recall. Sau 2 lô, lớp welded mới có **3 nhãn qua pipeline**.

### 1.3 Số tham chiếu có sẵn (thí nghiệm, không qua pipeline)
- **Model Stage 2 trên toàn TRAIN nhãn chuyên gia** (RF-DETR Small box 7 lớp + Mask2Former mask, khởi tạo COCO, 3 seed): gold 289 khung, **box F1 @ IoU 0,3 có xét lớp 0,641–0,655** (P 0,73–0,81, R 0,54–0,57); theo lớp (trung vị) welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · long scratch 0,18 · bent 0,00. So mốc Stage 1 tốt nhất có box (F1 gộp 0,097): KTC Δ [0,40; 0,62] → **giữ (KEPT) cả 3 seed — ở mức thí nghiệm, chưa ghi vào sổ pipeline**.
- **Gold decision**: số đơn vị độc lập / lớp rất ít — deposit 5 · spaced 4 · broken 3 · crushed 3 · long scratch 2 · welded 1 · bent 1 → luật giữ / bỏ **theo lớp** trả `INSUFFICIENT_CLASS_EVIDENCE` khi < 5 đơn vị (6 / 7 lớp) → chỉ kết luận **gộp**.
- Gold đã bị **đọc nhiều lần** để chọn phương pháp → không còn là test độc lập (chúng tôi ghi "mức tiếp xúc").
- Đường cong học: gộp 7 lớp đạt 0,9 × mốc ở ~1.600 khung; ~5–10 lỗi / lớp → F1 0,60–0,63.
- Thời gian train ước (V3, chưa đo trên pipeline): **1 seed box + mask ~4 giờ 50** trên GPU 6 GB.

### 1.4 Kế hoạch dự kiến (P12 — Stage 2 qua pipeline)
1. `enough` cho welded (3 nhãn pipeline) — người ghi lý do.
2. Nhập nhãn chuyên gia TRAIN cho 6 lớp còn lại với `origin = expert_import` (đã duyệt), để train được đủ 7 lớp.
3. `train` 1 seed (box RF-DETR Small + mask Mask2Former, công thức như trên).
4. `keep` trên gold decision: chấm gộp + theo lớp (ghi INSUFFICIENT đúng thực tế) → người xác nhận ghi KEPT / REJECTED / INCONCLUSIVE.
5. `enable` model làm nguồn nháp cho lớp (cần cổng: "nhanh hơn, chất lượng giữ").
6. Lô mới ~20 khung TRAIN (không trùng lô A / B), nháp từ model Stage 2 + 5 % nháp cài sai → CVAT → người sửa → đếm ACCEPT / EDIT / DELETE / ADD + thời gian → so lô B.
7. Báo cáo **tách**: (a) pipeline nối đúng (các bước, cổng, truy vết, phục hồi) · (b) bằng chứng model (quyết định + mức bằng chứng, "Stage 1 thật chỉ welded; Stage 2 = hỗn hợp 1 lớp pipeline + 6 lớp nhập chuyên gia").

### 1.5 Sáu điểm cần phản biện
| # | Điểm | Đề xuất của chúng tôi |
|---|---|---|
| 1 | `enough` cho welded khi mới có **3 nhãn** pipeline | Cho, ghi lý do "pilot đo quy trình", không phải "đủ nhãn thật" |
| 2 | Model, số seed | RF-DETR Small + Mask2Former, **1 seed** (3 seed khi báo cáo chính thức, không chọn seed tốt nhất) |
| 3 | Luật `keep` | Gộp ≥ mốc → KEPT; theo lớp INSUFFICIENT; mốc = Stage 1 tốt nhất có box, đóng băng trước |
| 4 | Lô mới sau `enable` | 20 khung TRAIN mới, 5 % cài sai, cùng người sửa |
| 5 | So công sửa với lô B | Có — bằng chứng đầu tiên auto-label có giúp người |
| 6 | Ngân sách GPU | ~5 giờ cho 1 seed; đo lại thực tế |

### 1.6 Câu hỏi
1. Vì nhãn chuyên gia **toàn TRAIN** đã có, model Stage 2 lần này gần như **trùng** model thí nghiệm cũ (chỉ thêm 3 nhãn welded). Thí nghiệm có còn ý nghĩa ngoài "nối ống"? Nên (a) chạy như kế hoạch · (b) chỉ train trên **tập con nhỏ** (vd ~20–50 khung / lớp) để mô phỏng dự án mới thật · (c) cách khác? Ưu / nhược mỗi cách.
2. `enough` với 3 nhãn: có làm hỏng **ý nghĩa** cổng "đủ nhãn" (người đọc sau tưởng đã đủ)? Nên có cờ / trạng thái riêng cho pilot không?
3. Luật `keep` khi gold chỉ có 1–5 đơn vị / lớp và đã bị đọc nhiều lần: kết luận gộp có đủ để **bật** model làm nháp không? Nên thêm điều kiện gì (vd cấm `enable` cho lớp INSUFFICIENT, hoặc chỉ bật cho lớp có ≥ N đơn vị)?
4. **So công sửa lô mới (nháp model Stage 2) với lô B (nháp Qwen)**: thiết kế thế nào cho công bằng khi — khung khác nhau, người sửa đã quen giao diện (hiệu ứng học), lô B toàn âm, một người duyệt không chuyên gia? Cần chỉ số nào (thời gian / khung, tỉ lệ ACCEPT, IoU nháp → nhãn cuối, số thao tác, nháp cài sai bị bắt)? Cỡ lô tối thiểu? Có nên lô có **cả dương lẫn âm** chọn theo nhãn chuyên gia?
5. Nháp cài sai 5 %: đủ để biết người duyệt có "gật đầu cho qua" không? Với ~20 khung (~1 nháp cài sai) thì đo được gì?
6. Với GPU 6 GB và mục tiêu "chứng minh vòng Stage 2 chạy thật": nên train **box + mask** hay chỉ **box** (mask lấy từ SAM 3 với box của model làm gợi ý)? Rủi ro mỗi cách.
7. Có rủi ro **rò gold** hay **vòng tròn** nào trong kế hoạch (model train trên nhãn chuyên gia của cùng dataset mà gold được chọn từ đó; gold đã đọc nhiều lần) mà chúng tôi chưa thấy?
8. Định nghĩa "**deploy Phase 1**" hợp lý cho hệ thống này là gì: (a) pipeline nối đủ Stage 1 → Stage 2 cho ≥ 1 lớp, hay (b) phải thêm bằng chứng nháp giúp người nhanh hơn?

## 2. Bảng đối chiếu
### 2a. Pilot ([pilot.md](LVL-CONS-036/pilot.md), sha256 `a8c7b75b`, chép từ `Andy_Note/Pilot.md` 2026-10-19 23:48) — #1152
Phán quyết: **"duyệt chạy P12"**, nhưng P12 = **thí nghiệm tích hợp** (integration validation), **không** chứng minh chất lượng model / 3 nhãn welded có ích. Không dẫn nguồn ngoài (toàn ý kiến; mức chắc chắn tự ghi).
| Ý | Đánh giá Claude | Bằng chứng V0 |
|---|---|---|
| P12 = tích hợp, không phải chất lượng model; câu kết luận mẫu cho báo cáo | **Nhận** — đúng điều câu 1 hỏi; đưa nguyên ý vào README §0 | — |
| Điểm 1 / Q2: `enough` 3 nhãn → cờ `PILOT_ENOUGH` / `ENOUGH_OVERRIDE reason = pipeline_validation` | **Nhận một phần** — code **đã** gắn `REPORTABLE_LOW_N` vào báo cáo số (< 5 đơn vị) và `record_enough` bắt buộc `reason` + `basis`; **chưa** có cờ trong sự kiện trạng thái → ghi `basis = {"mode": "pilot_pipeline_validation"}` (không thêm trạng thái mới, không sửa FID-002) + `status` hiện cờ này | `stage1.enough_report` dòng 378, `record_enough` dòng 382 |
| Điểm 2: 1 seed | **Nhận** (trùng FID-008 Q6) | — |
| Điểm 3 / Q3: KEPT ≠ ENABLE, tách 2 quyết định; không bật cho lớp INSUFFICIENT | **Đã có trong code**: `record_keep` (MODEL_KEPT) và `drafts_enabled` tách; bật **theo lớp**, cần lớp STAGE2 **và** phép đo thời gian `faster_same_quality` cho đúng lớp. **Phát hiện kèm (Claude):** cổng bật cần số đo thời gian, mà số đo cần nháp model trên lô mới → **vòng gà–trứng**; lô đo phải chạy nháp model ở chế độ **thử (trial), chưa `enable`** — README phải ghi cách này | `stage2.drafts_enabled` dòng 453 |
| Điểm 4 / Q4: lô mới có cả dương + âm theo nhãn chuyên gia (10 / 10, 20–30 ảnh) | **Nhận** — tránh lặp lô B toàn âm | RPT-020 §3.3 |
| Điểm 5 / Q4: KPI chính = **giây / khung** + ACCEPT / EDIT / DELETE / ADD; không dùng F1 làm KPI người; click count nếu lấy được | **Nhận** giây / khung + 4 thao tác (đã có `classify_ops`). Click count: CVAT không ghi sẵn (V3, chưa kiểm) → bỏ hoặc ghi "không đo" | `labels/reviewed/*.json` `ops`, `timing` |
| Q5: nháp cài sai 5 % quá ít → **10 %** (~2 nháp / 20 ảnh); chỉ đo "người có nhìn", không đo tỉ lệ bỏ sót | **Nhận** 10 % cho pilot (tham số, không phải mức tối ưu — FID-008 Q4) | `inject_rate` |
| Q6: chỉ train **box** RF-DETR; mask = SAM 3 từ box model | **Nhận (đề xuất Andy chốt)** — `combine_drafts` nhận `mask_preds` từ nguồn bất kỳ → ghép SAM 3 được; giảm GPU (~2 giờ 15 thay vì ~4 giờ 50, V3 theo EXP-010 §1); khớp slide "box → SAM 3". Cần chạy SAM 3 lúc `draft` (GPU ngắn) | `stage2.combine_drafts` dòng 271; EXP-010 §1 |
| Q7: gold đã đọc nhiều lần → gọi "**Validation Gold — NOT independent**", không gọi test set | **Nhận** — trùng FID-008 R2, FID-009 (gold = validation) | `stage2_gold_reads.jsonl` |
| Q8: deploy = (b) pipeline + bằng chứng giúp người; (a) chỉ là orchestration | **Ghi nhận** — quyết định của Andy (PA-042); Pilot nói ADD-11 kỹ thuật (a) đủ, sản phẩm cần (b) | SRS ADD-11a / 11b |
| Q1: chạy full, tập con nhỏ 20–50 ảnh / lớp là **thí nghiệm khác**, không trộn | **Nhận** — P12 giữ full; tập con → đề xuất EXP riêng sau (chưa mở) | — |
### 2b. Grok ([grok.md](LVL-CONS-036/grok.md), sha256 `871c147e`, chép từ `Andy_Note/GROK.md` 2026-10-19 23:49; bảng vỡ định dạng khi dán, nội dung đọc được) — #1153
Phán quyết: chạy để **khép ADD-11a**; siết `enough` pilot + `enable` theo bằng chứng; ưu tiên box 1 seed; lô so sánh có dương / âm; số gold ghi "tiếp xúc cao". Không dẫn nguồn ngoài (ý kiến, mức chắc tự ghi).
| Ý | Đánh giá Claude | So Pilot |
|---|---|---|
| Bảng "chứng minh được / không" (vòng Stage 2, sổ / cổng, ghi keep đúng mức bằng chứng · KHÔNG: model tốt nhờ 3 nhãn, "đủ nhãn" sản xuất, gold độc lập, "auto-label giúp người" với n ≈ 20 + 1 người không chuyên) | **Nhận** — đưa vào README §0 | trùng, Grok chi tiết hơn |
| Điểm 1 / Q2: `reason = pilot_process_only` hoặc trạng thái phụ `ENOUGH_LABELS_PILOT`; `status` không hiện như "đủ thật" | **Nhận cờ trong `basis`**, **không** thêm trạng thái phụ (đổi `store.ALLOWED` = sửa FID-002) | trùng |
| Điểm 3 / Q3: cấm `enable` lớp INSUFFICIENT **hoặc** bật kèm `evidence_level = low`; welded (1 đơn vị) → KEPT gộp, không enable | **Nhận** phương án "không enable lớp INSUFFICIENT" (chặt hơn). Như Pilot, **không thấy** vòng gà–trứng (§2a) → lô đo vẫn phải chạy nháp model **chế độ thử** | trùng hướng |
| Điểm 5 / Q4: so lô B phải ghi hiệu ứng học + khác phân bố; không gọi A / B chính thức (FID-006 bước 3 để sau) | **Nhận** | Grok thêm cảnh báo |
| Q4 chỉ số: thời gian / khung, 4 thao tác, **IoU nháp → nhãn cuối** (box + mask), tỉ lệ bắt nháp cài sai, **precision nháp so chuyên gia** (nội bộ) | **Nhận** — IoU nháp → cuối đã có (`ops.iou_bins`); precision nháp so chuyên gia làm được trên TRAIN (như bảng 17 khung b001) | Grok thêm 2 chỉ số |
| Q4 cỡ lô ≥ 20, tốt hơn **30–40** | **Nhận 30** (giữa Pilot 20–30 và Grok 30–40); công Andy ~35 s / khung → ~20 phút (V3 theo b001) | lệch nhẹ |
| Q5: **giữ 5 %**, ghi hạn chế (chỉ biết "bắt được ≥ 1") | **Khác Pilot (10 %)** → Claude nghiêng **10 %** với lô 30 (~3 nháp cài sai, vẫn chỉ mô tả) — Andy chốt | **mâu thuẫn** |
| Q6: box bắt buộc, mask SAM 3 từ box model; Mask2Former nếu còn GPU (rủi ro chỉ box: chưa chứng minh nhánh mask Stage 2) | **Nhận** — ghi rủi ro này vào README | trùng, Grok nêu rủi ro |
| Q7: không thấy rò kỹ thuật mới; ghi `gold_exposure = high` | **Nhận** | trùng |
| Q8: deploy = **(a)** ADD-11a; (b) là tiêu chí chất lượng / ADD-11b, tách | **Ghi nhận** — Andy quyết (PA-042) | **khác Pilot** (Pilot nghiêng b cho sản phẩm) |
| Tiêu chí chốt trước GPU: cổng không tự quyết · `expert_import` ≠ pipeline · gold không vào train · `status` tách pilot / thật · README duyệt trước | **Nhận** — 4 / 5 đã có test P1 / P2 / P6 / P9; "`status` tách pilot" là việc code mới (nhỏ) | — |
| Q1: (a) như kế hoạch; (b) tập con nhỏ làm thêm sau | **Nhận** | trùng |

### 2c. GPT ([gpt.md](LVL-CONS-036/gpt.md), sha256 `a73a8052`, chép từ `Andy_Note/GPT.md` 2026-10-19 23:48) — #1154
Tệp có **2 phần**: (I) dòng 1–92 GPT đánh giá **Word LVL-RPT-020 v0.1** (Andy gửi kèm) · (II) dòng 200–426 trả lời CONS-036 §1 (dòng 129–184 = §1 dán lại; dòng 104–112 rác quảng cáo). Không dẫn nguồn ngoài (ý kiến, mức chắc tự ghi).
**Phần I — về RPT-020:**
| Ý | Đánh giá Claude | Bằng chứng V0 |
|---|---|---|
| Stage 1 tích hợp đạt ở mức pilot; nháp không giúp người; chưa có Stage 2; chưa gọi deploy | **Nhận** — trùng RPT-020 §0 / §5 | — |
| **P10 c mới chứng minh chắc phần mask**; tiêu chí đòi loại + toạ độ + mask + `annotation_id` → ghi "mask khứ hồi đạt; 3 trường còn lại chờ xác nhận" | **Nhận — đúng.** Hồ sơ chỉ ghi "3 / 3 mask trùng điểm ảnh" (#992); `reports/pipeline/cvat/p10c.json` chỉ có `task_id` / khung, **không có bảng so 4 trường**. Sửa RPT-020 §3.1 / §4 (P10 c → ⚠️) + kiểm lại 4 trường từ `drafts/p10c.json` vs bản kéo về | `reports/pipeline/cvat/p10c.json`, PROJECT_STATUS #992 |
| Khung 354: bất đồng taxonomy, giữ cả 2 bản, phân xử trước khi dùng train | **Nhận** — kho không ghi đè (đã có); thêm: nhãn này **không vào train P12** cho tới khi Andy phân xử | RPT-019 §8a mục 6 |
| FID-008 v1.0 APPROVED vs bản v0.2 DRAFT GPT xem trước | **Đã đúng** — header FID-008 `v1.0 APPROVED 2026-10-19` (QĐ 63, Andy #991) | FID-008 dòng 2 |
| Thứ tự: đóng bằng chứng Stage 1 → 354 → CT-038 + thí nghiệm nháp → duyệt README CT-039 → mới GPU | **Nhận** | — |
**Phần II — về CONS-036:**
| Ý | Đánh giá Claude | So Pilot / Grok |
|---|---|---|
| 3 câu hỏi tách: pipeline chạy? · nháp có ích? · đủ bằng chứng bật theo lớp? — 1 lần chạy chỉ trả lời chắc câu 1 | **Nhận** — khung báo cáo README §0 | trùng, rõ hơn |
| Điểm 2: **dùng checkpoint có sẵn** thay train lại nếu provenance đủ | **Đáng cân nhắc — V0: checkpoint EXP-010 còn trên đĩa** (`runs/LVL-EXP-010/full/box_s0..s2/checkpoint_best_total.pth`, `m2f_s0..s2/best/model.safetensors`). **Nhưng** FID-008 §3.2: sự kiện `experiment` **không mở cổng** pipeline → nhập checkpoint = đổi luật → Andy quyết. Hệ quả: nhánh A không cần GPU train | **mới** |
| Điểm 1 / Q2: tách `PILOT_OVERRIDE` khỏi `ENOUGH_FOR_TRAINING`; hoặc thêm `decision_scope` / `override_reason` để giữ tương thích | **Nhận phương án tương thích** (`basis.mode`) — trùng Pilot / Grok; không thêm 6 trạng thái GPT liệt kê (sửa FID-002) | trùng |
| Điểm 3 / Q3: `KEPT_FOR_PILOT` ≠ `APPROVED_FOR_CLASS`; không đặt ngưỡng "≥ N đơn vị" tuỳ ý; bật pilot = `PILOT_ONLY`, người duyệt mọi nháp | **Nhận** ý; `drafts_enabled` đã tách theo lớp. Trùng điểm gà–trứng: GPT là nguồn duy nhất **gần thấy** (bật "pilot ở cấp pipeline" để đo) | trùng hướng, GPT thận trọng hơn Grok (Grok: ≥ 5 đơn vị) |
| Q4: **có nhánh đối chứng vẽ từ đầu (D)** cùng lô, chia ngẫu nhiên theo nhóm (lớp / độ khó / video), trộn thứ tự; lô **40–60 khung** (20 = thăm dò); lô B chỉ là mốc lịch sử; báo dương / âm riêng (ACCEPT cao trên khung âm không chứng minh gì); tiêu chí thành công đóng băng trước | **Nhận** — đây chính là **FID-006 bước 3** (so A / B với vẽ tay, KPI auto-label, RPT-019 §8a mục 5); công Andy V3: 50 khung × ~35–60 s ≈ 30–50 phút | **mới**, chặt nhất; Pilot 20–30, Grok 30–40 không có nhánh D |
| Q5: tách kiểm an toàn pipeline vs đo hành vi người; lỗi cài **đa dạng loại** (box rộng, mask cả cáp, sai lớp, nháp giả trên khung âm), giấu vị trí | **Nhận** — `inject_errors` hiện chỉ dịch box (và lỗi CT-038) → cần thêm kiểu lỗi; gộp vào CT-038 | **mới** |
| Q6: box-only cho lần đầu; nếu box-only **không** tuyên bố nghiệm thu mask, không bật nháp mask ngay; box → SAM 3 không chắc khắc phục | **Nhận** | trùng, thêm giới hạn tuyên bố |
| Q7: 4 rủi ro — gold dev-exposed · gần trùng khung TRAIN / gold (theo video, không chỉ hash) · vòng tròn nhãn sửa theo model · nhãn 1 người không chuyên ≠ chân lý; đề xuất tập xác nhận mới khoá trước | **Nhận A / C / D.** B: phép chia v3 **theo đơn vị** (FID-009) đã chặn cùng đoạn video → ghi rõ trong README. Tập xác nhận mới trên Hydro: **chưa có nguồn** (gold 289 là toàn bộ phần đánh giá) → ghi hạn chế. **Claude thêm (từ ý GPT §2.1):** 3 nhãn welded nằm trên khung **TRAIN đã có nhãn chuyên gia** → `expert_import` + nhãn pipeline **trùng khung** → cần luật ưu tiên (nhãn pipeline thay nhãn chuyên gia trên cùng khung, ghi rõ) | GPT sâu nhất |
| Q8: tách **Phase 1A** (pipeline tích hợp) / **1B** (hỗ trợ gán nhãn được chứng minh) / production | **Ghi nhận** — dung hoà Pilot (b) và Grok (a); Andy quyết (PA-042) | **dung hoà** |
| Q1: chọn (c) **2–3 nhánh**: A tích hợp (checkpoint có sẵn hoặc 1 seed) · B giá trị vận hành (lô mới có đối chứng) · C ít nhãn 5 / 10 / 20 / 50 (nếu còn ngân sách) | **Nhận A + B cho P12**; C = EXP riêng sau (trùng Pilot / Grok) | trùng, có cấu trúc |
| 5 điều chốt trước GPU: mục tiêu (tích hợp hay đo công) · box / box + mask · ngưỡng quyết định · cỡ lô + tỉ lệ dương / âm chọn trước · ghi gold dev-exposed | **Nhận** — đúng danh sách Andy cần quyết | — |

### 2d. GPT vòng 2 — phản biện README EXP-039 v0.1 ([gpt_r2_exp039.md](LVL-CONS-036/gpt_r2_exp039.md), sha256 `6f571ccc`, chép từ `Andy_Note/GPT.md` 2026-10-20 00:12) — #1170
Phán quyết: **duyệt có điều kiện** phần chuẩn bị + test CPU; **chưa** duyệt GPU / CVAT tới khi đóng 3 điểm P0. Không dẫn nguồn ngoài.
| Ý (mức GPT) | Đánh giá Claude | Bằng chứng V0 |
|---|---|---|
| P0-1 Lô đo từ train-val EXP-010 chưa độc lập; ưu tiên mở khoá test **theo video độc lập**; không được → đổi tên kết luận "pilot đo công sửa trên dữ liệu phát triển đã tiếp xúc"; kiểm near-duplicate trước khi chọn | **Nhận phần đổi tên + kiểm trước.** **Không nhận "video độc lập"**: phép chia Hydro v3 theo **đơn vị lỗi**, không theo video — **cả 18 video có mặt ở train, val và test** (train-val EXP-010: 17 video, đều có trong phần train) → Hydro **không có** video độc lập; mở test chỉ đổi "đã dùng chọn ngưỡng" lấy "đề thi", không bớt trùng video. Giữ (a) train-val, kết luận Phase 1B chỉ ở nghĩa hẹp | `split/v3/split_assignment.csv` cột `video` / `split`; cache EXP-010 `box/valid` |
| P0-2 Đơn vị bootstrap chưa rõ | **Nhận — ghi rõ:** dùng `score.units_of` + `score.bootstrap_f1` (đơn vị = **đơn vị lỗi vật lý** của nhãn; khung sạch → `clean:<video>`; 2.000 lần; lần lấy mẫu rỗng → F1 0); báo số cụm; < 5 cụm → ghi "KTC không đáng tin" | `src/lvl/score.py` dòng 90–110 |
| P0-3 Chưa có bằng chứng code chặn trial / enable / INSUFFICIENT; cần 5 test (INSUFFICIENT không enable · trial không ghi nhãn chưa duyệt vào kho · override ghi người / lý do / phạm vi / thời điểm · draft bị chặn khi chưa enable + không trial · lỗi push / pull không đánh dấu thành công) | **Nhận** — đúng việc #1166 (P13–P16); thêm 2 test GPT nêu: trial không vào kho / không đổi trạng thái lớp; lỗi push / pull → `exit = error`, không sự kiện (P8 đã có phần này) | `tests/test_lvl_pipeline.py` P8 |
| P1 `keep_scope = pipeline_pilot`, `model_quality_claim = development_evidence_only` | **Nhận** — ghi vào sự kiện `keep` (trường bổ sung, không đổi trạng thái) | — |
| P1 Cân bằng lớp / độ khó; ghép cặp theo lớp + số lỗi rồi chia 1 / cặp; đóng băng manifest + seed trước suy luận; ghi cụm video | **Nhận** — ghép cặp theo (lớp chính, số lỗi trên khung, có / không lỗi) | — |
| P1 B1: thêm phân vị, tổng thời gian, tỉ lệ khung xoá hết nháp, thời gian dương / âm riêng, KTC theo cụm; trung vị đạt nhưng KTC chứa "không cải thiện" → "chưa đủ bằng chứng" | **Nhận một phần.** Giới hạn V3: CVAT không cho giờ **từng khung** (chưa kiểm API sự kiện CVAT) → đo theo task: tách task theo **dương / âm** (8 task × 5 khung: M+ D+ M− D− ×2) → có thời gian dương / âm riêng, n = 4 task / nhánh; phân vị từng khung **không đo** (ghi rõ). Quy tắc "chưa đủ bằng chứng" thành luật chính thức | RPT-020 (giờ chỉ theo task) |
| P1 B2: khoá định nghĩa F1 (1-1, đúng lớp, box trùng, khung âm, GT rỗng); báo P / R riêng; 0,05 là ngưỡng dự án, Andy xác nhận; không mù (người biết đang sửa nháp) | **Nhận** — `score.match` (Hungarian 1-1, IoU ≥ 0,3, chỉ cặp hợp lệ; thừa = FP kể cả trên khung âm; thiếu = FN) theo từng lớp; giới hạn "không mù" ghi §6 | `score.py` dòng 58–68 |
| P1 Cài sai 10 % chỉ 2–3 → báo số tuyệt đối | **Nhận** (đã ghi "chỉ mô tả") | — |
| P1 Train thử 1 epoch ghi rõ "kiểm lệnh, không đánh giá" | **Nhận** | — |
| P2 KTC mẫu nhỏ; lô B chỉ là mốc lịch sử | Đã có trong v0.1 | — |
**Kết quả:** README EXP-039 → v0.2 (§0, §2, §3.3–3.5, §6, §8 câu 1 thêm số liệu video).

### 2e. Grok vòng 2 — phản biện README EXP-039 v0.1 ([grok_r2_exp039.md](LVL-CONS-036/grok_r2_exp039.md), sha256 `c7bd3c51`, chép từ `Andy_Note/GROK.md` 2026-10-20 00:12; bảng vỡ định dạng khi dán) — #1171
Phán quyết: **"duyệt để chạy sau khi Andy chốt §8"** — mức sẵn sàng cao; trả lời §8 **trùng cả 4 đề xuất Claude** (1a · 7 lớp · giữ 0,8 / 0,05 · 354 không chặn). Không dẫn nguồn ngoài.
| Ý | Đánh giá Claude | So GPT §2d |
|---|---|---|
| Lô đo train-val: kết quả B1 / B2 là **"upper bound"** (cận trên) — in đậm trong giới hạn; không lấy TRAIN, không mở test trừ khi Andy chủ động | **Nhận** cách gọi "cận trên" — thêm vào §0 / §6 | trùng hướng; GPT đòi video độc lập (Hydro không có — V0 §2d) |
| Ngưỡng là mốc công bố, không phải phép thử thống kê đủ mạnh; KTC bắt buộc; cắt ngưỡng → "chưa kết luận"; không đổi ngưỡng sau chạy | Đã có trong v0.2 (luật quyết định) | trùng |
| Ghi giờ từng task; **phân tích phụ nửa đầu vs nửa sau phiên** (hiệu ứng học) | **Nhận** — v0.2 có 8 task → so task 1–4 vs 5–8 (phụ, mô tả) | **mới** |
| 4 task × 10 xen kẽ (theo v0.1) | v0.2 đã đổi 8 × 5 tách dương / âm (theo GPT) — vẫn xen kẽ, không mâu thuẫn ý Grok | khác cỡ task, cùng nguyên tắc |
| Cài sai 10 % 4 kiểu chỉ mô tả · Mask2Former / SAM 3 chỉ lưu so · train thử tách artifact, không keep | Đã có | trùng |
| F1 so chuyên gia là **proxy**, không phải chân lý; bất đồng ghi, không tự phân xử | Đã có (§6) | trùng |
| Checklist trước khi chạy (CPU → lô đo → CVAT → báo cáo) | **Nhận** — khớp §3; Grok **không** nêu test cổng trước GPU (GPT P0-3 có — giữ A5) | GPT chặt hơn |
### 2f. Pilot vòng 2 — phản biện README EXP-039 v0.1 ([pilot_r2_exp039.md](LVL-CONS-036/pilot_r2_exp039.md), sha256 `e8363efc`, chép từ `Andy_Note/Pilot.md` 2026-10-20 00:14; có ký hiệu trích dẫn rác `turn47search28`) — #1172
Phán quyết: **"duyệt EXP-039 với 4 chỉnh sửa nhỏ"**; EXP-039 = pipeline validation + human-efficiency validation, **không** phải model validation. Không dẫn nguồn ngoài.
| Ý | Đánh giá Claude | Ghi chú |
|---|---|---|
| Train-val dùng được cho 1A; gọi là **"Operational Validation Dataset"**, không phải "Independent Evaluation"; F1(M) vs F1(D) sẽ lạc quan | **Nhận** tên gọi — cùng ý "dữ liệu phát triển đã tiếp xúc / cận trên" (GPT / Grok) | 3 nguồn cùng hướng |
| B1: báo **cả** tỉ số M ÷ D **và** hiệu tuyệt đối D − M (giây / khung) — 0,8 ở 20 s và 100 s / khung khác nhau | **Nhận** — thêm hiệu tuyệt đối vào B1 (báo, không thêm ngưỡng) | **mới** |
| B2: thêm **edit burden** (trung vị số thao tác / khung, số đối tượng phải sửa) — F1 bằng nhau ≠ công sửa bằng nhau | **Nhận** — báo phụ: thao tác / khung (M: EDIT + DELETE + ADD; D: ADD) | **mới** |
| Cài sai 10 % | Đã có (QĐ 72) | trùng |
| "Khác Claude": giữ **box + Mask2Former** nguyên bản, SAM 3 chỉ so | **Đã đúng như v0.2** (QĐ 72: mask nháp = Mask2Former s0; SAM 3 chỉ lưu so) — Pilot hiểu nhầm là Claude bỏ Mask2Former | không lệch |
| `enable` trong P12 chỉ mở **chế độ thử / experimental**, không production | **Đã có:** P12 **không `enable`** lớp nào; lô M dùng `draft --trial` (FID-008 §3.9c) — đúng ý, chặt hơn | trùng |
| Báo cáo tách A Pipeline (PASS / FAIL) · B Human Effort · C Model Quality (**chỉ mô tả**, không dùng quyết định sản phẩm) | **Nhận** — v0.2 tách A / B / C cùng nội dung; ghi rõ C chỉ mô tả | trùng |
| "đốt 5 giờ GPU" | Thông tin cũ — QĐ 70 dùng checkpoint, GPU ~10–20 phút | — |

**Kết luận phản biện README (GPT · Grok · Pilot):** cả 3 duyệt có điều kiện; không còn điểm chặn ngoài (1) Andy chốt §8 và (2) A5 — test cổng xanh trước GPU (việc code #1166).

**Tóm tắt sửa kế hoạch từ Pilot:** cờ pilot trong `basis` của `enough` · nháp model chạy chế độ thử trước `enable` · lô 20–30 khung cân dương / âm · KPI giây / khung · cài sai 10 % · chỉ box + SAM 3 (chờ Andy) · ghi "Validation Gold, not independent".

## 3. Kết luận
**Cả 3 nguồn đồng ý:** P12 = **thí nghiệm tích hợp** — chứng minh vòng Stage 2 chạy qua pipeline, **không** chứng minh model tốt hơn hay 3 nhãn welded có ích · `enough` cờ pilot · 1 seed · không bật nháp lớp INSUFFICIENT · lô mới có dương + âm · KPI người = giây / khung + thao tác, không F1 · ưu tiên box + SAM 3 · gold = "development-exposed", không phải test độc lập · tập con ít nhãn = EXP riêng.
**Đề xuất sửa kế hoạch P12 (Claude, chờ Andy):**
| # | Sửa | Nguồn |
|---|---|---|
| S1 | `enough` welded ghi `basis.mode = pilot_pipeline_validation`; `status` hiện cờ pilot (code nhỏ + test) | 3 nguồn |
| S2 | **Nhánh A tích hợp:** train 1 seed **box RF-DETR** qua lệnh `train` — **hoặc** nhập checkpoint EXP-010 có sẵn (không GPU train; cần Andy đổi luật "experiment không mở cổng") | 3 nguồn · GPT (checkpoint) |
| S3 | Mask = SAM 3 từ box model; báo cáo **không** nghiệm thu nhánh mask Stage 2 | 3 nguồn |
| S4 | `keep` ghi quyết định; `enable` **không** bật lớp INSUFFICIENT; lô đo chạy nháp model **chế độ thử** (gỡ vòng gà–trứng cổng `enable`) | 3 nguồn + Claude |
| S5 | **Nhánh B đo công** = FID-006 bước 3: lô mới **40–60 khung** TRAIN (dương + âm theo chuyên gia, chọn trước, không trùng A / B), chia ngẫu nhiên theo nhóm vào **M (nháp model)** / **D (vẽ từ đầu)**; báo dương / âm riêng; tiêu chí thành công chốt trước | GPT (Pilot / Grok: không có D) |
| S6 | Nháp cài sai **10 %**, nhiều kiểu (box lệch, mask cả cáp, sai lớp, nháp giả trên khung âm) → mở rộng CT-038 | Pilot + GPT (Grok: 5 %) |
| S7 | Luật trùng khung: khung có nhãn pipeline → dùng nhãn pipeline, bỏ nhãn chuyên gia khung đó; khung 354 **loại khỏi train** tới khi Andy phân xử | Claude (từ GPT) |
| S8 | Báo cáo tách **A tích hợp / B bằng chứng model / C công người**; mốc Phase 1A / 1B nếu Andy chọn | 3 nguồn + GPT |
| S9 | Sửa **RPT-020** v0.2: P10 c → "mask khứ hồi đạt; loại / toạ độ / `annotation_id` chờ kiểm" + kiểm 4 trường | GPT phần I |
**Andy quyết trước khi viết README:** (1) nhánh A train 1 seed hay nhập checkpoint EXP-010 · (2) box-only hay box + mask · (3) có nhánh B đối chứng vẽ tay 40–60 khung trong P12 không (~30–50 phút công Andy, V3) · (4) cài sai 5 % hay 10 % · (5) định nghĩa deploy: (a) / (b) / Phase 1A–1B (PA-042) · (6) khung 354.

### 3b. Tổng hợp vòng 2 — phản biện README EXP-039 (§2d GPT · §2e Grok · §2f Pilot) → README v0.2 → **v1.0 APPROVED** (QĐ 75, Andy #1173)
| Chủ đề | Chốt (ý hợp lý nhất) | Nguồn |
|---|---|---|
| Diễn giải | EXP-039 = **pipeline validation + human-efficiency validation**, không phải model validation; báo cáo **A Pipeline (đạt / không) · B Công người · C Chất lượng model (chỉ mô tả)** | 3 nguồn |
| Lô đo | train-val EXP-010 = **"Operational Validation Dataset"** — kết quả B là **cận trên**; không có video độc lập trong Hydro (V0 Claude) → không mở test | GPT · Grok · Pilot + V0 |
| Chọn / chia khung | kiểm gần trùng trước; **ghép cặp** theo (dương / âm, lớp, số lỗi, video) rồi chia M / D; đóng băng manifest + seed trước suy luận | GPT |
| Thời gian | 8 task × 5 khung tách dương / âm, xen kẽ; **tỉ số M ÷ D + hiệu tuyệt đối D − M**; phân tích phụ task 1–4 vs 5–8 | GPT · Pilot · Grok |
| Chất lượng | `score.match` 1-1 IoU 0,3 đúng lớp; P / R / F1; KTC bootstrap theo đơn vị lỗi (`units_of`), < 5 cụm → "không đáng tin"; **edit burden** | GPT · Pilot |
| Luật quyết định | 1A = A1–A5; 1B = 1A + B1 (≤ 0,8) + B2 (cận dưới KTC hiệu > −0,05); KTC cắt ngưỡng / dương–âm ngược → **"chưa đủ bằng chứng"**; kết quả âm hợp lệ | GPT · Grok |
| Cổng | **A5:** test trial / enable / INSUFFICIENT / nháp thử không vào kho / lỗi push-pull không ghi thành công — **xanh trước GPU**; không `enable` trong P12; `keep_scope = pipeline_pilot` | GPT · Pilot |
| Không nhận | video độc lập (Hydro không có) | GPT P0-1 |

## 4. Không nhận
| Ý | Nguồn | Lý do |
|---|---|---|
| Thêm trạng thái mới (`ENOUGH_LABELS_PILOT`, `PILOT_OVERRIDE`, `KEPT_FOR_PILOT`, `APPROVED_FOR_CLASS`, `TRAINED`, `EVALUATED`…) vào máy trạng thái lớp | Grok Q2 · GPT §2.2 | đổi `store.ALLOWED` = sửa FID-002 APPROVED; cùng nghĩa đạt được bằng `basis.mode` + sự kiện model tách sẵn (`record_keep` / `drafts_enabled`); GPT cũng nói "không cần đổi kiến trúc nếu đã tách" |
| `enable` kèm `evidence_level = low` cho lớp INSUFFICIENT | Grok Q3 | chọn phương án chặt hơn (không bật), lô đo dùng chế độ thử |
| Click count CVAT | Pilot Q4 | CVAT không ghi sẵn (V3, chưa kiểm) → ghi "không đo" |
| Tập xác nhận mới độc lập trên Hydro | GPT §2.7 | gold 289 là toàn bộ phần đánh giá của phép chia v3 — không còn ảnh Hydro chưa tiếp xúc; ghi hạn chế |

## 5. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-19 | Request (Andy #1150) |
