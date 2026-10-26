# LVL-RPT-031 — Đề xuất gỡ / nới ràng buộc Stage 0 (FID-018) có kế hoạch, không làm hỏng code và pipeline LineVue
ID: LVL-RPT-031 | Version: v0.4 | Status: APPROVED | Date: 2026-10-25
Truy vết: SRS-CS-001…010 · SRS-P1-001…006 · [LVL-EXP-053 v0.4](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) §9–§12 (kết quả lần A, bảng giới hạn §10, phương án §11) · [FID-018 v1.2](../../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) · QĐ 109 / 112 / 113 / 117 / 118 / 120 / 128–131 · CA-051 / CA-058 · nhận xét Pilot [LVL-CONS-042](../../consultations/LVL-CONS-042_20261025_PILOT_NHAN_XET_EXP053.md) · **QĐ 132 duyệt** · Andy #1786–#1792
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (quyết định gỡ ràng buộc nào) | Số: **V0** = đo / đọc trong repo (EXP-053 `results/`, `runs/LVL-EXP-053/`, code) · **V3** = giả thuyết chưa thử

## Tệp
- [LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.4.docx](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.4.docx) — bản Word **đã duyệt** (sinh từ README bằng [make_report.py](make_report.py)) · bản cũ [v0.3](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.3.docx) · [v0.2](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.2.docx) · [v0.1](LVL-RPT-031_DE_XUAT_GO_RANG_BUOC_v0.1.docx)
- Hình dùng lại của EXP-053 (không chép số — AIMS E9): [phễu Stage 0](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/figs/fig5_pheu_stage0.png) · [trần coverage](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/figs/fig3_tran_coverage.png)

## 0. Tóm tắt
- EXP-053 lần A (V0): nguồn tốt nhất N3 chỉ chạm **23 %** vết (33 % nếu bỏ mold); gọi tên trên box đúng chỗ đã hơn đoán rõ (logistic top-1 0,48). **Nút thắt = proposal coverage.**
- Rà 30+ ràng buộc (EXP-053 §10): **9 nên gỡ / nới** (ảnh hưởng thẳng khả năng model) · **6 không phải giới hạn thật** (đã kiểm) · **7 phải giữ** (bỏ chỉ làm số đẹp giả hoặc vi phạm pháp lý).
- Mọi việc gỡ / nới làm theo **một nguyên tắc**: *cấu hình mới = phiên bản mới + EXP mới* → kết quả cũ (EXP-053, GT3 v1.3, sổ pipeline) **không bị ghi đè**, code chính chỉ **thêm tham số có mặc định giữ hành vi cũ**, test cũ vẫn chạy.
- Kế hoạch 3 đợt (§5): đợt 1 rẻ, không đụng code lõi (prompt v1.6 + alias + kho sạch) · đợt 2 RF-DETR nhiều lớp · đợt 3 GPT theo đoạn cáp + SAM 3 M2.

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
**4.1 Không phải giới hạn thật (đã kiểm, V0):** khung cắt dải cáp (0 / 254 vết ngoài khung) · lọc "cả cáp" + NMS (bỏ 1 box / nhánh) · "Only consider the cable itself" (deposit trên cáp vẫn được xét; tránh báo nhầm bu-lông) · Qwen NF4 (fp16 chỉ +0,03 — EXP-041) · N0 Qwen tự tìm (F1 0,194 — giữ hoãn) · trần token / 5 USD (dùng 110 nghìn / 250 nghìn).

**4.2 Phải giữ — bỏ chỉ làm số đẹp giả hoặc vi phạm:**

| Luật | Vì sao giữ |
|---|---|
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

Không đụng trong cả kế hoạch: code lõi `stage0_e2e.py` / `decide.py` / `gpt_region.py` (chỉ thêm tham số) · GT3 v1.3 · sổ pipeline LineVue · EXP-053 (sau lần B → DONE, đóng băng).

## 6. Andy cần quyết — **ĐÃ DUYỆT CẢ 5 (QĐ 132, Andy #1792)**
1. ✅ Duyệt danh sách gỡ R1–R9.
2. ✅ Thứ tự đợt 1a + 1b song song → 2 → 3 → 4.
3. ✅ Sửa FID-018 lên v1.3 cho R3 (mở hỏi theo nhóm) + R6 (Stage 2 trước lô M0).
4. ✅ Tiền: đợt 1a ~1–1,5 USD, đợt 3 ~2–4 USD — trong trần 5 USD (#1772).
5. ✅ Chép nhận xét Pilot thành [CONS-042](../../consultations/LVL-CONS-042_20261025_PILOT_NHAN_XET_EXP053.md).

Mỗi đợt vẫn: README EXP → Andy duyệt → chạy → chấm GT3 một lần (QĐ 132).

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

**7.5 Cách đo (trong EXP-054 — README viết sau khi Andy duyệt):** cùng 24 ảnh GT3 v1.3, cùng `stage0_e2e`, không dò trên GT3:

| Nhánh | Prompt | Lượt mới |
|---|---|---|
| P0 (mốc) | S2.v1 A-box hiện nay | 0 (cache EXP-053) |
| P1 (mốc) | Class Card v1.5 hiện nay | 0 (cache EXP-053) |
| **P-Andy** | câu Andy + cùng câu chỉ xét cáp / loại trừ bóng / định dạng | 24 |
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

**8.4 Cách đo (gộp trong EXP-054, chỉ GPU, 0 USD):** chạy lại Qwen câu `M` (đã có) vs `M2` trên **cùng 118 đề xuất** bản đồ + box nháp GPT / RF-DETR khi có → so (a) phân vị điểm theo lớp (mold / deposit / discoloration phải lên, bóng / không vết phải giữ thấp) · (b) AUROC xếp hạng vùng có vết vs không · (c) R / P N2 top 3 trên GT3. **Kỳ vọng thực tế (V3):** với N2 hiện nay lợi nhỏ (trần bản đồ 3 / 82 mold); lợi lớn khi Qwen làm **bộ kiểm tra thứ hai** cho box GPT / RF-DETR (đúng vai trò QĐ 109) và khi kho bản đồ đã sạch (R5).

**8.5 Vì sao không ảnh hưởng code / pipeline:** thêm khoá `Q0_PROMPTS["M2"]`, khoá `M` giữ nguyên → EXP-041 / 044 / 048 / 053 tái lập được; N2 của EXP-053 vẫn đọc tệp điểm cũ; điểm `M2` ghi tệp mới `runs/LVL-EXP-054/qwen_m2.jsonl`.

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| **v0.4** | 2026-10-25 | **APPROVED** — Andy #1792 "tất cả tổng hợp và đề xuất trên đồng ý đưa vào báo cáo ngay. và tiếp tục" (QĐ 132): §6 đánh dấu đã duyệt cả 5 · Pilot → CONS-042 · nội dung = v0.3 |
| v0.3 | 2026-10-25 | Andy #1791 "câu 3 prompt Qwen 'structural defect'": thêm **§8** — kiểm bằng điểm Qwen đã lưu (V0): mold / deposit / discoloration phân vị 0,54–0,57 < crushed 0,71 / welded 0,93 (bias nhẹ, không loại hẳn) · **bản đồ chỉ đề xuất 3 / 82 mold, 5 / 46 deposit trước Qwen → nguyên nhân chính ở bản đồ, R1 phải đi cùng R5** · "structural" đang giữ bóng thấp (0,23) → câu mới phải giữ loại trừ bóng · câu `M2` (lõi câu Andy + ví dụ + loại trừ bóng) · cách đo GPU 0 USD. Chưa chạy |
| v0.2 | 2026-10-25 | Andy #1790 "ghi note và báo cáo trước khi thực hiện … câu 2 'may need repair'": thêm **§7 R2 chi tiết** — vì sao đáng nghi · đánh giá câu Andy · bản Claude P1.v2 (4 ý sửa 4 lỗi đã đo, ví dụ lớp lấy từ Class Card) · câu Qwen `M2` · đo A / B (P-Andy vs P1.v2, 48 lượt) · vì sao không ảnh hưởng · rủi ro. Chưa chạy |
| v0.1 | 2026-10-25 | Bản đầu (Andy #1789): §1 vì sao GPT ~2 box / ảnh (V0: 1 / 3 ảnh 0 box, token không bị cắt, lọc sau không đáng kể) · §2 phản biện P1–P9 · §3 bảng gỡ R1–R9 (ở đâu · gỡ thế nào · vì sao · vì sao không ảnh hưởng · rủi ro) · §4 không gỡ + lý do · §5 kế hoạch 4 đợt · §6 cần quyết |
