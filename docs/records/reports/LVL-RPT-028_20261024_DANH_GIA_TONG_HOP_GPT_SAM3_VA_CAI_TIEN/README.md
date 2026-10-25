# LVL-RPT-028 — Đánh giá tổng hợp: GPT + SAM 3 và các cải tiến tới hôm nay (LineVue)
ID: LVL-RPT-028 | Version: v0.2 | Status: DRAFT | Date: 2026-10-24
Truy vết: 3 slide James 09/10 ([all.jpg](../../source/20261009_james_slides/all.jpg)) · SRS-P1-001…006 · SRS-CS-007 · [FID-017 v1.9](../../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) · QĐ 104–115 · CA-044 · CA-051 · Andy #1601 / #1602
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** (làm căn cứ tự đánh giá và đề xuất với James) | Số: **V0** = đã đo / đọc trong repo · **V3** = ước lượng, chưa đo

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Đề bài | James **gợi ý** hướng: zero-shot / few-shot; prompt + định nghĩa lỗi + ảnh mẫu (anchors); ra mask + OBB; dùng GPT nếu khách cho dữ liệu public, không thì Qwen chạy tại chỗ. Cold start / Stage 1 / Stage 2 chỉ là đề xuất; hiệu suất chưa ai biết → **Andy tự đo, tự đánh giá, tự đề xuất** |
| Chuẩn đầu tiên đã đo | **GPT + SAM 3:** tìm vùng lỗi được ở mức vừa (LineVue box F1 0,44 trên dev; Hydro F1 0,69, mask gần trần SAM 3) nhưng **không gọi đúng tên lỗi** |
| Cải tiến tới hôm nay | Có nguồn tìm vùng **chạy tại chỗ, không tốn tiền** (bản đồ bất thường S4 + S5 + Qwen xác minh) ngang GPT về F1 trên dev · biết Qwen hợp **xác minh**, không hợp **tìm** · có **thước đo độc lập** (GT3) và phát hiện số dev bị thổi phồng |
| Đánh giá chung | **Zero-shot / few-shot thuần chưa đủ** để ra annotation chính xác kèm tên lỗi trên LineVue. Hai lỗ hổng lớn: **recall thấp** (trên GT3 chỉ 21–28 % vết được tìm ra) và **chưa gọi được tên lỗi** |
| Đề xuất | Kiến trúc lai: tìm vùng (GPT hoặc bản đồ + Qwen) → SAM 3 mask → OBB → **gọi tên bằng ảnh mẫu (anchors)** → người duyệt → model riêng. Thử nghiệm tiếp: (1) gọi tên bằng ảnh mẫu trên LineVue · (2) GPT + SAM 3 trên GT3 làm chuẩn · (3) thước mask / OBB |

## 1. Đề bài và cách hiểu
| Mục | Theo slide James | Ghi chú |
|---|---|---|
| Hướng kỹ thuật | VLM (GPT nếu public · Qwen tại chỗ) tìm vật → SAM 3 tạo mask → OBB | Slide 1 ô 3–4 |
| Đầu vào cho model | Định nghĩa lớp: type · **anchors** (ảnh mẫu) · prompt | Slide 1 ô 1 |
| Cách học | Zero-shot / few-shot lúc đầu; sau đó vòng 2 stage: người sửa → model riêng học | Slide 1–2 (đề xuất) |
| Việc Phase 1 | (1) thử GPT trên ~50 ảnh LineVue · (2) đánh giá Qwen tại chỗ, **so độ chính xác bounding box với GPT** · (3) dựng pipeline một người dùng | Slide 3 |
| Thước | Gold set chấm mọi model, **không bao giờ dùng để train** | Slide 1 |
| Ý Andy (#1601) | Các stage chỉ là gợi ý; hiệu suất chưa biết; GPT chưa annotate đúng tên lỗi → cần cải tiến tích hợp thêm sau GPT + SAM 3 | Đánh giá này trả lời ý đó |

## 2. Một annotation cần 4 khả năng — đang ở đâu
| Khả năng | GPT + SAM 3 (chuẩn đầu tiên, V0) | Cải tiến hiện nay (V0) | Đánh giá |
|---|---|---|---|
| **① Tìm vùng lỗi** | Zero-shot cấp ảnh: bắt 64 % ảnh lỗi, báo nhầm 28 % ảnh tốt (EXP-037) · box cắt cáp ×2: **F1 0,44** (P 0,77 · R 0,31) trên gold dev (EXP-038) | Qwen tự tìm: F1 0,01–0,19 (EXP-040 / 041) · **bản đồ S4 + S5 + Qwen xếp hạng: dev F1 0,40–0,42** ≈ GPT nhưng precision thấp hơn nhiều (ΔP −0,47) · **GT3 độc lập: 54–76 % nháp đúng chỗ, chỉ 21–28 % vết được tìm ra** (EXP-044 §4d) | Tiến bộ lớn nhất; **recall vẫn thấp**; GPT chưa đo trên GT3 |
| **② Mask** | SAM 3 từ box GPT: Hydro mIoU **0,425**, gần trần 0,48 (box chuyên gia) | Không đổi (cùng SAM 3) | Box đúng thì mask tốt; LineVue **chưa có thước mask độc lập** (CA-044) |
| **③ OBB** | Suy ra từ mask (`masks.obb_from_mask`) | — | **Chưa đo** trên LineVue |
| **④ Gọi đúng tên lỗi** | **GPT không làm được**, kể cả có định nghĩa (EXP-037) · Qwen cũng không | **Chưa thử trên LineVue** · trên **Hydro**: so ảnh mẫu DINOv2 (EXP-034), khi vùng đã đúng: **top-1 0,53 / top-3 0,82** với 5 ảnh mẫu / lớp | **Lỗ hổng lớn nhất**; đúng là "anchors" trên slide 1 |

## 3. Hành trình thử nghiệm — thử gì, kết quả, bài học
| Giai đoạn | Thử | Kết quả (V0) | Bài học | Nguồn |
|---|---|---|---|---|
| Zero-shot Qwen | Hỏi bằng chữ, box / point, 13 cấu hình | Tốt nhất F1 0,19; nháp làm Andy sửa **chậm hơn vẽ tay** | Qwen không tự tìm vết được | EXP-017 / 036 / 040 / 041 |
| Zero-shot GPT | Hỏi mở, cắt dải cáp phóng to | F1 0,44; không gọi đúng tên | GPT tìm vùng khá, không phân lớp | EXP-037 / 038 |
| Few-shot Qwen | 1 ví dụ dương + 1 âm trong prompt; Qwen trên dải S2 | Không cải thiện (INCONCLUSIVE) | Few-shot kiểu "nhét ảnh vào prompt" không giúp | EXP-049 / 050 |
| Bản đồ bất thường | DINOv2 · PatchCore · AnomalyCLIP | Cấp ảnh AUROC 0,845; thước box: S5 0,675 ≈ S4 0,657 > S3 0,579 | Nguồn tìm vùng tại chỗ tốt nhất, không tốn tiền | EXP-031 / 046 |
| Qwen làm "giám khảo" | Chấm điểm vùng đề xuất | +0,03–0,05 AUROC, lặp lại 4 lần; cổng nâng precision 0,59 → 0,76 | Qwen hợp **xác minh**, không hợp **tìm** | EXP-044 / 048 |
| Cách dựng đề xuất | 3 vs 10 vùng / nguồn | +0,034 F1 chỉ nhờ đổi cách dựng | Chi tiết dựng quan trọng ngang chọn model | EXP-046 §4l |
| Làm sạch kho ảnh lành | Kho Hydro · lọc ngoại lai · bỏ theo mẫu vết | Cả 3 không đạt | Kho "good" của khách 82–88 % có vết; vết không phải ngoại lai | EXP-046 §4f–§4i |
| Đo cho đúng | Gold vẽ mù GT3 (24 ảnh, 122 box) | Số dev bị thổi phồng (gold dev dựng từ chính đề xuất) | Không có thước độc lập thì kết luận sai | CA-044 · CA-051 |
| Model riêng | RF-DETR pilot 41 ảnh / 130 box | Đường ống chạy; F1 GT3 rất thấp | Stage 2 cần vài trăm ảnh nhãn | EXP-051 |

![Bản đồ bất thường trên ảnh LineVue — box Andy vẽ mù (lục) so vùng điểm cao S3 / S4 / S5 (đỏ)](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/figs/t39_maps.png)

## 4. Kết quả trên thước độc lập GT3 (task 38, 24 ảnh, 122 box Andy vẽ mù)
Hai cách chấm: **IoU 0,3** (định vị chặt — box Andy vẽ theo sợi rất mảnh, cạnh ngắn ~22 px, nên cách này đánh giá thấp) và **ghép tâm** (đề xuất có rơi đúng vết không, vết có được tìm ra không — CA-051).

| Cấu hình | F1 IoU 0,3 | P ghép tâm | R ghép tâm | F1 ghép tâm |
|---|---|---|---|---|
| Bản đồ S4 + S5, top 3 | 0,064 | 0,59 | 0,21 | 0,31 |
| S4 + S5 + Qwen xếp hạng, top 5 | 0,079 | 0,56 | 0,26 | 0,36 |
| S4 + S5 + cổng Qwen, top 3 | 0,081 | **0,76** | 0,21 | 0,33 |
| S3 + S4 + S5 + Qwen xếp hạng, top 5 | 0,096 | 0,57 | **0,28** | **0,37** |
| RF-DETR pilot (41 ảnh) | 0,02–0,03 | 0,84 | 0,09 | 0,16 |
| GPT + SAM 3 | **chưa đo trên GT3** | — | — | — |

**Đọc:** nháp **phần lớn đúng chỗ** nhưng **bỏ sót ~¾ số vết** → nút thắt là recall, không phải precision.

## 5. Phân bố lỗi LineVue khác Hydro
| Lớp | Hydro (276 lỗi) | LineVue gold v1 (188 vết) | LineVue task 39 (151 box, ảnh khách gọi "good") |
|---|---|---|---|
| crushed | 11 % | **39 %** | **45 %** |
| long scratch | 10 % | **30 %** | **30 %** |
| spaced strand | **35 %** | 19 % | 4 % |
| deposit | 18 % | 6 % | 6 % |
| broken / welded / bent | 26 % | 2 % | 1 % |

**Hệ quả:** thước và mục tiêu phải nhắm **crushed + long scratch** — hai lớp này lại là lớp khó với model riêng trên Hydro (F1 0,55 / 0,18, EXP-010) → rủi ro cao nhất nằm ở long scratch.

## 6. Đánh giá tổng
| Câu hỏi | Đánh giá | Mức |
|---|---|---|
| Zero-shot / few-shot thuần có đủ cho annotation chính xác kèm tên lỗi? | **Chưa đủ** — tìm vùng ở mức vừa (tốt nhất R ~0,3), không gọi tên | V0 |
| GPT + SAM 3 có dùng được? | **Có, làm nháp Stage 1** (EXP-038, Andy #1126) — không làm detector cuối | V0 |
| Cải tiến hôm nay có giá trị? | **Có:** nguồn tìm vùng tại chỗ ngang GPT trên dev, không tốn tiền; Qwen làm xác minh; **thước đo độc lập** | V0 |
| Đã ngang GPT chưa? | **Chưa biết trên thước độc lập** — trên dev: F1 ngang, precision thấp hơn nhiều | V0 |
| Model riêng có thể ngang GPT? | Có khả năng về box khi đủ nhãn (Hydro: RF-DETR 0,64 vs GPT 0,69); long scratch rủi ro | V3 |
| Chưa chứng minh | Gọi tên lỗi · mask / OBB trên LineVue · local vs GPT trên cùng thước độc lập | — |

## 7. Đề xuất — kiến trúc lai, đo được từng khâu
```
Tìm vùng:  GPT (khách cho public)  hoặc  bản đồ S4 + S5 + Qwen xác minh (tại chỗ)
   → SAM 3 tạo mask → OBB
   → GỌI TÊN bằng ảnh mẫu (anchors, few-shot so ảnh) — thay cho hỏi bằng chữ
   → người duyệt (Stage 1) → model riêng của dự án (Stage 2), chỉ giữ khi tốt hơn trên gold
```

| # | Thử nghiệm tiếp | Trả lời câu hỏi | Chi phí (V3) | Cần Andy |
|---|---|---|---|---|
| **1** | **Gọi tên bằng ảnh mẫu trên LineVue** — ảnh mẫu từ box Andy đã vẽ (task 39 + gold v1), thử trên 122 box GT3 | GPT không gọi tên được — ảnh mẫu có làm được không? (Hydro top-3 0,82) | vài phút CPU / GPU | không |
| 2 | GPT + SAM 3 trên GT3 | Chuẩn so sánh thật: local còn thua GPT bao xa | ~0,3 USD | ok tiền |
| 3 | Thước mask / OBB: SAM 3 từ box Andy, Andy đánh dấu đạt / không | Mask + OBB có dùng được trên LineVue? | ~20–30 phút Andy | có |
| 4 | Lô Stage 1 (~30 ảnh anomaly) chạy đúng pipeline, đo giờ công / ảnh | Stage 1 có tiết kiệm công so với vẽ tay? | ~1–1,5 giờ Andy / lô | có |

**Thứ tự đề xuất:** 1 → 2 → 3 → 4 (1 rẻ nhất, đánh đúng lỗ hổng lớn nhất).

## 8. Rủi ro
| Rủi ro | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Recall nháp thấp (21–28 %) | Andy vẫn vẽ phần lớn → Stage 1 có thể không tiết kiệm công | đo giờ công ngay lô đầu; thử thêm nguồn (GPT) cho vết bị bỏ sót |
| Gọi tên bằng ảnh mẫu chỉ mới chứng minh trên Hydro | Có thể kém trên LineVue | thử nghiệm #1 trước khi đưa vào pipeline |
| Thước nhỏ (GT3 24 ảnh) | Khoảng tin cậy rộng, dễ INCONCLUSIVE | mở rộng GT3 lên ~50 ảnh vẽ mù khi cần |
| Licence: AnomalyCLIP checkpoint, trọng số RF-DETR / Mask2Former | Chưa giao khách được | kiểm licence trước mọi bản giao khách |
| GPT gửi ảnh ra ngoài | Chỉ dùng khi khách cho phép | LineVue đã được phép (QĐ 36); khách khác hỏi trước |

## 9. Hỏi – đáp làm rõ (Andy #1611 trở đi — Andy #1612: mọi trao đổi ghi vào đây trước khi đi tiếp)
Thân báo cáo §0–§8 **chưa sửa**; chỗ nào cần sửa ghi ở cuối mỗi câu, Andy quyết.
**Phần A (§9.1–§9.23) — bám theo pipeline LineVue James đề xuất** (Andy #1615). Phần B — quy trình cải tiến đề xuất (Andy sẽ nêu tiếp). Các thử nghiệm phát sinh (EXP-052) làm **sau** khi thảo luận xong (QĐ 116).

### 9.1 Theo pipeline chính của James: GPT / Qwen + SAM 3 đạt được gì — prompt, box, point, mask, OBB, annotation, hiệu suất — và áp dụng thực tế được không? (Andy #1612)
**Trả lời ngắn:** pipeline **chạy được về kỹ thuật** (code đủ bước, đã chạy thông trên LineVue). Về **hiệu quả**: máy mới làm được **một phần** — tìm và tô đúng chỗ phần lớn những gì nó đề xuất, nhưng **chỉ thấy khoảng ¼ – ⅓ số vết** và **không gọi được tên lỗi**. Áp dụng thực tế hiện nay = **trợ lý một phần** cho người gán nhãn, chưa phải gán nhãn tự động. Có tiết kiệm giờ công thật hay không **chưa đo** (lô M0, RPT-027 §6).

**Bảng gọn (Andy #1613: ghi vào báo cáo):**

| Hạng mục | Kết quả (V0) |
|---|---|
| Prompt | hỏi mở (kiểu Andy) tốt nhất; hỏi 1 lớp / lượt → GPT báo "có" ở 50 % lượt lớp vắng; định nghĩa không sửa được |
| Box | GPT cắt cáp ×2 F1 **0,44** (P 0,77 · R 0,31, dev) · Qwen F1 **0,01–0,19** (box cả sợi cáp) |
| Point | kém box mọi model (GPT 0,32 vs 0,69 Hydro; LineVue ≤ 0,04) → **bỏ point, dùng box** |
| Mask (SAM 3) | Hydro mIoU 0,425 ≈ trần 0,483 · LineVue **chưa có thước độc lập** |
| OBB | code có · **chưa đo** trên LineVue |
| Tên lỗi | **không đạt** (GPT, Qwen) |
| Hiệu suất | Qwen 4B ~3 s / ảnh, 3,6 GB · SAM 3 0,38 s / ảnh · GPT ≈ 5 USD / 750 lượt |
| Stage 1 / 2 | pipeline 20 bước chạy thông · nháp Qwen làm sửa chậm hơn vẽ tay · RF-DETR pilot R 0,09 |
| Áp dụng ngay | GPT box → SAM 3 làm nháp Stage 1 · bản đồ S4 + S5 + Qwen làm gợi ý vị trí khi không gửi ảnh ra ngoài |
| Chưa áp dụng | tên lỗi tự động · mask / OBB không cần kiểm · model Stage 2 |
| Chưa biết | có tiết kiệm giờ công thật không → lô M0 |

**Cold start (slide 1)**

| Ô slide | Yêu cầu James | Đã đạt (V0) | Số | Nguồn |
|---|---|---|---|---|
| 1 Define class | type · anchors · prompts | **type:** 7 lớp Hydro + `other` (DEC-001 C2), sổ `linevue` 8 lớp · **prompts:** đã thử 3 kiểu · **anchors:** chưa thử trên LineVue | prompt mở (kiểu Andy) tốt nhất; hỏi 1 lớp / lượt (kiểu James) → GPT báo có lớp được hỏi ở **50 %** lượt lớp vắng, 1 vùng bị gán 2–7 lớp → F1 0,20; **thêm định nghĩa không sửa được** (F1 0,20) | EXP-037 Q3 · EXP-052 (DRAFT) |
| 2 Gold set | người gán nhãn bộ nhỏ, không bao giờ train | gold v1 / v2 (dev) · **GT3 vẽ mù** · gold_final chưa chấm; không ảnh gold nào vào train | gold v1: 50 ảnh / 188 vết · GT3: 24 ảnh / 122 box · gold_final `inspection_14` 226 ảnh | EXP-038 · EXP-044 §2.5 · QĐ 101 |
| 3 VLM finds items — **box** | Qwen tại chỗ; GPT nếu public | **GPT box tìm được vùng** · **Qwen box không** (trả box cả sợi cáp) | GPT cắt cáp ×2: **F1 0,44** (P 0,77 · R 0,31) LineVue dev · GPT nguyên khung F1 0,26 · GPT cấp ảnh R 0,64 / báo nhầm 28 % ảnh tốt · Hydro GPT F1 0,69 · **Qwen F1 0,01–0,19** (241 / 250 lượt = box cả sợi) | EXP-037 · 038 · 040 · 041 |
| 3 VLM finds items — **point** | (box hoặc point) | **point kém box rõ** với cả GPT và Qwen | GPT point Hydro F1 0,32 (box 0,69) · LineVue point ≤ 0,04 · Qwen point Hydro F1 0,21–0,26 · SAM 3 từ box mIoU 0,420 > từ point 0,271 → **chọn box** | EXP-004 · 025 · 037 · 038 |
| 3' (thêm, ngoài slide) | — | nguồn tại chỗ: bản đồ bất thường S4 + S5 + Qwen xác minh (khi khách không cho public) | GT3: đúng chỗ **P 0,54–0,76** · tìm ra **R 0,21–0,28** (ghép tâm) | EXP-044 §4d · QĐ 113 |
| 4 SAM 3 → **mask** | box prompt → mask | **Hydro: đạt** gần trần · **LineVue: chưa có thước độc lập** | Hydro: GPT box → mask mIoU **0,425** ≈ trần box chuyên gia 0,483 · theo lớp (box chuyên gia) 0,28 spaced – 0,70 welded · LineVue: mask gold = chính SAM 3 → vòng tròn | EXP-003 · 037 · 042 (CA-044) |
| 4 SAM 3 → **OBB** | mask → OBB | code có (`masks.obb_from_mask`), xuất được vào nháp | **chưa đo** độ đúng OBB trên LineVue | RPT-028 §2 ③ |
| 5 Good enough? | chấm nháp trên gold | GPT + SAM 3 **được Andy chấp nhận làm nháp** cold start · Qwen một mình: không đạt | F1 0,44 (dev, có thể lạc quan — CA-044) | EXP-038 · Andy #1126 |
| — **Gọi tên lỗi** (annotation có lớp) | (ngầm trong "define class") | **không đạt** với GPT và Qwen | tên GPT ("surface abrasion / gouge") giống nhau trên ảnh lỗi và ảnh tốt; Qwen tự đặt tên chung chung | EXP-018 · 036 · 037 |

**Vòng 2 stage (slide 2)**

| Bước | Đã đạt (V0) | Số | Nguồn |
|---|---|---|---|
| Stage 1: nháp → SAM 3 → người sửa CVAT → nhãn lưu | **chạy thông** bằng `python -m lvl.pipeline linevue <bước>` (20 bước) | lô `s1b002` = **CVAT task 35**: 20 ảnh, 45 phút, 57 nhãn duyệt — **nháp Qwen làm sửa chậm hơn vẽ tay** (Andy #1224) · chưa đo giờ công với nháp GPT / S4 + S5 | EXP-040 · RPT-027 §2 |
| Stage 2: train model riêng → nháp | RF-DETR **chạy được** trên nhãn LineVue | pilot 41 ảnh: P 0,84 · **R 0,09** (GT3 ghép tâm) · 5 phút / lần, 4,6 GB · tham chiếu Hydro F1 0,64–0,66 | EXP-051 · EXP-010 |
| Giữ model khi tốt hơn trên gold | code có (`pipeline keep`) | chưa có model LineVue nào đủ tốt để giữ | RPT-027 §2 bước 8 |

**Việc Phase 1 (slide 3)**

| Việc | Đã đạt (V0) | Số |
|---|---|---|
| 1 GPT test ~50 ảnh LineVue | **xong** | 750 / 750 lượt, 0 lỗi, ≈ **5 USD** (1,93 M token vào) — EXP-037 |
| 2 Qwen tại chỗ: benchmark + so box với GPT | **xong một phần** | Qwen3-VL-4B nf4 **~3 s / ảnh**, VRAM **3,6 GB** (EXP-036 / 040) · SAM 3 **0,38 s / ảnh** (EXP-003) · box: **Qwen F1 0,07 vs GPT 0,44** (gold v1, EXP-038) · bảng benchmark tổng (CT-036) **chưa làm** |
| 3 Pipeline một người dùng | **xong về code** | FID-008, 20 bước, chạy thông trên LineVue (EXP-040) |

**Áp dụng thực tế được không?**

| Phần | Áp dụng ngay | Lý do (V0) |
|---|---|---|
| GPT box (cắt cáp ×2) → SAM 3 mask làm **nháp Stage 1** | **Có** (LineVue được phép gửi — QĐ 36) | đúng chỗ 77 %, rẻ (~0,3 USD / 24 ảnh GT3 — V3); nhưng chỉ thấy ~31 % vết (dev, lạc quan) → người vẫn vẽ phần lớn |
| Bản đồ S4 + S5 + Qwen (khách không cho public) | **Có, như gợi ý vị trí** | đúng chỗ 54–76 %, tìm ra 21–28 % vết (GT3), 0 USD |
| Qwen một mình tìm vết | **Không** | F1 ≤ 0,19; nháp làm chậm hơn vẽ tay |
| Point thay box | **Không** | kém box với mọi model |
| Tên lỗi tự động | **Không** | GPT / Qwen không làm được; ảnh mẫu chưa thử (EXP-052) |
| Mask / OBB tự động không cần kiểm | **Chưa** | chưa có thước độc lập trên LineVue (thử nghiệm #3 §7) |
| Model riêng Stage 2 thay nháp | **Chưa** | mới 41 ảnh nhãn, R 0,09 — cần vài trăm ảnh |

**Còn thiếu để nói "áp dụng được" một cách có bằng chứng:** (1) giờ công Andy / ảnh khi sửa nháp so với vẽ tay (lô M0) · (2) GPT + SAM 3 trên GT3 (cùng thước với nguồn local — thử nghiệm #2) · (3) thước mask / OBB (#3) · (4) gọi tên bằng ảnh mẫu (#1, EXP-052).

**Cần sửa thân báo cáo? (Andy quyết)** §0 / §6 câu "ngang GPT" chỉ đúng trên dev — nên ghi rõ "chưa so trên GT3" · §2 ④ thêm số Hydro K = tất cả (top-1 0,70 / top-3 0,90) · §3 dòng "Few-shot Qwen" thu hẹp: EXP-049 chỉ thử câu hỏi có / không lỗi, chưa thử gọi tên.

### 9.2 Point đã bỏ, box cho mask tốt hơn. GPT không nhận dạng được tên lỗi phải không? Trong pipeline này có cách nào để anchors đề xuất đúng nhãn cho từng box lỗi? (Andy #1613)
**Point / box — đúng.** Point kém box với mọi model; SAM 3 từ box mIoU 0,420 > từ point 0,271 (EXP-025); GPT box → mask 0,425 vs GPT point → mask 0,137 (EXP-037) → pipeline dùng **box → SAM 3 → mask → OBB**.

**GPT gọi tên lỗi — đúng là không, trong những cách đã thử** (V0):

| Cách đã thử | Kết quả | Nguồn |
|---|---|---|
| Hỏi mở, GPT tự đặt tên | tên chung chung ("surface abrasion / gouge"), **giống nhau trên ảnh lỗi và ảnh tốt** | EXP-037 Q1 |
| Hỏi 1 lớp / lượt (kiểu James) | báo "có" ở 50 % lượt lớp **vắng**; 1 vùng bị gán 2–7 lớp | EXP-037 Q3 |
| Thêm định nghĩa lớp bằng chữ | không sửa được (F1 0,20; sai lớp 0,31 vs 0,36) | EXP-037 Q3 (Jd) |
| **Chưa thử** | GPT xem **ảnh mẫu từng lớp trong prompt** rồi chọn lớp | — |

**Cách để anchors ra nhãn cho từng box** — bước gọi tên đặt **sau SAM 3**, box đã có:
```
box (GPT / bản đồ S4 + S5 + Qwen) → SAM 3 mask → cắt vùng
   → DINOv2 → vector → so với kho ảnh mẫu (anchors) của từng lớp
   → top-3 tên + điểm giống → trạng thái: suggest / uncertain_known / possible_new_class
   → CVAT: thuộc tính lớp điền sẵn top-1, người chọn lại nếu sai
   → nhãn đã duyệt → thêm vào kho anchors (kho lớn dần) → Stage 2 học cả box lẫn tên
```

| # | Cách | Đã có gì (V0) | Số | Hợp lúc nào | Rủi ro |
|---|---|---|---|---|---|
| A | **So ảnh với anchors** (DINOv2 kNN, FID-015) | code `src/lvl/anchors.py` (kho, điểm lớp, `suggest` 3 trạng thái, coverage–accuracy) · **chưa nối vào `pipeline draft`** | Hydro, vùng đúng: K = 5 top-1 0,53 / top-3 0,82 · K = tất cả 0,70 / 0,90 (EXP-034) · LineVue: **chưa đo** (EXP-052 DRAFT) | **ngay** — đã có 169 box có lớp trên `train_fit` (task 39 + s1b002; **gold v1 không được làm ảnh mẫu** — FID-015 §9, CA-052) | lớp giống nhau (crushed ↔ deposit) · box mảnh · cùng video lạc quan |
| B | VLM xem ảnh mẫu trong prompt rồi chọn lớp (GPT / Qwen) | chưa có | chưa đo · gần nhất: Qwen 1 dương + 1 âm cho câu có / không → không cải thiện (EXP-049) | nếu A kém | tốn token (nhiều ảnh / lượt); Qwen 4B ít ảnh / lượt; GPT gửi ảnh ra ngoài |
| C | Bộ phân loại nhẹ trên vector DINOv2 (logistic), học từ nhãn đã duyệt | chưa có (EXP-043 cùng ý nhưng trên vector Qwen, DRAFT) | chưa đo | khi mỗi lớp có vài chục nhãn | cần nhãn cân lớp |
| D | Model riêng Stage 2 nhiều lớp (RF-DETR) học box + tên cùng lúc | adapter có; pilot EXP-051 1 lớp | pilot R 0,09; Hydro 7 lớp F1 0,64–0,66 (EXP-010) | khi vài trăm ảnh nhãn | lớp hiếm; long scratch khó |

**Đề xuất (Andy quyết):** A trước (EXP-052, 0 USD, vài phút GPU) → đạt thì nối A vào `pipeline draft` (điền sẵn lớp trong CVAT) · kém thì thử B với GPT trên GT3 (cần ok tiền) · C / D tự đến khi nhãn duyệt tích luỹ. Anchors **lấy từ dữ liệu của chính dự án**, không dùng ảnh Hydro (FID-016).

### 9.3 Ghi lại và đưa cả hai phương án + A–D vào thử nghiệm (Andy #1614)
Đã đưa vào **[EXP-052 v0.2](../../../../experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/README.md)** (DRAFT): 5 nhánh cùng ảnh mẫu (169 box `train_fit`), cùng 122 box GT3, dự đoán hết rồi chấm một lần:

| Nhánh | Phương án | Chi phí (V3) |
|---|---|---|
| A | cắt vùng → DINOv2 → so ảnh mẫu (kNN) | vài phút GPU |
| B-Qwen / B-GPT (+ B0 đối chứng không ảnh mẫu) | **đưa ảnh mẫu từng lớp vào prompt**, VLM chọn 1 tên trong danh sách | Qwen 0 USD · GPT ~1 USD |
| C | logistic trên vector DINOv2 | CPU |
| D | RF-DETR nhiều lớp (tự tìm vùng + gọi tên) — mốc tham chiếu | ~10 phút GPU |

**Andy đồng ý cả 4 điểm (QĐ 116, #1615):** FID-015 v1.1 thêm B, C (Claude soạn, Andy duyệt văn bản) · làm D · ok ~1 USD B-GPT · tiêu chí ĐẠT — **làm sau khi thảo luận RPT-028 xong**. **Sửa thân báo cáo thêm (Andy quyết):** §7 #1 ghi "task 39 + gold v1" → bỏ gold v1 (CA-052).

### 9.4 Toàn bộ kết quả RPT-028 đã thử trên dataset nào? Đã thử nguyên pipeline Stage 0, 1, 2 chưa? (Andy #1615)
**Hai dataset** (V0, thẻ DS):

| Dataset | Là gì | Cỡ | Nhãn | Dùng cho |
|---|---|---|---|---|
| **Hydro CableInspect-AD** ([LVL-DS-001](../../datasets/LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md)) | dataset công khai (CC BY-NC-SA 4.0, **chỉ nội bộ**), làm "dự án mô phỏng" khi chưa có nhãn khách | 4.798 khung video, 3 cáp, 18 video | **chuyên gia**: 3.864 box, 976 mask, 7 lớp, 193 lỗi vật lý | số Hydro trong RPT-028: GPT F1 0,69 · mask 0,425 / trần 0,483 · point · ảnh mẫu 0,53 / 0,82 · RF-DETR 0,64 |
| **LineVue** ([LVL-DS-002](../../datasets/LVL-DS-002_20261017_LINEVUE.md)) | dữ liệu khách thật | 2.241 ảnh 1920 × 1080 (anomaly 1.250 · good 991), 13 lượt kiểm tra | **khách chỉ chia thư mục anomaly / good — 0 box, 0 lớp**; mọi box có lớp do **Andy** vẽ / duyệt | mọi số LineVue: gold v1 (50 ảnh, 188 vết, dev) · **GT3** (24 ảnh `hold`, 122 box vẽ mù) · task 39 + s1b002 (41 ảnh, 169 box `train_fit`) |

**Pipeline Stage 0 / 1 / 2 đã thử tới đâu:**

| Stage | Hydro | LineVue |
|---|---|---|
| **0 — cold start** (VLM / bản đồ → SAM 3 → good enough?) | ✅ đủ: Qwen / GPT box + point, SAM 3 mask / OBB (EXP-001–004, 025, 037) | ✅ đủ: Qwen / GPT, bản đồ S3–S5, Qwen xác minh, SAM 3, chấm gold v1 + GT3 (EXP-017 / 018 / 036–038 / 040–048); GPT + SAM 3 được Andy chấp nhận (#1126) |
| **1 — nháp → người sửa CVAT → nhãn** | ⚠️ **mô phỏng**: đếm thao tác so nhãn chuyên gia, không có người sửa thật — sửa nháp ~6–7 thao tác / khung vs ~1 khi vẽ từ đầu (EXP-005 / 008) | ⚠️ **chạy thật, 1 lô**: lô `s1b002` = task 35 — **Andy sửa xong 20 / 20 ảnh** (45 phút, 57 nhãn); vòng dừng sau lô này vì nháp Qwen làm sửa chậm hơn vẽ tay — Andy #1224, EXP-040) · **lô với nguồn mới (GPT / S4 + S5) chưa chạy** (M0) |
| **2 — train model riêng → chấm gold → giữ** | ✅ nhưng **train trên nhãn chuyên gia** (thay cho nhãn người duyệt): RF-DETR 7 lớp F1 0,64–0,66, luật giữ mô phỏng KEPT 3 seed (EXP-010) · đường học ~1.600 khung (EXP-012) · đo công sửa nháp Stage 2 (EXP-039) **chưa chạy** | ⚠️ **pilot**: RF-DETR 1 lớp, 41 ảnh — R 0,09 (EXP-051); chưa có model nào giữ được |
| **Trọn vòng** 0 → 1 → 2 → giữ → nháp lô sau, người thật | ❌ chưa | ❌ chưa |

**Kết luận:** Stage 0 thử đủ trên cả hai. Stage 1 và Stage 2 mới thử **từng khúc** (Hydro mô phỏng bằng nhãn chuyên gia; LineVue dừng ở Stage 1 và pilot Stage 2). **Chưa dataset nào chạy trọn vòng 2 stage với người sửa thật** — số "Stage 2 tốt" (0,64) là Hydro với nhãn chuyên gia, chưa chứng minh trên nhãn Andy duyệt.

### 9.5 Áp dụng cho khách mới thật thì quy trình có chạy được không? Có phải train data không? (Andy #1615)
**Chạy được về code** — dự án mới = `pipeline init` + Class Card, không viết lại (FID-008); nhưng **chưa chạy với khách thứ ba nào** (V3). **Có cần train hay không tùy khâu:**

| Khâu | Cần dữ liệu khách? | Cần train? | Khách mới phải làm / đưa gì | Bằng chứng |
|---|---|---|---|---|
| Định nghĩa lớp | danh sách lớp + định nghĩa | không | tên lớp, định nghĩa, **vài ảnh mẫu / lớp** (anchors — người khoanh) | slide 1 ô 1 |
| Gold set | **có** — người gán nhãn bộ nhỏ | không (gold không bao giờ train) | ~25–50 ảnh vẽ mù (LineVue: GT3 24 ảnh / 122 box) | slide 1 ô 2 |
| Tìm vùng — GPT | ảnh gửi ra ngoài | **không** (zero-shot) | khách cho phép gửi ảnh | EXP-037 / 038 |
| Tìm vùng — tại chỗ S5 AnomalyCLIP | không | **không** (checkpoint có sẵn — licence chưa kiểm) | — | EXP-046 |
| Tìm vùng — tại chỗ S4 PatchCore | **ảnh "good" của khách** làm kho bình thường | không train, nhưng **fit** kho ảnh good (không cần nhãn) | ảnh good thật sự lành — LineVue: kho good khách **82–88 % có vết**, làm sạch tự động không đạt | EXP-046 §4f–§4i |
| Qwen xác minh | không | không (zero-shot) | GPU tại chỗ (~3,6 GB) | EXP-044 / 048 |
| SAM 3 mask → OBB | không | **không** | — | EXP-003 / 037 |
| Gọi tên lỗi bằng ảnh mẫu | ảnh mẫu của khách | **không** với A / B (so ảnh / prompt) · C học nhẹ trên nhãn đã duyệt | ảnh mẫu đủ mỗi lớp | EXP-034 (Hydro) · EXP-052 (chưa chạy) |
| Stage 1 người sửa | — | không | người sửa trong CVAT (~1–1,5 giờ / 30 ảnh — V3) | RPT-027 §3 |
| Stage 2 model riêng | **nhãn đã duyệt của chính khách** | **có — bắt buộc**, mỗi khách một model, dữ liệu không gộp | vài trăm ảnh nhãn (Hydro: ~1.600 khung đạt 0,9 × mức tốt nhất) | slide 1–2 · EXP-010 / 012 |

**Trả lời ngắn:** giai đoạn đầu (cold start + Stage 1) **không phải train** — chỉ cần khách cho định nghĩa lớp, vài ảnh mẫu, một gold nhỏ do người vẽ, và (nếu dùng S4) một kho ảnh good thật sự lành. **Stage 2 thì phải train** trên nhãn đã duyệt của chính khách — đây là cách duy nhất đã chứng minh được độ chính xác cao (Hydro 0,64) và gọi tên theo lớp. **Rủi ro khi đưa khách mới:** (1) chất lượng nháp hiện chỉ tìm ~¼–⅓ vết (LineVue) → công người ở Stage 1 lớn · (2) chưa đo giờ công thật · (3) licence checkpoint AnomalyCLIP / RF-DETR / Mask2Former chưa kiểm cho bản giao khách · (4) khách không cho gửi ảnh → không có GPT, nguồn tại chỗ yếu hơn.

### 9.6 Dùng LineVue như khách mới — đã nghiệm thu được pipeline và yêu cầu James chưa? (Andy #1616)
**Trả lời ngắn: chưa nghiệm thu trọn.** Cold start (slide 1) **chạy đủ 5 ô, nhưng "good enough" chưa được chứng minh** (đính chính — §9.7, CA-053); Stage 1 (slide 2 trên) **chạy được nhưng chưa có lô đạt**; Stage 2 (slide 2 dưới) **chưa chạy trên LineVue**; Phase 1 (slide 3) đạt 4 / 7 việc, 2 một phần, **"vòng gán nhãn lõi" chưa đạt**. Đối chiếu từng yêu cầu SRS (đề bài James) — V0:

| Yêu cầu (SRS) | Nội dung | LineVue | Bằng chứng / còn thiếu |
|---|---|---|---|
| CS-001 | lớp = type · anchors · prompts | ⚠️ một phần | type (sổ `linevue` 8 lớp) + prompts đã thử; **anchors chưa có trong pipeline**, Class Card chưa dựng (RPT-027 §2) → EXP-052 |
| CS-002 | gold set nhỏ do người gán | ✅ | gold v1 50 ảnh (dev) · **GT3** 24 ảnh vẽ mù |
| CS-003 | gold không bao giờ train | ✅ | kiểm vai trò trước train (EXP-051 §1); đề xuất sai CA-052 bắt trước khi chạy |
| CS-004 | gold chấm mọi model | ⚠️ một phần | nguồn local + RF-DETR đã chấm GT3; **GPT chưa chấm GT3** (thử nghiệm #2) |
| CS-005 / 006 | VLM tìm vật (box / điểm); Qwen tại chỗ, GPT khi được phép | ✅ chạy | GPT tìm được (F1 0,44 dev), Qwen không (≤ 0,19); LineVue được gửi AI ngoài (D-07) |
| CS-007 | SAM 3 box → mask → OBB | ⚠️ chạy, chưa đo | chưa có thước mask / OBB độc lập (thử nghiệm #3) |
| CS-008 / 009 | chấm nháp trên gold → good enough → Stage 1 | ⚠️ chạy, **chưa có ngưỡng** | sổ ghi ô 5 = YES theo QĐ 79 (bỏ ngưỡng, cho đi tiếp để đo) trên **nháp Qwen** F1 ~0,01; GPT + SAM 3 F1 0,44 **chưa đi qua ô 5 trong sổ** (§9.7) |
| ST1-001…004 | lô → VLM → SAM 3 → người sửa CVAT → lưu nhãn | ⚠️ chạy, chưa đạt | lô `s1b002` = task 35 **xong 20 / 20 ảnh** (57 nhãn); không chạy lô tiếp vì nháp Qwen chậm hơn vẽ tay (EXP-040) · **lô với nguồn GPT / S4 + S5 chưa chạy** (M0) |
| ST1-005 / 006 | "đủ nhãn để train?" → lặp / sang Stage 2 | ✅ kỹ thuật | sổ ghi trạng thái lớp (4 lớp `ENOUGH_LABELS (pilot)`, RPT-027 §2) |
| ST1-007 | cold start thất bại → người gán từ đầu | ✅ | task 39 (vẽ từ đầu, 151 box) |
| ST2-001 | train model v1 trên mọi nhãn đã duyệt | ⚠️ pilot | RF-DETR 1 lớp, 41 ảnh, **chạy ngoài lệnh pipeline** (`exp051.py`), R 0,09 |
| ST2-002 | model nháp **box và mask** | ❌ | chưa có model mask LineVue |
| ST2-003 | người sửa nháp Stage 2 trong CVAT | ❌ | chưa chạy |
| ST2-004 / 006 | train lại khi đủ N nhãn mới / lặp | ❌ | chưa chạy |
| ST2-005 | giữ model chỉ khi tốt hơn trên gold | ❌ (LineVue) | code `pipeline keep` có; chỉ mô phỏng trên Hydro (EXP-010) |
| P1-001 | GPT ~50 ảnh LineVue, xem bằng mắt | ✅ | EXP-037 (50 ảnh, ~5 USD); 50 ảnh bàn giao (QĐ 65) chạy khi bàn giao |
| P1-002 | đánh giá Qwen tại chỗ | ✅ | EXP-017 / 018 / 036 / 040 / 041 / 044 |
| P1-003 | benchmark thực thi tại chỗ | ⚠️ một phần | số rải rác (Qwen ~3 s / ảnh, 3,6 GB · SAM 3 0,38 s / ảnh); **bảng tổng (CT-036) chưa làm** |
| P1-004 | so độ chính xác box Qwen vs GPT | ✅ | cùng 50 ảnh gold v1: Qwen 0,07 vs GPT 0,44 (EXP-038) |
| P1-005 | pipeline một người dùng | ✅ | `python -m lvl.pipeline`, 20 bước (FID-008) |
| P1-006 | tích hợp vòng gán nhãn lõi | ❌ | = ADD-11a dưới |
| P1-007 | hạ tầng Phase 1 | ✅ | CVAT tại chỗ, môi trường GPU, sổ dự án |

**Tiêu chí nghiệm thu (SRS §4 — slide không ghi tiêu chí; Claude đề xuất, Andy duyệt tách 11a / 11b #985):**

| Mã | Tiêu chí | LineVue |
|---|---|---|
| ADD-09 | GPT ~50 ảnh, xem bằng mắt **và ghi lại** | ✅ EXP-037 |
| ADD-10 | số thực thi tại chỗ + box Qwen vs GPT **trên cùng ảnh** | ⚠️ box ✅ (cùng 50 ảnh); bảng thực thi tổng chưa có |
| **ADD-11a** | **nối liền kỹ thuật:** ≥ 1 lớp đi hết lô → nháp → CVAT → nhãn duyệt → "đủ nhãn?" → train → đánh giá → ghi quyết định, có sổ + truy vết | ❌ **chưa** — LineVue dừng ở Stage 1 (EXP-040 ô 10); train pilot chạy ngoài pipeline |
| ADD-11b | bằng chứng model: giữ / bỏ dựa trên gold đủ đơn vị | ❌ chưa có model LineVue để quyết |

**Để nghiệm thu được trên LineVue (đề xuất, V3):**

| Bước | Việc | Đóng yêu cầu | Andy | Ước |
|---|---|---|---|---|
| 1 | Lô Stage 1 M0 (~30 ảnh anomaly): nháp GPT hoặc S4 + S5 → SAM 3 → CVAT → Andy sửa → pull, đo giờ công | ST1-001…004 | sửa ~1–1,5 giờ | 1–2 ngày (RPT-027 §6) |
| 2 | `pipeline train` RF-DETR trên **mọi** nhãn đã duyệt (qua lệnh pipeline, không qua script riêng) → chấm GT3 → `pipeline keep` ghi quyết định | ST2-001 / 005 · **ADD-11a** | — | ~1 giờ |
| 3 | Model vừa giữ (hoặc nháp cũ nếu bỏ) làm nháp lô 2 → Andy sửa → ghi | ST2-002 / 003 · ADD-11a đủ vòng | ~1 giờ | 1 ngày |
| 4 | Bảng benchmark tổng (CT-036) | P1-003 · ADD-10 | — | vài giờ |
| 5 | GPT + SAM 3 trên GT3 · thước mask / OBB · anchors (EXP-052) | CS-004 · CS-007 · CS-001 | ~20–30 phút | đã lên kế hoạch (§7, QĐ 116) |

**Lưu ý:** (1) ADD-11a chỉ cần **chạy trọn**, không đòi model tốt — đạt được trong vài ngày nếu làm bước 1–3. ADD-11b (model tốt hơn trên gold) cần nhiều lô nhãn hơn (RPT-027 §4: ~5 lô mới bắt đầu có ích — V3). (2) Mask Stage 2 (ST2-002) cần model mask LineVue — chưa có kế hoạch cụ thể. (3) Cột "Trạng thái" trong `docs/iso/SRS.md` §3 vẫn ghi "chưa làm" cho mọi dòng — **chưa cập nhật theo thực tế** (đề xuất cập nhật theo bảng trên, Andy duyệt).

### 9.7 "Cold start đạt" là đạt gì? (Andy #1617) — **đính chính**
**Trả lời thẳng:** chỉ đạt **về quy trình** (5 ô đã chạy và ghi sổ). **Chưa đạt về chất lượng** — chưa có ngưỡng "good enough", và quyết định YES trong sổ không dựa trên số đạt. Các chỗ trước đây ghi "cold start GPT + SAM 3 ĐÃ ĐẠT (Andy #1126)" là **nói quá** (CA-053): #1126 là **câu hỏi** của Andy ("kết luận cuối cùng là nên dùng gpt để detect và sam 3 mask?"), Claude **khuyến nghị**, không phải nghiệm thu theo tiêu chí.

**Sổ trạng thái LineVue** (`projects/linevue/state/events.jsonl`, V0):

| Ô slide 1 | Sổ ghi | Ngày / ai | Nghĩa thật |
|---|---|---|---|
| 1 Define class | 8 lớp `DEFINED` | trước 20/10 | type có; **anchors không có**; prompts thử ở EXP |
| 2 Gold set | 6 lớp `GOLD_READY` ("gold v1") | 20/10 11:59, Andy | gold v1 50 ảnh / 188 vết — dựng từ chính đề xuất của model (CA-044), không phải vẽ mù |
| 3–4 VLM → SAM 3 | `DRAFTED` | 20/10 12:14, Claude (EXP-040) | nháp = **Qwen** → SAM 3, không phải GPT |
| 5 chấm trên gold | `SCORED` | 20/10 12:14 | nháp Qwen F1 **~0,01** (EXP-040) |
| 5 Good enough? | 5 lớp `STAGE1_WITH_DRAFTS` (YES) · `other` → `FROM_SCRATCH` | 20/10 12:21, Andy | **QĐ 79** (#1203 "bỏ ngưỡng này chạy lại"): bỏ ngưỡng P ≥ 0,5 vì là giả định chưa đo → YES để **cho đi tiếp, đo nháp giúp hay hại** — không phải vì nháp đủ tốt |

**Ngưỡng "good enough":** slide chỉ ghi *"Score the drafts on the gold set"*, không cho ngưỡng · SRS OPN-04 (ngưỡng nào?) **vẫn mở** · Andy (2026-10-11): *"Good‑enough phụ thuộc khách thật … Đề bài mới của James không yêu cầu ngưỡng good‑enough"* ([nguồn](../../source/20261011_andy_yeu_cau.md)). Hydro cũng vậy: ô 5 YES theo Andy #336 "cho đi tiếp để thử, không chặn".

**Vậy cái đã có thật là:**

| Đã có (V0) | Chưa có |
|---|---|
| quy trình 5 ô chạy được, có sổ + truy vết | ngưỡng good enough (OPN-04) |
| nháp tốt nhất đã đo: GPT cắt cáp → SAM 3, F1 0,44 trên gold v1 (dev, có thể lạc quan) | GPT + SAM 3 **đi qua ô 5 trong sổ** (sổ hiện ghi nháp Qwen) |
| bằng chứng nháp Qwen **không** đủ (sửa chậm hơn vẽ tay — EXP-040) | GPT + SAM 3 chấm trên **GT3** (thước độc lập) |
| | anchors (ô 1) · thước mask / OBB (ô 4) |

**Đề xuất (Andy quyết):** (1) chốt ngưỡng good enough theo **công người** thay vì F1 (vd nháp đạt khi sửa nháp nhanh hơn vẽ tay ở lô M0 — đo được, gắn đúng mục đích Stage 1) · (2) chạy lại ô 3–5 trong sổ với nháp GPT + SAM 3 (và nguồn local S4 + S5) chấm trên GT3 → ghi quyết định có số · (3) sửa thân báo cáo: §0 "Chuẩn đầu tiên đã đo", §6 dòng "GPT + SAM 3 có dùng được? — Có (Andy #1126)" → ghi "khuyến nghị, chưa nghiệm thu".

### 9.8 Không có ngưỡng nào — "good enough" nghĩa là prelabel có tiết kiệm thời gian cho người gán nhãn không? (Andy #1618 → QĐ 117)
**Đúng — chốt QĐ 117:** good enough **không phải một con số F1**, mà là câu hỏi **"nháp có giúp reviewer không"** = người **sửa nháp nhanh hơn vẽ từ đầu**, và nhãn cuối **không kém**. Lý do: mục đích duy nhất của nháp Stage 1 là giảm công người; F1 cao mà sửa vẫn chậm (nhiều box thừa phải xoá) thì không có ích, F1 vừa mà sửa nhanh thì vẫn có ích.

**Đo thế nào** (theo thiết kế EXP-039, đã duyệt — áp cho LineVue ở lô M0):

| Mục | Cách |
|---|---|
| So gì | **M** = Andy sửa nháp · **D** = Andy vẽ từ đầu — **hai nửa của cùng một lô**, chia ngẫu nhiên theo nhóm ảnh (ảnh không vẽ hai lần — QĐ 114) |
| Đo công | giây / ảnh (CVAT ghi thời gian theo task), tách ảnh có vết / không vết; đếm thao tác giữ / sửa / xoá / thêm |
| Đo chất lượng | nhãn cuối M và D so trên cùng thước (GT3 hoặc ảnh chấm chéo); M không được kém D |
| Good enough = YES khi | thời gian M **nhỏ hơn** D, chất lượng M không kém D (cận dưới KTC hiệu F1 > −0,05 như EXP-039 B2) |
| Good enough = NO khi | M không nhanh hơn D → lớp đó **vẽ từ đầu** (slide: "NO · People label") |

**Bằng chứng hiện có (V0):**

| Nháp | Kết quả công người | Kết luận |
|---|---|---|
| Qwen → SAM 3 (LineVue, task 35, 20 ảnh, 45 phút) | Andy: sửa nháp **tốn thời gian hơn vẽ tay** (#1224) | **NO** cho nháp Qwen |
| Qwen → SAM 3 (Hydro, mô phỏng) | sửa nháp ~6–7 thao tác / khung vs ~1 khi vẽ từ đầu (EXP-005 / 008) — chủ yếu xoá nháp thừa | NO (mô phỏng) |
| GPT → SAM 3 · S4 + S5 + Qwen (LineVue) | **chưa đo** | chờ lô M0 |

**Hệ quả cho các nguồn nháp hiện nay:** nháp tốt cho reviewer khi **ít box thừa** (precision cao → ít phải xoá) — S4 + S5 + cổng Qwen P 0,76 · GPT P 0,77 — nhưng recall thấp (~¼–⅓) nghĩa là Andy vẫn **vẽ thêm phần lớn vết**; tiết kiệm được bao nhiêu chỉ biết khi đo. Rủi ro phụ: người duyệt dễ **tin theo nháp** (bỏ sót vết nháp không chỉ) → vì vậy phải đo cả chất lượng, không chỉ thời gian.

**Đề xuất (Andy quyết):** ghi QĐ 117 vào SRS OPN-04 (đóng câu hỏi ngưỡng) · thiết kế lô M0 theo bảng trên (README EXP mới, dùng lại cách EXP-039).

### 9.9 "Good enough" có thể nghĩa là số mẫu đã đủ để hệ thống đạt chất lượng? Phản biện theo lưu đồ (Andy #1619)
**Theo lưu đồ James: không** — "đủ mẫu" là một điểm quyết định **khác**, nằm ở slide 2. Lưu đồ có **ba** điểm quyết định (đọc từ [1.jpg](../../source/20261009_james_slides/1.jpg) / [2.jpg](../../source/20261009_james_slides/2.jpg), V0):

| # | Điểm quyết định (chữ trên slide) | Ở đâu | Hỏi gì | Nhánh |
|---|---|---|---|---|
| 1 | **"5 · Good enough?** — *Score the drafts on the gold set*" | slide 1, cold start, chạy **một lần / lớp** | **nháp VLM + SAM 3** có dùng được không | YES → Stage 1 có nháp ("people check and adjust") · NO → Stage 1 **người gán từ đầu** |
| 2 | "**Enough labels to train?** — *e.g. [ ] images*" | slide 2, Stage 1, sau **mỗi lô** | **đủ nhãn đã duyệt** để train model riêng chưa | NO → lô tiếp, lặp Stage 1 · YES → train model v1 |
| 3 | "**Retrain due?** — *N new labels since last train*" + "**Kept if better on the gold set**" | slide 2, Stage 2 | đủ nhãn mới để train lại chưa; model mới **có tốt hơn** không | giữ / bỏ model |

**Vì sao ô 5 không phải "đủ mẫu":** (a) cold start **không train gì** — VLM + SAM 3 zero-shot, không có model nào học từ mẫu để "đủ"; (b) chữ trên ô là *"score the drafts"* — chấm **nháp**, không đếm mẫu; (c) nhánh NO là "people label from scratch" — nghĩa là **bỏ nháp**, không phải "đi gom thêm mẫu"; (d) việc đếm mẫu có ô riêng (#2) với chỗ trống *"[ ] images"* (SRS OPN-02). **Ý Andy "đủ mẫu để hệ thống đạt chất lượng" = điểm #2 + #3** — đúng ý của lưu đồ, chỉ là ở slide 2. Bằng chứng cho #2: Hydro, RF-DETR 7 lớp đạt 0,9 × mức tốt nhất ở ~1.600 khung; spaced ~100 ảnh, broken / welded / deposit ~200 ảnh / lớp; long scratch / bent chưa kết luận (EXP-012 / 013). LineVue: chưa có.

**Phản biện QĐ 117 theo lưu đồ:** slide ghi rõ ô 5 = **chấm trên gold** (độ chính xác), còn QĐ 117 = **giờ công**. Hai cái không trái nhau nhưng ở hai thời điểm: lúc cold start **chưa có lô nào** để đo giờ công, chỉ chấm được trên gold. Đề xuất hoà (Andy quyết): ô 5 dùng **điểm gold làm tín hiệu sớm** (nhất là precision — nháp thừa là thứ làm sửa chậm) để quyết có thử nháp không; **giờ công ở lô Stage 1 đầu (M0) là phép thử xác nhận** — nháp không nhanh hơn thì quay sang người gán từ đầu.

**Chỗ hở của lưu đồ (để hỏi James / tự chốt):**

| # | Chỗ hở | Hệ quả | Đề xuất |
|---|---|---|---|
| H1 | ô 5 không có ngưỡng (OPN-04) | ai cũng "YES" được (như QĐ 79) | QĐ 117 + tín hiệu gold như trên |
| H2 | "e.g. [ ] images" để trống (OPN-02) | không biết khi nào train | theo lớp, từ đường học (Hydro ~100–200 ảnh / lớp); LineVue đo dần |
| H3 | **model v1 không qua cổng gold** — lưu đồ: "Train model v1 → Model drafts" thẳng, chỉ lần **train lại** mới "kept if better" | v1 kém hơn nháp VLM vẫn được dùng làm nháp | thêm cổng: v1 chỉ thay nháp Stage 1 khi tốt hơn trên gold (như EXP-010 ô 16) |
| H4 | không có đường **quay lại** Stage 1 khi model Stage 2 kém | kẹt với model kém | cho phép dùng lại nháp VLM / gán từ đầu |
| H5 | không có điểm **dừng** (khi nào đủ — xong dự án?) | vòng lặp vô hạn | dừng khi model đạt chất lượng khách cần trên gold (khách chốt) |
| H6 | một gold dùng mãi cho mọi lần "kept if better" | gold thành tập chọn → điểm lạc quan | đã có ADD-05 (tách gold quyết định / gold bàn giao) |
| H7 | "Classes join the loop at different times" | model nhiều lớp train lại khi thêm lớp | đếm nhãn + giữ / bỏ **theo lớp** |

### 9.10 Ở Stage 0 thì "good enough" không thể là "đạt chất lượng" — chỉ đạt khi đủ số lượng? (Andy #1620)
**Đúng.** Ô 5 chỉ chấm **nháp zero-shot** trên gold — không có model nào được học, nên ô 5 **không bao giờ** nói "hệ thống đạt chất lượng". Ô 5 chỉ là **cổng chọn đường** cho Stage 1: *có dùng nháp để người sửa, hay người vẽ từ đầu* — cả hai nhánh đều đi vào vòng gán nhãn ("Go to labeling loop"). Chất lượng hệ thống chỉ xuất hiện ở **Stage 2**, khi đã **đủ nhãn đã duyệt** để train model riêng, và được kiểm bằng "kept if better on the gold set".

| | Ô 5 "Good enough?" (Stage 0) | Chất lượng hệ thống (Stage 2) |
|---|---|---|
| Hỏi | nháp có **đỡ công** người không (QĐ 117) | model riêng có **đúng** không |
| Dựa trên | điểm nháp trên gold (tín hiệu sớm) + giờ công lô đầu | model train trên **nhãn đã duyệt** của khách, chấm trên gold |
| Có học từ mẫu? | không (zero-shot) | có — cần **đủ số lượng** |
| Kết quả | chọn đường: có nháp / từ đầu | giữ / bỏ model; khi nào dừng |
| LineVue hôm nay | nháp Qwen: không đỡ công · GPT / S4 + S5: chưa đo | chưa có (pilot 41 ảnh, R 0,09) |

**"Đủ số lượng" là bao nhiêu?** Slide để trống (*"e.g. [ ] images"*, OPN-02) — chỉ đo được, không đoán trước:
- **Hydro** (nhãn chuyên gia, V0): RF-DETR 7 lớp đạt 0,9 × mức tốt nhất ở ~1.600 khung; theo lớp spaced ~100 ảnh, broken / welded / deposit ~200 ảnh; long scratch / bent chưa kết luận (EXP-012 / 013).
- **LineVue:** chưa biết. Cách đo: **đường học theo lớp** — mỗi khi thêm lô nhãn, train lại và chấm trên gold; số đủ = khi đường cong **ngừng tăng** (thêm nhãn không còn tăng F1 rõ). EXP-051 đã làm bước đầu (L50 → L100) nhưng quá ít nhãn để thấy.
- LineVue dồn vào **crushed + long scratch** (70–75 % vết) → hai lớp này đạt đủ trước; lớp hiếm (spaced, welded, bent, broken) có thể không bao giờ đủ trên dữ liệu hiện có.

**Đề xuất (Andy quyết):** (1) trong mọi tài liệu, ô 5 gọi là **"cổng chọn đường (nháp dùng được / không)"**, không dùng chữ "đạt" cho cold start · (2) "đạt chất lượng" chỉ dùng cho Stage 2: model **giữ được trên gold** + đường học theo lớp đã phẳng · (3) **điểm dừng** (chỗ hở H5, §9.9) = mức chất lượng khách cần trên gold, theo lớp — cần khách / James cho mức này.

### 9.11 Theo suy luận của Claude, "Good enough" James ghi là gì? (Andy #1621) — **V3, suy luận, chưa hỏi James**
**Chữ trên slide 1** ([1.jpg](../../source/20261009_james_slides/1.jpg), V0): ô 5 *"Good enough? — Score the drafts on the gold set"* (khung nét đứt = quyết định) · YES → *"VLM + SAM 3 draft — In Stage 1: people check and adjust"* · NO → *"People label — Stage 1 starts from scratch in CVAT"* · ghi chú bên: *"Runs once per class, per project … Classes join the loop at different times"* · *"Gold set scores every model, now and later. It is never used for training."*

**Suy luận:** "Good enough" = **với lớp này, nháp zero-shot VLM + SAM 3 có đủ đúng (đo trên gold) để đáng đưa cho người sửa thay vì vẽ từ đầu không?** — một **cổng theo lớp, một lần**, quyết **có dùng AI prelabel ngay từ đầu** cho lớp mới hay không.

| Dấu hiệu trên slide | Dẫn tới |
|---|---|
| đặt **sau** ô 4 (nháp đã có), chữ *"score the **drafts**"* | đánh giá **nháp**, không phải model / dữ liệu |
| YES = "people **check and adjust**" · NO = "people label **from scratch**" | hai nhánh chỉ khác **có nháp hay không** → câu hỏi là nháp có đáng dùng |
| cả hai nhánh → "Go to labeling loop, Stage 1" | ô 5 **không dừng** dự án, không nghiệm thu |
| *"runs once per class"*, *"classes join … at different times"* | quyết **theo từng lớp** — lớp này có nháp, lớp kia vẽ tay |
| không ghi ngưỡng | để người quyết theo số (OPN-04) — khớp QĐ 117 |

**Các cách hiểu khác Claude đã cân và loại:**

| Cách hiểu | Vì sao loại |
|---|---|
| "hệ thống đạt chất lượng" | cold start không train gì; nhánh NO vẫn đi tiếp (§9.10) |
| "đủ số mẫu" | có ô riêng *"Enough labels to train? e.g. [ ] images"* ở slide 2 (§9.9) |
| "gold set đủ tốt" | gold dựng ở ô 2; ô 5 chấm **nháp trên** gold, không chấm gold |

**Hợp thông lệ gán nhãn có model hỗ trợ (V3, kiến thức chung):** prelabel chỉ có ích khi đủ chính xác — nháp sai nhiều thì người mất công xoá / sửa hơn vẽ mới (chính điều EXP-040 / EXP-005 thấy). Vì vậy câu hỏi tự nhiên trước khi bật prelabel cho lớp mới là "nháp có đủ tốt để đáng sửa không" — đúng chữ "good enough".

**Đề xuất:** ghi cách hiểu này làm câu hỏi xác nhận gửi James (TP, Andy duyệt chữ trước khi gửi): *"Slide 1 step 5 'Good enough?' — do you mean: per class, are the zero-shot VLM + SAM 3 drafts accurate enough on the gold set that correcting them is faster than labeling from scratch? Is there a target metric or threshold you had in mind?"*

### 9.12 Stage 0 đã thử nghiệm gì, dataset nào, gold set nào, kết quả ra sao? (Andy #1622)
Nguồn: dòng "Đầu vào / Độ chính xác / Ổn chưa" của từng README EXP (V0, đọc lại 2026-10-24).

**Các thước (gold) đã dùng:**

| Thước | Dataset | Cỡ | Ai vẽ / độc lập? | Dùng ở |
|---|---|---|---|---|
| hydro_sim gold v1 | Hydro (val) | 289 khung | chuyên gia Hydro · độc lập | EXP-002 / 004 / 009–011 / 014 / 025 |
| Hydro DEV20 | Hydro (TRAIN) | 20 khung | chuyên gia · độc lập (mẫu nhỏ) | EXP-005 / 008 / 037 Q2 |
| nhãn khách cấp ảnh | LineVue `train_dev` | 296 ảnh (157 anomaly / 139 good) | khách, **chỉ thư mục**, nhiễu (20 / 25 ảnh "good" có vết — EXP-038) | EXP-017 / 018 / 021–024 / 030–032 |
| **gold v1 / GT1** | LineVue `train_dev` | 50 ảnh, 188 vết | Andy **xác minh đề xuất của model** → không độc lập (CA-044) | EXP-037 / 038 / 040–042 / 044 / 046 |
| **GT2** (gold v2) | LineVue `train_dev` | 50 ảnh, 247 vết | gold v1 + vết Andy xác nhận thêm (QĐ 103 / 105) · vẫn từ đề xuất | EXP-044 / 046 / 048–050 |
| **GT3** | LineVue `hold` (task 38) | 24 ảnh, 122 box | **Andy vẽ mù** theo DEC-001 · **độc lập** | EXP-044 §4c / §4d · EXP-051 |
| gold_final `inspection_14` | LineVue | 226 ảnh | khoá — **chưa chấm** | — |

**Stage 0 theo từng khâu (ô slide 1):**

| Khâu | EXP | Dataset / thước | Kết quả chính (V0) | Kết luận |
|---|---|---|---|---|
| ③ Qwen tìm vật theo lớp (box / point) | 001 / 002 / 004 / 014 | Hydro gold v1 289 | box theo lớp F1 thấp (tốt nhất broken / deposit ~0,14–0,19); point recall 0,62–0,69 nhưng F1 0,21–0,26; **không chia lớp, 2B point F1 0,49** | Qwen theo lớp yếu; hỏi 1 lần (không lớp) tốt hơn 7 lần |
| ③ Qwen cấp ảnh | 017 / 018 / 036 | LineVue nhãn khách 296 | point 2B F1 0,64 nhưng báo nhầm 33 % ảnh tốt; box 2B báo lỗi 99 % ảnh tốt; prompt khách kém hơn mốc; 4B báo lỗi 20 / 20 | **Qwen không phân biệt** ảnh lỗi / tốt LineVue |
| ③ Qwen tìm box trên gold | 040 / 041 | LineVue gold v1 | F1 **0,01** (nguyên khung) – 0,04; 65–96 % box = cả ảnh / cả sợi | Qwen không tự tìm vết |
| ③ GPT tìm vật | 037 / 038 | LineVue L50 (nhãn khách) + gold v1 · Hydro DEV20 | LineVue cấp ảnh R 0,64 / FPR 0,28 · vết: **cắt cáp ×2 F1 0,44** (P 0,77 · R 0,31), nguyên khung 0,26 · **Hydro DEV20: box F1 0,69**, point 0,32 · ~5 USD | **GPT tìm vùng được** (vừa); box > point |
| ③ Hỏi theo lớp / định nghĩa / tên | 018 / 029 / 036 / 037 Q3 | LineVue · Hydro DEV20 | GPT báo có lớp vắng 50 %; định nghĩa không giúp; tên Qwen "dirt" / "normal"; tên GPT giống nhau ảnh lỗi / tốt | **không gọi tên được** |
| ③' Bản đồ bất thường (thêm, ngoài slide) | 021–024 / 030 / 031 / 046 | LineVue nhãn khách 296 · gold v1 / GT2 | Qwen-kNN cả ảnh 0,48 (vùng rơi trên nền) → tách cáp 0,71 · **DINOv2 cả khung 0,845** · PatchCore 0,778 · AnomalyCLIP 0,757 (AUROC trong lượt) · box GT2: **S5 0,305**, S4 0,284 | tách cáp là bước then chốt; bản đồ tốt nhất ở cấp ảnh; box vừa |
| ③' Bản đồ + Qwen xác minh | 044 / 048 / 049 / 050 | gold v1 / GT2 → **GT3** | dev GT2: bản đồ + Qwen xếp hạng **0,423** ≈ GPT S2 0,416 (ΔAUROC +0,041) · few-shot / dải S2: không hơn · **GT3: P 0,54–0,76 · R 0,21–0,28** (ghép tâm), IoU 0,3 F1 0,06–0,10 | Qwen hợp **xác minh**; ngang GPT chỉ trên dev; GT3 nút thắt recall |
| ④ SAM 3 mask / OBB | 003 / 006 / 011 / 025 / 042 | Hydro (644 mask chuyên gia · gold v1) · LineVue gold v1 | Hydro box chuyên gia → mask IoU 0,28 (spaced) – 0,70 (welded); **box 0,420 > point 0,271**; GPT box → mask 0,425 ≈ trần 0,483 (DEV20) · LineVue: mask gold = chính SAM 3 → **vòng tròn**, chưa kết luận | box tốt hơn point; **LineVue chưa có thước mask** |
| ④ Mốc checkpoint cũ | 009 | Hydro gold v1 sạch 44 khung | box F1 0,64 · mask F1 0,35 · OBB F1 0,35 | mốc tham khảo (model đã train) |
| ⑤ Good enough (cổng) | 005 / 008 · 040 | Hydro DEV20 · LineVue gold v1 + lô 20 ảnh | Hydro: ACCEPT 0, sửa nháp ~6–7 thao tác / khung vs ~1 vẽ mới · LineVue: sổ ô 5 YES theo QĐ 79 trên nháp Qwen F1 ~0,01; Andy: sửa chậm hơn vẽ tay | nháp **Qwen = NO** thực tế; GPT / bản đồ **chưa qua cổng** (§9.7–§9.8) |
| ① Anchors (gọi tên bằng ảnh mẫu) | 034 / 035 · 052 | Hydro TRAIN (5-fold) · LineVue GT3 | Hydro: K = 5 top-1 0,53 / top-3 0,82; K = tất cả 0,70 / 0,90 · LineVue: **chưa chạy** (EXP-052 DRAFT) | chỉ chứng minh trên Hydro |

**Tóm lại:** Stage 0 đã thử **rất nhiều** (≈ 35 EXP) trên **hai dataset**. Ba điểm chắc: (1) **Qwen không tự tìm / gọi tên được** trên LineVue · (2) **GPT box → SAM 3** tìm vùng vừa (LineVue F1 0,44 dev; Hydro 0,69 trên 20 khung) · (3) **box hơn point** cho SAM 3. Ba điểm còn yếu: (a) phần lớn số LineVue chấm trên **gold v1 / GT2 dựng từ đề xuất** → lạc quan; thước độc lập **GT3 mới có 24 ảnh** và **GPT chưa chấm GT3** · (b) **mask / OBB LineVue chưa có thước** · (c) **gọi tên** chưa có cách nào chứng minh trên LineVue.

### 9.13 Stage 0 đã có thử nghiệm / báo cáo nào đánh giá **trọn từ đầu đến hết** đúng yêu cầu chưa? (Andy #1623)
**Chưa.** Chưa có EXP nào chạy **một cấu hình** qua đủ ô 1 → 5 rồi chấm **mọi đầu ra** (box · mask · OBB · tên lớp) trên **gold độc lập** và ghi quyết định ô 5.

| EXP gần nhất | Đi hết ô 1–5? | Thiếu |
|---|---|---|
| **EXP-040** (LineVue, sổ ô 1–5) | ✅ trong sổ | chỉ nháp **Qwen** (F1 0,01); gold v1 không độc lập; không đo mask / OBB; không anchors; ô 5 YES theo QĐ 79 |
| EXP-041 (chạy lại ô 0–16) | ❌ dở (Q0–Q3, thang A0–A11, khoá cấu hình) | chưa có báo cáo kết luận |
| EXP-037 / 038 (GPT + SAM 3) | ❌ thí nghiệm riêng, ngoài sổ | box chấm trên gold v1 (dev); mask chỉ đo trên Hydro 20 khung; OBB không đo; tên lỗi không đạt; không ghi ô 5 |
| Hydro EXP-001…011 | ❌ từng khúc | mỗi EXP một khâu; ô 5 YES theo Andy #336 "cho đi tiếp" |

**Đề xuất:** **một EXP "Stage 0 trọn vòng trên GT3"** (gộp CT-067 + CT-068 + EXP-052): 2 nguồn nháp (GPT S2 · S4 + S5 + Qwen) → SAM 3 mask → OBB → gọi tên bằng ảnh mẫu → chấm **box + mask + OBB + tên** trên GT3 (24 ảnh, 122 box vẽ mù; mask / OBB Andy đánh dấu đạt / không) → ghi ô 5 vào sổ có số → xác nhận bằng giờ công lô M0 (QĐ 117). Chi phí (V3): ~1 USD GPT · <1 giờ GPU · Andy ~20–30 phút đánh dấu mask.

### 9.14 GT3 có bao nhiêu mẫu? LineVue ít loại lỗi hơn Hydro — GT3 phản ánh đúng vậy (Andy #1624 / #1625)
**GT3** (`runs/LVL-EXP-044/f85_gt3.json`, V0): task 38, 24 ảnh `hold` (khách: 14 anomaly / 10 good), **20 ảnh có vết**, **122 box** (100 % `sure`), pull 2026-10-24.

**Đồng ý — phân bố GT3 khớp các bộ nhãn LineVue khác, khác hẳn Hydro** (V0):

| Lớp | GT3 (122 box) | task 39 (151 box) | gold v1 (188 vết) | Hydro (276 lỗi) |
|---|---|---|---|---|
| crushed | 44 % | 45 % | 39 % | 11 % |
| long scratch | 33 % | 30 % | 30 % | 10 % |
| **crushed + long scratch** | **77 %** | **75 %** | **69 %** | **21 %** |
| deposit | 15 % | 6 % | 6 % | 18 % |
| spaced strand | 2 % | 4 % | 19 % | 35 % |
| welded / bent / other | 6 % | 15 % (other) | 6 % | 26 % (broken / welded / bent) |

**Hệ quả:** (1) GT3 dùng được làm thước cho **2–3 lớp chính** (crushed · long scratch · deposit) — đúng trọng tâm LineVue (#1584) · (2) lớp hiếm **không đo được** trên GT3 — không phải lỗi của GT3 mà vì LineVue ít lỗi loại đó; báo mô tả, không kết luận · (3) spaced strand gold v1 19 % cao hơn hẳn GT3 / task 39 — có thể do gold v1 dựng từ đề xuất bản đồ (bản đồ bắt spaced tốt — EXP-048) chứ không phải phân bố thật · (4) giới hạn còn lại của GT3 là **cỡ** (24 ảnh → KTC rộng) và **chung video** với nhãn train (10 / 13), không phải phân bố.

### 9.15 Kế hoạch thử nghiệm "Stage 0 trọn vòng trên GT3" dự tính thế nào? (Andy #1626) — **nháp, chờ Andy duyệt → README EXP-053**
**Mục đích:** lần đầu chạy **một cấu hình** qua đủ ô 1 → 5 của slide 1 trên LineVue và chấm **đủ 4 đầu ra** (box · mask · OBB · tên lỗi) trên thước độc lập GT3, rồi ghi quyết định ô 5 có số; xác nhận bằng giờ công (QĐ 117).

**Dữ liệu:** thử = GT3 (24 ảnh, 122 box vẽ mù) · ảnh mẫu = A1 (169 box `train_fit`, EXP-052) · không dùng gold v1 / v2 làm ảnh mẫu, không đụng `inspection_14`.

**Hai nguồn nháp (ô 3), cấu hình khoá trước:**

| Nguồn | Cấu hình | Trên GT3 hiện có |
|---|---|---|
| **N1 GPT** | GPT S2 (cắt dải cáp ×2), prompt + model như EXP-038 (`gpt-6.1-sol`) | **chưa chạy** (CT-067) |
| **N2 local** | bản đồ S4 + S5 + cổng Qwen, top 3 (QĐ 113) | **đã có** dự đoán + điểm box (EXP-044 §4d) — dùng lại, không chạy lại |

**Các bước:**

| # | Bước | Ai / máy | Ra | Ước (V3) |
|---|---|---|---|---|
| 1 | **EXP-052** gọi tên trên box Andy (5 nhánh) → chọn cách gọi tên | Claude · GPU / CPU | top-1 / top-3 theo lớp | ~½ ngày · ~1 USD |
| 2 | **N1 GPT S2** trên 24 ảnh GT3 | Claude · API | box GPT | ~0,3 USD · vài phút |
| 3 | **SAM 3** (chế độ đã khoá QĐ 87) từ: box Andy (mask "trần") + box N1 + box N2 → mask → **OBB** (`obb_from_mask`) → gọi tên bằng cách thắng ở bước 1 | Claude · GPU | mask + OBB + tên cho mọi box | <1 giờ GPU |
| 4 | Task CVAT **đánh dấu**: mỗi mask / OBB → `dat` / `khong_dat` (không vẽ lại — QĐ 114) | **Andy** | nhãn đạt / không | ~20–30 phút (~150–200 hình) |
| 5 | Chấm + ghi **ô 5** vào sổ theo lớp, có số | Claude · CPU | bảng 4 đầu ra × 2 nguồn | ~2 giờ |
| 6 | **Lô M0** (~30 ảnh `train_fit`, ưu tiên thư mục anomaly nhưng **không coi thư mục là đúng** — §9.17): nửa M sửa nháp nguồn tốt hơn, nửa D vẽ từ đầu → giờ công (QĐ 117), tách ảnh có / không vết **theo nhãn Andy** | **Andy** sửa · Claude dựng | YES / NO ô 5 theo giờ công | Andy ~1–1,5 giờ · 1–2 ngày |

**Chỉ số (ghi trước, không đổi sau):**

| Đầu ra | Đo | Thước |
|---|---|---|
| Box | P / R / F1 @ IoU 0,3 **và** ghép tâm (CA-051) · recall crushed / long scratch | GT3 |
| Mask | % mask Andy đánh dấu đạt — tách mask từ box Andy (trần SAM 3) và từ box nháp | đánh dấu bước 4 |
| OBB | % OBB đạt (cùng lượt đánh dấu) | đánh dấu bước 4 |
| Tên lỗi | top-1 / top-3 trên box nháp trúng vết (lớp = lớp box Andy được trúng) · mốc 0,44 / 0,33 | GT3 |
| Chi phí | USD · giây / ảnh · VRAM | log |
| Ô 5 (tín hiệu sớm) | precision box (nháp thừa = công xoá) + % mask đạt | — |
| Ô 5 (xác nhận) | giờ công M < D, chất lượng M không kém D | lô M0 |

**Không làm:** dò cấu hình trên GT3 (mọi cấu hình khoá trước khi chấm) · dùng GT3 để train · kết luận lớp hiếm.
**Tổng (V3):** ~1,3 USD · ~2–3 ngày Claude · Andy ~2 giờ (đánh dấu 30 phút + lô M0).
**Andy cần duyệt:** (1) kế hoạch này → README **EXP-053** · (2) chế độ SAM 3 (giữ QĐ 87) · (3) N1 GPT ~0,3 USD (đã ok CT-067) · (4) có thêm nguồn N3 = N1 ∪ N2 (gộp GPT + bản đồ) không.

### 9.16 GT3 hiện nay đã đủ chưa — về số và chất lượng? (Andy #1627)
**Trả lời ngắn:** **đủ để so sánh thô** các nguồn trên 2–3 lớp chính (khác nhau ≥ ~0,15); **chưa đủ** để thấy khác biệt nhỏ, để kết luận lớp hiếm, để chấm mask / OBB, và **tên lớp chưa được kiểm**.

**Về số** (V0, `f85_gt3.json`; KTC 95 % = bootstrap theo ảnh, mô phỏng ở độ đúng 0,5):

| Lớp | Box | Ảnh | Video | Độ rộng KTC (±) | Đủ? |
|---|---|---|---|---|---|
| Tổng | 122 | 20 có vết / 24 | 13 | **±0,08** | đủ so sánh thô |
| crushed | 54 | 16 | 11 | ±0,15 | tạm đủ |
| long scratch | 40 | 15 | 8 | ±0,15 | tạm đủ |
| deposit | 18 | 11 | 7 | ±0,19 | yếu |
| welded / spaced / other / bent | 4 / 3 / 2 / 1 | 1–3 | 1–3 | — | **không** |

Box / ảnh: 0–10 (trung vị 6) → một ảnh nhiều vết chi phối KTC. Cấp: light 97 · important 18 · superficial 5.

**Về chất lượng:**

| Điểm | Tốt / chưa |
|---|---|
| vẽ **mù** (không thấy nháp model) | ✅ độc lập với mọi nguồn — khác gold v1 / GT2 (CA-044) |
| theo chuẩn **DEC-001** (đo ngược từ chuyên gia Hydro) | ✅ cùng chuẩn với task 39 / ảnh mẫu A1 |
| 100 % box `sure` | ✅ người vẽ chắc chắn — nhưng là tự đánh giá |
| **một người vẽ**, không người thứ hai kiểm | ⚠️ không đo được độ nhất quán; Andy từng nói *"vẽ mù sai cao, không chuyên gia chọn tên lỗi"* (#1410) → **tên lớp là điểm yếu nhất** — ảnh hưởng thẳng EXP-052 |
| **chưa audit** vết bị sót | ⚠️ gold v1 từng sót nhiều vết (EXP-045); GT3 chưa có lượt kiểm sót → recall của nháp có thể bị đánh giá sai |
| chỉ có **box**, không có mask | ❌ không chấm mask / OBB bằng pixel → cần bước đánh dấu đạt / không (§9.15 bước 4) |
| box mảnh theo sợi (cạnh ngắn ~22 px) | ⚠️ IoU 0,3 đánh giá thấp định vị → chấm thêm ghép tâm (CA-051) |
| chung video với ảnh mẫu / nhãn train (10 / 13) | ⚠️ số có thể lạc quan |

**Đề xuất (Andy quyết):**
1. **Giữ GT3 cho EXP-053** (so sánh thô GPT vs local, mask / OBB qua đánh dấu) — đủ cho câu hỏi "nguồn nào tốt hơn rõ".
2. **Kiểm tên lớp:** Andy xem lại 122 box với bảng chuẩn DEC-001 (chỉ sửa tên, không vẽ lại — QĐ 114; ~15–20 phút, V3), hoặc hỏi James / chuyên gia khách xác nhận một mẫu ~20 box (TP). Làm **trước** EXP-052.
3. **Kiểm sót:** sau khi có nháp N1 + N2, Andy xem các nháp rơi ngoài box GT3 → vết thật bị sót thì thêm vào GT3 v2 (ghi rõ "thêm sau khi xem nháp", không trộn với lần vẽ mù).
4. **Mở rộng khi cần:** thêm ~26 ảnh `hold` vẽ mù → 50 ảnh, KTC tổng còn ~±0,06, theo lớp ~±0,10 (V3, theo căn bậc hai); Andy ~45 phút (V3, theo ước 141 ảnh / 4 giờ — #1583). Chọn ảnh từ video **chưa** có ảnh mẫu để bớt lạc quan.

### 9.17 Dataset của kế hoạch là gì — `train_fit` LineVue? Nhớ: good / anomaly của LineVue lẫn lộn (Andy #1628)
**Đúng — thư mục good / anomaly của khách không đáng tin.** Số đo trên chính các bộ dùng trong kế hoạch (V0, so tên thư mục trong `image_id` với box Andy vẽ):

| Bộ | Vai trò phép chia v4 | Thư mục khách | Thực tế theo Andy |
|---|---|---|---|
| **GT3** (thử) | `hold` | 14 anomaly · 10 good | **9 / 10 ảnh "good" có vết** · **3 / 14 ảnh "anomaly" không vết** |
| **A1** (ảnh mẫu, 41 ảnh có vết) | `train_fit` | 32 từ "good" (task 39: 26 · s1b002: 6) · 9 từ "anomaly" | ảnh mẫu chủ yếu lấy từ thư mục **good** |
| A1 âm (11 ảnh Andy xác nhận không vết) | `train_fit` | 10 good · 1 anomaly | — |
| kho S4 PatchCore (B0) | `train_fit` | 526 ảnh "good" | mẫu task 39: **88 %** ảnh "good" có vết (EXP-046) → kho "bình thường" chứa vết |
| gold v1 (50 ảnh) | `train_dev` | 25 / 25 | 20 / 25 ảnh "good" có vết (EXP-038) |

**Quy tắc áp cho kế hoạch (§9.15) và mọi EXP sau:**
1. **Sự thật = box / tag người vẽ**, không phải thư mục. Thư mục chỉ dùng làm thông tin phụ / phân tầng khi chọn mẫu.
2. **Vai trò dữ liệu** (`train_fit` / `train_dev` / `hold` / `inspection_14`) theo **phép chia v4** (theo nhóm / lượt) — **không** theo thư mục.
3. **Ảnh mẫu** chỉ từ `train_fit` có box Andy (A1); **thử** chỉ trên `hold` vẽ mù (GT3).
4. **Nguồn cần kho ảnh lành** (S4) bị ảnh hưởng: kho "good" chứa vết → vết giống trong kho bị coi là bình thường → **có thể** là một nguyên nhân recall thấp (V3 — EXP-046 §4h–§4i chưa chứng minh được). S5 AnomalyCLIP **không dùng kho** → không chịu ảnh hưởng; GPT cũng không.
5. **Lô M0:** không chọn "ảnh lỗi" theo thư mục rồi coi là đúng — Andy xác nhận từng ảnh (có vết / không vết) trong CVAT; giờ công tách theo nhãn Andy.
6. Số "cấp ảnh" cũ chấm theo thư mục (EXP-017 / 018 / 021–024 / 030–032: AUROC, FPR) **bị nhiễu nhãn** → chỉ để so tương đối, không dùng làm độ chính xác thật.

### 9.18 Kho ảnh lành LineVue đang có bao nhiêu? (Andy #1629)
**Ảnh lành đã được Andy xác nhận rất ít — 12 ảnh dùng được** (V0: `runs/LVL-EXP-046/b1_result.json` pull 2026-10-24 15:30 · EXP-051 `results/data.json`):

| Nguồn | Tập | Lành Andy xác nhận | Dùng làm kho được? |
|---|---|---|---|
| task 39 (audit ảnh "good", 44 / 141 ảnh đã xét) | `train_fit` | **8** (7 B1 + 1 hiệu chỉnh) — 36 / 44 = **82 %** có vết | ✅ |
| lô `s1b002` (`no_object_confirmed`) | `train_fit` | **4** | ✅ |
| gold v1 → GT2 (Andy: Good) | `train_dev` (gold) | 5 (v1) → **2** (GT2 thêm vết vào 3 ảnh) — tin yếu: gold dựng từ đề xuất model (#1635) | ❌ gold không dùng để fit / train |
| GT3 (không box) | `hold` | 4 | ❌ thước thử |
| **Cộng dùng được** | | **12** | |

**Kho đang dùng cho S4** = B0: **526 ảnh thư mục "good" `train_fit`, chưa ai xác nhận** — theo mẫu task 39 khoảng 82–88 % có vết (EXP-046). Toàn bộ thư mục "good" LineVue: 991 ảnh (LVL-DS-002). Làm sạch tự động B2 / B3 **không đạt** (EXP-046 §4h–§4i); kho Hydro thay thế **không đạt** (§4g).

**Hệ quả:** muốn kho lành thật ≥ 60 ảnh (mục tiêu B1, EXP-046) theo tỉ lệ ~15 % lành phải xét **~400–500 ảnh** (V3) → không đáng công. Vì vậy hướng hiện nay **không dựa vào kho lành**: S5 AnomalyCLIP (không kho) · GPT · Qwen xác minh · về sau model riêng học trực tiếp từ box Andy (Stage 2). 12 ảnh lành vẫn có ích làm **ảnh âm** (EXP-051) và **hiệu chỉnh ngưỡng**.

### 9.19 Kiểm lại: GT2 / GT3 và 50 ảnh gold_dev đã tạo nhiều ảnh / vùng lành (Andy #1630) — **bổ sung §9.18**
§9.18 chỉ đếm **ảnh không vết** — bỏ sót phần lớn: trên mỗi ảnh Andy đã **vẽ hết** vết, **phần cáp ngoài box cũng là lành đã xác nhận**. Đếm lại (V0):

| Bộ Andy đã xét | Tập | Ảnh | Thư mục khách | Ảnh không vết | Vùng cáp lành ngoài box |
|---|---|---|---|---|---|
| **gold_dev 50** (task 33: gold v1 → GT2) | `train_dev` | 50 | **25 anomaly + 25 good** | 2 (GT2) — **tin yếu** | ❌ **không** — Andy chỉ **xác minh đề xuất** của GPT / bản đồ (186 / 188 box gold v1 từ đề xuất S1–S5; 2 box Andy tự thêm), không vẽ hết; audit mù EXP-045: 35 % vùng ngẫu nhiên có lỗi chưa ghi → ngoài box **không** chắc lành (CA-044, CA-054). Chỉ 30 vùng `not_defect` của audit là lành đã xét |
| **GT3** (task 38) | `hold` | 24 | 14 / 10 | 4 → **2** (CVAT nay 132 box, §9.20) | ✅ 24 ảnh (vẽ mù, vẽ hết) |
| task 39 (Andy xác nhận "đã vẽ hết" 26 ảnh — #1589) | `train_fit` | 44 xét | good | 8 | ✅ ~34 ảnh |
| s1b002 (= **CVAT task 35**, EXP-040, 2026-10-20) | `train_fit` | 20 (16 có vết + 4 không vết) | anomaly / good | 4 | ✅ checklist **160 / 160** (20 ảnh × 8 lớp) Andy đã xét: 28 `object_present` · 132 `no_object_confirmed` (#1631) |
| **Cộng** (đính chính #1635) | | | | **14 ảnh chắc** (task 39: 8 · s1b002: 4 · GT3: 2) + 2 tin yếu (gold_dev) | **~74 ảnh** (train_fit ~50 · GT3 24) — **gold_dev 50 không tính** |

(Không tính: `handover50` = 50 ảnh **test bàn giao** từ `inspection_14`, 25 anomaly + 25 good theo nhãn khách, **khoá, chưa xét** — QĐ 65.)

**Dùng được làm kho lành (fit S4) chỉ phần `train_fit`** (~50 ảnh: task 39 + s1b002 / task 35) — gold_dev và GT3 là thước, không fit (SRS-CS-003). **Ghi rõ CVAT:** task 35 = lô Stage 1 `s1b002` (sửa nháp Qwen) · task 37 = audit mù gold v1 (EXP-045) · **task 38 = GT3** (vẽ mù, `hold`) · **task 39 = audit ảnh "good" B1** (`train_fit`).

**Đề xuất mới (Andy quyết):** **kho lành cấp vùng "B1-vùng"** — lấy patch trên mask cáp **ngoài mọi box Andy** (+ lề an toàn) ở ~50 ảnh `train_fit` đã vẽ hết → kho PatchCore S4 chỉ gồm cáp lành đã xác nhận, thay B0 (526 ảnh "good" nhiễm 82–88 %). Chưa thử (B2 / B3 làm sạch B0 bằng đặc trưng; khác ở đây là lọc **bằng nhãn người**). Rủi ro: vết Andy sót vẫn lọt vào kho; ~50 ảnh / 13 lượt có thể chưa đủ đa dạng. Chấm trên GT3 như §9.15 (thêm nguồn N2' = S4 trên B1-vùng + S5).

### 9.20 Các task CVAT trước đây: phần nào đã làm mà chưa báo cáo? Tách LineVue / Hydro (Andy #1633 / #1634)
Kiểm **trực tiếp CVAT** (chỉ đọc, `localhost:8080`, org `linevue`, server 2.77.0, 2026-10-24) và so với bản đã pull / báo cáo.

**LineVue (dữ liệu khách):**

| Task | Việc | Andy làm trên CVAT (hiện tại) | Đã pull / báo cáo | Lệch |
|---|---|---|---|---|
| 26 / 27 | EXP-033 đợt 0 (thử giao diện) | 0 shape, 0 tag | — | không |
| 30 | EXP-036 nháp Qwen (xem) | 26 box + 26 mask (máy) | EXP-036 | không |
| 31 | EXP-037 nháp GPT (xem) | 39 box · 43 point · 82 mask (máy) | EXP-037 | không |
| 32 | EXP-038 gold vòng 1 | 429 mask, job completed | EXP-038 | không |
| 33 | gold v1 duyệt — **Andy xác minh đề xuất** GPT S1 / S2 + bản đồ S3–S5 (186 / 188 box từ đề xuất) | 188 mask + 5 tag `verdict` | gold v1 | không lệch — nhưng **không độc lập**, không phải "vẽ hết" (#1635) |
| **34** | **lô Stage 1 `s1b001`** (EXP-040, nháp Qwen nguyên khung) | **job `completed`**, 59 mask + 5 box (Andy sửa một phần) | **chưa pull** — EXP-040 ghi "bỏ" (QĐ 80) | ⚠️ **công Andy chưa thu** |
| 35 | lô Stage 1 `s1b002` | 20 / 20 ảnh, checklist đủ | pull `s1b002` (57 nhãn) | không |
| 36 | EXP-041 thử K9 | 13 mask `vung_nghi` (máy) | EXP-041 | không |
| 37 | EXP-045 audit mù gold v1 | 124 box `audit` | EXP-045 (90 real / 30 not / 4 uncertain) | không |
| **38** | **GT3 vẽ mù** | **132 box / 22 ảnh** · 1 box `chac = unsure` · sửa cuối **17:03** | pull **122 box** lúc 16:59 (EXP-044 §4c / §4d, EXP-051, mọi số GT3 trong báo cáo này) | ⚠️ **+10 box trên 2 ảnh** pull ghi "không vết" (insp_19 f84427: 4 · insp_20 f81136: 6) |
| **39** | **audit ảnh "good" B1** | **164 box / 39 ảnh** · tag `lanh` 8 · `khong_chac` 1 · sửa cuối 16:24 | pull **151 box / 36 ảnh** lúc 15:30 (EXP-046 / 051, A1) | ⚠️ **+13 box trên 3 ảnh** + 1 `khong_chac` sau pull |

**Hydro (dự án mô phỏng `hydro_sim`, chỉ nội bộ):**

| Task | Việc | Trên CVAT | Báo cáo |
|---|---|---|---|
| 28 | P10c (3 khung welded) | 2 mask + 3 checklist, completed | QĐ 60–63, SES-20261018-04 |
| 29 | lô b001 (17 khung) | 1 mask + 17 checklist, completed | pull b001 (#1003) |

**Thử kỹ thuật (không dữ liệu dự án):** task 24 `A-source` / 25 `B-reimport` (2 ảnh, roundtrip 2026-10-13).

**Hệ quả:**
1. **GT3 thay đổi sau khi pull** — mọi số GT3 hiện có (P 0,54–0,76 · R 0,21–0,28 · RF-DETR R 0,09 · §9.14 / §9.16 / §9.18–§9.19) dùng **122 box**. 2 ảnh trước tính "không vết" nay có 10 vết → ảnh không vết GT3: 4 → **2**; recall cũ có thể **đánh giá hơi khác** (10 / 132 = 8 % vết chưa được chấm). Andy quyết: (a) giữ **GT3 v1 = 122** (đã khoá, chấm lại không được) và ghi 10 box là **GT3 v1.1** cho lần chấm sau, hay (b) coi bản pull là thiếu, dùng 132 từ nay.
2. **Task 39** có thêm 3 ảnh / 13 box → A1 (ảnh mẫu) có thể tăng lên **44 ảnh / 182 box** (V3 cộng thô, cần pull lại để chắc) — nên pull lại trước EXP-052.
3. **Task 34** — công Andy sửa một phần lô `s1b001` chưa thu; pull được nếu checklist đủ (EXP-040: chưa đủ 20 khung) — Andy quyết thu hay bỏ hẳn.
4. **Tách LineVue / Hydro:** mọi số trong báo cáo này phải ghi rõ dataset; Hydro chỉ là mô phỏng nội bộ (CC BY-NC-SA), không dùng để kết luận cho LineVue. Đề xuất: khi sửa thân báo cáo, mỗi bảng có cột "Dataset".

### 9.21 Chạy full pipeline (nghiệm thu ADD-11a) thì cần dataset LineVue gì? (Andy #1647)
Số theo bản chụp CVAT `20261025T0100Z` ([LINEVUE_DATA_REPORT](../../../../projects/linevue/data/LINEVUE_DATA_REPORT.md) — ngoài git, V0).

| Bước pipeline (slide James) | Dataset LineVue cần | Đang có | Còn thiếu / phải làm |
|---|---|---|---|
| ① Định nghĩa lớp | danh sách lớp + định nghĩa + **ảnh mẫu** từng lớp | 8 lớp (DEC-001) · ảnh mẫu A1: task 39 + s1b002 (`train_fit`) ~41–46 ảnh | dựng lại A1 theo bản chụp mới |
| ② Gold set (quyết ô 5 + giữ / bỏ model) | thước **độc lập, vẽ mù** | **GT3** 24 ảnh (`f85_v1`) · gold_dev 50 = thước dev | **chốt GT3 122 hay 132** · (tuỳ) mở rộng ~50 ảnh từ `hold` còn lại 400 |
| ③ Tìm vùng | ảnh lô Stage 1 (không nhãn) · S4 cần kho ảnh "bình thường" | `train_fit` **chưa xét 1.123 ảnh** · kho B0 526 (nhiễm) · S5 / GPT không cần kho | (tuỳ) kho B1-vùng ~50 ảnh |
| ④ SAM 3 mask → OBB | không cần dữ liệu train | — | thước mask: Andy đánh dấu đạt / không trên GT3 |
| ⑤ Good enough? | GT3 (điểm sớm) + **giờ công lô M0** (QĐ 117) | GT3 | lô M0 |
| Stage 1 lô (M0) | **~30 ảnh `train_fit` chưa xét**, chọn theo nhóm, Andy xác nhận từng ảnh (QĐ 115 / §9.17) | 1.123 ảnh chọn được (~37 lô) | chọn + push CVAT (nửa M có nháp · nửa D vẽ tay) |
| "Đủ nhãn để train?" | **mọi nhãn đã duyệt trong sổ pipeline** | sổ `labels/reviewed/`: **chỉ s1b002** (20 ảnh, 57 box) | **nạp task 39** (47 ảnh, 164 box + 8 lành) vào sổ bằng `import_expert` · + nhãn lô M0 |
| Stage 2 train | nhãn đã duyệt `train_fit` + **ảnh âm** · valid tách theo nhóm trong `train_fit` | ~67 ảnh / ~220 box + 12 ảnh lành (sau khi nạp task 39) | **box có**; **mask Stage 2 thiếu** (task 39 chỉ box) → SAM 3 từ box Andy + Andy đánh dấu, hoặc chỉ train box trước |
| Giữ / bỏ model | gold quyết định | GT3 | GT3 dùng lặp cho mọi lần giữ → nên tách gold quyết định / gold bàn giao (ADD-05) |
| Stage 2 nháp lô 2 | ~30 ảnh `train_fit` chưa xét khác | còn ~1.090 | chọn lô 2 |
| Bàn giao (một lần) | **đề thi khoá** | `inspection_14` 226 ảnh · handover50 | **chưa vẽ** — gold_final cần Andy vẽ mù trước khi chấm (V3: 226 ảnh ≈ 6 giờ theo 141 ảnh / 4 giờ #1583) |

**Tóm lại — đủ để chạy vòng đầu (ADD-11a) ngay, cần 4 việc dữ liệu trước:** (1) chốt **GT3 122 / 132** · (2) **nạp task 39 vào sổ nhãn pipeline** (`import_expert`) · (3) chọn **lô M0 ~30 ảnh `train_fit` chưa xét** · (4) dựng lại **ảnh mẫu A1**. Mask Stage 2 và gold_final (`inspection_14`) là thiếu lớn tiếp theo, chưa chặn vòng đầu.

### 9.22 Dùng 7 lớp Hydro + `other` có làm khó LineVue / khách mới không? Lưu ý: khách chỉ đưa prompt + anchors (Andy #1662)
**Có làm khó, nếu coi 7 lớp Hydro là cố định.** Slide James: lớp = **type · anchors · prompts** do khách định nghĩa — không có danh sách lớp sẵn. LineVue khách **không đưa lớp nào** (chỉ thư mục); 7 lớp Hydro vào dự án vì Andy chọn chuẩn chuyên gia Hydro làm quy ước vẽ (QĐ 104 / DEC-001 C2), không phải yêu cầu khách.

| Vấn đề (V0) | Hệ quả |
|---|---|
| LineVue dồn vào **crushed + long scratch** (~75 %); bent / broken / welded gần như không có (1–4 box) | 3–4 lớp Hydro **rỗng** → không có ảnh mẫu, không đo được, làm nhiễu bước chọn tên |
| `other` = 20 box ở task 39 (12 %) | LineVue có loại vết **Hydro không có** (vd vết sơn, ố — CT-055) → bị dồn vào một thùng chung |
| Khách mới có loại lỗi khác hẳn | 7 lớp Hydro **không dùng lại được**; định nghĩa Hydro (CC BY-NC-SA) chỉ được làm tham khảo nội bộ (FID-016) |

**Thiết kế đúng ý slide — không phụ thuộc danh sách lớp:**
1. **Tìm vùng (ô 3–4) không cần lớp**: GPT S2 / bản đồ / SAM 3 tìm "vết" một lớp → chạy được cho mọi khách.
2. **Gọi tên chỉ từ prompt + anchors của khách**: mỗi lớp = **tên + câu mô tả (prompt) + vài ảnh mẫu** (Class Card FID-016); bộ so ảnh (FID-015) gọi tên trong **đúng danh sách khách đưa**, lớp nào không có ảnh mẫu thì không tồn tại.
3. Khách mới = Class Card mới + ảnh mẫu mới — **không sửa code**; 7 lớp Hydro chỉ là gợi ý ban đầu khi khách chưa có từ vựng.

**Đề xuất cho LineVue trong EXP-053 (Andy quyết — đổi QĐ 104 / DEC-001 C2 phần lớp):** danh sách lớp = **crushed · long scratch · deposit · `khác`** (spaced / welded / broken / bent / other gộp vào `khác` tới khi đủ ≥ 5 ảnh mẫu) — ảnh mẫu hiện có (sổ QĐ 118, 53 ảnh, V0 cộng thô task 39 + s1b002): crushed ~91 box · long scratch ~76 · deposit ~22 · `khác` ~33. Chuẩn vẽ box DEC-001 (cỡ box theo sợi) **giữ nguyên** — chỉ đổi danh sách tên. Chấm EXP-053 báo cả hai: 4 lớp LineVue và 8 lớp cũ (để so).

### 9.23 Thống kê lại lỗi LineVue theo danh sách Andy (Andy #1669 → QĐ 119)
**Danh sách lớp LineVue (QĐ 119):** crushed · spaced strand · long scratch · **deposit** (vật lạ, **vết sơn, vết keo dính**) · **discoloration** (bong tróc sơn, ố màu, oxy hoá) · `other` (**6 lớp lỗi**) + **`bong_ram` = nhãn không phải lỗi** (chốt #1674). Chuẩn vẽ box DEC-001 giữ nguyên. Lý do giữ bóng râm (#1672 / #1673): LineVue nhiều bóng, model nhầm bóng thành deposit (task 35 frame 18) / bản đồ báo bóng là bất thường (EXP-022: 2–3 / 12) — bỏ hẳn thì model không có gì để học "bỏ qua". Cách dùng: khoanh mẫu ~30–50 box `bong_ram` ở `train_fit` (khi duyệt lô M0) → ảnh mẫu âm lọc nháp · lớp nhiễu RF-DETR · đo báo nhầm; không tính vào kết quả lỗi, bỏ khi xuất annotation; `detect_prompt` thêm *"shadows and tree shade on the cable are NOT defects"*.

**Kiểm dữ liệu hiện có** (box người vẽ, V0 `projects/linevue/data/labels/human_labels_all.jsonl` — các bộ vẽ theo 7 lớp Hydro cũ):

| Lớp LineVue | GT3 (132) | task 39 (164) | s1b002 (57) | GT2 (247) | Ghi chú |
|---|---|---|---|---|---|
| crushed | 57 | 72 | 19 | 73 | đủ |
| long scratch | 44 | 55 | 21 | 56 | đủ |
| deposit | 21 | 9 | 13 | 12 | **chưa gồm vết sơn / keo** nếu trước đây vẽ vào `other` hoặc bỏ qua |
| spaced strand | 3 | 6 | 3 | 36 | ít (GT2 cao vì dựng từ đề xuất bản đồ) |
| **discoloration** | **— (không có lớp)** | **—** | **—** | **—** | trước đây ghi vào `other` (GT2: 2 box ghi chú "was discoloration") hoặc **không vẽ** (Hydro không coi là lỗi) |
| `other` | 2 | 20 | 1 | 8 | **cần tách lại**: có thể là discoloration / sơn / keo / bóng |
| welded / broken / bent (Hydro) | 5 | 2 | 0 | 3 | gộp vào `other` |
| **bóng râm (không lỗi)** | — | — | — | — | chỉ có 2 ảnh âm khó Andy đánh dấu ở task 35 (`runs/LVL-EXP-040/hard_negatives_v0.json`); Qwen từng nhầm bóng = deposit |
| missed_defect (chưa gán lớp) | — | — | — | 59 | cần gán lớp |

**Hệ quả (phải làm trước khi đo gọi tên):**
1. **Discoloration chưa có nhãn nào** → không có ảnh mẫu, không chấm được lớp này; GT3 vẽ theo Hydro nên **có thể đã bỏ qua ố màu / bong sơn** → recall discoloration trên GT3 chưa biết.
2. **31 box `other`** (GT3 2 · task 39 20 · s1b002 1 · GT2 8) cần Andy **gán lại lớp** (discoloration / deposit / other / bóng) — chỉ đổi tên, không vẽ lại (QĐ 114; ~10 phút, V3).
3. **Bổ sung discoloration + vết sơn / keo + bóng râm**: một lượt Andy xem lại GT3 (24 ảnh) chỉ để **thêm** vết loại mới (~15–20 phút, V3) → GT3 v1.2; ảnh mẫu discoloration lấy từ `train_fit` (lô M0 hoặc ảnh "good" lượt 14 có ố màu kim loại — **không dùng: lượt 14 là đề thi khoá**).
4. Bóng râm: nhãn `bong_ram` (không phải lỗi) — gom 30–50 box mẫu ở lô M0; hiện có 2 ảnh (task 35).
5. Class Card LineVue v2 (`configs/projects/linevue.project.yaml`): 6 lớp lỗi + `bong_ram` + aliases + prompt — nháp ở EXP-053 §1b, Andy duyệt.

## 10. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-24 | Thêm §9 hỏi – đáp làm rõ (Andy #1611 / #1612 / #1613): §9.1 pipeline James — đạt gì theo từng ô slide, prompt / box / point / mask / OBB / tên lỗi / hiệu suất, áp dụng thực tế (+ bảng gọn) · §9.2 GPT không gọi tên + 4 cách anchors ra nhãn cho box (A so ảnh DINOv2 · B ảnh mẫu trong prompt VLM · C phân loại nhẹ · D Stage 2 nhiều lớp) · §9.3 đưa A–D vào EXP-052 v0.2 (Andy #1614), sửa ảnh mẫu bỏ gold v1 (CA-052); Andy đồng ý (QĐ 116) · §9.4 dataset + Stage 0 / 1 / 2 đã thử tới đâu · §9.5 khách mới: chạy được không, khâu nào phải train (Andy #1615) · §9.6 LineVue như khách mới: đối chiếu nghiệm thu SRS CS / ST1 / ST2 / P1 + ADD-09…11b — chưa nghiệm thu trọn, 5 bước để đạt (Andy #1616) · §9.7 đính chính "cold start đạt" = chỉ đạt quy trình; ô 5 YES theo QĐ 79 trên nháp Qwen, chưa có ngưỡng (Andy #1617, CA-053) · §9.8 good enough = prelabel tiết kiệm công người, không ngưỡng số; cách đo M / D (Andy #1618, QĐ 117) · §9.9 good enough ≠ đủ mẫu: 3 điểm quyết định trên lưu đồ, đề xuất hoà QĐ 117 với "score on gold", 7 chỗ hở H1–H7 (Andy #1619) · §9.10 ô 5 = cổng chọn đường, chất lượng chỉ ở Stage 2 khi đủ nhãn — đo bằng đường học theo lớp (Andy #1620) · §9.11 suy luận V3 nghĩa "Good enough" của James + câu hỏi xác nhận (Andy #1621) · §9.12 kiểm kê Stage 0: thước đã dùng + từng khâu × EXP × dataset × kết quả (Andy #1622) · §9.13 chưa có EXP Stage 0 trọn vòng; đề xuất 1 EXP trên GT3 (Andy #1623) · §9.14 GT3 cỡ + phân bố lớp khớp LineVue (Andy #1624 / #1625) · §9.15 kế hoạch EXP Stage 0 trọn vòng trên GT3, 6 bước (Andy #1626) · §9.16 GT3 đủ chưa: số (KTC) + chất lượng + 4 đề xuất (Andy #1627) · §9.17 dataset kế hoạch + good / anomaly lẫn lộn (số V0) + 6 quy tắc (Andy #1628) · §9.18 kho ảnh lành: 12 ảnh Andy xác nhận dùng được, B0 526 chưa xác nhận (Andy #1629) · §9.19 kiểm lại: 18 ảnh không vết + vùng cáp lành ~124 ảnh; đề xuất kho B1-vùng (Andy #1630) · §9.20 kiểm CVAT: task 38 +10 box / task 39 +13 box sau pull, task 34 chưa pull; tách LineVue / Hydro (Andy #1633 / #1634) · §9.21 dataset LineVue cần cho full pipeline + 4 việc dữ liệu trước vòng đầu (Andy #1647) · §9.22 7 lớp Hydro làm khó LineVue / khách mới → lớp chỉ từ prompt + anchors; đề xuất 4 lớp LineVue (Andy #1662) · §9.23 lớp LineVue theo QĐ 119 + kiểm dữ liệu (discoloration chưa có nhãn, 31 box other cần gán lại, bóng râm âm khó) (Andy #1669) · §9 = Phần A "bám pipeline James"; thân §0–§8 chưa sửa; Word v0.2 |
| v0.1 | 2026-10-24 | Bản đầu (Andy #1601 / #1602): đánh giá 4 khả năng, hành trình thử nghiệm, kết quả GT3, phân bố lỗi, đánh giá tổng, đề xuất kiến trúc lai + 4 thử nghiệm tiếp, rủi ro; Word v0.1 |
