# Phụ lục A của LVL-RPT-035 — Class Card v1.6 (DRAFT) theo 7 tham số Kinectrics + hướng dẫn chú thích v0.1
Phiên bản phụ lục: **v0.4** (27/10 — v0.1 R2 #2038; v0.4 thêm nguồn **PG&E TD-1001M** (thang A / B / E cho dây dẫn, V1) vào A0 — Andy #2050; v0.3 thêm **A0 cơ sở / nguồn từng dòng + Hydro vs Kinectrics + thực hành ngành (ISO 4309)** — Andy #2049; v0.2 thêm QĐ 159 gold nội bộ / Andy + AI, QĐ 160 gộp mold vào `surface_dirt`, `kieu` bắt buộc đề xuất).
Trạng thái: **DRAFT — đề xuất của Claude (R2, Andy #2038), CHƯA là quyết định.** Không thay cấu hình đang khoá (`configs/projects/linevue.project.yaml` ontology 1.5, QĐ 121–127 / 158) cho tới khi Andy duyệt → QĐ → sửa cấu hình (L4).
Nguồn: 7 tham số Kinectrics ([source #2032](../../source/20261027_andy_7_tham_so_kinectrics_muc_tieu_lop.md), brochure tr. 7, V1) · bảng S1 CableInspect-AD (V1) · báo cáo sét Kinectrics 9513-004-RC-0002-R00 (V1) · AFL / USDA RUS (V2, REF-004) · ENA (V2) · số đo R1 ở RPT-035 §6.5 (V0 / V2).
**Thước đo bề rộng sợi (R1-C3, V2):** ảnh `new_inspection` — dây ~290–300 px, **một sợi ~65–80 px** (đo bằng mắt 2 ảnh / 2 lượt; khớp chế độ 75 px của đo tự động ở 3 lượt); `old_video` khác cỡ (dây 140–480 px). → mức theo bề rộng sợi phải đo **so với sợi trong chính ảnh đó**, không dùng px cố định. Dataset có **3 loại đường kính dây** (Andy #2041; V0: dây ~140 / ~265–310 / ~465–476 px — RPT-035 §6.5) → thêm thuộc tính cấp ảnh `nhom_day` = D1 / D2 / D3 để gold phân tầng và báo số theo nhóm.

## A0. Cơ sở và nguồn của từng dòng A1 (Andy #2049 — truy nguồn trung thực)
**A1 là bản ghép 3 nguồn, không phải một chuẩn có sẵn:** (1) **tên lớp** = 7 tham số kiểm trực quan của **Kinectrics** (brochure tr. 7, V1) — khung **nghiệp vụ của khách**, không kèm định nghĩa / mức; (2) **định nghĩa hình thái + mức** lấy từ **Hydro-Québec bảng S1** (CableInspect-AD, chuyên gia, V1) và **báo cáo sét Kinectrics 2003** (V1) **khi có**; (3) chỗ không nguồn nào nói → **Claude đề xuất (V3)** — phải được Andy duyệt hoặc thay bằng nguồn tốt hơn.
| Lớp A1 | Tên lớp | Định nghĩa nhìn thấy | Ngưỡng mức nhẹ / nặng | Ghi chú |
|---|---|---|---|---|
| `overheating` | Kinectrics (V1) | chảy / hạt kim loại / bắn toé: **báo cáo sét Kinectrics 2003 (V1)** + Hydro "welded strand" superficial / partial / deep (V1); "ánh màu nhiệt": EPRI / ABM (V2) | đếm sợi Broken · Major / Minor Melting · Splatter = **Kinectrics (V1)**; ranh giới "nhẹ ≤ 2 sợi / nặng ≥ 4 sợi bắn toé" = **Claude suy từ một câu của báo cáo (V3)** | báo cáo là thử nghiệm phòng thí nghiệm, không phải tiêu chí kiểm định |
| `cracking` | Kinectrics (V1) | "đường nứt trên sợi, chưa tách" — gần Hydro "broken strand — partial: modified but still connected" (V1) | "< ½ / ≥ ½ bề rộng sợi" = **Claude đề xuất, KHÔNG có nguồn (V3)** | 0 mẫu LineVue; có thể không thấy ở độ phân giải hiện tại (CONS-050) |
| `damage` | Kinectrics (V1) | crushed / broken / bent = **Hydro S1 (V1)** | crushed / bent: < 1 sợi / > 1 sợi = **Hydro (V1)**; broken: partial / complete / extracted = **Hydro (V1)** | phần có nguồn chắc nhất |
| `wear` | Kinectrics (V1) | long scratch = **Hydro (V1)**; "mảng mòn bóng lộ kim loại" = **quan sát `james-hif1g` (V2)** | < ⅓ / > ⅓ bề rộng sợi = **Hydro (V1)** (cùng ngưỡng "mòn ⅓ đường kính sợi" trong quy tắc loại bỏ cáp thép — NSW / AS2759, V2) | |
| `corrosion` | Kinectrics (V1) | bột trắng nhôm / gỉ thép / rỗ = **USDA RUS, ENA, MDPI CMD (V2)** | "≤ 1 sợi / nhiều sợi hoặc gỉ thép" = **Claude đề xuất (V3)** | 0 mẫu LineVue; Hydro **không** có lớp này |
| `discolouration` | Kinectrics (V1) | "đổi màu cục bộ, ranh giới rõ" = **Claude đề xuất (V3)**; ENA: đổi màu bề mặt có thể do ăn mòn trong (V2) | "≤ 1 sợi / nhiều sợi" = **Claude (V3)** | dễ lẫn lão hoá sẫm màu (V2) |
| `bird_caging` | Kinectrics (V1) | sợi giãn = **Hydro "spaced strand" (V1)**; sợi chĩa ra = **Hydro "broken — extracted" (V1)**; bird caging = biến dạng loại bỏ trong quy tắc cáp thép (V2) | light / important = **thấy lớp dưới hay không — Hydro (V1)** | 36 `spaced_strand` cũ cần xem lại |
**Đếm nhanh:** tên lớp 7 / 7 có nguồn khách (V1); định nghĩa: 3 lớp chủ yếu V1 (`damage`, `wear`, `bird_caging`), 2 lớp V1 + V2 (`overheating`, `cracking`), 2 lớp V2 / V3 (`corrosion`, `discolouration`); **ngưỡng mức: 3 lớp có nguồn V1, 4 lớp là đề xuất của Claude (V3)**.

**Vì sao Hydro-Québec chia 7 lớp khác (V1, bài gốc CableInspect-AD):**
| | Hydro-Québec (CableInspect-AD) | Kinectrics (brochure) |
|---|---|---|
| Mục đích | **dataset benchmark phát hiện bất thường** (NeurIPS 2024) | **dịch vụ kiểm định** báo cáo tình trạng cho chủ lưới |
| Kiểu lớp | **hình thái** (vết trông thế nào): welded · broken · spaced · bent · crushed · long scratch · deposit | **tình trạng / cơ chế** (ảnh hưởng tài sản): overheating · cracking · damage · wear · corrosion · discolouration · bird caging |
| Cách có vết | 3 cáp đã dùng, **110 / 193 vết do chuyên gia tạo ra** trong phòng thí nghiệm, nền đồng nhất | ảnh thực địa (dây vận hành nhiều năm) |
| Hệ quả | chỉ gồm vết **tạo được / thấy được** trong phòng thí nghiệm → **không có** ăn mòn, quá nhiệt, đổi màu (bài tự nhận: chưa bao gồm mọi bất thường thực địa, vd. tuyết, phân chim) | gồm cả tình trạng do **thời gian, nhiệt, môi trường** |
| Mức | theo **bề rộng một sợi** — đo được, nhất quán | không công bố |
→ Hai bộ **bổ sung nhau**: Kinectrics cho **cái cần báo cáo**, Hydro cho **cách đo hình thái**. Ánh xạ: Hydro crushed + broken + bent ⊂ `damage` · long scratch ⊂ `wear` · spaced (+ broken extracted) ⊂ `bird_caging` · welded ⊂ `overheating` · deposit → lớp phụ (bẩn) hoặc `corrosion` (nếu bột trắng / gỉ).

**Thực hành trong ngành (V2 — tìm kiếm 27/10, chưa đọc toàn văn chuẩn):**
- **Không tìm thấy chuẩn công khai** (IEEE / CIGRE / EPRI / IEC) phân loại **hư hại nhìn thấy trên dây dẫn trần kèm ngưỡng** — CIGRE / EPRI có báo cáo đánh giá tình trạng dây nhưng tập trung độ bền còn lại, ăn mòn lõi, nhiệt (REF-004 §3).
- Chủ lưới / ngành điện dùng **danh sách dấu hiệu** không ngưỡng: sợi ngoài đứt, đổi màu bề mặt, bề mặt bị phóng điện, mối nối hỏng (ENA Úc); điều kiện thay dây: ủ nhiệt, cháy, rỗ nặng, ăn mòn bột trắng / gỉ (USDA RUS); ngưỡng **sửa** theo **tỉ lệ sợi hỏng** (≤ ⅓ ống nối, ≤ ½ dây quấn — AFL nhà sản xuất phụ kiện).
- **Ngành gần nhất có chuẩn chính thức là cáp thép (cẩu / nâng): ISO 4309:2017** — tiêu chí loại bỏ theo **sợi đứt nhìn thấy (đếm trên chiều dài ~6 lần đường kính)**, **đứt tao**, **giảm đường kính**, **ăn mòn**, **biến dạng và hư hại** (bird caging, xoắn gập…); quy tắc thực hành phổ biến: **mòn ≥ ⅓ đường kính sợi** thì thay (NSW / AS2759). Cấu trúc này **giống 7 tham số Kinectrics** (đứt · mòn · ăn mòn · biến dạng) → dùng làm **khung tham chiếu cách đặt ngưỡng** (đếm theo chiều dài, theo tỉ lệ đường kính sợi), **không** dùng số cụ thể (vật liệu, tải khác). Nguồn: [ISO 4309:2017 (mục lục — iteh)](https://iteh.es/catalog/standards/iso/04bb8910-faa4-48f3-80a4-e1adc19f592a/iso-4309-2017) · [NSW — steel wire ropes, damage and failure](https://www.nsw.gov.au/employment/dogging-and-rigging/guide/part-1-general-rigging-principles/lifting-equipment/steel-wire-ropes/common-causes-damage-and-failure) (V2).
- **Chủ lưới có ngưỡng số cho dây dẫn (V1, Andy #2050 — [LVL-REF-007](../../references/LVL-REF-007_20261027_NGUON_VA_TU_KHOA_CHUAN_DATASET_GOLD.md)):** **PG&E TD-1001M (2020) tr. 22** — mã **A (sửa ngay)**: ăn mòn > 50 % mất vật liệu · > 40 % sợi đứt · **hồ quang (arcing)**; **B (3 tháng)**: **sợi đứt + sợi lệch lớp 15–40 %** · ăn mòn 40–50 %; **E (12 tháng)**: **sợi đứt + lệch lớp 5–15 %** · ăn mòn 10–40 % · dây gập / kẹp bẹp tại kẹp. → **Đề xuất thay ngưỡng V3 bằng thang 3 mức theo PG&E** cho `damage` (sợi đứt), `bird_caging` (lệch lớp), `corrosion` (mất vật liệu) và `overheating` (dấu hồ quang = mức cao nhất). **Giới hạn:** % tính trên **cả dây**; ảnh một phía chỉ thấy lớp ngoài (~4 sợi ngang ảnh) → quy ước ước lượng theo sợi nhìn thấy (V3, cần Andy duyệt). SCE TIMP (hiệu lực 17/12/2021) checklist "5. Conductors" trang in 5–4: *"Signs of bird-caging, broken strands, corrosion, burn / flash / arc mark on wires or splices"* (V1) — gần trùng 7 tham số Kinectrics.
- Nghiên cứu học máy về dây dẫn (REF-005 §3.3, RPT-035 §5): lớp thường dùng **bình thường / sợi đứt / sợi bung (loose)**, vật lạ; một số bài phân loại **mức lão hoá bề mặt** cấp ảnh — **không bài nào** có bộ lớp đủ như Kinectrics.
**Kết luận:** A1 dùng **tên của khách + hình thái / ngưỡng của chuyên gia Hydro** ở chỗ có; **4 ngưỡng (overheating ranh giới, cracking, corrosion, discolouration) là đề xuất của Claude, chưa có cơ sở khoa học** — nên ghi `cap` cho 4 lớp này là **tạm**, và chỉ dùng mức của 3 lớp có nguồn (`damage`, `wear`, `bird_caging`) cho KPI "recall nặng" cho tới khi có nguồn tốt hơn.

## A1. Lớp chính — 7 tham số (tính vào chỉ số chính)
| class_id (đề xuất) | Tham số Kinectrics | Thấy trên ảnh (định nghĩa chú thích) | Mức `cap` (đo được) | Không phải lớp này khi… | Từ v1.5 |
|---|---|---|---|---|---|
| `overheating` | Signs of overheating | dấu nhiệt / hồ quang: **chảy, hạt kim loại đông lại, bắn toé** trên sợi; sợi **dính nhau do chảy**; vùng **ánh màu nhiệt** (vàng-nâu / xanh-tím) quanh vết chảy. Thuộc tính `kieu` = chay_ho_quang / dinh_soi / anh_nhiet | **nhẹ**: chỉ bắn toé hoặc chảy nhẹ, ≤ 2 sợi · **nặng**: có sợi đứt / chảy sâu, hoặc bắn toé ≥ 4 sợi (Kinectrics 2003: bắn toé 4–6 sợi có thể giảm bền hơn 1–2 sợi đứt) · ghi `so_soi` | đổi màu đều không có chảy → `discolouration`; mảng đen bám → `foreign_material` / `surface_dirt` | `welded_strand` → xem lại từng box (Hydro "welded" = sợi chảy dính) |
| `cracking` | Cracking | **vết nứt** (đường mảnh, ngang / xiên) trên một sợi, sợi **chưa tách rời** | **nhẹ**: nứt < ½ bề rộng sợi · **nặng**: ≥ ½ hoặc nhiều vết trên cùng sợi | rãnh giữa hai sợi (cấu trúc bình thường) · xước dọc sợi → `wear` | (chưa có) |
| `damage` | Damage | hư hại cơ học. `kieu` = **crushed** (ép bẹp / lõm, sợi méo) · **broken** (sợi đứt nằm tại chỗ) · **bent** (sợi cong, lệch) | crushed / bent (Hydro): **nhẹ** < 1 sợi · **nặng** ≥ 1 sợi; broken: **nặng** luôn; ghi `so_soi` | sợi bung khỏi lớp bện / chĩa ra → `bird_caging` | `crushed` → `damage/crushed`; `other` (broken / bent) → xem lại |
| `wear` | Wear | **mòn / xước dọc sợi**; **mảng mòn bóng** lộ kim loại sáng trên nền sẫm (kiểu bộ `james-hif1g`) | Hydro long scratch: **nhẹ** bề rộng < ⅓ sợi · **nặng** ≥ ⅓ sợi | phản sáng / bóng loáng tự nhiên không có mất vật liệu | `long_scratch` → `wear` |
| `corrosion` | Corrosion | **bột / mảng trắng** (oxit nhôm), **gỉ nâu-đỏ** (thép lộ ra), **rỗ** trên bề mặt sợi | **nhẹ**: cục bộ ≤ 1 sợi · **nặng**: nhiều sợi hoặc có gỉ thép (lõi lộ) | bẩn / mốc đen, rãnh đen → `surface_dirt`; sơn / băng dính → `foreign_material` | (chưa có — nghi trong `deposit` / `mold` / `discoloration`) |
| `discolouration` | Discolouration | **đổi màu cục bộ** khác hẳn vùng xung quanh, ranh giới rõ, **không** có chảy / bột / gỉ | **nhẹ** ≤ 1 sợi · **nặng** nhiều sợi | sẫm đều do lão hoá (cả đoạn) → không vẽ; có chảy → `overheating`; bột trắng / gỉ → `corrosion` | `discoloration` → xem lại (19 box: nhiều box rất to — cạnh ngắn trung vị 3,6 sợi) |
| `bird_caging` | Bird caging / popped strands | **sợi bung khỏi lớp bện, giãn ra** (thấy khe hở rộng / lớp dưới), **sợi đứt chĩa ra ngoài** | Hydro spaced: **nhẹ** = giãn, không thấy lớp dưới · **nặng** = thấy lớp dưới hoặc sợi chĩa ra | rãnh tối bình thường giữa hai sợi | 36 `spaced_strand` (gold_dev50) + `other` → xem lại |

**`kieu` (dạng vết)** — đề xuất **bắt buộc** với `damage` (crushed / broken / bent) · `overheating` (chay_ho_quang / dinh_soi / anh_nhiet) · `bird_caging` (gian / chia_ra); báo cáo gom theo 7 tham số (hoà giải CONS-050 §3 — chờ Andy câu (e)).
**Thuộc tính chung mỗi box lớp chính:** `cap` (nhẹ / nặng — theo cột mức) · `so_soi` (số sợi bị ảnh hưởng, khi đếm được) · `be_mat` = sạch / bẩn-mốc phủ / không rõ (vết bị bẩn phủ vẫn vẽ **lớp hư hại gốc**) · `chac` = sure / unsure.

## A2. Lớp phụ (vẽ khi cần để máy không báo nhầm — **không** tính chỉ số chính; vùng bỏ qua khi chấm)
| class_id | Thấy trên ảnh | Ghi chú | Từ v1.5 |
|---|---|---|---|
| `surface_dirt` | bẩn, bụi, **mốc đen bám**; **rãnh giữa hai sợi bị đen**; sẫm màu do lão hoá | không vẽ từng mảng nhỏ — **một box bao vùng**, hoặc chỉ ghi cấp ảnh `muc_ban` = không / nhẹ / nặng | `mold` + phần `deposit` là bẩn / rãnh (QĐ 158; **QĐ 160: gộp mold vào đây, không còn lớp `mold` riêng**) |
| `foreign_material` | vật lạ: sơn, keo, băng dính, ống bọc, mảng đen bám dày | Kinectrics không liệt kê; giữ để không lẫn với lỗi | phần `deposit` là vật lạ (QĐ 125) |
| `shadow` | bóng, bóng cây | như QĐ 126 | `shadow` |
| `ignore` | vùng không đánh giá được (mờ, che khuất, ngoài dây) | — | `ignore` |

## A3. Quy đổi nhãn cũ v1.5 → v1.6 (không vẽ lại — CA-067)
| v1.5 | v1.6 | Cách | Số box (TRAIN + VALID + GT3 + I-gold, V0) |
|---|---|---|---|
| crushed | damage (`kieu` = crushed) | bảng | 418 |
| long_scratch | wear | bảng | 252 |
| mold | surface_dirt (phụ) | bảng | 268 |
| deposit | foreign_material / surface_dirt / corrosion | **Andy xem** (bảng crop `runs/LVL-RPT-035/c7/B_deposit.jpg`, mẫu 48 / 107) | 107 |
| welded_strand | overheating / foreign_material / khác | **Andy xem** (`C_welded_strand.jpg`, 24) | 24 |
| discoloration | discolouration / overheating / corrosion / surface_dirt | **Andy xem** (`D_discoloration.jpg`, 19) | 19 |
| other | damage (broken / bent) / bird_caging / corrosion / … | **Andy xem** (`E_other.jpg`, mẫu 48) | 18 + task 39 |
| spaced_strand (gold_dev50 cũ) | bird_caging hoặc **không phải lỗi** (rãnh) | **Andy xem** (`A_spaced_strand_GT2.jpg`, 36) | 36 |
| shadow | shadow | bảng | 55 |
Bảng chỉ mục: `runs/LVL-RPT-035/c7/c7_index.csv` (cột `andy_tham_so_kinectrics` để Andy điền; ngoài git). **Nhận định sơ bộ của Claude (V2, nhìn bảng crop — không phải kết luận):** nhiều box `spaced_strand` cũ nằm trên **rãnh tối bình thường** giữa hai sợi; `welded_strand` gồm vài **mảng đen bám dày** (giống vật lạ) và vài box **nằm ngang qua cả dây** — cần Andy xác nhận.

## A4. Hướng dẫn chú thích v0.1 (ngắn — bản đầy đủ có ảnh mẫu sau khi Andy duyệt A1)
1. **Vẽ trong khung dây**; không vẽ thanh khung robot, nền, phụ kiện (phạm vi = dây dẫn — #2037).
2. **Một vết vật lý = một box** bám sát vết (DEC-001); vết dài nhiều sợi → một box nếu liền, nhiều box nếu rời.
3. Chọn **lớp hư hại gốc** trước (A1); bẩn phủ lên → ghi `be_mat`, **không** đổi lớp.
4. **Đo mức bằng sợi trong chính ảnh**: so bề rộng vết với bề rộng một sợi bên cạnh (~65–80 px ở ảnh `new_inspection`).
5. Lớp phụ (A2) **không vẽ chi tiết**: một box bao vùng hoặc chỉ ghi cấp ảnh.
6. Không chắc lớp → chọn lớp gần nhất + `chac = unsure`; không chắc là lỗi → **không vẽ** (rãnh, phản sáng, bóng).
7. **Vẽ mù**: gold không xem nháp máy; **vẽ lại mù ~10 % ảnh sau ≥ 1 ngày** để đo đồng thuận, báo **tách lớp / mức / vị trí box** (RPT-035 §10 R4). **QĐ 159:** không có chuyên gia ngoài — người chấm thứ hai = **Andy + AI** (AI chỉ gắn cờ bất đồng, Andy quyết); bộ nhãn gọi là **"gold nội bộ theo hướng dẫn chú thích v0.x"**, không gọi gold kỹ thuật đã xác thực; đồng thuận ≠ đúng kỹ thuật.
8. Mức **nhẹ vẫn vẽ** (ghi `cap = nhẹ`) — chỉ số chính báo **theo mức**: Hydro-Québec cho biết chuyên gia coi vết rất nhẹ là "không quan trọng"; R1 cho thấy **95 % box crushed hiện có hẹp hơn 1 sợi** (V0 box / V2 thước sợi) → phần lớn nhãn hiện tại là mức nhẹ.

## A5. Còn mở (Andy quyết)
- Duyệt / sửa A1 (tên lớp, `kieu`, ngưỡng mức) · A2 (lớp phụ) · A3 (xem 5 bảng crop, ~175 ô).
- Giữ tên lớp tiếng Anh theo Kinectrics (đề xuất) hay theo Hydro-Québec?
- Chỉ số chính: mọi mức hay chỉ mức nặng? (đề xuất: báo cả hai; gate theo **recall mức nặng** + recall chung).
