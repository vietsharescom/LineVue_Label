# LineVue_Label (LVL) — Bối cảnh dự án cho người / AI tư vấn
Phiên bản: **v1.2** | Số liệu cập nhật tới: **2026-10-26** | Chủ dự án: Andy Phan (Maple Leaf Group) | Soạn: Claude
> **Cách dùng (Andy):** phiên tư vấn mới với một AI → dán **toàn bộ tệp này một lần**, rồi dán **phiếu hỏi** (`LVL-CONS-NNN_…_REQUEST.md` mục 1, hoặc một FID / README cần phản biện). Các lần sau trong cùng phiên chỉ dán phần mới. Tệp này dùng lại cho mọi AI; cập nhật khi số liệu / quyết định lớn đổi (tăng phiên bản, ghi ngày).
> **Tệp này là TÓM TẮT** để người ngoài hiểu nhanh — nguồn hiệu lực: SRS · FID-018 (Stage 0) · FID-019 (sau ô 5) · `pipeline_map` (tiến độ). Lệch nhau → theo nguồn hiệu lực.
> **Gửi người tư vấn:** bạn không đọc được kho mã. Mọi thông tin cần ở dưới; mã EXP / QĐ / FID để chúng tôi truy lại, bạn không cần mở. Mức chắc chắn: **V0** = đã đo trên dữ liệu thật · **V1** = suy từ số đã đo · **V3** = ước lượng.

## 1. Dự án là gì
Công cụ **gán nhãn ảnh lỗi có AI hỗ trợ** cho khách công nghiệp. Mỗi khách một dự án, **dữ liệu không gộp**. Mỗi vết lỗi cần **box + mask + OBB + tên lớp**; **người duyệt cuối** trong CVAT. Khách đầu tiên: **LineVue** — ảnh kiểm tra **cáp điện trên không** (lão hoá ngoài trời).
**Mục tiêu sản phẩm:** tiết kiệm **công người gán nhãn** (QĐ 117) — không phải tối đa F1 của một model.

## 2. Đề bài (3 slide của trưởng dự án James — gợi ý hướng, hiệu suất chưa ai biết)
- **Slide 1 — Cold start** (một lần / lớp / dự án): ① định nghĩa lớp (*type, anchors, prompts*) → ② người vẽ **gold set nhỏ, không bao giờ train** → ③ VLM tìm vết (*boxes or points; Qwen local; GPT only if data is public*) → ④ SAM 3 box → mask → OBB → ⑤ **Good enough?** chấm nháp trên gold → YES: Stage 1 người sửa nháp · NO: người gán từ đầu.
- **Slide 2 — Vòng gán nhãn 2 stage:** Stage 1 (lô ảnh → VLM → SAM 3 → người sửa CVAT → *"đủ nhãn để train? e.g. [ ] images"*) → Stage 2 (*train model v1 trên mọi nhãn đã duyệt* → model nháp **box + mask** → người sửa → *"retrain due? N new labels"* → **"kept if better on the gold set"**).
- **Slide 3 — Phase 1:** (1) thử GPT ~50 ảnh LineVue, kiểm bằng mắt · (2) đánh giá VLM mở họ Qwen chạy tại chỗ, đo hiệu năng, **so box với model độc quyền** · (3) **pipeline một người dùng** + vòng gán nhãn lõi + hạ tầng.
- Slide **không** ghi ngưỡng "good enough", số ảnh "[ ]", N retrain.
- **Deploy (QĐ 73):** **Phase 1A** = pipeline Stage 1 → Stage 2 chạy được cho ≥ 1 lớp, có sổ / cổng / người quyết / không ghi đè · **Phase 1B** = 1A + bằng chứng sửa nháp **nhanh hơn** vẽ tay, chất lượng không kém · **test bàn giao** (QĐ 65): ~50 ảnh chọn mù từ phần khoá, chạy một lần.

## 3. Ràng buộc
- **Một người** (chủ dự án, không phải chuyên gia cáp) vừa gán vừa duyệt.
- Máy: Windows 11 + **RTX 2060 6 GB**. Đo (V0): RF-DETR Small train 15 epoch ~6–13 phút (45 ảnh, VRAM 4,6 GB) · Qwen3-VL-4B NF4 ~3 s / ảnh (3,6 GB) · SAM 3 ~0,4 s / ảnh.
- GPT (API) chỉ được dùng vì LineVue cho phép gửi ảnh ra ngoài; khách khác có thể không → nhánh tại chỗ phải tự đứng được. Ngân sách GPT nhỏ (~5 USD / thí nghiệm).
- Quy tắc đo: gold không train / không làm ảnh mẫu · cấu hình **khoá trước** khi chấm · không dò tham số trên thước · tập `test` mở một lần / bản phát hành.

## 4. Dữ liệu LineVue (V0)
- **2.230 ảnh** sạch (1920 × 1080; gốc 2.241, bỏ 11 trùng), từ **18 nguồn video / thư mục**.
- Thư mục khách `anomaly` / `good` **không đáng tin** (cắt theo thời gian video): trên ảnh người đã xét, thư mục "good" **113 / 128 có vết**. → chỉ dùng để phân tầng, **không** làm đáp án.

| Vai trò (phép chia v4, theo video / nhóm) | Ảnh | Video | Ghi chú |
|---|---|---|---|
| train_fit | 1.283 | 17 | **1.223 ảnh chưa ai vẽ** |
| train_dev | 296 | 14 | đã bị model chạy nhiều; gồm gold_dev 50 (thước dev cũ, lạc quan) |
| hold | 424 | 15 | gồm 24 ảnh GT3; **chỉ 1 video (4 ảnh) chưa dùng** ở train / VALID / GT3 |
| test (khoá) | 226 | **1** (`inspection_14`) | 83 đơn vị vật lý = **8 đơn vị thư mục `anomaly` (120 ảnh) + 75 `good` (106 ảnh)**; cho bàn giao + gold. `handover50_v1` (khoá 19/10) đã chiếm **cả 8 anomaly** → **QĐ 149: supersede bằng `handover50_v2`**, chia **theo khối** (gộp cluster liền kề < 120 khung → 35 khối, 8 khối anomaly chia 4 / 4); dry-run: bàn giao 16 khối / 50 ảnh · I-gold 15 khối / 30 ảnh (V0 26/10) |

**Nhãn người (200 ảnh đã xét, ontology v1.5):**

| Tập | Vai trò | Ảnh / vết |
|---|---|---|
| **VALID_SELECTION v1** (khoá) | **chọn mọi cấu hình** (vòng 2) | 15 ảnh · 3 video · 172 vết (crushed 64 · mold 60 · long_scratch 37 · deposit 10 · discoloration 1) |
| train vòng 2 | train RF-DETR · ảnh mẫu | 45 ảnh · 10 video (vẽ hết mọi lớp) |
| 53 ảnh cũ | chờ rà (CVAT task 44) | vẽ trước khi có lớp mold → chưa dùng |
| **GT3 v1.3** | thước **chẩn đoán**, chấm cấu hình khoá một lần | 24 ảnh · 254 vết; chung video với ảnh mẫu 12 / 13 → lạc quan |
| ảnh mẫu (anchors) | gọi tên | 112 ảnh · 679 box |
| I-gold (thay "D5" cũ) | gold `decision` cho Stage 2 + gold_final, vẽ mù nhiều lớp + `unsure` | chưa vẽ; ≥ 15 khối / ≥ 30 ảnh từ `test`, không chung khối với bàn giao (QĐ 149) |

## 5. Lớp lỗi + cách vẽ
**Ontology v1.5:** `crushed` · `long_scratch` · `deposit` · `mold` · `discoloration` · `welded_strand` · `other`; **`shadow` = không phải lỗi** (bóng cây / dây rất nhiều). Box vẽ theo **DEC-001: box mảnh bám sợi** (cạnh ngắn trung vị 13–19 px) → IoU chặt cho số rất thấp. Chưa có xác nhận lớp từ James / khách.

## 6. Pipeline
**6.1 Quy trình tốt nhất hiện có (`PROVISIONAL`, chưa deploy):**
```
ảnh → Qwen (box cáp) → SAM 3 (mask cáp)          : CHỈ tách dải cáp (V0: 0 / 172 + 0 / 254 vết ngoài khung)
    → RF-DETR Small, ô 512 px độ phân giải gốc dọc dải, top 10 box / ảnh   : TÌM VẾT
    → SAM 3 (chế độ M0) từ box → mask → OBB
    → DINOv2 + logistic trên ảnh mẫu → TOP-3 tên gợi ý
    → CVAT: người sửa / thêm vết sót / chọn tên
    → nhãn đã duyệt → train lại RF-DETR → giữ nếu tốt hơn trên gold
```
**6.2 Đã thử và loại (V0):** GPT làm nguồn chính (trần ~2 box / ảnh; chia 4 đoạn R tăng nhưng FP × 4) · bản đồ bất thường PatchCore / AnomalyCLIP (không thấy mold / deposit; kho "bình thường" sạch không cứu) · Qwen tự tìm vùng (F1 ≤ 0,24) · Qwen kiểm lần hai (làm giảm F1) · Qwen / GPT gọi tên bằng chữ (tên tự do không khớp lớp) · RF-DETR train cả ảnh 512 px (vết 13 px còn ~3,5 px) · RF-DETR nhiều lớp tự gọi tên (dồn về 1 lớp).

## 7. Kết quả chính (V0; số chính định vị = **ghép tâm 1–1**, K = 10 nháp / ảnh)

| Thí nghiệm | Tập | Kết quả |
|---|---|---|
| EXP-040 / 041 — chạy thông ô 1–10 với Qwen + SAM 3 | dev | F1 0,01–0,24; người sửa nháp **chậm hơn** vẽ tay → Phase 1B không đạt |
| **EXP-053** — Stage 0 trọn vòng, nguồn GPT + bản đồ | GT3 | nguồn tốt nhất N3: R 0,23, P (1–1) 0,56 · **mold 1 / 82** · tên ảnh mẫu trên box người: top-1 0,48 / **top-3 0,80** · đúng chỗ + đúng tên trên box máy **5–8 %** · **nút thắt = tìm vết (77 % vết mất ở bước tìm)** |
| **EXP-056** — RF-DETR 2 × 2 {1 / 6 lớp} × {cả ảnh / ô dải cáp}, 45 ảnh train (bản thử) | VALID | cả ảnh R 0,08 → **ô dải cáp R 0,52 · P 0,60 · F1 0,56** (6 lớp; 1 lớp R 0,49) · mold 0,57 · vết ≤ 13 px 0,53 · bỏ box rộng cả dải: R 0,44 |
| EXP-054 — GPT chia đoạn; mốc N3; Qwen kiểm | VALID | GPT 4 đoạn R 0,24 → 0,38 nhưng FP 0,8 → 3,3 / ảnh (không đạt) · **N3 trên VALID R 0,29** · **RF-DETR vs N3: ΔR +0,23, 3 / 3 video → thắng** · Qwen kiểm làm F1 0,56 → 0,36–0,43 (dừng) |
| EXP-055 — kho "bình thường" sạch | VALID | không đổi mold; lợi nhỏ (bóng báo nhầm 7 → 3–4) → giữ cho khách chưa có nhãn |

**Giới hạn đọc kèm:** RF-DETR mới là bản thử 45 ảnh · checkpoint chọn trên VALID · VALID 3 video · train / VALID / GT3 cùng tuyến cáp · **chưa đo công người** · mask / OBB chưa có thước.

## 8. Thước đo + luật đã khoá
- **Ba mức thước:** VALID_SELECTION (chọn cấu hình) · GT3 (chẩn đoán, chấm cấu hình khoá một lần) · holdout / gold_final (xác nhận).
- **Luật 2b (thắng / thua):** ΔR@10 ≥ +0,05 · cùng chiều ≥ 2 / 3 video · P ≥ 0,5 · FP / ảnh ≤ 1,5 × mốc → `PROVISIONAL_WINNER`; thiếu → `INCONCLUSIVE`. Chưa đo công người → `PRODUCTIVITY_NOT_VERIFIED`.
- Mục tiêu nghiên cứu (không phải cổng): R@10 ≥ 0,55 · F1@10 ≥ 0,60.
- **Ô 5 (good enough):** quyết theo gộp; nguồn đi tiếp nếu P và R không thua rõ (KTC 95 % của hiệu ghép cặp); `PILOT_WITH_DRAFTS` / `PILOT_MANUAL` / `TECH_INCONCLUSIVE`, rồi **lô M0 30 ảnh đo công người** → `STAGE1_WITH_DRAFTS` / `FROM_SCRATCH` / `INCONCLUSIVE`.
- **Stage 2 giữ model (FID-007 + FID-019 v1.0):** Δ box F1 @ IoU 0,3 **có xét lớp** (lớp = top-1 classifier ảnh mẫu khoá chung cho mốc và ứng viên), ghép cặp, KTC bootstrap theo **khối**, phủ quyết theo lớp ≥ 5 nhóm · `min_gain` 0 · `gold_decision_max_reads` 3 (một lần đọc = một quyết định ứng viên đã đăng ký; hết lượt → giữ model hiện hành, ứng viên shadow) · trạng thái tách: model / từng lớp / pipeline · báo "single-video · algorithmic clusters · decision confidence thấp".
- Lớp < 10 vết trên tập chấm → `NOT_EVALUABLE`.

## 9. Quyết định lớn còn hiệu lực (không cần bàn lại trừ khi thấy sai rõ)
Ghép tâm 1–1 là số chính (box mảnh) · mold giữ là lỗi · câu "chỉ xét cáp" bắt buộc mọi prompt · tên GPT / RF-DETR chỉ là ứng viên, tên = Class Card + ảnh mẫu · kho bản đồ không giao video VALID · VALID chỉ ảnh vẽ hết mọi lớp, tách theo video · không đổi split / cổng sau khi xem kết quả.

## 10. Đang làm + lộ trình tới deploy
| Bước | Việc | Thí nghiệm | Trạng thái |
|---|---|---|---|
| D1 | RF-DETR chính thức (~90 ảnh sau task 44; luật lọc + checkpoint cuối ghi trước) | EXP-056 | chờ người rà 53 ảnh |
| D2 | chọn cách gợi ý tên (kiểm chéo theo video) | EXP-052 v0.3 | kế hoạch |
| D3 | trọn chuỗi box → mask → OBB → tên → CVAT; micro-pilot 6 ảnh | EXP-057 | kế hoạch |
| D4 | lô M0 30 ảnh đo công người (Phase 1B) | EXP-058 | kế hoạch |
| D6 | gold `decision` vẽ mù (I-gold từ `inspection_14`, chia theo khối — QĐ 149) | — | làm tiếp |
| D9 | tích hợp pipeline (adapter train, nguồn nháp gọi model thật, sổ ứng viên, rollback, giám sát) | FID-019 **v1.0 APPROVED** | làm tiếp |
| D5 | vòng Stage 1 → Stage 2 (Phase 1A) | EXP-059 | kế hoạch |
| D8 | Qwen tại chỗ: benchmark + so box với GPT | EXP-061 | kế hoạch |
| D7 | test bàn giao ~50 ảnh | EXP-060 | cuối cùng |

**Rủi ro chính:** VALID nhỏ / ít video · hết video độc lập (cần khách cấp thêm) · người tin máy quá mức (automation bias) · định nghĩa mold / deposit chưa được khách xác nhận.

## 11. Cách trả lời mong muốn
- Trả lời theo **số câu** của phiếu; mỗi ý một dòng, ghi **P0** (chặn) / **P1** (nên) / **P2** (tuỳ chọn) + **cách kiểm** (đo gì, trên tập nào).
- Phân biệt rõ **số đã đo** và **giả thuyết**; không đề xuất đổi luật / thước sau khi đã xem kết quả mà không nêu cách chống thiên lệch.
- Không đưa số của dataset khác (vd Hydro) làm kỳ vọng cho LineVue.

## Thuật ngữ
**R@10 / P / F1@10** recall / precision / F1 khi lấy tối đa 10 nháp mỗi ảnh · **ghép tâm 1–1** một nháp ghép tối đa một vết khi tâm box này nằm trong box kia · **N1 / N2 / N3** nguồn GPT / bản đồ / gộp · **R0 / R1** RF-DETR 1 lớp / 6 lớp · **ô dải cáp** ô vuông 512 px độ phân giải gốc dọc theo cáp · **M0** chế độ cắt ảnh đưa vào SAM 3 · **ảnh mẫu (anchors)** box người vẽ có lớp, dùng gọi tên · **micro-pilot / M0** đo thời gian người: sửa nháp vs vẽ tay.

## Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-26 | Sau CONS-046 + QĐ 149 / 150: `handover50_v2` chia theo khối · I-gold ≥ 15 khối / ≥ 30 ảnh · §8 luật ô 16 LineVue (bootstrap khối, `min_gain` 0, `max_reads` 3, classifier khoá chung, ba trạng thái) · §10 D6 / D9 (FID-019 v1.0 APPROVED) |
| v1.1 | 2026-10-26 | §4 `test` = 8 đơn vị anomaly + 75 good, `handover50_v1` đã khoá chiếm cả 8 anomaly (V0, CA-065) · "D5" → I-gold · §10 D6 / D9 (Andy #1904, cho CONS-046) |
| v1.0 | 2026-10-26 | Bản đầu (Andy #1886): bối cảnh dùng lại cho mọi AI tư vấn — số tới 26/10 (EXP-053–056, CONS-045) |
