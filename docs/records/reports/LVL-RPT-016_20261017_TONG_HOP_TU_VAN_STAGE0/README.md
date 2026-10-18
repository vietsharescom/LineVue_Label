# LVL-RPT-016 — Tổng hợp tư vấn Stage 0 LineVue (Pilot · Grok · GPT): làm gì tiếp, bỏ gì, vì sao
ID: LVL-RPT-016 | Version: v0.1 | Status: DRAFT | Date: 2026-10-17
Truy vết: SRS-P1-002 · SRS-CS-005 / 007 · Andy tin #714 / #724 ("lắng nghe tư vấn trước khi lên phương án", "dùng số liệu mới nhất bên ngoài") · #728 / #729 ([nguồn](../../source/20261017_andy_review_pipeline_ke_hoach.md)) · [LVL-CONS-025](../../consultations/LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md) v1.0 (câu hỏi §1, đối chiếu §2, tổng hợp §3; nguyên văn `LVL-CONS-025/pilot.md`, `grok.md`, `gpt.md`) · [LVL-RPT-015](../LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) v0.14 · [LVL-EXP-029](../../../../experiments/LVL-EXP-029_20261017_QWEN_SINH_CORPUS_MO_TA_LOI/README.md) v1.1 · FID-011 v3.1 · QĐ Andy #634 (Stage 0 chỉ Qwen + SAM 3)
Người đọc: Andy (nội bộ). Số nội bộ = V0 (đọc `results/` các EXP); số nghiên cứu ngoài = **V1** (Claude đã đọc trang gốc 2026-10-17); ý kiến tư vấn không có nguồn = V3.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Hỏi gì | 13 câu (đo lường · tìm lỗi · vẽ mask · đặt tên · gold · mốc trần · 3 việc tiếp) về Stage 0 zero-shot LineVue, bắt buộc dẫn nghiên cứu mới nhất |
| Ai trả lời | **Pilot** (ý kiến, không nguồn) · **Grok** (đúng khuôn, 2 nguồn có link) · **GPT** (đúng khuôn, 7 nguồn, phân biệt benchmark trong phòng / cáp) |
| Đồng thuận 3 / 3 | (1) **Đo trước**: kiểm AUROC 0,71 có phải ảo + tập vị trí người khoanh trước mọi tối ưu · (2) **Tách 3 bài toán** Detect → Localize → Name, **đặt tên làm sau** · (3) **Hoãn** p(yes), corpus chữ, LLM ghép, mask có tên |
| Phát hiện quan trọng nhất | **CableInspect-AD** (NeurIPS 2024) = chính dataset Hydro của dự án; bài gốc: **Enhanced-PatchCore F1 hơn mọi VLM trừ CogVLM-17B** (V1) → trên đúng miền cáp, "so với ảnh tốt" (AD) ngang VLM lớn nhất, hơn VLM nhỏ |
| Bất đồng chính | Việc thứ 2: tăng token cho Qwen (Pilot) · đổi sang DINOv2 / EfficientAD (Grok) · **so 3 "mắt" cùng protocol** (GPT) |
| Đề xuất | 3 việc: **audit 0,71 + tập vị trí** → **so 3 "mắt"** (Qwen-kNN / PatchCore / EfficientAD) → **SAM 3 có kiểm soát** (Hydro trước) — **chờ Andy duyệt** (đụng QĐ #634, FID-011 §6) |

## 1. Bối cảnh — vì sao hỏi tư vấn
Sau 8 thí nghiệm Stage 0 trên LineVue (RPT-015), tốt nhất là **AUROC 0,71** (tách cáp + so với ảnh tốt, số dev); vị trí mới nhìn bằng mắt 5 ảnh; **chưa đặt được tên lỗi nào**. Andy và Claude đã liệt kê ~20 hướng (bảng M / F / S / N / G / T ở CONS-025 §1.6). Andy (#714 / #724): **không thử tiếp cho tới khi nghe tư vấn**, và tư vấn phải dùng nghiên cứu bên ngoài.

## 2. So sánh 3 nguồn theo câu hỏi
| Nhóm | Câu | Pilot | Grok | GPT | Kết luận |
|---|---|---|---|---|---|
| A Đo | Q1 đo trước? | M1 → M2 (30–50 ảnh) | đúng, **25–40 ảnh**, Pointing Game + PRO | đúng, 30–50 ảnh **≥ 20 nhóm**, **pointing hit theo nhóm** (chính), FP vị trí trên ảnh good | **3 / 3 đồng ý** |
| | Q2 AUROC giả? | — | lượt, vị trí cáp, viền xám, ánh sáng | + **bảng nhãn × lượt**, **baseline chỉ nền**, AUROC theo lượt, selection bias | làm M1 mở rộng |
| B Tìm | Q3 tăng token | **ưu tiên** (crop sát + phóng) | đáng thử, **giữ lề 10–15 px** | không thử riêng; **đa tỉ lệ có lề** trước, ×2 sau | giữ lề; ablation |
| | Q4 bộ nhớ | dồn F4 (khung kề) | F4 rủi ro | F4 chỉ phép thử phụ | **2 / 3**: không làm memory chính |
| | Q5 p(yes) / 2 ảnh | — | bỏ p(yes), giữ 2 ảnh | cả hai chỉ phép thử nhỏ; đảo thứ tự | **hạ p(yes)** |
| | Q6 "mắt" nào | — | DINOv2 / EfficientAD | **PatchCore + EfficientAD trước**, DINOv2 sau; Qwen giữ vai đặt tên | 2 / 2 nguồn có ý: Qwen không phải "mắt" tốt nhất |
| C Vẽ | Q7 SAM 3 | — | point → box + mask nhỏ nhất + point âm | **kết hợp** (đỉnh heatmap → SAM 3), xếp mask theo điểm vị trí; cờ `mask_unreliable` | S1 baseline + kết hợp |
| D Tên | Q8–Q10 | **hạ** đặt tên, bỏ corpus | N4 gom cụm + N1; corpus không phải trụ cột; hoãn N5 | N4 + N1; **hoãn** corpus tới khi có taxonomy; hoãn N5 | **3 / 3 hạ / hoãn** |
| E Gold | Q11 tập người gán | M2 30–50 ảnh | **nên**, 40–60 ảnh, gán lại 15–20 % | **nên**, "tập chẩn đoán", ≥ 20 nhóm, có mẫu ngẫu nhiên, gán lại 10–20 % | **3 / 3** cần; Andy quyết |
| | Q12 VLM lớn làm trần | — | nên | có điều kiện (ngân sách, prompt khoá, held-out) | Andy quyết (tiền) |
| F | Q13 3 việc | M1 → M2 → F1 | M1 + M2 → F5 → S1 + N1 | audit + M2 → **so 3 "mắt"** → SAM 3 + thời gian sửa | xem §5 |
| | (thiếu) | **KPI thời gian** (phút / ảnh) | — | thời gian sửa CVAT | thêm KPI |

## 3. Bằng chứng nghiên cứu bên ngoài (Claude đã kiểm trang gốc — V1)
| Nguồn | Năm / nơi | Số đã kiểm | Miền | Ý nghĩa cho LineVue |
|---|---|---|---|---|
| **CableInspect-AD** (Mila + Hydro-Québec) | NeurIPS 2024 | 4.798 ảnh, 6.023 bất thường (ảnh / pixel / box); "models struggle to detect all anomalies"; **Enhanced-PatchCore F1 > mọi VLM trừ CogVLM-17B** | **cáp điện, robot** (= hydro_sim) | gần nhất; AD chuyên dụng mạnh trên cáp |
| PatchCore (Roth et al.) | CVPR 2022 | image AUROC "up to 99.6%" MVTec AD | trong phòng | chuẩn "chỉ có ảnh tốt" |
| AnomalyDINO (Damm et al.) | WACV 2025 (Oral) | 1-shot MVTec-AD AUROC 93,1 → **96,6 %** | trong phòng | DINOv2 + kNN, không train |
| WinCLIP (Jeong et al.) | CVPR 2023 | zero-shot 91,8 % / 85,1 % (MVTec), 78,1 % / 79,6 % (VisA) | trong phòng | CLIP có chữ; kém hơn khi khó |
| Qwen3-VL Technical Report | arXiv:2511.21631, 2025 | (kiến trúc) | — | nguồn cho cơ chế token |
| EfficientAD (Batzner et al.) | WACV 2024 | ~2 ms (trong bài) — **chưa kiểm** | trong phòng | nhẹ, hợp 6 GB |
| SAM 3 (Carion et al.) | 2025 | (vẽ theo prompt chữ / box / click) — chưa kiểm số | — | SAM 3 vẽ theo gợi ý, **không tự tìm lỗi** |
**Giới hạn (GPT nêu, Claude đồng ý):** chưa có benchmark độc lập đúng điều kiện LineVue (cáp bện ngoài trời, vết ~20 px, nhãn `good` / `anomaly` nhiễu) → **không có cơ sở bên ngoài để hứa trước** AUROC / vị trí / mask trên LineVue.

## 4. Chỗ chúng tôi có thể đang sai (gộp từ 3 nguồn)
1. **0,71 chưa đáng tin:** có thể do lượt / nền / vị trí cáp / viền xám, và selection bias (~10 cấu hình trên cùng dev) — bootstrap không sửa được.
2. **"Mắt" Qwen** được huấn luyện căn ảnh–chữ → yếu hơn encoder tự giám sát / AD chuyên dụng cho vết bề mặt (Grok; khớp CableInspect-AD).
3. **Kỳ vọng quá cao vào "chỉ Qwen + SAM 3"** làm cả tìm, định vị, vẽ, đặt tên (Grok, GPT).
4. **"Prompt không giúp"** là nói quá — đúng là prompt không lấy lại chi tiết đã mất, nhưng decoder vẫn diễn giải đặc trưng còn giữ (GPT) → RPT-015 §5a cần sửa câu chữ.
5. **Đặt tên đặt quá sớm** — cần vùng tin cậy trước (3 / 3).
6. **`good` ≠ "bình thường đã xác nhận"** — báo "FP theo nhãn good của khách" (GPT).
7. Kiểm rò theo nhóm khung **không chứng minh độc lập** theo lỗi vật lý / lượt (GPT).

## 5. Đề xuất (Claude tổng hợp — **chưa duyệt, chưa chạy**)
| # | Việc | Bài toán | Vì sao | Cần |
|---|---|---|---|---|
| 1 | **Audit 0,71 + tập vị trí:** M1 "chỉ mask" + bảng nhãn × lượt + baseline chỉ nền + AUROC theo lượt; Andy khoanh **30–60 ảnh, ≥ 20 nhóm** (có mẫu ngẫu nhiên, `uncertain` / `not_visible`, **đo phút**); chỉ số chính **pointing hit theo nhóm** | Detect + Localize (thước đo) | 3 / 3 nguồn | Andy: khoanh; quyết (b) |
| 2 | **So 3 "mắt"** trên ảnh đã tách cáp, cùng bộ nhớ 586 ảnh tốt / cùng `train_dev` / cùng chỉ số: Qwen-kNN (B2b) · **PatchCore** · **EfficientAD** (anomalib 2.7.0 đã cài); nhánh Qwen thêm ablation đa tỉ lệ có lề | Detect + Localize | GPT; giải bất đồng Pilot / Grok; CableInspect-AD | Andy quyết (a) — ngoài QĐ #634 |
| 3 | **SAM 3 có kiểm soát:** Hydro trước (gold mask) — point → box G0–G3 + kết hợp đỉnh heatmap → SAM 3, xếp mask theo điểm vị trí; mask IoU + clDice + **thời gian sửa**; cờ `mask_unreliable` | Localize → mask | Grok + GPT | sửa EXP-025 |
| — | **Hoãn:** p(yes) (F2), corpus chữ / LLM ghép (N2 / N3 — EXP-029 chỉ ghi nhận 4B viết đa dạng hơn 2B), mask có tên (N5), memory khung kề (F4 làm memory chính), mask trước (S2 — chỉ ablation phụ) | | 2–3 / 3 nguồn | — |
| — | **Đặt tên** = gom cụm vùng (N4) + Qwen mô tả ô phóng to (N1), **sau** khi việc 1–3 đạt | Name | 3 / 3 | — |

**Andy cần quyết:**
- **(a)** Cho PatchCore / EfficientAD chạy như **đối chứng nghiên cứu** (pipeline sản phẩm vẫn Qwen + SAM 3, QĐ #634 không đổi) — hay đổi QĐ #634?
- **(b)** Tập khoanh tay: gọi là **"tập chẩn đoán vị trí"** (không phải gold, FID-011 §6 giữ nguyên) — hay đổi FID-011 §6 cho phép gold người gán không chuyên?
- **(c)** Duyệt 3 việc theo thứ tự §5 → Claude viết FID / README, Andy duyệt, rồi mới chạy.
- **(d)** Mốc trần VLM lớn (tốn tiền) — làm sau việc 1, hay không làm?

## 6. Giới hạn của bản tổng hợp này
- 3 nguồn đều là AI; Pilot không dẫn nguồn → ý kiến; Grok / GPT có nguồn nhưng phần lớn bằng chứng ngoài đo **trong phòng**.
- Đã kiểm V1 **5 / 7** nguồn (EfficientAD, SAM 3 chưa kiểm số); chưa đọc toàn văn bài CableInspect-AD (bảng AD vs VLM) — nên đọc trước khi viết FID việc 2.
- Licence chưa rà: SAM License (thương mại / bàn giao khách), weights DINOv2, backbone PatchCore.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-17 | Bản đầu — Andy tin #728 / #729: tổng hợp CONS-025 v1.0 (3 nguồn), bảng so theo câu, 7 nguồn ngoài (5 đã kiểm V1), 7 chỗ có thể sai, đề xuất 3 việc + 4 quyết định cần Andy |
