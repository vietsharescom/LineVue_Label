# QĐ 149 — CONS-046 §3.0: chia lại `inspection_14` theo khối (supersede `handover50_v1`) · bỏ E3 · canary 8 · hết `max_reads` giữ model hiện hành · targeted ≤ 30 % từ vòng 2
Ngày: 2026-10-26 | Phiên: SES-20261026-02 | Hàng đợi #1907–#1908

## Claude đề xuất (#1907, bảng 5 điểm Andy cần chốt — [CONS-046 §3.0](../consultations/LVL-CONS-046_20261026_PHAN_BIEN_FID019_SAU_O5_REQUEST.md))
| # | Việc | Claude đề xuất |
|---|---|---|
| a | Thay `handover50_v1` bằng v2 (đổi khoá QĐ 65) + ngưỡng gộp khối | đồng ý · 120 khung |
| b | E3 (để dành video khỏi train) | bỏ (Grok + GPT) |
| c | Canary ảnh mù mỗi lô | 8 |
| d | Hết `max_reads` | giữ model hiện hành + ứng viên shadow mode · manual-first chỉ khi cảnh báo |
| e | Targeted từ vòng 2 | ≤ 30 %, ghi nguồn chọn |

## Andy trả lời (nguyên văn, #1908)
"đồng ý"

## Nội dung quyết định
1. **(a)** `handover50_v1` (QĐ 65, khoá 19/10, chưa mở) bị **supersede** bởi `handover50_v2`: lý do CA-065 (v1 chiếm cả 8 đơn vị anomaly của `inspection_14`, gold còn 0); chia lại **chỉ từ manifest, chưa mở ảnh, không chạy model trên v1**; đơn vị chia + bootstrap = **khối** (gộp `algorithmic_cluster` liền kề có khoảng khung < **120**), 8 khối anomaly-thư-mục chia 4 / 4; I-gold ≥ 30 ảnh / ≥ 15 khối; bàn giao ~50 ảnh; sau khi vẽ **không đổi tập tiếp**. Seed + thời điểm + người duyệt ghi vào tệp chia. QĐ 65 (test bàn giao ~50 ảnh chọn mù, chạy một lần) **giữ nguyên ý**, chỉ đổi tập.
2. **(b)** Bỏ E3 dạng loại-khỏi-train; vai trò sentinel do canary đảm nhận.
3. **(c)** Canary **8 ảnh** vẽ mù đầu mỗi lô Stage 1 (chỉ báo động, không kết luận).
4. **(d)** Hết `gold_decision_max_reads`: ghi sự kiện `MAX_READS_REACHED`, **giữ model hiện hành**, ứng viên mới chạy shadow mode (không hiện cho người), không promote; manual-first chỉ khi cảnh báo giám sát bật.
5. **(e)** Vòng 1 lô Stage 1 ngẫu nhiên phân tầng theo video; từ vòng 2 cho phép phần targeted **≤ 30 %** theo bảng nguyên nhân FN / FP, ghi `selection_source` mỗi ảnh.
6. Áp vào **FID-019 v0.5 (DRAFT)**. FID-019 vẫn chờ duyệt toàn văn; code / chạy script chia chỉ sau FID-019 APPROVED.
