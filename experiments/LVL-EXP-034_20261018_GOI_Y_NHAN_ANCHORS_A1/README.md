# LVL-EXP-034 — FID-015 đợt A1: gợi ý nhãn lớp bằng ảnh mẫu trên Hydro TRAIN — DINOv2-small, lưới 15 cấu hình × K {1, 3, 5, tất cả}, vùng oracle, đường cong coverage–accuracy
ID: LVL-EXP-034 | Version: v0.1 | Status: DRAFT | Date: 2026-10-18
Truy vết: [LVL-FID-015](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) **v1.0 APPROVED** §2, §3, §4, §8 bước 3 (QĐ 48) · SRS-CS-001 · SRS §5b D-12 · [LVL-CONS-031](../../docs/records/consultations/LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md) · nguồn [20261018_andy_anchors_goi_y_nhan.md](../../docs/records/source/20261018_andy_anchors_goi_y_nhan.md) · Andy #873 "đồng ý viết cả 2 README EXP-033 EXP-034" · QĐ 41 · CA-027
Owner: Andy Phan | Author: Claude | Code: `src/lvl/anchors.py` (có, 14 test) + `exp034.py` (viết sau khi README duyệt) | Phần nặng: `runs/LVL-EXP-034/` (embedding, ngoài git)

> **v0.1 DRAFT.** Đợt **A1 = rẻ, chỉ TRAIN Hydro, vùng oracle**: chưa chấm gold, chưa kiểm nhiễm nền (A2), chưa dùng mask SAM 3 (cần EXP-025), chưa LineVue. Hydro = CC BY-NC-SA 4.0 → **chỉ nội bộ**, chứng minh cách làm. Số ghi "**đề xuất**" — Andy chốt khi duyệt.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Khi vùng lỗi **đã khoanh đúng** (mask / box chuyên gia), so với ảnh mẫu từng lớp thì máy **đoán đúng loại lỗi** (7 lớp Hydro) được bao nhiêu ở top-1 / top-3; cần **mấy ảnh mẫu / lớp**; cấu hình nào tốt nhất; đường cong coverage–accuracy để Andy chọn ngưỡng |
| Đo nguồn sai nào | chỉ **(3) phân lớp** (FID-015 §0) — vùng là oracle |
| Chỉ số (E10, phân lớp vùng) | **top-1 macro theo lớp** (chính) + top-3; KTC 95 % bootstrap theo lỗi vật lý; ma trận nhầm, recall từng lớp, balanced accuracy; coverage–accuracy; theo lượt / video; đường cong K (mean + std 5 lần rút); nhóm `low_patch_count` riêng; Q-oracle-mask / Q-oracle-box **tách bảng** |
| Đầu vào | Hydro **TRAIN v3**: 2.452 lỗi (644 có mask) / 3.296 khung, 7 lớp (V0 FID-015 §2) |
| Đầu ra | `results/a1.json` (15 cấu hình × K × chế độ vùng), `results/coverage_accuracy.json`, `results/split.json` (vai trò unit + lần chuyển dHash + `anchors_version`), hình `figs/` (ma trận nhầm, đường cong K, coverage–accuracy, ví dụ đúng / sai kèm 3 anchors gần nhất) + Word |
| Mốc so | đoán lớp đông nhất (spaced strand) · ngẫu nhiên theo tỉ lệ lớp |
| Kết quả | — (chưa chạy) |

## 1. Mục tiêu
1. Chia TRAIN thành **A-anchor 80 % / A-dev 20 %** lỗi vật lý mỗi lớp, chống rò dHash.
2. Trích embedding **DINOv2-small** cho mọi vùng lỗi theo **5 cách** (E-crop0 / 25 / 50, E-mask, E-early).
3. Trên A-dev, chạy **lưới 15 cấu hình** (5 embedding × S-proto / S-knn / S-multi) × **K ∈ {1, 3, 5, tất cả}** → chọn cấu hình theo top-1 macro.
4. Dựng **đường cong coverage–accuracy** (τ, δ) cho cấu hình đã chọn → Andy chọn điểm làm việc.

## 2. Kế hoạch + tiêu chí (khoá trước khi chạy)
### 2.1 Chia dữ liệu (`anchors.split_units`, `fix_near_dups`)
- Theo `unit` (lỗi vật lý) trong từng lớp, **80 / 20**, seed **`20261018`**; mọi frame một lỗi ở một phía.
- **Chống rò:** cặp frame **dHash ≤ 2 bit** giữa A-anchor và A-dev → chuyển lỗi phía A-dev sang A-anchor (ghi sổ, lặp tới hết). dHash tính trên ảnh gốc (cùng cách `lvl.manifest`).
- Báo số lỗi vật lý / frame / video mỗi phía mỗi lớp. Lớp có **< 5 lỗi vật lý ở A-dev** (dự kiến bent, welded ~2) → số lớp đó ghi "**chưa đủ kết luận**".
- **Gold không đọc** trong A1. Anchors chỉ từ A-anchor; `check_disjoint` với A-dev.

### 2.2 Embedding (GPU — `anchors` + DINOv2-small)
- Encoder: `facebook/dinov2-small` (như EXP-031; licence Apache-2.0, nội bộ QĐ 40), chuẩn hoá ImageNet, **đầu vào 448 × 448** (đề xuất — như `dinov2_tile` EXP-031; lưới patch 14 px → 32 × 32), fp16. Ghi revision + sha256.
- Mỗi vùng: `crop_square` giữ tỉ lệ + đệm xám → 448; **E-crop0 / 25 / 50** = CLS; **E-mask** (lề 0,25) = trung bình patch thuộc mask (phủ ≥ 50 %); **E-early** (lề 0,25) = tô xám ngoài mask rồi trung bình patch thuộc mask. < 3 patch → **fallback E-crop25**, vẫn tính, cờ `low_patch_count`.
- Lỗi **có mask** → mask chuyên gia; lỗi **chỉ box** → box làm mask. Hai nhóm báo **tách**: **Q-oracle-mask** / **Q-oracle-box**.
- Lưu embedding (`.npy` + chỉ mục) — chạy một lần, mọi cấu hình so lớp tính lại trên CPU.

### 2.3 So lớp + lưới
- 15 cấu hình = `anchors.GRID`. S-multi: lớp ≥ 8 lỗi vật lý trong bộ anchors, 2–4 cụm (≥ 2 anchors / cụm), k-means seed; không đủ → ghi "không áp dụng".
- **K:** 1 / 3 / 5 — rút mỗi anchor một lỗi vật lý khác nhau, **5 lần rút** (seed); lớp thiếu lỗi → "không áp dụng"; **tất cả** = mọi frame A-anchor, 1 lần.
- Vùng truy vấn = **mọi lỗi A-dev** (mỗi frame một vùng); top-3 + s1 + gap.

### 2.4 Chọn + ngưỡng
- **Chọn** cấu hình (ở K = tất cả) theo **top-1 macro** trên A-dev, KTC bootstrap theo lỗi vật lý; hoà → đơn giản hơn (S-proto < S-knn < S-multi; E-crop < E-mask < E-early; lề nhỏ trước). Báo **mọi** 15 cấu hình; số A-dev = "kết quả chọn lựa".
- **Coverage–accuracy** cho cấu hình đã chọn: quét τ ∈ {phân vị 0, 5, …, 50 của s1}, δ ∈ {0; 0,01; 0,02; 0,05; 0,1} (đề xuất) → bảng + hình; **Andy chọn điểm làm việc** (không chọn trên gold).

### 2.5 Tiêu chí
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | không unit hai phía; 0 cặp dHash vắt; anchors ∩ A-dev = ∅; đủ 15 cấu hình × K; sha256 embedding + `anchors_version`; VRAM ≤ 6 GB | bắt buộc | — |
| C1 chọn cấu hình | top-1 macro A-dev (K = tất cả) | so sánh | lỗi vật lý |
| C2 đường cong K | mean + std top-1 / top-3 theo K | mô tả | lỗi vật lý |
| C3 coverage–accuracy | bảng + hình cho Andy chọn | mô tả | vùng |
| Mốc | top-1 macro cao hơn "lớp đông nhất" (KTC chênh không chứa 0) | mô tả (không cổng cứng — FID-015 §5) | lỗi vật lý |

## 3. Cách chạy (dự kiến — code sau khi README duyệt)
```
python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py split                  # CPU: chia + dHash + anchors_version
python scripts/run_exp.py LVL-EXP-034 -- python experiments/.../exp034.py embed --limit 20     # thử khô GPU đúng bản code (CA-027)
python scripts/run_exp.py LVL-EXP-034 -- python experiments/.../exp034.py embed                # GPU: 2.452 vùng × 5 cách (ghi dần, chạy tiếp được)
python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py score                  # CPU: 15 cấu hình × K, chọn, coverage–accuracy
```
- **Ước GPU (V3, xác nhận bằng thử khô):** 2.452 vùng × 3 lượt encoder (E-crop0 / 25 / 50; E-mask dùng chung ảnh với E-crop25; E-early thêm 1 lượt) ≈ 4 lượt × 2.452 ≈ 10.000 lượt DINOv2-small 448 px → **vài chục phút**. Ghi dần theo vùng (CA-027).
- GPU **đang bận EXP-025** (tới ~18:20) → `embed` chạy sau.
- Xong → báo cáo ISO ngay (QĐ 41) → Andy chọn điểm làm việc τ / δ → A2 (README sau).

## 4. Kết quả
## 5. Kết luận
## 6. Đánh giá, bài học
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-18 | Kế hoạch đầu — Andy #873; theo FID-015 v1.0 §2–§4, §8 bước 3; dùng `anchors.py` |

## 8. Câu hỏi cho Andy (khuyến nghị in đậm)
1. Đầu vào DINOv2: **448 × 448** (như EXP-031 `dinov2_tile`)?
2. Lưới quét ngưỡng: **τ theo phân vị 0–50 của s1, δ ∈ {0; 0,01; 0,02; 0,05; 0,1}**?
3. Chọn cấu hình ở **K = tất cả**, rồi vẽ đường cong K cho cấu hình đó (và báo mọi cấu hình ở mọi K)?
