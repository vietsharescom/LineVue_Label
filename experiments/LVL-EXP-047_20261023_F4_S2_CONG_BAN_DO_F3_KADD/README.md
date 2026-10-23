# LVL-EXP-047 — F4 gộp GPT S2 + bản đồ F3: chọn K_add trên dev (mục tiêu A — vai trò của bản đồ)
ID: LVL-EXP-047 | Version: v0.1 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-ST1-002 / 003 · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.4 F4 (**luật trùng, K_add, log — ở đó**) + §3.8 bước 2 ("F4 K_add trên dev") + §3.6 mục 2 (A) · [EXP-046](../LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) (bản đồ F3) · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) §2c C1 · QĐ 102 (Andy #1488 duyệt thứ tự)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-047 -- python experiments/LVL-EXP-047_20261023_F4_S2_CONG_BAN_DO_F3_KADD/exp047.py` (CPU, 0 USD) | Phần nặng: không

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Bản đồ có **thêm vết mà GPT S2 bỏ sót** không, và thêm bao nhiêu box / ảnh (`K_add`) là vừa? (FID §3.4) |
| Chỉ số | P / R / F1 tìm vùng @ 0,3 · ΔF1 cặp so S2 (bootstrap đơn vị) · recall vết gold không do S1 / S2 đề xuất · FP thêm trên ảnh lành |
| Ổn chưa / Cải thiện | (§4) |

## 1. Lần chạy này
| Mục | Giá trị |
|---|---|
| S2 | cache EXP-038 `gpt_crop.jsonl` (75 box / 50 ảnh, không gọi API) |
| Bản đồ | **F3 S4 hai tầng** (EXP-046, top 10 / ảnh, 89 đề xuất / 27 ảnh) · đối chiếu **bản đồ cũ** (S3–S5 hợp + NMS theo `rank_pct`, top 10 — như Q3) |
| Gộp | `src/lvl/fuse.py` `add_map` (luật trùng FID §3.4) + 6 test T4 (`tests/test_lvl_fuse.py`) |
| Dev | 50 ảnh gold v1 — **vết gold sinh từ S1 / S2 / bản đồ cũ** (CA-044) → chỉ chọn K_add, không tuyên bố thắng |

## 4. Kết quả (V0, 2026-10-23 12:15 UTC, [results/f4.json](results/f4.json) · [results/f4.md](results/f4.md))
| Cấu hình | Nháp | TP | P | R | F1 | ΔF1 so S2 [KTC 95 %] | Nháp thêm / ảnh Good (114 ảnh kiểm riêng) |
|---|---|---|---|---|---|---|---|
| **GPT S2** (mốc) | 75 | 58 | 0,773 | 0,309 | 0,441 | — | — |
| **S2 + F3, K_add = 1** | 99 | 66 | 0,667 | 0,351 | **0,460** | **+0,019** [−0,013; +0,059] | **0,26** |
| S2 + F3, K_add = 2 | 110 | 67 | 0,609 | 0,356 | 0,450 | +0,009 [−0,033; +0,057] | 0,37 |
| S2 + F3, K_add = 3 | 115 | 68 | 0,591 | 0,362 | 0,449 | +0,008 [−0,037; +0,059] | 0,45 |
| S2 + bản đồ cũ, K = 1 | 123 | 79 | 0,642 | 0,420 | 0,508 | +0,067 [+0,012; +0,130] | ~1 / ảnh (5 / 5 ảnh Good dev) |
| S2 + bản đồ cũ, K = 3 | 210 | 103 | 0,491 | 0,548 | 0,518 | +0,077 [−0,022; +0,179] | 3 / ảnh |
- **Bản đồ F3 thêm được vết GPT bỏ sót**: K = 1 thêm **8 TP** (recall 0,309 → 0,351), F1 cao nhất trong các K của F3; KTC ΔF1 còn chứa 0 (50 ảnh). Thêm nữa (K = 2–3) chỉ thêm 1–2 TP mà tăng FP.
- **Bản đồ cũ "thắng" trên gold v1 là vòng tròn** (CA-044): recall vết gold **không** do S1 / S2 đề xuất (n = 128, gần như toàn bộ từ bản đồ cũ) — bản đồ cũ 0,17–0,35 vs F3 0,07–0,09; đổi lại bản đồ cũ thêm ~1 FP trên **mỗi** ảnh lành.
- **Chọn trên dev (FID §3.4): `K_add = 1` với bản đồ F3** — F1 cao nhất + FP / ảnh Good thấp (0,26) + 1 gợi ý / ảnh. Ghi vào cấu hình khi lập lô CVAT; **không tuyên bố** "S2 + bản đồ tốt hơn S2" (so sánh A chỉ trên gold_final, FID §3.6).
- Quan sát: cache S2 cũ có box **phủ gần cả dải cáp** (hình ví dụ cột 4) — bộ lọc "cả cáp" của F2 (`gpt_region.postprocess`) sẽ loại; cache EXP-038 chưa qua lọc này.

![ΔF1 và nháp thêm trên ảnh lành theo K_add](figs/kadd.png)
![Ví dụ box bản đồ F3 thêm trúng vết S2 bỏ sót](figs/examples.png)

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Chạy (Andy #1488) + 2 hình + `report_v0.1.docx` |
