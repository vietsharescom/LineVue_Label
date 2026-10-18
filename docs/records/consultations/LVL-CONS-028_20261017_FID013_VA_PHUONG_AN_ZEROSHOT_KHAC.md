# LVL-CONS-028 — Phản biện FID-013 + phương án zero-shot khác ngoài Qwen3-VL + SAM 3 — Pilot · Grok · GPT
ID: LVL-CONS-028 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17
Liên quan: [LVL-FID-013](../../features/LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.3 · [LVL-FID-012](../../features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.0 · QĐ 38 · QĐ 17 · [LVL-CONS-027](LVL-CONS-027_20261017_FID012V03_REVIEW.md) §2d (Enhanced-PatchCore, V1) · Andy tin #748
Nguồn được hỏi: Pilot · Grok · GPT — nguyên văn `LVL-CONS-028/pilot.md`, `grok.md`, `gpt.md` (chép từ `docs/records/Andy_Note/`, sha256 giống). Mỗi bài có 2 phần: (1) phản biện FID-013 (bản v0.2 / v0.3), (2) câu Andy hỏi *"Qwen3-VL và SAM 3 chỉ là 1 phương án. cho tôi biết phương án khác tối ưu khác cũng zeroshot như tình huống này"*.

## 1. Câu hỏi
(1) FID-013 đã rõ vai trò chưa, thiếu gì? (2) Phương án zero-shot khác tối ưu hơn Qwen3-VL + SAM 3 cho khách chỉ có ảnh + nhãn `anomaly` / `good`?

## 2. Bảng đối chiếu
### 2a. Phản biện FID-013
| # | Ý | Pilot | Grok | GPT | Claude đánh giá | Đề xuất |
|---|---|---|---|---|---|---|
| 1 | FID-013 = **benchmark nghiên cứu / xác định trần**, không phải ứng viên thay pipeline; "FID-013 không có quyền đổi FID-012" | ✔ (viết lại §1) | ✔ (nguyên tắc cứng) | ✔ | **3 / 3 đúng**, khớp QĐ 38 (a) | ghi lại §1 rõ hơn |
| 2 | **Thiếu đối chứng zero-shot thật** — PatchCore / EfficientAD / DINOv2-kNN đều dùng 586 ảnh good → *normal-reference*, không phải zero-shot | ✔ "thiếu sót lớn nhất" (thêm WinCLIP / AnomalyCLIP) | (để ở §7 ngoài phạm vi) | ✔ phân biệt thuật ngữ; ưu tiên AnomalyCLIP / WinCLIP | **Đúng** — FID-013 v0.3 chưa có nhánh không dùng ảnh good | thêm nhóm **E1-ZS: WinCLIP + AnomalyCLIP**; ghi thuật ngữ zero-shot vs normal-reference |
| 3 | **Câu hỏi nghiên cứu** E1: Qwen vs DINOv2 khác bao nhiêu; nếu AD thắng là do encoder hay thuật toán; nếu tất cả thấp → dữ liệu chưa hỗ trợ zero-shot | ✔ RQ-E1-1..3 (ngưỡng "< 0,60") | — | ✔ (câu hỏi theo E) | Đúng; **ngưỡng 0,60 là số tự đặt** (V3) | thêm RQ, bỏ ngưỡng cứng |
| 4 | Nhóm E1 theo trường phái: A Qwen-kNN · B DINOv2-kNN · C PatchCore / Enhanced · D EfficientAD | ✔ | ✔ (bảng) | ✔ | Đúng, gọn hơn | dùng 4 nhóm + nhóm ZS |
| 5 | **Detector-only** (cùng mask cáp cache) tách khỏi **end-to-end** (tự tìm cáp) | — | — | ✔ | **Đúng, điểm mới** — lỗi tách cáp không được đổ cho detector | thêm |
| 6 | **Vòng sàng lọc gọn**: tối đa 2 đối chứng đầu (1 zero-shot + PatchCore), mở nhánh 3 khi cần | — | AnomalyDINO trước + EfficientAD | ✔ | Đúng hướng; xem §2b chọn nhánh | §3 |
| 7 | Grounding DINO chỉ để **định vị cáp**, không xếp hạng detector lỗi | — | — | ✔ | Đúng (Hydro P 9,4 % / R 8,6 % — V0) | ghi chú; chỉ khi P0s cho thấy tách cáp hỏng |
| 8 | PaDiM thêm như normal-only nhẹ | — | — | ✔ (tuỳ) | Có trong anomalib (V2); không cần vòng đầu | ghi "tuỳ chọn" |
| 9 | Phụ lục kiến trúc thay thế A1–A5 (ngoài pipeline chính) | ✔ | ✔ (§7) | ✔ (§8) | Đúng — để ghi hướng mở FID mới | thêm Phụ lục A |
| 10 | E2 / E3 / E4 ưu tiên thấp, E4 cần Andy duyệt model / ngân sách / quyền gửi ảnh | — | ✔ | ✔ ưu tiên 3 / 3 / 2-hoãn | Đúng | giữ |

### 2b. Phương án zero-shot khác (câu Andy hỏi)
| Phương án | Loại (đúng thuật ngữ) | Pilot | Grok | GPT | Bằng chứng / kiểm của Claude |
|---|---|---|---|---|---|
| **AnomalyCLIP → map → SAM 3 → Qwen đặt tên** | **zero-shot trên khách** (model đã train trên dataset phụ trợ) | 🥇 nếu "zero-shot cực đoan" | hạng 3 (CLIP-family) | ưu tiên 1 nhóm zero-shot | ICLR 2024 (V2, **chưa kiểm số**); **rủi ro licence:** weights train trên MVTec AD / VisA (MVTec CC BY-NC-SA — V2) → cần rà trước dùng thương mại; chưa cài |
| **WinCLIP → map → SAM 3** | zero-shot (WinCLIP+ dùng vài ảnh normal) | 🥈 | hạng 3 | ưu tiên 1 nhóm zero-shot | CVPR 2023: 91,8 % (MVTec) / 78,1 % (VisA) zero-shot (V1); **trên cáp (CableInspect-AD, dataset crop bỏ nền): AUPRO 0,27 vs Enhanced-PatchCore 0,53** (V1) → zero-shot **kém rõ** normal-reference trên đúng miền cáp; **anomalib có WinCLIP** (repo CableInspect-AD dùng anomalib để chạy WinCLIP — V1) → **chạy được ngay trong `.venv-ad`** (V3, chưa thử) |
| **DINOv2 + PatchCore / AnomalyDINO → SAM 3 → Qwen** | normal-reference (cần ảnh good) | 🥉 nhưng "**kiến trúc tin nhất** cho sản phẩm" | **hạng 1** (AnomalyDINO, 1-shot 96,6 % MVTec — V1) | PatchCore ưu tiên 2 (normal-reference) | CableInspect-AD: Enhanced-PatchCore F1 > mọi VLM trừ CogVLM-17B (V1) — **bằng chứng cùng miền mạnh nhất** |
| **EfficientAD → SAM 3** | normal-only có train | ưu tiên cao (nhanh) | hạng 2 (nhẹ) | nhánh sau, khi cần tốc độ | anomalib có (V0 cài); số WACV 2024 chưa kiểm |
| **Grounding DINO → SAM** | open-vocabulary, **không phải anomaly detector** | — | — | chỉ để tách cáp | Hydro P 9,4 % / R 8,6 % (V0) |
| **VLM lớn trực tiếp** (GPT / Gemini / Claude) | zero-shot | mốc trần | — | E4, có điều kiện | GPT-6 Astra Hydro F1 72,1 (V2) |
| **Qwen ở cuối** (chỉ đặt tên vùng đã định vị) | — | ✔ | ✔ | ✔ | **3 / 3**: không bắt Qwen tìm lỗi đầu tiên |

**Lỗi / nói quá phát hiện:**
- Grok: "WinCLIP-family … đặt tên: **Có (nhờ CLIP)**" — WinCLIP chỉ chấm normal / abnormal, không đặt tên lỗi → **sai**.
- Grok: "DINOv2 Apache 2.0" vs GPT: "một số weights DINOv2 có điều khoản riêng" — **mâu thuẫn, chưa kiểm** (V3) → rà licence trước.
- Grok: "AnomalyDINO ~60 ms / ảnh" — **chưa kiểm**.
- Pilot: "AnomalyCLIP là ứng viên mạnh nhất hiện nay" cho khách mới — **không cân nhắc bằng chứng cùng miền** (WinCLIP trên cáp AUPRO 0,27); "991 good" — thực tế bộ nhớ dùng 586 good `train_fit` (991 là tổng); ngưỡng "< 0,60" tự đặt.
- Không AI nào nêu: **AnomalyCLIP / WinCLIP chịu cùng vấn đề token lớn** (CLIP ViT patch 14–16 px trên ảnh 224–518) → vết 20 px trên khung 1920 vẫn mất nếu không cắt ô cáp (V3); và **licence MVTec của weights AnomalyCLIP**.

**Nhận định chung (Claude):** 3 nguồn **đồng thuận về cấu trúc** (Qwen chỉ đặt tên ở cuối; detector chuyên anomaly + SAM 3 vẽ). **Bất đồng về nhánh nên thử trước**: zero-shot thật (AnomalyCLIP / WinCLIP — Pilot, GPT) hay normal-reference (DINOv2 / PatchCore — Grok, Pilot "cho sản phẩm"). Bằng chứng **V1 cùng miền cáp** (CableInspect-AD) nghiêng về **normal-reference** (PatchCore-family 0,53 vs WinCLIP 0,27 AUPRO). Vì khách LineVue **có** ~1.000 ảnh good, "zero-shot thật" không bắt buộc — nhưng nên có **một** nhánh zero-shot rẻ (WinCLIP trong anomalib) để trả lời câu "không cần ảnh good thì được tới đâu".

### 2c. Phân tích kỹ riêng bài Grok (Andy #749 / #750 "phân tích kỹ")
Bài Grok gồm 3 phần: (A) **tự viết lại FID-013 thành "v0.3"**, (B) §7 bảng phương án, (C) trả lời câu hỏi phương án zero-shot khác.
| # | Khẳng định của Grok | Kiểm (mức) | Đánh giá |
|---|---|---|---|
| A1 | Bản viết lại ghi "LVL-FID-012 [blocked] v0.5" | V0: FID-012 hiện **v1.0 APPROVED** (#744) | **Lỗi thời** — Grok đọc bản cũ |
| A2 | "Qwen-kNN — Baseline từ EXP-028, không chạy lại" | V0: EXP-028 (P1) **chưa chạy**; mốc Qwen-kNN hiện có = EXP-022 (B2b) / EXP-030 (biến thể A) | **Sai thực tế** |
| A3 | Bản viết lại FID-013 "v0.3" | So với FID-013 v0.3 của dự án: **mất** phần đọc code Enhanced-PatchCore (V1: ảnh 224 px → phải chạy trên ô cáp, `.venv-ehpc`), mất licence dataset CC BY-NC-SA, mất 3 kết cục chi tiết | **Không dùng thay** — trùng số phiên bản, kém đầy đủ hơn bản hiện có |
| A4 | Nguyên tắc cứng "E1–E4 không tự đổi pipeline chính" | khớp QĐ 38 (a) | **Đúng** (đã có) |
| B1 | AnomalyDINO "1-shot MVTec-AD 96,6 % AUROC" | V1 (arXiv:2405.14529) | **Đúng** |
| B2 | AnomalyDINO "~60 ms / ảnh" | chưa kiểm | **Chưa xác nhận** — không dùng |
| B3 | "DINOv2 Apache 2.0" | chưa kiểm; GPT nói ngược (một số weights điều khoản riêng) | **Mâu thuẫn giữa 2 nguồn** → rà licence trước E1 |
| B4 | EfficientAD licence "thường Apache / MIT" | mơ hồ, không nguồn | **Không dùng** — rà theo đúng artefact anomalib |
| B5 | "Nhiều bài 2025–2026 theo hướng này (SAM-AD, SAM-LLaVA…)"; "AdaptCLIP" | **không dẫn link / tác giả / năm** | **Chưa kiểm, có thể không chính xác** — không đưa vào FID khi chưa có nguồn |
| C1 | Bảng so: Qwen pipeline "Localization: **phụ thuộc SAM**" | V0: vị trí của pipeline chính đến từ **bản đồ kNN** (gom vùng §3.6 FID-012); SAM 3 chỉ vẽ mask | **Sai** — hiểu sai pipeline |
| C2 | WinCLIP-family "Open-vocabulary (đặt tên): **Có (nhờ CLIP)**" | WinCLIP chấm normal / abnormal, không sinh tên lỗi | **Sai** |
| C3 | AnomalyDINO "khả năng bắt vết nhỏ / mảnh: **tốt hơn**" Qwen | không nguồn; DINOv2 patch 14 px cũng thu nhỏ ảnh → vẫn cần ô cáp (V3) | **Hợp lý nhưng chưa chứng minh** trên cáp |
| C4 | Khuyến nghị: AnomalyDINO làm **encoder chính**, "**giữ Qwen3-VL + SAM 3 như nhánh đối chứng (đúng FID-012 hiện tại)**" | QĐ 38: FID-012 (Qwen + SAM 3) là **pipeline sản phẩm**, AD là **đối chứng** | **Đảo ngược vai trò** so với QĐ 38 — chỉ được xét qua FID mới sau khi có số E1 |
| C5 | Xếp hạng: 1 AnomalyDINO · 2 EfficientAD · 3 CLIP-family | so bằng chứng cùng miền (CableInspect-AD: PatchCore-family 0,53 vs WinCLIP 0,27 AUPRO — V1) | **Thứ tự hợp lý về hướng** (normal-reference trước zero-shot), dù Grok không dẫn bằng chứng cùng miền |
| C6 | "Qwen chỉ dùng để đặt tên vùng đã localize" | 3 / 3 nguồn | **Đúng** |
**Kết luận về Grok:** hướng chính **đúng** (detector chuyên anomaly → SAM 3 → Qwen đặt tên; normal-reference trước zero-shot), nhưng **độ chính xác thấp nhất trong 3 nguồn ở vòng này**: 2 lỗi thực tế về dự án (A1, A2), 2 lỗi kỹ thuật (C1, C2), 1 đảo vai trò so QĐ (C4), 4 khẳng định không nguồn (B2–B5). Bản FID viết lại **không nên thay** bản của dự án.

### 2d. Phân tích kỹ riêng bài GPT (Andy #753) — đối chiếu với kết quả EXP-030 (vừa xong, V0)
GPT tự ghi: *"tôi chưa kiểm tra trực tiếp mã nguồn LVL, cấu hình thực tế hay các artefact EXP"* → các điểm dưới là đề xuất phương pháp, Claude kiểm với tệp thật.
| # | Ý GPT | Kiểm (mức) | Đánh giá | Đã có trong FID-013 v0.4? |
|---|---|---|---|---|
| G1 | Câu hỏi nghiên cứu theo từng E; E1 ưu tiên 1, E4 2-hoặc-hoãn, E2 / E3 ưu tiên 3 | — | Đúng | ✅ §1 / §2 |
| G2 | "**Không coi một lần chấm điểm đơn lẻ là bằng chứng holdout vẫn mù**"; ghi trạng thái "đã xem / đã dùng quyết định" | **V0 EXP-030: 11 / 122 nhóm `hold` đã có ảnh xuất hiện trong báo cáo cũ** — đúng là có tiếp xúc | **Đúng, đã được dữ liệu xác nhận** | ✅ (FID-012 §3.5) — cần ghi số 111 / 11 |
| G3 | Phân biệt **zero-shot** (WinCLIP / AnomalyCLIP — AnomalyCLIP "train trước trên dataset phụ trợ") vs **normal-reference** (PatchCore / PaDiM) vs normal-only có train (EfficientAD) | V1: README AnomalyCLIP *"training once on MVTec AD"* | **Đúng, chính xác nhất 3 nguồn** | ✅ §2 |
| G4 | **Detector-only** (cùng ROI cáp cache) tách **end-to-end** | — | Đúng | ✅ §2 / §3 |
| G5 | Enhanced-PatchCore thêm **cổng thứ 4: tương thích phần cứng** (đo VRAM / RAM / thời gian thật; vượt → dừng) | — | Đúng | ⚠️ v0.4 chỉ ghi trong điều kiện 1 → **tách thành cổng 4** |
| G6 | Khi trích benchmark CableInspect-AD: **VLM / WinCLIP là zero-shot, Enhanced-PatchCore là 100-shot** — phải giữ phân biệt | V1: config `num_train: 100`, `num_k_shot: 10` | **Đúng — Claude đã bỏ sót**: so "0,53 vs 0,27 AUPRO" là **100 ảnh normal vs 0 ảnh** | ❌ → **sửa §0 / Phụ lục A** |
| G7 | Chỉ số: thêm **AUPR**; "không xác định" thay vì gán; diện tích mask để bắt mask phình | — | Đúng | ⚠️ thêm AUPR |
| G8 | E2: nhãn cặp có **nguồn + mức chắc chắn**; 80 % là **ngưỡng sàng lọc nội bộ**, không phải chuẩn chất lượng; không sửa prompt rồi vẫn gọi là pilot khoá | — | Đúng | ✅ phần lớn — thêm câu "ngưỡng nội bộ" |
| G9 | E3: không tính IoU giữa **box / polygon / mask** khi chưa định nghĩa chuyển đổi; báo theo nhóm lỗi / cáp | V0: E3 đã giới hạn lỗi có mask chuyên gia | Đúng | ✅ |
| G10 | E4: Andy duyệt 5 mục (model, ngân sách, prompt, quyền gửi ảnh, tập ảnh); không tự thay API khác | — | Đúng | ✅ §4.6 |
| G11 | **Sàng lọc tối giản: ≤ 2 đối chứng đầu** (1 zero-shot + PatchCore), mở nhánh 3 khi cần | so v0.4 vòng 1 = 4 nhánh | **Hợp lý về chi phí** nhưng mất RQ1 (DINOv2 tách encoder) | ⚠️ đề xuất vòng 1 = **3 nhánh**: DINOv2-kNN · PatchCore · AnomalyCLIP; WinCLIP xuống vòng 2 (cùng loại zero-shot, đã có bằng chứng cáp 0,27) |
| G12 | Grounding DINO **chỉ để tách cáp**, đánh giá riêng chất lượng ROI | V0 Hydro P 9,4 % | Đúng | ✅ |
| G13 | So SAM 3 **bằng cùng prompt point / box trên các detector khác nhau** → biết lỗi do detector hay do SAM | — | Đúng, khớp FID-012 P2a / P2b | ⚠️ ghi rõ cho E1 khi sang P2 |
| G14 | Thứ tự: **AnomalyCLIP / WinCLIP trước**, rồi PatchCore, GDINO (cáp), EfficientAD / PaDiM | bằng chứng cùng miền (V1) nghiêng PatchCore-family; nhưng G6: so sánh đó là 100-shot vs zero-shot | **Không sai** — thứ tự phụ thuộc mục tiêu (khách không có ảnh good → zero-shot trước) | vòng 1 chạy song song nên thứ tự không quan trọng |
| G15 | "**Đừng chọn bằng AUROC**; 0,71 đo trên dev đã thử nhiều cấu hình → lạc quan" | **V0 EXP-030: baseline "chỉ biết lượt" AUROC 0,843 > A_legacy 0,708 > A 0,604** | **Đúng, và EXP-030 cho thấy còn nghiêm trọng hơn GPT nói**: AUROC gộp chủ yếu đo lượt | ❌ → **đổi chỉ số chính** (§3 FID-013 + FID-012 P1): **AUROC trong lượt** + pointing hit (Andy quyết) |
| G16 | Nhỏ: chèn chữ Hebrew "בלבד" ("chỉ") giữa câu; "EfficientAD ~2 ms" chưa kiểm | — | lỗi soạn / chưa kiểm | — |
**Nhận định về GPT:** **chặt chẽ và chính xác nhất 3 nguồn**: không sai kỹ thuật nào phát hiện được; 2 điểm mới quan trọng Claude đã bỏ sót (**G6** 100-shot vs zero-shot khi trích CableInspect-AD; **G5** cổng phần cứng); cảnh báo AUROC (G15) được **EXP-030 xác nhận mạnh**. Hạn chế: không có dữ liệu dự án nên không dùng bằng chứng cùng miền khi xếp thứ tự; đề xuất "≤ 2 nhánh" và "ma trận E1–E5" hơi mâu thuẫn nhau.

## 3. Kết luận + việc (đề xuất — **chờ Andy**)
**FID-013 → v0.4 (đề xuất):**
1. §1 viết lại: FID-013 = **benchmark nghiên cứu + xác định trần**, không quyền đổi FID-012; thêm **câu hỏi nghiên cứu** RQ-E1-1 (Qwen vs DINOv2, cùng thuật toán kNN → khác do encoder) · RQ-E1-2 (PatchCore vs DINOv2-kNN → khác do thuật toán) · RQ-E1-3 (zero-shot vs normal-reference → giá trị của ảnh good khách) — không ngưỡng cứng.
2. Thuật ngữ: **zero-shot** (không dùng ảnh LineVue nào) vs **normal-reference** (dùng good `train_fit`, không nhãn lỗi).
3. E1 theo nhóm: A Qwen-kNN · B DINOv2-kNN (AnomalyDINO) · C PatchCore / Enhanced-PatchCore · D EfficientAD (+ PaDiM tuỳ chọn) · **ZS WinCLIP (anomalib) / AnomalyCLIP (có điều kiện licence weights)**.
4. **Detector-only** (cùng mask cáp cache, cùng ô cáp) trước; **end-to-end** sau.
5. **Vòng 1 sàng lọc (rẻ, sẵn có):** DINOv2-kNN (cùng code FID-012) + PatchCore (anomalib) + WinCLIP (anomalib) — đều chạy trên **ô cáp**; vòng 2: EfficientAD, Enhanced-PatchCore, AnomalyCLIP khi vòng 1 không trả lời được.
6. Grounding DINO: chỉ nếu P0s cho thấy tách cáp hỏng có hệ thống — đánh giá riêng như bộ định vị cáp.
7. **Phụ lục A** kiến trúc thay thế (A1 Qwen-kNN + SAM 3 · A2 DINOv2 / PatchCore + SAM 3 · A3 EfficientAD + SAM 3 · A4 AnomalyCLIP / WinCLIP + SAM 3 · A5 VLM lớn), mỗi dòng: loại, bằng chứng (mức V), rủi ro, ưu tiên — **chỉ ghi nhận, mở FID mới khi có số E1**.

## 4. Không nhận — vì sao
- Grok "WinCLIP đặt tên được" — sai.
- Ngưỡng "< 0,60 AUROC → dữ liệu không hỗ trợ" (Pilot) — số tự đặt; thay bằng so sánh tương đối + KTC.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-17 | Andy #753: §2d phân tích kỹ bài GPT (16 ý) đối chiếu EXP-030 — G6 100-shot vs zero-shot (Claude bỏ sót), G5 cổng phần cứng, G15 xác nhận bởi EXP-030 (chỉ lượt 0,84) |
| v0.2 | 2026-10-17 | Andy #749 / #750 "phân tích kỹ" bài Grok → §2c (14 khẳng định: 2 lỗi thực tế dự án, 2 lỗi kỹ thuật, 1 đảo vai trò so QĐ 38, 4 không nguồn) |
| v0.1 | 2026-10-17 | Andy #748: đối chiếu 3 bài (phản biện FID-013 + phương án zero-shot khác); bằng chứng V1 cùng miền (CableInspect-AD WinCLIP 0,27 vs Enhanced-PatchCore 0,53 AUPRO); đề xuất FID-013 v0.4 — chưa sửa |
