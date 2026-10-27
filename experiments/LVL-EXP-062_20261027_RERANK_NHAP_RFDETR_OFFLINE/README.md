# LVL-EXP-062 — Xếp hạng lại nháp RF-DETR offline (không train lại): đưa vết đã "thấy" vào top 10
ID: LVL-EXP-062 | Version: v0.1 | Status: DRAFT | Date: 2026-10-27
Truy vết: SRS-P1-004 · SRS-ST2-001 · slide James 1 ô 3 (*"finds items — boxes"*) · [FID-018 v1.5](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) §3.5.2 (cấu hình nguồn nháp: NMS · top K) · **QĐ 157** ([nguồn](../../docs/records/source/20261027_andy_qd157_ket_luan_cons049.md); [CONS-049](../../docs/records/consultations/LVL-CONS-049_20261027_GIAI_PHAP_TIEP_THEO_SAU_D9_REQUEST.md) §3 mục 3 — P1 · G6 · **T4**) · [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) §4h (6d) E1 / (6e) E2 · CA-070 (E1 cùng luật IoU)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-062 -- python experiments/LVL-EXP-062_20261027_RERANK_NHAP_RFDETR_OFFLINE/exp062.py <bước>` | Phần nặng: `runs/LVL-EXP-062/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | E1 (VALID, cùng luật IoU ≥ 0,3, CA-070): **88 %** vết có nháp khớp ở đâu đó nhưng chỉ **31 %** trong top 10 (15 % hạng 11–20 · 41 % > 20). Câu hỏi: **chỉ đổi cách xếp hạng** nháp RF-DETR R1-tile đã có (không train, không model mới) có đưa thêm vết khớp vào top 10 mà **không** tăng nháp sai không |
| Chỉ số chính | **R IoU ≥ 0,3 @ K 10** (ghép 1–1) — GPT T4: luật chạm thưởng box to; báo kèm R chạm @10 · P · FP / ảnh · diện tích nháp / vết (trung vị) · đường K 3 / 5 / 10 |
| Đầu vào | **Dự đoán ngoài-phần E2 đã lưu** (V0: `runs/LVL-EXP-056/cv_e2/fold0…4/raw_R1-tile.json` — mỗi ảnh `raw` ~900 nháp + `nms` ~280 nháp, checkpoint cuối) · 100 ảnh / 738 vết / 15 lượt (+ `old_defect_folder`) · nhãn người như E2 · khung cáp E2 · ảnh gốc (chỉ cho C5) |
| Đầu ra | `results/rerank.json` (mỗi ứng viên: chỉ số gộp + theo lượt + KTC) · `results/selection.json` (khoá) · chẩn đoán VALID **một lần** sau khi khoá |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | **Mốc = xếp hạng hiện tại** (điểm RF-DETR sau NMS 0,5, top 10) trên **cùng** dự đoán ngoài-phần |
| Cải thiện | ứng viên thắng → đề xuất đổi cấu hình nguồn nháp (FID-018 §3.5.2) cho **D4 / D5** (Andy duyệt); **không** đổi giữa D3 (EXP-057 dùng cấu hình hiện tại) |

## 1. Mục tiêu
Ba tư vấn CONS-049 đồng ý: nút thắt vị trí là **xếp hạng**, và xếp hạng lại offline là đòn bẩy rẻ nhất (0 GPU, 0 USD, 0 giờ Andy). GPT T4: giữ K = 10 làm đối chứng, thử theo thứ tự chi phí, **không** coi điểm ảnh mẫu là xác suất "có vết", chọn bằng **ngoài-phần theo video**, VALID chỉ chẩn đoán.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Ứng viên (danh sách khoá — không thêm sau khi xem số):**
| # | Ứng viên | Ý | Tham số |
|---|---|---|---|
| C0 | **Mốc** | điểm RF-DETR, NMS 0,5, top 10 | — |
| C1 | Hiệu chỉnh theo ô | điểm chuẩn hoá trong từng ô 512 px (thứ hạng trong ô / điểm ÷ điểm lớn nhất ô) — ô "nóng" không chiếm hết top 10 | ô tính lại từ box + khung cáp (`rfdetr_tiles.square_tiles`) |
| C2 | Bớt trùng | NMS chặt hơn **0,3** + bỏ box nằm ≥ 80 % trong box điểm cao hơn | — |
| C3 | Phạt box to | điểm × phạt khi diện tích box > q75 diện tích nháp của ảnh | 1 tham số α ∈ {0,5; 0,75} |
| C4 | Đa dạng theo vị trí dọc cáp | chia dải cáp 5 đoạn, top 10 lấy vòng tròn theo đoạn (khác hạn mức **theo ô** đã thử ở E2 — ΔR −0,005) | — |
| C5 | Tương phản cục bộ | điểm' = điểm + w × z(tương phản trong box so với dải cáp quanh box) — **CPU, đọc ảnh**, không DINOv2 | w ∈ {0,1; 0,2; 0,3} |
Điểm ảnh mẫu (DINOv2) **không** thử ở đây (GPT T4; và ảnh mẫu chung video VALID — CA-069).

**2.2 Chọn tham số trong ứng viên:** C3 / C5 có tham số → chọn bằng **bỏ-một-phần** (4 phần chọn, phần thứ 5 đo; lặp 5 lần) — số báo cáo luôn là dự đoán ngoài-phần.

**2.3 Luật thắng (khoá, so với C0, gộp 100 ảnh):** ΔR IoU 0,3 @10 **≥ +0,05** và cận dưới KTC 95 % bootstrap **theo lượt** > 0 · ≥ **9 / 15** lượt không kém · FP / ảnh **≤ C0 × 1,1** · diện tích nháp / vết (trung vị) **≤ × 2** → `WINNER`; nhiều ứng viên đạt → chọn ΔR lớn nhất, hoà → ít tham số hơn. Không ứng viên nào đạt → `INCONCLUSIVE` (ΔR > 0 nhưng hụt luật) hoặc `KHONG_DAT` → **giữ C0, đóng hướng xếp hạng** (GPT: "không tiếp tục dò nhiều cấu hình"). Báo kèm R chạm, P, đường K — **không** dùng để chọn.
**2.4 VALID (chẩn đoán, một lần):** sau khi khoá `selection.json`, chấm C0 vs ứng viên chọn trên VALID 15 ảnh (dự đoán đã lưu `runs/LVL-EXP-056/chinh_thuc/raw_*`) — chỉ mô tả; VALID đã đọc nhiều lần (GPT T4). GT3 / I-gold **không** dùng.
**2.5 K thích nghi:** chỉ **mô tả** đường "ngưỡng điểm → số nháp / ảnh → R / FP" trên ứng viên chọn; **không** đổi K mặc định ở EXP này (GPT T4 / T14).
**2.6 Giới hạn:** 100 ảnh / 15 lượt nhưng mỗi phần train ít ảnh hơn bản chính thức (85 ảnh) → P thấp hơn (E2 P 0,41) · nhãn người thiếu (CA-067) → FP có thể là vết thật (E3 chưa làm) · tương phản phụ thuộc ánh sáng từng video.

## 3. Cách chạy (code viết sau khi duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `prep` | CPU | đọc dự đoán ngoài-phần E2 + nhãn + khung cáp; tính lại C0 khớp số E2 (R1-tile R chạm 0,550 — kiểm tái lập, lệch > 0,005 → dừng) | `runs/LVL-EXP-062/prep.json` |
| `feat` | CPU | tương phản cục bộ cho nháp sau NMS (C5) | `runs/LVL-EXP-062/contrast.npz` |
| `rerank` | CPU | C0–C5, chọn tham số bỏ-một-phần, chỉ số + KTC theo lượt | `results/rerank.json` |
| `select` | CPU | luật §2.3 → khoá | `results/selection.json` |
| `valid` | CPU | chẩn đoán VALID một lần (§2.4) | `results/valid_diag.json` |
Dùng lại hàm chấm EXP-056 (`stage0_e2e.one_to_one`, ghép IoU của E1 — `e1_diag.py`), `rfdetr_tiles.nms_keep` / `square_tiles`. Chi phí (V3): Claude ~2–3 giờ code + chạy CPU · **0 GPU · 0 USD · 0 giờ Andy**.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không train lại (QĐ 157: chưa train thêm trước khi đo công người) · không gộp R0 + R1 (E2: hụt luật, box R0 × 6,7) · không hạn mức theo ô (E2 không giúp) · không điểm ảnh mẫu (GPT T4 + CA-069) · không chọn trên VALID / GT3.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-27 | Kế hoạch (QĐ 157 — CONS-049 §3 mục 3; Andy #1988 "ok"): 6 ứng viên khoá (C0 mốc · C1 hiệu chỉnh theo ô · C2 bớt trùng · C3 phạt box to · C4 đa dạng vị trí · C5 tương phản), chọn trên dự đoán ngoài-phần E2, chỉ số chính R IoU 0,3 @10, luật thắng ghi trước, VALID chẩn đoán một lần — chờ Andy duyệt |
