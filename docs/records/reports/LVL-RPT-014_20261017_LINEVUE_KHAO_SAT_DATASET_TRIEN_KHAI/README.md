# LVL-RPT-014 — Khảo sát dataset LineVue + cách chia + kết quả liên quan + kế hoạch thử nghiệm và cải tiến
ID: LVL-RPT-014 | Version: v0.7 | Status: DRAFT | Date: 2026-10-17
Truy vết: SRS §5b D-06 / D-07 / D-08 / D-09 / D-10 · SRS-CS-002 / 003 / 004 · Andy #575 · Andy #613–#617 · [AIMS_MANUAL §13.1 E10](../../../iso/AIMS_MANUAL.md) (chỉ tiêu chuẩn) · [LVL-FID-011 v2.1](../../../features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) · [LVL-DS-002 v0.3](../../datasets/LVL-DS-002_20261017_LINEVUE.md) · [LVL-RPT-012](../LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/README.md) · [LVL-RPT-011](../LVL-RPT-011_20261014_TONG_HOP_THU_NGHIEM_HYDRO/README.md) · [LVL-CONS-024](../../consultations/LVL-CONS-024_20261017_LINEVUE_PIPELINE_REQUEST.md) · [slide 1 James](../../source/20261009_james_slides/1.jpg)
Người đọc: Andy (nội bộ). Mọi số V0 = đo trong phiên 2026-10-17 bằng `scripts/linevue_inventory.py`, `linevue_manifest.py`, `linevue_s0a_check.py`, `linevue_image_meta.py`, `linevue_split_similarity.py` (v0.6); số thử nghiệm đọc lại từ `experiments/LVL-EXP-*/results/*.json` (v0.6, V0); số thử nghiệm cũ trích từ RPT-012 §3 / RPT-011 v0.9. Word: `LVL-RPT-014_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI_v0.1.docx`.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Dataset là gì? | 2.241 ảnh khách LineVue (`data/raw/LineVue data/`): 1.250 `anomaly` / 991 `good`, chỉ **nhãn cấp ảnh**, **0 box / 0 lớp**; 13 lượt kiểm tra + 4 video cũ + 39 ảnh lỗi rời |
| Có lỗi tệp không? | 0 ảnh đọc hỏng. **53 ảnh có vấn đề** = 39 ảnh `old_defect_folder` (PNG RGBA đuôi .jpg, 35 cỡ, không lượt / khung; trong đó 3 cặp trùng) + 14 ảnh `new_inspection` nằm trong 6 bộ trùng tuyệt đối. Ảnh thừa phải bỏ: 8 (G1) + 3 (G4) = **11** |
| Đề xuất làm sạch | Bỏ **11** ảnh trùng; **chuyển** 36 ảnh PNG → JPEG RGB giữ cỡ gốc; còn **2.230** ảnh; tạo bộ sạch `data/clean/LineVue_v1/`, **không sửa** `data/raw/` |
| Vì sao không chia ngẫu nhiên 70 / 15 / 15 theo ảnh? | Ảnh là khung video (khung liền nhau gần như giống hệt → rò); chưa có gold / lớp; phải thử công cụ tìm lỗi trước; lượt khác nhau nhiều, 5 lượt không có ảnh tốt |
| Cách chia | 5 tập theo **nhóm proxy** (cụm khung): train_fit · train_dev · val (gold) · test chỉ số · **đề thi = trọn lượt `inspection_14`** |
| Gold lấy thế nào? | Stage 0 khám phá lớp trên train → Andy chốt lớp → **người gán mù** val + test chỉ số trong CVAT (không nháp máy) |
| Đã làm (v0.5) | Làm sạch + phép chia v4 **XONG**; P1 = [EXP-017](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) **XONG** (chỉ Qwen, Andy #586): point TPR 0,55–0,61 / báo nhầm 28–33 % (TPR − FPR 0,27); box gần như báo lỗi mọi ảnh |
| Chỉ số (v0.6, AIMS E10) | Cấp ảnh LineVue (Qwen trả có / không, không có điểm tin cậy) → **P / R / F1** chính: point 2B **0,67 / 0,61 / 0,64** · 4B 0,69 / 0,55 / 0,61; không tính được AUROC (§3.0). Vị trí trên Hydro: VLM box **F1 @ IoU 0,5** 0,21–0,23 (0,3 là phụ); RF-DETR train **chưa có mAP** — cần chấm lại (§6) |
| "~12 khung giống hệt" căn cứ? (v0.6) | Là **ước**: 1.209 ảnh lỗi / ~100 cụm (RPT-012). Đo lại V0: **107 nhóm lỗi, trung vị 10 ảnh / nhóm** (TB 11,2, max 47); khung kề trong nhóm dHash trung vị **2 bit** → đúng là gần giống. Phép chia v4 **đã** chia theo nhóm + đệm 30 khung (§2.3); dHash 8 × 8 quá thô để kết luận rò giữa các nhóm → đề xuất kiểm bằng đặc trưng mạnh hơn |
| Point → SAM 3? (v0.6) | Point là đầu ra **tìm lỗi** tốt nhất của Qwen (Hydro F1 0,49 vs box 0,23 @ 0,5) nhưng **mask từ point kém hơn từ box** (IoU mask TB 0,31 vs 0,47; hay ra cả sợi cáp — L3 / L5) → giữ point để tìm, **không** đưa 1 point thô vào SAM 3; thử point → box nhỏ / điểm âm trên Hydro (§3.2) |
| Làm gì tiếp | EXP-018 cải thiện Qwen (yes / no · crop cáp · prompt mô tả + mức độ) → hold → đề thi; chờ James 9 câu (nhãn theo khung / đoạn, ố màu, ống thép…) |

## 1. Hiện trạng dataset (kiểm kê từng ảnh)
### 1.1 Theo nhóm — cột đề xuất
| # | Nhóm (theo tên tệp) | Nhãn | Số ảnh | Lượt | Định dạng thật | Cỡ | Số khung | Vấn đề | **Đề xuất** |
|---|---|---|---|---|---|---|---|---|---|
| G1 | `new_inspection_NN` | anomaly | 1.211 | 13 | JPEG RGB | 1920 × 1080 | có | 14 ảnh trùng (6 bộ, khung lặp trong cùng cụm); 2 ảnh ghi `cable_deform`, còn lại `unspecified` | **Giữ**; bỏ 8 ảnh trùng thừa (giữ 1 / bộ) |
| G2 | `new_inspection_NN` | good | 791 | 8 | JPEG RGB | 1920 × 1080 | có | lượt 20 / 22 / 46 / 47 / 49 **không có** ảnh tốt | **Giữ**; ghi giới hạn; hỏi khách (câu 5) |
| G3 | `old_video_1…4` (2024-06-17) | good | 200 | 4 video | JPEG RGB | 1920 × 1080 | có | không khác ảnh mới về kỹ thuật (Andy #546 / #573) | **Giữ** như 4 lượt |
| G4 | `old_defect_folder` | anomaly | 39 | — | **PNG RGBA** (alpha toàn 255) đuôi `.jpg` | **35 cỡ**, ~1653–1797 × 927–945 (bị cắt) | **không** (tên chỉ có số thứ tự) | 3 cặp trùng → 36 ảnh khác nhau; 2 ảnh có viền đen | **Chuyển** sang JPEG RGB, **giữ cỡ gốc**; bỏ 3 ảnh trùng; **thử tìm lại lượt / khung** (so khớp hình) → khớp: đồng bộ như G1; không khớp: chỉ dùng ở train |
| | **Tổng** | 1.250 / 991 | **2.241** | | | | | 53 ảnh có vấn đề, 0 đọc hỏng | **2.230** sau làm sạch |

- Kiểm thêm (V0): 0 ảnh lệch nhãn / thư mục; 0 tên tệp không đọc được; số cuối tên tệp = số thứ tự 0…1249 / 0…990 (không mang thông tin nguồn); không có EXIF trong mọi ảnh → lượt / khung **chỉ** có từ tên tệp.
- Vì sao **không ép cỡ** G4 về 1920 × 1080: phóng to làm cáp to hơn ~16 %; đệm viền đen tạo dấu hiệu "viền đen = ảnh lỗi" → mô hình học mẹo. Đồng bộ cỡ ở bước **crop quanh dây cáp** (D-09) áp cho mọi ảnh.
- Nhãn khách: ít nhất 1 ảnh `anomaly` (`inspection_05` f670) theo Andy chỉ là **sước rất nhẹ, không ảnh hưởng chất lượng** (#539); 4 ảnh lỗi khác **rõ ràng** (#540) → nhãn `anomaly` trải từ rõ tới chấp nhận được.

### 1.2 Theo lượt (G1 + G2)
| Lượt | Ảnh lỗi | Ảnh tốt | Khung từ … tới |
|---|---|---|---|
| inspection_04 | 79 | 94 | 652 – 76.917 |
| inspection_05 | 38 | 110 | 144 – 96.534 |
| inspection_09 | 103 | 91 | 12 – 81.672 |
| **inspection_14** (đề thi) | 120 | 106 | 168 – 84.295 |
| inspection_15 | 9 | 110 | 316 – 9.737 |
| inspection_19 | 198 | 86 | 274 – 91.350 |
| inspection_20 | 252 | 0 | 3.445 – 84.861 |
| inspection_22 | 107 | 0 | 10.290 – 81.648 |
| inspection_29 | 138 | 117 | 84 – 84.890 |
| inspection_40 | 61 | 77 | 12 – 76.398 |
| inspection_46 | 11 | 0 | 9.336 – 9.396 |
| inspection_47 | 73 | 0 | 26.972 – 67.328 |
| inspection_49 | 22 | 0 | 10.948 – 27.229 |
Suy luận (V3, chờ khách — câu 5): mỗi lượt là một lần robot chạy dọc dây quay video; ảnh là khung trích ra; mã lượt nhảy cóc (04…49) → khách chọn 13 lượt.

### 1.3 Ảnh trùng tuyệt đối — giữ 1, bỏ 11
Luật giữ: số khung nhỏ nhất (G4: số thứ tự nhỏ nhất). Danh sách đầy đủ có link trong PROJECT_STATUS #574 / `projects/linevue/inventory.csv` cột `exact_duplicate_of`.
| # | Giữ | Bỏ |
|---|---|---|
| 1 | insp_04 f67394 | f67406 |
| 2 | insp_04 f67397 | f67409 |
| 3 | insp_05 f96492 | f96516 |
| 4 | insp_05 f96495 | f96507 · f96519 |
| 5 | insp_05 f96498 | f96510 |
| 6 | insp_29 f12016 | f12028 · f12040 |
| 7 | old idx532 | idx823 |
| 8 | old idx636 | idx849 |
| 9 | old idx651 | idx837 |

### 1.4 Khung chồng lấp và khung trống (Andy #602 — so với Hydro gốc) — `scripts/linevue_frame_quality.py`, V0 trên bộ sạch 2.230 ảnh
| Hiện tượng | Kết quả | Đọc |
|---|---|---|
| **Chồng lấp** (cùng lượt + cùng nhãn, 2 ảnh có số khung kề nhau) | 2.169 cặp kề; khoảng cách khung **phổ biến nhất 3** (531 cặp), rồi 6 (337), 12 (127), 9 (126); trung vị **12**; ≤ 30 khung: **62 %**; dHash kề nhau ≤ 2 bit: **47 %** (≤ 0 bit: 13,5 %) | **CÓ, giống Hydro**: một chỗ trên cáp xuất hiện ở nhiều khung gần như giống nhau (ước ~12 khung / lỗi — RPT-012). Bước nhảy 3 khung gợi ý khách trích **1 / 3 khung** video (V3) |
| **Khung trống / tối / cháy sáng** | độ sáng TB thấp nhất 51,6 (p1 64,0; trung vị 105,7); độ tương phản thấp nhất std 30,3; 0 ảnh rất tối (< 30), 0 ảnh cháy (> 225), 0 ảnh tương phản rất thấp (< 15) | **KHÔNG thấy khung trống**: cả 48 ảnh cực trị (hình dưới) đều có cáp + thanh kẹp rõ |
| **Khung mờ** | độ nét (phương sai Laplacian) thấp nhất 330,6 (p1 437,2; trung vị 872,9); 23 / 24 ảnh mờ nhất thuộc **`inspection_22`** (ảnh lỗi) | lượt 22 hơi mờ đều — vẫn nhìn rõ sợi cáp; ghi giới hạn khi chấm theo lượt |
- Ảnh ghép kiểm bằng mắt (mỗi ô ghi nhãn, lượt, số khung, chỉ số):

![Hình 2 — 24 ảnh mờ nhất (độ nét thấp nhất), 23 / 24 thuộc lượt 22](figs/linevue_blurriest_24.jpg)

![Hình 3 — 24 ảnh độ lệch chuẩn thấp nhất: thực ra nền đất sáng đều, ảnh rõ (Andy #604); cả 24 thuộc lượt 14](figs/linevue_lowcontrast_24.jpg)

- **Andy review bằng mắt (#603)** trên 24 ảnh mờ nhất — vòng đỏ = lỗi:

![Hình 4 — Andy khoanh đỏ lỗi trên 24 ảnh mờ nhất (#603)](figs/andy_markup_blurriest_24_defects.png)

| | Số ô | Ảnh (lượt · khung) |
|---|---|---|
| Ảnh `anomaly`, **Andy thấy lỗi** | 11 | insp_22 f58820 · f58817 · f54858 · f54813 · f54837 · f54876 · f58814 · f54852 · f58781 · f54834 · f54873 |
| Ảnh `anomaly`, **Andy không khoanh** | 12 | insp_22 f58826 · f54798 · f58838 · f58778 · f58766 · f58832 · f54885 · f54882 · f58784 · f58787 · f58793 · f72662 |
| Ảnh **`good`**, **Andy thấy lỗi** | 1 | **insp_14 f822** (lượt **đề thi**) — vòng đỏ ở đầu trên sợi cáp |
- **Giả thuyết (V3, cần khách xác nhận):** trong **cùng một cụm khung** (vd f548xx, f588xx của lượt 22) có khung Andy thấy lỗi, có khung không → có thể khách gắn `anomaly` cho **cả đoạn khung** khi robot đi qua chỗ lỗi, trong khi lỗi chỉ lộ rõ ở **một số khung** (góc nhìn / độ mờ). Hệ quả: nhãn cấp ảnh **nhiễu ở mức khung** → chấm theo **nhóm** đáng tin hơn theo ảnh (EXP-017 đã báo cả hai).
- **Ảnh `good` có lỗi theo mắt Andy** (f822, cùng ảnh `good` f7589 / f8796 có vết nhẹ — EXP-017 #597) → nhãn `good` cũng không sạch; f822 nằm trong **đề thi** → ghi giới hạn, không đổi nhãn khách (FID-011).
- **Andy review 24 ảnh "tương phản thấp" (#604)**:

![Hình 5 — Andy khoanh đỏ ố màu kim loại (#604); tô xanh f81744 = ống thép, không phải cáp (#605)](figs/andy_markup_lowcontrast_24_discoloration.png)

  **Sửa cách gọi:** đây **không** phải ảnh kém — ảnh **rõ và sáng hơn**, độ lệch chuẩn thấp vì **nền đất sáng đều** (Andy đúng; tên "nghi khung trống" trên ảnh ghép là sai). Cả 24 ảnh thuộc **`inspection_14` (lượt đề thi)**.

| | Số ô | Ảnh (insp_14 · khung) |
|---|---|---|
| Ảnh `anomaly`, Andy thấy lỗi | 3 | f84292 · f84295 · f84280 |
| Ảnh `anomaly`, Andy không khoanh | 3 | f84268 · f84286 · f84262 |
| Ảnh **`good`**, **Andy thấy lỗi** | **17** | f1056 · f822 · f936 · f1038 · f1134 · f2652 · f81744 · f81606 · f2592 · f2748 · f2610 · f81462 · f81522 · f2754 · f2796 · f81246 · f2772 |
| Ảnh `good`, Andy không khoanh | 1 | f762 |
- **Loại lỗi Andy thấy: "metal bị ố" (ố màu kim loại)** — không phải nứt hay rỗ bề mặt; **khó nhận dạng hơn**. Vòng đỏ phần lớn ở **đầu trên sợi cáp** (dải sẫm màu).
- **Hệ quả lớn:** khách gắn **`good`** cho **17 / 18** ảnh tốt có ố màu theo mắt Andy → hoặc (a) **khách không tính ố màu là lỗi**, hoặc (b) nhãn `good` sót lỗi. Nếu (a): mô hình "thấy" ố màu sẽ bị tính **báo nhầm** theo nhãn khách. Cần hỏi James: **ố màu kim loại có phải lỗi không?**
- **f81744 (ảnh `good`): vật dọc giữa ảnh là ỐNG THÉP, không phải dây cáp** (Andy #605 "ống màu xanh không phải là cable mà là ống steel"). Theo D-09 (chỉ kiểm tra dây cáp) ảnh này **nằm ngoài phạm vi** → đề xuất gắn cờ `no_cable` (không bỏ khỏi dữ liệu, không đổi nhãn khách); cần tìm các ảnh tương tự (robot đi qua ống thép / phụ kiện) trước khi chấm vị trí.
- **Hệ quả:** chồng lấp đã được xử lý bằng chia theo **nhóm khung** (§2) và chấm theo nhóm (EXP-017); không cần bỏ khung trống. Chi tiết từng ảnh: `projects/linevue/frame_quality.csv` (ngoài git).

## 2. Cách chia dataset — theo tính chất dataset và pipeline hiện nay
### 2.1 Vì sao không chia theo cách thông thường (ngẫu nhiên theo ảnh, 70 / 15 / 15)
| Tính chất dataset | Hậu quả nếu chia ngẫu nhiên theo ảnh | Cách xử lý |
|---|---|---|
| Ảnh là **khung video**; mỗi nhóm ảnh lỗi trung vị **10 ảnh** (TB 11,2), khung kề trong nhóm dHash trung vị 2 bit — gần như giống nhau (V0 §2.3; bản cũ ghi "~12 khung / lỗi" là ước từ RPT-012) | khung A ở train, khung A+1 ở test → điểm cao giả (Hydro: số 0,80 cũ lạc quan vì đúng lỗi này — L10) | chia theo **nhóm proxy** (khung cách ≤ 30 + gộp ảnh dHash trùng 0 bit); đệm 30 khung giữa các tập |
| Chỉ có nhãn **cấp ảnh**, **chưa có box / lớp / gold** | không có đáp án vị trí để chấm; không phân tầng theo lớp được | thử công cụ ở **cấp ảnh** trước (P1); khám phá lớp (P2) rồi **người gán gold** (P3) |
| Chưa biết công cụ nào tìm lỗi tốt (Qwen hay phát hiện bất thường) | chọn sai công cụ → gold / nhãn train lệch theo công cụ | P1 so công cụ trên `train_dev` bằng nhãn có sẵn, không đụng gold |
| **13 lượt** khác nhau (nền, ánh sáng); **5 lượt không có ảnh tốt** | trộn lượt → không biết hệ thống có chạy được trên lượt mới không | giữ **trọn 1 lượt làm đề thi** (`inspection_14`: 8 nhóm lỗi, 0 cặp gần trùng với lượt khác) |
| Nhãn `good` là **âm tính duy nhất** có sẵn | gold chỉ có ảnh lỗi → không đo được báo nhầm trên cáp bình thường (chi phí chính: EXP-005 xoá nháp trên khung sạch 35 / 23) | ~15 % nhóm ảnh tốt vào bể val + test chỉ số (Andy #566) |
| ~100 nhóm lỗi tổng | chia nhỏ → mỗi lớp vài lỗi | luật lớp ít nhóm (FID-011 §4a); báo KTC; xin thêm dữ liệu (câu 6) |

### 2.2 Năm tập — phép chia **v4** trên bộ sạch 2.230 ảnh (đã ghi sổ, `check_leaks` 0; v3 giữ làm hồ sơ)
![Hình 1 — phép chia v4 (bộ sạch 2.230 ảnh): ảnh lỗi (xanh) / ảnh tốt (cam) theo vai trò; nhãn bên phải = số ảnh (số nhóm proxy)](figs/fig1_split_v4.png)

| Tập | Ảnh lỗi (nhóm proxy) | Ảnh tốt (nhóm) | Dùng để | Ai được chạm |
|---|---|---|---|---|
| Train – học `train_fit` | 697 (84) | 586 (405) | AD học ảnh tốt; khám phá lớp; nhãn Stage 1; train Stage 2 | mọi bước |
| Train – dev `train_dev` | 157 (20) | 139 (107) | so công cụ (EXP-017), chọn ngưỡng / prompt / số cụm | mọi bước, không train |
| Bể hold → val + test chỉ số | 265 (22) | 159 (101) | chấm lại công cụ đã chọn (theo nhãn khách — FID-011 v3.1) | ghi sổ mở tập |
| Đề thi = trọn `inspection_14` | 120 (8) | 106 (75) | thi toàn hệ thống trên 1 lượt | mở một lần |
| loại (đệm khung) | — | 1 | | |
- 36 ảnh `old_defect_folder` (không lượt / khung) chỉ ở train. Nhóm proxy **chưa phải** lỗi vật lý đã xác minh — không ghi "N lỗi độc lập".
- FID-011 v3.1 (zero-shot, không chuyên gia): **chấm cấp ảnh theo nhãn khách**; gold người gán (tầng 3 §2.4) **hoãn**.
- Hồ sơ: bản v3 (trước làm sạch) [fig1_split_v3.png](figs/fig1_split_v3.png).

### 2.3 Kiểm lại nhận định "~12 khung gần như giống hệt" và rò giữa các tập (Andy #615 — V0, `scripts/linevue_split_similarity.py` trên `projects/linevue/split/v4/manifest.json`)
**Căn cứ cũ:** RPT-012 §2 lấy 1.209 ảnh lỗi chia ~100 cụm (khoảng cách khung > 30 → cụm mới) → "~12 khung / lỗi". Đó là **số ảnh trung bình / cụm, ước**, chưa đo độ giống, chưa xác nhận với khách (OPN-08).
| Kiểm | Kết quả (V0) | Đọc |
|---|---|---|
| Cỡ nhóm ảnh lỗi | **107 nhóm**; trung vị **10 ảnh** / nhóm, TB 11,2, max 47; từ khung đầu tới cuối nhóm trung vị 57 khung (max 258) | gần đúng với "~12"; nhóm lớn nhất 47 ảnh |
| Cỡ nhóm ảnh tốt | 743 nhóm; trung vị **1 ảnh** / nhóm (TB 1,3, max 7) | ảnh tốt rải thưa — ít rủi ro rò khung kề |
| Độ giống khung kề **trong** nhóm | dHash trung vị **2 bit**; ≤ 2 bit: 66 %; ≤ 10 bit: 98 % | **đúng: gần như giống hệt** → bắt buộc chia theo nhóm |
| Phép chia v4 có theo nhóm không? | **Có**: cả nhóm vào một tập (`group_id`); nhóm có ảnh trùng 0 bit gộp thành 1 đơn vị (`physical_unit_id`); khung kề khác tập trong cùng lượt: 359 cặp, gần nhất **16 khung — là ảnh bị loại làm đệm** (`excluded:temporal_buffer`); ngoài nó **0 cặp ≤ 30 khung** | **đã chia theo nhận định này** từ phép chia v1 (FID-011) — không cần chia lại vì lý do khung kề |
| Cặp ảnh gần giống nằm ở **hai tập khác nhau** | dHash 0 bit: **0**; ≤ 2 bit: 550 cặp (đều cùng lượt); ≤ 4 bit: 2.493 cùng lượt + 26 khác lượt | **chưa kết luận được rò**: dHash 8 × 8 quá thô với ảnh cáp — vd ảnh lỗi f11120 (train_fit) và ảnh **tốt** f8796 (train_dev), cách nhau 2.324 khung, chỉ lệch 1 bit → dHash bắt "cùng kiểu cảnh", không bắt "cùng chỗ trên cáp" |
- **Kết luận:** nhận định đúng về hướng (khung kề trong nhóm gần như giống hệt); phép chia v4 đã xử lý phần **khung kề**. Phần **cùng chỗ trên cáp nhưng số khung xa** (robot đi lại / quay lại) **chưa kiểm được** bằng dHash.
- **Đề xuất (chờ Andy):** kiểm cặp khác tập bằng đặc trưng mạnh hơn (DINOv2 / CLIP embedding trên vùng cáp, hoặc SSIM trên ảnh crop cáp) cho 550 cặp ≤ 2 bit + mẫu ngẫu nhiên; người xem 20 cặp gần nhất. Chỉ chia lại (v5) nếu thấy cùng chỗ cáp ở hai tập.

### 2.4 Tìm gold thế nào (khi chưa có chuyên gia)
| Tầng | Nhãn | Đo được | Khi nào |
|---|---|---|---|
| 1 · Cấp ảnh | có sẵn (`anomaly` / `good`) | công cụ nhận ra ảnh lỗi / ảnh tốt (P / R / F1, báo nhầm) | ngay (P1) |
| 2 · Vị trí trên Hydro | gold chuyên gia Hydro (289 khung, 494 lỗi) | công cụ chỉ đúng chỗ lỗi không | ngay (P1, bàn thử — không quyết cho LineVue) |
| 3 · Gold LineVue | **người gán mù** val + test chỉ số: box + point + lớp + mức độ; ảnh tốt bấm "sạch" | "good enough?" theo lớp, từng chỉ số | sau P2 (cần danh sách lớp) |
Vì sao **không** lấy nháp máy đã duyệt làm gold: chấm vòng tròn; Stage 0 sót ~62 % lỗi (L2) → gold thiếu đúng lỗi khó; sửa nháp ~6–7 thao tác / khung vs ~1 gán mới (EXP-005); slide ô 2 "People label". Nháp Stage 0 đã duyệt → **nhãn train** (Stage 1). P1h đo con số này trên Hydro.

## 3. Kết quả theo chỉ tiêu chuẩn (AIMS §13.1 E10) + thử nghiệm trước liên quan
### 3.0 Bảng so theo E10 (v0.6 — Andy #614 / #616; số đọc lại từ `results/*.json`, V0 trừ khi ghi khác)
**LineVue cấp ảnh** (`train_dev` 296 ảnh: 157 lỗi / 139 tốt; lớp dương = `anomaly`; nhãn khách; [EXP-017](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) `results/summary_train_dev.json`). Loại đầu ra E10: **cấp ảnh, chỉ có / không** → chính P / R / F1; AUROC **không tính được** (Qwen không trả điểm tin cậy).
| Model · dạng | TP / FN / FP / TN | **P / R / F1** (chính) | TPR / FPR · Youden J | KTC 95 % F1 (bootstrap nhóm) |
|---|---|---|---|---|
| Qwen 2B · point | 95 / 62 / 46 / 93 | **0,67 / 0,61 / 0,64** | 0,61 / 0,33 · **0,27** | 0,51–0,72 |
| Qwen 4B · point | 86 / 71 / 39 / 100 | **0,69 / 0,55 / 0,61** | 0,55 / 0,28 · **0,27** | 0,49–0,70 |
| Qwen 2B · box | 155 / 2 / 137 / 2 | 0,53 / 0,99 / 0,69 | 0,99 / 0,99 · 0,00 | 0,50–0,80 |
| Qwen 4B · box | 142 / 15 / 102 / 37 | 0,58 / 0,90 / 0,71 | 0,90 / 0,73 · 0,17 | 0,54–0,80 |
| Mốc "đoán mọi ảnh có lỗi" | 157 / 0 / 139 / 0 | 0,53 / 1,00 / 0,69 | 1,00 / 1,00 · 0,00 | — |
**Prompt đã dùng (nguyên văn, `config.yaml` EXP-017 = EXP-014; Claude đặt — khách LineVue chưa đưa mô tả lỗi nào):**
- point: *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."*
- box: *"Locate every defect on the cable in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "defect"}]. If there is none, output []."*
- **Giới hạn:** prompt chung, không mô tả loại lỗi; khuôn đầu ra **ép nhãn = "defect"** → Qwen **không được đặt tên lỗi** → bước "Qwen nhận dạng + đề xuất tên lỗi, thống kê tên → người duyệt" (Andy #512) **chưa được thử** ở EXP-014 / 017.

Đọc: F1 box ≥ mốc đoán mò chỉ vì báo lỗi gần mọi ảnh (Youden ≈ 0) → với tập cân bằng phải đọc **P / R cùng TPR / FPR**, không đọc F1 một mình.

**Hydro vị trí** (gold hydro_sim v1, 289 khung, 494 lỗi; khác dữ liệu với LineVue — chỉ là bàn thử, FID-011 v3.1). Prompt Qwen EXP-014: **cùng 2 câu trên**; RF-DETR / Mask2Former không dùng prompt (model train trên nhãn người).
| Model (EXP) | Loại đầu ra E10 | **Chỉ số chính E10** | Phụ (thang cũ IoU 0,3) | Ghi chú |
|---|---|---|---|---|
| Qwen 2B zero-shot không lớp · box ([EXP-014](../../../../experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/README.md)) | box không điểm | **F1 @ IoU 0,5 = 0,23** | F1 0,33 (P 0,41 / R 0,27) | @0,7: 0,16 |
| Qwen 4B zero-shot không lớp · box (EXP-014) | box không điểm | **F1 @ IoU 0,5 = 0,21** | F1 0,28 (P 0,36 / R 0,22) | @0,7: 0,17 |
| Qwen 2B zero-shot không lớp · point (EXP-014) | điểm | **P / R / F1 point-in-box = 0,66 / 0,38 / 0,49** (KTC 0,38–0,58) | — | chuẩn nội bộ LVL |
| Qwen 4B zero-shot không lớp · point (EXP-014) | điểm | **0,60 / 0,38 / 0,46** (KTC 0,35–0,56) | — | |
| RF-DETR Small 7 lớp, train trên nhãn người TRAIN v3 ([EXP-010](../../../../experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/README.md), 3 seed) | box **có điểm** | **mAP@[.5:.95] / AP50: CHƯA ĐO** | F1 có lớp 0,64–0,65 · không lớp 0,70 (P 0,80–0,88 / R 0,59–0,62) · point 0,59–0,60 | `drafts_gold_s*.jsonl` có `box_score` nhưng đã lọc theo ngưỡng → cần suy luận lại ngưỡng thấp để tính mAP đúng (§6) |
| RF-DETR Auto_Label `exp081_m2` trên 44 khung sạch ([EXP-009](../../../../experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/README.md)) | box có điểm | **CHƯA ĐO** | box F1 0,64 (P 0,72 / R 0,58) · point 0,56 | 7 lỗi vật lý → chỉ mô tả |
| YOLO 7 lớp (Auto_Label) | box có điểm | **không có số LVL** | 75,1 (V1, thang Auto_Label, CLM-271) | thang cũ có rò khung (L10) → **không so được** |
| Grounding DINO tiny + SAM 2 (dự án CAL) | box có điểm | **không có số LVL** | P 9,4 % / R 8,6 % trên 26 ảnh (V2, [RPT-002](../LVL-RPT-002_20261011_KHAO_SAT_QWEN/README.md)) | khác dữ liệu, khác thang → chỉ tham khảo |
| SAM 3 mask từ prompt (RPT-011 L3, EXP-011 / 003) | mask từ prompt | **mIoU: box → 0,47 · point → 0,31** | — | Dice chưa tính |
| Mask2Former train (EXP-010) | mask có điểm | **mask AP: CHƯA ĐO** | mask F1 0,16–0,45 | |
**Đạt mức nào (V0 trên cùng gold Hydro, chỉ số đang có):** Qwen zero-shot **point** F1 0,49 ≈ **70 %** của RF-DETR đã train (không lớp 0,70) và ≈ 80 % point của RF-DETR (0,60); Qwen **box** ở IoU 0,5 chỉ 0,21–0,23 — vẽ khung kém xa model train. Precision là khoảng cách lớn nhất: RF-DETR 0,80–0,88 vs Qwen point 0,60–0,66. YOLO / Grounding DINO **chưa đo trên gold LVL** → chưa xếp hạng được. Trên LineVue chưa có gold vị trí → chỉ so được cấp ảnh.

### 3.1 Bài học từ hydro_sim (trích RPT-012 §3 — chi tiết RPT-011 v0.9)
Gold hydro_sim v1: 289 khung, 494 lỗi; khớp box IoU ≥ 0,3 (**thang cũ = số phụ theo E10**, số chính ở §3.0); point trong box gold.
| # | Bài học | Số (V0) | Liên quan tới báo cáo này |
|---|---|---|---|
| L1 | Qwen hỏi **theo lớp** gần như vô dụng | F1 0,07–0,13; precision 0,04–0,08 | LineVue chưa có lớp → hỏi **không lớp** (P1) |
| L2 | Qwen **không lớp, point** tốt nhất | 2B: P 0,66 / R 0,38 / F1 0,49 (KTC 0,38–0,58); box 0,41 / 0,27 / 0,33 | sót ~62 % → cần thử phát hiện bất thường (P1); không làm gold từ nháp |
| L3 | SAM 3 nhận **box** tốt hơn point | IoU mask TB 0,47 vs 0,31 | luật chọn mask (H2) |
| L4 | SAM 3 không sửa được lỗi tìm của Qwen | mask F1 0,02–0,04 | ablation Qwen → box → SAM 3 (FID-011 P4) |
| L5 | Point → SAM 3 hay ra mask cả sợi cáp | luật "score cao nhất" chọn 548.007 px | crop / mask cáp phải kiểm bằng mắt |
| L6 | Model **train trên nhãn người** vượt xa zero-shot | RF-DETR box F1 0,64–0,65 (7 lớp), 0,70 (1 lớp) — mức trần | Stage 2 đáng làm khi có nhãn người |
| L7 | Mask là điểm yếu kể cả sau train | Mask2Former mask F1 0,16–0,45 | không cam kết mask mọi lớp |
| L8 | Lỗi mảnh / sợi thất bại | long scratch mask 0; bent box 0–0,07 | ghi mức độ + lớp mảnh → box + point + OBB |
| L9 | Bao nhiêu nhãn đủ | 5 lỗi / lớp 0,54–0,64; 10 lỗi / lớp 0,60–0,63 (train-val, EXP-013 thô) | ~20 nhóm / tập ở LineVue → chỉ vài lớp đạt ngưỡng |
| L10 | Rò khung liền làm số lạc quan | Auto_Label 0,80 cũ vs 0,58–0,67 tái lập | lý do chia theo nhóm + đề thi theo lượt (§2.1) |
| L11 | Mask hỏng → box / point / OBB hỏng theo | box từ mask 0,05–0,06 < box Qwen 0,07–0,09 | lưu nguồn gốc hình học + dự phòng |
| — | EXP-005: nháp Stage 1 trên 20 khung | ACCEPT 0; DELETE 133 / 106; khung sạch 35 / 23 | báo nhầm là chi phí chính → cần ảnh tốt trong gold |

### 3.2 Point → SAM 3 cho thử nghiệm tiếp? (Andy #617)
| Bằng chứng | Số | Mức |
|---|---|---|
| Point là đầu ra **tìm lỗi** tốt nhất của Qwen zero-shot | Hydro: point F1 0,46–0,49 vs box F1 @ 0,5 0,21–0,23 (§3.0); LineVue: point Youden 0,27 vs box 0,00–0,17 | V0 |
| SAM 3 nhận **point** cho mask kém hơn nhận **box** | mIoU 0,31 vs 0,47 (L3) | V1 (RPT-011) |
| Point → SAM 3 hay ra mask **cả sợi cáp** | luật "score cao nhất" chọn mask 548.007 px (L5) | V1 |
| SAM 3 **không giữ sai vị trí** của point, chỉ làm hỏng **hình** | điểm gốc Qwen trong box gold ≈ điểm suy từ mask (EXP-011 §4) | V1 |
| LineVue **chưa có gold vị trí / mask** | — | V0 |
**Đề xuất:** **giữ point để tìm lỗi** (Stage 0), **không** đưa một point thô vào SAM 3 làm nháp mask. Thử nghiệm tiếp đo trên **Hydro** (có gold mask; chỉ số E10 "mask từ prompt": **mIoU + Dice**, tỉ lệ vật IoU ≥ 0,5), 3 nhánh cùng điểm Qwen đã lưu (EXP-014, không gọi lại Qwen): (a) point thô (mốc) · (b) **point → box nhỏ quanh điểm** (cỡ cố định / theo bề rộng cáp) → SAM 3 nhận box · (c) point dương + **điểm âm** dọc trục cáp, kèm luật chọn mask nhỏ nhất chứa điểm (H2). Nhánh thắng mới mang sang LineVue khi có gold. Chưa có README — chờ Andy "ok".

## 4. Đề xuất thử nghiệm (theo FID-011 v2.1)
| Pha | Việc | Chạy trên | Trạng thái |
|---|---|---|---|
| **P0'** | **Làm sạch:** `data/clean/LineVue_v1/` (bỏ 11 trùng, chuyển 36 PNG → JPEG, ánh xạ gốc ↔ sạch + sha256) · thử tìm lại lượt / khung cho 36 ảnh G4 · thẻ dữ liệu · **phép chia v4** | CPU | **XONG** (2.230 ảnh; G4 chỉ train, Andy #546 / FID-011 v2.2) |
| P1 · EXP-017 | Tìm lỗi không lớp: **chỉ Qwen 2B / 4B** point + box (Andy #586 — bỏ GPT, AD tạm dừng); chấm cấp ảnh (`train_dev`) | GPU | **XONG** — EXP-017 v1.7 |
| EXP-018 (đề xuất) | Cải thiện Qwen: A hỏi yes / no · B crop quanh cáp · C1 / C2 prompt mô tả loại lỗi (+ mức độ) | GPU ~40–60 phút | chờ Andy "ok" |
| P1h · EXP-019 | Hydro giấu lớp: Stage 0 như khách mới → so 7 lớp chuyên gia; đo "gold từ Stage 0" sót bao nhiêu | CPU (tái dùng EXP-014) | cần README APPROVED |
| P2 · EXP-018 | Khám phá lớp trên `train_fit`: gom cụm → Qwen gợi tên → Andy chốt lớp / prompt / ảnh mẫu / mức độ | GPU nhẹ + người | sau P1 |
| P3 | Gold: người gán mù val + test chỉ số | người ~2–4 h / tập | sau P2 |
| P4 | "Good enough?" theo lớp trên val | GPU | sau P3 |
| P5 | Test chỉ số từng khâu (khâu đã khoá) | — | sau P4 |
| P6 | Đề thi toàn hệ thống trên `inspection_14` | GPU | cuối Phase |

## 5. Phương án Stage 0 + nghiên cứu cải tiến
### 5.1 Phương án A và Phương án B — khác nhau ở chỗ **ai là bên tìm ra lỗi** (v0.7, Andy tin #619 / #625 / #629)
**Bài toán:** khách mới chỉ đưa ảnh có nhãn `anomaly` / `good` (2.230 ảnh, 107 nhóm lỗi / 743 nhóm tốt) + một câu prompt mô tả lỗi; không lớp, không vị trí, không chuyên gia. Cần ra nháp box / mask / **tên lỗi** để người duyệt (slide James: cold start → Stage 1).
**Nhận định:** nhãn `anomaly` / `good` là tín hiệu mạnh nhất đang có — mạnh hơn prompt. Qwen chỉ dùng prompt gần như đoán mò (EXP-017: Youden 0,27, V0); bỏ 991 ảnh `good` không học là phí dữ liệu.

| | EXP-017 (số ở §3.0) | **Phương án A** — EXP-018 (đang chạy) | **Phương án B** — đề xuất |
|---|---|---|---|
| **Ai tìm lỗi** | Qwen, trên cả ảnh | **Qwen**, trên cả ảnh | **Model bất thường** (PatchCore / EfficientAD học từ ảnh `good`) hoặc **probe DINOv2** học nhãn `anomaly` / `good` |
| **Qwen làm gì** | tìm + chấm điểm (nhãn ép "defect") | tìm + chấm điểm **+ tự đặt tên** | **chỉ đặt tên** (+ có thể xác nhận) vùng đã khoanh |
| **Qwen nhìn gì** | ảnh 1920 × 1080 thu nhỏ ~1344 × 736 | như EXP-017 | **vùng crop nhỏ** quanh chỗ nghi lỗi, độ phân giải gốc |
| **Prompt** | chung (Claude đặt) | kiểu khách (#512) + mẫu mở | kiểu khách, chỉ hỏi "đây là lỗi gì" |
| **Dùng nhãn `good` / `anomaly`** | chỉ để chấm | chỉ để chấm | **để học** (991 tốt + 1.250 lỗi) |
| **Vị trí cho SAM 3** | point Qwen | point Qwen | **box từ vùng nóng heatmap** (SAM 3 nhận box tốt hơn point: mIoU 0,47 vs 0,31, V1) |
| **Chỉ số cấp ảnh (E10)** | P / R / F1 (không có điểm) | P / R / F1 (không có điểm) | **AUROC** + AP + P / R / F1 tại ngưỡng (có điểm liên tục) |
| **Điểm yếu** | gần đoán mò | tên gắn cả vào điểm sai nếu việc tìm không tốt hơn (EXP-017 báo nhầm 33 % ảnh tốt) | có thể học "lượt / cảnh" thay vì "lỗi"; lỗi rất nhẹ có thể không lên heatmap |

**Vì sao B có thể tốt hơn (V3, cần đo):** Qwen 2B / 4B yếu ở **tìm chỗ** lỗi nhỏ trên ảnh lớn bị thu nhỏ, dễ hơn ở **mô tả** một vùng nhỏ đã cắt; model bất thường học thẳng "cáp bình thường" của **chính khách này**, cho điểm liên tục + heatmap vị trí mà không cần prompt hay box gold. **Vì sao vẫn chạy A trước:** rẻ nhất, thử đúng quy trình Andy mô tả (#512); nếu prompt kiểu khách làm Qwen tìm tốt lên rõ thì B có thể không cần.

**Phương án B — các bước**
| Bước | Làm gì | Vì sao | Đo (E10) |
|---|---|---|---|
| **S0** Tách cáp (crop / thay nền) | cắt vùng dây cáp trước mọi bước (SAM 3 chữ "cable" hoặc Qwen box "the cable"); kiểm bằng mắt 20 ảnh | bỏ nền (đất / cỏ / xe); khách chỉ quan tâm cáp (D-09); đồng bộ cỡ ảnh G4 | tỉ lệ crop đúng cáp (mắt) |
| **S1-kNN** Học "bình thường" (tìm lỗi) | PatchCore / EfficientAD (anomalib, `.venv-ad` đã cài) học ảnh `good` của `train_fit` | chuẩn công nghiệp khi chỉ có ảnh tốt (MVTec AD) | **AUROC cấp ảnh** + AP + P / R / F1 tại ngưỡng chọn trên `train_dev` |
| **S1-probe** Dùng cả nhãn lỗi (tìm lỗi) | probe tuyến tính trên đặc trưng DINOv2 theo từng vùng ảnh, học `anomaly` / `good` (`train_fit`) | tận dụng 1.250 ảnh lỗi; nhẹ, vừa GPU 6 GB | AUROC cấp ảnh — so B2 |
| **S3** Heatmap → box → SAM 3 (mask) | vùng nóng nhất → box → SAM 3 nhận box → mask | box > point cho SAM 3 | ảnh ghép Andy xem; cờ "mask cả sợi cáp" / mask rỗng; Hydro: mIoU + Dice nếu cần số |
| **S2** Qwen đặt tên | đưa vùng crop cho Qwen + prompt khách: "What defect is this? Name it in 1–3 words" → gom tên gần nghĩa → tần suất → **danh sách lớp đề xuất** + ảnh mẫu | đúng ý Stage 0 của Andy (#512); Qwen làm việc mô tả tốt hơn việc tìm | bảng tên (ảnh lỗi vs ảnh tốt); Andy duyệt |
| **S4** Người duyệt | xếp hạng nháp theo điểm → CVAT | thành nhãn Stage 1 → Stage 2 | phút sửa / ảnh |

**Rủi ro phải kiểm trước:** (1) **học "lượt" thay vì "lỗi"** — 5 lượt (20 / 22 / 46 / 47 / 49) chỉ có ảnh lỗi → model có thể học "cảnh lượt 20 = lỗi"; kiểm: chấm riêng các lượt có cả hai nhãn + tách cáp (S0); (2) **nhãn khách nhiễu** (ố màu trên `good`, nhãn theo đoạn khung — §1.4) → chấm cả theo nhóm khung; (3) **lỗi rất nhẹ** không lên heatmap → recall theo mức độ khi có.
**Thứ tự (rẻ trước, V3 thời gian):** S0 + S1-kNN trên `train_dev` (~1 giờ GPU) → S1-probe so với S1-kNN (licence + trọng số DINOv2 **chưa kiểm**) → cách thắng → S3 → S2 → S4. Mốc so: Phương án A (EXP-018) và EXP-017. Cần README EXP riêng, Andy "ok" trước khi chạy.

### 5.2 Nghiên cứu cải tiến hiệu suất (đề xuất — V3, cần đo)
| # | Hướng | Kỳ vọng | Đo bằng | Khi nào |
|---|---|---|---|---|
| C1 | **Crop quanh dây cáp** trước mọi mô hình (D-09) | giảm báo nhầm do nền (cỏ / đất / xe); đồng bộ ảnh G4 | P1 nhánh crop vs ảnh gốc | P1 |
| C2 | **Cắt ô độ phân giải gốc** thay vì thu nhỏ 1920 × 1080 | lỗi nhỏ / sước nhẹ không mất khi thu nhỏ (6 GB VRAM) | recall theo mức độ | P1 / P2 |
| C3 | **Kết hợp** phát hiện bất thường + Qwen (AD khoanh vùng → Qwen xác nhận / gợi tên) | tăng recall so Qwen 0,38 | recall theo nhóm | sau P1 |
| C4 | **Bỏ phiếu theo nhiều khung** của cùng một nhóm (video) | một lỗi xuất hiện ~12 khung → ổn định hơn 1 khung | P / R theo nhóm | P1 / P4 |
| C5 | Ngưỡng **theo lượt** / chuẩn hoá ánh sáng | lượt khác nền, ánh sáng | báo nhầm theo lượt | P1 |
| C6 | **Luật chọn mask** SAM 3 (score cao nhất / nhỏ nhất chứa point / xếp hạng nhiều tín hiệu) + cờ mask xấu | tránh mask cả sợi cáp (L5) | IoU mask trên Hydro | H2 (CPU) |
| C7 | **Qwen 4B / GPT** trên mẫu LineVue (QĐ 36 cho phép gửi ảnh; SRS-P1-001 GPT ~50 ảnh) | so mức trần zero-shot | P / R cấp ảnh + vị trí | sau P1 |
| C8 | **Stage 2 sớm** khi đủ ~5–10 nhóm / lớp (L9) | model riêng vượt zero-shot (L6) | box F1 trên val | sau P3 |
| C9 | **Thêm dữ liệu**: phần train ngoài các tệp `val_` (câu 6), khung lân cận của cùng lỗi | nhiều lỗi độc lập hơn → KTC hẹp, nhiều lớp đạt ≥ 5 nhóm | số nhóm / lớp | khi khách trả lời |
| C10 | Đo **phút sửa** trong CVAT (pilot 20–40 ảnh) | quyết "good enough" theo công thật | phút / lỗi | sau P3 |
| — | Tách nền / nền tổng hợp (FID-011 §10 T1 / T2) | chỉ nếu C1 chưa đủ | ablation | sau P1 |

## 6. Việc cần Andy quyết
1. ~~Duyệt P0' + phép chia v4~~ — XONG. ~~Ảnh G4~~ — chỉ train. ~~README EXP-017~~ — XONG.
2. "ok" **EXP-018** (cải thiện Qwen).
3. Gửi email James ([LVL-RPT-013 v0.2](../LVL-RPT-013_20261017_EMAIL_JAMES_LINEVUE_SPLIT/README.md): phép chia v4 + **9 câu**, 6 hình đính kèm).
4. (v0.6) "ok" **chấm lại theo E10** (EXP mới, đọc dự đoán đã lưu — không train lại): RF-DETR EXP-009 / 010 **mAP@[.5:.95] + AP50 + AP75** (suy luận lại ngưỡng thấp ~0,001 từ checkpoint đã có, GPU vài phút / seed) + **mask AP** Mask2Former + **Dice** SAM 3; Qwen box P / R @ IoU 0,5.
5. (v0.6) "ok" kiểm rò bằng đặc trưng mạnh hơn dHash (§2.3) — CPU / GPU nhẹ.
6. (v0.6) "ok" thử nghiệm **point → SAM 3** 3 nhánh trên Hydro (§3.2).
7. (v0.7) "ok" viết README EXP cho **Phương án B** bước S0 + S1 (§5.1) — sau khi có số Phương án A (EXP-018).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.7 | 2026-10-17 | Andy tin #629: **§5.1 Phương án A (Qwen tìm + đặt tên, EXP-018) vs Phương án B (model bất thường / probe tìm → Qwen đặt tên)** — bảng so 3 cột, các bước B1–B6, rủi ro, thứ tự; §5 cũ → §5.2 |
| v0.6 | 2026-10-17 | Andy #613–#617: **§3.0 bảng so theo chỉ tiêu chuẩn AIMS E10** (LineVue cấp ảnh P / R / F1 + TP / FN / FP / TN + Youden; Hydro VLM box F1 @ IoU 0,5, point, RF-DETR / YOLO / Grounding DINO / SAM 3 / Mask2Former — chỉ số chưa đo ghi rõ); **§2.3 kiểm nhận định "~12 khung"** (107 nhóm, trung vị 10 ảnh, dHash kề 2 bit; v4 đã chia theo nhóm; dHash quá thô để kết luận rò khác nhóm); **§3.2 point → SAM 3**; §3.0 ghi **nguyên văn prompt** + giới hạn "ép nhãn defect, chưa thử bước đặt tên" (Andy #620); §0 / §2.1 / §6 cập nhật; §2.3 cũ (gold) → §2.4; §3 cũ → §3.1 |
| v0.5 | 2026-10-17 | Andy #606: **nhúng 6 hình** trong báo cáo (biểu đồ chia v4, 2 ảnh ghép chất lượng, 2 ảnh Andy khoanh); §2.2 số phép chia **v4** (bộ sạch); §0 / §4 / §6 cập nhật (P0' + EXP-017 xong, EXP-018 đề xuất, email 9 câu) |
| v0.4 | 2026-10-17 | §1.4 Andy review 24 ảnh "tương phản thấp" (#604): thực ra nền sáng, ảnh rõ; 17 / 18 ảnh `good` lượt 14 có **ố màu kim loại** theo Andy → câu hỏi James "ố màu có phải lỗi không" |
| v0.3 | 2026-10-17 | §1.4 thêm Andy review bằng mắt 24 ảnh mờ nhất (#603): 11 / 23 ảnh `anomaly` thấy lỗi, 12 không; 1 ảnh `good` (insp_14 f822, đề thi) có lỗi → giả thuyết nhãn theo đoạn khung |
| v0.2 | 2026-10-17 | §1.4 khung chồng lấp / khung trống / khung mờ (Andy #602, `scripts/linevue_frame_quality.py`, 2 ảnh ghép) |
| v0.1 | 2026-10-17 | Bản đầu (Andy #575): khảo sát 2.241 ảnh + cột đề xuất; cách chia + lý do; gold; kết quả cũ L1–L11 + EXP-005; thử nghiệm P0'–P6; cải tiến C1–C10 |
