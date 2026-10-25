# LVL-EXP-053 — Stage 0 (cold start) trọn vòng theo slide James trên LineVue: ô 1 → 5, bốn nguồn nháp, chấm box · mask · OBB · tên trên GT3 v1.3, ghi quyết định ô 5 vào sổ
ID: LVL-EXP-053 | Version: v0.3 | Status: APPROVED | Date: 2026-10-25
Truy vết: **[FID-018](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) v1.2 APPROVED** (QĐ 129) · slide James 1 ô 1–5 ([1.jpg](../../docs/records/source/20261009_james_slides/1.jpg)) + slide 3 mục 2 → SRS-CS-001…010 · SRS-P1-001 / 002 / 004 · [FID-015](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v1.0 (anchors nhánh A) · [FID-017](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) v1.9 (GPT S2 + bản đồ) · [FID-008](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.5 (sổ pipeline) · FID-004 (SAM 3 → OBB) · FID-005 (good enough) · QĐ 113 / 117 / 118 / 120–129 · CONS-041 / RPT-029 · CT-067 / CT-068
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-053 -- python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/exp053.py <bước>` | Phần nặng: `runs/LVL-EXP-053/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Lần đầu chạy **một cấu hình khoá** qua **đủ ô 1 → 5** slide 1 trên LineVue, chấm **đủ 4 đầu ra** (box · mask · OBB · tên lỗi) trên **thước dev khoá GT3 v1.3**, ghi **ô 5 tín hiệu sớm** vào sổ có số — thay lần ô 5 cũ không căn cứ (QĐ 79, RPT-028 §9.7) |
| Vì sao | Chưa EXP nào đo Stage 0 trọn vòng (RPT-028 §9.13); GPT + SAM 3 chưa chấm trên GT3 (CT-067); mask / OBB LineVue chưa có thước (CT-068); gọi tên bằng ảnh mẫu chưa thử trên LineVue |
| Dữ liệu (§1) | thử = **GT3 v1.3** (24 ảnh / 262 box, QĐ 128) · kèm v1.2 (121 box chung) · ảnh mẫu = sổ mục đích `nhan_train+anh_mau`: **A-cũ 53 ảnh** vs **A-mới 112 ảnh** (+ lô tăng mẫu 60) |
| Nguồn nháp (ô 3) | **N0** Qwen A11_vote2 · **N1-P0** GPT S2 câu mở trơn · **N1-P1** GPT S2 + `detect_prompt` · **N2** S4 + S5 + cổng Qwen (dùng lại EXP-044) · **N3** = N1-P1 ∪ N2 |
| Chỉ số | ghép tâm P / R / F1 (chính) + IoU 0,3 · số nháp / ảnh · % mask đạt · % OBB đạt (Andy đánh dấu) · tên predicted-box + oracle-box (top-1 / top-3, macro) · báo nhầm trên bóng · USD · giây / ảnh |
| Chi phí (V3) | GPT 2 nhánh × 24 ảnh **~0,6 USD** (Andy ok QĐ 121 (3)) · GPU < 1–1,5 giờ · **Andy ~20–30 phút** đánh dấu mask / OBB · 0 công vẽ |
| Ra | `PILOT_WITH_DRAFTS` (+ nguồn) / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` — **tín hiệu sớm trên thước dev khoá**, chưa phải YES chính thức (YES / NO sau lô M0) |
| Kết quả | (chưa chạy) — §9 |

## 1. Dữ liệu (khoá — kiểm sha256 ở bước `prep`; số V0 từ tệp 25/10)
| Vai trò | Bộ | Ảnh / box | Tệp (ngoài git) | Luật |
|---|---|---|---|---|
| **Thước chính** | GT3 **v1.3** (CVAT task 40, đóng băng 25/10 17:17 UTC) | 24 / **262** (255 lỗi + 7 shadow; 1 box `unsure`) | `projects/linevue/data/labels/gt3_v1_3.json` sha256 `d4150b19…` · sổ `gt3_changes_v1_3.csv` `35295479…` | vai trò gold_dev khoá (sổ `f85_v1`, `hold`) — **không dò cấu hình, không train, không làm ảnh mẫu** |
| Thước kèm | GT3 **v1.2** | 24 / 138; **121 box `box_id` chung** với v1.3 | `gt3_v1_2.json` `97dd9ca7…` | chỉ định vị (1 lớp), nối số cũ EXP-044 (v1.0 122 box) |
| Ảnh mẫu **A-cũ** | `nhan_train+anh_mau` từ s1b002 (15) + task 39 (38) | **53** ảnh | `projects/linevue/data/labels/image_purpose.json` + box `labels/human_labels_all.jsonl` (cột `lop_v15`) | chỉ `train_fit`; mold / discoloration / shadow **0 ảnh mẫu** → `unsupported_class` |
| Ảnh mẫu **A-mới** | A-cũ + lô tăng mẫu task 41 + 42 (59) | **112** ảnh / 679 box | như trên + `labels/m0_rare_labels.json` | crushed 250 / 80 · long_scratch 145 / 65 · mold 147 / 37 · deposit 57 / 31 · other 31 / 17 · discoloration 13 / 13 · welded 15 / 9 · shadow 21 / 15 (box / ảnh) |
| Báo nhầm ảnh lành | `do_bao_nham_gold` | 3 (GT3 1 + gold_dev 2) | `image_purpose.json` | **chỉ mô tả** (quá ít — chờ D5) |
| Không dùng | gold_dev 50 · hold còn lại · `inspection_14` · handover50 | — | — | gold_dev chỉ dùng để chọn luật gộp N3 nếu cần (§3) |

**Kiểm rò ô ① (V0, sheet `FID018_du_lieu`):** ảnh mẫu A-mới ∩ GT3: chung ảnh **0** · chung `group_id` **0** · chung video **12 / 13** → mọi số gọi tên ghi "**có thể lạc quan**"; báo riêng box ở video có / không có ảnh mẫu.
**Lưu ý dữ liệu:** bộ cũ (task 39, s1b002) vẽ trước QĐ 125 → `deposit` A-cũ **còn lẫn mốc** (không tách lại được) · GT3 v1.3 nhãn ghi ontology 1.4 (`bong_ram`, `spaced_strand` 2 box) → đọc qua `label_renames` (bong_ram → shadow) + `ontology_map_1_0_to_1_1` (spaced_strand → other) · 140 box v1.3 thêm đều ghi `ontology` (17 crushed / long_scratch có thể là sót — V3).

## 1b. Class Card (ô ①) — dùng nguyên `configs/projects/linevue.project.yaml`, không chép lại
`class_card.ontology_version: "1.5"` (QĐ 120–127) · **7 lớp lỗi**: crushed · long_scratch · deposit (sơn · keo · băng dính) · mold · discoloration · welded_strand · other (+ spaced cũ) · **`non_defect: shadow`** (cũ `bong_ram`) · `domain` = cáp trên không đã lắp, lão hoá ngoài trời (môi trường · hư hại khi sử dụng) · `detect_prompt` có câu "shadows and tree shade … are NOT defects". Run record ghi `ontology_version` + `config_hash` khối `classes` / `non_defect` + danh sách `anchor_ids` (A-cũ / A-mới) — đổi bất kỳ → chạy lại phần tên, ghi bản mới.

## 2. Đi từng ô slide 1
| Ô | Việc trong EXP | Ra |
|---|---|---|
| ① Define class | đọc Class Card v2 + `validate_project` · alias một nghĩa không trùng giữa lớp · anchors chỉ `train_fit` · kiểm rò (§1) | Class Card khoá (`config_hash`) + bảng rò |
| ② Gold set | đọc GT3 v1.3 + v1.2, kiểm sha256 · quy lớp v1.5 · đánh dấu `unsure` (1 box) = vùng **ignore**, `shadow` (7) = **nuisance** | thước trong bộ nhớ |
| ③ Nguồn tìm vật | N0 / N1-P0 / N1-P1 chạy mới trên 24 ảnh · N2 **dùng lại** dự đoán EXP-044 §4d (`runs/LVL-EXP-044/f85_props_s45.json` + `qwen_f85_s45.jsonl`, không chạy lại) · N3 gộp (§3) | box nháp + điểm + `source` |
| ④ SAM 3 → mask → OBB → tên | SAM 3 **cùng chế độ QĐ 87 cho mọi nguồn** từ box nháp mỗi nguồn **và** từ box Andy (trần) → `obb_from_mask` → gọi tên C0 / C1 (§4) | mask · OBB · top-3 `class_id` + trạng thái |
| (kiểm) | task CVAT đánh dấu `dat` / `khong_dat` **riêng mask và riêng OBB** (không vẽ lại — QĐ 114) · thử xuất / nhập CVAT một vòng box + mask + OBB + `class_id` | nhãn đạt · round-trip OK / lỗi |
| ⑤ Good enough? | chấm §5 → `decide.record` **thời điểm A** (sau GT3) | `PILOT_*` / `TECH_INCONCLUSIVE` |

## 3. Nguồn nháp + luật gộp (khoá TRƯỚC khi chạy — FID-018 §3.2 ô ③)
| Nguồn | Cấu hình khoá | Ngân sách nháp / ảnh |
|---|---|---|
| ~~**N0** Qwen tự tìm~~ **HOÃN (QĐ 131)** — EXP-041 gắn cứng gold_dev (sửa + 4 lượt GPU), A11_vote2 F1 0,194 dev, QĐ 109 Qwen không phải nguồn tìm vùng, N2 đã có Qwen xếp hạng | Qwen3-VL-4B **A11_vote2** (tốt nhất 13 cấu hình EXP-041 — định nghĩa trong `exp041.py` thang A0–A11, số ở `results/ladder.md`), một lần — báo công bằng nhánh tại chỗ (slide 3 mục 2) | như cấu hình (không cắt) |
| **N1-P0** GPT S2 | `gpt-6.1-sol`, cắt dải cáp ×2 (như EXP-038), **câu mở trơn** (không mô tả lỗi, không câu loại trừ) | không cắt |
| **N1-P1** GPT S2 | như N1-P0, **chỉ đổi prompt** = `detect_prompt` Class Card (câu mở + câu bóng + mô tả lỗi trong `domain`) | không cắt |
| **N2** local | S4 (bộ nhớ cố định `runs/LVL-EXP-046/s4_B0_memory.pt`) + S5 + cổng Qwen (QĐ 113) — **dự đoán EXP-044 §4d** | top 3 / ảnh (QĐ 113) |
| **N3** = N1-P1 ∪ N2 | **luật gộp (đề xuất — Andy chốt, không chỉnh sau khi xem GT3):** box N2 có **tâm rơi trong box N1-P1 hoặc IoU ≥ 0,3** với box N1-P1 → cùng một vết: giữ **hình học N1-P1**, `source = both` · còn lại giữ nguyên với `source` N1 / N2 · không gộp hai box cùng nguồn | tổng N1-P1 + N2 sau bỏ trùng |

- Mọi nguồn báo **số nháp phải duyệt / ảnh** (trung bình + max) cạnh P / R.
- Hiệu **P1 − P0** = tác dụng gộp của mô tả lỗi + câu loại trừ bóng, **không** quy riêng cho câu bóng (W6). P1 không hơn P0 → giữ P0 cho vòng sau.
- Luật gộp N3 không dò trên GT3; nếu Andy muốn chọn ngưỡng IoU thì chọn trên gold_dev 50 (dự đoán EXP-044 có sẵn), ghi trước khi `score`.

## 4. Gọi tên (ô ④) — hai chế độ (FID-018 W3)
| Chế độ | Làm | Đo |
|---|---|---|
| **(i) predicted-box** = đường thật pipeline | box nháp mỗi nguồn → SAM 3 → OBB → **C0** → ghép GT3 v1.3 (§5) | **TP đúng cả vị trí lẫn lớp** · recall theo lớp · **tỉ lệ annotation hoàn chỉnh đạt** (box trúng + mask đạt + OBB đạt + lớp đúng) |
| **(ii) oracle-box** = chẩn đoán gọi tên | trên **box Andy GT3 v1.3** (255 box lỗi, bỏ shadow / unsure): **C0** DINOv2-small kNN E-crop0 \| S-knn (FID-015 nhánh A, EXP-034) · **C1** logistic cân lớp trên cùng vector (C = 1, seed 0, không dò) · **đường K** 1 / 3 / 5 / 10 / tất cả ảnh mẫu / lớp (mỗi mức chọn ảnh mẫu trải nhiều video, khác `group_id` nếu đủ, seed 0) · **A-cũ vs A-mới** | top-1 / top-3 · **macro** (trung bình đều các lớp) · ma trận nhầm · tỉ lệ `unsupported_class` / `uncertain` / `needs_visual_classification` · mốc đoán lớp đông nhất · **xáo nhãn ảnh mẫu** (sanity) |

- kNN / logistic **chỉ học từ `anchor_ids` đã khoá** (không ảnh GT3, không gold_dev). Lớp không có ảnh mẫu trong bộ đang dùng → `unsupported_class` (A-cũ: mold · discoloration · shadow).
- Tên tự do N1 quy về `class_id` theo 4 trạng thái (FID-018 §2 — luật trong code, `class_card.normalize_name` = alias **tầng 1** exact + cụm trong câu) → so với C0. **Tầng 2 fuzzy / tầng 3 LLM semantic để sau (QĐ 131)** — EXP-053 báo tỉ lệ `other_flag` / `needs_visual_classification` để quyết có cần fuzzy không.
- K = "tất cả" là số chính; các mức K khác chỉ mô tả, **không chọn K trên GT3**.

## 5. Chấm (khoá TRƯỚC khi chạy)
| Mục | Luật |
|---|---|
| Ghép box | **ghép tâm một – nhiều** (CA-051, như EXP-044 `f85_loose`; `stage0_e2e.touch`): chạm = tâm nháp trong box Andy **hoặc** tâm box Andy trong nháp · P = tỉ lệ nháp chạm ≥ 1 vết · R = tỉ lệ vết được ≥ 1 nháp chạm = số chính · IoU 0,3 ghép 1 – 1 Hungarian (`region_score`) báo kèm |
| `unsure` (1 box) | vùng **ignore**: không tính FN; nháp ghép vào không tính TP / FP |
| `shadow` (7 box) | **nuisance**: không phải vết → không tính FN; nháp ghép vào **không** TP, đếm riêng "**báo nhầm trên bóng**" |
| Định vị | 1 lớp `defect` gộp · số chính trên **v1.3** · kèm **v1.2** (121 box chung) · KTC 95 % bootstrap theo `group_id` (2.000 lần, seed 0 — như EXP-044) · so nguồn bằng hiệu ghép cặp cùng 24 ảnh |
| Theo lớp | chỉ **mô tả**; kết luận được: crushed · long_scratch · mold · deposit · **không kết luận** discoloration (4 box) · welded (3) · other · shadow |
| Mask / OBB | % `dat` Andy đánh dấu, **tách mask / OBB**, tách box Andy (trần) / box nháp mỗi nguồn · không dùng mIoU với mask SAM 3 làm gold |
| Báo nhầm | box / ảnh trên ảnh không lỗi (1 ảnh GT3 — mô tả) + trên shadow |
| Chi phí | USD / ảnh (token thật) · GPU giây / ảnh |

## 6. Ô 5 — tín hiệu sớm (thời điểm A; FID-018 §4 A)
- Quyết **theo gộp** (1 lớp), theo lớp chỉ mô tả; 24 ảnh: KTC ~±0,08 gộp, ±0,15–0,19 / lớp.
- **`PILOT_WITH_DRAFTS` + nguồn**: nguồn có nháp được chọn khi **precision và recall ghép tâm đều không thua rõ** các nguồn còn lại ("thua rõ" = KTC 95 % của hiệu không chứa 0); nhiều nguồn ngang nhau → chọn nguồn ít **nháp phải duyệt / ảnh** hơn, rồi rẻ hơn. "≥ 50 % mask đạt" = **tín hiệu phụ**, không phải cổng cứng.
- **`PILOT_MANUAL`** (đề xuất — Andy chốt): mọi nguồn có **precision ghép tâm < 0,5** (hơn nửa nháp là sai → người tốn công xoá) **hoặc** recall ghép tâm < 0,2.
- **`TECH_INCONCLUSIVE`**: không thuộc hai trường hợp trên (KTC chồng nhau, không nguồn nào rõ) → vẫn chạy M0 **chẩn đoán** với nguồn khoá, không gọi là triển khai.
- Thời điểm B (sau lô M0) → `STAGE1_WITH_DRAFTS` / `STAGE1_FROM_SCRATCH` / `INCONCLUSIVE` — **ngoài EXP này**.

**Luật báo cáo** (FID-018 §4): ghi "**tín hiệu sớm trên thước dev khoá**" · mọi bảng ghi bản thước (v1.3 / v1.2) + `ontology_version` + `config_hash` · không so recall v1.3 thẳng với số cũ v1.0 / v1.2 · số gọi tên "theo ontology v1.5 nội bộ", "có thể lạc quan — chung video 12 / 13" · oracle-box là chẩn đoán, số pipeline là predicted-box · không tuyên bố nguồn A > B khi KTC chồng nhau · không đưa số Hydro làm kỳ vọng · F1 @ IoU 0,3 thấp là bình thường (box DEC-001 mảnh) → luôn kèm ghép tâm.

## 7. Cách chạy (code viết sau khi Andy duyệt README)
| Bước | Máy | Việc | Ra (`runs/LVL-EXP-053/`) |
|---|---|---|---|
| `prep` | CPU | kiểm sha256 thước + Class Card `config_hash` · dựng A-cũ / A-mới `anchor_ids` · bảng rò · nạp dự đoán N2 | `prep.json` |
| `n0` | GPU | Qwen A11_vote2 trên 24 ảnh | `n0.jsonl` |
| `gpt --confirm-cost` | API | N1-P0 + N1-P1 trên 24 ảnh; in ước token / USD trước, dừng nếu > 1 USD | `n1_p0.jsonl` · `n1_p1.jsonl` |
| `merge` | CPU | N3 theo luật §3 | `n3.jsonl` |
| `sam3` | GPU | mask + OBB từ box mọi nguồn + box Andy | `masks/` · `obb.json` |
| `name` | GPU | C0 / C1 · A-cũ / A-mới · đường K · predicted-box + oracle-box | `names.json` |
| `push_mark` / `pull_mark` | CVAT | task đánh dấu mask / OBB (Andy ~20–30 phút) + round-trip | `mark.json` |
| `score` | CPU | **một lần** khi đủ đánh dấu → bảng + hình | `results/score.json` · `figs/` |
| `record` | sổ | `decide.record` thời điểm A — chỉ sau khi Andy xem kết quả | sổ pipeline |

**Code đi kèm (FID-018 §5):** `src/lvl/stage0_e2e.py` (mới — nối ô 3 → 5, luật gộp, chấm predicted-box) · `src/lvl/class_card.py` (quy alias 4 trạng thái, `unsupported_class`) · `src/lvl/decide.py` (**thêm trạng thái** `PILOT_WITH_DRAFTS` / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` thời điểm A; hiện chỉ có `STAGE1_WITH_DRAFTS` / `STAGE1_FROM_SCRATCH`) · `tests/test_lvl_stage0_e2e.py` (không GPU / API).

## 8. Andy cần duyệt
1. Kế hoạch này → Claude viết code + test, rồi chạy `prep` → `score`.
2. **Luật gộp N3** (§3): tâm trong box **hoặc** IoU ≥ 0,3, giữ hình học N1-P1.
3. **Luật `PILOT_MANUAL`** (§6): precision ghép tâm < 0,5 hoặc recall < 0,2 ở mọi nguồn (đề xuất mới, FID chưa có số).
4. Tiền GPT ~0,6 USD (đã ok QĐ 121 (3)) — trần dừng 1 USD.
5. So ảnh mẫu A-cũ (53) vs A-mới (112) — A-cũ `deposit` lẫn mốc, chấp nhận ghi chú thay vì sửa nhãn cũ?

## 9. Kết quả
(chưa chạy)

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-25 | **APPROVED** (QĐ 130 — Andy #1768 "ĐỒNG Ý DUYỆT VÀ CODE", cả 5 mục §8) + QĐ 131 (#1770): **N0 hoãn** · alias tầng 2 / 3 để sau · gọi tên = ontology v1.5 + Class Card + anchors. **Sửa khi code (Claude, cần Andy xem):** §5 ghép tâm đổi thành **một – nhiều như EXP-044 `f85_loose`** (CA-051: tâm nháp trong box Andy hoặc tâm box Andy trong nháp; P = nháp chạm ≥ 1 vết, R = vết được ≥ 1 nháp chạm) thay "1 – 1 tham lam" ghi nhầm ở v0.2 — để số so được với EXP-044 · bootstrap theo **`group_id`** như EXP-044 (v0.2 ghi "theo ảnh") · N1 dùng đường S2 chính thức `gpt_region` (FID-017 F2: cấu hình đọc từ bản ghi EXP-038, cache, trần tiền, lọc "cả cáp" + NMS); bước `gpt` cần giá token `{in_per_mtok, out_per_mtok}` (không đoán giá) |
| v0.2 | 2026-10-25 | Viết lại theo **FID-018 v1.2 APPROVED** (Andy #1767 "cập nhật luôn EXP-053 … CẢ PPHẦN NÀY EXP-053 README v0.2" — QĐ 129): thước chính **GT3 v1.3** 262 box (QĐ 128) + v1.2 kèm · ontology **v1.5** (7 lớp + shadow; Class Card dùng yaml, bỏ khối yaml chép tay v0.1) · ảnh mẫu **A-cũ 53 vs A-mới 112** · nguồn **N0 / N1-P0 / N1-P1 / N2 / N3** + luật gộp + ngân sách nháp · gọi tên **predicted-box + oracle-box**, C0 / C1, đường K, macro · `unsure` = ignore, `shadow` = nuisance · ô 5 thời điểm A (`PILOT_*` / `TECH_INCONCLUSIVE`) · bước chạy + code đi kèm |
| v0.1 | 2026-10-24 | Nháp đầu (Andy #1661 "đang nói chuyện fid thử nghiệm full pipeline stage 0 james") — gom RPT-028 §9.15 thành README; nhánh gọi tên chỉ A (FID-015 v1.0) |
