# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261024-03): mốc đen do cáp ngoài trời là lớp riêng `mold`, không phải deposit
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1732, #1735–#1736), không sửa câu chữ.

## 1. Nguyên văn
- #1732 (phần sau): "NGOÀI RA, CABLE Ở NGOÀI TRỜI BỊ ĐEN THEO THỜI GIAN DIRTY MỐC MEO CHƯ KHÔNG PHẢI DEPOSIT"
- #1735: "DEPOSIT MỐC ĐEN RẤT NHIỀU. DO CABLE NGOÀI TRỜI BỊ MỌC NÓ KHG PHẢI LÀ PLASTIC HAY RUBBER"
- #1736: "OK"

## 2. Bối cảnh (đề xuất Claude #1735 mà Andy "OK" — không phải lời Andy)
Thêm lớp mới **`mold`** (mốc / bẩn đen do thời tiết, lão hoá ngoài trời) — ontology LineVue **v1.3**, 7 lớp lỗi. **`deposit` thu lại** chỉ còn vật lạ bám lên cáp (vết sơn, keo, băng dính / ống bọc đen). `discoloration` giữ nguyên. Thêm `mold` vào `lop` task CVAT 41 / 42; Andy đổi lớp các box mốc đen đang là `deposit` ở 20 ảnh task 42 (không vẽ lại). Số V0 lúc quyết: 20 ảnh task 42 có 55 box `deposit`, Andy nói phần lớn là mốc đen.
