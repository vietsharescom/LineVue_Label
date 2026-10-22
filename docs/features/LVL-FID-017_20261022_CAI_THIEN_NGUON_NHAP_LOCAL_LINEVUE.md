# LVL-FID-017 — Thực hiện cải thiện nguồn nháp LineVue: GPT S2 làm nháp chính · bản đồ bất thường sửa đúng bản chất · gom nhãn → Stage 2 RF-DETR một lớp · thước độc lập chấm một lần
ID: LVL-FID-017 | Version: v0.3 | Status: DRAFT | Date: 2026-10-22
Truy vết: 3 slide James (Stage 1 → Stage 2, model pre-label riêng) → **SRS-ST1-001 / 002 / 003 / 004** (lô, VLM / GPT tìm vật, SAM 3, người sửa) · **SRS-ST2-001** (train trên nhãn đã duyệt) · **SRS-CS-002 / 003 / 004** (gold do người, không train, chấm mọi model) · **SRS-CS-005 / 007 / 008** (tìm vật box, SAM 3 từ box, chấm nháp trên gold) · [LVL-RPT-024](../records/reports/LVL-RPT-024_20261022_TONG_HOP_CAI_THIEN_MODEL_LOCAL_LINEVUE/README.md) §0 / §7 (lộ trình V1–V7) · [LVL-CONS-039](../records/consultations/LVL-CONS-039_20261022_LINEVUE_CAI_THIEN_MODEL_LOCAL_REQUEST.md) §3 (vòng 1: Pilot · Grok · GPT) + §2b (Pilot phản biện FID v0.1) + §2c (GPT phản biện FID v0.1 — REVISION_REQUIRED, 5 P0 + 10 P1) · [FID-008](LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) v1.2 §3.10 · [FID-013](LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) (bản đồ bất thường) · [FID-016](LVL-FID-016_20261018_CLASS_CARD_ONTOLOGY_2_TANG.md) (taxonomy tạm) · QĐ 36 (LineVue được gửi GPT) · Andy #1418 / #1419 / #1420
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/gpt_region.py` (mới) · `src/lvl/anomaly_region.py` (mới) · `src/lvl/fuse.py` (mới) · `src/lvl/split_audit.py` (mới) · `src/lvl/pipeline.py` (`make_source` + 2 loại nguồn) · `src/lvl/sam3_run.py` (chế độ cắt) · `src/lvl/data_roles.py` + `gold.py` + `region_score.py` (phần gold / chấm — **quy định ở FID-008 v1.3**, §3.6) · `scripts/gold_sample_size.py` (mới) · test `tests/test_lvl_*.py` tương ứng

> **Quan hệ với FID khác (một nơi quy định một việc):** FID-017 quy định **nguồn nháp + Stage 2 + các phép đo cải thiện + quyền chạy nguồn**. Mọi luật về **vai trò dữ liệu, gold_final, khoá cấu hình, cổng, so sánh chính** ở **FID-008** — §3.6 chỉ liệt kê thay đổi FID-008 cần có (→ **FID-008 v1.3, Andy duyệt riêng**). **F7 (mọi việc chấm gold_final) không được chạy trước khi FID-008 v1.3 APPROVED.** Bản đồ bất thường kế thừa cài đặt FID-013 / EXP-031 (không đổi model, chỉ đổi kho + ngưỡng + cách lấy vùng).

## 0. Trạng thái triển khai từng phần (theo CONS-039 §2c — duyệt và code **theo phần**, không cần đợi gold)
| Phần | Được bắt đầu khi | Ghi chú |
|---|---|---|
| F0 kiểm phân tách dữ liệu | FID-017 APPROVED | **làm trước F3 / F6 / F7** (P0-04) |
| F1 ước cỡ gold | FID-017 APPROVED | CPU; là **phân tích độ nhạy**, không phải power analysis xác nhận |
| F2 nguồn GPT S2 | FID-017 APPROVED | code + test bằng **fixture / cache** (không gọi API trong test); gọi API thật chỉ khi Andy duyệt lô + tiền |
| F3 bản đồ đã sửa | F0 xong (phân tách khoá) | README EXP Andy duyệt trước khi chạy |
| F4 gộp nguồn | luật ghép trùng §3.4 chốt | |
| F5 SAM 3 M0–M4 | FID-017 APPROVED | code + test hình học trước; đo cần README EXP |
| F6 Stage 2 | F0 xong + nhãn âm đã audit | mốc ~56 nhãn chỉ là chạy thử đường ống |
| F7 gold_final | **FID-008 v1.3 APPROVED** | chưa cho phép chấm final trước đó |

## 1. Mục tiêu
Đưa LineVue từ "local thua GPT xa (F1 0,19 vs 0,44, chưa có model riêng)" sang **một vòng Stage 1 → Stage 2 chạy thật**: GPT S2 (± bản đồ bất thường đã sửa) làm nháp → người sửa trong CVAT → gom nhãn một lớp `defect` → train **RF-DETR Small chạy local** → so **một so sánh chính đã khoá trước** trên thước độc lập (các nhánh khác là thăm dò). Không tối ưu Qwen zero-shot thêm.

## 2. Phạm vi
**Làm**
| Mã | Phần | Từ RPT-024 |
|---|---|---|
| F0 | **Kiểm + khoá phân tách dữ liệu** theo lượt quay / nhóm vật lý / ảnh gần trùng; cờ `SPLIT_UNVERIFIED` | (mới — CONS-039 P0-04) |
| F1 | Ước cỡ gold độc lập (phân tích độ nhạy, CPU) | V1 |
| F2 | Nguồn nháp **GPT S2** cho lô mới (API, `.jsonl` vùng → `StoredRegionSource`) | V4 |
| F3 | Nguồn nháp **bản đồ bất thường đã sửa**: kho ảnh lành B0 / B1 / B2, ngưỡng hiệu chỉnh **riêng từng nguồn**, ảnh lành được 0 đề xuất | V2 |
| F4 | **Gộp nguồn** S2 + bản đồ cho CVAT (luật ghép trùng rõ, giữ nguồn từng box, nhánh không gợi ý) | V4 |
| F5 | **SAM 3 chế độ cắt** M0–M4, đo có kiểm soát | V3 |
| F6 | **Stage 2 một lớp** `defect`: RF-DETR Small trên nhãn đã duyệt, mốc đường học | V4 |
| F7 | Thay đổi FID-008 → v1.3 (gold độc lập, so sánh chính khoá trước, vùng ignore, cổng) | V5 |
**Không làm:** thêm cấu hình Qwen zero-shot · EfficientAD / SimpleNet / UniAD (FID / EXP sau, cần duyệt cài + licence — V6) · nhãn 7 lớp cho Stage 2 (chỉ `defect` tới khi có định nghĩa chuyên gia — V7) · train trên gold / `hold` · tuyên bố "local ≈ GPT" từ gold v1 · nhánh hình học / chu kỳ sợi cho spaced strand (chờ ≥ 20–30 ví dụ chuyên gia) · đổi cấu hình GPT S2 đã đo mà không ghi phiên bản mới.

## 3. Cách làm
### 3.0 F0 — phân tách dữ liệu và quyền chạy (`src/lvl/split_audit.py`, CPU) — CONS-039 P0-04
- **Hiện trạng (V0, `projects/linevue/manifest.json`, 22/10):** 2.241 ảnh · **18 lượt quay** (`run`) · 693 nhóm (`group_id`) · `dhash` có · `independence_status`: **estimated 2.002 · unknown 239** — **chưa ảnh nào "verified"**.
- **Khoá manifest vai trò** (một tệp, hash vào sổ): `train_fit` · `normal_bank` (B0 / B1 / B2) · `normal_calibration` · `gold_dev` · `hold` (→ `gold_final`) · `test`. Mỗi ảnh đúng **một** vai trò.
- **Luật không giao nhau**, kiểm bằng code, theo **3 tầng**: (1) không cùng `run` giữa {`normal_bank`, `normal_calibration`} và {`gold_dev`, `gold_final`} — hoặc nếu số lượt quay không đủ thì không cùng `group_id` **và** không có cặp ảnh gần trùng (`dhash` Hamming ≤ ngưỡng ghi trước, mặc định 6); (2) `normal_bank` ∩ `normal_calibration` = ∅ theo `group_id` (chống tự khớp); (3) `train_fit` ∩ gold theo `group_id` + `dhash`.
- **Cờ `SPLIT_UNVERIFIED`:** bật khi còn ảnh `independence_status = unknown` trong vai trò đánh giá, hoặc luật tầng (1) phải lùi về `group_id` + `dhash` (chưa xác minh bằng mắt). Khi cờ bật: kết quả **không được gọi là "đánh giá độc lập"** — báo cáo ghi "SPLIT_UNVERIFIED"; cổng "vượt GPT" trả **INCONCLUSIVE**.
- **Quyền chạy nguồn (CONS-039 §2c):** mọi nguồn nháp (GPT, bản đồ, RF-DETR) có hai quyền tách biệt: **`TRAIN_DRAFT`** — chỉ ảnh `train_fit` (tạo nháp Stage 1) · **`EVAL_LOCKED`** — chỉ ảnh `gold_final`, chỉ trong **một sự kiện chấm đã khoá** (FID-008 v1.3), cấu hình = hash đã khoá. Ngoài hai quyền đó → `blocked`. `gold_dev` dùng quyền `DEV_EXPLORE` (đã có — FID-008 §3.10a).

### 3.1 F1 — ước cỡ gold (`scripts/gold_sample_size.py`, CPU) — **phân tích độ nhạy**, CONS-039 P0-03
- Đầu vào: dự đoán đã lưu trên gold v1 (S2; S2 + bản đồ top 1 / top 3) + `region_score` ghép 1-1 @0,3 + `group_id` / `run`.
- Xử lý: bootstrap cặp theo cụm (nhóm; và theo `run`) ở cỡ 30 / 50 / 80 / 120 / 150 ảnh, **lưới giả định** — hiệu ứng thật ΔF1 ∈ {0,02; 0,05; 0,10; 0,135} × hệ số tương quan trong cụm (ICC) ∈ {thấp; như gold v1; cao} → độ rộng KTC 95 % của ΔF1 + tỉ lệ KTC không chứa 0.
- **Không** dùng làm căn cứ bảo đảm số mẫu final: phương sai gold v1 lệch nguồn. Dùng để (a) chọn cỡ **pilot độc lập** (§3.6 mục 6), (b) đọc rủi ro INCONCLUSIVE.
- **Luật cỡ mẫu gold_final khoá trước khi xem kết quả final:** cỡ = lớn hơn của {cỡ đã ghi trước theo F1 ở giả định ΔF1 = 0,05, ICC như pilot} và {cỡ Andy làm được}; nếu nguồn lực không đủ → chấp nhận **INCONCLUSIVE**, không hạ ngưỡng.

### 3.2 F2 — nguồn nháp GPT S2 (`src/lvl/gpt_region.py`)
- **Đúng cấu hình S2 đã đo, lấy từ bản ghi lần chạy (CONS-039 P1-01), không suy từ tên:** model / endpoint / tham số đọc từ `runs/LVL-EXP-038/gpt_crop.jsonl` + RUN_INFO EXP-038 (V0 22/10: **`model = gpt-6.1-sol` ở 50 / 50 lượt, `temperature` không đặt**) + `detail` + nguyên văn prompt EXP-037 A-box (sha256) + `prep` (dải cáp từ mask cáp S0 → xoay dọc → phóng ×2). Mọi trường này vào `meta` + `config_hash`. Đổi bất kỳ trường nào → **phiên bản cấu hình mới** (`S2.v2` …), không gọi là S2.
- Xử lý: parse `bbox_2d` 0–1000 → quy về ảnh gốc → `region.postprocess` (lọc ≥ 90 % dải + NMS 0,5) → `.jsonl` vùng `_region` (khuôn `region.to_drafts`) → `StoredRegionSource` → SAM 3 (§3.5).
- Mỗi box: `proposal_rank` = thứ tự trong câu trả lời (1 = đầu) + `label` GPT (tham khảo, không phải lớp). **Không có điểm tin cậy** (V0: câu trả lời chỉ `bbox_2d` + `label`) → `score = null`, `score_kind = gpt_rank`. "Confidence tự báo" = biến thể khác, chỉ đo trong EXP riêng.
- Mỗi lượt ghi `image_sha256`, `prep_hash`, token vào / ra, chi phí ước, câu trả lời thô; **cache theo khoá** (ảnh + `config_hash`) → chạy lại không gọi API.
- Quyền: `TRAIN_DRAFT` / `EVAL_LOCKED` (§3.0). Tiền ~0,30 USD / 50 ảnh (V0 EXP-038); `cost_cap_usd` mỗi lô, vượt → dừng; **Andy duyệt từng lô** (L4).

### 3.3 F3 — bản đồ bất thường sửa đúng bản chất (`src/lvl/anomaly_region.py`) — chỉ sau F0
- **Model không đổi:** DINOv2-small kNN (cả khung, AUROC 0,845 EXP-031) + PatchCore WRN50 (ô cáp); AnomalyCLIP = **đối chứng** zero-shot (không vào nháp mặc định).
- **Kho ảnh lành:** `B0` = 526 ảnh nhãn khách "good" (giữ độ đa dạng) · `B1` = ảnh **Andy xác minh lành** từ audit ngẫu nhiên phân tầng theo `run` — **mục tiêu 100 / 526** (tối thiểu 60; tới 150 nếu FP / ảnh Good dao động lớn — CONS-039 R8); nhãn mới `verified_good` vào sổ, không sửa nhãn khách · `B2` = B1 + bỏ patch ngoại lai (ngưỡng ghi trước; chỉ thí nghiệm). **Không mặc định B1** khi audit xong — chọn theo đánh đổi recall–FP trên dev (CONS-039 §2c: B1 nhỏ có thể thiếu biến thể ánh sáng / cáp).
- **Tập hiệu chỉnh `normal_calibration`:** ảnh lành đã xác minh **khác nhóm** với kho (F0 tầng 2) — chống điểm thấp giả do tự khớp.
- **Ngưỡng (hai tầng, riêng từng nguồn — CONS-039 P1-03):** (1) **ngưỡng ảnh** trên điểm lớn nhất / thành phần liên thông của ảnh, hiệu chỉnh để tỉ lệ ảnh lành có ≥ 1 đề xuất (FPR ảnh) trên `normal_calibration` ≈ mục tiêu ghi trước (mặc định 0,20); ảnh dưới ngưỡng → **0 đề xuất**; (2) **ngưỡng ô** = phân vị `q` điểm ô ảnh lành (mặc định 99,5) để vẽ vùng; sau đó **top K / ảnh** (mặc định 3) theo điểm.
- **Vùng → box:** nối ô vượt ngưỡng trong mask cáp → box → bộ lọc dài ≥ 0,6 nhịp cáp là **biến thể bật / tắt** (CONS-039 P1-04 — có thể loại vết nhỏ), báo recall theo cỡ vết; không khoá trước khi có số → (tuỳ F5) làm sát box.
- Đầu ra `.jsonl` `_region`, `score_kind = anomaly_<nguồn>`, `score` = điểm vùng, `meta`: `bank_id` (+ hash danh sách ảnh), `calib_id`, ngưỡng ảnh, `q`, `K`, `length_filter`, hash bản đồ.
- **Phép đo (EXP mới, README Andy duyệt):** B0 / B1 / B2 × {phân vị / ảnh (cũ), hai tầng} × {lọc dài bật / tắt} trên gold v1 (**dev**, lệch nguồn) → FP / ảnh Good, FPR ảnh trên `normal_calibration` **và** tập ảnh lành kiểm riêng, recall@K, recall theo cỡ, P / R / F1 tìm vùng; chọn trên dev, **không** tuyên bố thắng.
- **Luật dừng (CONS-039 R9; Andy chốt Q9):** một vòng duy nhất; nếu cấu hình tốt nhất không đạt đồng thời (a) FP / ảnh Good giảm ≥ 50 % so B0 + phân vị / ảnh và (b) recall@3 trên vết **không** do bản đồ đề xuất (60 vết có GPT + 2 vết người trong gold v1) không giảm quá 0,05 → **dừng** tối ưu bản đồ; bản đồ chỉ còn gợi ý phụ trong CVAT (F4), không thêm vòng cho tới gold_final.

### 3.4 F4 — gộp nguồn cho CVAT (`src/lvl/fuse.py`)
- Giữ **toàn bộ** box S2; thêm box bản đồ **không trùng** S2, tối đa `K_add` / ảnh. **Luật trùng (CONS-039 P1-05)** — box bản đồ `a` coi là trùng box S2 `s` khi **một trong**: IoU(a, s) ≥ 0,3 · diện tích giao / diện tích nhỏ hơn (IoA) ≥ 0,5 (box này nằm trong box kia) · khoảng cách tâm ≤ 0,5 × cạnh ngắn của box nhỏ hơn **và** cùng hướng trục dài (vết mảnh, box lỏng). Ngưỡng ghi trước; test ca "cùng vết gold, hai box không chồng".
- `K_add` **không** cố định 2: đo `K_add ∈ {0, 1, 2, 3}` trên dev (CONS-039 §2c), chọn theo F1 + FP / Good + số gợi ý / ảnh; ghi giá trị chọn vào cấu hình.
- Mỗi box: `sources` + `merged_from`; CVAT nhận `vung_nghi` (FID-008 §3.10c); **tên nguồn không hiện trong CVAT**.
- **Quy TP theo nguồn (CONS-039 R3):** sau `pull`, nối nhãn đã duyệt về box nháp (IoU ≥ 0,5 với box nháp trước sửa, hoặc luật trùng trên) → `origin ∈ {S2, anomaly_dinov2, anomaly_patchcore, S2+anomaly, human_added}` + thao tác (ACCEPT / EDIT / DELETE / ADD); báo cáo lô: nhãn giữ theo nguồn, vết người thêm.
- **Nhánh không gợi ý (CONS-039 P1-06):** `blind_fraction` (mặc định 20 %) ảnh lô vào CVAT **không có nháp** (`EmptySource`); gán **ngẫu nhiên theo nhóm** (`group_id`, seed ghi trước), ghi danh sách gán; báo **riêng hai nhánh**: số nhãn / ảnh (yield), thời gian sửa / ảnh, vết thêm / ảnh.

### 3.5 F5 — SAM 3 chế độ cắt (`sam3_run.py`, tham số `prep.sam3_mode`)
| Mã | Chế độ — biến đổi chính xác (CONS-039 P1-07) |
|---|---|
| M0 | cả khung; bộ xử lý tự ép về 1008² không giữ tỉ lệ (K6) — hiện tại |
| M1 | crop chữ nhật quanh box (lề 1×) → resize thẳng về 1008² (không giữ tỉ lệ) — tái lập kết quả 0,62 |
| M2 | crop **vuông** cạnh `s = max(6 × cạnh dài box, 256)` tâm tại tâm box (dịch vào trong nếu chạm mép) → phóng hệ số `k = 1008 / s` giữ tỉ lệ → **letterbox** đệm xám tới 1008² (đệm `p`) → prompt box biến đổi bằng **cùng ma trận affine** `A = scale(k) ∘ translate(−crop_origin) + pad(p)` |
| M3 | như M2 với `s = max(3 × cạnh dài box, 256)` |
| M4 | như M2 nhưng **không** đưa ảnh đã letterbox cho bộ xử lý tự resize: tự tạo tensor 1008² + truyền `original_sizes` / `reshaped_input_sizes` khớp, prompt box tính trực tiếp bằng `A` — kiểm lỗi do bộ xử lý biến đổi toạ độ lần hai |
- Mask trả về → biến đổi ngược `A⁻¹` (bỏ đệm → chia `k` → cộng `crop_origin`) → dán vào khung gốc. **Test:** box / mask hình học tổng hợp (hình chữ nhật, đường chéo mảnh) đi `A` rồi `A⁻¹` lệch ≤ 1 px **ở cả bốn góc box và từng pixel biên mask**, cho cả ca chạm mép ảnh.
- Phép đo: **cùng ảnh, cùng box** (box gold v1 + box GPT S2) cho mọi chế độ; xác nhận lại 0,71 vs 0,62 là cùng ảnh / box / luật ghép trước khi so. Báo **hai tách bạch**: (a) chất lượng mask **có điều kiện trên box đúng** (mask IoU / Dice theo cỡ + lớp); (b) **end-to-end** (vết tìm được sau mask). Mask IoU cao không có nghĩa tìm được nhiều vết hơn.
- Không đổi mặc định trước khi có số; chọn chế độ → `prep` + `CONFIG_LOCKED`. Biến thể chọn mask theo `iou_scores` (multimask) đo kèm.

### 3.6 F7 — thay đổi FID-008 cần có (→ FID-008 v1.3; Andy duyệt riêng; **F7 không chạy trước khi duyệt**)
1. **Gold độc lập — giao thức (CONS-039 P0-01):** chọn ảnh theo F0 (khác `run` / nhóm với train, kho, hiệu chỉnh, dev), danh sách + tiêu chí khoá trước · **`blind_v1`**: Andy vẽ một lớp `defect`, không thấy đề xuất, độ phân giải gốc + zoom — bất biến · **`assisted_v1`**: trợ lý ngoài cuộc so (RF-DETR / Mask2Former train trên dataset công khai) đưa ứng viên, Andy xét **không thấy tên nguồn**; lưu riêng: ứng viên, nguồn, quyết định giữ / bỏ từng ứng viên · **gold chính thức = bản đã phân xử (`adjudicated_v1`)** theo **rubric khoá trước**; **chấm trên cả `blind_v1` và `adjudicated_v1`** (độ nhạy) và báo cả hai · **chuyên gia** (James / người được James chỉ định) xác nhận mẫu bất đồng và vùng khó khi có thể; không có → ghi giới hạn.
2. **So sánh chính khoá trước (CONS-039 P0-02):** `CONFIG_LOCKED` ghi **một so sánh chính** = một nhánh local chính vs **GPT S2** (Q11) + chỉ số chính (ΔF1 tìm vùng @0,3) + luật quyết; mọi nhánh khác trong bộ là **thăm dò** (báo kèm, hiệu chỉnh nhiều phép so bằng Holm nếu muốn đọc ý nghĩa). **Cấm** "chấm nhiều nhánh rồi chọn nhánh F1 cao nhất làm phép thử xác nhận". Chấm cả bộ **một lần**; nhánh ngoài bộ / lần 2 → `GOLD_DOWNGRADED` (sửa P28 + test).
3. **Vùng ignore và luật ghép (CONS-039 P1-09):** mỗi vết `certainty ∈ {sure, unsure}`. Thứ tự chấm: (i) ghép 1-1 dự đoán ↔ vết `sure` (Hungarian, IoU ≥ 0,3) → TP / FN như cũ; (ii) dự đoán **chưa ghép** có IoA với một vùng `unsure` ≥ 0,5 → **bỏ qua** (không TP, không FP); (iii) dự đoán chưa ghép còn lại → **FP** (kể cả chạm một phần vùng `unsure` < 0,5); (iv) vùng `unsure` không bao giờ là FN. `unsure` chỉ dùng khi **không thể xác định là lỗi** theo rubric — không dùng cho "khó tìm".
4. **spaced strand (CONS-039 P0-05 — đổi so v0.2):** **giữ trong thước tìm vùng chính** với mọi vết đã xác minh theo rubric (không đổi mẫu số sau khi xem kết quả); chỉ vùng không xác định được là lỗi mới là `unsure` theo luật khoá trước. Báo thêm: recall riêng spaced strand + **phiên bản độ nhạy loại lớp này** (ghi rõ là phụ).
5. **Cổng:** GP5 giữ (P ≥ 0,5, R ≥ 0,3, KTC hiện hành, INCONCLUSIVE chặn `push`). **"Vượt GPT"** = so sánh chính: ΔF1 > 0 trên `adjudicated_v1`, KTC 95 % cặp (bootstrap theo cụm F0) không chứa 0, FP / ảnh Good không tăng quá ngưỡng ghi trước, `SPLIT_UNVERIFIED` tắt; thiếu bất kỳ điều kiện → INCONCLUSIVE. Stage 2 **train được** trước cổng; chỉ việc dùng làm nguồn nháp chính thức mới qua cổng.
6. **Cỡ:** theo luật §3.1; pilot `blind_v1` 30–50 ảnh để ước phương sai / ICC (pilot **không** dùng cho so sánh chính nếu đã xem kết quả nguồn trên nó), ≥ 20 % ảnh lành đã xác minh.

### 3.7 F6 — Stage 2 một lớp (`stage2_rfdetr.RFDetrBoxAdapter`, có sẵn) — chỉ sau F0
- Lớp `defect` (giữ lớp gốc trong nhãn để dùng sau).
- Dữ liệu: chỉ **nhãn người đã duyệt** (ACCEPT / EDIT / ADD) từ lô Stage 1. **Ảnh âm** = chỉ ảnh **người đã rà toàn ảnh và xác nhận không có vết** (thao tác "không vết" trong CVAT hoặc `verified_good`) — **cấm** lấy ảnh "model không ra box" làm âm (CONS-039 §2c). Không gold / `hold` / `normal_calibration` / nháp chưa sửa. Chia train / valid theo `run` / `group_id` (F0).
- Cấu hình 6 GB: RF-DETR Small, độ phân giải mặc định, batch nhỏ + mixed precision + gradient accumulation; hash trọng số + manifest (P4).
- **Mốc đường học** (đo, không cam kết) — mỗi mốc báo **số box · số ảnh · số `run` · số ảnh âm đã audit · số box lớp khó (spaced strand, vết mờ) · nguồn nhãn (`origin`)** (CONS-039 P1-08): ~56 (**chạy thử đường ống**: loss giảm hợp lý, suy luận trả box đúng toạ độ, không OOM, không rò — **không** yêu cầu F1) · 150–250 · 400–600 · 800–1.200; mỗi mốc 1 seed, chấm **gold_dev** (ghi "dev").
- Dự đoán → `.jsonl` → `StoredStage2Source` (có sẵn; cần `DRAFTS_ENABLED` hoặc `trial`); quyền `TRAIN_DRAFT` / `EVAL_LOCKED`.

### 3.8 Thứ tự
1. Tuần 1: F0 · F1 · F7 → viết FID-008 v1.3 · V7 hỏi James · README EXP cho F3 / F5 · Andy audit kho (B1 + `normal_calibration`) · F2 code + test fixture → lô Stage 1 đầu trên `train_fit` có dương + âm (Andy duyệt tiền).
2. Tuần 1–2: F3 (một vòng) · F5 · F4 (`K_add` trên dev) · Andy sửa lô (hai nhánh có / không gợi ý) → nhãn.
3. Tuần 2: F6 mốc ~56 (chạy thử) → 150–250 · pilot `blind_v1` 30–50 ảnh (sau FID-008 v1.3).
4. Tuần 3: khoá **so sánh chính** + nhánh thăm dò → chấm **một lần** → keep / reject / INCONCLUSIVE.

## 4. Tiêu chí đạt (kiểm thử được; chốt trước khi code)
| # | Phần | Đạt khi (mỗi dòng = ít nhất một test tự động hoặc một bảng số kiểm được) |
|---|---|---|
| T0 | F0 | manifest vai trò: mỗi ảnh đúng một vai trò (test) · luật 3 tầng: dữ liệu giả có cặp cùng `run` / cùng nhóm / gần trùng `dhash` qua ranh giới → **chặn** (3 test âm) · còn ảnh `unknown` trong vai trò đánh giá → `SPLIT_UNVERIFIED` bật, cổng "vượt GPT" trả INCONCLUSIVE (test) · quyền: nguồn chạy ảnh ngoài `TRAIN_DRAFT` / `EVAL_LOCKED` → `blocked`; `EVAL_LOCKED` với hash khác hash khoá → `blocked` (test) |
| T1 | F1 | cùng seed → cùng số (test) · báo đủ lưới ΔF1 × ICC × 5 cỡ (kiểm khoá JSON) · dữ liệu giả có Δ biết trước: tỉ lệ KTC không chứa 0 tăng đơn điệu theo cỡ (test) · tệp kết quả ghi rõ "sensitivity — không phải power xác nhận" |
| T2 | F2 | parse + quy toạ độ trên **fixture câu trả lời** (gồm `[]`, 1 box, nhiều box, JSON hỏng) đúng từng box (test) · `proposal_rank` 1..n đúng thứ tự, `score = null` (test) · chạy lại cùng khoá đọc **cache**, API giả đếm 0 lượt gọi (test) · vượt `cost_cap_usd` → dừng trước lượt gọi (test) · `config_hash` đổi khi đổi model / prompt / `prep` / `detail` (test) · không test nào gọi API thật |
| T3 | F3 | kho ∩ `normal_calibration` = ∅ theo nhóm; kho / hiệu chỉnh ∩ gold = ∅ theo F0 (test âm) · B0 + phân vị / ảnh tái lập box EXP-038 S3 / S4 trên 50 ảnh dev (khớp tuyệt đối) · với ngưỡng hai tầng: **FPR ảnh trên tập ảnh lành kiểm riêng ≤ mục tiêu + 0,10** (mặc định ≤ 0,30) **và** recall@3 (vết không do bản đồ đề xuất) ≥ B0 + phân vị / ảnh − 0,05 — báo bảng; không đạt → luật dừng §3.3 |
| T4 | F4 | luật trùng: ca IoU < 0,3 nhưng IoA ≥ 0,5 / tâm gần cùng hướng → coi trùng (test 3 ca) · S2 giữ 100 %; box thêm ≤ `K_add` (test) · CVAT task không chứa tên nguồn (test) · gán `blind_fraction` ngẫu nhiên theo nhóm, tái lập theo seed, danh sách gán lưu (test) · sau `pull`: box giữ → `origin` đúng, box người vẽ → `human_added` (test lô giả) · báo cáo lô có yield + thời gian hai nhánh |
| T5 | F5 | biến đổi `A` / `A⁻¹` lệch ≤ 1 px ở 4 góc box + biên mask, gồm ca chạm mép (test hình học M1–M4) · M0 tái lập mask hiện tại trên 5 ảnh (khớp tuyệt đối) · `sam3_mode` + tham số trong `meta` (test) · bảng đo tách "có điều kiện trên box đúng" và "end-to-end" |
| T6 | F6 | manifest train không chứa gold / `hold` / `normal_calibration` (test âm P9) · ảnh âm chỉ từ ảnh có xác nhận "không vết" (test: ảnh không box nhưng chưa rà → bị loại) · chia train / valid không chung `run` / nhóm (test) · mốc ~56: train 1 seed xong trên 6 GB, loss giảm, box suy luận đúng toạ độ trên 3 ảnh kiểm, không OOM · báo đủ 6 đại lượng mốc |
| T7 | F7 | (theo FID-008 v1.3) chấm bộ nhánh một lần, ghi đủ; nhánh ngoài bộ / lần 2 → `blocked` trừ khi `GOLD_DOWNGRADED` (test) · `CONFIG_LOCKED` thiếu so sánh chính → `blocked` (test) · luật ignore (i)–(iv): dự đoán IoA ≥ 0,5 vào `unsure` không FP, IoA < 0,5 là FP, `unsure` không FN (4 test) · spaced strand nằm trong mẫu số chính (test) · chấm trên cả `blind_v1` và `adjudicated_v1` (test) |
| T8 | chung | toàn bộ test hiện có xanh · check_docs 0 · mọi artifact (cache GPT, bản đồ, kho, manifest, trọng số) có hash trong `meta` / sổ, chạy lại kiểm hash khớp |
**Kết quả cải thiện (không phải tiêu chí code):** báo theo FID-008 cổng GP5 / so sánh chính trên `adjudicated_v1` (+ độ nhạy `blind_v1`); thiếu bằng chứng → **INCONCLUSIVE**, không hạ ngưỡng.

## 5. Test / phép đo
- Test mới: `test_lvl_split_audit.py` (T0) · `test_lvl_gpt_region.py` (T2, fixture + API giả) · `test_lvl_anomaly_region.py` (T3) · `test_lvl_fuse.py` (T4) · `test_lvl_sam3_modes.py` (T5) · bổ sung `test_lvl_data_roles.py` / `test_lvl_region_score.py` / stage2 (T6–T7).
- Phép đo: EXP mới cho F3 và F5 (README trước, Andy duyệt, không GPU trước khi duyệt) · F6 mốc ghi README EXP Stage 2 LineVue · lượt chấm một lần ghi README EXP gold_final (sau FID-008 v1.3).
- Báo cáo tuần theo AIMS §15: tách số **dev** / số **độc lập**; ghi `SPLIT_UNVERIFIED` khi bật.

## 6. Rủi ro + câu hỏi cho Andy
| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Duyệt FID-017 v0.3 **theo phần** (§0) + viết FID-008 v1.3 theo §3.6? | **Duyệt; làm F0 + F1 ngay (CPU), F2 / F5 code + test (không gọi API / GPU)** |
| Q2 | Tiền GPT lô Stage 1 (~0,30 USD / 50 ảnh): trần mỗi lô? | **Lô đầu 100 ảnh `train_fit` (~0,60 USD), trần 1 USD / lô, Andy duyệt từng lô** |
| Q3 | Lô đầu: cỡ, tỉ lệ, lượt quay? | **100 ảnh, ~70 nhãn khách anomaly + 30 good, trải ≥ 5 `run`, không chung `run` với gold / hold** |
| Q4 | Công Andy: audit kho + hiệu chỉnh 100 + ~40 ảnh (~1,5–2 giờ) · sửa lô 100 ảnh (~1 giờ, V3 theo b001 ~35 s / khung) · pilot gold mù 30–50 ảnh (~2–3 giờ)? | **Theo thứ tự, trải tuần 1–2** |
| Q5 | `blind_fraction` 20 % (ngẫu nhiên theo nhóm) — chấp nhận công + ít nhãn hơn? | **Có** |
| Q6 | spaced strand — **đổi so v0.2:** giữ trong thước chính theo rubric, báo thêm độ nhạy loại lớp này? | **Có** (CONS-039 P0-05); gửi câu hỏi James (V7) |
| Q7 | Stage 2 một lớp `defect` trước? | **Có** |
| Q8 | Trợ lý gold bước 2 = RF-DETR / Mask2Former train trên dataset công khai? | **Có** |
| Q9 | Luật dừng nhánh bản đồ (FP / Good −50 %, recall@3 không giảm quá 0,05, một vòng)? | **Đồng ý** |
| Q10 | B1 mục tiêu 100 ảnh (60–150)? | **Có** |
| Q11 | **So sánh chính** (CONS-039 P0-02): nhánh local chính vs GPT S2 là gì? (a) **S2 + bản đồ đã sửa** (sẵn sàng sớm) · (b) **RF-DETR LineVue** (chỉ khi đủ mốc 400–600 nhãn) | **(a) làm so sánh chính lượt đầu; RF-DETR là thăm dò cho tới khi đủ nhãn, khi đó mở lượt chấm mới trên gold mới** |
| Q12 | Rubric `sure` / `unsure` + FPR ảnh mục tiêu 0,20 cho F3 — chốt? | **Có; rubric viết cùng FID-008 v1.3** |
**Rủi ro:** định nghĩa lỗi chưa có · người duyệt sót có hệ thống · Stage 2 chép chỗ sót GPT · công gom nhãn lớn một người · ngưỡng không ổn định giữa `run` · kho B1 nhỏ · phân tách mới ở mức "estimated" (`SPLIT_UNVERIFIED`) — xem RPT-024 §8.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-22 | Theo GPT phản biện FID-017 v0.1 (CONS-039 §2c, **REVISION_REQUIRED** — Andy #1420 "cập nhật vào fid"): **§0 duyệt theo phần** · **F0 mới** — phân tách theo `run` / `group_id` / `dhash`, cờ `SPLIT_UNVERIFIED` (V0: independence estimated 2.002 / unknown 239), quyền `TRAIN_DRAFT` / `EVAL_LOCKED` (P0-04) · F1 = phân tích độ nhạy, lưới ΔF1 × ICC, luật cỡ khoá trước, chấp nhận INCONCLUSIVE (P0-03) · F2 cấu hình từ bản ghi lần chạy (V0 `gpt-6.1-sol` 50 / 50, temperature không đặt), test bằng fixture / cache (P1-01 / 02) · F3 tập hiệu chỉnh tách nhóm, ngưỡng hai tầng (ảnh + ô), lọc dài là biến thể, không mặc định B1 (P1-03 / 04) · F4 luật trùng IoU / IoA / tâm, `K_add` đo 0–3, gán không gợi ý ngẫu nhiên theo nhóm + báo hai nhánh (P1-05 / 06) · F5 biến đổi M0–M4 chính xác + test thuận / ngược, đo tách có điều kiện / end-to-end (P1-07) · F7 gold `blind_v1` / `assisted_v1` / `adjudicated_v1` + chấm độ nhạy cả hai (P0-01), **so sánh chính khoá trước** (P0-02), luật ignore (i)–(iv) (P1-09), **spaced strand giữ trong thước chính** (P0-05, đổi so v0.2), F7 không chạy trước FID-008 v1.3 · F6 ảnh âm chỉ từ ảnh đã rà, mốc báo 6 đại lượng, ~56 = chạy thử (P1-08) · §4 T0–T8 viết lại thành tiêu chí kiểm thử được · Q11 so sánh chính, Q12 rubric |
| v0.2 | 2026-10-22 | Theo Pilot phản biện FID-017 (CONS-039 §2b, Andy #1419): F2 `proposal_rank` (S2 không có điểm tin cậy) · F3 B1 100 ảnh (60–150) + luật dừng nhánh bản đồ · F4 quy TP theo nguồn sau `pull` · Q9, Q10 |
| v0.1 | 2026-10-22 | Bản đầu (Andy #1418 "viết fid thực hiện") — từ RPT-024 §7 + CONS-039 §3 |
