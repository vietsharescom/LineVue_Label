# LVL-EXP-044 — Qwen F8.1 chạy thật: xác minh vùng (V1-rank) trên bản đồ F3 đã sửa + dev mới F8.5
ID: LVL-EXP-044 | Version: v0.11 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-P1-002 (VLM mở họ Qwen tại chỗ) · SRS-CS-005 / 008 · [3 slide James](../../docs/records/source/20261009_james_slides/all.jpg) ô 3 (VLM tìm vật) · [FID-017 v1.3](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.1 (luật V1-rank ghi trước, Andy #1456) + §3.8 bước 1 ("F8.1 README nếu Q0 đạt") · [EXP-041](../LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4e (Q0 PASS) + §4f (Q3 mốc) · QĐ 96 / 99 / 100 / 102 / 105 / 106 · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) bước 1 / 10
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-044 -- python experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/exp044.py <buoc>` (code viết sau khi có định dạng đầu ra F3 — dùng lại `exp041.q3_gpu` / `q3_score`) | Phần nặng: `runs/LVL-EXP-044/` (ngoài git)

> **Cập nhật QĐ 105 / 106 (24/10):** GT2 là thước nhánh Qwen → F8.5 **không bắt buộc** (task 38 giữ để xác nhận); F8.1 tách **F8.1a Gate** (`decide_cascade`) / **F8.1b Ranking** (`decide_ranking`) — kết quả chấm GT2 ở EXP-048 §4c. Khung dưới là điều kiện gốc (v0.1).
>
> **Điều kiện chạy (gốc):** (1) README này APPROVED · (2) bản đồ **F3** đã chạy (EXP F3, cần F0 khoá + Andy audit B1) · (3) **F8.5** dev mới 20–30 ảnh Andy vẽ mù (RPT-025 Q2) · (4) trong hạn F8.0 + F8.1 (4–6 ngày làm việc từ Q0 22/10 → **28–30/10**, Q13). Thiếu (3) khi tới hạn → chạy trên gold v1 dev, ghi "dev gold v1 lần N", **không kết luận**.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| **Phát hiện lớn nhất (QĐ 109, Andy #1542)** | **Map + Qwen score → xếp hạng** (Qwen = **tín hiệu xếp hạng thứ hai**): trên bản đồ cũ S3 + S4 + S5 ΔAUROC xếp hạng **+0,041 [+0,005; +0,077]** → F8.1b **PASS (dev)** (EXP-048 §4c). Qwen **không phải proposal engine** (A11_vote2 tự tìm yếu) mà là **bộ nhận diện vết khi có vùng tốt** → mục tiêu tiếp: tăng độ chính xác nhận diện (F8.5 / GT3 → F8.2 few-shot) |
| Mục đích | Qwen **không tìm** được vùng (Q1 FAIL) nhưng **nhận dạng** được vùng khoanh sẵn (Q0 PASS 0,783). Câu hỏi quyết của nhánh Qwen: dùng điểm Qwen làm **điểm thứ hai** cho đề xuất của bản đồ F3 (luật V1-rank ghi trước) có làm nháp **tốt hơn chỉ bản đồ** không? |
| Chỉ số | Box không có điểm tin cậy chung (bảng E10): **P / R / F1 tìm vùng @ IoU 0,3** (không lớp, ghép 1-1) + phụ @ 0,5; **ΔP, ΔF1 cặp** (V1-rank − chỉ bản đồ, cùng đề xuất, cùng K = 3), KTC 95 % bootstrap theo đơn vị vật lý · nháp trên ảnh lành · FN do Qwen theo lớp (spaced strand riêng) · AUROC `s` trên đề xuất · giây / ô, giây / ảnh |
| Đầu vào | Đề xuất bản đồ **F3 B0** (S4 hai tầng) top 10 / ảnh trên 50 ảnh gold_dev (89 đề xuất / 27 ảnh) · F8.5 (24 ảnh, task 38) = xác nhận sau (QĐ 105) |
| Đầu ra | `s` Qwen mỗi đề xuất · bảng cấu hình · quyết PASS / FAIL / INCONCLUSIVE |
| Độ chính xác | Bản đồ F3 B0 top 3 F1 0,217 (GT1) / 0,175 (GT2) → + Qwen V1-rank 0,193 / 0,156 · AUROC xếp hạng map 0,653 = map + Qwen 0,653 · AUROC `s` 0,610 |
| Ổn chưa | **Trên F3 B0: F8.1a Gate FAIL · F8.1b Ranking INCONCLUSIVE** (QĐ 106, chấm GT2 ở EXP-048 §4c) — F3 B0 quá ít đề xuất (89 / 27 ảnh). Trên bản đồ cũ F8.1b PASS (dev, EXP-048) |
| Cải thiện | → [RPT-025 v0.4](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §2e (ưu tiên QĐ 107) + §2d |
| So với | **Chỉ bản đồ F3 top 3** (cùng đề xuất) — so sánh chính · mốc Q3 trên bản đồ cũ: K = 3 ΔP +0,063 [−0,010; +0,132], ΔF1 +0,027 [−0,031; +0,083] INCONCLUSIVE; kết hợp hạng +0,042 [+0,006; +0,078] (chọn sau khi xem → phải đo lại ở đây) |

## 1. Mục tiêu
1. Kết luận **chính thức** cho vai trò Qwen = bộ xác minh / điểm thứ hai (FID-017 §3.9: "kết luận trên bản đồ F3 + dev mới F8.5").
2. Cho Andy căn cứ mở (PASS) hay dừng (FAIL / hết hạn) F8.2 / F8.3.

**Không trả lời:** Qwen tự tìm box (đã dừng) · Qwen lọc GPT S2 (Q3 FAIL — **không áp**, QĐ 100) · "Qwen ≥ 0,35" (chỉ kết luận trên gold_final, F7) · "local vượt GPT" (mục tiêu B, cần Stage 2).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
### 2.1 Luật (KHÔNG chép lại — ở FID-017 §3.9 F8.1)
- Ô + câu (thiết lập Q0 PASS), đề xuất top K, **luật V1-rank** (ghi trước, Andy #1456), báo kèm cổng `s ≥ t` + chỉ `s`, **luật quyết ba trạng thái** `qwen_verify.decide_cascade`, không áp cho GPT S2: **FID-017 §3.9 F8.1**.

### 2.2 Riêng lần chạy này
| Mục | Giá trị |
|---|---|
| Đề xuất | đầu ra bản đồ F3 theo cấu hình F3 chọn ở EXP F3 (trước EXP này); nhiều nguồn → hợp + NMS 0,5 theo `rank_pct` như Q3; top 10 / ảnh; ảnh dưới ngưỡng ảnh F3 → 0 đề xuất |
| Tập chính / phụ | **F8.5** (vẽ mù) / gold v1 dev (ghi "dev gold v1 lần N") |
| K chính / phụ | K = 3 / K = 5 |
| Lượng tử | NF4 chính · fp16 offload phụ |
| Rủi ro ghi trước | F8.5 chỉ 20–30 ảnh → KTC rộng, INCONCLUSIVE khả năng cao — không gọi là "không hiệu quả" |

### 2.5 GT3 / F8.5 — cấu hình chấm KHOÁ trước khi Andy vẽ task 38 (RPT-025 v0.11 ưu tiên 1, Andy #1569; khoá 2026-10-24)
**Khoá:** hằng `F85_LOCK` trong [exp044.py](exp044.py) — sha256 `json.dumps(F85_LOCK, sort_keys=True)` = `797cecd70939a4dbaadc152ce051992af357fa958be35980db55fa595bbe8ecd`. Đổi bất kỳ mục nào sau khi Andy bắt đầu vẽ = lệch kế hoạch, phải ghi CA.

| Mục | Khoá |
|---|---|
| Thước | **GT3** = box `vet` Andy vẽ mù task 38 (24 ảnh, DEC-001), không vùng bỏ qua; IoU `region_score.IOU_MAIN`; ảnh 0 box = không vết |
| Tiền xử lý | tách cáp S0 riêng cho 24 ảnh (`f85_cable.py` → `runs/LVL-EXP-044/cable/`, dùng lại `linevue_cable_mask.main`, không ghi `data/clean`) |
| Bản đồ | S3 / S4 / S5, kho **B0**, cấu hình EXP-031 (`t39_maps_gpu.py s3 / s4 / s5 --set=f85`) |
| Đề xuất | **P1 = S4 + S5** (QĐ 112) · **P2 = S3 + S4 + S5** (bản đồ cũ Q3) · mỗi nguồn `legacy_boxes` **3 vùng / ảnh** · hạng phân vị trong 24 ảnh từng nguồn · NMS 0,5 theo hạng · lưu top 10 (`f85_prep`) |
| Qwen | NF4, prompt Q0 M, ô vuông 4× (`qwen_gpu --props`); V1 = (hạng bản đồ + hạng `s` trong 24 ảnh) / 2 |
| **Chính** | **F8.1b trên P1:** ΔAUROC (V1 − bản đồ) + ΔF1 K3 + Δ recall spaced → `decide_ranking` |
| Phụ | F1 bản đồ top 3 / top 5 P1 vs P2 · F1 V1-rank top 5 P1 vs P2 · F8.1a cổng `s ≥ 0,011040` (trung vị dev, khoá) top 3 trên P1 → `decide_cascade` |
| Bootstrap | theo `group_id`, seed 44 |
| Chạy | `f85_prep` → `qwen_gpu` × 2 (trước khi vẽ) → Andy vẽ → `f85_pull --confirm` → `f85_score` **một lần** |
| Rủi ro ghi trước | 24 ảnh → KTC rộng, INCONCLUSIVE khả năng cao — không gọi là "không hiệu quả"; GPT S2 không có trên 24 ảnh này (không gọi API — cần Andy duyệt tiền nếu muốn so) |

### 2.4 Kiểm trước (K) — gồm bài học CA-044
| K | Kiểm | Khi |
|---|---|---|
| K-81a | **Nguồn gốc thước:** F8.5 vẽ blind-first (Andy không thấy đề xuất) — ghi bằng chứng (task CVAT không có nháp) · gold v1: 126 / 188 vết do chính bản đồ cũ đề xuất → recall "chỉ bản đồ" thổi phồng — chỉ đọc **so sánh tương đối** | trước chấm |
| K-81b | Tái lập `s`: 20 ô Q0 chạy lại, lệch `s` so `q0_qwen.jsonl` ≤ 1e-3 (cùng NF4, cùng ô) — lệch hơn → dừng, báo | đầu bước GPU |
| K-81c | F8.5 không chung `group_id` và không gần trùng (dHash ≤ 6) với `train_fit` / `normal_bank` / `normal_calibration` / `gold_final` (`split_audit`) — ghi `SPLIT_UNVERIFIED` (không tách được theo `run`) | trước vẽ |
| K-81d | Mọi lượt Qwen ghi model + lượng tử + câu sha256 + nguồn đề xuất + hash bản đồ (T9) | khi chạy |

## 3. Cách chạy
- Bước: `props` (CPU: nạp đề xuất F3 + kiểm hash) → `qwen_gpu` (NF4; fp16 phụ; ghi tiếp được) → `score` (CPU).
- GPU: ước ≤ 10 đề xuất × (20–30 + 50) ảnh ≈ 800 ô × ~1,3 s ≈ **~15–20 phút** NF4 (V0 Q3: 1,284 s / ô) + fp16 tương tự. **0 USD.**
- Không chạy gì trên `inspection_14` / gold_final / `hold` (trừ ảnh `hold` được chọn vào F8.5 theo RPT-025 Q2 — khi đó chúng ra khỏi `hold`, ghi sổ vai trò).

## 4. Kết quả (V0, 2026-10-23 11:49–11:50 UTC, [results/f81.json](results/f81.json) · [results/f81.md](results/f81.md)) — **tập: CHỈ gold v1 dev** (F8.5 chưa có)
- **K-81b PASS:** 20 ô Q0 chạy lại, lệch `s` = 0,0 ([results/k81b.json](results/k81b.json)). GPU ~1 phút (89 + 20 ô, NF4, RTX 2060).
- Đề xuất: EXP-046 **S4 hai tầng** → 89 đề xuất / 27 ảnh (23 ảnh dưới ngưỡng ảnh → 0 đề xuất).

| Cấu hình | Nháp | TP | P | R | F1 |
|---|---|---|---|---|---|
| **chỉ bản đồ F3, top 3** (mốc) | 61 | 27 | **0,443** | **0,144** | **0,217** |
| **V1-rank top 3** (so sánh chính) | 61 | 24 | 0,393 | 0,128 | 0,193 |
| bản đồ / V1-rank top 5 | 81 | 28 | 0,346 | 0,149 | 0,208 (giống nhau) |
| cổng `s ≥ t` top 3 | 42 | 17 | 0,405 | 0,090 | 0,148 |
| chỉ `s` top 3 | 61 | 21 | 0,344 | 0,112 | 0,169 |

| Cặp (− mốc) | ΔP [KTC] | ΔF1 [KTC] | Luật FID |
|---|---|---|---|
| **V1-rank K = 3 (chính)** | −0,049 [−0,106; 0,000] | −0,024 [−0,054; 0,000] | **FAIL** theo luật cũ (cận trên ΔP < +0,10) — theo FID v1.3 V1-rank thuộc **F8.1b → INCONCLUSIVE** (ΔAUROC 0,000 [−0,125; +0,112], EXP-048 §4c) |
| cổng `s ≥ t` | −0,038 [−0,186; +0,103] | −0,069 [−0,139; −0,010] | FAIL (= **F8.1a** FAIL) |
| chỉ `s` | −0,098 [−0,242; +0,017] | −0,048 [−0,120; +0,008] | FAIL |
- AUROC `s` trên đề xuất F3: **0,610** [0,423; 0,785] (29 trúng / 60 trượt) — thấp hơn Q0 0,783 (ô lý tưởng) và Q3 0,670 (bản đồ cũ).
- **Map score vs Map + Qwen — khả năng xếp hạng trên cùng 89 đề xuất** (AUROC trúng / trượt gold, Andy #1485): map **0,653** [0,514; 0,801] · map + Qwen (V1) **0,653** [0,516; 0,793] · Δ(V1 − map) **0,000** [−0,118; +0,119] · chỉ Qwen 0,610, Δ(Qwen − map) −0,043 [−0,285; +0,181] → **Qwen không thêm thông tin xếp hạng ngoài map score** trên tập này.
- F3 hai tầng để lại **ít đề xuất / ảnh** (61 / 89 nằm sẵn trong top 3) → xếp lại hầu như không có chỗ; K = 5 giống hệt.
- **Qwen nghiêng hẳn về NO trên đề xuất F3:** trung vị `s` = 0,041; chỉ 16 / 89 đề xuất có `s` ≥ 0,5 — kể cả vùng trúng gold thường `s` ≈ 0 (hình ví dụ). Khác Q0 (ô quanh vết đã biết).

![AUROC xếp hạng + P / R / F1](figs/ranking.png)
![Ví dụ đề xuất F3 với hạng map và điểm Qwen](figs/examples.png)

## 4b. F8.5 — chọn ảnh + task vẽ mù (V0, 2026-10-24 00:12–00:13 UTC, Andy #1522; [results/f85_select.json](results/f85_select.json) · [results/f85_cvat_task.json](results/f85_cvat_task.json))
- Bước `f85_select` (CPU): từ `hold` 424 ảnh → bỏ 275 gần trùng (dHash ≤ 6) với `train_fit` / `train_dev` (gồm gold_dev) / `test` (gold_final) · 0 trùng `group_id` → **149 ứng viên / 37 nhóm** (126 anomaly · 23 good theo nhãn khách) → mỗi nhóm ≤ 1 ảnh, không gần trùng nhau, vòng tròn theo `run`, seed 20261023 → **24 ảnh** (14 anomaly · 10 good; kế hoạch 20 + 10 — thiếu anomaly vì chỉ 37 nhóm), 13 `run` (inspection_19 nhiều nhất: 7).
- Sổ vai trò: 24 ảnh → `gold_dev` / `f85_v1` (ra khỏi `hold`), event `8ac542b1…`. Ghi `SPLIT_UNVERIFIED` (hold chung `run` với `train_fit`).
- Bước `f85_push`: **CVAT task 38** `linevue-exp044-f85-ve-mu-20261023-201303` (local http://localhost:8080), 24 khung trộn thứ tự, **0 box ban đầu** (K-81a: blind-first) · nhãn `vet` (rectangle) + `lop` (7 lớp Hydro + other) · `cap` (Table S1) · `chac` (sure / unsure). Rubric: [LVL-DEC-001](../../docs/records/decisions/LVL-DEC-001_20261023_CHUAN_VET_LINEVUE_THEO_HYDRO.md) + `projects/linevue/chuan_vet/bang_chuan_vet.png`.
- Tiếp: Andy vẽ mù → `pull` + F3 trên 24 ảnh → `qwen_gpu` → `score` trên F8.5 (tập chính) → quyết theo FID §3.9.

## 4c. GT3 / F8.5 — chấm MỘT LẦN theo `F85_LOCK` (V0 2026-10-24 17:00 UTC; task 38 job `completed`, pull 16:59: 24 ảnh, **122 box**, 20 ảnh có box — Andy xác nhận đã xem hết tới khung 23 (#1591), 4 ảnh không vết là thật; [results/f85_gt3.json](results/f85_gt3.json) · [results/f85_score.json](results/f85_score.json) · [results/f85_score.md](results/f85_score.md))
| Cấu hình (GT3, IoU 0,3) | P | R | **F1** |
|---|---|---|---|
| P1 S4 + S5 bản đồ top 3 | 0,091 | 0,049 | **0,064** |
| P1 V1-rank top 3 | 0,106 | 0,057 | **0,075** |
| P1 bản đồ top 5 = V1-rank top 5 | 0,086 | 0,074 | **0,079** |
| P1 cổng s ≥ t top 3 | 0,140 | 0,057 | **0,081** |
| P2 S3 + S4 + S5 bản đồ top 3 | 0,106 | 0,057 | **0,075** |
| P2 V1-rank top 5 | 0,102 | 0,090 | **0,096** |
| P2 cổng s ≥ t top 3 | 0,164 | 0,074 | **0,102** |

- **Chính — F8.1b trên P1: INCONCLUSIVE** (ΔAUROC +0,052 [−0,027; +0,153]; ΔF1 K3 +0,011 [−0,023; +0,045]; spaced: GT3 không có vết spaced được bắt) · F8.1a cổng: INCONCLUSIVE (ΔP +0,049 [−0,011; +0,119]).
- P1 vs P2: P2 nhỉnh hơn ở mọi cấu hình (chênh 0,01–0,02, trong nhiễu 24 ảnh) — **"bỏ S3 không mất gì" (QĐ 112) chưa được xác nhận trên GT3**.
- **Mức tuyệt đối thấp hơn dev rất xa** (F1 0,06–0,10 vs dev 0,35–0,42).
- **Chẩn đoán phụ (chọn SAU khi xem số — chỉ để hiểu, không thay kết quả khoá):** box GT3 **mảnh và dài** — cạnh ngắn trung vị **21,9 px** (gold v1: 42,0 px), dài 113 px, 5,1 box / ảnh (gold v1: 3,8) — Andy vẽ theo DEC-001 bám sợi; ô lưới bản đồ ~46 px → **IoU 0,3 gần như không đạt dù đề xuất đúng chỗ**. Ghép lỏng (tâm đề xuất trong box Andy / tâm box Andy trong đề xuất): nháp S4 + S5 top 3 **56 % đề xuất rơi trong box Andy** (P chặt 0,09) nhưng chỉ **21 % box Andy được chạm** · RF-DETR L50: 80 % đề xuất trong box Andy, 9 % box Andy được chạm · L100: 18 % / 4 %. → thước IoU 0,3 **không hợp** với kiểu box DEC-001; recall thật vẫn thấp.
- **Đọc:** số dev cao một phần vì gold v1 / GT2 dựng từ chính đề xuất bản đồ, box cỡ ô (CA-044) — GT3 vẽ mù theo DEC-001 cho thấy nháp bản đồ **định vị thô và bỏ sót nhiều**. Tín hiệu Qwen xếp hạng (+0,05 AUROC) cùng chiều dev nhưng KTC chạm 0.

## 4d. Thước bổ sung CA-051 — ghép theo tâm / IoA cho kiểu box DEC-001 (Andy #1592 duyệt; **phân tích phụ, chọn sau khi xem số — kết quả khoá vẫn là §4c**; V0 2026-10-24 17:06 UTC, [results/f85_loose.json](results/f85_loose.json) · [results/f85_loose.md](results/f85_loose.md))
- "Chạm" = tâm đề xuất nằm trong box Andy **hoặc** tâm box Andy nằm trong đề xuất (một-nhiều); P = tỉ lệ đề xuất chạm ≥ 1 box Andy · R = tỉ lệ box Andy được chạm. IoA ≥ 0,5 hai chiều cho số gần như cùng.

| Cấu hình (GT3, 24 ảnh / 122 box) | P tâm | R tâm | **F1 tâm** | R crushed | R long scratch |
|---|---|---|---|---|---|
| P1 S4 + S5 bản đồ top 3 | 0,591 | 0,213 | **0,313** | 0,278 | 0,125 |
| P1 V1-rank top 5 | 0,562 | 0,262 | **0,358** | 0,315 | 0,225 |
| P1 cổng Qwen top 3 | **0,760** | 0,213 | **0,333** | 0,278 | 0,150 |
| P2 S3 + S4 + S5 bản đồ top 5 | 0,537 | 0,270 | **0,360** | 0,352 | 0,150 |
| P2 V1-rank top 5 | 0,565 | **0,279** | **0,373** | 0,352 | 0,175 |
| RF-DETR L50 (41 ảnh pilot) | **0,843** | 0,090 | **0,163** | 0,130 | 0,075 |
| RF-DETR L100 | 0,181 | 0,041 | 0,067 | 0,000 | 0,050 |

- **Đọc:** nháp bản đồ **đúng chỗ phần lớn** (54–76 % đề xuất rơi trên vết Andy vẽ) nhưng **bỏ sót nhiều** (chỉ 21–28 % vết được chạm; long scratch 13–23 %) → nút thắt GT3 là **recall**, không phải precision. Cổng Qwen nâng P 0,59 → 0,76 không mất R (P1). P2 (có S3) nhỉnh hơn P1 ở R (0,27–0,28 vs 0,25–0,26) — trong nhiễu. RF-DETR L50 rất chính xác (0,84) nhưng gần như không thấy (R 0,09) — đúng kỳ vọng pilot nhỏ.
- **Hệ quả cho thước:** từ nay so nháp với box DEC-001 phải báo **cả** IoU 0,3 (định vị chặt) **và** ghép tâm (đúng chỗ / bỏ sót) — ghi trước ở lần chấm tới (CA-051).

## 5. Kết luận (dev — KHÔNG phải kết luận chính thức)
- Trên gold v1 dev, **Qwen làm điểm thứ hai không cải thiện** đề xuất bản đồ F3 B0 — cả 4 cách dùng `s` kém hơn hoặc bằng chỉ bản đồ; theo luật FID = **FAIL (dev gold v1, lần đầu trên F3)**.
- Giới hạn: tập chính F8.5 **chưa có** · gold v1 sinh từ bản đồ cũ (CA-044) · chỉ 27 ảnh có đề xuất · F3 mới là B0 (chưa B1).
- ~~Hệ quả đề xuất (Andy quyết): (a) dừng · (b) giữ tới F8.5~~ → Andy chọn **(b) — QĐ 102**; sau đó **QĐ 105** (GT2 = thước, F8.5 không bắt buộc) và **QĐ 106** (tách F8.1a / F8.1b): trên F3 B0 **F8.1a FAIL · F8.1b INCONCLUSIVE**; trên bản đồ cũ S3 + S4 + S5 F8.1b **PASS (dev)** (EXP-048 §4c).

### Bài học
- **Qwen = nhận diện, không phải đề xuất (QĐ 109):** trên đề xuất thưa (F3 B0) Qwen không có gì để xếp; trên đề xuất đủ nhiều (bản đồ cũ, 404) Qwen thêm thông tin xếp hạng có ý nghĩa — đó là vai trò đúng của Qwen.
- Qwen xếp hạng lại chỉ có chỗ khi đề xuất đủ nhiều: F3 hai tầng để 61 / 89 đề xuất sẵn trong top 3 → không đo được tác dụng xếp hạng (EXP-048 §4c: trên bản đồ cũ 404 đề xuất ΔAUROC +0,041).
- QĐ 105: GT2 là thước nhánh Qwen → F8.5 (task 38) không bắt buộc; giữ để xác nhận trên tập chưa dùng.

## 6. Câu hỏi cho Andy
| Q | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Tập chính = F8.5 (vẽ mù), gold v1 = phụ? | ~~Có~~ → **đã trả lời: QĐ 105** (GT2 = thước; F8.5 xác nhận, không bắt buộc) |
| Q2 | Nguồn ảnh F8.5 (RPT-025 Q2) | **đã làm** (§4b): 24 ảnh `hold` sạch, task 38 |
| Q3 | Tiêu chí §2.3 + cấu hình §2.2 (đã ghi trước #1456) | **đã duyệt** (v0.3 APPROVED, #1484); luật tách đôi QĐ 106 |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.11 | 2026-10-24 | §4d thước bổ sung CA-051 (ghép tâm / IoA, Andy #1592): F1 tâm 0,31–0,37 · P 0,54–0,76 · R 0,21–0,28 → nút thắt là recall |
| v0.10 | 2026-10-24 | §4c GT3 chấm một lần (task 38 completed, Andy #1590): F8.1b P1 INCONCLUSIVE; F1 0,06–0,10 (dev 0,35–0,42); chẩn đoán box GT3 mảnh (22 px) vs ô 46 px — IoU 0,3 không hợp |
| v0.9 | 2026-10-24 | §2.5 GT3 / F8.5 cấu hình chấm khoá trước khi Andy vẽ (`F85_LOCK` sha256 `797cecd7…`); bước `f85_cable.py` · `f85_prep` · `f85_pull` · `f85_score` (Andy #1569) |
| v0.8 | 2026-10-24 | §0 "Phát hiện lớn nhất": map + Qwen score → xếp hạng (F8.1b PASS dev); Qwen = nhận diện vết, không proposal engine (QĐ 109, Andy #1542) |
| v0.7 | 2026-10-24 | Review (Andy #1540): FID v1.3 + QĐ 102 / 105 / 106 · khung điều kiện chạy + §0 Đầu vào theo QĐ 105 · §4 bảng luật ghi F8.1a / F8.1b · §5 bỏ "Andy quyết (a)/(b)" (đã QĐ 102) · §6 Q1–Q3 đã trả lời · link kế hoạch v0.4 · lịch sử sắp xếp |
| v0.6 | 2026-10-24 | §0 Độ chính xác / Ổn chưa theo EXP_TEMPLATE + F8.1a / F8.1b (QĐ 106) + bài học (Andy #1533) |
| v0.5 | 2026-10-24 | §4b F8.5: chọn 24 ảnh `hold` sạch + CVAT task 38 vẽ mù (Andy #1522) |
| v0.4 | 2026-10-23 | AUROC xếp hạng map vs map + Qwen (Andy #1485) · 2 hình · `report_v0.4.docx` (Andy #1487) |
| v0.3 | 2026-10-23 | APPROVED (Andy #1484 "làm đi, thử nghiệm ra kết quả"); chạy trên bản đồ EXP-046 (S4 hai tầng, B0) + **chỉ gold v1 dev** (F8.5 chưa có → không kết luận) |
| v0.2 | 2026-10-23 | Bỏ phần chép luật FID (V1-rank, luật quyết) → trỏ FID-017 §3.9; chỉ giữ thông số lần chạy (Andy #1483, CA-045) |
| v0.1 | 2026-10-23 | Kế hoạch (RPT-025 bước 1, Andy #1482); chưa code / chưa GPU |
