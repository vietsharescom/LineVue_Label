# LVL-FID-011 — LineVue Stage 0 zero-shot: tìm lỗi bằng prompt (GPT vs Qwen vs phát hiện bất thường), chia dữ liệu, đánh giá không cần chuyên gia
ID: LVL-FID-011 | Version: v3.2 | Status: APPROVED | Date: 2026-10-17
Truy vết: SRS §5b D-06 (Stage 0 tự đề xuất) · D-07 (quyền dữ liệu, gửi AI ngoài) · D-08 · D-09 (chỉ dây cáp) · D-10 · SRS-P1-001 (GPT trên LineVue ~50 ảnh) · SRS-P1-002 / 003 / 004 (Qwen tại chỗ, so model độc quyền) · SRS-CS-005 / 006 · [slide 3 James](../records/source/20261009_james_slides/3.jpg) · nguồn Andy [không chuyên gia](../records/source/20261017_andy_khong_chuyen_gia.md) · [quyền dữ liệu](../records/source/20261017_andy_quyen_du_lieu_linevue.md) · [LVL-DS-002 v0.3](../records/datasets/LVL-DS-002_20261017_LINEVUE.md) · [LVL-RPT-014](../records/reports/LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/README.md) · [RPT-002](../records/reports/LVL-RPT-002_20261011_KHAO_SAT_QWEN/README.md) (GPT-6 Astra vs Qwen trên Hydro) · FID-009 v1.1 (chia)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/manifest.py`, `src/lvl/split.py`, `src/lvl/vlm_run.py`, `scripts/linevue_*.py`, `configs/projects/linevue.project.yaml`, EXP-017

## 1. Mục tiêu
Khách mới chỉ đưa ảnh + mô tả, **không khai lớp, không ai verify** (Andy #579 / #580; James qua Andy). Hệ thống phải **tự tìm lỗi bằng prompt** (zero-shot, như GPT-6 Astra ở dự án trước). FID này chốt:
1. Đo trên **ảnh LineVue thật**: Qwen chạy tại chỗ kém hay bằng GPT bao nhiêu; phát hiện bất thường (AD) học từ ảnh tốt có giúp không.
2. Chia dữ liệu và **chấm không cần chuyên gia**.
Căn cứ đã có (V2, RPT-002, cùng 579 khung Hydro): GPT-6 Astra F1 **72,1** (P 84,2 / R 63,0; khung dễ 80,2, khung khó 58,5) · Qwen3-VL 2B F1 **30,6** (EXP-001). Hydro, Qwen 2B không lớp point: P 0,66 / R 0,38 (EXP-014).

## 2. Dữ liệu và phép chia (đã làm — V0)
- Bộ sạch `data/clean/LineVue_v1/`: **2.230 ảnh** (1.239 lỗi / 991 tốt) — bỏ 11 ảnh trùng, 36 ảnh PNG → JPEG giữ cỡ; `data/raw/` giữ nguyên (`scripts/linevue_clean.py`, LVL-DS-002).
- **Phép chia v4** (đã ghi sổ, `check_leaks` 0): chia theo **nhóm khung** (khung cùng lượt cách ≤ 30 + ảnh trùng dHash), không theo ảnh lẻ.

| Tập | Ảnh lỗi (nhóm) | Ảnh tốt (nhóm) | Dùng để |
|---|---|---|---|
| Train – học | 697 (84) | 586 (405) | AD học "cáp bình thường"; lấy ngưỡng AD; khám phá lớp (sau) |
| Train – dev | 157 (20) | 139 (107) | **so công cụ** (GPT / Qwen / AD), chọn prompt |
| Hold | 265 (22) | 159 (101) | chấm lại công cụ đã chọn |
| Đề thi = trọn lượt `inspection_14` | 120 (8) | 106 (75) | chấm cuối, mở một lần |
- 36 ảnh không có lượt / khung (`old_defect_folder`) chỉ ở train. 5 lượt (20 / 22 / 46 / 47 / 49) không có ảnh tốt.

## 3. Đánh giá không cần chuyên gia
| Câu hỏi | "Đáp án" dùng | Ghi chú |
|---|---|---|
| Công cụ có **tìm ra ảnh lỗi** / có **kêu nhầm ảnh tốt**? | **LineVue — nhãn `anomaly` / `good` của khách** (gold chính) | ảnh "có lỗi" theo công cụ = ≥ 1 đề xuất; chấm theo nhóm khung (nhiều khung một lỗi tính 1) + theo ảnh; ghi "theo nhãn khách" |
| Công cụ **chỉ đúng chỗ / vẽ đúng box**? | **gold chuyên gia Hydro** (289 khung, 494 lỗi) | chỉ để chọn công cụ / cài đặt, không kết luận cho LineVue (LineVue chưa có box) |
| Lớp lỗi | máy gom cụm + gợi tên | ghi "lớp đề xuất, chưa xác nhận" |
| Gold do người gán | **không làm** ở FID này | chỉ khi có người duyệt (khách) |

## 4. Thử nghiệm (EXP-017, thứ tự chạy)
| Bước | Việc | Ảnh | Chạy được ngay? |
|---|---|---|---|
| A | **Qwen3-VL 2B + 4B**, prompt không lớp "defect on the cable", dạng point + box (như EXP-014) | **mẫu 50 ảnh** (25 lỗi + 25 tốt, rải theo lượt, seed 0) → rồi **toàn bộ train_dev** (296 ảnh) | **có** (GPU, ~30–60 phút) |
| ~~B~~ | ~~GPT qua API~~ — **bỏ** (Andy #586 "chỉ dùng qwen") | — | — |
| C (tuỳ chọn sau) | EfficientAD + PatchCore (`.venv-ad` đã cài): học trên 80 % ảnh tốt train-học; ngưỡng trên 20 % ảnh tốt còn lại + ảnh lỗi train-học; chấm train_dev — **không chạy** ở v3.1 (chỉ Qwen); mở lại khi Andy yêu cầu | train_dev | tạm dừng |
| D | Chọn công cụ (recall theo nhóm cao hơn, KTC chênh lệch không chứa 0; ngang nhau → báo nhầm thấp hơn) → chạy **hold** → **đề thi** | hold, đề thi | sau A–C |
| E (sau) | Vị trí trên gold Hydro cho công cụ thắng · crop quanh cáp (D-09) · khám phá lớp (gom cụm + gợi tên) | Hydro / train | FID / EXP sau |

## 5. Chỉ số + tiêu chí (chốt trước khi chạy)
- **Cấp ảnh:** P / R / F1 + báo nhầm trên ảnh tốt; KTC 95 % bootstrap theo nhóm; báo theo lượt. AD thêm AUROC.
- **Hợp lệ (C0):** mọi ảnh trong tập chạy xong; tỉ lệ trả lời hỏng (không đọc được JSON) ghi số thật; VRAM đỉnh ≤ 6 GB.
- **Không có ngưỡng "đạt"** — đây là phép so; kết luận = bảng so + quy tắc chọn ở bước D.
- Báo James: P / R / F1 + 1 câu (#451).

## 6. Không làm
- Không train detector (Stage 2), không gold người gán, không đổi nhãn khách.
- Không gửi gì ra ngoài ngoài ảnh LineVue cho GPT (QĐ 36 cho phép); không dùng gold Hydro để kết luận cho LineVue.

## 7. Rủi ro
- Qwen 2B / 4B (giới hạn GPU 6 GB) có thể kém GPT nhiều trên LineVue như trên Hydro (30,6 vs 72,1).
- Nhãn khách lẫn vết rất nhẹ (f670) → "bỏ sót" theo nhãn khách có thể không phải lỗi chất lượng.
- AD có thể học "khác nền / khác lượt" → báo nhầm theo lượt; xem tay ảnh tốt điểm cao.
- Ảnh 1920 × 1080 thu nhỏ khi vào Qwen (`max_pixels` như EXP-014) → lỗi nhỏ có thể mất.

## 7b. Đề thi `inspection_14` dùng chung với `gold_final` (QĐ 101, Andy #1461 / #1466 / #1467)
- `inspection_14` (226 ảnh, run duy nhất tách trọn khỏi `train_fit` / `train_dev` / `hold` — V0; 0 ảnh gần trùng ở ≤ 6 bit dHash) nay đồng thời là nguồn ảnh **`gold_final`** (FID-008 v1.5 §3.11 a0, FID-017 so sánh A).
- Nếu bài thi Stage 0 cấp ảnh của FID-011 vẫn chạy: **chấm trong cùng lần thi A** (cùng ảnh, cùng thời điểm, cấu hình khoá trước) — không mở đề hai lần; chấm lại sau khi xem → `GOLD_DOWNGRADED`.
- **`hold` nhiễm gần trùng với `train_fit`** (V0: 63 % ảnh `hold` có láng giềng ≤ 6 bit dHash trong `train_fit`, 15 / 15 run chung) → kết quả pha V trên `hold` **không phải độc lập** — xem lại (CT-058).

## 8. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v3.2 | 2026-10-22 | **APPROVED** (QĐ 101, Andy #1467 "ok"): §7b đề thi `inspection_14` dùng chung với `gold_final` (chấm chung một lần) · ghi `hold` nhiễm gần trùng (CT-058). Không đổi thiết kế Stage 0 đã duyệt |
| v0.1–v2.2 | 2026-10-17 | Các bản trước (Andy #527–#580): chia dữ liệu, gold người gán (hoãn ở v2.2), Hydro giấu lớp, test chỉ số, ledger… — xem git |
| v3.0 | 2026-10-17 | **Viết lại gọn theo hướng zero-shot** (Andy #583–#585 "theo hướng này… viết lại fid cập nhật tôi duyệt và chạy ngay"): GPT vs Qwen vs AD trên LineVue; chia v4; gold cấp ảnh = nhãn khách, vị trí = Hydro; gold người gán không làm. DRAFT chờ Andy duyệt |
| v3.1 | 2026-10-17 | **APPROVED** — Andy #585 "tôi duyệt và chạy ngay" + #586 "chỉ dùng qwen" + #587 "approve FID-011 v3.0. code ngay": bỏ bước B (GPT / API); bước C (AD) tạm dừng; chạy bước A = [LVL-EXP-017](../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) |
