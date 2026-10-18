# LVL-CONS-032 — Kế hoạch chạy bước 0–3 của kiểm nhãn Good / Anomaly: khoá vai trò nhóm, nhóm dự trữ Gold, rubric, đợt 0 ngẫu nhiên mù (hiện / ẩn nhãn gốc), chấm điểm niêm phong — xin phản biện trước khi duyệt
ID: LVL-CONS-032 | Version: v0.1 | Status: DRAFT | Date: 2026-10-18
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

## 3. Kết luận + việc (chờ Andy)
- Sau tư vấn: Claude đối chiếu → đề xuất sửa README EXP-033 v0.2 → v0.3 + rubric v1.0 (trước đợt 0) → Andy duyệt README rồi mới viết `exp033.py` / chạy.

## 4. Không nhận — vì sao
(điền sau khi có trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-18 | Request — Andy #877; viết bởi agent theo README EXP-033 v0.2 + rubric v1.0; số V0 từ các tệp |
