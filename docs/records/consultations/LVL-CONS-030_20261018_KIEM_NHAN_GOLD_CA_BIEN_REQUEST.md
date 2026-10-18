# LVL-CONS-030 — Quét kiểm nhãn Good / Anomaly bằng 2–3 model + người xác nhận: xây Gold, giữ tập ca biên, không làm hỏng đánh giá — xin tư vấn thiết kế
ID: LVL-CONS-030 | Version: v0.8 | Status: DRAFT | Date: 2026-10-18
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

### 2f. Vòng phản biện FID-014 v0.2 (Andy #811 / #812 / #819 — SES-20261018-01)
Andy gửi [FID-014 v0.2](../../features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) cho 3 nguồn. Nguyên văn lưu không sửa (chép từ `Andy_Note/`, sha256 giống bản gốc): Pilot `LVL-CONS-030/pilot_r2_fid014.md` (11:04:15, `BB68B928…`) · GPT `LVL-CONS-030/gpt_r3_fid014.md` (11:04:41, `2E245AAE…`) · Grok `LVL-CONS-030/grok_r2_fid014.md` (11:14:13, `5ECC0153…`). Số trong bảng do Claude kiểm lại (V0) trên `projects/linevue/split/v4/manifest.json`, FID-012 và EXP-030 / 031.

**Phán quyết 3 nguồn:** Pilot *"duyệt về hướng tiếp cận, nhưng trước khi APPROVED nên bổ sung"* 5 mục · GPT *"chưa khuyến nghị đưa v0.2 sang APPROVED nguyên trạng"*, sửa có trọng điểm · Grok *"đủ chất lượng để tiến tới APPROVED sau khi Andy trả lời 6 câu §12 và chốt rubric"*. Không nguồn nào đề nghị đổi pipeline FID-012 hay mở `hold`.

**Kiểm số V0 (Claude):**
| Nguồn nói | Thực tế (V0) | Kết luận |
|---|---|---|
| GPT: `train_fit` có 84 nhóm, tách 10–15 % thì còn 8–13 nhóm | 84 nhóm là **nhóm ảnh lỗi** (697 ảnh, trung vị 4,5 ảnh / nhóm, **có nhóm 79 ảnh**); ảnh good có **405 nhóm** (586 ảnh, trung vị 1) | GPT đọc nhầm phạm vi, nhưng hạn chế **đúng ở phía anomaly** |
| GPT: FID-012 để riêng 10 % good `train_fit` hiệu chỉnh ngưỡng (`heldout_good.txt`) | Đúng: FID-012 §3.4 bước 3; `EXP-030/results/heldout_good.txt` 58 ảnh | Gold phải loại các nhóm này |
| GPT: FID-012 có "Hydro gold" | Đúng: FID-012 P2a | Tách tên Gold cấp ảnh ↔ Gold mask Hydro |
| GPT: DINOv2 0,845 (cả khung) và AnomalyCLIP 0,757 (ô cáp) không so trực tiếp | EXP-031: DINOv2 **trên ô cáp** 0,746 < AnomalyCLIP 0,757 | Đúng — không xếp hạng chất lượng |

#### Pilot vòng 2 (7 ý)
| # | Ý Pilot | Claude kiểm với v0.2 | Đánh giá | Vào v0.3 |
|---|---|---|---|---|
| PL1 | Tiêu chí thành công SC-1 enrichment ≥ 2,0 · SC-2 tỉ lệ good bị chuyển sang anomaly < 1 % · SC-3 κ > 0,7 / raw > 85 % | v0.2 có luật dừng (§6) + κ (§7), chưa có "đạt / không đạt". Ngưỡng 2,0 / 0,7 / 85 % **Pilot tự đặt, không nguồn**. **SC-2 sai thước đo**: chuyển nhiều = tìm được nhiều lỗi, không phải bộ nhớ bẩn; độ sạch phải là tỉ lệ lỗi **còn sót** trên mẫu ngẫu nhiên mù / Gold + KTC; khẳng định < 1 % cần ~300 quan sát độc lập | nhận ý, sửa thước đo | §7a tiêu chí thành công; ngưỡng Andy chốt |
| PL2 | Rủi ro: RR-011 lỗi tinh vi bị chuyển thành Good → Move → Good bắt buộc lý do · RR-012 khách đổi tiêu chuẩn · RR-013 mệt mỏi người xem (200–300 ảnh) | RR-012 **đã có** (§9 "trôi định nghĩa", rubric có phiên bản, `v5rN`). RR-011 **mới, đúng**: Move → Good đưa ảnh lỗi vào bộ nhớ good. RR-013 hợp lý; mốc 200–300 không nguồn | nhận RR-011, RR-013 | lý do bắt buộc khi Move → Good; theo dõi tỉ lệ Move / Uncertain theo vị trí ảnh trong đợt |
| PL3 | Hard cases tách Hard-A (người chắc, model sai — "test quan trọng nhất") / B / C | v0.2 **đã có** 3 thẻ (`label-ambiguous` · `visually-hard` · `model-hard`) — Pilot đọc sót. "Hard-A" định nghĩa bằng lỗi của model → **thiên lệch chọn** (model định nghĩa tập thì chắc chắn thua trên tập đó) | **không nhận** cách chia; nhận 1 lỗ hổng | luật: ảnh Gold bị Uncertain không vào số chính nhưng **báo số lượng** |
| PL4 | Gold-Lite (~100, có sớm, **dùng chọn cấu hình**) + Gold-Final | trái §10 FID-014 và SRS-CS-003 / 004; chọn cấu hình đã có `train_dev` (`dev-select`) | **không nhận** | — |
| PL5 | Báo cáo sức khoẻ detector: số cờ / Move / precision theo từng model | v0.2 có tỉ lệ Move theo tầng, chưa theo model. Số ví dụ (120 / 41 / 34 %…) là minh hoạ Pilot tự đặt, tự mâu thuẫn với top-q % cố định; PatchCore chỉ vòng 2; precision đơn lẻ chưa đủ | nhận, sửa | theo từng model: số cờ · Move · precision · **recall ước lượng từ mẫu ngẫu nhiên mù** + KTC |
| PL6 | Thêm "Silver set" (xem 1 lần, train được, không chấm cuối) | **đã có** = tập đã kiểm (`audit-train`) | không nhận tập mới | §1: ghi "≈ Silver" cho người đọc |
| PL7 | Câu triết lý: không sửa nhãn để làm đẹp AUROC; mục tiêu là dữ liệu tin cậy, Gold, bộ nhớ good sạch, ca biên thật | §0 có ý, chưa nói thẳng | nhận | 1 câu đầu §0 |

#### GPT vòng 3 (11 mục)
| # | Ý GPT | Claude kiểm | Đánh giá | Vào v0.3 |
|---|---|---|---|---|
| GT1 | Gold phải tránh 4 dạng nhiễm (train · hiệu chỉnh · chọn · người); **nhóm Gold không giao nhóm `heldout_good`** hiệu chỉnh ngưỡng FID-012, giao nhau → dừng, chia lại có truy vết | v0.2 **thiếu** kiểm với `heldout_good` (V0: 58 ảnh) | **đúng, quan trọng** | §2 / §5 + assert trong code |
| GT2 | **§5 tự mâu thuẫn**: "không lấy Gold từ hàng model" nhưng phân tầng theo tầng ưu tiên (điểm model) + ca biên (biết sau khi xem). Thiết kế A (chỉ biến biết trước) / B (theo điểm + trọng số); GPT chọn A | đúng — Claude sót ở v0.2 | **đúng, quan trọng** | **Thiết kế A** — đã thành **QĐ 45** (#818) |
| GT3 | Cỡ mẫu tính theo **nhóm**; mốc 59 / 100 / 300 ảnh giả định ảnh độc lập; chọn nhóm trước, quy định số ảnh mỗi nhóm; KTC theo thiết kế cụm; không suy rộng sang `hold` | đúng; V0: 84 nhóm lỗi → 10–15 % = 8–13 nhóm | **đúng** | Claude thêm: nhóm anomaly **không nằm trong bộ nhớ good** → có thể tách tỉ lệ nhóm lỗi cao hơn (đề xuất 20–25 %, Andy chốt); **giới hạn ảnh / nhóm**; KTC bootstrap theo nhóm |
| GT4 | Gold 1 người = "xác nhận bởi một người duyệt", κ nội-người đo nhất quán, không đo độ đúng; ảnh chưa phân xử báo riêng | đúng; trùng PL3 (Gold-Uncertain) | đúng | §4 / §5 + mọi báo cáo |
| GT5 | "2–3 model độc lập" dễ hiểu quá mức; ghi artefact (checkpoint, preprocessing, commit, hash); không xếp hạng model khi thiết lập khác nhau | đúng (V0 EXP-031 ô cáp) | đúng | bỏ chữ "độc lập" → "khác cơ chế"; ghi artefact từng model |
| GT6 | OOF: ghi truy vết fold; **AnomalyCLIP zero-shot không cần OOF** (không học từ LineVue), vẫn khoá checkpoint / tiền xử lý | đúng, đơn giản hơn | đúng | §3 |
| GT7 | Thứ hạng gộp = `priority_rank`, không phải xác suất; khoá q trước đợt; ghi kích thước hợp các hàng (q 10 % × 2–3 model ≠ 10 % tổng) | đúng | đúng | §3 |
| GT8 | Bảng 4 loại báo cáo (nhãn gốc `train_dev` · nhãn audit trên tập đã xem · Gold · `hold`) + được / không được dùng chọn cấu hình; artefact mới không ghi đè | rõ hơn "2 estimand" của v0.2 | đúng | §7 thay bằng bảng |
| GT9 | `hold` = **benchmark theo nhãn khách**, không phải ground truth đã xác minh; không mở `hold` vì số thấp; audit `hold` sau này cần protocol riêng | đúng; khớp #778 | **đúng, quan trọng cho báo cáo James** | §7 / §8 cách gọi |
| GT10 | Kiểm quyền theo vai trò ở cấp đầu vào + nhật ký mọi lần đọc / xuất / cache; lệch → dừng | khớp CA-021, F5 (§2e) | đúng | §2 / §10 + test `label_audit.py` |
| GT11 | DQ-001 hiện tại hiểu được là "mọi ảnh phải được kiểm" → viết lại 7 điều | đúng; từng điều phải truy về `source/` | đúng | §11 (dùng bản GPT, Claude đối chiếu nguồn) |
| GT12 | Đợt 0 làm khi rubric chưa khoá → không gộp vào Gold | đúng | đúng | §2 |
| GT13 | Dừng: báo riêng yield nhãn sai / yield ca biên / Uncertain; dừng vì ngân sách ≠ kết luận sạch | đúng; thay SC-2 của Pilot | đúng | §6 |
| GT14 | Thứ tự 6 câu §12: Gold (mục tiêu thống kê) → ngân sách → rubric (Claude soạn) → CVAT → q → DQ-001 | hợp lý | đúng | bảng §12 bên dưới |
| — | "Gold chỉ từ `train_fit` có thể thiếu đại diện" | Andy đã chọn nguồn (b) — QĐ 43 | ghi giới hạn, không đổi | §5 giới hạn |

#### Grok vòng 2 (rủi ro + 6 câu §12)
| # | Ý Grok | Claude kiểm | Đánh giá | Vào v0.3 |
|---|---|---|---|---|
| GK1 | Kích thước Gold mơ hồ (nhóm hay ảnh) — rủi ro cao; ghi rõ "lấy cả nhóm" hay "mẫu ảnh trong nhóm" | trùng GT3; V0 có nhóm 79 ảnh → lấy cả nhóm không được | đúng | chọn nhóm → giới hạn ảnh / nhóm |
| GK2 | **Rubric chưa khoá = rủi ro rất cao**; là bước số 0, không mở đợt 0 khi chưa có rubric v1.0 | đúng; ghép với GT12: rubric **v1.0 nháp** trước đợt 0 → đợt 0 thử → **khoá v1.1** trước đợt 1 và trước Gold | đúng | §2 / §8 bước 0 |
| GK3 | Ghi cách tính xác suất chọn của mẫu ngẫu nhiên | **đã có** (§4 GPT T4) | xác nhận | — |
| GK4 | Chỉ 1 người xem → ghi giới hạn trong mọi báo cáo | trùng GT4 | đúng | — |
| GK5 | Queue-selection: nhấn mạnh hơn trong báo cáo | đã có; GT8 làm rõ hơn | xác nhận | — |
| GK6 | Kiểm soát chất lượng người: **Uncertain > 25 % → dừng xem lại rubric**; theo dõi thời gian / ảnh | mới, rẻ, có ích; 25 % **tự đặt** | nhận, ngưỡng Andy chốt | §4 |
| GK7 | §12-1 q 10 %, tăng 15 % ở vòng 2 nếu yield thấp | trái GT7 "khoá q trước đợt"; tăng q sau khi thấy yield = chỉnh theo kết quả | nhận 10 %; **không nhận** tăng sau | — |
| GK8 | §12-2 đợt 50; ngân sách đợt 0 30–40 phút, đợt chính 60–75 phút, **tổng 4–5 giờ** | số tự đặt, không nguồn. Hệ quả cần thấy: theo chính nhịp Grok (50 ảnh / 60–75 phút ≈ 1,2–1,5 phút / ảnh), 4–5 giờ ≈ 160–250 ảnh gồm cả Gold → chỉ xem ~10–16 % trong ~1.580 ảnh | gợi ý | ngân sách lấy từ thời gian thật của đợt 0 (GPT GT14) |
| GK9 | §12-3 Gold 12–15 % nhóm + 90–120 ảnh | không xét cụm (V0: 12–15 % = 10–13 nhóm lỗi); 90–120 ảnh không có cơ sở thống kê theo nhóm | **không nhận nguyên** | theo GT3 |
| GK10 | §12-4 CVAT (cần polygon) | khớp | đúng | — |
| GK11 | §12-5 thêm DQ-001 vào SRS | đúng hướng, nhưng **không thấy lỗi câu chữ** GPT nêu | nhận theo bản GPT | — |
| GK12 | §12-6 Claude soạn rubric nháp → Andy sửa / khoá | trùng GPT | đúng | — |
| — | Kết luận: đủ chất lượng để APPROVED sau 6 câu + rubric; điểm 8,5 / 10 | **lạc quan**: bỏ sót cả 3 lỗi thật GPT tìm ra (§5 mâu thuẫn, `heldout_good`, cỡ mẫu cụm); không có nguồn ngoài nào | — | — |

#### 2g. Tổng hợp vòng FID-014 v0.2 (Claude)
**Xếp hạng:** **GPT** (3 lỗi thật: §5 mâu thuẫn, Gold ∩ `heldout_good`, cỡ mẫu theo cụm; cách gọi `hold`; DQ-001) > **Grok** (trả lời cụ thể 6 câu §12; rubric bước 0; trần Uncertain; nhưng bỏ sót lỗi và số tự đặt) ≈ **Pilot** (Move → Good có lý do, báo cáo theo detector; 1 thước đo sai, 1 đề xuất trái luật, đọc sót 3 thẻ khó). Phán quyết chặt nhất (GPT) được theo: **giữ DRAFT, sửa v0.3 rồi xin APPROVED.**

**Bổ sung từ trao đổi Andy (#813–#817 → QĐ 45):** Gold 3 giai đoạn (nhóm dự trữ → Gold nháp → Gold v1); "tự động" = code rút ngẫu nhiên, không do model chọn; gán Gold không dùng nháp model; 5 hàng rào rò rỉ, trong đó **mới**: loại nhóm có ảnh đã lộ ở thí nghiệm trước (hình báo cáo, `p0s_review.csv`, ảnh Andy khoanh, `heldout_good`) **trước khi rút**.

**Danh sách sửa FID-014 v0.2 → v0.3 (V1–V12):**
| # | Sửa | Mục | Nguồn |
|---|---|---|---|
| V1 | Gold **Thiết kế A** + 3 giai đoạn + thuật ngữ (nhóm dự trữ / Gold nháp / Gold v1; tách "Gold mask Hydro") | §1, §5 | QĐ 45, GT2 |
| V2 | Hàng rào: Gold ∩ (`heldout_good` ∪ bộ nhớ mọi fold ∪ ảnh đã lộ) = ∅ trước khi rút; giao → dừng | §2, §5 | GT1, QĐ 45 |
| V3 | Cỡ Gold theo **nhóm**: tách tỉ lệ nhóm lỗi riêng (đề xuất 20–25 %) và nhóm good; giới hạn ảnh / nhóm; KTC bootstrap theo nhóm; bỏ mốc ảnh độc lập; ghi giới hạn đại diện | §5 | GT3, GK1, GK9 |
| V4 | Gold 1 người duyệt: ghi giới hạn; Gold-Uncertain không vào số chính, **báo số lượng**; đề xuất James / khách đối chiếu mẫu nhỏ | §4, §5 | GT4, PL3, QĐ 45 |
| V5 | Rubric v1.0 nháp (Claude soạn, ảnh ví dụ ngoài nhóm Gold) → đợt 0 → khoá v1.1 trước đợt 1 và Gold; đợt 0 không vào Gold | §2, §8 | GK2, GT12, QĐ 45 |
| V6 | Người xem: lý do bắt buộc khi **Move → Good**; trần Uncertain (đề xuất 25 %) → dừng xem rubric; theo dõi thời gian / ảnh và tỉ lệ Move theo vị trí trong đợt | §4 | PL2, GK6 |
| V7 | Quét: "khác cơ chế" thay "độc lập"; artefact từng model; AnomalyCLIP không OOF; `priority_rank`; q khoá trước đợt; ghi kích thước hợp | §3 | GT5–GT7 |
| V8 | Báo cáo: bảng 4 loại (được / không được chọn cấu hình); `hold` = benchmark theo nhãn khách; theo từng detector (precision + recall ước lượng) | §7 | GT8, GT9, PL5 |
| V9 | Tiêu chí thành công / dừng: yield nhãn sai · yield ca biên · Uncertain riêng, KTC; độ sạch = tỉ lệ lỗi **còn sót**; dừng vì ngân sách ≠ kết luận sạch; ngưỡng Andy chốt | §6, §7a | PL1, GT13 |
| V10 | Kiểm quyền theo vai trò + nhật ký trong `label_audit.py` (test) | §2, §10 | GT10 |
| V11 | DQ-001 viết lại (bản GPT, truy nguồn từng điều) | §11 | GT11 |
| V12 | Câu triết lý đầu §0 | §0 | PL7 |

**6 câu §12 — 3 nguồn + Claude đề xuất (Andy chốt):**
| Câu | Pilot | GPT | Grok | Claude đề xuất |
|---|---|---|---|---|
| 1 q | — | thử 10 %, ghi kích thước hợp | 10 % (tăng 15 % vòng 2) | **10 %, khoá trước đợt**, không tăng theo kết quả |
| 2 đợt / ngân sách | đợt 50 (RR-013) | đợt 0 ~50 làm mốc, ngân sách từ thời gian thật | 50; 30–40 phút / 60–75 phút / tổng 4–5 giờ | **đợt 50; ngân sách chốt sau đợt 0** |
| 3 Gold | — | chốt mục tiêu thống kê trước, tính theo nhóm | 12–15 % nhóm, 90–120 ảnh | **nhóm lỗi 20–25 %, nhóm good 10–15 %, giới hạn ảnh / nhóm** |
| 4 công cụ | — | CVAT nếu ghi quyết định + truy vết | CVAT | **CVAT** |
| 5 DQ-001 | — | thêm sau khi sửa câu chữ | thêm | **thêm bản sửa (V11)** |
| 6 rubric | — | Claude nháp, Andy xác nhận | Claude nháp, Andy chốt | **Claude nháp, Andy chốt** |

## 3. Kết luận + việc (chờ Andy)
- Sau tư vấn: Claude viết **FID-014 DRAFT** (quét kiểm nhãn + Gold + tập ca biên) theo các ý Andy chọn → Andy duyệt.
- Ghi chú cho FID-014: SRS-CS-003 "Gold không bao giờ train" → tách **tập đã kiểm** (train) khỏi **Gold** (chỉ chấm).

## 4. Không nhận — vì sao
(điền sau khi có trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.8 | 2026-10-18 | Andy #811 / #812 / #819 (SES-20261018-01): §2f vòng phản biện FID-014 v0.2 — Pilot r2 (7 ý), GPT r3 (14 ý), Grok r2 (12 ý), kiểm số V0 (84 nhóm lỗi / 405 nhóm good, `heldout_good` 58 ảnh, DINOv2 ô cáp 0,746); §2g tổng hợp: GPT > Grok ≈ Pilot, giữ DRAFT, 12 sửa V1–V12 cho v0.3, bảng 6 câu §12; QĐ 45 (Gold 3 giai đoạn, Thiết kế A, hàng rào rò rỉ) |
| v0.7 | 2026-10-18 | Andy #806: §2e GPT rà FID-012 v1.2 (7 ý guardrail → v1.3) + 4 điểm Claude |
| v0.6 | 2026-10-18 | Andy #801: §2b GPT (20 ý — sâu nhất, nguồn cụ thể: Gold độc lập + bảng nhóm → vai trò, rubric khách, pilot ngẫu nhiên trước, P0b độc lập hàng, 3 loại khó) + §2d tổng hợp 3 nguồn, 15 sửa S1–S15 cho FID-014 v0.2 + vấn đề mở nguồn Gold |
| v0.5 | 2026-10-18 | Andy #800: §2b Grok (16 ý: mới đúng — khoá quy tắc Gold trước, tối đa 2 vòng, thiên lệch theo thứ tự, mẫu mù 15 %; sai một phần — cỡ mẫu 150–250, loại lượt 1 nhãn, hold 20–30 ảnh) + §2c tổng hợp Pilot + Grok |
| v0.4 | 2026-10-18 | Andy #799: §2b đối chiếu Pilot (17 ý: 3 thiếu thật — đồng thuận người xem, dừng định lượng, cỡ mẫu; 1 mâu thuẫn nội tại; 1 lạc quan) |
| v0.3 | 2026-10-18 | Andy #798 "đã bổ sung tất cả những báo cáo trên và nhận định ý kiến của claude chưa? hỏi gì? muốn gì": §1 viết lại — §1.0 muốn gì (3 sản phẩm), §1.2 hiện trạng + bảng detector + pipeline trưởng dự án, §1.3 thiết kế FID-014 v0.1, §1.4 nhận định Claude, §1.5 hai hướng (QĐ 42), §1.6 10 câu (+ Hướng 2, chọn tạm cấu hình), §1.7 cách trả lời |
| v0.2 | 2026-10-18 | Andy #785 "phần 2. cons 30. tạm lưu lại những trao đổi ở trên": §2a bảng trao đổi nội bộ #772–#784 |
| v0.1 | 2026-10-18 | Request — Andy #782 / #783 (nêu hiện trạng + việc mới chỉ bổ sung, không xung đột); số V0 từ manifest v4, EXP-030 / 031 / 032 |
