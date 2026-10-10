> **Bản chép** từ `D:\Auto_Label\docs\records\CAL-RPT-025_20261010_LINEVUE_STEP_ANALYSIS_MIGRATION_PLAN.md` @ CAL commit `8fc60d7` (2026-10-10). Liên kết nội bộ (`exp_data/…`, `CLAIM_REGISTER.md`, mã CLM / FID) tra theo [CAL_REFERENCES.md](../../cl02_normative_references/CAL_REFERENCES.md). **Không sửa nội dung bản chép**; bản gốc ở CAL.

# CAL-RPT-025 — LineVue ↔ CAL: phân tích từng công đoạn, tính chất giống / khác, và bảng chuyển hồ sơ (TRƯỚC khi migrate)
ID: CAL-RPT-025 | Version: v0.7 | Status: DRAFT — chờ Andy duyệt; **chưa di chuyển / sao chép file nào** | Date: 2026-10-10 (v0.2: §5b đọc từng ô slide 2 + 3; v0.3: §5c lưu đồ A đúng slide + lưu đồ B tối ưu, truy vết tranh luận; v0.4: §7b hệ thống ISO + kiểm soát AI theo template `D:\ISO_framework`, đổi khuyến nghị thư mục X → Y-ISO; v0.5: §7c đối chiếu file Word của Andy; v0.6: §7d thư mục đích `D:\LineVue_Label` + bản đồ đường dẫn)
Owner: Andy Phan | Author: Claude | Basis: 3 slide James 09/10 đọc trực tiếp (`docs/consultation/LineVue/Flowchart/1.jpg`, `2.jpg`, `3.jpg`, `all.jpg`); 5 câu hỏi Andy phiên 29 (2026-10-10); `PIPELINE LINEVUE.md` (Andy); [CAL-RPT-024](CAL-RPT-024_20261009_NEW_PIPELINE_INTENT_PRODUCT_BRIEF.md) v0.2 (§5b, §5c, §6b — không chép lại, chỉ trỏ); [CAL-RPT-023](CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md) v0.2; CLAIM_REGISTER; `config/fid_registry.json` (V0 2026-10-10); [CAL-PLN-008](CAL-PLN-008_20261006_COLAB_OPEN_SOURCE_VLM_PLAN.md); [CAL-RES-001](CAL-RES-001_20260922_TABLE_S1_STANDARDS_AND_DATASET_SURVEY.md); [CAL-RES-032](CAL-RES-032_20261008_PRODUCTION_LINE_VIDEO_REVIEW.md); [CAL-FID-218](../features/CAL-FID-218_20261006_COLD_START_SIMULATION.md).
Ký hiệu: **(SL)** chữ trên slide · **(A)** Andy nói · **(V0)** đã đo / kiểm trong dự án (có CLM) · **(V1)** nguồn chính · **(V2)** nguồn thứ cấp · **(V3)** suy luận của Claude, cần xác nhận.
Vị trí trong vòng đời: thuộc PA-134 / PA-133 (đã có trong PENDING), là tài liệu phân tích, không phải thí nghiệm, nên không cần đặc tả CAL-EXP. Việc migrate (§7) **chỉ làm sau khi Andy duyệt bảng §7.2** (CLAUDE.md L4: di chuyển file phải hỏi).

![3 slide James 09/10 — Andy đánh số 1–10 ở slide 2](../consultation/LineVue/Flowchart/all.jpg)

## 0. Thông điệp chính (trả lời 5 câu của Andy)
| # | Andy hiểu | Kết luận sau khi đối chiếu | Mức |
|---|---|---|---|
| 1 | Dataset: định nghĩa lớp bất kỳ, dataset bất kỳ, lúc nào cũng được; dữ liệu khách không gộp; là dữ liệu khách hàng công nghiệp mà Kinectrics phục vụ | **Đúng về quy trình.** Slide ghi *"Runs once per class, per project. Client data is never pooled… Classes join the loop at different times."* Slide **không** ghi tên khách hay ngành; "khách công nghiệp của Kinectrics" là vai Andy đóng (A), hợp lý nhưng chưa có chữ James. **Bổ sung:** "không gộp" phải áp cho cả **model** (không lấy checkpoint khách A làm điểm khởi đầu cho khách B) và **cấm dùng Hydro để train model thương mại**: Hydro là CC BY-NC-SA (phi thương mại) → Hydro chỉ làm bộ đề kiểm tra (§1.1) | SL + A + V3 |
| 2 | Build gold set + gold set score = phải định nghĩa tiêu chuẩn kỹ thuật như Table S1? Model LineVue dùng được với mọi dataset nhưng phải khai gold set score vì bước 5 chấm nháp trên gold | **Đúng ý, cần tách thành 3 thứ khác nhau.** Table S1 tương ứng **bước 1 (Define class — "Type")**, không phải gold. Gold (bước 2) là **ảnh đã gán nhãn theo chuẩn đó**. "Gold score" (bước 5) là **luật chấm + ngưỡng good-enough**. Nền tảng chạy được với mọi dataset **khi và chỉ khi** mỗi lớp của mỗi dự án khai đủ 3 thứ này (§1.2) | SL + V0 |
| 3 | Bước 3 VLM: họ muốn Qwen chạy tại chỗ, khác RF-DETR — cần biết vì sao; CAL từng đo Qwen rất thấp; GPT được dùng khi cần nên phải thiết kế song song; Qwen chỉ là một lựa chọn | **Đúng, và lý do là VAI TRÒ chứ không phải so độ chính xác.** Ở bước 3 lớp mới có **0 nhãn**; RF-DETR là detector tập lớp đóng, phải train mới chạy được → không dùng được ở bước này. VLM tìm theo **chữ**, không cần train. Qwen được chọn vì mở trọng số + chạy tại chỗ + trả box / điểm dạng JSON (dữ liệu khách không rời máy). CAL đo Qwen2.5-VL-**3B** chỉ 22,4% (CLM-267), chưa đo bản lớn hơn. → **Thiết kế bước 3 thành nhiều "làn" song song chấm trên gold, chọn theo lớp** (§3) | SL + V0 + V2 |
| 4 | SAM 3 chỉ hợp lỗi to; SAM 2 tiny nhỏ; thiết kế song song hay phân tích mạnh yếu; OBB = vật xoay như cáp | **Một phần cần chỉnh:** số CAL không cho thấy "SAM 3 hợp lỗi TO". SAM 3 nhỉnh ở **lớp dạng khối** (welded, crushed, deposit) và nhóm kích thước **vừa**; kém ở nhóm to và nhỏ; **cả SAM 2 lẫn SAM 3 đều hỏng với vết mảnh dài** (CLM-184 / 185 / 163). → **Chạy song song SAM 2 + SAM 3 trên gold, chọn theo nhóm hình dạng lớp** (§4). **OBB:** đúng là hộp xoay bám vật dài (cáp, thanh), nhưng trên slide OBB **suy ra từ mask** (*Box prompt → mask → OBB*), không phải nhãn vẽ tay → khớp nguyên tắc "nhãn = đường bao" của Andy (§4.4) | SL + V0 |
| 5 | Slide 1 = phần thử nghiệm bằng tay sơ bộ trước khi vào quy trình tự động ở slide 2; ý định CAL cũng vậy; CAL phải thêm phần này (đa detect, đa loại, thử bước đầu rồi mới vào pipeline chi tiết) | **Đúng.** Slide 1 là **phép thử khả thi theo lớp** (người gán gold, máy thử nháp, chấm, quyết chế độ). Slide 3 việc 1–2 (*GPT test ~50 ảnh, xem bằng mắt*; *Qwen benchmark*) chính là làm tay bước 3 của slide 1 trước khi tự động hoá ở việc 3 (*Pipeline Build*). CAL đang làm việc này dưới dạng **thí nghiệm CAL-EXP rời** (Grounding DINO, GPT-6, Qwen, SAM 3…), chưa thành một **công đoạn chuẩn** của pipeline. → Đề xuất **"Giai đoạn 0 — Thử nghiệm theo lớp"** (§5) | SL + V0 + V3 |

**Hệ quả cho việc chuyển thư mục (§7):** phần **giống** (Stage 2 = vòng L1 → L4 → L6 của CAL, chấm, CVAT, hợp đồng dữ liệu) là **code CAL, ở lại CAL**. Phần **khác** là (a) giai đoạn thử nghiệm theo lớp + Stage 1, (b) cấu hình / gold / dữ liệu riêng từng khách, (c) hồ sơ dự án LineVue. Chỉ (b) và (c) đi sang thư mục mới; (a) là code mới của nền tảng, viết trong CAL theo FID **sau cổng D**.

## 1. Câu 1 + 2 — Dataset, định nghĩa lớp, gold set, gold score

### 1.1 Dataset: "bất kỳ dataset, bất kỳ lớp, bất kỳ lúc nào" — nghĩa vận hành
| Tính chất (SL) | Nghĩa vận hành | CAL hôm nay (V0) | Phải có thêm |
|---|---|---|---|
| *per class* | Đơn vị vận hành là **lớp**, không phải cả dataset. Mỗi lớp có trạng thái riêng COLD → STAGE 1 → STAGE 2 | 7 lớp Hydro cố định, cả 7 cùng ở "Stage 2" vì có nhãn chuyên gia; detector production chỉ 1 lớp "defect" (FID-205), 7 lớp chỉ thí nghiệm (CLM-273: RF-DETR 7 lớp tìm 26 / 29 lỗi, gọi đúng loại 23) | Trạng thái theo lớp trong ProjectConfig (FID-114 dự kiến, RPT-024 §5c) |
| *per project* | Mỗi khách một không gian riêng: lớp, gold, nhãn, checkpoint, ngưỡng | Một dataset, đường dẫn cứng ở ~92 / 288 script (RPT-023 §12.3) | Workspace theo dự án + gate chặn đọc chéo (FID-906 dự kiến) |
| *Client data is never pooled* | Không gộp **ảnh**, **nhãn**, và (V3) **model** giữa các khách | Không áp dụng (1 bộ công khai) | Gate `pid`; luật "checkpoint khởi đầu chỉ từ trọng số công khai (COCO…)", không từ khách khác |
| *Classes join the loop at different times* | Lớp mới có thể vào khi lớp cũ đã ở Stage 2 → model Stage 2 phải **thêm lớp** mà không làm hỏng lớp cũ | Chưa có (taxonomy cố định) | Luật thêm lớp: lớp mới chạy cold start riêng; khi lớp đủ nhãn mới đưa vào lượt train lại; chấm lại **mọi** lớp cũ trên gold của chúng (FID-703 mở rộng theo lớp) |
| Loại dữ liệu khách (V3) | Ảnh chụp rời, khung video (camera dây chuyền, drone đường dây), ảnh xám nhiều camera | Video Hydro → chia theo **lỗi vật lý** (`anomaly_id`) vì khung kề nhau gần trùng (cosine 0,93–0,99, CAL-EXP-009) | Khai **đơn vị độc lập** của dữ liệu trong ProjectConfig: lỗi vật lý / vị trí mét trên cáp (RES-032) / sản phẩm. Gold và Stage 1 phải tách theo đơn vị này, không theo khung |

**Về Kinectrics (A / V3):** Andy đóng vai khách Kinectrics (Andy 09/10). Slide không nêu khách; *"GPT only if data is public"* cho thấy James dự tính có dữ liệu **không công khai** → đúng hình dữ liệu khách công nghiệp. LineVue là gì (bộ dữ liệu hay sản phẩm, ngành nào) vẫn **chưa xác minh** (TP-027).

**Hydro trong dự án mới — [sửa v0.7 theo Andy "8.4"]:** Hydro **phải dùng**. James đã chỉ định Hydro là dataset chính để đo / KPI (CLM-118, V1: `Reply.md` dòng 13–15, 61–67). Vì vậy LineVue Phase 1 dùng Hydro theo hai cách:
- **bộ dữ liệu thử chính:** chạy trọn pipeline, kể cả train model thử nghiệm trên Hydro;
- **bộ đề có đáp án:** SP0, FID-218.

Hydro là **CC BY-NC-SA 4.0** (V0 `D:\Auto_Label\data
aw\CableInspect-AD\license.txt`; mục 1.k: *NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation*). Ràng buộc **duy nhất** còn lại: model / nhãn sinh ra từ Hydro **không giao cho khách làm sản phẩm thương mại**, và **không làm checkpoint khởi đầu** cho model thương mại. Hai việc này chỉ được làm khi James / bên pháp lý xác nhận. Đây là diễn giải licence của Claude (V3), không phải ý kiến pháp lý → hỏi James (thêm vào TP-027). Ghi vào H6. **[Andy 2026-10-10: "gỡ bỏ strict cho Hydro rồi mà" → KHÔNG đặt ràng buộc / gate cho Hydro trong LineVue; licence CC BY-NC-SA chỉ ghi làm thông tin trong dataset card / H6, Andy quyết cách dùng]**

**Nguồn dữ liệu Hydro (A, Andy 10/10, nói lại cho rõ):** "trong dataset của Hydro thì họ ghi công khai, nhưng tài liệu này tôi nhận từ Kinectrics; tôi không tìm thấy trên Kaggle; nghĩa là tài liệu này Hydro công bố rộng rãi". Tức là:
- Hydro-Québec **công bố công khai** bộ dữ liệu (kèm `license.txt` CC BY-NC-SA 4.0, V0).
- Andy **nhận bộ dữ liệu qua Kinectrics**; bộ này không có trên Kaggle.
- Đây là dữ liệu **thuộc ngành điện lực mà Kinectrics phục vụ**.

→ Chính sách dữ liệu **giữ như cũ**: Hydro là **dữ liệu công khai**, được dùng với GPT / Colab theo đúng luật slide (*GPT only if data is public*). Ràng buộc duy nhất vẫn là **phi thương mại** (NC). Ghi kênh nhận "qua Kinectrics" vào dataset card / H6 để truy nguồn.

*[Sửa trong phiên: bản v0.7b có một ADVISORY "Hydro không công khai → restricted". Đó là Claude đọc sai câu "Hydro không tìm thấy ở bên ngoài" của Andy. Andy đã nói lại, nên ADVISORY đó **rút lại** (CA-124).]* Bộ dữ liệu trong dự án vẫn kèm `license.txt` CC BY-NC-SA 4.0 (V0), nên ràng buộc phi thương mại ở trên vẫn áp dụng, dù dữ liệu đến qua kênh nào. **Hệ quả:** dữ liệu ngành thì càng không chép đi nơi khác. LineVue chỉ đọc tại chỗ qua `CAL_REFERENCES.md` (§7d.3).

### 1.2 Gold set có phải "Table S1"? — Ba thứ khác nhau, đều phải khai
| Thứ | Là gì | Bước slide | Ví dụ ở Hydro (V0) | Khai ở đâu (đề xuất) |
|---|---|---|---|---|
| **(a) Chuẩn lớp** — "Table S1 của khách" | Định nghĩa bằng lời: lỗi trông thế nào, phân biệt với lớp gần, ngưỡng mức độ (nếu có), nhóm hình dạng (khối / mảnh-dài), ảnh mẫu (anchors), prompt | **1 Define class** (*Type, anchors, prompts*) | Table S1 = taxonomy 7 lớp của chuyên gia Hydro-Québec, **đồng thuận nội bộ, không phải chuẩn ISO / IEEE** (CAL-RES-001 §1.1, V2); chuẩn chính thức của CAL ở CAL-DSC-001 §5 | ProjectConfig theo lớp, có phiên bản (RPT-024 §6b (2)) |
| **(b) Gold set** | Ảnh đã gán nhãn **đúng theo (a)**, do người có thẩm quyền của khách gán; **không bao giờ train** | **2 Build gold set** | Nhãn chuyên gia trên tập test cố định / holdout v0.3 (FID-102 §12; chỉ chuẩn Hydro — PA-132) | `data/projects/<pid>/gold/<v>/` (ngoài git) + sha256 |
| **(c) Luật chấm + ngưỡng good-enough** | Đơn vị đếm, chỉ số, ngưỡng PASS / FAIL / INCONCLUSIVE theo lớp, chốt **trước** khi chấm | **5 Good enough?** (*Score the drafts on the gold set*) | GOV-004 (đơn vị lỗi vật lý), FID-601 (mask theo hình dạng), FID-611 (mức bằng chứng) | ProjectConfig theo lớp (RPT-024 §6b (1)) |

**Trả lời trực tiếp:** Andy đúng ở chỗ **nền tảng không gắn với dataset nào**; cái làm nó chạy được cho một dataset mới là **"hợp đồng lớp" = (a) + (b) + (c)**. Thiếu (a) thì người gán gold mỗi người hiểu một kiểu (gold mất giá trị). Thiếu (c) thì bước 5 không có câu trả lời YES / NO. Slide chỉ vẽ (b) và nói (c) bằng một dòng; (a) nằm trong chữ "Type".

**Phát hiện thêm (V3, từ luật CAL):** slide ghi *"Gold set scores every model, now and later"* và Stage 2 *"Kept if better on the gold set"*. Nếu cùng một gold dùng để **chọn** model sau mỗi lần train lại, sau nhiều vòng gold thành tập **chọn** (lạc quan dần) — CAL đã gặp đúng rủi ro này và có luật "test không dùng để chọn ngưỡng", holdout v0.3 chỉ đọc một lần (PA-131, CT-137). **Đề xuất:** chia gold mỗi lớp làm hai, theo đơn vị độc lập:
- **gold-dev:** dùng cho bước 5 và quyết định giữ / bỏ model ở Stage 2; mọi lần đọc ghi nhật ký.
- **gold-lock:** chỉ đọc ở mốc bàn giao (vd. trước khi giao model / nhãn cho khách); làm mới khi khách thêm dữ liệu.

Cần James / khách xác nhận cỡ gold (slide không nêu; "~50 images" ở slide 3 là cỡ thử GPT, không phải gold — RPT-024 §2).

## 2. Bảng công đoạn chi tiết: tính chất, đầu vào / ra, đối chiếu CAL
Màu trên slide (SL, chú thích dưới slide 2–3): vàng = VLM · xanh dương = segmentation · cam = người · xanh lá = training · nét đứt = quyết định.

| # | Công đoạn (SL) | Tính chất | Vào → Ra | CAL tương ứng (V0) | Giống / khác | Thêm gì cho CAL |
|---|---|---|---|---|---|---|
| C1 | 1 Define class | Người (khách + chuyên gia) | mô tả lớp → chuẩn lớp (a) có phiên bản | Table S1 / CAL-DSC-001 §5 (cố định, 1 lần) | **Khác**: CAL viết 1 lần cho 7 lớp; LineVue mỗi lớp mới một lần, lúc nào cũng có | Mẫu "chuẩn lớp" + ProjectConfig (FID-114) |
| C2 | 2 Build gold set | Người | ảnh khách + (a) → gold (b) | Nhãn chuyên gia Hydro có sẵn; tách theo `anomaly_id` | **Khác nguồn, giống luật** (không train, tách theo đơn vị độc lập) | Gold builder theo lớp (FID-612); gold-dev / gold-lock (§1.2) |
| C3 | 3 VLM finds items | VLM, không train | ảnh + prompt → box / điểm | **Chỉ thí nghiệm**: GPT-6 72,1% (CLM-262), GPT-4o 7,0% (CLM-266), Qwen-3B 22,4% (CLM-267), InternVL-2B 3,1% (CLM-269), Grounding DINO 1,4–9,4% (CAL-EXP-014) | **Khác hẳn** — CAL không cần bước này vì có nhãn | Làn VLM song song (§3), FID-220 |
| C4 | 4 SAM 3 makes masks | Segmentation, không train | box / điểm → mask → OBB | SAM 2 tiny dự phòng (FID-204 DONE); SAM 3 chỉ đo (CLM-184 / 185 / 282); Mask2Former train (FID-211) là mask chính | **Cùng vai trò, khác model** | Làn mask song song (§4); OBB suy ra (FID-508) |
| C5 | 5 Good enough? | Quyết định | nháp + gold → PASS / FAIL / INCONCLUSIVE | Lõi chấm FID-601, mức bằng chứng FID-611 | **Giống lõi chấm**, khác cách dùng (cổng chọn chế độ) | Cổng theo lớp (FID-613) |
| C6 | YES: VLM + SAM 3 draft / NO: People label | Người + máy | → chế độ Stage 1: "sửa nháp" hoặc "gán từ đầu" | CVAT tự host (FID-501…505), SAM 2 tương tác (FID-506) | **Giống công cụ** | Chế độ gán từ đầu (sửa đặc tả 502) |
| S1 | Next batch | Dữ liệu | lô ảnh mới | Không có (dùng nhãn có sẵn); FID-218 có hàm chọn khung (chưa chạy) | **Khác** | Chọn lô theo đơn vị độc lập + ưu tiên ca khó (FID-218 `select`) |
| S2–S3 | VLM finds items → SAM 3 masks | như C3–C4 trên lô | → nháp | — | **Khác** | Dùng lại làn đã chọn ở C5 cho đúng lớp đó |
| S4 | People verify (*Fix drafts in CVAT; labels saved*) | Người | nháp → nhãn `reviewed` | L4 CVAT push / pull / reconcile / export | **Giống** | `label_role = reviewed` (D.2 đã code, chờ test) |
| S5 | Enough labels to train? (*e.g. [__] images*) | Quyết định | đếm nhãn → YES / NO | Đo dữ liệu đủ theo lớp FID-113 (APPROVED); 44 box / lớp ≈ GPT-6 (CLM-262) | **Gần giống**: CAL có phép đo, slide để trống | Ngưỡng N lấy từ FID-218 + FID-113, không đặt tay |
| S6 | Train model v1 (*On all verified labels*) | Training | nhãn duyệt → model v1 | RF-DETR Small (FID-205) + Mask2Former (FID-211), train lại FID-701 / 702 | **Giống** | — |
| S7 | Model drafts (*boxes and masks*) | Model | ảnh → box + mask | L1 production: RF-DETR → Mask2Former, SAM 2 dự phòng | **Giống** | — |
| S8 | People verify | Người | như S4 | như S4 | **Giống** | — |
| S9 | Retrain due? (*N new labels since last train*) | Quyết định | đếm nhãn mới | Train lại theo kế hoạch, chưa tự kích hoạt (FID-703 PARTIAL) | **Khác nhỏ** | Kích hoạt theo N (sửa đặc tả 703) |
| S10 | YES Retrain (*Kept if better on the gold set*) | Training + quyết định | model mới vs cũ trên gold | Luật thay checkpoint FID-703 trên tập cố định | **Giống** | Chấm **theo lớp** + gold-dev / gold-lock |
| A1 | Slide 3 · 1 LineVue GPT Test (~50 ảnh, xem bằng mắt) | Thử tay | 50 ảnh → nhận xét | GPT-6 trên Hydro có **số** (CLM-158, 262, 263, 265) | **Giống mục đích**; CAL chấm bằng số | Đề xuất gán gold tối thiểu cho 50 ảnh để có số, không chỉ xem bằng mắt |
| A2 | Slide 3 · 2 Open Source Models (Qwen family, chạy tại chỗ, so box với model độc quyền) | Thử tay | → bảng so | CAL-PLN-008 (DRAFT): Qwen2.5-VL-7B trên Colab, cùng 579 khung | **Giống** | Duyệt + chạy PLN-008 |
| A3 | Slide 3 · 3 Pipeline Build (một người dùng, vòng auto-label lõi, hạ tầng Phase 1) | Xây dựng | → bản chạy được | Lõi CAL L0–L6 + Orchestrator | **Giống phần lõi** | Phần đầu vào (C1–C6, S1–S5) |

**Đọc bảng:** 18 dòng → **10 giống / gần giống** (C5, C6, S4–S10, A3 phần lõi); **6 khác**, đều nằm **trước khi có model** (C1–C4, S1, S2–S3); **2 dòng thử tay** (A1, A2) CAL đã làm dưới dạng thí nghiệm. Khớp kết luận RPT-024 §5c: LineVue = CAL + phần đầu vào.

## 3. Câu 3 — VLM: vì sao Qwen tại chỗ, vì sao không phải RF-DETR, và thiết kế làn song song

### 3.1 VLM và RF-DETR không cạnh tranh nhau — khác vai
| | VLM (Qwen, GPT…) | RF-DETR (detector) |
|---|---|---|
| Cần nhãn để chạy? | **Không** — tìm theo prompt chữ | **Có** — phải train trên box của lớp đó |
| Dùng ở | Cold start (C3) + Stage 1 (S2) — lúc lớp có 0 nhãn | Stage 2 (S6–S7) — khi đã đủ N nhãn |
| Độ chính xác trên lỗi chuyên ngành (V0 Hydro, 579 khung val) | GPT-6 72,1% · Qwen2.5-VL-3B 22,4% · GPT-4o 7,0% · InternVL3-2B 3,1% (CLM-262 / 267 / 266 / 269) | RF-DETR full 80,6%; **chỉ 44 box / lớp đã 72,1% = GPT-6** (CLM-262) |
| Chi phí | GPT: ~2.600 token vào / khung, hết credit 2 lần (CLM-268, RPT-018); Qwen tại chỗ: 3,6 s / khung, 2,9 GB VRAM, 0 phí (CLM-267) | ~0,12 s / khung, GPU 6 GB tại chỗ (RPT-018) |
| Dữ liệu ra ngoài? | GPT: **có** (API) → chỉ khi dữ liệu công khai (SL); Qwen: **không** | Không |

→ Lý do slide chọn "Qwen locally": ở bước chưa có nhãn chỉ VLM chạy được; trong VLM thì **chỉ loại mở trọng số chạy tại chỗ** mới tuân luật dữ liệu khách không rời máy; James cũng yêu cầu "focus next on open-source models" (email 06/10, trích trong CAL-PLN-008). Họ Qwen-VL trả box / điểm dạng JSON và có nhiều cỡ (V2: model card; licence **khác nhau theo cỡ** — bản 7B Apache-2.0 đã đọc 05/10, bản 72B licence riêng — CAL-PLN-008 §2).

### 3.2 Vì sao CAL đo Qwen thấp — và chưa đo đủ
- Bản đo là **Qwen2.5-VL-3B, nén 4-bit**, vừa GPU 6 GB (CLM-267). Bản 7B / 32B / 72B **chưa đo** (cần GPU lớn hơn → PLN-008 Colab). Thế hệ Qwen mới hơn 2.5 (V3: có thể đã có, chưa kiểm model card) cũng chưa đo.
- **Rất nhạy prompt:** prompt v1 → 0 box / 579 khung; prompt v2 → 22,4% (CLM-267).
- **Không có điểm tin cậy** (mọi box 0,5) → không xếp hạng / không chọn ngưỡng được; AP vô nghĩa (CLM-267). Đây là điểm yếu cấu trúc cho cổng good-enough.
- **Bằng chứng ngoài cùng chiều:** benchmark RF100-VL ghi Grounding DINO và Qwen2.5-VL dưới 2% zero-shot ở ảnh y tế khó (CLM-018, V1) → VLM yếu ở miền chuyên ngành là hiện tượng chung, không riêng cáp.
- **Kết luận:** "Qwen thấp" mới đúng cho bản 3B trên lỗi cáp. Câu hỏi của slide 3 việc 2 vẫn mở → chạy PLN-008 trước khi chốt làn VLM tại chỗ.

### 3.3 Thiết kế: bước 3 = nhiều làn, chọn theo lớp bằng gold (V3 đề xuất)
| Làn | Model | Điều kiện bật | Ghi chú |
|---|---|---|---|
| V-Q | Qwen-VL (cỡ theo GPU: 3B tại chỗ, 7B+ trên máy lớn) | luôn được (tại chỗ) | prompt có phiên bản, chọn trên anchors, **không dò trên gold** |
| V-G | GPT (bản tốt nhất đã đo: GPT-6 Astra) | **chỉ khi** ProjectConfig `data_policy = public` hoặc khách cho phép bằng văn bản | gate chặn gọi API khi `on-prem` (RPT-023 §11) |
| V-O | VLM mở khác (InternVL bản lớn…) | tuỳ chọn | InternVL-2B 3,1% → không ưu tiên |
| V-S3 | SAM 3 nhận **chữ + ảnh mẫu** (tìm mọi vật theo khái niệm) | tuỳ chọn, licence Meta (§4.2) | Trên COCO, thêm 1 ảnh mẫu nâng AP+ từ 58,8 (chỉ chữ) lên 78,1 (CLM-012, V1) → hợp với "anchors" của bước 1; trên Hydro chỉ chữ "broken strand" rất kém (P 10,4% / R 4,3%, CAL-EXP-017) |
| V-F | **Few-shot detector train trên anchors** (RF-DETR) | khi lớp có ≥ vài chục anchors **không thuộc gold** | V0: 44 box / lớp ≈ GPT-6 (CLM-262) → có thể "nhảy" Stage 1 sớm; đây là cách CAL đọc kết quả của chính mình |

**Cách chọn:** mỗi làn chạy trên gold-dev của lớp, chấm cùng luật (c); bước 5 chọn làn tốt nhất **theo lớp** (vd. lớp khối dùng V-Q + SAM, lớp mảnh dùng V-F). Chi phí thêm thấp vì gold nhỏ. Kết quả mỗi lần chấm ghi RunRecord.

## 4. Câu 4 — SAM 3 và SAM 2: mạnh / yếu, thiết kế song song, OBB

### 4.1 Số đo CAL (cùng 101 mask chuyên gia val, box chuyên gia làm prompt)
| Phép đo | SAM 2 tiny | SAM 3 | Nguồn |
|---|---|---|---|
| IoU TB, đủ val | **0,597** | 0,587 | CLM-184 |
| Theo lớp — **khối** welded / crushed / deposit | 0,79 / 0,61 / 0,83 | **0,84 / 0,63 / 0,84** | CLM-184 |
| Theo lớp — broken / bent / spaced | **0,78 / 0,53 / 0,55** | 0,70 / 0,44 / 0,50 | CLM-184 |
| Lớp **mảnh dài** long scratch | 0,32 | 0,34 | CLM-184 — cả hai hỏng: tô tràn cả box, rộng hơn thật 9–36 lần (CLM-163) |
| Theo kích thước box: nhỏ / vừa / to | **0,778** / 0,538 / **0,480** | 0,740 / **0,581** / 0,443 | CLM-185 — SAM 3 chỉ hơn ở nhóm **vừa** |
| Làm mịn mask của model đã train | kém hơn Mask2Former | **kém hơn cả SAM 2** | CLM-281 / 282 |
| Làm ý kiến thứ hai (cùng 382 box) | 0,447 | 0,438 | CLM-284 (Mask2Former train: 0,537) |
| Tìm lỗi chỉ bằng chữ (1 prompt) | — (không có chức năng này) | P 10,4% / R 4,3% | CAL-EXP-017 |

**Đọc:** câu "SAM 3 chỉ hợp lỗi to" **không được số CAL ủng hộ**. Đúng hơn: SAM 3 nhỉnh ở **lỗi dạng khối, gọn**; SAM 2 tiny nhỉnh ở lỗi sợi / đứt / cong; **lỗi mảnh dài thì cả hai đều không dùng được** — chỉ model đã train (Mask2Former) hoặc người vẽ mới làm được. Giới hạn: "kích thước" ở CLM-185 là diện tích **box**, không phải diện tích lỗi.

### 4.2 Tính chất khác (ngoài độ chính xác)
| Tính chất | SAM 2 (tiny) | SAM 3 |
|---|---|---|
| Licence | Apache-2.0 | Meta SAM License, phải xin quyền tải; có khoản cấm ITAR / Trade Controls (CLM-013, CLM-014, V1) |
| Môi trường | chạy trong env hiện tại | README đòi Python ≥ 3.12, PyTorch ≥ 2.7, CUDA ≥ 12.6 (CLM-013) |
| CVAT tự host (Community) | Có (FID-506 dùng) | Changelog chỉ ghi CVAT Online / Enterprise; bản Community chưa thấy (CLM-021, V1) |
| Chức năng riêng | box / điểm → mask; theo dõi video | thêm **prompt khái niệm** (chữ + ảnh mẫu) tìm mọi vật (CLM-012) — có thể gộp bước 3 + 4 |
| Cỡ | nhỏ, nhanh | ~850M tham số (CLM-013) |

### 4.3 Thiết kế: bước 4 = hai làn song song, chọn theo nhóm hình dạng lớp
- **M-S2 (mặc định):** SAM 2 — licence sạch, chạy trong CVAT Community, tốt hơn ở lớp sợi / đứt.
- **M-S3 (tuỳ chọn):** SAM 3 — bật khi licence được chấp nhận cho dự án đó; tốt hơn ở lớp khối; đồng thời là làn tìm vật V-S3 (§3.3).
- **Lớp mảnh dài:** không tin mask SAM ở cold start → bước 5 sẽ FAIL → **gán từ đầu** (đúng nhánh NO của slide) hoặc nhảy sớm sang model train (V-F + Mask2Former). Nhóm hình dạng khai ở chuẩn lớp (a).
- Cả hai làn chạy trên gold-dev, chọn theo lớp như §3.3. Không dùng SAM để làm mịn mask model (CLM-282).

### 4.4 OBB
- **Đúng ý Andy:** OBB (oriented bounding box) = hộp chữ nhật **xoay theo trục vật**, hợp với vật dài thẳng như cáp, thanh, dây.
- **Trên slide OBB đi sau mask** (*Box prompt → mask → OBB*): OBB **suy ra** từ mask (hình chữ nhật xoay nhỏ nhất bao mask), không vẽ tay → **không trái** nguyên tắc "nhãn = đường bao hình dạng, không dùng khung xéo làm nhãn" (Andy 08/10). Mask là bản gốc, OBB là định dạng xuất cho model downstream cần OBB.
- **Số CAL:** so với mask chuyên gia, box thẳng IoU 0,20 · 1 khung xéo 0,42 · khung xéo theo đoạn 0,44 · mask 0,63 (CLM-258) → OBB tốt hơn box thẳng nhiều nhưng vẫn kém mask, nhất là vết cong.
- **Bẫy đã gặp:** quy ước chiều xoay sai làm độ phủ mask tụt 0,974 → 0,333 (CLM-335 c); cắt box rồi mới xoay sai ở 6 box (CLM-334). → Xuất OBB phải ghi quy ước góc (FID-101 M2, FID-508 dự kiến).

## 5. Câu 5 — Slide 1 là thử nghiệm tay trước khi tự động: đề xuất "Giai đoạn 0" cho CAL
**Đối chiếu:** CAL đã làm đúng tinh thần slide 1 nhưng **rời rạc, theo từng thí nghiệm**:

| Việc thử của slide | CAL đã làm (V0) | Còn thiếu để thành công đoạn chuẩn |
|---|---|---|
| Định nghĩa lớp | Table S1 / DSC-001 §5 | mẫu chuẩn lớp có phiên bản, mỗi lớp mới |
| Gold | tập cố định + holdout v0.3 | gold theo lớp, gold-dev / gold-lock |
| Thử VLM | CAL-EXP-014 (Grounding DINO), 016 / 051 / 052 (GPT-6), 053 (GPT-4o), 054 (Qwen, InternVL) | một script chạy mọi làn trên gold, cùng luật chấm |
| Thử mask không train | CAL-EXP-020 / 025 / 063 / 064 (SAM 2, SAM 3, HQ-SAM) | như trên |
| Chấm / quyết | GOV-004, FID-601, FID-611 | cổng PASS / FAIL / INCONCLUSIVE theo lớp |
| Bao nhiêu nhãn thì train | FID-113, FID-218 (chưa chạy) | ngưỡng N theo lớp |

**Đề xuất (V3, chờ Andy):** đặt tên chung **"Giai đoạn 0 — Thử nghiệm theo lớp"** = slide 1 + slide 3 việc 1–2. Với **mọi dataset mới** (khách hoặc Hydro lớp mới):
1. EDA dataset (CAL-GOV-003) + khai đơn vị độc lập (lỗi vật lý / mét / sản phẩm).
2. Chuẩn lớp (a) → gold (b) → luật chấm (c), chốt trước.
3. Chạy song song các làn VLM (§3.3) × làn mask (§4.3) trên gold-dev.
4. Bước 5 theo lớp → chọn làn + chế độ Stage 1 → ghi kết quả thành CAL-EXP + CLM như hiện nay.
5. Lớp vào Stage 1 / Stage 2; lớp mới đến sau lặp lại Giai đoạn 0 cho riêng nó.

**Hydro trong khung này:** 7 lớp Hydro đi tắt thẳng Stage 2 vì có nhãn chuyên gia. Muốn chứng minh Giai đoạn 0 hoạt động thì **giả lập** trên Hydro (giấu nhãn, coi như lớp mới) — đó chính là FID-218 (đo mask) cộng thêm đường cong cho detector (dùng lại hàm của FID-113). Đây là SP0 trong RPT-024 §5.

**Không đổi thứ tự L0…L6:** Giai đoạn 0 gắn vào L0 (cấu hình, gold), L1 (chế độ zero-shot), L5 (cổng). Thêm chế độ mới cho L1 / L5 / L6 là thay đổi kiến trúc → cần CAL-DEC-008 (PA-134 câu 7).

## 5b. Slide 2 và slide 3 — đọc từng ô, đối chiếu cách hiểu của Andy, so với auto-label CAL hiện nay (v0.2, Andy hỏi phiên 29 lần 2)

### 5b.1 Chữ trên slide 2, chép nguyên văn theo số Andy đánh (SL, đọc lại `2.jpg` 2026-10-10)
| Số | Ô trên slide | Mũi tên ra |
|---|---|---|
| Tiêu đề Stage 1 | *STAGE 1 · No pre-label model yet: VLM + SAM 3 draft (or people label from scratch, if cold start failed)* | — |
| 2.1 | *Next batch — Of client images* | → 2.2 |
| 2.2 | *VLM finds items — Qwen local; GPT if public* | → 2.3 |
| 2.3 | *SAM 3 masks — Box → mask → OBB* | → 2.4 |
| 2.4 | *People verify — Fix drafts in CVAT; labels saved* | → 2.5 |
| 2.5 | *Enough labels to train? — e.g. [__] images* | NO: *next batch, repeat Stage 1* → 2.1 · YES → 2.6 |
| Tiêu đề Stage 2 | *STAGE 2 · The pre-label model drafts, and is retrained as verified labels grow* | — |
| 2.6 | *Train model v1 — On all verified labels* | → 2.7 |
| 2.7 | *Model drafts — Pre-label model: boxes and masks* | → 2.8 |
| 2.8 | *People verify — Fix drafts in CVAT; labels saved* | → 2.9 |
| 2.9 | *Retrain due? — N new labels since last train* | NO: *next batch, repeat Stage 2* → 2.7 · YES → 2.10 |
| 2.10 | *YES · Retrain — Kept if better on the gold set* | → 2.7 |

### 5b.2 Từng câu hỏi của Andy
| # | Andy hiểu | Slide nói (SL) | Kết luận |
|---|---|---|---|
| 2.1–2.3 | Ảnh đã được detect + mask (ở slide 1) nhưng chưa có nhãn; vì sao qua VLM + SAM 3 **lần nữa**? Double check? | Slide 1 bước 3–5 chạy nháp **trên gold set** (*Score the drafts on the gold set*) — gold là "*a small set*". Ô 2.1 là *Next batch — Of client images* | **Không phải chạy lại, không phải double check.** Slide 1 chỉ thử trên **tập nhỏ (gold)** để biết công cụ có dùng được không. Stage 1 áp **cùng công cụ đó** lên **lô ảnh mới** của khách — ảnh chưa từng qua máy. Nếu slide 1 trả NO thì Stage 1 **bỏ** 2.2–2.3, người gán từ đầu (tiêu đề Stage 1: *or people label from scratch, if cold start failed*) |
| 2.4 | Gán nhãn bằng tay? Có thể họ chưa ghi; công đoạn này phải là auto-label rồi người verify | *People verify — Fix drafts in CVAT; labels saved* | **Andy đúng:** 2.4 **là** auto-label + người sửa. Máy nháp (2.2–2.3), người sửa nháp trong CVAT; chỉ gán tay khi cold start FAIL. *labels saved* = nhãn đã duyệt được cất vào **kho nhãn train** (không phải gold) |
| 2.5 | Chưa đủ nhãn thì quay lại từ đầu làm lại | NO → *next batch, repeat Stage 1* | **Không làm lại.** Quay về 2.1 để lấy **lô mới**; nhãn đã duyệt giữ nguyên và **cộng dồn**. Vòng chạy tới khi kho đủ N ảnh. Slide để trống N (*[__] images*) |
| 2.6 | Đủ nhãn → train model v1 = dùng lại chính model LineVue hoàn thiện để pretrain | *Train model v1 — On all verified labels* | **Không phải dùng lại VLM.** v1 là **model chuyên dụng đầu tiên của dự án** (detector + mask, slide không nêu tên), train trên **toàn bộ** nhãn đã duyệt ở Stage 1. Điểm khởi đầu trọng số slide không nói; thông lệ (V3) là trọng số công khai (COCO). Ở CAL: RF-DETR Small + Mask2Former fine-tune từ COCO (FID-205 / 211) |
| 2.7 | Vì sao pre-label nữa — kiểm tra lại công đoạn trước? Dùng model nào? | *Model drafts — Pre-label model: boxes and masks* | **Không kiểm lại công đoạn trước.** Từ đây **model v1 thay VLM + SAM 3** để nháp **lô mới** (mũi tên NO của 2.9 ghi *next batch*). Model = model vừa train ở 2.6 (rồi các bản train lại ở 2.10). Lý do thay: model train trên dữ liệu của chính khách chính xác + rẻ + nhanh hơn VLM — số CAL: RF-DETR 44 box / lớp = GPT-6 (72,1%), đủ dữ liệu 80,6% (CLM-262); chỉ 9 lỗi vật lý đã đạt 72,6% (~90% của đầy đủ, CLM-221) |
| 2.8 | People verify chính thức = double check | *People verify — Fix drafts in CVAT; labels saved* | **Là lượt duyệt duy nhất của lô mới**, giống hệt 2.4; chỉ khác người sửa nháp của model thay vì nháp của VLM. Không duyệt lại nhãn cũ. "Kiểm tra kép" chỉ đúng theo nghĩa **máy nháp → người quyết** ở mọi ảnh |
| 2.9 | Ý đồ anh ta muốn thêm là gì? | *Retrain due? — N new labels since last train* | **Cổng tiết kiệm train lại:** đếm số nhãn mới duyệt kể từ lần train trước; chưa đủ N → tiếp tục nháp lô mới bằng model hiện tại (về 2.7); đủ N → train lại. Ý đồ: model **tự tốt dần theo dữ liệu**, nhưng không train sau mỗi lô (tốn GPU). CAL chưa có cổng tự động này (FID-703 PARTIAL, train lại theo kế hoạch) |
| 2.10 | Là kết thúc; lưu vào gold set, dùng chính dataset này quay lại 2.7 | *YES · Retrain — Kept if better on the gold set* → mũi tên về 2.7 | **Không phải kết thúc và không lưu vào gold.** 2.10 = train lại trên **toàn bộ** nhãn đã duyệt (cũ + mới), chấm model mới và model đang dùng **trên gold**, **giữ cái tốt hơn**, rồi quay về 2.7 nháp lô tiếp. Gold **không đổi** (slide 1: *never used for training*). Slide **không vẽ điểm kết thúc**: vòng chạy tới khi hết ảnh của khách hoặc model đủ tốt — điều kiện dừng **chưa được định nghĩa** (khoảng trống, hỏi James) |

### 5b.3 Gold set và "dataset tích luỹ" là HAI tập khác nhau
Slide nhắc gold **4 lần** (V0 đếm trên 3 ảnh): slide 1 ô 2 (*never trained on*), ô 5 (*Score the drafts on the gold set*), ghi chú (*Gold set scores every model, now and later. It is never used for training*); slide 2 ô 2.10 (*Kept if better on the gold set*). Kho nhãn train được nhắc **3 lần** bằng chữ khác: *labels saved* (2.4, 2.8), *On all verified labels* (2.6), *as verified labels grow* (tiêu đề Stage 2).

| | Gold set | Kho nhãn đã duyệt (dataset tích luỹ) |
|---|---|---|
| Ai tạo | Người gán từ đầu, ở slide 1 bước 2 | Máy nháp + người sửa, ở 2.4 và 2.8 |
| Cỡ | nhỏ (*a small set*) | lớn dần theo từng lô |
| Có đổi theo thời gian? | **Không** — "*now and later*" nghĩa là **cùng một thước đo** cho mọi model, để so được với nhau | **Có** — tăng sau mỗi lô |
| Dùng để | chấm: cổng good-enough (slide 1 ô 5) và giữ / bỏ model (2.10) | train: model v1 (2.6) và mọi lần train lại (2.10) |
| Ở CAL | tập test cố định / holdout v0.3 (nhãn chuyên gia, chỉ đọc theo luật — PA-131 / 132) | nhãn chuyên gia train + nhãn `reviewed` từ CVAT (FID-503 / 505 / 701; `label_role` D.2) |

**Andy đúng một nửa:** James nhấn mạnh gold vì nó là **thước đo cố định** — nếu thước đo đổi thì không biết model mới tốt lên thật hay không. "Dataset tích luỹ theo thời gian" là **kho nhãn đã duyệt**, không phải gold. Gold chỉ **thêm** khi có **lớp mới** (mỗi lớp có gold riêng — slide 1 *per class*), hoặc làm mới có chủ đích (gold-lock, §1.2).

### 5b.4 Metadata kỹ thuật của lỗi: slide KHÔNG có — điểm mạnh CAL nên mang sang
**Andy đúng:** ba slide không nhắc metadata nào ngoài *Type, anchors, prompts* (slide 1 ô 1). Không có: định nghĩa / mức độ lỗi, nguồn gốc ảnh, ai duyệt nhãn nào, phiên bản lớp, đơn vị lỗi vật lý.

| Metadata cần | Slide | CAL đã có (V0) |
|---|---|---|
| Định nghĩa lớp + mức độ (kiểu Table S1) | chỉ chữ "Type" | Table S1 / CAL-DSC-001 §5 (7 lớp, ngưỡng tỉ lệ theo bề rộng sợi) |
| Nhóm hình dạng (khối / mảnh-dài) | không | đo theo hình dạng FID-601; quyết định công cụ mask (§4) |
| Nguồn ảnh: cáp / video / khung / vị trí | không | manifest FID-101 (`cable_id`, video, khung), RES-032 đề xuất vị trí mét cho dây chuyền |
| Đơn vị lỗi vật lý (một lỗi qua nhiều khung) | không | `anomaly_id` / `defect_ids`, đếm theo GOV-004 §1 |
| Vai trò nhãn: gold / train / chưa duyệt / pseudo | ngầm ("never trained on") | `label_role` + provenance (D.2, đã code, chờ test CT-139) |
| Ai duyệt, sửa gì, khi nào | *labels saved* | FID-503 ghi trạng thái từng nhãn (EDITED / ACCEPTED / ADDED / REJECTED — CLM-220) |
| Hình học hộp xoay + quy ước góc | OBB (không nói quy ước) | M2 + `cal_src_*` (FID-101 §11, CLM-334 / 335) |
| Lỗi dữ liệu (ảnh hỏng, nhãn trùng, mask rỗng) | không | registry `data_issues.json` + gate (FID-106 / 112) |
| Nhật ký mỗi lần chạy / chấm | không | RunRecord qua Orchestrator; nhật ký đọc gold (đề xuất §1.2) |

→ Đề xuất (V3): metadata là **phần CAL đóng góp** vào LineVue; khai trong chuẩn lớp (a) + manifest. Hỏi James: khách có bảng định nghĩa / mức độ lỗi riêng không (thêm vào câu hỏi RPT-023 §9).

### 5b.5 Slide 3 — đọc từng ô (SL) và so với CAL
Chú thích màu slide 3: *yellow = VLM / GPT · blue = open-source models · orange = pipeline implementation*.

| Việc | Chữ trên slide | Andy hiểu | Kết luận | CAL hiện nay (V0) | Khoảng trống |
|---|---|---|---|---|---|
| **1 · LineVue GPT Test** | *Testing visual recognition capabilities on specialized dataset* · *Test with LineVue data* · *Small initial sample set (~50 images)* · *Visual inspection of output quality & results* | "LineVue" là tên dự án / dữ liệu, không phải model; đầu ra phải có chất lượng, thử trên tập nhỏ | **Đồng ý.** Chữ *Test with LineVue data* cho thấy LineVue là **tên dữ liệu / dự án** (V3 mạnh); **GPT** mới là model được thử. Nhưng slide chỉ đòi **xem bằng mắt** (*Visual inspection*), không có số | Trên Hydro đã làm **có số**: GPT-6 60 ảnh P 54,5% / R 64,9% (CLM-158) → 579 khung F1 72,1% (CLM-262), độ sát box (CLM-263), polygon mask 0,366 vs pipeline 0,472 (CLM-265), theo lỗi vật lý 26 / 29 (CLM-273) | Chưa có dữ liệu LineVue. Đề xuất: gán **gold tối thiểu** cho ~50 ảnh để báo **số** (recall theo lỗi, báo nhầm / ảnh, mask theo hình dạng) bên cạnh nhận xét bằng mắt |
| **2 · Open Source Models** | *Evaluating local open-source VLM alternatives* · *Focus on Qwen model family* · *Benchmark local execution performance* · *Compare bounding box accuracy against proprietary models* | VLM nói chung, tập trung Qwen, so box với model khác | **Đồng ý.** Ba thứ phải đo: (1) độ chính xác **box**, (2) **tốc độ / tài nguyên khi chạy tại chỗ**, (3) so với **model độc quyền** (GPT) | Qwen2.5-VL-3B 4-bit: F1 22,4%, 3,6 s / khung, 2,9 GB VRAM (CLM-267); InternVL3-2B 3,1% (CLM-269); kế hoạch Qwen2.5-VL-7B trên Colab (CAL-PLN-008 DRAFT) | (a) Bản Qwen lớn chưa đo; (b) slide chỉ đòi **box** — trái nguyên tắc "đích = mask" của Andy → đề xuất báo **box (theo yêu cầu James) + mask theo hình dạng (chuẩn CAL)**; (c) Qwen không có điểm tin cậy → khó dùng ở cổng (§3.2) |
| **3 · Pipeline Build** | *Constructing initial end-to-end user workflow* · *Start building single-user pipeline version* · *Establish core auto-labeling loop integration* · *Prepare base infrastructure for Phase 1 testing* | Xây pipeline hoàn chỉnh end-to-end; nhấn mạnh auto-labeling trong pipeline; cho Phase 1 testing | **Đồng ý.** Từ khoá: **end-to-end** (slide 1 → slide 2 chạy liền), **single-user** (một người dùng, chưa cần nhiều người / phân quyền), **core auto-labeling loop** (vòng máy nháp → người sửa → train lại = slide 2), **Phase 1 testing** (hạ tầng để thử, chưa phải sản phẩm) | Vòng lõi Stage 2 **đã có từng khúc**: L1 production (FID-205 / 211 / 204 DONE) → CVAT (501 / 502 / 503 / 505 DONE) → train lại (701 / 702 PARTIAL) → luật giữ model (703 PARTIAL); chạy qua Orchestrator có RunRecord | (a) Phần đầu (slide 1 + Stage 1) chưa có; (b) các khúc chưa nối thành **một lệnh chạy liền** cho một người dùng; (c) cổng 2.5 / 2.9 tự động chưa có; (d) chưa có workspace theo dự án |

### 5b.6 So sánh tổng: luồng auto-label CAL hiện nay ↔ slide 2
```
CAL (Hydro, V0):   nhãn chuyên gia có sẵn ──► train RF-DETR + Mask2Former ──► L1 nháp ──► L4 CVAT duyệt ──► L6 train lại (theo kế hoạch) ──► FID-703 giữ nếu tốt hơn trên tập cố định
                   (thay cho slide 1 + Stage 1)        (= 2.6)                  (= 2.7)      (= 2.8)            (= 2.9 + 2.10, chưa tự động)
LineVue (slide):   slide 1 thử trên gold ──► Stage 1: VLM + SAM 3 nháp lô mới ──► người sửa ──► đủ N? ──► 2.6 … 2.10 như trên
```
| Khúc | Có ở CAL? | Ghi chú |
|---|---|---|
| Slide 1 (thử theo lớp trên gold) | **Chưa** (chỉ thí nghiệm rời, §5) | Giai đoạn 0 |
| Stage 1 (2.1–2.5) | **Chưa** | cần làn VLM / mask (§3.3, §4.3), chọn lô (FID-218), cổng N |
| 2.6 Train model v1 | **Có** (FID-205 / 211, train lại 701 / 702 PARTIAL) | khác nguồn nhãn: CAL train trên nhãn chuyên gia |
| 2.7 Model nháp | **Có** (L1 production) | RF-DETR → Mask2Former, SAM 2 dự phòng |
| 2.8 Người duyệt | **Có** (CVAT, đã chạy thật R001 — CLM-220) | |
| 2.9 Cổng N nhãn mới | **Chưa** | sửa đặc tả 703 |
| 2.10 Train lại + giữ nếu tốt hơn | **Một phần** (703 PARTIAL, chấm toàn tập, chưa theo lớp) | thêm chấm theo lớp + gold-dev / gold-lock |
| Metadata / lineage / vai trò nhãn | **CAL mạnh hơn slide** (§5b.4) | mang sang LineVue |
| Điều kiện dừng vòng | **Cả hai chưa có** | hỏi James |

**Kết luận 5b:** slide 2 không có bước nào "làm lại" hay "double check" công đoạn trước. Mỗi vòng xử lý **lô ảnh mới**; thứ thay đổi theo thời gian là **công cụ nháp** (VLM + SAM 3 ở Stage 1 → model riêng của khách ở Stage 2) và **kho nhãn đã duyệt** (lớn dần), còn **gold đứng yên** làm thước đo. CAL hiện nay = nửa sau (2.6–2.10) chạy trên nhãn chuyên gia, thiếu tự động 2.9 và thiếu toàn bộ nửa đầu; ngược lại CAL có phần metadata / lineage mà slide chưa nói.

## 5c. Lưu đồ: (A) đúng ý định LineVue · (B) phương án tối ưu (v0.3, Andy yêu cầu phiên 29 lần 3)
Hình sinh bằng `python scripts/build_rpt025_flowcharts.py` → `exp_data/CAL-RPT-025/`. Không đọc dữ liệu; chữ trên hình lấy từ slide (A) hoặc từ bảng §5c.3 (B).

### 5c.1 Truy vết: tranh luận về LineVue đã ghi ở đâu
| Chủ đề | Ghi ở | Trạng thái |
|---|---|---|
| Đọc slide lần đầu, BRD / TRD, tổ chức một codebase + workspace | [RPT-023](CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md) §1–§12 (§12.7 đối chiếu ý định Andy với slide) | v0.2 DRAFT, PA-133 |
| Ý định A / B, sửa bài `PIPELINE LINEVUE.md`, sửa bản tư vấn AI, SP0 / SP1 / SP2, so sánh pipeline, phần đầu vào cho khách mới, đề bài, bộ hồ sơ H1–H10, sơ đồ EN fig3 | [RPT-024](CAL-RPT-024_20261009_NEW_PIPELINE_INTENT_PRODUCT_BRIEF.md) §0–§10 | v0.2 DRAFT, PA-134 |
| 5 câu Andy (dataset, gold vs Table S1, Qwen vs RF-DETR, SAM 3 vs SAM 2 + OBB, slide 1 = thử tay), bảng công đoạn, bảng chuyển hồ sơ | RPT-025 (bản này) §0–§7 | v0.1 |
| 10 cách hiểu của Andy về slide 2 (2.1–2.10), gold ≠ kho nhãn, metadata, slide 3 | RPT-025 §5b | v0.2 |
| Lưu đồ A / B + ghi chú | RPT-025 §5c (mục này) | v0.3 |
| **Gộp 11 câu PA-133 + PA-134 thành 6 quyết định** (phiên 29 đầu, trước đó chỉ có trong chat) | ghi bổ sung ở §5c.5 dưới | chờ Andy |

### 5c.2 Lưu đồ A — đúng theo slide
![Lưu đồ A — LineVue đúng theo slide](exp_data/CAL-RPT-025/figA_linevue_as_intended.png)

**Cách đọc:**
- **Ba dải** = ba phần của slide: slide 1 (cold start), Stage 1, Stage 2. Một **lớp** đi từ trên xuống. Lớp khác có thể đang ở dải khác.
- **Màu** giữ đúng chú thích slide.
- **Hai kho ở cột phải** tách bạch:
  - **GOLD SET** (viền vàng, huy hiệu G) = thước đo cố định, chỉ để chấm.
  - **KHO NHÃN ĐÃ DUYỆT** (viền tím, huy hiệu K) = lớn dần mỗi lô, chỉ để train.
- **Đen** là chữ trên slide (dịch sát). **Đỏ nghiêng** là ghi chú đọc hiểu.
- Không thêm bước nào ngoài slide.

**Ghi chú cẩn thận (điều slide KHÔNG nói, đừng hiểu nhầm là có):**
1. Không có "chạy lại" hay "double check". Mỗi vòng xử lý **lô mới** (§5b.2).
2. N ở 2.5 và 2.9 **để trống**. Model ở 2.6 / 2.7 **không có tên**. Thước đo "good enough" **không có số**.
3. **Không có điểm dừng** và **không có bước bàn giao**.
4. Không có metadata lỗi ngoài *Type, anchors, prompts* (§5b.4).
5. Mũi tên "chế độ nháp / chế độ gán tay" (xám, nét đứt) là cách đọc tiêu đề Stage 1 (*or people label from scratch, if cold start failed*). Slide không vẽ hai mũi tên này.

### 5c.3 Lưu đồ B — phương án tối ưu (đề xuất V3)
![Lưu đồ B — LineVue tối ưu](exp_data/CAL-RPT-025/figB_linevue_optimized.png)

**Nguyên tắc tối ưu:** giữ **khung và thứ tự** của slide (định nghĩa → gold → thử → Stage 1 → Stage 2). Chỉ đổi những chỗ CAL **đã có số đo** hoặc **đã gặp lỗi**. Mỗi thay đổi có thẻ Δn trên hình:

| Δ | Thay đổi so với A | Vì sao (căn cứ) | Mức | Đã có ở CAL? |
|---|---|---|---|---|
| Δ1 | "Define class" thành **chuẩn lớp đầy đủ** (định nghĩa, phân biệt, **nhóm hình dạng**, mức độ, anchors không lấy từ gold, prompt có phiên bản) | Nhóm hình dạng quyết định công cụ mask (CLM-184 / 163). Prompt đổi thì kết quả đổi hẳn (CLM-267). Table S1 là chuẩn lớp của Hydro (§1.2) | V0 + V3 | Table S1 / DSC-001 §5 (Hydro); mẫu chung chưa có (FID-114 dự kiến) |
| Δ2 | Nhập ảnh kèm **metadata + đơn vị độc lập** + EDA + registry lỗi dữ liệu | Khung video kề nhau gần trùng (CAL-EXP-009). Chia theo khung gây rò rỉ (CA-119, CA-120) | V0 | FID-101 / 102 / 106 / 112 |
| Δ3 | Gold chia **gold-dev / gold-lock** | Chấm lặp trên cùng gold biến gold thành tập chọn. Luật CAL: test không dùng để chọn, holdout đọc một lần (PA-131) | V3 (luật CAL V0) | holdout v0.3 (FID-102 §12, D.0 chưa khoá) |
| Δ4 | **Luật chấm chốt trước**: recall theo lỗi vật lý, báo nhầm / ảnh, mask theo hình dạng (+ box cho James), PASS / FAIL / INCONCLUSIVE | Slide không có số. GOV-004 đơn vị lỗi vật lý. FID-611 mức bằng chứng (lớp hiếm: val bent 3 mask) | V0 + V3 | FID-601 / 611; cổng theo lớp chưa có (FID-613 dự kiến) |
| Δ5 | **Chính sách dữ liệu là gate trong code** (public → được gọi GPT; on-prem → chặn API; không gộp ảnh / nhãn / checkpoint) | Slide: *GPT only if data is public*, *never pooled*. Luật CAL: không đưa ảnh khách ra ngoài khi chưa duyệt | SL + V3 | chưa (FID-906 dự kiến) |
| Δ6 | Bước tìm vật thành **nhiều làn song song**: Qwen, GPT, SAM 3 (chữ + ảnh mẫu), **RF-DETR train nhanh trên anchors**, VLM khác | VLM chênh nhau rất xa (GPT-6 72,1%; Qwen-3B 22,4%; GPT-4o 7,0% — CLM-262 / 267 / 266). 44 box / lớp ≈ GPT-6 (CLM-262). Ảnh mẫu nâng SAM 3 trên COCO (CLM-012) | V0 + V1 | thí nghiệm rời (CAL-EXP-014 / 051 / 053 / 054); làn chung chưa có (FID-220) |
| Δ7 | Bước mask thành **hai làn** SAM 2 / SAM 3. **Lớp mảnh-dài không tự động** | SAM 3 hơn ở lớp khối, SAM 2 hơn ở lớp sợi / đứt, cả hai hỏng với vết mảnh dài (CLM-184 / 185 / 163). SAM 3 vướng licence + CVAT Community (CLM-013 / 014 / 021) | V0 + V1 | SAM 2 FID-204 DONE; SAM 3 FID-203 DRAFT |
| Δ8 | Cổng chọn **chế độ theo lớp**. INCONCLUSIVE thì gán tay kèm cờ. **PASS mạnh với RF-DETR trên anchors thì vào thẳng Stage 2** | Slide chỉ YES / NO. Gold nhỏ thường không đủ kết luận. Model train sớm ngang GPT (CLM-262), 9 lỗi vật lý đạt ~90% F1 đầy đủ (CLM-221) | V0 + V3 | cờ "lớp chưa đủ bằng chứng" CT-138 (chưa code) |
| Δ9 | **Chọn lô thông minh** thay "next batch" tuần tự: ca khó, đa dạng, tối đa 3 khung / lỗi vật lý | Video nhiều khung gần trùng thì người duyệt lặp việc vô ích (CAL-EXP-009). Khuôn chọn theo tư vấn CONS-010, đo bằng FID-218 | V3 (chưa đo) | hàm `select` FID-218 (APPROVED, chưa code) |
| Δ10 | **Hàng đợi ưu tiên + cờ** (ý kiến thứ hai lệch, điểm thấp) | Cờ độ trùng < 0,5 bắt 18–20 / 29 mask kém (CLM-284). Tầng gợi ý điểm thấp (FID-212) | V0 | FID-502 DONE, FID-212 PARTIAL |
| Δ11 | Người duyệt có **xác nhận nhanh** Đúng / Gần đúng / Sai + vẽ lại bằng vài điểm SAM 2 + **ghi ai sửa gì** | Giảm công vẽ tay. Lineage cần cho metadata (§5b.4). Lượt R001 ghi đủ trạng thái từng nhãn (CLM-220) | V0 + V3 | FID-503 / 506 DONE / PARTIAL; FID-507 APPROVED |
| Δ12 | Trước khi train: **cổng chất lượng nhãn** (trùng, rỗng, sai lớp). **N đo trước** bằng FID-218 / 113 | CAL từng gặp 54 cặp đề xuất chồng nhau trên 579 khung val ở L1, phải chặn khi xuất (CLM-320). N slide để trống | V0 + V3 | FID-112 APPROVED; FID-113 / 218 chưa chạy |
| Δ13 | Đo **tỉ lệ sửa** ở mỗi lượt duyệt (sửa / chấp nhận / thêm / xoá) | Là tín hiệu rẻ nhất cho biết model đang kém trên ảnh mới, có ngay từ CVAT (CLM-220 đã ghi được) | V3 | dữ liệu có từ FID-503; chỉ số chưa có |
| Δ14 | Train lại khi **đủ N nhãn mới HOẶC tỉ lệ sửa tăng** | Chỉ đếm N thì không phản ứng khi ảnh mới khác miền (RES-032: cáp mới / lỗi sản xuất khác Hydro) | V3 | FID-703 PARTIAL (sửa đặc tả) |
| Δ15 | Giữ model mới chỉ khi **tốt hơn ở mọi lớp** trên gold-dev (lớp cũ không tụt) | Slide nói *better on the gold set* (một số chung). Lớp mới vào muộn có thể kéo lớp cũ xuống mà số chung vẫn tăng | V3 | FID-703 chấm toàn tập, chưa theo lớp |
| Δ16 | **Điểm dừng**: gold-lock đạt mục tiêu + tỉ lệ sửa thấp 2 lô liên tiếp, hoặc hết ảnh | Slide không có điểm dừng → không biết khi nào bàn giao, tốn công duyệt vô hạn | V3 | chưa |
| Δ17 | **Bàn giao**: nhãn mask (gốc) + OBB suy ra + lineage / metadata + model + bảng chấm gold-lock | Đích = mask (CAL-DEC-005 / 007). OBB chỉ là định dạng xuất. Quy ước góc phải ghi (CLM-335) | V0 | FID-505 DONE; OBB FID-508 dự kiến |
| Δ18 | **Lớp mới đến sau**: làm P0 phần lớp + Giai đoạn 0 riêng; đủ N mới gộp vào lượt train lại và chấm lại mọi lớp cũ | Slide: *Classes join the loop at different times* nhưng không nói cách gộp vào model đang chạy | SL + V3 | chưa |

**Δ chưa có số đo của chính dự án:** Δ9, Δ13, Δ14, Δ16 mới là suy luận (V3). Trước khi đưa vào sản phẩm phải đo, ví dụ giả lập trên Hydro (SP0) theo vòng đời GOV-001 §5.2b. Các Δ còn lại dựa trên số đo hoặc lỗi đã gặp.

### 5c.4 So sánh A và B
| | A — đúng slide | B — tối ưu |
|---|---|---|
| Số bước | 5 + 10 | P0 (5) + Giai đoạn 0 (4) + Stage 1 (5) + Stage 2 (7) |
| Công người ở cold start | gán gold + xem nháp | thêm viết chuẩn lớp + chốt luật chấm (một lần / lớp, rẻ) |
| GPU ở cold start | 1 VLM + SAM 3 | nhiều làn × 2 mask trên **gold nhỏ** (vài phút – vài giờ, ước V3) |
| Độ dài Stage 1 | tới khi đủ N (N chưa biết) | **ngắn hơn**: N nhỏ đo trước + chọn lô thông minh; có thể bỏ Stage 1 (Δ8) |
| Công người duyệt | sửa mọi nháp theo thứ tự | ưu tiên ảnh nghi sai + xác nhận nhanh |
| Rủi ro chọn theo gold | có (một gold dùng mãi) | giảm (gold-dev / gold-lock) |
| Khi nào xong | không định nghĩa | có điểm dừng + gói bàn giao |
| Dữ liệu khách ra ngoài | dựa vào kỷ luật người dùng | chặn bằng gate trong code |
| Phụ thuộc trả lời James | ít | N, mục tiêu gold-lock, OBB bắt buộc?, khách có bảng lỗi? (§8 câu 7) |

**Khuyến nghị:**
- **Trình bày với James bằng lưu đồ A** để xác nhận đã hiểu đúng ý anh ấy.
- **Xây theo B**, vì đã khớp với luật và số đo của CAL. Mỗi Δ xây thành FID **sau cổng D**, theo thứ tự §12.4 của RPT-023.
- Các Δ V3 (Δ9, Δ13, Δ14, Δ16) phải đo trên Hydro trước khi đưa vào sản phẩm.
- Bản gửi James phải bỏ mã nội bộ (CLM / FID / CAL-*) theo pre-send check của GOV-001 §4.

### 5c.5 Ghi lại: gộp PA-133 + PA-134 (phiên 29, trước đó chỉ có trong chat)
11 câu trong RPT-023 §12.6 và RPT-024 §10 / §5c trùng nhau và có một chỗ mâu thuẫn. RPT-024 §10 câu 3 ("tách repo có code") đã lỗi thời từ khi Andy nói "giống hoàn toàn". Gộp lại thành 6 quyết định, khuyến nghị in đậm:
1. Ý định A khớp slide; B hỏi James trước; slide là quy trình cho khách mới, không thay Hydro. → **Có.**
2. Tổ chức: **X** (một repo, `docs/projects/linevue/` + `config/projects/` + `data/projects/` ngoài git) hay **Y** (repo khách riêng, không code). → **X.**
3. Viết CAL-DEC-008 bản DRAFT ngay; sửa ARC-001 / registry sau khi duyệt DEC; code phần đầu vào sau cổng D; cấp mã 6 FID (114, 220, 508, 612, 613, 906). → **Có.**
4. FID-218 ngay sau cổng D, trước nhánh VLM. → **Có.**
5. Hồ sơ H1 → H5 → H9 trước (H4 đổi thành "cách dùng CAL" nếu X). → **Có.**
6. Câu hỏi James: giữ RPT-023 §9 + TP-027 (+ §8 câu 7 bản này). → **Có.**

## 6. Bảng tính chất giống / khác (tổng hợp)
| Tính chất | LineVue (slide) | CAL (Hydro) | Giống / khác | Ai giữ |
|---|---|---|---|---|
| Đối tượng | lớp bất kỳ của khách bất kỳ | 7 lớp lỗi cáp Hydro | Khác | cấu hình dự án |
| Nguồn nhãn đầu | 0 nhãn → người + VLM | nhãn chuyên gia có sẵn | Khác | — |
| Đơn vị vận hành | lớp | cả dataset | Khác | code nền tảng (mới) |
| Gold | theo lớp, người của khách gán | tập cố định nhãn chuyên gia | Cùng luật, khác nguồn | dữ liệu dự án |
| Luật "gold không train" | có | có (`label_role`, PA-132) | Giống | code CAL |
| Chấm | trên gold, giữ nếu tốt hơn | FID-601 / 611 / 703 | Giống | code CAL |
| Model nháp trước khi có nhãn | VLM + SAM 3 | không có | Khác | code nền tảng (mới) |
| Model nháp sau khi có nhãn | "pre-label model" | RF-DETR + Mask2Former | Giống (slide chưa nêu tên) | code CAL |
| Người duyệt | CVAT | CVAT tự host | Giống | code CAL |
| Kích hoạt train lại | tự động khi đủ N | theo kế hoạch | Khác nhỏ | code CAL (sửa 703) |
| Đầu ra | box + mask, OBB | COCO mask + lineage | Gần giống | code CAL (thêm 508) |
| Chính sách dữ liệu | không gộp; GPT chỉ khi công khai | 1 bộ công khai CC BY-NC-SA | Khác | cấu hình + gate |
| Nhánh nghiên cứu L2 / L3 / synthetic | không có | có (chưa code / âm tính) | Chỉ CAL | CAL |
| Phần cứng Phase 1 | "single-user" | RTX 2060 6 GB | Giống | — |

## 7. Chuyển hồ sơ: cái gì đi, cái gì ở lại (CHƯA THỰC HIỆN)

### 7.1 Nguyên tắc
1. **Code không đi.** Mọi phần "giống" ở §6 là code CAL; phần đầu vào mới cũng viết trong CAL theo FID, sau cổng D (tránh hai bản trôi — RPT-024 §5c).
2. **Đi = hồ sơ + nguồn đầu vào riêng LineVue + (sau này) cấu hình / dữ liệu khách.**
3. **Sao chép trước, không di chuyển.** RPT-023 / 024 / 025 và PENDING đang trỏ tới `docs/consultation/LineVue/…`; di chuyển sẽ làm gãy liên kết. Bản gốc ở lại, đánh dấu "đã sao sang `<LV>`" — xoá / di chuyển bản gốc chỉ khi Andy bảo (CLAUDE.md vùng cấm).
4. **Hydro không đi** (92 / 288 script gắn đường dẫn — RPT-023 §12.3; licence NC — §1.1).
5. **Không chép số liệu**: hồ sơ LineVue trích mã CLM gốc (gói "đã biết", H5).

`<LV>` = thư mục đích, **chưa chốt** — phụ thuộc PA-134 câu 2:
- **X:** `D:\Auto_Label\docs\projects\linevue\` — *[v0.4: không còn khuyến nghị, xem §7b.5 → Y-ISO]* (+ `config/projects/linevue.json`, `data/projects/linevue/` ngoài git).
- **Y:** repo riêng — **Andy chốt `D:\LineVue_Label` (2026-10-10), xem §7d.**

### 7.2 Bảng chuyển (kiểm tồn tại V0 2026-10-10)
| Tệp / thư mục hiện tại | Bản chất | Hành động | Đích trong `<LV>` |
|---|---|---|---|
| `docs/consultation/LineVue/Flowchart/1.jpg`, `2.jpg`, `3.jpg`, `all.jpg` | Nguồn gốc: slide James 09/10 | **Sao chép** | `source/20261009_james_slides/` |
| `docs/consultation/LineVue/PIPELINE LINEVUE.md` | Bài suy luận của Andy | **Sao chép** | `source/` |
| `docs/consultation/LineVue/261007_NEWPIPELINE.md` | Tư vấn AI (chỉ tham khảo, có 3 lỗi — RPT-024 §3) | **Sao chép** | `consultation/` |
| `docs/records/CAL-RPT-024_…` | Ý định + đề bài (§6 → H1) + so sánh | **Sao chép**; bản CAL giữ làm lịch sử | `dossier/` (nguồn H1, H5, H9) |
| `docs/records/CAL-RPT-023_…` | BRD / TRD (→ H2); §11 cần sửa theo quyết định X / Y | **Sao chép** sau khi sửa §11 | `dossier/` (H2) |
| `docs/records/CAL-RPT-025_…` (bản này) | Phân tích công đoạn + bảng chuyển | **Sao chép** | `dossier/` (H3 phần mô tả) |
| `docs/records/exp_data/CAL-RPT-024/fig1…fig5.png` | Hình | **Sao chép** | `dossier/fig/` |
| `scripts/build_rpt024_flowchart.py`, `build_rpt024_compare.py`, `build_rpt024_cal_frontend.py`, `build_linevue_flowchart_en.py` | Code sinh hình | **Ở lại CAL** (code); hồ sơ ghi lệnh sinh lại | — |
| `docs/records/CAL-PLN-008_…` | Kế hoạch đo VLM mở (= slide 3 việc 2); **chưa commit, từ cửa sổ khác** | **Sao chép** khi Andy duyệt PLN-008 | `dossier/` (nguồn H8) |
| `docs/records/CAL-RES-032_…` + Word + `exp_data/CAL-RES-032/` | Video dây chuyền — liên quan ý định B (SP2) | **Chỉ trỏ link** (kết quả CAL) | — |
| `docs/features/CAL-FID-218_…` | Giả lập cold start trên Hydro (SP0) | **Ở lại CAL**, trỏ link | — |
| `docs/consultation/261006_Elongated issues/CAL-CONS-010_…` | Tư vấn cold start + mask giả | **Ở lại CAL**, trỏ link | — |
| `docs/records/CAL-RPT-018_…` (brief họp James 07/10, chưa commit) | Tài liệu đã / sẽ gửi James về Hydro | **Ở lại CAL**, trỏ link | — |
| `Ref/deliverables_old/james_package/20261006_reply/EMAIL_TO_JAMES_20261006_draft.md` | Thư nháp gửi James (ngoài git) | **Ở lại**, trỏ link | — |
| `src/`, `config/`, `tests/`, dữ liệu Hydro, CLAIM_REGISTER, PENDING, PROJECT_STATE | Lõi + sổ CAL | **Ở lại CAL** | — |
| (mới) ProjectConfig LineVue, gold, ảnh khách | Chưa có (chờ dữ liệu LineVue, TP-027) | **Tạo mới** khi có dữ liệu | `config/projects/linevue.json` / `data/projects/linevue/` |

### 7.3 Thứ tự đề xuất
1. Andy duyệt bản này + chốt PA-134 câu 2 (X / Y) và tên thư mục.
2. Sửa RPT-023 §11 và RPT-024 §8 / §10 cho khớp quyết định (một nơi sự thật).
3. Sao chép theo §7.2 (một lượt, ghi danh sách + sha256 vào `<LV>/MANIFEST.md`); bản gốc thêm dòng "đã sao".
4. Viết H1 → H5 → H9 trong `<LV>/dossier/`.
5. Chưa code gì cho LineVue trước khi H1 + H8 được duyệt (RPT-024 §9).

## 7b. Hệ thống ISO + kiểm soát AI phải đi kèm từ ngày đầu (v0.4, Andy yêu cầu phiên 29 lần 5)
**Andy (A):** "dự án auto label lúc đầu xem nhẹ quy trình ISO và chỉ làm sơ sài và chắp vá, về sau rất khó chịu. Hệ thống ISO chuẩn đã có từ nhiều dự án, mẫu template là `D:\ISO_framework`." Andy cho phép đọc thư mục này (ngoài `D:\Auto_Label`), chỉ đọc, không sửa.

### 7b.1 Bài học từ CAL (V0, đo trong phiên 29)
| Dấu hiệu | Số đo / nguồn |
|---|---|
| ISO chỉ là "khung tư duy", không theo template | CAL-GOV-001 dòng 7: *"Tiêu chuẩn tham chiếu (chỉ dùng làm khung tư duy, không xin chứng nhận): ISO/IEC 42001:2023"*; khung rút gọn từ LifeOS, không từ `D:\ISO_framework` |
| Quy trình vá dần sau khi đã chạy | GOV-001 đã sửa tới v0.4.1 (§7a, §5.2b vòng đời thêm 08/10); GOV-002 thêm §12 rồi §13 thay §12.6 (PA-071 → PA-108); vòng đời bắt buộc "kế hoạch → đặc tả → báo cáo → FID" chỉ có từ 06–08/10 |
| Nợ quy trình tích luỹ | 58 CA còn OPEN, 12 CA quá 14 ngày; gate 0 BLOCK / 971 WARN (V0 `qa_gate --check start` 10/10) |
| Thiếu tài liệu bắt buộc ISO 42001 | Không có AI_POLICY, Statement of Applicability, Impact Assessment, Audit Programme, Management Review, CHANGELOG (V0: `ls` không thấy `CHANGELOG*`; grep `docs/` không có SoA) |

→ Ghi [CA-123](CORRECTIVE_ACTION.md). Với dự án mới: **dựng khung ISO TRƯỚC, rồi mới viết hồ sơ và code.**

### 7b.2 Template `D:\ISO_framework` có gì (V0, đọc 2026-10-10)
| Phần | Nội dung | Dùng cho LineVue? |
|---|---|---|
| **Bộ tài liệu ISO/IEC 42001 Clause 1–10** (`docs/cl01_scope/` … `cl10_improvement/`) | 13 tài liệu bắt buộc (M): AIMS_SCOPE, AI_POLICY, ROLES_RESPONSIBILITIES, RISK_REGISTER, SoA, AI_OBJECTIVES, DOCUMENT_CONTROL, IMPACT_ASSESSMENT, SRS, KPI_METRICS, AUDIT_PROGRAMME, MANAGEMENT_REVIEW, CORRECTIVE_ACTION; cộng CONSTITUTION, BRS, RTM, LIFECYCLE_PLAN, TEST_PLAN, QA_PLAN, COMMUNICATION_PLAN, COMPETENCE_MATRIX… | **Có — dùng nguyên khung** |
| **PROJECT_KICKOFF.md** (10 mục, "*No FID, no code until Section 10 is signed*") | vấn đề, thị trường, **quét luật** (PIPEDA / GDPR / AI Act), **đánh giá dữ liệu đầu vào** (licence có cho thương mại không), phân loại use case, **chọn phiên bản ISO**, 5M nguồn lực, 3 phương án A / B / C, quét công nghệ mới, cổng ký duyệt | **Có — làm đầu tiên** |
| PROJECT_INFO_FORM (8 mục) + CLAUDE_INIT_PROMPT | form Andy điền ~15 phút; Claude điền CLAUDE.md, AIMS_SCOPE, BRS, AI_POLICY, RISK_REGISTER | **Có** |
| **CONSTITUTION P1–P8** | P1 người giám sát · P2 minh bạch · P3 trách nhiệm · P4 tương xứng rủi ro · P5 cải tiến · P6 AI làm cố vấn (ADVISORY) · P7 báo rủi ro **trước** khi làm · P8 cập nhật công nghệ | **Có** — trùng tinh thần 5 lớp CAL |
| FID_TEMPLATE + luật "FID APPROVED trước khi code, 100% test, CHANGELOG" | quy trình tính năng | **Có** |
| `scripts/New-ISOProject.ps1`, Start / End-Session | tạo repo mới từ template (copy cả thư mục, xoá `.git`, init git mới) | **Có, với điều kiện** (7b.4) |
| `src/governance/human_gate.py`, `src/audit/` (ledger, ExecutionProof) | bản ghi quyết định của người (ai duyệt, lúc nào, lý do), sổ kiểm toán mỗi lần chạy | **Có** — dùng cho cổng gold / good-enough / giữ model |
| `src/core` + `src/pipeline/p0…p3` + `prompts/` + pipeline **L0_INPUT → L10_OBSERVABILITY** (L1_SEMANTIC, L6_AGENT gọi LLM…) | động cơ cho **ứng dụng agent LLM** | **Không** — LineVue là gán nhãn ảnh, pipeline là CAL L0–L6. Ghi vào EXCLUSIONS + SoA |

### 7b.3 Kiểm soát AI ở dự án mới = template ISO + phần riêng của CAL
| Lớp kiểm soát | Từ template ISO | Từ CAL (đã chạy thật, giữ) |
|---|---|---|
| Nguyên tắc | CONSTITUTION P1–P8 | 5 lớp L1–L5 (CLAUDE.md CAL) — trùng P1–P3, P7 |
| Người quyết | `human_gate` ghi `ApprovalDecision` (người, vai trò, lý do) | Andy là chủ dự án (CAL-DEC-005); L4 hỏi trước commit / push / xoá / gửi ngoài |
| Bằng chứng | ExecutionProof, audit ledger | mức V0–V3 + CLAIM_REGISTER; RunRecord qua Orchestrator; sổ kết quả `results_register.json` |
| AI chỉ gọi model ở đâu | "Only L6_AGENT calls LLM" | "chỉ L1, L2, L6, LS gọi mô hình" (ARC-001) |
| Cô lập dự án | luật 7: không đọc / ghi ngoài thư mục dự án | L3 CAL; **thêm cho LineVue:** gate `data_policy` (on-prem chặn API), không gộp dữ liệu / checkpoint khách |
| Nhiều AI tư vấn | — | AI khác chỉ là tư vấn; đồng ý ≠ kiểm chứng (GOV-001 §6) |
| Dữ liệu / thí nghiệm | — | GOV-001 §5, GOV-004 chuẩn đánh giá, vòng đời §5.2b, test không dùng chọn ngưỡng |
| Cổng bằng code | 100% test trước commit | `qa_gate.py` + hook chặn commit khi BLOCK / pytest đỏ |
| Nhà cung cấp AI (SoA A.8.2) | template ghi **NO** ("No external AI suppliers") | **LineVue phải ghi YES:** OpenAI (GPT, chỉ dữ liệu công khai), Meta (SAM 3: licence riêng, khoản ITAR — CLM-014), Qwen (licence theo cỡ), Roboflow RF-DETR (Apache-2.0) |
| Dữ liệu cá nhân (Impact Assessment) | IA-001 Privacy | **Rủi ro mới (V3):** video dây chuyền / hiện trường có thể quay mặt công nhân → PIPEDA; ảnh cáp Hydro không có |

### 7b.4 Điều cần xử lý trước khi dùng template (phát hiện V0)
1. **Template đang có thay đổi chưa commit:** `git status` ở `D:\ISO_framework` có `M README.md`, `M docs/cl05_leadership/CONSTITUTION.md`, `?? LINEAGE.md`. `New-ISOProject.ps1` copy **thư mục làm việc**, không copy một bản git cố định → dự án mới nhận bản chưa chốt. **Andy commit / gắn tag template trước** (vd. `iso-eu-ca-v1.5`), rồi ghi tag đó vào CLAUDE.md của dự án mới.
2. **Lỗi mã hoá:** `docs/cl08_operation/PROJECT_KICKOFF.md` có chữ vỡ (`Â§`, `NÄ13/2023`, `â˜`) → sửa UTF-8 khi copy.
3. **JSON có BOM:** `config/pipeline/stage_order.json` bắt đầu bằng BOM → `json.load` báo lỗi (V0, phiên 29); đọc phải dùng `utf-8-sig`.
4. Script copy cả `.pytest_cache/`, `__pycache__/` → dọn sau khi tạo.
5. **Chọn phiên bản ISO** (template LINEAGE.md): `ISO_EU_CA` (`D:\ISO_framework`, có EU AI Act + GDPR) hay `ISO_CA` (`D:\ISO_CA`, chỉ PIPEDA; LINEAGE ghi "Andy's Canadian businesses"). LineVue / Kinectrics ở Canada, công nghiệp, chưa thấy dữ liệu EU → **ISO_CA có vẻ vừa hơn (V3)**; quyết bằng PROJECT_KICKOFF §3 + §6. Claude **chưa đọc** `D:\ISO_CA` (cần Andy cho phép).

### 7b.5 Hệ quả cho bảng chuyển (§7) và bộ hồ sơ (H1–H10)
**Đổi khuyến nghị câu 2 (X / Y) — ghi rõ:** template ISO dựng **một repo cho một dự án** (Clause 1 phạm vi AIMS, Clause 5 vai trò, Clause 9 kiểm toán đều theo dự án). Vì vậy khuyến nghị **đổi từ X sang Y-ISO**:
- repo LineVue **tạo bằng `New-ISOProject.ps1`** từ template đã gắn tag;
- **không chứa code sản phẩm**; dùng code CAL theo tag;
- `src/core` / `src/pipeline` / `prompts` của template ghi vào EXCLUSIONS + SoA là "không áp dụng";
- dữ liệu khách ở trong repo này, ngoài git.

X (thư mục trong CAL) chỉ hợp nếu Andy muốn tạm thời không dựng ISO — **không khuyến nghị**, vì lặp lại đúng lỗi của CAL.

**Bộ hồ sơ H1–H10 không viết song song — viết THẲNG vào tài liệu ISO:**
| Hồ sơ RPT-024 §9 | Thành tài liệu ISO | Nguồn từ CAL |
|---|---|---|
| H1 Đề bài | PROJECT_KICKOFF §1–5 + AIMS_SCOPE (cl04) + BRS (cl08) | RPT-024 §6 / §6b |
| H2 BRD / TRD | BRS + SRS + RTM (cl08) | RPT-023 §2, §5, §12.2 |
| H3 Kiến trúc + lưu đồ | SOFTWARE_ARCHITECTURE + AI_SYSTEM_TECHNICAL (cl08) | RPT-025 lưu đồ A / B, RPT-024 fig1 / fig5 |
| H4 Cách dùng CAL | SOFTWARE_DESIGN (cl08) + module contract | sau D.1 / D.2 test + tag CAL |
| H5 Gói "đã biết" | PROJECT_KICKOFF §9 (quét công nghệ) + REFERENCED_STANDARDS (cl02) | RPT-024 §8, mã CLM |
| H6 Dữ liệu + licence | IMPACT_ASSESSMENT (cl08) + SoA A.7.2 / A.8.2 (cl06) + PROJECT_KICKOFF §3–4 | RPT-023 TR2 / TR10, §1.1 bản này (Hydro NC) |
| H7 Chuẩn đánh giá | KPI_METRICS + TEST_PLAN + QA_PLAN (cl09) | GOV-004, FID-601 / 611, §1.2 bản này (hợp đồng lớp) |
| H8 Kế hoạch Phase 1 | LIFECYCLE_PLAN (cl08) + AI_OBJECTIVES (cl06) | slide 3, RPT-023 §12.4, PLN-008 |
| H9 Rủi ro + câu hỏi mở | RISK_REGISTER + RISK_TREATMENT_PLAN (cl06) | RPT-023 §12.5, TP-026 / 027, §8 bản này |
| H10 Quản trị repo | CLAUDE.md + DOCUMENT_CONTROL + NAMING_CONVENTION + COMMUNICATION_PLAN (cl07) + CONSTITUTION + ROLES (cl05) | CAL CLAUDE.md 5 lớp, GOV-001 §5–§6 |

**Bảng chuyển §7.2 thay `<LV>/dossier/` bằng thư mục ISO:**
- slide + bài Andy + tư vấn AI → `docs/cl04_context/source/`;
- RPT-023 / 024 / 025 (bản chép, mã gốc giữ trong tên) → `docs/cl04_context/` làm đầu vào;
- hình → `docs/cl08_operation/fig/`;
- PLN-008 → `docs/cl08_operation/` (nguồn LIFECYCLE_PLAN).

**Thứ tự mới:**
1. Andy commit / tag template, chọn phiên bản ISO.
2. Andy cho phép tạo repo ngoài `D:\Auto_Label` (tên, mã, vị trí).
3. `New-ISOProject.ps1` + sửa 7b.4 (mã hoá, BOM, cache).
4. Andy điền PROJECT_INFO_FORM.
5. Claude điền 5 tài liệu khởi đầu + PROJECT_KICKOFF §1–9.
6. **Andy ký §10.**
7. Chép tài liệu nguồn từ CAL, viết các tài liệu ISO còn lại.
8. Mới đến FID / code.

**CAL có nên chuyển sang khung ISO này không?** Không làm bây giờ (cổng D đang dở). Sau cổng D + bàn giao B: làm **so sánh khoảng trống CAL ↔ template** (SoA cho CAL) rồi Andy quyết (CT-140).

## 7c. Đối chiếu file Word của Andy `docs/consultation/LineVue/Báo cáo phân tích lINEVUE VÀ AUTOLABEL.docx` (v0.5)
**File gồm 2 phần** (V0, đọc 2026-10-10 10:17; 204 đoạn, 1 bảng):
- **(A)** "Bản đánh giá chiến lược: nên tách CAL và LineVue hay tương tác thế nào", mục ⭐1–⭐6. Văn phong AI ("để anh nắm ngay"), **nguồn chưa rõ** → coi là **tư vấn** (CLAUDE.md L3: AI khác chỉ là tư vấn).
- **(B)** Bản chép các câu trả lời của Claude trong chat phiên 29 + bảng 2.1–2.10. Toàn bộ đã có trong RPT-025 (§0, §5b.2). **Lưu ý:** (B) còn câu "khuyến nghị đặt trong CAL tại `docs/projects/linevue/`" và "6 câu ở §8" — **đã lỗi thời**, nay là Y-ISO (§7b.5) và 14 câu (§8).

### 7c.1 Từng ý của (A): đã có / bổ sung / cần sửa
| # | Ý trong (A) | Trạng thái | Ở RPT-025 / xử lý |
|---|---|---|---|
| A1 | Phải tách. CAL = lõi, LineVue = dự án khách dùng lõi. Không trộn code / dữ liệu / checkpoint | **Đã có, khớp** | §7.1, §7b.5 (Y-ISO), RPT-024 §5c |
| A2 | Không thể để LineVue trong repo CAL vì CAL chứa Hydro + logic nội bộ | **Đã có** (v0.4 đổi sang Y-ISO) | §7b.5 |
| A3 | Hydro CC BY-NC-SA: không train thương mại, không làm checkpoint khởi đầu, chỉ làm bộ đề kiểm tra | **Sửa (v0.7, Andy "8.4")**: "chỉ làm bộ đề" quá hẹp — James chỉ định Hydro là dataset thử chính (CLM-118); chỉ cấm giao model / nhãn từ Hydro làm sản phẩm thương mại khi chưa xác nhận | §1.1 |
| A4 | Để chung repo thì "rất dễ dùng nhầm checkpoint / nhãn Hydro" | **Bổ sung** → kiểm soát bằng code, không bằng lời (7c.3 K1) | mới | **[Bỏ 10/10 — Andy gỡ strict cho Hydro]**
| A5 | CAL đang ở cổng D, dự án khách không được chen vào commit / thư mục / đường dẫn / script / config / data | **Đã có**; **sửa nguồn:** cổng D là CAL-PLN-011 §3a, không phải PA-134 | RPT-024 §8 |
| A6 | Hồ sơ LineVue là hồ sơ dự án, không phải hồ sơ nền tảng | **Đã có** | §7.2, §7b.5 |
| A7 | LineVue không có lõi kỹ thuật; mọi thứ (FID, lineage, train, chấm, CVAT, RunRecord, gate, model / data registry) đã có trong CAL | **Đúng phần lớn — sửa 2 chỗ:** (a) "chấm OBB": CAL **không** chấm OBB và **không nên** (chấm bằng mask, RPT-024 §6b (3)); (b) CAL **chưa có** cold start / Stage 1 / cổng good-enough / kích hoạt train lại (§5b.6). Registry có thật: `config/model_registry.json`, `data_issues.json` (V0 `ls config/`) | §5b.6 |
| A8 | §3.1 "CAL giữ" gồm FID-508 (OBB), FID-113 / 218 | **Sửa trạng thái (V0 registry 10/10):** FID-508, 114, 220, 612, 613, 906 **chưa có trong registry** — chỉ là mã dự kiến (RPT-023 §12.2); FID-113 / 218 APPROVED **chưa chạy**; FID-611 là **giao thức mức bằng chứng**, không phải chấm mask (chấm mask = FID-601) | §2, §5c.3 |
| A9 | §3.2 "LineVue tách ra và giữ: … pipeline Stage 1, pipeline Stage 2 …" | **Mâu thuẫn — không nhận.** Code Stage 1 / Stage 2 là **code nền tảng**, viết trong CAL theo FID (§7.1 nguyên tắc 1). Nếu LineVue giữ code Stage 1 / 2 thì sinh hai bản trôi khỏi nhau (bài học LifeOS). LineVue chỉ giữ **cấu hình chạy + RunRecord + kết quả** của Stage 1 / 2 | §7.1 |
| A10 | §4 CAL cung cấp **API / CLI**: cold start, Stage 1, Stage 2, chấm gold, train, xuất nhãn, xuất model | **Bổ sung** — đây là "hợp đồng giao diện" cụ thể cho H4 / SOFTWARE_DESIGN. Hiện trạng V0 ở 7c.2 | mới |
| A11 | LineVue cung cấp: gold, chuẩn lớp, dataset, ProjectConfig, **yêu cầu khách**, ngưỡng good-enough, metadata khách | **Đã có**, thêm "yêu cầu khách" (→ BRS) | §1.2, §7b.5 |
| A12 | Tương tác qua ProjectConfig / FID / RunRecord / manifest / lineage; **không** qua code / data / checkpoint / folder / repo | **Đúng ý, sửa chữ:** LineVue **có** dùng code CAL, nhưng **một chiều theo tag cài đặt** (không sửa, không chép). Yêu cầu sửa lõi → ghi PENDING CAL → FID CAL (RPT-024 §8) | 7c.2 |
| A13 | Nếu không tách: 6 rủi ro (vi phạm licence Hydro · checkpoint khách bị ghi đè · dữ liệu khách trộn vào Hydro · không audit được · không bàn giao được · không mở rộng đa khách) | **Bổ sung** làm 6 dòng đầu RISK_REGISTER của LineVue (H9 → cl06), mỗi dòng gắn kiểm soát (7c.3) | mới |
| A14 | Kết luận cuối (tách repo; tương tác qua ProjectConfig / FID / RunRecord; Hydro chỉ là bộ đề) | **Khớp** §7b.5 + §0 | — |

**Điều (A) không nói mà RPT-025 có** (giữ, không bỏ): khung ISO + kiểm soát AI (§7b); gold-dev / gold-lock (§1.2); làn VLM / mask song song (§3.3, §4.3); Giai đoạn 0 (§5); metadata (§5b.4); điểm dừng + bàn giao (§5c.3 Δ16–Δ17); chính sách dữ liệu bằng gate (Δ5); rủi ro PIPEDA với video có người (§7b.3).

### 7c.2 Hợp đồng giao diện CAL ↔ LineVue (từ A10, hiện trạng V0 2026-10-10)
| Lệnh CAL cung cấp | Hiện có (V0) | Còn thiếu | FID |
|---|---|---|---|
| Chạy pipeline theo lớp | `python -m autolabel run [LỚP…] -c config.yaml` qua Orchestrator, có RunRecord (FID-902, `src/autolabel/cli.py`); cấu hình `config/run.production.yaml` | đọc ProjectConfig + chặn đọc chéo dự án | FID-114 / 906 dự kiến |
| Cold start / Giai đoạn 0 (chạy làn trên gold-dev) | không có (chỉ script thí nghiệm rời `exp054_local_vlm.py`…) | toàn bộ | FID-220 / 613 dự kiến |
| Stage 1 (chọn lô → nháp → CVAT) | đẩy / kéo CVAT có (FID-502 / 503 DONE); chọn lô chưa (FID-218 chưa code) | lệnh nối liền + chế độ gán từ đầu | sửa 502; FID-218 |
| Stage 2 (model nháp → CVAT) | L1 production + CVAT có (205 / 211 / 204, 501–505) | lệnh nối liền một người dùng | slide 3 việc 3 |
| Chấm trên gold | lõi chấm FID-601 DONE | chấm theo lớp + nhật ký đọc gold | FID-613 dự kiến |
| Train / train lại | FID-701 / 702 PARTIAL (`scripts/pln011_step13_retrain.py`) | cổng N + tỉ lệ sửa | sửa 703 |
| Xuất nhãn | FID-505 DONE (COCO mask + lineage) | OBB suy ra | FID-508 dự kiến |
| Xuất model + bảng chấm | `models/production/` + `production_lock.json` (CAL) | gói bàn giao theo dự án | chưa có mã |

→ Đây là nội dung của H4 "cách dùng CAL" (SOFTWARE_DESIGN, §7b.5). Viết khi D.1 / D.2 test xong và có tag CAL.

### 7c.3 Kiểm soát cho 6 rủi ro của (A13) — đưa vào RISK_REGISTER LineVue
| Rủi ro | Kiểm soát (bằng code nếu được) | Loại |
|---|---|---|
| ~~R1 Vi phạm licence Hydro~~ | **[Bỏ 10/10: Andy "gỡ bỏ strict cho Hydro" — Hydro public, không gate K1; chỉ ghi licence CC BY-NC-SA làm thông tin trong dataset card]** | — |
| R2 Checkpoint khách bị ghi đè | checkpoint theo `models/projects/<pid>/` + `production_lock` riêng; luật giữ / bỏ FID-703 có ghi `ApprovalDecision` (human_gate) | code (sửa 703) |
| R3 Dữ liệu khách trộn vào Hydro | repo riêng (Y-ISO); gate `pid` chặn đọc ngoài `data/projects/<pid>/` | code (FID-906) |
| R4 Không audit được | RunRecord mỗi lần chạy + audit ledger template ISO + AUDIT_PROGRAMME (cl09) | code + tài liệu |
| R5 Không bàn giao được | gói bàn giao Δ17 + điểm dừng Δ16 + bảng chấm gold-lock | code + tài liệu |
| R6 Không mở rộng đa khách | một repo / một khách tạo từ template ISO; lõi CAL không chứa gì riêng của khách (arch_lint kiểm) | quy trình |

## 7d. Bản đồ đường dẫn: chuyển sang `D:\LineVue_Label` + đường dẫn tham khảo lại CAL (v0.6, Andy chốt thư mục 2026-10-10)
**Andy (A):** thư mục mới là `D:\LineVue_Label`; báo cáo phải ghi **đường dẫn** để sau này cần tham khảo data thì vào lại dễ.
**Hiện trạng (V0, `ls` 2026-10-10):** `D:\LineVue_Label` **đã có, đang trống** (0 tệp, chưa có git). CAL HEAD lúc viết = `047a4f1`, còn 45+ mục chưa commit.

**Ba điều kéo theo:**
1. `New-ISOProject.ps1` **dừng nếu thư mục đích đã tồn tại** (V0, dòng *"Thu muc da ton tai: $Path -- dat ten khac hoac xoa truoc"*). Hai cách:
   - (a) Andy xoá thư mục trống rồi chạy script;
   - (b) Claude chép template bằng tay theo đúng các bước của script.
   
   Cả hai đều cần Andy cho phép (L4).
2. `D:\ISO_CA` **không có trên máy này** (V0). Bản ISO duy nhất có sẵn là `D:\ISO_framework` (ISO_EU_CA) → §8 câu 11 thành: **dùng ISO_EU_CA**, ghi các mục EU không áp dụng vào EXCLUSIONS / SoA. Nếu ISO_CA có ở máy khác thì Andy chép sang.
3. Đường dẫn CAL ghi theo **commit**: trước khi chép, commit CAL (D.1 / D.2 + tài liệu phiên 28–29) và ghi hash vào `CAL_REFERENCES.md` của dự án mới. Nhờ vậy mỗi đường dẫn tham khảo chỉ về **đúng phiên bản** đã dùng.

### 7d.1 Cây thư mục đích (theo template ISO + phần riêng LineVue)
```
D:\LineVue_Label\                          repo git riêng (tạo từ D:\ISO_framework đã gắn tag)
  CLAUDE.md                                 ← template + 5 lớp CAL (§7b.3) + tag ISO + hash CAL
  PROJECT_INFO_FORM.md                      ← Andy điền
  docs\cl01_scope\ … docs\cl10_improvement\ ← 13 tài liệu bắt buộc + kickoff (§7b.5)
  docs\cl02_normative_references\CAL_REFERENCES.md   ← BẢNG 7d.3 (đường dẫn tham khảo CAL, có hash)
  docs\cl04_context\source\20261009_james_slides\    ← slide gốc
  docs\cl04_context\source\                          ← bài Andy, file Word đánh giá
  docs\cl04_context\consultation\                    ← tư vấn AI
  docs\cl04_context\cal_inputs\                      ← bản chép RPT-023 / 024 / 025 (+ .docx)
  docs\cl08_operation\fig\                           ← hình lưu đồ
  docs\features\                                     ← FID riêng LineVue (cấu hình, không code lõi)
  config\projects\linevue.json              ← ProjectConfig (lớp, chính sách dữ liệu, licence, ngưỡng)
  data\  (NGOÀI GIT)  raw\ · gold\<v>\ · processed\ · anchors\   ← dữ liệu LineVue, KHÔNG có Hydro
  models\ (NGOÀI GIT) checkpoint LineVue + production_lock riêng
```

### 7d.2 Bảng chép: nguồn → đích (đường dẫn tuyệt đối; **sao chép, giữ bản gốc**)
| # | Nguồn (CAL) | Đích (`D:\LineVue_Label\…`) |
|---|---|---|
| 1 | `D:\Auto_Label\docs\consultation\LineVue\Flowchart\1.jpg`, `2.jpg`, `3.jpg`, `all.jpg` | `docs\cl04_context\source\20261009_james_slides\` |
| 2 | `D:\Auto_Label\docs\consultation\LineVue\PIPELINE LINEVUE.md` | `docs\cl04_context\source\` |
| ~~3~~ | ~~`D:\Auto_Label\docs\consultation\LineVue\Báo cáo phân tích lINEVUE VÀ AUTOLABEL.docx`~~ | **không chép** — bản nháp của Andy, đã đưa vào RPT-025 §7c; bỏ sau khi chuyển xong (§8 câu 17) |
| 4 | `D:\Auto_Label\docs\consultation\LineVue\261007_NEWPIPELINE.md` | `docs\cl04_context\consultation\` |
| 5 | `D:\Auto_Label\docs\records\CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md` | `docs\cl04_context\cal_inputs\` |
| 6 | `D:\Auto_Label\docs\records\CAL-RPT-024_20261009_NEW_PIPELINE_INTENT_PRODUCT_BRIEF.md` | `docs\cl04_context\cal_inputs\` |
| 7 | `D:\Auto_Label\docs\records\CAL-RPT-025_20261010_LINEVUE_STEP_ANALYSIS_MIGRATION_PLAN.md` + `D:\Auto_Label\docs\deliverables\CAL-RPT-025_…_v0.6.docx` | `docs\cl04_context\cal_inputs\` |
| 8 | `D:\Auto_Label\docs\records\exp_data\CAL-RPT-024\fig1…fig5.png` | `docs\cl08_operation\fig\` |
| 9 | `D:\Auto_Label\docs\records\exp_data\CAL-RPT-025\figA_linevue_as_intended.png`, `figB_linevue_optimized.png` | `docs\cl08_operation\fig\` |
| 10 | `D:\Auto_Label\docs\records\CAL-PLN-008_20261006_COLAB_OPEN_SOURCE_VLM_PLAN.md` (khi Andy duyệt PLN-008) | `docs\cl08_operation\` |

Liên kết trong bản chép (vd. `exp_data/…`, `CLAIM_REGISTER.md`) sẽ gãy ở repo mới. Khi chép, thêm một dòng đầu mỗi tệp: *"Bản chép từ `D:\Auto_Label\…` @ <hash>; liên kết nội bộ tra CAL_REFERENCES.md"*. **Không sửa** nội dung.

### 7d.3 Đường dẫn tham khảo lại CAL (KHÔNG chép, chỉ trỏ) → `docs\cl02_normative_references\CAL_REFERENCES.md`
| Cần tra | Đường dẫn (V0 tồn tại 2026-10-10) | Ghi chú |
|---|---|---|
| Repo CAL (code lõi, dùng theo tag) | `D:\Auto_Label\` (git `main`) | chỉ đọc từ LineVue |
| CLI chạy pipeline | `D:\Auto_Label\src\autolabel\cli.py` (`python -m autolabel run … -c …`); cấu hình mẫu `D:\Auto_Label\config\run.production.yaml` | FID-902 |
| Kiến trúc + registry FID | `D:\Auto_Label\docs\architecture\CAL-ARC-001_PIPELINE_ARCHITECTURE.md`, `CAL-ARC-002_FID_ROADMAP.md`; `D:\Auto_Label\config\fid_registry.json` | |
| **Dữ liệu Hydro gốc** (CC BY-NC-SA — dataset thử chính do James chỉ định, CLM-118) | `D:\Auto_Label\data\raw\CableInspect-AD\` (`Cable_1…3\`, `cable_N.json`, `cable_N_seg.json`, `license.txt`) | dataset thử chính LineVue Phase 1: đo / train / chạy pipeline (đọc tại chỗ, không chép bản sao); licence CC BY-NC-SA ghi làm thông tin, không gate (Andy 10/10) |
| Manifest Hydro (M2) | `D:\Auto_Label\data\processed\manifest\` | sẽ dựng lại sau CT-139 |
| Phép chia theo lỗi vật lý | `D:\Auto_Label\docs\records\exp_data\CAL-FID-102-shared-split\`; đặc tả `D:\Auto_Label\docs\features\CAL-FID-102_20260921_SPLIT_BY_DEFECT_ID.md` | |
| Chuẩn lớp Hydro (Table S1) | `D:\Auto_Label\docs\records\CAL-DSC-001_20260921_CABLEINSPECT_AD.md` §5 (+ `_EN.md`); khảo sát `CAL-RES-001_20260922_TABLE_S1_STANDARDS_AND_DATASET_SURVEY.md` | mẫu cho "chuẩn lớp" (Δ1) |
| Chuẩn đánh giá | `D:\Auto_Label\docs\governance\CAL-GOV-004_CV_EVALUATION_STANDARD.md`; `D:\Auto_Label\docs\features\CAL-FID-601_20260921_MATCHING_METRICS.md`, `CAL-FID-611_20261009_CROSS_CABLE_VALIDATION.md`, `CAL-FID-703_20261001_COMPARE_AND_SWAP_RULE.md` | |
| Hình học hộp xoay M2 | `D:\Auto_Label\docs\features\CAL-FID-101_20260921_MANIFEST_FRAME_LOADER.md` §11; `D:\Auto_Label\docs\records\CAL-RES-036_20261009_ROTATED_BOX_CLIP_VERIFICATION.md` | quy ước góc (CLM-335) |
| Cold start trên Hydro | `D:\Auto_Label\docs\features\CAL-FID-218_20261006_COLD_START_SIMULATION.md` | SP0 |
| Xuất nhãn | `D:\Auto_Label\docs\features\CAL-FID-505_20260930_EXPORT_REVIEWED_DATASET.md` | |
| Model production + khoá | `D:\Auto_Label\models\production\`; `D:\Auto_Label\config\production_lock.json`; `D:\Auto_Label\config\model_registry.json` | |
| Trọng số mô hình nền đã tải | `D:\Auto_Label\models\sam2-hiera-tiny\`, `sam2.1-hiera-large\`, `sam3\`, `hq-sam2\`, `grounding-dino-tiny\`, `owlv2-base-patch16-ensemble\`, `dinov2-small\` | kiểm licence trước khi dùng cho khách (SoA A.8.2) |
| Số đo VLM (GPT / Qwen / InternVL) | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-016-gpt6astra-vs-others\`, `CAL-EXP-051-gpt6-full-val\`, `CAL-EXP-052-gpt6-polygon\`, `CAL-EXP-053-gpt4o-val579\`, `CAL-EXP-054-local-vlm\`; báo cáo `D:\Auto_Label\docs\records\CAL-EXP-051_20261005_GPT6_FULL_VAL579.md`, `CAL-EXP-052_…`, `CAL-EXP-053_…`, `CAL-EXP-054_20261005_LOCAL_VLM.md`; script `D:\Auto_Label\scripts\exp054_local_vlm.py` | CLM-158, 262–269 |
| Số đo SAM 2 / SAM 3 | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-017-sam3-only\`, `CAL-EXP-020-sam2-mask-quality\`, `CAL-EXP-025-sam3-mask-quality\`, `CAL-EXP-063-213g\`, `CAL-EXP-064-backup-mask\`; báo cáo `CAL-EXP-063_20261006_213G_MASK_MATCH_AND_SAM2_REFINE.md`, `CAL-EXP-064_20261006_BACKUP_MASK_MODEL.md` | CLM-163, 184, 185, 281–284 |
| Đường cong học (bao nhiêu nhãn) | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-042-learning-curve\` | CLM-221 |
| YOLO / Grounding DINO đối chứng | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-014-yolo11-baseline-comparison\`; `CAL-EXP-014_20260927_YOLO11_BASELINE_COMPARISON.md` | |
| Video dây chuyền (ý định B) | `D:\Auto_Label\docs\records\CAL-RES-032_20261008_PRODUCTION_LINE_VIDEO_REVIEW.md` + `D:\Auto_Label\docs\deliverables\CAL-RES-032_20261008_PRODUCTION_LINE_VIDEO_REVIEW_v1.0.docx` | |
| Sổ kết luận + kết quả | `D:\Auto_Label\docs\records\CLAIM_REGISTER.md`; `D:\Auto_Label\config\results_register.json` → `CAL-RES-026_20261007_RESULTS_TRACEABILITY_AUDIT.md` §10 | tra theo mã CLM |
| Mọi mã tài liệu CAL | `D:\Auto_Label\docs\records\INDEX.md` (tự sinh) | |
| Kế hoạch CAL (cổng D) | `D:\Auto_Label\docs\records\CAL-PLN-011_20261007_PHASE1_COMPLETION_PHASE2_RESEARCH.md` §3a | |
| Template ISO | `D:\ISO_framework\` (ISO_EU_CA; ghi tag khi tạo) | |

**Luật dùng bảng:** LineVue **chỉ đọc** các đường dẫn trên, không ghi vào `D:\Auto_Label`. Đường dẫn đổi (CAL đổi tên / chuyển tệp) thì sửa CAL_REFERENCES.md trong cùng một commit với lần cập nhật hash CAL. Dữ liệu Hydro **không** chép sang `D:\LineVue_Label\data\` (licence + "never pooled").

## 8. Câu hỏi cho Andy (khuyến nghị in đậm)
1. Chấp nhận cách tách "hợp đồng lớp" = chuẩn lớp (a) + gold (b) + luật chấm (c), và gold-dev / gold-lock? **Có.** — **[DUYỆT: Andy "8.1 ok", 2026-10-10]**
2. Bước 3 và 4 thiết kế thành nhiều làn song song, chọn theo lớp bằng gold; GPT là một làn, chỉ bật khi dữ liệu công khai? **Có.** — **[DUYỆT: Andy "8.2 ok", 2026-10-10]**
3. Đặt tên "Giai đoạn 0 — Thử nghiệm theo lớp" cho slide 1 + slide 3 việc 1–2, đưa vào CAL-DEC-008? **Có.** — **[DUYỆT: Andy "8.3 ok", 2026-10-10]**
4. ~~Hydro chỉ làm bộ đề kiểm tra~~ **[DUYỆT CÓ SỬA: Andy "8.4 phải dùng vì họ đã gửi email và chỉ định test trước đây trên hydro", 2026-10-10]** → Hydro là **dataset thử chính** của LineVue Phase 1 (James chỉ định, CLM-118): đo, chạy trọn pipeline, train thử. Chỉ giữ một ràng buộc: model / nhãn từ Hydro không giao khách làm sản phẩm thương mại khi James / pháp lý chưa xác nhận (CC BY-NC-SA, V3) → hỏi James. Ghi vào H6. **[Andy 2026-10-10: "gỡ bỏ strict cho Hydro rồi mà" → KHÔNG đặt ràng buộc / gate cho Hydro trong LineVue; licence CC BY-NC-SA chỉ ghi làm thông tin trong dataset card / H6, Andy quyết cách dùng]**
5. Thư mục đích `<LV>`: X (`docs/projects/linevue/` trong CAL) hay Y (repo riêng, tên + vị trí)? **X.** — **[DUYỆT: Andy 2026-10-10 "khi có folder mới thì toàn bộ gì liên quan phải để ở `D:\LineVue_Label`" → chọn Y; X bỏ]**
6. Bảng [§7.2](#72-bảng-chuyển-kiểm-tồn-tại-v0-2026-10-10) (bản đường dẫn tuyệt đối: [§7d.2](#7d2-bảng-chép-nguồn--đích-đường-dẫn-tuyệt-đối-sao-chép-giữ-bản-gốc), đích `D:\LineVue_Label`): sao chép (giữ bản gốc) đúng như cột "Hành động"? **Có.** — **[DUYỆT: Andy "ok" 2026-10-10 → (a) sao chép, giữ bản gốc trong CAL + ghi chú "đã chép"]**
7. Thêm vào câu hỏi gửi James (RPT-023 §9): (a) điều kiện dừng vòng Stage 2; (b) N ở 2.5 và 2.9; (c) khách có bảng định nghĩa / mức độ lỗi riêng không; (d) slide 3 việc 2 chỉ so **box** — có cần mask không? **Có.** — **[DUYỆT: Andy "7. có" 2026-10-10 → đã thêm vào RPT-023 §9 câu 6–9]**
8. Slide 3 việc 1: gán gold tối thiểu cho ~50 ảnh LineVue để báo số, không chỉ xem bằng mắt? **Có** (khi có dữ liệu). — **[DUYỆT: Andy "8 có" 2026-10-10]**
9. Dự án mới dựng bằng template `D:\ISO_framework` **từ ngày đầu**, kiểm soát AI = CONSTITUTION P1–P8 + human_gate + phần riêng CAL (§7b.3)? **Có.** — **[DUYỆT: Andy "9 ok" 2026-10-10]**
10. Câu 5 đổi: thư mục đích = **Y-ISO** (repo riêng tạo bằng `New-ISOProject.ps1`, không chứa code sản phẩm), thay X? **Có** (§7b.5). — **[DUYỆT: Andy "10 ok" 2026-10-10 → `D:\LineVue_Label` = repo theo template ISO, không chứa code sản phẩm]**
11. Phiên bản ISO: ~~EU_CA hay ISO_CA~~ **[v0.6: `D:\ISO_CA` không có trên máy (V0) → dùng ISO_EU_CA `D:\ISO_framework`, mục EU không áp dụng ghi EXCLUSIONS / SoA]**? **Có.** — **[DUYỆT: Andy "11. `D:\ISO_framework`" 2026-10-10 → ISO_EU_CA]**
12. Andy commit / gắn tag template trước khi tạo dự án (template đang có 3 thay đổi chưa commit, §7b.4)? **Có.** — **[DUYỆT: Andy "12 ok" 2026-10-10; người thực hiện commit / tag trong `D:\ISO_framework`: chưa chốt]**
13. Bộ hồ sơ H1–H10 viết thẳng vào tài liệu ISO (bảng §7b.5), không viết bộ riêng? **Có.** — **[DUYỆT: Andy "13 ok" 2026-10-10]**
14. So sánh khoảng trống CAL ↔ template ISO sau cổng D (CT-140)? **Có.** — **[DUYỆT: Andy "14 ok" 2026-10-10]**
15. Không nhận ý A9 của bản đánh giá trong file Word (LineVue giữ code Stage 1 / 2); code nền tảng ở CAL, LineVue chỉ giữ cấu hình + kết quả? **Có.** — **[DUYỆT CÓ SỬA: Andy 2026-10-10 "trước mắt là dùng từ autolabel nhưng sau này phải tách ra" → trước mắt LineVue dùng code CAL theo tag, không chép; sau này tách lõi khi đủ 3 điều kiện (cổng D + tag; LineVue chạy dữ liệu thật; chốt quyền sở hữu code), cách (1) gói lõi riêng hoặc (2) chuyển lõi sang LineVue, không fork; CAL-DEC riêng — PENDING DECISION 10/10, CT-141]**
16. Đưa **5 rủi ro** A13 (R2–R6) + kiểm soát 7c.3 vào RISK_REGISTER LineVue; **bỏ R1 / K1** (Andy đã gỡ strict cho Hydro)? **Có.** — **[DUYỆT: Andy "16 ok" 2026-10-10]**
17. Phần (B) của file Word là bản chép chat đã lỗi thời ở 2 chỗ (X, "6 câu") — Andy tự sửa hay Claude thêm ghi chú vào file? **Andy quyết** (Claude không sửa file Word của Andy khi chưa được bảo). — **[DUYỆT: Andy 2026-10-10 "sau khi Claude làm xong đầy đủ thì bỏ file của Andy, chỉ nháp" → file Word chỉ là nháp, KHÔNG chép sang `D:\LineVue_Label`; nội dung đã nằm trong RPT-025 §7c; bỏ file sau khi chuyển hồ sơ xong (xoá lúc đó vẫn hỏi Andy một lần, L4)]**
18. `D:\LineVue_Label` đã có và trống: (a) Andy xoá thư mục trống để chạy `New-ISOProject.ps1`, hay (b) Claude chép template bằng tay theo các bước của script? **(b)** — giữ thư mục Andy đã tạo, ít thao tác xoá. — **[DUYỆT (a): Andy 2026-10-10 "vậy thì tôi xoá thư mục, Claude tự tạo" → Andy xoá thư mục trống; Claude tạo `D:\LineVue_Label` bằng `New-ISOProject.ps1` (sau câu 12 tag template + câu 19 commit CAL)]**
19. Commit CAL (D.1 / D.2 + tài liệu phiên 28–29) **trước** khi chép, để CAL_REFERENCES.md ghi hash cố định? **Có.**
20. ~~Hydro không công khai → restricted~~ **[RÚT LẠI 2026-10-10: Andy nói lại — Hydro công bố công khai (CC BY-NC-SA), Andy nhận qua Kinectrics; chính sách giữ nguyên "công khai, phi thương mại"; CA-124]**

## 9. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-10 | Bản đầu, theo yêu cầu Andy phiên 29: phân tích công đoạn + tính chất trước khi migrate; chưa di chuyển file |
| v0.2 | 2026-10-10 | §5b: đọc nguyên văn từng ô slide 2 (2.1–2.10) + slide 3; trả lời 10 cách hiểu của Andy; gold ≠ kho nhãn tích luỹ; metadata slide thiếu, CAL có; so luồng CAL ↔ slide 2; §8 thêm câu 7–8 |
| v0.3 | 2026-10-10 | §5c: lưu đồ A (đúng slide) + lưu đồ B (tối ưu, Δ1–Δ18 có căn cứ), so sánh A / B, truy vết nơi ghi tranh luận, ghi lại gộp PA-133 + PA-134; hình `scripts/build_rpt025_flowcharts.py` |
| v0.4 | 2026-10-10 | §7b: bài học CAL (ISO vá dần, CA-123), template `D:\ISO_framework` đọc V0 (Clause 1–10, PROJECT_KICKOFF, CONSTITUTION P1–P8, human_gate; `src` LLM không áp dụng), kiểm soát AI gộp template + CAL, 5 điều xử lý trước khi dùng template, H1–H10 → tài liệu ISO, đổi khuyến nghị X → Y-ISO; §8 câu 9–14 |
| v0.5 | 2026-10-10 | §7c: đối chiếu file Word `Báo cáo phân tích lINEVUE VÀ AUTOLABEL.docx` — 14 ý của bản đánh giá chiến lược (A): 8 đã có, 4 bổ sung (A4, A10, A11, A13), sửa A5 / A7 / A8 / A12, không nhận A9; hợp đồng giao diện CAL ↔ LineVue (7c.2); kiểm soát 6 rủi ro (7c.3); §8 câu 15–17 |
| v0.6 | 2026-10-10 | §7d: thư mục đích `D:\LineVue_Label` (Andy chốt; V0: đã có, trống, chưa git); cây thư mục đích; bảng chép 10 dòng nguồn → đích tuyệt đối; bảng đường dẫn tham khảo CAL (không chép) → `CAL_REFERENCES.md`; V0: `D:\ISO_CA` không có → dùng ISO_EU_CA; `New-ISOProject.ps1` dừng khi thư mục đã có; §8 câu 11 sửa, câu 18–19 |
| v0.7 | 2026-10-10 | Andy duyệt §8 câu 1–3; câu 4 sửa theo Andy: Hydro là dataset thử chính do James chỉ định (CLM-118), chỉ cấm giao model / nhãn từ Hydro làm sản phẩm thương mại khi chưa xác nhận; sửa §1.1, §7c A3, §7d.3 |
| v0.7b | 2026-10-10 | §1.1: Andy — Hydro là dữ liệu ngành Kinectrics, "không có trên Kaggle", "không tìm thấy ở bên ngoài" (không cần kiểm nguồn); ADVISORY đổi chính sách Hydro sang restricted; §8 câu 20 |
| v0.7c | 2026-10-10 | Sửa §1.1: Hydro công bố công khai (CC BY-NC-SA), Andy nhận qua Kinectrics, không có trên Kaggle; rút lại ADVISORY "restricted" của v0.7b (Claude đọc sai, CA-124); câu 20 rút lại |
| v0.7d | 2026-10-10 | §8 câu 5 duyệt: mọi thứ liên quan LineVue để ở `D:\LineVue_Label` (Y), X bỏ |
| v0.7e | 2026-10-10 | §8 câu 6 duyệt: (a) sao chép theo §7d.2, giữ bản gốc |
| v0.7f | 2026-10-10 | §8 câu 7 duyệt: 4 câu hỏi James thêm vào RPT-023 §9 (câu 6–9) |
| v0.7g | 2026-10-10 | §8 câu 8 duyệt: gold tối thiểu ~50 ảnh LineVue để báo số (khi có dữ liệu) |
| v0.7h | 2026-10-10 | §8 câu 9 duyệt: dựng bằng template `D:\ISO_framework` từ ngày đầu; kiểm soát AI = CONSTITUTION P1–P8 + human_gate + phần riêng CAL |
| v0.7i | 2026-10-10 | §8 câu 10 duyệt: Y-ISO tại `D:\LineVue_Label` |
| v0.7j | 2026-10-10 | §8 câu 11 duyệt: template `D:\ISO_framework` (ISO_EU_CA) |
| v0.7k | 2026-10-10 | §8 câu 12 duyệt: commit + tag template trước khi chép |
| v0.7l | 2026-10-10 | §8 câu 13 duyệt: H1–H10 viết thẳng vào tài liệu ISO (§7b.5) |
| v0.7m | 2026-10-10 | §8 câu 14 duyệt: CT-140 sau cổng D |
| v0.7n | 2026-10-10 | §8 câu 15 duyệt có sửa: dùng CAL trước, tách lõi sau (CT-141) |
| v0.7o | 2026-10-10 | Andy "gỡ bỏ strict cho Hydro rồi mà": bỏ R1 / K1 (gate chặn checkpoint / nhãn Hydro), §1.1 + câu 4 thêm ghi chú, câu 16 còn 5 rủi ro |
| v0.7p | 2026-10-10 | §8 câu 16 duyệt: 5 rủi ro R2–R6 vào RISK_REGISTER LineVue |
| v0.7q | 2026-10-10 | §8 câu 17 duyệt: file Word của Andy là nháp, không chép, bỏ sau khi chuyển xong; §7d.2 dòng 3 gạch |
| v0.7r | 2026-10-10 | §8 câu 18 duyệt (a): Andy xoá thư mục trống, Claude tạo bằng `New-ISOProject.ps1` |
