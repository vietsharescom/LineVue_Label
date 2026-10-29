# LVL-DS-006 — high-voltage-transmission-lines.v1i — nhãn cấp ảnh (Stains · Cracks · Metal_Cable)
ID: LVL-DS-006 | Version: v0.3 | Status: DRAFT — **ĐÃ XOÁ KHỎI LVL 2026-10-28** | Date: 2026-10-28
**v0.3 (2026-10-28, Andy #2200–#2204 "xoá data trừ linevue"):** `data/raw/High voltage transmission lines.v1i.coco/` **đã xoá** (đã chứng minh trùng 1.283 / 1.283 tệp với nguồn). **Bản còn lại: `D:\Auto_Label\data\raw\high-voltage-transmission-lines.v1i.coco\`**. Danh sách sha256: `reports/LVL-RPT-040_…/bang_chung_xoa_data_raw/ds006_sha256.json`.
**ĐÍNH CHÍNH v0.2 (2026-10-28, kiểm kê V0 — LVL-RPT-040 §4b.3b; Andy #2196 "ok all"):** đường dẫn thật là **`data/raw/High voltage transmission lines.v1i.coco/`** (tạo 28/10 15:13–15:14; 1.278 ảnh / 1.283 tệp, **trùng 1.283 / 1.283 tệp sha256** với nguồn `D:\Auto_Label\data\raw\high-voltage-transmission-lines.v1i.coco`); thư mục `hv_transmission_lines_v1i/` **không tồn tại**; **không có `COPY_MANIFEST.json`** (bằng chứng trùng: `reports/LVL-RPT-040_…/kiem_ke_dataset_20261028.json` cặp so với nguồn chạy ngày 28/10). Quyết định: **sửa thẻ theo tên thư mục**, không đổi tên dữ liệu.
Đường dẫn (bản v0.1, sai tên): `data/raw/hv_transmission_lines_v1i/` (ngoài git) — chép từ `D:\Auto_Label\data\raw\high-voltage-transmission-lines.v1i.coco` (chỉ đọc, L3; bản zip trong Downloads\NewData **trùng 100 %** ảnh gốc — V0) bằng [scripts/gom_dataset_ngoai.py](../../../scripts/gom_dataset_ngoai.py); `COPY_MANIFEST.json` trong thư mục. QĐ 163 (Andy #2065).

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Roboflow Universe — workspace `van-an-phan` ([high-voltage-transmission-lines-fwwpe-dblzk](https://universe.roboflow.com/van-an-phan/high-voltage-transmission-lines-fwwpe-dblzk)); tác giả gốc chưa ghi trong README (V0) |
| Licence (tệp licence, cho thương mại không) | **CC BY 4.0** (README.dataset.txt) |
| Công khai / riêng của khách (data_policy) | public |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | 1.278 ảnh xuất / 490 ảnh gốc · `Moderate_condition_Stains` 400 (400 ảnh) · `Out_of_use_Cracks` 86 (78) · `Metal_Cable` 404 (400) · box ôm **cả đoạn dây** (12–25 % ảnh) → **nhãn cấp ảnh** (V0) |
| sha256 các tệp nhãn chính | `train/_annotations.coco.json` 77ed569ed95c5461… · `valid/` 58ebda2c68e02201… · `test/` a7a7d55676237ce1… |
| Dùng cho (FID / EXP) | RPT-036 §10.6 — "Cracks" (V2: thực ra là **sợi đứt / bung**) → vẽ lại thành `damage` / `bird_caging`; "Stains" → `discolouration` / `surface_dirt` **chỉ khi** vẽ lại thấy vết |
| Ghi chú chất lượng | "Stains": 4 mẫu ngẫu nhiên gần như cùng một ảnh (V2) → lọc gần trùng; không dùng box gốc cho detector |
