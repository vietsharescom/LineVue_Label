# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-18 (SES-20261018-01): Gold tạo thế nào, khi nào được gọi là Gold, rò rỉ khi người xem Gold
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #813–#818), không sửa câu chữ. Bối cảnh: đánh giá tư vấn Pilot / GPT về FID-014 v0.2 (#811, #812). Thành quyết định ở #818 "ok đồng ý" → **QĐ 45** (PROJECT_STATUS).

## 1. Thiết kế A và hold (#813)
- "CÓ LIÊN QUAN GÌ TỚI Gold: dùng Thiết kế A. ? VÌ GOLD VÀ HOLD TÁCH RIÊNG MÀ"

## 2. Chưa có Gold — có tạo được qua quá trình này? (#814)
- "ĐÚNG RỒI. CHO ĐẾN LÚC NÀY CHƯA CÓ GOLD. VẬY CÓ TÌM ĐƯỢC GOLD QUA QUÁ TRÌNH NÀY?"

## 3. Rút ra mà chưa verify có gọi là Gold? (#815)
- "NẾU RÚT RA MÀ KHG ĐÁNH GIÁ KHÔNG DÁN NHÃ KHG VERIFY THÌ CÓ GỌI GOLD KHG?"

## 4. Gold tạm tự động → human review → Gold chính thức (#816)
- "NHƯ VẬY TRONG PHƯƠNG ÁN LÀ TÌM GOLD TEMPERATORY TỰ ĐỘNG VÀ ĐỀ XUẤT HUMAN REVIEW THÀNH GOLD CHÍNH THỨC"

## 5. Đọc Gold có bị leak? (#817)
- "KHI RÚT RANDOM RỒI PHẢI ĐỌC VẬY CÓ BỊ LEAK KHG"

## 7. Chốt V1–V12 + 6 câu §12 + phép thử nhãn gốc (#826)
- Sau khi Claude giải thích V1–V12 (#822), mức nghi chỉ dùng phía máy (#823), tư vấn đã biết nhưng chưa ý kiến về hiện nhãn gốc ở hàng nghi → đề xuất đo ở đợt 0 (#824–#825):
- "OK CHỐT"
- Claude hỏi phạm vi; Andy chọn: "Tất cả theo đề xuất Claude (Recommended)" — V1–V12 + 6 câu §12 (q 10 % khoá · đợt 50, ngân sách sau đợt 0 · Gold nhóm lỗi 20–25 % / good 10–15 % + giới hạn ảnh / nhóm · CVAT · DQ-001 bản sửa · Claude soạn rubric) + cách 1 (thử hiện / ẩn nhãn gốc ở đợt 0).

## 8. Duyệt FID-014 (#829)
- Sau khi Claude báo FID-014 v0.3 DRAFT + chỉ còn 1 việc duyệt (#828):
- "duyệt FID-014 v0.3 lên APPROV"

## 6. Đồng ý (#818)
- "OK ĐỒNG Ý GHINOTE VÀO VÀ XEM TIẾP CỦA GROK. VIẾT VÁO CÁO TRƯỚC KHI SỬA FID D:\LineVue_Label\docs\records\Andy_Note\GROK.md"
