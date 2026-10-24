# LVL-EXP-049 — F8.2 P1: Qwen few-shot (1 dương + 1 âm) xếp hạng đề xuất bản đồ cũ S3 + S4 + S5
ID: LVL-EXP-049 | Version: v1.1 | Status: DONE | Date: 2026-10-24
Truy vết: SRS-P1-002 (VLM mở họ Qwen tại chỗ) · SRS-CS-005 / 008 · [FID-017 v1.3](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 **F8.2 P1 few-shot** (mở theo QĐ 106: F8.1b PASS dev) · [RPT-025 v0.3](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §2d **D2** · QĐ 105 (GT2) · Andy #1533 "quay lại tiếp tục kế hoạch"
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-049 -- python experiments/LVL-EXP-049_20261024_F82_QWEN_FEWSHOT_XEP_HANG/exp049.py <bước>` (code viết sau khi README APPROVED) | Phần nặng: `runs/LVL-EXP-049/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Cho Qwen xem **1 ví dụ dương + 1 ví dụ âm** trước khi hỏi vùng đề xuất có làm điểm `s` **xếp hạng tốt hơn** zero-shot không (F8.1b hiện ΔAUROC +0,041) |
| Chỉ số | Chính: **ΔAUROC xếp hạng** đề xuất trúng / trượt GT2 (V1-rank few-shot − V1-rank zero-shot, cùng đề xuất) · phụ: AUROC `s`, F1 @ IoU 0,3 K = 3 / 5, recall spaced strand (GT1), nháp / ảnh Good |
| Đầu vào | 50 ảnh gold_dev · đề xuất **bản đồ cũ S3 + S4 + S5 top 10 / ảnh** (EXP-041 `_q3_props`, 404 đề xuất) · Qwen3-VL-4B NF4 (như Q0 / Q3) |
| Đầu ra | `s` few-shot mỗi đề xuất → `runs/LVL-EXP-049/qwen_fs.jsonl` |
| Độ chính xác | AUROC xếp hạng V1: zero-shot **0,682** → few-shot **0,670**, Δ **−0,013 [−0,055; +0,029]** · AUROC `s`: 0,673 → 0,645 · F1 GT2 V1 K3 0,378 → 0,383, K5 0,423 → 0,436 · spaced K5 0,694 → 0,722 |
| Ổn chưa | **INCONCLUSIVE** (luật `decide_ranking`, GT2; GT1 / A_strict cùng kết luận) — few-shot không tăng xếp hạng có ý nghĩa |
| So với model nào | Qwen zero-shot Q3 (cùng 404 đề xuất bản đồ cũ S3 + S4 + S5) |
| Cải thiện | → RPT-025 (kế hoạch) |

## 1. Mục tiêu
Đo một cách hỏi trong hàng F8.2 (FID §3.9, thứ tự GPT T9: "few-shot 1 dương + 1 âm lấy từ `train_fit`"). Không trả lời: Qwen tự tìm box (đã dừng) · lọc (F8.1a) · "Qwen ≥ 0,35" (chỉ gold_final).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
| Mục | Giá trị |
|---|---|
| Ví dụ dương | **1 vết `spaced_strand`** nhãn người duyệt ở `projects/linevue/data/labels/reviewed/s1b002.json`, ảnh `train_fit` **`inspection_22`** — lượt quay **duy nhất** trong nhãn đã duyệt **không** có trong gold_dev (FID: không cùng `run` với tập chấm). Ô cắt như Q0 biến thể M (vuông 4× cạnh box, khung đánh dấu) |
| Ví dụ âm | 1 ô trên dải cáp của **cùng ảnh** đó, cùng cỡ ô, **không chạm** box nhãn nào (IoA < 0,1), seed 49 |
| Câu hỏi | Câu Q0 M (giữ nguyên) + tiền tố: ảnh 1 = "example WITH a defect" · ảnh 2 = "example WITHOUT a defect" · ảnh 3 = vùng cần hỏi; `s = σ(log P(YES) − log P(NO))` như Q0 |
| Kết hợp | **V1-rank** (trung bình hạng `rank_pct` bản đồ và hạng `s`) — đúng luật F8.1b; K = 3 chính, K = 5 phụ |
| Thước | GT2 (QĐ 105) chính · GT1 / A_strict độ nhạy |
| **Tiêu chí (luật `decide_ranking` của F8.1b áp cho cặp few-shot − zero-shot)** | **PASS** = cận dưới KTC ΔAUROC xếp hạng (V1 few-shot − V1 zero-shot) > 0 **và** cận trên ΔF1 K3 ≥ 0 **và** Δ recall spaced strand ≥ −0,05 · **FAIL** = cận trên ΔAUROC < 0 hoặc cận trên ΔF1 < 0 · còn lại **INCONCLUSIVE** |
| KTC | bootstrap 2.000 lần theo đơn vị vật lý, seed 49 |
| Giới hạn ghi trước | dev 50 ảnh đã dùng ≥ 15 lần (`SPLIT_UNVERIFIED`) · ví dụ dương là spaced strand → có thể nghiêng về lớp này (báo recall theo lớp) · 1 cặp ví dụ = rủi ro phụ thuộc ví dụ (không thử nhiều cặp trong EXP này) |

### Kiểm trước (K)
| K | Kiểm |
|---|---|
| K-49a | Ảnh ví dụ không thuộc gold_dev / gold_final / task 38 F8.5; `run` ≠ mọi `run` của gold_dev |
| K-49b | Tái lập zero-shot: chạy lại 20 đề xuất Q3 không ví dụ → lệch `s` ≤ 1e-3 so `q3_qwen.jsonl` (cùng NF4) — lệch hơn → dừng |
| K-49c | Ghi model + lượng tử + câu sha256 + sha256 2 ô ví dụ + nguồn đề xuất |

## 3. Cách chạy
`examples` (CPU: chọn + cắt 2 ô ví dụ, K-49a) → `qwen_gpu` (NF4, 404 đề xuất × 3 ảnh / lượt; ước ~2–3 s / đề xuất → **~15–20 phút**, 0 USD; K-49b đầu bước) → `score` (CPU). Không chạy gì trên `inspection_14` / gold_final / ảnh task 38.

## 4. Kết quả
### 4a. Ví dụ few-shot (V0, `examples`, [results/examples.json](results/examples.json))
- **Dương:** vết `spaced_strand` Andy đã duyệt, ảnh `train_fit` `inspection_22` (lượt duy nhất ngoài gold_dev có nhãn duyệt) — ô 4× + khung đỏ như Q0 M.
- **Âm — LỆCH README §2 (ghi rõ):** mọi ô 4× trên cùng ảnh đều lộ vết hở sợi bên cạnh (thử 20.000 vị trí: ô cắt không chạm nhãn + box ≥ 80 % trong mask cáp → không có) → lấy ô cáp từ **ảnh Andy xác minh `lanh` (task 39)**; ảnh đó thuộc lượt có trong gold_dev (lệch K-49a cho ô âm). Lý do: ô âm có vết sẽ dạy sai Qwen.
![Ví dụ few-shot: dương (trái) · âm (phải)](figs/examples.png)
### 4b. Kết quả GPU (V0 2026-10-24 04:11–04:17 UTC, [results/f82.json](results/f82.json) · [results/f82.md](results/f82.md))
- **K-49b PASS:** 20 đề xuất zero-shot chạy lại, lệch `s` = 0,0 ([results/k49b.json](results/k49b.json)). 404 lượt few-shot (3 ảnh / lượt), ~5 phút GPU, NF4.

| Cấu hình (GT2) | F1 | P · R | spaced (GT1) | nháp / 25 ảnh Good |
|---|---|---|---|---|
| bản đồ top 3 | 0,363 | 0,48 · 0,29 | 0,444 | 15 |
| + Qwen zero-shot V1 K3 | 0,378 | 0,50 · 0,30 | 0,417 | 15 |
| **+ Qwen few-shot V1 K3** | **0,383** | 0,51 · 0,31 | 0,444 | 15 |
| bản đồ top 5 | 0,391 | 0,39 · 0,39 | 0,611 | 25 |
| + Qwen zero-shot V1 K5 | 0,423 | 0,42 · 0,43 | 0,694 | 25 |
| **+ Qwen few-shot V1 K5** | **0,436** | 0,43 · 0,44 | **0,722** | 25 |

| Cặp few-shot − zero-shot (GT2) | Giá trị [KTC 95 %] |
|---|---|
| **ΔAUROC xếp hạng V1** | **−0,013 [−0,055; +0,029]** |
| ΔAUROC `s` | −0,028 [−0,098; +0,045] |
| ΔF1 K3 · K5 | +0,005 [−0,049; +0,054] · +0,012 [−0,019; +0,045] |
| Δ spaced K3 · K5 | +0,028 · +0,028 |
![Few-shot vs zero-shot](figs/f82.png)

## 5. Kết luận: KHÔNG ĐẠT (INCONCLUSIVE theo luật — không đạt tiêu chí PASS §2)
- **KHÔNG ĐẠT** tiêu chí PASS §2 (luật trả INCONCLUSIVE: KTC chứa 0 — chưa chứng minh được cải thiện, không gọi là "không hiệu quả").
- Cho Qwen xem 1 ví dụ dương (hở sợi) + 1 âm **không** làm điểm `s` phân biệt tốt hơn (AUROC `s` 0,673 → 0,645, KTC chứa 0); F1 nhích +0,005 / +0,012 trong nhiễu. Không đủ bằng chứng để thay zero-shot.

## 6. Đánh giá, bài học
- Một cặp ví dụ là **spaced strand** → có thể nghiêng về lớp này (spaced +0,028) nhưng giảm phân biệt chung — 1 cặp ví dụ quá ít / quá đặc thù; mở rộng (nhiều cặp theo lớp) cần nhãn duyệt ngoài lượt gold_dev — hiện chỉ `inspection_22`.
- Ô âm phải lấy từ ảnh Andy xác minh (lệch K-49a, §4a) — ô âm cùng ảnh luôn lộ vết.
- Dev 50 ảnh dùng ≥ 15 lần (`SPLIT_UNVERIFIED`).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-24 | Chạy xong (chuỗi đêm, QĐ 111): §0 / §4b / §5 / §6 — **INCONCLUSIVE**; hình `f82.png` · `report_v1.1.docx` |
| v1.0 | 2026-10-24 | **APPROVED** — Andy #1558 "đồng ý duyệt hết chạy gpu tối nay" (QĐ 111); code + GPU theo §2 / §3 không đổi |
| v0.1 | 2026-10-24 | Kế hoạch (RPT-025 §2d D2, Andy #1533); chờ Andy duyệt trước code / GPU |
