# LVL-FID-009 — Chia TRAIN / VALIDATION (gold) / TEST chống rò từ đầu, cân theo lớp khi có nhãn
ID: LVL-FID-009 | Version: v1.1 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-CS-003 (gold không train), SRS-CS-004 (gold chấm mọi model), SRS-CS-012 (SL1-a không gộp dữ liệu), SRS-ST2-001 / ST2-005 · ADD-05 (holdout) · OPN-05, OPN-06 · quyết định 21 (3 tập riêng), 26 (theo miền), D-04 (đơn vị độc lập) · LVL-CONS-016 / 017 / 018 (§3.1 S1–S9) · LVL-CONS-019 (P0-1…4, P1-1…5)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/split.py` (mới) + `ProjectStore` (FID-002) — `projects/<project_id>/split/` (ngoài git)

## 1. Mục tiêu
Andy (#109, #118, #119): *"gold là validation dataset … phải tách train / validation / test chủ động để không bị leak ngay từ đầu"* và *"70 / 15 / 15 … Hydro imbalance ở bent strand … đã nghiên cứu cách chia khác phù hợp … khách hàng mới thì chia thế nào?"*

Hai yêu cầu cùng lúc:
1. **Không rò** — một đơn vị độc lập chỉ ở **một** tập, ngay từ lúc nhận ảnh.
2. **Không lệch lớp** — lớp hiếm vẫn có đủ đơn vị ở VALIDATION và TEST.

| Tập | Tên | Dùng ở ô | Nghĩa |
|---|---|---|---|
| ① TRAIN | `train` | 3 (dev), 4 (tham chiếu), 7–12 | Nguồn lô Stage 1, dev, nhãn train Stage 2 |
| ② VALIDATION = GOLD | `val` | 2 → 5, 16 | Gold chỉ chọn từ đây; chấm + người quyết |
| ③ TEST (holdout) | `test` | xác nhận cuối | Khoá; mở một lần theo lịch (ADD-05) |

> **Ghi chú bắt buộc về gold** (LVL-CONS-019 M-3.1): kết quả gold là **căn cứ vận hành** để quyết trong vòng phát triển ("good enough?", "giữ model mới?"). Khi được dùng lặp lại để so và chọn model, kết quả gold **không** được diễn giải như ước lượng độc lập, không thiên lệch của hiệu suất tổng quát hoá. Đánh giá cuối dựa trên TEST chưa được dùng để điều chỉnh model / quy trình.

## 2. Bài học Auto_Label (V1 — đọc lại 2026-10-11)
| Nguồn | Điều đã biết |
|---|---|
| CAL-FID-102 v0.2 + CAL-RES-021 §4 | Chia **70 / 15 / 15 theo số khung**, nhóm theo lỗi vật lý, **không cân lớp** → bent strand **6 / 1 / 8** lỗi (40 % ở train), welded test **1** lỗi, val chỉ 29 lỗi. **Bảng chia LVL-DS-001 hiện dùng chính là v0.2 này.** |
| CAL-RES-021 §5, §7 | Đúng chuẩn: **chia theo nhóm + phân tầng theo lớp ở mức lỗi vật lý** (ý `StratifiedGroupKFold`), lớp hiếm xếp trước, mỗi lớp ≥ 1–2 lỗi ở val / test; test cố định + k-fold theo nhóm trên phần còn lại; thêm phép thử cross-cable |
| CAL-FID-102 v0.3 (APPROVED 09/10, **chưa code**) §12 | Phân tầng ~15 % **số lỗi** mỗi lớp vào test, ≥ 1 cho lớp ≥ 7 lỗi; cân thêm theo cáp; gán nhóm **đa mục tiêu** (mọi lớp cùng lúc — nhóm chứa nhiều lớp); không tách nhóm để đạt tỉ lệ, báo lệch |
| §12.2–§12.4 | Lớp < 20 lỗi: số trên test **chỉ tham khảo**, dùng mức ADEQUATE / REPORTABLE_LOW_N / INCONCLUSIVE; **vùng đệm thời gian** 5 khung; **vùng đệm độ giống**: loại khỏi train / val khung giống **trực tiếp** (cosine DINOv2 ≥ 0,99) với khung test — **không** gộp union-find (bắc cầu tạo nhóm 209 khung); báo cáo khả thi + mức tiếp xúc trước khi khoá; **không chọn seed theo kết quả** |

### 2.1 Thêm từ CAL-RPT-022 v1.1 + CAL-DSC-001 (V1 — đọc 2026-10-11, Andy #120)
| Nguồn | Điều rút ra cho LVL |
|---|---|
| RPT-022 §8.3 | Rò do **đơn vị chia**, không do tỉ lệ: chia ảnh ngẫu nhiên → **100 %** lỗi test đã có ở train; chia theo video → 67 %; theo lượt quét → 90 %; theo lỗi vật lý → **0 %** |
| RPT-022 Annex A (bảng cuối) | **70 / 15 / 15 vẫn dùng được nếu tính trên SỐ ĐƠN VỊ (lỗi vật lý) TRONG TỪNG LỚP**, không trên số khung: bent strand (12 lỗi trội) 5 / 1 / 6 → **8 / 2 / 2**; welded 5 / 3 / 1 → **7 / 1 / 1**. Lỗi nhiều lớp gán theo lớp trội; nhóm chung khung đi cùng nhau |
| RPT-022 §9 + §9.1 bước 2 | Chia theo lỗi **chữa rò, không chữa thiếu**: lớp hiếm vẫn chỉ 1–2 lỗi ở val / test → kết luận theo lớp hiếm cần **kiểm định chéo theo nhóm**; đếm lớp **theo box** (lớp "có mặt") khi cân, không chỉ lớp trội (welded 9 → 17 lỗi, bent 13 → 15) |
| RPT-022 §8.5 | "Lỗi mới trên cáp đã thấy" ≠ "**cáp mới**". Mục tiêu thật (dây chuyền / thiết bị mới) cần **giữ nguyên một cáp làm test** (phương án B, mọi lỗi của cáp đó chỉ test) — LineVue: tương ứng **giữ nguyên một vị trí / thiết bị / lượt giao dữ liệu** nếu khách có nhiều |
| RPT-022 §6 luật 8 · §7 | Ngưỡng chọn **chỉ trên validation**, test đọc **một lần**. *(Ở Auto_Label validation ≠ gold. **Ở LVL VAL = GOLD → ngưỡng / prompt / checkpoint chọn trên dev (trong TRAIN)**, gold chỉ chấm + người quyết (FID-005 §3.1) — S1, LVL-CONS-016.)* Dữ liệu mới nên có: **mã lỗi bền vững + mã vị trí mỗi khung**, video / lượt, số thứ tự khung, ngày / điều kiện chụp → phải xin khách **lúc nhận** (§3.0) |
| CAL-DSC-001 §1 (bước 6, 8, 9), §1a | "Một ảnh chỉ thuộc **một** loại mẫu tại một thời điểm, ghi trong manifest, không suy từ tên thư mục"; gác bằng code; **dữ liệu mới đến phải qua lại từ bước 0** |
| CAL-DSC-001 §5.7 vs CAL-FID-102 v0.3 §12.4 | 26/09 Andy giữ ảnh gần trùng chỉ làm QC; 09/10 (v0.3) duyệt **vùng đệm độ giống quanh TEST** khi chia lại → LVL theo **bản mới hơn (09/10)**: đệm quanh TEST, không gộp nhóm |

## 3. Khách LineVue mới — vì sao không chia một lần lúc nhận được
Khách mới **0 nhãn** (SRS §1); lớp khai sau và **vào vòng ở thời điểm khác nhau** (slide 1). Lúc nhận ảnh **chưa biết lớp** → không phân tầng được. Vì vậy chia **hai bước**:

### 3.0 Xin khách lúc nhận dữ liệu (theo RPT-022 §7)
Mỗi ảnh: `unit_key` (mã vật / lỗi bền vững nếu có), **các trường miền giữ riêng từng chiều** (`camera`, `equipment`, `route`, `capture_session`, `delivery_batch`… — không gộp thành một khoá), `video_or_pass`, `seq_index`, ngày chụp. `domain_key` = **một chiều** trong số đó được chọn để kiểm định ở dự án này, khai ở `split.domain_field` (LVL-CONS-019 P1-1). Thiếu `unit_key` → lùi về `video_or_pass` (quyết định 19). Có ≥ 2 giá trị `domain_key` → bật giao thức theo miền (§3.2b): **≥ 4 miền** giữ một miền làm TEST miền-mới, **2–3 miền** chỉ khảo sát leave-one-domain-out (S6). Miền biết được **từ metadata, không cần nhãn** → quyết ngay ở bước A (Andy #121: đánh giá theo **miền**, không theo lớp — lúc nhận chưa biết dữ liệu khách loại gì).

### 3.1 Bước A — lúc nhận ảnh (ô 0): khoá chống rò, chưa biết lớp
**Thứ tự duy nhất** (LVL-CONS-019 P0-2):
1. **Khoá miền TEST trước** (chỉ khi ≥ 4 miền, §3.2b): mọi đơn vị của miền giữ lại → `test` (`assigned_by = domain_holdout`).
2. **Hash chỉ chạy trên các miền còn lại** → bể `train` / `hold` theo `pool_ratio`. Tỉ lệ 70 / 30 áp **sau** khi tách miền; tỉ lệ cuối của toàn dự án **chỉ báo, không cam kết**.
3. Bước B (§3.2) chỉ phân tầng `hold` của các miền còn lại thành `val` / `test` trong miền.

**Đơn vị và nhóm liên thông:**
- Đơn vị = **đơn vị độc lập** khai trong dự án (FID-002 `independence_unit`); không có → video / lượt chụp + cảnh báo (quyết định 19). **Không bao giờ chia theo ảnh lẻ.**
- **Nhóm liên thông** = các đơn vị cùng xuất hiện trong ít nhất một ảnh. Khoá gán bể của nhóm = `sha256(salt + project_id + min(unit_key của nhóm lúc gán lần đầu))` → bể. Đơn vị mới đến **nối vào nhóm đã gán** → nhận bể của nhóm đó (không hash riêng).
- Lô mới đến sau: đơn vị / nhóm đã có giữ bể cũ; đơn vị mới độc lập gán bằng hash → **không chia lại** cái đã có (T2).
- **Liên thông phát hiện muộn** (LVL-CONS-019 P0-1, cách Claude — Andy #161): lô sau có ảnh chứa hai đơn vị **đã ở hai tập khác nhau** (vd U-A ở `train`, U-B ở `hold`):
  - Ảnh đó → `excluded`, lý do `link_conflict`, ghi cả hai `unit_key` + ảnh tham chiếu; **không đơn vị nào đổi tập** (giữ T2). Mọi ảnh sau chứa cùng cặp này cũng cách ly.
  - Không ảnh nào nằm ở hai tập → không rò; pipeline không dừng. Số ảnh cách ly báo trong `split_report.json`.
  - **Dừng + người quyết** chỉ khi bằng chứng cho thấy hai `unit_key` là **cùng một vật** (khai trùng): sự kiện `split_conflict`, người quyết, nếu phải đổi vai trò dữ liệu đã khoá → **phiên bản split mới**, ghi phiên bản cũ không còn là cùng một phép đánh giá.
  - Hai đơn vị đã ở **cùng** tập → gộp nhóm, không đổi gì.
- **Vùng đệm thời gian — áp cho MỌI ranh giới tập** (`train`–`val`, `train`–`test`, `val`–`test`, miền TEST; LVL-CONS-019 P1-4): cùng video, khung ở tập này cách khung ở tập khác ≤ `buffer_frames` → khung mới hơn bị `excluded`, lý do `temporal_buffer`, ghi khung tham chiếu. Ảnh bị loại **vẫn đếm** trong báo cáo, không xoá lặng lẽ.
- **Vòng đời tham số:** `salt` và `stratify_seed` tạo **một lần cho mỗi phiên bản split**, lưu trong `project.yaml`; chạy lại **không** tự sinh lại. `split_config_hash` = hash **dạng chuẩn hoá** (khoá sắp xếp, số chuẩn hoá) của các trường ảnh hưởng kết quả; đổi bất kỳ trường nào → **phiên bản split mới** (`split_version` + 1).
- **Khai trong `project.yaml`** (S2 — không hard-code; mọi số là mặc định V3, khai lại trước lô đầu):
```yaml
split:
  split_version: 1                    # tăng khi đổi bất kỳ trường nào dưới đây
  unit_field: <independence_unit>     # FID-002; không khai → video_or_pass + cảnh báo
  domain_fields: [camera, equipment, route, capture_session, delivery_batch]  # giữ riêng từng chiều
  domain_field: <một chiều trong domain_fields>   # chiều được kiểm định; không khai → 1 miền
  holdout_domain: null                # khách chỉ định (ghi trước khi xem kết quả model); null → luật §3.2b
  salt: <chuỗi ngẫu nhiên, tạo 1 lần>  # bước A: sha256(salt + project_id + unit_key)
  pool_ratio: {train: 0.70, hold: 0.30}       # bước A, theo đơn vị
  val_test_ratio: {val: 0.5, test: 0.5}       # bước B, theo đơn vị của từng lớp
  buffer_frames: 5
  similarity: {model: dinov2, threshold: null, calibrated: false}  # null → chưa bật, phải hiệu chỉnh (§3.2)
  stratify_seed: <số>                 # bước B; cố định trước khi xem kết quả model
```
  `split_config_hash` = hash chuẩn hoá khối này; ghi vào mọi sự kiện split và mọi tệp chấm.

### 3.2 Bước B — khi người gán gold cho từng lớp (ô 2): cân theo lớp trong bể ĐÁNH GIÁ
- Người gán (FID-003) **chỉ làm trên bể `hold`**. Khi lớp *c* có nhãn, chia các nhóm đơn vị có lớp *c* trong `hold` thành **VAL** và **TEST** bằng **phân tầng đa mục tiêu** (thuật toán CAL-FID-102 v0.3 §12.3): lớp hiếm xếp trước; mục tiêu mặc định **½ VAL / ½ TEST** số đơn vị mỗi lớp (V3), **TEST ≥ 1** khi lớp có ≥ 2 đơn vị trong `hold`; nhóm chứa nhiều lớp gán theo tổng lệch nhỏ nhất của mọi lớp; **không tách nhóm**.
- Đơn vị đã vào VAL / TEST **không đổi** khi lớp khác đến sau (lớp sau phân tầng trên phần `hold` chưa gán, nhóm đã gán giữ nguyên).
- **70 / 15 / 15 theo đơn vị trong từng lớp là MỤC TIÊU, không phải bảo đảm** (S5; RPT-022 Annex A): bể A 70 / 30 × bước B ½ / ½. Cân theo lớp **có mặt** (box), không chỉ lớp trội. Lớp đến sau có thể lệch vì một phần đơn vị đã khoá cho lớp trước → **báo lệch thật** trong `split_report.json` (§3.4), **không** đổi vai trò đơn vị đã khoá, **không** chuyển đơn vị chỉ để đạt tỉ lệ.
- **Ba loại tiếp xúc** (S3, LVL-CONS-018 GPT P0-2) — tách riêng, không đồng nhất:
  | Loại | Nghĩa | Ví dụ |
  |---|---|---|
  | Rò vào train | Đơn vị / nhãn của nó vào dữ liệu train | nhãn Stage 1 dùng train Stage 2 |
  | Tiếp xúc trong quy trình | Người đã xem ảnh, nháp VLM / SAM, hoặc sửa nhãn | đơn vị nằm trong một lô Stage 1 |
  | Rò vào quyết định | Kết quả trên đơn vị được dùng chọn prompt / ngưỡng / checkpoint / model | xem kết quả TEST rồi sửa prompt |
- **Lớp hiếm thiếu đơn vị trong `hold`** — chuyển `train` → `hold` chỉ khi **cả hai**: (1) chưa có lượt train nào (trước ô 12 lần đầu) **và** (2) đơn vị **chưa từng nằm trong lô Stage 1 nào** (không có `batch_id` Stage 1 trong manifest — chưa tiếp xúc trong quy trình). Ghi sự kiện + lý do. Đơn vị đã vào lô Stage 1 **không bao giờ** được chuyển (S3; LVL-CONS-018 Grok Q2a, GPT P0-2). Không còn đơn vị hợp lệ → lớp báo **REPORTABLE_LOW_N**, ghi rõ giới hạn; không gọi là đánh giá độc lập.
- **Lớp < 5 đơn vị trong `hold`** (luật ≥ 5 đơn vị, Andy #70) — **S7, Andy chốt (#157):**
  - Gold nhận các đơn vị **xác định trước theo quy tắc chọn mẫu đã thống nhất** — **không** dồn mọi đơn vị đánh giá vào gold.
  - **Quy tắc chọn mẫu = chính luật chung bước B**, không thêm con số mới (LVL-CONS-019 P1-2, cách Claude — Andy #161): ½ VAL / ½ TEST theo **đơn vị độc lập** (không theo khung), làm tròn **về gold**, TEST ≥ 1 chỉ khi lớp có ≥ 2 đơn vị; thứ tự chọn rải đều theo `stratify_seed` (FID-003 §3.2):

    | Số đơn vị của lớp trong `hold` | gold (VAL) | TEST |
    |---|---|---|
    | 1 | 1 | 0 (trống) |
    | 2 | 1 | 1 |
    | 3 | 2 | 1 |
    | 4 | 2 | 2 |
  - Nhóm liên thông làm số thật khác bảng (vd nhóm 2 đơn vị cùng lớp không tách) → giữ nhóm, gán theo tổng lệch nhỏ nhất, **báo số thật**; lớp có 0 đơn vị trong gold sau khi giữ nhóm → `SPLIT_INFEASIBLE` cho lớp đó (không được YES ở ô 5), không phá nhóm.
  - TEST của lớp **được để trống** nếu không đủ đơn vị độc lập.
  - Gắn `REPORTABLE_LOW_N`; báo rõ **số đơn vị, số nhóm độc lập, kết quả quan sát được, giới hạn diễn giải**.
  - **Không** dùng kết quả lớp đó để tuyên bố năng lực tổng quát hoá đáng tin cậy.
  - Lý do (Andy): *"Yêu cầu 'mỗi lớp phải có gold' không đồng nghĩa với 'mọi đơn vị đánh giá của lớp phải đưa vào gold'. Cần phân biệt sự hiện diện của lớp trong gold với độ tin cậy của phép đánh giá."*
- **Vùng đệm độ giống** quanh TEST (CAL-FID-102 §12.4): loại khỏi `train` / `val` ảnh có embedding giống **trực tiếp** một ảnh TEST ≥ ngưỡng, không bắc cầu; ghi mọi cặp bị loại. **Ngưỡng không lấy mặc định** (0,99 của Auto_Label chỉ là giả thuyết). Hiệu chỉnh trước khi dùng (S9, LVL-CONS-018 GPT Q6): (1) **metadata** (video / lượt / vật) là bằng chứng chính cho nhóm độc lập; embedding chỉ **gắn cờ** cặp nghi ngờ; (2) lấy mẫu cặp ở nhiều mức cosine, người gán quan hệ (trùng / gần trùng / cùng vật / chỉ giống / khác); (3) chọn ngưỡng theo tập cặp đó, ghi đánh đổi; (4) đóng băng (`similarity.calibrated: true`) **trước** khi chấm model, không chỉnh theo kết quả model. Chưa hiệu chỉnh → vùng đệm độ giống **tắt**, báo cáo ghi rõ.

### 3.2b Đánh giá theo MIỀN (domain), quyết ở bước A — Andy #121, quyết định 26
Lúc nhận ảnh **chưa biết lớp** (dữ liệu khách loại gì còn chưa rõ) nhưng **biết miền** từ metadata (`domain_key`). Vì vậy câu hỏi tổng quát hoá đặt **theo miền**, không theo lớp:

| Giao thức | Câu trả lời | Khi nào / cách chia |
|---|---|---|
| **Trong miền** (mặc định) | "Model có tìm được vật / lỗi **mới** trong các miền đã thấy không" | Luôn — bước A (đơn vị) + bước B (lớp, khi có nhãn) |
| **Miền mới (held-out domain)** | "Model có dùng được trên **miền chưa từng thấy** (thiết bị / tuyến / camera / lượt giao mới) không" — gần mục tiêu công nghiệp | **≥ 4 miền:** ở **bước A**, giữ **một miền nguyên vẹn làm TEST miền-mới** (mọi ảnh của miền đó, không vào TRAIN / VAL); không cần biết lớp |
| **Khảo sát độ nhạy theo miền** (leave-one-domain-out) | "Kết quả thay đổi bao nhiêu khi đổi miền" | **2–3 miền:** không giữ hẳn miền nào; luân phiên bỏ một miền **chỉ trong TRAIN** (dev). Chỉ để **khảo sát**, **không** dùng chọn model / thiết kế (dùng để chọn → không còn miền độc lập) |
| **Kiểm định chéo theo nhóm** (group k-fold) | Độ bất định của lớp hiếm | Lớp REPORTABLE_LOW_N; **chỉ trên TRAIN** — **không bao giờ** gồm VAL (= gold, SRS-CS-003) hay TEST (S4, LVL-CONS-018 GPT Q5). Báo **từng fold** + số đơn vị thật mỗi fold; số fold chọn sau khi xem **phân bổ đơn vị** (không xem kết quả model); trung bình k-fold **không** thay cho TEST |

**Luật miền (S6 — Andy đồng ý 2026-10-11, #156):**
- **Thứ tự:** miền giữ lại tách ở **bước A trước**; bước B chỉ phân tầng trên phần `hold` của các miền còn lại; phân tầng lớp **không** đổi vai trò miền đã khoá.
- **Chọn miền giữ lại** (luật định trước, ghi lý do, **không chọn theo kết quả model**): (1) miền khách chỉ định là mục tiêu triển khai (`holdout_domain`, ghi **trước** khi xem kết quả model); (2) không có → miền có số đơn vị nhiều thứ hai — **quy tắc mặc định vận hành**, không phải nguyên tắc thống kê; ghi lý do + số đơn vị. Lớp không có trong miền TEST → cờ `class_not_present_in_test_domain`; **không đổi miền** vì kết quả model hay để bảng lớp đẹp hơn (LVL-CONS-019 P1-1).
- **Miền đến sau:** số miền được đếm ở lần giao dữ liệu đầu. Miền **mới xuất hiện ở lô sau** (thiết bị / tuyến mới) là TEST miền-mới tự nhiên: giữ nguyên làm `test` nếu luật S6 cho phép, ghi sự kiện; không chia lại các miền đã khoá.
- **Giới hạn bắt buộc ghi trong mọi báo cáo** (lời Andy, #156): *"Với ít miền, kết quả của một miền đơn lẻ không đủ để kết luận khả năng tổng quát hóa trên các miền khác. Ngưỡng 4 miền là quy tắc vận hành đề xuất, không phải chuẩn thống kê phổ quát."* → kết quả TEST miền-mới chỉ nói về **chính miền đó**, không viết "model tổng quát hoá tốt".
- Báo **riêng** từng giao thức, không gộp thành một số.
- Khách chỉ có 1 miền → chỉ có "trong miền"; ghi rõ giới hạn "chưa đo được miền mới".
### 3.3 Lưu trữ + kiểm rò
- **Sổ sự kiện chỉ nối thêm** `split_events.jsonl` (chuỗi hash; dòng cũ **không bao giờ sửa**) — tách loại sự kiện thay cho một manifest có trường thay đổi (LVL-CONS-019 P0-3):

  | Sự kiện | Trường chính | Khi nào |
  |---|---|---|
  | `split_assignment` | image_id, image_sha256, unit_key, group_key, domain_key, pool / split, assigned_by (hash · domain_holdout · stratify · person · dataset), split_version, split_config_hash, batch_id | gán tập lần đầu |
  | `label_observed` | image_id / unit_key, class_id, definition_version, người gán, nguồn (stage1 · gold · dataset) | người gán thấy lớp trên ảnh / đơn vị |
  | `stage1_batch` | unit_key, batch_id | đơn vị vào một lô Stage 1 (tiếp xúc trong quy trình, §3.2) |
  | `split_transition` | unit_key, từ → đến, lý do, người quyết | chỉ khi chuyển vai trò hợp lệ (§3.2) |
  | `excluded` | image_id, lý do (`temporal_buffer` · `similarity` · `link_conflict` · `duplicate`), ảnh / đơn vị tham chiếu | vùng đệm, xung đột, ảnh trùng |
  | `split_conflict` | các unit_key, bằng chứng, trạng thái (mở / đã quyết) | nghi khai trùng vật — dừng chờ người |
  | `test_labeled` / `test_result_viewed` | xem dưới | sự kiện TEST |

  Trạng thái hiện tại (tập của mỗi ảnh, lớp của mỗi đơn vị, bảng lớp × tập) **dựng lại từ sổ** tại một `events_snapshot_id`. Chuỗi hash chỉ chứng minh **không bị sửa lén**, không chứng minh nhãn đúng hay đơn vị thật sự độc lập.
- **Ảnh trùng nội dung** (`image_sha256` trùng) phát hiện khi nhận: bản đến sau → `excluded` (`duplicate`), ghi bản gốc. Phát hiện **muộn** giữa hai ảnh đã khoá ở hai tập → `split_conflict`, **dừng** chấm / train các tập liên quan tới khi người quyết; không tự chuyển tập.
- **Sự kiện TEST** (S8, LVL-CONS-018 GPT P0-5) — tách hai loại:
  - `test_labeled`: mở **ảnh** TEST để gán nhãn lớp mới (bước B) — **không** tính là dùng TEST.
  - `test_result_viewed`: mở **kết quả chấm** trên TEST — mỗi lần ghi: `model_release_id`, lớp, người xem, lý do, `test_annotation_snapshot_id`, `test_manifest_hash`, `metric_config_hash` (LVL-CONS-019 P1-5). Hai kết quả dùng **snapshot nhãn khác nhau** → **không** gọi là so trực tiếp tới khi chấm lại cả hai trên cùng snapshot.
  - **"Mở một lần" = theo bản model phát hành** (S8, Andy chốt #158): mỗi bản model phát hành xem kết quả TEST một lần, ghi sổ. Nếu sau khi xem đã sửa model / prompt / quy trình theo kết quả đó → các lần chấm TEST sau ghi **"không còn độc lập"**. Lý do (Andy): *"Đây là cách theo dõi lịch sử thực tế của từng bản phát hành mà vẫn minh bạch về việc tái sử dụng TEST. Ghi sổ không khôi phục tính độc lập đã mất."*
- **Kiểm rò bằng code** trước mọi lần chấm / train: (1) một `unit_key` một tập; (2) một `image_sha256` một tập; (3) gold ⊂ `val`, holdout ⊂ `test`, nhãn train ⊂ `train`; (4) không cặp nào trong vùng đệm thời gian / độ giống vắt tập. Vi phạm → dừng.
- `ProjectStore`: Stage 1 lấy lô **chỉ từ `train`**; người gán gold **chỉ thấy `hold`**; `test` chỉ mở qua `read_for_scoring(role="holdout")`.

### 3.4 Báo cáo bắt buộc (trước khi dùng phép chia)
`projects/<project_id>/split/v<split_version>/split_report.json` (ngoài git; kèm `split_config_hash`, `events_snapshot_id`, hash sổ sự kiện, phiên bản thuật toán `split.py`):
- số đơn vị / nhóm / ảnh mỗi bể / tập; **bảng lớp × tập** (số đơn vị, số nhóm, số ảnh, số mask) tại snapshot nhãn ghi rõ (`definition_version` mỗi lớp); tỉ lệ thật so mục tiêu;
- số ảnh `excluded` theo từng lý do (vùng đệm thời gian / độ giống / `link_conflict` / trùng); mọi `split_transition` + lý do; `split_conflict` đang mở;
- mỗi lớp **ba trạng thái riêng** (LVL-CONS-019 P1-3): `gold_evaluation_status` · `test_evaluation_status` · `train_group_cv_status` (OK · REPORTABLE_LOW_N · SPLIT_INFEASIBLE · NOT_RUN). Kết quả `train_group_cv_status` **không** được dùng làm bằng chứng lớp đã kiểm định độc lập;
- cờ `class_not_present_in_test_domain`; dòng giới hạn S6 khi có TEST miền-mới.

### 3.5 Hydro (`hydro_sim`) — hai phép chia, gọi đúng tên
| Phép chia | Dùng cho | Ghi chú |
|---|---|---|
| **v0.2 Auto_Label** (train 2.514 / val 579 / test 790, LVL-DS-001) | **Chỉ hiệu chuẩn** EXP-001 T1 (tái lập số Auto_Label) | Lệch lớp (bent 6 / 1 / 8) → **không** dùng để kết luận theo lớp |
| **v0.3-LVL** (FID-009 bước B trên toàn bộ nhóm lỗi Hydro, phân tầng theo lớp) | Mô phỏng LineVue: gold / test / train theo lớp | Hydro **đã có nhãn** → làm bước B ngay; mức tiếp xúc ghi rõ (val / test cũ đã đọc ở Auto_Label) → gọi "holdout đã khoá", không phải "chưa từng thấy" |
**G-cân** (val + test v0.2) bỏ (trái kiểm rò 3).
**Câu bắt buộc trong báo cáo EXP-001 dùng v0.3-LVL** (LVL-CONS-019 M-3.2): *"Đây là tái phân tích / phân tầng lại dữ liệu đã tiếp xúc ở Auto_Label, không phải đánh giá trên holdout độc lập mới."* Hydro có 3 cáp → theo S6 chỉ khảo sát leave-one-domain-out, không giữ cáp nào làm TEST miền-mới.

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T1 | Không rò đơn vị | 1 đơn vị trải 5 ảnh ở 2 video → cùng bể / tập; nhóm liên thông cùng tập |
| T2 | Ổn định | Thêm lô mới → **0** ảnh cũ đổi tập; lớp mới đến sau → **0** đơn vị đã gán VAL / TEST đổi |
| T3 | Kiểm rò bắt lỗi | Ảnh trùng nội dung khác tên ở 2 tập; gold có ảnh `train`; nhãn train có ảnh `val`; cặp trong vùng đệm vắt tập → đều bị bắt |
| T4 | Phân tầng | Dữ liệu giả 7 lớp, lớp hiếm 4 đơn vị trong `hold` → VAL ≥ 1 và TEST ≥ 1; nhóm 2 lớp không bị tách; **phá thử**: bỏ phân tầng → lớp hiếm dồn một tập → test đỏ |
| T5 | Chuyển bể đúng luật | Trước lượt train đầu + đơn vị chưa vào lô Stage 1: chuyển `train` → `hold` được, có sự kiện; **đơn vị đã có `stage1_batch_ids`** → từ chối (kể cả trước lượt train đầu); sau lượt train: từ chối |
| T6 | `ProjectStore` chặn | Stage 1 xin ảnh `hold` / `test` → từ chối; người gán gold xin ảnh `train` → từ chối |
| T7 | Lớp ít đơn vị | Lớp giả 1 / 2 / 3 / 4 đơn vị trong `hold` → gold / TEST đúng bảng §3.2 (1/0, 1/1, 2/1, 2/2); cùng seed → cùng danh sách; nhóm 2 đơn vị cùng lớp không bị tách, số thật được báo; trạng thái `REPORTABLE_LOW_N` + số đơn vị + số nhóm |
| T8 | k-fold không chạm gold / TEST | Gọi group k-fold với danh sách có 1 ảnh `val` hoặc `test` → từ chối; mọi fold ⊂ `train` |
| T9 | Miền giữ lại + thứ tự | 4 miền giả: miền chọn theo luật → 100 % ảnh miền đó ở `test`, 0 ở `train` / `val`; hash 70 / 30 chỉ chạy trên 3 miền còn lại; 3 miền → không miền nào bị giữ hẳn; đổi kết quả model giả → miền chọn **không đổi**; lớp vắng trong miền TEST → cờ `class_not_present_in_test_domain` |
| T10 | Sự kiện TEST + cấu hình | `test_labeled` không tăng đếm lần dùng; `test_result_viewed` tăng đếm và có đủ 4 trường snapshot / hash; đổi một số trong khối `split:` → `split_config_hash` đổi và đòi `split_version` + 1; chạy lại không sinh lại `salt`; `similarity.calibrated: false` → vùng đệm độ giống không chạy, báo cáo ghi "tắt" |
| T11 | Liên thông phát hiện muộn | Lô 1: U-A → `train`, U-B → `hold`; lô 2 có ảnh chứa U-A + U-B → ảnh đó `excluded` (`link_conflict`), U-A / U-B **không đổi tập**, báo cáo đếm 1; U-C mới cùng ảnh với U-A → nhận bể của U-A; U-A + U-D cùng bể → gộp nhóm, không sự kiện xung đột; ảnh trùng `sha256` đã khoá ở 2 tập → `split_conflict`, kiểm rò từ chối chấm |
| T12 | Sổ sự kiện bất biến | Thêm `label_observed` cho lớp mới → **0** dòng cũ bị sửa (so hash từng dòng); bảng lớp × tập dựng lại từ sổ tại 2 snapshot cho 2 kết quả khác nhau đúng; sửa tay 1 dòng → chuỗi hash báo hỏng |
| T13 | Vùng đệm mọi ranh giới | Cùng video: khung `val` cách khung `test` 3 khung (buffer 5) → khung mới hơn `excluded` (`temporal_buffer`), vẫn được đếm trong báo cáo |
| T14 | Hydro | v0.3-LVL chạy thuần dữ liệu với `stratify_seed` đã khoá: bảng lớp × tập; bent strand ≥ 2 lỗi ở VAL và ≥ 2 ở TEST **nếu khả thi** dưới ràng buộc nhóm; không khả thi → `SPLIT_INFEASIBLE` + nguyên nhân, **không** phá nhóm, **không** đổi seed (LVL-CONS-019 P0-4); kiểm rò = 0 vi phạm |

## 5. Test / phép đo
- `tests/test_lvl_split.py` (T1–T13), dữ liệu giả, không cần GPU.
- T14 trên `hydro_sim` → `split_report.json` + bảng lớp × tập (đường dẫn §3.4), **trước** khi chạy lại GPU; chỉ khi kiểm rò đạt mới dùng cho EXP-001.

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | Tỉ lệ (OPN-05) | **70 / 15 / 15 theo SỐ ĐƠN VỊ của TỪNG LỚP** (RPT-022 Annex A), **không theo số khung**. Bước A: **~70 % bể TRAIN / ~30 % bể ĐÁNH GIÁ theo đơn vị**; bước B: **½ VAL / ½ TEST theo đơn vị của từng lớp**, TEST ≥ 1. Mặc định V3, khai lại trước lô đầu; số cuối chờ James / khách |
| Q2 | Hydro dùng phép chia nào? | **Đề xuất:** v0.2 chỉ để hiệu chuẩn T1; **v0.3-LVL phân tầng** cho mọi kết luận theo lớp → EXP-001 chấm lại 2B trên VAL mới (dữ liệu thô dùng lại được nếu ảnh VAL mới nằm trong 784 khung đã chạy — kiểm khi dựng) |
| Q3 | G-cân | **Bỏ** (trái luật 3 tập) |
| R1 | Khách không khai đơn vị độc lập (OPN-06) | Lùi video / lượt chụp + cảnh báo |
| R2 | Ảnh gần trùng khác đơn vị | Vùng đệm độ giống quanh TEST (§3.2); ngưỡng phải kiểm lại trên dữ liệu khách |
| R3 | Lớp quá hiếm cả dự án | REPORTABLE_LOW_N; kiểm định chéo theo nhóm **chỉ trên TRAIN** (§3.2b — v0.4 ghi "TRAIN + VAL" là sai: VAL = gold, SRS-CS-003); không kết luận theo lớp từ TEST. Minh hoạ độ bất định: 2 / 2 đơn vị trúng → KTC 95 % nhị thức chính xác ≈ 15,8 %–100 % (V0 tính lại) |
| Q5 | ✅ S7 — lớp < 5 đơn vị trong `hold` | **Andy chốt (#157)**: gold theo quy tắc chọn mẫu (không dồn mọi đơn vị), TEST được trống, `REPORTABLE_LOW_N` + số đơn vị / nhóm / kết quả / giới hạn; không tuyên bố tổng quát hoá (§3.2) |
| Q6 | ✅ S8 — "mở TEST một lần" | **Andy chốt (#158)**: theo **bản model phát hành**; sửa theo kết quả TEST → lần sau "không còn độc lập"; ghi sổ không khôi phục tính độc lập (§3.3) |
| Q8 | ✅ Liên thông phát hiện muộn (LVL-CONS-019 P0-1) | **Andy #161** theo cách Claude: cách ly ảnh `link_conflict`, không đổi tập; chỉ dừng khi nghi khai trùng vật (§3.1, T11) |
| Q9 | ✅ Số đơn vị gold cho lớp ít (LVL-CONS-019 P1-2) | **Andy #161** theo cách Claude: luật chung bước B, làm tròn về gold (bảng §3.2, T7) |
| Q7 | ✅ S6 — luật miền | **Andy đồng ý (#156)**: ≥ 4 miền giữ 1 miền làm TEST; 2–3 miền chỉ khảo sát leave-one-domain-out; ghi giới hạn nguyên văn Andy trong mọi báo cáo (§3.2b) |
| Q4 | Đánh giá tổng quát hoá theo gì? | ✅ **Andy chốt (#121, quyết định 26): theo MIỀN (domain), không theo lớp** — miền biết từ metadata lúc nhận; ~~≥ 2 miền~~ → **≥ 4 miền** giữ một miền làm TEST miền-mới ở bước A, 2–3 miền chỉ khảo sát (S6, Q7, §3.2b); hỏi khách trường `domain_key` lúc nhận |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản đầu — Andy #118; quyết định 21 |
| v0.2 | 2026-10-11 | Andy #119: bỏ 70 / 15 / 15 theo khung (lệch lớp — V1 CAL-FID-102 v0.2, CAL-RES-021); **chia hai bước**: A lúc nhận ảnh (bể TRAIN / ĐÁNH GIÁ theo hash đơn vị, chưa biết lớp) → B khi gán gold (phân tầng đa mục tiêu VAL / TEST theo lớp, thuật toán CAL-FID-102 v0.3); chuyển bể chỉ trước lượt train đầu; vùng đệm thời gian + độ giống; Hydro: v0.2 chỉ hiệu chuẩn, v0.3-LVL cho kết luận theo lớp; T4–T7 |
| v0.3 | 2026-10-11 | Andy #120 (đọc thêm CAL-RPT-022 v1.1 + CAL-DSC-001): §2.1 bài học (rò do đơn vị chia; 70 / 15 / 15 theo đơn vị trong từng lớp; chữa rò ≠ chữa thiếu; trong miền vs site mới; dữ liệu cần xin khách); §3.0 metadata lúc nhận; bể A × bước B = 70 / 15 / 15 theo đơn vị mỗi lớp, cân theo lớp có mặt; §3.2b ba giao thức đánh giá; Q1 sửa, Q4 mới |
| v0.4 | 2026-10-11 | Andy #121 (quyết định 26): đánh giá tổng quát hoá **theo miền** (domain_key, biết từ metadata, không cần nhãn), quyết ở bước A; §3.2b viết lại (trong miền / miền mới / k-fold); Q4 chốt |
| v0.5 | 2026-10-11 | LVL-CONS-016 / 017 / 018 §3.1 (S1–S9), Andy #156: S1 ngưỡng chọn trên dev (§2.1); S2 khối `split:` + `split_config_hash`; S3 ba loại tiếp xúc + chỉ chuyển đơn vị chưa vào lô Stage 1 (T5); S4 **sửa lỗi k-fold "TRAIN + VAL" → chỉ TRAIN** (R3, §3.2b, T8); S5 70 / 15 / 15 là mục tiêu, báo lệch lớp đến sau; S6 luật miền ≥ 4 / 2–3 + giới hạn nguyên văn Andy (T9); S7 lớp < 5 đơn vị — gold theo quy tắc chọn mẫu, TEST được trống (Andy #157); S8 sự kiện `test_labeled` / `test_result_viewed`, "một lần" theo bản model phát hành (Andy #158, T10); S9 hiệu chỉnh ngưỡng đệm độ giống, chưa hiệu chỉnh → tắt |
| v0.6 | 2026-10-11 | LVL-CONS-019 (GPT đánh giá v0.5), Andy #161 "ok viết v0.6": **P0-1** nhóm liên thông có khoá nhóm; liên thông muộn → cách ly ảnh `link_conflict`, không đổi tập; nghi khai trùng → `split_conflict` dừng + phiên bản split mới (T11). **P0-2** thứ tự duy nhất: khoá miền TEST → hash trên miền còn lại → bước B; tỉ lệ toàn dự án chỉ báo (T9). **P0-3** manifest → sổ sự kiện chỉ nối thêm (`split_assignment`, `label_observed`, `stage1_batch`, `split_transition`, `excluded`, `split_conflict`, sự kiện TEST); trạng thái dựng lại theo snapshot (T12). **P0-4** T14 Hydro: 2 / 2 nếu khả thi, không thì `SPLIT_INFEASIBLE`. P1: miền nhiều chiều + `holdout_domain` + cờ lớp vắng + miền đến sau; luật gold lớp ít = bước B làm tròn về gold (T7); 3 trạng thái gold / TEST / train-CV; vùng đệm thời gian mọi ranh giới (T13); sự kiện TEST có snapshot / hash; vòng đời salt / seed, hash cấu hình chuẩn hoá, `split_version`; ảnh trùng; nơi lưu báo cáo; ghi chú gold không phải ước lượng độc lập (§1); câu bắt buộc EXP-001 Hydro (§3.5). Đánh số test lại T1–T14 |
| v1.0 | 2026-10-11 | **APPROVED** — Andy #162 "vậy xong nhé" + #163 "làm hết viết code những file đã duyệt" (sau v0.6). Nội dung như v0.6. PA-013 đóng: Q1 tỉ lệ mục tiêu 70 / 30 → ½ / ½ theo đơn vị, khai được · Q2 Hydro dùng v0.3-LVL cho kết luận theo lớp, v0.2 chỉ hiệu chuẩn · Q3 bỏ G-cân |
| v1.1 | 2026-10-17 | **APPROVED** — theo Andy #552 (FID-003 v2.1: gold chỉ gồm khung có lỗi): bước A thêm **luật theo nhãn** `force_pool` — nhóm mà **mọi** ảnh mang `force_pool` (LineVue: ảnh `good` → `train`) vào thẳng bể đó, `assigned_by = label_rule`; nhóm trộn ảnh có / không cờ → hash như cũ; miền giữ lại làm TEST vẫn ưu tiên. Code `lvl.split.Splitter.ingest` + test `test_good_units_never_in_hold` |
