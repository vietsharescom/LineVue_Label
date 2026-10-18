# LVL-FID-015 — Gợi ý nhãn lớp bằng ảnh mẫu (anchors): vùng lỗi → đặc trưng → so với ảnh mẫu từng lớp → nhãn gợi ý top-3 cho người duyệt
ID: LVL-FID-015 | Version: v1.0 | Status: APPROVED | Date: 2026-10-18
Truy vết: slide James ô 1 *"Define class — Type, **anchors**, prompts"* (SL1-1) → **SRS-CS-001** · **SRS §5b D-12** (anchors = ảnh mẫu — Andy #849) · SRS-CS-009 (Stage 1: người kiểm + sửa nháp) · SRS §5b D-06 (máy đề xuất, người quyết) · PA-015 (anchors từ TRAIN, Andy #310) · QĐ 47 · nguồn [20261018_andy_anchors_goi_y_nhan.md](../records/source/20261018_andy_anchors_goi_y_nhan.md) (#846–#863) · tư vấn [LVL-CONS-031](../records/consultations/LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md) v0.6 (Pilot · Grok · GPT — 2 vòng: §2a–§2d thiết kế, §2e–§2f rà cuối) · CT-031 · liên quan [FID-002](LVL-FID-002_20261011_PROJECT_CLASS.md) (`anchors`, `definition_version`), [FID-012](LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.3 (P1 tìm, P2 mask = EXP-025, P3 đặt tên), [FID-013](LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.7 (DINOv2 — QĐ 40), [FID-014](LVL-FID-014_20261018_KIEM_NHAN_CA_BIEN_GOLD.md) v1.0 (Gold mù)
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/anchors.py` (mới) + `tests/test_lvl_anchors.py`; thí nghiệm Hydro **LVL-EXP-034** (README sau khi FID duyệt); dữ liệu nặng `runs/` (ngoài git)

> **v1.0 APPROVED** — Andy #867 "duyệt fid 15 v3 cho approve và code" (QĐ 48). Nội dung = v0.3 (viết lại toàn văn theo #863; gộp QĐ 47 F1–F10, rà cuối Grok GR1–GR2 + GPT GP1–GP9, 4 câu §11; truy vết đủ ý CONS-031 §2g). Được code `anchors.py` (CPU); GPU (EXP-034) cần README duyệt.

## 0. Mục tiêu và ranh giới
- **Câu hỏi:** đã biết **lỗi nằm đâu** (vùng: mask SAM 3 hoặc box), hệ thống gợi ý **lỗi là loại gì** (deposit, spaced strand…) bằng cách so vùng với **ảnh mẫu (anchors)** của từng lớp.
- **Ba nguồn sai, đo tách riêng:** (1) **định vị** — VLM / detector chỉ sai chỗ (FID-012 P1) · (2) **vẽ mask** — SAM 3 vẽ sai dù chỉ đúng chỗ (FID-012 P2, EXP-025) · (3) **phân lớp** — vùng đúng nhưng đặc trưng không phân biệt lớp (**FID-015**). Mỗi số báo cáo ghi thuộc nguồn sai nào.
- **Chỗ trong quy trình James:** ô 1 *anchors* là đầu vào; gợi ý nhãn đi kèm **nháp Stage 1** (Qwen tìm → SAM 3 mask → **+ nhãn gợi ý**) để người duyệt CVAT chọn / sửa nhanh hơn.
- **Khác FID khác:** FID-012 P2 / EXP-025 đo mask vẽ sát không; FID-012 P3 gom cụm để **tìm lớp mới**; FID-015 **gán nhãn cho lớp đã có tên + có ảnh mẫu**. P3 tìm lớp → người đặt tên + chọn anchors → FID-015 gợi ý nhãn ảnh mới.
- **Máy gợi ý, người quyết** (D-06). Gợi ý **không** tạo Gold (SRS-CS-002); anchors **không** lấy từ Gold; **không** hiện gợi ý khi gán Gold hoặc kiểm nhãn FID-014 (gán mù — QĐ 43 / 45).
- **SAM 3 chỉ khoanh vùng** — embedding SAM 3 không dùng để so lớp (huấn luyện để tách vật, không để phân biệt lớp).
- **Hydro không làm thư viện ảnh mẫu cho LineVue:** Hydro = **CC BY-NC-SA 4.0, không thương mại** (LVL-DS-001), QĐ 3 / 30; so vùng LineVue với prototype Hydro = classifier Hydro áp thẳng sang khách (dễ sụp về 1–2 lớp). Hydro chỉ **chứng minh cách làm**, nội bộ; tên lớp Hydro (chữ) có thể là gợi ý cho P3, luôn kèm lựa chọn "lớp mới".

## 1. Thuật ngữ
| Từ | Nghĩa |
|---|---|
| **Anchor** (ảnh mẫu) | một vùng lỗi điển hình của lớp (ảnh + mask hoặc box), do người chọn |
| Bộ anchors | anchors của mọi lớp, có `anchors_version` (sha256); thuộc định nghĩa lớp — đổi anchors = `definition_version` + 1 (FID-002) |
| Lỗi vật lý | một vết lỗi thật (`unit`), có thể xuất hiện ở nhiều frame video |
| Vùng truy vấn | vùng cần gợi ý: mask SAM 3 (thật) hoặc mask / box chuyên gia (**oracle** — chỉ để đo) |
| Prototype | vector đại diện lớp = trung bình chuẩn hoá embedding anchors; **nhiều prototype** = tâm các cụm con trong lớp |
| Gợi ý | top-3 lớp + trạng thái (§3.3) + 3 anchors gần nhất |
| Coverage–accuracy | khi đổi ngưỡng: tỉ lệ vùng được gợi ý (coverage) vs độ đúng trên phần được gợi ý |

## 2. Dữ liệu thử (Hydro, V0 2026-10-18 — `exp003.Ctx`, phép chia v3)
| Phần | V0 |
|---|---|
| **TRAIN v3** | 3.296 khung · **2.452 lỗi**, **644 có mask** · 7 lớp (lỗi / mask / lỗi vật lý): bent 108 / 30 / 11 · broken 381 / 116 / 21 · crushed 265 / 70 / 21 · deposit 398 / 111 / 27 · long scratch 292 / 89 / 16 · spaced 830 / 179 / 57 · welded 178 / 49 / 11 |
| **Gold v1** | 289 khung / 494 lỗi (box); ~1 / 5 có mask (CONS-027: 105 / 494) |

**Vai trò (khoá, không dùng chéo):**
| Phần | Được dùng để | Cấm |
|---|---|---|
| **A-anchor** — 80 % lỗi vật lý mỗi lớp của TRAIN | **nguồn duy nhất** của anchors / prototype | chọn tham số, chấm |
| **A-dev** — 20 % còn lại | chọn embedding, cách so, τ / δ | làm anchors |
| **Gold** | chấm **một lần** sau khi khoá mọi tham số | chọn bất kỳ tham số nào (encoder, lề, K, τ, δ…) |
- **Dùng hết nhãn TRAIN** (Andy #847) = mọi lỗi TRAIN tham gia quy trình theo vai trò trên — không có nghĩa mọi lỗi đều làm anchor.
- **Chia theo lỗi vật lý**, seed khoá; mọi frame của cùng lỗi ở một phía. **Chống rò:** không `unit` nào ở hai phía; frame gần trùng = cặp **dHash ≤ 2 bit** (như LVL-DS-002) — cặp vắt hai phía → **chuyển cả lỗi vật lý phía A-dev sang A-anchor**, ghi sổ từng lần, lặp tới khi hết; báo số lỗi vật lý / video / lượt mỗi phía. Anchors ∩ gold = ∅ (sha256 ảnh + `unit`); gold đọc qua `score_mask.load_gold` (ghi sổ).
- **Lớp mỏng:** bent / welded 11 lỗi vật lý → A-dev ~2 lỗi. Số của lớp có **< 5 lỗi vật lý** ở A-dev hoặc gold ghi "**chưa đủ kết luận**"; KTC rất bất ổn.
- **LineVue:** chưa có lớp → áp **sau** khi người đặt tên lớp (FID-012 P3) và **người có chuyên môn** chọn + xác minh anchors (đề xuất 5–10 / lớp, đa dạng lượt / hình thái / độ rõ) từ nhóm `audit-train` (FID-014), **không** từ `gold` / `calib`. Không gán nhãn Hydro cho LineVue (SRS-CS-012).

## 3. Thiết kế
### 3.1 Luồng
```
CHUẨN BỊ (mỗi phiên bản anchors): anchors (A-anchor) → embedding vùng (§3.2) → chuẩn hoá L2
                                   → lưu embedding từng anchor + prototype lớp + tâm cụm con (nếu đủ)
DÙNG (mỗi vùng truy vấn):         ảnh + vùng → embedding → điểm lớp (§3.3)
                                   → top-3 + trạng thái + 3 anchors gần nhất → người duyệt
```
### 3.2 Embedding vùng — đúng 5 cách
- **Encoder:** **DINOv2-small** (ghi model ID / revision / sha256 — FID-013 §7; licence nội bộ QĐ 40). Lý do: mạnh nhất **cho phát hiện bất thường** đã đo (EXP-031) + tiền lệ few-shot phân lớp lỗi công nghiệp (Yang et al., ECCV 2024 Workshops, V1 tiêu đề). **Độ đúng phân lớp chưa đo** — không suy từ AUROC. Qwen3-VL encoder / DINOv2-base chỉ thêm ở đợt A2 nếu A1 cho thấy cần; khi thêm phải ghi **checkpoint / revision, lớp lấy feature, cách gộp token, độ phân giải vào** (embedding encoder VLM không mặc nhiên tốt cho phân lớp — GPT GT3).
- **Cắt khung giữ tỉ lệ:** khung bao vùng + lề m × cạnh box → **đệm xám (128) thành hình vuông** → đổi cỡ về đầu vào encoder (vết dài mảnh không bị méo).
| Mã | Cách |
|---|---|
| **E-crop0** | lề m = 0; lấy **token CLS** |
| **E-crop25** | lề m = 0,25; token CLS |
| **E-crop50** | lề m = 0,5; token CLS |
| **E-mask** | lề 0,25; **trung bình patch token thuộc mask** (patch thuộc mask khi mask phủ ≥ 50 % diện tích patch) |
| **E-early** | lề 0,25; **tô xám (128) mọi pixel ngoài mask trước khi vào encoder**, rồi trung bình patch token thuộc mask (Aniraj et al., ICCVW 2023, arXiv:2308.12127, V1: early masking cho OOD tốt nhất) |
- Vùng chỉ có box → E-mask / E-early dùng box làm mask.
- **Ít patch:** E-mask / E-early có **< 3 patch** thuộc mask → **dùng E-crop25 cho vùng đó**, **vẫn tính vào chỉ số chính**, gắn cờ `low_patch_count` + `embedding_fallback`; báo riêng nhóm này (không loại — tránh số lạc quan).
### 3.3 Điểm lớp + trạng thái
| Mã | Cách so |
|---|---|
| **S-proto** | cosine tới prototype trung bình mỗi lớp |
| **S-knn** | cosine tới **từng anchor**; điểm lớp = cosine lớn nhất của lớp |
| **S-multi** | k-means (seed) anchors **trong từng lớp** thành 2–4 cụm (số cụm = lớn nhất trong {4, 3, 2} sao cho ≥ 2 anchors / cụm); điểm lớp = cosine lớn nhất tới các tâm. **Chỉ lớp có ≥ 8 lỗi vật lý** trong bộ anchors; lớp không đủ → dùng S-proto + ghi "**S-multi không áp dụng**" |
- Gợi ý = top-3 lớp theo điểm; **s1** = điểm top-1, **gap** = s1 − s2.
| Trạng thái | Khi | Nghĩa cho người duyệt |
|---|---|---|
| `suggest` | s1 ≥ τ và gap ≥ δ | gợi ý top-1 đáng tin theo ngưỡng đã khoá |
| `uncertain_known` | s1 ≥ τ, gap < δ | giống lớp đã biết nhưng **mơ hồ giữa các lớp** → xem top-3 |
| `possible_new_class` | s1 < τ | **cờ rà soát** — xa mọi lớp: có thể lớp mới, **hình thái khác của lớp đã biết**, hoặc **vùng truy vấn kém**; không tự tạo lớp |
- **Không** có trạng thái "không phải lỗi": vài anchors âm không đại diện cho "mọi thứ không phải lỗi" → cần tập âm đại diện + hiệu chỉnh riêng (việc sau, §9).
- Cosine **không phải xác suất** — không hiện cosine cho người duyệt.
### 3.4 Chọn tham số (khoá trước khi chấm gold)
- **Lưới A1 = đúng 15 cấu hình:** {E-crop0, E-crop25, E-crop50, E-mask, E-early} × {S-proto, S-knn, S-multi}, encoder DINOv2-small. Không thêm cấu hình ngoài danh sách; báo mọi cấu hình; số A-dev = "**kết quả chọn lựa**", không phải ước lượng độc lập.
- **Chọn** trên A-dev theo **độ đúng top-1 macro theo lớp** (KTC bootstrap theo lỗi vật lý); hoà → cách đơn giản hơn (S-proto < S-knn < S-multi; E-crop < E-mask < E-early; lề nhỏ trước).
- **K anchors mỗi lớp:** **K ∈ {1, 3, 5, tất cả}**. K = 1 / 3 / 5: rút **mỗi anchor một lỗi vật lý khác nhau** (một frame ngẫu nhiên của lỗi đó), **5 lần rút** / K (seed); **cấm** lấy nhiều anchor cùng lỗi để đủ K; lớp không đủ lỗi → "không áp dụng". **K = tất cả** = mọi frame của mọi lỗi trong A-anchor, không rút (1 lần). Báo **trung bình + độ lệch chuẩn** top-1 / top-3 giữa 5 lần rút và số lỗi vật lý thực có mỗi lớp ở mỗi K. K = 1: S-proto = S-knn.
- **τ / δ:** đường cong **coverage–accuracy** trên A-dev (quét τ, δ); **Andy chọn điểm làm việc** trên đường cong **trước** khi mở gold. Không chọn ngưỡng để đạt "tỉ lệ uncertain đẹp"; không chọn trên gold.
### 3.5 Chế độ vùng truy vấn (báo riêng, không gộp)
| Chế độ | Vùng | Nguồn sai đo |
|---|---|---|
| **Q-oracle-mask** | mask chuyên gia (lỗi có mask) | (3) |
| **Q-oracle-box** | box chuyên gia (lỗi chỉ có box) | (3) + nền trong box |
| **Q-sam** | mask SAM 3 từ cách chọn ở EXP-025, **chỉ lỗi có mask chuyên gia** (so cùng lỗi với Q-oracle-mask) | (2) + (3) |
| **Q-e2e** (sau) | điểm VLM thật → SAM 3 → vùng; tính cả trường hợp VLM trượt | (1) + (2) + (3) |
Không diễn giải chênh giữa các chế độ như thể chỉ một biến thay đổi.
### 3.6 Trường đầu ra + giao diện
- Mỗi vùng: `region_id` · `image_id` · `region_source` (sam3 / expert_mask / expert_box) · `encoder` + revision · `embedding_variant` · `embedding_fallback` · `score_method` · `anchors_version` · `suggestions` [{`class_id`, `score`}] (top-3; điểm lưu để phân tích) · `gap` · `status` · `nearest_anchors` [{`anchor_id`, `class_id`, `anchors_version`}] · `patches_in_mask` · `low_patch_count`.
- **Giao diện người duyệt** (Stage 1 CVAT, khi Andy cho đưa vào): top-3 tên lớp **+ ảnh 3 anchors gần nhất của chính dự án, đúng phiên bản bộ anchors đang chạy**; **không hiện số cosine**; nút **xác nhận / sửa / "không có lớp phù hợp"**; không tự nhận top-1; **lưu cả gợi ý ban đầu lẫn nhãn cuối** của người.

## 4. Chỉ số (E10 — cấp vùng, phân lớp)
- **Chính:** độ đúng **top-1 macro theo lớp** + **top-3**; KTC 95 % bootstrap **theo lỗi vật lý**.
- **Bắt buộc báo thêm:** ma trận nhầm + recall từng lớp · balanced accuracy · coverage–accuracy + tỉ lệ 3 trạng thái · **theo lượt / video** · đường cong K (trung bình + độ lệch chuẩn) · **3 bảng riêng Q-oracle-mask / Q-oracle-box / Q-sam** · nhóm `low_patch_count` riêng · lớp < 5 lỗi vật lý "chưa đủ kết luận" · số lần chuyển lỗi do dHash · thời gian / vùng, VRAM.
- **Mốc so:** đoán lớp đông nhất · ngẫu nhiên theo tỉ lệ lớp · (nếu có) Qwen đặt tên zero-shot của P3.
- **Kiểm nhiễm nền / lượt (đợt A2):** (1) **khác lượt** — anchors và truy vấn từ video / lượt khác nhau (khi đủ) · (2) **can thiệp nền** — giữ vùng lỗi, che / thay nền → đếm vùng đổi lớp · (3) **đối chứng chỉ-cáp / chỉ-nền** — vùng cáp không lỗi / nền cùng vị trí; nếu vẫn "đoán đúng lớp" vượt mốc → có lối tắt · (4) **nhầm lớp theo lượt** — Cramér's V (lượt × lớp dự đoán).
- **Giảm công người duyệt:** trước pilot CVAT chỉ là **ước lượng** (ghi rõ "estimate"); đo thật ở pilot có đối chứng có / không gợi ý: thời gian, tỉ lệ sửa, **tỉ lệ chấp nhận gợi ý sai**, chất lượng nhãn cuối (Kücking et al. 2024, doi 10.3233/SHTI240871, V1: lợi ích cảm nhận cao ↔ đồng ý sai nhiều hơn).

## 5. Cổng / quyết định
Không mốc cứng. Kết quả mỗi đợt báo Andy ngay (QĐ 41); Andy quyết: (a) mở A2 / thêm encoder, (b) đưa gợi ý vào nháp Stage 1 + pilot CVAT. Trước khi đưa vào giao diện: A2 phải không cho thấy lối tắt nền / lượt.

## 6. Rủi ro + cách giảm
| Rủi ro | Cách giảm |
|---|---|
| Nhiễm nền / lượt (đoán theo nền) | E-early / E-mask; chia theo lỗi vật lý; 4 phép kiểm §4 (A2) |
| Rò theo lỗi vật lý / frame gần trùng | chia theo `unit` + dHash ≤ 2 bit chuyển lỗi; KTC theo lỗi |
| Quá khớp khi chọn (lớp 11 lỗi) | lưới đúng 15, báo mọi cấu hình; gold một lần; lớp < 5 lỗi "chưa đủ kết luận" |
| Lớp mất cân bằng (830 vs 108) | macro theo lớp; K bằng nhau mỗi lớp; báo từng lớp |
| Prototype trung bình mất dạng con | S-knn, S-multi |
| Vết mảnh ít patch → embedding kém | fallback E-crop25, vẫn tính, báo riêng |
| Ngưỡng vô nghĩa | coverage–accuracy, Andy chọn điểm làm việc |
| Người duyệt neo theo gợi ý sai | ẩn cosine; hiện ảnh anchors để tự kiểm; nút "không có lớp phù hợp"; đo chấp nhận sai ở pilot; không dùng khi gán Gold / kiểm nhãn |
| Rò anchors ↔ gold | anchors chỉ A-anchor; kiểm sha256 + `unit` |
| Hydro ≠ LineVue; licence Hydro không thương mại | Hydro chỉ chứng minh cách làm, nội bộ; LineVue dùng anchors của chính dự án |

## 7. Test (không GPU) — `tests/test_lvl_anchors.py`
prototype = trung bình chuẩn hoá (ví dụ tay) · S-knn = max cosine theo lớp · S-multi: k-means trong lớp, cùng seed → cùng tâm; lớp < 8 lỗi vật lý → "không áp dụng" · top-3 + gap · 3 trạng thái theo τ / δ (biên đúng) · patch thuộc mask khi phủ ≥ 50 %, đếm patch, < 3 → fallback + cờ · E-early tô nền ngoài mask (ảnh giả) · cắt giữ tỉ lệ + đệm vuông · chia A-anchor / A-dev theo `unit` không chồng + cặp dHash ≤ 2 bit vắt hai phía → chuyển lỗi A-dev sang A-anchor · rút K anchors khác `unit`, cùng seed → cùng kết quả; K > số lỗi → "không áp dụng" · lưới đúng 15 cấu hình · từ chối anchors giao gold (sha256 / `unit`) · `anchors_version` đổi khi bộ anchors đổi · coverage–accuracy (ví dụ tay) · trường đầu ra §3.6.

## 8. Thứ tự
1. Andy duyệt FID-015 (bản này).
2. Code `anchors.py` + test (CPU).
3. README **EXP-034 — đợt A1**: DINOv2-small, lưới 15 cấu hình, K 1 / 3 / 5 / tất cả, chỉ TRAIN (A-anchor / A-dev) → chọn §3.4 → đường cong coverage–accuracy → Andy chọn điểm làm việc τ / δ. Thử khô GPU đúng bản code + ghi dần trước khi chạy dài (CA-027).
4. **Đợt A2:** 4 kiểm nhiễm nền + từng lớp + (nếu A1 cho thấy cần) Qwen encoder / DINOv2-base.
5. **Gold một lần** (Q-oracle-mask, Q-oracle-box) với cấu hình đã khoá; **Q-sam** khi EXP-025 xong.
6. Báo cáo ISO sau mỗi đợt (QĐ 41) → Andy quyết đưa vào nháp Stage 1 + pilot CVAT.
7. LineVue: sau P3 + người chọn anchors.

## 9. Không làm
Dùng embedding SAM 3 để so lớp · tạo / mở rộng Gold bằng gợi ý · lấy anchors từ A-dev / Gold / `hold` / `inspection_14` / nhóm `gold` FID-014 · dùng ảnh / prototype Hydro trong pipeline LineVue · hiện gợi ý khi gán Gold hoặc kiểm nhãn FID-014 · tự gán nhãn không qua người · chọn tham số / ngưỡng trên gold · thêm cấu hình ngoài lưới 15 ở A1 · suy "không phải lỗi" từ vài anchors âm (việc sau: tập âm đại diện + FID riêng).

## 10. Yêu cầu SRS
Không thêm yêu cầu mới: thực hiện SRS-CS-001 (anchors) theo §5b D-12; hỗ trợ SRS-CS-009.

## 11. Đã chốt (QĐ 48 — Andy #867)
| # | Câu | Đề xuất chốt |
|---|---|---|
| 1 | Chia TRAIN | 80 % lỗi vật lý A-anchor / 20 % A-dev |
| 2 | Lưới A1 | đúng 15 cấu hình (5 embedding × 3 cách so) |
| 3 | K | {1, 3, 5, tất cả}, 5 lần rút mỗi K nhỏ |
| 4 | S-multi | 2–4 cụm / lớp, chỉ lớp ≥ 8 lỗi vật lý |
**Chốt sau A1:** điểm làm việc τ / δ trên đường cong coverage–accuracy.

## 11b. Truy vết ý tư vấn → FID (kiểm đủ trước khi duyệt)
Bảng đầy đủ từng ý (nhận / sửa / không nhận) ở [CONS-031 §2g](../records/consultations/LVL-CONS-031_20261018_GOI_Y_NHAN_ANCHORS_REQUEST.md). Tóm tắt: **Pilot** PL1 → §3.3 · PL3 / PL5 → §0 · PL4 → §3.4 · PL6 → §3.6 · PL2 **không nhận** (licence) → §0 / §9. **Grok vòng 1** GK1 → §3.3 · GK2 / GK3 → §3.2 · GK4 → §4 · GK5 → §3.4 · GK6 → §5 · GK7 → §3.6 · GK8 → §2 · GK9 / GK10 → EXP-025 (không thuộc FID này). **GPT vòng 1** GT1 → §0 · GT2 / GT3 / GT4 → §3.2 · GT5 → §2 / §3.4 · GT6 → §3.4 · GT7 / GT8 → §3.3 · GT9 / GT10 / GT11 → §4 · GT12 → §3.6 / §4 · GT13 → §2 · GT14–GT17 → EXP-025. **Grok rà cuối** GR1 → §3.2 · GR2 → §3.3 · GR3 → §3.4 · GR4 / GR5 → §8 / §4. **GPT rà cuối** GP1 / GP6 → §3.2 / §3.4 · GP2 → §3.4 · GP3 / GP5 / GP8 → §2 · GP4 → §3.5 / §4 · GP7 → §3.3 · GP9 → §3.6 · GP10 → §0 / §4.

## 12. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-18 | **APPROVED** — Andy #867 "duyệt fid 15 v3 cho approve và code" (QĐ 48); nội dung không đổi so với v0.3 |
| v0.3 | 2026-10-18 | **Viết lại toàn văn** (Andy #863 "viết lại mới cập nhật" · "xong rồi mới aprove") — gộp rà cuối CONS-031 §2e Grok (GR1 ít patch → fallback E-crop25 vẫn tính + cắt giữ tỉ lệ; GR2 S-multi ≥ 8 lỗi vật lý) + §2f GPT (**GP1** E-crop = CLS → đúng 5 embedding, lưới đúng 15; **GP2** K {1, 3, 5, tất cả}, bỏ 10; GP3 bảng vai trò A-anchor / A-dev / Gold; GP4 tách Q-oracle-mask / box, Q-sam chỉ lỗi có mask; GP5 dHash ≤ 2 bit + chuyển lỗi; GP7 nguyên nhân `possible_new_class`; GP8 lớp < 5 lỗi; GP9 `anchors_version` mỗi ảnh hiện) + §11 chốt theo khuyến nghị. Bản "v1.0 APPROVED" ghi nhầm trước đó (#861, CA-028) bị thay bởi bản này |
| v0.2 | 2026-10-18 | QĐ 47 (Andy #854) — CONS-031 §2d F1–F10: tách 3 nguồn sai; E-crop / E-mask / E-early; S-proto / S-knn / S-multi; suggest / uncertain_known / possible_new_class, bỏ not_defect?; τ / δ coverage–accuracy; 4 kiểm nhiễm nền; giao diện ẩn cosine + anchors gần nhất; đợt A1 / A2; Hydro không làm thư viện LineVue |
| v0.1 | 2026-10-18 | Bản đầu — Andy #846–#849 (gợi ý nhãn bằng đặc trưng theo lớp; dùng hết nhãn Hydro TRAIN; OPN-09 anchors = ảnh mẫu); nối PA-015 (CT-031) |
