# LVL-RPT-032 — Báo cáo toàn quá trình thử nghiệm Stage 0 → vòng 2 (cứu proposal): dữ liệu, thước đo, kết quả, phân tích và đề xuất có chứng cứ
ID: LVL-RPT-032 | Version: v0.1 | Status: DRAFT | Date: 2026-10-26
Truy vết: SRS-CS-001…010 · SRS-P1-004 / 006 · SRS-ST2-001 · [FID-018 v1.4](../../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4 · QĐ 128–144 · [LVL-EXP-053](../../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) · [LVL-EXP-055](../../../../experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/README.md) · [LVL-EXP-056](../../../../experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) · [LVL-RPT-031](../LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) · [CONS-043](../../consultations/LVL-CONS-043_20261025_GPT_TU_VAN_TONG_HOP_SAU_EXP053.md) / [CONS-044](../../consultations/LVL-CONS-044_20261025_GPT_CROSSCHECK_FID018_V13.md) · Andy #1842
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (quyết bước tiếp) và nhóm kỹ thuật | Số: **V0** = đọc / chạy trong repo (`results/`, `runs/`) · **V3** = giả thuyết chưa thử · mọi hình sinh lại bằng [make_figs.py](make_figs.py) chỉ từ tệp đã lưu (không gọi model / API)

## Tệp
- [LVL-RPT-032_BAO_CAO_THU_NGHIEM_VONG2_v0.1.docx](LVL-RPT-032_BAO_CAO_THU_NGHIEM_VONG2_v0.1.docx) — bản Word (sinh từ README bằng [make_report.py](make_report.py))
- [make_figs.py](make_figs.py) → `figs/fig1…fig11` · [results/sensitivity_box_ca_dai.json](results/sensitivity_box_ca_dai.json) (phân tích độ nhạy §6.6)
- Bảng màu: dataviz reference categorical (#2a78d6 · #eb6834 · #1baf7a · #eda100) — validator light **ALL PASS**; tương phản aqua / vàng < 3:1 → mọi cột có số ghi trực tiếp + bảng số trong bài.

## 0. Tóm tắt
- **Câu hỏi:** Stage 0 (mô hình tự đề xuất vùng lỗi cho người sửa) có đủ tốt để tiết kiệm công gán nhãn LineVue không, và nếu chưa thì nút thắt ở đâu, sửa thế nào.
- **Lần A (EXP-053, GT3 24 ảnh):** nguồn tốt nhất (GPT + bản đồ) chỉ chạm **22 %** vết (ghép tâm 1–1), **mold 1 / 82** ở mọi nguồn → nút thắt = **proposal coverage**, không phải gọi tên.
- **Phân tích nguyên nhân (0 USD, dữ liệu đã lưu):** GPT có **trần mềm** (~2 box / ảnh bất kể số vết) · bản đồ bất thường **không phân biệt mold / deposit** với cáp lành (AUROC 0,48–0,60) · RF-DETR cũ train cả ảnh 512 px làm vết 13 px còn ~3,5 px · ghép một–nhiều **phóng đại precision** 0,16–0,24.
- **Vòng 2 — EXP-056 RF-DETR 2 × 2 (VALID tách video, 15 ảnh / 172 vết):** cắt **ô dải cáp ở độ phân giải gốc** đưa R@10 từ **0,08 → 0,49** (1 lớp) và **0,39 → 0,52** (6 lớp); nhánh tốt nhất **R1-tile: R@10 0,52 · P 0,60 · F1 0,56**, mold **0,57**, vết ≤ 13 px **0,53** — qua mốc M2, gần mục tiêu nghiên cứu (0,55 / 0,60).
- **Độ tin cậy (đọc kèm):** low-data pilot (45 ảnh train) · VALID 3 video (1 video chỉ 1 ảnh) · checkpoint chọn trên VALID · **11–15 % box của nhánh ô rộng gần cả dải** — bỏ chúng R1-tile còn **R 0,44 / F1 0,50** (vẫn hơn rõ mọi nguồn cũ) · chưa so với N3 trên cùng VALID · chưa đo công người.
- **Đề xuất chính (§8):** (1) chọn **RF-DETR ô dải cáp** làm nguồn proposal chính của LineVue, **thêm luật lọc box "cả dải" ghi trước** · (2) **làm task 44 ngay** rồi train lại (chính thức) · (3) chấm bằng **checkpoint cuối** + **GT3 một lần** · (4) chạy **EXP-054 B1** (~0,45 USD) để có mốc N3 trên VALID · (5) **micro-pilot công người** ngay sau khi khoá nhánh · (6) giảm ưu tiên bản đồ bất thường cho LineVue (giữ cho khách chưa có nhãn).

## 1. Câu hỏi và cách trả lời
| # | Câu hỏi | Thí nghiệm | Thước |
|---|---|---|---|
| Q1 | Stage 0 hiện nay (GPT / bản đồ / Qwen) tìm được bao nhiêu vết? | EXP-053 lần A | GT3 v1.3 |
| Q2 | Vì sao tìm ít? (prompt? số box? bản đồ? độ phân giải?) | RPT-031 phân tích lại · EXP-055 bước 0 | GT3 (chẩn đoán) |
| Q3 | Detector học trực tiếp nhãn Andy có tốt hơn không, nhờ yếu tố nào? | EXP-056 2 × 2 + đường học | VALID tách video |
| Q4 | Bước tiếp nào có bằng chứng tốt nhất? | tổng hợp §6–§8 | — |

## 2. Dữ liệu — ảnh nào vào bước nào
![Luồng dữ liệu vòng 1 → vòng 2](figs/fig1_luong_du_lieu.png)

| Kho | Ảnh | Vai trò | Nhãn | Dùng ở |
|---|---|---|---|---|
| **GT3 v1.3** (task 38 / 40) | 24 ảnh khách (14 anomaly + 10 good) | `gold_dev` (thước) | 262 box = 254 vết + 7 shadow + 1 unsure · ontology v1.5 · đóng băng sha `d4150b19…` | EXP-053 chấm · RPT-031 / EXP-055 **chẩn đoán** · vòng 2: chấm cấu hình đã khoá **một lần** |
| **Lô tăng mẫu** (task 41 / 42) | 60 ảnh | `train_fit` | 459 box, vẽ 25/10 theo v1.5 → **đầy đủ** | manifest VALID: **VALID 15 ảnh / 3 video / 172 vết** · **train 45 ảnh / 10 video / 266 vết** |
| **Ảnh mẫu cũ** (task 35 + 39) | 53 ảnh | `train_fit` | 220 box, vẽ 24/10 **trước khi có lớp mold** → thiếu mold / discoloration / shadow | chỉ làm ảnh mẫu gọi tên · **CVAT task 44** rà lại (chờ Andy) |
| Kho B0 | thư mục "good" khách | `train_fit` | không nhãn (82–88 % có vết — EXP-046) | kho "bình thường" của bản đồ S4 |

**Luật bảo vệ (đã kiểm bằng code + test):** GT3 không train / không ảnh mẫu / không chọn cấu hình · train ↔ VALID **không chung video** (`valid_selection.py`, sha `52f1a1e1…`; 112 ảnh mẫu chỉ có 15 video nhưng 106 `group_id` → tách `group_id` ≈ tách ảnh, nên đổi sang tách video — CONS-044) · ảnh thiếu nhãn không vào VALID / train / kho · 0 cặp gần trùng dHash VALID ↔ train.

## 3. Thước đo
| Thước | Định nghĩa | Vai trò |
|---|---|---|
| **Ghép tâm 1–1** (số chính vòng 2, QĐ 142) | cặp tối đa nháp ↔ vết, cạnh = tâm nháp trong box vết hoặc tâm vết trong nháp (CA-051); mỗi nháp ≤ 1 vết | P / R / F1 chính |
| **R@K / F1@K** (QĐ 135 / 143) | nháp xếp hạng, cắt K = 10 / ảnh **sau** khi gộp trùng | số mục tiêu: **R@10 ≥ 0,55 · F1@10 ≥ 0,60** (mục tiêu nghiên cứu, không phải cổng) |
| Ghép một–nhiều (coverage) | nháp chạm ≥ 1 vết / vết được ≥ 1 nháp chạm | chẩn đoán (phóng đại P) |
| **E10** (AIMS §13.1) | P / R / F1 @ IoU 0,5, ghép 1–1 | chuẩn chung — rất thấp với box mảnh DEC-001 (cạnh ngắn 13–22 px) |
| **Luật 2b** (QĐ 143) | ứng viên `PROVISIONAL_WINNER` khi ΔR@10 ≥ +0,05 · cùng chiều ≥ 2 / 3 video · P ≥ 0,5 · FP / ảnh ≤ 1,5 × mốc | sàng lọc kỹ thuật, không phải ý nghĩa thống kê |
| KTC 95 % | bootstrap **theo video** (đơn vị độc lập) | 3 video → không ổn định, chỉ mô tả |
| `NOT_EVALUABLE` | lớp < 10 vết trên tập chấm | không báo R = 0 |

## 4. Vòng 1 — EXP-053 lần A (GT3 v1.3, 25/10)
![EXP-053: precision một–nhiều vs 1–1 và recall](figs/fig2_exp053_gt3.png)

| Nguồn | E10 P / R / F1 @ IoU 0,5 | **Ghép tâm 1–1** P / R / F1 | Một–nhiều P / R |
|---|---|---|---|
| GPT P0 (câu mở, "may need repair") | 0,40 / 0,07 / 0,11 | 0,84 / 0,14 / 0,24 | 1,00 / 0,15 |
| GPT P1 (Class Card, "Natural wear … NOT defects") | 0,35 / 0,07 / 0,12 | 0,80 / 0,16 / 0,27 | 1,00 / 0,18 |
| Bản đồ N2 (S4 + S5 + Qwen, top 3) | 0,05 / 0,01 / 0,02 | 0,50 / 0,13 / 0,21 | 0,70 / 0,14 |
| **N3 = P1 ∪ N2** | 0,18 / 0,07 / 0,10 | **0,56 / 0,22 / 0,32** | 0,80 / 0,23 |

Recall theo lớp (một–nhiều): **mold 1 / 82 mọi nguồn** · deposit 0–0,11 · crushed 0,24–0,33 · long_scratch 0,16–0,43. Gọi tên trên box Andy (ảnh mẫu A-mới 112 ảnh): logistic top-1 **0,48** / top-3 **0,80**, kNN top-3 **0,83** (xáo nhãn 0,19, đoán lớp đông 0,32). **Đúng chỗ + đúng tên: 8 %** (20 / 254). Ô 5 máy: `TECH_INCONCLUSIVE`; Andy: "quá yếu, chưa good enough" (#1782).

**Kết luận vòng 1:** gọi tên đã hơn đoán rõ; **77 % vết mất ở bước tìm vùng** → mọi cải tiến phải nhắm proposal coverage.

## 5. Phân tích nguyên nhân (0 USD — chấm lại dữ liệu đã lưu)
### 5.1 GPT có trần mềm
![GPT trả ~2 box / ảnh bất kể số vết](figs/fig3_gpt_tran_mem.png)

GPT trả được tới 8–11 box / ảnh (không bị cắt bởi token / định dạng) nhưng số box **gần như không theo số vết** (tương quan 0,23 / 0,30); ảnh ≥ 12 vết vẫn 1,8–2,5 box; 8–10 / 24 ảnh trả **0 box** (RPT-031 §14, `gpt_cap.py`). Hai prompt đều có câu **lọc ngầm** ("may need repair" / "Natural wear … NOT defects") và cả hai gần như mất mold / deposit (RPT-031 §12–§13). → EXP-054: chia đoạn trước, rồi 2 × 2 tách từng câu lọc (P0 → P0−MR, P1 → P1−NW: **đúng 1 đoạn chữ khác**, `results/prompt_diff.md`).

### 5.2 Bản đồ bất thường không thấy mold / deposit
![AUROC heatmap theo lớp](figs/fig4_heatmap_auroc.png)

| Lớp | S4 PatchCore (kho B0) | S5 AnomalyCLIP |
|---|---|---|
| mold (74 box) | 0,60 | 0,57 |
| deposit (39) | 0,56 | 0,48 |
| crushed (63) | 0,55 | 0,74 |
| long_scratch (39) | 0,72 | 0,73 |
| bóng vs lành | 0,46 | 0,50 |

Bản đồ đề xuất chỉ chạm 3 / 82 mold trước cả Qwen (RPT-031 §8); top 3 → 5 chỉ tăng R N3 0,23 → 0,26 (§9). → Kho "bình thường" bẩn là một nguyên nhân (S4), nhưng S5 không cần kho cũng yếu với mold → **bản đồ không phải đường chính cho LineVue**.

### 5.3 RF-DETR cũ "không nhìn thấy" vết
EXP-051 train `resolution` 512 trên **cả ảnh 1920 × 1080** → thu ~3,75 lần → vết 13 px còn ~3,5 px; GT3 F1 @ IoU 0,3 chỉ 0,03 (V0, RPT-031 §11). Giả thuyết vòng 2: **cắt ô dải cáp ở độ phân giải gốc** cho model thấy vết mảnh.

### 5.4 Precision cũ bị phóng đại
Ghép một–nhiều cho GPT P = 1,00; ghép 1–1 còn 0,80–0,84; N3 0,80 → 0,56 (fig 2). → từ vòng 2 số chính là **ghép tâm 1–1** (QĐ 142).

## 6. Vòng 2 — EXP-056 RF-DETR 2 × 2 (VALID, low-data pilot)
**Thiết kế (khoá trước, README EXP-056 v0.2 APPROVED — QĐ 144):** RF-DETR Small, trọng số công khai, 15 epoch · batch 2 · accum 8 · lr 1e-4 · seed 0 (công thức EXP-051, không dò) · {1 lớp `defect`, 6 lớp} × {cả ảnh 512, **ô vuông 512 px ở độ phân giải gốc dọc khung cáp, chồng 10 %**} · nhánh nhiều lớp lặp ảnh lớp < 30 box · dự đoán ô → quy ảnh gốc → NMS 0,5 → xếp điểm → top 10 · preflight **đạt 5 / 5** (train ↔ VALID không chung video, nhãn đầy đủ, đủ khung cáp — 22 khung dựng mới bằng EXP-054 `cable`).

### 6.1 Kết quả chính
![RF-DETR 2 × 2 trên VALID](figs/fig5_rfdetr_2x2.png)

| Nhánh | Train (giây · VRAM) | **R@10** [KTC video] | **P** | **F1@10** | R@5 | FP / ảnh | R mold (60) | R ≤ 13 px (55) | Luật 2b vs R0-full |
|---|---|---|---|---|---|---|---|---|---|
| R0-full (1 lớp · cả ảnh) | 344 · 4,6 GB | 0,08 [0,02; 0,44] | 0,09 | 0,09 | 0,04 | 9,1 | 0,12 | 0,04 | mốc |
| R1-full (6 lớp · cả ảnh) | 358 | 0,39 [0,38; 0,44] | 0,45 | 0,42 | 0,24 | 5,5 | 0,37 | 0,36 | `INCONCLUSIVE` (P < 0,5; 2 / 3) |
| R0-tile (1 lớp · ô) | 545 · 4,6 GB | 0,49 [0,45; 0,67] | 0,56 | 0,52 | 0,30 | 4,4 | 0,45 | 0,42 | `PROVISIONAL_WINNER` (3 / 3) |
| **R1-tile (6 lớp · ô)** | 753 | **0,52** [0,51; 0,67] | **0,60** | **0,56** | 0,33 | **4,0** | **0,57** | **0,53** | `PROVISIONAL_WINNER` (3 / 3) |

R1-tile vs R0-tile: ΔR@10 +0,035 (KTC −0,02; 0,07), 1 / 3 video → `INCONCLUSIVE`.

### 6.2 Recall theo số nháp
![R@1…10](figs/fig6_recall_theo_k.png)

Nhánh ô tăng đều đến K = 10, chưa bão hoà → ngân sách 10 nháp / ảnh vẫn còn thêm vết (cổng C sẽ cân lại với thời gian duyệt).

### 6.3 Theo lớp và bề rộng vết
![Recall theo lớp và bề rộng](figs/fig7_lop_be_rong.png)

R1-tile: long_scratch 0,62 · **mold 0,57** · crushed 0,44 · deposit 0,40 (10 vết — mô tả) · discoloration `NOT_EVALUABLE` (1 vết). Theo bề rộng: ≤ 13 px **0,53** · 13–19 px 0,49 · > 19 px 0,54 — vết mảnh không còn bị bỏ (R0-full: 0,04).

### 6.4 Theo video và đường học
![Theo video · đường học](figs/fig8_video_duong_hoc.png)

- Hai nhánh ô tốt hơn mốc ở **cả 3 video** — nhưng **inspection_22 chỉ có 1 ảnh** (9 vết) → "3 / 3" thực chất dựa nhiều vào 2 video (5 + 9 ảnh).
- Đường học R1-tile: 50 % video (24 ảnh) R@10 **0,50** → 100 % (45 ảnh) **0,52** (Δ +0,023, KTC −0,02 – 0,11) → "ngang" theo luật đọc; ở cỡ dữ liệu này **không** kết luận bão hoà (GPT r5).

### 6.5 val mAP50 — vì sao không dùng để chọn
![val mAP50 theo epoch](figs/fig9_val_map50.png)

val mAP50 khi train ≤ 0,14 (R0-tile) và ≤ 0,05 (R1-tile) trong khi R ghép tâm 0,49–0,52: mAP đòi IoU chặt + đúng lớp, không hợp box mảnh DEC-001 (CA-051) → chỉ dùng chẩn đoán quá trình train.

### 6.6 Phân tích độ nhạy — box rộng gần cả dải cáp (chọn SAU khi xem → chỉ mô tả)
![Độ nhạy box cả dải](figs/fig11_do_nhay_box_ca_dai.png)

| Nhánh | box cạnh ngắn ≥ 0,8 bề rộng dải | R@10 gốc → bỏ | P gốc → bỏ | F1 gốc → bỏ |
|---|---|---|---|---|
| R0-full | 22 / 150 | 0,08 → 0,08 | 0,09 → 0,10 | 0,09 → 0,09 |
| R1-full | 2 / 150 | 0,39 → 0,38 | 0,45 → 0,45 | 0,42 → 0,41 |
| R0-tile | 23 / 150 | 0,49 → **0,37** | 0,56 → 0,50 | 0,52 → 0,43 |
| R1-tile | 17 / 150 | 0,52 → **0,44** | 0,60 → 0,57 | 0,56 → **0,50** |

Không box Andy nào rộng quá **0,51** bề rộng dải (trung vị 0,05). Nhánh ô sinh **box bằng cả ô 512 px** (thấy rõ ở fig 10) — một phần lợi của ô đến từ các box này "bắt" tâm một vết. **Sau khi bỏ, R1-tile vẫn hơn mọi nguồn cũ** (0,44 vs R1-full 0,38 · R0-full 0,08 · N3 trên GT3 0,22 — khác tập) → kết luận "ô dải cáp có ích" đứng vững, nhưng **khoảng cách tới mục tiêu lớn hơn** (≈ 0,11 R) và luật lọc box "cả dải" phải **ghi trước** cho lần chạy chính thức (§8 đề xuất 1).

### 6.7 Ví dụ ảnh
![Ví dụ VALID](figs/fig10_vi_du_valid.png)

Trắng = box Andy · cam = R1-tile · xanh nét đứt = R0-full. Ảnh chọn tất định (ảnh nhiều vết nhất mỗi video), không chọn theo kết quả. Thấy được: R1-tile bắt nhiều vết mảnh bám sợi; R0-full khoanh vùng lớn lệch (kể cả nền / giá đỡ); R1-tile có vài box bằng cả ô (§6.6).

## 7. Độ tin cậy — các mối đe doạ tính hợp lệ
| Mối đe doạ | Ảnh hưởng | Đã làm | Còn lại |
|---|---|---|---|
| Rò dữ liệu train ↔ VALID | lạc quan | tách **video**, khoá manifest, 0 gần trùng, test chặn | train / VALID / GT3 cùng tuyến cáp (không có định danh cáp) → không tuyên bố tổng quát hoá |
| Chọn trên VALID (thiên lệch chọn) | lạc quan | luật 2b ghi trước; GT3 chưa đụng | **checkpoint `best` chọn theo mAP trên VALID** (R0-tile best epoch 13 / cuối 14; **R1-tile best epoch 7 (mAP50 0,048) / cuối 14 (0,039)** — dự đoán đang dùng epoch 7) → đề xuất 3 |
| VALID nhỏ (15 ảnh / 3 video; 1 video 1 ảnh) | KTC rộng, "3 / 3 video" yếu | báo KTC theo video, `NOT_EVALUABLE` | cần thêm video VALID (D5 / task 44) |
| Ít nhãn train (45 ảnh) | bi quan / nhiễu | ghi low-data pilot | task 44 (+53 ảnh) |
| Box "cả dải" ăn điểm ghép tâm | lạc quan | phân tích độ nhạy §6.6 | luật lọc ghi trước (đề xuất 1) |
| Mốc cổng A sai tập | so không công bằng | so R0-full cùng VALID | **N3 trên VALID** chưa có (EXP-054 B1 — đề xuất 4) |
| Hiệu R1 − R0 gộp (nhiều lớp + lặp mẫu) | quy sai nguyên nhân | ghi rõ "gộp" | tách nếu cần (không ưu tiên) |
| Chưa đo công người | sai mục tiêu sản phẩm | `PRODUCTIVITY_NOT_VERIFIED` | micro-pilot (đề xuất 5) |

## 8. Đề xuất (xếp theo bằng chứng × chi phí)
| # | Đề xuất | Bằng chứng (V0) | Chi phí | Cách kiểm |
|---|---|---|---|---|
| **1** | **RF-DETR ô dải cáp = nguồn proposal chính LineVue** (1 lớp hoặc 6 lớp — chưa phân biệt rõ) + **luật ghi trước: bỏ box có cạnh ngắn ≥ 0,8 bề rộng dải** (giống lọc "cả cáp" của GPT `gpt_region`) | ô vs cả ảnh: +0,41 (1 lớp), +0,13 (6 lớp), 3 / 3 video; mold 0,12 → 0,57; vết ≤ 13 px 0,04 → 0,53; sau khi bỏ box cả dải vẫn R 0,44 > mọi nguồn cũ | 0 USD | lần chạy chính thức: luật lọc trong config trước khi chạy |
| **2** | **Làm task 44 ngay** (rà 53 ảnh cũ) → train lại chính thức (~90 ảnh, thêm 11 video train) | train hiện 45 ảnh / 10 video; đường học chưa trả lời (tập nhỏ); thiếu mold ở 53 ảnh sẽ dạy model "mold = nền" nếu dùng không rà | Andy ~30–45 phút | đường học 45 → 90 ảnh; R mold |
| **3** | **Chấm bằng checkpoint cuối (epoch 15)** + khoá `selection.json` → **GT3 một lần** | `best` chọn theo mAP trên chính VALID; mAP không hợp box mảnh (§6.5) | GPU vài phút | so best vs cuối báo kèm |
| **4** | **Chạy EXP-054 B1** (GPT P1 cả dải vs 4 đoạn trên VALID) → có **N3 trên VALID** làm mốc cổng A + đo GPT có bổ sung cho RF-DETR không (N4) | GPT P 0,80–0,84 (1–1) trên GT3 — chính xác cao, có thể bù vết RF-DETR sót; chưa có số trên VALID | ~0,45 USD (75 lượt, V3) | luật 2b cùng VALID |
| **5** | **Micro-pilot công người 6 ảnh** (3 sửa nháp R1-tile + 3 vẽ tay, cặp theo độ khó) ngay sau đề xuất 3 | R@10 0,52 / P 0,60 → người còn phải vẽ ~half vết; chỉ đo được lợi ích thật bằng thời gian (QĐ 117) | Andy ~20–30 phút | phút / ảnh, vết bỏ sót |
| **6** | **Giảm ưu tiên bản đồ bất thường cho LineVue**; EXP-055 bước 1 (kho sạch) chỉ chạy nếu còn GPU rảnh — giữ hướng này cho **khách chưa có nhãn** | AUROC mold 0,57–0,60, deposit 0,48–0,56; N2 R 0,13 | GPU 2–4 giờ | (QĐ 140) |
| 7 | Gọi tên: dùng ảnh mẫu (top-3 0,80–0,83) làm **gợi ý cho người chọn** trên box RF-DETR; tên của R1-tile chỉ là ứng viên (QĐ 134) — đo top-1 của R1-tile trên box đúng chỗ ở lần chạy chính thức | logistic top-1 0,48 / top-3 0,80 trên box Andy | 0 USD | so ảnh mẫu vs RF-DETR trên cùng box |

**Không đề xuất (và vì sao):** dò thêm cỡ ô / ngưỡng trên VALID hiện tại (15 ảnh — sẽ overfit) · tiếp tục tối ưu prompt GPT như nguồn chính (trần mềm, ~2 box / ảnh) · QLoRA Qwen (chưa có bằng chứng) · tuyên bố "Stage 0 đạt" (chưa có GT3 một lần, chưa đo công người).

## 9. Việc chờ Andy
1. Duyệt đề xuất 1–3 (luật lọc box cả dải ghi trước · task 44 · checkpoint cuối + GT3 một lần).
2. `--confirm-cost` EXP-054 B1 (~0,45 USD).
3. Thời điểm micro-pilot (sau đề xuất 3).
4. Commit phần mới (exp054 / 055 / 056 + kết quả + RPT-032).

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-26 | Bản đầu (Andy #1842 "viết toàn bộ quá trình thử nghiệm chi tiết có hình ảnh vẽ biểu đồ chi tiết từng bước … đề xuất có chứng cứ phân tích khoa học thuyết phục"): 11 hình từ tệp đã lưu · luồng dữ liệu · thước đo · EXP-053 · phân tích nguyên nhân · EXP-055 bước 0 · EXP-056 2 × 2 + đường học · **phân tích độ nhạy box cả dải (phát hiện khi vẽ ví dụ ảnh)** · mối đe doạ tính hợp lệ · 7 đề xuất có bằng chứng |
