# QĐ 146 — Lộ trình tới deploy D1–D10 + Claude viết ngay README các EXP còn lại
Ngày: 2026-10-26 | Phiên: SES-20261026-01 | Hàng đợi #1865–#1867

## Andy hỏi (nguyên văn)
- #1865: "vậy tại sao không viết những gì liên quan thử nghiệm chạy cho đến deploy như pipeline đã duyệt linevue. còn bao nhiêu exp nữa là deploy chu=ính thức"
- #1866: "cần exp 57 to 60 là đảm bảo đủ điều kiện chạy deploy?"

## Claude đề xuất (#1866, tóm tắt)
EXP-057 → 060 là điều kiện cần, chưa đủ. Bổ sung: **D8** Qwen tại chỗ (SRS-P1-002 / 003 / 004 — benchmark local, so box Qwen với model độc quyền) · **D9** tích hợp pipeline một người dùng + vòng gán nhãn lõi + hạ tầng (SRS-P1-005 / 006 / 007, FID mới) · **D10** cập nhật truy vết SRS trước D7. "Andy đồng ý thêm D8–D10 vào lộ trình không?"

## Andy trả lời (nguyên văn, #1867)
"đồng ý và cho kế hạoch claude viết ngay các exp còn lại trong lúc chờ gpu không làm gì."

## Nội dung quyết định
1. Lộ trình deploy = D1–D10 trong `configs/pipeline_map.yaml` `ke_hoach` (deploy = QĐ 73 Phase 1A / 1B + test bàn giao QĐ 65).
2. Claude viết **README DRAFT** các EXP còn lại: EXP-052 v0.3 (R8) · EXP-057 (trọn chuỗi + micro-pilot) · EXP-058 (M0 30 ảnh) · EXP-059 (vòng Stage 1 → Stage 2) · EXP-060 (test bàn giao 50 ảnh) · EXP-061 (Qwen tại chỗ, D8) + FID-019 DRAFT (D9). DRAFT = chưa chạy; mỗi tệp Andy duyệt riêng (AIMS §8).
