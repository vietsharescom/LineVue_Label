# LVL-FID-001 — Hợp đồng lớp + cấu hình dự án (áp cho Hydro)
ID: LVL-FID-001 | Version: v0.2 | Status: DRAFT | Date: 2026-10-11
Truy vết: SRS-G0-001, SRS-G0-002, SRS-G0-004, SRS-G0-010
Owner: Andy Phan | Author: Claude | Làm ở: LVL `config/projects/` (chỉ cấu hình) | CAL: CALREQ-001 → CAL-FID-114 (nạp cấu hình + trạng thái lớp) | Jira: LVL-12

## 1. Mục tiêu (1–2 câu)
Định nghĩa **một khuôn cấu hình dự án có hợp đồng lớp** (chuẩn lớp (a) + gold (b) + luật chấm (c), CAL-RPT-025 §1.2, Andy duyệt §8 câu 1) và **điền nó cho Hydro (CableInspect-AD)** — để mọi bước sau (gold, làn tìm vật, cổng good-enough) đọc cùng một nguồn, không phải hỏi lại "lớp này là gì, chấm thế nào".

## 2. Phạm vi — làm / không làm
**Làm (ở LVL, chỉ cấu hình — SRS-NFR-005, RPT-025 §8 câu 10 + 15: LVL không chứa code sản phẩm):**
1. Khuôn trường (schema) v0.1 của **cấu hình dự án** + **hợp đồng lớp**, ghi ở §3 của FID này.
2. Tệp `config/projects/hydro.yaml`: 1 dự án, 7 lớp, trạng thái mọi lớp = `COLD`.
3. Test LVL `tests/test_project_config.py`: tệp đủ trường bắt buộc; 7 lớp khớp đúng `categories` của dữ liệu gốc; ô chưa chốt phải ghi `TBD` + mã câu hỏi (không được để trống / không bịa số); anchors không trỏ vào gold (SRS-G0-104, kiểm khi có).
4. Đăng ký `config/projects/` ở AIMS_MANUAL §6; thiết kế vào SOFTWARE_ARCHITECTURE §5.1; cột FID ở SRS §3 (khi DONE).

**Không làm (nằm ở FID / CALREQ khác):**
- Code nạp cấu hình, máy trạng thái COLD → STAGE 1 → STAGE 2 → **CAL** (CALREQ-001 → CAL-FID-114). LVL chỉ khai trạng thái.
- Dựng gold-dev / gold-lock, nhật ký đọc gold → CALREQ-003 (SRS-G0-102, 103).
- Tạo phiên bản khi đổi định nghĩa lớp (SRS-G0-003) — FID-001 chỉ có trường `version`; quy tắc tăng version + giữ version trên nhãn cũ để FID sau.
- Chọn anchors, viết prompt thật, chốt ngưỡng good-enough → G0_TRIAL (FID sau), cần số đo trên gold-dev.

## 3. Cách làm (đầu vào → xử lý → đầu ra)
**Đầu vào (đọc tại chỗ, không chép — SRS-G0-010):**
| Nguồn | Dùng cho | Mức |
|---|---|---|
| `D:\Auto_Label\data\raw\CableInspect-AD\cable_1…3.json` — `categories` 7 lớp (id 1 broken strand · 2 welded strand · 3 bent strand · 4 long scratch · 5 crushed · 6 spaced strand · 7 deposit); 3.864 nhãn (1.780 + 1.094 + 990), mỗi nhãn có `attributes.gradation / rotation / anomaly_id` | tên lớp, id, khoá đơn vị độc lập | V0 (đọc 2026-10-11) |
| CAL-DSC-001 §5.2 (Table S1, Hydro-Québec, trang 34 paper) @ `3478f70` | định nghĩa + mức độ theo từng lớp (thang mức độ **riêng từng lớp**, không dùng chung) | V1 |
| CAL-DSC-001 §5.4 | đơn vị độc lập = `anomaly_id` (193 lỗi vật lý: 76 + 66 + 51) | V1 |
| CAL-RPT-025 §1.2 | nội dung (a) (b) (c), gold-dev / gold-lock | Andy duyệt §8 câu 1 |
| CAL GOV-004, FID-601, FID-611 (CAL_REFERENCES) | luật chấm (c): đơn vị lỗi vật lý, mask theo hình dạng, mức bằng chứng | V1 tên tài liệu; số ngưỡng chưa đọc |

**Khuôn trường v0.1 (đầu ra = `config/projects/hydro.yaml`):**
```yaml
project:
  pid: hydro                      # khoá dự án (CALREQ-005 sẽ dùng để chặn đọc chéo)
  name: Hydro CableInspect-AD
  schema_version: 0.1             # = version khuôn này
  data_policy: public             # public | on-prem (SRS-G0-001, G0-107)
  data_licence: CC BY-NC-SA 4.0   # chỉ thông tin (Andy 10/10: không gate)
  data_channel: "nhận qua Kinectrics"
  data_root: D:\Auto_Label\data\raw\CableInspect-AD   # đọc tại chỗ qua CAL_REFERENCES
  cal_ref: 3478f70                # commit CAL tham chiếu
  independence_unit: anomaly_id   # chia gold / lô / train theo đơn vị này (SRS-G0-006)
classes:
  - id: 1
    name: broken strand           # đúng chuỗi trong categories của dữ liệu
    version: 1
    state: COLD                   # COLD | STAGE1 | STAGE2 (SRS-G0-004)
    standard:                     # (a) chuẩn lớp — SRS-G0-002
      source: CAL-DSC-001 §5.2 (Table S1)
      definition: "<1 câu từ Table S1>"
      grades:                     # thang RIÊNG lớp này
        - {name: partial,   definition: "Sợi bị biến dạng nhưng vẫn còn nối"}
        - {name: complete,  definition: "Sợi đứt hoàn toàn nhưng vẫn còn tại chỗ"}
        - {name: extracted, definition: "Sợi đứt và có phần lòi ra ngoài cáp"}
      distinguish_from: TBD (Q-02)
      shape_group: TBD (Q-03)     # block | elongated
      anchors: []                 # chọn ở G0_TRIAL; KHÔNG lấy từ gold
      prompts: []                 # có version, chọn trên anchors (SRS-G0-108)
    gold:                         # (b) — SRS-G0-101/102
      source: "CAL holdout v0.3 (FID-102 §12)"
      unit: anomaly_id
      dev: TBD (CALREQ-003)
      lock: TBD (CALREQ-003)
      sha256: TBD
    scoring:                      # (c) — SRS-G0-110/111, chốt TRƯỚC khi chấm
      unit: physical_defect       # 1 anomaly_id = 1 lỗi (GOV-004)
      metrics: [recall_per_defect, false_positives_per_image, mask_iou_by_shape]
      good_enough: TBD (Q-04 / OPN-04)
      outcomes: [PASS, FAIL, INCONCLUSIVE]
  # … 6 lớp còn lại cùng khuôn, định nghĩa + grades lấy đúng Table S1
```
Định nghĩa lớp và mức độ lấy **nguyên văn bản dịch** ở CAL-DSC-001 §5.2; không thêm ngưỡng mm (paper không có — §5.6 CAL-DSC-001).

## 4. Tiêu chí đạt (chốt TRƯỚC khi làm; đếm được)
| # | Tiêu chí | Đếm bằng |
|---|---|---|
| T1 | `hydro.yaml` có đủ mọi trường bắt buộc của khuôn §3 ở cả 7 lớp | test, 0 thiếu |
| T2 | 7 lớp (id + name) khớp **đúng** `categories` của cả 3 tệp `cable_N.json` | test đọc dữ liệu gốc, 7 / 7 |
| T3 | Mỗi lớp có `grades` đúng số mức Table S1 (welded 3, broken 3, 5 lớp còn lại 2) | test, 7 / 7 |
| T4 | Không ô nào để trống: chưa chốt → `TBD (<mã câu hỏi / CALREQ>)` | test, 0 ô trống |
| T5 | `python -m pytest tests -q` xanh + check_docs 0 vi phạm | lệnh |

## 5. Test / phép đo
- `tests/test_project_config.py`: T1–T4, kèm **canary** (bản giả thiếu trường / sai tên lớp / ô trống → test phải bắt được, AIMS_MANUAL §8.2 O09).
- Không có phép đo mô hình → không mở LVL-EXP.

## 6. Rủi ro + câu hỏi cho Andy (khuyến nghị in đậm)
| Mã | Câu hỏi | Khuyến nghị |
|---|---|---|
| Q-01 | Định dạng tệp: YAML (giống `config/run.production.yaml` của CAL) cần thêm thư viện `pyyaml` (licence MIT, V2) vào `requirements.txt`; hay JSON (không thêm gì)? | **YAML** — cùng định dạng CAL sẽ nạp; thêm `pyyaml` cần Andy duyệt (L4 licence) |
| Q-02 | `distinguish_from` (phân biệt lớp gần, vd spaced ↔ bent strand): Table S1 không ghi. Để `TBD` tới G0_TRIAL, hay Claude đề xuất từ CAL-DSC-001 + ảnh mẫu (V3, Andy duyệt)? | **Để TBD**, đề xuất ở G0_TRIAL |
| Q-03 | `shape_group` (khối / mảnh-dài) quyết làn mask (SRS-G0-106: lớp mảnh-dài không tự mask bằng SAM ở cold start). **Đã đọc nguồn CAL (v0.2, V0 = đo ở CAL):** IoU SAM 2 theo lớp trên 101 mask val (CLM-184): welded 0,79 · deposit 0,83 · broken 0,78 · crushed 0,61 · spaced 0,55 · bent 0,53 · **long scratch 0,32**; long scratch hỏng vì vết mảnh chạy dọc sợi → SAM 2 tô cả thân cáp, dự đoán rộng gấp 9–36 lần (CLM-163), thêm điểm dọc trục cũng không cứu (CLM-164). CAL-EXP-063 chia "lỗi dài / gọn" **theo từng lỗi**, không theo lớp (CLM-281: 28 lỗi dài). | **Đề xuất:** `long scratch` = **elongated** (có bằng chứng); `welded`, `deposit`, `broken`, `crushed` = **block**; `spaced`, `bent` = **TBD** (IoU vừa, hình dạng thay đổi theo lỗi). Thêm trường tuỳ chọn `shape_override` theo từng lỗi về sau (vì CAL thấy hình dạng khác nhau ngay trong một lớp) — Andy chốt |
| Q-04 | Ngưỡng good-enough theo lớp (OPN-04, chưa có). Để `TBD` hay đặt **khởi điểm** theo nguyên tắc CAL-DSC-001 §5 "luôn có khởi điểm, hiệu chỉnh dần"? | **TBD ở FID-001**; khởi điểm chốt ở FID G0_TRIAL kèm số đo gold-dev |
| Q-05 | Một tệp `hydro.yaml` (7 lớp) hay một tệp / lớp (`config/projects/hydro/classes/*.yaml`, dễ thêm lớp lúc khác nhau — SRS-G0-004)? | **Một tệp** cho v0.1 (7 lớp vào cùng lúc); tách khi có lớp vào muộn |
Rủi ro: khuôn LVL lệch với cái CAL-FID-114 sẽ nạp → **gửi khuôn §3 kèm CALREQ-001** để CAL dùng làm đầu vào, không tự thiết kế lại.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản nháp đầu (Andy: "viết bản nháp FID-001") |
| v0.2 | 2026-10-11 | Q-03: đọc CLM-163 / 164 / 184 / 281 (CAL @ `3478f70`) → đề xuất shape_group theo bằng chứng (Andy: "tiếp tục theo thứ tự ưu tiên") |
