# LVL-FID-014 — Kiểm nhãn Good / Anomaly bằng 2–3 model khác cơ chế + người xác nhận: tập đã kiểm, tập ca biên, Gold độc lập — bổ sung, không đổi pipeline, không chạm tập đánh giá
ID: LVL-FID-014 | Version: v1.3 | Status: APPROVED | Date: 2026-10-18
Truy vết: **QĐ 51** (Andy #901 "đồng ý 1 2 3 4" — 3 sửa nhỏ, nội dung đúng như đã trình) · **QĐ 50** (Andy #894 "FID-014 lên v1.1 APPROVED") · **QĐ 49** (Andy #890, [source §9](../records/source/20261018_andy_gold_quy_trinh.md)) + [LVL-CONS-032](../records/consultations/LVL-CONS-032_20261018_EXP033_KIEM_NHAN_DOT0_REQUEST.md) v0.4 §2e (Pilot · Grok · GPT) · nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../records/source/20261018_andy_kiem_nhan_gold_ca_bien.md) (Andy #772–#784) + [20261018_andy_gold_quy_trinh.md](../records/source/20261018_andy_gold_quy_trinh.md) (#813–#826) · **SRS §5b D-11 (DQ-001)** · SRS-CS-002 / 003 / 004 (Gold) · SRS-CS-009 + BO-02 (người kiểm, sửa) · SRS §5b D-10 (Gold có lỗi + ít good sạch) · **QĐ 46** (V1–V12 + 6 câu §12 + phép thử nhãn gốc) · **QĐ 45** (Gold 3 giai đoạn, Thiết kế A, hàng rào rò rỉ) · QĐ 43 (S1–S15, mù nhãn gốc, Gold nguồn b) · QĐ 42 (Hướng 1) · QĐ 44 (FID-012 B) · QĐ 39 · QĐ 40 · QĐ 41 · [LVL-CONS-030](../records/consultations/LVL-CONS-030_20261018_KIEM_NHAN_GOLD_CA_BIEN_REQUEST.md) v0.8 §2d / §2f / §2g (Pilot · Grok · GPT, 2 vòng) · [LVL-RPT-017](../records/reports/LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/README.md) · thí nghiệm [LVL-EXP-033](../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/README.md) · liên quan [FID-012](LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3, [FID-013](LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.7
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/label_audit.py` (mới), `src/lvl/stage0.py` + `src/lvl/gold.py` (dùng chung), EXP-033; dữ liệu `projects/linevue/label_review/` (ngoài git; thẻ + sha256 trong git)

> **v1.2 APPROVED** (QĐ 51, Andy #901) — 3 sửa sau phản biện agent [`agent_r1_exp033v03.md`](../records/consultations/LVL-CONS-032/agent_r1_exp033v03.md): **[v1.2-a]** toàn bộ ảnh old_video + old_defect phần train vào `exposed` (Andy đã xem qua ảnh ghép RPT-012; cũng chặn lộ nhãn qua cỡ ảnh old_defect) · **[v1.2-b]** nhóm lẫn nhãn rơi vào `calib` giữ nguyên `calib` (cờ ghi ở FID-012), không xem lúc này · **[v1.2-c]** fold OOF DINOv2 = **leave-one-group-out** (thay K = 5 ở R4) + rút Gold **có hệ thống** theo thứ tự lượt (π đều, không tầng π = 0).
> **v1.1 APPROVED** (Andy #894, 2026-10-18 — QĐ 50) — **sửa đổi theo CONS-032 (QĐ 49), không thiết kế lại.** 9 chỗ đổi, đánh dấu **[v1.1-Rn]**: R1 Gold Hydro không thay Gold LineVue — chia vai trò = kế hoạch sau CT-032 (§0) · R2 đợt 0 trừ nhóm đã lộ (§2.5) · R3 mask cáp S0 cho mọi ảnh được chấm (§3) · R4 fold OOF chỉ theo nhóm (§3) · R5 vùng biên + trần Uncertain (§4) · R6 CVAT mã ảnh trung tính (§4) · R7 polygon trong Gold (§5) · R8 trọng số 2 giai đoạn (§5) · R9 cỡ mẫu κ ≥ 50 cặp (§4, §5, §7) · thứ tự chấm điểm trước đợt 0 (§8). Phần không đánh dấu = nguyên văn v1.0.
> **v1.0 APPROVED** (Andy #829 "duyệt FID-014 v0.3 lên APPROV", 2026-10-18) — nội dung = v0.3 (QĐ 46: 12 sửa V1–V12 của CONS-030 §2g, 6 câu §12, phép thử nhãn gốc ở đợt 0; QĐ 45). Số ghi "**đề xuất**" là Claude đặt — Andy chốt sau đợt 0 (§12). Được code `label_audit.py`; GPU (EXP-033) cần README được duyệt.

> **v1.3 (QĐ 68, Andy #1097 / #1098, 2026-10-19):** **Gold LineVue** = bộ VALIDATION (FID-009 ②) làm theo QĐ 67 — AI đề xuất + SAM 3 vẽ mask, **Andy xác minh** (nhãn Andy thay nhãn khách, lưu cả hai), không train. Luật Gold cũ "gán mù, không hiện nháp model" (Giai đoạn 2, bảng rủi ro, Không làm) **thay bằng QĐ 68**; vẫn khuyến nghị mã ảnh trung tính (R6). Nhóm dự trữ 80 ảnh có thể thêm vào Gold LineVue cùng quy trình. Audit nhãn train + tập ca biên giữ nguyên. TEST / 50 ảnh bàn giao khoá như cũ.

## 0. Mục tiêu, vai trò và ranh giới
- **Mục tiêu (V12):** không phải sửa nhãn để làm đẹp số AUROC hiện tại, mà để có **dữ liệu đáng tin hơn**: bộ nhớ good sạch, **Gold** để chấm mọi model, và **tập ca biên** thật sự có trong sản xuất của khách.
- **Vấn đề (Andy):** khách công nghiệp đưa 2 thư mục `good/` + `anomaly/` + mô tả bằng lời; **ảnh bị lẫn giữa 2 thư mục mà khách không biết**; nhiều lỗi **tinh vi**. Đây là thử thách thật của khách.
- **Ba sản phẩm dữ liệu tách rõ:** (a) **nhãn audit** (tập đã kiểm → bộ nhớ good / train; xem một lần, "≈ Silver") · (b) **Gold độc lập** (chấm model, không train) · (c) **tập ca biên** (chấm riêng, khám phá). Mỗi ảnh ghi **cơ chế được chọn**, xác suất chọn, ai đã xem, và **được dùng cho việc gì**.
- **Máy chọn ảnh, người quyết.** Model chỉ xếp hàng ảnh cần xem (`priority_rank`), **không tự đổi nhãn**, và người xem **không thấy** mức nghi của máy (§4). Model đồng ý với nhau chỉ là **tầng ưu tiên**, không phải chân lý (model có thể cùng sai trên lỗi tinh vi).
- **Bổ sung, không thay:** không đổi detector / SAM 3 / đặt tên của FID-012; Hướng 1 (QĐ 42). So model để **chọn** là việc FID-013 / Gold — FID-014 **không chọn model thắng**.
- **Không chạm tập đánh giá:** `hold` + `inspection_14` **không quét, không xem, không sửa** (Andy #778, #781); code **từ chối** ở cấp đầu vào (§2.6). Số trên `hold` = **benchmark theo nhãn khách** (§7), không phải ground truth đã xác minh; không mở `hold` vì số thấp hay khó giải thích.
- **[v1.1-R1] Gold Hydro không thay Gold LineVue** (giải thích #887): gold Hydro (nhãn chuyên gia — G-579, Gold mask 289 của FID-012 P2a, FID-015) không trả lời được 3 việc chỉ ảnh LineVue trả lời được: tỉ lệ lẫn nhãn trong thư mục khách · độ sạch bộ nhớ good LineVue · độ đúng trên miền LineVue (camera, cáp, loại lỗi khác). Cách chia vai trò "Hydro phát triển / Gold LineVue chỉ xác nhận" = **ghi nhận trao đổi, kế hoạch sau (CT-032)** — **chưa phải QĐ** (Andy #891).
- **Vị trí:** SAU chia tập theo nhóm + khoá `hold` / test, TRƯỚC dựng bộ nhớ good / train. Mẫu chuẩn cho khách công nghiệp mới: EDA → chia theo nhóm + khoá → **kiểm nhãn phần train (FID-014)** → Stage 0 → vòng 2 stage của James.

## 1. Thuật ngữ
| Từ | Nghĩa |
|---|---|
| Nhãn gốc (v4) | nhãn khách theo thư mục — **không bao giờ sửa tệp gốc** |
| Nhãn audit (`v5r1`, `v5r2`) | quyết định người theo vòng; chỉ cộng thêm, không ghi đè |
| Tập đã kiểm (≈ Silver) | ảnh có nhãn audit, nhóm vai trò `audit-train` → bộ nhớ good / train; **không** dùng chấm cuối |
| **Nhóm dự trữ Gold** | nhóm do code rút ngẫu nhiên (§5), vai trò `gold`, **chưa ai xem** → **chưa phải Gold** (SRS-CS-002 "do người gán") |
| **Gold nháp** | nhóm dự trữ đã được Andy gán mù, chưa xem lại / phân xử |
| **Gold v1** (Gold cấp ảnh) | đã gán mù theo rubric khoá + xem lại 15 % + phân xử + đóng băng sha256; **không bao giờ train** (SRS-CS-003), chấm mọi model (SRS-CS-004). **Khác** "Gold mask Hydro" của FID-012 P2a |
| Tập ca biên | ảnh nhãn đúng nhưng khó (§4 thẻ); chấm riêng; ca model gợi ý = **challenge**, báo riêng |
| `priority_rank` | thứ tự xem do điểm model — **không** phải xác suất nhãn sai, **không** phải nhãn |

## 2. Chuẩn bị trước đợt 1 (khoá)
1. **Bảng nhóm → vai trò** `group_role.csv`: mỗi `physical_unit_id` của `train_fit` + `train_dev` một vai trò **cho cả nhóm**: `audit-train` · `gold` · `dev-select` (= `train_dev`, chọn cấu hình) · `calib` (nhóm chứa ảnh `heldout_good` của FID-012) · `locked` (`hold`, `test`). Khoá + sha256 **trước khi xem ảnh nào**.
2. **Danh sách ảnh đã lộ** (V2, QĐ 45): trước khi rút Gold, lập `exposed.csv` = ảnh `train_fit` **và `train_dev`** đã xuất hiện ở hình báo cáo, `p0s_review.csv`, ảnh Andy khoanh, `EXP-030/results/heldout_good.txt` (58 ảnh — ngưỡng FID-012 §3.4), ví dụ rubric. Nhóm có ảnh trong danh sách **không vào quần thể Gold** và **[v1.1-R2] không vào đợt 0**. Một tệp tập trung, mỗi dòng: `image_id`, sha256 tệp, `physical_unit_id`, nguồn phát hiện, tài liệu / hình, trạng thái (`exposed` / `near_duplicate_exposed` / `unknown`), lý do, thời điểm. Danh sách là **cận dưới** (hình ghép không ghi mã, ảnh xem trong chat không lưu) — ghi giới hạn này; quy tắc gần trùng khoá **trước** khi rút, không mở rộng sau khi thấy kết quả.
3. **Rút nhóm dự trữ Gold** theo §5 (Thiết kế A) + seed khoá. Kiểm: Gold ∩ (bộ nhớ good ở mọi fold ∪ `calib` ∪ `exposed` ∪ `dev-select`) = ∅ — có giao → **dừng**, chia lại có truy vết; không âm thầm loại ảnh sau khi đã xem kết quả.
4. **Rubric khách** (V5, QĐ 46): **Claude soạn v1.0 nháp** từ mô tả khách — "**lỗi theo tiêu chuẩn khách (defect / nonconforming)**" vs "**trông khác thường nhưng chấp nhận được**" — kèm ảnh ví dụ **chỉ từ nhóm `audit-train` / `dev-select`** (không từ nhóm Gold); Andy sửa. Câu chưa rõ → hỏi khách / James. Rubric **v1.0 → đợt 0 → khoá v1.1** trước đợt 1 và trước Gold; mỗi quyết định ghi phiên bản rubric; sửa rubric sau đó → ghi lại + gán lại Gold.
5. **Đợt 0 — pilot ngẫu nhiên mù:** ~50 ảnh từ `audit-train` + `dev-select` **trừ nhóm `exposed`** [v1.1-R2], **không theo điểm model**; tầng chính = **nhãn gốc** (phân bổ tỉ lệ), lượt = **phân tầng ngầm** (xếp theo lượt rồi rút hệ thống) — không ép 31 lượt × 2 nhãn thành tầng cứng; ghi xác suất chọn → đo thời gian / ảnh, tỉ lệ Uncertain, tỉ lệ nhãn sai nền (mô tả), các chỗ rubric mơ hồ. **Phép thử nhãn gốc (QĐ 46):** chia ngẫu nhiên nửa ảnh **hiện** nhãn gốc / nửa **ẩn** (ảnh khác nhau — **không** đo trong-người, vì người nhớ ảnh) → so thời gian / ảnh + tỉ lệ Move (KTC) → Andy quyết cách hiển thị hàng nghi từ đợt 1. **Chỉ là thăm dò** (25 ảnh / nhánh × tỉ lệ sai vài % ≈ 1–2 ca Move — không đủ lực kết luận về neo; thời gian đo được hơn). Không có ảnh lặp ở đợt 0 (rubric chưa khoá). Đợt 0 làm với rubric chưa khoá → **không vào Gold**; ngân sách giờ công chốt từ thời gian thật đợt 0.
6. **Kiểm quyền trong code** (V10): `label_audit.py` assert vai trò **trước khi** đọc ảnh, tạo mask, tính embedding, sinh ảnh xem trước hay cache: nhóm đúng vai trò cho thao tác; Gold không vào bộ nhớ / hiệu chỉnh; `hold` / `inspection_14` bị từ chối cho mọi lệnh FID-014; manifest / hash / vai trò lệch → **dừng**, không đoán. Mọi lần đọc, xuất ảnh, ghi cache, ghi artefact có **nhật ký** (`audit_log.jsonl`).

## 3. Quét bằng 2–3 model khác cơ chế + tầng ưu tiên (V7)
| Model | Cấu hình | Loại | OOF | Ghi chú |
|---|---|---|---|---|
| DINOv2-small patch kNN | cả khung bgfill (1344 × 756 → 96 × 54 patch) | normal-reference | **có** | dev 0,845 (cả khung) — ô cáp 0,746 |
| AnomalyCLIP | ô cáp 518 | zero-shot | **không cần** (không học từ LineVue) | dev 0,757; khoá checkpoint + tiền xử lý |
| PatchCore WRN50 hoặc Qwen-kNN C2 (tạm — QĐ 44) | ô cáp | normal-reference | có | **vòng 2**, sau khi bộ nhớ good sạch |
- **[v1.1-R3] Mask cáp (S0) cho mọi ảnh được chấm:** "bgfill" và "ô cáp" cần mask dây cáp (Qwen chỉ vị trí → SAM 3 vẽ mask; ngoài mask nới 12 px tô xám 128 — EXP-022 §4.1, kiểm 19 / 20 đúng). V0: mask hiện có **882 ảnh** (586 good `train_fit` + 296 `train_dev` — chỉ dựng cho bộ nhớ good) → **thiếu 697 ảnh anomaly `train_fit`**. Trước khi chấm: chạy S0 cùng tham số cho ảnh còn thiếu (V2 ước: ~17 phút GPU theo nhịp EXP-022 ~21 phút / 882 ảnh); ảnh S0 lỗi (cờ iou < 0,9) → **tầng 3** (thiếu điểm), không chấm bừa. Mask vết lỗi do **người** khoanh (§4) — không dùng SAM 3 cho Gold.
- **Kết hợp để xếp hàng, không so để chọn model.** Các model **khác cơ chế**, không "độc lập thống kê": đồng thuận không chứng minh đúng, bất đồng không chứng minh model nào sai. Số AUROC ở bảng đo trên đầu vào khác nhau → **không** xếp hạng chất lượng model ở đây.
- **Artefact mỗi model:** model ID / checkpoint / revision / sha256, tiền xử lý, tập dữ liệu, commit, hash tệp điểm, thời điểm tạo (manifest niêm phong). **Chấm lại** sau khi bộ nhớ good được kiểm = **phiên bản điểm mới** (hash, thời điểm khác) — không ghi đè, không trộn điểm cũ / mới trong một hàng mà không ghi nguồn.
- **OOF theo nhóm** (model có bộ nhớ LineVue): **[v1.2-c] leave-one-group-out** (khi chấm ảnh `audit-train`, bộ nhớ bỏ patch của chính nhóm; ảnh `dev-select` chấm trên toàn bộ bộ nhớ; `--folds kfold` K = 5 giữ làm tuỳ chọn) — fold theo `physical_unit_id` **[v1.1-R4] — chỉ theo nhóm, không theo lượt** (chia theo lượt làm bộ nhớ mất ảnh good cùng lượt → lệch miền); cân bằng lượt / nhãn giữa các fold khi có thể; bộ nhớ không chứa nhóm của ảnh đang chấm; mỗi điểm truy được fold + danh sách nhóm trong bộ nhớ; fold thiếu good tham chiếu → **unavailable** (không lùi về in-sample). Nhóm `gold` / `calib` **không** vào bộ nhớ ở fold nào.
- **Chuẩn hoá:** lượt có đủ 2 nhãn → phân vị **trong lượt**; lượt 1 nhãn → giữ điểm gốc, **hàng riêng**; báo "cờ dồn theo lượt". Nhãn gốc chỉ dùng **phân tầng thống kê**, không tham gia chọn ảnh ngoài quy tắc này.
- **Hai hàng:** (A) good nghi lỗi (điểm cao) · (B) anomaly nghi good (điểm thấp). Mỗi model đánh dấu **top-q % = 10 %** (QĐ 46) theo hàng / tầng, **q khoá trước đợt, không tăng theo yield đã thấy**. **Tầng 1** = ≥ 2 model đánh dấu · **tầng 2** = 1 model / vùng chồng (hay có ca biên) · **tầng 3** = thiếu điểm / lỗi tách cáp. Thứ tự trong tầng = `priority_rank` (trung bình thứ hạng trên các model có điểm hợp lệ). Lưu: điểm gốc, thứ hạng từng model, số model hợp lệ, cờ dồn theo lượt, **số ảnh hợp mỗi tầng + tỉ lệ trùng giữa model** (2–3 model × 10 % ≠ 10 % tổng). Cặp gần trùng khác nhãn (cùng nhóm / lượt) = cờ phụ, không phải bằng chứng.

## 4. Người xem
- **Đợt 50 ảnh** (QĐ 46); ảnh vào đợt theo tầng ưu tiên **+ mẫu ngẫu nhiên mù 15 % ở đợt 1–2, 10 % sau**, lấy từ **toàn bộ** ảnh đủ điều kiện (kể cả đã bị đánh dấu), **ghi xác suất chọn**. **Xáo trộn thứ tự** trong đợt (tránh lộ "ảnh đầu = ảnh nghi").
- **Hiển thị:** ảnh gốc + dải cáp phóng to (+ cặp gần trùng đặt cạnh nếu có). **Không** hiện điểm, cờ, tầng, lý do được chọn, nháp model. **[v1.1-R6] Mã ảnh trung tính:** tên tệp LineVue **lộ nhãn gốc** (V0 DS-002: ảnh anomaly mang hậu tố loại lỗi `unspecified` / `cable_deform`; thư mục `old_old_defect_folder`) → task CVAT dùng mã ngẫu nhiên, bảng ánh xạ giữ **ngoài** CVAT; không để nhãn gốc lộ qua tên task / ảnh / thuộc tính / đường dẫn / thứ tự; thử 1 task trước khi giao đợt. **Mẫu ngẫu nhiên và Gold: mù nhãn gốc** — người tự chọn Good / Anomaly / Uncertain, máy suy Keep / Move. Ảnh hàng nghi: hiện / ẩn nhãn gốc **theo kết quả phép thử đợt 0** (§2.5). Mọi bảng ghi rõ chế độ hiển thị.
- **Quyết định:** **Keep Original Label** · **Move** (→ Good / → Anomaly) · **Uncertain**. **Lý do bắt buộc** cho Uncertain (mã **U1** mờ · **U2** chưa rõ tiêu chuẩn · **U3** quá nhỏ · **U4** bất đồng · **U5** khác + mô tả) **và cho Move → Good** (V6 — chuyển nhầm ảnh lỗi sang good làm bẩn bộ nhớ good). Uncertain giữ nhãn gốc.
- **[v1.1-R5] Vùng biên (QĐ 49 a, theo GPT CONS-032 T10):** vết **rõ theo định nghĩa rubric** → quyết Good / Anomaly (+ thẻ loại vết). Loại vết **chưa có tiêu chuẩn khách** (sước nhẹ, bẩn, ố màu…) → **Uncertain U2 + thẻ loại vết + 1 câu mô tả** — người duyệt không chuyên **không tự đặt tiêu chuẩn khách**; không tạo lớp mới; thang mức độ 0–3 chỉ thêm khi khách xác nhận. Khách trả lời → đổi cách xử lý theo trả lời, ghi nguồn, gán lại ảnh U2 (không cần tìm lại nhờ thẻ).
- **Thẻ khó:** `label-ambiguous` (không quyết được theo rubric) · `visually-hard` (lỗi tinh vi thật / biến thể hợp lệ của good — = "ca biên" của Andy) · `model-hard` (máy ghi: model sai / bất đồng — thuộc tính hệ thống, **không** dùng làm tập so model vì model định nghĩa tập thì chắc chắn thua trên tập đó) + mô tả khác biệt (đầu vào đặt tên FID-012 P3).
- **Vị trí:** ảnh anomaly (Keep hoặc Move → Anomaly) khoanh vết (polygon ưu tiên). **P0b của FID-012 = mẫu ngẫu nhiên có seed riêng, độc lập hàng** (QĐ 44), xem chung phiên; ảnh hàng khoanh thêm chỉ là phụ. Xác nhận "có lỗi" cấp ảnh không tạo polygon / mask.
- **Chất lượng người xem (V6):** theo dõi thời gian / ảnh và tỉ lệ Move / Uncertain theo **vị trí ảnh trong đợt** (mệt mỏi); chia phiên ≤ 50 ảnh, ghi giờ nghỉ. **Uncertain > 25 % một đợt (đề xuất) = cờ dừng, xem lại rubric** — **[v1.1-R5]** là ngưỡng kích hoạt, **không phải mục tiêu ép xuống**; Uncertain báo **tách theo mã U1–U5**; vượt trần do U2 (chưa rõ tiêu chuẩn) → gửi câu hỏi khách, không ép quyết.
- **Đồng thuận người:** Andy **tự xem lại sau ≥ 1 ngày** (không thấy quyết định cũ) → raw agreement + Cohen κ nội-người — đo **nhất quán**, không đo độ đúng; có người thứ hai → κ liên-người trên mẫu Gold; ảnh bất đồng → phân xử (Andy), không vào Gold khi chưa phân xử. **[v1.1-R9] Cỡ:** κ cần **≥ 50 cặp** (V2 xấp xỉ SE(κ) ≈ √(p₀(1−p₀)) / ((1−pₑ)√n), p₀ 0,9, pₑ 0,5: n = 17 → KTC ± 0,29 · n = 50 → ± 0,17; kiểm lại bằng bảng Sim & Wright 2005, *Physical Therapy* 85(3)) → 15 % của đợt kiểm (~7 ảnh / đợt) **không đủ một mình**; từ đợt 1 chèn thêm **5 ảnh lặp ẩn / đợt** (đo nhất quán ngắn hạn, báo riêng). Gold: §5.
- **Không bao giờ tự đổi nhãn.** Công cụ: **CVAT** (QĐ 46 — khoanh vị trí, ghi quyết định, xuất có truy vết).

## 5. Gold cấp ảnh — Thiết kế A, 3 giai đoạn (V1–V4, QĐ 45)
- **Giai đoạn 1 — nhóm dự trữ (code tự động):** quần thể = nhóm `train_fit` **trừ** nhóm `calib` / `exposed`. **Mẫu ngẫu nhiên theo nhóm**, phân tầng **chỉ theo biến biết trước** (lượt × nhãn gốc); **không** dùng điểm, thứ hạng, tầng ưu tiên, đồng thuận model hay kết quả xem để chọn. Seed + danh sách khoá **trước** đợt 0. Ca khó / bất đồng **không** oversample vào Gold — chúng thuộc tập ca biên / challenge.
- **Cỡ (QĐ 46, theo nhóm — V3):** **20–25 % số nhóm lỗi** (V0 manifest v4: 84 nhóm → ~17–21 nhóm; nhóm lỗi không thuộc bộ nhớ good nên tách nhiều không làm mỏng bộ nhớ) + **10–15 % số nhóm good** (405 nhóm → ~40–60 nhóm; giữ đủ bộ nhớ good). **Giới hạn ảnh mỗi nhóm** (đề xuất ≤ 5, rút ngẫu nhiên trong nhóm — V0: có nhóm 79 ảnh). Đơn vị tính cỡ mẫu = **nhóm**; báo cả số nhóm + số ảnh; KTC = **bootstrap theo nhóm**. Mốc 59 / 100 / 300 ảnh (giả định ảnh độc lập) **chỉ để tham khảo**. Phía anomaly chỉ ~20 nhóm → Gold v1 đủ **kiểm sơ bộ**, chưa đủ ước lượng chính xác — ghi giới hạn này.
- **[v1.1-R8] Ước lượng cấp ảnh có trọng số:** nhóm g (N_g ảnh) chọn với xác suất π_g, rút m_g ≤ 5 ảnh ngẫu nhiên trong nhóm → xác suất chọn ảnh π_ig = π_g · m_g / N_g, trọng số 1 / π_ig. `gold_reserve.csv` lưu **cả** π_g, m_g, N_g. **Không** lấy trung bình không trọng số ảnh Gold rồi gọi là tỉ lệ cấp ảnh; báo cả ước lượng cấp **nhóm** (không trọng số ảnh). Số nhóm / ảnh còn lại **sau khi** trừ `calib` + `exposed` báo trước khi khoá tỉ lệ (không tăng tỉ lệ chỉ để có nhiều ảnh).
- **Giai đoạn 2 — Gold nháp:** Andy gán **mù** (không nhãn gốc, điểm, cờ, nháp model) theo rubric **đã khoá**, Good / Anomaly / Uncertain + thẻ khó; **[v1.1-R7] ảnh Anomaly khoanh polygon vết** (Gold vị trí LineVue — chấm SAM 3 / FID-012 sau này; **không** dùng SAM 3 vẽ mask Gold). Gold gán **sau** khi rubric khoá; kết quả trên Gold không quay lại sửa rubric / cấu hình.
- **Giai đoạn 3 — Gold v1:** xem lại **max(15 %, 50 ảnh)** [v1.1-R9 — Gold ~100–130 ảnh → thực tế ~50 ảnh ≈ 40–50 %] sau ≥ 1 ngày, phân xử bất đồng → đóng băng nhãn + sha256 + nhật ký truy cập; đọc qua `gold.read_for_scoring` (ghi sổ mỗi lần đọc); `gold.check_no_gold_in_train` trước mọi lần dựng bộ nhớ / train.
- **Uncertain trong Gold (V4):** không vào số chính nhị phân, **báo số lượng + lý do**, không loại im lặng (Gold là mẫu xác suất — loại không báo làm lệch).
- **Giới hạn ghi trong mọi báo cáo:** "Gold v1 do **một người duyệt** (Andy) xác nhận theo rubric v1.x, có kiểm nhất quán nội-người; chưa đo đồng thuận liên-người". Đề xuất: James / khách gán đối chiếu một mẫu nhỏ (~20–30 ảnh) — câu hỏi vào email PA-023. Gold từ `train_fit` chỉ đại diện quần thể `train_fit` — **không** suy rộng thành tỉ lệ nhãn sai của toàn dữ liệu khách hay `hold`.

## 6. Dừng + số vòng (V9)
- **Báo riêng 3 tỉ lệ**, mỗi tỉ lệ kèm **KTC Wilson / exact** (mẫu ngẫu nhiên: theo thiết kế cụm): **yield nhãn sai** (Move đã xác nhận) · **yield ca biên** (`visually-hard`) · **Uncertain**. Không cộng thành một tỉ lệ "lỗi dữ liệu". So hàng vs ngẫu nhiên **cùng định nghĩa, cùng phạm vi đủ điều kiện** (enrichment).
- **Dừng:** khi **hết ngân sách giờ công** (chốt sau đợt 0) **hoặc** yield hàng ≈ ngẫu nhiên với KTC đủ hẹp (ngưỡng **Andy chốt**; gợi ý enrichment < 1,2 hai đợt liên tiếp). Dừng vì ngân sách = **quyết định vận hành**, không phải kết luận phần còn lại đã sạch; yield thấp mà KTC rộng ≠ hết lỗi. Không dùng tỉ lệ của hàng ưu tiên để ước tỉ lệ nhãn sai toàn dataset.
- **Tối đa 2 vòng quét:** vòng 2 = dựng lại bộ nhớ từ tập đã kiểm, chỉ quét lại tầng 1–2; vòng 3+ cần Andy duyệt riêng. Mỗi vòng = phiên bản nhãn `v5rN`; không coi vòng sau là xác nhận độc lập. Hết 2 vòng chưa đạt → báo rõ phần chưa giải quyết.

## 7. Chỉ số + báo cáo (V8, V9)
**7a. Tiêu chí thành công** (ngưỡng **Andy chốt sau đợt 0** — Claude không tự đặt):
| Mã | Đo | Ý nghĩa |
|---|---|---|
| SC-1 | Enrichment = yield nhãn sai hàng ÷ yield mẫu ngẫu nhiên (KTC) | hàng model có giúp tiết kiệm công không |
| SC-2 | **Tỉ lệ lỗi còn sót** trong ảnh good của tập đã kiểm, ước trên mẫu ngẫu nhiên mù (KTC theo cụm) | bộ nhớ good đã sạch tới đâu — **không** dùng "tỉ lệ good bị chuyển" (chuyển nhiều = tìm được nhiều) |
| SC-3 | Raw agreement + κ nội-người (Gold: xem lại max(15 %, 50 ảnh); đợt kiểm: 15 % + 5 ảnh lặp ẩn / đợt; **≥ 50 cặp** mới báo κ có KTC — v1.1-R9) | rubric / người xem có nhất quán không (κ phụ thuộc tỉ lệ — không dùng một mình) |

**7b. Bốn loại báo cáo — tách tên, không gộp:**
| Báo cáo | Mục đích | Được dùng chọn cấu hình? |
|---|---|---|
| Nhãn khách gốc trên `train_dev` | tái hiện mốc cũ, so lịch sử | **có**, theo quy tắc FID-012 / 013 đã khoá |
| Nhãn audit trên ảnh đã xem | phân tích nhạy cảm với nhãn sai, hiểu lỗi model — **kết quả trên tập đã chọn / xem**, không phải đánh giá độc lập | hỗ trợ trên dev, ghi rõ phạm vi |
| **Gold v1** cấp ảnh | đánh giá theo mẫu xác suất đã khoá | **không** (cấu hình, prompt, ngưỡng, tiền xử lý) |
| `hold` theo nhãn khách | **benchmark khoá theo nhãn khách**, một lần (FID-012 pha V) — không phải ground truth đã xác minh | **không**; không mở lại vì số thấp |
- Model: **AUROC trong lượt** (QĐ 39) + PR-AUC + FPR @ TPR mục tiêu + pointing + FP. Tập ca biên báo riêng: recall theo loại khó, FPR trên biến thể good.
- **Theo từng detector** (sau mỗi đợt): số ảnh đánh dấu · số Move · precision của cờ · **recall ước lượng** (trong lỗi tìm được ở mẫu ngẫu nhiên, model đánh dấu được bao nhiêu) · KTC. Chỉ để hiểu; **không** loại model giữa chừng (§10).
- Bước kiểm: thời gian / ảnh, tỉ lệ Move / `visually-hard` / Uncertain theo tầng + mẫu ngẫu nhiên.
- **Artefact mới, không ghi đè:** nhãn audit đổi bộ nhớ good / cấu hình → mọi kết quả liên quan là artefact mới + hash + danh sách nhóm bị ảnh hưởng.

## 8. Thứ tự
0. Claude soạn rubric v1.0 → Andy sửa; 4 câu hỏi khách dạng câu đóng (+ 2 câu thêm) → email James (PA-023).
1. Khoá: bảng nhóm → vai trò · `exposed.csv` · rút nhóm dự trữ Gold (seed) + kiểm giao nhau · protocol xem · kiểm quyền trong code (§2).
2. **[v1.1] Chấm điểm trước, niêm phong (QĐ 49 b):** khoá cấu hình (checkpoint, tiền xử lý, fold, quy tắc `unavailable`) → S0 mask cáp ảnh còn thiếu (R3) → DINOv2 OOF + AnomalyCLIP → `scores_sealed/` + sha256 + thời điểm + commit. GPU chạy **song song** lúc Andy xem đợt 0; **không mở, không tạo hàng** tới khi bước 3 xong.
3. Đợt 0 ngẫu nhiên mù + phép thử nhãn gốc → khoá rubric v1.1, chốt ngân sách, cách hiển thị hàng nghi, ngưỡng §12 → mở điểm → 2 hàng, tầng ưu tiên.
4. Đợt 1… (theo ngân sách) + P0b chung phiên (chọn độc lập).
5. Dựng lại bộ nhớ good từ tập đã kiểm (không chứa nhóm `gold` / `calib`) → PatchCore / Qwen-C2 → vòng 2 (tầng 1–2).
6. Gán Gold mù (rubric đã khoá) → xem lại → phân xử → đóng băng Gold v1.
7. Báo cáo 4 loại (§7b) + chấm lại FID-012 P1 (quy tắc 3) / FID-013.

## 9. Rủi ro + cách giảm
| Rủi ro | Cách giảm |
|---|---|
| Model đánh dấu được lợi khi chấm trên nhãn nó gợi ý (queue-selection) | 4 loại báo cáo tách tên; Gold độc lập; mẫu ngẫu nhiên có xác suất |
| Gold chọn theo điểm model | Thiết kế A — chỉ biến biết trước (QĐ 45) |
| Gold rò gián tiếp (ngưỡng, ảnh đã lộ, ví dụ rubric, xem số rồi chỉnh) | `calib` / `exposed` loại trước khi rút; ví dụ rubric ngoài Gold; chọn cấu hình chỉ trên `train_dev`; nhật ký đọc Gold |
| Neo theo nhãn gốc (incorporation) | Gold + mẫu ngẫu nhiên mù nhãn gốc; hàng nghi theo phép thử đợt 0 |
| Thiên lệch thứ tự / xác nhận | xáo trộn trong đợt; không hiện điểm / cờ / tầng / nháp |
| Kiểm chứng vị trí thiên lệch | P0b chọn độc lập hàng |
| Rò theo nhóm | bảng nhóm → vai trò; OOF theo nhóm; Gold theo nhóm, ngoài bộ nhớ; kiểm quyền trong code |
| Cỡ Gold ảo (nhiều ảnh, ít nhóm) | tính theo nhóm, giới hạn ảnh / nhóm, KTC theo cụm |
| Vòng lặp người–model hội tụ thiên kiến | tối đa 2 vòng; log mỗi vòng |
| Trôi định nghĩa (khách đổi tiêu chuẩn) | rubric có phiên bản, ghi vào mỗi quyết định; sửa → gán lại Gold |
| Lỗi tinh vi bị coi là sai nhãn / bị chuyển thành Good | Keep + `visually-hard`; Uncertain giữ nhãn gốc; **lý do bắt buộc khi Move → Good** |
| Mệt mỏi người xem | đợt 50; theo dõi Move / Uncertain theo vị trí trong đợt; trần Uncertain |
| Chỉ 1 người xem | tự xem lại (κ nội-người ≥ 50 cặp — R9) + ảnh lặp ẩn; ghi giới hạn mọi báo cáo; đối chiếu James / khách |
| Nhãn gốc lộ qua tên tệp / thư mục (R6) | mã ảnh trung tính trong CVAT; bảng ánh xạ ngoài CVAT; thử 1 task trước |
| Ảnh đã lộ lọt vào đợt 0 / Gold (R2) | `exposed` trừ khỏi cả đợt 0 + Gold; ghi là cận dưới |
| Ảnh thiếu mask cáp → không có điểm (R3) | S0 cho ảnh còn thiếu trước khi chấm; S0 lỗi → tầng 3 |
| Giờ công Andy | tầng ưu tiên; ngân sách từ đợt 0; gộp P0b |

## 10. Không làm
Sửa / di chuyển tệp trong `good/` `anomaly/` · quét / xem / sửa `hold`, `inspection_14` · tự đổi nhãn · hiện điểm / cờ / tầng / nháp model cho người xem · chọn Gold theo điểm model · dùng Gold để train / dựng bộ nhớ / chọn cấu hình / sửa rubric · đổi pipeline FID-012 / quy tắc FID-013 · dùng FID-014 để chọn model thắng hay loại model giữa chừng · thêm biến thể detector ngoài cấu hình đã có · tăng q sau khi thấy yield · quá 2 vòng quét không có Andy duyệt.

## 11. Yêu cầu SRS
**DQ-001 → SRS §5b D-11** (QĐ 46 — quyết định chủ dự án, không phải slide James; câu chữ theo GPT CONS-030 §2f GT11, truy nguồn `source/20261018_andy_kiem_nhan_gold_ca_bien.md` §1–§9 + `source/20261018_andy_gold_quy_trinh.md`):
1. Nhãn gốc của khách SHALL được bảo toàn; mọi quyết định audit lưu riêng, có phiên bản, truy vết được.
2. Trên phần dữ liệu được phép kiểm, hệ thống SHALL dùng đầu ra từ ≥ 2 phương pháp phát hiện **khác cơ chế** để **hỗ trợ ưu tiên** ảnh cần người xem; đầu ra model SHALL NOT tự đổi nhãn. (Không hàm ý mọi ảnh đều được người xem, không hàm ý sai số model độc lập thống kê.)
3. Người duyệt SHALL quyết Keep / Move / Uncertain theo rubric có phiên bản; lưu nhãn gốc, quyết định, lý do, người duyệt, thời điểm, phiên bản dữ liệu.
4. Hệ thống SHALL phân biệt mẫu ngẫu nhiên xác suất, mẫu ưu tiên theo model và tập ca biên; lưu cơ chế chọn mẫu.
5. Gold cấp ảnh SHALL lấy theo thiết kế xác suất đã khoá, tách khỏi bộ nhớ, train và bước chọn cấu hình.
6. Hệ thống SHALL bảo vệ các tập đánh giá bị khoá theo vai trò dữ liệu và dừng khi có truy cập không được phép.
7. Tập ca biên SHALL lưu riêng, không gộp với mẫu xác suất khi ước tỉ lệ nhãn sai.

## 12. Câu hỏi — đã chốt (QĐ 46) + ngưỡng chốt sau đợt 0
| # | Câu | Chốt |
|---|---|---|
| 1 | q | **10 %** mỗi model, khoá trước đợt, không tăng theo kết quả |
| 2 | Đợt / ngân sách | **50 ảnh**; ngân sách giờ công chốt sau đợt 0 |
| 3 | Gold | **20–25 % nhóm lỗi + 10–15 % nhóm good** `train_fit`, Thiết kế A, giới hạn ảnh / nhóm |
| 4 | Công cụ | **CVAT** |
| 5 | DQ-001 | **vào SRS §5b D-11** (bản sửa §11) |
| 6 | Rubric | **Claude soạn nháp**, Andy chốt |
| 7 | Vùng biên (v1.1, QĐ 49 a) | chưa có tiêu chuẩn khách → **Uncertain U2 + thẻ**; trần 25 % = cờ, báo theo mã |
| 8 | Thời điểm chấm (v1.1, QĐ 49 b) | **trước đợt 0, niêm phong**, mở sau khi rubric v1.1 khoá |
**Còn chốt sau đợt 0 (Andy):** cách hiển thị nhãn gốc ở hàng nghi · ngân sách giờ công · trần Uncertain (đề xuất 25 %) · ảnh tối đa / nhóm Gold (đề xuất 5) · ngưỡng SC-1 / SC-2 / SC-3 và dừng.

## 13. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-18 | **APPROVED** (QĐ 51, Andy #901): v1.2-a old_video + old_defect vào `exposed` · v1.2-b nhóm lẫn nhãn ở `calib` giữ nguyên + cờ FID-012 · v1.2-c LOGO thay K = 5 + rút Gold có hệ thống (π đều). V0 `roles --dry` sau sửa: exposed 427 ảnh / 282 nhóm; Gold 12 nhóm anomaly / 54 ảnh + 20 nhóm good / 26 ảnh = **80 ảnh**, toàn new_inspection; π = 0: 0 |
| v1.1 | 2026-10-18 | **APPROVED** (Andy #894, QĐ 50) — sửa đổi theo CONS-032 v0.4 §2e (QĐ 49, Andy #890 "đồng ý hết … ra bản cuối tôi duyệt"): R1 Gold Hydro không thay Gold LineVue (chia vai trò = kế hoạch sau CT-032, Andy #891 — CA-029) · R2 `exposed` trừ khỏi đợt 0 + manifest đủ cột + cận dưới · R3 S0 mask cáp cho 697 ảnh anomaly `train_fit` còn thiếu · R4 fold chỉ theo nhóm · R5 vùng biên Uncertain U2 + thẻ, trần 25 % = cờ, mã U1–U5 · R6 CVAT mã ảnh trung tính (tên tệp lộ nhãn) · R7 polygon trong Gold · R8 trọng số 2 giai đoạn π_g · m_g / N_g · R9 κ ≥ 50 cặp (Gold xem lại max(15 %, 50), 5 ảnh lặp ẩn / đợt) · §8 chấm điểm trước đợt 0 niêm phong · đợt 0 phân tầng nhãn gốc + lượt ngầm, không đo trong-người · chấm lại = phiên bản điểm mới · §9 thêm 3 rủi ro · §12 thêm 3 câu |
| v1.0 | 2026-10-18 | **APPROVED** — Andy #829 "duyệt FID-014 v0.3 lên APPROV"; nội dung không đổi so với v0.3 |
| v0.3 | 2026-10-18 | QĐ 46 (Andy #826 "ok chốt" — tất cả theo đề xuất Claude) + QĐ 45 (#818); 12 sửa V1–V12 từ CONS-030 v0.8 §2g (Pilot r2 · GPT r3 · Grok r2): §0 mục tiêu + "máy chọn, người quyết" + `hold` = benchmark nhãn khách; §1 nhóm dự trữ / Gold nháp / Gold v1, ≈ Silver, tách Gold mask Hydro; §2 vai trò `calib`, `exposed.csv`, rút Gold + kiểm giao nhau, rubric v1.0 → đợt 0 → khoá v1.1, phép thử hiện / ẩn nhãn gốc, kiểm quyền + nhật ký trong code; §3 "khác cơ chế", artefact, AnomalyCLIP không OOF, `priority_rank`, q khoá, kích thước hợp; §4 lý do bắt buộc Move → Good, trần Uncertain, mệt mỏi, `model-hard` không làm tập so model; §5 Thiết kế A 3 giai đoạn, cỡ theo nhóm (20–25 % nhóm lỗi / 10–15 % nhóm good, ≤ 5 ảnh / nhóm đề xuất, bootstrap cụm), Uncertain báo số, giới hạn 1 người duyệt; §6 3 tỉ lệ + KTC, dừng ngân sách ≠ sạch; §7 SC-1–3, bảng 4 loại báo cáo, báo theo detector, artefact mới; §8 bước 0 rubric; §9–§10 bổ sung; §11 DQ-001 viết lại → SRS D-11; §12 6 câu đã chốt |
| v0.2 | 2026-10-18 | QĐ 43 (Andy #802 "duyệt" S1–S15 + mù nhãn gốc; #803 Gold nguồn "b"): 3 sản phẩm tách rõ; §2 chuẩn bị khoá (bảng nhóm → vai trò, Gold nguồn b + seed, rubric khách, đợt 0 ngẫu nhiên mù); OOF theo nhóm, chuẩn hoá theo lượt có điều kiện, 2 hàng + tầng ưu tiên; xáo trộn, mẫu mù 15 %, mù nhãn gốc cho Gold / ngẫu nhiên, Uncertain có lý do, 3 loại khó, P0b độc lập hàng, tự xem lại 15 %; Gold mẫu xác suất theo nhóm; dừng theo yield + KTC + ngân sách, tối đa 2 vòng; 2 estimand; thứ tự 7 bước; rủi ro GPT T15; câu hỏi còn 6 |
| v0.1 | 2026-10-18 | Bản đầu — Andy #793 "viết fid chưa?" (sau khi đọc RPT-017 v0.1); từ trao đổi #772–#791 |
