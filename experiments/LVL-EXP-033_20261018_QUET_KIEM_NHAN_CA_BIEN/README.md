# LVL-EXP-033 — Quét kiểm nhãn Good / Anomaly bằng 3 model độc lập trên `train_fit` + `train_dev` → 4 nhóm → hàng xem lại cho người (Keep / Move / Uncertain + ca biên)
ID: LVL-EXP-033 | Version: v0.1 | Status: DRAFT | Date: 2026-10-18
Truy vết: nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../../docs/records/source/20261018_andy_kiem_nhan_gold_ca_bien.md) (#772–#784) · [LVL-CONS-030](../../docs/records/consultations/LVL-CONS-030_20261018_KIEM_NHAN_GOLD_CA_BIEN_REQUEST.md) v0.2 · [LVL-RPT-017](../../docs/records/reports/LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/README.md) · SRS-CS-002 / 003 · QĐ 39 · QĐ 40 · số model: [EXP-031](../LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md), [EXP-032](../LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/README.md) · Andy #791 "lập thử nghiệm"
Owner: Andy Phan | Author: Claude | Chạy: (viết code sau khi **FID-014 APPROVED** — AIMS §8 L2; hiện chỉ là kế hoạch) | Phần nặng: `runs/LVL-EXP-033/` (ngoài git)

> **CHƯA ĐƯỢC CHẠY:** cần (1) trả lời tư vấn CONS-030, (2) FID-014 viết theo ý Andy chọn và APPROVED, (3) Andy duyệt README này (APPROVED). Mọi số trong kế hoạch là **đề xuất**, Andy chốt.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Tìm ảnh **gắn nhãn sai** và ảnh **ca biên** (lỗi tinh vi / biến thể hợp lệ của good) trong `train_fit` + `train_dev`, xếp hàng cho người xem; làm sạch bộ nhớ good; tạo tập đã kiểm + tập ca biên + nguồn ứng viên Gold |
| Chỉ số | Cho bước quét: tỉ lệ Move / Keep + ca biên / Uncertain **theo nhóm** và **trên mẫu ngẫu nhiên mù**; hiệu quả xếp hạng (tỉ lệ tìm được theo đợt so ngẫu nhiên). Cho model sau làm sạch: AUROC trong lượt (QĐ 39) trên **cả nhãn gốc v4 và nhãn đã kiểm v5** |
| Đầu vào | `train_fit` 1.283 ảnh + `train_dev` 296 ảnh (phép chia v4); bộ cáp `data/clean/LineVue_v1_cable/`. **Không** `hold` (424) / `inspection_14` (226) |
| Đầu ra | `results/scan_scores.csv` (điểm từng model, thứ hạng, nhóm 1–4), `results/review_batch_NN.csv` + ảnh ghép `figs/`, `results/label_review_v1.jsonl` (quyết định người: nhãn gốc, quyết định, thẻ, người, thời điểm) |
| Độ chính xác | — (chưa chạy) |
| Ổn chưa | — |
| So với | nhãn khách v4 (mốc); tỉ lệ trên mẫu ngẫu nhiên mù |
| Cải thiện | — |

## 1. Mục tiêu
1. Chấm **mọi** ảnh `train_fit` + `train_dev` bằng 3 model khác họ, **out-of-fold**.
2. Chia 4 nhóm: (1) đồng thuận với nhãn · (2) đồng thuận ngược nhãn · (3) bất đồng / vùng chồng · (4) không chắc (thiếu điểm / lỗi tách cáp).
3. Lập hàng xem lại theo độ nghi ngờ, theo đợt, có mẫu ngẫu nhiên mù; người quyết **Keep / Move / Uncertain** + thẻ "ca biên / lỗi tinh vi", "biến thể hợp lệ Good"; ảnh anomaly Keep → khoanh vị trí (gộp P0b — #788).
4. Đo: mức nhiễu nhãn khách, tỉ lệ ca biên, mức mơ hồ với người.

## 2. Kế hoạch + tiêu chí đạt (đề xuất — chốt khi APPROVED)
**Model (bộ 3 — #789, chờ Andy chốt):**
| Model | Cấu hình (tốt nhất trên dev) | Loại | Vì sao |
|---|---|---|---|
| DINOv2-small patch kNN | **cả khung** bgfill (EXP-031 `dinov2_full`) | normal-reference | AUROC trong lượt cao nhất 0,845, nhanh |
| AnomalyCLIP | ô cáp, 518 (EXP-031) | **zero-shot** | không học từ nhãn khách → **độc lập với nhãn lẫn** |
| PatchCore (nếu ≥ ~0,72) hoặc Qwen-kNN **C2** (EXP-032) | ô cáp | normal-reference | họ khác (CNN / VLM) |

**Out-of-fold:** chia các **lượt** của `train_fit` + `train_dev` thành K phần (đề xuất K = 5, giữ nguyên nhóm `physical_unit_id`); ảnh trong phần k được chấm bằng bộ nhớ good dựng từ K − 1 phần còn lại. AnomalyCLIP không cần (không có bộ nhớ).

**Điểm nghi ngờ (đề xuất):** với mỗi model, đổi điểm thành **phân vị trong lượt** khi lượt có ≥ N good tham chiếu, ngược lại phân vị toàn tập (ghi rõ); ảnh good: nghi = phân vị cao; ảnh anomaly: nghi = phân vị thấp; gộp 3 model bằng **trung bình thứ hạng** (cách gộp chốt sau CONS-030 câu 2).

**4 nhóm (đề xuất, ngưỡng chốt sau CONS-030):**
| Nhóm | Điều kiện | Người xem |
|---|---|---|
| 1 Đồng thuận với nhãn | cả 3 model cùng chiều nhãn, phân vị ngoài vùng chồng | kiểm ngẫu nhiên 5–10 % |
| 2 Đồng thuận ngược nhãn | cả 3 model ngược nhãn | ưu tiên 1 |
| 3 Bất đồng / vùng chồng | model khác chiều nhau hoặc nằm giữa | ưu tiên 2 |
| 4 Không chắc | thiếu điểm, `cable_mask_invalid`, cờ SAM 3 | ưu tiên 3 |

**Hàng xem lại:** đợt 50 ảnh, xếp theo điểm nghi ngờ, **trộn ~10 % ảnh ngẫu nhiên** (người xem không biết ảnh nào); ảnh ghép: ảnh gốc + dải cáp phóng to + (tuỳ chọn) bản đồ điểm; ảnh cặp gần trùng khác nhãn đặt cạnh nhau (`scripts/linevue_pair_zoom.py`).

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 hợp lệ | mọi ảnh có điểm 3 model hoặc vào nhóm 4; không ảnh `hold` / `test` nào bị chạm (assert vai trò — CA-021) | bắt buộc | ảnh |
| C1 xếp hạng có ích | tỉ lệ (Move + Keep-ca biên) trong đợt xếp hạng > tỉ lệ trên mẫu ngẫu nhiên (KTC) | so sánh | ảnh |
| Luật dừng | tỉ lệ tìm được của đợt ≈ mẫu ngẫu nhiên | Andy chọn ngưỡng | đợt |
| Báo cáo | mọi chỉ số trên **nhãn gốc v4 + nhãn đã kiểm v5** | bắt buộc | — |

- **Không** tự đổi nhãn; **không** sửa 2 thư mục gốc; quyết định ghi tệp riêng, nhãn gốc giữ.
- Gold (SRS-CS-002 / 003): **tách** từ tập đã kiểm theo lấy mẫu phân tầng (không chỉ nhóm 1), **không train** — quy định ở FID-014.

## 3. Cách chạy (dự kiến)
Tái dùng `exp031.py` (DINOv2, PatchCore), `anomalyclip_run.py`, `exp032.py` (Qwen C2) với tham số `--folds` + `--roles train_fit,train_dev`; `stage0.tiles_to_pixel_map` / `pixel_to_grid` / `image_score`. Ước GPU (V3): 1.579 ảnh × 3 model × K bộ nhớ ≈ 1–3 giờ.

## 4. Kết quả
## 5. Kết luận
## 6. Đánh giá, bài học, vì sao không chọn phương án khác
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-18 | Kế hoạch — Andy #791 "lập thử nghiệm"; theo trao đổi #772–#790 (CONS-030 §2a); chờ CONS-030 + FID-014 |
