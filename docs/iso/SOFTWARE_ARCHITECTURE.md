# SOFTWARE_ARCHITECTURE.md — Kiến trúc + thiết kế LineVue_Label (LVL) | ISO/IEC/IEEE 42010 + 1016 | v0.2 DRAFT
# Version History:
# v0.2  2026-10-11  §4b code đã có (FID-001); §5.1 thiết kế cold start cho FID-001 / 002 / 005 (sơ đồ module, hợp đồng dữ liệu, luồng trạng thái); §5.4 công cụ đo Phase 1 — Gantt việc 3, quyết định 18 (LVL-RPT-003); Jira LVL-29.
# v0.1  2026-10-11  Viết mới từ đầu, chỉ từ `docs/records/source/` (3 slide James 09/10 + lời Andy) — Andy: "làm lại từ đầu … Làm mới hoàn toàn" · "tất cả phải dựa vào đây D:\LineVue_Label\docs\records\source". Bản cũ (dựng từ dự án cũ) đã bỏ — còn trong git `3947906` (CA-004).
# Trạng thái: DRAFT — chờ Andy duyệt (sau SRS). Yêu cầu (CÁI GÌ): SRS.md.
# Chuẩn tham chiếu: ISO/IEC/IEEE 42010 (kiến trúc), 1016 (thiết kế) — khung, không xin chứng nhận.
# ============================================================================

## 1. TỔNG QUAN — luồng theo slide
Nguồn: [all.jpg](../records/source/20261009_james_slides/all.jpg) (SL1, SL2). Mã ô slide: SRS §0.
```
COLD START (mỗi lớp, mỗi dự án — SL1)
  1 Define class (type, anchors, prompts)
  → 2 Build gold set (người gán, không bao giờ train)
  → 3 VLM finds items (box / điểm; Qwen tại chỗ; GPT chỉ khi dữ liệu công khai)
  → 4 SAM 3 makes masks (box prompt → mask → OBB)
  → 5 Good enough? (chấm nháp trên gold set)
       ├─ YES → Stage 1 với nháp VLM + SAM 3 (người kiểm, sửa)
       └─ NO  → Stage 1 người gán từ đầu trong CVAT

STAGE 1 — chưa có model pre-label (SL2 trên)
  lô ảnh khách → VLM → SAM 3 → người sửa trong CVAT, lưu nhãn → Enough labels to train? (e.g. [ ] images)
       ├─ NO  → lô tiếp, lặp Stage 1
       └─ YES → Stage 2

STAGE 2 — model pre-label riêng của dự án (SL2 dưới)
  Train model v1 (mọi nhãn đã duyệt) → model nháp box + mask → người sửa trong CVAT, lưu nhãn
  → Retrain due? (N nhãn mới từ lần train trước)
       ├─ NO  → lô tiếp, lặp Stage 2
       └─ YES → Retrain — chỉ giữ nếu tốt hơn trên gold set
```

## 2. CÁC THÀNH PHẦN (theo chú thích màu trên slide)
| Thành phần | Màu slide | Làm gì | Ở bước | SRS |
|---|---|---|---|---|
| **VLM** | vàng | tìm vật, trả box / điểm; Qwen tại chỗ, GPT chỉ khi dữ liệu công khai | SL1-3, SL2-1b | SRS-CS-005, 006; ST1-002 |
| **Segmentation — SAM 3** | xanh dương | box prompt → mask → OBB | SL1-4, SL2-1c | SRS-CS-007; ST1-003 |
| **Model pre-label** | xanh dương (nháp) / xanh lá (train) | train trên nhãn đã duyệt; nháp box + mask; train lại khi đến hạn | SL2-2a, 2b, 2e | SRS-ST2-001, 002, 005 |
| **Người — CVAT** | cam | gán gold set; kiểm / sửa nháp; gán từ đầu khi cold start thất bại | SL1-2, SL1-Y, SL1-N, SL2-1d, SL2-2c | SRS-CS-002, 009, 010; ST1-004; ST2-003 |
| **Gold set** | — | chấm mọi model, bây giờ và sau này; không bao giờ train | SL1-2, SL1-b, SL1-5, SL2-2e | SRS-CS-003, 004, 008; ST2-005 |
| **Quyết định** | nét đứt | Good enough? · Enough labels to train? · Retrain due? | SL1-5, SL2-1e, SL2-2d | SRS-CS-008; ST1-005; ST2-004 |

## 3. LUẬT TUYỆT ĐỐI (có trên slide)
1. **Gold set không bao giờ dùng để train** (SL1-2, SL1-b).
2. **Gold set chấm mọi model**, bây giờ và sau này (SL1-b).
3. **Dữ liệu khách không bao giờ gộp** giữa dự án; mỗi dự án bắt đầu từ cold start (SL1-a).
4. **GPT chỉ khi dữ liệu công khai**; còn lại Qwen tại chỗ (SL1-3, SL2-1b).
5. **Model train lại chỉ được giữ nếu tốt hơn trên gold set** (SL2-2e).
6. Cold start chạy **một lần cho mỗi lớp, mỗi dự án**; lớp vào vòng ở thời điểm khác nhau (SL1-a).

## 4. NGOÀI PHẠM VI KIẾN TRÚC
Mọi thứ không có trên slide (đề xuất ở SRS §4) — chỉ vào kiến trúc khi Andy duyệt.

## 4b. CODE Ở ĐÂU
Code **viết mới trong LVL** — quyết định của Andy, không phải đề bài (SRS §5b D-02; [20261011_andy_yeu_cau.md](../records/source/20261011_andy_yeu_cau.md) §3: "làm mới vì model khác như qwen families"): `src/` + `tests/`, theo LVL-FID đã APPROVED. **Đã có (2026-10-11):** `src/lvl/` theo LVL-FID-001 v2.0 (project, data, score, stored, vlm_run, bench, figs) + `tests/test_lvl_score.py`. FID-002, 005 đã thiết kế (§5.1), chưa code.

## 5. THIẾT KẾ CHI TIẾT (điền khi viết FID — mỗi FID thêm vào mục của mình **trước khi làm**)
### 5.1 CS — Cold start
Thiết kế chi tiết từng phần nằm ở FID (nguồn duy nhất). Ở đây chỉ có cách các phần ghép với nhau.

**Sơ đồ module** (`src/lvl/`):
```
project.yaml ─► project.py (validator duy nhất) ─► store.py ProjectStore(project_id)   ◄── MỌI đọc / ghi dữ liệu dự án
                                                    │  projects/<project_id>/{data, gold, preds, scores, models, cache, logs, reports, state}
   ô 1 Define class ─────────────────────────────────┤  state/events.jsonl  (sổ sự kiện, chuỗi hash — FID-002)
   ô 2 Gold (FID-003) ─► GOLD_READY ────────────────┤
   ô 3 VLM  vlm_run.py (FID-001, từng lớp) ─► preds ─┤
   ô 4 SAM 3 (FID-004) ─► mask / OBB ─► preds ───────┤
   ô 5 score.py + score_mask.py (FID-005) ─► scores/<class_id>/<evaluation_id>.json
         └─► decide.py ─► gọi hàm chuyển trạng thái của FID-002 ─► YES: STAGE1_WITH_DRAFTS · NO: STAGE1_FROM_SCRATCH
```

**Hợp đồng dữ liệu giữa FID:**

| Dữ liệu | Sinh bởi | Dùng bởi | Khoá nhận diện |
|---|---|---|---|
| Khai báo dự án / lớp | người (FID-002) | mọi FID | `project_id`, `class_id`, `definition_version` |
| Gold + nhãn | FID-003 | FID-005 (chỉ chấm) | `annotation_hash`, `dataset_manifest_hash`, `gold_role` |
| Nháp box / điểm | FID-001 | FID-004, FID-005 | `project_id`, `class_id`, `definition_version`, prompt, model + revision |
| Nháp mask / OBB | FID-004 | FID-005 | như trên + box VLM gốc |
| Tệp chấm | FID-005 | người, FID-002, FID-007 | `evaluation_id` (không ghi đè) |
| Sự kiện trạng thái | FID-002 (chỉ qua hàm) | mọi FID | sổ ghi nối tiếp + chuỗi hash |
| Danh sách hash ảnh + đơn vị gold | FID-005 | FID-007 (kiểm trước train) | — |

**Luồng trạng thái lớp** (FID-002 §3.2):
```
DEFINED → GOLD_READY → DRAFTED → SCORED → YES / NO → STAGE1_* → ENOUGH_LABELS → STAGE2
```
- Mọi chuyển cần bằng chứng có hash.
- YES / NO / ENOUGH_LABELS do **người** quyết.
- Đơn vị lùi cần Andy xác nhận trước khi quyết (quyết định 19).

**Luật tuyệt đối → nơi ép buộc trong code:**

| Luật (§3) | Ép ở đâu |
|---|---|
| 1 Gold không train | FID-005 xuất hash ảnh + đơn vị gold; FID-007 kiểm giao nhau trước train; không chọn prompt / ngưỡng trên gold |
| 2 Gold chấm mọi model | Một bộ chấm (`score.py` / `score_mask.py`) cho mọi model; so 2 model chỉ khi cùng hash gold |
| 3 Không gộp dữ liệu khách | `ProjectStore`: `resolve().is_relative_to(project_root)`; mọi tệp mang `project_id` |
| 4 GPT chỉ khi công khai | Cờ `data_public` trong khai báo dự án; adapter GPT từ chối nếu `false` (thiết kế, chưa code) |
| 6 Một lần mỗi lớp | Trạng thái theo `(class_id, definition_version)`; đổi định nghĩa = phiên bản mới, cold start lại |
### 5.2 ST1 — Stage 1
### 5.3 ST2 — Stage 2
### 5.4 P1 — Việc Phase 1 (GPT test, Qwen, pipeline một người dùng)
- **SL3-2 (Qwen tại chỗ, so model độc quyền)** dùng chính công cụ cold start: `vlm_run.py` + `score.py` (FID-001), chạy bằng `scripts/run_exp.py` → [LVL-EXP-001](../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/README.md).
  - Hydro chỉ là dự án mô phỏng.
  - Dự đoán đã lưu của GPT / RF-DETR / YOLO đọc qua `stored.py` (chỉ dữ liệu).
- **SL3-1 (GPT ~50 ảnh LineVue):** cùng công cụ, thêm adapter GPT; **bị chặn**, vì chưa có dữ liệu LineVue (OPN-01).
- **SL3-3 (pipeline một người dùng):** nối FID-001…007 qua `ProjectStore` + sổ sự kiện (FID-008, chưa viết).
