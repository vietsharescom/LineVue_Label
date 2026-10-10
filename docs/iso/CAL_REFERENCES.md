# CAL_REFERENCES.md — đường dẫn tham khảo lại Auto-Label (CAL) | LVL
Version: v1.1 | Date: 2026-10-10 | **CAL commit tham chiếu: `3478f70`** (repo `D:\Auto_Label`, nhánh `main`; code D.1 + D.2 ở `fa021f0`; v1.0 trỏ `8fc60d7` — `8fc60d7..3478f70` chỉ khác tài liệu CAL, không đổi đường dẫn nào trong bảng; tệp đã chép giữ bản @ `8fc60d7` theo COPY_MANIFEST) | Template ISO: `D:\ISO_framework` tag `iso-framework-v1.1` (`6fa186f`)
Nguồn: CAL-RPT-025 §7d.3. **Chỉ đọc** từ LVL, không chép, không ghi vào `D:\Auto_Label`. Mở đúng phiên bản: `git -C D:\Auto_Label show 3478f70:<đường dẫn>` hoặc `git -C D:\Auto_Label checkout 3478f70` (nhớ quay lại `main`).
Đường dẫn ở CAL đổi → sửa bảng này + cập nhật hash trong cùng một commit LVL.

| Cần tra | Đường dẫn | Ghi chú |
|---|---|---|
| Repo CAL (code lõi) | `D:\Auto_Label\` | dùng theo tag; yêu cầu sửa lõi → PENDING LVL mục "Yêu cầu gửi CAL" |
| CLI chạy pipeline | `D:\Auto_Label\src\autolabel\cli.py` (`python -m autolabel run [LỚP…] -c config.yaml`); cấu hình mẫu `D:\Auto_Label\config\run.production.yaml` | FID-902 CAL |
| Kiến trúc + registry FID | `D:\Auto_Label\docs\architecture\CAL-ARC-001_PIPELINE_ARCHITECTURE.md`, `D:\Auto_Label\docs\architecture\CAL-ARC-002_FID_ROADMAP.md`, `D:\Auto_Label\config\fid_registry.json` | |
| **Dữ liệu Hydro gốc** (public, CC BY-NC-SA — dataset thử chính LVL Phase 1) | `D:\Auto_Label\data\raw\CableInspect-AD\` (`Cable_1…3\`, `cable_N.json`, `cable_N_seg.json`, `license.txt`) | ngoài git CAL; đọc tại chỗ |
| Manifest Hydro (M2, schema 3) | `D:\Auto_Label\data\processed\manifest\` | CAL sẽ dựng lại (CAL CT-139) — kiểm `manifest_meta.json` `schema_version` = 3 trước khi dùng |
| Phép chia theo lỗi vật lý | `D:\Auto_Label\docs\records\exp_data\CAL-FID-102-shared-split\`; `D:\Auto_Label\docs\features\CAL-FID-102_20260921_SPLIT_BY_DEFECT_ID.md` | |
| Chuẩn lớp Hydro (Table S1) | `D:\Auto_Label\docs\records\CAL-DSC-001_20260921_CABLEINSPECT_AD.md` §5 (+ `_EN.md`); `D:\Auto_Label\docs\records\CAL-RES-001_20260922_TABLE_S1_STANDARDS_AND_DATASET_SURVEY.md` | mẫu "chuẩn lớp" |
| Chuẩn đánh giá | `D:\Auto_Label\docs\governance\CAL-GOV-004_CV_EVALUATION_STANDARD.md`; `D:\Auto_Label\docs\features\CAL-FID-601_20260921_MATCHING_METRICS.md`, `CAL-FID-611_20261009_CROSS_CABLE_VALIDATION.md`, `CAL-FID-703_20261001_COMPARE_AND_SWAP_RULE.md` | |
| Hình học hộp xoay M2 | `D:\Auto_Label\docs\features\CAL-FID-101_20260921_MANIFEST_FRAME_LOADER.md` §11; `D:\Auto_Label\docs\records\CAL-RES-036_20261009_ROTATED_BOX_CLIP_VERIFICATION.md` | quy ước góc (CLM-335) |
| Cold start trên Hydro | `D:\Auto_Label\docs\features\CAL-FID-218_20261006_COLD_START_SIMULATION.md` | |
| Xuất nhãn | `D:\Auto_Label\docs\features\CAL-FID-505_20260930_EXPORT_REVIEWED_DATASET.md` | |
| Model production + khoá | `D:\Auto_Label\models\production\`; `D:\Auto_Label\config\production_lock.json`; `D:\Auto_Label\config\model_registry.json` | |
| Trọng số mô hình nền | `D:\Auto_Label\models\sam2-hiera-tiny\`, `sam2.1-hiera-large\`, `sam3\`, `hq-sam2\`, `grounding-dino-tiny\`, `owlv2-base-patch16-ensemble\`, `dinov2-small\` | kiểm licence (SoA A.8.2) |
| Số đo VLM (GPT / Qwen / InternVL) | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-016-gpt6astra-vs-others\`, `CAL-EXP-051-gpt6-full-val\`, `CAL-EXP-052-gpt6-polygon\`, `CAL-EXP-053-gpt4o-val579\`, `CAL-EXP-054-local-vlm\`; báo cáo `D:\Auto_Label\docs\records\CAL-EXP-051_20261005_GPT6_FULL_VAL579.md`, `CAL-EXP-052_20261005_GPT_POLYGON_MASK.md`, `CAL-EXP-053_20261005_GPT4O_VAL579.md`, `CAL-EXP-054_20261005_LOCAL_VLM.md`; script `D:\Auto_Label\scripts\exp054_local_vlm.py` | CLM-158, 262–269 |
| Số đo SAM 2 / SAM 3 | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-017-sam3-only\`, `CAL-EXP-020-sam2-mask-quality\`, `CAL-EXP-025-sam3-mask-quality\`, `CAL-EXP-063-213g\`, `CAL-EXP-064-backup-mask\`; báo cáo `CAL-EXP-063_20261006_213G_MASK_MATCH_AND_SAM2_REFINE.md`, `CAL-EXP-064_20261006_BACKUP_MASK_MODEL.md` | CLM-163, 184, 185, 281–284 |
| Đường cong học | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-042-learning-curve\` | CLM-221 |
| YOLO / Grounding DINO đối chứng | `D:\Auto_Label\docs\records\exp_data\CAL-EXP-014-yolo11-baseline-comparison\`; `D:\Auto_Label\docs\records\CAL-EXP-014_20260927_YOLO11_BASELINE_COMPARISON.md` | |
| Video dây chuyền (ý định B) | `D:\Auto_Label\docs\records\CAL-RES-032_20261008_PRODUCTION_LINE_VIDEO_REVIEW.md`; `D:\Auto_Label\docs\deliverables\CAL-RES-032_20261008_PRODUCTION_LINE_VIDEO_REVIEW_v1.0.docx` | |
| Sổ kết luận + kết quả | `D:\Auto_Label\docs\records\CLAIM_REGISTER.md`; `D:\Auto_Label\config\results_register.json` → `D:\Auto_Label\docs\records\CAL-RES-026_20261007_RESULTS_TRACEABILITY_AUDIT.md` §10 | tra theo mã CLM |
| Mọi mã tài liệu CAL | `D:\Auto_Label\docs\records\INDEX.md` | tự sinh |
| Kế hoạch CAL (cổng D) | `D:\Auto_Label\docs\records\CAL-PLN-011_20261007_PHASE1_COMPLETION_PHASE2_RESEARCH.md` §3a | |
| Kế hoạch đo VLM mở (slide 3 việc 2) | `D:\Auto_Label\docs\records\CAL-PLN-008_20261006_COLAB_OPEN_SOURCE_VLM_PLAN.md` | **chưa commit ở CAL, chưa duyệt** — chép sang LVL khi Andy duyệt |
| Phân tích LineVue ↔ CAL (bản gốc) | `D:\Auto_Label\docs\records\CAL-RPT-023_…`, `CAL-RPT-024_…`, `CAL-RPT-025_…` | bản chép ở `docs/records/cal_inputs/` |
| Template ISO | `D:\ISO_framework\` tag `iso-framework-v1.1` | |
