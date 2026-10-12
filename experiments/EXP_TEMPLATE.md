# LVL-EXP-NNN — <Tên thí nghiệm ngắn>
ID: LVL-EXP-NNN | Version: v0.1 | Status: DRAFT | Date: YYYY-MM-DD
Truy vết: SRS-…, SRS-…
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-NNN -- <lệnh>` | Phần nặng: `runs/LVL-EXP-NNN/` (ngoài git)

<!-- Mẫu thí nghiệm (docs/iso/AIMS_MANUAL.md §13.1). Tạo thư mục experiments/LVL-EXP-NNN_YYYYMMDD_TEN/, chép file này thành README.md,
     điền mục 1–3 + config.yaml → Andy duyệt (Status APPROVED) → chạy bằng run_exp.py → điền 4–6 → Status DONE. -->

## 0. Tóm tắt (bắt buộc, đầu README + đầu báo cáo Word; mỗi dòng 1–2 câu, có số — Andy #275 "không viết lan man")
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Đánh giá model nào, trên gold set nào, để quyết gì |
| Chỉ số | F1 / P / R @ IoU … (vì sao không AUROC …) |
| Đầu vào | Ảnh từ dataset nào, hay output của model trước (model nào) |
| Đầu ra | Box / điểm / mask / OBB … |
| Độ chính xác | Số chính + KTC |
| Ổn chưa | ĐẠT / KHÔNG ĐẠT theo tiêu chí §2 + 1 câu vì sao |
| So với model nào | Model so cùng gold (vd 2B vs 4B); cần so thêm model nào |
| Cải thiện | 1–3 việc cụ thể tiếp theo |

## 1. Mục tiêu
## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy — không sửa sau)
| Tiêu chí | Ngưỡng | Đơn vị đếm |
|---|---|---|
## 3. Cách chạy (dữ liệu + thẻ LVL-DS, model, config.yaml, seed)
## 4. Kết quả (số ghi mức V0–V3; hình chèn tại chỗ: `![mô tả](figs/ten.png)`)
## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
## 6. Đánh giá, bài học, vì sao không chọn phương án khác
## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | YYYY-MM-DD | Kế hoạch |
