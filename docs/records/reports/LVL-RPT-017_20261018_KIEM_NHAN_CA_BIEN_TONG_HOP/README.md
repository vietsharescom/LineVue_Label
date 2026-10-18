# LVL-RPT-017 — Stage 0 LineVue sau FID-012 P1 + FID-013 vòng 1: kết quả detector, vấn đề nhãn lẫn / ca biên, quy trình kiểm nhãn + Gold đề xuất, xung đột và trình tự
ID: LVL-RPT-017 | Version: v0.3 | Status: DRAFT | Date: 2026-10-18
Truy vết: [LVL-EXP-030](../../../../experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/README.md) v1.2 · [LVL-EXP-031](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) · [LVL-EXP-032](../../../../experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/README.md) v1.1 · [LVL-EXP-033](../../../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/README.md) (kế hoạch) · [LVL-CONS-030](../../consultations/LVL-CONS-030_20261018_KIEM_NHAN_GOLD_CA_BIEN_REQUEST.md) · nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../../source/20261018_andy_kiem_nhan_gold_ca_bien.md) · FID-012 v1.1 · FID-013 v0.7 · SRS-CS-002 / 003 · QĐ 38 / 39 / 40 / 41 · Andy #772–#791
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (quyết định) | Hình: `fig_rpt017.py`

## 0. Tóm tắt (đọc 1 phút)
| Câu hỏi | Trả lời |
|---|---|
| Đã thử gì | 3 thí nghiệm cùng tập `train_dev` 296 ảnh, chỉ số chính **AUROC trong lượt** (QĐ 39): EXP-030 (mốc + audit), EXP-032 (Qwen-kNN 4 cách cắt / phóng), EXP-031 (DINOv2, PatchCore, AnomalyCLIP) |
| Kết quả chính | Qwen-kNN mốc **0,612** → ô cáp phóng ×2 (C2) **0,721**; **DINOv2-small 0,746 (ô cáp) / 0,845 (cả khung)**; **AnomalyCLIP zero-shot 0,757**; **PatchCore 0,778** (VRAM vượt 6 GB). FP trên good giảm từ 24,5 % xuống 3–18 % |
| Đọc thế nào | (1) token nhỏ hơn → Qwen thấy lỗi tinh vi tốt hơn; (2) **đổi encoder (DINOv2) lợi hơn phóng to Qwen**; (3) zero-shot đã hơn Qwen-kNN mốc. Chỉ **5 / 14 lượt** có đủ 2 nhãn → KTC rộng, số chọn trên dev — **gợi ý, chưa kết luận** |
| Vấn đề mới (Andy) | Nhãn khách **lẫn** good / anomaly mà khách không biết; nhiều lỗi **tinh vi**; khách chỉ có **mô tả bằng lời** — đây là thử thách thật của dữ liệu công nghiệp |
| Đề xuất | **Quét kiểm nhãn** `train_fit` + `train_dev` bằng 3 model độc lập → 4 nhóm → người xem Keep / Move / Uncertain + thẻ ca biên → **tập đã kiểm** (train), **Gold** (tách riêng, không train), **tập ca biên** (chấm riêng). **`hold` + `inspection_14` khoá** |
| Xung đột | Có 3 chỗ, đều xử lý được: SRS-CS-003 (Gold không train → tách 2 tập) · FID-012 quy tắc chọn P1 cần P0b (→ sửa FID-012) · thiên lệch model đánh dấu (→ nhiều model, mẫu mù, báo cả nhãn gốc / đã kiểm) |
| Andy cần quyết | 5 việc — §8 |

## 1. Bối cảnh
- Dữ liệu LineVue v1, 2.230 ảnh, chia theo nhóm vật lý (v4): `train_fit` 1.283 (586 good / 697 anomaly) · `train_dev` 296 (139 / 157, 14 lượt) · `hold` 424 (validation, chưa model nào chấm) · `inspection_14` 226 (đề thi, khoá).
- EXP-030: chỉ biết "ảnh thuộc lượt nào" (không nhìn ảnh) đã cho AUROC gộp **0,843** → nhãn gắn với lượt → **QĐ 39**: chỉ số chính = AUROC trong lượt (so ảnh lỗi với ảnh good **cùng lượt**). Chi tiết + hình: EXP-030 v1.2 §4.2.
- Pipeline chính (FID-012): detector → gom vùng → SAM 3 vẽ mask → Qwen đặt tên → người sửa trong CVAT. FID-013: benchmark detector khác để đối chứng.

## 2. Kết quả detector (V0 — `results/metrics.json` của EXP-031 / 032)
![Hình 1 — mọi detector đã thử trên cùng tập](figs/rpt017_detectors.png)
| Detector | Cách đưa ảnh | AUROC trong lượt (KTC) | Δ so mốc (KTC ghép cặp) | FP good | Thời gian 880 ảnh |
|---|---|---|---|---|---|
| Qwen-kNN A (mốc, EXP-030) | cả khung | 0,612 (0,514–0,736) | — | 24,5 % | — |
| Qwen-kNN C1 (EXP-032) | ô cáp 357 px | 0,644 (0,509–0,749) | +0,032 (−0,088 → +0,108) | 2,9 % | 133 s |
| Qwen-kNN **C2** (EXP-032) | ô cáp **phóng ×2** | **0,721** (0,636–0,808) | +0,109 (−0,026 → +0,205) | 7,9 % | 1.029 s |
| DINOv2-small (EXP-031) | ô cáp | 0,746 (0,663–0,909) | +0,134 (+0,072 → +0,240) | 18,0 % | 89 s |
| **DINOv2-small** (EXP-031, phụ) | **cả khung** | **0,845** (0,784–0,959) | **+0,233** (+0,166 → +0,325) | 7,2 % | 129 s |
| **AnomalyCLIP** zero-shot (EXP-031) | ô cáp 518 | 0,757 (0,662–0,867) | +0,145 (+0,020 → +0,257) | 7,2 % | 1.084 s |
| **PatchCore WRN50** (EXP-031) | ô cáp 256 | **0,778** (0,700–0,887) | +0,166 (+0,077 → +0,257) | 22,3 % | 1.819 s (VRAM 8 GB — tràn) |
(B1 0,586 · B1-sát 0,680 — EXP-032 §4.3.)

## 3. Ý nghĩa
1. **Độ phân giải token quan trọng với Qwen**: token phủ ~46 px ảnh gốc (A) → ~32 px (C1) → ~16 px (C2); AUROC 0,612 → 0,644 → 0,721. Lỗi tinh vi bị "pha loãng" trong token lớn.
2. **Encoder quan trọng hơn**: DINOv2-small không phóng đã 0,746 / 0,845 — gợi ý "mắt" Qwen (căn ảnh–chữ) không tối ưu cho tìm bất thường nhỏ. Chưa cô lập (khác cỡ vào, lưới).
3. **AnomalyCLIP không dùng ảnh LineVue** vẫn 0,757 → hợp kịch bản khách mới chưa có ảnh good, và **độc lập với nhãn lẫn** (quan trọng cho §4).
4. **Cắt sát cáp giảm FP mạnh** (24,5 % → 3–8 %): nhìn cả khung bị "lạ" do nền / viền.
5. Giới hạn: chỉ 5 lượt đủ 2 nhãn; nhãn khách có thể lẫn; vị trí **chưa chấm** (chưa có P0b).

## 4. Vấn đề mới: nhãn lẫn + ca biên (Andy #772–#784)
- Khách để lẫn ảnh giữa 2 thư mục mà không biết; nhiều khác biệt rất tinh vi; khách chỉ có mô tả. Mục tiêu kép: **tìm ảnh gắn nhãn sai** và **giữ lại ca biên thật** (lỗi tinh vi đúng, biến thể hợp lệ của good) — đây là thử thách chính của khách.
- Ảnh bị model đánh dấu **không mặc định là sai nhãn**; người chọn **Keep Original / Move / Uncertain**.

![Hình 2 — quy trình đề xuất](figs/rpt017_flow.png)
| Bước | Nội dung |
|---|---|
| Phạm vi | chỉ `train_fit` + `train_dev`; `hold` / `inspection_14` không quét / xem / sửa; giữ nguyên 2 thư mục gốc, quyết định ghi tệp riêng |
| Quét | 3 model khác họ (đề xuất: DINOv2 cả khung + AnomalyCLIP + PatchCore hoặc Qwen-C2), **out-of-fold** (bộ nhớ không chứa lượt / nhóm của ảnh đang chấm), so **trong lượt** |
| 4 nhóm | (1) đồng thuận với nhãn → kiểm ngẫu nhiên 5–10 % · (2) đồng thuận ngược nhãn → xem trước · (3) bất đồng / vùng chồng → ca biên · (4) không chắc |
| Người xem | theo đợt, xếp theo độ nghi ngờ, xen ~10 % ảnh ngẫu nhiên mù; Keep / Move / Uncertain + thẻ ca biên; ảnh anomaly khoanh luôn vị trí (gộp P0b) |
| Đầu ra | **tập đã kiểm** (train / bộ nhớ) · **Gold** tách riêng, không train · **tập ca biên** chấm riêng · tỉ lệ Move (nhiễu nhãn) / Uncertain (mơ hồ với người) |
| Báo cáo | mọi số trên **nhãn gốc v4 và nhãn đã kiểm v5**; số khách quan cuối = chấm **một lần** trên `hold` |
Kế hoạch thí nghiệm: **EXP-033** (DRAFT). Tư vấn ngoài: **CONS-030** (8 câu có dẫn nguồn).

## 5. Có phải ý của James?
- Slide James (SRS SL1 / SL2) **có người duyệt**: Gold do người gán, chấm mọi model, **không bao giờ train** (SL1-2, SL1-b) · người sửa nháp VLM + SAM 3 trong CVAT (Stage 1) · model mới chỉ giữ khi tốt hơn trên Gold (Stage 2).
- **Không có** bước kiểm nhãn cấp ảnh của khách → đây là **bổ sung**, phục vụ đúng mục tiêu slide (Gold đáng tin, người chỉ xem chỗ cần).
- **Vị trí:** đặt **SAU chia tập** (chia theo nhóm không phụ thuộc nhãn) và **sau khi khoá `hold` / test** — không đặt ở EDA trước chia (sẽ phải chạm `hold`). Thiết kế chuẩn cho khách công nghiệp: EDA → chia theo nhóm + khoá hold / test → **kiểm nhãn phần train** → Stage 0 → vòng 2 stage của James.

## 6. Xung đột với pipeline / thử nghiệm hiện có
| Chỗ | Xung đột? | Cách xử lý |
|---|---|---|
| SRS-CS-003 "Gold không bao giờ train" | **có** nếu gọi tập quét là Gold | tách **tập đã kiểm** (train) ↔ **Gold** (chỉ chấm) |
| FID-012 §3.6 chọn P1 theo 3 quy tắc (quy tắc 3 = pointing trên P0b) | **có** — P0b dời sau kiểm nhãn (#788) | sửa FID-012 (§7 phương án B) |
| Khoá sha256 v4 trong EXP-031 / 032 | không | số v4 giữ; nhãn đã kiểm = v5, EXP mới |
| QĐ 39 AUROC trong lượt | không — có lợi | sửa nhãn có thể tăng số lượt đủ 2 nhãn (hiện 5 / 14) |
| `hold` / `inspection_14` | không | không chạm (#778) |
| Thiên lệch (model đánh dấu được chấm trên nhãn nó gợi ý) | **rủi ro** | 3 model, mẫu ngẫu nhiên mù, báo cả v4 / v5, số cuối trên `hold` |
| Số thí nghiệm cũ (EXP-017 … 032) | không | vẫn đúng, đọc là "trên nhãn khách v4" |

## 7. FID-012 hoàn tất thế nào
FID-012 v1.1: chọn P1 cần quy tắc 3 (pointing trên **P0b do Andy khoanh**) → P2b, P3, V đứng sau. Khi chen kiểm nhãn vào trước P0b:
| | A. Giữ FID-012 | **B. Sửa FID-012 → v1.2 (đề xuất)** |
|---|---|---|
| P0b | Andy khoanh ngay (nhãn chưa kiểm, nhiều `not_visible`) | gộp vào đợt xem lại EXP-033 |
| Chọn P1 | đủ 3 quy tắc | **chọn tạm C2** (qua quy tắc 1 + 2, cao nhất Qwen); quy tắc 3 sau đợt xem lại |
| P2b / P3 | sau khi chọn | chạy luôn với C2 tạm (ghi "tạm") |
| V (`hold`) | sau P2 | cuối cùng, sau xác nhận |
Đề xuất kèm: **dùng ngay cấu hình tốt nhất** từng model cho mọi việc tiếp (giảm yếu tố): Qwen = **C2**, DINOv2 = **cả khung**, AnomalyCLIP = ô cáp; không thử thêm biến thể trên dev (C3 ×4 chỉ khi Andy sửa FID và sau khi đo cỡ vết từ P0b — #786).

## 7b. Hai hướng dùng detector mới — QĐ 42 (Andy #797)
| | Hướng 1 — **làm ngay** | Hướng 2 — **phương án cải tiến** |
|---|---|---|
| DINOv2 / AnomalyCLIP / PatchCore làm gì | chỉ ở **bước làm sạch dữ liệu** (FID-014): tìm ảnh nghi lẫn nhãn + ca biên cho người xem | làm **bước tìm** lỗi → điểm / vùng → SAM 3 vẽ mask → Qwen đặt tên |
| Pipeline James (Qwen tìm → SAM 3 → người sửa CVAT → train model riêng) | **giữ nguyên**, được lợi: bộ nhớ good sạch, Gold đáng tin | đổi bước tìm; Qwen + SAM 3 vẫn trong pipeline |
| Xung đột | không | lệch SRS-CS-005 "**VLM** tìm vật" → cần **James đồng ý** + FID mới |
| Ứng viên (EXP-031, AUROC trong lượt dev) | — | DINOv2-small 0,845 (cả khung) / 0,746 (ô cáp) · AnomalyCLIP zero-shot 0,757 (không cần ảnh good — hợp khách mới) · PatchCore WRN50 0,778 · so Qwen-kNN C2 0,721 |
| Bằng chứng cần trước khi đề xuất | — | so **đầu-cuối cùng điều kiện**: mỗi detector → SAM 3 (pointing + mask trên vị trí khoanh từ đợt xem lại FID-014); chi phí / ảnh; licence (QĐ 40) |
**Câu hỏi cho James (thêm vào email PA-023, nháp):** "Với dữ liệu chỉ có nhãn good / anomaly cấp ảnh và lỗi rất tinh vi, Qwen-kNN đạt AUROC trong lượt 0,61–0,72, các detector anomaly (DINOv2 0,85, AnomalyCLIP zero-shot 0,76) cao hơn trên cùng tập. Anh có chấp nhận một detector không phải VLM ở bước tìm (SAM 3 vẫn vẽ mask, Qwen vẫn đặt tên) như phương án cải tiến không? Lý do chọn Qwen + SAM 3 ban đầu là gì để chúng tôi giữ đúng?"

## 8. Trình tự + việc Andy cần quyết
| # | Việc | Ai | Phụ thuộc |
|---|---|---|---|
| 1 | Báo cáo EXP-031 (PatchCore xong) | Claude | hôm nay |
| 2 | **Quyết: FID-012 A / B** (#790) + **chốt cấu hình tốt nhất / bộ 3 model** (#789) | **Andy** | — |
| 3 | **Gửi CONS-030** → Claude đối chiếu → **FID-014** (kiểm nhãn + Gold + ca biên) | **Andy** gửi / duyệt | — |
| 4 | **Duyệt EXP-033** → quét 3 model → hàng xem lại | Andy duyệt, Claude chạy | FID-014 APPROVED |
| 5 | Đợt xem lại đầu tiên (gộp P0b) | **Andy** | sau 4 |
| 6 | Bộ nhớ good sạch → chấm lại P1 / FID-013 trên v4 + v5 + pointing | Claude | sau 5 |
| 7 | FID-012 P2a (Hydro) — song song, không phụ thuộc | Claude | ngay |
| 8 | P2b → P3 → V (`hold` một lần) | Claude, Andy mở cổng | sau 6 |
Andy quyết thêm: C3 (#786) · P0c có làm (đụng `hold`, khoanh mù) · commit.

## 9. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-18 | điền số PatchCore (EXP-031 DONE: 0,778, VRAM 8 GB) + vẽ lại Hình 1 |
| v0.2 | 2026-10-18 | Andy #797: §7b hai hướng (QĐ 42) — Hướng 1 làm ngay, Hướng 2 phương án cải tiến (DINOv2 / AnomalyCLIP / PatchCore làm bước tìm) + câu hỏi James nháp |
| v0.1 | 2026-10-18 | Andy #791 "viết tôi báo cáo toàn bộ vấn đề trên vào và lập thử nghiệm": tổng hợp EXP-030 / 031 / 032 + trao đổi #772–#790 + 2 hình (`fig_rpt017.py`); kế hoạch EXP-033 |
