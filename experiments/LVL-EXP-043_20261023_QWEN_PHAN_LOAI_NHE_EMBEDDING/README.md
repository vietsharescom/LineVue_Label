# LVL-EXP-043 — Qwen F8.3 (a): bộ phân loại nhẹ trên embedding Qwen đóng băng — có hơn điểm YES / NO zero-shot không?
ID: LVL-EXP-043 | Version: v0.1 | Status: DRAFT | Date: 2026-10-23
Truy vết: SRS-P1-002 · SRS-P1-005 · [3 slide James](../../docs/records/source/20261009_james_slides/all.jpg) ô 3 (VLM tìm vật) + vòng 2 stage (model riêng của dự án) · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.3 (a) · [EXP-041](../LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4e (Q0 PASS 0,783) · QĐ 96–100 · CONS-040 (GPT T7) · Andy #1479 / #1480 "ưu tiên qwen cải thiện ngay"
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-043 -- python experiments/LVL-EXP-043_20261023_QWEN_PHAN_LOAI_NHE_EMBEDDING/exp043.py <items|feats|score>` | Phần nặng: `runs/LVL-EXP-043/` (ngoài git)

> **TẠM DỪNG (CA-045, Andy #1481):** F8.3 nằm ngoài thứ tự FID-017 §3.8 (Tuần 1 = F8.1 README khi Q0 PASS; F8.3 chỉ sau F8.1 có tín hiệu — §0). Giữ bản DRAFT làm hồ sơ; **không chạy** trừ khi Andy đổi quyết định.

> **Điều kiện mở F8.3 — Andy cần chốt (Q1 §6):** FID-017 §0 ghi F8.3 chỉ khi "F8.1 có tín hiệu + Andy duyệt từng việc"; §3.9 ghi "khi **Q0 hoặc** F8.1 cho thấy Qwen phân biệt được vùng". Q0 đã PASS (0,783). Andy #1480 "ưu tiên qwen cải thiện ngay" → đề xuất đi theo §3.9. **Chưa chạy GPU.**

> Số dữ liệu dưới đây là **V0**: bước `items` (CPU, không model, 2026-10-23 10:59 UTC, ngoài `run_exp.py` vì README chưa duyệt) → [results/items_meta.json](results/items_meta.json).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Q0 cho thấy Qwen **nhận ra** vùng lỗi đã khoanh (AUROC 0,783) bằng điểm YES / NO zero-shot. Hỏi: học một **bộ phân loại nhẹ** (logistic) trên vector ẩn của chính Qwen (không train Qwen) bằng nhãn người đã duyệt trong `train_fit` có tách vùng lỗi / vùng sai tốt hơn không? Nếu có → điểm này thay `s` trong luật V1-rank (F8.1) và mở F8.3 (b) QLoRA |
| Chỉ số | Cấp vùng, có điểm (bảng E10): **AUROC** dương vs N1 (ứng viên Andy đã xoá) + AUPRC, KTC 95 % bootstrap theo đơn vị vật lý; **ΔAUROC cặp** so điểm zero-shot `s` trên **cùng ô** |
| Đầu vào | Train: lô Stage 1 `s1b002` (`train_fit`, Andy duyệt CVAT 20/10). Chấm: 472 ô Q0 của EXP-041 trên gold_dev |
| Đầu ra | Vector ẩn 604 ô (lớp −1 / −9) · bộ phân loại · `results/f83a.json` (sinh khi chạy `score`) |
| Độ chính xác | (điền khi chạy) |
| Ổn chưa | (điền khi chạy) |
| So với | Qwen zero-shot Q0 biến thể M, NF4: AUROC 0,783 [0,731; 0,832] (EXP-041 §4e) |
| Cải thiện | (điền khi chạy) |

## 1. Mục tiêu
1. Đo xem nhãn người đã có (rẻ, đã làm) có nâng được khả năng **xác minh vùng** của Qwen mà không cần fine-tune (FID-017 F8.3 a — GPT T7 thứ tự a trước b).
2. Có số để quyết: (a) dùng điểm bộ phân loại thay `s` trong V1-rank (F8.1), (b) có đáng thử QLoRA (F8.3 b, 1–2 ngày VRAM) không.

**Không trả lời:** Qwen tự tìm vết (Q1 đã FAIL); chất lượng trên gold_final; nhãn lớp (chỉ "có vết / không").

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy)
### 2.1 Dữ liệu (V0 `items`)
| Tập | Nguồn | Số | Ghi chú |
|---|---|---|---|
| Train dương | 57 vết Andy duyệt trong `s1b002` (`human_new` 27 · `draft_accepted` 18 · `draft_edited` 12) | **48** | sau khi bỏ ảnh rò rỉ |
| Train âm khó | nháp Qwen **tự nhiên** (bỏ 11 nháp cài lỗi) Andy **xoá** | **67** | đúng loại âm FID §3.9: "vùng bị người loại" |
| Train âm phụ | 2 ô ngẫu nhiên / ảnh trên mask cáp, không chạm nhãn / nháp (seed 43) | **17** | 1 ảnh không có mask cáp → không lấy |
| Train tổng | 16 ảnh · **11 lượt quay** · tất cả `train_fit` (kiểm trong code) | **132** | nhỏ — KTC rộng |
| **Bỏ vì rò rỉ** | ảnh train có dHash ≤ 6 với bất kỳ ảnh gold_dev (F0 tầng 3) | **4 ảnh / 5 cặp** | `dropped_near_dup_images` |
| Chấm (eval) | **cùng ô Q0** EXP-041: 188 vết gold v1 · N1 184 ứng viên Andy xoá · N2 100 ô ngẫu nhiên | 472 | gold_dev — DEV_EXPLORE |

**Kiểm nguồn gốc thước (bài học CA-044):** nhãn tập chấm **không do Qwen sinh** — dương gold v1 đến từ vùng nóng 126 / GPT 60 / Andy 2 / **Qwen 0** (PROJECT_STATUS, CA-039); N1 = ứng viên EXP-038 (vùng nóng / GPT / RF-DETR / M2F), không có Qwen. Âm train = lỗi của Qwen → bộ phân loại học "loại kiểu sai của Qwen", chấm trên kiểu sai **khác nguồn** → phép thử chuyển giao, không vòng tròn.

### 2.2 Đặc trưng + bộ phân loại
- Ô + câu hỏi **giống hệt Q0** (biến thể M): ô vuông 4× cạnh dài (128–640 px) → 448², khung đỏ 2 px, câu "Does the marked region contain a visible structural defect…". Qwen3-VL-4B **NF4** (như Q0), 1 lượt forward / ô.
- Vector: trạng thái ẩn tại **vị trí cuối prompt** (vị trí sinh YES / NO) — **lớp cuối (chính)**, lớp −9 (phụ). Cùng lượt lấy lại `s` → **kiểm tái lập** với `s` Q0 đã lưu (lệch lớn → dừng, báo).
- Logistic L2, chuẩn hoá fit **chỉ trên train**, `class_weight = balanced`, `C ∈ {0,001; 0,01; 0,1; 1}` chọn bằng **leave-one-run-out** trên train (AUROC). **Không nhìn tập chấm khi chọn.**
- Phụ (ghi trước): **trung bình z-score** của `s` và điểm bộ phân loại.

### 2.3 Tiêu chí (ba trạng thái, như QĐ 96)
| Kết quả | Điều kiện (lớp cuối, dương vs N1, cùng 372 ô) | Hệ quả |
|---|---|---|
| **PASS** | cận dưới KTC 95 % ΔAUROC (bộ phân loại − `s`) **> 0** | đề xuất thay `s` bằng điểm bộ phân loại trong V1-rank (F8.1) · đề xuất F8.3 (b) QLoRA (Andy duyệt) |
| **FAIL** | cận trên KTC ΔAUROC **< +0,02** | không hơn zero-shot với nhãn hiện có → không dùng; F8.3 (b) chỉ khi có thêm nhãn |
| **INCONCLUSIVE** | còn lại | ghi "chưa đủ bằng chứng"; mở lại khi có lô nhãn mới (F2 / F6) |
- Báo kèm: AUROC theo lớp (spaced strand riêng) · dương vs N2 · CV-AUROC trên train · giây / ô.
- Số trên gold_dev là **dev** (đã dùng ≥ 15 lần; ô Q0 "lý tưởng" quanh vết đã biết) — chỉ xếp hạng nội bộ, không dùng cho cổng.

## 3. Cách chạy
- [config.yaml](config.yaml) (`uses_config` EXP-041 cho model / dữ liệu) · seed 43 · `items` (đã chạy) → `feats` (GPU) → `score` (CPU).
- GPU: 604 lượt × ~1,3 s (V0 Q0 NF4 1,284 s / mục) ≈ **13–15 phút**, RTX 2060, **0 USD**. Không tải model mới (Qwen3-VL-4B đã có, licence Apache-2.0 — EXP-041 config).
- Không chạy gì trên `inspection_14` / gold_final / `hold`.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Câu hỏi cho Andy trước khi duyệt
| Q | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Mở F8.3 theo FID-017 §3.9 ("Q0 hoặc F8.1") thay vì §0 ("F8.1 có tín hiệu")? | **Có** (Andy #1480 ưu tiên Qwen); ghi đính chính FID-017 §0 cho khớp §3.9 |
| Q2 | Train chỉ 132 ô / 11 lượt quay (một lô Stage 1) — chấp nhận như **thử tín hiệu**? | Có; kết quả INCONCLUSIVE là khả năng cao, không phải thất bại |
| Q3 | Tiêu chí §2.3 được chưa? | Duyệt |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Kế hoạch + bước `items` (CPU, V0) — Andy #1480; chờ duyệt mới chạy GPU |
