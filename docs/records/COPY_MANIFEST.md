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
sha256 / bytes đo 2026-10-11 (V0); (`PIPELINE LINEVUE.md` đo sau khi thay dòng đầu).
