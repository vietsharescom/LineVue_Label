# Andy 2026-10-28 — AutoLine làm mới (chép chọn lọc) + QĐ 36 áp cho AutoLine (→ QĐ 170 sửa lần 3, QĐ 171)

Lời Andy nguyên văn (chat, theo thứ tự):
- #2186: "phức tạp quá. làm mới dự án từ đầu luôn"
- #2186 (trả lời câu hỏi Claude): nơi / tên → "D:\AutoLine (Recommended)" · code → "D:\LineVue_Label\docs\records\Andy_Note\GPT.md" (GPT lượt 4: chép chọn lọc + namespace `autoline` — nguyên văn `consultations/LVL-CONS-052/gpt_r4_chep_chon_loc.md`) · dữ liệu → "Other" (trống) · hệ ISO → "Other" (trống)
- #2188: "vậy viết tôi phương án mới lấy gì riêng hay làm moi81 hoàn toàn nhanh hơn? iso thì làm gì và khi đi mới thì hệ thống linevue tạm khoá gì có cho gì auotline vào khôn"
- #2190: "không thấy đề cầp dataset"
- #2194: (mở `Andy_Note/GPT.md` — GPT lượt 8 đọc bảng §8 RPT-040, nguyên văn `consultations/LVL-CONS-052/gpt_r8_trang_thai_quyet_dinh.md`) rồi trả lời câu hỏi Claude:
  - "GPT ghi 10 câu RPT-040 §8: câu 1–9 đã đồng ý (theo cột đề xuất), câu 10 chưa chốt. Đây có đúng là quyết định của Andy không?" → **"Đúng, duyệt 1–9 (Recommended)"**
  - "Câu 10: QĐ 36 (Andy cho toàn quyền dữ liệu LineVue: train / dev / test / AI ngoài / GitHub) có áp cho AutoLine không?" → **"Có, áp cho AutoLine"**

10 câu được duyệt = bảng §8 [LVL-RPT-040 v0.6](../reports/LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI/README.md) cột "Đề xuất":
1. Code chép chọn lọc theo giai đoạn (§3, §5) · 2. đổi namespace `lvl` → `autoline` khi chép · 3. nhập ảnh gốc vào kho riêng AutoLine (~13,7 GB) từng nguồn sau khi duyệt quyền; cho phép chép > 1 GB · 4. hệ ISO: mang khung, viết mới nội dung · 5. khoá LVL như §6.1 (commit cần Andy xác nhận riêng) · 6. cho Claude ghi vào `D:\AutoLine` (chỉ thư mục này) · 7. `project_id = autoline` · 8. kiểm kê dataset lệch / nghi trùng (Claude so sha256 chỉ đọc, không xoá) · 9. duyệt bảng vai trò dataset §4b.2; gộp train vẫn tạm dừng · 10. QĐ 36 áp cho AutoLine.

Cách hiểu của Claude (không phải lời Andy): bỏ phương án "ở lại LVL, dự án `linevue_hydro`" (QĐ 170 sửa #2178); AutoLine là dự án mới ở `D:\AutoLine`, làm theo LVL-RPT-040 v0.6. Quyền LineVue của QĐ 36 nay áp cả cho AutoLine; **gộp LineVue với Hydro / dataset ngoài để train vẫn tạm dừng** tới khi có SRS D-13 + văn bản giấy phép Hydro (A5) — QĐ 36 chỉ là quyền dùng dữ liệu LineVue, không giải quyết licence Hydro hay SL1-a.
