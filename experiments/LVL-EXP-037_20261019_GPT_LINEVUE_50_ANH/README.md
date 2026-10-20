# LVL-EXP-037 — LineVue GPT Test theo slide James: GPT zero-shot chỉ chỗ (box / point, 2 lượt riêng) + đặt tên → SAM 3 vẽ mask → OBB → CVAT; prompt kiểu Andy (mở) vs kiểu James (1 lớp / lượt, có / không định nghĩa); so trần SAM 3 + Qwen
ID: LVL-EXP-037 | Version: v1.3 | Status: DONE | Date: 2026-10-19
Truy vết: SRS-P1-001 (SL3-1 "LineVue GPT Test — Testing visual recognition capabilities on specialized dataset · Small initial sample set (~50 images) · Visual inspection of output quality & results") · SL3-2 ("Compare bounding box accuracy against proprietary models") · SL1-1 ("Define class — Type, anchors, prompts") · SL1-a ("Runs once per class, per project") · SL1-3 ("VLM finds items — Boxes or points") · SL1-4 ("SAM 3 makes masks — Box prompt → mask → OBB") · ADD-09 · nguồn [20261019_andy_auto_label_nhieu_khach.md](../../docs/records/source/20261019_andy_auto_label_nhieu_khach.md) §5 (#1036–#1054) · **QĐ 66** (mở lại thử GPT lúc xây dựng) · QĐ 35 (box + point mọi EXP) · QĐ 36 (LineVue được gửi AI ngoài) · FID-004 (SAM 3 chỉ nhận box / point — giữ nguyên) · FID-016 (Class Card) · so EXP-003 / 004 / 005 / 008 / 011 / 017 / 025 / 036 · RPT-002
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-037 -- python experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/exp037.py` | Phần nặng: `runs/LVL-EXP-037/` (ngoài git)

> **v1.0 APPROVED — Andy #1055 "ok"** (duyệt kế hoạch v0.4 + định nghĩa §2b + cho chạy bước 0). Chạy đủ 750 lượt **chỉ sau** khi Andy duyệt chi phí ước từ bước 0 (§2e).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | (Q1) GPT **nhìn ảnh LineVue** có nhận ra lỗi trên cáp không (slide 3 ô 1) · (Q2) GPT chỉ chỗ bằng **box hay point** tốt hơn cho SAM 3 vẽ mask, so **trần SAM 3** (box chuyên gia) và **Qwen** · (Q3) **prompt khác → annotation khác** không; **định nghĩa lớp** có giúp GPT gọi đúng lớp (deposit / welded…) không |
| Chỉ số (E10) | L50: Andy xem bằng mắt + P / R cấp ảnh theo nhãn khách + độ ổn định khi lặp · H20: box P / R / F1 @ IoU 0,3 theo lớp (bộ chấm RPT-002 / EXP-005) · điểm trong box gold · **mask mIoU sau SAM 3** · OBB IoU · ma trận nhầm lớp (nhánh J) |
| Đầu vào | **L50** = mẫu EXP-017 `images_sample50.txt` (V0: `train_dev` 25 anomaly + 25 good; chứa 20 ảnh EXP-036; không trùng 50 ảnh bàn giao `test`) · **H20** = Hydro DEV20 (công khai; box + mask + lớp chuyên gia; cùng 20 khung EXP-005 / 008) |
| Đầu ra | `runs/LVL-EXP-037/gpt_*.jsonl` (câu trả lời thô) · mask SAM 3 · `results/summary.json` · hình · task CVAT · Word |
| Kết quả | (V0 `results/summary.json`; 750 / 750 lượt, 0 lỗi, 1,93 M token vào + 0,13 M ra ≈ **5 USD** theo giá V2) **Q1 LineVue:** GPT A-box bắt **16 / 25** ảnh lỗi (R 0,64), báo nhầm **7 / 25** ảnh tốt (FPR 0,28) — mọi box nằm **trên sợi cáp**; trên 20 ảnh chung Qwen 4B EXP-036 báo lỗi 20 / 20 (FPR 1,00) vs GPT 0,40 · tên GPT ("surface abrasion / gouge") **giống nhau trên ảnh lỗi và ảnh tốt**. **Q2 Hydro:** GPT **box** F1 **0,69** (P 0,92), mask SAM 3 mIoU **0,425** ≈ trần box chuyên gia 0,483 · GPT **point** F1 0,32, mask 0,137 (SAM 3 tô cả sợi — như Qwen) → với GPT **box > point rõ** · Qwen (EXP-005 / 008, hỏi 7 lớp) F1 0,05–0,08. **Q3:** hỏi 1 lớp / lượt (kiểu James) → GPT **báo có lớp được hỏi ở 50 % lượt lớp vắng** (61 / 121), cùng 1 vùng bị gán 2–7 lớp (19 / 52 vùng) → F1 0,20; **định nghĩa (Jd) không sửa được** (F1 0,20, sai lớp 0,31 vs 0,36, lớp vắng 69 / 121) |
| Kết luận | **ĐẠT một phần** (§5): GPT **tìm vùng lỗi được** khi hỏi mở + box (gần trần SAM 3 trên Hydro; trên LineVue tốt hơn Qwen rõ nhưng vẫn báo nhầm 28 % ảnh tốt) · **không gọi tên / phân lớp được** zero-shot, kể cả có định nghĩa → giữ thứ tự "tìm vùng trước, phân lớp sau bằng ảnh mẫu + train" |

## 1. Trao đổi thiết kế với Andy (#1036–#1054) — đã chốt
| # | Andy hỏi / nói | Kết luận (bằng chứng) |
|---|---|---|
| 1 | Thử GPT theo yêu cầu James, 50 ảnh trước (#1037 / #1038) | QĐ 66; L50 = mẫu EXP-017 (`train_dev`), không đụng 50 ảnh bàn giao (QĐ 65) |
| 2 | Prompt mô tả gì: (1) ngữ cảnh dataset + tìm lỗi + tên, hay (2) "tìm spaced strand" (#1039) | Cả hai: **nhánh A** = kiểu (1) — cách nghĩ Andy · **nhánh J** = kiểu (2) — slide 1 "Runs once per class" |
| 3 | Qwen point giúp SAM 3 tốt hơn box? (#1040, #1041 EXP-017) | **Đúng với Qwen:** point > box (EXP-017 LineVue: box 2B báo lỗi 99 % ảnh tốt, point 33 % · EXP-004 recall 61–69 % vs 36–43 % · EXP-011 welded 4B mask 0,54 vs 0,25). **Nhưng chỉ đúng chỗ thì box > point** (EXP-003 5 / 7 lớp · EXP-025 mIoU 0,420 vs 0,271); point trên cáp → SAM 3 tô cả sợi (EXP-008, b001). GPT có thể khác → thử cả hai |
| 4 | Qwen trả box **hoặc** point; không thể trả cả hai cùng lúc (#1042) | Hỏi **2 lượt riêng** (hỏi chung thì point dễ chỉ là tâm box → không độc lập) |
| 5 | GPT xuất được box, point và cả annotation, còn Qwen cần SAM 3? (#1043) | **Không.** Qwen và GPT cùng loại VLM: ảnh + chữ → **chữ** (toạ độ box / point). Không cái nào ra mask pixel → **cả hai cần SAM 3** cho mask / OBB |
| 6 | GPT lớn hơn nên annotation tốt hơn? (#1044) | Box GPT khoanh trúng hơn trên Hydro (RPT-002: GPT-6 Astra F1 72,1 · GPT-6.1 Sol 77,7 vs Qwen 2B 30,6) nhưng **GPT-4o chỉ 7,0** → lớn ≠ tốt. Mask vẫn do SAM 3. LineVue chưa có số |
| 7 | Làm sao biết box sai để chuyển sang point? (#1045) | Tầng 1: chọn box / point **theo lớp trên gold** (slide 1 ô 5; EXP-011 chọn point cho welded). Tầng 2: tín hiệu từng ảnh (box quá to · mask phủ cả sợi · box / point lệch · `iou_score` SAM 3 thấp) — FID-004 cấm gắn cờ khi chưa có ngưỡng → **đo ở §2d (phụ)** |
| 8 | Khác prompt thì annotation thế nào? (#1046) | Đã thấy trên Qwen: RPT-002 Qwen2.5-3B prompt v1 **0 box** → v2 F1 22,4 · EXP-018 gọi "dirt" 87 lần (cả ảnh tốt) · EXP-036 tên lặp ví dụ trong prompt. Đổi: có box không · box ở đâu · tên. GPT chưa đo → **lượt lặp R** tách "do prompt" khỏi "GPT tự dao động" |
| 9 | Prompt theo James hay Andy? (#1048) | P0 = Andy; danh sách 7 tên trong 1 lượt (P1 v0.3) = lai, **bỏ**; kiểu James đúng nghĩa = **1 lớp / lượt**; định nghĩa lấy từ Class Card (ý Andy, FID-016) — slide không có |
| 10 | SAM 3 có nên test? đầu vào GPT / Qwen ảnh hưởng SAM 3? (#1049) | Có: H20 đưa **cùng khung vào cùng SAM 3** với 3 nguồn gợi ý — box chuyên gia (trần) · GPT · Qwen đã lưu → tách lỗi "VLM chỉ sai" vs "SAM 3 vẽ kém" |
| 11 | SAM 3 nhận chữ? (#1050–#1053) | Có (V0: `config.json` có `text_config: clip_text_model`; FID-004 dòng 21 loại vì slide ghi "box prompt"). SAM 3 chữ chỉ **khớp vector chữ ↔ vùng ảnh đã học**, không hiểu như LLM, **không sinh tên**. Andy #1053: GPT đặt tên → SAM 3 chữ **vô nghĩa** (nhãn vẫn của GPT) → **bỏ nhánh này, không EXP-038, FID-004 giữ nguyên** |
| 12 | Nhiều vết trong ảnh, sao biết vết nào là deposit — phải huấn luyện? (#1052) | Đúng. Zero-shot chỉ biết nghĩa chung (EXP-035: 38 % lỗi ra 1 tên). Thêm hiểu biết bằng: định nghĩa (nhánh J+def) · ảnh mẫu anchors (EXP-034 top-1 0,70) · **train trên nhãn đã duyệt** (EXP-010 RF-DETR F1 0,64–0,66 vs zero-shot 0,07 / 0,09) = vòng Stage 1 → 2 của James. EXP-037 đo **nháp nào ít phải sửa**, không kỳ vọng GPT phân biệt đúng hết |
| 13 | GPT nào? "thấp hơn mà hiệu quả tương đương, chi phí thấp hơn 5 lần — đợt Auto_Label có thử" (#1056) | Đúng (V1, Auto_Label chỉ đọc — CLM-268 / CAL-EXP-055, Hydro cùng khung): **GPT-6.1 Sol** F1 77,7 vs **GPT-6 Astra** 81,7 (−4), mask 0,346 vs 0,366; hồ sơ ghi "giá chưa kiểm". Giá web bên thứ ba (V2, chưa xác nhận trang OpenAI): 6.1 Sol **$2 / $10** vs Astra **$10 / $50** mỗi 1 M token vào / ra (≈ 5×; 1 nguồn ghi Astra $5 / $25). Lần đó **hết credit** giữa chừng → chọn **gpt-6.1-sol**, chạy LineVue trước |

### 1b. Vì sao chọn từng nhánh prompt — mục đích đánh giá (đưa nguyên vào báo cáo)
| Nhánh | Vì sao chọn | Câu hỏi trả lời | Đánh giá bằng | Giả thuyết (V3, trước khi chạy) |
|---|---|---|---|---|
| **A-box** | Đúng ô 1 slide 3: "visual recognition" với prompt kiểu khách chưa biết lớp (cách nghĩ Andy #1020); thêm ngữ cảnh "chỉ xét sợi cáp" vì EXP-036 thiếu ngữ cảnh → Qwen khoanh bu-lông; **không ví dụ tên** vì EXP-018 / 036 tên lặp ví dụ | GPT có thấy lỗi trên cáp LineVue không, khoanh đúng chỗ không | L50: Andy xem + P / R cấp ảnh vs nhãn khách, so Qwen 4B EXP-036 / Qwen EXP-017 · H20: box F1 @ IoU 0,3 | GPT khoanh trên cáp, ít báo nhầm hơn Qwen (bước 0: 1 / 1 ảnh) |
| **A-point** | QĐ 35 (box + point mọi EXP); với Qwen point > box (EXP-017 / 004 / 008 / 011) nhưng box đúng > point đúng cho SAM 3 (EXP-003 / 025); **hỏi lượt riêng** (#1042) | GPT chỉ chỗ bằng point hay box tốt hơn cho SAM 3 | H20: điểm trong box gold + mask mIoU sau SAM 3 (box vs point) · L50: xem bằng mắt | box GPT đủ tốt → box ≥ point (khác Qwen) |
| **R** (lặp A-box) | Không có mốc lặp thì không tách được "khác do prompt" với "GPT tự dao động" (#1046) | GPT ổn định đến đâu khi hỏi lại y hệt | L50: cùng có / không lỗi, cùng tên, IoU box giữa 2 lần | có dao động (không đặt nhiệt độ được) |
| **J-box / J-point** | Đúng thiết kế James slide 1 "Define class — Type…", "Runs once per class": **1 lớp / lượt** (#1048); chỉ H20 vì LineVue không có danh sách lớp | Hỏi theo từng lớp có cho đúng lớp không | H20: F1 theo lớp, ma trận nhầm lớp, box trên khung không có lớp đó; so Qwen EXP-005 / 008 (cùng thiết kế 7 lớp / khung) | GPT trả box cho lớp vắng (như Qwen EXP-005: DELETE 106–133) |
| **Jd-box / Jd-point** | Andy #1040 / #1052: zero-shot cần **định nghĩa lớp** mới phân biệt deposit / welded…; định nghĩa nguyên văn chuyên gia (§2b) = tầng chữ của Class Card (FID-016) | Định nghĩa có giảm gán sai lớp không | H20: J vs Jd — % gán sai lớp, F1 theo lớp (KTC) | Jd giảm gán sai lớp, nhất là lớp dễ lẫn |
| Đối chứng H20 | Tách lỗi "VLM chỉ sai" vs "SAM 3 vẽ kém" (#1049) | SAM 3 đạt bao nhiêu khi được chỉ đúng; GPT / Qwen cách trần bao xa | mask mIoU: box chuyên gia (trần) · GPT · Qwen đã lưu | spaced / bent thấp ngay cả ở trần (EXP-003 0,28 / 0,36) |
**Không làm (đã phân tích, ghi lý do):** GPT trả box + point trong 1 câu (point thành tâm box — #1042) · SAM 3 chế độ chữ / GPT đặt tên → SAM 3 chữ (nhãn vẫn của GPT, SAM 3 không sinh tên — #1053) · danh sách 7 tên trong 1 lượt (lai, không đúng James — #1048) · 50 ảnh bàn giao (QĐ 65) · ảnh mẫu anchors (vòng sau).

**Vai trò chốt (khớp slide 1):** VLM (Qwen / GPT) = **đặt tên + chỉ chỗ** (box hoặc point) · SAM 3 = **chỉ vẽ mask** theo chỗ được chỉ → OBB · người = sửa trong CVAT · model riêng Stage 2 = học từ nhãn đã sửa.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
### 2a. Nhánh + prompt (box và point luôn **2 lượt riêng** — QĐ 35, #1042; thang toạ độ 0–1000; JSON; "không có → `[]`")
| Mã | Kiểu | Nội dung prompt (văn bản tiếng Anh chốt trong `config.yaml` trước khi chạy) | Ảnh |
|---|---|---|---|
| **A-box / A-point** | Andy — mở | Ngữ cảnh "ảnh kiểm tra cáp điện trên không, chỉ xét sợi cáp" → tìm mọi lỗi cần sửa, mỗi lỗi box (hoặc point) + tên tự đặt 1–3 chữ. Không nêu tên dataset, không ví dụ tên (tránh lặp ví dụ — EXP-018 / 036) | L50 + H20 |
| **R** | lặp | Đúng văn bản A-box, chạy lần 2 → mốc dao động của GPT | L50 |
| **J-box / J-point** | James — 1 lớp / lượt | Ngữ cảnh + "tìm mọi **<lớp>** trên sợi cáp" — 7 lượt / ảnh (bent strand · broken strand · crushed · deposit · long scratch · spaced strand · welded strand) | H20 |
| **Jd-box / Jd-point** | James + định nghĩa | J + câu định nghĩa chuyên gia của lớp đó (§2b, nguyên văn; nguồn không có câu phân biệt deposit vs dirt / contamination nên không thêm) | H20 |
J / Jd chỉ chạy trên H20 (LineVue không có danh sách lớp — tên Hydro là mượn; có gold để đo bằng số). Ảnh mẫu (anchors) để vòng sau.

**Nguyên văn prompt đã gửi** (V0, trường `prompt` trong `runs/LVL-EXP-037/gpt.jsonl`). Mỗi lượt = **1 ảnh + 1 đoạn chữ** (câu ngữ cảnh ghép trước câu yêu cầu); mọi ảnh trong cùng nhánh / lớp nhận **đúng một văn bản** (33 nhóm, mỗi nhóm 1 văn bản); không mô tả riêng từng ảnh; nhãn khách / nhãn chuyên gia **không** gửi GPT (chỉ dùng chấm). R = đúng văn bản A-box. J / Jd: ví dụ lớp `deposit`; 6 lớp còn lại thay tên lớp (và câu định nghĩa §2b).
Lưu ý (V3): "stranded conductor" là **loại cáp** (dây bện nhiều sợi), không phải tên lỗi, nhưng có thể mồi tên — 48 / 152 tên GPT ở A-box / A-point / R có chữ "strand"; chưa thử bỏ chữ này.

**A-box**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable that may need repair. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].

**A-point**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable that may need repair. For each defect give one point on the defect and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"point_2d": [x, y], "label": "<name>"}]. If there is no defect, output [].

**J-box**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one tight bounding box. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "deposit"}]. If there is no "deposit", output [].

**J-point**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one point on it. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"point_2d": [x, y], "label": "deposit"}]. If there is no "deposit", output [].

**Jd-box**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one tight bounding box. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "deposit"}]. If there is no "deposit", output []. Definition of "deposit": Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width.

**Jd-point**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one point on it. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"point_2d": [x, y], "label": "deposit"}]. If there is no "deposit", output []. Definition of "deposit": Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width.

### 2b. Định nghĩa cho Jd (nháp — **Andy duyệt trước khi chạy**)
Nguồn: định nghĩa chuyên gia của dataset Hydro (bài báo CableInspect-AD, hướng dẫn gán nhãn Table S1), do Andy tóm tắt trong `CAL-RPT-022 v1.1` §3 bảng "Class | Grades | Expert definition" (`D:\Auto_Label\docs\deliverables\CAL-RPT-022_20261009_DATASET_SPEC_AND_EDA_v1.1.docx`, sha256 `ea6bbfd1b2c9fea2`, chỉ đọc — V1). Thẻ [LVL-DS-001](../../docs/records/datasets/LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md) không có định nghĩa. Ngưỡng tính theo **bề rộng một sợi** (bài báo không cho kích thước mm). Chép **nguyên câu tiếng Anh**, không thêm thuật ngữ; phân biệt deposit với "dirt / contamination" **không có trong nguồn** → không đưa vào prompt (chỉ ghi nhận GPT tự gọi tên gì).
| Lớp | Câu đưa vào prompt Jd (nguyên văn nguồn) |
|---|---|
| spaced strand | Strands separated. Light: gap opens but the inner layer is not visible. Important: the next inner layer of strands is visible. |
| deposit | Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width. |
| broken strand | Partial: strand deformed but still continuous. Complete: fully broken but still in place. Extracted: broken and sticking out of the cable. |
| long scratch | Elongated abrasion along the strands. Light: scratch narrower than 1/3 of a strand width. Important: wider than 1/3. |
| crushed | Strands flattened / dented. Light: dented area smaller than one strand width. Important: larger. |
| welded strand | Strands fused (arc / heat). Superficial: strands still individually recognisable. Partial: strands stuck together. Deep: a strand is fully cut by the weld. |
| bent strand | Strand bent out of its lay. Light: deformation smaller than one strand width. Important: larger. |
Lưu ý khi chấm (cùng nguồn): spaced strand — box chuyên gia chỉ đánh **đoạn nặng nhất**, mask đánh **cả khe** (box phủ mask trung vị 73 %) → box GPT ôm cả khe có thể bị chấm thấp oan; báo riêng lớp này.

### 2c. Luồng
GPT lượt box → SAM 3 **box → mask**; lượt point → SAM 3 **point → mask** (`Sam3TrackerModel`, luật chọn mask FID-004 hiện hành) → box + point + OBB suy từ mask (QĐ 35: ghi `box_source` / `point_source`). Đối chứng trên H20, **cùng SAM 3, cùng khung**: box chuyên gia → SAM 3 (trần, EXP-003 tầng a) · Qwen 2B / 4B box (EXP-005) và point (EXP-008) đã lưu → SAM 3. Task CVAT: L50 (A-box, A-point) để Andy xem / sửa.

### 2d. Tiêu chí
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 chạy được | mọi lượt có trả lời; số JSON hỏng; lỗi API | ghi số | lượt |
| C1 xem bằng mắt (L50) | Andy xem lưới hình + CVAT | Andy nhận xét | ảnh |
| C2 cấp ảnh (L50) | P / R theo nhãn khách: A-box, A-point; so Qwen 4B EXP-036 trên 20 ảnh chung (P 0,50 · R 1,00) và Qwen EXP-017 trên 50 | mô tả + KTC | ảnh |
| C3 ổn định (L50) | A-box vs R: cùng có / không lỗi · cùng tên chính · IoU box ghép | mô tả | ảnh |
| C4 box vs point → SAM 3 (H20) | box F1 @ IoU 0,3 · điểm trong box gold · **mask mIoU** · OBB IoU: GPT-box / GPT-point vs trần chuyên gia vs Qwen | mô tả + KTC bootstrap theo lỗi | lỗi |
| C5 định nghĩa lớp (H20) | J vs Jd: F1 theo lớp · **% box gán sai lớp** (ma trận nhầm) · box trên khung không có lớp đó | mô tả + KTC | lỗi / lượt |
| C6 tín hiệu box sai (H20, phụ) | 4 tín hiệu (tỷ lệ box / khung · mask ∩ mask cáp / mask cáp · box–point lệch · `iou_score`) dự báo mask IoU gold < 0,3: AUROC từng tín hiệu | mô tả — không đặt ngưỡng (FID-004) | mask |
**Trả lời Q3 "cần định nghĩa lớp"** nếu: Jd giảm rõ % gán sai lớp so với J (KTC không chứa 0) **và** khác biệt giữa prompt lớn hơn dao động lặp R. Ngược lại ghi đúng như số ra.

### 2e. Số lượt + chi phí + khoá
L50: A-box 50 + A-point 50 + R 50 = **150** · H20: A-box 20 + A-point 20 + J (7 × 20 × 2) 280 + Jd (7 × 20 × 2) 280 = **600** → **750 lượt GPT**. SAM 3 + Qwen đối chứng chạy trên máy (miễn phí). Bước 0: `models.list` (miễn phí) + 1 ảnh → số token thật → **báo Andy ước chi phí 750 lượt** trước khi chạy; Andy có thể cắt (ví dụ Jd-point). Lần GPT trước dừng giữa chừng vì **hết credit** (RPT-002: 234 / 194 khung) → bước 0 bắt buộc. Khoá: script đọc `docs/.env`, không in, không ghi log; Claude không mở `.env` (gitignore — V0). Model: chọn model GPT có nhìn ảnh mới nhất tài khoản dùng được (từ `models.list`), ghi vào config + RUN_INFO trước khi chạy; nhiệt độ 0 nếu model cho phép.

### 2f. Báo cáo (Andy #1056 / #1057 — bắt buộc đủ)
Word `report_vX.Y.docx` (tiếng Việt) + bản tiếng Anh cho James, gồm: (1) bối cảnh + đề bài slide 3 ô 1 · (2) **toàn bộ phân tích trước khi chốt phương án** (§1 bảng 13 trao đổi + bằng chứng EXP cũ) · (3) **vì sao chọn từng nhánh prompt, mục đích đánh giá, giả thuyết** (§1b) · (4) nguyên văn mọi prompt + định nghĩa lớp + model / chi phí · (5) kết quả: bảng số + **hình** (lưới ảnh L50 box GPT + mask SAM 3 + tên; so Qwen 4B cùng ảnh; H20 theo nhánh; trần SAM 3) · (6) phân tích từng câu hỏi Q1–Q3, giả thuyết đúng / sai · (7) kết luận + hạn chế + việc tiếp. Folder gửi James (sau khi Andy duyệt gửi): README_EN · report EN · `prompts.yaml` · `code/exp037.py` (không khoá) · `results/` · `figs/`.

## 3. Cách chạy
`exp037.py --step models` · `--step check` (1 ảnh, in số token) → Andy ok → `exp037.py --step gpt` (750 lượt, 4 luồng, ghi dần `gpt.jsonl`, đứt chạy tiếp) → `analyze037.py --step sam` (GPU) → `--step summary` → `--step figs` (`fig037.py`) → `--step cvat` → `make_report.py --ver v1.2 [--lang en]`. Script dừng nếu có ảnh `test` / `hold` / bàn giao.

## 4. Kết quả
**Bước 0 (V0, 2026-10-19, `runs/LVL-EXP-037/check.json`, log `stdout_20261019T173747Z.log`):** `docs/.env` có 1 biến `API Key` → `models.list` trả danh sách model OpenAI (khoá hợp lệ) · chọn **`gpt-6.1-sol`** (mới nhất; F1 cao nhất Hydro RPT-002) — không nhận `temperature` (để mặc định) · 1 ảnh L50 (anomaly `…f00076893_001160`), A-box: **9,0 s · 2.580 token vào · 207 token ra** · trả 1 box `[481,892,511,1000]` "Strand abrasion" — Claude xem (V3): box nhỏ, nằm **trên sợi cáp** đúng chỗ có vết xước mảnh (khác Qwen 4B EXP-036: box cả cáp / bu-lông). Ước 750 lượt ≈ **1,9 triệu token vào + ~0,16 triệu token ra** — chờ Andy đối chiếu bảng giá + số dư rồi duyệt.

**Chạy đủ (V0):** `exp037.py --step gpt` (log `stdout_20261019T174523Z.log`) **750 / 750 lượt, 0 lỗi, 0 câu không đọc được** · `gpt-6.1-sol` · **1.927.050 token vào + 125.170 token ra** (≈ 3,9 + 1,3 = **~5 USD** theo giá V2 $2 / $10) · trung vị **6,8 s / lượt** (4 luồng song song, ~25 phút) · SAM 3 (`analyze037.py --step sam`) 700 bản ghi + 20 trần · task CVAT **31** `linevue-exp037-gpt` (50 ảnh, 164 shape: `gpt_box`, `gpt_point`, `mask_tu_box`, `mask_tu_point`, thuộc tính `ten_gpt`).

### 4.1 LineVue 50 ảnh (Q1, C1–C3) — cấp ảnh theo nhãn khách
| Nhánh | TP | FP | FN | TN | P | R (KTC 95 %) | FPR (KTC 95 %) | box / ảnh có báo |
|---|---|---|---|---|---|---|---|---|
| GPT A-box | 16 | 7 | 9 | 18 | 0,70 | 0,64 (0,45–0,80) | 0,28 (0,14–0,48) | 1,7 |
| GPT A-point | 17 | 8 | 8 | 17 | 0,68 | 0,68 (0,48–0,83) | 0,32 (0,17–0,52) | 1,7 |
| GPT R (lặp A-box) | 17 | 8 | 8 | 17 | 0,68 | 0,68 (0,48–0,83) | 0,32 (0,17–0,52) | 1,6 |
| **20 ảnh chung EXP-036:** Qwen3-VL-4B box (prompt mở) | 10 | 10 | 0 | 0 | 0,50 | 1,00 | **1,00** | — |
| cùng 20 ảnh: GPT A-box | 7 | 4 | 3 | 6 | 0,64 | 0,70 | **0,40** | — |
| Mốc EXP-017 (train_dev 296, khác mẫu): Qwen 2B point / 2B box / 4B box | — | — | — | — | 0,67 / — / — | 0,61 / — / — | 0,33 / **0,99** / 0,73 | — |
- **Ổn định (C3, A-box vs R):** cùng có / không lỗi **46 / 50** ảnh · IoU box tốt nhất trung bình **0,80** (22 ảnh cả hai lần có box) · **tên** trùng (Jaccard) chỉ **0,46** → chỗ khoanh khá ổn, tên đổi giữa hai lần hỏi y hệt.
- **Tên GPT (A-box):** ảnh lỗi — surface abrasion 12 · surface scratch 4 · longitudinal scratches 2 · strand abrasion 2 · surface gouge 2 · foreign material 1; ảnh tốt — surface gouge 4 · strand damage 3 · surface gouges 3 · strand gouging 3 · corrosion 1 → **cùng một nhóm từ cho cả hai nhãn**, không dùng để phân biệt.
- **Mask SAM 3 từ box GPT:** diện tích trung vị **0,15 % khung** (Qwen 4B EXP-036: 5,6 %) → vùng nhỏ trên cáp, không tô cả sợi (trừ vài box GPT tự ôm cả đoạn cáp — ảnh 10, 14, 20 Hình 1).
- **Xem bằng mắt (V3, Claude — LineVue không có vị trí chuẩn):** mọi box GPT nằm **trên sợi cáp**, không còn khoanh bu-lông / thanh đỡ như Qwen; phần lớn là vết xước / mòn mảnh dọc sợi; 3 / 25 ảnh lỗi GPT ôm gần cả đoạn cáp nhìn thấy. **Point GPT → SAM 3 tô cả sợi cáp** (Hình 3, cột phải) — đúng hiện tượng Qwen point (EXP-008) → lỗi nằm ở **point trên cáp**, không ở model chỉ.

![Hình 1 — GPT A-box trên 25 ảnh LineVue nhãn khách anomaly (vàng = box GPT, tím = mask SAM 3)](figs/l50_box_anomaly.jpg)
![Hình 2 — GPT A-box trên 25 ảnh LineVue nhãn khách good](figs/l50_box_good.jpg)
![Hình 1b — lặp lại cùng prompt A-box, 25 ảnh anomaly: vàng = lần 1, xanh = lần 2 (R); khung đỏ = đổi kết luận có / không lỗi (số thứ tự theo tên ảnh, khác Hình 1)](figs/l50_repeat_anomaly.jpg)
![Hình 1c — lặp lại cùng prompt A-box, 25 ảnh good (khung đỏ = đổi kết luận)](figs/l50_repeat_good.jpg)
![Hình 2b — GPT A-point trên 25 ảnh anomaly (vòng vàng = point GPT, tím = mask SAM 3 — thường tô cả sợi cáp)](figs/l50_point_anomaly.jpg)
![Hình 2c — GPT A-point trên 25 ảnh good](figs/l50_point_good.jpg)
![Hình 3 — cùng ảnh: Qwen 4B (EXP-036) · GPT box · GPT point, mỗi cái qua SAM 3](figs/l50_gpt_vs_qwen.jpg)
![Hình 4 — LineVue cấp ảnh: R / FPR / P theo nhánh, so Qwen 4B trên 20 ảnh chung](figs/l50_image_level.png)

### 4.2 Hydro DEV20 (Q2, Q3, C4–C5) — 20 khung, 20 lỗi chuyên gia (8 có mask), 5 khung sạch
| Nguồn → SAM 3 | Kiểu hỏi | Box P | Box R | **Box F1 @ IoU 0,3** | Mask mIoU (8 lỗi có mask) | Điểm trong box gold | Gán sai lớp |
|---|---|---|---|---|---|---|---|
| **Trần: box chuyên gia** | — | — | — | — | **0,483** | — | — |
| **GPT A-box** | mở, không lớp | **0,92** | 0,55 | **0,69** | **0,425** | — | — |
| GPT A-point | mở, không lớp | 0,35 | 0,30 | 0,32 | 0,137 | 13 / 17 | — |
| GPT J-box | 1 lớp / lượt | 0,13 | 0,55 | 0,20 | 0,431 | — | 32 / 88 (0,36) |
| GPT J-point | 1 lớp / lượt | 0,05 | 0,30 | 0,09 | 0,163 | 18 / 112 | 21 / 112 (0,19) |
| GPT Jd-box | + định nghĩa | 0,12 | 0,65 | 0,20 | 0,433 | — | 34 / 111 (0,31) |
| GPT Jd-point | + định nghĩa | 0,05 | 0,35 | 0,09 | 0,153 | 16 / 137 | 20 / 137 (0,15) |
| Qwen 2B box (EXP-005, 7 lớp / khung) | 1 lớp / lượt | 0,04 | 0,25 | 0,06 | 0,311 | — | 23 / 143 |
| Qwen 4B box (EXP-005) | 1 lớp / lượt | 0,04 | 0,25 | 0,08 | 0,220 | — | 23 / 114 |
| Qwen 2B point (EXP-008) | 1 lớp / lượt | 0,03 | 0,15 | 0,05 | 0,087 | 12 / 110 | 29 / 110 |
| Qwen 4B point (EXP-008) | 1 lớp / lượt | 0,04 | 0,30 | 0,07 | 0,100 | 14 / 164 | 25 / 164 |
- A-box: **0 / 5** khung sạch bị báo lỗi; tên tự do (strand damage, surface corrosion, broken strand…) không khớp tên lớp chuyên gia.
- **Lớp vắng (J / Jd):** GPT vẫn trả vùng cho lớp được hỏi ở **61 / 121** lượt J-box, **69 / 121** Jd-box, 68 / 121 J-point, 70 / 121 Jd-point (lượt hỏi một lớp không có trong khung).
- **Cùng một vùng, nhiều lớp:** J-box 52 vùng (gom box IoU ≥ 0,5) — **19** vùng bị gán ≥ 2 lớp, trung bình 1,7 lớp / vùng, tối đa 6; Jd-box 68 vùng — 21 vùng, tối đa 7 (Hình 5: vết deposit bị gọi bent / broken / crushed / deposit / welded).
- Theo lớp (J-box TP / FP / FN): deposit 4 / 9 / 3 · long scratch 4 / 12 / 1 · welded 2 / 17 / 0 · crushed 1 / 9 / 1 · spaced 0 / 11 / 4 · bent 0 / 10 / 0 · broken 0 / 9 / 0. Jd đổi spaced 0 → 2 TP, còn lại gần như cũ.
- Mask từng lỗi (8): trần 0,77 · 0,08 · 0,34 · 0,68 · 0,73 · 0,85 · 0,21 · 0,20 — GPT A-box 0,74 · 0,08 · 0 · 0,67 · 0,74 · 0,85 · 0 · 0,33 → khi GPT khoanh trúng, mask **bằng trần**; 2 lỗi GPT không khoanh → 0.

![Hình 5 — Hydro: xanh lá = box chuyên gia · đỏ = GPT · tím = mask SAM 3; cột A mở · J 1 lớp / lượt · Jd + định nghĩa](figs/h20_examples.jpg)
![Hình 6 — Hydro: box F1 và mask mIoU theo nguồn (cam = trần SAM 3)](figs/h20_metrics.png)

### 4.3 Giả thuyết §1b — đúng / sai
| Nhánh | Giả thuyết trước khi chạy | Kết quả |
|---|---|---|
| A-box | GPT khoanh trên cáp, ít báo nhầm hơn Qwen | **Đúng** — mọi box trên cáp; FPR 0,40 vs Qwen 4B 1,00 (20 ảnh chung). Nhưng ngang Qwen 2B **point** EXP-017 ở cấp ảnh (FPR 0,28 vs 0,33, khác mẫu) |
| A-point | box GPT đủ tốt → box ≥ point | **Đúng, rõ:** box F1 0,69 vs point 0,32; mask 0,425 vs 0,137 |
| R | có dao động | **Đúng một phần:** có / không lỗi ổn (46 / 50), vị trí ổn (IoU 0,80), **tên dao động** (Jaccard 0,46) |
| J | GPT trả box cho lớp vắng | **Đúng:** 50 % lượt lớp vắng có box; cùng vùng gán nhiều lớp |
| Jd | định nghĩa giảm gán sai lớp | **Sai / không chứng minh được:** 0,31 vs 0,36 (n nhỏ, không KTC — 8–34 box), lớp vắng không giảm (69 vs 61 / 121) |
| Trần | spaced / bent thấp cả ở trần | **Đúng** cho 2 lỗi mask 0,08 / 0,20–0,21 (cùng thấp ở GPT) |

### 4.4 Khác kế hoạch
- **C6 tín hiệu box sai: chưa làm** — Hydro không có mask sợi cáp (S0 chỉ cho LineVue) và chỉ 8 lỗi có mask → AUROC vô nghĩa; để khi có gold vị trí LineVue.
- **KTC bootstrap cho H20 chưa tính** — 20 khung / 20 lỗi / 8 mask, mọi số H20 là **mô tả**; chênh lệch nhỏ (vd Jd vs J) không kết luận.
- Model **không nhận `temperature`** → để mặc định (vì vậy có nhánh R).

## 5. Kết luận
**ĐẠT một phần** (theo §2d; không có ngưỡng đạt / không đạt cứng — C1 chờ Andy xem CVAT task 31).
1. **Q1 (slide 3 ô 1 — "visual recognition" trên LineVue):** GPT-6.1 Sol **nhìn được vết trên cáp LineVue** — khoanh trên sợi cáp, không còn khoanh bu-lông như Qwen 4B; nhưng ở cấp ảnh vẫn chỉ bắt 64 % ảnh lỗi và báo nhầm 28 % ảnh tốt (theo nhãn khách, có thể chính nhãn khách lẫn — RPT-017). Tên GPT không phân biệt ảnh lỗi / tốt.
2. **Q2 (box hay point cho SAM 3):** với GPT **box thắng rõ** (Hydro F1 0,69 vs 0,32; mask 0,425 vs 0,137). Box GPT đưa SAM 3 tới **gần trần** (0,425 vs 0,483). Point trên cáp làm SAM 3 tô cả sợi — **ở cả GPT lẫn Qwen** → bỏ point làm gợi ý SAM 3 cho cáp, dùng box. Đây là đường "Box prompt → mask → OBB" đúng slide 1 ô 4.
3. **Q3 (prompt → annotation; cần định nghĩa lớp?):** đổi prompt **đổi mạnh** annotation: hỏi mở + box F1 0,69, hỏi **1 lớp / lượt** (kiểu James) chỉ 0,20 vì GPT **trả lời "có" cho mọi lớp được hỏi** (50 % lượt lớp vắng, 1 vùng mang 2–7 lớp). **Định nghĩa chữ không sửa được** điều này. → Zero-shot **không phân lớp được**; câu "cần định nghĩa lớp" **chưa được chứng minh bằng chữ** — cái cần là ảnh mẫu + train (EXP-034, EXP-010).
4. So **Qwen cùng thiết kế 1 lớp / lượt** (EXP-005 / 008): GPT gấp ~3 lần F1 (0,20 vs 0,06–0,08) nhưng vẫn quá nhiều nháp sai để dùng làm nháp theo lớp.

## 6. Đánh giá, bài học
- **Thứ tự Andy đúng** (#1020): **bước 1 tìm vùng (không lớp, box) → SAM 3 mask → bước 2 phân lớp** bằng ảnh mẫu / Class Card / người duyệt / model train. Hỏi theo lớp ngay từ đầu (slide 1 ô 1–3 hiểu theo nghĩa 1 lớp / lượt) tạo nhiều nháp sai — GPT gật đầu với lớp được hỏi.
- **Gợi ý cho pipeline:** nguồn nháp Stage 1 = **GPT A-box → SAM 3** (vùng) + gán lớp sau (anchors EXP-034 / người); Qwen tại chỗ không đạt mức này (chênh F1 0,69 vs ≤ 0,08 trên Hydro, chỉ GPT A-box là không lớp — so công bằng cần Qwen A-box trên H20: chưa làm).
- **Chi phí:** 750 lượt ~5 USD (V2); một ảnh A-box ~2.600 token vào ≈ 0,005–0,006 USD → 2.230 ảnh LineVue ≈ 13 USD / lượt hỏi (V2, chưa xác nhận giá).
- **Hạn chế:** LineVue chỉ có nhãn cấp ảnh (vị trí chỉ xem bằng mắt — V3) · H20 nhỏ (20 lỗi / 8 mask, không KTC) · 1 model GPT, 1 lần đặt câu · giá V2 · nhãn khách LineVue có thể lẫn (RPT-017).
- **Việc tiếp (đề xuất, chờ Andy):** (1) Andy xem CVAT task 31 (C1) · (2) EXP: **Qwen A-box (hỏi mở) trên H20** để so công bằng với GPT A-box · (3) **GPT A-box → SAM 3 → gán lớp bằng anchors (FID-015)** trên H20 · (4) gold vị trí LineVue (FID-014) để đo LineVue bằng số · (5) gửi James folder EN sau khi Andy duyệt.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.3 | 2026-10-19 | §2a nguyên văn đủ 6 prompt (1 ảnh + 1 đoạn chữ / lượt; ghi chú "stranded" 48 / 152) — Andy #1060–#1063 |
| v1.2 | 2026-10-19 | **DONE** — chạy 750 lượt GPT (0 lỗi, ~5 USD V2) + SAM 3 + chấm L50 / H20 + 6 hình + CVAT task 31; §0 / §4 (4.1–4.4) / §5 / §6; sửa §1 bảng liền mạch, §2a Jd khớp §2b (Andy #1058 "approve và chạy", "chạy xong viết báo cáo") |
| v1.1 | 2026-10-19 | Andy #1056 / #1057: §1 thêm dòng 13 (chọn gpt-6.1-sol theo CLM-268 + giá) · **§1b lý do từng nhánh prompt + mục đích + giả thuyết + phần không làm** · §2f nội dung báo cáo bắt buộc + folder James · §4 bước 0 |
| v1.0 | 2026-10-19 | **APPROVED** — Andy #1055 "ok": kế hoạch + định nghĩa §2b + bước 0 |
| v0.4 | 2026-10-19 | Andy #1054 "ok viết lại, cập nhật toàn bộ trao đổi": §1 bảng 12 trao đổi #1036–#1054 · nhánh A (Andy, mở) + R + J (James, 1 lớp / lượt) + Jd (J + định nghĩa); bỏ P1 / P2 v0.3 · box + point 2 lượt mọi nhánh (QĐ 35) · bỏ SAM 3 chế độ chữ (#1053, FID-004 giữ) · đối chứng trần SAM 3 + Qwen đã lưu trên H20 · C6 tín hiệu box sai (phụ) · 750 lượt |
| v0.3 | 2026-10-19 | Andy #1042: box và point 2 lượt riêng; 330 lượt |
| v0.2 | 2026-10-19 | Andy #1040: thử cả box và point · 3 mức prompt P0 / P1 / P2 + lặp R · thêm H20 Hydro |
| v0.1 | 2026-10-19 | Kế hoạch DRAFT — Andy #1036–#1038 ("thử theo yêu cầu James", "50 trước") |
