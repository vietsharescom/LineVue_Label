> **Bản chép** từ `D:\Auto_Label\docs\records\CAL-RPT-023_20261009_PRODUCT_BRD_TRD_COLD_START.md` @ CAL commit `8fc60d7` (2026-10-10). Liên kết nội bộ (`exp_data/…`, `CLAIM_REGISTER.md`, mã CLM / FID) tra theo [CAL_REFERENCES.md](../../cl02_normative_references/CAL_REFERENCES.md). **Không sửa nội dung bản chép**; bản gốc ở CAL.

# CAL-RPT-023 — Yêu cầu nghiệp vụ + kỹ thuật: công cụ auto-label cho công ty inspection (cold start theo lớp, nhiều dự án)
ID: CAL-RPT-023 | Version: v0.2 | Status: DRAFT — v0.1 khung (phiên 27) + §12 phân tích sâu (phiên 28); chưa gửi ai; chờ Andy duyệt PA-133 | Date: 2026-10-09
Owner: Andy Phan | Author: Claude | Basis: slide James sau họp 09/10 (`D:\Auto_Lable_temp\NewPipeline\1–3.jpg`: Cold start · Labeling loop in two stages · Action items); đề bài gốc James (kickoff 16/09); bộ nhớ "Andy đóng vai Kinectrics"; CAL-PLN-011 v0.1.17f; CAL-ARC-001; CAL-DEC-005 / 006 / 007; PA-132.
Ký hiệu: **(V0)** đã kiểm trong dự án · **(SL)** chép từ slide James · **(V3)** suy luận của Claude — phải hỏi James / Andy xác nhận.

## 1. Bối cảnh và vai trò
- James không chỉ định dataset từ kickoff; Andy tự chọn **Hydro CableInspect-AD** và tự build mô hình (Andy 09/10).
- **Khách hàng đích = công ty inspection (Kinectrics)**; Andy đóng vai khách hàng này. Hydro = lĩnh vực phát triển / chứng minh (dự án số 1).
- Slide James 09/10 = quy trình **cold start** cho mỗi lớp lỗi mới ở mỗi dự án khách hàng, rồi vòng gán nhãn 2 stage. Pipeline Hydro hiện tại ≈ **stage 2 đã chạy được trên một lĩnh vực** (V0: RF-DETR → Mask2Former → CVAT → train lại).
- Lưu ý từ vựng: "Stage 1 / 2", "Phase 1" của James **khác** "GĐ1 / GĐ2" của CAL-PLN-011.

## 2. Mục tiêu nghiệp vụ (Business requirements)
| # | Yêu cầu | Nguồn | Đo bằng |
|---|---|---|---|
| BR1 | Thêm **lớp lỗi mới** cho **dự án mới** mà không cần dữ liệu có nhãn sẵn (cold start) | SL slide 1 | số mask người sửa cần để có model dùng được (FID-218) |
| BR2 | **Dữ liệu khách không gộp** giữa dự án; xử lý **tại chỗ**; GPT chỉ cho dữ liệu công khai | SL slide 1–2; email James 26/09 (V0) | kiểm toán: không đường dữ liệu khách ra cloud |
| BR3 | **Người duyệt sửa nháp của máy** (không vẽ từ đầu khi máy đủ tốt) | SL slide 2; CAL-DEC-006 (V0) | thời gian duyệt / ảnh; tỉ lệ giữ / sửa / xoá |
| BR4 | Mỗi lớp có **gold set nhỏ, không bao giờ train**, chấm mọi model "now and later"; model mới chỉ thay khi **tốt hơn trên gold** | SL slide 1–2 | luật thay checkpoint FID-703 |
| BR5 | Đầu ra nhãn dùng được cho mô hình của khách: **mask là nhãn chính** (Andy 08/10), **OBB** là định dạng xuất (SL "mask → OBB") | V0 + SL | xuất COCO mask + OBB suy ra |
| BR6 | Chứng minh được giá trị: tiết kiệm công gán nhãn so với gán tay | V3 | thời gian / ảnh, số ảnh tới khi đạt gold |
| BR7 | Chạy được trên máy một người dùng (Phase 1 testing của James), tái lập, licence sạch | SL slide 3; FID-903 / 905 | cài sạch chạy được; licence từng trọng số |

## 3. Phạm vi
**Trong phạm vi:** quy trình theo lớp × dự án: khai báo lớp → gold set → nháp (VLM / SAM / model) → kiểm "good enough" trên gold → người duyệt (CVAT) → train model v1 → vòng train lại; nhiều dự án tách dữ liệu; xuất nhãn mask (+ OBB).
**Ngoài phạm vi (giai đoạn này):** gộp dữ liệu nhiều khách để train chung; triển khai cloud dữ liệu khách; công cụ quản lý người dùng nhiều người; cam kết độ chính xác trước khi đo cold start.
**Chưa rõ (hỏi James, §9):** LineVue là gì; OBB hay mask là đầu ra bắt buộc; ai gán gold; tiêu chí "good enough".

## 4. Quy trình (theo slide) và đầu vào / đầu ra từng bước
| Bước | Việc | Vào | Ra | Ai |
|---|---|---|---|---|
| 1 Define class | khai báo **type** (tên + định nghĩa lỗi), **anchors** (vài ảnh mẫu khoanh đúng), **prompts** (mô tả chữ cho VLM) | định nghĩa lỗi của khách | cấu hình lớp (có phiên bản) | khách / chuyên gia |
| 2 Gold set | người gán tay một tập nhỏ; **không train** | ảnh khách | gold v1 (mask) | chuyên gia lĩnh vực (V3) |
| 3 VLM tìm vết | box hoặc điểm; Qwen tại chỗ, GPT nếu dữ liệu công khai | ảnh + prompt + anchors | box / điểm đề xuất | máy |
| 4 SAM 3 mask | box → mask → OBB | box | mask (+ OBB) | máy |
| 5 Good enough? | chấm nháp trên gold | nháp + gold | đạt / không | máy (ngưỡng do khách) |
| Stage 1 | nháp VLM + SAM (hoặc gán từ đầu nếu không đạt) → người duyệt CVAT | ảnh lô mới | nhãn đã duyệt | người duyệt |
| Stage 2 | đủ nhãn → train model v1 → model nháp → người duyệt → train lại khi đủ N nhãn mới, giữ nếu tốt hơn trên gold | nhãn đã duyệt | model vN + nhãn | máy + người |

## 5. Yêu cầu kỹ thuật (Technical requirements)
| # | Yêu cầu | Đã có trong CAL (V0) | Cần mới |
|---|---|---|---|
| TR1 Cấu hình lớp theo dự án (type / anchors / prompts, phiên bản) | DefectRegistry AD-16 (đề xuất), SupportSet FID-103, prompt version L1 | gom thành `ProjectConfig` theo dự án (AD-15 SectorConfig) |
| TR2 Tách dữ liệu theo dự án | Manifest + split + RunRecord theo nguồn | thư mục / khoá theo dự án; gate không trộn dữ liệu |
| TR3 Gold set theo lớp, có phiên bản, không vào train | holdout v0.3 (FID-102), `label_role`, FID-112 EVAL, ghi mọi lượt chấm (FID-611) | công cụ dựng gold cho dự án mới + kiểm "never trained" |
| TR4 Nhánh VLM tại chỗ (Qwen) + GPT có điều kiện | GPT-6 zero-shot 72,1% trên Hydro (CLM-262); Qwen2.5-VL-3B 22,4% (CLM-267; v0.2 sửa: v0.1 ghi nhầm CLM-266 = GPT-4o) | đo Qwen2.5-VL-7B (PLN-008); cổng "dữ liệu công khai mới được gọi cloud" |
| TR5 Mask từ box | Mask2Former G1 (production), SAM 2 dự phòng; SAM 3 / SAM-refine âm tính với vết mảnh (CLM-281…284) | SAM 3 cho lớp dạng mảng; vết mảnh cần model đã học (stage 2) |
| TR6 Bước "good enough" | chấm mask theo lỗi (shape.py, FID-601), mức ADEQUATE / LOW_N | ngưỡng theo lớp do khách chốt trước |
| TR7 Người duyệt | CVAT tự host, đẩy / kéo / xuất (FID-501…505), cờ (FID-204), hàng đợi; CT-138 cờ lớp chưa đủ bằng chứng | bản một người dùng đóng gói |
| TR8 Train lại + luật thay | FID-701 / 702 / 703; công thức khoá; bàn giao B | kích hoạt "đủ N nhãn mới" |
| TR9 Xuất nhãn | COCO mask (FID-505); hình học M2 (FID-101) | xuất OBB suy ra từ mask / box xoay |
| TR10 Tái lập + licence | RunRecord, sha256, gate; FID-903 (PARTIAL), 905 (DRAFT) | gói cài một người dùng |

## 6. Tận dụng dự án hiện tại
- **Một codebase, tách dữ liệu / cấu hình theo dự án** (khuyến nghị 09/10, chờ Andy chốt thành CAL-DEC): Hydro = dự án 1; khách / LineVue = dự án 2.
- Dùng lại nguyên: L0 (manifest, hình học, cổng nhãn), L4 (CVAT), L5 (chấm, gold, mức bằng chứng), L6 (train lại, luật thay), X (gate, RunRecord).
- Mới: nhánh VLM (L1), bộ dựng gold, bước "good enough", `ProjectConfig`, xuất OBB, gói một người dùng.
- Hydro dùng làm **thí nghiệm cold start có đáp án**: giả lập "lớp mới" bằng cách che nhãn, đo số mask người sửa cần (FID-218, E5) — trả lời BR1 / BR6 bằng số.

## 7. Dataset
| Dataset | Vai trò | Trạng thái |
|---|---|---|
| Hydro CableInspect-AD (CC BY-NC-SA, 4.798 khung, 193 lỗi, 3 cáp) | dự án 1; gold = nhãn chuyên gia (holdout v0.3); thí nghiệm cold start | V0, cổng dữ liệu D đang làm |
| LineVue (slide 3, ~50 ảnh thử GPT) | dự án 2? | **chưa biết** — hỏi James |
| Kho dữ liệu công khai (FID-111) | pretrain / thử chuyển lĩnh vực; được gọi GPT | PARTIAL |

## 8. Rủi ro chính
VLM tại chỗ yếu (Qwen nhỏ ≤ 22%); SAM yếu với vết mảnh; gold nhỏ + chấm lặp → chọn theo gold; người gán gold không phải chuyên gia → gold vô giá trị; OBB mâu thuẫn nguyên tắc mask nếu dùng làm nhãn chính; licence trọng số Mask2Former / SAM 3.

## 9. Câu hỏi cho James (Andy gửi khi muốn)
1. LineVue: thiết bị, số ảnh, có nhãn / định nghĩa lỗi, licence, được gửi GPT không?
2. Đầu ra bắt buộc: mask, OBB, hay cả hai?
3. Gold set ở dự án mới do ai gán, cỡ bao nhiêu?
4. "Good enough" / thành công của cold start đo bằng gì (thời gian tiết kiệm, độ chính xác sau N ảnh)?
5. "Phase 1 testing": hạn, chạy ở đâu, một người dùng là ai?
6. *(thêm 2026-10-10, Andy duyệt CAL-RPT-025 §8 câu 7)* Vòng Stage 2 **dừng** khi nào: mục tiêu trên gold, tỉ lệ người sửa, hay hết ảnh?
7. N ở "Enough labels to train? (e.g. [__] images)" và "Retrain due? (N new labels)" là bao nhiêu, hay để dự án tự đo?
8. Khách có **bảng định nghĩa / mức độ lỗi** riêng (kiểu Table S1) không? Ai chịu trách nhiệm viết chuẩn lớp?
9. Slide 3 việc 2 chỉ so **bounding box**: có cần đo cả chất lượng **mask** không (đích của mình là mask)?

## 10. Phân tích cho phiên 28
1. Andy chốt "một codebase, tách dữ liệu theo dự án" → viết CAL-DEC + sửa CAL-ARC-001 (ProjectConfig, AD-15 / 16).
2. Đối chiếu từng TR với registry FID → danh sách FID mới (nhánh VLM, gold builder, good-enough, OBB export, ProjectConfig) + đặc tả.
3. Xếp vào PLN-011 GĐ2 (2.1 / 2.13 / 2.14) — không chặn cổng D và bàn giao Hydro; đề xuất đo sớm (rẻ): Qwen2.5-VL-7B trên gold Hydro; cold start giả lập trên Hydro (FID-218).
4. Bản tiếng Anh gửi James chỉ sau khi Andy duyệt + pre-send check (GOV-001 §4), không lộ công cụ nội bộ.

## 11. Tổ chức dự án và thư mục (đề xuất V3 — Andy hỏi 09/10, chốt bằng CAL-DEC ở phiên 28)
**Nguyên tắc:** một repo / một codebase (code, luật, gate, sổ dùng chung); **mỗi dự án khách = một "workspace"** gồm cấu hình (trong git) + dữ liệu / gold / checkpoint (ngoài git, không gộp chéo).
```
D:\Auto_Label\
  src/autolabel/            code chung L0–L6 (không có gì riêng của khách)
  config/                   registry, luật chung (fid_registry, data_issues, pipeline.json …)
  config/projects/<pid>.json    ProjectConfig: lớp (type / anchors / prompts, phiên bản), nguồn dữ liệu,
                                chính sách cloud (public / on-prem), gold (phiên bản), ngưỡng "good enough"
  data/projects/<pid>/      NGOÀI GIT: raw/, processed/ (manifest, split), gold/<v>/, anchors/  — không đọc chéo dự án
  models/projects/<pid>/    NGOÀI GIT: checkpoint theo dự án + production_lock riêng
  experiments/<pid>/…       lượt chạy theo dự án
  docs/records/             sổ chung (CAL-EXP / RES / CLM … ghi rõ dự án trong Basis); INDEX tự sinh
  docs/projects/<pid>/      tài liệu riêng dự án (đặc tả lớp, báo cáo cho khách)
```
- **Hydro = `pid: hydro_cableinspect`** (dự án 1): chuyển dần `data/raw/CableInspect-AD`, `models/production/` vào cấu trúc trên — **chỉ di chuyển khi Andy duyệt** (L4: di chuyển file cần hỏi), giữ đường dẫn cũ bằng cấu hình để không vỡ script.
- **Gate mới (V3):** mọi lượt chạy phải khai `pid`; đọc dữ liệu ngoài `data/projects/<pid>/` → BLOCK (bảo đảm "client data is never pooled"); gọi cloud khi `ProjectConfig.cloud = on-prem` → BLOCK.
- **Mã tài liệu:** giữ chuỗi CAL-* chung (một chuỗi ID, tra INDEX); dự án ghi trong Basis / tên thư mục dữ liệu — không tách chuỗi ID theo khách (tránh trùng mã, bài học CA-067 / RPT-018).
- Phiên 28: viết CAL-DEC "một codebase, workspace theo dự án" + sửa CAL-ARC-001 (AD-15 → ProjectConfig) + FID mới cho gate `pid` — trước khi tạo dự án 2.

## 12. Phân tích sâu (v0.2 — phiên 28, 2026-10-09; 0 GPU, chỉ đọc sổ + registry + code)
### 12.1 Ba phát hiện thay đổi cách đọc slide
1. **"Stage 2 sớm" rẻ hơn slide giả định (V0).** RF-DETR train chỉ với **~44 box / lớp** đạt F1 box **72,1%** trên 579 khung val, **bằng GPT-6 zero-shot (72,1%)** và hơn hẳn VLM tại chỗ Qwen2.5-VL-3B (22,4%) (CLM-262, CLM-267; cùng hàm chấm, ngưỡng chọn trên val → lạc quan đều). Hàm ý: với dữ liệu khách không được gửi cloud, nhánh VLM tại chỗ là mắt xích yếu nhất; con đường thực tế là **gán / sửa vài chục mẫu mỗi lớp rồi train model nhỏ ngay** — tức stage 2 của slide đến sớm hơn, stage 1 chỉ là mồi. Câu hỏi "vài chục là bao nhiêu" = FID-218 (APPROVED, chưa chạy).
2. **SAM 3 không phải bước mask đáng tin cho vết mảnh (V0).** SAM 3 nhận box chuyên gia: IoU TB 0,587 vs SAM 2 tiny 0,597 trên 101 mask val; theo lớp: welded 0,84, deposit 0,84 (khối — tốt) nhưng bent 0,44, spaced 0,50, long scratch 0,34 (mảnh — kém) (CLM-184); làm mịn mask Mask2Former bằng SAM 3 còn kém hơn SAM 2 (CLM-282). → Bước 4 slide ("SAM 3 mask") chỉ dùng được **theo loại hình dạng**: lớp khối → SAM; lớp mảnh / dài → cần model đã học (Mask2Former, FID-211) ngay khi có mẫu.
3. **OBB và nguyên tắc mask không mâu thuẫn nếu OBB chỉ là định dạng xuất (V0 + V3).** Nhãn chính = mask đường bao (Andy 08/10, CAL-DEC-007); OBB **suy ra** từ mask (hình chữ nhật xoay bao nhỏ nhất) hoặc từ box xoay chuyên gia (hình học M2, FID-101 v0.4.1 — nay giữ `rotation` + 4 đỉnh gốc, `cal_src_corners`). Không dùng OBB làm đáp án chấm (box xoay bao khe mảnh chéo chứa phần lớn nền — lý do của nguyên tắc mask).

### 12.2 Đối chiếu yêu cầu kỹ thuật ↔ FID (trạng thái theo `config/fid_registry.json`, V0 2026-10-09)
| TR | FID đã có (trạng thái) | Độ phủ | Khoảng trống → đề xuất (mã **dự kiến**, chỉ cấp khi Andy duyệt) |
|---|---|---|---|
| TR1 cấu hình lớp theo dự án | 103 DONE (support set), 201 PARTIAL (prompt / exemplar), AD-15 / AD-16 (đề xuất, chưa code) | một phần | **FID-114 `ProjectConfig`**: lớp (type / định nghĩa / anchors / prompts, phiên bản), nguồn, chính sách cloud, gold, ngưỡng; thay AD-15 SectorConfig |
| TR2 tách dữ liệu theo dự án | 101 PARTIAL (provenance + `label_role` code ở D.2, chưa chạy test), 904 DONE (import-lint, guard split) | thiếu | **FID-906 gate `pid`**: mọi lượt chạy khai `pid`; đọc ngoài `data/projects/<pid>/` → BLOCK; gọi cloud khi `on-prem` → BLOCK |
| TR3 gold theo lớp | 102 PARTIAL (holdout v0.3, D.0), 112 APPROVED (EVAL chỉ nhận `expert`), 611 APPROVED (ghi mọi lượt chấm) | Hydro đủ thiết kế | **FID-612 bộ dựng gold dự án mới** (chọn khung theo lỗi vật lý, cấm train, sha256, nhật ký lượt đọc) |
| TR4 VLM tại chỗ / cloud có điều kiện | 202 PARTIAL (adapter), CAL-PLN-008 (Colab, chưa duyệt) | đo rồi, kém | **FID-220 nhánh VLM L1** — chỉ viết sau khi đo Qwen2.5-VL-7B (PLN-008) vượt mốc tối thiểu do Andy chốt trước |
| TR5 mask từ box | 211 DONE (Mask2Former), 204 DONE (SAM 2), 203 DRAFT (SAM 3), 506 PARTIAL (SAM 2 tương tác CVAT) | đủ cho Hydro | chọn mask theo nhóm hình dạng (khối → SAM, mảnh → model học) = mục cấu hình trong FID-114, không cần FID riêng |
| TR6 "good enough" | 601 DONE (chấm theo hình dạng), 611 APPROVED (mức bằng chứng), 113 APPROVED (đủ dữ liệu) | thiếu bước quyết | **FID-613 cổng good-enough theo lớp**: ngưỡng chốt trước trong ProjectConfig, đọc gold một lần / phiên bản nháp, kết quả PASS / FAIL / INCONCLUSIVE |
| TR7 người duyệt | 501–505 DONE, 506 PARTIAL, 507 APPROVED, 212 PARTIAL | đủ | đóng gói một người dùng → 905 |
| TR8 train lại + luật thay | 701 / 702 / 703 PARTIAL | gần đủ | thêm kích hoạt "đủ N nhãn mới" vào 703 (sửa đặc tả, không FID mới) |
| TR9 xuất nhãn | 505 DONE (COCO mask), 101 (M2 + `cal_src_*` ở xuất gói) | thiếu OBB | **FID-508 xuất OBB** từ mask / box xoay (định dạng xuất, kèm cảnh báo §12.1.3) |
| TR10 tái lập + licence | 903 PARTIAL, 905 DRAFT | thiếu | giữ 903 / 905; licence Mask2Former (gate WARN: thiếu lane licence + `needs_verify`) phải xong trước khi giao khách |

**Tổng:** 10 TR → 4 đủ / gần đủ (TR3 cho Hydro, TR5, TR7, TR8), 6 thiếu → **6 FID mới đề xuất** (114, 220, 508, 612, 613, 906). Các mã này chưa có trong `fid_registry.json` (V0); không dùng 219 (PLN-011 2.7 đã nhắc là đề xuất của Andy).

### 12.3 Chi phí chuyển sang "một codebase, workspace theo dự án" (V0 đếm 2026-10-09)
- `src/`: chỉ **2 tệp** nhắc tên bộ Hydro (`data/manifest.py` — đúng chỗ, adapter Hydro; `review/export.py` — nhãn licence) → lõi gần như đã độc lập dữ liệu.
- `scripts/`: **92 / 288** script gắn cứng `CableInspect-AD` (script thí nghiệm / báo cáo, mỗi script tái lập một số đã ghi) → **không sửa hàng loạt**: giữ đường dẫn cũ cho script lịch sử, chỉ code mới đọc qua ProjectConfig. Di chuyển `data/raw/CableInspect-AD` sang `data/projects/hydro_cableinspect/` sẽ làm vỡ 92 script → khuyến nghị **không di chuyển**; ProjectConfig của Hydro trỏ vào đường dẫn hiện tại (sửa §11).
- Phần riêng cáp trong lõi: `Frame.cable` + regex tên tệp (AD-15 đã nêu); 127 dòng trong `src/` khớp `cable` — tách là việc lớn, chỉ làm khi có dự án 2 thật.

### 12.4 Thứ tự đề xuất (không chặn cổng D và bàn giao Hydro — PLN-011 §3a / §3b)
| # | Việc | Tốn | Trả lời | Điều kiện |
|---|---|---|---|---|
| 1 | Andy duyệt RPT-023 + chốt "một codebase, workspace theo dự án" → CAL-DEC (DRAFT do Claude viết) | 0 | TR1, TR2 | PA-133 |
| 2 | **FID-218 cold start giả lập trên Hydro** (đã APPROVED): số mask người sửa cần theo lớp | GPU đêm | BR1, BR6, kiểm §12.1.1 | sau D.1 (M2) + D.0 (holdout v0.3 làm gold) |
| 3 | Đo Qwen2.5-VL-7B trên Hydro val (PLN-008, Colab) — Hydro công khai nhưng vẫn **ra khỏi máy** → Andy duyệt (L4) | Colab | TR4: có đáng xây nhánh VLM không | Andy duyệt PLN-008 + mốc tối thiểu chốt trước |
| 4 | Viết đặc tả 114 + 906 (ProjectConfig + gate pid) | 0 GPU | TR1, TR2 | sau 1 |
| 5 | Viết đặc tả 612 + 613 (gold builder + good-enough) — tái dùng holdout v0.3 / FID-611 | 0 GPU | TR3, TR6 | sau D.0 |
| 6 | 508 xuất OBB; 905 gói một người dùng | 0 GPU | TR9, TR10 | sau khi James trả lời §9 câu 2, 5 |

Xếp vào PLN-011 GĐ2: (2) = bước 2.1; (3) = 2.13; (4)–(6) = 2.14. Cập nhật PLN-011 + `project_status.json` khi Andy duyệt (vòng đời GOV-001 §5.2b bước 1).

### 12.5 Rủi ro cập nhật (bổ sung §8)
| Rủi ro | Mức | Bằng chứng | Giảm thiểu |
|---|---|---|---|
| Gold dự án mới do người không phải chuyên gia gán → mọi "good enough" vô nghĩa | Cao | PA-132 (Hydro chỉ tin nhãn chuyên gia; Andy không phải SME) | ProjectConfig bắt buộc khai người gán gold + `label_role=expert` có bằng chứng; thiếu → cổng 613 trả INCONCLUSIVE |
| Nhánh VLM tại chỗ kém, tốn công xây | Cao | CLM-267 (22,4%, nhạy prompt) | đo 7B trước (bước 3), mốc tối thiểu chốt trước; không đạt → bỏ VLM, dùng "gán vài chục mẫu + train" |
| Chọn theo gold do chấm lặp (gold nhỏ) | TB | FID-611 / PA-131 (cấm chấm checkpoint cũ trên holdout mới) | nhật ký mọi lượt đọc gold; gold mới mỗi phiên bản lớn |
| OBB bị khách dùng làm nhãn chính | TB | §12.1.3 | README xuất OBB nói rõ OBB suy ra, đáp án = mask |
| Licence trọng số khi giao khách | TB | gate WARN `mask2former-hydro` (V0 09/10) | xong 903 trước bước 6 |

### 12.6 Câu hỏi cho Andy (khuyến nghị in đậm)
1. Chốt "một codebase, mỗi dự án một workspace", **không di chuyển dữ liệu Hydro** (ProjectConfig trỏ đường dẫn hiện tại)? **Có.**
2. Duyệt 6 mã FID dự kiến (114, 220, 508, 612, 613, 906) để Claude viết đặc tả theo thứ tự §12.4? **Có** — 220 chỉ viết sau khi đo Qwen 7B.
3. Ưu tiên FID-218 (cold start giả lập trên Hydro) ngay sau cổng D, trước nhánh VLM? **Có** — rẻ, có đáp án, trả lời câu hỏi cốt lõi của slide.
4. Câu hỏi James §9 giữ nguyên; câu 1 (LineVue có được gửi cloud không) quyết định TR4, câu 3 (ai gán gold) quyết định TR3 / rủi ro cao nhất.

### 12.7 Đối chiếu ý định của Andy với slide James (Andy hỏi 2026-10-09 phiên 28; nguồn: `docs/consultation/LineVue/Flowchart/1–3.jpg` — trước ở `NewPipeline/`, đọc trực tiếp)
**Ý định Andy (Andy nói):** (A) công cụ auto-label áp dụng cho **nhiều ngành công nghiệp**, Hydro chỉ là dataset thử; (B) từ quy trình auto-label **trích một nhánh thành dây chuyền detect sản phẩm trực tiếp**. Có từ đầu tháng 10.

| Ý định | Bằng chứng trên slide (SL) | Khớp? |
|---|---|---|
| A — đa ngành, không riêng cáp | Slide 1: "Runs once **per class, per project**. **Client data is never pooled**, so every project starts here. Classes join the loop at different times"; slide 1–3 **không nhắc cáp / Hydro** ở bất cứ đâu; lớp lỗi khai báo bằng "Type, anchors, prompts" (chung, không gắn lĩnh vực) | **Khớp mạnh** — slide mô tả công cụ cho nhiều khách / nhiều dự án; đúng hướng "một lõi + cấu hình theo dự án" (§11, §12.3) |
| A — dùng train dataset để thắng cold start | Slide 2: Stage 1 → "Enough labels to train? e.g. [__] images" → **Train model v1** → Stage 2 model nháp, train lại khi đủ N nhãn | **Khớp** — và slide **để trống** số ảnh cần: đúng câu FID-218 đo được trên Hydro (§12.1.1) |
| B — nhánh detect sản phẩm trực tiếp | Slide 2: model v1 chỉ là "**Pre-label model**: boxes and masks" phục vụ người duyệt; **không có** bước triển khai, real-time, dây chuyền hay kiểm sản phẩm | **Chưa thấy trên slide** — model Stage 2 chính là thứ có thể triển khai, nên B là phần mở rộng tự nhiên, nhưng James **chưa nói**; phải hỏi (TP-026 đã hỏi "dây chuyền sản xuất hay hiện trường", chưa trả lời) |
| Đơn vị đầu tiên của khách | Slide 3: "LineVue GPT Test — specialized dataset, ~50 images"; "Open Source Models — Qwen"; "Pipeline Build — **single-user** pipeline version, core auto-labeling loop, Phase 1 testing" | Chưa biết LineVue thuộc ngành nào (tên gợi ý kiểm tra đường dây — **V3, chưa xác minh**); nếu đúng thì khách đầu tiên vẫn cùng ngành điện, chưa phải chứng minh đa ngành |

**Khác biệt về cách làm (không phải về đích):** slide mở đầu bằng VLM + SAM 3 zero-shot; số đo của dự án (§12.1.1–2) cho thấy VLM tại chỗ và SAM 3 yếu với vết mảnh, train model nhỏ sớm hiệu quả hơn → đây là đóng góp của Andy cho quy trình của James, không phải xung đột.

**Kết luận (V3 — suy luận từ 3 slide):** hiểu của Andy **đúng với (A)**: James đưa một quy trình auto-label tổng quát theo dự án / khách, cùng hướng Andy đang làm. **(B) chưa có trong slide** — trùng hướng ở chỗ Stage 2 tạo ra model detect, nhưng việc dùng model đó trên dây chuyền là ý của Andy, cần nói rõ với James.

**Câu hỏi cho James (bổ sung §9):** 6. Model Stage 2 có được dùng làm **detector chạy thật** (trên dây chuyền / hiện trường) cho khách, hay chỉ là công cụ gán nhãn? (gộp với TP-026). 7. LineVue thuộc ngành nào — có phải dự án đa ngành đầu tiên không?
**ADVISORY (quyền sở hữu):** Andy coi dự án là của mình từ đầu, còn slide đặt nó là quy trình cho "client" của bên James / Kinectrics. Phần nào thuộc Andy, phần nào thuộc kỳ thực tập là chuyện thoả thuận giữa Andy và James / Kinectrics; Claude không kết luận được. Andy nên chốt bằng văn bản trước khi mở rộng sang ngành khác hoặc nhánh B.
