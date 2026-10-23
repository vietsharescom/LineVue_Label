# LVL-EXP-045 — F8.4 audit mù gold v1: hồ sơ lần chọn mẫu + kết quả (luật ở FID-017 §3.9)
ID: LVL-EXP-045 | Version: v0.5 | Status: APPROVED | Date: 2026-10-23
Truy vết: SRS-CS-002 / 003 · SRS-P1-002 · [FID-017 v1.2](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) §3.9 F8.4 + §4 T9 (**mọi luật: mẫu, khử trùng lặp, che nguồn, nhãn Andy, báo P trước / sau — ở đó, không chép lại**) · QĐ 86 · CA-044 · CA-045
Owner: Andy Phan | Author: Claude | Chạy: `python experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/exp045.py sample` (CPU) | Phần nặng: `runs/LVL-EXP-045/` (ngoài git)

> **Vì sao có thư mục này:** FID-017 §0 **không** đòi README EXP cho F8.4 (cổng = FID APPROVED; CA-045, Andy #1483). Thư mục chỉ giữ **hồ sơ lần chạy** (mẫu V0 + kết quả audit) theo AIMS §13.1 E1. Code: `src/lvl/qwen_verify.py` `audit_*` + test T9.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | FID-017 §3.9 F8.4 |
| Mẫu (V0 `sample` 2026-10-23 11:33 UTC, seed 0) | Qwen A11_vote2 82 / 82 có · GPT S2 **17** / 17 có (**FID ghi 30 — chỉ có 17 box chưa ghép**) · bản đồ top 3 30 / 80 có · ngẫu nhiên 20 → **124 mục / 47 ảnh** (17 mục gộp ≥ 2 nguồn) — [results/sample_counts.json](results/sample_counts.json) |
| Công Andy | ~30–40 phút (V3) |
| Task CVAT | **#37** `linevue-exp045-audit-20261023-082109` (org `linevue`, local) · 124 mục / 47 khung · kiểm đọc ngược: 124 / 124 `audit_id`, 0 lệch khung / box, **không lộ tên nguồn** — [results/cvat_task.json](results/cvat_task.json) |
| Gold hiện kèm | **174 box `gold_v1`** (đỏ, chỉ để xem — toàn bộ gold v1 trên 47 ảnh; thêm sau bằng `add_gold`, Andy #1491) — không sửa / xoá |
| Andy làm | mỗi box `audit` (xanh lục): đặt **`verdict`** = `real_defect` / `not_defect` / `uncertain` (mặc định `chua_xet`); nếu `real_defect` → **`real_kind`** = `gold_co_box_lech` (có box đỏ `gold_v1` trên **cùng vết**) / `loi_chua_ghi` (vết **không** có box đỏ nào). Không sửa box. Xong → báo Claude `pull` → `score` |
| Kết quả | §3 |

## 3. Kết quả (V0, Andy audit xong 124 / 124 mục, `pull` + `score` 2026-10-23 13:39 UTC — [results/f84.json](results/f84.json))
| Nguồn (dev gold v1, 50 ảnh) | TP | "FP" theo gold v1 | P trước | **P sau phân xử** | P sau — độ nhạy¹ | Trong mục "FP": vết thật gold bỏ sót · box lệch trên vết có trong gold · không phải lỗi · không chắc |
|---|---|---|---|---|---|---|
| **Qwen A11_vote2** | 29 | 82 | **0,26** | **0,75** | 0,58 | 65 % · 25 % · 8 % · 1 % |
| **GPT S2** | 58 | 17 | 0,77 | **0,96** | 0,89 | 82 % · 18 % · 0 · 0 |
| **Bản đồ top 3** (cũ) | 70 | 80 (mẫu 30) | 0,47 | **0,57** | 0,53 | 13 % · 33 % · 43 % · 10 % |
| **20 vùng ngẫu nhiên trên cáp** (mốc nền) | — | — | — | — | — | **35 % có lỗi thật** (gold không ghi) · 65 % không lỗi |
¹ Độ nhạy: 19 mục Andy ghi `loi_chua_ghi` nhưng box nằm trong một box gold (IoA ≥ 0,5) được coi là "box lệch" — nhãn Andy **giữ nguyên**, chỉ báo kèm.

- **Gold v1 thiếu nhiều vết**: 35 % vùng ngẫu nhiên trên cáp có lỗi mà gold không ghi → mọi P / R / F1 trên gold v1 đều sai lệch (P bị hạ, recall có mẫu số thiếu).
- **Lưu ý CA-046 (EXP-048 §4b):** box "sai" của Qwen là chấm rất nhỏ (trung vị 598 px²); 93 % chấm nhỏ được gắn "lỗi thật" — P sau của Qwen phụ thuộc vào việc chấm nhỏ có tính là vết không (chưa có định nghĩa chuyên gia).
- **Qwen bị đánh giá thấp nhất**: 90 % box Qwen bị tính "sai" là vết thật (65 % gold bỏ sót) — cao hơn hẳn mốc ngẫu nhiên 35 % → Qwen **khoanh vào vết thật** chứ không đoán bừa. P Qwen 0,26 → 0,75 (độ nhạy 0,58).
- **GPT S2**: 17 / 17 "FP" là vết thật → P 0,96.
- **Bản đồ**: 43 % box "sai" đúng là không phải lỗi; tỉ lệ vết thật (47 %) chỉ nhỉnh hơn mốc ngẫu nhiên (35 %).
- Giới hạn: dev (đã xem dự đoán trước đây) · Andy thấy box gold (cần để chọn `real_kind`), không thấy tên nguồn · mục gộp nhiều nguồn tính cho mọi nguồn trong mục · bản đồ lấy mẫu 30 / 80 · **không sửa gold v1** (QĐ 86) — phân xử lưu riêng `runs/LVL-EXP-045/audit_result.json`.

![P trước / sau và thành phần box "sai"](figs/precision.png)

## 1. Lệch so với FID (Andy xác nhận)
| # | Lệch | Đề xuất |
|---|---|---|
| D1 | GPT S2 17 mục thay vì 30 (không đủ box) | lấy cả 17 |

## 2. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Kế hoạch + `sample` (chép lại luật FID — thừa) |
| v0.2 | 2026-10-23 | Rút về hồ sơ lần chạy, luật trỏ FID §3.9 (Andy #1483, CA-045) |
| v0.5 | 2026-10-23 | Andy audit xong (#1492) → `pull` + `score` (+ kiểm nhất quán, độ nhạy) + hình + `report_v0.5.docx` · Status APPROVED (FID §0 + Andy #1488; phép chẩn đoán, không có tiêu chí ĐẠT nên không gắn DONE) |
| v0.4 | 2026-10-23 | `add_gold`: thêm 174 box `gold_v1` vào task #37 để Andy chọn được `real_kind` (thiếu sót v0.3 — Andy #1491) |
| v0.3 | 2026-10-23 | `push` task CVAT #37 + `pull` / `score` (công thức P trước / sau theo FID §3.9) — RPT-025 C3 (Andy #1488) |
