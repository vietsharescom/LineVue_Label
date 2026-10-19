# LVL-EXP-025 — FID-012 P2a: SAM 3 vẽ mask tốt đến đâu khi được chỉ đúng chỗ (gợi ý chuyên gia có nhiễu), và cách đổi 1 điểm → prompt SAM 3 tốt nhất (Hydro)
ID: LVL-EXP-025 | Version: v1.3 | Status: DONE | Date: 2026-10-18
Truy vết: [LVL-FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3 APPROVED §3.7 (P2a / P2b), §3.4, §4, §5 (test `combo`) · QĐ 47 (Andy #854 — E1–E6) · Andy #697 / #699 ý 4 ([nguồn](../../docs/records/source/20261017_andy_review_pipeline_ke_hoach.md)) · Andy #832 / #840 / #841 / #868 (hàng đợi PROJECT_STATUS) · tư vấn [LVL-CONS-031](../../docs/records/consultations/LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md) §2d (phần B) · FID-004 (SAM 3, OBB từ mask) · SRS-CS-007 · QĐ 35 (box + point) · QĐ 41 (báo cáo ngay theo mẫu ISO) · CA-027 (thử khô GPU đúng bản code trước khi chạy dài)
Owner: Andy Phan | Author: Claude | Code: [exp025.py](exp025.py) · `src/lvl/sam3_run.py` (prompt `combo`) · `src/lvl/masks.py` (Dice, clDice) | Phần nặng: `runs/LVL-EXP-025/` (ngoài git)

> **v1.2 = viết lại toàn văn sạch** (Andy #868 "EXP-025 dev bổ sung vào bản cuối cho tôi xem") — nội dung **không đổi** so với bản đã duyệt (v1.1, QĐ 47); bỏ kiểu "khung v1.1 ghi đè §0–§2"; thêm chi tiết phần `dev` + số thử khô. Tên thư mục `POINT_TO_BOX_SAM3` giữ từ v0.1 để truy vết.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Khi biết **đúng chỗ lỗi** (gợi ý chuyên gia, có làm lệch như người / máy thật), SAM 3 vẽ mask sát tới đâu; và **đổi 1 điểm thành prompt SAM 3 cách nào** (G0 / G1 / G2) cho mask tốt nhất → khoá cách đó cho pipeline (FID-012 P2b, Stage 1 nháp) |
| Vì sao không dùng điểm Qwen ngay | Điểm Qwen chỉ trúng ~61–69 % lỗi (EXP-004) → mask hỏng do Qwen lẫn với do SAM 3; P2a dùng gợi ý chuyên gia để **chỉ đo SAM 3** (CONS-020 Q6 "điểm oracle"); điểm Qwen thật đo ở nhánh Q-hit (báo riêng) và P2b |
| Chỉ số (E10) | **mIoU + Dice** (chính) · **clDice** (độ phủ theo đường tâm — lỗi dài / mảnh) · box suy từ mask (IoU, % ≥ 0,5 / ≥ 0,3) · điểm suy từ mask nằm trong lỗi · OBB IoU xoay · cảnh báo `disconnected` (P / R so "IoU < 0,3") |
| Đầu vào | Hydro (CableInspect-AD, chỉ nội bộ — CC BY-NC-SA): **phần chọn** = toàn bộ lỗi có mask chuyên gia trong **TRAIN v3**; **phần gold** = gold hydro_sim v1 289 khung (chấm **một lần**) |
| Đầu ra | mask → box + point + OBB suy từ mask (FID-004); `results/dev.json`, `results/gold.json`; từng prompt ở `runs/` |
| Kết quả | (V0 §4.3 / §5; §0 sửa #949 / CA-033) **ĐẠT** — gold: **box B0 mIoU 0,420 > point P0 0,271**; giữ cách G0; điểm Qwen thật ≈ điểm nhiễu → đề xuất FID-012 đổi point → box trước SAM 3; gold 9 unit → KTC rộng |
| So với | G0 (1 điểm thẳng vào SAM 3 = EXP-011); B0 box chuyên gia (mốc trần = EXP-003 tầng a) |

## 1. Mục tiêu
1. **Trần:** SAM 3 với **box chuyên gia** và **điểm chuyên gia** không nhiễu.
2. **Độ nhạy với nhiễu:** cùng gợi ý nhưng làm lệch theo 2 kiểu (theo box / theo độ dày vết) → mask giảm bao nhiêu.
3. **Chọn cách:** từ **1 điểm có nhiễu**, cách G nào cho mask tốt nhất → khoá cho P2b.

## 2. Kế hoạch + tiêu chí (khoá trước khi chạy)
### 2.1 Phần `dev` — tập chọn (V0 2026-10-18)
- **644 lỗi có mask chuyên gia / 454 khung** của Hydro **TRAIN v3**, 7 lớp (mask theo lớp: bent 30 · broken 116 · crushed 70 · deposit 111 · long scratch 89 · spaced 179 · welded 49); không giao gold. Thay DEV20 cũ (chỉ 8 lỗi có mask — thử khô `dry20_dev.json`).
- **Bảng con ≤ 60 mask / lớp** (bộ EXP-003 tầng a, rải theo lỗi vật lý, seed 0) — **phân tích độ nhạy cân bằng lớp**, không thay tập chính (CONS-031 GT14).
- Thống kê **theo lỗi vật lý** (`unit`): 644 mask ≠ 644 lỗi độc lập.

### 2.2 Gợi ý (hạt) — mỗi lỗi 66 prompt
| Mã | Gợi ý | Cách tạo | Prompt / lỗi |
|---|---|---|---|
| **B0** | box chuyên gia | nguyên box | 1 |
| **B-n** | box chuyên gia xê dịch | mỗi cạnh ±10 % bề rộng / cao (đều); **ghi IoU(box nhiễu, box gold) + lệch tâm** | 1 |
| **P0** | điểm chuyên gia | `geometry.reference_point(mask gold)` — trong mask, xa biên | 1 |
| **Pb** | P0 có nhiễu theo **box** (benchmark hình học) | dịch Gauss đẳng hướng, σ = **0,25 × cạnh ngắn box gold**; **3 lần** × 7 cách | 21 |
| **Pt** | P0 có nhiễu theo **độ dày vết** (độ nhạy lỗi mảnh) | σ = **0,5 × độ dày mask** (độ dày = 2 × max distance transform); **3 lần** × 7 cách | 21 |
| **Pu** | điểm lấy **đều trong mask** (oracle có điều kiện — luôn trúng, vị trí bất kỳ trong vết) | 3 lần × 7 cách | 21 |
- Pb / Pt: điểm có thể rơi **ra ngoài** mask → báo **chung** và **riêng trong / ngoài mask** (phép thử căng — FID-012 §3.7). Seed `20261018`, `hints_dev.jsonl` + sha256 ghi **trước** khi chạy SAM 3.

### 2.3 Cách đổi 1 điểm → prompt SAM 3 (7 cách)
| Mã | Prompt | Tham số |
|---|---|---|
| **G0** | 1 điểm dương | luật chọn mask FID-004 (`iou_scores` cao nhất) |
| **G1_5 / G1_10 / G1_20** | box vuông tâm điểm | cạnh 5 / 10 / 20 % cạnh ngắn ảnh (Hydro 1080 px → ~54 / 108 / 216 px) |
| **G2_5 / G2_10 / G2_20** | điểm + box vuông (prompt `combo`) | như G1 |
- **G3** (điểm dương + 2 điểm âm dọc cáp) **không chạy ở P2a**: Hydro không có mask cáp để biết hướng cáp → thử ở P2b LineVue (Andy #841). **K** (chọn mask theo điểm kNN) → P2b.
- Tổng: 644 lỗi × 66 = **42.504 prompt**; mỗi ảnh SAM 3 mã hoá **1 lần**, vẽ mọi prompt của ảnh.

### 2.4 Chấm + tổng hợp
- Mỗi mask so **mask chuyên gia của đúng lỗi đó**: IoU, Dice, clDice, box suy từ mask (IoU), điểm suy từ mask trong lỗi, OBB IoU, `disconnected` (> 1 mảnh, liên thông 8), tỉ lệ diện tích mask / mask gold. (`too_large` / `outside_cable` cần mask cáp — Hydro không có → không đo.)
- Theo **(gợi ý × cách)**: trung bình **theo lỗi** (3 lần nhiễu gộp trước), KTC 95 % **bootstrap theo lỗi vật lý** (2.000 lần, seed 0); theo lớp; **chênh ghép cặp so G0** (cùng lỗi, cùng gợi ý) có KTC.
- Báo thêm: tỉ lệ điểm Pb / Pt rơi trong mask + σ trung vị; IoU box nhiễu; bảng con ≤ 60 / lớp.

### 2.5 Quy tắc chọn cách (C1 — khoá trước)
Cách G1 / G2 được chọn khi **KTC chênh so G0 > 0 ở CẢ HAI nhánh Pb và Pt** (mỗi nhánh tính chung trong + ngoài mask). Trong các cách đạt, lấy **mIoU trung bình 2 nhánh cao nhất**; hoà → cách đơn giản hơn (G0 < G1 < G2, cỡ nhỏ trước). Không cách nào đạt → **giữ G0**. Số trên tập chọn = "kết quả chọn lựa", không phải ước lượng độc lập.

### 2.6 Phần `gold` — chấm một lần (C2)
- Gold hydro_sim v1 289 khung, **chỉ lỗi có mask chuyên gia** (Hydro ~1 / 5 lỗi có mask — CONS-027), đọc qua `score_mask.load_gold` (ghi sổ). Code **từ chối chạy lại** khi đã có `results/gold.json`.
- Cấu hình: B0, B-n, P0, {Pb, Pt, Pu} × {G0, **cách đã chọn ở dev**}.
- **Q-hit:** điểm Qwen 2B / 4B **đã lưu** (EXP-014, prompt cố định, không gọi lại Qwen) → **chỉ điểm trúng lỗi gold** × G0–G2; báo kèm **tỉ lệ Qwen trúng / tổng lỗi** (số Q-hit lạc quan theo cấu tạo — GPT GT16). Điểm trượt / thừa thuộc P2b.
- Gold Hydro chỉ để **chọn cách**, không kết luận cho LineVue (FID-011 §3, FID-012 §3.7). Không mở `hold` / đề thi LineVue.

### 2.7 Tiêu chí
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | chạy xong mọi khung; sha256 hints; VRAM đỉnh ≤ 6 GB; cổng licence `model_licences.sam3`; test `combo` + clDice xanh | bắt buộc | — |
| C1 chọn cách | §2.5 | so sánh | lỗi vật lý |
| C2 báo gold | §2.6, theo lớp, KTC | mô tả, một lần | lỗi vật lý |
| C3 cảnh báo | P / R `disconnected` so "IoU < 0,3"; giá trị thật mọi mask | mô tả | mask |

### 2.8 Tư vấn đã có (truy vết)
| CONS | Ý | Vào đâu |
|---|---|---|
| CONS-020 Q6 (GPT) | điểm từ mask chuyên gia = **điểm oracle** | tách P2a / P2b |
| CONS-022 Q1 | SAM tô tràn thân cáp với lỗi dài; nhiều điểm / điểm âm / box giới hạn | G1–G3 |
| CONS-024 Q3 (Grok, Copilot) | box nhỏ quanh điểm + điểm âm trên nền cáp | G1, G3 (P2b) |
| CONS-025 Q7 (Grok) | điểm âm (G3) — không nêu bài | G3 → P2b |
| CONS-026 #11 (Pilot / GPT) | K tự củng cố → phạt diện tích; tách chất lượng SAM khỏi đầu-cuối | K → P2b; P2a |
| CONS-027 #11 + GPT | oracle prompt; ghi phân phối / số lần / seed nhiễu; dịch ra ngoài = phép thử riêng; chỉ chấm lỗi có mask | §2.2, §2.6 |
| **CONS-031 §2d phần B** (Pilot / Grok / GPT) | toàn bộ mask TRAIN + bảng con cân bằng; **giữ cả nhiễu box và nhiễu độ dày**; điểm đều trong mask (oracle); Q-hit kèm tỉ lệ trúng; IoU box nhiễu | §2.1–§2.6 (QĐ 47) |

## 3. Cách chạy
1. **Code (xong, 240 test xanh):** `sam3_run` prompt `combo` (nhiều điểm nhãn 1 / 0 + box tuỳ chọn; box / point cũ không đổi) + 3 test · `masks.dice` / `skeleton` / `cldice` + 2 test · [exp025.py](exp025.py) (tạo hạt, SAM 3, chấm, tổng hợp, chọn).
2. **Ghi dần + chạy tiếp (CA-027):** mỗi ảnh xong ghi ngay vào `runs/LVL-EXP-025/partial_dev.jsonl` (dòng đầu = sha256 hints); đứt giữa chừng → chạy lại **cùng lệnh** sẽ bỏ qua ảnh đã xong; sha256 hints khác → dừng, không trộn.
3. Lệnh:
```
python scripts/run_exp.py LVL-EXP-025 -- python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part dev
python scripts/run_exp.py LVL-EXP-025 -- python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part gold
```
   (thử khô: thêm `--fake` = segmenter giả, không GPU; `--limit N` = N khung đầu)
4. **Thời gian (V0 từ thử khô GPU đúng bản code `dry5_dev.json`):** 0,37 s / prompt → `dev` 42.504 prompt ≈ **4,4 h**; `gold` ≈ 1 h (ước). Chạy nền; phiên Claude là cha tiến trình — không đóng phiên khi đang chạy.
5. Xong `dev` → báo cáo ngay (QĐ 41) → Andy xem → `gold` một lần → §4–§6 + Word `report_v1.x.docx`.

## 4. Kết quả
### 4.1 Phần `dev` — XONG (V0 [`results/dev.json`](results/dev.json); log `runs/LVL-EXP-025/stdout_20261018T190845Z.log`; báo ngay theo QĐ 41 + Andy #906)
**Chạy:** 454 khung TRAIN / **644 lỗi có mask** / 105 lỗi vật lý · 42.504 prompt · 3.795 s (99 ảnh chạy tiếp từ checkpoint) · VRAM đỉnh 3,9 GB · RTX 2060 · torch 2.13 / transformers 5.14 · hints sha256 `85e661d4cff0` · seed 20261018. (Nhãn `version: v1.1` trong `dev.json` = phiên bản code; README v1.2 là bản viết lại sạch cùng nội dung QĐ 47.)

![mIoU dev theo gợi ý](figs/fig_dev_miou.png)

| Gợi ý → SAM 3 | n prompt | mIoU (KTC 95 %, bootstrap theo lỗi vật lý) | clDice |
|---|---|---|---|
| **Box chuyên gia (B0)** | 644 | **0,466** (0,418–0,514) | 0,590 |
| Box nhiễu (B-n; IoU box nhiễu vs box gốc trung vị 0,83) | 644 | 0,456 (0,407–0,503) | 0,575 |
| Điểm giữa chuyên gia (P0) | 644 | 0,311 (0,259–0,363) | 0,406 |
| Điểm nhiễu đều (Pu) · G0 | 1.932 | 0,277 (0,227–0,327) | 0,360 |
| Điểm nhiễu theo bề dày (Pt, 56 % điểm trong mask) · G0 | 1.932 | 0,214 (0,177–0,251) | 0,281 |
| Điểm nhiễu quanh box (Pb, 50 % điểm trong mask) · G0 | 1.932 | 0,209 (0,170–0,249) | 0,272 |

![C1 — cách đổi point → prompt](figs/fig_dev_c1.png)

**C1 (quy tắc khoá §2.5):** không cách G1 / G2 nào có KTC chênh so với G0 > 0 ở **cả hai** nhánh Pb và Pt → **giữ G0** (`chosen.config = G0`). G2_20 có điểm ước cao nhất (Pb 0,223 / Pt 0,227 vs G0 0,209 / 0,214) nhưng chênh nằm trong nhiễu; G1_5 / G2_5 (vùng nhỏ 5 %) kém rõ (≈ 0,12).
**Đọc nhanh:** (1) **box > điểm** rõ rệt (B0 0,466 vs P0 0,311 — KTC không chồng); (2) box nhiễu gần như không mất (0,456) → SAM 3 chịu được box lệch vừa; (3) điểm nhiễu mất ~1 / 3 so với điểm chuẩn — nửa số điểm nhiễu rơi ngoài mask vết mảnh; (4) mIoU tuyệt đối thấp (< 0,5 cả khi có box chuyên gia) — vết Hydro mảnh, IoU phạt nặng lệch vài pixel; clDice (theo xương) cao hơn ~0,1. Bảng cân bằng ≤ 60 lỗi / lớp (379 lỗi) cho B-n 0,488 — cùng kết luận.
**Tiếp:** `--part gold` **một lần** với G0 (Andy #905 "ok") — xếp sau EXP-033 trên GPU.

### 4.2 Phần `gold` — XONG, chấm MỘT LẦN (V0 [`results/gold.json`](results/gold.json); Andy #905; cấu hình G0 chọn từ dev, không đổi gì sau khi xem gold)
**Chạy:** 58 khung gold / **105 lỗi có mask** / **9 unit** (389 lỗi gold chỉ có box → bỏ qua, ghi `gold_defects_box_only_skipped`) · 1.820 prompt · 421 s · VRAM 2,1 GB.

![gold vs dev](figs/fig_gold_vs_dev.png)

| Gợi ý → SAM 3 | n | mIoU gold (KTC 95 %) | clDice | dev (so) |
|---|---|---|---|---|
| **Box chuyên gia (B0)** | 105 | **0,420** (0,351–0,562) | 0,570 | 0,466 |
| Box nhiễu (B-n) | 105 | 0,409 (0,334–0,556) | 0,544 | 0,456 |
| Điểm giữa (P0) | 105 | 0,271 (0,198–0,430) | 0,390 | 0,311 |
| Điểm nhiễu đều (Pu) · G0 | 315 | 0,236 (0,158–0,389) | 0,339 | 0,277 |
| Điểm nhiễu quanh box (Pb) · G0 | 315 | 0,195 (0,142–0,320) | 0,282 | 0,209 |
| Điểm nhiễu bề dày (Pt) · G0 | 315 | 0,165 (0,105–0,308) | 0,244 | 0,214 |
| **Điểm Qwen3-VL 4B trúng lỗi (Q-hit)** · G0 | 42 | 0,293 (0,152–0,495) | 0,424 | — |
| Điểm Qwen3-VL 2B trúng lỗi (Q-hit) · G0 | 38 | 0,242 (0,154–0,395) | 0,374 | — |
(Q-hit: điểm Qwen từ EXP-014 nằm trong lỗi — 4B trúng 42 / 105 lỗi, 2B 38 / 105; chỉ chấm lỗi được trúng.)

### 4.3 Tóm tắt kết luận (dev + gold)
1. **Box > điểm** khi làm prompt cho SAM 3 — thứ tự giống hệt dev và gold (B0 0,420 vs P0 0,271 trên gold); box nhiễu gần như không mất (0,409).
2. **Cách đổi point → prompt (G1 / G2) không hơn G0** (C1 trên dev) → pipeline giữ G0 (một điểm, không gộp vùng).
3. **Điểm Qwen thật trúng lỗi** cho mask ≈ điểm nhiễu tốt nhất (4B 0,293 · 2B 0,242), thấp hơn box rõ → hướng cải tiến FID-012: đổi point Qwen → **box** (Qwen box / box quanh điểm) trước SAM 3.
4. **Giới hạn:** gold chỉ **9 unit / 105 lỗi có mask** → KTC rộng (± 0,1); gold thấp hơn dev ~0,04–0,05 ở mọi gợi ý (nằm trong KTC). mIoU tuyệt đối < 0,5 kể cả box chuyên gia (vết Hydro mảnh); clDice cao hơn ~0,15.


### 4.0 Thử khô (trước khi chạy thật)
Chỉ có thử khô (kiểm đường ống, **không phải kết quả**):
| Tệp | Bản code | Nội dung | Ghi nhận |
|---|---|---|---|
| `results/dry20_dev.json` | v1.0 (GPU) | DEV20: 6 khung / 8 lỗi / 192 prompt | VRAM 1,8 GB, 101 s; lộ 2 vấn đề: (1) 8 lỗi quá ít để chọn; (2) σ theo box → 67 % điểm rơi ngoài mask → sửa ở v1.1 |
| `results/dry5_dev.json` | v1.1 (GPU) | 5 khung TRAIN / 6 lỗi / 396 prompt | VRAM 2,5 GB, 147 s (0,37 s / prompt); điểm trong mask: Pb 61 %, **Pt 83 %**; B-n IoU trung vị 0,79 |
| `results/fake_dry8_dev.json`, `fake_dry4_gold.json`, `fake_dry3_dev.json` | v1.1 (giả) | đường ống dev + gold + chạy tiếp | OK |
## 5. Kết luận
**ĐẠT** — C1 (chọn cách, §2.5) hoàn tất: giữ G0; C2 (báo gold một lần, §2.6) hoàn tất, theo lớp + KTC. Xem §4.3: box > điểm (dev + gold), giữ G0, điểm Qwen thật ≈ điểm nhiễu → đề xuất FID-012 đổi point → box trước SAM 3; gold 9 unit → KTC rộng.
## 6. Đánh giá, bài học

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.3 | 2026-10-18 | **DONE** — dev (454 khung / 644 lỗi, chọn G0) + gold một lần (Andy #905; 58 khung / 105 lỗi / 9 unit; B0 0,420 · P0 0,271 · Q-hit 4B 0,293); §4.1–§4.3 + 3 hình (`make_figs_dev.py`); báo ngay theo Andy #906 |
| v1.2 | 2026-10-18 | Andy #868: **viết lại toàn văn sạch** — nội dung = v1.1 đã duyệt (QĐ 47), không đổi thiết kế; thêm chi tiết phần `dev` (644 lỗi / 454 khung, 66 prompt / lỗi, 42.504 prompt), quy tắc chọn, phần gold, ghi dần + chạy tiếp, số thử khô GPU v1.1 (`dry5_dev.json`, 0,37 s / prompt → ~4,4 h) |
| v1.1 | 2026-10-18 | **APPROVED** — QĐ 47 (Andy #854): E1–E6 từ CONS-031 §2d (toàn bộ mask TRAIN + bảng con ≤ 60; 2 nhánh nhiễu Pb / Pt; Pu; chọn G thắng cả 2 nhánh; Q-hit kèm tỉ lệ trúng; IoU box nhiễu); thử khô GPU v1.0 lộ 2 vấn đề |
| v1.0 | 2026-10-18 | **APPROVED** — Andy #841: bỏ G3 ở P2a; nhiễu σ 0,25 × cạnh ngắn box, 3 lần, box ±10 %; G1 {5, 10, 20} %; không CONS riêng |
| v0.3 | 2026-10-18 | Andy #840: thêm nhánh Q-hit; truy vết 6 CONS; chỉ chấm lỗi có mask |
| v0.2 | 2026-10-18 | Andy #832: viết lại theo FID-012 v1.3 P2a — bỏ A0 (đã ở EXP-030), hạt chuyên gia có nhiễu, G0–G3, K + LineVue → P2b |
| v0.1 | 2026-10-17 | Kế hoạch — Andy #699 ý 4 (point Qwen → box → SAM 3) + #696 (kiểm "chỉ mask") |

## 8. Câu hỏi — đã chốt
| # | Câu | Chốt |
|---|---|---|
| 1 | G3 trên Hydro | bỏ ở P2a, thử ở P2b LineVue (Andy #841) |
| 2 | Nhiễu | Pb σ 0,25 × cạnh ngắn box + Pt σ 0,5 × độ dày mask, 3 lần; box ±10 %; + Pu (QĐ 47) |
| 3 | Cỡ box G1 / G2 | 5 / 10 / 20 % cạnh ngắn ảnh (Andy #841) |
| 4 | Tập chọn | toàn bộ mask TRAIN + bảng con ≤ 60 / lớp (QĐ 47) |
| 5 | Tư vấn | đã có 6 CONS + CONS-031 phần B |
