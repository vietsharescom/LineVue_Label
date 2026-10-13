# LVL-FID-006 — Stage 1: lô ảnh → nháp VLM + SAM 3 → người sửa trong CVAT → "đủ nhãn để train?" (slide 2 trên, ô 7–11)
ID: LVL-FID-006 | Version: v1.2 | Status: APPROVED | Date: 2026-10-12
Truy vết: SRS-ST1-001…007 (SL2-1 *"STAGE 1 · No pre-label model yet: VLM + SAM 3 draft (or people label from scratch, if cold start failed)"*, SL2-1a *"Next batch — Of client images"*, SL2-1b, SL2-1c, SL2-1d *"People verify — Fix drafts in CVAT; labels saved"*, SL2-1e *"Enough labels to train? e.g. [ ] images"*) · SRS-CS-009 / 010 (ô 6.1 / 6.2) · OPN-02 (số ảnh "đủ") · CT-009 · quyết định 29 (Andy #127: tự động trước người) · FID-009 §3.1 (lô mới qua ô 0, bước A) · Andy #301 (lô mới → ô 0 → ô 7) · Andy #302 (2 bước thử) + 6 điều chỉnh · **LVL-CONS-021 (Pilot · Grok · GPT) — Andy #308 chọn Q5 = task chung + checklist lớp, Q7 = (b) · GPT vòng 2: 4 P0 + 2 điều chỉnh (v1.2)**
Owner: Andy Phan | Author: Claude | Làm ở: (dự kiến) `src/lvl/stage1.py` + CVAT tại chỗ (một người dùng) — mọi đọc / ghi qua `ProjectStore` (FID-002) | Phụ thuộc: **PA-015 (chưa duyệt)**, FID-001 / 004 (model ô 3 / 4), FID-002 (trạng thái lớp), FID-005 (quyết định ô 5), FID-009 (chia lô mới)

> **v1.2 APPROVED (Andy #310 "tôi approve hết")** — kèm PA-015 duyệt + cho phép cài CVAT. Chưa code, chưa chạy GPU; bước thử chờ **E6**. (v1.0 APPROVED #303 vẫn hiệu lực tới khi duyệt). Chưa code, chưa chạy GPU. Trước khi code / chạy vẫn cần: **PA-015** và **cho phép cài CVAT** — hai cổng riêng (AIMS §8 L4); bước thử chờ E6.

## 1. Mục tiêu
Cho mỗi **lớp đã qua cold start**, biến **từng lô ảnh mới** của khách thành **nhãn đã duyệt**:
- lớp **YES** ở ô 5 (ô 6.1): VLM (ô 8) + SAM 3 (ô 9) làm **nháp** → **người sửa nháp trong CVAT** (ô 10) → lưu nhãn;
- lớp **NO** (ô 6.2): **người gán từ đầu** trong CVAT, không có nháp (SRS-ST1-007);
- sau mỗi lô, người quyết **"đủ nhãn để train?"** (ô 11) → chưa đủ: lô tiếp · đủ: sang Stage 2 (FID-007).

**Câu hỏi đo chính (CONS-021 Q9, cả 3 nguồn):** với **chất lượng nhãn cuối tương đương**, **sửa nháp có nhanh hơn gán từ đầu không — theo từng lớp**. FID này **không giả định** "có nháp thì luôn tốt hơn": số đo hiện tại (nháp F1 ~30, box thừa ≈ 2,7 × box đúng, Recall lỗi dài / mảnh 0–5 %) chưa chứng minh điều đó.

## 2. Phạm vi
**Làm:**
- Nhận lô: ảnh mới **qua ô 0, bước A** (FID-009 §3.1) — chỉ **phần TRAIN** vào ô 7; ảnh cũ không đổi tập; **gold / TEST không bao giờ vào Stage 1**.
- Tạo nháp cho lớp dùng nháp bằng **đúng model + cấu hình đã chọn ở ô 3 / 4** (FID-001 / 004), không chọn lại trên lô.
- CVAT: nhập nháp, người sửa / gán, xuất → **kho nhãn đã duyệt** (tách hẳn gold).
- **Đo** thời gian + thao tác + chất lượng nhãn cuối (§3.4), **quyết theo lớp** (§3.4 ma trận).
- Ghi quyết định ô 11 (ENOUGH_LABELS, FID-002) kèm số ảnh / đơn vị đã duyệt theo lớp.

**Không làm:** train model (FID-007) · ngưỡng "đủ" cố định (OPN-02 chờ James) · chọn model mới (ô 3 / 4, FID-010) · nhiều người dùng (Phase 1 một người, SL3-3).

## 3. Cách làm
### 3.1 Cổng vào + chặn rò (bắt buộc)
- Lớp phải có quyết định ô 5 của người (FID-005 `decide.record`): **YES → nháp**, **NO → gán từ đầu**. Chưa có quyết định → không tạo nháp. Thêm: lớp YES mà ma trận §3.4 cho kết quả **"tăng thời gian"** → Stage 1 lớp đó **gán từ đầu** (Andy quyết, ghi sổ).
- **Kiểm tự động trước mỗi lô** (CONS-021 Q4, GPT + Grok): (1) mọi khung có vai trò TRAIN trong phép chia hiện hành; (2) không `unit_id` nào ở hai vai trò; (3) không ảnh gold / TEST (hash nội dung chuẩn hoá; perceptual hash chỉ **cảnh báo**, không thay đơn vị); (4) lưu hash manifest + phiên bản pipeline + thời điểm tạo lô. Sai → dừng lô.
- **Quy tắc người** (Grok Q4): khi sửa Stage 1 không mở ảnh gold / TEST; mọi đổi prompt ghi sổ phiên bản, chỉ thử trên dev (FID-001), không chấm lại gold ngay sau khi đổi.

### 3.2 Nháp (ô 8–9)
- VLM hỏi **đủ mọi lớp dùng nháp** trên mỗi khung (không chỉ lớp có trên khung), cùng câu hỏi / thang toạ độ / model đã chốt ở ô 3.
- SAM 3 nhận box (hoặc điểm) → mask → OBB (FID-004). Luật chọn mask cho điểm theo EXP-003 lượt 2; nếu kém → sửa FID-004 trước.
- Mỗi nháp ghi: model, revision, prompt version, `config_hash`, `definition_version`, phiên bản SAM / pipeline.

### 3.3 Người sửa (ô 10) + tự động trước người (quyết định 29)
- **Một task CVAT theo ảnh, chứa mọi lớp** (CONS-021 Q5 theo GPT, Andy #308), kèm **checklist hoàn tất theo lớp**: mỗi lớp YES / NO phải được đánh dấu; tách `no_object_confirmed` khỏi `not_reviewed` — `no_object_confirmed` **chỉ khi người đã kiểm**, không suy ra từ việc không có nháp; **không cho đóng lô** khi còn lớp chưa xác nhận. **Checklist + chặn đóng lô do LVL quản lý** (`stage1.py` / `ProjectStore`), **không giả định CVAT có sẵn** — CVAT chỉ là môi trường gán (GPT r2 P0-4). Pilot cố ý chọn ảnh lẫn lớp YES / NO; nếu thấy bỏ sót lớp NO nhiều hơn → chuyển sang task theo lớp (ghi sổ).
- **Hiển thị nháp — phương án (b) (Andy #308):** nháp **hiện** dạng SUGGEST; người **xác nhận từng đối tượng** (không có "Accept all"); **cài sẵn một tỉ lệ nhỏ nháp sai** để đo automation bias — đối tượng cài sai **đánh dấu `injected_error`** trong manifest (người sửa không thấy dấu) và **báo cáo tách**: `natural_draft` (chỉ nhóm này dùng so hiệu quả nhánh B) · `injected_error_audit` (chỉ đo phát hiện / chấp nhận nháp sai) (GPT r2 P0-1); **MAIN** (nhận nhanh) chỉ bật **theo lớp** khi đã có bằng chứng thời gian + chất lượng. Cờ bất đồng (Qwen vs SAM 3, box quá lớn, mask phủ phần lớn ảnh) chỉ dùng **xếp hàng ưu tiên**, không tự kết luận sai.
- **Hợp đồng định dạng** (CONS-021 Q6 + GPT r2 §2.1): **CVAT for images 1.1** = bản backup / khứ hồi annotation; **COCO 1.0** = bản xuất cho train, **chỉ các trường + kiểu đã xác minh** với pipeline train (không mặc định giữ được OBB / điểm / metadata LVL); **manifest LVL = nguồn chuẩn** cho `project_id`, `unit_id`, **`annotation_id` ổn định**, nguồn nhãn, phiên bản model / prompt, split, trạng thái review. **ID nội bộ CVAT không phải ID nghiệp vụ**: liên kết sau nhập / xuất bằng `annotation_id` + hình học; CVAT đổi ID → bảng ánh xạ rõ, không ghép ngầm (GPT r2 P0-3). Thuộc tính bắt buộc: `annotation_source` (`draft_accepted / draft_edited / human_new`), `model_name / version`, `prompt_version`, `pipeline_version`, `review_status`, `project_id / image_id / unit_id`. Điểm-prompt SAM 3 **lưu trong metadata lượt suy luận**, khác keypoint đối tượng — không thành annotation trừ khi có yêu cầu riêng.
- Xuất → kiểm nhập (như FID-003 §3.3) → kho nhãn đã duyệt.

### 3.4 Đo + quyết theo lớp
- **Thao tác định nghĩa trước** (GPT Q1): **ADD** (chuẩn không có nháp) · **DELETE** (nháp không ứng chuẩn) · **EDIT** (tách: chỉnh box / chỉnh mask / đổi lớp / chỉnh OBB) · **ACCEPT** (đạt, ghi riêng box và mask). Ghép 1-1 Hungarian như FID-005, **cùng luật cho hai nhánh**; cặp đã ghép là **EDIT, không tính đồng thời DELETE + ADD**; mask rỗng / không hợp lệ = **invalid**, không tính là đạt (GPT r2 §2.2). IoU nháp–chuẩn báo theo nhóm **< 0,3 · 0,3–0,7 · 0,7–0,9 · ≥ 0,9** (báo cả ngưỡng 0,7 và 0,9 — Grok Q1); chỉ là nhóm phân tích, không phải chuẩn. Mask: IoU, số mảnh rời. OBB: lệch tâm / cạnh / góc. Báo **theo lớp**.
- **Chỉ số chính = thời gian tới nhãn đạt chuẩn** (mở ảnh → kiểm → ADD / DELETE / EDIT → kiểm cuối), log thời gian **tự làm** (không phụ thuộc analytics CVAT). **Không gán trọng số chi phí trước** (không nhận 1 / 3 / 2 / 5 của Pilot); mô hình chi phí xây **từ thời gian đo**.
- **Chất lượng nhãn cuối** của cả hai nhánh đối chiếu nhãn chuẩn (tập audit), **độc lập trạng thái "accepted"**: lỗi bỏ sót, nhãn sai; tỉ lệ nháp sai bị chấp nhận (automation bias).
- **Thiết kế so sánh** (CONS-021 Q2, cả 3 nguồn): hai nhóm ảnh **khác nhau**, **ghép cặp theo độ khó** (lớp, kích thước, độ mảnh, số đối tượng, khung sạch) rồi **phân ngẫu nhiên** vào nhánh A (gán từ đầu) / B (sửa nháp); **cùng lỗi vật lý nằm cùng một nhánh**; hai phiên **đảo THỨ TỰ thực hiện A / B trên các nhóm ảnh ghép cặp KHÁC nhau** — **không chuyển cùng đơn vị lỗi vật lý sang nhánh kia**; ghi thứ tự phiên + cách phân ngẫu nhiên (seed) (GPT r2 P0-2); ghi thời điểm, nghỉ, gián đoạn. Báo trung vị / phân bố / theo lớp / chênh lệch hai nhánh / lỗi cuối — không chỉ một % tiết kiệm. Giới hạn ghi rõ: **một người sửa, biết mình đang ở nhánh nào**.
- **Cỡ mẫu**: pilot 20 ảnh chỉ để hoàn thiện phép đo; cỡ mẫu chính thức **tính từ độ dao động đo được** (40–60 khung / nhánh chỉ là mức khởi điểm — Grok, không nguồn); đơn vị phân tích = lỗi vật lý / nhóm, không phải khung; lớp ít đơn vị **báo riêng**, không dùng nhiều khung gần trùng làm cỡ mẫu.
- **Ma trận quyết định theo lớp** (CONS-021 Q9, GPT) — Andy quyết:

| Kết quả đo (lớp) | Quyết định |
|---|---|
| Nháp giảm thời gian, chất lượng cuối không giảm | Giữ nháp (SUGGEST) cho lớp đó |
| Giảm thời gian nhưng tăng bỏ sót | Chưa nhận; sửa quy trình kiểm, audit lại |
| Tăng thời gian / nhiều DELETE | Lớp đó **gán từ đầu** |
| Chưa đủ dữ liệu | Thử tiếp; chưa bật MAIN |

### 3.5 Kế hoạch thử trên hydro_sim (đều thuộc TRAIN v3)
| Bước | Làm gì | GPU | Cần trước |
|---|---|---|---|
| 0 | **E6**: Andy quyết YES / NO từng lớp (sau EXP-003 lượt 2 + EXP-004) | không | kết quả EXP-003 / 004 |
| 1 | **Test kỹ thuật CVAT** (GPT): ảnh thử có box, OBB nghiêng, mask, polygon, point, attributes → nhập → sửa → xuất CVAT 1.1 → nhập lại task mới → so trước / sau (lớp, toạ độ, góc, pixel mask, attributes, ID); thử riêng COCO | không | Andy cho cài CVAT |
| 2a | **20 khung DEV**: chạy lại Qwen **đủ lớp** + SAM 3 → nháp; **đo thao tác tự động** so nhãn chuyên gia | vài phút | E6, bước 1 |
| 2b | **Pilot 20 ảnh trong CVAT**: hoàn thiện log thời gian, định nghĩa thao tác, checklist lớp; ảnh lẫn YES / NO, khung sạch, lỗi dài / mảnh, nháp cài sai | không | 2a |
| 3 | **So sánh có kiểm soát** A / B (§3.4): ảnh **chọn đơn vị trước, khung sau**, khử gần-trùng (1–2 khung / lỗi vật lý, khung cách xa), có khung sạch theo **tỉ lệ thật TRAIN v3** + phân tích độ nhạy; phần mask dùng 454 khung có mask | ~2–5 h (ước, chưa đo) | 2b |
| 4 | **Quyết theo lớp** (ma trận §3.4) → ghi sổ | không | 3 |
| 5 | **Stage 1 theo lô** → kho nhãn đã duyệt → ô 11 → FID-007 | theo lô | 4 |

Báo **hai bộ kết quả** (GPT Q3): (1) theo đơn vị độc lập — so phương pháp; (2) mô phỏng lô vận hành (giữ phân bố khung + khung sạch) — ước công việc. Nháp DEV cũ (EXP-002 / 004) chỉ hỏi lớp có trên khung → không dùng đo.

**Checklist trước pilot (GPT):** phiên bản CVAT + test khứ hồi · định nghĩa thời điểm bắt đầu / kết thúc / gián đoạn · nhãn chuẩn tách nháp, không gold / TEST · luật ghép + nhóm IoU + ADD / DELETE / EDIT / ACCEPT · ảnh chọn theo đơn vị, có khung sạch + lỗi dài / mảnh · checklist lớp YES / NO · nguồn nhãn + phiên bản model / prompt + trạng thái review · kiểm cuối + audit bỏ sót trước khi đánh dấu xong.

### 3.6 "Đủ nhãn để train?" (ô 11)
FID-006 chỉ **báo số** theo lớp: số đơn vị độc lập (lớp ít → `REPORTABLE_LOW_N`, FID-009), số ảnh có lỗi / sạch, chất lượng nhãn đã duyệt. Andy quyết. **Không chấm gold sau mỗi lô để quyết "đủ"** (ba nguồn CONS-021 Q8 đề xuất, không nhận: dùng gold lặp lại làm gold thành tập chọn — ADD-05 / quyết định 20); đường học đo trên **phần TRAIN tách riêng** (FID-007 / CT-009); gold chỉ ở ô 16.

## 4. Tiêu chí đạt (chốt trước khi code)
| # | Tiêu chí | Đạt khi |
|---|---|---|
| T1 | Cổng ô 5 + ma trận | Lớp chưa có quyết định → không nháp; lớp NO hoặc "gán từ đầu" theo ma trận → không nháp |
| T2 | Chặn rò | Lô có khung gold / TEST (cả đổi tên, cùng hash), hoặc `unit_id` ở hai vai trò → lỗi, dừng lô; manifest lô có hash + phiên bản |
| T3 | Nháp truy vết được | Mỗi nháp đủ trường §3.2 |
| T4 | CVAT khứ hồi | Bước 1, **mẫu dựng sẵn từng loại**: box, OBB (góc, không đổi dài / rộng), mask (pixel), polygon, point, attributes **trùng** trước / sau qua CVAT 1.1; liên kết bằng **`annotation_id` LVL** (+ hình học), có bảng ánh xạ nếu CVAT đổi ID nội bộ; COCO thử riêng chỉ với trường đã xác minh |
| T5 | Phân loại thao tác | Ca dựng sẵn (1 thừa, 1 sót, 1 lệch box, 1 sai lớp, 1 đạt, 1 mask rỗng) → ra đúng DELETE / ADD / EDIT-box / EDIT-lớp / ACCEPT / invalid; cặp đã ghép không thành DELETE + ADD; cùng luật hai nhánh |
| T6 | Checklist lớp (LVL quản lý) | Không đóng được lô khi còn lớp `not_reviewed`; `no_object_confirmed` ≠ `not_reviewed`, không tự đặt khi thiếu nháp |
| T7 | Kho nhãn đã duyệt | Nhãn mang `annotation_source` + phiên bản; không ghi vào gold |
| T8 | Ô 11 | ENOUGH_LABELS qua FID-002, kèm số đơn vị / ảnh theo lớp; không tự chuyển |
| T9 | Tách nháp cài sai | Đối tượng `injected_error` không vào số đo hiệu quả nhánh B; có báo cáo `natural_draft` và `injected_error_audit` riêng |

## 5. Test / phép đo
**Kết quả T4 (2026-10-12, V0):** CVAT **dùng chung** (Andy #311 / #312), server **v2.77.0**, org **`linevue`** (project 8, task 24 → xuất CVAT 1.1 → task 25 nhập lại) — `scripts/cvat_roundtrip.py`, kết quả `projects/_cvat_test/cvat_roundtrip_*.json` (ngoài git): box · **OBB 30°** · polygon · point · **mask có lỗ** trùng **100 %** (toạ độ lệch 0, mask 0 pixel khác, góc 30,0°), `annotation_id` + `annotation_source` giữ nguyên → **T4 ĐẠT (CVAT 1.1)**. **COCO 1.0**: 4 / 5 nhãn — **mất point**; góc OBB + thuộc tính nằm trong `attributes` → COCO chỉ dùng trường đã kiểm. Test RLE mask: `tests/test_lvl_cvat_rle.py`. Kết nối: `src/lvl/cvat_client.py` (biến môi trường, không in mật khẩu).

`tests/test_lvl_stage1.py` (T1–T3, T5–T9 trên dự án giả, không GPU). T4 khi CVAT được cài. Phép đo thật = §3.5 trên hydro_sim, README EXP riêng.

## 6. Rủi ro + câu hỏi cho Andy
| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Duyệt **PA-015** (cổng chung FID-006 / 007 / 010)? | Duyệt |
| Q2 | Cài **CVAT** tại chỗ (Docker, tải nhiều GB)? | Cho cài trước bước 1 |
| Q3 | "Đủ nhãn" (OPN-02) chưa có số | Chỉ báo số; Andy quyết ô 11; CT-009 đề xuất sau |
| Q4 | Nháp **điểm** vào CVAT | Sau #298 (`type` → [box, point]) + EXP-003 lượt 2 đo luật điểm |
| Q5 | Task chung hay theo lớp | ✅ Andy #308: task chung + checklist lớp (GPT) |
| Q6 | Hiện / ẩn nháp | ✅ Andy #308: (b) hiện, xác nhận từng đối tượng, cài nháp sai, MAIN theo lớp khi có bằng chứng |

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-12 | Theo **GPT vòng 2** (CONS-021 `gpt_r2.md`, "duyệt có điều kiện"): P0-1 tách `natural_draft` / `injected_error_audit` (+ T9) · P0-2 hai phiên = đảo thứ tự trên nhóm ảnh khác, không chuyển đơn vị giữa nhánh · P0-3 `annotation_id` ổn định trong manifest LVL, ID CVAT không phải ID nghiệp vụ · P0-4 checklist + chặn đóng lô do LVL quản lý · hợp đồng định dạng CVAT 1.1 / COCO / manifest; điểm-prompt ở metadata · luật dữ liệu thiếu: mask rỗng = invalid, cặp ghép = EDIT không DELETE + ADD, `no_object_confirmed` chỉ khi người kiểm, lớp ít đơn vị báo riêng. **APPROVED** — Andy #310 "tôi approve hết" (cùng PA-015 + cài CVAT) |
| v1.1 | 2026-10-12 | Theo **LVL-CONS-021** (Pilot · Grok · GPT) + Andy #308 (Q5 = task chung + checklist lớp; Q7 = (b)): câu hỏi đo chính = thời gian sửa vs gán từ đầu theo lớp, không giả định nháp có lợi (§1) · ma trận quyết định theo lớp (§3.4) · kiểm tự động trước mỗi lô + quy tắc người (§3.1) · CVAT 1.1 bản gốc + COCO train + manifest + thuộc tính (§3.3) · ADD / DELETE / EDIT / ACCEPT, nhóm IoU 0,3 / 0,7 / 0,9, thời gian là chỉ số chính, không trọng số đặt trước (§3.4) · ghép cặp độ khó, cùng lỗi một nhánh, cỡ mẫu từ độ dao động (§3.4) · kế hoạch 0–5 + checklist pilot (§3.5) · ô 11 không chấm gold lặp lại (§3.6) · T1–T8. **DRAFT chờ Andy duyệt lại** |
| v1.0 | 2026-10-12 | **APPROVED** — Andy #303 "approve". Nội dung như v0.1; §6 Q3 / Q4 theo đề xuất; Q1 (PA-015) và Q2 (cài CVAT) vẫn là cổng riêng |
| v0.1 | 2026-10-12 | Bản đầu — Andy #302 (2 bước thử: 20 DEV, rồi TRAIN 454 khung có mask) + 6 điều chỉnh Claude đề xuất, Andy "ok" (nháp đủ 7 lớp · lô rút theo đơn vị có khung sạch · cổng ô 5 / E6 · đo công sửa tự động trước CVAT · chờ luật điểm EXP-003 · một người sửa, đảo thứ tự) |
