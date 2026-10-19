# LVL-RPT-018 — Bản đồ pipeline sống: mỗi bước (3 slide James + Stage 0 LineVue) → thí nghiệm mới nhất · số chính · trạng thái · còn thiếu
ID: LVL-RPT-018 | Version: v1.1 | Status: DRAFT | Date: 2026-10-18
Truy vết: SRS-CS-001 … SRS-CS-012 · SRS-ST1-001 · SRS-P1-005 (3 slide James 09/10) · thay §8 [LVL-RPT-015](../LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) (dừng v0.14 / 17-10) · CA-033 · **QĐ 57** · Andy #948 / #949 / #956
Owner: Andy Phan | Author: Claude (phần nhận xét) · **`scripts/progress.py`** (phần tự động) | Đọc cho: Andy (biết pipeline đang ở đâu) · Claude (đọc **trước** khi nói "chưa có / chưa làm") | Trang xem: [`pipeline.html`](pipeline.html) → **artifact https://claude.ai/artifact/FrggwqiYpPG2rVqRv787tL** (riêng tư; tài khoản pvinhhung — **chỉ đăng lại khi Andy yêu cầu**, cùng link; tệp trong repo thì cập nhật **bắt buộc mỗi `end`** — Andy #957)

> **Cách cập nhật (QĐ 57):** khối giữa hai dấu `AUTO` bên dưới **do `python scripts/progress.py` sinh** từ README từng EXP / FID (phiên bản, trạng thái, số chính ở bảng §0) + [`configs/pipeline_map.yaml`](../../../../configs/pipeline_map.yaml) (bước nào ↔ FID / EXP nào, trạng thái bước, ghi chú "còn thiếu"). **Không sửa tay khối đó** — sửa README thí nghiệm hoặc `pipeline_map.yaml` rồi chạy lại script. `python scripts/progress.py --check` (và `tests/test_progress.py`) **đỏ** khi: EXP DONE mà bảng §0 còn "chưa chạy" · EXP / FID chưa có trong bản đồ · khối tự động hoặc `pipeline.html` cũ hơn nguồn. Checklist `end` chạy script + đăng lại artifact.
> Ký hiệu: ✅ đã làm, có số · ⚠️ một phần / số yếu · ❌ chưa làm. Số Hydro = **nội bộ** (CC BY-NC-SA 4.0, chứng minh phương pháp). Số LineVue = **dev** (`train_dev` 296 ảnh, nhãn khách cấp ảnh) trừ khi ghi khác; **chưa mở `hold` / đề thi**.

## 1. Bản đồ (tự động)
<!-- AUTO:BEGIN — sinh bởi scripts/progress.py, không sửa tay -->

### Tổng (tự đếm từ README — đến 2026-10-19)
FID: **15 / 15 APPROVED** · EXP: **27 DONE** · 1 APPROVED (đang chạy) · 2 DRAFT · 1 SUPERSEDED (tổng 31)

### Hydro (hydro_sim — 7 lớp chuyên gia, nội bộ, CC BY-NC-SA 4.0)
✅ 6 · ⚠️ 3 · ❌ 2 bước

| Bước | | FID | Thí nghiệm — số chính (tự lấy từ README) | Còn thiếu / ghi chú |
|---|---|---|---|---|
| 1. Define class | ✅ | FID-002 v1.1 APPROVED · FID-016 v1.0 APPROVED | — | 7 lớp Hydro khai trong hydro_sim.project.yaml; Class Card 2 tầng = FID-016 (class_card.py) |
| 2. Gold set + chia dữ liệu | ✅ | FID-003 v2.2 APPROVED · FID-009 v1.1 APPROVED | — | gold v1 289 khung đóng băng; phép chia v3 |
| 3. VLM tìm vật — theo lớp | ⚠️ | FID-001 v2.0 APPROVED | **EXP-001** v1.3 DONE: Hiệu chuẩn lệch ≤ 0,04 điểm cả 6 model; Qwen 2B chạy đủ 784 × 7 lượt; theo lớp chưa kết luận ở EXP này (→ EXP-002) — §5<br>**EXP-002** v1.1 DONE: Zero-shot box Qwen 2B / 4B theo lớp thấp: tốt nhất broken / deposit F1 ~14–19, welded 4B 48,9 (1 nhóm), lỗi dài / mảnh ~0–2; gộp 4B 30,5 vs 2B 33,3 (4B không hơn) — §5<br>**EXP-004** v1.1 DONE: Recall điểm 61,5 / 69,4 % (2B / 4B) > box 42,7 / 36,2 %; F1 điểm 26,0 / 21,4 < box 33,3 / 30,5 (điểm thừa nhiều) — §5 C2 | zero-shot theo lớp yếu; lỗi dài / mảnh ~0 |
| 3b. VLM tìm vật — không lớp | ⚠️ | FID-001 v2.0 APPROVED | **EXP-014** v1.1 DONE: Không lớp: 2B point P 0,66 · R 0,38 · F1 0,49; point > box cả 2 model; hỏi 1 lần precision 0,60–0,66 vs 0,13–0,17 khi hỏi 7 lần — §5 | point > box; hỏi 1 lần precision cao hơn hỏi 7 lần |
| 4. SAM 3 vẽ mask | ✅ | FID-004 v1.0 APPROVED | **EXP-003** v1.3 DONE: Box chuyên gia → mask IoU TB welded 0,70 · deposit 0,62 · broken 0,61 · crushed 0,49 · long scratch 0,40 · bent 0,36 · spaced 0,28; hơn mốc lấp đầy 6 / 7 lớp; 1 điểm oracle kém box 5 / 7 lớp — §5<br>**EXP-006** v1.2 DONE: Như EXP-003 (lệch tối đa 0,05 — 1 điểm, deposit): IoU TB box chuyên gia welded 0,70 · broken 0,62 · deposit 0,60 · crushed 0,48 · long scratch 0,36 · bent 0,36 · spaced 0,29<br>**EXP-025** v1.3 DONE: (V0 §4.3 / §5; §0 sửa #949 / CA-033) ĐẠT — gold: box B0 mIoU 0,420 > point P0 0,271; giữ cách G0; điểm Qwen thật ≈ điểm nhiễu → đề xuất FID-012 đổi point → box trước SAM 3; gold 9 unit → KTC rộng | box > point; lỗi dài / mảnh kém |
| 5. Good enough? (chấm trên gold) | ✅ | FID-005 v2.0 APPROVED | **EXP-010** v1.2 DONE: Gold 289 khung, 3 seed: box F1 có xét lớp 0,641–0,655 (P 0,73–0,81 · R 0,54–0,57) · không xét lớp 0,70 · point 0,42–0,60. Theo lớp (trung vị): welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · long scratch 0,18 · bent 0,00 | mô phỏng ô 16 |
| Stage 1 nháp → người sửa CVAT | ⚠️ | FID-006 v1.2 APPROVED | **EXP-005** v1.3 DONE: 20 gold / 20 khung: ACCEPT 0 cả hai model. 2B: 143 nháp → DELETE 133 · EDIT 5 (+5 đổi lớp) · ADD 10. 4B: 114 nháp → DELETE 106 · EDIT 5 (+3 đổi lớp) · ADD 12<br>**EXP-008** v1.2 DONE: ACCEPT 0 cả hai. Lỗi thật được trỏ trúng: 2B 11 / 20 · 4B 14 / 20 (box EXP-005: 5 / 20). Tổng thao tác: 2B 124 (box 153) · 4B 177 (box 126)<br>**EXP-011** v1.2 DONE: Stage 1 trên gold yếu cả box lẫn điểm (F1 ≤ 0,25 ở 6 / 7 lớp); welded 4B point 0,79 vs box 0,52 (mask 0,54 vs 0,25); box tốt hơn ở deposit / spaced; chỉ welded 4B point đáng dùng — §5 (bổ sung #956, QĐ 57) | nháp chưa giúp người sửa nhanh hơn; code stage1.py T1–T9 xong (18 test, #976); bước 2b pilot 20 ảnh trong CVAT chưa làm; chưa có lệnh nối bước (FID-008) |
| Stage 2 model riêng + đường học | ✅ | FID-007 v1.3 APPROVED | **EXP-007** v1.2 DONE: Không đo ở bước này<br>**EXP-009** v1.3 DONE: 44 khung sạch (83 box gold / 33 có mask, 7 lỗi vật lý): box F1 0,64 (P 0,72 · R 0,58, không xét lớp) · point F1 0,56 (từ mask 0,53 · tâm box 0,11) · point trong mask gold 14 / 33 · mask F1 0,35 / IoU e2e 0,19 (17 khung đủ mask, 4 đơn vị → chỉ mô tả) · OBB F1…<br>**EXP-010** v1.2 DONE: Gold 289 khung, 3 seed: box F1 có xét lớp 0,641–0,655 (P 0,73–0,81 · R 0,54–0,57) · không xét lớp 0,70 · point 0,42–0,60. Theo lớp (trung vị): welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · long scratch 0,18 · bent 0,00<br>**EXP-012** v1.3 DONE: Gộp 7 lớp đạt 0,9 × EXP-010 ở k200 (~1.600 khung); spaced đủ ~100 ảnh / 9–13 lỗi; broken / welded / deposit ~200 ảnh; long scratch / bent không kết luận — §5 (bổ sung #956, QĐ 57)<br>**EXP-013** v1.3 DONE: 10 lỗi / lớp → F1 0,60–0,63 (chưa đạt 0,65); trục lỗi ≈ trục ảnh ở cùng số khung; long scratch / welded / deposit ≥ 0,7 từ ~5 lỗi; bent = 0 — §5 (bổ sung #956, QĐ 57) | bent không đo được; chưa ghi sổ record_keep |
| Gợi ý tên lớp (anchors) + bỏ phiếu | ✅ | FID-015 v1.0 APPROVED · FID-016 v1.0 APPROVED | **EXP-034** v0.3 DONE: (V0 §4–§5; §0 sửa #949 / CA-033) ĐẠT — chọn E-crop0 / S-knn (điểm 0,567); K = 5 top-1 ~0,53 / top-3 ~0,82, K = tất cả 0,70 / 0,90 (mask 0,708 · box 0,695); mốc đoán 0,14; lớp yếu deposit / bent / crushed (recall 0,52–0,57)<br>**EXP-035** v1.1 DONE: (V0, K = tất cả) P1: chỉ 38 % lỗi vật lý (≥ 2 khung) ra 1 mã (KTC 32–44 %), trung bình 2,27 mã / lỗi; bỏ phiếu ngưỡng 0,6 → đúng 0,888 trên 83,5 % lỗi được gán (cấp khung 0,684; hiệu +0,20, KTC +0,16…+0,26) · P2: prototype lớp × gradation 0,660 > prototype lớ… | vùng oracle; Hydro khác LineVue |
| Pipeline không người sửa (mức sàn) | ❌ | — | **EXP-015** v0.1 DRAFT:  | README DRAFT, chưa chạy |
| Lệnh nối bước — pipeline một người dùng (P1-005 / 006) | ❌ | FID-008 v1.0 APPROVED · FID-006 v1.2 APPROVED | — | FID-008 v1.0 APPROVED (QĐ 63); pipeline.py + stage1.py xong (36 test, P1–P9 / P10 a-b / P11); status chạy trên hydro_sim; còn P10 c thử CVAT 3 khung thật + P12 pilot Hydro (welded → 7 lớp); chưa lớp nào ENOUGH_LABELS / STAGE2 trong sổ |

### LineVue (khách thật) — Stage 0 (số dev train_dev, nhãn khách cấp ảnh; chưa mở hold / đề thi)
✅ 3 · ⚠️ 4 · ❌ 7 bước

| Bước | | FID | Thí nghiệm — số chính (tự lấy từ README) | Còn thiếu / ghi chú |
|---|---|---|---|---|
| Dữ liệu + phép chia | ✅ | FID-009 v1.1 APPROVED · FID-011 v3.1 APPROVED | — | bộ sạch 2.230 ảnh, chia v4 (LVL-DS-002); mỏng — KTC rộng |
| Định nghĩa lớp / Class Card | ❌ | FID-002 v1.1 APPROVED · FID-016 v1.0 APPROVED | — | 0 lớp; cần ontology candidate (đa-LLM, QĐ 56) + khách xác nhận bằng ảnh |
| S0 tách cáp (Qwen box → SAM 3) | ✅ | FID-012 v1.3 APPROVED | **EXP-022** v1.5 DONE: S0: 882 / 882 ảnh có mask cáp (3 cờ iou < 0,9). S1 train_dev 296 ảnh: B2b thay nền AUROC 0,71 (KTC 0,59–0,83), AP 0,73, lượt có 2 nhãn 0,72; ngưỡng Youden: P 0,72 / R 0,69 / F1 0,70, FPR 0,30, J 0,39 (số chéo J 0,36) · B2a crop AUROC 0,61 (0,52–0,69), J 0,21… | 882 + 572 ảnh có mask cáp |
| S1 tìm lỗi — Qwen hỏi bằng chữ | ⚠️ | FID-011 v3.1 APPROVED | **EXP-017** v1.8 DONE: train_dev 296 ảnh: point 2B P 0,67 / R 0,61 / F1 0,64, báo nhầm ảnh tốt 33 % · point 4B 0,69 / 0,55 / 0,61, báo nhầm 28 % · box 2B báo "có lỗi" trên 99 % ảnh tốt (không phân biệt được) · box 4B báo nhầm 73 %<br>**EXP-018** v1.2 DONE: train_dev 296 ảnh, Qwen 2B: P1 khách P 0,57 / R 0,31 / F1 0,40, FPR 0,26, Youden 0,05 (KTC −0,08–0,17) · P2 mở P 0,79 / R 0,17 / F1 0,27, FPR 0,05, Youden 0,12 (0,04–0,22) · mốc P0 Youden 0,27 (0,13–0,43). 4B (mẫu 50): P1 / P2 Youden 0,00 (báo lỗi gần mọi ảnh)<br>**EXP-028** v0.3 DRAFT: — (chưa chạy) | gần đoán mò; EXP-028 (A3) chưa chạy |
| S1 tìm lỗi — so với ảnh tốt (Qwen-kNN) | ⚠️ | FID-012 v1.3 APPROVED | **EXP-020** v1.1 SUPERSEDED: (điền khi chạy xong)<br>**EXP-021** v1.7 DONE: train_dev 296 ảnh: AUROC 0,48 (KTC 0,39–0,58), AP 0,51; lượt có cả hai nhãn AUROC 0,51 — đoán mò. Tại ngưỡng Youden (lạc quan): P 0,56 / R 0,95 / F1 0,70, FPR 0,86, J 0,09; số chéo J 0,07<br>**EXP-022** v1.5 DONE: S0: 882 / 882 ảnh có mask cáp (3 cờ iou < 0,9). S1 train_dev 296 ảnh: B2b thay nền AUROC 0,71 (KTC 0,59–0,83), AP 0,73, lượt có 2 nhãn 0,72; ngưỡng Youden: P 0,72 / R 0,69 / F1 0,70, FPR 0,30, J 0,39 (số chéo J 0,36) · B2a crop AUROC 0,61 (0,52–0,69), J 0,21…<br>**EXP-023** v1.1 DONE: train_dev 296 ảnh: B2c-1 xám AUROC 0,65 (KTC 0,55–0,73), J chéo 0,23 · B2c-2 xanh lá 0,63 (0,55–0,71), J chéo −0,05 · B2c-3 xanh lá + CLAHE 0,61 (0,53–0,67), J chéo 0,07 · mốc B2a 0,61 · B2b 0,71<br>**EXP-024** v1.1 DONE: Làm sạch bộ nhớ không giúp: bgfill r 0 / 2 / 5 / 10 % = 0,715 / 0,702 / 0,694 / 0,705; crop 0,607 / 0,596 / 0,605 / 0,602 (r 0 tái lập đúng EXP-022). Gom vùng cải thiện vị trí rõ (V3, nhìn ảnh): trên 5 ảnh Andy khoanh, vùng đỏ (tổng điểm lớn nhất) phủ đúng vế…<br>**EXP-030** v1.2 DONE: A 0,604 (0,52–0,69) · chỉ biết lượt 0,843 (0,74–0,93) · chỉ nền 0,411 · chỉ mask 0,383 · A_legacy 0,708 · A trong lượt 0,612 (0,51–0,74)<br>**EXP-032** v1.1 DONE: AUROC trong lượt: A 0,612 · B1 0,586 · B1-sát 0,680 · C1 0,644 · C2 0,721 (0,636–0,808); Δ C2 − A +0,109 (KTC −0,026 → +0,205) · FP vị trí trên good: A 24,5 % → B1 10,8 % · B1-sát 5,0 % · C1 2,9 % · C2 7,9 % | AUROC trong lượt là thước chính (QĐ 39); chưa chọn biến thể (chờ pointing P0b) |
| S1 tìm lỗi — detector không chữ | ✅ | FID-013 v0.7 APPROVED | **EXP-031** v1.1 DONE: AUROC trong lượt: DINOv2 cả khung 0,845 (0,784–0,959) · PatchCore 0,778 (0,700–0,887) · AnomalyCLIP 0,757 (0,662–0,867) · DINOv2 ô cáp 0,746 (0,663–0,909) — mốc Qwen-kNN 0,612; cả 4 hơn mốc, KTC Δ không chứa 0 | DINOv2 tốt nhất hiện có; PatchCore vượt 6 GB |
| Vị trí (point / OBB / box) | ⚠️ | FID-012 v1.3 APPROVED | **EXP-024** v1.1 DONE: Làm sạch bộ nhớ không giúp: bgfill r 0 / 2 / 5 / 10 % = 0,715 / 0,702 / 0,694 / 0,705; crop 0,607 / 0,596 / 0,605 / 0,602 (r 0 tái lập đúng EXP-022). Gom vùng cải thiện vị trí rõ (V3, nhìn ảnh): trên 5 ảnh Andy khoanh, vùng đỏ (tổng điểm lớn nhất) phủ đúng vế…<br>**EXP-032** v1.1 DONE: AUROC trong lượt: A 0,612 · B1 0,586 · B1-sát 0,680 · C1 0,644 · C2 0,721 (0,636–0,808); Δ C2 − A +0,109 (KTC −0,026 → +0,205) · FP vị trí trên good: A 24,5 % → B1 10,8 % · B1-sát 5,0 % · C1 2,9 % · C2 7,9 % | CHƯA CÓ SỐ ĐO vị trí — cần vùng tham chiếu (polygon đợt 0 / P0b) → W6 (M4) |
| S3 SAM 3 vẽ mask lỗi | ❌ | FID-004 v1.0 APPROVED · FID-012 v1.3 APPROVED | **EXP-021** v1.7 DONE: train_dev 296 ảnh: AUROC 0,48 (KTC 0,39–0,58), AP 0,51; lượt có cả hai nhãn AUROC 0,51 — đoán mò. Tại ngưỡng Youden (lạc quan): P 0,56 / R 0,95 / F1 0,70, FPR 0,86, J 0,09; số chéo J 0,07 | chưa chạy trên vùng gom đúng |
| S2 đặt tên | ❌ | FID-012 v1.3 APPROVED · FID-015 v1.0 APPROVED · FID-016 v1.0 APPROVED | **EXP-018** v1.2 DONE: train_dev 296 ảnh, Qwen 2B: P1 khách P 0,57 / R 0,31 / F1 0,40, FPR 0,26, Youden 0,05 (KTC −0,08–0,17) · P2 mở P 0,79 / R 0,17 / F1 0,27, FPR 0,05, Youden 0,12 (0,04–0,22) · mốc P0 Youden 0,27 (0,13–0,43). 4B (mẫu 50): P1 / P2 Youden 0,00 (báo lỗi gần mọi ảnh)<br>**EXP-029** v1.1 DONE: (không có đáp án — đo đa dạng / phân biệt) 2B: 218 / 220 câu đọc được nhưng trùng nhiều (5 / 11 loại chỉ 6–8 câu khác nhau / ~20), Jaccard trong loại 0,585 / giữa loại 0,242 · 4B: 220 / 220, gần như không trùng (9 / 11 loại 20 / 20 khác nhau), distinct-2 0,28… | Qwen gọi 'normal'; anchors cần lớp + ảnh mẫu LineVue (từ polygon đợt 0 loai_vet) |
| Kiểm nhãn Good / Anomaly + Gold | ⚠️ | FID-014 v1.2 APPROVED | **EXP-033** v0.4 APPROVED: (V0 §4; sửa §0 #949 / CA-033) bước 1–3 xong: khoá vai trò (Gold 80 ảnh), S0 572 / 572, điểm DINOv2 LOGO + AnomalyCLIP niêm phong d1c322ab9ab1b554; bước 2 đợt 0: batch_00_v2 25 / 25, upload0 --mode dry 0 lộ nhãn, task thử CVAT 26 (schema v1) / 27 (v2) — chưa a… | bước 1–3 xong; đợt 0: task thử CVAT 26 / 27 — chờ Andy thử → 2 task thật |
| Good enough? / Gold vị trí | ❌ | FID-005 v2.0 APPROVED | — | cần Gold (sau đợt 0 + đợt 1) |
| Stage 1 nháp → người sửa CVAT | ❌ | FID-006 v1.2 APPROVED | — | cần lớp + nháp đủ tốt (đường đi #947 bước 5) |
| Stage 2 | ❌ | FID-007 v1.3 APPROVED | — | cần nhãn đã duyệt |
| Validation hold / đề thi | ❌ | FID-011 v3.1 APPROVED | — | chưa mở (PA-026) |

<!-- AUTO:END -->

## 2. Nút thắt hiện tại (nhận xét — Claude, 2026-10-18)
1. **Vùng nghi → box trên ảnh khách chưa đo** (M4): chưa có vùng tham chiếu → polygon đợt 0 EXP-033 / P0b là điều kiện.
2. **LineVue chưa có lớp và ảnh mẫu**: tên lỗi chưa đề xuất được; Qwen gọi "normal"; anchors cần Class Card `candidate` + polygon có `loai_vet`.
3. **Nháp Stage 1 (Hydro) chưa giúp người sửa nhanh hơn**: ACCEPT 0, chủ yếu xoá nháp thừa (EXP-005 / 008); bước 2b pilot CVAT chưa làm.

## 2b. Kiểm deploy theo SRS Phase 1 (Andy #965, 2026-10-18 23:xx — V0 từ SRS, FID, `src/lvl/`, README EXP, PROJECT_STATUS)
**"Deploy" theo đề bài = Phase 1 (slide 3):** SRS-P1-001…007; nghiệm thu đề xuất ADD-09 / 10 / 11 — ADD-11: *pipeline một người dùng chạy trọn cold start → Stage 1 → Stage 2 cho ≥ 1 lớp* (**không** ghi phải là LineVue).
| Yêu cầu | Đã có (V0) | Còn thiếu |
|---|---|---|
| P1-001 GPT trên LineVue ~50 ảnh, xem bằng mắt | **BỎ — QĐ 59** (Andy #967; ~50 là "small initial sample" trên slide SL3-1) | không làm; báo James trong báo cáo Phase 1 |
| P1-002 đánh giá Qwen tại chỗ | ✅ EXP-001 / 002 / 004 / 014 (Hydro) · 017 / 018 (LineVue) | — |
| P1-003 đo hiệu năng tại chỗ | ⚠️ VRAM / thời gian rải trong từng README (vd EXP-017 VRAM ≤ 4,4 GB; EXP-007 15,7 s / epoch; EXP-031 PatchCore 8 GB) | **bảng tổng hợp một chỗ** (s / ảnh, VRAM đỉnh từng model) |
| P1-004 box Qwen vs model độc quyền cùng ảnh | ✅ EXP-001 (Hydro G-579: Qwen 2B 30,6 vs GPT-6 Astra 72,1, dự đoán GPT lưu sẵn) | trên LineVue chưa (gắn với P1-001) |
| P1-005 pipeline một người dùng | ⚠️ có **module rời** đã test: `project` · `store` · `gold` · `vlm_run` · `sam3_run` · `score` / `score_mask` · `decide` · `stage2` · `cvat_client` · `class_card` | **FID-008 chưa viết** (mục C8 QĐ 12) · **không có lệnh / script nối các bước** · `src/lvl/stage1.py` (FID-006 "dự kiến") **chưa có** |
| P1-006 tích hợp vòng gán nhãn lõi | ⚠️ Hydro (V0 agent #979, `projects/hydro_sim/state/events.jsonl` 70 sự kiện): cold start chạy — 7 lớp × dv 1 **và dv 2 (gold v2)** tới GOLD_READY → DRAFTED → SCORED → **E6 YES ghi sổ** (#336 / #385) · Stage 1 nháp đo thao tác (EXP-005 / 008 / 011 = FID-006 bước 2a) · Stage 2 train + luật giữ **chỉ ở mức thí nghiệm** (EXP-010 KEPT 3 seed **gộp**; theo lớp chỉ deposit đủ 5 đơn vị, welded / bent 1) · **code `stage1.py` bước 2b–5 xong (#976, 18 test), chưa chạy CVAT thật** | **FID-006 bước 2b–5 chạy thật**: nhập nháp vào CVAT → người sửa → lưu kho nhãn → "đủ nhãn?" (sổ chưa có ENOUGH_LABELS) · **`record_keep` ô 16 chưa ghi sổ** (PA-021, chờ Andy từ 14/10) · model chưa đăng ký qua `stage2.train` (sổ chưa có STAGE2 / MODEL_*) · **FID-007 bước 5** mô phỏng vòng + §3.7b bước 12–13 (sửa nháp Stage 2) chưa chạy · lệnh nối bước **FID-008 v0.1 DRAFT** |
| P1-007 hạ tầng thử nghiệm | ✅ máy RTX 2060 + CVAT (Docker) + `run_exp.py` (RUN_INFO) + `check_docs` / `progress.py` + 312 test | — |
| LineVue (khách thật) | Stage 0: S0 tách cáp · DINOv2 0,845 · đợt 0 sẵn (task thử 26 / 27) | **0 lớp, 0 Gold, vị trí chưa đo** → ADD-11 trên LineVue **không kịp** |
**Phụ:** cột "Trạng thái" + "FID" của 32 yêu cầu SRS §3 vẫn ghi "chưa làm" / "—" (không cập nhật từ 11/10) · EXP-015 (pipeline không người sửa) DRAFT · `RPT-015 …_v0.9.docx` sửa ngoài Claude chưa quyết.

## 3. Đường đi tới "khách đưa ảnh + prompt → máy đề xuất box / mask / tên → người chỉ sửa" (Andy #947)
| # | Việc | Dựa trên | Cần trước |
|---|---|---|---|
| 1 | Đợt 0 kiểm nhãn + polygon `vet` + `loai_vet` | EXP-033, rubric r2a | Andy thử task 27 |
| 2 | W6: bản đồ DINOv2 (điểm niêm phong) → vùng trong mask cáp → box; chấm trên polygon đợt 0 | EXP-031 / 033 · FID-012 · M4 | 1 |
| 3 | SAM 3 box → mask trên LineVue (cách G0 của EXP-025) | EXP-025 · FID-004 | 2 |
| 4 | Ảnh mẫu từ polygon có `loai_vet` → gợi ý top-3 + bỏ phiếu 0,6 | FID-015 / 016 · EXP-034 / 035 | 1 + Class Card `candidate` |
| 5 | Nhập nháp vào CVAT (box + mask + nhãn dropdown + thuộc tính `goi_y_top3`) | FID-006 · `cvat_client` · `exp033.upload0` (mẫu) | 2–4 |
| 6 | Đo sửa nháp vs vẽ tay (FID-006 §3.4, bước 2b) | FID-006 | 5 |
| song song | Prompt khách → ontology (đường chữ, e5-small) | FID-016 §3.7 · M11 | ontology nháp |

## 4. Lỗi hồ sơ đã phát hiện khi lập bản đồ (CA-033)
- RPT-015 §8 (bản đồ cũ) dừng ở v0.14 / 17-10 → thiếu EXP-025, 030–035 và FID-012–016 → **thay bằng bản này**.
- EXP-025 v1.3 DONE, EXP-033, EXP-034 v0.3 DONE: bảng §0 còn "Kết quả — (chưa chạy)" → **đã sửa** (#949); nay `progress.py --check` chặn lỗi này.
- EXP-001–004, 011, 012, 014 (định dạng cũ): không có bảng §0 → script lấy dòng đầu §5 Kết luận.
- 4 kênh theo dõi cũ (md viết tay, artifact, Word tổng FID, Jira) đều ngừng (#951) → QĐ 57: một nguồn + sinh tự động + test đỏ; Jira tạm dừng.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-18 | QĐ 57 (Andy #956): bảng §0–§2 viết tay → **khối tự động** `scripts/progress.py` + `configs/pipeline_map.yaml`; `pipeline.html` (artifact); `--check` + `tests/test_progress.py`; §2 nút thắt (nhận xét) |
| v1.0 | 2026-10-18 | Bản đầu (Andy #949 "ok 1", CA-033) — §1 Hydro 10 bước, §2 LineVue 15 bước (viết tay), §3 đường đi, §4 lỗi hồ sơ |
