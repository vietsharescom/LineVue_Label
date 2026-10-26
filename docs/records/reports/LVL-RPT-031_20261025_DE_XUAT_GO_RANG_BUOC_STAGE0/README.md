# LVL-RPT-031 — Đề xuất gỡ / nới ràng buộc Stage 0 (FID-018) có kế hoạch, không làm hỏng code và pipeline LineVue
ID: LVL-RPT-031 | Version: v0.15 | Status: APPROVED | Date: 2026-10-25
Truy vết: SRS-CS-001…010 · SRS-P1-001…006 · [LVL-EXP-053 v0.4](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) §9–§12 (kết quả lần A, bảng giới hạn §10, phương án §11) · [FID-018 v1.2](../../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) · QĐ 109 / 112 / 113 / 117 / 118 / 120 / 128–131 · CA-051 / CA-058 · nhận xét Pilot [LVL-CONS-042](../../consultations/LVL-CONS-042_20261025_PILOT_NHAN_XET_EXP053.md) · **QĐ 132 duyệt** · **QĐ 133** (§9 top k) · **QĐ 134** (§10 chỉ xét cáp · tìm vùng trước) · **QĐ 135** (§11 proposal: RF-DETR ô dải cáp) · **QĐ 136** (§12 Qwen `M2` / `N2` · GPT P1−NW) · **QĐ 137** (§13 P0−MR, 2 × 2) · **QĐ 138** (§14 GPT theo đoạn trước prompt) · **QĐ 139** (§15 R3 có điều kiện) · **QĐ 140** (§16 R5 kho sạch) · **QĐ 141** (§17 R6–R9) · **QĐ 142** (§18 tư vấn GPT [CONS-043](../../consultations/LVL-CONS-043_20261025_GPT_TU_VAN_TONG_HOP_SAU_EXP053.md)) · [LVL-EXP-051](../../../../experiments/LVL-EXP-051_20261024_RFDETR_PILOT_NHAN_TASK39/README.md) · Andy #1786–#1792 · #1797–#1825
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (quyết định gỡ ràng buộc nào) | Số: **V0** = đo / đọc trong repo (EXP-053 `results/`, `runs/LVL-EXP-053/`, code) · **V3** = giả thuyết chưa thử

## Tệp
- [LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.15.docx](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.15.docx) — bản Word **đã duyệt** (sinh từ README bằng [make_report.py](make_report.py)) · bản cũ [v0.14](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.14.docx) · [v0.13](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.13.docx) · [v0.12](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.12.docx) · [v0.11](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.11.docx) · [v0.10](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.10.docx) · [v0.9](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.9.docx) · [v0.8](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.8.docx) · [v0.7](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.7.docx) · [v0.6](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.6.docx) · [v0.5](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.5.docx) · [v0.4](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.4.docx) · [v0.3](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.3.docx) · [v0.2](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.2.docx) · [v0.1](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.1.docx)
- Hình dùng lại của EXP-053 (không chép số — AIMS E9): [phễu Stage 0](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/figs/fig5_pheu_stage0.png) · [trần coverage](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/figs/fig3_tran_coverage.png)

## 0. Tóm tắt
- EXP-053 lần A (V0): nguồn tốt nhất N3 chỉ chạm **23 %** vết (33 % nếu bỏ mold); gọi tên trên box đúng chỗ đã hơn đoán rõ (logistic top-1 0,48). **Nút thắt = proposal coverage.**
- Rà 30+ ràng buộc (EXP-053 §10): **9 nên gỡ / nới** (ảnh hưởng thẳng khả năng model) · **6 không phải giới hạn thật** (đã kiểm) · **7 phải giữ** (bỏ chỉ làm số đẹp giả hoặc vi phạm pháp lý).
- Mọi việc gỡ / nới làm theo **một nguyên tắc**: *cấu hình mới = phiên bản mới + EXP mới* → kết quả cũ (EXP-053, GT3 v1.3, sổ pipeline) **không bị ghi đè**, code chính chỉ **thêm tham số có mặc định giữ hành vi cũ**, test cũ vẫn chạy.
- ~~Kế hoạch 3 đợt (§5): đợt 1 rẻ, không đụng code lõi (prompt v1.6 + alias + kho sạch) · đợt 2 RF-DETR nhiều lớp · đợt 3 GPT theo đoạn cáp + SAM 3 M2.~~ → **thay bằng §19** (sau tranh luận QĐ 133–142).
- **Sau tranh luận (v0.13–v0.15, QĐ 133–142):** ba EXP song song — **EXP-054** GPT (chia đoạn trước → 2 × 2 prompt + P1.v2 / P-Andy → R3 có điều kiện) + Qwen `M2` / `N2` · **EXP-055** kho sạch (bước 0 heatmap) · **EXP-056** RF-DETR ô dải cáp · số chính định vị = **ghép tâm 1–1** (V0: P N3 0,80 → 0,56) · **mọi cấu hình chọn trên VALID_SELECTION**, GT3 chấm cấu hình khoá một lần · micro-pilot 6 ảnh khi có nguồn cải thiện · bảng hiệu lực **§19**.

## 1. Vì sao GPT chỉ trả ~2 box / ảnh (Andy #1789 câu 1)
Số V0 từ 48 câu trả lời GPT đã lưu (`runs/LVL-EXP-053/gpt_cache.jsonl`), thước GT3 v1.3 (24 ảnh, 254 vết, mọi ảnh trừ 1 đều có vết):

| Đo | N1-P0 (câu mở) | N1-P1 (Class Card) |
|---|---|---|
| Box / ảnh trung bình | 1,83 | 2,17 |
| Phân bố box / ảnh (số box: số ảnh) | 0: **9** · 1: 5 · 2: 3 · 3: 3 · 5: 2 · 6: 1 · 8: 1 | 0: **8** · 1: 4 · 2: 4 · 3: 3 · 4: 1 · 5: 2 · 6: 1 · 11: 1 |
| Ảnh GPT trả **0 box** — số vết trên các ảnh đó | 9 ảnh · **78 vết** (mold 34 · deposit 17 · crushed 14 · long_scratch 10) | 8 ảnh · **66 vết** (mold 30 · deposit 13 · crushed 12 · long_scratch 10) |
| Token ra trung bình / lớn nhất (trần 1.024) | 229 / 446 | 241 / 607 |
| Box bị bộ lọc "cả cáp" / NMS bỏ | 1 / 0 | 1 / 0 |
| Box GPT không chạm vết nào | 0 / 44 | 0 / 52 |
| Box gộp nhiều vết (chạm ≥ 2 vết) | 6 / 44 | 9 / 52 |

**Đọc số:** "~2 box / ảnh" là trung bình của **hai kiểu trả lời**: khoảng 1 / 3 ảnh GPT nói **"không có lỗi"** (0 box) dù ảnh có 7–10 vết, phần còn lại GPT liệt kê vài vết rõ nhất. Mọi box GPT đều trúng vết (không báo nhầm) → GPT **rất dè dặt**: chỉ báo cái nó chắc chắn.

**Loại trừ (V0):** không phải do cắt chữ (token ra tối đa 607 < 1.024) · không phải do bộ lọc sau (chỉ bỏ 1 box / nhánh) · không phải do GPT gộp nhiều vết vào một box (chỉ 6–9 box gộp) · không phải do khung cắt cáp (0 / 254 vết nằm ngoài khung).

**Nguyên nhân khả dĩ (V3 — chưa thử tách riêng):**
1. **Ngưỡng "là lỗi" của GPT cao:** prompt hỏi "defect that **may need repair**" (P0) và "Natural wear … are **NOT** defects" (P1) → vết nhẹ / bề mặt (mold, bẩn, xước nông) bị coi là bình thường. Khớp số: ảnh 0 box chứa nhiều mold + deposit; vết nặng (`important`) được tìm 36 % so với vết nhẹ 17 %.
2. **Một lượt cho cả dải cáp dài:** dải cắt trung vị 348 × 1.080 px (phóng ×2 → ~697 × 2.160); vết trung vị rộng 13–19 px → trên ảnh dài, GPT xu hướng nêu vài vùng nổi bật, không quét kỹ từng đoạn.
3. **Prompt không yêu cầu "liệt kê hết kể cả vết nhỏ / nhẹ"** và không cho biết ảnh thường có nhiều vết.
4. Toạ độ thang 0–1000 + "one tight bounding box" → khó khoanh vết 13 px; GPT có thể bỏ vết không khoanh chắc được.

→ Cách gỡ (§3 dòng R1, R2, R4): bỏ câu hạn chế + thêm câu "list every visible defect, including small or light ones; images usually contain several defects" + hỏi theo đoạn cáp. Đo lại trên cùng thước.

## 2. Phản biện đã ghi nhận (Andy #1789 "những gì phản biện ghi note lại")
| # | Phản biện | Nguồn | Xử lý trong đề xuất |
|---|---|---|---|
| P1 | Proposal (R 0,23) là nút thắt, không phải naming | Pilot · EXP-053 §9 | đồng ý — §3 tập trung proposal |
| P2 | "structural defect", "may need repair" tự hạn chế model | Pilot · EXP-053 §10 | R1–R3 |
| P3 | Pilot chưa tính **trần số nháp**: sửa prompt một mình không vượt ~0,37 (100 nháp / 254 vết) | Claude, V0 | R4 (theo đoạn), R6 (RF-DETR) |
| P4 | Pilot muốn giữ few-shot Qwen "nếu GT3 tích cực" — few-shot đã thử, **không hơn** (EXP-049 ΔAUROC −0,013) | Claude, V0 | Qwen chỉ giữ xếp hạng |
| P5 | Số gọi tên 0,48 đo trên **box Andy** + chung video ảnh mẫu – thước 12 / 13 → **có thể lạc quan** | Claude, V0 | báo kèm mọi chỗ dùng số |
| P6 | Precision GPT 1,00 vì thước v1.3 **dày** + ghép tâm **lỏng** → không đọc là "GPT không báo nhầm"; E10 @ IoU 0,5 chỉ P 0,35–0,40 | Claude, V0 | giữ cả ghép tâm + E10 |
| P7 | GT3 dùng lại qua nhiều EXP → dần thành **thước dev**; mọi cải tiến chấm trên GT3 chỉ là "tín hiệu sớm" | FID-018 · Claude | §5 cuối: tập xác nhận mới (D5) trước khi kết luận chính thức |
| P8 | Mức cải thiện của mỗi hướng gỡ là **V3** (chưa thử) | Claude | mỗi hướng một EXP, có tiêu chí trước |
| P9 | Luật ô 5 cho `TECH_INCONCLUSIVE` khi nguồn đánh đổi P / R (N3 R hơn, P thua GPT) | EXP-053 §9 | không gỡ luật — Andy quyết thủ công (`PILOT_MANUAL`, #1782) |

## 3. Bảng đề xuất gỡ / nới (9 ràng buộc ảnh hưởng thẳng khả năng model)
Nguyên tắc chung cho cột "vì sao không ảnh hưởng": **(a)** đổi cấu hình → `config_hash` / `ontology_version` mới, EXP mới; EXP-053, GT3 v1.3 (sha `d4150b19…`), cache GPT cũ giữ nguyên · **(b)** code: chỉ **thêm** tham số / nhánh, mặc định = hành vi cũ, test cũ phải xanh · **(c)** sổ pipeline LineVue (`projects/linevue/state/events.jsonl`) không ghi gì cho tới khi Andy quyết ô 5 · **(d)** chọn cấu hình trên valid tách từ nhãn train, GT3 chấm cuối một lần.

| # | Ràng buộc (hiện nay) | Ở đâu | Gỡ / nới thế nào | Vì sao gỡ (bằng chứng) | Vì sao không ảnh hưởng code / pipeline LineVue | Rủi ro + cách kiểm |
|---|---|---|---|---|---|---|
| **R1** | Qwen hỏi "visible **structural defect**" | `exp041.Q0_PROMPTS["M"]` (dùng ở N2 qua EXP-044) | thêm biến thể `Q0_PROMPTS["M2"]` câu trung tính (Pilot: "…defects, deterioration, contamination, discoloration or abnormal conditions…"); EXP mới chạy Qwen lại trên vùng bản đồ GT3 | N2 sót mold 81 / 82, deposit 43 / 46 (V0); câu "structural" loại đúng các lớp này (V3) | chỉ **thêm** khoá `M2` — `M` giữ nguyên nên EXP-041 / 044 / 048 tái lập được; N2 cũ vẫn đọc tệp cũ | Qwen chấm bóng / bẩn nhẹ cao hơn → báo nhầm tăng; kiểm FP / ảnh + báo nhầm trên bóng |
| **R2** | P0 "may need repair" · P1 "Natural wear … NOT defects" | prompt A-box (EXP-037 config) · yaml `detect_prompt` | P1.v2: bỏ "natural wear", chỉ loại bóng + phản quang; thêm "list every visible defect, including small or light ones" · ontology **v1.6** | 1 / 3 ảnh GPT trả 0 box dù có 7–10 vết; mold 1 / 82 (V0) | prompt mới = `config_hash` mới (`gpt_region` tự tách cache) · yaml tăng `ontology_version` theo QĐ 120 · S2.v1 (P0) giữ nguyên để so | GPT báo nhầm tăng (hiện 0) → kiểm P tâm + E10; tốn ~24 lượt (~0,5 USD) |
| **R3** | Không hỏi theo nhóm lớp (P2 / N1c hoãn) | FID-018 §2 "không làm" | nhánh N1-P2: 2 câu hỏi / ảnh — "môi trường (mold, dirt, stain, paint, tape)" và "hư hại (scratch, crush, loose / welded strand)" | GPT không nêu mold khi hỏi chung (V0: 0 tên "mold"); hỏi đích danh có thể gợi nhớ (V3) | nhánh mới trong `exp054`, `gpt_region` dùng nguyên (chỉ khác `prompt`) · cần sửa FID-018 §2 (mở P2) | tốn × 2 lượt; kiểm "biết lớp" có tăng R mold / deposit |
| **R4** | **1 lượt GPT / cả dải cáp** | `gpt_region.prepare_image` (S2.v1) | S2.v2: chia dải thành ~4 đoạn chồng 10 %, phóng to hơn; quy box về ảnh gốc; NMS giữa các đoạn | trần số nháp (V0: ~2 box / ảnh cho 10,6 vết); vết ≤ 13 px tìm 3 / 84 | thêm `prep.tiles` vào cấu hình S2 (mặc định 1 = như cũ) · hàm `to_image` đã quy toạ độ theo `crop_xyxy` → mỗi đoạn là một crop | × 4 lượt (~200 lượt cả P1 / P2, ~2–4 USD, trong trần 5 USD); box trùng ở mép đoạn → NMS |
| **R5** | Kho "bình thường" bản đồ từ thư mục "good" bẩn | `runs/LVL-EXP-046/s4_B0_memory.pt` (S4) | kho mới B1-vùng: vùng cáp **ngoài box** trên ảnh đã vẽ hết (lô 60 + task 39 + s1b002) | "good" 82–88 % có vết (EXP-046); N2 sót mold (V0) | bộ nhớ mới = tệp mới (`s4_B1region_memory.pt`), tệp B0 giữ · EXP-046 không chạy lại | ảnh vẽ hết có thể sót vết nhỏ → kho vẫn lẫn; kiểm AUROC vùng trên valid |
| **R6** | Proposal chỉ từ VLM + bản đồ (chưa có detector riêng) | FID-018 §3.3 (Stage 2 sau M0) | **RF-DETR nhiều lớp** (+ 1 lớp `defect` báo kèm) train trên 112 ảnh / 679 box `train_fit` | gỡ cả trần số nháp + vết mảnh + mold / deposit (V3); pilot 41 ảnh 1 lớp R 0,09 (EXP-051) | dùng `stage2_rfdetr.py` / `pipeline.train` đã có; model mới không `promote` (slide 2 "kept if better") · cần kế hoạch đánh giá Stage 2 riêng (FID-018) | 112 ảnh có thể chưa đủ; kiểm trên valid 20 % theo nhóm trước, GT3 cuối |
| **R7** | SAM 3 chế độ **M0** (ép khung 1008², không giữ tỉ lệ) | `sam3_mode` / config EXP-053 `sam3.mode` | thử **M2** (cắt vuông 6 × cạnh dài box) cho vết mảnh — sau khi có kết quả task 43 | vết dọc 13 px còn ~7 px ở M0 (V3); EXP-042 chọn M0 trên thước vòng tròn (CA-044) | M2 đã có sẵn trong `sam3_mode` (test T5) · chỉ đổi `sam3.mode` trong EXP mới | M2 có thể kém ở vết dài; so % mask đạt (Andy đánh dấu) giữa M0 / M2 |
| **R8** | Cấu hình gọi tên cố định (E-crop0, C = 1, DINOv2-small, kNN) | config EXP-053 `goi_ten` | chọn crop (E-crop0 / 25 / 50) · K · C · model (small / base) bằng **kiểm chéo theo nhóm trên chính ảnh mẫu train** | logistic đã hơn kNN (0,48 vs 0,41, V0); cấu hình chưa được chọn cho LineVue | không dùng GT3 để chọn → không vi phạm luật · `anchors.py` giữ nguyên, chỉ thêm tham số | chọn trên ảnh mẫu có thể lạc quan (chung video) → báo kèm |
| **R9** | Alias thiếu "scrape / scraping / gouging" | yaml `classes[].aliases` | thêm alias vào ontology v1.6 (`long_scratch`: scrape, scraping; "gouge" giữ mơ hồ) | 20 tên GPT rơi `other_flag` (V0) | alias chỉ ảnh hưởng quy tên chữ (phụ); tăng `ontology_version` | alias sai nghĩa → kiểm bảng tên GPT → lớp |

## 4. Không gỡ — kèm lý do (đã kiểm hoặc phải giữ)
**4.1 Không phải giới hạn thật (đã kiểm, V0):** khung cắt dải cáp (0 / 254 vết ngoài khung) · lọc "cả cáp" + NMS (bỏ 1 box / nhánh) · Qwen NF4 (fp16 chỉ +0,03 — EXP-041) · N0 Qwen tự tìm (F1 0,194 — giữ hoãn) · trần token / 5 USD (dùng 110 nghìn / 250 nghìn).

**4.2 Phải giữ — bỏ chỉ làm số đẹp giả hoặc vi phạm:**

| Luật | Vì sao giữ |
|---|---|
| **"Only consider the cable itself; ignore the background, clamps, bolts and support hardware"** trong mọi prompt GPT / Qwen (chuyển từ §4.1 — QĐ 134, §10) | bỏ → model khoanh bu-lông / kẹp / giá đỡ / nền, **precision giảm mạnh** (Andy #1799, V3 — chưa có lần chạy bỏ câu); deposit **trên cáp** vẫn được xét |
| **Tìm vùng trước, gọi tên sau** (box chấm 1 lớp `defect`; tên gọi riêng bằng Class Card + ảnh mẫu — QĐ 134, §10) | VLM tự gọi tên: box trúng vết 42 / 54 sai lớp (RPT-021, EXP-037, V0); ảnh mẫu trên box Andy logistic top-1 0,48 (EXP-053, V0) |
| Không dò cấu hình trên GT3; chấm cố định | 24 ảnh → dò sẽ overfit, số ảo |
| Ảnh mẫu / nhãn train chỉ `train_fit`, không lấy từ thước | rò dữ liệu |
| Ghép tâm (CA-051) + chỉ số chuẩn E10 | là cách đo, không phải giới hạn model |
| SAM 3 licence nội bộ (`allowed_for_client: false`, QĐ 78) | pháp lý — sản phẩm giao khách cần segmenter khác hoặc licence |
| GPT chỉ khi khách cho phép (QĐ 36) | pháp lý / dữ liệu khách |
| Đổi prompt / alias → tăng `ontology_version` (QĐ 120) | gần như 0 chi phí, giữ truy vết |
| Luật ô 5, "tín hiệu sớm", chỉ kết luận 4 lớp | luật ra quyết định, không ảnh hưởng model |

## 5. Kế hoạch gỡ có thứ tự (mỗi đợt một README EXP → Andy duyệt → chạy → chấm GT3 một lần)
| Đợt | Việc | Gỡ | Ai | Chi phí (V3) | Đầu ra | Điều kiện qua đợt sau |
|---|---|---|---|---|---|---|
| **1a** | EXP-054 "prompt v1.6": P1.v2 + N1-P2 theo nhóm + Qwen `M2` trung tính + alias | R1 · R2 · R3 · R9 | Claude (Andy duyệt README, ontology v1.6) | ~48–72 lượt GPT (~1–1,5 USD) + Qwen GPU ~30 phút | bảng như EXP-053 (cùng thước, cùng `stage0_e2e`) | mold / deposit R > 0 rõ; P GPT ≥ 0,5 |
| **1b** | EXP-055 "kho bình thường sạch" (song song 1a) | R5 | Claude | GPU ~1 giờ | N2.v2 trên GT3 | R N2 tăng hoặc báo nhầm bóng giảm |
| **2** | EXP-056 RF-DETR nhiều lớp + 1 lớp (kế hoạch đánh giá Stage 2 riêng) | R6 | Claude | GPU vài giờ, 0 USD | detector Stage 2 v0 + bảng GT3 | R ghép tâm > N3 rõ (KTC) và P ≥ 0,5 |
| **3** | EXP-057 GPT theo đoạn cáp (chỉ khi đợt 1–2 chưa đủ cho vết cấu trúc) | R4 | Claude | ~200 lượt (~2–4 USD) | N1.v3 | R GPT tăng rõ |
| **3'** | SAM 3 M2 (sau task 43) · cấu hình gọi tên bằng kiểm chéo ảnh mẫu | R7 · R8 | Claude + Andy đánh dấu ~10 phút | GPU | % mask đạt M0 vs M2 · tên top-1 | mask / tên tăng |
| **4** | Tập xác nhận mới (D5) — ảnh `hold` khác video ảnh mẫu, Andy vẽ mù | (phản biện P7) | Andy ~1 giờ | 0 | thước xác nhận | trước khi kết luận chính thức / giữ model Stage 2 |

*⚠ Bảng trên là kế hoạch v0.4 (QĐ 132) — **đã thay bằng §19** (QĐ 135 / 138 / 140 / 142): EXP-057 bỏ (GPT theo đoạn lên bước 1 EXP-054); RF-DETR song song; mọi "trên GT3" ở cột Đầu ra / Điều kiện → chọn trên VALID_SELECTION, GT3 chấm một lần.*

Không đụng trong cả kế hoạch: code lõi `stage0_e2e.py` / `decide.py` / `gpt_region.py` (chỉ thêm tham số) · GT3 v1.3 · sổ pipeline LineVue · EXP-053 (sau lần B → DONE, đóng băng).

## 6. Andy cần quyết — **ĐÃ DUYỆT CẢ 5 (QĐ 132, Andy #1792)**
1. ✅ Duyệt danh sách gỡ R1–R9.
2. ✅ Thứ tự đợt 1a + 1b song song → 2 → 3 → 4.
3. ✅ Sửa FID-018 lên v1.3 cho R3 (mở hỏi theo nhóm) + R6 (Stage 2 trước lô M0).
4. ✅ Tiền: đợt 1a ~1–1,5 USD, đợt 3 ~2–4 USD — trong trần 5 USD (#1772).
5. ✅ Chép nhận xét Pilot thành [CONS-042](../../consultations/LVL-CONS-042_20261025_PILOT_NHAN_XET_EXP053.md).

Mỗi đợt vẫn: README EXP → Andy duyệt → chạy → chấm GT3 một lần (QĐ 132).

**Sửa thứ tự (QĐ 135, §11.5):** đợt 2 EXP-056 RF-DETR (trên ô dải cáp, §11.3) chạy **song song đợt 1**; đợt 3 GPT theo đoạn chỉ khi EXP-056 chưa đủ. **Sửa lại (QĐ 138, §14):** GPT theo đoạn (R4) lên **bước 1 của EXP-054**, trước 2 × 2 prompt; RF-DETR vẫn song song.

## 7. R2 chi tiết — câu "may need repair" và prompt thay thế (Andy #1790; **chỉ đề xuất, chưa chạy**)
**7.1 Vì sao đáng nghi.** Câu này đổi việc của model từ **"tìm vết nhìn thấy"** sang **"phán xét vết nào đáng sửa"**. Lỗi bề mặt (mold, deposit, discoloration) thường bị coi là không cần sửa → bị bỏ (bias đúng như Andy nêu). Số khớp (V0, EXP-053): trên 8–9 ảnh GPT trả 0 box có **43–51 / 66–78 vết là mold + deposit**; GPT không lần nào đặt tên "mold / dirt / stain"; vết nặng được tìm 36 % so với vết nhẹ 17 %. P1 còn thêm "Natural wear … are NOT defects" → cùng hướng. Cơ chế là **V3** (chưa tách riêng từng câu).

**7.2 Câu Andy đề xuất:** *"Find every visible defect, deterioration, contamination, discoloration, structural damage, or abnormal condition."*

| Điểm mạnh | Còn thiếu (so với lỗi đã đo) |
|---|---|
| trung tính, chỉ hỏi "visible", không phán xét sửa / không sửa | **không chống tính dè dặt**: 1 / 3 ảnh GPT trả 0 box — câu không nói "ảnh thường có nhiều vết, liệt kê hết kể cả vết nhỏ / nhẹ" |
| có đủ nhóm: deterioration, contamination, discoloration, structural damage | **không nêu tên mold / dirt** → GPT có thể vẫn không coi vệt đen dọc sợi là "contamination" |
| ngắn, dùng được cho mọi khách | "abnormal condition" rất rộng → dễ báo bóng, phản quang, bu-lông nếu thiếu câu loại trừ + "chỉ xét cáp" |
| | không dặn "tách từng vết, không gộp" |

**7.3 Bản Claude đề xuất (P1.v2)** — giữ câu của Andy làm lõi, thêm 4 ý sửa đúng 4 lỗi đã đo; ví dụ lớp lấy từ **Class Card** (aliases / prompts trong yaml) nên khách khác tự đổi theo Class Card, không sửa code:

```text
This is an inspection image of an installed overhead power-line cable (stranded conductor).
Only consider the cable itself; ignore the background, clamps, bolts and support hardware.
Find every visible defect, deterioration, contamination, discoloration, structural damage,
or abnormal condition on the cable strands, including small, thin or light ones — for example
black mold or dirt streaks along strands, stains or oxidation, paint, glue or tape on the cable,
scratches or scraping, crushed or dented strands, loose, separated or welded strands.
Images usually contain several defects: list each one separately, do not merge separate
defects into one box, and do not skip a defect because it looks minor.
Shadows, tree shade and light reflections are NOT defects.
For each defect give one tight bounding box around the affected strands and a short name
(1-3 words). Coordinates are integers on a 0-1000 scale relative to the image width and height.
Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].
```

| Thêm gì | Sửa lỗi nào (EXP-053, V0) |
|---|---|
| "including small, thin or light ones" + "do not skip a defect because it looks minor" | 1 / 3 ảnh 0 box; vết nhẹ 17 %; vết ≤ 13 px 3 / 84 |
| ví dụ đích danh "black mold or dirt streaks along strands …" (từ Class Card) | mold 1 / 82, deposit 5 / 46; GPT không bao giờ nêu "mold" |
| "Images usually contain several defects: list each one separately, do not merge" | ~2 box / ảnh cho 10,6 vết / ảnh |
| loại trừ **chỉ** bóng, bóng cây, phản quang (bỏ "natural wear") | câu "natural wear" có thể nuốt mold |
| bỏ "may need repair" | bias phán xét sửa |

**7.4 Câu Qwen thay "structural defect" (R1, Qwen `M2`):**
```text
This is a close-up of an overhead power-line cable (stranded conductor).
Does the marked region contain any visible defect, deterioration, contamination (such as mold,
dirt, paint or tape), discoloration or structural damage of the cable?
Shadows and light reflections are not defects. Answer YES, NO, or UNCERTAIN.
```

**7.5 Cách đo (trong EXP-054 — README viết sau khi Andy duyệt):** cùng 24 ảnh GT3 v1.3, cùng `stage0_e2e`, không dò trên GT3 (*sửa QĐ 142: **chọn** bản trên **VALID_SELECTION**, GT3 chỉ chấm bản đã khoá một lần; P = ghép tâm **1–1**; bảng dưới đã thêm P0−MR / P1−NW — QĐ 136 / 137; cách cắt theo QĐ 138; chi phí cả VALID_SELECTION ~3,5–4,5 USD — §19*):

| Nhánh | Prompt | Lượt mới |
|---|---|---|
| P0 (mốc) | S2.v1 A-box hiện nay | 0 (cache EXP-053) |
| P1 (mốc) | Class Card v1.5 hiện nay | 0 (cache EXP-053) |
| **P-Andy** | câu Andy + cùng câu chỉ xét cáp / loại trừ bóng / định dạng | 24 |
| **P0−MR** (QĐ 137, §13) | P0 từng chữ, chỉ bỏ "that may need repair" | 24 |
| **P1−NW** (QĐ 136, §12) | P1 từng chữ, chỉ bỏ "Natural wear" | 24 |
| **P1.v2** | bản Claude §7.3 | 24 |

Báo: R + P ghép tâm (KTC) · E10 @ IoU 0,5 · R mold / deposit · **số ảnh 0 box** · báo nhầm trên bóng · số box / ảnh · USD. **Chọn** bản cho R mold + deposit tăng rõ và số ảnh 0 box giảm, với P tâm ≥ 0,5; ngang nhau → chọn câu ngắn hơn (P-Andy). Chi phí ước (V3): 48 lượt ≈ 0,3–0,6 USD (EXP-038: ~0,30 USD / 50 lượt).

**7.6 Vì sao không ảnh hưởng code / pipeline:** prompt mới = `config_hash` mới (`gpt_region.Runner` tự tách cache, cache P0 / P1 cũ giữ) · Class Card lên **ontology v1.6** theo QĐ 120 (bản v1.5 vẫn trong lịch sử, EXP-053 ghi nguyên văn prompt trong `runs/LVL-EXP-053/n1_p1.json`) · Qwen thêm khoá `M2`, khoá `M` giữ → EXP-041 / 044 tái lập được · không đụng GT3, sổ pipeline, `stage0_e2e.py`.

**7.7 Rủi ro:** liệt kê ví dụ lớp có thể **mồi** GPT khoanh nhầm (gọi vệt bóng là mold) → báo nhầm tăng: đo P tâm, E10, báo nhầm trên bóng; "abnormal condition" rộng → đo báo nhầm ngoài vết. Nếu P tụt dưới 0,5 → giữ P-Andy (không ví dụ) hoặc bỏ phần ví dụ.

## 8. R1 chi tiết — câu Qwen "structural defect" (Andy #1791; **chỉ phân tích, chưa chạy**)
**Câu hiện nay** (`exp041.Q0_PROMPTS["M"]`, dùng xếp hạng vùng bản đồ trong N2): *"This is a close-up of an overhead power-line cable (stranded conductor). Does the marked region contain a visible **structural defect** in the cable conductor? Answer YES, NO, or UNCERTAIN."* — mâu thuẫn ontology v1.5 (mold / deposit / discoloration là lỗi).

**8.1 Kiểm bằng điểm Qwen đã lưu (V0, EXP-044 `qwen_f85_s45.jsonl` × GT3 v1.3, không chạy lại model).** 118 đề xuất bản đồ đã lưu (4,8 / ảnh), xếp theo lớp vết mà đề xuất chạm; điểm Qwen quy ra phân vị (0 = thấp nhất, 1 = cao nhất trong 24 ảnh):

| Đề xuất chạm | Số đề xuất | Phân vị điểm Qwen TB | Được giữ vào top 3 |
|---|---|---|---|
| welded_strand | 3 | **0,93** | 3 / 3 |
| crushed | 27 | **0,71** | 21 / 27 |
| other | 8 | 0,68 | 5 / 8 |
| discoloration | 17 | 0,57 | 9 / 17 |
| **mold** | **3** | **0,57** | 1 / 3 |
| **deposit** | **7** | **0,54** | 3 / 7 |
| long_scratch | 19 | 0,52 | 11 / 19 |
| không chạm vết | 34 | 0,33 | 15 / 34 |
| bóng | 8 | **0,23** | 5 / 8 |

**8.2 Đọc số:**
- **Có bias nhẹ, đúng hướng Andy nêu:** vùng mold / deposit / discoloration được Qwen chấm **0,54–0,57**, thấp hơn lỗi cấu trúc (crushed 0,71 · welded 0,93 · other 0,68). Nhưng vẫn cao hơn vùng không có vết (0,33) → Qwen **không loại hẳn**, chỉ đẩy xuống.
- **Nguyên nhân chính nằm TRƯỚC Qwen:** bản đồ bất thường chỉ đề xuất vùng chạm **3 / 82 vết mold** và **5 / 46 deposit**. Qwen chỉ xếp hạng những gì bản đồ đưa — có sửa câu Qwen tới đâu, N2 cũng không thể vượt 3 / 82 mold. → R1 **phải đi cùng R5** (kho "bình thường" sạch) mới có tác dụng với N2.
- **Câu "structural" đang giúp một việc:** bóng được chấm thấp nhất (0,23). Bỏ "structural" có thể làm Qwen chấm bóng / bẩn nhẹ cao lên → **phải giữ câu loại trừ bóng / phản quang** trong câu mới.
- Mẫu mold / deposit rất nhỏ (3 / 7 đề xuất) → bias là **V0 trên mẫu nhỏ**, chỉ mô tả.

**8.3 Câu đề xuất (so câu Andy):**

| | Câu |
|---|---|
| **Andy** | "…visible defect, deterioration, contamination, discoloration, or structural damage" |
| **Claude (`M2`)** | "This is a close-up of an overhead power-line cable (stranded conductor). Does the marked region contain any visible defect, deterioration, contamination (such as mold, dirt, paint or tape), discoloration or structural damage of the cable? **Shadows and light reflections are not defects.** Answer YES, NO, or UNCERTAIN." |

Khác biệt: giữ lõi câu Andy, thêm (1) ví dụ "mold, dirt, paint or tape" (từ Class Card — Qwen 4B hiểu "contamination" kém hơn GPT, V3) và (2) câu loại trừ bóng / phản quang để không mất điểm mạnh 0,23 của câu cũ.

**8.4 Cách đo (gộp trong EXP-054, chỉ GPU, 0 USD):** chạy lại Qwen câu `M` (đã có) vs `M2` trên **cùng 118 đề xuất** bản đồ + box nháp GPT / RF-DETR khi có → so (a) phân vị điểm theo lớp (mold / deposit / discoloration phải lên, bóng / không vết phải giữ thấp) · (b) AUROC xếp hạng vùng có vết vs không · (c) R / P N2 top 3 trên GT3 (*sửa: top **5** — QĐ 133; P 1–1, chọn trên VALID_SELECTION — QĐ 142; thêm độ nhạy / đặc hiệu trên box RF-DETR / GPT — QĐ 136 / 142*). **Kỳ vọng thực tế (V3):** với N2 hiện nay lợi nhỏ (trần bản đồ 3 / 82 mold); lợi lớn khi Qwen làm **bộ kiểm tra thứ hai** cho box GPT / RF-DETR (đúng vai trò QĐ 109) và khi kho bản đồ đã sạch (R5).

**8.5 Vì sao không ảnh hưởng code / pipeline:** thêm khoá `Q0_PROMPTS["M2"]`, khoá `M` giữ nguyên → EXP-041 / 044 / 048 / 053 tái lập được; N2 của EXP-053 vẫn đọc tệp điểm cũ; điểm `M2` ghi tệp mới `runs/LVL-EXP-054/qwen_m2.jsonl`.

## 9. Câu 4 — số đề xuất N2 / ảnh (top k) (Andy #1797; **QĐ 133**)
**Câu hỏi Andy:** N2 = S4 + S5 → **top 3 / ảnh** (QĐ 113) "rất có thể đang cắt mất Recall" → thử top 5 / top 7 trên GT3, **giữ cố định để so công bằng**.

**9.1 Đo trên dữ liệu đã lưu (V0, [topk_sweep.py](topk_sweep.py) → [topk_sweep.json](topk_sweep.json); CPU, 0 USD, không chạy lại bản đồ / Qwen; top 3 tái lập đúng `runs/LVL-EXP-053/n2.json`).** GT3 v1.3, 24 ảnh, 254 vết, ghép tâm, KTC bootstrap theo `group_id`:

| k | N2 P / R [KTC 95 %] | N3 = N1-P1 + N2: P / R [KTC 95 %] | box / ảnh N3 | R mold (82) N3 | R deposit (46) N3 |
|---|---|---|---|---|---|
| **3** (QĐ 113, EXP-053) | 0,70 / 0,14 [0,11; 0,18] | 0,80 / 0,23 [0,17; 0,30] | 4,2 | 0,01 | 0,11 |
| **5** | 0,67 / 0,18 [0,14; 0,23] | 0,74 / 0,26 [0,20; 0,34] | 5,7 | 0,04 | 0,15 |
| 7 = giữ hết | 0,64 / 0,18 [0,14; 0,23] | 0,72 / 0,26 [0,20; 0,34] | 6,1 | 0,04 | 0,15 |

**9.2 Đọc số:**
- **Top 3 có cắt recall, nhưng ít:** k 3 → 5 tăng R N3 ~0,03 (mold 1 → 3 / 82, deposit 5 → 7 / 46), P giảm ~0,06, Andy duyệt thêm ~1,5 box / ảnh. KTC chồng nhau → chưa nói là cải thiện thật.
- **Top 7 không thử được:** bản đồ chỉ sinh **≤ 6 đề xuất / ảnh** (116 / 24 ảnh: 3 ảnh 1 · 3 ảnh 4 · 7 ảnh 5 · 11 ảnh 6 — do 3 vùng / nguồn + NMS 0,5) → top 7 = giữ hết.
- **Trần nằm trước bước cắt** (khớp §8.2): giữ hết, mold N3 vẫn 3 / 82. Tăng R N2 phải đi đường **R5** (kho "bình thường" sạch) và nới số vùng bản đồ, không phải tăng k.
- **So công bằng:** bảng trên đo trên GT3 đã nhìn → **chỉ mô tả, không dùng để chọn k rồi báo là kết quả**.

**9.3 Quyết định (QĐ 133, Andy #1798 "đồng ý ghi vào báo cáo qua câu tiếp"):**
1. **k = 5 cố định** cho N2 ở EXP-054 / 055 / các đợt sau, mọi nhánh như nhau, ghi trong README **trước khi chạy** (gần bằng giữ hết, vẫn có trần khi bản đồ được nới ở R5).
2. **k = 3 báo kèm** làm mốc nối EXP-053 (chỉ chấm lại tệp đã có, 0 lượt).
3. Khi R5 nới số vùng bản đồ: k vẫn 5; báo kèm số đề xuất / ảnh trước cắt.
4. Ghi vào FID-018 v1.3 (§3.0 / bảng N2) khi chốt hết R3–R9.

**9.4 Vì sao không ảnh hưởng code / pipeline:** `top_k` đã là tham số trong `config.yaml` của từng EXP (`nguon.N2.top_k`); EXP-053 giữ `top_k: 3` → tái lập được; EXP-054 / 055 đặt `top_k: 5` trong config riêng; không đụng `stage0_e2e.py`, GT3, sổ pipeline.

## 10. Câu 5 — ràng buộc KHÔNG bỏ: "chỉ xét cáp" · tìm vùng trước, gọi tên sau (Andy #1799; **QĐ 134**)
**Ý Andy:** "Only consider the cable itself" không được bỏ — bỏ thì model khoanh **bolt · clamp · support · background** và **precision giảm mạnh**. Giữ hướng **tìm vùng trước, gọi tên sau**.

**10.1 Đối chiếu (V0, đọc tệp):** v0.5 §4.1 xếp câu này vào "không phải giới hạn thật" (đúng về recall, nhưng thiếu vai trò giữ precision) · P1.v2 §7.3 đã giữ câu, viết rõ hơn ("ignore the background, clamps, bolts and support hardware") · VLM tự gọi tên: box trúng vết 42 / 54 sai lớp ([RPT-021](../LVL-RPT-021_20261020_VI_SAO_QWEN_SAM3_GHEP_KHONG_DETECT/README.md) §55, EXP-037) · gọi tên bằng ảnh mẫu trên box Andy: logistic top-1 0,48 (EXP-053 §9). "Precision giảm mạnh" khi bỏ câu: **V3** (repo chưa có lần chạy nào bỏ câu).

**10.2 Quyết định (QĐ 134, Andy #1800 "ghi vào báo cáo"):**
1. Câu "chỉ xét cáp" **chuyển từ §4.1 sang §4.2 "phải giữ"** — mọi prompt GPT / Qwen mới (P-Andy, P1.v2, nhóm R3, `M2`) phải có.
2. Thêm luật §4.2 **"tìm vùng trước, gọi tên sau"**: box chấm 1 lớp `defect`; tên gọi riêng bằng Class Card + ảnh mẫu (FID-018 §4).
3. **Hệ quả cho R3 và ví dụ lớp:** câu hỏi theo nhóm (R3) và ví dụ lớp trong P1.v2 / `M2` ("mold, dirt, paint or tape") **chỉ để tăng recall** (gợi nhắc model thấy loại vết); **nhãn nhóm / tên GPT trả về không dùng làm tên lớp** — box vẫn chấm 1 lớp, tên vẫn từ ảnh mẫu; tên GPT chỉ báo kèm (bảng tên GPT → lớp, alias R9).
4. **Chặn bằng code (làm cùng code EXP-054):** test kiểm mọi prompt mới có câu chỉ xét cáp **và** câu loại trừ bóng / phản quang — lỡ sửa prompt làm mất câu → test đỏ (0 USD).
5. **EXP-054 báo thêm số box ngoài thân cáp** (dùng khung cáp GT3 đã có) → chuyển "precision giảm" từ V3 sang V0 nếu có lần so.

**10.3 Vì sao không ảnh hưởng code / pipeline:** *(**đính chính V0, #1837:** chỉ S2.v1 / A-box có câu; **Class Card v1.5 (P1) KHÔNG có** — câu "Class Card v1.5 đã có câu" dưới đây sai, CA-060; P1 vòng 2 thêm câu)* prompt S2.v1 / Class Card v1.5 đã có câu → EXP-053 không đổi; luật "tìm vùng trước" đã là thiết kế FID-018 §4 (box 1 lớp, tên chấm riêng) → chỉ ghi rõ thành luật phải giữ; test mới chỉ đọc chuỗi prompt trong config.

## 11. Câu 6 — đầu tư vào proposal: nguồn nào phù hợp nhất (Andy #1801; **QĐ 135**)
**Ý Andy:** nhầm lớn nhất là proposal recall ≈ 0,23 → proposal là chỗ đáng đầu tư; ảnh mẫu + Qwen xếp hạng tạm ổn (top-1 0,48 / top-3 0,83). Tham khảo: RF-DETR nhiều lớp · GPT theo đoạn cáp · sửa prompt ("may need repair" → "abnormal condition"; "structural defect" → "defect / contamination / discoloration / structural damage") · kho sạch B1 / B2 cho nhánh bất thường.

**11.1 Đồng ý, chỉnh một ý:** bước tìm mất 77 % vết (EXP-053 fig 5) → proposal là nút thắt. Gọi tên top-1 0,48 **chưa phải "ok"** — đủ để **gợi ý 3 tên cho người chọn** (top-3 0,83), chưa đủ tự gán.

**11.2 Phát hiện khi kiểm (V0):** RF-DETR EXP-051 train `resolution` **512** trên **cả ảnh 1920 × 1080** (`runs/LVL-EXP-051/models/L100/training_config.json`; mặc định `RFDETRSmallConfig`) → thu ~3,75 lần → vết mảnh 13 px (DEC-001) còn **~3,5 px**. EXP-051 kém (chạm 4–9 % box Andy) không chỉ vì ít nhãn (41 ảnh / 130 box) mà vì **model không nhìn thấy vết**. Nay có **112 ảnh / 679 box** `train_fit` (mold 147 · deposit 57 · crushed 250 · long_scratch 145 — EXP-053 §11).

**11.3 Đề xuất thứ tự (QĐ 135):**

| Thứ tự | Hướng | Vì sao | Trần / rủi ro | Chi phí (V3) |
|---|---|---|---|---|
| **1** | **RF-DETR trên ô dải cáp** (khung cáp S2 có sẵn → ô vuông, phóng gần ×1) — 2 × 2 ô: {1 lớp `defect`, nhiều lớp} × {cả ảnh 512 như EXP-051, ô dải cáp} | nguồn **duy nhất học trực tiếp kiểu box Andy** (679 box mảnh, bám sợi) + mọi lớp; không có trần ~2 box / ảnh như GPT | 112 ảnh có thể chưa đủ · train_fit **chung video** GT3 12 / 13 → số GT3 có thể lạc quan (báo kèm) · ô mép cáp → NMS gộp về ảnh gốc | GPU ~1–2 giờ (4 lần train), 0 USD |
| **2** | Kho "bình thường" sạch B1 / B2 cho bản đồ (R5) | bản đồ đang học mold là bình thường (thư mục "good" 82–88 % có vết) | box ô lưới 0,13 × diện tích vết, IoU trung vị 0,10 → sạch kho giúp **đúng chỗ**, box vẫn xấu → vai trò "gợi ý thêm chỗ" | GPU, 0 USD |
| **3** | Sửa prompt R1 / R2 (đã duyệt QĐ 132, câu giữ QĐ 134) | rẻ, đi cùng EXP-054 | không vượt trần số nháp ~0,37 (V0) | ~0,6 USD |
| **4** | GPT theo đoạn cáp (R4) — ~~chỉ khi hướng 1 chưa đủ~~ → **bước 1 EXP-054, song song hướng 1 (QĐ 138, §14)** | tăng số box GPT, vết mảnh | × 4 lượt; GPT vẫn dè dặt (1 / 3 ảnh 0 box, V0); trùng việc hướng 1 làm miễn phí | ~2–4 USD |

**11.4 So công bằng (nối QĐ 133 / 134), ghi trong README trước khi chạy:**
1. Số chính: **R ghép tâm ở ngân sách box / ảnh cố định 5 và 10** (xếp theo điểm của nguồn) — nguồn nhiều box không thắng chỉ nhờ số lượng; P và F1 @ IoU 0,5 (E10) báo kèm. (*sửa QĐ 142: ghép tâm **1–1**, báo **đường R theo số nháp / ảnh 1…10**; một–nhiều = coverage*)
2. Box chấm **1 lớp** cho mọi nguồn (QĐ 134); tên của RF-DETR nhiều lớp = **một ứng viên gọi tên**, so với ảnh mẫu trên cùng box — không thay luật "tìm vùng trước, gọi tên sau".
3. Ngưỡng điểm, cỡ ô, 1 lớp / nhiều lớp chọn trên **valid 20 % theo `group_id`** từ train_fit (+ đường học 50 % / 100 % — trả lời R6 "112 ảnh đủ chưa"); GT3 chấm cuối **một lần**.
4. Nguồn cuối **N4 = RF-DETR ∪ GPT ∪ bản đồ** (gộp như N3) + Qwen `M2` kiểm lần hai; phải hơn N3 (0,23) **rõ** (KTC không chứa 0) với P ≥ 0,5. (*sửa QĐ 142: mốc N3 theo 1–1 = R 0,22 / P 0,56; so trên VALID_SELECTION trước, GT3 một lần*)

**11.5 Thay đổi kế hoạch §5:** đợt **2 (EXP-056 RF-DETR) đưa lên song song đợt 1** (0 USD, không cần công Andy), thiết kế theo §11.3 hàng 1 + §11.4; đợt 3 (GPT theo đoạn) giữ **có điều kiện** (chỉ khi EXP-056 chưa đủ).

**11.6 Vì sao không ảnh hưởng code / pipeline:** dùng `stage2_rfdetr.py` / `pipeline.train` + `coco_dataset` đã có; ô dải cáp = cắt ảnh + quy toạ độ về ảnh gốc (cùng kiểu `crop_xyxy` của `gpt_region`); model mới **không `promote`** (slide 2 "kept if better"); không đụng GT3, `stage0_e2e.py` (chỉ thêm hàm chấm theo ngân sách), sổ pipeline.

## 12. Câu 7 — Qwen "structural defect" (nhắc lại) · GPT "Natural wear … NOT defects" (Andy #1803 / #1804; **QĐ 136**)
**12.1 Qwen — trùng câu 3, đã duyệt (§8, QĐ 132); Andy #1806 "câu 7 đồng ý claude" = giữ `M2` (phương án a).** Câu `M2` (§8.3) có đủ 5 ý Andy (defect · deterioration · contamination · discoloration · structural damage) + ví dụ "mold, dirt, paint or tape" + câu loại trừ bóng / phản quang (giữ điểm mạnh bóng phân vị 0,23 của câu cũ). **Bổ sung (V0, đọc code):**
1. "structural defect" còn ở **khoá `N`** của `exp041.Q0_PROMPTS` ([exp041.py](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/exp041.py) dòng 1697, câu "center of this image") và câu few-shot EXP-049 (không dùng nữa) → thêm **`N2`** cùng nội dung `M2`; khoá `M` / `N` cũ giữ (EXP-041 / 044 tái lập).
2. Vai trò mới (QĐ 135): `M2` = **bộ kiểm lần hai cho box RF-DETR / GPT** trong N4 → đo thêm **AUROC "box có vết vs không"** trên box RF-DETR / GPT, không chỉ 118 đề xuất bản đồ.
3. Test chặn QĐ 134 áp cho cả `M2` / `N2` (câu chỉ xét cáp + câu loại trừ bóng).

**12.2 GPT — "Natural wear … NOT defects": nhánh tách riêng P1−NW.**
- **Đối chiếu (V0):** câu ở `detect_prompt` ([linevue.project.yaml](../../../../configs/projects/linevue.project.yaml) dòng 23): *"Natural wear, light reflections, shadows and tree shade on the cable are NOT defects."* — **mâu thuẫn `domain` dòng 17** (*"black mold / weathering dirt"* là lỗi lão hoá ngoài trời): mốc / bẩn thời tiết dễ bị GPT hiểu là "natural wear".
- **Số có sẵn chưa tách được** (`runs/LVL-EXP-053/n1_p0.json` / `n1_p1.json`):

| Prompt | "natural wear"? | Ảnh 0 box | Box | Mold |
|---|---|---|---|---|
| P0 câu mở trơn | không (có "may need repair") | 10 / 24 | 43 | 1 / 82 |
| P1 Class Card | **có** | 8 / 24 | 51 | 1 / 82 |

  P0 không có câu vẫn mold 1 / 82 → câu này **chưa chắc là thủ phạm duy nhất**; P-Andy / P1.v2 đổi 3–4 thứ cùng lúc → không tách được.
- **Quyết định (QĐ 136):** thêm **P1−NW** = P1 từng chữ, dòng 23 thành *"Light reflections, shadows and tree shade on the cable are NOT defects."* — **đặt đầu EXP-054**. Đọc: **P1−NW − P1** = tác dụng riêng câu "natural wear" · **P1.v2 − P1−NW** = tác dụng các sửa còn lại · P-Andy giữ như §7.5.
- Báo như §7.5 + số box ngoài thân cáp (QĐ 134). Rủi ro: GPT khoanh thêm vết xỉn / oxi hoá nhẹ — phần lớn vẫn là lỗi (discoloration, ontology v1.5) nhưng phải xem P.
- **Chi phí (V3):** +24 lượt ≈ 0,15 USD (EXP-038 ~0,30 USD / 50 lượt) → EXP-054 GPT 72 lượt ≈ 0,45 USD (trong trần 5 USD). Không chạy khi chưa có README EXP-054 duyệt + giá token.

**12.3 Vì sao không ảnh hưởng code / pipeline:** P1−NW = prompt mới → `config_hash` mới, cache P0 / P1 giữ (§7.6); `detect_prompt` yaml **không sửa** (P1−NW đặt trong config EXP-054) cho tới khi ontology v1.6 chốt theo kết quả; `N2` là khoá mới.

## 13. Câu 8 — "may need repair" là lọc ngầm · thí nghiệm 2 × 2 (Andy #1807; **QĐ 137**)
**Ý Andy:** "may need repair" là **implicit filtering** → dễ làm mất **mold, deposit**. Trùng câu 2 (§7, QĐ 132 đã bỏ câu trong P1.v2 / P-Andy).

**13.1 Số có sẵn (V0, EXP-053 `results/score.json`, GT3 v1.3) — vết tìm ra / tổng:**

| Prompt | Câu lọc ngầm | Mold (82) | Deposit (46) | Crushed (66) | Long scratch (44) |
|---|---|---|---|---|---|
| P0 câu mở | "may need repair" | 1 | **0** | 16 | 12 |
| P1 Class Card | "Natural wear … NOT defects" | 1 | 2 | 16 | 16 |

Cả hai prompt đều có một câu lọc và cả hai gần như mất mold / deposit, trong khi vết cơ học tìm 24–36 % → khớp ý Andy, nhưng **chưa tách** được câu lọc với tính dè dặt của GPT (1 / 3 ảnh 0 box).

**13.2 Quyết định (QĐ 137, Andy #1808 "ok"):** thêm nhánh **P0−MR** = P0 (S2.v1, đọc từ bản ghi EXP-038 qua `gpt_region`) **chỉ bỏ cụm "that may need repair"** → GPT trong EXP-054 là **2 × 2**:

| | Có câu lọc | Không câu lọc |
|---|---|---|
| **Không Class Card** | P0 (cache, 0 lượt) | **P0−MR** (24 lượt) |
| **Có Class Card** | P1 (cache, 0 lượt) | **P1−NW** (24 lượt, QĐ 136) |

- **Đọc:** P0−MR − P0 và P1−NW − P1 = tác dụng câu lọc, **đo hai lần độc lập** (cùng chiều → kết luận chắc hơn) · cột "không câu lọc": Class Card khi không còn câu lọc · P1.v2 / P-Andy = bản "tốt nhất", so với cả 4 ô.
- Báo như §7.5 (R mold / deposit, ảnh 0 box, box / ảnh, P ghép tâm, báo nhầm bóng, box ngoài thân cáp).
- **Chi phí (V3):** +24 lượt ≈ 0,15 USD → GPT EXP-054 **96 lượt ≈ 0,6 USD** (P0−MR · P1−NW · P-Andy · P1.v2; trong trần 5 USD).

**13.3 Vì sao không ảnh hưởng code / pipeline:** prompt mới → `config_hash` mới, cache P0 / P1 giữ (§7.6); S2.v1 trong bản ghi EXP-038 không sửa (P0−MR đặt trong config EXP-054).

## 14. Câu 9 — GPT theo đoạn cáp làm TRƯỚC prompt (Andy #1810; **QĐ 138**, sửa QĐ 135)
**Ý Andy:** ~10,6 vết / ảnh mà GPT ≈ 2 proposal / ảnh → trần cứng → thử chia đoạn **trước** sửa prompt.

**14.1 Kiểm (V0, [gpt_cap.py](gpt_cap.py) → [gpt_cap.json](gpt_cap.json); dữ liệu EXP-053, 24 ảnh):**

| | P0 | P1 |
|---|---|---|
| Box / ảnh cao nhất | 8 | 11 |
| Ảnh 0 box | 10 | 8 |
| Tương quan số vết – số box | 0,23 | 0,30 |
| Box TB ảnh ≥ 12 vết / < 12 vết | 1,8 / 1,8 | 2,5 / 1,8 |

→ GPT **có thể** trả 8–11 box (không bị cắt do token / định dạng) nhưng số box **gần như không theo số vết** → trần **mềm** (GPT tự chọn ít). Phần lớn thiếu nằm ở **ảnh 0 box**. Chia đoạn đánh cả hai: GPT nhìn lại mỗi đoạn, vết to hơn ~× 4 (vết ≤ 13 px hiện tìm 3 / 84) — tác dụng thật **V3**.

**14.2 Quyết định (QĐ 138, Andy #1812 "đồng ý ghi báo cáo. và làm tiếp") — thứ tự GPT trong EXP-054:**
1. **Bước 1 — chia đoạn, giữ prompt:** nhánh **T4-P1** = P1 từng chữ trên ~4 đoạn cáp chồng 10 % (R4: `prep.tiles`, quy box về ảnh gốc theo `crop_xyxy`, NMS mép đoạn) so **P1 cache** (0 lượt) → tác dụng riêng của chia đoạn. ~96 lượt ≈ 0,6 USD (V3).
2. **Bước 2 — 2 × 2 prompt (QĐ 137) trên cách cắt thắng bước 1** (*sửa QĐ 142: "thắng" chọn trên **VALID_SELECTION**, không trên GT3 — §18.2*): chia đoạn thắng rõ → P0−MR · P1−NW · P1.v2 theo đoạn (~288 lượt ≈ 1,8 USD); không → cả dải (96 lượt ≈ 0,6 USD). P-Andy chạy cả dải. Xấu nhất tổng **~2,4 USD** (trong trần 5 USD).
3. **Tiêu chí thắng bước 1 (ghi trước khi chạy):** R ghép tâm @ ngân sách 5 / 10 box / ảnh (QĐ 135) tăng rõ (KTC không chứa 0) với P ≥ 0,5 (*sửa QĐ 142: đo trên **VALID_SELECTION**, P 1–1*); báo kèm ảnh 0 box · box ngoài thân cáp (QĐ 134) · R vết ≤ 13 px.
4. **RF-DETR trên ô dải cáp (QĐ 135) vẫn song song** (0 USD, không phụ thuộc GPT).
5. **Sửa QĐ 135 (§11.3 hàng 4 / §5):** GPT theo đoạn **không còn "chỉ khi RF-DETR chưa đủ"** — lên bước 1 của EXP-054.

**14.3 Nới top 3 (Andy #1811):** đã quyết ở câu 4 (§9, QĐ 133) — top k chỉ áp N2; GPT không có bước cắt top k; từ QĐ 135 mọi nguồn so ở cùng ngân sách nên k không làm lệch phép so. Không quyết mới.

**14.4 Vì sao không ảnh hưởng code / pipeline:** `prep.tiles` mặc định 1 = như cũ (R4); `gpt_region.to_image` đã quy toạ độ theo `crop_xyxy` → mỗi đoạn là một crop; cache theo `config_hash` (đoạn khác → hash khác); không đụng GT3 / `stage0_e2e.py` / sổ pipeline.

## 15. Câu 10 — R3 hỏi GPT theo nhóm lớp = bước 3 có điều kiện (Claude #1813; **QĐ 139**)
**R3 (§3):** mỗi ảnh 2 câu — nhóm "môi trường" (mold, dirt, stain, paint, tape) và "hư hại" (scratch, crush, loose / welded strand); lý do: hỏi chung GPT không gọi tên "mold" lần nào (V0).

**15.1 Vì sao hoãn (chưa chạy trong EXP-054 lần này):**
1. **Chi phí nhân lên:** chia đoạn (QĐ 138) đã 4 lượt / ảnh → R3 thành 8 lượt / ảnh (~192 lượt / nhánh ≈ 1,2 USD, V3); cộng bước 1–2 sát trần 5 USD.
2. **Trùng việc:** P1.v2 đã nêu ví dụ lớp trong một câu (bản rẻ của "nhắc nhóm môi trường"); P0−MR / P1−NW (QĐ 136 / 137) trả lời được câu gốc của R3 — mold mất do **câu lọc** hay do GPT **không nghĩ tới nhóm**.
3. **QĐ 134:** nhãn nhóm GPT trả về không làm tên lớp → lợi duy nhất là recall, đo được sau bước 2.

**15.2 Quyết định (QĐ 139, Andy #1814 "đồng ý ghi báo cáo và tiếp"):** R3 = **bước 3 có điều kiện của EXP-054**. **Mở khi:** sau bước 2, nhánh tốt nhất vẫn tìm **mold ≤ 5 / 82** (ngưỡng Claude đề xuất, Andy nhận) → chạy R3 trên cách cắt thắng + prompt tốt nhất, 2 câu / ảnh. **Đo một việc:** R mold / deposit tăng rõ (KTC không chứa 0) với P ≥ 0,5; box chấm 1 lớp, nhãn nhóm chỉ báo kèm. FID-018 §2 "không hỏi theo nhóm" → **"hỏi theo nhóm có điều kiện (QĐ 139)"** khi lên v1.3.

**15.3 Vì sao không ảnh hưởng code / pipeline:** R3 = 2 prompt mới qua `gpt_region` (chỉ khác `prompt`, `config_hash` riêng); không chạy thì không có code mới; README EXP-054 ghi điều kiện mở trước khi chạy.

## 16. Câu 11 — R5 kho "bình thường" sạch cho bản đồ (EXP-055) (Claude #1815; **QĐ 140**)
**16.1 Hiện trạng (V0, [EXP-055 README v0.1](../../../../experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/README.md) DRAFT):** B2 (loại ngoại lai trong B0) **KHÔNG ĐẠT** (EXP-046 §4h–§4i) · hướng mới **B1-vùng** = vùng cáp **ngoài box người** trên ảnh `train_fit` đã vẽ hết; chỉ đổi kho S4, giữ S5 / Qwen / cách chấm như EXP-053.

**16.2 Vì sao vẫn làm (dù RF-DETR là nguồn chính, QĐ 135):** RF-DETR cần nhãn → với **khách mới chưa có nhãn** (cold start, slide James) bản đồ + VLM là nguồn duy nhất → R5 có giá trị cho khách sau. Với LineVue: bản đồ = **gợi ý thêm chỗ** cho vết RF-DETR sót (box ô lưới vẫn xấu, IoU trung vị 0,10).

**16.3 Quyết định (QĐ 140, Andy #1816 "đồng ý") — sửa EXP-055 khi viết lại README:**
1. Top 3 → **top 5** (QĐ 133), top 3 báo kèm; số chính thêm **R @ ngân sách 5 / 10 box / ảnh** (QĐ 135). (*sửa QĐ 142: thêm **bước 0 heatmap diagnostic**; so kho trên VALID_SELECTION — ảnh valid không dùng dựng kho; GT3 một lần; ghép tâm 1–1*)
2. **Hai kho tách rò:** **B1-vùng đủ** (mọi ảnh vẽ hết) vs **B1-vùng khác video** (bỏ ảnh chung video GT3 — chung 12 / 13). B1-đủ thắng mà B1-khác video không → "nhớ đoạn cáp", không phải kho sạch. GPU × 2 (~2–4 giờ, V3), 0 USD.
3. Giữ Qwen **`M`** (tách tác dụng kho); `M2` (QĐ 136) báo kèm.
4. Báo nhầm trên bóng **không tăng** (giữ tiêu chí §2 EXP-055).
5. Chạy **song song** EXP-054 / 056 (0 USD, 0 công Andy).
6. §0 "thua → bỏ hướng bản đồ" → **"thua → bản đồ chỉ giữ cho khách chưa có nhãn; LineVue dồn RF-DETR"**.

**Chưa kiểm:** số ảnh vẽ hết còn lại sau khi bỏ video chung GT3 — bước `bank` đếm và báo **trước** khi dựng; quá ít → báo Andy, không dựng B1-khác video.

**16.4 Vì sao không ảnh hưởng code / pipeline:** như EXP-055 §3 — bộ nhớ mới là tệp mới, `s4_B0_memory.pt` giữ, `anomaly_region` / `exp031` chỉ gọi (tham số lọc có mặc định = như cũ).

## 17. Câu 12 — R6–R9 (Claude #1818; **QĐ 141**) — đóng danh sách tranh luận
| R | Quyết định (QĐ 141, Andy #1819 "đồng ý") |
|---|---|
| **R6** RF-DETR nhiều lớp — 112 ảnh / 679 box đủ chưa? | Lời giải đã có ở QĐ 135: **đường học 50 % / 100 %** trên valid 20 % theo `group_id`. **Luật đọc:** 100 % hơn 50 % rõ → thiếu nhãn → thêm lô Stage 1 nhắm lớp yếu · ngang → thiếu do **cách nhìn** (ô cáp, độ phân giải), không do số nhãn |
| **R7** SAM 3 M0 → M2 | **Giữ điều kiện: chờ task 43** (chưa có % mask đạt của M0). Khi có: so M0 / M2 trên **cùng box** (box Andy + nháp), GPU 0 USD; Andy chỉ đánh dấu thêm M2 nếu M0 kém rõ. V3: box RF-DETR ô cáp (gần × 1) có thể làm M0 đỡ ép tỉ lệ |
| **R8** cấu hình gọi tên | Chọn crop / K / C / small–base bằng **kiểm chéo theo `group_id` trên 112 ảnh mẫu** (GT3 không tham gia); báo rủi ro chung video; đo thêm **top-3 chế độ gợi ý cho người chọn** (dùng ngay ở Stage 1; top-3 hiện 0,83) · 0 USD |
| **R9** alias | "scrape, scraping" → `long_scratch`; "gouge" giữ mơ hồ → **ontology v1.6** (tăng `ontology_version`, QĐ 120); V0: 20 tên GPT rơi `other_flag`; tác dụng nhỏ (tên GPT chỉ báo kèm, QĐ 134), chi phí ~0 |

**Bước tiếp (Andy #1793):** FID-018 **v1.3** gộp QĐ 133–141 → Andy duyệt APPROVED → viết lại README **EXP-054** (GPT bước 1 chia đoạn → bước 2 2 × 2 → bước 3 R3 có điều kiện; Qwen `M2` / `N2`) · **EXP-055** (kho sạch, §16) · README mới **EXP-056** (RF-DETR ô cáp, §11) → Andy duyệt → code.

## 18. Tư vấn GPT tổng hợp (CONS-043) — bổ sung trước khi viết lại FID (Andy #1822; **QĐ 142**)
Đối chiếu đủ 19 ý: [LVL-CONS-043](../../consultations/LVL-CONS-043_20261025_GPT_TU_VAN_TONG_HOP_SAU_EXP053.md) (nguyên văn `gpt.md`). Ghi ở đây các ý **nhận** + 3 quyết định Andy.

**18.1 Số chính định vị = ghép tâm 1–1 (V0, [match11.py](match11.py) → [match11.json](match11.json), dữ liệu EXP-053 đã lưu, 0 USD):**

| Nguồn | P một–nhiều → **1–1** | R một–nhiều → **1–1** | F1 1–1 |
|---|---|---|---|
| N1-P0 | 1,00 → **0,84** [0,68; 0,97] | 0,15 → 0,14 | 0,24 |
| N1-P1 | 1,00 → **0,80** [0,69; 0,93] | 0,18 → 0,16 | 0,27 |
| N2 | 0,70 → **0,50** [0,38; 0,63] | 0,14 → 0,13 | 0,21 |
| N3 | 0,80 → **0,56** [0,46; 0,66] | 0,23 → 0,22 | 0,32 |

→ ghép một–nhiều **phóng đại precision 0,16–0,24**, recall gần như không đổi. **Từ EXP-054:** số chính định vị = **ghép tâm 1–1** (cặp tối đa, cạnh = `touch` CA-051) · một–nhiều = **coverage** (chẩn đoán) · IoU 0,3 / 0,5 1–1 (E10) báo kèm — **không** dùng IoU làm số chính (box Andy mảnh 13–22 px, CA-051). Số EXP-053 đã công bố **giữ nguyên**, bảng 1–1 là chấm lại bổ sung.

**18.2 Ba mức thước (sửa lỗi kế hoạch QĐ 137 / 138):**

| Mức | Là gì | Dùng để |
|---|---|---|
| **VALID_SELECTION** (mới) | ảnh `train_fit` đã **vẽ hết**, tách theo `group_id` (cùng tập valid 20 % của RF-DETR — QĐ 135); số ảnh do bước `prep` đếm | **chọn mọi cấu hình**: cách cắt GPT (QĐ 138 bước 1), prompt 2 × 2 (QĐ 137), R3 (QĐ 139), ngưỡng RF-DETR, ngưỡng cổng; ảnh valid **bỏ khỏi bộ ảnh mẫu** khi chấm gọi tên trên valid |
| **DEV_DIAGNOSTIC** | GT3 v1.3 | phân tích FN, chấm **cấu hình đã khoá một lần**; không chọn cấu hình |
| **FINAL_HOLDOUT** | D5 (blind-first, khác video ảnh mẫu) | xác nhận độc lập — **vẫn hoãn** (CT-075); tới lúc đó mọi kết quả ghi **DEVELOPMENT** |

**18.3 Nhận thêm (không tốn tiền, không đổi quyết định trước):**
1. **Audit định nghĩa "một vết"** (mold liên tục chia nhiều box) + **thước theo vùng** cho mold / vết kéo dài — chỉ chẩn đoán; định nghĩa khoá trước, không đổi theo kết quả.
2. **Qwen kiểm lần hai** (QĐ 136): báo thêm **độ nhạy trên box đúng / độ đặc hiệu trên box sai** + điều kiện dừng: không tăng F1 1–1 hoặc không giảm nháp phải duyệt so với không-Qwen trên VALID_SELECTION → dừng nhánh Qwen.
3. **EXP-055 bước 0 — heatmap diagnostic** trước khi dựng kho: AUROC điểm bản đồ S4 / S5 đã lưu trên patch vết vs patch lành (GT3 = DEV_DIAGNOSTIC, CPU, 0 USD) · heatmap có tín hiệu mà box sai → ablate cách dựng box (nối thành phần theo trục cáp) · không có tín hiệu ở mold / deposit → dựng kho sạch (QĐ 140).
4. **RF-DETR** (QĐ 135): thêm **R2** tăng mẫu vết mảnh · **R3** hard negative (21 box shadow + ảnh âm đã xác nhận) — **có điều kiện**, chỉ khi phân tích lỗi R0 / R1 cho thấy cần.
5. **Thước nhiều tầng** cho EXP-054 / 055 / 056: coverage (một–nhiều) · định vị 1–1 · **đường R theo số nháp / ảnh (1…10)** + FP / ảnh · R theo bề rộng / dài / lớp · gọi tên top-1 / top-3 / macro · mask / OBB (task 43) · trọn bộ · công người.
6. **Ba cổng:** **A** tìm vùng (R 1–1 hoặc R@K tăng rõ trên VALID_SELECTION, P / FP không tụt quá mức khoá trước) · **B** chất lượng annotation (tỉ lệ trọn bộ không giảm ở lớp chính) · **C** công người (micro-pilot / M0: nhanh hơn, không tăng bỏ sót). Ngưỡng đặt theo biến thiên trên VALID_SELECTION, không chọn sau khi xem GT3.
7. Câu "lô M0 chắc chắn thua vẽ tay" → **"tín hiệu bất lợi, phải đo"**.

**18.4 Quyết định (QĐ 142, Andy #1824 "đồng ý 1-3 và giữ andy"):**
1. **Tiền GPT cho VALID_SELECTION** — thêm ~1–2 USD (V3), tổng EXP-054 ~3,5–4,5 USD, **trong trần 5 USD**; vượt trần → dừng, báo Andy.
2. **Micro-pilot công người 6 ảnh** (3 D sửa nháp + 3 M vẽ tay, cặp giống nhau, Andy tự ghi phút; ~20–30 phút, V3) **ngay khi có nguồn cải thiện đầu tiên** (sau EXP-054 / 056), không chờ ô 5 qua; lô M0 30 ảnh sau micro-pilot.
3. **Duyệt gộp một lần** bộ README EXP-054 / 055 / 056 (một kế hoạch nhiều nhánh, mỗi nhánh vẫn có baseline · ngân sách · luật dừng khoá trước).
4. **Giữ nhánh P-Andy** (đo "câu ngắn trung tính đủ không" — P-Andy vs P1.v2 = tác dụng 3 ý thêm).

**18.5 Không nhận** (lý do ở CONS-043 §4): 1–1 theo IoU làm số chính · audit ROI dải cáp (đã 0 / 254 vết ngoài khung) · mở lại Qwen tự tìm vùng.

**18.6 Vì sao không ảnh hưởng code / pipeline:** `match11` = hàm chấm mới (thêm vào `stage0_e2e` khi code, ghép một–nhiều giữ nguyên) · VALID_SELECTION = danh sách ảnh trong config EXP, tách bằng `group_id` có sẵn trong manifest · heatmap diagnostic đọc tệp bản đồ đã lưu · không đụng GT3 / sổ pipeline.

## 19. Kế hoạch hiệu lực sau tranh luận (QĐ 133–142) — gom để viết FID-018 v1.3
*Bảng này thay §5 (v0.4). Mọi số chi phí V3; GPU chạy tuần tự (8 GB).*

**19.1 Luật đo chung (mọi EXP):**

| Luật | QĐ |
|---|---|
| Ba mức thước: **VALID_SELECTION** (ảnh `train_fit` vẽ hết, tách `group_id`, = valid RF-DETR) chọn **mọi** cấu hình · **DEV_DIAGNOSTIC** = GT3 v1.3, chấm cấu hình khoá **một lần** · **FINAL_HOLDOUT** = D5 (hoãn → kết quả ghi DEVELOPMENT) | 142 |
| Số chính định vị = **ghép tâm 1–1**; một–nhiều = coverage; IoU 0,3 / 0,5 1–1 (E10) báo kèm; **đường R theo số nháp / ảnh 1…10** + FP / ảnh; R theo bề rộng / dài / lớp | 135 · 142 |
| Box chấm **1 lớp** mọi nguồn; tên = Class Card + ảnh mẫu; tên GPT / RF-DETR chỉ là ứng viên | 134 |
| Mọi prompt GPT / Qwen có câu **chỉ xét cáp** + câu **loại trừ bóng / phản quang** (test chặn) | 134 |
| N2 = **top 5** cố định (top 3 báo kèm) | 133 |
| Ba cổng: **A** tìm vùng · **B** annotation trọn bộ · **C** công người; ngưỡng theo biến thiên trên VALID_SELECTION | 142 |
| Không loại mold khỏi số chính; định nghĩa "một vết" khoá trước + thước theo vùng cho mold (chẩn đoán) | 142 |

**19.2 Thí nghiệm:**

| EXP | Nhánh / bước | Chọn trên | Điều kiện / luật dừng | Chi phí |
|---|---|---|---|---|
| **EXP-054 GPT** | **B1** T4-P1 (P1 từng chữ, ~4 đoạn cáp) vs P1 cả dải → **B2** trên cách cắt thắng: P0 · **P0−MR** · P1 · **P1−NW** (2 × 2) + **P1.v2** · **P-Andy** (cả dải) → **B3** R3 nhóm lớp **chỉ khi** nhánh tốt nhất mold ≤ 5 / 82 | VALID_SELECTION | B1 thắng = R @ 5 / 10 tăng rõ, P 1–1 ≥ 0,5 · vượt 5 USD → dừng, báo Andy | ~3,5–4,5 USD (+ R3 nếu mở) |
| **EXP-054 Qwen** | `M` vs **`M2`** / **`N2`** trên cùng đề xuất + box RF-DETR / GPT; AUROC + độ nhạy / đặc hiệu | VALID_SELECTION | không tăng F1 1–1 / không giảm nháp phải duyệt → dừng nhánh Qwen | GPU, 0 USD |
| **EXP-055 kho sạch** | **bước 0** heatmap diagnostic (bản đồ đã lưu) → kho **B1-vùng đủ** vs **B1-vùng khác video GT3**; Qwen `M` | VALID_SELECTION (ảnh valid không dựng kho) | bước `bank` đếm ảnh trước · thua → bản đồ chỉ giữ cho khách chưa có nhãn | GPU ~2–4 giờ, 0 USD |
| **EXP-056 RF-DETR** | 2 × 2 {1 lớp, nhiều lớp} × {cả ảnh 512, ô dải cáp} · đường học 50 / 100 % · R2 vết mảnh / R3 hard negative có điều kiện | valid 20 % theo `group_id` | không `promote`; luật đọc đường học (QĐ 141 R6) | GPU ~1–2 giờ, 0 USD |
| **Gọi tên R8** | crop / K / C / small–base bằng kiểm chéo `group_id` trên ảnh mẫu + top-3 gợi ý | ảnh mẫu (không GT3) | — | 0 USD |
| **SAM 3 R7** | M0 vs M2 cùng box | task 43 | chỉ khi M0 kém rõ | GPU |
| **Alias R9** | scrape / scraping → `long_scratch` (ontology v1.6) | — | — | 0 |

**19.3 Sau ba EXP:** gộp **N4** = RF-DETR ∪ GPT ∪ bản đồ (+ Qwen `M2` kiểm lần hai) → **micro-pilot 6 ảnh** (3 D + 3 M, Andy ~20–30 phút) ngay khi có nguồn cải thiện đầu tiên → ô 5 thời điểm A → lô M0 30 ảnh. **Duyệt gộp một lần** bộ README EXP-054 / 055 / 056.

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| **v0.15** | 2026-10-25 | **APPROVED** — Andy #1825 "kiểm tra lại cập nhật lại báo cáo trước khi viết fid": rà toàn văn → **7 chỗ cũ mâu thuẫn QĐ 133–142** được ghi chú sửa (không xoá chữ cũ): §0 kế hoạch 3 đợt · §5 bảng v0.4 (EXP-057 bỏ, "trên GT3" → VALID_SELECTION) · §7.5 chọn bản trên GT3 · §8.4 top 3 · §11.4 ghép tâm / mốc N3 · §14.2 tiêu chí bước 1 · §16.3 EXP-055 · thêm **§19 kế hoạch hiệu lực** (luật đo chung + bảng EXP) · số §18.1 đối chiếu lại `match11.json` khớp |
| **v0.14** | 2026-10-25 | **APPROVED** — Andy #1822 tư vấn GPT · #1823 · #1824 "đồng ý 1-3 và giữ andy" (QĐ 142): thêm **§18** — CONS-043 (19 ý) · **ghép tâm 1–1 số chính** (V0 [match11.py](match11.py): P N3 0,80 → 0,56) · **ba mức thước** (VALID_SELECTION chọn mọi cấu hình — sửa QĐ 137 / 138 đang chọn trên GT3) · nhận 7 ý · tiền VALID_SELECTION · micro-pilot 6 ảnh · duyệt gộp README · giữ P-Andy |
| **v0.13** | 2026-10-25 | **APPROVED** — Claude #1818 R6–R9 · Andy #1819 "đồng ý" (QĐ 141): thêm **§17** — R6 luật đọc đường học · R7 chờ task 43 · R8 kiểm chéo ảnh mẫu + top-3 gợi ý · R9 alias ontology v1.6 · **đóng danh sách tranh luận CT-076** → FID-018 v1.3 |
| **v0.12** | 2026-10-25 | **APPROVED** — Claude #1815 câu 11 R5 · Andy #1816 "đồng ý" (QĐ 140): thêm **§16** — EXP-055 top 5 + ngân sách · 2 kho (đủ / khác video GT3) tách rò · Qwen `M` · bóng không tăng · song song · thua → bản đồ giữ cho khách chưa có nhãn |
| **v0.11** | 2026-10-25 | **APPROVED** — Claude #1813 câu 10 R3 · Andy #1814 "đồng ý ghi báo cáo và tiếp" (QĐ 139): thêm **§15** — R3 hỏi theo nhóm = bước 3 có điều kiện EXP-054 (mở khi nhánh tốt nhất vẫn mold ≤ 5 / 82); FID-018 §2 sửa khi lên v1.3 |
| **v0.10** | 2026-10-25 | **APPROVED** — Andy #1810 câu 9 "GPT theo đoạn cáp … trần cứng … làm trước prompt" · #1811 nới top 3 · #1812 "đồng ý ghi báo cáo. và làm tiếp" (QĐ 138, sửa QĐ 135): thêm **§14** — V0 trần mềm ([gpt_cap.py](gpt_cap.py)) · EXP-054 bước 1 T4-P1 so P1 cache → bước 2 2 × 2 trên cách cắt thắng (xấu nhất ~2,4 USD) · RF-DETR song song · §5 / §11.3 sửa theo |
| **v0.9** | 2026-10-25 | **APPROVED** — Andy #1807 câu 8 "may need repair … implicit filtering … mold deposit" · #1808 "ok" (QĐ 137): thêm **§13** — số V0 theo lớp P0 / P1 · nhánh **P0−MR** → GPT EXP-054 2 × 2 (P0 · P0−MR · P1 · P1−NW) + P-Andy / P1.v2, 96 lượt ≈ 0,6 USD · §7.5 thêm dòng P0−MR |
| **v0.8** | 2026-10-25 | **APPROVED** — Andy #1803 câu 7 · #1804 "Natural wear … đáng thử nhất đối với GPT" · #1805 "bổ sung vào báo cáo" · #1806 "câu 7 đồng ý claude" (QĐ 136): thêm **§12** — Qwen giữ `M2` + `N2` + AUROC trên box RF-DETR / GPT + test chặn · GPT nhánh tách riêng **P1−NW** đầu EXP-054 (V0: câu mâu thuẫn `domain`; P0 không có câu vẫn mold 1 / 82) · §7.5 thêm dòng P1−NW |
| **v0.7** | 2026-10-25 | **APPROVED** — Andy #1801 câu 6 · #1802 "ghi vào báo cáo" (QĐ 135): thêm **§11** — RF-DETR EXP-051 train 512 px cả ảnh (vết 13 px → ~3,5 px, V0) · thứ tự 1 RF-DETR ô dải cáp (2 × 2) · 2 kho sạch · 3 prompt · 4 GPT theo đoạn có điều kiện · so ở ngân sách 5 / 10 box / ảnh, box 1 lớp, chọn trên valid, N4 · §5 đợt 2 lên song song đợt 1 |
| **v0.6** | 2026-10-25 | **APPROVED** — Andy #1799 câu 5 · #1800 "ghi vào báo cáo" (QĐ 134): thêm **§10** · §4.1 bỏ dòng "Only consider the cable itself" → **§4.2 phải giữ** (+ dòng "tìm vùng trước, gọi tên sau") · R3 / ví dụ lớp chỉ để tăng recall, nhãn nhóm không làm tên · test chặn prompt mất câu · EXP-054 báo box ngoài thân cáp |
| **v0.5** | 2026-10-25 | **APPROVED** — Andy #1797 câu 4 "Top 3 proposal / ảnh" · #1798 "đồng ý ghi vào báo cáo qua câu tiếp" (QĐ 133): thêm **§9** — đo V0 top 3 / 5 / 7 / hết trên dữ liệu đã lưu ([topk_sweep.py](topk_sweep.py)), bản đồ ≤ 6 đề xuất / ảnh, N3 R 0,23 → 0,26, KTC chồng · **k = 5 cố định** + k = 3 báo kèm |
| **v0.4** | 2026-10-25 | **APPROVED** — Andy #1792 "tất cả tổng hợp và đề xuất trên đồng ý đưa vào báo cáo ngay. và tiếp tục" (QĐ 132): §6 đánh dấu đã duyệt cả 5 · Pilot → CONS-042 · nội dung = v0.3 |
| v0.3 | 2026-10-25 | Andy #1791 "câu 3 prompt Qwen 'structural defect'": thêm **§8** — kiểm bằng điểm Qwen đã lưu (V0): mold / deposit / discoloration phân vị 0,54–0,57 < crushed 0,71 / welded 0,93 (bias nhẹ, không loại hẳn) · **bản đồ chỉ đề xuất 3 / 82 mold, 5 / 46 deposit trước Qwen → nguyên nhân chính ở bản đồ, R1 phải đi cùng R5** · "structural" đang giữ bóng thấp (0,23) → câu mới phải giữ loại trừ bóng · câu `M2` (lõi câu Andy + ví dụ + loại trừ bóng) · cách đo GPU 0 USD. Chưa chạy |
| v0.2 | 2026-10-25 | Andy #1790 "ghi note và báo cáo trước khi thực hiện … câu 2 'may need repair'": thêm **§7 R2 chi tiết** — vì sao đáng nghi · đánh giá câu Andy · bản Claude P1.v2 (4 ý sửa 4 lỗi đã đo, ví dụ lớp lấy từ Class Card) · câu Qwen `M2` · đo A / B (P-Andy vs P1.v2, 48 lượt) · vì sao không ảnh hưởng · rủi ro. Chưa chạy |
| v0.1 | 2026-10-25 | Bản đầu (Andy #1789): §1 vì sao GPT ~2 box / ảnh (V0: 1 / 3 ảnh 0 box, token không bị cắt, lọc sau không đáng kể) · §2 phản biện P1–P9 · §3 bảng gỡ R1–R9 (ở đâu · gỡ thế nào · vì sao · vì sao không ảnh hưởng · rủi ro) · §4 không gỡ + lý do · §5 kế hoạch 4 đợt · §6 cần quyết |
