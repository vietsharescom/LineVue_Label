# LVL-FID-008 — Pipeline một người dùng: một lệnh chạy vòng slide James (khám phá lớp → cold start → Stage 1 → Stage 2), nhớ trạng thái dự án / lớp / model, hai nguồn nháp (Hydro / LineVue)
ID: LVL-FID-008 | Version: v1.1 | Status: APPROVED | Date: 2026-10-20
Truy vết: slide 3 ô 3 *"Pipeline Build — Start building single-user pipeline version · Establish core auto-labeling loop integration · Prepare base infrastructure for Phase 1 testing"* (SL3-3) → **SRS-P1-005 / 006 / 007** · nghiệm thu **ADD-11a / ADD-11b** (SRS v0.10 §4, Andy #985) · SOFTWARE_ARCHITECTURE "SL3-3: nối FID-001…007 qua `ProjectStore` + sổ sự kiện (FID-008, chưa viết)" · QĐ 12 mục C8 · QĐ 58 · QĐ 60 (sổ cái RPT-018) · **QĐ 62** (15 sửa) · phản biện [LVL-CONS-035](../records/consultations/LVL-CONS-035_20261018_FID008_PIPELINE_PHAN_BIEN.md) (Pilot · Grok · GPT — vòng 1 §2a–§2c → v0.2; **vòng 2 §2d–§2f → v0.3**) · kiểm V0 sổ `hydro_sim` (agent #979) · CT-035 · Andy #965 / #976 / #977 / #978 / #985
Owner: Andy Phan | Author: Claude | Làm ở: (dự kiến) `src/lvl/pipeline.py` (lệnh `python -m lvl.pipeline`) + `tests/test_lvl_pipeline.py`; gọi module đã có, **không viết lại**: `project` / `store` (FID-002) · `split` (FID-009) · `gold` (FID-003) · `vlm_run` / `stored` (FID-001) · `sam3_run` (FID-004) · `score_mask` / `decide` (FID-005) · **`stage1`** (FID-006, #976) · `stage2` / `stage2_models` (FID-007) · `stage0` (FID-012 / 013) · `anchors` (FID-015) · `class_card` (FID-016 — **thêm hàm ghi sự kiện**, §3.7)

> **v1.1 APPROVED — Andy #1166 "approve" (QĐ 74), 2026-10-20.** Nội dung:
> **v1.1 (2026-10-20) — bổ sung P12 theo QĐ 70–73 + [CONS-036](../records/consultations/LVL-CONS-036_20261019_P12_STAGE2_PIPELINE_REQUEST.md) §3 (Pilot · Grok · GPT):** §3.8 bước 4–6 (model EXP-010 s0 · lô M / D · **2 mốc deploy Phase 1A / 1B**) · §3.9 mới (a nhập model thí nghiệm · b cờ pilot ở `enough` · c nguồn nháp model + chế độ thử · d lô đo M / D · e nháp cài sai 4 kiểu 10 % · f luật trùng khung + loại khỏi train + phân xử bất đồng) · tiêu chí P13–P16 · §6 Q5 / Q9 / Q10 · §2 chuyển "so A / B FID-006 bước 3" vào phạm vi. Phần v1.0 giữ nguyên hiệu lực tới khi Andy duyệt v1.1. **Andy duyệt → code §3.9 + test P13–P16 → README EXP P12.**
>
> **v1.0 APPROVED — Andy #991 "approve" (QĐ 63)**: nội dung v0.3; **Q8 = CHO** (`expert_import`, theo khuyến nghị trong bản được duyệt); Q1 = A. Được code `src/lvl/pipeline.py`. (Lịch sử v0.3:) v0.2 = 15 sửa QĐ 62 (vòng 1). v0.3 = 9 bổ sung vòng 2 (Andy #990): Pilot "approve để code" + 3 note · Grok "duyệt sau Q8" + 2 ý · GPT "chấp thuận kiến trúc có điều kiện" + 4 ý — **không nguồn nào đổi kiến trúc**. Q1 = A (khuyến nghị, Andy chưa nêu riêng). Không đổi luật của FID khác; chỉ quy định **thứ tự gọi, cổng, nơi ghi trạng thái, chỗ người làm**, và **thêm** sự kiện taxonomy cho FID-016 (bổ sung, không sửa luật).

## 1. Mục tiêu
Hiện mỗi ô slide James có module + test riêng nhưng chạy rời qua script từng EXP → không ai (kể cả Claude) biết một lớp đang ở bước nào (Andy #975 "thử nghiệm xong lại quên, không có pipeline nhớ"). FID này cho **một lệnh** `python -m lvl.pipeline <project> <bước>` mà:
1. **nhớ** — trạng thái đọc / ghi qua sổ sự kiện `state/events.jsonl` (FID-002) + sổ chạy `reports/pipeline/runs.jsonl`; `status` in **3 chiều** dự án / lớp / model và **bước tiếp** (§3.5);
2. **nối** — đầu ra bước trước là đầu vào bước sau; cổng kiểm trước khi chạy; thiếu → `blocked` + lý do;
3. **dừng ở chỗ người** — gold, YES / NO, sửa CVAT, "đủ nhãn?", giữ model, duyệt Class Card: in đúng việc Andy phải làm, **không tự quyết**;
4. **cắm được nguồn nháp** — Hydro (FID-001 / 004), model Stage 2 (FID-007), LineVue (FID-012 → 016) dùng **cùng** Stage 1 / Stage 2;
5. **không biến kết quả thí nghiệm thành quyết định pipeline** — sự kiện nhập từ EXP gắn nguồn `experiment`, tách khỏi sự kiện đi qua cổng (§3.5).

## 2. Phạm vi
**Làm:** lệnh + các bước §3.1 · bảng trạng thái lớp / model §3.2 · nguồn nháp §3.3 · sổ chạy, chạy lại, phục hồi §3.4 · `status` §3.5 · bảng FID §3.6 · sự kiện taxonomy §3.7 · thử Hydro §3.8.
**Không làm:** model mới / đổi model (FID-010) · đổi luật FID-001…016 · nhiều người dùng / web (SL3-3 một người) · bước **W6 vùng nghi → box** LineVue (chưa có EXP — §3.3c) · ~~so sánh A / B FID-006 bước 3 (sau deploy — Q5)~~ → **v1.1: làm trong P12** (lô đo M / D, §3.9 — QĐ 71).

## 3. Cách làm
### 3.1 Các bước (theo slide James)
| Bước lệnh | Ô slide | FID | Gọi | Vào → ra | Cổng (phải có trước) | Người? |
|---|---|---|---|---|---|---|
| `discover` *(LineVue)* | trước ô 1 | 012 · 013 · 016 | `stage0` (vùng nghi) → gom cụm (cách EXP-035 HDBSCAN) → `class_card` | vùng nghi → cụm (**`cluster_id`** = hiện tượng ứng viên, chưa gắn ontology) → **Class Card `candidate`** + sự kiện `CLASS_CARD_CREATED` (ghi `cluster_id`) | S0 cáp + bản đồ bất thường; ontology nháp | Andy nâng `provisional`; khách xác nhận bằng ảnh → `approved` — **cổng bằng chứng §3.7** |
| `init` | 1 Define class | 002 · 016 | `ProjectStore.load_config` · `StateLog.define_all` · `class_card.validate_card` | `configs/projects/<p>.project.yaml` → lớp DEFINED | yaml hợp lệ; LineVue: Class Card **≥ `provisional`** (pilot nội bộ, cờ "taxonomy tạm"); nhãn **giao khách** chỉ từ `approved` | khai lớp |
| `split` | 0 / lô mới | 009 · 011 | `split.Splitter` | ảnh → vai trò (sổ chia) | DEFINED | — |
| `gold` | 2 Gold set | 003 · 014 | `gold.cvat_task_spec` → (Andy gán) → `import_coco` · `freeze` · `confirm_gold_ready` | gold **phiên bản mới** (không bao giờ ghi đè — `gold.freeze`) → GOLD_READY | phép chia | **gán + xác nhận** |
| `coldstart` | 3 VLM · 4 SAM 3 | 001 · 004 (+ 012 / 013) | nguồn nháp trên **khung gold** · `score_masks` · `write_evaluation` | → DRAFTED → SCORED | GOLD_READY | — |
| `decide` | 5 Good enough? | 005 | `decide.record` | YES → STAGE1_WITH_DRAFTS · NO → STAGE1_FROM_SCRATCH | SCORED | **Andy YES / NO** |
| `batch` | 7 lô mới | 006 §3.1 | `stage1.check_batch` | ảnh TRAIN → manifest lô (hash nội dung + đơn vị; dừng nếu rò) | quyết ô 5 | — |
| `draft` | 8 · 9 | 006 §3.2 | `stage1.gate` · nguồn nháp · `prepare_drafts` · `inject_errors` | lô → nháp truy vết (+ ~5 % cài sai) | manifest lô | — |
| `push` | 10 People verify | 006 §3.3 | `cvat_shapes` · `push_task` | task CVAT: org / tên project CVAT **đọc từ cấu hình dự án** (mặc định org chung LVL `linevue` — FID-006, Andy #311); tên task `<project_id>-<batch_id>`; nhãn task **chỉ lớp của dự án**; trước khi tạo, tìm task trùng tên → dùng lại (chống tạo trùng khi timeout) | nháp; **thử 3 khung đạt (P10)** | — |
| *(Andy sửa CVAT)* | 10 | 006 | — | — | task | **sửa + checklist lớp** |
| `pull` | 10 → lưu | 006 §3.3–3.4 | `pull_task` · `from_cvat` · `Checklist` · `classify_ops` · `save_reviewed` | nhãn đã duyệt (kho riêng, không gold) + số thao tác; ghi `task_id` + hash bản kéo (pull lặp → không nhân đôi) | task đã sửa, checklist đủ | — |
| `enough` | 11 | 006 §3.6 | `enough_report` → `record_enough` | → ENOUGH_LABELS | nhãn đã duyệt | **Andy quyết** |
| `train` | 12 | 007 | `load_reviewed` · `build_manifest` · `train` | model `vK` (artifact: hash trọng số + manifest) → lớp STAGE2 | ENOUGH_LABELS; `pretrain` hợp lệ | — (GPU) |
| `keep` | 16 Kept if better | 007 | `evaluate_keep` → `record_keep` | báo cáo đánh giá → **quyết định** KEPT / REJECTED / INCONCLUSIVE | model + gold decision | **Andy xác nhận ghi** |
| `enable` | 13 (nháp model) | 007 T11 | `drafts_enabled` | bật nguồn (b) **theo lớp** | lớp STAGE2 + model KEPT + đo thời gian FID-006 "nhanh hơn, chất lượng giữ" | **Andy** |
| `due` | 15 | 007 | `count_new` (+ revision §3.4) | số nhãn mới / sửa lại theo lớp → đến hạn? | model đang dùng | — |
| `status` | — | 002 | đọc sổ | §3.5 | — | — |

Vòng Stage 2 (FID-007 bước 5): sau `keep` + `enable`, lô mới lấy nháp nguồn (b) → `push` → `pull` → `due` → `train` lại.

### 3.2 Trạng thái (để khỏi mở FID khác)
**Lớp** (FID-002, `store.ALLOWED` — không đổi): `DEFINED → GOLD_READY → DRAFTED → SCORED → STAGE1_WITH_DRAFTS | STAGE1_FROM_SCRATCH → ENOUGH_LABELS → STAGE2`; `FROZEN` từ bất kỳ. Trước `DEFINED` (LineVue): **vòng đời Class Card** FID-016 `candidate → provisional → approved → deprecated` — ghi bằng **sự kiện** §3.7, **không** thêm trạng thái lớp.
**Model** (tách 4 mức — CONS-035 GPT P0):
| Mức | Ghi ở | Nghĩa |
|---|---|---|
| artifact | `models/stage2/<family>/vK/record.json` (`stage2.train`) | đã train xong, có hash trọng số + manifest + seed |
| evaluation | `reports/stage2/keep/<hash>.json` | đã chấm trên gold decision (`gold_version`, n đơn vị / lớp) |
| decision | sự kiện `MODEL_KEPT / REJECTED / INCONCLUSIVE` (`record_keep`) | người xác nhận ghi |
| enabled | sự kiện `DRAFTS_ENABLED` theo lớp | model được dùng làm nháp **cho lớp đó** |
**Nguồn sự kiện / nhãn:** mỗi sự kiện và mỗi nhãn có `origin` ∈ `pipeline` (đi qua cổng FID-008) · `experiment` (nhập lịch sử từ EXP, kèm mã EXP) · `expert_import` (nhãn chuyên gia có sẵn, vd Hydro TRAIN v3 — **không** gọi là nhãn người sửa nháp). `status` hiện ba loại tách nhau; sự kiện `experiment` **không** mở cổng nào của pipeline (vd EXP-010 KEPT không bật nguồn b); nhãn `expert_import` được train nhưng báo cáo **tách** khỏi nhãn qua Stage 1.

### 3.3 Nguồn nháp (cắm được)
Giao diện: `source.drafts(batch, classes) -> (drafts, meta)`; mỗi nháp `{image_id, image_sha256, class_id, box xywh, mask_rle | None, score, score_kind, source_run_id}` — **`image_sha256` = hash ảnh nguồn lúc suy luận** (từ bản ghi lượt chạy), `prepare_drafts` so với hash trong manifest lô: khác hoặc thiếu → chặn (chống gắn nhầm dự đoán / `source_run_id`); nguồn có cắt / biến đổi ảnh (LineVue c) ghi thêm `crop_of` + hash ảnh gốc; `meta` = `{model, revision, prompt_version, config_hash, sam_version, source_status, proposal_method, evidence_level, limitations}`. **`score_kind`** bắt buộc (`qwen_conf` · `sam3_iou_pred` · `anomaly_map` · `dinov2_knn` · `stage2_conf` …) — điểm các nguồn **không cùng thang**, không so / gộp trực tiếp.
- **(a) `hydro_qwen_sam3`** — FID-001 Qwen + FID-004 SAM 3. Dự đoán lưu (`projects/hydro_sim/preds/<lớp>/sam3_exp0xx_*.jsonl`, V0 #980): **chỉ** bộ trên **20 khung DEV thuộc TRAIN v3** (EXP-005 box / EXP-008 point) dùng lại được, và chỉ khi provenance khớp (hash ảnh, vai trò, prompt, model, cấu hình) → `source_run_id` = run_id trong header tệp; bộ EXP-003 / 006 / 011 chạy trên **khung gold → cấm**. Không khớp → chạy lại GPU trên TRAIN.
- **(b) `stage2_model`** — model mức `enabled` cho đúng lớp (§3.2).
- **(c) `linevue_stage0`** — S0 tách cáp (FID-012) → bản đồ DINOv2 (FID-013, AUROC trong lượt 0,845 — EXP-031) → `stage0.regions` → **box (W6 — chưa đo)** → SAM 3 box → mask (G0, EXP-025) → tên top-3 + bỏ phiếu 0,6 (FID-015 / 016). **Trả `blocked`** tới khi: W6 có EXP đạt · ≥ 1 Class Card `provisional` · Gold LineVue. Không giả nháp.

### 3.4 Sổ chạy · chạy lại · phục hồi
- **Khoá lần chạy** = `project_id + step + class_id` + hash nội dung đầu vào / manifest + hash cấu hình, prompt, model, `pipeline_version` + **phiên bản sổ trạng thái trước khi chạy** (hash sự kiện cuối). Cùng khoá + đầu ra đã xác nhận → bỏ qua ("đã xong ở …"); khác bất kỳ yếu tố nào → lần chạy mới (bước tốn GPU / ghi CVAT: hỏi xác nhận).
- **Thứ tự ghi:** dòng `started` vào `runs.jsonl` → làm việc → kiểm + lưu bền đầu ra (hash) → **mới** ghi sự kiện chuyển trạng thái → dòng `ended`. Có `started` không có `ended` → `recovery_required`: `status` báo; lần chạy sau **kiểm toàn vẹn** đầu ra đã có (hash khớp, đúng khoá lần chạy / manifest hiện tại) — khớp → ghi sự kiện còn thiếu; không khớp / dở → xoá đầu ra tạm, chạy lại; **không bao giờ tự coi là thành công**. Bước gọi CVAT bị timeout → tra task / annotation trên server theo tên + khoá lần chạy trước khi gọi lại.
- **Chặn:** `blocked` chỉ ghi `runs.jsonl` (lý do), **không** chuyển trạng thái, không tạo artifact train.
- **Đồng thời:** khoá tệp `reports/pipeline/run.lock` (cùng cơ chế `store._Lock`); lệnh thứ hai báo bận.
- **Đếm `due`:** nhãn tính theo `(annotation_id, label_revision)`; sửa lại nhãn đã train → revision mới = tính là mới; model ghi `last_trained_label_revision`; Class Card đổi `definition_version` → lớp mới (FID-002), model cũ không dùng cho lớp mới.

### 3.5 `status` = "pipeline nhớ"
In 3 khối: **Dự án** (yaml hợp lệ, phép chia khoá, CVAT nối được) · **Lớp** (lớp · dv · Class Card status · trạng thái · cổng đã qua · **bước tiếp** · việc Andy + link task CVAT) · **Model** (model · mức §3.2 · bật cho lớp nào · dựa trên đánh giá nào). Bước tiếp suy từ **máy trạng thái + điều kiện tiên quyết** §3.1, không từ sự kiện cuối (vd có nhãn nhưng checklist thiếu → "hoàn tất checklist", không phải `train`). Sự kiện `experiment` hiện ở mục riêng "đã có ở mức thí nghiệm". `progress.py` (QĐ 57) đọc bảng này vào sổ cái RPT-018.

### 3.6 Mọi FID nằm ở đâu
| FID | Vai trò |
|---|---|
| 001 | nguồn (a) — Qwen |
| 002 | dự án, lớp, sổ trạng thái (`init`, `status`) |
| 003 | `gold` |
| 004 | SAM 3 trong nguồn (a), (c) |
| 005 | `coldstart` (chấm) + `decide` |
| 006 | `batch` · `draft` · `push` · `pull` · `enough` |
| 007 | `train` · `keep` · `enable` · `due` + nguồn (b) |
| 009 / 011 | `split` |
| 012 / 013 | `discover` + nguồn (c) |
| 014 | `gold` LineVue (kiểm nhãn khách, Gold 3 giai đoạn) |
| 015 / 016 | `discover` · `init` (Class Card, phenomenon → class) + đặt tên trong nguồn (c) |

### 3.7 Sự kiện taxonomy (bổ sung cho FID-016, không đổi luật)
`class_card` thêm hàm ghi vào **cùng** `state/events.jsonl` (chuỗi hash FID-002), `kind` ∈ `CLASS_CARD_CREATED` · `CLASS_CARD_PROVISIONAL` · `CLASS_CARD_APPROVED` · `CLASS_CARD_RENAMED` · `CLASS_CARD_DEPRECATED` · `ALIAS_ADDED` · `ONTOLOGY_UPDATED`; mỗi sự kiện: `class_id` / `onto_id`, người + `authority_level`, lý do, phiên bản cũ → mới, hash Class Card. Chuyển vòng đời kiểm bằng `class_card.check_transition` (đã có — kiểm **thẩm quyền**); đổi tên kiểm `classify_change` / `check_versions` (đã có). → "Deposit" đổi thành "Contamination" truy được trong sổ, không chỉ qua git.

**Cổng bằng chứng vòng đời** (Pilot r2 note A — bổ sung cho cổng thẩm quyền; số ảnh theo **PA-015** Andy đã duyệt 2026-10-12, không đặt số mới):
| Chuyển | Cần có (thiếu → chặn) |
|---|---|
| `candidate → provisional` | định nghĩa chữ (bao gồm / loại trừ) · **3–5 ảnh dương + 1–3 ảnh âm khó** từ TRAIN · người xem có `authority_level` ∈ {project_owner, technical_expert, customer_acceptance} |
| `provisional → approved` | `validate_card` đạt đủ `CARD_REQUIRED` (gồm `acceptance_rule`) · từ vựng / alias đã duyệt · bộ anchors FID-015 · người `technical_expert` (định nghĩa) + `customer_acceptance` (luật chấp nhận) |
**Hiện tượng ≠ lớp** (Pilot r2 note B): đã có ở FID-016 — `onto_id` (hiện tượng vật lý) tách `class_id` (lớp dự án), tầng chấp nhận riêng (§3.5 FID-016); bổ sung `cluster_id` cho hiện tượng **chưa** gắn ontology (bước `discover`).
**Ontology registry** (Pilot r2 note C): đúng tệp FID-016 đã thiết kế `configs/ontology/<ngành>_vX.yaml` (từ vựng `exact_synonym` / `related_term` … map deposit / residue / contamination về một `onto_id`); **chưa tạo** (V0) — tạo cùng việc ontology nháp FID-016 §10; `ONTOLOGY_UPDATED` ghi hash tệp này.

### 3.8 Thử Phase 1 trên Hydro (Q1 = A)
Sổ `projects/hydro_sim/state/events.jsonl` (V0 #979): 7 lớp × dv 1 + dv 2 (gold v2) đã tới STAGE1_WITH_DRAFTS; **chưa** ENOUGH_LABELS / STAGE2 / MODEL_*.
1. `status` → nhập EXP-010 ô 16 như **sự kiện `experiment`** (Q7) — không mở cổng.
2. **Stage 1 — `welded_strand`:** `batch` 20 khung DEV (TRAIN v3) → `draft` (nguồn a, dự đoán lưu EXP-008 point 4B / EXP-005 box, provenance khớp) → **thử CVAT 3 khung (P10)** → `push` lô → Andy sửa + checklist → `pull` → `enough` (Andy).
3. **Stage 2 — cả 7 lớp (Q8):** cần ENOUGH_LABELS cho lớp được train → nhãn đã duyệt của welded (`origin = pipeline`) + nhãn chuyên gia TRAIN v3 cho 6 lớp còn lại (`origin = expert_import`) → `train` 1 seed → `keep` trên gold decision v2. `evaluate_keep` **đã** trả theo lớp `INSUFFICIENT_CLASS_EVIDENCE` khi < 5 đơn vị (`stage2.MIN_GROUPS`; EXP-010: 6 / 7 lớp — V0) → chỉ **kết luận gộp**; theo lớp ghi đúng INSUFFICIENT, không ép KEPT / REJECTED. Gold Hydro đã được đọc nhiều lần để chọn cách làm → báo **mức tiếp xúc** (`stage2_gold_reads.jsonl`), **không** gọi là test độc lập.
4. **(v1.1, QĐ 70)** bước 3 dùng **model EXP-010 seed 0 nhập qua `import_model`** (§3.9a) thay cho `train` lại; lệnh `train` được kiểm bằng một lần train thử ngắn, model thử không dùng.
5. **(v1.1, QĐ 71)** lô đo **M / D** 40 khung (§3.9d) = FID-006 bước 3.
6. **(v1.1, QĐ 73) Hai mốc deploy:** **Phase 1A** = bước 1–4 chạy trọn, có sổ / cổng / người quyết / không ghi đè (= ADD-11a; khớp slide 3 *"single-user pipeline version · core auto-labeling loop integration"*) · **Phase 1B** = 1A + lô M / D đạt tiêu chí chốt trước (M nhanh hơn D, chất lượng không kém). Báo cáo ghi rõ đạt mốc nào; 1A đạt **không** suy ra 1B.
7. Kết quả → README EXP mới, báo **tách**: **ADD-11a** (các bước nối đúng, cổng chạy, CVAT khứ hồi đúng, sổ truy vết + phục hồi được) · **ADD-11b** (quyết định model + mức bằng chứng; "Stage 1 thật = chỉ welded", "Stage 2 = hỗn hợp 1 pipeline + 6 expert_import"). ADD-11a đạt **không** suy ra ADD-11b đạt; welded 0,79 (EXP-011) là số thí nghiệm, không phải chất lượng triển khai; ghi chưa so A / B.

### 3.9 Bổ sung P12 (v1.1 — QĐ 70 / 71 / 72, CONS-036 §3)
Kiểm V0 code trước khi viết (2026-10-20): `stage1.gate` cho lớp ENOUGH_LABELS / STAGE2 **giữ chế độ Stage 1 cũ** → bước `draft` hiện **không** kiểm `DRAFTS_ENABLED`; nguồn nháp (b) model Stage 2 **chưa có lớp nguồn** (chỉ `StoredSam3Source`, `LineVueStage0Source`); `enable` chỉ nhận `MODEL_KEPT` origin pipeline và đòi số đo thời gian → **vòng gà–trứng** (số đo cần nháp model trước khi bật).
| # | Bổ sung | Cách làm (không đổi FID-002 / 006 / 007) |
|---|---|---|
| a | **Nhập model thí nghiệm** (QĐ 70) — bước mới `import_model` | Người (`--by` + lý do) nhập checkpoint có sẵn: ghi `models/stage2/<family>/vK/record.json` cùng khuôn `stage2.train` (hash trọng số **tại chỗ**, không chép tệp; manifest / cấu hình / seed / ngưỡng từ RUN_INFO + results EXP) + `origin = experiment`, `exp_id`, `trained_on` (vd "TRAIN v3 nhãn chuyên gia — **không** gồm nhãn pipeline"). Chuyển lớp ENOUGH_LABELS → STAGE2 như `train`. Quyết định `keep` sau đó **đi qua cổng pipeline** (sự kiện ghi `model_origin = experiment`) → `enable` chấp nhận model này. P12: EXP-010 seed 0 (box `box_s0/checkpoint_best_total.pth` + mask `m2f_s0/best/model.safetensors`) |
| b | **Cờ pilot ở `enough`** (S1) | `basis.mode = pilot_pipeline_validation` (không thêm trạng thái); `status` hiện "ENOUGH_LABELS (pilot)" khi sự kiện mang cờ này |
| c | **Nguồn nháp (b) `stage2_model`** + **chế độ thử** (S4) | Nguồn đọc dự đoán model đã lưu (`score_kind = stage2_conf`, `source_run_id`, `image_sha256`); `draft` với nguồn này **bị chặn** trừ khi lớp có `DRAFTS_ENABLED` **hoặc** `trial = True` + `--by` + lý do → nháp mang cờ `trial`; lô thử là nơi đo thời gian cho `enable`. Không `enable` lớp `INSUFFICIENT_CLASS_EVIDENCE` (QĐ 72) |
| d | **Lô đo M / D** (QĐ 71, = FID-006 bước 3) | Chọn trước 40 khung TRAIN (dương + âm theo nhãn chuyên gia, không trùng lô cũ, không gold / hold), chia ngẫu nhiên theo nhóm (lớp, đoạn video; seed ghi sổ) thành 2 lô: **M** (nháp model, chế độ thử, cài sai 10 %) và **D** (không nháp — nguồn rỗng); 2 task CVAT, Andy làm xen kẽ; ghi giờ bắt đầu / kết thúc mỗi task. Đo: giây / khung, ACCEPT / EDIT / DELETE / ADD, IoU nháp → cuối, khớp chuyên gia, bỏ sót, sai lớp, nháp cài sai bị bắt — báo **dương / âm riêng**. Tiêu chí thành công chốt trong README EXP P12 trước khi Andy làm |
| e | **Nháp cài sai nhiều kiểu** (S6, gộp CT-038) | `inject_errors` thêm: box lệch (sửa lỗi box rộng hết khung) · mask cả cáp · sai lớp · nháp giả trên khung âm; tỉ lệ 10 % |
| f | **Luật trùng khung + loại khỏi train** (S7) | Khung có nhãn pipeline → dùng nhãn pipeline, bỏ nhãn `expert_import` cùng khung (ghi số khung bị thay); danh sách `excluded_from_train` (khung 354 tới khi Andy phân xử) — `build_manifest` bỏ các khung này. **Phân xử bất đồng người ↔ chuyên gia** (QĐ 73): Claude làm ảnh so sánh (vùng phóng to + mẫu lớp từ nhãn chuyên gia **TRAIN**, không dùng gold) → Andy chọn → ghi **nhãn sửa** (`label_revision` + 1, lý do, người), bản cũ giữ trong kho; xong mới gỡ khỏi `excluded_from_train`. Khung 354: ảnh [figs/khung354_so_sanh.png](../records/reports/LVL-RPT-020_20261019_FID008_PIPELINE_STAGE1_CVAT/figs/khung354_so_sanh.png) |

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Đạt khi |
|---|---|---|
| P1 | Cổng | Thiếu điều kiện §3.1 → `blocked` + lý do trong `runs.jsonl`; không sự kiện trạng thái, không artifact train |
| P2 | Không tự quyết | `gold` / `decide` / `enough` / `keep` / `enable` / duyệt Class Card không có đường tự động; thiếu `--by` + lý do → lỗi; không đường vòng CLI |
| P3 | Chạy lại | Cùng khoá §3.4 → không sự kiện mới; đổi nội dung tệp giữ tên / đổi cấu hình / đổi prompt → lần chạy mới |
| P4 | Truy vết | Dòng `runs.jsonl` có hash đầu vào + manifest + cấu hình + đầu ra + `git_commit`; model có hash trọng số + manifest + báo cáo đánh giá |
| P5 | Nguồn nháp | (a) + nguồn giả cùng giao diện, có `score_kind` + `source_run_id`; (c) `blocked` có lý do |
| P6 | `status` | Đúng 3 chiều + bước tiếp qua mọi trạng thái lớp × mức model × vòng đời Class Card; tách `origin` experiment / pipeline |
| P7 | Trọn vòng giả | Dự án giả `discover` → … → `due` chạy hết (adapter giả, CVAT giả) |
| P8 | Phục hồi | Test: chết giữa ghi tệp và ghi sự kiện · đầu ra có nhưng thiếu sự kiện (khớp → ghi bù; hỏng / thiếu → chạy lại, không coi là xong) · chạy lại sau phục hồi · 2 lệnh cùng lúc · pull CVAT lặp không nhân đôi · `push` timeout không tạo task trùng · bước trước xong, bước sau bị chặn |
| P9 | Chống rò Gold (test âm) | Ảnh gold đổi tên / copy sang thư mục khác · dự đoán lưu chạy trên gold · nháp có `image_sha256` khác hash ảnh trong lô (gắn nhầm `source_run_id`) · ảnh hold → **đều bị chặn** |
| P10 | CVAT | (a) test tự động hình học: box / mask chạm mép ảnh, nhiều đối tượng cùng ảnh, sửa / thêm / xoá, mask rỗng bị chặn (bổ sung test `stage1`; T4 FID-006 đã đạt box / OBB / polygon / point / mask có lỗ) · (b) cấu hình CVAT theo dự án: task Hydro không mang nhãn / tên LineVue và ngược lại · (c) **thử thật 3 khung** (smoke test): push → sửa → pull khớp (loại, toạ độ, mask, `annotation_id`) trước lô đầu |
| P11 | Taxonomy | Mỗi sự kiện §3.7 ghi đúng chuỗi hash; chuyển vòng đời sai thẩm quyền **hoặc thiếu bằng chứng** (bảng §3.7) bị chặn; **nhãn giao khách chỉ từ Class Card `approved`** (test cứng: `provisional` → chỉ pilot nội bộ, có cờ "taxonomy tạm") |
| P12 | Hydro thật | §3.8 chạy trọn; README EXP báo **ADD-11a / 11b tách** |
| P13 | Nhập model (v1.1) | `import_model` thiếu `--by` / lý do → lỗi; hash trọng số sai / tệp thiếu → chặn; record có `origin = experiment` + `exp_id`; `keep` sau đó ghi `model_origin`; `status` tách model nhập vs train qua pipeline |
| P14 | Chế độ thử (v1.1) | `draft` nguồn `stage2_model` không `DRAFTS_ENABLED`, không `trial` → `blocked`; `trial` thiếu người / lý do → lỗi; nháp thử mang cờ `trial`; `enable` lớp INSUFFICIENT → `blocked` |
| P15 | Cờ pilot + trùng khung (v1.1) | `enough` mang `basis.mode` pilot → `status` hiện "(pilot)"; nhãn pipeline thay `expert_import` cùng khung; khung `excluded_from_train` không vào manifest |
| P16 | Lô đo M / D (v1.1) | Chia ngẫu nhiên tái lập (seed); M ∩ D = ∅; không khung gold / hold / lô cũ; D không có nháp; cài sai đủ 4 kiểu (test `stage1`) |

## 5. Test / phép đo
`tests/test_lvl_pipeline.py`: dự án giả (`_lvl_world`), nguồn nháp giả, CVAT giả (client giả trả shape đã sửa), adapter train giả → P1–P9, P11. P10 = thử thật 3 khung (ghi `runs/`). P12 = EXP mới (README duyệt trước khi chạy GPU).

## 6. Rủi ro + câu hỏi cho Andy
| # | Câu hỏi | Trạng thái |
|---|---|---|
| Q1 | Lớp thử: gold decision v2 số đơn vị / lớp deposit 5 · spaced 4 · broken 3 · crushed 3 · long scratch 2 · welded 1 · bent 1 (`EXP-010/results/keep_o16.json`) | **A (áp khuyến nghị, QĐ 62):** Stage 1 `welded_strand` (nháp tốt nhất — EXP-011 point 4B 0,79) + Stage 2 cả 7 lớp, ô 16 **gộp**; theo lớp báo INSUFFICIENT đúng thực tế. Andy đổi được khi duyệt |
| Q2 | Dự đoán lưu | Dùng lại khi provenance khớp (§3.3a); không khớp → chạy lại trên TRAIN |
| Q3 | Cỡ lô | ~20 khung — **chỉ đo quy trình + thời gian**, không kết luận recall / chất lượng model |
| Q4 | Nháp cài sai | ~5 %, seed + số thực tế ghi sổ (tham số thí nghiệm, không phải mức tối ưu) |
| Q5 | So A / B | ~~Sau deploy~~ → **v1.1: trong P12** — lô M / D 40 khung (QĐ 71); là điều kiện mốc Phase 1B (QĐ 73) |
| Q9 | (v1.1) Định nghĩa deploy | **Chốt QĐ 73:** Phase 1A (ADD-11a) / Phase 1B (+ bằng chứng nháp giúp người). Ngày deploy **chưa chốt** (PA-042) |
| Q10 | (v1.1) Model cho P12 | **Chốt QĐ 70:** nhập checkpoint EXP-010 seed 0 (box F1 0,655 — cao nhất 3 seed, trùng seed quy ước); mask nháp = Mask2Former s0 (QĐ 72); không train lại |
| Q6 | Seed Stage 2 | 1 seed khi deploy (lưu seed + cấu hình); 3 seed khi báo James, cùng split / cách chấm, không chọn seed tốt nhất |
| Q7 | EXP-010 ô 16 | Nhập như **sự kiện `experiment`** (kết quả lịch sử), không phải quyết định pipeline |
| Q8 | Stage 2 dùng nhãn chuyên gia TRAIN v3 cho 6 lớp chưa qua Stage 1 (§3.8 bước 3) — **câu duy nhất còn chặn code** (Grok r2, GPT r2) | **Khuyến nghị (Claude + Grok r2): CHO** nhập `origin = expert_import`, báo ADD-11b tách "Stage 1 thật = welded" / "Stage 2 = hỗn hợp". Không cho → chỉ train welded, ô 16 không kết luận được (1 đơn vị gold). **Andy chốt** |
| R1 | Nháp Hydro yếu (ACCEPT 0 — EXP-005 / 008) | Pilot đo thật; ma trận FID-006 §3.4 có thể chuyển lớp sang gán từ đầu |
| R2 | Gold Hydro đã nhiều lần dùng để chọn (gold_reads) | Báo mức tiếp xúc gold trong README EXP, không gọi là test độc lập |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-20 | **APPROVED** — Andy #1166 "approve" (QĐ 74). §3.9 + P13–P16 theo QĐ 70 (nhập checkpoint EXP-010 s0, Andy #1157) · QĐ 71 (lô đo M / D 40 khung, #1160) · QĐ 72 (CONS-036 §3 S1–S9, #1161) · QĐ 73 (Phase 1A / 1B, phân xử khung 354, #1164); §3.8 bước 4–6; §6 Q5 / Q9 / Q10; §2 so A / B chuyển vào phạm vi. Chờ Andy duyệt → code (#1165) |
| v1.0 | 2026-10-19 | **APPROVED** — Andy #991 "approve" (QĐ 63); Q8 = cho `expert_import`; không đổi nội dung v0.3 |
| v0.3 | 2026-10-19 | Andy #990 "viết lại cập nhật phản biện hợp lý đúng nhất" — 9 bổ sung vòng 2 (CONS-035 §2d–§2f; cả 3 nguồn không đổi kiến trúc): **Pilot** cổng bằng chứng vòng đời Class Card (số ảnh theo PA-015) · `cluster_id` · trỏ ontology registry FID-016; **Grok** `origin = expert_import` · P11 test cứng "giao khách chỉ từ approved"; **GPT** `image_sha256` nguồn khớp manifest lô (P9) · CVAT cấu hình theo dự án + task `<project_id>-<batch_id>` + chống tạo trùng khi timeout · P10 hình học (mép ảnh, nhiều đối tượng) + test chéo dự án · P8 phục hồi kiểm toàn vẹn. §3.8 ghi rõ INSUFFICIENT theo lớp (đã có trong `evaluate_keep`), mức tiếp xúc gold, ADD-11a ⇏ 11b. Q8 ghi khuyến nghị "cho" — Andy chốt |
| v0.2 | 2026-10-18 | 15 sửa QĐ 62 (Andy #985 "đồng ý"; [CONS-035](../records/consultations/LVL-CONS-035_20261018_FID008_PIPELINE_PHAN_BIEN.md)): bước `discover` + cổng `init` nhận `provisional` + sự kiện taxonomy §3.7 + `status` 3 chiều / vòng đời Class Card / tách `origin` + bảng trạng thái lớp & 4 mức model §3.2 + bước `enable` + khoá chạy lại theo hash, `recovery_required`, khoá đồng thời, revision nhãn cho `due` §3.4 + `score_kind` / `source_run_id` + P8 phục hồi / P9 chống rò / P10 CVAT 3 khung / P11 taxonomy + ADD-11a / 11b + Q1 = A, Q7 `experiment`, Q8 mới (nhập nhãn chuyên gia cho Stage 2) |
| v0.1 | 2026-10-18 | Bản đầu — Andy #978 "viết ngay" (sau #977). Sửa #980: chỉ dự đoán lưu trên 20 DEV (TRAIN) dùng lại; #979: sổ hydro_sim + Q1 mâu thuẫn số đơn vị gold |
