# LVL-RPT-028 — Đánh giá tổng hợp: GPT + SAM 3 và các cải tiến tới hôm nay (LineVue)
ID: LVL-RPT-028 | Version: v0.1 | Status: DRAFT | Date: 2026-10-24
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

## 9. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-24 | Bản đầu (Andy #1601 / #1602): đánh giá 4 khả năng, hành trình thử nghiệm, kết quả GT3, phân bố lỗi, đánh giá tổng, đề xuất kiến trúc lai + 4 thử nghiệm tiếp, rủi ro; Word v0.1 |
