# LVL-FID-004 — SAM 3: box prompt → mask → OBB (slide 1 ô 4, Stage 1)
ID: LVL-FID-004 | Version: v0.1 | Status: DRAFT | Date: 2026-10-11
Truy vết: SRS-CS-007 (SL1-4 *"SAM 3 makes masks — Box prompt → mask → OBB"*), SRS-ST1-003 (SL2-1c *"SAM 3 masks — Box → mask → OBB"*) · OPN-08 (OBB bắt buộc?) · ADD-03 (ghi licence)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/sam3_run.py` (mới) + `src/lvl/geometry.py` (mới: RLE, OBB) — mọi đọc / ghi qua `ProjectStore` (FID-002)

## 1. Mục tiêu
Biến **nháp box (hoặc điểm) của VLM** (FID-001) thành **mask** bằng SAM 3 dùng **box làm prompt**, rồi suy ra **OBB** (hình chữ nhật xoay) từ mask, đúng hai ô slide *"Box prompt → mask → OBB"*. Đầu ra là nháp mask / OBB cho từng lớp để FID-005 chấm trên gold (ô 5), và để người sửa trong CVAT ở Stage 1.

## 2. Phạm vi
**Làm:**
- Nạp SAM 3 tại chỗ (`facebook/sam3` qua `transformers`).
- Prompt bằng box (điểm nếu `type = point`).
- Mask cho từng box nháp.
- Mã hoá mask (RLE COCO).
- OBB từ mask.
- Cổng licence.
- Chạy theo pha để vừa GPU 6 GB.

**Không làm:**
- Prompt bằng chữ hay "concept" của SAM 3. Slide ghi **box prompt**; dùng chữ là ngoài đề bài.
- Tìm vật (FID-001).
- Chấm (FID-005).
- Sửa trong CVAT (FID-003 / 006).
- Train SAM 3.

## 3. Cách làm
### 3.1 Licence — cổng bắt buộc (ADD-03)
- **SAM License (Meta, cập nhật 19/11/2025)**, V1, đọc từ văn bản gốc `D:\Auto_Label\models\sam3\LICENSE` (bản tải cùng trọng số):
  - Cấp quyền không độc quyền, toàn cầu, miễn phí bản quyền để dùng, sao chép, phân phối, tạo bản phái sinh (khoản 1.a).
  - Phân phối phải kèm văn bản licence (1.b.i).
  - Công bố nghiên cứu phải ghi nhận đã dùng SAM (1.b.ii).
  - **Khoản 1.b.v** cấm một số mục đích sử dụng cuối theo Trade Controls. **Đọc văn bản gốc**, không tóm tắt lại ở đây.
- **Cổng:** SAM 3 chỉ chạy khi khai báo dự án có `sam3_licence: {accepted_by, date, end_use_checked: true, note}`. Andy (hoặc người có thẩm quyền của khách) xác nhận **mục đích sử dụng cuối của dự án không thuộc khoản 1.b.v**. Thiếu → dừng với lỗi rõ ràng.
- Auto_Label từng ghi SAM 3 được James chấp thuận **cho nghiên cứu** (CAL-RPT-004 §2, V2, bản DRAFT). Chấp thuận đó **không tự áp cho dự án khách LineVue**, nên phải xác nhận lại theo từng dự án (Q1).

### 3.2 Chạy
| Bước | Chi tiết |
|---|---|
| Đầu vào | Ảnh + nháp FID-001 của `(project_id, class_id, definition_version)`: box (x, y, w, h) hoặc điểm |
| Model | `Sam3Model` + `Sam3Processor` (`transformers`), fp16 trên RTX 2060. Auto_Label đo được 1,97 s / khung 1920×1080, VRAM đỉnh 3,96 GB (CAL-EXP-006, V1) |
| Prompt | Mỗi box nháp → 1 box prompt. Một đầu ra mask cho mỗi box (`multimask_output=False`); nếu model trả nhiều mask thì lấy mask có điểm cao nhất, ghi lại điểm |
| **Theo pha (6 GB)** | Qwen 2B (~4,4 GB) và SAM 3 (~4 GB) **không nạp cùng lúc**: pha 1 chạy VLM cho cả lô → giải phóng → pha 2 chạy SAM 3 cho cả lô |
| Đầu ra | `preds/<class_id>/sam3_<run_id>.jsonl`: mỗi box → mask (RLE COCO, đúng kích thước ảnh) + điểm SAM 3 + box VLM gốc + box suy từ mask + OBB; kèm model + revision, cấu hình, thời gian / VRAM mỗi ảnh |
| Lỗi | Mask rỗng / sai kích thước → ghi `invalid`, **không bỏ lặng lẽ** (FID-005 §3.2 đếm) |

### 3.3 Hình học (`geometry.py`)
| Đại lượng | Định nghĩa |
|---|---|
| Box từ mask | Hình chữ nhật thẳng bao các pixel foreground, cắt theo ảnh (FID-005 §3.4) |
| **OBB** | Hình chữ nhật xoay **diện tích nhỏ nhất** bao các pixel foreground (mask nhiều mảnh = bao toàn bộ) → (cx, cy, w, h, θ), với **w ≥ h** và **θ ∈ [0°, 180°)**, đo theo chiều kim đồng hồ trong toạ độ ảnh (y xuống), cùng quy ước với nhãn xoay Hydro (CAL-RPT-022 §4.2) |
| Vật gần vuông | w / h < 1,2 → θ ghi nhưng đánh dấu `angle_unstable` (FID-005 §3.6 không báo góc) |
| RLE | COCO RLE; giải mã lại phải trùng mask (vòng lặp mã hoá ↔ giải mã) |
OBB là **đầu ra phụ** cho tới khi OPN-08 được chốt.

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T1 | Cổng licence | Dự án thiếu `sam3_licence` hoặc `end_use_checked != true` → dừng, không nạp model |
| T2 | OBB đúng | Hình chữ nhật dựng sẵn xoay 0°, 30°, 90°, 135° → θ đúng ± 1° (mod 180), w ≥ h; hình vuông → `angle_unstable`; mask 2 mảnh → OBB bao cả hai |
| T3 | RLE + box từ mask | Mã hoá → giải mã trùng 100% pixel; box từ mask trùng hình chữ nhật dựng sẵn; mask rỗng → `invalid` |
| T4 | Theo pha, vừa GPU | Một lô thật 20 khung dev Hydro: VRAM đỉnh ≤ 5,5 GB ở mỗi pha; không có lúc nào cùng nạp 2 model |
| T5 | Tất định | Chạy 2 lần cùng đầu vào → mask trùng (cùng phần cứng, cùng bản thư viện) |
| T6 | Cô lập + truy vết | Mọi đọc / ghi qua `ProjectStore`; tệp đầu ra có `project_id`, `class_id`, `definition_version`, model + revision |

## 5. Test / phép đo
- `tests/test_lvl_geometry.py` (T2, T3) + `tests/test_lvl_sam3_gate.py` (T1, T6), không cần GPU.
- T4, T5 chạy trên GPU, ghi vào EXP.
- **Phép đo chất lượng** (EXP mới, sau khi FID-004 duyệt) trên Hydro, 101 mask chuyên gia của val (CAL-RPT-022). Hai tầng:
  - (a) **SAM 3 từ box gold** = trần chất lượng mask khi box hoàn hảo.
  - (b) **SAM 3 từ box Qwen3-VL** = chất lượng nháp thật.

  Cả hai chấm bằng FID-005. Tách (a) với (b) cho thấy lỗi nằm ở VLM hay ở SAM 3.

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | **Licence khoản 1.b.v** với mục đích sử dụng cuối của **từng** dự án khách (LineVue / Kinectrics) | **Andy / James đọc văn bản gốc và xác nhận theo từng dự án**, trước khi chạy SAM 3 trên dữ liệu khách. Hydro mô phỏng (nghiên cứu nội bộ) cũng ghi xác nhận |
| Q2 | OBB có bắt buộc không (OPN-08)? | Tạo OBB nhưng chỉ là đầu ra phụ cho tới khi James trả lời |
| R1 | VRAM 6 GB không đủ nạp VLM + SAM 3 cùng lúc | Chạy theo pha (§3.2) |
| R2 | Box VLM quá rộng (Qwen 2B hay bao cả sợi cáp, EXP-001 §4.3) → mask SAM 3 có thể bao cả vật | Đo tầng (a) / (b) để biết; không sửa box bằng tay |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản nháp — Andy: "và viết tiếp fid 04 03" (#88); licence đọc từ văn bản gốc (V1); Jira LVL-37 |
