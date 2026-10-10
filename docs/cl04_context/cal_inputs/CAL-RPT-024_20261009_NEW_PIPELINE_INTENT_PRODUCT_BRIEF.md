> **Bản chép** từ `D:\Auto_Label\docs\records\CAL-RPT-024_20261009_NEW_PIPELINE_INTENT_PRODUCT_BRIEF.md` @ CAL commit `8fc60d7` (2026-10-10). Liên kết nội bộ (`exp_data/…`, `CLAIM_REGISTER.md`, mã CLM / FID) tra theo [CAL_REFERENCES.md](../../cl02_normative_references/CAL_REFERENCES.md). **Không sửa nội dung bản chép**; bản gốc ở CAL.

# CAL-RPT-024 — Ý định pipeline mới, sản phẩm công nghệ, đề bài và bộ hồ sơ tách dự án
ID: CAL-RPT-024 | Version: v0.2 | Status: DRAFT — chờ Andy duyệt (chưa gửi ai) | Date: 2026-10-09 (v0.2 2026-10-10: §6b làm rõ good-enough, định nghĩa lớp, OBB, SAM ở Stage 2 + §7b sơ đồ EN + truy vết L1–L12)
Owner: Andy Phan | Author: Claude | Basis: 3 slide James 09/10 (`docs/consultation/LineVue/Flowchart/1–3.jpg`, `all.jpg` có đánh số 1–10 của Andy; Andy chuyển từ `NewPipeline/` sang đây 2026-10-10); bài phân tích của Andy `docs/consultation/LineVue/PIPELINE LINEVUE.md`; bản tư vấn AI `docs/consultation/LineVue/261007_NEWPIPELINE.md`; ý định Andy nói trong phiên 28 (đa ngành + nhánh detect sản phẩm; tách dự án riêng); [CAL-RPT-023](CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md) v0.2 §12; `config/fid_registry.json`; CLAIM_REGISTER.
Ký hiệu: **(SL)** chữ trên slide · **(V0)** đã kiểm trong dự án (có CLM / registry) · **(A)** Andy nói · **(V3)** suy luận của Claude, cần James / Andy xác nhận.
Hình: [fig1 — lưu đồ pipeline dự án mới](exp_data/CAL-RPT-024/fig1_pipeline_new_project.png) · [fig2 — cách tách dự án](exp_data/CAL-RPT-024/fig2_project_split.png) (sinh bằng `python scripts/build_rpt024_flowchart.py`).

## 0. Thông điệp chính
1. **Ý định đa ngành của Andy khớp với slide James.** Slide mô tả một quy trình gán nhãn **theo lớp, theo dự án, dữ liệu khách không gộp**, và không nhắc đến cáp hay Hydro ở đâu. Đây là nền tảng auto-label cho nhiều khách, không phải dự án Hydro thứ hai.
2. **Slide KHÔNG nói "bỏ Hydro / reset công nghệ".** Bản tư vấn AI kết luận như vậy, nhưng đó là suy diễn quá chữ trên slide. Pipeline Hydro hiện tại (RF-DETR → Mask2Former → CVAT → train lại → so trên tập cố định) **chính là Stage 2 của slide**, đã chạy được trên một lĩnh vực.
3. **Nhánh "detect sản phẩm trực tiếp" (ý định B của Andy) chưa có trên slide.** Model Stage 2 trên slide chỉ là *"Pre-label model"*. Việc dùng model đó để kiểm tra thật là phần Andy mở rộng, phải hỏi James (TP-027).
4. **Số đo của CAL chỉnh lại hai giả định trên slide:**
   - VLM tại chỗ yếu: Qwen2.5-VL-3B đạt F1 22,4%, so với 72,1% của GPT-6 (CLM-267, CLM-262).
   - SAM 3 yếu với vết mảnh (CLM-184).
   - Train sớm một model nhỏ (~44 box / lớp) đã ngang GPT-6 (CLM-262).

   Vì vậy sản phẩm nên **vào Stage 2 sớm**, và số ảnh cần ở bước "Enough labels to train?" do FID-218 đo trên Hydro.
5. **Khuyến nghị tách thành dự án riêng (repo riêng).** Code lõi CAL được dùng chung một chiều theo tag. Hydro trở thành **bộ đề kiểm tra có đáp án** của nền tảng. Bộ hồ sơ khởi tạo gồm 10 tài liệu (§9).

## 1. Slide nói gì (đọc trực tiếp, chỉ chữ trên slide)
| Slide | Nội dung (SL) | Ghi chú đọc |
|---|---|---|
| 1 · Cold start: first labels for a new class | 1 Define class (*Type, anchors, prompts*) → 2 Build gold set (*People label a small set; it is never trained on*) → 3 VLM finds items (*Boxes or points. Qwen locally; GPT only if data is public*) → 4 SAM 3 makes masks (*Box prompt → mask → OBB*) → 5 Good enough? (*Score the drafts on the gold set*) → YES: *VLM + SAM 3 draft — In Stage 1: people check and adjust* / NO: *People label — Stage 1 starts from scratch in CVAT* → *Go to labeling loop, Stage 1*. Ghi chú: *Runs once per class, per project. Client data is never pooled, so every project starts here. Classes join the loop at different times* · *Gold set scores every model, now and later. It is never used for training.* | Andy tô vàng "In Stage 1" ở cả nhánh YES và NO → kết quả cold start **quyết định Stage 1 chạy ở chế độ nào** (có nháp máy hay gán tay), cả hai đều vào Stage 1 |
| 2 · Labeling loop in two stages | **Stage 1** (*No pre-label model yet*): Next batch → VLM finds items → SAM 3 masks (*Box → mask → OBB*) → People verify (*Fix drafts in CVAT; labels saved*) → Enough labels to train? (*e.g. [__] images*) → NO lặp / YES → **Stage 2** (*The pre-label model drafts, and is retrained as verified labels grow*): Train model v1 (*On all verified labels*) → Model drafts (*Pre-label model: boxes and masks*) → People verify → Retrain due? (*N new labels since last train*) → YES Retrain (*Kept if better on the gold set*) / NO lặp | Andy đánh số 1–5 (Stage 1) và 6–10 (Stage 2). **Số ảnh để train để trống.** Stage 2 **không còn VLM, không còn SAM 3**: model tự ra box + mask |
| 3 · Action Items & Next Steps | 1 LineVue GPT Test (*specialized dataset; ~50 images; visual inspection of output*) · 2 Open Source Models (*Qwen family; local execution; compare box accuracy against proprietary models*) · 3 Pipeline Build (*single-user pipeline version; core auto-labeling loop integration; base infrastructure for Phase 1 testing*) | LineVue = tên một **bộ dữ liệu chuyên ngành** cần thử. Slide không nói là ngành gì, của ai, có được gửi cloud không |

## 2. Đánh giá bài suy luận của Andy (`PIPELINE LINEVUE.md`)
**Đúng (giữ):**
- VLM + SAM 3 là công cụ nháp thô **khi chưa có dữ liệu để train**; Stage 1 là nơi tạo dataset sạch.
- Stage 2 thay VLM bằng model pre-label → giảm chi phí GPT / Qwen, nhanh hơn, chính xác hơn.
- Dữ liệu khách không gộp; mỗi khách có lớp riêng, gold riêng, model riêng.
- Gold không bao giờ train, dùng chấm mọi model; cold start là điểm kiểm khả thi trước khi chạy hàng loạt.

**Cần sửa (đối chiếu dữ liệu thật):**
| Câu trong bài | Thực tế | Nguồn |
|---|---|---|
| Hydro "Pooling dữ liệu nhiều khách hàng" | Hydro là **một** bộ công khai (CableInspect-AD), không có dữ liệu khách nào để gộp | V0 (L0 chỉ có adapter Hydro + nguồn phụ FID-107 tách vai trò) |
| Hydro "Có fusion logic L3" | L3 (FID-401 / 402 / 403) đều **DRAFT**, chưa code; production không có L3 | V0 `fid_registry.json` |
| "Synthetic có (FID-601, FID-611)" | Synthetic = nhánh LS **FID-801…806**; 601 = lõi chấm điểm, 611 = chấm chéo theo cáp. Synthetic copy-paste **âm tính** với RF-DETR (CLM-318), không ở production | V0 |
| Hydro gold set = "S1 table" | Table S1 (bài báo tr.34) là **bảng định nghĩa 7 lớp lỗi** cho người gán nhãn, không phải gold. Gold của Hydro = nhãn chuyên gia trên tập test cố định / holdout v0.3 (FID-102, PA-132) | V0 ARC-001 §3.7 |
| Hydro "Cold start: không có bước kiểm tra lớp mới" | Đã có đặc tả **FID-218 giả lập cold start trên Hydro** (APPROVED, chưa chạy) | V0 |
| Stage 1 "Đủ 1–2k ảnh?" | Slide để trống (*e.g. [__] images*). Số đo CAL: ~44 box / lớp đã ra F1 72,1% (CLM-262) → N có thể nhỏ hơn nhiều; đo bằng FID-218 | SL + V0 |
| Stage 2 "Model detect → SAM 3 mask" | Slide 2 Stage 2: *Pre-label model: boxes and masks* — model tự ra mask, **không có SAM 3** | SL |
| "Slide 1 chỉ test trên gold set nhỏ (<50 ảnh)" | "~50 images" là của **LineVue GPT Test** (slide 3), không phải cỡ gold set; slide không nêu cỡ gold | SL |

## 3. Đánh giá bản tư vấn AI (`261007_NEWPIPELINE.md`)
Bản này là ý kiến tư vấn (CLAUDE.md L3: AI khác chỉ là tư vấn, đồng ý ≠ bằng chứng). Có 3 lỗi ảnh hưởng tới quyết định:
1. **"James muốn reset, bỏ mô hình Hydro, chuyển toàn bộ pipeline Hydro sang LineVue"** → **không có trên slide**. Slide không nhắc Hydro; không nói thay RF-DETR / Mask2Former. Đọc đúng hơn: James đưa quy trình **tổng quát cho khách mới**; Hydro là bằng chứng một lĩnh vực.
2. **"LineVue = nền tảng AI kiểm tra đường dây của James"** → **chưa xác minh** (V3). Slide 3 chỉ ghi *"LineVue GPT Test — specialized dataset"*. Có thể là tên bộ dữ liệu hoặc sản phẩm của bên khác; phải hỏi (TP-027).
3. **So sánh Hydro sai:**
   - "VLM được dùng trong auto-labeling Hydro (FID-113, FID-214)" sai: 113 là đo đủ dữ liệu, 214 là mask giả bằng Mask2Former. VLM ở Hydro **chỉ là thí nghiệm** (CLM-262, 267).
   - "Hydro không có gold set / train một lần / không có active learning" cũng sai. Hydro có tập test cố định, có luật thay checkpoint (FID-703), có train lại từ nhãn đã duyệt (FID-701 / 702) và có vòng CVAT (FID-501…505).
   - Lỗi nhỏ: "Owen" → Qwen.

**Phần dùng được:** định nghĩa dataset = ảnh + nhãn + metadata + quy tắc + lineage (khớp hướng FID-101 / 102 / 112). Lưu ý: số "box xoay bị bỏ → F1 lệch 2,5 điểm" khớp V0 (80,6 → 83,1, CLM-325 / 326).

## 4. Kết luận ý định
| Bên | Ý định | Mức chắc |
|---|---|---|
| James (slide) | Quy trình gán nhãn **tổng quát cho khách mới**: cold start theo lớp + gold không train → Stage 1 (VLM + SAM 3 nháp, người sửa) → Stage 2 (model pre-label, train lại, giữ nếu tốt hơn trên gold); dữ liệu khách không gộp; GPT chỉ khi dữ liệu công khai; bước đầu: thử GPT trên LineVue ~50 ảnh, đo Qwen, dựng pipeline một người dùng cho Phase 1 | SL |
| Andy — A | Auto-label **đa ngành**, Hydro là bài thử | A; **khớp slide** (V3 mạnh) |
| Andy — B | **Nhánh detect sản phẩm trực tiếp** (dây chuyền / hiện trường) từ model Stage 2 | A; **slide chưa có** → hỏi James |
| Chung | Không thay Hydro; Hydro = Stage 2 đã chạy + bộ đề kiểm tra có đáp án cho nền tảng | V3 (suy từ slide + V0) |

## 5. Sản phẩm công nghệ tương ứng
| Sản phẩm | Là gì | Thành phần | Có sẵn từ CAL (V0) | Phải làm mới |
|---|---|---|---|---|
| **SP1 — Nền tảng auto-label theo dự án** (lõi, khớp slide) | Công cụ một người dùng (Phase 1) đưa một lớp lỗi mới của một khách từ 0 nhãn tới model pre-label + bộ nhãn mask | ProjectConfig · nhập dữ liệu + lineage · gold builder · nháp cold start (VLM / SAM, chọn theo hình dạng lớp) · cổng good-enough · CVAT · train lại + luật thay theo gold · xuất COCO mask + OBB | L0 manifest / M2 / `label_role` (D.1, D.2), chấm theo hình dạng (601), CVAT (501–505), train lại (701–703), RF-DETR + Mask2Former | ProjectConfig, gate tách dự án, gold builder, good-enough, nhánh VLM (sau khi đo Qwen 7B), xuất OBB, gói một người dùng (RPT-023 §12.2: FID dự kiến 114 / 906 / 612 / 613 / 220 / 508 + 905) |
| **SP2 — Detector triển khai** (nhánh B, có điều kiện) | Model Stage 2 tốt nhất trên gold, đóng gói chạy trên ảnh / video thật của khách (dây chuyền sản xuất hoặc hiện trường) | xuất model + ngưỡng vận hành · chạy ảnh mới chưa nhãn (FID-108) · đo ngoài phân phối (FID-606) · ghi lỗi về lại vòng gán nhãn | FID-108 PARTIAL, 606 DRAFT; CAL-RES-032 (xem video dây chuyền) | đặc tả riêng **sau** khi James trả lời TP-026 / 027; yêu cầu tốc độ / phần cứng chưa biết |
| **SP0 — Bộ đề kiểm tra Hydro** (nội bộ) | Mỗi phiên bản SP1 chạy cold start giả lập trên Hydro (công khai, có đáp án chuyên gia) và phải đạt trước khi dùng cho khách | FID-218 + holdout v0.3 + chấm M2 | đặc tả 218 APPROVED, holdout v0.3 APPROVED (D.0 chưa khoá) | chạy sau cổng D |

## 5b. So sánh pipeline LineVue ↔ Auto-Label CAL (Andy hỏi 2026-10-10)
**Giả thuyết của Andy:** "Hai pipeline gần giống nhau. Chỉ khác ở đầu vào: có công đoạn thử test lẻ, đạt thì chuyển sang làm đại trà và train giống auto-label."
**Kết luận sau khi kiểm (V0 code / registry / CLM + chữ trên slide): ĐÚNG về cơ bản, có 1 điểm cần chỉnh và 4 khác biệt nhỏ ở phần sau.**
- **Đúng:**
  - Stage 2 của LineVue (model nháp → người duyệt → train lại khi đủ N nhãn → giữ nếu tốt hơn trên gold) **chính là vòng L1 → L4 → L6 của CAL** (RF-DETR → Mask2Former → CVAT → FID-701 / 702 → FID-703).
  - CAL không có cold start và Stage 1 vì Hydro **có sẵn nhãn chuyên gia**: 2.418 box train, 128 lỗi vật lý, 433 khung có mask (CLM-213). Nên CAL vào thẳng Stage 2.
- **Chỉnh:** bước thử trên gold **không phải cổng "đạt mới được đi tiếp"**. Theo slide 1, cả YES lẫn NO đều vào Stage 1. Bước thử quyết định **Stage 1 chạy ở chế độ nào**:
  - Có nháp VLM + SAM 3 thì người duyệt chỉ sửa.
  - Không đạt thì gán tay từ đầu trong CVAT.

  Lô đại trà vẫn chạy dù thử không đạt, chỉ tốn công người hơn.
- **4 khác biệt ở phần sau (ngoài đầu vào):**
  - (a) **Kích hoạt train lại:** LineVue tự động khi đủ N nhãn mới. CAL train lại theo kế hoạch / thí nghiệm, chưa có kích hoạt tự động (FID-703 PARTIAL).
  - (b) **Lớp:** LineVue nhận lớp mới **từng lớp một, vào vòng ở các thời điểm khác nhau**. CAL có 7 lớp cố định của một bộ dữ liệu.
  - (c) **Đánh giá:** LineVue dùng gold set theo lớp do người gán. CAL dùng tập test cố định / holdout v0.3 từ nhãn chuyên gia. Cùng khái niệm "không bao giờ train", khác nguồn.
  - (d) **Đầu ra và dữ liệu:** LineVue xuất mask → OBB, tách theo dự án khách. CAL xuất COCO mask cho một bộ công khai, chưa xuất OBB.

**Bảng so sánh quy trình theo công đoạn:**
| Công đoạn | LineVue (slide) | CAL (Hydro, V0) | Giống / khác |
|---|---|---|---|
| ① Nguồn nhãn ban đầu | chưa có nhãn; khách định nghĩa lớp (type · anchors · prompts) | có sẵn nhãn chuyên gia (CLM-213) | **Khác** |
| ② Thử trên tập nhỏ (cold start) | gold set (không train) → VLM + SAM 3 nháp → chấm trên gold | không cần; VLM chỉ được **đo** (GPT-6 72,1%, Qwen-3B 22,4% — CLM-262 / 267) | **Khác** |
| ③ Gán đại trà trước khi có model (Stage 1) | nháp VLM + SAM 3 hoặc gán tay → CVAT → đủ N nhãn? | bỏ qua (nhãn chuyên gia thay Stage 1) | **Khác** |
| ④ Train model v1 | "pre-label model" (chưa chỉ định loại) trên mọi nhãn đã duyệt | RF-DETR Small + Mask2Former train trên nhãn chuyên gia | **Gần giống** (LineVue chưa chọn model) |
| ⑤ Vòng Stage 2 | model nháp box + mask → CVAT → đủ N nhãn mới → train lại | L1 (RF-DETR → Mask2Former, SAM 2 dự phòng) → L4 CVAT (FID-501…505) → L6 train lại (FID-701 / 702) | **Giống** (khác kích hoạt train lại, (a)) |
| ⑥ Giữ model / đánh giá | giữ nếu tốt hơn trên gold | giữ nếu tốt hơn trên tập cố định (FID-703), chấm theo hình dạng (FID-601) | **Giống** (khác nguồn đáp án, (c)) |
| ⑦ Đầu ra | nhãn theo dự án, mask → OBB | COCO mask + lineage (FID-505) | **Gần giống** (OBB, tách khách — (d)) |
| Chỉ có ở CAL | — | L2 evidence + L3 fusion **chưa code** (`NotImplementedError`, V0); nhánh LS synthetic (copy-paste âm tính, CLM-318); cờ RF-DETR-Seg (tắt mặc định, FID-204); tầng gợi ý điểm thấp (FID-212) | CAL là bản nghiên cứu, LineVue là bản sản phẩm gọn |

**Bảng so sánh model theo vai trò:**
| Vai trò | LineVue (slide) | CAL đang dùng (production) | CAL đã thử / đo | Nhận xét |
|---|---|---|---|---|
| Tìm vết khi **chưa có nhãn** | VLM: GPT (dữ liệu công khai) · Qwen tại chỗ | — (không cần) | GPT-6 zero-shot 72,1% · GPT-4o · Qwen2.5-VL-3B 22,4% (CLM-262, 266, 267); Grounding DINO (nhánh A0, chỉ nghiên cứu, AD-18) | **Khác hẳn:** đây là phần mới của LineVue; CAL có số đo để chọn |
| Mask từ box khi **chưa có nhãn** | SAM 3 (box → mask → OBB) | SAM 2 tiny làm dự phòng (FID-204) | SAM 3 ≈ SAM 2 trung bình (0,587 vs 0,597), tốt lớp khối, kém lớp mảnh (CLM-184) | Khác model, cùng vai trò; nên chọn theo hình dạng lớp |
| Model nháp box (Stage 2) | "pre-label model" — chưa nêu tên | **RF-DETR Small**, 1 lớp "defect", ngưỡng 0,3 (FID-205) | YOLO11n (thấp hơn), RF-DETR 7 lớp | LineVue có thể dùng lại thẳng RF-DETR (Apache-2.0) |
| Model nháp mask (Stage 2) | "pre-label model" ra cả mask | **Mask2Former** vẽ mask trong box RF-DETR (FID-211) + SAM 2 dự phòng | RF-DETR-Seg (ý kiến thứ ba), SAM 3 làm mịn (âm tính, CLM-282) | Dùng lại được; licence Mask2Former còn `needs_verify` (gate WARN) |
| Công cụ người duyệt | CVAT | CVAT tự host + SAM 2 chấm điểm (FID-506) | — | **Giống** |
| Chấm điểm | trên gold | FID-601 (mask theo hình dạng), FID-611 (mức bằng chứng) | — | **Giống khái niệm**; dùng lại hàm chấm |

![fig4 — so sánh pipeline](exp_data/CAL-RPT-024/fig4_compare_linevue_cal.png)
*fig4 (`python scripts/build_rpt024_compare.py`): khung đỏ = phần khác (đầu vào: thử trên gold + gán đại trà trước khi có model); khung xanh = phần giống (Stage 2 ≈ vòng L1 → L4 → L6 của CAL).*

**Hàm ý cho dự án mới:** phần cần xây mới **chỉ là đầu vào** (định nghĩa lớp, gold, nháp VLM / SAM, cổng good-enough, Stage 1). Từ ④ trở đi dùng lại lõi CAL (L8, L6, L9, L5 trong fig3). Điều này củng cố cách tách "repo riêng + lõi CAL theo tag" ở §8.

## 5c. Thiết kế bổ sung "phần đầu vào cho khách mới" vào kiến trúc CAL (Andy 2026-10-10 — ĐỀ XUẤT, chưa sửa registry / ARC-001)
**Andy chỉnh §5b:** "thực tế là giống hoàn toàn. Vì auto-label đang ở giai đoạn train và thử model. Tương lai khi khách hàng vào cũng từ số 0 dataset, hoặc có vài dataset."
→ Khác biệt ở §5b ①–③ **không phải hai pipeline khác nhau**: đó là **phần đầu vào CAL chưa xây** vì Hydro đến với nhãn chuyên gia đầy đủ. LineVue = CAL + phần đầu vào này.

![fig5 — CAL + phần đầu vào cho khách mới](exp_data/CAL-RPT-024/fig5_cal_with_client_frontend.png)
*fig5 (`python scripts/build_rpt024_cal_frontend.py`): A = đầu vào theo lớp; B = các lớp CAL (xám đang có, xanh bổ sung); C = trạng thái mỗi lớp.*

**Ý chính của thiết kế:**
1. **Trạng thái nằm ở từng LỚP, không ở cả dự án:** COLD → STAGE 1 → STAGE 2. Đúng câu slide *"Classes join the loop at different times"*. Một dự án có thể có lớp A ở STAGE 2 trong khi lớp B mới vào ở COLD. Hydro hôm nay = 7 lớp ở STAGE 2.
2. **Ba đường vào** theo số nhãn sẵn có của lớp, đếm theo lỗi vật lý:
   - **0 nhãn** → COLD: chuyên gia gán gold trước.
   - **Vài nhãn** → STAGE 1: nhãn có sẵn **dành cho gold trước**, phần dư làm nhãn train đầu.
   - **Đủ nhãn chuyên gia** → STAGE 2: như Hydro, chia train / gold theo lỗi vật lý.

   Ngưỡng "đủ" = N lấy từ đường cong cold start đo trên Hydro (FID-218), không đặt tay.
3. **Không đổi thứ tự L0…L6.** Mỗi thành phần mới gắn vào một lớp đã có:
| Lớp | Đang có (V0) | Bổ sung | FID dự kiến |
|---|---|---|---|
| L0 | manifest, M2, `label_role`, chia theo lỗi vật lý (101 / 102 / 112) | ProjectConfig + trạng thái lớp; gold builder theo lớp; dữ liệu theo dự án, không gộp | 114, 612, 906 |
| L1 | chế độ MODEL: RF-DETR → Mask2Former, SAM 2 dự phòng (205 / 211 / 204) | **chế độ ZERO-SHOT** cho lớp chưa có model: VLM (Qwen tại chỗ · GPT nếu public) → mask chọn theo hình dạng lớp | 220 |
| L4 | CVAT đẩy / kéo / xuất, SAM 2 chấm điểm (501…506) | chế độ gán từ đầu (CVAT trống) khi cổng không đạt; nhãn lưu `reviewed` | sửa 502 (đặc tả) |
| L5 | chấm theo hình dạng (601), mức bằng chứng (611) | **cổng good-enough** PASS / FAIL / INCONCLUSIVE theo lớp (§6b (1)); đếm "đủ N?" | 613 |
| L6 | train lại (701 / 702), giữ nếu tốt hơn (703) | **kích hoạt tự động** khi đủ N nhãn mới; train v1 khi lớp chuyển STAGE 2 | sửa 703 (đặc tả) |
| xuất | COCO mask (505) | OBB suy ra từ mask | 508 |
4. L2 / L3 (chưa code) và nhánh LS synthetic giữ nguyên là nhánh nghiên cứu.

**Hệ quả cho kế hoạch tách dự án (§8) — cần Andy chốt lại:**
- Nếu pipeline giống hoàn toàn, **phần đầu vào là code của CAL** (L0 / L1 / L4 / L5 / L6), không phải code của một repo khác. Viết hai nơi sẽ thành hai bản trôi khỏi nhau.
- Đề xuất hợp nhất hai ý của Andy ("tách riêng" + "giống hoàn toàn"):
  - **CAL = nền tảng (code + luật + Hydro làm bộ đề kiểm tra).** Phần đầu vào được thêm vào CAL theo FID, **sau cổng D**, không chen vào việc đang dở.
  - **Mỗi khách = một dự án riêng (workspace / repo riêng):** cấu hình ProjectConfig, dữ liệu, gold, checkpoint, tài liệu khách. Không có code lõi. Dùng CAL theo tag.
  - **LineVue = dự án khách số 1.**
- Thay đổi so với §8 / §9: repo tách ra **không chứa code sản phẩm**, chỉ chứa cấu hình + dữ liệu + hồ sơ khách. H4 thành "cách dùng CAL", không phải "hợp đồng giữa hai codebase".
- Thứ tự lớp không đổi nên không phạm luật "thứ tự lớp chỉ đổi qua CAL-DEC". Nhưng **thêm 6 FID và chế độ mới cho L1 / L5 / L6 là thay đổi kiến trúc**: cần một CAL-DEC (đề xuất CAL-DEC-008) + sửa ARC-001 + registry + sinh lại ARC-002 (`gen_arch_docs.py`) khi Andy duyệt.

## 6. Đề bài dự án mới (bản đề xuất để Andy sửa)
**Tên tạm:** "Nền tảng auto-label theo dự án" (tên / mã: Andy chốt).
**Mục tiêu:** đưa một lớp lỗi mới của một khách hàng công nghiệp bất kỳ từ 0 nhãn tới (1) bộ nhãn mask đã duyệt và (2) một model pre-label tốt hơn mức chốt trên gold của chính khách đó. Dữ liệu khách xử lý tại chỗ, không gộp giữa các dự án.
**Phạm vi Phase 1 (theo slide 3):**
1. Thử GPT trên LineVue ~50 ảnh (chỉ khi dữ liệu được phép gửi cloud), xem bằng mắt chất lượng.
2. Đo VLM mở tại chỗ (Qwen2.5-VL-7B trước) so với GPT trên cùng ảnh, cùng hàm chấm.
3. Dựng bản một người dùng của vòng gán nhãn: cold start → Stage 1 → Stage 2 (fig1).

**Đầu vào:** ảnh khách + định nghĩa lớp (type / anchors / prompts) + gold do chuyên gia của khách gán; code lõi CAL theo tag; gói "đã biết" (§8).
**Đầu ra:** ProjectConfig có phiên bản; gold v1; nhãn mask đã duyệt (COCO + lineage, OBB suy ra); model pre-label vN + bảng chấm trên gold; nhật ký RunRecord.
**Ràng buộc:** dữ liệu khách không ra cloud nếu ProjectConfig = on-prem; licence trọng số sạch trước khi giao (FID-903); chạy trên một máy (RTX 2060 6 GB hiện có — Phase 1); không sửa repo CAL.
**KPI:**
- (K1) Số nhãn người duyệt cần để model đạt mức good-enough trên gold, theo từng lớp.
- (K2) Thời gian người duyệt / ảnh, Stage 1 so với Stage 2.
- (K3) Chất lượng mask theo hình dạng trên gold (FID-601).
- (K4) Không có đường dữ liệu khách ra ngoài (kiểm bằng gate).

**Tiêu chí nghiệm thu Phase 1 (đề xuất):**
- Chạy trọn vòng trên **Hydro** (SP0) với kết quả tái lập được (sha256, RunRecord).
- Chạy trọn vòng trên **một dự án khách thật** (LineVue nếu James xác nhận) tới model v1.
- Báo cáo K1–K4.

**Ngoài phạm vi Phase 1:** nhiều người dùng; cloud cho dữ liệu khách; gộp dữ liệu khách; SP2 (chờ TP-027).
**Câu hỏi mở (TP-026 / 027 + RPT-023 §9):**
- LineVue là gì, ngành nào, có được gửi cloud không?
- Đầu ra bắt buộc là mask hay OBB?
- Ai gán gold, cỡ bao nhiêu?
- Thước đo "good enough" là gì?
- Model có được dùng để detect thật không?
- Hạn Phase 1 là khi nào?
- **Quyền sở hữu** phần Andy làm so với kỳ thực tập (ADVISORY RPT-023 §12.7)?

## 6b. Làm rõ 4 điểm của đề bài (v0.2 — sau nhận xét tư vấn `261007_NEWPIPELINE.md` dòng 493–679)
**(1) Cổng "Good enough?" (bước 5).** Slide chỉ ghi *Score the drafts on the gold set*. Đề xuất cấu trúc cổng; **số ngưỡng không đặt ở đây**, khách / Andy chốt trước khi chấm.
- **Đơn vị đếm:**
  - Recall và bỏ sót tính theo **lỗi vật lý** (GOV-004 §1).
  - Báo nhầm tính trên mỗi ảnh.
  - Chất lượng mask theo hình dạng (FID-601: IoU mask, phủ chiều dài vết).
  - Không dùng IoU box làm tiêu chí chính (nguyên tắc mask, CAL-DEC-007).
- **Mỗi lớp khai 3 ngưỡng trong ProjectConfig, chốt trước khi xem kết quả:** recall theo lỗi tối thiểu, báo nhầm / ảnh tối đa, chất lượng mask tối thiểu.
- **Kết quả có 3 mức:**
  - **PASS:** đạt cả 3 ngưỡng → Stage 1 chạy chế độ nháp.
  - **FAIL:** trượt một ngưỡng → gán từ đầu.
  - **INCONCLUSIVE:** gold quá ít để kết luận, theo mức của FID-611:
    - `INSUFFICIENT`: dưới 3 lỗi chấm được.
    - `REPORTABLE_LOW_N`: có số nhưng độ bất định còn rộng.
    - `ADEQUATE`: khoảng tin cậy hẹp hơn mức chênh cần phân biệt.

    INCONCLUSIVE → mặc định gán từ đầu, và báo người duyệt cờ "lớp chưa đủ bằng chứng" (CT-138).
- Mỗi lần đọc gold đều ghi nhật ký. Chấm lặp nhiều lần trên cùng gold dễ thành "chọn theo gold" (FID-611, PA-131).

**(2) Định nghĩa lớp (bước 1: *Type, anchors, prompts*).** Đây là cách Claude hiểu chữ trên slide (V3), cần James xác nhận.
| Phần | Nội dung | Luật |
|---|---|---|
| **Type** | Tên lớp + định nghĩa bằng lời (như Table S1 của Hydro: lỗi trông thế nào, phân biệt với lớp gần) + **nhóm hình dạng** (khối / mảnh-dài) + phiên bản | Nhóm hình dạng quyết định công cụ mask ở bước 4 (L4: SAM tốt với lớp khối, kém với lớp mảnh, CLM-184). Đổi nghĩa lớp → thêm phiên bản, không sửa lớp cũ (AD-16) |
| **Anchors** | Vài ảnh mẫu có mask đúng của lớp (ví dụ dương), có thể kèm ví dụ âm dễ nhầm | **Anchors không được lấy từ gold**: lấy từ gold là rò rỉ, gold mất giá trị chấm. Chọn theo lỗi vật lý khác nhau, không chọn nhiều khung của cùng một lỗi (FID-103 support set) |
| **Prompts** | Mô tả chữ cho VLM (tên + đặc điểm nhìn thấy), có phiên bản | VLM rất nhạy prompt: Qwen-3B với prompt v1 ra 0 box / 579 khung, với prompt v2 đạt F1 22,4% (CLM-267). Prompt phải chốt trước khi chấm gold, mọi lần đổi prompt ghi phiên bản. Không được dò prompt trên gold |

ProjectConfig lưu cả ba theo lớp, có phiên bản và sha256 của ảnh anchors (FID-114 dự kiến, RPT-023 §12.2).

**(3) OBB.** Slide 1 bước 4 ghi *Box prompt → mask → OBB*.
- **OBB là định dạng xuất, suy ra từ mask** (hình chữ nhật xoay nhỏ nhất bao mask). Ghi kèm quy ước góc như `cal_src_*` (FID-101 M2).
- **Không dùng OBB để chấm gold**: chấm bằng mask.
- **Không dùng OBB làm nhãn train chính.** Stage 2 train bằng mask (Mask2Former) và box thẳng suy ra (RF-DETR).
- Khách cần OBB thì xuất kèm.
- **Bắt buộc hay tuỳ chọn: chưa biết.** Hỏi James (RPT-023 §9 câu 2). Mặc định tuỳ chọn.

**(4) SAM trong Stage 2.** Slide 2 Stage 2 không vẽ SAM 3 (*Pre-label model: boxes and masks*). Đề xuất như sau, và **không** đi tới mức "Stage 2 hoàn toàn không dùng SAM" như nhận xét tư vấn:
- **Đường tự động của Stage 2:** mask = đầu ra của model, không qua SAM.
- **Vẫn giữ SAM ở 3 chỗ, vì CAL đã chứng minh có ích:**
  - (a) Công cụ cho người duyệt trong CVAT: chấm vài điểm để ra mask (FID-506).
  - (b) Mask dự phòng khi model có box nhưng không có mask khớp (FID-204).
  - (c) Lớp mới gia nhập muộn đi lại cold start, có dùng SAM (slide 1: *Classes join the loop at different times*).
- **Không dùng SAM 3 để làm mịn mask của model.** Đo trên Hydro thấy SAM 3 làm mask kém hơn (CLM-282).

**Nhận xét tư vấn không nhận:**
- "Phần mở đầu còn lẫn pooling / synthetic": §0 không nhắc pooling hay synthetic; hai ý này chỉ ở bảng §2 và đã đúng.
- "Gold 10–50 ảnh tùy lớp": số không có nguồn. Cỡ gold đếm theo **lỗi vật lý**, không theo ảnh, và đủ hay chưa do mức bằng chứng ở (1) quyết. Con số cụ thể do khách / chuyên gia cung cấp (câu hỏi James §6).

## 7. Lưu đồ
![fig1 — pipeline dự án mới](exp_data/CAL-RPT-024/fig1_pipeline_new_project.png)
*fig1: khung theo slide; điều chỉnh in nghiêng đỏ là số đo CAL hoặc ý định Andy:*
- *Bước 4 chọn mask theo hình dạng lớp.*
- *N ở bước ⑤ lấy từ FID-218.*
- *Stage 2 không cần SAM.*
- *Nhánh B có nét đứt vì chưa chốt.*

![fig2 — tách dự án](exp_data/CAL-RPT-024/fig2_project_split.png)
*fig2: CAL giữ phạm vi (cổng D + bàn giao B); dự án mới dùng lõi CAL theo tag (chỉ đọc) và gói "đã biết"; yêu cầu sửa lõi đi ngược về PENDING của CAL, làm sau cổng D.*

### 7b. Sơ đồ LineVue tiếng Anh (đề bài ban đầu, theo phong cách slide James) + bảng truy vết L1–L12
![fig3 — LineVue pipeline (EN)](exp_data/CAL-RPT-024/fig3_linevue_pipeline_en.png)
*fig3 (`python scripts/build_linevue_flowchart_en.py`):*
- *Ba slide gộp một hình: cold start, Stage 1 / 2, Phase 1 action items của slide 3.*
- *Mỗi đường nét đứt có số n nối một bước LineVue với tài sản Ln của CAL.*
- *Hộp nét đứt "Proposed: deploy…" = ý định B, chưa có trên slide.*

| Link | CAL asset | Used by (LineVue step) | Source in CAL |
|---|---|---|---|
| L1 | Data contract: manifest, lineage, `label_role` | 1 Define class | FID-101 v0.4.1 (D.1 / D.2 — code written, tests pending CT-139), FID-112 |
| L2 | Gold set & split by physical defect, never trained | 2 Build gold set | FID-102 §12 (holdout v0.3), PA-132 |
| L3 | VLM evidence: GPT-6 zero-shot F1 72.1%, Qwen2.5-VL-3B local 22.4% | 3 VLM finds items · Stage 1 VLM · Action 1 (GPT test) | CLM-262, CLM-267 (`scripts/exp054_local_vlm.py`) |
| L4 | Mask tools by defect shape: SAM 3 good on compact / weak on thin; SAM 2 fallback; Mask2Former | 4 SAM 3 makes masks · Stage 1 SAM 3 | CLM-184, CLM-282, FID-204, FID-211 |
| L5 | Shape-based scoring on gold, evidence levels | 5 Good enough? | FID-601, FID-611 |
| L6 | CVAT review loop (push / pull / reconcile / export) | People verify (Stage 1 and 2) | FID-501…505 |
| L7 | How many labels to train | Enough labels to train? | FID-218 (APPROVED, not run) |
| L8 | Pre-label models + training; ~44 boxes / class ≈ GPT-6 F1 | Train model v1 · Model drafts | FID-205, 211, 701, 702; CLM-262 |
| L9 | Keep-if-better rule on gold | YES · Retrain | FID-703 |
| L10 | Export: COCO mask + lineage, rotated-box geometry → OBB | Verified labels per project | FID-505, FID-101 (M2, `cal_src_*`) |
| L11 | Hydro known-answer benchmark | Action 3 (Pipeline Build) | FID-218 + holdout v0.3 (SP0, §5) |
| L12 | Local VLM benchmark plan | Action 2 (Open Source Models) | CAL-PLN-008 |

**Lưu ý khi gửi ra ngoài:** fig3 có mã nội bộ (FID / CLM / CAL-PLN). Bản gửi James phải bỏ các mã này (GOV-001 §4 pre-send check; không lộ công cụ / mã nội bộ).

## 8. Chiến lược tách và tận dụng
| Tầng | Cách làm | Lý do |
|---|---|---|
| Quản trị | **Repo mới** (vị trí: Andy chốt); đề bài, kế hoạch, PENDING, CLM, gate, mã tài liệu **riêng**; quy trình phiên (start / note / end) dùng lại bản CAL dạng tham chiếu, không chép | Dự án Hydro đang dở cổng D (D.0 → D.7) và bàn giao B; tách repo để LineVue không chen vào lịch, sổ, commit của CAL |
| Dữ liệu | Theo dự án khách, ngoài git, không gộp; Hydro **không di chuyển** (92 / 288 script CAL gắn đường dẫn, RPT-023 §12.3) — dự án mới đọc Hydro qua cấu hình, chỉ làm bộ đề kiểm tra | Đúng "client data is never pooled"; không làm vỡ tái lập CAL |
| Code lõi | Dự án mới **cài CAL theo tag** (vd `cal-core-v1` sau cổng D); không chép code; cần sửa lõi → ghi PENDING CAL, làm theo FID sau cổng D | Tránh hai bản trôi khỏi nhau (bài học LifeOS); lõi đã gần độc lập dữ liệu (2 tệp `src/` nhắc Hydro) |
| Kết quả / bằng chứng | **Gói "đã biết"**: mỗi kết luận một dòng + mã CLM gốc (chỉ trích, không chép số liệu ra nơi khác) | Không làm lại thí nghiệm đã có; giữ một nguồn sự thật |
| GPU | CAL ưu tiên; dự án mới Phase 1 chủ yếu Colab (GPT / Qwen) + CPU | Một RTX 2060; tránh CA-096 |

**Gói "đã biết" (bản đầu — mỗi dòng sẽ trỏ CLM):**
- VLM nhỏ tại chỗ kém, nhạy prompt (CLM-267).
- GPT-6 zero-shot 72,1% (CLM-262).
- ~44 box / lớp ≈ GPT-6 (CLM-262).
- SAM 3 tốt lớp khối, kém lớp mảnh (CLM-184); SAM 3 làm mịn mask kém (CLM-282).
- Synthetic copy-paste không giúp khi ít nhãn (CLM-318).
- Nhãn chính = mask đường bao (CAL-DEC-007); box xoay phải theo M2 (CAL-RES-036).
- Chia theo lỗi vật lý; gold chỉ nhãn chuyên gia (PA-132); số theo lượt phải loại test cố định (CA-119).

## 9. Bộ hồ sơ giai đoạn đầu (chuẩn bị để tách ra)
| # | Hồ sơ | Nội dung | Lấy từ | Trạng thái |
|---|---|---|---|---|
| H1 | **Đề bài dự án (charter)** | mục tiêu, phạm vi, đầu vào / ra, ràng buộc, KPI, nghiệm thu Phase 1, ngoài phạm vi | §6 bản này | nháp ở đây |
| H2 | **Yêu cầu nghiệp vụ + kỹ thuật (BRD / TRD)** | BR1–BR7, TR1–TR10, đối chiếu FID | RPT-023 §2, §5, §12.2 | có (cần sửa §11 sang "tách repo") |
| H3 | **Kiến trúc + lưu đồ** | fig1, fig2; ranh giới SP1 / SP2 / SP0; giao diện với lõi CAL | §5, §7 | hình có; mô tả giao diện chưa viết |
| H4 | **Hợp đồng với lõi CAL** | tag dùng, hàm / kiểu được dùng (Manifest, Annotation + `label_role`, `axis_box` M2, chấm 601, CVAT 501–505, train 701–703), cách đổi phiên bản | code CAL sau D.1 / D.2 | chưa (sau khi D.1 / D.2 test xong + tag) |
| H5 | **Gói "đã biết"** | kết luận + CLM gốc | §8 | danh sách đầu ở đây |
| H6 | **Chính sách dữ liệu + licence** | public / on-prem, cổng cloud, không gộp, licence trọng số (SAM 3 Meta, RF-DETR Apache, Mask2Former `needs_verify`), CC BY-NC-SA của Hydro | RPT-023 TR2 / TR10, gate licence | chưa |
| H7 | **Chuẩn đánh giá** | gold theo lớp, good-enough (PASS / FAIL / INCONCLUSIVE), nhật ký lượt đọc gold, luật thay model | GOV-004, FID-601 / 611 / 703 | tham chiếu được, cần bản cho dự án mới |
| H8 | **Kế hoạch Phase 1** | 3 việc slide 3 + SP0 Hydro; thứ tự; đặc tả từng bước (CAL-PLN-008 cho VLM Colab) | §6, RPT-023 §12.4 | chưa |
| H9 | **Sổ rủi ro + câu hỏi mở** | rủi ro RPT-023 §12.5; TP-026 / 027 + §9; ADVISORY quyền sở hữu | RPT-023 | có rải rác, cần gom |
| H10 | **Quản trị repo mới** | CLAUDE.md gọn (trỏ về luật CAL dùng lại), mã tài liệu riêng, gate tối thiểu (secrets, data-ignore, tách dự án), start / end / note | CAL CLAUDE.md, GOV-001 / 002 | chưa (tạo khi Andy chốt tên + vị trí) |

**Thứ tự đề xuất:**
1. Andy duyệt bản này.
2. Viết H1 → H5 → H9 (chỉ tài liệu, làm được khi GPU bận).
3. H6, H7, H8 sau khi James trả lời câu hỏi mở.
4. H4 sau khi cổng D.1 / D.2 test xong và gắn tag.
5. H10 khi tạo repo.

Không code dự án mới trước khi H1 + H8 được duyệt.

## 10. Quyết định cần Andy (khuyến nghị in đậm)
1. Ý định (A) khớp slide, (B) chưa có → hỏi James TP-027 trước khi đặt SP2 vào Phase 1? **Có.**
2. Đọc slide là **quy trình cho khách mới, không thay Hydro** (bác kết luận "reset" của bản tư vấn AI)? **Có.**
3. Tách repo riêng, lõi CAL dùng theo tag, Hydro không di chuyển, Hydro = bộ đề kiểm tra SP0? **Có.**
4. Tên / mã + vị trí repo mới (vd `D:\<tên>`) — Andy chốt; tạo ngoài `D:\Auto_Label` cần Andy cho phép (CLAUDE.md L3).
5. Viết bộ hồ sơ theo thứ tự §9 (H1 → H5 → H9 trước)? **Có.**
