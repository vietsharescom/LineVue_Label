# LVL-EXP-036 — Prompt theo cách tư duy Andy: Qwen3-VL-4B tìm lỗi (box) + gọi tên, không hỏi theo lớp → SAM 3 box → mask → CVAT cho Andy xem (20 ảnh LineVue train_dev)
ID: LVL-EXP-036 | Version: v1.1 | Status: DONE | Date: 2026-10-19
Truy vết: D-06 (Stage 0 khách chưa có lớp) · nguồn [20261019_andy_auto_label_nhieu_khach.md](../../docs/records/source/20261019_andy_auto_label_nhieu_khach.md) §1 (#1020: bước 1 mask đúng defect chưa cần biết loại, bước 2 nhận dạng loại) · SRS-CS-005 (VLM tìm vật, box) · SRS-P1-002 · slide 1 ô 4 "Box prompt → mask → OBB" · nối tiếp EXP-018 (prompt khách P1 / P2, điểm) · FID-011 / 012 · QĐ 65 (không dùng 50 ảnh bàn giao)
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-036 -- python experiments/LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN/exp036.py` | Phần nặng: `runs/LVL-EXP-036/` (ngoài git)

> **v1.0 APPROVED — Andy #1026 / #1027 / #1028** ("cho tôi test theo ý của tôi prompt và cho image đi qua" · "giống test James mới làm" · "nhưng theo cách tư duy của tôi"). Thí nghiệm **xem bằng mắt** nhỏ, không phải đánh giá chính thức.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Cho Andy **thấy** máy làm gì khi chỉ nhận prompt kiểu khách (không lớp): tìm lỗi → mask → gọi tên |
| Chỉ số | Chính: **Andy xem bằng mắt** trong CVAT. Phụ: P / R **cấp ảnh** theo nhãn khách (ảnh "có lỗi" = ≥ 1 box), tần suất tên (E10: cấp ảnh không điểm → P / R) |
| Đầu vào | 20 ảnh LineVue `train_dev` (10 anomaly + 10 good, theo thứ tự mẫu EXP-017) |
| Đầu ra | box Qwen + tên · mask SAM 3 · task CVAT |
| Độ chính xác | (V0 `results/summary.json`) Qwen báo "có lỗi" **20 / 20 ảnh** → cấp ảnh P **0,50** · R **1,00** (TP 10 · FP 10 · FN 0 · TN 0) = **không phân biệt** ảnh tốt / lỗi. (V3 Claude xem hình) vị trí: **11 / 20** box = **cả đoạn cáp** (SAM 3 tô cả cáp) · **6 / 20** trên thanh đỡ / bu-lông (ngoài vùng kiểm D-09) · **1 / 10** ảnh lỗi (số 6) khoanh một đoạn cáp đổi màu — có thể đúng |
| Ổn chưa | **KHÔNG ĐẠT** mục đích xem bằng mắt (C1): Qwen 4B prompt mở không tìm được lỗi cụ thể trên cáp LineVue, gọi tên chung chung (broken strand 7, missing bolt 6, crack 4) |
| So với model nào | EXP-018 (cùng mẫu, prompt điểm) |
| Cải thiện | (1) bước 1 "tìm vị trí" dùng detector không chữ DINOv2 trong mask cáp (FID-012 / 013, AUROC 0,845) thay Qwen · (2) giới hạn vùng = cáp (S0) trước khi hỏi · (3) gọi tên bằng ảnh mẫu + Class Card (FID-015 / 016), không để Qwen tự đặt |

## 1. Mục tiêu
Kiểm đúng kịch bản Andy (#1020): khách đưa ảnh + câu mô tả chung → **bước 1** máy chỉ ra lỗi (box) và **SAM 3** tô mask đúng hình, chưa cần biết loại · **bước 2** máy gọi tên loại lỗi. Đẩy kết quả lên CVAT để Andy xem như P10c / b001.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| C0 chạy được | mọi ảnh có bản ghi Qwen + SAM; số câu trả lời không đọc được | ghi số, không ngưỡng | ảnh |
| C1 xem bằng mắt | Andy xem task CVAT | Andy nhận xét | ảnh |
| C2 cấp ảnh (phụ) | P / R theo nhãn khách | chỉ mô tả (n = 20) | ảnh |
| C3 tên | top tên Qwen trên ảnh anomaly vs good | chỉ mô tả | box |
Prompt, model, cấu hình: [config.yaml](config.yaml). Qwen hỏi **1 lần / ảnh** (không theo lớp), trả `bbox_2d` + `label`. SAM 3 nhận **box** (theo slide).

## 3. Cách chạy
`exp036.py --step all` = qwen → sam → summary → cvat; ghi dần `runs/LVL-EXP-036/{qwen,sam}.jsonl`, task CVAT ghi `cvat_task.json` (không tạo lại). Không mở `test` / `hold` / 50 ảnh bàn giao (script kiểm, dừng nếu trùng).

## 4. Kết quả
**V0** — RUN_INFO.json mã 0 · log `runs/LVL-EXP-036/stdout_20261019T133439Z.log` · `results/summary.json` · task CVAT **30** `linevue-exp036-prompt-andy` (20 khung, 52 shape: rectangle `qwen_box` + mask `defect_mask`, thuộc tính `ten_qwen`) · Qwen 4B nf4 **~3,0 s / ảnh**, VRAM đỉnh **3.611 MB** (RTX 2060 6 GB) · 0 câu trả lời không đọc được.

| Cấp ảnh (nhãn khách) | TP | FP | FN | TN | P | R |
|---|---|---|---|---|---|---|
| Qwen 4B prompt mở (n = 20) | 10 | 10 | 0 | 0 | 0,50 | 1,00 |

Tên Qwen đặt (V0): broken strand 7 · missing bolt 6 · crack 4 · scratched surface 2 · scratches 2 · spring 2 · tape peel 1 · scratch 1 · loose bolt 1 — **giống nhau trên ảnh lỗi và ảnh tốt**.

![20 ảnh: box Qwen (vàng) + mask SAM 3 (tím) + tên Qwen; dòng chữ = nhãn khách | tên Qwen](figs/exp036_20_anh.png)

**Xem bằng mắt (V3, Claude, chưa có vị trí chuẩn — LineVue chỉ có nhãn cấp ảnh):** 11 / 20 box ôm **cả đoạn cáp** và SAM 3 tô cả cáp (mask ~14–24 % khung) · 6 / 20 rơi vào **thanh đỡ / bu-lông / lò xo** (ngoài vùng kiểm D-09) · ảnh số 6 (anomaly, "tape peel") khoanh một đoạn cáp đổi màu — duy nhất trông có lý. Ảnh số 1 (anomaly): 6 box nhỏ trên lỗ bu-lông thanh đỡ.

## 5. Kết luận: KHÔNG ĐẠT
**KHÔNG ĐẠT** (C1 xem bằng mắt; C2 cấp ảnh P 0,50 = đoán mò). Theo cách tư duy Andy (bước 1 tìm + mask, bước 2 gọi tên) với **Qwen3-VL-4B hỏi mở + SAM 3 box**: bước 1 **không làm được** trên LineVue — Qwen coi mọi ảnh là có lỗi và khoanh cả sợi cáp hoặc phần kim loại xung quanh; bước 2 gọi tên chung chung, không gắn với vết thật. Khớp các kết quả trước (EXP-017 / 018 / 021: Qwen zero-shot gần đoán mò trên LineVue).

## 6. Đánh giá, bài học
- **Cách tư duy của Andy đúng thứ tự** (tìm vị trí trước, gọi tên sau) — điểm yếu nằm ở **công cụ bước 1**: VLM nhỏ không tìm vị trí lỗi nhỏ trên ảnh lớn. Bước 1 nên giao cho **detector không chữ** (DINOv2 so với ảnh tốt trong mask cáp — EXP-031 AUROC 0,845) + SAM 3 box (W6 — chưa đo).
- **Phải giới hạn vùng kiểm** = sợi cáp (S0, EXP-022) trước khi hỏi: không giới hạn, Qwen chọn bu-lông / thanh đỡ.
- **Gọi tên** không để Qwen tự đặt (tên lặp lại theo ví dụ trong prompt) → ảnh mẫu + Class Card (FID-015 / 016), người duyệt.
- Giới hạn: n = 20, không có vị trí chuẩn LineVue → phần vị trí chỉ là quan sát bằng mắt (V3).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-19 | **DONE** — chạy mã 0; §0 / §4–§6 + hình + task CVAT 30 + Word `report_v1.1.docx` (Andy #1029 "viết kế hoạch thử nghiệm và có báo cáo theo hệ thống") |
| v1.0 | 2026-10-19 | Kế hoạch + APPROVED — Andy #1026–#1028 |
