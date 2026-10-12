# LVL-REF-002 — Hướng dẫn đọc dữ liệu Hydro CableInspect-AD và tệp Auto_Label (nhãn, mask, manifest, phép chia)
ID: LVL-REF-002 | Version: v1.0 | Status: DONE | Date: 2026-10-12
Nguồn: `data/raw/cableinspect_ad/readme.txt` (Hydro-Québec) · `D:\Auto_Label\src\autolabel\data\manifest.py` (`load_cableinspect`, `rotated_corners`, `axis_box`, M2) · `docs/iso/CAL_REFERENCES.md` bản trong git `7c26a70^` (dòng "Dữ liệu Hydro gốc") · kiểm V0 phiên LVL-SES-20261011-05 (Andy #212) | Độ tin cậy: V1 nguồn gốc (code + readme), V0 kiểm bằng lệnh | Thẻ: Hydro, CableInspect-AD, nhãn, mask, Auto_Label, CAL

## 1. Tóm tắt
1. Nhãn Hydro = COCO: `cable_N.json` (box + `attributes.rotation / gradation / anomaly_id`), `cable_N_seg.json` (mask RLE, chỉ lượt quay 1). `bbox = [x, y, w, h]` pixel ảnh gốc 1920 × 1080.
2. **Box xoay**: xoay quanh **tâm** box, **chiều kim đồng hồ** trong toạ độ ảnh (y hướng xuống) — CAL CA-112 kiểm trên mọi box xoay có mask (phủ 0,78–0,99; quy ước ngược 0,14–0,28). 260 / 3.864 box có góc ≠ 0.
3. **Box thẳng dùng để chấm / train** = quy tắc **M2** của CAL: lấy 4 đỉnh đã xoay → **cắt đa giác theo khung ảnh** → khung bao phần trong ảnh. Không "bao rồi mới cắt" (lệch tới IoU 0,475 ở box xoay vượt mép, CAL-RES-036).
4. **Đơn vị độc lập** = `C0N:anomaly_id` (một lỗi vật lý xuất hiện ~ 15 khung, nhiều video). Nối box ↔ mask theo **ảnh + anomaly_id + lớp**, không theo id (CAL-RPT-022 luật 2); một khoá có thể có nhiều box + nhiều mask (29 khoá).
5. **Đã kiểm:** cách LVL đọc trùng manifest CAL **3.604 / 3.604** box góc 0. Manifest CAL trên đĩa là bản cũ (không `schema_version`, bỏ góc xoay) → **không dùng cho box xoay**.

## 2. Dùng cho
LVL-FID-001 (`data.load_cableinspect`), LVL-FID-003 nhánh Hydro (`hydro_gold.py`), LVL-FID-009 §3.5 (`hydro_sim.py`), LVL-DS-001, LVL-RPT-006, EXP-001 / 002 / 003.

## 3. Nội dung
### 3.1 Tệp và đường dẫn
| Thứ | Ở LVL (ngoài git) | Ở Auto_Label (chỉ đọc) |
|---|---|---|
| Ảnh PNG 1920 × 1080 (4.798) | `data/raw/cableinspect_ad/Cable_{1,2,3}/images/<NN>/C0N_<V>NN_frame_<seq>.png` | `D:\Auto_Label\data\raw\CableInspect-AD\` (cùng cấu trúc) |
| Box + lớp + thuộc tính | `data/raw/cableinspect_ad/cable_{1,2,3}.json` | như trên |
| Mask chuyên gia | `data/raw/cableinspect_ad/cable_{1,2,3}_seg.json` | như trên |
| Danh sách chép + sha256 | `data/raw/cableinspect_ad/COPY_MANIFEST.json` | — |
| Manifest CAL (đã chuẩn hoá, **bản cũ**) | — | `D:\Auto_Label\data\processed\manifest\{frames,annotations,mask_annotations}.jsonl` + `manifest_meta.json` |
| Phép chia CAL theo lỗi vật lý | — | `D:\Auto_Label\docs\records\exp_data\CAL-FID-102-shared-split\`, `docs\features\CAL-FID-102_20260921_SPLIT_BY_DEFECT_ID.md` |
| Đặc tả + EDA dataset | — | `D:\Auto_Label\docs\deliverables\CAL-RPT-022_20261009_DATASET_SPEC_AND_EDA_v1.1.docx` |

### 3.2 Định dạng (readme.txt Hydro, nguyên văn rút gọn)
- `annotation = {id, image_id, category_id, segmentation (RLE or [polygon]), area, bbox [x,y,width,height], iscrowd}`.
- `cable_x.json`: `attributes = {rotation: float (Bounding box rotation), gradation: str (Anomaly grade), anomaly_id: str (Anomaly unique identifier)}`.
- `cable_x_seg.json`: `attributes = {gradation, anomaly_id}`; `segmentation` là RLE **không nén** (`counts` là danh sách) — giải mã bằng `pycocotools.mask.frPyObjects(seg, h, w)` rồi `decode`; nếu thiếu `size` thì thêm `size = [1080, 1920]`.
- 7 lớp: broken strand · welded strand · bent strand · long scratch · crushed · spaced strand · deposit. Gradation gặp: light, important, partial, extracted, complete, deep (LVL không dùng gradation làm lớp).

### 3.3 Đọc như CAL (`manifest.py`, V1)
| Hàm CAL | Làm gì | LVL tương ứng |
|---|---|---|
| `parse_file_name` | `'Cable_1/images/01/C01_A01_frame_000012.png'` → (`C01`, `C01_A01`, 12) | `hydro_sim.FRAME_RE` |
| `_annotation` | `defect_id = f"{cable}:{anomaly_id}"`, `grade = gradation`, `box_xywh = bbox` (thô), `rotation`; thiếu `anomaly_id` → lỗi (không đoán) | `hydro_gold._labels`, `data.load_cableinspect` |
| `load_cableinspect` | Đọc `cable_N.json` (bắt buộc) + `cable_N_seg.json` (tuỳ chọn); mask nối ảnh qua `file_name` của tệp box | như trên |
| `rotated_corners(box, rot)` | 4 đỉnh: tâm (x + w/2, y + h/2), góc `radians(rot)`, `(cx + dx·cos − dy·sin, cy + dx·sin + dy·cos)` | `data.rotated_aabb` (cùng công thức) |
| `axis_box(a, W, H)` | **M2**: cắt đa giác 4 đỉnh theo [0, W] × [0, H] (Sutherland–Hodgman) → khung bao; phần trong ảnh rỗng → lỗi | ⚠️ LVL hiện **bao rồi mới cắt** → khác ở ~86 box xoay vượt mép; **phải sửa theo M2** (việc mở RPT-006 §6) |
| `m2_annotations` | Bản suy ra dùng làm đáp án chấm / nhãn train: `box = axis_box M2`, `rotation = 0` | gold LVL (`box_source = converted`) |

### 3.4 Cạm bẫy đã gặp
1. **Xem mẫu phải vẽ ĐỦ mọi nhãn của khung** (mỗi lớp một màu): vẽ theo một lớp làm người xem tưởng thiếu nhãn (CA-011).
2. Một lỗi có thể mang **nhiều lớp** (vd `004_00` = broken + welded) và một khung có nhiều lỗi.
3. Lỗi xuất hiện ở chuỗi khung liên tiếp (vd `015_01` khung 390 → 402); khung cuối chỉ thấy một mẩu ở mép.
4. Long scratch thường được gán thành **box dài dọc sợi** gần hết ảnh, mức "light".
5. Manifest CAL trên đĩa **không có `schema_version`** → theo CAL là bản cũ (box cắt thô, mất góc) — chỉ dùng đối chiếu box góc 0.
6. Ảnh có **dải xanh đáy** và mòn tự nhiên không phải lỗi (CAL-RPT-022).

### 3.5 Lệnh kiểm (tái lập)
- LVL ↔ manifest CAL (box góc 0 phải trùng tuyệt đối): đọc `annotations.jsonl` CAL, khoá `(frame_id, defect_id, category)`, so IoU với `rotated_aabb(bbox, rotation, 1920, 1080)` của LVL — V0 2026-10-12: 3.604 / 3.604 IoU 1,0.
- Box ↔ khung bao mask (976 lỗi có cả hai): IoU trung vị 0,62.
