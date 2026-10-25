# LVL-DS-002 — LineVue (dữ liệu khách, chỉ nhãn cấp ảnh)
ID: LVL-DS-002 | Version: v0.7 | Status: DRAFT | Date: 2026-10-24
Đường dẫn: `data/raw/LineVue data/` (ngoài git — QĐ 36 / Andy #533 "để ở thư mục data dự án. git lên nặng chưa cần")

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Khách LineVue qua Andy; thư mục `anomaly/` + `good/`; tên tệp có tiền tố `val_` (có thể chỉ là phần validation — chưa xác nhận, câu hỏi James #530) |
| Licence (tệp licence, cho thương mại không) | Không có tệp licence. **Andy cho toàn quyền** (QĐ 36, [nguồn](../source/20261017_andy_quyen_du_lieu_linevue.md)): train / fit, dev, test, gửi AI ngoài, GitHub; ảnh vẫn để `data/` |
| Công khai / riêng của khách (data_policy) | riêng của khách — ngoại lệ LineVue (AIMS v2.3 §8 L3) |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | **2.241** JPG (V0, `scripts/linevue_manifest.py` 2026-10-17): `anomaly` 1.250 = 1.211 `new_inspection` (2 ghi `cable_deform`, còn lại `unspecified`) + 39 `old_defect_folder`; `good` 991 = 791 `new_inspection` + 200 `old_video` (4 video cùng ngày 2024-06-17: 73 / 65 / 40 / 22). **0 lớp.** **13 lượt kiểm tra** (`inspection_04 … 49`). Đơn vị độc lập **ứng viên** (lượt + cụm khung cách ≤ 30 khung): **107 nhóm lỗi**, 543 nhóm `good`, `independence_status = estimated` — **chưa xác nhận** (0 nhóm `confirmed`). 39 + 200 ảnh nhóm phụ: `group_unknown` (43 nhóm), ngoài phép chia chính |
| sha256 các tệp nhãn chính | Không có tệp nhãn (nhãn = thư mục). Manifest `projects/linevue/manifest.json` sha256 `658db819d033a12a…` (1.349.154 B) · sổ chia `split/v1/events.jsonl` `4cac6a5f4c25d097…`, snapshot `6143ce5948e4315d…`, config_hash `011d1321335740b2…` |
| Dùng cho (FID / EXP) | LVL-FID-011 S0-A (P0) → S0-B EXP-017 / S0-C EXP-018 |
| Ghi chú chất lượng | Xem dưới |

## Phép chia v1 (FID-009 `Splitter`, `configs/projects/linevue.project.yaml`, chế độ `customer`, đệm 30 khung)
| Tập | Ảnh lỗi (nhóm) | Ảnh `good` (nhóm) | Ghi chú |
|---|---|---|---|
| train | 861 (77) | 473 (328) | AD chỉ fit 473 ảnh `good` này |
| hold (bể gold — **không** phải dev, CA-018) | 230 (22) | 211 (134) | ~~chọn ngưỡng~~ chỉ để gán gold (P3) |
| test (khoá) | 120 (8) | 106 (80) | **cả lượt `inspection_14`** (≥ 4 lượt → giữ lượt có số đơn vị nhiều thứ hai) |
| loại (đệm thời gian) | — | 1 | |
| `group_unknown` | 39 | 200 | báo riêng, không fit / chấm chính |
Kiểm rò `check_leaks` = 0 vi phạm (không nhóm, không sha256 nào ở 2 tập; đệm ≤ 30 khung). **Giới hạn:** test chỉ 1 lượt, **8 nhóm lỗi** → KTC rất rộng; chỉ nói được "tổng quát sang lượt mới" cho 1 lượt (FID-009 S6).

## Phép chia v2 (FID-011 v1.1, Andy #537) — đơn vị = lỗi vật lý tạm `physical_unit_id`
Gộp (union-find) các nhóm có cặp ảnh dHash trùng 0 bit (279 cặp, kể cả khác lượt) → **94 đơn vị lỗi** (từ 107 nhóm), 493 đơn vị `good`; `physical_status = unverified`. Salt `linevue-split-v2-20261017`; `split/v2/manifest.json` sha256 `6de4627884aac731…`, `events.jsonl` `31f5323a794c6f22…`, snapshot `019117495f2c81a1…`, config_hash `a42c57bccbedb275…`. v1 giữ làm hồ sơ.

| Tập | Ảnh lỗi (đơn vị) | Ảnh `good` (đơn vị) | Ghi chú |
|---|---|---|---|
| train | 828 (62) | 464 (277) | AD fit 464 ảnh `good` |
| hold (bể gold — **không** phải dev, CA-018) | 345 (30) | 217 (136) | |
| test (khoá) | 38 (**6**) | 110 (80) | cả lượt **`inspection_05`** (quy tắc mặc định đổi lượt vì số đơn vị đổi) |
| `group_unknown` | 39 | 200 | |

**So v1 / v2 (dHash, `linevue_s0a_check.py`):** v2 — hold–train dHash 0 bit: **0 cặp** (v1: 73). Nhưng test v2 (`inspection_05`) có cặp gần trùng với train / hold ở ≤ 4 bit (21 test–train, 9 hold–test; ≤ 2 bit: 1 hold–test), trong khi test v1 (`inspection_14`) **0 cặp** ở mọi ngưỡng; test v2 chỉ 6 đơn vị lỗi / 38 ảnh. → Chưa chọn bản dùng cho S0-B — xem PROJECT_STATUS (câu hỏi Andy).

## Kiểm kê từng ảnh (Andy #573, `scripts/linevue_inventory.py` → `projects/linevue/inventory.csv` ngoài git, V0 2026-10-17)
| Nhóm (theo tên tệp) | Nhãn | Số ảnh | Lượt | Định dạng thật | Cỡ | Số khung | Ghi chú |
|---|---|---|---|---|---|---|---|
| `new_inspection_NN` | anomaly | 1.211 | 13 | JPEG RGB | 1920 × 1080 (1 cỡ) | có | 1.209 `unspecified`, 2 `cable_deform` |
| `new_inspection_NN` | good | 791 | **8** (lượt 20, 22, 46, 47, 49 không có ảnh tốt) | JPEG RGB | 1920 × 1080 | có | |
| `old_old_video_1…4` (2024-06-17) | good | 200 | 4 video | JPEG RGB | 1920 × 1080 | có | như lượt mới |
| `old_old_defect_folder` | anomaly | 39 | — | **PNG RGBA** (đuôi `.jpg`) | **35 cỡ khác nhau**, ~1653–1797 × 927–945 (bị cắt) | **không** | 3 cặp trùng tuyệt đối |
| **Tổng** | 1.250 / 991 | **2.241** | | | | | |
- **Ảnh đọc hỏng: 0.** Ảnh có ít nhất một vấn đề: **53 / 2.241** = 39 `old_defect_folder` (định dạng + mode + cỡ + không số khung) + 14 ảnh `new_inspection` trùng tuyệt đối (6 bộ, khung lặp trong cùng cụm — vô hại cho phép chia).
- Không lệch nhãn / thư mục (0); mọi tên tệp đọc được (0 `unparsed`).

## Bộ sạch + phép chia v4 — BẢN DÙNG (FID-011 v2.2 P0', 2026-10-17)
- **Bộ sạch** `data/clean/LineVue_v1/` (`scripts/linevue_clean.py`; `clean_map.csv` sha256 `d7c51edadaeb1477…`): **2.230** ảnh = 1.239 lỗi / 991 tốt; 2.194 hardlink (byte giống gốc), 36 PNG → JPEG RGB q95 giữ cỡ, 11 ảnh trùng bỏ. `data/raw/` không sửa.
- **Phép chia v4** (salt `linevue-split-v4-20261017`, `split/v4/manifest.json` `bd8159bee6be5846…`, `events.jsonl` `be7c02b1306c8e1a…`, snapshot `095750d79cd1cfeb…`, config_hash `b16192f1f588951e…`; check_leaks 0): đề thi `inspection_14`; ảnh tốt 15 % vào hold; 36 ảnh không lượt / khung chỉ vào train.

| Vai trò | Ảnh lỗi (nhóm) | Ảnh tốt (nhóm) |
|---|---|---|
| train_fit | 697 (84) | 586 (405) |
| train_dev | 157 (20) | 139 (107) |
| hold (val + test chỉ số) | 265 (22) | 159 (101) |
| đề thi `inspection_14` | 120 (8) | 106 (75) |
| loại (đệm khung) | — | 1 |
Ghi chú: hold còn 22 nhóm lỗi (v3: 41) do 36 ảnh không lượt / khung bắt buộc vào train + salt mới chia lại ngẫu nhiên — đánh giá chính theo §1b FID-011 (gold cấp ảnh), không chờ gold người gán.

## Bộ chỉ dây cáp `LineVue_v1_cable` (LVL-EXP-022 bước S0, Andy #658 / #662 — V0 2026-10-17)
Tạo bằng [`scripts/linevue_cable_mask.py`](../../../scripts/linevue_cable_mask.py); **không sửa** `data/raw` / `data/clean/LineVue_v1`. Đường dẫn `data/clean/LineVue_v1_cable/` (ngoài git, 681 MB).
| Mục | Giá trị |
|---|---|
| Phạm vi | **882 ảnh** = 586 `good` `train_fit` + 296 `train_dev` (phép chia v4) · thêm 1 ảnh đề thi f81744 do kiểm 20 ảnh (**CA-021** — không dùng chấm / bộ nhớ) |
| Nguồn | JPEG gốc khách (bộ sạch hardlink, giống từng byte); `old_defect_folder` = **PNG gốc** `data/raw/LineVue data` (`source_kind = raw_png`) |
| Cách làm | Qwen3-VL 2B box *"the power cable (the thick braided metal wire)"* → SAM 3 (`Sam3TrackerModel`) nhận box → mask nới 12 px |
| Tệp | `crop/` (khung bao mask + lề 16 px, xoay đúng 90° bằng `np.rot90` — không nội suy, độ phân giải gốc) · `bgfill/` (ngoài mask = xám 128) · `mask/` (8 bit) — **PNG không nén mất**, đường dẫn như gốc, đuôi `.png` · `boxes_qwen.json` · `cable_map_full.csv` (sha256 nguồn + 3 tệp mới, box, điểm SAM 3, diện tích, khung, cờ) · `cable_map_qa20.csv` |
| Kết quả | **882 / 882 có mask**; mask trung vị **15,9 %** ảnh (7,6–25,3 %); cờ `sam3_iou_lt_0.9`: **3** ảnh (đều `old_video_1` — cáp xa, iou 0,84–0,87; 2 `train_fit` → không vào bộ nhớ, 1 `train_dev` → báo riêng) |
| Kiểm mắt 20 ảnh | 19 / 20 đúng dây cáp; sai: ống thép f81744 (iou 0,70) — [ảnh ghép](../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/qa20_cable_mask.png) |

## Phép chia v3 (hồ sơ) (FID-011 v2.0, P0 ghi sổ 2026-10-17, Andy #564 / #566)
Mọi ảnh vào phép chia (18 miền: 13 lượt + 4 `old_video` + `old_defect_folder`); đơn vị = `physical_unit_id` (130 đơn vị lỗi, 689 đơn vị tốt; 287 cặp dHash 0 bit gộp); **đề thi = trọn `inspection_14`**; ảnh tốt vào bể hold `good_hold_frac` 0,15; dev = 20 % đơn vị train. Salt `linevue-split-v3-20261017`; `split/v3/manifest.json` sha256 `914ec86376057eff…`, `events.jsonl` `d1f388870a07c397…`, snapshot `f993e657e30acb14…`, config_hash `5583d55150092b05…`; `check_leaks` 0; loại 1 ảnh tốt (đệm khung).

| Vai trò | Ảnh lỗi (đơn vị) | Ảnh tốt (đơn vị) |
|---|---|---|
| train_fit | 587 (62) | 598 (414) |
| train_dev | 195 (23) | 143 (102) |
| hold → val + test chỉ số (½ / ½ theo lớp ở P3) | 348 (41) | 143 (97) |
| đề thi `inspection_14` | 120 (8) | 106 (75) |
| loại (đệm khung) | — | 1 |

## Ghi chú chất lượng (V0, `scripts/linevue_s0a_check.py`)
- **Trùng tuyệt đối:** 9 bộ (11 ảnh thừa). 6 bộ trong cùng một cụm `new_inspection` (khung cách 12, video lặp khung — vô hại cho phép chia) · 3 bộ trong `old_defect_folder` (`idx532 = 823`, `636 = 849`, `651 = 837`) → 39 ảnh chỉ 36 ảnh khác nhau. 0 bộ trùng vắt qua 2 tập.
- **Gần trùng (dHash 64 bit, chỉ báo cáo — chưa hiệu chỉnh, không đổi phép chia):** test (`inspection_14`) **không có** cặp gần trùng với train / hold ở ngưỡng 0, 2, 4 bit. hold–train: 73 cặp dHash 0 bit, **tất cả cùng lượt** (41 lỗi–lỗi, 31 good–good, 1 lỗi–good), khung cách 36–… (trung vị 729) → **dev không độc lập hẳn với train trong cùng lượt**: số trên dev chỉ là "trong các lượt đã thấy". dHash thô với cảnh cáp + thanh kẹp giống nhau → nhiều cặp có thể chỉ là cùng bố cục, chưa chắc cùng lỗi vật lý.
- 39 ảnh `old_defect_folder` cỡ khác (~1.650 × 930), 2 ảnh có viền đen; 200 ảnh `old_video` nền đất / xe / cây bụi khác lượt mới → hình ở [RPT-012 §2.2](../reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/README.md).
- `good` thưa hơn lỗi: 791 ảnh thành 543 nhóm (ít khung liền nhau).
- **Ảnh `good` nghi có lỗi** (FID-011 §6, Andy #538 — `scripts/linevue_good_suspects.py`, split v2): 71 / 791 ứng viên — **70** chỉ vì dHash ≤ 2 bit với một ảnh lỗi (dHash thô, phản ánh cùng bố cục cáp + thanh kẹp, **không** phải bằng chứng lỗi); **1** vì khung sát cụm lỗi cùng lượt (`inspection_05` f686 cách ảnh lỗi f670 16 khung, thuộc test). Ảnh ghép cặp: [figs/linevue_good_suspects_1…9.jpg](../reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/figs/) + danh sách `linevue_good_suspects.json`; phóng to dải cáp cặp f686 / f670: [linevue_good_suspect_zoom_insp05_f686.jpg](../reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/figs/linevue_good_suspect_zoom_insp05_f686.jpg). Claude xem 2 / 9 tấm + ảnh phóng to (V0 bằng mắt, không chuyên gia): **không thấy vết rõ** trên ảnh `good`; nhưng ảnh lỗi tham chiếu f670 cũng không thấy lỗi rõ ở dải cáp → lỗi LineVue có thể rất nhỏ / mờ, mắt thường trên ảnh thu nhỏ không đủ. Kiểm thật: S0-B — xem tay ảnh `good` có điểm bất thường cao nhất. **Andy #539:** vết trên ảnh **lỗi** f670 (dải phải cáp) là "sước nhẹ rất nhẹ, không ảnh hưởng chất lượng" → **ít nhất 1 ảnh `anomaly` mà theo Andy là đạt**; nhãn khách có thể là "khác thường" chứ không phải "lỗi chất lượng" — chờ James câu 1; chưa đổi nhãn nào. **Andy #540:** 4 ảnh lỗi ở tấm 3 (`inspection_04` f4396, `inspection_09` f5317 / f5326) "phân biệt rõ anomaly", f670 "khó phân biệt hơn" → ảnh `good` cặp với chúng **không đáng nghi**; độ rõ của lỗi trong nhãn `anomaly` trải từ rõ tới rất nhẹ (chấp nhận được) — cần ghi mức này khi người xem cụm (P2).
- **Nhóm vật lý lẫn nhãn** (2026-10-18, Andy #833 — phát hiện khi thử khô `lvl.label_audit` trên phép chia v4; script [LVL-DS-002/fig_mixed_groups.py](LVL-DS-002/fig_mixed_groups.py) → [mixed_groups.json](LVL-DS-002/mixed_groups.json)): **4 / 819 nhóm `physical_unit_id`** chứa cả ảnh `good` lẫn `anomaly`:
  | Nhóm | Tập | Good / anomaly | Cặp good–anomaly dHash trùng | Khoảng cách khung | Hình |
  |---|---|---|---|---|---|
  | `pu:inspection_04:a006` | `train_fit` | 2 / 7 | 2 | 7.625 / 7.631 | [ds002_mixed_pu_inspection_04_a006.jpg](LVL-DS-002/figs/ds002_mixed_pu_inspection_04_a006.jpg) |
  | `pu:inspection_09:a000` | `train_fit` | 7 / 17 | 5 | 2.832–3.108 | [ds002_mixed_pu_inspection_09_a000.jpg](LVL-DS-002/figs/ds002_mixed_pu_inspection_09_a000.jpg) |
  | `pu:inspection_09:a002` | `train_fit` | 1 / 79 | 1 | 9.658 | [ds002_mixed_pu_inspection_09_a002.jpg](LVL-DS-002/figs/ds002_mixed_pu_inspection_09_a002.jpg) |
  | (1 nhóm) | `hold` | — | — | — | **không đọc ảnh, không vẽ** (FID-014 §0; CA-026) |

  **Vì sao lẫn:** `manifest.physical_units` gộp (union-find) các cụm có cặp ảnh **dHash 64 bit trùng 0 bit**, kể cả cách xa nhau trong video. Ảnh good và ảnh anomaly cách nhau hàng nghìn khung nhưng **cùng bố cục** (cáp dọc + thanh kẹp ngang) thì trùng dHash → bị gộp chung một nhóm. **Claude xem cả 3 hình (V0 bằng mắt, không chuyên gia, ảnh thu nhỏ 640 px):** từng cặp gần như giống hệt về **bố cục**. `inspection_09:a000`: ảnh anomaly **có vết thấy được trên dải cáp** (f5317 vệt sáng giữa cáp, f5329 sợi tối gần đỉnh), ảnh good cùng bố cục cáp **đều, không thấy vết** → nhãn hai bên **khớp** với hình, nhóm bị gộp chỉ vì dHash. `inspection_04:a006`, `inspection_09:a002`: không thấy vết rõ ở cả hai bên trên ảnh thu nhỏ (lỗi LineVue có thể rất nhỏ — mục "Ảnh good nghi có lỗi" ở trên). Ảnh `inspection_09` f5317 / f5326 đã được Andy xem ở #540 ("phân biệt rõ anomaly").
  **Andy xem lại + khoanh (#834, [nguồn](../source/20261018_andy_nhom_lan_nhan.md) — V0 mắt Andy, chưa theo rubric khách):** `09_a000` — khoanh vết trên các ảnh ANOMALY ([hình](LVL-DS-002/figs/andy_khoanh_inspection_09_a000.png)), ảnh GOOD sạch → nhãn khớp · `09_a002` — **ảnh GOOD f71978 (`inspection_09:g046`) có vết defect**, ảnh ANOMALY f81636 cũng có vết ([hình](LVL-DS-002/figs/andy_khoanh_inspection_09_a002.png)) → **1 ảnh `good` nghi có lỗi** · `04_a006` — ảnh ANOMALY chỉ **xước rất nhẹ** (như f670 #539: có thể là "khác thường nhưng chấp nhận được"). **Đánh giá (Claude):** cơ chế gộp nhóm vẫn là dHash (không phải model phát hiện), nhưng mắt Andy cho **ít nhất 1 ca good nghi lỗi** (f71978 thuộc `train_fit` good, **không** nằm trong 58 ảnh để riêng → thuộc nhóm ảnh dựng bộ nhớ good của EXP-030 / 031 / 032) + 1 ca anomaly rất nhẹ → **ủng hộ** giả thuyết khách lẫn nhãn / ranh giới mơ hồ của FID-014; **chưa đo được tỉ lệ** (3 nhóm do dHash gom, không phải mẫu ngẫu nhiên). Chưa đổi nhãn nào — quyết định Keep / Move theo rubric ở đợt kiểm nhãn (FID-014 §4).
  **Hệ quả:** (1) phép chia **chặt hơn** (gộp thừa, không tách) → không gây rò; (2) FID-014: nhóm lẫn nhãn xếp phía anomaly + cờ `mixed_label` (`label_audit.group_table`); 3 nhóm `train_fit` **đã lộ** (có hình) → vào `exposed.csv`, **ngoài quần thể Gold** (QĐ 45 b), vẫn được người xem ở đợt kiểm nhãn như mọi ảnh khác; (3) nhóm `hold`: không xử lý.

## Báo cáo dữ liệu tổng + sự thật theo người (Andy #1636, V0 2026-10-24)
Báo cáo đầy đủ (ngoài git): `projects/linevue/data/LINEVUE_DATA_REPORT.md` + **`LINEVUE_DATA_TABLE.xlsx`** (bảng Excel duy nhất) + `linevue_data_inventory.json` (2.230 dòng: vai trò v4 · thư mục khách · bộ người đã xét · sự thật) + `linevue_data_summary.json`, sinh bằng `projects/linevue/data/linevue_data_report.py`.
- **Bản chụp CVAT mới nhất** (Andy #1643, `projects/linevue/data/cvat_snapshot/20261025T0100Z/`, task 32–35 / 37–39, sha256 trong `index.json`) → mọi nhãn người gom ở `projects/linevue/data/labels/human_labels_all.jsonl` (box, mã `set` + `task_id`) + `human_images_all.csv` (ảnh, trạng thái quy đổi); mỗi task một thiết kế nhãn → bảng quy đổi `LINEVUE_DATA_REPORT.md` §4. Bản pull cũ giữ nguyên (khoá GT3 122 box).
- **Người đã xét 140 / 2.230 ảnh (6 %)**: GT3 24 (22 có vết · 2 không · 132 box) · gold_dev 50 (xác minh đề xuất, GT2 247 vết) · task 39 47 / 141 (38 có vết · 8 lành · 1 không chắc · 164 box) · s1b002 20 (16 · 4); s1b001 (task 34) dở — không dùng; handover50 khoá.
- **Thư mục khách ≠ sự thật**: thư mục "good" đã xét → **77 có vết** / 12 không vết / 2 tin yếu · "anomaly" → 47 có vết / **2 không vết**.
- Ảnh lành chắc dùng được (`train_fit`): **12**; kho B0 526 "good" chưa xác nhận.
- **Sổ mục đích (QĐ 118):** `projects/linevue/data/labels/image_purpose.json` — 140 ảnh người đã xét, mỗi ảnh một mục đích: 64 được học (nhãn train / ảnh mẫu 53 · kho + ảnh âm 7 · ảnh âm 4) · 76 để dành (thước GT3 22 + 4 lành · thước dev 48 · hiệu chỉnh 1 · loại tạm 1).
- **Vai trò dùng (Andy #1638)** — gold tách riêng, sổ `DATA_ROLES_SET` đè phép chia v4: train_fit 1.283 · train_dev còn **246** (đã bị model chạy / đề xuất → không sạch) · **gold_dev 50** · hold còn **400** · **GT3 24** · test 226 · loại 1. Ảnh vật lý vẫn chung thư mục.
- Số trên theo bản chụp CVAT mới nhất; bản khoá cũ: GT3 122 box · task 39 151 box (RPT-028 §9.20, CA-055).

## Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.7 | 2026-10-24 | Andy #1636: mục "Báo cáo dữ liệu tổng" — 137 ảnh người đã xét, thư mục khách ≠ sự thật (74 / 88 "good" có vết), ảnh lành chắc 12; báo cáo + CSV ở `projects/linevue/data/` |
| v0.6 | 2026-10-18 | Andy #834 khoanh 2 hình: `09_a002` ảnh GOOD f71978 có vết defect (1 good nghi lỗi, thuộc bộ nhớ good), `04_a006` anomaly xước rất nhẹ → ủng hộ giả thuyết lẫn nhãn FID-014, chưa đo tỉ lệ; 2 ảnh khoanh lưu `figs/andy_khoanh_*.png` |
| v0.5 | 2026-10-18 | Andy #833: ghi chú **4 nhóm vật lý lẫn nhãn** (3 `train_fit` có hình + `mixed_groups.json`, 1 `hold` không đọc) — do gộp dHash 0 bit, chưa phải bằng chứng sai nhãn; 3 nhóm `train_fit` vào danh sách ảnh đã lộ (FID-014 §2.2); CA-026 |
| v0.4 | 2026-10-17 | Bộ chỉ dây cáp `LineVue_v1_cable` (EXP-022 S0, Andy #658 / #662): 882 ảnh, crop + thay nền + mask PNG không nén mất, sổ sha256, 3 ảnh cờ; CA-021 |
| v0.1 | 2026-10-17 | Bản đầu — FID-011 S0-A (Andy #528 duyệt, #534): manifest + nhóm ứng viên + phép chia v1 + kiểm trùng / gần trùng |
| v0.3 | 2026-10-17 | Phép chia v3 = bản dùng (FID-011 v2.0 P0): mọi ảnh, đề thi `inspection_14`, ảnh tốt 15 % vào hold, dev trong train |
| v0.2 | 2026-10-17 | Phép chia v2 (FID-011 v1.1, Andy #537): đơn vị lỗi vật lý tạm, 94 đơn vị lỗi; so v1 / v2 |
