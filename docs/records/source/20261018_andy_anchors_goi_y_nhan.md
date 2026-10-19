# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-18 (SES-20261018-01): gợi ý nhãn lớp bằng ảnh mẫu (anchors), dùng hết nhãn Hydro TRAIN, OPN-09
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #846–#849), không sửa câu chữ. Bối cảnh: Claude giải thích DEV20 / EXP-025 (#842–#845). #849 "viết ngay" = cho viết FID (FID-015); OPN-09 (anchors là gì) Andy trả lời = ảnh mẫu.

## 1. Ý tưởng: trích đặc trưng theo lớp, so gần lớp nào thì gợi ý nhãn đó (#846)
- "dev 20 nghĩa là số defect trên đó rất ít và khi trích xuất thông tin ra ví dụ image có defect là space strand sẽ có metasdata liên quan space strand , và nếu có defect khác là deposit thì tương tự sẽ có metadata deposit...và sam 3 với output là gì toke embeding thì mới so sánh có gần với token deposit? thì mới đưa ra đề xuất nhãn deposit"

## 2. Dùng hết nhãn Hydro (#847)
- "vì sao không dùng hết nhãn hydro đề làm việc này"

## 3. Quan trọng, chưa có trong thử nghiệm / quy trình (#848)
- "phần này rất quan trọng sao chưa thấy có trong thử nghiệm hay quy trình? Andy đang mô tả một ý khác với EXP-025: gợi ý nhãn lớp (deposit, spaced strand…) và sam 3 EXP-025, DEV20 dùng để chọn đúng một thứ: khi Qwen đưa 1 điểm"

## 5. Duyệt sửa sau tư vấn CONS-031 (#854)
- Sau khi Claude tổng hợp Pilot / Grok / GPT (CONS-031 v0.4 §2d: FID-015 F1–F10, EXP-025 E1–E6, ước GPU ~6 h):
- "đồng ý. viết fid sửa chữa"

## 6. Duyệt FID-015 sau 2 lần rà cuối (#858–#861)
- "D:\LineVue_Label\docs\records\Andy_Note\GROK.md đánh giá lại lần cuối báo cáo tôi duyệt fid 15" (#858)
- "đánh giá lại lần cuối báo cáo tôi duyệt fid 15 D:\LineVue_Label\docs\records\Andy_Note\GPT.md" (#859)
- "duyệt FID-015 khác gì EXP-025 dev" (#860)
- "vậy là xong approve. cập nhật tất cả cross check ở trên vào final và code" (#861)
- (nhắn giữa lúc Claude đang ghi v1.0) "viết lại mới cập nhật" · "xong rồi mới aprove" (#863) → FID-015 **chưa duyệt**; viết lại toàn văn v0.3 DRAFT, Andy duyệt sau
- "tôi muốn chắc chắn là claude đã cập nhật đủ tất cả ý kiến phản biện và kết luận cuối cùn vào fid trước khi tôi appdove" (#864) → CONS-031 §2g truy vết + FID-015 §11b
- "duyệt fid 15 v3 cho approve và code" (#867) → **FID-015 v1.0 APPROVED** (nội dung v0.3), QĐ 48 hiệu lực, cho code `anchors.py`

## 4. OPN-09 + cho viết (#849)
- "SRS OPN-09 ảnh mẫu đã có rồi . viết ngay"

## (#908) Quy tắc gần trùng EXP-034 — sau khi `split` theo dHash ≤ 2 bit cả khung hỏng (11 / 137 unit có OOF)
- "EXP-034. Tôi đề xuất 0 bi ok" → **QĐ 53**: dHash 0 bit (trùng tuyệt đối), chỉ cặp cùng lớp.
