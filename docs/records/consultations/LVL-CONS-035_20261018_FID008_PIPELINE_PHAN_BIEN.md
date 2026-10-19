# LVL-CONS-035 — Phản biện LVL-FID-008 v0.1 (pipeline một người dùng): Pilot · Grok · GPT → 15 sửa cho v0.2
ID: LVL-CONS-035 | Version: v1.1 | Status: APPROVED | Date: 2026-10-19
Liên quan: [LVL-FID-008](../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v0.1 DRAFT (được hỏi) → v0.2 · SRS-P1-005 / 006 / 007 · ADD-11 · QĐ 62 (Andy #985 "đồng ý")
Nguồn được hỏi: Andy gửi nguyên FID-008 v0.1 cho Pilot · Grok · GPT (không có request riêng); nguyên văn trả lời lưu ở `LVL-CONS-035/` (chép từ `docs/records/Andy_Note/`, sha256 trùng: pilot `21f1ff4e`, grok `759c27d6`, gpt `2481200e`) — không sửa

## 1. Câu hỏi
Andy dán toàn văn FID-008 v0.1 (§1–§7, Q1–Q7) và hỏi mức kết nối các FID, rủi ro, điều kiện duyệt. Không gửi code, không gửi dữ liệu khách.

## 2. Bảng đối chiếu (Claude đối chiếu V0 với code / sổ, từng nguồn)
### 2a. Pilot ([pilot.md](LVL-CONS-035/pilot.md)) — #982
| Ý | Đánh giá | Bằng chứng V0 |
|---|---|---|
| Thiếu bước khám phá lớp trước `init` (LineVue) | **Nhận** — FID-008 v0.1 có cổng "Class Card ≥ approved" nhưng không bước nào tạo Class Card | FID-012 P3, EXP-035 HDBSCAN, FID-016 §3.4 có sẵn, chưa nối |
| Thiếu khái niệm Phenomenon ≠ Class | **Đã có ở FID-016** (`candidate` = "Phenomenon Card"; 3 tầng hiện tượng / chấp nhận / ý kiến) — FID-008 chỉ chưa trỏ | FID-016 dòng 158, 180 |
| Thiếu sự kiện taxonomy (tạo / duyệt / đổi tên / alias / ontology) | **Nhận** — `class_card.py` chỉ hàm kiểm thuần, 0 lần ghi store / StateLog | grep `class_card.py` |
| Thêm trạng thái DISCOVERY / CLASS_CARD_* trước DEFINED vào bảng FID-002 | **Nhận một phần** — ghi **sự kiện** `CLASS_CARD_*` / `ONTOLOGY_*` cùng sổ, không thêm trạng thái lớp (tránh sửa FID-002, tránh lặp vòng đời FID-016) | `store.ALLOWED` |
| Sơ đồ "… → FID-008 → Gold" | Không nhận — FID-008 là cả đường đi, không phải một bước | — |
| (Claude tự phát hiện) cổng `init` đòi `approved` chặn mọi pilot LineVue | **Sửa:** nhận `provisional` cho pilot nội bộ (cờ "taxonomy tạm") | FID-016 dòng 159 |

### 2b. Grok ([grok.md](LVL-CONS-035/grok.md); bảng bị vỡ định dạng khi dán, nội dung đọc được) — #983
| Ý | Đánh giá |
|---|---|
| Q1 phải chốt câu chữ rõ | **Nhận** |
| LineVue giữ `blocked` tới khi có W6 + Class Card + Gold | Đã có §3.2c |
| `status` phải tách "sự kiện thí nghiệm" vs "đã qua cổng pipeline" | **Nhận** (khớp agent #979: EXP-010 KEPT chỉ mức EXP) |
| Chỉ dùng lại dự đoán lưu trên TRAIN | Đã sửa #980 |
| Thử CVAT 3 khung bắt buộc trước lô 20 | **Nhận** — nâng R2 thành tiêu chí |
| Nháp Hydro yếu không chặn pilot | Đã có R1 |
| Bảng trạng thái lớp trong FID | **Nhận** |
| Q7 ghi `record_keep` gắn nguồn "thí nghiệm" | **Nhận** |

### 2c. GPT ([gpt.md](LVL-CONS-035/gpt.md); GPT nói chưa đọc code) — #984
| Ý | Đánh giá | Bằng chứng V0 |
|---|---|---|
| P0 rò Gold qua provenance (đổi tên / copy / cache) | **Phần lớn đã có trong code**, FID chưa viết ra: `check_batch` so hash nội dung + đơn vị; nháp chỉ nhận ảnh trong lô đã kiểm; `gold.freeze` không ghi đè. **Nhận thêm:** `source_run_id` mỗi nháp + test âm P9 | `stage1.py`, `gold.py:184` |
| P0 `keep` trộn train / đánh giá / được dùng làm nháp | **Code đã tách** (`train` → `evaluate_keep` → `record_keep` → `drafts_enabled` theo lớp); **sửa câu chữ** + bảng trạng thái model | `stage2.py` |
| P0 ADD-11 trộn "pipeline nối liền" với "model hiệu quả" | **Nhận — tách ADD-11a / 11b** | SRS §4 |
| P1 idempotency theo hash nội dung + cấu hình + trạng thái trước; recovery; chạy đồng thời | **Nhận** | — |
| P1 chỉ chuyển trạng thái sau khi đầu ra hợp lệ; đứt → `recovery_required` | **Nhận** | — |
| `status` 3 chiều dự án / lớp / model | **Nhận** | — |
| Điểm tin cậy các nguồn khác thang | **Nhận** `score_kind` | — |
| `due` với nhãn bị sửa lại | **Nhận** (ghi rõ; `count_new` hiện chỉ đếm `annotation_id` mới) | `stage2.count_new` |
| CVAT org `linevue` dùng cho Hydro là nhầm | **Không nhận** — `linevue` là org chung của LVL (FID-006, Andy #311 / #312); task thử Hydro 24 / 25 ở đó. Chỉ thêm tiền tố `project_id` vào tên task | FID-006 §5 |
| Gold `gold` không được gọi lại như bước thường | Đã có (`freeze` phiên bản mới) — ghi rõ trong FID | `gold.py:184` |

### 2d. Pilot vòng 2 về v0.2 ([pilot_r2.md](LVL-CONS-035/pilot_r2.md), sha256 `dd55b524`) — #987
Phán quyết: **"Approve để code"**; ghi nhận v0.2 sửa đúng (discover, vòng đời Class Card bằng sự kiện, `origin`, `score_kind`, recovery, P9). 3 note:
| Note | Đánh giá | Bằng chứng V0 |
|---|---|---|
| A. Khoá điều kiện chuyển `candidate → provisional → approved` | **Nhận** — FID-016 / `class_card.check_transition` chỉ kiểm **ai** (thẩm quyền), chưa kiểm **bằng chứng**. Cổng đề xuất: → `provisional`: ảnh dương / âm khó theo PA-015 (3–5 / 1–3) + định nghĩa chữ + người xem (`authority_level`) · → `approved`: `validate_card` đạt đủ `CARD_REQUIRED` (gồm `acceptance_rule`) + từ vựng (alias) + bộ anchors FID-015 + người có thẩm quyền | FID-016 §3.4 dòng 158–160; `class_card.py` `check_transition` |
| B. `phenomenon_id` tách `class_id` | **Đã có phần lớn:** ontology `onto_id` (hiện tượng vật lý) ≠ `class_id` (lớp dự án); tầng 2 chấp nhận tách (Deposit vs Acceptable discoloration = quyết định ở `acceptance`). **Nhận phần thiếu:** `discover` ghi `cluster_id` (hiện tượng ứng viên chưa ánh xạ ontology) vào sự kiện `CLASS_CARD_CREATED` | FID-016 §3.3 `onto_id`, §3.5 |
| C. Ontology registry (một nơi map deposit / residue / contamination) | **Đã thiết kế** ở FID-016 (`configs/ontology/<ngành>_vX.yaml`, từ vựng `exact_synonym` / `related_term`…) — **chưa tạo tệp** (V0: không có `configs/ontology/`). FID-008 trỏ tới; `ONTOLOGY_UPDATED` ghi hash tệp đó | FID-016 header "Làm ở"; `VOCAB_RELATIONS` |

### 2e. Grok vòng 2 về v0.2 ([grok_r2.md](LVL-CONS-035/grok_r2.md), sha256 `df703aa7`; bảng vỡ định dạng khi dán) — #988
Phán quyết: **"sẵn sàng cao — duyệt để code sau khi Andy chốt Q8"**; không thấy mâu thuẫn logic với FID-002 / 006 / 007 / 016; v0.2 hấp thụ đủ 9 điểm vòng 1.
| Ý | Đánh giá |
|---|---|
| Q8: cho `expert_import` 6 lớp, ghi **`origin = expert_import`** (giá trị thứ 3, không gọi là người sửa nháp); ADD-11b báo tách "Stage 1 thật = chỉ welded" vs "Stage 2 7 lớp = mixed (1 pipeline + 6 expert_import)"; không cho → chỉ train welded, ô 16 vô nghĩa | **Nhận** — trùng khuyến nghị Claude; thêm `expert_import` vào tập `origin` §3.2 |
| Nhãn giao khách chỉ từ Class Card `approved` — giữ cứng bằng test (P11) | **Nhận** — thêm vào P11 |
| Pred lưu 20 DEV, gold đọc nhiều lần, W6 blocked | Đã có — không đổi |

### 2f. GPT vòng 2 về v0.2 ([gpt_r2.md](LVL-CONS-035/gpt_r2.md), sha256 `3feedfb3`; GPT nói chưa có code / CONS-035) — #989
Phán quyết: **"chấp thuận kiến trúc có điều kiện; chưa duyệt triển khai nguyên trạng"** — khoá 3 việc: Q8 · INSUFFICIENT theo lớp + không gọi gold đã tiếp xúc là test độc lập · test P8 / P9 / P10.
| Ý | Đánh giá | Bằng chứng V0 |
|---|---|---|
| P0 Q8 chưa khoá | Đúng — chờ Andy (trùng Grok r2) | — |
| P0 ô 16 phải trả INSUFFICIENT / INCONCLUSIVE theo lớp, không ép KEPT / REJECTED; báo mức tiếp xúc gold | **Đã có trong code**: `evaluate_keep` gán `INSUFFICIENT_CLASS_EVIDENCE` khi < 5 nhóm (`MIN_GROUPS`), outcome có INCONCLUSIVE; `keep_o16.json` EXP-010 có 6 / 7 lớp INSUFFICIENT; R2 FID-008 báo tiếp xúc gold → **ghi rõ trong FID §3.8** | `stage2.py` `MIN_GROUPS`, `evaluate_keep` |
| P0 P9: kiểm quan hệ dự đoán ↔ ảnh nguồn, không chỉ hash ảnh hiện tại | **Nhận** — `prepare_drafts` hiện chỉ kiểm `image_id ∈ lô`; thêm: mỗi nháp mang `image_sha256` của ảnh nguồn lúc suy luận (từ header / bản ghi lượt chạy), phải trùng hash trong manifest lô; khác → chặn. Crop / biến đổi: Hydro không đi qua crop; LineVue (c) ghi `crop_of` + hash ảnh gốc | `stage1.prepare_drafts` |
| P1 CVAT org `linevue` cứng | **Nhận phần:** org vẫn là org chung LVL (FID-006, Andy #311) — đúng; thêm: org / tên project CVAT đọc từ cấu hình dự án, tên task tiền tố `project_id`, nhãn task chỉ lớp của dự án; test chéo Hydro ≠ LineVue | FID-006 §5 |
| P1 P10 3 khung chỉ là smoke test; thêm hình học biên ảnh, nhiều đối tượng / ảnh, sửa / xoá | **Nhận phần:** T4 (`cvat_roundtrip.py`) đã đạt box / OBB 30° / polygon / point / mask có lỗ 100 %; `test_lvl_stage1` đã có mask rỗng bị chặn + sửa / thêm / xoá. Thêm test: box / mask chạm mép ảnh, nhiều đối tượng cùng ảnh | `projects/_cvat_test/cvat_roundtrip_*.json`; `tests/test_lvl_stage1.py` |
| P1 phục hồi: đầu ra có mà sự kiện chưa ghi → kiểm toàn vẹn với manifest / khoá lần chạy, không tự coi là xong; CVAT tạo task xong nhưng client timeout | **Nhận** — P8 thêm: đầu ra hỏng / thiếu · chạy lại sau phục hồi · `push` tìm task trùng tên + khoá lần chạy trước khi tạo mới | — |
| welded 0,79 chỉ là số thí nghiệm, không phải chất lượng triển khai | Đúng — FID ghi "chọn để đo luồng Stage 1", không tuyên bố chất lượng | EXP-011 §5 |

## 3. Kết luận (tổng hợp + quyết định)
Ba nguồn **đồng thuận**: kiến trúc điều phối đúng; phải chốt Q1; `status` là phần giá trị nhất nhưng cần rõ hơn; LineVue giữ `blocked`. Không nguồn nào đề nghị viết lại.

**15 sửa cho FID-008 v0.2 (Andy #985 "đồng ý" — QĐ 62):**
| # | Sửa | Nguồn |
|---|---|---|
| 1 | Bước `discover` (LineVue) trước `init` | Pilot |
| 2 | Cổng `init` nhận `provisional` cho pilot nội bộ | Claude |
| 3 | Sự kiện `CLASS_CARD_*` / `ONTOLOGY_*` vào sổ | Pilot |
| 4 | `status` hiện vòng đời Class Card | Pilot |
| 5 | `status` tách sự kiện thí nghiệm / pipeline | Grok |
| 6 | Bảng trạng thái lớp trong FID | Grok |
| 7 | Tiêu chí thử CVAT 3 khung trước lô | Grok |
| 8 | Q7: nhập EXP-010 như kết quả lịch sử, nguồn "thí nghiệm" | Grok · GPT |
| 9 | Q1 một câu rõ | cả 3 |
| 10 | Tách ADD-11a / 11b | GPT |
| 11 | Idempotency theo hash + `recovery_required` + test đứt / đồng thời / pull lặp | GPT |
| 12 | Bảng trạng thái model (artifact / đánh giá / quyết định / bật nháp theo lớp) | GPT |
| 13 | `source_run_id` + `score_kind` trong nháp | GPT |
| 14 | `due` tính nhãn sửa lại (revision) | GPT |
| 15 | P9 test âm rò Gold (đổi tên, copy, dự đoán lưu trên gold) | GPT |

Q1: Andy không nêu riêng → áp **khuyến nghị A** (pilot Stage 1 `welded_strand` + Stage 2 cả 7 lớp, ô 16 gộp); Andy đổi được khi duyệt v0.2.

## 4. Không nhận
| Ý | Nguồn | Vì sao |
|---|---|---|
| Thêm trạng thái DISCOVERY / CLASS_CARD_DRAFT / CLASS_CARD_APPROVED vào bảng trạng thái lớp trước DEFINED | Pilot | Phải sửa FID-002 và lặp vòng đời FID-016 đã có → thay bằng **sự kiện** `CLASS_CARD_*` cùng sổ (sửa #3) |
| Sơ đồ "Discovery → Class Card → FID-008 → Gold …" | Pilot | FID-008 là cả đường đi, không phải một bước |
| CVAT org `linevue` dùng cho pilot Hydro là cấu hình nhầm | GPT | `linevue` là org chung của LVL (FID-006 §5, Andy #311 / #312; task thử Hydro 24 / 25 ở đó) — chỉ thêm tiền tố `project_id` vào tên task |
| Điểm "Kiến trúc 8.5 / 10" | Pilot | Ý kiến, không có tiêu chí — không dùng |

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-19 | Vòng 2 về FID-008 v0.2: §2d Pilot r2 (approve + 3 note) · §2e Grok r2 (duyệt sau Q8 + 2 ý) · §2f GPT r2 (chấp thuận kiến trúc có điều kiện + 4 ý) → FID-008 v0.3 (Andy #990) |
| v1.0 | 2026-10-18 | Bản đầu + APPROVED cùng lúc — đánh giá 3 nguồn (#982–#984), Andy #985 "đồng ý" 15 sửa (QĐ 62) |
