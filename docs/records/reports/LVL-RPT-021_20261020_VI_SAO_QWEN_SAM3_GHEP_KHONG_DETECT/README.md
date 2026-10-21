# LVL-RPT-021 — Vì sao Qwen + SAM 3 "chạy độc lập tốt" nhưng ghép vào pipeline (kể cả cắt / phóng dải cáp) lại không detect được — kiểm tra + phương án
ID: LVL-RPT-021 | Version: v0.4 | Status: DRAFT | Date: 2026-10-20
Truy vết: SRS-P1-002 / 005 / 006 · ADD-11a / 11b · Andy #1241 · [EXP-040](../../../../experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/README.md) (§4.3, CA-036, QĐ 80) · [EXP-038](../../../../experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md) (Gold LineVue v1, chấm ngược) · EXP-002 / 003 / 004 / 011 / 017 / 021 / 022 / 025 / 036 / 037 · [3 slide James](../../source/20261009_james_slides/all.jpg) slide 2 ô 8–9
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** | Số: **V0** = đọc từ tệp (script [phan_tich.py](phan_tich.py) → [results/phan_tich.json](results/phan_tich.json), không gọi model); README EXP trích dẫn = V0 của EXP đó

> **Mã RPT:** CT-044 từng ghi dự kiến "RPT-021" cho báo cáo Gold LineVue + phép chia nhưng chưa tạo — báo cáo đó sẽ lấy mã tiếp theo.

## 0. Tóm tắt một trang
| Câu hỏi | Trả lời (ngắn) |
|---|---|
| "Trước đây chạy độc lập tốt" — đúng không? | **Đúng với SAM 3, chưa đúng với Qwen.** SAM 3 tốt **khi được cho box tốt** (Hydro: box chuyên gia → mask mIoU 0,483; GPT box → 0,425). **Qwen chưa EXP nào detect tốt** trên LineVue (cao nhất trước đây F1 0,07 — EXP-036); trên Hydro F1 box gộp 0,30–0,33, 6 / 7 lớp ≤ 0,25. Cái "tốt" trước đây là **việc khác**: Qwen làm bộ trích đặc trưng phân biệt ảnh (EXP-022 AUROC 0,71, cấp ảnh), hoặc **GPT** (không phải Qwen) cắt cáp F1 0,44, hoặc 6 khung chẩn đoán chọn tay (17 / 30) |
| Ghép vào thì hỏng ở đâu? | **Không phải SAM 3** — SAM 3 làm đúng việc của nó: box cả cáp → mask cả cáp. Hỏng ở **đầu vào + cách hỏi Qwen + thước chấm**, chi tiết §3 |
| Cắt / phóng có tác dụng không? | **Có, rõ** — box cục bộ 4 → **92**; 54 / 92 box có tâm nằm trong vết thật (V0). Nhưng **3 thứ khác vẫn giết điểm**: (1) hỏi ép từng lớp → 208 / 300 box vẫn là cả dải cáp (Qwen "gật đầu"); (2) **sai tên lớp** — chỉ 12 / 54 box trúng vết có đúng lớp, mà thước E10 của EXP-040 chấm **có xét lớp, IoU 0,5**; (3) **recall thấp** — chỉ 34 / 188 vết được chạm |
| Số chấm 0,013 có so được với EXP-038 không? | **Không** — **khác thước**. EXP-038 chấm **không xét lớp, IoU 0,3**; EXP-040 chấm **xét lớp, IoU 0,5**. Chấm lại EXP-040 bằng thước EXP-038: Qwen cắt / phóng thô 0,09 → **lọc box cả cáp + gộp trùng 0,15** (P 0,31 R 0,10) = **gấp đôi Qwen tốt nhất trước đây (0,07)**, nhưng bằng **~1 / 3 GPT cắt cáp (0,44)** |
| Có lỗi code không? | Quy đổi toạ độ ảnh cắt → ảnh gốc: **đúng** (kiểm code + V0). **Phát hiện:** phóng "×2" thực ra chỉ **×1,6** vì giới hạn `max_pixels` 1.016.064 thu ảnh lại (710 × 2160 → 576 × 1728) → 1 token = **20 px** ảnh gốc, vết trung vị cạnh ngắn **42 px** → vết nhỏ chỉ ~2 token. Lỗi thiết kế (của Claude): ghép thẳng ảnh nguyên khung (CA-036), hỏi ép từng lớp, không lọc box cả cáp, chấm có xét lớp ở bước "tìm vùng" |
| Phương án | **GP1** đổi cách hỏi: 1 câu "tìm mọi vết" (không ép lớp) + lọc box cả cáp + gộp trùng; **tìm vùng trước, gán lớp sau** (người / ảnh mẫu FID-015) · **GP2** tăng độ phân giải hiệu dụng: chia dải cáp thành 2–3 ô, mỗi ô phóng (token ≤ ~10 px) · **GP3** GPT cắt cáp làm nguồn nháp so song song (số có sẵn, 0,44) · **GP4** chấm 2 thước (không lớp @ 0,3 cho "tìm vùng" + E10 có lớp) · **cổng trước CVAT**: chỉ đưa nháp cho Andy khi đạt ngưỡng Andy chọn trên Gold — §5 |

## 1. Câu hỏi của Andy (#1241, nguyên văn)
"yêu cầu báo cáo vì sao model qwen và sam 3 khi chạy độc lập trước đây tốt. nhưng khi ghép vào và cắt hình ... lại không detect được ... kiểm tra kỹ báo cáo cho phương án giải pháp"

## 2. Kiểm tiền đề — kết quả "chạy độc lập" trước đây (V0 từ README từng EXP)
| EXP | Model / việc | Dữ liệu | Kết quả | Có phải "detect tốt"? |
|---|---|---|---|---|
| 003 / 025 | **SAM 3** box → mask | Hydro | box chuyên gia → mask mIoU **0,483** (trần) · box gợi ý → 0,420; point → 0,271 | **Tốt — khi box đúng.** EXP-003: "SAM 3 không sửa được nháp Qwen; nút thắt là box Qwen" |
| 037 / 038 | GPT box → SAM 3 | Hydro | mask **0,425** ≈ trần | Tốt (box GPT) |
| 002 | Qwen 2B / 4B box zero-shot | Hydro 579 | F1 gộp 33,3 / 30,5 %; theo lớp 0–19 %, trừ welded 4B 48,9 | **Không** |
| 004 | Qwen point | Hydro gold | Recall 61,5 / 69,4 % nhưng F1 26 / 21 (43 % điểm thừa) | Không (thừa nhiều) |
| 011 | Qwen point / box → SAM 3 | Hydro gold | F1 ≤ 0,25 ở 6 / 7 lớp | Không |
| 017 | Qwen hỏi có lỗi không (cấp ảnh) | LineVue 296 | TPR 0,61 vs FPR 0,33 — "gần như không phân biệt" | Không |
| 021 | Qwen + SAM 3 vùng nóng | LineVue | vùng nóng nằm trên **nền**; AUROC 0,48 | Không |
| 022 | Qwen **đặc trưng** + kNN trên dải cáp | LineVue | AUROC cấp ảnh **0,71** | Khá — nhưng **cấp ảnh**, không phải box |
| 036 | Qwen 4B prompt mở | LineVue 20 ảnh | báo lỗi 20 / 20 ảnh; vết F1 **0,07** (thước EXP-038) | Không |
| 038 | **GPT** cắt cáp ×2 | Gold LineVue 50 | vết F1 **0,44** (P 0,77 R 0,31, không xét lớp, IoU 0,3) | **Tốt nhất** — nhưng là **GPT** |
| 040 §4.3 | Qwen 4B cắt / phóng (chẩn đoán) | 6 khung Andy chọn | box cục bộ 1 / 30 → **17 / 30**, trúng vết frame 1, 2, 7 | Lạc quan — khung chọn tay, chưa có đáp án |

**Kết luận §2:** ấn tượng "trước đây tốt" đến từ **SAM 3 khi có box tốt**, từ **GPT**, từ **Qwen ở việc cấp ảnh** (EXP-022), và từ **6 khung chẩn đoán chọn tay**. **Qwen zero-shot tìm box vết trên LineVue chưa bao giờ đạt** trong mọi EXP đã chạy. Khi ghép, mắt xích yếu nhất (box Qwen) quyết định cả chuỗi — SAM 3 chỉ tô theo box nhận được.

## 3. Ghép + cắt thì hỏng ở đâu (V0, [results/phan_tich.json](results/phan_tich.json); 50 ảnh Gold LineVue v1, 188 vết, hash `b1467104…`)
| | Nguyên khung (EXP-040 ô 3) | Cắt dải cáp + "phóng ×2" (QĐ 80) |
|---|---|---|
| Ảnh vào Qwen (trung vị, sau `max_pixels`) | 1344 × 736 | 576 × 1728 |
| Hệ số so ảnh gốc → **px ảnh gốc / token** | 0,68 → **47 px** | **1,6** (không phải 2) → **20 px** |
| Lượt / trả rỗng | 250 / 9 | 250 / 24 |
| Box: **cả cáp** / cục bộ | **237** / 4 | **208** / 92 |
| Box cục bộ có tâm nằm trong vết Gold (± 10 px) | 2 / 4 | **54 / 92** |
| … trong đó **đúng lớp** | 1 | **12 / 54** |
| IoU tốt nhất của box cục bộ: ≥ 0,5 · 0,3–0,5 · 0,1–0,3 · < 0,1 · 0 | 1 · 0 · 1 · 0 · 2 | 15 · 18 · 18 · 9 · 32 |
| Vết Gold được ≥ 1 box cục bộ chạm (recall thô, bỏ qua lớp) | 2 / 188 | **34 / 188 (18 %)** |
| Box cục bộ trên 5 ảnh Good (Andy) | 0 | 4 |
| Cạnh ngắn trung vị: box cục bộ / vết Gold | 200 / 42 px | 32 / 42 px |

**Năm nguyên nhân (xếp theo mức ảnh hưởng):**
1. **Độ phân giải hiệu dụng (CA-036)** — nguyên khung: 1 token ≈ 47 px > vết 42 px → Qwen không "thấy" vết, trả box cả cáp 237 / 241. Cắt / phóng đưa về 20 px → box cục bộ tăng 4 → 92. Nhưng "×2" bị `max_pixels` chặn còn ×1,6; vết nhỏ vẫn chỉ ~2 token.
2. **Hỏi ép từng lớp (5 câu / ảnh)** — câu hỏi "tìm vết loại X" khiến Qwen gần như luôn trả lời có; khi không thấy, nó trả **box bằng cả ảnh đầu vào** (= cả dải cáp): 208 / 300 box. Cùng một vết bị trả cho nhiều lớp (1 vết 4 tên — EXP-040 frame 2).
3. **Gọi tên lớp sai** — box trúng vết thì 42 / 54 sai lớp. Khớp phát hiện EXP-037: **cả GPT cũng không phân lớp được zero-shot**; "tìm vùng trước, phân lớp sau".
4. **Thước chấm khác nhau** — EXP-040 dùng E10 **có xét lớp, IoU 0,5** (đúng cho nhãn cuối, quá khắt cho bước "tìm vùng"); EXP-038 dùng **không xét lớp, IoU 0,3**. So 0,013 (EXP-040) với 0,44 (GPT EXP-038) là so khác thước. Cùng thước EXP-038:

| Nguồn (Gold LineVue v1, không xét lớp) | P @ 0,3 | R @ 0,3 | **F1 @ 0,3** | F1 @ 0,5 |
|---|---|---|---|---|
| Qwen 4B nguyên khung — thô | 0,02 | 0,02 | 0,02 | 0,01 |
| Qwen 4B cắt / phóng — thô | 0,07 | 0,11 | 0,09 | 0,04 |
| Qwen 4B cắt / phóng — gộp trùng (NMS 0,5) | 0,15 | 0,11 | 0,13 | 0,06 |
| **Qwen 4B cắt / phóng — lọc box cả cáp + gộp trùng** | **0,31** | 0,10 | **0,15** | 0,07 |
| Qwen 4B EXP-036 (prompt mở, 20 ảnh) | 0,12 | 0,05 | 0,07 | — |
| GPT nguyên khung (EXP-037) | 0,74 | 0,15 | 0,26 | — |
| **GPT cắt cáp ×2 (EXP-038 S2)** | **0,77** | **0,31** | **0,44** | — |

5. **Recall thấp + box lệch cỡ** — dù cắt, chỉ 18 % vết được chạm; box cục bộ nhỏ hơn vết (32 vs 42 px) và lệch → nhiều box có tâm trong vết nhưng IoU < 0,3 (54 tâm trúng → chỉ 19 TP @ 0,3).

**SAM 3 trong chuỗi:** nhận box nào tô theo box đó — box cả cáp → mask cả cáp (95–100 % ở nguyên khung; deposit / crushed giảm còn 31 / 50 % khi cắt). Không có bằng chứng SAM 3 làm hỏng thêm; nó không tự tìm được vết Qwen bỏ sót (giới hạn đã ghi ở EXP-003).

## 3b. Kiểm giả thuyết Andy #1250 — "vỡ điểm ảnh khi phóng / thu" và "lần đầu (nguyên khung, còn nền) tốt hơn" (V0, [phan_tich_2.py](phan_tich_2.py) → [results/phan_tich_2.json](results/phan_tich_2.json))
**So cùng 20 ảnh chung (20 ảnh EXP-036 ⊂ gold_andy, 62 vết), cùng thước (không xét lớp, ghép 1-1):**
| Lần chạy | Box (cả cáp) | F1 @ 0,3 thô (P / R) | F1 @ 0,3 lọc cả cáp + gộp (P / R) | F1 @ 0,5 lọc + gộp |
|---|---|---|---|---|
| **EXP-036 — lần đầu: nguyên khung, còn nền, 1 câu hỏi mở** | 26 (12) | **0,068** (0,12 / 0,05) | 0,026 (0,07 / 0,02) | 0,026 |
| EXP-040 — nguyên khung, hỏi từng lớp | 95 (93) | 0,038 (0,03 / 0,05) | 0,031 (2 box) | 0,031 |
| **EXP-040 — cắt + phóng ×2, hỏi từng lớp** | 119 (90) | **0,077** (0,06 / 0,11) | **0,148** (0,32 / 0,10) | **0,099** |
→ **Lần đầu không tốt hơn**: thô gần bằng (0,068 vs 0,077), sau khi lọc box cả cáp thì cắt / phóng hơn rõ (0,148 vs 0,026). Lần đầu ít box rác hơn vì **1 câu hỏi mở** (26 box) thay vì 5 câu ép lớp (95–119 box) — **cách hỏi** là khác biệt chính, không phải nền.

**Vỡ điểm ảnh:** dựng lại đúng ảnh Qwen nhận (cỡ khớp `resized_wh` đã lưu: 1344 × 736 và 576 × 1728) quanh vết crushed 46 × 44 px giữa khung — [figs/duong_di_anh.png](figs/duong_di_anh.png). Đường cắt → ×2 → bộ xử lý Qwen thu lại **so với** phóng 1 lần thẳng tới cùng cỡ: chênh trung bình **0,3 / 255**, 99 % điểm chênh ≤ **2 / 255** → **không vỡ điểm ảnh** (hai lần nội suy gần như trùng một lần). Vết trong ảnh Qwen nhận: nguyên khung **~32 × 31 px** · cắt / phóng **~73 × 70 px**. Giới hạn thật nằm ở **ảnh gốc mềm** (khung video, nén JPEG): phóng không thêm chi tiết, chỉ làm vết chiếm nhiều token hơn.

![Đường đi ảnh — gốc / nguyên khung Qwen nhận / cắt ×2 rồi thu / phóng 1 lần](figs/duong_di_anh.png)

## 3c. K6 — SAM 3 thu ảnh thế nào (V0, [k6_sam3_resize.py](k6_sam3_resize.py) → [results/k6_sam3_resize.json](results/k6_sam3_resize.json); CPU, bộ xử lý `Sam3TrackerProcessor` thật, `transformers` 5.14.1)
Ảnh thử có vạch màu ở mép trên / dưới + hình tròn ở giữa:
| Ảnh vào | Model nhận | Thu ngang × dọc | Hình tròn thành | Mép ảnh | Kết luận |
|---|---|---|---|---|---|
| 1920 × 1080 (nguyên khung — EXP-040) | 1008 × 1008 | **×0,525 × ×0,933** | elip rộng / cao **0,56** | còn (không đệm) | **ép méo** — bề ngang bị nén gần gấp đôi bề dọc: vết 42 px ngang chỉ còn ~22 px, cáp dọc bị bóp mảnh |
| 355 × 400 (ô cắt) | 1008 × 1008 | ×2,84 × ×2,52 | 1,13 | còn | ép méo nhẹ (ô gần vuông) |
→ SAM 3 **không giữ tỉ lệ, không letterbox**: ép thẳng về 1008 × 1008. Hệ quả cho EXP-040: SAM 3 trên nguyên khung nhìn ảnh bị nén ngang ~1,8 lần so với dọc. **Thiết kế EXP-041:** chạy SAM 3 trên ô cắt **gần vuông** (méo ≤ ~15 %), ghi `sam3.resize_mode = "squash_1008"` + tỉ lệ méo từng ô vào `meta` (FID-008 P24).

## 4. Kiểm code (V0)
| Chỗ kiểm | Kết quả |
|---|---|
| Quy đổi toạ độ ảnh cắt → ảnh gốc (`exp040._ask`, `vlm_run.parse`) | **Đúng** — thang 0–1000 nhân theo cỡ ảnh cắt đã phóng (`img_wh`), chia ZOOM, cộng `x0`; tâm 54 / 92 box rơi đúng vết Gold xác nhận |
| Dải cắt (`exp040._cable`) | Hộp bao box cả cáp Qwen trả ở lượt nguyên khung, nới 10 %; 250 / 250 lượt cắt được (0 rơi về nguyên khung); rộng trung vị 355 px |
| Độ phóng | **Lệch thiết kế**: ZOOM = 2 nhưng `max_pixels` 1.016.064 thu ảnh 710 × 2160 (1,53 MP) về 576 × 1728 → hiệu dụng ×1,6 |
| Cách hỏi | Thiết kế (Claude, README EXP-040 v1.0): 5 câu / ảnh, ép lớp + định nghĩa Hydro → nguyên nhân 2 / 3 |
| Lọc / gộp sau Qwen | **Thiếu** — không lọc box cả cáp, không gộp trùng giữa các lớp trước khi đưa SAM 3 / CVAT |
| Thước chấm ô 3–5 | E10 có xét lớp @ 0,5 — đúng luật E10 cho nhãn cuối, nhưng **không tách** chỉ số "tìm vùng" (không lớp) → che mất phần cải thiện thật của cắt / phóng |

## 5. Phương án giải pháp (đề xuất — Andy chọn; mọi thay đổi code qua FID-008 v1.2 + EXP mới, QĐ 81)
| # | Phương án | Sửa gì | Dự kiến (V3, suy từ số §3) | Chi phí |
|---|---|---|---|---|
| **GP1** | **Tìm vùng trước, gán lớp sau** | 1 câu hỏi chung "tìm mọi vết trên cáp" (+ "bóng râm không phải lỗi"), không ép lớp · lọc box ≥ 90 % chiều cao · gộp trùng NMS · lớp do Andy chọn trên CVAT hoặc gợi ý bằng ảnh mẫu (FID-015 anchors) | Từ số hiện có (lọc + gộp): P ~0,3, R ~0,1 — giảm mạnh box rác, chưa đủ recall | code nhỏ + 1 lượt GPU ~15 phút |
| **GP2** | **Tăng độ phân giải hiệu dụng** | chia dải cáp thành 2–3 ô theo chiều dài, mỗi ô phóng để 1 token ≤ ~10 px ảnh gốc (giữ dưới `max_pixels`, VRAM 6 GB) | Kỳ vọng tăng recall vết nhỏ (chưa đo) | ×2–3 số lượt Qwen |
| **GP3** | **GPT cắt cáp làm nguồn nháp (so song song)** | dùng dự đoán GPT S2 đã có trên 50 ảnh Gold (không tốn thêm) để so cùng thước; nếu chọn làm nguồn thật → gọi GPT cho lô Stage 1 (QĐ 36 cho phép LineVue gửi AI ngoài) | Đã đo: F1 0,44 (P 0,77 R 0,31) — cao nhất hiện có; lưu ý Gold thiên về GPT (vòng tròn, EXP-038 §6) | ~vài USD / lô |
| **GP4** | **Chấm 2 thước** | ô 3–5 báo **cả** "tìm vùng" (không lớp, IoU 0,3) **và** E10 (có lớp, 0,5); quyết định ô 5 dựa trên thước phù hợp việc nháp | Không đổi model — tránh kết luận sai như 0,013 vs 0,44 | code nhỏ |
| **GP5** | **Cổng trước CVAT** | chỉ đưa nháp cho Andy sửa khi đạt ngưỡng trên Gold (Andy chọn, ví dụ P ≥ 0,5 và R ≥ 0,3 "tìm vùng"); dưới ngưỡng → Andy vẽ từ đầu (nhánh NO) + tắt cài sai khi chạy thử | Không bắt Andy sửa nháp hại lần nữa (#1224) | — |

**Thứ tự đề xuất:** EXP-041 (README mới, Andy duyệt) chạy **GP1 + GP2 + GP4** trên 50 ảnh Gold LineVue, đặt cạnh **GP3** (GPT, số có sẵn) cùng thước → Andy xem bảng → áp **GP5** chọn nguồn nháp → chỉ khi qua cổng mới làm lô Stage 1 + CVAT. Song song sửa FID-008 v1.2 (bước chuẩn bị ảnh, hỏi chung, lọc / gộp, 2 thước).

## 6. Giới hạn
- Gold LineVue v1: 50 ảnh, 5 Good, 1 người xác minh; **186 / 188 vết là ứng viên máy (GPT S1 / S2 + vùng nóng)** → GPT được lợi khi chấm, Qwen không góp ứng viên nên recall Qwen có thể bị đánh giá thấp (EXP-038 §6).
- Số "lọc + gộp" ở §3 là **chấm lại dự đoán cũ** (hỏi ép từng lớp) — chưa phải kết quả của cách hỏi chung GP1; cần chạy thật.
- Ngưỡng "cả cáp" = 90 % chiều cao khung (cáp LineVue nằm dọc); ± 10 px cho "tâm trong vết" là quy ước của báo cáo này.
- Không đo lại SAM 3 trên box cục bộ ở thước không lớp (EXP-040 chỉ có mask IoU trên cặp trúng có lớp).

## 7. Câu hỏi cho Andy
| # | Câu hỏi | Đề xuất Claude |
|---|---|---|
| 1 | Làm EXP-041 theo §5 (GP1 + GP2 + GP4, so GP3)? | Có |
| 2 | Ngưỡng cổng GP5 trước khi đưa nháp lên CVAT | P ≥ 0,5 và R ≥ 0,3 (thước "tìm vùng") — Andy chọn số |
| 3 | GP3 GPT: chỉ so (số có sẵn) hay cho phép làm nguồn nháp thật cho lô Stage 1 | Chỉ so trước; quyết sau khi thấy bảng |
| 4 | Word bản báo cáo này | Chỉ khi Andy cần |

## 8. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.4 | 2026-10-20 | §3c K6 (FID-008 v1.2 Bước 1): SAM 3 **ép méo** về 1008 × 1008 (nguyên khung ×0,525 ngang / ×0,933 dọc) — [k6_sam3_resize.py](k6_sam3_resize.py) |
| v0.3 | 2026-10-20 | §3b kiểm giả thuyết Andy #1250 (vỡ điểm ảnh; lần đầu nguyên khung tốt hơn?) — so cùng 20 ảnh cùng thước + dựng lại ảnh Qwen nhận ([phan_tich_2.py](phan_tich_2.py), 1 hình) |
| v0.2 | 2026-10-20 | Đổi ký hiệu phương án P1–P5 → **GP1–GP5** (GP = giải pháp) để không lẫn với SRS-P1-xxx, bước FID-008 P1–P12, FID-012 P0–P3 (Andy #1243 "ok") |
| v0.1 | 2026-10-20 | Viết mới theo Andy #1241: kiểm tiền đề (§2), phân tích lại dự đoán EXP-040 bằng [phan_tich.py](phan_tich.py) (§3, V0), kiểm code (§4), 5 phương án (§5) |
