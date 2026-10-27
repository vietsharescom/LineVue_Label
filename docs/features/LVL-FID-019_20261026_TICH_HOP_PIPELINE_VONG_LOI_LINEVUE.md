# LVL-FID-019 — Phase 1 LineVue sau ô 5: tích hợp pipeline một người dùng · vòng Stage 1 → Stage 2 (Phase 1A) · đánh giá độc lập không có video mới · giám sát người-máy · bàn giao
ID: LVL-FID-019 | Version: v1.1 | Status: APPROVED | Date: 2026-10-26
Truy vết: slide James 1–3 (SL3-3 *"single-user pipeline version · core auto-labeling loop integration · base infrastructure for Phase 1 testing"*) → **SRS-P1-005 / 006 / 007** (+ P1-001 bàn giao, P1-002…004 qua EXP-061) · BO-07 · QĐ 65 (test bàn giao) · QĐ 73 (Phase 1A / 1B) · QĐ 117 (good enough = tiết kiệm công) · QĐ 146 (lộ trình D1–D10, [nguồn](../records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · QĐ 148 ([nguồn](../records/source/20261026_andy_qd148_fid019_a_khong_video_moi.md)) · **QĐ 149** ([nguồn](../records/source/20261026_andy_qd149_cons046_gold_khoi.md)) · [CONS-045 v1.1](../records/consultations/LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md) §3.0 · **[CONS-046 v1.0](../records/consultations/LVL-CONS-046_20261026_PHAN_BIEN_FID019_SAU_O5_REQUEST.md) §3.0** (Pilot + Grok + GPT) · [RPT-032](../records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §7–§8 · mở rộng [FID-008 v1.5](LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) (lệnh pipeline) · dùng luật [FID-006](LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) (ô 11) · [FID-007 v1.4](LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) APPROVED (ô 12–16) · [FID-018](LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) (ô 1–5: v1.4 APPROVED §3.4 / §4 + **v1.5 §3.5 DRAFT** vòng 3)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/pipeline.py` (nguồn nháp + adapter mới; lệnh FID-008 giữ nguyên) · `src/lvl/rfdetr_tiles.py` (mới — chuyển `square_tiles` / `boxes_in_tile` / quy về ảnh gốc từ EXP-056) · `src/lvl/stage0_e2e.py` · `src/lvl/monitor.py` (mới) · `scripts/linevue_split_v2.py` (mới — chia `inspection_14` theo khối, QĐ 149) · `tests/test_lvl_pipeline_linevue.py` (mới) · thí nghiệm EXP-059 · 060 · 061 (phần trước ô 5 — EXP-052 v0.3 / 056 chính thức / 057 / 058 — thuộc FID-018 §3.5)

> **v1.0 APPROVED — QĐ 150** (Andy #1911 "19 và 18 độc lập sao phải duyệt 18 … chưa chạy thử mà" + "continue", [nguyên văn](../records/source/20261026_andy_qd150_fid019_doc_lap_approved.md)) sau cross-check Grok r2 ("APPROVE với 3 điều kiện") + GPT r2 ("CONDITIONAL APPROVE", 4 P0 sửa ở v0.7). Q2 / Q3 / Q6–Q11 theo §6. Được code + test + chạy script chia QĐ 149 (chỉ manifest).
>
> **Phạm vi (QĐ 148 — phương án A):** FID này chỉ phụ trách phần **sau ô 5** (Epic Pipeline / Stage 2 — QĐ 147). Nguồn nháp, kiến trúc và vòng 3 Stage 0 (EXP-052 v0.3 / 056 chính thức / 057 / 058, ô 5 A / B) thuộc **[FID-018 §3.5](LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md)** — ở đây chỉ **trỏ về**, không chép lại. **FID-019 độc lập với việc duyệt FID-018 §3.5 (QĐ 150):** chỉ nhận **đầu vào** = cấu hình nguồn nháp đã khoá (tệp cấu hình + `provenance.json`) khi ô 5 có kết quả; trước đó code / test chạy nguồn giả (test) hoặc cấu hình bản thử (ghi rõ "bản thử"). FID-018 §3.5 giữ DRAFT tới khi EXP-052 / 056 / 057 / 058 có kết quả.
>
> **Trạng thái:** engineering **GO** (lệnh pipeline, adapter, provenance, sổ ứng viên, evaluate / keep, rollback, giám sát) · **gold / promotion**: chạy được sau khi chia `inspection_14` (QĐ 149) + vẽ I-gold · **EXP-059 vòng thật chờ ô 5 B** (điều kiện thí nghiệm, không phải điều kiện duyệt FID) · Phase 1B HOLD (chờ M0 — FID-018).

## 0. Kế thừa từ Stage 0 + tư vấn — không để sót (V0 = đã đo / đọc lại 26/10)
| # | Vấn đề | Nguồn | Xử lý trong FID-019 |
|---|---|---|---|
| H1 | RF-DETR ô dải cáp mới là **`PROVISIONAL_WINNER`** (VALID 15 ảnh / 3 video; `inspection_22` chỉ 1 ảnh) | EXP-054 §4.3 · RPT-032 §6.4 / §7 | không gọi "DEPLOY_READY"; nguồn nháp = cấu hình **khoá ở FID-018 §3.5** sau EXP-056 chính thức + GT3 một lần (§3.1) |
| H2 | Luật lọc box cả dải (≥ 0,8 bề rộng dải) chọn **sau khi xem** — bỏ 14 TP / 3 FP trên VALID | RPT-032 §6.6 · CONS-045 G-2 | pipeline đọc cờ lọc từ cấu hình khoá; `draft` **lưu cả nháp thô trước lọc** |
| H3 | Checkpoint `best` chọn theo mAP trên chính VALID | RPT-032 §7 · CT-080 | adapter `train` dùng **checkpoint cuối**; không chọn epoch trên VALID / I-gold |
| H4 | F1 IoU 0,3 thấp với box mảnh (cạnh ngắn ~22 px, DEC-001); mAP không hợp | RPT-032 §6.5 · CA-051 | **số vận hành** (ghép tâm 1–1) ≠ **số quyết định** ô 16 (IoU 0,3 có lớp, FID-007) — ghi rõ ở mọi báo cáo (§3.5) |
| H5 | Tên của RF-DETR 6 lớp không dùng được (EXP-056 §4f) → tên = ảnh mẫu top-3 | EXP-056 §4f | ô 16: classifier khoá chung + **ba số**; classifier mới chấm trên tập phát triển riêng, không trên I-gold (§3.5b) |
| H6 | Lớp hiếm: discoloration · welded · shadow · deposit 10 vết VALID — chỉ mô tả | FID-018 §4 · RPT-032 §6.3 | lớp < 5 nhóm → `INSUFFICIENT_CLASS_EVIDENCE`, không phủ quyết, không bật nháp (FID-007) |
| H7 | Thiếu ảnh bóng trong train → model học bóng = lỗi (G12) | FID-018 §6 | mẫu âm = **ảnh** đã kiểm toàn ảnh, 0 vết (không vẽ "box bóng" làm âm); giám sát FP bóng (§3.6) |
| H8 | Thư mục `good` của khách bẩn (113 / 128 ảnh xét có vết) | EXP-046 §4h | nhãn khách **chỉ phân tầng**; số nhóm có vết đếm theo **nhãn người** (§3.2b) |
| H9 | Báo nhầm trên ảnh lành chưa ước được (GT3 chỉ 1 ảnh không lỗi) | FID-018 §4 | FP / ảnh sạch đo trên I-gold (ảnh sạch = Andy vẽ mù, 0 vết) |
| H10 | Recall nháp thấp (R@10 0,44–0,52) → automation bias | FID-018 §6 · CONS-045 G-15 | kiểm toàn ảnh bắt buộc + safety trigger / manual-first (§3.6) |
| H11 | Vết ngoài khung cáp: 0 / 172 · 0 / 254 — chưa đo video khác | CONS-045 G-13 | safety trigger "crop mất cáp" + giám sát mỗi lô + trên I-gold (§3.6) |
| H12 | GPT chia đoạn · bản đồ S4 / S5 · Qwen kiểm lần hai: không đạt | EXP-054 / 055 | **không** chạy mặc định (§2) |
| H13 | `hold` 424 ảnh / 15 video — chỉ 1 video (4 ảnh good) chưa dùng | CA-064 | lô Stage 1 = **train_fit chưa vẽ** (§3.2) |
| H14 | Train / VALID / GT3 cùng tuyến cáp; một video cho cả gold + bàn giao | RPT-032 §7 · CONS-046 G-9B | ghi **"single-video (`inspection_14`)"**; I-gold và bàn giao **không** là hai xác nhận độc lập về domain |
| H15 | Một người vừa vẽ train, gold, audit | FID-018 §6 | I-gold vẽ mù, vẽ trước khi có kết quả Stage 2 |
| H16 | Ontology (mold / deposit / discoloration) chưa được khách xác nhận, còn đổi | K10 · CONS-046 P-11 / G-8a | ô 16 chỉ so khi mốc, ứng viên, I-gold **cùng `ontology_version`**; đổi → quy đổi / vẽ lại gold theo bảng ánh xạ ở Class Card (§3.5b) |
| H17 | Artefact tái dùng không truy vết | CONS-045 G-9 | `provenance.json` (§3.7) |
| H18 | Phase 1A ≠ 1B; **pipeline validated ≠ model validated** | QĐ 73 · CONS-046 P-16 / G-9C | báo riêng; nghiệm thu 1A theo §4 |
| H19 | GT3 không còn độc lập hoàn toàn; chỉ một lần | FID-018 §3.4.2 | không dùng GT3 cho ô 16 |
| H20 | 24 → 45 ảnh: ΔR +0,02 (KTC qua 0) — chưa biết bão hoà | RPT-032 §6.4 | luật dừng = **tạm dừng vận hành có `stop_reason`**, không phải "đã bão hoà" (§3.4) |
| H21 | **`inspection_14` chỉ 8 đơn vị anomaly; `handover50_v1` đã chiếm cả 8** | CA-065 · CONS-046 §B | QĐ 149: supersede → `handover50_v2`, chia theo khối (§3.2b) |
| H22 | **"Đơn vị vật lý" chỉ là nhóm thuật toán** (`estimated` cả 226 ảnh); đơn vị liền kề cách 36–120 khung | CONS-046 P-13 / K-12 / G-9A (V0 §2a) | gọi **`algorithmic_cluster`**; chia + bootstrap theo **khối** (gộp < 120 khung); báo độ nhạy 60 / 120 / 300 |
| H23 | Mask / OBB chưa có gold → cổng box không bảo đảm annotation đủ | CONS-046 G-8d | báo kèm audit mask / OBB (người đánh dấu đạt / không) + phút sửa mask; không làm cổng |
| H24 | Lớp chưa bật nháp nhưng detector vẫn đề xuất | CONS-046 G-8b | hiện box với `needs_review` + tên "chưa hỗ trợ", **không ẩn**, không gợi top-3 (§3.4) |
| H25 | Gold dùng thích nghi nhiều lần (CI không tự bảo vệ) | CONS-046 G-4 / G-8e | sổ ứng viên + giả thuyết khoá trước mỗi lần đọc + `max_reads` = trần vận hành (§3.4) |
| H26 | Lỗi pipeline / mất dữ liệu | CONS-046 G-8f | idempotency · ghi nguyên tử · rollback `active_model` · khôi phục (§2, §5) |

## 1. Mục tiêu
Đưa nguồn nháp đã khoá ở FID-018 §3.5 (RF-DETR ô dải cáp — V0 cổng A thắng N3 trên VALID, bản thử) vào **pipeline một người dùng chạy được qua lệnh FID-008** cho LineVue, có cổng và bằng chứng tách bạch:
- **Phase 1A** — vòng lõi Stage 1 → Stage 2 chạy trọn qua pipeline cho ≥ 1 lớp, có sổ / cổng / người quyết / không ghi đè / rollback (QĐ 73; nghiệm thu §4).
- **Phase 1B** — người **sửa nháp nhanh hơn vẽ tay**, chất lượng không kém (QĐ 73, QĐ 117).
Hai trạng thái **báo riêng**, không gộp thành "DEPLOY_READY". FID này **không** đặt luật đo mới — dùng luật đã APPROVED của FID-006 / 007 / 018; chỗ FID-007 chưa nói cho LineVue ghi ở §3.5b, **khoá trước khi vẽ I-gold**.

## 2. Phạm vi
**Làm:**
1. Dùng **kiến trúc nháp khoá ở FID-018 §3.5.2** (§3.1).
2. **Nguồn nháp `LineVueDraftSource`** (FID-008 §3.3) gọi model thật — thay `StoredRegionSource` đọc dự đoán lưu (CA-035).
3. **Adapter `pipeline.train` RF-DETR ô dải cáp** (COCO ô ↔ ảnh gốc, checkpoint cuối, `import_model` mức `candidate`, không tự `enabled`; mẫu âm H7).
4. **`evaluate` / `keep`** = luật ô 16 FID-007 §3.5 + định nghĩa LineVue §3.5b · **sổ ứng viên** · shadow mode · rollback `active_model`.
5. **Giám sát người-máy + drift** (§3.6) và **provenance** (§3.7).
6. **Lệnh một người dùng** `python -m lvl.pipeline linevue status|batch|draft|push|pull|enough|train|due|evaluate|keep|rollback` trên máy hiện có (RTX 2060 6 GB), ghi giây / ảnh mỗi bước (SRS-P1-003 phần pipeline); mọi bước **chạy lại an toàn** (idempotent) và **ghi nguyên tử** (tệp tạm → đổi tên).
7. **Đánh giá độc lập khi không có video mới** (§3.2b — QĐ 148 / 149) + trình tự phần sau ô 5 (§3.3).

**Không làm:** nhiều người dùng / web · đổi luật đo FID-006 / 007 / 018 · GPT / bản đồ bất thường / Qwen kiểm lần hai **chạy mặc định** (chỉ mở lại khi có benchmark chứng minh **TP tăng thêm @ K = 10**, đăng ký trước — CONS-045 G-3) · Qwen tự tìm vùng · model khác RF-DETR Small trước khi có failure mode cụ thể · mở I-handover trước bàn giao · dùng GT3 / VALID làm gold ô 16 · bootstrap theo ảnh · E3 (bỏ — QĐ 149).

## 3. Cách làm
### 3.1 Kiến trúc nháp
**Không đặt ở đây** — dùng nguyên **FID-018 §3.5.2** (nguồn RF-DETR ô dải cáp, R0 + R1 tới khi luật 2b phân định, luật lọc = giả thuyết, checkpoint cuối, SAM 3 M0, tên ảnh mẫu top-3, GPT / bản đồ / Qwen-kiểm không mặc định). FID-019 chỉ **gọi** cấu hình đó qua `LineVueDraftSource` (§3.4); đổi kiến trúc = sửa FID-018. Cấu hình đưa vào pipeline = cấu hình **sau** EXP-056 chính thức + GT3 một lần (một nhánh R0 **hoặc** R1, một trạng thái lọc) — không phải bản thử 45 ảnh.

### 3.2 Dữ liệu và vai trò (V0 26/10 — [LINEVUE_DATA_REPORT](../../projects/linevue/data/LINEVUE_DATA_REPORT.md) + manifest v4; không có video mới)
| Dùng cho | Lấy từ | Số | Ghi |
|---|---|---|---|
| train RF-DETR | train_fit vẽ hết mọi lớp (`annotation_complete`) | 45 + 53 (sau task 44) | không train ảnh chưa vẽ hết lớp; ảnh 0 vết đã kiểm toàn ảnh = mẫu âm (H7) |
| chọn cấu hình | VALID_SELECTION v1 (khoá, sha `52f1a1e1…`) | 15 ảnh / 3 video | chỉ chọn |
| chẩn đoán | GT3 v1.3 | 24 ảnh | **một lần** / cấu hình khoá; không dùng ở ô 16 |
| ảnh mẫu gọi tên | box người train_fit (bỏ ảnh VALID khi chấm VALID) | 112 ảnh / 679 box | video ảnh mẫu ∩ video I-gold = ∅ (V0: `inspection_14` toàn `test`) |
| micro-pilot · M0 (FID-018) | `hold` ngoài 3 video VALID, không chồng nhau | 6 · 30 | chung video với train → ghi giới hạn |
| lô Stage 1 (lấy nhãn train) | **train_fit chưa vẽ** | 40–60 / lô (1.223 sẵn có) | không tiêu `hold`; cách chọn §3.4 `batch` |
| **canary** (§3.6) | **8 ảnh** đầu mỗi lô Stage 1, Andy vẽ **mù trước** khi mở nháp (QĐ 149) | 8 / lô | chỉ báo động; xong thì vào nhãn train như ảnh khác |
| **I-gold** (gold `decision` ô 16 + `gold_final`) · **I-handover** (bàn giao) | `test` = `inspection_14`, chia **theo khối** | §3.2b | mở một lần |
Thư mục `good` / `anomaly` của khách **chỉ phân tầng**, không làm đáp án (H8).

### 3.2b Đánh giá độc lập khi **không có video mới** (QĐ 148 / 149 · CONS-046 §3.0)
**V0 (26/10, manifest v4 + `handover50_v1.json`):** `inspection_14` = 226 ảnh / 83 `algorithmic_cluster` = **8 anomaly-thư-mục (120 ảnh)** + 75 good (106 ảnh); trong một cluster các khung cách trung vị 6 khung; giữa hai cluster liền kề cách **36–120 khung** ở 50 / 84 ranh giới · `handover50_v1` (QĐ 65, khoá 19/10, chưa mở) = 50 ảnh / 33 cluster = **cả 8 anomaly** + 25 good → gold còn 0 anomaly (CA-065). Gộp cluster liền kề có khoảng < 120 khung → **35 khối**, 8 khối có anomaly; 14 khối vắt ngang `handover50_v1` ↔ phần còn lại.

| # | Biện pháp | Trả lời câu hỏi | Chi phí (V3) |
|---|---|---|---|
| **E1** | **Chia lại theo khối (QĐ 149):** `handover50_v1` **supersede** bằng `handover50_v2` — chỉ đọc manifest, chưa mở ảnh, **không chạy model trên v1**; đơn vị chia = **khối** (gộp cluster liền kề < **120** khung); 8 khối anomaly-thư-mục chia **4 / 4**; **I-gold ≥ 15 khối** (4 anomaly + ≥ 11 good), **2 ảnh / khối** (hai khung cách xa nhất) khi khối có ≥ 2 ảnh, thiếu thì thêm khối → **≥ 30 ảnh** (V0 khả thi: 35 khối = 8 anomaly 6–30 ảnh + 27 good, 18 khối good có ≥ 2 ảnh) · I-handover ~50 ảnh (4 khối anomaly → nhiều ảnh / khối như v1 → EXP-060 bootstrap theo khối); seed, thời điểm, người duyệt, lý do ghi trong tệp chia; **sau khi vẽ không đổi tập** dù lớp "không đẹp"; không khả thi → `SPLIT_INFEASIBLE`, **không tự nới luật**. **Dry-run V0 (26/10, chỉ manifest v4 sha `bd8159be…` — cùng manifest của `handover50_v1`; không mở ảnh, không ghi tệp chia):** seed 20261026 → I-gold **15 khối / 30 ảnh** (4 khối anomaly, 8 ảnh anomaly) · I-handover **16 khối / 50 ảnh** (4 khối anomaly, 25 anomaly / 25 good) · trùng khối 0 · trùng ảnh 0 · khoảng khung gần nhất giữa hai tập 120 · **1000 / 1000 seed khả thi** (CONS-046 GPT r2 P0-1). **Đã chia + khoá 26/10** (`scripts/linevue_split_v2.py build`, cùng seed — kết quả trùng dry-run): `projects/linevue/data/splits/igold_v1.json` sha `95022e2ba86eb4af…` (30 ảnh / 15 khối, 8 ảnh anomaly-thư-mục) · `projects/linevue/handover/handover50_v2.json` sha `c8143a545cf7f406…`. I-gold vẽ mù **nhiều lớp + `unsure`** (Q2). | model có tốt hơn trên **video chưa từng thấy** không | Andy vẽ mù ~1–1,5 giờ |
| **E1-lực** | **Trước khi vẽ:** mô phỏng lực (tỉ lệ `INCONCLUSIVE` với 4 khối anomaly) từ phương sai F1 theo đơn vị đã có trên VALID / GT3 — chỉ báo, không đổi cổng (Grok K-4) · **sau khi vẽ:** báo **số khối có vết của từng lớp theo nhãn Andy** (không theo thư mục), MDE, độ nhạy bỏ-từng-khối, độ nhạy ngưỡng khối 60 / 120 / 300 (GPT G-2) | lực thật của ô 16 | CPU |
| **E2** | **Kiểm chéo bỏ-một-video** RF-DETR trên train — **báo từng video** (không chỉ trung bình), chỉ diagnostic, không chọn cấu hình; CV R@10 giữa video > 0,15 → ghi cảnh báo (V3); có thể chạy vài fold đại diện | model có ổn khi đổi video không | GPU: số nguồn × 6–13 phút (đếm lại sau task 44) |
| ~~E3~~ | ~~để dành video~~ — **bỏ** (QĐ 149: 4 + 2 cluster quá ít; vai trò sentinel do canary §3.6) | — | — |
Mọi báo cáo kết luận độc lập ghi **"single-video (`inspection_14`) · algorithmic clusters · ≤ 4 khối anomaly trong gold · decision confidence thấp"**; I-gold và I-handover **không** là hai xác nhận độc lập về domain (H14). `MODEL_INCONCLUSIVE` vì thiếu lực là kết quả hợp lệ, không ép (FID-007); > 50 % lần đọc ra `INCONCLUSIVE` → gắn nhãn báo cáo **"statistical power insufficient"**.

### 3.3 Trình tự phần sau ô 5 (bước trước ô 5: FID-018 §3.5.4)
| # | Việc | EXP / bước | Điều kiện vào |
|---|---|---|---|
| 1 | chia `inspection_14` theo khối → `handover50_v2` + I-gold (E1, khoá) — chỉ đọc manifest, không mở ảnh · mô phỏng lực (E1-lực) | `scripts/linevue_split_v2.py` | FID-019 APPROVED (QĐ 149 đã có) |
| 2 | code §3.4–3.7 + test (gồm test tích hợp §4 (i)) · E2 khi GPU rảnh | FID-019 code · EXP-056 bổ sung | FID-019 APPROVED |
| 3 | Andy vẽ mù **I-gold** (nhiều lớp + `unsure`) — **trước** khi có kết quả model Stage 2 nào | EXP-059 §2.4 | Q2 + §3.5b khoá |
| 4 | vòng Stage 1 → Stage 2 qua lệnh pipeline → ô 16 trên I-gold → **Phase 1A** | EXP-059 | FID-018 ô 5 B xong (nháp hay vẽ tay) + bước 2–3 |
| 5 | Qwen tại chỗ (không chặn) · cập nhật SRS · **test bàn giao một lần trên I-handover** (`handover50_v2`) | EXP-061 · EXP-060 | pipeline khoá |

### 3.4 Tích hợp pipeline (lệnh FID-008, thêm cho LineVue)
| Bước | Thêm | Test |
|---|---|---|
| `batch` | **vòng 1:** ngẫu nhiên phân tầng theo video, ưu tiên video ít ảnh trong train · **từ vòng 2:** thêm phần targeted **≤ 30 %** theo bảng nguyên nhân FN / FP (không chỉ ảnh model "không chắc") (QĐ 149) · mỗi ảnh ghi `selection_source` (`random_video` / `targeted:<nguyên nhân>` / `canary`) · ghi `role_ledger`; lô giao I-gold / I-handover / VALID / GT3 / M0 → dừng · đánh dấu 8 ảnh canary | lô giao gold → dừng; targeted > 30 % → từ chối |
| `draft` | `LineVueDraftSource` gọi model thật theo §3.1; ảnh thiếu khung cáp → S0 trước; lưu nháp thô trước lọc (H2) | nguồn giả: provenance đủ trường; cùng đầu vào → cùng nháp |
| `push` / `pull` | thuộc tính `ten_goi_y` (top-3 + điểm) · `needs_review` · `nguon` · mask · OBB; round-trip giữ hình học; canary đẩy **không nháp**; **box của lớp chưa bật nháp → hiện với `needs_review` + tên "chưa hỗ trợ", không ẩn, không top-3** (H24) | round-trip CVAT (T22) |
| `enough` | ô 11 (FID-006 T8) — **Andy quyết**, kèm số ảnh / khối theo lớp | không tự chuyển |
| `train` | adapter RF-DETR ô dải cáp; checkpoint cuối; mẫu âm H7; không ghi đè model cũ; ứng viên vào **sổ ứng viên** (`candidate_registry`) kèm giả thuyết khoá trước | COCO ô ↔ ảnh gốc |
| `due` | checklist 3 phần, **người xác nhận** (CONS-046 G-5): (1) sẵn sàng dữ liệu (`annotation_complete`, không giao gold / test, không lớp thiếu nhãn) · (2) coverage gain (lớp hiếm / video mới / hard negative / lỗi model đang sót) · (3) ngân sách · kèm `new_independent_units` **theo lớp chính** (crushed · long_scratch · mold · deposit — FID-007); ngưỡng `retrain_trigger` trong `project.yaml` (Q9) | thiếu phần (1) → không báo đến hạn |
| `evaluate` → `keep` | luật ô 16 FID-007 §3.5 + §3.5b; thiếu `min_gain` / `gold_decision_max_reads` → từ chối; mỗi lần đọc gold phải có ứng viên trong sổ + giả thuyết khoá; ghi **mọi** kết quả kể cả `REJECTED` · chạm `max_reads` → sự kiện **`MAX_READS_REACHED`**, dừng so, **giữ model hiện hành**, ứng viên mới chạy **shadow mode** (sinh nháp lưu sổ, không hiện cho người), không promote (QĐ 149) | 4 trạng thái + `INSUFFICIENT_CLASS_EVIDENCE` · đọc thứ 4 → từ chối · shadow không xuất CVAT |
| `rollback` | trả `active_model` về model trước theo sổ sự kiện (không xoá model nào) | rollback → nháp lô sau dùng model cũ |
| luật dừng | 2 vòng liên tiếp `REJECTED` / `INCONCLUSIVE` hoặc `MAX_READS_REACHED` → **tạm dừng vận hành**, ghi `stop_reason` (`het_gold` / `du_lieu_khong_cai_thien` / `het_loi_ich_cong`), báo Andy — không kết luận "đã bão hoà" (Q10) | `stop_reason` bắt buộc |

### 3.5 Cổng (dùng luật đã APPROVED, không đặt mới)
| Cổng | Luật | Nguồn |
|---|---|---|
| chọn cấu hình nguồn | luật 2b (ΔR@10 ≥ +0,05 · ≥ 2 / 3 video · P ≥ 0,5 · FP ≤ 1,5 × mốc) trên VALID | FID-018 §3.4.2 |
| ô 5 thời điểm A (tín hiệu sớm) | P và R ghép tâm không thua rõ (KTC hiệu ghép cặp); "≥ 50 % mask đạt" = phụ | FID-018 §4 A |
| ô 5 thời điểm B (**Phase 1B**) | M0: D nhanh hơn M **rõ** và không tăng bỏ sót vết nặng → `STAGE1_WITH_DRAFTS`; ngưỡng "rõ" chốt khi duyệt EXP-058 (0,8 × Claude · 0,7 × Grok) | FID-018 §4 B |
| ô 16 giữ model (Stage 2) — **số quyết định** | Δ box F1 @ IoU 0,3 **có xét lớp** (classifier khoá chung), gộp vi mô, ghép cặp, KTC 95 % bootstrap theo **khối**; lớp ≥ 5 nhóm phủ quyết; `min_gain` 0 (cận dưới KTC > 0) · định nghĩa §3.5b | FID-007 §3.5 · QĐ 149 |
| **số vận hành** (báo kèm, không làm cổng) | ghép tâm 1–1 R@10 / F1@10 · F1 không lớp · audit mask / OBB (đạt / không) + phút sửa mask (H23) | FID-018 · CONS-046 G-8d |
| bật nháp lớp nào | thời gian sửa nháp vs vẽ tay theo lớp (FID-006 §3.4) — **cấp lớp**, tách khỏi giữ model (cấp ứng viên) | FID-007 §3.5 |
| **Phase 1A** | nghiệm thu §4 | QĐ 73 · CONS-046 G-9C |
| bàn giao | EXP-060: một lần trên I-handover (`handover50_v2`); báo **riêng** 1A / 1B; ghi "single-video acceptance" | QĐ 65 / 149 · CONS-045 G-12 |

### 3.5b Ô 16 cho LineVue — mốc, ứng viên, lớp (FID-007 chưa nói; **khoá trước khi vẽ I-gold**)
- **Mốc v1** = cấu hình nguồn nháp khoá ở ô 5 A (detector RF-DETR Stage 0 **+** classifier ảnh mẫu khoá) — đóng băng đủ `detector_version` / `classifier_version` / `anchor_set_version` / crop policy / `ontology_version` trước lần đọc I-gold đầu. Cổng (`gate_metric` = box F1 @ IoU 0,3 có lớp · `min_gain` 0 · `gold_decision_max_reads` 3) **ghi vào config dự án LineVue trước khi vẽ I-gold** (V0 — **đính chính CA-066**: `configs/projects/linevue.project.yaml` **có sẵn** nhưng **chưa có khoá stage2** → thêm khối `stage2` khi code; `stage2.py` đã bắt buộc `min_gain` / `gold_decision_max_reads` — CONS-046 Grok r2).
- **Ứng viên** = RF-DETR train lại trên mọi nhãn đã duyệt + **cùng classifier khoá** (classifier giữ nguyên tới khi một detector mới được `MODEL_KEPT` — Grok K-5).
- **Lớp khi chấm "có xét lớp"** = top-1 của classifier khoá chung cho mốc và ứng viên. Vì hai detector cắt crop khác nhau, tên cũng có thể đổi → **không** nói "Δ chỉ phản ánh box" (GPT G-3). Mỗi lần chấm báo **ba số**: (1) F1 box **không lớp** (định vị) · (2) F1 box **có lớp**, classifier cố định (= cổng) · (3) top-1 / top-3 classifier trên proposal khớp vết.
- **Một lần đọc I-gold** = một lần mở gold cho **một quyết định ứng viên đã đăng ký trong sổ** (ứng viên pipeline vs mốc khoá), giả thuyết khoá trước — không phải số ô tính nội bộ; cách đếm không phụ thuộc kết quả (CONS-046 GPT r2 P0-2).
- **Phase 1A chỉ đánh giá ứng viên detector + classifier cố định** trên I-gold. **Classifier học lại** được đánh giá trên **tập phát triển riêng** (kiểm chéo bỏ-một-video trên ảnh mẫu, cách EXP-052) — **không** dùng I-gold để chọn classifier. Factorial 2 × 2 (detector × classifier) trên I-gold **chỉ** khi đăng ký protocol riêng, ngân sách đọc khai trước khi mở gold; **không** tự tăng `max_reads` (bỏ "factorial trên I-gold mỗi ô một lần đọc" của v0.5 — 4 lần > trần 3).
- **Lớp < 5 nhóm** trên I-gold (dự kiến discoloration / welded / shadow, có thể cả deposit) → `INSUFFICIENT_CLASS_EVIDENCE`, không phủ quyết, không bật nháp (H6).
- **Ba trạng thái tách nhau** (CONS-046 GPT r2 P0-3): `candidate_model_status` = `KEPT` / `REJECTED` / `INCONCLUSIVE` / `NO_VALID_BASELINE` (cấp model, luật FID-007) · `class_enablement[lớp]` = `ENABLED` / `DISABLED` / `INSUFFICIENT_EVIDENCE` (cấp lớp; chỉ `ENABLED` khi đủ nhóm **và** phép đo thời gian FID-006 §3.4) · `pipeline_validation_status` = `PASS` / `FAIL` (§4). `MODEL_KEPT` **không** có nghĩa mọi lớp tốt hơn: báo cáo ghi `NOT_VALIDATED_FOR_CLASS` cho mọi lớp thiếu bằng chứng; model mới được giữ **không** tự bật nháp lớp đó (lớp đó vẫn hiện với `needs_review` — H24).
- **Ontology:** chỉ so khi mốc, ứng viên, I-gold cùng `ontology_version`; đổi ontology → quy đổi gold theo bảng ánh xạ ở Class Card (hoặc vẽ lại) và ghi bản gold mới — không so số khác bản (H16).

### 3.6 Giám sát người-máy + drift (CONS-045 G-15 / K15 · CONS-046 G-7 — ngưỡng = **vận hành V3**, chưa hiệu chuẩn)
**(1) Safety trigger tức thời → `manual-first` ngay cho ảnh / lô đó** (không chờ thống kê): crop mất cáp (vết người vẽ ngoài khung cáp) · lỗi nặng (vết lớn bị sót) · mask không sửa được · lớp mới chưa hỗ trợ · video chưa có trong train.
**(2) Drift thống kê — gom nhiều lô** (chỉ kết luận xu hướng khi đủ dữ liệu): % box người **thêm** (vết máy sót) · % **sửa / xoá** · % đổi tên (so top-1 / ngoài top-3) · % mask vẽ lại · phút / ảnh (Andy ghi theo task — #1698) · phân bố lớp theo video · % ảnh S0 cắt sai · FP trên bóng · **R canary** (8 ảnh mù / lô — QĐ 149). **Cảnh báo → `manual-first` cho lô kế tiếp** khi: % thêm > **40 %** · R canary giảm ≥ **0,10** so baseline (lô đầu) · FP bóng > **1,5 ×** trung vị **và** > ngưỡng tuyệt đối (Q6 — nền FP bóng ~0 thì tỉ lệ không ổn định).
**Hiệu chỉnh trước khi dùng:** **replay** các lô đã có nhãn (task 39 / 40–42 …) để xem báo động giả / sót, rồi **khoá policy** trước lô Stage 1 đầu. Hiển thị trong CVAT: điểm proposal **chưa hiệu chỉnh**, cờ `needs_review`, nhắc "kiểm toàn ảnh" (H10).

### 3.7 Provenance (CONS-045 G-9 · CONS-046 K-11 / G-8g)
Mỗi artefact khoá (model, cấu hình tên, kho, manifest, tệp chia) có `provenance.json`: sha256 tệp · danh sách ảnh / video / khối train · **`video_scope`** · `ontology_version` / `prompt_version` / `anchor_set_version` / `experiment_config_hash` (FID-018 §3.4.2 (7)) · **`detector_version` / `classifier_version` tách riêng** · checkpoint + lịch sử chọn checkpoint · `selection_source` của từng ảnh train · số ảnh mẫu âm · tập đánh giá đã đọc (số lần) · nguồn trọng số pretrain + licence (ADD-03 — đề xuất, Andy chưa chọn). Không tái dùng cache không truy vết được; nguồn dữ liệu đổi → dựng lại artefact.

## 4. Tiêu chí đạt
**Phase 1A (nghiệm thu — CONS-046 G-9C, pipeline validated ≠ model validated):**
- **(i) Test tích hợp (dữ liệu giả, không GPU):** chạy trọn `batch → … → keep` ra **đủ ba đường** `MODEL_KEPT` · `MODEL_REJECTED` · `MODEL_INCONCLUSIVE` + `rollback` · không ghi đè · chạy lại an toàn · sổ sự kiện đủ · người duyệt ghi sổ · **khôi phục lỗi** (CONS-046 GPT r2 P0-4): `push` thành công một phần → chạy lại không nhân đôi annotation · `pull` mất kết nối giữa chừng → không đánh dấu hoàn tất sai · người sửa CVAT sau `pull` → không ghi đè bản mới bằng bản cũ · `keep` bị ngắt → `active_model` vẫn trỏ checkpoint hợp lệ · `rollback` trả model cũ, **giữ nguyên nhãn người đã duyệt** · round-trip mask / OBB / lớp / top-3 không mất dữ liệu.
- **(ii) Một vòng thật EXP-059** **chỉ bằng lệnh pipeline** (không script rời), ô 16 trên I-gold ra trạng thái hợp lệ; `NO_VALID_BASELINE` do lỗi chuẩn bị (thiếu provenance / mốc hỏng) = **không đạt**.
- (iii) giám sát §3.6 ghi được mỗi lô · (iv) `provenance.json` đủ cho mọi artefact EXP-059 / 060 · (v) test mới + toàn bộ test cũ xanh · (vi) giây / ảnh từng bước ghi được trên máy hiện có.
Báo cáo tách ba nhãn: **`pipeline validated`** (i + ii) · **`model validated`** (chỉ khi `MODEL_KEPT`) · **`statistical power insufficient`** (§3.2b). Phase 1B do EXP-058 quyết.

## 5. Test / phép đo
`tests/test_lvl_pipeline_linevue.py` (không GPU / API): nguồn nháp giả → push / pull giả → train giả → evaluate → keep ra đủ `KEPT` / `REJECTED` / `INCONCLUSIVE` / `NO_VALID_BASELINE` + `INSUFFICIENT_CLASS_EVIDENCE` · `rollback` trả đúng model cũ · ghi nguyên tử (ngắt giữa chừng → không tệp hỏng) · chạy lại cùng bước → không nhân đôi sự kiện · `role_ledger` chặn lô giao I-gold / I-handover / VALID / GT3 · **chia theo khối:** không khối nào ở cả hai tập, tất định theo seed, cluster liền kề < 120 khung cùng khối, đủ 4 / 4 khối anomaly · video ảnh mẫu ∩ video I-gold = ∅ · targeted > 30 % → từ chối · `selection_source` bắt buộc · checkpoint cuối được chọn · model `candidate` không tự `enabled` · ô ↔ ảnh gốc (dùng lại test EXP-056) · mốc ô 16 đóng băng trước lần đọc đầu · classifier giống nhau cho mốc và ứng viên · một lần đọc = một quyết định ứng viên trong sổ (đếm không phụ thuộc kết quả) · **micro-F1 tăng nhưng một lớp hiếm giảm / thiếu nhóm → `KEPT` + lớp đó `INSUFFICIENT_EVIDENCE` / `NOT_VALIDATED_FOR_CLASS`, không tự `ENABLED`** · các test khôi phục lỗi CVAT ở §4 (i) · chia khối: không khả thi → `SPLIT_INFEASIBLE` (không nới luật) · đọc gold lần 4 → `MAX_READS_REACHED`, ứng viên shadow không xuất CVAT · box lớp chưa bật → có `needs_review`, không bị ẩn · cảnh báo §3.6 bật đúng ngưỡng (số giả) · `provenance.json` thiếu trường → từ chối dùng artefact.

## 6. Rủi ro + câu hỏi cho Andy
**Đã quyết (QĐ 148 / 149 / 150):** ~~Q1~~ không có video mới → §3.2b · ~~Q4~~ `min_gain` 0 / `max_reads` 3 = trần vận hành, hết lượt giữ model hiện hành + shadow · ~~Q5~~ chia lại theo khối 120 khung, supersede `handover50_v1`, 4 / 4 anomaly, I-gold ≥ 30 ảnh / ≥ 15 khối · ~~Q5b~~ bỏ E3 · ~~Q6 phần canary~~ 8 ảnh · targeted ≤ 30 % từ vòng 2.

**Điều kiện APPROVED** ([Grok r2](../records/consultations/LVL-CONS-046/grok_r2_fid019_v05.md) "APPROVE với 3 điều kiện" + Claude): (1) Q2 khoá trong config trước khi vẽ I-gold (§3.5b) · (2) ngưỡng Q6 replay lô cũ rồi khoá trước lô Stage 1 đầu (§3.6) · (3) sửa đồng bộ danh sách cuối §6 **cùng commit APPROVED** · ~~(4) FID-018 v1.5 §3.5 phải được duyệt cùng lúc hoặc trước~~ → **bỏ (QĐ 150: FID-019 độc lập; nhận cấu hình nguồn nháp khoá qua tệp + provenance)** · (5) **[GPT r2](../records/consultations/LVL-CONS-046/gpt_r2_fid019.md) "CONDITIONAL APPROVE" — 4 P0 đã sửa ở v0.7:** P0-1 dry-run chia khả thi (§3.2b) · P0-2 định nghĩa một lần đọc + bỏ factorial trên I-gold (§3.5b) · P0-3 ba trạng thái model / lớp / pipeline (§3.5b) · P0-4 test khôi phục lỗi CVAT (§4 (i), §5). GPT: sửa xong + không đổi kiến trúc / cổng → APPROVED **không cần vòng tư vấn mới**.

**Đã duyệt theo đề xuất (QĐ 150, v1.0):**
| Q | Câu hỏi | Chốt | Căn cứ |
|---|---|---|---|
| **Q2** | Cổng ô 16 giữ **box F1 @ IoU 0,3 có xét lớp** (FID-007) | **giữ** — ba AI CONS-046 đồng ý; báo kèm số vận hành | CONS-045 G-11 / K11 · CONS-046 |
| Q3 | Andy vẽ mù I-gold ≥ 30 ảnh / ≥ 15 khối, nhiều lớp + `unsure` (~1–1,5 giờ, V3) | đồng ý | §3.2b E1 |
| Q6 | Ngưỡng drift (40 % · 0,10 · 1,5 × + ngưỡng tuyệt đối FP bóng) · "nhanh hơn rõ" M0 (0,8 × / 0,7 ×) | dùng làm ngưỡng vận hành, **replay lô cũ rồi khoá**; ngưỡng tuyệt đối chốt sau replay | CONS-046 G-7 |
| Q7 | Lô Stage 1 vòng 1 bao nhiêu ảnh | 50 ảnh train_fit chưa vẽ (gồm 8 canary) | V0 1.223 ảnh |
| Q8 | §3.5b (classifier khoá chung tới khi detector `KEPT`, ba số, một lần đọc = một quyết định ứng viên, classifier mới chấm ngoài I-gold, ba trạng thái model / lớp / pipeline) | đồng ý | CONS-046 G-3 / K-5 / P-4 |
| Q9 | `retrain_trigger` | vòng 1: khi Andy chọn `ENOUGH_LABELS` · vòng sau: checklist `due` + N đơn vị độc lập mới của **lớp chính** = số đơn vị của một lô (V3, chỉnh theo đường học) | FID-007 OPN-03 · CONS-046 G-5 / P-6 |
| Q10 | Luật dừng (§3.4) | như §3.4 | CONS-046 G-5 |
| Q11 | Mẫu âm = ảnh đã kiểm toàn ảnh, 0 vết (không "box bóng") | đồng ý | CONS-046 P-10 / K-10 |
Rủi ro: GPU 6 GB → các model chạy tuần tự, giải phóng VRAM giữa bước · VALID 3 video → KTC rộng · **gold ≤ 4 khối anomaly-thư-mục → lực ô 16 thấp** (H21) · cluster chưa xác minh (H22) · một người vừa gán vừa audit · định nghĩa mold / deposit chưa được khách xác nhận (K10).

**Sửa đồng bộ khi FID-019 APPROVED (CA-059 — không để hai luật trái nhau) — đã làm ở v1.0:** README EXP-059 (lô Stage 1 từ `hold` → train_fit chưa vẽ · D5 → I-gold · `max_reads` 3 · mốc / ba số §3.5b · nghiệm thu §4) · README EXP-060 §2.1 / §2.2 (`handover50_v2`, chia theo khối; "mỗi đơn vị ≤ 1 ảnh" trái `handover50_v1` thực tế) · `configs/pipeline_map.yaml` D6 / D7 · FID-018 §4 / §6 ("ước báo nhầm chờ D5" → I-gold) · LINEVUE_DATA_REPORT (dòng "inspection_14: handover50") · CONS_CONTEXT v1.2.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-26 | Không đổi luật (vẫn APPROVED): đính chính sự kiện CA-066 (§3.5b `linevue.project.yaml` có sẵn, chỉ thiếu khoá stage2) · §3.2b ghi đã chia + khoá `igold_v1.json` / `handover50_v2.json` (QĐ 151 D6) |
| v1.0 | 2026-10-26 | **APPROVED — QĐ 150** (Andy #1911): bỏ phụ thuộc duyệt FID-018 §3.5 (đầu vào = cấu hình nguồn nháp khoá qua tệp + provenance; trước đó nguồn giả / bản thử) · Q2 / Q3 / Q6–Q11 chốt theo đề xuất · sửa đồng bộ README EXP-059 / 060, `pipeline_map` D6 / D7, ghi chú FID-018, LINEVUE_DATA_REPORT, CONS_CONTEXT v1.2. Cụm đã quét: "không APPROVED trước FID-018", "điều kiện (4)" |
| v0.7 | 2026-10-26 | GPT r2 cross-check (Andy #1910, "CONDITIONAL APPROVE — 4 P0"): P0-1 **dry-run chia khối V0** (chỉ manifest; seed 20261026 → I-gold 15 khối / 30 ảnh, bàn giao 16 khối / 50 ảnh 25 / 25, trùng 0, khoảng ≥ 120 khung; 1000 / 1000 seed khả thi; `SPLIT_INFEASIBLE` nếu không đạt) · P0-2 một lần đọc = một quyết định ứng viên đã đăng ký; Phase 1A chỉ detector + classifier cố định; classifier mới chấm trên tập phát triển riêng; **bỏ factorial trên I-gold** (mâu thuẫn `max_reads` 3 ở v0.5–v0.6) · P0-3 `candidate_model_status` / `class_enablement` / `pipeline_validation_status` + `NOT_VALIDATED_FOR_CLASS` · P0-4 test khôi phục lỗi push / pull / keep / rollback + round-trip · §6 điều kiện (5). Cụm đã quét (CA-059): "factorial", "mỗi ô là một lần đọc", "4 trạng thái" |
| v0.6 | 2026-10-26 | Cross-check trước duyệt (Andy #1909; Grok r2 "APPROVE với 3 điều kiện"): §3.2b E1 cỡ I-gold cụ thể theo V0 khối (≥ 15 khối, 2 ảnh / khối → ≥ 30 ảnh; 35 khối / 18 khối good ≥ 2 ảnh — khả thi) · §3.5b cổng ghi vào config trước khi vẽ I-gold (chưa có `project.yaml` LineVue) · §6 điều kiện APPROVED (1)–(4), gồm phụ thuộc FID-018 v1.5 §3.5 |
| v0.5 | 2026-10-26 | **CONS-046 v1.0 §3.0 + QĐ 149** (Andy #1908 "đồng ý" 5 điểm): §0 thêm H21–H26 (8 anomaly / `handover50_v1` · `algorithmic_cluster` · mask / OBB không gold · lớp chưa bật · gold dùng thích nghi · lỗi pipeline) · §3.2b E1 chia lại **theo khối** 120 khung, supersede `handover50_v1` → v2, 4 / 4 anomaly, I-gold ≥ 30 ảnh / ≥ 15 khối, E1-lực (mô phỏng trước + MDE / bỏ-từng-khối sau), E2 báo từng video, **bỏ E3** · canary 8 · §3.4 `batch` targeted ≤ 30 % từ vòng 2 + `selection_source` · `push` lớp chưa bật · `due` checklist 3 phần · sổ ứng viên · `MAX_READS_REACHED` + shadow · `rollback` · luật dừng `stop_reason` · §3.5 số quyết định ≠ số vận hành · §3.5b ba số + factorial + classifier khoá tới khi `KEPT` + ontology · §3.6 safety trigger tách drift thống kê, ngưỡng tuyệt đối FP bóng, replay · §3.7 `video_scope`, `detector_version` / `classifier_version` · §4 nghiệm thu 1A (test đủ 3 đường + rollback; `NO_VALID_BASELINE` do lỗi = không đạt; ba nhãn báo cáo) · §5 test mới · §6 Q đã quyết / còn chờ. Cụm đã quét (CA-059): "E3", "33", "R kiểm tra", "5 ảnh", "đơn vị" (→ khối / cluster ở chỗ chia + bootstrap), "Δ chủ yếu phản ánh box", "4 trạng thái" |
| v0.4 | 2026-10-26 | Andy #1903 "kiểm tra kỹ không bị miss … cập nhật lại bản fid 19 cuối cùng": §0 bảng kế thừa H1–H20 · sửa tiền đề §3.2b E1 (V0: `inspection_14` chỉ 8 đơn vị anomaly; `handover50_v1` khoá 19/10 đã chiếm cả 8; CA-065) · Q4 lệch FID-007 Andy #334 (0 / 5) → đề xuất 0 / 3 · §3.5b mốc / ứng viên / lớp ở ô 16 + Q8 · Q9 `retrain_trigger` · Q10 luật dừng · Q11 mẫu âm bóng · R kiểm tra drift · E2 chi phí theo số nguồn · E3 chỉ 4 + 2 đơn vị · bỏ "D5" khỏi bảng §3.2 · header trỏ FID-018 v1.5 · danh sách README cần đồng bộ |
| v0.3 | 2026-10-26 | **QĐ 148** (Andy #1894 "đồng ý claude a. Q1 … khách không có"): thu gọn còn phần **sau ô 5** — vòng 3 Stage 0 chuyển về **FID-018 §3.5** · §3.2b đánh giá độc lập không video mới (E1 / E2 / E3) · §3.3 trình tự 5 bước · §6 Q1 đóng, Q4 max_reads 3, Q5 50 / 33, Q5b |
| v0.2 | 2026-10-26 | Viết lại theo **CONS-045 v1.1 §3.0** (Andy #1888 "viết fid tôi duyệt"): kiến trúc khoá · dữ liệu theo vai trò V0 · trình tự 7 bước · cổng = luật FID-006 / 007 / 018 · Phase 1A / 1B báo riêng · giám sát người-máy + drift · provenance · 7 câu hỏi |
| v0.1 | 2026-10-26 | Nháp (QĐ 146 D9) |
