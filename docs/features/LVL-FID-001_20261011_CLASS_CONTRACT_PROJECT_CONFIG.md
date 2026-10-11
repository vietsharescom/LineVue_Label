# LVL-FID-001 — Hợp đồng lớp + cấu hình dự án (khuôn chung cho mọi khách; Hydro = bản mô phỏng)
ID: LVL-FID-001 | Version: v0.12 | Status: DRAFT | Date: 2026-10-11
Truy vết: SRS-G0-001, SRS-G0-002, SRS-G0-004, SRS-G0-010, SRS-G0-101
Owner: Andy Phan | Author: Claude | Làm ở: LVL `config/projects/` (chỉ cấu hình) | CAL: CALREQ-001 → CAL-FID-114 (nạp cấu hình + trạng thái lớp) | Jira: LVL-12

## 1. Mục tiêu (1–2 câu)
Định nghĩa **khuôn cấu hình dự án có hợp đồng lớp** (chuẩn lớp (a) + gold (b) + luật chấm (c) — CAL-RPT-025 §1.2, Andy duyệt §8 câu 1) **dùng được cho khách bất kỳ, kể cả khách đến với 0 nhãn**; rồi điền một bản **mô phỏng** bằng Hydro để thử pipeline cold start và chấm bằng nhãn chuyên gia có sẵn.

**Nguyên tắc (Andy 2026-10-11):**
1. **Chỉ khai đúng thứ đề bài yêu cầu.** Bước 1 của slide là *"type, anchors, prompts"* — lớp mô tả bằng ngôn ngữ cho VLM (`docs/records/source/261007_NEWPIPELINE.md`:36, V1); bảng so sánh ghi Hydro dùng *"S1 table"*, LineVue dùng *"Gold set riêng từng khách"* (`docs/records/source/PIPELINE LINEVUE.md`:49, V1). → chuẩn lớp (a) **tối thiểu = type + anchors + prompts**; không đòi bảng định nghĩa / technical specification kiểu Table S1.
2. **Không trường nào đòi nhãn có sẵn** — khách mới đến với 0 hoặc rất ít nhãn (SRS §1). **Khách LineVue thật không có `anomaly_id` và không có thang mức độ như Hydro** (A, Andy 2026-10-11; SRS v1.1 OPN-06, OPN-08).
3. **Hydro chỉ là dataset thử** — *"Having ground truth already, can use that to do evaluation"* (James 16/09, SRS §1). Bản mô phỏng **chỉ dùng thứ khách thật sẽ có** (tên lớp + vài ảnh mẫu); nhãn có sẵn **chỉ cho gold (b) và chấm**; Table S1 chỉ ghi để truy nguồn, pipeline không đọc — nếu không, mô phỏng "giàu" hơn khách thật và kết quả lạc quan giả (bài học CA-003).
4. **FID-001 không suy luận** (Andy, Q-02): trường cần số đo / ảnh thật để quyết (phân biệt lớp, ngưỡng) để `TBD`, quyết ở G0_TRIAL. **Không khai nhóm hình dạng trong hợp đồng lớp** (Andy, Q-03 v0.10): khách không khai được, và dài / gọn khác nhau ngay trong một lớp (CLM-281) → làn mask theo lớp là **kết quả đo** ở G0_TRIAL (SRS-G0-106), không phải đầu vào.

## 2. Phạm vi — làm / không làm
**Làm (ở LVL, chỉ cấu hình — SRS-NFR-005, RPT-025 §8 câu 10 + 15: LVL không chứa code sản phẩm):**
1. **Khuôn chung** `config/projects/_TEMPLATE.yaml`: mọi trường, ai điền, bắt buộc hay tuỳ chọn (§3a). Không chứa chữ nào riêng Hydro. Bố cục "một tệp / dự án" là **tạm thời cho mô phỏng Hydro** (Q-05); khách thật có lớp vào muộn → chuyển "một tệp / lớp" bằng FID riêng.
2. **Bản mô phỏng** `config/projects/hydro.yaml` (`mode: simulation`) — §3b.
3. Test LVL `tests/test_project_config.py`: luật chung áp cho **mọi** tệp dự án; kiểm riêng chế độ mô phỏng chỉ chạy khi `mode: simulation`; rủi ro YAML; licence gate (§4).
4. `requirements.txt` thêm `pyyaml` kèm dòng licence; đăng ký `config/projects/` ở AIMS_MANUAL §6; thiết kế vào SOFTWARE_ARCHITECTURE §5.1; cột FID ở SRS §3 (khi DONE).

**Không làm (FID / CALREQ / EXP khác):**
- Code nạp cấu hình, máy trạng thái COLD → STAGE 1 → STAGE 2 → **CAL** (CALREQ-001 → CAL-FID-114). LVL chỉ khai trạng thái.
- Dựng gold-dev / gold-lock, nhật ký đọc gold → CALREQ-003 (SRS-G0-102, 103).
- Quy tắc tăng version khi đổi định nghĩa lớp (SRS-G0-003) — ở đây chỉ có trường `version`.
- Chọn anchors thật, viết prompt, quyết phân biệt lớp → G0_TRIAL (FID / EXP sau), cần số đo trên gold-dev.
- **Ngưỡng good-enough theo lớp** (Andy, Q-04 v0.11): slide có bước "good enough?" (*"Score the drafts on the gold set"*) nhưng **không cho ngưỡng**; ngưỡng phụ thuộc khách thật (OPN-04) và số đo thật trên gold-dev → Andy / khách chốt ở G0_TRIAL **sau khi có số đo, trước lần chấm dùng để quyết định** (SRS-G0-110); ghi vào lớp kèm mã LVL-EXP + người chốt.
- **Làn mask theo lớp** (SAM 2 / SAM 3 / không tự động mask — SRS-G0-106): G0_TRIAL đo trên gold-dev rồi **thêm trường `mask_lane` vào lớp kèm mã LVL-EXP làm nguồn** (giá trị đo, không suy luận). Chấm mask "theo hình dạng" (SRS-G0-110) dùng hình dạng **từng lỗi** tính từ mask (vd tỉ lệ dài / rộng), không cần nhãn hình dạng theo lớp.
- **Thí nghiệm đáng làm ở G0_TRIAL (ghi để không mất):** prompt chỉ có tên lớp so với prompt có mô tả kiểu Table S1, trên Hydro → đo một mô tả lớp tốt đáng giá bao nhiêu, để biết có nên xin khách viết mô tả. Là LVL-EXP, không phải cấu hình.

## 3. Cách làm
### 3a. Khuôn chung — trường, ai điền, có cần nhãn sẵn không
| Trường | Ai điền | Bắt buộc | Cần nhãn có sẵn? | Nguồn yêu cầu |
|---|---|---|---|---|
| `project.pid`, `name` | Claude (Andy duyệt) | có | không | SRS-G0-001; `pid` cho CALREQ-005 chặn đọc chéo |
| `project.mode` | Andy | có | không | `customer` (khách thật) \| `simulation` (dataset thử có đáp án) |
| `project.data_policy` | Andy / khách | có | không | `public` \| `on-prem` (SRS-G0-001, G0-107) |
| `project.data_licence`, `data_source` (đường dẫn + kênh nhận) | Andy / khách | có | không | SRS-G0-001, NFR-004 |
| `project.independence_unit` | **khách khai**; không có → mặc định Q-06 | có | không | SRS-G0-005, 006; OPN-08 |
| `project.existing_labels` | Andy | **tuỳ chọn** — chỉ khi có | — | chỉ dùng cho gold + chấm (mô phỏng); pipeline không dùng để định nghĩa lớp |
| `classes[].type` (tên lớp), `version`, `state` | khách đặt tên; `state` bắt đầu `COLD` | có | không | slide "type"; SRS-G0-002, 004 |
| `classes[].anchors` (ảnh mẫu khách đưa) | **khách** | có trước khi vào G0_TRIAL | không (ảnh, không cần nhãn đầy đủ) | slide "anchors"; SRS-G0-104: không lấy từ gold |
| `classes[].prompts` | Claude, có version, chọn trên anchors | tuỳ chọn ở COLD | không | slide "prompts"; SRS-G0-108 |
| `classes[].definition` | khách tự viết **nếu có** (1–2 câu) | **tuỳ chọn** | không | — |
| `classes[].distinguish_from` | — | có, **`TBD (G0_TRIAL)`** | không | Andy Q-02 |
| `classes[].reference` | Claude | **tuỳ chọn**, chỉ truy nguồn — **pipeline không đọc** | — | vd Hydro: Table S1 |
| `gold.labelled_by` (người có thẩm quyền của khách), `target_size`, `dev`, `lock`, `sha256` | khách gán; Claude ghi | có (được `TBD`) | **gold do người gán mới** — không phải nhãn có sẵn | SRS-G0-101, 102 |
| `scoring.unit` (= `independence_unit`), `metrics`, `outcomes` (PASS / FAIL / INCONCLUSIVE) | Claude đề xuất, Andy chốt **trước** khi chấm | có | không | SRS-G0-110, 111 |
Ô chưa chốt ghi `TBD (<mã câu hỏi / G0_TRIAL / CALREQ>)`, không để trống, không bịa số. **Không có trường thang mức độ** (khách LineVue không có — A), **nhóm hình dạng** (Q-03) và **ngưỡng good-enough** (Q-04). Trường do G0_TRIAL đo / chốt (vd `mask_lane`, ngưỡng) thêm sau, mỗi giá trị kèm mã LVL-EXP (+ người chốt với ngưỡng).

### 3b. Bản mô phỏng Hydro — chỉ dùng thứ khách thật sẽ có
| Trường khuôn | Hydro (`mode: simulation`) | Mức |
|---|---|---|
| `data_policy`, `data_licence`, `data_source` | `public`; CC BY-NC-SA 4.0 (chỉ thông tin — Andy 10/10); `D:\Auto_Label\data\raw\CableInspect-AD\`, nhận qua Kinectrics (qua CAL_REFERENCES, không chép — SRS-G0-010) | V0 / A |
| `independence_unit` | "lỗi vật lý" = `anomaly_id` (193 lỗi: 76 + 66 + 51) — Hydro có sẵn; khách LineVue không có (A) → kết quả mô phỏng ghi rõ đã chia theo đơn vị **tốt hơn** khách thật | V1 CAL-DSC-001 §5.4 |
| `classes[].type` | **7 tên lớp** của dữ liệu (`broken strand`, `welded strand`, `bent strand`, `long scratch`, `crushed`, `spaced strand`, `deposit`) — đóng vai "khách đặt tên lớp" | V0 `cable_1…3.json` |
| `classes[].anchors` | mô phỏng "khách đưa vài ảnh mẫu" = vài ảnh từ phần **không phải gold** (như tập support k-shot của CAL, `support.ks` trong `run.production.yaml`); cách chọn → G0_TRIAL | V0 cấu hình CAL |
| `classes[].definition` | **để trống** — khách thật không có; không chép Table S1 | Andy 2026-10-11 |
| `classes[].reference` | `CAL-DSC-001 §5.2 (Table S1)` — chỉ truy nguồn, pipeline không đọc | V1 |
| `distinguish_from` | `TBD (G0_TRIAL)` | Andy Q-02 |
| `existing_labels` | `cable_1…3.json` — 3.864 nhãn (1.780 + 1.094 + 990); **chỉ cho gold + chấm** | V0 (đọc 2026-10-11) |
| `gold` | mô phỏng "khách gán gold" = nhãn chuyên gia trên holdout v0.3 (FID-102 §12); chia dev / lock → CALREQ-003 | V1 |
Bản mô phỏng **được biết trước đáp án** và có đơn vị độc lập tốt hơn khách thật — kết quả trên Hydro chỉ nói pipeline chạy đúng và đạt bao nhiêu khi đầu vào chỉ có tên lớp + ảnh mẫu; không nói khuôn đã đủ cho mọi khách.

## 4. Tiêu chí đạt (chốt TRƯỚC khi làm; đếm được)
| # | Tiêu chí | Đếm bằng |
|---|---|---|
| T1 | `_TEMPLATE.yaml` có đủ mọi trường §3a; mỗi trường bắt buộc có giá trị hoặc `TBD (<mã>)` | test, 0 thiếu |
| T2 | **Khuôn không phụ thuộc Hydro / nhãn sẵn:** `_TEMPLATE.yaml` không chứa chữ riêng Hydro (vd `anomaly_id`, `CableInspect`, tên 7 lớp); không có trường thang mức độ, nhóm hình dạng, ngưỡng good-enough; một tệp dự án **không có** `existing_labels` và không có `definition` vẫn qua kiểm | test (canary: bản giả có `anomaly_id` / `grades` / `shape_group` / `good_enough` trong khuôn → phải bắt) |
| T3 | `hydro.yaml` qua **cùng** luật chung như mọi dự án | test |
| T4 | Chỉ khi `mode: simulation`: (a) `type` của 7 lớp khớp `categories` của `existing_labels`; (b) **`definition` để trống** — không mang thông tin khách thật không có | test đọc dữ liệu gốc, 7 / 7 (canary: chép một câu Table S1 vào `definition` → phải bắt) |
| T5 | `python -m pytest tests -q` xanh + check_docs 0 vi phạm | lệnh |
| T6 | **Rủi ro YAML có canary** (điều kiện Andy, Q-01): nạp bằng `yaml.safe_load` (không `yaml.load`); bắt (a) giá trị bị tự đổi kiểu — `on / off / yes / no` ở trường chữ thành true / false; (b) khoá trùng (YAML im lặng lấy khoá sau); (c) thụt lề sai làm mất trường; (d) tab trong tệp | test, mỗi rủi ro 1 canary phải bắt |
| T7 | **Licence gate**: mỗi dòng `requirements.txt` có ghi licence + ngày đọc (vd `pyyaml>=6.0  # MIT, đọc LICENSE 2026-10-11`); thư viện không ghi licence → test đỏ (SRS-NFR-004, AIMS L4) | test + canary (dòng thiếu licence → phải bắt) |
| T8 | **check_docs**: `config/projects/` đăng ký ở AIMS_MANUAL §6 (không mồ côi); FID-001 ghi ở cột FID SRS §3 khi DONE | check_docs 0 vi phạm |

## 5. Test / phép đo
- `tests/test_project_config.py`: T1–T4 + T6 (rủi ro YAML) + T7 (licence gate), kèm **canary** cho từng luật (thiếu trường, ô trống, khuôn lẫn chữ Hydro / thang mức độ, `definition` ở mô phỏng chép từ Table S1, tên lớp sai ở mô phỏng, YAML đổi kiểu / khoá trùng / thụt lề / tab, dòng requirements thiếu licence → phải bắt được; AIMS_MANUAL §8.2 O09).
- Không có phép đo mô hình → không mở LVL-EXP (thí nghiệm "tên lớp vs mô tả" ở §2 thuộc G0_TRIAL).

## 6. Rủi ro + câu hỏi cho Andy (khuyến nghị in đậm)
| Mã | Câu hỏi | Khuyến nghị / trả lời |
|---|---|---|
| Q-01 | Định dạng: YAML hay JSON? | **TRẢ LỜI — Andy 2026-10-11: YAML.** Lý do: đồng nhất với CAL (`cli.py -c config.yaml`, V0), hỗ trợ comment, phù hợp cấu hình nhiều lớp, phù hợp tài liệu ISO. **Điều kiện:** kiểm soát rủi ro YAML bằng test canary (T6) + licence gate (T7) + check_docs (T8). Thư viện: **PyYAML 6.0.3, MIT** (V0 — metadata + `pyyaml-6.0.3.dist-info/licenses/LICENSE`, đã cài trên máy) → thêm vào `requirements.txt` kèm dòng licence |
| Q-02 | `distinguish_from` | **TRẢ LỜI — Andy 2026-10-11: phải để `TBD`.** Lý do: Table S1 không có; khách thật chưa có; FID-001 không được suy luận; phân biệt lớp phải dựa trên số đo và ảnh thật ở G0_TRIAL. → mọi lớp (cả Hydro) ghi `distinguish_from: TBD (G0_TRIAL)` |
| Q-03 | `shape_group` | **TRẢ LỜI — Andy 2026-10-11 ("ok" v0.10): BỎ khỏi khuôn.** Slide không có; khách không khai được; dài / gọn khác nhau ngay trong một lớp (CLM-281) nên nhãn theo lớp sai với một phần lỗi; để TBD mãi là trường chết. Điều SRS-G0-106 cần là **làn mask theo lớp** → G0_TRIAL đo trên gold-dev, thêm `mask_lane` + mã LVL-EXP; SRS-G0-110 chấm theo hình dạng **từng lỗi** từ mask. Bằng chứng CAL giữ để dùng ở G0_TRIAL (V0, đo ở CAL): IoU SAM 2 theo lớp trên 101 mask val (CLM-184) welded 0,79 · deposit 0,83 · broken 0,78 · crushed 0,61 · spaced 0,55 · bent 0,53 · long scratch 0,32; vết mảnh dọc sợi → SAM 2 tô cả thân cáp (CLM-163, 164); dài / gọn khác nhau ngay trong một lớp (CLM-281) |
| Q-04 | Ngưỡng good-enough theo lớp (OPN-04) | **TRẢ LỜI — Andy 2026-10-11 ("ok" v0.11): BỎ khỏi khuôn FID-001.** Good-enough phụ thuộc khách thật và số đo thật trên gold-dev; đề bài không cho ngưỡng (chỉ có bước quyết định "good enough?"). Khuôn chỉ giữ cách chấm (`unit`, `metrics`, `outcomes`); ngưỡng chốt ở G0_TRIAL (§2) |
| Q-05 | Bố cục tệp | **TRẢ LỜI — Andy 2026-10-11:** "một tệp / dự án" (`_TEMPLATE.yaml` + `hydro.yaml` chứa 7 lớp) là **quyết định tạm thời cho mô phỏng Hydro**, không phải chuẩn bắt buộc cho khách thật — hợp lý vì Hydro có 7 lớp cố định và đề bài không yêu cầu cấu trúc phức tạp. **Rủi ro:** khách thật có thể thêm lớp muộn, và khó test khi có 20–30 lớp. **Luật:** khi khách thật có lớp vào muộn, LVL **phải chuyển sang "một tệp / lớp"** (vd `config/projects/<pid>/project.yaml` + `classes/<type>.yaml`) để đáp ứng SRS-G0-003 (version lớp), SRS-G0-004 (lớp vào lúc khác nhau, trạng thái riêng) và lineage (ISO 9001 §7.5) — làm bằng FID riêng, có NAME_MAP khi đổi tên tệp |
| Q-06 | Đơn vị độc lập của khách thật | **Andy (A, 2026-10-11): khách LineVue thật không có `anomaly_id` và không có thang mức độ như Hydro** → đã thêm **OPN-08** vào SRS v1.1, ghi vào OPN-06. **OPN-08** (gửi James cùng TP-001), lời Andy: *"Khách thật có đơn vị độc lập không? Nếu không có, dùng đơn vị nào để chia gold / train / lô?"* (kèm ví dụ: mã lỗi, số serial, vị trí; ảnh từ video hay chụp rời). **Mặc định khi khách không trả lời được (V3), chọn mức chặt nhất dữ liệu cho phép:** (1) mã khách ghi sẵn → (2) **lượt chụp / tệp video** (cả video / phiên là một khối) → (3) **cụm ảnh gần trùng** (so ảnh, như CAL CT-014); luôn gom thêm ảnh gần trùng **giữa** các khối. **Không bao giờ** chia theo từng ảnh lẻ khi ảnh từ video (SRS-G0-006). **Đã làm** (SRS v1.1); khách LineVue dùng mặc định 3 mức trên cho tới khi James trả lời |
Rủi ro: khuôn LVL lệch với cái CAL-FID-114 sẽ nạp → **gửi khuôn §3a kèm CALREQ-001** để CAL dùng làm đầu vào, không tự thiết kế lại. **SRS-G0-002 phải sửa theo khuôn này** (bỏ "kiểu Table S1", bỏ bắt buộc định nghĩa / mức độ) → SRS v2.0 DRAFT, Andy duyệt lại.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản nháp đầu (Andy: "viết bản nháp FID-001") |
| v0.2 | 2026-10-11 | Q-03: đọc CLM-163 / 164 / 184 / 281 (CAL @ `3478f70`) → đề xuất shape_group theo bằng chứng (Andy: "tiếp tục theo thứ tự ưu tiên") |
| v0.3 | 2026-10-11 | **Tách khuôn chung / bản mô phỏng Hydro** — Andy: "data vào bất cứ loại nào, làm gì có thông tin như Hydro? … tại sao FID-001 lại dùng Hydro để lấy categories, anomaly_id, gradation" → "sửa". Khuôn không đòi nhãn có sẵn; `grades` tuỳ chọn; `independence_unit` khách khai; `existing_labels` chỉ cho mô phỏng (gold + chấm); T2 kiểm khuôn không lẫn Hydro; thêm SRS-G0-101 vào truy vết; Q-06 (OPN-08) |
| v0.4 | 2026-10-11 | Q-06 tách: OPN-08 chỉ hỏi đơn vị độc lập (có mã? video hay chụp rời?) + mặc định lượt chụp / video + gom ảnh gần trùng; thang mức độ trỏ OPN-06 đã có (Andy: "pk") |
| v0.5 | 2026-10-11 | OPN-08 theo lời Andy ("Khách thật có đơn vị độc lập không? Nếu không có, dùng đơn vị nào để chia gold / train / lô?"); mặc định 3 mức: mã khách → lượt chụp / video → cụm ảnh gần trùng; không chia theo ảnh lẻ |
| v0.6 | 2026-10-11 | Ghi thông tin Andy (A): khách LineVue thật không có `anomaly_id`, không có thang mức độ như Hydro; OPN-08 đã thêm vào SRS v1.1 (Andy: "phải thêm vào FID-001 và SRS v1.1") |
| v0.7 | 2026-10-11 | Q-01 Andy chọn YAML (lý do + điều kiện); thêm tiêu chí T6 rủi ro YAML, T7 licence gate, T8 check_docs; PyYAML 6.0.3 MIT (V0) |
| v0.8 | 2026-10-11 | Q-02 Andy: `distinguish_from` = TBD cho mọi lớp (không suy luận ở FID-001; dựa số đo + ảnh thật ở G0_TRIAL) |
| v0.9 | 2026-10-11 | **Chuẩn lớp tối thiểu = type + anchors + prompts (đúng slide)** — Andy: "theo đề bài mới thì chỉ đề cập đến gold set mà không thấy nói phải có table s1 hay technical specification … khả thi và mục đích gì" → "ok". Bỏ trường thang mức độ; `definition` tuỳ chọn (Hydro để trống); Table S1 chỉ ở `reference` (pipeline không đọc); Q-03 shape_group = TBD; T2 / T4 kiểm mô phỏng không mang thông tin khách thật không có; ghi thí nghiệm "tên lớp vs mô tả" cho G0_TRIAL; SRS-G0-002 cần sửa (v2.0) |
| v0.10 | 2026-10-11 | Bỏ `shape_group` khỏi khuôn (Andy "ok"): làn mask theo lớp = kết quả đo G0_TRIAL (`mask_lane` + mã EXP, SRS-G0-106); chấm theo hình dạng từng lỗi (G0-110); T2 canary thêm `shape_group` |
| v0.11 | 2026-10-11 | Bỏ `good_enough` khỏi khuôn (Andy "ok"): đề bài có bước "good enough?" nhưng không cho ngưỡng; ngưỡng chốt ở G0_TRIAL sau số đo gold-dev (kèm mã EXP + người chốt); Q-04 trả lời; T2 canary thêm `good_enough` |
| v0.12 | 2026-10-11 | Q-05 Andy: "một tệp / dự án" tạm thời cho mô phỏng Hydro; khách thật có lớp vào muộn → phải chuyển "một tệp / lớp" (SRS-G0-003, G0-004, lineage) bằng FID riêng |
