# LVL-FID-012 — Stage 0 pipeline chính LineVue (Qwen + SAM 3): đo trước → tìm / định vị → SAM 3 → đặt tên; bộ prompt khoá; định nghĩa chỉ số (bản để code)
ID: LVL-FID-012 | Version: v1.3 | Status: APPROVED | Date: 2026-10-18
Truy vết: SRS-CS-005 (VLM tìm vật, box hoặc điểm) · SRS-CS-006 (Qwen tại chỗ) · SRS-CS-007 (SAM 3 mask từ box, OBB từ mask) · SRS-CS-008 (chấm "good enough") · SRS-P1-002 · SRS §5b D-06 / D-09 · **QĐ 38** (Andy #730) · QĐ Andy #634 · QĐ 17 · QĐ 25 · QĐ 35 · [LVL-CONS-025](../records/consultations/LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md) v1.0 · [LVL-CONS-026](../records/consultations/LVL-CONS-026_20261017_FID012_REVIEW_PILOT.md) v0.3 (phản biện v0.1: Pilot · Grok · GPT) · [LVL-CONS-027](../records/consultations/LVL-CONS-027_20261017_FID012V03_REVIEW.md) v0.2 (cross-check v0.3: Grok · GPT) · [LVL-RPT-016](../records/reports/LVL-RPT-016_20261017_TONG_HOP_TU_VAN_STAGE0/README.md) · [LVL-RPT-015](../records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) v0.14 · [LVL-FID-011](LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) v3.1 · [LVL-DS-002](../records/datasets/LVL-DS-002_20261017_LINEVUE.md) v0.4 · thử nghiệm thêm: [LVL-FID-013](LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) · nguồn [20261017_andy_review_pipeline_ke_hoach.md](../records/source/20261017_andy_review_pipeline_ke_hoach.md) · **v1.2:** QĐ 44 (Andy #788 / #790 / #802) · [LVL-FID-014](LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) · [LVL-EXP-032](../../experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/README.md) · [LVL-RPT-017](../records/reports/LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/README.md) · [LVL-CONS-030](../records/consultations/LVL-CONS-030_20261018_KIEM_NHAN_GOLD_CA_BIEN_REQUEST.md) §2d · **v1.3:** CONS-030 §2e (GPT rà v1.2) · Andy #807
Owner: Andy Phan | Author: Claude | Làm ở: module mới `src/lvl/stage0.py` (tách cáp, cắt ô, chiếu toạ độ, bộ nhớ kNN, gom vùng, chỉ số vị trí, trường đầu ra), `src/lvl/vlm_run.py` (đầu ra encoder), `src/lvl/sam3_run.py` (prompt `combo`), `src/lvl/geometry.py`, `scripts/linevue_cable_mask.py` (tuỳ chọn lề), EXP-030 / EXP-032 / EXP-025

> **Nguyên tắc tách tầng (CONS-026, Claude #735):** FID này khoá **nguyên tắc, định nghĩa đầu ra, định nghĩa chỉ số, quy tắc chọn, cổng**. **Tham số cụ thể** (cỡ box, khoảng cách điểm âm, seed, λ…) khoá trong **README + `config.yaml` của từng EXP trước khi chạy** (AIMS §13.1). Riêng **P0 đặc tả đầy đủ tại đây**.

## 0. Quan hệ với FID-011 (thay phần nào)
| FID-011 v3.1 | Trạng thái |
|---|---|
| §2 dữ liệu + phép chia v4 · §3 chấm cấp ảnh theo nhãn khách, vị trí trên Hydro · §6 không gold người gán | **giữ nguyên** |
| §4 bước A (Qwen hỏi bằng chữ), C (AD tạm dừng), D (chọn công cụ → hold → đề thi), E (vị trí Hydro, crop cáp, khám phá lớp) | **thay bằng FID-012** (pipeline chính) + **FID-013** (đối chứng / thử thêm) cho LineVue Stage 0 |
| §5 chỉ số cấp ảnh | giữ, **bổ sung** chỉ số vị trí §3.4 |

## 1. Mục tiêu
Chốt **pipeline chính Stage 0** cho khách mới chỉ có ảnh + nhãn `anomaly` / `good`, theo 3 bài toán tách rời **Detect → Localize → Name** (+ vẽ mask giữa Localize và Name). Đầu ra mỗi ảnh: điểm nghi lỗi + point + OBB + mask (kèm cảnh báo) + tên **gợi ý, chưa chắc** cho người duyệt.
**KPI cuối (khoá hướng, đo sau ở Stage 1):** *phút người duyệt / ảnh khi có nháp Stage 0* so với *khi không có nháp*. Mọi cổng dưới đây phục vụ KPI này.

## 2. Phạm vi
### 2.1 Ràng buộc mô hình (cần Andy xác nhận cách hiểu)
**"Chỉ Qwen + SAM 3" (#634) = chỉ hai model học sâu Qwen3-VL và SAM 3 chạy suy luận**; kNN, xử lý hình học, gom cụm là **thuật toán phụ không học giám sát** (đã dùng như vậy ở EXP-021–024, Andy duyệt chạy — V0). Model khác (DINOv2, PatchCore, EfficientAD, VLM lớn) chỉ ở **FID-013**, vai đối chứng — **và** (v1.3, QĐ 42) ở **bước kiểm nhãn FID-014** (Hướng 1: chỉ xếp hàng ảnh cho người xem, **ngoài** pipeline sản phẩm).

### 2.2 Làm
| Pha | Bài toán | Việc |
|---|---|---|
| **P0** | Đo | P0a audit AUROC 0,71 · P0s audit tách cáp · P0b tập chẩn đoán vị trí (`train_dev`; **v1.2: khoanh trong phiên xem FID-014, chọn độc lập hàng model**) · P0c tập đối chứng vị trí (`hold`, **tuỳ Andy**) |
| **P1** | Detect + Localize | Qwen-kNN, ablation hình học / tỉ lệ (A, B1, B1-sát, C1, C2) |
| **P2** | Vẽ mask | P2a chất lượng SAM 3 với hạt chuyên gia (Hydro) · P2b đầu-cuối với hạt P1 (Hydro nếu có khung bình thường, rồi LineVue) |
| **P3** | Name | gom cụm + Qwen mô tả → **gợi ý** cho người duyệt (sau cổng) |
| **V** | Validation | cấu hình khoá → `hold` một lần |

### 2.3 Không làm
p(yes) làm điểm (F2) · corpus chữ hàng trăm câu, LLM ghép (N2 / N3) · mask có tên từ vựng mở (N5) · khung kề cùng lượt làm bộ nhớ chính (F4) · train detector có giám sát · đổi nhãn khách · mở đề thi `inspection_14`. **Sang FID-013:** đối chứng encoder, so 2 ảnh (F3), mask trước (S2), mốc trần VLM lớn. **PatchCore / Enhanced-PatchCore không thuộc pipeline chính FID-012**; đánh giá đối chứng quản lý ở FID-013 E1; chỉ xem xét tích hợp sau khi có kết quả dev, audit `hold` và quyết định phê duyệt riêng.

## 3. Cách làm
### 3.1 Dữ liệu + lịch sử độc lập
- Bộ sạch `data/clean/LineVue_v1/` + phép chia v4 (LVL-DS-002): `train_fit` 697 lỗi (84 nhóm) / 586 tốt · `train_dev` 157 (20) / 139 (107) · `hold` 265 (22) / 159 (101) · đề thi 120 (8) / 106 (75). "Nhóm" = **nhóm khung ước lượng** (`independence_status = estimated`), chưa xác minh là lỗi vật lý độc lập.
- **Bộ nhớ "bình thường"** = 586 ảnh `good` `train_fit` **theo nhãn khách**; điểm bất thường = *độ khác so với ảnh khách gắn good*, **không** phải xác suất lỗi / mức nghiêm trọng.
- **Ngưỡng vùng** lấy từ **10 % ảnh good `train_fit` để riêng** (không vào bộ nhớ, seed cố định; **lưu danh sách ảnh + sha256**) — **không** lấy từ ảnh good `train_dev` như EXP-024 (V0: EXP-024 lấy phân vị 99 trên good `train_dev` rồi đo FP trên chính ảnh đó → thiên lệch).
- **Lượt × nhãn `train_dev` (V0, `split/v4/manifest.json`):** mọi lượt có ảnh dev đều có ảnh ở `train_fit`; **55 / 157 ảnh lỗi** dev ở lượt **chỉ có lỗi** (insp_20: 17 · insp_47: 31 · old_defect_folder: 7); **59 / 139 ảnh good** dev ở lượt **chỉ có good** (insp_15: 18 · old_video 1–4: 41); chiều ngược: insp_05 `train_fit` 3 lỗi / 70 good nhưng dev 17 lỗi → lượt–nhãn dính mạnh, P0a phải đo trước.
- **Lịch sử `hold` / đề thi (V0):** chưa EXP nào chấm `hold` (config EXP-02x `eval_role: train_dev`); đề thi chạm 1 ảnh khi kiểm mask (CA-021, không chấm); **chưa kiểm** ảnh `hold` (v4) có xuất hiện trong hình báo cáo cũ (phép chia v2) Andy đã xem không → kiểm ở P0a. "**Một lần**" = một lần chạy chấm với cấu hình khoá; nếu phải sửa lỗi code rồi chạy lại → ghi cả hai lần + lý do, báo cả hai số.

### 3.1a Kiểm nhãn và bảo toàn vai trò tập dữ liệu (v1.3 — hàng rào; chi tiết ở FID-014)
- Kiểm nhãn là **bước kiểm soát dữ liệu**, không phải bước tự sửa nhãn hay đổi pipeline. Điểm số, thứ hạng, bản đồ bất thường, bất đồng giữa model **chỉ dùng đề xuất ca cần người xem**; **người duyệt quyết** trạng thái nhãn; model không tự chuyển good ↔ anomaly.
- Phân biệt: **mẫu ngẫu nhiên** (chọn độc lập điểm model → ước lượng chất lượng nhãn) · **mẫu challenge** (ca nghi / bất đồng / khó → tìm lỗi có hệ thống; **không** dùng trực tiếp ước tỉ lệ nhãn sai toàn dataset khi chưa hiệu chỉnh theo thiết kế lấy mẫu) · **Gold** (đánh giá độc lập, đóng băng; **không** train, dựng bộ nhớ kNN, chọn prompt / tiền xử lý / ngưỡng).
- Ba loại nhãn: **nhãn gốc khách** (bất biến) · **nhãn người đã duyệt** · **chưa chắc (Uncertain)**; mỗi thay đổi ghi nhãn gốc + nhãn duyệt + lý do + người + thời điểm + phiên bản dữ liệu + hash.
- Thay đổi nhãn làm đổi bộ nhớ good, ngưỡng vùng hoặc kết quả P1 / P2 → **phiên bản dữ liệu mới + artefact mới + hash**, ghi số ảnh / nhóm bị sửa và kết quả nào phải chạy lại; **không** chạy lại rồi thay số âm thầm.
- **⚑ Cờ (QĐ 51 b, Andy #901 — ghi chú, không đổi nội dung đã duyệt):** 1 trong 58 nhóm chứa ảnh `heldout_good` dùng đặt ngưỡng (EXP-030 `heldout_good.txt`) là **nhóm lẫn nhãn** (24 ảnh: 17 anomaly / 7 good — DS-002 v0.6; phản biện agent EXP-033 A5). Giữ vai trò `calib`, không sửa lịch sử P1; khi kết quả kiểm nhãn FID-014 có → đánh giá lại ngưỡng có dùng ảnh good của nhóm này không (artefact mới, không thay số âm thầm).
- **Hai bộ số tách tên:** (i) theo **nhãn khách gốc**; (ii) theo **nhãn đã duyệt** trên đúng tập đã xem. Quy tắc chọn P1 (1)(2) giữ trên nhãn khách; pha V **chỉ** nhãn khách.
- Xác nhận cấp ảnh ("có lỗi / không lỗi") **không** tạo ground-truth vị trí (polygon / mask); pointing, mask, phủ / phình vẫn cần vùng khoanh tương ứng.
- **Không** kiểm nhãn / chọn ca theo model trên `hold` trước lần validation đã khoá; protocol kiểm `hold` riêng (nếu có) cần Andy duyệt, báo riêng theo nhãn gốc và nhãn adjudicate, không dùng chọn / chỉnh pipeline.

### 3.2 Bộ prompt khoá (đổi chữ = đổi phiên bản FID)
| Mã | Bước | Model | Prompt nguyên văn | Trạng thái |
|---|---|---|---|---|
| **PR-S0** | Tách cáp | Qwen3-VL 2B (box) → SAM 3 (box) | *"Locate the power cable (the thick braided metal wire) in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "cable"}]."* | đang dùng (`scripts/linevue_cable_mask.py`, V0) |
| **PR-N1** | Mô tả một ô (P3) | Qwen3-VL 2B / 4B | *"This is a close-up crop of a cable from an inspection image. If something on the cable looks damaged or abnormal, name it in 1-3 words of your own. If the cable looks normal, answer "normal". Answer with the name only."* | giữ chữ EXP-021 S2 (V0) |
| **PR-N4** | Mô tả một cụm (P3) | Qwen3-VL 4B | *"Here are several close-up crops of a power cable. For each crop, say in a few words what you see (shape, brightness, position on the strands) or "normal". Then say whether the crops show the same kind of mark (yes / no / unsure). If yes, suggest a 1-3 word name."* | **viết lại trung tính** (không tiền giả định "cùng nhóm" — GPT; ngắn hơn — Grok); **Andy duyệt chữ** |
- Bước tìm (P1) **không dùng prompt**. Mỗi lượt lưu: model, revision, mã + chữ prompt, `max_pixels`, `do_sample = false`, câu trả lời thô.

### 3.3 Đầu ra mỗi ảnh (tên trường cố định)
| Trường | Nghĩa |
|---|---|
| `status` | `scored` · `cable_not_found` (PR-S0 không ra box) · `cable_mask_invalid` (mask cáp rỗng / < 3 token trong mask) · `scoring_failed` (lỗi chạy) — ảnh khác `scored` **giữ trong mẫu số**, báo riêng, **không loại ngầm** |
| `image_score` | điểm cấp ảnh (§3.4); `status ≠ scored` → **NaN** (không gán 0 — 0 bị hiểu là "bình thường") |
| `anomaly_map` | bản đồ điểm **mức token** chiếu về toạ độ gốc — vị trí **thô**, không gọi là mask pixel |
| `proposal_point` (≤ 3) | đỉnh từng vùng gom, toạ độ ảnh gốc, xếp theo tổng điểm |
| `region_obb` | OBB của vùng gom (thô) |
| `prompt_box`, `prompt_points` | gợi ý thật đã đưa SAM 3 |
| `mask`, `mask_obb` | mask SAM 3 + OBB suy từ mask (`geometry.mask_obb`) |
| `fallback_obb` + `not_grounded = true` | khi không có mask dùng được: box quanh `proposal_point`, **không phải biên lỗi** |
| `warnings` | danh sách riêng: `too_large` · `disconnected` · `outside_cable` · `s0_failed` — **cảnh báo theo luật, không phải độ tin**; vắng cảnh báo ≠ "mask đáng tin" |
| `name_suggestion` | tên gợi ý + câu trả lời thô (P3), luôn kèm "chưa xác nhận" |

### 3.3a Hợp đồng toạ độ (giữ quy ước `src/lvl/geometry.py` + FID-004 §3.3 — V0 đọc code)
- **Mọi trường đầu ra ở pixel ảnh gốc** (1920 × 1080; `old_defect_folder` theo cỡ thật). Box = **`[x, y, w, h]`** (góc trái-trên, `x + w` là biên phải không gồm); khi cần `[x1, y1, x2, y2]` dùng `geometry.normalize_box` (đã cắt theo ảnh). Point = `[x, y]` (tâm pixel = toạ độ + 0,5 khi tính từ mask).
- Toạ độ Qwen đọc theo thang đã kiểm (`rel1000`, `coord_check_*.json` EXP-004 / 014) rồi đổi sang pixel gốc ngay khi đọc.
- **OBB** = `geometry.mask_obb`: `cx, cy`, `w ≥ h`, `theta` từ trục +x tới cạnh dài, chiều kim đồng hồ (y xuống), [0, 180), 4 đỉnh, `n_parts` liên thông 8; mask rỗng → None.
- **Mask** lưu cùng H × W ảnh gốc (bool / RLE `geometry.encode_rle`); đưa về ảnh gốc bằng nearest, không nội suy khác.
- **Crop / ô / xoay:** mỗi ảnh lưu phép biến đổi tường minh (khung crop `[x, y, w, h]` gốc, `rot90 k = 1` ngược chiều kim đồng hồ bằng `np.rot90`, khung ô trong crop, hệ số phóng) + hàm ngược; test khứ hồi điểm / box / mask phải khớp ≤ 1 px.

### 3.4 Định nghĩa chỉ số (khoá — code + unit test theo đúng mục này)
| Chỉ số | Định nghĩa |
|---|---|
| **AUROC trong lượt (chính — QĐ 39)** | `stage0.auroc_within_runs`: AUROC từng lượt có đủ 2 nhãn trong tập chấm, trung bình trọng số = số nhóm của lượt; lượt một nhãn → "undefined"; KTC 95 % bootstrap lấy lại nhóm trong từng lượt, 1.000 lần, seed cố định; Δ ghép cặp cùng mẫu. Mốc EXP-030: A = 0,612 (0,51–0,74) |
| AUROC gộp (tham khảo) | trên `image_score`, lớp dương `anomaly` (nhãn khách); KTC theo nhóm; **luôn báo kèm mốc "chỉ lượt"** (EXP-030: 0,843) — **không dùng để chọn** (EXP-030: lượt chi phối) |
| `image_score` | **một ô / cả khung:** trung bình **1 % token cao nhất trong mask cáp** (làm tròn lên, tối thiểu 3 token; < 3 token → `cable_mask_invalid`). **Nhiều ô (C1 / C2):** (1) mỗi token của mỗi ô chiếu về lưới pixel gốc theo §3.3a; (2) bản đồ gộp: mỗi pixel gốc lấy **max** các token phủ nó → `anomaly_map`; (3) `image_score` = trung bình 1 % **pixel** cao nhất của `anomaly_map` trong mask cáp, quy đổi số pixel tương đương 1 token gốc của biến thể A (để tỉ lệ diện tích như nhau giữa biến thể). **Cách đã chạy (v1.3, EXP-031 / 032):** bản đồ ô → pixel gốc (bilinear, gộp ô chồng max, `stage0.tiles_to_pixel_map`) → **lưới 23 × 42** trên khung gốc (= lưới token A, `stage0.pixel_to_grid` trung bình pixel được phủ) → `image_score` = top 1 % ô lưới trong mask cáp (min 3) — tương đương diện tích token A |
| **Pointing hit (chính)** | điểm kiểm = `proposal_point` **top-1**; hit = nằm trong **hợp** mọi vùng Andy khoanh trên ảnh (polygon / box, lỗ bỏ qua); ảnh không có vùng vượt ngưỡng → miss; thứ tự tính: **hit từng ảnh → trung bình trong nhóm → trung bình các nhóm** |
| Pointing phụ | top-3 hit (≥ 1 trong 3 point trúng) · hit theo ảnh · **theo loại khoanh** (polygon / box) · kèm **diện tích vùng khoanh / diện tích cáp trong ảnh** (vùng rộng làm hit dễ hơn) |
| `not_visible` / `uncertain` | ảnh `not_visible` **loại khỏi mẫu số** của pointing, báo riêng tỉ lệ (không gộp thành một số) · vùng `uncertain` vẫn tính, báo riêng hit trên ảnh có / không `uncertain` |
| **FP vị trí trên good** | tỉ lệ ảnh good (nhãn khách) có ≥ 1 **vùng** (thuật toán §3.6) — đơn vị **ảnh**, báo kèm theo **nhóm**; ảnh `status ≠ scored` giữ trong mẫu số và báo riêng; `warnings` không loại vùng; tên báo cáo luôn ghi "theo nhãn good của khách" |
| **Ước nhiễu nhãn** | tỉ lệ ảnh `anomaly` (P0b) Andy đánh `not_visible` → trần thực tế cho chỉ số theo nhãn khách (Claude #735) |
| Mask (Hydro) | **chỉ trên lỗi có mask chuyên gia** (105 / 494 lỗi gold — V0, CONS-024); IoU / Dice **theo từng lỗi**, trung bình theo lớp (macro) và theo nhóm; lớp dài / mảnh (long scratch, spaced, bent…) thêm **clDice**; tỉ lệ: không mask / mask toàn cáp / rỗng / nhiều mảnh |
| Phủ + phình (LineVue P2b) | **phủ** = diện tích (mask ∩ vùng khoanh) / vùng khoanh · **phình** = diện tích mask / vùng khoanh và mask / cáp — luôn báo cùng nhau (mask khổng lồ phủ cao nhưng phình cao) |

### 3.5 P0 — Đo trước (đặc tả đủ)
**P0a audit AUROC 0,71** (EXP-030; dùng lại đặc trưng / bộ nhớ EXP-022 khi có thể):
| Kiểm | Cách | Đọc |
|---|---|---|
| Bảng lượt × nhãn | đếm ảnh + nhóm `anomaly` / `good` từng lượt (`train_fit`, `train_dev`) | lượt chỉ một nhãn → giới hạn |
| **Baseline chỉ lượt** | điểm = tỉ lệ `anomaly` của lượt đó trong `train_fit` (mọi lượt dev đều có ở fit — V0) | AUROC đạt được **chỉ nhờ biết lượt**; báo số ảnh / nhóm dev thuộc lượt một nhãn (55 / 157 · 59 / 139) |
| **Baseline chỉ nền** | đảo mask: tô xám 128 **cáp** (mask nới), giữ nền → cùng kNN | nền / cảnh mang nhãn? |
| **Baseline chỉ mask** | giữ **toạ độ, hình, kích thước, hướng** mask cáp, tô xám 160 đều; nền xám 128; không chi tiết ảnh | hình / vị trí cáp mang nhãn? |
| AUROC trong lượt | A trên từng lượt có cả 2 nhãn **trong dev**; lượt một nhãn → ghi **"undefined"**, không bỏ im lặng | loại tín hiệu "khác lượt" |
| Tương quan | Spearman `image_score` A với từng baseline, theo ảnh | cùng tín hiệu? |
| Δ | AUROC A − từng baseline, KTC bootstrap **ghép cặp theo nhóm** | khoảng cách |
| **Nhiễm `hold` theo nhóm** | mỗi nhóm `hold` v4 xếp một loại: `unseen` · `seen_image` (ảnh / crop / bản thu nhỏ có trong `figs/` báo cáo, cache, ảnh ghép — so sha256 + dHash) · `seen_group` (ảnh khác cùng nhóm đã xem) · `used_for_decision` (dùng chọn prompt / tiền xử lý / ngưỡng) · `unknown` | còn nhóm khác `unseen` → `hold` gọi là "**tập đánh giá đã tiếp xúc**" (không gọi blind test) ở pha V |
**Không có cổng cứng** (ngưỡng 0,65 và "Δ ≤ 0,05" đều tự đặt — CONS-026): EXP-030 báo đủ bảng trên; **Andy đọc và quyết** có sửa tiền xử lý trước P1 không.

**P0s audit tách cáp** — hai phần **báo riêng, không gộp tỉ lệ**:
- **P0s-random:** ~40 ảnh **ngẫu nhiên có seed, phân tầng theo lượt** (`train_fit` good + `train_dev`) → ước tỉ lệ tách cáp hỏng.
- **P0s-challenge:** ca khó đã biết (cáp xa `old_video_1`, cáp nghiêng, thanh kẹp, ảnh `old_defect_folder` bị cắt…) **chỉ từ vai trò được phép** (kiểm `role` — CA-021) → báo riêng.
- Ảnh ghép mask + box; tiêu chí (đề xuất — **Andy chốt**, số tự đặt V3): mask phủ bề rộng cáp dọc khung (ước bằng mắt ≥ 0,9) · nền lọt < ~5 % diện tích mask · không nhận nhầm thanh kẹp / ống · `status`. Mask cáp **cache + sha256**, dùng chung mọi biến thể (không tạo lại giữa ablation).

**P0b tập chẩn đoán vị trí** (không phải gold — QĐ 38 b): ngẫu nhiên có seed (không theo điểm model), **mọi 20 nhóm lỗi `train_dev`** × 2–3 ảnh + 10 ảnh good `train_dev`; Andy khoanh trong **CVAT** (org `linevue`; ghi phiên bản CVAT, project / task, định dạng xuất, schema nhãn trong README EXP): **ưu tiên polygon** (box chỉ khi không vẽ được — báo riêng), point tâm nếu rõ, nhãn `uncertain` / `not_visible`, không đặt tên; ghi **phút / ảnh**; **15 %** gán lại sau ≥ 1 ngày (đo nhất quán: point trong vùng cũ, khoảng cách point, overlap). Lưu `projects/linevue/diag_loc/v1/` (nhãn + sha256 trong git, ảnh ngoài git), mục mới LVL-DS-002, **đóng băng trước khi chấm P1**. **v1.2 (QĐ 44):** khoanh **sau** bước kiểm nhãn (FID-014) và **trong cùng phiên xem**, nhưng danh sách P0b vẫn **chọn ngẫu nhiên có seed như trên, độc lập hàng điểm model** (tránh thiên lệch kiểm chứng — CONS-030 GPT T9); ảnh hàng nghi được khoanh thêm chỉ là phụ, không vào P0b. **v1.3:** danh sách P0b **không** chọn theo điểm, thứ hạng hay **bất đồng giữa model**; ca do model gợi ý = **mẫu challenge**, báo riêng.

**P0c tập đối chứng vị trí `hold`** (**tuỳ Andy** — +~20–40 phút khoanh): ~30 ảnh lỗi rải 22 nhóm `hold` + 5 good, khoanh cùng đợt, xen ngẫu nhiên với P0b; lưu `projects/linevue/diag_loc_hold/v1/`; **chỉ mở ở pha V**.

### 3.6 P1 — Detect + Localize
Cố định: encoder Qwen3-VL 2B (đầu ra sau gộp 2 × 2), bộ nhớ = mẫu token ảnh good `train_fit` (trừ 10 % để riêng) trong mask cáp (tỉ lệ, seed, cân bằng lượt — README EXP-032; **lưu sha256 bộ nhớ**; **v1.3:** nhãn sửa sau kiểm chỉ vào bộ nhớ / ngưỡng **sau khi duyệt**, tạo artefact mới + hash — §3.1a), điểm token = 1 − cos tới token gần nhất.
**Thuật toán gom vùng (chép từ EXP-024 §2 — V0; dùng y cho mọi biến thể, kể cả FID-013):**
1. Bản đồ token (của ảnh / ô) → làm mượt Gauss σ = 1 token.
2. Bỏ token ngoài hoặc sát viền mask cáp: xói mòn mask cáp 1 token, chỉ giữ token trong mask đã xói mòn → `proposal_point` **luôn trong mask cáp theo cấu tạo** (crop / ô phải giữ bước này).
3. **Ngưỡng** = phân vị 99 của token đã làm mượt (sau bước 2) trên **10 % good `train_fit` để riêng** — **một ngưỡng toàn dự án cho mỗi biến thể** (không theo lượt), tính một lần, **lưu thành artefact + sha256**, không tính lại khi chấm.
4. Thành phần liên thông (liên thông 8, trên lưới token) của token > ngưỡng; bỏ thành phần < 1 token (diện tích tối thiểu — README EXP có thể nâng, ghi rõ).
5. Xếp vùng theo **tổng điểm** giảm dần, giữ ≤ 3; hoà → vùng có đỉnh cao hơn trước, rồi theo toạ độ (y, x) nhỏ hơn.
6. `proposal_point` = toạ độ gốc của **token đỉnh** của vùng (tâm token chiếu về pixel gốc); `region_obb` = `geometry.mask_obb` của vùng chiếu về pixel gốc.
Với C1 / C2: bước 1–2 trên từng ô, chiếu về `anomaly_map` gốc (§3.4), bước 3–6 trên `anomaly_map` gốc ở độ phân giải lưới token tương đương biến thể A (ghi rõ trong README EXP-028).
| Biến thể | Đầu vào | Tách yếu tố |
|---|---|---|
| **A** (mốc) | ảnh thay nền xám, giữ khung (B2b) | — |
| **B1** | crop dải cáp có lề (mask nới), ngoài mask tô xám, xoay 90° không nội suy, **không phóng** | crop / bố cục |
| **B1-sát** | như B1, mask không nới, lề 0 (Andy #712) | lề |
| **C1** | B1 cắt ô vuông cạnh = bề rộng dải, chồng 25 %, **không phóng** | cắt ô / chồng (GPT) |
| **C2** | C1 **phóng ×2** | phóng to (so **C2 vs C1**, không chỉ vs A) |
**Quy tắc chọn (khoá trước, đa mục tiêu — GPT):** (1) FP vị trí trên good ≤ FP(A) + 0,05 · (2) **AUROC trong lượt** ≥ AUROC trong lượt (A) − 0,03 (QĐ 39) · (3) trong các biến thể qua (1)–(2), lấy **pointing hit theo nhóm** cao nhất. Các biên 0,05 / 0,03 là **biên thực dụng do dự án đặt**, không phải ngưỡng thống kê. **Luật khi không phân được (Claude #735):** nếu KTC chênh pointing (ghép cặp theo nhóm) so A **chứa 0** cho mọi biến thể → **giữ A**, ghi "P1 chưa kết luận", không thử thêm biến thể trên `train_dev`. Ghi **số cấu hình đã thử**; **báo mọi biến thể** (không chỉ biến thể thắng); số của biến thể thắng ghi là "**kết quả chọn lựa trên dev**", không phải ước lượng độc lập; kết quả `hold` (pha V) **không** dùng để chọn lại tiền xử lý / ngưỡng / prompt. **v1.2 — chọn tạm (QĐ 44):** khi chưa có P0b, biến thể qua (1) + (2) có AUROC trong lượt cao nhất (**C2**, EXP-032: 0,721, FP 7,9 %) được dùng **tạm** cho P2b / P3 và cho quét kiểm nhãn FID-014, trạng thái ghi **"tạm — chưa xác nhận vị trí"** (không gọi winner). Quy tắc (3) chấm khi có P0b; nếu (3) chọn biến thể khác C2 → đổi, chạy lại P2b / P3 bị ảnh hưởng, ghi rõ.

### 3.7 P2 — SAM 3 có kiểm soát
- **P2a chất lượng SAM 3 với gợi ý "oracle"** (tách khỏi lỗi tìm): Hydro gold, hạt **chuyên gia có nhiễu nhỏ** (point gold dịch ngẫu nhiên, phân phối / biên độ / số lần / seed ở README EXP-025; điểm bị dịch **ra ngoài** mask gold tách thành phép thử căng riêng, không gộp) và box gold; báo riêng từng loại gợi ý; chấm mask chỉ trên lỗi có mask chuyên gia (§3.4).
- **P2b đầu-cuối:** hạt = `proposal_point` P1 (**v1.2:** C2 tạm — QĐ 44; báo cáo ghi "tạm"). Hydro chỉ làm nếu có đủ khung bình thường cho bộ nhớ kNN (**chưa kiểm**); LineVue: chấm theo vùng Andy khoanh — **phủ + phình** (§3.4), không chỉ "phủ ≥ 50 %".
- Biến thể: **G0** 1 point · **G1** box vuông tâm point · **G2** point + box · **G3** point dương + 2 point âm dọc trục cáp · **K** SAM 3 nhiều mask → chọn mask có *điểm kNN trung bình trong mask* cao, **trừ phạt diện tích** (chống chọn mask to), nằm trong mask cáp. Cỡ box, d, cách lấy trục cáp (PCA mask cáp cục bộ), số mask ứng viên, λ, tie-break → README EXP-025.
- Hydro: chọn trên **DEV20** (V0: 0 khung chung với gold 289), báo gold 289 **một lần**. Ghi rõ prompt EXP-014 không được chỉnh theo nhãn chuyên gia (V0: prompt "defect on the cable" cố định).
- `warnings`: `too_large` (> 50 % diện tích cáp trong khung) · `disconnected` (> 1 mảnh, liên thông 8) · `outside_cable` (> 10 % mask ngoài mask cáp) — ngưỡng bản đầu; **log giá trị thật** mọi mask; trên Hydro đo precision / recall từng cảnh báo so với "mask IoU < 0,3".
- Cần code: `sam3_run` loại prompt `combo` (nhiều point nhãn 1 / 0 + box tuỳ chọn) + test, không đổi hành vi cũ.

### 3.8 P3 — Đặt tên (gợi ý cho người duyệt)
Mở khi Andy cho (**v1.2:** được mở với C2 tạm), sau khi có số P1 / P2 (đề xuất mốc: pointing top-3 theo nhóm ≥ 0,5 — **số tự đặt, Andy chốt hoặc bỏ**). Gom cụm đặc trưng vùng (encoder Qwen) → báo **độ ổn định cụm** (3 seed) + **cụm có đoán được lượt không** (Cramér's V cụm × lượt) → 5 ô / cụm → PR-N4; từng vùng → PR-N1 → **danh sách tên gợi ý + ảnh mẫu + câu trả lời thô** → người quyết tên nghiệp vụ. Không tuyên bố "tự khám phá lớp". Hydro giấu 7 lớp: ARI / NMI / purity + coverage — chỉ tham khảo.

### 3.9 V — Validation
Cấu hình P1 + P2 khoá (**v1.2:** P1 chỉ khoá sau khi quy tắc (3) xác nhận; bộ nhớ good dựng từ **tập đã kiểm** FID-014, không chứa nhóm Gold) → tách cáp `hold` (PR-S0) → chấm **một lần**: **AUROC trong lượt** `hold` (QĐ 39; gộp kèm mốc chỉ lượt) + pointing trên P0c (nếu có); báo riêng 111 nhóm `unseen` (EXP-030). So P0b (dev) vs P0c (hold) → đo mức lạc quan của dev. Đề thi vẫn khoá. **v1.3:** xem ca / kiểm nhãn `hold` (nếu Andy duyệt protocol riêng) **không** dùng chọn model, prompt, tiền xử lý, ngưỡng, biến thể P1 / P2; số V báo theo **nhãn gốc**, nhãn adjudicate báo riêng.

### 3.10 Licence + GPU
| Artefact | Licence (nguồn) | Dùng nội bộ | Bàn giao / thương mại cho khách |
|---|---|---|---|
| Qwen3-VL 2B / 4B (HF `Qwen/Qwen3-VL-*-Instruct`) | Apache-2.0 (model card — ghi trong config EXP-017, V2) | ✅ | **chưa rà** |
| SAM 3 (`D:/Auto_Label/models/sam3`) | SAM License (cổng `model_licences.sam3`, V0) | ✅ (đã chấp nhận) | **chưa rà** — cổng cứng trước khi dùng cho khách |
| transformers / bitsandbytes / torch | (chưa ghi) | ✅ | chưa rà |
Mọi EXP ghi: GPU / driver, precision / quant, độ phân giải vào model, batch, **VRAM đỉnh**, RAM, giây / ảnh, phút / lượt kiểm tra.

## 4. Tiêu chí tóm tắt
| Pha | Chính | Quy tắc |
|---|---|---|
| P0a | bảng §3.5 | không cổng cứng — Andy quyết |
| P0s | tỉ lệ đạt + ca hỏng | ca hỏng có hệ thống → sửa PR-S0 trước P1 (Andy quyết) |
| P0b / P0c | số nhóm, phút / ảnh, nhất quán, ước nhiễu nhãn | đóng băng trước P1 |
| P1 | pointing hit theo nhóm (top-1) + **AUROC trong lượt** (QĐ 39) | §3.6 (đa mục tiêu + luật không phân được) |
| P2a / P2b | mask IoU / Dice / clDice (lỗi có mask chuyên gia) · phủ + phình vùng khoanh | chọn DEV20, báo gold một lần |
| P3 | — | Andy mở |
| V | **AUROC trong lượt** `hold` (+ gộp kèm mốc chỉ lượt) + pointing P0c; báo riêng 111 nhóm `hold` `unseen` (EXP-030) | một lần, không chỉnh sau khi xem |
Mọi số: "theo nhãn khách", theo nhóm + theo ảnh, KTC 95 % bootstrap theo nhóm, E10; ghi "số `train_dev` / tập chẩn đoán còn lạc quan, chỉ `hold` là kiểm độc lập trong lượt cũ".

## 5. Test
Đơn vị (không GPU): `status` + NaN (mask rỗng, < 3 token, không box) · hợp đồng toạ độ §3.3a (khứ hồi crop / xoay / ô / phóng ≤ 1 px cho point, box, mask) · gom vùng §3.6 (ngưỡng artefact, liên thông 8, tie-break, point trong mask xói mòn) · chiếu toạ độ ô ↔ ảnh gốc (khứ hồi, có chồng) · crop có lề / sát + xoay 90° (khứ hồi điểm) · `image_score` (top 1 % trong mask, làm tròn, gộp ô max) · pointing hit (polygon, đa vùng, lỗ, `not_visible`, `uncertain`, nhóm nhiều khung, point ngoài mask cáp) · FP good · ba baseline P0a (tạo ảnh đúng) · `warnings` (liên thông 8, mẫu số diện tích) · trường đầu ra §3.3 · `sam3_run` `combo` (adapter giả) · bảng prompt khoá (mã ↔ chữ, phát hiện đổi chữ). check_docs + pytest xanh trước mỗi lần GPU. **v1.3 — kiểm quản trị dữ liệu:** (1) nhãn gốc không bị ghi đè; (2) kiểm nhãn không tự sửa nhãn; (3) danh sách mẫu ngẫu nhiên / P0b không phụ thuộc điểm model; (4) Gold không giao tập dựng bộ nhớ / hiệu chỉnh ngưỡng (`gold.check_no_gold_in_train`); (5) mọi thay đổi nhãn tạo phiên bản + hash mới; (6) `hold` không dùng chọn cấu hình sau khi mở.
EXP: **EXP-030** P0a + P0s · P0b / P0c ghi LVL-DS-002 · **EXP-032** = P1 (thay EXP-028 — v1.2) · **EXP-025** viết lại = P2 · P3, V = EXP mới.

## 6. Rủi ro + câu hỏi cho Andy
- `train_dev` 20 nhóm → khả năng cao P1 "chưa kết luận" (§3.6 đã có luật). Andy không chuyên gia → tập chẩn đoán đo "vùng người thấy đáng nghi". Encoder Qwen có thể kém AD chuyên dụng → FID-013 E1 ngay sau P0 (EXP-031: DINOv2 / PatchCore / AnomalyCLIP đều hơn Qwen-kNN — Hướng 2 QĐ 42). **v1.3 — thiên lệch kiểm chứng / chọn:** nếu chỉ kiểm ảnh model nghi, tỉ lệ lỗi trong số đó **không** ước được tỉ lệ nhãn sai toàn dataset (cần mẫu ngẫu nhiên — §3.1a).
**Câu hỏi (khuyến nghị in đậm):** (1) Cách hiểu §2.1 "chỉ 2 model, kNN / gom cụm là thuật toán phụ" — **đúng**? · (2) Làm P0c (`hold`, +20–40 phút)? **khuyên làm** · (3) Chữ **PR-N4** mới — duyệt? · (4) Biên P1 **0,05 / 0,03**, cảnh báo mask **50 % / 1 mảnh / 10 %** — giữ? · (5) Mốc mở P3 (top-3 ≥ 0,5) — **để Andy mở bằng tay sau khi xem số**?

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.3 | 2026-10-18 | **APPROVED (sửa đổi)** — Andy #807 "ok dùng gpt được rồi" (CONS-030 §2e — GPT rà v1.2 + 4 điểm Claude #805): **§3.1a** hàng rào kiểm nhãn (model chỉ đề xuất ca, mẫu ngẫu nhiên / challenge / Gold, 3 loại nhãn + phiên bản + hash, 2 bộ số, cấp ảnh ≠ vị trí, `hold`); §2.1 FID-014 dùng DINOv2 / PatchCore ở bước kiểm nhãn (QĐ 42); §3.4 ghi cách `image_score` nhiều ô đã chạy (lưới 23 × 42); §3.5 P0b không theo bất đồng model, challenge báo riêng; §3.6 nhãn sửa vào bộ nhớ sau duyệt + artefact mới, EXP-028 → EXP-032; §3.9 `hold`; §5 6 kiểm quản trị dữ liệu; §6 rủi ro thiên lệch kiểm chứng. **Không đổi** thuật toán P1, C2 tạm, prompt, chỉ số, cổng P2 / P3 / V |
| v1.2 | 2026-10-18 | **APPROVED (sửa đổi theo QĐ 44)** — Andy #802 "duyệt" phương án B (#790; 3 / 3 tư vấn CONS-030 ủng hộ): nhãn khách lẫn + lỗi tinh vi nhiều (#772, #788) → P0b dời sau kiểm nhãn FID-014, khoanh cùng phiên nhưng chọn độc lập hàng model; P1 chọn tạm C2 (EXP-032) theo quy tắc (1) + (2), quy tắc (3) sau P0b; P2b / P3 chạy với C2 tạm; V sau khi (3) xác nhận, bộ nhớ = tập đã kiểm; P1 = EXP-032. Rủi ro: có thể phải chạy lại P2b / P3 nếu (3) bác C2. Không đổi §3.1–§3.4, §3.6 bảng biến thể, §3.10 |
| v1.1 | 2026-10-17 | **APPROVED (sửa đổi theo QĐ 39)** — Andy #754 "ok 1 + 2" sau EXP-030 (chỉ lượt 0,843 > A 0,604): chỉ số chính cấp ảnh = **AUROC trong lượt** (`stage0.auroc_within_runs`), AUROC gộp chỉ tham khảo + mốc chỉ lượt; quy tắc chọn P1 điều kiện (2) dùng AUROC trong lượt; V báo riêng 111 nhóm `hold` sạch |
| v1.0 | 2026-10-17 | **APPROVED** — Andy #744 "tôi approve cho code". 5 câu §6 lấy **khuyến nghị in đậm** (Andy sửa được bất cứ lúc nào): (1) "chỉ 2 model, kNN / gom cụm là thuật toán phụ" — đúng · (2) làm P0c · (3) PR-N4 như §3.2 · (4) biên P1 0,05 / 0,03, cảnh báo 50 % / 1 mảnh / 10 %, tiêu chí P0s ≥ 0,9 / < 5 % (bản đầu, log để hiệu chỉnh) · (5) P3 Andy mở bằng tay sau khi xem số. Phần GPT bị cắt (CONS-027) chưa nhận — nếu có ý mới → bản sửa đổi |
| v0.5 | 2026-10-17 | Andy #743: §2.3 thêm câu PatchCore / Enhanced-PatchCore ngoài pipeline chính (GPT vòng 2, CONS-027 §2d) |
| v0.4 | 2026-10-17 | Andy #740 "đồng ý đề xuất trên. sửa cập nhật lại" — 14 sửa [CONS-027](../records/consultations/LVL-CONS-027_20261017_FID012V03_REVIEW.md) v0.2 (Grok + GPT, đã tự rà §2c): §3.1 lượt × nhãn dev (55 / 157 · 59 / 139, V0) + lưu danh sách 10 % good · §3.3 trường `status`, `image_score` NaN · **§3.3a hợp đồng toạ độ** = quy ước `geometry` (xywh pixel gốc, OBB FID-004) · §3.4 `image_score` nhiều ô, thứ tự trung bình, pointing theo loại khoanh + diện tích, FP good định nghĩa đủ, Hydro chỉ lỗi có mask (105 / 494), phủ + phình · §3.5 baseline lượt "undefined", **nhiễm `hold` theo nhóm** (5 loại), **P0s-random / P0s-challenge**, ngưỡng P0s ghi "tự đặt, Andy chốt", ưu tiên polygon · §3.6 **chép thuật toán gom vùng EXP-024** + ngưỡng artefact một / biến thể, báo mọi biến thể, "kết quả chọn lựa" · §3.7 P2a oracle, dịch ra ngoài là phép thử riêng · §5 test thêm. Giới hạn: phần GPT sau dòng 94 chưa nhận |
| v0.3 | 2026-10-17 | Andy #737 "hiệu chỉnh lại fid cuối cùng cho code": viết lại từ v0.1 + 14 ý đúng CONS-026 v0.3 (Pilot / Grok / GPT) + 5 điểm Claude #735 — §0 quan hệ FID-011 · §1 KPI thời gian · §2.1 ràng buộc mô hình · §3.1 lịch sử `hold`, ngưỡng vùng từ good `train_fit` để riêng (sửa thiên lệch EXP-024) · §3.3 trường đầu ra (`fallback_obb`, `warnings` riêng) · §3.4 định nghĩa chỉ số khoá (pointing top-1 theo nhóm, `not_visible`, ước nhiễu nhãn) · P0 bỏ cổng cứng + baseline chỉ lượt + audit tách cáp P0s · P1 thêm C1, quy tắc đa mục tiêu, luật "không phân được" · P2 tách P2a (hạt chuyên gia) / P2b (đầu-cuối), K phạt diện tích · P3 = gợi ý, ổn định cụm, cụm × lượt · PR-N4 trung tính · bảng licence · tham số chuyển sang README EXP · F3 / S2 / encoder / VLM lớn → FID-013 |
| v0.2 | 2026-10-17 | (rút — CA-022) Claude tự sửa theo Pilot trước khi Andy quyết |
| v0.1 | 2026-10-17 | Bản đầu — Andy #730 (QĐ 38) |
