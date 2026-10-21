# LVL-EXP-041 — Chạy lại thông suốt LineVue (ô 0 → 16) với đầu vào được kiểm từng bước: dữ liệu đúng vai trò, khoá chặn từng ô, đường đi ảnh từng model, gold đúng chỗ
ID: LVL-EXP-041 | Version: v1.0 | Status: APPROVED | Date: 2026-10-20
Truy vết: SRS-P1-002 / 005 / 006 · SRS-ST1-001 · ADD-11a / 11b · [3 slide James](../../docs/records/source/20261009_james_slides/all.jpg) ô 1–16 · [lưu đồ v3](../../docs/records/reports/LVL-RPT-004_20261011_LUU_DO_DU_AN/figs/luu_do_v3_en.png) ô 0 + ①②③ · [EXP-040](../LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/README.md) (tạm dừng ô 12, QĐ 81) · [RPT-021](../../docs/records/reports/LVL-RPT-021_20261020_VI_SAO_QWEN_SAM3_GHEP_KHONG_DETECT/README.md) v0.3 (GP1–GP5, §3b) · R1–R27 (Andy #1244–#1251) · [CONS-037](../../docs/records/consultations/LVL-CONS-037_20261020_EXP041_KE_HOACH_CHAY_LAI.md) (Pilot: K9, K6 trước GPU, `gold_assisted`) · FID-008 v1.1 (cần v1.2 — §9)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-041 -- python experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/exp041.py <bước>` (code **chưa viết** — chỉ sau khi Andy duyệt README này + FID-008 v1.2) | Phần nặng: `runs/LVL-EXP-041/` (ngoài git)

> **Nguyên tắc của bản kế hoạch này (Andy #1251 "chi tiết và cẩn thận"):** mọi số về dữ liệu dưới đây là **V0** (đếm từ manifest phép chia v4 `projects/linevue/split/v4/manifest.json`, `gold_linevue/v1`, `label_review/exposed.csv`, `gold_reserve.csv`, `runs/LVL-EXP-040/s1_batch.json`, ngày 2026-10-20). Mỗi chỗ "chưa xác minh" ghi rõ và có **bước kiểm K** trước khi chạy. Không có bước nào chạy khi Andy chưa duyệt.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chạy lại vòng slide James trên LineVue **sau khi sửa những gì EXP-040 làm sai ở đầu vào** (RPT-021): (A) đo lại cold start ô 3–5 với cách hỏi + chuẩn bị ảnh đã sửa (GP1 + GP2) trên gold đúng vai trò, 2 thước (GP4); (B) chỉ khi qua cổng (GP5) mới đưa nháp cho Andy sửa CVAT rồi đi tiếp ô 11–16 |
| Chỉ số | Phần A: **"tìm vùng"** = P / R / F1 không xét lớp @ IoU 0,3 + "tâm box trong vết" (phụ) · **E10** = P / R / F1 có xét lớp @ IoU 0,5 (chính cho nhãn cuối) · mask: mIoU + Dice của SAM 3 từ box model **và** từ box gold (trần) · KTC 95 % bootstrap theo đơn vị. Phần B: phút / ảnh Andy sửa, ACCEPT / EDIT / DELETE / ADD, rồi F1 model Stage 2 trên gold (ô 16) |
| Đầu vào | LineVue phép chia v4 — §2 (từng tập, đã lộ chưa, dùng ở ô nào) |
| Đầu ra | Bảng thông suốt ô 0–16; bảng "đường đi ảnh" từng model; số E10 + tìm vùng; nhãn đã duyệt; model Stage 2 + quyết định giữ / bỏ |
| Ổn chưa | (điền khi chạy) |
| So với | EXP-040 (cùng gold_andy, cùng thước) · EXP-036 (lần đầu, 1 câu hỏi mở) · GPT cắt cáp EXP-038 S2 (số có sẵn) |
| Cải thiện | (điền khi chạy) |

## 1. Mục tiêu
1. **Không lặp lại lỗi đầu vào của EXP-040** (RPT-021 §3–§4): ảnh thu nhỏ, phóng ×2 bị `max_pixels` cắt còn ×1,6, SAM 3 chạy cả khung, hỏi ép 5 lớp, không lọc box cả cáp, chấm "tìm vùng" bằng thước có lớp.
2. Đo cold start **công bằng** (cùng ảnh, cùng thước, cùng gold) giữa: cách cũ EXP-040 · cách sửa (GP1 + GP2) · GPT S2 (số có sẵn).
3. Chỉ đưa nháp cho người sửa khi nháp **đủ tốt** (GP5) — không bắt Andy sửa nháp hại lần nữa (#1224).
4. Đi hết ô 11–16 trên nhãn thật (EXP-040 dừng ở ô 12).

**Không trả lời:** model Stage 2 có đủ tốt để giao khách (nhãn ít; ô 16 chỉ là bằng chứng phát triển — ADD-11b).

## 2. Dữ liệu — từng loại, vai trò trên lưu đồ, dùng ở ô nào, khoá chặn, đã lộ chưa (V0)
Nguồn chung: **LVL-DS-002** LineVue, bộ sạch `data/clean/LineVue_v1` **2.230 ảnh**, nhãn khách **chỉ cấp ảnh** (anomaly 1.239 / good 991), **không có lớp, không có vị trí**. Dữ liệu vào **chỉ ở ô 0** (lưu đồ v3: "EVERY DATASET ENTERS AT BOX 0"); phép chia v4 đã ghi sổ ngày 17/10 — EXP-041 **không chia lại** trừ khi Andy chọn Q1 (b).

| Tập (phép chia v4) | Ảnh | Nhãn khách A / G | Lượt / đơn vị | Vai trò lưu đồ | Dùng ở ô | Đã lộ (V0) | Khoá chặn |
|---|---|---|---|---|---|---|---|
| `train_fit` | 1.283 | 697 / 586 | 17 / 486 | ① TRAIN | 7 (lô), 12 (train) | `exposed.csv` 349 · `gold_reserve` (FID-014) 80 · lô EXP-040 20 → **còn sạch 840** (492 / 348) | cổng `pipeline batch` (hash + đơn vị gold / test / bàn giao); `build_manifest` chỉ nhận split `train` |
| `train_dev` | 296 | 157 / 139 | 14 / 127 | **thiết kế dự án** (FID-011, không có trên slide) — phần TRAIN tách ra để chọn cách làm | Phần A **dev** (chọn cấu hình GP1 / GP2) | đã dùng ở EXP-017 / 018 / 021–024 / 030 / 032 / 036–038 / 040 | không train (không thuộc `train_fit`) |
| ↳ **gold_andy** (Gold LineVue v1) | 50 ⊂ `train_dev` | 25 / 25 (Andy: 45 Anomaly / 5 Good) · 188 vết | 14 lượt | ② VALIDATION theo **QĐ 68** — nhưng sổ chia vẫn ghi `train_dev` (R11) | Phần A **dev**: chọn cấu hình, so với EXP-040 / 036 / GPT | lộ qua EXP-017 / 036 / 037 / 038 / 040 (R16); 186 / 188 vết là ứng viên GPT + vùng nóng, 0 từ Qwen (R20) | `do_not_train`; hash `b1467104` trong danh sách cấm |
| `hold` | 424 | 265 / 159 | 15 / 122 | ② VALIDATION gốc (DS-002: "bể gold") | **đề xuất**: gold mới để **chấm một lần** cấu hình đã khoá (Q1) | **0 lộ** (V0: không giao `exposed`, gold, bàn giao, batch_00); **chưa có mask cáp** | mở chỉ khi Andy duyệt Q1; 0 đơn vị chung với `train_fit` / `train_dev` / `test` (V0) |
| `test` (`inspection_14`) | 226 | 120 / 106 | 1 / 83 | ③ TEST — đề thi | **không dùng** | 0 lộ; 50 ảnh bàn giao (QĐ 65) nằm trong đây | khoá (QĐ 65) |
| loại (đệm thời gian) | 1 | 0 / 1 | — | — | không dùng | — | — |

**Ảnh:** `train_fit` 1.254 / 1.283 là 1920 × 1080 (còn lại `old_defect_folder` ~1670 × 940); `hold` 424 / 424 là 1920 × 1080; `test` 226 / 226 là 1920 × 1080. Cáp nằm **dọc**, chiếm ~15 % bề ngang. Ảnh gốc là khung video nén JPEG, **mềm** (RPT-021 §3b) — giới hạn dữ liệu (R27).

**Mask cáp có sẵn (EXP-022, `data/clean/LineVue_v1_cable/`):** `train_fit` 586 + 572 = 1.158 · `train_dev` 296 · `hold` **0** · `test` 0 (1 ảnh QA).

## 3. Từng ô: đầu vào, khoá chặn, kiểm trước khi qua ô (lưu đồ v3 + slide James)
| Ô | Việc | Đầu vào (tập) | Khoá có sẵn trong code (V0) | Khoá / kiểm **thêm** ở EXP-041 | Lỗi EXP-040 tránh (R…) |
|---|---|---|---|---|---|
| **0** | New project + chia dữ liệu | 2.230 ảnh → phép chia v4 (đã có) | sổ chia `split/v4/events.jsonl`; `check_leaks` 0 vi phạm | **K1** ghi 50 ảnh gold_andy vai trò gold / validation (sổ chia v5 hoặc ngoại lệ ghi QĐ — Q2) · **K2** nếu dùng `hold` làm gold: ghi vai trò trong sổ trước khi bất kỳ model nào chạy trên `hold` | R11 · R15 · R16 |
| **1** | Define class | 7 lớp + `other` (QĐ 69) | `linevue.project.yaml`, FID-002 | **K3** ghi rõ nguồn định nghĩa (Hydro, khách chưa xác nhận) · định nghĩa **không đưa vào câu hỏi tìm vùng** (GP1) — chỉ dùng ở bước gán lớp · thêm âm khó "bóng râm" (`hard_negatives_v0.json`) | R7 · R13 |
| **2** | Build gold | gold_andy (dev) · gold mới từ `hold` (chấm cuối, Q1) | `gold.freeze`, `do_not_train`, hash | **K4** gold mới: ứng viên từ **mọi** model được chấm (Qwen GP1 / GP2 + GPT + vùng nóng) **hoặc** Andy vẽ không xem nháp (Q3) · manifest gold ghi cờ **`gold_assisted = true / false`** + nguồn ứng viên từng vết (CONS-037 ý 5) · đủ ảnh Good (≥ 20 — R22) · Andy xem lại 100 % (không để 15 % chưa xem) · thống nhất `gold_role` (bản gốc `validation` ↔ bản tách lớp `decision`) | R4 · R16 · R20 · R22 |
| **3** | VLM finds items | ảnh gold (để **đo**) | `vlm_run.ask` ghi `resized_wh`, `img_wh` | §4 đường đi ảnh: **K5** độ phóng thực = độ phóng thiết kế (kiểm `resized_wh` từng lượt; lệch > 5 % → dừng) · **GP1** 1 câu hỏi mở "tìm mọi vết trên cáp" + "bóng râm / vết bẩn nhẹ không phải lỗi" · **GP2** dải cáp từ **mask cáp** (EXP-022) thay hộp bao box Qwen; chia 2–3 ô theo chiều dài | R25 · R26 · CA-036 |
| **3b** | Lọc / gộp sau VLM | box Qwen | — (thiếu) | lọc box ≥ 90 % chiều dài dải · gộp trùng NMS 0,5 · quy toạ độ về ảnh gốc (giữ cách đã kiểm đúng ở RPT-021 §4) · ghi số box bị lọc | RPT-021 nguyên nhân 2 |
| **4** | SAM 3 masks | ảnh + box | `sam3_run` (thu 1008 × 1008, mask 288 × 288 → phóng về gốc — config V1) | **K6** xác minh SAM 3 thu ảnh **giữ tỉ lệ hay ép méo** (đọc code `transformers` 5.14.1 + thử 1 ảnh) · chạy SAM 3 trên **ô cắt** (box quy về toạ độ ô cắt), không cả khung · đo **trần** SAM 3 từ box gold | R1 · R23 |
| **4–10** | **K9 kiểm xuyên suốt** (CONS-037 ý 4) | 5 ảnh gold_andy (2 có vết nhỏ, 2 vết lớn, 1 Good) | — (chưa có) | lưu **cùng một hình / ảnh**: ảnh gốc · ô cắt Qwen nhận (cỡ thực) · box Qwen thô · box sau lọc / gộp · box đưa vào SAM 3 (toạ độ ô cắt) · mask SAM 3 · mask đọc lại từ CVAT sau push (render) · vết gold — mọi lớp phải chồng khít; lệch → dừng, tìm lỗi biến đổi toạ độ | chặng SAM → CVAT chưa từng kiểm (RPT-021 §4 chỉ kiểm Qwen → toạ độ gốc) |
| **5** | Good enough? | nháp ô 3–4 + nhãn gold | `cold_score` (E10 có lớp @ 0,5) | **GP4** 2 thước + "tâm trong vết" · báo mẫu số (vết hỏi / không hỏi lớp — R2) · số câu không đọc được (R3) · IoU 0,3 **và** 0,5 (R21) · **GP5** cổng: tìm vùng P ≥ x **và** R ≥ y (Andy chọn — Q4) | R1–R3 · R21 |
| **6** | YES → nháp / NO → vẽ từ đầu | quyết định ô 5 theo lớp | `decide.record` | quyết định dựa trên **thước tìm vùng** (nháp chỉ cần chỉ chỗ; lớp do người gán) — ghi rõ trong basis | — |
| **7** | Next batch | `train_fit` **sạch 840** | `pipeline batch` (chặn 700 ảnh gold / hold / test / bàn giao + đơn vị) | **K7** lô **ảnh Andy chưa xem** (không lấy 20 ảnh EXP-040) · cỡ lô + cách chọn là **tham số dự án** (Q5) · chọn theo **lượt / đơn vị**, không theo nhãn khách (R10) · thêm hash gold mới (từ `hold`) vào danh sách cấm | R9 · R10 · R12 · R14 |
| **8–9** | Nháp lô | ảnh lô | như ô 3–4 | **cùng cấu hình đã khoá ở Phần A** (hash config ghi vào nháp) — không đổi giữa chừng | — |
| **10** | People verify (CVAT) | nháp | cổng checklist `lvl_checklist`, pull không ghi đè | **tắt cài sai** khi chạy thử (inject 0) hoặc báo trước · đo phút / ảnh bằng đồng hồ (không ước) · Andy gán lớp ở đây (GP1: nháp không có lớp) | R6 |
| **11** | Enough labels? | nhãn đã duyệt | `enough` + cờ pilot | ngưỡng là tham số dự án (Q5) — ghi lý do; không có ngưỡng thì ghi "pilot" | R14 |
| **12** | Train model v1 | nhãn đã duyệt (`train_fit`) | `build_manifest` (T2: chỉ split `train`, chặn hash / đơn vị gold, đệm khung) · `check_pretrain` (cấm Hydro) | **K8** sổ không còn bước dở (`recovery_required` run `ce48d368` của EXP-040 → `--recover` hoặc ghi huỷ, Andy duyệt) · kiểm cỡ ảnh RF-DETR thực nhận (độ phân giải mặc định của `RFDETRSmall` — chưa xác minh) · danh sách cấm gồm **cả** gold_andy và gold mới | R24 |
| **13** | Model drafts | lô mới `train_fit` | `StoredStage2Source`, `draft --trial` | cùng bảng đường đi ảnh cho RF-DETR | — |
| **14** | People verify | nháp model | như ô 10 | đo phút / ảnh để so với ô 10 (nháp VLM vs nháp model riêng) | — |
| **15** | Retrain due? | số nhãn mới | `due` | N là tham số (EXP-012 / 013 chưa ra số) | R14 |
| **16** | Keep if better on gold | model v1 vs không model | `evaluate_keep` (< 5 đơn vị → INSUFFICIENT) | chấm trên **gold mới** (không phải gold_andy đã lộ) · ghi `keep_scope = pipeline_pilot` | R16 |

## 4. Đường đi ảnh từng model (bảng bắt buộc — R24; mỗi lượt ghi số thực vào log)
| Model | Ảnh gốc | Cắt | Phóng (code) | Cỡ model thực nhận | px ảnh gốc / đơn vị model | Kiểm |
|---|---|---|---|---|---|---|
| Qwen3-VL-4B — EXP-040 nguyên khung (đối chứng) | 1920 × 1080 | không | không | 1344 × 736 (×0,70) | **~47 px / token** | V0 `resized_wh` |
| Qwen3-VL-4B — EXP-040 cắt / phóng (đối chứng) | 1920 × 1080 | dải ~355 px (hộp bao box Qwen) | ×2 → 710 × 2160 | 576 × 1728 (**×1,6**, không phải ×2) | ~20 px / token | V0 |
| **Qwen3-VL-4B — EXP-041 (GP1 + GP2)** | 1920 × 1080 | dải từ **mask cáp** + lề; **chia 2–3 ô** theo chiều dài (chồng 10 %) | chọn sao cho cỡ thực nhận ≤ `max_pixels` **không bị thu lại** (×Z thiết kế = ×Z thực) | ví dụ dải 355 × 1080 chia 3 ô ~355 × 400, ×3 → ~1065 × 1200 ≈ 1,28 MP → cần `max_pixels` ≥ 1,3 MP **hoặc** ×2,5 (~0,9 MP) — chốt ở K5 theo VRAM 6 GB | mục tiêu **≤ ~10–13 px / token** (vết trung vị cạnh ngắn 42 px ≈ 3–4 token) | **K5** + thử VRAM 5 ảnh |
| SAM 3 — EXP-040 | 1920 × 1080 | không | không | 1008 × 1008 **ép méo** (K6 V0: ×0,525 ngang / ×0,933 dọc, không đệm — RPT-021 §3c) · mask 288 × 288 | ~6,7 × 3,75 px / điểm mask | V0 |
| **SAM 3 — EXP-041** | 1920 × 1080 | **cùng ô cắt** với Qwen | không (SAM 3 tự thu về 1008) | 1008 × 1008 từ ô ~355 × 400 → **phóng** ~2,5× | ~0,4 × 1,4 px / điểm mask (tuỳ K6) | K6 + trần từ box gold |
| GPT (S2, số có sẵn EXP-038) | 1920 × 1080 | dải cáp | ×2 | do OpenAI xử lý (không biết) | — | chỉ so số |
| RF-DETR Small (ô 12–13) | 1920 × 1080 | không | không | độ phân giải mặc định `RFDETRSmall` (chưa xác minh) | — | **K8** |
Vỡ điểm ảnh khi phóng rồi thu: **không** (RPT-021 §3b: chênh 0,3 / 255) — vẫn giữ quy tắc **một lần nội suy** (phóng thẳng tới cỡ cuối) để khỏi phải kiểm lại.

## 4b. Kết quả chặng 1 — K6 / K5 / K9 (điểm dừng 1, V0 2026-10-21 01:4x UTC)
- **K6:** SAM 3 ép méo về 1008 × 1008 (RPT-021 §3c) → chạy SAM 3 trên ô gần vuông (tỉ lệ méo ghi `squash_ratio` từng ô).
- **K5 (kế hoạch):** `audit_set` phát hiện dải cáp rộng ~525 px × 2,5 vượt `max_pixels` → `prep` hạ zoom ô đó (ghi `zoom_used`). **K5 (chạy thật):** 21 / 21 ô Qwen nhận đúng cỡ thiết kế (832–896 × 960), **12,6–12,9 px ảnh gốc / token**, 2,8–4,1 s / ô, VRAM ≤ 3,6 GB (`runs/LVL-EXP-041/qwen_audit.jsonl`).
- **K9** ([results/k9.json](results/k9.json), task CVAT thử **36** `linevue-exp041-k9-214913`): **ĐẠT 7 / 7** — box đưa SAM 3 quy lại ảnh gốc lệch **0 px**, mask đọc lại từ CVAT IoU **1,0** (13 mask trên 5 ảnh; 2 ảnh 0 mask → K9 đạt **không có nội dung** ở 2 ảnh đó). Bộ ảnh cố định `audit_set_sha256 d8fda91a…` (2 nhỏ · 2 lớn · 1 Good · 1 sát mép · 1 nhiều vết).
- **Quan sát (V3, nhìn 7 hình `figs/k9_*.png` — CHƯA phải số chất lượng; số chấm ở thang A0–A4):** sau lọc / gộp còn 13 box trên 21 ô; **8 / 21 ô Qwen vẫn trả box cả ô** (bị lọc — ảnh `small f00001602` và `large f00030299` mất cả 3 ô → 0 nháp, bỏ sót mọi vết gold); ảnh `multi f00000072`: 3 box cục bộ, 2 trùng vết gold; ảnh `large f00009106`: vết đen lớn bị cắt ngang ranh giới ô, Qwen chỉ khoanh 1 chấm nhỏ bên trong + 1 vết dưới.
![K9 — ảnh nhiều vết: cam = box sau lọc, xanh dương = mask SAM 3, xanh lá nét đứt = gold, trắng chấm = ô cắt](figs/k9_multi_ied_f00000072_000346.png)
Các hình K9 còn lại: [vết nhỏ f00002748](figs/k9_small_ied_f00002748_000510.png) · [vết nhỏ f00001602 (0 nháp)](figs/k9_small_ied_f00001602_000432.png) · [vết lớn f00009106](figs/k9_large_ied_f00009106_000804.png) · [vết lớn f00030299 (0 nháp)](figs/k9_large_ied_f00030299_000111.png) · [Good f00008796](figs/k9_good_ied_f00008796_000978.png) · [sát mép ô f00022035](figs/k9_tile_edge_ied_f00022035_000105.png)

## 5. Gold — dùng ở đâu, kiểm thế nào (R17)
| Ô | gold_andy (50, dev) | Gold mới từ `hold` (nếu Andy duyệt Q1) | Kiểm |
|---|---|---|---|
| 2 | đã đăng ký (EXP-040) | đăng ký mới (`gold.freeze`) | hash, `do_not_train`, `gold_role` thống nhất, 100 % Andy xem |
| 3–4 | ảnh đầu vào để **đo** + **chọn cấu hình** GP1 / GP2 (được chạy nhiều lần) | ảnh đầu vào để đo **một lần** sau khi cấu hình đã khoá (hash config ghi trước) | không chỉnh prompt / ngưỡng sau khi thấy số trên gold mới |
| 5 | số dev | **số chính** cho cổng GP5 | 2 thước, KTC theo đơn vị |
| 7 / 12 | danh sách cấm | danh sách cấm | `batch` + `build_manifest` chặn hash + đơn vị |
| 16 | — | chấm model Stage 2 | `evaluate_keep` |
**Không bao giờ:** đưa nhãn gold vào train / prompt / chọn ảnh mẫu; dùng `test` / 50 ảnh bàn giao.

## 6. Tiêu chí (chốt trước khi chạy — Andy điền ngưỡng ở §8)
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| T0 đầu vào đúng | K1–K9 đạt (bảng §3, §4 có số thực; K9 hình 5 ảnh chồng khít) | 9 / 9 | — |
| T1 thông suốt | ô 0 → 16 chạy, mỗi ô có bằng chứng (sổ / log) | đủ ô | ô |
| T2 không rò | gold / test / bàn giao ∩ lô / train = ∅ (hash + đơn vị) | 0 | ảnh, đơn vị |
| T3 cold start (cổng GP5) | tìm vùng P / R @ 0,3 trên gold chấm | P ≥ **?** và R ≥ **?** (Q4) | vết |
| T3b cổng 3 kết quả | GP5 theo KTC 95 %: PASS / FAIL / INCONCLUSIVE (FID §3.10d) — INCONCLUSIVE không đẩy nháp | — | đơn vị |
| T4 nháp giúp người | phút / ảnh có nháp < không nháp (lô đối chứng D, như EXP-039 M / D) — báo **riêng ảnh dương / ảnh âm** (nhãn Andy), **theo lớp**, kèm ACCEPT / EDIT / DELETE / ADD, số đổi lớp, số vẽ lại, chất lượng nhãn cuối hai lô cùng tiêu chí (CONS-037 §2e, GPT e7) | nhỏ hơn, chất lượng không kém | ảnh |
| T5 Stage 2 | F1 model v1 trên gold mới | mô tả (không ngưỡng — nhãn ít) | vết |

## 7. Thứ tự chạy + điểm dừng
1. **K0** dọn sổ: bước train dở EXP-040 (`ce48d368`) — Andy duyệt cách xử lý. **K1 / K2** sổ chia (Q1, Q2).
2. **Trước mọi lượt GPU, theo thứ tự (CONS-037):** **K6** (SAM 3 thu ảnh giữ tỉ lệ / letterbox / ép méo — đọc code + thử 1 ảnh, CPU) → **K5** (độ phóng thực = thiết kế, `max_pixels`, VRAM 5 ảnh) → **K9** (5 ảnh xuyên suốt ảnh → Qwen → lọc → SAM 3 → CVAT, một hình / ảnh) → **K8** (RF-DETR cỡ thực nhận). Điền bảng §4 bằng số thực. **Dừng — Andy xem bảng + 5 hình K9.**
3. **Phần A dev** trên gold_andy — **thang A0–A4, mỗi bước chỉ đổi 1 yếu tố** (CONS-037 §2e, GPT e1), cùng ảnh, cùng gold, cùng luật ghép 1-1, cùng thước GP4 + phễu 5 tầng + mẫu số FID §3.10d:
   | Bậc | Cấu hình | Đổi so với bậc trước | GPU |
   |---|---|---|---|
   | A0 | EXP-040 nguyên khung, hỏi 5 lớp, SAM 3 cả khung | — (baseline, **dự đoán đã lưu** `cold_qwen.jsonl` / `cold_sam.jsonl`) | không |
   | A1 | EXP-040 cắt (hộp bao box Qwen) + "×2" (thực ×1,6), hỏi 5 lớp | chuẩn bị ảnh cũ (lưu `_crop`) | không |
   | A2 | như A1 nhưng **1 câu hỏi mở** + lọc cả cáp + NMS (GP1) | cách hỏi | có |
   | A3 | A2 + cắt theo **mask cáp** + chia ô + độ phóng thực = thiết kế (GP2, K5) | chuẩn bị ảnh mới | có |
   | A4 | A3 + **SAM 3 trên ô cắt** (K6) | SAM 3 | có |
   GPT S2 (EXP-038, số có sẵn) đặt cạnh làm mốc. Chọn bậc tốt nhất → **`CONFIG_LOCKED`** (hash + ngưỡng GP5 ghi trước). **Dừng — Andy xem.**
4. (Q1 a) **Gold mới từ `hold`**: mask cáp S0 cho ảnh chọn → ứng viên mọi model → Andy xác minh 100 % → đóng băng. Chấm **một lần** cấu hình đã khoá → cổng GP5. **Dừng — Andy quyết YES / NO từng lớp.**
5. **Phần B**: lô mới từ `train_fit` sạch (Q5) → nháp (nếu YES) / vẽ từ đầu (NO) → CVAT (đo phút) → pull → enough → train → nháp model → CVAT → keep trên gold mới.
6. README §4–§6 + Word.

## 8. Câu hỏi cho Andy (trả lời trước khi duyệt)
| # | Câu hỏi | Đề xuất Claude |
|---|---|---|
| Q1 | Gold để **chấm cuối**: (a) dựng gold mới từ `hold` (424 ảnh, 0 lộ) — bao nhiêu ảnh · (b) chỉ dùng gold_andy (ghi rõ "dev, đã lộ") | (a) ~50 ảnh: 30 nhãn khách anomaly + 20 good, rải ≥ 10 lượt; gold_andy giữ làm dev — **CHỐT QĐ 82: (a) 50 ảnh `hold`** tách theo đơn vị (FID-008 Q14 / Q17) |
| Q2 | Sổ chia: ghi 50 ảnh gold_andy sang vai trò gold (phép chia v5) hay ghi ngoại lệ QĐ | Ghi ngoại lệ QĐ (không chia lại — giữ các EXP cũ truy vết được) — **CHỐT QĐ 82** (FID-008 Q11) |
| Q3 | Gold mới: ứng viên từ mọi model rồi Andy xác minh (nhanh, thiên lệch nhẹ) hay Andy vẽ không xem nháp (chậm, sạch) | Ứng viên mọi model **gồm Qwen** + Andy xem 100 % + ghi `gold_assisted = true` (CONS-037) — **CHỐT QĐ 82** với sửa Q18: ứng viên **không** từ cấu hình đang được chấm (Qwen cấu hình cũ được) |
| Q4 | Ngưỡng cổng GP5 (tìm vùng @ 0,3) | P ≥ 0,5 và R ≥ 0,3 — **CHỐT QĐ 82** (ngưỡng pilot, PASS / FAIL / INCONCLUSIVE) |
| Q5 | Lô Stage 1: cỡ + số lô + cách chọn | 20 ảnh / lô, chọn theo lượt (≥ 5 lượt), ảnh chưa ai xem, 2 lô: M (có nháp) + D (vẽ từ đầu) để đo T4 — **CHỐT QĐ 84** (840 ảnh `train_fit` sạch; GP5 không PASS → chỉ lô D) |
| Q6 | GPT: chỉ so (số có sẵn) hay chạy GPT GP1 + GP2 trên gold mới để so công bằng (~vài USD) | Chạy — so cùng ảnh cùng cách cắt — **CHỐT QĐ 84: (b) + (b1)** chạy GPT cùng câu hỏi + cắt / chia ô, **chỉ trên gold_dev**; không chấm GPT trên gold_final (GPT là nguồn ứng viên gold_final, Q18); ~1–2 USD |
| Q7 | Xử lý bước train dở EXP-040 trong sổ (`ce48d368`) | Ghi huỷ có lý do (Andy "dừng" #1239), không `--recover` — **CHỐT QĐ 82** (huỷ + xoá thư mục tạm sau khi Andy xác nhận đường dẫn) |

## 9. Việc phải làm trước khi code (ngoài EXP này)
- **FID-008 v1.2** (Andy duyệt): bước chuẩn bị ảnh là tham số nguồn nháp (cắt theo mask cáp, chia ô, độ phóng, `max_pixels`) · nguồn (a) hỏi chung + lọc / gộp · ô 5 hai thước · cổng GP5 · ghi bảng đường đi ảnh vào meta nháp.
- Đồng bộ hồ sơ R11 (sổ chia / `gold_role`).

## 10. Truy vết R1–R27 → chỗ xử lý
| R | Nội dung | Ở đâu |
|---|---|---|
| R1 | Đo SAM 3 riêng (mask P / R / F1, trần từ box gold) | §3 ô 4 · §4 |
| R2 | Báo mẫu số gộp (lớp hỏi / không hỏi) | §3 ô 5 |
| R3 | Đếm câu không đọc được | §3 ô 5 |
| R4 | Gold nhỏ, thiên lệch, 5 Good | §3 ô 2 · Q1 · Q3 |
| R5 | Nhãn khách sai nhiều | §2 · §3 ô 7 |
| R6 | Lô không có đáp án vị trí | §3 ô 10 · T4 (lô M / D) |
| R7 | Định nghĩa lớp mượn Hydro | §3 ô 1 (K3) |
| R8 | Cỡ ảnh không đồng nhất | §2 · §4 |
| R9 | Cỡ lô / cách chọn là lựa chọn dự án; ảnh mới | §3 ô 7 (K7) · Q5 |
| R10 | Không chia lô theo nhãn khách | §3 ô 7 |
| R11 | Đồng bộ sổ chia / `gold_role` | §3 ô 0 (K1) · Q2 · §9 |
| R12 | Lô = phần TRAIN đã qua ô 0 (giả lập) | §2 · §3 ô 7 |
| R13 | Prompt / định nghĩa thuộc ô 1, ghi nguồn | §3 ô 1 |
| R14 | Luật cỡ lô / dừng Stage 1 / N | §3 ô 7, 11, 15 · Q5 |
| R15 | Ô 0 cho ảnh mới (giả lập) | §2 · §3 ô 0 |
| R16 | Gold chấm cuối phải chưa lộ | §5 · Q1 |
| R17 | Bảng gold dùng ở ô nào | §5 |
| R18 | Tên gold_andy | toàn README |
| R19 | 143 ảnh `train_dev` chung đơn vị gold_andy | §2 (train_dev không train) |
| R20 | Ứng viên gold gồm mọi model / xem 32 box "không chạm gold" | §3 ô 2 · Q3 |
| R21 | IoU 0,3 + 0,5 + tâm trong vết | §3 ô 5 · GP4 |
| R22 | Gold đủ ảnh Good | §3 ô 2 · Q1 |
| R23 | SAM 3 chạy trên ô cắt, kiểm cách thu ảnh | §4 (K6) |
| R24 | Bảng đường đi ảnh mọi model | §4 |
| R25 | Độ phóng thực = thiết kế | §4 (K5) |
| R26 | 1 câu hỏi mở + cắt / phóng chạy chung | §3 ô 3 (GP1 + GP2) |
| R27 | Ảnh gốc mềm = giới hạn dữ liệu | §2 |

## 11. Ghi chú — so GPT ↔ Qwen chưa cùng điều kiện (CT-050, chạy SAU pipeline chính — Andy #1291)
V0 đọc `exp037.py` / `exp038.py` / config (2026-10-20). GPT S2 (F1 0,44) và Qwen pipeline (0,15) khác điều kiện ở: **gold thiên GPT** (gold_andy dựng từ ứng viên GPT; Qwen 0 ứng viên) · **chọn cách trên cùng 50 ảnh** (4 cách GPT) · **cả dải, không chia ô, ×2 LANCZOS + nén lại JPEG q95** (pipeline: 3 ô, ×2,5 bicubic, PNG, 1 lần nội suy) · **cỡ thực nhận không biết** (máy chủ OpenAI tự thu, `detail: high` — không K5) · không lọc cả cáp / NMS · S2 không qua SAM 3 khi chấm · không KTC · **không tái lập** (`gpt-6.1-sol` không nhận temperature / seed). Giống: cùng 50 ảnh, cùng vùng cắt `crop_xyxy`. Khi chạy (CT-050): GPT đi **cùng đường** `prep` → câu hỏi mở → `region.postprocess` → SAM 3 trên ô → `region_score` (khâu 3, 5, 7–10 giống); ghi giới hạn còn lại (gold thiên GPT, không K5, không tái lập).

## 7b. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-20 | **APPROVED** — Andy #1287 "ok" (QĐ 85); nội dung = v0.4 |
| v0.4 | 2026-10-20 | §8 Q1–Q7 đã chốt: Q1–Q4 / Q7 theo QĐ 82 (Q14 = 50 ảnh gold_final), Q5 / Q6 = QĐ 84. Chờ Andy **duyệt README** (APPROVED) → `config.yaml` + `exp041.py` → Bước 2 |
| v0.3 | 2026-10-20 | Theo CONS-037 §2e (GPT r2, Andy #1266 "ok"): Phần A thành **thang A0–A4** (mỗi bậc đổi 1 yếu tố; A0 / A1 dùng dự đoán EXP-040 đã lưu) · T3b cổng 3 kết quả · T4 đo công tách dương / âm, theo lớp, chất lượng nhãn cuối. Q1 / Q3 nối FID-008 Q14 / Q17 / Q18 |
| v0.2 | 2026-10-20 | Theo CONS-037 (Pilot, Andy #1253 "sửa cập nhật ngay"): thêm **K9** kiểm xuyên suốt 5 ảnh · thứ tự trước GPU **K6 → K5 → K9 → K8** · cờ **`gold_assisted`** (K4 / Q3) · T0 = K1–K9. Không nhận: "point → SAM" (EXP-040 dùng box), số RPT-020 / Hydro gán nhầm cho EXP-040 |
| v0.1 | 2026-10-20 | Kế hoạch chạy lại (Andy #1251): dữ liệu từng tập (V0), khoá chặn từng ô 0–16, đường đi ảnh từng model, gold đúng chỗ, R1–R27, Q1–Q7. Chưa có config / code |
