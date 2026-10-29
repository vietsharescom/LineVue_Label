# LVL-RPT-040 — Phương án AutoLine làm mới: chép chọn lọc hay viết mới · hệ ISO · LVL khoá gì, AutoLine được vào gì
ID: LVL-RPT-040 | Version: v0.8 | Status: APPROVED (§8, Andy #2194 → QĐ 170 sửa lần 3 + QĐ 171; v0.8 đồng bộ sau dọn ổ đĩa — Andy #2215 "ok cập nhật mới nhất kế hoạch") | Date: 2026-10-28
Truy vết: SRS-P1-005 / 006 / 007 (pipeline một người dùng + hạ tầng — phần dựng lại ở AutoLine) · SRS-CS-012 (SL1-a, không gộp dữ liệu khách) · ràng buộc SRS D-02 · QĐ 170 (đang đổi lần 3, #2186) · [LVL-RPT-038](../LVL-RPT-038_20261028_MIGRATE_LVL_SANG_AUTOLINE/README.md) (tách nhà, dự phòng) · [LVL-RPT-039](../LVL-RPT-039_20261028_RA_SOAT_TRON_LAN_V15_LINEVUE_HYDRO/README.md) (rà trộn lẫn) · [LVL-CONS-052](../../consultations/LVL-CONS-052_20261028_KIEM_PHUONG_AN_MIGRATE_AUTOLINE.md) `gpt_r4_chep_chon_loc.md`
Yêu cầu: Andy #2186 "phức tạp quá. làm mới dự án từ đầu luôn" · #2188 "vậy viết tôi phương án mới lấy gì riêng hay làm moi81 hoàn toàn nhanh hơn? iso thì làm gì và khi đi mới thì hệ thống linevue tạm khoá gì có cho gì auotline vào khôn"
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (chọn phương án trước khi tạo bất kỳ tệp nào ở `D:\AutoLine`) — chưa gửi ai

## 1. Tóm tắt
- **Đề xuất:** **AutoLine = dự án mới ở `D:\AutoLine`, repo riêng, bắt đầu rỗng.** Code **chép chọn lọc theo từng giai đoạn** (không viết lại thuật toán đã chạy tốt, không chép nguyên repo), đổi namespace `lvl` → `autoline` ngay khi chép. **Hệ ISO:** mang **khung quy trình**, viết **mới nội dung** (SRS, kiến trúc, sổ quyết định). **LVL:** khoá toàn bộ (FROZEN), AutoLine **chỉ được vào đọc 4 thứ**, không ghi gì.
- **Vì sao nhanh hơn viết mới 100 %:** code LVL cần cho AutoLine = **36 module / ~8.900 dòng** + test (V0). LVL đã mất **18 ngày, 38 phiên, 40 commit** để viết và kiểm phần code này (V0 git: 10/10 → 27/10). Chép chọn lọc: phần lõi dùng lại được ~**6.600 dòng / 30 module**, chỉ **6 module / ~2.300 dòng** cần sửa.
- **Vì sao hết phức tạp so với RPT-039:** nhà mới **không chứa gì của v1.5** (không cấu hình, gold, split, kho, kế hoạch, QĐ cũ) → phần lớn 38 điểm trộn lẫn của RPT-039 **không phát sinh**. Còn lại 4 việc phải mang theo: A5 licence Hydro · A1 SL1-a gộp dữ liệu · C3 bộ lớp Hydro chưa chốt · phụ thuộc đọc dữ liệu LVL.

Mức chắc chắn: **V0** đếm / đo trên tệp · **V1** nguồn gốc · **V3** suy luận / ước lượng.

## 2. So sánh ba cách
| Tiêu chí | **Viết mới 100 %** | **Chép chọn lọc (đề xuất)** | Chép nguyên repo |
|---|---|---|---|
| Khối lượng code phải làm | viết lại ~8.900 dòng + ~7.800 dòng test (V0) | chép 30 module (~6.600 dòng) + sửa 6 module (~2.300 dòng) | chép hết 11.438 dòng |
| Thời gian (V3) | LVL đã mất 18 ngày / 38 phiên cho phần này; làm lại nhanh hơn vì đã biết thiết kế, nhưng vẫn **nhiều tuần** | lõi **1–2 phiên**, rồi thêm theo từng giai đoạn | nhanh lúc đầu, rồi tốn công gỡ phần v1.5 (RPT-039) |
| Mang theo giả định v1.5 | không | **không**, nếu loại đúng (§3) | **có** — chính là vấn đề RPT-039 |
| Tận dụng code đã kiểm (626 test) | không | **có** (chép kèm test của module) | có |
| Rủi ro lỗi mới | cao (code mới chưa kiểm) | thấp (code cũ + test cũ chạy lại) | thấp code, cao trộn lẫn |
| GPT lượt 4 (CONS-052) | không chọn | **chọn** | không chọn |
| **Kết luận** | chậm nhất | **nhanh và sạch nhất** | nhanh nhưng bẩn |

## 3. Lấy gì — bảng module (V0, `src/lvl/`, đếm dòng)
| Nhóm | Module | Dòng | Cách làm |
|---|---|---|---|
| **Dùng lại (30)** | `geometry` `masks` `score` `score_mask` `store` `project` `data` `gold` `split` `split_audit` `decide` `rfdetr_tiles` `stage2_rfdetr` `stage2_rfdetr_tile` `stage2_models` `sam3_run` `sam3_mode` `anchors` `fuse` `monitor` `provenance` `promotion` `batch_select` `data_roles` `stage1` `stage2` `cvat_client` `class_card` `manifest` `prep` | 6.617 | chép nguyên + test của nó; đổi `lvl` → `autoline`; chạy test ở nhà mới |
| **Sửa cho hợp (6)** | `pipeline` (1.174 — bỏ nguồn nháp `linevue_*`, đường dẫn `parents[2]`) · `linevue_models` → `draft_models` · `linevue_source` → `draft_source` · `stage0_e2e` (bỏ mặc định `exclude_class="mold"`) · `hydro_gold` (thêm `other`, theo chuẩn QĐ 166) · `label_audit` | 2.312 | chép rồi sửa có chủ đích, mỗi sửa có test |
| **Không mang (12)** | `bench` `figs` `vlm_run` `stored` `region` `region_score` `gpt_region` `qwen_verify` `anomaly_region` `stage0` `audit` `hydro_sim` — công cụ thí nghiệm cũ / dự án mô phỏng | 2.508 | để ở LVL; cần thì xét lại sau (FID mới) |

**Chép theo giai đoạn, không chép một lần** (GPT lượt 4): mỗi giai đoạn chép đúng module cần + test → test xanh → mới sang giai đoạn sau (§5). Script (`scripts/`) **không chép mặc định** — 21 script ghi cứng `projects/linevue` (RPT-039 D5); script nào cần thì viết lại nhận `--project`.

**Không mang:** cấu hình `linevue.project.yaml` / `hydro_sim.project.yaml` (RPT-039 D9) · kho `projects/` · gold / split / checkpoint v1.5 · `pipeline_map` · QĐ / CT / CA cũ · EXP / RPT cũ (tra cứu tại LVL).

## 4. Hệ ISO — mang khung, viết mới nội dung
| Phần | Làm gì | Ghi chú |
|---|---|---|
| Sổ tay AIMS | **mang khung** (vai trò · trình tự · hồ sơ · đặt tên · lưu trữ · truy vết · kiểm soát AI 5 lớp · mở / đóng phiên · hàng đợi · tư vấn kiểm chéo) — **rút gọn**, tiền tố `ALN-`; thêm luật "LVL chỉ đọc" | bỏ phần lịch sử phiên bản v1.0–v2.9 của LVL |
| CLAUDE.md | **viết mới**: AutoLine là gì, nguồn = `source/`, Hydro = chuẩn nhãn (QĐ 166), LVL chỉ đọc, 5 điều không quên | sửa luôn lỗi B1 (RPT-039) |
| SRS | **viết mới từ `source/`**: cùng 3 slide James + lời Andy về Hydro (QĐ 161–169); **ghi sẵn 2 câu mở**: SL1-a vs gộp dữ liệu (A1) · licence Hydro (A5) | không chép SRS LVL |
| Kiến trúc | **viết mới** ngắn: store theo dự án, pipeline, nguồn dữ liệu đọc LVL | |
| Sổ quyết định | **bắt đầu QĐ 1**; mang QĐ còn hiệu lực **161–169** thành QĐ đầu của AutoLine, ghi "gốc: LVL QĐ 16x" | QĐ 158 / 160 / 170 không mang |
| Công cụ | **mang + sửa tên:** `hook_guard` (chặn ghi `D:\LineVue_Label`), `session_digest`, `check_docs` (tiền tố `ALN-`), `progress` (kế hoạch mới rỗng), lệnh `start` / `note` / `end`, 5 mẫu hồ sơ (thêm trường **Dự án** — RPT-039 F1) | test công cụ chép kèm |
| `source/` | **chép** 3 slide James + lời Andy nguyên văn **còn hiệu lực** (Hydro, QĐ 161–169) + COPY_MANIFEST sha256 | nguồn yêu cầu duy nhất |
| Hồ sơ tham khảo | **không chép**; trỏ link LVL (RPT-037, CONS-051, REF-007, thẻ DS) | cần thì chép từng tệp có ghi |

## 4b. Dataset (Andy #2190 "không thấy đề cầp dataset")
### 4b.1 Hiện trạng trên đĩa so với thẻ DS (V0, đếm ảnh jpg / png + `du`, 2026-10-28)
| Thẻ LVL | Bộ | Đường dẫn thẻ ghi | Trên đĩa (V0) | Ảnh | Cỡ | Licence (thẻ) |
|---|---|---|---|---|---|---|
| DS-001 | Hydro CableInspect-AD | `data/raw/cableinspect_ad/` | ✅ có | 4.798 | 12,4 GB | **CC BY-NC-SA 4.0** (không thương mại) — QĐ 161 "Kinectrics có giấy phép", **chưa có văn bản** |
| DS-002 | LineVue (khách) | `data/raw/LineVue data/` | ✅ có | 2.241 | 1,0 GB | riêng của khách; Andy cho toàn quyền (QĐ 36) |
| DS-003 | RF100 cable damage | `data/raw/rf100_cable_damage/` | ✅ có (+ COPY_MANIFEST) | 1.318 | 114 MB | CC BY 4.0 |
| DS-004 | cable-damage-algo | `data/raw/cable_damage_algo/` | ✅ có (+ COPY_MANIFEST) | 2.000 | 146 MB | CC BY 4.0 |
| DS-005 | transmission-line (james-hif1g) | `data/raw/transmission_line_v3i/` | ❌ **không có** | — | — | CC BY 4.0 |
| DS-006 | high-voltage-transmission-lines | `data/raw/hv_transmission_lines_v1i/` | ❌ **không có** — có thư mục `High voltage transmission lines.v1i.coco` (1.278 ảnh, 70 MB) **nghi là bộ này, khác tên, không COPY_MANIFEST** | (1.278) | (70 MB) | CC BY 4.0 |
| DS-007 | MPCD drone | `data/raw/mpcd_multicable/` | ❌ **không có** | — | — | dữ liệu / repo **chưa kiểm** |
| — | (không thẻ) | — | `cable damage.v1i.coco` 1.318 ảnh / 115 MB · `cable-damage-algo.v1i.coco` 2.000 ảnh / 146 MB — **cùng số ảnh với DS-003 / DS-004, nghi trùng**, tạo 2026-10-28 15:12 | | | |
| dẫn xuất | LineVue bộ sạch / dải cáp (v1.5) | `data/clean/LineVue_v1`, `LineVue_v1_cable` | ✅ | 2.231 / 7.017 tệp | 908 MB / 2,1 GB | theo DS-002 |
| split | Hydro split v1 (gói gửi nhóm) | `data/share/LVL-DS-001_hydro_split_v1` (+ zip) | ✅ | | | theo DS-001 |

**Kết luận V0:** thẻ và đĩa **lệch ở 3 / 7 bộ** (DS-005, 006, 007) + 2 thư mục nghi trùng không thẻ. **Phải đối chiếu xong trước khi lập manifest đóng băng (GĐ 0)** — manifest lập trên kho lệch thì "bằng chứng" sai. Không xoá / đổi tên thư mục nào khi chưa hỏi Andy.

### 4b.2 Vai trò từng bộ ở AutoLine (đề xuất — chưa gộp train tới khi có SRS D-13 + văn bản licence)
| Bộ | Nhãn hiện có so với chuẩn Hydro (QĐ 166) | Vai trò đề xuất ở AutoLine | Điều kiện trước khi dùng |
|---|---|---|---|
| **Hydro (DS-001)** | **chính là chuẩn** — nhãn chuyên gia 7 lớp + mức, giữ nguyên (QĐ 166); 193 vết / 4.798 khung (lặp nhiều khung) | nguồn **định nghĩa lớp + ảnh mẫu chuẩn**; ứng viên **train** chính (QĐ 162) | **văn bản giấy phép** (A5) trước lượt train đầu; thu gọn khung (EXP-063) trước khi train; split theo vết (`anomaly_id`) |
| **LineVue (DS-002)** | nhãn v1.5 do Andy định nghĩa (GT3, VALID, I-gold, task 40–47) — **không theo Hydro** (QĐ 168) | **dữ liệu khách đích**: gold (validation + test) sau **chấm lại theo Hydro** (đợt A: VALID 15 + GT3 24 = 39 ảnh); train sau đợt C / D | nhãn v1.5 chỉ dùng **làm điểm xuất phát chấm lại**, đọc từ LVL, không coi là đáp án |
| RF100 (DS-003) | 2 lớp `break` / `thunderbolt` — khác chuẩn | phụ: `thunderbolt` → ứng viên `overheating` / deposit (RPT-036 §10.7) | quy đổi có bảng phiên bản (P6); xem lại nhãn |
| cable-damage-algo (DS-004) | 3 lớp bằng nhau tuyệt đối, `wear` đáng ngờ; **trùng DS-003 1.318 ảnh** | phụ, chỉ phần ngoài RF100 (614 ảnh) | xem lại nhãn; không trộn cả hai bộ |
| james-hif1g (DS-005) | 1 lớp `Defect` | **vẽ lại** theo chuẩn — ứng viên corrosion / discolouration | **dữ liệu chưa thấy trên đĩa** (4b.1) |
| HV lines (DS-006) | nhãn **cấp ảnh** (box cả đoạn dây) | vẽ lại nếu thấy vết | đối chiếu thư mục khác tên (4b.1) |
| MPCD drone (DS-007) | 1 lớp `brokencable` + mask cáp | **miền drone — riêng, không trộn** ảnh robot; mask cáp thử tách dải cáp | dữ liệu chưa thấy trên đĩa; licence chưa kiểm |

### 4b.3 Mang gì về dataset sang AutoLine
| Thứ | Cách | Ghi chú |
|---|---|---|
| Ảnh gốc | ~~đọc tại LVL~~ → **v0.8: nhập vào kho AutoLine** (§9.3) từ nguồn hiện có (§4b.3b): Hydro + DS-005 + DS-006 ← `D:\Auto_Label\data\raw\` · LineVue ← `D:\LineVue_Label\data\raw\LineVue data` · DS-003 / 004 ← tải lại Roboflow · Andytest 43 ảnh ← `Downloads\NewData\Andytest\`; `configs/data_sources.yaml` ghi nguồn + sha256 | GĐ 2; quyền đọc ≠ quyền train (§9 C) |
| Thẻ DS | **viết thẻ mới `ALN-DS-NNN`**, mỗi thẻ có `Dự án: autoline`, bảng **vai trò theo dự án**, trỏ thẻ LVL gốc `@lvl-v1.5-final` | sửa lệch đường dẫn ngay ở thẻ mới |
| Nhãn chuyên gia Hydro (`cable_*.json`, `cable_*_seg.json`) | đọc tại LVL (nằm trong `data/raw/cableinspect_ad`) | chuẩn, không sửa |
| Nhãn LineVue v1.5 (`projects/linevue/data/labels/`, GT3, VALID, I-gold) | **đọc** làm điểm xuất phát chấm lại; kết quả chấm lại = tệp mới trong AutoLine | không ghi ngược |
| Sổ bất đồng Hydro `runs/OVERHEAT_CERT/`, bảng chuẩn vết `projects/linevue/chuan_vet/` | đọc; bản mới sinh trong AutoLine | (RPT-039 D6) |
| Dẫn xuất v1.5 (`data/clean/LineVue_v1*`) | có thể **đọc** bộ sạch (bỏ trùng) làm đầu vào; chuẩn hoá S1–S5 (RPT-036) sinh mới trong AutoLine | không dùng `LineVue_v1_cable` v1.5 làm đáp án |
| Split | **không mang** split v1.5 / hydro_sim v3 / share v1; AutoLine định nghĩa split mới **sau EXP-063** (thu gọn khung) | ghi lý do trong FID |
| Gold AutoLine | = validation + test (RPT-037 §2); bắt đầu từ **đợt A 39 ảnh** chấm lại theo Hydro; gold Hydro theo vết | không bao giờ train (SRS-CS-003) |

### 4b.3b Kết quả kiểm kê (GĐ 0 (a), QĐ 170 câu 8 — Andy #2194; chỉ đọc, không xoá / sửa) — V0
So từng tệp: danh sách đường dẫn tương đối + sha256 từng tệp + số ảnh + thư mục con (script chỉ đọc; kết quả [kiem_ke_dataset_20261028.json](kiem_ke_dataset_20261028.json)).

| Thư mục | So với | Kết quả (V0) | Kết luận |
|---|---|---|---|
| `data/raw/cable damage.v1i.coco` (tạo 28/10 15:04–15:12) | `data/raw/rf100_cable_damage` (DS-003) | **1.323 / 1.323 tệp trùng đường dẫn + sha256**; cùng 1.318 ảnh, cùng `test/train/valid`; DS-003 thêm đúng 1 tệp `COPY_MANIFEST.json` | **trùng hoàn toàn** — bản giải nén thô của DS-003 |
| `data/raw/cable-damage-algo.v1i.coco` (15:12) | `data/raw/cable_damage_algo` (DS-004) | **2.005 / 2.005 tệp trùng**; cùng 2.000 ảnh; DS-004 thêm `COPY_MANIFEST.json` | **trùng hoàn toàn** — bản thô của DS-004 |
| `data/raw/High voltage transmission lines.v1i.coco` (15:13–15:14) | nguồn thẻ DS-006 `D:\Auto_Label\data\raw\high-voltage-transmission-lines.v1i.coco` (chỉ đọc) | **1.283 / 1.283 tệp trùng**; 1.278 ảnh | **= DS-006**, nhưng **khác tên** với thẻ (`hv_transmission_lines_v1i`) và **không có COPY_MANIFEST** |
| DS-005 `data/raw/transmission_line_v3i` | — | không có trong LVL; **nguồn còn ở** `D:\Auto_Label\data\raw\transmission-line.v3i.coco` (V0 `find`) | **chưa chép vào LVL** (thẻ ghi đã chép — sai) |
| DS-007 `data/raw/mpcd_multicable` | nguồn thẻ `C:\Users\PC\Downloads\NewData\MulticableData` | **không thấy** — `NewData` hiện chỉ có `Andytest\` (5 thư mục `…_andy_corrosion`); không thấy `*multicable*` / `*mpcd*` trong Downloads / Desktop / Documents / `_inbox` (sâu 4 cấp) | **mất dấu nguồn** — hỏi Andy |

**Kết luận:** 2 thư mục không thẻ là **bản trùng hoàn toàn** của DS-003 / DS-004 (có thể bỏ — **chờ Andy**, không tự xoá); `High voltage…` **chính là DS-006** (sửa thẻ hoặc đổi tên thư mục — chờ Andy); DS-005 **chưa từng có trong LVL** nhưng nguồn còn ở Auto_Label → **AutoLine nhập thẳng từ nguồn** khi duyệt (GĐ 2); DS-007 **không tìm thấy nguồn**. Ghi thêm: `Downloads\NewData\Andytest\` có 5 thư mục `…_andy_corrosion` (Andy đang làm nhãn corrosion?) — Claude không đụng.

**Đã xử lý (Andy #2196 "ok all", 2026-10-28):** (1) **xoá** `cable damage.v1i.coco` + `cable-damage-algo.v1i.coco` sau khi so lại sha256 lần 2 (1.323 / 1.323, 2.005 / 2.005) — ghi NAME_MAP · (2) thẻ **DS-006 v0.2** sửa đường dẫn = `High voltage transmission lines.v1i.coco` · (3) thẻ **DS-005 v0.2**: không có trong LVL, AutoLine nhập thẳng từ Auto_Label ở GĐ 2 · (4) thẻ **DS-007 v0.2**: tạm bỏ khỏi kế hoạch. `data/raw/` nay còn 5 thư mục: `cableinspect_ad` · `LineVue data` · `rf100_cable_damage` · `cable_damage_algo` · `High voltage transmission lines.v1i.coco`.

**Dọn ổ đĩa (Andy #2200–#2204, 2026-10-28) — thay đổi nơi lấy dữ liệu cho GĐ 2:** `data/raw/` của LVL **chỉ còn `LineVue data`**. Đã xoá: Hydro (sau khi so 4.806 / 4.806 tệp sha256 với Auto_Label), DS-003, DS-004, DS-006, `data/share`. Danh sách sha256 lưu trong [bang_chung_xoa_data_raw/](bang_chung_xoa_data_raw/). **Nguồn nhập cho AutoLine (GĐ 2):** Hydro + DS-006 + DS-005 → `D:\Auto_Label\data\raw\` (chỉ đọc; **đây là bản duy nhất trên máy — không xoá**) · LineVue → `D:\LineVue_Label\data\raw\LineVue data` · DS-003 / DS-004 → **tải lại Roboflow**, so với bản ghi lúc chép (sha256 zip + tệp nhãn, tên + cỡ từng tệp — **không có sha256 từng ảnh**, đính chính #2211) · DS-007 tạm bỏ. **`Downloads\NewData\Andytest\`** (V0 #2211): 43 ảnh, không nhãn, Andy chọn 28/10 14:48–15:10 làm ứng viên **corrosion** — 6 ảnh từ DS-003 + 37 ảnh từ DS-004 (khớp tên + cỡ), **0 / 43 trùng LineVue** (sha256); AutoLine **chưa lọc gì** (chưa tồn tại) → nhập ở GĐ 2 như "bộ chọn tay của Andy", có thẻ riêng. Hệ quả LVL: 2 test đọc Hydro nay bỏ qua (624 passed + 2 skipped).

### 4b.4 Việc dataset thêm vào các giai đoạn
- **GĐ 0:** đối chiếu thẻ DS ↔ đĩa (4b.1) → Andy quyết với 3 thẻ lệch + 2 thư mục nghi trùng → ghi kết quả → **rồi** mới lập manifest đóng băng.
- **GĐ 2:** `data_sources.yaml` + thẻ `ALN-DS-001…` + bảng 4 loại dữ liệu (CONS-053: khách · công khai / giấy phép · nội bộ · vai trò).
- **GĐ 4:** split + gold AutoLine (sau EXP-063 + đợt A).

## 5. Thứ tự dựng AutoLine (mỗi bước: test xanh mới đi tiếp)
| GĐ | Việc | Ai | Kết quả |
|---|---|---|---|
| 0 | **Khoá LVL có bằng chứng** (§6, §9 A): (a) **đối chiếu thẻ DS ↔ đĩa** ✅ (§4b.3b; Andy #2196 + dọn ổ đĩa #2200–#2204) → (b) **commit** ✅ `bd6f73e` + `ef5f628` → (c) danh sách tệp ngoài git có chủ đích + manifest sha256 (`data/raw/LineVue data`, `data/clean`, `projects/linevue`, checkpoint baseline) + **hồ sơ bằng chứng đóng băng** (commit, `git status`, sha256 tổng manifest, test **624 passed + 2 skipped** — 2 test đọc Hydro bỏ qua sau khi xoá Hydro khỏi LVL, giờ) — **chưa làm** | Claude, Andy | LVL FROZEN có bằng chứng |
| — | **Cổng cứng (GPT §9 A + Grok K4):** **không bắt đầu GĐ 1 khi chưa có hồ sơ bằng chứng đóng băng của GĐ 0** | | |
| 1 | Repo rỗng `D:\AutoLine` + `git init` + **khung ISO** (§4) + `source/` + `pyproject.toml` | Claude | check_docs + test công cụ xanh |
| 2 | **Kiểm kê + quyền + nhập kho dữ liệu** (v0.5, GPT lượt 6): kiểm kê raw / nhãn / gold / split / checkpoint / dẫn xuất → bảng điều kiện dùng từng nguồn → **nhập** nguồn đã duyệt vào `datasets/sources/` (sha256 + manifest có trường `usage`) — **nguồn v0.8:** Hydro + DS-005 + DS-006 từ `D:\Auto_Label\data\raw\` (bản duy nhất, chỉ đọc) · LineVue từ LVL (QĐ 171 — đã xác nhận, không cần cách ly) · DS-003 / 004 tải lại Roboflow, so bản ghi lúc chép (zip + nhãn + tên / cỡ) · Andytest 43 ảnh corrosion · DS-007 tạm bỏ | Claude, Andy duyệt từng nguồn + cho chép > 1 GB | test: pipeline từ chối dataset không có `usage` hợp lệ; grep `LineVue_Label` trong `src/` + `configs/` = 0 |
| 3a | **Đợt chép đầu (V0 không phụ thuộc ngoài nhóm, §9.4 R5):** `geometry` `masks` `score` `data` `manifest` `prep` `fuse` `provenance` `monitor` + test; mỗi module một dòng **sổ kế thừa** (R4) | Claude | test đợt đầu xanh, ghi trước / sau |
| 3b | **Đợt 2:** `project` `store` `gold` `split` `split_audit` `score_mask` `decide` + test | Claude | test xanh |
| 4 | **Bộ lớp Hydro** (Andy trả lời 2 điểm QĐ 164) → `autoline.project.yaml` (hoặc tên dự án Andy chọn) | Andy quyết, Claude viết | cấu hình hợp lệ + test |
| 5 | Stage 0 / 1: `sam3_run` `sam3_mode` `rfdetr_tiles` `anchors` `stage1` `cvat_client` `class_card` (`manifest` / `prep` đã ở 3a); **quyết nguồn model SAM 3**: hiện chỉ ở `D:\Auto_Label\models\sam3` (LVL trỏ tới ở 7 chỗ, #2212) → đọc từ đó hay chép vào `models/` AutoLine có sha256 + licence | Claude | test xanh |
| 6 | Stage 2 + pipeline (6 module sửa) + **chạy thử thật** (GPU, vài ảnh, cùng checkpoint baseline) **so với LVL** trên cùng ảnh (Grok K7) | Claude | test tích hợp xanh + kết quả chạy thật khớp LVL |
| 7 | GitHub private `vietsharescom/AutoLine` — **push khi Andy confirm** | Andy | |

Việc trước mắt (N1 EXP-063 thu gọn khung · N2 chấm lại gold) làm **ở AutoLine sau GĐ 3–4**.

**Danh sách kiểm mỗi GĐ chép code (§9 B):** (1) import nội bộ đủ trong nhóm chép · (2) grep `linevue` / `projects/linevue` / `LineVue_v1` / `mold` / `parents[2]` — không còn giả định LVL; **grep `lvl` (import + chuỗi `"lvl.`) = 0** (Grok K2) · (3) giá trị mặc định đúng cho AutoLine · (4) test của module xanh ở AutoLine · (5) COPY_MANIFEST (gốc + sha256 + `@lvl-v1.5-final`).

## 6. LVL khi AutoLine chạy — khoá gì, cho AutoLine vào gì
### 6.1 LVL khoá
| Khoá gì | Cách |
|---|---|
| Toàn bộ LVL = **FROZEN** | commit cuối (hồ sơ phiên này) + tag `lvl-v1.5-final` đã có; khối "LVL ĐÓNG BĂNG — mở lại cần QĐ Andy" đầu PROJECT_STATUS + CLAUDE.md |
| Code, cấu hình, kho `projects/`, gold, task CVAT 40–47, kế hoạch | không sửa; kế hoạch D3–D7 / E3 / E4 / D8 ghi "treo" |
| Ảnh gốc còn lại `data/raw/LineVue data` + `data/clean` + kho `projects/linevue/` | **manifest sha256** lập lúc khoá (RPT-039 / CONS-053: test xanh ≠ dữ liệu an toàn); AutoLine so manifest khi nhập LineVue (v0.8: Hydro / DS-003…006 đã xoá khỏi LVL — §4b.3b) |
| Thư mục LVL | **cấm xoá / di chuyển / đổi tên** tới khi AutoLine nhập xong LineVue (GĐ 2) |
| **`D:\Auto_Label`** (v0.8) | **cấm xoá**: bản duy nhất trên máy của Hydro, DS-005, DS-006 + model SAM 3 mà LVL đang dùng (#2212) |

### 6.2 AutoLine được vào LVL — chỉ đọc 4 thứ
| Vào gì | Để làm gì | Điều kiện |
|---|---|---|
| Ảnh gốc `data/raw/LineVue data` (v0.8: chỉ còn LineVue trong LVL) | **nhập** vào kho AutoLine ở GĐ 2 (QĐ 171) | đọc lúc nhập, sha256 khớp manifest; **gộp để train vẫn tạm dừng** tới khi có SRS D-13 (A1) + văn bản licence (A5) |
| Code `src/lvl/` | chép chọn lọc (§3) | mỗi lần chép ghi COPY_MANIFEST AutoLine (đường dẫn gốc + sha256 + `@lvl-v1.5-final`) |
| Checkpoint v1.5 (RF-DETR R1-tile…) | **baseline A** để so (CONS-051) | đọc, ghi sha256; không train tiếp trên đó trong LVL |
| Hồ sơ cũ (EXP / RPT / CONS / thẻ DS / `source/`) | tra cứu | trỏ link `LVL-…@lvl-v1.5-final` |

**Không được:** ghi / sửa / xoá bất cứ gì trong `D:\LineVue_Label` — hook AutoLine chặn (đường dẫn chuẩn hoá `resolve()`).
**LVL không nhận gì từ AutoLine.** Quay lại LVL: mở `D:\LineVue_Label` → `start` → 626 test xanh → làm tiếp (RPT-038 §9).

## 7. Rủi ro mang sang AutoLine (không tự hết khi làm mới)
| # | Rủi ro | Xử lý ở AutoLine |
|---|---|---|
| A5 | Hydro **CC BY-NC-SA** (không thương mại) vs QĐ 161 "Kinectrics có giấy phép" — chưa có văn bản (RPT-039 §9.3) | SRS câu mở; lưu văn bản vào `source/` trước lượt train đầu; tới lúc đó model = `allowed_for_client: false` |
| A1 | SL1-a "Client data is never pooled" vs gộp Hydro + LineVue + dataset ngoài | SRS câu mở + bảng 4 loại dữ liệu; tạm dừng gộp train (CONS-053) |
| C3 | Bộ lớp Hydro chưa chốt (2 điểm QĐ 164) | Andy trả lời trước GĐ 4 |
| — | AutoLine phụ thuộc dữ liệu LVL | manifest + cấm xoá LVL; chuyển kho riêng sau (RPT-038 §7) |
| — | Hai bản code trôi khỏi nhau | LVL FROZEN nên chỉ AutoLine đổi; mang ngược có biên bản |

## 8. Andy cần quyết
| # | Câu hỏi | Đề xuất |
|---|---|---|
| 1 | Code: **chép chọn lọc theo giai đoạn** (§3, §5) | đồng ý |
| 2 | Namespace: đổi `lvl` → `autoline` khi chép | đồng ý (GPT lượt 4; LVL đóng băng nên ít mang ngược) |
| 3 | Dữ liệu: ~~đọc từ LVL~~ → **v0.5: nhập ảnh gốc vào kho riêng AutoLine** (~13,7 GB, ổ D còn 96 GB), từng nguồn sau khi duyệt quyền; đọc LVL chỉ lúc nhập (§9.3) | đồng ý — cho phép chép > 1 GB |
| 4 | ISO: **mang khung, viết mới nội dung** (§4) | đồng ý |
| 5 | Khoá LVL như §6.1 + commit hồ sơ phiên này | đồng ý (commit cần Andy confirm riêng) |
| 6 | Cho Claude **ghi vào `D:\AutoLine`** (ngoại lệ luật "chỉ làm trong `D:\LineVue_Label`") | cho, chỉ thư mục này |
| 7 | Tên dự án trong AutoLine (`project_id`): `autoline`? | `autoline` |
| 8 | **Dataset lệch (§4b.1):** DS-005 / DS-007 không thấy trên đĩa — Andy có bản ở đâu (vd vẫn trong `D:\Auto_Label` / Downloads)? · thư mục `High voltage transmission lines.v1i.coco` = DS-006? · `cable damage.v1i.coco`, `cable-damage-algo.v1i.coco` (tạo 15:12 hôm nay) — ai tạo, giữ hay bỏ? | Claude so sha256 từng ảnh giữa thư mục nghi trùng và DS-003 / 004 / 006 (chỉ đọc) rồi báo; không xoá khi chưa hỏi |
| 9 | Vai trò dataset ở AutoLine (§4b.2) | duyệt bảng; gộp train vẫn tạm dừng |
| 10 | **QĐ 36 (Andy cho toàn quyền dữ liệu LineVue) có áp cho AutoLine không?** QĐ 36 ghi cho dự án LVL; GPT (§9.3 D-G3) đề nghị cách ly LineVue mặc định tới khi có căn cứ rõ | Andy xác nhận "có" bằng lời → Claude ghi nguồn mới; tới lúc đó LineVue ở `quarantine` |

Sau khi Andy chốt: Claude ghi **QĐ 170 bản sửa lần 3** (nguồn nguyên văn) rồi làm GĐ 0.

## 9. Kiểm chéo GPT (lượt 5, Andy #2189 "check double") và phân tích
Nguyên văn: [LVL-CONS-052/gpt_r5_rpt040.md](../../consultations/LVL-CONS-052/gpt_r5_rpt040.md). **GPT đồng ý hướng RPT-040** (repo riêng `D:\AutoLine`, `project_id = autoline`, LVL đóng băng, chép chọn lọc theo giai đoạn + đổi namespace, mang khung ISO viết mới nội dung, chưa gộp train) và siết 3 điểm:

| # | Ý GPT | Phân tích Claude (V0 khi kiểm được) | Đưa vào |
|---|---|---|---|
| A | **Đóng băng LVL phải có bằng chứng**: commit thật, trạng thái working tree, manifest sha256; hook chặn ghi chỉ là lớp phụ, không thay quyền chỉ đọc | **Đúng, và hiện LVL chưa đạt:** HEAD `3c4bd57` = tag `lvl-v1.5-final` (V0) nhưng **working tree còn 33 mục thay đổi / chưa theo dõi** (hồ sơ phiên này + tệp ngoài git có thoả thuận). → GĐ 0 phải: commit hồ sơ (Andy confirm) → ghi danh sách tệp ngoài git có chủ đích → lập manifest → **hồ sơ bằng chứng đóng băng** (commit, `git status`, manifest sha256 tổng, 626 test, ngày giờ). Quyền chỉ đọc cấp hệ điều hành (`attrib +R` / `icacls`): **không đề xuất** — chặn cả Andy, khó gỡ, không chặn tạo tệp mới; manifest so lại bắt được mọi thay đổi | §5 GĐ 0, §6.1 |
| B | **30 module là ứng viên**, không phải lệnh chép; trước mỗi giai đoạn kiểm import, phụ thuộc nội bộ, đường dẫn, mặc định, test — đặc biệt `project` `store` `gold` `split` `pipeline`; đổi namespace không xoá giả định LVL | Đúng. Đã có V0: import nội bộ từng module (vd `gold` ← `masks` `store` `project`; `pipeline` ← 12 module) và 4 điểm mặc định v1.5 (RPT-039 §3.E). → **danh sách kiểm mỗi giai đoạn**: (1) import nội bộ đủ trong nhóm chép · (2) grep `linevue` / `projects/linevue` / `LineVue_v1` / `mold` / `parents[2]` · (3) giá trị mặc định · (4) test của module chạy xanh ở AutoLine · (5) ghi COPY_MANIFEST | §3, §5 |
| C | **Quyền đọc ≠ quyền huấn luyện**: đọc ảnh từ LVL không có nghĩa được gộp / train mọi nguồn | Đúng, khớp §6.2 (gộp train tạm dừng tới SRS D-13 + văn bản licence A5). Ghi rõ thành luật riêng ở AutoLine | §6.2, SRS AutoLine |
| — | Số liệu (30 module, 6.617 dòng, 626 test, 1–2 phiên) giữ nhãn V0 / V3 tới khi kiểm lại; test xanh ≠ hành vi tương đương / dữ liệu an toàn | Đúng: số module / dòng là **V0** (đếm `wc -l`); **1–2 phiên là V3** (ước) | đã ghi nhãn |
| — | Bước tiếp: **QĐ 170 bản sửa lần 3** có phạm vi, điều kiện chấp thuận, bằng chứng GĐ 0 — rồi mới triển khai | Đồng ý — khi Andy chốt §8 | §8 |

**Kết luận sau kiểm chéo:** hướng không đổi; thêm vào GĐ 0 **hồ sơ bằng chứng đóng băng** và vào mỗi GĐ chép code **danh sách kiểm 5 mục**.

### 9.2 Kiểm chéo Grok (Andy #2191) và phân tích
Nguyên văn: [LVL-CONS-052/grok_r2_rpt040.md](../../consultations/LVL-CONS-052/grok_r2_rpt040.md) (sha256 `61a2593b7e0f4b5a…`, sửa 22:44). **Grok chọn RPT-040** ("tốt hơn rõ rệt so với RPT-038"; sạch · nhanh hơn viết mới · kiểm soát theo giai đoạn · LVL được bảo vệ). Grok **không nhắc dataset** — có thể đã đọc bản trước §4b (v0.2); chưa rõ.

| # | Ý Grok | Phân tích Claude | Đưa vào |
|---|---|---|---|
| K1 | Rủi ro: giả định v1.5 còn sót trong code (đường dẫn cứng, `exclude_class="mold"`, `parents[2]`, tên `linevue_`) — **Cao** | khớp danh sách kiểm 5 mục (§5); Grok nhấn **grep kỹ 6 module phải sửa** — nhận | §5 |
| K2 | Đổi namespace `lvl` → `autoline` không sạch — TB; không để sót `import lvl` | nhận; thêm vào danh sách kiểm: **grep `lvl` (import + chuỗi `"lvl.`) = 0** trong nhóm đã chép (V0 LVL hiện có 139 dòng import + 9 chuỗi `"lvl.…"`) | §5 mục (2) |
| K3 | Quyền đọc ≠ quyền train — **Cao**; ghi **luật cứng** trong CLAUDE.md + SRS AutoLine | khớp §9 C (GPT) — hai AI cùng nêu | §4, §6.2 |
| K4 | LVL **chưa thật sự FROZEN** (working tree 33 mục) — **Cao ngay lúc này**; **không làm GĐ 1 khi chưa xong GĐ 0** | khớp §9 A; thêm thành **cổng cứng**: GĐ 1 bị chặn tới khi có hồ sơ bằng chứng đóng băng | §5 |
| K5 | Hai bản code trôi xa — chấp nhận, mang ngược bằng tay có biên bản | khớp §7 / RPT-038 §8.3 | đã có |
| K6 | "1–2 phiên" là V3, thực tế thường lâu hơn vì giả định ẩn | đúng — giữ nhãn V3; không hứa ngày (CA-067) | đã ghi V3 |
| K7 | **Test xanh ≠ hành vi tương đương**: chép + đổi namespace có thể qua test unit nhưng **hỏng khi chạy pipeline thật** (đường dẫn, config, GPU) | **ý mới cụ thể**: thêm **chạy thử thật** ở GĐ 6 — như `scripts/linevue_d9_smoke.py` ở LVL (5 ảnh, GPU, ~4,5 giây / ảnh, VRAM ~1,3 GB — RPT-034) — so kết quả AutoLine với LVL trên cùng ảnh (cùng checkpoint baseline) | §5 GĐ 6 |
| K8 | Phụ thuộc dữ liệu LVL kéo dài — xoá / di chuyển LVL thì AutoLine gãy tới khi có kho riêng | khớp §6.1 "cấm xoá / di chuyển LVL" + RPT-038 §7 | đã có |
| K9 | Điều kiện trước khi tạo tệp ở `D:\AutoLine`: xong GĐ 0 · Andy trả lời 2 điểm QĐ 164 trước GĐ 4 · CLAUDE.md AutoLine ghi 3 luật (LVL chỉ đọc · cấm gộp train tới khi có SRS + licence · kết quả chỉ ghi ở AutoLine) | khớp §4 / §5 | đã có |

### 9.3 Kiểm chéo GPT lượt 6 — dataset (Andy #2192) và phân tích
Nguyên văn: [LVL-CONS-052/gpt_r6_dataset.md](../../consultations/LVL-CONS-052/gpt_r6_dataset.md) (sha256 `45f726cf4a9fb3f0…`, sửa 22:51). GPT: **dataset là rủi ro lớn nhất**; đề nghị **đổi một điểm của phương án**: không để AutoLine phụ thuộc lâu dài vào kho dữ liệu LVL — đọc từ LVL chỉ là **chuyển tiếp có kiểm soát**.

| # | Ý GPT | Phân tích Claude (V0 khi kiểm được) | Kết luận |
|---|---|---|---|
| D-G1 | AutoLine **tự sở hữu dữ liệu**: kho `D:\AutoLine\datasets\{sources\{hydro, external}, quarantine\pending_approval, processed, annotations, splits, gold, manifests}` + `configs/data_sources.yaml` | **Đúng và rẻ hơn tôi nghĩ:** ảnh gốc cần nhập ~**13,7 GB** (Hydro 12,4 + LineVue 1,0 + 3 bộ ngoài có trên đĩa ~0,3 — không tính 2 thư mục nghi trùng); ổ D còn **96 GB trống** (V0 `df`). Nhập vào kho riêng **bỏ được ràng buộc "cấm xoá / di chuyển LVL"** (§6.1) và rủi ro K8 Grok | **Đổi §4b.3 / §6.2:** ảnh **nhập (chép) vào kho AutoLine** theo từng nguồn đã duyệt, sha256 + manifest; đọc LVL **chỉ trong lúc nhập**. Chép > 1 GB cần Andy cho (CLAUDE.md điều 4) |
| D-G2 | **Không symlink / đường dẫn ngầm** tới `D:\LineVue_Label` trong pipeline AutoLine | đúng; `store.py` đã chặn đường dẫn ra ngoài kho dự án (`resolve()`), thêm test AutoLine: grep `LineVue_Label` trong `src/` + `configs/` = 0 | Nhận — luật + test |
| D-G3 | **3 vùng**: A Hydro (công khai, CC BY-NC-SA — xét theo mục đích, không mặc định hợp thương mại) · **B LineVue (dữ liệu khách) — cách ly mặc định**: không chép, không train hỗn hợp, không lấy nhãn LineVue làm nhãn Hydro, tới khi có căn cứ cho phép · C 5 bộ ngoài — xét từng nguồn | A, C: đúng, khớp A5 / DS-007 "licence chưa kiểm". **B: GPT không biết QĐ 36** — Andy đã cho **toàn quyền** dữ liệu LineVue (train / fit, dev, test, AI ngoài, GitHub — [nguồn](../../source/20261017_andy_quyen_du_lieu_linevue.md)), và LineVue **chính là khách đích** của AutoLine. Nhưng QĐ 36 ghi cho **dự án LVL** → GPT đúng ở nguyên tắc: phải **ghi rõ quyền này áp cho AutoLine** bằng một QĐ / nguồn mới, không ngầm định. "Không lấy nhãn LineVue làm nhãn Hydro" — khớp QĐ 168 (chấm lại trước) | A, C nhận · **B: Andy xác nhận QĐ 36 áp cho AutoLine** (câu 10) — tới đó LineVue ở vùng cách ly |
| D-G4 | `quarantine` = cách ly, **không** phải nơi được train; không đưa LineVue vào nếu việc chép chưa được cho phép | hợp lý; pipeline chỉ nhận dataset có **trạng thái dùng hợp lệ trong manifest** (D-G5) | Nhận |
| D-G5 | Mỗi ảnh / nhãn / dẫn xuất truy được nguồn; split + gold tạo riêng; **pipeline chỉ nhận dataset có trạng thái hợp lệ trong manifest**; đổi nguồn / nhãn / ontology → **phiên bản dữ liệu mới**, không ghi đè | khớp P6 / P7 (RPT-039); "trạng thái dùng trong manifest" là **cơ chế cụ thể** cho "quyền đọc ≠ quyền train" (§9 C) — vd `usage: {train: false, eval: true, reason: "chờ văn bản licence A5"}` | Nhận — vào FID kho dữ liệu AutoLine |
| D-G6 | Hai mức độc lập: **kỹ thuật** (chạy không cần thư mục LVL) · **quyền sử dụng** (mọi tài sản có nguồn + quyền xác định). Chép ảnh **không đổi quyền**; nhãn mới **không xoá hạn chế** của ảnh gốc | đúng — đặc biệt Hydro: nhãn chấm lại vẫn chịu CC BY-NC-SA của ảnh | Nhận — sổ dự án P1 thêm 2 mức này |
| D-G7 | **Đổi thứ tự:** (1) kiểm kê dataset trước (raw, annotation, gold, split, checkpoint, dẫn xuất, gắn nguồn gốc) → (2) chốt điều kiện dùng từng nguồn → (3) kho AutoLine, nhập nguồn đã duyệt + sha256 + manifest → (4) split / gold / ontology mới → (5) rồi mới chuyển pipeline + train | hợp lý; khớp với lệch thẻ ↔ đĩa vừa phát hiện (§4b.1) — kiểm kê là việc **phải làm trước**. Lợi ích GPT nêu: AutoLine **xây và test được với dữ liệu đã được phép**, nhóm chưa rõ quyền vẫn cách ly | **Nhận** — §5 thêm GĐ dữ liệu (dưới) |

**Thay đổi phương án (v0.5):**
- §4b.3 / §6.2: ảnh gốc **nhập vào kho riêng AutoLine** (~13,7 GB, ổ D còn 96 GB) thay vì đọc lâu dài từ LVL; đọc LVL chỉ trong lúc nhập.
- §5: GĐ 2 thành **"Kiểm kê + quyền + nhập kho dữ liệu"**: (a) kiểm kê toàn bộ (gồm đối chiếu thẻ ↔ đĩa §4b.1) → (b) bảng điều kiện dùng từng nguồn (4 loại, CONS-053) → (c) nhập nguồn đã duyệt vào `datasets/sources/` + manifest có trường `usage` → (d) LineVue ở cách ly tới khi Andy xác nhận QĐ 36 áp cho AutoLine.
- Khi kho AutoLine xong: AutoLine **độc lập kỹ thuật** với LVL → LVL có thể lưu trữ / di chuyển mà AutoLine không gãy.

### 9.4 Kiểm chéo GPT lượt 7 — kế thừa gì từ LineVue (Andy #2193) và phân tích
Nguyên văn: [LVL-CONS-052/gpt_r7_ke_thua.md](../../consultations/LVL-CONS-052/gpt_r7_ke_thua.md) (sha256 `cb2ad2d2fb02d783…`, sửa 22:53). GPT: tận dụng **kết quả đã được LineVue chứng minh**, không mang toàn bộ tài sản; tách 3 thứ: (1) kết quả kỹ thuật đã kiểm chứng · (2) code + test tạo ra kết quả · (3) dataset / nhãn / gold / checkpoint — xét riêng nguồn gốc + quyền.

| # | Ý GPT | Phân tích Claude (V0 khi kiểm được) | Kết luận |
|---|---|---|---|
| R1 | Ưu tiên chép module ít phụ thuộc nghiệp vụ: `geometry` `masks` `score` `score_mask` · `data` `manifest` `prep` · `anchors` `fuse` `provenance` `monitor` · Stage 1 / 2 sau khi kiểm phụ thuộc | khớp nhóm "dùng lại" §3. **Kiểm import nội bộ (V0):** `geometry` `score` `data` `manifest` `prep` `anchors` `fuse` `provenance` `monitor` **không import module nội bộ nào**; `masks` ← `geometry`; **`score_mask` ← `gold` `masks` `score` `store`** — **không độc lập**, phải đi cùng nhóm `store` / `gold` | Nhận, **sửa đợt đầu** (R5) |
| R2 | Test đi cùng module; giữ test hành vi tổng quát, **viết lại** test phụ thuộc đường dẫn / ontology / cấu hình LineVue; 626 test LVL ≠ 626 test hợp lệ ở AutoLine | đúng — 7 tệp test đọc `linevue.project.yaml` / `hydro_sim.project.yaml` (V0, CONS-052 §2c) thuộc nhóm phải viết lại | Nhận |
| R3 | Số đo / benchmark / bài học LVL giữ làm **tham khảo**, không coi là kết quả AutoLine; checkpoint RF-DETR R1-tile làm baseline A **chỉ khi** xác minh nguồn trọng số, dữ liệu train, quyền — ban đầu chỉ tham chiếu, chưa fine-tune | đúng; R1-tile train trên LineVue (QĐ 152) → quyền theo QĐ 36 (câu 10) + licence `rfdetr` (Apache-2.0 theo RPT-019 — cần kiểm lại khi dùng) | Nhận |
| R4 | **Sổ "kết quả được kế thừa"**: `result_id` · `artifact` · `evidence` · `source_version` (commit / tag LVL) · `reuse_status` (candidate / verified / rejected) · `autoline_validation` · `data_license_status` | **ý mới, tốt hơn COPY_MANIFEST đơn thuần**: COPY_MANIFEST chỉ chứng minh **tệp chép đúng** (sha256); sổ kế thừa chứng minh **vì sao đáng dùng** + đã kiểm lại ở AutoLine chưa. Gộp: một dòng sổ = một module / kết quả, trỏ COPY_MANIFEST cho sha256 | **Nhận** — hồ sơ mới của AutoLine (GĐ 1) |
| R5 | Đợt đầu nhỏ: `geometry` `masks` `score` `score_mask` + test → kiểm import / đường dẫn → chép vào `autoline` → test độc lập, ghi trước / sau → đạt mới sang `data` `manifest` `store` `split` `gold` | đồng ý đợt nhỏ, nhưng **`score_mask` không vào đợt đầu được** (R1). **Đợt đầu đề xuất (V0, 0 phụ thuộc ngoài nhóm):** `geometry` · `masks` · `score` · `data` · `manifest` · `prep` · `fuse` · `provenance` · `monitor` (+ test). `score_mask` sang đợt 2 cùng `project` `store` `gold` `split` | Nhận có sửa |
| R6 | Không copy ngay: ảnh khách (trước khi xác minh quyền) · gold / annotation / split LVL · checkpoint v1.5 (trước khi xác minh) · 2 `project.yaml` · script ghi cứng · kết quả cũ (chỉ tham chiếu, ghi rõ dự án / dataset / phiên bản / điều kiện chạy) | khớp §3 "không mang" + §4b.3 + câu 10 | Đã có |
| — | GPT tự nêu: chưa đọc code / log benchmark — danh sách là thứ tự ưu tiên theo hồ sơ | Claude đã kiểm import (R1) — thứ tự GPT cần sửa một chỗ (`score_mask`) | — |

**Đồng thuận GPT + Grok:** cả hai chọn RPT-040; cả hai nêu **bằng chứng đóng băng trước** và **quyền đọc ≠ quyền train**. Grok thêm **chạy thử thật so với LVL** (K7) và **grep `lvl` = 0** (K2).

## Lịch sử phiên bản
| Phiên bản | Ngày | Nội dung |
|---|---|---|
| v0.1 | 2026-10-28 | Bản đầu (Andy #2186 / #2188) |
| v0.8 | 2026-10-28 | Andy #2215 "ok cập nhật mới nhất kế hoạch": đồng bộ kế hoạch sau dọn ổ đĩa — §5 GĐ 0 trạng thái (a) ✅ (b) ✅ (c) chưa; GĐ 2 nguồn dữ liệu mới (Auto_Label / LVL LineVue / Roboflow / Andytest); GĐ 5 bỏ lặp `manifest` `prep` + nguồn model SAM 3; §4b.3 / §6.1 / §6.2 sửa theo (cấm xoá `D:\Auto_Label`); kế hoạch đưa vào `configs/pipeline_map.yaml` A0–A7, việc LVL treo |
| v0.7 | 2026-10-28 | Andy duyệt §8 (#2194 → QĐ 170 sửa lần 3, QĐ 171); **§4b.3b kết quả kiểm kê dataset V0**: 2 thư mục = bản trùng DS-003 / DS-004 · `High voltage…` = DS-006 khác tên · DS-005 chỉ ở Auto_Label · DS-007 mất dấu nguồn |
| v0.6 | 2026-10-28 | §9.4 GPT lượt 7 kế thừa (#2193): **sổ kết quả được kế thừa** (7 trường) · đợt chép đầu sửa theo import V0 (`score_mask` phụ thuộc `gold` / `store` → đợt 2) · GĐ 3 tách 3a / 3b · checkpoint baseline chỉ tham chiếu tới khi xác minh quyền |
| v0.5 | 2026-10-28 | §9.3 GPT lượt 6 dataset (#2192): **đổi phương án dữ liệu** — nhập ảnh vào kho riêng AutoLine (~13,7 GB) thay đọc lâu dài LVL · 3 vùng (Hydro / LineVue cách ly tới khi xác nhận QĐ 36 / 5 bộ ngoài) · manifest có trường `usage` · GĐ 2 = kiểm kê + quyền + nhập kho · §8 câu 3 đổi, thêm câu 10 |
| v0.4 | 2026-10-28 | §9.2 kiểm chéo Grok (#2191): chọn RPT-040; thêm cổng cứng GĐ 0 → GĐ 1 · grep `lvl` = 0 · chạy thử thật so LVL ở GĐ 6 |
| v0.3 | 2026-10-28 | Andy #2190 "không thấy đề cầp dataset": **§4b dataset** — hiện trạng V0 7 bộ (thẻ ↔ đĩa lệch 3 / 7 + 2 thư mục nghi trùng) · vai trò từng bộ ở AutoLine · mang gì (ảnh đọc tại LVL, thẻ `ALN-DS` mới, nhãn v1.5 chỉ làm điểm xuất phát chấm lại, split / gold mới) · việc theo GĐ; GĐ 0 thêm đối chiếu thẻ ↔ đĩa; §8 thêm câu 8–9 |
| v0.2 | 2026-10-28 | §9 kiểm chéo GPT lượt 5 (#2189): GĐ 0 thêm hồ sơ bằng chứng đóng băng (working tree hiện 33 mục) · danh sách kiểm 5 mục mỗi GĐ chép code · quyền đọc ≠ quyền train |
