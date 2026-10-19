# LVL-CONS-032 — Kế hoạch chạy bước 0–3 của kiểm nhãn Good / Anomaly: khoá vai trò nhóm, nhóm dự trữ Gold, rubric, đợt 0 ngẫu nhiên mù (hiện / ẩn nhãn gốc), chấm điểm niêm phong — xin phản biện trước khi duyệt
ID: LVL-CONS-032 | Version: v0.5 | Status: DRAFT | Date: 2026-10-18
Liên quan: [LVL-EXP-033 README](../../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/README.md) v0.2 DRAFT · [rubric](../../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/rubric_v1.0.md) v1.0 DRAFT · [LVL-FID-014](../../features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v1.0 APPROVED · [LVL-CONS-030](LVL-CONS-030_20261018_KIEM_NHAN_GOLD_CA_BIEN_REQUEST.md) v0.8 (2 vòng phản biện thiết kế) · cấu trúc theo [LVL-CONS-031](LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md)
Nguồn được hỏi: (Andy gửi) Pilot · Grok · GPT — nguyên văn lưu ở `LVL-CONS-032/` (không sửa)

<!-- Andy #877 "cho agent viết tôi consultation request experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/README.md".
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ — người chưa biết dự án vẫn hiểu; chỉ số tổng hợp; không ảnh; không tên tệp, không mã nội bộ).
     Phạm vi hỏi: CÁCH EXP-033 v0.2 hiện thực bước 0–3 của FID-014 v1.0 + rubric v1.0 — KHÔNG hỏi lại thiết kế FID-014 (đã APPROVED sau 2 vòng CONS-030).
     Dữ liệu LineVue: chỉ số tổng hợp (QĐ 36 cho phép gửi AI ngoài). Gửi kèm (tuỳ chọn): không. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi muốn gì từ bạn (3 sản phẩm)
1. **Phản biện kế hoạch chạy** §1.4 (bước 0–3) và **rubric gán nhãn** §1.5: chỗ nào **sai / thiếu / thừa / rủi ro**, sửa thế nào.
2. **Trả lời 12 câu ở §1.7**, mỗi câu có **nguồn kiểm được** (bài báo / repo / tài liệu, năm, link) và **mức chắc chắn**; ghi rõ chỗ nào là ý kiến.
3. **Khuyến nghị cuối** (1 đoạn): duyệt để chạy, hay phải sửa gì trước; thứ tự làm.
Không cần code. **Không** đề xuất thiết kế lại các nguyên tắc ở §1.3 (đã duyệt sau 2 vòng phản biện) — chỉ phản biện **cách hiện thực** chúng. Không đề xuất dùng hay nhìn vào tập đánh giá đã khoá.

### 1.1 Bài toán
- Hệ thống gán nhãn bán tự động cho **ảnh kiểm tra cáp điện công nghiệp** (ảnh trích từ video, nhiều "lượt quay"). Khách chỉ đưa **2 thư mục: good / anomaly** (nhãn cấp ảnh), **không có văn bản định nghĩa lỗi**, không có vị trí lỗi.
- Thực tế thường gặp ở dữ liệu công nghiệp: **ảnh bị lẫn giữa 2 thư mục mà khách không biết**; nhiều lỗi **rất tinh vi** (vết mảnh, sước nhẹ).
- Mục tiêu bước này: **kiểm nhãn** phần dữ liệu huấn luyện (tìm ảnh nằm sai thư mục, để bộ nhớ ảnh good của detector sạch hơn) và **tạo Gold** — tập nhãn do người gán theo mẫu ngẫu nhiên, **không bao giờ dùng để train**, chỉ để chấm mọi model.
- Ràng buộc: **1 GPU 6 GB**, model chạy tại máy · **chỉ 1 người duyệt** (chủ dự án), **không phải chuyên gia** về cáp; trưởng dự án **không kiểm tra** nhãn · có **2 tập đánh giá được bảo vệ** (một tập giữ riêng + một lượt quay làm "đề thi" khoá) — **không bao giờ được quét, xem hay sửa**; code từ chối mọi thao tác vào đó.

### 1.2 Hiện trạng (đã làm, không đổi)
- **Dữ liệu:** 2.230 ảnh, chia theo **nhóm vật lý** (nhóm = các ảnh gần như trùng nhau / cùng một đoạn cáp, gộp theo hash ảnh, để không rò giữa các tập): phần **train-fit** 1.283 ảnh (586 good / 697 anomaly, 17 lượt) · phần **train-dev** 296 ảnh (139 / 157, 14 lượt; dùng chọn cấu hình) · **tập giữ riêng** 424 ảnh (chưa model nào chấm) · **đề thi** 226 ảnh (khoá). Train-fit có **84 nhóm anomaly** (trung vị 4,5 ảnh / nhóm, có nhóm 79 ảnh) và **405 nhóm good** (trung vị 1 ảnh / nhóm).
- **Nhãn gắn với lượt:** chỉ biết "ảnh thuộc lượt nào" (không nhìn ảnh) đã cho AUROC gộp **0,843** → chỉ số chính = **AUROC trong lượt** (chỉ so ảnh lỗi với ảnh good cùng lượt). Trên train-dev chỉ **5 / 14 lượt** có đủ 2 nhãn → khoảng tin cậy (KTC) rộng.
- **Detector đã đo (train-dev, AUROC trong lượt, KTC 95 %):** DINOv2-small patch kNN cả khung **0,845** (0,78–0,96) · PatchCore WRN50 ô cáp **0,778** (0,70–0,89) · AnomalyCLIP zero-shot ô cáp **0,757** (0,66–0,87) · DINOv2-small ô cáp 0,746 · Qwen3-VL vision encoder + kNN **0,612–0,721** (tuỳ cách cắt). Các số đo trên đầu vào khác nhau → không dùng để xếp hạng model.
- **Thử khô (không mở ảnh) trên bảng vai trò:** **819 nhóm vật lý trên toàn bộ 2.230 ảnh** (gồm cả tập giữ riêng và đề thi — chỉ đếm, không mở); nhóm dùng hiệu chỉnh ngưỡng của pipeline khác: **58 nhóm** (chứa 58 ảnh good giữ riêng cho ngưỡng). **4 / 819 nhóm** chứa cả ảnh good lẫn anomaly (3 nhóm ở train-fit, 1 ở tập giữ riêng — không đọc): ban đầu giải thích là **do cách gộp hash** (gộp thừa ảnh gần trùng khác nhãn) — làm phép chia chặt hơn, không gây rò, **chưa phải bằng chứng sai nhãn**. Sau đó chủ dự án xem hình và **thấy 1 ảnh good có vết lỗi** (theo mắt chủ dự án, không phải chuyên gia; và 1 ảnh anomaly chỉ có "sước rất nhẹ") → ủng hộ giả thuyết nhãn bị lẫn, **chưa đo tỉ lệ**.
- **Thiết kế** (§1.3) đã qua **2 vòng phản biện** với 3 AI tư vấn và được duyệt; code phần khoá vai trò / rút Gold / chặn tập khoá đã có, có test. Kế hoạch chạy §1.4 và rubric §1.5 **chưa duyệt** — là đối tượng hỏi lần này.

### 1.3 Nguyên tắc đã duyệt (bối cảnh — KHÔNG phản biện lại)
1. **Máy xếp hàng, người quyết:** 2–3 detector **khác cơ chế** chỉ xếp thứ tự ảnh cần xem; **không tự đổi nhãn**; đồng thuận model không phải chân lý.
2. **Người xem không thấy** điểm, cờ, tầng ưu tiên, nháp của model; thứ tự trong đợt **xáo trộn**. Quyết định: **Giữ nhãn gốc / Chuyển (→ Good / → Anomaly) / Uncertain**; Uncertain và Chuyển → Good **bắt buộc lý do**; Uncertain giữ nhãn gốc. Ảnh anomaly → khoanh vết (polygon).
3. **Nhãn gốc không bao giờ sửa**; quyết định người lưu riêng, có phiên bản, chỉ cộng thêm.
4. **Vai trò theo nhóm** khoá trước khi ai xem ảnh: kiểm-train · Gold · dev-chọn-cấu-hình · hiệu-chỉnh-ngưỡng · khoá. Cả nhóm cùng vai trò.
5. **Gold 3 giai đoạn:** (a) **nhóm dự trữ** — code rút ngẫu nhiên theo nhóm, phân tầng **chỉ bằng biến biết trước** (lượt × nhãn gốc), **trước khi ai xem**, không dùng điểm model · (b) **Gold nháp** — người gán **mù** (không thấy nhãn gốc) theo rubric **đã khoá** · (c) **Gold v1** — tự xem lại 15 % sau ≥ 1 ngày + phân xử → đóng băng (hash). Nhóm có ảnh **đã bị người xem** trước đó ("ảnh đã lộ") **không vào quần thể Gold**. Cỡ tính theo **nhóm**, KTC bootstrap theo nhóm.
6. **Đợt 0** = pilot ~50 ảnh ngẫu nhiên mù, rubric chưa khoá → **không vào Gold**; dùng để khoá rubric, chốt ngân sách giờ công, cách hiển thị.
7. Detector có bộ nhớ ảnh good chấm **out-of-fold (OOF) theo nhóm**: bộ nhớ không chứa nhóm của ảnh đang chấm; nhóm Gold / hiệu chỉnh không bao giờ vào bộ nhớ. Mỗi model đánh dấu top **10 %** (khoá trước, không tăng theo kết quả).
8. **Tối đa 2 vòng quét**; dừng theo ngân sách hoặc khi hàng ưu tiên ≈ ngẫu nhiên (dừng vì ngân sách ≠ dữ liệu đã sạch). Báo riêng 3 tỉ lệ (nhãn sai · ca biên · Uncertain) có KTC; **trần Uncertain đề xuất 25 % / đợt** → dừng xem lại rubric.
9. **4 loại báo cáo tách tên**: nhãn khách trên train-dev · nhãn đã kiểm trên ảnh đã xem · Gold v1 · tập giữ riêng theo nhãn khách (benchmark, không phải ground truth).

### 1.4 Kế hoạch chạy bước 0–3 (đối tượng phản biện)
**Bước 1a — khoá vai trò nhóm.** Mỗi nhóm vật lý của train-fit + train-dev nhận 1 vai trò (bảng ở §1.3 mục 4); tập khoá bị từ chối trong code. 4 nhóm lẫn nhãn xếp **phía anomaly** + gắn cờ "lẫn nhãn". Bảng vai trò ghi + hash, không ghi đè được, **trước khi xem ảnh nào**.

**Bước 1b — danh sách ảnh đã lộ** (ảnh train-fit đã được người / báo cáo xem → nhóm của nó ngoài quần thể Gold). Quét 4 nguồn, ghi số ảnh / nhóm bị loại theo từng nguồn:
1. mã ảnh xuất hiện trong mọi tài liệu văn bản của dự án (báo cáo, mô tả thí nghiệm);
2. tên tệp trong mọi thư mục hình có chứa mã ảnh / mã khung;
3. các danh sách xem tay đã có (ảnh đã duyệt ở thí nghiệm trước, nhóm lẫn nhãn, danh sách good nghi lỗi, ảnh chủ dự án đã khoanh);
4. ảnh ví dụ trong rubric (V0: 9 ảnh, đều ngoài quần thể Gold).
**Không tính** tệp điểm model (máy xem, không phải người). **Giới hạn đã biết:** hình ghép không ghi mã ảnh ở đâu thì **không bắt được** → chủ dự án bổ sung tay theo trí nhớ.

**Bước 1c — rút nhóm dự trữ Gold.** Quần thể = nhóm train-fit trừ nhóm hiệu chỉnh và nhóm đã lộ. Rút ngẫu nhiên theo nhóm, phân tầng lượt × nhãn gốc, **seed cố định**. Tỉ lệ đề xuất: **25 % nhóm anomaly** (nhóm anomaly không thuộc bộ nhớ good → lấy cận trên khoảng đã duyệt 20–25 %) · **10 % nhóm good** (giữ bộ nhớ good; khoảng đã duyệt 10–15 %). Tối đa **5 ảnh / nhóm**, rút ngẫu nhiên trong nhóm. Thử khô (chưa trừ ảnh đã lộ): 25 % / 15 % → 21 nhóm anomaly (67 ảnh) + 52 nhóm good (65 ảnh); 20 % / 10 % → 17 (53 ảnh) + 34 (44 ảnh). Kiểm: Gold ∩ (bộ nhớ good mọi fold ∪ hiệu chỉnh ∪ đã lộ ∪ dev) = ∅, có giao → **dừng**.

**Bước 0 — rubric** (§1.5): bản nháp → chủ dự án sửa **trước** đợt 0; ảnh ví dụ chỉ từ nhóm kiểm-train / dev.

**Bước 2 — đợt 0 (người xem).**
- **50 ảnh** (đề xuất) rút **ngẫu nhiên phân tầng** (lượt × nhãn gốc) từ nhóm kiểm-train + dev, **không theo điểm model**, seed riêng, ghi xác suất chọn.
- **Phép thử nhãn gốc:** chia ngẫu nhiên **25 ảnh hiện / 25 ảnh ẩn** nhãn gốc. Ảnh ẩn: người tự chọn Good / Anomaly / Uncertain, máy suy ra Giữ / Chuyển. Mục đích: quyết định từ đợt 1 có hiện nhãn gốc cho hàng ảnh nghi hay không (hiện → nhanh hơn nhưng có thể neo theo nhãn gốc).
- Công cụ **CVAT**: ảnh gốc + dải cáp phóng to; không hiện điểm / cờ / nháp; thứ tự xáo trộn; ghi quyết định + lý do + thẻ + polygon.
- Đo: **giây / ảnh** (log CVAT) · tỉ lệ Chuyển / Uncertain (+ lý do) / "khó nhìn" (KTC Wilson) · tỉ lệ nhãn sai nền ước trên mẫu ngẫu nhiên · số câu rubric bị chạm · **chênh hiện − ẩn** (thời gian / ảnh, tỉ lệ Chuyển) có KTC.
- Sau đợt 0: sửa rubric → **khoá**; chốt ngân sách giờ công, cách hiển thị hàng nghi, trần Uncertain, ngưỡng dừng.

**Bước 3 — chấm điểm xếp hàng (GPU, niêm phong).**
- **DINOv2-small** patch kNN cả khung (nền đã tô) — **OOF theo nhóm, K = 5 fold** cố định theo nhóm (và lượt); bộ nhớ good của fold không chứa nhóm đang chấm, không chứa nhóm Gold / hiệu chỉnh; fold thiếu ảnh good tham chiếu → "không có điểm" (không lùi về chấm in-sample).
- **AnomalyCLIP** zero-shot trên ô cáp 518 px — không học từ dữ liệu khách → không cần OOF; khoá checkpoint + tiền xử lý.
- Lưu điểm gốc + **phân vị trong lượt** (lượt có đủ 2 nhãn) + thứ hạng, kèm hash; **niêm phong — không mở, không tạo hàng ưu tiên cho tới khi đợt 0 xong** (để người xem đợt 0 không bị ảnh hưởng). Top 10 % mỗi model áp từ đợt 1. Trước khi chạy dài: thử khô GPU vài ảnh, ghi dần để chạy tiếp được.

**Tiêu chí (khoá trước khi chạy):**
| Mã | Chỉ số | Ngưỡng |
|---|---|---|
| C0 hợp lệ | bảng vai trò khoá + hash trước khi xem; **0** thao tác vào tập khoá (chặn + nhật ký); kiểm giao nhau qua; nhãn gốc không đổi | bắt buộc |
| C1 đợt 0 đủ | 50 ảnh có quyết định; mỗi Uncertain có lý do; mỗi Anomaly có polygon | bắt buộc |
| C2 phép thử nhãn gốc | chênh thời gian / ảnh + tỉ lệ Chuyển (hiện − ẩn), KTC | mô tả → chủ dự án quyết |
| C3 điểm niêm phong | DINOv2 OOF + AnomalyCLIP cho mọi ảnh kiểm-train + dev (hoặc "không có điểm" có lý do); hash | bắt buộc |

### 1.5 Rubric nháp (đối tượng phản biện)
- **Giới hạn:** khách **không có định nghĩa lỗi**; rubric = cách hiểu của chủ dự án (không chuyên gia) rút từ ảnh đã xem; mọi quyết định ghi "rubric v1.x, 1 người duyệt"; không dùng để khẳng định "đúng tiêu chuẩn khách".
- **Phạm vi nhìn:** **chỉ dây cáp**; bỏ qua kẹp, thanh đỡ, bánh xe, ống thép, nền. Vết ngoài cáp không làm ảnh thành Anomaly. Ảnh quá mờ / tối / che dải cáp → Uncertain ("mờ").
- **3 quyết định:** **Anomaly** = vết rõ trên cáp khác hẳn phần xung quanh (sợi đứt / tưa / lệch / hở khe, vệt sẫm hoặc sáng bất thường dọc sợi, vật lạ bám, biến dạng bẹp / xoắn lạ) · **Good** = cáp đều, sợi xoắn liên tục, độ sáng đều; khác biệt chỉ do ánh sáng / bóng / mờ chuyển động · **Uncertain** = không quyết được theo rubric, bắt buộc lý do.
- **Vùng biên (chưa có tiêu chuẩn khách):**
  | Trường hợp | Xử lý tạm | Câu hỏi gửi khách |
  |---|---|---|
  | Sước **rất nhẹ**, không hỏng sợi (khách gắn anomaly) | Uncertain "chưa rõ tiêu chuẩn" + thẻ "khó nhìn" | Sước nhẹ không ảnh hưởng chất lượng có tính là lỗi? |
  | **Bẩn / vết nhẹ** trên ảnh good | Uncertain "chưa rõ tiêu chuẩn" + "khó nhìn" | Bẩn nhẹ / vết nhẹ: good hay anomaly? |
  | **Ố / đổi màu kim loại** (thấy nhiều ở ảnh good của đề thi — không xem lại) | Uncertain "chưa rõ tiêu chuẩn" | Ố màu / oxy hoá bề mặt có phải lỗi? |
  | **Ảnh good có vết rõ như lỗi** | vết rõ theo định nghĩa → Chuyển → Anomaly (khoanh); mức như sước nhẹ → Uncertain | — (đúng loại lẫn nhãn cần tìm) |
  | Lỗi chỉ thấy ở **một đoạn** khung | xét cả ảnh: có vết ở bất kỳ đoạn cáp nào → Anomaly | Nhãn anomaly gắn theo khung hay theo đoạn? |
- **Lý do Uncertain (chọn đúng 1):** mờ · chưa rõ tiêu chuẩn · quá nhỏ · bất đồng (khi xem lại / phân xử). **Thẻ phụ:** "khó nhìn" (lỗi tinh vi thật hoặc biến thể hợp lệ của good) · "mơ hồ theo rubric"; kèm 1 câu mô tả khác biệt.
- **Sau đợt 0:** xem các ca Uncertain / khó → sửa định nghĩa + vùng biên → khoá; câu hỏi nào khách trả lời → đổi cách xử lý theo trả lời, ghi nguồn.

### 1.6 Lo ngại của chúng tôi (để bạn phản biện)
- **Đợt 0 nhỏ:** 50 ảnh chia 25 / 25 có lẽ **quá ít** để thấy chênh hiện − ẩn về tỉ lệ Chuyển (nếu tỉ lệ nhãn sai chỉ vài %, mỗi nửa có 0–2 ca Chuyển); chênh thời gian có thể đo được hơn. Phân tầng lượt × nhãn gốc với 17 lượt (train-fit) + 14 lượt (train-dev) mà chỉ 50 ảnh → nhiều tầng chỉ 0–1 ảnh.
- **1 người duyệt, không chuyên gia:** tự xem lại đo **nhất quán**, không đo **đúng**; mệt mỏi, học dần trong đợt; không có người thứ hai.
- **Gold phía anomaly nhỏ:** ~17–21 nhóm (≤ 5 ảnh / nhóm) → chỉ đủ kiểm sơ bộ; giới hạn 5 ảnh / nhóm với nhóm tới 79 ảnh có thể làm Gold không đại diện cho nhóm lớn (hoặc ngược lại, nhóm lớn chi phối nếu không giới hạn).
- **Danh sách ảnh đã lộ không đầy đủ:** hình ghép không ghi mã ảnh, ảnh đã xem trong phiên chat / công cụ không lưu → sót → Gold có thể chứa ảnh người đã thấy.
- **Rubric đẩy vùng biên vào Uncertain:** có thể làm tỉ lệ Uncertain vượt trần 25 % ngay đợt 0, và làm mất thông tin (Uncertain giữ nhãn gốc).
- **Thời điểm chấm điểm niêm phong:** chấm trước đợt 0 bằng bộ nhớ good **chưa kiểm** (có thể chứa ảnh lỗi lẫn) → điểm phải chấm lại sau khi sạch? Fold OOF K = 5 với nhiều lượt chỉ có 1 nhãn → nhiều ảnh "không có điểm"?
- **Nhóm lẫn nhãn / ảnh good có vết lỗi đã thấy:** đã xếp vào "đã lộ" (ngoài Gold) — có nên làm gì thêm (vd ưu tiên xem cả nhóm) mà không phá tính ngẫu nhiên?

### 1.7 Câu hỏi (trả lời từng câu, dẫn nguồn)
1. **Cỡ đợt 0 + phép thử hiện / ẩn nhãn gốc:** với 50 ảnh (25 / 25), phát hiện được chênh cỡ nào về thời gian / ảnh và tỉ lệ Chuyển? Nên tăng cỡ, chia **trong-người** (cùng ảnh hiện rồi ẩn, cách ngày) hay chỉ coi là mô tả? Có nghiên cứu về **neo theo nhãn gợi ý / nhãn có sẵn** khi gán nhãn lại (anchoring, automation bias trong annotation)?
2. **Phân tầng đợt 0:** lượt × nhãn gốc với 17 + 14 lượt và 50 ảnh → phân tầng thế nào (gộp lượt, phân bổ tỉ lệ, phân tầng ngầm) để ước tỉ lệ nhãn sai không lệch, và tính KTC thế nào khi ảnh theo cụm nhóm?
3. **Tỉ lệ Gold 25 % nhóm anomaly / 10 % nhóm good và ≤ 5 ảnh / nhóm:** hợp lý không với 84 nhóm anomaly (trung vị 4,5 ảnh, tối đa 79) và 405 nhóm good (trung vị 1)? Rút ảnh trong nhóm thế nào (đều, theo tỉ lệ cỡ nhóm, trọng số) để ước lượng cấp ảnh không lệch? Có tài liệu về **lấy mẫu cụm hai giai đoạn** cho tập đánh giá ML?
4. **Danh sách ảnh đã lộ:** cách nào bền hơn quét mã ảnh trong văn bản + tên tệp hình (vd hash ảnh khớp với điểm ảnh trong hình ghép, nhật ký truy cập ảnh của công cụ)? Có nên loại cả nhóm "gần trùng" với ảnh đã lộ (hash gần) thay vì chỉ nhóm chứa nó?
5. **Rubric khi khách chưa có định nghĩa:** cấu trúc rubric tốt cho anomaly cấp ảnh (định nghĩa + ví dụ dương / âm + vùng biên) là gì? Có tiền lệ (tiêu chuẩn kiểm tra ngoại quan, hướng dẫn annotation của dataset công nghiệp)?
6. **Hỏi khách:** 4 câu ở §1.5 nên viết lại thế nào để khách / chuyên gia trả lời được nhanh và không mơ hồ (vd gửi kèm cặp ảnh, thang mức độ, câu đóng)? Ngoài 4 câu đó còn câu nào nên hỏi?
7. **Vùng biên:** đưa vào **Uncertain** (giữ nhãn gốc) hay tạo **lớp / thẻ riêng** (vd "lỗi nhẹ", thang mức độ 0–3) để sau này khách quyết lại không cần xem lại ảnh? Ảnh hưởng tới trần Uncertain 25 %?
8. **Kiểm soát chất lượng 1 người duyệt:** ngoài tự xem lại 15 % sau ≥ 1 ngày — nên dùng gì (ảnh kiểm tra cài sẵn / ảnh lặp lại ẩn danh trong đợt, giới hạn thời gian / số ảnh mỗi phiên, theo dõi trôi theo vị trí)? Cỡ mẫu xem lại để κ nội-người có KTC dùng được?
9. **CVAT cho gán mù:** cách cấu hình để **ẩn nhãn gốc** cho một nửa ảnh, xáo thứ tự, bắt buộc lý do, và **đo giây / ảnh** tin cậy (log CVAT có đủ chính xác không, hay cần ghi thời gian riêng)? Có bẫy đã biết?
10. **OOF K = 5 theo nhóm cho bộ nhớ kNN:** chia fold theo nhóm hay theo lượt (lượt chỉ 1 nhãn, ảnh good ít ở vài lượt)? Có nên chấm lại sau khi bộ nhớ good được kiểm (đợt 1+), và tác động của ảnh lỗi lẫn trong bộ nhớ lên điểm kNN (tài liệu về "contaminated training set" trong anomaly detection)?
11. **Niêm phong điểm:** chấm trước đợt 0 rồi niêm phong có đủ không, hay nên chấm **sau** đợt 0 (để không có lý do gì mở sớm)? Cách chứng minh "không mở" (hash, nhật ký, cam kết trước)?
12. **Nhóm lẫn nhãn + ảnh good có vết lỗi đã thấy:** có nên đổi kế hoạch (vd ước tỉ lệ lẫn nhãn sớm hơn, ưu tiên xem cả nhóm lẫn nhãn ngoài đợt ngẫu nhiên) mà vẫn giữ mẫu ngẫu nhiên không lệch? Và **thứ tự** 1a → 1b → 1c → rubric → đợt 0 → chấm điểm có cần đổi (vd rubric trước khoá vai trò, chấm điểm song song đợt 0)?

### 1.8 Cách trả lời mong muốn
- Mỗi câu: trả lời ngắn → lý do → nguồn (tên bài / năm / link) → mức chắc chắn (cao / trung bình / thấp).
- Phần phản biện §1.4 / §1.5: bảng "điểm · đánh giá (đúng / sai / thiếu / thừa) · sửa".
- Kết thúc bằng **khuyến nghị cuối** (§1.0 mục 3).

## 2. Bảng đối chiếu
(điền sau khi có trả lời Pilot / Grok / GPT — nguyên văn lưu `LVL-CONS-032/`, Claude kiểm số V0 + kiểm nguồn)

### 2a. Pilot (Andy #881 — nguyên văn [pilot.md](LVL-CONS-032/pilot.md), sha256 `ffb5336595db`)
**Nhận định chung (Claude):** trả lời đủ 12 câu, đúng phạm vi (không đề xuất thiết kế lại §1.3), **không có lỗi thực tế nghiêm trọng**; nhưng **không có nguồn kiểm được nào** (yêu cầu §1.0 mục 2) → mọi ý "nghiên cứu cho thấy" / "CVAT lưu ý" = **V3 chưa kiểm**. Phần lớn là xác nhận kế hoạch; ý mới dùng được: 4. Bỏ qua phần khó nhất của 3 câu (Q3 trọng số trong nhóm, Q8 cỡ mẫu κ, Q9 cách cấu hình CVAT).

| # | Ý Pilot | Đối chiếu V0 (README v0.2 / FID-014 v1.0 / §1) | Claude đề xuất |
|---|---|---|---|
| P1 | Đợt 0 = pilot quy trình; 25 × 5 % = 1,25 ca Chuyển / nhánh → hiện / ẩn chỉ mô tả; thời gian đo được hơn | trùng lo ngại §1.6; C2 đã là "mô tả" | **nhận** — ghi rõ trong README; chưa trả lời câu "chia trong-người" |
| P2 | Không ép 31 lượt × 2 nhãn vào 50 ảnh; tầng theo nhãn gốc, lượt phân bổ tỉ lệ cỡ (PPS); KTC bootstrap theo nhóm | KTC theo nhóm đã có (§1.3 mục 5); phân tầng lượt × nhãn → nhiều tầng 0–1 ảnh | **nhận** — tầng chính = nhãn gốc, lượt = phân tầng ngầm (xếp theo lượt rồi rút hệ thống) |
| P3 | 25 % / 10 % hợp lý → "~20 nhóm anomaly, ~40 nhóm good"; giữ ≤ 5 ảnh / nhóm (lấy mẫu cụm 2 giai đoạn) | **số lệch:** thử khô V0 20 % / 10 % → 17 + **34** nhóm good, 25 % / 15 % → 21 + 52 (đã trừ nhóm hiệu chỉnh + làm tròn tầng) | nhận tỉ lệ; **bổ sung còn thiếu:** ước lượng cấp ảnh phải **có trọng số** (cỡ nhóm / số ảnh rút, theo xác suất chọn đã ghi — FID-014 SHALL 5) — Pilot không trả lời |
| P4 | Exposed = **cận dưới**; thêm perceptual hash, kiểm hash trên ảnh ghép, log CVAT / công cụ | "giới hạn đã biết" đã ghi; pHash nguyên ảnh **không khớp** ô cắt / thu nhỏ trong hình ghép (cần so khớp mẫu); log CVAT chưa có cho train-fit; không trả lời "loại cả nhóm gần trùng" | nhận chữ "cận dưới"; khớp ảnh ghép = tuỳ chọn, chỉ làm nếu rẻ |
| P5 | Rubric 4 phần: Good · Anomaly · vùng biên · thư viện ví dụ (defect library, golden samples) | rubric v1.0 đã có 3 phần đầu + 9 ảnh ví dụ; "golden samples" ≠ Gold của dự án (dễ lẫn tên) | nhận — tách mục "thư viện ví dụ" dương / âm / biên, gọi "ảnh mẫu rubric" |
| P6 | Câu hỏi khách → câu đóng + 2–3 ảnh cùng zoom | 4 câu §1.5 đang là câu mở | **nhận** — viết lại 4 câu dạng ô chọn; không đề xuất câu mới |
| P7 | Giữ 3 quyết định, thêm thẻ `minor_defect / borderline / hard_case`, không tạo lớp mới | trùng thẻ "khó nhìn" / "mơ hồ" đã có; **chưa nói** ca biên ghi Uncertain hay quyết + thẻ → không giải được trần 25 % | nhận "thẻ, không lớp"; Claude thêm: cho phép **quyết Good / Anomaly + thẻ mức độ** khi nhìn rõ vết, chỉ Uncertain khi không quyết được → giảm Uncertain (Andy quyết) |
| P8 | 5 ảnh lặp bí mật / 50 → κ nội-người; ≤ 50–100 ảnh / phiên; theo dõi trôi đầu / cuối | FID-014 đã có xem lại 15 % sau ≥ 1 ngày | **nhận một phần** — 5 cặp **không đủ** cho κ (KTC gần như cả khoảng [−1, 1]); đợt 0 rubric chưa khoá → lặp chỉ đo học dần; ảnh gần trùng trong nhóm dễ bị nhận ra. Đề xuất: lặp ẩn ~10 % **từ đợt 1**, gộp với xem lại 15 % để tính κ; giới hạn ảnh / phiên = nhận |
| P9 | CVAT có log thời gian từ phía trình duyệt, không nên là nguồn duy nhất → ghi thêm thời điểm mở / đóng ảnh | chưa kiểm tài liệu CVAT (V3); **không trả lời** cách ẩn nhãn nửa đợt, xáo thứ tự, bắt buộc lý do | nhận "đối chiếu 2 nguồn thời gian"; Claude tự kiểm tài liệu CVAT trước khi viết task (2 task tách hiện / ẩn) |
| P10 | Fold theo `physical_group`, không theo lượt; điểm niêm phong giữ, chấm lại sau khi sạch = phiên bản mới; contamination làm giảm kNN | README ghi "theo nhóm (và lượt)" — chia theo lượt sẽ bỏ ảnh good cùng lượt khỏi bộ nhớ → lệch miền | **nhận** — sửa README: fold theo nhóm, **không** theo lượt; thêm "chấm lại sau đợt 1 = phiên bản điểm mới, so với bản niêm phong"; chưa trả lời "bao nhiêu ảnh không có điểm" → Claude đếm khi thử khô |
| P11 | Chấm trước + niêm phong tốt hơn chấm sau; lưu sha256 + timestamp + commit hash + manifest | README có hash | nhận — thêm commit hash + timestamp vào manifest |
| P12 | Không đưa nhóm lẫn nhãn vào Gold; tách **mẫu kiểm ngẫu nhiên** và **mẫu điều tra có chủ đích**; thứ tự 1a → … → chấm điểm giữ nguyên | đã có trong FID-014 SHALL 4 / 7 (tách mẫu xác suất / ưu tiên / ca biên) | nhận — đặt 3 nhóm lẫn nhãn train-fit vào danh sách điều tra riêng, báo tách tên |

**4 sửa Pilot đề xuất cuối:** (1) 5 ảnh lặp → **sửa lại** theo P8 · (2) đợt 0 chỉ pilot → nhận · (3) mã lý do Uncertain U1–U5 → nhận (rubric đã có 4 lý do → đánh mã U1–U4, thêm U5 "khác + mô tả") · (4) exposed = cận dưới → nhận.

### 2b. Grok (Andy #882 — nguyên văn [grok.md](LVL-CONS-032/grok.md), sha256 `330eab2a3cf9`)
**Nhận định chung (Claude):** đúng phạm vi, đủ 12 câu, ngắn hơn Pilot; có tên nguồn ở 5 câu nhưng **không link** và một số không kiểm được. **Kiểm nguồn (V1, WebSearch 2026-10-18):** Berzak et al., *Anchoring and Agreement in Syntactic Annotations*, EMNLP 2016 (arXiv 1605.04481) — **có thật, đúng ý** (sửa nháp parser → neo, thổi phồng đánh giá) · "Bias in the Loop 2024/2025" — **không tìm thấy** đúng tên; gần nhất: *The LLM Effect* (arXiv 2410.04699, EMNLP 2024 — đồng thuận với nhãn LLM 43,9 % → 71,5 % khi hiện gợi ý) và *Just Put a Human in the Loop?* (arXiv 2507.15821) · "MIT study 2025" — mơ hồ, không kiểm được · "Kinova Aesthetic Visual Inspection" — **không tìm thấy** (Kinova là hãng robot) → coi là **bịa / sai tên** · McHugh 2012 (*Biochemia Medica* 22(3):276–282) — có thật nhưng bàn **cách hiểu κ**, **không** phải cỡ mẫu → dẫn sai mục đích · "two-stage cluster sampling", "pollution arXiv 2022–2024" — chung chung, không có bài cụ thể.

| # | Ý Grok | Đối chiếu V0 | Claude đề xuất |
|---|---|---|---|
| G1 | Đợt 0 tăng **80–100 ảnh** hoặc bỏ phép thử hiện / ẩn | 40–50 ảnh / nhánh × 5 % = 2–2,5 ca Chuyển → **vẫn không đủ lực**; chỉ tốn thêm giờ Andy | **không nhận tăng cỡ vì lý do thống kê**; giữ 50, C2 mô tả (giống P1); tăng chỉ nếu Andy muốn thêm dữ liệu thời gian |
| G2 | Gộp lượt "theo miền quay" hoặc phân bổ tỉ lệ; chấp nhận tầng 0–1 ảnh; KTC theo nhóm | không có siêu dữ liệu "miền quay" (V0: chỉ biết lượt) | nhận phần phân bổ tỉ lệ = P2 (phân tầng ngầm theo lượt) |
| G3 | 25 % / 10 % hợp lý; rút **đều** trong nhóm (không theo cỡ nhóm) + ghi xác suất chọn → ước lượng không lệch | xác suất chọn đã ghi (`gold_reserve.csv`) | nhận — rõ hơn Pilot; README thêm: ước lượng cấp ảnh dùng **trọng số nghịch xác suất** (cỡ nhóm / số ảnh rút) |
| G4 | Thêm liệt kê tay + so hash hình ghép nếu có; không loại cả nhóm gần trùng trừ khi rất gần | liệt kê tay **đã có** trong README ("chủ dự án bổ sung tay theo trí nhớ"); nhóm vật lý đã gộp dHash | không có gì mới; nhận "không loại thêm nhóm gần trùng" |
| G5 | Rubric: định nghĩa + ví dụ dương / âm + vùng biên + câu hỏi khách | rubric v1.0 đã có 4 phần này; nguồn Kinova không kiểm được | xác nhận, không sửa |
| G6 | Câu đóng + cặp ảnh + thang 0–3; **thêm câu** "anomaly gắn theo khung hay theo đoạn?" | câu đó **đã có** ở rubric §1.5 dòng 5 → Grok đọc sót | nhận câu đóng + ảnh (= P6) |
| G7 | Vùng biên → **thẻ / mức độ 0–3** ngoài Uncertain, không đẩy Uncertain vượt trần | trùng P7 + đề xuất (a) của Claude | **nhận** — đây là điểm Grok và Pilot cùng thống nhất |
| G8 | Lặp ẩn trong đợt + giới hạn ảnh / phiên + theo dõi thời gian; **κ cần ≥ 30–50 cặp** | **phát hiện quan trọng:** Gold ~97–132 ảnh → xem lại 15 % ≈ **15–20 cặp** < 30 → κ Gold v1 KTC quá rộng | **nhận** — gộp xem lại 15 % + lặp ẩn từ đợt 1 để đủ ≥ 50 cặp (hoặc tăng xem lại Gold lên ~40 %); nguồn McHugh không hỗ trợ con số → ghi "ý kiến" |
| G9 | 2 task (hiện / ẩn) hoặc attribute; xáo thứ tự; bắt buộc trường lý do; log CVAT + ghi thời gian tay | chưa kiểm CVAT có "bắt buộc thuộc tính" không (V3) | nhận 2 task tách; Claude kiểm tài liệu CVAT trước khi viết task |
| G10 | Fold theo nhóm; "không có điểm" ở lượt 1 nhãn chấp nhận, báo riêng; chấm lại sau khi sạch | **lẫn 2 khái niệm:** "không có điểm" do fold thiếu ảnh good tham chiếu, không phải do lượt 1 nhãn (lượt 1 nhãn chỉ thiếu **phân vị trong lượt**); không bắt lỗi "(và lượt)" của README | nhận "chấm lại" (= P10); sửa README như P10 |
| G11 | Chấm trước + niêm phong là đủ, an toàn hơn | = P11 | nhận |
| G12 | Giữ mẫu ngẫu nhiên; nhóm lẫn nhãn vào hàng ưu tiên riêng ngoài đợt 0; thứ tự giữ | = P12, FID-014 SHALL 4 / 7 | nhận |

### 2c. Tổng hợp Pilot + Grok (Claude — chờ GPT hoặc Andy)
- **Hai nguồn cùng ý (nhận):** đợt 0 chỉ mô tả hiện / ẩn · vùng biên = **thẻ mức độ**, không lớp mới, không đẩy hết vào Uncertain · exposed không đầy đủ (ghi giới hạn) · fold theo nhóm + chấm lại sau khi sạch (bản điểm mới) · chấm trước + niêm phong · tách mẫu ngẫu nhiên / điều tra · giữ thứ tự 1a → … → chấm điểm.
- **Bất đồng:** cỡ đợt 0 — Pilot giữ 50, Grok 80–100 → Claude: giữ 50 (tăng không giải được lực thống kê).
- **Ý mới đáng giá nhất:** cỡ mẫu κ (G8) — xem lại 15 % Gold chỉ ~15–20 cặp → **phải sửa** cách đo nhất quán.
- **Cả hai bỏ sót:** README ghi fold "theo nhóm (và lượt)" (Claude tự bắt — P10).
- **Độ tin nguồn:** Pilot 0 nguồn; Grok 1 / 6 nguồn kiểm được đúng (Berzak 2016), 1 bịa (Kinova), 1 dẫn sai mục đích (McHugh).

### 2d. GPT (Andy #883 — nguyên văn [gpt.md](LVL-CONS-032/gpt.md), sha256 `672658da38f5`)
**Nhận định chung (Claude):** trả lời **kỹ nhất** trong 3 nguồn: đủ 12 câu, đọc đúng số §1.2, tự tách "khuyến nghị phương pháp" với "bằng chứng"; trả lời đúng 3 câu Pilot bỏ (Q3 công thức trọng số, Q8 cỡ mẫu κ không có số cứng, Q9 checklist CVAT). **Kiểm nguồn (V1, WebSearch 2026-10-18):** Sim & Wright 2005, *Physical Therapy* 85(3):257–268 — có thật, có bảng cỡ mẫu κ (đúng mục đích) · Zhou, Elliott, Raghunathan, *Biometrics* 72(1) — có thật, nhưng năm **2016** (GPT ghi 2017) · Yonemura, NBSIR 76-1142 (1976) — có thật, tài liệu nền về chuẩn kiểm tra trực quan (GPT tự ghi "không phải tiêu chuẩn hiện hành") · CVAT Analytics — **đúng**: working time tính từ khoảng giữa các sự kiện (khoảng ≤ 100 s) + thời lượng `change:frame`; Analytics là tính năng **trả phí** (CVAT Online / Enterprise) → bản tự cài có thể không có trang Analytics · Qiu et al., *Latent Outlier Exposure*, ICML 2022 — Claude biết có thật (chưa tra lại) · NIST AI RMF 1.0 (2023) — có thật, chỉ là khung quản trị (GPT tự ghi rõ) · KJA 2021 crossover, Springer survey 2025 — chưa kiểm.

| # | Ý GPT | Đối chiếu V0 | Claude đề xuất |
|---|---|---|---|
| T1 | **Đợt 0 phải loại nhóm đã lộ** (mục tiêu là xem mù) | README chỉ loại nhóm đã lộ khỏi **Gold**, không khỏi **đợt 0** → Pilot / Grok bỏ sót | **nhận — lỗi thật**; `batch_00` rút từ kiểm-train + dev **trừ** nhóm đã lộ |
| T2 | Ước lượng cấp ảnh: π_ig = π_g · m_g / N_g, trọng số 1 / π_ig; không lấy trung bình không trọng số | = G3, rõ nhất | **nhận** — ghi công thức vào README §ước lượng; `gold_reserve.csv` lưu cả π_g và m_g / N_g |
| T3 | Tách 3 câu hỏi: nhãn sai · khó nhìn · chưa rõ tiêu chuẩn; không cộng thành một tỉ lệ | §1.3 mục 8 đã báo riêng 3 tỉ lệ | đã có; README ghi rõ "chưa rõ tiêu chuẩn" ≠ "khó nhìn" |
| T4 | **Không** đo trong-người (cùng ảnh hiện rồi ẩn) — nhớ ảnh, 1 ngày không đủ | trả lời câu Pilot / Grok bỏ | nhận — giữ chia ngẫu nhiên giữa ảnh |
| T5 | Không tầng cứng 31 × 2; lượt 1 nhãn vẫn lấy đo thời gian "nhưng không ước tỉ lệ chuyển trong lượt" | **lẫn nhẹ:** tỉ lệ nhãn sai không tính trong lượt (chỉ AUROC mới cần trong lượt) | nhận phần phân bổ (= P2); bỏ phần "trong lượt" |
| T6 | Gold: tính lại số nhóm / ảnh **sau khi** trừ nhóm hiệu chỉnh + đã lộ trước khi chốt tỉ lệ; không tăng tỉ lệ chỉ để có nhiều ảnh | thử khô V0 chưa trừ ảnh đã lộ | nhận — 1c báo số còn lại + độ chính xác dự kiến trước khi khoá |
| T7 | **Manifest ảnh đã lộ tập trung:** image_id, hash tệp + hash chuẩn hoá, nhóm, nguồn, tài liệu / phiên, trạng thái `exposed / near_duplicate_exposed / unknown`, lý do, thời điểm; quy tắc gần trùng khoá trước | README có `exposed.csv` + 4 nguồn, chưa đủ cột | nhận — mở rộng cột `exposed.csv` |
| T8 | Rubric: thêm "cơ sở quyết định" (giả định chủ dự án / trả lời khách); thay tính từ "rõ / lạ" bằng dấu hiệu quan sát được; gọi là "rubric vận hành tạm" | rubric v1.0 đã ghi giới hạn | nhận — thêm cột nguồn quy tắc + sửa câu chữ định nghĩa |
| T9 | **Viết sẵn 4 câu hỏi khách dạng câu đóng** (có "phụ thuộc mức độ" + "chưa đủ thông tin") + 2 câu thêm: mục đích nhãn (chất lượng / bảo trì / sàng lọc ảnh) · khách có mẫu chuẩn / người phân xử không | tốt nhất trong 3 nguồn | **nhận nguyên** — dùng làm bản câu hỏi gửi James / khách (Andy duyệt) |
| T10 | Vùng biên: **giữ Uncertain + thẻ** (vd Uncertain · chưa rõ tiêu chuẩn · thẻ "sước nhẹ" · mô tả); **trần 25 % là ngưỡng kích hoạt xem lại, không phải mục tiêu** — không ép ca mơ hồ thành Good / Anomaly; thang 0–3 chỉ khi khách xác nhận | **ngược** Pilot / Grok (thẻ để giảm Uncertain) | **nhận GPT** — xem §2e |
| T11 | Ảnh lặp ẩn + xem lại 15 % + chia khối phiên + theo dõi trôi theo thứ tự; cỡ mẫu κ theo độ rộng KTC mong muốn + tỉ lệ nhãn (Sim & Wright 2005), không số cứng | không tính ra con số cho Gold ~100–130 ảnh | nhận; Claude tính cỡ cần theo bảng Sim & Wright khi sửa README (giữ phát hiện G8: 15–20 cặp là quá ít) |
| T12 | CVAT: **mã ảnh trung tính** — không để good / anomaly lộ qua tên task / ảnh / thuộc tính / đường dẫn / thứ tự; thử 1 task trước; đối chiếu thời gian bằng đồng hồ độc lập trên mẫu nhỏ | **V0 quan trọng:** tên tệp LineVue **lộ nhãn** — ảnh anomaly mang hậu tố loại lỗi (`unspecified`, `cable_deform` — [DS-002](../datasets/LVL-DS-002_20261017_LINEVUE.md) bảng kiểm kê) và thư mục `old_old_defect_folder` | **nhận — bắt buộc**: đổi tên ảnh trong task CVAT sang mã trung tính (bảng ánh xạ ngoài CVAT); kiểm bản CVAT tự cài có Analytics không |
| T13 | Fold theo nhóm vật lý **trước**, rồi cân bằng theo lượt / nhãn; chấm lại = phiên bản pipeline mới, không ghi đè, không trộn điểm cũ / mới trong một hàng | khớp sửa P10 ("theo nhóm, không theo lượt") | nhận |
| T14 | **Chấm điểm sau đợt 0** (khoá cấu hình trước; tính điểm sau; mở điểm chỉ khi rubric v1 khoá) — cả hai thứ tự hợp lệ, chấm sau ít rủi ro mở sớm | ngược Pilot / Grok (chấm trước) | xem §2e — Andy chọn |
| T15 | Nhóm đã lộ → hàng kiểm tra có mục tiêu riêng; không gộp tỉ lệ vào mẫu ngẫu nhiên | = P12 / G12, FID-014 SHALL 4 / 7 | nhận |
| T16 | Checklist 10 mục (5 P0 + 5 P1) trước khi chạy | P0 gần như trùng C0 + T1 / T2 | dùng làm checklist C0 trong README |
| T17 | Gọi kết quả là "nhãn đã rà soát theo rubric nội bộ v1", không gọi ground truth chuyên gia | đã có (§1.3 mục 9) | xác nhận |

### 2e. Tổng hợp 3 nguồn (Claude — chờ Andy duyệt)
**Thứ tự tin cậy lần này:** GPT > Grok > Pilot (GPT: nguồn kiểm được, bắt 2 lỗi thật; Grok: 1 ý mới về κ, 1 nguồn bịa; Pilot: không nguồn).
**Lỗi thật trong README v0.2 cần sửa (V0):**
1. Đợt 0 chưa loại nhóm đã lộ (T1).
2. Tên tệp / thư mục lộ nhãn gốc → task CVAT phải dùng mã trung tính (T12).
3. Fold ghi "theo nhóm (và lượt)" → chỉ theo nhóm, cân bằng lượt (P10 / T13).
4. Ước lượng cấp ảnh chưa ghi trọng số hai giai đoạn (T2 / G3).
5. Xem lại 15 % Gold chỉ ~15–20 cặp → κ không dùng được (G8 / T11).
**Ba nguồn cùng ý (nhận):** đợt 0 = pilot, hiện / ẩn chỉ mô tả, giữ 50 ảnh (Grok muốn 80–100 — không nhận) · không phân tầng cứng 31 × 2 · danh sách đã lộ = cận dưới · không lớp mới cho vùng biên · tách mẫu ngẫu nhiên / mẫu điều tra · chấm lại sau khi sạch = phiên bản mới · giữ thứ tự 1a → 1b → 1c → rubric → đợt 0.
**Hai bất đồng — Claude đề xuất:**
- **Vùng biên (T10 vs P7 / G7):** theo **GPT**. Ca có vết rõ theo định nghĩa → quyết Good / Anomaly (+ thẻ loại vết); ca thuộc loại **chưa có tiêu chuẩn khách** (sước nhẹ, bẩn, ố) → **Uncertain "chưa rõ tiêu chuẩn" + thẻ loại vết + mô tả** (đúng rubric v1.0 hiện tại). Lý do: ép quyết = người duyệt không chuyên tự đặt tiêu chuẩn khách. Trần 25 % = **cờ xem lại**, báo Uncertain **tách theo lý do**; vượt trần do "chưa rõ tiêu chuẩn" → gửi câu hỏi khách (T9), không ép. **→ rút lại đề xuất (a) cũ của Claude** (quyết + thẻ để giảm Uncertain).
- **Thời điểm chấm (T14 vs P11 / G11):** cả ba nói hai cách đều hợp lệ nếu khoá cấu hình trước. Claude nghiêng **chấm trước, niêm phong** (2 / 3 nguồn): GPU chạy trong lúc Andy xem đợt 0 (không mất thời gian lịch), hash có thời điểm trước khi xem = bằng chứng mạnh hơn. Nếu Andy muốn giảm rủi ro mở sớm → theo GPT. **Andy chọn.**
**Ảnh lặp (đề xuất (b) cũ):** giữ — không lặp ở đợt 0; từ đợt 1 lặp ẩn + xem lại 15 % gộp lại đủ cỡ theo Sim & Wright (Claude tính khi sửa README).

## 3. Kết luận + việc (chờ Andy)
- **QĐ 49** (Andy #890 "đồng ý hết … ra bản cuối tôi duyệt"): nhận §2e + lỗi 6 (mask cáp S0 thiếu 697 ảnh anomaly `train_fit`, Claude phát hiện #888) + (a) vùng biên theo GPT + (b) chấm trước đợt 0, niêm phong. Vai trò Hydro / LineVue Gold = **kế hoạch sau, chưa QĐ** (Andy #891 → CT-032).
- Đã viết: [FID-014](../../features/LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) **v1.1 DRAFT** (R1–R9) · [README EXP-033](../../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/README.md) **v0.3 DRAFT** · [rubric](../../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/rubric_v1.0.md) **v1.0 r2** (§3a 6 câu hỏi khách) → **Andy duyệt bản cuối** → code `exp033.py` + sửa `linevue_cable_mask.py`.

## 4. Không nhận — vì sao
| Ý | Nguồn | Vì sao không nhận |
|---|---|---|
| Tăng đợt 0 lên 80–100 ảnh | Grok G1 | 40–50 ảnh / nhánh × vài % vẫn chỉ 2–2,5 ca Move → không giải được lực thống kê; tốn giờ Andy |
| 5 ảnh lặp bí mật trong đợt 0 để tính κ | Pilot P8 | 5 cặp quá ít cho κ; rubric đợt 0 chưa khoá → chỉ đo học dần → chuyển sang 5 ảnh lặp / đợt **từ đợt 1** + xem lại Gold max(15 %, 50) |
| Vùng biên quyết Good / Anomaly + thẻ mức độ 0–3 để giảm Uncertain | Pilot P7, Grok G7 | người duyệt không chuyên sẽ tự đặt tiêu chuẩn khách → theo GPT T10 (Uncertain U2 + thẻ); thang 0–3 chỉ khi khách xác nhận |
| Chấm điểm **sau** đợt 0 | GPT T14 | cả 3 nguồn: hai thứ tự đều hợp lệ khi khoá cấu hình trước; chấm trước = GPU chạy song song, hash có thời điểm trước khi xem (QĐ 49 b) |
| Gộp lượt "theo miền quay" | Grok G2 | không có siêu dữ liệu miền quay (V0: chỉ biết lượt) → phân tầng ngầm theo lượt |
| So khớp perceptual hash trên hình ghép | Pilot P4, Grok G4 | pHash ảnh nguyên không khớp ô cắt / thu nhỏ trong hình ghép; tốn công → thay bằng Andy bổ sung tay + ghi "cận dưới" |
| Nguồn "Kinova Aesthetic Visual Inspection" | Grok G5 | không tìm thấy (V1) — không dùng làm căn cứ |

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-18 | §3 kết luận (QĐ 49, Andy #890) + §4 không nhận (7 ý); bản cuối: FID-014 v1.1 DRAFT, README EXP-033 v0.3 DRAFT, rubric v1.0 r2 |
| v0.4 | 2026-10-18 | §2d GPT (Andy #883): 17 ý, kiểm nguồn V1 (Sim & Wright 2005, Zhou 2016 [GPT ghi 2017], Yonemura 1976, CVAT Analytics đúng — tính năng trả phí); 2 lỗi thật mới (đợt 0 chưa loại ảnh đã lộ; tên tệp lộ nhãn); §2e tổng hợp 3 nguồn — 5 lỗi README, 2 bất đồng (vùng biên theo GPT; thời điểm chấm Andy chọn) |
| v0.3 | 2026-10-18 | §2b Grok (Andy #882): 12 ý; kiểm nguồn V1 (Berzak 2016 đúng; Kinova không tồn tại; McHugh sai mục đích); §2c tổng hợp Pilot + Grok (cỡ mẫu κ phải sửa) |
| v0.2 | 2026-10-18 | §2a Pilot (Andy #881): 12 ý đối chiếu V0; không nguồn kiểm được; 1 số lệch (P3); 3 câu thiếu (Q3 trọng số, Q8 cỡ κ, Q9 CVAT) |
| v0.1 | 2026-10-18 | Request — Andy #877; viết bởi agent theo README EXP-033 v0.2 + rubric v1.0; số V0 từ các tệp |
