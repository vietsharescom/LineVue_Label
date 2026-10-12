# LVL-FID-002 — Dự án + lớp: khai lớp, trạng thái từng lớp, cô lập dữ liệu giữa dự án
ID: LVL-FID-002 | Version: v1.1 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-CS-001, SRS-CS-011, SRS-CS-012 (SL1-1, SL1-a) · liên quan SRS-CS-002 (gold), SRS-CS-009, SRS-CS-010 (YES / NO), SRS-ST1-005 (SL2-1e), SRS-P1-005 (SL3-3 một người dùng) · D-04
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/project.py` (một validator duy nhất, mở rộng từ FID-001) + `src/lvl/store.py` (mới) + `projects/<project_id>/` (ngoài git) | Cross-check: LVL-CONS-004 (Grok), 005 (Pilot), 006 (GPT)

## 1. Mục tiêu
Cho người dùng **khai một dự án và các lớp của nó** như slide 1 ô 1 (*"Define class — Type, anchors, prompts"*). Mỗi lớp đi qua cold start **riêng** và **vào vòng gán nhãn ở thời điểm khác nhau** (*"Runs once per class, per project … Classes join the loop at different times"*). Dữ liệu của một dự án **không bao giờ lẫn sang dự án khác** (*"Client data is never pooled, so every project starts here"*). FID này là **nền** cho FID-003…008: định danh dự án và lớp, vòng đời lớp, ranh giới dữ liệu.

## 2. Phạm vi
**Làm:**
- Khai báo `project.yaml`.
- **Định danh ổn định** cho dự án và lớp, có phiên bản định nghĩa lớp.
- **Sổ sự kiện** trạng thái từng lớp, kèm bảng chuyển trạng thái cho phép.
- **Một lớp truy cập dữ liệu duy nhất** `ProjectStore`.
- **Một validator duy nhất**: `project.validate` của FID-001 được mở rộng, không viết bản thứ hai.

**Không làm (FID khác quyết, FID-002 chỉ kiểm bằng chứng của nó hợp lệ, đúng lớp, đúng phiên bản):**
- Gold sẵn sàng → FID-003.
- Nháp VLM → FID-001.
- Nháp SAM 3 → FID-004.
- Chấm → FID-005.
- Ngưỡng "đủ nhãn" → FID-006 / CT-009.
- Phiên bản model → FID-007.
- Nhiều người dùng / phân quyền: Phase 1 là *"single-user pipeline"* (SL3-3).
- Ví dụ "thế giới LineVue": LineVue là dữ liệu gì còn là OPN-01 (LVL-CONS-005).

## 3. Cách làm
### 3.1 Khai báo (SL1-1)
```yaml
schema_version: 1
project_id: <mã>                       # ổn định, [a-z0-9_-], dùng làm tên thư mục; 1 dự án = 1 khách / 1 bộ dữ liệu (SL1-a)
created_by: <tên người>                # tuỳ chọn (truy vết)
independence_unit: <tên trường>        # trường trong metadata từng ảnh; khai thì PHẢI có (thiếu → lỗi). Không khai → lùi về group
                                       # (video / lượt chụp) theo D-04; mọi tệp chấm / báo cáo đóng dấu "đơn vị lùi — số tạm" + cảnh báo (quyết định 19)
classes:
  - class_id: <mã>                     # ổn định trong dự án, [a-z0-9_-], dùng làm khoá + đường dẫn; KHÔNG dùng tên hiển thị làm khoá
    name: <tên hiển thị>               # đổi được, có dấu / khoảng trắng
    definition_version: 1              # tăng khi đổi trường ảnh hưởng nghĩa lớp: type, prompts, anchors
    description: <một câu>             # tuỳ chọn
    type: box                          # box | point — CẢ HAI BẮT BUỘC (Andy #268 / #273, slide 1 ô 3 "Boxes or points"); point đang thử EXP-004
    prompts: ["<câu mô tả>"]           # Phase 1 CHỈ dùng prompts[0]; câu sau bị bỏ qua + cảnh báo. Thử câu khác chỉ trên dev, KHÔNG trên gold
    anchors: []                        # chỉ khai, chưa ảnh hưởng kết quả (OPN-09)
```
Thời điểm thêm lớp **do hệ thống ghi** (sự kiện DEFINED), không nhập tay.

### 3.2 Trạng thái từng lớp — theo `(class_id, definition_version)`
| Từ | Đến | Điều kiện (kiểm được bằng tệp) | Bằng chứng ghi kèm |
|---|---|---|---|
| — | DEFINED | Khai báo hợp lệ (validator) | hash cấu hình lớp |
| DEFINED | GOLD_READY | **FID-003 xác nhận** gold của lớp hợp lệ và sẵn sàng. FID-002 không tự đặt số ảnh (OPN-05) | hash danh sách gold + nhãn |
| GOLD_READY | DRAFTED | Có tệp nháp của **đúng** dự án / lớp / phiên bản định nghĩa / danh sách ảnh (FID-001, FID-004) | hash tệp nháp |
| DRAFTED | SCORED | Có tệp chấm FID-005 trỏ đúng nháp + đúng gold (hash khớp) | hash tệp chấm |
| SCORED | STAGE1_WITH_DRAFTS | Quyết định **YES** của người: tên + lý do + `basis` (số / ngưỡng họ dựa vào) | tệp quyết định |
| SCORED | STAGE1_FROM_SCRATCH | Quyết định **NO** của người: tên + lý do + `basis` | tệp quyết định |
| STAGE1_* | ENOUGH_LABELS | Người quyết *"Enough labels to train?"* (SL2-1e), ngưỡng OPN-02 / CT-009, FID-006 cung cấp số | tệp quyết định |
| ENOUGH_LABELS | STAGE2 | FID-007 xác nhận bắt đầu Stage 2 | mã lượt train |
| bất kỳ | FROZEN | Người đóng băng (không xoá ở Phase 1) | lý do |
| (dự án) | UNIT_FALLBACK_ACCEPTED | Dự án **không khai** đơn vị độc lập → Andy xác nhận **một lần** "chấp nhận đơn vị lùi" + lý do (quyết định 19). **Thiếu sự kiện này thì mọi chuyển YES / NO, ENOUGH_LABELS, STAGE2 dựa trên số "đơn vị lùi" bị từ chối** | tên + lý do |

- **Mọi chuyển khác bị từ chối** (ví dụ DEFINED → SCORED, SCORED → STAGE2).
- STAGE2 **không lùi**: retrain không tốt hơn trên gold thì giữ model cũ (*"Kept if better"*, SL2-2e; FID-007).
- **Đổi định nghĩa lớp** (type / prompts / anchors) = `definition_version` + 1. Phiên bản mới bắt đầu lại từ DEFINED (cold start lại, đúng *"once per class"*). Bằng chứng của phiên bản cũ **giữ nguyên, không được dùng** cho phiên bản mới. Đổi tên hiển thị không đổi định danh.
- **Lưu trữ** `projects/<project_id>/state/events.jsonl`:
  - Ghi **nối tiếp**. Mỗi dòng có thời điểm, `class_id`, `definition_version`, từ → đến, người, lý do, `basis`, đường dẫn + sha256 bằng chứng, `schema_version`, và hash của dòng trước (chuỗi hash, nên sửa tay bị phát hiện).
  - Trạng thái hiện tại = đọc lại toàn bộ sổ. Có thể có tệp đệm `current.json`, nhưng **sổ là nguồn**.
  - **Ghi nguyên tử**: ghi tệp tạm rồi đổi tên. **Khoá tệp** chống 2 tiến trình cùng ghi (có lượt GPU chạy nền).
  - Sổ hỏng hoặc chuỗi hash gãy → **dừng, báo lỗi**, không tự về mặc định.
- **Ai chuyển:** Phase 1 có một người dùng (SL3-3), tên người được ghi trong sự kiện.

### 3.3 Cô lập dữ liệu (SRS-CS-012)
- **Một lớp truy cập duy nhất** `ProjectStore(project_id)`. Mọi đọc / ghi ảnh, nhãn, gold, dự đoán, tệp chấm, model / checkpoint, **cache, log, báo cáo xuất**, và sổ trạng thái đều đi qua đây. Code khác không nhận đường dẫn thô.
- Kiểm `Path(p).resolve().is_relative_to(project_root.resolve())`. Cách này bắt được `..`, đường dẫn tuyệt đối, ổ khác, symlink, **junction** và **đường dẫn UNC** trỏ ra ngoài.
- Thư mục: `projects/<project_id>/{data, gold, preds, scores, models, cache, logs, reports, state}`, ngoài git, mỗi bộ dữ liệu có thẻ LVL-DS.
- Mọi tệp kết quả ghi `project_id` + `class_id` + `definition_version`. Đọc tệp có mã dự án khác → lỗi.
- **Giới hạn:** không phát hiện được hardlink bằng đường dẫn. Bù lại, mọi ghi đi qua `ProjectStore` (LVL-CONS-004).

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T1 | Khai báo | Các ca FID-001 (trùng tên / mã lớp không phân biệt hoa thường, prompt rỗng / toàn khoảng trắng, dev ∩ gold) + `project_id` / `class_id` sai mẫu, `type` ngoài danh sách, thiếu `schema_version`, `schema_version` không hỗ trợ, `independence_unit` khai mà không có trong metadata → lỗi; không khai → cảnh báo "lùi về group"; `prompts` > 1 → cảnh báo |
| T2 | Bảng chuyển | Mọi chuyển hợp lệ đi qua được; mọi chuyển ngoài bảng → lỗi; thiếu bằng chứng / sai lớp / sai phiên bản / thiếu người hoặc lý do ở YES / NO / ENOUGH_LABELS → lỗi; STAGE2 không lùi |
| T3 | Lớp vào lúc khác nhau | Thêm lớp N+1 khi N lớp ở STAGE2 → định danh, cấu hình, sổ sự kiện và tệp bằng chứng của N lớp cũ không đổi (so hash) |
| T4 | Cô lập | `..`, tuyệt đối, ổ khác, UNC, symlink / junction ra ngoài (khi môi trường cho phép) → lỗi; dự án B không đọc được nháp, gold, model, cache của A (dữ liệu đánh dấu riêng); cấu hình B trỏ gold của A → lỗi; không còn `open(` trực tiếp trên dữ liệu dự án ngoài `store.py` |
| T5 | Tổng quát | 1 và 5 lớp; tên hiển thị có dấu, khoảng trắng, Unicode; cùng code |
| T6 | Toàn vẹn trạng thái | Sổ hỏng → dừng (không về mặc định); sửa tay 1 dòng → chuỗi hash gãy, phát hiện; lỗi giữa chừng → sổ cũ nguyên vẹn; 2 tiến trình cùng ghi → một bên chờ / lỗi, không mất sự kiện; gọi lại cùng thao tác → không sinh chuyển mâu thuẫn |
| T8 | Đơn vị lùi (quyết định 19) | Dự án không khai đơn vị: tệp chấm có cờ `unit_fallback: true`; chuyển YES / NO / ENOUGH_LABELS / STAGE2 khi chưa có `UNIT_FALLBACK_ACCEPTED` → lỗi; có rồi → qua |
| T7 | Phiên bản định nghĩa | Đổi tên hiển thị → giữ `class_id`; đổi prompt → `definition_version` + 1, trạng thái phiên bản mới = DEFINED; tệp chấm của phiên bản cũ bị từ chối khi chuyển trạng thái phiên bản mới |

## 5. Test / phép đo
`tests/test_lvl_project.py` (T1, T5, T7) + `tests/test_lvl_store.py` (T2, T3, T4, T6) trên dự án giả trong thư mục tạm. Không cần GPU.

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | "Type, anchors, prompts" nghĩa là gì (OPN-09) | **type = box / point: bắt buộc cả hai** (Andy #268 / #273, không chờ OPN-09); anchors + câu mô tả vẫn theo giả định, sửa khi James trả lời |
| Q2 | Khi định nghĩa lớp thay đổi | **Giữ `class_id`, tăng `definition_version`, cold start lại cho phiên bản mới, giữ bằng chứng cũ** (GPT, LVL-CONS-006; thay đề xuất cũ "tên mới = lớp mới") |
| Q3 | Thiếu đơn vị độc lập | ✅ **Andy chốt (quyết định 19):** vẫn chấm theo D-04, đóng dấu "số tạm"; dùng để **quyết** thì Andy xác nhận một lần cho dự án |
| Q4 | Xoá lớp | Phase 1: chỉ FROZEN |
| R1 | Hardlink | Chỉ ghi qua `ProjectStore` |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản nháp — quyết định 18 (Gantt việc 1); Jira LVL-35 |
| v0.2 | 2026-10-11 | LVL-CONS-004 (Grok): ENOUGH_LABELS, STAGE2 không lùi, sổ sự kiện + chuỗi hash, ProjectStore, schema_version |
| v0.3 | 2026-10-11 | LVL-CONS-005 (Pilot): `basis`, kiểm `independence_unit` + log lùi, ví dụ trung tính |
| v0.4 | 2026-10-11 | LVL-CONS-006 (GPT): **`class_id` + `definition_version`**, bảng chuyển trạng thái cho phép (điều kiện DRAFTED, GOLD_READY do FID-003 xác nhận), ghi nguyên tử + khoá + sổ hỏng thì dừng, junction / UNC / cache / log trong phạm vi cô lập, chỉ `prompts[0]`, bỏ `added` nhập tay, một validator; T6 toàn vẹn, T7 phiên bản — Andy #80 |
| v0.5 | 2026-10-11 | Quyết định 19 (Andy #81: "vậy làm theo claude"): đơn vị lùi = số tạm; sự kiện dự án UNIT_FALLBACK_ACCEPTED bắt buộc trước khi dùng số tạm để quyết; T8 |
| v1.0 | 2026-10-11 | **APPROVED** — Andy: "FID-002 đã xong rồi" → chọn "Duyệt v1.0" (#87). Nội dung như v0.5; khuyến nghị §6 nhận theo bản duyệt: Q1 giữ giả định box / point (OPN-09); Q2 giữ `class_id` + tăng `definition_version`, cold start lại; Q3 quyết định 19 (đơn vị lùi = số tạm, Andy xác nhận trước khi quyết); Q4 Phase 1 chỉ FROZEN, không xoá |
| v1.1 | 2026-10-12 | Andy #273 "bắt buộc phải thử point và đang thử" (+ #268): `type` box / point **bắt buộc cả hai**, bỏ chữ "giả định tạm OPN-09" cho type; point đang thử ở LVL-EXP-004. anchors vẫn chờ OPN-09 |
