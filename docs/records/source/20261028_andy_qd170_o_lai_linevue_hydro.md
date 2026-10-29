# Andy 2026-10-28 — Tách linevue_new hay ở lại → chốt: ở lại LVL, dự án mới `linevue_hydro` (→ QĐ 170 sửa)

Lời Andy nguyên văn (chat, theo thứ tự):
- #2163: "tại sao linevue_label cứ dừng tại đây khi nào cần thì quay lại. còn linevue_new thì copy những gì cần qua folder mới build mới"
- #2166: "cho tôi phương án tách linevuenew qua nhà mới không ảnh hưởng dự án chất lượng cao mà vẫn tốt cho linevue lable khi cần quay lại"
- #2167: "AutoLine" + trả lời 4 câu: `D:\AutoLine` · `ALN-` · GitHub private · "https://github.com/vietsharescom/AutoLine"
- #2168: "VIẾT CHO TÔI BÁO CÁO MIGRAT TOÀN BỘ CÓ PHÂN TÍCH ĐƯỢC GÌ MẤT GÌ VÀ LINEVUE KHI QUAY LẠI THẾ NÀO, AUTOLINE QUA NHÀ MỚI NHƯNG LIÊN QUAN GÌ? KHI NÀO RA RIÊNG TƯƠNG TÁC HAI BÊN THẾ NÀO"
- #2172: "package Python vì sao lvl"
- #2173: "vậy là copy nguyên  src/lvl/.  tương lại các file mói cũng vào đây? có xung đột gì khg"
- #2174: "phức tạp quá không? hay cứ để hiện nay bỏ luôn linevuelable"
- #2175: "vậy nếu làm mới trên nền linevue lable thì xung đột gì"
- #2176: "phải đọc python vào đúng src/lvl/."
- #2177: (dán lời khuyên AI) "Chưa chuyển src/lvl/ sang folder mới lúc này. …" (nguyên văn: `consultations/LVL-CONS-052/gpt_r2.md`)
- #2178: (mở `Andy_Note/GPT.md` — GPT lượt 3, nguyên văn: `consultations/LVL-CONS-052/gpt_r3.md`) rồi trả lời câu hỏi Claude:
  - "GPT chọn: pipeline trước, ở lại trong LVL, tên dự án mới linevue_hydro, AutoLine để dành cho sản phẩm độc lập sau. Đây có phải quyết định của Andy không?" → **"Đúng, chốt như GPT (Recommended)"**
  - "Làm linevue_hydro trên nhánh git riêng hay trên master?" → **"Master (Recommended)"**

Cách hiểu của Claude (không phải lời Andy): bỏ phương án tách nhà AutoLine (QĐ 170 bản đầu + bổ sung #2167); ở lại repo `D:\LineVue_Label`, làm trên `master`; giai đoạn chuẩn Hydro là dự án mới `project_id: linevue_hydro` (cấu hình `configs/projects/linevue_hydro.project.yaml`, kho `projects/linevue_hydro/`); dự án `linevue` v1.5 không sửa (tag `lvl-v1.5-final`); package Python giữ `lvl`; AutoLine = tên định hướng sản phẩm độc lập sau này, xét lại tách khi gold + model + kết quả Hydro ổn định (LVL-RPT-038 giữ làm phương án dự phòng).
