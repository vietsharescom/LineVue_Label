# LVL-FID-018 — Stage 0 (cold start) trọn vòng theo slide James cho dự án khách: Class Card 3 tầng (prompt + aliases + anchors) → nháp → SAM 3 → OBB → gọi tên → chấm 4 đầu ra → quyết ô 5
ID: LVL-FID-018 | Version: v0.2 | Status: DRAFT | Date: 2026-10-24
Truy vết: slide James 1 ô 1–5 ([1.jpg](../records/source/20261009_james_slides/1.jpg)) → SRS-CS-001…010 · SRS-P1-001 / 004 · QĐ 116 · **QĐ 117** (good enough = tiết kiệm công) · **QĐ 118** (sổ mục đích ảnh) · **QĐ 119** (lớp LineVue, [nguồn](../records/source/20261024_andy_qd119_lop_loi_linevue.md)) · dựa trên FID-002 / 003 / 004 / 005 / 012 / 015 / 016 / 017 / 008 (APPROVED) · [RPT-028](../records/reports/LVL-RPT-028_20261024_DANH_GIA_TONG_HOP_GPT_SAM3_VA_CAI_TIEN/README.md) §9.7–§9.23 · CT-066 / 067 / 068 · **[CONS-041](../records/consultations/LVL-CONS-041_20261024_FID018_STAGE0_TRON_VONG_REQUEST.md) v0.4** (Grok G1–G13, Pilot P9 — sửa v0.2)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/class_card.py` (đọc Class Card v2 + quy alias + lấy anchors từ sổ mục đích) · `src/lvl/stage0_e2e.py` (mới — nối ô 3 → 5) · `tests/test_lvl_stage0_e2e.py` · thí nghiệm **LVL-EXP-053** (README sau khi FID duyệt)

## 1. Mục tiêu
Một quy trình **Stage 0 chạy được cho mọi khách** chỉ từ **prompt + anchors** do khách khai (đúng slide 1 ô 1 "Type, anchors, prompts"), và **đo nó trọn vòng** trên LineVue: một cấu hình khoá đi đủ ô 1 → 5, chấm **box · mask · OBB · tên lỗi** trên thước độc lập, ghi quyết định ô 5 vào sổ có số — thay lần ô 5 cũ không có căn cứ (QĐ 79, RPT-028 §9.7).

## 2. Phạm vi
**Làm:**
- **Class Card v2 — khuôn 3 tầng** (đã ghi cho LineVue: `configs/projects/linevue.project.yaml`, Andy #1676):
  - tầng 1 `domain` + `roi_prompt` — vật cần kiểm và bối cảnh lỗi (LineVue: cáp trên không đã lắp, lão hoá — Andy #1675);
  - tầng 2 `detect_prompt` — **một câu mở**, có câu "cái gì KHÔNG phải lỗi" (bóng râm, phản quang, mòn tự nhiên);
  - tầng 3 `classes` — mỗi lớp: `class_id` · `prompts` (mô tả) · **`aliases`** (đồng nghĩa) · **`anchors`** (ảnh mẫu) · `type: [box]` · **`boundary_examples`** (ví dụ biên chấp nhận / từ chối, 1–2 ảnh) · **`severity`** (mức nặng, LineVue `[light, important]` như thuộc tính `cap` GT3) · **`status` + `approved_by`** (vòng đời FID-016) — CONS-041 G1; `non_defect` (vd `bong_ram`) = lớp nhiễu, không xuất cho khách, có ảnh mẫu bắt buộc khi miền nhiều nhiễu (G1 / G7).
- **Quy tên tự do về `class_id`** bằng `aliases`; tên không khớp alias → `other` + cờ người duyệt; **tên mơ hồ (alias thuộc ≥ 2 lớp, vd "gouge") → không gán, cờ người chọn** (G5). Annotation lưu **chỉ mang `class_id`** (Andy #1666).
- **Anchors lấy từ sổ mục đích** (QĐ 118: `nhan_train+anh_mau`, chỉ `train_fit`) — không từ gold / thước.
- Nối ô 3 → 5: nguồn nháp (GPT S2 · bản đồ S4 + S5 + Qwen) → SAM 3 mask → OBB → gọi tên (anchors, FID-015 nhánh A) → chấm → `decide.record` ô 5 theo lớp.
- **Chuẩn bị dữ liệu thước** cho lớp mới (vì sao cần CVAT — §3.1).

**Không làm:** train model (Stage 2) · đổi chuẩn vẽ box DEC-001 · nhánh gọi tên B / C / D (EXP-052, chờ FID-015 v1.1) · dò cấu hình trên thước · mở `inspection_14`.

## 3. Cách làm
### 3.1 Dữ liệu (vì sao cần một task CVAT nhỏ trước khi đo)
Mọi nhãn cũ vẽ theo **7 lớp Hydro**; QĐ 119 đổi sang lớp LineVue → thước và ảnh mẫu phải **khớp danh sách lớp mới**, nếu không lớp mới không chấm được:

| Việc dữ liệu | Vì sao | Ai | Ước (V3) |
|---|---|---|---|
| D1 gán lại 31 box `other` (GT3 2 · task 39 20 · s1b002 1 · GT2 8) → discoloration / deposit / other / bong_ram | `other` cũ chứa ố màu / sơn / keo / bóng | Andy (đổi tên, không vẽ lại — QĐ 114) | ~10 phút |
| D2 bổ sung trên GT3 (24 ảnh): **chỉ thêm** discoloration / vết sơn / keo chưa vẽ | GT3 vẽ theo Hydro — ố màu có thể chưa khoanh → recall discoloration không đo được | Andy | ~15–20 phút |
| **Luật độc lập D1 / D2 (G9)** | task CVAT **không hiện nháp model** (chỉ ảnh + box Andy cũ); làm sau ≥ 1 ngày kể từ lần xem nháp gần nhất nếu được; **hình học GT3 v1.1 (132 box) khoá — không sửa / xoá box cũ**; box thêm ở D2 ghi riêng `gt3_v1_2_them`; chấm báo **hai số**: hình học (v1.1) · lớp + box thêm (v1.2) | — | — |
| D3 nạp task 39 vào sổ pipeline (`import_expert` + ảnh âm) | anchors + nhãn train cùng một sổ (QĐ 118) | Claude | — |
| D4 anchors `discoloration` / `bong_ram` | hiện **0** / 2 ảnh | gom ở lô Stage 1 M0 (`train_fit`) | — |
| Mapping 8 lớp cũ → 6 lớp | welded / broken / bent → `other` | Claude (bảng cố định) | — |

### 3.2 Chạy (ô slide 1)
| Ô | Đầu vào | Xử lý | Đầu ra |
|---|---|---|---|
| ① | Class Card v2 | đọc + kiểm (`validate_project` + alias không trùng giữa lớp + anchors chỉ `train_fit`) | Class Card khoá (`config_hash`) |
| ② | GT3 v1.2 (`f85_v1`, vai trò gold_dev) | đọc thước; báo kèm GT3 v1 / v1.1 | — |
| ③ | ảnh thước | N1 GPT S2 (`detect_prompt` câu mở + câu "không phải lỗi", cắt dải cáp ×2) · N2 S4 + S5 + cổng Qwen (QĐ 113) · **N3 = N1 ∪ N2** (gộp, bỏ trùng — Pilot P9, để Stage 2 không học theo vết GPT sót) · biến thể câu ngữ cảnh "lỗi thường gặp…" (N1b) **chỉ sau khi N1 ổn**; danh sách đóng chỉ ở bước gọi tên (G3) | box nháp + tên tự do (N1) |
| ④ | box nháp + box Andy | SAM 3 (chế độ QĐ 87) → mask → `obb_from_mask`; tên = anchors (top-3) · tên N1 quy alias → so | mask · OBB · top-3 `class_id` |
| (kiểm) | mask / OBB | task CVAT đánh dấu `dat` / `khong_dat` (Andy ~20–30 phút) | nhãn đạt |
| ⑤ | tất cả | chấm §4 → `decide.record` theo lớp | `STAGE1_WITH_DRAFTS` (+ nguồn) / `STAGE1_FROM_SCRATCH` |

## 4. Tiêu chí đạt (chốt TRƯỚC khi chạy — chi tiết số trong README EXP-053)
| Đầu ra | Đo | Mức |
|---|---|---|
| Box | ghép tâm P / R / F1 (CA-051) + IoU 0,3, theo lớp | mô tả, so 2 nguồn |
| Mask / OBB | % Andy đánh dấu đạt (box Andy = trần · box nháp) | mô tả |
| Tên | top-1 / top-3 trên box trúng vết; so tên N1 quy alias vs anchors | mốc đoán lớp đông nhất |
| Báo nhầm | box / ảnh trên ảnh lành + trên `bong_ram` | mô tả |
| **Ô 5 — tín hiệu sớm** | quyết **theo gộp (1 lớp `defect`)**, theo lớp chỉ mô tả (G10 — 24 ảnh: KTC ±0,08 gộp, ±0,15–0,19 / lớp): nguồn đi tiếp có nháp nếu precision ghép tâm không thua rõ nguồn kia; "≥ 50 % mask từ box nháp đạt" = **tín hiệu phụ**, không phải cổng cứng (G8) | YES / NO (gộp) + nguồn được chọn |
| **Ô 5 — xác nhận** | giờ công lô M0, **xen kẽ M / D theo ảnh** (không chia hai nửa liền — giảm học dần, G8): sửa nháp < vẽ tay, chất lượng không kém (QĐ 117); đo thêm: ACCEPT / EDIT / DELETE / ADD · **số vết người thêm** (nháp sót) · chất lượng cuối (so GT3 hoặc tự kiểm lại mẫu) · (tuỳ) tỉ lệ "tin nháp" | giữ / đổi YES |
| Báo nhầm trên bóng | box nháp rơi trên vùng `bong_ram` (G7) | mô tả |
| **FID đạt** | chạy trọn ô 1 → 5 cho ≥ 1 lớp, sổ ghi quyết định có số + truy vết; Class Card v2 đổi khách không sửa code (thử với Class Card giả "boiler" trong test) | ĐẠT / KHÔNG |

## 5. Test / phép đo
`tests/test_lvl_stage0_e2e.py` (không GPU / API): đọc Class Card v2 (thiếu `detect_prompt` → lỗi; alias trùng 2 lớp → lỗi; anchors từ gold → lỗi) · quy alias (hoa / thường, số nhiều, không khớp → `other` + cờ) · `non_defect` không xuất · mapping 8 → 6 lớp · Class Card giả khách khác ("boiler": crack / corrosion) chạy qua cùng code · ghi ô 5 đúng trạng thái. Kết quả thật → README EXP-053 + RPT báo cáo.

## 6. Rủi ro + câu hỏi cho Andy
- GT3 24 ảnh → KTC rộng; discoloration / bong_ram gần như chưa có dữ liệu → **kết luận chỉ cho crushed / long scratch / deposit** ở lần đầu.
- Alias chỉ thống nhất chữ, không sửa tên sai (RPT-028: "gouge" chia crushed / long scratch) → tên cuối do anchors.
- Câu "không phải lỗi" trong prompt chưa đo hiệu quả (G4: có lẽ chỉ một phần).
- **Thiếu ảnh bóng trong train → detector Stage 2 có thể học bóng = lỗi** (G12) → gom `bong_ram` ở lô M0 trước khi train.
- Đừng tuyên bố "Stage 0 đạt" bằng gold_dev; F1 IoU 0,3 thấp do box mảnh là bình thường — cổng sản phẩm là công người + chất lượng nhãn cuối (G13).
- **Thứ tự:** gọi tên nhiều nhánh (EXP-052) **không chặn** lô Stage 1 M0 (G11).
- **Câu hỏi:** (1) duyệt FID này · (2) **D1 + D2 làm trước EXP-053** (Andy ~25–30 phút) · (3) mốc ô 5 "≥ 50 % mask đạt" · (4) `dirt` chưa gán lớp — để `other` + cờ.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-24 | Andy #1682 "ok" — sửa theo CONS-041 v0.4 (Grok G1 / G3 / G5 / G7–G13, Pilot P9): Class Card thêm `boundary_examples` / `severity` / `status` + `approved_by` · alias mơ hồ → người chọn · luật độc lập D1 / D2 (không nháp, khoá hình học v1.1, hai số) · nguồn N3 = N1 ∪ N2, N1b để sau · ô 5 quyết gộp, mask 50 % = phụ · lô M0 xen kẽ M / D + 4 chỉ số · báo nhầm trên bóng · EXP-052 không chặn M0 |
| v0.1 | 2026-10-24 | Bản đầu (Andy #1677 "sao không viết fid thử nghiệm"): gom QĐ 116–119 + Class Card v2 đã ghi + kế hoạch Stage 0 trọn vòng thành FID; EXP-053 làm theo FID này |
