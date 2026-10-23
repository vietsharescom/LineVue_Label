# LVL-FID-004 — SAM 3: box prompt → mask → OBB (slide 1 ô 4, Stage 1)
ID: LVL-FID-004 | Version: v1.1 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-CS-007 (SL1-4 *"SAM 3 makes masks — Box prompt → mask → OBB"*), SRS-ST1-003 (SL2-1c *"SAM 3 masks — Box → mask → OBB"*) · OBB bắt buộc (quyết định 25; OPN-08 chỉ còn hỏi James dùng OBB vào việc gì thêm) · ADD-03 (ghi licence) · FID-003 v1.0 §3.5 (FID-004 **không đọc gold**) · LVL-CONS-013 (Pilot), 014 (Grok), 015 (GPT)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/sam3_run.py` (mới) + `src/lvl/geometry.py` (mới: RLE, AABB, OBB, số kiểm mask) — mọi đọc / ghi qua `ProjectStore` (FID-002)

## 1. Mục tiêu
Biến **nháp box hoặc điểm của VLM** (FID-001; slide 1 ô 3 *"Boxes or points"*) thành **mask** bằng SAM 3 dùng **box / điểm làm prompt** (điểm: Andy #114, quyết định 23), rồi suy ra **OBB** (hình chữ nhật xoay) từ mask, đúng hai ô slide *"Box prompt → mask → OBB"*. Đầu ra là nháp mask / OBB cho từng lớp để FID-005 chấm trên gold (ô 5), và để người sửa trong CVAT ở Stage 1.

## 2. Phạm vi
**Làm:**
- Spike S0 xác minh API thật trước khi code (§3.2).
- **Giao diện segmenter chung** (Andy #116, quyết định 24 — "SAM 3 cũng chỉ là lựa chọn đề nghị, có thể SAM 2 … thiết kế linh động"): `segment(ảnh, prompts) → mask + điểm số`; model chọn bằng **cấu hình**, không sửa code. **Adapter đầu tiên: SAM 3** (`facebook/sam3` qua `transformers`, lớp **`Sam3TrackerModel`**) — gợi ý của slide. SAM 2 / 2.1 = adapter thứ hai, cùng giao diện (EXP quyết định 22).
- Prompt bằng **box** (`type = box`) **và bằng điểm** (`type = point`, Andy #114, quyết định 23 — làm ngay, không chờ James).
- Mask cho từng prompt, ánh xạ một–một prompt ↔ mask.
- Mã hoá mask (RLE COCO).
- AABB + OBB từ mask; số kiểm mask.
- Cổng licence **theo từng model** + sổ dùng model phân đoạn.
- Chạy theo pha để vừa GPU 6 GB.

**Không làm:**
- Prompt bằng chữ hay "concept" của SAM 3 (`Sam3Model`). Slide ghi **box prompt**; dùng chữ là ngoài đề bài.
- Điểm **âm** (negative), nhiều điểm cho một vật, trộn box + điểm trong cùng một prompt: chưa làm ở Phase 1 (1 điểm dương / vật).
- Đổi box thành điểm (hay ngược lại) rồi coi là cùng phép thử (LVL-CONS-015 2.3): mỗi lớp dùng đúng `type` đã khai; so box với điểm chỉ trong EXP, báo riêng.
- Tìm vật (FID-001). Chấm (FID-005). Sửa trong CVAT (FID-003 / 006).
- Train / fine-tune SAM 3.
- Adapter SAM 2 / 2.1: viết trong EXP so sánh (Andy #111, quyết định 22) **theo đúng giao diện §3.2a**; nếu tốt hơn → đổi model bằng cấu hình (báo James vì slide ghi SAM 3).

## 3. Cách làm
### 3.1 Licence — cổng bắt buộc (ADD-03)
- **SAM License (Meta, cập nhật 19/11/2025)**, V1, đọc từ văn bản gốc `D:\Auto_Label\models\sam3\LICENSE` (bản tải cùng trọng số):
  - Cấp quyền không độc quyền, toàn cầu, miễn phí bản quyền để dùng, sao chép, phân phối, tạo bản phái sinh (khoản 1.a).
  - Phân phối phải kèm văn bản licence (1.b.i).
  - Công bố nghiên cứu phải ghi nhận đã dùng SAM (1.b.ii).
  - **Khoản 1.b.v** cấm một số mục đích sử dụng cuối theo Trade Controls. **Đọc văn bản gốc**, không tóm tắt lại ở đây.
- **Khai báo trong dự án** (LVL-CONS-014 2.1, LVL-CONS-015 §6) — mỗi model phân đoạn một khối `model_licences.<licence_key>` (quyết định 24); ví dụ SAM 3:
  ```yaml
  sam3_licence:
    accepted_by: <người có thẩm quyền>
    date: <YYYY-MM-DD>
    license_name: SAM License
    license_date: 2025-11-19          # ngày ghi trên văn bản đã đọc
    license_file_sha256: <hash tệp LICENSE đã đọc>
    model_revision: <revision facebook/sam3 được phép>
    end_use_checked: true
    end_use_note: <phạm vi đã xem xét — không ghi thông tin nhạy cảm>
  ```
- **Cổng cứng** (không có chế độ "cảnh báo rồi chạy"): kiểm **trước khi tải hoặc nạp model**. Dừng với lỗi rõ ràng khi: thiếu khối / thiếu trường; `end_use_checked != true`; hash tệp LICENSE hiện có ≠ `license_file_sha256`; revision model ≠ `model_revision`.
- Cờ `true` **không phải** kết luận pháp lý; nó ghi lại ai đã xác nhận, bản licence nào, cho dự án nào.
- **Sổ dùng SAM 3 theo dự án** (LVL-CONS-013 2.3): mỗi lượt (a) chép bản chụp khối `sam3_licence` vào dòng đầu tệp kết quả; (b) thêm 1 dòng vào `sam3_usage.jsonl` của dự án (qua `ProjectStore`): `run_id`, `project_id`, `class_id`, `definition_version`, `prompt_source`, `dataset_manifest_hash` của lô ảnh, số ảnh, giờ bắt đầu / kết thúc, `accepted_by`, `date`. Không ghi tên khách riêng — 1 dự án = 1 khách (FID-002).
- Auto_Label từng ghi SAM 3 được James chấp thuận **cho nghiên cứu** (CAL-RPT-004 §2, V2, bản DRAFT). Chấp thuận đó **không tự áp cho dự án khách LineVue** → xác nhận lại theo từng dự án (Q1).

### 3.2a Giao diện segmenter (quyết định 24)
Ô 4 / 9 **không gắn cứng SAM 3**. Mọi model phân đoạn đi qua một giao diện chung; phần còn lại (hình học §3.3, số kiểm §3.4, schema §3.5, FID-005 chấm) **không đổi** khi đổi model.

| Thành phần | Nội dung |
|---|---|
| Cấu hình dự án | `segmenter: {name: sam3_tracker \| sam2_1_large \| sam2_tiny \| …, model_id, revision, precision}` — mặc định `sam3_tracker` (gợi ý slide) |
| Giao diện | `load()` · `segment(image, prompts) → [{mask, scores[], chosen_index}]` · `unload()` · `supports = {box, point}` · `licence_key` |
| Prompt | Danh sách prompt chung (box xyxy / điểm + nhãn 1, pixel ảnh gốc — §3.2); adapter tự đổi sang định dạng API của model mình |
| Model không hỗ trợ một kiểu prompt | Dừng với lỗi rõ ràng trước khi chạy (không âm thầm bỏ dự đoán) |
| Licence | Cổng §3.1 áp **theo `licence_key` của model đang chọn** (khối `model_licences.<key>` trong dự án); đổi model = phải có khối licence của model mới |
| Truy vết | Dòng đầu tệp kết quả + `sam3_usage.jsonl` (đổi tên: `segmenter_usage.jsonl`) ghi `segmenter.name`, model id, revision |

### 3.2 Chạy
| Bước | Chi tiết |
|---|---|
| **Model (sửa v0.1)** | **`Sam3TrackerModel` + `Sam3TrackerProcessor`** (`transformers`), fp16 trên RTX 2060. V0 đọc mã nguồn `transformers` 5.14.1: `Sam3Model` (v0.1 ghi nhầm) nhận box là **mẫu khái niệm** — toạ độ chuẩn hoá (cx, cy, w, h), nhãn dương / âm, trả **mọi vật giống mẫu**, không phải mask của đúng box đó, và **không có** `multimask_output`. `Sam3TrackerModel` là nhánh prompt hình ảnh kiểu SAM 2: `input_boxes`, `multimask_output` (mặc định `True`). Auto_Label dùng đúng lớp này cho box prompt (`scripts/exp063_sam3_sanity.py`, `exp064_backup_mask.py`, V1). Số 1,97 s / khung, VRAM 3,96 GB của CAL-EXP-006 đo `Sam3Model` → **không dùng làm số dự kiến**; đo lại ở S0 / T4 |
| **S0 — spike API (trước khi code)** (LVL-CONS-015 §2) | Trên đúng môi trường: 1 box, nhiều box / ảnh, box sai (diện tích 0, ngoài ảnh), 2 kích thước ảnh, mask rỗng. Ghi: cấu trúc đầu ra (số mask mỗi box, thứ tự, `iou_scores`), định dạng box processor nhận, cách hậu xử lý về kích thước ảnh gốc, VRAM / thời gian. Ghi bản `transformers`, `torch`, CUDA, revision model. **Hợp đồng đầu vào / đầu ra dưới đây chốt theo S0**; S0 khác giả định → sửa FID cho đúng API, không viết thêm logic bù |
| Đầu vào | Ảnh + box của `(project_id, class_id, definition_version)`, theo **`prompt_source`** (LVL-CONS-013 2.4): **`vlm`** = nháp FID-001 (chạy thật, Stage 1); **`reference`** = box có nhãn **ngoài gold** (dev của dự án; Hydro: khung train có mask chuyên gia) — chỉ dùng trong EXP để đo trần chất lượng. **Không có chế độ đọc box gold**: gold chỉ FID-005 đọc (FID-003 §3.5) |
| Chuẩn hoá box (LVL-CONS-015 2.1) | Nội bộ lưu (x, y, w, h) pixel ảnh gốc → adapter đổi sang (x1, y1, x2, y2) pixel ảnh gốc (định dạng processor theo S0). Cắt theo ảnh bằng một luật cố định; box diện tích ≤ 0 sau cắt / không đổi được → `invalid_reason = bad_box`, **không sửa lặng lẽ**. Ghi cả box gốc và box đã chuẩn hoá |
| **Chọn kiểu prompt — theo TỪNG dự đoán, không theo VLM** (Andy #115) | FID-004 **không biết và không cần biết** VLM nào sinh nháp (GPT khi dữ liệu công khai, Qwen tại chỗ, model khác sau này). Nó chỉ đọc **hình của từng dự đoán** trong tệp nháp chung của FID-001 (toạ độ pixel ảnh gốc): **w > 0 và h > 0 → prompt box**; **w = h = 0 → prompt điểm**. Không đổi box thành điểm hay ngược lại. `type` của lớp chỉ quyết định VLM được **hỏi** gì (FID-001); lô có lẫn cả hai vẫn chạy đúng |
| Prompt box | Mỗi box → 1 prompt. `multimask_output=False` → 1 mask / box. Nếu S0 cho thấy API vẫn trả nhiều mask: lấy mask `iou_scores` cao nhất, ghi lý do. Ánh xạ một–một box ↔ mask qua `source_prediction_id`; số mask ≠ số box → lỗi rõ ràng, không đoán thứ tự |
| **Prompt điểm** (quyết định 23) | Điểm FID-001 lưu dạng box w = h = 0 (FID-001 §3.4) → đưa thẳng vào `input_points` = [(x, y)] pixel ảnh gốc, kèm `input_labels` = [1]. **Nhãn 1 ("điểm dương") không phải phép đổi**: đó là cách API SAM đánh dấu "điểm này **nằm trên vật**" (0 = "điểm này là nền, loại ra"); điểm VLM chỉ luôn là điểm trên vật nên luôn là 1. Điểm ngoài ảnh / NaN → `invalid_reason = bad_point`, không gọi model. **Một điểm có nhiều nghĩa** (một phần vật hay cả vật) → dùng `multimask_output=True`, **chọn mask có `iou_scores` cao nhất**, ghi cả 3 điểm số + chỉ số mask được chọn (quy tắc chọn cố định, không chọn trên gold). S0 kiểm thêm: 1 điểm, nhiều điểm / ảnh, số mask trả về mỗi điểm |
| Điểm tham chiếu (`reference`, EXP) | Từ mask chuyên gia trên khung TRAIN: **pixel của mask gần tâm khối nhất** (luôn nằm trong mask, kể cả vật cong / mảnh; tâm khối có thể rơi ra ngoài) — quy tắc cố định, ghi trong `geometry_version` |
| Hậu xử lý | Cấu hình (`mask_threshold`, cách đổi về kích thước gốc) **chốt một bộ ban đầu**, ghi vào mỗi lượt; đổi cấu hình = thí nghiệm riêng có ghi; **không chọn cấu hình trên gold** (FID-003 §3.0, FID-005) |
| **Theo pha (6 GB)** | VLM (Qwen3-VL-2B đo 4,4 GB đỉnh, EXP-001) và SAM 3 **không bao giờ nạp cùng lúc**: pha 1 VLM cả lô → giải phóng (xoá model, `torch.cuda.empty_cache()`) → kiểm VRAM đã về mức nền → pha 2 SAM 3 cả lô. Không có đường code nào nạp đồng thời 2 model (LVL-CONS-014 2.2) |
| Đầu ra | `preds/<class_id>/sam3_<run_id>.jsonl` — schema §3.5 |
| Lỗi | Mask rỗng / sai kích thước / box hỏng → `mask_status = invalid` + `invalid_reason`, **không bỏ lặng lẽ** (FID-005 §3.2 đếm). Tóm tắt cuối tệp: số `invalid` theo lớp và theo lý do (LVL-CONS-014 2.2) |

### 3.3 Hình học (`geometry.py`)
Ba hình chữ nhật **tách tên** (LVL-CONS-015 5.2 D): `prompt_box` (box đưa vào SAM 3), `mask_aabb` (box thẳng bao mask), `mask_obb` (OBB từ mask).

| Đại lượng | Định nghĩa |
|---|---|
| `mask_aabb` | Hình chữ nhật thẳng bao các pixel foreground, cắt theo ảnh, w > 0 và h > 0 (FID-005 §3.4) |
| **`mask_obb`** | Hình chữ nhật xoay **diện tích nhỏ nhất** bao **mọi** pixel foreground (không bỏ mảnh nhỏ) → (cx, cy, w, h, θ). **(cx, cy) pixel ảnh gốc** (tâm hình chữ nhật). **w, h đo dọc cạnh OBB**, sắp để **w ≥ h**. **θ** = góc từ trục +x của ảnh tới cạnh dài (cạnh w), **chiều kim đồng hồ** trong toạ độ ảnh (y xuống), chuẩn hoá về **[0°, 180°)** sau khi đổi chỗ w / h; 180° ≡ 0°. Cùng quy ước nhãn xoay Hydro (CAL-RPT-022 §4.2). Ghi kèm `aspect = w / h` và 4 đỉnh |
| Vật gần vuông | `aspect` < 1,2 → θ vẫn ghi, gắn `angle_unstable` + lý do. **1,2 là ngưỡng quy ước đề xuất**, chưa có bằng chứng cho LineVue (LVL-CONS-015 5.2 B) |
| Mask nhiều mảnh | OBB bao toàn bộ, ghi `n_parts`; `n_parts > 1` → cờ `obb_multi_part` (góc mất nghĩa vật lý) |
| Mask suy biến | Rỗng → `invalid`, **không** tạo AABB / OBB. 1 pixel / 1 hàng / 1 cột → AABB có, OBB với h = 1 px (hoặc w = h = 1) + `angle_unstable` |
| RLE | COCO RLE; giải mã lại phải trùng mask |
| Phiên bản | `geometry_version` ghi vào mỗi lượt — đổi thuật toán → đổi bản |

**OBB là đầu ra CHÍNH THỨC, bắt buộc** (Andy #117, quyết định 25 — *"thực tế khi vào công nghiệp vật đa hướng nên xoay là việc hiển nhiên … thiết kế phải đưa vào"*; slide 1 ô 4 / slide 2 *"mask → OBB"*; không chờ OPN-08):
- **Mọi model phân đoạn** (SAM 3, SAM 2, model Stage 2 …) đều có OBB vì OBB **luôn suy ra từ mask** bằng cùng `geometry.py` — không cần model "biết" OBB.
- **Người không sửa OBB**: người sửa **mask** (CVAT, Stage 1 / 2), hệ thống **tính lại** OBB từ mask đã sửa → OBB không bao giờ lệch mask, không tốn thêm công.
- **Gold OBB** = OBB tính từ **mask gold** bằng cùng `geometry_version` (FID-003 D5: mask là nhãn chính) → không phải gán thêm. Hydro có thêm 260 box xoay chuyên gia (LVL-DS-001) → dùng **đối chiếu** quy ước góc (báo riêng).
- **Chấm** (FID-005 §3.6 v1.1): IoU xoay (đa giác) OBB dự đoán ↔ OBB gold, F1 theo lớp, cùng luật ghép; báo **cùng** mask và box. Sai lệch góc chỉ báo khi **không** có `angle_unstable` / `obb_multi_part` (góc khi đó vô nghĩa — OBB vẫn chấm IoU được).
- Schema **luôn có** `mask_obb` (null khi `invalid`).
### 3.4 Số kiểm mask (không cần gold — LVL-CONS-013 2.1)
Mỗi mask ghi **số thô**, so với **`prompt_box` của chính nó** (không so với gold):

| Số | Định nghĩa | Gợi ý đọc |
|---|---|---|
| `fill_ratio` | Số pixel mask / diện tích `prompt_box` | Rất nhỏ → SAM 3 bỏ sót / vật mảnh bị "ăn mòn"; gần 1 → mask lấp cả box (box rộng → mask ăn nền) |
| `outside_ratio` | Pixel mask nằm ngoài `prompt_box` / tổng pixel mask | Lớn → mask tràn khỏi vùng VLM chỉ |
| `touches_edge` | Mask chạm cạnh nào của `prompt_box` (trên / dưới / trái / phải) | Chạm nhiều cạnh → box có thể hẹp hơn vật |
| `n_parts` | Số mảnh liên thông | > 1 → `obb_multi_part` |
| `sam3_iou_score` | `iou_scores` SAM 3 tự dự đoán (nếu S0 xác nhận có) | **Điểm tự đánh giá của model**, không phải xác suất mask đúng; chỉ ghi, không dùng làm ngưỡng (LVL-CONS-015 §7.1) |

- **Prompt điểm** không có box → `fill_ratio`, `outside_ratio`, `touches_edge` = null; thay bằng `point_in_mask` (điểm prompt có nằm trong mask không — không nằm → mask lệch chỗ VLM chỉ), `mask_area_px`, `n_parts`, `sam3_iou_score` của 3 mask.
- **Không có ngưỡng tự đặt, không gắn `mask_unreliable` / `low_confidence` tự động** (LVL-CONS-013 2.1, LVL-CONS-014 2.2). Phân bố các số này được báo trong EXP; nếu cần ngưỡng thì đề xuất **sau** EXP, Andy duyệt.
- Lý do cần (V1, Auto_Label): SAM 2 / 2.1 / SAM 3 làm mịn tự động thất bại trên vết dài / mảnh (CAL-EXP-063 §5 ý 3); SAM kém hơn model học mask trên vết mảnh (CAL-EXP-031 §4: spaced 0,47, long scratch 0,37).
- Chất lượng mask **so với gold** là việc của FID-005 §3.4, không phải FID-004.

### 3.5 Schema đầu ra (LVL-CONS-015 §7.1, LVL-CONS-014 2.4 T8)
**Dòng đầu tệp (lượt chạy):** `run_id`, `project_id`, `class_id`, `definition_version`, `prompt_source`; model id + revision, precision; bản `transformers`, `torch`, CUDA, tên GPU; cấu hình hậu xử lý + hash cấu hình; `geometry_version`; bản chụp `sam3_licence`; `dataset_manifest_hash`.

**Mỗi dòng (một box):**

| Nhóm | Trường |
|---|---|
| Định danh | `image_id`, `input_image_hash`, `prediction_id`, `source_prediction_id` (nháp FID-001 / box reference) |
| Prompt | `prompt_type` (`box` / `point`); box: `prompt_box_original` (xywh), `prompt_box_xyxy` (sau chuẩn hoá); điểm: `prompt_point` (x, y), `multimask_scores` (3 số), `chosen_mask_index` |
| Mask | `mask_status` (`valid` / `invalid`), `invalid_reason`, `mask_rle`, `mask_height`, `mask_width` |
| Hình học | `mask_aabb`, `mask_obb` (cx, cy, w, h, θ, 4 đỉnh, `aspect`), cờ `angle_unstable` / `obb_multi_part` |
| Số kiểm | `fill_ratio`, `outside_ratio`, `touches_edge`, `n_parts`, `sam3_iou_score` |
| Hiệu năng | `inference_ms`, `postprocess_ms`; mỗi ảnh `peak_vram_mb`; mỗi lượt `load_ms` (đo tách khỏi suy luận) |

**Dòng cuối tệp:** số box, số `valid` / `invalid` theo lớp + theo lý do, thời gian, VRAM đỉnh từng pha.

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T0 | Spike API (S0) | Ghi đủ các mục S0 vào EXP; hợp đồng §3.2 / §3.5 khớp đầu ra thật (hoặc FID đã sửa theo S0, Andy đọc lại) |
| T1 | Cổng licence | Thiếu khối / thiếu trường; `end_use_checked != true`; hash LICENSE khác; revision khác → dừng **trước khi tải / nạp model** (test giả lập: hàm nạp model không được gọi) |
| T2 | OBB đúng | Hình chữ nhật dựng sẵn xoay 0°, 1°, 30°, 90°, 135°, 179° → θ đúng ± 1° (mod 180), w ≥ h, tâm ± 1 px, w / h ± 1 px, 4 đỉnh dựng lại đúng; hình rất mỏng; sát / chạm góc ảnh; hình vuông → `angle_unstable`; mask 2, 3, 4 mảnh → OBB bao tất cả + `obb_multi_part`; mask có lỗ |
| T3 | RLE + AABB | Mã hoá → giải mã trùng 100 % pixel cho: mask thường, 1 pixel, 1 hàng, 1 cột, có lỗ, nhiều mảnh, chạm biên, ảnh 1920×1080; AABB trùng dựng sẵn, w > 0, h > 0; mask rỗng → `invalid`, không có AABB / OBB |
| T4 | Theo pha, vừa GPU | Bắt đầu **1 ảnh**, rồi lô 20 khung dev Hydro: ghi VRAM trước nạp / sau nạp / sau warm-up / đỉnh suy luận / **sau giải phóng giữa 2 pha**; đỉnh ≤ 5,5 GB mỗi pha (mục tiêu thiết kế, không phải bảo đảm cho mọi lô khách); 0 OOM; không có lúc nào cùng nạp 2 model |
| T5 | Tất định (T5a) | Cùng model revision, thư viện, phần cứng, cấu hình, đầu vào → chạy 2 lần mask trùng 100 %. Không trùng → **không tự nới ngưỡng**: ghi số pixel khác + nguyên nhân, báo Andy (LVL-CONS-014 2.4 đề xuất IoU ≥ 0,999 — để Andy chọn sau khi có số) |
| T6 | Cô lập + truy vết | Mọi đọc / ghi qua `ProjectStore`; dòng đầu tệp đủ trường §3.5; mỗi lượt thêm đúng 1 dòng `sam3_usage.jsonl`; ghi nhầm dự án → bị chặn; **gọi đọc thư mục gold → bị `ProjectStore` từ chối** (FID-003 §3.5) |
| T7 | Số kiểm mask + cờ | Mask dựng sẵn: lấp đủ box → `fill_ratio` = 1; nửa box → 0,5; tràn ngoài 25 % → `outside_ratio` = 0,25; chạm cạnh trái + phải → `touches_edge` đúng; 2 mảnh → `n_parts` = 2 + `obb_multi_part` |
| T8 | Đầu vào hỏng + một–một | Box diện tích 0, ngoài ảnh, toạ độ âm / NaN → `invalid` + `bad_box`, không gọi model cho box đó; số mask trả về ≠ số box (giả lập) → lỗi rõ ràng; điểm ngoài ảnh / NaN → `invalid` + `bad_point` |
| T10 | Đổi model bằng cấu hình (quyết định 24) | Segmenter giả lập thứ hai (cùng giao diện) → chạy lại không sửa code; schema / hình học / số kiểm giống hệt; model không hỗ trợ điểm + lô có điểm → lỗi rõ ràng trước khi chạy; thiếu khối licence của model mới → dừng (T1) |
| T9 | Prompt điểm (quyết định 23) | Điểm (x, y) lưu dạng box w = h = 0 → `input_points` đúng toạ độ pixel gốc, nhãn 1; 3 mask giả lập với `iou_scores` cho trước → chọn đúng mask cao nhất, ghi đủ 3 số + chỉ số; `point_in_mask` đúng cho điểm trong / ngoài mask dựng sẵn; điểm tham chiếu từ mask hình chữ U (tâm khối nằm ngoài) → vẫn ra pixel trong mask; số kiểm box = null |

**Test chứng minh gì / chưa chứng minh gì:** T1–T10 chứng minh phần mềm làm đúng định nghĩa; **không** chứng minh SAM 3 cho mask tốt trên dữ liệu thật. Bằng chứng chất lượng là EXP §5.

## 5. Test / phép đo
- `tests/test_lvl_geometry.py` (T2, T3, T7, T9 phần hình học) + `tests/test_lvl_sam3_gate.py` (T1, T6, T8, T9 phần adapter), không cần GPU.
- T0, T4, T5 chạy trên GPU, ghi vào EXP.
- **Thứ tự** (LVL-CONS-015 §11): (1) S0 + cổng licence → (2) test không GPU → (3) T4 / T5 → (4) EXP chất lượng.
- **EXP chất lượng** (mới, sau khi FID-004 duyệt) trên Hydro mô phỏng. Hai tầng, báo **riêng**, không gộp thành một điểm; **không tầng nào cho FID-004 đọc gold** (LVL-CONS-013 2.4):
  - (a) **`prompt_source = reference`**: SAM 3 từ box chuyên gia trên khung **train** Hydro có mask chuyên gia (ngoài gold), so với mask chuyên gia của chính khung đó = **trần chất lượng mask** khi box đúng. Ghi box chuyên gia là nhãn độc lập hay suy từ mask.
  - (b) **`prompt_source = vlm`**: SAM 3 từ box Qwen3-VL trên gold (G-579), **chấm bằng FID-005** (`read_for_scoring`) = chất lượng nháp thật, **tính cả vật VLM bỏ sót** (FID-005 §3.2).
  - **Box và điểm** (quyết định 23): tầng (a) chạy **cả hai** trên cùng mask chuyên gia TRAIN (box chuyên gia / điểm tham chiếu §3.2) → báo riêng, cho biết prompt điểm kém / bằng / hơn box bao nhiêu. Tầng (b) chạy theo `type` của lớp (Hydro hiện khai `box`; muốn đo điểm của VLM thì khai thêm biến thể lớp `type = point` = `definition_version` mới).
  - **Trước khi chấm** (LVL-CONS-015 3.2), báo cho từng tầng: số ảnh, số mask, số đơn vị độc lập, nguồn mask, ánh xạ box ↔ mask, tập này đã từng được dùng để chọn gì chưa.
  - **Bảng đọc lỗi** (LVL-CONS-015 3.1): (a) kém → SAM 3 / cách prompt / hậu xử lý; (a) tốt mà (b) kém → box VLM; VLM bỏ sót → không gọi SAM 3, vẫn tính lỗi đầu–cuối; mask hợp lệ nhưng bao vật lân cận → sai ngữ nghĩa (`outside_ratio`, `fill_ratio`); mask đúng mà OBB sai → `geometry.py`.
  - Giới hạn: (a) và (b) khác tập ảnh → so mức, không so cặp từng ảnh; kết luận chỉ trong phạm vi Hydro, không suy sang dữ liệu khách.
- **T5b** (tuỳ chọn, trong EXP): đổi có kiểm soát một thành phần (bản thư viện / precision) → đo mức đổi mask, không bắt trùng.
- **Không làm ở đây:** đo thời gian người sửa trong CVAT (đề xuất "thử nghiệm C" của LVL-CONS-015 §3) → thuộc FID-006 (Stage 1).

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | **Licence khoản 1.b.v** với mục đích sử dụng cuối của **từng** dự án (Hydro mô phỏng / LineVue / Kinectrics) | **Andy / James đọc văn bản gốc và điền khối `sam3_licence`** theo từng dự án trước khi SAM 3 chạy. Hydro mô phỏng (nghiên cứu nội bộ) cũng phải có khối này — **EXP §5 không chạy được nếu thiếu** |
| Q2 | OBB có bắt buộc không (OPN-08)? | ✅ **Andy chốt (#117, quyết định 25): bắt buộc, đầu ra chính thức** — luôn tạo từ mask, tính lại sau khi người sửa mask, chấm IoU xoay trên gold (FID-005 v1.1) |
| Q3 | Tầng (a) dùng khung train Hydro có mask chuyên gia (ngoài gold) thay cho box gold như v0.1 — đồng ý? | ✅ **Andy đồng ý (#166)** — Đề xuất **đồng ý**: giữ đúng FID-003 §3.5 đã duyệt. Phương án khác: FID-005 gọi SAM 3 trên box gold trong lúc chấm (gold vẫn chỉ đọc qua `read_for_scoring`, ghi lịch sử dùng, chỉ `gold_role = decision`) — phức tạp hơn, trộn chấm với sinh nháp |
| Q4 | So SAM 2 / SAM 2.1 / SAM 3 (LVL-CONS-015 §4)? | ✅ **Andy chốt (#111, quyết định 22): "thử hiệu quả thì đưa vào"** — EXP riêng, **luôn chạy** (không chờ (a) kém): cùng box TRAIN tầng (a) + cùng box VLM tầng (b), cùng hậu xử lý, chấm FID-005 trên GOLD; tiêu chí "hiệu quả hơn" chốt **trước** khi chạy (chất lượng mask + tốc độ + VRAM); TEST không mở. Nếu SAM 2 / 2.1 tốt hơn → đổi model ô 4 / 9 là **ngoài slide** (ADD) → báo James; kiểm licence SAM 2 / 2.1 trước (Auto_Label có `sam2-hiera-tiny`, `sam2.1-hiera-large` nhưng **không có tệp LICENSE** đi kèm — chưa kiểm) |
| Q5 | Prompt bằng điểm | ✅ **Andy chốt (#114, quyết định 23): "(b) làm cả điểm ngay, làm tốt nhất, không hỏi James"** — §3.2 prompt điểm, §3.4, §3.5, T9, EXP box vs điểm. Slide 1 ô 3 cho VLM trả *"boxes or points"*; ô 4 ghi *"box prompt"* → nhận điểm ở ô 4 là **mở rộng** của LVL (ghi trong báo cáo cho James, không chờ trả lời) |
| R5 | Một điểm nhiều nghĩa → mask một phần vật | `multimask_output=True` + chọn `iou_scores` cao nhất (cố định); EXP báo box vs điểm riêng |
| R1 | VRAM 6 GB không đủ nạp VLM + SAM 3 cùng lúc | Chạy theo pha (§3.2), T4 |
| R2 | Box VLM quá rộng (Qwen 2B hay bao cả sợi cáp, EXP-001 §4.3) → mask SAM 3 có thể bao cả vật | Tầng (a) / (b); `fill_ratio` / `touches_edge` (§3.4); không sửa box bằng tay |
| R3 | SAM kém trên vết dài / mảnh (V1: CAL-EXP-063 §5, CAL-EXP-031 §4) | Báo số kiểm mask theo lớp; kết luận chỉ từ FID-005 trên gold |
| R4 | Đổi bản thư viện đổi mask (LVL-CONS-013 2.5, LVL-CONS-015 §8.2) | Ghi bản ở mỗi lượt; T5b |

## 6b. Việc chờ điều kiện — chuyển từ FID-017 v1.0 (QĐ 97, Andy #1446 "không chặn")
| Việc | Nguồn | Mở khi | Cách làm khi mở |
|---|---|---|---|
| **Fine-tune decoder SAM 3** trên mask LineVue (cách thành viên nhóm: chỉ mask decoder ~4,2 M tham số, BCE + Dice, ~26 phút T4 — V2, RPT-023 §5) | RPT-023 P3 · FID-017 §2 Không làm | có mask người duyệt LineVue đủ dùng trong `train_fit` (gợi ý ≥ 300 mask từ ≥ 5 `run` — V3, chốt số khi mở) | train chỉ trên `train_fit` (FID-017 F0); chấm **có điều kiện trên box đúng** theo thước FID-017 F5; so với SAM 3 gốc ở chế độ F5 thắng; không dùng gold / `hold` |
| Chọn mask theo `iou_scores` (multimask) | RPT-023 P2 | đã có trong FID-017 F5 (đo kèm) | — |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-22 | **APPROVED** (QĐ 97, Andy #1446 "còn việc khác thì đưa vào fid tương ứng. không chặn"): thêm §6b việc chờ điều kiện chuyển từ FID-017 (fine-tune decoder SAM 3). Không đổi thiết kế đã duyệt |
| v0.1 | 2026-10-11 | Bản nháp — Andy: "và viết tiếp fid 04 03" (#88); licence đọc từ văn bản gốc (V1); Jira LVL-37 |
| v0.2 | 2026-10-11 | Theo LVL-CONS-013 (Pilot) — Andy #97: `prompt_source` vlm / reference (§3.2); **sửa lỗi v0.1: tầng (a) dùng box gold trái FID-003 v1.0 §3.5** → dùng khung train Hydro ngoài gold (Q3); §3.4 số kiểm mask không cần gold, không ngưỡng tự đặt; cờ `obb_multi_part`, OBB không dùng để quyết định / không báo góc khi có cờ; sổ `sam3_usage.jsonl` + bản chụp licence; ghi bản `transformers` / `torch` / CUDA; T6 mở rộng, T7 mới; R3 |
| v0.3 | 2026-10-11 | Theo LVL-CONS-014 (Grok) + LVL-CONS-015 (GPT) — Andy #97 "hoàn tất luôn fid 004": **sửa lỗi v0.1: lớp model `Sam3Model` → `Sam3TrackerModel`** (V0 mã nguồn transformers 5.14.1; số tốc độ / VRAM CAL-EXP-006 không áp được); spike S0 + T0; chuẩn hoá box xywh → xyxy + `bad_box`, một–một box ↔ mask, T8; point chưa hỗ trợ (Q5); khối `sam3_licence` mở rộng (hash LICENSE, revision), cổng trước khi tải / nạp; quy ước OBB đầy đủ (tâm, cạnh, góc, 180 ≡ 0, mask suy biến, `geometry_version`), tách `prompt_box` / `mask_aabb` / `mask_obb`, schema luôn có OBB; schema đầu ra §3.5; `sam3_iou_score` chỉ ghi; T2–T5 mở rộng (T5a, T5b, VRAM giữa 2 pha); EXP: báo riêng 2 tầng, kiểm tập trước khi chấm, bảng đọc lỗi, thứ tự S0 → test → GPU → EXP; Q4 so SAM 2 (EXP riêng nếu (a) kém), R4 |
| v0.4 | 2026-10-11 | Andy #111 (quyết định 22): Q4 chốt — EXP so SAM 3 vs SAM 2 / 2.1 luôn chạy, hiệu quả hơn thì đưa vào (báo James, kiểm licence); §2 sửa theo |
| v0.8 | 2026-10-11 | Andy #117 (quyết định 25): **OBB là đầu ra chính thức, bắt buộc** — suy từ mask cho mọi model, tính lại sau khi người sửa mask, gold OBB từ mask gold, chấm IoU xoay (FID-005 v1.1), góc chỉ báo khi ổn định; Q2 chốt |
| v0.7 | 2026-10-11 | Andy #116 (quyết định 24): **giao diện segmenter chung** §3.2a — SAM 3 là adapter mặc định (gợi ý slide), SAM 2 / 2.1 cùng giao diện, đổi bằng cấu hình; licence theo từng model (`model_licences`); `segmenter_usage.jsonl`; T10 |
| v0.6 | 2026-10-11 | Andy #115 ("vlm chưa chốt … phải thiết kế linh động"): chọn kiểu prompt theo **hình của từng dự đoán** (box / điểm), không theo VLM hay `type` lớp; giải thích nhãn 1 = điểm trên vật (không phải đổi box → điểm) |
| v1.0 | 2026-10-11 | **APPROVED** — Andy #166 "duyệt FID-004, Q3 đồng ý". Nội dung như v0.8. Q2 / Q4 / Q5 đã chốt trước (quyết định 22–25); Q3 đồng ý (tầng (a) dùng khung train Hydro có mask chuyên gia ngoài gold). **Q1 licence vẫn là cổng riêng**: SAM 3 chỉ chạy khi khối `sam3_licence` của dự án đã điền (Andy / James đọc văn bản gốc, khoản 1.b.v) |
| v0.5 | 2026-10-11 | Andy #114 (quyết định 23): Q5 chốt — **prompt điểm làm ngay**: `input_points` + nhãn dương, `multimask_output=True` chọn `iou_scores` cao nhất, `bad_point`; điểm tham chiếu = pixel mask gần tâm khối nhất; số kiểm cho điểm (`point_in_mask`); schema `prompt_type` / `prompt_point` / `multimask_scores` / `chosen_mask_index`; T8 sửa, T9 mới; EXP tầng (a) chạy cả box và điểm; R5 |
