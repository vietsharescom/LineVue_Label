# LVL-DS-005 — transmission-line.v3i (james-hif1g) — dây nhôm bện ngoài trời, 1 lớp `Defect`
ID: LVL-DS-005 | Version: v0.1 | Status: DRAFT | Date: 2026-10-28
Đường dẫn: `data/raw/transmission_line_v3i/` (ngoài git) — chép (sao chép, giữ nguồn) từ `D:\Auto_Label\data\raw\transmission-line.v3i.coco` (chỉ đọc, L3) bằng [scripts/gom_dataset_ngoai.py](../../../scripts/gom_dataset_ngoai.py); `COPY_MANIFEST.json` trong thư mục. QĐ 163 (Andy #2065).

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Roboflow Universe — workspace **`james-hif1g`** ([transmission-line-za0xt](https://universe.roboflow.com/james-hif1g/transmission-line-za0xt)); nghi là dữ liệu James / Kinectrics tự gom (V3 — RPT-035 §6.4, chưa hỏi James) |
| Licence (tệp licence, cho thương mại không) | **CC BY 4.0** (README.dataset.txt) |
| Công khai / riêng của khách (data_policy) | public |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | 1.185 ảnh xuất (640 × 640, có tăng mẫu) / ~493 ảnh gốc (tên trước hậu tố `.rf.`) · 2.798 box · 1 lớp `Defect` · box chiếm ~1,1 % ảnh (V0) |
| sha256 các tệp nhãn chính | `train/_annotations.coco.json` c26e238f16924393… · `valid/` fc8e9cdeb63c63c8… · `test/` 9da99dd38e154597… |
| Dùng cho (FID / EXP) | RPT-036 §10.6 — **vẽ lại theo Class Card v1.6**: sợi đứt / chĩa → `damage` / `bird_caging`; **mảng trắng bong trên nền đen → ứng viên `corrosion` / `discolouration`** (V3, Andy xác nhận) |
| Ghi chú chất lượng | 1 lớp trộn nhiều dạng → không dùng nhãn gốc làm lớp; chia train / kiểm **theo ảnh gốc** (các bản tăng mẫu đi cùng nhau) |
