# LVL-EXP-050 — F8.2-S2: Qwen nhận diện vùng trên chính ảnh dải S2 (đường ảnh GPT S2) — GPT + heatmap
ID: LVL-EXP-050 | Version: v1.1 | Status: DONE | Date: 2026-10-24
Truy vết: SRS-P1-002 (VLM mở họ Qwen tại chỗ) · SRS-CS-005 / 008 · [FID-017 v1.5](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 **F8.2-S2** (QĐ 109 — ngoại lệ "không áp cho GPT S2", chỉ cho phép đo này) · [RPT-025 v0.7](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §0 việc **3b** · QĐ 105 (GT2) · Andy #1542 "Qwen chưa được kiểm thật sự trên GPT S2 image path" · Andy #1545
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-050 -- python experiments/LVL-EXP-050_20261024_F82_S2_QWEN_NHAN_DIEN_TREN_DAI_S2/exp050.py <bước>` (code viết sau khi README APPROVED) | Phần nặng: `runs/LVL-EXP-050/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Qwen là **bộ nhận diện vết khi có vùng tốt** (QĐ 109). Đã thử: Q1 = Qwen **tự tìm** box trên dải S2 (F1 ≤ 0,09) · Q3 = Qwen chấm box S2 bằng **ô cắt ảnh gốc** (lọc S2 FAIL). **Chưa thử:** Qwen chấm vùng **trên chính ảnh dải S2** (cắt dải cáp → ×2 LANCZOS — ảnh GPT đã nhìn). Câu hỏi: đường ảnh S2 có làm `s` của Qwen **phân biệt / xếp hạng tốt hơn** đường ô ảnh gốc không? |
| Chỉ số | Chính: **ΔAUROC** `s` (trúng / trượt GT2) giữa **`s_S2path`** (mới) và **`s_Q3`** (đã có, ô ảnh gốc) **trên cùng vùng** · phụ: ΔAUROC xếp hạng V1-rank (map + `s`) · F1 K 3 / 5 · recall spaced strand · nháp / ảnh Good |
| Đầu vào | 50 ảnh gold_dev · vùng = **GPT + heatmap**: 75 box GPT S2 (`runs/LVL-EXP-038/gpt_crop.jsonl`) + đề xuất bản đồ cũ S3 + S4 + S5 top 10 / ảnh (EXP-041 `_q3_props`) — **cùng tập vùng** mà Q3 đã có `s_Q3` · Qwen3-VL-4B NF4 |
| Đầu ra | `s_S2path` mỗi vùng → `runs/LVL-EXP-050/qwen_s2path.jsonl` |
| Độ chính xác | AUROC `s` 479 vùng (GT2): ô ảnh gốc Q3 **0,721** → dải S2 V-mark 0,729 (Δ +0,008 [−0,035; +0,051]) · **V-crop 0,739 (Δ +0,018 [−0,009; +0,045])** · vùng bản đồ 0,673 → 0,692 (crop) · box GPT 0,60 → 0,40–0,52 (chỉ 8 box trượt — không tin cậy) |
| Ổn chưa | **INCONCLUSIVE** cả 2 biến thể, cả 3 thước — chưa chứng minh đường ảnh S2 tốt hơn ô ảnh gốc |
| So với model nào | Qwen trên ô ảnh gốc (Q3), cùng 479 vùng |
| Cải thiện | → RPT-025 (kế hoạch) |

## 1. Mục tiêu
Kiểm câu Andy nêu (#1542): Qwen chưa được đo thật trên đường ảnh GPT S2. Không trả lời: Qwen tự tìm box (đã dừng) · thay GPT bằng Qwen làm nguồn đề xuất.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
| Mục | Giá trị |
|---|---|
| Ảnh dải S2 | đúng như GPT S2 / Q1: cắt `crop_xyxy` dải cáp (`cable_map_full.csv`) → ×2 LANCZOS, **không xoay** (= `exp041.qs2_gpu` biến thể QS2, cỡ bội 32) |
| Vùng → toạ độ dải | box ảnh gốc → trừ góc crop → ×2; vùng nằm ngoài dải (IoA với dải < 0,5) → **loại khỏi cả hai nhánh** (báo số loại) |
| Biến thể (ghi trước, 2) | **V-mark** = cả ảnh dải, khung đánh dấu mảnh quanh vùng (như Q0 M) · **V-crop** = ô vuông 4× cạnh dài vùng **cắt trong ảnh dải** (đã ×2) + khung đánh dấu |
| Câu hỏi | câu Q0 M nguyên văn (`exp041.Q0_PROMPTS["M"]`); `s = σ(log P(YES) − log P(NO))` |
| **Tiêu chí chính (mỗi biến thể)** | **PASS** = cận dưới KTC ΔAUROC (`s_S2path` − `s_Q3`, cùng vùng, GT2) > 0 · **FAIL** = cận trên < 0 · còn lại **INCONCLUSIVE**. Biến thể **PASS** → chạy luật F8.1b (`decide_ranking`) trên ensemble với `s_S2path` |
| KTC | bootstrap 2.000 lần theo đơn vị vật lý, seed 50, ghép cặp (cùng vùng) |
| Giới hạn ghi trước | dev 50 ảnh dùng ≥ 15 lần (`SPLIT_UNVERIFIED`) · `s_Q3` có từ trước → so sánh ghép cặp hợp lệ nhưng cùng tập dev · 2 biến thể → báo cả hai, không chọn sau khi xem |

### Kiểm trước (K)
| K | Kiểm |
|---|---|
| K-50a | Ảnh dải tái lập: kích thước dải = `design_wh` đã ghi trong `qs2_qwen.jsonl` (QS2_nf4) cho cùng ảnh |
| K-50b | Tái lập `s_Q3`: 20 vùng chạy lại theo cách Q3 → lệch ≤ 1e-3 (cùng NF4) — lệch hơn → dừng |
| K-50c | Ghi model + lượng tử + câu sha256 + biến thể + toạ độ vùng trên dải + nguồn vùng (gpt / map) |

## 3. Cách chạy
`regions` (CPU: dựng tập vùng + toạ độ dải, K-50a) → `qwen_gpu` (NF4; ~479 vùng × 2 biến thể ≈ 960 lượt × ~1,3 s ≈ **~20–25 phút**, 0 USD; K-50b đầu bước) → `score` (CPU, GT2 / GT1 / A_strict). Không chạy gì trên `inspection_14` / gold_final / ảnh task 38.

## 4. Kết quả (V0 2026-10-24 03:59 / 04:17–04:28 UTC, [results/regions.json](results/regions.json) · [results/s2path.json](results/s2path.json) · [results/s2path.md](results/s2path.md))
- **K-50a PASS** 50 / 50 (kích thước dải = `qs2_qwen.jsonl`) · **K-50b PASS** lệch `s` 0,0 ([results/k50b.json](results/k50b.json)) · 479 vùng (75 GPT + 404 bản đồ), 0 bị loại · 958 lượt, ~11 phút GPU.

| Thước · biến thể | AUROC `s` ô ảnh gốc (Q3) | AUROC `s` dải S2 | **ΔAUROC [KTC]** | Quyết |
|---|---|---|---|---|
| GT2 · mark | 0,721 | 0,729 | +0,008 [−0,035; +0,051] | INCONCLUSIVE |
| GT2 · **crop** | 0,721 | **0,739** | **+0,018 [−0,009; +0,045]** | INCONCLUSIVE |
| GT1 · crop | 0,705 | 0,724 | +0,019 [−0,008; +0,045] | INCONCLUSIVE |
| A_strict · crop | 0,707 | 0,725 | +0,018 [−0,010; +0,043] | INCONCLUSIVE |
- Theo nguồn (GT2, crop): vùng bản đồ 0,673 → **0,692** · box GPT S2 0,605 → 0,403 (n 75, **67 trúng / 8 trượt** → AUROC trên 8 mẫu âm rất bất định).
![Qwen trên dải S2 vs ô ảnh gốc](figs/s2path.png)

## 5. Kết luận: KHÔNG ĐẠT (INCONCLUSIVE theo luật — không đạt tiêu chí PASS §2)
- **KHÔNG ĐẠT** tiêu chí PASS §2 (luật trả INCONCLUSIVE: KTC chứa 0 — chưa chứng minh được cải thiện, không gọi là "không hiệu quả").
- Nhìn đúng ảnh dải S2 (đường GPT) **không** làm Qwen nhận diện tốt hơn ô ảnh gốc một cách có ý nghĩa; biến thể crop nhích +0,018 (KTC chứa 0), chủ yếu trên vùng bản đồ. Không có lý do đổi đường ảnh cho Qwen.

## 6. Đánh giá, bài học
- Box GPT S2 trên GT2 gần như đều trúng (67 / 75) → không đo được Qwen "lọc" box GPT trên tập này; cần tập có nhiều box GPT sai hơn (task 38 / lô mới).
- V-mark (cả dải) kém V-crop: dải dài → vùng nhỏ trên ảnh lớn bị thu nhỏ khi vào Qwen.
- Dev 50 ảnh dùng ≥ 15 lần (`SPLIT_UNVERIFIED`).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-24 | Chạy xong (chuỗi đêm, QĐ 111): §0 / §4 / §5 / §6 — **INCONCLUSIVE**; hình `s2path.png` · `report_v1.1.docx` |
| v1.0 | 2026-10-24 | **APPROVED** — Andy #1558 "đồng ý duyệt hết chạy gpu tối nay" (QĐ 111); code + GPU theo §2 / §3 không đổi |
| v0.1 | 2026-10-24 | Kế hoạch (QĐ 109 F8.2-S2, RPT-025 v0.7 việc 3b; Andy #1542 / #1545); chờ Andy duyệt trước code / GPU |
