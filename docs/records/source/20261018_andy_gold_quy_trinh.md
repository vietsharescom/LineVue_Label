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

## 9. Sau 3 tư vấn CONS-032 (Pilot · Grok · GPT) — đồng ý hết, viết bản cuối (#881–#890, SES-20261018-02)
- Bối cảnh: Claude đánh giá Pilot (#881), Grok (#882), GPT (#883) → CONS-032 v0.4 §2e (5 lỗi README EXP-033 v0.2 + 2 bất đồng); #885–#889 Andy hỏi cỡ mẫu, mục đích, Hydro, thuật toán; Claude phát hiện lỗi 6 (mask cáp S0 thiếu 697 ảnh anomaly `train_fit`) và đề xuất FID-014 v1.1 + README v0.3 (#889).
- #887: "gold này không thề không có cách nào lấy từ hydro validation?"
- #889: "ghi vào quay trình và dự tính này trong fid chưa?"
- #890: "các ý kiến cùa ai tư vấn claude ok chưa? tôi đống ý hế và cho cập nhật viết vào ra bản cuối tôi duyệt"
- #891 (note, sau #890): "ghi note phần nàysẽ làm kế hoạch sau " Nếu anh muốn, tôi ghi cách chia vai trò này vào README EXP-033 v0.3: Hydro dùng để phát triển, LineVue Gold dùng để xác nhận. Đây là ghi nhận trao đổi, chưa phải quyết định; chỉ thành QĐ khi anh nói "chốt"." → CT-032 (kế hoạch sau), **không** thuộc QĐ 49.
- #894 (duyệt bản cuối): "FID-014 lên v1.1 APPROVED, README v0.3 duyệt." → **QĐ 50** (rubric v1.0 r2 không nằm trong lời duyệt — vẫn DRAFT, Andy sửa trước đợt 0).
- #901 (sau khi Claude hỏi 4 quyết định: (1) toàn bộ old_video + old_defect vào `exposed` · (2) giữ nhóm lẫn nhãn ở `calib`, ghi cờ FID-012 · (3) fold OOF leave-one-group-out · (4) duyệt 8 sửa EXP-034 CONS-033 §2d): "đồng ý 1 2 3 4" → **QĐ 51**.
- #902: "và đồng ý và duyệt EXP-033: EXP-034:" · #903: "triễn khai code. và train gpu" · #904: "sao khg thấy gpu chạy" → **QĐ 52**.
- #905 (EXP-025, sau báo cáo dev): "ok" để chạy EXP-025 → chạy `--part gold` một lần (QĐ 41 / README EXP-025 v1.2 §2.6).
