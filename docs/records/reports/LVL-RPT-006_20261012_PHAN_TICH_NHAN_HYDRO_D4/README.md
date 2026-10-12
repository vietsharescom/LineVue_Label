# LVL-RPT-006 — Phân tích nhãn chuyên gia Hydro khi dựng gold hydro_sim: quy trình, xem mẫu D4, Andy đối chiếu chuyên gia
ID: LVL-RPT-006 | Version: v1.1 | Status: DRAFT | Date: 2026-10-12
Truy vết: SRS-CS-002, SRS-CS-003 (SL1-2 gold) · LVL-FID-003 v2.0 §3.4 (nhánh Hydro, D4 "xem mẫu thực tế trước khi dùng") · LVL-FID-009 v1.0 §3.5 · LVL-RPT-005 v1.0 bước E2 · LVL-DS-001 · LVL-REF-002 (cách đọc nhãn) · CA-011

## Version History
| Version | Ngày | Thay đổi |
|---|---|---|
| v1.0 | 2026-10-12 | Bản đầu — Andy #214: "ghi vào báo cáo phân tích dataset, quy trình, có trích dẫn hình ảnh của Andy và chuyên gia" (sau khi Andy xem mẫu #196–#213) |
| v1.1 | 2026-10-12 | **Sửa kết luận** — Andy #217 (so ảnh 348 bản 1 với bản đủ nhãn): "kiểm lại thư mục chuyên gia họ làm đúng. hình Claude đưa tôi sai … tôi sửa sai nhiều". Đánh giá "nhãn chuyên gia khác / thiếu" ở v1.0 **phần lớn do ảnh mẫu bản 1 của Claude chỉ vẽ một lớp** (CA-011). Thêm §0; §1 v1.0 giữ làm hồ sơ, không còn hiệu lực |

## 0. Kết luận (v1.1 — thay §1)
1. **Nhãn chuyên gia Hydro đúng** — Andy kiểm lại bằng ảnh **vẽ đủ nhãn** (`figs/chuyen_gia_du_nhan/`) và xác nhận (#217). Claude đọc nhãn đúng, trùng Auto_Label 3.604 / 3.604 (§4).
2. **Nguyên nhân Andy đánh giá "sai / thiếu" ở lần xem đầu:** ảnh mẫu bản 1 (Andy chụp ở `figs/andy/`) **chỉ vẽ nhãn của một lớp mỗi ảnh**, nên các nhãn khác của cùng khung không hiện. Ví dụ khung C03_B02_000348: ảnh bản 1 chỉ có spaced 092_00; ảnh đủ nhãn có thêm **broken 092_00** (đúng chỗ Andy khoanh cam) và **bent 107_00** (đúng chỗ Andy vạch xanh dương). Tương tự khung 138, 163, 177, 189, 201, 402, 474. Lỗi của Claude — **CA-011**.
3. Các chỗ Andy đánh dấu ở §3 phần lớn **trùng nhãn chuyên gia đã có** (chuyên gia gán đủ hơn ảnh bản 1 thể hiện). Cột "Loại khác" ở §3 viết theo ảnh bản 1 → **không còn dùng để kết luận** về chất lượng nhãn.
4. Bài học: tài liệu xem mẫu phải vẽ **đủ mọi nhãn** của khung (LVL-REF-002 §3.4 mục 1); kiểm định lượng trước khi kết luận về nhãn (§4).
5. Hệ quả: gold hydro_sim dùng **nhãn chuyên gia Hydro** là hợp lý (PA-017 cách A) — chờ Andy xác nhận.

## 1. Kết luận nhanh (v1.0 — KHÔNG CÒN HIỆU LỰC, giữ làm hồ sơ; xem §0)
1. **Claude đọc nhãn chuyên gia ĐÚNG, trùng Auto_Label:** so với manifest của CAL (`D:\Auto_Label\data\processed\manifest\`), **3.604 / 3.604 box góc xoay 0 trùng tuyệt đối** (IoU 1,0), gồm mọi box Andy chỉ ra (§4). Tệp box và tệp mask (độc lập) khớp nhau IoU trung vị **0,62** — đọc sai thì ≈ 0.
2. **Nhưng theo mắt Andy, nhãn chuyên gia Hydro khác chuẩn của Andy ở hầu hết khung đã xem: 14 / 15 khung** (§3). Kiểu khác lặp lại: (a) **spaced strand** (khe hở sợi) không gán hoặc box không bám khe; (b) **deposit** bao không hết vết; (c) **long scratch** gán thành box dài gần hết ảnh, mức "light", Andy không thấy vết; (d) **gọi lớp khác**: chỗ Andy thấy deposit / spaced thì chuyên gia gọi welded / bent; (e) vết **"light"** (crushed, deposit) Andy không coi là lỗi.
3. **Mức "light" là phần lớn định nghĩa lớp của Hydro** trong gold ứng viên: bent 21 / 21 · crushed 34 / 34 · long scratch 119 / 119 · spaced 115 / 124 · deposit 65 / 73 (broken, welded: không có "light") → bỏ "light" thì 5 / 7 lớp gần như rỗng.
4. **Lỗi của Claude trong quá trình:** ảnh mẫu bản đầu chỉ vẽ **một lớp mỗi ảnh** → Andy tưởng thiếu nhãn ở 5 khung có nhãn thật (CA-011, đã sửa: vẽ đủ nhãn, mỗi lớp một màu). Ngoài ra ~86 box xoay vượt mép ảnh LVL cắt khác quy tắc **M2** của CAL (chưa sửa, không thuộc các khung tranh luận).
5. **Hệ quả cho thí nghiệm:** gold lấy nguyên nhãn Hydro thì số chấm Qwen / SAM 3 phản ánh **chuẩn của chuyên gia Hydro** (so được với Auto_Label), không phải chuẩn của Andy. **Andy quyết** gold: nhãn Hydro (A) hay gán lại theo chuẩn Andy (B) — chờ (#213).

## 2. Quy trình đã làm (RPT-005 E0–E2)
| Bước | Làm gì | Kết quả (V0) |
|---|---|---|
| Dữ liệu | Chép đủ 4.798 ảnh + 3 tệp mask từ `D:\Auto_Label\data\raw\CableInspect-AD\` (chỉ đọc) | 4.798 / 4.798 khung khớp nhãn; sha256 6 tệp nhãn / mask khớp nguồn |
| Chia (FID-009 §3.5) | Bước B trên toàn bộ nhóm lỗi, 70 / 15 / 15 theo lỗi của từng lớp; khung sạch phân tầng như một lớp | Phép chia **v3**: bent 11 / 2 / 2 · broken 21 / 5 / 5 · crushed 21 / 4 / 4 · deposit 27 / 6 / 6 · long scratch 16 / 4 / 4 · spaced 57 / 12 / 12 · welded 11 / 3 / 3; rò 0 |
| Gold ứng viên (FID-003 nhánh Hydro) | Từ VAL: ≤ 60 khung / lớp rải theo lỗi + 60 khung sạch (cân như G-cân EXP-001) | 289 khung; box mọi khung, mask chỉ ở khung lượt quay 1 |
| Nối box ↔ mask | Theo ảnh + `anomaly_id` + lớp (CAL-RPT-022 luật 2) | 29 khoá có 2 box + 2 mask → ghép 1-1 theo IoU (cách B) |
| **Xem mẫu D4** (FID-003 D4, quyết định 20) | Ảnh mẫu 4 / lớp → Andy xem, vẽ đánh dấu | §3 |
| Kiểm cách đọc | So với `manifest.py` CAL + manifest CAL trên đĩa | §4 |

## 3. Andy đối chiếu chuyên gia — từng khung
Màu nét Andy: **xanh dương = spaced strand**, **cam = vết Andy thấy là lỗi** (deposit / sợi bung). Ảnh "chuyên gia" vẽ **đủ mọi nhãn** của khung, mỗi lớp một màu (chú giải góc trên trái).

| Khung | Nhãn chuyên gia (đủ) | Andy nhận xét | Loại khác | Ảnh Andy | Ảnh chuyên gia (đủ nhãn) |
|---|---|---|---|---|---|
| C03_B01_000438 | bent 106_00 (mask) · deposit 105_03 | "đúng ra vẽ theo 2 đường xanh = khe spaced strand; box / mask chuyên gia nhỏ, không bao hết lỗi" | thiếu spaced · bent hẹp | [andy](figs/andy/C03_B01_frame_000438_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_B01_frame_000438_chuyen_gia.jpg) |
| C03_B01_000435 | bent 106_00 (mask) · deposit 105_03 | "tương tự" | thiếu spaced · bent hẹp | [andy](figs/andy/C03_B01_frame_000435_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_B01_frame_000435_chuyen_gia.jpg) |
| C01_A03_000402 | broken 015_01 (khung cuối, ra mép) · deposit 015_02 · spaced 015_03 | đánh dấu 2 khe | lỗi bị cắt ở mép; spaced có gán | [andy](figs/andy/C01_A03_frame_000402_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A03_frame_000402_chuyen_gia.jpg) |
| C01_A03_000138 | broken 004_00 · **welded 004_00** · spaced 004_01 | khung xanh đậm (Andy) = spaced strand; 2 khe phải | Andy: spaced ↔ chuyên gia: **welded**; khe phải có gán spaced | [andy](figs/andy/C01_A03_frame_000138_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A03_frame_000138_chuyen_gia.jpg) |
| C03_B01_000474 | broken 092_00 (mask) · spaced 092_00 · long scratch 106_01 · bent 107_00 | đánh dấu khe | mask broken dài hơn box broken nhiều | [andy](figs/andy/C03_B01_frame_000474_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_B01_frame_000474_chuyen_gia.jpg) |
| C03_B01_000483 | broken 092_00 (mask) · bent 107_00 (mask) | đánh dấu 1 khe | khe Andy ≈ nhãn **bent** của chuyên gia | [andy](figs/andy/C03_B01_frame_000483_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_B01_frame_000483_chuyen_gia.jpg) |
| C03_A02_000544 | crushed 090_02 (light; nhất quán 12 khung / 3 lượt) | "sai, không bị lỗi nhưng vẫn vẽ" | "light" Andy không coi là lỗi; phóng to thấy 4 đốm sáng → [zoom](figs/chuyen_gia_du_nhan/zoom_crushed_C03_090_02.jpg) | [andy](figs/andy/C03_A02_frame_000544_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_A02_frame_000544_chuyen_gia.jpg) |
| C01_B03_000068 | deposit 023_01 (light) | "không lỗi nhưng vẽ" | "light" | [andy](figs/andy/C01_B03_frame_000068_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_B03_frame_000068_chuyen_gia.jpg) |
| C03_B03_000318 | deposit 105_03 (box) | "chưa bao hết vết deposit; thiếu spaced strand" | deposit hẹp · thiếu spaced | [andy](figs/andy/C03_B03_frame_000318_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_B03_frame_000318_chuyen_gia.jpg) |
| C01_A03_000163 | **welded 005_00** · long scratch 004_03 / 004_04 / 005_01 | "vẽ sai: vết tròn = deposit; khe xanh = spaced; các box chữ nhật chưa đúng" | Andy: deposit ↔ chuyên gia: **welded**; thiếu spaced; long scratch dài | [andy](figs/andy/C01_A03_frame_000163_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A03_frame_000163_chuyen_gia.jpg) |
| C01_A02_000189 | long scratch 005_01 / 004_04 (dài gần hết ảnh) · spaced 005_03 | "chỉ có lỗi xanh (spaced) của Andy; box sai" | long scratch dài, Andy không thấy vết | [andy](figs/andy/C01_A02_frame_000189_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A02_frame_000189_chuyen_gia.jpg) |
| C01_A02_000177 | welded 005_00 (mép trái) · long scratch 005_01 / 004_04 | "box xanh lá sai trầm trọng" | Andy: deposit ↔ welded; long scratch dài; thiếu spaced | [andy](figs/andy/C01_A02_frame_000177_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A02_frame_000177_chuyen_gia.jpg) |
| C01_A03_000183 | long scratch 004_04 / 005_01 | "không lỗi mà vẫn vẽ" | long scratch "light" | [andy](figs/andy/C01_A03_frame_000183_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A03_frame_000183_chuyen_gia.jpg) |
| C01_A02_000201 | welded 006_00 · spaced 006_00 · long scratch 005_01 / 004_04 | "sai trầm trọng" (vết tròn, khe) | Andy: deposit ↔ welded; box spaced không bám khe | [andy](figs/andy/C01_A02_frame_000201_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A02_frame_000201_chuyen_gia.jpg) |
| C03_B02_000348 | broken 092_00 · bent 107_00 · spaced 092_00 | "sai" (sợi bung dưới = cam; khe = xanh) | sợi bung có gán broken; khe Andy ↔ bent | [andy](figs/andy/C03_B02_frame_000348_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C03_B02_frame_000348_chuyen_gia.jpg) |
| C01_A01_000042 | welded 005_00 (mask) | đánh dấu cam dọc sợi | (chưa ghi nhận xét chữ) | [andy](figs/andy/C01_A01_frame_000042_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A01_frame_000042_chuyen_gia.jpg) |
| C01_A03_000132 | welded 004_00 (box) | khoanh cam sợi bung + vạch cam | (chưa ghi nhận xét chữ) | [andy](figs/andy/C01_A03_frame_000132_andy.jpg) | [chuyên gia](figs/chuyen_gia_du_nhan/C01_A03_frame_000132_chuyen_gia.jpg) |
Nguồn ảnh Andy: `C:\Users\PC\Pictures\New folder (3)\` (17 ảnh chụp 2026-10-11 23:50 → 10-12 00:07), gán khung theo tên tệp hiện trên thanh tiêu đề ảnh chụp. Nhận xét chữ = lời Andy trong chat (#196–#210).

## 4. Kiểm cách đọc nhãn (V0, chi tiết ở LVL-REF-002)
| Phép kiểm | Kết quả |
|---|---|
| LVL ↔ manifest CAL, box góc 0 | **3.604 / 3.604 trùng tuyệt đối** |
| LVL ↔ manifest CAL, box xoay (260) | IoU trung vị 0,58 — manifest CAL trên đĩa là bản cũ (không `schema_version`, bỏ góc xoay; CAL ghi "sẽ dựng lại", CT-139) |
| Box chuyên gia ↔ khung bao mask chuyên gia (976 lỗi có cả hai) | IoU trung vị 0,62; ≥ 0,5: 66 % (welded 0,78 · long scratch 0,72 · deposit 0,69 · bent 0,64 · crushed 0,59 · broken 0,57 · spaced 0,49) |
| Khoá nối (ảnh + anomaly_id + lớp) | 29 khoá mask trùng (đều có số box bằng số mask) — chuyên gia vẽ 1 lỗi thành 2 vùng |

## 5. Gradation trong gold ứng viên (V0)
| Lớp | Phân bố |
|---|---|
| bent_strand | light 21 |
| broken_strand | partial 19 · extracted 45 · complete 5 |
| crushed | light 34 |
| deposit | light 65 · important 8 |
| long_scratch | light 119 |
| spaced_strand | light 115 · important 9 |
| welded_strand | deep 14 · partial 40 |

## 6. Việc mở
- **Andy chọn gold** (#213): **A** nhãn Hydro (so được Auto_Label, chỉ so tương đối) · **A + B sau** · **B** gán lại theo chuẩn Andy (cần CVAT, FID-003 Q2).
- Sửa quy tắc **M2** cho box xoay vượt mép (`src/lvl/data.py rotated_aabb`) cho khớp CAL trước khi đóng băng gold.
- Gold **chưa đóng băng**; EXP-002 chưa chạy.
