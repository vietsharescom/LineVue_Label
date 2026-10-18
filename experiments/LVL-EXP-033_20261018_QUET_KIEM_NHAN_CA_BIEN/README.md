# LVL-EXP-033 — FID-014 bước 0–3: khoá vai trò nhóm + nhóm dự trữ Gold, rubric, đợt 0 ngẫu nhiên mù (có phép thử hiện / ẩn nhãn gốc), chấm điểm xếp hàng (niêm phong)
ID: LVL-EXP-033 | Version: v0.2 | Status: DRAFT | Date: 2026-10-18
Truy vết: [LVL-FID-014](../../docs/features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) **v1.0 APPROVED** §2, §3, §4, §5 (giai đoạn 1), §8 bước 0–3 · QĐ 43 / 45 / 46 · SRS §5b D-11 (DQ-001) · SRS-CS-002 / 003 / 004 · nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../../docs/records/source/20261018_andy_kiem_nhan_gold_ca_bien.md), [20261018_andy_gold_quy_trinh.md](../../docs/records/source/20261018_andy_gold_quy_trinh.md) · Andy #873 "đồng ý viết cả 2 README EXP-033 EXP-034" · CA-021 / CA-026 (không chạm tập khoá) · CA-027 (thử khô GPU trước khi chạy dài)
Owner: Andy Phan | Author: Claude | Code: `src/lvl/label_audit.py` (có, 13 test) + `exp033.py` (viết sau khi README duyệt) | Rubric: [rubric_v1.0.md](rubric_v1.0.md) (nháp) | Phần nặng + ảnh xem: `projects/linevue/label_review/`, `runs/LVL-EXP-033/` (ngoài git; thẻ + sha256 trong git)

> **v0.2 DRAFT — viết lại toàn văn theo FID-014 v1.0** (v0.1 viết trước khi FID-014 chốt: "3 model độc lập", "4 nhóm", Gold lấy từ tập đã kiểm — **bỏ hết**). Phạm vi README này = **bước 0–3** (chuẩn bị + đợt 0 + chấm điểm niêm phong). Đợt 1… / vòng 2 / gán Gold = phiên bản README sau (cần số đợt 0). Số ghi "**đề xuất**" — Andy chốt khi duyệt.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chuẩn bị để **kiểm nhãn Good / Anomaly LineVue** và **tạo Gold** đúng FID-014: khoá ai được dùng nhóm ảnh nào, rút nhóm Gold trước khi ai xem, có rubric, đo thực tế 50 ảnh đầu (đợt 0), chấm sẵn điểm xếp hàng cho đợt 1 |
| Chỉ số (đợt 0 — E10, cấp ảnh) | thời gian / ảnh · tỉ lệ Move / Uncertain / `visually-hard` (KTC Wilson) · tỉ lệ nhãn sai nền ước trên mẫu ngẫu nhiên · **phép thử nhãn gốc:** chênh thời gian / ảnh và tỉ lệ Move giữa nửa hiện / nửa ẩn (KTC) · số câu rubric bị chạm |
| Đầu vào | phép chia v4 (`projects/linevue/split/v4/manifest.json`): `train_fit` + `train_dev`; **không** `hold` / `inspection_14` (bị từ chối trong code) |
| Đầu ra | `group_role.csv` + sha256 · `exposed.csv` · `gold_reserve.csv` (nhóm dự trữ Gold + ảnh ≤ 5 / nhóm + xác suất chọn) · `batch_00.csv` + task CVAT · `decisions_v5r1.jsonl` (chỉ cộng thêm) · `scores_sealed/` (điểm OOF, niêm phong) · `audit_log.jsonl` |
| Kết quả | — (chưa chạy) |

## 1. Mục tiêu
1. **Khoá vai trò** cho mọi nhóm `physical_unit_id` **trước khi xem ảnh nào** (FID-014 §2.1).
2. **Lập danh sách ảnh đã lộ** và **rút nhóm dự trữ Gold** (Thiết kế A) có seed, kiểm không giao (§2.2–§2.3, §5).
3. **Rubric v1.0** nháp → Andy sửa (§2.4).
4. **Đợt 0**: ~50 ảnh ngẫu nhiên mù + phép thử hiện / ẩn nhãn gốc → khoá rubric v1.1, chốt ngân sách + cách hiển thị + ngưỡng (§2.5).
5. **Chấm điểm xếp hàng** DINOv2 (OOF) + AnomalyCLIP cho đợt 1 — **niêm phong**, không mở tới khi đợt 0 xong (§3, §8 bước 3).

## 2. Kế hoạch + tiêu chí (khoá trước khi chạy)
### 2.1 Bước 1a — vai trò nhóm (`label_audit.assign_roles`)
| Vai trò | Nhóm | Dùng |
|---|---|---|
| `audit-train` | nhóm `train_fit` còn lại | kiểm nhãn, dựng bộ nhớ good sau khi kiểm, ví dụ rubric |
| `gold` | nhóm dự trữ Gold (§2.3) | **chỉ** gán mù Gold sau khi rubric khoá |
| `dev-select` | nhóm `train_dev` | kiểm nhãn, chọn cấu hình (FID-012 / 013) |
| `calib` | nhóm chứa 58 ảnh `heldout_good` (FID-012 §3.4) | **chỉ** ngưỡng FID-012 |
| `locked` | `hold`, `test` | **không** thao tác nào (RoleGuard từ chối) |
V0 thử khô (2026-10-18, không đọc ảnh): 819 nhóm; `calib` 58 nhóm; 4 nhóm lẫn nhãn (DS-002 v0.6) xếp phía anomaly + cờ `mixed_label`.

### 2.2 Bước 1b — ảnh đã lộ (`exposed.csv`)
Ảnh `train_fit` **đã được người / báo cáo xem** → nhóm của nó **ngoài quần thể Gold** (QĐ 45 b). Nguồn quét (script ghi lại từng nguồn):
1. `image_id` xuất hiện trong mọi tệp **`.md`** dưới `docs/` và `experiments/` (báo cáo, README — luật "hình truy vết tệp gốc");
2. **tên tệp** trong mọi thư mục `figs/` có chứa `image_id` / mã khung;
3. danh sách xem tay: `EXP-030/results/p0s_review.csv`, `LVL-DS-002/mixed_groups.json`, `linevue_good_suspects.json` (RPT-012), ảnh Andy khoanh (nguồn `docs/records/source/*`);
4. ảnh ví dụ trong [rubric_v1.0.md](rubric_v1.0.md).
**Không** tính: tệp điểm model (máy xem, không phải người). **Giới hạn:** hình ghép không ghi `image_id` ở đâu thì không bắt được → Andy bổ sung tay nếu nhớ; ghi số ảnh / nhóm bị loại theo từng nguồn.

### 2.3 Bước 1c — nhóm dự trữ Gold (Thiết kế A, `assign_roles` + `gold_images`)
- Quần thể = nhóm `train_fit` trừ `calib` / `exposed`. Rút **ngẫu nhiên theo nhóm**, phân tầng **chỉ** theo lượt × phía nhãn gốc; **không** dùng điểm / tầng / đồng thuận model.
- Tỉ lệ (**đề xuất**, trong khoảng QĐ 46): **25 % nhóm lỗi** (nhóm lỗi không thuộc bộ nhớ good → lấy cận trên) · **10 % nhóm good** (giữ bộ nhớ good). Giới hạn **≤ 5 ảnh / nhóm** (rút ngẫu nhiên). Seed **`20261018`**.
- V0 thử khô (chưa trừ `exposed`): 0,25 / 0,15 → 21 nhóm lỗi (67 ảnh) + 52 nhóm good (65 ảnh); 0,20 / 0,10 → 17 (53) + 34 (44). Số thật sau khi trừ `exposed` ghi vào kết quả.
- `check_disjoint`: Gold ∩ (bộ nhớ good mọi fold ∪ `calib` ∪ `exposed` ∪ `dev-select`) = ∅ — giao → **dừng**.
- `lock_roles` → `group_role.csv` + sha256 (không ghi đè được). **Chưa gọi là Gold** (= nhóm dự trữ, chưa ai xem).

### 2.4 Bước 0 — rubric
[rubric_v1.0.md](rubric_v1.0.md) — Claude nháp từ nhận xét của Andy (**khách chưa có định nghĩa lỗi**; 4 câu ❓ cho James / khách) → **Andy sửa trước đợt 0**. Ảnh ví dụ chỉ từ `audit-train` / `dev-select` (V0: 9 ảnh, đều `train_fit` / `train_dev`).

### 2.5 Bước 2 — đợt 0 (người xem)
- **50 ảnh** (đề xuất) rút **ngẫu nhiên phân tầng** (lượt × nhãn gốc) từ `audit-train` + `dev-select`, **không theo điểm model**, seed riêng; ghi xác suất chọn.
- **Phép thử nhãn gốc (QĐ 46):** chia ngẫu nhiên **25 hiện / 25 ẩn** nhãn gốc; ẩn → người tự chọn Good / Anomaly / Uncertain, máy suy Keep / Move.
- Công cụ: **CVAT** (org `linevue`, `cvat_client`): ảnh gốc + dải cáp phóng to; **không** hiện điểm / cờ / nháp; thứ tự **xáo trộn**; quyết định + lý do + thẻ + polygon (ảnh Anomaly) → `decisions_v5r1.jsonl` (nhãn gốc giữ nguyên, chỉ cộng thêm).
- Đo: giây / ảnh (CVAT log), tỉ lệ Move / Uncertain (+ lý do) / `visually-hard`, câu rubric bị chạm, **chênh hiện vs ẩn** (thời gian, Move) có KTC. Đợt 0 làm với rubric chưa khoá → **không vào Gold**.
- Sau đợt 0 → Andy: sửa rubric → **khoá v1.1**; chốt ngân sách giờ công, cách hiển thị hàng nghi (theo phép thử), trần Uncertain (đề xuất 25 %), ngưỡng dừng.

### 2.6 Bước 3 — chấm điểm xếp hàng (GPU, niêm phong)
- **DINOv2-small** patch kNN cả khung bgfill (cấu hình EXP-031 `dinov2_full`) — **OOF theo nhóm**: K = 5 fold cố định theo `physical_unit_id` (và lượt); bộ nhớ good của fold không chứa nhóm đang chấm, **không chứa nhóm `gold` / `calib`**; fold thiếu good → `unavailable`.
- **AnomalyCLIP** ô cáp 518 (EXP-031) — zero-shot, **không cần OOF**; khoá checkpoint + tiền xử lý.
- Ghi artefact mỗi model (checkpoint / revision / sha256, commit, hash tệp điểm). Lưu điểm gốc + phân vị trong lượt (lượt đủ 2 nhãn) + thứ hạng → `scores_sealed/` + sha256; **không mở / không tạo hàng** tới khi đợt 0 xong (để người xem đợt 0 không bị ảnh hưởng). q = 10 % mỗi model (QĐ 46) áp ở đợt 1.
- Trước khi chạy dài: **thử khô GPU đúng bản code** trên vài ảnh + ghi dần / chạy tiếp (CA-027); ước thời gian từ thử khô.

### 2.7 Tiêu chí
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | `group_role.csv` khoá + sha256 trước khi xem; **0** thao tác vào `locked` (RoleGuard + `audit_log.jsonl`); `check_disjoint` qua; nhãn gốc không đổi | bắt buộc | nhóm / ảnh |
| C1 đợt 0 đủ | 50 ảnh có quyết định; mỗi Uncertain có lý do; mỗi Anomaly có polygon | bắt buộc | ảnh |
| C2 phép thử nhãn gốc | chênh thời gian / ảnh + tỉ lệ Move (hiện − ẩn), KTC | mô tả → Andy quyết | ảnh |
| C3 điểm niêm phong | DINOv2 OOF + AnomalyCLIP cho mọi ảnh `audit-train` + `dev-select` (hoặc `unavailable` có lý do); sha256 | bắt buộc | ảnh |

## 3. Cách chạy (dự kiến — code sau khi README duyệt)
```
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py roles --dry      # 1a–1c, in số, không ghi
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py roles --lock     # ghi group_role.csv + exposed.csv + gold_reserve.csv
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py batch0           # 50 ảnh + task CVAT (sau khi Andy sửa rubric)
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py collect0         # kéo quyết định CVAT -> decisions_v5r1.jsonl + số đợt 0
python scripts/run_exp.py LVL-EXP-033 -- python experiments/.../exp033.py score --sealed  # bước 3 GPU (sau EXP-025)
```
Tái dùng: `lvl.label_audit` (vai trò, Gold, RoleGuard), `lvl.cvat_client` (task + kéo kết quả), mã EXP-031 (DINOv2, AnomalyCLIP). GPU **đang bận EXP-025** (tới ~18:20) → bước 3 chạy sau.

## 4. Kết quả
## 5. Kết luận
## 6. Đánh giá, bài học
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-18 | Viết lại toàn văn theo **FID-014 v1.0** (Andy #873): phạm vi bước 0–3; vai trò nhóm 5 loại (`label_audit`); `exposed.csv` 4 nguồn; nhóm dự trữ Gold Thiết kế A (đề xuất 25 % nhóm lỗi / 10 % nhóm good, ≤ 5 ảnh / nhóm, seed 20261018); rubric v1.0 nháp riêng; đợt 0 50 ảnh + phép thử 25 hiện / 25 ẩn nhãn gốc trên CVAT; chấm điểm DINOv2 OOF + AnomalyCLIP niêm phong; bỏ "3 model độc lập", "4 nhóm", Gold từ tập đã kiểm của v0.1 |
| v0.1 | 2026-10-18 | Kế hoạch đầu — Andy #791 "lập thử nghiệm" (trước FID-014; đã lỗi thời) |

## 8. Câu hỏi cho Andy (khuyến nghị in đậm)
1. Tỉ lệ Gold: **25 % nhóm lỗi / 10 % nhóm good**, ≤ 5 ảnh / nhóm?
2. Đợt 0: **50 ảnh, 25 hiện / 25 ẩn** nhãn gốc?
3. `exposed` quét **4 nguồn §2.2** (Andy bổ sung ảnh nhớ đã xem)?
4. Rubric: Andy sửa [rubric_v1.0.md](rubric_v1.0.md) trước đợt 0 — và cho gửi **4 câu ❓** vào email James (PA-023)?
