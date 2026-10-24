# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-23 (02): quy ước "một vết" LineVue theo chuẩn chuyên gia Hydro
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1505, #1506), không sửa câu chữ.

## 1. Câu hỏi trước (#1505)
- "1. học hydro gốc chuyên gia định nghĩa thế nào"
- "trong tài liệu tìm được ở trên họ định nghĩa gi61ong kah1 hydro thế nào"

## 2. Quyết định (#1506)
- "tôi đồng ý dựa vào hydro làm chu6ản theo họ"

## 2b. Bổ sung (#1507, trả lời đề xuất Claude đo bề rộng sợi LineVue để đổi ngưỡng ra pixel)
- "theo hydro hết"

## 3. Bối cảnh (Claude ghi, không phải lời Andy)
"Hydro" = bộ CableInspect-AD (LVL-DS-001). Hai nguồn Claude đã trình bày trong chat trước câu #1506:

**(a) Bài gốc** — Arodi và cộng sự, *CableInspect-AD: An Expert-Annotated Anomaly Detection Dataset*, NeurIPS 2024, arXiv 2409.20353 (đọc bản HTML `https://arxiv.org/html/2409.20353v1` ngày 2026-10-23 — V1):
- ≥ 4 chuyên gia IREQ thống nhất hướng dẫn trước, 5 vòng duyệt tới đồng thuận; bản hướng dẫn không công bố.
- Nhãn = bounding box của chuyên gia; mask pixel = SAM từ box (chỉ video đầu mỗi cáp), sửa tay. Ảnh có ≥ 1 box = ảnh lỗi.
- Vết xước / đổi màu do mòn tự nhiên (cáp 2, 3) **không** phải lỗi.
- "very light anomalies, such as light deposits and scratches, might have been missed" — không nghiêm trọng, không cần sửa ngay; "All mild and severe cases were thoroughly annotated."
- Table S1 — cấp theo **bề rộng một sợi**:

| Lớp | Cấp thấp | Cấp cao |
|---|---|---|
| bent strand | light: biến dạng < bề rộng sợi | important: > bề rộng sợi |
| crushed | light: phần dập < bề rộng sợi | important: > bề rộng sợi |
| deposit | light: < bề rộng sợi | important: > bề rộng sợi |
| long scratch | light: bề rộng vết < 1/3 bề rộng sợi | important: > 1/3 bề rộng sợi |
| spaced strand | light: hở nhẹ, chưa thấy lớp sợi dưới | important: thấy lớp sợi dưới |
| broken strand | partial: sợi biến dạng, còn nối | complete: đứt, còn tại chỗ · extracted: đứt, lòi ra ngoài |
| welded strand | superficial: còn nhận ra từng sợi | partial: sợi dính nhau · deep: một sợi rời hẳn do nóng chảy |

**(b) Nhãn JSON gốc** `data/raw/cableinspect_ad/cable_{1,2,3}.json` (Claude đo 2026-10-23 — V0): 3.864 box, 193 lỗi vật lý, 236 cặp lỗi × lớp · 96 % là 1 box / (khung, lỗi, lớp) · box bao cả vùng lỗi (cạnh dài trung vị 345 px; long scratch 741 px, tối đa 1.923 px trên khung 1920 px) · không có cỡ tối thiểu cứng (cạnh ngắn min 12 px, p5 36 px, trung vị 96 px) · 37 lỗi mang > 1 lớp (mỗi lớp 1 box, chung `anomaly_id`) · 39 / 236 cặp lỗi × lớp đổi cấp giữa các khung · 260 box xoay.

Claude hiểu "làm chuẩn theo họ" + "theo hydro hết" = quy ước "một vết" LineVue (QĐ 104 trong PROJECT_STATUS) theo (a) + (b) toàn bộ; người vẽ ước bằng mắt so với bề rộng sợi như chuyên gia Hydro, không đổi ra pixel.
