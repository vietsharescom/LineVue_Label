# COPY_MANIFEST — nguồn đầu vào của LineVue_Label (chỉ đọc)
Quy tắc: docs/iso/AIMS_MANUAL.md §6. Mỗi tệp trong `docs/records/source/` một dòng. **Mọi yêu cầu / thiết kế chỉ dựa vào các tệp này** (Andy 2026-10-11: "tất cả phải dựa vào đây … ngay từ lúc này").
Làm mới 2026-10-11 (Andy: "làm lại từ đầu xoá hết những phần của claude từ auto lable thiết kế trên dự án này"): bỏ các tệp chép từ dự án cũ (ghi ở NAME_MAP; còn trong git `3947906`).

| Tệp | Là gì | Nguồn (ai, ngày) | sha256 (16 ký tự đầu) | Bytes |
|---|---|---|---|---|
| `docs/records/source/20261009_james_slides/1.jpg` | slide 1 — Cold start | ảnh họp với trưởng dự án James, 09/10 (Andy chụp) | 7d1f097ee5eb5d21 | 41,441 |
| `docs/records/source/20261009_james_slides/2.jpg` | slide 2 — Labeling loop in two stages | như trên | 38dc1a6a560bc205 | 44,774 |
| `docs/records/source/20261009_james_slides/3.jpg` | slide 3 — Action Items & Next Steps | như trên | 31529f76f0c51486 | 38,414 |
| `docs/records/source/20261009_james_slides/all.jpg` | 3 slide ghép (Andy đánh số 1 / 2 / 3 + số bước trên slide 2; Andy xoay lại đúng chiều 2026-10-11 #175) | như trên | 100aaaaa7801d31c | 286,756 |
| `docs/records/source/PIPELINE LINEVUE.md` | mô tả của Andy — **chỉ tham khảo** | Andy; dòng đầu thay 2026-10-11 (bỏ banner chép từ dự án cũ, nội dung Andy giữ nguyên) | 32cdc48da9b14d95 | 5,098 |
| `docs/records/source/20261011_andy_yeu_cau.md` | lời Andy nguyên văn (yêu cầu, quyết định) | Claude chép từ chat, 2026-10-11 | 67a2038b67c1c4ca | 4,215 |
| `docs/records/source/20261016_andy_khong_lop.md` | lời Andy nguyên văn: VLM tìm lỗi **không chia lớp** (khách đầu tiên chưa có lớp) + lệnh chạy Qwen 2B / 4B trên hydro_sim | Claude chép từ chat, 2026-10-16 (#455–#457) | 24716f7638625e74 | 919 |
| `docs/records/source/20261016_andy_pipeline_san.md` | lời Andy nguyên văn: thử **toàn bộ pipeline** zero-shot Qwen → SAM 3 → train RF-DETR + Mask2Former (không người sửa) | Claude chép từ chat, 2026-10-16 (#490–#499) | 11c796bc19bc278e | 767 |
| `docs/records/source/20261017_andy_stage0_kham_pha.md` | lời Andy nguyên văn: **Stage 0** cho khách mới chưa có thông tin — hệ thống tự nhận dạng, đặt tên, thống kê tên gần nghĩa, **đề xuất** loại lỗi theo thời gian; người review và quyết định | Claude chép từ chat, 2026-10-17 (#506, #511, #512) | 19c3b48499e8e4a2 | 1,947 |
| `docs/records/source/20261017_andy_quyen_du_lieu_linevue.md` | quyết định Andy nguyên văn: **toàn quyền dùng dataset LineVue**, kể cả đưa ra ngoài (đang thử nghiệm), được lên GPT / GitHub | Claude chép từ chat, 2026-10-17 (#523, #524, #533, #546) | c42f1c798742c1f5 | 1,173 |
| `docs/records/source/20261017_andy_duyet_ke_hoach.md` | quyết định Andy nguyên văn: "đồng ý all" · **duyệt kế hoạch CONS-024 v0.7** · "viết fid nhanh" · duyệt FID-011 v1.1 (tách nền → phương án thử thêm) | Claude chép từ chat, 2026-10-17 (#525–#527, #537, #556, #564, #565, #570, #571) | 8fcc1a972722de3b | 1,873 |
| `docs/records/source/20261017_andy_vung_kiem_tra.md` | quyết định Andy nguyên văn: **vùng kiểm tra LineVue = chỉ dây cáp** | Claude chép từ chat, 2026-10-17 (#536) | 6cf8b354bc9bf077 | 602 |
| `docs/records/source/20261017_andy_khong_chuyen_gia.md` | lời Andy nguyên văn: Andy không phải chuyên gia để verify; James (Andy thuật lại) nói thực tế hệ thống phải tự đề xuất, James không verify | Claude chép từ chat, 2026-10-17 (#579) | 93dd8943bebb3a68 | 930 |
| `docs/records/source/20261017_andy_gold_chi_loi.md` | quyết định Andy nguyên văn: **gold (validation) chỉ gồm khung có lỗi**, ảnh `good` không cần; luật phi lý thì sửa | Claude chép từ chat, 2026-10-17 (#550–#552, #566 đổi ý) | d388aaa80a7b5678 | 1,264 |
| `docs/records/source/20261017_andy_danh_gia_f670.md` | đánh giá Andy nguyên văn: vết trên ảnh lỗi LineVue `inspection_05` f670 = **"sước nhẹ rất nhẹ, không ảnh hưởng chất lượng"** (+ ảnh khoanh đỏ trong figs RPT-012); 4 ảnh lỗi tấm good_suspects_3 "phân biệt rõ" | Claude chép từ chat, 2026-10-17 (#539, #540, #597, #603–#605) | a44bfa00bf98aa6d | 3,065 |
sha256 / bytes đo 2026-10-11 (V0); (`PIPELINE LINEVUE.md` đo sau khi thay dòng đầu).
