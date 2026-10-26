# LVL-FID-019 — Phase 1 LineVue sau ô 5: tích hợp pipeline một người dùng · vòng Stage 1 → Stage 2 (Phase 1A) · đánh giá độc lập không có video mới · giám sát người-máy · bàn giao
ID: LVL-FID-019 | Version: v0.3 | Status: DRAFT | Date: 2026-10-26
Truy vết: slide James 1–3 (SL3-3 *"single-user pipeline version · core auto-labeling loop integration · base infrastructure for Phase 1 testing"*) → **SRS-P1-005 / 006 / 007** (+ P1-001 bàn giao, P1-002…004 qua EXP-061) · BO-07 · QĐ 65 (test bàn giao) · QĐ 73 (Phase 1A / 1B) · QĐ 117 (good enough = tiết kiệm công) · QĐ 146 (lộ trình D1–D10, [nguồn](../records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · **[CONS-045 v1.1](../records/consultations/LVL-CONS-045_20261026_PHAN_BIEN_LO_TRINH_DEPLOY_RFDETR_REQUEST.md) §3.0** (Pilot + GPT + Grok) · [RPT-032](../records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §8 · mở rộng [FID-008 v1.5](LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) (lệnh pipeline) · dùng luật [FID-006](LVL-FID-006_20261012_STAGE1_DRAFT_REVIEW_CVAT.md) (ô 11) · [FID-007 v1.4](LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) (ô 12–16) · [FID-018 v1.4](LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) (ô 1–5, luật đo vòng 2)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/pipeline.py` (nguồn nháp + adapter mới; lệnh FID-008 giữ nguyên) · `src/lvl/rfdetr_tiles.py` (mới — chuyển `square_tiles` / `boxes_in_tile` / quy về ảnh gốc từ EXP-056) · `src/lvl/stage0_e2e.py` · `src/lvl/monitor.py` (mới) · `tests/test_lvl_pipeline_linevue.py` (mới) · thí nghiệm EXP-052 v0.3 · 056 (chính thức) · 057 · 058 · 059 · 060 · 061

> **Phạm vi v0.3 (QĐ 148 — phương án A):** FID này chỉ phụ trách phần **sau ô 5** (Epic Pipeline / Stage 2 — QĐ 147). Nguồn nháp, kiến trúc và vòng 3 Stage 0 (EXP-052 v0.3 / 056 chính thức / 057 / 058, ô 5 A / B) thuộc **[FID-018 §3.5](LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md)** — ở đây chỉ **trỏ về**, không chép lại.

## 1. Mục tiêu
Đưa nguồn nháp đã khoá ở FID-018 §3.5 (RF-DETR ô dải cáp — V0 cổng A thắng N3 trên VALID, bản thử) vào **pipeline một người dùng chạy được qua lệnh FID-008** cho LineVue, có cổng và bằng chứng tách bạch:
- **Phase 1A** — vòng lõi Stage 1 → Stage 2 chạy trọn qua pipeline cho ≥ 1 lớp, có sổ / cổng / người quyết / không ghi đè (QĐ 73).
- **Phase 1B** — người **sửa nháp nhanh hơn vẽ tay**, chất lượng không kém (QĐ 73, QĐ 117).
Hai trạng thái **báo riêng**, không gộp thành "DEPLOY_READY" (CONS-045 GPT II.3). FID này **không** đặt luật đo mới — dùng luật đã APPROVED của FID-006 / 007 / 018.

## 2. Phạm vi
**Làm:**
1. Dùng **kiến trúc nháp khoá ở FID-018 §3.5.2** (tóm tắt §3.1 dưới — không đặt lại).
2. **Nguồn nháp `LineVueDraftSource`** (FID-008 §3.3) gọi model thật — thay `StoredRegionSource` đọc dự đoán lưu (CA-035).
3. **Adapter `pipeline.train` RF-DETR ô dải cáp** (COCO ô ↔ ảnh gốc, checkpoint theo luật khoá, `import_model` mức `candidate`, không tự `enabled`).
4. **`evaluate` / `keep`** = luật ô 16 FID-007 §3.5 nguyên văn.
5. **Giám sát người-máy + drift** (§3.6) và **provenance** (§3.7).
6. **Lệnh một người dùng** `python -m lvl.pipeline linevue status|batch|draft|push|pull|enough|train|due|evaluate|keep` trên máy hiện có (RTX 2060 6 GB), ghi giây / ảnh mỗi bước (SRS-P1-003 phần pipeline).
7. **Đánh giá độc lập khi không có video mới** (§3.2b — QĐ 148 Q1) + trình tự phần sau ô 5 (§3.3).

**Không làm:** nhiều người dùng / web · đổi luật đo FID-006 / 007 / 018 · GPT / bản đồ bất thường / Qwen kiểm lần hai **chạy mặc định** (chỉ mở lại khi có benchmark chứng minh **TP tăng thêm @ K = 10**, đăng ký trước — CONS-045 G-3) · Qwen tự tìm vùng (FID-018 §3.4.7) · model khác RF-DETR Small trước khi có failure mode cụ thể (§3.1 ghi chú) · mở `test` trước bàn giao.

## 3. Cách làm
### 3.1 Kiến trúc nháp
**Không đặt ở đây** — dùng nguyên **FID-018 §3.5.2** (nguồn RF-DETR ô dải cáp, R0 + R1, luật lọc = giả thuyết, checkpoint cuối, SAM 3 M0, tên ảnh mẫu top-3, GPT / bản đồ / Qwen-kiểm không mặc định). FID-019 chỉ **gọi** cấu hình đó qua `LineVueDraftSource` (§3.4); đổi kiến trúc = sửa FID-018, không sửa ở đây.

### 3.2 Dữ liệu và vai trò (V0 26/10 — [LINEVUE_DATA_REPORT](../../projects/linevue/data/LINEVUE_DATA_REPORT.md); chưa có video mới)
| Dùng cho | Lấy từ | Số | Ghi |
|---|---|---|---|
| train RF-DETR | train_fit vẽ hết mọi lớp (`annotation_complete`) | 45 + 53 (sau task 44) | không train ảnh chưa vẽ hết lớp |
| chọn cấu hình | VALID_SELECTION v1 (khoá, sha `52f1a1e1…`) | 15 ảnh / 3 video | chỉ chọn |
| chẩn đoán | GT3 v1.3 | 24 ảnh | **một lần** / cấu hình khoá |
| ảnh mẫu gọi tên | box người train_fit (bỏ ảnh VALID khi chấm VALID) | 112 ảnh / 679 box | |
| micro-pilot · M0 · D5 | `hold` ngoài 3 video VALID, **không chồng nhau** | 6 · 30 · 30–50 | chung video với train → ghi giới hạn |
| lô Stage 1 (lấy nhãn train) | **train_fit chưa vẽ** | 40–60 / lô (1.223 sẵn có) | không tiêu `hold` |
| gold_final · bàn giao | `test` (`inspection_14`, 226 ảnh / 83 đơn vị / 1 video) | chia **theo đơn vị** | mở một lần |
Thư mục `good` / `anomaly` của khách **chỉ phân tầng**, không làm đáp án (thư mục "good" 113 / 128 ảnh xét có vết — V0).

### 3.2b Đánh giá độc lập khi **không có video mới** (QĐ 148 Q1 — khách không có thêm video)
V0 (26/10): **`inspection_14` (vai trò `test`, 226 ảnh / 83 đơn vị, 120 anomaly / 106 good) là video duy nhất chưa từng dùng**; mọi video khác đã có ảnh dùng cho train / VALID / GT3 / ảnh mẫu; train vòng 2 trải 10 nguồn. Ba biện pháp thay video mới:
| # | Biện pháp | Trả lời câu hỏi | Chi phí (V3) |
|---|---|---|---|
| **E1** | **Bảo vệ `inspection_14`:** chia **theo đơn vị** (seed, khoá trước, không mở ảnh khi chia) → **I-gold** (~33 đơn vị, 1 ảnh / đơn vị, Andy vẽ mù **nhiều lớp + `unsure`**) dùng cho **D5 gold `decision` (ô 16)** + so sánh chính `gold_final` · **I-handover** (~50 đơn vị) chỉ cho test bàn giao một lần. Đọc I-gold giới hạn `gold_decision_max_reads` (Q4); vượt → dừng so. | model có tốt hơn trên **video chưa từng thấy** không | Andy vẽ mù ~33 ảnh ≈ 1 giờ |
| **E2** | **Kiểm chéo bỏ-một-video** RF-DETR trên train (mỗi lần bỏ 1 nguồn, train trên phần còn lại, chấm nguồn bị bỏ) — **chỉ báo độ phân tán** R@10 / P giữa video, không chọn cấu hình | model có ổn khi đổi video không (biến thiên) | GPU ~1–2 giờ / lần chạy (10 nguồn × 6–13 phút) |
| **E3** | **Để dành video** khi train Stage 2 (EXP-059): loại hẳn khỏi train **mọi ảnh** của video ít dùng nhất (`inspection_47`, `inspection_49` — chọn theo số ảnh đã dùng, khoá trước) → tập "gần độc lập" theo dõi drift hằng vòng | drift vòng sau | mất ít ảnh train |
Mọi kết luận độc lập ghi **"single-video (`inspection_14`)"**; không tuyên bố tổng quát hoá sang video / mùa mới. D5 "chung video với train" (FID-019 v0.2) **thay** bằng I-gold.

### 3.3 Trình tự phần sau ô 5 (bước trước ô 5: FID-018 §3.5.4)
| # | Việc | EXP / bước | Điều kiện vào |
|---|---|---|---|
| 1 | chia `inspection_14` theo đơn vị (E1, khoá) — **làm sớm**, chỉ đọc manifest, không mở ảnh | `select_independent` | FID-019 APPROVED |
| 2 | code §3.4–3.7 + test · kiểm chéo bỏ-một-video (E2) khi GPU rảnh | FID-019 code · EXP-056 bổ sung | FID-019 APPROVED |
| 3 | Andy vẽ mù **I-gold** (~33 ảnh, nhiều lớp + `unsure`) | D5 | trước ô 16 đầu tiên |
| 4 | vòng Stage 1 → Stage 2 qua lệnh pipeline (lô train_fit chưa vẽ; để dành video E3) → ô 16 trên I-gold → **Phase 1A** | EXP-059 | FID-018 ô 5 B xong (nháp hay vẽ tay) + bước 2–3 |
| 5 | Qwen tại chỗ (không chặn) · cập nhật SRS · **test bàn giao một lần trên I-handover** | EXP-061 · EXP-060 | pipeline khoá |

### 3.4 Tích hợp pipeline (lệnh FID-008, thêm cho LineVue)
| Bước | Thêm | Test |
|---|---|---|
| `batch` | chọn lô theo §3.2 (seed, theo video / đơn vị), ghi `role_ledger`; lô giao gold / VALID / GT3 / `test` / M0 / D5 → dừng | lô giao gold → dừng |
| `draft` | `LineVueDraftSource` gọi model thật theo §3.1; ảnh thiếu khung cáp → S0 trước | nguồn giả: provenance đủ trường; cùng đầu vào → cùng nháp |
| `push` / `pull` | thuộc tính `ten_goi_y` (top-3 + điểm) · `needs_review` · `nguon` · mask · OBB; round-trip giữ hình học | round-trip CVAT (T22) |
| `enough` | ô 11 (FID-006 T8) — **Andy quyết**, kèm số ảnh / đơn vị theo lớp | không tự chuyển |
| `train` | adapter RF-DETR ô dải cáp; checkpoint cuối; không ghi đè model cũ | COCO ô ↔ ảnh gốc |
| `due` | đếm `new_independent_units` theo lớp (FID-007); ngưỡng `retrain_trigger` khai trong `project.yaml` | — |
| `evaluate` → `keep` | luật ô 16 FID-007 §3.5; thiếu `min_gain` / `gold_decision_max_reads` → từ chối; đọc gold quá giới hạn → dừng | 4 trạng thái `MODEL_KEPT` / `REJECTED` / `INCONCLUSIVE` / `NO_VALID_BASELINE` |

### 3.5 Cổng (dùng luật đã APPROVED, không đặt mới)
| Cổng | Luật | Nguồn |
|---|---|---|
| chọn cấu hình nguồn | luật 2b (ΔR@10 ≥ +0,05 · ≥ 2 / 3 video · P ≥ 0,5 · FP ≤ 1,5 × mốc) trên VALID | FID-018 §3.4.2 |
| ô 5 thời điểm A (tín hiệu sớm) | P và R ghép tâm không thua rõ (KTC hiệu ghép cặp); "≥ 50 % mask đạt" = phụ | FID-018 §4 A |
| ô 5 thời điểm B (**Phase 1B**) | M0: D nhanh hơn M **rõ** và không tăng bỏ sót vết nặng → `STAGE1_WITH_DRAFTS`; ngưỡng "rõ" chốt khi duyệt EXP-058 (đề xuất 0,8 × — Claude; 0,7 × — Grok) | FID-018 §4 B |
| ô 16 giữ model (Stage 2) | Δ box F1 @ IoU 0,3 **có xét lớp**, ghép cặp, KTC bootstrap đơn vị, phủ quyết theo lớp; ghép tâm 1–1 báo kèm | FID-007 §3.5 (§6 Q2) |
| **Phase 1A** | EXP-059: vòng trọn qua lệnh pipeline + cách ly + ô 16 ra một trong 4 trạng thái hợp lệ | QĐ 73 |
| bàn giao | EXP-060: một lần; báo **riêng** 1A / 1B; không có video mới → ghi "single-video acceptance" | QĐ 65 · CONS-045 G-12 |

### 3.6 Giám sát người-máy + drift (CONS-045 GPT H5.15 + Grok K15 — ngưỡng = **đề xuất, Andy chốt**)
Mỗi lô ghi tự động (CVAT adapter): % box người **thêm** (vết máy sót) · % box **sửa / xoá** · % đổi tên (so top-1 / ngoài top-3) · % mask vẽ lại · phút / ảnh (Andy ghi theo task — #1698; theo thao tác chỉ khi CVAT tự ghi) · phân bố lớp theo video · % ảnh S0 cắt sai · FP trên bóng.
**Cảnh báo → `manual-first`** cho lô kế tiếp khi: % thêm > **40 %** · R kiểm tra (5 ảnh vẽ mù / 50 nhãn) giảm ≥ **0,10** so baseline · FP bóng > **1,5 ×** trung vị · video / ánh sáng mới (video chưa có trong train). Hiển thị trong CVAT: điểm proposal **chưa hiệu chỉnh**, cờ `needs_review`, nhắc "kiểm toàn ảnh" (chống automation bias).

### 3.7 Provenance (CONS-045 G-9)
Mỗi artefact khoá (model, cấu hình tên, kho, manifest) có `provenance.json`: sha256 tệp · danh sách ảnh / video / đơn vị train · `ontology_version` / `prompt_version` / `anchor_set_version` / `experiment_config_hash` (FID-018 §3.4.2 (7)) · checkpoint + **lịch sử chọn checkpoint** · tập đánh giá đã đọc (số lần). Không tái dùng cache không truy vết được; nguồn dữ liệu đổi → dựng lại artefact.

## 4. Tiêu chí đạt
ĐẠT khi: (1) EXP-059 chạy trọn một vòng **chỉ bằng lệnh pipeline** (không script rời) · (2) mọi bước có `run_log` + sự kiện FID-002, không ghi đè, quyết định người ghi sổ · (3) giám sát §3.6 ghi được mỗi lô · (4) `provenance.json` đủ cho mọi artefact dùng ở EXP-059 / 060 · (5) test mới + toàn bộ test cũ xanh · (6) giây / ảnh từng bước ghi được trên máy hiện có. FID ĐẠT = điều kiện Phase 1A; Phase 1B do EXP-058 quyết.

## 5. Test / phép đo
`tests/test_lvl_pipeline_linevue.py` (không GPU / API): nguồn nháp giả → push / pull giả → train giả → evaluate → keep đúng 4 trạng thái · `role_ledger` chặn lô giao gold / VALID / `test` · checkpoint cuối được chọn · model `candidate` không tự `enabled` · ô ↔ ảnh gốc (dùng lại test EXP-056) · cảnh báo §3.6 bật đúng ngưỡng (số giả) · `provenance.json` thiếu trường → từ chối dùng artefact.

## 6. Rủi ro + câu hỏi cho Andy (quyết khi duyệt)
| Q | Câu hỏi | Đề xuất Claude | Căn cứ |
|---|---|---|---|
| ~~Q1~~ | ~~Xin khách video mới~~ → **đã quyết QĐ 148: khách không có** → phương án thay §3.2b (E1 bảo vệ `inspection_14` · E2 kiểm chéo bỏ-một-video · E3 để dành video) | — | V0 |
| **Q2** | Cổng ô 16 Stage 2: giữ **box F1 @ IoU 0,3 có xét lớp** (FID-007, I-gold vẽ **nhiều lớp**) hay đổi sang ghép tâm 1–1 (phải QĐ **trước** khi vẽ I-gold)? | **giữ FID-007**, báo ghép tâm kèm | GPT G-11 + Grok K11 đồng ý; đổi sau khi xem = hậu nghiệm |
| Q3 | I-gold ~33 ảnh (1 / đơn vị, cân anomaly / good theo thư mục khách), vẽ mù nhiều lớp + `unsure` — Andy ~1 giờ (V3)? | đồng ý | §3.2b E1 |
| Q4 | `min_gain` / `gold_decision_max_reads` (FID-007 bắt buộc) | 0,02 / **3** (I-gold là tập độc lập duy nhất → đọc ít) | đề xuất EXP-059 |
| Q5 | Chia `inspection_14` (83 đơn vị): I-handover / I-gold = **50 / 33** hay 30 / 53 | **50 / 33** theo đơn vị (giữ "~50 ảnh" slide 3) | GPT / Grok (a), Pilot (b) |
| Q5b | Video để dành (E3) | `inspection_47` + `inspection_49` | V0: ít ảnh đã dùng (2 + 1) |
| Q6 | Ngưỡng giám sát §3.6 (40 % · 0,10 · 1,5 ×) và "nhanh hơn rõ" M0 (0,8 × hay 0,7 ×) | dùng như đề xuất, chỉnh sau lô đầu bằng QĐ mới | Grok K15 / K7 |
| Q7 | Lô Stage 1 vòng 1 bao nhiêu ảnh | 50 ảnh train_fit chưa vẽ | V0 1.223 ảnh sẵn |
Rủi ro: GPU 6 GB → các model chạy tuần tự, giải phóng VRAM giữa bước · VALID 3 video → KTC rộng · một người vừa gán vừa audit · định nghĩa mold / deposit chưa được khách xác nhận (K10).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-26 | **QĐ 148** (Andy #1894 "đồng ý claude a. Q1 … khách không có"): thu gọn còn phần **sau ô 5** — vòng 3 Stage 0 (EXP-052 / 056 / 057 / 058) chuyển về **FID-018 §3.5**, ở đây chỉ trỏ về · **§3.2b đánh giá độc lập không video mới** (E1 bảo vệ `inspection_14` chia theo đơn vị → I-gold / I-handover · E2 kiểm chéo bỏ-một-video · E3 để dành video) · §3.3 trình tự 5 bước · §6 Q1 đóng, Q4 max_reads 3, Q5 50 / 33, Q5b |
| v0.2 | 2026-10-26 | Viết lại theo **CONS-045 v1.1 §3.0** (Andy #1888 "viết fid tôi duyệt"): kiến trúc khoá (R0 + R1, luật lọc = giả thuyết, checkpoint cuối, SAM 3 M0, tên ảnh mẫu top-3, GPT / bản đồ / Qwen-kiểm không mặc định) · dữ liệu theo vai trò V0 · trình tự 7 bước (micro-pilot sớm + bắt buộc chạy lại) · cổng = luật FID-006 / 007 / 018 (không đặt mới) · Phase 1A / 1B báo riêng · giám sát người-máy + drift · provenance · 7 câu hỏi |
| v0.1 | 2026-10-26 | Nháp (QĐ 146 D9) |
