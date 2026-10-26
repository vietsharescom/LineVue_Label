# QĐ 148 — Tổ chức FID: phương án A (FID-018 v1.5 vòng 3 + FID-019 thu gọn) · Q1: khách không có video mới → phương án thay
Ngày: 2026-10-26 | Phiên: SES-20261026-01 | Hàng đợi #1889–#1894

## Claude đề xuất (#1889 / #1893, tóm tắt)
- (A) giữ FID-019 thu gọn (chỉ phần sau ô 5: tích hợp lệnh pipeline, adapter train, vòng Stage 1 → 2, Phase 1A, giám sát, provenance, bàn giao); kiến trúc + EXP-052 / 056 / 057 / 058 về **FID-018 v1.5** (vòng 3) · (B) gộp vào FID-008 v1.6. Đề xuất (A).
- Q1 (FID-019 v0.2 §6): "Xin khách video mới (≥ 2 video) cho D5 / gold_final / bàn giao?" — đề xuất: Có (P0).

## Andy trả lời (nguyên văn, #1894)
"đồng ý claude a. Q1	Xin khách video mới tìm cách khác khách không có."

## Nội dung quyết định
1. **Phương án A:** FID-018 lên v1.5 (§3.5 vòng 3: chọn nguồn RF-DETR ô dải cáp PROVISIONAL + EXP-052 / 056 chính thức / 057 / 058 theo CONS-045 §3.0) · FID-019 v0.3 chỉ giữ phần sau ô 5, trỏ về FID-018 cho phần trước.
2. **Q1 — không có video mới:** dùng phương án thay (FID-019 v0.3 §3.2): bảo vệ `inspection_14` (video `test` duy nhất chưa dùng — V0) chia theo đơn vị · kiểm chéo bỏ-một-video trên train · để dành video ít dùng khi train Stage 2 · mọi kết luận ghi "single-video" cho phần độc lập.
3. Q2–Q7 FID-019: **chưa quyết** — Andy duyệt cùng FID-018 v1.5 / FID-019 v0.3.
