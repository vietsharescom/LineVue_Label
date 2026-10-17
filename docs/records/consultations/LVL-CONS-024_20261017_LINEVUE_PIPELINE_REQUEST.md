# LVL-CONS-024 — Phản biện toàn bộ pipeline gán nhãn (zero-shot VLM + SAM 3 + model train) và cách xử lý dataset LineVue mới chỉ có nhãn cấp ảnh
ID: LVL-CONS-024 | Version: v0.1 | Status: DRAFT | Date: 2026-10-17
Liên quan: [LVL-RPT-012](../reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/README.md) · [LVL-RPT-011 v0.9](../reports/LVL-RPT-011_20261014_TONG_HOP_THU_NGHIEM_HYDRO/README.md) · EXP-002 · 004 · 006 · 009 · 010 · 011 · 012 · 013 · 014 · EXP-015 (DRAFT) · FID-002 / 003 / 004 / 005 / 007 / 009 · SRS-P1-001 / 002 · SRS-CS-001…007 · SRS-ST1-002…005 · SRS-ST2-001 / 005 · OPN-02 / 03 / 08 / 09 · nguồn Andy 2026-10-16 / 17 (không lớp · pipeline sàn · Stage 0 khám phá)
Nguồn được hỏi: GPT · Grok · Copilot — nguyên văn lưu ở `LVL-CONS-024/` (`gpt.md`, `grok.md`, `pilot.md`, không sửa)
Bản Word để gửi / đọc: [LVL-CONS-024_request_v0.1.docx](LVL-CONS-024/LVL-CONS-024_request_v0.1.docx) (sinh bằng `make_report.py` của RPT-012, nội dung y nguyên tệp này)

<!-- Cách gửi: Andy dán NGUYÊN §1 dưới đây (tự đủ, không cần dán file khác). §1 chỉ chứa SỐ TỔNG HỢP.
     Dataset Hydro-Québec CableInspect-AD là CÔNG KHAI (CC BY-NC-SA). Dataset LineVue là DỮ LIỆU KHÁCH:
     KHÔNG gửi ảnh, KHÔNG gửi tên tệp — §1 chỉ mô tả bằng số đếm (AIMS §8 L3). Andy #514 (2026-10-17). -->

## 1. Câu hỏi (dán nguyên phần này cho AI)
**Bối cảnh.** Chúng tôi xây một công cụ gán nhãn lỗi bề mặt (cáp điện cao thế, ảnh chụp từ robot chạy trên dây) theo thiết kế của trưởng dự án:
- **Cold start cho mỗi lớp mới:** khai lớp (type, anchors, prompts) → người gán một gold set nhỏ (chỉ để chấm, không bao giờ train) → VLM tìm vật (box hoặc point; Qwen chạy tại chỗ) → SAM 3 tạo mask → OBB → "good enough?" chấm trên gold → YES: dùng nháp; NO: người gán từ đầu.
- **Stage 1:** người sửa nháp trong CVAT. **Stage 2:** khi đủ nhãn, train model riêng của dự án (RF-DETR box + Mask2Former mask), model làm nháp, người sửa, train lại sau N nhãn, chỉ giữ model mới nếu tốt hơn trên gold.
- Nhãn bàn giao mỗi lỗi: **mask + box + point + OBB**. Phần cứng: một GPU 6 GB (RTX 2060).

**Bằng chứng — dataset thử (công khai) hydro_sim = Hydro-Québec CableInspect-AD chia lại theo lỗi độc lập** (7 lớp chuyên gia: broken / welded / bent / spaced strand, long scratch, crushed, deposit). Gold: 289 khung, 494 lỗi (105 có mask chuyên gia); khi chấm bootstrap chỉ có **~9 nhóm độc lập**. Khớp: box / mask IoU ≥ 0,3; point nằm trong box gold. "7 lớp" = tìm + gọi đúng lớp (chấm từng lớp rồi gộp); "1 lớp" = chỉ tìm chỗ có lỗi.

| # | Phép thử | Kết quả chính |
|---|---|---|
| E1 | Qwen3-VL 2B / 4B zero-shot, **hỏi 7 lần, mỗi lần 1 lớp** | box F1 0,07 / 0,09 · point F1 0,13 / 0,12 · precision 0,04–0,08 (Qwen trả lời cả khi lớp vắng) |
| E2 | Qwen 2B / 4B, **hỏi 1 lần "defect on the cable", không lớp** | **point: P 0,66 / R 0,38 / F1 0,49 (KTC 95 % 0,38–0,58)** (2B) · 0,60 / 0,38 / 0,46 (4B) · box: 0,41 / 0,27 / 0,33 (2B) · 0,36 / 0,22 / 0,28 (4B) |
| E3 | SAM 3 với gợi ý **chuyên gia** (644 mask, TRAIN) | IoU mask TB: **box 0,47** vs **1 point 0,31**; box hơn ở 7 / 7 lớp; lỗi gọn 0,60–0,70, lỗi dài / mảnh 0,29–0,36 (kể cả với box chuyên gia); 1 point → SAM 3 trả 3 mask, luật "score SAM 3 cao nhất" hay chọn **mask cả sợi cáp** |
| E4 | Pipeline zero-shot **Qwen → SAM 3**, 7 lớp | mask F1 0,02–0,04 · box từ mask 0,05–0,09 (≈ Qwen một mình) · IoU mask đầu–cuối 0,07–0,19 |
| E5 | RF-DETR Small + Mask2Former Swin-T **train trên nhãn chuyên gia** TRAIN (mức trần; KHÔNG có Qwen / SAM 3 phía trước), 3 lần train | box F1 **0,64–0,65** (7 lớp), **0,70** (1 lớp) · point 0,42–0,60 · mask F1 0,16–0,45 · IoU mask đầu–cuối 0,11–0,28 · long scratch: box 0,16–0,20, **mask 0**; bent: box 0–0,07, mask 0 |
| E6 | Đường học (train-val) | 200 ảnh / lớp ≈ 0,66–0,68 (toàn bộ 0,69–0,72) · theo lỗi độc lập: 5 lỗi / lớp 0,54–0,64, 10 lỗi / lớp 0,60–0,63 |
| E7 | Checkpoint dự án trước (cùng công thức) trên 44 khung gold sạch | box 0,64 vs train lại 0,58–0,67 → tái lập được; số 0,80 cũ lạc quan (khung test liền khung train + ngưỡng chọn trên tập chấm) |
| E8 | GPT-6 Astra (dự án trước, tập khác, không cùng gold) | box 1 lớp F1 0,74 với ngưỡng chọn trên tập chấm — chỉ tham khảo |

**Chưa đo (khoảng trống):** cả chuỗi nối zero-shot → người sửa → train → chấm (chỉ có mức trần E5); Qwen → SAM 3 ở chế độ 1 lớp; mAP / AP cho RF-DETR / Mask2Former; thời gian người sửa nháp (CVAT pilot); ghép point với box; luật chọn mask khác cho point; dự phòng khi mask xấu.

**Dataset mới của khách (LineVue) — chỉ mô tả bằng số, không gửi ảnh:** 2.241 ảnh JPG 1920 × 1080 (2.230 khác nhau), cùng loại cảnh với Hydro (cáp chụp từ robot), **0 ảnh trùng tuyệt đối** với Hydro. **Chỉ có nhãn cấp ảnh**: `anomaly` 1.250 / `good` 991; **không** box / mask / point / tên lớp (1.248 ảnh lỗi ghi "unspecified", 2 ảnh "cable_deform"). Ảnh là khung video từ 13 lượt kiểm tra; lỗi xuất hiện thành cụm khung liền nhau → ước **~100 lỗi độc lập** (~12 khung / lỗi). Có 2 nhóm phụ không rõ nguồn (39 ảnh lỗi bị cắt viền, 200 ảnh tốt từ video cũ, không có số khung). Tên tệp gợi ý đây có thể chỉ là phần validation. Khách gần như chưa nói gì về loại lỗi.

**Pipeline chúng tôi đề xuất (chưa duyệt):**
1. **Stage 0 khám phá** (yêu cầu của chủ dự án): khách chỉ đưa ảnh + vài dòng mô tả (công ty, ngành, sản phẩm, lỗi hay gặp). Hệ thống tự dựng câu hỏi "defect on the <sản phẩm>" → **Qwen point, 1 lần, không lớp** tìm lỗi → hỏi Qwen "đây là lỗi gì?" cho từng vùng → **gom tên gần nghĩa** (dirty / deposit / plastic cover…) → thống kê tên phổ biến nhất theo lỗi độc lập → **đề xuất** danh sách lớp kèm ảnh mẫu → **người review và quyết định**; lặp lại mỗi lô, lớp mới tham gia vòng lúc khác. Máy không bao giờ tự quyết lớp.
2. Gold do người gán (point + box + mask một phần + lớp), đóng băng.
3. Nháp: Qwen point (tìm) → box Qwen chứa point → **SAM 3 nhận box** (vẽ) → mask → box / point / OBB suy từ mask; mask bị cờ (tràn box, quá lớn, nhiều mảnh) → giữ box / point gốc của Qwen.
4. "Good enough?" theo lớp: mốc tạm precision ≥ 0,5 + đo phút sửa trong CVAT.
5. Stage 1 người đặt lớp + sửa; Stage 2 RF-DETR box + Mask2Former mask khi đủ ~5–10 lỗi độc lập / lớp.
6. Nhánh lỗi mảnh / sợi: bàn giao box + point + OBB, mask do người vẽ; thử độ phân giải cao, clDice, nhiều điểm cho SAM 3.

**Phản biện chính chúng tôi đã tự nêu:** nền số mỏng (1 dataset thay thế, ~9 nhóm độc lập); recall zero-shot 0,38 → Stage 0 sẽ thiếu lỗi hiếm / mảnh; 3 bước Stage 0 (tìm → đặt tên → gom) chưa đo, lỗi nhân nhau; ở quy mô ~100 lỗi, người lướt ~100 cụm có thể rẻ hơn; chưa thử **phát hiện bất thường không giám sát** học trên ảnh `good`.

**Câu hỏi:**
- **Q1 — Công cụ "tìm lỗi" cho khách chỉ có nhãn cấp ảnh `anomaly` / `good`.** Nên dùng (a) VLM zero-shot (Qwen point không lớp, E2), (b) phát hiện bất thường không giám sát học trên ảnh `good` (họ PatchCore, PaDiM, EfficientAD…), hay (c) kết hợp (bất thường khoanh vùng → VLM / người đặt tên)? Phương pháp cụ thể nào chạy được trên GPU 6 GB, licence cho phép dùng thương mại, cho bản đồ nhiệt đủ chính xác với lỗi nhỏ / mảnh trên cáp? Đo so sánh (a) và (b) thế nào cho công bằng trên dữ liệu này?
- **Q2 — Stage 0 tự đặt tên và gom nhóm.** VLM nhỏ (2B / 4B) đặt tên lỗi tự do trên vùng cắt có đáng tin không? Nên gom theo **tên** (embedding văn bản, chuẩn hoá đồng nghĩa), theo **hình ảnh** (embedding ảnh vùng lỗi, ví dụ DINOv2 / CLIP, rồi người đặt tên), hay cả hai? Đo chất lượng khám phá thế nào (độ phủ lớp, độ sạch nhóm) khi đã biết đáp án 7 lớp Hydro? Có công trình / công cụ "open-vocabulary defect discovery" hoặc "human-in-the-loop class discovery" nào nên học theo?
- **Q3 — Point để tìm, box để vẽ.** Kết luận E2 + E3 có hợp lý không? Cách tốt nhất để có box cho SAM 3 từ point (dùng box VLM chứa point; hỏi VLM box quanh point; SAM 3 với nhiều điểm dương / âm; chọn mask nhỏ nhất chứa point thay vì score cao nhất)? Luật chọn mask nào cho prompt 1 điểm trên vật nhỏ nằm trên vật lớn?
- **Q4 — "Mask là nguồn duy nhất" cho box / point / OBB.** Thiết kế này có phải thực hành tốt không? Nên có dự phòng thế nào khi mask xấu, và cờ / ngưỡng nào phát hiện mask xấu mà không cần gold?
- **Q5 — Lỗi dài / mảnh / sợi** (long scratch, bent strand, spaced strand): cả SAM 3 lẫn Mask2Former đều kém (E3, E5). Hướng nào đáng thử nhất trên GPU 6 GB: độ phân giải cao / cắt ô, mô hình thiên về đường (line / curvilinear segmentation), chỉ số clDice / phủ chiều dài, nhãn polyline thay mask, hay chấp nhận "chỉ box + point" cho lớp này?
- **Q6 — Train Stage 2 trên nháp chưa người sửa** (kế hoạch "mức sàn"): nháp 1 lớp precision ~0,4–0,66, recall ~0,3–0,4. Kỳ vọng thực tế? Kỹ thuật pseudo-label / học với nhãn nhiễu (lọc theo độ tin cậy, nhiều vòng, co-teaching…) nào đáng dùng? Có nên làm hay đi thẳng tới người sửa?
- **Q7 — Gold và phép chia cho LineVue** với ~100 lỗi độc lập, ước bằng cụm khung liền nhau: chia train / đánh giá / test thế nào (theo lượt kiểm tra hay theo cụm + khoảng đệm), gold bao nhiêu khung / lỗi, bao nhiêu ảnh `good`, tối thiểu bao nhiêu lỗi độc lập / lớp để kết luận theo lớp? Xử lý 2 nhóm phụ không có số khung thế nào?
- **Q8 — Chỉ số và mốc "good enough".** F1 @ IoU 0,3 có hợp lý cho lỗi nhỏ / mảnh hay phải 0,5? Point nên chấm "trong box" hay "trong mask"? VLM không có điểm tin cậy → không có mAP: thay bằng gì? Mốc hoà vốn precision ≈ 0,5 (giả định mỗi thao tác sửa tốn thời gian như nhau) có cơ sở không, và nên thiết kế CVAT pilot đo công sửa thế nào?
- **Q9 — Thứ tự thử nghiệm.** Kế hoạch: P0 thẻ dữ liệu + phép chia → P1 thử cấp ảnh (Qwen vs baseline bất thường) → P2 người gom ~100 cụm và đặt lớp → P3 gold → P4 Stage 0 trên gold → P5 CVAT pilot → P6 train Stage 2. Song song trên hydro_sim: chấm lại 1 lớp, luật dự phòng mask, mức sàn (train trên nháp), khám phá lớp tự động. Bạn sẽ đổi thứ tự / bỏ / thêm gì? Việc nào cho nhiều thông tin nhất với ít công nhất?
- **Q10 — Chúng tôi đang sai ở đâu?** Giả định hay kết luận nào ở trên dễ sai nhất (ví dụ: Qwen 2B đủ dùng, SAM 3 là lựa chọn mask đúng, model train 0,64–0,70 sẽ lặp lại trên dữ liệu khách, ~100 lỗi đủ để làm gì)? Rủi ro nào chúng tôi chưa thấy?

**Trả lời theo khuôn, mỗi Q:** Quan điểm · Lý do · Nguồn (link, trang) · Độ tin cậy (cao / vừa / thấp). **Bắt buộc:** chỉ ra chỗ chúng tôi có thể đang sai. Không chắc thì nói không chắc; không bịa nguồn; nêu rõ phương pháp / licence nào bạn chưa kiểm.

## 2. Bảng đối chiếu (Claude điền khi có trả lời — mỗi ý một dòng)
| Q | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng (V0 đo lại / V1 đọc nguồn / SAI / chưa kiểm — V3) | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| — | — | (chưa gửi) | — | — | — |

## 3. Kết luận + việc
- (chờ trả lời)

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
- (chờ trả lời)

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-17 | Soạn câu hỏi (Andy #514 câu 2): bằng chứng E1–E8 (số V0 từ RPT-011 v0.9 / RPT-012), dataset LineVue chỉ bằng số đếm, pipeline đề xuất, tự phản biện, Q1–Q10. Chờ Andy gửi |
