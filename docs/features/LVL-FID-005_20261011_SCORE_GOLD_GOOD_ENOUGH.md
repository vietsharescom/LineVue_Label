# LVL-FID-005 — Chấm nháp trên gold + quyết "Good enough?" (slide 1 ô 5)
ID: LVL-FID-005 | Version: v2.0 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-CS-003, SRS-CS-004, SRS-CS-008, SRS-CS-009, SRS-CS-010 (SL1-2, SL1-5, SL1-Y, SL1-N, SL1-b) · ADD-05 (chờ Andy) · dùng lại LVL-FID-001 §3.4 · quyết định 19
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/score.py` (đã có, FID-001) + `src/lvl/score_mask.py`, `src/lvl/decide.py` (mới) | Cross-check: LVL-CONS-007 (Pilot), LVL-CONS-008 (GPT)

## 1. Mục tiêu
Chấm **nháp VLM + SAM 3 của từng lớp trên gold set** (*"Score the drafts on the gold set"*), rồi ghi **quyết định của người** YES / NO cho lớp đó:
- **YES:** vào Stage 1 với nháp, người kiểm và sửa.
- **NO:** người gán từ đầu trong CVAT.

Cùng bộ chấm dùng cho **mọi model, bây giờ và sau này** (SL1-b), kể cả model Stage 2 (*"Kept if better on the gold set"*).

**"Good enough?" luôn chấm và quyết RIÊNG TỪNG LỚP, không gộp lớp** (*"Runs once per class"*). Số gộp nhiều lớp chỉ để tham khảo.

Ba việc **tách riêng**:
1. **Chấm** = tính số theo phương pháp cố định.
2. **Hỗ trợ quyết định** = trình số, độ bất định, cảnh báo.
3. **Quyết định** = người chọn YES / NO. Phần mềm chỉ ghi và kiểm hợp lệ.

## 2. Phạm vi
**Làm:**
- Chấm box / điểm (FID-001) và mask (mới).
- So "SAM 3 giúp hay hại".
- Bảng nháp sai lớp.
- OBB (chính thức từ v1.1, quyết định 25).
- Tệp chấm tái lập được.
- Tệp quyết định.
- So 2 model trên cùng gold.

**Không làm:**
- **Tự quyết YES / NO**, hay đặt bất kỳ ngưỡng số nào. Ngưỡng là OPN-04; lời Andy: *"Đề bài mới của James không yêu cầu ngưỡng good-enough … phụ thuộc số đo thật"*.
- Gán gold (FID-003).
- Chạy SAM 3 (FID-004).
- Luật "model tốt hơn" (FID-007).

**Phụ thuộc:** FID-002 v0.5 (`class_id`, `definition_version`, sổ sự kiện, đơn vị lùi). FID-007 phải dùng §3.1 và §3.3.

## 3. Cách làm
### 3.1 Bảo vệ gold (SL1-2 *"never trained on"*, SL1-b)
- Gold **không** dùng để train. Gold cũng **không** dùng để **chọn** prompt, ngưỡng điểm, cấu hình hay checkpoint. Mọi lựa chọn làm trên **tập phát triển (dev)** tách khỏi gold, và tệp chấm ghi rõ tập nào đã dùng để chọn (LVL-CONS-008 P0-1).
- **Số chính để quyết** = F1 tại **ngưỡng đã định trước** (chọn trên dev; model không có điểm tin cậy thì một điểm F1). Đường quét ngưỡng trên gold chỉ báo kèm để phân tích. *(Riêng EXP-001 trên Hydro vẫn giữ ngưỡng tốt nhất + số chọn chéo để so số Auto_Label, theo Andy #70.)*
- Tách gold thành "tập quyết định" và "tập xác nhận độc lập" = **ADD-05** (SRS §4, Andy chọn). FID-005 hỗ trợ cả hai cách bằng trường `gold_role` trong tệp chấm.
- Chống rò gold vào train ở mức FID-005: **hash nội dung ảnh** của gold và **đơn vị độc lập** của gold được xuất thành danh sách. FID-007 bắt buộc kiểm giao nhau (trùng nội dung khác tên, đơn vị bị chia giữa gold và train) trước khi train.

### 3.2 Chấm mask
| Ca | Quy tắc |
|---|---|
| Ghép | Hungarian 1-1 theo **mask IoU**, như FID-001: chỉ cặp IoU ≥ 0,3 (gồm đúng bằng 0,3) được tính, ưu tiên số cặp hợp lệ, rồi tổng IoU. Cặp dưới ngưỡng không bao giờ chặn cặp hợp lệ |
| Nhiều dự đoán phủ 1 gold | 1 dự đoán ghép; dự đoán còn lại = **FP** |
| 1 dự đoán phủ nhiều gold | Ghép tối đa 1 gold; gold còn lại = **FN** |
| Gold không có dự đoán ghép được | **FN**; mask IoU đầu–cuối của vật đó = 0 |
| Dự đoán không ghép được (kể cả ảnh không có gold) | **FP** |
| Ảnh không gold, không dự đoán | Không tính TP / FP / FN; tính vào mẫu số mức ảnh (đúng âm) |
| **Mask dự đoán rỗng** | **Đầu ra lỗi**: không bỏ qua lặng lẽ; đếm `invalid_pred`; tính như **không có dự đoán** (gold đó vẫn FN) |
| **Mask gold rỗng** | **Nhãn không hợp lệ** → chấm dừng, báo lỗi dữ liệu (FID-003 phải sửa) |
| Mask nhiều mảnh | = 1 vật (một mask) |
| Kích thước mask ≠ ảnh | Lỗi |
| **Nháp chỉ có box** (SAM 3 chưa chạy) | Vẫn chấm **box / điểm** (FID-001); phần mask ghi "chưa có — SAM 3 chưa chạy", không để trống, không chặn (LVL-CONS-009) |

**Số báo:**
- P / R / F1 mask.
- Mask IoU trung vị của cặp trúng.
- **Mask IoU đầu–cuối** = (1 / N_gold) · Σ qᵢ, với qᵢ là mask IoU của dự đoán ghép với vật gold i (0 nếu bỏ sót). Số này **không phạt dự đoán thừa**, nên luôn báo kèm P / R / F1.
- **Mask là phép đo chính** cho "good enough" (nháp = VLM + SAM 3), box là phụ. Đây là V3, Andy xác nhận (Q2).

### 3.3 Độ bất định
- Bootstrap 2.000 lần theo **đơn vị độc lập** (FID-002; đơn vị lùi = "số tạm", quyết định 19). **Tính lại F1 trong mỗi lần lấy mẫu.**
- So 2 model: **bootstrap ghép cặp**, mỗi lần lấy mẫu giữ nguyên cặp kết quả của 2 model trên cùng đơn vị, rồi tính KTC 95% của **hiệu**.
- Luôn báo riêng **số đơn vị, số ảnh có vật, số vật gold, số dự đoán, số đầu ra lỗi**.
- **< 5 đơn vị** (Andy #70): chỉ mô tả + cảnh báo. **≥ 5** là điều kiện tối thiểu để báo kết luận, **không** có nghĩa là KTC đủ hẹp.

### 3.4 SAM 3 giúp hay hại? (3 câu hỏi tách riêng)
| Câu hỏi | Phép đo |
|---|---|
| VLM tìm đúng vật đến đâu? | Box VLM gốc so với box gold |
| Mask SAM 3 chính xác đến đâu? | Mask SAM 3 so với mask gold (§3.2) |
| Bước SAM 3 có cải thiện box đầu ra không? | **Box suy từ mask SAM 3** so với **box VLM gốc**, cả hai so với **cùng box gold, cùng ảnh, cùng luật ghép, cùng IoU**; ghép **độc lập** từng nhánh; ΔF1 + KTC 95% bootstrap ghép cặp (tính lại mỗi lần) |

- Box từ mask = hình chữ nhật thẳng bao các pixel foreground, cắt theo ảnh. Mask rỗng / không đổi được → đếm lỗi của nhánh SAM 3.
- **Giới hạn diễn giải:** SAM 3 chỉ được gọi trên box của VLM. Phép đo này cho biết SAM 3 tinh chỉnh **ứng viên của VLM**, không chứng minh SAM 3 tìm được vật mà VLM bỏ sót.
- Không trừ mask IoU cho box IoU, vì là hai thước đo khác nhau (LVL-CONS-007 E).

### 3.5 Bảng nháp sai lớp A × B (chẩn đoán, không thay F1 từng lớp)
- **Hàng** = lớp của prompt (nháp), **cột** = lớp của gold (≠ hàng).
- Ô (A, B) = số **đơn vị độc lập** có ít nhất một nháp của prompt A ghép được (IoU ≥ 0,3) với gold B. Kèm số cặp. Gold B chỉ đếm 1 lần cho mỗi hàng.
- Đây là lỗi định vị / nhầm lớp **theo phép ghép hình học**. Bảng **không kết luận** nguyên nhân (prompt, vật khó phân biệt, box lệch, định nghĩa nhãn); chỉ chỉ ra chỗ cần điều tra.

### 3.6 OBB (chính thức — quyết định 25, v1.1)
OBB là đầu ra **bắt buộc** (Andy #117): báo **cùng** mask và box ở mỗi lần chấm.
- OBB dự đoán và OBB gold đều tính từ **mask** (dự đoán / gold) bằng cùng `geometry.py` + `geometry_version` (FID-004 §3.3) → so cùng thước.
- **Số chính của OBB:** IoU xoay (giao đa giác / hợp đa giác), ghép 1–1 cùng luật §3.2, F1 theo lớp ở cùng ngưỡng IoU chính; KTC bootstrap theo đơn vị độc lập như mask.
- **Góc:** sai lệch tính **mod 180°**, chỉ trên cặp trúng **không** có `angle_unstable` / `obb_multi_part`; sai lệch tâm theo pixel và theo % cạnh dài. Ghi rõ không gồm vật bị bỏ sót.
- **Vai trò trong "good enough":** người quyết thấy số OBB cùng mask / box và có thể dựa vào (ghi trong `basis`); **ngưỡng không đặt trước** (OPN-04).
- Hydro: đối chiếu thêm với 260 box xoay chuyên gia (LVL-DS-001) → kiểm quy ước góc, báo riêng.
### 3.7 Quyết định
```
decide.record(project_id, class_id, definition_version, YES|NO, người, lý do, basis, evaluation_id)
```
- `basis` = **ghi chú tự do bắt buộc** + **cấu trúc tuỳ chọn** `{primary_metric, value, ci95}` khi người dùng có số cụ thể. **Không bắt buộc là một ngưỡng số** (LVL-CONS-008, 009).
- FID-005 **không tự quản trạng thái**: chỉ gọi hàm chuyển trạng thái của FID-002.
- Kiểm trước khi ghi:
  - `evaluation_id` phải đúng lớp, đúng `definition_version`, đúng `gold_role = decision`.
  - Gold hash phải khớp.
  - Đơn vị lùi (quyết định 19) thì cần sự kiện `UNIT_FALLBACK_ACCEPTED`.
- Ghi vào **sổ sự kiện FID-002**, kèm định danh quyết định và thời điểm.
- **Quyết định lại = sự kiện mới** kèm lý do thay đổi, không ghi đè.
- Quyết định và tệp chấm **lưu riêng, liên kết bằng `evaluation_id`**.

### 3.8 Tệp chấm (tái lập được)
- Đường dẫn: `projects/<project_id>/scores/<class_id>/<evaluation_id>.json`. Chỉ dùng ID an toàn, không dùng tên hiển thị. **Không ghi đè**: mỗi lượt có `evaluation_id` duy nhất.
- **Nhận diện:** `project_id`, `class_id`, `definition_version`, `gold_role`.
- **Hash:**
  - `dataset_manifest_hash` (danh sách ảnh).
  - `annotation_hash` (**nội dung** nhãn / mask gold).
  - `class_definition_hash`.
  - `evaluation_config_hash` (ngưỡng, luật ghép, IoU, phiên bản bộ chấm).
- **Model:** id, revision / checkpoint, loại, phiên bản adapter.
- **Cấu hình:** prompt đã dùng, tập dùng để chọn ngưỡng / prompt.
- **Số:** box / điểm, mask, so sánh (A / B, hiệu, KTC, phương pháp bootstrap), số đơn vị / ảnh / vật / dự đoán / đầu ra lỗi.
- **Trạng thái:** thời điểm chạy, hoàn tất / lỗi, cảnh báo cỡ gold, cờ `unit_fallback`.
- Loại đầu ra không hỗ trợ (vd model chỉ có box) ghi rõ "không hỗ trợ", không để trống.

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T1 | Phần box / điểm | **Chạy lại** bộ test FID-001 (hiện 34) → toàn bộ xanh |
| T2 | Chấm mask | Ca tự dựng có giao / hợp biết trước: trùng → 1,0; hai hình chữ nhật cùng cỡ lệch nửa chiều rộng → 1/3; IoU đúng 0,3 → TP; dự đoán thừa → FP; 1 dự đoán phủ 2 gold → 1 TP + 1 FN; mask dự đoán rỗng → `invalid_pred` + FN; mask gold rỗng → lỗi; nhiều mảnh = 1 vật; sai kích thước → lỗi; ảnh âm tính không sinh TP |
| T3 | Hash | Đổi nội dung 1 mask gold (cùng tên tệp) → `annotation_hash` đổi → từ chối so 2 model; đổi ngưỡng chấm → `evaluation_config_hash` đổi |
| T4 | Quyết định | Người rỗng, `evaluation_id` không tồn tại / sai lớp / sai phiên bản / sai model, `gold_role` ≠ decision, đơn vị lùi chưa xác nhận → lỗi; quyết định lặp → sự kiện mới, không ghi đè |
| T5 | Gold không vào train | Danh sách hash nội dung ảnh gold + đơn vị gold được xuất; hàm kiểm của FID-007 trên ca giả (ảnh gold đổi tên, đơn vị bị chia) → lỗi |
| T7 | Liên kết FID-002 | `decide.record` chỉ đổi trạng thái qua hàm của FID-002 (test: không có chỗ ghi trạng thái trực tiếp); sự kiện quyết định xuất hiện trong sổ FID-002 |
| T6 | SAM 3 giúp / hại + nháp sai lớp | ΔF1 dương / bằng 0 / âm trên ca tự dựng; nhánh không có dự đoán; nhiều dự đoán cùng khớp 1 gold; bootstrap ghép cặp tính lại F1 mỗi lần (kiểm tất định); ô (A, B) đếm theo đơn vị, gold B không đếm lặp |

## 5. Test / phép đo
`tests/test_lvl_score_mask.py` (T2, T3, T6) + `tests/test_lvl_decide.py` (T4, T5). T1 = `tests/test_lvl_score.py`. **Test xanh chỉ chứng minh code đúng định nghĩa**, không chứng minh phương pháp có giá trị trên dữ liệu thật. Bằng chứng thật là EXP chấm nháp SAM 3 trên Hydro (sau FID-004).

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | Ngưỡng YES / NO (OPN-04) | **Không đặt trước**; Andy / James quyết theo số đo từng lớp |
| Q2 | Mask là phép đo chính cho "good enough"? | Đề xuất **có** (nháp = VLM + SAM 3), box phụ (V3) — Andy xác nhận |
| Q3 | Tách gold (ADD-05)? | Đề xuất **có** khi gold LineVue đủ đơn vị; FID-005 đã hỗ trợ `gold_role` |
| Q4 | Ngưỡng IoU **chính** cho mask khi quyết good enough: 0,3 (cùng thang FID-001 / EXP-001) hay 0,5 (Grok đề xuất)? Luôn báo cả 0,3 / 0,5 / 0,7 | Đề xuất **giữ 0,3 làm số chính** (nhất quán với box và với số đã đo), xem thêm 0,5 / 0,7 — Andy quyết (LVL-CONS-009) |
| R1 | Gold nhỏ (OPN-05) → KTC rộng | ≥ 5 đơn vị chỉ là tối thiểu; luôn báo KTC + số đơn vị |
| R2 | OBB: James chưa trả lời dùng vào việc gì thêm (OPN-08) | Andy chốt bắt buộc (quyết định 25); chấm IoU xoay, ngưỡng không đặt trước |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản nháp — quyết định 18 (Gantt việc 1); Jira LVL-38 |
| v0.2 | 2026-10-11 | LVL-CONS-005: good enough chấm riêng từng lớp; trường `basis` |
| v0.3 | 2026-10-11 | LVL-CONS-007 (Pilot): SAM 3 giúp / hại cùng thước; bảng nháp sai lớp; T6 |
| v0.4 | 2026-10-11 | LVL-CONS-008 (GPT, 13 / 13 ý nhận): bảo vệ gold (không chọn trên gold, ngưỡng định trước, `gold_role`, ADD-05, danh sách hash ảnh + đơn vị gold cho FID-007); bảng ca biên mask (mask dự đoán rỗng = đầu ra lỗi, không "bỏ"); định nghĩa mask IoU đầu–cuối; bootstrap ghép cặp tính lại; 3 câu hỏi SAM 3 + giới hạn diễn giải; định nghĩa bảng A × B; OBB phụ (góc mod 180°); quyết định gắn `evaluation_id` + phiên bản, quyết định lại = sự kiện mới; 4 hash; tệp chấm không ghi đè; T1–T6 mở rộng — Andy #83 |
| v0.5 | 2026-10-11 | LVL-CONS-009 (Grok, nhận 3): nhánh nháp chỉ có box; `basis` = ghi chú bắt buộc + cấu trúc tuỳ chọn; FID-005 chỉ gọi hàm chuyển của FID-002 (T7); Q4 ngưỡng IoU chính cho mask — Andy #84 |
| v1.0 | 2026-10-11 | **APPROVED** — Andy: "duyệt fid 005 v0.5" (#85). Nội dung như v0.5. Các khuyến nghị trong §6 coi như được nhận theo bản duyệt: Q1 không đặt ngưỡng trước; Q2 mask là phép đo chính; **Q4 IoU 0,3 là số chính** (báo kèm 0,5 / 0,7). Q3 (tách gold, ADD-05) vẫn phụ thuộc Andy chọn ADD-05 trong PA-009 |
| v1.1 | 2026-10-11 | Andy #117 (quyết định 25): §3.6 OBB thành **chính thức** — IoU xoay F1 theo lớp, góc chỉ khi ổn định, gold OBB từ mask gold; R2 sửa. **DRAFT chờ Andy duyệt lại** (v1.0 vẫn là bản APPROVED tới khi duyệt) |
| v2.0 | 2026-10-11 | **APPROVED** — Andy #169 "duyệt FID-003 v1.2 + FID-005 v1.1" (trước đó #168 "005 … cũng đã approve"). Nội dung như v1.1: §3.6 OBB đầu ra chính thức (IoU xoay, F1 theo lớp, góc chỉ khi ổn định; quyết định 25). PA-014 đóng |
