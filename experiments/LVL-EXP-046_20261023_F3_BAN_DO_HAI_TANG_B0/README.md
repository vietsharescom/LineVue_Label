# LVL-EXP-046 — F3 bản đồ bất thường ngưỡng hai tầng trên kho B0 (bản đồ EXP-031 đã lưu, CPU)
ID: LVL-EXP-046 | Version: v0.3 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-CS-005 · SRS-ST1-002 · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.3 F3 + T3 (**luật: kho, hiệu chỉnh, hai tầng, lọc dài, phép đo, luật dừng — ở đó, không chép lại**) · [EXP-031](../LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) (bản đồ) · [RPT-025](../../docs/records/reports/LVL-RPT-025_20261023_KE_HOACH_UU_TIEN_QWEN_FID017/README.md) bước 4 / 9 · Andy #1484 "làm đi, thử nghiệm ra kết quả"
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-046 -- python experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/exp046.py` | Phần nặng: `runs/LVL-EXP-046/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-017 §3.3 F3 — vòng **B0** (chưa có B1: Andy chưa audit) |
| Chỉ số | theo FID §3.3 (P / R@3 / F1 tìm vùng @ 0,3, recall@3 vết không do bản đồ, FPR ảnh + FP / ảnh Good theo `run`) |
| Ổn chưa / Cải thiện | (§4) |

## 1. Lần chạy này — dữ liệu (V0) và lệch FID
| Mục | Giá trị |
|---|---|
| Bản đồ | `runs/LVL-EXP-031/maps_dinov2_full.npz` (S3) · `maps_patchcore.npz` (S4), lưới 23 × 42, kho = B0 526 ảnh good `train_fit` · AnomalyCLIP (S5) = đối chứng, không dùng |
| Hiệu chỉnh | 58 ảnh good để riêng của EXP-030 **trừ 17 ảnh chung nhóm với kho** (luật tầng 2) → **41** |
| Ảnh lành kiểm riêng | **114** ảnh good `train_dev` không thuộc gold_dev, 0 chung nhóm với kho, 11 lượt quay |
| Dev | 50 ảnh gold v1 (188 vết; **58 vết không do bản đồ đề xuất** — FID ước 62) |
| Code | `src/lvl/anomaly_region.py` + 7 test T3 (gồm **T3 b: tái lập đúng box S3 / S4 EXP-038 trên 50 ảnh**) |
| **Lệch FID** | D1 hiệu chỉnh + ảnh lành kiểm riêng = **nhãn khách "good", chưa Andy xác minh** (FID: "đã xác minh") · D2 T3 (a) "chạy model hai lần" **chưa làm** — dùng bản đồ đã lưu, không chạy lại DINOv2 / PatchCore · D3 chưa có B1 / B2 |

## 4. Kết quả (V0, 2026-10-23 11:46 UTC, [results/f3.json](results/f3.json) · [results/f3.md](results/f3.md))
| Cấu hình (B0) | P | R@3 (gold v1) | F1 | R@3 vết không do bản đồ (n = 58) | FPR ảnh, 114 Good [KTC theo run] | FP / ảnh Good | Luật dừng |
|---|---|---|---|---|---|---|---|
| S4 PatchCore, cũ (phân vị / ảnh) | 0,383 | 0,287 | 0,328 | 0,052 | 1,00 | 2,94 | (mốc) |
| **S4, hai tầng (chọn)** | **0,443** | 0,144 | 0,217 | **0,086** | **0,26** [0,11; 0,45] | **0,45** (−85 %) | ✅ |
| S3 DINOv2, hai tầng | 0,357 | 0,080 | 0,130 | 0,034 | 0,11 [0,03; 0,24] | 0,18 (−94 %) | ✅ |
| S3 + S4 hợp, hai tầng | 0,403 | 0,144 | 0,212 | 0,069 | 0,32 [0,18; 0,50] | 0,56 | — (FPR > 0,30) |
- Ngưỡng hai tầng **đạt mục tiêu F3**: ảnh lành gần như không còn nháp (dev 5 ảnh Good: 15 → 0; 114 ảnh Good: FP / ảnh 2,94 → 0,45). Lọc dài không đổi gì đáng kể.
- **R@3 trên gold v1 giảm một nửa** (0,287 → 0,144) — **đọc thận trọng (CA-044):** 126 / 188 vết gold v1 sinh ra từ chính cách cũ (phân vị / ảnh) → cách cũ được lợi. Trên **58 vết không do bản đồ đề xuất** (thước ít vòng tròn hơn), recall **tăng** 0,052 → 0,086 (n nhỏ, rất thấp ở cả hai).
- Chọn theo luật ghi trước: **S4 hai tầng, không lọc dài** → đề xuất top 10 / ảnh cho EXP-044 (89 đề xuất / 27 ảnh dev — 23 ảnh dưới ngưỡng ảnh = 0 đề xuất).
- Lệch FID D1–D3 (§1) còn nguyên: hiệu chỉnh / ảnh lành chưa xác minh; chưa có B1.
- **Điểm yếu thấy được trên hình:** ảnh có nhiều vết nhỏ (10 vết gold) ra **0 đề xuất**; 23 / 50 ảnh dev không có đề xuất. ~~Chặn ở ngưỡng ảnh~~ — **đính chính bằng §4b (C2):** chặn ở **ngưỡng ô** (q 99,5 = 36,77 > ngưỡng ảnh 36,44) và gốc là **độ thô lưới bản đồ**.

### 4b. C2 — quét ngưỡng (RPT-025 §2c, Andy #1488; V0 2026-10-23 12:17 UTC, [results/f3_sweep.json](results/f3_sweep.json) · [results/f3_sweep.md](results/f3_sweep.md))
Lưới: mục tiêu FPR ảnh {0,20 · 0,30 · 0,40} × ngưỡng ô q {95 · 97 · 98 · 99 · 99,5} × K {3 · 5}, S4 B0; kèm F1 khi gộp S2 (K_add = 1, `fuse.add_map`).
| Cấu hình (K = 3) | ảnh có đề xuất / 50 | P | R | R vết không do bản đồ | FP / ảnh Good (114) | S2 + bản đồ K_add 1: F1 · ΔF1 [KTC] |
|---|---|---|---|---|---|---|
| **FPR 0,20 · q 99,5 (mặc định FID)** | 27 | **0,443** | 0,144 | **0,086** | **0,45** | 0,460 · +0,019 [−0,013; +0,059] |
| FPR 0,20 · q 99 | 28 | 0,406 | 0,138 | 0,052 | 0,53 | **0,465** · +0,024 [−0,011; +0,068] |
| FPR 0,20 · q 95 | 28 | 0,284 | 0,112 | 0,103 | 0,82 | 0,449 · +0,008 |
| FPR 0,40 · q 95 | 34 | 0,294 | 0,144 | 0,103 | 1,42 | 0,454 · +0,013 |
- **Hạ ngưỡng không tăng recall** (R 0,10–0,14 mọi ô lưới) mà P giảm, FP / ảnh Good tăng 2–3 lần: ngưỡng thấp làm các ô dính thành vùng to → box lệch IoU với vết. Nâng mục tiêu FPR ảnh gần như không đổi gì vì **ngưỡng ô** mới là ràng buộc.
- **Kết luận C2: giữ mặc định FID (0,20 · 99,5).** q 99 cho F1 gộp nhỉnh hơn (+0,005) — trong nhiễu, không đổi. Giới hạn recall nằm ở **độ thô lưới 23 × 42 (ô ~46 px)** → C5 (bản đồ mịn hơn) là đòn bẩy tiếp theo.

![C2 quét ngưỡng](figs/sweep.png)

![Đánh đổi FP trên ảnh lành vs recall](figs/tradeoff.png)
![Ví dụ cách cũ vs hai tầng](figs/examples.png)

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Chạy vòng B0 (Andy #1484) |
| v0.2 | 2026-10-23 | 2 hình + `report_v0.2.docx` (Andy #1487) |
| v0.3 | 2026-10-23 | §4b C2 quét ngưỡng + hình `sweep.png` + đính chính "chặn ở ngưỡng ảnh" → ngưỡng ô / độ thô lưới · `report_v0.3.docx` |
