# LVL-EXP-044 — Qwen F8.1 chạy thật: xác minh vùng (V1-rank) trên bản đồ F3 đã sửa + dev mới F8.5
ID: LVL-EXP-044 | Version: v0.4 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-P1-002 (VLM mở họ Qwen tại chỗ) · SRS-CS-005 / 008 · [3 slide James](../../docs/records/source/20261009_james_slides/all.jpg) ô 3 (VLM tìm vật) · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.1 (luật V1-rank ghi trước, Andy #1456) + §3.8 bước 1 ("F8.1 README nếu Q0 đạt") · [EXP-041](../LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4e (Q0 PASS) + §4f (Q3 mốc) · QĐ 96 / 99 / 100 · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) bước 1 / 10
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-044 -- python experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/exp044.py <buoc>` (code viết sau khi có định dạng đầu ra F3 — dùng lại `exp041.q3_gpu` / `q3_score`) | Phần nặng: `runs/LVL-EXP-044/` (ngoài git)

> **Điều kiện chạy (chưa đủ):** (1) README này APPROVED · (2) bản đồ **F3** đã chạy (EXP F3, cần F0 khoá + Andy audit B1) · (3) **F8.5** dev mới 20–30 ảnh Andy vẽ mù (RPT-025 Q2) · (4) trong hạn F8.0 + F8.1 (4–6 ngày làm việc từ Q0 22/10 → **28–30/10**, Q13). Thiếu (3) khi tới hạn → chạy trên gold v1 dev, ghi "dev gold v1 lần N", **không kết luận**.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Qwen **không tìm** được vùng (Q1 FAIL) nhưng **nhận dạng** được vùng khoanh sẵn (Q0 PASS 0,783). Câu hỏi quyết của nhánh Qwen: dùng điểm Qwen làm **điểm thứ hai** cho đề xuất của bản đồ F3 (luật V1-rank ghi trước) có làm nháp **tốt hơn chỉ bản đồ** không? |
| Chỉ số | Box không có điểm tin cậy chung (bảng E10): **P / R / F1 tìm vùng @ IoU 0,3** (không lớp, ghép 1-1) + phụ @ 0,5; **ΔP, ΔF1 cặp** (V1-rank − chỉ bản đồ, cùng đề xuất, cùng K = 3), KTC 95 % bootstrap theo đơn vị vật lý · nháp trên ảnh lành · FN do Qwen theo lớp (spaced strand riêng) · AUROC `s` trên đề xuất · giây / ô, giây / ảnh |
| Đầu vào | Đề xuất bản đồ **F3** top 10 / ảnh trên (a) **F8.5** dev mới (chính) · (b) 50 ảnh gold v1 dev (phụ) |
| Đầu ra | `s` Qwen mỗi đề xuất · bảng cấu hình · quyết PASS / FAIL / INCONCLUSIVE |
| Độ chính xác / Ổn chưa / Cải thiện | (điền khi chạy) |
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
| **V1-rank K = 3 (chính)** | −0,049 [−0,106; 0,000] | −0,024 [−0,054; 0,000] | **FAIL** (cận trên ΔP < +0,10) |
| cổng `s ≥ t` | −0,038 [−0,186; +0,103] | −0,069 [−0,139; −0,010] | FAIL |
| chỉ `s` | −0,098 [−0,242; +0,017] | −0,048 [−0,120; +0,008] | FAIL |
- AUROC `s` trên đề xuất F3: **0,610** [0,423; 0,785] (29 trúng / 60 trượt) — thấp hơn Q0 0,783 (ô lý tưởng) và Q3 0,670 (bản đồ cũ).
- **Map score vs Map + Qwen — khả năng xếp hạng trên cùng 89 đề xuất** (AUROC trúng / trượt gold, Andy #1485): map **0,653** [0,514; 0,801] · map + Qwen (V1) **0,653** [0,516; 0,793] · Δ(V1 − map) **0,000** [−0,118; +0,119] · chỉ Qwen 0,610, Δ(Qwen − map) −0,043 [−0,285; +0,181] → **Qwen không thêm thông tin xếp hạng ngoài map score** trên tập này.
- F3 hai tầng để lại **ít đề xuất / ảnh** (61 / 89 nằm sẵn trong top 3) → xếp lại hầu như không có chỗ; K = 5 giống hệt.
- **Qwen nghiêng hẳn về NO trên đề xuất F3:** trung vị `s` = 0,041; chỉ 16 / 89 đề xuất có `s` ≥ 0,5 — kể cả vùng trúng gold thường `s` ≈ 0 (hình ví dụ). Khác Q0 (ô quanh vết đã biết).

![AUROC xếp hạng + P / R / F1](figs/ranking.png)
![Ví dụ đề xuất F3 với hạng map và điểm Qwen](figs/examples.png)

## 5. Kết luận (dev — KHÔNG phải kết luận chính thức)
- Trên gold v1 dev, **Qwen làm điểm thứ hai không cải thiện** đề xuất bản đồ F3 B0 — cả 4 cách dùng `s` kém hơn hoặc bằng chỉ bản đồ; theo luật FID = **FAIL (dev gold v1, lần đầu trên F3)**.
- Giới hạn: tập chính F8.5 **chưa có** · gold v1 sinh từ bản đồ cũ (CA-044) · chỉ 27 ảnh có đề xuất · F3 mới là B0 (chưa B1).
- Hệ quả đề xuất (Andy quyết): (a) **dừng** F8.1 với thiết lập này, không mở F8.2 / F8.3 · hoặc (b) giữ tới khi có F8.5 (cùng code, chạy lại ~1 phút) rồi quyết trong hạn 28–30/10.

## 6. Câu hỏi cho Andy
| Q | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Tập chính = F8.5 (vẽ mù), gold v1 = phụ? | **Có** (FID §3.9) |
| Q2 | Nguồn ảnh F8.5 (RPT-025 Q2) | `hold` sạch theo dHash + khác nhóm, 20–30 ảnh, `SPLIT_UNVERIFIED` |
| Q3 | Tiêu chí §2.3 + cấu hình §2.2 (đã ghi trước #1456) | Duyệt |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Kế hoạch (RPT-025 bước 1, Andy #1482); chưa code / chưa GPU |
| v0.4 | 2026-10-23 | AUROC xếp hạng map vs map + Qwen (Andy #1485) · 2 hình · `report_v0.4.docx` (Andy #1487) |
| v0.3 | 2026-10-23 | APPROVED (Andy #1484 "làm đi, thử nghiệm ra kết quả"); chạy trên bản đồ EXP-046 (S4 hai tầng, B0) + **chỉ gold v1 dev** (F8.5 chưa có → không kết luận) |
| v0.2 | 2026-10-23 | Bỏ phần chép luật FID (V1-rank, luật quyết) → trỏ FID-017 §3.9; chỉ giữ thông số lần chạy (Andy #1483, CA-045) |
