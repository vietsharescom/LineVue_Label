# LVL-FID-003 — Gold set + CVAT: người gán gold, kiểm, đóng băng, xác nhận GOLD_READY (slide 1 ô 2)
ID: LVL-FID-003 | Version: v2.3 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-CS-002, SRS-CS-003, SRS-CS-004 (SL1-2 *"Build gold set — People label a small set; it is never trained on"*, SL1-b) · CVAT (SL1-N, SL2-1d) · OPN-05 (cỡ gold) · OPN-06 (đơn vị độc lập) · ADD-05 (tách gold) · FID-002 (GOLD_READY), FID-005 (`annotation_hash`, `gold_role`)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/gold.py` (mới) + CVAT tại chỗ (một người dùng, SL3-3) — mọi đọc / ghi qua `ProjectStore` (FID-002)

## 1. Mục tiêu
> **Gold set là tập đánh giá bất biến của dự án.** Mọi model, mọi phiên bản, mọi thời điểm đều được chấm trên cùng một gold (theo phiên bản). Gold không bao giờ tham gia train, chọn prompt hay chọn ngưỡng, và điều này **được ép bằng code** (§3.5), không chỉ bằng quy định.

Cho **người gán một gold set nhỏ cho từng lớp** trong CVAT, kiểm tra, **đóng băng** bằng hash và **xác nhận GOLD_READY** cho lớp đó (FID-002). Gold **chỉ để chấm mọi model, bây giờ và sau này** (SL1-b), **không bao giờ** dùng để train, chọn prompt hay chọn ngưỡng (FID-005 §3.1).

## 2. Phạm vi
**Làm:**
- Chọn khung cho gold theo đơn vị độc lập.
- Tạo task CVAT có nhãn lấy từ khai báo lớp (FID-002).
- Xuất nhãn từ CVAT.
- Nhập vào dự án.
- Kiểm hợp lệ.
- Đóng băng: `annotation_hash` và phiên bản gold.
- Xuất danh sách hash ảnh + đơn vị gold (cho FID-007).
- Nhánh **mô phỏng Hydro**: gold lấy từ nhãn chuyên gia có sẵn, không qua CVAT.

**Không làm:**
- Sửa nháp ở Stage 1 / 2 (FID-006 / 007, cũng dùng CVAT).
- Chấm (FID-005).
- Quyết cỡ gold: đây là OPN-05 của James; FID chỉ đưa luật tối thiểu.
- Nhiều người gán / đo đồng thuận giữa người gán: Phase 1 một người dùng, để sau.

## 3. Cách làm
### 3.0 "Dựa vào đâu để coi gold là chuẩn?" — chuỗi bằng chứng (LVL-CONS-012)
Gold là chuẩn **khi có đủ chuỗi bằng chứng**:
1. Định nghĩa lớp rõ ràng.
2. Quy tắc gán (§3.2).
3. Nhãn được kiểm theo checklist, gồm cả tính đầy đủ (§3.3).
4. Nguồn gốc và cách chuyển đổi được xác nhận (§3.4).
5. Phiên bản được đóng băng (§3.3).
6. Vai trò sử dụng được kiểm soát (bên dưới).
7. Phép chấm tái lập được (FID-005).

**Hash chỉ chứng minh toàn vẹn, không chứng minh nhãn đúng.**

- **Hai khái niệm tách riêng:**
  - **Nhãn chuẩn (ground truth)** = nội dung nhãn đã kiểm.
  - **Vai trò dùng tập (`gold_role`)** = tập đó được dùng vào việc gì.
- `gold_role` **bắt buộc** khai cho mỗi phiên bản gold:
  - `decision`: chấm nháp, hỗ trợ người quyết YES / NO, so model. Mọi lần dùng được **ghi vào lịch sử dùng** của phiên bản đó.
  - `holdout` (nếu Andy chọn D1 / ADD-05): chỉ đọc để xác nhận độc lập theo lịch định trước. **Không** dùng kết quả để chọn prompt, ngưỡng, model hay cấu hình.
- Một tập đã được dùng để chọn thì **không còn độc lập**. Đổi tên thành "holdout" không khôi phục tính độc lập.
- Chia decision / holdout **theo nhóm đơn vị** (§3.1). Tỉ lệ chưa chốt (OPN-05).

### 3.1 Chọn khung gold
- **Nguồn khung gold = CHỈ bể ĐÁNH GIÁ** (khoá ở ô 0 khi nhận dữ liệu — FID-009 bước A). Khi gán gold từng lớp, bể này mới được tách theo lớp thành `val` (gold, `gold_role = decision`) và `test` (`holdout`) — FID-009 bước B. Gold không bao giờ lấy từ bể TRAIN. Kiểm rò FID-009 §3.3 chạy trước GOLD_READY.
- **Theo đơn vị độc lập** (FID-002 / D-04 / quyết định 19), **không theo ảnh lẻ**: mọi khung của một đơn vị vào cùng một tập, **kể cả khi đơn vị xuất hiện ở nhiều video / lượt chụp**. Gold và phần còn lại (Stage 1, train) **không chung đơn vị**.
- **Nhóm liên thông:** một khung chứa 2 đơn vị thì 2 đơn vị đó (và mọi đơn vị nối với chúng qua khung chung) **đi cùng nhau** thành một nhóm; chọn theo nhóm, không theo đơn vị lẻ (LVL-CONS-011 2.2; như cách chia của Auto_Label, CAL-RPT-022 §2.2 bước 1).
- Xuất **`gold_units.json`** = danh sách nhóm → đơn vị → mọi khung. Đây là bằng chứng bất biến của lần chọn.
- **Cỡ:** OPN-05 (James). Trong lúc chờ, luật tối thiểu là **≥ 5 đơn vị độc lập có lớp đó** (Andy #70); ít hơn thì chỉ báo mô tả (FID-005). Lấy rải đều qua các đơn vị (seed cố định), ghi lại seed.
- **v2.2 (Andy #566 đổi ý, [nguồn](../records/source/20261017_andy_gold_chi_loi.md) §3 — "data hiện nay là thật và chưa có box hay frame từ chuyên gia"): gold = khung có lỗi (phần chính) + một nhóm nhỏ ảnh tốt do người xác nhận "đã xem, sạch" (không vẽ) để đo báo nhầm trên cáp bình thường.** Số ảnh tốt khai trong cấu hình dự án (LineVue: `good_hold_frac` FID-011 v2.0); số thật ghi trong `gold_manifest.json`. Khung lỗi lớp khác vẫn là âm tính của lớp *c*.
  - ~~v2.1 (Andy #552): gold chỉ gồm khung CÓ LỖI~~ — bỏ ở v2.2: — "validation gold thì phải có lỗi mới làm mẫu. good thì không cần". **Không** chọn thêm khung sạch / ảnh `good` vào gold. Khi chấm lớp *c*, khung gold có lỗi lớp khác (không có *c*) vẫn được tính là âm tính của *c* (đếm báo nhầm của *c* trên lỗi lớp khác) — không cần khung riêng. Báo trong `gold_manifest.json` số khung gold có / không có từng lớp.
  - ~~Có khung không có lớp (âm tính) để đo báo nhầm … tỉ lệ khai trong cấu hình … (ví dụ Hydro G-cân: 60 / 442 khung sạch)~~ — luật v0.2–v2.0, bỏ ở v2.1; gold Hydro đã đóng băng (có 60 khung sạch) giữ nguyên làm hồ sơ, không làm lại.
- **ADD-05 đã duyệt (quyết định 20 / D1):** chia gold thành `gold_role = decision` và `gold_role = holdout`, **theo nhóm đơn vị**.
- **Báo trong `gold_manifest.json`** (không đặt thêm ngưỡng mới, LVL-CONS-012 §4): số đơn vị đã xem xét / được chọn / có lớp; số ảnh có lớp / không có lớp; số vật gold; **điều kiện dữ liệu đã đại diện và chưa có** (vd lượt chụp, ánh sáng, nguồn). ≥ 5 đơn vị chỉ là **luật báo cáo tạm** (Andy #70).

### 3.2 Gán trong CVAT
| Bước | Chi tiết |
|---|---|
| Task | Mỗi dự án × lớp (hoặc nhóm lớp): task CVAT có **nhãn = `class_id`**, mô tả task ghi `definition_version` (tên hiển thị trong mô tả), loại hình theo `type` (box / điểm; mask nếu FID-005 cần mask gold). Danh sách khung từ §3.1 |
| Hướng dẫn | CVAT hiện **cả hai**: `description` (FID-002) = **định nghĩa vận hành cho người gán**, nên viết rõ "thế nào là có / không có lớp này"; và `prompts[0]` = câu cho VLM. Cùng một lớp, hai cách diễn đạt cho hai đối tượng (LVL-CONS-010) |
| **Quy tắc gán (theo lớp)** | Viết **trước khi gán**, lưu cùng gold: định nghĩa (từ `description`); trường hợp gán / không gán; ranh giới box / mask; vật bị che / chỉ thấy một phần; vật sát nhau / chồng nhau; vật nhiều mảnh (= 1 vật); ảnh **không đủ thông tin** → gắn cờ `uncertain` (không tính vào chấm, báo riêng). Prompt VLM **không** thay cho quy tắc này |
| Người gán | Phase 1 một người (SL3-3); tên người gán ghi vào tệp nhập. **Tuỳ chọn:** `reviewer`, `review_notes` trong `gold_manifest.json`, và **tự kiểm lại**: cùng người gán lại một mẫu nhỏ sau một thời gian rồi ghi chênh lệch (không đặt tỉ lệ cố định, không bắt buộc người thứ hai ở Phase 1) |
| Xuất | Định dạng COCO 1.0 (box + polygon / mask); không lấy định dạng riêng khó đọc lại |

### 3.3 Nhập + kiểm + đóng băng
| Kiểm | Lỗi khi |
|---|---|
| Lớp | Nhãn không thuộc `class_id` đã khai, hoặc thuộc `definition_version` cũ |
| Ảnh | Ảnh không có trong manifest dự án; hash nội dung ảnh trùng với ảnh ngoài gold (rò) |
| Hình | Box w / h ≤ 0; box vượt ảnh (cắt theo ảnh và ghi cảnh báo); **mask rỗng** (nhãn không hợp lệ, FID-005 §3.2); mask sai kích thước |
| Đơn vị | Khai `independence_unit` mà ảnh gold thiếu trường đó |
| Đủ | Lớp có < 5 đơn vị gold → cảnh báo (không chặn GOLD_READY, nhưng FID-005 sẽ chỉ báo mô tả) |
| **Checklist chất lượng (bắt buộc, người gán tự rà, Phase 1)** | (1) có quy tắc gán; (2) **tính đầy đủ**: rà lại **mọi** ảnh gold xem còn vật nào thuộc lớp chưa gán (kiểm hình học không chứng minh đã gán hết); (3) ranh giới đúng quy tắc; (4) ảnh âm tính là "đã kiểm, không có" (khác "chưa kiểm"); (5) ca biên ghi quyết định; (6) đơn vị đúng. Kết quả checklist + người + thời điểm lưu vào `gold_manifest.json`; thiếu → không được GOLD_READY |
| **Nguồn box** | Mỗi box ghi `box_source`: `annotated` (người vẽ) / `converted` (vd box xoay → khung thẳng) / `from_mask` (suy từ mask). Không gộp một trường. Mask là nhãn chính khi gold có mask (D5); box `from_mask` chỉ đo độ khớp với hình bao mask, không phải xác nhận độc lập |

- **Đóng băng:** tính `dataset_manifest_hash` (danh sách ảnh + hash nội dung từng ảnh) và `annotation_hash` trên **dữ liệu nhãn đã chuẩn hoá**: sắp theo ảnh / `class_id`, toạ độ làm tròn cố định, mask dạng RLE chuẩn, JSON khoá sắp xếp, không khoảng trắng thừa, nên hash không đổi theo thứ tự khoá hay định dạng (LVL-CONS-011 2.3) → `gold/<class_id>/v<N>/` + `gold_manifest.json` gồm: các hash, `gold_units.json`, `class_id` + **`definition_version`**, người gán, thời điểm đóng băng, `gold_role`, `source`. **Không bao giờ ghi đè** một phiên bản đã đóng băng.
- **Sửa gold sau đóng băng** → phiên bản gold mới (v<N+1>). Điểm chấm cũ vẫn gắn phiên bản cũ, không bị coi là của phiên bản mới (FID-005 T3).
- **Xác nhận GOLD_READY:** gọi hàm chuyển trạng thái FID-002, bằng chứng = `gold_manifest.json` (hash). FID-003 không tự sửa trạng thái.
- **Xuất cho FID-007:** danh sách hash nội dung ảnh gold + đơn vị gold, để kiểm rò trước khi train.

### 3.4 Nhánh mô phỏng Hydro (quyết định 15)
> **Nhánh Hydro chỉ là mô phỏng để thử code và đo; không phải quy trình chính thức cho khách LineVue.** Quy trình chính thức = §3.1–3.3 (người gán trong CVAT). **Gold Hydro không bao giờ được dùng để quyết "good enough" cho một lớp LineVue.** Phase 1 làm nhánh Hydro trước; CVAT thật chỉ dựng khi Andy duyệt Q2.
- Gold = nhãn chuyên gia của các khung G-cân / G-579 (LVL-DS-001), chuyển qua `load_cableinspect`: box xoay → khung thẳng; mask từ `cable_*_seg.json`; nối box ↔ mask theo ảnh + `anomaly_id` + lớp (CAL-RPT-022 luật 2). Không qua CVAT.
- Ghi rõ `source: expert_labels_simulation` trong `gold_manifest.json`. Cùng luật kiểm và đóng băng như §3.3.
- **Nhãn chuyên gia không tự động đúng cho LVL** (LVL-CONS-012 §5): kiểm (a) chuyển box xoay → khung thẳng có ảnh minh hoạ trước / sau và các góc đặc biệt; (b) mask đúng ảnh, đúng kích thước; (c) khoá nối box ↔ mask duy nhất (ảnh + `anomaly_id` + lớp); (d) **bảng ánh xạ** lớp Hydro → lớp khai trong dự án mô phỏng; (e) ghi nguồn từng khung (val / test của bảng chia gốc); (f) **xem mẫu thực tế** một số khung mỗi lớp trước khi dùng (D4).

### 3.4b Gold phát triển LineVue "gold-dev50" — người xác minh, AI hỗ trợ (QĐ 67)
- **Đáp án = quyết định của người xác minh (Andy)**; model (GPT, DINOv2 / PatchCore / AnomalyCLIP, SAM 3…) chỉ đề xuất vùng + vẽ mask để tăng tốc. Người giữ / xoá / sửa / vẽ thêm từng vết; vết model không đề xuất phải được vẽ thêm.
- Ảnh: 50 ảnh LineVue `train_dev` (mẫu EXP-017 / 037). **Không bao giờ train** trên các ảnh này; dùng để phát triển / so sánh (chấm ngược, model mới).
- Ghi nguồn từng vết (`kept` / `edited` / `added_by_reviewer` + nguồn đề xuất) trong `gold_manifest.json` — chỉ là hồ sơ.
- Đóng băng như §3.3 (hash). Không thay Gold FID-014 (80 ảnh dự trữ, gán mù) và 50 ảnh bàn giao (QĐ 65) — số nghiệm thu cuối chấm trên bộ chưa đụng.

### 3.6 GOLD_READY — định nghĩa (FID-002 giao cho FID-003, LVL-CONS-012 §7)
Một lớp được xác nhận GOLD_READY **chỉ khi quy trình tạo và kiểm gold đã hoàn tất theo phạm vi khai báo**:
- (1) liên kết đúng `project_id`, `class_id`, `definition_version`;
- (2) danh sách ảnh, nhóm đơn vị, nhãn xác định, không còn lỗi cấu trúc;
- (3) checklist chất lượng §3.3 hoàn tất (gồm tính đầy đủ);
- (4) `gold_role` đã khai;
- (5) các hash + phiên bản đã ghi;
- (6) người thực hiện + kết quả kiểm lưu trong hồ sơ;
- (7) **hạn chế được ghi nhận** (số đơn vị, điều kiện chưa đại diện, ca `uncertain`).

GOLD_READY **không** bảo đảm nhãn hoàn hảo hay đại diện mọi dữ liệu tương lai; nó xác nhận quy trình đã hoàn tất. Chuyển qua hàm FID-002, trỏ đúng phiên bản gold.

### 3.5 Gold chỉ để chấm — ép bằng code (LVL-CONS-011 2.1)
- Sau đóng băng, gold là **chỉ đọc**. Đường đọc **duy nhất** là `gold.read_for_scoring(project_id, class_id, version)`, chỉ `score.py` / `score_mask.py` (FID-005) được gọi; hàm trả về nhãn + hash.
- **Không có** hàm nào trả danh sách khung / đường dẫn gold cho mục đích khác. FID-001 (chọn prompt trên dev), FID-007 (train) **chỉ nhận danh sách hash nội dung ảnh + đơn vị gold** để tự kiểm rò.
- `ProjectStore` từ chối mở thư mục `gold/` cho mọi lời gọi không đi qua `read_for_scoring`.

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T1 | Chọn theo đơn vị | Không đơn vị nào có khung ở cả gold và ngoài gold; **ca dựng sẵn: khung chứa đơn vị A + B, A chọn vào gold → B cũng vào gold**; cùng seed → cùng danh sách; `gold_units.json` khớp danh sách khung |
| T2 | Kiểm nhập | Mỗi ca lỗi ở §3.3 bằng tệp COCO dựng sẵn → lỗi / cảnh báo đúng loại |
| T3 | Đóng băng | Đổi nội dung 1 mask (cùng tên tệp) → `annotation_hash` đổi → phải tạo phiên bản gold mới; điểm chấm cũ không nhận cho phiên bản mới |
| T4 | GOLD_READY | Chỉ qua hàm FID-002; thiếu **bất kỳ** điều kiện §3.6 (vd checklist chưa hoàn tất, `gold_role` chưa khai, hạn chế chưa ghi) → lỗi |
| T5 | Chống rò | Ảnh gold đổi tên nhưng **cùng nội dung y hệt** → bị phát hiện bằng hash; khung khác nhưng **cùng nhóm đơn vị** với gold → bị phát hiện bằng đơn vị. **Giới hạn ghi rõ:** hash không bắt ảnh resize / nén lại / gần trùng — cần phương pháp riêng nếu có nhu cầu |
| T7 | Gold chỉ để chấm | Đọc gold ngoài `read_for_scoring` (vd mở thẳng `gold/` qua `ProjectStore` từ module khác) → lỗi; FID-007 giả chỉ nhận được hash, không nhận đường dẫn; `annotation_hash` không đổi khi đảo thứ tự khoá JSON |
| T6 | Mô phỏng Hydro | Gold G-579 dựng lại từ nhãn chuyên gia đếm đúng 579 khung / 441 box (LVL-DS-001); box ↔ mask nối theo ảnh + `anomaly_id` + lớp, không theo id; khoá nối duy nhất; có ảnh minh hoạ box xoay → khung thẳng; **xem mẫu thực tế** đã ghi trong hồ sơ. Đếm đúng **không** chứng minh nội dung đúng |

## 5. Test / phép đo
`tests/test_lvl_gold.py` (T1–T5 trên dự án giả) + T6 trên dữ liệu Hydro đã chép. Không cần GPU. CVAT thật: thử 1 task nhỏ khi CVAT được dựng (Q2).
**Test chứng minh gì / chưa chứng minh gì** (LVL-CONS-012 §6): T1 chứng minh không rò đơn vị, **không** chứng minh gold đại diện tốt; T2 chứng minh bộ kiểm bắt đúng lỗi dựng sẵn, **không** chứng minh người gán đã gán đủ (→ checklist §3.3); T3 chứng minh sửa nhãn đổi hash, **không** chứng minh nhãn trước đó đúng; T6 chứng minh số lượng / ánh xạ, **không** chứng minh nhãn chuyên gia hoàn toàn đúng (→ xem mẫu).

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | Cỡ gold (OPN-05) | Chờ James; tạm dùng ≥ 5 đơn vị / lớp làm tối thiểu |
| Q2 | CVAT chạy ở đâu? Auto_Label từng có CVAT tại chỗ, nhưng LVL không dùng lại code / hạ tầng dự án cũ khi chưa hỏi | Dựng **CVAT riêng cho LVL tại chỗ** (một người dùng); cần Andy cho phép cài (Docker, dung lượng) |
| Q3 | Gold cần mask hay chỉ box? FID-005 chấm mask là chính | Đề xuất **có mask** cho gold (để chấm nháp SAM 3); box ghi `box_source` |
| **D1** | Tách decision / holdout theo đơn vị (= duyệt ADD-05)? | ✅ **Andy chốt CÓ** (quyết định 20) |
| **D2** | GOLD_READY bắt buộc checklist chất lượng (§3.3, §3.6)? | ✅ **Andy chốt CÓ** (quyết định 20) |
| **D3** | Cỡ gold | ✅ **Andy chốt:** giữ ≥ 5 đơn vị / lớp là luật tạm, chờ James (OPN-05) (quyết định 20) |
| **D4** | Gold Hydro mô phỏng: xem mẫu thực tế trước khi dùng? | ✅ **Andy chốt CÓ** (quyết định 20) |
| **D5** | Mask là nhãn chính, ghi nguồn box? | ✅ **Andy chốt CÓ** (quyết định 20) |
| R1 | Gold người gán có sai sót | Phase 1 một người; ghi người gán + cho phép phiên bản gold mới; đo đồng thuận để sau |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản nháp — Andy: "và viết tiếp fid 04 03" (#88); Jira LVL-36 |
| v0.2 | 2026-10-11 | Theo LVL-CONS-010 (Pilot): âm tính chọn theo đơn vị + ghi số thật; `description` (FID-002) = định nghĩa cho người gán, hiện cùng `prompts[0]`; `reviewer` / `review_notes` + tự kiểm lại tuỳ chọn; câu nhấn mạnh Hydro chỉ là mô phỏng. Không nhận: cỡ gold theo lớp kiểu đường dây, tỉ lệ số tự đặt — Andy #89 |
| v0.3 | 2026-10-11 | Theo LVL-CONS-011 (Grok, nhận 7): gold = tập đánh giá bất biến **ép bằng code** (§3.5 `read_for_scoring` duy nhất, FID-007 chỉ nhận hash, T7); **nhóm liên thông** khi một khung có 2 đơn vị + `gold_units.json` (T1); `annotation_hash` trên dữ liệu chuẩn hoá; manifest có `definition_version`; task CVAT ghi `definition_version`; gold Hydro không dùng cho quyết định LineVue. Không nhận ngưỡng 15–20 đơn vị — Andy #90 |
| v0.4 | 2026-10-11 | Theo LVL-CONS-012 (GPT, 9 / 9 nhận): §3.0 chuỗi bằng chứng 'gold là chuẩn' + tách nhãn chuẩn / vai trò dùng tập (`gold_role` bắt buộc, lịch sử dùng); quy tắc gán theo lớp + cờ `uncertain`; **checklist chất lượng bắt buộc gồm tính đầy đủ**; `box_source`; báo điều kiện đại diện; kiểm nhãn chuyên gia Hydro + xem mẫu; §3.6 định nghĩa GOLD_READY; test chứng minh gì / chưa; giới hạn hash; câu hỏi D1–D5 cho Andy — Andy #91 |
| v0.4 (chốt D1–D5) | 2026-10-11 | Andy "ok D1–D5" (#92, quyết định 20): tách decision / holdout (ADD-05 duyệt), GOLD_READY bắt buộc checklist, ≥ 5 đơn vị luật tạm, xem mẫu Hydro, mask là nhãn chính + box_source. FID vẫn DRAFT chờ duyệt toàn văn |
| v1.0 | 2026-10-11 | **APPROVED** — Andy: "FID-003 v0.4 đ approve" (#95). Nội dung như v0.4 (đã gộp LVL-CONS-010…012 + D1–D5). §6: Q1 theo D3 (≥ 5 đơn vị / lớp, chờ James OPN-05); Q3 theo D5 (có mask); **Q2 cài CVAT tại chỗ vẫn cần Andy cho phép riêng** (Docker, dung lượng — AIMS §8 L4), duyệt FID không bao gồm việc cài |
| v1.1 | 2026-10-11 | Andy #118 (quyết định 21): §3.1 nguồn gold = chỉ tập `val`, holdout = chỉ tập `test` (FID-009 chia lúc nhận dữ liệu). **DRAFT chờ Andy duyệt lại** (v1.0 vẫn hiệu lực) |
| v1.2 | 2026-10-11 | Andy #135 (rà từng dòng): §3.1 sửa cho khớp FID-009 v0.4 chia 2 bước — gold lấy từ **bể ĐÁNH GIÁ**; tách val / test theo lớp khi gán gold (bản v1.1 viết 'tập val đã gán lúc nhận dữ liệu' là sai, khách mới chưa có lớp lúc nhận). DRAFT chờ Andy duyệt lại |
| v2.2 | 2026-10-17 | **APPROVED** — Andy #566 đổi ý v2.1 ("data hiện nay là thật và chưa có box hay frame từ chuyên gia"): gold = khung có lỗi + nhóm nhỏ ảnh tốt người xác nhận sạch (không vẽ) để đo báo nhầm; số ảnh tốt khai theo dự án |
| v2.1 | 2026-10-17 | **APPROVED** — Andy #552 "luật hay rule trong dự án đặt ra phi lý thì phải sửa lại. validation gold thì phải có lỗi mới làm mẫu. good thì không cần": §3.1 bỏ luật bắt buộc khung âm tính trong gold (thêm ở v0.2 theo LVL-CONS-010); gold = khung có lỗi; âm tính lớp *c* = khung gold có lỗi lớp khác. Gold Hydro cũ giữ nguyên |
| v2.0 | 2026-10-11 | **APPROVED** — Andy #169 "duyệt FID-003 v1.2 + FID-005 v1.1" (trước đó #167 "003 Gold set cũng vậy"). Nội dung như v1.2: §3.1 nguồn gold = bể ĐÁNH GIÁ, tách val (decision) / test (holdout) theo lớp khi gán gold (FID-009 v1.0). PA-014 phần FID-003 đóng |
| v2.3 | 2026-10-19 | §3.4b gold-dev50 LineVue: người xác minh, AI hỗ trợ đề xuất + vẽ mask; không train; không thay Gold FID-014 (QĐ 67, Andy #1075–#1080) |
