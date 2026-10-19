# LVL-EXP-001 — Cold start mô phỏng trên Hydro: Qwen zero-shot tìm vật theo từng lớp, chấm trên gold, so GPT
ID: LVL-EXP-001 | Version: v1.3 | Status: DONE | Date: 2026-10-11
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001, SRS-CS-005 (SL1-1, SL1-3) · FID LVL-FID-001 · quyết định 15 · nền: LVL-RPT-002
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): B0 `python` [prepare_data.py](prepare_data.py) → `python scripts/run_exp.py LVL-EXP-001 -- python -m lvl.bench all --config experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/config.yaml` (B3–B6 trong một lượt = một RUN_INFO) → B7 `python -m lvl.figs --config …` · gói chia: [make_share_split.py](make_share_split.py), [SHARE_README_EN.md](SHARE_README_EN.md) | Phần nặng: `runs/LVL-EXP-001/` (ngoài git)

> **Dataset Hydro CableInspect-AD (CC BY-NC-SA 4.0) chỉ đóng vai "dự án mô phỏng", KHÔNG phải LineVue** (SRS §5b D-01, quyết định 15). **LineVue không có taxonomy cố định**: 7 lớp Hydro ở đây được coi như 7 lớp **mới** mà người dùng khai. Thang chính thức sau này là gold set LineVue (SL1-b).

## 0. Tóm tắt (bổ sung #956, QĐ 57 — lấy từ §5)
| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Hiệu chuẩn lệch ≤ 0,04 điểm cả 6 model; Qwen 2B chạy đủ 784 × 7 lượt; theo lớp chưa kết luận ở EXP này (→ EXP-002) — §5 |

## 1. Mục tiêu
Chạy đúng các ô 1 → 2 → 3 → 5 của **slide 1 "Cold start: first labels for a new class"**, **cho từng lớp**, để trả lời slide 3 ô 2 (SL3-2):
1. VLM mở họ Qwen (thế hệ **Qwen3-VL**) chạy **zero-shot tại chỗ** tìm được từng lớp đến đâu, chấm trên gold set? (SRS-P1-002)
2. Tốc độ và bộ nhớ khi chạy tại chỗ là bao nhiêu? (SRS-P1-003)
3. Độ chính xác box của Qwen so với model độc quyền (GPT-6 Astra), trên cùng ảnh? (SRS-P1-004)

Zero-shot nghĩa là không train và không dùng ảnh mẫu. Model chỉ nhận ảnh và prompt của lớp, đúng như lúc khách chưa có nhãn.

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy — không sửa sau)
### 2.1 Quy trình (B0–B8, theo ô slide)
![quy trình đo](figs/fig0_quy_trinh_do.png)
Sinh lại: `python` [figs/make_fig0.py](figs/make_fig0.py) (matplotlib).

| Bước | Ô slide | Làm gì | Đầu ra |
|---|---|---|---|
| B0 Chuẩn bị | — | Thẻ **LVL-DS-001**. Chép 579 khung gold + 20 khung dev + tệp nhãn (Andy duyệt, FID-001 Q1), đổi về COCO chung. Chép dự đoán đã lưu vào `runs/LVL-EXP-001/stored/` | `data/raw/cableinspect_ad/` · `frames_*.txt` |
| B1 Define class | **1** | Viết `project.yaml`: 7 lớp, mỗi lớp **một prompt viết như người dùng khai** (tên lớp + "on the cable"), không tinh chỉnh | `project.yaml` |
| B2 Gold set | **2** | Gold = nhãn chuyên gia (đóng vai người gán), 2 tầng **G-cân** + **G-579** (§2.2). Chỉ để chấm | `frames_val579.txt`, `frames_gold_bal.txt` |
| B3 Hiệu chuẩn | — | Chấm **gộp** dự đoán đã lưu bằng đáp án cũ → phải ra lại số Auto_Label (FID-001 T1). Lệch thì **DỪNG** | `results/calibration.json` |
| B4 Kiểm toạ độ | — | Mỗi model mới chạy trên 20 khung **dev** (không thuộc gold) → chọn cách đọc toạ độ | `results/coord_check_<model>.json` |
| B5 VLM finds items | **3** | Mỗi model × mỗi lớp × 579 khung, zero-shot. Lưu thô + thời gian + VRAM sau mỗi lượt (dừng giữa chừng thì chạy tiếp được) | `runs/LVL-EXP-001/pred_<model>_<lớp>.jsonl` |
| B5a (A, Andy #75) | — | Qwen3-VL × 579 khung G-579, **1 lượt / khung với nguyên văn prompt "defect" của GPT** | `runs/LVL-EXP-001/pred_agg_<model>.jsonl` |
| B6 Score on gold | **5** | Chấm **từng lớp** (chính) và **gộp** (để so số cũ và GPT), đáp án đúng góc xoay | `results/metrics_*.json`, `summary.json` |
| B7 Biểu đồ | — | Hình fig1–fig7 sinh từ `results/` | `figs/` |
| B8 Kết luận | — | Điền §4–§6 theo §2.3, rồi Status DONE (đóng băng) | README này |

### 2.2 Dữ liệu và lớp (cố định) — đủ số lượng, không quá lệch (Andy #61)
Hai tầng gold. Mọi số đếm V0 ngày 2026-10-11, từ `D:\Auto_Label\data\raw\_split_exports\boxes_{val,test}.csv`. Số của val khớp lần đếm từ `cable_*.json`.

| Tầng | Khung | Dùng cho | Vì sao |
|---|---|---|---|
| **G-cân** (chính) | Ghép **val + test** của Hydro. Mỗi lớp lấy **tối đa 60 khung có lớp đó**, rải đều theo lỗi vật lý (seed 0) → **382 khung có lỗi + 60 khung sạch = 442 khung** (237 val + 205 test), tệp `lvl_gold_Gbal_val_test.csv` (LVL-DS-001, sinh bằng [make_share_split.py](make_share_split.py)) | Chấm **theo lớp** cho Qwen (ô 5) | Val một mình lệch 13 : 1 (bent strand 10 box, 1 lỗi). G-cân lệch khoảng 2,4 : 1. Val và test **không được dùng để train** RF-DETR / YOLO (Auto_Label chia theo lỗi vật lý) |
| **G-579** (so sánh) | Đúng 579 khung val như Auto_Label | Hiệu chuẩn (B3) + so **gộp** với GPT / Qwen2.5 / InternVL + so **theo lớp** với RF-DETR / YOLO | Chỉ ở val mới có dự đoán đã lưu. **Tập test chưa model cũ nào chạy** |
Qwen chạy trên **hợp hai tầng** (579 khung val + 205 khung test = 784 khung) để có số cho cả hai.

| Lớp (khai như lớp mới) | Prompt (người dùng khai) | G-579: khung / box / lỗi | **G-cân: khung** |
|---|---|---|---|
| spaced strand | "spaced strand on the cable" | 128 / 131 / 10 | 140 |
| broken strand | "broken strand on the cable" | 38 / 38 / 4 | 89 |
| crushed | "crushed area on the cable" | 68 / 68 / 5 | 87 |
| deposit | "deposit on the cable" | 75 / 75 / 6 | 76 |
| bent strand | "bent strand on the cable" | **10 / 10 / 1** | **76** |
| long scratch | "long scratch on the cable" | 43 / 63 / 4 | 60 |
| welded strand | "welded strand on the cable" | 56 / 56 / 3 | 61 |
- Spaced strand vượt mức 60 vì thường nằm chung khung với lớp khác. Số box / lỗi của G-cân ghi ở `package_stats.json` khi chạy B0.
- Welded strand chỉ có 4 lỗi vật lý trong val + test (đếm từ bảng box) → KTC sẽ rộng; báo kèm số lỗi.
- **Dev** = 20 khung **train** (15 có lỗi, 5 sạch, seed 0), chỉ để kiểm toạ độ.
- Prompt viết sẵn một lần, không thử nhiều bản trên gold. Mẫu câu JSON nằm ở [config.yaml](config.yaml).
- ⚠️ Dùng tập **test** Hydro là việc Auto_Label chưa làm (họ giữ niêm phong). LVL chỉ đọc. Andy đồng ý 2026-10-11: "hydro được quyền sử dụng" (FID-001 Q7).

### 2.3 Tiêu chí (V3 — Andy duyệt)
| # | Tiêu chí | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 | Phép đo hợp lệ | B3 lệch ≤ 0,2 điểm F1 với cả 6 model đã lưu **và** mỗi model mới chạy đủ 784 khung × 7 lớp | lượt |
| C1 | Theo từng lớp (ô 5), trên **G-cân** | **Chỉ báo** P / R / F1 + KTC 95% từng lớp. YES / NO "good enough" **không quyết ở đây** (OPN-04) | box, IoU 0,3 |
| C1b | Theo từng lớp, Qwen với **RF-DETR / YOLO** (mốc có train), trên G-579 | Báo khoảng cách F1 từng lớp, không đặt ngưỡng | box, IoU 0,3 |
| C2 | Qwen3-VL so với Qwen2.5-VL-3B (gộp) | F1 gộp cao hơn **và** KTC 95% của hiệu số > 0 | box, IoU 0,3 |
| C3 | Qwen so với GPT-6 (gộp, cùng 579 ảnh) | "Ngang": \|hiệu F1\| ≤ 5 điểm **và** KTC của hiệu số chứa 0. Ngược lại báo "kém hơn" / "hơn" kèm số | box, IoU 0,3 |
| C4 | Chạy được tại chỗ | VRAM đỉnh ≤ 5,5 GB · s/lượt trung vị ≤ 10 s · % không đọc được ≤ 5% | lượt |
EXP **ĐẠT** khi C0 đạt (phép đo dùng được). C1–C4 là câu trả lời cho từng model, ghi ở §5.

### 2.4 Biểu đồ đánh giá (mỗi hình có "Đọc hình / Phân tích / Kết luận" ở §4)
| Hình | Nội dung | Trả lời |
|---|---|---|
| `fig0_quy_trinh_do.png` | Lưu đồ B0–B8 gắn ô slide (đã có) | quy trình |
| `fig1_lop_x_model.png` | **Bảng nhiệt F1 theo lớp × model**, mỗi ô ghi F1 và số box gold | ô 5 theo từng lớp |
| `fig2_f1_gop_ktc.png` | Cột F1 gộp + KTC 95%: Qwen3-VL 2B / 4B, Qwen2.5-3B, InternVL, GPT-6, GPT-4o; vạch tham chiếu RF-DETR train đủ 83,05 (Auto_Label EXP-084) | C2, C3 |
| `fig3_pr_theo_lop.png` | Precision và recall theo từng lớp (chấm), mỗi model một màu | sót hay báo nhầm |
| `fig4_do_sat_box.png` | F1 ở IoU 0,3 / 0,5 / 0,7 | độ chính xác box |
| `fig5_hieu_nang.png` | s/lượt với F1 gộp, cỡ chấm = VRAM | SRS-P1-003, C4 |
| `fig6_anh_mau.png` | 7 khung (1 khung / lớp, chọn theo seed trước khi chạy): box gold xanh, box nháp đỏ | kiểm bằng mắt |
| `fig7_theo_cap.png` | F1 gộp theo đoạn cáp C01 / C02 / C03 | độ khó không đều |

## 3. Cách chạy (chốt trước)
Thứ tự theo quyết định 16: **GPT → họ Qwen**, rồi **RF-DETR / YOLO** làm mốc (Andy chọn, ngoài slide).

| # | Model | Cách có số | So được |
|---|---|---|---|
| 1 | GPT-6 Astra · GPT-4o | dự đoán đã lưu (val), không có lớp | gộp, G-579 (theo lớp: FID-001 Q6) |
| 2 | **Qwen3-VL-2B** fp16 · **Qwen3-VL-4B** 4-bit nf4 (Apache-2.0) | **chạy mới**, từng lớp, 784 khung | theo lớp (G-cân, G-579) + gộp |
| 2 | Qwen2.5-VL-3B (· InternVL3-2B) | dự đoán đã lưu (val), không có lớp | gộp, G-579 |
| 2 | Qwen3-VL-8B | chỉ khi Andy cho | không tính vào C0 |
| 3 | RF-DETR Small 7 lớp (train đủ) · YOLO11n 7 lớp (train đủ + 44 box/lớp × 3 seed) · RF-DETR 7 lớp 44 box/lớp × 3 seed | dự đoán đã lưu (val) **có lớp** — Auto_Label EXP-040 / 057 / 059 | theo lớp + gộp, G-579 |
- `do_sample=False`, `max_new_tokens=512`, ảnh đưa vào **thu nhỏ còn ≤ 1344×756 px** (giữ tỉ lệ; Qwen làm tròn → 1344×736), cùng mức Auto_Label dùng cho Qwen2.5. Ảnh gốc 1920×1080 đo được 18,7 s/lượt so với 2,3 s/lượt (V0, 3 lượt dev, 2B) — Andy chọn 1344×756 (#70).
- Thời gian: 7 lớp × 784 khung = 5.488 lượt × ~2,3 s ≈ **3,5 h cho 2B** (V0 tốc độ, V3 tổng); 4B 4-bit chưa đo. 0 chi phí API. Tải khoảng 12 GB trọng số.

### 3.1 Lưu trữ (AIMS §13.1 — một mã, một thư mục)
```
experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/   TRONG GIT
  README.md            kế hoạch + kết quả + kết luận (file này)
  config.yaml          model, prompt mẫu, thang chấm, seed — chốt trước
  project.yaml         (B1) khai lớp kiểu LineVue: 7 lớp mô phỏng
  frames_val579.txt    gold · frames_train20.txt (B0) dev
  RUN_INFO.json        tự sinh bởi scripts/run_exp.py
  results/             calibration · coord_check_* · metrics_* · summary.json
  figs/                fig0…fig7 + make_fig0.py
runs/LVL-EXP-001/                                         NGOÀI GIT
  stored/              dự đoán đã lưu (chỉ dữ liệu)
  pred_<model>_<lớp>.jsonl · stdout.log
data/raw/cableinspect_ad/                                 NGOÀI GIT — thẻ LVL-DS-001
```
SRS P1-002…004 cột Trạng thái trỏ tới **LVL-EXP-001**. Báo cáo gửi James chỉ trích số từ đây, kèm mã.

## 4. Kết quả
**Báo cáo Word cho người đọc (Andy, 2026-10-12):** [report_v1.3.docx](report_v1.3.docx) — 5 trang, 5 hình (`figs/`, dựng bằng [fig_exp001.py](fig_exp001.py); Word bằng [make_report.py](make_report.py); số đọc từ `results/` — không gõ tay). Sơ đồ `fig0_quy_trinh_do.png` (kế hoạch v0.2, còn G-cân / 4B) **không** đưa vào báo cáo vì đã cũ.

![F1 gộp các model trên G-579 + KTC 95 %](figs/fig1_f1_models.png)
![Precision / recall các model](figs/fig2_precision_recall.png)
![B3 hiệu chuẩn bộ chấm](figs/fig3_calibration.png)
![Theo lớp trên G-579 — chỉ mô tả](figs/fig4_per_class.png)
![Mốc tham chiếu: model có train với 44 box / lớp](figs/fig5_few_label_reference.png)

> **Trạng thái 2026-10-11 ~13:10:** lượt chính thức đang chạy (`run_exp.py`, bắt đầu 13:00). Đã xong B3 (hiệu chuẩn) và chấm lại các model đã lưu. Qwen3-VL-2B đang chạy B5 (5.488 lượt, dự kiến xong ~16:50, V3); Qwen3-VL-4B sau đó. Số dưới đây là **V0** đọc từ `results/`. Sau khi Qwen xong, toàn bộ sẽ được **chấm lại một lần bằng code FID v2.0** (thêm `n_units`, `f1_crossfit`). Số có thể lệch ≤ 0,1 điểm do sửa Hungarian lúc 12:58, trước lượt chính thức.

### 4.0 Đọc kết quả đúng: hệ quy chiếu, cái gì giống và cái gì khác (Andy #74)
| Mục | Giống nhau cho mọi model (cùng thang đo) | Khác nhau (phải ghi khi so) |
|---|---|---|
| Ảnh | G-579 = 579 khung val, 441 box, 29 lỗi vật lý | Chỉ Qwen3-VL có số trên **G-cân** (val + test): các model cũ chưa từng chạy trên test |
| Đáp án | Khung thẳng bao box đã xoay (đáp án đúng) | — |
| Phép chấm | Hungarian ưu tiên số cặp hợp lệ, IoU 0,3 (báo thêm 0,5 / 0,7), NMS 0,5, bootstrap theo lỗi vật lý. Đã tái lập đúng số Auto_Label (T1, §4.1) | — |
| **Cách hỏi model** | — | **GPT-6 / GPT-4o / Qwen2.5 / InternVL:** 1 prompt chung "defect" mỗi ảnh (bài toán 1 lớp). **RF-DETR / YOLO:** model 7 lớp **có train**. **Qwen3-VL:** 7 prompt, mỗi lớp một prompt (đúng slide "once per class"); số gộp = hợp nháp của 7 lớp → thường recall cao hơn và báo nhầm nhiều hơn so với hỏi 1 lần |
| Ngưỡng điểm | — | GPT / RF-DETR / YOLO có điểm tin cậy → F1 ở **ngưỡng tốt nhất trên gold (lạc quan)**; Qwen không có điểm → 1 điểm F1, không được lợi. Số phụ chọn ngưỡng chéo sẽ báo kèm |
| Ý nghĩa | — | **Gộp 1 lớp** = chỉ để hiệu chuẩn và so với số cũ. **Theo lớp** = thang của LineVue (slide 1 ô 5 *"Score the drafts on the gold set"*, *"once per class"*) |
| Với LineVue | **Công cụ đo** dùng nguyên cho LineVue (FID §3.5, không sửa code) | **Con số** Hydro **không chuyển sang LineVue** được; LineVue phải đo trên gold của chính LineVue |

### 4.1 B3 — Hiệu chuẩn thang (FID T1): **ĐẠT**
Chấm gộp dự đoán đã lưu bằng **đáp án cũ**, so với số Auto_Label (dung sai 0,2 điểm). Nguồn: `results/calibration.json`.

| Model | F1 % LVL | F1 % Auto_Label | Lệch |
|---|---|---|---|
| GPT-6 Astra | 72,11 | 72,1 | +0,01 |
| GPT-4o | 6,97 | 7,0 | −0,03 |
| Qwen2.5-VL-3B | 22,41 | 22,4 | +0,01 |
| InternVL3-2B | 3,13 | 3,1 | +0,03 |
| RF-DETR 7 lớp, đủ dữ liệu | 78,54 | 78,5 | +0,04 |
| YOLO11n 7 lớp, đủ dữ liệu | 75,09 | 75,1 | −0,01 |

### 4.2 Model đã lưu, chấm lại bằng đáp án đúng — G-579 (V0, `results/stored_rescored.json`)
**Gộp 1 lớp** (IoU 0,3; KTC 95% bootstrap theo lỗi vật lý):

| Nhóm | Model | F1 % | KTC 95% | P / R % | F1 @ 0,5 | Lỗi vật lý tìm thấy |
|---|---|---|---|---|---|---|
| Zero-shot | GPT-6 Astra | **74,4** | 67–81 | 87,0 / 65,1 | 62,3 | 29 / 29 |
| Zero-shot | GPT-4o | 7,0 | 4–10 | 15,0 / 4,5 | 0,7 | 13 / 29 |
| Zero-shot | Qwen2.5-VL-3B | 23,1 | 13–34 | 24,4 / 22,0 | 17,4 | 19 / 29 |
| Zero-shot | InternVL3-2B | 2,8 | 0–5 | 6,0 / 1,8 | 0,3 | 5 / 29 |
| Có train (mốc) | RF-DETR 7 lớp, đủ | **80,5** | 73–87 | 91,9 / 71,7 | 75,2 | 29 / 29 |
| Có train (mốc) | YOLO11n 7 lớp, đủ | 78,3 | 71–85 | 86,3 / 71,7 | 68,2 | 28 / 29 |
| Có train (mốc) | RF-DETR 7 lớp, 44 box/lớp (s0 / s1 / s2) | 77,1 / 73,7 / 72,5 | — | — | — | 28–29 / 29 |
| Có train (mốc) | YOLO11n 7 lớp, 44 box/lớp (s0 / s1 / s2) | 67,5 / 66,8 / 71,1 | — | — | — | 26–28 / 29 |

**Theo lớp** (chỉ model có lớp; GPT đã lưu không có lớp). Lớp < 5 lỗi vật lý = **chỉ mô tả** (Andy #70):

| Lớp | Lỗi vật lý (G-579) | RF-DETR F1 % | YOLO F1 % | Kết luận được? |
|---|---|---|---|---|
| spaced strand | 10 | 77,1 | 72,0 | có |
| deposit | 6 | 79,1 | 80,9 | có |
| crushed | 5 | 67,3 | 61,4 | có |
| long scratch | 4 | 73,4 | 74,1 | chỉ mô tả |
| broken strand | 4 | 35,3 | 31,0 | chỉ mô tả |
| welded strand | 3 | 95,4 | 94,4 | chỉ mô tả |
| bent strand | 1 | 94,7 | 84,2 | chỉ mô tả |

### 4.3 Qwen3-VL-2B — chấm lại bằng code v2.0 (V0 2026-10-11 23:5x, `results/metrics_qwen3vl_2b.json`, RPT-005 E1)
- **B4 / T3 (2B, 20 khung dev, 26 box):** cách đọc toạ độ 0–1000 trúng **7 / 26**, hai cách khác 0 và 1 → **đạt T3 v2.0**. IoU trung vị chỉ 0,04: model 2B thường vẽ box bao gần cả sợi cáp.
- **Độ phân giải (đo V0, 3 lượt dev, 2B):** ảnh gốc 1920×1080 = 18,7 s/lượt, VRAM 5,1 GB · 1344×736 = 2,3 s/lượt, 4,4 GB · 960×512 = 2,0 s/lượt, 4,2 GB → chọn 1344×756 (Andy #70).
- **B5:** 2B chạy đủ **5.488 / 5.488 lượt** (784 khung × 7 lớp). **4B chưa chạy** (chỉ 9 lượt dev) → chuyển sang LVL-EXP-002 (RPT-005 E3). Lượt **A** (Andy #75, prompt "defect" của GPT) **chưa chạy**.
- **B6 — gộp, G-579, đáp án đúng góc xoay (`stored_rescored.json` + `metrics_qwen3vl_2b.json`):**

| Model | F1 gộp | KTC 95 % (theo lỗi vật lý) | Ghi chú |
|---|---|---|---|
| RF-DETR 7 lớp (train đủ) | 80,5 | 72,6–87,0 | mốc có train |
| YOLO11n 7 lớp (train đủ) | 78,3 | 70,6–84,9 | mốc có train |
| **GPT-6 Astra** | **74,4** | 66,8–81,0 | độc quyền, zero-shot, hỏi 1 lần "defect" |
| **Qwen3-VL-2B** | **30,6** | 20,3–41,5 | P 20,6 · R 59,4 · tại chỗ, hỏi 7 lần theo lớp, gộp + NMS · 29 đơn vị |
| Qwen2.5-VL-3B | 23,1 | 12,9–34,4 | hỏi 1 lần |
| GPT-4o | 7,0 | 3,9–10,5 | |
| InternVL3-2B | 2,8 | 0,5–5,5 | |
- **Theo lớp, G-579 (chỉ mô tả — phép chia v0.2 lệch lớp, 3 / 7 lớp ≥ 5 lỗi):** F1 bent 0,3 · broken 4,5 · crushed 5,0 · deposit 13,9 · long scratch 5,9 · spaced 6,5 · welded 5,4 — **precision 0,2–7,7 %**: 2B vẽ rất nhiều box thừa (thường bao cả sợi cáp, xem B4), recall 10–69 %.
- **Theo lớp trên G-cân: KHÔNG DÙNG** — G-cân trộn val + test v0.2, bỏ theo PA-013 Q3 / FID-009 §3.5. Số theo lớp hợp lệ sẽ có ở LVL-EXP-002 trên gold v0.3-LVL.
- **Hiệu năng (C4):** VRAM đỉnh **4,4 GB** · **2,19 s / lượt** (trung vị) · không đọc được **0,8 %** · thang `rel1000`.

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
**ĐẠT (C0) cho Qwen3-VL-2B** — B3 hiệu chuẩn lệch ≤ 0,04 điểm cả 6 model (T1); 2B chạy đủ 784 × 7. 4B không chạy trong EXP này (→ EXP-002).
| Tiêu chí | Kết quả |
|---|---|
| C1 theo lớp | Không kết luận ở EXP này (G-cân bỏ) → EXP-002 |
| C2 Qwen3-VL-2B vs Qwen2.5-VL-3B (gộp) | 30,6 vs 23,1 — **chưa đủ để nói hơn**: chưa tính KTC của hiệu số ghép cặp; hai KTC chồng nhau; khác cách hỏi (7 lần theo lớp vs 1 lần) |
| C3 vs GPT-6 (gộp) | **Kém hơn**: 30,6 vs 74,4 (−43,8 điểm), hai KTC không chồng nhau. Lưu ý giới hạn 2 và 4 bên dưới (khác cách hỏi, GPT được chọn ngưỡng trên gold) |
| C4 chạy tại chỗ | **Đạt**: 4,4 GB ≤ 5,5 · 2,19 s ≤ 10 · 0,8 % ≤ 5 % |
Đọc ngắn: Qwen3-VL-2B zero-shot chạy được trên RTX 2060 nhưng **chưa đủ dùng làm nháp** trên Hydro — bắt được khoảng 60 % vật nhưng 4 / 5 box là thừa. Có cần SAM 3 hay model lớn hơn (4B) để cải thiện → EXP-002 / EXP-003.

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- **Theo từng lớp, không gộp 1 "defect"**: slide ghi "once per class"; LineVue không có taxonomy cố định. Số gộp chỉ để hiệu chuẩn với Auto_Label.
- **Một prompt viết sẵn cho mỗi lớp, không tinh chỉnh trên gold**: gold "never trained on". Chọn prompt trên gold sẽ làm số lạc quan (lỗi của Auto_Label EXP-054).
- **Chỉ Hydro**: quyết định 15; đề bài không đòi nhiều dữ liệu. Tính tổng quát được kiểm bằng code (FID-001 T6), không bằng thêm dataset.
- **Không gọi lại GPT**: tốn tiền. So theo lớp với GPT để sau (FID-001 Q6).

**Giới hạn phải ghi trong mọi bảng / báo cáo trích từ EXP này (Andy #74: "tất cả vấn đề này phải đưa vào báo cáo"):**
1. **Hai bài toán khác nhau:** gộp 1 lớp (chỉ hiệu chuẩn, so số cũ) và theo lớp (thang LineVue). Không lấy số gộp để kết luận cho LineVue.
2. **Cách hỏi khác nhau:** GPT / Qwen2.5 / InternVL hỏi 1 lần "defect"; Qwen3-VL hỏi 7 lần, mỗi lớp một lần. So gộp giữa hai nhóm này là cùng thước đo nhưng khác cách hỏi. **A — Andy duyệt (#75):** thêm 1 lượt Qwen3-VL với **nguyên văn prompt "defect" của GPT** (schema `box_2d` [ymin, xmin, ymax, xmax] 0–1000 + confidence) trên G-579, mỗi khung 1 lượt → bảng gộp so **đúng cách hỏi** với GPT / Qwen2.5 (`results/metrics_agg_<model>.json`; cách đọc xmin-trước báo kèm để chẩn đoán).
3. **GPT theo lớp chưa có:** dự đoán đã lưu không có lớp. Đề xuất **B** (Andy: "có thể để sau"; tốn tiền API, FID Q6 — cần Andy xác nhận ngân sách + cách cấp API key, Claude không đọc tệp key của dự án khác): gọi lại GPT-6 với 7 prompt lớp.
4. **Ngưỡng lạc quan:** GPT / RF-DETR / YOLO được chọn ngưỡng tốt nhất trên chính gold; Qwen không có điểm tin cậy nên không được lợi → so "Qwen ngang GPT" (C3) đang nghiêng về GPT. Báo kèm số chọn ngưỡng chéo.
5. **Model có train ≠ zero-shot:** RF-DETR / YOLO học từ 2.514 khung có nhãn Hydro; đây là mốc "zero-shot còn cách bao xa", không phải đối thủ cùng điều kiện (quyết định 16, ngoài slide).
6. **Ít lỗi vật lý:** trên G-579 chỉ 3 / 7 lớp có ≥ 5 lỗi; lớp bent strand có 1 lỗi. G-cân tốt hơn nhưng chỉ Qwen3-VL có số trên đó.
7. **Dataset Hydro ≠ LineVue:** CableInspect-AD, CC BY-NC-SA 4.0, chỉ đo nội bộ; con số không chuyển sang LineVue.
8. **Độ phân giải:** Qwen chạy ảnh ≤ 1344×756 (không phải ảnh gốc) để kịp thời gian; cùng mức Auto_Label đã dùng cho Qwen2.5.
9. **Kiểm chéo đã làm:** 3 lượt (Pilot — LVL-CONS-001, GPT — LVL-CONS-002, Grok — LVL-CONS-003); ý đúng đã vào FID v2.0, gồm 1 lỗi code thật (Hungarian) phát hiện trước lượt chính thức.
10. **Sai sót đã ghi:** CA-005 (code T3 lỏng hơn văn bản) — đã sửa tiêu chí T3 (FID v2.0, Andy duyệt) và code; không ảnh hưởng dữ liệu thô.
11. **Chưa commit:** lượt chạy ghi `git_dirty = true` trong RUN_INFO (Andy chưa cho commit); code dùng là bản trong thư mục làm việc lúc 13:00.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Kế hoạch — Andy: "lập fid theo quy trình thử nghiệm phải có phương pháp và phương pháp đo đánh giá có biểu đồ theo quy trình. kể cả lưu trữ" (#56); thang theo #54 |
| v0.2 | 2026-10-11 | Theo đề bài mới LineVue: cold start ô 1–2–3–5 **theo từng lớp**, 7 lớp Hydro = lớp mới khai, prompt người dùng (bỏ chọn prompt), chấm từng lớp + gộp, bảng số box gold theo lớp (V0), hình fig1 lớp × model — Andy: "đồng ý … hydro only … class cũng theo yêu cầu mới" · "phải theo đề bài mới linevue" · "LineVue không có taxonomy cố định" (#61, quyết định 15); model GPT → Qwen + RF-DETR / YOLO làm mốc (quyết định 16); gold 2 tầng G-cân (val + test, ≤ 60 khung/lớp, lệch ~2,4 : 1) + G-579 — Andy: "dataset thì đủ số lượng cho thử nghiệm mà không quá unbalance" |
| v1.0 | 2026-10-11 | **APPROVED** — Andy chọn "Duyệt v1.0" (kế hoạch + tiêu chí C0–C4 như v0.2; G-cân = gói LVL-DS-001, 442 khung); chạy ngay theo ngoại lệ 13a (#66) |
| v1.1 | 2026-10-11 | Andy (#70, sau LVL-CONS-002): ảnh đưa vào Qwen ≤ 1344×756 (thay ảnh gốc); số F1 chính giữ ngưỡng tốt nhất (cùng thang Auto_Label) + số phụ chọn ngưỡng chéo 2 nửa; lớp < 5 đơn vị độc lập trên gold → chỉ mô tả |
| v1.1 (kết quả từng phần) | 2026-10-11 | §4.0 hệ quy chiếu (giống / khác: cách hỏi 1 lớp vs từng lớp, ngưỡng lạc quan, G-cân chỉ Qwen), §4.1 hiệu chuẩn T1 ĐẠT, §4.2 model đã lưu chấm lại (gộp + theo lớp), §4.3 Qwen3-VL T3 + đo độ phân giải; §6 11 giới hạn — Andy: "vậy tất cả vấn đề này phải đưa vào báo cáo." (#74). Kế hoạch / tiêu chí không đổi |
| v1.2 | 2026-10-11 | Andy duyệt **A** (#75): thêm B5a — Qwen3-VL với nguyên văn prompt "defect" của GPT trên G-579 (so gộp đúng cách hỏi); B để sau. Tiêu chí C0–C4 không đổi |
| v1.3 | 2026-10-11 | **DONE** — RPT-005 v1.0 bước E1 (Andy #190): hiệu chuẩn lại (6 model lệch ≤ 0,04) + chấm lại Qwen3-VL-2B bằng code v2.0 trên dữ liệu thô (không GPU): G-579 gộp F1 30,6 [20,3–41,5]; số theo lớp G-cân **không dùng** (G-cân bỏ); 4B + lượt A chưa chạy → EXP-002 / để sau. §4.3, §5 điền; chạy qua `run_exp.py` (bước `scoreonly`, không gọi model) → `RUN_INFO.json` + `RUN_HISTORY.jsonl`; ⚠️ log lượt chạy 2B gốc (`runs/LVL-EXP-001/stdout.log`, 43 KB) **bị ghi đè** bởi lượt này (CA-010) — dữ liệu thô `pred_qwen3vl_2b.jsonl` còn nguyên |
