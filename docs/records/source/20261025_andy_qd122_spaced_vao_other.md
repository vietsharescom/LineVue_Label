# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261024-03): spaced strand gộp vào `other` (ontology LineVue v1.1)
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1723–#1725), không sửa câu chữ.

## 1. Nguyên văn
- #1723: "TTRONG SỐ ẢNH NÀY THÌ KHG CÓ SPACE. NHƯNG TRONG TRAIN DEV CÓ KHG. TÌM LẠI"
- #1724: "KHÔNG CÓ SPACE TRAND"
- #1725: "CHO VÀO OTHER"

## 2. Bối cảnh (câu Claude hỏi ngay trước — không phải lời Andy)
Andy lướt 487 ảnh `train_fit` + 246 ảnh `train_dev` (tấm dải cáp `m0_candidates*`) → 0 spaced. Spaced đang có: GT3 v1.2 7 box · ảnh mẫu A1 6 box. Claude hỏi: (a) giữ lớp spaced_strand (hiếm, chỉ mô tả) hay (b) **gộp vào `other`** (đổi QĐ 119, `ontology_version` → 1.1). Andy chọn "CHO VÀO OTHER".
