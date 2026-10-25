# LVL-EXP-052 — Gọi tên lỗi bằng ảnh mẫu (anchors) trên LineVue: 5 nhánh A / B-Qwen / B-GPT / C / D cùng ảnh mẫu, cùng 122 box GT3, chấm một lần
ID: LVL-EXP-052 | Version: v0.2 | Status: DRAFT | Date: 2026-10-24
Truy vết: slide James ô 1 *"Define class — Type, **anchors**, prompts"* (SL1-1) → SRS-CS-001 · SRS §5b D-12 · [FID-015 v1.0](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) (APPROVED — nhánh A) · nguồn [20261018_andy_anchors_goi_y_nhan.md](../../docs/records/source/20261018_andy_anchors_goi_y_nhan.md) · [RPT-028 v0.2](../../docs/records/reports/LVL-RPT-028_20261024_DANH_GIA_TONG_HOP_GPT_SAM3_VA_CAI_TIEN/README.md) §9.2 (cách A–D) · Andy #1614 ("đưa ảnh mẫu của từng lớp và ảnh mẫu (anchors) ra nhãn cho từng box … a, b, c, d ghi lại đưa vào thử nghiệm") · CT-066 · CA-052 · nối tiếp [EXP-034](../LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/README.md) (Hydro)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-052 -- python experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/exp052.py <bước>` | Phần nặng: `runs/LVL-EXP-052/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Khi box lỗi **đã đúng chỗ**, cách nào gán **đúng tên lỗi** LineVue cho box đó, dùng ảnh mẫu (anchors) của khách: **A** so ảnh DINOv2 · **B** VLM (Qwen / GPT) xem ảnh mẫu từng lớp trong prompt rồi chọn lớp · **C** bộ phân loại nhẹ trên vector DINOv2 · **D** model riêng RF-DETR nhiều lớp. Cách nào đủ tốt để điền sẵn lớp trong CVAT? |
| Vì sao | GPT / Qwen gọi tên bằng chữ **không làm được** (EXP-018 / 036 / 037; RPT-028 §9.2). Chưa ai thử ảnh mẫu trên LineVue |
| Ảnh mẫu (chung mọi nhánh) | **A1** = box người vẽ có lớp trên ảnh `train_fit`: task 39 + s1b002 — 41 ảnh, 169 box (§1) |
| Tập thử | **GT3** = task 38, 24 ảnh `hold`, **122 box Andy vẽ mù** có lớp — mọi nhánh dự đoán xong rồi mới **chấm một lần** |
| Chỉ số | top-1 (+ top-3 nếu nhánh cho thứ hạng) theo box và macro 3 lớp chính · recall từng lớp · ma trận nhầm · KTC 95 % bootstrap theo ảnh · so cặp giữa các nhánh |
| Chi phí (V3) | A / C: vài phút GPU + CPU · B-Qwen: ~10 phút GPU · D: ~10 phút GPU · **B-GPT: ~1 USD** (cần Andy ok tiền) · không cần công Andy |
| Kết quả / Ổn chưa / Cải thiện | (chưa chạy) — tiêu chí §2 |

## 1. Dữ liệu (V0 — đếm 2026-10-24; ảnh ngoài git)
**Ảnh mẫu A1** (`runs/LVL-EXP-051/labels.json`, `pos`): 41 ảnh `train_fit`, 169 box — task 39 (DEC-001, cùng chuẩn với GT3) 114 + s1b002 (Andy sửa nháp Stage 1) 55:

| Lớp | crushed | long scratch | deposit | other | spaced | welded | broken |
|---|---|---|---|---|---|---|---|
| Box | 71 | 55 | 18 | 17 | 6 | 1 | 1 |

- **Không dùng gold v1 / v2 làm ảnh mẫu** — gold là thước, FID-015 §9 cấm lấy anchors từ Gold (bản v0.1 đề xuất sai — CA-052). Không dùng ảnh Hydro (FID-015 §9, FID-016).
- 1 ảnh có ở cả task 39 và s1b002 → giữ box task 39 (như EXP-051 §1).

**Tập thử GT3** (`runs/LVL-EXP-044/f85_gt3.json`, khoá EXP-044 §2.5): 24 ảnh / 13 video, 122 box, toàn bộ `chac = sure`: **crushed 54 · long scratch 40 · deposit 18** · welded 4 · spaced 3 · other 2 · bent 1 (bent không có ảnh mẫu → luôn sai, ghi riêng).

**Rò rỉ:** ảnh chung A1 ∩ GT3 = 0 · chung `group_id` 0 · dHash gần nhất 9 bit (EXP-051 §1) · **chung video 10 / 13** (đếm thô theo tên video trong `image_id`) → cùng cáp, cùng ánh sáng → số có thể lạc quan; báo riêng box GT3 thuộc video có / không có ảnh mẫu.

## 2. Năm nhánh (chốt TRƯỚC khi chạy — cùng A1, cùng 122 box GT3 vùng chuẩn = box Andy)
| Nhánh | Cách | Chốt cấu hình | Ra | FID |
|---|---|---|---|---|
| **A** (chính) | cắt box → DINOv2-small → so với mọi ảnh mẫu (kNN) | nguyên EXP-034: **E-crop0 \| S-knn**, K = tất cả, `crop_square` 448 đệm xám | top-3 + điểm giống + trạng thái `suggest` / `uncertain_known` / `possible_new_class` | FID-015 v1.0 ✅ |
| **B-Qwen** | Qwen3-VL-4B nf4 (tại chỗ) xem **tấm ảnh mẫu** (mỗi lớp 1 hàng, tối đa 5 crop / lớp, tên lớp in trên hàng) + crop box cần gọi tên → "chọn đúng 1 tên trong danh sách" | ảnh mẫu chọn tất định (seed 0, mỗi crop khác `group_id` nếu đủ); prompt + danh sách 7 lớp ghi trong `config.yaml` trước khi chạy; trả lời ngoài danh sách = sai | top-1 | **chưa có** — FID-015 v1.1 |
| **B-GPT** | như B-Qwen, cùng tấm ảnh mẫu + cùng prompt, model `gpt-6.1-sol` (như EXP-037), `image_detail: high` | như trên; LineVue được gửi AI ngoài (QĐ 36) | top-1 | **chưa có** — FID-015 v1.1 + Andy ok tiền |
| **B0** (đối chứng của B) | như B nhưng **không có tấm ảnh mẫu**, chỉ danh sách tên + định nghĩa chữ (DEC-001) | cùng prompt bỏ ảnh mẫu; chạy với Qwen (0 USD); GPT chỉ khi Andy ok | top-1 | như B |
| **C** | logistic (cân lớp) trên vector DINOv2 E-crop0 của A1 | `class_weight=balanced`, C = 1, seed 0, không dò | top-3 theo xác suất | **chưa có** — FID-015 v1.1 |
| **D** | RF-DETR Small **nhiều lớp** train trên A1 (dữ liệu + chia valid như EXP-051) → dự đoán trên ảnh GT3 → lớp của box dự đoán **trúng tâm** box GT3 | công thức EXP-051 (15 epoch, batch 2, accum 8, seed 0), giữ 7 lớp | top-1 trên box được tìm thấy + tỉ lệ box tìm thấy | FID-017 F6 (EXP-051 đã duyệt 1 lớp) — cần Andy xác nhận bản nhiều lớp |

**Lưu ý so sánh:** A / B / C nhận **box Andy** (gọi tên khi vùng đúng). D phải **tự tìm vùng** → chỉ chấm tên trên box D tìm thấy; báo kèm tỉ lệ tìm thấy (dự kiến thấp — EXP-051 R 0,09). D là mốc tham chiếu, không so thẳng.

| Mục chung | Chốt |
|---|---|
| Mốc | đoán mọi box = crushed: top-1 box **54 / 122 = 0,44**, macro 3 lớp **0,33** · xáo nhãn ảnh mẫu (A, C — sanity) |
| Chỉ số chính | **top-1 macro 3 lớp chính** (crushed · long scratch · deposit) |
| **ĐẠT** (đề xuất — Andy chốt) | cận dưới KTC 95 % top-1 macro **> 0,33** **và** top-1 box **> 0,44** |
| **KHÔNG ĐẠT** | cận trên KTC top-1 macro ≤ 0,33 |
| INCONCLUSIVE | còn lại |
| So nhánh | hiệu top-1 ghép cặp (cùng box) A − B-Qwen · A − B-GPT · A − C · B − B0, KTC bootstrap theo ảnh — **mô tả**, chọn nhánh vào pipeline do Andy quyết |
| Ghi thêm | recall từng lớp · ma trận nhầm · coverage–accuracy theo điểm giống (A, C) · giây / box · USD (B-GPT) · video có / không ảnh mẫu · 4 lớp hiếm chỉ mô tả |
| Rủi ro ghi trước | box DEC-001 mảnh (~22 px) → crop phóng to · lớp lệch (crushed 44 %) · ảnh mẫu ít ở lớp hiếm (welded 1, broken 1) · chung video → lạc quan · B: Qwen 4B có thể không đọc nổi tấm 7 hàng (EXP-049) |

## 3. Cách chạy (dự kiến — mọi dự đoán trước, chấm sau)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `data` | CPU | gom A1, chuẩn tên lớp, kiểm vai trò (chỉ `train_fit`) + rò; dựng **tấm ảnh mẫu** cho B (lưu PNG + sha256) | `results/data.json`, `runs/LVL-EXP-052/anchor_sheet.png` |
| `embed` | GPU | E-crop0 cho 169 box A1 + 122 box GT3 | `runs/LVL-EXP-052/emb.npz` |
| `predA` / `predC` | CPU | kNN / logistic | `preds_A.jsonl`, `preds_C.jsonl` |
| `qwen` | GPU | B-Qwen + B0-Qwen | `preds_Bqwen.jsonl`, `preds_B0qwen.jsonl` |
| `gpt --confirm-cost` | API | B-GPT (+ B0-GPT nếu Andy ok); in ước token trước, chỉ gọi khi có `--confirm-cost` | `preds_Bgpt.jsonl` |
| `d_train` / `d_predict` | GPU | RF-DETR nhiều lớp trên A1 → ảnh GT3 | `preds_D.jsonl` |
| `dev` | CPU | bỏ-một-nhóm trong A1 cho A / C (thấy trước, bắt lỗi code — không chọn cấu hình) | `results/dev.json` |
| `score` | CPU | **một lần**, khi đủ preds mọi nhánh đã chạy → bảng + hình (ma trận nhầm, coverage–accuracy, 6 ví dụ đúng / sai mỗi nhánh) | `results/score.json` |

- Thử khô trước (`--dry`, 3 box / nhánh) — kiểm toạ độ crop + tấm ảnh mẫu bằng hình; B-GPT thử khô 1 lượt (Andy ok).
- Không chạy gì trên `inspection_14` / gold_final; không dùng gold v1 / v2.
- Ước token B-GPT (V3): EXP-037 trung bình ~2.600 token vào / lượt (1,93 M / 750) ≈ 0,0067 USD; 2 ảnh / lượt (tấm ảnh mẫu + crop) `high` → ~2–3 lần → **~0,5–1 USD / 122 box**. Bước `gpt` in ước thật trước khi gọi.

## 4. Andy cần quyết trước khi code — **Andy đồng ý cả 4 (QĐ 116, #1615); làm sau khi thảo luận RPT-028 xong; còn chờ: Andy duyệt văn bản FID-015 v1.1 + README này → APPROVED**
1. Duyệt **FID-015 v1.1** thêm nhánh B (VLM + tấm ảnh mẫu) và C (logistic) — hiện FID-015 chỉ phủ A.
2. D (RF-DETR nhiều lớp) có làm trong EXP này không.
3. B-GPT: ok ~1 USD (+ B0-GPT).
4. Tiêu chí ĐẠT §2.

## 5. Kết quả
(chưa chạy)

## 6. Kết luận
(chưa chạy)

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-24 | Andy #1614: thêm nhánh **B-Qwen / B-GPT / B0** (ảnh mẫu từng lớp trong prompt VLM), **C** (logistic trên DINOv2), **D** (RF-DETR nhiều lớp); mọi nhánh cùng ảnh mẫu A1, cùng GT3, chấm một lần · **bỏ gold v1 khỏi ảnh mẫu** (FID-015 §9 — CA-052) |
| v0.1 | 2026-10-24 | Nháp đầu (Andy #1609) — chỉ nhánh A, ảnh mẫu A1 + gold v1 (sai, CA-052) |
