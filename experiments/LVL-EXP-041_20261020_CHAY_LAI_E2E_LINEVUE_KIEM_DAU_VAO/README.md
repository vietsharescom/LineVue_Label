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

**Hình K9 v2 (CT-051, Andy #1300 "chọn a", 2026-10-21; bước `k9_fig`, không GPU, chỉ pull task CVAT 36):** hình cũ thiếu lớp nhìn được (box thô, mask CVAT chồng mờ, ảnh nhỏ) → vẽ lại **3 ô / ảnh phóng vào dải cáp**: (1) Qwen thô trước NMS + box cả ô bị lọc + ô cắt · (2) sau lọc / NMS có nhãn `vung_nghi #k` + box vào SAM 3 + mask SAM 3 · (3) mask CVAT đọc lại + gold Andy có tên lớp. Kiểm lại `audit.check` **trùng `results/k9.json`** cả 7 ảnh (V0, log `runs/LVL-EXP-041/stdout_20261021T020659Z.log`). Hình cũ giữ nguyên.
[nhiều vết f00000072](figs/k9v2_multi_ied_f00000072_000346.png) · [vết nhỏ f00002748](figs/k9v2_small_ied_f00002748_000510.png) · [vết nhỏ f00001602](figs/k9v2_small_ied_f00001602_000432.png) · [vết lớn f00009106](figs/k9v2_large_ied_f00009106_000804.png) · [vết lớn f00030299](figs/k9v2_large_ied_f00030299_000111.png) · [Good f00008796](figs/k9v2_good_ied_f00008796_000978.png) · [sát mép ô f00022035](figs/k9v2_tile_edge_ied_f00022035_000105.png)
- **Quan sát thêm (V0 từ log `k9_fig`; diễn giải V3):** cả 7 ảnh, Qwen trả **đúng 1 box / ô** (thô = 3 cho 3 ô ở mọi ảnh) → mỗi ô tối đa 1 nháp, trần recall thấp ở ảnh nhiều vết (multi: 10 vết gold, tối đa 3 nháp) — kiểm ở thang A0–A4. Ảnh `f00009106` (Andy hỏi #1300): box cam #2 rộng hơn vết, SAM 3 thu mask về đúng dải đen bên trong (khớp gold `deposit` hẹp) — đúng cách SAM 3 làm, không phải lệch toạ độ (box ↔ đầu vào SAM 3 lệch 0 px, mask CVAT IoU 1,0); gold `deposit` nhỏ bên phải và vết đen lớn **bị bỏ sót** (Qwen chỉ khoanh chấm sáng #1 bên trong vết lớn + chấm #0 phía trên — không có trong gold).
- **Andy xem hình (2026-10-21, #1300):** `f00000072` "mặc dù defect nhỏ nhưng detect ok" — nhìn hình (V3): 3 / 3 nháp trúng gold (#0 `crushed`, #2 phủ 2 `crushed`, #1 `long_scratch`), 6 / 10 vết gold không có nháp (giới hạn 1 box / ô); Andy khoanh thêm 2 chấm không có trong gold. `f00030299`: 2 ô xanh lá là gold (`other` trên vùng bóng, `deposit` phủ nửa dưới cáp), Qwen 0 nháp — Andy khoanh đỏ các vết Qwen bỏ sót; gold ảnh này chờ Andy (a giữ / b ghi sửa sau A0–A4). `f00001602` (Andy xem hình cũ, đọc nhầm ô xanh lá gold là detect): V0 Qwen 3 box cả ô → lọc hết → 0 nháp, sót 4 / 4 gold; Andy khoanh thêm các vết mờ ("light") chưa có trong gold → hình cũ thiếu chú thích màu, dùng `k9v2_*` (mỗi ô có tiêu đề màu). `f00002748`: Andy "bắt tốt" (V3: 3 / 3 nháp trúng, 3 / 6 gold; sót 2 `spaced_strand` + 1 `long_scratch` — đúng chỗ Andy khoanh). `f00022035` (sát mép ô): Andy "hình này khó, vì discoloration (ố) chứ không phải xước; xước nhỏ khó nhận dạng" — Andy khoanh các mảng ố lớn; gold ảnh này 5 vết (1 `long_scratch`, 2 `spaced_strand`, 2 `crushed`), **không có vết ố nào** → gắn với câu hỏi James "đổi màu có là lỗi?" (PA-046 / CT-034).
- **QĐ 86 (Andy #1301 "a"):** thang A0–A4 chấm trên gold_andy v1 **nguyên trạng**, không lập danh sách sửa gold từ các quan sát trên; rủi ro đã biết: nháp trúng vết thật mà gold thiếu bị tính nháp sai → P có thể thấp oan (ghi cạnh bảng thang).

## 4c. Kết quả thang A0–A4 (điểm dừng 2, V0 2026-10-21 ~02:35 UTC)
`exp041.py ladder_gpu` (Qwen A2 50 lượt + A3 150 ô, K5 đạt cả 150 ô; SAM 3 A2 / A3 cả khung, A4 trên ô; log `runs/LVL-EXP-041/stdout_20261021T022339Z.log`) → `exp041.py ladder` ([results/ladder.json](results/ladder.json), [results/ladder.md](results/ladder.md)). 50 ảnh gold_dev, 188 vết, gold_andy v1 nguyên trạng (QĐ 86), `region_score.score` (Hungarian 1-1 box, không xét lớp), KTC 95 % bootstrap theo `physical_unit_id`.

| Bậc | Lượt hỏi | Box thô | Lọc cả ô | Nháp | TP @0,3 | P @0,3 [KTC] | R @0,3 [KTC] | F1 @0,3 | Nháp / ảnh Good | Ảnh 0 nháp | mIoU mask | GP5 (dev) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 nguyên khung, hỏi 5 lớp | 250 | 241 | — | 241 | 4 | 0,017 [0,004–0,033] | 0,021 [0,005–0,044] | 0,019 | 23 | 0 | 0,67 | FAIL |
| A1 cắt cũ "×2", 5 lớp | 250 | 300 | — | 300 | 21 | 0,070 [0,039–0,105] | 0,112 [0,062–0,167] | 0,086 | 20 | 0 | 0,65 | FAIL |
| A2 = A1 + 1 câu hỏi mở + lọc + NMS | 50 | 44 | 24 | 20 | 9 | 0,45 [0,22–0,67] | 0,048 [0,019–0,079] | 0,087 | 1 | 30 | 0,71 | FAIL |
| A3 = A2 + mask cáp + 3 ô + zoom thiết kế | 150 | 146 | 75 | 70 | 17 | 0,24 [0,14–0,36] | 0,090 [0,054–0,130] | **0,132** | 9 | 13 | 0,71 | FAIL |
| A4 = A3 + SAM 3 trên ô | 150 | 146 | 75 | 70 | 17 | 0,24 [0,14–0,36] | 0,090 [0,054–0,130] | **0,132** | 9 | 13 | 0,62 | FAIL |

Mốc (thước khác — EXP-038 `results/score_gold_v1.json`): GPT cắt ×2 P 0,77 / R 0,31 / F1 0,44. *(Đính chính CA-039: nguồn ứng viên gold — xem ghi chú "Nguồn gold" dưới bảng GPT cùng thước.)*

**Đọc (V0 số; diễn giải V3):**
- **Không bậc nào qua GP5** (P ≥ 0,5 và R ≥ 0,3); R cao nhất 0,11 (A1). F1 tốt nhất A3 = A4 (0,13).
- **Nút thắt chính — Qwen trả tối đa 1 box / lượt hỏi** (V0, đếm `vlm_run.parse`): A2 50 lượt → 44 lượt 1 box, 6 lượt 0 box; A3 150 ô → 146 ô 1 box, 4 ô 0 box; **không lượt nào ≥ 2 box** dù câu hỏi ghi "find every visible defect … for each defect". Giả thuyết (V3): ví dụ JSON trong câu hỏi chỉ có 1 phần tử → model chép khuôn. Hệ quả: A3 trần nháp = 150 > 188 vết là không thể đạt R cao; lại thêm **75 / 146 (51 %) box phủ cả ô** bị lọc (23 box lọc chạm vết gold).
- Hỏi 5 lớp (A0 / A1) sinh nhiều nháp sai (20–23 nháp trên ảnh Good); câu hỏi mở (A2–A4) giảm mạnh nháp sai trên Good (1–9) và tăng P, nhưng mất R.
- A3 so A2: cắt theo mask cáp + 3 ô tăng TP 9 → 17 và giảm ảnh 0 nháp 30 → 13.
- **A4 so A3: cùng box, SAM 3 trên ô cho mask kém hơn** (mIoU 0,62 vs 0,71; tầng mask đúng 11 vs 13) — ngược kỳ vọng K6; cần xem (ô cắt bị ép méo về 1008² theo hệ số khác cả khung).
- Tầng "đúng lớp" của phễu = 0 ở A2–A4 là đúng thiết kế (nháp `_region` không lớp, P19) — không phải lỗi.

**Chẩn đoán tách yếu tố (Andy #1304 "làm sao biết đổi sang câu hỏi mở chưa tạo ra cải thiện đo được", V0 — script chẩn đoán CPU trên dự đoán đã lưu, không ghi sổ; bootstrap CẶP theo đơn vị, 2000 lần, `*` = KTC 95 % của hiệu không chứa 0):** A2 đổi cùng lúc 3 thứ so với A1 (5 câu theo lớp → 1 câu mở · 250 → 50 lượt · thêm lọc cả cáp + NMS) → thêm bậc phụ **A1 + lọc + NMS** (giữ 5 câu theo lớp, cắt cũ):

| Bậc | Nháp | P | R | F1 @0,3 |
|---|---|---|---|---|
| A1 | 300 | 0,070 | 0,112 | 0,086 |
| **A1 + lọc + NMS** | 62 | 0,306 | 0,101 | **0,152** |
| A2 (câu mở) | 20 | 0,450 | 0,048 | 0,087 |
| A3 | 70 | 0,243 | 0,090 | 0,132 |

| Hiệu (sau − trước) | ΔP [KTC] | ΔR [KTC] | ΔF1 [KTC] |
|---|---|---|---|
| lọc + NMS (A1+ − A1) | +0,236 [+0,14; +0,37] * | −0,011 [−0,03; 0,00] | +0,066 [+0,04; +0,10] * |
| **câu mở (A2 − A1+)** | +0,144 [−0,05; +0,33] | **−0,053 [−0,10; −0,02] \*** | **−0,065 [−0,12; −0,02] \*** |
| A2 − A1 (cả 3 thứ) | +0,380 * | −0,064 * | 0,000 [−0,04; +0,04] |
| A3 − A2 | −0,207 [−0,42; +0,01] | +0,043 [+0,01; +0,08] * | +0,045 [−0,02; +0,11] |

Đọc (V3): **cải thiện P của A2 đến từ lọc + NMS, không từ câu hỏi mở; câu hỏi mở làm giảm R có ý nghĩa** (5 câu theo lớp = 5 lượt → tới 5 box / ảnh, trong khi Qwen chỉ trả 1 box / lượt). A1 + lọc + NMS (F1 0,152) ≥ A3 (0,132) — A3 hơn A2 về R nhưng hiệu F1 chưa có ý nghĩa. Củng cố: **nút thắt là số box / ảnh**, không phải cách hỏi.

**GPT cùng thước (Andy #1306 "a3 so với gpt trước đây trên cùng mẫu", V0 — script chẩn đoán CPU, dự đoán GPT đã lưu `runs/LVL-EXP-038/gpt_crop.jsonl`, không gọi GPT):** cùng 50 ảnh, cùng gold, cùng `region_score`:

| | Nháp | TP | P @0,3 [KTC] | R @0,3 [KTC] | F1 @0,3 | F1 @0,5 | Nháp / ảnh Good |
|---|---|---|---|---|---|---|---|
| A3 Qwen3-VL-4B | 70 | 17 | 0,243 [0,14–0,36] | 0,090 [0,05–0,13] | 0,132 | 0,108 | 9 |
| GPT S2 cắt cáp ×2 (EXP-038) | 75 | 58 | 0,773 [0,65–0,88] | 0,308 [0,18–0,44] | **0,441** | 0,395 | 0 |
| Hiệu GPT − A3 [KTC cặp] | | | +0,53 [+0,39; +0,68] | +0,22 [+0,10; +0,34] | +0,31 [+0,17; +0,43] | | |

Số GPT trùng EXP-038 (58 TP) → thước nhất quán. Không công bằng hoàn toàn: GPT có góp ứng viên gold còn Qwen thì không; GPT S2 cắt / hỏi khác A3

**Nguồn gold (V0, đếm `provenance.candidate_sources` trong `gold_linevue/v1/annotations.json`, 2026-10-21; đính chính CA-039):** 188 vết = **126 chỉ từ vùng nóng S3–S5** (DINOv2 / PatchCore / AnomalyCLIP: S4 41 · S5 38 · S3 35 · tổ hợp 12) · **60 có GPT tham gia** (S2 32 · S1+S2 20 · S1 4 · tổ hợp 4) · **2 Andy vẽ thêm** · **0 từ Qwen**. → Câu "gold thiên GPT / chủ yếu từ GPT" ghi trước đây **sai**: chỉ 60 / 188 (32 %) có GPT; gold nghiêng về vùng nóng. Thiên lệch đúng là: (a) GPT có góp ứng viên, Qwen không → so GPT–Qwen vẫn lợi cho GPT; (b) recall GPT bị chặn bởi 126 vết chỉ vùng nóng thấy (khớp EXP-038 README dòng 94). (Phản biện GPT `Andy_Note/GPT.md` dòng 433 ghi "114" — số đếm lại V0 là 126.) (CT-050 mới là so cùng đường). Tệp GPT nguyên khung EXP-037 (`gpt.jsonl`) không có trường box đã đổi toạ độ → không chấm ở đây.

**QĐ 87 — khoá A3 (Andy #1303, 2026-10-21):** `exp041.py lock_config_a3` → sổ `linevue` sự kiện `CONFIG_LOCKED`, **config_hash `ecb6905d24ad…`** (run `fc6b1ba4`), ngưỡng GP5 P ≥ 0,5 / R ≥ 0,3 (`pilot_threshold`), chấm trên `gold_final_v1`; SAM 3 **cả khung**; không thử A5. Toàn bộ cấu hình: [results/config_locked.json](results/config_locked.json). Hạn chế ghi kèm: Qwen ≤ 1 box / lượt.

**QĐ 88 — bậc A5 trên dev (Andy #1307), ghi TRƯỚC khi chạy:** A5 = A3, **chỉ đổi câu hỏi**: thêm "There may be several defects: list each defect as a separate item with its own tight bounding box (up to 5 items)" + ví dụ JSON 2 phần tử (thay ví dụ 1 phần tử); giữ âm khó, cắt / ô / zoom, lọc + NMS, SAM 3 cả khung. Câu hỏi đầy đủ + sha256 ghi trong `runs/LVL-EXP-041/ladder_a5_qwen.jsonl`. **A5 = exploratory (Andy #1308):** kết quả gắn nhãn thăm dò, **không tự thay A3**. Tiêu chí gợi ý: ΔF1 @0,3 (A5 − A3), bootstrap cặp 2000 lần theo `physical_unit_id`, cận dưới KTC 95 % > 0; đổi CONFIG_LOCKED cần Andy quyết riêng. Báo kèm ΔP, ΔR, số box / lượt, % box cả ô.

**Kết quả A5 (exploratory, V0 2026-10-21 ~03:31 UTC; prompt_sha256 `9a70bcf476a9…`; log `stdout_20261021T033128Z.log`):**

| | Box / lượt | Box cả ô bị lọc | Nháp | TP | P @0,3 | R @0,3 | F1 @0,3 | Nháp / ảnh Good | Ảnh 0 nháp | mIoU mask |
|---|---|---|---|---|---|---|---|---|---|---|
| A3 | 146 × 1 · 4 × 0 | 75 / 146 (51 %) | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 | 13 | 0,71 |
| A5 | **146 × 1 · 4 × 0** | 82 / 146 (56 %) | 63 | 17 | 0,270 | 0,090 | 0,136 | 9 | 17 | 0,74 |
| A5 − A3 [KTC cặp] | | | | | +0,027 [−0,03; +0,08] | 0,000 [−0,02; +0,02] | +0,004 [−0,03; +0,03] | | | |

Đọc: **câu hỏi cho nhiều box không mở được giới hạn 1 box / lượt** (vẫn đúng 1 box ở 146 / 150 ô, 0 lượt ≥ 2) → **bác giả thuyết "ví dụ JSON 1 phần tử"**; giới hạn nằm ở cách Qwen3-VL-4B trả lời (V3), không ở câu chữ. Hiệu A5 − A3 không đo được (KTC chứa 0) → theo QĐ 88 giữ A3. Hệ quả: muốn thêm box phải **thêm lượt hỏi** (ô nhỏ hơn / phóng tiếp ô bị khoanh cả ô / biến đổi ảnh), không phải sửa câu chữ.

**Qwen có phải "single-proposal" không? (Andy #1314, V0 đếm `boxes_xywh` các lượt EXP-040 đã lưu):** không tuyệt đối — **có điều kiện**. EXP-040 nguyên khung 5 lớp: 241 × 1 box, 9 × 0 (không lượt ≥ 2) · EXP-040 **dải cáp cắt** 5 lớp: 201 × 1, 24 × 0, **20 lượt ≥ 2 box (tới 13)** · s1 nguyên khung: 100 × 1 · s1 dải cắt: 81 × 1, 14 × 0, **5 lượt ≥ 2 (tới 11)**; lượt nhiều box hay là câu hỏi lớp `deposit`. EXP-041 A2 / A3 / A5 (câu hỏi mở): **0 lượt ≥ 2 trên 350 lượt**. Giả thuyết (V3): Qwen liệt kê nhiều box khi câu hỏi **hẹp, cụ thể một loại vết** (+ ảnh dải dài); với câu hỏi mở chung "mọi lỗi" nó gom thành 1 vùng — tức nghi phạm là **câu hỏi mở**, khớp chẩn đoán bootstrap (câu mở giảm R, ΔR −0,053*).

**QĐ 89 — bậc A6–A8 exploratory (Andy #1310 "ok"), ghi TRƯỚC khi chạy** (mỗi bậc đổi 1 thứ so với bậc trước; cùng 50 ảnh dev, câu hỏi A3, SAM 3 cả khung, `region_score`):
| Bậc | Đổi | Cách làm |
|---|---|---|
| A6 | + điểm tin cậy | chạy lại A3 (tham lam) có `output_scores`; điểm box = trung bình hình học xác suất các token sinh ra; **kiểm box trùng A3** (tham lam → phải trùng) |
| A7 | + phóng tiếp ô bị khoanh cả ô | ô nào có box ≥ 90 % ô (bị lọc) → chia 2 × 2 (chồng 10 %), zoom 5 (= 2 × 2,5; hạ nếu vượt `max_pixels`, K5 kiểm), hỏi lại; gộp với nháp A6 bằng lọc + NMS |
| A8 | + biến đổi ảnh | thêm lật ngang + lật dọc mỗi ô A3, quy box về gốc; gộp với A7 bằng lọc + NMS |
Số chính: toàn bộ nháp (không ngưỡng) + hiệu cặp so A3. Phụ (lạc quan, chọn trên dev): quét ngưỡng điểm → đường P–R, AP, F1 tốt nhất. Exploratory — không tự thay A3. Tổng bậc đã thử trên dev: A0–A8 (9) → số dev lạc quan; số công bố chỉ từ gold_final (chấm 1 lần).

**Kết quả A6–A8 (exploratory, V0 2026-10-21 ~04:21 UTC; `a678_gpu` log `stdout_20261021T033857Z.log`, chấm `stdout_20261021T042058Z.log`):**

| Bậc | Lượt | Box thô | Lọc cả ô | Nháp | TP | P @0,3 | R @0,3 | F1 @0,3 | Nháp / Good | Ảnh 0 nháp | mIoU | AP (điểm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A3 | 150 | 146 | 75 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 | 13 | 0,71 | — |
| A6 (+ điểm) | 150 | 146 | 75 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 | 13 | 0,71 | 0,022 |
| A7 (+ ô con 2 × 2) | 450 | 466 | 302 | 159 | 21 | 0,132 | 0,112 | 0,121 | 16 | 2 | 0,70 | 0,016 |
| A8 (+ lật ngang / dọc) | 750 | 757 | 451 | 223 | **32** | 0,144 | **0,170** | **0,156** | 26 | 2 | 0,68 | 0,028 |

| Hiệu so A3 [KTC cặp] | ΔP | ΔR | ΔF1 |
|---|---|---|---|
| A6 | 0 | 0 | 0 (A6 lặp lại A3: **150 / 150 ô box trùng** — tái lập đạt) |
| A7 | −0,111 [−0,20; −0,04] * | +0,021 [0,00; +0,05] | −0,011 [−0,04; +0,02] |
| A8 | −0,099 [−0,19; −0,03] * | **+0,080 [+0,04; +0,12] \*** | +0,024 [−0,01; +0,06] |

Đọc (V0 số; V3 diễn giải):
- **#5 điểm tin cậy (A6) không dùng được để xếp hạng:** AP 0,022; F1 tốt nhất ở ngưỡng thấp nhất (= giữ hết) → xác suất token toạ độ không phân biệt nháp đúng / sai.
- **#2 phóng tiếp ô bị khoanh cả ô (A7):** ô con 2 × 2 phóng ×5 **vẫn bị khoanh cả ô** (302 / 466 box thô bị lọc) → thêm 89 nháp nhưng chỉ +4 TP; P giảm có ý nghĩa, F1 không tăng.
- **#4 lật ngang / dọc (A8): R tăng có ý nghĩa** 0,090 → 0,170 (TP 17 → 32) — cách thêm box hiệu quả nhất tới giờ; đổi lại P giảm (nháp / Good 9 → 26); F1 0,156 cao nhất trong các bậc câu hỏi mở nhưng hiệu F1 so A3 chưa có ý nghĩa.
- `spaced_strand` 0 / 36 ở mọi bậc (A0–A8) — Qwen không bao giờ khoanh được khe hở giữa sợi.

**QĐ 90 — A9 multi-pass che vùng (Andy #1313), ghi TRƯỚC khi chạy:** A9 = A3 + che vùng đã tìm, K = 4. Mỗi ô A3 (đã phóng tới cỡ thiết kế): lượt k hỏi Qwen (câu hỏi A3, có điểm như A6) → dừng nếu **[]** · nếu box **≥ 90 % ô** (theo trục dài, như bộ lọc) · nếu box nằm **> 50 % trong vùng đã che** (box đó bỏ) · nếu đủ **4 lượt**; ngược lại nhận box → SAM 3 trên ô đã phóng với box đó → mask nới 4 px → `cv2.inpaint` (Telea, bán kính 5) → lượt k + 1. Box nhận được của mọi lượt → `region.postprocess` (lọc + NMS) → SAM 3 cả khung → chấm như các bậc khác (+ hiệu cặp so A3). Chạy thử **7 ảnh K9** trước, hình từng lượt `figs/a9_pilot_*.png` → Andy xem → 50 ảnh. Bậc dev thứ 10 (A0–A9).

**Kết quả A9 thử 7 ảnh K9 (V0 2026-10-21 ~05:05 UTC; log `stdout_20261021T050225Z.log`; Qwen + SAM 3 cùng lúc chạy được trên 6 GB, không tràn; `expandable_segments` không hỗ trợ trên Windows — chỉ cảnh báo):** 21 ô → 40 lượt, 20 box nhận; dừng: box cả ô 13 · trùng vùng đã che 7 · đủ 4 lượt 1; số lượt / ô: 1 lượt 8 · 2 lượt 9 · 3 lượt 2 · 4 lượt 2. Cùng 7 ảnh, sau lọc + NMS (script chẩn đoán, không ghi sổ): **A3 13 nháp / 6 TP / 7 FP → A9 20 nháp / 8 TP / 12 FP** (+2 TP đều ở ảnh nhiều vết `f00000072`: 2 / 10 → 4 / 10; ảnh khác không đổi). Nhìn hình (V3): inpaint xoá vết liền mạch, không thấy mảng vá lộ; ở ô nhiều vết Qwen tìm được vết mới mỗi lượt (ô 0 ảnh `f00000072`: 4 lượt 4 chỗ khác nhau, gồm chấm Andy khoanh thêm #1300); ở ô ít vết lượt 2 thường thành box cả ô hoặc khoanh lại chỗ đã che. Hình: [multi](figs/a9_pilot_multi_ied_f00000072_000346.png) · [small 2748](figs/a9_pilot_small_ied_f00002748_000510.png) · [small 1602](figs/a9_pilot_small_ied_f00001602_000432.png) · [large 9106](figs/a9_pilot_large_ied_f00009106_000804.png) · [large 30299](figs/a9_pilot_large_ied_f00030299_000111.png) · [good](figs/a9_pilot_good_ied_f00008796_000978.png) · [tile edge](figs/a9_pilot_tile_edge_ied_f00022035_000105.png). **Chưa chạy 50 ảnh — chờ Andy xem hình.**

**QĐ 92 — A11 = gộp A3 + A8 + A10 + A9 (Andy #1318), ghi TRƯỚC khi chấm:** chạy A9 trên 50 ảnh dev (`a9_gpu --set dev`); gộp nháp sau lọc của 4 bậc (A3 ⊂ A8 vì A6 = A3; A8 gồm ô con A7 + lật) bằng NMS 0,5 (giữ box nhỏ trước, như `region.postprocess`), giữ mask SAM 3 cả khung sẵn có, đếm số bậc nguồn đồng ý. Số chính = A11 tất cả; phụ = **A11_vote2** (chỉ box ≥ 2 nguồn). Chấm như các bậc khác + hiệu cặp so A3. Exploratory.

**Kết quả A9 (50 ảnh) + A11 (V0 2026-10-21 ~10:24 UTC; A9: 129 ô / 256 lượt / 107 box nhận; dừng box cả ô 107 · trùng vùng che 28 · rỗng 14 · đủ 4 lượt 1; chấm `stdout_20261021T102421Z.log`):**

| Bậc | Nháp | TP | P @0,3 [KTC] | R @0,3 [KTC] | F1 | Nháp / 5 ảnh Good | Ảnh 0 nháp | Hiệu F1 so A3 [KTC cặp] |
|---|---|---|---|---|---|---|---|---|
| A3 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 | 13 | — |
| A9 (che + hỏi lại) | 101 | 21 | 0,208 [0,11–0,32] | 0,112 [0,06–0,17] | 0,145 | 13 | 13 | +0,014 [−0,01; +0,04] |
| A11 gộp tất cả | 373 | 38 | 0,102 [0,06–0,15] | **0,202** [0,13–0,27] | 0,136 | 64 | 0 | +0,004 [−0,03; +0,04] |
| **A11_vote2 (≥ 2 nguồn)** | 111 | 29 | **0,261** [0,16–0,38] | 0,154 [0,09–0,22] | **0,194** | 12 | 10 | **+0,062 [+0,03; +0,09] \*** |

- **A11_vote2 là bậc Qwen đầu tiên có F1 hơn A3 đo được** (ΔP +0,018 KTC chứa 0 · ΔR +0,064 [+0,03; +0,10]\*) — bằng chứng **thăm dò trên dev**: KTC bootstrap **chưa hiệu chỉnh** cho việc thử 13 cấu hình rồi chọn cái tốt nhất; P "không giảm" chỉ ở điểm ước lượng (KTC ΔP chứa 0), không phải đã chứng minh (theo phản biện GPT, `Andy_Note/GPT.md` dòng 148–151). 82 / 111 nháp không ghép được gold — một phần có thể là vết thật thiếu trong gold, chưa phân xử. Kiểm lo ngại "A3 nằm sẵn trong A8 nên tự được 2 phiếu" (script chẩn đoán): bỏ phiếu chỉ giữa nguồn độc lập {A8, A10, A9} cho **đúng cùng kết quả** (111 nháp / 29 TP) → không do đếm trùng.
- A11 gộp tất cả: R cao nhất (0,20) nhưng P 0,10, 64 nháp trên 5 ảnh Good.
- Vẫn xa GP5 (R ≥ 0,3 và P ≥ 0,5) và xa GPT S2 (F1 0,44); `spaced_strand` 0 / 36. Đã thử 13 cấu hình trên cùng 50 ảnh dev → số dev lạc quan (bỏ phiếu được ghi trước như biến thể phụ, nhưng vẫn là chọn trên dev).

**QĐ 91 — A10 hỏi theo nhóm hiện tượng vật lý (Andy #1315), ghi TRƯỚC khi chạy — ngoại lệ FID-008 P19 chỉ trên dev:** A10 = A3 (giữ nguyên cắt mask cáp, 3 ô, zoom 2,5 ~12,8 px / token, âm khó, khuôn JSON 1 phần tử như A3, lọc + NMS, SAM 3 cả khung), **chỉ thay 1 câu hỏi mở bằng 4 câu / ô**, mỗi câu một nhóm hiện tượng mô tả bằng hình dạng, không tên lớp dự án:
| Nhóm | Câu mô tả trong câu hỏi |
|---|---|
| G1 | thin scratch or scrape marks: fine lines or grooves running across or along the strands |
| G2 | dents or crushed spots: places where a strand surface is flattened, pressed in or deformed |
| G3 | broken, separated or lifted strands: a strand that is cut, frayed, sticking out, or a visible gap between neighbouring strands |
| G4 | foreign material, deposits or burn marks: lumps, coatings or blackened areas sitting on the strand surface |
4 × 150 ô = 600 lượt (có điểm như A6); gộp mọi câu trả lời của ảnh bằng `region.postprocess` (lọc ≥ 90 % ô + NMS 0,5). Chấm như các bậc khác + hiệu cặp so A3 + recall theo lớp gold. Nếu A10 được chọn → sửa FID-008 P19 trước khi khoá. Bậc dev thứ 11.

**Kết quả A10 (exploratory, V0 2026-10-21 ~05:02 UTC; chấm `stdout_20261021T050200Z.log`):**

| Bậc | Lượt | Box thô | Lọc cả ô | Nháp | TP | P @0,3 [KTC] | R @0,3 [KTC] | F1 | Nháp / Good | Ảnh 0 nháp | mIoU |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A3 | 150 | 146 | 75 | 70 | 17 | 0,243 | 0,090 | 0,132 | 9 | 13 | 0,71 |
| A8 | 750 | 757 | 451 | 223 | 32 | 0,144 | 0,170 | 0,156 | 26 | 2 | 0,68 |
| A10 | 600 | 848 | 524 | 223 | 30 | 0,134 [0,07–0,21] | 0,160 [0,09–0,23] | 0,146 | **45** | 4 | 0,72 |

Hiệu A10 − A3: ΔP −0,108 [−0,18; −0,04] * · **ΔR +0,069 [+0,02; +0,12] \*** · ΔF1 +0,014 [−0,03; +0,06]. Recall theo lớp: crushed 16 / 73 · long_scratch 11 / 56 · welded 1 / 3 · deposit 1 / 12 · other 1 / 8 · **spaced_strand 0 / 36**.
- **Câu hỏi hẹp mở được nhiều box:** 64 / 600 lượt trả ≥ 2 box (tới 16) — so 0 / 350 lượt câu hỏi mở → xác nhận giả thuyết #1314 (single-proposal do câu hỏi mở chung).
- (xem A9 thử bên dưới)
- Nhưng box thêm phần lớn là box cả ô (524 / 848 bị lọc) hoặc nháp sai (45 nháp trên 5 ảnh Good); R tăng ngang A8, P giảm; F1 không hơn A3 có ý nghĩa. Điểm tin cậy vẫn không xếp hạng được (AP 0,022).

### CT-050 — GPT cùng đường A3 (bậc G3), ghi TRƯỚC khi chạy — ĐÃ CHẠY (QĐ 93, ~0,77 USD)
Câu hỏi cần trả lời (GPT.md dòng 174–176): GPT tốt hơn vì **năng lực model** hay vì **cách chuẩn bị ảnh**? → G3 = model GPT của EXP-037 (`gpt-6.1-sol`, `image_detail: high`) trên **đúng 150 ô A3** (cắt mask cáp, 3 ô, phóng tới cỡ thiết kế, bicubic) + **đúng câu hỏi A3** (câu mở + âm khó, JSON `bbox_2d` 0–1000) → `region.postprocess` (lọc + NMS; K5 không áp cho GPT) → SAM 3 cả khung → chấm như các bậc khác + hiệu cặp so A3 / A11_vote2 / GPT S2 + recall theo lớp (nhất là `spaced_strand`) + nháp trên ảnh Good + bổ sung (chỉ G3 / chỉ Qwen / cả hai). **Chỉ gold_dev, không chạm `hold`.** Ngân sách: tự dừng khi chi phí ước > **2 USD** (giá V2 $2 / $10 mỗi 1 M token, EXP-037 §2e). Bước: `ct050_gpt --mode check` (1 ô, in token + ước 150 ô) → Andy ok → `--mode run` → `ct050_sam` → `ladder`. Giới hạn đã biết: gold thiên GPT — G3 giảm khác biệt đường xử lý ảnh, **không** loại bỏ thiên lệch gold.

**Kết quả CT-050 / G3 (V0 2026-10-21 ~11:07 UTC; 150 / 150 ô, 0 câu không đọc được; 166.332 token vào + 43.927 ra ≈ **0,77 USD** giá V2; log GPT `stdout_20261021T104013Z.log`, SAM `…110504Z`, chấm `…110720Z`):**

| Nguồn (cùng 50 ảnh, cùng gold, cùng `region_score` @0,3) | Nháp | TP | P [KTC] | R [KTC] | F1 | F1 @0,5 | Nháp / 5 ảnh Good | Box cả ô bị lọc |
|---|---|---|---|---|---|---|---|---|
| A3 — Qwen3-VL-4B, đường A3 | 70 | 17 | 0,243 [0,14–0,36] | 0,090 [0,05–0,13] | 0,132 | 0,108 | 9 | 75 / 146 |
| A11_vote2 — Qwen tốt nhất (13 cấu hình) | 111 | 29 | 0,261 | 0,154 | 0,194 | — | 12 | — |
| **G3 — GPT, đúng đường A3** | 327 | **62** | 0,190 [0,13–0,25] | **0,330** [0,22–0,44] | **0,241** | 0,163 | 14 | 25 / 353 |
| GPT S2 — cắt dải ×2, câu A-box (EXP-038) | 75 | 58 | **0,773** | 0,308 | **0,441** | 0,395 | 0 | — |

| Hiệu cặp (bootstrap theo đơn vị) | ΔP | ΔR | ΔF1 |
|---|---|---|---|
| **G3 − A3 (chỉ khác model)** | −0,053 [−0,16; +0,03] | **+0,239 [+0,14; +0,34] \*** | **+0,109 [+0,04; +0,17] \*** |
| G3 − A11_vote2 | −0,072 [−0,16; +0,01] | +0,176 [+0,09; +0,26] * | +0,047 [−0,02; +0,11] |
| **G3 − GPT S2 (chỉ khác cách cắt / câu hỏi)** | **−0,584 [−0,70; −0,47] \*** | +0,021 [−0,03; +0,07] | **−0,200 [−0,29; −0,10] \*** |

Bổ sung vết gold (ghép @0,3): G3 vs Qwen A11_vote2 — chỉ G3 37 · chỉ Qwen 4 · cả hai 25 · G3 vs S2 — chỉ G3 14 · chỉ S2 10 · cả hai 48 (hợp 72 / 188). Box / lượt G3: 0 box 30 · 1 box 40 · ≥ 2 box **80 / 150** (tới 11). Recall theo lớp G3: crushed 31 / 73 · long_scratch 23 / 56 · deposit 3 / 12 · other 2 / 8 · **spaced_strand 2 / 36** · welded 1 / 3. GP5 (dev): FAIL (P).

Đọc (V0 số; V3 diễn giải; câu chữ sửa theo phản biện GPT `Andy_Note/GPT.md` dòng 605–618, 695 — không phát biểu thành quy luật chung):
- **Đã đo:** trong CT-050, **thay Qwen bằng GPT trên đường A3 cải thiện recall** (62 vs 17 vết, ΔR +0,24 [+0,14; +0,34]\*); GPT hiếm khi khoanh cả ô (25 / 353 vs Qwen 75 / 146) và trả ≥ 2 box ở 80 / 150 lượt (Qwen 0 / 150) → phản bác giả thuyết "câu hỏi A3 buộc chỉ 1 box". Nhưng 265 / 327 nháp G3 không khớp gold — lợi thế recall ≠ lợi thế công gán nhãn.
- **Đã đo:** **thay toàn bộ cấu hình G3 bằng S2 cải thiện precision mạnh** (0,19 → 0,77, ΔP +0,58\*). **Chưa tách được** nguyên nhân: G3 khác S2 cùng lúc ở cách chia ảnh (3 ô vs 1 dải ×2 xoay), câu hỏi, số lượt và cách gộp / lọc.
- **Chưa chứng minh:** R G3 0,33 ≈ S2 0,31 chỉ gần nhau ở điểm ước lượng (KTC ΔR [−0,03; +0,07]); chưa kiểm định tương đương.
- Bổ sung: G3 ∪ S2 = 72 / 188 (24 vết chỉ một đường GPT thấy) là **trần recall của phép hợp**, chưa phải cấu hình; "cả hai trúng 48" là trùng **vết gold**, chưa chắc hai box trùng nhau đủ để NMS / bỏ phiếu gộp.
- `spaced_strand` vẫn gần 0 với mọi nguồn (Qwen 0, G3 2, S2 3 / 36).

### 4d. Đợt sàng lọc CPU cuối — F0–F3 + E1 (QĐ 94, Andy #1328 "bổ sung vào kế hoạch từ dòng 562 `Andy_Note/GPT.md`"), ghi TRƯỚC khi chạy
Theo phản biện GPT dòng 563–704. **Không gọi GPT / không GPU**: chỉ dùng dự đoán đã lưu (`runs/LVL-EXP-038/gpt_crop.jsonl` = S2, `runs/LVL-EXP-041/ct050_gpt.jsonl` = G3, `runs/LVL-EXP-038/proposals.jsonl` = S3–S5). Cùng 50 ảnh gold_dev, `region_score` @0,3 (phụ @0,5), bootstrap cặp theo `physical_unit_id`. **Exploratory** (đã thử nhiều cấu hình trên dev → KTC chỉ thăm dò; "vượt GPT" phải xác nhận trên tập độc lập).

**Phần 1 — S2 + G3 (không gọi GPT thêm):**
| Cấu hình | Luật (chốt trước) | Mục đích |
|---|---|---|
| F0 | S2 nguyên 75 box | baseline (F1 0,441) |
| F1 | S2 ∪ G3 → NMS 0,5 (giữ box nhỏ trước, như `region.postprocess`) | trần bổ sung |
| F2 | chỉ box S2 và G3 cùng có (IoU box ≥ 0,3 giữa hai nguồn) | precision, nguy cơ mất recall |
| **F3** | giữ toàn bộ S2 + thêm box G3 **độc lập** thoả mọi điều kiện: (a) không trùng S2 (IoU < 0,3 với mọi box S2); (b) tâm box nằm trong hộp dải cáp `crop_xyxy` (`cable_map_full.csv`); (c) chiều theo trục dài cáp ≤ 50 % chiều dài dải; (d) tối đa **2** box thêm / ảnh, ưu tiên box diện tích nhỏ trước (G3 không có điểm tin cậy) | ứng viên ưu tiên (GPT) |

Luật F3 chỉ dùng thông tin có lúc suy luận — **không dùng gold để chỉnh luật** (không chỉnh sau khi thấy số). Báo thêm: matching trực tiếp box S2 ↔ G3 (số cặp IoU ≥ 0,3 / ≥ 0,5). Mốc toán học (GPT dòng 637–641): để F1 hợp > 0,441 khi giữ đủ 14 TP riêng G3, số FP thêm phải < ~35.

**Phần 2 — E1 vùng nóng S3 (DINOv2) / S4 (PatchCore) / S5 (AnomalyCLIP):** câu hỏi: *trong 130 vết S2 bỏ sót, nguồn vùng nóng bổ sung được bao nhiêu vết với bao nhiêu proposal sai?* (i) chấm từng nguồn; (ii) hợp nhất S3 ∪ S4 ∪ S5 (NMS 0,5) có giới hạn proposal / ảnh; (iii) bổ sung khi kết hợp với S2 (giữ S2, thêm proposal không trùng S2). Chỉ số bắt buộc: TP bổ sung · FP bổ sung · **recall `spaced_strand`** · proposal / ảnh · FP trên ảnh Good · F1 · **recall@K, K = 1 / 3 / 5 / 10** proposal / ảnh (xếp theo điểm vùng nóng). Giới hạn ghi trước: 126 / 188 vết gold sinh từ chính S3–S5 → E1 **ưu ái nguồn tạo gold**, chỉ dùng sàng lọc trên dev, không là bằng chứng độc lập.

**Phần 3 — `spaced_strand` riêng:** chấm F0–F3 + E1 trên 36 vết; phân tích vết bỏ sót theo kích thước, chiều dài, độ tương phản, vị trí trên cáp (CPU). Nếu E1 cũng không thấy → chuyển trọng tâm sang nhãn huấn luyện / dữ liệu chuyên biệt (Stage 2), không thêm nguồn zero-shot.

**Tiêu chí dừng (chốt trước):** đây là đợt sàng lọc CPU **cuối**; sau đó chuyển Stage 2 (RF-DETR Small train trên LineVue `train_fit`). Chỉ tiếp tục nghiên cứu ghép nguồn nếu ≥ 1 cấu hình: (1) **F1 hơn S2** với KTC cặp không chứa 0; hoặc (2) tăng recall đáng kể — nhất là `spaced_strand` — với proposal thêm đủ ít để đáng thử đo thời gian duyệt.

**Kết quả đợt sàng lọc (V0 2026-10-21 ~11:19 UTC; `exp041.py screen`, log `stdout_20261021T111907Z.log`; [results/screen.json](results/screen.json), [results/screen.md](results/screen.md)); S3–S5 = box thô `raw_proposals.json` qua cùng bộ lọc trên cáp EXP-038 (tâm trong mask cáp nới 20 px, dài ≤ 0,6 nhịp cáp):**

| Cấu hình | Nháp / ảnh | TP | P | R | F1 @0,3 | Nháp / 5 ảnh Good | spaced_strand (ghép 1-1) | ΔF1 so S2 [KTC cặp] |
|---|---|---|---|---|---|---|---|---|
| F0 S2 | 1,5 | 58 | 0,773 | 0,309 | 0,441 | 0 | 1 / 36 | — |
| F1 S2 ∪ G3 | 7,1 | 71 | 0,201 | 0,378 | 0,263 | 14 | 2 / 36 | −0,179 * |
| F2 S2 ∩ G3 | 1,1 | 49 | 0,891 | 0,261 | 0,403 | 0 | 1 / 36 | −0,038 * |
| F3 S2 + G3 chọn lọc | 3,2 | 62 | 0,388 | 0,330 | 0,356 | 6 | 2 / 36 | −0,085 * |
| E1 S3 / S4 / S5 riêng | 2,8–2,9 | 49 / 54 / 59 | 0,34 / 0,38 / 0,40 | 0,26 / 0,29 / 0,31 | 0,30 / 0,33 / 0,35 | 15 | 10 / 12 / 14 | KTC chứa 0 |
| E1 hợp top 3 / top 5 / top 10 | 3,0 / 5,0 / 8,1 | 70 / 95 / 138 | 0,47 / 0,38 / 0,34 | 0,37 / 0,51 / 0,73 | 0,41 / 0,43 / 0,47 | 15 / 25 / 42 | 16 / 22 / 34 | KTC chứa 0 |
| **S2 + vùng nóng top 1** | 2,5 | 84 | 0,672 | 0,447 | 0,537 | 5 | 5 / 36 | **+0,096 [+0,04; +0,16] \*** |
| **S2 + vùng nóng top 3** | 4,5 | 119 | 0,529 | 0,633 | **0,576** | 15 | 17 / 36 | **+0,135 [+0,03; +0,26] \*** |
| S2 + vùng nóng top 5 | 6,5 | 142 | 0,438 | 0,755 | 0,555 | 25 | 22 / 36 | +0,114 [−0,02; +0,26] |

Box S2 ↔ G3 trực tiếp: 75 vs 327 box, 55 cặp IoU ≥ 0,3 (49 ≥ 0,5). `spaced_strand` (36 vết): cạnh ngắn trung vị 44 px (lớp khác 41,5) · tỉ lệ dài / ngắn 2,0 · tương phản trung vị 0,07; nguồn chạm (IoU ≥ 0,1): S2 5 · G3 10 · S3 14 · S4 18 · S5 18 · không nguồn nào 0.

**Đọc — Đã đo / Giả thuyết / Quyết định:**
- **Đã đo:** ghép GPT S2 với G3 (F1–F3) **không** vượt S2 (ΔF1 âm có ý nghĩa ở cả 3) → hai đường GPT không nên trộn. **S2 + vùng nóng (top 1 / top 3) đạt tiêu chí dừng (1)**: F1 0,54 / 0,58 vs 0,44, KTC cặp không chứa 0; R 0,31 → 0,45 / 0,63; P 0,77 → 0,67 / 0,53.
- **Giới hạn nặng (ghi trước, P0):** 126 / 188 vết gold sinh từ **chính** S3–S5 → **recall của vùng nóng bị thổi phồng** (vết mọi nguồn cùng bỏ sót không có trong gold; vết chỉ vùng nóng thấy thì có). Precision của vùng nóng ít bị ảnh hưởng hơn (Andy đã xét từng ứng viên vùng nóng — giữ / bỏ) nhưng vẫn lợi do cùng bộ lọc EXP-038. `spaced_strand` 34 / 36 ở E1 hợp cũng do vòng tròn này (vết `spaced_strand` gold phần lớn sinh từ vùng nóng).
- **Giả thuyết (V3):** vùng nóng DINOv2 / PatchCore / AnomalyCLIP là nguồn **bổ sung** có giá trị cho GPT S2 (tìm được vết GPT bỏ sót với ~1–3 đề xuất thêm / ảnh) — **chưa chứng minh độc lập**.
- **Quyết định (theo tiêu chí dừng đã chốt):** tiêu chí (1) đạt về hình thức → được phép tiếp tục hướng "S2 + vùng nóng", nhưng **chỉ chấp nhận khi kiểm trên tập độc lập** mà gold **không** sinh từ S2 / S3–S5 (Andy vẽ không xem đề xuất — phản biện GPT dòng 508). Andy quyết.

**Không làm (QĐ 94):** CT-050 bước 2 (G8 / G10 / G9 / G11, ~10 USD) — bỏ. Tối ưu Qwen EXP-041 — dừng. **Cách viết kết quả (CT-052):** tách **Đã đo / Giả thuyết / Quyết định**; không phát biểu "recall do model, precision do pipeline" như quy luật.

### 4e. Nhánh Qwen đổi vai trò — Q0 chẩn đoán nhận dạng + Q1 Qwen trên đường S2 (QĐ 96, Andy #1433 "đồng ý"), ghi TRƯỚC khi chạy
Nguồn: [CONS-040](../../docs/records/consultations/LVL-CONS-040_20261022_QWEN_LOCAL_NANG_F1_035_REQUEST.md) v0.4 §3 (3 / 3 AI: Qwen tự tìm box không lên 0,35; đổi vai trò → xác minh vùng; bước rẻ đầu = Qwen trên đường S2; GPT T3: tách **nhận dạng** khỏi định vị / liệt kê). **QĐ 96 thay phần "dừng tối ưu Qwen" của QĐ 94** chỉ cho Q0 + Q1. Cùng 50 ảnh gold_dev (gold_andy v1 nguyên trạng, QĐ 86) → **exploratory, dev lần 14–15**; không chạm `hold`; 0 USD; không đổi `CONFIG_LOCKED` A3.

**Đính chính trước khi thiết kế (V0, đọc [exp038.py](../LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/exp038.py) dòng 77–80 + `cable_map_full.csv`, CA-043):** GPT S2 = cắt `crop_xyxy` (dải cáp, ví dụ `[798, 0, 1155, 1080]`) → phóng ×2 LANCZOS → JPEG q95 → GPT `image_detail: high`; **không xoay** (cột `rot90 = True` có trong cable map nhưng S2 không dùng). Câu hỏi = `exp037.prompt("A-box")` (context "chỉ xét sợi cáp" + mỗi lỗi box + tên 1–3 chữ, không ví dụ tên). README EXP-038 dòng 28 và CONS-039 §1.4 / CONS-040 §1.5 ghi "xoay 90°" là **sai**.

**Q0 — chẩn đoán nhận dạng YES / NO (GPT T3; bước `q0_crops` CPU → `q0_gpu` → `q0_score` CPU):**
| Mục | Chốt trước |
|---|---|
| Dương | 188 vết gold v1 (box `gold_andy`), giữ lớp để báo theo lớp |
| Âm N1 (chính — đúng bài toán cascade) | ứng viên EXP-038 vòng 1 (`runs/LVL-EXP-038/proposals.jsonl`, 438) **không chạm vết gold** (IoU < 0,1 và IoA < 0,3 với mọi box gold) = ứng viên Andy đã loại; **K-Q0a (V0, `q0_crops` 2026-10-23 01:45 UTC, `runs/LVL-EXP-041/q0_items.json`): dương 188 · N1 184 (438 ứng viên, 254 chạm gold bị bỏ) · N2 100** |
| Âm N2 (phụ) | 2 box ngẫu nhiên / ảnh trong mask cáp, cỡ lấy từ phân bố cỡ box gold, không chạm gold / ứng viên (IoA < 0,1), seed 0 — giới hạn: gold có thể thiếu vết → N2 có thể lẫn vết thật (AUROC thấp oan) |
| Ô đưa Qwen | ô vuông cạnh `s = clamp(4 × cạnh dài box, 128, 640)` px quanh tâm box, dịch vào trong ảnh, phóng thẳng 448 × 448 bicubic (một lần nội suy) |
| Hai biến thể | **M (chính):** vẽ khung đỏ mảnh 2 px quanh box trên ô + câu *"This is a close-up of an overhead power-line cable (stranded conductor). Does the marked region contain a visible structural defect in the cable conductor? Answer YES, NO, or UNCERTAIN."* · **N:** không khung, câu *"… Does the center of this image contain …"* (GPT T5 — đo ảnh hưởng khung) |
| Điểm | log-xác suất có điều kiện của **cả chuỗi trả lời** "YES" và "NO" ngay sau lượt assistant (cùng ảnh, cùng câu); `s = σ(log P(YES) − log P(NO))`; ghi thêm câu trả lời tham lam (YES / NO / UNCERTAIN) — **không** dùng xác suất token toạ độ |
| Chỉ số | **AUROC dương vs N1 (chính)** · AUPRC · AUROC vs N2 · vs N1 ∪ N2 · AUROC theo lớp (spaced strand riêng) · tỉ lệ UNCERTAIN · s / lượt; KTC 95 % bootstrap theo `physical_unit_id` 2000 lần |
| **Luật quyết (QĐ 96 sửa — ba trạng thái, FID-017 v0.5 §3.9)** | Q0 là **pilot** (ô "lý tưởng" quanh vết đã biết, gold v1 lệch nguồn) · **PASS** AUROC (M, dương vs N1) ≥ 0,70 → viết README Q3 · **FAIL** cận trên KTC 95 % < 0,70 → hạ ưu tiên cascade **với thiết lập này** (không kết luận "Qwen không nhận dạng được") · **INCONCLUSIVE** còn lại → Andy quyết. Quyết định chính thức về cascade = Q3 trên dev mới |

**Q1 — Qwen trên đúng đường S2 (bước `qs2_gpu` → `qs2_score`):**
| Mục | Chốt trước |
|---|---|
| Ảnh — **2 biến thể (Andy #1437, sửa QĐ 96)** | **Q-S2** = đúng `exp038.items()`: cắt `crop_xyxy` → ×2 LANCZOS, **không xoay** (= GPT S2, so trực tiếp) · **Q-S2r (trọng tâm Andy)** = cắt `crop_xyxy` → **xoay 90° (cáp nằm ngang)** → ×2 LANCZOS; box Qwen xoay ngược về hệ dải dọc rồi cộng gốc `crop_xyxy` (test lệch 0 px). Hiệu cặp **Q-S2r − Q-S2** = tác dụng của xoay |
| `max_pixels` | nâng lên **2,4 MP** để Qwen nhận đúng ×2 (dải 357–525 × 1080 → 0,71–1,05 × 2,16 MP = 1,5–2,3 MP > 1,0 MP hiện tại — nếu giữ 1,0 MP sẽ bị thu như EXP-040 ×1,6); **K-Q1a**: ghi `resized_wh` thực mỗi lượt, khớp thiết kế; VRAM thử 3 ảnh dải rộng nhất trước — OOM → hạ zoom tới mức vừa, ghi `zoom_used`, báo Andy |
| Câu hỏi | `exp037.prompt("A-box")` nguyên văn (sha256 ghi log) — cùng câu GPT S2 |
| Model | Qwen3-VL-4B NF4 như A3; tham lam; `max_new_tokens` 1024 (cho nhiều box) |
| Hậu xử lý | `analyze037.parse` (bbox 0–1000 → px ô) → cộng gốc `crop_xyxy` → `region.postprocess` (lọc box ≥ 90 % dải theo trục dài + NMS 0,5) → SAM 3 cả khung → `region_score` @0,3 |
| Báo | P / R / F1 + KTC · số box / lượt · % box cả dải · ảnh 0 nháp · nháp / 5 ảnh Good · recall theo lớp · **hiệu cặp so A3, A11_vote2, GPT S2** |
| 8-bit (một lần) | sau Q-S2 / Q-S2r NF4, trên biến thể F1 cao hơn: thử load `load_in_8bit` toàn GPU (không offload); vừa → chạy lại Q-S2 + hiệu cặp so NF4; OOM / cần offload → bỏ, ghi log |
| **fp16 offload (Andy #1440)** | cùng biến thể: Qwen 4B **fp16 đầy đủ**, `device_map` GPU + CPU (RAM 31,8 GB V0), không nén → hiệu cặp **fp16 − NF4** cùng 50 ảnh, **khoá cùng tiền xử lý / câu hỏi / giải mã** = ảnh hưởng của lượng tử trên thiết lập này; chậm (ước 1–3 phút / ảnh, V3) → chỉ chẩn đoán; chạy nền, log tiến độ · cận dưới KTC ΔF1 > 0 → NF4 gây hại đo được → báo Andy xét GPU thuê (tiền + gửi ngoài, L4) · KTC chứa 0 **và** hẹp (±0,03) → "**chưa thấy tác động lớn của NF4 trên thiết lập này**" · KTC rộng → INCONCLUSIVE. **Không** kết luận "GPU / lượng tử không phải nút thắt" (CONS-040 §2e Y16) |
| **Luật quyết (QĐ 96 sửa — ba trạng thái)** | mỗi biến thể: **PASS** F1 ≥ 0,25 **và** cận dưới KTC ΔF1 (so A3) > 0 · **FAIL** F1 < 0,25 **và** cận trên KTC ΔF1 (so A3) < +0,05 · **INCONCLUSIVE** còn lại. **Cả hai FAIL** → dừng hẳn hướng Qwen tự tìm box (với thiết lập đã thử) · INCONCLUSIVE → mặc định dừng theo giới hạn thời gian, ghi "dừng vì không đủ bằng chứng" (không phải "đã chứng minh vô hiệu"), Andy có thể gia hạn · một biến thể PASS → biến thể tách yếu tố (3 ô + câu S2 · dải + câu A3) chờ Andy duyệt riêng |

**Kết quả Q0 + Q1 (V0, 2026-10-23 01:48–02:18 UTC; log `runs/LVL-EXP-041/stdout_20261023T014816Z.log` (q0_gpu) · `…020858Z` (q0_score) · `…020938Z` / `…021314Z` (qs2_gpu) · `…021712Z` / `…021725Z` (qs2_sam) · `…021819Z` (qs2_score); [results/q0.md](results/q0.md) · [results/qs2.md](results/qs2.md)). Lần chạy đầu q0_gpu (01:46) lỗi trước khi ghi dòng nào (`mm_token_type_ids` không nối khi thêm token trả lời — đã sửa):**

| Q0 (pilot) | AUROC dương vs N1 [KTC] | AUPRC | vs N2 | YES / NO | Quyết |
|---|---|---|---|---|---|
| **M** (khung đỏ) | **0,783 [0,731; 0,832]** | 0,809 | 0,751 | 65 / 407 | **PASS** |
| N (không khung) | 0,698 [0,618; 0,781] | 0,721 | 0,647 | 65 / 407 | phụ |
AUROC theo lớp (M, vs N1): crushed 0,78 (73) · long scratch 0,78 (56) · **spaced strand 0,76 (36)** · deposit 0,86 (12) · other 0,81 (8) · welded 0,84 (3). Câu trả lời tham lam lệch hẳn về NO (65 YES / 472) → **điểm `s` xếp hạng được dù câu trả lời chữ hầu như luôn NO**; M và N trùng tổng 65 / 407 nhưng khác ở 74 / 472 mục, `s` lệch trung bình 0,16 (kiểm, không phải lỗi). Đọc (V3): khung đánh dấu giúp (+0,085 điểm ước lượng); Qwen **nhận dạng** được vùng khoanh sẵn (kể cả spaced strand 0,76) dù **không tự tìm** được (0 / 36 ở A0–A11) — khớp chẩn đoán "vai trò sai" (CONS-040). Giới hạn: ô "lý tưởng" quanh vết đã biết, gold v1 lệch nguồn, dev lần 14 → kết luận chỉ cho thiết lập này.

| Q1 | Nháp | TP | P [KTC] | R [KTC] | F1 | Box / lượt | Lọc cả dải | ΔF1 − A3 [KTC] | ΔF1 − GPT S2 | Quyết |
|---|---|---|---|---|---|---|---|---|---|---|
| Q-S2 (không xoay) | 5 | 1 | 0,20 | 0,005 | 0,010 | 1 box ở 50 / 50 lượt | 45 / 50 | −0,121 [−0,175; −0,066] | −0,431 | **FAIL** |
| **Q-S2r** (xoay 90°) | 17 | 10 | 0,588 [0,33; 0,81] | 0,053 [0,02; 0,08] | 0,098 | 1 box ở 50 / 50 lượt | 33 / 50 | −0,034 [−0,090; +0,017] | −0,344 | **FAIL** |
Q-S2r − Q-S2: ΔF1 **+0,087 [+0,035; +0,137]** (xoay giúp có ý nghĩa), ΔR +0,048 [+0,019; +0,077]. K-Q1a: cả 100 lượt K5 đạt (đúng cỡ ×2), ~4 phút / 50 ảnh. Đọc (V0 số; V3 diễn giải): trên **dải nguyên một lượt / ảnh**, Qwen vẫn trả **đúng 1 box / lượt** và phần lớn box phủ cả dải → trần ≤ 50 nháp / 188 vết; **cả hai FAIL** theo luật QĐ 96 → **dừng hẳn hướng Qwen tự tìm box** (với thiết lập đã thử). GPT S2 tốt nhờ **model trả nhiều box** trên cùng đường ảnh, không nhờ riêng cách cắt. Xoay làm cáp nằm ngang giảm box cả dải 45 → 33 và tăng P lên 0,59 → gợi ý (V3) cho ô của cascade: đưa cáp nằm ngang.
8-bit / fp16: Q1 cả hai FAIL → **chuyển sang Q0 biến thể M** (QĐ 99, Andy #1452). Đổi sang **một forward / ô** (`_yesno_fast`: 4 chuỗi trả lời đều 1 token) — **kiểm V0: log P lệch 0 so 4 forward** trên 6 mục, 0,24 s / mục. **Kết quả (V0, 2026-10-23 02:30–02:43 UTC; log `…023043Z` / `…023428Z` / `…024338Z`; [results/q0.md](results/q0.md)), dương vs N1, cùng 372 mục:**
| Lượng tử | Thiết bị | AUROC [KTC] | Δ so NF4 [KTC cặp] | Quyết (`decide_fp16`) | s / ô |
|---|---|---|---|---|---|
| NF4 (mốc) | cuda:0 | 0,783 [0,731; 0,832] | — | — | 0,24 |
| int8 | cuda:0 | 0,790 [0,741; 0,838] | +0,008 [−0,022; +0,038] | INCONCLUSIVE (KTC rộng hơn ±0,03) | 0,38 |
| **fp16 đầy đủ** | cuda:0 + CPU (offload) | **0,812 [0,771; 0,854]** | **+0,030 [+0,005; +0,054]** | **NF4_HARM** (đo được, nhỏ) | 1,11 |
Đọc (V3): lượng tử 4-bit làm giảm nhẹ khả năng **nhận dạng** (~0,03 AUROC); fp16 **chạy được trên chính máy RTX 2060 + 32 GB RAM** ở 1,1 s / ô → với vai trò xác minh (vài–10 ô / ảnh) **không cần GPU thuê**. Không phải nút thắt chính (Q1 FAIL vì 1 box / lượt, không vì lượng tử).

**Q3 (sau Q0, chưa duyệt) — luật quyết đã chốt (QĐ 96 sửa, ba trạng thái):** **PASS** ΔP so chỉ đề xuất ≥ +0,10 **và** cận dưới KTC ΔF1 > 0 · **FAIL** cận trên KTC ΔP < +0,10 **hoặc** cận trên KTC ΔF1 < 0 → dừng Qwen làm bộ xác minh (thiết lập đã thử) · **INCONCLUSIVE** còn lại → không gọi là "không hiệu quả"; theo giới hạn thời gian / Andy quyết.
Thứ tự chạy: `q0_crops` (CPU, kiểm K-Q0a) → `q0_gpu` → `q0_score` → `qs2_gpu` (K-Q1a trước) → `qs2_score` → (8-bit một lần) → báo Andy. Ước GPU (V3): Q0 ~1.000 lượt ngắn ≈ 15–30 phút · Q1 2 × 50 lượt ≈ 10–20 phút. Code bước mới viết trong `exp041.py` + test toạ độ ô / quy box (ô Q0 chứa đúng box; Q1 box quy về ảnh gốc lệch 0 px như K9).

### 4f. Q3 — cascade bản đồ / GPT đề xuất → Qwen YES / NO (FID-017 v1.0 F8.1), ghi TRƯỚC khi chạy — **Andy duyệt #1454 "đồng ý thêm nhánh GPT S2 → Qwen Verify vào Q3"**
**Bổ sung khi duyệt:** nhánh **GPT S2 → Qwen** (75 box GPT S2 từ cache EXP-038, **không gọi API**, 0 USD; cùng ngưỡng `t`) · biến thể phụ **fp16 offload** (Q0: fp16 − NF4 ΔAUROC +0,030 [+0,005; +0,054], 1,1 s / ô) — **nhánh chính vẫn NF4** như ghi trước, fp16 báo kèm.
Mở vì Q0 PASS (§4e). Vai trò Qwen = **xác minh / lọc**, không tìm vùng (QĐ 99). Exploratory trên 50 ảnh gold_dev (dev lần 15+), 0 USD; mốc cho F8.1 trên bản đồ hiện tại — kết luận chính thức cần bản đồ F3 + dev mới F8.5.
| Mục | Chốt trước |
|---|---|
| Đề xuất | bản đồ hiện tại EXP-038 S3 / S4 / S5 qua cùng bộ lọc trên cáp (`_heat_preds`), hợp + NMS theo `rank_pct` (= "E1 hợp" §4d) → **top 10 / ảnh** (một lượt Qwen cho cả 10; các K nhỏ hơn lấy con) |
| Ô + câu | **đúng thiết lập Q0 PASS**: ô vuông 4× cạnh dài (128–640 px) → 448 × 448, khung đỏ 2 px (biến thể M), câu `Q0_PROMPTS["M"]`, NF4, `_yesno_fast` (một forward / ô) |
| Quyết giữ / bỏ | Qwen **không sinh box**; đề xuất giữ khi `s ≥ t`. **Ngưỡng `t` không dùng nhãn** (không chỉnh theo gold): `t` = trung vị `s` của mọi đề xuất top 10 trên 50 ảnh (giữ ~50 % — quy tắc ghi trước). Đường P–R quét `t` báo kèm = **thăm dò** (chọn trên dev) |
| So với (cùng K) | **chỉ đề xuất** top K (K = 3 · 5 · 10) vs **cascade** (top 10 → lọc `s ≥ t` → giữ tối đa K theo `s`) · thêm cặp F4: **S2 + bản đồ top 3** vs **S2 + bản đồ đã lọc Qwen** (thêm tối đa 3 / ảnh, không trùng S2) |
| Đo | sensitivity (đề xuất trúng gold được giữ) · specificity (đề xuất không trúng bị loại) · P / R / F1 @0,3 end-to-end + KTC · **ΔP, ΔF1 cặp** (bootstrap theo đơn vị) · FN do Qwen theo lớp (spaced strand riêng) · AUROC `s` trên đề xuất (trúng / không) · nháp / 5 ảnh Good · theo `run` · giây / ô |
| **Luật quyết (QĐ 96, ba trạng thái)** | so sánh chính = **K = 3** (khớp F3 mặc định): **PASS** ΔP ≥ +0,10 **và** cận dưới KTC ΔF1 > 0 · **FAIL** cận trên KTC ΔP < +0,10 **hoặc** cận trên KTC ΔF1 < 0 · còn lại INCONCLUSIVE (`qwen_verify.decide_cascade`) |
| Giới hạn ghi trước | 126 / 188 vết gold v1 do chính các bản đồ này đề xuất → recall "chỉ đề xuất" bị thổi phồng; so sánh **tương đối** cascade vs chỉ đề xuất (cùng đề xuất) ít bị ảnh hưởng hơn nhưng vẫn là dev; ứng viên Andy đã loại (N1) chính là FP của đề xuất → Q0 và Q3 dùng chung dữ liệu loại → không độc lập với Q0 |
Bước: `q3_gpu` (Qwen trên top 10 / ảnh, ghi tiếp được) → `q3_score` (CPU) → `results/q3.json` + `q3.md`.

**Kết quả Q3 (V0, 2026-10-23 02:45–02:54 UTC; log `…024515Z` (nf4) · `…024736Z` (fp16) · `…025441Z` (score); [results/q3.md](results/q3.md)). Kiểm khớp: "chỉ đề xuất" bản đồ top 3 F1 0,414 (TP 70), GPT S2 0,441, S2 + bản đồ top 3 0,576 = đúng số §4d.**
| Cặp (NF4 = chính; sau lọc − trước lọc) | Trước → sau: P · F1 · nháp / 5 ảnh Good | ΔP [KTC] | ΔF1 [KTC] | Quyết |
|---|---|---|---|---|
| **Bản đồ K = 3 (so sánh chính)** | 0,467 → 0,530 · 0,414 → 0,441 · **15 → 9** | +0,063 [−0,010; +0,132] | +0,027 [−0,031; +0,083] | **INCONCLUSIVE** |
| Bản đồ K = 5 | 0,382 → 0,446 · 0,435 → 0,444 · 25 → 11 | +0,065 [+0,016; +0,115] | +0,009 [−0,041; +0,061] | INCONCLUSIVE |
| Bản đồ K = 10 | 0,342 → 0,436 · 0,466 → 0,451 · 42 → 11 | +0,094 [+0,051; +0,136] | −0,015 [−0,067; +0,036] | INCONCLUSIVE |
| **GPT S2 → Qwen** | 0,773 → 0,779 · 0,441 → 0,414 · 0 → 0 | +0,006 [−0,023; +0,048] | **−0,027 [−0,056; −0,002]** | **FAIL** |
| S2 + bản đồ (đã lọc) | 0,529 → 0,567 · **0,576 → 0,596** · 15 → 9 | +0,038 [−0,009; +0,086] | +0,020 [−0,027; +0,065] | FAIL (cận trên ΔP < 0,10) |
fp16 (phụ): bản đồ K = 3 ΔP +0,056, ΔF1 +0,014, nháp Good 15 → **7** — INCONCLUSIVE; GPT S2 INCONCLUSIVE (ΔF1 −0,033 [−0,077; +0,003]).
**Chẩn đoán trên đề xuất thật (NF4 / fp16):** AUROC `s` trên đề xuất bản đồ **0,670 / 0,683** (thấp hơn Q0 0,783 / 0,812 — đúng cảnh báo "ô lý tưởng") · sensitivity 0,62 · specificity 0,56 · trên đề xuất GPT: specificity **0,12** (Qwen gần như không loại được box sai của GPT — box sai của GPT trông như vết, hoặc là vết thật gold thiếu; chưa phân xử) · vết gold mất do lọc (K = 3): crushed 9 · **spaced strand 9** · long scratch 2 · deposit 1 · other 1.
**Mốc cùng bài toán (V0, script chẩn đoán CPU trên `q3_qwen.jsonl`, chạy sau khi xem kết quả → thăm dò):** trên 404 đề xuất bản đồ top 10 — điểm **bản đồ** (`rank_pct`) AUROC 0,638 [0,555; 0,722] · **Qwen `s`** 0,670 · Qwen − bản đồ +0,032 [−0,044; +0,109] (chưa đo được hơn) · **kết hợp hạng (bản đồ + Qwen, trung bình hạng)** 0,680 · **kết hợp − bản đồ +0,042 [+0,006; +0,078]** (fp16: +0,050 [+0,016; +0,085]) → Qwen mang **thông tin bổ sung** cho điểm bản đồ (đo được), chưa thay thế được.
**Đọc (V0 số; V3 diễn giải):** (1) lọc Qwen **giảm mạnh báo sai trên ảnh lành** (15 → 9 / 7) và tăng P ở mọi K, nhưng chưa đạt ngưỡng ΔP ≥ +0,10 ở K = 3 và có mất vết (spaced strand 9) → INCONCLUSIVE, **không** gọi là "không hiệu quả"; (2) **không lọc GPT S2** (FAIL — mất vết thật, không loại được box sai); (3) dùng Qwen tốt nhất như **một điểm số thêm, kết hợp với điểm bản đồ** (F8.1 V1 "điểm bản đồ + `s`") thay vì cổng giữ / bỏ một mình — cần ghi trước luật kết hợp rồi đo trên bản đồ F3 + dev mới; (4) kết luận chỉ cho bản đồ hiện tại (kho B0, phân vị / ảnh) trên gold v1 lệch nguồn.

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
