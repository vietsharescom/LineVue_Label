# LVL-RPT-012 — Dataset LineVue mới: khảo sát + bài học từ hydro_sim + pipeline đề xuất + kế hoạch thử nghiệm (bàn giao phiên mới)
ID: LVL-RPT-012 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17
Truy vết: SRS-P1-001 · SRS-P1-002 · SRS-CS-001 · SRS-CS-005 · SRS-CS-007 · SRS-ST1-002 · SRS-ST1-004 · SRS-ST1-005 · SRS-ST2-001 · SRS-ST2-005 · nguồn [20261016_andy_khong_lop.md](../../source/20261016_andy_khong_lop.md) · [20261016_andy_pipeline_san.md](../../source/20261016_andy_pipeline_san.md) · [20261017_andy_stage0_kham_pha.md](../../source/20261017_andy_stage0_kham_pha.md) · số đo: [LVL-RPT-011 v0.9](../LVL-RPT-011_20261014_TONG_HOP_THU_NGHIEM_HYDRO/README.md) · EXP-002 · 004 · 006 · 009 · 010 · 011 · 012 · 013 · 014 · kế hoạch: EXP-015 (DRAFT) · CA-016 · CA-017 · tư vấn: [LVL-CONS-024](../../consultations/LVL-CONS-024_20261017_LINEVUE_PIPELINE_REQUEST.md)
Owner: Andy Phan | Author: Claude

**Bản Word:** [LVL-RPT-012_LINEVUE_DATASET_PIPELINE_DE_XUAT_v0.1.docx](LVL-RPT-012_LINEVUE_DATASET_PIPELINE_DE_XUAT_v0.1.docx) — sinh từ README này bằng [make_report.py](make_report.py) (nội dung y nguyên, trang ngang).

> **Đọc file này ĐẦU phiên mới** khi làm tiếp dataset LineVue / pipeline. Mọi số có mức bằng chứng: **V0** = Claude đọc / đếm trực tiếp trong phiên 2026-10-16 / 17; **V2** = kiến thức chung, chưa tra nguồn; **V3** = ước tính / giả thuyết. Dữ liệu LineVue là **dữ liệu khách**: ngoài git (`data/` gitignore), **không gửi GPT / AI ngoài**, không gộp với Hydro.

## 0. Tóm tắt một trang
| Câu hỏi | Trả lời ngắn |
|---|---|
| Dataset mới là gì? | 2.241 ảnh JPG (2.230 khác nhau) cáp điện chụp từ robot trên dây — **chỉ có nhãn cấp ảnh** `anomaly` (1.250) / `good` (991); **không** box / mask / point / tên lớp (V0, §2) |
| Khác Hydro thế nào? | Cùng loại cảnh, **0 ảnh trùng tuyệt đối** với 4.798 ảnh Hydro; không có lớp chuyên gia, không có đơn vị độc lập do khách khai (V0) |
| Bài học chính từ hydro_sim? | (1) hỏi Qwen **không lớp** tốt hơn hẳn hỏi theo lớp · (2) **point để tìm**, **box để SAM 3 vẽ** · (3) model **train trên nhãn người** vượt xa zero-shot · (4) **mask và lỗi mảnh / sợi** là điểm yếu (V0, §3) |
| Pipeline đề xuất? | Stage 0 khám phá (máy đề xuất lớp, người quyết) → Stage 1 người sửa nháp trong CVAT → Stage 2 RF-DETR + Mask2Former; nhánh riêng cho lỗi mảnh (§4) |
| Phản biện mạnh nhất? | Nền số mỏng (1 dataset thay thế, 9 nhóm độc lập khi chấm gold), recall zero-shot 0,38, 3 bước của Stage 0 khám phá **chưa đo**, có hướng chưa thử: **phát hiện bất thường học trên ảnh `good`** (§5) |
| Làm gì trước? | P0 thẻ DS-002 + phép chia (CPU) → P1 thử cấp ảnh trên LineVue: Qwen vs baseline bất thường (GPU ~1–2 h) → P2 người gom ~100 cụm lỗi và đặt lớp → P3 gold LineVue → P5 CVAT pilot (§6) |
| Cần Andy quyết? | 11 điểm ở §7 (licence / nguồn dữ liệu, đơn vị độc lập, Stage 0, thứ tự thử, gửi CONS-024…) |

## 1. Bối cảnh và nguồn yêu cầu
- Đề bài gốc: 3 slide James 09/10 (`docs/records/source/20261009_james_slides/`). Slide 1 cold start (Define class → Gold → VLM → SAM 3 → Good enough?), slide 2 vòng 2 stage, slide 3 Phase 1 (GPT ~50 ảnh LineVue, Qwen tại chỗ, pipeline một người dùng). Slide 1 có câu *"Classes join the loop at different times"*.
- Yêu cầu mới của Andy 2026-10-16 / 17 (nguyên văn trong 3 tệp nguồn ở dòng Truy vết):
  1. Khách mới **không có lớp** → đo bài toán "tìm mọi lỗi" (đã làm: EXP-014).
  2. Thử **toàn bộ pipeline** zero-shot Qwen → SAM 3 → train RF-DETR + Mask2Former (kế hoạch EXP-015, DRAFT).
  3. **Stage 0**: khách chỉ đưa ảnh + mô tả công ty / ngành / sản phẩm / lỗi; hệ thống **tự nhận dạng, đặt tên, thống kê tên gần nghĩa, đề xuất** loại lỗi theo thời gian; **người review và quyết định**, máy không quyết.
- Hydro 7 lớp **chỉ là tham khảo** cho dự án cáp; khách khác sẽ có loại lỗi khác (Andy #512).

## 2. Dataset LineVue — khảo sát (V0, chỉ đọc, 2026-10-16)
Đường dẫn: `data/raw/LineVue data/` (ngoài git). Thẻ dữ liệu **LVL-DS-002 chưa lập** (P0).

### 2.1 Số liệu
| Mục | Kết quả |
|---|---|
| Tệp | 2.241 JPG, ~1,0 GB; **2.230 nội dung khác nhau** (11 tệp trùng nội dung trong chính bộ này) |
| Cấu trúc | `anomaly/` 1.250 · `good/` 991 — nhãn duy nhất là **cấp ảnh** |
| Nhóm theo tên tệp | `anomaly`: 1.209 `new_inspection_<NN>` (13 lượt kiểm tra: 04, 05, 09, 14, 15, 19, 20, 22, 29, 40, 46, 47, 49) + 39 `old_old_defect_folder` + 2 `cable_deform` · `good`: 791 `new_inspection_<NN>` (8 lượt: 04, 05, 09, 14, 15, 19, 29, 40) + 200 `old_old_video` (tên `xxx`, không có lượt) |
| Tên lỗi | gần như không có: `unspecified` (1.248) · `cable_deform` (2) |
| Kích thước | 1920 × 1080 (khung video); riêng 39 ảnh `old_defect_folder` ~1.650–1.800 × 930–940, mỗi ảnh một cỡ, lưu RGBA nhưng kênh alpha toàn 255 |
| Khung video | số khung trong tên (`f000xxxxx`); lỗi xuất hiện thành **cụm khung liền nhau** |
| Lỗi độc lập (ước) | **~100 cụm** trong 1.209 ảnh lỗi (khoảng cách khung > 30 → cụm mới: 107; > 100: 100; > 300: 97) → ~12 khung / lỗi — **ước tính, chưa xác nhận với khách** (OPN-08) |
| Trùng Hydro | **0** trùng tuyệt đối (md5) với 4.798 ảnh `data/raw/cableinspect_ad`; gần trùng **chưa kiểm** |
| Nội dung (xem ~20 ảnh thu nhỏ) | cáp dọc giữa ảnh, khung robot ngang, nền đất / cỏ / xe; lỗi nhỏ trên sợi (xước, tưa, bám bẩn) — **cùng loại cảnh với Hydro** |
| Tiền tố tên `val_` | có thể chỉ là phần validation của bộ lớn hơn — **hỏi khách** |

### 2.2 Đánh giá
- Đây đúng là trường hợp **"khách mới, chưa có lớp, chưa có nhãn vị trí"** — chính bài toán Stage 0.
- **Có lợi:** nhãn cấp ảnh `anomaly` / `good` cho phép **thử ngay không cần gán** (thử cấp ảnh, P1); folder `good` dùng đo báo nhầm, làm mẫu âm khi train, và là đầu vào cho phương pháp bất thường học trên ảnh tốt.
- **Rủi ro:** (a) chỉ ~100 lỗi độc lập → gold mỗi lớp rất nhỏ, nhiều lớp < 5 lỗi (luật #70 → chỉ mô tả); (b) đơn vị độc lập chỉ ước → chia sai sẽ rò; (c) 2 nhóm `old` không có lượt / khung → không đặt được vào phép chia; (d) licence / quyền dùng chưa biết; (e) chưa biết khách muốn những lớp nào.
- **Đề xuất xử lý nhóm `old`:** để **ngoài phép chia chính**; 39 ảnh lỗi có thể dùng làm ảnh mẫu (anchors / minh hoạ khi đặt lớp); 200 ảnh tốt có thể làm mẫu âm phụ — tuỳ Andy (§7).
- **Hình nhóm `old` (v0.2, Andy #531 / #532)** — ảnh ghép sinh bằng `scripts/linevue_contact_sheets.py`: [39 ảnh lỗi `old_defect_folder`](figs/linevue_old_defect_39_1.jpg) · 200 ảnh tốt `old_video` [1](figs/linevue_old_video_200_1.jpg) [2](figs/linevue_old_video_200_2.jpg) [3](figs/linevue_old_video_200_3.jpg) [4](figs/linevue_old_video_200_4.jpg) [5](figs/linevue_old_video_200_5.jpg). Nhận xét (V0 xem ảnh thu nhỏ; loại lỗi **chưa phân biệt được**): 39 ảnh lỗi cùng bố cục (cáp dọc giữa, thanh kẹp ngang), nền rất khác nhau (cỏ / đất / lá thu) → nhiều lượt / mùa; 2 ảnh (`idx000532`, `idx000823`) có viền đen trái; vài ảnh thấy vết trên cáp (`idx000431`, `000518`, `000802`, `000887`). 200 ảnh tốt từ **4 video cùng ngày 2024-06-17** (`old_video_1…4`, 73 / 65 / 40 / 22 ảnh — V0 đếm tên tệp; bản đầu ghi nhầm "một video" do chỉ xem tấm ghép đầu), nền chuyển từ đất có xe tải / xe cẩu sang cây bụi; cáp lệch trái. 3 cặp trong 39 ảnh lỗi trùng tuyệt đối (`idx532 = 823`, `636 = 849`, `651 = 837` — LVL-DS-002). **Hệ quả:** model bất thường học trên 200 ảnh này có thể học "video cũ / nền" thay vì "cáp bình thường"; 39 ảnh lỗi khác cỡ cắt → model có thể nhận ra lỗi nhờ cỡ ảnh → cả hai nhóm gắn `group_unknown`, không fit / chấm chính (FID-011 S0-A).
- **Ảnh `good` nghi có lỗi (v0.3, Andy #538)** — `scripts/linevue_good_suspects.py` (split v2): 71 / 791 ứng viên, cặp [good | ảnh lỗi gần nhất]: [1](figs/linevue_good_suspects_1.jpg) [2](figs/linevue_good_suspects_2.jpg) [3](figs/linevue_good_suspects_3.jpg) [4](figs/linevue_good_suspects_4.jpg) [5](figs/linevue_good_suspects_5.jpg) [6](figs/linevue_good_suspects_6.jpg) [7](figs/linevue_good_suspects_7.jpg) [8](figs/linevue_good_suspects_8.jpg) [9](figs/linevue_good_suspects_9.jpg) · danh sách [linevue_good_suspects.json](figs/linevue_good_suspects.json) · phóng to dải cáp cặp sát nhất (`inspection_05` good f686 / lỗi f670): [zoom](figs/linevue_good_suspect_zoom_insp05_f686.jpg) (`scripts/linevue_pair_zoom.py`). Nhận xét + giới hạn: [LVL-DS-002](../../datasets/LVL-DS-002_20261017_LINEVUE.md) ghi chú chất lượng. **Andy #539** khoanh vết trên ảnh **lỗi** f670 ([andy_markup_insp05_f670_light_scratch.png](figs/andy_markup_insp05_f670_light_scratch.png)): "sước nhẹ rất nhẹ, không ảnh hưởng chất lượng" ([nguồn](../../source/20261017_andy_danh_gia_f670.md)) → nhãn `anomaly` của khách có thể gồm cả vết **chấp nhận được** (khớp câu hỏi James #1: anomaly = lỗi xác nhận hay chỉ "khác thường"). **Andy #540** khoanh 4 ảnh lỗi bên phải tấm 3 (`inspection_04` f4396, `inspection_09` f5317 / f5326) ([andy_markup_good_suspects_3_clear_anomaly.png](figs/andy_markup_good_suspects_3_clear_anomaly.png)): "phân biệt rõ anomaly chứ không phải nghi ngờ"; f670 "khó phân biệt hơn" → ảnh `good` bên trái các cặp này **không** đáng nghi (dHash chỉ bắt bố cục); nhãn lỗi có mức rõ khác nhau (rõ → rất nhẹ).

### 2.3 Câu hỏi cho khách (qua Andy)
1. Nguồn, **licence**, quyền dùng (train model? giao model?). Đây là toàn bộ hay chỉ phần `val`?
2. Nhóm `old_old_defect_folder` (39) và `old_old_video` (200) lấy từ đâu, có dùng không?
3. Khách quan tâm **những loại lỗi nào**? Có tên gọi nội bộ không?
4. **Đơn vị độc lập** (OPN-08): có đúng là "lượt kiểm tra + đoạn khung liền nhau" = một lỗi vật lý không? Một lượt kiểm tra là một dây / một ngày / một robot?
5. Mức nào là "đủ tốt" với khách (bỏ sót bao nhiêu chấp nhận được, báo nhầm bao nhiêu chấp nhận được)?

## 3. Bài học từ thử nghiệm hydro_sim (V0 — chi tiết ở RPT-011 v0.9)
Cùng gold hydro_sim v1: 289 khung, 494 lỗi (105 có mask chuyên gia); box / mask khớp khi IoU ≥ 0,3; point khớp khi nằm trong box gold. **7 lớp** = tìm + gọi đúng lớp; **1 lớp** = chỉ tìm chỗ có lỗi.

| # | Bài học | Số (V0) | Nguồn |
|---|---|---|---|
| L1 | Qwen hỏi **theo lớp** gần như vô dụng | F1 0,07–0,13; precision 0,04–0,08 (2B / 4B, box / point) | EXP-002 / 004 |
| L2 | Qwen hỏi **1 lần không lớp** tốt hơn hẳn; **point > box** | 2B point P **0,66** / R **0,38** / F1 **0,49** (KTC 0,38–0,58); 2B box 0,41 / 0,27 / 0,33; 4B ≈ 2B | EXP-014 |
| L3 | **SAM 3 nhận box tốt hơn point** | gợi ý chuyên gia: IoU mask TB 0,47 vs 0,31; box hơn ở 7 / 7 lớp; cùng 8 lỗi: box 0,48 vs point 0,08 | EXP-006 / 005 / 008 |
| L4 | SAM 3 **không sửa được** lỗi tìm của Qwen | James 7 lớp: mask F1 0,02–0,04; box từ mask 0,05–0,09 ≈ Qwen box | EXP-011 |
| L5 | Point → SAM 3 hay ra **mask cả sợi cáp** (luật "score cao nhất") | ví dụ: 3 mask score 0,14 / 0,72 / 0,14 → chọn 548.007 px (cả cáp) | EXP-003 S0 |
| L6 | Model **train trên nhãn người** vượt xa zero-shot | RF-DETR box F1 **0,64–0,65** (7 lớp), **0,70** (1 lớp) — **mức trần** (nhãn chuyên gia, không có Qwen / SAM 3 phía trước) | EXP-010 |
| L7 | **Mask là điểm yếu** kể cả sau train | Mask2Former mask F1 0,16–0,45, IoU đầu–cuối 0,11–0,28 | EXP-010 |
| L8 | **Lỗi mảnh / sợi** thất bại | long scratch box 0,16–0,20, mask **0** (1 mask dự đoán / 16 gold); bent box 0–0,07, mask 0; SAM 3 với box chuyên gia chỉ 0,29–0,36 | EXP-010 / 006 |
| L9 | **Bao nhiêu nhãn đủ** | gộp 7 lớp: 200 ảnh / lớp đạt 0,66–0,68 (EXP-010 toàn bộ 0,69–0,72) · theo lỗi độc lập: 5 lỗi / lớp 0,54–0,64, 10 lỗi / lớp 0,60–0,63 (train-val, **EXP-013 thô, chưa có báo cáo**) | EXP-012 / 013 |
| L10 | Công thức Auto_Label **tái lập** được | cùng 44 khung gold sạch, box 1 lớp: Auto_Label 0,64 vs LVL 0,58–0,67; số 0,80 cũ của Auto_Label lạc quan (rò khung liền + ngưỡng chọn trên tập chấm) | EXP-009 / 010 |
| L11 | "Mask là gốc, box / point / OBB suy từ mask" có **lợi và hại** | mask hỏng → mọi đầu ra hỏng (box từ mask khi gợi ý point 0,05–0,06 < box Qwen 0,07–0,09); cần dự phòng | RPT-011 Design note |
| L12 | Báo cáo phải ghi **đầu vào thật** của mỗi số | CA-016 (cách chấm không thống nhất), CA-017 (trình bày EXP-010 như "James + RF-DETR nối sau") | PROJECT_STATUS |

## 4. Pipeline đề xuất (chưa duyệt — đổi thiết kế cần sửa FID-002 / 004 / 006 / 007 + Andy duyệt)
### 4.1 Luồng chính
| # | Bước (ô James) | Đề xuất | Căn cứ | Trạng thái |
|---|---|---|---|---|
| 0a | Nhận | ảnh + **mô tả tự do** của khách (công ty, ngành, sản phẩm, lỗi hay gặp nếu có) | Andy #511 | yêu cầu mới |
| 0b | Câu hỏi | tự dựng "defect on the **<sản phẩm>**" (+ gợi ý từ mô tả) | L2 | đã đo (hydro_sim) |
| 0c | **Tìm** (ô 3) | **Qwen 2B, point, 1 lần, không lớp** | L1, L2 | đã đo |
| 0d | **Đặt tên** | hỏi Qwen "lỗi này là gì?" trên vùng tìm được | Andy #512 | **chưa đo** |
| 0e | **Gom + thống kê** | gom tên gần nghĩa (+ có thể gom theo hình ảnh), đếm theo lỗi độc lập, tên phổ biến nhất, ảnh mẫu | Andy #512 | **chưa đo** |
| 0f | **Người quyết** (ô 1) | chấp nhận / gộp / đổi tên / bỏ → lớp chính thức (`definition_version`); máy **không** tự quyết; lặp lại mỗi lô (lớp vào vòng lúc khác nhau) | slide 1, Andy #512 | thiết kế |
| 1 | Gold (ô 2) | người gán point + box (+ mask một phần) trên bể đánh giá, đóng băng (FID-003) | slide 1 | quy trình có sẵn |
| 2 | Ghép box cho point | giữ box Qwen chứa point Qwen | L2, L3 | **chưa đo** (EXP-015 C) |
| 3 | **Vẽ** (ô 4) | **SAM 3 nhận box** → mask → OBB / box / point | L3 | đã đo |
| 4 | Dự phòng | mask bị cờ (tràn box, quá lớn, nhiều mảnh) → giữ box / point Qwen | L11 | **chưa đo** (CPU) |
| 5 | Good enough? (ô 5) | theo lớp; mốc tạm precision ≥ 0,5 **+ CVAT pilot đo phút** | L1–L2 | mốc là giả định |
| 6 | Stage 1 | người **đặt lớp** + sửa nháp trong CVAT | slide 2, L1 | đúng slide |
| 7 | Đủ nhãn? (ô 11) | ~5–10 lỗi độc lập / lớp, ~100–200 ảnh / lớp (tạm) | L9 | đo trên hydro_sim |
| 8 | Stage 2 | RF-DETR → box (7 lớp) · Mask2Former → mask · RF-DETR-Seg làm cờ · point / OBB từ mask + dự phòng · giữ model chỉ khi tốt hơn trên gold | L6, L7 | trần đã đo |

### 4.2 Nhánh lỗi mảnh / sợi (thẻ `shape: thin` khi khai lớp — đề xuất)
- Bàn giao **box + point + OBB**; mask do người vẽ hoặc để trống kèm cờ (FID-007 bước 10 "model box, người vẽ mask").
- Thử riêng (chưa đo): ảnh 768 px / cắt ô; chấm clDice (phủ chiều dài); nhiều điểm dương / âm dọc vết cho SAM 3 (CT-019).
- Cần thêm lỗi độc lập — thuật toán không bù được thiếu dữ liệu (bent: 1–10 lỗi).

## 5. Phản biện chính phương án (Andy #513)
| # | Phản biện | Bằng chứng |
|---|---|---|
| R1 | Nền số mỏng: 1 dataset thay thế, gold 289 khung, chấm bootstrap chỉ **9 nhóm độc lập**; KTC rộng | V0 |
| R2 | Recall zero-shot 0,38 → khám phá **thiếu lỗi hiếm / mảnh** — đúng lỗi khách quan tâm | V0 |
| R3 | Stage 0 khám phá có **3 tầng chưa đo** nối tiếp (tìm → đặt tên → gom) → lỗi nhân nhau | V3 |
| R4 | Ở quy mô ~100 lỗi, **người lướt ~100 cụm** (~1–2 h, V3) có thể rẻ và chắc hơn xây hệ thống đặt tên | V3 |
| R5 | Đường tới chất lượng nhanh nhất là **gán người sớm + train** (L6, L9), không phải tối ưu zero-shot | V0 (trần) |
| R6 | Mốc precision 0,5 giả định thao tác bằng thời gian — chưa có CVAT pilot | chưa đo |
| R7 | **Chưa thử phát hiện bất thường không giám sát** (học trên `good`, ví dụ họ PatchCore) — đúng dạng dữ liệu `anomaly` / `good`; cho bản đồ nhiệt chỗ lỗi, không cần lớp / prompt; nằm ngoài slide James | V2, chưa thử |
| R8 | "Máy không quyết" → tải review của người chưa ước | — |

**Phản đề cân nhắc:** gom theo **hình ảnh** (không theo tên) + người đặt tên; so Qwen với baseline bất thường trên LineVue trước khi chọn; gán người sớm, dùng zero-shot chỉ ở lớp đã qua mốc; CVAT pilot trước khi đặt mốc.

## 6. Kế hoạch thử nghiệm (thứ tự đề xuất — mỗi EXP cần README APPROVED trước khi chạy)
| # | Việc | Trên dữ liệu | Hỏi gì | Đầu ra | Tài nguyên (V3) | Phụ thuộc |
|---|---|---|---|---|---|---|
| **P0** | Thẻ **LVL-DS-002** + `linevue.project.yaml` + phép chia theo lượt kiểm tra / cụm khung, khoảng đệm, TEST khoá (FID-009) | LineVue | — | thẻ DS, `projects/linevue/split/v1` | CPU, ~1 h | Andy: licence, nhóm `old`, đơn vị |
| **P1** | **EXP-017** thử **cấp ảnh**: Qwen 2B point "defect on the cable" (1 lần) **và** baseline bất thường học trên `good` (TRAIN) → precision / recall phân biệt `anomaly` / `good` trên VAL | LineVue | VLM hay baseline bất thường tìm lỗi tốt hơn trên dữ liệu thật? | bảng P / R / F1 cấp ảnh + bản đồ nhiệt mẫu | GPU ~1–2 h | P0; licence thư viện baseline (kiểm) |
| **P2** | **Gom cụm cho người**: script xuất bảng ảnh theo cụm khung (+ tuỳ chọn gom theo đặc trưng ảnh); Andy / khách lướt ~100 cụm, đặt tên lớp | LineVue | khách có những loại lỗi nào, bao nhiêu lỗi / loại? | danh sách lớp v1 + số lỗi độc lập / lớp | CPU + người ~1–2 h | P0 |
| **P3** | **Gold LineVue**: 1–3 khung / lỗi trong bể đánh giá (~30–45 ảnh lỗi) + ~15–30 ảnh `good`; point + box (+ mask một phần) + lớp; đóng băng | LineVue | — | gold v1 | người ~vài giờ | P0, P2 |
| **P4** | **Stage 0 trên gold LineVue**: Qwen point → box chứa point → SAM 3 box → mask; chấm theo lớp + 1 lớp | LineVue | nháp zero-shot dùng được ở lớp nào? | bảng như RPT-011 Bảng 1 / 3 | GPU ~1 h | P3 |
| **P5** | **CVAT pilot**: Andy sửa nháp vs gán từ đầu, đo phút (FID-006 bước 2b) | LineVue | mốc "good enough" thật | phút / ảnh, nháp vs scratch | người ~1–2 h | P4 |
| **P6** | Stage 2 LineVue: train RF-DETR + Mask2Former trên nhãn đã sửa khi đủ ~5–10 lỗi / lớp | LineVue | model riêng của dự án tốt đến đâu | box / mask F1 trên gold | GPU vài giờ / lần | P5 |
| H1 | **B0** chấm lại EXP-010 chế độ 1 lớp (point / mask / OBB) → đủ trần | hydro_sim | — | RPT-011 Bảng 4 | CPU phút | — |
| H2 | Luật dự phòng mask xấu + luật chọn mask cho point (nhỏ nhất chứa point) — chấm lại dữ liệu EXP-011 / 006 | hydro_sim | L11, L5 | bảng so luật | CPU | — |
| H3 | **EXP-015 biến thể C** (point lọc box → SAM 3 → train trên nháp, không người) | hydro_sim | mức sàn của cả pipeline | Bảng 6 hàng Floor | GPU ~8 h | Andy duyệt |
| H4 | **EXP-016** khám phá lớp (bước 0c–0e) trên hydro_sim: tìm lại được bao nhiêu trong 7 lớp, nhóm có sạch không; có / không mô tả tự do | hydro_sim | Stage 0 khám phá có khả thi | độ phủ lớp, độ sạch nhóm | GPU ~1–2 h | Andy duyệt; nên sau P2 để so với người |
| H5 | Nhánh lỗi mảnh: 768 px / cắt ô, clDice, nhiều điểm (CT-019) | hydro_sim | L8 | — | GPU vài giờ | sau H2 |
| H6 | Báo cáo EXP-013 (README §4–§7 + Word) | hydro_sim | — | hồ sơ đủ bộ (AIMS E7) | CPU | — |

**Thứ tự đề xuất:** P0 → (H1, H2, H6 song song CPU) → P1 → P2 → P3 → P4 → P5 → P6; H3 / H4 / H5 khi GPU rảnh và Andy duyệt. Lý do: P0–P2 rẻ, cho **số thật đầu tiên trên LineVue** và danh sách lớp; mọi thiết kế Stage 0 tự động (H4) nên so với cách người làm ở P2.

## 7. Quyết định cần Andy
1. Licence / quyền dùng dữ liệu LineVue; toàn bộ hay chỉ `val` (hỏi khách).
2. Nhóm `old` (39 + 200): loại khỏi phép chia, dùng làm mẫu phụ, hay bỏ.
3. Đơn vị độc lập: tạm dùng "lượt kiểm tra + cụm khung (khoảng cách > 30 khung)" cho tới khi khách trả lời?
4. Duyệt hướng **Stage 0 khám phá** (máy đề xuất, người quyết) → cho viết FID mới.
5. Có thử **baseline phát hiện bất thường** (ngoài slide James) ở P1 không.
6. Thứ tự thử nghiệm §6 (hay ưu tiên khác).
7. Duyệt EXP-015 (A / C), EXP-016.
8. Gửi **CONS-024** cho GPT / Grok / Copilot (chỉ số tổng hợp, **không ảnh khách**).
9. Giao thức chấm thống nhất (FID-005: 7 lớp / 1 lớp, IoU 0,3 + 0,5, point trong box / trong mask, IoU đầu–cuối luôn kèm F1).
10. Commit (rất nhiều tệp chưa commit từ `1058764`) + push.
11. RPT-011: chọn bản giữ (xoá v0.2–v0.8?), câu kết Q1 (A theo lớp), thêm "Lessons" / hàng Auto_Label.

## 8. Hồ sơ đang mở liên quan (V0 2026-10-17)
- EXP-012 v1.3 DONE · EXP-014 v1.1 DONE · EXP-013 **chạy xong mã 0, chưa báo cáo** · EXP-015 v0.1 DRAFT.
- RPT-011 v0.9 (bảng tổng 1–6, Key finding, Design note).
- CA-015 (R4 / R5 còn), CA-016, CA-017 OPEN. CT-019 (SAM 3 nhiều điểm) để sau.
- AIMS v2.2 DRAFT (E7–E9).

## 9. Bắt đầu phiên mới — làm theo thứ tự
1. `start` (đọc PROJECT_STATUS WORKING_ON + hàng đợi).
2. Đọc **file này** (§0, §6, §7) + RPT-011 v0.9 Bảng 1–6.
3. Hỏi Andy §7 các điểm 1–3 (chặn P0).
4. Làm P0: `docs/records/datasets/LVL-DS-002_<ngày>_LINEVUE.md` theo `DS_TEMPLATE.md` (ô chưa biết ghi "chờ khách"); `configs/projects/linevue.project.yaml` (không sao chép lớp / đơn vị Hydro); phép chia bằng `lvl.split` (FID-009) → `projects/linevue/split/v1/`.
5. Song song CPU: H1, H2, H6.
6. Soạn README EXP-017 (P1) → Andy duyệt → chạy.
- Lệnh kiểm nhanh: `python -m pytest tests -q` (PowerShell, `$env:PYTHONIOENCODING='utf-8'`); `python scripts/check_docs.py --index`.

| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-17 | Bản đầu (Andy #514): khảo sát dataset LineVue (V0) + bài học hydro_sim L1–L12 + pipeline đề xuất + nhánh lỗi mảnh + phản biện + kế hoạch P0–P6 / H1–H6 + quyết định cần Andy + hướng dẫn bắt đầu phiên mới |
| v0.2 | 2026-10-17 | §2.2 thêm hình ảnh ghép 2 nhóm `old` (`figs/`, 6 tệp, `scripts/linevue_contact_sheets.py`) + nhận xét + hệ quả cho FID-011 (Andy #531 / #532) |
| v0.3 | 2026-10-17 | §2.2 sửa "4 video" (bản trước ghi nhầm 1) + 3 cặp trùng; thêm hình ảnh `good` nghi có lỗi (9 tấm + json + 1 ảnh phóng to, Andy #538) |
