# LVL-DS-001 — Hydro-Québec CableInspect-AD (dataset thử / dự án mô phỏng) + gói chia dùng chung v1
ID: LVL-DS-001 | Version: v0.2 | Status: DRAFT — **ĐÃ XOÁ KHỎI LVL 2026-10-28** | Date: 2026-10-11
**v0.2 (2026-10-28, Andy #2200–#2204 dọn ổ đĩa — "xoá data trừ linevue"):** `data/raw/cableinspect_ad/` (4.807 tệp, 12,4 GB) **đã xoá khỏi LVL** sau khi so sha256 từng tệp: **4.806 / 4.806 tệp trùng** bản gốc `D:\Auto_Label\data\raw\CableInspect-AD\` (LVL thêm đúng 1 tệp `COPY_MANIFEST.json`). **Bản còn lại duy nhất trên máy: `D:\Auto_Label\data\raw\CableInspect-AD\`** — không được xoá nếu chưa có bản khác (AutoLine nhập từ đây ở GĐ 2). Bằng chứng: `reports/LVL-RPT-040_…/bang_chung_xoa_data_raw/` (`hydro_lvl_vs_auto_label.json`, `cableinspect_ad_sha256_luc_chep.json`). `data/share/LVL-DS-001_hydro_split_v1` (bảng chia gửi nhóm, 1 MB) **cũng đã xoá** — bảng gốc `hydro_split_seed0.csv` vẫn ở Auto_Label CAL-FID-102. Hệ quả LVL: 2 test đọc Hydro (`test_lvl_gold`, `test_lvl_split`) nay **bỏ qua (skipped)**.
Đường dẫn: **đã chép đủ** vào `data/raw/cableinspect_ad/` (ngoài git) — 4.798 ảnh PNG (12,07 GB) + `cable_{1,2,3}.json` + `cable_{1,2,3}_seg.json` (mask), từ `D:\Auto_Label\data\raw\CableInspect-AD\` (chỉ đọc); 2026-10-11: 804 ảnh (EXP-001) + 3.994 ảnh + 3 tệp mask (Andy #185); kiểm V0: 4.798 / 4.798 khung khớp nhãn, sha256 6 tệp nhãn / mask khớp nguồn; danh sách + cỡ từng tệp: `data/raw/cableinspect_ad/COPY_MANIFEST.json` · gói chia: `data/share/LVL-DS-001_hydro_split_v1/` + `.zip` (ngoài git) · phép chia LVL: `projects/hydro_sim/split/v1/` (FID-009 v0.3-LVL)

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Hydro-Québec CableInspect-AD, nhận qua dự án Auto_Label (đọc từ `D:\Auto_Label\data\raw\CableInspect-AD\`, quyết định 14). Bảng chia gốc: Auto_Label CAL-FID-102 `hydro_split_seed0.csv` (chép nguyên văn) |
| Licence (tệp licence, cho thương mại không) | **CC BY-NC-SA 4.0** (`license.txt` dòng 1; `licenses` trong `cable_*.json`) — **không thương mại**, ghi nguồn, chia sẻ cùng licence. ~~Chỉ dùng **đo nội bộ**; không giao model train trên bộ này cho khách~~ → **QĐ 161 (Andy 2026-10-27, #2058): Kinectrics có giấy phép** — Hydro được dùng làm dữ liệu huấn luyện cho model LineVue (kể cả giao Kinectrics); vẫn ghi nguồn Hydro-Québec; văn bản giấy phép chưa có trong repo (lưu khi có). QĐ 162: toàn bộ 4.798 ảnh làm nền huấn luyện + kết hợp LineVue (LVL-RPT-036) |
| Công khai / riêng của khách (data_policy) | **public** — Andy 2026-10-11: "hydro được quyền sử dụng" (Q7, kể cả tập test) |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | 4.798 khung video (3 cáp, 18 video) · 3.864 box (260 box có góc ≠ 0; 184 có \|góc\| ≥ 0,5°, theo CAL-RPT-022 v1.1) · 976 mask (chỉ lượt quay 1) · 7 lớp · 193 lỗi vật lý (37 lỗi mang > 1 lớp) · 7 mức gradation (LVL không dùng) — V0 đếm 2026-10-11. Chia: train 2.514 · val 579 · test 790 · excluded 915 |
| sha256 các tệp nhãn chính | `cable_1.json` 600cb93f…b7c49 · `cable_2.json` f6426cae…f491e · `cable_3.json` fb7479fb…fad7 · mask `cable_1_seg.json` 4059da6a… · `cable_2_seg.json` 4812025f… · `cable_3_seg.json` 349b1b33… (đủ trong `COPY_MANIFEST.json`) · zip gói chia v1 02a25a81…ba64237 (đủ trong `package_stats.json`) |
| Dùng cho (FID / EXP) | LVL-FID-001, LVL-EXP-001 (gold G-579 + G-cân) · gói chia gửi bạn trong nhóm (#64) |
| Ghi chú chất lượng | Tài liệu đặc tả + EDA đầy đủ: **CAL-RPT-022 v1.1** (`D:\Auto_Label\docs\deliverables\CAL-RPT-022_20261009_DATASET_SPEC_AND_EDA_v1.1.docx`, Andy, 09/10; V1 — số tính từ JSON gốc; 10 luật §6). Điểm chính: mỗi lỗi vật lý xuất hiện ~15 khung → **chia và đếm theo lỗi vật lý**; box xoay → xoay quanh tâm, chiều kim đồng hồ (y hướng xuống), lấy khung thẳng bao ngoài, cắt theo ảnh; nối box ↔ mask theo ảnh + anomaly_id + lớp (không theo id); bỏ dải xanh đáy ảnh; mòn tự nhiên không phải lỗi. Lớp hiếm: bent 15 lỗi, welded 17 (đếm mọi lỗi mang lớp) → val / test chỉ 1–7 lỗi / lớp; RPT-022 khuyên kiểm chéo theo cáp (§8.5). Bảng chia hiện tại **không cân lớp** (RPT-022 Annex A khuyên chia cân lớp theo lỗi — chưa làm, sẽ đổi mọi mốc cũ) |

## Gói chia dùng chung v1 (`LVL-DS-001_hydro_split_v1.zip`, 89.171 byte, không có ảnh; README đã thêm luật xoay box, đếm theo lỗi vật lý, dải xanh, mòn tự nhiên theo CAL-RPT-022 v1.1)
Sinh bằng [make_share_split.py](../../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/make_share_split.py). README tiếng Anh cho người nhận: [SHARE_README_EN.md](../../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/SHARE_README_EN.md). Kiểm V0 ngày 2026-10-11: K10 ⊂ K25 ⊂ K40 ở cả 3 seed; train K-shot chỉ có khung `train`; gold chỉ có khung `val` / `test`; 0 dòng sai.

| Tệp | Khung (sạch) | Khung theo lớp: spaced · broken · crushed · deposit · long scratch · welded · bent |
|---|---|---|
| `lvl_train_K10_per_class_s0` | 79 (10) | 28 · 19 · 13 · 12 · 12 · 12 · 11 |
| `lvl_train_K25_per_class_s0` | 194 (25) | 72 · 40 · 28 · 31 · 32 · 39 · 26 |
| `lvl_train_K40_per_class_s0` | 303 (40) | 104 · 62 · 46 · 49 · 49 · 56 · 40 |
| `lvl_gold_G579_val` | 579 (243) | 128 · 38 · 68 · 75 · 43 · 56 · 10 |
| `lvl_gold_Gbal_val_test` | 442 (60) — 237 val + 205 test | 140 · 89 · 87 · 76 · 60 · 61 · 76 |
Seed 1, 2: xem `package_stats.json`.
- K-shot: mỗi lớp ≥ K khung (rải theo lỗi vật lý) + K khung sạch. K tối đa 40 vì bent strand chỉ có 44 khung train.
- Gửi đi → chép bản đã gửi vào `docs/records/sent/` + SENT_LOG (AIMS §4), **khi Andy báo đã gửi**.
