# LVL-DEC-001 — Chuẩn gán nhãn vết LineVue theo chuyên gia Hydro CableInspect-AD
ID: LVL-DEC-001 | Version: v0.1 | Status: DRAFT | Date: 2026-10-23
Truy vết: SRS-CS-002, SRS-CS-004 (gold do người gán, chấm mọi model) · lời Andy [20261023_andy_quy_uoc_vet_theo_hydro.md](../source/20261023_andy_quy_uoc_vet_theo_hydro.md) (#1505–#1507) + #1509 "làm theo hydro. xem họ tính thế nào ước đoán thế nào theo họ. họ là chuyên gia" + #1510 "đúng viết thành chuẩn cho linevue" · QĐ 104 (PROJECT_STATUS) · CT-059 (GT3) · dataset LVL-DS-001 (Hydro), LVL-DS-002 (LineVue)

## 1. Bối cảnh
- Thước đo LineVue hiện phụ thuộc vào cách đếm "một vết": [RPT-026](../reports/LVL-RPT-026_20261023_THUOC_DO_GT1_GT2_GOLD_V2/README.md) cho thấy Qwen 0,194 → 0,419 trên GT2 chỉ nhờ tính vết rất nhỏ, bỏ chấm nhỏ còn 0,202. Cần chuẩn chốt **trước** khi vẽ mù GT3 (CT-059).
- Khách LineVue chưa có định nghĩa lỗi (câu hỏi James V7 chưa gửi). Andy chọn lấy chuẩn của chuyên gia Hydro (#1506, #1507 "theo hydro hết").
- Hydro không công bố bộ hướng dẫn gán nhãn. Chuẩn này lấy từ (a) bài gốc và (b) đo ngược trên nhãn và ảnh của chuyên gia.

## 2. Nguồn
| Nguồn | Nội dung dùng | Mức |
|---|---|---|
| Arodi và cộng sự, *CableInspect-AD: An Expert-Annotated Anomaly Detection Dataset*, NeurIPS 2024, arXiv 2409.20353 (HTML đọc 2026-10-23) | Table S1 (lớp × cấp theo bề rộng sợi); ≥ 4 chuyên gia IREQ, 5 vòng đồng thuận; vết rất nhẹ có thể sót; mòn tự nhiên không phải lỗi; box có thể thiếu chính xác | V1 |
| Trang dự án mila-iqia.github.io/cableinspect-ad | "three types of power line cables that differ in color, texture, and braiding"; **không** có đường kính / số sợi / px / mm | V1 |
| `data/raw/cableinspect_ad/cable_{1,2,3}.json` + ảnh (ngoài git) — đo bằng [hydro_vet_chuan.py](../../../scripts/hydro_vet_chuan.py), seed 0, 40 khung / cáp | §3 dưới đây; kết quả `projects/linevue/chuan_vet/hydro_vet_chuan.json` + 16 hình `fig_<lớp>_<cấp>.jpg` (ngoài git) | V0 |

## 3. Chuyên gia Hydro thực sự vẽ thế nào (V0)
**Đơn vị:** bề rộng một sợi. Cáp rộng 296 / 290 / 291 px (cáp 1 / 2 / 3); một sợi 31 / 36 / 35,5 px → nhìn ngang cáp thấy ~8–9,5 sợi. Kiểm tay: khung `C02_A01_frame_000224` cột x = 200, cáp y 436 → 734.

**Box theo lớp × cấp** (trung vị qua các khung của mỗi lỗi vật lý, rồi trung vị theo lỗi; đơn vị = sợi; dài = dọc cáp, cao = ngang cáp):

| Lớp | Cấp | Số lỗi | Dài p50 (p25–p75) | Cao p50 (p25–p75) |
|---|---|---|---|---|
| bent strand | light | 15 | 10,3 (6,3–13,0) | 2,5 (1,7–3,0) |
| bent strand | important | 1 | 10,6 | 2,7 |
| broken strand | partial | 12 | 1,8 (1,2–2,7) | 1,7 (1,4–2,0) |
| broken strand | complete | 9 | 1,7 (1,2–1,9) | 1,3 (1,2–1,7) |
| broken strand | extracted | 15 | 13,9 (12,9–16,8) | 1,6 (1,5–1,9) |
| crushed | light | 24 | 2,4 (1,7–4,2) | 2,6 (1,6–3,8) |
| crushed | important | 7 | 3,6 (3,1–4,1) | 3,9 (3,6–4,3) |
| deposit | light | 32 | 5,7 (4,0–12,3) | 2,5 (1,8–3,7) |
| deposit | important | 18 | 5,7 (4,6–10,2) | 3,8 (3,0–4,6) |
| long scratch | light | 20 | 18,8 (12,6–26,6) | 1,7 (1,3–2,7) |
| long scratch | important | 7 | 23,1 (20,4–23,9) | 5,1 (3,1–5,9) |
| spaced strand | light | 74 | 13,2 (10,3–16,1) | 3,4 (2,7–4,1) |
| spaced strand | important | 22 | 22,3 (16,7–30,1) | 9,1 (4,5–10,8) |
| welded strand | superficial | 6 | 4,4 (4,3–4,9) | 2,4 (2,3–2,8) |
| welded strand | partial | 7 | 4,9 (4,6–5,1) | 3,6 (3,4–4,2) |
| welded strand | deep | 7 | 4,6 (4,3–5,0) | 3,0 (2,9–3,7) |

**Cỡ nhỏ nhất:** cạnh ngắn của 3.864 box — min 0,33 · p1 0,72 · **p5 1,08** · p10 1,20 · p50 2,88 sợi; 135 / 3.864 (3,5 %) < 1 sợi.
**Cách khoanh:** 96 % là 1 box / (khung, lỗi, lớp); 37 lỗi mang > 1 lớp (mỗi lớp 1 box, chung `anomaly_id`); 39 / 236 cặp lỗi × lớp đổi cấp giữa các khung; 260 / 3.864 box xoay.

**Luật ngầm rút ra:** (i) vết nhỏ hơn ~1 sợi gần như không vẽ; (ii) box chừa ~½ sợi lề mỗi bên (lỗi trên 1 sợi → box cao 1,3–1,7 sợi); (iii) một box bao trọn cả vết dọc cáp (xước ~19 sợi, hở sợi ~13 sợi); (iv) cấp nặng = lan qua nhiều sợi hơn theo chiều ngang cáp (crushed 2,6 → 3,9 · deposit 2,5 → 3,8 · scratch 1,7 → 5,1 · spaced 3,4 → 9,1), trừ broken / welded phân cấp theo hình dạng.

## 4. Quyết định — CHUẨN VẾT LINEVUE
| Mã | Luật | Căn cứ |
|---|---|---|
| C1 | **Đơn vị = bề rộng 1 sợi**, người vẽ ước bằng mắt (đếm sợi); không quy ra pixel | Table S1; #1507 |
| C2 | **Lớp = 7 lớp Hydro** (bent · broken · crushed · deposit · long scratch · spaced · welded) theo định nghĩa Table S1; hiện tượng không thuộc 7 lớp → `other` + ghi chú (như gold v1, EXP-038) | Table S1 |
| C3 | **Một vết = vùng liên tục của một loại hư hại → 1 box bao trọn**, lề ~½ sợi mỗi bên. Không chia một vết thành nhiều chấm; vết xước dài = 1 box dài | §3 (ii)(iii) |
| C4 | Một vết mang nhiều lớp → **mỗi lớp 1 box**, cùng mã vết | §3 (37 lỗi) |
| C5 | **Ngưỡng vẽ: phần hư hại ≥ ~1 sợi** (box cạnh ngắn ≥ ~1 sợi). Nhỏ hơn = "very light" → **không vẽ**. Ngoại lệ: đứt sợi / hàn sợi thấy rõ hình dạng → luôn vẽ | §3 p5 = 1,08; bài gốc "very light … might have been missed" |
| C6 | **Cấp ghi kèm** theo Table S1 (light / important; broken partial / complete / extracted; welded superficial / partial / deep). Tham chiếu chiều ngang cáp của box: light ~1,7–3,4 sợi, important ~3,8–9 sợi. **Cấp không dùng làm thước chấm** | §3 (iv); 39 / 236 đổi cấp |
| C7 | **Không phải lỗi:** xước / đổi màu do mòn tự nhiên đều trên cáp; nền, kẹp, băng đánh dấu. **Vết sơn cam: chưa định** (CT-055, hỏi James) | bài gốc §6 |
| C8 | Box **thẳng theo trục ảnh** (CVAT rectangle) như gold v1 / v2 — Hydro có 3,4 % box xoay, LVL quy về box thẳng bao ngoài (REF-002 M2) | REF-002 |

**Phạm vi áp dụng:** GT3 (CT-059) và mọi lần vẽ mù / gold LineVue sau ngày 2026-10-23. **Không** sửa lại gold v1 / v2 (QĐ 103).

## 5. Hệ quả
- **Bảng chuẩn 1 trang cho người vẽ / chấm** (Andy #1512): `projects/linevue/chuan_vet/bang_chuan_vet.png` (1900 × 1844, ngoài git) sinh bằng [hydro_vet_bang_chuan.py](../../../scripts/hydro_vet_bang_chuan.py) — luật C1–C8 + 16 ô lớp × cấp: hình ví dụ Hydro (box chuyên gia nằm trọn trong khung, cách mép ≥ 2 sợi, chiều cao gần trung vị lớp × cấp; box đỏ + vạch vàng = 1 sợi) · định nghĩa Table S1 tiếng Việt · cỡ box trung vị (sợi) + số lỗi. Rubric task CVAT vẽ mù GT3 dùng bảng này.
- Thước chấm sau GT3: vết dưới ngưỡng C5 không có trong gold → đề xuất nào trùng vết < 1 sợi tính FP như mọi FP khác (chưa đổi luật chấm; nếu muốn vùng "bỏ qua" thì Andy quyết riêng).
- Bề rộng sợi LineVue (px) **không đo** (#1507). LineVue cáp rộng ~355–525 px (CONS-040 §1, V2) so Hydro ~290 px → cùng chuẩn theo sợi nhưng số px khác.

## 6. Còn mở
- Andy duyệt v0.1 → APPROVED.
- Hình `projects/linevue/chuan_vet/fig_*.jpg` là ảnh Hydro (CC BY-NC-SA 4.0) — ngoài git; đưa vào git / gửi ai cần Andy quyết (licence).
- Vết sơn cam (C7) — câu hỏi James.
