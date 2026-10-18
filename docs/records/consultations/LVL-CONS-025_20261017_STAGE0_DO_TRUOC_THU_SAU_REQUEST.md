# LVL-CONS-025 — Stage 0 zero-shot cho khách mới (cáp điện, chỉ nhãn cấp ảnh): tìm lỗi, vị trí, mask, đặt tên — chọn hướng nào, đo thế nào
ID: LVL-CONS-025 | Version: v1.0 | Status: DRAFT | Date: 2026-10-17
Liên quan: [LVL-RPT-015](../reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) v0.14 (§5a, §8, §9) · [LVL-EXP-025](../../../experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/README.md) v0.1 · [LVL-EXP-028](../../../experiments/LVL-EXP-028_20261017_A3_QWEN_O_CAP_PHONG_TO_YESNO/README.md) v0.3 · [LVL-EXP-029](../../../experiments/LVL-EXP-029_20261017_QWEN_SINH_CORPUS_MO_TA_LOI/README.md) · EXP-017 / 018 / 021 / 022 / 023 / 024 · EXP-004 / 011 / 014 (Hydro) · [LVL-FID-011](../../features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) v3.1 · LVL-DS-002 · [LVL-CONS-024](LVL-CONS-024_20261017_LINEVUE_PIPELINE_REQUEST.md) (vòng trước) · nguồn [20261017_andy_review_pipeline_ke_hoach.md](../source/20261017_andy_review_pipeline_ke_hoach.md) (Andy #696–#724)
Nguồn được hỏi: GPT · Grok · Copilot — nguyên văn lưu ở `LVL-CONS-025/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)
Bản Word để gửi / đọc: `LVL-CONS-025/LVL-CONS-025_request_v0.7.docx` (sinh bằng `make_report.py` của RPT-012, nội dung y nguyên tệp này)

<!-- Andy #714: "cứ viết note lại tranh luận thậm chí consultation request. khi có phương án cuối mới thử".
     Andy #724: "viết lại cho logic khoa học dễ hiểu có ví dụ. và lắng nghe tư vấn trước khi lên phương án nào. yêu cầu tư vấn cần dùng số liệu mới nhất bên ngoài hay các nghiên cứu".
     Cách gửi: Andy dán NGUYÊN §1 (tự đủ). §1 chỉ có SỐ TỔNG HỢP + mô tả; không ảnh, không tên tệp.
     LineVue: QĐ 36 cho phép gửi AI ngoài — vẫn không cần gửi ảnh cho câu hỏi này. -->

## 1. Câu hỏi (dán nguyên phần này cho AI)

### 1.1 Bài toán (một đoạn)
Chúng tôi xây công cụ **gán nhãn lỗi bề mặt cáp điện cao thế** (ảnh khung video 1920 × 1080 do robot chạy trên dây chụp). Khách mới **chỉ đưa ảnh + nhãn cấp ảnh** `anomaly` / `good` — **không** tên lớp, **không** box, **không** chuyên gia kiểm. Bước đầu (Stage 0) phải **zero-shot**: (1) biết ảnh nào có lỗi, (2) lỗi nằm ở đâu (point + OBB), (3) vẽ mask, (4) **đề xuất tên lỗi** để người duyệt. Sau đó mới tới gán nhãn có người sửa (Stage 1) và train model riêng của khách (Stage 2).
**Ràng buộc:** pipeline chính chỉ dùng **Qwen3-VL (2B / 4B, chạy tại máy)** + **SAM 3**; một GPU **6 GB**; licence phải cho dùng thương mại; không gửi ảnh khách ra ngoài khi không cần.

### 1.2 Pipeline hiện tại (5 bước) — ví dụ một ảnh
```
S0 Tách cáp   Qwen box "the power cable" → SAM 3 → mask cáp → tô xám nền
S1 Tìm        "mắt" (vision encoder) Qwen → token mỗi ô → so với token của ảnh TỐT (kNN) → bản đồ "độ lạ"
              → điểm ảnh (có lỗi không) + vùng (ở đâu) → point + OBB
S2 Đặt tên    Qwen nhìn vùng → tên 1–3 từ
S3 Vẽ mask    SAM 3 nhận box / point của vùng → mask → OBB từ mask
S4 Người duyệt
```
*Ví dụ:* một khung có vết xước dài ~20 px trên dây. S0 bỏ đất / cây phía sau. S1 thấy vài ô cáp "lạ" so với 586 ảnh tốt → điểm ảnh cao → vùng quanh vết. S2 hỏi Qwen "đây là gì?". S3 vẽ mask vết. S4 người xác nhận "xước" hay "chỉ là phản quang".

### 1.3 Dữ liệu
| Mục | Số |
|---|---|
| Ảnh | 2.230 ảnh sạch (1.239 lỗi / 991 tốt), 13 lượt kiểm tra; lỗi thành **cụm khung liền nhau** |
| Phép chia (theo nhóm khung, kiểm rò 0) | `train_fit` 697 lỗi (84 nhóm) / 586 tốt · `train_dev` **157 lỗi (20 nhóm)** / 139 tốt · `hold` 265 (22 nhóm) / 159 · đề thi = trọn 1 lượt 120 (**8 nhóm**) / 106 |
| Lưu ý | `hold` / dev **cùng lượt** với train (chỉ đề thi là lượt mới) · 5 lượt chỉ có ảnh lỗi · nhãn nhiễu: có ảnh `anomaly` chủ dự án đánh giá "xước rất nhẹ, đạt"; ảnh `good` một lượt có ố kim loại · cáp chiếm ~1/6 bề ngang; nền đổi (đất, cỏ, rừng, xe, robot, người) |
| Dataset công khai dùng để so (Hydro-Québec CableInspect-AD, chia lại) | gold chuyên gia 289 khung, 494 lỗi, 7 lớp (broken / welded / bent / spaced strand, long scratch, crushed, deposit), có mask một phần |

### 1.4 Đã đo được gì (mọi số LineVue trên `train_dev`, đã thử ~10 cấu hình trên cùng tập → lạc quan)
**(a) Biết ảnh nào có lỗi**
| Cách | Kết quả |
|---|---|
| Hỏi Qwen 2B bằng chữ, cả ảnh: "point to every defect on the cable" | Youden **0,27** (P 0,67 / R 0,61, FPR 0,33); hỏi box: báo gần mọi ảnh; 4B không hơn |
| Prompt kiểu khách có gợi ý loại lỗi / prompt mở | Youden 0,05 / 0,12 (prompt mở: FPR 0,05 — **giỏi xác nhận, kém tìm**) |
| "Mắt" Qwen + kNN với ảnh tốt, **cả ảnh** | AUROC **0,48** — vùng nóng nằm trên nền (rừng, robot) |
| Như trên sau **tách cáp + tô xám nền** | AUROC **0,71** (KTC 95 % theo nhóm 0,59–0,83) — tốt nhất · chỉ tính ô trên cáp: 0,67 |
| Crop dải cáp (không phóng) / đổi màu nền / chuẩn hoá sáng / lọc bộ nhớ | 0,61 / 0,63–0,65 / 0,61 / 0,70 — không hơn |

**(b) Lỗi ở đâu:** gom vùng (làm mượt, bỏ viền) phủ đúng vết **3 / 5 + 1 phần** trên 5 ảnh chủ dự án khoanh (nhìn bằng mắt); 72 / 139 ảnh tốt cũng ra vùng → **chưa có thước đo vị trí thật**.
**(c) Vẽ mask (dataset công khai, gold chuyên gia):** SAM 3 với box chuyên gia IoU mask **0,47**, với 1 point chuyên gia **0,31** (1 point hay ra **cả sợi cáp**); lỗi dài / mảnh 0,29–0,36 kể cả box chuyên gia · chuỗi Qwen → SAM 3 mask F1 0,02–0,04 (lỗi chính là **tìm sai chỗ**) · Qwen **point tìm tốt hơn box**: không lớp F1 0,49 vs 0,33.
**(d) Đặt tên:** Qwen lặp từ gợi ý ("dirt" cả ảnh tốt) hoặc một tên cho mọi ảnh; vùng → "normal" 55 / 55 → **chưa đề xuất được tên nào**. Thăm dò Qwen3-VL 2B **tự viết mô tả** cho một loại lỗi: 20 câu nhưng **rập khuôn** (Jaccard từ trong loại 0,565) và sai bản chất ("broken strand" tả thành "vệt trắng 0,3 mm").

### 1.5 Vì sao (giả thuyết cơ chế, kiểm từ cấu hình model)
Qwen3-VL 2B: patch 16 px, gộp 2 × 2 → **1 token ≈ 46 px ảnh gốc**; ảnh thu về 1344 × 736 → 966 token, **chỉ ~180 token nằm trên cáp**. Vision encoder chạy **trước** và **không thấy prompt**.
*Ví dụ:* vết 20 × 20 px chỉ chiếm ~19 % một token → bị trộn với cáp lành ngay khi mã hoá → **đổi prompt không lấy lại được**. LLM 2B lại dễ **chiều theo chữ trong prompt**. Hỏi bằng chữ chỉ trả có / không → **không có điểm tin cậy** để chỉnh ngưỡng.

### 1.6 Các hướng đang cân nhắc (chưa chạy — chờ tư vấn)
| Bước | Mã | Hướng | Giả thuyết | Ví dụ | Rủi ro / phản chứng đã biết |
|---|---|---|---|---|---|
| **Đo** | M1 | Kiểm "chỉ mask": đưa vào ảnh chỉ còn hình mask cáp | AUROC 0,71 có phần do hình / vị trí cáp theo lượt? | nếu "chỉ mask" cũng ra 0,65 → 0,71 phần lớn là ảo | — |
| | M2 | Chủ dự án khoanh ~30 ảnh làm thước đo vị trí | chọn hướng theo **trúng vết**, không chỉ AUROC | ô top-1 nằm trong vết khoanh? | người khoanh không chuyên gia; tốn công |
| | M3 | Luật dừng: chỉ giữ hướng mới nếu KTC chênh (bootstrap ghép cặp) so 0,71 không chứa 0; rồi chạy `hold` **một lần** | tránh "dò trên dev" | — | dev 20 nhóm → khó đạt ý nghĩa |
| **Tìm** | F1 | **Tăng token trên cáp**: cắt dải cáp **sát biên** (crop hiện tại còn lề nền ~34 px / bên ≈ 19 %) → ô vuông, **phóng ×2** → ~16 px / token, ~1.900 token trên cáp (~10×) | vết hiện ra trong token | vết 20 px phủ trọn 1–2 token thay vì 19 % | crop không phóng đã có ~2× token mà kém hơn (0,61 < 0,71); cắt sát có thể mất lỗi ở mép |
| | F2 | Qwen hỏi yes / no **trên từng ô phóng to**, lấy **xác suất token "yes"** làm điểm | có điểm liên tục → AUROC | ô có vết → p(yes) 0,8; ô lành 0,1 | LLM 2B vẫn chiều prompt |
| | F3 | **So 2 ảnh**: ô ảnh tốt cùng chỗ + ô cần hỏi, "ảnh 2 khác gì ảnh 1?" | đưa "bình thường" của khách vào câu hỏi | ố có ở cả 2 ảnh → không báo | căn ô hai ảnh lệch |
| | F4 | Bộ nhớ "bình thường" = **khung kề cùng lượt** (cách > 30 khung) | cùng cáp / ánh sáng / nền → so sát hơn | khung 500 so với khung 440 và 560 | vết kéo dài nhiều khung → bị "che" |
| | F5 (dự phòng) | Đổi "mắt" của kNN: **DINOv2** (kiểu AnomalyDINO) / **PatchCore** / **EfficientAD**; hoặc **CLIP có chữ** (WinCLIP / AnomalyCLIP) | encoder tự giám sát giữ chi tiết bề mặt hơn encoder căn ảnh–chữ | DINOv2 tìm → SAM 3 vẽ → Qwen đặt tên | ngoài ràng buộc "chỉ Qwen + SAM 3"; nền ngoài trời |
| **Vẽ** | S1 | Point → **box quanh point** → SAM 3 (không dùng box Qwen): G0 point · G1 box 5 / 10 / 20 % · G2 point + box · G3 + point âm dọc trục cáp · G4 SAM 3 nhiều mask → mask nhỏ nhất trong cáp → box → SAM 3 lần 2 | "point để tìm, box để vẽ" | point ở vết → box 10 % → mask vết, không lan cả sợi | lỗi dài / mảnh |
| | S2 | **Mask trước**: SAM 3 lưới điểm trên cáp → nhiều mảnh → chấm từng mảnh | mảnh theo biên thật | mảnh "sợi bung" có điểm lạ cao | vết mờ không thành mảnh; đo trước "độ phủ đề xuất" trên gold công khai |
| | S3 | **Kết hợp**: đỉnh bản đồ "lạ" làm điểm hạt → SAM 3 nhiều mask → giữ mảnh điểm cao | vị trí từ bản đồ, biên từ SAM 3 | — | — |
| **Đặt tên** | N1 | Đặt tên trên **ô phóng to** (+ dạng 2 ảnh) | Qwen thấy được vết mới gọi được tên | — | — |
| | N2 | **Corpus chữ** mô tả từng loại lỗi, hàng trăm câu khác nhau / loại; dùng (i) trong prompt · (ii) **chấm xác suất từng mô tả** trên ô → chọn loại · (iii) cặp ảnh–chữ fine-tune | nhiều cách nói mỗi loại → lấy trung bình (như prompt ensemble) | ô vết: p("sợi bung ra khỏi bó") > p("vết bẩn tối màu") | corpus chữ không gắn ảnh không dạy "nhìn"; ai viết khi không chuyên gia |
| | N3 | LLM ghép với Qwen: LLM lớn / LLM chữ tại chỗ **sinh corpus** (offline, chỉ chữ); hoặc Qwen tả → LLM suy luận; hoặc LLM **gộp tên đồng nghĩa** → đề xuất lớp | bù phần "nghĩ" cho Qwen nhỏ | — | corpus có thể có lỗi không tồn tại ở khách |
| | N4 | Gom cụm đặc trưng vùng → Qwen đặt tên mỗi cụm | không cần tên trước | — | — |
| | N5 | Mask **có tên** không train: phân đoạn từ vựng mở (SAM 3 prompt chữ, Grounded-SAM, X-Decoder / SEEM, Florence-2, LISA); Mask2Former chỉ khi đã có nhãn (Stage 2) | — | — | cần biết tên trước; Grounding DINO trên dataset công khai P 9,4 % / R 8,6 % |
| **Gold** | G1 | ~50 ảnh lỗi `hold`, gán mù: box + point + tên tự gọi + mức rõ + cờ "không thấy"; ghi "gold không chuyên gia" | có thước đo vị trí / tên | — | quyết định hiện hành: **không** làm gold người gán |
| **Mốc trần** | T1 | Chạy một VLM lớn (GPT) trên `train_dev` | biết trần zero-shot trên dữ liệu này | — | tốn tiền |
Thứ tự nội bộ đang nghiêng (chưa chốt): **M1 → M2 → F1 + F3 → S3 / S1 → N1 + N2(ii)**; dự phòng F5 nếu F1–F3 không vượt 0,71 có ý nghĩa.

### 1.7 Câu hỏi
**A. Đo lường**
- **Q1** "Đo trước, thử sau" (M1–M3) có đúng không? Cỡ tối thiểu thước đo vị trí (bao nhiêu ảnh / nhóm khoanh) để so được 2 hướng? Chỉ số vị trí nào hợp khi chỉ có vùng khoanh thô (PRO / AUPRO, pointing game, IoU vùng)? Cách tránh "dò trên dev" (hiệu chỉnh nhiều phép so, chia chéo theo nhóm…)?
- **Q2** Còn yếu tố nào có thể tạo AUROC giả trong 0,71 (lượt, nền theo lượt, lượt chỉ có ảnh lỗi, cỡ / vị trí cáp, viền xám, ánh sáng)? Đối chứng tối thiểu?
**B. Tìm lỗi**
- **Q3** Tăng token trên cáp (F1): ô phóng ×2 hợp với encoder Qwen3-VL + kNN kiểu PatchCore không, hay nên đa tỉ lệ / độ phân giải gốc? Vì sao crop (nhiều token hơn) lại kém thay nền? Cắt sát biên hay giữ lề cho lỗi ở mép? Gộp điểm ô → điểm ảnh thế nào?
- **Q4** Bộ nhớ "bình thường": ảnh tốt khách (lẫn ố) vs khung kề cùng lượt (F4) — rủi ro và cách làm đúng?
- **Q5** VLM nhỏ trả điểm bằng xác suất "yes" (F2) và so 2 ảnh (F3): có bằng chứng hiệu quả không? Hiệu chỉnh xác suất, thứ tự 2 ảnh, mẫu prompt?
- **Q6** "Mắt" nào cho kNN trên cáp ngoài trời sau bỏ nền: encoder Qwen3-VL, DINOv2, CNN ImageNet (PatchCore), EfficientAD, CLIP? Khi nào nên chuyển sang dự phòng F5?
**C. Vẽ mask**
- **Q7** Point → box → SAM 3 (S1 G0–G4): thiếu cách nào tốt hơn? Mask trước (S2) có tách được **vết bề mặt mờ** trên cáp bện không, hay chỉ tách vật / sợi? Nên chọn tìm trước, mask trước hay kết hợp (S3)? Với lỗi dài / mảnh nên bàn giao gì?
**D. Đặt tên / khám phá lớp**
- **Q8** N1–N4: hướng nào có bằng chứng tốt nhất để VLM nhỏ **đề xuất tên lỗi** không chuyên gia? Gom tên đồng nghĩa thế nào? Chấm trên dataset công khai giấu lớp (NMI, độ tinh khiết) có đủ để tin cho khách mới?
- **Q9** Corpus chữ (N2): bao nhiêu mô tả / loại, thuộc tính bắt buộc, ai viết (LLM lớn rồi người lọc?); với cách (ii) chuẩn hoá xác suất theo độ dài câu, gộp nhiều mô tả, có cần lớp "bình thường"? LLM nào ghép với Qwen (N3) hợp trên 6 GB / licence thương mại?
- **Q10** Mask có tên (N5): model từ vựng mở nào đáng thử trên 6 GB, licence thương mại, có làm được vết nhỏ / mảnh? Từ bao nhiêu nhãn thì chuyển sang Mask2Former / RF-DETR-Seg có giám sát?
**E. Gold và mốc trần**
- **Q11** Có nên làm gold người gán không chuyên (G1, ~50 ảnh)? Cỡ, cách chọn, trường gán, đo nhất quán (2 người / gán lại)?
- **Q12** Có đáng chạy VLM lớn (T1) làm mốc trần trước khi đầu tư tiếp cho Qwen nhỏ?
**F. Tổng hợp**
- **Q13** Nếu chỉ được làm **3 việc** tiếp theo, theo thứ tự, là gì — và hướng nào trong bảng 1.6 nên **bỏ**?

### 1.8 Yêu cầu khi trả lời (bắt buộc)
1. **Dùng nghiên cứu / số liệu bên ngoài mới nhất** (ưu tiên 2023–2026): tên bài, tác giả hoặc nhóm, năm, hội nghị / tạp chí hoặc arXiv ID, **link**, dataset và **con số cụ thể** (ví dụ AUROC ảnh / pixel, PRO). Nêu rõ bằng chứng đo trên benchmark **chụp trong phòng** (MVTec AD, VisA) hay **ngoài trời / đường dây / bề mặt kim loại** — chúng tôi biết hai loại này khác nhau.
2. Mỗi khuyến nghị kèm: **chi phí** chạy trên GPU 6 GB (VRAM, thời gian ước), **licence** (cho thương mại không), và **mức tin** (cao / vừa / thấp).
3. Trả lời theo khuôn mỗi Q: **Quan điểm · Lý do · Nguồn · Độ tin cậy**.
4. **Chỉ ra chỗ chúng tôi có thể đang sai** (trong số liệu, giả thuyết cơ chế §1.5, hay thứ tự ở §1.6).
5. Không chắc thì nói không chắc; **không bịa nguồn, không bịa số**; không tìm được nguồn thì ghi "không có nguồn — ý kiến".

## 2. Bảng đối chiếu (Claude điền khi có trả lời — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Nguồn họ dẫn | Claude kiểm chứng (V0 đo lại / V1 đọc nguồn / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|---|
| (cấu trúc) | Pilot | §1.6 đang **trộn 3 bài toán** Detect / Localize / Name-Discover → tách bảng theo 3 bài toán | không | Đúng một phần: §1.4 đã tách (a)–(d), nhưng §1.6 xếp theo bước pipeline (Đo / Tìm / Vẽ / Đặt tên), "Tìm" gồm cả Detect lẫn Localize (V3) | Nhận | kế hoạch cuối viết theo 3 bài toán + KPI riêng mỗi bài |
| Q13 / D | Pilot | **Hạ ưu tiên N1–N3**; tạm **bỏ N2 / N3** (corpus chữ, LLM suy luận tên) — chưa có bằng chứng Qwen thấy đúng vết | không | Khớp số V0: "normal" 55 / 55, tên lặp (EXP-018), EXP-029 dry rập khuôn 0,565 / sai bản chất → đặt tên phụ thuộc tìm + vị trí đúng trước (V3) | Nhận (tạm) | đặt tên làm sau khi Detect → Localize đạt; chờ GPT / Grok về N2 |
| B | Pilot | Dồn nguồn lực **F1 + F3 + F4** (0,48 → 0,71 sau che nền là cải thiện lớn nhất) | không | Số trích đúng (EXP-021 / 022 V0) | Nhận | EXP-028 (F1 / F3) + thêm F4 |
| (thiếu) | Pilot | Thiếu **baseline con người / thời gian**: 30 ảnh — Andy mất bao lâu, Qwen, PatchCore; mục tiêu cuối là **time saved**, không chỉ AUROC / IoU | không | Hợp lý; Hydro đã có số thao tác (EXP-005: sửa nháp ~6–8× thao tác so gán từ đầu, V0) nhưng **chưa đo phút**; CVAT pilot chưa làm | Nhận | M2 đo kèm thời gian khoanh; KPI "phút / ảnh" |
| Q13 | Pilot | 3 việc: **M1** kiểm chỉ mask → **M2** vị trí 30–50 ảnh → **F1** crop sát + phóng | không | Trùng thứ tự nội bộ (§1.6 dòng cuối) — một nguồn đồng ý, chưa độc lập (V3) | Nhận | thứ tự kế hoạch cuối (chờ 2 nguồn còn lại) |
| (đánh giá) | Pilot | Tài liệu 8,5 / 10; rủi ro lớn nhất là giải cùng lúc Detect + Localize + Name; chỉ Detect sau bỏ nền có bằng chứng tương đối | không | Khớp §8 RPT-015 | — | — |
| Q1 | Grok | "Đo trước" đúng, bắt buộc; thước đo vị trí **25–40 ảnh** (8–12 nhóm); chỉ số **Pointing Game** + PRO / AUPRO (soft mask từ vùng khoanh), IoU chỉ tham khảo; khoá cấu hình trên dev, `hold` một lần, hoặc leave-one-group-out | "thực hành chuẩn" WinCLIP / AnomalyDINO (báo cả ảnh lẫn pixel) — không số cụ thể | Khớp Pilot (M2 30–50) → **2 / 2 nguồn đồng ý**; cỡ 25–40 là ý kiến (V3) | Nhận | M2: ~30–40 ảnh, Pointing Game chính |
| Q2 | Grok | Nguồn AUROC giả: lượt chỉ có ảnh lỗi, vị trí / cỡ cáp theo lượt, viền xám, ánh sáng theo giờ; đối chứng: M1 + **chấm lại chỉ trên các lượt có cả 2 nhãn** + kiểm heatmap trên nền | không | Số "lượt có 2 nhãn" đã có: B2b 0,72 (EXP-022, V0) → yếu tố "lượt chỉ có lỗi" nhỏ; còn lại chưa kiểm | Nhận | M1 + báo cáo theo lượt |
| Q3 | Grok | F1 đáng thử; crop kém (0,61) có thể do mất ngữ cảnh / cắt lỗi mép; **giữ lề 10–15 px** (không sát hẳn); điểm ảnh = max hoặc phân vị 90–95; encoder Qwen không thuần patch như DINOv2 → hiệu quả có thể thấp | không | **Khác ý Andy #712 (sát biên)** — EXP-028 v0.3 đã có S0 có lề làm đối chứng; có thể thêm mức 10–15 px | Chờ | EXP-028: thêm S-lề 12 px |
| Q4 | Grok | Khung kề cùng lượt (F4) **rủi ro cao hơn** ảnh tốt nhiều lượt (vết kéo dài nhiều khung bị coi là bình thường); nếu dùng thì loại khung < 30–50 | không | **Ngược Pilot** (Pilot muốn dồn F4) → chưa đồng thuận | Chờ | để GPT phân xử |
| Q5 | Grok | **F3 (so 2 ảnh) hơn F2**; xác suất "yes" của LLM nhỏ hiệu chỉnh kém → bỏ F2 | không ("chưa có nguồn mạnh") | Ý kiến (V3) | Nhận (tạm) | EXP-028: bỏ A3a vòng đầu, giữ A3c |
| Q6 | Grok | Chuyển dự phòng F5 **sớm** nếu F1–F3 không vượt 0,71; ưu tiên **DINOv2 (AnomalyDINO)** hoặc EfficientAD; encoder Qwen căn ảnh–chữ không tối ưu cho vết bề mặt | **AnomalyDINO** arXiv:2405.14529 (WACV 2025): 1-shot MVTec-AD AUROC 96,6 % · **WinCLIP** arXiv:2303.14814 (CVPR 2023): zero-shot 91,8 % MVTec / 78,1 % VisA · EfficientAD (không link) · "~60 ms / ảnh" | **V1 đã đọc trang arXiv:** AnomalyDINO "from an AUROC of 93.1% to 96.6%" one-shot MVTec-AD, WACV 2025 Oral ✅ · WinCLIP "91.8%/85.1% (78.1%/79.6%)" zero-shot cls / seg MVTec (VisA) ✅ · "60 ms" **chưa kiểm** · đều là benchmark **trong phòng** (Grok tự ghi) | Nhận (bằng chứng phòng) | điều kiện kích hoạt F5 (RPT-015 §9.6); quyết định ngoài #634 → Andy |
| Q7 | Grok | **S1 + chọn mask nhỏ nhất chứa point + point âm (G3)** là đúng nhất; mask trước (S2) khó tách vết mờ; lỗi dài / mảnh → bàn giao box + point + OBB, mask người vẽ | "các nghiên cứu SAM trên crack / thin structure" — **không nêu bài** | Khớp V0 Hydro (1 point → cả sợi; lỗi dài 0,29–0,36); nguồn ngoài chưa kiểm | Nhận | EXP-025: G3 + G4 ưu tiên; bỏ S2 (mask trước) vòng đầu |
| Q8 | Grok | N4 (gom cụm → đặt tên tâm cụm) + N1 (ô phóng to) thực tế nhất; NMI trên Hydro chỉ tham khảo | không | Ý kiến (V3) | Nhận | đặt tên làm sau Detect → Localize (đồng ý Pilot) |
| Q9 | Grok | Corpus chữ **không nên là trụ cột**; hàng chục–vài trăm mô tả / loại, LLM lớn viết rồi người lọc; chuẩn hoá độ dài câu | không | Khớp Pilot (bỏ / hạ N2) → **2 / 2** | Nhận | N2 hạ ưu tiên |
| Q10 | Grok | N5 chưa đáng ưu tiên (nặng / licence phức tạp, chưa chứng minh trên vết nhỏ); Mask2Former / RF-DETR-Seg khi **≥ 5–10 lỗi độc lập / lớp** đã duyệt | không | Ngưỡng 5–10 khớp CONS-024 / EXP-013 (5 lỗi / lớp 0,54–0,64, V0) | Nhận | bỏ N5 giai đoạn này |
| Q11 | Grok | **Nên làm gold không chuyên ~40–60 ảnh**, gồm cả ảnh good; gán box / point / tên tự gọi + độ tin cậy; **gán lại 15–20 %** đo nhất quán; ghi "non-expert gold" | không | Đụng FID-011 §6 → Andy quyết | Chờ Andy | EXP-026 (G1) |
| Q12 | Grok | **Nên** chạy VLM lớn một lần (train_dev hoặc 100–150 ảnh) làm mốc trần | không | Tốn tiền + ngược #586 → Andy quyết | Chờ Andy | T1 |
| Q13 | Grok | 3 việc: **M1 + M2** → **F5 DINOv2 / EfficientAD** (so trực tiếp 0,71) → **S1 hoàn chỉnh + N1 thử**; bỏ / hạ: F2, N5, tối ưu tiếp F1–F3 nếu F5 vẫn không vượt | — | M1 + M2 đứng đầu: **2 / 2 nguồn**; việc 2 **khác Pilot** (Pilot: F1, Grok: F5) | Chờ GPT | — |
| (sai ở đâu) | Grok | §1.5 thiếu: không chỉ cỡ token mà **mục tiêu huấn luyện** của encoder Qwen (căn ảnh–chữ) yếu hơn tự giám sát cho vết tinh tế; 0,71 chưa loại trừ phần giả; kỳ vọng quá cao vào "chỉ Qwen + SAM 3"; đặt tên đặt quá sớm | — | Trùng nhận định Claude #717 (V3) | Nhận | §1.5 / kế hoạch cuối |
| (bối cảnh) | GPT | **CableInspect-AD** (Mila + Hydro-Québec, NeurIPS 2024) rất gần bài toán: 4.798 ảnh, 6.023 bất thường chuyên gia, nhãn ảnh + box + mask; đánh giá AD + VLM zero-shot; các phương pháp vẫn bỏ sót một số loại / mức lỗi | mila-iqia.github.io | **V1 đã đọc trang dự án:** "4,798 high-resolution images", "6,023 annotated anomalies", ảnh / pixel / box, NeurIPS 2024 ✅; "these models struggle to detect all anomalies" ✅; **Enhanced-PatchCore F1 hơn mọi VLM trừ CogVLM-17B** (trang kết quả). Đây **chính là dataset hydro_sim** của dự án (chia lại) → bằng chứng **cùng miền cáp** đầu tiên: AD kiểu PatchCore ≈ VLM tốt nhất, hơn VLM nhỏ | Nhận | ủng hộ F5 / so "mắt" (Q6); đọc bài đầy đủ trước khi kế hoạch cuối |
| Q1 | GPT | "Đo trước" đúng; 30–50 ảnh là **tập chẩn đoán**, không phải benchmark; **cỡ hiệu dụng = số nhóm** (30 ảnh của 5 lỗi ≈ 5); chọn từ **≥ 20 nhóm**; nhãn `uncertain` / `not_visible`, không buộc đặt tên; chỉ số: **pointing hit theo nhóm** (chính, khoá trước), top-k hit, IoU thô (riêng), **FP vị trí trên ảnh good**, recall theo nhóm; bootstrap ghép cặp theo nhóm | CableInspect-AD (tách detection / localization) | Khớp Pilot + Grok → **3 / 3** đồng ý M1 / M2 đầu; chi tiết GPT cụ thể nhất (V3) | Nhận | M2: ≥ 20 nhóm, pointing hit nhóm = chỉ số chính |
| Q2 | GPT | M1 chưa đủ; kiểm **bảng nhãn × lượt**, **baseline chỉ dùng nền ngoài cáp** (đoán được nhãn → cảnh gây nhầm), M1 + "chỉ silhouette / vị trí", ablation gốc → crop → mask, AUROC theo nhóm / lượt, leave-one-run-out; selection bias ~10 lần thử không sửa được bằng bootstrap | không | Bổ sung đúng (V3); "lượt có 2 nhãn" 0,72 đã có (V0) | Nhận | M1 mở rộng: + baseline nền + bảng nhãn × lượt |
| Q3 | GPT | **Không bắt đầu bằng crop sát + ×2** như thay đổi duy nhất; thử **đa tỉ lệ có lề** (A gốc / B crop có lề / C hai crop chồng), rồi mới ×2 để tách "hình học crop" khỏi "phóng to"; **không cắt sát tuyệt đối**, lề theo bề rộng cáp, cờ `edge`; heatmap token là vị trí **thô**, không gọi là mask pixel; "46 px / token" phải xác minh theo checkpoint | Qwen3-VL Technical Report arXiv:2511.21631 | arXiv ID đúng (V1: "Qwen3-VL Technical Report", Shuai Bai +63) ✅; 46 px **đã tính từ `config.json` checkpoint đang dùng** (V0, patch 16, gộp 2) — đúng cho pipeline này. Lề: **Grok + GPT ngược ý cắt sát (#712)** | Nhận (đổi thiết kế F1) | EXP-028: ablation A / B / C + lề; sát biên chỉ là một mức |
| Q4 | GPT | Memory chính = ảnh good `train_fit` (ghi "nhãn khách"); khung kề chỉ là **phép thử ghép cặp riêng**, không trộn; leave-one-run-out | **PatchCore** (CVPR 2022) | V1: "Towards Total Recall in Industrial Anomaly Detection", Roth et al., CVPR 2022, image AUROC "up to 99.6%" MVTec ✅. **Grok + GPT: F4 không làm memory chính** (2 / 3; Pilot ngược) | Nhận | F4 → phép thử phụ |
| Q5 | GPT | F2 / F3 chỉ là phép thử rẻ để bác bỏ; p(yes) không phải xác suất lỗi; F3 phải **đảo thứ tự A→B / B→A** đo nhất quán; không ổn định → bỏ, không thêm prompt | Qwen3-VL report (không phải benchmark anomaly) | **3 nguồn: hạ F2**; F3 giữ thử nhỏ (Grok + GPT) | Nhận | EXP-028: bỏ A3a, A3c có đảo thứ tự |
| Q6 | GPT | Nếu được ngoài ràng buộc: thử **PatchCore + EfficientAD trước**, DINOv2 / AnomalyDINO sau, WinCLIP làm baseline; Qwen giữ vai **mô tả / đặt tên**; licence DINOv2: code Apache-2.0 nhưng **một số weights có điều khoản riêng** | PatchCore 99,6 % · **EfficientAD** (Batzner, WACV 2024, ~2 ms trong bài) · WinCLIP 91,8 / 85,1 % · AnomalyDINO 96,6 % | PatchCore / WinCLIP / AnomalyDINO V1 ✅; EfficientAD **chưa kiểm**; licence DINOv2 weights **chưa kiểm** (V3) | Nhận | việc 2 kế hoạch: so 3 "mắt" Qwen-kNN / PatchCore / EfficientAD |
| Q7 | GPT | **S3 kết hợp** là hướng chính, sau khi có thước đo; S1 làm baseline; S2 chỉ ablation phụ trên Hydro (đo độ phủ đề xuất); G4 xếp hạng mask bằng **điểm vị trí độc lập + nằm trong cáp**, không mặc định "nhỏ nhất"; lỗi mảnh: báo **clDice / skeleton**; bàn giao point + OBB thô + mask nháp + cờ `thin` / `mask_unreliable` | SAM 3 (Carion et al., 2025) + repo / SAM License | SAM License: dự án đã có cổng licence `model_licences.sam3` (V0); điều khoản thương mại / bàn giao khách **chưa rà lại** | Nhận | EXP-025: G4 theo điểm vị trí; cờ `mask_unreliable` |
| Q8 | GPT | **N4** (gom cụm → Qwen mô tả đại diện) + N1; tách 3 việc: gom nhóm / mô tả / đặt tên nghiệp vụ (người quyết); NMI / purity một mình **không** làm cổng; thêm coverage, rubric mô tả | CableInspect-AD (7 loại chuyên gia) | **3 / 3** hạ đặt tên; Grok + GPT chọn N4 + N1 | Nhận | đặt tên = N4 + N1, sau Detect → Localize |
| Q9 | GPT | **Hoãn corpus hàng trăm câu** tới khi có taxonomy được xác nhận; nếu thử: 5–10 mô tả / lớp, tách mô tả thị giác khỏi tên kỹ thuật; length-norm không phải calibration; thêm "normal" làm đối thủ; LLM ghép không bù được thông tin thị giác | không | **3 / 3** hoãn / hạ N2, N3 | Nhận | N2 / N3 hoãn |
| Q10 | GPT | N5 không phải giải pháp chính; Grounded-SAM có phản chứng nội bộ; X-Decoder / SEEM / Florence-2 / LISA chưa xếp hạng được; Mask2Former / RF-DETR-Seg: đường học theo **nhóm vật lý** (5 / 10 / 20 nhóm / lớp) | không | **3 / 3** hoãn N5 | Nhận | — |
| Q11 | GPT | **Có**, pilot nhỏ "provisional localization annotation" (không gọi expert gold): 40–60 ảnh, **≥ 20 nhóm**, cả lỗi rõ / mờ / good / mép; **không chỉ chọn ảnh model báo nóng** (thêm mẫu ngẫu nhiên — tránh verification bias); gán mù; gán lại 10–20 %; báo đồng thuận bằng hit / khoảng cách điểm / overlap | không | **Grok + GPT: làm** (Pilot: M2 30–50 — cùng ý) → **3 / 3** cần tập vị trí người khoanh; đụng FID-011 §6 | Chờ Andy | EXP-026 = M2 + G1 gộp |
| Q12 | GPT | Có thể đáng nhưng chỉ là **phép thử định hướng** có ngân sách, khoá 1–2 prompt, chấm trên mẫu held-out có người khoanh; không phải trần tuyệt đối | không | Grok: nên; GPT: có điều kiện; Pilot: không nói | Chờ Andy | T1 sau M2 |
| Q13 | GPT | 3 việc: **(1) audit 0,71 + vị trí thô** (M1 + đối chứng lượt / nền + M2) → **(2) so 3 "mắt"** Qwen-kNN / PatchCore / EfficientAD cùng protocol → **(3) pilot annotation + SAM 3 có kiểm soát** (point→box, heatmap→SAM 3, **thời gian sửa CVAT**); hạ F2, F4 không làm memory, hoãn N2 / N3 / N5, S2 phụ, F1 không thử riêng trước M1 / M2; Stage 0 hữu ích = nghi vấn + vùng thô + tên chưa chắc + cờ mask tin / không tin | — | Xem §3 tổng hợp | — | §3 |
| (sai ở đâu) | GPT | 8 điểm: 46 px phải xác minh theo checkpoint; prompt **không hoàn toàn vô tác dụng** (decoder vẫn diễn giải feature đã có); 0,71 có selection bias; point > box chỉ trên Hydro; IoU 0,47 không dự đoán mask từ prompt Qwen sai; "Qwen không đặt tên được" chỉ cho cấu hình đã thử; kiểm rò nhóm không chứng minh độc lập theo lỗi vật lý / lượt; **good ≠ normal đã xác nhận** → ghi "FP theo nhãn good của khách" | — | Hợp lý; điểm 1 đã xác minh V0 từ `config.json`; điểm 2 đúng — sửa cách diễn đạt §1.5 ("không lấy lại chi tiết đã mất", không phải "vô tác dụng") | Nhận | RPT-015 §5a sửa câu chữ |
| §1.8 | GPT | Đúng khuôn, **nhiều nguồn có tên bài / năm / hội nghị**, phân biệt trong phòng vs cáp, licence nêu cụ thể; không đưa số VRAM (nói rõ vì sao) | — | Đáp ứng §1.8 **tốt nhất trong 3 nguồn**; 5 / 7 nguồn đã kiểm V1 | — | — |
| §1.8 | Grok | Trả lời đúng khuôn từng Q, có độ tin cậy; **2 nguồn có link** (đã kiểm đúng); phần lớn ý khác **không có nguồn**; chi phí / licence chỉ nêu cho DINOv2 / EfficientAD | — | Đáp ứng §1.8 **một phần** | — | — |
| §1.8 | Pilot | (không trả lời theo khuôn từng Q; **không dẫn nghiên cứu / số liệu ngoài nào**; không nêu chi phí 6 GB / licence) | — | **Thiếu yêu cầu §1.8** → các ý trên chỉ là ý kiến (V3), chưa có nguồn | — | nếu cần: hỏi lại Pilot vòng 2 kèm yêu cầu nguồn |

## 3. Kết luận + việc (tổng hợp 3 nguồn — **đề xuất, chờ Andy duyệt**; chưa chạy gì)
**Đồng thuận 3 / 3 (Pilot · Grok · GPT):**
1. **Đo trước:** M1 kiểm "chỉ mask" (+ GPT: bảng nhãn × lượt, baseline chỉ nền, AUROC theo lượt) và **tập vị trí người khoanh** (30–60 ảnh, **≥ 20 nhóm**, có mẫu ngẫu nhiên, nhãn `uncertain` / `not_visible`, chỉ số chính **pointing hit theo nhóm**, + FP vị trí trên ảnh good) — làm **trước** mọi tối ưu.
2. **Tách 3 bài toán** Detect → Localize → Name; mỗi bài một KPI; **đặt tên làm sau** khi có vùng tin cậy.
3. **Hoãn:** F2 (p(yes)), N2 / N3 (corpus chữ, LLM ghép), N5 (mask có tên). F4 không làm memory chính (Grok + GPT).
4. **Thêm KPI thời gian** (Pilot, GPT): phút khoanh / phút sửa CVAT — mục tiêu cuối là thời gian tiết kiệm.

**Bất đồng → Claude đề xuất cách giải:**
| Điểm | Ý các nguồn | Đề xuất |
|---|---|---|
| Việc 2 | Pilot: F1 (tăng token, vẫn Qwen) · Grok: DINOv2 / EfficientAD · GPT: **so 3 "mắt"** Qwen-kNN / PatchCore / EfficientAD cùng protocol | **Theo GPT** — một phép so khoá trước trả lời luôn câu Pilot / Grok; **bằng chứng cùng miền** CableInspect-AD (V1): Enhanced-PatchCore ≈ VLM tốt nhất. Đụng QĐ #634 → **Andy quyết** (có thể ghi là "đối chứng nghiên cứu", sản phẩm vẫn Qwen + SAM 3) |
| Cắt sát biên (#712) | Grok + GPT: **giữ lề** (10–15 px / theo bề rộng cáp); GPT: đa tỉ lệ A / B / C trước, ×2 sau | Giữ sát biên như **một mức** trong ablation; không làm mặc định |
| SAM 3 | Grok: S1 + mask nhỏ nhất · GPT: **S3 kết hợp**, G4 xếp theo điểm vị trí | S1 baseline + S3; G4 xếp theo điểm vị trí + nằm trong cáp |

**Thứ tự đề xuất (3 việc):**
1. **Audit 0,71 + tập vị trí** (M1 mở rộng, CPU / GPU ít) + Andy khoanh **≥ 20 nhóm** (có đo phút) — gộp PA-025 + EXP-026 G1; cần Andy đổi FID-011 §6 (gold người gán) **hoặc** gọi là "tập chẩn đoán vị trí, không phải gold".
2. **So 3 "mắt"** trên ảnh tách cáp, cùng bộ nhớ / tập chấm / chỉ số: Qwen-kNN (B2b) · PatchCore · EfficientAD (anomalib đã cài); thêm ablation đa tỉ lệ A / B / C cho nhánh Qwen (EXP-028 sửa lại).
3. **SAM 3 có kiểm soát** trên Hydro (gold mask chuyên gia) rồi LineVue: S1 G0–G3 + S3; đo mask IoU / clDice + thời gian sửa; cờ `mask_unreliable` (EXP-025 sửa lại).

**Việc cập nhật:** RPT-015 §5a sửa câu "prompt không giúp" → "prompt không lấy lại chi tiết đã mất" (GPT); đọc bài CableInspect-AD đầy đủ (bảng kết quả AD vs VLM) trước khi viết FID / EXP; rà SAM License + licence weights DINOv2 / backbone PatchCore trước khi dùng cho khách.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-17 | Andy #727: nhận trả lời **GPT** (`LVL-CONS-025/gpt.md`) → §2 thêm 16 dòng; kiểm V1 CableInspect-AD / PatchCore / Qwen3-VL report; **§3 tổng hợp 3 nguồn** (đồng thuận, bất đồng + cách giải, 3 việc đề xuất) — chờ Andy duyệt |
| v0.9 | 2026-10-17 | Andy #726: nhận trả lời **Grok** (`LVL-CONS-025/grok.md`) → §2 thêm 15 dòng; kiểm V1 2 nguồn arXiv (AnomalyDINO, WinCLIP) — số trích đúng |
| v0.8 | 2026-10-17 | Andy #725: nhận trả lời **Pilot** (`LVL-CONS-025/pilot.md`, chép nguyên văn từ `Andy_Note/Pilot.md`) → §2 7 dòng; Pilot không dẫn nguồn ngoài (thiếu §1.8); chờ GPT / Grok |
| v0.7 | 2026-10-17 | Andy #724: **viết lại §1** theo logic bài toán → pipeline (ví dụ một ảnh) → dữ liệu → bằng chứng theo 4 câu hỏi (a–d) → cơ chế (ví dụ vết 20 px) → **bảng hướng theo bước** (Đo M1–M3 · Tìm F1–F5 · Vẽ S1–S3 · Đặt tên N1–N5 · Gold G1 · Mốc trần T1, mỗi hướng có giả thuyết / ví dụ / rủi ro) → **13 câu hỏi nhóm A–F** (đánh số lại; nội dung 13 câu cũ gộp vào) → **§1.8 yêu cầu nguồn nghiên cứu mới nhất** (bài, năm, link, dataset, số; trong phòng vs ngoài trời; chi phí 6 GB; licence; mức tin); thêm kết quả thăm dò EXP-029 (dry); bảng §2 thêm cột "Nguồn họ dẫn"; Word `request_v0.7` |
| v0.6 | 2026-10-17 | Andy #720 / #721: thêm ý **11** mask có tên lớp (Mask2Former có giám sát / SAM 3 không lớp / phân đoạn từ vựng mở) + **Q13**; Word `request_v0.6` |
| v0.5 | 2026-10-17 | Andy #719: thêm ý **10** mask trước / kết hợp + **Q12**; Word `request_v0.5` |
| v0.4 | 2026-10-17 | Andy #717 / #718: thêm ý **9** phương án dự phòng (D1 DINOv2 kNN · D2 PatchCore · D3 EfficientAD / PaDiM · D4 CLIP có chữ; chia vai) + **Q11** ("mắt" nào cho kNN, khi nào kích hoạt dự phòng); Word `request_v0.4` |
| v0.3 | 2026-10-17 | Andy #716 "đưa vào request tư vấn": ý 8 thêm đánh giá 3 cách (nghiêng (ii)), thứ tự token ảnh → corpus chữ, thiết kế đo trên Hydro; Q10 hỏi thêm thứ tự, chuẩn hoá xác suất, gộp mô tả, lớp "bình thường"; Word `request_v0.3` |
| v0.2 | 2026-10-17 | Andy #715: thêm ý tranh luận **8** (corpus chữ mô tả từng loại lỗi — 3 cách dùng + phản biện) + **Q10**; Word `request_v0.2` |
| v0.1 | 2026-10-17 | Soạn câu hỏi — Andy #714: ghi lại tranh luận #696–#713 (7 ý) + Q1–Q9; chờ Andy gửi GPT / Grok / Copilot |
