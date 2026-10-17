# Quyết định của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-17 (03): Phương án B, đầu ra point + OBB, Stage 0 chỉ Qwen + SAM 3
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #619, #629–#634, #641), không sửa câu chữ.

## 1. Phương án
- (#619) "claude hiểu lộn ý kiến và luật. ý kiến tôi đề xuất càn phải tranh luận đúng sai. và tuỳ thuộc ngữ cảnh. chứ không thể ý kiến ghi thành luật rồi áp dụng. sai nghe! quay lại, với tạp data anomaly vàgood và theo yêu cầu khách mới họ chưa biết gì data chỉ có promt thì phương án tốt nhất là gì? vậy tập trung vào đưa ra phương án. chứ tại sao láy luật andy ra áp dụng."
- (#629) "viết cho tôi phương án này 619 và bổ sung bảng này vào rất hay. tôi mong chờ từ thí nghiệm 619 Khác nhau ở chỗ ai là bên tìm ra lỗi. Ở EXP-017 và EXP-018, Qwen vẫn là bên tìm. Ở phương án #619,"
- (#630) "tại sao phương án b phải chờ a"
- (#631) "viết ngay phương án b và cho chạy ngay sau đó. lưu ý là point và obb"

## 2. Model cho Stage 0
- (#632) "vì sao khg dùng ngay qwen mà phải qua dino"
- (#633) "ground dino đã từng thử trên hydro gốc rất thấp?"
- (#634) "trong pipeline stage 0 thì qwen và sam 3. trước mắt thử theo đúng model này. chỉnh lại kế hoạch thử ngay kế tiếp."

## 3. Dừng EXP-018
- (#641) "vậy dừng và qua 021"

## 3b. Crop cáp / thay nền — dữ liệu (#656–#658)
- (#656) "5.	Crop cáp (B1) vì sao dùng gải pháp này"
- (#657) "cáp hydro gốc có nền màu xanh là họ crop image và tạo back ground? phương án line vue thế nào có kah1c"
- (#658) "data gốc giữ nguyên, chỉ tạo copy bộ mới và xử lý trên đố"

## 3c. Trao đổi về tách cáp (#668–#669) — ý kiến, CHƯA phải quyết định
- (#668) "tách cáp chắc chắn sẽ tốt hơn. và sau này cũng phải làm như vậy"
- (#669) "toi đang trao đổi phương án chứ chưa phải quyết định"

## 3d. Crop vs thay nền, màu nền tương phản → EXP-023 (#677–#683)
- (#677) "B2a — crop mask bọc sát close defect thi72 phài chính xác hơn là b2b chứ"
- (#679) (ảnh so 2 hình) "hãy so hình 1 là crop và 2 là background. xung quanh hình 2 là diện tích backgdound màu grey sẽ làm cho việc nhận dạng ảnh kém hơn crop 1 chứ?"
- (#681) "nghĩa là diện tích xám back ground nhỏ hơn"
- (#682) "vậy phải cho màu nền back ground có độ tương phản cao với cable metal"
- (#683) "ok" — duyệt đề xuất EXP-023: B2c-1 crop + xám · B2c-2 crop + xanh lá tương phản · B2c-3 crop + xanh lá + chuẩn hoá sáng

## 4. Bối cảnh (Claude ghi, không phải lời Andy)
#629 → LVL-RPT-014 v0.7 §5.1 Phương án B. #631 → LVL-EXP-020 (DINOv2) → #634 thay bằng LVL-EXP-021 (Qwen vision encoder + Qwen đặt tên + SAM 3, point + OBB); EXP-020 SUPERSEDED, không chạy thật. #641 → dừng EXP-018 phần 4B `train_dev`.
