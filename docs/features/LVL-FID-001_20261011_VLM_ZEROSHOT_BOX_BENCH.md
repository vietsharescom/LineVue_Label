# LVL-FID-001 — Công cụ đo VLM zero-shot tìm vật theo từng lớp (cold start slide 1, ô 1–3–5) — Qwen tại chỗ, so model độc quyền
ID: LVL-FID-001 | Version: v2.0 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001 (SL1-1 Define class) · SRS-CS-005 (SL1-3 VLM finds items) · SL1-5 / SL1-b (chấm trên gold set) · quyết định 15
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/` (project · data · vlm · evaluate · bench) + `tests/` | Phép đo dùng công cụ này: [LVL-EXP-001](../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/README.md)

<!-- FID cho CODE (AIMS §3 ③). Phương pháp đo, tiêu chí, biểu đồ, lưu trữ của PHÉP ĐO ở LVL-EXP-001 (AIMS §13.1 E2). -->

## 1. Mục tiêu
Viết mới trong LVL (SRS §5b D-02) một công cụ làm đúng các ô của **slide 1 "Cold start: first labels for a new class"** mà phép đo SL3-2 cần. Áp dụng **cho từng lớp**, với **số lớp N do dự án khai** (đề bài không ghi số lớp; quyết định 15):

| Ô slide | Công cụ làm gì |
|---|---|
| **1 · Define class** — *Type, anchors, prompts* | Đọc tệp khai lớp của dự án: N lớp, mỗi lớp có tên, type, prompt, anchors |
| **2 · Build gold set** — *people label a small set; never trained on* | Đọc danh sách gold và nhãn người. Gold **chỉ dùng để chấm**, không train, không chọn prompt |
| **3 · VLM finds items** — *Boxes or points. Qwen locally; GPT only if data is public* | Gọi VLM **zero-shot** với prompt của **từng lớp** → box (hoặc điểm) |
| **5 · Good enough?** — *Score the drafts on the gold set* | Chấm nháp của **từng lớp** trên gold, và báo số. Ngưỡng YES / NO **chưa có** (OPN-04), công cụ không tự quyết |

Ngoài ra đo hiệu năng tại chỗ (SRS-P1-003) và so box với model độc quyền (SRS-P1-004).

**Model so sánh** (quyết định 16):

| Thứ tự | Model | Vai | Nguồn yêu cầu | Cách có số |
|---|---|---|---|---|
| 1 | **GPT**: GPT-6 Astra, GPT-4o | model độc quyền, zero-shot | SL3-1, SL3-2 *"proprietary models"* | dự đoán đã lưu, **không có lớp** → chỉ so gộp (Q6) |
| 2 | **Họ Qwen**: Qwen3-VL-2B / 4B (mới) · Qwen2.5-VL-3B (đã lưu) | VLM mở tại chỗ, zero-shot | SL3-2 *"Focus on Qwen model family"* | chạy mới theo từng lớp · Qwen2.5 chỉ so gộp |
| 3 | **RF-DETR Small, YOLO11n** (7 lớp) | **mốc tham chiếu**: model **có train** trên nhãn Hydro (train đủ 2.514 khung; 44 box/lớp × 3 seed), giống vai pre-label model Stage 2 (SL2-2a) | **Andy, ngoài slide** | **dự đoán đã lưu có lớp** (Auto_Label EXP-040, 057, 059) → so **theo lớp** và gộp. Không train lại, không đưa trọng số vào LVL |
| — | InternVL3-2B | VLM mở khác (đã lưu) | — | chỉ so gộp |

RF-DETR và YOLO **không cùng điều kiện** với VLM: chúng đã học từ hàng nghìn nhãn, còn VLM chạy zero-shot. Chúng trả lời câu "zero-shot còn cách model train trên nhãn bao xa", không phải câu "model nào thắng".

**Ô 4 (SAM 3 → mask → OBB)** thuộc FID riêng (kế hoạch C3), không nằm trong FID này.

## 2. Phạm vi
**Làm:**
- **Lõi dùng chung** cho mọi dự án, không chứa khái niệm riêng của Hydro: tệp dự án `project.yaml` (lớp, gold, đơn vị độc lập), adapter VLM, bộ chấm, đo hiệu năng, vẽ hình.
- **Bộ chuyển cho dataset thử Hydro** (quyết định 15: chỉ Hydro) đổi CableInspect-AD về định dạng chung (COCO). Box xoay được đổi thành khung thẳng bao ngoài (sửa lỗi góc xoay mà Auto_Label phát hiện ở EXP-084).
- Bộ nhập dự đoán đã lưu (JSON thô) của GPT-6 / GPT-4o / Qwen2.5-VL-3B / InternVL3-2B. Chỉ là **dữ liệu**, không dùng code Auto_Label.

**Không làm:**
- Gọi API GPT (Q6).
- Train, SAM 3, CVAT.
- Dataset khác (quyết định 15).
- Dữ liệu LineVue (chưa có, nhưng công cụ phải chạy được với dữ liệu đó mà **không sửa code** — T6).
- Chép code hoặc trọng số Auto_Label (D-02, SL1-a).
- **Stage 2** (pre-label model, train / retrain, SL2-2) → FID riêng (kế hoạch C7). **Tập train K-shot** (K10 / K25 / K40, câu hỏi *"Enough labels to train?"* SL2-1e, OPN-02) → CT-009; đã có sẵn trong gói LVL-DS-001 (LVL-CONS-001).

## 3. Cách làm
### 3.1 Luồng
![luồng](../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/figs/fig0_quy_trinh_do.png)

### 3.2 Tệp dự án (định dạng chung — Hydro chỉ là một ví dụ điền vào)
```yaml
project: hydro_sim                      # dự án mô phỏng; LineVue thật = một tệp khác cùng khuôn
data: {format: coco, images: data/raw/cableinspect_ad/images, labels: data/raw/cableinspect_ad/lvl_coco.json}
gold:  {frames: frames_val579.txt}      # ô 2: tập người gán — chỉ để chấm
dev:   {frames: frames_train20.txt}     # khung KHÔNG thuộc gold: thử thang toạ độ / mẫu prompt
independence_unit: physical_defect      # D-04: đơn vị độc lập do KHÁCH khai (Hydro: cable + anomaly_id); không khai → mức chặt nhất dữ liệu cho phép
classes:                                # ô 1: N lớp, N bất kỳ ≥ 1
  - name: broken strand
    type: box                           # OPN-09: "Type" chưa rõ nghĩa → mặc định box
    prompts: ["broken strand on the cable"]
    anchors: []                         # ảnh mẫu — zero-shot không dùng; để trống
  # … mỗi lớp một mục
```
- **LineVue không có taxonomy cố định** (Andy 2026-10-11; SL1-1, SL1-a). Công cụ **không giả định số lớp**, tên lớp, mức độ (gradation) hay mã lỗi. 7 lớp Hydro chỉ là nội dung của **một** tệp dự án mô phỏng.
- **Đơn vị độc lập là một trường khai trong tệp dự án**; lõi không cứng tên `anomaly_id` vì khách LineVue có thể không có (lời Andy, `20261011_andy_yeu_cau.md` §4).
  - Với Hydro, "khách" **có cung cấp** đơn vị này (cable + `anomaly_id`), nên theo D-04 thì dùng nó.
  - Không dùng đoạn video: CAL-RPT-022 v1.1 §8.3 cho thấy một lỗi xuất hiện ở nhiều video (chia theo video vẫn rò 67%).
  - Khách không khai thì lùi về mức chặt nhất mà dữ liệu cho phép: **nhóm của khung** (video / lượt chụp, trường `group`), **không** về từng khung lẻ (sửa v1.1, LVL-CONS-001).

### 3.5 Chạy trên dữ liệu LineVue thật (khi James gửi — không cần sửa code, T6)
1. Viết `project.yaml` mới: N lớp khách khai (tên, type, prompt, anchors — SL1-1; nghĩa từng mục: OPN-09); `group` của mỗi khung = video / lượt chụp.
2. Gold = tập người gán (SL1-2), cỡ do James / khách chốt (**OPN-05**); dev = vài khung ngoài gold để kiểm thang toạ độ.
3. Đơn vị độc lập: hỏi khách (**OPN-06**, D-04); không có → nhóm.
4. GPT chỉ khi dữ liệu công khai (SL1-3, **OPN-01**); không công khai → chỉ Qwen tại chỗ.
5. Xuất số theo từng lớp kèm số đơn vị độc lập (`n_units`, `units_found`) — đầu vào cho "Good enough?" (ngưỡng: OPN-04, không đặt trước).
6. Mẫu khai báo (thay khối `class_prompts` + tệp khung trong config):
```yaml
class_prompts:            # SL1-1 — khách khai; tên tuỳ ý, số lớp tuỳ ý
  <tên lớp 1>: <câu mô tả lớp 1 do người dùng viết>
  <tên lớp 2>: <câu mô tả lớp 2>
# frames_gold.txt  = khung gold (người gán, chỉ chấm) · frames_dev.txt = vài khung ngoài gold (kiểm thang toạ độ)
# group của mỗi khung = video / lượt chụp; đơn vị độc lập = do khách khai (OPN-06), không có → group
```

### 3.3 Module (tên tệp thật trong code — sửa v1.2, LVL-CONS-003)
| Module (`src/lvl/`) | Đầu vào → đầu ra |
|---|---|
| `project.py` | Khai báo dự án (lớp + prompt, tệp gold / dev) → kiểm hợp lệ: N ≥ 1, tên lớp không rỗng / không trùng, mỗi lớp có prompt, tệp tồn tại, **dev ∩ gold = ∅**; sai → dừng ngay |
| `data.py` | Kiểu chung `Frame`, `Gt`, `Dataset` (khung + nhãn người theo lớp + đơn vị độc lập) · `rotated_aabb` · `load_cableinspect` = bộ chuyển **chỉ cho Hydro** (`cable_*.json` → khung thẳng, cắt theo ảnh) |
| `vlm_run.py` | Qwen3-VL-2B / 4B: fp16 hoặc 4-bit nf4, `do_sample=False`, `max_new_tokens=512`, ảnh ≤ `max_pixels`; hỏi **từng lớp**; lưu thô + s + VRAM mỗi lượt (chạy tiếp được); `parse` theo thang toạ độ (kiểm ở T3); `coordcheck` / `run` / `score` |
| `stored.py` | Dự đoán đã lưu (chỉ đọc) → `Pred`. GPT / Qwen2.5 / InternVL **không có lớp** → chỉ chấm gộp. RF-DETR 7 lớp (`preds_val_7cls.json`) và YOLO 7 lớp (`preds_full.json`, `preds_s0…s2.json`) **có lớp** → chấm theo lớp + gộp |
| `score.py` | Nháp + gold → số **theo từng lớp** + số gộp (§3.4) |
| `bench.py`, `figs.py` | chạy B3–B6 trong một lượt (qua `scripts/run_exp.py`) → `results/` → `figs/` |
### 3.4 Chấm (ô 5 — "Score the drafts on the gold set")
| Mục | Định nghĩa |
|---|---|
| **Theo lớp (chính)** | Lớp c: nháp = câu trả lời của VLM cho **prompt của lớp c**; gold = nhãn người của lớp c. Mỗi khung ghép 1-1 bằng **Hungarian**: chỉ cặp IoU ≥ 0,3 được tính; **ưu tiên số cặp hợp lệ tối đa**, rồi tổng IoU (cặp dưới ngưỡng không bao giờ chặn cặp hợp lệ — sửa v1.2, LVL-CONS-002); mỗi gold tối đa 1 TP; nháp thừa = FP; gold thiếu = FN; báo thêm ở 0,5 và 0,7 → P / R / F1 của lớp c |
| **Điểm (type = point)** | Điểm (box w = h = 0) rơi trong box gold cùng lớp là TP (ghép 1-1, cùng luật) — có test từ v1.2 (LVL-CONS-003) |
| **Gộp (phụ)** | Bỏ tên lớp: hợp nháp của mọi lớp, NMS 0,5, chấm với mọi box gold. Chỉ dùng để **so với số cũ** (GPT-6 72,1 …) và với GPT đã lưu (vốn không có lớp) |
| Ngưỡng điểm | Có điểm tin cậy: quét 0,05…0,95, báo cả đường. Điểm F1 chính ở ngưỡng tốt nhất trên gold (cùng thang Auto_Label; lạc quan, ghi rõ). **Số phụ** `f1_crossfit`: chia đơn vị độc lập làm 2 nửa (seed 0), chọn ngưỡng trên nửa này, chấm nửa kia, đổi vai (Andy #70, LVL-CONS-002 P0-1). Không có điểm tin cậy: một điểm F1 |
| KTC 95% | Bootstrap 2.000 lần, seed 0, lấy mẫu theo **đơn vị độc lập** của dự án. Báo kèm số box, số khung, **số đơn vị** (`n_units`); lớp có **< 5 đơn vị** trên gold → **chỉ mô tả, không kết luận** (Andy #70) |
| Mức ảnh | Ảnh có ≥ 1 nháp của lớp c so với ảnh có gold lớp c → tỉ lệ bắt được / báo nhầm |
| Hiệu năng | Thời gian nạp · s/ảnh/lớp (trung vị, p90) · VRAM đỉnh · % câu trả lời không đọc được · GPU, driver, bản thư viện (RUN_INFO) |
| "Good enough?" | **Chỉ báo số** theo lớp. Ngưỡng YES / NO do Andy / James chốt (OPN-04) |

## 4. Tiêu chí đạt của CODE (chốt trước khi viết)
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| T1 | **Hiệu chuẩn thang:** chấm gộp lại dự đoán đã lưu bằng đáp án cũ ra lại số Auto_Label | F1 lệch ≤ 0,2 điểm: GPT-6 72,1 · Qwen2.5-3B v2 22,4 · InternVL 3,1 · GPT-4o 7,0 · RF-DETR 7 lớp (tìm lỗi) 78,5 · YOLO 7 lớp train đủ (tìm lỗi) 75,1 (CLM-271, V1) |
| T2 | Bộ chuyển Hydro đếm đúng (V0, đếm 2026-10-11) | **G-579**: 579 khung / 441 box (spaced 131 · deposit 75 · crushed 68 · long scratch 63 · welded 56 · broken 38 · bent 10). **G-cân** (val + test, ≤ 60 khung/lớp rải theo lỗi, seed 0): 382 khung có lỗi + 60 khung sạch = 442 (LVL-DS-001) |
| T3 | **Đọc đúng thang toạ độ** mỗi model mới, kiểm trên 20 khung **dev** (không thuộc gold). T3 kiểm *đọc đúng thang*, không kiểm *model giỏi* (độ chính xác đo ở bước chấm) — sửa v2.0, CA-005 | Cách đọc được chọn cho **số box trúng (IoU ≥ 0,3) nhiều nhất**, và **≥ 3 lần** cách đứng thứ hai (cách thứ hai = 0 → cần ≥ 1 trúng); ghi vào `results/coord_check_<model>.json` |
| T4 | Test đơn vị: IoU, Hungarian, NMS, điểm-trong-box, box xoay → thẳng, bootstrap tất định | `pytest` xanh; chạy 2 lần cho cùng số |
| T5 | Gold chỉ để chấm. Tập test Hydro **được đọc chỉ để chấm** (Q7, Andy 2026-10-11) — cấm dùng test (và mọi khung gold) để train, chọn prompt, kiểm thang toạ độ hoặc chọn ngưỡng; dev ∩ gold = ∅; G-579 = val (hiệu chuẩn + so model đã lưu), G-cân = val + test (chấm theo lớp, cân bằng); không ghi ra ngoài repo (sửa v1.2, LVL-CONS-002) | test + hook L3 |
| T6 | **Tổng quát:** cùng code chạy với một `project.yaml` giả có **1 lớp** và một tệp có **3 lớp tên tuỳ ý** trên ảnh tự dựng, không sửa code | test `test_project_generic.py` xanh |

## 5. Test / phép đo
- `tests/test_lvl_score.py` (tệp thật, v1.2): IoU, ngưỡng 0,29 / 0,31, 1-1, Hungarian ưu tiên cặp hợp lệ, NMS, box xoay 0° / 90° / 45° + cắt biên, AUROC, bootstrap tất định, mức lùi đơn vị, điểm trong / ngoài box, số chọn chéo, parser (đổi thang, cắt biên, box rỗng, không đọc được), kiểm khai báo dự án (trùng tên, prompt rỗng, dev ∩ gold), T6.
- T1 (hiệu chuẩn) + T2 (đếm) chạy trong bước B3 của lượt đo (`python -m lvl.bench calibrate`), kết quả ở `results/calibration.json`.
- Kết quả đo → [LVL-EXP-001](../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/README.md).

## 6. Rủi ro + câu hỏi cho Andy
| # | Rủi ro / câu hỏi | Khuyến nghị |
|---|---|---|
| Q1 | CableInspect-AD ở Auto_Label nặng 12,09 GB (V0). Chép sang LVL quá 1 GB nên phải hỏi Andy | **Chỉ chép 579 khung gold + 20 khung dev + tệp nhãn** vào `data/raw/cableinspect_ad/`, kèm thẻ LVL-DS-001 (CC BY-NC-SA 4.0, chỉ đo nội bộ) |
| Q2 | Dùng lại dự đoán GPT / Qwen đã lưu (chỉ dữ liệu, chép vào `runs/LVL-EXP-001/stored/`) | **Đồng ý**: so gộp với GPT mà không tốn API |
| Q3 | Tải Qwen3-VL-2B (~4 GB) + 4B (~8 GB), V3 | **Tải 2B + 4B**; 8B để sau |
| Q4 | Qwen2.5-VL-3B: script Auto_Label ghi "Qwen Research License, phi thương mại" (chưa kiểm model card) | Chỉ dùng dự đoán đã lưu |
| Q5 | Quyết định 13: Sprint 1 (11/10–25/10) chỉ làm tài liệu, code sau BASELINE | ✅ **Andy 2026-10-11: "tôi cần ngay hôm nay lúc này làm ngay"** → ngoại lệ 13a: code + đo ngay |
| Q6 | **So theo lớp với GPT** cần gọi GPT lại với 7 prompt lớp (dự đoán cũ không có lớp). Hydro công khai nên được phép theo SL1-3, nhưng **tốn tiền** | Bước này chỉ so **gộp** với GPT; so theo lớp với GPT để sau, khi Andy duyệt chi phí |
| Q7 | Gold cân bằng cần **tập test Hydro** (194 khung). Auto_Label giữ niêm phong tập này, chưa model nào chạy | ✅ **Andy 2026-10-11: "hydro được quyền sử dụng"** → dùng (chỉ đọc, chỉ để chấm) |
| R1 | Gọi VLM **theo từng lớp** tốn N lần: 7 × 579 ≈ 4.053 lượt mỗi model, khoảng 4 h GPU/model (V3, theo 3,6 s/lượt) | Chấp nhận. Đúng đề bài ("once per class") |
| R2 | Có lớp ít **đơn vị độc lập** trên gold (bent strand G-579: 10 box nhưng **1** đơn vị → KTC bootstrap độ rộng 0, vô nghĩa) | Báo box / khung / đơn vị; lớp < 5 đơn vị → chỉ mô tả (Andy #70; thay luật "< 20 box" — LVL-CONS-002 P0-3) |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản đầu — Andy: "lập fid theo quy trình thử nghiệm phải có phương pháp và phương pháp đo đánh giá có biểu đồ theo quy trình. kể cả lưu trữ" (#56); thang đo theo #54 |
| v0.2 | 2026-10-11 | Theo đề bài mới LineVue (slide 1 ô 1–3–5): **N lớp do dự án khai**, chấm **từng lớp** trên gold; số gộp chỉ để hiệu chuẩn; lõi không dùng khái niệm Hydro (`anomaly_id`, gradation); chỉ dataset Hydro (mô phỏng); thêm T6 tổng quát, Q6, R1–R2 — Andy: "đồng ý vì yêu cầu không cần nhiều data. có thể lấy từ hydro only cho đơn giản và class cũng theo yêu cầu mới. không biết chưa biết." · "tôi đồng ý nhưng phải theo đề bài mới linevue" (#61, quyết định 15) · "LineVue không có taxonomy cố định" · thứ tự model GPT → Qwen + RF-DETR / YOLO làm mốc ("mặc dù đề bài không đề cập rf và yolo", quyết định 16) |
| v1.0 | 2026-10-11 | **APPROVED** — Andy chọn "Duyệt v1.0" (nội dung như v0.2 + Q7 test Hydro, đơn vị độc lập Hydro = lỗi vật lý theo CAL-RPT-022). Q1–Q3 đồng ý (chép dữ liệu + dự đoán đã lưu, tải Qwen3-VL 2B + 4B); Q5 ngoại lệ 13a "làm ngay" (#66) |
| v1.1 | 2026-10-11 | Sửa nhỏ theo LVL-CONS-001 (cross-check Pilot; quyết định 17): đơn vị độc lập lùi về nhóm (video / lượt chụp) thay vì từng khung (D-04); §2 ghi rõ Stage 2 → C7, K-shot → CT-009; thêm §3.5 chạy trên dữ liệu LineVue. Không đổi tiêu chí đã duyệt |
| v1.2 | 2026-10-11 | Theo LVL-CONS-002 (GPT) + LVL-CONS-003 (Grok), quyết định 17 + Andy #70: **sửa lỗi Hungarian** (ưu tiên số cặp hợp lệ, như Auto_Label); T5 thống nhất với Q7; R2 theo số đơn vị (≥ 5); số phụ `f1_crossfit`; nhánh điểm có code + test; `project.py` kiểm hợp lệ (dev ∩ gold); ghi revision model / thư viện; bảng module theo tên tệp thật; mẫu khai báo LineVue §3.5; ảnh ≤ 1344×756 (EXP-001 v1.1). Không đổi T1–T6 / C0–C4 |
| v2.0 | 2026-10-11 | **APPROVED** — Andy: "ok … T3 mới" (#73): v1.2 (đã gộp ý đúng của Pilot / GPT / Grok — LVL-CONS-001…003) + **T3 mới** (số box trúng nhiều nhất, ≥ 3 lần cách thứ hai; thay "IoU trung vị ≥ 0,3" vì tiêu chí cũ trộn đọc-đúng-thang với model-giỏi) → đóng CA-005 |
