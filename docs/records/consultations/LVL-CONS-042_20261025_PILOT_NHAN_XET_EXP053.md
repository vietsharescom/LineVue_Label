# LVL-CONS-042 — Nhận xét của Pilot (Copilot) sau EXP-053 lần A và GT3 v1.3: ưu tiên proposal coverage, gỡ câu prompt hạn chế
ID: LVL-CONS-042 | Version: v1.0 | Status: DONE | Date: 2026-10-25
Liên quan: [LVL-EXP-053](../../../experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) v0.4 §9–§12 · [LVL-RPT-031](../reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) §2 · [FID-018](../../features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) · SRS-CS-001…010 · QĐ 132
Nguồn được hỏi: Pilot (Copilot) — **không có phiếu hỏi riêng**: Andy tự gửi số EXP-053 cho Pilot rồi dán nhận xét vào `docs/records/Andy_Note/Pilot.md` (Andy #1785 "đọc báo cáo tôi") → Claude chép nguyên văn vào [`LVL-CONS-042/pilot.md`](LVL-CONS-042/pilot.md) (không sửa; sha256 `05a89c0ee21b209f…` = bản Andy_Note lúc đọc 25/10, 2.196 byte, sửa 16:30)

## 1. Câu hỏi
Không có phiếu hỏi viết sẵn. Ngữ cảnh Andy gửi Pilot: số EXP-053 lần A (naming anchors top-1 ≈ 0,48 / top-3 ≈ 0,83; proposal N3 recall ≈ 0,23; prompt hiện dùng). Câu hỏi ngầm: **nút thắt Stage 0 ở đâu, prompt có tự hạn chế model không, nên ưu tiên gì tiếp**.

## 2. Bảng đối chiếu
Ý Pilot (tóm tắt từ nguyên văn) → Claude đối chiếu (chi tiết RPT-031 §2 P1–P9):

| # | Ý Pilot | Nhận / chỉnh | Lý do (mức) |
|---|---|---|---|
| 1 | Naming không còn là nút thắt; proposal N3 R ≈ 0,23 → **proposal coverage là nút thắt** | **nhận** | EXP-053 §9 (V0) |
| 2 | "structural defect" (Qwen) và "may need repair" (GPT) tự hạn chế model với mold / deposit / discoloration | **nhận**, kiểm thêm: "structural" chỉ đẩy xuống (mold 0,57 · deposit 0,54 vs crushed 0,71); bản đồ đã bỏ mold trước Qwen (3 / 82) | RPT-031 §8 (V0) |
| 3 | Prompt trung tính "Find all visible defects, deterioration, contamination, discoloration or abnormal conditions of the conductor surface and structure" | **nhận** làm lõi P1.v2 / Qwen `M2`, thêm "kể cả vết nhỏ", ví dụ lớp, tách vết, loại trừ bóng | RPT-031 §7 / §8 |
| 4 | Proposal chính vẫn GPT S2 + S4 + S5; RF-DETR nhiều lớp trên 112 ảnh / 679 box ưu tiên trước detector Qwen mới | **nhận** (đợt 2 RF-DETR; N3 giữ làm proposal chính tới khi RF-DETR thắng) | RPT-031 §5 |
| 5 | Qwen: không mở detector zero-shot; chỉ giữ ranking / verification / few-shot nếu GT3 tích cực | **nhận một phần** (xem §4) | EXP-041 / 049 |
| 6 | Phân tích tiếp mold / deposit | **nhận** — đã làm (RPT-031 §1, §8) | V0 |

## 3. Kết luận
Pilot đồng hướng với phân tích EXP-053: dồn sức vào **proposal coverage**, gỡ câu prompt hạn chế, RF-DETR trước Qwen detector. Nhận ý 1–4, 6 và câu prompt trung tính (làm lõi). Andy duyệt toàn bộ tổng hợp (QĐ 132, #1792) → RPT-031 APPROVED · FID-018 v1.3 · EXP-054 / 055 README.

## 4. Không nhận
| Ý | Vì sao không nhận / chỉnh |
|---|---|
| Few-shot Qwen "nếu GT3 tích cực" (ý 5) | đã thử ở EXP-049, **không hơn** (ΔAUROC −0,013, V0) → Qwen chỉ giữ xếp hạng / kiểm tra |
| (thiếu) sửa prompt đủ để tăng coverage | **trần số nháp**: N3 100 nháp / 254 vết → R tối đa ~0,37; cần thêm GPT theo đoạn cáp / RF-DETR / kho sạch (RPT-031 R4–R6) |
| (ngầm) naming 0,48 là chất lượng thật | đo trên **box Andy**, chung video ảnh mẫu – thước 12 / 13 → có thể lạc quan |
