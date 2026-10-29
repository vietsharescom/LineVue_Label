# LVL-CONS-053 — Kiểm chéo báo cáo rà soát trộn lẫn v1.5 / linevue_hydro (LVL-RPT-039 v0.1)
ID: LVL-CONS-053 | Version: v0.2 | Status: DRAFT | Date: 2026-10-28
Liên quan: [LVL-RPT-039 v0.1](../reports/LVL-RPT-039_20261028_RA_SOAT_TRON_LAN_V15_LINEVUE_HYDRO/README.md) (tài liệu được kiểm) · QĐ 170 (sửa #2178) · đề xuất QĐ 171 / AIMS §16 · SRS-CS-012 (SL1-a)
Nguồn được hỏi: GPT (Andy #2183 dán `Andy_Note/GPT.md`) — nguyên văn ở `LVL-CONS-053/` (không sửa)

## 1. Câu hỏi
Andy tự gửi (#2182), đính kèm Word RPT-039 v0.1 (+ tệp đối chứng Claude gợi ý: CLAUDE.md, SRS, AIMS, 2 project.yaml, store.py — chưa rõ Andy gửi đủ). Câu hỏi gợi ý của Claude (nguyên văn câu Andy gửi chưa có trong hồ sơ):
- Q1 9 điểm Cao có đúng mức, có điểm nào sai so với tệp?
- Q2 Còn chỗ trộn lẫn nào chưa rà?
- Q3 P1–P11 thừa / thiếu / mâu thuẫn?
- Q4 SL1-a "Client data is never pooled" vs gộp Hydro + LineVue + dataset ngoài?
- Q5 Thứ tự 5 bước?

## 2. Bảng đối chiếu — GPT
Tệp nguyên văn: [LVL-CONS-053/gpt.md](LVL-CONS-053/gpt.md) (chép từ `Andy_Note/GPT.md`, sửa lúc 2026-10-28 22:25, sha256 `c6de6403…a1f5578`, khớp — V0). Bản dán còn dòng quảng cáo giao diện ChatGPT ở cuối — giữ nguyên.

| Q | Ý GPT (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| Q1 | Số 9 / 16 / 2 là theo báo cáo, **GPT không tự kiểm repo** | đúng — GPT chỉ đọc báo cáo; không có phản bác điểm nào (V1) | Ghi nhận | — |
| Q1 | **"626 test xanh ≠ dữ liệu an toàn"** — test không bắt được gold bị ghi đè hay task CVAT bị sửa | **đúng, ý mới quan trọng**: test đọc `linevue.project.yaml` thật nhưng không kiểm tệp trong `projects/linevue/` (V3) | **Nhận** → **manifest đóng băng v1.5**: sha256 mọi tệp `projects/linevue/` + `data/clean/LineVue_v1*` lập một lần, script so lại (đầu phiên / trước commit) | RPT-039 v0.2 P2, bước 1 |
| Q2 | Hook phải kiểm đường dẫn đã chuẩn hoá, tương đối, symlink — không chỉ so chuỗi | **đã có** — `hook_guard.py:29` dùng `Path(...).resolve()` (V0) | Đã có | ghi chú P2 |
| Q4 | **Không tự diễn giải "dataset công khai = được gộp"**; phân 4 loại: dữ liệu khách + giới hạn · công khai / có giấy phép + điều kiện · nội bộ LineVue + phạm vi tái dùng · vai trò train / validation / test / gold; xong mới viết D-13 | đúng; đề xuất cũ của Claude ("Andy chốt tạm diễn giải") quá nhanh (V3) | **Nhận** | RPT-039 v0.2 P8 + §8 câu 2 |
| Q4 | **Tạm dừng gộp dữ liệu train** cho tới khi rõ; Andy chốt nguyên tắc tạm, đưa câu hỏi vào K10 hỏi James | phù hợp; hiện chưa có train gộp nào chạy (V0: kế hoạch N1 / N2 không train) | **Nhận** | P8 |
| Q3 | Tệp nhãn xuất tối thiểu: `project_id` · `ontology_id` / `definition_version` · **nguồn dataset + phiên bản** · **phiên bản bảng quy đổi** | thêm 2 trường so với P6 v0.1 (V3) | **Nhận** | P6 |
| Q3 | P1 duyệt; P2 duyệt + kiểm cả đường dẫn dẫn xuất và **ghi ngoài hook** (script chạy tay) | ghi ngoài hook = lý do cần manifest đóng băng (dòng trên) | Nhận | P2 |
| Q3 | P3: hồ sơ cũ giữ nguyên, **không sửa hàng loạt để giả lập lịch sử** | khớp P3 v0.1 | Đã có | — |
| Q3 | P8 **chưa duyệt** tới khi giải xong SRS-CS-012 | nhận | Nhận | §8 |
| Q3 | **Sổ dự án theo 3 loại độc lập:** code · dữ liệu · phát hành | ý mới, hữu ích — nối với RPT-038 §7 giai đoạn (V3) | **Nhận** | P1 |
| Q5 | Thứ tự: (1) khoá baseline + rà nơi ghi (chưa chạy script rủi ro) → (2) quyết dữ liệu → (3) QĐ 171 / AIMS §16 / CLAUDE.md → (4) công cụ + test → (5) ontology rồi mới tạo dự án | hợp lý hơn thứ tự v0.1 (v0.1 ban hành QĐ trước khi khoá baseline). **Giữ một ngoại lệ:** sửa ngay CLAUDE.md dòng 8 (B1) ở bước 1 vì đọc mỗi phiên, sửa rẻ | **Nhận (có ngoại lệ B1)** | RPT-039 v0.2 §7 |
| Q5 | Ontology: cho chuẩn bị cấu hình / tài liệu nháp, **chưa chạy tạo nhãn hoặc train** tới khi xong 2 điểm QĐ 164 | khớp C3 | Nhận | §7 bước 5 |
| — | **Git: lại khuyên nhánh `linevue_hydro` từ tag** ("tag không tự ngăn sửa tệp trên master") | Andy **đã chọn `master`** (#2178). Lập luận GPT đúng một phần: trên `master`, sửa code chung cũng đổi code v1.5 — nhưng 626 test + tag giữ hành vi / bản tái lập; dữ liệu ngoài git không theo nhánh. **Không đổi quyết định**; báo Andy lập luận này | Không (giữ QĐ Andy) — báo Andy | §8 ghi chú |

## 2b. GPT lượt 2 — đọc `linevue.project.yaml`
Tệp nguyên văn: [LVL-CONS-053/gpt_r2_project_yaml.md](LVL-CONS-053/gpt_r2_project_yaml.md) (chép từ `Andy_Note/GPT.md`, sửa lúc 2026-10-28 22:28, sha256 `a13124373681aed0…` — V0). Claude kiểm từng dẫn chứng trong `configs/projects/linevue.project.yaml` (V0, số dòng):

| Ý GPT | Claude kiểm chứng (V0) | Nhận? | Đưa vào |
|---|---|---|---|
| Không chép nguyên `linevue.project.yaml` thành cấu hình `linevue_hydro` | đúng — tệp chứa ontology, gold, split, stage2 riêng v1.5 | Nhận | RPT-039 v0.3 bước 5 |
| Nhiều trục phiên bản: `ontology_version "1.5"` (dòng 32) · `class_card.version "2.1"` (25) · `definition_version` từng lớp; `deposit` dv 3 LineVue ≠ dv 3 Hydro | đúng (V0); bổ sung C1 | Nhận | C4 mới |
| Tên bản đồ quy đổi không tự mô tả nguồn / đích / dự án: `class_map_v1_to_v2` (48), `ontology_map_1_0_to_1_1` (42), `ontology_map_to_1_2` (43) | đúng (V0). **Thêm:** `class_map_v1_to_v2` hiện là quy đổi **nhãn Hydro 7 lớp → ontology LineVue v1.x** (chiều ngược với `linevue_hydro` cần) | **Nhận** | C4, P6 (tên bảng quy đổi ghi nguồn → đích + dự án) |
| `stage2.gold_file: projects/linevue/data/splits/igold_v1.json` (135) + `main_classes: [crushed, long_scratch, mold, deposit]` (143) gắn cứng LineVue | đúng (V0) | Nhận | D9 mới |
| `data_dir` / `raw_dir` / `anchors_source` trỏ `projects/linevue/…`, `runs/LVL-EXP-040` (61–88) | đúng (V0) | Nhận | D9 |
| `class_card.status: provisional`, `approved_by: null` (26–27) — `ontology_locked` (33) không phải phê duyệt cuối | đúng (V0) | Nhận | C3 |
| `model_licences` `allowed_for_client: false` (96 / 103 / 109) — không đưa vào bàn giao khách | đúng (V0; nằm trong chú thích) | Nhận | D9 / sổ licence |
| Split riêng (`physical_unit_id` 119, `holdout_domain inspection_14` 122, `salt` 124) — không chép sang Hydro | đúng (V0) | Nhận | D9 |
| `good_pool`, `good_hold_frac`, tham số Stage 2 = cấu hình có phiên bản, không là mặc định chung | hợp lý (V3) | Nhận | bảng đối chiếu cấu hình |
| QĐ 36 (quyền dùng LineVue trong LineVue) ≠ quyền gộp giữa dự án — không đổi quyền dựa riêng tệp này | đúng (V3) — khớp P8 tạm dừng | Nhận | P8 |
| **Trước khi tạo `linevue_hydro.project.yaml`: bảng đối chiếu từng trường × 3 nhóm (dùng chung · bắt buộc riêng · chưa được quyết)** + test chặn cấu hình Hydro trỏ gold / kho LineVue | ý mới, cụ thể (V3) | **Nhận** | RPT-039 v0.3 bước 5 |
| "Chưa có bằng chứng code ProjectStore / hook_guard bảo vệ" | GPT không có code; Claude **đã đọc** (#2176: `store.py:117-160`; `hook_guard.py:29` dùng `resolve()`) — nhưng `ProjectStore` chỉ chặn ghi **qua store**; cấu hình trỏ `gold_file` là chuỗi do code khác đọc → test ở bước 5 vẫn cần | Nhận một phần | — |

## 3. Kết luận + việc
- GPT **đồng ý chủ trương** QĐ 171 / AIMS §16; **không phản bác điểm rà nào**; khuyên duyệt chủ trương + thứ tự, **chưa** sửa tất cả ngay.
- Nhận vào RPT-039 v0.2: (1) manifest đóng băng v1.5 (test xanh ≠ dữ liệu an toàn) · (2) 4 loại dữ liệu trước D-13 + tạm dừng gộp train · (3) trường nhãn xuất thêm nguồn dataset + bảng quy đổi · (4) 3 loại độc lập trong sổ dự án · (5) thứ tự mới (khoá baseline trước), ngoại lệ sửa CLAUDE.md dòng 8 sớm.
- Andy: giữ `master` hay xét lại nhánh (GPT nêu lần 3).

## 4. Không nhận — vì sao
- Đổi chiến lược git sang nhánh: Andy đã quyết `master` (#2178); Claude không tự đổi — chỉ báo lại lập luận.
- "Andy chốt tạm diễn giải SL1-a ngay" (đề xuất cũ của Claude, không phải GPT): rút lại theo GPT — phân loại dữ liệu trước.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-28 | Andy #2183 dán GPT: chép nguyên văn + bảng đối chiếu |
| v0.2 | 2026-10-28 | Andy #2184 dán GPT lượt 2 (đọc `linevue.project.yaml`): `gpt_r2_project_yaml.md` + §2b — mọi dẫn chứng kiểm V0 đúng |
