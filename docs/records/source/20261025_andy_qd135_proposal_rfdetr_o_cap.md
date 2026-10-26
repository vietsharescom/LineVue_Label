# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-25 (SES-20261025-02): câu 6 RPT-031 — đầu tư vào proposal: RF-DETR trên ô dải cáp
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #1801–#1802), không sửa câu chữ.

## 1. Nguyên văn
- #1801: "câu 6: Điều gây nhầm lớn nhất Proposal recall ≈ 0.23

Nên proposal mới là nơi đáng đầu tư. Anchor Bank và Qwen ranking ok Top‑1 naming ≈ 0.48
Top‑3 naming ≈ 0.83. vậy đề xuất gì đề proposal phù hợp nhất? claude đè xuất. tham khảo ý này: RF-DETR multi-class GPT segmented cable

để tăng proposal count. 

Sửa prompt:

may need repair
↓
abnormal condition
 
structural defect
↓
defect / contamination / discoloration / structural damage

B1 / B2
clean good bank

cho anomaly branch."
- #1802: "ghi vào báo cáo"

## 2. Bối cảnh (không phải lời Andy)
Claude kiểm (V0): RF-DETR EXP-051 train `resolution` 512 trên cả ảnh 1920 × 1080 (`runs/LVL-EXP-051/models/L100/training_config.json`) → vết 13 px còn ~3,5 px; 41 ảnh chạm 4–9 % box Andy; nay có 112 ảnh / 679 box `train_fit`. Đề xuất: (1) **RF-DETR trên ô dải cáp** (khung cáp S2, ô vuông gần ×1) — 2 × 2 ô {1 lớp, nhiều lớp} × {cả ảnh 512, ô dải cáp}, chọn trên valid 20 % theo `group_id`, GT3 chấm cuối một lần · (2) kho sạch B1 / B2 cho bản đồ (gợi ý chỗ) · (3) sửa prompt (QĐ 132) · (4) GPT theo đoạn cáp chỉ khi (1) chưa đủ. So công bằng: R ghép tâm ở ngân sách cố định 5 và 10 box / ảnh; box chấm 1 lớp, tên RF-DETR = ứng viên gọi tên so với ảnh mẫu (QĐ 134); N4 = RF-DETR ∪ GPT ∪ bản đồ + Qwen `M2` kiểm lần hai, phải hơn N3 rõ với P ≥ 0,5. RF-DETR đưa lên song song đợt 1. "ghi vào báo cáo" = nhận đề xuất, ghi vào RPT-031.
