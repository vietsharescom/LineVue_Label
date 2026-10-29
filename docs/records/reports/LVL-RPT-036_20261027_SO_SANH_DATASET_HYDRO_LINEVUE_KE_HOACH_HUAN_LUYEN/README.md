# LVL-RPT-036 — So sánh dataset Hydro-Québec (CableInspect-AD) và LineVue · quy chuẩn dây cao thế · quy đổi tỉ lệ camera · chuẩn nền · cách lấy toàn bộ Hydro làm nền huấn luyện rồi kết hợp LineVue
ID: LVL-RPT-036 | Version: v0.9 | Status: DRAFT | Date: 2026-10-28
Truy vết: SRS-ST2-001 (train model trên nhãn đã duyệt) · SRS-ST2-005 (giữ nếu tốt hơn trên gold) · SRS ràng buộc D-01 (đã đổi theo QĐ 161 / 162) · dòng SRS mới đề xuất §9 · [LVL-DS-001](../../datasets/LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md) · [LVL-DS-002](../../datasets/LVL-DS-002_20261017_LINEVUE.md) · [LVL-RPT-035](../LVL-RPT-035_20261027_KHAO_SAT_LINEVUE_NHU_CAU_DATASET_LOP_LOI/README.md) (Phụ lục A Class Card v1.6 DRAFT) · [LVL-REF-006 v0.3](../../references/LVL-REF-006_20261027_BANG_LICENCE_THANH_PHAN_PIPELINE.md) · [LVL-REF-007](../../references/LVL-REF-007_20261027_NGUON_VA_TU_KHOA_CHUAN_DATASET_GOLD.md) · [FID-007](../../../features/LVL-FID-007_20261012_STAGE2_TRAIN_RETRAIN_GOLD.md) §2 · EXP-010 / 038 / 046 / 056 · QĐ 161 / 162
Yêu cầu: [Andy #2057](../../source/20261027_andy_hydro_nen_huan_luyen_ket_hop_linevue.md) — "báo cáo so sánh 2 dataset … kể cả đường dây và hình ảnh đại diện … lấy chuẩn class set hiện nay và toàn bộ dataset của hydro làm nền huấn luyện và kết hợp dataset linevue vào" · [Andy #2058](../../source/20261027_andy_hydro_kinectrics_giay_phep_day_nen_camera.md) — "model linevue phải đáp ứng được hết … detect được tất cả các loại [đường kính dây] … khảo sát toàn bộ dây điện cao thế công nghiệp quy chuẩn thế nào và cách quy đổi tỉ lệ camera về cùng chuẩn … nền cáp … khảo sát và quy chuẩn … kinetric có giấy phép … camera cả hai đều quay video trên cáp rồi cắt hình" · Andy: "tìm nguồn làm báo cáo ghi vào báo cáo" (nguồn: §12) · [Andy #2059](../../source/20261027_andy_cong_nghe_zeroshot_hydro_can_bang_chat_loc.md) — "dùng zeroshot tương tự linevue … nhưng dataset và gold thì theo hydro … đề xuất lại dataset cho cân bằng … augmentation hoặc dataset ngoài … RF-DETR củng cố linevue đúng hướng … đọc báo cáo auto_label và linevue_label mới nhất để chắt lọc những tối ưu đưa vào đề bài" (§10, §11)
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (quyết) — chưa gửi ai
Mức chắc chắn: **V0** = đếm / đo trên tệp thật trong phiên này (script [make_figs.py](make_figs.py) → [results/counts.json](results/counts.json)) · **V1** = đọc nguồn gốc (bài báo, trang chính thức, bảng tiêu chuẩn — §10) · **V2** = nhìn bằng mắt / thứ cấp · **V3** = suy luận, đề xuất chưa kiểm. **Phương án §5 là đề xuất** — QĐ 161 / 162 đã chốt **hướng** (Hydro làm nền, mọi cỡ dây); cách làm cụ thể chờ Andy duyệt §8 rồi viết FID / README thí nghiệm (L2).

## 0. Tóm tắt — trả lời ngắn
1. **Đã chốt (QĐ 161 / 162, Andy #2058):** Hydro-Québec và Kinectrics cùng ngành điện cao thế, là khách hàng của nhau; **Kinectrics có giấy phép** dùng CableInspect-AD → **toàn bộ 4.798 ảnh Hydro làm nền huấn luyện + kết hợp LineVue**, model LineVue **phải phát hiện trên mọi cỡ dây**. Đã ghi vào PROJECT_STATUS (QĐ), LVL-DS-001, LVL-REF-006 v0.3, SRS D-01. **Văn bản giấy phép chưa có trong repo** — lưu khi có; vẫn ghi nguồn Hydro-Québec.
2. **Hai bộ khác nhau ở 4 tầng:** (a) **loại / cỡ dây** — tỉ lệ đường kính dây / bề rộng sợi: Hydro **~8–9** (khớp họ ACSR 45 / 7 – 54 / 7, vd Rail, Cardinal, Lapwing — V3), LineVue D2 **~4** (không khớp ACSR tròn chuẩn nào trong bảng ASTM B232 — V3) · (b) **cảnh** — Hydro phòng thí nghiệm, **nền xanh chuẩn**, cáp ngang; LineVue ngoài trời, khung robot, cáp dọc · (c) **cách có lỗi** — Hydro: 3 cáp đường dây truyền tải thật, **chuyên gia tạo hư hại** (110 / 193, V1); LineVue: lão hoá tự nhiên, phần lớn mức nhẹ · (d) **phân bố lớp** — Hydro 43 % box là `bird_caging`, 7 % `overheating`; LineVue 0 ở cả hai.
3. **Cả hai cùng cách chụp** (Andy #2058, V1): quay **video** khi camera **chạy dọc cáp đứng yên**, rồi cắt khung. Hydro chuẩn hơn: cơ cấu điều khiển **vị trí, hướng camera và ánh sáng** (trang open data Hydro, V1).
4. **Robot LineVue đi được dây 6–45 mm** tuỳ dòng máy (truyền tải 15–45 · modular 14–29 · phân phối 6–19 mm; Kinectrics, V1) → "mọi cỡ dây" = phủ **6–45 mm**. Bảng ASTM B232 (ACSR) trải **5,03 mm (Turkey) → 44,75 mm (Bluebird)**, sợi nhôm **1,68–4,78 mm** (V1) — gần trùng dải robot.
5. **Đề xuất chuẩn LVL (§2c–§2d, V3):** mọi ảnh (Hydro + LineVue, train + chạy thật) qua **cùng một bước chuẩn hoá**: S1 xoay cáp dọc · S2 cắt dải cáp + lề · **S3 đổi cỡ để một sợi = 48 px** (đo được trên mọi ảnh, không cần biết loại dây) + tăng cường đa tỉ lệ phủ dải 6–45 mm · S4 nền ngoài dây → **xám trung tính** (hoặc dán nền ngẫu nhiên khi train) · S5 metadata `nhom_day`, `soi_px`, `he_so`, `mm` (nếu biết).
6. **Bằng chứng hiện có đều âm cho cách dùng Hydro TRỰC TIẾP** (không chuẩn hoá, không fine-tune): model Hydro trên LineVue cho 125 / 137 box ngoài cáp (EXP-038); kho bất thường Hydro làm F1 giảm ~60 % (EXP-046). **Chưa ai thử** chuẩn hoá + pretrain / học chung + fine-tune → §5 thiết kế thí nghiệm N0 / N1 / N2, luật thắng ghi trước, báo theo **từng cỡ dây**.
7. **Công nghệ (§10, Andy #2059):** Hydro **đã từng chạy chính lưu đồ LineVue** trong LVL (`hydro_sim`): zero-shot Qwen box F1 0,07–0,09 → **RF-DETR train trên nhãn chuyên gia 0,64–0,66 (×9)**, ô 16 KEPT (EXP-010); Auto_Label: few-shot 44 box / lớp ≈ GPT-6 (72,1), đủ dữ liệu 82–83. → **RF-DETR là lõi, zero-shot chỉ cho cold start — LineVue đang đúng hướng.** Phương án mặc định P0–P6: lưu đồ LineVue + gold chuẩn Hydro trên toàn bộ Hydro → model nền → thêm LineVue. **Cân bằng theo lỗi vật lý** (≤ 3 khung / lỗi, lấy mẫu lặp lớp hiếm, cân nguồn 1 : 1); Hydro lấp `bird_caging` / `overheating`; **cracking / corrosion / discolouration vẫn trống** → dataset ngoài (james-hif1g, high-voltage-lines) + đào ảnh LineVue chưa xét.
8. **Chắt lọc (§11):** 18 tối ưu từ Auto_Label + LVL (nhãn xoay đúng, chia theo lỗi vật lý, ≥ 3 seed, thước kép IoU + diện tích, gold-dev / gold-lock, ô dải cáp, xếp hạng lại, mask theo hình dạng, giờ công làm thước deploy, danh sách "không làm") → **đề bài v2** một trang (§11.1).
9. **Bài Sensors 2026 (§10.5):** RT-DETR cải tiến trên CableInspect-AD — **không zero-shot, không prompt**, chia ngẫu nhiên theo ảnh (nghi rò rỉ), lợi +1 điểm không ý nghĩa → **không ưu tiên**; RT-DETR R18 gốc chỉ là nhánh đối chứng tuỳ chọn.
10. **Dataset ngoài (§10.6–§10.7):** `D:\Auto_Label\data\raw` + `Downloads\NewData` — **RF100 cable damage `thunderbolt` / algo `heat_damage` lấp `overheating`**; transmission-line (james-hif1g) là nguồn gần miền nhất (phải vẽ lại); **không bộ nào có cracking / corrosion / discolouration trên dây**. Đã gom 5 bộ về LVL (QĐ 163, LVL-DS-003…007).
11. **Tổng kết cuối (§10.8):** 4 / 7 tham số có kho train (damage · wear · bird_caging · overheating); **chỉ 2 / 7 đo được trên gold LineVue** (damage · wear); 3 / 7 chưa có dữ liệu lẫn gold.
12. **Andy cần quyết:** Q1–Q12 ở §8 + duyệt 6 dòng SRS mới ở §9 + đề bài v2 (§11.1) + xem mẫu DS-003 / 004 / 005. Truy vết câu hỏi Andy → mục: §13.

## 1. Bảng so sánh tổng
| Mục | Hydro-Québec CableInspect-AD | LineVue (Kinectrics) | Nguồn / mức |
|---|---|---|---|
| Tổ chức · mục đích | Hydro-Québec (IREQ) + Mila · **benchmark phát hiện bất thường** (NeurIPS 2024) | Kinectrics · robot LineVue chụp dây cao thế để **chẩn đoán defect cho sửa chữa** | [N1] V1 · source #2026 |
| Quan hệ | cùng ngành điện cao thế, **khách hàng của nhau** | | Andy #2058 |
| Giấy phép | CC BY-NC-SA 4.0 (`license.txt`; trang open data ghi CC-BY-NC 4.0) **+ giấy phép của Kinectrics (QĐ 161)** | dữ liệu khách; QĐ 36 | V0 · [N2] V1 · QĐ |
| Nơi lưu (ngoài git) | `data/raw/cableinspect_ad/` (12,07 GB, DS-001) | `data/clean/LineVue_v1/` | V0 |
| Số ảnh | **4.798** (2.639 có lỗi · 2.159 lành) | **2.241** gốc → **2.230** sạch (Andy #2054 hỏi "2.431 ảnh" — bảng dataset gốc `LINEVUE_DATA_REPORT.md` ghi **2.241**; chưa thấy nguồn nào ghi 2.431 → **chờ Andy xác nhận** gõ nhầm hay có bộ khác) | V0 |
| Đã gán nhãn | **100 %** (chuyên gia) | **~230 ảnh người đã xét (~10 %)**; bộ gán lớp v1.5 dùng ở đây: **212 ảnh / 1.436 box** | V0 |
| Số box | **3.864** (bài gốc ghi 6.023 "anomalies annotated" — bài Sensors 2026 [N13] cũng đếm 3.864 box và giải thích hai số là **hai kiểu thống kê khác nhau**, không tương đương) | 1.436 (7 bộ, mỗi ảnh lấy một bộ — §3.2) | V0 / [N1] V1 |
| Lỗi vật lý độc lập | 193 (bài báo) · 236 cặp (cáp, `anomaly_id`, loại) | chưa có mã lỗi vật lý (đơn vị = lượt → sự kiện → khung, QĐ 149) | V1 / V0 |
| Dây | **"Three typical cables of our transmission lines"**, chuyên gia tạo hư hại; **không công bố loại / cỡ dây** | **3 cỡ dây** D1 / D2 / D3; loại dây **chưa biết** (Kinectrics không cung cấp, #2034) | [N2] V1 / V0 |
| Cách chụp | video **camera chạy dọc cáp** (30 fps → giữ 1 / 3 khung); **cơ cấu điều khiển vị trí, hướng camera và ánh sáng**; bài báo: camera di chuyển tay, xoay ≤ 20° | video **camera trên robot chạy dọc cáp**, cắt khung | [N1] [N2] V1 · Andy #2040 / #2058 |
| Độ phân giải | 1920 × 1080 | 1920 × 1080 | V1 / V0 |
| Cảnh / nền | phòng thí nghiệm, **nền xanh đồng nhất** (chọn có chủ đích "to minimize distractions"), dải xanh che băng đánh dấu ở đáy | ngoài trời: đất, cỏ, xe, **khung + bu-lông robot** chắn ngang | [N1] V1 / V2 (Hình 1) |
| Hướng cáp | **ngang** | **dọc** | V2 (Hình 1) |
| Bề rộng dây (px) | ~289–298 | D1 ~140 · **D2 ~265–310** · D3 ~465–476 | V0 |
| Bề rộng sợi (px) | **31–37** | D2 **~73** (chu kỳ sợi, EXP-046) / 65–80 (mắt); D1 / D3 **chưa đo** | V0 / V2 |
| Tỉ lệ dây / sợi | **8,1–9,4** | D2 **~3,9** | V0 (§2b) |
| Lớp | 7 loại hình thái + **mức** | ontology v1.5 → Class Card v1.6 DRAFT (7 tham số Kinectrics + lớp phụ) | V0 |
| Người gán | **≥ 4 chuyên gia**, hướng dẫn chung, **5 vòng** tới đồng thuận | **Andy + AI vai trò thứ hai** (QĐ 159) | [N1] V1 / QĐ |
| Vết nhẹ do mòn tự nhiên | **không tính là lỗi**; vết rất nhẹ có thể bị bỏ | **được vẽ** (crushed < 1 sợi ~95 %) | [N1] V1 / V0 |
| Mask | 976 (lượt quay 1, SAM từ box rồi sửa tay) | box chủ yếu; mask ở task 32 + s1b002 | [N1] V1 / V0 |

## 2. Đường dây
### 2a. So sánh trực quan
![Hình 1](figs/fig1_toan_canh.png)
**Hình 1** — khung đầy đủ cùng cỡ 1920 × 1080, box vàng = nhãn: Hydro cáp ngang trên nền xanh, vết rõ và to; LineVue cáp dọc, khung robot chắn ngang, nền đất / cỏ, nhiều vết nhỏ dọc sợi.

![Hình 2](figs/fig2_ty_le_soi.png)
**Hình 2** — cắt 560 × 560 px **không phóng**: sợi D2 to gấp ~2 lần sợi Hydro; D3 nhìn có nhiều sợi mảnh hơn D2 (V2).

| Nhóm | Bề rộng dây (px) | Ảnh (đo trên 928 ảnh có khung cáp) | Ảnh có nhãn lớp v1.5 | Nhận xét |
|---|---|---|---|---|
| Hydro (3 cáp) | 289–298 | 4.798 | 4.798 | ~8–9 sợi mảnh ngang cáp |
| LineVue **D1** | ~140 | 65 (`old_video_1`) | **13** | ~3–4 sợi thấy được (V2) |
| LineVue **D2** (chính) | ~265–310 | 753 (13 lượt `new_inspection` + `old_defect_folder`) | **184** | ~4 sợi to (~73 px) |
| LineVue **D3** | ~465–476 | 110 (`old_video_2/3/4`) | **15** | nhiều sợi mảnh hơn D2 (V2) — có thể loại dây khác |

### 2b. Quy chuẩn dây cao thế công nghiệp (khảo sát, Andy #2058 mục 2)
**Tiêu chuẩn chính (V1 / V2):** dây trần bện đồng tâm cho đường dây trên không theo **ASTM B232** (ACSR — nhôm lõi thép, Bắc Mỹ) [N3], **IEC 61089** (dây bện đồng tâm sợi tròn, quốc tế; Canada áp dụng thành **CAN/CSA-C61089**) [N4]; sợi nhôm theo IEC 60889 / IEC 62641 [N4]. Kích cỡ đặt theo **mã tên** (Bắc Mỹ: tên chim — Drake, Rail…) với **cấu trúc bện Al / thép** (vd 26 / 7 = 26 sợi nhôm quanh 7 sợi thép).
**Bảng ACSR tiêu biểu (ASTM B232-99, bảng 1 — V1 qua bản sao [N3]; bản hiện hành B232-17 chưa đọc):**
| Mã | Bện Al / thép | Sợi nhôm (mm) | Đường kính dây (mm) | Dây / sợi | Ghi chú |
|---|---|---|---|---|---|
| Turkey | 6 / 1 | 1,68 | **5,03** | 3,0 | nhỏ nhất bảng (phân phối) |
| Raven | 6 / 1 | 3,37 | 10,11 | 3,0 | |
| Penguin | 6 / 1 | 4,77 | 14,30 | 3,0 | |
| Partridge | 26 / 7 | 2,57 | 16,31 | 6,3 | |
| Linnet | 26 / 7 | 2,89 | 18,29 | 6,3 | |
| Hawk | 26 / 7 | 3,44 | 21,79 | 6,3 | |
| Drake | 26 / 7 | 4,44 | 28,14 | 6,3 | |
| Rail | 45 / 7 | 3,70 | 29,59 | 8,0 | |
| Cardinal | 54 / 7 | 3,38 | 30,38 | 9,0 | |
| Lapwing | 45 / 7 | 4,78 | 38,20 | 8,0 | |
| Falcon | 54 / 19 | 4,36 | 39,24 | 9,0 | |
| Chukar | 84 / 19 | 3,70 | 40,69 | 11,0 | |
| Kiwi | 72 / 7 | 4,41 | 44,07 | 10,0 | |
| Bluebird | 84 / 19 | 4,07 | **44,75** | 11,0 | lớn nhất bảng |
**Robot LineVue (Kinectrics, V1 [N5][N6]):** đường kính dây **15–45 mm** (bản truyền tải; thiết kế tới 765 kV, thử tới 500 kV) · **14–29 mm** (modular) · **6–19 mm** (phân phối, có "on-board camera to view exterior conductor condition"); tốc độ ~40 m / phút; thử trên dây mang điện 60 / 128 / 230 / 345 kV. → **Dải cần phủ: 6–45 mm**, khớp gần trọn dải ACSR chuẩn (5–45 mm).
**Đọc ra từ ảnh (V3 — suy luận, cần Kinectrics xác nhận loại dây):** cột "dây / sợi" (= đường kính dây ÷ đường kính sợi) là **dấu vân tay** của cấu trúc bện, **không phụ thuộc camera**: Hydro đo được **8,1–9,4** → khớp họ **45 / 7 – 54 / 7** (Rail / Cardinal / Lapwing / Falcon, 29,6–39,2 mm) — hợp với "dây truyền tải điển hình" của Hydro · LineVue D2 **~3,9** → **không khớp** ACSR tròn trong bảng (6 / 1 = 3,0; 26 / 7 = 6,3) — có thể là dây khác (AAC 19 sợi ≈ 5, dây sợi định hình TW, AAAC…) hoặc số đo sợi bị phóng do góc bện / phối cảnh. D1, D3 chưa đo bề rộng sợi → **đo ở bước S3** (§2c).
**Hệ số px / mm (V3):** nếu Hydro là Rail–Lapwing thì ~7,6–9,8 px / mm (290 px ÷ 29,6–38,2 mm). LineVue: camera **gắn cố định trên robot** → khoảng cách camera – dây gần cố định trong cùng một bản robot → nếu cùng camera thì bề rộng px tỉ lệ đường kính mm: D1 : D2 : D3 ≈ 1 : 2,1 : 3,4 (V0 px) — trong dải robot 15–45 mm (×3) thì gần khớp (V3); `old_video` (2024) có thể là bản robot / camera khác.

### 2c. Quy đổi tỉ lệ camera về một chuẩn (đề xuất S1–S3, Andy #2058 mục 2)
**Vấn đề:** cùng 1920 × 1080 px nhưng một sợi chiếm 31–37 px (Hydro) đến ~73 px (LineVue D2) — mỗi px là một đoạn thật khác nhau, nên cùng một vết có thể to / nhỏ 2 lần trong ảnh. Detector học tốt nhất khi vật ở **dải tỉ lệ giống lúc train** (SNIP, CVPR 2018 [N8], V1).
**Hai cách đặt chuẩn:**
| Cách | Đo gì | Cần biết | Ưu | Nhược |
|---|---|---|---|---|
| **A. Chuẩn theo bề rộng sợi** (đề xuất chính) | bề rộng / chu kỳ sợi ngoài (px) — đo tự động trên dải cáp (đã có cách đo chu kỳ sợi ở EXP-046) | **không** cần loại dây | áp được cho mọi ảnh; **mức lỗi** (Hydro / Phụ lục A) đo bằng "bề rộng sợi" → mức nhất quán | dây khác cỡ sợi (1,7–4,8 mm) → cùng px sợi nhưng khác mm |
| B. Chuẩn theo mm (px / mm) | bề rộng dây (px) ÷ đường kính thật (mm) | **phải biết loại dây** (Kinectrics metadata / tuyến) | đúng kích thước vật lý (sửa chữa theo mm) | LineVue chưa có loại dây |
**Đề xuất chuẩn LVL (V3):** **S1** xoay cáp về **dọc** (Hydro xoay 90°) · **S2** cắt **dải cáp + lề 25 % bề rộng dây mỗi bên** (giữ sợi chĩa ra — bài báo Hydro cắt dải hẹp 224 px làm **696 ảnh lỗi thành "lành" và mất 10 lỗi**, chủ yếu sợi đứt chĩa ra [N1] V1) rồi chia ô như R1-tile · **S3** đổi cỡ để **một sợi = 48 px** (Hydro ×1,43 · D2 ×0,65; D1 / D3 theo số đo) + **tăng cường đa tỉ lệ** khi train (±30 % quanh chuẩn, và mô phỏng các cỡ dây 6–45 mm) · khi biết loại dây → ghi thêm `mm` (cách B) làm metadata, chưa dùng để đổi cỡ.
![Hình 6](figs/fig6_chuan_hoa_soi.png)
**Hình 6** — sau S1 + S3 Hydro và LineVue D2 cùng hướng, cùng cỡ sợi; vết crushed Hydro nhìn cùng tỉ lệ với LineVue.

### 2d. Nền cáp — khảo sát và chuẩn (đề xuất S4, Andy #2058 mục 3)
- **Hydro:** nền xanh **chọn có chủ đích** "to minimize distractions and external factors, allowing models to focus solely on detecting anomalies within the object, a practice commonly seen in other VAD benchmarks" [N1] V1. Bài báo còn tạo **CableInspect-AD_cropped** (bỏ nền, chỉ giữ dải giữa 224 × 1120) và báo **bỏ nền làm hiệu năng ổn định hơn** (PatchCore phương sai giảm; WinCLIP AUROC tăng khi bỏ nền) [N1] V1.
- **LineVue:** nền thật ngoài trời (đất, cỏ, xe), **khung + bu-lông robot** nằm ngang trong mọi khung — nguồn báo nhầm chính khi dùng model Hydro (EXP-038: 125 / 137 box ngoài cáp, V0).
- **Ngành / nghiên cứu:** thay nền xanh bằng **nền ngẫu nhiên** qua mask để chống phụ thuộc nền (bộ dây điện có nền xanh trên Dataset Ninja [N9] V2); **Copy-Paste** dán vật lên ảnh khác là tăng cường mạnh, không tốn chi phí suy luận (Ghiasi và cs., CVPR 2021 [N7] V1).
- **Đề xuất S4 (V3) — thử 2 biến thể, chọn bằng số:** **S4a** ngoài mask dây + lề → **xám trung tính** cho **cả train lẫn chạy thật** (Hydro xanh → xám; LineVue đất / khung → xám) — đồng nhất nhất, nhưng **phụ thuộc mask dây lúc chạy thật** (hiện 666 / 1.170 ảnh train_fit chưa có khung cáp — D9) · **S4b** giữ nền thật LineVue, ảnh Hydro được **dán lên nền LineVue** (đất / cỏ / khung robot) khi train — không cần mask lúc chạy. Mask dây Hydro tách dễ bằng màu xanh (chroma).
- **S5 metadata mỗi ảnh / ô:** `nguon` (hydro / linevue) · `nhom_day` (D1 / D2 / D3 / H1–H3) · `day_px` · `soi_px` · `he_so` (S3) · `mm` (nếu biết) · `nen` (S4a / S4b).

## 3. Lớp lỗi — so sánh và quy đổi về class set hiện nay
"Class set hiện nay" = **Class Card v1.6 DRAFT** (Phụ lục A RPT-035) — chờ Andy duyệt; cấu hình khoá vẫn là **ontology v1.5**. Dùng v1.5 thì chỉ đổi bảng §3.3.

### 3.1 Hydro — 7 loại × mức (V0)
![Hình 3](figs/fig3_lop_hydro.png)
| Loại Hydro | Box | % | Ảnh | Lỗi vật lý | Theo mức (box) |
|---|---|---|---|---|---|
| spaced strand | 1.309 | 33,9 | 1.249 | 81 | light 943 · important 366 |
| deposit | 610 | 15,8 | 542 | 39 | light 402 · important 208 |
| broken strand | 580 | 15,0 | 492 | 31 | partial 119 · complete 102 · **extracted 359** |
| long scratch | 515 | 13,3 | 419 | 24 | light 394 · important 121 |
| crushed | 399 | 10,3 | 385 | 29 | light 316 · important 83 |
| welded strand | 288 | 7,5 | 288 | 17 | superficial 80 · partial 93 · deep 115 |
| bent strand | 163 | 4,2 | 163 | 15 | light 147 · important 16 |
| **Cộng** | **3.864** | | **2.639** | 236 cặp | |

### 3.2 LineVue — lớp v1.5 (V0, nhãn Andy, CVAT 20261027T1500Z)
Bộ (ưu tiên theo thứ tự, mỗi ảnh một bộ): `ra54` · `m0_tangmau` · `GT3` · `Igold` · `s1b002` · `B1_task39` · `gold_dev50_GT2`. Không tính: task 32 / 33 (chưa gán lớp), task 37 (vùng), s1b001 (dở).
![Hình 4](figs/fig4_lop_linevue.png)
| Lớp v1.5 | Box | % | Ảnh | Ghi chú |
|---|---|---|---|---|
| crushed | 533 | 37,1 | 159 | ~95 % hẹp hơn 1 sợi = mức nhẹ |
| long_scratch | 337 | 23,5 | 127 | |
| mold | 269 | 18,7 | 71 | lớp phụ (QĐ 158 / 160) |
| deposit | 130 | 9,1 | 55 | bộ cũ còn lẫn mốc |
| other | 66 | 4,6 | 40 | gồm spaced cũ (QĐ 122) |
| shadow | 55 | 3,8 | 45 | không phải lỗi |
| welded_strand | 27 | 1,9 | 16 | |
| discoloration | 19 | 1,3 | 19 | |
| **Cộng** | **1.436** | | **212** | |

### 3.3 Quy đổi cả hai về v1.6 (bảng — chưa xem ảnh từng box)
| Lớp v1.6 | Từ Hydro | Box Hydro | Từ LineVue v1.5 | Box LineVue | Ghi chú |
|---|---|---|---|---|---|
| `overheating` | welded strand (3 mức) | 288 | welded_strand → **Andy xem** | (27 chờ) | trang Hydro gọi "melted strands" (REF-007 §3.3) |
| `cracking` | — | 0 | — | 0 | **không bộ nào có** |
| `damage` | crushed + bent + broken partial / complete | 783 | crushed | 533 | `kieu` = crushed / bent / broken |
| `wear` | long scratch | 515 | long_scratch | 337 | ngưỡng ⅓ sợi chung |
| `corrosion` | — | 0 | — | 0 | **không bộ nào có** |
| `discolouration` | — (Hydro coi là không lỗi) | 0 | discoloration → **Andy xem** | (19 chờ) | |
| `bird_caging` | spaced + broken **extracted** (V3) | 1.668 | spaced cũ / other → **Andy xem** | (chờ) | LineVue chưa thấy |
| phụ `surface_dirt` / `foreign_material` | deposit (V3: cần xem) | 610 | mold (+ phần deposit) | 269 (+ chờ) | không tính chỉ số chính |
| phụ `shadow` | — | 0 | shadow | 55 | |
| chưa quy đổi | — | 0 | deposit · welded · discoloration · other | 242 | chờ Andy xem bảng crop RPT-035 A3 |
![Hình 5](figs/fig5_phan_bo_v16.png)
**Đọc:** hai bộ chồng nhau ở `damage` + `wear`; Hydro **bổ sung** `bird_caging` + `overheating`; **3 / 7 tham số Kinectrics** (`cracking`, `corrosion`, `discolouration`) vẫn trống sau khi gộp.
**Xung đột định nghĩa khi gộp (quan trọng nhất):** Hydro **không vẽ** vết xước / đổi màu do mòn tự nhiên, có thể bỏ vết rất nhẹ [N1] V1; LineVue **vẽ**. Gộp thẳng → ảnh Hydro có vết nhẹ **không box** dạy model **bỏ qua** đúng loại LineVue cần tìm. Giảm bằng: (a) phần cáp Hydro **ngoài box** = vùng `ignore` (không phạt) nếu framework cho phép, hoặc chỉ dùng ô có box + ô nền; (b) chỉ học `bird_caging` / `overheating` / mức nặng từ Hydro. V3 — cần thử.

## 4. Bằng chứng đã có về chuyển Hydro → LineVue (V0, hồ sơ dự án)
| Đã thử | Kết quả | Nguồn |
|---|---|---|
| RF-DETR Small 7 lớp train trên Hydro, chấm trên gold Hydro | box F1 có lớp **0,64–0,66** (không lớp 0,70) | EXP-010 |
| **Dùng thẳng** model đó trên LineVue gold_dev50 | S6: **125 / 137 box ngoài cáp**, 12 ôm cả cáp · S7: 208 / 250 ngoài cáp → **0 ứng viên giữ** | EXP-038 §4 |
| Kho ảnh lành Hydro cho bản đồ bất thường LineVue (khớp cáp Hc / khớp sợi Hs) | **KHÔNG ĐẠT** — F1 giảm ~60 %; chuẩn hoá hướng / nền / ánh sáng / cỡ không bù được khác loại cáp | EXP-046 |
| Auto_Label (CAL) RF-DETR Small trên Hydro | F1 ~82–83 (val 579, cách chấm khác) — trần trên Hydro | CAL-EXP-081 / 082 |
| Mốc LineVue: RF-DETR R1-tile (ô dải cáp, 1 lớp, COCO → LineVue) | VALID **R@10 0,52 · P 0,60 · F1 0,56**; ~4 FP / ảnh | EXP-056 · RPT-034 v0.2 |
| **Chuẩn hoá S1–S4 + pretrain / học chung + fine-tune** | **chưa thử** | — |
**Đọc:** hai lần thất bại là dùng Hydro **thay** LineVue, không chuẩn hoá, không fine-tune (detector) — không trả lời câu Andy hỏi. EXP-046 là phương pháp khác (so ảnh lành, không học vết) nên không áp thẳng cho detector có giám sát (V3).

## 5. Làm thế nào — phương án huấn luyện (V3, chờ Andy duyệt §8)
### 5.1 Nguyên tắc
1. **Thước đo = LineVue** (VALID v2 sau CT-096 · kiểm chéo theo video E2 · GT3 một lần cuối), **báo riêng từng cỡ dây** D1 / D2 / D3 (+ một tập Hydro giữ lại để chắc model **không quên** cỡ dây Hydro — yêu cầu "detect mọi loại", QĐ 162).
2. **Mọi ảnh qua cùng chuẩn S1–S5** (§2c–§2d), cả lúc train lẫn chạy thật.
3. **So từng bước**, luật thắng **ghi trước khi chạy** (đề xuất): nhánh mới thắng mốc khi **ΔR IoU 0,3 @10 ≥ +0,05 trên VALID** và cùng chiều **≥ 4 / 5 phần** E2 và FP / ảnh không tăng quá +1.
4. Không đổi `configs/projects/linevue.project.yaml` (khoá) cho tới khi nhánh thắng + Andy duyệt.

### 5.2 Ba nhánh so sánh
| Nhánh | Khởi tạo | Dữ liệu train | Lớp đầu ra |
|---|---|---|---|
| **N0 — mốc** | COCO | LineVue TRAIN (R1-tile hiện tại; thêm bản có chuẩn S1–S4 để tách tác dụng của chuẩn hoá) | 1 lớp "vết" |
| **N1 — Hydro làm nền** | COCO → **toàn bộ 4.798 ảnh Hydro** (chuẩn S1–S5) | rồi **fine-tune LineVue TRAIN** | 1 lớp "vết" |
| **N2 — học chung** | COCO | **Hydro + LineVue cùng lúc**, lấy mẫu cân **1 : 1 theo lô**, rồi fine-tune ngắn LineVue | 1 lớp "vết" |
| N1-L / N2-L (sau) | như trên | như trên | **lớp v1.6** (Hydro có mẫu cho 4 / 7 lớp) — sau khi Andy duyệt v1.6 + quy đổi A3 |
Bắt đầu 1 lớp vì mốc là 1 lớp, gọi tên đã dừng (QĐ 157), v1.6 chưa duyệt — mỗi lần đổi một yếu tố.

### 5.3 Bước chuẩn bị Hydro
| Bước | Việc | Có sẵn? |
|---|---|---|
| H1 | Nhãn **đúng góc xoay** (khung thẳng bao box xoay, cắt theo ảnh) | ✅ `lvl.data.load_cableinspect(gt="rotation_correct")` |
| H2 | Bỏ dải xanh đáy ảnh (che băng đánh dấu) | cần thêm |
| H3 | Mask dây Hydro bằng tách màu xanh → S1 (xoay 90°) + S2 (dải + lề 25 %) | cần thêm |
| H4 | S3: đo chu kỳ sợi, đổi cỡ về 48 px / sợi; tăng cường đa tỉ lệ | đo sợi có ở EXP-046 (`hydro_prep_strand.json`) — cần đóng gói |
| H5 | S4a / S4b nền | cần thêm |
| H6 | Quy đổi lớp §3.3; `deposit` → `ignore` | cần thêm |
| H7 | Phần cáp ngoài box → `ignore` (nếu RF-DETR cho phép) | cần kiểm (V3) |
| H8 | Dùng **toàn bộ 4.798 ảnh** (QĐ 162); giữ một nhóm lỗi vật lý Hydro làm tập kiểm "không quên" | ✅ dữ liệu đã chép |
LineVue cần cùng S1–S5: S1 đã dọc; S2 dùng khung cáp S0 (còn 666 / 1.170 ảnh train_fit chưa có — D9); S3 cần **đo bề rộng sợi D1 / D3**.

### 5.4 Chi phí, thứ tự
- **0 USD**, GPU RTX 2060 6 GB tại chỗ. Thời gian **chưa ước** (đo 1 epoch chạy thử trước — CA-067).
- Giờ Andy ~0 cho N0–N2 (nhãn đã có): duyệt README + xem kết quả.
- **Thứ tự đề xuất:** (1) CT-096 VALID v2 (thước) · (2) Andy duyệt §8 + §9 → FID mới (sửa FID-007 §2 + code `check_pretrain` / `class_card` N7 theo QĐ 161) + README thí nghiệm · (3) đo sợi D1 / D3 + đóng gói S1–S5 · (4) N0-chuẩn, N1, N2 · (5) báo theo cỡ dây / lớp / mức.

### 5.5 Code cần sửa (sau khi có FID APPROVED — L2)
- Bộ chuẩn hoá S1–S5 dùng chung cho Hydro + LineVue (train và suy luận).
- Bộ chuyển Hydro → định dạng ô dải cáp (dùng lại `load_cableinspect` + builder EXP-056).
- `stage2.check_pretrain`: hiện **chặn** Hydro làm khởi tạo dự án khách ("PA-015") — đổi theo QĐ 161 (cho phép khi khối `pretrain` ghi giấy phép Kinectrics + `allowed_for_client: true`); `class_card` N7 (chặn nguồn `internal_only`) — đổi nhãn nguồn Hydro.

## 6. Giấy phép — đã chốt (QĐ 161)
- **Andy (#2058):** "về giấy phép thì kinetric có giấy phép không lo. ghi rõ trong dự án" → đã ghi: PROJECT_STATUS QĐ 161 · LVL-DS-001 · LVL-REF-006 v0.3 · SRS D-01.
- Licence công khai của bộ: `license.txt` = **CC BY-NC-SA 4.0** (V0); trang open data Hydro ghi **CC-BY-NC 4.0** [N2] (V1) — khác nhau (CA-072); giấy phép riêng của Kinectrics phủ cả hai theo lời Andy.
- **Việc còn lại:** lưu **bản chụp văn bản giấy phép** (thư / hợp đồng) vào `docs/records/source/` khi có — để bàn giao / kiểm toán có bằng chứng; luôn **ghi nguồn Hydro-Québec** trên tài liệu và thẻ model.

## 7. Rủi ro và giới hạn
- **Nhãn khác định nghĩa** (§3.3) → có thể giảm recall vết nhẹ LineVue.
- **Hydro áp đảo số lượng** (3.864 vs 1.436 box; phần LineVue train còn ít hơn) → N2 phải cân lô.
- **Thước nhỏ:** VALID 15 ảnh / 3 video — vì vậy đòi cùng chiều ở E2.
- **D1 / D3 quá ít** (13 / 15 ảnh có nhãn) → yêu cầu "mọi cỡ dây" **chưa đo được** bằng dữ liệu hiện có; cần thêm ảnh có nhãn D1 / D3 (hoặc ảnh dây cỡ khác từ Kinectrics).
- **Loại dây chưa biết** → chuẩn theo mm (cách B) chưa làm được; suy luận §2b là V3.
- **S4a phụ thuộc mask dây lúc chạy thật**; mask S0 hiện chưa phủ hết ảnh.
- **3 / 7 tham số Kinectrics** không có trong cả hai bộ.
- 3.864 box ≠ 6.023 trong bài gốc — bài Sensors 2026 [N13] xác nhận 3.864 box và coi 6.023 là thống kê khác; bài gốc không nói 6.023 tính thế nào (V1).

## 8. Andy cần quyết
| # | Câu hỏi | Đề xuất của Claude |
|---|---|---|
| Q1 | Chuẩn tỉ lệ: **theo bề rộng sợi (48 px)** (A) hay theo mm (B)? | A làm chuẩn; ghi mm làm metadata khi biết |
| Q2 | Nền: thử cả **S4a (xám)** và **S4b (dán nền LineVue)**? | Có, chọn bằng số |
| Q3 | Lề dải cáp 25 % bề rộng dây mỗi bên? | Có (giữ sợi chĩa ra) |
| Q4 | Chạy N0 / N1 / N2 sau CT-096? | Có |
| Q5 | Lớp đầu ra lần đầu 1 lớp "vết"? | Có; v1.6 sau |
| Q6 | Luật thắng §5.1? | chốt như đề xuất hoặc sửa số trước khi chạy |
| Q7 | Hỏi Kinectrics / James **loại dây** từng lượt video (mã ACSR / mm)? Andy đã ghi "Kinectrics không cung cấp thêm" (#2034) | nếu không có → giữ chuẩn A |
| Q8 | Viết **FID mới** (chuẩn hoá S1–S5 + Hydro làm nền + sửa FID-007 §2 / code theo QĐ 161)? | Có — sau khi Andy trả lời Q1–Q12 |
| Q9 | "Toàn bộ Hydro làm nền" vs "gold theo Hydro" (§10.2): giữ **gold-lock Hydro** ngoài train khi chọn cách làm, **model cuối train lại toàn bộ**? | Có |
| Q10 | Phương án mặc định **P0–P6** (§10.2) — Stage 0 zero-shot nhiều làn trên gold-dev Hydro, có gọi **GPT** (Hydro công khai — tốn tiền nhỏ)? | Có; GPT chỉ khi Andy cho ngân sách — không thì Qwen + RF-DETR few-shot |
| Q11 | Cân bằng (§10.3): ≤ 3 khung / lỗi vật lý · lấy mẫu lặp · cân nguồn 1 : 1? | Có |
| Q12 | Dataset ngoài để lấp **corrosion / cracking / discolouration**: dùng `transmission-line.v3i` (james-hif1g) + `high-voltage-transmission-lines` (chép từ Auto_Label sang LVL, vẽ lại theo v1.6 — giờ Andy)? | Có, sau khi Andy xem mẫu xác nhận đúng lớp |

## 9. Dòng SRS mới đề xuất (chờ Andy duyệt — nguồn #2058)
| ID đề xuất | Yêu cầu | Nguồn |
|---|---|---|
| SRS-DC-001 | Model pre-label SHALL phát hiện vết trên **mọi đường kính dây** trong dải robot LineVue (**6–45 mm**) và mọi cỡ trong dữ liệu (LineVue D1 / D2 / D3, 3 cáp Hydro); kết quả SHALL báo **theo từng nhóm cỡ dây** | #2058 mục 1 · Kinectrics [N5] |
| SRS-DC-002 | Mọi ảnh (train + chạy thật) SHALL qua **một bước chuẩn hoá tỉ lệ** về cùng chuẩn (S3) và ghi hệ số trong metadata | #2058 mục 2 |
| SRS-DC-003 | Nền ngoài dây SHALL được **chuẩn hoá** theo một quy ước duy nhất (S4) | #2058 mục 3 |
| SRS-DC-004 | Dữ liệu Hydro CableInspect-AD SHALL được dùng **toàn bộ** làm nền huấn luyện, kết hợp LineVue; **ghi nguồn Hydro-Québec**; giấy phép theo QĐ 161 | #2057 · #2058 mục 4 |
| SRS-DC-005 | Hướng cáp SHALL được đưa về một hướng chuẩn (S1) trước khi train / suy luận | #2058 mục 5 (cả hai quay video dọc cáp) |
| SRS-DC-006 | Tập train SHALL được **cân bằng theo lỗi vật lý** cho mọi lớp chính; lớp thiếu SHALL được bù (augmentation có kiểm chứng / dataset ngoài) hoặc gắn `INSUFFICIENT_CLASS_EVIDENCE`; gold SHALL theo chuẩn Hydro (chuyên gia, mức theo bề rộng sợi, chia theo lỗi vật lý) | #2059 mục 6 |

## 10. Công nghệ — lưu đồ LineVue (zero-shot → RF-DETR) chạy trên dataset + gold Hydro, rồi thêm LineVue (Andy #2059 mục 6)
### 10.1 Đã làm gì trên Hydro — không chỉ few-shot
Andy nhớ "Hydro trước đây làm RF-DETR few-shot". Hồ sơ (V0) cho thấy **cả hai**: Auto_Label làm few-shot + có giám sát; **LVL đã chạy chính lưu đồ LineVue trên Hydro** (dự án mô phỏng `hydro_sim`, 12–20/10): zero-shot Stage 1 → Stage 2 RF-DETR → ô 16 giữ / bỏ.
| Đã làm trên Hydro | Kiểu | Kết quả (V0) | Nguồn |
|---|---|---|---|
| RF-DETR Small, **44 box / lớp** | few-shot | F1 **72,1** = GPT-6 zero-shot 72,1 | CAL-RES-030 · CLM-262 |
| RF-DETR Small, đủ dữ liệu (128 lỗi vật lý train) | có giám sát | F1 80,6 (nhãn cũ) · **82–83** (nhãn đúng góc xoay) | CAL-RES-030 · CAL-EXP-081 / 082 |
| **Auto_Label CAL-EXP-082** — RF-DETR Small ảnh **768 px**, nhãn xoay đúng, seed 0 (Andy #2056) | có giám sát | best_total **82,58** (`exp_data/CAL-EXP-082/summary.json`, chạy xong 11/10 10:41) < ngưỡng ghi trước 84,28 → **không đạt** (V0 Claude so; **CAL chưa ghi kết luận** vì dự án dừng 11/10) | CAL-EXP-082 |
| **Trạng thái code Auto_Label** (Andy #2056) | — | pipeline L0 → L6 + Orchestrator chạy được; production = RF-DETR Small → Mask2Former mask → SAM 2 dự phòng → người duyệt CVAT; **847 test xanh** (commit `fa021f0`, chưa push); **dừng 11/10/2026** khi chuyển sang LVL | `D:\Auto_Label\docs\records\PROJECT_STATE.md` (V0 đọc 27/10) |
| Đường học 9 / 23 / 128 lỗi vật lý | có giám sát | 72,6 / 76,1 / 80,6 — tăng theo **số lỗi vật lý** | CAL-RES-030 (CLM-221) |
| Pretrain dataset ngoài (transmission-line) → fine-tune Hydro, 44 box / lớp | chuyển miền | **+1,4** (cả 3 seed tăng) — chưa thử đủ dữ liệu | CAL-RES-030 (CLM-264) |
| **LVL `hydro_sim` Stage 1: Qwen3-VL 2B / 4B zero-shot** (gold 289 khung, box có xét lớp) | **zero-shot (lưu đồ LineVue)** | **0,073 / 0,093** | EXP-010 §4 |
| **LVL `hydro_sim` Stage 2: RF-DETR Small train trên nhãn chuyên gia TRAIN v3** | **lưu đồ LineVue ô 12–16** | box F1 có lớp **0,641–0,655** (3 seed) = **×9 zero-shot**, KTC Δ [0,40; 0,62]; ô 16 **KEPT** | EXP-010 |
| Theo lớp (trung vị, EXP-010) | | welded 0,89 · spaced 0,83 · broken 0,75 · deposit 0,62 · crushed 0,55 · **long scratch 0,18 · bent 0,00** | EXP-010 |
| VLM / mô hình mở khác zero-shot | zero-shot | GPT-6 72,1 · Qwen2.5-VL-3B 22,4 · GPT-4o 7,0 · InternVL-2B 3,1 · Grounding DINO 1–9 · SAM 3 chữ P 10 / R 4 | CAL-RPT-025 §3 |
Trên LineVue (V0): zero-shot GPT (cắt dải cáp ×2) F1 0,44 · Qwen 4B 0,07 (EXP-038) → RF-DETR R1-tile **0,56** (VALID).
**→ Kết luận:** trên **cả hai** bộ, zero-shot chỉ đủ làm **điểm khởi đầu (cold start)**; **RF-DETR train trên nhãn đã duyệt mới là lõi** — đúng lưu đồ James (VLM → SAM 3 → người sửa → train model riêng). Điểm yếu chung: **vết mảnh dài** (Hydro long scratch 0,18; CAL vết mảnh recall 20 %) và **lớp ít mẫu** (bent 0,00).

### 10.2 Đề xuất — phương án mặc định Andy chọn: lưu đồ LineVue + dataset / gold Hydro, rồi bổ sung LineVue
| Bước | Việc | Hiệu chỉnh tối ưu (có căn cứ) |
|---|---|---|
| **P0** | Chuẩn lớp **v1.6** + chuẩn ảnh **S1–S5** (§2c–§2d) cho cả Hydro và LineVue | chuẩn lớp đầy đủ: định nghĩa, phân biệt, nhóm hình dạng, mức theo bề rộng sợi (CAL-RPT-025 Δ1; Phụ lục A) |
| **P1** | **Gold theo chuẩn Hydro**: nhãn chuyên gia, mức cho mọi box, chia theo **lỗi vật lý** + vùng đệm khung; **gold-dev** (chọn cấu hình) / **gold-lock** (đọc một lần) | Δ3 CAL; gói chia sẵn DS-001 (G-579 val · Gbal 442 khung val + test); bài báo Hydro chia k-fold theo mã lỗi (40 / 46 / 30 fold) [N1] |
| **P2** | **Stage 0 zero-shot nhiều làn** trên gold-dev Hydro, **chọn theo lớp**: GPT (Hydro công khai → được gọi API) · Qwen3-VL tại chỗ · SAM 3 chữ + ảnh mẫu · **RF-DETR few-shot K10 trên ảnh mẫu** | cắt dải cáp ×2 (EXP-038: GPT 0,26 → 0,44) · prompt có phiên bản, chọn trên ảnh mẫu không trên gold · **PASS mạnh của RF-DETR few-shot → vào thẳng Stage 2** (Δ6 / Δ8; 44 box / lớp ≈ GPT-6) |
| **P3** | **Stage 1 mô phỏng**: nhãn chuyên gia Hydro đóng vai "người đã duyệt" (như EXP-010 / 039) → đo đường học theo **số lỗi vật lý** | nhãn AI + người duyệt kỹ ≈ chuyên gia (79,7 vs 79,8 — CAL CLM-223) |
| **P4** | **Stage 2: RF-DETR R1-tile** (ô dải cáp) trên **toàn bộ Hydro đã chuẩn hoá** → **model nền H** (1 lớp "vết" trước, v1.6 sau) | nhãn đúng góc xoay (+2,5 F1, CAL-RES-033) · ≥ 3 seed, luật chọn checkpoint cố định, đổi một yếu tố mỗi lần (CAL-EXP-080 / 081) |
| **P5** | **Thêm LineVue**: N1 (fine-tune H trên LineVue) / N2 (học chung cân bằng) — §5.2; thước LineVue (VALID v2 · E2 · GT3) **+ gold-lock Hydro** (không quên cỡ dây Hydro) | luật thắng ghi trước (§5.1) |
| **P6** | Vòng Stage 2 LineVue tiếp (D5 / EXP-059) với model nền mới; train lại khi đủ N **hoặc** tỉ lệ sửa tăng | Δ13 / Δ14 CAL; QĐ 151 |
**Mâu thuẫn cần Andy chốt (Q9):** QĐ 162 nói "toàn bộ Hydro làm nền huấn luyện", nhưng "gold theo Hydro" cần phần Hydro **không train**. Đề xuất: **giữ gold-lock Hydro ngoài train trong lúc chọn cách làm** (k-fold theo lỗi vật lý), **model giao cuối train lại trên toàn bộ 4.798 ảnh** sau khi đã chốt cấu hình — thực hành chuẩn, không đọc gold-lock sau đó nữa.

### 10.3 Cân bằng dataset — đề xuất lại (Andy: "mất cân bằng thiếu lớp")
**Đơn vị cân bằng = lỗi vật lý, không phải số khung** (CAL-RES-033: F1 tăng theo số lỗi vật lý; Hydro mỗi lỗi xuất hiện **12–17 khung** — V0).
| Lớp v1.6 | Hydro: lỗi vật lý / khung / box (V0) | LineVue: box / ảnh (V0, §3.2) | Đủ chưa (mục tiêu V3: ≥ 20–30 lỗi train + ≥ 10 lỗi kiểm — CAL-RES-033; ≥ 30 box / ≥ 10–15 ảnh — FID-018) | Cách bù |
|---|---|---|---|---|
| `damage` | 59 / 723 / 783 | 533 / 159 (crushed) | **đủ** | — |
| `wear` | 24 / 419 / 515 | 337 / 127 (long_scratch) | **đủ** (Hydro sát ngưỡng) | — |
| `bird_caging` | 88 / 1.378 / 1.668 | 0 | **đủ nhờ Hydro**; LineVue chưa thấy | Wire Rope Defects `bird_caging` 661 (MIT, **cáp thép** — chỉ khi cần) |
| `overheating` | 17 / 288 / 288 | (27 welded chờ Andy xem) | **sát** | lấy mẫu lặp; quy đổi welded LineVue |
| `discolouration` | 0 (Hydro coi không lỗi) | (19 chờ) | **thiếu** | tìm trong ~2.000 ảnh LineVue chưa xét (RPT-035 R3); `high-voltage-transmission-lines` "Moderate_condition_Stains" 400 (CC BY 4.0, nhãn cấp ảnh → vẽ lại) |
| `corrosion` | 0 | 0 | **thiếu hẳn** | `transmission-line.v3i` (james-hif1g, CC BY 4.0, 2.798 box "Defect" — đốm / mảng trắng, **V3 có thể ăn mòn**, Andy xác nhận + vẽ lại lớp) |
| `cracking` | 0 | 0 | **thiếu hẳn** | `high-voltage-transmission-lines` "Out_of_use_Cracks" 86 (cấp ảnh → vẽ lại); có thể không thấy ở độ phân giải hiện tại (RPT-035) |
| phụ `surface_dirt` / `foreign_material` | 39 / 542 / 610 (deposit, chờ xem) | 269 (mold) + deposit chờ | đủ (lớp phụ) | — |
**Cách cân bằng (theo thứ tự, mỗi cách đo riêng):**
1. **Giới hạn khung / lỗi vật lý** khi lấy mẫu (≤ 3 khung / lỗi — CAL-RPT-025 Δ9) → `bird_caging` (88 lỗi × ~16 khung) không áp đảo.
2. **Lấy mẫu lặp theo lớp** (repeat factor sampling — LVIS [N11], V1: AP lớp hiếm 3,2 → 13,4 %) cho lớp ít; **cân nguồn Hydro : LineVue 1 : 1** theo lô.
3. **Augmentation chỉ loại có cơ sở:** đa tỉ lệ (bắt buộc cho "mọi cỡ dây"), lật (cáp gần đối xứng — V3), dán nền S4b. **Đã âm tính trên Hydro — không dùng lại khi chưa có lý do mới:** xoay ±10° / 180° (CLM-234), độ sáng / CLAHE (CLM-173), copy-paste vết tổng hợp (−1,4 / −0,4, CLM-318), ưu tiên lỗi dài lặp ×2 (CLM-277).
4. **Dataset ngoài chỉ để lấp lớp trống** (cracking · corrosion · discolouration), vẽ lại theo v1.6, licence ghi trong README bộ (CC BY 4.0 / MIT — V0 RPT-035 §6.4); ưu tiên ảnh **cận cảnh dây nhôm bện** (gần miền). Mỗi bộ thêm = một thí nghiệm có luật thắng.
5. Lớp vẫn thiếu sau bù → `INSUFFICIENT_CLASS_EVIDENCE`: **hiện trong CVAT để người gán**, **không** tính chỉ số chính / cổng giữ model.

### 10.4 RF-DETR có đúng hướng không — tổng hợp bằng chứng
| Tiêu chí | Bằng chứng (V0 / V1) |
|---|---|
| Hơn các phương án khác | Hydro: RF-DETR > YOLO11n 74,0 · GPT-6 72,1 · Mask2Former làm detector 65,9 (CAL-RES-030 §3) · ×9 zero-shot (EXP-010) · LineVue: R1-tile > N3 (0,52 vs 0,29), GPT B1 INCONCLUSIVE, Qwen 0,07 |
| Licence | Apache-2.0 (gói + trọng số Small — REF-006 V1); YOLO11 / RT-DETR Ultralytics = AGPL-3.0 (CAL) |
| Chạy tại chỗ | ~4,5 s / ảnh cả chuỗi, VRAM ~1,3 GB (RPT-034) |
| Học được ít nhãn | 44 box / lớp ≈ GPT-6 (CAL); 9 lỗi vật lý ~90 % F1 đầy đủ (CLM-221) |
| Giới hạn đã biết | vết mảnh dài (Hydro long scratch 0,18) — nhưng LineVue long_scratch R@10 **0,78** (sợi to hơn — V3) · nút thắt LineVue là **xếp hạng** (88 % vết có nháp khớp, 31 % trong top-10 — RPT-034) · không gọi tên tốt (top-1 0,43) |
**→ Đúng hướng.** Cải tiến tiếp **không cần đổi model**: thêm lỗi vật lý (Hydro + LineVue), chuẩn hoá S1–S5, xếp hạng lại nháp (E4 / EXP-062), danh sách lớp cố định trong CVAT. Đã thử và không lợi: Medium, 768 px, SAHI, gộp YOLO (CAL-RES-030; CAL-EXP-081 / 082).

### 10.5 Bài Sensors 2026 (RT-DETR cải tiến trên CableInspect-AD) — giống / khác LineVue và có nên thử (Andy #2060–#2062)
Nguồn: Yi, Fu, Xiang, Wang, **"Cable Defect Detection Using an Improved RT-DETR Model"**, *Sensors* 2026, 26, 6006 [N13] — PDF `docs/records/references/LVL-REF-004/goc/Cable_RFDETR_sensors-26-06006.pdf` (đọc đủ 24 trang, V1). **Lưu ý: bài dùng RT-DETR (Baidu), không phải RF-DETR (Roboflow)** — cùng họ DETR thời gian thực, khác backbone (RF-DETR dùng DINOv2).
**Bài làm gì (V1):** sửa RT-DETR R18 bằng 3 module (DualConv · ContextGuidedDown · Dynamic Tanh) → **DCGD-RTDETR**; train có giám sát trên CableInspect-AD, kiểm ngoài trên RF100 Cable Damage (2 lớp, **train lại** trên bộ đó). Kết quả: mAP@0,5 **92,4 %** (một lần) · 4 seed **92,05 ± 0,34 vs 90,98 ± 1,10** RT-DETR gốc, **p = 0,086** (chưa có ý nghĩa) · AP@0,75 **giảm** 65,01 → 63,26, **p = 0,005** · recall chẩn đoán 91,1 % (bent 77,3 % thấp nhất; spaced nhiều lỗi nhất, báo nhầm trên vân sợi bình thường) · RTX 3090 24 GB, 640 px, batch 16, 250 epoch.
| | Giống LineVue / dự án | Khác |
|---|---|---|
| Dữ liệu | cùng CableInspect-AD; đếm **3.864 box** — khớp số V0 của ta; bài giải thích 6.023 của bài gốc là "thống kê khác", không tương đương | chỉ ảnh phòng thí nghiệm + RF100; **không** có ảnh ngoài trời / robot như LineVue |
| Model | họ DETR thời gian thực (LineVue: RF-DETR Small là lõi) | RT-DETR; sửa kiến trúc là đóng góp chính |
| Lớp khó / mất cân bằng | spaced 1.309 vs bent 163 — "giới hạn quan trọng"; bent / long scratch / spaced yếu (Hydro EXP-010: bent 0,00, long scratch 0,18) | **không** cân bằng lớp (không lấy mẫu lại / trọng số) |
| Báo nhầm | trên **vân sợi bình thường** — giống nháp LineVue rơi vào **rãnh tối giữa sợi** (RPT-034) | — |
| Đánh giá | nhiều seed + kiểm ghép cặp, AP theo lớp, IoU chặt, phân tích lỗi theo lớp (ta: ≥ 3 seed, theo lớp, IoU 0,3 + diện tích) | thước mAP@0,5 (ta: R@10 / F1 @ IoU 0,3); **chia ngẫu nhiên theo ảnh 70 / 20 / 10** — mỗi lỗi Hydro có 12–17 khung → **nghi rò rỉ** (V3; bài không nói); ta chia theo **lỗi vật lý** + vùng đệm |
| Zero-shot / prompt | — | **không zero-shot, không prompt / VLM** (V1: bài tự ghi RF100 là *"rather than zero-shot cross-dataset generalization"*; tìm "prompt / VLM / CLIP / vision-language / open-vocabulary" trong toàn văn: 0 lần) → chỉ so được với **Stage 2** LineVue, không giải bài toán cold start |
**Dấu hiệu rò rỉ (V3):** YOLOv11n trong bài mAP@0,5 84,1; ở Auto_Label với chia theo lỗi vật lý YOLO11n chỉ P 51 / R 75 (AP 0,68 @ IoU 0,3), RF-DETR val ~80–83 tụt còn 68 trên test → **không so con số 92 % với số của dự án**.
**Đánh giá khả năng thử cho LineVue mới:**
| Điểm | Thực tế | Mức |
|---|---|---|
| Code DCGD-RTDETR | **không công bố** — *"available from the corresponding author upon reasonable request"* (tr. 22); muốn dùng phải xin hoặc tự viết lại 3 module | V1 |
| RT-DETR gốc | có trong `ultralytics` 8.4.102 trên máy — **AGPL-3.0** (lý do Auto_Label không dùng YOLO cho sản phẩm); bản của tác giả RT-DETR được cho là Apache-2.0 — **chưa kiểm** | V0 / V2 |
| Phần cứng | máy RTX 2060 **6 GB**; RT-DETR R18 ~20 M tham số có thể chạy với batch nhỏ — **chưa đo** | V0 / V3 |
| Lợi kỳ vọng | **thấp**: +1,07 không ý nghĩa, IoU chặt kém hơn; nút thắt LineVue là **xếp hạng nháp + dữ liệu** (88 % vết có nháp khớp, 31 % trong top-10 — RPT-034), không phải kiến trúc; Auto_Label đổi model (Medium, 768 px, YOLO, gộp) không lợi (CAL-RES-030) | V0 / V1 |
| Thay được gì | chỉ detector **Stage 2**; không thay Stage 0 zero-shot | V1 |
**→ Đề xuất:** **không ưu tiên**, giữ RF-DETR làm lõi. Nếu Andy muốn thêm bằng chứng: **nhánh đối chứng tuỳ chọn RT-DETR R18 gốc**, chạy **sau CT-096 + N0** (§5.2), cùng ô dải cáp, cùng dữ liệu, cùng thước VALID / E2, cùng luật thắng §5.1; 0 USD; thời gian đo 1 epoch trước. **Chỉ khi RT-DETR thắng RF-DETR** mới kiểm licence bản gốc + xin code DCGD. **Lấy ngay (không tốn):** theo dõi thêm **AP / recall ở IoU chặt** và **phân tích lỗi theo lớp** (đặc biệt báo nhầm trên vân sợi) trong báo cáo thí nghiệm.

### 10.6 Khảo sát `D:\Auto_Label\data\raw` — cách cân bằng và tăng số lượng (Andy #2063)
**Cách làm:** chỉ đọc (L3), script [scripts/survey_auto_label_raw.py](scripts/survey_auto_label_raw.py) → [results/auto_label_raw_survey.json](results/auto_label_raw_survey.json) (V0); xem mẫu 4 box ngẫu nhiên / lớp bằng [scripts/fig_dataset_ngoai.py](scripts/fig_dataset_ngoai.py) → Hình 7 (V2 — nhìn bằng mắt). "Ảnh gốc" = tên ảnh sau khi bỏ hậu tố tăng mẫu Roboflow `.rf.<hash>` (các bản tăng mẫu của cùng ảnh **phải đi cùng một tập**, không thì rò rỉ). CableInspect-AD và 22 thư mục `_…` (bản dẫn xuất thí nghiệm cũ) không tính.
**Bảng các bộ (V0 đếm · licence từ README của bộ):**
| Bộ | Ảnh xuất / ảnh gốc | Lớp (box · ảnh gốc có lớp) | Box chiếm ảnh (trung vị) | Licence | Nhìn mẫu (V2, Hình 7) | Dùng cho lớp v1.6 |
|---|---|---|---|---|---|---|
| **transmission-line.v3i** (james-hif1g) | 1.185 / **493** | `Defect` 2.798 · 493 | 1,1 % (box nhỏ) | CC BY 4.0 | **dây nhôm bện trên không, cận cảnh**; trộn nhiều dạng trong 1 lớp: sợi đứt / chĩa ra, sợi bung, **mảng trắng bong trên nền đen** | **cao nhất** — vẽ lại tách thành `damage` (broken) · `bird_caging` · **`corrosion` / `discolouration`** (mảng trắng — V3, Andy xác nhận) |
| **high-voltage-transmission-lines.v1i** | 1.278 / **490** | `Moderate_condition_Stains` 400 · 400 · `Out_of_use_Cracks` 86 · 78 · `Metal_Cable` 404 · 400 | 12–25 % (box ôm **cả đoạn dây**) | CC BY 4.0 | "Stains": dây nằm trên đất, box cả dây, **4 mẫu gần như cùng một ảnh**; "Cracks": thực ra là **sợi đứt chĩa ra / bung** trên nền xanh dương — **không phải nứt** | nhãn **cấp ảnh** → phải vẽ lại; "Cracks" → `damage` / `bird_caging` (78 ảnh); "Stains" → `discolouration` / `surface_dirt` **chỉ khi** vẽ lại thấy vết |
| **Wire Rope Defects.v1i** | 16.524 / **3.396** | broken_wire 12.815 · 1.460 · wear 6.525 · 496 · mechanical_damage 4.182 · 634 · **bird_caging 661 · 550** · kink 396 · 392 · unknown 745 · 492 | 1–6 % | MIT | **cáp thép** (cẩu), ảnh xám, nhiều ảnh có **nhiễu muối tiêu** (tăng mẫu sẵn); 46 % gần trùng (CAL-PLN-004) | hình học sợi đứt / bung: `bird_caging` (550 ảnh) · `damage` · `wear` — **khác vật liệu**, chỉ làm nguồn phụ, cân trọng số thấp |
| araz.v1i (YOLO) | 1.980 / 1.676 | broken_cable 2.023 | — | CC BY 4.0 | ảnh toàn cảnh, xa (CAL-PLN-004) | thấp — hợp miền **drone** (dataset riêng) |
| kinectrics_general_sector2 / in-pipe-corrosion-and-cracks-3 | 1.777 / 409 | Corrosion 3.143 · 150 · crack 817 · 259 | 5–8 % | CC BY 4.0 | **lòng ống** gỉ nâu-cam | **không phải dây** — chỉ tham khảo vân gỉ cho `corrosion` (V3) |
| … / Corrosion_detection-1 | 279 / 93 | Pitting 1.227 · Galvanic 471 · Crevice 402 · SCC 114 · Non corroded 534 | ~1 % | CC BY 4.0 | bề mặt kim loại | như trên |
| … / Pipe-Inspection-1 · Pipe-defects-5 | 348 / 153 · 92 / 57 | crack 175 / 122 · rust 115 · void 115 · hole 335 · rupture 115 | — | CC BY 4.0 | **vết nứt mối hàn / bê tông** | **không phải dây** — không dùng cho `cracking` của dây |
**Đọc (V2 / V3):**
1. **Không bộ nào có nhãn đúng nghĩa `cracking` / `corrosion` / `discolouration` trên dây dẫn.** "Cracks" của high-voltage-lines là sợi đứt; corrosion / crack của kinectrics_general_sector2 là **ống / kim loại khác**.
2. **Nguồn gần miền nhất là `transmission-line.v3i`** (493 ảnh gốc dây nhôm bện ngoài trời, cận cảnh) — nhưng 1 lớp `Defect` trộn nhiều dạng → **phải vẽ lại theo v1.6** mới dùng được; mảng trắng bong là ứng viên duy nhất cho `corrosion` / `discolouration` (V3).
3. Nhãn **cấp ảnh** (box ôm cả dây — high-voltage-lines) **không dùng trực tiếp** cho detector vết.
4. Roboflow xuất **ảnh tăng mẫu sẵn** (×2,4–4,9) → luôn chia theo **ảnh gốc**; Wire Rope có nhiễu muối tiêu, 46 % gần trùng → lọc trùng trước.
**Cân bằng + tăng số lượng — đề xuất theo lớp (đơn vị: lỗi vật lý cho Hydro; ảnh gốc cho bộ ngoài vì không có mã lỗi):**
| Lớp v1.6 | Hiện có | Nguồn tăng (V0 số · V2 nhận định) | Cách | Ưu tiên |
|---|---|---|---|---|
| `damage` | Hydro 59 lỗi · LineVue 533 box / 159 ảnh | transmission-line (sợi đứt) · high-voltage "Cracks" 78 ảnh · Wire Rope broken_wire 1.460 ảnh / mechanical_damage 634 | **đã đủ** — chỉ thêm để đa dạng miền; **không** thêm Wire Rope nhiều (lệch vật liệu) | thấp |
| `wear` | Hydro 24 lỗi · LineVue 337 box | Wire Rope wear 496 ảnh (thép) | đủ; Hydro sát ngưỡng → lấy mẫu lặp lớp | thấp |
| `bird_caging` | Hydro 88 lỗi · LineVue 0 | transmission-line (sợi bung) · high-voltage "Cracks" · Wire Rope bird_caging **550 ảnh** | đủ nhờ Hydro; thêm ảnh **dây nhôm ngoài trời** (transmission-line / high-voltage) để có mẫu **ngoài phòng thí nghiệm** | vừa |
| `overheating` | Hydro 17 lỗi (sát) · LineVue welded 16 ảnh (chờ xem) | transmission-line (sợi cháy / chảy — **chưa chắc**, cần xem) | quy đổi welded LineVue (Andy xem bảng crop RPT-035 A3) + lấy mẫu lặp; tìm trong transmission-line khi vẽ lại | vừa |
| `corrosion` | **0** | transmission-line mảng trắng (V3) · vân gỉ ống (khác vật thể) | **vẽ lại transmission-line** (Andy xác nhận mảng trắng là gì) + đào ~2.000 ảnh LineVue chưa xét (RPT-035 R3) | **cao** |
| `discolouration` | Hydro 0 · LineVue 19 (chờ) | transmission-line (V3) · high-voltage "Stains" (cấp ảnh, gần trùng) | như corrosion; "Stains" chỉ khi vẽ lại thấy vết | **cao** |
| `cracking` | **0** | **không có nguồn dây** trong kho | đào LineVue chưa xét + tìm dataset mới (từ khoá REF-007) + hỏi Kinectrics; có thể **không thấy được** ở độ phân giải hiện tại (RPT-035) → để `INSUFFICIENT_CLASS_EVIDENCE` | cao (nhưng có thể không giải được) |
**Thứ tự đề xuất (mỗi bước một thí nghiệm có luật thắng — §5.1):**
1. **Chép vào LVL** (Andy duyệt — QĐ chép dữ liệu, L4): `transmission-line.v3i` + `high-voltage-transmission-lines.v1i` → `data/raw/` + thẻ DS mới (licence CC BY 4.0, sha256, ảnh gốc / tăng mẫu).
2. **Andy xem ~40 ảnh mẫu** transmission-line (mảng trắng / sợi cháy) → quyết lớp v1.6 cho từng dạng.
3. **Vẽ lại** theo v1.6 ở CVAT (danh sách lớp cố định), **chỉ ảnh gốc**; nháp từ RF-DETR nền (P4) để giảm công — giờ Andy **đo, không ước** (CA-067).
4. **Đào ảnh LineVue chưa xét** (RPT-035 R3: máy xếp hạng ứng viên cho lớp thiếu, Andy xem top 30 / lớp).
5. Trộn khi train: **≤ 3 khung / lỗi vật lý** (Hydro) · **ảnh gốc** (bộ ngoài) · lấy mẫu lặp lớp hiếm · trọng số nguồn: LineVue > Hydro > dây nhôm ngoài > cáp thép.
6. Wire Rope / ống chỉ thêm nếu bước 1–5 vẫn thiếu và thí nghiệm cho thấy có lợi.
![Hình 7](figs/fig7_dataset_ngoai.png)

### 10.7 Khảo sát `C:\Users\PC\Downloads\NewData` — cách cân bằng và tăng số lượng (Andy #2064)
**Cách làm:** dữ liệu tải về = **không tin cậy** → chỉ đọc, **không giải nén** (đọc zip trực tiếp), **không chạy** `.py` / `.ipynb` trong bộ, **không nạp** `.cache` (pickle); Python chạy `-I`, script ở repo: [scripts/survey_newdata.py](scripts/survey_newdata.py) → [results/newdata_survey.json](results/newdata_survey.json) (V0) · [scripts/check_cable_damage_overlap.py](scripts/check_cable_damage_overlap.py) (trùng ảnh / trùng box, V0) · [scripts/fig_newdata.py](scripts/fig_newdata.py) → Hình 8 (V2 nhìn mẫu). Tổng 1,6 GB: 5 zip + 2 thư mục.
| Bộ | Ảnh xuất / ảnh gốc | Lớp (box · ảnh gốc) | Licence | Nhìn mẫu (V2, Hình 8) | Dùng cho v1.6 |
|---|---|---|---|---|---|
| **cable damage.v1i** (RF100 Cable Damage — bộ kiểm ngoài của bài Sensors [N13]) | 1.318 / 1.318 | `break` 822 · 767 · **`thunderbolt` 690 · 584** | CC BY 4.0 | dây bện cận cảnh, nền trơn; **thunderbolt = vết hồ quang / sét: kim loại chảy, hạt đông, cháy đen**; break = sợi đứt chĩa ra | **`overheating`** (thunderbolt) — **lớp đang sát ngưỡng** · `damage` / `bird_caging` (break) |
| **cable-damage-algo.v1i** | 2.000 / 1.932 | `break` 1.182 · 906 · `heat_damage` 1.182 · 892 · `wear` 1.182 · 198 | CC BY 4.0 | **chứa trọn** `cable damage` (1.318 / 1.318 ảnh gốc chung, V0) + 614 ảnh 640 × 640; heat_damage giống thunderbolt; **"wear": box nằm trên sợi trông lành, ảnh cáp thép** — 3 lớp **đúng bằng nhau 1.182 box** (mỗi box một lớp, V0) → nghi nhãn sinh tự động / cân giả | `overheating` (heat_damage) · `damage`; **không dùng "wear"** khi chưa xem lại |
| cable-damage-fsod-clca.v1i | 173 / 173 | break 104 · thunderbolt 94 | MIT | — | **trùng hoàn toàn** `cable damage` (173 / 173, V0) — **bỏ** |
| araz.v1i (zip) | 1.980 / 1.676 | broken_cable 2.023 | CC BY 4.0 | — | **trùng hoàn toàn** bản trong Auto_Label (1.676 / 1.676 ảnh gốc, V0) — không mới |
| High voltage transmission lines.v1i (zip) | 1.278 / 490 | như §10.6 | CC BY 4.0 | — | **trùng hoàn toàn** bản trong Auto_Label (490 / 490, V0) — không mới |
| **MulticableData = MPCD** (PowerLine-MTYOLO, *Drones* 2025, 9, 505 [N14]) | 1.871 ảnh 640 × 640 | **broken strand** 1.906 box (1.871 ảnh) + **mask cáp** 2.501 (seg) — YOLO txt | bài báo CC BY 4.0; dữ liệu + code công bố trên GitHub `phd-benel/PowerLine-MTYOLO` (bài ghi, V1) — **licence của repo chưa kiểm** | **ảnh drone / chụp xa**, dây mảnh trên nền trời / cây; gộp 5 bộ Roboflow (Daydantuacaothe1 1.820 · …), đã lọc trùng giữa các nguồn (V1 bảng 1) | **miền drone** → dataset riêng (RPT-035 #1971), không trộn vào robot; mask cáp có thể dùng thử cho S0 / S2 |
| furnas_dataset_v0.07 (PTL-AI Furnas) | 6.295 ảnh (6.289 có nhãn), 1280 × 720 | insulator ok / nok / unk 12.548 · stockbridge 3.045 · spacer 1.139 · baliser 705 · bird_nest 371 | **chưa kiểm** | ảnh drone **linh kiện** đường dây | **không có lớp lỗi dây** → không dùng cho 7 tham số |
**Đọc (V0 / V2):**
1. **Giá trị lớn nhất: `thunderbolt` / `heat_damage` lấp `overheating`** (Hydro chỉ 17 lỗi vật lý): +584 ảnh gốc (cable damage) hoặc +892 (algo, gồm cả 584 đó). Nhìn mẫu khớp định nghĩa Phụ lục A `overheating` (chảy / hạt kim loại / bắn toé) — V2, Andy xác nhận.
2. **Trùng nhiều:** fsod-clca ⊂ cable damage ⊂ cable-damage-algo; araz + high-voltage = bản đã có. Chỉ lấy **cable-damage-algo** (bao trùm) **hoặc** cable damage (nhãn gốc RF100, sạch hơn) — đề xuất **cable damage** làm chính, phần 614 ảnh thêm của algo chỉ dùng sau khi xem lại nhãn.
3. **Rủi ro cùng-vết nhiều khung:** 568 ảnh 1920 × 1080 trong cable damage có thể là **khung video** cùng một vết (chưa kiểm) → phải **lọc gần trùng** (DINOv2 như FID-102 / EXP-008 Auto_Label) và đếm "vết độc lập" trước khi tính cân bằng.
4. **Vẫn không có `cracking`, `corrosion`, `discolouration`.**
5. Ghi chú: 2 hình `LVL-REF-004/figs/drones-09-00505-g001.png` / `g009.png` (Andy đặt, CHỜ ANDY ở WORKING_ON) có tên trùng bài MPCD này → nhiều khả năng lấy từ PDF `drones-09-00505.pdf` (V3).
**Cập nhật bảng cân bằng §10.3 / §10.6 cho `overheating`:** Hydro 17 lỗi · LineVue welded 16 ảnh (chờ) · **+ cable damage thunderbolt 690 box / 584 ảnh gốc** (trước lọc gần trùng) → **từ "sát" thành "đủ"** nếu sau lọc trùng còn ≥ 20–30 vết độc lập (V3 — chưa đo).
**→ Đã gom về LVL 28/10 (QĐ 163, Andy #2065 "Gom về LVL" + "all nếu cần dùng"):** `data/raw/` ngoài git, sao chép (giữ nguồn), kiểm lại số ảnh khớp khảo sát (V0): **LVL-DS-003** `rf100_cable_damage` 1.318 ảnh · **DS-004** `cable_damage_algo` 2.000 · **DS-005** `transmission_line_v3i` 1.185 · **DS-006** `hv_transmission_lines_v1i` 1.278 · **DS-007** `mpcd_multicable` 1.871 (bỏ 4 `.cache`) — tổng ~464 MB; script [scripts/gom_dataset_ngoai.py](../../../../scripts/gom_dataset_ngoai.py). Không chép: fsod-clca · araz · Furnas · bộ ống · Wire Rope.
**Thứ tự đề xuất (bổ sung §10.6):** (a) ✅ XONG (trên) — ~~Andy duyệt~~ **chép `cable damage.v1i.coco.zip` (+ `cable-damage-algo`) vào LVL** `data/raw/` + thẻ DS (CC BY 4.0, ghi nguồn RF100 / Roboflow) — L4 · (b) lọc gần trùng + đếm vết độc lập · (c) Andy xem ~40 mẫu thunderbolt / heat_damage + 20 mẫu "wear" algo → chốt quy đổi · (d) quy đổi nhãn sang v1.6 (thunderbolt / heat_damage → `overheating`; break → `damage` broken / `bird_caging` theo hình) — **box có sẵn, không phải vẽ lại từ đầu** · (e) MPCD giữ cho dự án drone; Furnas không dùng.
![Hình 8](figs/fig8_newdata.png)

### 10.8 Bảng tổng kết dataset cuối cùng — theo lớp + gold / validation (Andy #2066)
Số V0 đếm từ tệp bằng [scripts/tong_ket_dataset.py](scripts/tong_ket_dataset.py) → [results/dataset_tong_ket.json](results/dataset_tong_ket.json) (28/10); số gold LineVue từ `projects/linevue/data/LINEVUE_DATA_TABLE.xlsx` sheet `Lop_loi` (bản chụp CVAT 20261027T1500Z) + RPT-035 §6.2; gold Hydro từ LVL-DS-001. Quy đổi lớp = bảng §3.3 (Class Card v1.6 **DRAFT** — chưa duyệt).

#### A. Kho train theo lớp v1.6 (box · ảnh; Hydro thêm lỗi vật lý)
| Lớp v1.6 | Hydro DS-001 (lỗi · ảnh · box) | LineVue DS-002 (box · ảnh) | DS-003 RF100 (box · ảnh) | DS-004 algo — **chỉ phần ngoài DS-003** | DS-005 / 006 (chờ vẽ lại) | Dùng được ngay (box) | Tình trạng |
|---|---|---|---|---|---|---|---|
| `overheating` | 17 · 288 · 288 | (welded 27 · 16 — chờ Andy xem) | **thunderbolt 690 · 584** | **heat_damage 452 · 307** | — | **1.430** (chưa lọc gần trùng) | **đủ** nếu sau lọc trùng còn ≥ 20–30 vết độc lập (chưa đo) |
| `cracking` | 0 | 0 | 0 | 0 | — | **0** | **thiếu hẳn** |
| `damage` | 59 · 723 · 783 | crushed 533 · 159 | (break 822 · 767 — chờ xem damage / bird_caging) | (break 325 · 138 — chờ xem) | DS-006 Cracks 86 · 78 (cấp ảnh) · DS-005 phần sợi đứt | **1.316** (+ break 1.147 chờ) | **đủ** |
| `wear` | 24 · 419 · 515 | long_scratch 337 · 127 | — | (wear 1.182 · 198 — **nghi, không dùng**) | — | **852** | **đủ** (Hydro sát ngưỡng lỗi) |
| `corrosion` | 0 | 0 | 0 | 0 | DS-005 mảng trắng? (V3) | **0** | **thiếu hẳn** |
| `discolouration` | 0 (Hydro coi không lỗi) | (19 · 19 chờ) | 0 | 0 | DS-006 Stains 400 · 400 (cấp ảnh, gần trùng) · DS-005? | **0** | **thiếu** |
| `bird_caging` | **88 · 1.378 · 1.668** | 0 | (trong break) | (trong break) | DS-006 Cracks | **1.668** (chỉ phòng thí nghiệm) | **đủ** — thiếu mẫu ngoài trời |
| phụ `surface_dirt` / `foreign_material` | deposit 39 · 542 · 610 (chờ xem) | mold 269 · 71 (+ deposit 130 · 55 chờ) | — | — | — | 269 | lớp phụ |
| phụ `shadow` | 0 | 55 · 45 | — | — | — | 55 | lớp phụ |
| chưa quy đổi | — | deposit 130 · welded 27 · discoloration 19 · other 66 = **242** | — | — | DS-005 `Defect` **2.798 · 493** | — | chờ Andy xem bảng crop (RPT-035 A3) / vẽ lại |
| **Cộng** | **193 lỗi · 2.639 ảnh có lỗi · 3.864 box** | **1.436 box · 212 ảnh** | **1.512 · 1.318** | **1.959 · 614** ảnh riêng | DS-005 2.798 · DS-006 486 | | |
Ngoài bảng: **DS-007 MPCD** 1.906 box sợi đứt · 1.871 ảnh **drone** — dataset riêng, không trộn.

#### B. Gold / validation — có gì, vai trò, đã đọc chưa
| Bộ | Nguồn | Ảnh | Vết / box | Theo lớp (v1.5; → v1.6: crushed = `damage`, long_scratch = `wear`, mold / shadow = phụ) | Vai trò | Trạng thái |
|---|---|---|---|---|---|---|
| **VALID v1** (`splits/valid_selection_v1.json` sha `52f1a1e1…`) | LineVue, 3 video (inspection_15 · 22 · 29) | 15 | 172 vết (+ 4 shadow) | crushed 64 · long_scratch 37 · mold 60 · deposit 10 · khác 1 | **gold-dev** — chọn cấu hình vòng 2, kiểm chéo E2 | dùng nhiều lần → lạc quan; **VALID v2** (+7 vết E3, sửa box e3_011) **chờ CT-096** |
| **I-gold v1** (task 45; `splits/igold_v1.json` sha `95022e2b…`) | LineVue `inspection_14`, **vẽ mù** | 30 | 138 box = 113 vết + 25 shadow | crushed 64 · long_scratch 44 · mold 3 · deposit 1 · discoloration 1 | **gold quyết định** giữ / bỏ model (ô 16 — FID-019; sổ ứng viên, `max_reads` 3) | không train, không làm ảnh mẫu |
| **GT3 v1.3** (task 40; `gt3_v1_3.json` sha `d4150b19…`) | LineVue 13 video | 24 | 262 box = 255 vết + 7 shadow | crushed 66 · long_scratch 45 · mold 82 · deposit 46 · other 9 · discoloration 4 · welded 3 | thước độc lập | **đã đọc một lần** (EXP-056 chính thức) → từ nay chỉ mô tả |
| gold_dev50 GT2 | LineVue | 50 | 247 box | crushed 73 · long_scratch 56 · deposit 12 · welded 3 · other 44 · chưa gán lớp 59 | thước dev cũ | vẽ trước QĐ 125 (deposit lẫn mốc) — chỉ tham khảo |
| **handover50_v2** (`handover/handover50_v2.json` sha `c8143a54…`) | LineVue `inspection_14`, 16 khối | 50 | chưa vẽ | — | **test bàn giao một lần** (EXP-060 / D7) | khoá |
| **Hydro G-579** (val) | DS-001, chia theo lỗi vật lý | 579 khung (243 sạch) | — | khung theo lớp: spaced 128 · deposit 75 · crushed 68 · welded 56 · long scratch 43 · broken 38 · bent 10 | **gold-dev Hydro** (đề xuất §10.2) | đã dùng ở EXP-001…010 |
| **Hydro G-bal** (val + test) | DS-001, cân lớp | 442 khung (60 sạch; 237 val + 205 test) | — | spaced 140 · broken 89 · crushed 87 · bent 76 · deposit 76 · welded 61 · long scratch 60 | **gold-lock Hydro** (phần test 205 — đề xuất, Q9) | phần test chưa đọc ở LVL |
| DS-003…007 | Roboflow / bài báo | — | — | — | **không có gold** (chia sẵn của Roboflow, có ảnh tăng mẫu, không phải chuyên gia) → chỉ train; nếu cần kiểm `overheating` ngoài phòng thí nghiệm: **giữ riêng** một phần DS-003 theo ảnh gốc sau lọc trùng (đề xuất) | — |

#### C. Lớp nào đo được trên gold nào (ngưỡng tối thiểu ≥ 10 vết — CAL-RES-033 / FID-018, V3)
| Lớp v1.6 | Gold LineVue (VALID · I-gold · GT3) | Gold Hydro | Kết luận |
|---|---|---|---|
| `damage` | 64 · 64 · 66 ✅ | ✅ | đo được trên cả hai |
| `wear` | 37 · 44 · 45 ✅ | ✅ (lỗi vật lý val ít — CAL: 1–7 / lớp) | đo được |
| `overheating` | 0 · 0 · 3 (welded) ❌ | welded 56 khung G-579 (17 lỗi tổng) ⚠️ | chỉ đo trên Hydro + phần giữ riêng DS-003 |
| `bird_caging` | 0 ❌ | spaced 128 + broken (extracted) ✅ | chỉ đo trên Hydro |
| `discolouration` | 0 · 1 · 4 ❌ | 0 ❌ | **không đo được** → `INSUFFICIENT_CLASS_EVIDENCE` |
| `cracking` | 0 ❌ | 0 ❌ | **không đo được** |
| `corrosion` | 0 ❌ | 0 ❌ | **không đo được** |
| phụ (mold / shadow) | 60 · 3 · 82 / 4 · 25 · 7 | — | vùng bỏ qua khi chấm chỉ số chính (QĐ 158 / 160) |
**Đọc:** sau gom dữ liệu, **4 / 7 tham số có kho train** (damage · wear · bird_caging · overheating), nhưng **chỉ 2 / 7 đo được trên gold LineVue** (damage · wear); bird_caging + overheating chỉ đo được trên Hydro / dữ liệu ngoài; **3 / 7 (cracking · corrosion · discolouration) chưa có cả dữ liệu lẫn gold**. Việc tiếp để gold đủ: (1) CT-096 VALID v2 · (2) lọc gần trùng DS-003 / DS-004 + giữ riêng phần kiểm `overheating` · (3) vẽ lại DS-005 + đào LineVue chưa xét (RPT-035 R3) cho 3 lớp trống · (4) Andy chốt Q9 (gold-lock Hydro).

## 11. Chắt lọc tối ưu từ báo cáo Auto_Label + LineVue_Label mới nhất → đưa vào đề bài (Andy #2059 mục 7)
Đã đọc (V0): Auto_Label **CAL-RPT-025** (lưu đồ A / B, Δ1–Δ18) · **CAL-RES-030** (đã thử gì để tăng F1) · **CAL-RES-033** (yếu tố train hiệu quả) · CAL-EXP-081 / 082 · LVL **RPT-033** (sau EXP-056) · **RPT-034** (D9 + nháp) · **RPT-035** (khảo sát giai đoạn mới) · RPT-032.
| # | Tối ưu | Bằng chứng | Nguồn | Đưa vào đề bài |
|---|---|---|---|---|
| T1 | **Nhãn box đúng góc xoay** | bỏ góc xoay: F1 sai 2,5 điểm | CAL-RES-033 | Dữ liệu: đọc box xoay → khung bao, cắt theo ảnh |
| T2 | **Chia + đếm theo lỗi vật lý / sự kiện**, vùng đệm khung, chặn ảnh gần trùng | 959 cặp gần trùng Hydro; rò rỉ khi chia theo khung (CA-119 CAL); QĐ 149 LVL | CAL-RPT-022 · FID-102 · QĐ 149 | Dữ liệu + đánh giá |
| T3 | **Validation đủ lớn**: ≥ 10 lỗi / lớp hoặc kiểm chéo theo cáp / video, KTC theo lỗi; ≥ 3 seed; luật chọn checkpoint cố định; đổi một yếu tố mỗi lần | dao động seed / checkpoint ~3 điểm | CAL-RES-033 · EXP-080 / 081 · E2 LVL | Đánh giá |
| T4 | **Số lỗi vật lý mới quan trọng hơn số ảnh** | đường học 72,6 → 80,6 theo 9 → 128 lỗi | CAL-RES-030 | Dữ liệu: mục tiêu theo lỗi vật lý / lớp |
| T5 | **Thước kép**: luật chạm **kèm** IoU 0,3 + diện tích nháp / vết ≤ × 2 + FP / ảnh; báo **theo lớp, theo mức, theo cỡ dây** | luật chạm thưởng box to × 4,6–6,3 | RPT-033 B2 | Tiêu chí chấp nhận |
| T6 | **Gold-dev / gold-lock**, gold vẽ mù, đọc gold có sổ (max_reads 3) | chấm lặp biến gold thành tập chọn | CAL Δ3 · QĐ 149 / 151 | Gold |
| T7 | **Zero-shot = cold start nhiều làn chọn theo lớp; RF-DETR train = lõi**; PASS mạnh few-shot → vào thẳng Stage 2 | ×9 (EXP-010); 44 box / lớp ≈ GPT-6 | CAL Δ6 / Δ8 · EXP-010 | Công nghệ |
| T8 | **Ô dải cáp (R1-tile)** cho detector | R1-tile R IoU 0,31 vs cả ảnh 0,17 | RPT-033 A | Công nghệ |
| T9 | **Xếp hạng lại nháp** trước khi thêm model | 88 % vết có nháp khớp, 31 % trong top-10 | RPT-034 §2.1 | Công nghệ (E4) |
| T10 | **Mask theo nhóm hình dạng**: SAM 3 / SAM 2 cho lớp khối; **vết mảnh dài không tự động** (người vẽ / model train); ghép box ↔ mask theo điểm ảnh | SAM hỏng vết mảnh (IoU ~0,33); ghép theo điểm ảnh 0,42 → 0,61 | CAL-RPT-025 §4 · CAL FID-211 | Công nghệ (mask) |
| T11 | **Danh sách lớp cố định trong CVAT**, không đầu tư gọi tên lúc này | top-3 ảnh mẫu 0,83 < danh sách cố định 0,97 | RPT-034 §2.2 · QĐ 157 | Công cụ gán |
| T12 | **Lớp phụ** (bẩn / mốc / bóng) không tính chỉ số chính | mold khó, ngành không coi là hư hại | QĐ 158 / 160 | Chuẩn lớp |
| T13 | **Thước quyết định deploy = giờ công** sửa nháp vs vẽ tay | Andy: nháp làm chậm hơn vẽ tay (EXP-040) | QĐ 117 · RPT-034 · D3 / D4 | Tiêu chí chấp nhận |
| T14 | **Deploy 2 mức**: nội bộ (người duyệt 100 %) → khách | GPT T15 | QĐ 154 | Kế hoạch |
| T15 | **Train lại khi đủ N hoặc tỉ lệ sửa tăng**; giữ model khi **không lớp nào tụt**; điểm dừng; gói bàn giao (mask + OBB + lineage + model + bảng chấm) | Δ13–Δ17 (V3 — chưa đo) | CAL-RPT-025 | Quy trình (đo trên Hydro trước) |
| T16 | **Thư mục khách anomaly / good không làm thước** | "good" 90 % có vết | RPT-035 §6.3 | Dữ liệu |
| T17 | **Chuẩn hoá ảnh S1–S5** + phân tầng cỡ dây | sợi lệch 2 lần; dải robot 6–45 mm | §2c–§2d | Dữ liệu |
| T18 | **Danh sách "không làm"** (đã âm tính): Medium · 768 px · SAHI · gộp YOLO · xoay / độ sáng / copy-paste tổng hợp · ngưỡng riêng box dài · hard-negative bóng · kho ảnh lành · lọc box cả dải · GPT chia đoạn | mỗi mục có số | CAL-RES-030 · RPT-033 B6 | Phạm vi (để không lặp lại) |

### 11.1 Đề bài v2 (đề xuất — một trang, chờ Andy duyệt rồi đưa vào SRS)
- **Mục tiêu:** công cụ **tự động gán nhãn** vết hư hại **dây dẫn cao thế** cho Kinectrics LineVue — nháp box + mask để **người sửa nhanh hơn vẽ tay**, rồi model riêng tự cải thiện qua vòng gán nhãn (slide James).
- **Lớp:** 7 tham số Kinectrics (overheating · cracking · damage · wear · corrosion · discolouration · bird caging) + lớp phụ (bẩn / vật lạ / bóng / bỏ qua); định nghĩa + mức theo **bề rộng sợi** chuẩn Hydro-Québec (Phụ lục A).
- **Dữ liệu:** **toàn bộ Hydro CableInspect-AD (giấy phép Kinectrics, QĐ 161)** + LineVue + dataset ngoài chỉ để lấp lớp trống; **mọi cỡ dây 6–45 mm**; chuẩn ảnh S1–S5; chia theo lỗi vật lý / sự kiện; cân bằng theo lỗi vật lý.
- **Quy trình:** lưu đồ LineVue (định nghĩa lớp → gold → Stage 0 zero-shot nhiều làn → Stage 1 người sửa → Stage 2 RF-DETR → train lại khi đến hạn, giữ nếu tốt hơn trên gold).
- **Công nghệ:** RF-DETR Small ô dải cáp (lõi, Apache-2.0) · zero-shot GPT / Qwen / SAM 3 chỉ cho cold start · mask theo nhóm hình dạng · CVAT danh sách lớp cố định.
- **Thước & chấp nhận:** gold chuẩn Hydro (gold-dev / gold-lock), R / P / F1 @ IoU 0,3 + diện tích + FP / ảnh, theo lớp / mức / cỡ dây; **giờ công sửa nháp < vẽ tay**; ≥ 3 seed; luật ghi trước.
- **Không làm:** danh sách T18.

## 12. Nguồn (Andy: "tìm nguồn làm báo cáo ghi vào báo cáo")
| Mã | Nguồn | Dùng cho | Mức |
|---|---|---|---|
| N1 | Arodi, Luck, Bedwani, Zaimi, Li, Pouliot, Beaudry, Marceau Caron (Mila + IREQ Hydro-Québec), **CableInspect-AD: An Expert-Annotated Anomaly Detection Dataset**, NeurIPS 2024 Datasets & Benchmarks — [arXiv 2409.20353](https://arxiv.org/abs/2409.20353) (PDF tại `docs/records/references/LVL-REF-004/goc/01_CableInspect-AD_arXiv2409.20353.pdf`); trang dự án [mila-iqia.github.io/cableinspect-ad](https://mila-iqia.github.io/cableinspect-ad) | §1, §2d, §3: cách chụp, nền xanh, Table S1, phụ lục C (vết mòn tự nhiên không tính), phụ lục F (bỏ nền / cropped) | V1 (đọc PDF trong phiên) |
| N2 | Hydro-Québec, **Images of defects on electrical conductors** (open data) — [hydroquebec.com/documents-data/open-data/images-defects-electrical-conductor](https://www.hydroquebec.com/documents-data/open-data/images-defects-electrical-conductor/) | "Three typical cables of our transmission lines were altered"; cơ cấu điều khiển ánh sáng, vị trí, hướng camera; licence ghi CC-BY-NC 4.0 | V1 (đọc trang 27/10) |
| N3 | **ASTM B232 / B232M** — Concentric-Lay-Stranded Aluminum Conductors, Coated-Steel Reinforced (ACSR); bảng 1 bản **1999** qua bản sao [luminoindustries.com …ASTM-B-232-B-232M-99.pdf](https://luminoindustries.com/wp-content/uploads/2024/04/ASTM-B-232-B-232M-99.pdf); trang chuẩn bản 2017: [standards.iteh.ai](https://cdn.standards.iteh.ai/samples/98121/fb6aa0bd4cdc4702a1484b9c687a93c6/ASTM-B232-B232M-17.pdf) | §2b bảng mã ACSR, đường kính dây / sợi | V1 bản 1999 (bản sao bên thứ ba); bản 2017 chưa đọc bảng |
| N4 | **IEC 61089** Round wire concentric lay overhead electrical stranded conductors (1991 + AMD1 1997) — [mẫu iteh](https://cdn.standards.iteh.ai/samples/7111/25a3f9c855bc4c54aa3522516bb23834/IEC-61089-1991-AMD1-1997.pdf); **CAN/CSA-C61089** — [SCC](https://scc-ccn.ca/standards/notices-of-intent/csa-group/round-wire-concentric-lay-overhead-electrical-stranded-1); IEC 62641 (sợi nhôm) | §2b tiêu chuẩn quốc tế / Canada | V2 (trang mục lục / thông báo; bảng cỡ trả phí, chưa đọc) |
| N5 | Kinectrics, **LineVue overhead conductor inspection tools** — [trang sản phẩm](https://www.kinectrics.com/capabilities/products/transmission-distribution-products/linevue-overhead-conductor-inspection-tools) · [LineVue Media](https://www.kinectrics.com/spotlight/Pages/LineVue-Media.aspx) | §2b dải đường kính 15–45 / 14–29 / 6–19 mm; camera bản phân phối | V1 (đọc trang 27/10) |
| N6 | Kinectrics, **LineVue brochure 8 trang (27/07/2026)** — [20260727_LV_LineVue8PG_Brochure_Web.pdf](https://www.kinectrics.com/files/brochures/20260727_LV_LineVue8PG_Brochure_Web.pdf), tr. 4 "LineVue Specifications" | §2b thiết kế tới 765 kV, thử 60 / 128 / 230 / 345 kV (500 kV phòng thí nghiệm), tốc độ ~40 m / phút | V1 (trích chữ PDF) |
| N7 | Ghiasi và cs., **Simple Copy-Paste is a Strong Data Augmentation Method for Instance Segmentation**, CVPR 2021 — [arXiv 2012.07177](https://arxiv.org/abs/2012.07177) | §2d S4b dán nền | V1 (tóm tắt) |
| N8 | Singh & Davis, **An Analysis of Scale Invariance in Object Detection – SNIP**, CVPR 2018 — [arXiv 1711.08189](https://arxiv.org/abs/1711.08189) | §2c train / test cùng dải tỉ lệ | V1 (tóm tắt) |
| N9 | Dataset Ninja, **Electric Wires** (nền xanh thay bằng nền ngẫu nhiên qua mask) — [datasetninja.com/electric-wires](https://datasetninja.com/electric-wires) | §2d thực hành thay nền | V2 |
| N10 | Hydro-Québec, **LineScout** — [hydroquebec.com/robotics/transmission-solutions-linescout.html](https://hydroquebec.com/robotics/transmission-solutions-linescout.html) | bối cảnh: Hydro cũng có robot chạy dây 735 kV có camera | V2 |
| N11 | Gupta, Dollár, Girshick, **LVIS: A Dataset for Large Vocabulary Instance Segmentation**, CVPR 2019 — [arXiv 1908.03195](https://arxiv.org/abs/1908.03195) (phụ lục B.2 repeat factor sampling) | §10.3 lấy mẫu lặp lớp hiếm | V1 (tóm tắt) |
| N13 | Yi, Fu, Xiang, Wang, **Cable Defect Detection Using an Improved RT-DETR Model**, *Sensors* 2026, 26, 6006 — [doi:10.3390/s26196006](https://doi.org/10.3390/s26196006) (CC BY); PDF `docs/records/references/LVL-REF-004/goc/Cable_RFDETR_sensors-26-06006.pdf` | §1, §7, §10.5 | V1 (đọc đủ 24 trang) |
| N14 | Benelmostafa, Medromi, **PowerLine-MTYOLO: A Multitask YOLO Model for Simultaneous Cable Segmentation and Broken Strand Detection**, *Drones* 2025, 9, 505 — [doi:10.3390/drones9070505](https://doi.org/10.3390/drones9070505) (CC BY); dữ liệu + code: GitHub `phd-benel/PowerLine-MTYOLO` (bài ghi); PDF trong `C:\Users\PC\Downloads\NewData\MulticableData\` | §10.7 MPCD | V1 (đọc phần dữ liệu) |
| N15 | **RF100 Cable Damage** (Roboflow Universe, trong benchmark RF100) — bản tải `cable damage.v1i.coco` · `cable-damage-algo.v1i.coco` · `cable-damage-fsod-clca.v1i.coco` (README trong zip: CC BY 4.0 / MIT) | §10.7 | V0 (README trong zip) |
| N12 | Auto_Label (chỉ đọc): `D:\Auto_Label\docs\records\` **CAL-RPT-025** (lưu đồ B Δ1–Δ18) · **CAL-RES-030** (đã thử để tăng F1) · **CAL-RES-033** (yếu tố train hiệu quả) · CAL-EXP-081 / 082 | §10, §11 | V0 (đọc tệp 27/10) |
| — | Hồ sơ LVL: EXP-010 / 038 / 046 / 056 · RPT-033 / 034 / 035 · `projects/linevue/chuan_vet/hydro_vet_chuan.json` | §1, §2, §4, §10, §11 | V0 |
**Chưa tìm được (ghi trung thực):** loại / cỡ dây của 3 cáp Hydro (bài báo và trang open data không công bố) · thông số camera LineVue (độ phân giải cảm biến, ống kính, khoảng cách) · bảng cỡ IEC 61089 / ASTM B232-17 bản hiện hành (trả phí) · chuẩn công khai về "nền chuẩn" cho ảnh kiểm tra dây (chỉ có thực hành của bộ dữ liệu, không có tiêu chuẩn).

## 13. Truy vết câu hỏi của Andy → mục báo cáo (Andy #2068 "kiểm tra lại toàn bộ trả lời câu hỏi … đã báo cáo vào báo cáo cuối cùng chưa")
Kiểm 28/10 bằng tìm từ khoá trong chính tệp này (V0). Câu hỏi nguyên văn: chat SES-20261028-01 + bảng hàng đợi PROJECT_STATUS.
| # | Andy hỏi (rút gọn) | Trả lời ở | Trạng thái |
|---|---|---|---|
| 2054 | thống kê / đánh giá lỗi LineVue trên "2.431 ảnh" từ bảng dataset gốc | §1 (2.241 vs 2.431), §3.2, §10.8 B | ✅ — **2.431 chờ Andy xác nhận** |
| 2055 | so với dataset Hydro + quy chuẩn bài CableInspect-AD + Auto_Label | §1, §3.1, §3.3 (vết mòn tự nhiên không tính), §12 N1 | ✅ |
| 2056 | báo cáo gần nhất Auto_Label: train + code tới đâu, hiệu quả | §10.1 (CAL-EXP-081 / 082, trạng thái code), §10.4, §11 | ✅ (bổ sung v0.9) |
| 2057 | so sánh 2 dataset + đường dây + hình đại diện; Hydro làm nền + kết hợp LineVue — làm thế nào | §1–§5, Hình 1–5 | ✅ |
| 2058 | Hydro ↔ Kinectrics; mọi đường kính dây; quy chuẩn dây + tỉ lệ camera; nền; giấy phép; camera; tìm nguồn | §0, §1, §2b–§2d, Hình 6, §6, §9, §12 | ✅ (QĐ 161 / 162) |
| 2059 | công nghệ zero-shot + gold Hydro; cân bằng; augmentation / dataset ngoài; RF-DETR đúng hướng; chắt lọc tối ưu → đề bài | §10.1–§10.4, §11, §11.1 | ✅ |
| 2060 | bài Sensors 26-06006 giống gì; không zero-shot; không prompt | §10.5 | ✅ |
| 2061 / 2062 | đánh giá khả năng thử model; ghi vào báo cáo | §10.5 | ✅ |
| 2063 | khảo sát `D:\Auto_Label\data\raw` — cân bằng / tăng số lượng | §10.6, Hình 7 | ✅ |
| 2064 | khảo sát `Downloads\NewData` | §10.7, Hình 8 | ✅ |
| 2065 | gom dataset về LVL | §10.7 (đã gom), LVL-DS-003…007 | ✅ (QĐ 163) |
| 2066 | bảng tổng kết dataset cuối cùng các lớp + gold validation | §10.8 A / B / C | ✅ |
| 2067 | lọc tin nhắn Andy tối nay | chat (danh sách #2018–#2066) + bảng này | ✅ |
| 2018–2053 | (phiên trước cùng tối) LineVue là ai, 7 tham số, camera, 3 cỡ dây, lớp + gold, nguồn chuẩn, tư vấn 3 AI | **LVL-RPT-035 v0.12** + Phụ lục A v0.4 · **LVL-CONS-050 v0.9** · **LVL-REF-007 v0.3** (không lặp ở đây) | ✅ trừ **#2053 "tìm liên quan" (định nghĩa Hydro) — CÒN DỞ** |
**Chưa trả lời được (ghi trung thực):** nguồn số "2.431 ảnh" · loại / cỡ dây thật (Hydro không công bố; Kinectrics không cung cấp) · thông số camera LineVue · licence repo MPCD · nguồn dữ liệu cho cracking / corrosion / discolouration · văn bản giấy phép Hydro ↔ Kinectrics.

## 14. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.9 | 2026-10-28 | Andy #2068 (kiểm toàn bộ câu trả lời): bổ sung 4 chỗ thiếu — §0 mục 9–12 (kết quả §10.5–§10.8) · §1 câu "2.431 ảnh" (#2054, chờ Andy) · §10.1 CAL-EXP-082 768 px + trạng thái code Auto_Label (#2056) · **§13 bảng truy vết câu hỏi → mục** (Lịch sử → §14) |
| v0.8 | 2026-10-28 | Andy #2066: §10.8 bảng tổng kết cuối — A kho train theo lớp v1.6 (6 nguồn, DS-004 chỉ phần ngoài DS-003) · B 8 bộ gold / validation (vai trò, đã đọc chưa) · C lớp × gold đo được (4 / 7 có kho, 2 / 7 đo được trên gold LineVue, 3 / 7 trống) |
| v0.7 | 2026-10-28 | Andy #2065 (QĐ 163): 5 bộ đã gom về `data/raw/` + thẻ LVL-DS-003…007 |
| v0.6 | 2026-10-28 | Andy #2064: §10.7 khảo sát `Downloads\NewData` (7 bộ, V0 số / trùng · V2 Hình 8): **cable damage thunderbolt / algo heat_damage lấp `overheating`**; fsod ⊂ cable damage ⊂ algo; araz + high-voltage trùng Auto_Label; "wear" algo nghi nhãn tự động; MPCD = drone; Furnas = linh kiện · nguồn N14 / N15 |
| v0.5 | 2026-10-27 | Andy #2063: §10.6 khảo sát `D:\Auto_Label\data\raw` (6 bộ + 4 bộ con, V0 số / V2 nhìn mẫu, Hình 7) — không bộ nào có cracking / corrosion / discolouration trên dây; nguồn gần miền nhất = transmission-line.v3i (vẽ lại); kế hoạch cân bằng + tăng số lượng 6 bước |
| v0.4 | 2026-10-27 | Andy #2060–#2062: §10.5 bài Sensors 2026 (RT-DETR cải tiến — giống / khác, không zero-shot / prompt, nghi rò rỉ do chia theo ảnh, đánh giá thử: không ưu tiên, RT-DETR R18 gốc là nhánh đối chứng tuỳ chọn) · §1 / §7 đính chính số 6.023 · nguồn N13 |
| v0.3 | 2026-10-27 | Andy #2059: §10 công nghệ (Hydro đã chạy lưu đồ LineVue — EXP-010 ×9 zero-shot; phương án P0–P6; cân bằng dataset theo lỗi vật lý; RF-DETR đúng hướng) · §11 chắt lọc 18 tối ưu từ Auto_Label + LVL → đề bài v2 · §8 thêm Q9–Q12 · nguồn N11–N12 · CA-073 (RPT-035 ghi 4.840 box = box + mask) |
| v0.2 | 2026-10-27 | Andy #2058 + "tìm nguồn …": QĐ 161 (giấy phép Kinectrics) / QĐ 162 (mọi cỡ dây, Hydro làm nền) · §2b quy chuẩn dây (ASTM B232, IEC 61089, dải robot LineVue 6–45 mm) · §2c chuẩn tỉ lệ S1–S3 + Hình 6 · §2d chuẩn nền S4 · §6 licence đã chốt · §8 Q1–Q8 · §9 5 dòng SRS đề xuất · §10 10 nguồn |
| v0.1 | 2026-10-27 | Tạo theo Andy #2057: bảng so sánh, đường dây, 5 hình, quy đổi v1.6, bằng chứng chuyển miền, N0–N2, licence (khi đó còn là rào cản) |
