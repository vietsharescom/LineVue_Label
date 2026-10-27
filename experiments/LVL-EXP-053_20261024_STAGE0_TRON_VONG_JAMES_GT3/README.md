# LVL-EXP-053 — Stage 0 (cold start) trọn vòng theo slide James trên LineVue: ô 1 → 5, bốn nguồn nháp, chấm box · mask · OBB · tên trên GT3 v1.3, ghi quyết định ô 5 vào sổ
ID: LVL-EXP-053 | Version: v0.5 | Status: APPROVED | Date: 2026-10-27
Truy vết: **[FID-018](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) v1.2 APPROVED** (QĐ 129) · slide James 1 ô 1–5 ([1.jpg](../../docs/records/source/20261009_james_slides/1.jpg)) + slide 3 mục 2 → SRS-CS-001…010 · SRS-P1-001 / 002 / 004 · [FID-015](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v1.0 (anchors nhánh A) · [FID-017](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) v1.9 (GPT S2 + bản đồ) · [FID-008](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.5 (sổ pipeline) · FID-004 (SAM 3 → OBB) · FID-005 (good enough) · QĐ 113 / 117 / 118 / 120–129 · CONS-041 / RPT-029 · CT-067 / CT-068
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-053 -- python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/exp053.py <bước>` | Phần nặng: `runs/LVL-EXP-053/` (ngoài git)

## 0. Tóm tắt (đã chạy lần A box + tên — 25/10; **lần B mask / OBB KHÔNG làm — QĐ 155** (27/10): 140 / 188 mục task 43 là nháp nguồn cũ GPT / bản đồ đã thay bằng RF-DETR (QĐ 152); chất lượng SAM 3 đo ở D3 / EXP-057 trên nháp RF-DETR; task 43 giữ trên CVAT)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Lần đầu chạy **một cấu hình khoá** qua **đủ ô 1 → 5** slide 1 trên LineVue, chấm **đủ 4 đầu ra** (box · mask · OBB · tên lỗi) trên **thước dev khoá GT3 v1.3**, ghi **ô 5 tín hiệu sớm** vào sổ có số — thay lần ô 5 cũ không căn cứ (QĐ 79, RPT-028 §9.7) |
| Vì sao | Chưa EXP nào đo Stage 0 trọn vòng (RPT-028 §9.13); GPT + SAM 3 chưa chấm trên GT3 (CT-067); mask / OBB LineVue chưa có thước (CT-068); gọi tên bằng ảnh mẫu chưa thử trên LineVue |
| Dữ liệu (§1) | thử = **GT3 v1.3** (24 ảnh / 262 box, QĐ 128) · kèm v1.2 (121 box chung) · ảnh mẫu = sổ mục đích `nhan_train+anh_mau`: **A-cũ 53 ảnh** vs **A-mới 112 ảnh** (+ lô tăng mẫu 60) |
| Nguồn nháp (ô 3) | **N0** Qwen A11_vote2 · **N1-P0** GPT S2 câu mở trơn · **N1-P1** GPT S2 + `detect_prompt` · **N2** S4 + S5 + cổng Qwen (dùng lại EXP-044) · **N3** = N1-P1 ∪ N2 |
| Chỉ số | ghép tâm P / R / F1 (chính) + IoU 0,3 · số nháp / ảnh · % mask đạt · % OBB đạt (Andy đánh dấu) · tên predicted-box + oracle-box (top-1 / top-3, macro) · báo nhầm trên bóng · USD · giây / ảnh |
| Chi phí (V3) | GPT 2 nhánh × 24 ảnh **~0,6 USD** (Andy ok QĐ 121 (3)) · GPU < 1–1,5 giờ · **Andy ~20–30 phút** đánh dấu mask / OBB · 0 công vẽ |
| Ra | `PILOT_WITH_DRAFTS` (+ nguồn) / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` — **tín hiệu sớm trên thước dev khoá**, chưa phải YES chính thức (YES / NO sau lô M0) |
| Kết quả | **Lần A (box + tên, 25/10 — §9):** nguồn tốt nhất N3 recall ghép tâm 0,23 [0,17; 0,30] (bỏ mold 0,33), E10 F1 @ IoU 0,5 ≤ 0,12 mọi nguồn · mold 1 / 82 mọi nguồn · gọi tên A-mới logistic top-1 0,48 / top-3 0,80 (kNN top-3 0,83) · đúng chỗ + đúng tên 8 % · ô 5 máy `TECH_INCONCLUSIVE`, Andy: "quá yếu, chưa good enough" (#1782). **Lần B (mask / OBB) chờ task 43.** Phương án tối ưu §11 |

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
**Lần A — box + tên (2026-10-25, Andy #1774 "báo cáo kết quả các chỉ số"; chưa có mask / OBB — chờ task 43).** Chấm 2 lần (A trước, B sau khi đánh dấu), cùng cấu hình khoá, tất định; đánh dấu task 43 mù nguồn. Số V0 từ `results/score.json`. **Tín hiệu sớm trên thước dev khoá** — 24 ảnh, KTC rộng, chung video ảnh mẫu – thước 12 / 13.

| Nguồn (GT3 v1.3, 254 vết) | P tâm | R tâm [KTC 95 %] | F1 tâm | F1 IoU 0,3 | nháp / ảnh | F1 tâm trên v1.2 (121 box chung) |
|---|---|---|---|---|---|---|
| N1-P0 GPT câu mở trơn | 1,00 | 0,15 [0,08; 0,23] | 0,26 | 0,17 | 1,8 | 0,37 |
| N1-P1 GPT + Class Card | 1,00 | 0,18 [0,11; 0,26] | 0,30 | 0,18 | 2,1 | 0,42 |
| N2 S4 + S5 + Qwen xếp hạng | 0,70 | 0,14 [0,11; 0,18] | 0,23 | 0,04 | 2,75 | 0,29 |
| N3 = N1-P1 ∪ N2 | 0,80 | 0,23 [0,17; 0,30] | 0,36 | 0,16 | 4,2 | 0,48 |

**Chỉ số chuẩn E10** (AIMS §13.1 — box VLM không điểm: P / R / F1 @ IoU 0,5 ghép 1 – 1; `make_figs.py` → `results/e10_iou05.json`, V0). Box Andy mảnh (DEC-001, cạnh ngắn trung vị 13–19 px) → IoU chặt rất thấp; **số dùng ra quyết định ô 5 là ghép tâm** (CA-051, FID-018), E10 ghi để so chuẩn:

| Nguồn | P @ 0,5 | R @ 0,5 | F1 @ 0,5 |
|---|---|---|---|
| N1-P0 | 0,40 | 0,07 | 0,11 |
| N1-P1 | 0,35 | 0,07 | 0,12 |
| N2 | 0,05 | 0,01 | 0,02 |
| N3 | 0,18 | 0,07 | 0,10 |

![Recall ghép tâm có / bỏ mold và F1 E10 theo nguồn](figs/fig1_tim_vet_theo_nguon.png)

![Vết tìm ra / tổng theo lớp × nguồn](figs/fig2_tim_vet_theo_lop.png)

![Trần coverage: recall theo cạnh ngắn vết · số nháp so số vết từng ảnh](figs/fig3_tran_coverage.png)

![Gọi tên trên box Andy: ảnh mẫu cũ vs mới, kNN / logistic, mốc so sánh](figs/fig4_goi_ten.png)

![Phễu Stage 0: vết → được nháp chạm → đúng chỗ + đúng tên](figs/fig5_pheu_stage0.png)

![Ví dụ ảnh GT3 18 vết: vết tìm ra (xanh) / sót (cam) / nháp N3 (nét đứt trắng)](figs/fig6_vi_du_anh.png)

Bảng đúng / sai đầy đủ theo lớp × nguồn: [`results/tong_ket_dung_sai.md`](results/tong_ket_dung_sai.md) (`tong_ket.py`).

- So cặp (v1.3): P1 − P0 không rõ (ΔR +0,03 [−0,03; +0,08]) · N3 hơn rõ mọi nguồn về R (+0,05 … +0,09) nhưng P thua rõ GPT (−0,20) · N2 P thua rõ GPT (−0,30).
- Recall theo lớp: **mold 1 / 82 ở mọi nguồn** · deposit 0–0,11 · crushed 0,24–0,33 · long_scratch 0,16–0,43.
- Tên oracle-box (254 box Andy): **A-cũ** kNN top-1 0,31 ≈ xáo nhãn 0,27 (gần đoán; 86 box lớp không có ảnh mẫu) · **A-mới** kNN top-1 0,41 / top-3 0,83, **logistic top-1 0,48, macro 0,54**, xáo nhãn 0,19, mốc lớp đông nhất (mold) 0,32 · nhầm chính: mold → crushed 23, long_scratch → crushed 18, deposit → crushed 14 · other / welded 0.
- Predicted-box (đúng chỗ + đúng tên): 5–8 % vết (N3 20 / 254).
- Tên tự do GPT quy alias (tầng 1): P0 khớp 4 / 43 (28 mơ hồ: "surface abrasion", "gouge") · P1 khớp 28 / 51 (20 `other_flag`: "scraping", "scrape", "surface gouging" — thiếu alias, không phải lỗi chính tả).
- Ô 5 máy đề xuất: **`TECH_INCONCLUSIVE`** — chỉ N3 qua P ≥ 0,5 và R ≥ 0,2 nhưng thua rõ GPT về P → không có ứng viên theo luật §6. **Người quyết.**
- Lưu ý: P GPT = 1,00 vì thước v1.3 dày (mold + 140 box thêm) và ghép tâm lỏng — gần như mọi box GPT đều chạm một vết; không đọc là "GPT không báo nhầm". N0 Qwen hoãn (QĐ 131) — Qwen chỉ có trong N2. SAM 3: 422 mask, 3 rỗng; % đạt chờ task 43. GPT 48 lượt, 99.158 + 11.266 token.
- **Phân tích phụ — bỏ `mold` (Andy #1777; chọn SAU khi xem số, không thay số chính; `phu_bo_mold.py` → `results/phu_bo_mold.json`):** mold → vùng ignore, còn 172 vết · R tâm P0 0,22 [0,13; 0,33] · P1 0,26 [0,16; 0,37] · N2 0,20 [0,15; 0,25] · **N3 0,33 [0,25; 0,44], F1 0,47** · P không đổi (1,00 / 1,00 / 0,70 / 0,80) · N3 vẫn hơn rõ GPT về R (+0,08 … +0,12) và thua rõ về P (−0,20) → theo luật §6 vẫn `TECH_INCONCLUSIVE` · tên oracle-box A-mới (không mold): kNN top-1 0,49 / top-3 0,88, logistic top-1 0,51, macro 0,57 · predicted-box đúng chỗ + tên 8–13 %.
- Sửa khi chấm (#1774): `class_card._norm` không bỏ số nhiều "-es" ("long scratches" → `other_flag`) → sửa + test; chỉ đổi thống kê tên tự do N1 (box / tên anchors không đổi).

**Phân tích nguyên nhân (V0 trên dữ liệu EXP-053, các script phân tích trong phiên):**
- **Trần số nháp:** N3 100 nháp / 254 vết, mỗi nháp chạm TB 0,94 vết → recall tối đa ~0,37; GPT trả ~2 box / ảnh dù ảnh có 10,6 vết (bộ lọc "cả cáp" chỉ bỏ 1 box / nhánh, NMS 0); 12 ảnh ≥ 12 vết: 170 vết, tìm 34 (ảnh 20 vết có 1 nháp).
- **Vết mảnh:** cạnh ngắn ≤ 13 px tìm 3 / 84 · 13–19 px 13 / 83 · > 19 px 42 / 87.
- **N2:** giữ hết đề xuất bản đồ (4,8 / ảnh) cũng chỉ R 0,18; box ô lưới = 0,13 × diện tích vết, IoU trung vị 0,10; kho "bình thường" từ thư mục "good" bẩn (EXP-046) → mold / deposit coi là bình thường; 5 / 20 báo nhầm trên bóng.
- **GPT với mold:** 21 / 24 ảnh có mold, GPT chạm 1 box; 7–9 ảnh có mold trả 0 box; tên toàn cơ học ("abrasion", "scratch") — giả thuyết V3: câu prompt hạn chế (§10).
- **Bóng:** GPT 0 báo nhầm trên bóng; N2 / N3 5; recall ảnh có bóng ≈ không bóng; gọi tên nhầm → shadow 2 / 254 (4 / 24 ảnh — chỉ mô tả).
- **Mức nặng:** important 20 / 55 tìm ra vs light 33 / 191.

## 10. Giới hạn của chuỗi Stage 0 hiện nay (Andy #1786 / #1787 "lưu lại bảng này")
Mỗi dòng: nơi đặt luật / số đo · mức (V0 đo / đọc code · V3 giả thuyết).

**10.1 Dữ liệu và thước**

| Giới hạn | Ảnh hưởng | Nguồn / mức |
|---|---|---|
| GT3 24 ảnh, một người vẽ, TB 10,6 vết / ảnh (max 20) | KTC rộng; nguồn ít box gặp trần ngay | V0 |
| Vết mảnh (DEC-001): cạnh ngắn trung vị 13 px (mold), 19 px (lỗi khác) | vết ≤ 13 px chỉ tìm 3 / 84 | V0 |
| v1.3 vẽ lại sau đổi lớp: +140 / −16 box, dày gấp đôi v1.2 | recall không so thẳng số cũ; precision "phồng" do thước dày | QĐ 128, V0 |
| Chỉ 1 ảnh không lỗi, 7 box bóng / 4 ảnh | không đo được báo nhầm trên ảnh lành; bóng chỉ mô tả | V0 |
| Thư mục "good" của khách 82–88 % có vết | kho "bình thường" của bản đồ học vết là bình thường | EXP-046, V0 |
| Ảnh mẫu chỉ `train_fit`; chung video với thước 12 / 13 | số gọi tên có thể lạc quan | QĐ 118, V0 |
| Bộ cũ vẽ theo 7 lớp Hydro → quy đổi; `deposit` cũ lẫn mốc | ảnh mẫu A-cũ nhiễu | QĐ 120 / 125 / 130 |
| Lớp ít mẫu: discoloration 13, welded 15, shadow 21 box (< 30) | 3 lớp chỉ mô tả | FID-018 v1.2 |

**10.2 Tiền xử lý**

| Giới hạn | Ảnh hưởng | Nguồn / mức |
|---|---|---|
| GPT chỉ thấy dải cáp cắt sẵn (khung từ Qwen 2B → SAM 3), phóng ×2 | vết ngoài khung cắt không được thấy; vết mảnh vẫn nhỏ | S2.v1 / EXP-038 |
| Không xoay (CA-043), JPEG q95, `detail: high` | — | gpt_region |
| Một lượt GPT / ảnh / prompt | số box do GPT tự chặn | V0 |

**10.3 GPT (N1-P0 / N1-P1)**

| Giới hạn | Ảnh hưởng | Nguồn / mức |
|---|---|---|
| GPT trả ~2 box / ảnh cho ảnh 10 vết | trần recall | V0 |
| Toạ độ thang 0–1000, "one tight bounding box" | box thô so vết 13 px | prompt, V0 |
| "**may need repair**" (P0) | bỏ lỗi bề mặt | V3 |
| "**Natural wear … NOT defects**" (P1), mâu thuẫn "black mold" trong `domain` | GPT bỏ mold (1 / 82) | V3 |
| "Only consider the cable itself; ignore … hardware" | có thể bỏ băng dính / ống bọc | V3 |
| Chỉ khi khách cho gửi ảnh ra ngoài; không có giá token → chặn token; trần 5 USD | không dùng cho khách cấm cloud | QĐ 36, #1771 / #1772 |
| Không hỏi theo lớp (P2 / N1c hoãn) | không có nhánh "biết lớp" | FID-018 §2 |

**10.4 Qwen và bản đồ bất thường (N2)**

| Giới hạn | Ảnh hưởng | Nguồn / mức |
|---|---|---|
| Qwen chỉ xếp hạng vùng bản đồ, không tự tìm (N0 hoãn) | không thêm được vùng mới | QĐ 109 / 131 |
| Câu hỏi Qwen "visible **structural defect**" (`exp041.Q0_PROMPTS["M"]`) | vùng mold / bẩn / ố bị chấm thấp, rơi khỏi top 3 | V3 |
| Qwen NF4, ô vuông 4× | — | QĐ 99 |
| Bản đồ S4 + S5, 3 vùng / nguồn, NMS 0,5, **top 3 / ảnh** | giữ hết cũng chỉ R 0,18 | QĐ 112 / 113, V0 |
| Box ô lưới: 0,13 × diện tích vết, IoU trung vị 0,10 | box không ôm vết, nhất là vết dài | V0 |
| Bản đồ coi bóng là bất thường | 5 / 20 báo nhầm trên bóng | V0 |
| Few-shot Qwen đã thử, không hơn | — | EXP-049 |
| Không fine-tune (QLoRA không làm); GPU 8 GB tuần tự | — | FID-018 §2 / §3.3 |

**10.5 SAM 3, OBB, gọi tên**

| Giới hạn | Ảnh hưởng | Nguồn / mức |
|---|---|---|
| SAM 3 **M0**: cả khung ép về 1008², không giữ tỉ lệ (ngang co 0,53) | vết dọc 13 px còn ~7 px → mask có thể kém (chờ task 43) | QĐ 87, V3 |
| SAM 3 licence: thử nghiệm nội bộ, `allowed_for_client: false` | chưa được dùng giao khách | QĐ 78 |
| OBB tính từ mask → mask sai thì OBB sai | — | FID-004 |
| Gọi tên DINOv2-small, input 448, E-crop0 (không ngữ cảnh), fp16 | — | FID-015 / EXP-034 |
| Logistic C = 1, kNN K = tất cả, không dò trên GT3 | có thể chưa tối ưu, đúng luật | §4 |
| Quy tên chữ chỉ tầng 1; fuzzy / LLM để sau | "scraping", "gouging" → `other_flag` | QĐ 131, V0 |
| Lớp không có ảnh mẫu không gọi được (`unsupported_class`) | A-cũ: mold / discoloration 0 | V0 |

**10.6 Chấm và quy trình**

| Luật | Ảnh hưởng | Nguồn |
|---|---|---|
| Ghép tâm một – nhiều (lỏng) là số quyết định; IoU 0,5 (E10) / 0,3 báo kèm | precision dễ cao | CA-051 / §5 |
| Không dò cấu hình trên GT3; chấm 2 lần (A / B) cấu hình khoá | không chỉnh sau khi xem số | FID-018 §4 |
| Ô 5: không ngưỡng F1 (QĐ 117); `PILOT_MANUAL` khi P < 0,5 hoặc R < 0,2; "thua rõ" = KTC 95 % không chứa 0 | `TECH_INCONCLUSIVE` khi đánh đổi P / R | QĐ 130 |
| Kết quả GT3 = "tín hiệu sớm"; chính thức sau lô M0 | — | FID-018 W5 |
| Chỉ kết luận 4 lớp (crushed, long_scratch, mold, deposit) | — | QĐ 128 / 129 |
| Đổi lớp / alias / prompt Class Card → tăng `ontology_version`, chấm lại tên | sửa prompt cần bản mới | QĐ 120 |
| Thử nghiệm mới cần README EXP + Andy duyệt; tiền / commit / push hỏi Andy | chậm hơn, giữ truy vết | AIMS §8 |
| D5 (tập xác nhận ngoài video ảnh mẫu) hoãn; lô M0 chưa chạy | chưa đo công người | CT-075 / FID-018 §4 B |

## 11. Phương án tối ưu (đề xuất — chưa duyệt; mỗi hướng một README EXP mới, chọn cấu hình trên valid tách từ nhãn train, GT3 chấm cuối một lần)
Nút thắt = **proposal coverage** (fig 5: mất 77 % vết ở bước tìm), không phải gọi tên. Ưu tiên theo hiệu quả / chi phí:

| Ưu tiên | Hướng | Sửa giới hạn nào (§10) | Chi phí (V3) | Tiêu chí thắng (đề xuất) |
|---|---|---|---|---|
| **1** | **A — RF-DETR nhiều lớp (Stage 2)** trên 112 ảnh / 679 box nhãn train (mold 147, deposit 57, crushed 250, long_scratch 145); 1 lớp `defect` báo kèm | trần số nháp · vết mảnh · mold / deposit (10.1, 10.3, 10.4) | GPU < 1 h, 0 USD | R ghép tâm GT3 > N3 (0,23) rõ, P ≥ 0,5 |
| **2** | **B — kho "bình thường" sạch** từ vùng cáp ngoài box trên ảnh đã vẽ hết (lô 60 + task 39) | bản đồ coi mold là bình thường (10.4) | GPU, 0 USD | mold / deposit R tăng, báo nhầm bóng giảm |
| **3** | **D — sửa 3 câu prompt** (prompt trung tính Pilot: "Find all visible defects, deterioration, contamination, discoloration or abnormal conditions of the conductor surface and structure"; Qwen bỏ "structural"; bỏ "may need repair", "natural wear") — ontology v1.6 | mold với GPT / Qwen (10.3, 10.4) | ~48 lượt GPT (~1 USD) + Qwen GPU | mold R > 0 rõ |
| **4** | **C — GPT theo đoạn cáp** (~4 đoạn / ảnh, phóng to hơn), làm cùng D | trần số nháp GPT · vết mảnh (10.2, 10.3) | ~200 lượt (~2–4 USD, trong trần 5 USD) | R GPT tăng rõ, P giữ ≥ 0,5 |
| 5 | SAM 3 chế độ M2 (cắt vuông quanh box) cho vết mảnh — sau khi có kết quả task 43 | mask vết mảnh (10.5) | GPU | % mask đạt tăng |
| 6 | Alias bổ sung "scrape / scraping / gouging" (ontology v1.6) | quy tên chữ (10.5) | 0 | `other_flag` giảm |
| — | Dùng ngay ở Stage 1: **người vẽ box + máy gợi ý tên top-3** (top-3 0,80–0,83 trên box Andy) | tiết kiệm công trong lúc chờ proposal | 0 | đo phút / ảnh ở lô Stage 1 kế |

**Vì sao không chọn phương án khác (lúc này):** chạy lô M0 đo giờ công — nháp R 0,23 chắc chắn thua vẽ tay, tốn 1–1,5 giờ Andy vô ích · Qwen tự tìm vùng (N0) / few-shot — đã thử nhiều không đạt (EXP-041 / 049, QĐ 109) · QLoRA Qwen — nặng với GPU 8 GB, FID chưa có, để sau RF-DETR · alias fuzzy / LLM — tên chữ không phải nút thắt (QĐ 131) · chỉ sửa prompt — không vượt trần số nháp (~0,37).

## 12. Kết luận lần A + bài học
- **Kết luận (tín hiệu sớm trên thước dev khoá, chưa DONE — chờ lần B mask / OBB):** Stage 0 hiện nay **chưa good enough để tiết kiệm công người** (Andy #1782): nguồn tốt nhất chỉ chạm 23 % vết (33 % nếu bỏ mold), đúng chỗ + đúng tên 8 %. Ô 5 máy đề xuất `TECH_INCONCLUSIVE`; Andy nhận định tương ứng `PILOT_MANUAL` — **ghi sổ khi Andy xác nhận**.
- **Điều tốt:** gọi tên bằng ảnh mẫu đã hơn đoán rõ nhờ lô tăng mẫu (A-cũ ≈ xáo nhãn → A-mới logistic 0,48 / macro 0,54) → hướng "anchors + Class Card" đúng; mọi lớp đã có ảnh mẫu.
- **Bài học:** (1) thước dày (10,6 vết / ảnh, vết mảnh) lộ trần của nguồn VLM "một lượt / ảnh" — phải đếm số nháp so số vết trước khi chọn nguồn · (2) câu loại trừ trong prompt ("structural", "natural wear", "may need repair") có thể cắt cả lớp lỗi — mọi prompt in ra kiểm trước (CA-058) và đối chiếu với danh sách lớp · (3) kho "bình thường" từ thư mục khách không xác minh làm hỏng bản đồ — chỉ dùng vùng đã xác nhận lành.
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-27 | **QĐ 155** (Andy #1953 "đồng ý claude"): lần B (task 43 mask / OBB) không làm — nguồn đã đổi sang RF-DETR; đo SAM 3 ở D3. Kết quả lần A giữ nguyên |
| v0.4 | 2026-10-25 | Báo cáo lần A (Andy #1787 "lưu lại bảng này, viết báo cáo thử nghiệm theo quy định, có hình đánh giá và phương án tối ưu"): §9 chỉ số chuẩn E10 (IoU 0,5) + 6 hình (`make_figs.py`, bảng màu dataviz đã kiểm) + phân tích nguyên nhân · **§10 bảng giới hạn** (dữ liệu · tiền xử lý · GPT · Qwen + bản đồ · SAM 3 / tên · chấm + quy trình) · **§11 phương án tối ưu** (A RF-DETR → B kho sạch → D prompt → C GPT theo đoạn; vì sao không chọn khác) · §12 kết luận lần A + bài học · Word `report_v0.4.docx` (`make_report.py`). Status giữ APPROVED (chưa DONE — chờ lần B) |
| v0.3 | 2026-10-25 | **APPROVED** (QĐ 130 — Andy #1768 "ĐỒNG Ý DUYỆT VÀ CODE", cả 5 mục §8) + QĐ 131 (#1770): **N0 hoãn** · alias tầng 2 / 3 để sau · gọi tên = ontology v1.5 + Class Card + anchors. **Sửa khi code (Claude, cần Andy xem):** §5 ghép tâm đổi thành **một – nhiều như EXP-044 `f85_loose`** (CA-051: tâm nháp trong box Andy hoặc tâm box Andy trong nháp; P = nháp chạm ≥ 1 vết, R = vết được ≥ 1 nháp chạm) thay "1 – 1 tham lam" ghi nhầm ở v0.2 — để số so được với EXP-044 · bootstrap theo **`group_id`** như EXP-044 (v0.2 ghi "theo ảnh") · N1 dùng đường S2 chính thức `gpt_region` (FID-017 F2: cấu hình đọc từ bản ghi EXP-038, cache, trần tiền, lọc "cả cáp" + NMS); bước `gpt` cần giá token `{in_per_mtok, out_per_mtok}` (không đoán giá) |
| v0.2 | 2026-10-25 | Viết lại theo **FID-018 v1.2 APPROVED** (Andy #1767 "cập nhật luôn EXP-053 … CẢ PPHẦN NÀY EXP-053 README v0.2" — QĐ 129): thước chính **GT3 v1.3** 262 box (QĐ 128) + v1.2 kèm · ontology **v1.5** (7 lớp + shadow; Class Card dùng yaml, bỏ khối yaml chép tay v0.1) · ảnh mẫu **A-cũ 53 vs A-mới 112** · nguồn **N0 / N1-P0 / N1-P1 / N2 / N3** + luật gộp + ngân sách nháp · gọi tên **predicted-box + oracle-box**, C0 / C1, đường K, macro · `unsure` = ignore, `shadow` = nuisance · ô 5 thời điểm A (`PILOT_*` / `TECH_INCONCLUSIVE`) · bước chạy + code đi kèm |
| v0.1 | 2026-10-24 | Nháp đầu (Andy #1661 "đang nói chuyện fid thử nghiệm full pipeline stage 0 james") — gom RPT-028 §9.15 thành README; nhánh gọi tên chỉ A (FID-015 v1.0) |
