# LVL-CONS-027 — Cross-check LVL-FID-012 v0.3 (bản để code) — Grok · GPT
ID: LVL-CONS-027 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17
Liên quan: [LVL-FID-012](../../features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v0.3 · [LVL-FID-013](../../features/LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.1 · [LVL-CONS-026](LVL-CONS-026_20261017_FID012_REVIEW_PILOT.md) (vòng v0.1) · QĐ 17 · Andy tin #738 ("đọc cross check, báo cáo tôi trước khi approve") · CA-022 (không tự sửa trước khi Andy quyết)
Nguồn được hỏi: Grok · GPT — nguyên văn `LVL-CONS-027/grok.md`, `gpt.md` (chép từ `docs/records/Andy_Note/`, sha256 giống). **`gpt.md` bị cắt ở dòng 94** ("So cảnh báo với IoU") — phần sau (có thể có mục P3 / kết luận) chưa nhận.

## 1. Câu hỏi
Andy gửi FID-012 v0.3 cho Grok / GPT cross-check "đủ rõ để code chưa". GPT ghi rõ chỉ có nội dung FID, không có code / README EXP / FID-011 / DS-002.

## 2. Bảng đối chiếu
**Phán quyết:** Grok — **READY FOR IMPLEMENTATION** sau 2 chỉnh nhỏ · GPT — **chưa giao code toàn bộ pipeline**: 4 BLOCKER + mơ hồ chỉ số (phần còn lại bị cắt).

**Kiểm V0 Claude làm thêm:**
- Mọi lượt có ảnh `train_dev` đều có ảnh trong `train_fit` (`split/v4/manifest.json`) → baseline "chỉ lượt" tính được cho mọi ảnh dev.
- **Lượt–nhãn dính mạnh trong `train_dev`:** lỗi ở lượt **chỉ có lỗi** (insp_20: 17 · insp_47: 31 · old_defect_folder: 7) = **55 / 157**; good ở lượt **chỉ có good** (insp_15: 18 · old_video 1–4: 14 + 16 + 5 + 6 = 41) = **59 / 139** *(v0.2 sửa: v0.1 ghi 65 — sai, đã cộng nhầm 6 ảnh good insp_09 dev, nhưng insp_09 có 103 ảnh lỗi ở `train_fit` nên không phải lượt một nhãn)*; ngược chiều: insp_05 `train_fit` chỉ 3 lỗi / 70 good nhưng dev có 17 lỗi → baseline "chỉ lượt" sẽ chấm thấp các ảnh lỗi này → baseline "chỉ lượt" nhiều khả năng **AUROC cao** — đúng là confound cần P0a đo (chưa tính số, chờ EXP-030).
- Thuật toán gom vùng **có đủ ở EXP-024 README §2** (Gauss σ 1 ô → xói mòn 1 ô theo mask cáp → liên thông trên ngưỡng phân vị 99 ô đã làm mượt → ≤ 3 vùng theo tổng điểm → point = đỉnh, OBB = `geometry.mask_obb`) nhưng **FID v0.3 chỉ trỏ "gom vùng EXP-024"**, không chép lại → GPT không thấy.
- Vì gom vùng xói mòn theo mask cáp → `proposal_point` **nằm trong mask cáp theo cấu tạo** (với A); với crop / ô cần giữ nguyên bước này.
- Toạ độ Qwen: thang `rel1000` đã kiểm ở EXP-004 / 014 (`coord_check_*.json`, V0); toạ độ đầu ra hiện là pixel ảnh gốc trong EXP-021–024 (V3 — chưa đọc lại từng script).
- FID v0.3 **đã có** (Grok / GPT yêu cầu lại): seed bootstrap cố định · sha256 bộ nhớ · tham số K / trục PCA / số mask ứng viên / tie-break ở README EXP-025 · log giá trị thô cảnh báo · schema CVAT ở README · ghi số cấu hình · "không thử thêm biến thể trên `train_dev`" · báo riêng `not_visible` / `uncertain` · thứ tự trung bình ảnh → nhóm.

| # | Vấn đề | Grok | GPT | Claude đánh giá | Đề xuất sửa (chờ Andy) |
|---|---|---|---|---|---|
| 1 | `image_score` khi mask cáp rỗng / < 3 token | thêm luật (0 hoặc nan + cảnh báo) | **không gán 0** (0 = "bình thường"); thêm trạng thái `cable_not_found` / `cable_mask_invalid` / `scoring_failed` / `scored` | **Đúng, GPT chính xác hơn** — FID có cảnh báo `s0_failed` nhưng chưa có luật điểm | thêm trường `status` 4 giá trị; điểm = NaN; báo riêng, **không loại ngầm** khỏi mẫu số |
| 2 | **Hợp đồng toạ độ** (BLOCKER 1) | — | mọi toạ độ pixel ảnh gốc, `xyxy` / `xy`, biên, xoay 90° chiều nào, mask cùng H × W, OBB góc / thứ tự đỉnh | **Đúng** — FID chưa có mục này; dễ lệch vài px khi crop / ô / xoay | thêm §3.3a hợp đồng toạ độ (pixel gốc, `xyxy` biên trái-trên inclusive / phải-dưới exclusive, xoay `np.rot90(k=1)` + phép ngược lưu tường minh, mask H × W gốc nearest, OBB theo quy ước `geometry` hiện có) + test khứ hồi |
| 3 | **Thuật toán tạo vùng** (BLOCKER 2) | — | ngưỡng phân vị nào, theo token hay pixel, chung / theo lượt, liên thông, diện tích tối thiểu, tie-break, point = cực đại hay tâm | **Đúng một phần** — thuật toán có ở EXP-024 (V0) nhưng FID chỉ trỏ; thiếu: ngưỡng **toàn dự án** (không theo lượt), **đóng băng thành artefact** dùng chung mọi biến thể, diện tích tối thiểu, tie-break | chép thuật toán EXP-024 vào FID §3.6 + ngưỡng = phân vị 99 trên token đã làm mượt của 10 % good để riêng, **một ngưỡng / biến thể, lưu sha256** |
| 4 | **Nhiễm `hold`** (BLOCKER 3) | — | audit theo **nhóm**: unseen / seen_image / seen_group / used_for_decision / unknown; nếu không loại trừ được → gọi "tập đánh giá đã tiếp xúc" | **Đúng, mở rộng hợp lý** mục P0a (FID chỉ so sha256 trong `figs/`) | P0a thêm bảng phân loại nhóm `hold`; tên gọi theo kết quả |
| 5 | **Winner's curse P1** (BLOCKER 4) | luôn tính KTC ghép cặp, seed cố định | ghi rõ số P1 là "kết quả chọn lựa", **báo mọi biến thể**, `hold` không dùng chọn lại | **Phần lớn FID đã có**; thiếu câu "báo mọi biến thể" và nhãn "kết quả chọn lựa" | thêm 2 câu vào §3.6 / §4 |
| 6 | Gộp ô chồng (max) có thể ưu ái pixel phủ nhiều lần; "mỗi token tính một lần" mơ hồ | chiếu về gốc trước rồi max | nói rõ tính trước hay sau chiếu | Đúng, mơ hồ thật | định nghĩa: chiếu token → lưới pixel gốc (mỗi pixel lấy max các token phủ nó) → `image_score` tính trên **lưới token gốc của ô**, mỗi token ô đếm một lần; test |
| 7 | Pointing hit dễ hơn khi vùng khoanh rộng / dùng box | — | lưu diện tích vùng khoanh; báo riêng polygon vs box | **Đúng, điểm mới** | báo hit theo loại khoanh + diện tích vùng / diện tích cáp; khuyến nghị Andy khoanh **polygon** khi được |
| 8 | FP good: vùng tính thế nào, `s0_failed` có trong mẫu số | — | định nghĩa đủ | Đúng (phụ thuộc #3) | theo thuật toán #3; ảnh `s0_failed` giữ trong mẫu số, báo riêng |
| 9 | Baseline "chỉ lượt" | — | lượt không có ở `train_fit`? tỉ lệ 0 / 1 → AUROC trong lượt không tính được → báo "undefined" | **V0: mọi lượt dev có ở fit**; lượt một nhãn → AUROC trong lượt không tính — đúng, cần báo | ghi "undefined" cho lượt một nhãn; báo số ảnh / nhóm thuộc lượt một nhãn (55 / 157, 59 / 139) |
| 10 | P0s "ngẫu nhiên" + "gồm ca khó" mâu thuẫn | — | tách **P0s-random** (ước tỉ lệ lỗi) / **P0s-challenge** (báo riêng) + tiêu chí định lượng | **Đúng** — lỗi viết của Claude | tách 2 phần; tiêu chí: bề rộng mask / bề rộng cáp khoanh tay ≥ 0,9 dọc khung, nền lọt < 5 % diện tích mask (ước bằng mắt — V3) |
| 11 | P2a hạt chuyên gia "dịch vài px" | — | phân phối, số lần, seed; dịch ra ngoài lỗi là stress test riêng; Hydro chỉ có mask một phần | Đúng; Hydro: 105 / 494 lỗi có mask (V0, CONS-024) → IoU / Dice **chỉ trên lỗi có mask** | ghi vào README EXP-025; FID thêm câu "chỉ chấm mask trên lỗi có mask chuyên gia" |
| 12 | P2b "phủ ≥ 50 % vùng khoanh" thưởng mask khổng lồ | — | thêm phạt độ phình: diện tích mask / vùng khoanh, mask / cáp | **Đúng** | báo phủ + tỉ lệ phình cùng nhau |
| 13 | `proposal_point` ngoài mask cáp | cảnh báo / loại | — | Với A **đã nằm trong** theo cấu tạo (xói mòn mask, V0 EXP-024); với crop / ô phải giữ bước xói mòn | ghi rõ trong §3.6 |
| 14 | Lưu danh sách 10 % good để riêng | lưu sha256 | đóng băng ngưỡng | Đúng | thêm "danh sách ảnh + sha256" |
| — | (phần GPT bị cắt) | — | ? | chưa đọc được | **Andy dán phần còn lại** của GPT nếu có |

**Nhận định chung (Claude):** Grok đúng nhưng phần lớn **nhắc lại điều FID đã có**; 2 gap thật (#1, #13 — #13 đã giải theo cấu tạo). GPT **đúng ở hầu hết** điểm và có 4 điểm mới đáng giá (#2 hợp đồng toạ độ, #4 nhiễm `hold` theo nhóm, #7 vùng khoanh rộng / box, #12 mask phình); BLOCKER 2 (#3) là do FID **trỏ** EXP-024 mà không chép — sửa dễ. Không điểm nào đổi hướng đi. Kiểm V0 thêm: **lượt–nhãn dính mạnh** → P0a càng cần làm trước.

### 2c. Tự rà bản đối chiếu này (Andy #739 "cross check còn lỗi gì không?")
| # | Lỗi / điểm yếu trong chính CONS-027 v0.1 | Sửa |
|---|---|---|
| a | **Sai số:** "good dev ở lượt chỉ-good = 65 / 139" — cộng nhầm 6 ảnh good insp_09 (insp_09 có 103 lỗi ở `train_fit` → không phải lượt một nhãn) | **59 / 139** (V0, `split/v4/manifest.json`); thêm chiều ngược insp_05 (fit 3 lỗi / 70 good, dev 17 lỗi) |
| b | Đề xuất #2 "`xyxy` biên inclusive / exclusive" **chưa đối chiếu code** — V0 `src/lvl/geometry.py`: quy ước dự án là box **`[x, y, w, h]` pixel gốc** (góc pixel, `x + w` là biên phải không gồm), `normalize_box` → `[x1, y1, x2, y2]` đã cắt theo ảnh; OBB `mask_obb`: tâm, `w ≥ h`, `theta` từ +x tới cạnh dài, chiều kim đồng hồ (y xuống), [0, 180), 4 đỉnh; `n_parts` liên thông 8 (FID-004 §3.3) | #2 sửa: hợp đồng toạ độ = **giữ quy ước `geometry` hiện có** (xywh pixel gốc + OBB FID-004), không đặt quy ước mới |
| c | Tiêu chí P0s "bề rộng mask / cáp ≥ 0,9, nền lọt < 5 %" ở #10 là **số Claude tự đặt** (V3), cùng kiểu lỗi CA-022 | ghi "đề xuất, Andy chốt" |
| d | GPT bị cắt ở dòng 94 — mọi kết luận về GPT chỉ trên phần đã nhận | chờ Andy dán phần còn lại (nếu có) |
| e | Grok / GPT đọc FID **không kèm** EXP-024, DS-002, code → một số "thiếu" là do Claude chỉ **trỏ** sang tài liệu khác (gom vùng, số nhóm `hold`) | FID v0.4 tự đủ: chép định nghĩa cần để code, không chỉ trỏ |
Không thấy lỗi khác khi đối chiếu lại các khẳng định V0 trong §2 (55 / 157 lỗi ở lượt chỉ-lỗi; mọi lượt dev có ở fit; Hydro 105 / 494 lỗi có mask — CONS-024; thang `rel1000` — EXP-014 README; gom vùng xói mòn theo mask — EXP-024 README).

### 2d. GPT vòng 2 — Enhanced-PatchCore vào FID-013 (Andy #741, `gpt_r2.md`)
**Kiểm V1 (Claude đọc trang gốc 2026-10-17):** trang dự án CableInspect-AD: Enhanced-PatchCore = *"an improved approach to PatchCore that sets thresholds using only a training set with a few nominal images"*; đánh giá few-shot + many-shot, image-level F1 / FPR so VLM, có pixel-level; trên dataset **crop, bỏ nền**: *"AUPRO of 0.53 ± 0.08 compared to 0.27 ± 0.06 for WinCLIP"*; code `https://github.com/mila-iqia/cableinspect-ad-code` → `src/enhanced-patchcore/`, **Apache-2.0** (sidebar, `license.txt`); không ghi VRAM, cần CUDA 12; anomalib "latest" chỉ để chạy WinCLIP. **Dataset CableInspect-AD: CC BY-NC-SA 4.0** (phi thương mại) — trang tự ghi lẫn "public domain".
| # | GPT nói | Đánh giá Claude | Đề xuất |
|---|---|---|---|
| r2-1 | Thêm vào **FID-013**, không vào FID-012 (giữ "chỉ Qwen + SAM 3") | **Đúng** — khớp QĐ 38 (a) | nhận |
| r2-2 | Đừng gọi "Enhanced-PatchCore" khi chưa định danh paper / repo / phiên bản / backbone | **Đúng, nhưng nay đã định danh được (V1)**: repo chính thức Apache-2.0; điểm khác chính = ngưỡng từ vài ảnh bình thường | E1 tách **E1a PatchCore (anomalib)** + **E1b Enhanced-PatchCore (repo chính thức, ghi commit)** |
| r2-3 | E1.0 định danh trước khi code: backbone, checkpoint, memory bank, licence code + backbone + dependency, VRAM | Đúng; licence **weights backbone** (WideResNet ImageNet?) chưa kiểm | điều kiện chạy E1b |
| r2-4 | So công bằng: cùng snapshot / split / nhóm / mask cáp; memory chỉ good `train_fit`; artefact riêng từng phương pháp | Đúng, trùng FID-012 §3.1 / §3.6 | dẫn chiếu FID-012 |
| r2-5 | Chỉ số báo riêng: AUROC · FP good · pointing nhóm · chi phí · failure cases | Đúng, trùng FID-012 §3.4 | nhận |
| r2-6 | Không thay Qwen-kNN chỉ vì AUROC dev cao hơn; 3 kết cục (dừng / nghiên cứu tiếp / mở FID sửa đổi) | Đúng, khớp FID-013 §3.2 "QĐ mới" | thêm 3 kết cục |
| r2-7 | Câu ghi chú ngắn vào FID-012 §2.3 | Đúng, vô hại | thêm 1 câu |
| — | (Claude bổ sung) **Bước tái lập trước:** vì CableInspect-AD = dataset Hydro của dự án, chạy E1b trên **phép chia gốc của bài** để tái lập một số đã công bố (sanity check code) trước khi chạy LineVue | V3 — chưa kiểm phép chia gốc có trong repo | điều kiện E1b |
| — | (Claude bổ sung) Licence dataset CC BY-NC-SA → kết quả trên Hydro chỉ dùng **nội bộ / nghiên cứu** | V1 | ghi giới hạn |
Không thấy ý sai trong `gpt_r2.md`; ý r2-2 nay đã giải được bằng nguồn V1.

## 3. Kết luận + việc (chờ Andy)
Đề xuất: FID-012 → **v0.4** với 14 sửa trên (đã chỉnh theo §2c). **Andy #740 "đồng ý đề xuất trên. sửa cập nhật lại" → đã làm FID-012 v0.4.** Phần GPT sau dòng 94 chưa nhận — nếu có, đối chiếu thêm.

## 4. Không nhận — vì sao
- GPT "chưa giao code toàn bộ pipeline": đồng ý cho P1–P3, nhưng **P0a + P0s + unit test** code được ngay sau khi sửa #1–#3 (không chọn cấu hình).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-17 | Andy #741: GPT vòng 2 (`gpt_r2.md`) Enhanced-PatchCore → §2d; kiểm V1 repo chính thức Apache-2.0, AUPRO 0,53 vs 0,27, dataset CC BY-NC-SA; chưa sửa FID-013 |
| v0.2 | 2026-10-17 | Andy #739 tự rà: sửa **65 → 59 / 139** ảnh good dev ở lượt chỉ-good (cộng nhầm insp_09); thêm §2c tự rà (ngưỡng P0s 0,9 / 5 % là số tự đặt; quy ước biên `xyxy` chưa đối chiếu code `geometry`); GPT vẫn bị cắt |
| v0.1 | 2026-10-17 | Andy #738: đối chiếu Grok + GPT (GPT bị cắt dòng 94) cho FID-012 v0.3; 14 điểm; kiểm V0 lượt × nhãn, gom vùng EXP-024; chưa sửa FID |
