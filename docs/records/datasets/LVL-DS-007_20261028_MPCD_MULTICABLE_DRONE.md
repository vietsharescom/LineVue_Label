# LVL-DS-007 — MPCD (Merged Public Power Cable Dataset, PowerLine-MTYOLO) — ảnh drone: sợi đứt + mask cáp
ID: LVL-DS-007 | Version: v0.2 | Status: DRAFT — **TẠM BỎ KHỎI KẾ HOẠCH** | Date: 2026-10-28
**ĐÍNH CHÍNH v0.2 (2026-10-28, kiểm kê V0 — LVL-RPT-040 §4b.3b; Andy #2196 "ok all"):** `data/raw/mpcd_multicable/` **không tồn tại**; nguồn `C:\Users\PC\Downloads\NewData\MulticableData` **không còn** (NewData chỉ còn `Andytest\`); không thấy `*multicable*` / `*mpcd*` trong Downloads / Desktop / Documents / `_inbox`. Quyết định: **tạm bỏ khỏi kế hoạch** (AutoLine không dùng) tới khi Andy có lại bản; licence dữ liệu vẫn chưa kiểm.
Đường dẫn (bản v0.1, không có trên đĩa): `data/raw/mpcd_multicable/` (ngoài git) — chép từ `C:\Users\PC\Downloads\NewData\MulticableData` bằng [scripts/gom_dataset_ngoai.py](../../../scripts/gom_dataset_ngoai.py) (bỏ 4 tệp `.cache` pickle — không tin cậy); `COPY_MANIFEST.json` trong thư mục. QĐ 163 (Andy #2065).

| Mục | Giá trị |
|---|---|
| Nguồn (ai cung cấp, URL / email, ngày nhận) | Benelmostafa & Medromi, *Drones* 2025, 9, 505 ([doi:10.3390/drones9070505](https://doi.org/10.3390/drones9070505)); bài ghi dữ liệu + code ở GitHub `phd-benel/PowerLine-MTYOLO` (V1 — đọc PDF `drones-09-00505.pdf` kèm theo); MPCD gộp 5 bộ Roboflow (Daydantuacaothe1 1.820 · Daknonggd3 58 · 110_daydan_tua 100 · Ddan_ct_tua 70 · 110_daydan_tua (tthpc) 116), đã lọc trùng giữa nguồn |
| Licence (tệp licence, cho thương mại không) | bài báo CC BY 4.0; **licence của dữ liệu / repo GitHub CHƯA KIỂM** → chưa dùng cho model giao khách tới khi kiểm |
| Công khai / riêng của khách (data_policy) | public |
| Số ảnh / số nhãn / số lớp / đơn vị độc lập | 1.871 ảnh 640 × 640 (train2017 1.497 · val2017 374) · `detection_brokencable` 1.906 box (YOLO txt, 1 lớp) · `seg_cable` 2.501 đối tượng mask cáp (1.869 ảnh) — V0 |
| sha256 các tệp nhãn chính | nhãn là 3.742 tệp YOLO txt — kích thước từng tệp trong COPY_MANIFEST.json; PDF bài báo chép kèm |
| Dùng cho (FID / EXP) | **miền drone — dataset riêng** (RPT-035 #1971), **không trộn** với ảnh robot LineVue; mask cáp có thể thử cho tách dải cáp (S0 / S2, RPT-036 §2c) |
| Ghi chú chất lượng | ảnh chụp xa, dây mảnh, box to (V2, Hình 8 RPT-036); 2 hình `LVL-REF-004/figs/drones-09-00505-g001/g009.png` (Andy đặt) nhiều khả năng từ bài này (V3) |
