# LVL-RPT-005 — Kế hoạch thử nghiệm Phase 1 trên dự án mô phỏng hydro_sim (theo đúng FID, trước khi dùng GPU)
ID: LVL-RPT-005 | Version: v1.0 | Status: APPROVED | Date: 2026-10-11
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001…010 (SL1 ô 1–5) · LVL-FID-001 v2.0, 002 v1.0, 003 v2.0, 004 v1.0, 005 v2.0, 009 v1.0 · quyết định 15, 16, 22, 23, 25, 27, 31 · Andy #61 / #186 (cân như đợt trước) · LVL-DS-001 · CA-009

## Version History
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản đầu — Andy #182 "trước khi train phải có kế hoạch. làm gì đánh giá gì dataset là gì" |
| v0.2 | 2026-10-11 | Andy #184: chia FID-009, lớp × tập, tệp / ảnh / thư mục; mask chỉ 108 / 390 khung VAL |
| v0.3 | 2026-10-11 | **Viết lại toàn bộ** sau khi đọc lại đủ 6 FID (Andy #187, #188, #189): (1) phép chia Hydro theo **FID-009 §3.5 = bước B trên toàn bộ nhóm lỗi** (v1 đã chạy hash 70 / 30 trước = lệch FID → làm lại v2); (2) gold **cân như G-cân** ≤ 60 khung / lớp + 60 sạch (Andy #61, #186; FID-001 T2) lấy từ VAL; (3) EXP SAM 3 đúng FID-004 §5 (S0 → test → T4 / T5 → tầng (a) / (b)); (4) mỗi bước ghi FID + tiêu chí T tương ứng. Ảnh đã chép đủ (Andy #185) |
| v1.0 | 2026-10-11 | **APPROVED** — Andy #190 "duyệt kế hoạch v0.3". Nội dung như v0.3 |

## Tiến độ (cập nhật theo bước, không đổi kế hoạch)
| Bước | Trạng thái (V0) |
|---|---|
| E0 | ✅ Phép chia **v3** `mode: dataset` (`projects/hydro_sim/split/v3/`): TRAIN 149 / VAL 30 / TEST 32 đơn vị; theo lớp sát 70 / 15 / 15 (bent 11 / 2 / 2 · broken 21 / 5 / 5 · crushed 21 / 4 / 4 · deposit 27 / 6 / 6 · long scratch 16 / 4 / 4 · spaced 57 / 12 / 12 · welded 11 / 3 / 3); T14 đạt; rò 0; vùng đệm loại 349 khung. v1 (hash trước, lệch §3.5) và v2 (khung sạch chia hash → VAL 0 khung sạch) giữ làm hồ sơ |
| E1 | ✅ EXP-001 **DONE** v1.3: hiệu chuẩn T1 lệch ≤ 0,04; Qwen3-VL-2B G-579 F1 gộp 30,6 [20,3–41,5] vs GPT-6 74,4; C4 đạt. CA-010 (log cũ bị ghi đè, đã sửa `run_exp.py`) |
| E2 | ⏳ Gold **ứng viên** (chưa đóng băng): 289 khung = 229 có lỗi (≤ 60 / lớp) + 60 sạch, VAL v3; box mọi khung, mask ở khung lượt quay 1 (bent 8 · broken 9 · welded 9 · crushed 14 · long scratch 16 · deposit 24 · spaced 25 box có mask). 29 khoá (ảnh + anomaly_id + lớp) có 2 box + 2 mask → ghép 1-1 theo IoU (cách B, chờ Andy). Ảnh mẫu 28 tấm: `projects/hydro_sim/reports/gold_review_split_v3/`. **Chờ Andy xem mẫu (D4)** → đóng băng + GOLD_READY |
| E2 — D4 (Andy #196) | ❌ **Phát hiện khi xem mẫu:** ảnh bent_strand `C03:106_00` (khung C03_B01 435 / 438) — box + mask chuyên gia **nhỏ, không bao hết lỗi**; theo Andy lỗi thật chạy dọc **2 đường khe hở sợi (spaced strand)** không được gán → nhãn chuyên gia **thiếu / hẹp** so với cách Andy nhìn lỗi. Gold **chưa đóng băng**; chờ Andy chọn cách xử lý |
| **E2 ✅ (2026-10-12)** | Andy #217: nhãn chuyên gia đúng (đánh giá ban đầu do ảnh mẫu 1 lớp, CA-011; RPT-006 v1.1) · Andy #219 **"dùng A"** (gold = nhãn chuyên gia). Sửa **M2** (`data.rotated_aabb`, trùng CAL `axis_box` 3.864 / 3.864) → dựng lại + **đóng băng gold v1**, **GOLD_READY 7 / 7 lớp** (`projects/hydro_sim/gold/<lớp>/v1/`, 289 khung, 494 box, người xem D4 Andy Phan). README EXP-002 v0.2 soạn lại → chờ Andy duyệt |
| E2 — D4 tiếp (Andy #197–#199) | Kiểm đủ nhãn từng khung (V0): bent 106_00 khung 435 / 438 — **thiếu nhãn khe spaced strand thật**; broken 015_01 khung 402 — nhãn đúng, lỗi bị cắt ở mép ảnh; broken 004_00 khung 138 — **nhãn đủ** (welded + spaced có gán), ảnh mẫu bản 1 chỉ vẽ 1 lớp → **vẽ lại đủ mọi nhãn**: `projects/hydro_sim/reports/gold_review_split_v3_all_labels/` (28 ảnh, mỗi lớp một màu) |
| E3 (2026-10-12) | ✅ EXP-002 **v1.1 DONE** (xong 10:58): ĐẠT C0 + C4; F1 gộp 2B 33,3 [20,4–38,8] · 4B 30,5 [17,6–36,6]; theo lớp chỉ mô tả (1–5 nhóm đơn vị / lớp); lỗi dài / mảnh F1 ~0–2. Sự cố CA-012 (4B nạp 2 lần) đã sửa |
| E4 (2026-10-12) | ✅ phần không GPU (Andy #224): `src/lvl/geometry.py` (RLE, AABB, OBB, số kiểm, điểm tham chiếu, chuẩn hoá prompt; `geometry_version` "lvl.geometry 1.0") + `src/lvl/sam3_run.py` (giao diện segmenter, adapter `Sam3TrackerModel`, cổng licence trước khi nạp, sổ `logs/segmenter_usage.jsonl`, không có đường đọc gold); `lvl.masks` OBB gọi lại `geometry` (chấm FID-005 cùng cách tính). Test **T1–T3, T6–T10: 42 test xanh** (`test_lvl_geometry.py`, `test_lvl_sam3_gate.py`); khối `sam3` thật của hydro_sim qua cổng (hash LICENSE + revision khớp trọng số có sẵn, không tải). **Còn T0 (S0), T4, T5 — cần GPU**, làm sau E3 |

| Ghi chú (Andy #275, 2026-10-12) | **Gold + CVAT:** giai đoạn thử model (EXP-002 / 003 / 004) **không cần CVAT** — gold v1 = nhãn chuyên gia Hydro (FID-003 §3.4), phần FID-003 cho giai đoạn này **đã xong** (code, test T1–T7, GOLD_READY 7 / 7). CVAT (người gán gold, sửa nháp Stage 1 / 2, gán từ đầu khi NO) chỉ cần khi **thử toàn dây chuyền** → gộp vào kế hoạch toàn dây chuyền (#271, chưa có FID). Không mở EXP riêng cho CVAT |
| E3b (2026-10-12) | ⏳ EXP-004 (Qwen 2B / 4B trả **điểm**, cùng gold v1) đang chạy GPU — Andy #268 / #273 point bắt buộc |

> **Không có bước train.** Phase 1 = slide 3: thử VLM tìm vật (ô 3) và SAM 3 tạo mask (ô 4), chấm trên gold (ô 5). Train = Stage 2 (FID-007, chưa viết). GPU chỉ chạy **suy luận** model có sẵn.

## 1. Dataset
| Mục | Giá trị (nguồn, V0) |
|---|---|
| Tên | **Hydro-Québec CableInspect-AD** — video kiểm tra cáp điện trên không, lỗi bề mặt sợi cáp (LVL-DS-001) |
| Vai trò | **Khách giả `hydro_sim`** chạy thử quy trình cold start + đo; không phải LineVue, không quyết cho khách thật (quyết định 15) |
| Licence | CC BY-NC-SA 4.0 (không thương mại); Andy: "hydro được quyền sử dụng" |
| Quy mô | 4.798 khung · 3 cáp · 18 video · 3.864 box · 976 mask chuyên gia (**chỉ lượt quay 1**) · **7 lớp** · **193 lỗi vật lý** |
| 7 lớp (lớp mới độc lập) | spaced_strand · broken_strand · crushed · deposit · long_scratch · welded_strand · bent_strand — [project.yaml](../../../../configs/projects/hydro_sim.project.yaml) |
| Đơn vị độc lập | lỗi vật lý = cáp + `anomaly_id`; khung sạch → lùi về video (D-04, quyết định 19) |
| Miền | 3 cáp < 4 → không giữ cáp làm TEST (S6) |
| Tệp tại LVL | `data/raw/cableinspect_ad/` (ngoài git): **4.798 / 4.798 ảnh** PNG 1920 × 1080 + `cable_{1,2,3}.json` (box) + `cable_{1,2,3}_seg.json` (mask) — chép đủ, sha khớp nguồn (Andy #185) |
| Giới hạn | val / test cũ đã xem ở Auto_Label → **tái phân tích dữ liệu đã tiếp xúc**, không phải holdout mới (FID-009 §3.5) |

## 2. Chia dữ liệu theo FID-009 §3.5 (Hydro) — phép chia v2
| Mục | Luật (FID) | Ghi chú |
|---|---|---|
| Hai phép chia, gọi đúng tên | **v0.2 Auto_Label** chỉ để **hiệu chuẩn** (FID-001 T1); **v0.3-LVL** cho mọi kết luận theo lớp | G-cân (val + test v0.2) **bỏ** |
| Cách chia v0.3-LVL | **Bước B trên TOÀN BỘ nhóm lỗi** (Hydro đã có nhãn, không cần bước A hash): phân tầng đa mục tiêu theo lớp, lớp hiếm trước, nhóm lớn trước, không tách nhóm → **TRAIN / VAL / TEST mục tiêu 70 / 15 / 15 theo đơn vị của từng lớp** (RPT-022 Annex A: bent 8 / 2 / 2, welded 7 / 1 / 1) | **Phép chia v1 đã chạy (CT-014) dùng hash 70 / 30 trước → lệch FID** (vd welded 10 / 4 / 3, broken 25 / 3 / 3) → chạy lại **split_version 2**, giữ v1 làm hồ sơ |
| Khung sạch | Đơn vị video sạch chia cùng mục tiêu 70 / 15 / 15 (tất định) | nguồn âm tính cho gold |
| Vùng đệm thời gian | ≤ 5 khung giữa 2 tập trong cùng video → loại khung mới hơn, vẫn đếm | |
| Vùng đệm độ giống | tắt (chưa hiệu chỉnh) | |
| Kiểm | T14: bent strand ≥ 2 / 2 nếu khả thi, kiểm rò = 0; báo bảng lớp × tập | trước mọi GPU |
| Dùng | TRAIN: dev + tầng (a) SAM 3 · **VAL: nguồn gold (`decision`)** · TEST: khoá (`holdout`), mở 1 lần / bản model (S8) | |

## 3. Gold cân như các đợt trước (FID-003 nhánh Hydro + Andy #61 / #186)
| Mục | Luật |
|---|---|
| Nguồn | Chỉ khung **VAL v0.3-LVL** (FID-003 v2.0 §3.1) |
| Cân để so được | Như G-cân của EXP-001 (FID-001 T2): **mỗi lớp tối đa 60 khung có lớp đó, rải đều theo lỗi vật lý (seed 0) + 60 khung sạch** — cùng cỡ, cùng cách → so được với đợt trước |
| Nhãn | box chuyên gia (khung thẳng bao box xoay) cho **mọi** khung gold; **mask** chuyên gia chỉ ở khung lượt quay 1 → chấm mask trên phần có mask, ghi hạn chế |
| Kiểm + đóng băng | §3.3 FID-003: checklist, `annotation_hash`, `gold_role = decision`, `source: expert_labels_simulation`, xem mẫu thực tế (D4) → **GOLD_READY** từng lớp (FID-002) |
| Kết luận | lớp < 5 đơn vị ở gold → chỉ mô tả (Andy #70) |

## 4. Thử nghiệm — theo FID, theo thứ tự
| Bước | Việc | FID / tiêu chí | Dataset | GPU | Cần trước |
|---|---|---|---|---|---|
| **E0** | Chạy lại phép chia **v2** theo §2 (code `stratify` trên toàn bộ nhóm) + báo cáo | FID-009 §3.5, **T14**, kiểm rò = 0 | 4.798 khung | không | Andy duyệt kế hoạch |
| **E1** | **Đóng EXP-001**: hiệu chuẩn + chấm lại Qwen3-VL-2B đã chạy bằng code v2.0 | FID-001 **T1** (lệch ≤ 0,2 điểm), so **gộp** với GPT-6 / Qwen2.5 / InternVL / RF-DETR / YOLO trên G-579 | G-579 (v0.2, chỉ so mốc) | không | — |
| **E2** | Dựng **gold hydro_sim** §3 cho 7 lớp → GOLD_READY | FID-003 **T1–T6**, FID-002 trạng thái DEFINED → GOLD_READY | VAL v2 (cân) | không | E0 |
| **E3 = EXP-002** | **Qwen3-VL 2B + 4B** zero-shot từng lớp trên gold E2 (~ 400 khung × 7 lớp) | FID-001 **T3** (dev từ TRAIN v2), chấm box FID-001 §3.4 / FID-005 · tiêu chí C0 hợp lệ · C1 P / R / F1 + KTC theo lớp · C2 4B vs 2B · C4 ≤ 5,5 GB, ≤ 10 s / lượt, lỗi đọc ≤ 5 % · FID-002 GOLD_READY → DRAFTED → SCORED | gold E2 | **có**, ước ~ 4 h (2B 2,2 s · 4B 3,4 s / lượt, V0) | E2, README EXP-002 viết lại + Andy duyệt, commit |
| **E4** | Code **FID-004**: `geometry.py`, segmenter chung, adapter SAM 3 (`Sam3TrackerModel`), cổng licence, sổ dùng | FID-004 **T1–T3, T6–T10** (không GPU) | ảnh dựng sẵn | không | (song song E3) |
| **E5 = EXP-003** | **SAM 3**: S0 spike (T0) → T4 VRAM / T5 tất định → tầng **(a)** box + điểm tham chiếu từ mask chuyên gia khung **TRAIN** (trần chất lượng) → tầng **(b)** box Qwen E3 trên gold → chấm mask / box-từ-mask / **OBB** + "SAM 3 giúp hay hại" + bảng sai lớp | FID-004 **T0, T4, T5**, §5; FID-005 §3.2–3.6 | (a) TRAIN có mask · (b) gold E2 | **có**, giờ đo ở S0 | E3, E4, licence ✅ (#172), README EXP-003 + Andy duyệt |
| **E6** | Trình số từng lớp → **Andy quyết "good enough?" YES / NO** từng lớp | FID-005 §3.7 `decide.record` (không ngưỡng, OPN-04) | — | không | E5 |
| sau | So SAM 3 với SAM 2 / 2.1 | quyết định 22 | như E5 | có | E5 |

**Không chạy GPU** khi bước "Cần trước" chưa xong, README EXP chưa APPROVED, code chưa commit (CA-007, CA-009).

## 5. Andy cần quyết
1. Duyệt **kế hoạch v0.3** (E0 → E6), gồm: làm lại phép chia v2 theo FID-009 §3.5; gold cân như G-cân (≤ 60 khung / lớp + 60 sạch).
2. Sau E2: duyệt README **EXP-002** (soạn lại theo gold E2). Sau E3 + E4: duyệt README **EXP-003**.
