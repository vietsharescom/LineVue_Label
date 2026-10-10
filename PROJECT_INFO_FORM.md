# PROJECT_INFO_FORM.md  v3.0 — LineVue_Label (LVL)
# Chuẩn: ISO/IEC 42001:2023 + EU AI Act Annex IV + IBM Design Thinking (Hills) + ISO 29148
# >>> BẢN NHÁP do Claude điền sẵn 2026-10-10 từ CAL-RPT-023 / 024 / 025 (docs/cl04_context/cal_inputs/). <<<
# >>> Andy đọc, sửa, xoá mọi [TO BE CONFIRMED] rồi mới chạy CLAUDE_INIT_PROMPT.md. <<<
# Nguồn từng ý ghi trong (…). Mẫu gốc: D:\ISO_framework\PROJECT_INFO_FORM.md
# ============================================================================

##############################################################################
## SECTION 1 — IDENTITY  →  fills: CLAUDE.md + AIMS_SCOPE.md
##############################################################################

Project Code:       LVL
Project Name:       LineVue_Label
Owner:              Andy Phan (Viet)
Organization:       Maple Leaf Group (Canada) — dự án gắn với Kinectrics (James) [TO BE CONFIRMED: tổ chức chủ quản chính thức + quyền sở hữu code, CAL TP-027]
Project Type:       Research (Phase 1 prototype) → Startup / product sau Phase 1 [TO BE CONFIRMED]
Local Path:         D:\LineVue_Label
GitHub URL:         [TO BE CONFIRMED]
Stack:              Python 3.11; code gán nhãn từ CAL (RF-DETR Small, Mask2Former, SAM 2, CVAT tự host); VLM: Qwen-VL tại chỗ, GPT khi dữ liệu công khai (slide 1–2)
Start Date:         2026-10-10
MVP Deadline:       [TO BE CONFIRMED — CAL-RPT-023 §9 câu 5: hạn Phase 1 testing]

Output Type:        CLI + CVAT (một người dùng — slide 3 việc 3)
Deployment:         Local only (máy dự án, RTX 2060 6 GB); Colab cho VLM lớn khi dữ liệu được phép (CAL-PLN-008)
Market:             Canada (khách công nghiệp ngành Kinectrics phục vụ) [TO BE CONFIRMED]
UI Language:        English (tài liệu / giao diện), tiếng Việt cho làm việc nội bộ

##############################################################################
## SECTION 2 — PROBLEM & GOALS  →  fills: BRS.md + AIMS_SCOPE.md Clause 4.3
##############################################################################

Problem:
  Mỗi khách công nghiệp mới đến với 0 hoặc vài nhãn cho các lớp lỗi của họ. Vẽ tay mask từ đầu cho hàng nghìn ảnh
  rất tốn công chuyên gia; dữ liệu khách không được gộp nên không dùng lại được model của khách khác. (slide 1: "Runs once per class, per project. Client data is never pooled")

Value / Solution:
  Quy trình theo lớp: thử nghiệm theo lớp trên gold nhỏ (Giai đoạn 0) → máy nháp + người sửa trong CVAT (Stage 1)
  → model riêng của dự án nháp và train lại khi nhãn duyệt tăng (Stage 2), giữ model nếu tốt hơn trên gold.
  Kết quả: bộ nhãn mask đã duyệt + model pre-label cho từng lớp. (CAL-RPT-025 lưu đồ A / B)

Hill 1: Người duyệt của khách có bộ nhãn mask cho một lớp lỗi mới mà không phải vẽ tay từ đầu mọi ảnh.
Hill 2: Owner biết từng lớp đang ở COLD / STAGE 1 / STAGE 2 và model hiện tại tốt tới đâu trên gold, mà không phải tự tính.
Hill 3: [TO BE CONFIRMED — ý định B: dùng model Stage 2 để kiểm tra trực tiếp trên dây chuyền / hiện trường (CAL TP-027)]

Metric 1: Số nhãn người duyệt cần để model đạt good-enough trên gold-dev, theo từng lớp (K1, CAL-RPT-024 §6)
Metric 2: Thời gian người duyệt / ảnh, Stage 1 so với Stage 2 (K2)
Metric 3: Chất lượng mask theo hình dạng trên gold-lock (IoU mask, phủ chiều dài vết; chuẩn CAL-GOV-004) (K3)

Not in scope: nhiều người dùng; gộp dữ liệu giữa khách; cloud cho dữ liệu khách không công khai; detector triển khai trên dây chuyền (chờ James — TP-027); code lõi gán nhãn (ở CAL)

##############################################################################
## SECTION 3 — USERS & DOMAIN  →  fills: AIMS_SCOPE.md + L1_SEMANTIC + L6_AGENT
##############################################################################

Primary User:       Andy (owner, một người dùng Phase 1); sau này: người duyệt / chuyên gia của khách [TO BE CONFIRMED — ai gán gold, CAL-RPT-023 §9 câu 3]
Tech Level:         Advanced (Andy) / Basic–Intermediate (người duyệt khách)
Pain Point:         Không có nhãn cho lớp lỗi mới; gán tay chậm, không biết khi nào "đủ" để train.
Goal:               Có nhãn mask đúng hình dạng lỗi + model tự nháp, với ít công người nhất.

As-Is (steps):
  1. Khách gửi ảnh / video; chưa có định nghĩa lớp chính thức.
  2. Người gán vẽ box / mask tay trong công cụ gán nhãn, từng ảnh.
  3. Train model khi "thấy đủ", không có thước đo cố định để biết model tốt lên thật.
Biggest pain step: Bước 2 (gán tay toàn bộ) và không có gold cố định để chấm.

Industry:           Manufacturing / Energy (ngành Kinectrics phục vụ) [TO BE CONFIRMED — LineVue thuộc ngành nào, TP-027]
Sub-sector:         Kiểm tra lỗi bề mặt (cáp điện — Hydro là bộ thử; khách thật: chưa biết)
Domain terms:       defect class, gold set (gold-dev / gold-lock), anchors, prompt, cold start, Stage 1 / Stage 2, pre-label model,
                    mask đường bao, OBB (suy ra từ mask), lỗi vật lý (physical defect / anomaly_id), good-enough gate (PASS / FAIL / INCONCLUSIVE),
                    broken strand, welded strand, bent strand, long scratch, crushed, spaced strand, deposit (7 lớp Hydro, Table S1)
Industry Standards: Table S1 Hydro-Québec (đồng thuận chuyên gia, không phải chuẩn ISO / IEEE — CAL-RES-001); CIGRE TB 916 gần nhất; khách: [TO BE CONFIRMED]

##############################################################################
## SECTION 4 — DATA & AI MODEL  →  fills: BRS.md + L1/L2/L6 config
##############################################################################

Input Type:         Image (khung ảnh / video)
Input Source:       File (dataset khách); Hydro đọc tại chỗ từ D:\Auto_Label\data\raw\CableInspect-AD\
Input Language:     English (tên lớp, prompt)
Input Volume:       Hydro: 4.798 khung, 3.864 box, 193 lỗi vật lý (CAL CLM-108 / CAL-DSC-001); LineVue: [TO BE CONFIRMED]
Input Quality:      Video công nghiệp: khung kề nhau gần trùng (cosine 0,93–0,99, CAL-EXP-009) → chia theo lỗi vật lý

Dataset:            Phase 1 = Hydro CableInspect-AD (dataset thử chính, James chỉ định — CAL CLM-118); LineVue data: [TO BE CONFIRMED]
Dataset Path/URL:   D:\Auto_Label\data\raw\CableInspect-AD\ (đọc qua CAL_REFERENCES.md); LineVue: data\ (ngoài git, chưa có)
Public Data Used:   Hydro CableInspect-AD — public, CC BY-NC-SA 4.0 (license.txt); Andy nhận qua Kinectrics
Bias/Quality Risk:  Lớp hiếm ít mẫu (val: bent 3 mask, welded 7); mọi số Hydro hiện có là within-cable (CAL ALERTS)

AI Model:           Detector: RF-DETR Small (Apache-2.0); mask: Mask2Former (licence checkpoint needs_verify), SAM 2 (Apache-2.0), SAM 3 (Meta licence, tuỳ chọn);
                    VLM: Qwen-VL tại chỗ, GPT (chỉ dữ liệu công khai)
Speech Model:       N/A
RAG / Embedding:    DINOv2 (embedding, chống rò rỉ / gần trùng) — N/A cho Phase 1 [TO BE CONFIRMED]
Fine-tune Needed:   Yes — model pre-label train trên nhãn đã duyệt của chính dự án (Stage 2)

Min Confidence:     Ngưỡng điểm detector chọn trên gold-dev theo lớp, không trên gold-lock (luật CAL: test không dùng chọn ngưỡng)
Hallucination Risk: Medium (VLM báo nhầm; người duyệt luôn sửa trước khi nhãn được lưu)
Validation Rules:   Cổng chất lượng nhãn trước train (trùng / rỗng / sai lớp — CAL FID-112); gold không bao giờ train; chia theo lỗi vật lý

##############################################################################
## SECTION 5 — REGULATORY & GOVERNANCE  →  fills: AI_POLICY.md + RISK_REGISTER.md
##############################################################################

EU AI Act Tier:     Minimal Risk [TO BE CONFIRMED]
Justification:      Công cụ hỗ trợ gán nhãn ảnh công nghiệp; mọi nhãn qua người duyệt; không quyết định về con người. Thị trường Canada (EU không áp dụng trực tiếp).

Data Protection:    PIPEDA (Canada) nếu ảnh / video có thông tin cá nhân
PII Handled:        No (ảnh cáp Hydro) — [TO BE CONFIRMED với dữ liệu LineVue: video dây chuyền / hiện trường có thể quay người]
PII Storage:        Not stored (nếu có thì làm mờ / loại) [TO BE CONFIRMED]
Data Retention:     [TO BE CONFIRMED — theo hợp đồng khách]

Sector Regulation:  N/A [TO BE CONFIRMED]
Audit Required:     Yes — mỗi lần chạy có RunRecord; audit nội bộ theo AUDIT_PROGRAMME

Human Oversight:    Full (mọi nhãn do người duyệt sửa / chấp nhận trong CVAT; giữ / bỏ model + duyệt gold có ghi người quyết)
Override Policy:    Người duyệt sửa bất kỳ nháp nào trước khi lưu; Andy quyết cuối cùng về lớp, gold, ngưỡng
Explainability:     Partial (hiện nháp + nguồn làn đề xuất + điểm trên gold theo lớp)

##############################################################################
## SECTION 6 — CONSTRAINTS  →  fills: BRS.md Constraints
##############################################################################

Legal:      Hydro CC BY-NC-SA (ghi làm thông tin; Andy quyết cách dùng); không gửi dữ liệu khách không công khai ra API ngoài; licence model kiểm trước khi giao (SAM 3 Meta, Mask2Former needs_verify)
Technical:  Windows 11, RTX 2060 6 GB (chung với CAL — CAL ưu tiên GPU); không LibreOffice / pandoc
Budget:     [TO BE CONFIRMED — GPT API / Colab GPU]
Timeline:   [TO BE CONFIRMED — hạn Phase 1]
Team:       Andy (owner) + Claude (lead developer + advisor)

##############################################################################
## SECTION 7 — PROJECT RISKS  →  fills: RISK_REGISTER.md (R-P01 trở đi)
##############################################################################
# Đã ghi sẵn R-P01…R-P05 vào RISK_REGISTER (Andy duyệt CAL-RPT-025 §8 câu 16).

Risk 1:     Checkpoint khách bị ghi đè
  Impact:   High
  Control:  Thư mục model theo dự án + production_lock riêng; giữ / bỏ model ghi người duyệt (human_gate)

Risk 2:     Dữ liệu khách trộn với Hydro / khách khác
  Impact:   High
  Control:  Repo riêng; gate chặn đọc ngoài data\ của dự án

Risk 3:     Code hai nơi trôi khỏi nhau (LVL tự viết lại lõi)
  Impact:   High
  Control:  Code lõi chỉ ở CAL theo tag; tách lõi bằng CAL-DEC khi đủ điều kiện (CAL CT-141)

##############################################################################
## SECTION 8 — ATTACHED FILES (qua nút [+] trong Claude Code)
##############################################################################

File 1: docs/cl04_context/cal_inputs/CAL-RPT-025_20261010_LINEVUE_STEP_ANALYSIS_MIGRATION_PLAN.md (phân tích + quyết định §8)
File 2: docs/cl04_context/cal_inputs/CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md (BR / TR)
File 3: docs/cl04_context/source/20261009_james_slides/all.jpg (3 slide James)
