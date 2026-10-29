# Andy 2026-10-27 — Công nghệ: lưu đồ LineVue zero-shot + RF-DETR trên dataset / gold Hydro; cân bằng dataset; chắt lọc tối ưu từ báo cáo Auto_Label + LVL vào đề bài

Nguồn: chat phiên LVL 2026-10-27 (SES-20261028-01), lời Andy nguyên văn (giữ lỗi gõ), hàng đợi #2059 — tiếp #2058 (đánh số 6, 7 nối 1–5 của #2058).

- #2059: "6. về công nghệ: trước đây  hydro data đã làm test trên rf detr nhưng là fewshot. Còn linevue thì làm theo lưu đồ và yêu cầu mới nên zeroshot và kết hợp rfdetr. Claude nghiên cứu đề xuất dùng zeroshot tương tự linevue (có thể hiệu chỉnh tối ưu) nhưng dtaset và gold thì theo hydro. Trước mắt nếu chưa có phương án nào khác thì lấy lưu đồ linevue mà dùng dataset hydro rồi bổ sung dataset linevue vào train. thực tế linevue có vết long scratch nhiều hơn và crussh cũng nhiều nhưng bị mất cân bằng thiếu lớp. nên phải đề xuất lại dataset cho cân bằng. nêu cần thì augmentation hoặc lấy thêm dataset ngoài. đây là nghiên cứu sử dụng RF DETR cũng cố là linevue đang đúng hướng.  7. đọc báo cáo của auto_lable và của linevue_lable mới nhất đề chắt lọc những tối ưu đưa vào đề bài."

Ghi chú Claude (không phải lời Andy): hồ sơ cho thấy LVL **đã chạy lưu đồ LineVue trên Hydro** (`hydro_sim`, EXP-010: zero-shot Qwen 0,07–0,09 → RF-DETR 0,64–0,66), không chỉ few-shot (few-shot 44 box / lớp là ở Auto_Label). Phân tích + đề xuất: LVL-RPT-036 v0.3 §10–§11.
