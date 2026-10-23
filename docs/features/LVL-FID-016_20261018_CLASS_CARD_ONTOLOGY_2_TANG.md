# LVL-FID-016 — Class Card 2 tầng: Ontology lỗi ngành (có trước khách) → Class Card của dự án (khách xác nhận bằng ảnh); tách hiện tượng · chấp nhận · ý kiến người; đường chữ tách đường ảnh
ID: LVL-FID-016 | Version: v1.1 | Status: APPROVED | Date: 2026-10-18
Truy vết: slide James ô 1 *"Define class — **Type, anchors, prompts**"* (SL1-1) → **SRS-CS-001** (nghĩa từng mục → OPN-09) · SRS-CS-012 (không gộp dữ liệu khách) · SRS-CS-002 (gold do người gán) · SRS §5b D-06 (máy đề xuất, người quyết) · D-12 (anchors = ảnh mẫu) · ADD-06 (mỗi nhãn ghi nguồn) · **QĐ 54** (Andy #935 — 13 nguyên tắc + D1–D10) · nguồn [20261018_andy_class_card.md](../records/source/20261018_andy_class_card.md) (#911 / #912 / #914 / #922 / #933 / #935) · tư vấn [LVL-CONS-034](../records/consultations/LVL-CONS-034_20261018_CLASS_CARD_GOI_Y_TEN_LOP_REQUEST.md) v0.11 (Pilot · Grok · GPT — 7 lần; tổng hợp §2i) · CT-033 · liên quan [FID-002](LVL-FID-002_20261011_PROJECT_CLASS.md) v1.1 · [FID-004](LVL-FID-004_20261011_SAM3_MASK_OBB.md) v1.0 · [FID-012](LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3 · [FID-014](LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v1.2 · [FID-015](LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) v1.0
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/class_card.py` (validator schema + quy tắc phiên bản + vòng đời + bỏ phiếu lỗi vật lý) + `tests/test_lvl_class_card.py` (14 test); ontology ngành `configs/ontology/<ngành>_vX.yaml` (chữ, không ảnh khách — vào git); Class Card dự án trong `configs/projects/<project_id>.project.yaml` (mở rộng `classes` FID-002); anchors / quyết định người `projects/<project_id>/` (ngoài git)

> **v1.0 APPROVED** — Andy #938 "andy ok 1,2,3,4 code đi nhanh" (**QĐ 56**): 7 câu §13 theo đề xuất (có **chốt #933**); ngưỡng bỏ phiếu lỗi vật lý **0,6** (EXP-035 P1). Được code `class_card.py` (đã có, 14 test). Các chỗ **sửa FID khác** (§9) vẫn là việc riêng — mỗi FID sửa + Andy duyệt.

## 0. Mục tiêu và ranh giới
- **Bài toán (Andy #911 / #912):** GPT "chỉ cần prompt" — tên đổi mỗi lần nhưng người đọc vẫn hiểu. Hệ thống công nghiệp cần **mã lớp cố định** để train, thống kê QA, so qua nhiều năm, kiểm toán. Và **cùng một vết, người khác nhau gọi khác nhau** (A "deposit", B "contamination", C "chấp nhận được") → **3 tầng khác nhau đang bị trộn**: vết là gì · có phải lỗi theo tiêu chuẩn khách · ý kiến từng người.
- **Ý gốc Andy:** *"chuyên gia phải định nghĩa thiết kế trước, khách hàng là người sử dụng sau"* (#911). FID này hiện thực ý đó bằng **2 tầng**: (1) **Ontology lỗi ngành** — có **trước mọi khách**, do chuyên gia ngành soạn / duyệt; (2) **Class Card của dự án** — sinh **sau**, là ánh xạ có phiên bản của ontology vào một khách, **khách / người có thẩm quyền xác nhận bằng ảnh** (QĐ 54 D1; CONS-034 §2i.2 A1 — 3 / 3 nguồn tư vấn).
- **Khách mới chỉ có** 2 thư mục good / anomaly + một đoạn mô tả bằng lời (#922). **Qwen 2B / 4B tại chỗ không hiểu được như GPT** (V0: EXP-018 tự đặt tên lặp từ prompt — "dirt" 87 lần, Youden 0,05; EXP-021 / 022 trả "normal" 100 %) → hệ thống **không** giao cho VLM hiểu prompt rồi tự đặt tên; thay vào đó **tách đường chữ khỏi đường ảnh, giao nhau ở Class Card** (§3.7).
- **FID này làm gì:** định nghĩa **schema + vòng đời + quy tắc phiên bản + quyền** của ontology và Class Card; schema **nhãn 3 tầng** và **đầu ra máy** mỗi vùng; khung **đường chữ** (ánh xạ prompt khách); khung **corpus**. **Không** chọn model mới, **không** đổi pipeline ảnh (FID-012 / 013 / 015 giữ nguyên).
- **Máy đề xuất, người quyết** (D-06): không model nào quyết lớp cuối. **VLM nhỏ không được quyền đặt tên lớp.**
- **Hydro (CC BY-NC-SA 4.0) chỉ nội bộ** (FID-015 dòng 15, QĐ 3 / 30): tên lớp + định nghĩa chữ + `gradation` làm **taxonomy nguồn** + mẫu Class Card + benchmark; **không** ảnh / embedding / prototype / trọng số Hydro vào sản phẩm khách (QĐ 54 D10).
- **Chưa có chuyên gia** → mọi thứ máy hoặc người không chuyên tạo **chỉ là `candidate` / `provisional`**, ghi rõ "taxonomy tạm"; **không** gọi là ground truth chuyên gia hay tiêu chuẩn của khách (nguyên tắc N3).

## 1. Thuật ngữ
| Từ | Nghĩa |
|---|---|
| **Ontology lỗi ngành** (Industrial Defect Ontology / Knowledge Base) | thư viện hiện tượng lỗi của **một ngành** (vd cáp), **không thuộc khách nào**; mỗi mục = một **Ontology entry** (§3.2) |
| **Ontology entry** | một hiện tượng chuẩn của ngành: `onto_id` bất biến, tên chuẩn, định nghĩa vật lý, bao gồm / loại trừ, lớp dễ nhầm, từ vựng, nguồn + giấy phép, trạng thái thẩm định |
| **Class Card** | một lớp **của một dự án** (FID-002 `classes[]` mở rộng): trỏ tới ≤ 1 ontology entry (hoặc "lớp riêng khách"), cộng phần riêng khách — từ khách, anchors của dự án, quy tắc chấp nhận, quy tắc annotation, prompt cho model, phiên bản, người duyệt |
| **Taxonomy nguồn** | danh sách lớp của một dataset có sẵn (vd 7 lớp Hydro), **giữ nguyên tên**, chỉ thêm bảng ánh xạ sang ontology (U4) |
| **Hiện tượng** (tầng 1 nhãn) | "vết là gì" — `class_id` |
| **Quyết định chấp nhận** (tầng 2 nhãn) | "có phải lỗi theo tiêu chuẩn khách không" — `acceptable` / `nonconforming` / `uncertain` |
| **Ý kiến người** (tầng 3 nhãn) | nhãn từng người gán + lý do + độ chắc + phiên bản rubric; **phân xử** = quyết định cuối có căn cứ |
| **Thẩm quyền kỹ thuật** | quyền duyệt **định nghĩa** hiện tượng (chuyên gia ngành / kỹ thuật) |
| **Thẩm quyền nghiệm thu** | quyền quyết **chấp nhận / loại** theo tiêu chuẩn khách — **có thể là người khác** (U5, M14) |
| **Đường chữ / đường ảnh** | đường chữ: prompt khách → ontology / Class Card (CPU, không cần ảnh) · đường ảnh: ảnh → vùng → mask → gợi ý lớp (FID-012 / 013 / 015) |
| `candidate` / `provisional` / `approved` / `deprecated` | vòng đời (§3.4) |

## 2. Nguyên tắc (QĐ 54 — CONS-034 §2i.3, Andy #935)
| # | Nguyên tắc | Ở đâu trong FID |
|---|---|---|
| N1 | **Tách 3 tầng**: hiện tượng · chấp nhận · ý kiến người + phân xử | §3.5 |
| N2 | **Ontology ngành có trước khách; Class Card dự án sinh sau, khách xác nhận bằng ảnh** | §3.1–§3.3 |
| N3 | Không chuyên gia → không gọi là ground truth chuyên gia / tiêu chuẩn khách; ghi "taxonomy tạm" | §3.4, §11 |
| N4 | **VLM nhỏ không được quyền đặt tên cuối**; chỉ mô tả có ràng buộc / chọn trong danh sách đóng | §3.6, §3.7 |
| N5 | **Ảnh mẫu (anchors) là trung tâm cho "lỗi gì"**; DINOv2 + anchors là baseline | §3.3 (anchors), FID-015 |
| N6 | Từ đồng nghĩa = **từ vựng có kiểm soát do người duyệt**; máy chỉ gợi ý, không tự gộp | §3.2 (`vocabulary`) |
| N7 | Hydro chỉ nội bộ | §0, §3.2 (`source_license`) |
| N8 | Box → SAM 3; gợi ý tên trên crop box (baseline) hoặc mask | FID-012 / 015 (giữ) |
| N9 | **Top-3 + người duyệt**; `possible_new_class` mở rà soát, **không tự tạo lớp** | §3.6 |
| N10 | **Đường chữ tách đường ảnh, giao nhau ở Class Card** | §3.1, §3.7 |
| N11 | Cùng một lỗi vật lý trên nhiều khung → cùng mã; đo "1 lỗi → số mã" | §3.6, §5 |
| N12 | Metadata có cấu trúc + **nguồn + giấy phép từng mẫu** | §3.3, §3.8 |
| N13 | **Bắt đầu bằng schema + quy trình duyệt, không bằng thêm model** | §10 thứ tự |

**Lựa chọn khi các nguồn khác nhau (QĐ 54, CONS-034 §2i.5):** D1 ontology trước (§3.1) · D2 khung mâu thuẫn → `uncertain`, không ép đa số (§3.6) · D3 chưa có dataset thương mại → sinh lỗi tổng hợp trên ảnh good khách là bước sau (§10, ngoài FID này) · D4 **không tự phân cấp** ontology — phân cấp chỉ khi nguồn chuyên gia / tiêu chuẩn có (§3.2 `broader`) · D5 chấp nhận **3 trạng thái** bắt buộc, **thang mức độ là trường riêng, để trống** tới khi khách / tiêu chuẩn có (§3.3) · D6 **5 anchors khởi đầu**, mỗi anchor một lỗi vật lý khác (§3.3) · D7 top-3 = chỉ số UI; chọn cấu hình bằng top-1 macro + lớp hiếm + `uncertain` + false merge (§5) · D8 làm phần nội bộ song song khi chờ James (§10) · D9 Grounding DINO sau · D10 không Hydro Class Bank.

## 3. Thiết kế
### 3.1 Kiến trúc 2 tầng + 2 đường
```
TẦNG 1 — ONTOLOGY NGÀNH (trước mọi khách; chữ, vào git; không ảnh khách)
  nguồn: tiêu chuẩn đã công bố (Standards Matrix §3.2b) · chuyên gia ngành · taxonomy nguồn (Hydro 7 lớp, chỉ chữ)
  · nháp đa-LLM "chuyên gia giả định" (#933, QĐ 56 — §3.2c)
        │  trạng thái entry: candidate → provisional → approved (người có thẩm quyền kỹ thuật ký)
        ▼
KHÁCH MỚI: ảnh good / anomaly + mô tả bằng lời
        │
        ├── ĐƯỜNG CHỮ (CPU, tại chỗ, không AI ngoài bắt buộc) ──────────────── §3.7
        │     prompt khách → chuẩn hoá → tra từ vựng → truy hồi ontology (nhiều tín hiệu)
        │     → ứng viên + câu hỏi đóng + ảnh mẫu ứng viên → needs_clarification / khách chọn
        │
        ▼
TẦNG 2 — CLASS CARD DỰ ÁN (FID-002 classes[] mở rộng; mỗi dự án riêng — SRS-CS-012)
  trỏ onto_id (hoặc customer_specific) + từ của khách + anchors CỦA DỰ ÁN + quy tắc chấp nhận
  + quy tắc annotation + prompt từng model + 4 phiên bản + người duyệt (2 loại thẩm quyền)
        │  trạng thái: candidate → provisional → approved
        ▼
ĐƯỜNG ẢNH (GPU 6 GB — FID-012 / 013 / 015, không đổi) ──────────────────────
  detector không chữ → vùng nghi → box → SAM 3 mask → DINOv2 + anchors (Class Card) → top-3 class_id
        ▼
NGƯỜI DUYỆT (CVAT): vùng + class_id + quyết định chấp nhận → NHÃN 3 TẦNG (§3.5)
        ▼
possible_new_class / mâu thuẫn → hàng rà soát → sửa Class Card (phiên bản mới) hoặc đề xuất entry ontology mới
```

### 3.2 Tầng 1 — Ontology lỗi ngành
**(a) Ontology entry (schema đề xuất — `configs/ontology/<ngành>_vX.yaml`):**
| Trường | Bắt buộc | Nghĩa / quy tắc | Nguồn ý |
|---|---|---|---|
| `onto_id` | có | bất biến, **không tái sử dụng** cho hiện tượng khác; gộp / tách → entry mới + quan hệ cũ–mới | T16, U5 |
| `canonical_name` | có | tên chuẩn (tiếng Anh) + `display_names` theo ngôn ngữ | U5 |
| `physical_definition` | có | định nghĩa hiện tượng **vật lý** — không chứa mức chấp nhận | U5, ISO 8785 (thuật ngữ ≠ chấp nhận) |
| `inclusion_criteria` / `exclusion_criteria` | có | dấu hiệu nhìn thấy để thuộc / không thuộc | T3, U5 |
| `distinguishing_attributes` | nên | thuộc tính phân biệt (hình thái, vị trí, độ bám, màu…) | U5, U9 |
| `confusable` | nên | `[ {onto_id, cách phân biệt, câu hỏi đóng} ]` — vd "vật liệu bám trên bề mặt, hay lớp bề mặt đã đổi màu?" | U5, U9 |
| `vocabulary` | có | danh sách thuật ngữ, **mỗi thuật ngữ một quan hệ**: `preferred_term` · `exact_synonym` · `related_term` · `broader` / `narrower` · `ambiguous_term` · `forbidden_term` (từ dễ gây nhầm) — **người duyệt từng quan hệ**; không chắc → `related_term`, **không** `exact_synonym` | T6, N6 |
| `broader` / `narrower` | tuỳ | phân cấp **chỉ khi** nguồn chuyên gia / tiêu chuẩn ghi (D4) | D4 |
| `illustrations` | tuỳ | ảnh minh hoạ **chỉ từ nguồn có quyền dùng** (không Hydro trong sản phẩm); không phải anchors của dự án | N7 |
| `source[]` | có | mỗi trường ghi nguồn: `standard:<id>` · `expert:<người>` · `taxonomy:<dataset>` · `llm:<model>@<ngày>` (nếu #933 được chốt) · `claude_draft` | ADD-06, X2 |
| `source_license` | có | giấy phép của nguồn (vd Hydro CC BY-NC-SA 4.0 → `internal_only`) | U5, N7 |
| `technical_review` | có | `{status: unreviewed / reviewed / approved, by, authority_level, date}` | U5, M14 |
| `status` | có | `candidate` / `provisional` / `approved` / `deprecated` (§3.4) | T4 |
| `onto_version` | có | phiên bản cả ontology (sha256 tệp) | T16 |

**(b) Standards Applicability Matrix** (một bảng trong tệp ontology — X1 / X2):
| Trường | Nghĩa |
|---|---|
| `product_family` | dây dẫn trần trên không · cáp thép (wire rope) · cáp bọc cách điện · … |
| `standard_id` | mã + năm + phiên bản |
| `scope_match` | `applies` (đúng sản phẩm) / `reference` (chỉ tham khảo) |
| `defect_mechanism` | hiện tượng tiêu chuẩn đề cập (liên kết `onto_id`) |
| `inspection_method` | quan sát / đo / không phá huỷ… |
| `acceptance_rule` | **chỉ trích** từ nguồn có thẩm quyền; **không suy ra từ ảnh** |
| `authority` | ai có quyền áp quy tắc |
| `evidence` | điều / bảng / trang |
V0 hiện biết (V1 tra 2026-10-18, CONS-034 §2h): IEC 61089:1991 (+ Amd 1 1997) — tiêu chuẩn **sản phẩm** dây dẫn trần bện đồng tâm trên không → `reference` (không cho taxonomy lỗi thị giác); ISO 4309:2017 — chỉ **cáp thép cần cẩu / tời** → `reference`, **không** áp dây dẫn điện. **Loại cáp LineVue chưa biết** (DS-002 không ghi — M12) → chưa entry nào `applies`.

**(c) Ai soạn ontology khi dự án chưa có chuyên gia** (§13 câu 1):
- **Mặc định v0.1:** Claude soạn **nháp** `candidate` từ: tên + định nghĩa chữ 7 lớp Hydro (taxonomy nguồn, `internal_only`) · tóm tắt công khai của tiêu chuẩn (Matrix, không mua chuẩn) · mô tả khách (chỉ làm `customer_specific_term`). Mỗi trường ghi `source`.
- **Ý Andy #933 — ĐÃ CHỐT (QĐ 56):** dùng **nhiều LLM khác nhau** (GPT / Grok / Pilot / Qwen tại chỗ…) với **cùng mẫu câu hỏi** sinh hàng loạt định nghĩa / bao gồm / loại trừ / đồng nghĩa / lớp dễ nhầm / prompt cho mỗi hiện tượng (vd *long scratch*) làm **"chuyên gia giả định"**; gộp: ý **nhiều model cùng nói** → giữ; mâu thuẫn → ghi `disputed` cho chuyên gia; mỗi trường `source: llm:<model>@<ngày>`; entry ở `candidate`; **sau này chuyên gia thật** sửa / ký → phiên bản mới, `onto_id` giữ. Điều kiện (Claude, CONS-034 / #933): (1) LLM đồng thuận **≠ đúng** (dữ liệu huấn luyện chung → sai chung) → **không** tự lên `approved`; (2) chỉ giúp **đường chữ**, không làm DINOv2 nhận dạng tốt hơn; (3) chỉ gửi **chữ chung về loại lỗi**, không ảnh khách (luật GPT chỉ dữ liệu công khai); (4) đáp án benchmark đường chữ **không** lấy từ chính các LLM đã soạn (tránh vòng tròn). Đã có tiền lệ V0: EXP-029 — Qwen 4B tự viết 220 câu mô tả 11 loại lỗi.

**(d) Taxonomy nguồn Hydro:** giữ **nguyên 7 tên** (bent strand · broken strand · crushed · deposit · long scratch · spaced strand · welded strand) + bảng ánh xạ `taxonomy:hydro/<tên> → onto_id` (quan hệ `exact` / `related` / `broader`), không sửa tên gốc cho khớp ontology (U4).

### 3.3 Tầng 2 — Class Card của dự án (mở rộng FID-002 `classes[]`)
| Nhóm | Trường (đề xuất) | Quy tắc |
|---|---|---|
| Định danh | `class_id` (bất biến trong dự án — FID-002 đã có) · `name` (hiển thị) · `onto_id` (trỏ ontology, hoặc `customer_specific`) · `status` | ID không tái sử dụng |
| Từ của khách | `customer_terms[]` — từ khách dùng + câu mô tả gốc (giữ nguyên văn) + quan hệ tới `vocabulary` ontology (`customer_specific_term`) | không tự dùng cho khách khác |
| Định nghĩa riêng | `definition_overrides` — chỗ khách **thu hẹp / mở rộng** định nghĩa ontology (bao gồm / loại trừ riêng) | đổi → `definition_version` + 1 |
| Bằng chứng ảnh | `anchors[]` — mỗi anchor: `anchor_id` · ảnh + box / mask · **lỗi vật lý / nhóm** (mỗi anchor một lỗi khác — D6) · biến thể · nguồn + quyền dùng · người chọn · trạng thái; `negative_examples[]` (**không** vào prototype dương — T9) · `boundary_examples[]` (chưa quyết được) | anchors **từ dữ liệu của chính dự án** (FID-015 dòng 43); 5 khởi đầu (D6) |
| Chấp nhận | `acceptance_rule` (chữ, có nguồn) — **`unknown` tới khi người có thẩm quyền nghiệm thu xác nhận**; `acceptance_states`: `acceptable` / `nonconforming` / `uncertain` (D5) · `severity_scale`: **để trống** tới khi khách / tiêu chuẩn có (D5) | không suy ra từ tên lớp / ảnh |
| Annotation | `annotation_rule` — vùng cần đánh dấu · nhiều lỗi chồng nhau · hình học được phép (box / mask / OBB) · khi nào không vẽ mask đáng tin | GPT v1 câu 1 |
| Model | `localization_prompt_type` (box / point — **thay `type`**) · `localization_prompt` (câu cho model tìm vùng) · `text_model_prompts{model: [câu]}` (chỉ model đọc chữ: SAM 3 concept, CLIP…; chỉ bật model thật sự dùng) · `human_description` (cho người) | T3 (a)(b) |
| Phiên bản | `definition_version` · `anchor_set_version` · `prompt_version` · `acceptance_version` (§3.4) | T3 (d), T16 |
| Quyền | `proposed_by` · `technical_approval {by, authority_level}` · `acceptance_approval {by, authority_level}` · `needs_customer_confirmation` (bool + câu hỏi) · `effective_at` · `change_log` | T7, U5, M14 |

**Ví dụ minh hoạ (giả định — chưa nguồn, chưa ai duyệt):**
```yaml
- class_id: long_scratch
  name: "Sước dài"
  onto_id: CABLE-SURF-SCR-001          # entry ontology "long scratch" — status: candidate
  status: candidate
  customer_terms: []                   # khách đầu tiên chưa dùng từ này
  anchors: []                          # chưa có — người có chuyên môn chọn từ audit-train (FID-015)
  acceptance_rule: unknown             # chờ khách
  severity_scale: null                 # D5
  localization_prompt_type: box
  localization_prompt: "the cable"     # FID-012 hiện dùng; không phải định nghĩa lớp
  text_model_prompts: {}               # chưa bật model đọc chữ nào
  human_description: "(nháp) vết xước kéo dài dọc sợi …"
  definition_version: 1
  anchor_set_version: null
  prompt_version: 1
  acceptance_version: null
  proposed_by: claude_draft
  technical_approval: null
  acceptance_approval: null
  needs_customer_confirmation: {flag: true, question: "Sước nhẹ có tính là lỗi không?"}
```

### 3.4 Vòng đời + quy tắc phiên bản
**Vòng đời (entry ontology và Class Card — T4):**
| Trạng thái | Nghĩa | Ai đưa vào | Được dùng cho |
|---|---|---|---|
| `candidate` | ứng viên (= "Phenomenon Card" của Pilot): từ khám phá / Claude nháp / (#933) đa-LLM | máy / Claude / người | rà soát, thử nội bộ — **không** làm nhãn chính thức |
| `provisional` | người phụ trách dự án đã xem ảnh dương / âm / ranh giới; **chưa** có thẩm quyền kỹ thuật / nghiệm thu ký | Andy (ghi `authority_level`) | pilot có ghi "taxonomy tạm" (vd EXP-033 rubric) |
| `approved` | **người có thẩm quyền** đã ký (kỹ thuật cho định nghĩa; nghiệm thu cho `acceptance_rule`) | chuyên gia / khách | nhãn vận hành, train Stage 2 |
| `deprecated` | ngừng dùng; giữ để đọc nhãn cũ; ghi lớp thay thế | người có thẩm quyền | chỉ đọc |
**Cấm:** tự lên `approved` vì model gợi ý nhất quán hoặc người không chuyên đồng ý với AI (T4).

**Quy tắc phiên bản (T16 + T3 d) — đề xuất, §13 câu 3:**
| Thay đổi | Phiên bản | Hậu quả |
|---|---|---|
| sửa tên hiển thị / chính tả | metadata | không |
| thêm từ đồng nghĩa đã duyệt | từ vựng (`onto_version`) | không |
| thêm / bớt anchor, định nghĩa không đổi | `anchor_set_version` + 1 | **đánh giá lại gợi ý lớp** (FID-015) trên gold; không cold start định vị |
| đổi `text_model_prompts` | `prompt_version` + 1 | benchmark lại **model đó** |
| đổi `localization_prompt` / `localization_prompt_type` | `prompt_version` + 1 | **cold start lại phần định vị** (cổng "good enough?" — FID-002 §3.2) |
| đổi bao gồm / loại trừ / `definition_overrides` | `definition_version` + 1 | **cold start lại lớp** (FID-002) + xác định nhãn cũ cần rà |
| đổi `acceptance_rule` | `acceptance_version` + 1 | **rà lại tầng chấp nhận** của nhãn cũ; tầng hiện tượng giữ |
| gộp / tách lớp | lớp mới + quan hệ cũ–mới | không đổi nghĩa ID cũ; lớp cũ `deprecated` |

### 3.5 Nhãn 3 tầng (mỗi vùng đã duyệt)
| Tầng | Trường | Ghi chú |
|---|---|---|
| 1 Hiện tượng | `class_id` + `definition_version` · `attributes{}` (thuộc tính quan sát, mỗi cái có nguồn) | thuộc tính không rõ → `unknown`, không bịa (U18) |
| 2 Chấp nhận | `acceptance` ∈ {`acceptable`, `nonconforming`, `uncertain`} + `acceptance_version` + quy tắc áp dụng | rubric FID-014 = **provisional** (§9) |
| 3 Ý kiến người | `opinions[]`: `{annotator, class_id, acceptance, reason, confidence?, at, rubric_version}` | 1 người → đo **nhất quán nội bộ** (gán lại một phần sau một thời gian — T13) |
| Phân xử | `adjudication{by, authority_level, basis, changed_card?}` | bất đồng **chữ** → giải ở từ vựng; bất đồng **chấp nhận** → giải ở tiêu chuẩn khách |
Rubric FID-014 phân biệt 3 mệnh đề (GPT v1 §2.1): "**quan sát thấy** hiện tượng" (tầng 1) · "**phân loại là lỗi** theo quy tắc nội bộ" (tầng 2, provisional) · "**xác nhận không phù hợp** theo tiêu chuẩn khách" (tầng 2, approved).

### 3.6 Đầu ra máy mỗi vùng + tính thống nhất
```json
{"candidate_class_ids": ["long_scratch", "deposit", "spaced_strand"],
 "status": "suggest",
 "confidence": null,
 "class_card_versions": {"long_scratch": {"definition": 1, "anchor_set": "sha…"}},
 "model_version": "dinov2-small@…", "review_required": true}
```
- **Trạng thái** (FID-015 + U11): `suggest` · `uncertain_known` (FID-015) · **`unknown`** (ảnh / vùng khó — mới) · `possible_new_class` (giả thuyết taxonomy — mở rà soát, không tự tạo lớp) · **`accepted`** (người có thẩm quyền đã duyệt — mới). `unknown` ≠ `possible_new_class`.
- **`confidence: null`** khi chưa có điểm đã hiệu chuẩn (s1 là cosine, không phải xác suất — FID-015); UI **không hiện cosine**, hiện **3 anchors gần nhất** (FID-015 §3.6, Grok v1).
- **Tên tự do không bao giờ là nhãn** — chỉ `class_id` trong danh sách đóng của dự án (N4).
- **Bỏ phiếu nhiều khung (D2; ngưỡng 0,6 — QĐ 56, `class_card.vote_physical_defect`):** EXP-035 P1 (Hydro, K = tất cả): từng khung chỉ 38 % lỗi ra 1 mã; ngưỡng 0,6 → đúng 0,888 trên 83,5 % lỗi (khung 0,684); *mode* 0,778. Khung cùng **lỗi vật lý** (Hydro: `anomaly_id`; LineVue chưa có → liên kết tạm theo lượt quay + dHash, **phải đo tỉ lệ liên kết sai** — M13) → dự đoán từng khung đủ chất lượng → bỏ phiếu có trọng số chất lượng khung → **mâu thuẫn → `uncertain`, không ép đa số** → lưu cả nhãn khung và nhãn lỗi vật lý.

### 3.7 Đường chữ — ánh xạ prompt khách vào ontology (khung; hiện thực = EXP riêng)
1. Chuẩn hoá chính tả / đơn vị; **giữ nguyên câu gốc** (truy vết).
2. **Tra từ vựng chính xác trước** (`vocabulary`, `customer_terms`) — bắt buộc, không GPU.
3. Phân tích có cấu trúc: đối tượng · hiện tượng có thể · **thuộc tính còn thiếu** (vật liệu, hình thái, mức độ, tiêu chí) — vd *"dơ bẩn, bám nhựa, sơn gỉ sét"* → chất bám / bẩn / lớp phủ / đổi màu-oxy hoá, thiếu vật liệu + mức độ → `needs_clarification` (U8).
4. Mã hoá prompt + **từng trường** entry (tên · đồng nghĩa · định nghĩa · bao gồm / loại trừ · thuộc tính · lớp dễ nhầm) bằng **text encoder nhỏ chạy CPU** — ứng viên đề xuất: multilingual-e5-small (MIT; **chưa tải** — §13 câu 5) · đối chứng paraphrase-multilingual-MiniLM-L12-v2 (X8).
5. Truy hồi vài ứng viên theo **nhiều tín hiệu** (thuật ngữ · định nghĩa · thuộc tính · ảnh mẫu · phản hồi người — U9); kiểm bao gồm / loại trừ + xung đột thuộc tính.
6. Chưa đủ căn cứ → **`needs_clarification`** + câu hỏi đóng (từ `confusable`) + ảnh mẫu ứng viên — **không ép lớp gần nhất**; "dơ bẩn, bám nhựa, sơn gỉ sét" **không** tự gộp thành deposit.
7. Khách xác nhận → lưu ánh xạ vào `customer_terms` của Class Card (phiên bản).
**Qwen** chỉ: diễn đạt lại, sinh câu hỏi làm rõ có cấu trúc — không quyết `class_id` (N4).

### 3.8 Corpus (khung — triển khai dần, mỗi phần qua EXP)
6 thực thể liên kết (U18): `ClassCard` (§3.3) · `Observation` (mẫu, khung, vùng, box / mask, chất lượng ảnh) · `PhysicalDefect` (lỗi vật lý, liên kết khung, trạng thái liên kết) · `Attributes` (mức độ / hình thái / vị trí / tương phản, **nguồn từng thuộc tính**) · `ProvenanceAndLicense` (nguồn dataset, giấy phép, quyền dẫn xuất) · `ReviewAndModelRun` (người duyệt, model, phiên bản encoder / anchors / ngưỡng, quyết định). Quy tắc: `gradation` Hydro = **thuộc tính nguồn**, không phải mức nghiêm trọng phổ quát; vị trí (sợi ngoài / khe / mép) cần quy tắc hình học, không có → `unknown`; mô tả VLM chỉ sinh **từ trường đã xác minh** + kiểm tự động không có thuộc tính ngoài schema (U19).

## 4. Dữ liệu (V0)
Không cần dữ liệu mới để viết schema. Thử nội bộ dùng: Hydro (taxonomy 7 lớp, `gradation` 7 mức, `anomaly_id`, video / khung — LVL-DS-001, nội bộ) · kết quả EXP-034 (`results/`, embedding đã lưu). LineVue: chưa có lớp; mô tả khách (câu "dơ bẩn, bám nhựa, sơn gỉ sét"); loại cáp chưa biết (M12).

## 5. Chỉ số (cho các EXP thực hiện FID này — E10)
| Phần | Chỉ số |
|---|---|
| Tính thống nhất (§3.6) | tỉ lệ lỗi vật lý cùng mã qua khung · **số mã / lỗi** (mục tiêu ≈ 1) · entropy nhãn / lỗi · ổn định qua phiên · **tỉ lệ bỏ ngỏ** (`uncertain` + `unknown`) — **báo riêng độ đúng** (nhất quán ≠ đúng — U13) |
| Gợi ý lớp (FID-015) | top-1 macro (chọn cấu hình) · top-3 (UI) · recall lớp hiếm · tỉ lệ `uncertain` (D7) |
| Đường chữ (§3.7) | top-1 / top-3 ánh xạ · **false merge** (gộp nhầm hai hiện tượng — nặng hơn bỏ lỡ) · bỏ lỡ đồng nghĩa · từ chối đúng · câu làm rõ giúp chọn đúng (X10); bộ cặp do **người** soạn |
| Corpus | thang ablation 5 bậc trên tập cố định (U22); top-3 tăng **không đủ** làm bằng chứng |
| Quy trình | tần suất đổi tên / gộp / tách / sửa định nghĩa qua phiên bản; thời gian người duyệt |

## 6. Cổng
- Class Card **không** dùng làm nhãn vận hành / train Stage 2 khi chưa `approved` (N3).
- Đường chữ **không** đưa vào dùng với khách trước khi benchmark §5 đạt mức Andy đặt (false merge trước tiên).
- Entry ontology `applies` chỉ khi biết `product_family` khách + có `evidence` (M3 / M12).

## 7. Rủi ro + cách giảm
| Rủi ro | Cách giảm |
|---|---|
| Ontology nháp (Claude / đa-LLM) bị coi như chuyên gia | trạng thái `candidate` + `source` từng trường + cấm tự lên `approved` |
| Gộp nhầm hiện tượng vì gần nghĩa chữ (deposit / contamination / oxidation) | `related_term` mặc định khi không chắc; false merge là chỉ số chính đường chữ; D4 không tự phân cấp |
| Schema quá nặng cho 1 người duyệt | trường bắt buộc tối thiểu; phần còn lại tuỳ chọn; trạng thái `provisional` cho pilot |
| Đổi phiên bản làm vỡ nhãn cũ | 4 phiên bản tách + bảng §3.4 (chỉ cold start khi đổi định nghĩa / định vị) |
| Hydro lọt vào sản phẩm | `source_license: internal_only` + validator chặn anchors / embedding nguồn `internal_only` trong dự án khách |
| Tiêu chuẩn áp sai loại cáp | Standards Matrix `scope_match`; chưa biết loại cáp → mọi entry `reference` |
| LineVue không có `anomaly_id` → bỏ phiếu sai | liên kết tạm + đo liên kết sai (M13) |

## 8. Test (khi được code — không GPU)
Validator schema (trường bắt buộc, quan hệ từ vựng hợp lệ, `onto_id` / `class_id` không trùng / không tái sử dụng) · quy tắc §3.4 (mỗi loại thay đổi → đúng phiên bản + hậu quả) · vòng đời (cấm `candidate → approved` không có `technical_approval`) · chặn `internal_only` trong dự án khách · tương thích ngược FID-002 (`type` cũ → đọc thành `localization_prompt_type` + cảnh báo).

## 9. Ảnh hưởng tới FID / SRS khác — ĐỀ XUẤT (sửa riêng sau khi FID-016 duyệt; CONS-034 §2i.7)
| Tài liệu | Hiện tại (V0) | Đề xuất |
|---|---|---|
| FID-002 v1.1 | dòng 40 `type: box  # box \| point`; dòng 38 một `definition_version` cho type / prompts / anchors; dòng 42 `anchors: []` "chỉ khai" | `type` → `localization_prompt_type` (đọc tương thích ngược); prompts tách 3 vai; anchors theo schema §3.3; 4 phiên bản §3.4; trường `onto_id`, `status`, quyền |
| FID-004 v1.0 | dòng 21: concept prompt SAM 3 = "ngoài đề bài" | giữ pipeline chính; **mở có kiểm soát** cho một EXP so sánh concept / exemplar vs box (§13 câu 4) |
| FID-012 v1.3 P3 | gom cụm + Qwen mô tả → gợi ý (dòng 29; `name_suggestion` dòng 73) | P3 = **chọn trong danh sách đóng** Class Card + `possible_new_class`; Qwen chỉ mô tả có ràng buộc; cụm → `candidate` |
| FID-014 v1.2 | rubric khách Claude soạn nháp (§2 mục 4) | rubric ghi **provisional / taxonomy tạm**; 3 mệnh đề §3.5; thẻ loại vết → `candidate` |
| FID-015 v1.0 | 3 trạng thái (dòng 75–76); anchors "người có chuyên môn chọn" (dòng 43) | thêm `unknown`, `accepted`; anchors thuộc Class Card (`anchor_set_version`); `confidence: null`; bỏ phiếu khung D2 |
| SRS SRS-CS-001 / OPN-09 | "type, anchors, prompts (nghĩa → OPN-09)" | ghi nghĩa đề xuất §3.3 (type = kiểu định vị; prompts 3 vai; anchors = ảnh mẫu dự án) → **hỏi James xác nhận** |
| DS-002 | không ghi loại cáp | thêm `product_family` khi James trả lời |

## 10. Thứ tự (N13 — schema trước, model sau)
1. Andy duyệt FID-016 (§13) → **APPROVED**.
2. Sửa FID-002 / 012 / 014 / 015 + SRS theo §9 (mỗi cái Andy duyệt).
3. Code `class_card.py` + test (CPU) — validator + phiên bản + vòng đời.
4. Ontology cáp **v0 nháp** (`candidate`): 7 lớp Hydro (taxonomy nguồn) + Standards Matrix `reference` + (nếu #933 chốt) đa-LLM.
5. Email James / khách 15 câu (CONS-034 §3b M6) — song song.
6. Song song nội bộ (D8), mỗi việc README EXP riêng: tính thống nhất trên `results/` EXP-034 (W3) · anchors lớp × gradation (W4) · gom cụm Hydro (W5) · đường chữ (W8, cần tải model) · M4-A vùng → box LineVue (W6, cần vùng tham chiếu) · SAM 3 concept / exemplar (W7, cần mở FID-004).
7. Khi khách / James trả lời: Class Card LineVue `provisional` → khách xác nhận bằng ảnh → `approved` → anchors dự án → FID-015 trên LineVue.

## 11. Không làm
Cho VLM tự đặt tên làm nhãn · tự gộp từ đồng nghĩa · tự tạo lớp từ cụm hay cosine thấp · tự lên `approved` · suy `acceptance_rule` từ ảnh / tên · áp tiêu chuẩn khi chưa biết loại cáp · dùng ảnh / embedding / prototype / trọng số Hydro trong dự án khách · gọi taxonomy tạm là tiêu chuẩn chuyên gia / khách · gửi ảnh khách cho AI ngoài khi khách không cho phép · lấy đáp án benchmark đường chữ từ chính LLM đã soạn ontology · fine-tune encoder trước khi đo cái có sẵn.

## 12. Yêu cầu SRS
Không thêm yêu cầu §3 (đề bài James). Đề xuất (Andy duyệt): ghi nghĩa SRS-CS-001 / trả lời OPN-09 (§9) ở dạng **đề xuất chờ James**; thêm §5b **D-13** "Class Card 2 tầng + nhãn 3 tầng (QĐ 54)" làm diễn giải của Andy; ADD-06 (nguồn nhãn) được hiện thực bởi `source` / `opinions` / `adjudication`.

## 13. Đã chốt (QĐ 56 — Andy #938 "ok", theo cột đề xuất)
| # | Câu | Chốt |
|---|---|---|
| 1 | **Chốt #933** (nhiều LLM làm "chuyên gia giả định" cho ontology nháp)? | chốt, kèm 4 điều kiện §3.2c |
| 2 | Andy ở mức thẩm quyền nào: `project_owner` (được `provisional`, không `approved`)? | đúng — `approved` cần chuyên gia / khách |
| 3 | Bảng phiên bản §3.4 (chỉ cold start khi đổi định nghĩa hoặc định vị; đổi anchors chỉ đánh giá lại gợi ý) | duyệt — **khác FID-002 hiện tại** (đổi anchors = cold start) |
| 4 | Mở FID-004 dòng 21 cho một EXP SAM 3 concept / exemplar? | mở có kiểm soát (EXP so sánh, không đổi pipeline) |
| 5 | Cho tải multilingual-e5-small (MIT) cho EXP đường chữ? | cho, khi tới bước W8 |
| 6 | EXP-033 đợt 0 chạy tiếp với rubric "provisional"? | chạy tiếp (M10) |
| 7 | Nơi lưu: ontology `configs/ontology/` (git, chỉ chữ) · Class Card trong `configs/projects/*.project.yaml` · anchors / ý kiến người `projects/<id>/` (ngoài git) | duyệt |

## 14. Truy vết ý tư vấn → FID
Nguồn ý: CONS-034 §2a–§2i (mã P / G / T / R / K / U / X). N1 ← P1 / G4 / T5 / U2 · N2 ← R2 / K1 / U1 / U3 · N3 ← T2 / U23 / X11 · N4 ← P5 / R4 / G1 / T8 / U6 · N5 ← P5 / G6 / K7 / T9 · N6 ← G5 / T6 / U9 · N7 ← P3 / R5 / G9 / T11 / U15 · N8 ← G10 / T12 · N9 ← P7 / G8 / T10 · N10 ← R3 / K3 / U1 / X8 · N11 ← R4 / K4 / U12 · N12 ← R6 / K6 / U18 · N13 ← R1 / T14. §3.2a ← U5 / T6 / T16 · §3.2b ← X1 / X2 · §3.2c ← #933 · §3.2d ← U4 · §3.3 ← T3 / G3 / U5 / GPT v1 câu 1 · §3.4 ← T4 / T16 · §3.5 ← T5 / T13 / GPT v1 §2.1 · §3.6 ← U11 / U12 / Grok v1 §3B · §3.7 ← U8 / U9 / X8 / X9 · §3.8 ← U18 / U19 · §5 ← U13 / U22 / X10 · §9 ← §2i.7. **Không nhận:** CONS-034 §4.

## 14b. Việc chờ điều kiện — chuyển từ FID-017 v1.0 (QĐ 97, Andy #1446 "không chặn")
| Việc | Nguồn | Mở khi | Cách làm khi mở |
|---|---|---|---|
| **Định nghĩa lỗi từ chuyên gia cáp** ("bất thường" ≠ "lỗi cần sửa"; đổi màu / ố có là lỗi?) | CONS-039 T2 / T18 / V7 · PA-046 | James / người James chỉ định trả lời câu hỏi V7 | cập nhật Class Card (tầng dự án) + rubric `sure` / `unsure` FID-008 v1.3; ghi `docs/records/source/` nguyên văn |
| **spaced strand**: định nghĩa, quy ước box (cả khe hay đoạn nặng nhất), thước bổ sung (centreline) | CONS-039 P14 / G14 / T13 · RPT-023 P4 | như trên | thước centreline đã là chỉ số phụ khoá trước ở FID-017 §3.6 mục 4; nhánh hình học / chu kỳ sợi chỉ khi có ≥ 20–30 ví dụ chuyên gia xác nhận |
| **Nhãn 7 lớp cho Stage 2** | FID-017 §2 Không làm · Q7 | sau định nghĩa chuyên gia | hiện Stage 2 một lớp `defect`, giữ lớp gốc trong nhãn để dùng sau (FID-017 §3.7) |

## 15. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-22 | **APPROVED** (QĐ 97, Andy #1446 "không chặn"): thêm §14b việc chờ điều kiện chuyển từ FID-017 (định nghĩa chuyên gia, spaced strand, 7 lớp Stage 2). Không đổi thiết kế đã duyệt |
| v1.0 | 2026-10-18 | **APPROVED** — Andy #938 (QĐ 56): 7 câu §13 theo đề xuất, chốt #933 (§3.2c); ngưỡng bỏ phiếu 0,6 + số EXP-035 P1 vào §3.6; code `src/lvl/class_card.py` + 14 test |
| v0.1 | 2026-10-18 | Bản đầu — QĐ 54 (Andy #935 "ok": 13 nguyên tắc + D1–D10, CONS-034 §2i); kiến trúc 2 tầng ontology ngành → Class Card dự án; schema entry + Standards Matrix + Class Card; vòng đời; bảng 4 phiên bản; nhãn 3 tầng; đầu ra máy (`unknown`, `accepted`, `confidence: null`, bỏ phiếu D2); đường chữ 7 bước; corpus 6 thực thể; đề xuất sửa FID-002 / 004 / 012 / 014 / 015 / SRS; #933 ghi **đề xuất chờ chốt**; 7 câu §13 |
