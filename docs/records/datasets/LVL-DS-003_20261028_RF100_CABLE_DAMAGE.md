# LVL-DS-003 — RF100 Cable Damage (break · thunderbolt) — nguồn chính cho `overheating`
ID: LVL-DS-003 | Version: v0.1 | Status: DRAFT | Date: 2026-10-28
Đường dẫn: `data/raw/rf100_cable_damage/` (ngoài git) — chép từ `C:\Users\PC\Downloads\NewData\cable damage.v1i.coco.zip` (zip sha256 `f15f5c286618da1d…`), giải nén an toàn bằng [scripts/gom_dataset_ngoai.py](../../../scripts/gom_dataset_ngoai.py); danh sách tệp + sha256: `data/raw/rf100_cable_damage/COPY_MANIFEST.json`. QĐ 163 (Andy #2065).

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Roboflow Universe — bản xuất từ workspace `van-an-phan` ([cable-damage-hlnfk](https://universe.roboflow.com/van-an-phan/cable-damage-hlnfk)); tác giả gốc **St Hedgehog Yusupov** (project `kanaaat`); thuộc benchmark **RF100** (README.dataset.txt, V0). Andy tải 27/10, chép vào LVL 28/10 |
| Licence (tệp licence, cho thương mại không) | **CC BY 4.0** (README.dataset.txt) — cho thương mại, **phải ghi nguồn** |
| Công khai / riêng của khách (data_policy) | public |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | 1.318 ảnh (= ảnh gốc, không tăng mẫu) · 1.512 box · 2 lớp: `break` 822 (767 ảnh) · `thunderbolt` 690 (584 ảnh) · cỡ 632 × 480 (575) / 1920 × 1080 (568) / 1080 × 1920 (87) · **chưa có mã vết độc lập** — 568 ảnh 1920 × 1080 có thể là khung video cùng vết (chưa lọc gần trùng) — V0 [RPT-036 §10.7](../reports/LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN/README.md) |
| sha256 các tệp nhãn chính | `train/_annotations.coco.json` b29d3a3fe1743b8d… · `valid/` 95a66fae47e334b8… · `test/` 71da984f22c9c065… (đủ trong COPY_MANIFEST.json) |
| Dùng cho (FID / EXP) | RPT-036 §10.7 — `thunderbolt` → **`overheating`** (V2 nhìn mẫu: hồ quang / kim loại chảy); `break` → `damage` (broken) / `bird_caging` (sợi chĩa); chưa có EXP |
| Ghi chú chất lượng | ⊂ `cable_damage_algo` (LVL-DS-004, 1.318 / 1.318 ảnh gốc chung) · `cable-damage-fsod-clca` ⊂ bộ này (không chép) · bài Sensors 2026 dùng bộ này làm kiểm ngoài · cần: lọc gần trùng → đếm vết độc lập; Andy xem ~40 mẫu thunderbolt chốt quy đổi |
