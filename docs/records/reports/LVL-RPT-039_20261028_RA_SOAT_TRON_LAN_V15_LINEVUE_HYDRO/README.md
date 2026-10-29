# LVL-RPT-039 — Rà soát toàn hệ thống: trộn lẫn giữa `linevue` v1.5 (đóng băng) và `linevue_hydro` (mới) · cần cô lập gì · đề xuất quy định mới
ID: LVL-RPT-039 | Version: v0.4 | Status: DRAFT | Date: 2026-10-28
Truy vết: SRS-CS-012 (không gộp dữ liệu khách — SL1-a) · SRS-CS-003 / 004 (gold) · SRS-P1-005 / 006 / 007 (pipeline) · ràng buộc SRS D-01 · QĐ 161–170 (QĐ 170 sửa #2178: ở lại LVL, dự án mới `linevue_hydro`) · [LVL-RPT-038](../LVL-RPT-038_20261028_MIGRATE_LVL_SANG_AUTOLINE/README.md) · [LVL-CONS-052](../../consultations/LVL-CONS-052_20261028_KIEM_PHUONG_AN_MIGRATE_AUTOLINE.md) · [LVL-CONS-053](../../consultations/LVL-CONS-053_20261028_KIEM_RA_SOAT_TRON_LAN_RPT039.md) (GPT kiểm v0.1 → v0.2)
Yêu cầu: Andy #2181 "việc này rất quan trọng. phải tổng ra soát tính trộn lẫn nhau và cả hệ thống iso srs kiến tr1uc dataset claude.md...tổng ra soát từ đầu báo cáo cần cô lạp hay gì và đưa vào quy đ5inh mới th61 nào"
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (duyệt trước khi sửa hệ thống) — chưa gửi ai

## 1. Tóm tắt
- **Bối cảnh:** QĐ 170 (sửa #2178) cho **hai dự án cùng sống trong một repo**: `linevue` v1.5 **đóng băng**, `linevue_hydro` **đang làm** (chuẩn Hydro, QĐ 164–169). Hệ thống hiện tại được viết cho **một dự án** nên nhiều chỗ chưa phân biệt hai bên.
- **Kết quả rà (V0, đọc tệp thật):** **38 điểm rủi ro** ở 8 tầng — **12 mức Cao**, 19 Trung bình, 7 Thấp (+ 2 mục đã tốt, giữ) (v0.3: +C4, +D9 từ GPT đọc `linevue.project.yaml`; v0.4: +A5 licence Hydro, +D10–D12 từ `hydro_sim.project.yaml` — §9.3). Bảng §3–§4 là bản v0.3; điểm v0.4 ở §9.3.
- **Mới v0.4 — A5 (Cao):** dataset Hydro là **CC BY-NC-SA** (không thương mại) theo chính tệp licence và thẻ DS-001; QĐ 161 "Kinectrics có giấy phép" **chưa có văn bản trong repo** → lưu văn bản trước lượt train gộp đầu tiên.
- **§9:** toàn bộ ý kiến kiểm chéo (GPT 2 lượt, 24 ý) + phân tích từng ý. **Đang chờ thêm đánh giá** — Andy chưa duyệt. **Code lõi đã cô lập tốt** (đọc #2176); chỗ trộn nằm ở **tài liệu nền, script, kho dẫn xuất, ontology, hồ sơ và kế hoạch**.
- **3 điểm nặng nhất:**
  1. **Mâu thuẫn với đề bài:** slide James SL1-a *"Client data is never pooled"* (SRS-CS-012) ↔ QĐ 162 "toàn bộ Hydro làm nền huấn luyện + kết hợp LineVue" + QĐ 165 dataset ngoài. Chưa có dòng SRS giải thích (D-01 ghi "dòng SRS mới chờ Andy duyệt"). **Không được tự quyết** — cần Andy (và có thể James).
  2. **21 script ghi cứng vào `projects/linevue/`** — chạy lại cho việc mới sẽ ghi vào kho v1.5. Đã trộn sẵn 1 chỗ: bảng chuẩn vết **Hydro** nằm trong `projects/linevue/chuan_vet/`.
  3. **Cùng mã lớp, khác nghĩa:** `deposit` có 3 định nghĩa (linevue v1.5 dv3 · hydro_sim dv2 · chuẩn Hydro QĐ 166); tệp nhãn xuất (CVAT / COCO) chỉ mang tên lớp → trộn nhãn không thấy được.
- **Đề xuất:** **QĐ 171 + AIMS_MANUAL §16 "Nhiều dự án trong một repo"** (11 luật P1–P11, §6) + thứ tự làm 5 bước (§7). **Chưa sửa gì** — chờ Andy duyệt (§8).
- **Kiểm chéo (CONS-053, GPT):** đồng ý chủ trương, không phản bác điểm rà nào; v0.2 thêm: **manifest đóng băng v1.5** (626 test xanh ≠ dữ liệu an toàn) · phân 4 loại dữ liệu trước SRS D-13 + **tạm dừng gộp dữ liệu train** · trường nhãn xuất thêm nguồn dataset + bảng quy đổi · sổ dự án theo 3 loại độc lập · thứ tự mới: khoá baseline trước.

Mức chắc chắn: **V0** đọc / đếm trên tệp · **V1** nguồn gốc · **V3** suy luận / đề xuất. Mức rủi ro: **Cao** = có thể làm hỏng v1.5 hoặc sai đề bài · **TB** = gây nhầm / mất truy vết · **Thấp** = lỗi thời, sửa khi tiện.

## 2. Phạm vi và cách rà
Đã đọc (V0, 2026-10-28): `CLAUDE.md` · `docs/iso/AIMS_MANUAL.md` (§6 bảng đường dẫn, §13.2) · `docs/iso/SRS.md` (§0 slide, §3, §5b D-01…D-12) · `docs/iso/SOFTWARE_ARCHITECTURE.md` · `configs/projects/*.yaml` · `src/lvl/` (project.py, store.py, pipeline.py, linevue_models.py + grep toàn bộ) · `scripts/*.py` (grep đường dẫn) · cây `data/`, `models/`, `projects/` · 5 mẫu hồ sơ (EXP / FID / DS / CONS / REF) · 59 README EXP · `configs/pipeline_map.yaml` + `scripts/progress.py` · `CONS_CONTEXT_LINEVUE.md` · QĐ 161–170 trong PROJECT_STATUS.
Chưa rà sâu: nội dung 59 EXP / 39 RPT từng tệp (chỉ đếm trường dự án) · CVAT server (không truy cập) · Jira.

## 3. Kết quả rà theo tầng
### 3.A Đề bài và yêu cầu (SRS)
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| A1 | SRS §0 SL1-a: *"Client data is never pooled, so every project starts here"* → SRS-CS-012, BO-05, ARCH §3 luật 3. QĐ 162: "toàn bộ dataset Hydro làm nền huấn luyện + kết hợp LineVue"; QĐ 165 / 163: dataset ngoài; RPT-037 §7 kho gộp v1–v4 | `linevue_hydro` **gộp nhiều nguồn để train** — đọc thẳng thì trái đề bài. Có thể hiểu: Hydro + dataset ngoài là dữ liệu **công khai / có giấy phép**, không phải "dữ liệu khách khác" — nhưng đó là **diễn giải**, chưa ai duyệt | **Cao** | Andy quyết diễn giải → **SRS D-13** (dòng mới) ghi rõ: gộp gì, với điều kiện gì; nên hỏi James (thêm vào K10) |
| A2 | D-01 ghi "ĐỔI — QĐ 161 / 162 … dòng SRS mới chờ Andy duyệt" | dòng SRS mới **chưa viết** — yêu cầu hiện hành của `linevue_hydro` không có trong SRS → trái luật "việc phải có trong SRS" | **Cao** | viết dòng SRS cho giai đoạn Hydro (D-13 + yêu cầu bộ lớp 7 + `other`) → Andy duyệt |
| A3 | Cột "Trạng thái" SRS-P1-002…007 ghi "chưa làm" dù đã có EXP / FID (kế hoạch D10) | trạng thái **không ghi theo dự án** — "đã làm" cho v1.5 ≠ cho `linevue_hydro` | TB | thêm cột / ghi chú dự án vào cột Trạng thái |
| A4 | SRS-P1-001 → QĐ 65 test bàn giao `handover50_v2` | là phép thử **của v1.5** (nhãn v1.5) | TB | ghi rõ "thuộc `linevue` v1.5"; `linevue_hydro` cần bộ bàn giao riêng sau chấm lại |

### 3.B Tài liệu nền (CLAUDE.md · AIMS · kiến trúc · bối cảnh tư vấn)
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| B1 | `CLAUDE.md` dòng 8: *"Hydro chỉ làm dataset thử khi chưa có dữ liệu LineVue"* | **trái QĐ 161 / 162 / 164 / 166** (Hydro = chuẩn nhãn + nền huấn luyện). Claude đọc tệp này **mỗi phiên** → dẫn sai | **Cao** | sửa dòng 8; thêm 3 dòng: hai dự án + trạng thái · v1.5 đóng băng · trỏ AIMS §16 |
| B2 | AIMS không có khái niệm "nhiều dự án trong repo"; §5 mã hồ sơ không mang dự án; §13.2 "Kho dữ liệu LineVue luôn mới" gắn cứng `projects/linevue/data/labels` | luật kho dữ liệu chỉ áp cho v1.5; `linevue_hydro` không có luật kho | **Cao** | thêm **§16** (luật P1–P11); §13.2 viết theo `projects/<project_id>/` |
| B3 | AIMS §6 bảng đường dẫn: ~25 dòng script mô tả ghi vào `projects/linevue/…` | bảng đăng ký không phân dự án | TB | thêm cột / ghi chú "dự án" cho dòng script; dòng mới cho `linevue_hydro` |
| B4 | Dòng trạng thái đầu AIMS: "v2.1 DRAFT — chờ duyệt lại" trong khi lịch sử tới v2.9 APPROVED | lỗi thời (không trộn dự án) | Thấp | sửa dòng trạng thái |
| B5 | `SOFTWARE_ARCHITECTURE.md` v0.2 DRAFT (11/10): §5.4 *"Hydro chỉ là dự án mô phỏng"*; chưa có pipeline FID-019, `linevue_models`, mô hình nhiều dự án | lỗi thời + trái QĐ 166 | TB | v0.3: §5.0 nhiều dự án (store đã có) · Hydro = chuẩn / nguồn train của `linevue_hydro` · pipeline D9 |
| B6 | `CONS_CONTEXT_LINEVUE.md` v1.2 (số tới 26/10) | trước QĐ 164–170 → gửi AI tư vấn sẽ sai bối cảnh | TB | v1.3 có hai dự án, chuẩn Hydro |

### 3.C Bộ lớp / ontology
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| C1 | `deposit`: `linevue.project.yaml` dv 3 (định nghĩa v1.5 Andy) · `hydro_sim.project.yaml` dv 2 · chuẩn Hydro (QĐ 166: "cáp bị ố") | **cùng mã, khác nghĩa**. Store chặn đọc chéo theo `project_id`, nhưng tệp nhãn xuất ra (CVAT / COCO / json) chỉ mang tên lớp → gộp nhầm không ai thấy | **Cao** | mọi tệp nhãn xuất ghi `project_id` + `definition_version` / bản ontology; gộp giữa dự án **chỉ qua bảng quy đổi có phiên bản** (QĐ 168) |
| C2 | `welded_strand` (linevue dv 1) vs Hydro "melted strands" = `foreign_material` (QĐ 164); `other` linevue dv 4 gồm discoloration / mold cũ | như C1 | TB | bảng quy đổi v1.5 → Hydro (đã có kế hoạch đợt A–D, RPT-037 §6) |
| C4 | `linevue.project.yaml` có **nhiều trục phiên bản**: `ontology_version "1.5"` (dòng 32) · `class_card.version "2.1"` (25) · `definition_version` từng lớp; **bảng quy đổi đặt tên không ghi nguồn / đích / dự án**: `class_map_v1_to_v2` (48 — thực chất là nhãn **Hydro 7 lớp → ontology LineVue**, chiều ngược với `linevue_hydro`), `ontology_map_1_0_to_1_1` (42), `ontology_map_to_1_2` (43) (CONS-053 GPT lượt 2) | dùng nhầm bảng quy đổi hoặc hiểu nhầm "dv 3" giữa hai dự án | **Cao** | quy ước: trục phiên bản nào nghĩa gì (AIMS §16); bảng quy đổi mới đặt tên `<dự án nguồn>@<ontology>__to__<dự án đích>@<ontology>`; bảng cũ giữ nguyên |
| C3 | Bộ lớp chính thức `linevue_hydro` chưa chốt: QĐ 164 "chờ Andy 2 điểm" (tên `deposit` hay `overheating` · `other` có tính chỉ số chính không); Class Card v1.6 / Phụ lục A v0.4 DRAFT | chưa có bộ lớp → chưa viết được `linevue_hydro.project.yaml` | **Cao** | Andy trả lời 2 điểm QĐ 164 trước bước 5 (§7) |

### 3.D Dữ liệu và kho
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| D1 | `data/raw/` 7 bộ dùng chung, chỉ đọc (cableinspect_ad, LineVue data, 5 bộ ngoài) | không trộn nếu giữ chỉ đọc | Thấp | giữ; ghi luật P4 |
| D2 | `data/raw/` có cả `cable_damage_algo` lẫn `cable-damage-algo.v1i.coco`, và `cable damage.v1i.coco` | có thể **trùng bộ** (DS-004 đã ghi trùng DS-003 1.318 ảnh) | Thấp | đối chiếu thẻ DS ↔ thư mục; không xoá khi chưa hỏi Andy |
| D3 | `data/clean/LineVue_v1`, `LineVue_v1_cable` — dẫn xuất của script v1.5 | chuẩn hoá S1–S5 (RPT-036) cho `linevue_hydro` sẽ sinh bộ mới; ghi đè = hỏng v1.5 | TB | dẫn xuất mới vào thư mục mang `project_id` (P4) |
| D4 | `data/share/LVL-DS-001_hydro_split_v1` — split Hydro v1 dùng chung | `linevue_hydro` dùng split nào cho Hydro chưa quyết | TB | ghi vai trò split theo dự án trong thẻ DS-001 |
| D5 | **21 script** ghi cứng `projects/linevue/…` (vd `linevue_split_v2.py`, `linevue_namer_bank.py`, `valid_selection.py`, `fid018_*_task.py`, `hydro_vet_chuan.py`) | chạy lại cho việc mới → **ghi vào kho v1.5** | **Cao** | script dùng cho việc mới phải nhận `--project` (P5); script v1.5 giữ nguyên |
| D6 | `projects/linevue/chuan_vet/` chứa **bảng chuẩn vết Hydro** (`hydro_vet_chuan.py`, `hydro_vet_bang_chuan.py`); `runs/OVERHEAT_CERT/` = sổ bất đồng Hydro (QĐ 166) | **đã trộn sẵn**: sản phẩm chuẩn Hydro nằm trong kho v1.5 / runs chung | TB | không di chuyển khi chưa hỏi; ghi trong thẻ / AIMS rằng chúng thuộc `linevue_hydro`; bản mới sinh vào kho `linevue_hydro` |
| D7 | Gold v1.5: VALID 15 · GT3 v1.3 (262 box) · I-gold 30 · `handover50_v2` trong `projects/linevue/` | đợt A chấm lại theo Hydro (QĐ 168) nếu ghi đè → mất thước v1.5 | **Cao** | gold `linevue_hydro` = tệp mới trong `projects/linevue_hydro/gold/` (P7) |
| D9 | `linevue.project.yaml` gắn cứng LineVue ở nhiều khối (CONS-053 GPT lượt 2, V0): `stage2.gold_file: projects/linevue/data/splits/igold_v1.json` (135) · `main_classes: [crushed, long_scratch, mold, deposit]` (143) · split riêng `physical_unit_id` / `holdout_domain inspection_14` / `salt` (119–124) · `anchors_source` → `projects/linevue/…`, `runs/LVL-EXP-040` · `good_pool` / `good_hold_frac` · `model_licences … allowed_for_client: false` (96 / 103 / 109) | chép tệp này làm khung cho `linevue_hydro` → đánh giá Hydro bằng gold / split / lớp chính / licence của LineVue | **Cao** | **không chép nguyên**; lập **bảng đối chiếu từng trường × 3 nhóm** (dùng chung · bắt buộc riêng · chưa được quyết) trước khi viết `linevue_hydro.project.yaml` + test chặn cấu hình Hydro trỏ gold / kho LineVue (bước 5) |
| D8 | `models/` (anomalyclip, clip, hf) = model nền dùng chung; checkpoint RF-DETR v1.5 trong `projects/linevue/models/stage2` + `runs/` | baseline A của `linevue_hydro` đọc checkpoint v1.5 | Thấp | đọc, không ghi; ghi sha256 khi dùng |

### 3.E Code (`src/lvl/`) — đã đọc #2176
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| E1 | Cô lập theo dự án có chặn cứng: `store.py:117-122` (đường dẫn ngoài kho), `:145-149` (JSON khác dự án), `:152-160` (yaml sai id / trỏ ra ngoài); lớp lấy từ yaml | **không trộn** | — | giữ; 626 test là hàng rào |
| E2 | `stage0_e2e.score_at_k(..., exclude_class="mold")` mặc định v1.5 | dự án mới quên truyền → chấm sai lớp | TB | dự án mới truyền rõ; không sửa mặc định |
| E3 | `hydro_gold.COLORS` thiếu `other`; nguồn `linevue_stage0` chưa code (Blocked); `bench.py` / `figs.py` đọc `runs/LVL-EXP-001` | nhỏ | Thấp | sửa khi dùng |

### 3.F Hồ sơ, kế hoạch, trạng thái
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| F1 | 5 mẫu hồ sơ (EXP / FID / DS / CONS / REF) **không có trường "Dự án"**; chỉ **5 / 59** README EXP nhắc `project_id` / project.yaml | về sau không biết hồ sơ thuộc v1.5 hay `linevue_hydro` | **Cao** | header thêm `Dự án: <project_id>`; check_docs kiểm với hồ sơ mới; INDEX thêm cột Dự án (hồ sơ cũ mặc định `linevue` / `hydro_sim`, không sửa đè) |
| F2 | `pipeline_map.yaml` `ke_hoach`: N1 / N2 (mới) lẫn D3–D7, E3, E4… (v1.5); không có trường dự án | `start` gợi ý việc v1.5 đã treo | TB | thêm trường `du_an`; việc v1.5 → `sau` + "treo (QĐ 170)" |
| F3 | PROJECT_STATUS: QĐ 1–170, việc mở CT-xxx, CA — không gắn dự án | đọc nhầm QĐ / việc của v1.5 là hiện hành | TB | thẻ `[v1.5]` / `[hydro]` cho QĐ / CT còn mở; bảng "QĐ hiệu lực cho `linevue_hydro`" |
| F4 | Thẻ DS: trường "Dùng cho (FID / EXP)", không ghi **vai trò theo dự án** (DS-001 Hydro dùng cho `hydro_sim` lẫn `linevue_hydro`) | không biết bộ nào train / test cho dự án nào | TB | thêm bảng "vai trò theo dự án" trong thẻ DS |
| F5 | INDEX / CHANGELOG / số hồ sơ đánh chung | không trộn (số chung là đúng) | Thấp | giữ |

### 3.G Môi trường và công cụ
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| G1 | CVAT org `linevue` (scripts/cvat_roundtrip), task đánh số chung; task 40–47 = nhãn v1.5 đóng băng | sửa nhầm task v1.5 | TB | task mới đặt tên bắt đầu `linevue_hydro`; không mở lại task 40–47 để sửa |
| G2 | `hook_guard.py` chặn ghi **ngoài** `D:\LineVue_Label`, không chặn ghi vào kho dự án đóng băng | ghi nhầm vào `projects/linevue/` không bị chặn | TB | thêm danh sách đường dẫn đóng băng (P2) + test |
| G3 | `progress.py` / `session_digest.py` đọc một kế hoạch chung | như F2 | Thấp | theo F2 |

### 3.H Kiểm thử
| # | Hiện trạng (V0) | Trộn lẫn / rủi ro | Mức | Cần làm |
|---|---|---|---|---|
| H1 | 626 test khoá hành vi v1.5 (đọc `linevue.project.yaml` thật) | hàng rào tốt cho v1.5 | — | giữ, luôn xanh |
| H2 | Chưa có test cho `linevue_hydro`; `check_docs` không kiểm trường dự án | lỗi trộn mới không bị bắt | TB | test khi tạo dự án (bước 5); check_docs kiểm P3 |

## 4. Tổng hợp
| Tầng | Cao | TB | Thấp | Đã tốt (giữ) |
|---|---|---|---|---|
| A Đề bài / SRS | 2 | 2 | 0 | 0 |
| B Tài liệu nền | 2 | 3 | 1 | 0 |
| C Ontology | 3 | 1 | 0 | 0 |
| D Dữ liệu / kho | 3 | 3 | 3 | 0 |
| E Code | 0 | 1 | 1 | 1 (E1) |
| F Hồ sơ / kế hoạch | 1 | 3 | 1 | 0 |
| G Môi trường | 0 | 2 | 1 | 0 |
| H Kiểm thử | 0 | 1 | 0 | 1 (H1) |
| **Tổng** | **11** | **16** | **7** | **2** |

11 mục Cao: A1 · A2 · B1 · B2 · C1 · C3 · **C4** · D5 · D7 · **D9** · F1 (C4, D9 thêm ở v0.3 từ CONS-053 GPT lượt 2). **Phân loại xử lý:** **Cô lập hẳn** = kho dự án, gold, dẫn xuất, task CVAT · **Gắn nhãn dự án** = hồ sơ, thẻ DS, kế hoạch, QĐ / CT, tệp nhãn xuất · **Dùng chung (giữ)** = code lõi, `data/raw`, model nền, số hồ sơ, test · **Sửa vì lỗi thời** = CLAUDE.md, SRS D-01, kiến trúc, bối cảnh tư vấn, dòng trạng thái AIMS.

## 5. Vì sao không tách repo mà vẫn an toàn
Rủi ro lớn nhất khi ở chung là **ghi nhầm vào v1.5** và **mất dấu hồ sơ thuộc bên nào**. Code lõi đã chặn phần ghi qua `ProjectStore`; phần còn hở là **script ghi cứng** (D5), **hook không biết kho đóng băng** (G2) và **hồ sơ không có trường dự án** (F1). Ba chỗ này sửa bằng luật + công cụ ở §6–§7, rẻ hơn nhiều so với tách repo (RPT-038).

## 6. Đề xuất quy định mới — QĐ 171 + AIMS_MANUAL §16 "Nhiều dự án trong một repo" (DRAFT)
| Luật | Nội dung | Kiểm bằng |
|---|---|---|
| **P1 Sổ dự án** | AIMS §16 + CLAUDE.md có bảng: `linevue` = **FROZEN v1.5** (tag `lvl-v1.5-final`) · `hydro_sim` = mô phỏng, đóng · `linevue_hydro` = **ACTIVE** (chuẩn Hydro). Mỗi dự án: ID · trạng thái · chủ · cấu hình · nơi dữ liệu · **3 mức độc lập: code / dữ liệu / phát hành** (CONS-053 GPT). Đổi trạng thái dự án = QĐ mới | check_docs: dự án nhắc trong hồ sơ phải có trong sổ |
| **P2 Dự án đóng băng không ghi** | không sửa `configs/projects/<id>.project.yaml`, `projects/<id>/`, gold, dẫn xuất, task CVAT của dự án FROZEN; mở lại = QĐ của Andy. **Manifest đóng băng** (CONS-053): sha256 mọi tệp `projects/linevue/` + `data/clean/LineVue_v1*` lập một lần → script so lại đầu phiên / trước commit — bắt cả ghi **ngoài hook** (script chạy tay) | `hook_guard.py` chặn ghi (đã chuẩn hoá đường dẫn bằng `resolve()`, `hook_guard.py:29`, V0) + script so manifest + test |
| **P3 Hồ sơ mang dự án** | EXP / FID / RPT / CONS / DS / REF mới: header có `Dự án: <project_id>` (hoặc "chung"); hồ sơ cũ **không sửa đè** — INDEX tự sinh cột Dự án (mặc định theo ngày / mã) | check_docs (hồ sơ tạo từ ngày QĐ 171) + mẫu sửa |
| **P4 Dữ liệu** | `data/raw/` chung, **chỉ đọc**; dẫn xuất mới vào `projects/<id>/data/` hoặc `data/clean/<id>/…` — không ghi vào dẫn xuất của dự án khác | hook (P2) + review |
| **P5 Script** | script ghi kho dùng cho việc mới phải nhận `--project` (không mặc định `linevue`); script v1.5 giữ nguyên để tái lập | test cho script sửa |
| **P6 Nhãn** | mọi tệp nhãn xuất (CVAT / COCO / json) ghi tối thiểu: `project_id` · `ontology_id` / `definition_version` · **nguồn dataset + phiên bản** · **phiên bản bảng quy đổi** (nếu có chuyển đổi) (CONS-053); gộp nhãn giữa dự án **chỉ qua bảng quy đổi có phiên bản** | test bộ xuất |
| **P7 Gold** | mỗi dự án gold riêng; gold v1.5 không dùng làm gold `linevue_hydro` khi chưa chấm lại (đợt A, QĐ 168); không ghi đè gold v1.5 | store (gold chỉ qua `gold.py`) + P2 |
| **P8 Gộp nguồn để train** | **TẠM DỪNG gộp dữ liệu train** tới khi có SRS D-13 (CONS-053). Trước D-13 phân 4 loại: (1) dữ liệu khách + giới hạn dùng · (2) công khai / có giấy phép + điều kiện cụ thể · (3) nội bộ LineVue + phạm vi tái dùng · (4) vai trò train / validation / test / gold. **Không tự coi "công khai" = "được gộp"**. D-13 ghi nguồn nào được gộp, vì sao không trái SL1-a, licence; thẻ DS ghi vai trò theo dự án. *Nội dung cuối P8 chưa duyệt tới khi giải A1* | check_docs: EXP train nhiều nguồn phải trỏ D-13 |
| **P9 Kế hoạch / trạng thái** | `pipeline_map` `ke_hoach` có trường `du_an`; QĐ / CT còn mở có thẻ dự án; việc v1.5 → `sau` "treo (QĐ 170)" | `progress.py` kiểm trường |
| **P10 CVAT** | task mới tên bắt đầu `<project_id>`; không sửa task dự án FROZEN | quy trình (không có API kiểm) |
| **P11 Tài liệu nền đồng bộ** | đổi trạng thái dự án → sửa cùng lượt CLAUDE.md, AIMS §16, SRS, kiến trúc, CONS_CONTEXT | check_docs: so trạng thái dự án giữa CLAUDE.md và AIMS §16 |

## 7. Thứ tự làm (sau khi Andy duyệt — mỗi bước chạy 626 test + check_docs)
**v0.2 — đổi thứ tự theo CONS-053 (khoá baseline trước, quyết dữ liệu trước khi ban hành):**

| Bước | Việc | Ai / tốn | Phụ thuộc |
|---|---|---|---|
| 1 | **Khoá baseline + rà nơi ghi:** kiểm tag / commit / 626 test · **lập manifest đóng băng v1.5** (sha256 `projects/linevue/` + `data/clean/LineVue_v1*`) + script so · lập danh sách 21 script ghi cứng (đích ghi từng script) · **không chạy script rủi ro trên dữ liệu thật** · *ngoại lệ:* sửa ngay **CLAUDE.md dòng 8** (B1, đọc mỗi phiên) | Claude ~1 giờ, CPU | — |
| 2 | **Quyết dữ liệu:** bảng 4 loại dữ liệu cho mọi nguồn (P8) → Andy chốt nguyên tắc tạm → câu hỏi vào K10 hỏi James → soạn **SRS D-13** + dòng yêu cầu giai đoạn Hydro (A2) + ghi chú dự án cột Trạng thái (A3 / A4) | Claude soạn bảng, **Andy quyết** | bước 1 |
| 3 | **Ban hành ranh giới:** **QĐ 171** + **AIMS §16** (P1–P11) + CLAUDE.md sổ dự án + dòng trạng thái AIMS (B4) | Claude ~30 phút, Andy duyệt | bước 2 (P8) |
| 4 | **Gia cố công cụ:** `hook_guard` chặn kho FROZEN (G2) · check_docs trường Dự án + mẫu hồ sơ (F1) · `progress.py` trường `du_an` (F2) · gắn nhãn `pipeline_map` / PROJECT_STATUS / thẻ DS · ARCH v0.3 · CONS_CONTEXT v1.3 — mỗi công cụ có test chứng minh không ghi nhầm | Claude ~2–3 giờ | bước 3 |
| 5 | **Ontology rồi mới tạo dự án:** Andy trả lời 2 điểm QĐ 164 → **bảng đối chiếu cấu hình `linevue.project.yaml` từng trường × 3 nhóm** (dùng chung · bắt buộc riêng · chưa được quyết — D9, CONS-053) → FID → `linevue_hydro.project.yaml` + kho `projects/linevue_hydro/` + gold riêng + test; script cần dùng thêm `--project` (D5). Được soạn nháp cấu hình / tài liệu trước, **chưa tạo nhãn / train** | Claude, Andy duyệt FID | bước 4 + C3 |

Không di chuyển / xoá tệp nào (D2, D6) khi chưa hỏi Andy.

## 8. Andy cần quyết
| # | Câu hỏi | Đề xuất |
|---|---|---|
| 1 | Duyệt **chủ trương** QĐ 171 + AIMS §16 (P1–P11, §6) và **thứ tự 5 bước** (§7) — chưa duyệt sửa toàn bộ tệp ngay; P8 nội dung cuối chờ câu 2 | duyệt chủ trương + thứ tự |
| 2 | **SL1-a "không gộp dữ liệu khách"** với kế hoạch gộp Hydro + LineVue + dataset ngoài: **tạm dừng gộp dữ liệu train**; Claude lập bảng 4 loại dữ liệu cho từng nguồn (bước 2) → Andy chốt nguyên tắc tạm → hỏi James (K10) | đồng ý tạm dừng + làm bảng (v0.1 đề xuất "Andy chốt tạm diễn giải ngay" — **rút lại** theo CONS-053) |
| 3 | 2 điểm QĐ 164 còn treo: tên lớp `deposit` giữ hay đổi `overheating` · `other` có tính chỉ số chính không | Andy trả lời trước bước 5 |
| 4 | Dẫn xuất mới đặt ở `projects/<id>/data/` hay `data/clean/<id>/` | `projects/<id>/data/` (store đã cô lập sẵn) |
| 5 | Làm ngay **bước 1** (khoá baseline + manifest + danh sách script + sửa CLAUDE.md dòng 8) sau khi duyệt? | có — không đổi dữ liệu, chỉ đọc + lập manifest |
| 7 | **Văn bản giấy phép Hydro / Kinectrics** (A5, §9.3): Andy có bản để lưu vào `source/` không? Chưa có → model train trên Hydro giữ `allowed_for_client: false` | lưu văn bản trước lượt train gộp đầu tiên |
| 6 | **Git:** GPT lần 3 khuyên nhánh `linevue_hydro` từ tag ("tag không tự ngăn sửa tệp trên master"). Andy đã chọn `master` (#2178) — giữ hay xét lại? | giữ `master`: 626 test + tag giữ hành vi / bản tái lập v1.5; manifest đóng băng (P2) giữ dữ liệu ngoài git — thứ nhánh không bảo vệ được |

## 9. Ý kiến kiểm chéo và phân tích (Andy #2185: "viết vào báo cáo tất cả ý kiến trên phân tích")
**Trạng thái:** đang thu thập đánh giá — Andy **chưa duyệt** (§8), còn chờ thêm ý kiến. Nguyên văn: [LVL-CONS-053](../../consultations/LVL-CONS-053_20261028_KIEM_RA_SOAT_TRON_LAN_RPT039.md) (`gpt.md`, `gpt_r2_project_yaml.md`). Mỗi ý dưới: **GPT nói gì → Claude phân tích (kiểm trên tệp thật khi được) → đưa vào đâu**.

### 9.1 GPT lượt 1 — đọc RPT-039 v0.1 (Word)
**Quan điểm chung của GPT:** báo cáo đúng hướng; rủi ro chính **không ở `src/lvl/`** mà ở script, dữ liệu dẫn xuất, nhãn, gold, quy trình. Khuyên **duyệt chủ trương cô lập, chưa duyệt triển khai toàn bộ QĐ 171 ngay**; ba việc phải xử lý trước: bảo vệ v1.5 · quy tắc dữ liệu · ontology Hydro.
**Giới hạn GPT tự nêu:** số 9 / 16 / 2 lấy từ báo cáo, GPT **không tự kiểm repo**.

| # | Ý GPT | Phân tích của Claude | Mức đồng ý | Đưa vào |
|---|---|---|---|---|
| G1-1 | "626 test xanh **không** đồng nghĩa dữ liệu an toàn" — test không bắt được gold bị ghi đè, task CVAT bị sửa | **Đúng và quan trọng nhất của lượt này.** Test đọc `linevue.project.yaml` thật để khoá hành vi code, nhưng **không có test nào so nội dung** `projects/linevue/` (gold, splits, labels). Một script chạy tay ghi đè `igold_v1.json` thì 626 test vẫn xanh. → cần **manifest đóng băng** (sha256 từng tệp) + script so | Đồng ý hoàn toàn | P2, §7 bước 1 |
| G1-2 | Kiểm 21 script ghi cứng; **không chạy lại** script rủi ro cho Hydro trước khi xác minh đích ghi | đúng; danh sách 21 tệp đã có (V0, D5) — bước 1 lập thêm **đích ghi của từng script** | Đồng ý | D5, bước 1 |
| G1-3 | Bảo vệ phải xét đường dẫn chuẩn hoá / tương đối / symlink, không chỉ so chuỗi | **đã có**: `hook_guard.py:29` `Path(...).resolve()`; `store.py:117-122` `resolve()` + `is_relative_to` (V0). GPT không có code nên chưa biết | Đã có | P2 ghi chú |
| G1-4 | Gộp dữ liệu là **vấn đề yêu cầu + quản trị dữ liệu**, không chỉ kỹ thuật; **không tự diễn giải** "công khai = được gộp"; phân 4 loại: dữ liệu khách · công khai / có giấy phép · nội bộ LineVue · vai trò train / val / test / gold | Đúng. v0.1 Claude đề xuất "Andy chốt tạm diễn giải ngay" — **quá nhanh, rút lại**. Thêm bằng chứng từ §9.3: Hydro là **CC BY-NC-SA** (không thương mại) — "công khai" không có nghĩa "dùng tự do" | Đồng ý hoàn toàn | P8, A1, A5 |
| G1-5 | **Tạm dừng gộp dữ liệu train** tới khi rõ; Andy chốt nguyên tắc tạm, hỏi James (K10) | phù hợp; hiện chưa có lượt train gộp nào đang chạy (V0: N1 / N2 không train) → tạm dừng **không làm chậm** việc trước mắt | Đồng ý | P8 |
| G1-6 | Nhãn xuất tối thiểu: `project_id` · `ontology_id` / `definition_version` · **nguồn dataset + phiên bản** · **phiên bản bảng quy đổi** | thêm 2 trường so với v0.1 — cần để truy nhãn gộp từ nhiều nguồn | Đồng ý | P6 |
| G1-7 | Gold v1.5 **không** tự động là gold Hydro; tái dùng phải qua chấm lại + phê duyệt | khớp P7 + QĐ 168 | Đồng ý (đã có) | P7 |
| G1-8 | P1 / P3–P7 / P9–P11 duyệt; **P8 chưa duyệt** tới khi giải SRS-CS-012; P3: **không sửa hồ sơ cũ hàng loạt** để giả lập lịch sử | khớp; P3 v0.1 đã ghi "hồ sơ cũ không sửa đè" | Đồng ý | §6 |
| G1-9 | Sổ dự án theo **3 loại độc lập**: code · dữ liệu · phát hành | ý mới, hữu ích: `linevue_hydro` hiện **độc lập dữ liệu một phần** (kho riêng nhưng đọc `data/raw` chung), **chưa độc lập code** (chung `src/lvl`), **chưa độc lập phát hành** — nối với RPT-038 §7 (giai đoạn ra riêng) | Đồng ý | P1 |
| G1-10 | Thứ tự: khoá baseline → quyết dữ liệu → ban hành ranh giới → gia cố công cụ → ontology rồi mới tạo dự án | hợp lý hơn v0.1 (v0.1 ban hành QĐ trước khi khoá baseline). **Một ngoại lệ Claude giữ:** sửa ngay CLAUDE.md dòng 8 (đọc mỗi phiên, sai so QĐ 166) | Đồng ý có ngoại lệ | §7 |
| G1-11 | Ontology: cho soạn nháp cấu hình / tài liệu, **chưa tạo nhãn / train** tới khi xong QĐ 164 | khớp C3 | Đồng ý | §7 bước 5 |
| G1-12 | **Git: nên dùng nhánh `linevue_hydro` từ tag** — "tag không tự ngăn việc sửa tệp trên master" | **Lần thứ 3 GPT nêu** (CONS-052 lượt 2, 3; CONS-053). Andy đã chọn `master` (#2178). Phân tích: (a) đúng là trên `master`, sửa code chung `src/lvl` cũng là sửa code v1.5; (b) nhưng **hành vi** v1.5 được 626 test giữ, **bản tái lập** được tag giữ; (c) phần dễ hỏng nhất là **dữ liệu ngoài git** — nhánh **không** bảo vệ được, manifest đóng băng mới bảo vệ. Nhánh có lợi thật khi muốn `master` = đúng code v1.5 để chạy lại không cần checkout tag | Không đổi (giữ QĐ Andy) — nêu lại để Andy cân nhắc | §8 câu 6 |

### 9.2 GPT lượt 2 — đọc `configs/projects/linevue.project.yaml`
**Quan điểm chung:** **không chép nguyên** tệp này làm cấu hình `linevue_hydro`; phân biệt cấu hình dùng chung / riêng. Claude kiểm **mọi dẫn chứng trên tệp thật — đều đúng** (V0, số dòng dưới).

| # | Ý GPT | Phân tích của Claude (V0) | Mức đồng ý | Đưa vào |
|---|---|---|---|---|
| G2-1 | Nhiều trục phiên bản: `ontology_version "1.5"` · `class_card.version "2.1"` · `definition_version` từng lớp — phải quy định mỗi trục nghĩa gì; `deposit` dv 3 LineVue ≠ dv 3 Hydro | đúng (dòng 25, 32; lớp 57–92). Thêm: `hydro_sim` cũng có `deposit` dv 2 → **ba** `deposit` khác nghĩa trong repo | Đồng ý | C1, C4 |
| G2-2 | Bảng quy đổi đặt tên không tự mô tả: `class_map_v1_to_v2`, `ontology_map_1_0_to_1_1`, `ontology_map_to_1_2` | đúng (dòng 42, 43, 48). **Claude kiểm thêm:** `class_map_v1_to_v2` là quy đổi **nhãn Hydro 7 lớp → ontology LineVue v1.x** — **ngược chiều** với cái `linevue_hydro` cần (LineVue → Hydro). Dùng nhầm = đổi nhãn sai chiều | Đồng ý + mở rộng | C4 |
| G2-3 | `stage2.gold_file → projects/linevue/data/splits/igold_v1.json` + hash + quy tắc đọc gold + `main_classes` + giám sát — gắn cứng LineVue | đúng (dòng 135, 143) | Đồng ý | D9 |
| G2-4 | `data_dir`, `raw_dir`, `anchors_source` → `projects/linevue/…`, `runs/LVL-EXP-040` | đúng (dòng 7–8, 61–88) | Đồng ý | D9 |
| G2-5 | `class_card.status: provisional`, `approved_by: null` — `ontology_locked` có ngày **không** phải phê duyệt cuối | đúng (dòng 26–27, 33); nghĩa là ontology v1.5 **chưa từng được Andy ký duyệt cuối** dù đã khoá để đo | Đồng ý | C3 |
| G2-6 | `model_licences … allowed_for_client: false` — không đưa vào bàn giao khách | đúng (dòng 96 / 103 / 109, trong chú thích). Thêm từ code: SAM 3 không có khối licence trong `linevue.project.yaml` → `linevue_models.sam3_segmenter` rơi về **QĐ 78 "thử nghiệm nội bộ, allowed_for_client false"** (`linevue_models.py:130-134`) | Đồng ý + mở rộng | D9, §9.3 |
| G2-7 | Split riêng (`physical_unit_id`, `inspection_14`, `salt`) — không chép sang Hydro | đúng (dòng 114–124) | Đồng ý | D9, D4 |
| G2-8 | `main_classes [crushed, long_scratch, mold, deposit]` không tự là lớp chính Hydro | đúng; còn chứa `mold` — lớp mà QĐ 164 đã chuyển vào `other` / deposit | Đồng ý | D9 |
| G2-9 | `good_pool`, `good_hold_frac`, `holdout_domain`, tham số Stage 2 = **cấu hình có phiên bản**, không là mặc định chung | hợp lý (V3) | Đồng ý | bảng đối chiếu cấu hình (bước 5) |
| G2-10 | QĐ 36 (quyền dùng LineVue **trong** LineVue) ≠ quyền **gộp** giữa dự án; đối chiếu QĐ 36 + SRS-CS-012 + QĐ Hydro trước khi cho train gộp | đúng — khớp P8 tạm dừng | Đồng ý | P8 |
| G2-11 | **Trước khi tạo `linevue_hydro.project.yaml`: bảng đối chiếu từng trường × 3 nhóm** (dùng chung · bắt buộc riêng · chưa được quyết) + test chặn cấu hình Hydro trỏ gold / kho LineVue | ý mới, cụ thể — biến "đừng chép nguyên" thành việc kiểm được | Đồng ý | §7 bước 5 |
| G2-12 | "Chưa có bằng chứng code ProjectStore / hook_guard bảo vệ đủ" | Claude **đã đọc** code (#2176). Nhưng GPT đúng một phần: `ProjectStore` chỉ chặn ghi **đi qua store**; `stage2.gold_file` là **chuỗi đường dẫn** trong yaml do code khác mở → không qua `store.check()` → test ở bước 5 vẫn cần | Đồng ý một phần | §7 bước 5 |

### 9.3 Claude phân tích thêm `configs/projects/hydro_sim.project.yaml` (Andy đang xem, #2185)
| # | Hiện trạng (V0, dòng) | Phân tích | Mức | Cần làm |
|---|---|---|---|---|
| **A5** | Đầu tệp (dòng 2): CableInspect-AD **CC BY-NC-SA** (không thương mại, chia sẻ cùng licence); thẻ DS-001 dòng 8 cùng ghi **CC BY-NC-SA 4.0**. QĐ 161: "Kinectrics có giấy phép — Hydro dùng train model LineVue, kể cả giao Kinectrics"; **bằng chứng = lời Andy, văn bản chưa có trong repo** | Đây là **rủi ro pháp lý / licence**, nặng hơn A1: train model **thương mại** trên dữ liệu NC trái licence công khai, trừ khi có giấy phép riêng. QĐ 161 có thể đúng, nhưng repo **chưa có bằng chứng** | **Cao** | lưu văn bản giấy phép vào `source/` **trước** lượt train gộp đầu tiên; đưa vào bảng 4 loại dữ liệu (P8); tới lúc đó model train trên Hydro = `allowed_for_client: false` |
| **D10** | Đầu tệp (dòng 2–3): Hydro *"chỉ là khách GIẢ để chạy thử quy trình; không dùng để quyết định cho khách LineVue thật"* | **trái QĐ 166** (Hydro = chuẩn nhãn) — giống CLAUDE.md dòng 8 (B1). `hydro_sim` là dự án mô phỏng **đúng thời điểm đó**; nay vai trò Hydro đổi | TB | không sửa tệp (thuộc dự án đóng); ghi trong sổ dự án (P1): `hydro_sim` = mô phỏng, đóng; vai trò Hydro hiện hành do `linevue_hydro` + QĐ 166 quy định |
| **D11** | `sam3.license_file: D:\Auto_Label\models\sam3\LICENSE` (dòng 22); `mask2former.checkpoint: D:/Auto_Label/experiments/…/best` (dòng 34) | **phụ thuộc thư mục dự án cũ** ngoài repo (chỉ đọc). CLAUDE.md: Auto_Label "không phải nguồn yêu cầu" — nhưng vẫn là **nguồn tệp**. Xoá / đổi `D:\Auto_Label` → licence gate / checkpoint hỏng | TB | `linevue_hydro` không trỏ `D:\Auto_Label`; nếu cần → chép vào `models/` có sha256 + thẻ (hỏi Andy) |
| **D12** | Split Hydro trong `hydro_sim`: `split_version 3`, đơn vị `anomaly_id`, 70 / 15 / 15, `holdout_domain null` (dòng 40–55); ngoài ra có `data/share/LVL-DS-001_hydro_split_v1` (D4) | **hai split Hydro** đang có; `linevue_hydro` dùng phần Hydro thế nào (train hết theo QĐ 162? giữ phần nào làm validation?) chưa quyết | TB | gộp vào D4: bảng đối chiếu cấu hình (bước 5) quyết split Hydro cho `linevue_hydro` |
| — | `sam3.end_use_note` (dòng 27): *"Chỉ áp cho dự án này — dự án LineVue thật phải xác nhận riêng"* | **ví dụ tốt của cô lập theo dự án đã có**: licence gate gắn `project_id`. `linevue_hydro` cần khối `model_licences.sam3` riêng (nếu không → rơi về QĐ 78 nội bộ, §9.2 G2-6) | — | bước 5 |
| — | 7 lớp `hydro_sim` cùng tên chuẩn Hydro, dv 2, prompt đơn giản; **không có `other`** | không phải định nghĩa chuẩn Hydro QĐ 166 (prompt tự viết EXP-001) | — | đã ở C1 |

### 9.4 Đồng thuận và khác biệt
| Chủ đề | Claude (v0.1) | GPT | Sau phân tích |
|---|---|---|---|
| Rủi ro chính ở đâu | script, kho, hồ sơ, ontology | như Claude | **đồng thuận** |
| Test có đủ bảo vệ v1.5 | "626 test là hàng rào" | **không đủ cho dữ liệu** | theo GPT → manifest đóng băng |
| Gộp dữ liệu | Andy chốt tạm diễn giải | tạm dừng, phân loại trước | theo GPT; thêm A5 licence NC |
| Thứ tự | ban hành QĐ trước | khoá baseline trước | theo GPT, giữ ngoại lệ CLAUDE.md |
| Git | `master` (Andy #2178) | nhánh riêng | **khác** — giữ quyết định Andy, nêu lại §8 câu 6 |
| Cấu hình `linevue_hydro` | tạo từ FID | bảng đối chiếu 3 nhóm trước | theo GPT |

### 9.5 Số điểm sau phân tích
v0.4 thêm **A5 (Cao)**, **D10, D11, D12 (TB)** → **38 điểm rủi ro: 12 Cao · 19 TB · 7 Thấp** (+ 2 đã tốt). 12 Cao: A1 · A2 · **A5** · B1 · B2 · C1 · C3 · C4 · D5 · D7 · D9 · F1.

### 9.6 Đang chờ
- Đánh giá thêm (Andy #2185 "còn đánh giá nữa") — mỗi ý kiến mới chép vào CONS-053 và thêm mục 9.x.
- Andy duyệt §8 sau khi đủ đánh giá; **thêm câu 7:** văn bản giấy phép Hydro / Kinectrics (A5) — Andy có bản để lưu vào `source/` không?

## Lịch sử phiên bản
| Phiên bản | Ngày | Nội dung |
|---|---|---|
| v0.1 | 2026-10-28 | Bản đầu (Andy #2181) |
| v0.2 | 2026-10-28 | Theo LVL-CONS-053 (GPT): P1 3 loại độc lập · P2 manifest đóng băng v1.5 · P6 thêm nguồn dataset + bảng quy đổi · P8 tạm dừng gộp train + 4 loại dữ liệu · §7 thứ tự mới (khoá baseline trước) · §8 câu 1 / 2 sửa, thêm câu 6 (git) |
| v0.3 | 2026-10-28 | CONS-053 GPT lượt 2 (đọc `linevue.project.yaml`, Claude kiểm V0 từng dòng): +C4 trục phiên bản / tên bảng quy đổi · +D9 cấu hình gắn cứng LineVue (gold_file, main_classes, split, licence) · bước 5 thêm bảng đối chiếu cấu hình 3 nhóm; 34 điểm / 11 Cao |
| v0.4 | 2026-10-28 | Andy #2185 "viết vào báo cáo tất cả ý kiến trên phân tích": **§9** toàn bộ ý kiến GPT lượt 1 (12 ý) + lượt 2 (12 ý) kèm phân tích từng ý · §9.3 phân tích `hydro_sim.project.yaml` (+A5 licence CC BY-NC-SA vs QĐ 161 — Cao · D10 · D11 · D12) · §9.4 đồng thuận / khác biệt · 38 điểm / 12 Cao; vẫn chờ thêm đánh giá |
