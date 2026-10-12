# LVL-RPT-003 — Kế hoạch end-to-end + Gantt (hôm nay 11/10 và lộ trình S1–S4)
ID: LVL-RPT-003 | Version: v0.2 | Status: SUPERSEDED | Date: 2026-10-11
Truy vết: SRS-P1-001, SRS-P1-002, SRS-P1-005, SRS-CS-001, SRS-ST1-001, SRS-ST2-001 (toàn bộ SRS §3 v0.3) · quyết định 12, 13a, 18

## Version History
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-11 | SUPERSEDED — Andy #141: "iso chỉ cần cho quản lý hệ thống hồ sơ. tiến độ là jira" (quyết định 32) |
| v0.1 | 2026-10-11 | Andy: "lập cho tôi toàn bộ kế hoạch từ end to end user và link vào jira … cập nhật tiến độ" · "cho tôi biết gant là gì và hoàn tất phần nào trước đảm bảo chất lượng" (#76, #77) |

> **Không dùng làm nguồn tiến độ** (Andy 2026-10-11 #141, quyết định 32): ISO chỉ quản lý hệ thống hồ sơ; **lịch + tiến độ chỉ ở Jira** (project `LVL`, sprint S1–S4). Tệp này là ảnh chụp kế hoạch lúc 11/10, giữ để truy vết, không cập nhật.

## Nội dung
![Gantt](figs/gantt.png)
Sinh lại: `python` [fig_gantt.py](fig_gantt.py).

- **Nguồn trạng thái = Jira** (AIMS §14 J1). Tệp này chỉ là hình chụp kế hoạch lúc 13:30 ngày 11/10; trạng thái thật xem board Jira `LVL`.
- **Hôm nay (quyết định 18)** theo thứ tự ưu tiên chất lượng:
  1. FID-002 (dự án + lớp) và FID-005 (chấm gold): phần lớn đã có trong FID-001, viết tách ra.
  2. FID-004 (SAM 3 mask + OBB, kèm kiểm licence).
  3. Kiến trúc v0.2 §5.
  4. Kết luận EXP-001 cho 2B.
  5. Báo cáo Phase 1 bản nháp tiếng Anh.

  Sau đó Andy duyệt, rồi commit / push.
- **Không làm hôm nay:** Qwen3-VL-4B (GPU chạy qua đêm), code pipeline C, GPT test trên dữ liệu LineVue (**chặn**: chưa có dữ liệu, OPN-01).
- **Vì sao thứ tự này:** việc có tiêu chí đã duyệt và dữ liệu sẵn làm trước. FID đi theo thứ tự phụ thuộc của slide 1 (ô 1 → 5 → 4), sau đó mới tới slide 2. FID-003 (CVAT), 006, 007, 008 để sau, vì cần trả lời của James (OPN-02, 03, 05, 08) mới viết đúng được.
- Lịch là **kế hoạch (V3)**. Giờ xong của GPU tính từ tốc độ đo thật: khoảng 24 lượt / phút cho 2B.
