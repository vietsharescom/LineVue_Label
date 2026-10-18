# LVL-CONS-030 — Quét kiểm nhãn Good / Anomaly bằng 2–3 model + người xác nhận: xây Gold, giữ tập ca biên, không làm hỏng đánh giá — xin tư vấn thiết kế
ID: LVL-CONS-030 | Version: v0.7 | Status: DRAFT | Date: 2026-10-18
Liên quan: nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../source/20261018_andy_kiem_nhan_gold_ca_bien.md) (#772–#784) · [LVL-FID-012](../../features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.1 · [LVL-FID-013](../../features/LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.7 · [LVL-EXP-030](../../../experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/README.md) · [LVL-EXP-031](../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/README.md) · [LVL-EXP-032](../../../experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/README.md) · [LVL-RPT-017](../reports/LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/README.md) v0.2 · [LVL-FID-014](../../features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v0.1 · SRS-CS-002 / 003 · QĐ 39 · QĐ 40 · QĐ 42
Nguồn được hỏi: (Andy gửi) Pilot · Grok · GPT — nguyên văn lưu ở `LVL-CONS-030/` (không sửa)

<!-- Andy #782 / #783: "consultation request vấn đề này. nhớ là nêu hiện tại đang đã làm gì và việc mới chỉ có tốt hệ thống không xung đột".
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ, chỉ số tổng hợp, không ảnh, không tên tệp). v0.3: §1 viết lại — §1.0 muốn gì, §1.2 hiện trạng đủ số, §1.3 thiết kế (= FID-014 v0.1), §1.4 nhận định Claude, §1.5 QĐ 42, 10 câu. Gửi kèm (tuỳ chọn): FID-014 v0.1 Word, RPT-017 v0.2 Word. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi muốn gì từ bạn (3 sản phẩm)
1. **Phản biện thiết kế** ở §1.3 (bước kiểm nhãn + tập ca biên + Gold): chỗ nào **sai / thiếu / thừa / rủi ro**, sửa thế nào.
2. **Trả lời 10 câu ở §1.6**, mỗi câu có **nguồn kiểm được** (bài báo / repo / tài liệu, năm, link); ghi rõ chỗ nào là ý kiến.
3. **Khuyến nghị cuối** (1 đoạn): duyệt thiết kế để chạy, hay phải sửa gì trước; và thứ tự làm.
Không cần code. Không đề xuất đổi pipeline chính hay dùng tập đánh giá đã khoá.

### 1.1 Bài toán
Hệ thống gán nhãn bán tự động cho **ảnh kiểm tra cáp điện công nghiệp** (khách LineVue). Khách chỉ đưa **2 thư mục `good/` và `anomaly/`** (nhãn cấp ảnh) + **mô tả bằng lời** các loại lỗi — không có vị trí lỗi, không có định nghĩa lớp. Thực tế (thường gặp ở dữ liệu công nghiệp): **khách để lẫn ảnh giữa hai thư mục mà không biết**, và nhiều lỗi **rất tinh vi**. Đây là thử thách chính của khách. Phần cứng: 1 GPU 6 GB, model chạy tại máy.

### 1.2 Hiện trạng (đã làm, không đổi)
- **Pipeline do trưởng dự án đặt (bắt buộc):** VLM (**Qwen3-VL**, tại chỗ) tìm vật → **SAM 3** vẽ mask từ box / điểm → người sửa nháp trong CVAT → khi đủ nhãn duyệt thì train model riêng, **chỉ giữ khi tốt hơn trên Gold**. **Gold** do người gán, **không bao giờ dùng để train**, chỉ để chấm mọi model. LineVue **chưa có Gold**.
- **Dữ liệu (2.230 ảnh, chia theo nhóm vật lý / lượt quay để chống rò):** `train_fit` 1.283 (586 good / 697 anomaly, 17 lượt) · `train_dev` 296 (139 / 157, 14 lượt) · `hold` 424 (validation, **chưa model nào chấm**) · đề thi `inspection_14` 226 (khoá).
- **Nhãn gắn với lượt:** chỉ biết "ảnh thuộc lượt nào" (không nhìn ảnh) đã cho **AUROC gộp 0,843**, cao hơn mọi detector → chỉ số chính = **AUROC trong lượt** (so ảnh lỗi với ảnh good **cùng lượt**, trung bình các lượt có đủ 2 nhãn, trọng số số nhóm). Trên `train_dev` chỉ **5 / 14 lượt** có đủ 2 nhãn → KTC rộng.
- **Detector đã thử (`train_dev`, AUROC trong lượt; FP = % ảnh good có vùng báo lỗi):**
  | Detector | AUROC trong lượt (KTC 95 %) | FP good |
  |---|---|---|
  | Qwen3-VL 2B vision encoder + kNN, cả khung (mốc) | 0,612 (0,51–0,74) | 24,5 % |
  | Qwen-kNN, ô cắt dọc cáp 357 px | 0,644 | 2,9 % |
  | Qwen-kNN, ô cáp **phóng ×2** | **0,721** (0,64–0,81) | 7,9 % |
  | DINOv2-small patch kNN, ô cáp / **cả khung** | 0,746 / **0,845** (0,78–0,96) | 18,0 % / 7,2 % |
  | **AnomalyCLIP zero-shot** (không dùng ảnh khách), ô cáp | 0,757 (0,66–0,87) | 7,2 % |
  | PatchCore WRN50 (anomalib), ô cáp | 0,778 (0,70–0,89) (điền sau khi đã gửi v0.3) | 22,3 % |
  Đọc: token nhỏ hơn giúp Qwen thấy lỗi tinh vi; encoder DINOv2 có vẻ quan trọng hơn phóng to Qwen (chưa cô lập); chưa chấm được vị trí vì chưa có vùng do người khoanh.
- **Pipeline chính đang ở bước chọn cấu hình tìm lỗi:** quy tắc chọn cần chấm vị trí trên tập do người khoanh — việc khoanh **dời sau** bước kiểm nhãn (vì mẫu tinh vi nhiều, khoanh trên nhãn lẫn sẽ phí công).

### 1.3 Thiết kế đề xuất (bản nháp — chỉ BỔ SUNG, không đổi pipeline, không chạm tập đánh giá)
1. **Vị trí:** sau khi chia tập theo nhóm + **khoá `hold` / đề thi**; trước khi dựng bộ nhớ good / train. Không đặt ở EDA trước chia (sẽ phải chạm tập đánh giá).
2. **Phạm vi:** chỉ `train_fit` + `train_dev` (~1.580 ảnh). `hold` + đề thi **không quét, không xem, không sửa**; chấm một lần ở cuối bằng nhãn khách. Giữ nguyên 2 thư mục gốc; mọi quyết định ghi tệp riêng (nhãn gốc giữ).
3. **Quét bằng 3 model khác họ:** DINOv2-small kNN (cả khung) + **AnomalyCLIP zero-shot** (không học từ nhãn khách → độc lập với nhãn lẫn) + PatchCore (nếu tốt) hoặc Qwen-kNN ô ×2. Model có bộ nhớ good chấm **out-of-fold** (chia lượt thành K = 5 phần; bộ nhớ không chứa phần của ảnh đang chấm). Điểm đổi sang **phân vị trong lượt** khi lượt có đủ good tham chiếu.
4. **Điểm nghi ngờ:** good điểm bất thường cao / anomaly điểm thấp → nghi; gộp 3 model bằng **trung bình thứ hạng**; ưu tiên thêm **cặp gần trùng khác nhãn** (cùng lượt, khung gần nhau).
5. **4 nhóm:** (1) cả 3 model **đồng thuận với nhãn** → kiểm ngẫu nhiên 5–10 % · (2) cả 3 **đồng thuận ngược nhãn** → xem ưu tiên 1 · (3) model **bất đồng / vùng chồng** → ưu tiên 2 (phần lớn là ca biên) · (4) không chắc (thiếu điểm / lỗi tách cáp) → ưu tiên 3.
6. **Người xem:** theo đợt 50 ảnh, xếp theo độ nghi ngờ, **xen ~10 % ảnh ngẫu nhiên mù**, **không hiện điểm model**. Quyết định bắt buộc: **Keep Original Label / Move (→ Good / → Anomaly) / Uncertain** (Uncertain giữ nhãn gốc); thẻ phụ "**ca biên / lỗi tinh vi**", "**biến thể hợp lệ của Good**" + mô tả; ảnh anomaly Keep → **khoanh vị trí** (tạo luôn tập chấm vị trí). Ảnh bị đánh dấu **không mặc định là sai nhãn**; **không bao giờ tự đổi nhãn**. Dừng khi tỉ lệ tìm được của đợt ≈ phần ngẫu nhiên. Lặp vòng (bộ nhớ sạch hơn → quét lại).
7. **Đầu ra (tách rõ):** **tập đã kiểm** → bộ nhớ good / train · **Gold** → tách riêng từ tập đã kiểm, **lấy mẫu phân tầng** (theo lượt + nhóm 1–4 + ca biên, không chỉ nhóm 1), **không train**, chỉ chấm · **tập ca biên** → chấm riêng (đúng câu hỏi của khách) · tỉ lệ Move (nhiễu nhãn) / Uncertain (mơ hồ với người). Báo mọi chỉ số trên **cả nhãn gốc và nhãn đã kiểm**.

### 1.4 Nhận định của chúng tôi (để bạn phản biện)
- Lợi lớn nhất có lẽ là **làm sạch bộ nhớ good**: ảnh lỗi lẫn trong bộ nhớ khiến detector normal-reference coi lỗi đó là bình thường.
- **Rủi ro chính là thiên lệch:** model đánh dấu rồi được chấm trên nhãn nó gợi ý sẽ được lợi → dùng nhiều model, mẫu ngẫu nhiên mù, báo cả 2 bộ nhãn, số cuối trên `hold`.
- **Gold chọn từ đồng thuận model = ca dễ** → số trên Gold lạc quan; vì vậy lấy mẫu phân tầng.
- **Lỗi tinh vi có thể khiến cả 3 model cùng sai** → kiểm ngẫu nhiên nhóm 1.
- Bước này **không có trong pipeline trưởng dự án** nhưng phục vụ đúng mục tiêu (Gold đáng tin, người chỉ xem chỗ cần).

### 1.5 Hai hướng dùng detector mới (đã quyết)
- **Hướng 1 (làm ngay):** DINOv2 / AnomalyCLIP / PatchCore **chỉ ở bước kiểm nhãn** (§1.3); pipeline Qwen → SAM 3 giữ nguyên.
- **Hướng 2 (phương án cải tiến, cần trưởng dự án đồng ý):** detector không phải VLM (DINOv2 / AnomalyCLIP / PatchCore) làm **bước tìm** → SAM 3 → Qwen đặt tên. Lệch yêu cầu gốc "VLM tìm vật".

### 1.6 Câu hỏi (trả lời từng câu, dẫn nguồn)
1. **Nhãn nhiễu, anomaly cấp ảnh, ít ảnh lỗi:** confident learning / Cleanlab (cần xác suất lớp out-of-fold) có áp dụng được khi detector là normal-reference (chỉ có điểm bất thường)? Dùng điểm bất thường out-of-fold, bộ phân lớp phụ, hay kết hợp?
2. **Gộp 3 detector:** trung bình thứ hạng, bỏ phiếu, hay hiệu chỉnh xác suất rồi gộp? Định nghĩa "đồng thuận" / "vùng chồng" thế nào để không tự đặt ngưỡng tuỳ ý?
3. **Nhãn gắn với lượt:** chuẩn hoá điểm theo lượt khi nhiều lượt chỉ có một nhãn? Rủi ro khi xếp hạng bằng điểm trong lượt?
4. **Gold không thiên lệch:** lấy mẫu thế nào (phân tầng lượt / mức điểm / ngẫu nhiên)? Cỡ mẫu kiểm ngẫu nhiên để ước tỉ lệ lọt với độ tin cậy cho trước?
5. **Tập ca biên:** có quy ước / benchmark "hard / ambiguous samples"? Chỉ số nên báo (AUROC, FPR @ TPR cố định, đồng thuận người–model)?
6. **Không làm hỏng đánh giá:** với phạm vi §1.3 còn rủi ro rò rỉ / thiên lệch nào? Có nên ước nhiễu nhãn `hold` bằng mẫu người xem mù (không sửa nhãn)?
7. **Xung đột:** thiết kế có mâu thuẫn với (a) Gold không train, (b) AUROC trong lượt, (c) chia theo nhóm vật lý, (d) vòng 2 stage của trưởng dự án? Sửa thế nào?
8. **Thứ tự triển khai** trên GPU 6 GB, ~1.580 ảnh: làm gì trước để có lợi sớm nhất?
9. **Hướng 2:** cần bằng chứng gì (chỉ số, so sánh đầu-cuối nào) để thuyết phục thay / bổ sung VLM ở bước tìm bằng detector anomaly? Có tiền lệ (paper / sản phẩm) kết hợp detector anomaly + SAM + VLM đặt tên không?
10. **Chọn cấu hình tìm lỗi khi chưa có tập khoanh vị trí:** nên **chọn tạm** cấu hình tốt nhất theo AUROC trong lượt + FP rồi xác nhận vị trí sau, hay **dừng chờ** khoanh xong rồi mới chọn? Rủi ro mỗi cách?

### 1.7 Cách trả lời mong muốn
- Mỗi câu: trả lời ngắn → lý do → nguồn (tên bài / năm / link) → mức chắc chắn (cao / trung bình / thấp).
- Phần phản biện §1.3: bảng "điểm · đánh giá (đúng / sai / thiếu / thừa) · sửa".
- Kết thúc bằng **khuyến nghị cuối** (§1.0 mục 3).

## 2. Bảng đối chiếu
### 2a. Trao đổi nội bộ Andy – Claude trước khi hỏi (lưu tạm — Andy #785; TRAO ĐỔI, chưa QĐ)
| # | Andy (nguồn: `source/20261018_andy_kiem_nhan_gold_ca_bien.md`) | Claude trả lời (tóm tắt) | Trạng thái |
|---|---|---|---|
| #772 | nhãn good / anomaly lẫn + lỗi tinh vi; model tìm → người xác nhận chuyển nhóm | đồng ý; lợi lớn nhất = làm sạch bộ nhớ good (lỗi lẫn trong bộ nhớ → model coi là bình thường); chấm out-of-fold; không tự đổi nhãn; không sửa nhãn tập chấm bằng chính model được chấm | mở |
| #773 / #776 | quét **toàn bộ**, ưu tiên ảnh nghi cao, mở rộng tốt hơn tập nhỏ đã sạch | điểm nghi ngờ = trung bình thứ hạng nhiều detector (good điểm cao / anomaly điểm thấp) + cặp gần trùng khác nhãn; xem theo đợt + ~10 % ngẫu nhiên mù; luật dừng khi tỉ lệ tìm được ≈ mẫu ngẫu nhiên (ngưỡng Andy chọn); lặp vòng | mở |
| #774 | giữ 2 thư mục; có xung đột với thử nghiệm cũ? | giữ nguyên thư mục, kết quả ghi tệp riêng; số cũ (nhãn v4) vẫn đúng; lợi: bộ nhớ sạch, thêm lượt đủ 2 nhãn; xung đột cần quyết: `hold` / đề thi, thiên lệch detector đánh dấu, lỗi tinh vi bị coi là sai nhãn | mở |
| #775 | mục tiêu gồm **ca biên** (subtle) — thử thách thật của khách | thêm tập ca biên (nhãn đúng, khác biệt tinh vi): chấm riêng, hard positive / negative khi train, mô tả khác biệt → đầu vào đặt tên (P3) | mở |
| #777 | flag ≠ sai nhãn; reviewer: Keep / Move / Uncertain | 2 tầng: chính Keep / Move / Uncertain (Uncertain giữ nhãn gốc) + thẻ phụ "ca biên / lỗi tinh vi", "biến thể hợp lệ Good"; đo tỉ lệ Move (nhiễu nhãn), Keep + ca biên, Uncertain (mơ hồ với người) | mở |
| #778 | **bảo vệ `hold` + `inspection_14`** — đánh giá khách quan quan trọng hơn nhãn sạch | đồng ý: chỉ quét `train_fit` + `train_dev` (dev báo cả nhãn gốc / đã kiểm); `hold` / đề thi không quét / xem / sửa, chấm một lần nhãn khách; ước nhiễu `hold` (mẫu mù, không sửa) chỉ khi Andy quyết riêng | mở |
| #779 | chưa có gold validation? | đúng — LineVue chưa có Gold (hold = nhãn khách cấp ảnh; P0b / P0c = tập chẩn đoán QĐ 38, chưa khoanh); đề xuất (để sau): Gold validation gán mù từ `hold` | mở |
| #780 / #781 | 2–3 tool cross-check → 4 nhóm (Gold ứng viên / nghi sai nhãn / ca biên khi model bất đồng / không chắc); chỉ quét train_fit + train_dev; Gold đủ tốt mới đánh giá hold đã khoá | khớp; thêm: kiểm ngẫu nhiên 5–10 % nhóm Gold (lỗi tinh vi cả 3 model cùng bỏ sót); nhóm nghi sai không mặc định sai; đồng thuận model → ca dễ → số trên Gold dev lạc quan, số khách quan = `hold`; Qwen-kNN yếu nhất (0,612) có thể thay PatchCore | mở |
| (Claude tự phát hiện) | — | **xung đột SRS-CS-003** "Gold không bao giờ train" → tách **tập đã kiểm** (train / bộ nhớ) khỏi **Gold** (chỉ chấm) | mở — đưa vào FID-014 |
| #782 / #783 / #784 | hỏi tư vấn; nêu hiện trạng + việc mới chỉ bổ sung; thiết kế cho dữ liệu công nghiệp thật; khách thường lẫn dataset mà không biết, chỉ có mô tả | request §1 (này); FID-014 viết sau tư vấn | request xong v0.1 |

### 2b. Trả lời tư vấn
**Pilot (Copilot)** — Andy #799, nguyên văn `LVL-CONS-030/pilot.md` (chép từ `Andy_Note/Pilot.md` 10:30, sha256 `EAF89A1A…` giống). **Phán quyết:** *"nghiêng về duyệt thiết kế §1.3 để chạy"* + 3 bổ sung (review kép + agreement, phiên bản nhãn, tiêu chí dừng định lượng). **Nguồn:** chỉ Northcutt et al. *Confident Learning* (JAIR 2021) + Cleanlab docs là kiểm được (V2 — tên bài đúng); các chỗ "arxiv +2" **không ghi bài cụ thể** → không kiểm được.
| # | Ý Pilot | Claude kiểm | Đánh giá | Đề xuất cho FID-014 v0.2 |
|---|---|---|---|---|
| P1 | **Review kép 10–20 % + Cohen / Fleiss kappa**; người xem không đồng ý thì không gọi là Gold | thiết kế v0.1 **thiếu**; dự án hiện **chỉ 1 người xem (Andy)** → kappa giữa 2 người cần người thứ hai | **đúng, quan trọng** | (a) **xem lại chính mình** 15 % sau ≥ 1 ngày (như P0b FID-012) → đồng thuận nội-người (kappa); (b) nếu có người thứ hai trong team → kappa liên-người trên mẫu Gold; ảnh bất đồng → không vào Gold |
| P2 | Phiên bản nhãn v4 / v5r1 / v5r2, không ghi đè | khớp ý "mỗi vòng = phiên bản" nhưng chưa đặt tên | đúng, nhỏ | đặt tên `v5r1`, `v5r2`…; `decisions.jsonl` chỉ cộng thêm |
| P3 | Gold ⊂ Verified | **đã có** (§1.3 mục 7) | đúng (xác nhận) | — |
| P4 | Tiêu chí dừng định lượng, vd. **enrichment < 1,2 trong 2 vòng liên tiếp** | v0.1 chỉ "≈ ngẫu nhiên"; số 1,2 / 2 vòng Pilot **tự đặt, không nguồn** | đúng hướng; số cần Andy chốt | định nghĩa enrichment = tỉ lệ (Move + Keep-ca biên) phần xếp hạng ÷ phần ngẫu nhiên; ngưỡng **Andy chốt** (1,2 / 2 đợt là gợi ý) |
| P5 | Kiểm nhóm đồng thuận nên theo **cỡ mẫu thống kê**, không cố định % | đúng: 5–10 % của nhóm lớn / nhỏ cho độ tin cậy khác nhau | đúng | cỡ mẫu theo mục tiêu ước lượng (P6) |
| P6 | Cỡ mẫu **~100 ảnh** cho sai số ±10 % ở 95 % | V0 tính: 1,96² × 0,25 / 0,10² = **96** → đúng cho tỉ lệ ~50 %; nhưng tỉ lệ lọt thường **nhỏ** (vài %): 100 ảnh không lỗi nào chỉ cho biết lọt < ~3 % (luật "3 / n") | đúng một phần | ghi rõ mục tiêu: "lọt < 3 % với 95 %" → ~100 ảnh sạch; muốn < 1 % → ~300 |
| P7 | Cleanlab cần xác suất out-of-fold → dùng điểm anomaly làm đặc trưng, **train bộ phân lớp phụ out-of-fold** lấy xác suất | đúng với yêu cầu đầu vào của Confident Learning (V2); rủi ro: bộ phân lớp học **lượt** (QĐ 39) nếu không chia theo lượt | đúng; **bổ sung, không thay** | vòng 2 (sau review đợt 1): bộ phân lớp phụ trên 3 điểm, chia fold **theo lượt**, so thứ hạng Cleanlab với trung bình thứ hạng |
| P8 | Gộp: trung bình thứ hạng; đồng thuận mạnh 3 / 3, vừa 2 / 3, biên = không thống nhất | khớp v0.1; thêm mức 2 / 3 rõ hơn | đúng | thêm mức "2 / 3" vào 4 nhóm (nhóm 2 = 3 / 3 ngược, nhóm 3 = 2 / 3 hoặc vùng chồng) |
| P9 | Chuẩn hoá: **điểm toàn cục là chính**, phân vị trong lượt chỉ phụ (lượt 1 nhãn không có nghĩa thống kê) | v0.1 ưu tiên phân vị trong lượt; lo ngại Pilot đúng cho lượt 1 nhãn; nhưng điểm toàn cục có thể **dồn cờ vào cả một lượt** (bài học EXP-030: nền / lượt chi phối) | **đúng một phần — cần cả hai** | tính cả 2; xếp hạng theo toàn cục **kèm kiểm "cờ dồn theo lượt"** (tỉ lệ cờ mỗi lượt); lượt đủ 2 nhãn dùng thêm phân vị trong lượt |
| P10 | Tập ca biên **không gộp vào Gold** | khác v0.1 (Gold phân tầng **có** ca biên); nếu Gold không có ca khó → số Gold lạc quan (chính Pilot nêu ở câu 4) | **mâu thuẫn nội tại của Pilot** | giữ: Gold có ca biên **theo tỉ lệ tự nhiên** (để đại diện); **tập ca biên đầy đủ** báo riêng — Andy chốt |
| P11 | Báo trên tập ca biên: AUROC, FPR @ TPR, đồng thuận người, đồng thuận người–model | khớp | đúng | ghi vào FID-014 §6 |
| P12 | Rủi ro **"rò nhận thức"**: người xem học mẫu qua nhiều vòng | điểm mới, hợp lý | đúng | Gold gán **trước** các vòng xem sâu, hoặc ghi người / vòng; hạn chế: chỉ 1 người |
| P13 | `hold` không relabel; nếu cần chỉ audit mẫu rất nhỏ, không dùng quyết định model | khớp #778 | đúng | — |
| P14 | Không mâu thuẫn với Gold-không-train / AUROC trong lượt / chia nhóm / pipeline Qwen → SAM → CVAT | bỏ sót: **SRS-CS-003** chỉ ổn khi tách Verified ↔ Gold (đã làm), và **FID-012 §3.6** cần sửa (quy tắc 3) | **lạc quan quá** | giữ bảng xung đột RPT-017 §6 |
| P15 | Thứ tự: DINOv2 → AnomalyCLIP → gộp → review 1 → sạch bộ nhớ → chạy lại DINOv2 → PatchCore → review 2 → Gold | hợp lý: 2 model rẻ / mạnh trước, PatchCore nặng (CA-024) sau | đúng | lấy làm trình tự EXP-033 (vòng 1 = 2 model; PatchCore vòng 2) |
| P16 | Hướng 2: bằng chứng = recall ứng viên lỗi, FP, **thời gian review / ảnh**, chất lượng vị trí sau SAM; tiền lệ "anomaly detector → SAM → VLM" có nhưng chưa chuẩn | danh mục chỉ số hợp lý (thêm thời gian review / ảnh); tiền lệ **không có tên bài** → không kiểm được (V3) | đúng phần chỉ số | ghi vào RPT-017 §7b danh mục bằng chứng |
| P17 | **Chọn tạm cấu hình ngay** (provisional winner), xác nhận vị trí sau | ủng hộ phương án **B** của FID-012 (#790) | đúng | tham khảo cho Andy quyết A / B |
**Nhận định Claude:** Pilot hữu ích, chủ yếu **xác nhận** thiết kế và thêm **3 điểm thật sự thiếu**: đồng thuận người xem (P1), tiêu chí dừng định lượng (P4), cỡ mẫu theo thống kê (P5 / P6). 1 ý **mâu thuẫn nội tại** (P10), 1 ý **lạc quan** (P14). Nguồn yếu (chỉ 1 bài kiểm được).

**Grok** — Andy #800, nguyên văn `LVL-CONS-030/grok.md` (chép từ `Andy_Note/GROK.md` 10:31, sha256 `BF9EB0F3…` giống). **Phán quyết:** *"Duyệt thiết kế để chạy, với 4 điều kiện nhỏ"* (mẫu mù 15 % hai đợt đầu · khoá quy tắc lấy mẫu Gold trước khi xem · tối đa 2 vòng quét · số cuối trên `hold` chỉ nhãn gốc). **Nguồn:** Northcutt JAIR 2021 + công thức Cochran (chuẩn thống kê) kiểm được; "Ensemble of Anomaly Detectors", "ambiguous samples 2022–2025", "pipeline công nghiệp 2024–2025" **không ghi bài cụ thể** → không kiểm được.
| # | Ý Grok | Claude kiểm | Đánh giá | Đề xuất cho FID-014 v0.2 |
|---|---|---|---|---|
| G1 | **Mẫu mù 15 %** (thay 10 %) ở 2 đợt đầu | tăng độ chính xác ước tỉ lệ phần ngẫu nhiên khi đợt đầu chưa biết tỉ lệ nền | đúng, rẻ | 15 % đợt 1–2, sau đó 10 % |
| G2 | **Khoá quy tắc lấy mẫu Gold trước khi người xem bắt đầu** | đúng nguyên tắc "khoá trước khi xem" của dự án (FID-012 / 013) | **đúng, quan trọng** | ghi quy tắc phân tầng (lượt × nhóm 1–4 × ca biên) + seed vào FID trước đợt 1 |
| G3 | **Tối đa 2 vòng quét**; vòng 2 chỉ quét lại nhóm 2 + 3 (bộ nhớ sạch hơn chứa quyết định người → thiên lệch) | điểm mới, hợp lý: từ vòng 2 model "thấy" quyết định người | đúng | tối đa 2 vòng; vòng 3 trở đi cần Andy duyệt riêng |
| G4 | Số cuối trên `hold` **chỉ nhãn gốc** | khớp #778 | đúng (xác nhận) | ghi rõ §6 |
| G5 | Chỉ dùng điểm **out-of-fold**, không dùng in-fold | khớp | đúng | ghi rõ |
| G6 | Cặp gần trùng khác nhãn = tín hiệu mạnh, ưu tiên cao | khớp | đúng | — |
| G7 | **Thiên lệch xác nhận theo thứ tự** (người xem đoán được đang xem "nhóm nghi" dù không hiện điểm) | điểm mới: xếp theo độ nghi **trong** đợt lộ thông tin | **đúng** | **xáo trộn thứ tự trong mỗi đợt** (ảnh nghi + ngẫu nhiên trộn lẫn); ưu tiên chỉ quyết **ảnh nào vào đợt** |
| G8 | Câu 3: **phân vị trong lượt** khi đủ good (xếp toàn cục bị lượt chi phối); lượt 1 nhãn → để điểm gốc **hoặc loại khỏi xếp hạng** | trái với Pilot P9; lý do Grok khớp bài học EXP-030; nhưng **loại** lượt 1 nhãn sẽ bỏ sót chính chỗ dễ có ảnh lẫn (vd. lượt toàn anomaly có thể giấu ảnh good) | đúng phần chuẩn hoá; **không nhận "loại"** | giữ thoả hiệp: trong lượt khi đủ good, toàn cục cho lượt 1 nhãn + kiểm "cờ dồn theo lượt" |
| G9 | Đồng thuận = cả 3 model cùng top / bottom 20 % trong lượt | cụ thể nhưng **20 % tự đặt, không nguồn** | gợi ý | Andy chốt ngưỡng (hoặc 3 / 3 – 2 / 3 như Pilot P8) |
| G10 | Câu 4: tỉ lệ lọt kỳ vọng 5–10 %, ±3 % cần **150–250 ảnh** | V0 tính (Cochran): p = 5 % → **203**; p = 10 % → **384** → con số Grok **thấp** với p = 10 % | **sai một phần** | dùng bảng: ±3 % cần ~200 (p 5 %) – ~380 (p 10 %); bắt đầu ~100 (luật 3 / n, lọt < 3 %) rồi tăng nếu thấy lọt |
| G11 | Gold phải **đủ đại diện ca biên và lượt** | khớp Claude, **ngược Pilot P10** | đúng | giữ: Gold có ca biên theo tỉ lệ tự nhiên |
| G12 | Câu 6: ước nhiễu `hold` bằng 20–30 ảnh mù "nên làm" | trái #778 (Andy bảo vệ `hold`); và 25 ảnh cho sai số **±12 %** (V0) — quá rộng để có ích | **không nhận mặc định** | để Andy quyết riêng; nếu làm cần ≥ ~100 ảnh |
| G13 | Câu 7: không mâu thuẫn; ghi rõ bước này **trước Stage 1** | như Pilot, bỏ sót FID-012 §3.6 | lạc quan | giữ bảng RPT-017 §6 |
| G14 | Câu 9: bằng chứng = pointing + FP + **thời gian người sửa** trên cùng tập; tiền lệ mỏng | khớp Pilot P16 | đúng | — |
| G15 | Câu 10: **chọn tạm 1–2 cấu hình** + chạy song song khoanh, rồi xác nhận | phiếu thứ 2 cho **phương án B** FID-012 | đúng | — |
| G16 | Câu 8: lợi sớm nhất = làm sạch bộ nhớ good; đợt đầu 50–100 ảnh ưu tiên nhóm 2 | khớp | đúng | — |

**GPT** — Andy #801, nguyên văn `LVL-CONS-030/gpt.md` (chép từ `Andy_Note/GPT.md` 10:32, sha256 `802B0A72…` giống). **Phán quyết:** *"duyệt §1.3 theo hướng **pilot kiểm nhãn có kiểm soát**, nhưng **chưa duyệt Gold construction** hoặc đổi pipeline cho đến khi sửa protocol"*. **Nguồn:** cụ thể, kiểm được (V2 — tên / nơi công bố đúng): Northcutt et al. JAIR 2021 (arXiv:1911.00068), Cleanlab docs (out-of-sample pred_probs, Datalab), NIST/SEMATECH Handbook (cỡ mẫu, exact binomial CI), PatchCore CVPR 2022, WinCLIP CVPR 2023, AnomalyCLIP ICLR 2024, Zheng et al. 2022 (benchmark AD + localization, arXiv), SAM 3 (Carion et al., arXiv 2025), MVTec AD. Số cỡ mẫu **V0 tính lại đúng**: 59 ảnh (phát hiện ≥ 1 lỗi khi tỉ lệ 5 %, 95 %) · 298 (khi 1 %) · 384 → 309 sau hiệu chỉnh N = 1.580 (±5 %, p = 0,5).
| # | Ý GPT | Claude kiểm | Đánh giá | Đề xuất cho FID-014 v0.2 |
|---|---|---|---|---|
| T1 | **Tách 3 sản phẩm** với vai trò / cách lấy mẫu / quyền dùng riêng: (a) nhãn audit, (b) **Gold độc lập**, (c) tập ca biên | v0.1 đã tách tên nhưng **Gold lấy từ tập đã kiểm** (đã đi qua hàng model) → **thiên lệch chọn** | **đúng, quan trọng nhất** | Gold = **mẫu xác suất** từ quần thể đủ điều kiện, phân tầng (lượt × nhãn gốc × tầng hàng × ca biên), **ghi xác suất chọn**, có lõi ngẫu nhiên; **không** lấy riêng từ ảnh bị đánh dấu |
| T2 | **Bảng nhóm → vai trò** (audit-train / Gold / chưa xem / khoá) trước khi xem; cả nhóm `physical_unit` cùng một vai trò | v0.1 **thiếu** — Gold lấy từ `train_fit` mà frame cùng nhóm nằm trong bộ nhớ good → **rò** | **đúng, quan trọng** | lập `group_role.csv` khoá trước đợt 1; Gold chọn **theo nhóm**; nhóm Gold không vào bộ nhớ / train / chọn cấu hình |
| T3 | **Tiêu chuẩn khách:** "defect / nonconforming" ≠ "abnormal appearance"; hướng dẫn nhãn có ví dụ; tránh **trôi định nghĩa** | khớp đúng thực tế Andy nêu (#784 khách chỉ có mô tả) — thiết kế **chưa có** | **đúng, quan trọng** | viết **rubric** từ mô tả khách + ví dụ ảnh trước đợt 1; câu chưa rõ → hỏi khách / James |
| T4 | Mẫu ngẫu nhiên lấy từ **toàn bộ** ảnh đủ điều kiện (kể cả ảnh đã bị đánh dấu), ghi xác suất chọn; 10 % là tỉ lệ vận hành, không đảm bảo độ chính xác | đúng — v0.1 nói "trộn ngẫu nhiên" nhưng không định nghĩa quần thể | đúng | định nghĩa quần thể + xác suất; ước bằng Wilson / exact CI |
| T5 | **Hai hàng riêng**: good nghi lỗi / anomaly nghi good | rõ hơn một hàng gộp | đúng, nhỏ | 2 hàng, mỗi đợt lấy từ cả hai |
| T6 | OOF theo **đơn vị độc lập** đã dùng ở split (nhóm), không chỉ lượt; fold thiếu good → **unavailable**, không lùi về in-sample | đúng (v0.1 chia theo lượt) | đúng | fold theo nhóm (và lượt); ghi fold cố định |
| T7 | "Đồng thuận" chỉ là **tầng ưu tiên**, không phải nhãn đồng thuận; ngưỡng top-q % là quy tắc vận hành Andy duyệt | khớp tinh thần; đổi tên | đúng | gọi "tầng ưu tiên", top-q % theo từng model, Andy chốt q |
| T8 | **Uncertain có lý do** (mờ, chưa rõ tiêu chuẩn, quá nhỏ, bất đồng) + phân xử bởi người có thẩm quyền khi bất đồng | v0.1 thiếu lý do | đúng | danh sách lý do cố định |
| T9 | **Thiên lệch kiểm chứng vị trí:** chỉ khoanh ảnh được model ưu tiên → chỉ số vị trí thiên về model | **đúng — đụng ý "gộp P0b"**: P0b phải là mẫu **ngẫu nhiên có seed, độc lập hàng model** (đúng như FID-012 §3.5) | **đúng, quan trọng** | khoanh vị trí trên **mẫu P0b ngẫu nhiên riêng** (có thể xem cùng phiên với hàng, nhưng chọn độc lập); ảnh hàng khoanh thêm chỉ là phụ |
| T10 | Dừng: "tìm được" = **nhãn sai đã xác nhận**; so hàng vs ngẫu nhiên **kèm KTC**; dừng theo ngân sách / KTC; yield thấp nhưng KTC rộng ≠ hết lỗi | chi tiết hơn Pilot (enrichment) | đúng | yield + KTC + ngân sách giờ công |
| T11 | Phân loại "khó": **label-ambiguous / visually hard / model-hard** (model-hard là thuộc tính hệ thống, không phải ảnh) | v0.1 chỉ "ca biên" + "biến thể good" | **đúng, rõ hơn** | thẻ 3 loại; "ca biên" của Andy = visually hard |
| T12 | Chỉ số: AUROC trong lượt, PR-AUC, FPR @ TPR, recall theo loại khó, FPR trên biến thể good; người: raw agreement + kappa (kappa phụ thuộc tỉ lệ) | khớp + bổ sung | đúng | ghi §6 |
| T13 | **Pilot ngẫu nhiên mù trước** (đo thời gian / ảnh, tỉ lệ uncertain, nhất quán) **trước** khi dùng hàng điểm model | thứ tự khác v0.1, hợp lý: biết tỉ lệ nền trước | đúng | đợt 0 = ngẫu nhiên phân tầng ~50 ảnh |
| T14 | PatchCore **sau** khi bộ nhớ good sạch (bộ nhớ lẫn lỗi → PatchCore học lỗi là bình thường) | khớp Pilot / Grok | đúng | — |
| T15 | Rủi ro: incorporation bias (thấy nhãn gốc), queue-selection, verification, group leakage, vòng lặp người–model hội tụ thiên kiến, trôi định nghĩa, Gold nhiễm chọn | đầy đủ nhất trong 3 nguồn | đúng | đưa vào §7 Rủi ro |
| T16 | Người xem **thấy nhãn gốc** (để đánh giá theo tiêu chuẩn khách), không thấy điểm / cờ / tầng | Claude **phản biện**: thấy nhãn gốc gây **neo nhãn** (chính T15 "incorporation bias") | **chưa nhận nguyên** | đề xuất: mẫu ngẫu nhiên + Gold gán **mù nhãn gốc** (người tự gán, máy suy Keep / Move); hàng nghi có thể hiện nhãn gốc — Andy chốt |
| T17 | `hold`: không audit trong nghiên cứu này; nếu sau này audit thì tách riêng, không dùng chọn model | khớp #778 | đúng | — |
| T18 | Câu 10: chọn tạm **chỉ cho triage kiểm nhãn** (`provisional_for_label_audit`), **chưa** là winner pipeline | sắc hơn Pilot / Grok: phân biệt dùng cho kiểm nhãn vs dùng cho pipeline | **đúng** | FID-012 B: C2 tạm ghi trạng thái "tạm, chưa xác nhận vị trí"; không gọi winner |
| T19 | Hướng 2: không suy từ AUROC ảnh; cần benchmark đầu-cuối nhóm-rời, ablation tách proposal / SAM / Qwen, chi phí, licence; **chưa tìm thấy tiền lệ đúng chuỗi** (nói rõ là giới hạn tìm kiếm) | trung thực về tiền lệ | đúng | ghi RPT-017 §7b |
| T20 | Xung đột: không tất yếu, nhưng phải sửa để Gold không thành train / không phá cách ly nhóm | **duy nhất** chỉ ra rủi ro thật (T2) | đúng | — |

### 2c. Tổng hợp Pilot + Grok (Claude) — chờ GPT
| Chủ đề | Pilot | Grok | Claude đề xuất |
|---|---|---|---|
| Duyệt chạy | có + 3 bổ sung | có + 4 điều kiện | duyệt sau khi sửa v0.2 |
| Chọn tạm cấu hình FID-012 (câu 10) | chọn tạm | chọn tạm 1–2 | **2 / 2 ủng hộ phương án B** |
| Chuẩn hoá theo lượt | toàn cục chính | trong lượt chính | thoả hiệp: trong lượt khi đủ good + toàn cục lượt 1 nhãn + kiểm cờ dồn |
| Ca biên trong Gold | không | có | có, theo tỉ lệ tự nhiên |
| Đồng thuận người xem | **kappa, xem kép 10–20 %** | — | tự xem lại 15 % sau ≥ 1 ngày; kappa liên-người nếu có người thứ hai |
| Mẫu mù | — | **15 %** đợt đầu | 15 % đợt 1–2, 10 % sau |
| Thứ tự trong đợt | — | **thiên lệch theo thứ tự** | xáo trộn trong đợt |
| Số vòng | — | **tối đa 2** | tối đa 2, thêm cần Andy |
| Quy tắc Gold | phân tầng | **khoá trước khi xem** | khoá + seed trước đợt 1 |
| Dừng | enrichment < 1,2 × 2 vòng | — | enrichment, ngưỡng Andy chốt |
| Cỡ mẫu kiểm | ~100 | 150–250 (thấp với p 10 %) | 100 (lọt < 3 %) → 200–380 nếu cần ±3 % |
| Xung đột | không | không | **cả hai lạc quan** — giữ RPT-017 §6 |
| Cleanlab | phân lớp phụ OOF | phân lớp phụ / pseudo-prob | vòng 2, fold theo lượt |

### 2d. Tổng hợp cuối 3 nguồn (Claude) — đề xuất sửa FID-014 v0.1 → v0.2
**Xếp hạng chất lượng phản biện:** **GPT** (sâu nhất, nguồn cụ thể, số đúng, chỉ ra 2 rủi ro thật T1 / T2 mà Pilot / Grok bỏ sót) > **Grok** (3 điểm vận hành mới: khoá quy tắc Gold, tối đa 2 vòng, thiên lệch thứ tự; số cỡ mẫu sai một phần) > **Pilot** (đồng thuận người xem; nguồn yếu, 1 mâu thuẫn nội tại).
**Phán quyết chung:** cả 3 **đồng ý hướng**; Pilot / Grok "duyệt chạy", GPT "**pilot có kiểm soát, chưa duyệt dựng Gold**" → Claude theo GPT (chặt nhất).
| # | Sửa đề xuất cho v0.2 | Nguồn |
|---|---|---|
| S1 | **Bảng nhóm → vai trò** khoá trước đợt 1; cả nhóm `physical_unit` cùng vai trò; nhóm Gold không vào bộ nhớ / train / chọn cấu hình | GPT T2 |
| S2 | **Gold độc lập** = mẫu xác suất phân tầng theo nhóm, có lõi ngẫu nhiên + oversample ca khó, ghi xác suất chọn, **khoá quy tắc + seed trước khi xem**; không lấy từ hàng model | GPT T1, Grok G2, G11 |
| S3 | **Rubric khách** "defect" vs "abnormal appearance" + ví dụ, viết trước đợt 1 | GPT T3 |
| S4 | **Đợt 0 pilot ngẫu nhiên mù** (~50 ảnh phân tầng) đo thời gian / ảnh, tỉ lệ uncertain, tự nhất quán | GPT T13 |
| S5 | Người xem: **xáo trộn thứ tự** trong đợt; mẫu mù 15 % đợt 1–2; Gold / mẫu ngẫu nhiên **gán mù nhãn gốc** (Andy chốt T16) | Grok G1, G7 · Claude |
| S6 | Đồng thuận người: tự xem lại 15 % sau ≥ 1 ngày; kappa liên-người nếu có người thứ 2; raw agreement + kappa | Pilot P1, GPT T12 |
| S7 | Hai hàng (good nghi / anomaly nghi); tầng ưu tiên = top-q % từng model, ≥ 2 model; q Andy chốt | GPT T5, T7, Pilot P8 |
| S8 | OOF theo **nhóm**; fold thiếu good → unavailable | GPT T6 |
| S9 | Chuẩn hoá: trong lượt khi đủ 2 nhãn; lượt 1 nhãn giữ điểm gốc + hàng riêng; kiểm "cờ dồn theo lượt" | Grok G8, Pilot P9, GPT câu 3 |
| S10 | Thẻ khó 3 loại: label-ambiguous / visually hard (= ca biên Andy) / model-hard; Uncertain có lý do | GPT T8, T11 |
| S11 | **P0b vị trí = mẫu ngẫu nhiên có seed, độc lập hàng** (như FID-012 §3.5) — xem cùng phiên được, chọn độc lập | GPT T9 |
| S12 | Dừng: yield nhãn sai đã xác nhận, hàng vs ngẫu nhiên + KTC + ngân sách; tối đa 2 vòng quét | GPT T10, Grok G3, Pilot P4 |
| S13 | Cỡ mẫu theo mục tiêu (bảng: 59 / ~100 / 298 / 309 ảnh) — tính trên **nhóm** độc lập, không chỉ frame | GPT câu 4, Claude |
| S14 | Thứ tự: khoá protocol + bảng nhóm → đợt 0 ngẫu nhiên → DINOv2 + AnomalyCLIP OOF → hàng → xem đợt 1 → sạch bộ nhớ → PatchCore → vòng 2 (tối đa) → dựng Gold theo quy tắc đã khoá | GPT câu 8, Pilot P15, Grok |
| S15 | FID-012 phương án B: cấu hình chọn tạm ghi trạng thái **"tạm — chưa xác nhận vị trí"**, không gọi winner | GPT T18, Pilot P17, Grok G15 (3 / 3) |
**Vấn đề mở cần Andy (mới từ GPT T2):** Gold lấy từ đâu mà không rò? `train_fit` (nhóm đưa vào bộ nhớ) không được; `train_dev` (nhóm tách khỏi `train_fit`) hợp lý nhưng `train_dev` cũng là tập chọn cấu hình → chọn trên Gold = lạc quan. Phương án: **chia nhóm `train_dev` thành 2 phần (dev-chọn / Gold)** hoặc **tách một phần nhóm `train_fit` ra khỏi bộ nhớ làm Gold** — Andy chọn.

### 2e. GPT rà FID-012 v1.2 (Andy #805 / #806, nguyên văn `LVL-CONS-030/gpt_r2_fid012.md`, chép từ `Andy_Note/GPT.md` 10:46:41)
**Phán quyết GPT:** giữ v1.2 APPROVED cho phạm vi đã duyệt; nếu đưa phần kiểm nhãn vào thì phát hành **v1.3 sửa đổi có kiểm soát** — FID-012 chỉ thêm **hàng rào (guardrail)**, chi tiết kiểm nhãn để ở FID-014; **không đổi** P1 / C2 tạm / prompt / chỉ số / cổng P2 / P3 / V.
| # | Ý GPT | Claude kiểm | Đánh giá | Vào v1.3 |
|---|---|---|---|---|
| F1 | §3.1a mới "Audit nhãn và bảo toàn vai trò tập": model chỉ đề xuất ca; người quyết; tách mẫu ngẫu nhiên / challenge / Gold; giữ nhãn gốc + phiên bản + hash | khớp QĐ 43 / FID-014; FID-012 chưa có hàng rào này | đúng | thêm §3.1a (rút gọn, trỏ FID-014) |
| F2 | §3.5 P0b: mẫu ngẫu nhiên **không** chọn theo điểm / thứ hạng / bất đồng model; ca model gợi ý = challenge, báo riêng | v1.2 đã có "độc lập hàng điểm model"; thêm "bất đồng model" + "challenge báo riêng" | đúng, nhỏ | bổ sung 1 câu |
| F3 | §3.6: nhãn sửa sau audit chỉ vào bộ nhớ / ngưỡng **sau khi duyệt**, tạo artefact mới + hash; không âm thầm dùng lại kết quả cũ | trùng điểm Claude #2 (bộ nhớ sau FID-014) | đúng | thêm |
| F4 | §3.9 V: audit / xem ca `hold` không dùng chọn model / prompt / tiền xử lý / ngưỡng / biến thể; nếu có protocol audit `hold` riêng → giữ số theo nhãn gốc, báo nhãn adjudicate riêng | khớp #778 / QĐ 43 | đúng | thêm |
| F5 | §5 Test: kiểm quản trị dữ liệu (nhãn gốc bất biến · audit không tự sửa · mẫu ngẫu nhiên không phụ thuộc điểm · Gold không giao bộ nhớ / ngưỡng · thay đổi nhãn → phiên bản + hash · `hold` không dùng chọn cấu hình) | thiếu trong v1.2; test được bằng code (`gold.check_no_gold_in_train` đã có một phần) | **đúng, có giá trị** | thêm 6 kiểm thử |
| F6 | §6 Rủi ro: thiên lệch kiểm chứng / chọn — tỉ lệ lỗi trong ca bị nghi ≠ tỉ lệ toàn dataset | khớp GPT T15 | đúng | thêm |
| F7 | Nguyên tắc: không mở rộng kết luận cấp ảnh sang vị trí (xác nhận "có lỗi" không tạo polygon / mask) | đúng; FID-012 §3.4 đã tách pointing / mask | đúng, nhỏ | 1 câu §3.1a |
**Claude bổ sung (tự rà #805, GPT không nêu):** (C1) §2.1 ghi "DINOv2 / PatchCore chỉ ở FID-013" → thêm "và bước kiểm nhãn FID-014 (QĐ 42, ngoài pipeline)" · (C2) dòng "Làm ở" + §3.6 còn **EXP-028** → EXP-032 · (C3) §3.4 `image_score` nhiều ô: ghi đúng cách đã chạy (lưới 23 × 42, top 1 % ô lưới trong mask cáp — EXP-031 / 032) · (C4) 2 bộ số (nhãn khách / nhãn đã kiểm) — quy tắc (1)(2) giữ trên nhãn khách, V chỉ nhãn khách.

## 3. Kết luận + việc (chờ Andy)
- Sau tư vấn: Claude viết **FID-014 DRAFT** (quét kiểm nhãn + Gold + tập ca biên) theo các ý Andy chọn → Andy duyệt.
- Ghi chú cho FID-014: SRS-CS-003 "Gold không bao giờ train" → tách **tập đã kiểm** (train) khỏi **Gold** (chỉ chấm).

## 4. Không nhận — vì sao
(điền sau khi có trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.7 | 2026-10-18 | Andy #806: §2e GPT rà FID-012 v1.2 (7 ý guardrail → v1.3) + 4 điểm Claude |
| v0.6 | 2026-10-18 | Andy #801: §2b GPT (20 ý — sâu nhất, nguồn cụ thể: Gold độc lập + bảng nhóm → vai trò, rubric khách, pilot ngẫu nhiên trước, P0b độc lập hàng, 3 loại khó) + §2d tổng hợp 3 nguồn, 15 sửa S1–S15 cho FID-014 v0.2 + vấn đề mở nguồn Gold |
| v0.5 | 2026-10-18 | Andy #800: §2b Grok (16 ý: mới đúng — khoá quy tắc Gold trước, tối đa 2 vòng, thiên lệch theo thứ tự, mẫu mù 15 %; sai một phần — cỡ mẫu 150–250, loại lượt 1 nhãn, hold 20–30 ảnh) + §2c tổng hợp Pilot + Grok |
| v0.4 | 2026-10-18 | Andy #799: §2b đối chiếu Pilot (17 ý: 3 thiếu thật — đồng thuận người xem, dừng định lượng, cỡ mẫu; 1 mâu thuẫn nội tại; 1 lạc quan) |
| v0.3 | 2026-10-18 | Andy #798 "đã bổ sung tất cả những báo cáo trên và nhận định ý kiến của claude chưa? hỏi gì? muốn gì": §1 viết lại — §1.0 muốn gì (3 sản phẩm), §1.2 hiện trạng + bảng detector + pipeline trưởng dự án, §1.3 thiết kế FID-014 v0.1, §1.4 nhận định Claude, §1.5 hai hướng (QĐ 42), §1.6 10 câu (+ Hướng 2, chọn tạm cấu hình), §1.7 cách trả lời |
| v0.2 | 2026-10-18 | Andy #785 "phần 2. cons 30. tạm lưu lại những trao đổi ở trên": §2a bảng trao đổi nội bộ #772–#784 |
| v0.1 | 2026-10-18 | Request — Andy #782 / #783 (nêu hiện trạng + việc mới chỉ bổ sung, không xung đột); số V0 từ manifest v4, EXP-030 / 031 / 032 |
