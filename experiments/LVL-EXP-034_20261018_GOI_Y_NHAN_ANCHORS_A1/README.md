# LVL-EXP-034 — FID-015 đợt A1: gợi ý nhãn lớp bằng ảnh mẫu trên Hydro TRAIN — DINOv2-small, chia 5-fold theo lỗi vật lý, lưới 15 cấu hình × K {1, 3, 5, tất cả}, vùng oracle, đường cong coverage–accuracy
ID: LVL-EXP-034 | Version: v0.3 | Status: DONE | Date: 2026-10-18
Truy vết: [LVL-FID-015](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) **v1.0 APPROVED** §2, §3, §4, §8 bước 3 (QĐ 48) · SRS-CS-001 · SRS §5b D-12 · [LVL-CONS-031](../../docs/records/consultations/LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md) · [LVL-CONS-033](../../docs/records/consultations/LVL-CONS-033_20261018_EXP034_GOI_Y_NHAN_A1_REQUEST.md) **v0.4 §2d** (8 sửa + "Không nhận") · **QĐ 51** mục 4 (Andy #901 "đồng ý 1 2 3 4") · nguồn [20261018_andy_anchors_goi_y_nhan.md](../../docs/records/source/20261018_andy_anchors_goi_y_nhan.md) · Andy #873 "đồng ý viết cả 2 README EXP-033 EXP-034" · QĐ 41 · CA-027
Owner: Andy Phan | Author: Claude | Code: `src/lvl/anchors.py` (có, 14 test) + `exp034.py` (viết sau khi README duyệt) | Phần nặng: `runs/LVL-EXP-034/` (embedding, ngoài git)

> **v0.2 DRAFT.** Đợt **A1 = rẻ, chỉ TRAIN Hydro, vùng oracle**: chưa chấm gold, chưa kiểm nhiễm nền (A2), chưa dùng mask SAM 3 (cần EXP-025), chưa LineVue. Hydro = CC BY-NC-SA 4.0 → **chỉ nội bộ**, chứng minh cách làm. Số ghi "**đề xuất**" — Andy chốt khi duyệt.
> **Khác v0.1 (QĐ 51 / CONS-033 §2d):** chia **5-fold theo lỗi vật lý** thay một lần 80 / 20; chỉ số chính **cấp lỗi vật lý**; chọn theo **trung bình K ∈ {3, 5, tất cả}** và **trung bình mask / box**; so sánh **bootstrap ghép cặp**; **kiểm fallback trên CPU trước GPU**; checklist thử khô; 3–5 điểm làm việc.
> **Ghi chú với FID-015 v1.0:** FID-015 §2 / §3.4 / §11 mục 1 ghi **một** lần chia 80 / 20. Chia 5-fold ở đây là **thay đổi giao thức đánh giá được QĐ 51 duyệt** — mỗi fold vẫn đúng 80 / 20 + vai trò A-anchor / A-dev của FID-015; lưới 15 cấu hình, 5 embedding, K, Gold một lần **không đổi**. Văn bản FID-015 có thể cần đồng bộ sau (không sửa trong README này).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Khi vùng lỗi **đã khoanh đúng** (mask / box chuyên gia), so với ảnh mẫu từng lớp thì máy **đoán đúng loại lỗi** (7 lớp Hydro) được bao nhiêu ở top-1 / top-3; cần **mấy ảnh mẫu / lớp**; cấu hình nào tốt nhất; đường cong coverage–accuracy để Andy chọn ngưỡng |
| Đo nguồn sai nào | chỉ **(3) phân lớp** (FID-015 §0) — vùng là oracle |
| Giao thức | **5-fold nhóm theo lỗi vật lý** mỗi lớp (seed khoá): mỗi fold A-anchor 80 % / A-dev 20 %; mỗi lỗi vật lý vào A-dev **đúng một lần** → gộp dự đoán out-of-fold = toàn bộ TRAIN |
| Chỉ số (E10, phân lớp vùng) | **Chính: top-1 macro 7 lớp cấp lỗi vật lý** + top-3; phụ: cấp khung, macro 5 lớp; KTC 95 % bootstrap ghép cặp theo lỗi vật lý; ma trận nhầm, recall từng lớp, balanced accuracy; coverage–accuracy; theo lượt / video; đường cong K (mean + std 5 lần rút); nhóm `low_patch_count` riêng; Q-oracle-mask / Q-oracle-box **tách bảng** |
| Điểm chọn cấu hình | trung bình top-1 macro (cấp lỗi vật lý, 7 lớp) trên **K ∈ {3, 5, tất cả}** × **{Q-oracle-mask, Q-oracle-box}** |
| Đầu vào | Hydro **TRAIN v3**: 2.452 lỗi (644 có mask) / 3.296 khung / 164 lỗi vật lý, 7 lớp (V0 FID-015 §2) |
| Đầu ra | `results/patches.json` (fallback + histogram, CPU), `results/a1.json` (15 cấu hình × K × chế độ vùng × fold + gộp), `results/coverage_accuracy.json`, `results/folds.json` (vai trò unit mỗi fold + lần chuyển dHash + `anchors_version` mỗi fold), hình `figs/` (ma trận nhầm, đường cong K, coverage–accuracy, phân bố thứ hạng, histogram patch, ví dụ đúng / sai kèm 3 anchors gần nhất) + Word |
| Mốc so | đoán lớp đông nhất (spaced strand) · ngẫu nhiên theo tỉ lệ lớp |
| Kết quả | (V0 §4–§5; §0 sửa #949 / CA-033) **ĐẠT** — chọn **E-crop0 \| S-knn** (điểm 0,567); K = 5 top-1 ~0,53 / top-3 ~0,82, K = tất cả 0,70 / 0,90 (mask 0,708 · box 0,695); mốc đoán 0,14; lớp yếu deposit / bent / crushed (recall 0,52–0,57) |

## 1. Mục tiêu
1. Chia TRAIN thành **5 fold nhóm theo lỗi vật lý** mỗi lớp (mỗi fold A-anchor 80 % / A-dev 20 %), chống rò dHash trong từng fold.
2. **Trước GPU (CPU):** đếm patch phủ + tỉ lệ fallback theo lớp × mask / box → dừng nếu vượt ngưỡng Andy chốt.
3. Trích embedding **DINOv2-small** cho mọi vùng lỗi theo **5 cách** (E-crop0 / 25 / 50, E-mask, E-early) — **một lần**, mọi fold dùng lại.
4. Trên A-dev từng fold, chạy **lưới 15 cấu hình** (5 embedding × S-proto / S-knn / S-multi) × **K ∈ {1, 3, 5, tất cả}** → gộp out-of-fold → chọn cấu hình theo điểm chọn §2.4.
5. Dựng **đường cong coverage–accuracy** (τ, δ) cho cấu hình đã chọn + **3–5 điểm làm việc** → Andy chọn điểm làm việc.

## 2. Kế hoạch + tiêu chí (khoá trước khi chạy)
### 2.1 Chia dữ liệu — 5-fold nhóm theo lỗi vật lý (QĐ 51 mục 1)
- **Vì sao:** một lần chia 80 / 20 cho A-dev ≈ **bent 2 · broken 4 · crushed 4 · deposit 5 · long scratch 3 · spaced 11 · welded 2** lỗi vật lý (V2: 20 % × số lỗi vật lý FID-015 §2) → chỉ 2 / 7 lớp đạt "≥ 5"; chuyển lỗi do dHash còn đẩy thêm về A-anchor. Thứ hạng 15 cấu hình trên A-dev đó gần như ngẫu nhiên (CONS-033 §2d).
- **Cách chia:** trong từng lớp, xáo `unit` (lỗi vật lý) với seed **`20261018`**, chia thành **5 fold** gần bằng nhau; fold f: A-dev = các lỗi của fold f (≈ 20 %), A-anchor = 4 fold còn lại (≈ 80 %). Mọi frame một lỗi ở một phía. Code trong `exp034.py`, dùng lại `anchors.fix_near_dups` + `anchors.check_disjoint` (`anchors.split_units` chỉ làm một lần chia — giữ cho tương thích).
- **Chống rò (mỗi fold):** cặp frame **dHash ≤ 2 bit** giữa A-anchor và A-dev của fold → chuyển lỗi phía A-dev sang A-anchor (ghi sổ theo fold, lặp tới hết) — đúng quy tắc FID-015 §2. dHash tính trên ảnh gốc (cùng cách `lvl.manifest`). Lỗi bị chuyển ở fold của chính nó **không có dự đoán out-of-fold** → báo số lỗi + khung bị mất theo lớp; mục tiêu "mỗi lỗi vào A-dev đúng một lần" tính trên phần còn lại (xem §8 câu 3).
- **Anchors** của fold f **chỉ từ A-anchor của fold f**; `check_disjoint` với A-dev fold f. `anchors_version` ghi riêng từng fold (và từng lần rút K).
- **Gộp out-of-fold:** dự đoán của mỗi vùng lấy từ fold mà lỗi của nó nằm ở A-dev → A-dev hiệu dụng gộp = **toàn bộ TRAIN**: bent 11 · broken 21 · crushed 21 · deposit 27 · long scratch 16 · spaced 57 · welded 11 lỗi vật lý (V0 FID-015 §2, trước khi trừ lỗi bị chuyển do dHash).
- Báo số lỗi vật lý / frame / video mỗi phía, mỗi lớp, **mỗi fold**. Trên số gộp mọi lớp ≥ 11 lỗi → không lớp nào "chưa đủ kết luận" theo ngưỡng < 5 (FID-015 §2); số **từng fold** vẫn mỏng (2–11 lỗi / lớp) → chỉ dùng để xem độ ổn định, không kết luận từng fold. Chia lặp **không tạo thêm lỗi độc lập** — KTC vẫn theo 164 lỗi vật lý (GPT T4).
- **Gold không đọc** trong A1.

### 2.2 Kiểm patch / fallback trên CPU — trước GPU (QĐ 51 mục 6)
- Với mỗi vùng (mask chuyên gia; lỗi chỉ box → box làm mask): `crop_mask_square` (lề 0,25) → đổi cỡ 448 → `patch_membership` trên lưới **32 × 32** (patch thuộc mask khi phủ ≥ 50 %) → đếm số patch phủ. Không cần encoder, không mở GPU.
- Báo: **tỉ lệ fallback** (< 3 patch phủ ≥ 50 %) và **histogram số patch phủ** (0, 1, 2, 3, 4–9, 10–49, ≥ 50 — đề xuất) theo **lớp × Q-oracle-mask / Q-oracle-box** (+ kích thước vết theo lớp).
- **Ngưỡng dừng (đề xuất 40 %, Andy chốt):** ô lớp × chế độ nào có tỉ lệ fallback ≥ ngưỡng → **dừng trước GPU**, báo Andy (ở ô đó E-mask / E-early gần như = E-crop25, so sánh mất ý nghĩa). Không diễn giải E-mask / E-early trên các vùng đã fallback.

### 2.3 Embedding (GPU — `anchors` + DINOv2-small)
- Encoder: `facebook/dinov2-small` (như EXP-031; licence Apache-2.0, nội bộ QĐ 40), chuẩn hoá ImageNet, **đầu vào 448 × 448** (đề xuất — như `dinov2_tile` EXP-031; lưới patch 14 px → 32 × 32), fp16. Ghi revision + sha256.
- Mỗi vùng: `crop_square` giữ tỉ lệ + đệm xám → 448; **E-crop0 / 25 / 50** = CLS; **E-mask** (lề 0,25) = trung bình patch thuộc mask (phủ ≥ 50 %); **E-early** (lề 0,25) = tô xám ngoài mask (`early_mask`) rồi trung bình patch thuộc mask. < 3 patch → **fallback E-crop25**, vẫn tính, cờ `low_patch_count`.
- Lỗi **có mask** → mask chuyên gia; lỗi **chỉ box** → box làm mask. Hai nhóm báo **tách**: **Q-oracle-mask** / **Q-oracle-box**.
- Lưu embedding (`.npy` + chỉ mục) — chạy **một lần**; 5 fold × mọi cấu hình so lớp tính lại trên CPU. **Cosine tính ở fp32** (`l2n` + tích vô hướng sau khi đổi embedding fp16 → fp32).

### 2.4 So lớp + lưới
- 15 cấu hình = `anchors.GRID`. S-multi: lớp ≥ 8 lỗi vật lý trong bộ anchors của fold, 2–4 cụm (≥ 2 anchors / cụm), k-means seed; không đủ → ghi "không áp dụng".
- **K:** 1 / 3 / 5 — `sample_k` rút mỗi anchor một lỗi vật lý khác nhau trong A-anchor của fold, **5 lần rút** (seed); lớp thiếu lỗi → "không áp dụng"; **tất cả** = mọi frame A-anchor của fold, 1 lần.
- **K = tất cả ≠ một anchor / lỗi** (GPT T12): K = tất cả gồm mọi khung của mọi lỗi A-anchor → lỗi nhiều khung chi phối prototype / kNN; K nhỏ = 1 khung / lỗi. Hai chế độ khác cấu trúc → báo **số khung + số lỗi vật lý** của bộ anchors ở mỗi K, mỗi lớp, mỗi fold; không so thẳng như chỉ đổi số lượng.
- Vùng truy vấn = **mọi vùng A-dev** của fold (mỗi khung một vùng); top-3 + s1 + gap.

### 2.5 Chỉ số + chọn + ngưỡng
- **Chỉ số chính = top-1 macro cấp lỗi vật lý** (QĐ 51 mục 2): điểm một lỗi vật lý = **tỉ lệ khung (vùng) của lỗi đó đoán đúng** → trung bình trong lớp → **macro 7 lớp**. Tính riêng từng chế độ vùng (một lỗi có vùng ở cả hai chế độ thì góp vào cả hai, mỗi chế độ chỉ tính vùng của chế độ đó). Không cần luật bỏ phiếu. Top-3 tính cùng cách.
- **Phụ:** top-1 / top-3 **cấp khung** (macro theo lớp); **macro 5 lớp** (bỏ bent, welded) — chỉ báo, **không** làm tiêu chí chọn.
- **Giá trị theo K:** K = tất cả → 1 bộ dự đoán out-of-fold; K = 3 / 5 → mỗi lần rút cho 1 bộ out-of-fold, lấy **trung bình 5 lần rút** (báo cả std).
- **Điểm chọn** (khoá trước khi code chấm — GPT T2):
  `score(cfg) = trung bình của 6 số` = top-1 macro 7 lớp cấp lỗi vật lý (out-of-fold) ở **K ∈ {3, 5, tất cả}** × **{Q-oracle-mask, Q-oracle-box}** (QĐ 51 mục 3 + 4). Lý do mask / box: Stage 0 thật đưa vào mask SAM 3 (gần mask) nhưng có nhiễu (gần box). **Báo mọi K** (cả K = 1) và **hai bảng mask / box tách** (FID-015 §3.5 — không gộp khi báo; trung bình chỉ dùng cho điểm chọn).
- **So sánh + hoà** (QĐ 51 mục 5): **bootstrap cụm ghép cặp theo lỗi vật lý** (lấy lại lỗi vật lý trong từng lớp, **cùng các mẫu lấy lại cho mọi cấu hình**, 2.000 lần — đề xuất); với mỗi cấu hình tính KTC 95 % của **chênh ghép cặp** `score(cfg) − score(best)`. "**Tương đương**" = KTC đó **chứa 0** → trong nhóm tương đương với best, chọn **cấu hình đơn giản nhất** theo thứ tự: S-proto < S-knn < S-multi; E-crop < E-mask < E-early; lề nhỏ trước. KTC chồng nhau **không** dùng làm bằng chứng tương đương (GPT T6).
- **Độ ổn định:** báo **phân bố thứ hạng** 15 cấu hình theo từng fold (thứ hạng của `score` tính trên A-dev từng fold) — cấu hình thắng mà thứ hạng dao động mạnh giữa fold → ghi rõ.
- Báo **mọi** 15 cấu hình; số A-dev gộp = "**kết quả chọn lựa**", không phải ước lượng độc lập (Gold mới là ước lượng).
- **Coverage–accuracy** cho cấu hình đã chọn (QĐ 51 mục 8), trên dự đoán out-of-fold: quét τ ∈ {phân vị 0, 5, …, 50 của s1}, δ ∈ {0; 0,01; 0,02; 0,05; 0,1} (đề xuất) → **đường cong** + bảng đầy đủ (phụ lục) + **3–5 điểm làm việc** (coverage thấp / vừa / cao, hoặc "accuracy ≥ mức Andy đặt với coverage lớn nhất"), mỗi điểm kèm **số vùng, số lỗi vật lý, số vùng sai** + KTC. **s1 là cosine, không phải xác suất** — không đọc s1 như độ tin.
- **Hai trục báo cáo** (GPT T14): (a) **chất lượng phân lớp** — top-1 / top-3, ma trận nhầm, recall từng lớp; (b) **chất lượng chọn lọc** — coverage, độ đúng trong `suggest`, số vùng sang người duyệt (`uncertain_known` + `possible_new_class`), số `possible_new_class`. **Top-3 đúng trong `uncertain_known`** báo riêng.
- **Andy chọn điểm làm việc** (không chọn trên gold).

### 2.6 Tiêu chí
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | mỗi fold: không unit hai phía; 0 cặp dHash vắt; anchors ∩ A-dev = ∅; mỗi lỗi vật lý ở A-dev ≤ 1 lần qua 5 fold (= 1 nếu không bị chuyển); đủ 15 cấu hình × K × fold; sha256 embedding + `anchors_version`; VRAM ≤ 6 GB; checklist thử khô §3.1 đạt | bắt buộc | — |
| C0b fallback (CPU) | tỉ lệ fallback < 3 patch theo lớp × mask / box | < ngưỡng dừng (đề xuất 40 %, Andy chốt) | vùng |
| C1 chọn cấu hình | `score` §2.5 (trung bình K {3, 5, tất cả} × mask / box, top-1 macro 7 lớp cấp lỗi vật lý, out-of-fold) + bootstrap ghép cặp | so sánh | lỗi vật lý |
| C2 đường cong K | mean + std top-1 / top-3 theo K (+ số khung / lỗi anchors) | mô tả | lỗi vật lý |
| C3 coverage–accuracy | đường cong + 3–5 điểm làm việc cho Andy chọn | mô tả | vùng + lỗi vật lý |
| C4 ổn định | phân bố thứ hạng cấu hình theo fold | mô tả | fold |
| Mốc | top-1 macro cao hơn "lớp đông nhất" (KTC chênh không chứa 0) | mô tả (không cổng cứng — FID-015 §5) | lỗi vật lý |

## 3. Cách chạy (dự kiến — code sau khi README duyệt)
```
python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py split                  # CPU: 5 fold + dHash mỗi fold + anchors_version
python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py patches                # CPU: số patch phủ + tỉ lệ fallback → dừng nếu ≥ ngưỡng
python scripts/run_exp.py LVL-EXP-034 -- python experiments/.../exp034.py embed --limit 20     # thử khô GPU đúng bản code (CA-027) + checklist §3.1
python scripts/run_exp.py LVL-EXP-034 -- python experiments/.../exp034.py embed                # GPU: 2.452 vùng × 5 cách (ghi dần, chạy tiếp được)
python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py score                  # CPU: 5 fold × 15 cấu hình × K, gộp, bootstrap, chọn, coverage–accuracy
```
- **Ước GPU (V3, xác nhận bằng thử khô):** 2.452 vùng × 3 lượt encoder (E-crop0 / 25 / 50; E-mask dùng chung ảnh với E-crop25; E-early thêm 1 lượt) ≈ 4 lượt × 2.452 ≈ 10.000 lượt DINOv2-small 448 px → **vài chục phút**. Ghi dần theo vùng (CA-027). Embedding tính **một lần**; 5 fold dùng lại trên CPU → **chia 5-fold không thêm chi phí GPU**. Thời gian thật, peak VRAM, tốc độ sau warm-up đo ở thử khô.
- GPU **đang bận EXP-025** (tới ~18:20) → `embed` chạy sau.
- Xong → báo cáo ISO ngay (QĐ 41) → Andy chọn điểm làm việc τ / δ → A2 (README sau).

### 3.1 Checklist thử khô (QĐ 51 mục 7 — GPT T11, 12 mục)
| # | Kiểm | Đạt khi |
|---|---|---|
| 1 | Tái lập | cùng ảnh / checkpoint / tiền xử lý / revision → embedding trùng trong dung sai định trước |
| 2 | fp16 vs fp32 | vài vùng chạy cả hai: so cosine, thứ hạng top-1 / top-3, gap; ghi mọi trường hợp đổi thứ hạng. Chạy chính: embedding fp16, **cosine fp32** |
| 3 | Kích thước đầu vào | 448 × 448 đúng; lưới **32 × 32** patch, không cắt ngầm |
| 4 | Mask + toạ độ | mask khớp crop sau đổi cỡ / đệm; không lệch toạ độ, đảo trục, đổi nhãn khi lưu / đọc |
| 5 | Fallback | số patch + tỉ lệ fallback theo lớp × mask / box khớp bước CPU §2.2 |
| 6 | Embedding + chuẩn hoá | vector hữu hạn (không NaN / Inf), chuẩn L2 = 1, cosine trong [−1, 1] |
| 7 | Thứ hạng | top-1, top-3, s1, gap đúng; xử lý điểm bằng nhau và lớp thiếu anchors |
| 8 | Xáo nhãn anchors | sanity: xáo nhãn anchors → top-1 macro gần mức ngẫu nhiên (≈ 1 / 7 ≈ 14 %); cao rõ → nghi rò / dùng nhãn truy vấn; **không** dùng làm benchmark |
| 9 | VRAM + thời gian | peak VRAM, thời gian khởi tạo, vùng / giây sau warm-up; gồm cả E-early |
| 10 | Chạy tiếp | ngắt giữa chừng rồi chạy tiếp không mất / trùng vùng |
| 11 | Manifest + hash | ghi encoder, checkpoint, tiền xử lý, bộ anchors (mỗi fold), danh sách dữ liệu, hash embedding |
| 12 | Rò rỉ | không lỗi vật lý ở hai phía trong bất kỳ fold nào; không cặp dHash ≤ 2 vắt |

## 4. Kết quả (V0 — [`results/a1.json`](results/a1.json), [`results/coverage_accuracy.json`](results/coverage_accuracy.json), [`results/folds.json`](results/folds.json), [`results/patches.json`](results/patches.json), [`results/dry_checklist.json`](results/dry_checklist.json); báo ngay theo Andy #906)
**Chạy:** Hydro TRAIN 2.452 vùng / 164 lỗi vật lý / 137 unit · Gold **không đọc** · DINOv2-small rev `ed25f3a3…` fp16, 448 px · embedding 2.452 vùng × 4 lượt 313 s (sha256 `fc6cd7644a36`) · `score` CPU · seed 20261018.
- **C0 hợp lệ — ĐẠT:** 5 fold theo unit (QĐ 53: dHash 0 bit, cặp cùng lớp — 105 cặp khung, 12 cặp lỗi gom, chuyển 0); **mọi lỗi vật lý có dự đoán out-of-fold đúng 1 lần** (`oof_unique`); 15 cấu hình × 4 K × 5 lần rút = 240 / 240.
- **C0b fallback (CPU) — ĐẠT:** cao nhất long_scratch | mask 33,7 %, spaced | mask 21,2 %, còn lại ≤ 3 % (< 40 %).
- **Thử khô:** chạy lại giống hệt (lệch 0); fp16 vs fp32 cosine ≥ 0,99998; lưới 32 × 32; patch khớp CPU (0 lệch).

### 4.1 C1 chọn cấu hình
![chọn cấu hình](figs/fig_a1_select.png)
- Điểm chọn (TB top-1 macro 7 lớp cấp lỗi vật lý, K ∈ {3, 5, tất cả} × {mask, box}): tốt nhất **E-crop0 | S-multi 0,577** (KTC 0,532–0,620); **tương đương** (KTC chênh ghép cặp chứa 0): E-crop0 | S-knn 0,567, E-mask | S-multi 0,561, E-mask | S-knn 0,560 → quy tắc "đơn giản hơn" → **chọn E-crop0 | S-knn** (CLS khung bao sát, lề 0; so kNN tới từng anchor).
- **Mốc:** đoán lớp đông nhất 0,143 (macro 7 lớp); chênh cấu hình chọn − mốc **+0,38 → +0,46** (KTC 95 %). Xáo nhãn anchors (K tất cả) → 0,09–0,17 ≈ ngẫu nhiên 1 / 7 → không rò rỉ.
- E-early (tô xám trước encoder) và lề rộng (E-crop25 / 50) **kém rõ** hơn E-crop0; E-mask ≈ E-crop0.

### 4.2 C2 đường cong K + C4 ổn định
![đường cong K](figs/fig_a1_k_curve.png)
| K (cấu hình chọn) | mask: top-1 (KTC) · top-3 | box: top-1 (KTC) · top-3 |
|---|---|---|
| 1 | 0,357 (0,314–0,397) · 0,680 | 0,353 (0,323–0,382) · 0,696 |
| 3 | 0,490 (0,437–0,541) · 0,774 | 0,452 (0,414–0,492) · 0,768 |
| 5 | 0,537 (0,476–0,594) · 0,824 | 0,521 (0,484–0,555) · 0,809 |
| tất cả | **0,708** (0,634–0,779) · **0,912** | 0,695 (0,638–0,751) · 0,882 |
- K tăng → tăng đều; khách thật 5–10 anchors / lớp ≈ **0,52–0,54 top-1, 0,81–0,82 top-3** (K = 5). K = tất cả = mọi khung của mọi lỗi A-anchor (nhiều khung / lỗi) — không chỉ hơn K = 5 về số lượng (GPT T12).
- **C4 thứ hạng theo fold:** E-crop0 | S-knn hạng [1, 1, 1, 3, 5], E-crop0 | S-multi [2, 2, 2, 1, 1] → cặp E-crop0 ổn định ở nhóm đầu.

### 4.3 Ma trận nhầm (K = tất cả, mask)
![ma trận nhầm](figs/fig_a1_confusion.png)
Recall vùng: spaced 0,98 · welded 0,80 · long scratch 0,79 · broken 0,77 · crushed 0,57 · bent 0,53 · **deposit 0,52** (nhầm sang spaced 24 / crushed 12) · balanced accuracy 0,708.

### 4.4 C3 coverage–accuracy (K = tất cả, cấu hình chọn; s1 là cosine, **không** phải xác suất)
![coverage–accuracy](figs/fig_a1_coverage.png)
| Điểm làm việc (đề xuất) | τ · δ | coverage | độ đúng suggest (KTC) | vùng suggest / sai | sang người duyệt | top-3 đúng trong `uncertain_known` |
|---|---|---|---|---|---|---|
| coverage ≥ 0,5 | 0,510 · 0,05 | 0,531 | **0,952** (0,931–0,970) | 1.301 / 62 | 1.151 | 0,870 |
| accuracy ≥ 0,9 | 0,836 · 0,02 | 0,593 | 0,900 | 1.455 / 145 | 997 | 0,893 |
| coverage ≥ 0,7 | 0,778 · 0,02 | 0,717 | 0,867 | 1.757 / 233 | 695 | 0,842 |
| accuracy ≥ 0,8 | 0,510 · 0,01 | 0,880 | 0,828 | 2.157 / 370 | 295 | 0,827 |
| coverage ≥ 0,9 | 0,744 · 0 | 0,950 | 0,784 | 2.329 / 504 | 123 | — |
(Đây là số **cấp vùng** trên A-dev gộp = "kết quả chọn lựa", không phải ước lượng độc lập — Gold là bước sau.)

## 5. Kết luận
**ĐẠT** — C0 / C0b đạt; C1 chọn xong **E-crop0 | S-knn** (tương đương tốt nhất, KTC chênh chứa 0); C2–C4 báo đủ.
1. **Gợi ý lớp bằng anchors hoạt động** trên Hydro 7 lớp: K = 5 → top-1 ~0,53 / top-3 ~0,82 (macro cấp lỗi vật lý), K = tất cả → 0,70 / 0,90; mốc đoán 0,14.
2. **Đơn giản thắng:** CLS khung bao sát (E-crop0) ≈ dùng mask (E-mask) > tô xám trước encoder (E-early) / lề rộng → không cần mask cho bước gợi ý lớp; box đủ (box 0,695 vs mask 0,708 ở K tất cả).
3. **Lớp yếu:** deposit / bent / crushed (recall 0,52–0,57) — nhầm deposit ↔ spaced / crushed.
4. **Điểm làm việc:** Andy chọn (đề xuất "accuracy ≥ 0,9": gợi ý chắc 59 % vùng, đúng 90 %; còn lại người duyệt thấy top-3 đúng 89 %).
5. **Giới hạn:** Hydro CC BY-NC-SA (chỉ nội bộ, chứng minh cách làm); A-dev gộp = kết quả chọn lựa; Gold A1 chưa chấm (bước sau, một lần, sau khi Andy khoá τ / δ).
## 6. Đánh giá, bài học
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-18 | **DONE (ĐẠT)** — QĐ 53 (dHash 0 bit cùng lớp); split + patches + embed (thử khô 20 vùng) + score; chọn E-crop0 | S-knn (0,567; tốt nhất E-crop0 | S-multi 0,577 tương đương); K tất cả mask 0,708 / top-3 0,912; K = 5 ~0,53; 5 điểm làm việc; §4–§5 + 4 hình (`make_figs.py`); báo ngay theo Andy #906 |
| v0.2 | 2026-10-18 | QĐ 51 mục 4 (Andy #901 "đồng ý 1 2 3 4") — áp 8 sửa CONS-033 v0.4 §2d: (1) **5-fold nhóm theo lỗi vật lý** (seed khoá, mỗi fold 80 / 20, dHash mỗi fold, anchors chỉ từ A-anchor fold, gộp out-of-fold, phân bố thứ hạng; V2 A-dev một lần chia 2 · 4 · 4 · 5 · 3 · 11 · 2 vs gộp 11 · 21 · 21 · 27 · 16 · 57 · 11; macro 7 lớp chọn, macro 5 lớp phụ); (2) chỉ số chính **top-1 macro cấp lỗi vật lý**, cấp khung phụ; (3) chọn theo **trung bình K ∈ {3, 5, tất cả}**, báo mọi K, ghi chú K = tất cả ≠ 1 anchor / lỗi; (4) điểm chọn = **trung bình mask / box**, báo tách; (5) **bootstrap cụm ghép cặp**, "tương đương" = KTC 95 % chênh chứa 0 → cấu hình đơn giản hơn; (6) **kiểm fallback + histogram patch trên CPU trước GPU**, ngưỡng dừng đề xuất 40 %; (7) **checklist thử khô 12 mục**, cosine fp32, xáo nhãn anchors; (8) coverage–accuracy: đường cong + **3–5 điểm làm việc** có số mẫu / số sai, s1 không phải xác suất, 2 trục báo cáo, top-3 trong `uncertain_known`. Không nhận: trung bình patch, 518 / 672 ở A1, macro 5 lớp làm tiêu chí chọn. Ghi chú: 5-fold vượt một lần chia của FID-015 → FID-015 cần đồng bộ sau |
| v0.1 | 2026-10-18 | Kế hoạch đầu — Andy #873; theo FID-015 v1.0 §2–§4, §8 bước 3; dùng `anchors.py` |

## 8. Câu hỏi cho Andy (khuyến nghị in đậm)
Đã chốt ở QĐ 51: 8 sửa §2d (câu 3 v0.1 "chọn ở K = tất cả" được thay bằng trung bình K). **Không nhận** (CONS-033 §2d): thêm trung bình patch vào lưới · 518 / 672 trong A1 (để A2 nếu fallback cao) · macro 5 lớp làm tiêu chí chọn.
1. Ngưỡng dừng fallback (§2.2): **40 %** ở bất kỳ ô lớp × mask / box nào → dừng trước GPU, báo Andy?
2. Danh sách K cho điểm chọn: **{3, 5, tất cả}** (K = 1 chỉ báo, không vào điểm chọn)?
3. Lỗi bị chuyển do dHash ở fold của chính nó (không có dự đoán out-of-fold): **gom trước các lỗi cùng lớp có cặp dHash ≤ 2 vào cùng fold** (để gần như không lỗi nào bị mất), lỗi còn bị chuyển thì ghi sổ + báo số?
4. Mask / box (GPT T7): **giữ trung bình hai chế độ làm điểm chọn** (theo QĐ 51), hay Andy muốn chọn một nhóm chính?
5. (giữ từ v0.1, chưa chốt) Đầu vào DINOv2 **448 × 448** (như EXP-031 `dinov2_tile`; ba nguồn CONS-033 đồng ý giữ) và lưới quét **τ theo phân vị 0–50 của s1, δ ∈ {0; 0,01; 0,02; 0,05; 0,1}**?
6. Điểm làm việc coverage–accuracy: **Claude trình 3–5 điểm (coverage thấp / vừa / cao + "accuracy ≥ mức Andy đặt")**; Andy cho mức accuracy mục tiêu khi xem kết quả?
