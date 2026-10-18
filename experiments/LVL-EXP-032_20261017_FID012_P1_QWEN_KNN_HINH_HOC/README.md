# LVL-EXP-032 — FID-012 P1: Qwen-kNN ablation hình học / tỉ lệ (A / B1 / B1-sát / C1 / C2) trên `train_dev`
ID: LVL-EXP-032 | Version: v1.1 | Status: DONE | Date: 2026-10-18
Truy vết: [LVL-FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) **v1.1 APPROVED** §3.6 (bảng P1 + quy tắc chọn) · §3.4 / §3.6 (chỉ số, gom vùng) · **QĐ 39** · QĐ 38 · mốc [LVL-EXP-030](../LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/README.md) (A) · thay [LVL-EXP-028](../LVL-EXP-028_20261017_A3_QWEN_O_CAP_PHONG_TO_YESNO/README.md) (CT-027) · SRS-P1-002 · SRS-CS-005 · D-09 · LVL-DS-002 · Andy #768 "đêm nay có fid 12 và 13 hoàn tất tất cả" (= duyệt chạy)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-032 -- python experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/exp032.py` (chỉ số `--part metrics`; thử khô `--limit 6`) | Phần nặng: `runs/LVL-EXP-032/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-012 P1: crop / lề / cắt ô / phóng to có làm Qwen-kNN tốt hơn A (cả khung bgfill) không |
| Chỉ số | **AUROC trong lượt** + KTC + Δ vs A (ghép cặp) · macro · bảng từng lượt · AUROC gộp (tham khảo) · **FP vị trí trên good** · quy tắc chọn (1) FP ≤ FP(A) + 0,05 · (2) AUROC trong lượt ≥ A − 0,03 · (3) pointing — **chờ P0b** |
| Đầu vào | `train_dev` 296 ảnh; bộ nhớ 526 good `train_fit`; 58 good để riêng; bộ cáp `data/clean/LineVue_v1_cable/` |
| Đầu ra | `results/metrics.json`, `results/drafts_<biến thể>_train_dev.jsonl` |
| Độ chính xác | AUROC trong lượt: A 0,612 · B1 0,586 · B1-sát 0,680 · C1 0,644 · **C2 0,721** (0,636–0,808); Δ C2 − A **+0,109** (KTC −0,026 → +0,205) · FP vị trí trên good: A 24,5 % → B1 10,8 % · B1-sát 5,0 % · C1 2,9 % · C2 7,9 % |
| Ổn chưa | **ĐẠT** C0 (296 / 296 `scored`, VRAM đỉnh 5.426 MB). Quy tắc chọn (1) FP và (2) AUROC trong lượt: **cả 4 biến thể qua**; (3) pointing **chờ P0b** → **chưa chọn biến thể** |
| So với | A = EXP-030: AUROC trong lượt 0,612; FID-013 E1-B DINOv2 ô cáp 0,746 (EXP-031, cùng tập) |
| Cải thiện | Andy khoanh P0b → chấm pointing, chọn biến thể; C2 hướng tốt nhất (phóng to giúp Qwen) nhưng KTC Δ còn chứa 0 |

## 1. Mục tiêu
Chạy 4 biến thể P1 (A lấy từ EXP-030), báo đủ mọi biến thể; **không chọn biến thể** khi chưa có pointing (P0b).

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Biến thể | Đầu vào "mắt" Qwen3-VL 2B (max_pixels 1.016.064 như A) |
|---|---|
| A | EXP-030 (cả khung bgfill) — không chạy lại |
| B1 | dải cáp `crop_xyxy` (khung bao mask nới + lề 16 px, EXP-022), ngoài mask nới xám 128, `np.rot90`, cả dải = 1 ảnh, không phóng |
| B1-sát | như B1, **mask không nới** — xấp xỉ: mask nới **xói mòn 12 px** (elip 25 × 25; mask SAM 3 gốc không lưu cache), ngoài xám, khung bao sát, lề 0 |
| C1 | B1 cắt ô vuông cạnh = bề rộng dải, chồng 25 %, không phóng |
| C2 | C1 phóng ×2 (bicubic) |
- Chung: token sau gộp 2 × 2, L2; bộ nhớ 10 % token / ảnh (cùng biến thể), seed 0; điểm token = 1 − cos tới token gần nhất; bản đồ → pixel gốc (gộp ô max) → lưới 23 × 42 (= lưới A) → `image_score` top 1 % trong mask cáp; ngưỡng vùng phân vị 99 trên 58 good để riêng (một lần / biến thể).
- **Khác FID-012:** bước làm mượt 1–2 (§3.6) chạy trên lưới khung gốc, không trên từng ô; B1-sát dùng mask xói mòn thay mask SAM 3 gốc.
- C0: 296 / 296 có `status`; VRAM ≤ 6 GB; sha256 mốc A khớp. Không chạm `hold`.

## 3. Cách chạy
Thử khô `--limit 6` 4 biến thể + metrics OK (V0, VRAM đỉnh 4.468 MB). Ước (V3): ~30–60 phút.

## 4. Kết quả (V0 — `results/metrics.json`, `results/drafts_<biến thể>_train_dev.jsonl`; bản đồ `runs/LVL-EXP-032/maps_*.npz`; log `runs/LVL-EXP-032/stdout_20261018T124045Z.log`, `RUN_INFO.json` mã 0)
### 4.1 Ảnh đầu vào
![Hình 1 — ảnh đưa vào Qwen ở từng biến thể](figs/p1_inputs.png)
A nhìn cả khung (cáp chỉ chiếm ~16 % ảnh, token ~46 px ảnh gốc); B1 / B1-sát đưa cả dải cáp đã xoay; C1 cắt dải thành ~4 ô vuông 357 px; C2 phóng mỗi ô ×2 (714 px) → mỗi token Qwen phủ vùng nhỏ hơn trên cáp.

### 4.2 Bản đồ điểm (minh hoạ, cùng một ảnh lỗi)
![Hình 2 — bản đồ điểm từng biến thể](figs/p1_maps.png)
Điểm cao = token khác bộ nhớ good. **Chưa có vết lỗi do người khoanh (P0b)** nên hình này chỉ minh hoạ cách đọc, không chấm được vị trí.

### 4.3 Chỉ số
![Hình 3 — AUROC trong lượt, Δ so A, FP vị trí](figs/p1_results.png)
| Biến thể | AUROC trong lượt (KTC) | macro (phụ) | Δ so A (KTC ghép cặp) | AUROC gộp (tham khảo) | FP vị trí good | Quy tắc 1 / 2 | Thời gian / VRAM đỉnh |
|---|---|---|---|---|---|---|---|
| A (EXP-030) | 0,612 (0,514–0,736) | 0,668 | — | 0,604 | 34 / 139 = 24,5 % | — | — |
| B1 | 0,586 (0,438–0,740) | 0,639 | −0,026 (−0,148 → +0,089) | 0,694 | 15 / 139 = 10,8 % | qua / qua | 110 s · 4.328 MB |
| B1-sát | 0,680 (0,530–0,830) | 0,730 | +0,068 (−0,064 → +0,180) | 0,751 | 7 / 139 = 5,0 % | qua / qua | 140 s · 4.292 MB |
| C1 | 0,644 (0,509–0,749) | 0,694 | +0,032 (−0,088 → +0,108) | 0,646 | 4 / 139 = 2,9 % | qua / qua | 133 s · 4.441 MB |
| **C2** | **0,721** (0,636–0,808) | 0,769 | **+0,109** (−0,026 → +0,205) | 0,714 | 11 / 139 = 7,9 % | qua / qua | 1.029 s · 5.426 MB |
- Từng lượt (C2): insp_04 0,86 · insp_05 0,52 · insp_19 0,73 · insp_29 0,73 · insp_40 1,00 (n 6). A: 0,61 / 0,52 / 0,69 / 0,52 / 1,00.
- Mọi biến thể **296 / 296 `scored`**. Quy tắc (1) FP ≤ 24,5 % + 5 = 29,5 %: cả 4 qua. Quy tắc (2) AUROC trong lượt ≥ 0,612 − 0,03 = 0,582: cả 4 qua (B1 sát biên 0,586).

## 5. Kết luận: ĐẠT (C0). Chưa chọn biến thể — chờ pointing (P0b)
**ĐẠT** tiêu chí hợp lệ C0 (296 / 296 `scored`, VRAM ≤ 6 GB, sha256 mốc A khớp). Nội dung:
1. **Phóng to giúp Qwen nhiều nhất**: C2 0,721 so A 0,612 (+0,109), nhưng **KTC Δ còn chứa 0** (chỉ 5 lượt đủ 2 nhãn) → theo luật FID-012 §3.6 **chưa kết luận**.
2. **Crop / cắt ô làm FP trên good giảm mạnh** (24,5 % → 2,9–10,8 %): nhìn sát cáp ít bị "lạ" do nền / viền.
3. B1 (cả dải, không phóng) không hơn A; B1-sát (bỏ lề nới) hơn B1 → **viền xám / lề nới gây nhiễu**.
4. Quy tắc (3) pointing cần P0b → Andy khoanh trước khi chọn.

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- So FID-013 cùng tập (EXP-031): DINOv2-small ô cáp 0,746, cả khung 0,845 → encoder khác (không phải chỉ hình học) có thể quan trọng hơn (gợi ý, chưa cô lập — FID-013 §4.2).
- C2 tốn ~8 lần thời gian C1 (1.029 s so 133 s cho 880 ảnh) và VRAM sát 6 GB → nếu chọn C2 cần lưu ý chi phí.
- **Vì sao không thử thêm biến thể** (vd. C2 + sát, phóng ×3): FID-012 §3.6 cấm thử thêm trên `train_dev` khi chưa phân được; mọi biến thể mới cần FID / Andy duyệt.
- Giới hạn: nhãn khách có thể lẫn (#772); B1-sát dùng mask xói mòn xấp xỉ mask SAM 3 gốc.

## 6b. Việc tiếp
Andy khoanh **P0b** → chấm pointing 4 biến thể + A → áp quy tắc (3) → chốt biến thể P1 → P2b (SAM 3 đầu-cuối).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-18 | **DONE** — chạy mã 0 (4 biến thể); kết quả §4 + 3 hình (`make_figs.py`) + Word `report_v1.1.docx`; sửa lỗi khoá `fp_rate` ở quy tắc 1 rồi tính lại chỉ số (QĐ 41) |
| v1.0 | 2026-10-18 | **APPROVED** — Andy #768 (duyệt chạy FID-012 đêm nay); thử khô OK |
