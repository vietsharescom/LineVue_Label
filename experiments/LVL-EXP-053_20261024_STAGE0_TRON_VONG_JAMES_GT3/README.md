# LVL-EXP-053 — Stage 0 (cold start) trọn vòng theo slide James trên LineVue: ô 1 → 5, hai nguồn nháp, chấm box · mask · OBB · tên trên GT3, ghi quyết định ô 5 vào sổ
ID: LVL-EXP-053 | Version: v0.1 | Status: DRAFT | Date: 2026-10-24
Truy vết: **[FID-018](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) (DRAFT — EXP này chạy sau khi FID-018 APPROVED)** · slide James 1 ô 1–5 ([1.jpg](../../docs/records/source/20261009_james_slides/1.jpg)) → SRS-CS-001…010 · [FID-002](../../docs/features/LVL-FID-002_20261011_PROJECT_CLASS.md) (lớp) · FID-003 (gold) · FID-004 (SAM 3 → OBB) · FID-005 (good enough) · [FID-012](../../docs/features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3 (Stage 0 LineVue) · [FID-015](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v1.0 (anchors — nhánh A) · [FID-017](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) v1.9 (GPT S2 + bản đồ) · [FID-008](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.5 (sổ pipeline) · QĐ 113 / 116 / 117 / 118 · [RPT-028](../../docs/records/reports/LVL-RPT-028_20261024_DANH_GIA_TONG_HOP_GPT_SAM3_VA_CAI_TIEN/README.md) §9.13 / §9.15 / §9.21 · CT-067 / CT-068
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-053 -- python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/exp053.py <bước>` | Phần nặng: `runs/LVL-EXP-053/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Lần đầu chạy **một cấu hình khoá** qua **đủ ô 1 → 5** của slide 1 trên LineVue, chấm **đủ 4 đầu ra** (box · mask · OBB · tên lỗi) trên **thước độc lập GT3**, và **ghi quyết định ô 5 vào sổ có số** — thay cho lần đi ô 5 cũ (QĐ 79, nháp Qwen F1 ~0,01 — RPT-028 §9.7) |
| Vì sao | Chưa EXP nào đánh giá Stage 0 trọn vòng đúng yêu cầu (RPT-028 §9.13); GPT + SAM 3 chưa chấm trên GT3 (CT-067); mask / OBB LineVue chưa có thước (CT-068) |
| Dữ liệu | thử = **GT3** (task 38, 24 ảnh vẽ mù; bản **v1.1 = 132 box** — chờ Andy chốt, báo kèm bản khoá 122) · ảnh mẫu = sổ mục đích QĐ 118 `nhan_train+anh_mau` (53 ảnh `train_fit`) · không dùng gold_dev làm ảnh mẫu, không đụng `inspection_14` |
| Nguồn nháp (ô 3) | **N1 GPT S2** (cắt dải cáp ×2, như EXP-038) · **N2 local** S4 + S5 + cổng Qwen top 3 (QĐ 113) |
| Chỉ số | box P / R / F1 @ IoU 0,3 **và** ghép tâm (CA-051) · % mask đạt · % OBB đạt (Andy đánh dấu) · tên top-1 / top-3 · báo nhầm / ảnh lành · USD · giây / ảnh |
| Chi phí (V3) | ~0,3 USD (N1) · < 1 giờ GPU · **Andy ~20–30 phút** đánh dấu mask / OBB · 0 công vẽ |
| Kết quả / Ổn chưa | (chưa chạy) — §2 |

## 1. Đi từng ô slide 1
| Ô | Việc trong EXP | Dữ liệu / cấu hình (khoá trước) | Ra |
|---|---|---|---|
| ① Define class | **chỉ prompt + anchors** (slide: type · anchors · prompts; Andy #1662): tìm vùng **một lớp "vết"** (không phụ thuộc danh sách lớp) · gọi tên trong danh sách lớp đề xuất **crushed · long scratch · deposit · `khác`** (RPT-028 §9.22 — chờ Andy; báo kèm 8 lớp cũ để so) · mỗi lớp = tên + câu mô tả + ảnh mẫu từ 53 ảnh `nhan_train+anh_mau` | `projects/linevue/data/labels/image_purpose.json` | Class Card dùng trong lần chạy (ghi `definition_version`) |
| ② Gold set | GT3 v1.1 (132 box) — sổ `f85_v1`, `role = gold_dev`; bản khoá 122 báo song song | `projects/linevue/data/labels/human_images_all.csv` (set GT3) | — |
| ③ VLM / nguồn tìm vật | N1 chạy mới trên 24 ảnh · N2 **dùng lại** dự đoán đã có (EXP-044 §4d), không chạy lại | N1 `gpt-6.1-sol`, prompt khoá · N2 S4 bộ nhớ cố định + S5, 3 vùng / nguồn, cổng Qwen | box nháp + điểm |
| ④ SAM 3 → mask → OBB | SAM 3 (chế độ khoá QĐ 87) từ **box N1 + N2** và từ **box Andy** (mask "trần") → `obb_from_mask` · **gọi tên** bằng ảnh mẫu nhánh A (DINOv2-small E-crop0 \| S-knn, EXP-034) | — | mask · OBB · top-3 tên cho mọi box |
| (kiểm) | task CVAT **đánh dấu**: mỗi mask / OBB → `dat` / `khong_dat` (không vẽ lại — QĐ 114) | Andy | nhãn đạt / không |
| ⑤ Good enough? | chấm 4 đầu ra × 2 nguồn trên GT3 → **ghi sổ ô 5 theo lớp** (`decide.record`, có số) | luật §2 | `SCORED` → `STAGE1_WITH_DRAFTS` / `STAGE1_FROM_SCRATCH` + nguồn nháp được chọn |

## 1b. Class Card LineVue v2 (QĐ 119) — **ĐÃ GHI** vào `configs/projects/linevue.project.yaml` (Andy #1676, 2026-10-24); nội dung dưới là bản tóm tắt
Khuôn 3 tầng (RPT-028 §9.22–§9.23): vật cần kiểm · prompt tìm lỗi (một câu mở) · lớp = tên + prompt + aliases + anchors. Định nghĩa crushed / deposit / long scratch / spaced theo Table S1 (EXP-037 §2b); deposit / discoloration mở rộng theo Andy #1669. Aliases lấy từ tên GPT thật (75 box gold_dev) + từ vựng chung; tên mơ hồ ("gouge", "abrasion", "scratch" trơn) **không** gán lớp nào — để ảnh mẫu quyết.

```yaml
domain: >                     # Andy #1675: cáp thành phẩm đã lắp trên trụ điện, theo dõi theo thời gian sử dụng
  installed overhead power-line cable, inspected over its service life (aging in the field) —
  typical defects: crushed spots, long scratches, deposits (paint, glue), discoloration / oxidation;
  bent or broken strands are rare (unlike factory / lab cables such as Hydro CableInspect-AD)
roi_prompt: "the power cable (the thick braided metal wire)"
detect_prompt: >
  This is an installed overhead power-line cable in service. Find every defect on the cable strands.
  Natural wear, light reflections, shadows and tree shade on the cable are NOT defects.
classes:
  - {class_id: crushed, definition_version: 2, type: [box],
     prompts: ["strands flattened or dented (deformed wire), short area of a few strands"],
     aliases: [crushed, crush, dent, dented strand, flattened strand, deformed strand, pinched strand, nick],
     anchors: "image_purpose.json muc_dich=nhan_train+anh_mau, lop=crushed"}
  - {class_id: long_scratch, definition_version: 2, type: [box],
     prompts: ["elongated abrasion running along the strands"],
     aliases: [long scratch, longitudinal scratch, surface scratch, deep scratch, scrape along strand],
     anchors: "… lop=long scratch"}
  - {class_id: spaced_strand, definition_version: 2, type: [box],
     prompts: ["gap between strands — strands separated / opened"],
     aliases: [spaced strand, strand gap, separated strand, opened strand, loose strand],
     anchors: "… lop=spaced strand"}
  - {class_id: deposit, definition_version: 2, type: [box],
     prompts: ["foreign material on the strand surface, including paint spots and glue / adhesive residue"],
     aliases: [deposit, foreign material, foreign object, debris, buildup, residue, contamination, paint spot, paint mark, glue, adhesive],
     anchors: "… lop=deposit"}
  - {class_id: discoloration, definition_version: 2, type: [box],
     prompts: ["color change of the metal: stains, oxidation / rust, peeling or flaking coating"],
     aliases: [discoloration, stain, oxidation, rust, corrosion, tarnish, peeling paint, flaking coating],
     anchors: "chưa có — cần gom từ train_fit"}
  - {class_id: other, definition_version: 2, type: [box],
     prompts: ["any other defect on the cable (welded, broken, bent strand, pit, raised rough area …)"],
     aliases: [welded strand, broken strand, bent strand, pit, pitting, raised, rough],
     anchors: "… lop in (other, welded strand, broken strand, bent strand)"}
non_defect:
  - {class_id: bong_ram, is_defect: false,
     prompts: ["shadow or tree shade falling across the cable"],
     aliases: [shadow, shade, dark band],
     anchors: "chưa có đủ — 2 ảnh task 35; gom 30–50 box ở lô M0",
     use: [loc_nhap_am, lop_nhieu_rfdetr, do_bao_nham], export: false}
```
Ghi chú: `dirt` / `dirty` **chưa** gán lớp (mơ hồ deposit ↔ bẩn nhẹ không phải lỗi) — để `other` + cờ người duyệt, chờ Andy. `type: [box]` (point đã bỏ — box hơn point); mask + OBB luôn ra ở ô 4, không khai.

## 2. Tiêu chí (chốt TRƯỚC khi chạy)
| Mục | Chốt |
|---|---|
| Chỉ số chính box | **ghép tâm** P / R / F1 (CA-051) — IoU 0,3 báo kèm · theo lớp crushed / long scratch / deposit |
| Mask / OBB | % đạt theo Andy, tách mask từ box Andy (trần) và từ box nháp |
| Tên | top-1 / top-3 trên box nháp trúng vết (lớp = lớp box Andy được trúng); mốc đoán lớp đông nhất |
| **Ô 5 — tín hiệu sớm** (QĐ 117) | nguồn **đi tiếp có nháp** nếu: precision ghép tâm ≥ precision của nguồn còn lại hoặc KTC chồng nhau (không thua rõ) **và** % mask đạt từ box nháp ≥ 50 % (đề xuất — Andy chốt). Không có ngưỡng F1 |
| **Ô 5 — xác nhận** | giờ công lô Stage 1 M0 (EXP sau): nháp nhanh hơn vẽ tay, chất lượng không kém → giữ YES; không → chuyển `STAGE1_FROM_SCRATCH` |
| So hai nguồn | hiệu ghép cặp (cùng 24 ảnh), KTC bootstrap theo ảnh — mô tả |
| Không làm | dò cấu hình trên GT3 · dùng GT3 train / làm ảnh mẫu · kết luận lớp hiếm · nhánh gọi tên B / C / D (ở EXP-052, chờ FID-015 v1.1) |
| Rủi ro ghi trước | GT3 24 ảnh → KTC rộng (±0,08 tổng, ±0,15 / lớp) · một người vẽ, tên lớp chưa kiểm · box DEC-001 mảnh · chung video với ảnh mẫu (lạc quan) · N2 đã chấm trên GT3 trước đây (EXP-044) — lần này thêm mask / OBB / tên, không đổi cấu hình |

## 3. Cách chạy (dự kiến)
| Bước | Máy | Việc |
|---|---|---|
| `prep` | CPU | đọc GT3 v1.1 + sổ mục đích + dự đoán N2 đã có; kiểm vai trò (ảnh mẫu chỉ `train_fit`) |
| `gpt --confirm-cost` | API | N1 trên 24 ảnh; in ước token trước |
| `sam3` | GPU | mask + OBB từ box N1 / N2 / Andy |
| `name` | GPU | gọi tên nhánh A cho mọi box |
| `push_mark` | CVAT | task đánh dấu mask / OBB (Andy) |
| `pull_mark` → `score` | CPU | **một lần** khi đủ đánh dấu → `results/score.json` + hình |
| `record` | sổ | ghi ô 5 theo lớp (`pipeline` `decide`) — chỉ sau khi Andy xem kết quả |

## 4. Andy cần duyệt
1. Kế hoạch này (→ code `exp053.py`).
2. GT3 v1.1 = 132 box (bản khoá 122 báo kèm).
3. Luật ô 5 tín hiệu sớm (§2) — đặc biệt mốc "% mask đạt ≥ 50 %".
4. ~0,3 USD cho N1 (đã ok ở CT-067).
5. ~~4 lớp~~ → **Class Card v2 §1b** theo QĐ 119: 6 lớp lỗi + `bong_ram` (không lỗi) + aliases + prompt — duyệt bản nháp để ghi vào `configs/projects/linevue.project.yaml`. Lưu ý: discoloration **chưa có nhãn / ảnh mẫu** và GT3 có thể chưa vẽ ố màu → chấm discoloration chỉ sau khi Andy bổ sung GT3 (RPT-028 §9.23).

## 5. Kết quả
(chưa chạy)

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-24 | Nháp đầu (Andy #1661 "đang nói chuyện fid thử nghiệm full pipeline stage 0 james") — gom RPT-028 §9.15 thành README; nhánh gọi tên chỉ A (FID-015 v1.0) |
