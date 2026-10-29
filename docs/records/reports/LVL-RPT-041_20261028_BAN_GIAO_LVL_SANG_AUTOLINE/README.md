# LVL-RPT-041 — Bàn giao LineVue_Label → AutoLine: trạng thái đóng băng, quyết định hiệu lực, luật, việc tiếp
ID: LVL-RPT-041 | Version: v0.1 | Status: DRAFT | Date: 2026-10-28
Truy vết: SRS-P1-005 / 006 / 007 (pipeline một người dùng — làm tiếp ở AutoLine) · SRS-CS-012 (không gộp dữ liệu khách) · QĐ 170 sửa lần 3 · QĐ 171 · [LVL-RPT-040 v0.8](../LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI/README.md) (kế hoạch đã duyệt) · [LVL-RPT-039](../LVL-RPT-039_20261028_RA_SOAT_TRON_LAN_V15_LINEVUE_HYDRO/README.md) · [LVL-CONS-052](../../consultations/LVL-CONS-052_20261028_KIEM_PHUONG_AN_MIGRATE_AUTOLINE.md) · [LVL-CONS-053](../../consultations/LVL-CONS-053_20261028_KIEM_RA_SOAT_TRON_LAN_RPT039.md)
Yêu cầu: Andy #2216 "viết báo cáo chuyển giao. tôi khởi đông terminal mới và làm việc từ vscode mới `D:\AutoLine`" · chọn "Nốt A0 ở LVL rồi mới sang"
Owner: Andy Phan | Author: Claude | Đọc cho: **phiên Claude mới ở `D:\AutoLine`** + Andy

## 1. Tóm tắt (đọc trước)
- **LVL (`D:\LineVue_Label`) ĐÃ ĐÓNG BĂNG** từ 2026-10-28 23:43. Không làm việc mới ở LVL; chỉ đọc / tra cứu. Mở lại = QĐ mới của Andy.
- **Dự án làm tiếp = AutoLine ở `D:\AutoLine`** (hiện **rỗng** — hook LVL chặn ghi ra ngoài nên không đặt tệp mở đầu; phiên mới đọc thẳng báo cáo này). Kế hoạch đã duyệt: **LVL-RPT-040 v0.8 §5**, GĐ A0–A7.
- **A0 XONG** (cổng cứng đã mở): (a) kiểm kê dataset · (b) commit · (c) manifest đóng băng (§3). **Việc tiếp: A1** — dựng repo rỗng + khung ISO ở `D:\AutoLine`.
- **Hai điều phải nhớ nhất:** (1) **không ghi gì vào `D:\LineVue_Label` và `D:\Auto_Label`** (chỉ đọc) · (2) **gộp dữ liệu để train đang TẠM DỪNG** (licence Hydro chưa có văn bản + câu slide "không gộp dữ liệu khách").

Mức chắc chắn: **V0** đo / đếm trên tệp · **V1** nguồn gốc · **V3** suy luận.

## 2. Trạng thái git và máy (V0, 2026-10-28)
| Mục | Giá trị |
|---|---|
| Repo LVL | `D:\LineVue_Label`, nhánh `master`, GitHub `vietsharescom/LineVue_Label` |
| Tag mốc v1.5 | `lvl-v1.5-final` = `3c4bd57` |
| Commit sau mốc | `bd6f73e` (hồ sơ QĐ 170 / RPT-038–040 / CONS-052–053) · `ef5f628` (dọn ổ đĩa) · + commit bàn giao này |
| Test LVL | **624 passed + 2 skipped** (2 test đọc Hydro bỏ qua vì Hydro đã xoá khỏi LVL — đúng dự kiến) |
| Ngoài git có chủ đích | `docs/records/Andy_Note/*` · 13 Word sửa ngoài · `RPT-019/bao_cao_tong_cu/` · PDF RPT-025 · 2 png `REF-004/figs/drones-*` |
| Ổ đĩa | C trống 45 GB · D trống 103 GB |
| `D:\AutoLine` | đã có (Andy tạo 21:37), **rỗng** |

## 3. Bằng chứng đóng băng LVL (A0 c — V0)
| Mục | Giá trị |
|---|---|
| Thời điểm | 2026-10-28T23:43:03-0400 |
| Tệp manifest | [manifest_dong_bang_lvl_20261028.json](manifest_dong_bang_lvl_20261028.json) (sha256 + byte từng tệp) |
| Vùng | `data/raw/LineVue data` 2.241 tệp / 1,05 GB · `data/clean` 9.248 tệp / 3,12 GB · `projects/linevue` 449 tệp / 0,51 GB · `runs/LVL-EXP-056/chinh_thuc/models/R0-full/last.ckpt` · `…/R1-tile/last.ckpt` (baseline A) |
| Tổng | **11.940 tệp** · sha256 tổng **`b83a6d9090184bcc2fb77487bd111208624895aabc3f055c1c1207e17bc3f9b3`** (sha256 của các dòng `<đường dẫn> <sha256>` sắp xếp, nối `\n`) |
| Không trong manifest | `runs/` còn lại (70 GB, kết quả thí nghiệm cũ) · `projects/hydro_sim/` (64 GB, dự án mô phỏng đóng) · `models/` (model nền) — không dùng làm đầu vào AutoLine |
| Cách kiểm lại | tính lại sha256 từng tệp trong các vùng trên → so với manifest; lệch → **dừng, báo Andy** |

## 4. Dữ liệu — ở đâu, dùng thế nào (V0)
| Bộ | Nơi còn trên máy | Ghi chú cho AutoLine (GĐ 2) |
|---|---|---|
| **LineVue** (DS-002, khách) | `D:\LineVue_Label\data\raw\LineVue data\` (2.241 ảnh) | nhập vào kho AutoLine; quyền: **QĐ 36 áp cho AutoLine (QĐ 171)** |
| **Hydro CableInspect-AD** (DS-001) | **chỉ** `D:\Auto_Label\data\raw\CableInspect-AD\` (4.798 ảnh, 12,4 GB) | chuẩn nhãn (QĐ 166); **licence CC BY-NC-SA** — văn bản giấy phép Kinectrics chưa có (QĐ 161) → model train trên Hydro = `allowed_for_client: false` tới khi có |
| DS-005 transmission-line (james-hif1g) | **chỉ** `D:\Auto_Label\data\raw\transmission-line.v3i.coco\` | vẽ lại theo chuẩn; CC BY 4.0 |
| DS-006 high-voltage-transmission-lines | **chỉ** `D:\Auto_Label\data\raw\high-voltage-transmission-lines.v1i.coco\` | nhãn cấp ảnh → vẽ lại; CC BY 4.0 |
| DS-003 RF100 · DS-004 cable-damage-algo | **không còn trên máy** — tải lại Roboflow (workspace `van-an-phan`) | so với bản ghi lúc chép: `LVL-RPT-040_…/bang_chung_xoa_data_raw/*_sha256_luc_chep.json` (sha256 zip + nhãn, tên + cỡ từng tệp; **không** có sha256 từng ảnh) |
| Andytest | `C:\Users\PC\Downloads\NewData\Andytest\` — 43 ảnh, không nhãn | ứng viên **corrosion** Andy chọn từ DS-003 (6) / DS-004 (37); 0 trùng LineVue |
| DS-007 MPCD drone | không tìm thấy | tạm bỏ |
| Model SAM 3 | **chỉ** `D:\Auto_Label\models\sam3\` | LVL trỏ tới ở 7 chỗ; AutoLine quyết nguồn ở A5 |
| Bảng chia Hydro | `D:\Auto_Label\docs\records\exp_data\CAL-FID-102-shared-split\hydro_split_seed0.csv` | tham khảo; AutoLine làm split mới sau EXP-063 |

**`D:\Auto_Label` — CẤM XOÁ / CẤM GHI** (bản duy nhất của Hydro, DS-005, DS-006, model SAM 3).

## 5. Quyết định còn hiệu lực mang sang AutoLine
| QĐ | Nội dung ngắn | Nguồn |
|---|---|---|
| 161 | Hydro dùng làm dữ liệu huấn luyện (Kinectrics có giấy phép — **chưa có văn bản**) | PROJECT_STATUS §QUYẾT ĐỊNH |
| 162 | Model phải phát hiện trên mọi loại / đường kính dây; Hydro làm nền + kết hợp LineVue | 〃 |
| 163 | Gom dataset ngoài "cần dùng" (DS-003…007) — nay xem §4 | 〃 |
| 164 | Bộ lớp chuẩn = **7 lớp Hydro + `other`**; còn **2 điểm treo**: tên `deposit` hay `overheating` · `other` có tính chỉ số chính không | 〃 |
| 165 | Đồng bộ dataset ngoài theo chuẩn hoá S1–S5 (RPT-036) | 〃 |
| 166 | **Chuẩn nhãn = chuyên gia Hydro-Québec**, không sửa nhãn Hydro; bất đồng ghi sổ | 〃 |
| 167 | Train theo lớp, không tách mức | 〃 |
| 168 | Nhãn LineVue v1.5 **chấm lại theo Hydro** trước khi ghép | 〃 |
| 169 | Thử **thu gọn khung video** (EXP-063 DRAFT) trước khi chấm lại | 〃 |
| 170 (sửa lần 3) | **AutoLine = dự án mới `D:\AutoLine`** theo RPT-040: chép code chọn lọc theo giai đoạn · namespace `autoline` · kho dữ liệu riêng (nhập) · khung ISO mang sang, nội dung viết mới · LVL đóng băng có bằng chứng · `project_id = autoline` · gộp train tạm dừng | [nguồn](../../source/20261028_andy_qd170_v3_autoline_lam_moi.md) |
| 171 | **QĐ 36 (toàn quyền dữ liệu LineVue) áp cho AutoLine**; không giải quyết licence Hydro / SL1-a | 〃 |

QĐ 158 / 160 **hết hiệu lực** (bị QĐ 164 thay). Nguyên văn mọi QĐ: `D:\LineVue_Label\PROJECT_STATUS.md` mục QUYẾT ĐỊNH + `docs/records/source/`.

## 6. Luật cho phiên AutoLine (tới khi A1 dựng xong CLAUDE.md + hook riêng)
1. **Chỉ ghi trong `D:\AutoLine`.** `D:\LineVue_Label` và `D:\Auto_Label` **chỉ đọc** (QĐ 170 câu 6).
2. **Hỏi Andy trước:** commit · push · xoá / di chuyển tệp · gửi ra ngoài · tải > 1 GB · tiêu tiền · licence · đổi quyết định.
3. **Không claim khi chưa có bằng chứng** — ghi mức V0–V3; không bịa đường dẫn / lệnh / số.
4. **Mọi yêu cầu chỉ dựa vào `source/`** (3 slide James 09/10 + lời Andy nguyên văn); `D:\Auto_Label` không phải nguồn yêu cầu.
5. **Gộp dữ liệu để train: TẠM DỪNG** tới khi có SRS D-13 (giải thích slide SL1-a *"Client data is never pooled"*) + văn bản giấy phép Hydro. **Quyền đọc ≠ quyền train.**
6. **Chép code chọn lọc theo giai đoạn** — mỗi đợt: danh sách kiểm 5 mục (import đủ · grep `linevue` / `projects/linevue` / `LineVue_v1` / `mold` / `parents[2]` / `lvl` = 0 · mặc định đúng · test xanh · COPY_MANIFEST + sổ kế thừa).
7. **Không chép:** `configs/projects/*.yaml` của LVL làm cấu hình chạy · gold / split / nhãn v1.5 làm đáp án · script ghi cứng `projects/linevue` · QĐ / EXP / RPT cũ (chỉ trỏ link `LVL-…@lvl-v1.5-final`).
8. **Checkpoint:** mỗi lần train chỉ giữ checkpoint cuối + được chọn; ổ D < 50 GB trống → báo Andy.
9. Mỗi việc Andy giao → ghi hàng đợi trước khi làm (A1 tạo PROJECT_STATUS AutoLine **trước tiên** để có hàng đợi).

## 7. Việc tiếp (kế hoạch RPT-040 v0.8 §5)
| Mã | Việc | Ai | Trạng thái |
|---|---|---|---|
| A0 | Khoá LVL có bằng chứng | Claude | ✅ XONG |
| **A1** | **Repo `D:\AutoLine` + `git init` + khung ISO**: CLAUDE.md mới · AIMS rút gọn tiền tố `ALN-` · SRS viết mới từ `source/` (ghi sẵn 2 câu mở: SL1-a / licence Hydro) · kiến trúc ngắn · `hook_guard` chặn ghi `D:\LineVue_Label` + `D:\Auto_Label` · `session_digest` · `check_docs` · `progress` (kế hoạch rỗng) · lệnh `start` / `note` / `end` · 5 mẫu hồ sơ có trường **Dự án** · `source/` (3 slide + lời Andy còn hiệu lực + COPY_MANIFEST sha256) · `pyproject.toml` · **sổ kết quả được kế thừa** · sổ QĐ bắt đầu QĐ 1 (QĐ 161–171 mang theo ghi số gốc) | Claude | **TIẾP** — cổng: check_docs + test công cụ xanh |
| A2 | Kiểm kê + quyền + nhập kho dữ liệu (§4) | Claude, Andy duyệt từng nguồn | sau A1 |
| A3 | Chép code: 3a `geometry masks score data manifest prep fuse provenance monitor` → 3b `project store gold split split_audit score_mask decide` | Claude | sau A2 |
| A4 | Bộ lớp Hydro → `autoline.project.yaml` + bảng đối chiếu cấu hình 3 nhóm | Andy (2 điểm QĐ 164) → Claude | sau A3 |
| A5 | Stage 0 / 1 + nguồn model SAM 3 | Claude | sau A4 |
| A6 | Stage 2 + pipeline + chạy thử thật so với LVL | Claude | sau A5 |
| A7 | GitHub private `vietsharescom/AutoLine` | Andy confirm | sau A6 |
| N1 / N2 | EXP-063 thu gọn khung · chấm lại gold đợt A (39 ảnh) | — | ở AutoLine sau A3–A4 |

Code / công cụ để mang sang nằm ở: `D:\LineVue_Label\src\lvl\` · `tests\` · `scripts\{hook_guard, session_digest, check_docs, progress}.py` · `.claude\settings.json` + `.claude\commands\` · `docs\iso\AIMS_MANUAL.md` · 5 mẫu (`docs/features/FID_TEMPLATE.md`, `docs/records/{consultations,datasets,references}/*_TEMPLATE.md`, `experiments/EXP_TEMPLATE.md`) · `docs\records\source\`.

## 8. Câu hỏi đang mở cho Andy
| # | Câu hỏi | Khi nào cần |
|---|---|---|
| 1 | 2 điểm QĐ 164: tên `deposit` hay `overheating` · `other` có tính chỉ số chính không | trước A4 |
| 2 | Văn bản giấy phép Hydro / Kinectrics (A5 RPT-039) — có bản để lưu `source/`? | trước lượt train đầu |
| 3 | SL1-a "không gộp dữ liệu khách" vs gộp Hydro + LineVue + ngoài — Andy chốt nguyên tắc tạm + hỏi James (K10) | trước train gộp |
| 4 | Nguồn model SAM 3 cho AutoLine: đọc `D:\Auto_Label\models\sam3` hay chép vào `models/` AutoLine | A5 |
| 5 | DS-007 MPCD: còn bản ở đâu? | khi cần dữ liệu drone |
| 6 | Luật "quá nhẹ" deposit / mold (A / B / C) cho chấm lại đợt A | trước N2 |

## 9. Hồ sơ chính để đọc (đường dẫn tuyệt đối)
- Kế hoạch: `D:\LineVue_Label\docs\records\reports\LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI\README.md`
- Rà trộn lẫn (rủi ro đã biết): `D:\LineVue_Label\docs\records\reports\LVL-RPT-039_20261028_RA_SOAT_TRON_LAN_V15_LINEVUE_HYDRO\README.md`
- Dataset + ground truth chuẩn Hydro: `D:\LineVue_Label\docs\records\reports\LVL-RPT-037_20261028_DATASET_GROUND_TRUTH_LINEVUE_NEW_CHUAN_HYDRO\README.md`
- Tư vấn: `D:\LineVue_Label\docs\records\consultations\LVL-CONS-051_…`, `LVL-CONS-052_…`, `LVL-CONS-053_…`
- Thẻ dataset: `D:\LineVue_Label\docs\records\datasets\LVL-DS-001…007_*.md`
- EXP-063 (thu gọn khung, DRAFT): `D:\LineVue_Label\experiments\LVL-EXP-063_20261028_THU_GON_KHUNG_VIDEO\README.md`
- Trạng thái + QĐ + CA: `D:\LineVue_Label\PROJECT_STATUS.md`

## 10. Bài học mang theo (CA gần nhất)
- **CA-074:** dọn dữ liệu trước khi nhập sang AutoLine → DS-003 / 004 mất khỏi máy. Trước khi xoá dữ liệu mà kế hoạch đã duyệt còn cần: đề xuất "chuyển / nhập trước, xoá sau" làm lựa chọn đầu.
- **Test xanh ≠ dữ liệu an toàn** (CONS-053): luôn kèm manifest sha256.
- **CA-067:** không ước ngày; ước công thì ghi V3.
- Môi trường: Git Bash nuốt `\` trong path Windows → dùng PowerShell hoặc script; `PYTHONIOENCODING=utf-8` khi in tiếng Việt (không dùng `python -I` khi cần biến này); commit message nhiều dòng ghi bằng tệp UTF-8 không BOM rồi `git commit -F`.

## Lịch sử phiên bản
| Phiên bản | Ngày | Nội dung |
|---|---|---|
| v0.1 | 2026-10-28 | Bản đầu (Andy #2216) — A0 xong, bàn giao sang `D:\AutoLine` |
