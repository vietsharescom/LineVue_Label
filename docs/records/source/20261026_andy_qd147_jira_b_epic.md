# QĐ 147 — Jira: chọn B (dừng Jira, pipeline.html là board) · Epic + cổng stage để quay lại sau
Ngày: 2026-10-26 | Phiên: SES-20261026-01 | Hàng đợi #1891–#1893

## Claude đề xuất (#1892, tóm tắt)
- Epic theo vòng đời (Dữ liệu · Stage 0 · Stage 1 · Stage 2 · Pipeline / bàn giao · Bảo trì); FID / EXP thay đổi bình thường bên dưới.
- Cổng ra mỗi stage → SRS · bàn giao artefact giữa stage → SOFTWARE_ARCHITECTURE · tiến độ → pipeline_map → pipeline.html.
- Jira đứng từ 12/10 vì connector Atlassian chưa xác thực: (A) bật lại connector, Claude cập nhật mức Epic + FID · (B) dừng Jira, dùng pipeline.html làm board (AIMS §14 J7).

## Andy trả lời (nguyên văn)
- #1892: "đồng ý đề xuất là phải có epic dự án hay stage còn fid exp thay đổi bình thường."
- #1893: "viết vào báo cáo dự án cập nhật epic jira, ...ở trên. sẽ quay lại sau và chọn b nhanh và quay lại fid đang chờ"

## Nội dung quyết định
1. **Jira = phương án B:** dừng cập nhật Jira; **`pipeline_map.yaml` → `pipeline.html` (RPT-018) là board tiến độ duy nhất** (AIMS §14 J7). Jira chỉ mở lại khi cần chia sẻ cho James / nhóm (QĐ mới).
2. **Epic + cổng stage:** nguyên tắc đồng ý (có Epic theo stage, FID / EXP thay đổi bình thường); nội dung chi tiết ghi ở CT-084 để Andy **quay lại sau** — chưa sửa SRS / SOFTWARE_ARCHITECTURE.
