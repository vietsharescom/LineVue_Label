# LVL-RPT-026 — Thước đo quyết định kết quả đánh giá model: dataset LineVue, GT1 (gold v1) → GT2 (gold v2), GPT S2 vs Qwen
ID: LVL-RPT-026 | Version: v0.1 | Status: DRAFT | Date: 2026-10-23
Truy vết: SRS-CS-002 / 003 / 008 (gold do người, chấm mọi model trên gold) · SRS-P1-002 · [FID-017 v1.2](../../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.4 · [EXP-045](../../../../experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md) (audit mù) · [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) (chấm lại, §1b–§1d, §4b) · QĐ 103 · CA-044 · CA-046 · Andy #1501
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy + dev + AI theo dõi FID-017** | Số: **V0** = đếm / tính từ tệp kết quả EXP-045 / EXP-048 trong phiên 23/10 (không chạy lại model — Andy "không cần làm lại")

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Muốn chứng minh | **Thước đo (ground truth) quyết định kết quả đánh giá model.** Cùng box dự đoán đã lưu của GPT S2 và Qwen, chỉ đổi GT → F1 đổi, thứ hạng đổi |
| GT1 | `gold_linevue v1` = 188 vết / 50 ảnh gold_dev, làm từ ứng viên GPT + bản đồ (không có Qwen) |
| GT2 | **`gold_linevue v2`** = GT1 + **59 vết** Andy xác nhận "vết thật, gold v1 bỏ sót" trong audit mù 124 box (EXP-045) = **247 vết** |
| Kết quả | GPT S2 F1 **0,441 → 0,416** · Qwen A11_vote2 F1 **0,194 → 0,419** — từ "Qwen thua xa" thành "ngang nhau" chỉ vì đổi thước |
| Nhưng | 44 / 59 vết thêm là **chấm rất nhỏ** (< 1.500 px²); bỏ chúng (196 vết) → GPT 0,443 · Qwen 0,202 → kết luận lại đảo về như GT1 |
| Quyết | **Tạm chấp nhận GT2 = gold_linevue v2 để đi tiếp** (QĐ 103, dev, không độc lập) · lập **GT3** từ ảnh ngẫu nhiên, Andy vẽ mù (việc mở CT-059) |

## 1. Dataset LineVue (phép chia v4, LVL-DS-002, 2.230 ảnh — V0 `inventory048.py`)
| Vai trò | Ảnh | anomaly / good (nhãn khách) | Lượt quay | Vai trò trong đánh giá |
|---|---|---|---|---|
| `train_fit` | 1.283 | 697 / 586 | 17 | train Stage 2 · kho ảnh lành B0 (526) · lô Stage 1 |
| `train_dev` (ngoài gold_dev) | 246 | 132 / 114 | 13 | dev rộng (114 good = ảnh lành kiểm riêng F3) |
| **gold_dev** (⊂ train_dev) | **50** | 25 / 25 | 14 | **ảnh của GT1 / GT2** — dev, chung lượt quay với `train_fit` |
| `hold` | 424 | 265 / 159 | 15 | để riêng (63 % gần trùng `train_fit`) |
| `test` = gold_final | 226 | 120 / 106 | 1 (`inspection_14`) | đề thi, chưa lộ |
![Dataset LineVue phép chia v4](figs/dataset.png)

## 2. GT1 — gold_linevue v1 (EXP-038, 19–20/10) làm từ gì
1. 7 nguồn máy đề xuất ứng viên trên 50 ảnh: **GPT** S1 / S2 · **bản đồ** DINOv2 / PatchCore / AnomalyCLIP · RF-DETR · Mask2Former → gộp, ≤ 10 / ảnh → **SAM 3** vẽ mask.
2. Andy duyệt trong CVAT (task 33): giữ / sửa / xoá ứng viên, thêm vết thiếu.
3. Kết quả: **188 vết** / 45 ảnh · box = **khung bao mask SAM 3** (188 / 188) · cỡ trung vị 43 × 92 px · lớp: crushed 73 · long scratch 56 · spaced strand 36 · deposit 12 · other 8 · welded strand 3.
4. Nguồn ứng viên của 188 vết: **chỉ bản đồ 126 · chỉ GPT 56 · GPT + bản đồ 4 · Andy tự vẽ 2 · Qwen 0**.

**Giới hạn của GT1:** chỉ có vết mà nguồn **đã đề xuất** (Andy gần như không vẽ thêm) → **thiếu vết** (audit: 35 % vùng ngẫu nhiên trên cáp có lỗi không ghi) · **nghiêng về GPT + bản đồ**, Qwen bị loại khỏi pool → box đúng của Qwen bị tính sai.

## 3. GT2 — gold_linevue v2 (QĐ 103) làm từ gì
1. Lấy box **bị tính sai (FP) trên GT1** của 3 nguồn — **dự đoán đã lưu trên cùng 50 ảnh** (không ảnh mới, không chạy lại):
   | Nguồn | Là gì | Box "sai" lấy |
   |---|---|---|
   | Qwen A11_vote2 | Qwen3-VL-4B NF4 zero-shot, dải cáp 3 ô ×2,5, gộp 4 cách hỏi (A3 · A8 · A10 · A9), giữ box ≥ 2 cách cùng thấy (EXP-041) | 82 / 82 |
   | GPT S2 | `gpt-6.1-sol`, dải cáp ×2, câu A-box (EXP-038) | 17 / 17 |
   | Bản đồ top 3 | DINOv2 / PatchCore / AnomalyCLIP, ngưỡng phân vị / ảnh (EXP-031 / 038) | 30 / 80 (ngẫu nhiên) |
   | Vùng ngẫu nhiên trên cáp | mốc nền, không chạm gold / ứng viên | 20 |
2. Gộp box trùng giữa nguồn → **124 mục**, ẩn tên nguồn → CVAT task 37 (box xanh `audit` + box đỏ `gold_v1` chỉ để xem).
3. Andy **chỉ gắn nhãn** mỗi box xanh: `real_defect` / `not_defect` / `uncertain`; nếu thật → `gold_co_box_lech` (vết đã có trong GT1) hay `loi_chua_ghi` (GT1 bỏ sót). **Không vẽ lại box.**
4. **59 mục `real_defect` + `loi_chua_ghi` → thêm vào GT1** với lớp `missed_defect`, **box = box của nguồn** → **GT2 = 247 vết**. GT1 giữ nguyên (`gold_linevue/v1`, hash `b1467104…`); GT2 ở `projects/linevue/gold_linevue/v2` (hash `09c17ed9…`, `build_gold_v2.py`), mỗi vết thêm ghi `provenance` (audit_id, nguồn, cờ nằm trong box v1).
| GT2 = GT1 + 59 | Số |
|---|---|
| 59 vết thêm theo nguồn | chỉ Qwen 39 · GPT S2 8 · GPT + Qwen 5 · ngẫu nhiên 3 · bản đồ 2 · bản đồ + Qwen 1 · cả ba 1 (**Qwen có mặt 46**) |
| Cỡ | **rất nhỏ < 1.500 px² 44** · vừa 10 · lớn 3 · rất lớn 2 — trung vị **13 × 29 px** (GT1: 43 × 92) |
| Nằm trong một box GT1 (IoA ≥ 0,5) | 19 (có thể đếm trùng một vết) |
![Thành phần GT2](figs/gt_composition.png)

## 4. Chỉ số GPT S2 vs Qwen: GT1 → GT2 (box dự đoán **không đổi**)
F1 = 2·TP / (2·TP + FP + FN); ghép 1-1 Hungarian, IoU ≥ 0,3; không dùng TN.
| | Thước | Số vết GT | Box dự đoán | TP | FP | FN | P | R | **F1** |
|---|---|---|---|---|---|---|---|---|---|
| **GPT S2** | GT1 | 188 | 75 | 58 | 17 | 130 | 0,773 | 0,309 | **0,441** |
| | **GT2** | 247 | 75 | 67 | 8 | 180 | 0,893 | 0,271 | **0,416** |
| | GT2 bỏ chấm nhỏ | 196 | 75 | 60 | 15 | 136 | 0,800 | 0,306 | 0,443 |
| **Qwen A11_vote2** | GT1 | 188 | 111 | 29 | 82 | 159 | 0,261 | 0,154 | **0,194** |
| | **GT2** | 247 | 111 | 75 | 36 | 172 | 0,676 | 0,304 | **0,419** |
| | GT2 bỏ chấm nhỏ | 196 | 111 | 31 | 80 | 165 | 0,279 | 0,158 | 0,202 |
![Trước / sau đổi thước](figs/before_after.png)

## 5. Vì sao chỉ số thay đổi
1. **TP tăng vì box "sai" trở thành "đúng"**: 59 vết thêm **chính là box FP** của các nguồn được Andy xác nhận → khi chấm lại, box khớp với chính nó (IoU = 1) → FP → TP. GPT +9 (17 FP → 8), Qwen +46 (82 FP → 36).
2. **Qwen tăng nhiều hơn vì có nhiều FP được audit hơn**, không phải vì tỉ lệ đổi cao hơn: GPT 9 / 17 = 53 % · Qwen 46 / 82 = 56 %.
3. **Recall có thể giảm** khi mẫu số tăng (188 → 247): GPT R 0,309 → 0,271 (vết thêm phần lớn do Qwen khoanh, GPT không có).
4. **Cỡ box quyết định:** box GT1 = cả vùng lỗi (43 × 92); box thêm = chấm nhỏ Qwen khoanh (13 × 29). 40 / 46 vết thêm có Qwen là chấm < 1.500 px²; 16 nằm trong vết GT1 có sẵn; chỉ ~2 là vết cỡ thường ngoài GT1. Bỏ chấm nhỏ → Qwen về 0,202.
5. **Kết luận:** cùng một model, cùng box dự đoán — F1 của Qwen đi từ 0,19 → 0,42 → 0,20 **chỉ do định nghĩa GT**. Thước đo (nguồn ứng viên, ai vẽ box, đơn vị "một vết", cỡ tối thiểu) **quyết định** đánh giá model nhiều như chính model.

## 6. Quyết định + việc tiếp
- **QĐ 103 (Andy #1501):** tạm chấp nhận **GT2 = gold_linevue v2** để đi tiếp (dev, không độc lập; báo kèm "GT2 bỏ chấm nhỏ" như độ nhạy). GT1 giữ nguyên để so.
- **CT-059 — GT3 (Andy #1501 "sẽ thử lại random"):** chọn **ảnh ngẫu nhiên** (đề xuất từ phần `hold` không gần trùng `train_fit`, 20–30 ảnh — F8.5), Andy **vẽ mù toàn bộ vết** không xem đề xuất, theo **quy ước chốt trước**: "một vết = cả vùng lỗi" + cỡ tối thiểu (câu hỏi James V7) → sau đó mới xét pool mọi nguồn (che tên) → GT3 = bản phân xử. Lý do: GT2 vẫn chỉ thêm được vết mà nguồn đã khoanh (82 box "sai" của Qwen là gốc phần lớn vết thêm).
- Kết luận chính thức GPT vs Qwen chỉ trên GT3 / gold_final.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Bản đầu (Andy #1501): dataset, GT1 / GT2, bảng trước / sau, 3 hình, QĐ 103, CT-059 GT3 |
