# LVL-EXP-033 — FID-014 bước 0–3: khoá vai trò nhóm + nhóm dự trữ Gold, rubric, mask cáp còn thiếu, chấm điểm xếp hàng (niêm phong), đợt 0 ngẫu nhiên mù (có phép thử hiện / ẩn nhãn gốc)
ID: LVL-EXP-033 | Version: v0.4 | Status: APPROVED (kế hoạch — QĐ 52, Andy #902 "đồng ý và duyệt EXP-033" + #903 "triển khai code và train gpu"; v0.3 QĐ 50) | Date: 2026-10-18
Truy vết: [LVL-FID-014](../../docs/features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) **v1.1 APPROVED** §2, §3, §4, §5 (giai đoạn 1), §8 bước 0–3 · **QĐ 49** (Andy #890) · QĐ 43 / 45 / 46 · [LVL-CONS-032](../../docs/records/consultations/LVL-CONS-032_20261018_EXP033_KIEM_NHAN_DOT0_REQUEST.md) v0.4 §2e (Pilot · Grok · GPT) · SRS §5b D-11 (DQ-001) · SRS-CS-002 / 003 / 004 · nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../../docs/records/source/20261018_andy_kiem_nhan_gold_ca_bien.md), [20261018_andy_gold_quy_trinh.md](../../docs/records/source/20261018_andy_gold_quy_trinh.md) §9 · CA-021 / CA-026 (không chạm tập khoá) · CA-027 (thử khô GPU trước khi chạy dài)
Owner: Andy Phan | Author: Claude | Code: `src/lvl/label_audit.py` (có, 13 test) + `exp033.py` (viết sau khi README duyệt) + `scripts/linevue_cable_mask.py` (mở rộng phạm vi ảnh — R3) | Rubric: [rubric_v1.0.md](rubric_v1.0.md) (nháp r2) | Phần nặng + ảnh xem: `projects/linevue/label_review/`, `runs/LVL-EXP-033/` (ngoài git; thẻ + sha256 trong git)

> **v0.4 (QĐ 51 / 52) — sửa sau phản biện agent [`agent_r1_exp033v03.md`](../../docs/records/consultations/LVL-CONS-032/agent_r1_exp033v03.md):** (a) `exposed` thêm nguồn **6** toàn bộ old_video + old_defect (ảnh ghép RPT-012) + nguồn **7** lưới QA20 đã xem (EXP-022 `cable_map_qa20.csv`, `runs/LVL-EXP-033/qa20_missing_ids.txt`) · (b) nhóm lẫn nhãn ở `calib` giữ nguyên (cờ FID-012), không vào hàng điều tra · (c) DINOv2 **leave-one-group-out** · (d) Gold rút **có hệ thống** (π đều, 0 nhóm π = 0) · (e) **thứ tự: khoá → S0 → chấm + niêm phong → rồi mới `batch0`** (đợt 0 cần dải cáp; hash có thời điểm trước khi người xem) · (f) S0 ghi **thêm** vào `data/clean/LineVue_v1_cable/{crop,bgfill,mask}` + `cable_map_missing.csv` (không ghi đè EXP-022) · (g) chấm điểm = `score033.py`, **2 lệnh** (DINOv2 python chính; AnomalyCLIP `.venv-aclip`) · (h) số sửa: S0 **572** ảnh, chấm **1.308** ảnh, GPU bước 3 **~45 phút** (CA-030), Gold **80** ảnh · (i) đợt 0 có trọng số (π_i ∝ 1 / N_g khi ≤ 1 ảnh / nhóm) · (j) rubric: `visually-hard` chỉ cho ca **đã quyết**; U2 dùng thẻ loại vết; U4 do hệ thống ghi khi xem lại.
> **v0.3 — sửa theo CONS-032 (QĐ 49):** 6 lỗi v0.2 đã sửa — (1) đợt 0 trừ nhóm đã lộ · (2) CVAT mã ảnh trung tính · (3) fold chỉ theo nhóm · (4) trọng số 2 giai đoạn · (5) κ ≥ 50 cặp · (6) mask cáp S0 cho 697 ảnh anomaly `train_fit` còn thiếu; thứ tự mới: **chấm điểm trước đợt 0, niêm phong** (QĐ 49 b). Phạm vi = **bước 0–3**. Đợt 1… / vòng 2 / gán Gold = phiên bản README sau (cần số đợt 0). Số ghi "**đề xuất**" — Andy chốt khi duyệt.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chuẩn bị để **kiểm nhãn Good / Anomaly LineVue** và **tạo Gold** đúng FID-014: khoá ai được dùng nhóm ảnh nào, rút nhóm Gold trước khi ai xem, có rubric, chấm sẵn điểm xếp hàng (niêm phong), đo thực tế 50 ảnh đầu (đợt 0) |
| Phạm vi ảnh (V0 manifest v4) | **1.579 ảnh / 613 nhóm** (`train_fit` 1.283 = 586 good / 697 anomaly · `train_dev` 296 = 139 / 157). **Không** `hold` 424 / `test` 226 (từ chối trong code) |
| Chỉ số (đợt 0 — E10, cấp ảnh) | thời gian / ảnh · tỉ lệ Move / Uncertain theo mã U1–U5 / `visually-hard` (KTC Wilson) · tỉ lệ nhãn sai nền (mô tả) · **phép thử nhãn gốc:** chênh thời gian / ảnh và tỉ lệ Move giữa nửa hiện / nửa ẩn (KTC, **thăm dò**) · số câu rubric bị chạm |
| Đầu vào | phép chia v4 (`projects/linevue/split/v4/manifest.json`): `train_fit` + `train_dev` · mask cáp S0 (`EXP-022`, 882 ảnh) + phần bổ sung 697 ảnh |
| Đầu ra | `group_role.csv` + sha256 · `exposed.csv` (đủ cột §2.2) · `gold_reserve.csv` (π_g, m_g, N_g) · `cable_mask_extra/` · `scores_sealed/` + `SEAL_MANIFEST.json` · `batch_00.csv` + `cvat_map.csv` (mã trung tính, ngoài CVAT) + task CVAT · `decisions_v5r1.jsonl` (chỉ cộng thêm) · `audit_log.jsonl` |
| Kết quả | (V0 §4; sửa §0 #949 / CA-033) bước 1–3 **xong**: khoá vai trò (Gold 80 ảnh), S0 572 / 572, điểm DINOv2 LOGO + AnomalyCLIP **niêm phong** `d1c322ab9ab1b554`; bước 2 đợt 0: `batch_00_v2` 25 / 25, `upload0 --mode dry` 0 lộ nhãn, task thử CVAT 26 (schema v1) / 27 (v2) — **chưa ai xem đợt 0** |

## 1. Mục tiêu
1. **Khoá vai trò** cho mọi nhóm `physical_unit_id` **trước khi xem ảnh nào** (FID-014 §2.1).
2. **Lập danh sách ảnh đã lộ** và **rút nhóm dự trữ Gold** (Thiết kế A) có seed, kiểm không giao (§2.2–§2.3, §5).
3. **Rubric v1.0** nháp → Andy sửa (§2.4); câu hỏi khách → email James.
4. **Mask cáp còn thiếu + chấm điểm xếp hàng** DINOv2 (OOF) + AnomalyCLIP — **niêm phong**, chạy song song lúc Andy xem đợt 0 (§2.5–§2.6).
5. **Đợt 0**: 50 ảnh ngẫu nhiên mù + phép thử hiện / ẩn nhãn gốc → khoá rubric v1.1, chốt ngân sách + cách hiển thị + ngưỡng (§2.7).

## 2. Kế hoạch + tiêu chí (khoá trước khi chạy)
### 2.1 Bước 1a — vai trò nhóm (`label_audit.assign_roles`)
| Vai trò | Nhóm | Dùng |
|---|---|---|
| `audit-train` | nhóm `train_fit` còn lại | kiểm nhãn, dựng bộ nhớ good sau khi kiểm, ví dụ rubric |
| `gold` | nhóm dự trữ Gold (§2.3) | **chỉ** gán mù Gold sau khi rubric khoá |
| `dev-select` | nhóm `train_dev` | kiểm nhãn, chọn cấu hình (FID-012 / 013) |
| `calib` | nhóm chứa 58 ảnh `heldout_good` (FID-012 §3.4) | **chỉ** ngưỡng FID-012 |
| `locked` | `hold`, `test` | **không** thao tác nào (RoleGuard từ chối) |
V0 thử khô (2026-10-18, không đọc ảnh): 819 nhóm toàn bộ (613 nhóm phần train); `calib` 58 nhóm; 4 nhóm lẫn nhãn (DS-002 v0.6) xếp phía anomaly + cờ `mixed_label` (3 nhóm ở `train_fit` → **hàng điều tra riêng**, §2.8).

### 2.2 Bước 1b — ảnh đã lộ (`exposed.csv`, FID-014 §2.2 R2)
Ảnh `train_fit` **và `train_dev`** **đã được người / báo cáo xem** → nhóm của nó **ngoài quần thể Gold và ngoài đợt 0**. Nguồn quét (script ghi lại từng nguồn):
1. `image_id` xuất hiện trong mọi tệp **`.md`** dưới `docs/` và `experiments/` (báo cáo, README — luật "hình truy vết tệp gốc");
2. **tên tệp** trong mọi thư mục `figs/` có chứa `image_id` / mã khung;
3. danh sách xem tay: `EXP-030/results/p0s_review.csv`, `LVL-DS-002/mixed_groups.json`, `linevue_good_suspects.json` (RPT-012), ảnh Andy khoanh (nguồn `docs/records/source/*`);
4. ảnh ví dụ trong [rubric_v1.0.md](rubric_v1.0.md);
5. Andy bổ sung tay (ảnh nhớ đã xem trong chat / hình ghép không ghi mã).
**Cột:** `image_id` · sha256 tệp · `physical_unit_id` · nguồn (1–5) · tài liệu / hình · trạng thái (`exposed` / `near_duplicate_exposed` / `unknown`) · lý do · thời điểm. **Quy tắc gần trùng (khoá trước):** nhóm vật lý đã gộp ảnh gần trùng (dHash) → loại **cả nhóm** chứa ảnh đã lộ; **không** mở rộng sang nhóm khác theo khoảng hash. **Không** tính: tệp điểm model (máy xem). **Giới hạn:** danh sách là **cận dưới** — ghi số ảnh / nhóm bị loại theo từng nguồn.

### 2.3 Bước 1c — nhóm dự trữ Gold (Thiết kế A, `assign_roles` + `gold_images`)
- Quần thể = nhóm `train_fit` trừ `calib` / `exposed`. Rút **ngẫu nhiên theo nhóm**, phân tầng **chỉ** theo lượt × phía nhãn gốc; **không** dùng điểm / tầng / đồng thuận model.
- Tỉ lệ (**đề xuất**, trong khoảng QĐ 46): **25 % nhóm lỗi** (nhóm lỗi không thuộc bộ nhớ good → lấy cận trên) · **10 % nhóm good** (giữ bộ nhớ good). Giới hạn **≤ 5 ảnh / nhóm** (rút ngẫu nhiên đều trong nhóm). Seed **`20261018`**.
- V0 thử khô (chưa trừ `exposed`): 0,25 / 0,15 → 21 nhóm lỗi (67 ảnh) + 52 nhóm good (65 ảnh); 0,20 / 0,10 → 17 (53) + 34 (44). **Lệnh `roles --dry` in số nhóm / ảnh còn lại sau khi trừ `exposed`** → Andy xem trước `--lock`; không tăng tỉ lệ chỉ để có nhiều ảnh.
- **Trọng số (R8):** lưu π_g (xác suất chọn nhóm trong tầng), m_g, N_g → π_ig = π_g · m_g / N_g; ước lượng cấp ảnh dùng 1 / π_ig, báo kèm ước lượng cấp nhóm.
- `check_disjoint`: Gold ∩ (bộ nhớ good mọi fold ∪ `calib` ∪ `exposed` ∪ `dev-select`) = ∅ — giao → **dừng**.
- `lock_roles` → `group_role.csv` + sha256 (không ghi đè được). **Chưa gọi là Gold** (= nhóm dự trữ, chưa ai xem).

### 2.4 Bước 0 — rubric + câu hỏi khách
- [rubric_v1.0.md](rubric_v1.0.md) r2 — Claude nháp từ nhận xét của Andy (**khách chưa có định nghĩa lỗi**) → **Andy sửa trước đợt 0**. Ảnh ví dụ chỉ từ `audit-train` / `dev-select` (V0: 9 ảnh) — đều vào `exposed`.
- **Vùng biên (QĐ 49 a):** vết rõ theo định nghĩa → quyết + thẻ; loại vết chưa có tiêu chuẩn khách → **Uncertain U2** + thẻ loại vết + 1 câu mô tả.
- **Câu hỏi khách:** 4 câu dạng **câu đóng** + 2 câu thêm (rubric §3a, theo GPT CONS-032 T9) → email James (PA-023), kèm 2–3 ảnh **cùng mức phóng** mỗi câu (ảnh từ nhóm đã lộ, không từ Gold).

### 2.5 Bước 3a — mask cáp còn thiếu (R3, GPU)
- V0: mask cáp S0 có **882 ảnh** (586 good `train_fit` + 296 `train_dev`, EXP-022 §4.1) → **thiếu 697 ảnh anomaly `train_fit`**.
- Chạy `scripts/linevue_cable_mask.py` **cùng tham số EXP-022** (Qwen chỉ cáp → SAM 3 mask → nới 12 px, tô xám 128) cho ảnh còn thiếu → `cable_mask_extra/`; **sửa script** thêm tham số chọn phạm vi ảnh (`--scope missing`), giữ RoleGuard (từ chối `hold` / `test`). Không chạy lại 882 ảnh cũ (giữ nguyên artefact, hash).
- Kiểm: `--qa20` 20 ảnh ngẫu nhiên trong phần mới (Claude xem viền mask — chỉ ảnh `audit-train`, ghi vào `exposed` nguồn 5 nếu là người xem; **Gold không vào mẫu kiểm**); cờ `sam3_iou_lt_0.9` → ảnh vào **tầng 3** (thiếu điểm).
- Ước (V2, nhịp EXP-022 ~21 phút / 882 ảnh): **~17 phút**; xác nhận bằng thử khô `--limit 3`.

### 2.6 Bước 3b — chấm điểm xếp hàng (GPU, niêm phong — QĐ 49 b)
- **DINOv2-small** patch kNN cả khung bgfill (cấu hình EXP-031 `dinov2_full`: 1344 × 756 → 96 × 54 patch) — **OOF theo nhóm, K = 5 fold**, fold cố định **chỉ theo `physical_unit_id`** (R4; cân bằng lượt / nhãn giữa fold), seed khoá; bộ nhớ good của fold không chứa nhóm đang chấm, **không chứa nhóm `gold` / `calib`**; fold thiếu good → `unavailable` (không lùi về in-sample) — `roles --dry` in số ảnh `unavailable` dự kiến.
- **AnomalyCLIP** ô cáp 518 (EXP-031) — zero-shot, **không cần OOF**; khoá checkpoint + tiền xử lý.
- Chấm **mọi** ảnh `audit-train` + `dev-select` (nhóm `gold` / `calib` không chấm ở bước này). Lưu điểm gốc + phân vị trong lượt (lượt đủ 2 nhãn) + thứ hạng → `scores_sealed/`.
- **Niêm phong:** `SEAL_MANIFEST.json` = sha256 tệp điểm + cấu hình + checkpoint + commit + thời điểm tạo; **không mở / không tạo hàng** tới khi rubric v1.1 khoá (sau đợt 0). Mở điểm = ghi nhật ký. Chấm lại sau đợt 1 (bộ nhớ đã kiểm) = **phiên bản điểm mới**, không ghi đè.
- Chạy **song song** lúc Andy xem đợt 0 (GPU sau EXP-025 dev + gold). Trước khi chạy dài: **thử khô GPU đúng bản code** trên vài ảnh + ghi dần / chạy tiếp (CA-027). Ước (V2, ngoại suy EXP-031 trên 296 ảnh dev: DINOv2 cả khung 129 s / 991 MB · AnomalyCLIP 1.084 s / 5.048 MB ≈ 3,7 s / ảnh): ~1.400 ảnh → DINOv2 ~10 phút (embedding một lần, kNN 5 fold trên CPU / GPU) + AnomalyCLIP **~85 phút** → **~1,5 giờ**; AnomalyCLIP 5 GB VRAM → **không** chạy cùng EXP-025 (6 GB); xác nhận bằng thử khô.

### 2.7 Bước 2 — đợt 0 (người xem)
- **50 ảnh** rút từ `audit-train` + `dev-select` **trừ nhóm `exposed`** (R2), **không theo điểm model**, seed riêng; tầng chính = **nhãn gốc** (phân bổ tỉ lệ), lượt = **phân tầng ngầm** (xếp theo lượt → rút hệ thống); ≤ 1 ảnh / nhóm vật lý; ghi xác suất chọn. KTC bootstrap theo nhóm.
- **Phép thử nhãn gốc (QĐ 46):** chia ngẫu nhiên **25 hiện / 25 ẩn** nhãn gốc (ảnh khác nhau — không đo trong-người); ẩn → người tự chọn Good / Anomaly / Uncertain, máy suy Keep / Move. **Thăm dò**, không kết luận mạnh về neo (25 × 5 % ≈ 1,25 ca Move / nhánh).
- Công cụ: **CVAT** (org `linevue`, `cvat_client`), **2 task** (hiện / ẩn): ảnh gốc + dải cáp phóng to; **mã ảnh trung tính** (R6 — tên tệp gốc lộ nhãn: hậu tố `unspecified` / `cable_deform`, thư mục `old_old_defect_folder`), bảng `cvat_map.csv` **ngoài** CVAT; nhãn gốc chỉ có ở task "hiện"; **không** hiện điểm / cờ / nháp; thứ tự **xáo trộn** (seed, lưu thứ tự); quyết định + lý do (U1–U5) + thẻ + polygon (ảnh Anomaly) → `decisions_v5r1.jsonl` (nhãn gốc giữ nguyên, chỉ cộng thêm). **Thử 1 task 3 ảnh trước** (Claude kiểm không lộ nhãn qua tên / thuộc tính / metadata).
- **Thời gian / ảnh:** log sự kiện CVAT nếu bản tự cài có (Analytics là tính năng trả phí ở CVAT Online / Enterprise — kiểm trên bản `linevue`); luôn ghi thêm giờ bắt đầu / kết thúc phiên; đối chiếu 5 ảnh bằng đồng hồ tay.
- Không có ảnh lặp ở đợt 0 (rubric chưa khoá). Đợt 0 làm với rubric chưa khoá → **không vào Gold**.
- Sau đợt 0 → Andy: sửa rubric → **khoá v1.1**; chốt ngân sách giờ công, cách hiển thị hàng nghi (theo phép thử), trần Uncertain (đề xuất 25 % = **cờ**, báo theo mã), ngưỡng dừng → **mở điểm niêm phong** → 2 hàng + tầng ưu tiên (đợt 1, README sau).

### 2.8 Hàng điều tra riêng (không phải mẫu ngẫu nhiên)
3 nhóm lẫn nhãn ở `train_fit` (DS-002 v0.6: `04_a006`, `09_a000`, `09_a002`) + ảnh good nghi lỗi Andy đã khoanh (f71978) → **danh sách điều tra** (`targeted.csv`), Andy xem cả nhóm khi có thời gian; kết quả báo **tách tên**, **không** gộp vào ước tỉ lệ nhãn sai của mẫu ngẫu nhiên (FID-014 SHALL 4 / 7). Các nhóm này đã ở `exposed` → ngoài Gold + đợt 0.

### 2.9 Tiêu chí
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 hợp lệ | `group_role.csv` khoá + sha256 trước khi xem; **0** thao tác vào `locked` (RoleGuard + `audit_log.jsonl`); `check_disjoint` qua; `batch_00` ∩ `exposed` = ∅; task CVAT không lộ nhãn (kiểm 1 task thử); nhãn gốc không đổi | bắt buộc | nhóm / ảnh |
| C1 mask cáp | 697 ảnh còn thiếu có mask (hoặc cờ S0 có lý do → tầng 3); `--qa20` ≥ 18 / 20 đúng (EXP-022: 19 / 20) | bắt buộc | ảnh |
| C2 điểm niêm phong | DINOv2 OOF + AnomalyCLIP cho mọi ảnh `audit-train` + `dev-select` (hoặc `unavailable` có lý do); `SEAL_MANIFEST.json` có hash + commit + thời điểm **trước** đợt 0 mở điểm | bắt buộc | ảnh |
| C3 đợt 0 đủ | 50 ảnh có quyết định; mỗi Uncertain có mã lý do; mỗi Anomaly có polygon | bắt buộc | ảnh |
| C4 phép thử nhãn gốc | chênh thời gian / ảnh + tỉ lệ Move (hiện − ẩn), KTC | mô tả → Andy quyết | ảnh |

## 3. Cách chạy (dự kiến — code sau khi README duyệt)
```
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py roles --dry      # 1a–1c: in số nhóm / ảnh sau khi trừ calib + exposed, số unavailable dự kiến; không ghi
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py roles --lock     # ghi group_role.csv + exposed.csv + gold_reserve.csv + targeted.csv
python scripts/run_exp.py LVL-EXP-033 -- python scripts/linevue_cable_mask.py --scope missing --roles projects/linevue/label_review/group_role.csv --limit 3   # thử khô S0
python scripts/run_exp.py LVL-EXP-033 -- python scripts/linevue_cable_mask.py --scope missing --roles projects/linevue/label_review/group_role.csv            # 3a: 572 ảnh
python scripts/run_exp.py LVL-EXP-033 -- python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/score033.py --roles projects/linevue/label_review/group_role.csv --model dinov2 --limit 5   # thử khô
python scripts/run_exp.py LVL-EXP-033 -- python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/score033.py --roles projects/linevue/label_review/group_role.csv --model dinov2 --version v1             # 3b DINOv2 (LOGO)
python scripts/run_exp.py LVL-EXP-033 -- .venv-aclip/Scripts/python.exe experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/score033.py --roles projects/linevue/label_review/group_role.csv --model anomalyclip --version v1   # 3b AnomalyCLIP → tự niêm phong
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py batch0           # 50 ảnh + 2 task CVAT mã trung tính (sau khi Andy sửa rubric)
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py upload0 --mode dry    # QĐ 56: dựng 2 task + kiểm lộ nhãn, không mạng (V0 2026-10-18: 25 hiện / 25 ẩn, 100 khung, 0 lỗi, map ac7c74662e8a)
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py upload0 --mode trial  # task thử 3 ảnh (ẩn nhãn) → Andy mở kiểm
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py upload0 --mode full   # 2 task (hiện / ẩn); chỉ chạy sau trial đạt
python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py collect0         # kéo quyết định CVAT -> decisions_v5r1.jsonl + số đợt 0
```
Tái dùng: `lvl.label_audit` (vai trò, Gold, RoleGuard), `lvl.cvat_client` (task + kéo kết quả), `scripts/linevue_cable_mask.py` (S0), mã EXP-031 (DINOv2, AnomalyCLIP). GPU **đang bận EXP-025** → bước 3 chạy sau EXP-025 dev + gold.

## 4. Kết quả
### 4.1 Bước 1 — khoá vai trò (V0, 2026-10-18, `roles --lock`)
`projects/linevue/label_review/` (ngoài git): `group_role.csv` a49447555e57 · `exposed.csv` 799b5523664a · `gold_reserve.csv` bf6cdfa8a4f9 · `targeted.csv` 9048bf8155e0 · `lock_manifest.json` (seed, tỉ lệ, sampling `systematic`, sha256 manifest, git commit + dirty). Số = §4.0b (exposed 427, Gold 80 ảnh, targeted 2 nhóm).

### 4.2 Bước 3a — mask cáp S0 cho ảnh còn thiếu (V0, `data/clean/LineVue_v1_cable/cable_map_missing.csv`; log `runs/LVL-EXP-033/stdout_20261018T201341Z.log`)
| Mục | Số |
|---|---|
| Ảnh | **572 / 572** (thử khô 3 + chạy 569; Qwen ~2,1 s / ảnh + SAM 3 ~0,6 s / ảnh; VRAM 4,4 GB) |
| Cờ | 10: `sam3_iou_lt_0.9` 8 · `mask_lt_1pct` 2 → **tầng 3** (không vào bộ nhớ, chấm vẫn ghi cờ) |
| Diện tích mask cáp | trung vị 15,9 % (p5 15,4 % · p95 16,4 %) — hẹp hơn bộ 882 ảnh EXP-022 (7,6–25,3 %): ảnh anomaly `train_fit` chủ yếu từ cùng kiểu khung `new_inspection` |
| SAM 3 iou | trung vị 0,993 (thấp nhất 0,335) |
- **Không** chạy lưới QA20 cho phần mới (người xem lưới = ảnh lộ thêm); kiểm bằng số: cờ + phân bố diện tích. Không ghi đè artefact EXP-022 (test hash).

### 4.3 Bước 3b — chấm điểm xếp hàng, NIÊM PHONG (V0, `runs/LVL-EXP-033/scores_sealed/v1/`)
| Model | Ảnh | Trạng thái | Ghi chú |
|---|---|---|---|
| DINOv2-small patch kNN cả khung bgfill, **leave-one-group-out** | 1.308 | 1.308 `scored` | bộ nhớ good 435 ảnh `audit-train` (bỏ nhóm lẫn nhãn + ảnh cờ S0); thử khô 5 / 5 trước |
| AnomalyCLIP ô cáp 518 (zero-shot, `.venv-aclip`, checkpoint khoá sha256) | 1.308 | 1.308 `scored` | ~1,3 s / ảnh; thử khô 5 / 5 trước |
- **`SEAL_MANIFEST.json` sha256 `d1c322ab9ab1b554`**, tạo **2026-10-18T21:48:05Z** — trước khi ai xem ảnh đợt 0; ghi vào PROJECT_STATUS cùng lúc. Gồm sha256 6 tệp điểm / resources + config + checkpoint + git commit / dirty.
- **Chưa mở điểm** (Claude chỉ đọc số đếm trong log). Mở khi rubric v1.1 khoá sau đợt 0 (FID-014 §8 bước 3) — mở = ghi nhật ký. Không có hình phân bố điểm ở bước này vì vẽ = mở điểm.

### 4.4 Bước 2 (chuẩn bị) — đợt 0, `exp033.py batch0` (V0; chưa tải lên CVAT, chưa ai xem)
- `projects/linevue/label_review/batch_00_v2/{show,hide}/LV0-xxxxxx.jpg` (+ `_cap.jpg` dải cáp) · bảng ánh xạ **ngoài CVAT** `cvat_map_batch_00_v2.csv` sha256 `ac7c74662e8a` · seed 20261019.
- **50 ảnh: 28 anomaly / 22 good** (tỉ lệ số ảnh quần thể 411 / 324) · nhánh **hiện** 14 + 11 / **ẩn** 14 + 11 · 50 nhóm khác nhau (≤ 1 ảnh / nhóm) · π_i = (k / G) · (1 / N_g) lưu cột `pi` · tên tệp kiểm không chứa `anomaly|normal|defect|unspecified|cable_deform` · ảnh lưu lại bằng PIL (bỏ EXIF), mọi ảnh 1920 × 1080 (old_\* đã ở `exposed`).
- `batch_00/` (v1) **bỏ**: phân bổ theo số nhóm → 7 anomaly / 43 good (lỗi Claude, CA-031) — chưa ai xem, chưa tải lên; giữ nguyên (xoá cần Andy cho).
- **Tiếp:** Andy sửa rubric r2 → `batch0 --upload` tạo 2 task CVAT (org `linevue`) → Andy xem đợt 0.

### 4.0b Thử khô `roles --dry` sau QĐ 51 (V0 — thay §4.0)
| Mục | Số |
|---|---|
| `exposed` | 1 `.md` 120 / 10 · 2 `figs/` 113 / 3 · 3 danh sách 222 / 87 · 4 rubric 8 / 7 · **6 ảnh ghép old_\* 207 / 204** · **7 lưới QA20 18 / 18** → **427 ảnh / 282 nhóm** |
| Quần thể Gold | anomaly 47 nhóm · good 196 nhóm · **π = 0: 0 nhóm** |
| **Nhóm dự trữ Gold** | anomaly **12 nhóm / 54 ảnh** · good **20 nhóm / 26 ảnh** → **80 ảnh**, toàn `new_inspection` (xem lại Gold = 50 ảnh ≈ 63 %) |
| Ảnh được chấm | **1.308** (729 anomaly / 579 good) |
| Quần thể đợt 0 (trừ `exposed`) | 735 ảnh / 272 nhóm (411 / 324) |
| Thiếu mask cáp S0 | **572** (anomaly `train_fit`) |
| Nhóm lẫn nhãn | 3: 2 `audit-train` (→ `targeted.csv`) + 1 `calib` (giữ, QĐ 51 b) |
- **Giới hạn:** Gold phía anomaly chỉ **12 nhóm** → Gold v1 = kiểm **sơ bộ** (FID-014 §5). Không tăng tỉ lệ theo kết quả (QĐ 46).

### 4.0 Thử khô `roles --dry` (V0, 2026-10-18 — CPU, không đọc ảnh, không ghi tệp; seed 20261018, 25 % / 10 %, ≤ 5 ảnh / nhóm)
| Mục | Số (phần train) |
|---|---|
| Phần train | 1.579 ảnh / 613 nhóm |
| `calib` | 58 ảnh / 58 nhóm (57 nhóm good + **1 nhóm phía anomaly**) |
| `exposed` theo nguồn (ảnh / nhóm) | 1 `.md` 120 / 10 · 2 tên tệp `figs/` 113 / 3 · 3 danh sách xem tay 222 / 87 · 4 rubric 8 / 7 · 5 Andy bổ sung — (chưa có) · **tổng 223 ảnh / 87 nhóm** (cận dưới) |
| Quần thể Gold (sau khi trừ `calib` + `exposed`) | anomaly **76 nhóm** · good **300 nhóm** |
| **Nhóm dự trữ Gold** | anomaly **19 nhóm / 59 ảnh** · good **30 nhóm / 32 ảnh** → **91 ảnh** (thấp hơn ước 97–132 ở §2.3 vì trừ `exposed`) |
| Ảnh được chấm (`audit-train` + `dev-select`) | **1.281** (708 anomaly / 573 good) |
| Quần thể đợt 0 (trừ `exposed`) | 897 ảnh / 432 nhóm (437 anomaly / 460 good) |
| **Thiếu mask cáp S0** trong ảnh được chấm | **551** (toàn bộ anomaly `train_fit`; 697 − ảnh trong nhóm Gold / `calib`, không chấm) |
| Nhóm lẫn nhãn phần train | 3, đều trong `exposed` |
- **Khác kế hoạch:** (1) S0 cần **551** ảnh cho bước chấm (không phải 697); nếu muốn hiển thị dải cáp khi **gán Gold** → thêm 59 ảnh anomaly Gold (thao tác "tạo mask" trên nhóm `gold` — chưa có trong `ALLOWED`, cần Andy quyết). (2) Gold 91 ảnh → xem lại Gold = max(15 %, 50) = **50 ảnh (~55 %)**. (3) Nhóm `gold` có thêm ảnh ngoài 5 ảnh rút (cả nhóm cùng vai trò) — không vào bộ nhớ, không chấm, không xem.
- Quét mention: `image_id` đủ · mã nhóm trong tên hình · "`inspection_NN` … fNNNN" cùng dòng; "fNNN" **không** kèm lượt → không đoán (Andy bổ sung qua `exposed_manual.txt`). Test: `tests/test_lvl_exp033.py` (5).
- **Thêm bằng chứng R6:** `image_id` chứa chữ nhãn (`val_anomaly_…` / `val_normal_…`) → mã trung tính trong CVAT là bắt buộc.

## 5. Kết luận
## 6. Đánh giá, bài học
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.4 | 2026-10-18 | **APPROVED** (QĐ 52, Andy #902 / #903). Sửa sau phản biện agent #896 + QĐ 51: exposed nguồn 6 (old_\*) + 7 (QA20); calib giữ nguyên; LOGO; Gold rút hệ thống; thứ tự khoá → S0 → chấm + niêm phong → `batch0`; S0 ghi thêm cạnh EXP-022 + `cable_map_missing.csv`; `score033.py` 2 lệnh; số 572 / 1.308 / ~45 phút / Gold 80; trọng số đợt 0; tách `visually-hard` khỏi U2, U4 hệ thống; §4.0b số dry mới |
| v0.3 | 2026-10-18 | **APPROVED** (Andy #894, QĐ 50). Sửa theo CONS-032 v0.4 §2e + QĐ 49 (Andy #890): `exposed` trừ khỏi đợt 0, thêm `train_dev`, nguồn 5 (Andy bổ sung tay), đủ cột, quy tắc gần trùng, cận dưới · trọng số π_g · m_g / N_g · **bước 3a mask cáp S0 cho 697 ảnh anomaly `train_fit`** (sửa `linevue_cable_mask.py --scope missing`) · fold OOF chỉ theo nhóm · niêm phong `SEAL_MANIFEST` + chấm **trước** đợt 0, song song · đợt 0: nhãn gốc tầng chính + lượt ngầm, ≤ 1 ảnh / nhóm, không đo trong-người, thăm dò · CVAT 2 task, mã trung tính, thử 1 task, đo thời gian 2 nguồn · Uncertain U1–U5, vùng biên U2 + thẻ, trần 25 % = cờ · câu hỏi khách câu đóng · hàng điều tra riêng (§2.8) · tiêu chí C0–C4 · phạm vi V0 1.579 ảnh / 613 nhóm |
| v0.2 | 2026-10-18 | Viết lại toàn văn theo **FID-014 v1.0** (Andy #873): phạm vi bước 0–3; vai trò nhóm 5 loại (`label_audit`); `exposed.csv` 4 nguồn; nhóm dự trữ Gold Thiết kế A (đề xuất 25 % nhóm lỗi / 10 % nhóm good, ≤ 5 ảnh / nhóm, seed 20261018); rubric v1.0 nháp riêng; đợt 0 50 ảnh + phép thử 25 hiện / 25 ẩn nhãn gốc trên CVAT; chấm điểm DINOv2 OOF + AnomalyCLIP niêm phong; bỏ "3 model độc lập", "4 nhóm", Gold từ tập đã kiểm của v0.1 |
| v0.1 | 2026-10-18 | Kế hoạch đầu — Andy #791 "lập thử nghiệm" (trước FID-014; đã lỗi thời) |

## 8. Câu hỏi cho Andy (khuyến nghị in đậm)
1. Tỉ lệ Gold: **25 % nhóm lỗi / 10 % nhóm good**, ≤ 5 ảnh / nhóm — chốt sau khi `roles --dry` in số còn lại?
2. Đợt 0: **50 ảnh, 25 hiện / 25 ẩn** nhãn gốc, 2 task CVAT mã trung tính?
3. `exposed` quét **5 nguồn §2.2** — Andy bổ sung ảnh nhớ đã xem?
4. Rubric r2 + **6 câu hỏi khách** (rubric §3a) — Andy sửa rồi cho gửi vào email James (PA-023)?
5. Cho **sửa `linevue_cable_mask.py`** (`--scope missing`) + chạy S0 697 ảnh (~17 phút GPU) rồi chấm điểm (~1,5 giờ GPU) sau EXP-025? Tổng GPU bước 3 ≈ **~2 giờ** (V2, xác nhận bằng thử khô).
