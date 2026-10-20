Đánh giá kết quả chạy thật FID-008 — LVL-RPT-020 v0.1
Tôi đã đọc báo cáo chạy đêm 18–19/10. Kết quả này quan trọng hơn việc chỉ đọc thiết kế FID-008, vì đã có bằng chứng chạy thực tế qua CVAT.
Nhận định chính: đường nối Stage 1 đã hoạt động trong pilot Hydro, nhưng nguồn nháp hiện tại chưa chứng minh được giá trị hỗ trợ người gán nhãn. Stage 2 và nghiệm thu model vẫn chưa hoàn thành. Báo cáo cũng tự ghi rõ ba phạm vi này chưa thể gộp thành một kết luận duy nhất. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

1. Những gì đã được chứng minh
CVAT round-trip — đạt trên pilot 3 khung
Push → sửa → pull; 3/3 mask khớp từng pixel. Checklist thiếu tag chặn pull đúng cách, và chỉ lưu sau khi checklist hoàn tất.



Luồng nhãn có kiểm soát
Hai lô p10c và b001 đã được đẩy lên CVAT, người dùng chỉnh sửa và nhãn được đưa vào kho đã duyệt. Báo cáo cũng ghi nhận bản sửa lỗi khóa chạy lại draft để tính đến hash tệp nguồn.



Kiểm thử tự động — đạt trong phạm vi đã chạy
36 test của FID-008/FID-006 xanh trong tổng số 348 test của dự án. Đây là bằng chứng tốt cho tích hợp phần mềm, nhưng không tự động chứng minh mọi trường hợp dữ liệu thực hoặc toàn bộ pipeline đã hoàn tất.



Nguồn: các mục 0, 3.1 và 4 của báo cáo. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

2. Vấn đề lớn nhất: nháp không giúp người gán nhãn
Kết quả ở lô b001 cho thấy vấn đề không nằm chủ yếu ở việc nối các module, mà ở chất lượng đề xuất.
Lô b001 — 17 khung
0/16
Nháp tự nhiên đúng theo đối chiếu báo cáo


15/16
Nháp bị xóa


12/16
Mask bao gần như cả sợi cáp


~35 giây
Thời gian trung bình mỗi khung ở lô này



Theo LVL-RPT-020 §0, §3.2–3.3. Lô không có khung dương theo đối chiếu chuyên gia nên không thể đo recall từ lô này. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx



Các chi tiết quan trọng:
- Qwen3-VL-2B point → SAM 3 tạo ra 16 nháp tự nhiên, nhưng người duyệt xóa 15 và sửa 1; không có nháp nào được chấp nhận nguyên trạng.
- 12/16 mask bao cả sợi cáp. Điểm SAM 3 cao không đồng nghĩa mask đúng: báo cáo ghi nhận một trường hợp điểm 0,99 nhưng vùng mask vẫn sai.
- Bốn nháp còn lại nhầm với các vết deposit, long scratch hoặc vùng gần crushed.
- Lô p10c có kết quả chỉnh sửa khác, nhưng chỉ có 3 khung và không đủ để kết luận chất lượng tổng quát.
Vì vậy, chưa nên bật nguồn nháp này cho công việc gán nhãn thực tế trên diện rộng. Kết quả hiện tại cho thấy cần sửa phương pháp tạo nháp trước khi mở rộng pilot. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

3. Ba điểm tôi chưa chấp nhận là đã chứng minh đầy đủ
A. P10c: báo cáo mới chứng minh chắc phần mask round-trip
Tiêu chí P10c trong chính báo cáo yêu cầu đối chiếu loại, tọa độ, mask và annotation_id. Phần kết quả nêu rõ 3/3 mask trùng từng pixel, nhưng chưa trình bày riêng kết quả đối chiếu đủ cả bốn thành phần.
Khuyến nghị: chỉ đánh dấu P10c hoàn tất đầy đủ khi log hoặc bảng kiểm chứng minh cả bốn trường; nếu chưa có, ghi “mask round-trip đạt; đối chiếu đầy đủ đang chờ xác nhận”.
B. Nhãn ở khung C02_A02_frame_000354
Báo cáo ghi Andy giữ welded_strand, trong khi chuyên gia gán deposit cho cùng vùng. Đây là bất đồng nhãn có ý nghĩa về taxonomy, không đơn thuần là khác tọa độ.
Khuyến nghị: giữ nguyên cả hai phiên bản trong lịch sử, tạo lô sửa riêng nếu cần và yêu cầu adjudication trước khi dùng nhãn này làm bằng chứng huấn luyện. Không tự động ghi đè nhãn đã duyệt.
C. Chưa có bằng chứng Stage 2
Báo cáo xác nhận chưa chạy trọn enough → train → keep → enable; sổ trạng thái chưa có lớp nào đạt ENOUGH_LABELS hoặc STAGE2. Do đó, chưa thể tuyên bố ADD-11a đã hoàn thành toàn bộ vòng pipeline, cũng chưa có cơ sở tuyên bố ADD-11b đạt. LVL-RPT-020_FID008_PIPELINE_STAGE1_CVAT_v0.1.docx

4. Tôi đề nghị duyệt những gì?
Duyệt — ghi nhận thành công tích hợp Stage 1 ở mức pilot
Chấp nhận rằng đường nối batch → draft → push → CVAT → pull → kho nhãn đã chạy thực tế. Phạm vi này không bao gồm kết luận chất lượng model hoặc toàn bộ ADD-11a.



Duyệt có điều kiện — CT-038 và thí nghiệm nháp tiếp theo
Sửa lỗi inject_errors khi box rộng gần hết ảnh; thử box prompt thay point, lọc mask bao toàn cáp, rồi so sánh Qwen 4B với nguồn hiện tại. Giữ mỗi thay đổi thành cấu hình thí nghiệm có thể truy vết, không mặc định rằng phương án mới sẽ tốt hơn.



Chưa duyệt chạy Stage 2 ngay
Yêu cầu CT-039 có README thí nghiệm nêu rõ dữ liệu train, nguồn nhãn, Gold decision, điều kiện đủ nhãn, metric, seed và cách xử lý INSUFFICIENT. Chỉ chạy GPU sau khi kế hoạch này được duyệt; không dùng kết quả EXP-010 lịch sử như quyết định KEPT mới của pipeline.



Bắt buộc xử lý — khung 354 và tính nhất quán phiên bản
Xác minh quyết định nhãn cho khung 354. Đồng thời, báo cáo ghi FID-008 v1.0 APPROVED, trong khi bản thiết kế v0.2 bạn gửi trước ghi DRAFT. Đây có thể là cập nhật hợp lệ, nhưng cần xác nhận bản v1.0 đã được phê duyệt và lưu trong hồ sơ chính thức.



5. Thứ tự làm tiếp nên là gì?
1. Đóng bằng chứng Stage 1: xác nhận đủ tiêu chí P10c, giữ log kiểm thử và phân biệt lỗi tích hợp với lỗi chất lượng nháp.
2. Giải quyết bất đồng nhãn: khung 354 không được âm thầm coi là nhãn chuẩn.
3. Sửa CT-038 và chạy thí nghiệm nháp có đối chứng: đo tỷ lệ ACCEPT / EDIT / DELETE, mask bao cả cáp, thời gian người duyệt và độ chính xác trên tập có cả khung dương lẫn âm.
4. Duyệt README CT-039 trước khi huấn luyện: nếu Stage 2 dùng nhãn chuyên gia có sẵn cho sáu lớp còn lại, ghi nguồn expert_import rõ ràng; không tính chúng là thành quả gán nhãn Stage 1.
5. Chỉ kết luận ADD-11a sau khi Stage 2 đi hết pipeline; ADD-11b chỉ kết luận theo mức bằng chứng thực tế.
Phán quyết
Tôi khuyên duyệt kết quả tích hợp Stage 1 với phạm vi giới hạn; chưa duyệt toàn bộ nghiệm thu FID-008, chưa tuyên bố pipeline đã deploy và chưa chấp nhận chất lượng nháp hiện tại. Bước tiếp theo nên là sửa và đánh giá nguồn nháp, xử lý bất đồng nhãn, rồi duyệt kế hoạch CT-039 trước khi dùng GPU cho Stage 2.











This might also interest you.


Ad
Ad options



Learn more
















## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.0 Chúng tôi muốn gì từ bạn
Chúng tôi sắp chạy **thật** nửa sau vòng gán nhãn bán tự động (Stage 2) qua pipeline một người dùng. Trước khi viết kế hoạch thí nghiệm và dùng GPU, xin bạn:
1. **Phản biện 6 điểm §1.5**: đồng ý / sửa / bỏ, kèm lý do. Đặc biệt: thí nghiệm này **chứng minh được gì và không chứng minh được gì**.
2. **Trả lời các câu §1.6**, mỗi câu ghi **mức chắc chắn**; nếu dẫn nguồn (bài báo / repo / tài liệu) thì ghi **năm + link**, đừng dẫn nguồn không chắc có thật; tách rõ ý kiến vs có nguồn.
3. **Đề xuất kế hoạch cuối** (≤ 1 trang): bước, tiêu chí đạt chốt trước, số đo, cái gì báo tách.

### 1.1 Bài toán và ràng buộc
- Hệ thống **gán nhãn bán tự động** ảnh kiểm tra **cáp điện** (khung trích từ video quay dọc cáp). Vòng làm việc theo sơ đồ trưởng dự án: **Stage 1** — VLM (Qwen3-VL tại chỗ) tìm vật → SAM 3 vẽ mask → người sửa trong CVAT → nhãn đã duyệt · **Stage 2** — train **model pre-label riêng của dự án** trên nhãn đã duyệt → **chỉ giữ khi tốt hơn trên gold set** → model đó làm nháp cho lô mới → người sửa → đủ nhãn mới thì train lại.
- **Một người duyệt** (chủ dự án, **không phải chuyên gia** cáp). **1 GPU 6 GB** (RTX 2060). Model độc quyền chỉ cho dữ liệu công khai.
- **Dataset thử:** dataset công khai cáp điện (CC BY-NC-SA 4.0, chỉ nghiên cứu nội bộ): **7 lớp lỗi có nhãn chuyên gia** (bent strand · broken strand · crushed · deposit · long scratch · spaced strand · welded strand). Đã chia theo đơn vị (đoạn video) thành TRAIN (~3.300 khung, có nhãn chuyên gia đầy đủ) và **gold** 289 khung (đóng băng, không bao giờ train).
- **Pipeline đã có** (thiết kế đã duyệt, đã code, test tự động trên dự án giả xanh): mỗi bước là một lệnh; trạng thái nhớ **theo lớp**; các bước quyết định **bắt buộc người** (`enough` = đủ nhãn để train · `keep` = giữ / bỏ model · `enable` = bật model làm nháp cho lớp); nháp mang hash ảnh nguồn; kho nhãn không ghi đè; mỗi nhãn / sự kiện có `origin` ∈ {`pipeline` (qua người sửa nháp), `experiment` (kết quả thí nghiệm cũ), `expert_import` (nhãn chuyên gia có sẵn)}.

### 1.2 Đã chạy thật (Stage 1, lớp welded strand, 18–19/10)
| Lô | Khung | Nháp | Người sửa | Kết quả |
|---|---|---|---|---|
| A (thử 3 khung) | 3 TRAIN | Qwen3-VL-4B **point** → SAM 3 (dự đoán lưu từ thí nghiệm trước) | 30 phút (gồm học giao diện) | khứ hồi CVAT 3 / 3 mask khớp từng điểm ảnh; cổng checklist chặn đúng; 2 nhãn welded + 1 khung xác nhận không có |
| B | 17 TRAIN | Qwen3-VL-2B point → SAM 3: 16 nháp + 1 nháp **cài sai** (5 %) | 10 phút (~35 s / khung) | **ACCEPT 0 · EDIT 1 · DELETE 15 · ADD 0**; theo chuyên gia lô **không có** welded (0 / 17) → nháp đúng 0 / 16; **12 / 16 mask tô cả sợi cáp**; nháp cài sai bị xoá 1 / 1; người khớp chuyên gia 16 / 17 khung |
→ Đường nối kỹ thuật **đạt**; nháp Stage 1 (point → SAM 3) **không giúp người**. Lô B toàn âm → không đo được recall. Sau 2 lô, lớp welded mới có **3 nhãn qua pipeline**.

### 1.3 Số tham chiếu có sẵn (thí nghiệm, không qua pipeline)
- **Model Stage 2 trên toàn TRAIN nhãn chuyên gia** (RF-DETR Small box 7 lớp + Mask2Former mask, khởi tạo COCO, 3 seed): gold 289 khung, **box F1 @ IoU 0,3 có xét lớp 0,641–0,655** (P 0,73–0,81, R 0,54–0,57); theo lớp (trung vị) welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · long scratch 0,18 · bent 0,00. So mốc Stage 1 tốt nhất có box (F1 gộp 0,097): KTC Δ [0,40; 0,62] → **giữ (KEPT) cả 3 seed — ở mức thí nghiệm, chưa ghi vào sổ pipeline**.
- **Gold decision**: số đơn vị độc lập / lớp rất ít — deposit 5 · spaced 4 · broken 3 · crushed 3 · long scratch 2 · welded 1 · bent 1 → luật giữ / bỏ **theo lớp** trả `INSUFFICIENT_CLASS_EVIDENCE` khi < 5 đơn vị (6 / 7 lớp) → chỉ kết luận **gộp**.
- Gold đã bị **đọc nhiều lần** để chọn phương pháp → không còn là test độc lập (chúng tôi ghi "mức tiếp xúc").
- Đường cong học: gộp 7 lớp đạt 0,9 × mốc ở ~1.600 khung; ~5–10 lỗi / lớp → F1 0,60–0,63.
- Thời gian train ước (V3, chưa đo trên pipeline): **1 seed box + mask ~4 giờ 50** trên GPU 6 GB.

### 1.4 Kế hoạch dự kiến (P12 — Stage 2 qua pipeline)
1. `enough` cho welded (3 nhãn pipeline) — người ghi lý do.
2. Nhập nhãn chuyên gia TRAIN cho 6 lớp còn lại với `origin = expert_import` (đã duyệt), để train được đủ 7 lớp.
3. `train` 1 seed (box RF-DETR Small + mask Mask2Former, công thức như trên).
4. `keep` trên gold decision: chấm gộp + theo lớp (ghi INSUFFICIENT đúng thực tế) → người xác nhận ghi KEPT / REJECTED / INCONCLUSIVE.
5. `enable` model làm nguồn nháp cho lớp (cần cổng: "nhanh hơn, chất lượng giữ").
6. Lô mới ~20 khung TRAIN (không trùng lô A / B), nháp từ model Stage 2 + 5 % nháp cài sai → CVAT → người sửa → đếm ACCEPT / EDIT / DELETE / ADD + thời gian → so lô B.
7. Báo cáo **tách**: (a) pipeline nối đúng (các bước, cổng, truy vết, phục hồi) · (b) bằng chứng model (quyết định + mức bằng chứng, "Stage 1 thật chỉ welded; Stage 2 = hỗn hợp 1 lớp pipeline + 6 lớp nhập chuyên gia").

### 1.5 Sáu điểm cần phản biện
| # | Điểm | Đề xuất của chúng tôi |
|---|---|---|
| 1 | `enough` cho welded khi mới có **3 nhãn** pipeline | Cho, ghi lý do "pilot đo quy trình", không phải "đủ nhãn thật" |
| 2 | Model, số seed | RF-DETR Small + Mask2Former, **1 seed** (3 seed khi báo cáo chính thức, không chọn seed tốt nhất) |
| 3 | Luật `keep` | Gộp ≥ mốc → KEPT; theo lớp INSUFFICIENT; mốc = Stage 1 tốt nhất có box, đóng băng trước |
| 4 | Lô mới sau `enable` | 20 khung TRAIN mới, 5 % cài sai, cùng người sửa |
| 5 | So công sửa với lô B | Có — bằng chứng đầu tiên auto-label có giúp người |
| 6 | Ngân sách GPU | ~5 giờ cho 1 seed; đo lại thực tế |

### 1.6 Câu hỏi
1. Vì nhãn chuyên gia **toàn TRAIN** đã có, model Stage 2 lần này gần như **trùng** model thí nghiệm cũ (chỉ thêm 3 nhãn welded). Thí nghiệm có còn ý nghĩa ngoài "nối ống"? Nên (a) chạy như kế hoạch · (b) chỉ train trên **tập con nhỏ** (vd ~20–50 khung / lớp) để mô phỏng dự án mới thật · (c) cách khác? Ưu / nhược mỗi cách.
2. `enough` với 3 nhãn: có làm hỏng **ý nghĩa** cổng "đủ nhãn" (người đọc sau tưởng đã đủ)? Nên có cờ / trạng thái riêng cho pilot không?
3. Luật `keep` khi gold chỉ có 1–5 đơn vị / lớp và đã bị đọc nhiều lần: kết luận gộp có đủ để **bật** model làm nháp không? Nên thêm điều kiện gì (vd cấm `enable` cho lớp INSUFFICIENT, hoặc chỉ bật cho lớp có ≥ N đơn vị)?
4. **So công sửa lô mới (nháp model Stage 2) với lô B (nháp Qwen)**: thiết kế thế nào cho công bằng khi — khung khác nhau, người sửa đã quen giao diện (hiệu ứng học), lô B toàn âm, một người duyệt không chuyên gia? Cần chỉ số nào (thời gian / khung, tỉ lệ ACCEPT, IoU nháp → nhãn cuối, số thao tác, nháp cài sai bị bắt)? Cỡ lô tối thiểu? Có nên lô có **cả dương lẫn âm** chọn theo nhãn chuyên gia?
5. Nháp cài sai 5 %: đủ để biết người duyệt có "gật đầu cho qua" không? Với ~20 khung (~1 nháp cài sai) thì đo được gì?
6. Với GPU 6 GB và mục tiêu "chứng minh vòng Stage 2 chạy thật": nên train **box + mask** hay chỉ **box** (mask lấy từ SAM 3 với box của model làm gợi ý)? Rủi ro mỗi cách.
7. Có rủi ro **rò gold** hay **vòng tròn** nào trong kế hoạch (model train trên nhãn chuyên gia của cùng dataset mà gold được chọn từ đó; gold đã đọc nhiều lần) mà chúng tôi chưa thấy?
8. Định nghĩa "**deploy Phase 1**" hợp lý cho hệ thống này là gì: (a) pipeline nối đủ Stage 1 → Stage 2 cho ≥ 1 lớp, hay (b) phải thêm bằng chứng nháp giúp người nhanh hơn?















Phản biện P12 — Stage 2 qua pipeline một người dùng
Kết luận điều hành
Tôi đồng ý chạy một pilot Stage 2, nhưng không đồng ý coi cấu hình hiện tại là bằng chứng rằng hệ thống đã có thể triển khai gán nhãn bán tự động cho cả 7 lớp. Cần tách ba câu hỏi khác nhau:
1. Pipeline có vận hành thật không? Các lệnh, trạng thái theo lớp, cổng phê duyệt, truy vết và khứ hồi CVAT có hoạt động đúng không?
2. Model có tạo nháp hữu ích không? Người duyệt có sửa nhanh hơn so với vẽ từ đầu, mà chất lượng nhãn cuối vẫn đạt yêu cầu không?
3. Model có đủ bằng chứng để bật cho từng lớp không? Model có tổng quát hóa được sang các khung mới, các lớp lỗi khác nhau và những trường hợp âm tính không?
Một lần chạy Stage 2 có thể cung cấp bằng chứng cho câu 1, một phép đo ban đầu cho câu 2, và chỉ bằng chứng rất hạn chế cho câu 3.
Theo dữ liệu bạn cung cấp, model box + mask huấn luyện trên toàn TRAIN đã có kết quả thí nghiệm trước. Vì vậy, nếu lần này chỉ nhập thêm ba nhãn welded_strand, train một seed rồi nhận lại kết quả tương tự, phần lớn giá trị mới nằm ở kiểm chứng đường đi qua pipeline, chứ không phải chứng minh cải thiện model. Điểm có giá trị mới hơn là kiểm tra model đó có thực sự giảm công sửa nhãn trong một lô mới hay không.
Tôi đề xuất pilot hai nhánh có kiểm soát: một nhánh kiểm chứng tích hợp end-to-end bằng dữ liệu đã có; một nhánh đo hiệu quả hỗ trợ gán nhãn trên lô mới, có cả mẫu dương và âm, có đối chứng vẽ từ đầu. Không dùng kết quả gộp trên Gold đã tiếp xúc nhiều lần để tự động bật model cho từng lớp.
1. Phản biện sáu điểm §1.5

Điểm 1 — enough khi mới có 3 nhãn pipeline
Sửa
Cho phép chạy, nhưng không được ghi trạng thái đó là “đủ nhãn để train” theo nghĩa dữ liệu đã đủ đại diện. Ba nhãn do một người duyệt tạo ra chỉ chứng minh hệ thống có thể đi qua cổng enough khi người dùng chủ động cho phép pilot.
Nên tách PILOT_OVERRIDE hoặc PILOT_AUTHORIZED khỏi trạng thái ENOUGH_FOR_TRAINING. Bản ghi phải chứa người duyệt, lý do, phạm vi lớp và giới hạn sử dụng.
Chắc chắn: cao — đây là yêu cầu về ngữ nghĩa trạng thái và tính kiểm toán, không phải giả thuyết về hiệu năng model.




Điểm 2 — RF-DETR Small + Mask2Former, một seed
Sửa nhẹ
Một seed là hợp lý cho pilot tích hợp nếu mục tiêu chính là chứng minh train → đánh giá → quyết định → bật model → tạo nháp. Không đủ để tuyên bố kết quả ổn định giữa các seed. Không được chọn seed tốt nhất sau khi xem Gold.
Tuy nhiên, nếu model toàn TRAIN đã có checkpoint thí nghiệm tương đương, không nhất thiết phải train lại chỉ để chứng minh pipeline. Nên kiểm tra checkpoint có thể nhập với đầy đủ hash, cấu hình và provenance hay không. Nếu mục tiêu bắt buộc là thử lệnh train thật, hãy train một seed và ghi rõ đó là kiểm tra tích hợp.
Chắc chắn: cao về giới hạn suy luận của một seed; trung bình về lựa chọn checkpoint hay train lại, vì còn tùy tiêu chí tích hợp chính thức.




Điểm 3 — keep dựa vào điểm gộp ≥ mốc
Sửa đáng kể
Không dùng điều kiện “F1 gộp ≥ mốc” làm điều kiện duy nhất để enable. Kết quả gộp có thể che giấu lớp thất bại, đặc biệt khi Gold chỉ có 1–5 đơn vị độc lập mỗi lớp.
Đóng băng mốc trước khi chạy là đúng. Nhưng nên phân biệt KEPT_FOR_PILOT (được giữ để tiếp tục thử quy trình) với APPROVED_FOR_CLASS (được bật cho lớp cụ thể sau khi đạt tiêu chí lớp đó). INSUFFICIENT_CLASS_EVIDENCE không phải là điểm đạt, cũng không phải bằng chứng model thất bại.
Chắc chắn: cao về việc không suy diễn hiệu năng từng lớp từ điểm gộp; ngưỡng cụ thể cần được xác định theo mục tiêu vận hành.




Điểm 4 — Lô mới 20 khung, cài sai 5%
Sửa
Hai mươi khung có thể đủ cho smoke test quy trình nhưng quá ít để kết luận đáng tin rằng model làm người duyệt nhanh hơn. Nếu 5% tương ứng một nháp cài sai, kết quả bắt được hay bỏ sót một trường hợp chỉ là quan sát đơn lẻ.
Cần chọn lô có cả mẫu dương và âm, cân đối theo lớp/độ khó khi có thể, đánh giá trên nhãn tham chiếu độc lập với model. So sánh với lô B hiện tại chỉ là đối chiếu sơ bộ, vì lô B toàn âm và dùng Qwen point → SAM 3, trong khi Stage 2 dự kiến là model dự án.
Chắc chắn: cao về hạn chế cỡ mẫu và tính không tương đương của hai lô.




Điểm 5 — So công sửa với lô B
Sửa
Đồng ý đo, nhưng không lấy riêng thời gian/khung hoặc tỷ lệ ACCEPT làm kết luận. Lô B có 0/16 nháp đúng theo đối chiếu báo cáo và 12/16 mask phủ cả cáp; nó là bằng chứng rằng cấu hình point → SAM 3 đã thử không hữu ích trong lô đó, không phải đối chứng đủ công bằng cho mọi phương pháp.
Đo thời gian từ lúc mở khung đến khi nhãn cuối được duyệt, kể cả xóa nháp và vẽ lại. Báo riêng các thao tác, ACCEPT/EDIT/DELETE/ADD, chất lượng hình học và sai lớp. Cần một nhánh đối chứng vẽ từ đầu hoặc một phương pháp hiện hành được xác định trước.
Chắc chắn: cao.




Điểm 6 — Ngân sách GPU khoảng 5 giờ
Đồng ý có điều kiện
Dùng khoảng 5 giờ làm ước lượng lập kế hoạch, không phải cam kết. Đo thực tế thời gian train, peak VRAM, thời gian đánh giá, lưu checkpoint và thời gian chạy pipeline. Chỉ chạy sau khi cấu hình, checkpoint khởi tạo, seed, dữ liệu và tiêu chí quyết định được đóng băng.
Nếu GPU không đủ cho cả hai model đồng thời hoặc cần giảm batch/kích thước ảnh, ghi rõ thay đổi vì nó có thể khiến kết quả không còn so sánh trực tiếp với thí nghiệm tham chiếu.
Chắc chắn: cao về cách quản lý ngân sách; thời gian thực tế: chưa biết cho đến khi đo.



2. Trả lời tám câu §1.6
2.1 Có ý nghĩa gì khi nhãn chuyên gia toàn TRAIN đã có?
Khuyến nghị: chọn (c) — tách kiểm chứng tích hợp và kiểm chứng giá trị nhãn bán tự động. Không nên chỉ train trên 20–50 khung mỗi lớp rồi tuyên bố đã mô phỏng đầy đủ một dự án mới; nhưng cũng không nên chỉ train lại toàn TRAIN rồi xem điểm Gold tương tự là thành công mới.
Phương án	Ưu điểm	Nhược điểm	Kết luận
(a) Train toàn TRAIN, một seed	Kiểm tra đường train và quyết định với model có nền tảng mạnh; gần thí nghiệm tham chiếu	Ít giá trị khoa học mới; dễ lặp lại kết quả đã biết; 3 nhãn pipeline chỉ chiếm phần rất nhỏ	Dùng để kiểm tra tích hợp nếu pipeline bắt buộc phải train thật
(b) Tập con 20–50 khung/lớp	Kiểm tra hành vi khi dữ liệu ít hơn; hữu ích cho kịch bản khởi động dự án	Kết quả phụ thuộc cách chọn khung; tập nhỏ có thể thiếu biến thể hình thái; không phản ánh việc 3 nhãn pipeline giúp model tốt hơn	Chỉ dùng như thí nghiệm bổ sung có kiểm soát
(c) Hai nhánh riêng	Tách rõ tích hợp, hiệu quả ít nhãn và hiệu quả hỗ trợ người	Tốn thêm công thiết kế và ghi báo cáo	Tốt nhất
Nên có hai nhánh:
- Nhánh A — Pipeline end-to-end: dùng checkpoint đã có hoặc train một seed toàn TRAIN theo đúng mục tiêu tích hợp. Mọi nhãn expert_import phải được ghi rõ nguồn. Nhánh này chứng minh đường đi kỹ thuật, không chứng minh model mới tốt hơn model cũ.
- Nhánh B — Giá trị vận hành: dùng một lô mới, không trùng A/B, để đo model pre-label có giúp người duyệt tiết kiệm công không. Đây là kết quả mới quan trọng hơn cho quyết định bật model.
- Nhánh C — Ít nhãn, nếu ngân sách cho phép: tạo các tập con cố định, chẳng hạn 5, 10, 20 và 50 mẫu có nhãn cho mỗi lớp, với cách chọn mẫu và seed được ghi trước. Không được dùng tập con này thay thế bằng chứng từ Nhánh B.
Lưu ý: nếu mục tiêu là đánh giá tác động của ba nhãn welded_strand qua pipeline, so sánh model toàn TRAIN trước và sau khi thêm ba nhãn không có ý nghĩa nếu ba nhãn đó trùng hoặc gần trùng với nhãn chuyên gia đã có trong dữ liệu train. Cần xác định rõ nhãn nào được thêm mới về mặt thông tin, không chỉ mới về origin.
Mức chắc chắn: cao về sự phân biệt giữa kiểm chứng pipeline và chứng minh cải thiện model; trung bình về số lượng mẫu tối ưu cho nhánh ít nhãn.
2.2 enough với 3 nhãn có làm sai ý nghĩa cổng không?
Có rủi ro rõ ràng nếu cùng một trạng thái vừa có nghĩa “người duyệt cho phép chạy thử”, vừa có nghĩa “dữ liệu đủ để huấn luyện một model đáng tin”.
Tôi đề nghị tách:
- PILOT_OVERRIDE: cho phép train thử dù chưa đạt ngưỡng dữ liệu.
- ENOUGH_FOR_TRAINING: đạt chính sách dữ liệu đã định trước.
- TRAINED: đã tạo model.
- EVALUATED: đã có kết quả đánh giá.
- KEPT_FOR_PILOT / REJECTED / INCONCLUSIVE: quyết định giữ model trong phạm vi pilot.
- ENABLED_FOR_CLASS: bật nháp cho lớp cụ thể, chỉ khi đủ điều kiện.
Không cần đổi toàn bộ kiến trúc nếu hệ thống hiện tại đã tách status và quyết định người dùng; có thể thêm trường decision_scope hoặc override_reason để giữ tương thích. Điều bắt buộc là nhật ký phải thể hiện vì sao được phép vượt cổng và phạm vi cho phép là gì.
Mức chắc chắn: cao.
2.3 Điểm gộp Gold có đủ để bật model không?
Không đủ để bật tự động theo lớp. Theo thông tin đã cung cấp, Gold có số đơn vị độc lập thấp ở tất cả bảy lớp và đã được dùng nhiều lần để lựa chọn phương pháp. Do đó:
- Điểm gộp có thể dùng như một chỉ báo phát triển nếu ghi rõ mức tiếp xúc với Gold.
- INSUFFICIENT_CLASS_EVIDENCE có nghĩa là chưa thể kết luận cho lớp đó; không được tự chuyển thành KEPT.
- Không bật lớp có bằng chứng không đủ chỉ vì điểm gộp đạt mốc.
- Nếu cần bật để thử luồng vận hành, dùng PILOT_ONLY, có giới hạn rõ ràng và bắt buộc con người duyệt mọi nháp.
Tôi không đề xuất đặt ngưỡng “ít nhất N đơn vị Gold” một cách tùy ý. Nên đặt ngưỡng dựa trên mục tiêu chấp nhận sai sót và mức tin cậy mong muốn; với dữ liệu hiện tại, chưa có cơ sở để tuyên bố rằng một ngưỡng cụ thể sẽ đủ.
Một điều kiện vận hành thực tế hơn là cho phép bật pilot ở cấp pipeline nhưng không tuyên bố đạt chất lượng cho lớp, đồng thời ghi riêng tỷ lệ phát hiện sai, bỏ sót và công sửa trên lô mới. Tuy nhiên, các phép đo này cũng không thay thế một tập đánh giá độc lập.
Mức chắc chắn: cao về việc không dùng điểm gộp để chứng minh chất lượng từng lớp; trung bình về tiêu chí định lượng cần thiết để cho phép bật pilot.
2.4 Thiết kế phép so sánh công sửa công bằng thế nào?
Tôi đề xuất một pilot đo công việc có đối chứng, thay vì chỉ so lô Stage 2 mới với lô B cũ.
Lô B vẫn giữ vai trò mốc lịch sử, nhưng không phải đối chứng chính: lô B toàn âm, dùng Qwen3-VL-2B point → SAM 3, còn lô mới dùng model dự án và có thể có phân bố lỗi khác.
Thiết kế tối thiểu có ích:
1. Chọn trước một lô mới khoảng 40–60 khung TRAIN, không trùng lô A/B; có cả khung dương và âm theo nhãn tham chiếu chuyên gia. Nếu không thể đạt cỡ này, vẫn có thể chạy 20 khung nhưng chỉ gọi là pilot thăm dò.
2. Chia khung thành các nhóm tương đương về lớp, độ khó và nguồn video; phân ngẫu nhiên vào hai nhánh:
   - Nhánh M: nháp từ model Stage 2.
   - Nhánh D: người duyệt tự tạo nhãn từ đầu, không xem nháp model.
3. Cùng một người duyệt, cùng hướng dẫn và cùng tiêu chuẩn hoàn tất. Người duyệt đã quen giao diện là điều không thể loại bỏ hoàn toàn, nhưng có thể giảm ảnh hưởng bằng cách trộn thứ tự hai nhánh và không cho người duyệt chọn nhánh dễ trước.
4. Chấm chất lượng cuối so với nhãn tham chiếu có sẵn. Khi có bất đồng giữa nhãn chuyên gia và người duyệt, ghi thành trường hợp cần phân xử; không mặc định người duyệt luôn đúng hoặc nhãn chuyên gia không thể sai.
5. Nếu có thể, chia lô theo video/đoạn quay để hạn chế việc các khung gần như giống nhau xuất hiện ở cả hai nhánh. Ghi lại phân bố lớp và số đơn vị vật lý độc lập.
Các chỉ số cần báo cáo
Nhóm	Chỉ số	Vì sao cần
Công sức	Giây/khung; tổng thời gian; thời gian chỉnh sửa và vẽ lại	Đo chi phí thực tế, không chỉ tốc độ tạo nháp
Hành động	ACCEPT / EDIT / DELETE / ADD; số thao tác	Cho biết nháp giúp ích hay tạo thêm việc
Hình học	IoU mask/box giữa nháp và nhãn cuối; tỷ lệ mask phủ cả cáp; tỷ lệ box quá rộng	Phân biệt nháp gần đúng với nháp vô dụng
Phân loại	Sai lớp; bỏ sót lỗi; nháp sai trên khung âm	Tránh đánh đồng hình học tốt với nhãn đúng
Chất lượng cuối	Mức phù hợp của nhãn cuối với tham chiếu	Đảm bảo tiết kiệm thời gian không đổi bằng chất lượng thấp
Độ tin cậy	Số khung, số đơn vị độc lập, phân bố lớp	Tránh kết luận mạnh từ một lô nhỏ
Với khung không có lỗi, một nháp rỗng đúng có thể được ACCEPT; vì thế tỷ lệ ACCEPT cao ở lô nhiều khung âm không tự chứng minh model phát hiện lỗi tốt. Phải báo riêng dương và âm.
Tiêu chí thành công nên đóng băng trước: thời gian trung vị/khung giảm so với nhánh vẽ từ đầu, chất lượng nhãn cuối không thấp hơn giới hạn đã định, và tỷ lệ bỏ sót/sai lớp không vượt giới hạn vận hành. Tôi chưa thể đặt ra một mức giảm thời gian hay ngưỡng IoU hợp lý cho dự án này nếu chưa biết mức sai sót nào được chấp nhận.
Mức chắc chắn: cao về thiết kế đối chứng và các chỉ số; trung bình về cỡ lô 40–60, vì đây là đề xuất thực dụng cho pilot, không phải cỡ mẫu bảo đảm sức mạnh thống kê.
2.5 Nháp cài sai 5% có đủ kiểm tra người duyệt không?
Với 20 khung, 5% chỉ tương đương khoảng một trường hợp cài sai. Nếu người duyệt bắt được trường hợp đó, ta chỉ biết rằng họ đã phát hiện được một lỗi trong điều kiện thử cụ thể. Không thể suy ra một tỷ lệ phát hiện lỗi đáng tin cậy.
Ví dụ, ngay cả khi bắt được 1/1 lỗi cài sai, vẫn chưa chứng minh người duyệt sẽ phát hiện lỗi ở các hình thái khác, hoặc trong lô thật lớn hơn. Nếu không bắt được, cũng chưa thể kết luận người duyệt thường bỏ qua lỗi.
Tôi đề xuất tách hai mục tiêu:
- Kiểm tra an toàn pipeline: cài sai có chủ đích, xác nhận hệ thống giữ được provenance, lỗi không tự động vượt qua checklist, và nhãn bị từ chối không vào kho nhãn đã duyệt.
- Đo hành vi người duyệt: dùng một số lượng lỗi cài sai được xác định trước, đa dạng loại lỗi, nhưng giữ bí mật vị trí và loại lỗi với người duyệt. Báo số bắt được, bỏ sót, và tỷ lệ bỏ sót theo loại lỗi.
Với lô đầu, nên gọi đây là kiểm tra khả năng phát hiện lỗi, không phải chứng nhận người duyệt an toàn. Không nên mặc định 5% là tỷ lệ tối ưu; tỷ lệ đó cần được cân bằng với việc không làm pilot quá khác dữ liệu thật.
Cũng cần kiểm tra nháp cài sai có thật sự đại diện cho rủi ro: một box rộng sai, một mask phủ toàn cáp, một sai lớp và một nháp giả trên khung âm là những lỗi khác nhau. Một lỗi duy nhất không kiểm tra được tất cả.
Mức chắc chắn: cao.
2.6 GPU 6 GB: train box + mask hay chỉ box?
Khuyến nghị: ưu tiên box-only cho lần kiểm chứng Stage 2 đầu tiên, trừ khi mask là điều kiện bắt buộc để chứng minh pipeline đã duyệt.
Phương án	Lợi ích	Rủi ro
RF-DETR box-only	Ít thành phần hơn; dễ xác định lỗi nằm ở model, pipeline hay dữ liệu; phù hợp kiểm tra train → keep → enable	Không kiểm chứng được vòng huấn luyện mask; box có thể không đủ cho quy trình cần mask chất lượng cao
RF-DETR + Mask2Former	Gần mục tiêu hệ thống đầy đủ; đánh giá được đầu ra box và mask	Tăng thời gian/GPU; khó tách nguyên nhân nếu mask kém; có thể vượt ngân sách; kết quả có thể bị ảnh hưởng bởi cách ghép box–mask
Box model + SAM 3 tạo mask gợi ý	Có thể giảm chi phí huấn luyện mask và kiểm tra được luồng box → mask	Chất lượng SAM 3 phụ thuộc box và hình thái; kết quả Stage 1 đã cho thấy point → SAM 3 thường tô cả cáp; không được mặc định box sẽ khắc phục hoàn toàn
Cần phân biệt “đã chạy Stage 2 qua pipeline” với “đã chứng minh toàn bộ pipeline box + mask hoạt động tốt”. Nếu chỉ train box, báo cáo chỉ được tuyên bố đã xác nhận nhánh box. Nếu muốn xác nhận đầy đủ nhánh mask, phải chạy và đánh giá mask riêng.
Nếu chọn box-only, tôi sẽ không dùng kết quả đó để bật model làm nháp mask ngay. Có thể dùng để kiểm tra cơ chế lưu checkpoint, quyết định người dùng, provenance và tạo nháp box; bước tạo mask cần một cổng kiểm tra riêng.
Nếu chọn box + mask theo đúng kế hoạch đã duyệt, trước khi chạy cần kiểm tra peak VRAM và thời gian thật trên cấu hình hiện có. Ước lượng 4 giờ 50 phút hiện là tham chiếu, không phải bằng chứng chắc chắn rằng cả hai nhánh sẽ chạy ổn định trong giới hạn 6 GB.
Mức chắc chắn: trung bình–cao. Khuyến nghị box-only phụ thuộc mục tiêu chính của lần chạy; nếu yêu cầu nghiệm thu là full box + mask end-to-end thì không thể thay bằng box-only mà vẫn tuyên bố nghiệm thu toàn bộ.
2.7 Rủi ro rò Gold và vòng tròn đánh giá
Có bốn rủi ro nên ghi rõ.
Rủi ro A — Gold đã được dùng nhiều lần để chọn phương pháp.
Đây là rủi ro lớn nhất. Việc TRAIN và Gold cùng xuất phát từ một dataset không tự động tạo thành rò rỉ, nếu việc chia tập độc lập và không trùng dữ liệu được đảm bảo. Nhưng việc xem Gold nhiều lần rồi điều chỉnh lựa chọn model/phương pháp dựa trên kết quả sẽ làm Gold mất tính độc lập với quá trình phát triển.
Do đó, không nên gọi Gold hiện tại là “test độc lập chưa từng dùng”. Nên ghi là development-exposed Gold, và không dùng nó làm bằng chứng xác nhận cuối cùng cho tuyên bố tổng quát hóa.
Rủi ro B — Trùng hoặc gần trùng khung giữa TRAIN và Gold.
Vì dữ liệu được trích từ video, cần kiểm tra theo video/đoạn quay và các khung gần trùng, không chỉ theo tên file hoặc hash byte. Hai khung khác nhau về hash vẫn có thể gần như cùng một cảnh.
Rủi ro C — Vòng tròn giữa model, nhãn và đánh giá.
Ví dụ, model tạo nháp; người duyệt sửa theo gợi ý model; rồi dùng chính nhãn đó để chứng minh model tạo nháp đúng. Điều này chỉ đo mức hữu ích trong quy trình có người, không phải độ chính xác độc lập của model. Tương tự, expert_import từ nhãn chuyên gia có sẵn giúp train nhưng không phải bằng chứng mới về chất lượng của nhãn do pipeline tạo ra.
Rủi ro D — Nhãn qua pipeline không đồng nghĩa với nhãn chân lý.
Một người duyệt duy nhất, không phải chuyên gia, có thể tạo nhãn nhất quán nhưng sai về định nghĩa vật lý của lỗi. Trường hợp frame 354 trong báo cáo trước là ví dụ cần phân xử: người duyệt ghi welded_strand, còn nhãn chuyên gia ghi deposit. Cần giữ lại bất đồng và nguồn của cả hai, không âm thầm ghi đè.
Các biện pháp tối thiểu:
- Ghi hash ảnh, video/đoạn nguồn, split, run_id, model/checkpoint, prompt/cấu hình, phép biến đổi crop và origin cho mỗi nhãn.
- Kiểm tra gần trùng giữa lô mới, TRAIN và Gold trước khi đánh giá.
- Không dùng Gold hiện tại để tinh chỉnh lại ngưỡng sau khi đã xem kết quả rồi vẫn gọi cùng kết quả đó là xác nhận độc lập.
- Nếu có thể, dành một tập xác nhận mới từ video/đơn vị độc lập, không dùng trong chọn model; khóa tập này trước khi chạy.
- Báo cáo riêng kết quả theo nguồn nhãn: pipeline, expert_import, experiment.
Mức chắc chắn: cao về nguy cơ đánh giá thích nghi và vòng tròn nhãn; chưa thể xác nhận có rò rỉ dữ liệu thực tế nếu chưa kiểm tra manifest, video nguồn và lịch sử chạy.
2.8 Định nghĩa hợp lý cho “deploy Phase 1”
Tôi không chọn hoàn toàn (a) hoặc (b), vì chúng mô tả hai mức trưởng thành khác nhau.
- Phase 1A — Pipeline tích hợp: Stage 1 → nhãn được duyệt → Stage 2 train → quyết định keep → enable → sinh nháp lô mới chạy được, có truy vết và phục hồi. Có thể đạt với ít nhất một lớp trong phạm vi pilot, nhưng phải ghi rõ phạm vi và không tuyên bố model có ích.
- Phase 1B — Hỗ trợ gán nhãn được chứng minh: ngoài điều kiện 1A, phải có bằng chứng trên lô mới rằng model giúp giảm công sửa hoặc cải thiện một chỉ số vận hành đã định trước, đồng thời chất lượng nhãn cuối không thấp hơn tiêu chuẩn.
- Phase 1 production: cần yêu cầu rộng hơn, gồm kiểm soát chất lượng, phân quyền, xử lý lỗi, theo dõi model và bằng chứng cho các lớp được bật. Một pilot với một người duyệt và Gold đã tiếp xúc nhiều lần chưa đủ để chứng minh mức này.
Với tình hình hiện tại, tôi sẽ chỉ cho phép tuyên bố Phase 1A pilot sau khi Stage 2 chạy end-to-end thành công. Chỉ khi phép so sánh công sửa có đối chứng đạt tiêu chí đã đóng băng mới tuyên bố Phase 1B: có bằng chứng ban đầu về lợi ích hỗ trợ gán nhãn.
Mức chắc chắn: cao về sự cần thiết phải tách hai mốc nghiệm thu; tên gọi Phase 1A/1B là đề xuất quản trị dự án, không phải một chuẩn ngành được viện dẫn.

3. Kế hoạch cuối đề xuất — P12
Kế hoạch dưới đây là đề xuất kỹ thuật, không phải kết quả đã đo. Các ngưỡng định lượng cần được người phụ trách chốt trước khi chạy.
1

Khóa phạm vi, dữ liệu và trạng thái
- Xác minh đúng phiên bản FID-008 được phê duyệt; đóng băng code, cấu hình, checkpoint và manifest.
- Chốt định nghĩa PILOT_OVERRIDE, KEPT_FOR_PILOT, INCONCLUSIVE và ENABLED_FOR_CLASS.
- Xác minh lô mới không trùng A/B; ghi kiểm tra gần trùng.
- Giữ Gold hiện tại ở trạng thái development-exposed, không gọi là test độc lập.
Cổng đạt: không có lỗi provenance hoặc split; quyết định và phạm vi pilot được ghi vào log.



2

Chạy Stage 2 tích hợp
- Cho phép enough qua PILOT_OVERRIDE với lý do rõ ràng; không đánh đồng 3 nhãn với đủ dữ liệu.
- Dùng một seed cho pilot; ghi cấu hình, thời gian train, peak VRAM, checkpoint hash và log đánh giá.
- Nếu dùng checkpoint thí nghiệm có sẵn, xác minh provenance và ghi rõ không train mới.
- Thực hiện keep bằng trạng thái pilot; không bật tự động cho cả 7 lớp.
Cổng đạt: train/đánh giá và quyết định được lưu; lỗi có thể truy vết; không có lớp INSUFFICIENT_CLASS_EVIDENCE bị tự động coi là đạt.



3

Bật giới hạn cho pilot
- Chỉ bật nháp cho lớp/phạm vi đã được phê duyệt rõ ràng.
- Bắt buộc người duyệt xác nhận mọi nháp; không tự đưa nhãn vào kho đã duyệt.
- Giữ nhãn gốc, nhãn sửa, nguồn model và mọi quyết định theo kiểu append-only.
- Nếu dùng box-only, chỉ nghiệm thu nhánh box; không tuyên bố đã nghiệm thu mask.
Cổng đạt: nháp được sinh và đưa vào CVAT; checklist, từ chối, khôi phục và truy vết hoạt động đúng.



4

Đo hiệu quả trên lô mới
- Ưu tiên 40–60 khung có cả dương và âm, phân nhóm theo lớp/độ khó và chia ngẫu nhiên vào nhánh model và nhánh vẽ từ đầu.
- Nếu chỉ có 20 khung, gọi là smoke test/thăm dò, không kết luận hiệu quả tổng quát.
- Đo thời gian, ACCEPT/EDIT/DELETE/ADD, thao tác, IoU, sai lớp, bỏ sót, lỗi trên khung âm và nháp cài sai bị bắt.
- Giữ đối chiếu với lô B như mốc lịch sử, không dùng làm đối chứng chính.
Cổng đạt: chất lượng nhãn cuối đạt chuẩn đã định trước; có mức giảm thời gian có ý nghĩa vận hành; mọi lỗi cài sai được báo rõ, không che bởi tỷ lệ ACCEPT gộp.



5

Báo cáo hai trục riêng
- A — Tích hợp: các bước, trạng thái, cổng, provenance, lỗi và phục hồi.
- B — Bằng chứng model: phạm vi dữ liệu train, nguồn nhãn, kết quả đánh giá, mức tiếp xúc Gold và hiệu quả gán nhãn.
- Ghi riêng các bất đồng giữa người duyệt và nhãn chuyên gia; không tự phân xử bằng model.
Cổng đạt: kết luận ghi rõ Phase 1A hay 1B; không suy diễn từ pilot một lớp sang cả 7 lớp.



Những điều cần chốt trước khi cấp GPU
1. Mục tiêu lần chạy: ưu tiên kiểm chứng train thật hay ưu tiên phép đo tiết kiệm công? Nếu ưu tiên tích hợp, dùng một seed là hợp lý; nếu ưu tiên hiệu quả, đầu tư vào thiết kế lô đối chứng.
2. Nhánh model: box-only hay box + mask. Đừng thay đổi giữa chừng mà không ghi lại.
3. Ngưỡng quyết định: mốc F1 gộp, giới hạn chất lượng nhãn cuối, mức giảm thời gian tối thiểu có ý nghĩa vận hành, và cách xử lý INCONCLUSIVE.
4. Cỡ lô và tỷ lệ dương/âm: xác định trước; không chọn lô sau khi xem dự đoán model.
5. Gold: ghi nhận chính thức rằng Gold hiện tại đã tiếp xúc trong phát triển; không dùng nó như bằng chứng xác nhận độc lập.
Quyết định cuối của tôi: duyệt có điều kiện cho P12 pilot, không duyệt tuyên bố “đã chứng minh Stage 2 giúp gán nhãn tốt hơn” trước khi có đối chứng công sửa. Với dữ liệu hiện có, bằng chứng mạnh nhất là pipeline Stage 1 đã nối được nhưng cấu hình Qwen point → SAM 3 không hữu ích trong lô B; Stage 2 vẫn cần chứng minh giá trị vận hành bằng một phép đo mới, được thiết kế công bằng và có kiểm soát.