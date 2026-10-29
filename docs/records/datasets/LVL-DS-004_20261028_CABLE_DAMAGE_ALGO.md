# LVL-DS-004 — cable-damage-algo (break · heat_damage · wear) — chứa trọn RF100 Cable Damage + 614 ảnh thêm
ID: LVL-DS-004 | Version: v0.1 | Status: DRAFT | Date: 2026-10-28
Đường dẫn: `data/raw/cable_damage_algo/` (ngoài git) — chép từ `C:\Users\PC\Downloads\NewData\cable-damage-algo.v1i.coco.zip` (zip sha256 `9a184f984bf96967…`), [scripts/gom_dataset_ngoai.py](../../../scripts/gom_dataset_ngoai.py); `COPY_MANIFEST.json` trong thư mục. QĐ 163 (Andy #2065).

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Roboflow Universe — workspace `van-an-phan` ([cable-damage-algo-cvvdy](https://universe.roboflow.com/van-an-phan/cable-damage-algo-cvvdy)); **tác giả gốc chưa ghi rõ trong README** (V0). Andy tải 27/10, chép 28/10 |
| Licence (tệp licence, cho thương mại không) | **CC BY 4.0** (README.dataset.txt) |
| Công khai / riêng của khách (data_policy) | public |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | 2.000 ảnh xuất / 1.932 ảnh gốc · 3.546 box · `break` 1.182 (906 ảnh) · `heat_damage` 1.182 (892) · `wear` 1.182 (198) — **ba lớp bằng nhau tuyệt đối**, mỗi box một lớp (V0) · chưa có mã vết độc lập |
| sha256 các tệp nhãn chính | `train/_annotations.coco.json` 3906a2ecb856e3cf… · `valid/` 333f8a2b52d094ed… · `test/` 44e0b3d162eb0ac2… |
| Dùng cho (FID / EXP) | RPT-036 §10.7 — `heat_damage` → `overheating` (V2); 614 ảnh ngoài RF100 chỉ dùng sau khi xem lại nhãn |
| Ghi chú chất lượng | ⚠️ **`wear` đáng ngờ**: box nằm trên sợi trông lành, ảnh cáp thép (V2, Hình 8) + số đếm bằng nhau → **nghi nhãn sinh tự động / cân giả** — **không dùng `wear`** khi Andy chưa xem ~20 mẫu · trùng LVL-DS-003 trên 1.318 ảnh → **không trộn cả hai** vào cùng tập train / kiểm (rò rỉ) |
